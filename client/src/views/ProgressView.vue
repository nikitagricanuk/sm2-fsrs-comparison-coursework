<script setup lang="ts">
import StatTile from '../components/StatTile.vue'

// Expects in scope:
//   stats: { reviews, recall, learned, avgInterval }
//   Recall chart (SVG 760×240, plot area x 48→744, y 16→200):
//     yTicks: { y, label }[] ; xTicks: { x, label }[]
//     recallPath: string                         (weekly recall line)
//     recallPoints: { x, y, label }[]
//   cardStates: { name: 'New'|'Learning'|'Review'|'Relearning', n, pct }[]
//   decks: { id, title, discipline, recall, learned, cards, lastStudied }[]
//   hardest: { id, front, deck, lapses }[]       (cards with most "Again")
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Study / My progress</span>
      <h1 class="page-title">My progress</h1>
    </div>
  </header>

  <section class="stats-grid">
    <StatTile><template #label>Reviews done</template>{{ stats.reviews }}</StatTile>
    <StatTile><template #label>Recall rate</template>{{ stats.recall }}<template #sub>passing ratings, all time</template></StatTile>
    <StatTile><template #label>Cards learned</template>{{ stats.learned }}<template #sub>interval ≥ 21 days</template></StatTile>
    <StatTile><template #label>Avg interval</template>{{ stats.avgInterval }}</StatTile>
  </section>

  <section class="card">
    <div style="display: flex; flex-direction: column; gap: 4px">
      <h2 class="section-title">Recall by week</h2>
      <span class="section-sub">Share of reviews you passed each week</span>
    </div>
    <svg viewBox="0 0 760 240" class="chart" role="img" aria-label="Weekly recall rate">
      <g v-for="t in yTicks" :key="`y${t.label}`">
        <line x1="48" x2="744" :y1="t.y" :y2="t.y" stroke="#ECEEF2" />
        <text class="ax" x="40" :y="t.y + 4" text-anchor="end">{{ t.label }}</text>
      </g>
      <text v-for="t in xTicks" :key="`x${t.label}`" class="ax" :x="t.x" y="222" text-anchor="middle">{{ t.label }}</text>
      <line x1="48" x2="744" y1="200" y2="200" stroke="#C5CAD3" />
      <path :d="recallPath" fill="none" stroke="#14161B" stroke-width="2.5" />
      <circle v-for="(p, i) in recallPoints" :key="i" :cx="p.x" :cy="p.y" r="4" fill="#FFFFFF" stroke="#14161B" stroke-width="2">
        <title>{{ p.label }}</title>
      </circle>
    </svg>
  </section>

  <div class="two-col">
    <section class="card">
      <h2 class="section-title">Cards by state</h2>
      <div v-for="s in cardStates" :key="s.name" class="bar-row" style="font-size: 13px">
        <span class="pill" :class="`pill--${s.name.toLowerCase()}`" style="width: 96px; text-align: center">{{ s.name }}</span>
        <div class="bar-row__track" style="height: 8px"><div class="bar-row__fill" style="height: 8px" :style="{ width: s.pct }" /></div>
        <span class="bar-row__n">{{ s.n }}</span>
      </div>
    </section>

    <section class="card">
      <h2 class="section-title">Hardest cards</h2>
      <div v-for="c in hardest" :key="c.id" class="hard-row">
        <div style="display: flex; flex-direction: column; min-width: 0">
          <span style="font-weight: 500">{{ c.front }}</span>
          <span class="hint">{{ c.deck }}</span>
        </div>
        <span class="pill pill--again">{{ c.lapses }} × Again</span>
      </div>
      <p v-if="!hardest.length" class="muted">No lapses yet.</p>
    </section>
  </div>

  <section class="card card--flush">
    <div class="card__head">
      <h2 class="section-title">By deck</h2>
    </div>
    <div class="table-wrap">
      <table class="table" style="min-width: 620px">
        <thead>
          <tr>
            <th>Deck</th>
            <th>Discipline</th>
            <th class="right">Recall</th>
            <th class="right">Learned</th>
            <th>Last studied</th>
            <th class="table__actions"><span class="sr-only">Study</span></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in decks" :key="d.id">
            <td class="table__title">{{ d.title }}</td>
            <td class="muted">{{ d.discipline }}</td>
            <td class="num right">{{ d.recall }}</td>
            <td class="num right">{{ d.learned }} / {{ d.cards }}</td>
            <td class="num muted">{{ d.lastStudied }}</td>
            <td class="table__actions"><RouterLink :to="`/study/${d.id}`" class="btn btn--sm">Study</RouterLink></td>
          </tr>
          <tr v-if="!decks.length">
            <td colspan="6" class="table__empty">You haven’t studied any decks yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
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
