from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from langfuse.decorators import observe
from pydantic import BaseModel, Field

from openresponses_agent.logics.local_tools.local_tool_executor import (
    LocalToolExecutor,
)
from openresponses_agent.logics.local_tools.local_tool_loader import LocalToolLoader
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_agent.models.tool_call_models import FunctionToolCall


class ToolExecuteNodeOutputModel(BaseModel):
    """Output model emitted by the tool execution node.

    Attributes:
        role: Message role (usually `"tool"`).
        tool_call: Tool invocation metadata.
        content: Result payload emitted by the tool call.
    """

    role: str = Field(..., description="Message role")
    tool_call: FunctionToolCall = Field(..., description="Tool invocation metadata")
    content: Any = Field(..., description="Result payload produced by the tool")


class ToolExecuteNode:
    """Node responsible for executing tools.

    When used as a context manager it manages the lifecycle of MCP sessions.
    """

    def __init__(self, tool_loader: LocalToolLoader):
        """Initialize the node.

        Args:
            tool_loader: Loader that manages tool definitions and mappings.
        """
        self._tool_loader = tool_loader

    # async def __aenter__(self):
    #     """Context manager entry point."""
    #     await self.create_session()
    #     return self

    # async def __aexit__(self, exc_type, exc_val, exc_tb):
    #     """Context manager exit point."""
    #     await self.close_session()
    #     return False

    @observe(
        capture_input=True,
        capture_output=True,
        name="ToolExecuteNode.invoke",
    )
    async def invoke(
        self,
        tool_calls: list[FunctionToolCall],
        parent_react_messages: list,
        loop_index: int | None = None,
        parallel=True,
    ) -> AsyncIterator[StreamOutputModel]:
        """Execute tools based on `tool_calls` and stream `StreamOutputModel` updates.

        Args:
            tool_calls: List of tool invocations to run.
            parent_react_messages: Parent ReAct messages supplied to the executor.
            loop_index: Optional loop index for diagnostics.
            parallel: Execute in parallel when True; sequential otherwise.

        Yields:
            StreamOutputModel: Progress and result updates.
        """
        # Instantiate LocalToolExecutor inside invoke
        tool_executor = LocalToolExecutor(self._tool_loader)

        # Choose execution strategy based on the `parallel` flag
        if parallel:
            async for output in self._invoke_parallel(
                tool_calls, parent_react_messages, tool_executor
            ):
                yield output
        else:
            async for output in self._invoke_sequential(
                tool_calls, parent_react_messages, tool_executor
            ):
                yield output

    async def _invoke_sequential(
        self,
        tool_calls: list[FunctionToolCall],
        parent_react_messages: list,
        tool_executor: LocalToolExecutor,
    ) -> AsyncIterator[StreamOutputModel]:
        """Execute tools sequentially (original logic).

        Args:
            tool_calls: List of tool invocations.
            parent_react_messages: Parent ReAct messages.
            tool_executor: Executor that actually runs the tools.

        Yields:
            StreamOutputModel: Progress and result updates.
        """
        results: list[ToolExecuteNodeOutputModel] = []

        # Process each tool call individually
        for call in tool_calls:
            tool_name = call.name

            if tool_executor.contains(tool_name):
                # Consume AsyncIterator[StreamOutputModel] and convert to strings
                collected_outputs = []
                async for output in tool_executor.invoke(call, parent_react_messages):
                    # Yield streaming output in the expected format
                    yield StreamOutputModel(
                        status=StreamOutputModel.STATUS_STREAMING,
                        content=ToolExecuteNodeOutputModel(
                            role="tool",
                            tool_call=call,
                            content=output,
                        ),
                    )
                    collected_outputs.append(output)

                # Convert the last output content into a string
                if collected_outputs:
                    last_output = collected_outputs[-1]

                    results.append(
                        ToolExecuteNodeOutputModel(
                            role="tool",
                            tool_call=call,
                            content=last_output.content,
                        )
                    )

        # Emit the final results with a completed status
        yield StreamOutputModel(
            status=StreamOutputModel.STATUS_COMPLETED,
            content=results,
        )

    async def _invoke_parallel(
        self,
        tool_calls: list[FunctionToolCall],
        parent_react_messages: list,
        tool_executor: LocalToolExecutor,
    ) -> AsyncIterator[StreamOutputModel]:
        """Execute tools in parallel and stream results as they arrive.

        Args:
            tool_calls: List of tool invocations.
            parent_react_messages: Parent ReAct messages.
            tool_executor: Executor that runs the tools.

        Yields:
            StreamOutputModel: Progress and result updates.
        """
        # Store the final output for each tool
        results: dict[str, ToolExecuteNodeOutputModel] = {}

        # Queue used for streaming outputs
        output_queue: asyncio.Queue[tuple[FunctionToolCall, Any, Exception | None]] = (
            asyncio.Queue()
        )

        # Task that executes a single tool
        async def execute_tool(call: FunctionToolCall) -> None:
            """Execute a single tool and push results into the queue.

            Args:
                call: Tool invocation metadata.
            """
            try:
                if tool_executor.contains(call.name):
                    collected_outputs = []
                    async for output in tool_executor.invoke(call, parent_react_messages):
                        # Push each streaming output into the queue
                        await output_queue.put((call, output, None))
                        collected_outputs.append(output)

                    if collected_outputs:
                        results[call.call_id] = ToolExecuteNodeOutputModel(
                            role="tool",
                            tool_call=call,
                            content=collected_outputs[-1].content,
                        )
            except Exception as e:
                # Push error into the queue
                await output_queue.put((call, None, e))
            finally:
                # Completion signal
                await output_queue.put((call, None, None))

        # Run all tools in parallel
        tasks = [asyncio.create_task(execute_tool(call)) for call in tool_calls]

        # Completion counter
        completed_count = 0
        total_count = len(tool_calls)

        # Pull outputs from the queue and yield them
        while completed_count < total_count:
            call, output, error = await output_queue.get()

            if output is None and error is None:
                # Completion signal
                completed_count += 1
            elif error is not None:
                # Error handling
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_STREAMING,
                    content=ToolExecuteNodeOutputModel(
                        role="tool",
                        tool_call=call,
                        content=f"Error: {error!s}",
                    ),
                )
            else:
                # Regular output
                yield StreamOutputModel(
                    status=StreamOutputModel.STATUS_STREAMING,
                    content=ToolExecuteNodeOutputModel(
                        role="tool",
                        tool_call=call,
                        content=output,
                    ),
                )

        # Wait for all tasks to finish
        await asyncio.gather(*tasks, return_exceptions=True)

        # Emit aggregated results
        yield StreamOutputModel(
            status=StreamOutputModel.STATUS_COMPLETED,
            content=list(results.values()),
        )
