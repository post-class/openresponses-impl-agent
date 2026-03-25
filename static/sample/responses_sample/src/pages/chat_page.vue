<template>
  
  <main class="page chat-page" ref="chatPageRef" :style="gridStyle">
    <section
      class="panel threads-panel"
      ref="threadsPanelRef"
    >
      <div class="section-head threads-head">
        <h1 class="threads-title">Threads</h1>
        <div class="action-row">
          <base-button variant="primary" @click="createThread">
            new
          </base-button>
          <base-button
            variant="danger"
            :disabled="selectedThreadIds.length === 0"
            @click="deleteSelectedThreads"
          >
            del
          </base-button>
        </div>
      </div>

      <div class="threads-body">
        <div
          v-if="store.threads.length === 0"
          class="thread-list thread-list-empty"
        >
          <div class="thread-placeholder">(empty respoinse)</div>
        </div>
        <div v-else class="thread-list">
          <thread-list-item
            v-for="thread in store.threads"
            :key="thread.id"
            :thread="thread"
            :selected="thread.id === store.selectedThreadId"
            :checked="selectedThreadIds.includes(thread.id)"
            @select="selectThread"
            @delete="deleteThread"
            @toggle="toggleThread"
          />
        </div>

      </div>
    </section>

    <div
      class="column-resizer is-left"
      role="separator"
      aria-label="Threads and conversational column boundaries"
      ="vertical"
      v-show="isResizable"
      @pointerdown="onResizerPointerDown('left', $event)"
    ></div>

    <section class="panel conversation-panel">
      <div class="section-head">
        <div>
          <h1>{{ threadTitle }}</h1>
        </div>
      </div>

      <div ref="messageListRef" class="message-feed">
        <div v-if="store.selectedMessages.length === 0" class="empty-state">
          <strong>No conversation yet.</strong>
          <span>Once you send your first message, your conversations will accumulate here.</span>
        </div>
        <message-item
          v-for="message in store.selectedMessages"
          :key="message.id"
          :message="message"
        />
      </div>

      <message-input
        :model-value="store.draftInput"
        :disabled="!store.selectedThread"
        :is-sending="store.isSending"
        placeholder=""Type your questions, instructions, or drafts" @update:modelValue="store.update_draft($event)"
        @submit="submitMessage"
        @stop="store.stop_stream()"
      />

    </section>

    <div
      class="column-resizer is-right"
      role="separator"
      aria-label="Conversation and Stream / payload Column boundaries of "
      ="vertical"
      v-show="isResizable"
      @pointerdown="onResizerPointerDown('right', $event)"
    ></div>

    <section class="panel log-panel" ref="logPanelRef">
      <div class="panel-head">
        <div
          class="tab-nav"
          role="tablist"
          aria-label="Stream and payload tab" >
          <button
            class="tab-link"
            type="button"
            role="tab"
            :aria-selected="activeLogTab === 'payload'"
            :class="{ 'router-link-active': activeLogTab === 'payload' }"
            @click="setLogTab('payload')"
          >
            payload
          </button>
          <button
            class="tab-link"
            type="button"
            role="tab"
            :aria-selected="activeLogTab === 'stream'"
            :class="{ 'router-link-active': activeLogTab === 'stream' }"
            @click="setLogTab('stream')"
          >
            stream
          </button>
        </div>
      </div>

      <div v-show="activeLogTab === 'payload'" class="panel-sub">
        <div class="panel-sub-head">
          <h3>request payload （(editable)</h3>
          <base-button
            variant="ghost"
            :disabled="!store.selectedThread"
            @click="syncPayloadFromForm"
          >
            reset </base-button>
        </div>
        <textarea
          class="payload-preview"
          spellcheck="false"
          :disabled="!store.selectedThread"
          :value="store.selectedPayloadText"
          @input="onPayloadInput"
        ></textarea>
      </div>

      <div v-show="activeLogTab === 'stream'" ref="logListRef" class="log">
        <template v-if="!store.selectedThread">
          <div class="empty-state compact">
            <strong>Not selected</strong>
            <span>Select a thread to display the Stream.</span>
          </div>
        </template>
        <template v-else-if="streamEntries.length === 0">
          <div class="empty-state compact">
            <strong>No output.</strong>
            <span>user_update / final_answer / assistant / error will be displayed when it arrives.</span>
          </div>
        </template>
        <template v-else>
          <div v-for="(entry, index) in streamEntries" :key="entry.key || index" class="log-entry">
            <div v-if="entry.subtitle" class="log-meta">
              <span>{{ entry.subtitle }}</span>
            </div>
            <pre class="log-body">{{ entry.output }}</pre>
          </div>
        </template>
      </div>
    </section>
  </main>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const watch = Vue.watch;
