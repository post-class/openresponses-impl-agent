from __future__ import annotations

import json
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any, cast

from langfuse.decorators import observe
from openresponses_impl_core.models.openresponses_models import (
    CreateResponseBody,
    FunctionCallOutputItemParam,
    FunctionCallStatus,
    InputTextContentParam,
    ItemParam,
    ResponseResource,
    UserMessageItemParam,
)

from openresponses_agent.core.environments import Environments
from openresponses_agent.core.prompt_loader import PromptConfig
from openresponses_agent.logics.client.app_client_factory import AppClientFactory
from openresponses_agent.logics.files.thread_file_logic import ThreadFileLogic
from openresponses_agent.logics.local_tools.local_tool_loader import LocalToolLoader
from openresponses_agent.logics.nodes.client_execute_node import ClientExecuteNode
from openresponses_agent.logics.nodes.tool_execute_node import (
    ToolExecuteNode,
    ToolExecuteNodeOutputModel,
)
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_agent.models.openresponses_support_models import ParsedLLMModel
from openresponses_agent.utils.copy_util import CopyUtil
from openresponses_agent.utils.openresponses_util import OpenResponsesUtil
from openresponses_agent.utils.tool_call_util import ToolCallUtil

from .react_agent_models import ReactAgentInput, ReactAgentOutput


