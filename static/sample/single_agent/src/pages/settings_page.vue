<template>
  
  <main
    :class="['page', 'split-page', 'reqparam-page', { 'is-resizable': isResizable }]"
    ref="splitPageRef"
    :style="gridStyle"
  >
    <section class="panel form-panel" ref="formPanelRef">
      <h2>Req Param</h2>
      <p class="panel-note">
        Adjust the default value when sending a request for the selected thread.  </p>

      <div class="reqparam-form-body">
        <div class="field-grid">
          <label class="field field-wide">
            <span>endpoint</span>
            <input
              class="field-control"
              type="text"
              placeholder="/api/agent/invoke"
              v-model="form.endpoint"
            />
          </label>
          <label class="field">
            <span>model</span>
            <select
              class="field-control"
              v-model="form.model"
              :disabled="availableModels.length === 0"
            >
              <option v-for="model in availableModels" :key="model" :value="model">
                {{ model }}
              </option>
            </select>
            <span v-if="modelError" class="field-note field-note-error">{{ modelError }}</span>
          </label>
          <label class="field">
            <span>tool_choice</span>
            <select class="field-control" v-model="form.tool_choice">
              <option value="auto">auto</option>
              <option value="none">none</option>
              <option value="required">required</option>
            </select>
          </label>
          <label class="field">
            <span>stream</span>
            <select class="field-control" v-model="form.stream">
              <option value="true">true</option>
              <option value="false">false</option>
            </select>
          </label>
          <label class="field">
            <span>verbosity</span>
            <select class="field-control" v-model="form.verbosity">
              <option value="">(unspecified)</option>
              <option value="low">low</option>
              <option value="medium">medium</option>
              <option value="high">high</option>
            </select>
          </label>
          <label class="field">
            <span>store</span>
            <select class="field-control" v-model="form.store">
              <option value="">(unspecified)</option>
              <option value="true">true</option>
              <option value="false">false</option>
            </select>
          </label>
          <label class="field">
            <span>top_p</span>
            <input
              class="field-control"
              type="number"
              step="0.1"
              placeholder="1.0"
              v-model="form.top_p"
            />
          </label>
          <label class="field">
            <span>reasoning effort</span>
            <select class="field-control" v-model="form.reasoning_effort">
              <option value="">(unspecified)</option>
              <option value="none">none</option>
              <option value="low">low</option>
              <option value="medium">medium</option>
              <option value="high">high</option>
              <option value="xhigh">xhigh</option>
            </select>
          </label>
          <label class="field">
            <span>truncation</span>
            <select class="field-control" v-model="form.truncation">
              <option value="">(unspecified)</option>
              <option value="auto">auto</option>
              <option value="disabled">disabled</option>
            </select>
          </label>
          <label class="field">
            <span>temperature</span>
            <input
              class="field-control"
              type="number"
              step="0.1"
              placeholder="0.7"
              v-model="form.temperature"
            />
          </label>
          <label class="field">
            <span>max_tool_calls</span>
            <input
              class="field-control"
              type="number"
              step="1"
              placeholder="3"
              v-model="form.max_tool_calls"
            />
          </label>
          <label class="field">
            <span>max_output_tokens</span>
            <input
              class="field-control"
              type="number"
              step="1"
              placeholder="512"
              v-model="form.max_output_tokens"
            />
          </label>
          <label class="field">
            <span>parallel_tool_calls</span>
            <select class="field-control" v-model="form.parallel_tool_calls">
              <option value="">(unspecified)</option>
              <option value="true">true</option>
              <option value="false">false</option>
            </select>
          </label>
          <label class="field">
            <span>previous_response_id</span>
            <input
              class="field-control"
              type="text"
              placeholder="resp_..."
              v-model="form.previous_response_id"
            />
          </label>
          <label class="field field-wide">
            <span>instructions (optional)</span>
            <textarea
              class="field-control field-control-textarea"
              rows="2"
              placeholder="Additional instructions"
              ="form.instructions"
            ></textarea>
          </label>
        </div>

        <div class="field reqparam-tools-field">
          <div class="field-label-row">
            <span>tools</span>
            <base-button
              class="tool-select-button"
              variant="secondary"
              type="button"
              @click="openToolSelector"
            >
              choice </base-button>
          </div>
          <textarea
            class="field-control field-control-textarea reqparam-tools-textarea"
            rows="5"
            placeholder='[{"type":"function","name":"tool_name","parameters":{}}]'
            v-model="form.tools_json"
          ></textarea>
        </div>

        <div class="actions">
          <base-button variant="secondary" @click="resetToDefault">Restore default</base-button>
        </div>
      </div>
    </section>

    <div
      class="column-resizer is-center"
      role="separator"
      aria-label="Form and payload column boundaries"
      ="vertical"
      v-show="isResizable"
      @pointerdown="onResizerPointerDown($event)"
    ></div>

    <section class="panel payload-panel" ref="payloadPanelRef">
      <div class="panel-head">
        <h2>payload（sample)</h2>
      </div>
      <p v-if="payloadError" class="panel-note field-note-error">{{ payloadError }}</p>
      <textarea
        class="payload-preview"
        spellcheck="false"
        readonly
        :value="samplePayloadText"
      ></textarea>
    </section>

    <div
      v-if="isToolSelectorOpen"
      class="tool-selector-overlay"
      @click.self="closeToolSelector"
    >
      <section
        class="tool-selector-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="tool-selector-title"
      >
        <div class="tool-selector-head">
          <div class="tool-selector-head-copy">
            <h3 id="tool-selector-title" class="tool-selector-title">Available tools</h3>
            <p class="panel-note">Choose the tool you want to use `tools` will be reflected in the JSON.</p>
          </div>
          <span class="tool-selector-count">{{ draftToolSelectionKeys.length }} Item selected</span>
        </div>

        <p v-if="toolSelectorStatusMessage" class="tool-selector-empty">
          {{ toolSelectorStatusMessage }}
        </p>
        <div v-else class="tool-selector-list">
          <label
            v-for="option in availableToolOptions"
            :key="option.key"
            :class="['tool-selector-item', { 'is-selected': isToolSelected(option.key) }]"
          >
            <input
              class="tool-selector-checkbox"
              type="checkbox"
              :checked="isToolSelected(option.key)"
              @change="toggleToolSelection(option.key, $event.target.checked)"
            />
            <div class="tool-selector-item-body">
              <div class="tool-selector-item-head">
                <strong class="tool-selector-name">{{ option.label }}</strong>
                <span class="tool-selector-source">{{ option.sourceLabel }}</span>
              </div>
              <p v-if="option.description" class="tool-selector-description">
                {{ option.description }}
              </p>
              <p v-else class="tool-selector-description tool-selector-description-muted">
                No explanation. </p>
            </div>
          </label>
        </div>

        <div class="actions tool-selector-actions">
          <base-button variant="secondary" type="button" @click="clearToolSelectionDraft">
            Full release </base-button>
          <base-button variant="secondary" type="button" @click="closeToolSelector">
            cancel </base-button>
          <base-button
            variant="primary"
            type="button"
            :disabled="availableToolOptions.length === 0"
            @click="applyToolSelection"
          >
            reflection </base-button>
        </div>
      </section>
    </div>
  </main>
