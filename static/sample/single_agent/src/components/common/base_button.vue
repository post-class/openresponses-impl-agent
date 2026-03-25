<template>
  
  <button
    :type="type"
    :disabled="disabled"
    :class="['button', variantClass, { 'button-block': block }]"
    @click="$emit('click', $event)"
  >
    <slot />
  </button>
</template>

<script>

module.exports = {
  props: {
    type: {
      type: String,
      default: "button",
    },
    variant: {
      type: String,
      default: "primary",
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    block: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["click"],
  computed: {
    
    variantClass() {
      return `button-${this.variant}`;
    },
  },
};
</script>
