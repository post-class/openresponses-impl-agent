<template>
  <header class="site-header multi-agent-header">
    <div class="brand">
      <span class="brand-title">Multi Agent</span>
      <span class="brand-tag">AI</span>
    </div>
    <nav class="header-links" aria-label="Common navigation>
      <button
        type="button"
        class="header-settings-button"
        aria-label="Open settings"
        ="dialog"
        :aria-expanded="String(isSettingsModalOpen)"
        @click="openSettingsModal"
      >
        <svg
          class="header-settings-icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <circle cx="12" cy="12" r="3.25" />
          <path d="M19.4 15a1 1 0 0 0 .2 1.1l.1.1a1.2 1.2 0 0 1 0 1.7l-1.6 1.6a1.2 1.2 0 0 1-1.7 0l-.1-.1a1 1 0 0 0-1.1-.2 1 1 0 0 0-.6.9v.3a1.2 1.2 0 0 1-1.2 1.2h-2.3a1.2 1.2 0 0 1-1.2-1.2V20a1 1 0 0 0-.7-.9 1 1 0 0 0-1.1.2l-.1.1a1.2 1.2 0 0 1-1.7 0l-1.6-1.6a1.2 1.2 0 0 1 0-1.7l.1-.1A1 1 0 0 0 4.6 15a1 1 0 0 0-.9-.6h-.3a1.2 1.2 0 0 1-1.2-1.2v-2.3a1.2 1.2 0 0 1 1.2-1.2h.3a1 1 0 0 0 .9-.7 1 1 0 0 0-.2-1.1l-.1-.1a1.2 1.2 0 0 1 0-1.7l1.6-1.6a1.2 1.2 0 0 1 1.7 0l.1.1a1 1 0 0 0 1.1.2h.1a1 1 0 0 0 .6-.9v-.3a1.2 1.2 0 0 1 1.2-1.2h2.3a1.2 1.2 0 0 1 1.2 1.2v.3a1 1 0 0 0 .6.9h.1a1 1 0 0 0 1.1-.2l.1-.1a1.2 1.2 0 0 1 1.7 0l1.6 1.6a1.2 1.2 0 0 1 0 1.7l-.1.1a1 1 0 0 0-.2 1.1v.1a1 1 0 0 0 .9.6h.3a1.2 1.2 0 0 1 1.2 1.2v2.3a1.2 1.2 0 0 1-1.2 1.2h-.3a1 1 0 0 0-.9.6z" />
        </svg>
      </button>
    </nav>

    <div
      v-if="isSettingsModalOpen"
      class="settings-modal-overlay"
      @click.self="closeSettingsModal"
    >
      <section
        :class="['settings-modal-card', { 'is-theme-view': activeSettingsView === 'theme' }]"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="
          activeSettingsView === 'theme' ? 'settings-theme-title' : 'settings-modal-title'
        "
      >
        <template v-if="activeSettingsView === 'settings'">
          <div class="settings-modal-head">
            <div class="settings-modal-copy">
              <h2 id="settings-modal-title">setting</h2>
              <p class="panel-note">Manage Multi Agent data stored in this browser.</p>
            </div>
            <button
              type="button"
              class="settings-modal-close"
              aria-label=""Close settings" @click="closeSettingsModal"
            >
              ×
            </button>
          </div>

          <div class="settings-modal-body">
            <button
              type="button"
              class="settings-modal-section settings-modal-section-theme"
              @click="openThemeView"
            >
              <span class="settings-modal-section-title">Theme</span>
              <span class="panel-note settings-modal-section-text">
                UI Switch themes and preview how they'll look on the fly. </span>
            </button>

            <button
              type="button"
              class="settings-modal-section settings-modal-section-danger"
              @click="clearPersistedData"
            >
              <span class="settings-modal-section-title">Delete saved data</span>
              <span class="panel-note settings-modal-section-text">
                `localStorage` Delete all Multi Agent data stored in the ``Multi Agent'' and return to the initial state. </span>
            </button>
          </div>
        </template>

        <theme-selector
          v-else
          :embedded="true"
          :show-back="true"
          :show-close="true"
          back-label="Return to settings"
          ="Theme "Close selection"
          ="h2"
          title-id="settings-theme-title"
          @back="openSettingsView"
          @close="closeSettingsModal"
        />
      </section>
    </div>
  </header>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const onMounted = Vue.onMounted;
const onBeforeUnmount = Vue.onBeforeUnmount;

module.exports = {
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const router = globals.router;
    const isSettingsModalOpen = ref ? ref(false) : { value: false };
    const activeSettingsView = ref ? ref("settings") : { value: "settings" };

    const openSettingsModal = () => {
      activeSettingsView.value = "settings";
      isSettingsModalOpen.value = true;
    };

    const closeSettingsModal = () => {
      isSettingsModalOpen.value = false;
      activeSettingsView.value = "settings";
    };

    const openThemeView = () => {
      activeSettingsView.value = "theme";
    };

    const openSettingsView = () => {
      activeSettingsView.value = "settings";
    };

    const handleWindowKeydown = (event) => {
      if (!event || event.key !== "Escape" || !isSettingsModalOpen.value) {
        return;
      }
      closeSettingsModal();
    };

    const clearPersistedData = async () => {
      const confirmed =
        typeof window === "undefined"
          ? true
          : window.confirm(
              "Delete all saved data. ;
      if (!confirmed) {
        return;
      }
      try {
        if (router) {
          await router.replace("/chat");
        }
      } catch (error) {
        console.warn("settings route replace failed:", error);
      }
      if (store && store.clear_persisted_app_data) {
        store.clear_persisted_app_data();
      }
      closeSettingsModal();
    };

    if (onMounted) {
      onMounted(() => {
        if (typeof window !== "undefined") {
          window.addEventListener("keydown", handleWindowKeydown);
        }
      });
    }

    if (onBeforeUnmount) {
      onBeforeUnmount(() => {
        if (typeof window !== "undefined") {
          window.removeEventListener("keydown", handleWindowKeydown);
        }
      });
    }

    return {
      isSettingsModalOpen,
      activeSettingsView,
      openSettingsModal,
      closeSettingsModal,
      openThemeView,
      openSettingsView,
      clearPersistedData,
    };
  },
};
</script>
