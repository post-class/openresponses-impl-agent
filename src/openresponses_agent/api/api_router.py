from __future__ import annotations

from fastapi import APIRouter

from openresponses_agent.api.agent.agent_endpoint import AgentEndpoint
from openresponses_agent.api.file.files_endpoint import FilesEndpoint
from openresponses_agent.api.health.health_endpoint import HealthEndpoint
from openresponses_agent.api.info.info_endpoint import InfoEndpoint
from openresponses_agent.api.responses.responses_endpoint import ResponsesEndpoint


class ApiRouterBuilder:
    def __init__(
        self,
        *,
        agent_endpoint: AgentEndpoint,
        files_endpoint: FilesEndpoint,
        health_endpoint: HealthEndpoint,
        info_endpoint: InfoEndpoint,
        responses_endpoint: ResponsesEndpoint,
    ) -> None:
        self._agent_endpoint = agent_endpoint
        self._files_endpoint = files_endpoint
        self._health_endpoint = health_endpoint
        self._info_endpoint = info_endpoint
        self._responses_endpoint = responses_endpoint

    def build(self) -> APIRouter:
        router = APIRouter()
        router.include_router(self._agent_endpoint.build_router())
        router.include_router(self._files_endpoint.build_router())
        router.include_router(self._health_endpoint.build_router())
        router.include_router(self._info_endpoint.build_router())
        router.include_router(self._responses_endpoint.build_router())
        return router
