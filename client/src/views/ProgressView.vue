<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope: nothing at this stage; progress tracking is deferred.
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/decks">Decks</RouterLink></span>
      <h1 class="page-title">My progress</h1>
    </div>
  </header>
  <section class="card">
    <p class="muted">Progress tracking will be added in a later stage.</p>
    <div><RouterLink to="/decks" class="btn">Browse decks</RouterLink></div>
  </section>

</template>

<style scoped>
.hard-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 10px;
  border-top: 1px solid var(--line-soft);
}
</style>
