import { MessageModel } from "./message.js";
import { UuidUtil } from "../utils/uuid_util.js";
import { AgentModel } from "./agent.js";


export class ThreadModel {
  
  static create(title = "New Thread") {
    const now = new Date().toISOString();
    return {
      id: UuidUtil.generateTimestampedId(),
      title,
      created_at: now,
      updated_at: now,
      user_messages: [],
      agents: AgentModel.refresh_auto_instructions([AgentModel.create("Agent 1")]),
    };
  }

  
  static normalize(raw) {
    const normalized = {
      id: raw && typeof raw.id === "string" ? raw.id : UuidUtil.generateTimestampedId(),
      title:
        raw && typeof raw.title === "string" && raw.title.trim().length > 0
          ? raw.title
          : "New Thread",
      created_at:
        raw && typeof raw.created_at === "string" ? raw.created_at : new Date().toISOString(),
      updated_at:
        raw && typeof raw.updated_at === "string" ? raw.updated_at : new Date().toISOString(),
      user_messages: Array.isArray(raw && raw.user_messages)
        ? raw.user_messages.map((message) => MessageModel.normalize(message))
        : [],
      agents: AgentModel.refresh_auto_instructions(
        Array.isArray(raw && raw.agents) && raw.agents.length > 0
          ? raw.agents
          : [AgentModel.create("Agent 1")]
      ),
    };
    return normalized;
  }

  
  static normalize_list(rawList) {
    if (!Array.isArray(rawList)) {
      return [];
    }
    return rawList
      .map((entry) => ThreadModel.normalize(entry))
      .sort((left, right) => new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime());
  }

  
  static derive_title_from_text(text) {
    const normalized = typeof text === "string" ? text.trim() : "";
    if (!normalized) {
      return "New Thread";
    }
    return normalized.length > 18 ? `${normalized.slice(0, 18)}...` : normalized;
  }
}
