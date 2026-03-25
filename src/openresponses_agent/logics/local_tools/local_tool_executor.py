"""Executor for built-in tools.

Handles execution flow, timeouts, and error handling.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any

from langfuse.decorators import langfuse_context, observe

from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.logics.local_tools.local_tool_loader import LocalToolLoader
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_agent.models.tool_call_models import FunctionToolCall

# Timeout configuration (seconds)
TOOL_EXECUTION_TIMEOUT = 60.0  # Standard tools: 60 seconds
TOOL_EXECUTION_TIMEOUT_AGENT = 1800.0  # Agent tools (*_agent): 30 minutes


class LocalToolExecutor:
    """Manage execution of built-in tools, including timeouts and error handling."""

    def __init__(self, tool_loader: LocalToolLoader):
        """Initialize the executor with a LocalToolLoader."""
        self._logger = LoggerFactory.get("LocalToolExecutor")
        self._tool_loader = tool_loader

    def contains(self, tool_name: str) -> bool:
        """Return True when the specified tool name is available."""
        return self._tool_loader.contains(tool_name)

    @observe(capture_input=True, capture_output=True, name="LocalToolExecutor.invoke")
    async def invoke(
        self, tool_call: FunctionToolCall, parent_react_messages: list
    ) -> AsyncIterator[StreamOutputModel]:
        """Execute a tool and yield streaming output.

        Args:
            tool_call: Tool invocation metadata.
            parent_react_messages: Parent agent message history.

        Yields:
            StreamOutputModel instances representing progress/results.
        """
        # Determine timeout using the tool name
        tool_name = tool_call.name
        timeout = (
            TOOL_EXECUTION_TIMEOUT_AGENT if tool_name.endswith("_agent") else TOOL_EXECUTION_TIMEOUT
        )

        # Collect outputs for Langfuse logging
        collected_outputs = []

        try:
            # Apply timeout to each streamed chunk
            iterator = self._invoke(tool_call, parent_react_messages)

            while True:
                try:
                    output = await asyncio.wait_for(iterator.__anext__(), timeout=timeout)
                    collected_outputs.append(output)
                    yield output
                except StopAsyncIteration:
                    break

        except TimeoutError:
            # Timeout handling
            self._logger.warning(
                f"Tool execution timed out after {timeout} seconds. tool_name={tool_name}"
            )
            error_output = StreamOutputModel(
                status=StreamOutputModel.STATUS_ERROR,
                content={
                    "status": "error",
                    "message": f"Tool execution timed out after {timeout} seconds.",
                    "tool": tool_call.model_dump(),
                    "timeout": timeout,
                },
            )
            collected_outputs.append(error_output)
            yield error_output

        except Exception as e:
            self._logger.exception("Unexpected error during LocalToolExecutor.invoke.")
            error_output = StreamOutputModel(
                status=StreamOutputModel.STATUS_ERROR,
                content={
                    "status": "error",
                    "message": "Tool execution failed.",
                    "tool": tool_call.model_dump(),
                    "exception": repr(e),
                },
            )
            collected_outputs.append(error_output)
            yield error_output

        # Send Langfuse log entry (input=request, output=collected results)
        try:
            langfuse_context.update_current_observation(
                input=tool_call.model_dump(),
                output=[
                    {"status": out.status, "content": out.content} for out in collected_outputs
                ],
            )
        except Exception:
            # Skip when Langfuse is disabled
            pass

    async def _invoke(
        self, tool_call: FunctionToolCall, parent_react_messages: list
    ) -> AsyncIterator[StreamOutputModel]:
        """Internal helper that iterates over the tool outputs."""
        tool_name = tool_call.name
        raw_args = tool_call.arguments

        # Arguments arrive as normalized JSON strings (handled by ToolCallUtil)
        try:
            args: dict[str, Any] = json.loads(raw_args) if raw_args else {}
        except Exception:
            # Treat unparsable payloads as empty dicts
            args = {}

        self._logger.info(f"Tool call received name={tool_name}")

        # Pass parent messages to sub-agents
        if tool_name == "multimodal_agent":
            args["parent_react_messages"] = parent_react_messages

        # Resolve the tool implementation
        tool_mapping = self._tool_loader.get_tool_mapping()
        func = tool_mapping.get(tool_name)
        if not func:
            raise ValueError(f"Requested tool is not available. name={tool_name}")

        # Execute the tool and forward the streaming outputs
        async for output in func(**args):
            yield output


__all__ = ["TOOL_EXECUTION_TIMEOUT", "TOOL_EXECUTION_TIMEOUT_AGENT", "LocalToolExecutor"]
