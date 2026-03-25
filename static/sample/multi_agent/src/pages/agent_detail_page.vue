<template>
  <main class="page agent-detail-page">
    <section
      :class="['agent-layout', { 'is-resizable': isLayoutResizable }]"
      ref="agentLayoutRef"
      :style="layoutGridStyle"
    >
      <section class="panel agents-panel">
        <div class="panel-sub-head agents-head">
          <div class="agents-head-text">
            <h2>
              <span class="agents-title">Agents</span>
              <span class="agents-thread-id">thread: {{ threadIdLabel }}</span>
            </h2>
            <p class="panel-note agents-note">The agent has separate data for each thread.</p>
            <p class="panel-note agents-note">Requests will only be sent to checked agents.</p>
          </div>
          <base-button variant="primary" :disabled="!activeThread" @click="openAddAgentDialog">
            add
          </base-button>
        </div>
        <div class="agents-body">
          <div v-if="!activeThread" class="empty-state compact">
            <strong>Thread not found.</strong>
            <span>Chat Please select a thread.</span>
          </div>
          <div v-else-if="!activeThread.agents || activeThread.agents.length === 0" class="empty-state compact">
            <strong>No agent.</strong>
            <span>`add` Please add the agent with .</span>
          </div>
          <div v-else class="agent-list">
            <agent-list-item
              v-for="agent in activeThread.agents"
              :key="agent.id"
              :agent="agent"
              :selected="agent.id === agentId"
              @toggle="toggleAgent"
              @open="openAgentDetail"
              @delete="deleteAgent"
            />
          </div>
        </div>
      </section>

      <div
        class="column-resizer is-center"
        role="separator"
        aria-label="Agents and Detail column boundaries"
        ="vertical"
        v-show="isLayoutResizable"
        @pointerdown="onLayoutResizerPointerDown"
      ></div>

      <section class="panel detail-shell">
        <div class="detail-header">
          <div>
            <h1 v-if="activeAgent">{{ activeAgent.name }}</h1>
            <h1 v-else>Agent Detail</h1>
          </div>
          <p class="panel-note">
            Req Param for each agent / Logs Manage here. </p>
        </div>

        <template v-if="activeAgent && activeThread">
          <div class="tab-nav detail-tabs">
            <button
              class="tab-link"
              type="button"
              :class="{ 'router-link-active': activeTab === 'reqparam' }"
              @click="activeTab = 'reqparam'"
            >
              Req Param
            </button>
            <button
              class="tab-link"
              type="button"
              :class="{ 'router-link-active': activeTab === 'logs' }"
              @click="activeTab = 'logs'"
            >
              Logs
            </button>
          </div>

          <section
            v-show="activeTab === 'logs'"
            :class="['detail-log-grid', { 'is-resizable': isLogResizable }]"
            ref="detailLogGridRef"
            :style="logGridStyle"
          >
            <section class="panel log-panel">
              <div class="panel-head">
                <h2>Communication log</h2>
                <div class="legend">
                  <span class="pill">streaming</span>
                  <span class="pill done">completed</span>
                  <span class="pill error">error</span>
                </div>
              </div>
              <div ref="logListRef" class="log">
                <template v-if="agentLogs.length === 0">
                  <div class="empty-state compact">
                    <strong>There are no logs.</strong>
                    <span>The communication log will be displayed after sending the message.</span>
                  </div>
                </template>
                <template v-else>
                  <div
                    v-for="(entry, index) in agentLogs"
                    :key="`${entry.created_at}-${index}`"
                    class="log-entry"
                    :data-status="entry.status"
                  >
                    <div class="log-meta">
                      <span>{{ formatTime(entry.created_at) }} | {{ entry.event_name }} | {{ entry.status }}</span>
                    </div>
                    <pre class="log-body">{{ formatPayload(entry.payload) }}</pre>
                  </div>
                </template>
              </div>
            </section>

            <div
              class="column-resizer is-center"
              role="separator"
              aria-label="Column boundaries for communication logs and error logs"
              ="vertical"
              v-show="isLogResizable"
              @pointerdown="onLogResizerPointerDown"
            ></div>

            <section class="panel error-panel">
              <div class="panel-head">
                <h2>error response</h2>
                <span class="pill error">error only</span>
              </div>
              <div ref="errorListRef" class="log">
                <template v-if="errorEntries.length === 0">
                  <div class="empty-state compact">
                    <strong>There are no errors.</strong>
                    <span>If an error response occurs, it will be displayed here.</span>
                  </div>
                </template>
                <template v-else>
                  <div
                    v-for="(entry, index) in errorEntries"
                    :key="`${entry.created_at}-${index}`"
                    class="log-entry"
                    :data-status="entry.status"
                  >
                    <div class="log-meta">
                      <span>{{ formatTime(entry.created_at) }} | {{ entry.event_name }} | {{ entry.status }}</span>
                    </div>
                    <pre class="log-body">{{ formatPayload(entry.payload) }}</pre>
                  </div>
                </template>
              </div>
            </section>
          </section>

          <section
            v-show="activeTab === 'reqparam'"
            :class="['detail-settings-grid', { 'is-resizable': isSettingsResizable }]"
            ref="detailSettingsGridRef"
            :style="settingsGridSectionStyle"
          >
          <section class="panel form-panel">
              <p class="panel-note">
                Send settings exclusively for this agent.  </p>

              <div
                class="reqparam-form-body"
                @input="markSettingsDirty"
                @change="markSettingsDirty"
                @focusout="handleFormFocusOut"
              >
                <div class="field-grid">
                  <label class="field">
                    <span>agent name</span>
                    <input
                      class="field-control"
                      type="text"
                      v-model="agentName"
                      data-skip-autosave="true"
                      @blur="handleAgentNameBlur"
                    />
                  </label>
                  <label class="field field-wide">
                    <span>instructions</span>
                    <textarea
                      class="field-control field-control-textarea"
                      rows="3"
                      v-model="form.instructions"
                    ></textarea>
                  </label>
                  <label class="field field-wide">
                    <span>endpoint</span>
                    <input class="field-control" type="text" v-model="form.endpoint" />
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
                    <input class="field-control" type="number" step="0.1" v-model="form.top_p" />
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
                    <input class="field-control" type="number" step="0.1" v-model="form.temperature" />
                  </label>
                  <label class="field">
                    <span>max_tool_calls</span>
                    <input class="field-control" type="number" step="1" v-model="form.max_tool_calls" />
                  </label>
                  <label class="field">
                    <span>max_output_tokens</span>
                    <input class="field-control" type="number" step="1" v-model="form.max_output_tokens" />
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
                    <input class="field-control" type="text" v-model="form.previous_response_id" />
                  </label>
                </div>

                <div class="field reqparam-tools-field">
                  <div class="field-label-row">
                    <span>tools</span>
                    <base-button class="tool-select-button" variant="secondary" type="button" @click="openToolSelector">
                      choice </base-button>
                  </div>
                  <textarea
                    class="field-control field-control-textarea reqparam-tools-textarea"
                    rows="5"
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
              aria-label=""Settings form and payload column boundaries"
              ="vertical"
              v-show="isSettingsResizable"
              @pointerdown="onSettingsResizerPointerDown"
            ></div>

            <section class="panel payload-panel">
              <div class="panel-head">
                <h2>payload（sample)</h2>
              </div>
              <p v-if="payloadError" class="panel-note field-note-error">{{ payloadError }}</p>
              <textarea
                class="payload-preview"
                readonly
                spellcheck="false"
                wrap="off"
                :value="samplePayloadText"
              ></textarea>
            </section>
          </section>
        </template>

        <div v-else class="empty-state">
          <strong>Please select an agent.</strong>
          <span>Choose from the list on the left, or`add` Please add a new one.</span>
        </div>
      </section>
    </section>

    <div
      v-if="isAddAgentDialogOpen"
      class="dialog-overlay"
      @click.self="closeAddAgentDialog"
    >
      <section class="dialog-card" role="dialog" aria-modal="true" aria-labelledby="agent-dialog-title">
        <h3 id="agent-dialog-title">Add Agent</h3>
        <p class="panel-note">Please enter the agent name to add.</p>
        <input
          v-model="newAgentName"
          class="field-control"
          type="text"
          placeholder="Agent 2"
          @keydown.enter.prevent="confirmAddAgent"
        />
        <p v-if="dialogErrorMessage" class="field-note field-note-error">{{ dialogErrorMessage }}</p>
        <div class="actions dialog-actions">
          <base-button variant="secondary" @click="closeAddAgentDialog">cancel</base-button>
          <base-button variant="primary" @click="confirmAddAgent">addition</base-button>
        </div>
      </section>
    </div>

    <div
      v-if="isToolSelectorOpen"
      class="tool-selector-overlay"
      @click.self="closeToolSelector"
    >
      <section class="tool-selector-dialog" role="dialog" aria-modal="true" aria-labelledby="tool-selector-title">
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
              <p v-if="option.description" class="tool-selector-description">{{ option.description }}</p>
              <p v-else class="tool-selector-description tool-selector-description-muted">No explanation.</p>
            </div>
          </label>
        </div>

        <div class="actions tool-selector-actions">
          <base-button variant="secondary" type="button" @click="clearToolSelectionDraft">Full release</base-button>
          <base-button variant="secondary" type="button" @click="closeToolSelector">cancel</base-button>
          <base-button variant="primary" type="button" :disabled="availableToolOptions.length === 0" @click="applyToolSelection">
            reflection </base-button>
        </div>
      </section>
    </div>
  </main>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const reactive = Vue.reactive;
