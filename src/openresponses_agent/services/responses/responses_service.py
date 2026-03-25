from __future__ import annotations

from collections.abc import AsyncIterator
from typing import cast

from langfuse.decorators import observe

from openresponses_agent.logics.client.app_client_factory import AppClientFactory
from openresponses_agent.services.responses.responses_service_models import ResponsesServiceInput
from openresponses_agent.utils.copy_util import CopyUtil
from openresponses_impl_core.models.openresponses_models import ResponseResource
from openresponses_impl_core.models.response_event_types import ResponseStreamingEvent


class ResponsesService:
    def __init__(self) -> None:
        pass

    @observe(
        capture_input=True,
        capture_output=True,
        name="ResponsesService.create_response",
    )
    async def create_response(
        self,
        service_input: ResponsesServiceInput,
    ) -> ResponseResource:
        """Create a non-streaming response.

        Uses a client provided by `AppClientFactory` to generate the response directly.

        Args:
            service_input: Service-layer input model.

        Returns:
            Final `ResponseResource`.
        """
        # Create a client via AppClientFactory
        client = AppClientFactory.create_client(request=service_input.request)

        # Clone the request and disable streaming
        payload = CopyUtil.deep_copy(service_input.request)
        payload.stream = False

        # Ask the client to generate a response immediately
        result = await client.create_response(payload)

        # Non-streaming payloads return a ResponseResource
        return cast("ResponseResource", result)

    @observe(
        capture_input=True,
        capture_output=False,
        name="ResponsesService.stream_response_sse",
    )
    async def create_response_stream(
        self,
        service_input: ResponsesServiceInput,
    ) -> AsyncIterator[ResponseStreamingEvent]:
        """Create an SSE-compliant streaming response.

        Retrieves a client from `AppClientFactory`, requests a streaming response, and forwards the SSE events.

        Args:
            service_input: Service-layer input model.

        Yields:
            Stream of `ResponseStreamingEvent`.
        """
        # Create a client via AppClientFactory
        client = AppClientFactory.create_client(request=service_input.request)

        # Clone the request and enable streaming
        payload = CopyUtil.deep_copy(service_input.request)
        payload.stream = True

        # Generate the streaming response
        result = await client.create_response(payload)

        # Streaming payloads return an async iterator
        event_stream = cast("AsyncIterator[ResponseStreamingEvent]", result)
        async for event in event_stream:
            yield event
