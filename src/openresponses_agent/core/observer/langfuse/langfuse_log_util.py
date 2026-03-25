"""Langfuse logging utilities."""

from __future__ import annotations

from typing import Any

from langfuse.decorators import langfuse_context

from openresponses_agent.core.logger import LoggerFactory
from openresponses_impl_core.models.openresponses_models import (
    CreateResponseBody,
    ResponseResource,
)
from openresponses_agent.utils.copy_util import CopyUtil


class LangfuseLogUtil:
    """Utility helpers for emitting Langfuse-friendly logs."""

    _logger = LoggerFactory.get("LangfuseLogUtil")

    @staticmethod
    def sanitize_model_parameters(model_parameters: Any) -> Any:
        """Sanitize `model_parameters` for Langfuse.

        Langfuse only accepts primitive types or one-dimensional arrays, so the method falls back to strings otherwise.
        """
        if not isinstance(model_parameters, dict):
            return model_parameters

        allowed_scalar = (str, int, float, bool)
        sanitized: dict[str, Any] = {}

        for key, value in model_parameters.items():
            try:
                if isinstance(value, allowed_scalar) or (
                    isinstance(value, list) and all(isinstance(v, allowed_scalar) for v in value)
                ):
                    sanitized[key] = value
                else:
                    sanitized[key] = str(value)
            except Exception:
                sanitized[key] = str(value)

        return sanitized

    @staticmethod
    def map_responses_usage(usage: Any) -> Any:
        """Map Responses API usage into the format expected by Langfuse."""
        if not isinstance(usage, dict):
            return usage

        mapped = CopyUtil.deep_copy(usage)

        if "prompt_tokens" not in mapped and "input_tokens" in mapped:
            mapped["prompt_tokens"] = mapped.get("input_tokens")
        if "completion_tokens" not in mapped and "output_tokens" in mapped:
            mapped["completion_tokens"] = mapped.get("output_tokens")

        if "prompt_tokens_details" not in mapped and "input_tokens_details" in mapped:
            mapped["prompt_tokens_details"] = mapped.get("input_tokens_details")
        if "completion_tokens_details" not in mapped and "output_tokens_details" in mapped:
            mapped["completion_tokens_details"] = mapped.get("output_tokens_details")

        return mapped

    @classmethod
    def update_generation_metadata(
        cls,
        *,
        response: ResponseResource,
        request_payload: CreateResponseBody,
    ) -> None:
        """Update the current Langfuse observation with metadata.

        Args:
            response: ResponseResource returned by the provider.
            request_payload: Original CreateResponseBody payload.
        """
        try:
            # Build model_parameters from the request payload
            model_parameters_dict = request_payload.model_dump(mode="json", exclude_none=True)
            # Drop fields that are unnecessary for Langfuse logging
            model_parameters_dict.pop("input", None)
            model_parameters_dict.pop("tools", None)
            model_parameters_dict.pop("instructions", None)

            # Sanitize and record
            safe_params = cls.sanitize_model_parameters(model_parameters_dict)
            mapped_usage = cls.map_responses_usage(response.usage)
            langfuse_context.update_current_observation(
                model=response.model,
                usage=mapped_usage,
                model_parameters=safe_params,
            )
        except Exception:
            cls._logger.exception("Failed to update Langfuse generation metadata.")
