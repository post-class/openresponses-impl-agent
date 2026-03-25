from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langfuse.decorators import langfuse_context, observe

from openresponses_agent.core.observer.langfuse.langfuse_trace_util import LangfuseTraceUtil
from openresponses_impl_core.models.openresponses_models import CreateResponseBody
from openresponses_agent.services.agent.agent_service import AgentService
from openresponses_agent.services.agent.agent_service_models import AgentServiceInput
from openresponses_agent.utils.copy_util import CopyUtil
from openresponses_agent.utils.sse_util import SseUtil


class AgentEndpoint:
    def __init__(self) -> None:
        pass

    def build_router(self) -> APIRouter:
        router = APIRouter(tags=["agent"])
        router.add_api_route("/agent/invoke", self.invoke, methods=["POST"])
        return router

    async def invoke(self, body: CreateResponseBody):
        service_input = AgentServiceInput(request=CopyUtil.deep_copy(body))
        return StreamingResponse(
            self._stream_invoke_sse(service_input=service_input),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
        )

    @observe(
        capture_input=True,
        capture_output=False,
        name="AgentEndpoint._stream_invoke_sse",
    )
    async def _stream_invoke_sse(
        self,
        *,
        service_input: AgentServiceInput,
    ) -> AsyncIterator[str]:
        last_payload = None
        try:
            LangfuseTraceUtil.update_trace_name_from_input(service_input.request.input)
            agent_service = AgentService()
            async for event in agent_service.invoke(service_input):
                payload = event.model_dump(mode="json", exclude_none=True)
                last_payload = payload
                yield SseUtil.format_event(payload)
            if last_payload is not None:
                try:
                    langfuse_context.update_current_observation(output=last_payload)
                except Exception:
                    pass
            yield SseUtil.format_done()
        except Exception as exc:
            error_payload = {"error": str(exc)}
            try:
                langfuse_context.update_current_observation(output=error_payload)
            except Exception:
                pass
            yield SseUtil.format_error(str(exc))
            yield SseUtil.format_done()
