<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (implemented below):
//   decks: Deck[]; disciplines: Discipline[]; total, page, pageSize: number.
//   pages: number[]; loading: boolean; error: string | null.
//   fetchDecks(): Promise<void>; fetchDisciplines(): Promise<void>; goTo(page): void.
// Still to add: fetch remaining discipline pages so every deck can show its discipline name.
// Error display is reserved for later; requests currently follow the example without error handling.

import { onBeforeMount, ref, computed, watch } from 'vue'
import axios from 'axios'

interface Deck {
  id: number
  title: string
  description: string
  discipline: number
  created_at: string
}

interface Discipline {
  id: number
  name: string
}

const disciplines = ref<Discipline[]>([])
const decks = ref<Deck[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)
const error = ref<string | null>(null)

const pages = computed(() => {
  const pageCount = Math.max(1, Math.ceil(total.value / pageSize))
  return Array.from({ length: pageCount }, (_, index) => index + 1)
})

async function fetchDisciplines() {
  const r = await axios.get('/api/disciplines/')
  disciplines.value = r.data.results
}

async function fetchDecks() {
  loading.value = true
  const r = await axios.get('/api/decks/', {
    params: {
      page: page.value,
    },
  })
  decks.value = r.data.results
  total.value = r.data.count
  loading.value = false
}

function goTo(requestedPage: number) {
  page.value = requestedPage
}

watch(page, () => {
  fetchDecks()
})

onBeforeMount(() => {
  fetchDisciplines()
  fetchDecks()
})
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Decks</span>
      <h1 class="page-title">Decks</h1>
    </div>
  </header>

  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>

  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Deck list</span>
      <span class="num muted">{{ decks.length }} of {{ total }} decks</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr><th>Title</th><th>Discipline</th><th>Created</th></tr>
        </thead>
        <tbody>
          <tr v-for="d in decks" :key="d.id">
            <td>
              <RouterLink :to="`/decks/${d.id}`" class="table__title">{{ d.title }}</RouterLink>
              <div class="table__desc">{{ d.description }}</div>
            </td>
            <td>{{ disciplines.find(item => item.id === d.discipline)?.name ?? `Discipline #${d.discipline}` }}</td>
            <td class="num muted">{{ new Date(d.created_at).toLocaleDateString() }}</td>
          </tr>
          <tr v-if="loading"><td colspan="3" class="table__empty" role="status">Loading decks…</td></tr>
          <tr v-else-if="!error && !decks.length"><td colspan="3" class="table__empty">No decks yet.</td></tr>
          <tr v-else-if="error && !decks.length"><td colspan="3" class="table__empty">Decks could not be loaded.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="table-foot">
      <span class="label label--inline">Rows per page <span class="num">{{ pageSize }}</span></span>
      <nav class="pager" aria-label="Pagination">
        <button class="btn btn--sm" type="button" :disabled="loading || page === 1" @click="goTo(page - 1)">Previous</button>
        <button v-for="p in pages" :key="p" class="btn btn--sm" :class="{ 'btn--primary': p === page }" type="button" :disabled="loading" :aria-current="p === page ? 'page' : undefined" @click="goTo(p)">{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="loading || page >= pages.length" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

</template>
