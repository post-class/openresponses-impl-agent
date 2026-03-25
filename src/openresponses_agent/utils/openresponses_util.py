from __future__ import annotations

import re

from openresponses_agent.models.openresponses_support_models import ParsedLLMModel


class OpenResponsesUtil:
    """Utility class for Open Responses related operations"""

    @staticmethod
    def parse_model_string(model_string: str) -> ParsedLLMModel:
        """Parse Open Responses model string.

        Format: <org>/<model>[:<provider>]

        Args:
            model_string: Model string to parse
                Examples:
                openai/gpt-5-mini:azure
                openai/gpt-5-mini

        Returns:
            ParsedModelString: Model object containing parse results

        Raises:
            ValueError: If format is invalid

        Examples:
            >>> result = OpenResponsesUtil.parse_model_string("openai/gpt-5-mini:azure")
            >>> result.org, result.model, result.provider
            ("openai", "gpt-5-mini", "azure")

            >>> result = OpenResponsesUtil.parse_model_string("openai/gpt-5-mini")
            >>> result.org, result.model, result.provider
            ("openai", "gpt-5-mini", None)

        """
        if not model_string or not model_string.strip():
            raise ValueError("Model string is empty")

        # Regex pattern: <org>/<model>[:<provider>]
        # org: one or more non-slash characters
        # model: one or more non-slash, non-colon characters
        # provider: optional, one or more characters after colon
        pattern = r"^([^/]+)/([^/:]+)(?::(.+))?$"

        match = re.match(pattern, model_string.strip())
        if not match:
            raise ValueError(
                f"Invalid model string format: '{model_string}'. "
                f"Correct format: <org>/<model>[:<provider>]"
            )

        org, model, provider = match.groups()

        # Error if only whitespace
        if not org.strip():
            raise ValueError("org part is empty")
        if not model.strip():
            raise ValueError("model part is empty")
        if provider is not None and not provider.strip():
            raise ValueError("provider part is empty")

        return ParsedLLMModel(
            vendor=org.strip(),
            model=model.strip(),
            deployment_platform=provider.strip() if provider else None,
        )
