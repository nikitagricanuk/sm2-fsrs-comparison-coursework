<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.

import {onBeforeMount, ref, computed, watch} from 'vue'
import {useRoute} from 'vue-router'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

useProfileStore()

const route = useRoute()
const deckId = computed(() => Number(route.params.deckId))

interface Deck {
  id: number
  title: string
}

interface Flashcard {
  id: number
  front: string
  front_image: string | null
  back: string
  back_image: string | null
}

type Rating = 'again' | 'hard' | 'good' | 'easy'

const deck = ref<Deck | null>(null)
const decks = ref<Deck[]>([])
const card = ref<Flashcard | null>(null)
const selectedDeckId = ref<number | ''>('')
const revealed = ref(false)
const loading = ref(false)
const saving = ref(false)
const page = ref(1)
const total = ref(0)
const pageSize = 10

const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

async function fetchDecks() {
  loading.value = true
  const r = await axios.get('/api/decks/', {
    params: {page: page.value}
  })
  decks.value = r.data.results
  total.value = r.data.count
  loading.value = false
}

function goTo(requestedPage: number) {
  selectedDeckId.value = ''
  page.value = requestedPage
}

watch(page, () => {
  fetchDecks()
})

async function fetchCard(id: number) {
  loading.value = true
  const r = await axios.get(`/api/decks/${id}/flashcards/get-random/`)
  card.value = r.status === 204 ? null : r.data
  revealed.value = false
  loading.value = false
}

async function openDeck(id: number | '') {
  if (id === '') {
    return
  }

  loading.value = true
  const r = await axios.get(`/api/decks/${id}/`)
  deck.value = r.data
  await fetchCard(id)
}

function reveal() {
  revealed.value = true
}

async function rate(rating: Rating): Promise<void> {
  if (!card.value || !deck.value) {
    return
  }

  saving.value = true
  await axios.post(`/api/flashcards/${card.value.id}/review/`, {rating})
  saving.value = false
  await fetchCard(deck.value.id)
}

onBeforeMount(() => {
  if (deckId.value) {
    openDeck(deckId.value)
  } else {
    fetchDecks()
  }
})
</script>

<template>
  <div class="study">
    <header class="study__bar">
      <RouterLink to="/decks" class="btn">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"
             aria-hidden="true">
          <path d="M10 3L5 8l5 5"/>
        </svg>
        Back to decks
      </RouterLink>
      <div class="study__deck">
        <span style="font-size: 16px; font-weight: 600">{{ deck?.title ?? 'Study' }}</span>
      </div>
    </header>

    <main v-if="loading" class="study__main"><p class="muted" role="status">Loading…</p></main>
    <main v-else-if="!deck" class="study__main">
      <section class="card study-picker">
        <h1 class="section-title">Choose a deck</h1>
        <p v-if="!decks.length" class="muted">No decks available.</p>
        <template v-else>
          <label class="label">Deck
            <select v-model="selectedDeckId" class="input">
              <option disabled value="">Select a deck</option>
              <option v-for="d in decks" :key="d.id" :value="d.id">{{ d.title }}</option>
            </select>
          </label>
          <button class="btn btn--primary" type="button" :disabled="selectedDeckId === ''"
                  @click="openDeck(selectedDeckId)">Start studying
          </button>
          <nav v-if="pageCount > 1" class="pager" aria-label="Pagination">
            <button class="btn btn--sm" type="button" :disabled="page === 1" @click="goTo(page - 1)">Previous</button>
            <button class="btn btn--sm" type="button" :disabled="page >= pageCount" @click="goTo(page + 1)">Next
            </button>
          </nav>
        </template>
      </section>
    </main>
    <main v-else-if="card" class="study__main">
      <article class="flashcard">
        <span class="flashcard__cap">QUESTION</span>
        <h1 class="flashcard__front">{{ card.front }}</h1>
        <img v-if="card.front_image" :src="card.front_image" alt="" class="flashcard__img">
        <div v-if="revealed" class="flashcard__answer">
          <span class="flashcard__cap">ANSWER</span>
          <p class="flashcard__back">{{ card.back }}</p>
          <img v-if="card.back_image" :src="card.back_image" alt="Answer image" class="flashcard__img">
        </div>
      </article>

      <button v-if="!revealed" class="btn btn--primary reveal-btn" type="button" @click="reveal">Show answer</button>

      <div v-else class="ratings">
        <span class="muted" style="text-align: center; font-size: 13px">How well did you recall it?</span>
        <div class="ratings__row">
          <button class="rate rate--again" type="button" :disabled="saving" @click="rate('again')">Again</button>
          <button class="rate" type="button" :disabled="saving" @click="rate('hard')">Hard</button>
          <button class="rate rate--good" type="button" :disabled="saving" @click="rate('good')">Good</button>
          <button class="rate" type="button" :disabled="saving" @click="rate('easy')">Easy</button>
        </div>
      </div>
    </main>

    <main v-else class="study__main">
      <p class="muted" role="status">No cards due right now.</p>
    </main>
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

.study__deck {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 200px;
}

.study__queue {
  display: flex;
  gap: 16px;
  font-size: 13px;
}

.study__queue span {
  display: flex;
  align-items: center;
  gap: 6px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}

.study__progress {
  height: 4px;
  background: var(--line);
}

.study__progress div {
  height: 4px;
  background: var(--ink);
  transition: width .2s;
}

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

.flashcard__cap {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: .06em;
  color: var(--muted);
}

.flashcard__front {
  font-size: 36px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.flashcard__img {
  max-width: 100%;
  max-height: 240px;
  border-radius: var(--radius);
  object-fit: contain;
}

.flashcard__answer {
  width: 100%;
  border-top: 1px dashed var(--line-strong);
  padding-top: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.flashcard__back {
  font-size: 22px;
  line-height: 1.4;
}

.reveal-btn {
  height: 56px;
  padding: 0 40px;
  border-radius: var(--radius-lg);
  font-size: 16px;
  font-weight: 600;
  gap: 12px;
}

kbd {
  font: 400 12px var(--mono);
  color: #C5CAD3;
  border: 1px solid #3A404C;
  padding: 2px 6px;
  border-radius: 4px;
}

.ratings {
  width: 100%;
  max-width: 720px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ratings__row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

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

.rate:hover {
  border-color: var(--ink);
}

.rate small {
  font: 400 12px var(--mono);
  color: var(--muted);
}

.rate--again {
  border-color: #F5B4B4;
  color: var(--danger);
}

.rate--good {
  border-color: var(--ink);
}

.study__foot {
  padding: 16px 24px;
  text-align: center;
  font-size: 12px;
  color: var(--muted);
}

@media (max-width: 640px) {
  .flashcard {
    padding: 32px 20px;
  }

  .flashcard__front {
    font-size: 28px;
  }
}
</style>
