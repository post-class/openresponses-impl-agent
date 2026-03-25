<template>
  
  <main class="page theme-page">
    <section class="panel theme-panel">
      <theme-selector :show-close="true" close-label="close" @close="closeTheme" />
    </section>
  </main>
</template>

<script>

module.exports = {
  setup() {
    const globals = window.AppGlobals || {};
    const router = globals.router;

    
    const closeTheme = () => {
      if (router && typeof router.back === "function" && window.history.length > 1) {
        router.back();
        return;
      }
      if (router && typeof router.push === "function") {
        router.push("/chat");
        return;
      }
      window.location.hash = "#/chat";
    };

    return {
      closeTheme,
    };
  },
};
</script>
