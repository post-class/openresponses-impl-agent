"""Loader for built-in tool definitions.

Aggregates every tool specification so they can be passed directly to the OpenAI Responses API.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable

from openresponses_agent.logics.local_tools.multimodal_tools.openai_multimodal_tool import (
    OpenaiMultimodalTool,
)
from openresponses_agent.logics.local_tools.task_tools.final_answer_tool import (
    FinalAnswerTool,
)
from openresponses_agent.logics.local_tools.task_tools.user_update_tool import (
    UserUpdateTool,
)
from openresponses_agent.models.app_models import StreamOutputModel


class LocalToolLoader:
    """Manage built-in tool definitions and expose OpenAI-compatible specs.

    Note:
        Instances remain per-request to keep the implementation multi-user safe.
    """

    def __init__(self):
        """Instantiate every built-in tool."""
        # Task-oriented tools
        self.final_answer_tool = FinalAnswerTool()
        self.user_update_tool = UserUpdateTool()

        # Multimodal tools
        self.openai_multimodal_tool = OpenaiMultimodalTool()

        # Lazy import to avoid circular dependencies
        from openresponses_agent.logics.local_tools.sub_agents.react_agent_tool import (
            ReactAgentTool,
        )

        self.react_agent_tool = ReactAgentTool()

        # self._all_tool_specs: dict[str, dict[str, Any]] = {
        #     # Task management tools
        #     self.final_answer_tool.get_tool_name(): self.final_answer_tool.get_tool_spec(),
        #     self.user_update_tool.get_tool_name(): self.user_update_tool.get_tool_spec(),
        # }

        # # Mapping between tool names and their invoke functions
        # self._tool_mapping: dict[str, Callable[..., Awaitable[dict[str, Any]]]] = {
        #     # Task management tools
        #     self.final_answer_tool.get_tool_name(): self.final_answer_tool.invoke,
        #     self.user_update_tool.get_tool_name(): self.user_update_tool.invoke,
        # }

    def get_all_tools(self):
        return [
            self.final_answer_tool,
            self.user_update_tool,
            self.openai_multimodal_tool,
            self.react_agent_tool,
        ]

    def get_all_tool_specs(self) -> list[dict[str, object]]:
        """Return the list of tool specs that comply with the OpenAI Responses API."""
        return [tool.get_tool_spec() for tool in self.get_all_tools()]

    def get_tool_mapping(self) -> dict[str, Callable[..., AsyncIterator[StreamOutputModel]]]:
        """Return a mapping of tool names to their invoke functions."""
        return {tool.get_tool_name(): tool.invoke for tool in self.get_all_tools()}

    # def update_tool_mapping(
    #     self,
    #     tool_name: str,
    #     func: Callable[..., Awaitable[dict[str, Any]]],
    # ) -> None:
    #     """Add or update an entry in the tool mapping.
    #
    #     Args:
    #         tool_name: Name of the tool to add/update.
    #         func: Async function that implements the tool.
    #
    #     Raises:
    #         ValueError: Raised when tool_name is empty.
    #
    #     Note:
    #         Existing tool names will be overwritten.
    #
    #     """
    #     if not tool_name:
    #         raise ValueError("tool_name must not be empty")

    #     self._tool_mapping[tool_name] = func

    # @staticmethod
    # def get_all_tools() -> dict[str, dict[str, Any]]:
    #     """Return a dict containing every built-in tool specification."""
    #     return LocalToolLoader._ALL_TOOLS

    def contains(self, tool_name: str) -> bool:
        """Check whether the requested tool name is available."""
        return any(spec.get("name") == tool_name for spec in self.get_all_tool_specs())


__all__ = ["LocalToolLoader"]
