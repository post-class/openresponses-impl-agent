"""Application global variable management."""

from __future__ import annotations

from typing import TYPE_CHECKING

from openresponses_agent.core.configs import AppConfigFactory
from openresponses_agent.core.environments import EnvironmentsFactory

if TYPE_CHECKING:
    from openresponses_agent.core.configs import AppConfig
    from openresponses_agent.core.environments import Environments


class AppGlobals:
    """Class for managing static values shared across the application.

    Initialized once at startup and holds read-only values shared between requests.
    Only immutable values are held to ensure safe use in multi-user environments.
    """

    # Hold static values as class variables
    _environments: Environments | None = None
    _config: AppConfig | None = None

    @classmethod
    def initialize(cls) -> None:
        """Initialize global variables.

        Creates instances of environments and config internally.

        """
        cls._environments = EnvironmentsFactory.create()
        cls._config = AppConfigFactory.create()

    @classmethod
    def get_environments(cls) -> Environments:
        """Get environment variable settings.

        Returns:
            Environments

        Raises:
            RuntimeError: If not initialized

        """
        if cls._environments is None:
            msg = "AppGlobals is not initialized. Call initialize() first."
            raise RuntimeError(msg)
        return cls._environments

    @classmethod
    def get_config(cls) -> AppConfig:
        """Get application configuration.

        Returns:
            AppConfig

        Raises:
            RuntimeError: If not initialized

        """
        if cls._config is None:
            msg = "AppGlobals is not initialized. Call initialize() first."
            raise RuntimeError(msg)
        return cls._config
