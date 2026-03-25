from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environments(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Temporarily commented out as unused
    # base_url: str = "http://localhost:20000/openresponses_agent"
    # api_base_url: str = "http://localhost:20000/openresponses_agent/api"
    # simple_chat_client_url: str = (
    #     "http://localhost:20000/openresponses_agent/simple_chat/index.html"
    # )

    server_port: int = Field(default=30000, alias="SERVER_PORT")
    attachment_files_base_dir: str = Field(
        default="/tmp/openresponses_agents/", alias="ATTACHMENT_FILES_BASE_DIR"
    )
    azure_openai_endpoint: str | None = Field(default=None, alias="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_key: str | None = Field(default=None, alias="AZURE_OPENAI_API_KEY")
    azure_openai_api_version: str = Field(default="2024-10-21", alias="AZURE_OPENAI_API_VERSION")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    langfuse_secret_key: str | None = Field(default=None, alias="LANGFUSE_SECRET_KEY")
    langfuse_public_key: str | None = Field(default=None, alias="LANGFUSE_PUBLIC_KEY")
    langfuse_host: str | None = Field(default=None, alias="LANGFUSE_HOST")

    # Temporarily commented out as unused
    # default_model: str = "openai/gpt-5-mini:azure"


class EnvironmentsFactory:
    @staticmethod
    def create() -> Environments:
        return Environments()

    @staticmethod
    def resolve_project_root() -> Path:
        return Path(__file__).resolve().parents[3]
