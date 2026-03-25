from __future__ import annotations

from fastapi import APIRouter


class HealthEndpoint:
    def build_router(self) -> APIRouter:
        router = APIRouter(tags=["health"])
        router.add_api_route("/health", self.health, methods=["GET"])
        return router

    async def health(self) -> dict[str, str]:
        return {"status": "ok"}
