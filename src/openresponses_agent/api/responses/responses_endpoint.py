from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from langfuse.decorators import langfuse_context, observe

from openresponses_agent.core.observer.langfuse.langfuse_trace_util import LangfuseTraceUtil
from openresponses_impl_core.models.openresponses_models import CreateResponseBody
from openresponses_agent.services.responses.responses_service import ResponsesService
from openresponses_agent.services.responses.responses_service_models import ResponsesServiceInput
from openresponses_agent.utils.copy_util import CopyUtil
from openresponses_agent.utils.sse_util import SseUtil


class ResponsesEndpoint:
    def __init__(self) -> None:
        pass

    def build_router(self) -> APIRouter:
        router = APIRouter(tags=["responses"])
        router.add_api_route("/responses", self.create_response, methods=["POST"])
        return router

    async def create_response(self, body: CreateResponseBody):
        service_input = ResponsesServiceInput(request=CopyUtil.deep_copy(body))

        if body.stream:
            return StreamingResponse(
                self._create_response_sse(service_input=service_input),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
            )

        return await self._create_response_non_stream(service_input=service_input)

    @observe(
        capture_input=True,
        capture_output=False,
        name="ResponsesEndpoint.create_response",
    )
    async def _create_response_non_stream(
        self,
        *,
        service_input: ResponsesServiceInput,
    ) -> JSONResponse:
        """Produce a JSON response in non-streaming mode.

        Args:
            service_input: Service-layer input model.

        Returns:
            ResponseResource serialized as JSON.
        """
        LangfuseTraceUtil.update_trace_name_from_input(service_input.request.input)
        service = ResponsesService()
        response = await service.create_response(service_input)
        return JSONResponse(content=response.model_dump(mode="json", exclude_none=True))

    @observe(
        capture_input=True,
        capture_output=False,
        name="ResponsesEndpoint.stream_response_sse",
    )
    async def _create_response_sse(
        self,
        *,
        service_input: ResponsesServiceInput,
    ) -> AsyncIterator[str]:
        """Generate server-sent events in streaming mode.

        Args:
            service_input: Service-layer input model.

        Yields:
            SSE-formatted string events.
        """
        last_payload = None
        try:
            LangfuseTraceUtil.update_trace_name_from_input(service_input.request.input)
            service = ResponsesService()
            async for event in service.create_response_stream(service_input):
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
