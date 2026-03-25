import { defineStore } from "pinia";
import { SettingsModel } from "../models/settings.js";
import { MessageModel } from "../models/message.js";
import { ThemeService } from "../services/theme_service.js";
import { ToolsService } from "../services/tools_service.js";
import { ChatService as BaseChatService } from "../services/chat_service.js";
import { ThreadModel } from "../models/thread.js";
import { AgentModel } from "../models/agent.js";
import { MultiAgentChatService } from "../services/multi_agent_chat_service.js";
import { LocalStorageService } from "../services/local_storage_service.js";

class AppStoreStateFactory {
  static createDefaultState() {
    return {
      threads: [],
      selectedThreadId: null,
      draftInput: "",
      preferences: {
        theme: ThemeService.getDefaultThemeId(),
      },
      ui: {
        isLoading: false,
        errorMessage: "",
        activeChatLogTab: "stream",
      },
      streaming: {
        isSending: false,
      },
      persistence: {
        hydrated: false,
      },
      activeControllersByAgentId: {},
      availableToolsByBaseUrl: {},
    };
  }

  static createPersistedPayload(store) {
    return {
      threads: JSON.parse(JSON.stringify(store.threads)),
      selectedThreadId: store.selectedThreadId,
      draftInput: store.draftInput,
      preferences: JSON.parse(JSON.stringify(store.preferences)),
    };
  }

  static sortThreads(threads) {
    return threads
      .slice()
      .sort((left, right) => new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime());
  }
}

