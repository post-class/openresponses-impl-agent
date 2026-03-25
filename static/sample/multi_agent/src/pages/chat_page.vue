<template>
  <main
    :class="['page', 'multi-chat-page', { 'is-resizable': isResizable }]"
    ref="chatPageRef"
    :style="gridStyle"
  >
    <section class="panel threads-panel">
      <div class="section-head threads-head">
        <h1 class="threads-title">Threads</h1>
        <div class="action-row">
          <base-button variant="primary" @click="createThread">new</base-button>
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
        <div v-if="store.threads.length === 0" class="thread-list thread-list-empty">
          <div class="thread-placeholder">(empty response)</div>
        </div>
        <div v-else class="thread-list">
          <thread-list-item
            v-for="thread in store.threads"
            :key="thread.id"
            :thread="thread"
            :selected="thread.id === store.selectedThreadId"
            :checked="selectedThreadIds.includes(thread.id)"
            :message-count="threadMessageCount(thread)"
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
          <p class="panel-note">
            It will be sent to all checked agents at the same time.  </p>
        </div>
      </div>

      <div ref="messageListRef" class="message-feed">
        <div v-if="store.selectedThreadMessages.length === 0" class="empty-state">
          <strong>No conversation yet.</strong>
          <span>Once you send your first message, it will be aggregated here.</span>
        </div>
        <message-item
          v-for="message in store.selectedThreadMessages"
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
      aria-label="Conversation and Stream / files Column boundaries of "
      ="vertical"
      v-show="isResizable"
      @pointerdown="onResizerPointerDown('right', $event)"
    ></div>

    <section class="panel side-panel">
      <div class="panel-head">
        <div class="tab-nav" role="tablist" aria-label="stream and the files tab">
          <button
            class="tab-link"
            type="button"
            :class="{ 'router-link-active': activeLogTab === 'stream' }"
            @click="setLogTab('stream')"
          >
            stream
          </button>
          <button
            class="tab-link"
            type="button"
            :class="{ 'router-link-active': activeLogTab === 'files' }"
            @click="setLogTab('files')"
          >
            files
          </button>
        </div>
      </div>

      <div v-show="activeLogTab === 'stream'" ref="logListRef" class="log">
        <template v-if="!store.selectedThread">
          <div class="empty-state compact">
            <strong>Not selected</strong>
            <span>Select a thread to display the stream.</span>
          </div>
        </template>
        <template v-else-if="store.selectedThreadStreamEntries.length === 0">
          <div class="empty-state compact">
            <strong>No output.</strong>
            <span>Displays the aggregated stream of each agent after sending.</span>
          </div>
        </template>
        <template v-else>
          <div
            v-for="(entry, index) in store.selectedThreadStreamEntries"
            :key="entry.key || index"
            class="log-entry"
          >
            <div class="log-meta">
              <span>{{ entry.speaker_name }} | {{ entry.subtitle }} | {{ formatTime(entry.created_at) }}</span>
            </div>
            <pre class="log-body">{{ entry.output }}</pre>
          </div>
        </template>
      </div>

      <div v-show="activeLogTab === 'files'" class="panel-sub">
        <thread-files-panel
          :thread-id="store.selectedThreadId || ''"
          :api-base-url="store.selectedThreadFilesApiBaseUrl"
        />
      </div>
    </section>

  </main>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const watch = Vue.watch;
const computed = Vue.computed;
const nextTick = Vue.nextTick;
const onMounted = Vue.onMounted;
const onBeforeUnmount = Vue.onBeforeUnmount;

module.exports = {
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const MultiAgentChatService = globals.MultiAgentChatService;
    const selectedThreadIds = ref ? ref([]) : { value: [] };
    const activeLogTab = computed
      ? computed(() => {
          const value = store.ui ? store.ui.activeChatLogTab : "stream";
          return value === "files" ? "files" : "stream";
        })
      : { value: "stream" };
    const messageListRef = ref ? ref(null) : { value: null };
    const logListRef = ref ? ref(null) : { value: null };
    const chatPageRef = ref ? ref(null) : { value: null };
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

    if (watch) {
      watch(
        () => {
          const messages = store.selectedThreadMessages || [];
          const lastMessage = messages.length > 0 ? messages[messages.length - 1] : null;
          return `${store.selectedThreadId || ""}:${messages.length}:${lastMessage ? lastMessage.id : ""}`;
        },
        () => {
          scrollToBottom(messageListRef);
        },
        { immediate: true }
      );

      watch(
        () => {
          const entries = store.selectedThreadStreamEntries || [];
          const lastEntry = entries.length > 0 ? entries[entries.length - 1] : null;
          return `${store.selectedThreadId || ""}:${entries.length}:${lastEntry ? lastEntry.key : ""}`;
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
      const resolved = tab === "files" ? "files" : "stream";
      store.ui.activeChatLogTab = resolved;
      if (resolved === "stream") {
        scrollToBottom(logListRef);
      }
    };

    const COLUMN_MIN = {
      left: 220,
      middle: 360,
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
        ? window.matchMedia("(min-width: 1181px)").matches
        : window.innerWidth >= 1181;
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
      setLogTab("stream");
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

    const submitMessage = () => {
      setLogTab("stream");
      store.send_message();
    };

    const threadMessageCount = (thread) => MultiAgentChatService.count_display_messages(thread);

    const formatTime = (value) =>
      value
        ? new Date(value).toLocaleTimeString("ja-JP", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          })
        : "-";

    return {
      store,
      selectedThreadIds,
      activeLogTab,
      messageListRef,
      logListRef,
      chatPageRef,
      isResizable,
      gridStyle,
      onResizerPointerDown,
      createThread,
      selectThread,
      deleteThread,
      toggleThread,
      deleteSelectedThreads,
      setLogTab,
      submitMessage,
      threadMessageCount,
      formatTime,
    };
  },
  computed: {
    threadTitle() {
      return this.store.selectedThread ? this.store.selectedThread.title : "Messages";
    },
  },
};
</script>

<style scoped>
.multi-chat-page {
  display: grid;
  grid-template-columns: minmax(220px, 280px) minmax(360px, 1fr) minmax(280px, 360px);
  grid-template-areas: "threads conversation side";
  gap: 1rem;
  align-items: stretch;
}

.multi-chat-page.is-resizable {
  grid-template-columns:
    minmax(220px, 280px)
    var(--column-resizer-width)
    minmax(360px, 1fr)
    var(--column-resizer-width)
    minmax(280px, 360px);
  grid-template-areas: "threads resizer-left conversation resizer-right side";
  column-gap: 0;
}

.threads-body,
.message-feed,
.log {
  min-height: 0;
}

.panel {
  min-height: 72vh;
}

.threads-panel,
.conversation-panel,
.side-panel {
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 72vh;
}

.multi-chat-page > .threads-panel {
  grid-area: threads;
}

.multi-chat-page > .conversation-panel {
  grid-area: conversation;
}

.multi-chat-page > .side-panel {
  grid-area: side;
}

@media (max-width: 1180px) {
  .multi-chat-page {
    grid-template-columns: 1fr;
    grid-template-areas:
      "threads"
      "conversation"
      "side";
  }

  .multi-chat-page > .threads-panel,
  .multi-chat-page > .conversation-panel,
  .multi-chat-page > .side-panel {
    grid-area: auto;
  }

  .panel {
    min-height: auto;
  }
}
</style>
