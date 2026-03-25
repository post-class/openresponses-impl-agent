<template>
  
  <main class="page split-page">
    <section class="panel conversation-panel">
      <div class="section-head">
        <div>
          <h1>{{ threadTitle }}</h1>
          <p class="panel-note">
            History of selected thread `/responses` Send to. </p>
        </div>
        <div class="action-row">
          <base-button variant="ghost" @click="openThreads">Threads</base-button>
          <base-button variant="secondary" @click="openSettings">Req Pram</base-button>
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
        @submit="store.send_message()"
        @stop="store.stop_stream()"
      />
    </section>

    <aside class="panel side-panel">
      <h2>Thread Meta</h2>
      <div class="meta-card">
        <span class="selection-label">Thread ID</span>
        <strong>{{ threadIdLabel }}</strong>
      </div>
      <div class="meta-card">
        <span class="selection-label">Messages</span>
        <strong>{{ store.selectedMessages.length }}</strong>
      </div>
      <div class="meta-card">
        <span class="selection-label">Model</span>
        <strong>{{ store.settings.model }}</strong>
      </div>
      <div class="meta-card">
        <span class="selection-label">Instructions</span>
        <p class="meta-copy">{{ instructionsLabel }}</p>
      </div>
    </aside>
  </main>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const watch = Vue.watch;
const nextTick = Vue.nextTick;


module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const router = globals.router;
    const messageListRef = ref ? ref(null) : { value: null };

    
    const scrollToBottom = async () => {
      if (!nextTick) {
        return;
      }
      await nextTick();
      if (messageListRef.value) {
        messageListRef.value.scrollTop = messageListRef.value.scrollHeight;
      }
    };

    if (watch) {
      watch(
        () => {
          const messages = store.selectedMessages;
          const lastMessage = messages.length > 0 ? messages[messages.length - 1] : null;
          const lastText = lastMessage && typeof lastMessage.text === "string" ? lastMessage.text : "";
          return `${store.selectedThreadId || ""}:${messages.length}:${lastText}`;
        },
        () => {
          scrollToBottom();
        },
        { immediate: true }
      );
    }

    
    const openThreads = () => {
      router.push("/chat/threads");
    };

    
    const openSettings = () => {
      router.push("/settings");
    };

    return {
      store,
      messageListRef,
      openThreads,
      openSettings,
    };
  },
  computed: {
    
    threadTitle() {
      return this.store.selectedThread ? this.store.selectedThread.title : "Messages";
    },
    
    threadIdLabel() {
      return this.store.selectedThread ? this.store.selectedThread.id : "-";
    },
    
    instructionsLabel() {
      const value = this.store.settings.instructions;
      return value && value.trim().length > 0 ? value : "Not set";
    },
  },
};
</script>
