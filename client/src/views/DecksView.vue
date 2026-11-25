<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (tutorial CRUD pattern; handlers are for you to implement):
//   DeckInput: { title: string; description: string; discipline: number | '' }.
//   deckToAdd: ref<DeckInput> — initialize every field used by the inline add form.
//   deckToEdit: ref<(DeckInput & { id: number }) | null> — initialize to null.
//   onDeckAdd(): Promise<void> — await axios.post("/api/disciplines/{deckToAdd.discipline}/decks/", payload); await fetchDecks().
//   onDeckEditClick(row: Deck): void — copy row using { ...row } into deckToEdit.value.
//   onUpdateDeck(): Promise<void> — await axios.put("/api/decks/{id}/", payload); close edit modal; await fetchDecks().
//   onRemoveClick(row: Deck): Promise<void> — await axios.delete("/api/decks/{id}/"); await fetchDecks().
//   Replace {id} with the edited/deleted row ID; exclude generated/read-only fields from write payloads.
//   Keep the example pagination pattern: ref(page), computed(pages), watch(page, fetch), onBeforeMount(fetch).
//   Use the current page in GET params; read results/count; set loading inside the fetch function.
//   Custom BaseModal replaces Bootstrap only for presentation; setting the edit ref to null closes it.
//   Load all discipline pages for names and selector options; use deckToAdd.value.discipline in the POST URL.
//   Send title/description only; the backend currently makes discipline read-only when editing.

import BaseModal from '../components/BaseModal.vue'
import { onBeforeMount, ref, computed, watch } from 'vue'
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()
const { isTeacher, isSuperuser } = storeToRefs(profileStore)

interface Stats {
  decks: number | '—'
  cards: number | '—'
  avgCards: number | '—'
  reviews7d: number | '—'
  reviews7dDelta: string | number
}

interface Filters {
  owner: number | ''
  title: string
  description: string
  discipline: number | ''
  createdFrom: string
  createdTo: string
}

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

interface DeckInput {
  title: string
  description: string
  discipline: number | ''
}

const deckToAdd = ref<DeckInput>({ title: '', description: '', discipline: '' })
const deckToEdit = ref<(DeckInput & { id: number }) | null>(null)

