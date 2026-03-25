from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class LocalToolStreamOutput(BaseModel):
    """Streaming output model emitted by built-in tools.

    Attributes:
        event: Event name.
        content: Event payload.
    """

    event: str
    content: Any

