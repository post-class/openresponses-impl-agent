from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class FunctionToolCall(BaseModel):
    """Internal representation of function_call.

    Attributes:
        call_id: Identifier for the function_call
        name: Tool name (e.g., "get_current_time")
        arguments: JSON-stringified arguments

    """

    model_config = ConfigDict(frozen=True)

    call_id: str = Field(..., description="Identifier for the function_call")
    name: str = Field(..., description="Tool name (e.g., 'get_current_time')")
    arguments: str = Field(..., description="JSON-stringified arguments")
