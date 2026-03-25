import { ApiClient } from "./api/api_client.js";


export class ChatService {
  static STREAM_DEFAULT = true;
  static STREAM_ERROR_MESSAGE = "An error occurred. Check the logs.";

  
  static buildRequestInput(messages, currentMessage) {
    const allowedRoles = new Set(["user", "assistant", "system", "developer"]);
    const items = Array.isArray(messages)
      ? messages
          .filter(
            (message) => message && typeof message.text === "string" && message.text.trim().length > 0
          )
          .map((message) => ({
            type: "message",
            role:
              typeof message.role === "string" && allowedRoles.has(message.role)
                ? message.role
                : "user",
            content: message.text.trim(),
          }))
      : [];

    const trimmedCurrent =
      typeof currentMessage === "string" ? currentMessage.trim() : "";
    if (trimmedCurrent) {
      items.push({
        type: "message",
        role: "user",
        content: trimmedCurrent,
      });
    }

    return items;
  }

  
  static trimString(value) {
    return typeof value === "string" ? value.trim() : "";
  }

  
  static assignIfDefined(target, key, value) {
    if (value !== undefined) {
      target[key] = value;
    }
  }

  
  static parseOptionalString(value, fieldName, options = {}) {
    const trimmed = ChatService.trimString(value);
    if (!trimmed) {
      return options.allowEmpty ? "" : undefined;
    }
    return trimmed;
  }

  
  static parseOptionalNumber(value, fieldName) {
    if (typeof value === "number") {
      if (!Number.isFinite(value)) {
        throw new Error(`${fieldName} must be a number.`);
      }
      return value;
    }
    const trimmed = ChatService.trimString(value);
    if (!trimmed) {
      return undefined;
    }
    const parsed = Number(trimmed);
    if (!Number.isFinite(parsed)) {
      throw new Error(`${fieldName} must be a number.`);
    }
    return parsed;
  }

  
  static parseOptionalInteger(value, fieldName, options = {}) {
    if (typeof value === "number") {
      if (!Number.isFinite(value) || !Number.isSafeInteger(value)) {
        throw new Error(`${fieldName} must be an integer.`);
      }
      if (options.min != null && value < options.min) {
        throw new Error(`${fieldName} must be greater than or equal to ${options.min}.`);
      }
      return value;
    }
    const trimmed = ChatService.trimString(value);
    if (!trimmed) {
      return undefined;
    }
    if (!/^-?\d+$/.test(trimmed)) {
      throw new Error(`${fieldName} must be an integer.`);
    }
    const parsed = Number.parseInt(trimmed, 10);
    if (!Number.isSafeInteger(parsed)) {
      throw new Error(`${fieldName} must be a safe integer.`);
    }
    if (options.min != null && parsed < options.min) {
      throw new Error(`${fieldName} must be greater than or equal to ${options.min}.`);
    }
    return parsed;
  }

  
  static parseOptionalEnum(value, fieldName, allowedValues) {
    const trimmed = ChatService.trimString(value);
    if (!trimmed) {
      return undefined;
    }
    if (!allowedValues.includes(trimmed)) {
      throw new Error(`${fieldName} has an invalid value.`);
    }
    return trimmed;
  }

  
  static parseOptionalBoolean(value, fieldName, options = {}) {
    const trimmed = ChatService.trimString(value);
    if (!trimmed) {
      return options.defaultValue;
    }
    if (trimmed === "true") {
      return true;
    }
    if (trimmed === "false") {
      return false;
    }
    throw new Error(`${fieldName} has an invalid value.`);
  }

  
  static parseOptionalJsonArray(raw, fieldName) {
    const source = typeof raw === "string" ? raw.trim() : "";
    if (!source) {
      return undefined;
    }
    let parsed = null;
    try {
      parsed = JSON.parse(source);
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      throw new Error(`Provide ${fieldName} as a JSON array: ${message}`);
    }
    if (!Array.isArray(parsed)) {
      throw new Error(`Provide ${fieldName} as a JSON array.`);
    }
    return parsed;
  }

  
  static buildRequestSettingsPayload({ settings, tools }) {
    const body = {};
    const stream = ChatService.parseOptionalBoolean(
      settings && settings.stream,
      "stream",
      { defaultValue: ChatService.STREAM_DEFAULT }
    );

    body.stream = stream;
    ChatService.assignIfDefined(
      body,
      "instructions",
      ChatService.parseOptionalString(settings && settings.instructions, "instructions")
    );
    ChatService.assignIfDefined(
      body,
      "tool_choice",
      ChatService.parseOptionalString(settings && settings.tool_choice, "tool_choice")
    );
    ChatService.assignIfDefined(
      body,
      "previous_response_id",
      ChatService.parseOptionalString(
        settings && settings.previous_response_id,
        "previous_response_id"
      )
    );
    ChatService.assignIfDefined(
      body,
      "temperature",
      ChatService.parseOptionalNumber(settings && settings.temperature, "temperature")
    );
    ChatService.assignIfDefined(
      body,
      "top_p",
      ChatService.parseOptionalNumber(settings && settings.top_p, "top_p")
    );
    ChatService.assignIfDefined(
      body,
      "store",
      ChatService.parseOptionalBoolean(settings && settings.store, "store")
    );
    ChatService.assignIfDefined(
      body,
      "parallel_tool_calls",
      ChatService.parseOptionalBoolean(
        settings && settings.parallel_tool_calls,
        "parallel_tool_calls"
      )
    );
    ChatService.assignIfDefined(
      body,
      "truncation",
      ChatService.parseOptionalEnum(settings && settings.truncation, "truncation", [
        "auto",
        "disabled",
      ])
    );
    ChatService.assignIfDefined(
      body,
      "max_output_tokens",
      ChatService.parseOptionalInteger(
        settings && settings.max_output_tokens,
        "max_output_tokens",
        { min: 16 }
      )
    );
    ChatService.assignIfDefined(
      body,
      "max_tool_calls",
      ChatService.parseOptionalInteger(
        settings && settings.max_tool_calls,
        "max_tool_calls",
        { min: 1 }
      )
    );

    const verbosity = ChatService.parseOptionalEnum(
      settings && settings.verbosity,
      "verbosity",
      ["low", "medium", "high"]
    );
    if (verbosity) {
      body.text = {
        verbosity,
      };
    }

    const reasoningEffort = ChatService.parseOptionalEnum(
      settings && settings.reasoning_effort,
      "reasoning effort",
      ["none", "low", "medium", "high", "xhigh"]
    );
    if (reasoningEffort) {
      body.reasoning = {
        effort: reasoningEffort,
      };
    }

    const manualTools = ChatService.parseOptionalJsonArray(
      settings && settings.tools_json,
      "tools"
    );
    if (manualTools !== undefined) {
      body.tools = manualTools;
    } else if (Array.isArray(tools) && tools.length > 0) {
      body.tools = tools;
    }

    return body;
  }

  
  static buildRequestBody({ thread, settings, tools, currentMessage }) {
    const model = ChatService.trimString(settings && settings.model);
    const body = {
      model,
      input: ChatService.buildRequestInput(thread.messages, currentMessage),
      ...ChatService.buildRequestSettingsPayload({ settings, tools }),
    };

    const threadId = ChatService.trimString(thread && thread.id);
    if (threadId) {
      body.metadata = {
        thread_id: threadId,
      };
    }

    return body;
  }

  
  static isStreamingRequest(requestBody) {
    return !(requestBody && requestBody.stream === false);
  }

  
  static buildCompletedResponseEvent(response) {
    return {
      type: "response.completed",
      status: "completed",
      response,
    };
  }

  
  static collectEventCandidates(event) {
    if (!event || typeof event !== "object") {
      return [];
    }

    const candidates = [];
    const pushItems = (items) => {
      if (Array.isArray(items)) {
        candidates.push(...items);
      }
    };

    pushItems(event.content);
    pushItems(event.output);

    if (event.content && typeof event.content === "object") {
      candidates.push(event.content);
      pushItems(event.content.content);
      pushItems(event.content.output);
      if (event.content.response && typeof event.content.response === "object") {
        candidates.push(event.content.response);
        pushItems(event.content.response.output);
      }
    }

    if (event.response && typeof event.response === "object") {
      candidates.push(event.response);
      pushItems(event.response.content);
      pushItems(event.response.output);
    }

    if (event.type || event.name) {
      candidates.push(event);
    }

    return candidates;
  }

  
  static extractFinalResponseText(event) {
    if (!event) {
      return "";
    }

    const frontFinalAnswerArguments = ChatService.extractToolArguments(
      event,
      "front_final_answer"
    );
    if (frontFinalAnswerArguments) {
      try {
        const parsed = JSON.parse(frontFinalAnswerArguments);
        if (parsed && typeof parsed.message === "string") {
          return parsed.message;
        }
      } catch (error) {
        return frontFinalAnswerArguments;
      }
    }

    const frontUserUpdateArguments = ChatService.extractToolArguments(
      event,
      "front_user_update"
    );
    if (frontUserUpdateArguments) {
      try {
        const parsed = JSON.parse(frontUserUpdateArguments);
        if (parsed && typeof parsed.current_progress === "string") {
          return parsed.current_progress;
        }
      } catch (error) {

      }
    }

    const finalAnswerArguments = ChatService.extractToolArguments(
      event,
      "local_final_answer"
    );
    if (finalAnswerArguments) {
      try {
        const parsed = JSON.parse(finalAnswerArguments);
        if (parsed && typeof parsed.message === "string") {
          return parsed.message;
        }
      } catch (error) {
        return finalAnswerArguments;
      }
    }

    const assistantMessage = ChatService.extractAssistantMessageText(event);
    if (assistantMessage) {
      return assistantMessage;
    }

    const response = ChatService.extractFinalResponse(event);
    if (!response) {
      return "";
    }

    if (response.output_text && typeof response.output_text === "string") {
      return response.output_text;
    }

    if (response.output_text && typeof response.output_text.text === "string") {
      return response.output_text.text;
    }

    const output = Array.isArray(response.output) ? response.output : [];
    const texts = [];
    output.forEach((entry) => {
      if (!entry || entry.type !== "message" || !Array.isArray(entry.content)) {
        return;
      }
      entry.content.forEach((content) => {
        if (content && content.type === "output_text" && typeof content.text === "string") {
          texts.push(content.text);
        }
      });
    });

    return texts.join("");
  }

  
  static extractFinalResponse(event) {
    if (!event || typeof event !== "object") {
      return null;
    }

    const response =
      (event.content && event.content.type === "final_response" && event.content.response) ||
      (event.type === "response.completed" && event.response) ||
      event.response ||
      null;

    return response && typeof response === "object" ? response : null;
  }

  
  static formatFinalResponseText(text, response) {
    const baseText = typeof text === "string" ? text : "";
    if (!response || typeof response !== "object") {
      return baseText;
    }

    const responseStatus = typeof response.status === "string" ? response.status : "";
    const reason =
      response.incomplete_details && typeof response.incomplete_details.reason === "string"
        ? response.incomplete_details.reason.trim()
        : "";
    if (responseStatus !== "incomplete" || !reason) {
      return baseText;
    }

    if (baseText.trim()) {
      return `${baseText}\nreason: ${reason}`;
    }
    return `reason: ${reason}`;
  }

  
  static extractAssistantMessageText(event) {
    if (!event) {
      return "";
    }
    const items = ChatService.collectEventCandidates(event);
    if (items.length === 0) {
      return "";
    }
    const texts = [];
    items.forEach((item) => {
      if (!item || item.type !== "message" || item.role !== "assistant") {
        return;
      }
      if (Array.isArray(item.content)) {
        item.content.forEach((content) => {
          if (content && typeof content.text === "string") {
            texts.push(content.text);
          }
        });
        return;
      }
      if (item.content && typeof item.content.text === "string") {
        texts.push(item.content.text);
      }
    });
    return texts.join("");
  }

  
  static extractToolArguments(event, toolName) {
    if (!event || !toolName) {
      return "";
    }
    const candidates = ChatService.collectEventCandidates(event);

    for (const candidate of candidates) {
      if (!candidate || typeof candidate !== "object") {
        continue;
      }
      if (candidate.name === toolName && typeof candidate.arguments === "string") {
        return candidate.arguments;
      }
      if (candidate.tool_name === toolName && typeof candidate.arguments === "string") {
        return candidate.arguments;
      }
      if (
        candidate.tool_call &&
        candidate.tool_call.name === toolName &&
        typeof candidate.tool_call.arguments === "string"
      ) {
        return candidate.tool_call.arguments;
      }
      if (
        candidate.content &&
        candidate.content.tool_call &&
        candidate.content.tool_call.name === toolName &&
        typeof candidate.content.tool_call.arguments === "string"
      ) {
        return candidate.content.tool_call.arguments;
      }
    }
    return "";
  }

  
  static async streamResponse({
    thread,
    settings,
    requestBody,
    signal,
    onDelta,
    onComplete,
    onError,
    onEvent,
  }) {
    const resolvedBody = requestBody || ChatService.buildRequestBody({ thread, settings });
    let accumulatedText = "";

    try {
      if (!ChatService.isStreamingRequest(resolvedBody)) {
        const response = settings && settings.endpoint
          ? await ApiClient.createResponseByEndpoint({
              endpointUrl: settings.endpoint,
              body: resolvedBody,
              signal,
            })
          : await ApiClient.createResponse({
              baseUrl: settings.api_base_url,
              body: resolvedBody,
              signal,
            });
        const completedEvent = ChatService.buildCompletedResponseEvent(response);
        if (onEvent) {
          onEvent(completedEvent, completedEvent.type);
        }
        accumulatedText = ChatService.formatFinalResponseText(
          ChatService.extractFinalResponseText(completedEvent),
          ChatService.extractFinalResponse(completedEvent)
        );
        if (onComplete) {
          onComplete(accumulatedText);
        }
        return {
          ok: true,
          text: accumulatedText,
        };
      }

      const streamSource = settings && settings.endpoint
        ? ApiClient.createResponseStreamByEndpoint({
            endpointUrl: settings.endpoint,
            body: resolvedBody,
            signal,
          })
        : ApiClient.createResponseStream({
            baseUrl: settings.api_base_url,
            body: resolvedBody,
            signal,
          });

      for await (const event of streamSource) {
        if (onEvent) {
          onEvent(event, event && typeof event.type === "string" ? event.type : "");
        }

        const finalText = ChatService.formatFinalResponseText(
          ChatService.extractFinalResponseText(event),
          ChatService.extractFinalResponse(event)
        );
        if (finalText) {
          accumulatedText = finalText;
        }

        const eventStatus = event && typeof event.status === "string" ? event.status : "";
        if (eventStatus === "error") {
          const errorMessage =
            event && event.error && typeof event.error.message === "string"
              ? event.error.message
              : event && typeof event.message === "string"
                ? event.message
                : "unknown error";
          if (onError) {
            onError(errorMessage, accumulatedText, event);
          }
          return {
            ok: false,
            text: accumulatedText,
            errorMessage,
          };
        }

        if (finalText) {
          continue;
        }

        if (!event || typeof event.type !== "string") {
          continue;
        }

        if (event.type === "response.output_text.delta") {
          const delta = typeof event.delta === "string" ? event.delta : "";
          accumulatedText += delta;
          if (onDelta) {
            onDelta(delta, accumulatedText, event);
          }
          continue;
        }

        if (event.type === "response.output_text.done" && accumulatedText.length === 0) {
          const text = typeof event.text === "string" ? event.text : "";
          if (text) {
            accumulatedText = text;
            if (onDelta) {
              onDelta(text, accumulatedText, event);
            }
          }
          continue;
        }

        if (event.type === "response.failed") {
          const errorMessage =
            event.error && typeof event.error.message === "string"
              ? event.error.message
              : "unknown error";
          if (onError) {
            onError(errorMessage, accumulatedText, event);
          }
          return {
            ok: false,
            text: accumulatedText,
            errorMessage,
          };
        }
      }

      if (onComplete) {
        onComplete(accumulatedText);
      }

      return {
        ok: true,
        text: accumulatedText,
      };
    } catch (error) {
      if (signal && signal.aborted) {
        throw error;
      }

      const errorMessage = error instanceof Error ? error.message : String(error);
      if (onError) {
        onError(errorMessage, accumulatedText, null);
      }
      return {
        ok: false,
        text: accumulatedText,
        errorMessage,
      };
    }
  }
}
