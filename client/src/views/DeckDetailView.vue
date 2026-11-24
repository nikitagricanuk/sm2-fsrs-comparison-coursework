<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (tutorial CRUD pattern; handlers are for you to implement):
//   FlashcardInput: { front: string; back: string }.
//   flashcardToAdd: ref<FlashcardInput> — initialize every field used by the inline add form.
//   flashcardToEdit: ref<(FlashcardInput & { id: number }) | null> — initialize to null.
//   onFlashcardAdd(): Promise<void> — await axios.post("/api/decks/{deckId}/flashcards/", payload); await fetchCards().
//   onFlashcardEditClick(row: Flashcard): void — copy row using { ...row } into flashcardToEdit.value.
//   onUpdateFlashcard(): Promise<void> — await axios.put("/api/decks/{deckId}/flashcards/{id}/", payload); close edit modal; await fetchCards().
//   onRemoveClick(row: Flashcard): Promise<void> — await axios.delete("/api/decks/{deckId}/flashcards/{id}/"); await fetchCards().
//   Replace {id} with the edited/deleted row ID; exclude generated/read-only fields from write payloads.
//   Keep the example pagination pattern: ref(page), computed(pages), watch(page, fetch), onBeforeMount(fetch).
//   Use the current page in GET params; read results/count; set loading inside the fetch function.
//   Custom BaseModal replaces Bootstrap only for presentation; setting the edit ref to null closes it.
//   Send front/back only for task 1. Images are task 3; scheduler JSON stays backend-managed.

import BaseModal from '../components/BaseModal.vue'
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
  front_image_url: string
  back: string
  back_image_url: string
  deck: number
  created_at: string
}

interface FlashcardInput {
  front: string
  front_image_url: string
  back: string
  back_image_url: string
}

const deck = ref<Deck | null>(null)
const cards = ref<Flashcard[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const total = ref(0)
const page = ref(1)
const pageSize = 10

const flashcardToAdd = ref<FlashcardInput>({
  back: "",
  back_image_url: "",
  front: "",
  front_image_url: "",
})

const flashcardToEdit = ref<(FlashcardInput & { id: number }) | null>(null)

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

const flashcardFrontImageRef = ref()
const flashcardBackImageRef = ref()

async function onFlashcardAdd() {
  const formData = new FormData()

  formData.append('front', flashcardToAdd.value.front)
  formData.append('back', flashcardToAdd.value.back)

  const frontFile = flashcardFrontImageRef.value?.files?.[0]
  const backFile = flashcardBackImageRef.value?.files?.[0]

  if (frontFile) formData.append('front_image', frontFile)
  if (backFile) formData.append('back_image', backFile)

  await axios.post(`/api/decks/${deckId.value}/flashcards/`, formData)
  flashcardToAdd.value = {
    front: '',
    back: '',
    front_image_url: '',
    back_image_url: ''
  }
  await fetchCards()
}

function onFlashcardEditClick(row: Flashcard): void {
  flashcardToEdit.value = {
    id: row.id,
    front: row.front,
    front_image_url: row.front_image_url,
    back: row.back,
    back_image_url: row.back_image_url,
  }
}

async function onUpdateFlashcard(): Promise<void> {
  if (!flashcardToEdit.value) {
    return
  }
  await axios.put(`/api/decks/${deckId.value}/flashcards/${flashcardToEdit.value.id}/`, flashcardToEdit.value)
  flashcardToEdit.value = null
  await fetchCards()
}

async function onRemoveClick(row: Flashcard): Promise<void> {
  await axios.delete(`/api/decks/${deckId.value}/flashcards/${row.id}/`, {})
  if (page.value > 1 && cards.value.length === 1) {
    goTo(page.value - 1)
  } else {
    await fetchCards()
  }
}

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

  <section class="card">
    <h2 class="section-title">New flashcard</h2>
    <form class="label" @submit.prevent.stop="onFlashcardAdd">
      <label class="label">Front<input v-model="flashcardToAdd.front" class="input" type="text" maxlength="100" required></label>
      <label class="label">
        <span>Front image <span class="hint">(optional)</span></span>
        <input class="input" ref="flashcardFrontImageRef" style="height: auto; padding: 8px 10px" type="file" name="front_image" accept="image/*">
      </label>
      <label class="label">Back<input v-model="flashcardToAdd.back" class="input" type="text" maxlength="100" required></label>
      <label class="label">
        <span>Back image <span class="hint">(optional)</span></span>
        <input class="input" ref="flashcardBackImageRef" style="height: auto; padding: 8px 10px" type="file" name="back_image" accept="image/*">
      </label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add flashcard</button>
      </div>
    </form>
  </section>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <p v-if="deck" class="muted">{{ deck.description }}</p>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <h2 class="section-title">Flashcards</h2>
      <span class="num muted">{{ cards.length }} of {{ total }} cards</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>Front</th><th>Back</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr></thead>
        <tbody>
          <tr v-for="card in cards" :key="card.id">
            <td class="table__title">{{ card.front }}</td>
            <td>{{ card.back }}</td>
            <td class="num muted">{{ new Date(card.created_at).toLocaleDateString() }}</td>

            <td class="table__actions">
              <button class="icon-btn" type="button" :aria-label="`Edit flashcard ${card.id}`" @click="onFlashcardEditClick(card)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" :aria-label="`Delete flashcard ${card.id}`" @click="onRemoveClick(card)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="loading"><td colspan="4" class="table__empty" role="status">Loading flashcards…</td></tr>
          <tr v-else-if="!error && !cards.length"><td colspan="4" class="table__empty">No flashcards yet.</td></tr>
          <tr v-else-if="error && !cards.length"><td colspan="4" class="table__empty">Flashcards could not be loaded.</td></tr>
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

  <BaseModal v-if="flashcardToEdit" @close="flashcardToEdit = null">
    <template #title>Edit flashcard</template>
    <form id="edit-flashcard-form" class="label" @submit.prevent.stop="onUpdateFlashcard">
      <label class="label">Front<input v-model="flashcardToEdit.front" class="input" type="text" maxlength="100" required></label>
      <label class="label">
        <span>Front image <span class="hint">(optional)</span></span>
        <input class="input" style="height: auto; padding: 8px 10px" type="file" name="front_image" accept="image/*">
      </label>
      <label class="label">Back<input v-model="flashcardToEdit.back" class="input" type="text" maxlength="100" required></label>
      <label class="label">
        <span>Back image <span class="hint">(optional)</span></span>
        <input class="input" style="height: auto; padding: 8px 10px" type="file" name="back_image" accept="image/*">
      </label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="flashcardToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-flashcard-form">Save changes</button>
    </template>
  </BaseModal>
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
