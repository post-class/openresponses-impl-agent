<template>
  
  <div class="app-root">
    <chat-header />
    <div class="shell-frame">
      <chat-tab-nav />
      <router-view />
    </div>
    <loading-overlay v-if="store.ui.isLoading" />
    <error-toast
      v-if="store.ui.errorMessage"
      :message="store.ui.errorMessage"
      @dismiss="store.clear_error()"
    />
  </div>
</template>

<script>

module.exports = {
  
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    return { store };
  },
};
</script>
