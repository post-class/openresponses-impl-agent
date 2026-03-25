<template>
  <nav class="tab-nav">
    <router-link class="tab-link" to="/chat">Chat</router-link>
    <router-link
      class="tab-link"
      :class="{ 'router-link-active': isAgentsActive }"
      :to="agentsTabUrl"
    >
      Agents
    </router-link>
  </nav>
</template>

<script>
const Vue = window.Vue || {};
const computed = Vue.computed;

module.exports = {
  setup() {
    const globals = window.AppGlobals || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const router = globals.router;
    const route = router ? router.currentRoute : null;
    const agentsTabUrl = computed
      ? computed(() =>
          store && store.selectedThreadId ? `/agents/${store.selectedThreadId}` : "/chat"
        )
      : { value: "/chat" };
    const isAgentsActive = computed
      ? computed(() => {
          const path = route && route.value ? route.value.path || "" : "";
          return path.startsWith("/agents");
        })
      : { value: false };
    return { agentsTabUrl, isAgentsActive };
  },
};
</script>
