<template>
  
  <label class="field">
    <span v-if="label" class="field-label">{{ label }}</span>
    <textarea
      v-if="isTextarea"
      class="field-control field-control-textarea"
      :rows="rows"
      :placeholder="placeholder"
      :value="modelValue"
      :readonly="readonly"
      @input="onInput"
    ></textarea>
    <input
      v-else
      class="field-control"
      :type="type"
      :placeholder="placeholder"
      :value="modelValue"
      :readonly="readonly"
      @input="onInput"
    />
  </label>
</template>

<script>

module.exports = {
  props: {
    modelValue: {
      type: String,
      default: "",
    },
    label: {
      type: String,
      default: "",
    },
    type: {
      type: String,
      default: "text",
    },
    rows: {
      type: Number,
      default: 4,
    },
    placeholder: {
      type: String,
      default: "",
    },
    readonly: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["update:modelValue"],
  computed: {
    
    isTextarea() {
      return this.type === "textarea";
    },
  },
  methods: {
    
    onInput(event) {
      this.$emit("update:modelValue", event.target.value);
    },
  },
};
</script>
