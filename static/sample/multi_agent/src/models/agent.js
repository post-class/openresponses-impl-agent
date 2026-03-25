import { SettingsModel } from "./settings.js";
import { UuidUtil } from "../utils/uuid_util.js";


export class AgentModel {
  
  static build_default_instructions(agentName, otherAgentNames) {
    const normalizedName = typeof agentName === "string" && agentName.trim() ? agentName.trim() : "Agent";
    const members = Array.isArray(otherAgentNames)
      ? otherAgentNames.filter((name) => typeof name === "string" && name.trim()).map((name) => name.trim())
      : [];
    if (members.length === 0) {
      return `Your name is ${normalizedName}. No other members exist.`;
    }
    return `Your name is ${normalizedName}. Additional members: ${members.join(", ")}.`;
  }

  
  static create_default_settings(agentName, otherAgentNames) {
    const defaults = SettingsModel.createDefault();
    defaults.instructions = AgentModel.build_default_instructions(agentName, otherAgentNames);
    return SettingsModel.normalize(defaults);
  }

  
  static create(name, otherAgentNames = []) {
    const now = new Date().toISOString();
    const settings = AgentModel.create_default_settings(name, otherAgentNames);
    return {
      id: UuidUtil.generateTimestampedId(),
      name,
      checked: true,
      created_at: now,
      updated_at: now,
      settings,
      persisted_settings: JSON.parse(JSON.stringify(settings)),
      instructions_auto: true,
      event_logs: [],
    };
  }

  
  static normalize_event_log(raw) {
    return {
      run_id: raw && typeof raw.run_id === "string" ? raw.run_id : "",
      created_at:
        raw && typeof raw.created_at === "string" ? raw.created_at : new Date().toISOString(),
      event_name: raw && typeof raw.event_name === "string" ? raw.event_name : "message",
      status: raw && typeof raw.status === "string" ? raw.status : "streaming",
      payload:
        raw && typeof raw.payload === "object" && raw.payload !== null
          ? JSON.parse(JSON.stringify(raw.payload))
          : raw && typeof raw.payload === "string"
            ? raw.payload
            : null,
    };
  }

  
  static normalize(raw) {
    const name =
      raw && typeof raw.name === "string" && raw.name.trim().length > 0 ? raw.name.trim() : "Agent";
    const settings = SettingsModel.normalize(raw && raw.settings);
    const persistedSettings = SettingsModel.normalize(
      raw && raw.persisted_settings ? raw.persisted_settings : settings
    );
    return {
      id: raw && typeof raw.id === "string" ? raw.id : UuidUtil.generateTimestampedId(),
      name,
      checked: raw && typeof raw.checked === "boolean" ? raw.checked : true,
      created_at:
        raw && typeof raw.created_at === "string" ? raw.created_at : new Date().toISOString(),
      updated_at:
        raw && typeof raw.updated_at === "string" ? raw.updated_at : new Date().toISOString(),
      settings,
      persisted_settings: persistedSettings,
      instructions_auto:
        raw && typeof raw.instructions_auto === "boolean" ? raw.instructions_auto : false,
      event_logs: Array.isArray(raw && raw.event_logs)
        ? raw.event_logs.map((entry) => AgentModel.normalize_event_log(entry))
        : [],
    };
  }

  
  static normalize_list(rawList) {
    if (!Array.isArray(rawList)) {
      return [];
    }
    return rawList.map((entry) => AgentModel.normalize(entry));
  }

  
  static refresh_auto_instructions(agents) {
    const normalized = AgentModel.normalize_list(agents);
    const allNames = normalized.map((agent) => agent.name);
    normalized.forEach((agent) => {
      if (!agent.instructions_auto) {
        return;
      }
      const otherNames = allNames.filter((name) => name !== agent.name);
      const nextInstructions = AgentModel.build_default_instructions(agent.name, otherNames);
      agent.settings.instructions = nextInstructions;
      agent.persisted_settings.instructions = nextInstructions;
    });
    return normalized;
  }
}
