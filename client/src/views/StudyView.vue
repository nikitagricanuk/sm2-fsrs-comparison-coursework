<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.

import { ref } from 'vue'

interface Deck {
  id: number
  title: string
  discipline_name: string
}

interface Flashcard {
  id: number
  front: string
  front_image_url: string
  back: string
  back_image_url: string
}

const deck = ref<Deck | null>(null)
const card = ref<Flashcard | null>(null)
const myDecks = ref<Deck[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const total = ref(0)
</script>

<template>
  <!-- Study UI scope (all script code remains for you):
    deck: { id, title, discipline_name } | null; loading: boolean; error: string | null.
    myDecks: { id, title }[]; selectedDeckId: number | ''; startSession(deckId) also handles the route's optional deckId.
    card: { id, front, back, front_image_url?, back_image_url? } | null; revealed: boolean; reveal(): void.
    queue: { new, learning, review }; position, total: number; progress: string (percentage).
    intervals: { again, hard, good, easy }; rate('again'|'hard'|'good'|'easy'): await review POST, then load next card.
    Map API image fields to these URLs; do not reveal the answer until requested; fetch only authorised assigned decks.
    Backend: fix ReviewViewSet queryset, implement assigned/due queues and per-user scheduling/review permissions.
    null card means completed only after loading finishes. Keyboard shortcuts are optional; implement separately if desired.
  -->
  <div class="study">
    <header class="study__bar">
      <RouterLink to="/" class="btn">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
          <path d="M10 3L5 8l5 5" />
        </svg>
        End session
      </RouterLink>
      <div class="study__deck">
        <span class="hint">{{ deck?.discipline_name }}</span>
        <span style="font-size: 16px; font-weight: 600">{{ deck?.title ?? 'Study session' }}</span>
      </div>
      <div v-if="deck" class="study__queue" aria-label="Queue">
        <span><i class="dot" style="background: var(--muted)" />New <strong class="num">{{ queue.new }}</strong></span>
        <span><i class="dot" style="background: var(--sm2)" />Learning <strong class="num">{{ queue.learning }}</strong></span>
        <span><i class="dot" style="background: var(--ok)" />Review <strong class="num">{{ queue.review }}</strong></span>
      </div>
    </header>

    <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
    <div v-if="deck && !loading" class="study__progress" role="progressbar" aria-label="Session progress" :aria-valuenow="position" aria-valuemin="0" :aria-valuemax="total">
      <div :style="{ width: progress }" />
    </div>

    <main v-if="loading" class="study__main"><p class="muted" role="status">Loading study session…</p></main>
    <main v-else-if="!deck" class="study__main">
      <section class="card study-picker">
        <h1 class="section-title">Choose a deck</h1>
        <label class="label">Assigned deck
          <select v-model="selectedDeckId" class="input">
            <option disabled value="">Select a deck</option>
            <option v-for="d in myDecks" :key="d.id" :value="d.id">{{ d.title }}</option>
          </select>
        </label>
        <button class="btn btn--primary" type="button" :disabled="selectedDeckId === ''" @click="startSession(selectedDeckId)">Start studying</button>
      </section>
    </main>
    <main v-else-if="card" class="study__main">
      <span class="num muted">Card {{ position }} of {{ total }}</span>

      <article class="flashcard">
        <span class="flashcard__cap">QUESTION</span>
        <h1 class="flashcard__front">{{ card.front }}</h1>
        <img v-if="card.front_image_url" :src="card.front_image_url" alt="" class="flashcard__img">
        <div v-if="revealed" class="flashcard__answer">
          <span class="flashcard__cap">ANSWER</span>
          <p class="flashcard__back">{{ card.back }}</p>
          <img v-if="card.back_image_url" :src="card.back_image_url" alt="Answer image" class="flashcard__img">
        </div>
      </article>

      <button v-if="!revealed" class="btn btn--primary reveal-btn" type="button" @click="reveal">
        Show answer
        <kbd>Space</kbd>
      </button>

      <div v-else class="ratings">
        <span class="muted" style="text-align: center; font-size: 13px">How well did you recall it?</span>
        <div class="ratings__row">
          <button class="rate rate--again" type="button" @click="rate('again')">Again<small>{{ intervals.again }} · 1</small></button>
          <button class="rate" type="button" @click="rate('hard')">Hard<small>{{ intervals.hard }} · 2</small></button>
          <button class="rate rate--good" type="button" @click="rate('good')">Good<small>{{ intervals.good }} · 3</small></button>
          <button class="rate" type="button" @click="rate('easy')">Easy<small>{{ intervals.easy }} · 4</small></button>
        </div>
      </div>
    </main>

    <main v-else class="study__main">
      <article class="flashcard">
        <span class="flashcard__cap">SESSION COMPLETE</span>
        <h1 class="flashcard__front">Nothing left for today</h1>
        <p class="muted">You reviewed {{ total }} cards.</p>
      </article>
      <RouterLink to="/" class="btn btn--primary btn--lg">Back to dashboard</RouterLink>
    </main>

    <footer class="study__foot">
      Intervals are computed by the scheduler assigned to your account. Ratings are logged for research.
    </footer>
  </div>
</template>

<style scoped>
.study {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.study__bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  padding: 14px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
}
.study__deck { display: flex; flex-direction: column; flex: 1; min-width: 200px; }
.study__queue { display: flex; gap: 16px; font-size: 13px; }
.study__queue span { display: flex; align-items: center; gap: 6px; }
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }

.study__progress { height: 4px; background: var(--line); }
.study__progress div { height: 4px; background: var(--ink); transition: width .2s; }

.study__main {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  gap: 28px;
}

.flashcard {
  width: 100%;
  max-width: 720px;
  min-height: 280px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-xl);
  box-shadow: 0 1px 2px rgba(20, 22, 27, .04), 0 8px 24px rgba(20, 22, 27, .06);
  padding: 48px 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24px;
  text-align: center;
}
.flashcard__cap { font-size: 12px; font-weight: 600; letter-spacing: .06em; color: var(--muted); }
.flashcard__front { font-size: 36px; font-weight: 600; letter-spacing: -0.01em; }
.flashcard__img { max-width: 100%; max-height: 240px; border-radius: var(--radius); object-fit: contain; }
.flashcard__answer {
  width: 100%;
  border-top: 1px dashed var(--line-strong);
  padding-top: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}
.flashcard__back { font-size: 22px; line-height: 1.4; }

.reveal-btn { height: 56px; padding: 0 40px; border-radius: var(--radius-lg); font-size: 16px; font-weight: 600; gap: 12px; }
kbd {
  font: 400 12px var(--mono);
  color: #C5CAD3;
  border: 1px solid #3A404C;
  padding: 2px 6px;
  border-radius: 4px;
}

.ratings { width: 100%; max-width: 720px; display: flex; flex-direction: column; gap: 10px; }
.ratings__row { display: flex; flex-wrap: wrap; gap: 10px; }
.rate {
  flex: 1 1 140px;
  min-height: 72px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--line-strong);
  background: var(--surface);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font: 600 15px var(--font);
  color: var(--ink);
}
.rate:hover { border-color: var(--ink); }
.rate small { font: 400 12px var(--mono); color: var(--muted); }
.rate--again { border-color: #F5B4B4; color: var(--danger); }
.rate--good { border-color: var(--ink); }

.study__foot { padding: 16px 24px; text-align: center; font-size: 12px; color: var(--muted); }

@media (max-width: 640px) {
  .flashcard { padding: 32px 20px; }
  .flashcard__front { font-size: 28px; }
}
</style>
