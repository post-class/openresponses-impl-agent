<template>
  
  <div class="composer">
    <textarea
      class="composer-textarea"
      rows="4"
      :placeholder="placeholder"
      :value="modelValue"
      :disabled="disabled || isSending"
      @input="onInput"
      @keydown="onKeydown"
    ></textarea>
    <div class="composer-actions">
      <span class="composer-hint">Enter/Shift+Enter line break · Cmd/Ctrl/Win+Enter send</span>
      <div class="composer-buttons">
        <base-button
          variant="ghost"
          :disabled="!isSending"
          @click="$emit('stop')"
        >
          Stop </base-button>
        <base-button
          variant="primary"
          :disabled="disabled || isSending || !trimmedValue"
          @click="$emit('submit')"
        >
          send </base-button>
      </div>
    </div>
  </div>
</template>

<script>

module.exports = {
  props: {
    modelValue: {
      type: String,
      default: "",
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    isSending: {
      type: Boolean,
      default: false,
    },
    placeholder: {
      type: String,
      default: "Enter your message", },
  },
  emits: ["update:modelValue", "submit", "stop"],
  computed: {
    
    trimmedValue() {
      return this.modelValue.trim();
    },
  },
  methods: {
    
    onInput(event) {
      this.$emit("update:modelValue", event.target.value);
    },
    
    onKeydown(event) {
      if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
        event.preventDefault();
        if (!this.disabled && !this.isSending && this.trimmedValue) {
          this.$emit("submit");
        }
      }
    },
  },
};
</script>
