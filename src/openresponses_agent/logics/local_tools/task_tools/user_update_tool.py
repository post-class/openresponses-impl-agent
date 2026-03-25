"""Tool that communicates progress and plans to the user."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Literal

from langfuse.decorators import observe
from pydantic import BaseModel, Field

from openresponses_agent.core.logger import LoggerFactory
from openresponses_agent.logics.local_tools.local_tool_base import (
    LocalToolBase,
)
from openresponses_agent.logics.local_tools.local_tool_common import (
    LOCAL_TOOL_NAME_PREFIX,
)
from openresponses_agent.models.app_models import StreamOutputModel

_logger = LoggerFactory.get("UserUpdateTool")


class PlanStepModel(BaseModel):
    """Describe a single step within the task plan."""

    step_number: int = Field(..., ge=1, description="Step number (starting at 1)")
    tool_name: str = Field(..., description="Tool name to execute (e.g., read_file, search_files)")
    description: str = Field(..., description="Human-readable description of the step")
    status: Literal["completed", "in_progress", "pending"] = Field(
        ..., description="Current state of the step"
    )


class UserUpdateTool(LocalToolBase):
    """Tool that reports the overall plan and current status back to the user.

    Provides an OpenAI Responses API-compatible schema.
    """

    def get_tool_name(self) -> str:
        """Return the tool name."""
        return LOCAL_TOOL_NAME_PREFIX + "user_update"

    def get_tool_spec(self) -> dict[str, object]:
        """Return the tool specification."""

        tool_spec: dict[str, object] = {
            "type": "function",
            "name": self.get_tool_name(),
            "description": """
A tool to communicate the overall plan and current progress/status to the user during tool execution.

<Usage Timing>
- MUST be used `every time` before or simultaneously with tool_call execution.
- Do NOT use user_update when executing final_answer.

<Parameter Descriptions>
- overall_plan:
    - Array of task plan steps, where each step is an object with:
        - step_number: Step number (integer, starting from 1)
        - tool_name: Name of the tool to be executed (string, e.g., "read_file", "search_files", "final_answer")
        - description: Description of what this step does (natural language in the language specified by user_language)
        - status: Current status of the step (string, one of: "completed", "in_progress", "pending")
- current_progress:
    - Current progress status (natural language in the language specified by user_language)
    - Include the current step number being executed
    - If the overall plan has been modified, also describe what was changed
- user_language:
    - Language detection result of the user message (e.g., english, japanese)
    - overall_plan and current_progress must be set in this language

<Example_en>
  overall_plan: [
    {
      "step_number": 1,
      "tool_name": "read_file",
      "description": "Retrieve and review error logs",
      "status": "completed"
    },
    {
      "step_number": 2,
      "tool_name": "search_files",
      "description": "Identify the configuration values or code causing the issue",
      "status": "in_progress"
    },
    {
      "step_number": 3,
      "tool_name": "final_answer",
      "description": "Compile and report the solution and steps",
      "status": "pending"
    }
  ]
  
  current_progress:
    Step 1 has been completed. Currently executing Step 2.
    Identifying the source of the error from the logs.
</Example_en>
""",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_language": {
                        "type": "string",
                        "description": "Language detection result of the user message (e.g., english, japanese). overall_plan and current_progress must be set in this language",
                    },
                    "overall_plan": {
                        "type": "array",
                        "description": "Array of task plan steps",
                        "items": {
                            "type": "object",
                            "properties": {
                                "step_number": {
                                    "type": "integer",
                                    "description": "Step number (starting from 1)",
                                },
                                "tool_name": {
                                    "type": "string",
                                    "description": "Name of the tool to be executed (e.g., read_file, search_files, final_answer)",
                                },
                                "description": {
                                    "type": "string",
                                    "description": "Description of what this step does (in the language specified by user_language)",
                                },
                                "status": {
                                    "type": "string",
                                    "enum": ["completed", "in_progress", "pending"],
                                    "description": "Current status of the step",
                                },
                            },
                            "required": ["step_number", "tool_name", "description", "status"],
                            "additionalProperties": False,
                        },
                    },
                    "current_progress": {
                        "type": "string",
                        "description": "Current progress status (natural language in the language specified by user_language)",
                    },
                },
                "required": ["user_language", "overall_plan", "current_progress"],
                "additionalProperties": False,
            },
        }
        return tool_spec

    @observe(
        capture_input=True,
        capture_output=True,
        name="UserUpdateTool.invoke",
    )
    async def invoke(  # type: ignore[override]
        self, overall_plan: list[PlanStepModel], current_progress: str, user_language: str
    ) -> AsyncIterator[StreamOutputModel]:
        """Return the overall plan and current progress to the user.

        Args:
            overall_plan: Ordered list of PlanStepModel entries representing the plan.
            current_progress: Narrative describing the current progress.
            user_language: Language expected by the user.

        Yields:
            StreamOutputModel that wraps status and progress details.
        """
        yield StreamOutputModel(
            status=StreamOutputModel.STATUS_COMPLETED,
            content={},
        )