</template>

<script>

module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const Vue = window.Vue || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const ConfigService = globals.ConfigService;
    const SettingsModel = globals.SettingsModel;
    const ChatService = globals.ChatService;
    const ToolsService = globals.ToolsService;
    const reactive = Vue.reactive;
    const ref = Vue.ref;
    const computed = Vue.computed;
    const onMounted = Vue.onMounted;
    const onBeforeUnmount = Vue.onBeforeUnmount;
    const nextTick = Vue.nextTick;
    const watch = Vue.watch;
    const form = reactive({
      endpoint: store.settings.endpoint,
      model: store.settings.model,
      tool_choice: store.settings.tool_choice,
      instructions: store.settings.instructions,
      stream: store.settings.stream,
      tools_json: store.settings.tools_json,
      verbosity: store.settings.verbosity,
      store: store.settings.store,
      top_p: store.settings.top_p,
      reasoning_effort: store.settings.reasoning_effort,
      truncation: store.settings.truncation,
      temperature: store.settings.temperature,
      max_tool_calls: store.settings.max_tool_calls,
      max_output_tokens: store.settings.max_output_tokens,
      parallel_tool_calls: store.settings.parallel_tool_calls,
      previous_response_id: store.settings.previous_response_id,
    });
    const availableModels = ref ? ref([]) : { value: [] };
    const modelError = ref ? ref("") : { value: "" };
    const splitPageRef = ref ? ref(null) : { value: null };
    const formPanelRef = ref ? ref(null) : { value: null };
    const payloadPanelRef = ref ? ref(null) : { value: null };
    const isResizable = ref ? ref(false) : { value: false };
    const containerWidth = ref ? ref(0) : { value: 0 };
    const columnState = ref ? ref({ left: 0, right: 0 }) : { value: { left: 0, right: 0 } };
    const isToolSelectorOpen = ref ? ref(false) : { value: false };
    const draftToolSelectionKeys = ref ? ref([]) : { value: [] };

    const COLUMN_MIN = {
      left: 360,
      right: 280,
    };
    const COLUMN_RESIZER_WIDTH = 24;

    const clamp = (value, min, max) => {
      if (Number.isNaN(value)) {
        return min;
      }
      if (max < min) {
        return min;
      }
      return Math.min(Math.max(value, min), max);
    };

    const getContainerWidth = () => {
      if (!splitPageRef.value) {
        return 0;
      }
      const rect = splitPageRef.value.getBoundingClientRect();
      return rect ? rect.width : 0;
    };

    const getResizableAvailability = () => {
      if (typeof window === "undefined") {
        return false;
      }
      const largeScreen = window.matchMedia
        ? window.matchMedia("(min-width: 981px)").matches
        : window.innerWidth >= 981;
      const width = getContainerWidth() || window.innerWidth || 0;
      const available = width - COLUMN_RESIZER_WIDTH;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.right;
      return largeScreen && available >= minTotal;
    };

    const updateContainerWidth = () => {
      containerWidth.value = getContainerWidth();
    };

    const clampColumns = () => {
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      let leftWidth = columnState.value.left || COLUMN_MIN.left;
      leftWidth = clamp(leftWidth, COLUMN_MIN.left, available - COLUMN_MIN.right);
      const rightWidth = available - leftWidth;
      columnState.value = {
        left: Math.round(leftWidth),
        right: Math.round(rightWidth),
      };
    };

    const syncInitialColumns = async () => {
      if (!nextTick) {
        return;
      }
      await nextTick();
      updateContainerWidth();
      if (!isResizable.value || containerWidth.value <= 0) {
        return;
      }
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      const fallbackLeft = Math.round(available * 0.5);
      const nextLeft = clamp(fallbackLeft, COLUMN_MIN.left, available - COLUMN_MIN.right);
      columnState.value = {
        left: Math.round(nextLeft),
        right: Math.round(available - nextLeft),
      };
    };

    const gridStyle = computed
      ? computed(() => {
          if (!isResizable.value) {
            return {};
          }
          const available = containerWidth.value - COLUMN_RESIZER_WIDTH;
          const minTotal = COLUMN_MIN.left + COLUMN_MIN.right;
          if (available < minTotal) {
            return {};
          }
          const leftWidth = columnState.value.left || COLUMN_MIN.left;
          const rightWidth = columnState.value.right || available - leftWidth;
          return {
            gridTemplateColumns: `${leftWidth}px var(--column-resizer-width) ${rightWidth}px`,
          };
        })
      : { value: {} };

    const updateResizableState = () => {
      const canResize = getResizableAvailability();
      isResizable.value = canResize;
      if (!canResize) {
        return;
      }
      updateContainerWidth();
      clampColumns();
    };

    let isResizing = false;
    let resizeStartX = 0;
    let resizeStartLeft = 0;

    const stopResizing = () => {
      if (typeof window === "undefined") {
        return;
      }
      isResizing = false;
      window.removeEventListener("pointermove", handlePointerMove);
      window.removeEventListener("pointerup", stopResizing);
      window.removeEventListener("pointercancel", stopResizing);
      if (typeof document !== "undefined" && document.body) {
        document.body.classList.remove("is-resizing");
      }
    };

    const handlePointerMove = (event) => {
      if (!isResizing || !isResizable.value) {
        return;
      }
      const deltaX = event.clientX - resizeStartX;
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      const nextLeft = clamp(
        resizeStartLeft + deltaX,
        COLUMN_MIN.left,
        available - COLUMN_MIN.right
      );
      columnState.value = {
        left: Math.round(nextLeft),
        right: Math.round(available - nextLeft),
      };
    };

    const onResizerPointerDown = (event) => {
      if (!event || event.button !== 0 || !isResizable.value) {
        return;
      }
      event.preventDefault();
      updateContainerWidth();
      clampColumns();
      isResizing = true;
      resizeStartX = event.clientX;
      resizeStartLeft = columnState.value.left;
      if (typeof window !== "undefined") {
        window.addEventListener("pointermove", handlePointerMove);
        window.addEventListener("pointerup", stopResizing);
        window.addEventListener("pointercancel", stopResizing);
      }
      if (typeof document !== "undefined" && document.body) {
        document.body.classList.add("is-resizing");
      }
    };

    const handleWindowResize = () => {
      const wasResizable = isResizable.value;
      updateResizableState();
      if (!isResizable.value) {
        return;
      }
      if (!wasResizable) {
        syncInitialColumns();
        return;
      }
      clampColumns();
    };

    const resolveModel = (candidate, models) => {
      if (!Array.isArray(models) || models.length === 0) {
        return candidate || "";
      }
      if (models.includes(candidate)) {
        return candidate;
      }
      return models[0];
    };

    const availableToolOptions = computed
      ? computed(() =>
          ToolsService ? ToolsService.resolveToolSelectionOptions(store.availableTools) : []
        )
      : { value: [] };
    const toolSelectorStatusMessage = computed
      ? computed(() => {
          if (!store.availableTools) {
            return "Retrieving available tools. ;
          }
          if (availableToolOptions.value.length === 0) {
            return "No tools available for selection.";
          }
          return "";
        })
      : { value: "" };

    const buildFormSettings = () => ({
      api_base_url: store.settings.api_base_url,
      endpoint: form.endpoint,
      model: form.model,
      tool_choice: form.tool_choice,
      instructions: form.instructions,
      stream: form.stream,
      tools_json: form.tools_json,
      verbosity: form.verbosity,
      store: form.store,
      top_p: form.top_p,
      reasoning_effort: form.reasoning_effort,
      truncation: form.truncation,
      temperature: form.temperature,
      max_tool_calls: form.max_tool_calls,
      max_output_tokens: form.max_output_tokens,
      parallel_tool_calls: form.parallel_tool_calls,
      previous_response_id: form.previous_response_id,
    });

    const applyFormToStore = () => {
      if (!store || !store.apply_settings) {
        return;
      }
      store.apply_settings(buildFormSettings());
    };

    const resolveCurrentToolSelectionKeys = () => {
      const source = typeof form.tools_json === "string" ? form.tools_json.trim() : "";
      if (!source) {
        const fallbackTools = ToolsService ? ToolsService.resolveToolsPayload(store.availableTools) : [];
        return ToolsService ? ToolsService.resolveToolKeys(fallbackTools) : [];
      }

      try {
        return ToolsService ? ToolsService.resolveToolKeys(ToolsService.parseToolsJson(source)) : [];
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        store.set_error(`Unable to read the current tools value: ${message}`);
        return [];
      }
    };

    const openToolSelector = () => {
      draftToolSelectionKeys.value = resolveCurrentToolSelectionKeys();
      isToolSelectorOpen.value = true;
    };

    const closeToolSelector = () => {
      isToolSelectorOpen.value = false;
    };

    const isToolSelected = (key) => draftToolSelectionKeys.value.includes(key);

    const toggleToolSelection = (key, checked) => {
      const currentKeys = Array.isArray(draftToolSelectionKeys.value)
        ? draftToolSelectionKeys.value
        : [];
      const nextSet = new Set(currentKeys);
      if (checked) {
        nextSet.add(key);
      } else {
        nextSet.delete(key);
      }
      draftToolSelectionKeys.value = availableToolOptions.value
        .map((option) => option.key)
        .filter((optionKey) => nextSet.has(optionKey));
    };

    const clearToolSelectionDraft = () => {
      draftToolSelectionKeys.value = [];
    };

    const applyToolSelection = () => {
      if (!ToolsService) {
        return;
      }

      const selectedKeys = new Set(draftToolSelectionKeys.value);
      const selectedTools = availableToolOptions.value
        .filter((option) => selectedKeys.has(option.key))
        .map((option) => option.requestTool);
      form.tools_json = ToolsService.formatToolsJson(selectedTools);
      closeToolSelector();
    };

    const resolvePayloadState = () => {
      try {
        return {
          payload: buildSamplePayload(),
          error: "",
        };
      } catch (error) {
        return {
          payload: null,
          error: error instanceof Error ? error.message : String(error),
        };
      }
    };

    const samplePayloadState = computed
      ? computed(() => resolvePayloadState())
      : { value: resolvePayloadState() };
    const payloadError = computed
      ? computed(() => samplePayloadState.value.error)
      : { value: "" };

    const handleWindowKeydown = (event) => {
      if (!event || event.key !== "Escape" || !isToolSelectorOpen.value) {
        return;
      }
      closeToolSelector();
    };

    
    const resetToDefault = () => {
      const defaults = SettingsModel.createDefault();
      const models = availableModels.value;
      form.endpoint = defaults.endpoint;
      form.tool_choice = defaults.tool_choice;
      form.instructions = defaults.instructions;
      form.stream = defaults.stream;
      form.tools_json = defaults.tools_json;
      form.verbosity = defaults.verbosity;
      form.store = defaults.store;
      form.top_p = defaults.top_p;
      form.reasoning_effort = defaults.reasoning_effort;
      form.truncation = defaults.truncation;
      form.temperature = defaults.temperature;
      form.max_tool_calls = defaults.max_tool_calls;
      form.max_output_tokens = defaults.max_output_tokens;
      form.parallel_tool_calls = defaults.parallel_tool_calls;
      form.previous_response_id = defaults.previous_response_id;
      form.model = Array.isArray(models) && models.length > 0 ? models[0] : "";
    };

    function buildSamplePayload() {
      const thread = {
        id: "sample_thread",
        messages: [
          {
            role: "user",
            text: "sample input",
          },
        ],
      };
      const settings = buildFormSettings();
      const tools = ToolsService ? ToolsService.resolveToolsPayload(store.availableTools) : [];
      return ChatService ? ChatService.buildRequestBody({ thread, settings, tools }) : {};
    }

    const samplePayloadText = computed
      ? computed(() =>
          samplePayloadState.value.payload
            ? JSON.stringify(samplePayloadState.value.payload, null, 2)
            : ""
        )
      : { value: "" };

    const loadAvailableModels = async () => {
      modelError.value = "";
      try {
        const config = await ConfigService.fetchConfigByUrl();
        const models = ConfigService.normalizeAvailableModels(config);
        if (models.length === 0) {
          throw new Error("No models are available.");
        }
        availableModels.value = models;
        form.model = resolveModel(form.model, models);
      } catch (error) {
        availableModels.value = [];
        form.model = "";
        const message = error instanceof Error ? error.message : String(error);
        modelError.value = `Failed to fetch the model list: ${message}`;
        store.set_error(modelError.value);
      }
    };

    if (watch) {
      watch(
        () => ({
          endpoint: form.endpoint,
          model: form.model,
          tool_choice: form.tool_choice,
          instructions: form.instructions,
          stream: form.stream,
          tools_json: form.tools_json,
          verbosity: form.verbosity,
          store: form.store,
          top_p: form.top_p,
          reasoning_effort: form.reasoning_effort,
          truncation: form.truncation,
          temperature: form.temperature,
          max_tool_calls: form.max_tool_calls,
          max_output_tokens: form.max_output_tokens,
          parallel_tool_calls: form.parallel_tool_calls,
          previous_response_id: form.previous_response_id,
        }),
        () => {
          applyFormToStore();
          if (store.persist_settings) {
            store.persist_settings();
          }
        },
        { immediate: true }
      );
    } else {
      applyFormToStore();
    }

    if (onMounted) {
      onMounted(() => {
        loadAvailableModels();
        updateResizableState();
        syncInitialColumns();
        if (typeof window !== "undefined") {
          window.addEventListener("resize", handleWindowResize);
          window.addEventListener("keydown", handleWindowKeydown);
        }
      });
    } else {
      loadAvailableModels();
      updateResizableState();
      syncInitialColumns();
    }

    if (onBeforeUnmount) {
      onBeforeUnmount(() => {
        stopResizing();
        if (typeof window !== "undefined") {
          window.removeEventListener("resize", handleWindowResize);
          window.removeEventListener("keydown", handleWindowKeydown);
        }
      });
    }

    return {
      store,
      form,
      availableModels,
      modelError,
      samplePayloadText,
      payloadError,
      resetToDefault,
      availableToolOptions,
      toolSelectorStatusMessage,
      isToolSelectorOpen,
      draftToolSelectionKeys,
      openToolSelector,
      closeToolSelector,
      isToolSelected,
      toggleToolSelection,
      clearToolSelectionDraft,
      applyToolSelection,
      splitPageRef,
      formPanelRef,
      payloadPanelRef,
      isResizable,
      gridStyle,
      onResizerPointerDown,
    };
  },
};
</script>

