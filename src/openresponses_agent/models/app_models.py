from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict


class StreamOutputModel(BaseModel):
    """Unified model for streaming output.

    Attributes:
        STATUS_STREAMING: Constant indicating streaming in progress
        STATUS_COMPLETED: Constant indicating completion
        STATUS_ERROR: Constant indicating error
        status: Current status
        content: Output content

    """

    model_config = ConfigDict(frozen=True)

    STATUS_STREAMING: ClassVar[str] = "streaming"
    STATUS_COMPLETED: ClassVar[str] = "completed"
    STATUS_ERROR: ClassVar[str] = "error"

    status: str
    content: Any


class AvailableToolsModel(BaseModel):
    """Model for returning information about available tools.

    Attributes:
        local_tools: List of detailed information about built-in tools
        openai_org_tools: List of tool information provided by OpenAI organization
        azure_openai_org_tools: List of tool information provided by Azure OpenAI organization

    """

    local_tools: list[dict[str, Any]]

    # https://developers.openai.com/api/docs/guides/tools?tool-type=web-search
    openai_org_tools: list[dict[str, Any]]

    # https://learn.microsoft.com/ja-jp/azure/foundry/openai/how-to/web-search
    azure_openai_org_tools: list[dict[str, Any]]
