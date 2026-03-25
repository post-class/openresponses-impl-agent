from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from openresponses_impl_core.models.openresponses_models import CreateResponseBody


class ReactAgentInput(BaseModel):
    request: CreateResponseBody
    thread_id: str | None = None


class ReactAgentOutput(BaseModel):
    """Output model emitted by the ReAct agent.

    Provides a unified schema for streaming events.
    """

    # Event type constants
    AI_RESPONSE: ClassVar[str] = "ai_response"
    TOOL_CALL: ClassVar[str] = "tool_call"
    TOOL_RESULT: ClassVar[str] = "tool_result"
    FINAL_RESPONSE: ClassVar[str] = "final_response"
    ERROR: ClassVar[str] = "error"

    type: str = Field(
        description="Event type (ai_response, tool_call, tool_result, final_response, error)"
    )
    content: Any | None = Field(
        default=None,
        description="Event payload, either text or JSON",
    )
    tool_name: str | None = Field(
        default=None,
        description="Executed tool name (tool_call/tool_result events)",
    )
    tool_result: Any | None = Field(
        default=None,
        description="Tool execution result (tool_result events)",
    )
    error: str | None = Field(
        default=None,
        description="Error message (error events)",
    )
    response: Any | None = Field(
        default=None,
        description="AI response payload (ai_response/final_response events)",
    )