<style scoped>
.form-panel {
  display: flex;
  flex-direction: column;
}

.reqparam-form-body {
  display: flex;
  flex: 1 1 auto;
  flex-direction: column;
  gap: 18px;
  min-height: 0;
}

.reqparam-tools-field {
  display: flex;
  flex: 1 1 auto;
  flex-direction: column;
  min-width: 0;
}

.reqparam-tools-textarea {
  flex: 1 1 auto;
  min-height: 220px;
}

.field-label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.tool-select-button {
  flex: 0 0 auto;
}

.tool-selector-overlay {
  position: fixed;
  inset: 0;
  z-index: 40;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(22, 22, 22, 0.48);
}

.tool-selector-dialog {
  width: min(720px, 100%);
  max-height: min(80vh, 760px);
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 24px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: var(--panel-strong);
  box-shadow: var(--shadow);
}

.tool-selector-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.tool-selector-head-copy {
  display: grid;
  gap: 6px;
}

.tool-selector-title {
  margin: 0;
  font-size: 22px;
}

.tool-selector-count {
  flex: 0 0 auto;
  padding: 6px 10px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--ink);
  font-size: 12px;
  font-weight: 700;
}

.tool-selector-list {
  display: grid;
  gap: 12px;
  min-height: 0;
  overflow: auto;
  padding-right: 4px;
}

