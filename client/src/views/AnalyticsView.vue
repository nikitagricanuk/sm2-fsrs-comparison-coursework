<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope: nothing at this stage; research analytics are deferred.
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/decks">Decks</RouterLink></span>
      <h1 class="page-title">SM-2 vs FSRS</h1>
    </div>
  </header>
  <section class="card">
    <p class="muted">Algorithm comparisons will be added in a later stage.</p>
    <div><RouterLink to="/decks" class="btn">Browse decks</RouterLink></div>
  </section>

</template>

<style scoped>
.kpi-pair { display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; }
.kpi-pair__item { display: flex; flex-direction: column; }
.kpi-pair__tag { font-size: 11px; font-weight: 600; }
.kpi-pair__value { font-size: 22px; }

.stack {
  display: flex;
  height: 28px;
  border-radius: 6px;
  overflow: hidden;
  font: 500 11px var(--mono);
}
.stack__seg {
  display: flex;
  align-items: center;
  padding-left: 6px;
  white-space: nowrap;
  overflow: hidden;
}
.stack__seg--again { background: #991B1B; color: #FFFFFF; }
.stack__seg--hard { background: #D97706; color: #14161B; }
.stack__seg--good { background: #3A404C; color: #FFFFFF; }
.stack__seg--easy { background: #A7B0BE; color: #14161B; }
</style>
