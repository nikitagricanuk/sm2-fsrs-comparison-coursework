<script setup lang="ts">
// Delete confirmation. Show it with v-if from the parent.
// Slots: title, default (explanation), confirm-label.  Emits: cancel, confirm.
</script>

<template>
  <div class="overlay" @click.self="$emit('cancel')">
    <div class="dialog confirm" role="alertdialog" aria-modal="true" style="max-width: 420px">
      <div class="confirm__icon">
        <svg width="22" height="22" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
          <path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" />
        </svg>
      </div>
      <div style="display: flex; flex-direction: column; gap: 6px">
        <h2 class="dialog__title"><slot name="title">Delete this item?</slot></h2>
        <p class="confirm__text"><slot>This can’t be undone.</slot></p>
      </div>
      <div class="confirm__actions">
        <button class="btn" type="button" @click="$emit('cancel')">Cancel</button>
        <button class="btn btn--danger" type="button" @click="$emit('confirm')">
          <slot name="confirm-label">Delete</slot>
        </button>
      </div>
    </div>
  </div>
</template>
