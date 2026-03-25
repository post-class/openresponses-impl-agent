<template>
  <article
    class="agent-card"
    :data-selected="selected ? 'true' : 'false'"
    @click="$emit('open', agent.id)"
  >
    <label class="agent-check" @click.stop>
      <input
        type="checkbox"
        class="agent-checkbox"
        :checked="agent.checked"
        aria-label=""Select agent" @change="onToggle"
      />
    </label>
    <button class="agent-main" type="button" @click.stop="$emit('open', agent.id)">
      <strong class="agent-name">{{ agent.name }}</strong>
      <span class="agent-meta">
        {{ logCount }} logs ・ {{ formattedUpdatedAt }}
      </span>
    </button>
    <button class="agent-action agent-action-danger" type="button" @click.stop="$emit('delete', agent.id)">
      del
    </button>
  </article>
</template>

<script>
module.exports = {
  props: {
    agent: {
      type: Object,
      required: true,
    },
    selected: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["toggle", "open", "delete"],
  computed: {
    logCount() {
      return this.agent && Array.isArray(this.agent.event_logs) ? this.agent.event_logs.length : 0;
    },
    formattedUpdatedAt() {
      const raw = this.agent && this.agent.updated_at ? this.agent.updated_at : "";
      return raw
        ? new Date(raw).toLocaleString("ja-JP", {
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
          })
        : "-";
    },
  },
  methods: {
    onToggle(event) {
      this.$emit("toggle", this.agent.id, Boolean(event.target && event.target.checked));
    },
  },
};
</script>

<style scoped>
.agent-card {
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 0.75rem;
  align-items: center;
  cursor: pointer;
}

.agent-check {
  display: flex;
  align-items: flex-start;
  padding-top: 4px;
}

.agent-checkbox {
  width: 16px;
  height: 16px;
}

.agent-main {
  appearance: none;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.2rem;
  background: transparent;
  border: 0;
  padding: 0;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.agent-name {
  font-size: 0.95rem;
}

.agent-meta {
  font-size: 0.78rem;
  opacity: 0.7;
}

.agent-action {
  border: 1px solid var(--color-border-subtle, rgba(255, 255, 255, 0.12));
  border-radius: 999px;
  padding: 0.4rem 0.75rem;
  background: transparent;
  color: inherit;
  font-weight: 600;
}

.agent-action-danger {
  border-color: transparent;
  background: var(--danger-soft);
  color: var(--danger);
  box-shadow: 0 2px 4px rgba(198, 40, 40, 0.2);
}
</style>
