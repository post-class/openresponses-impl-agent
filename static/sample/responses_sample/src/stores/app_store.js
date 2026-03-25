import { defineStore } from "pinia";
import { MessageModel } from "../models/message.js";
import { SettingsModel } from "../models/settings.js";
import { ThreadModel } from "../models/thread.js";
import { ChatService } from "../services/chat_service.js";
import { LocalStorageService } from "../services/local_storage_service.js";
import { ToolsService } from "../services/tools_service.js";
import { ThemeService } from "../services/theme_service.js";


class AppStoreStateFactory {
  
  static createDefaultState() {
    return {
      threads: [],
      selectedThreadId: null,
      draftInput: "",
      settings: SettingsModel.createDefault(),
      persistedSettings: SettingsModel.createDefault(),
      settingsByThreadId: {},
      persistedSettingsByThreadId: {},
      preferences: {
        theme: ThemeService.getDefaultThemeId(),
      },
      ui: {
        isLoading: false,
        errorMessage: "",
        activeChatLogTab: "payload",
      },
      streaming: {
        isSending: false,
        activeMessageId: null,
      },
      persistence: {
        hydrated: false,
      },
      activeController: null,
      eventLogsByThreadId: {},
      payloadTextByThreadId: {},
      payloadEditedByThreadId: {},
      availableTools: null,
    };
  }

  
  static createPersistedPayload(store) {
    return {
      threads: JSON.parse(JSON.stringify(store.threads)),
      selectedThreadId: store.selectedThreadId,
      draftInput: store.draftInput,
      persistedSettingsByThreadId: JSON.parse(
        JSON.stringify(store.persistedSettingsByThreadId || {})
      ),
      preferences: JSON.parse(JSON.stringify(store.preferences)),
      eventLogsByThreadId: JSON.parse(JSON.stringify(store.eventLogsByThreadId)),
    };
  }

  
  static sortThreads(threads) {
    return threads
      .slice()
      .sort((left, right) => new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime());
  }
}


