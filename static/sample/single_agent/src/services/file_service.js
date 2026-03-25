import { HttpClient } from "./api/http_client.js";


export class FileService {
  
  static buildEndpointUrl(baseUrl, path, params) {
    const normalizedBaseUrl = HttpClient.normalizeBaseUrl(baseUrl);
    const searchParams = new URLSearchParams(params);
    return `${normalizedBaseUrl}${path}?${searchParams.toString()}`;
  }

  
  static async throwResponseError(response) {
    let payload = null;
    try {
      payload = await response.json();
    } catch {
      try {
        payload = { detail: await response.text() };
      } catch {
        payload = null;
      }
    }
    const detail = payload && typeof payload.detail === "string" ? payload.detail : "";
    throw new Error(detail || `HTTP ${response.status}: request failed`);
  }

  
  static async fetchThreadFiles(baseUrl, threadId) {
    const endpoint = FileService.buildEndpointUrl(baseUrl, "/file/list", {
      thread_id: threadId,
    });
    const response = await fetch(endpoint, {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    });
    if (!response.ok) {
      await FileService.throwResponseError(response);
    }
    return response.json();
  }

  
  static async uploadThreadFiles(baseUrl, threadId, files) {
    const endpoint = FileService.buildEndpointUrl(baseUrl, "/file/upload", {
      thread_id: threadId,
    });
    const formData = new FormData();
    files.forEach((file) => {
      if (file instanceof File) {
        formData.append("files", file, file.name);
      }
    });

    const response = await fetch(endpoint, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      await FileService.throwResponseError(response);
    }
    return response.json();
  }

  
  static async deleteThreadFile(baseUrl, threadId, relativePath) {
    const endpoint = FileService.buildEndpointUrl(baseUrl, "/file/delete", {
      thread_id: threadId,
      relative_path: relativePath,
    });
    const response = await fetch(endpoint, {
      method: "DELETE",
      headers: {
        Accept: "application/json",
      },
    });
    if (!response.ok) {
      await FileService.throwResponseError(response);
    }
    return response.json();
  }

  
  static buildThreadFileDownloadUrl(baseUrl, threadId, relativePath) {
    return FileService.buildEndpointUrl(baseUrl, "/file/download", {
      thread_id: threadId,
      relative_path: relativePath,
    });
  }
}
