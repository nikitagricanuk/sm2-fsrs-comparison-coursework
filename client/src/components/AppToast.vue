<script setup lang="ts">
// Bottom-right status message. Show with v-if. Slot: default (message).
// Add class "toast--error" from the parent for failures.
</script>

<template>
  <div class="toast" role="status">
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="#86EFAC" stroke-width="1.8" aria-hidden="true">
      <path d="M3 8.5l3 3 7-7" />
    </svg>
    <span><slot /></span>
  </div>
</template>
