import { AppConstants } from "../../constants/app_constants.js";


export class HttpClient {
  
  static normalizeBaseUrl(baseUrl) {
    const candidate = typeof baseUrl === "string" ? baseUrl.trim() : "";
    if (!candidate) {
      return AppConstants.apiBaseUrl;
    }
    return candidate.replace(/\/+$/, "");
  }

  
  static normalizeEndpointUrl(endpointUrl) {
    const candidate = typeof endpointUrl === "string" ? endpointUrl.trim() : "";
    if (!candidate) {
      return AppConstants.agentInvokeEndpoint;
    }

    if (candidate.startsWith("/") && !candidate.startsWith(AppConstants.apiBaseUrl)) {

      const basePath = AppConstants.apiBaseUrl.replace(/\/api$/, "");
      return basePath ? `${basePath}${candidate}` : candidate;
    }
    
    return candidate;
  }
}
