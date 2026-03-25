<template>
  
  <article class="message-row" :data-role="message.role" :data-status="message.status">
    <div class="message-bubble">
      <div class="message-head">
        <span class="message-role">{{ roleLabel }}</span>
        <span class="message-status">{{ message.status }}</span>
      </div>
      <pre class="message-text">{{ message.text }}</pre>
      <div class="message-time">{{ formattedCreatedAt }}</div>
    </div>
  </article>
</template>

<script>

module.exports = {
  props: {
    message: {
      type: Object,
      required: true,
    },
  },
  computed: {
    
    roleLabel() {
      return this.message.role === "user" ? "User" : "Assistant";
    },
    
    formattedCreatedAt() {
      return new Date(this.message.created_at).toLocaleTimeString("ja-JP", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
    },
  },
};
</script>
