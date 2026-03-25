import { AppConstants } from "../constants/app_constants.js";


export class SettingsModel {
  
  static normalizeRequiredText(raw, fallback) {
    return typeof raw === "string" && raw.trim().length > 0 ? raw.trim() : fallback;
  }

  
  static normalizeOptionalText(raw) {
    if (typeof raw === "number" && Number.isFinite(raw)) {
      return String(raw);
    }
    return typeof raw === "string" ? raw.trim() : "";
  }

  
  static normalizeMultilineText(raw) {
    return typeof raw === "string" ? raw : "";
  }

  
  static normalizeSelect(raw, allowedValues, fallback = "") {
    if (typeof raw !== "string") {
      return fallback;
    }
    const candidate = raw.trim();
    return allowedValues.includes(candidate) ? candidate : fallback;
  }

  
  static createDefault() {
    return {
      api_base_url: AppConstants.apiBaseUrl,
      endpoint: "/api/agent/invoke",
      model: "openai/gpt-5-mini:azure",
      instructions: "",
      tool_choice: "auto",
      stream: "true",
      tools_json: "",
      verbosity: "",
      store: "",
      top_p: "",
      reasoning_effort: "",
      truncation: "",
      temperature: "",
      max_tool_calls: "",
      max_output_tokens: "",
      parallel_tool_calls: "",
      previous_response_id: "",
    };
  }

  
  static normalize(raw) {
    const defaults = SettingsModel.createDefault();
    return {
      api_base_url: SettingsModel.normalizeRequiredText(
        raw && raw.api_base_url,
        defaults.api_base_url
      ),
      endpoint: SettingsModel.normalizeRequiredText(raw && raw.endpoint, defaults.endpoint),
      model: SettingsModel.normalizeRequiredText(raw && raw.model, defaults.model),
      instructions: SettingsModel.normalizeMultilineText(raw && raw.instructions),
      tool_choice: SettingsModel.normalizeSelect(
        raw && raw.tool_choice,
        ["auto", "none", "required"],
        defaults.tool_choice
      ),
      stream: SettingsModel.normalizeSelect(raw && raw.stream, ["true", "false"], defaults.stream),
      tools_json: SettingsModel.normalizeMultilineText(raw && raw.tools_json),
      verbosity: SettingsModel.normalizeSelect(
        raw && raw.verbosity,
        ["low", "medium", "high"]
      ),
      store: SettingsModel.normalizeSelect(raw && raw.store, ["true", "false"]),
      top_p: SettingsModel.normalizeOptionalText(raw && raw.top_p),
      reasoning_effort: SettingsModel.normalizeSelect(
        raw && raw.reasoning_effort,
        ["none", "low", "medium", "high", "xhigh"]
      ),
      truncation: SettingsModel.normalizeSelect(raw && raw.truncation, ["auto", "disabled"]),
      temperature: SettingsModel.normalizeOptionalText(raw && raw.temperature),
      max_tool_calls: SettingsModel.normalizeOptionalText(raw && raw.max_tool_calls),
      max_output_tokens: SettingsModel.normalizeOptionalText(raw && raw.max_output_tokens),
      parallel_tool_calls: SettingsModel.normalizeSelect(
        raw && raw.parallel_tool_calls,
        ["true", "false"]
      ),
      previous_response_id: SettingsModel.normalizeOptionalText(raw && raw.previous_response_id),
    };
  }
}
