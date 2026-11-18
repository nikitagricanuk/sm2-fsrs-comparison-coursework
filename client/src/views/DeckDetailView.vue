<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Basic deck details and card pagination are implemented using the example's fetch/watch pattern.
// Not implemented: request-error handling and reloading when the route ID changes.

import { onBeforeMount, ref, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const deckId = computed(() => Number(route.params.id))

interface Deck {
  id: number
  title: string
  description: string
  discipline: number
  created_at: string
}

interface Flashcard {
  id: number
  front: string
  back: string
  deck: number
  created_at: string
}

const deck = ref<Deck | null>(null)
const cards = ref<Flashcard[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const total = ref(0)
const page = ref(1)
const pageSize = 10

async function fetchDeck() {
  const r = await axios.get(`/api/decks/${deckId.value}/`)
  deck.value = r.data
}

async function fetchCards() {
  loading.value = true
  const r = await axios.get(`/api/decks/${deckId.value}/flashcards/`, {
    params: {
      page: page.value,
    },
  })
  cards.value = r.data.results
  total.value = r.data.count
  loading.value = false
}

const pages = computed(() => {
  const pagesCount = Math.max(1, Math.ceil(total.value / pageSize))
  return Array.from({ length: pagesCount }, (_, index) => index + 1)
})

function goTo(requestedPage: number) {
  page.value = requestedPage
}

watch(page, () => {
  fetchCards()
})

onBeforeMount(() => {
  fetchDeck()
  fetchCards()
})
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/decks">Decks</RouterLink></span>
      <h1 class="page-title">{{ deck?.title ?? 'Deck details' }}</h1>
    </div>
  </header>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <p v-if="deck" class="muted">{{ deck.description }}</p>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <h2 class="section-title">Flashcards</h2>
      <span class="num muted">{{ cards.length }} of {{ total }} cards</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>Front</th><th>Back</th><th>Created</th></tr></thead>
        <tbody>
          <tr v-for="card in cards" :key="card.id">
            <td class="table__title">{{ card.front }}</td>
            <td>{{ card.back }}</td>
            <td class="num muted">{{ new Date(card.created_at).toLocaleDateString() }}</td>
          </tr>
          <tr v-if="loading"><td colspan="3" class="table__empty" role="status">Loading flashcards…</td></tr>
          <tr v-else-if="!error && !cards.length"><td colspan="3" class="table__empty">No flashcards yet.</td></tr>
          <tr v-else-if="error && !cards.length"><td colspan="3" class="table__empty">Flashcards could not be loaded.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="table-foot">
      <span class="label label--inline">Rows per page <span class="num">{{ pageSize }}</span></span>
      <nav class="pager" aria-label="Flashcard pagination">
        <button class="btn btn--sm" type="button" :disabled="loading || page === 1" @click="goTo(page - 1)">Previous</button>
        <button v-for="p in pages" :key="p" class="btn btn--sm" :class="{ 'btn--primary': p === page }" type="button" :disabled="loading" :aria-current="p === page ? 'page' : undefined" @click="goTo(p)">{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="loading || page >= pages.length" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

</template>

<style scoped>
.deck-head {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  align-items: stretch;
}
.deck-head__cover {
  width: 168px;
  height: 128px;
  flex: none;
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  padding: 0;
  overflow: hidden;
  cursor: zoom-in;
  background: var(--line-soft);
  position: relative;
}
.deck-head__cover:disabled { cursor: default; }
.deck-head__cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
.deck-head__cover-tag {
  position: absolute;
  left: 8px;
  bottom: 8px;
  font-size: 11px;
  font-weight: 600;
  background: #FFFFFF;
  color: var(--ink);
  padding: 3px 8px;
  border-radius: 999px;
}
.deck-head__info {
  flex: 1 1 320px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.album__remove {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 28px;
  height: 28px;
  background: rgba(255, 255, 255, .9);
}
</style>
