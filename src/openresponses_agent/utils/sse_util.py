from __future__ import annotations

import json
from typing import Any


class SseUtil:
    @staticmethod
    def format_event(payload: dict[str, Any]) -> str:
        event_name = payload.get("type", "message")
        serialized = json.dumps(payload, ensure_ascii=False)
        return f"event: {event_name}\ndata: {serialized}\n\n"

    @staticmethod
    def format_done() -> str:
        return "data: [DONE]\n\n"

    @staticmethod
    def format_error(message: str) -> str:
        payload = {"type": "response.failed", "error": {"message": message}}
        return SseUtil.format_event(payload)
