from __future__ import annotations

from openresponses_impl_core.models.openresponses_models import FunctionCall, ResponseResource
from openresponses_agent.models.tool_call_models import FunctionToolCall


class ToolCallUtil:
    """Utility helpers related to tool invocation.

    Provides extraction logic for `function_call` payloads.
    """

    @staticmethod
    def extract_function_calls_from_response(
        *, response: ResponseResource
    ) -> list[FunctionToolCall]:
        """Extract and normalize `function_call` entries from a response.

        Iterates through `response.output` and finds items that match `type=function_call`.

        Args:
            response: ResponseResource returned by the provider.

        Returns:
            List of normalized `FunctionToolCall` objects, or an empty list when none exist.
        """
        collected: list[FunctionToolCall] = []

        for item in response.output:
            # Access .root because the model is a RootModel
            actual_item = item.root

            # Skip non FunctionCall entries
            if not isinstance(actual_item, FunctionCall):
                continue

            # Convert to our FunctionToolCall model
            collected.append(
                FunctionToolCall(
                    call_id=actual_item.call_id,
                    name=actual_item.name,
                    arguments=actual_item.arguments,
                )
            )

        return collected
