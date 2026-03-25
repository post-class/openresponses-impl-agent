<template>
  
  <div class="error-toast">{{ message }}</div>
</template>

<script>
const Vue = window.Vue || {};
const watch = Vue.watch;
const onBeforeUnmount = Vue.onBeforeUnmount;


module.exports = {
  props: {
    message: {
      type: String,
      required: true,
    },
  },
  emits: ["dismiss"],
  
  setup(props, { emit }) {
    let timerId = null;

    
    const clearTimer = () => {
      if (timerId) {
        clearTimeout(timerId);
        timerId = null;
      }
    };

    if (watch) {
      watch(
        () => props.message,
        () => {
          clearTimer();
          timerId = setTimeout(() => emit("dismiss"), 4000);
        },
        { immediate: true }
      );
    }

    if (onBeforeUnmount) {
      onBeforeUnmount(() => {
        clearTimer();
      });
    }
  },
};
</script>
