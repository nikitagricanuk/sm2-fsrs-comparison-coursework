<script setup lang="ts">
// Expects in scope:
//   user: { firstName: string, groupName: string }
//   today: string                         e.g. "Wednesday, 21 October"
//   due: { total: number, decks: number, new: number, learning: number, review: number, minutes: number }
//   summary: { streak: number, recall30d: string, reviewsWeek: number }
//   forecast: { day: string, n: number, x: number, y: number, h: number, isToday: boolean }[]   (7 bars, SVG 300×96)
//   decks: { id, title, discipline, teacher, cards, cover?: string, mature: string, learning: string, due: number, started: boolean }[]
//   heatmap: { date: string, level: 0 | 1 | 2 | 3 }[]   (84 days, column = week)
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <h1 class="page-title">Hello, {{ user.firstName }}</h1>
      <span class="muted">{{ today }}</span>
    </div>
  </header>

  <div class="two-col">
    <section class="due-hero">
      <div style="display: flex; flex-direction: column; gap: 6px">
        <span class="due-hero__label">Due today</span>
        <span style="display: flex; align-items: baseline; gap: 10px">
          <span class="due-hero__count">{{ due.total }}</span>
          <span class="due-hero__label" style="font-size: 16px">cards in {{ due.decks }} decks</span>
        </span>
        <span class="due-hero__label">
          {{ due.new }} new · {{ due.learning }} learning · {{ due.review }} review · about {{ due.minutes }} min
        </span>
      </div>
      <RouterLink v-if="due.total > 0" to="/study" class="due-hero__cta">
        Start studying
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M3 8h10M9 4l4 4-4 4" />
        </svg>
      </RouterLink>
      <p v-else class="due-hero__label" style="font-size: 15px">All caught up. Come back tomorrow.</p>
    </section>

    <section class="card summary">
      <div class="summary__item">
        <span class="stat__label">Streak</span>
        <span class="stat__value">{{ summary.streak }} d</span>
      </div>
      <div class="summary__item">
        <span class="stat__label">Recall, 30 d</span>
        <span class="stat__value">{{ summary.recall30d }}</span>
      </div>
      <div class="summary__item">
        <span class="stat__label">This week</span>
        <span class="stat__value">{{ summary.reviewsWeek }}</span>
      </div>

      <div class="summary__forecast">
        <span style="font-size: 13px; font-weight: 600">Coming up</span>
        <svg viewBox="0 0 300 96" class="chart" role="img" aria-label="Cards due over the next 7 days">
          <line x1="0" x2="300" y1="78" y2="78" stroke="#C5CAD3" />
          <g v-for="f in forecast" :key="f.day">
            <rect :x="f.x" :y="f.y" width="28" :height="f.h" rx="3" :fill="f.isToday ? '#14161B' : '#A7B0BE'" />
            <text class="ax" :x="f.x + 14" :y="f.y - 4" text-anchor="middle" style="fill: #14161B">{{ f.n }}</text>
            <text class="ax" :x="f.x + 14" y="93" text-anchor="middle">{{ f.day }}</text>
          </g>
        </svg>
      </div>
    </section>
  </div>

  <section class="card">
    <div class="card__head">
      <h2 class="section-title">My decks</h2>
      <span class="section-sub">Assigned to {{ user.groupName }}</span>
    </div>

    <div>
      <div v-for="d in decks" :key="d.id" class="deck-row">
        <div class="thumb" style="cursor: default">
          <img v-if="d.cover" :src="d.cover" alt="">
        </div>
        <div class="deck-row__info">
          <span style="font-weight: 600; font-size: 15px">{{ d.title }}</span>
          <span class="section-sub">{{ d.discipline }} · {{ d.teacher }} · {{ d.cards }} cards</span>
        </div>
        <div class="deck-row__progress">
          <div class="progress">
            <div class="progress__mature" :style="{ width: d.mature }" />
            <div class="progress__learning" :style="{ width: d.learning }" />
          </div>
          <span class="hint">{{ d.mature }} learned · {{ d.learning }} in progress</span>
        </div>
        <span v-if="d.due > 0" class="num deck-row__due">{{ d.due }} due</span>
        <span v-else-if="d.started" class="num deck-row__due" style="color: var(--ok)">up to date</span>
        <span v-else class="num deck-row__due muted">not started</span>
        <RouterLink :to="`/study/${d.id}`" class="btn btn--sm">Study</RouterLink>
      </div>
      <p v-if="!decks.length" class="table__empty">No decks assigned to your group yet.</p>
    </div>
  </section>

  <section class="card">
    <div class="card__head">
      <h2 class="section-title">Activity</h2>
      <span class="section-sub">Reviews per day, last 12 weeks</span>
    </div>
    <div style="overflow-x: auto">
      <div class="heatmap" role="img" aria-label="Daily review activity">
        <span v-for="h in heatmap" :key="h.date" :class="`heatmap__cell heatmap__cell--${h.level}`" :title="h.date" />
      </div>
    </div>
    <div class="heatmap-legend">
      Less
      <span class="heatmap__cell heatmap__cell--0" />
      <span class="heatmap__cell heatmap__cell--1" />
      <span class="heatmap__cell heatmap__cell--2" />
      <span class="heatmap__cell heatmap__cell--3" />
      More
    </div>
  </section>
</template>

<style scoped>
.due-hero {
  background: var(--ink);
  color: #FFFFFF;
  border-radius: 14px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 18px;
}
.due-hero__label { font-size: 13px; color: #C5CAD3; }
.due-hero__count { font-family: var(--mono); font-size: 56px; font-weight: 500; line-height: 1; }
.due-hero__cta {
  height: 48px;
  border-radius: 10px;
  background: #FFFFFF;
  color: var(--ink);
  font: 600 15px var(--font);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  text-decoration: none;
}
.due-hero__cta:hover { color: var(--ink); background: #ECEEF2; }

.summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  align-content: start;
}
.summary__item { display: flex; flex-direction: column; gap: 4px; }
.summary__forecast {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-top: 1px solid var(--line-soft);
  padding-top: 14px;
}

.deck-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  padding: 14px 0;
  border-top: 1px solid var(--line-soft);
}
.deck-row__info { flex: 1 1 200px; display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.deck-row__progress { flex: 1 1 180px; display: flex; flex-direction: column; gap: 6px; }
.deck-row__due { min-width: 80px; text-align: right; }

.progress { display: flex; height: 8px; border-radius: 4px; overflow: hidden; background: var(--line-soft); }
.progress__mature { background: var(--ink); }
.progress__learning { background: var(--faint); }

.heatmap {
  display: grid;
  grid-auto-flow: column;
  grid-template-rows: repeat(7, 14px);
  grid-auto-columns: 14px;
  gap: 4px;
  width: max-content;
}
.heatmap__cell { display: inline-block; width: 14px; height: 14px; border-radius: 3px; }
.heatmap__cell--0 { background: #ECEEF2; }
.heatmap__cell--1 { background: #C5CAD3; }
.heatmap__cell--2 { background: #7C8494; }
.heatmap__cell--3 { background: #14161B; }
.heatmap-legend { display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--muted); }
.heatmap-legend .heatmap__cell { width: 12px; height: 12px; }
</style>
