
export class MessageModel {
  
  static create({ role, text, status = "completed" }) {
    return {
      id: MessageModel.createId(),
      role,
      text,
      created_at: new Date().toISOString(),
      status,
    };
  }

  
  static createUser(text) {
    return MessageModel.create({
      role: "user",
      text,
      status: "completed",
    });
  }

  
  static createAssistant(text, status = "streaming") {
    return MessageModel.create({
      role: "assistant",
      text,
      status,
    });
  }

  
  static normalize(raw) {
    return {
      id: raw && typeof raw.id === "string" ? raw.id : MessageModel.createId(),
      role: raw && typeof raw.role === "string" ? raw.role : "assistant",
      text: raw && typeof raw.text === "string" ? raw.text : "",
      created_at:
        raw && typeof raw.created_at === "string" ? raw.created_at : new Date().toISOString(),
      status: raw && typeof raw.status === "string" ? raw.status : "completed",
    };
  }

  
  static createId() {
    if (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function") {
      return globalThis.crypto.randomUUID();
    }
    return `msg-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  }
}
