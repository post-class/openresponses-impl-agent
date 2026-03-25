"""Base class for built-in tools.

Provides abstract base class that all built-in tools should inherit from.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from openresponses_agent.models.app_models import StreamOutputModel


class LocalToolBase(ABC):
    """Abstract base class for built-in tools.

    All built-in tools must inherit from this class and
    implement the 3 abstract methods.
    """

    @abstractmethod
    def get_tool_name(self) -> str:
        """Return tool name.

        Returns:
            Tool name (usually LOCAL_TOOL_NAME_PREFIX + suffix)

        """

    @abstractmethod
    def get_tool_spec(self) -> dict[str, object]:
        """Return tool specification.

        Returns:
            Tool definition dictionary compatible with OpenAI Responses API

        """

    @abstractmethod
    async def invoke(self, *args, **kwargs) -> AsyncIterator[StreamOutputModel]:
        """Execute tool.

        Args:
            *args: Tool-specific positional arguments
            **kwargs: Tool-specific keyword arguments

        Returns:
            Dictionary containing execution results

        """


__all__ = ["LocalToolBase"]
