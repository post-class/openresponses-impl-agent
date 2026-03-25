<template>
  <div :class="['theme-selector', { 'theme-selector-embedded': embedded }]">
    <div class="section-head theme-head">
      <div class="theme-head-copy">
        <button
          v-if="showBack"
          type="button"
          class="theme-back"
          :aria-label="backLabel"
          @click="$emit('back')"
        >
          {{ backLabel }}
        </button>
        <component :is="titleTag" :id="titleId || null" class="theme-title-heading">
          Theme
        </component>
      </div>
      <div class="theme-actions">
        <span class="theme-current">the current: {{ currentThemeLabel }}</span>
        <button
          v-if="showClose"
          type="button"
          class="theme-close"
          :aria-label="closeLabel"
          @click="$emit('close')"
        >
          ×
        </button>
      </div>
    </div>

    <div class="theme-grid">
      <button
        type="button"
        class="theme-card"
        data-preview="carbon"
        :data-selected="currentTheme === 'carbon'"
        @click="applyTheme('carbon')"
      >
        <div class="theme-card-head">
          <span class="theme-title">IBM Carbon</span>
          <span v-if="currentTheme === 'carbon'" class="theme-badge">Selected</span>
        </div>
        <div class="theme-card-body">
          <div class="theme-overview">
            <p class="theme-caption">IBM Carbon Gray 10 base.</p>
            <div class="theme-swatch theme-swatch-carbon" aria-hidden="true">
              <span></span>
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">panel</span>
              <div class="theme-panel-preview" aria-hidden="true">
                <div class="theme-panel-title">Section</div>
                <div class="theme-panel-text">Atmosphere of the settings panel</div>
              </div>
            </div>
          </div>
          <div class="theme-preview">
            <div class="theme-preview-section">
              <span class="theme-preview-label">tab</span>
              <div class="theme-tab-preview" aria-hidden="true">
                <span class="theme-tab is-active">Chat</span>
                <span class="theme-tab">Logs</span>
                <span class="theme-tab">Req Pram</span>
              </div>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">button</span>
              <div class="theme-button-preview" aria-hidden="true">
                <span class="theme-button theme-button-primary">Primary</span>
                <span class="theme-button theme-button-secondary">Secondary</span>
                <span class="theme-button theme-button-ghost">Ghost</span>
              </div>
            </div>
          </div>
        </div>
      </button>

      <button
        type="button"
        class="theme-card"
        data-preview="material"
        :data-selected="currentTheme === 'material'"
        @click="applyTheme('material')"
      >
        <div class="theme-card-head">
          <span class="theme-title">Material Design</span>
          <span v-if="currentTheme === 'material'" class="theme-badge">Selected</span>
        </div>
        <div class="theme-card-body">
          <div class="theme-overview">
            <p class="theme-caption">Clean and sharp UI color scheme.</p>
            <div class="theme-swatch theme-swatch-material" aria-hidden="true">
              <span></span>
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">panel</span>
              <div class="theme-panel-preview" aria-hidden="true">
                <div class="theme-panel-title">Section</div>
                <div class="theme-panel-text">Atmosphere of the settings panel</div>
              </div>
            </div>
          </div>
          <div class="theme-preview">
            <div class="theme-preview-section">
              <span class="theme-preview-label">tab</span>
              <div class="theme-tab-preview" aria-hidden="true">
                <span class="theme-tab is-active">Chat</span>
                <span class="theme-tab">Logs</span>
                <span class="theme-tab">Req Pram</span>
              </div>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">button</span>
              <div class="theme-button-preview" aria-hidden="true">
                <span class="theme-button theme-button-primary">Primary</span>
                <span class="theme-button theme-button-secondary">Secondary</span>
                <span class="theme-button theme-button-ghost">Ghost</span>
              </div>
            </div>
          </div>
        </div>
      </button>

      <button
        type="button"
        class="theme-card"
        data-preview="original"
        :data-selected="currentTheme === 'original'"
        @click="applyTheme('original')"
      >
        <div class="theme-card-head">
          <span class="theme-title">original</span>
          <span v-if="currentTheme === 'original'" class="theme-badge">Selected</span>
        </div>
        <div class="theme-card-body">
          <div class="theme-overview">
            <p class="theme-caption">Current color scheme and typography.</p>
            <div class="theme-swatch theme-swatch-original" aria-hidden="true">
              <span></span>
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">panel</span>
              <div class="theme-panel-preview" aria-hidden="true">
                <div class="theme-panel-title">Section</div>
                <div class="theme-panel-text">Atmosphere of the settings panel</div>
              </div>
            </div>
          </div>
          <div class="theme-preview">
            <div class="theme-preview-section">
              <span class="theme-preview-label">tab</span>
              <div class="theme-tab-preview" aria-hidden="true">
                <span class="theme-tab is-active">Chat</span>
                <span class="theme-tab">Logs</span>
                <span class="theme-tab">Req Pram</span>
              </div>
            </div>
            <div class="theme-preview-section">
              <span class="theme-preview-label">button</span>
              <div class="theme-button-preview" aria-hidden="true">
                <span class="theme-button theme-button-primary">Primary</span>
                <span class="theme-button theme-button-secondary">Secondary</span>
                <span class="theme-button theme-button-ghost">Ghost</span>
              </div>
            </div>
          </div>
        </div>
      </button>
    </div>
  </div>
</template>

<script>
module.exports = {
  props: {
    embedded: {
      type: Boolean,
      default: false,
    },
    showBack: {
      type: Boolean,
      default: false,
    },
    showClose: {
      type: Boolean,
      default: false,
    },
    backLabel: {
      type: String,
      default: "Return to settings", },
    closeLabel: {
      type: String,
      default: "close", },
    titleTag: {
      type: String,
      default: "h1",
    },
    titleId: {
      type: String,
      default: "",
    },
  },
  emits: ["back", "close"],
  setup() {
    const globals = window.AppGlobals || {};
    const Vue = window.Vue || {};
    const store = globals.useAppStore ? globals.useAppStore() : globals.store;
    const computed = Vue.computed;

    const resolveTheme = () => {
      if (store && store.preferences && typeof store.preferences.theme === "string") {
        return store.preferences.theme;
      }
      return globals.ThemeService ? globals.ThemeService.getDefaultThemeId() : "carbon";
    };

    const currentTheme = computed ? computed(() => resolveTheme()) : { value: resolveTheme() };

    const themeLabels = {
      original: "Original",
       };

    const resolveLabel = (themeId) => themeLabels[themeId] || themeLabels.original;

    const currentThemeLabel = computed
      ? computed(() => resolveLabel(currentTheme.value))
      : { value: resolveLabel(currentTheme.value) };

    const applyTheme = (themeId) => {
      if (store && store.set_theme) {
        store.set_theme(themeId);
      }
    };

    return {
      currentTheme,
      currentThemeLabel,
      applyTheme,
    };
  },
};
</script>