export const useAppStore = defineStore("responses_sample_pinia", {
  state: () => AppStoreStateFactory.createDefaultState(),
  getters: {
    
    selectedThread(state) {
      return state.threads.find((thread) => thread.id === state.selectedThreadId) || null;
    },
    
    selectedMessages() {
      return this.selectedThread ? this.selectedThread.messages : [];
    },
    
    selectedEventLogs() {
      if (!this.selectedThreadId) {
        return [];
      }
      const logs = this.eventLogsByThreadId[this.selectedThreadId];
      return Array.isArray(logs) ? logs : [];
    },
    
    selectedPayloadText() {
      if (!this.selectedThreadId) {
        return "";
      }
      const text = this.payloadTextByThreadId[this.selectedThreadId];
      return typeof text === "string" ? text : "";
    },
    
    isPayloadEdited() {
      if (!this.selectedThreadId) {
        return false;
      }
      return Boolean(this.payloadEditedByThreadId[this.selectedThreadId]);
    },
    
    isSending(state) {
      return state.streaming.isSending;
    },
  },
  actions: {
    
    initialize(persistedState) {
      const defaults = AppStoreStateFactory.createDefaultState();
      const threads = ThreadModel.normalizeList(persistedState && persistedState.threads);
      const persistedTheme =
        persistedState &&
        persistedState.preferences &&
        typeof persistedState.preferences.theme === "string"
          ? persistedState.preferences.theme
          : defaults.preferences.theme;
      const persistedLogs =
        persistedState && typeof persistedState.eventLogsByThreadId === "object"
          ? persistedState.eventLogsByThreadId
          : {};
      const hasPersistedThreads = threads.length > 0;
      const requestedThreadId =
        persistedState && typeof persistedState.selectedThreadId === "string"
          ? persistedState.selectedThreadId
          : null;
      const selectedThreadExists = threads.some((thread) => thread.id === requestedThreadId);
      const rawPersistedSettingsByThreadId =
        persistedState && typeof persistedState.persistedSettingsByThreadId === "object"
          ? persistedState.persistedSettingsByThreadId
          : null;
      const legacySettings =
        !rawPersistedSettingsByThreadId && persistedState && persistedState.settings
          ? SettingsModel.normalize(persistedState.settings)
          : null;

      this.threads = threads;
      this.selectedThreadId = selectedThreadExists
        ? requestedThreadId
        : threads.length > 0
          ? threads[0].id
          : null;
      this.draftInput =
        persistedState && typeof persistedState.draftInput === "string"
          ? persistedState.draftInput
          : defaults.draftInput;
      this.settings = defaults.settings;
      this.persistedSettings = defaults.persistedSettings;
      this.preferences = {
        theme: ThemeService.normalizeThemeId(persistedTheme),
      };
      this.ui = defaults.ui;
      this.streaming = defaults.streaming;
      this.persistence = {
        hydrated: true,
      };
      this.activeController = null;
      this.eventLogsByThreadId = {};
      this.payloadTextByThreadId = {};
      this.payloadEditedByThreadId = {};
      this.settingsByThreadId = {};
      this.persistedSettingsByThreadId = {};
      this.availableTools = null;
      ThemeService.applyTheme(this.preferences.theme);
      this.threads.forEach((thread) => {
        const logs = persistedLogs ? persistedLogs[thread.id] : null;
        this.eventLogsByThreadId[thread.id] = Array.isArray(logs) ? logs : [];
        this.payloadTextByThreadId[thread.id] = "";
        this.payloadEditedByThreadId[thread.id] = false;
        let persistedSettings = null;
        if (rawPersistedSettingsByThreadId) {
          const rawSettings = rawPersistedSettingsByThreadId[thread.id];
          if (rawSettings) {
            persistedSettings = SettingsModel.normalize(rawSettings);
          }
        } else if (legacySettings) {
          persistedSettings = JSON.parse(JSON.stringify(legacySettings));
        }
        if (persistedSettings) {
          this.persistedSettingsByThreadId[thread.id] = JSON.parse(
            JSON.stringify(persistedSettings)
          );
          this.settingsByThreadId[thread.id] = JSON.parse(JSON.stringify(persistedSettings));
        } else {
          this.settingsByThreadId[thread.id] = SettingsModel.createDefault();
        }
      });
      this.sync_thread_settings(this.selectedThreadId);
      if (this.selectedThreadId) {
        this.sync_payload_from_form(this.selectedThreadId);
      }
      if (!hasPersistedThreads) {
        this.ensure_thread_exists();
        this.persist_state();
      }
    },
    
    create_thread(title = "New Thread") {
      const thread = ThreadModel.create(title);
      this.threads = [thread].concat(this.threads);
      this.selectedThreadId = thread.id;
      this.eventLogsByThreadId[thread.id] = [];
      this.payloadTextByThreadId[thread.id] = "";
      this.payloadEditedByThreadId[thread.id] = false;
      this.sync_thread_settings(thread.id);
      this.sync_payload_from_form(thread.id);
      this.persist_state();
      return thread;
    },
    
    ensure_thread_exists() {
      if (this.threads.length > 0) {
        if (!this.selectedThreadId) {
          this.selectedThreadId = this.threads[0].id;
        }
        this.sync_thread_settings(this.selectedThreadId);
        return;
      }
      const thread = ThreadModel.create();
      this.threads = [thread];
      this.selectedThreadId = thread.id;
      this.eventLogsByThreadId[thread.id] = [];
      this.payloadTextByThreadId[thread.id] = "";
      this.payloadEditedByThreadId[thread.id] = false;
      this.sync_thread_settings(thread.id);
      this.sync_payload_from_form(thread.id);
    },
    
    select_thread(threadId) {
      const exists = this.threads.some((thread) => thread.id === threadId);
      if (!exists) {
        return;
      }
      this.selectedThreadId = threadId;
      this.sync_thread_settings(threadId);
      if (!this.eventLogsByThreadId[threadId]) {
        this.eventLogsByThreadId[threadId] = [];
      }
      if (this.payloadTextByThreadId[threadId] === undefined) {
        this.payloadTextByThreadId[threadId] = "";
      }
      if (this.payloadEditedByThreadId[threadId] == null) {
        this.payloadEditedByThreadId[threadId] = false;
      }
      this.update_payload_from_form_if_needed(threadId);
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

      ids.forEach((threadId) => {
        if (this.eventLogsByThreadId[threadId]) {
          delete this.eventLogsByThreadId[threadId];
        }
        if (this.payloadTextByThreadId[threadId] !== undefined) {
          delete this.payloadTextByThreadId[threadId];
        }
        if (this.payloadEditedByThreadId[threadId] !== undefined) {
          delete this.payloadEditedByThreadId[threadId];
        }
        if (this.settingsByThreadId[threadId]) {
          delete this.settingsByThreadId[threadId];
        }
        if (this.persistedSettingsByThreadId[threadId]) {
          delete this.persistedSettingsByThreadId[threadId];
        }
      });

      if (!this.threads.some((thread) => thread.id === this.selectedThreadId)) {
        this.selectedThreadId = this.threads.length > 0 ? this.threads[0].id : null;
      }

      this.ensure_thread_exists();
      this.update_payload_from_form_if_needed(this.selectedThreadId);
      this.persist_state();
    },
    
    update_draft(value) {
      this.draftInput = typeof value === "string" ? value : "";
      this.update_payload_from_form_if_needed();
      this.persist_state();
    },
    
    sync_thread_settings(threadId) {
      const resolvedThreadId = threadId || this.selectedThreadId;
      if (!resolvedThreadId) {
        this.settings = SettingsModel.createDefault();
        this.persistedSettings = SettingsModel.createDefault();
        return;
      }
      const persistedSettings = this.persistedSettingsByThreadId[resolvedThreadId];
      if (!this.settingsByThreadId[resolvedThreadId]) {
        this.settingsByThreadId[resolvedThreadId] = persistedSettings
          ? JSON.parse(JSON.stringify(persistedSettings))
          : SettingsModel.createDefault();
      }
      this.settings = this.settingsByThreadId[resolvedThreadId];
      this.persistedSettings = persistedSettings || SettingsModel.createDefault();
    },
    
    update_setting(key, value) {
      if (!this.selectedThreadId) {
        return;
      }
      if (!this.settingsByThreadId[this.selectedThreadId]) {
        this.sync_thread_settings(this.selectedThreadId);
      }
      if (!(key in this.settings)) {
        return;
      }
      this.settings[key] = typeof value === "string" ? value : "";
      this.update_payload_from_form_if_needed();
    },
    
    apply_settings(payload) {
      if (!this.selectedThreadId) {
        return;
      }
      const normalizedSettings = SettingsModel.normalize(payload);
      this.settings = normalizedSettings;
      this.settingsByThreadId[this.selectedThreadId] = normalizedSettings;
      this.update_payload_from_form_if_needed();
    },
    
    persist_settings() {
      if (!this.selectedThreadId) {
        return;
      }
      const snapshot = JSON.parse(JSON.stringify(this.settings));
      this.persistedSettingsByThreadId[this.selectedThreadId] = snapshot;
      this.persistedSettings = snapshot;
      this.persist_state();
    },
    
    reset_settings() {
      if (!this.selectedThreadId) {
        return;
      }
      const defaults = SettingsModel.createDefault();
      this.settings = defaults;
      this.settingsByThreadId[this.selectedThreadId] = defaults;
      this.update_payload_from_form_if_needed();
    },
    
    set_theme(themeId) {
      const applied = ThemeService.applyTheme(themeId);
      this.preferences = {
        theme: applied,
      };
      this.persist_state();
    },
    
    clear_error() {
      this.ui.errorMessage = "";
    },
    
    set_error(message) {
      this.ui.errorMessage = message;
    },
    
    persist_state() {
      LocalStorageService.save(AppStoreStateFactory.createPersistedPayload(this));
    },
    
    clear_persisted_state() {
      if (this.activeController) {
        this.activeController.abort();
      }
      LocalStorageService.clear();
      const defaults = AppStoreStateFactory.createDefaultState();
      this.threads = defaults.threads;
      this.selectedThreadId = defaults.selectedThreadId;
      this.draftInput = defaults.draftInput;
      this.settings = defaults.settings;
      this.persistedSettings = defaults.persistedSettings;
      this.settingsByThreadId = {};
      this.persistedSettingsByThreadId = {};
      this.preferences = defaults.preferences;
      this.ui = defaults.ui;
      this.streaming = defaults.streaming;
      this.persistence = {
        hydrated: true,
      };
      this.activeController = null;
      this.eventLogsByThreadId = {};
      this.payloadTextByThreadId = {};
      this.payloadEditedByThreadId = {};
      this.availableTools = null;
      ThemeService.applyTheme(this.preferences.theme);
      this.ensure_thread_exists();
      this.sync_payload_from_form(this.selectedThreadId);
      this.fetch_available_tools();
    },
    
    async fetch_available_tools() {
      try {
        this.availableTools = await ToolsService.fetchAvailableTools();
        this.update_payload_from_form_if_needed();
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        this.set_error(`Failed to fetch tool information: ${message}`);
      }
    },
    
    is_payload_edited(threadId) {
      if (!threadId) {
        return false;
      }
      return Boolean(this.payloadEditedByThreadId[threadId]);
    },
    
    set_payload_text(threadId, text) {
      if (!threadId) {
        return;
      }
      this.payloadTextByThreadId[threadId] = typeof text === "string" ? text : "";
    },
    
    set_payload_edited(threadId, isEdited) {
      if (!threadId) {
        return;
      }
      this.payloadEditedByThreadId[threadId] = Boolean(isEdited);
    },
    
    sync_payload_from_form(threadId) {
      const resolvedThreadId = threadId || this.selectedThreadId;
      if (!resolvedThreadId) {
        return;
      }

      const thread = this.threads.find((entry) => entry.id === resolvedThreadId);
      if (!thread) {
        this.set_payload_text(resolvedThreadId, "");
        this.set_payload_edited(resolvedThreadId, false);
        return;
      }

      const requestThread = JSON.parse(JSON.stringify(thread));
      const inputText = this.draftInput.trim();
      const tools = ToolsService.resolveToolsPayload(this.availableTools);
      try {
        const payload = ChatService.buildRequestBody({
          thread: requestThread,
          settings: this.settings,
          tools,
          currentMessage: inputText,
        });
        this.set_payload_text(resolvedThreadId, JSON.stringify(payload, null, 2));
        this.set_payload_edited(resolvedThreadId, false);
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        this.set_payload_text(resolvedThreadId, "");
        this.set_payload_edited(resolvedThreadId, false);
        this.set_error(message);
      }
    },
    
    update_payload_from_form_if_needed(threadId) {
      const resolvedThreadId = threadId || this.selectedThreadId;
      if (!resolvedThreadId) {
        return;
      }
      if (this.is_payload_edited(resolvedThreadId)) {
        return;
      }
      this.sync_payload_from_form(resolvedThreadId);
    },
    
    read_payload_from_editor(threadId) {
      const resolvedThreadId = threadId || this.selectedThreadId;
      if (!resolvedThreadId) {
        throw new Error("No thread selected.");
      }
      const rawPayload = (this.payloadTextByThreadId[resolvedThreadId] || "").trim();
      if (!rawPayload) {
        throw new Error("Payload is empty.");
      }

      try {
        const parsed = JSON.parse(rawPayload);
        this.set_payload_text(resolvedThreadId, JSON.stringify(parsed, null, 2));
        return parsed;
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        throw new Error(`Payload JSON is invalid: ${message}`);
      }
    },
    
    append_event_log(threadId, payload, eventName) {
      if (!threadId) {
        return;
      }
      if (!this.eventLogsByThreadId[threadId]) {
        this.eventLogsByThreadId[threadId] = [];
      }

      const payloadStatus = payload && typeof payload.status === "string" ? payload.status : "";
      const payloadType = payload && typeof payload.type === "string" ? payload.type : "";
      const status =
        payloadStatus ||
        (payloadType === "response.failed"
          ? "error"
          : payloadType === "response.completed" || payloadType === "response.output_text.done"
            ? "completed"
            : "streaming");

      this.eventLogsByThreadId[threadId].push({
        time: new Date().toLocaleTimeString(),
        eventName: eventName || payloadType || "message",
        status,
        payload,
      });
      this.persist_state();
    },
    
    stop_stream() {
      if (this.activeController) {
        this.activeController.abort();
      }
    },
    
    append_message(threadId, message) {
      const thread = this.threads.find((entry) => entry.id === threadId);
      if (!thread) {
        return;
      }
      thread.messages.push(message);
      thread.updated_at = new Date().toISOString();
      this.threads = AppStoreStateFactory.sortThreads(this.threads);
    },
    
    update_message(threadId, messageId, updater) {
      const thread = this.threads.find((entry) => entry.id === threadId);
      if (!thread) {
        return;
      }
      const message = thread.messages.find((entry) => entry.id === messageId);
      if (!message) {
        return;
      }
      updater(message);
      thread.updated_at = new Date().toISOString();
      this.threads = AppStoreStateFactory.sortThreads(this.threads);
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

      let requestBody = null;
      try {
        this.update_payload_from_form_if_needed(thread.id);
        requestBody = this.read_payload_from_editor(thread.id);
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : String(error);
        this.set_error(errorMessage);
        this.append_event_log(thread.id, {
          type: "client_error",
          status: "error",
          message: errorMessage,
        });
        return;
      }

      const requestHeaders = {
        "Content-Type": "application/json",
        Accept: ChatService.isStreamingRequest(requestBody)
          ? "text/event-stream"
          : "application/json",
      };
      this.append_event_log(
        thread.id,
        {
          type: "request",
          status: "completed",
          headers: requestHeaders,
          payload: requestBody,
        },
        "request"
      );

      this.clear_error();

      const userMessage = MessageModel.createUser(inputText);
      this.append_message(thread.id, userMessage);

      if (!thread.title || thread.title === "New Thread") {
        thread.title = ThreadModel.deriveTitleFromText(inputText);
      }

      const requestThread = JSON.parse(JSON.stringify(this.selectedThread));
      const assistantMessage = MessageModel.createAssistant("", "streaming");
      this.append_message(thread.id, assistantMessage);

      this.draftInput = "";
      this.streaming.isSending = true;
      this.streaming.activeMessageId = assistantMessage.id;

      const controller = new AbortController();
      this.activeController = controller;
      this.persist_state();

      try {

        const result = await ChatService.streamResponse({
          thread: requestThread,
          settings: this.settings,
          requestBody,
          signal: controller.signal,
          onDelta: (delta, accumulatedText) => {
            this.update_message(thread.id, assistantMessage.id, (message) => {
              message.text = accumulatedText;
              message.status = "streaming";
            });
            this.persist_state();
          },
          onEvent: (eventPayload, eventName) => {
            this.append_event_log(thread.id, eventPayload, eventName);
          },
          onComplete: (accumulatedText) => {
            this.update_message(thread.id, assistantMessage.id, (message) => {
              message.text = accumulatedText || "(empty response)";
              message.status = "completed";
            });
            this.persist_state();
          },
          onError: (errorMessage, accumulatedText) => {
            this.update_message(thread.id, assistantMessage.id, (message) => {
              message.text = accumulatedText || ChatService.STREAM_ERROR_MESSAGE;
              message.status = "error";
            });
            this.set_error(errorMessage);
            this.persist_state();
          },
        });

        if (!result.ok && !this.ui.errorMessage) {
          this.set_error(result.errorMessage || "API request failed.");
        }
      } catch (error) {
        if (error && error.name === "AbortError") {
          this.update_message(thread.id, assistantMessage.id, (message) => {
            message.text = message.text || "Stopped.";
            message.status = message.text ? "completed" : "error";
          });
        } else {
          const errorMessage = error instanceof Error ? error.message : String(error);
          this.update_message(thread.id, assistantMessage.id, (message) => {
            message.text = ChatService.STREAM_ERROR_MESSAGE;
            message.status = "error";
          });
          this.set_error(errorMessage);
          this.append_event_log(thread.id, {
            type: "client_error",
            status: "error",
            message: errorMessage,
          });
        }
        this.persist_state();
      } finally {
        this.streaming.isSending = false;
        this.streaming.activeMessageId = null;
        this.activeController = null;
        this.update_payload_from_form_if_needed(thread.id);
      }
    },
  },
});
