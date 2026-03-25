from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import yaml
from pydantic import BaseModel, Field


class PromptConfig(BaseModel):
    """Class for managing prompt configuration"""

    react_agent_system_prompt: str = Field(default="", description="System prompt for ReactAgent")

    _instance: ClassVar[PromptConfig | None] = None
    _config_file_path: ClassVar[str] = "config/prompts/agent_prompts.yaml"

    @classmethod
    def load(cls, config_file_path: str | None = None) -> PromptConfig:
        """Load prompt configuration from YAML file

        Args:
            config_file_path: Path to configuration file (uses default path if omitted)

        Returns:
            PromptConfig: Loaded prompt configuration instance

        """
        if config_file_path is None:
            config_file_path = cls._config_file_path

        # Resolve relative path from project root
        project_root = cls._resolve_project_root()
        full_path = project_root / config_file_path

        if not full_path.exists():
            # Initialize with default values if file doesn't exist
            return cls()

        with open(full_path, encoding="utf-8") as f:
            config_data = yaml.safe_load(f) or {}

        return cls(**config_data)

    @classmethod
    def get_instance(cls) -> PromptConfig:
        """Get singleton instance (loads on first call)

        Returns:
            PromptConfig: Singleton instance of prompt configuration

        """
        if cls._instance is None:
            cls._instance = cls.load()
        return cls._instance

    @classmethod
    def reload(cls, config_file_path: str | None = None) -> PromptConfig:
        """Reload prompt configuration

        Args:
            config_file_path: Path to configuration file (uses default path if omitted)

        Returns:
            PromptConfig: Reloaded prompt configuration instance

        """
        cls._instance = cls.load(config_file_path)
        return cls._instance

    @staticmethod
    def _resolve_project_root() -> Path:
        """Resolve project root directory"""
        # This file is src/openresponses_agent/core/prompt_loader.py, so 3 levels up is root
        return Path(__file__).resolve().parents[3]
