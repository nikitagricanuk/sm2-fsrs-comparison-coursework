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
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Decks</span>
      <h1 class="page-title">Decks</h1>
    </div>
  </header>

  <section class="card">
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
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr><th>Title</th><th>Discipline</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>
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
              <button class="icon-btn" type="button" :aria-label="`Edit deck ${d.id}`" @click="onDeckEditClick(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" :aria-label="`Delete deck ${d.id}`" @click="onRemoveClick(d)">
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

  <BaseModal v-if="deckToEdit" @close="deckToEdit = null">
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
