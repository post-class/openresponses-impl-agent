from __future__ import annotations

from collections.abc import AsyncIterator

from langfuse.decorators import observe

from openresponses_agent.logics.agents.react_agent.react_agent import ReactAgent
from openresponses_agent.logics.agents.react_agent.react_agent_models import ReactAgentInput
from openresponses_agent.models.app_models import StreamOutputModel
from openresponses_agent.services.agent.agent_service_models import AgentServiceInput
from openresponses_agent.utils.copy_util import CopyUtil


class AgentService:
    def __init__(self) -> None:
        pass

    @observe(
        capture_input=True,
        capture_output=False,
        name="AgentService.invoke",
    )
    async def invoke(
        self,
        service_input: AgentServiceInput,
    ) -> AsyncIterator[StreamOutputModel]:
        # Extract thread_id from metadata when available
        thread_id = None
        if service_input.request.metadata:
            thread_id = service_input.request.metadata.root.get("thread_id")

        logic_input = ReactAgentInput(
            request=CopyUtil.deep_copy(service_input.request),
            thread_id=thread_id,
        )
        react_agent = ReactAgent()
        async for event in react_agent.invoke(logic_input):
            # When the ReactAgentOutput has a response payload, strip tools before yielding
            if hasattr(event.content, "response") and event.content.response is not None:
                # Copy the response and blank out the tools list
                response_copy = CopyUtil.deep_copy(event.content.response)
                response_copy.tools = []

                # Copy the event content and replace the response with the sanitized copy
                content_copy = CopyUtil.deep_copy(event.content)
                content_copy.response = response_copy

                # Convert incomplete response statuses into StreamOutputModel errors
                output_status = event.status
                if response_copy.status == "incomplete":
                    output_status = StreamOutputModel.STATUS_ERROR

                # Emit a new StreamOutputModel with the sanitized content
                yield StreamOutputModel(
                    status=output_status,
                    content=content_copy,
                )
            else:
                # Forward events that do not contain a response payload
                yield event
