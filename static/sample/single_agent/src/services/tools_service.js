import { AppConstants } from "../constants/app_constants.js";


export class ToolsService {
  
  static createToolKey(tool) {
    if (!tool || typeof tool !== "object") {
      return "";
    }

    const type = typeof tool.type === "string" ? tool.type.trim() : "";
    if (!type) {
      return "";
    }

    if (type !== "function") {
      return `type:${type}`;
    }

    const name = typeof tool.name === "string" ? tool.name.trim() : "";
    return name ? `function:${name}` : "";
  }

  
  static resolveAvailableToolsUrl() {
    return AppConstants.availableToolsEndpoint;
  }

  
  static async fetchAvailableTools() {
    const endpoint = ToolsService.resolveAvailableToolsUrl();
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

  
  static normalizeToolsForRequest(tools) {
    if (!Array.isArray(tools)) {
      return [];
    }

    return tools.flatMap((tool) => {
      if (!tool || typeof tool !== "object") {
        return [];
      }

      const type = typeof tool.type === "string" ? tool.type.trim() : "";
      if (!type) {
        return [];
      }

      if (type !== "function") {
        return [{ type }];
      }

      const name = typeof tool.name === "string" ? tool.name.trim() : "";
      if (name.length > 0) {
        return [{ ...tool, type, name }];
      }
      return [];
    });
  }

  
  static parseToolsJson(toolsJson) {
    const source = typeof toolsJson === "string" ? toolsJson.trim() : "";
    if (!source) {
      return [];
    }

    let parsed = null;
    try {
      parsed = JSON.parse(source);
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      throw new Error(`Provide tools as a JSON array: ${message}`);
    }

    if (!Array.isArray(parsed)) {
      throw new Error("Provide tools as a JSON array.");
    }

    return ToolsService.normalizeToolsForRequest(parsed);
  }

  
  static formatToolsJson(tools) {
    return JSON.stringify(ToolsService.normalizeToolsForRequest(tools), null, 2);
  }

  
  static resolveToolKeys(tools) {
    return ToolsService.normalizeToolsForRequest(tools)
      .map((tool) => ToolsService.createToolKey(tool))
      .filter((key) => key.length > 0);
  }

  
  static resolveToolSelectionOptions(availableTools) {
    const groups = [
      {
        source: "local_tools",
        sourceLabel: "Local",
        tools:
          availableTools && Array.isArray(availableTools.local_tools)
            ? availableTools.local_tools
            : [],
      },
      {
        source: "openai_org_tools",
        sourceLabel: "OpenAI",
        tools:
          availableTools && Array.isArray(availableTools.openai_org_tools)
            ? availableTools.openai_org_tools
            : [],
      },
      {
        source: "azure_openai_org_tools",
        sourceLabel: "Azure OpenAI",
        tools:
          availableTools && Array.isArray(availableTools.azure_openai_org_tools)
            ? availableTools.azure_openai_org_tools
            : [],
      },
    ];

    const optionMap = new Map();
    groups.forEach((group) => {
      group.tools.forEach((tool) => {
        const normalizedTools = ToolsService.normalizeToolsForRequest([tool]);
        if (normalizedTools.length === 0) {
          return;
        }

        const requestTool = normalizedTools[0];
        const key = ToolsService.createToolKey(requestTool);
        if (!key || optionMap.has(key)) {
          return;
        }

        optionMap.set(key, {
          key,
          label: requestTool.type === "function" ? requestTool.name : requestTool.type,
          description: typeof tool.description === "string" ? tool.description.trim() : "",
          source: group.source,
          sourceLabel: group.sourceLabel,
          requestTool,
        });
      });
    });

    return Array.from(optionMap.values());
  }

  
  static ensureWebSearchPreviewTool(tools) {
    const normalized = ToolsService.normalizeToolsForRequest(tools);
    const hasPreview = normalized.some((tool) => tool.type === "web_search_preview");
    if (hasPreview) {
      return normalized;
    }
    return [...normalized, { type: "web_search_preview" }];
  }

  
  static resolveToolsPayload(availableTools) {
    if (!availableTools) {
      return [];
    }
    const localTools =
      availableTools && Array.isArray(availableTools.local_tools) ? availableTools.local_tools : [];
    const orgTools =
      availableTools && Array.isArray(availableTools.azure_openai_org_tools)
        ? availableTools.azure_openai_org_tools
        : [];
    const rawTools = localTools.concat(orgTools);
    return ToolsService.ensureWebSearchPreviewTool(rawTools);
  }
}
