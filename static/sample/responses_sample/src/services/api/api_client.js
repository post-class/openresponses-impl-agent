import { createOpenResponsesClient, readSseEvents } from "./openresponses_client.js";
import { HttpClient } from "./http_client.js";


export class ApiClient {
  
  static async throwResponseError(response) {
    let payload = null;
    try {
      payload = await response.json();
    } catch {
      try {
        payload = { message: await response.text() };
      } catch {
        payload = null;
      }
    }
    const message = payload && payload.message ? payload.message : `HTTP ${response.status}: request failed`;
    throw new Error(message);
  }

  
  static createClient(baseUrl) {
    return createOpenResponsesClient({
      baseUrl: HttpClient.normalizeBaseUrl(baseUrl),
    });
  }

  
  static async createResponse({ baseUrl, body, signal }) {
    const client = ApiClient.createClient(baseUrl);
    return client.createResponse(body, { signal });
  }

  
  static async createResponseByEndpoint({ endpointUrl, body, signal }) {
    const endpoint = HttpClient.normalizeEndpointUrl(endpointUrl);
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(body),
      signal,
    });

    if (!response.ok) {
      await ApiClient.throwResponseError(response);
    }

    const contentType = response.headers.get("content-type") ?? "";
    if (contentType.includes("text/event-stream")) {
      throw new Error("Expected application/json response.");
    }

    return response.json();
  }
  
  static async *createResponseStream({ baseUrl, body, signal }) {
    const client = ApiClient.createClient(baseUrl);
    for await (const event of client.createResponseStream(body, { signal })) {
      yield event;
    }
  }

  
  static async *createResponseStreamByEndpoint({ endpointUrl, body, signal }) {
    const endpoint = HttpClient.normalizeEndpointUrl(endpointUrl);
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "text/event-stream",
      },
      body: JSON.stringify(body),
      signal,
    });

    if (!response.ok) {
      await ApiClient.throwResponseError(response);
    }

    const contentType = response.headers.get("content-type") ?? "";
    if (!contentType.includes("text/event-stream")) {
      throw new Error("Expected text/event-stream response.");
    }

    if (!response.body) {
      throw new Error("ReadableStream is not available in this environment.");
    }

    for await (const event of readSseEvents(response.body)) {
      if (!event.data) {
        continue;
      }
      if (event.data === "[DONE]") {
        return;
      }
      try {
        yield JSON.parse(event.data);
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        throw new Error(`Failed to parse SSE event JSON: ${message}`);
      }
    }
  }
}
