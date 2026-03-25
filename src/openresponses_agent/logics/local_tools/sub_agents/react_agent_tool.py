"""Tool that executes a ReAct-style sub-agent."""

from __future__ import annotations

from collections.abc import AsyncIterator

from langfuse.decorators import observe

from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.logics.agents.react_agent.react_agent import ReactAgent
from openresponses_agent.logics.agents.react_agent.react_agent_models import (
    ReactAgentInput,
)
from openresponses_agent.logics.local_tools.local_tool_base import (
    LocalToolBase,
)
from openresponses_agent.logics.local_tools.local_tool_common import (
    LOCAL_TOOL_NAME_PREFIX,
)
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_impl_core.models.openresponses_models import CreateResponseBody


class ReactAgentTool(LocalToolBase):
    """Tool that launches a ReAct-based sub-agent."""

    def get_tool_name(self) -> str:
        """Return the tool name."""
        return LOCAL_TOOL_NAME_PREFIX + "react_sub_agent"

    def get_tool_spec(self) -> dict[str, object]:
        """Return the OpenAI tool specification."""

        tool_spec: dict[str, object] = {
            "type": "function",
            "name": self.get_tool_name(),
            "description": """
A tool to execute a ReAct agent that can use tools iteratively to accomplish complex tasks.
This sub-agent runs independently with its own tool execution loop.

<Usage Timing>
- When you need to delegate a complex task that requires multiple tool calls
- When you need specialized reasoning or tool execution capabilities
- When the task benefits from an independent agent context
</Usage Timing>

<Parameter Descriptions>
- request: A complete OpenAI Responses API compatible request body
  - Must include 'model' field
  - Can include 'input', 'tools', 'instructions', etc.
  - The sub-agent will execute with these parameters
- See CreateResponseBody.
</Parameter Descriptions>

<Important Notes>
- The sub-agent has its own tool execution context
- Results are streamed back as SSE events
- The sub-agent will continue until it reaches a final answer
</Important Notes>
""",
            "parameters": {
                "type": "object",
                "properties": {
                    "request": {
                        "type": "object",
                        "description": "OpenAI Responses API compatible request body for the sub-agent",
                        "properties": {
                            "model": {
                                "type": "string",
                                "description": "The model to use (e.g., 'openai/gpt-5-mini', 'openai/gpt-5-mini:azure')",
                            },
                            "input": {
                                "anyOf": [
                                    {"type": "string"},
                                    {
                                        "type": "array",
                                        "items": {"type": "object", "additionalProperties": True},
                                    },
                                ],
                                "description": "Input messages or items for the sub-agent",
                            },
                            "instructions": {
                                "type": "string",
                                "description": "System instructions for the sub-agent",
                            },
                            "tools": {
                                "type": "array",
                                "description": "Tools available to the sub-agent",
                                "items": {"type": "object", "additionalProperties": True},
                            },
                            "tool_choice": {
                                "anyOf": [
                                    {"type": "string"},
                                    {"type": "object", "additionalProperties": True},
                                ],
                                "description": "Tool choice strategy for the sub-agent (e.g., 'auto', 'none', 'required', or object form)",
                            },
                            "max_tool_calls": {
                                "type": "integer",
                                "description": "Maximum number of tool calls allowed",
                            },
                        },
                        "required": ["model"],
                    }
                },
                "required": ["request"],
                "additionalProperties": False,
            },
        }
        return tool_spec

    @observe(
        capture_input=True,
        capture_output=True,
        name="ReactAgentTool.invoke",
    )
    async def invoke(  # type: ignore[override]
        self,
        request: dict,
    ) -> AsyncIterator[StreamOutputModel]:
        """Execute the ReAct sub-agent.

        Args:
            request: OpenAI Responses API-compatible request dict.

        Yields:
            StreamOutputModel: Emitted for each execution step.
        """
        logger = LoggerFactory.get("ReactAgentTool")
        logger.info("react_sub_agent: starting sub-agent execution")

        try:
            # Build CreateResponseBody from the raw dictionary
            request_body = CreateResponseBody(**request)

            # Build the ReactAgentInput
            logic_input = ReactAgentInput(
                request=request_body,
            )

            # Execute the ReactAgent (streaming)
            react_agent = ReactAgent()

            last_output = StreamOutputModel(
                status=StreamOutputModel.STATUS_STREAMING,
                content=None,
            )

            # Relay each StreamOutputModel emitted by react_agent.invoke()
            async for output in react_agent.invoke(logic_input):
                last_output = output
                yield output
                continue

                # # (Legacy path) Wrap ReactAgentOutput objects with StreamOutputModel if needed
                # if hasattr(output, "model_dump"):
                #     output_dict = output.model_dump(mode="json", exclude_none=True)
                # else:
                #     output_dict = output

                # yield StreamOutputModel(
                #     status=StreamOutputModel.STATUS_STREAMING,
                #     content=output_dict,
                # )

            # Signal completion
            logger.info("react_sub_agent: sub-agent execution completed")
            yield StreamOutputModel(
                status=StreamOutputModel.STATUS_COMPLETED,
                content=last_output.content,
            )

        except Exception as exc:
            logger.error(f"react_sub_agent: error during execution: {exc}")
            yield StreamOutputModel(
                status=StreamOutputModel.STATUS_ERROR,
                content={"message": f"Sub-agent execution failed: {exc!s}"},
            )
