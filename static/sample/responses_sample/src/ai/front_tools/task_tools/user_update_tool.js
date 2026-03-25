

import { FrontToolBase } from "../front_tool_base.js";
import { FRONT_TOOL_NAME_PREFIX } from "../front_tool_common.js";
import { createCompletedStreamOutput } from "../front_tool_models.js";






export class UserUpdateTool extends FrontToolBase {
  
  getToolName() {
    return FRONT_TOOL_NAME_PREFIX + "user_update";
  }

  
  getToolSpec() {
    return {
      type: "function",
      name: this.getToolName(),
      description: `
A tool to communicate the overall plan and current progress/status to the user during tool execution.

<Usage Timing>
- MUST be used \`every time\` before or simultaneously with tool_call execution.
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

<Example_ja>
  overall_plan: [
    {
      "step_number": 1,
      "tool_name": "read_file",
      "description": "Get and check the error log",
       },
    {
      "step_number": 2,
      "tool_name": "search_files",
      "description": "Identify the configuration value or code that is causing the problem",
      _progress"
    },
    {
      "step_number": 3,
      "tool_name": "final_answer",
      "description": "Report the solution and steps together",
       }
  ]
  
  current_progress:
    Step 1 is complete. 
</Example_ja>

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
`,
      parameters: {
        type: "object",
        properties: {
          user_language: {
            type: "string",
            description: "Language detection result of the user message (e.g., english, japanese). overall_plan and current_progress must be set in this language",
          },
          overall_plan: {
            type: "array",
            description: "Array of task plan steps",
            items: {
              type: "object",
              properties: {
                step_number: {
                  type: "integer",
                  description: "Step number (starting from 1)",
                },
                tool_name: {
                  type: "string",
                  description: "Name of the tool to be executed (e.g., read_file, search_files, final_answer)",
                },
                description: {
                  type: "string",
                  description: "Description of what this step does (in the language specified by user_language)",
                },
                status: {
                  type: "string",
                  enum: ["completed", "in_progress", "pending"],
                  description: "Current status of the step",
                },
              },
              required: ["step_number", "tool_name", "description", "status"],
              additionalProperties: false,
            },
          },
          current_progress: {
            type: "string",
            description: "Current progress status (natural language in the language specified by user_language)",
          },
        },
        required: ["user_language", "overall_plan", "current_progress"],
        additionalProperties: false,
      },
    };
  }

  
  async invoke(overall_plan, current_progress, user_language) {

    this._validatePlanSteps(overall_plan);
    this._validateString(current_progress, "current_progress");
    this._validateString(user_language, "user_language");

    return createCompletedStreamOutput({});
  }

  
  _validatePlanSteps(steps) {
    if (!Array.isArray(steps)) {
      throw new Error("overall_plan must be an array");
    }

    steps.forEach((step, index) => {
      if (typeof step !== "object" || step === null) {
        throw new Error(`overall_plan[${index}] must be an object`);
      }

      if (typeof step.step_number !== "number" || step.step_number < 1) {
        throw new Error(`overall_plan[${index}].step_number must be a positive integer`);
      }

      if (typeof step.tool_name !== "string" || step.tool_name.trim() === "") {
        throw new Error(`overall_plan[${index}].tool_name must be a non-empty string`);
      }

      if (typeof step.description !== "string" || step.description.trim() === "") {
        throw new Error(`overall_plan[${index}].description must be a non-empty string`);
      }

      const validStatuses = ["completed", "in_progress", "pending"];
      if (!validStatuses.includes(step.status)) {
        throw new Error(
          `overall_plan[${index}].status must be one of: ${validStatuses.join(", ")}`
        );
      }
    });
  }

  
  _validateString(value, paramName) {
    if (typeof value !== "string" || value.trim() === "") {
      throw new Error(`${paramName} must be a non-empty string`);
    }
  }
}
