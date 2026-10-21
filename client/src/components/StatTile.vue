<script setup lang="ts">
// Aggregate number tile. Slots: label, default (the value), sub.
</script>

<template>
  <div class="stat">
    <span class="stat__label"><slot name="label" /></span>
    <span class="stat__value"><slot /></span>
    <span v-if="$slots.sub" class="stat__sub"><slot name="sub" /></span>
  </div>
</template>