const disciplines = ref<Discipline[]>([])
const decks = ref<Deck[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10

const stats = ref<Stats>({
  decks: '—',
  cards: '—',
  avgCards: '—',
  reviews7d: '—',
  reviews7dDelta: '—',
})

const filters = ref<Filters>({
  owner: '',
  title: '',
  description: '',
  discipline: '',
  createdFrom: '',
  createdTo: '',
})

const emptyFilters = { ...filters.value }
const appliedFilters = ref({ ...emptyFilters })

function applyFilters() {
  appliedFilters.value = { ...filters.value }

  if (page.value === 1) {
    fetchDecks()
  } else {
    page.value = 1 // The existing watcher calls fetchDecks()
  }
}

function clearFilters() {
  filters.value = { ...emptyFilters }
  applyFilters()
}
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
      owner: appliedFilters.value.owner || undefined,
      title: appliedFilters.value.title.trim() || undefined,
      description: appliedFilters.value.description.trim() || undefined,
      discipline: appliedFilters.value.discipline || undefined,
      createdFrom: appliedFilters.value.createdFrom || undefined,
      createdTo: appliedFilters.value.createdTo || undefined,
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

async function onDeckAdd(): Promise<void> {
  await axios.post(`/api/disciplines/${deckToAdd.value.discipline}/decks/`, {
    title: deckToAdd.value.title,
    description: deckToAdd.value.description,
  })
  deckToAdd.value = { title: '', description: '', discipline: '' }
  await fetchDecks()
}

function onDeckEditClick(row: Deck): void {
  deckToEdit.value = {
    id: row.id,
    title: row.title,
    description: row.description,
    discipline: row.discipline,
  }
}

async function onUpdateDeck(): Promise<void> {
  if (!deckToEdit.value) {
    return
  }
  await axios.put(`/api/decks/${deckToEdit.value.id}/`, {
    title: deckToEdit.value.title,
    description: deckToEdit.value.description,
  })
  deckToEdit.value = null
  await fetchDecks()
}

async function onRemoveClick(row: Deck): Promise<void> {
  await axios.delete(`/api/decks/${row.id}/`, {})
  if (page.value > 1 && decks.value.length === 1) {
    goTo(page.value - 1)
  } else {
    await fetchDecks()
  }
}

onBeforeMount(() => {
  fetchDisciplines()
  fetchDecks()
})
</script>

<template>
  <!-- UI contract for tasks 5, 7, 8 (script blocks deliberately unchanged):
    stats: { decks, cards, avgCards, reviews7d } from backend aggregate actions, across all matching rows before pagination.
    filters: { owner, title, description, discipline, createdFrom, createdTo }; empty string means no filter.
    isTeacher, isSuperuser: boolean; users: { id, name }[] for the owner selector.
    applyFilters(), clearFilters(): update API query params and reset to page 1 using the existing Axios/watch pattern.
    Backend: enforce creator ownership, permit superuser cross-user access, and apply filters before pagination/aggregation.
    Dates/ranges and JSON/image-presence filters require backend support. Do not filter only the current page.
  -->
  <!-- byDiscipline: { id, name, n, pct }[]; fetch counts grouped by discipline from the backend. -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Decks</span>
      <h1 class="page-title">Decks</h1>
    </div>
  </header>

  <section class="stats-grid" aria-label="Statistics">
    <div class="stat">
      <span class="stat__label">Decks</span>
      <span class="stat__value">{{ stats.decks }}</span>
      <span class="stat__sub">COUNT(deck)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Flashcards</span>
      <span class="stat__value">{{ stats.cards }}</span>
      <span class="stat__sub">across all decks</span>
    </div>
    <div class="stat">
      <span class="stat__label">Avg cards / deck</span>
      <span class="stat__value">{{ stats.avgCards }}</span>
      <span class="stat__sub">AVG(cards)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Reviews, 7 days</span>
      <span class="stat__value">{{ stats.reviews7d }}</span>
      <span class="stat__sub">{{ stats.reviews7dDelta }} vs prev. week</span>
    </div>
    <div class="stat">
      <span class="stat__label">Decks by discipline</span>
      <div v-for="d in byDiscipline" :key="d.id" class="bar-row">
        <span class="bar-row__name">{{ d.name }}</span>
        <div class="bar-row__track"><div class="bar-row__fill" :style="{ width: d.pct }" /></div>
        <span class="bar-row__n">{{ d.n }}</span>
      </div>
    </div>
  </section>


  <section v-if="isTeacher || isSuperuser" class="card">
    <h2 class="section-title">New deck</h2>
    <form class="label" @submit.prevent.stop="onDeckAdd">
      <label class="label">Title<input v-model="deckToAdd.title" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="deckToAdd.description" class="input" rows="3" required /></label>
      <label class="label">Discipline
        <select v-model="deckToAdd.discipline" class="input" required>
          <option disabled value="">Select a discipline</option>
          <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
        </select>
      </label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add deck</button>
      </div>
    </form>
  </section>

  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>

  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Deck list</span>
      <span class="num muted">{{ decks.length }} of {{ total }} decks</span>
    </div>
  <div v-if="isSuperuser" class="table-toolbar">
    <label class="label label--inline">Owner
      <select v-model="filters.owner" class="input">
        <option value="">All users</option>
        <option v-for="u in users" :key="u.id" :value="u.id">{{ u.name }}</option>
      </select>
    </label>
  </div>
  <div class="filter-actions">
    <button class="btn btn--sm" type="button" @click="applyFilters">Apply filters</button>
    <button class="btn btn--sm" type="button" @click="clearFilters">Clear filters</button>
  </div>
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr><th>Title</th><th>Discipline</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>
          <tr class="filter-row">
            <td><div class="filter-fields"><input v-model="filters.title" class="field" type="search" placeholder="Contains…" aria-label="Filter deck title"><input v-model="filters.description" class="field" type="search" placeholder="Contains…" aria-label="Filter deck description"></div></td>
            <td><select v-model="filters.discipline" class="field" aria-label="Filter discipline"><option value="">Any discipline</option><option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option></select></td>
            <td><div class="filter-fields"><input v-model="filters.createdFrom" class="field" type="date" placeholder="" aria-label="Created on or after"><input v-model="filters.createdTo" class="field" type="date" placeholder="" aria-label="Created on or before"></div></td>
            <td></td>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in decks" :key="d.id">
            <td>
              <RouterLink :to="`/decks/${d.id}`" class="table__title">{{ d.title }}</RouterLink>
              <div class="table__desc">{{ d.description }}</div>
            </td>
            <td>{{ disciplines.find(item => item.id === d.discipline)?.name ?? `Discipline #${d.discipline}` }}</td>
            <td class="num muted">{{ new Date(d.created_at).toLocaleDateString() }}</td>

            <td class="table__actions">
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Edit deck ${d.id}`" @click="onDeckEditClick(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Delete deck ${d.id}`" @click="onRemoveClick(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="loading"><td colspan="4" class="table__empty" role="status">Loading decks…</td></tr>
          <tr v-else-if="!error && !decks.length"><td colspan="4" class="table__empty">No decks yet.</td></tr>
          <tr v-else-if="error && !decks.length"><td colspan="4" class="table__empty">Decks could not be loaded.</td></tr>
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

  <BaseModal v-if="deckToEdit && (isTeacher || isSuperuser)" @close="deckToEdit = null">
    <template #title>Edit deck</template>
    <form id="edit-deck-form" class="label" @submit.prevent.stop="onUpdateDeck">
      <label class="label">Title<input v-model="deckToEdit.title" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="deckToEdit.description" class="input" rows="3" required /></label>
      <label class="label">Discipline
        <select v-model="deckToEdit.discipline" class="input" disabled required>
          <option disabled value="">Select a discipline</option>
          <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
        </select>
        <span class="hint">The discipline cannot be changed after creation.</span>
      </label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="deckToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-deck-form">Save changes</button>
    </template>
  </BaseModal>
</template>
