"""Tool that returns the final response to the user."""

from __future__ import annotations

from collections.abc import AsyncIterator

from langfuse.decorators import observe

from openresponses_agent.logics.local_tools.local_tool_base import (
    LocalToolBase,
)
from openresponses_agent.logics.local_tools.local_tool_common import (
    LOCAL_TOOL_NAME_PREFIX,
)
from openresponses_agent.models.app_models import StreamOutputModel


class FinalAnswerTool(LocalToolBase):
    """Tool that sends the final answer or question back to the user."""

    def get_tool_name(self) -> str:
        """Return the tool name."""
        return LOCAL_TOOL_NAME_PREFIX + "final_answer"

    def get_tool_spec(self) -> dict[str, object]:
        """Return the tool specification."""

        tool_spec: dict[str, object] = {
            "type": "function",
            "name": self.get_tool_name(),
            "description": """
    A tool to return the final answer to the user.
    You MUST use this tool to finish the conversation.

    <Usage Timing>
    - When the task is completed and you need to report the result to the user
    - When additional information is needed and you need to ask the user a question
    - When no further tool usage is required
    </Usage Timing>

    <Parameter Descriptions>
    - message: Message to the user (answer or question). Must be in the language specified by user_language
    - message_type: Type of message
    - "answer": Final answer (default)
    - "question": Question or clarification request to the user
    - user_language: Language of the user message (e.g., "english", "japanese"). Message must be in this language
    </Parameter Descriptions>
    """,
            "parameters": {
                "type": "object",
                "properties": {
                    "user_language": {
                        "type": "string",
                        "description": "Language of the user message (e.g., 'english', 'japanese'). Message must be in this language",
                    },
                    "message": {
                        "type": "string",
                        "description": "Message to the user (answer or question). Must be in the language specified by user_language",
                    },
                    "message_type": {
                        "type": "string",
                        "enum": ["answer", "question"],
                        "description": "Message type. 'answer'=final answer, 'question'=question or clarification request",
                        "default": "answer",
                    },
                },
                "required": ["user_language", "message"],
                "additionalProperties": False,
            },
        }
        return tool_spec

    @observe(
        capture_input=True,
        capture_output=True,
        name="FinalAnswerTool.invoke",
    )
    async def invoke(  # type: ignore[override]
        self,
        message: str,
        user_language: str,
        message_type: str = "answer",
    ) -> AsyncIterator[StreamOutputModel]:
        """Return the final answer or a follow-up question to the user.

        Args:
            message: Message sent to the user.
            user_language: Language the user expects (e.g., "english").
            message_type: `"answer"` or `"question"`.

        Yields:
            StreamOutputModel conveying completion status and payload.
        """

        yield StreamOutputModel(
            status=StreamOutputModel.STATUS_COMPLETED,
            content={},
        )
