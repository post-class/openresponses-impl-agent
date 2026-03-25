<template>
  
  <main
    :class="['page', 'log-page', { 'is-resizable': isResizable }]"
    ref="logPageRef"
    :style="gridStyle"
  >
    <section class="panel log-panel" ref="logPanelRef">
      <div class="panel-head">
        <h2>Communication log</h2>
        <div class="legend">
          <span class="pill">streaming</span>
          <span class="pill done">completed</span>
          <span class="pill error">error</span>
        </div>
      </div>
      <div ref="logListRef" class="log">
        <template v-if="!store.selectedThread">
          <div class="empty-state compact">
            <strong>Not selected</strong>
            <span>Chat Select a thread on the screen to display the communication log.</span>
          </div>
        </template>
        <template v-else-if="store.selectedEventLogs.length === 0">
          <div class="empty-state compact">
            <strong>There are no logs.</strong>
            <span>The communication log will be displayed after sending the message.</span>
          </div>
        </template>
        <template v-else>
          <div
            v-for="(entry, index) in store.selectedEventLogs"
            :key="`${entry.time}-${index}`"
            class="log-entry"
            :data-status="entry.status"
          >
            <div class="log-meta">
              <span>{{ entry.time }} | {{ entry.eventName }} | {{ entry.status }}</span>
            </div>
            <pre class="log-body">{{ formatPayload(entry.payload) }}</pre>
          </div>
        </template>
      </div>
    </section>

    <div
      class="column-resizer is-center"
      role="separator"
      aria-label="Column boundaries for logs and errors"
      ="vertical"
      v-show="isResizable"
      @pointerdown="onResizerPointerDown($event)"
    ></div>

    <section class="panel error-panel" ref="errorPanelRef">
      <div class="panel-head">
        <h2>error response</h2>
        <span class="pill error">error only</span>
      </div>
      <div ref="errorListRef" class="log">
        <template v-if="!store.selectedThread">
          <div class="empty-state compact">
            <strong>Not selected</strong>
            <span>Chat If you select a thread on the screen, an error response will be displayed.</span>
          </div>
        </template>
        <template v-else-if="errorEntries.length === 0">
          <div class="empty-state compact">
            <strong>There are no errors.</strong>
            <span>If an error response occurs, it will be displayed here.</span>
          </div>
        </template>
        <template v-else>
          <div
            v-for="(entry, index) in errorEntries"
            :key="`${entry.time}-${index}`"
            class="log-entry"
            :data-status="entry.status"
          >
            <div class="log-meta">
              <span>{{ entry.time }} | {{ entry.eventName }} | {{ entry.status }}</span>
            </div>
            <pre class="log-body">{{ formatPayload(entry.payload) }}</pre>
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


module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const logListRef = ref ? ref(null) : { value: null };
    const errorListRef = ref ? ref(null) : { value: null };
    const logPageRef = ref ? ref(null) : { value: null };
    const logPanelRef = ref ? ref(null) : { value: null };
    const errorPanelRef = ref ? ref(null) : { value: null };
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
          const logs = store.selectedEventLogs || [];
          const lastLog = logs.length > 0 ? logs[logs.length - 1] : null;
          const lastType = lastLog && typeof lastLog.eventName === "string" ? lastLog.eventName : "";
          return `${store.selectedThreadId || ""}:${logs.length}:${lastType}`;
        },
        () => {
          scrollToBottom(logListRef);
          scrollToBottom(errorListRef);
        },
        { immediate: true }
      );
    }

    const COLUMN_MIN = {
      left: 360,
      right: 320,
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
      if (!logPageRef.value) {
        return 0;
      }
      const rect = logPageRef.value.getBoundingClientRect();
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
      const fallbackLeft = Math.round(available * 0.7);
      const nextLeft = clamp(fallbackLeft, COLUMN_MIN.left, available - COLUMN_MIN.right);
      columnState.value = {
        left: Math.round(nextLeft),
        right: Math.round(available - nextLeft),
      };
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

    const errorEntries = computed
      ? computed(() => {
          const logs = Array.isArray(store.selectedEventLogs) ? store.selectedEventLogs : [];
          return logs.filter((entry) => entry && entry.status === "error");
        })
      : [];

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

    return {
      store,
      logListRef,
      errorListRef,
      logPageRef,
      logPanelRef,
      errorPanelRef,
      formatPayload,
      errorEntries,
      isResizable,
      gridStyle,
      onResizerPointerDown,
    };
  },
};
</script>
