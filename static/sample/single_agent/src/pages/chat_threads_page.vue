<template>
  
  <main class="page split-page">
    <section class="panel">
      <div class="section-head">
        <div>
          <h1>Threads</h1>
          <p class="panel-note">
            OpenResponses Manage conversation units sent to.  </p>
        </div>
        <base-button variant="primary" @click="createThread">
          New Thread
        </base-button>
      </div>

      <div v-if="store.threads.length === 0" class="empty-state">
        <strong>There are no threads.</strong>
        <span>Start the conversation by creating your first thread.</span>
      </div>

      <div v-else class="thread-list">
        <thread-list-item
          v-for="thread in store.threads"
          :key="thread.id"
          :thread="thread"
          :selected="thread.id === store.selectedThreadId"
          @select="selectThread"
          @delete="deleteThread"
        />
      </div>
    </section>

    <aside class="panel side-panel">
      <h2>Current Selection</h2>
      <div v-if="store.selectedThread" class="stack">
        <div class="selection-card">
          <span class="selection-label">Title</span>
          <strong>{{ store.selectedThread.title }}</strong>
          <span class="selection-meta">
            {{ store.selectedThread.messages.length }} messages
          </span>
        </div>
        <base-button variant="primary" block @click="openSelectedThread">
          Open selected thread </base-button>
      </div>
      <div v-else class="empty-state compact">
        <strong>Not selected</strong>
        <span>Select a thread to proceed to the Messages screen.</span>
      </div>

      <div class="meta-card">
        <span class="selection-label">Model</span>
        <strong>{{ store.settings.model }}</strong>
      </div>
      <div class="meta-card">
        <span class="selection-label">API Base URL</span>
        <strong>{{ store.settings.api_base_url }}</strong>
      </div>
      <base-button variant="ghost" block @click="openSettings">
        Open settings </base-button>
    </aside>
  </main>
</template>

<script>

module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const router = globals.router;

    
    const createThread = () => {
      store.create_thread();
      router.push("/chat/messages");
    };

    
    const selectThread = (threadId) => {
      store.select_thread(threadId);
    };

    
    const deleteThread = (threadId) => {
      store.delete_thread(threadId);
    };

    
    const openSelectedThread = () => {
      if (!store.selectedThread) {
        return;
      }
      router.push("/chat/messages");
    };

    
    const openSettings = () => {
      router.push("/settings");
    };

    return {
      store,
      createThread,
      selectThread,
      deleteThread,
      openSelectedThread,
      openSettings,
    };
  },
};
</script>
