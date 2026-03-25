from __future__ import annotations

from openresponses_agent.core.app_globals import AppGlobals
from openresponses_agent.utils.openresponses_util import OpenResponsesUtil
from openresponses_impl_core.client.base_responses_client import BaseResponsesClient
from openresponses_impl_core.client.client_factory import ClientFactory as CoreClientFactory
from openresponses_impl_core.models.openresponses_models import CreateResponseBody


class AppClientFactory:
    """Application-level LLM client factory.

    Preserves the existing `CreateResponseBody` interface while delegating to `openresponses_impl_core.ClientFactory`.

    Note:
        `openresponses_agent.models` re-exports `openresponses_impl_core.models`, so type compatibility is maintained.
    """

    @staticmethod
    def create_client(
        *,
        request: CreateResponseBody,
    ) -> BaseResponsesClient:
        """Create an LLM client that matches the incoming request.

        Args:
            request: CreateResponseBody instance.

        Returns:
            BaseResponsesClient implementation.

        Raises:
            ValueError: When the model string is missing or unsupported.
        """
        environments = AppGlobals.get_environments()

        # Ensure the model field is present
        if not request.model:
            raise ValueError("model must be provided.")

        parsed_model = OpenResponsesUtil.parse_model_string(request.model)

        # Azure OpenAI
        if parsed_model.vendor == "openai" and parsed_model.deployment_platform == "azure":
            return CoreClientFactory.create_client(
                vendor="openai",
                model=parsed_model.model,
                deployment_platform="azure",
                api_key=environments.azure_openai_api_key,
                endpoint=environments.azure_openai_endpoint,
                api_version=environments.azure_openai_api_version,
            )

        # Native OpenAI (deployment_platform == "openai" or None)
        if parsed_model.vendor == "openai" and (
            parsed_model.deployment_platform == "openai" or parsed_model.deployment_platform is None
        ):
            return CoreClientFactory.create_client(
                vendor="openai",
                model=parsed_model.model,
                deployment_platform="openai",
                api_key=environments.openai_api_key,
            )

        raise ValueError(
            f"Unsupported vendor/deployment_platform combination: vendor={parsed_model.vendor}, deployment_platform={parsed_model.deployment_platform}. "
            "Supported: vendor=openai with deployment_platform=azure or deployment_platform=openai/None."
        )
