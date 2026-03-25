import { UuidUtil } from "../utils/uuid_util.js";
import { ChatService as BaseChatService } from "./chat_service.js";
import { AggregatedMessageModel } from "../models/aggregated_message.js";


export class MultiAgentChatService {
  static STREAM_ERROR_MESSAGE = BaseChatService.STREAM_ERROR_MESSAGE;

  
  static create_run_id() {
    return UuidUtil.generateTimestampedId();
  }

  
  static sort_timeline_entries(entries) {
    return entries
      .slice()
      .sort((left, right) => {
        const leftTime = new Date(left.created_at).getTime();
        const rightTime = new Date(right.created_at).getTime();
        if (leftTime !== rightTime) {
          return leftTime - rightTime;
        }
        const leftPriority = left.role === "user" ? 0 : 1;
        const rightPriority = right.role === "user" ? 0 : 1;
        if (leftPriority !== rightPriority) {
          return leftPriority - rightPriority;
        }
        const leftOrder = typeof left.agent_order === "number" ? left.agent_order : Number.MAX_SAFE_INTEGER;
        const rightOrder =
          typeof right.agent_order === "number" ? right.agent_order : Number.MAX_SAFE_INTEGER;
        return leftOrder - rightOrder;
      });
  }

  
  static extract_tool_arguments(payload, toolName) {
    if (!payload || typeof payload !== "object" || !toolName) {
      return null;
    }
    const candidates = [];
    const pushItems = (items) => {
      if (Array.isArray(items)) {
        candidates.push(...items);
      }
    };

    pushItems(payload.content);
    pushItems(payload.output);

    if (payload.content && typeof payload.content === "object") {
      candidates.push(payload.content);
      pushItems(payload.content.content);
      pushItems(payload.content.output);
      if (payload.content.response && typeof payload.content.response === "object") {
        candidates.push(payload.content.response);
        pushItems(payload.content.response.output);
      }
    }

    if (payload.response && typeof payload.response === "object") {
      candidates.push(payload.response);
      pushItems(payload.response.content);
      pushItems(payload.response.output);
    }

    if (payload.type || payload.name) {
      candidates.push(payload);
    }

    for (const candidate of candidates) {
      if (!candidate || typeof candidate !== "object") {
        continue;
      }
      if (candidate.name === toolName && typeof candidate.arguments === "string") {
        return {
          arguments: candidate.arguments,
          callId: typeof candidate.call_id === "string" ? candidate.call_id : "",
          type: typeof candidate.type === "string" ? candidate.type : "",
        };
      }
      if (candidate.tool_name === toolName && typeof candidate.arguments === "string") {
        return {
          arguments: candidate.arguments,
          callId: typeof candidate.call_id === "string" ? candidate.call_id : "",
          type: typeof candidate.type === "string" ? candidate.type : "",
        };
      }
      if (
        candidate.tool_call &&
        candidate.tool_call.name === toolName &&
        typeof candidate.tool_call.arguments === "string"
      ) {
        return {
          arguments: candidate.tool_call.arguments,
          callId:
            typeof candidate.tool_call.call_id === "string" ? candidate.tool_call.call_id : "",
          type: typeof candidate.type === "string" ? candidate.type : "",
        };
      }
    }

    return null;
  }

  
  static parse_json_argument(raw) {
    if (typeof raw !== "string") {
      return null;
    }
    const trimmed = raw.trim();
    if (!trimmed) {
      return null;
    }
    try {
      return JSON.parse(trimmed);
    } catch (error) {
      return null;
    }
  }

  
  static format_user_update(updatePayload, fallbackArgs) {
    const lines = [];
    const currentProgress =
      updatePayload && typeof updatePayload.current_progress === "string"
        ? updatePayload.current_progress.trim()
        : "";
    if (currentProgress) {
      lines.push("current_progress");
      lines.push(currentProgress);
    }
    const plan = Array.isArray(updatePayload?.overall_plan) ? updatePayload.overall_plan : [];
    if (lines.length > 0) {
      lines.push("");
    }
    lines.push("overall_plan");
    if (plan.length === 0) {
      lines.push(typeof fallbackArgs === "string" && fallbackArgs.trim() ? fallbackArgs.trim() : "(empty)");
      return lines.join("\n");
    }
    plan.forEach((step) => {
      if (!step || typeof step !== "object") {
        return;
      }
      const status = typeof step.status === "string" ? step.status.trim() : "";
      const toolName = typeof step.tool_name === "string" ? step.tool_name.trim() : "";
      const description = typeof step.description === "string" ? step.description.trim() : "";
      const parts = [];
      if (status) {
        parts.push(`[${status}]`);
      }
      if (toolName) {
        parts.push(toolName);
      }
      if (description) {
        parts.push(`- ${description}`);
      }
      lines.push(parts.join(" "));
    });
    return lines.join("\n");
  }

  
  static summarize_run_output(logs) {
    let accumulatedText = "";
    let finalText = "";
    let status = "streaming";

    logs.forEach((log) => {
      const payload = log ? log.payload : null;
      if (!payload) {
        return;
      }
      const payloadStatus = typeof log.status === "string" ? log.status : "";
      if (payloadStatus === "error") {
        status = "error";
      }
      if (payloadStatus === "completed" && status !== "error") {
        status = "completed";
      }
      const finalResponse = BaseChatService.extractFinalResponse(payload);
      const extractedFinal = BaseChatService.extractFinalResponseText(payload);
      const formattedFinal = MultiAgentChatService.format_final_response_text(
        extractedFinal,
        finalResponse
      );
      if (formattedFinal) {
        finalText = formattedFinal;
        accumulatedText = formattedFinal;
        return;
      }
      if (payload && payload.type === "response.output_text.delta" && typeof payload.delta === "string") {
        accumulatedText += payload.delta;
        return;
      }
      if (
        payload &&
        payload.type === "response.output_text.done" &&
        typeof payload.text === "string" &&
        !accumulatedText
      ) {
        accumulatedText = payload.text;
      }
    });

    return {
      text: finalText || accumulatedText,
      status,
    };
  }

  
  static format_final_response_text(text, response) {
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

  
  static extract_agent_run_messages(agent, agentOrder) {
    if (!agent || !Array.isArray(agent.event_logs)) {
      return [];
    }
    const runMap = new Map();
    agent.event_logs.forEach((log, index) => {
      const runId =
        log && typeof log.run_id === "string" && log.run_id
          ? log.run_id
          : `run-${agent.id || "agent"}-${index}`;
      if (!runMap.has(runId)) {
        runMap.set(runId, []);
      }
      runMap.get(runId).push(log);
    });

    const messages = [];
    runMap.forEach((logs, runId) => {
      const summary = MultiAgentChatService.summarize_run_output(
        logs
          .slice()
          .sort((left, right) => new Date(left.created_at).getTime() - new Date(right.created_at).getTime())
      );
      if (!summary.text) {
        return;
      }
      const lastLog = logs[logs.length - 1];
      messages.push(
        AggregatedMessageModel.create({
          id: `${agent.id}:${runId}`,
          role: "assistant",
          text: summary.text,
          created_at:
            lastLog && typeof lastLog.created_at === "string"
              ? lastLog.created_at
              : new Date().toISOString(),
          status: summary.status,
          speaker_name: agent.name,
          source_agent_id: agent.id,
          run_id: runId,
          agent_order: agentOrder,
        })
      );
    });

    return messages;
  }

  
  static build_display_messages(thread) {
    if (!thread) {
      return [];
    }
    const entries = [];

    const userMessages = Array.isArray(thread.user_messages) ? thread.user_messages : [];
    userMessages.forEach((message) => {
      entries.push(
        AggregatedMessageModel.create({
          id: message.id,
          role: "user",
          text: message.text,
          created_at: message.created_at,
          status: message.status,
        })
      );
    });

    const agents = Array.isArray(thread.agents) ? thread.agents : [];
    agents.forEach((agent, index) => {
      entries.push(...MultiAgentChatService.extract_agent_run_messages(agent, index));
    });

    return MultiAgentChatService.sort_timeline_entries(entries);
  }

  
  static count_display_messages(thread) {
    return MultiAgentChatService.build_display_messages(thread).length;
  }

  
  static build_request_messages(thread) {
    const displayMessages = MultiAgentChatService.build_display_messages(thread);
    return displayMessages
      .filter((entry) => entry && typeof entry.text === "string" && entry.text.trim())
      .map((entry) => {
        if (entry.role === "assistant") {
          const speaker = entry.speaker_name ? `[${entry.speaker_name}] ` : "";
          return {
            role: "assistant",
            text: `${speaker}${entry.text}`.trim(),
            created_at: entry.created_at,
          };
        }
        return {
          role: "user",
          text: entry.text,
          created_at: entry.created_at,
        };
      });
  }

  
  static build_request_body({ thread, agent, tools }) {
    const requestMessages = MultiAgentChatService.build_request_messages(thread);
    const body = {
      model: BaseChatService.trimString(agent && agent.settings && agent.settings.model),
      input: BaseChatService.buildRequestInput(requestMessages, ""),
      ...BaseChatService.buildRequestSettingsPayload({
        settings: agent ? agent.settings : null,
        tools,
      }),
    };

    const threadId = BaseChatService.trimString(thread && thread.id);
    if (threadId) {
      body.metadata = {
        thread_id: threadId,
      };
    }

    return body;
  }

  
  static build_request_headers(requestBody) {
    return {
      "Content-Type": "application/json",
      Accept: BaseChatService.isStreamingRequest(requestBody) ? "text/event-stream" : "application/json",
    };
  }

  
  static extract_stream_entry(payload) {
    if (!payload) {
      return null;
    }

    const payloadType = typeof payload.type === "string" ? payload.type : "";
    const payloadStatus = typeof payload.status === "string" ? payload.status : "";
    if (payloadStatus === "error" || payloadType === "response.failed" || payloadType === "client_error") {
      const message =
        payload && typeof payload.message === "string"
          ? payload.message
          : payload && payload.error && typeof payload.error.message === "string"
            ? payload.error.message
            : MultiAgentChatService.STREAM_ERROR_MESSAGE;
      return {
        key: typeof payload.id === "string" ? payload.id : "",
        output: message || MultiAgentChatService.STREAM_ERROR_MESSAGE,
        subtitle: "error",
      };
    }

    const userUpdate = MultiAgentChatService.extract_tool_arguments(payload, "local_user_update");
    if (userUpdate && userUpdate.arguments) {
      return {
        key: userUpdate.callId,
        output: MultiAgentChatService.format_user_update(
          MultiAgentChatService.parse_json_argument(userUpdate.arguments),
          userUpdate.arguments
        ),
        subtitle: "user_update",
      };
    }

    const finalAnswer = MultiAgentChatService.extract_tool_arguments(payload, "local_final_answer");
    if (finalAnswer && finalAnswer.type !== "tool_result") {
      const parsed = MultiAgentChatService.parse_json_argument(finalAnswer.arguments);
      const output =
        parsed && typeof parsed.message === "string" && parsed.message.trim()
          ? parsed.message.trim()
          : finalAnswer.arguments;
      return {
        key: finalAnswer.callId,
        output,
        subtitle: "final_answer",
      };
    }

    const assistantText = BaseChatService.extractAssistantMessageText(payload);
    if (assistantText) {
      return {
        key: "",
        output: assistantText,
        subtitle: "assistant",
      };
    }

    return null;
  }

  
  static build_stream_entries(thread) {
    if (!thread || !Array.isArray(thread.agents)) {
      return [];
    }
    const entries = [];
    thread.agents.forEach((agent, agentOrder) => {
      const logs = Array.isArray(agent.event_logs) ? agent.event_logs : [];
      logs.forEach((log, index) => {
        const extracted = MultiAgentChatService.extract_stream_entry(log ? log.payload : null);
        if (!extracted || !extracted.output) {
          return;
        }
        entries.push({
          key: extracted.key || `${agent.id}:${log.run_id || index}:${index}`,
          output: extracted.output,
          subtitle: extracted.subtitle,
          speaker_name: agent.name,
          source_agent_id: agent.id,
          run_id: log.run_id || "",
          created_at: log.created_at,
          agent_order: agentOrder,
          status: log.status,
        });
      });
    });

    return entries
      .slice()
      .sort((left, right) => {
        const leftTime = new Date(left.created_at).getTime();
        const rightTime = new Date(right.created_at).getTime();
        if (leftTime !== rightTime) {
          return leftTime - rightTime;
        }
        return left.agent_order - right.agent_order;
      });
  }
}
