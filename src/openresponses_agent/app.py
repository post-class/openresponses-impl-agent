from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from openresponses_agent.api.agent.agent_endpoint import AgentEndpoint
from openresponses_agent.api.api_router import ApiRouterBuilder
from openresponses_agent.api.file.files_endpoint import FilesEndpoint
from openresponses_agent.api.health.health_endpoint import HealthEndpoint
from openresponses_agent.api.info.info_endpoint import InfoEndpoint
from openresponses_agent.api.responses.responses_endpoint import ResponsesEndpoint
from openresponses_agent.core.app_globals import AppGlobals
from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.core.middleware.request_response_logging_middleware import (
    RequestResponseLoggingMiddleware,
)
from openresponses_agent.core.observer.langfuse.langfuse_observability_service import (
    LangfuseObservabilityService,
)


class AppFactory:
    def create(self) -> FastAPI:
        AppGlobals.initialize()
        config = AppGlobals.get_config()
        LoggerFactory.configure(config.app_log_level)
        logger = LoggerFactory.get(self.__class__.__name__)
        logger.info("Starting open-responses-agent application")

        langfuse_service = LangfuseObservabilityService()

        agent_endpoint = AgentEndpoint()
        files_endpoint = FilesEndpoint()
        health_endpoint = HealthEndpoint()
        info_endpoint = InfoEndpoint()
        responses_endpoint = ResponsesEndpoint()
        api_router_builder = ApiRouterBuilder(
            agent_endpoint=agent_endpoint,
            files_endpoint=files_endpoint,
            health_endpoint=health_endpoint,
            info_endpoint=info_endpoint,
            responses_endpoint=responses_endpoint,
        )

        app = FastAPI(title=config.app_name)
        app.add_middleware(
            RequestResponseLoggingMiddleware,
            body_limit=config.request_log_body_limit,
        )

        app.include_router(
            api_router_builder.build(),
            prefix=f"/{config.app_name}/api",
        )

        static_dir = Path(__file__).resolve().parents[2] / "static"
        app.mount(
            f"/{config.app_name}",
            StaticFiles(directory=str(static_dir), html=True),
            name="static",
        )

        favicon_path = Path(__file__).resolve().parents[2] / "static" / "favicon.ico"

        @app.get("/favicon.ico", include_in_schema=False)
        async def favicon() -> FileResponse:
            return FileResponse(favicon_path)

        @app.on_event("startup")
        async def startup_event() -> None:
            logger.info("Application startup complete")

        @app.on_event("shutdown")
        async def shutdown_event() -> None:
            logger.info("Shutting down application...")
            langfuse_service.flush()
            logger.info("Application shutdown complete")

        return app


def create_app() -> FastAPI:
    return AppFactory().create()
