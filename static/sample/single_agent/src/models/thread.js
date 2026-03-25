import { MessageModel } from "./message.js";
import { UuidUtil } from "../utils/uuid_util.js";


export class ThreadModel {
  
  static create(title = "New Thread") {
    const now = new Date().toISOString();
    return {
      id: ThreadModel.createId(),
      title,
      created_at: now,
      updated_at: now,
      messages: [],
    };
  }

  
  static normalize(raw) {
    const normalized = {
      id: raw && typeof raw.id === "string" ? raw.id : ThreadModel.createId(),
      title:
        raw && typeof raw.title === "string" && raw.title.trim().length > 0
          ? raw.title
          : "New Thread",
      created_at:
        raw && typeof raw.created_at === "string" ? raw.created_at : new Date().toISOString(),
      updated_at:
        raw && typeof raw.updated_at === "string" ? raw.updated_at : new Date().toISOString(),
      messages: Array.isArray(raw && raw.messages)
        ? raw.messages.map((message) => MessageModel.normalize(message))
        : [],
    };

    if (normalized.messages.length > 0 && (!raw || typeof raw.updated_at !== "string")) {
      normalized.updated_at =
        normalized.messages[normalized.messages.length - 1].created_at || normalized.updated_at;
    }

    return normalized;
  }

  
  static normalizeList(rawList) {
    if (!Array.isArray(rawList)) {
      return [];
    }

    return rawList
      .map((rawThread) => ThreadModel.normalize(rawThread))
      .sort((left, right) => new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime());
  }

  
  static deriveTitleFromText(text) {
    const normalized = typeof text === "string" ? text.trim() : "";
    if (!normalized) {
      return "New Thread";
    }
    return normalized.length > 18 ? `${normalized.slice(0, 18)}...` : normalized;
  }

  
  static createId() {
    return UuidUtil.generateTimestampedId();
  }
}
