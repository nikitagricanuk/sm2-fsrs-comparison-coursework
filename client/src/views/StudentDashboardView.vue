<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.

import { ref } from 'vue'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()
const { isAuthenticated, isTeacher, isSuperuser } = storeToRefs(profileStore)

interface Deck {
  id: number
  title: string
  description: string
  discipline_name: string
  teacher_name: string
  cards_count: number
  due_count: number
}

interface Stats {
  decks: number | '—'
  cards: number | '—'
  dueToday: number | '—'
  reviewsWeek: number | '—'
}

const myDecks = ref<Deck[]>([])
const studentStats = ref<Stats>({
  decks: '—',
  cards: '—',
  dueToday: '—',
  reviewsWeek: '—',
})
const loading = ref(false)
const error = ref<string | null>(null)
</script>

<template>
  <!-- Student UI scope: isAuthenticated, isTeacher, isSuperuser: boolean; loading: boolean; error: string | null.
    myDecks: { id, title, description, discipline_name, teacher_name, cards_count, due_count }[].
    studentStats: { decks, cards, dueToday, reviewsWeek }; fetch assigned decks and own aggregates on mount.
    Assignment/group membership and user isolation must come from the backend, not frontend filtering.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Recall Lab</span>
      <h1 class="page-title">Welcome</h1>
    </div>
  </header>
  <section v-if="isTeacher || isSuperuser" class="card">
    <div class="card__head"><h2 class="section-title">Coursework</h2></div>
    <p class="muted">Browse the current disciplines, student groups, and decks.</p>
    <div class="page-header__actions">
      <RouterLink to="/disciplines" class="btn">Disciplines</RouterLink>
      <RouterLink to="/groups" class="btn">Student groups</RouterLink>
      <RouterLink to="/decks" class="btn btn--primary">Decks</RouterLink>
    </div>
  </section>


  <section v-if="!isAuthenticated" class="card">
    <h2 class="section-title">Start learning</h2>
    <p class="muted">Sign in with your student account to open your assigned decks.</p>
    <div><RouterLink to="/login" class="btn btn--primary">Sign in</RouterLink></div>
  </section>
  <template v-if="isAuthenticated && !isTeacher && !isSuperuser">
    <section class="stats-grid" aria-label="Your study statistics">
      <div class="stat"><span class="stat__label">Assigned decks</span><span class="stat__value">{{ studentStats.decks }}</span></div>
      <div class="stat"><span class="stat__label">Flashcards</span><span class="stat__value">{{ studentStats.cards }}</span></div>
      <div class="stat"><span class="stat__label">Due today</span><span class="stat__value">{{ studentStats.dueToday }}</span></div>
      <div class="stat"><span class="stat__label">Reviews this week</span><span class="stat__value">{{ studentStats.reviewsWeek }}</span></div>
    </section>
    <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
    <section class="card" aria-label="Assigned decks" :aria-busy="loading">
      <div class="card__head"><h2 class="section-title">My decks</h2><span class="section-sub">Assigned by your teacher</span></div>
      <p v-if="loading" class="muted" role="status">Loading your decks…</p>
      <p v-else-if="!myDecks.length" class="muted">No decks have been assigned yet.</p>
      <div v-for="d in myDecks" :key="d.id" class="deck-row">
        <div class="deck-row__info">
          <span class="table__title">{{ d.title }}</span>
          <span class="section-sub">{{ d.discipline_name }} · {{ d.teacher_name }}</span>
          <p class="table__desc">{{ d.description }}</p>
          <span class="hint">{{ d.cards_count }} cards · {{ d.due_count }} due</span>
        </div>
        <RouterLink :to="`/study/${d.id}`" class="btn btn--primary">Study deck</RouterLink>
      </div>
    </section>
  </template>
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
