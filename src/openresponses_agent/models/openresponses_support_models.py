from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel, ConfigDict


class ParsedLLMModel(BaseModel):
    """Result of parsing Open Responses model string.

    Format: <vendor>/<model>[:<deployment_platform>]

    Attributes:
        VENDOR_OPENAI: Constant indicating OpenAI vendor
        VENDOR_ANTHROPIC: Constant indicating Anthropic vendor
        VENDOR_GOOGLE: Constant indicating Google vendor
        vendor: Vendor name (e.g., "openai", "anthropic", "google")
        model: Model name (e.g., "gpt-4", "claude-3-5-sonnet-20241022")
        deployment_platform: Deployment platform (e.g., "azure", "bedrock"). Not required for native vendor.

    """

    model_config = ConfigDict(frozen=True)

    VENDOR_OPENAI: ClassVar[str] = "openai"
    VENDOR_ANTHROPIC: ClassVar[str] = "anthropic"
    VENDOR_GOOGLE: ClassVar[str] = "google"

    vendor: str
    model: str
    deployment_platform: str | None
