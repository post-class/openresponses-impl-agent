import { AppConstants } from "../constants/app_constants.js";
import { HttpClient } from "./api/http_client.js";


export class ConfigService {
  
  static async fetchConfig(baseUrl) {
    const normalizedBaseUrl = HttpClient.normalizeBaseUrl(baseUrl);
    const endpoint = `${normalizedBaseUrl}/info/config`;
    const response = await fetch(endpoint, {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: request failed`);
    }

    return response.json();
  }

  
  static async fetchConfigByUrl() {
    const response = await fetch(AppConstants.configEndpoint, {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: request failed`);
    }

    return response.json();
  }

  
  static normalizeAvailableModels(payload) {
    const raw = payload && Array.isArray(payload.available_models) ? payload.available_models : [];
    return raw
      .filter((entry) => typeof entry === "string" && entry.trim().length > 0)
      .map((entry) => entry.trim());
  }
}
