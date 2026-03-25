from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import yaml
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """Container for every application-level configuration value."""

    # Application basics
    app_name: str = Field(default="open-responses-agent", description="Application name")
    app_log_level: str = Field(default="INFO", description="Log level")
    request_log_body_limit: int = Field(
        default=2000, description="Maximum request body size captured in logs"
    )

    # File paths
    agent_prompts_file: str = Field(
        default="config/prompts/agent_prompts.yaml",
        description="Path to the agent prompts file",
    )
    skills_dir: str = Field(default="config/skills", description="Directory containing skill definitions")

    # AI model settings
    available_models: list[str] = Field(default_factory=list, description="List of supported AI models")
    openai_multimodal_tool_model_defalt: str = Field(
        description="Default model used by the OpenAI multimodal tool"
    )

    _instance: ClassVar[AppConfig | None] = None
    _config_file_path: ClassVar[str] = "config/app_config.yaml"

    @classmethod
    def load(cls, config_file_path: str | None = None) -> AppConfig:
        """Load settings from a YAML file.

        Args:
            config_file_path: Optional path to the config file (defaults to the standard path).

        Returns:
            AppConfig: Parsed configuration instance.

        """
        if config_file_path is None:
            config_file_path = cls._config_file_path

        # Resolve the path relative to the project root
        project_root = cls._resolve_project_root()
        full_path = project_root / config_file_path

        if not full_path.exists():
            # Return defaults when the file does not exist
            return cls()

        with open(full_path, encoding="utf-8") as f:
            config_data = yaml.safe_load(f) or {}

        return cls(**config_data)

    @classmethod
    def get_instance(cls) -> AppConfig:
        """Return the singleton instance, loading it on the first call.

        Returns:
            AppConfig: Shared configuration instance.

        """
        if cls._instance is None:
            cls._instance = cls.load()
        return cls._instance

    @classmethod
    def reload(cls, config_file_path: str | None = None) -> AppConfig:
        """Reload the configuration from disk.

        Args:
            config_file_path: Optional config path override.

        Returns:
            AppConfig: Newly loaded configuration.

        """
        cls._instance = cls.load(config_file_path)
        return cls._instance

    @staticmethod
    def _resolve_project_root() -> Path:
        """Resolve the absolute project root directory.

        This file lives at src/openresponses_agent/core/configs.py, so the root is three levels up.
        """
        return Path(__file__).resolve().parents[3]


class AppConfigFactory:
    """Factory helpers for AppConfig."""

    @staticmethod
    def create(config_file_path: str | None = None) -> AppConfig:
        """Instantiate a brand-new AppConfig.

        Args:
            config_file_path: Optional config path override.

        Returns:
            AppConfig: Fresh configuration instance.

        """
        return AppConfig.load(config_file_path)

    @staticmethod
    def get_instance() -> AppConfig:
        """Return the shared singleton instance.

        Returns:
            AppConfig: Shared configuration.

        """
        return AppConfig.get_instance()
