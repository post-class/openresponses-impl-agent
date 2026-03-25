

import { FrontToolBase } from "../front_tool_base.js";
import { FRONT_TOOL_NAME_PREFIX } from "../front_tool_common.js";
import { createCompletedStreamOutput } from "../front_tool_models.js";


export class FinalAnswerTool extends FrontToolBase {
  
  getToolName() {
    return FRONT_TOOL_NAME_PREFIX + "final_answer";
  }

  
  getToolSpec() {
    return {
      type: "function",
      name: this.getToolName(),
      description: `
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
    `,
      parameters: {
        type: "object",
        properties: {
          user_language: {
            type: "string",
            description: "Language of the user message (e.g., 'english', 'japanese'). Message must be in this language",
          },
          message: {
            type: "string",
            description: "Message to the user (answer or question). Must be in the language specified by user_language",
          },
          message_type: {
            type: "string",
            enum: ["answer", "question"],
            description: "Message type. 'answer'=final answer, 'question'=question or clarification request",
            default: "answer",
          },
        },
        required: ["user_language", "message"],
        additionalProperties: false,
      },
    };
  }

  
  async invoke(message, user_language, message_type = "answer") {

    this._validateString(message, "message");
    this._validateString(user_language, "user_language");
    
    const validMessageTypes = ["answer", "question"];
    if (!validMessageTypes.includes(message_type)) {
      throw new Error(`message_type must be one of: ${validMessageTypes.join(", ")}`);
    }

    return createCompletedStreamOutput({});
  }

  
  _validateString(value, paramName) {
    if (typeof value !== "string" || value.trim() === "") {
      throw new Error(`${paramName} must be a non-empty string`);
    }
  }
}
