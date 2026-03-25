

import { FrontToolLoader } from "./front_tool_loader.js";
import { createErrorStreamOutput, StreamOutputStatus } from "./front_tool_models.js";


export const TOOL_EXECUTION_TIMEOUT = 60000; // Normal tool: 60 seconds
_EXECUTION_TIMEOUT_AGENT = 1800000; // Agenttool(*_agent): 30minutes


 {
  
  constructor(toolLoader) {
    this._toolLoader = toolLoader;
  }

  
  contains(toolName) {
    return this._toolLoader.contains(toolName);
  }

  
  async invoke(toolCall, parentReactMessages = []) {

    const toolName = toolCall.name;
    const timeout = toolName.endsWith("_agent")
      ? TOOL_EXECUTION_TIMEOUT_AGENT
      : TOOL_EXECUTION_TIMEOUT;

    try {

      const result = await this._invokeWithTimeout(
        toolCall,
        parentReactMessages,
        timeout
      );
      return result;
    } catch (error) {

      if (error.name === "TimeoutError" || error.message.includes("timeout")) {
        console.warn(
          `Tool execution timed out after ${timeout}ms. tool_name=${toolName}`
        );
        return createErrorStreamOutput({
          status: "error",
          message: `Tool execution timed out after ${timeout / 1000} seconds`,
          tool: toolCall,
          timeout: timeout,
        });
      }

      console.error("FrontToolExecutor.invoke threw an exception.", error);
      return createErrorStreamOutput({
        status: "error",
        message: "An error occurred while executing the tool",
        tool: toolCall,
        exception: error.toString(),
      });
    }
  }

  
  async _invokeWithTimeout(toolCall, parentReactMessages, timeout) {
    return Promise.race([
      this._invoke(toolCall, parentReactMessages),
      this._createTimeoutPromise(timeout),
    ]);
  }

  
  _createTimeoutPromise(timeout) {
    return new Promise((_, reject) => {
      setTimeout(() => {
        const error = new Error(`Tool execution timeout after ${timeout}ms`);
        error.name = "TimeoutError";
        reject(error);
      }, timeout);
    });
  }

  
  async _invoke(toolCall, parentReactMessages) {
    const toolName = toolCall.name;
    const rawArgs = toolCall.arguments;

    let args = {};
    try {
      args = rawArgs ? JSON.parse(rawArgs) : {};
    } catch (error) {

      console.warn(`Failed to parse tool arguments: ${error.message}`);
      args = {};
    }

    console.info(`Tool call received name=${toolName}`);

    if (toolName === "multimodal_agent") {
      args.parent_react_messages = parentReactMessages;
    }

    const toolMapping = this._toolLoader.getToolMapping();
    const func = toolMapping[toolName];
    if (!func) {
      throw new Error(`The requested tool is not available. name=${toolName}`);
    }


    const result = await func(args);
    return result;
  }
}
