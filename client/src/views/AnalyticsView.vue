<script setup lang="ts">
// Expects in scope:
//   disciplines: { id, name }[] ; groups: { id, name }[]
//   filters: { discipline, group, period }   (v-model)
//   cohorts: { sm2: number, fsrs: number }   (students per algorithm)
//   kpis: { label, sm2, fsrs, note }[]       e.g. { label: 'True retention', sm2: '81.2%', fsrs: '89.6%', note: '…' }
//
//   Decay chart (SVG 760×320, plot area x 48→744, y 16→280):
//     yTicks: { y, label }[] ; xTicks: { x, label }[]
//     targetY: number                         (y of the 90% target line)
//     sm2Path: string ; fsrsPath: string      (SVG path "M x y L x y …" for the fitted curves)
//     sm2Points: { x, y }[] ; fsrsPoints: { x, y }[]   (observed recall per day bucket)
//
//   ratings: { name: 'SM-2' | 'FSRS', again, hard, good, easy }[]   (percent strings like "18%")
//   Workload chart (SVG 360×170, baseline y = 150):
//     workload: { day, x, sm2Y, sm2H, fsrsY, fsrsH }[]
//   byGroup: { key, group, algorithm: 'SM-2' | 'FSRS', students, reviews, retention, interval, lapses }[]
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Research / Scheduler comparison</span>
      <h1 class="page-title">SM-2 vs FSRS</h1>
    </div>
    <div class="page-header__actions">
      <select v-model="filters.discipline" class="input" style="width: auto" aria-label="Discipline">
        <option value="">All disciplines</option>
        <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
      </select>
      <select v-model="filters.group" class="input" style="width: auto" aria-label="Group">
        <option value="">All groups</option>
        <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
      </select>
      <select v-model="filters.period" class="input" style="width: auto" aria-label="Period">
        <option value="30">Last 30 days</option>
        <option value="60">Last 60 days</option>
        <option value="semester">Semester</option>
      </select>
    </div>
  </header>

  <section class="stats-grid" style="grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))" aria-label="Key metrics">
    <div v-for="k in kpis" :key="k.label" class="stat" style="gap: 10px">
      <span class="stat__label" style="font-size: 13px">{{ k.label }}</span>
      <div class="kpi-pair">
        <span class="kpi-pair__item">
          <span class="kpi-pair__tag text-sm2">SM-2</span>
          <span class="num kpi-pair__value">{{ k.sm2 }}</span>
        </span>
        <span class="kpi-pair__item">
          <span class="kpi-pair__tag text-fsrs">FSRS</span>
          <span class="num kpi-pair__value">{{ k.fsrs }}</span>
        </span>
      </div>
      <span class="stat__sub">{{ k.note }}</span>
    </div>
  </section>

  <section class="card">
    <div class="card__head" style="align-items: flex-start">
      <div style="display: flex; flex-direction: column; gap: 4px">
        <h2 class="section-title">Memory decay curve</h2>
        <span class="section-sub">
          Probability of recall vs. days since last review. Points = observed share of passing ratings, lines = fitted curve.
        </span>
      </div>
      <div class="legend">
        <span class="legend__item">
          <svg width="24" height="10" aria-hidden="true"><line x1="0" y1="5" x2="24" y2="5" stroke="#B45309" stroke-width="2.5" stroke-dasharray="5 3" /></svg>
          SM-2 · n = {{ cohorts.sm2 }}
        </span>
        <span class="legend__item">
          <svg width="24" height="10" aria-hidden="true"><line x1="0" y1="5" x2="24" y2="5" stroke="#1D4ED8" stroke-width="2.5" /></svg>
          FSRS · n = {{ cohorts.fsrs }}
        </span>
      </div>
    </div>

    <svg viewBox="0 0 760 320" class="chart" role="img" aria-label="Recall probability over days since last review for both schedulers">
      <g v-for="t in yTicks" :key="`y${t.label}`">
        <line x1="48" x2="744" :y1="t.y" :y2="t.y" stroke="#ECEEF2" />
        <text class="ax" x="40" :y="t.y + 4" text-anchor="end">{{ t.label }}</text>
      </g>
      <text v-for="t in xTicks" :key="`x${t.label}`" class="ax" :x="t.x" y="300" text-anchor="middle">{{ t.label }}</text>
      <line x1="48" x2="744" y1="280" y2="280" stroke="#C5CAD3" />

      <line x1="48" x2="744" :y1="targetY" :y2="targetY" stroke="#14161B" stroke-dasharray="2 4" />
      <text class="ax" x="744" :y="targetY - 6" text-anchor="end" style="fill: #14161B">target retention 90%</text>

      <path :d="sm2Path" fill="none" stroke="#B45309" stroke-width="2.5" stroke-dasharray="7 4" />
      <path :d="fsrsPath" fill="none" stroke="#1D4ED8" stroke-width="2.5" />

      <rect v-for="(p, i) in sm2Points" :key="`s${i}`" :x="p.x - 4" :y="p.y - 4" width="8" height="8" fill="#FFFFFF" stroke="#B45309" stroke-width="2" />
      <circle v-for="(p, i) in fsrsPoints" :key="`f${i}`" :cx="p.x" :cy="p.y" r="4.5" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2" />

      <text class="ax" x="396" y="318" text-anchor="middle">days since last review</text>
    </svg>
  </section>

  <div class="two-col">
    <section class="card">
      <div style="display: flex; flex-direction: column; gap: 4px">
        <h2 class="section-title">Rating distribution</h2>
        <span class="section-sub">Share of all reviews by button pressed</span>
      </div>

      <div v-for="r in ratings" :key="r.name" style="display: flex; flex-direction: column; gap: 6px">
        <span style="font-size: 13px; font-weight: 600" :class="r.name === 'SM-2' ? 'text-sm2' : 'text-fsrs'">{{ r.name }}</span>
        <div class="stack">
          <div class="stack__seg stack__seg--again" :style="{ width: r.again }">{{ r.again }}</div>
          <div class="stack__seg stack__seg--hard" :style="{ width: r.hard }">{{ r.hard }}</div>
          <div class="stack__seg stack__seg--good" :style="{ width: r.good }">{{ r.good }}</div>
          <div class="stack__seg stack__seg--easy" :style="{ width: r.easy }">{{ r.easy }}</div>
        </div>
      </div>

      <div class="legend" style="font-size: 12px; gap: 14px">
        <span class="legend__item"><span class="legend__swatch stack__seg--again" />Again</span>
        <span class="legend__item"><span class="legend__swatch stack__seg--hard" />Hard</span>
        <span class="legend__item"><span class="legend__swatch stack__seg--good" />Good</span>
        <span class="legend__item"><span class="legend__swatch stack__seg--easy" />Easy</span>
      </div>
    </section>

    <section class="card">
      <div style="display: flex; flex-direction: column; gap: 4px">
        <h2 class="section-title">Daily workload</h2>
        <span class="section-sub">Average reviews per student per day, last 14 days</span>
      </div>
      <svg viewBox="0 0 360 170" class="chart" role="img" aria-label="Daily reviews per student for both schedulers">
        <line x1="28" x2="356" y1="150" y2="150" stroke="#C5CAD3" />
        <line x1="28" x2="356" y1="90" y2="90" stroke="#ECEEF2" />
        <line x1="28" x2="356" y1="30" y2="30" stroke="#ECEEF2" />
        <text class="ax" x="22" y="153" text-anchor="end">0</text>
        <text class="ax" x="22" y="93" text-anchor="end">20</text>
        <text class="ax" x="22" y="33" text-anchor="end">40</text>
        <g v-for="w in workload" :key="w.day">
          <rect :x="w.x" :y="w.sm2Y" width="9" :height="w.sm2H" fill="#B45309"><title>{{ w.day }} · SM-2</title></rect>
          <rect :x="w.x + 10" :y="w.fsrsY" width="9" :height="w.fsrsH" fill="#1D4ED8"><title>{{ w.day }} · FSRS</title></rect>
        </g>
        <text class="ax" x="34" y="166">−14 d</text>
        <text class="ax" x="356" y="166" text-anchor="end">today</text>
      </svg>
      <div class="legend" style="font-size: 12px">
        <span class="legend__item"><span class="legend__swatch" style="background: #B45309" />SM-2</span>
        <span class="legend__item"><span class="legend__swatch" style="background: #1D4ED8" />FSRS</span>
      </div>
    </section>
  </div>

  <section class="card card--flush">
    <div class="card__head" style="border-bottom: 0; padding-bottom: 4px">
      <div style="display: flex; flex-direction: column; gap: 4px">
        <h2 class="section-title">By group</h2>
        <span class="section-sub">Each student is assigned one scheduler at sign-up</span>
      </div>
    </div>
    <div class="table-wrap">
      <table class="table" style="min-width: 680px">
        <thead>
          <tr>
            <th>Group</th>
            <th>Scheduler</th>
            <th class="right">Students</th>
            <th class="right">Reviews</th>
            <th class="right">Retention</th>
            <th class="right">Avg interval</th>
            <th class="right">Lapses / card</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in byGroup" :key="g.key">
            <td style="font-weight: 500">{{ g.group }}</td>
            <td><span class="pill" :class="g.algorithm === 'SM-2' ? 'pill--sm2' : 'pill--fsrs'">{{ g.algorithm }}</span></td>
            <td class="num right">{{ g.students }}</td>
            <td class="num right">{{ g.reviews }}</td>
            <td class="num right">{{ g.retention }}</td>
            <td class="num right">{{ g.interval }}</td>
            <td class="num right">{{ g.lapses }}</td>
          </tr>
          <tr v-if="!byGroup.length">
            <td colspan="7" class="table__empty">Not enough reviews yet for this selection.</td>
          </tr>
        </tbody>
      </table>
    </div>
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
