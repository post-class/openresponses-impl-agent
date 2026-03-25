<template>
  <article class="thread-card" :data-selected="selected ? 'true' : 'false'">
    <label class="thread-select" @click.stop>
      <input
        class="thread-checkbox"
        type="checkbox"
        :checked="checked"
        aria-label=""Select thread" @change="onToggle"
      />
    </label>
    <button class="thread-main" type="button" @click="$emit('select', thread.id)">
      <span class="thread-title">{{ displayTitle }}</span>
      <span class="thread-meta">
        {{ messageCount }} messages ・ {{ agentCount }} agents ・ {{ formattedUpdatedAt }}
      </span>
    </button>
    <button class="thread-delete" type="button" @click.stop="$emit('delete', thread.id)">
      del
    </button>
  </article>
</template>

<script>
module.exports = {
  props: {
    thread: {
      type: Object,
      required: true,
    },
    selected: {
      type: Boolean,
      default: false,
    },
    checked: {
      type: Boolean,
      default: false,
    },
    messageCount: {
      type: Number,
      default: 0,
    },
  },
  emits: ["select", "delete", "toggle"],
  computed: {
    displayTitle() {
      const title = this.thread && typeof this.thread.title === "string" ? this.thread.title : "";
      if (!title) {
        return "";
      }
      return title.length > 10 ? title.slice(0, 10) : title;
    },
    agentCount() {
      return this.thread && Array.isArray(this.thread.agents) ? this.thread.agents.length : 0;
    },
    formattedUpdatedAt() {
      const raw = this.thread && this.thread.updated_at ? this.thread.updated_at : null;
      if (!raw) {
        return "-";
      }
      return new Date(raw).toLocaleString("ja-JP", {
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
      });
    },
  },
  methods: {
    onToggle(event) {
      const isChecked = Boolean(event.target && event.target.checked);
      this.$emit("toggle", this.thread.id, isChecked);
    },
  },
};
</script>
