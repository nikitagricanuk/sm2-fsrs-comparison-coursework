<script setup lang="ts">
import AppSidebar from './components/AppSidebar.vue'
</script>

<template>
  <!-- Routes with meta.bare (login) render full screen, without the sidebar -->
  <RouterView v-if="$route.meta.bare" />
  <div v-else class="app-shell">
    <AppSidebar />
    <main class="app-main">
      <RouterView />
    </main>
  </div>
</template>
