<script setup lang="ts">
// Generic create/edit dialog. Show it with v-if from the parent.
// Slots: title, default (form fields), footer.  Emits: close.
</script>

<template>
  <div class="overlay" @click.self="$emit('close')">
    <div class="dialog" role="dialog" aria-modal="true">
      <div class="dialog__head">
        <h2 class="dialog__title"><slot name="title" /></h2>
        <button class="icon-btn" type="button" aria-label="Close" @click="$emit('close')">
          <svg width="16" height="16" viewBox="0 0 16 16" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
            <path d="M4 4l8 8M12 4l-8 8" />
          </svg>
        </button>
      </div>
      <div class="dialog__body">
        <slot />
      </div>
      <div class="dialog__foot">
        <slot name="footer">
          <button class="btn" type="button" @click="$emit('close')">Cancel</button>
        </slot>
      </div>
    </div>
  </div>
</template>
