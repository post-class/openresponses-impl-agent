"""Langfuse observability integration."""

from __future__ import annotations

from langfuse.decorators import langfuse_context

from openresponses_agent.core.app_globals import AppGlobals
from openresponses_agent.core.logger import LoggerFactory


class LangfuseObservabilityService:
    """Configure the Langfuse context for decorator-based tracing."""

    def __init__(self) -> None:
        """Initialize Langfuse client configuration."""
        self._logger = LoggerFactory.get(self.__class__.__name__)

        # Retrieve environment variables from AppGlobals
        environments = AppGlobals.get_environments()

        self._enabled = bool(
            environments.langfuse_secret_key
            and environments.langfuse_public_key
            and environments.langfuse_host
        )

        if self._enabled:
            langfuse_context.configure(
                public_key=environments.langfuse_public_key,
                secret_key=environments.langfuse_secret_key,
                host=environments.langfuse_host,
            )
            self._logger.info("Langfuse tracing is enabled.")
        else:
            self._logger.info("Langfuse tracing is disabled because credentials are incomplete.")

    def flush(self) -> None:
        """Flush pending Langfuse traces."""
        if self._enabled:
            langfuse_context.flush()