const computed = Vue.computed;
const watch = Vue.watch;
const nextTick = Vue.nextTick;
const onMounted = Vue.onMounted;
const onBeforeUnmount = Vue.onBeforeUnmount;

module.exports = {
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const router = globals.router;
    const route = router.currentRoute;
    const ConfigService = globals.ConfigService;
    const SettingsModel = globals.SettingsModel;
    const ToolsService = globals.ToolsService;
    const AgentModel = globals.AgentModel;
    const MultiAgentChatService = globals.MultiAgentChatService;

    const activeTab = ref ? ref("reqparam") : { value: "reqparam" };
    const logListRef = ref ? ref(null) : { value: null };
    const errorListRef = ref ? ref(null) : { value: null };
    const agentName = ref ? ref("") : { value: "" };
    const modelError = ref ? ref("") : { value: "" };
    const availableModels = ref ? ref([]) : { value: [] };
    const availableTools = ref ? ref(null) : { value: null };
    const settingsDirty = ref ? ref(false) : { value: false };
    const isToolSelectorOpen = ref ? ref(false) : { value: false };
    const draftToolSelectionKeys = ref ? ref([]) : { value: [] };
    const isAddAgentDialogOpen = ref ? ref(false) : { value: false };
    const newAgentName = ref ? ref("") : { value: "" };
    const dialogErrorMessage = ref ? ref("") : { value: "" };
    const agentLayoutRef = ref ? ref(null) : { value: null };
    const detailLogGridRef = ref ? ref(null) : { value: null };
    const detailSettingsGridRef = ref ? ref(null) : { value: null };
    const form = reactive({
      endpoint: "",
      model: "",
      tool_choice: "auto",
      instructions: "",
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
      api_base_url: SettingsModel.createDefault().api_base_url,
    });

    const threadId = computed
      ? computed(() => (route.value && route.value.params ? route.value.params.threadId || "" : ""))
      : { value: "" };
    const threadIdLabel = computed ? computed(() => threadId.value || "Not selected"): { value: "" };
    const agentId = computed
      ? computed(() => (route.value && route.value.params ? route.value.params.agentId || "" : ""))
      : { value: "" };
    const activeThread = computed
      ? computed(() => store.get_thread_by_id(threadId.value))
      : { value: null };
    const activeAgent = computed
      ? computed(() => store.get_agent(threadId.value, agentId.value))
      : { value: null };
    const agentLogs = computed
      ? computed(() => (activeAgent.value && Array.isArray(activeAgent.value.event_logs) ? activeAgent.value.event_logs : []))
      : [];
    const errorEntries = computed
      ? computed(() => agentLogs.value.filter((entry) => entry && entry.status === "error"))
      : [];
    const availableToolOptions = computed
      ? computed(() => ToolsService.resolveToolSelectionOptions(availableTools.value))
      : [];
    const toolSelectorStatusMessage = computed
      ? computed(() => {
          if (!activeAgent.value) {
            return "Agent not found. ;
          }
          if (availableTools.value == null) {
            return "Loading available tools. ;
          }
          if (availableToolOptions.value.length === 0) {
            return "There are no tools available for selection. ;
          }
          return "";
        })
      : { value: "" };

    const COLUMN_RESIZER_WIDTH = 24;
    const SETTINGS_FORM_MIN_WIDTH = 240;
    const PAYLOAD_PREVIEW_MIN_WIDTH = 240;
    const PAYLOAD_PANEL_MIN_WIDTH = 290;

    const clamp = (value, min, max) => {
      if (Number.isNaN(value)) {
        return min;
      }
      if (max < min) {
        return min;
      }
      return Math.min(Math.max(value, min), max);
    };

    const createColumnResizer = ({ containerRef, minLeft, minRight, breakpoint, initialLeftRatio }) => {
      const isResizable = ref ? ref(false) : { value: false };
      const containerWidth = ref ? ref(0) : { value: 0 };
      const columnState = ref ? ref({ left: 0, right: 0 }) : { value: { left: 0, right: 0 } };

      const getContainerWidth = () => {
        if (!containerRef.value) {
          return 0;
        }
        const rect = containerRef.value.getBoundingClientRect();
        return rect ? rect.width : 0;
      };

      const getResizableAvailability = () => {
        if (typeof window === "undefined") {
          return false;
        }
        const largeScreen = window.matchMedia
          ? window.matchMedia(`(min-width: ${breakpoint}px)`).matches
          : window.innerWidth >= breakpoint;
        const width = getContainerWidth() || window.innerWidth || 0;
        const available = width - COLUMN_RESIZER_WIDTH;
        const minTotal = minLeft + minRight;
        return largeScreen && available >= minTotal;
      };

      const updateContainerWidth = () => {
        containerWidth.value = getContainerWidth();
      };

      const clampColumns = () => {
        const available = containerWidth.value - COLUMN_RESIZER_WIDTH;
        const minTotal = minLeft + minRight;
        if (available < minTotal) {
          return;
        }
        let leftWidth = columnState.value.left || minLeft;
        leftWidth = clamp(leftWidth, minLeft, available - minRight);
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
        const minTotal = minLeft + minRight;
        if (available < minTotal) {
          return;
        }
        const fallbackRatio = typeof initialLeftRatio === "number" ? initialLeftRatio : 0.5;
        const fallbackLeft = Math.round(available * fallbackRatio);
        const nextLeft = clamp(fallbackLeft, minLeft, available - minRight);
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
            const minTotal = minLeft + minRight;
            if (available < minTotal) {
              return {};
            }
            const leftWidth = columnState.value.left || minLeft;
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
        const minTotal = minLeft + minRight;
        if (available < minTotal) {
          return;
        }
        const nextLeft = clamp(
          resizeStartLeft + deltaX,
          minLeft,
          available - minRight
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

      const handleContainerResize = () => {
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

      let resizeObserver = null;

      const start = () => {
        updateResizableState();
        syncInitialColumns();
        if (typeof window !== "undefined") {
          window.addEventListener("resize", handleContainerResize);
          if (typeof ResizeObserver !== "undefined" && containerRef && containerRef.value) {
            resizeObserver = new ResizeObserver(() => {
              handleContainerResize();
            });
            resizeObserver.observe(containerRef.value);
          }
        }
      };

      const stop = () => {
        stopResizing();
        if (typeof window !== "undefined") {
          window.removeEventListener("resize", handleContainerResize);
          if (resizeObserver) {
            resizeObserver.disconnect();
            resizeObserver = null;
          }
        }
      };

      return {
        isResizable,
        gridStyle,
        onResizerPointerDown,
        start,
        stop,
        syncInitialColumns,
      };
    };

    const layoutResizer = createColumnResizer({
      containerRef: agentLayoutRef,
      minLeft: 240,
      minRight: 720,
      breakpoint: 1081,
      initialLeftRatio: 0.3,
    });

    const logResizer = createColumnResizer({
      containerRef: detailLogGridRef,
      minLeft: 320,
      minRight: 320,
      breakpoint: 1081,
      initialLeftRatio: 0.5,
    });

    const settingsResizer = createColumnResizer({
      containerRef: detailSettingsGridRef,
      minLeft: SETTINGS_FORM_MIN_WIDTH,
      minRight: PAYLOAD_PANEL_MIN_WIDTH,
      breakpoint: 1081,
      initialLeftRatio: 0.5,
    });

    const settingsGridSectionStyle = computed
      ? computed(() => ({
          "--settings-form-min-width": `${SETTINGS_FORM_MIN_WIDTH}px`,
          "--payload-preview-min-width": `${PAYLOAD_PREVIEW_MIN_WIDTH}px`,
          "--payload-panel-min-width": `${PAYLOAD_PANEL_MIN_WIDTH}px`,
          ...(settingsResizer.gridStyle.value || {}),
        }))
      : { value: {} };

    const normalizeForm = () => SettingsModel.normalize(form);

    const syncFormFromAgent = () => {
      if (!activeAgent.value) {
        return;
      }
      agentName.value = activeAgent.value.name;
      const settings = activeAgent.value.settings || SettingsModel.createDefault();
      Object.keys(form).forEach((key) => {
        form[key] = settings[key] || "";
      });
      form.api_base_url = settings.api_base_url || SettingsModel.createDefault().api_base_url;
    };

    const loadAvailableModels = async () => {
      modelError.value = "";
      availableModels.value = [];
      try {
        const payload = await ConfigService.fetchConfigByUrl();
        const models = ConfigService.normalizeAvailableModels(payload);
        availableModels.value = models;
        if (models.length > 0 && !models.includes(form.model)) {
          form.model = models[0];
        }
      } catch (error) {
        modelError.value = error instanceof Error ? error.message : String(error);
      }
    };

    const loadAvailableTools = async () => {
      availableTools.value = null;
      try {
        availableTools.value = await store.fetch_available_tools();
      } catch (error) {
        availableTools.value = {};
      }
    };

    const ensureValidAgentRoute = () => {
      if (!activeThread.value) {
        return;
      }
      const agents = Array.isArray(activeThread.value.agents) ? activeThread.value.agents : [];
      if (agents.length === 0) {
        return;
      }
      const exists = agents.some((agent) => agent.id === agentId.value);
      if (!exists && threadId.value) {
        router.replace(`/agents/${threadId.value}/${agents[0].id}`);
      }
    };

    if (watch) {
      watch(
        () =>
          `${threadId.value}:${agentId.value}:${
            activeThread.value && Array.isArray(activeThread.value.agents)
              ? activeThread.value.agents.map((agent) => agent.id).join(",")
              : ""
          }`,
        () => {
          if (threadId.value) {
            store.select_thread(threadId.value);
          }
          ensureValidAgentRoute();
        },
        { immediate: true }
      );

      watch(
        () => `${threadId.value}:${agentId.value}:${activeAgent.value ? activeAgent.value.updated_at : ""}`,
        async () => {
          syncFormFromAgent();
          await loadAvailableModels();
          await loadAvailableTools();
          if (nextTick) {
            await nextTick();
            if (logListRef.value) {
              logListRef.value.scrollTop = logListRef.value.scrollHeight;
            }
            if (errorListRef.value) {
              errorListRef.value.scrollTop = errorListRef.value.scrollHeight;
            }
          }
        },
        { immediate: true }
      );

      watch(
        () => form.api_base_url,
        async () => {
          await loadAvailableModels();
          await loadAvailableTools();
        }
      );

      watch(
        () => `${agentLogs.value.length}:${errorEntries.value.length}`,
        async () => {
          if (!nextTick) {
            return;
          }
          await nextTick();
          if (logListRef.value) {
            logListRef.value.scrollTop = logListRef.value.scrollHeight;
          }
          if (errorListRef.value) {
            errorListRef.value.scrollTop = errorListRef.value.scrollHeight;
          }
        },
        { immediate: true }
      );

      watch(
        () => activeTab.value,
        async () => {
          if (!nextTick) {
            return;
          }
          await nextTick();
          layoutResizer.syncInitialColumns();
          logResizer.syncInitialColumns();
          settingsResizer.syncInitialColumns();
        },
        { immediate: true }
      );
    }

    if (onMounted) {
      onMounted(() => {
        layoutResizer.start();
        logResizer.start();
        settingsResizer.start();
      });
    }

    if (onBeforeUnmount) {
      onBeforeUnmount(() => {
        layoutResizer.stop();
        logResizer.stop();
        settingsResizer.stop();
      });
    }

    const hasSettingsChanges = computed
      ? computed(() => {
          if (!activeAgent.value) {
            return false;
          }
          const normalizedForm = JSON.stringify(normalizeForm());
          const normalizedPersisted = JSON.stringify(
            SettingsModel.normalize(activeAgent.value.persisted_settings)
          );
          return normalizedForm !== normalizedPersisted;
        })
      : { value: false };

    const samplePayloadState = computed
      ? computed(() => {
          if (!activeAgent.value || !activeThread.value) {
            return {
              payload: null,
              error: "",
            };
          }
          try {
            const previewAgent = JSON.parse(JSON.stringify(activeAgent.value));
            previewAgent.name = agentName.value.trim() || previewAgent.name;
            previewAgent.settings = normalizeForm();
            const tools = previewAgent.settings.tools_json.trim()
              ? []
              : ToolsService.resolveToolsPayload(availableTools.value);
            return {
              payload: MultiAgentChatService.build_request_body({
                thread: JSON.parse(JSON.stringify(activeThread.value)),
                agent: previewAgent,
                tools,
              }),
              error: "",
            };
          } catch (error) {
            return {
              payload: null,
              error: error instanceof Error ? error.message : String(error),
            };
          }
        })
      : { value: { payload: null, error: "" } };

    const payloadError = computed
      ? computed(() => samplePayloadState.value.error)
      : { value: "" };
    const samplePayloadText = computed
      ? computed(() =>
          samplePayloadState.value.payload
            ? JSON.stringify(samplePayloadState.value.payload, null, 2)
            : ""
        )
      : { value: "" };

    const openAddAgentDialog = () => {
      if (!activeThread.value) {
        return;
      }
      isAddAgentDialogOpen.value = true;
      dialogErrorMessage.value = "";
      newAgentName.value = store.generate_next_agent_name(activeThread.value);
    };

    const closeAddAgentDialog = () => {
      isAddAgentDialogOpen.value = false;
      dialogErrorMessage.value = "";
      newAgentName.value = "";
    };

    const confirmAddAgent = () => {
      try {
        store.add_agent(threadId.value, newAgentName.value);
        closeAddAgentDialog();
        ensureValidAgentRoute();
      } catch (error) {
        dialogErrorMessage.value = error instanceof Error ? error.message : String(error);
      }
    };

    const openAgentDetail = (targetAgentId) => {
      if (!threadId.value || !targetAgentId) {
        return;
      }
      router.push(`/agents/${threadId.value}/${targetAgentId}`);
    };

    const deleteAgent = (targetAgentId) => {
      if (!threadId.value || !targetAgentId) {
        return;
      }
      store.delete_agent(threadId.value, targetAgentId);
    };

    const toggleAgent = (targetAgentId, checked) => {
      if (!threadId.value || !targetAgentId) {
        return;
      }
      store.toggle_agent_checked(threadId.value, targetAgentId, checked);
    };

    const formatPayload = (payload) => {
      if (payload == null) {
        return "";
      }
      if (typeof payload === "string") {
        return payload;
      }
      return JSON.stringify(payload, null, 2);
    };

    const formatTime = (value) =>
      value
        ? new Date(value).toLocaleTimeString("ja-JP", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          })
        : "-";

    const isToolSelected = (key) => draftToolSelectionKeys.value.includes(key);

    const toggleToolSelection = (key, checked) => {
      const nextKeys = draftToolSelectionKeys.value.slice();
      if (checked && !nextKeys.includes(key)) {
        draftToolSelectionKeys.value = nextKeys.concat(key);
        return;
      }
      if (!checked && nextKeys.includes(key)) {
        draftToolSelectionKeys.value = nextKeys.filter((entry) => entry !== key);
      }
    };

    const clearToolSelectionDraft = () => {
      draftToolSelectionKeys.value = [];
    };

    const openToolSelector = async () => {
      await loadAvailableTools();
      try {
        const selectedTools = ToolsService.parseToolsJson(form.tools_json || "[]");
        draftToolSelectionKeys.value = ToolsService.resolveToolKeys(selectedTools);
        isToolSelectorOpen.value = true;
      } catch (error) {
        store.set_error(error instanceof Error ? error.message : String(error));
      }
    };

    const closeToolSelector = () => {
      isToolSelectorOpen.value = false;
    };

    const applyToolSelection = () => {
      const selectedTools = availableToolOptions.value
        .filter((option) => draftToolSelectionKeys.value.includes(option.key))
        .map((option) => option.requestTool);
      form.tools_json = ToolsService.formatToolsJson(selectedTools);
      closeToolSelector();
      saveSettings();
    };

    const saveSettings = () => {
      if (!activeAgent.value || !activeThread.value) {
        return;
      }
      try {
        const previousAgentName = activeAgent.value.name;
        const otherNames = activeThread.value.agents
          .filter((entry) => entry.id !== activeAgent.value.id)
          .map((entry) => entry.name);
        const previousAutoInstructions = AgentModel.build_default_instructions(previousAgentName, otherNames);
        const followsAutoInstructions =
          activeAgent.value.instructions_auto && form.instructions === previousAutoInstructions;

        if (followsAutoInstructions) {
          const latestAgent = store.get_agent(threadId.value, agentId.value);
          const latestOtherNames = activeThread.value.agents
            .filter((entry) => entry.id !== latestAgent.id)
            .map((entry) => entry.name);
          form.instructions = AgentModel.build_default_instructions(latestAgent.name, latestOtherNames);
        }

        store.save_agent_settings(threadId.value, agentId.value, normalizeForm());
        syncFormFromAgent();
      } catch (error) {
        store.set_error(error instanceof Error ? error.message : String(error));
      }
    };

    const shouldIgnoreAutosaveTarget = (event) => {
      const target = event && event.target ? event.target : null;
      return Boolean(target && target.dataset && target.dataset.skipAutosave === "true");
    };

    const markSettingsDirty = (event) => {
      if (shouldIgnoreAutosaveTarget(event)) {
        return;
      }
      settingsDirty.value = true;
    };

    const handleFormFocusOut = (event) => {
      if (shouldIgnoreAutosaveTarget(event)) {
        return;
      }
      if (!settingsDirty.value) {
        return;
      }
      settingsDirty.value = false;
      if (!hasSettingsChanges.value) {
        return;
      }
      saveSettings();
    };

    const handleAgentNameBlur = () => {
      if (!activeAgent.value || !activeThread.value) {
        return;
      }
      const trimmed = agentName.value.trim();
      if (!trimmed) {
        agentName.value = activeAgent.value.name;
        return;
      }
      if (trimmed === activeAgent.value.name) {
        agentName.value = trimmed;
        return;
      }
      try {
        agentName.value = trimmed;
        store.rename_agent(threadId.value, agentId.value, trimmed);
      } catch (error) {
        store.set_error(error instanceof Error ? error.message : String(error));
        agentName.value = activeAgent.value.name;
      }
    };

    const resetToDefault = () => {
      try {
        store.reset_agent_settings(threadId.value, agentId.value);
        syncFormFromAgent();
      } catch (error) {
        store.set_error(error instanceof Error ? error.message : String(error));
      }
    };

    return {
      store,
      activeTab,
      agentId,
      threadIdLabel,
      activeThread,
      activeAgent,
      agentLogs,
      errorEntries,
      logListRef,
      errorListRef,
      agentName,
      form,
      availableModels,
      modelError,
      saveSettings,
      resetToDefault,
      formatPayload,
      formatTime,
      payloadError,
      samplePayloadText,
      isAddAgentDialogOpen,
      newAgentName,
      dialogErrorMessage,
      agentLayoutRef,
      detailLogGridRef,
      detailSettingsGridRef,
      isLayoutResizable: layoutResizer.isResizable,
      layoutGridStyle: layoutResizer.gridStyle,
      onLayoutResizerPointerDown: layoutResizer.onResizerPointerDown,
      isLogResizable: logResizer.isResizable,
      logGridStyle: logResizer.gridStyle,
      onLogResizerPointerDown: logResizer.onResizerPointerDown,
      isSettingsResizable: settingsResizer.isResizable,
      settingsGridSectionStyle,
      onSettingsResizerPointerDown: settingsResizer.onResizerPointerDown,
      openAddAgentDialog,
      closeAddAgentDialog,
      confirmAddAgent,
      openAgentDetail,
      deleteAgent,
      toggleAgent,
      isToolSelectorOpen,
      draftToolSelectionKeys,
      availableToolOptions,
      toolSelectorStatusMessage,
      isToolSelected,
      toggleToolSelection,
      clearToolSelectionDraft,
      openToolSelector,
      closeToolSelector,
      applyToolSelection,
      markSettingsDirty,
      handleFormFocusOut,
      handleAgentNameBlur,
    };
  },
};
</script>

<style scoped>
.agent-detail-page {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.agent-layout {
  display: grid;
  grid-template-columns: minmax(240px, 30%) minmax(360px, 1fr);
  grid-template-rows: minmax(0, 1fr);
  grid-template-areas: "agents detail";
  gap: 1rem;
  align-items: stretch;
  flex: 1 1 auto;
  min-height: 0;
}

.agent-layout.is-resizable {
  grid-template-columns:
    minmax(240px, 30%)
    var(--column-resizer-width)
    minmax(360px, 1fr);
  grid-template-areas: "agents resizer detail";
  column-gap: 0;
}

.agent-layout > .agents-panel {
  grid-area: agents;
}

.agent-layout > .detail-shell {
  grid-area: detail;
}

.agents-panel,
.detail-shell {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  min-height: 72vh;
  min-width: 0;
}

.detail-shell {
  overflow-x: hidden;
  gap: 0;
  min-height: 0;
}

.agents-body,
.log {
  min-height: 0;
}

.agents-body {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
  flex: 1;
}

.agents-head {
  align-items: flex-start;
}

.agents-head-text {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  min-width: 0;
  flex: 1 1 auto;
}

.agents-thread-id {
  display: block;
  font-size: 0.5rem;
  line-height: 1.2;
  overflow-wrap: anywhere;
  word-break: break-all;
}

.agents-note {
  overflow-wrap: anywhere;
  word-break: break-word;
}

.agent-list {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.detail-header h1 {
  font-size: 1.5rem;
  margin: 0;
}

.detail-tabs {
  align-self: flex-start;
  margin-bottom: 0;
}

.detail-log-grid,
.detail-settings-grid {
  display: grid;
  gap: 1rem;
  overflow-x: hidden;
  flex: 1 1 auto;
  min-height: 0;
}

.detail-log-grid .log-panel,
.detail-log-grid .error-panel {
  display: flex;
  flex-direction: column;
  min-height: 0;
  min-width: 0;
}

.detail-log-grid .log {
  flex: 1 1 auto;
  min-height: 0;
  min-width: 0;
  overflow-x: auto;
}

.detail-settings-grid .form-panel {
  min-height: 0;
  overflow-y: auto;
  overflow-x: auto;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.detail-settings-grid .payload-panel {
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.detail-log-grid .log-body {
  white-space: pre;
}

.detail-settings-grid.is-resizable .reqparam-form-body {
  min-width: var(--settings-form-min-width, 360px);
}

.detail-settings-grid.is-resizable .payload-preview {
  min-width: var(--payload-preview-min-width, 360px);
}

.detail-log-grid,
.detail-settings-grid {
  grid-template-columns: minmax(320px, 1fr) minmax(320px, 1fr);
  grid-template-areas: "log error";
}

.detail-log-grid.is-resizable,
.detail-settings-grid.is-resizable {
  grid-template-columns:
    minmax(320px, 1fr)
    var(--column-resizer-width)
    minmax(320px, 1fr);
  grid-template-areas: "log resizer error";
  column-gap: 0;
}

.detail-settings-grid {
  grid-template-columns:
    minmax(var(--settings-form-min-width, 240px), 1fr)
    minmax(var(--payload-panel-min-width, 290px), 1fr);
  grid-template-areas: "form payload";
}

.detail-settings-grid.is-resizable {
  grid-template-columns:
    minmax(var(--settings-form-min-width, 240px), 1fr)
    var(--column-resizer-width)
    minmax(var(--payload-panel-min-width, 290px), 1fr);
  grid-template-areas: "form resizer payload";
}

.detail-log-grid > .log-panel {
  grid-area: log;
}

.detail-log-grid > .error-panel {
  grid-area: error;
}

.detail-settings-grid > .form-panel {
  grid-area: form;
}

.detail-settings-grid > .payload-panel {
  grid-area: payload;
  min-width: var(--payload-panel-min-width, 410px);
}

.dialog-overlay {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  background: rgba(15, 18, 28, 0.7);
  z-index: 20;
}

.dialog-card {
  width: min(420px, 100%);
  padding: 1.2rem;
  border-radius: 1rem;
  background: var(--color-surface-raised, #1f2430);
  border: 1px solid var(--color-border-subtle, rgba(255, 255, 255, 0.12));
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.dialog-actions {
  justify-content: flex-end;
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

@media (max-width: 1080px) {
  .agent-layout {
    grid-template-columns: 1fr;
    grid-template-areas:
      "agents"
      "detail";
  }

  .agents-panel,
  .detail-shell {
    min-height: auto;
  }

  .detail-log-grid,
  .detail-settings-grid {
    grid-template-columns: 1fr;
    grid-template-areas:
      "log"
      "error";
  }

  .detail-settings-grid {
    grid-template-areas:
      "form"
      "payload";
  }

  .detail-header {
    flex-direction: column;
  }
}
</style>
