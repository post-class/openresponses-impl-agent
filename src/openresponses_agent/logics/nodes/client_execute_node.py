from __future__ import annotations

from collections.abc import AsyncIterator
from typing import cast

from langfuse.decorators import observe

from openresponses_impl_core.client.base_responses_client import BaseResponsesClient
from openresponses_impl_core.models.openresponses_models import (
    CreateResponseBody,
    ResponseResource,
)
from openresponses_impl_core.models.response_event_types import ResponseStreamingEvent


class ClientExecuteNode:
    """Node that calls an AI client instance.

    Wraps `BaseResponsesClient.create_response` and returns either streaming or non-streaming results based on `payload.stream`.
    """

    def __init__(self, client: BaseResponsesClient):
        """Initialize the node with a `BaseResponsesClient`.

        Args:
            client: AI client implementation (OpenAI, Azure, etc.).
        """
        self._client = client

    async def invoke(
        self, payload: CreateResponseBody
    ) -> ResponseResource | AsyncIterator[ResponseStreamingEvent]:
        """Execute the AI model based on the incoming payload.

        Args:
            payload: CreateResponseBody that contains model, stream flag, input, and optional instructions.

        Returns:
            ResponseResource when `payload.stream` is False/None, AsyncIterator[ResponseStreamingEvent] when True.
        """
        # Branch depending on the stream flag
        if payload.stream:
            return await self._invoke_stream(payload)
        return await self._invoke_non_stream(payload)

    @observe(
        as_type="generation",
        capture_input=True,
        capture_output=True,
        name="ClientExecuteNode.invoke_non_stream",
    )
    async def _invoke_non_stream(self, payload: CreateResponseBody) -> ResponseResource:
        """Execute the AI model in non-streaming mode."""
        result = await self._client.create_response(payload)
        return cast("ResponseResource", result)

    @observe(
        as_type="generation",
        capture_input=False,
        capture_output=True,
        name="ClientExecuteNode.invoke_stream",
    )
    async def _invoke_stream(
        self, payload: CreateResponseBody
    ) -> AsyncIterator[ResponseStreamingEvent]:
        """Execute the AI model in streaming mode."""
        result = await self._client.create_response(payload)
        return cast("AsyncIterator[ResponseStreamingEvent]", result)
