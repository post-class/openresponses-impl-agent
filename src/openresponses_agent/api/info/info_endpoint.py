from __future__ import annotations

from fastapi import APIRouter
from langfuse.decorators import observe

from openresponses_agent.core.configs import AppConfig
from openresponses_agent.models.app_models import AvailableToolsModel
from openresponses_agent.services.info.info_service import InfoService


class InfoEndpoint:
    """API endpoint that exposes metadata such as available tools.

    Note:
        Structured to support multi-user usage without sharing state.
    """

    def __init__(self) -> None:
        """Initialize InfoEndpoint."""

    def build_router(self) -> APIRouter:
        """Build the FastAPI router for this endpoint.

        Returns:
            APIRouter: Configured router.
        """
        router = APIRouter(tags=["info"])
        router.add_api_route(
            "/info/available-tools",
            self.get_available_tools,
            methods=["GET", "POST"],
            response_model=AvailableToolsModel,
        )
        router.add_api_route(
            "/info/config",
            self.get_config,
            methods=["GET"],
            response_model=AppConfig,
        )
        return router

    @observe(
        capture_input=True,
        capture_output=True,
        name="InfoEndpoint.get_available_tools",
    )
    async def get_available_tools(self) -> AvailableToolsModel:
        """Return metadata about all available tools.

        Returns:
            AvailableToolsModel: Catalog containing local, OpenAI, and Azure OpenAI tools.
        """
        info_service = InfoService()
        return info_service.get_available_tools()

    @observe(
        capture_input=True,
        capture_output=True,
        name="InfoEndpoint.get_config",
    )
    async def get_config(self) -> AppConfig:
        """Fetch the application configuration.

        Returns:
            AppConfig: Settings defined in `config/app_config.yaml`, including app name, log level, and model list.
        """
        info_service = InfoService()
        return info_service.get_config()
