from __future__ import annotations

from typing import Any

from langfuse.decorators import observe

from openresponses_agent.core.configs import AppConfig
from openresponses_agent.logics.local_tools.local_tool_loader import (
    LocalToolLoader,
)
from openresponses_agent.models.app_models import AvailableToolsModel


class InfoService:
    """Information service that provides metadata about available tools.

    Note:
        Managed per instance to remain multi-user friendly.
    """

    def __init__(self) -> None:
        """Initialize InfoService."""

    @observe(
        capture_input=True,
        capture_output=True,
        name="InfoService.get_available_tools",
    )
    def get_available_tools(self) -> AvailableToolsModel:
        """Return metadata about every available tool.

        Returns:
            AvailableToolsModel: Structured tool catalog.

        Note:
            - local_tools: Detailed definitions loaded from LocalToolLoader
            - openai_org_tools: Tools provided by the OpenAI organization (per the Using Tools guide)
            - azure_openai_org_tools: Tools exposed by Azure OpenAI (currently `web_search_preview`)

        """
        # Retrieve built-in tool definitions
        tool_loader = LocalToolLoader()
        local_tools = tool_loader.get_all_tool_specs()

        # OpenAI organization tools
        # https://developers.openai.com/api/docs/guides/tools
        openai_org_tools: list[dict[str, Any]] = [
            {
                "type": "web_search",
                "description": "Official OpenAI web search tool. Looks up internet content and feeds it into responses.",
            },
            {
                "type": "mcp",
                "description": "Remote MCP servers. Access external tools and systems through an MCP server.",
            },
            {
                "type": "shell",
                "description": "Shell tool. Execute shell commands on the host or local runtime.",
            },
            {
                "type": "computer",
                "description": "Computer use tool. Enables GUI-driven agent workflows.",
            },
            {
                "type": "computer_use_preview",
                "description": "Preview variant of Computer use for UI-interactive tasks.",
            },
            {
                "type": "image_generation",
                "description": "Official OpenAI image generation tool for creating images from prompts.",
            },
            {
                "type": "file_search",
                "description": "Official OpenAI file search tool. Retrieves relevant data from uploaded files.",
            },
            {
                "type": "tool_search",
                "description": "Tool search. Dynamically loads tool definitions to optimize token usage.",
            },
            {
                "type": "code_interpreter",
                "description": "Official OpenAI code execution tool for scripting and data processing tasks.",
            },
        ]

        # Azure OpenAI tools
        # https://learn.microsoft.com/ja-jp/azure/foundry/openai/how-to/web-search
        azure_openai_org_tools: list[dict[str, Any]] = [
            {
                "type": "web_search_preview",
                "description": "Preview version of the Azure OpenAI web search tool. Searches the internet for response enrichment.",
            }
        ]

        return AvailableToolsModel(
            local_tools=local_tools,
            openai_org_tools=openai_org_tools,
            azure_openai_org_tools=azure_openai_org_tools,
        )

    @observe(
        capture_input=True,
        capture_output=True,
        name="InfoService.get_config",
    )
    def get_config(self) -> AppConfig:
        """Return the application configuration object.

        Returns:
            AppConfig: Configuration singleton backed by `config/app_config.yaml`.

        Note:
            Retrieves the shared singleton instance that caches the parsed config file.
        """
        return AppConfig.get_instance()