.tool-selector-item {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: 12px;
  align-items: flex-start;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--panel);
  cursor: pointer;
  transition: border-color 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
}

.tool-selector-item:hover,
.tool-selector-item.is-selected {
  border-color: var(--accent);
  box-shadow: inset 0 0 0 1px var(--accent);
}

.tool-selector-item.is-selected {
  background: var(--accent-soft);
}

.tool-selector-checkbox {
  margin-top: 4px;
}

.tool-selector-item-body {
  display: grid;
  gap: 8px;
}

.tool-selector-item-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.tool-selector-name {
  overflow-wrap: anywhere;
}

.tool-selector-source {
  flex: 0 0 auto;
  padding: 4px 8px;
  border-radius: 999px;
  background: var(--panel-strong);
  color: var(--muted);
  font-size: 12px;
  font-weight: 600;
}

.tool-selector-description {
  margin: 0;
  color: var(--ink);
  line-height: 1.6;
}

.tool-selector-description-muted,
.tool-selector-empty {
  color: var(--muted);
}

.tool-selector-empty {
  margin: 0;
  padding: 20px;
  border: 1px dashed var(--line);
  border-radius: 18px;
  background: var(--panel);
}

.tool-selector-actions {
  justify-content: flex-end;
  margin-top: 0;
}

@media (max-width: 720px) {
  .reqparam-tools-field,
  .reqparam-tools-textarea {
    min-height: 180px;
  }

  .field-label-row {
    align-items: flex-start;
    flex-direction: column;
  }

  .tool-selector-overlay {
    padding: 16px;
  }

  .tool-selector-dialog {
    max-height: calc(100vh - 32px);
    padding: 20px;
    border-radius: 20px;
  }

  .tool-selector-head {
    flex-direction: column;
  }

  .tool-selector-actions {
    justify-content: flex-start;
  }
}
</style>