const nextTick = Vue.nextTick;
const computed = Vue.computed;
const onMounted = Vue.onMounted;
const onBeforeUnmount = Vue.onBeforeUnmount;
const STREAM_ERROR_MESSAGE = "An error occurred. Check the logs.";


module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const messageListRef = ref ? ref(null) : { value: null };
    const logListRef = ref ? ref(null) : { value: null };
    const selectedThreadIds = ref ? ref([]) : { value: [] };
    const chatPageRef = ref ? ref(null) : { value: null };
    const threadsPanelRef = ref ? ref(null) : { value: null };
    const logPanelRef = ref ? ref(null) : { value: null };
    const isResizable = ref ? ref(false) : { value: false };
    const containerWidth = ref ? ref(0) : { value: 0 };
    const columnState = ref ? ref({ left: 0, right: 0 }) : { value: { left: 0, right: 0 } };

    const scrollToBottom = async (targetRef) => {
      if (!nextTick) {
        return;
      }
      await nextTick();
      if (targetRef.value) {
        targetRef.value.scrollTop = targetRef.value.scrollHeight;
      }
    };

    
    const resolveLogTab = (value) =>
      value === "stream" ? value : "payload";

    const activeLogTab = computed
      ? computed(() => resolveLogTab(store.ui ? store.ui.activeChatLogTab : "payload"))
      : { value: "payload" };

    if (watch) {
      watch(
        () => {
          const messages = store.selectedMessages;
          const lastMessage = messages.length > 0 ? messages[messages.length - 1] : null;
          const lastText = lastMessage && typeof lastMessage.text === "string" ? lastMessage.text : "";
          return `${store.selectedThreadId || ""}:${messages.length}:${lastText}`;
        },
        () => {
          scrollToBottom(messageListRef);
        },
        { immediate: true }
      );

      watch(
        () => {
          const logs = store.selectedEventLogs || [];
          const lastLog = logs.length > 0 ? logs[logs.length - 1] : null;
          const lastType = lastLog && typeof lastLog.eventName === "string" ? lastLog.eventName : "";
          return `${store.selectedThreadId || ""}:${logs.length}:${lastType}`;
        },
        () => {
          scrollToBottom(logListRef);
        },
        { immediate: true }
      );

      watch(
        () => store.threads.map((thread) => thread.id).join(","),
        () => {
          const available = new Set(store.threads.map((thread) => thread.id));
          selectedThreadIds.value = selectedThreadIds.value.filter((id) => available.has(id));
        },
        { immediate: true }
      );
    }

    
    const setLogTab = (tab) => {
      const resolved = resolveLogTab(tab);
      if (store.ui) {
        store.ui.activeChatLogTab = resolved;
      }
      if (resolved === "stream") {
        scrollToBottom(logListRef);
      }
    };

    const COLUMN_MIN = {
      left: 240,
      middle: 360,
      right: 300,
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
      if (!chatPageRef.value) {
        return 0;
      }
      const rect = chatPageRef.value.getBoundingClientRect();
      return rect ? rect.width : 0;
    };

    const getResizableAvailability = () => {
      if (typeof window === "undefined") {
        return false;
      }
      const largeScreen = window.matchMedia
        ? window.matchMedia("(min-width: 1201px)").matches
        : window.innerWidth >= 1201;
      const width = getContainerWidth() || window.innerWidth || 0;
      const available = width - COLUMN_RESIZER_WIDTH * 2;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.middle + COLUMN_MIN.right;
      return largeScreen && available >= minTotal;
    };

    const updateContainerWidth = () => {
      containerWidth.value = getContainerWidth();
    };

    const clampColumns = () => {
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH * 2;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.middle + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      let leftWidth = columnState.value.left || COLUMN_MIN.left;
      let rightWidth = columnState.value.right || COLUMN_MIN.right;
      leftWidth = clamp(leftWidth, COLUMN_MIN.left, available - COLUMN_MIN.middle - COLUMN_MIN.right);
      rightWidth = clamp(rightWidth, COLUMN_MIN.right, available - COLUMN_MIN.middle - leftWidth);
      const middleWidth = available - leftWidth - rightWidth;
      if (middleWidth < COLUMN_MIN.middle) {
        rightWidth = clamp(
          available - COLUMN_MIN.middle - leftWidth,
          COLUMN_MIN.right,
          available - COLUMN_MIN.middle - COLUMN_MIN.left
        );
      }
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
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH * 2;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.middle + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      columnState.value = {
        left: Math.round(available * 0.3),
        right: Math.round(available * 0.3),
      };
      clampColumns();
    };

    const gridStyle = computed
      ? computed(() => {
          if (!isResizable.value) {
            return {};
          }
          const available = containerWidth.value - COLUMN_RESIZER_WIDTH * 2;
          const minTotal = COLUMN_MIN.left + COLUMN_MIN.middle + COLUMN_MIN.right;
          if (available < minTotal) {
            return {};
          }
          const leftWidth = columnState.value.left || COLUMN_MIN.left;
          const rightWidth = columnState.value.right || COLUMN_MIN.right;
          const middleWidth = Math.max(available - leftWidth - rightWidth, COLUMN_MIN.middle);
          return {
            gridTemplateColumns: `${leftWidth}px var(--column-resizer-width) ${middleWidth}px var(--column-resizer-width) ${rightWidth}px`,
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

    let activeResizeEdge = null;
    let resizeStartX = 0;
    let resizeStartLeft = 0;
    let resizeStartRight = 0;

    const stopResizing = () => {
      if (typeof window === "undefined") {
        return;
      }
      activeResizeEdge = null;
      window.removeEventListener("pointermove", handlePointerMove);
      window.removeEventListener("pointerup", stopResizing);
      window.removeEventListener("pointercancel", stopResizing);
      if (typeof document !== "undefined" && document.body) {
        document.body.classList.remove("is-resizing");
      }
    };

    const handlePointerMove = (event) => {
      if (!activeResizeEdge || !isResizable.value) {
        return;
      }
      const deltaX = event.clientX - resizeStartX;
      const available = containerWidth.value - COLUMN_RESIZER_WIDTH * 2;
      const minTotal = COLUMN_MIN.left + COLUMN_MIN.middle + COLUMN_MIN.right;
      if (available < minTotal) {
        return;
      }
      if (activeResizeEdge === "left") {
        const nextLeft = clamp(
          resizeStartLeft + deltaX,
          COLUMN_MIN.left,
          available - COLUMN_MIN.middle - resizeStartRight
        );
        columnState.value = {
          left: Math.round(nextLeft),
          right: resizeStartRight,
        };
        return;
      }
      if (activeResizeEdge === "right") {
        const nextRight = clamp(
          resizeStartRight - deltaX,
          COLUMN_MIN.right,
          available - COLUMN_MIN.middle - resizeStartLeft
        );
        columnState.value = {
          left: resizeStartLeft,
          right: Math.round(nextRight),
        };
      }
    };

    const onResizerPointerDown = (edge, event) => {
      if (!event || event.button !== 0 || !isResizable.value) {
        return;
      }
      event.preventDefault();
      updateContainerWidth();
      clampColumns();
      activeResizeEdge = edge;
      resizeStartX = event.clientX;
      resizeStartLeft = columnState.value.left;
      resizeStartRight = columnState.value.right;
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

    if (onMounted) {
      onMounted(() => {
        updateResizableState();
        syncInitialColumns();
        if (typeof window !== "undefined") {
          window.addEventListener("resize", handleWindowResize);
        }
      });
    }

    if (onBeforeUnmount) {
      onBeforeUnmount(() => {
        stopResizing();
        if (typeof window !== "undefined") {
          window.removeEventListener("resize", handleWindowResize);
        }
      });
    }

    
    const createThread = () => {
      store.create_thread();
    };

    
    const selectThread = (threadId) => {
      store.select_thread(threadId);
    };

    
    const deleteThread = (threadId) => {
      store.delete_thread(threadId);
    };

    
    const toggleThread = (threadId, isChecked) => {
      const current = Array.isArray(selectedThreadIds.value) ? selectedThreadIds.value.slice() : [];
      if (isChecked && !current.includes(threadId)) {
        selectedThreadIds.value = current.concat(threadId);
        return;
      }
      if (!isChecked && current.includes(threadId)) {
        selectedThreadIds.value = current.filter((id) => id !== threadId);
      }
    };

    
    const deleteSelectedThreads = () => {
      if (!selectedThreadIds.value.length) {
        return;
      }
      store.delete_threads(selectedThreadIds.value);
      selectedThreadIds.value = [];
    };

    
    const syncPayloadFromForm = () => {
      store.sync_payload_from_form();
    };

    
    const submitMessage = () => {
      setLogTab("stream");
      store.send_message();
    };

    
    const onPayloadInput = (event) => {
      if (!store.selectedThreadId) {
        return;
      }
      store.set_payload_edited(store.selectedThreadId, true);
      store.set_payload_text(store.selectedThreadId, event.target.value);
    };

    
    const parseJsonArgument = (raw) => {
      if (typeof raw !== "string") {
        return null;
      }
      const trimmed = raw.trim();
      if (!trimmed) {
        return null;
      }
      try {
        return JSON.parse(trimmed);
      } catch (error) {
        return null;
      }
    };

    
    const extractToolArguments = (payload, toolName, requiredType) => {
      if (!payload || typeof payload !== "object" || !toolName) {
        return null;
      }
      const candidates = [];
      const pushItems = (items) => {
        if (Array.isArray(items)) {
          candidates.push(...items);
        }
      };

      pushItems(payload.content);
      pushItems(payload.output);

      if (payload.item && typeof payload.item === "object") {
        candidates.push(payload.item);
      }

      if (payload.content && typeof payload.content === "object") {
        candidates.push(payload.content);
        pushItems(payload.content.content);
        pushItems(payload.content.output);
        if (payload.content.response && typeof payload.content.response === "object") {
          candidates.push(payload.content.response);
          pushItems(payload.content.response.output);
        }
      }

      if (payload.response && typeof payload.response === "object") {
        candidates.push(payload.response);
        pushItems(payload.response.content);
        pushItems(payload.response.output);
      }

      if (payload.type || payload.name) {
        candidates.push(payload);
      }

      for (const candidate of candidates) {
        if (!candidate || typeof candidate !== "object") {
          continue;
        }
        if (requiredType && candidate.type !== requiredType) {
          continue;
        }
        if (candidate.name === toolName && typeof candidate.arguments === "string") {
          return {
            arguments: candidate.arguments,
            callId: typeof candidate.call_id === "string" ? candidate.call_id : "",
            type: candidate.type || "",
          };
        }
        if (candidate.tool_name === toolName && typeof candidate.arguments === "string") {
          return {
            arguments: candidate.arguments,
            callId: typeof candidate.call_id === "string" ? candidate.call_id : "",
            type: candidate.type || "",
          };
        }
        if (
          candidate.tool_call &&
          candidate.tool_call.name === toolName &&
          typeof candidate.tool_call.arguments === "string"
        ) {
          return {
            arguments: candidate.tool_call.arguments,
            callId: typeof candidate.tool_call.call_id === "string" ? candidate.tool_call.call_id : "",
            type: candidate.type || "",
          };
        }
        if (
          candidate.content &&
          candidate.content.tool_call &&
          candidate.content.tool_call.name === toolName &&
          typeof candidate.content.tool_call.arguments === "string"
        ) {
          return {
            arguments: candidate.content.tool_call.arguments,
            callId: typeof candidate.content.tool_call.call_id === "string"
              ? candidate.content.tool_call.call_id
              : "",
            type: candidate.type || "",
          };
        }
      }
      return null;
    };

    
    const formatUserUpdate = (updatePayload, fallbackArgs) => {
      const lines = [];
      const currentProgress =
        updatePayload && typeof updatePayload.current_progress === "string"
          ? updatePayload.current_progress.trim()
          : "";
      if (currentProgress) {
        lines.push("current_progress");
        lines.push(currentProgress);
      }
      const plan = Array.isArray(updatePayload?.overall_plan) ? updatePayload.overall_plan : [];
      if (lines.length > 0) {
        lines.push("");
      }
      lines.push("overall_plan");
      if (plan.length === 0) {
        if (!currentProgress && typeof fallbackArgs === "string" && fallbackArgs.trim()) {
          lines.push(fallbackArgs.trim());
        } else {
          lines.push("(empty)");
        }
        return lines.join("\n");
      }
      plan.forEach((step) => {
        if (!step || typeof step !== "object") {
          return;
        }
        const stepNumber =
          typeof step.step_number === "number"
            ? step.step_number
            : typeof step.step_number === "string" && step.step_number.trim()
              ? Number(step.step_number)
              : null;
        const label =
          typeof stepNumber === "number" && !Number.isNaN(stepNumber)
            ? `${stepNumber}.`
            : "-";
        const status = typeof step.status === "string" ? step.status.trim() : "";
        const toolName = typeof step.tool_name === "string" ? step.tool_name.trim() : "";
        const description = typeof step.description === "string" ? step.description.trim() : "";
        const statusLabel = status ? `[${status}]` : "";
        const toolLabel = toolName ? toolName : "";
        const mainParts = [statusLabel, toolLabel].filter(Boolean).join(" ");
        const detail = description ? `- ${description}` : "";
        const line = [label, mainParts, detail].filter(Boolean).join(" ").trim();
        if (line) {
          lines.push(line);
        }
      });
      return lines.join("\n");
    };

    
    const extractAssistantMessage = (payload) => {
      if (!payload || typeof payload !== "object") {
        return null;
      }
      const items = [];
      const pushItems = (entries) => {
        if (Array.isArray(entries)) {
          items.push(...entries);
        }
      };

      pushItems(payload.content);
      pushItems(payload.output);

      if (payload.content && typeof payload.content === "object") {
        pushItems(payload.content.content);
        pushItems(payload.content.output);
        if (payload.content.response && typeof payload.content.response === "object") {
          pushItems(payload.content.response.output);
        }
      }

      if (payload.response && typeof payload.response === "object") {
        pushItems(payload.response.content);
        pushItems(payload.response.output);
      }

      if (items.length === 0) {
        return null;
      }

      const texts = [];
      let messageId = "";
      items.forEach((item) => {
        if (!item || typeof item !== "object") {
          return;
        }
        if (item.type !== "message" || item.role !== "assistant") {
          return;
        }
        if (!messageId && typeof item.id === "string") {
          messageId = item.id;
        }
        if (Array.isArray(item.content)) {
          item.content.forEach((content) => {
            if (content && typeof content.text === "string") {
              texts.push(content.text);
            }
          });
          return;
        }
        if (item.content && typeof item.content.text === "string") {
          texts.push(item.content.text);
        }
      });
      const output = texts.join("");
      if (!output) {
        return null;
      }
      return {
        key: messageId,
        output,
        subtitle: "assistant",
      };
    };

    
    const extractStreamEntry = (payload) => {
      if (payload && payload.status === "error") {
        return {
          key: typeof payload.id === "string" ? payload.id : "",
          output: STREAM_ERROR_MESSAGE,
          subtitle: "error",
        };
      }

      if (payload && payload.type === "response.output_text.delta") {
        const delta = payload.delta || "";
        const itemId = payload.item_id || "";
        const outputIndex = payload.output_index !== undefined ? payload.output_index : "";
        const contentIndex = payload.content_index !== undefined ? payload.content_index : "";
        return {
          key: `${itemId}-${outputIndex}-${contentIndex}-${payload.sequence_number || ""}`,
          output: `delta: ${delta}`,
          subtitle: "output_text.delta",
        };
      }

      if (payload && payload.type === "response.function_call_arguments.delta") {
        const delta = payload.delta || "";
        const itemId = payload.item_id || "";
        const outputIndex = payload.output_index !== undefined ? payload.output_index : "";
        return {
          key: `${itemId}-${outputIndex}-${payload.sequence_number || ""}`,
          output: `delta: ${delta}`,
          subtitle: "function_call_arguments.delta",
        };
      }

      if (payload && payload.type === "response.content_part.done") {
        const part = payload.part || {};
        const text = part.text || "";
        if (text) {
          const itemId = payload.item_id || "";
          const outputIndex = payload.output_index !== undefined ? payload.output_index : "";
          const contentIndex = payload.content_index !== undefined ? payload.content_index : "";
          return {
            key: `${itemId}-${outputIndex}-${contentIndex}`,
            output: text,
            subtitle: "content_part.done",
          };
        }
      }

      const userUpdate = extractToolArguments(payload, "front_user_update", "function_call");
      if (userUpdate && typeof userUpdate.arguments === "string") {
        const parsed = parseJsonArgument(userUpdate.arguments);
        const output = formatUserUpdate(parsed, userUpdate.arguments);
        return {
          key: userUpdate.callId || "",
          output,
          subtitle: "user_update",
        };
      }

      const finalAnswer = extractToolArguments(payload, "front_final_answer");
      if (finalAnswer && finalAnswer.type !== "tool_result") {
        const parsed = parseJsonArgument(finalAnswer.arguments);
        const message =
          parsed && typeof parsed.message === "string" ? parsed.message.trim() : "";
        const output = message || finalAnswer.arguments;
        if (output) {
          return {
            key: finalAnswer.callId || "",
            output,
            subtitle: "final_answer",
          };
        }
      }

      const assistantMessage = extractAssistantMessage(payload);
      if (assistantMessage && assistantMessage.output) {
        return assistantMessage;
      }

      return null;
    };

    const streamEntries = computed
      ? computed(() => {
          if (!store.selectedThreadId) {
            return [];
          }
          const logs = Array.isArray(store.selectedEventLogs) ? store.selectedEventLogs : [];
          const entries = [];
          for (let index = 0; index < logs.length; index += 1) {
            const entry = logs[index];

            if (entry && entry.payload && entry.payload.type === "response.completed") {
              continue;
            }
            const extracted = extractStreamEntry(entry ? entry.payload : null);
            if (!extracted || !extracted.output) {
              continue;
            }
            entries.push({
              key:
                extracted.key ||
                (entry && entry.time ? `${entry.time}-${index}` : `${index}`),
              output: extracted.output,
              subtitle: extracted.subtitle || "",
            });
          }
          return entries;
        })
      : [];

    return {
      store,
      messageListRef,
      logListRef,
      activeLogTab,
      setLogTab,
      selectedThreadIds,
      chatPageRef,
      threadsPanelRef,
      logPanelRef,
      createThread,
      selectThread,
      deleteThread,
      deleteSelectedThreads,
      toggleThread,
      syncPayloadFromForm,
      submitMessage,
      onPayloadInput,
      streamEntries,
      isResizable,
      gridStyle,
      onResizerPointerDown,
    };
  },
  computed: {
    
    threadTitle() {
      return this.store.selectedThread ? this.store.selectedThread.title : "Messages";
    },
  },
};
</script>