export const useAppStore = defineStore("multi_agent_pinia", {
  state: () => AppStoreStateFactory.createDefaultState(),
  getters: {
    selectedThread(state) {
      return state.threads.find((thread) => thread.id === state.selectedThreadId) || null;
    },
    selectedThreadAgents() {
      return this.selectedThread && Array.isArray(this.selectedThread.agents)
        ? this.selectedThread.agents
        : [];
    },
    selectedThreadMessages() {
      return MultiAgentChatService.build_display_messages(this.selectedThread);
    },
    selectedThreadStreamEntries() {
      return MultiAgentChatService.build_stream_entries(this.selectedThread);
    },
    selectedThreadFilesApiBaseUrl() {
      const firstAgent = this.selectedThreadAgents.length > 0 ? this.selectedThreadAgents[0] : null;
      return firstAgent && firstAgent.settings
        ? firstAgent.settings.api_base_url
        : SettingsModel.createDefault().api_base_url;
    },
    isSending(state) {
      return state.streaming.isSending;
    },
  },
  actions: {
    initialize(persistedState) {
      const defaults = AppStoreStateFactory.createDefaultState();
      const threads = ThreadModel.normalize_list(persistedState && persistedState.threads);
      const persistedTheme =
        persistedState &&
        persistedState.preferences &&
        typeof persistedState.preferences.theme === "string"
          ? persistedState.preferences.theme
          : defaults.preferences.theme;
      const requestedThreadId =
        persistedState && typeof persistedState.selectedThreadId === "string"
          ? persistedState.selectedThreadId
          : null;

      this.threads = threads;
      this.selectedThreadId = threads.some((thread) => thread.id === requestedThreadId)
        ? requestedThreadId
        : threads.length > 0
          ? threads[0].id
          : null;
      this.draftInput =
        persistedState && typeof persistedState.draftInput === "string"
          ? persistedState.draftInput
          : defaults.draftInput;
      this.preferences = {
        theme: ThemeService.normalizeThemeId(persistedTheme),
      };
      this.ui = defaults.ui;
      this.streaming = defaults.streaming;
      this.persistence = {
        hydrated: true,
      };
      this.activeControllersByAgentId = {};
      this.availableToolsByBaseUrl = {};
      ThemeService.applyTheme(this.preferences.theme);
      this.ensure_thread_exists();
      this.persist_state();
    },
    ensure_thread_exists() {
      if (this.threads.length > 0) {
        if (!this.selectedThreadId) {
          this.selectedThreadId = this.threads[0].id;
        }
        return;
      }
      const thread = ThreadModel.create();
      this.threads = [thread];
      this.selectedThreadId = thread.id;
    },
    create_thread(title = "New Thread") {
      const thread = ThreadModel.create(title);
      this.threads = [thread].concat(this.threads);
      this.selectedThreadId = thread.id;
      this.persist_state();
      return thread;
    },
    select_thread(threadId) {
      const exists = this.threads.some((thread) => thread.id === threadId);
      if (!exists) {
        return;
      }
      this.selectedThreadId = threadId;
      this.persist_state();
    },
    delete_thread(threadId) {
      this.delete_threads([threadId]);
    },
    delete_threads(threadIds) {
      const ids = Array.isArray(threadIds)
        ? Array.from(new Set(threadIds.filter((id) => typeof id === "string" && id.length > 0)))
        : [];
      if (ids.length === 0) {
        return;
      }
      this.threads = AppStoreStateFactory.sortThreads(
        this.threads.filter((thread) => !ids.includes(thread.id))
      );
      if (!this.threads.some((thread) => thread.id === this.selectedThreadId)) {
        this.selectedThreadId = this.threads.length > 0 ? this.threads[0].id : null;
      }
      this.ensure_thread_exists();
      this.persist_state();
    },
    update_draft(value) {
      this.draftInput = typeof value === "string" ? value : "";
      this.persist_state();
    },
    clear_error() {
      this.ui.errorMessage = "";
    },
    
    set_theme(themeId) {
      const applied = ThemeService.applyTheme(themeId);
      this.preferences = {
        theme: applied,
      };
      this.persist_state();
    },
    set_error(message) {
      this.ui.errorMessage = message;
    },
    clear_persisted_app_data() {
      const defaults = AppStoreStateFactory.createDefaultState();
      LocalStorageService.clear();
      this.threads = [];
      this.selectedThreadId = defaults.selectedThreadId;
      this.draftInput = defaults.draftInput;
      this.preferences = JSON.parse(JSON.stringify(defaults.preferences));
      this.ui = JSON.parse(JSON.stringify(defaults.ui));
      this.streaming = JSON.parse(JSON.stringify(defaults.streaming));
      this.persistence = {
        hydrated: true,
      };
      this.activeControllersByAgentId = {};
      this.availableToolsByBaseUrl = {};
      ThemeService.applyTheme(this.preferences.theme);
      this.ensure_thread_exists();
    },
    persist_state() {
      LocalStorageService.save(AppStoreStateFactory.createPersistedPayload(this));
    },
    get_thread_by_id(threadId) {
      return this.threads.find((thread) => thread.id === threadId) || null;
    },
    get_agent(threadId, agentId) {
      const thread = this.get_thread_by_id(threadId);
      if (!thread || !Array.isArray(thread.agents)) {
        return null;
      }
      return thread.agents.find((agent) => agent.id === agentId) || null;
    },
    touch_thread(thread) {
      if (!thread) {
        return;
      }
      thread.updated_at = new Date().toISOString();
      this.threads = AppStoreStateFactory.sortThreads(this.threads);
    },
    ensure_unique_agent_name(thread, name, ignoreAgentId = "") {
      const normalized = typeof name === "string" ? name.trim() : "";
      if (!normalized) {
        throw new Error("Please enter the agent name. ;
      }
      const exists = thread.agents.some(
        (agent) => agent.id !== ignoreAgentId && agent.name.toLowerCase() === normalized.toLowerCase()
      );
      if (exists) {
        throw new Error("An agent with the same name already exists. ;
      }
      return normalized;
    },
    generate_next_agent_name(thread) {
      const usedNames = new Set((thread.agents || []).map((agent) => agent.name));
      for (let index = 1; index < 1000; index += 1) {
        const candidate = `Agent ${index}`;
        if (!usedNames.has(candidate)) {
          return candidate;
        }
      }
      return `Agent ${Date.now()}`;
    },
    refresh_thread_agent_instructions(thread) {
      if (!thread) {
        return;
      }
      thread.agents = AgentModel.refresh_auto_instructions(thread.agents || []);
      this.touch_thread(thread);
    },
    add_agent(threadId, name) {
      const thread = this.get_thread_by_id(threadId);
      if (!thread) {
        throw new Error("thread is not found. ;
      }
      const nextName = this.ensure_unique_agent_name(thread, name);
      const otherNames = (thread.agents || []).map((agent) => agent.name);
      thread.agents.push(AgentModel.create(nextName, otherNames));
      this.refresh_thread_agent_instructions(thread);
      this.persist_state();
    },
    toggle_agent_checked(threadId, agentId, checked) {
      const agent = this.get_agent(threadId, agentId);
      const thread = this.get_thread_by_id(threadId);
      if (!agent || !thread) {
        return;
      }
      agent.checked = Boolean(checked);
      agent.updated_at = new Date().toISOString();
      this.touch_thread(thread);
      this.persist_state();
    },
    delete_agent(threadId, agentId) {
      const thread = this.get_thread_by_id(threadId);
      if (!thread) {
        return;
      }
      thread.agents = (thread.agents || []).filter((agent) => agent.id !== agentId);
      this.refresh_thread_agent_instructions(thread);
      this.persist_state();
    },
    rename_agent(threadId, agentId, nextName) {
      const thread = this.get_thread_by_id(threadId);
      const agent = this.get_agent(threadId, agentId);
      if (!thread || !agent) {
        throw new Error("Agent not found. ;
      }
      const normalized = this.ensure_unique_agent_name(thread, nextName, agentId);
      agent.name = normalized;
      agent.updated_at = new Date().toISOString();
      this.refresh_thread_agent_instructions(thread);
      this.persist_state();
    },
    save_agent_settings(threadId, agentId, payload) {
      const thread = this.get_thread_by_id(threadId);
      const agent = this.get_agent(threadId, agentId);
      if (!thread || !agent) {
        throw new Error("Agent not found. ;
      }
      const normalized = SettingsModel.normalize(payload);
      const otherNames = thread.agents
        .filter((entry) => entry.id !== agent.id)
        .map((entry) => entry.name);
      const autoInstructions = AgentModel.build_default_instructions(agent.name, otherNames);
      agent.settings = normalized;
      agent.persisted_settings = JSON.parse(JSON.stringify(normalized));
      agent.instructions_auto = normalized.instructions === autoInstructions;
      agent.updated_at = new Date().toISOString();
      this.touch_thread(thread);
      this.persist_state();
    },
    reset_agent_settings(threadId, agentId) {
      const thread = this.get_thread_by_id(threadId);
      const agent = this.get_agent(threadId, agentId);
      if (!thread || !agent) {
        throw new Error("Agent not found. ;
      }
      const otherNames = thread.agents
        .filter((entry) => entry.id !== agent.id)
        .map((entry) => entry.name);
      agent.settings = AgentModel.create_default_settings(agent.name, otherNames);
      agent.persisted_settings = JSON.parse(JSON.stringify(agent.settings));
      agent.instructions_auto = true;
      agent.updated_at = new Date().toISOString();
      this.touch_thread(thread);
      this.persist_state();
    },
    async fetch_available_tools() {
      const key = ToolsService.resolveAvailableToolsUrl();
      if (!key) {
        return null;
      }
      if (this.availableToolsByBaseUrl[key]) {
        return this.availableToolsByBaseUrl[key];
      }
      const payload = await ToolsService.fetchAvailableTools();
      this.availableToolsByBaseUrl[key] = payload;
      return payload;
    },
    async resolve_tools_for_agent(agent) {
      const toolsJson = agent && agent.settings ? agent.settings.tools_json : "";
      if (typeof toolsJson === "string" && toolsJson.trim()) {
        return [];
      }
      try {
        const availableTools = await this.fetch_available_tools();
        return ToolsService.resolveToolsPayload(availableTools);
      } catch (error) {
        return [];
      }
    },
    append_event_log(threadId, agentId, runId, payload, eventName) {
      const agent = this.get_agent(threadId, agentId);
      const thread = this.get_thread_by_id(threadId);
      if (!agent || !thread) {
        return;
      }

      const payloadStatus = payload && typeof payload.status === "string" ? payload.status : "";
      const payloadType = payload && typeof payload.type === "string" ? payload.type : "";
      const status =
        payloadStatus ||
        (payloadType === "response.failed" || payloadType === "client_error"
          ? "error"
          : payloadType === "response.completed" ||
              payloadType === "response.output_text.done" ||
              payloadType === "client_abort"
            ? "completed"
            : "streaming");

      agent.event_logs.push({
        run_id: typeof runId === "string" ? runId : "",
        created_at: new Date().toISOString(),
        event_name: eventName || payloadType || "message",
        status,
        payload: JSON.parse(JSON.stringify(payload)),
      });
      agent.updated_at = new Date().toISOString();
      this.touch_thread(thread);
      this.persist_state();
    },
    stop_stream() {
      Object.values(this.activeControllersByAgentId || {}).forEach((controller) => {
        if (controller && typeof controller.abort === "function") {
          controller.abort();
        }
      });
    },
    async send_message() {
      const thread = this.selectedThread;
      const inputText = this.draftInput.trim();

      if (!thread) {
        this.set_error("Create a thread first.");
        return;
      }
      if (!inputText) {
        this.set_error("Enter a message.");
        return;
      }
      if (this.streaming.isSending) {
        return;
      }

      const checkedAgents = (thread.agents || []).filter((agent) => agent.checked);
      if (checkedAgents.length === 0) {
        this.set_error("Please select the agent to send the message to. ;
        return;
      }

      this.clear_error();
      const threadId = thread.id;
      const userMessage = MessageModel.createUser(inputText);
      thread.user_messages.push(userMessage);
      if (!thread.title || thread.title === "New Thread") {
        thread.title = ThreadModel.derive_title_from_text(inputText);
      }
      this.touch_thread(thread);

      const requestThread = JSON.parse(JSON.stringify(thread));
      const targetAgents = checkedAgents.map((agent) => JSON.parse(JSON.stringify(agent)));
      this.draftInput = "";
      this.streaming.isSending = true;
      this.activeControllersByAgentId = {};
      this.persist_state();

      const tasks = targetAgents.map(async (agentSnapshot) => {
        const runId = MultiAgentChatService.create_run_id();
        let accumulatedText = "";
        try {
          const tools = await this.resolve_tools_for_agent(agentSnapshot);
          const requestBody = MultiAgentChatService.build_request_body({
            thread: requestThread,
            agent: agentSnapshot,
            tools,
          });
          this.append_event_log(
            threadId,
            agentSnapshot.id,
            runId,
            {
              type: "request",
              status: "completed",
              headers: MultiAgentChatService.build_request_headers(requestBody),
              payload: requestBody,
            },
            "request"
          );

          const controller = new AbortController();
          this.activeControllersByAgentId[agentSnapshot.id] = controller;
          this.persist_state();

          const result = await BaseChatService.streamResponse({
            thread: requestThread,
            settings: agentSnapshot.settings,
            requestBody,
            signal: controller.signal,
            onDelta: (delta, nextText) => {
              accumulatedText = nextText;
            },
            onEvent: (eventPayload, eventName) => {
              this.append_event_log(threadId, agentSnapshot.id, runId, eventPayload, eventName);
            },
            onComplete: (nextText) => {
              accumulatedText = nextText;
            },
            onError: (errorMessage, nextText, eventPayload) => {
              accumulatedText = nextText || "";
              if (!eventPayload) {
                this.append_event_log(
                  threadId,
                  agentSnapshot.id,
                  runId,
                  {
                    type: "client_error",
                    status: "error",
                    message: errorMessage,
                  },
                  "client_error"
                );
              }
            },
          });

          if (!result.ok) {
            this.set_error(`${agentSnapshot.name}: ${result.errorMessage || "API request failed."}`);
          }
        } catch (error) {
          if (error && error.name === "AbortError") {
            this.append_event_log(
              threadId,
              agentSnapshot.id,
              runId,
              {
                type: "client_abort",
                status: accumulatedText ? "completed" : "error",
                message: "Stopped.",
              },
              "client_abort"
            );
            return;
          }
          const message = error instanceof Error ? error.message : String(error);
          this.set_error(`${agentSnapshot.name}: ${message}`);
          this.append_event_log(
            threadId,
            agentSnapshot.id,
            runId,
            {
              type: "client_error",
              status: "error",
              message,
            },
            "client_error"
          );
        } finally {
          if (this.activeControllersByAgentId[agentSnapshot.id]) {
            delete this.activeControllersByAgentId[agentSnapshot.id];
          }
          this.persist_state();
        }
      });

      try {
        await Promise.allSettled(tasks);
      } finally {
        this.streaming.isSending = false;
        this.activeControllersByAgentId = {};
        this.persist_state();
      }
    },
  },
});