class ReactAgent:
    """Agent that repeats tool calls using the ReAct pattern.

    Receives function_call from AI model, executes tools and returns results
    in a loop to solve complex tasks step by step.
    """

    DEFAULT_MAX_TOOL_CALLS = 20

    def __init__(self):
        """Initialize ReactAgent."""
        self._tool_loader = LocalToolLoader()
        self._tool_execute_node = ToolExecuteNode(self._tool_loader)
        # Load prompt configuration
        self._prompt_config = PromptConfig.get_instance()
        self._system_prompt = self._prompt_config.react_agent_system_prompt
        # Initialize file management logic
        env = Environments()
        base_dir = Path(env.attachment_files_base_dir)
        self._thread_file_logic = ThreadFileLogic(base_dir=base_dir)

    @observe(
        capture_input=True,
        capture_output=False,  # Don't capture streaming output
        name="ReactAgent.invoke",
    )
    async def invoke(self, agent_input: ReactAgentInput) -> AsyncIterator[StreamOutputModel]:
        """Generate response in streaming format.

        Sends initial request and if response contains function_call,
        executes tools and continues with follow-up requests.
        Yields progress of each step as StreamOutputModel.
        StreamOutputModel.content contains ReactAgentOutput.

        Args:
            agent_input: Input model holding request body.

        Yields:
            StreamOutputModel for each processing step

        Raises:
            ValueError: If response.id is missing or function_call items are invalid.

        """
        # 1. Initialize
        base_client = AppClientFactory.create_client(request=agent_input.request)
        client_node = ClientExecuteNode(base_client)

        # Model existence is already checked in ClientFactory, so it's not None here
        if not agent_input.request.model:
            raise ValueError("model is not specified.")
        parsed_model = OpenResponsesUtil.parse_model_string(agent_input.request.model)

        if parsed_model.vendor == ParsedLLMModel.VENDOR_OPENAI:
            # Supports previous_response_id
            pass
        else:
            # Does not support previous_response_id
            pass

        # Keep input list for models that don't support previous_response_id
        input_item_list = self._get_input(request=agent_input.request)

        # Resolve max_tool_calls (specified value or default 20)
        max_tool_calls = self._resolve_max_tool_calls(request=agent_input.request)

        # Initialize tool execution counter to 0
        executed_tool_calls = 0

        final_answer_tool_name = self._tool_loader.final_answer_tool.get_tool_name()

        # Build initial request
        current_request: CreateResponseBody = self._build_request(
            request=agent_input.request,
            previous_response_id=None,
            tool_call_outputs=None,
            max_tool_calls=max_tool_calls,
            thread_id=agent_input.thread_id,
        )

        # 2. Main loop
        while True:
            # 2-1. Send AI request (non-streaming)
            current_request.stream = False
            result = await client_node.invoke(current_request)
            # Since stream=False, ResponseResource is returned
            response = cast("ResponseResource", result)

            function_calls = ToolCallUtil.extract_function_calls_from_response(response=response)

            # 2-2. No function_call → end
            if not function_calls:
                # Yield final response
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_COMPLETED,
                    content=ReactAgentOutput(
                        type=ReactAgentOutput.FINAL_RESPONSE,
                        response=response,
                    ),
                )
                return

            if any(call.name == final_answer_tool_name for call in function_calls):
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_COMPLETED,
                    content=ReactAgentOutput(
                        type=ReactAgentOutput.FINAL_RESPONSE,
                        response=response,
                    ),
                )
                return

            # 2-3. Check tool call limit
            try:
                executed_tool_calls = self._validate_max_tool_calls(
                    max_tool_calls=max_tool_calls,
                    executed=executed_tool_calls,
                    next_count=len(function_calls),
                )
            except MaxToolCallsExceeded as exc:
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_ERROR,
                    content=ReactAgentOutput(
                        type=ReactAgentOutput.ERROR,
                        error=str(exc),
                    ),
                )
                return

            # 2-4. Execute tools (using ToolExecuteNode)

            tool_results: list[ToolExecuteNodeOutputModel] = []

            async for stream_output in self._tool_execute_node.invoke(
                tool_calls=function_calls,
                parent_react_messages=input_item_list,
                loop_index=None,
                parallel=False,
            ):
                if stream_output.status == StreamOutputModel.STATUS_STREAMING:
                    # Yield output during tool execution
                    tool_exec_output = stream_output.content
                    yield StreamOutputModel(
                        status=StreamOutputModel.STATUS_STREAMING,
                        content=ReactAgentOutput(
                            type=ReactAgentOutput.TOOL_CALL,
                            tool_name=tool_exec_output.tool_call.name,
                            content=tool_exec_output,
                        ),
                    )
                elif stream_output.status == StreamOutputModel.STATUS_COMPLETED:
                    # Save results on completion
                    tool_results = stream_output.content  # list[ToolExecuteNodeOutputModel]

            yield StreamOutputModel(
                status=StreamOutputModel.STATUS_STREAMING,
                content=ReactAgentOutput(
                    type=ReactAgentOutput.TOOL_RESULT,
                    content=tool_results,
                ),
            )

            # 2-5. Create function_call_output array
            function_call_outputs: list[FunctionCallOutputItemParam] = []
            for result in tool_results:
                # output_str = PydanticUtil.get_json_str(result, "content")

                # Create instance using FunctionCallOutputItemParam
                function_call_output_item: FunctionCallOutputItemParam = (
                    FunctionCallOutputItemParam(
                        type="function_call_output",
                        call_id=result.tool_call.call_id,
                        output=self._serialize_function_output(result.content),
                        status=FunctionCallStatus.completed,
                    )
                )

                # Convert to dict format and add to function_call_outputs (for API request)
                function_call_outputs.append(function_call_output_item)

                # Add to input_item_list (via ItemParam)
                input_item_list.append(ItemParam(root=function_call_output_item))

            # 2-6. Build follow-up request
            # Get response.id
            response_id = response.id

            # Don't check as some models don't support response.id
            # if not isinstance(response_id, str) or not response_id:
            #     raise ValueError("response.id is required for follow-up loop.")

            # Build follow-up request
            current_request = self._build_request(
                request=agent_input.request,
                previous_response_id=response_id,
                tool_call_outputs=function_call_outputs,
                max_tool_calls=max_tool_calls,
                thread_id=agent_input.thread_id,
            )

    def _serialize_function_output(self, output: Any) -> str:
        """Stringify tool output for function_call_output."""
        if isinstance(output, str):
            return output
        try:
            return json.dumps(output, ensure_ascii=False)
        except TypeError:
            return json.dumps(str(output), ensure_ascii=False)

    def _build_instructions(self, user_instructions: str | None, thread_id: str | None) -> str:
        """Concatenate system prompt, file information, and user-specified instructions.

        Args:
            user_instructions: User-specified instructions (may be None)
            thread_id: Thread ID (may be None)

        Returns:
            Concatenated instructions string

        """
        # Use system prompt as base
        instructions_parts = [self._system_prompt]

        # Add file information (always output <available_files> tag)
        file_paths = []
        if thread_id:
            try:
                file_list = self._thread_file_logic.list_files(thread_id=thread_id)
                if file_list.files:
                    file_paths = [
                        str(
                            self._thread_file_logic.resolve_download_path(
                                thread_id=thread_id,
                                relative_path=file_item.relative_path,
                            ).absolute()
                        )
                        for file_item in file_list.files
                    ]
            except Exception:
                # Continue processing even if file retrieval fails
                pass

        # Create available_files section (always output)
        if file_paths:
            available_files_section = (
                "<available_files>\n" + "\n".join(file_paths) + "\n</available_files>"
            )
        else:
            available_files_section = "<available_files></available_files>"

        instructions_parts.append(available_files_section)

        # Add user-specified instructions if present
        if user_instructions:
            instructions_parts.append(
                f"<additional_instructions>\n{user_instructions}\n</additional_instructions>"
            )

        # Concatenate with newlines
        return "\n\n".join(instructions_parts)

    def _build_request(
        self,
        *,
        request: CreateResponseBody,
        previous_response_id: str | None,
        tool_call_outputs: list[FunctionCallOutputItemParam] | None,
        max_tool_calls: int,
        thread_id: str | None,
    ) -> CreateResponseBody:
        """Build initial or follow-up request.

        If response_id is None, builds initial request; otherwise builds follow-up request.
        For follow-up requests, inherits all settings from initial request (tools, tool_choice, model, etc.)
        and adds previous_response_id and input.

        Args:
            request: Original request (CreateResponseBody).
            previous_response_id: Previous response.id. None for initial request.
            tool_call_outputs: Input items array for follow-up request.
                              Usually contains tool execution results with type="function_call_output".
                              None for initial request.
            max_tool_calls: Tool call limit value.
            thread_id: Thread ID.

        Returns:
            Request to send to provider (CreateResponseBody).

        """
        # Copy based on original request (inherit all settings)
        built = CopyUtil.deep_copy(request)

        if tool_call_outputs is not None:
            # For follow-up request, set previous_response_id and input
            built.previous_response_id = previous_response_id
            built.input = tool_call_outputs

        # Concatenate instructions (system prompt + file info + user-specified instructions)
        built.instructions = self._build_instructions(request.instructions, thread_id)

        # Common settings
        built.max_tool_calls = max_tool_calls
        built.stream = None
        built.stream_options = None
        return built

    def _validate_max_tool_calls(
        self,
        *,
        max_tool_calls: int,
        executed: int,
        next_count: int,
    ) -> int:
        """Check max_tool_calls limit.

        Raises error if executed + next_count exceeds max_tool_calls.

        Args:
            max_tool_calls: Tool call limit value.
            executed: Number of calls executed so far.
            next_count: Number of calls scheduled for next execution.

        Returns:
            Sum of executed + next_count (updated executed count).

        Raises:
            MaxToolCallsExceeded: If max_tool_calls limit is exceeded.

        """
        # Check limit
        new_total = executed + next_count
        if new_total > max_tool_calls:
            raise MaxToolCallsExceeded(
                f"max_tool_calls exceeded: used={new_total}, limit={max_tool_calls}"
            )

        return new_total

    def _resolve_max_tool_calls(self, *, request: CreateResponseBody) -> int:
        """Resolve max_tool_calls limit value.

        Gets max_tool_calls from request, uses DEFAULT_MAX_TOOL_CALLS if not specified.

        Args:
            request: Request (CreateResponseBody).

        Returns:
            Resolved max_tool_calls limit value.

        Raises:
            ValueError: If max_tool_calls has invalid value.

        """
        value = request.max_tool_calls
        if value is None:
            return self.DEFAULT_MAX_TOOL_CALLS
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"max_tool_calls must be an integer greater than 0: {value}")
        return value

    def _get_input(
        self,
        *,
        request: CreateResponseBody,
    ) -> list[ItemParam]:
        """Convert request input to ItemParam list.

        Args:
            request: CreateResponseBody object

        Returns:
            List of ItemParam

        """
        if request.input is None:
            return []

        if isinstance(request.input, list):
            # Return as-is if list[ItemParam]
            return request.input

        # Wrap as UserMessageItemParam if str
        user_message = UserMessageItemParam(
            type="message",
            role="user",
            content=[InputTextContentParam(type="input_text", text=request.input)],
        )
        return [ItemParam(root=user_message)]


class MaxToolCallsExceeded(ValueError):
    """Exception raised when tool call limit is exceeded."""



