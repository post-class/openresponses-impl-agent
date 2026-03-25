"""Langfuse trace utilities."""

from __future__ import annotations

from typing import Any

from langfuse.decorators import langfuse_context

from openresponses_agent.core.logger import LoggerFactory


class LangfuseTraceUtil:
    """Utility helpers for manipulating Langfuse trace names."""

    _logger = LoggerFactory.get("LangfuseTraceUtil")
    _MAX_NAME_LENGTH = 120

    @staticmethod
    def update_trace_name_from_input(input_value: Any) -> None:
        """Extract the latest user message and use it as the trace name."""
        message = LangfuseTraceUtil._extract_user_message(input_value)
        if not message:
            return
        name = LangfuseTraceUtil._normalize_trace_name(message)
        if not name:
            return
        try:
            langfuse_context.update_current_trace(name=name)
        except Exception:
            LangfuseTraceUtil._logger.exception("Failed to update Langfuse trace name.")

    @staticmethod
    def _extract_user_message(input_value: Any) -> str | None:
        if isinstance(input_value, str):
            return input_value.strip() or None

        if isinstance(input_value, list):
            for item in reversed(input_value):
                message = LangfuseTraceUtil._extract_from_item(item)
                if message:
                    return message

        return None

    @staticmethod
    def _extract_from_item(item: Any) -> str | None:
        item_type = LangfuseTraceUtil._read_attr(item, "type")
        role = LangfuseTraceUtil._read_attr(item, "role")
        if item_type != "message" or role != "user":
            return None

        content = LangfuseTraceUtil._read_attr(item, "content")
        return LangfuseTraceUtil._extract_text_from_content(content)

    @staticmethod
    def _extract_text_from_content(content: Any) -> str | None:
        if isinstance(content, str):
            return content.strip() or None

        if isinstance(content, list):
            for part in content:
                part_type = LangfuseTraceUtil._read_attr(part, "type")
                if part_type not in ("input_text", "text", None):
                    continue
                text_value = LangfuseTraceUtil._read_attr(part, "text")
                if isinstance(text_value, str) and text_value.strip():
                    return text_value.strip()

        if isinstance(content, dict):
            text_value = content.get("text")
            if isinstance(text_value, str) and text_value.strip():
                return text_value.strip()

        return None

    @staticmethod
    def _read_attr(value: Any, key: str) -> Any:
        if isinstance(value, dict):
            return value.get(key)
        # Pydantic RootModels store the payload under `.root`, so inspect it when present.
        root = getattr(value, "root", None)
        if root is not None:
            if isinstance(root, dict):
                return root.get(key)
            return getattr(root, key, None)
        return getattr(value, key, None)

    @staticmethod
    def _normalize_trace_name(message: str) -> str:
        normalized = " ".join(message.split())
        if len(normalized) <= LangfuseTraceUtil._MAX_NAME_LENGTH:
            return normalized
        trimmed = normalized[: LangfuseTraceUtil._MAX_NAME_LENGTH - 3].rstrip()
        return f"{trimmed}..."
