<script setup lang="ts">
import BaseModal from '../components/BaseModal.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import ImageLightbox from '../components/ImageLightbox.vue'
import StatTile from '../components/StatTile.vue'
import AppToast from '../components/AppToast.vue'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";
import {computed, ref, onMounted} from "vue";

const profileStore = useProfileStore()
const { isSuperuser } = storeToRefs(profileStore)
const user = computed(() => ({ isSuperuser: isSuperuser.value }))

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

interface DeckFilters {
  owner: number | ''
  title: string
  discipline: number | ''
  minCards: number | ''
  minReviews: number | ''
  createdAfter: string
}

const users = ref<any[]>([])
const disciplines = ref<Discipline[]>([])
const decks = ref<Deck[]>([])

const filters = ref<DeckFilters>({
  owner: '',
  title: '',
  discipline: '',
  minCards: '',
  minReviews: '',
  createdAfter: '',
})

const total = ref<number>(0) // total number of decks
const page = ref<number>(1)
const pageSize = 10

const pages = computed(() => {
  const pageCount = Math.max(1, Math.ceil(total.value / pageSize))

  return Array.from({ length: pageCount }, (_, index) => index + 1)
})

async function fetchUsers() {
  const r = await fetch('/api/users')
  users.value = await r.json()
  return users.value
}

async function fetchDisciplines() {
  const r = await fetch('/api/disciplines/')

  if (!r.ok) {
    throw new Error(`Could not load disciplines. HTTP status: ${r.status}`)
  }

  const data = await r.json()
  disciplines.value = data.results
  return disciplines.value
}

async function fetchDecks(requestedPage: number = 1) {
  const r = await fetch(`/api/decks/?page=${requestedPage}`)
  if (!r.ok) {
    throw new Error(`Could not load decks. HTTP status: ${r.status}`)
  }
  const data = await r.json()
  decks.value = data.results
  total.value = data.count
  page.value = requestedPage
  return decks.value
}

async function goTo(requestedPage: number) {
  if (
    requestedPage < 1 ||
    requestedPage > pages.value.length ||
    requestedPage === page.value
  ) {
    return
  }

  try {
    await fetchDecks(requestedPage)
  } catch (error) {
    console.error('Changing page failed:', error)
  }
}

onMounted(async () => { // when the component loads
  try {
    await Promise.all([
      fetchDecks(),
      fetchDisciplines(),
    ])
  } catch (error) {
    console.error('Loading decks failed:', error)
  }
})

type FilterKey = keyof DeckFilters
const filterKeys: FilterKey[] = [
    'owner',
    'title',
    'discipline',
    'minCards',
    'minReviews',
    'createdAfter',
  ]

const filterLabels: Record<FilterKey, string> = {
    owner: 'Owner',
    title: 'Title contains',
    discipline: 'Discipline',
    minCards: 'Minimum cards',
    minReviews: 'Minimum reviews',
    createdAfter: 'Created after',
}

const activeFilters = computed(() => {
  return filterKeys
    .filter(key => filters.value[key] !== '')
    .map(key => ({
      key,
      label: `${filterLabels[key]}: ${filters.value[key]}`,
    }))
})

function clearFilter(key: FilterKey) {
  filters.value[key] = ''
}

function clearFilters() {
  for (const key of filterKeys) {
    clearFilter(key)
  }
}

// Expects in scope:
//   user: { isSuperuser: boolean }
//   users: { id, name }[]                          (owner filter, superuser only)
//   disciplines: { id, name }[]
//   decks: { id, title, description, discipline, discipline_name, owner_name, cover?: string, cards_count, reviews_count, created_at }[]
//   total: number                                  (count before pagination)
//   stats: { decks, cards, avgCards, reviews7d, reviews7dDelta }
//   byDiscipline: { name, n, pct }[]               (pct like "77%")
//   filters: { owner, title, discipline, minCards, minReviews, createdAfter }   (v-model)
//   activeFilters: { key, label }[] ;  clearFilter(key) ;  clearFilters()
//   page, pages: number[], pageSize ;  goTo(p)
//   form: { id?, title, description, discipline, coverPreview?: string } | null   (null = modal closed)
//   openCreate() ; openEdit(deck) ; save() ; onCoverPicked(e: Event) ; removeCover() ; closeForm()
//   toDelete: deck | null ; askDelete(deck) ; confirmDelete() ; cancelDelete()
//   lightbox: { images: { src, caption }[], index } | null ; openCover(deck) ; closeLightbox()
//   toast: string | null
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Decks</span>
      <h1 class="page-title">Decks</h1>
    </div>
    <div class="page-header__actions">
      <label v-if="user.isSuperuser" class="label label--inline">
        Owner
        <select v-model="filters.owner" class="input" style="width: 180px">
          <option value="">All users</option>
          <option v-for="u in users" :key="u.id" :value="u.id">{{ u.name }}</option>
        </select>
      </label>
      <button class="btn btn--primary" type="button" @click="openCreate">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M8 3v10M3 8h10" /></svg>
        New deck
      </button>
    </div>
  </header>

  <section class="stats-grid" aria-label="Statistics">
    <StatTile>
      <template #label>Decks</template>
      {{ stats.decks }}
      <template #sub>COUNT(deck)</template>
    </StatTile>
    <StatTile>
      <template #label>Flashcards</template>
      {{ stats.cards }}
      <template #sub>across all decks</template>
    </StatTile>
    <StatTile>
      <template #label>Avg cards / deck</template>
      {{ stats.avgCards }}
      <template #sub>AVG(cards)</template>
    </StatTile>
    <StatTile>
      <template #label>Reviews, 7 days</template>
      {{ stats.reviews7d }}
      <template #sub>{{ stats.reviews7dDelta }} vs prev. week</template>
    </StatTile>
    <div class="stat" style="gap: 8px">
      <span class="stat__label">Decks by discipline</span>
      <div v-for="d in byDiscipline" :key="d.name" class="bar-row">
        <span class="bar-row__name">{{ d.name }}</span>
        <div class="bar-row__track"><div class="bar-row__fill" :style="{ width: d.pct }" /></div>
        <span class="bar-row__n">{{ d.n }}</span>
      </div>
    </div>
  </section>

  <section class="card card--flush">
    <div class="table-toolbar">
      <div class="chips">
        <template v-if="activeFilters.length">
          <span class="muted" style="font-size: 13px">Active filters:</span>
          <span v-for="f in activeFilters" :key="f.key" class="chip chip--removable">
            {{ f.label }}
            <button class="icon-btn icon-btn--sm" type="button" :aria-label="`Remove filter ${f.label}`" @click="clearFilter(f.key)">
              <svg width="12" height="12" viewBox="0 0 12 12" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 3l6 6M9 3l-6 6" /></svg>
            </button>
          </span>
          <button class="btn btn--link" type="button" @click="clearFilters">Clear all</button>
        </template>
        <span v-else class="muted" style="font-size: 13px">No filters</span>
      </div>
      <span class="num muted">{{ decks.length }} of {{ total }} decks</span>
    </div>

    <div class="table-wrap">
      <table class="table" style="min-width: 900px">
        <thead>
          <tr>
            <th style="width: 64px">Cover</th>
            <th>Title</th>
            <th>Discipline</th>
            <th>Owner</th>
            <th class="right">Cards</th>
            <th class="right">Reviews</th>
            <th>Created</th>
            <th class="table__actions"><span class="sr-only">Actions</span></th>
          </tr>
          <tr class="filter-row">
            <td />
            <td><input v-model="filters.title" class="field" type="search" placeholder="Contains…" aria-label="Filter by title"></td>
            <td>
              <select v-model="filters.discipline" class="field" aria-label="Filter by discipline">
                <option value="">Any</option>
                <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
              </select>
            </td>
            <td>
              <select v-model="filters.owner" class="field" aria-label="Filter by owner">
                <option value="">Any</option>
                <option v-for="u in users" :key="u.id" :value="u.id">{{ u.name }}</option>
              </select>
            </td>
            <td><input v-model="filters.minCards" class="field right" type="number" min="0" placeholder="≥ min" aria-label="Minimum cards"></td>
            <td><input v-model="filters.minReviews" class="field right" type="number" min="0" placeholder="≥ min" aria-label="Minimum reviews"></td>
            <td><input v-model="filters.createdAfter" class="field" type="date" aria-label="Created after"></td>
            <td />
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in decks" :key="d.id">
            <td>
              <button class="thumb" type="button" :aria-label="`Open cover of ${d.title}`" :disabled="!d.cover" @click="openCover(d)">
                <img v-if="d.cover" :src="d.cover" alt="">
              </button>
            </td>
            <td>
              <RouterLink :to="`/decks/${d.id}`" class="table__title">{{ d.title }}</RouterLink>
              <div class="table__desc">{{ d.description }}</div>
            </td>
            <td>{{ d.discipline_name }}</td>
            <td>{{ d.owner_name }}</td>
            <td class="num right">{{ d.cards_count }}</td>
            <td class="num right">{{ d.reviews_count }}</td>
            <td class="num muted">{{ d.created_at }}</td>
            <td class="table__actions">
              <button class="icon-btn" type="button" aria-label="Edit deck" @click="openEdit(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" aria-label="Delete deck" @click="askDelete(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="!decks.length">
            <td colspan="8" class="table__empty">No decks match these filters.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="table-foot">
      <label class="label label--inline">
        Rows per page
        <select v-model="pageSize" class="field" style="width: 72px">
          <option :value="20">20</option>
          <option :value="50">50</option>
          <option :value="100">100</option>
        </select>
      </label>
      <nav class="pager" aria-label="Pagination">
        <button class="btn btn--sm" type="button" :disabled="page === 1" @click="goTo(page - 1)">Previous</button>
        <button
          v-for="p in pages"
          :key="p"
          class="btn btn--sm"
          :class="{ 'btn--primary': p === page }"
          type="button"
          :aria-current="p === page ? 'page' : undefined"
          @click="goTo(p)"
        >{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="page === pages[pages.length - 1]" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

  <!-- create / edit -->
  <BaseModal v-if="form" @close="closeForm">
    <template #title>{{ form.id ? 'Edit deck' : 'New deck' }}</template>

    <div class="label">
      Cover image
      <div class="image-field">
        <div class="image-field__preview">
          <img v-if="form.coverPreview" :src="form.coverPreview" alt="">
        </div>
        <div class="image-field__actions">
          <div class="image-field__buttons">
            <label class="btn btn--sm">
              {{ form.coverPreview ? 'Replace' : 'Upload' }}
              <input class="sr-only" type="file" accept="image/*" @change="onCoverPicked">
            </label>
            <button v-if="form.coverPreview" class="btn btn--sm" type="button" style="color: var(--danger)" @click="removeCover">Remove</button>
          </div>
          <span class="hint">PNG or JPG, up to 5 MB</span>
        </div>
      </div>
    </div>

    <label class="label">Title<input v-model="form.title" class="input" type="text" maxlength="100" required></label>
    <label class="label">Description<textarea v-model="form.description" class="input" rows="3" /></label>
    <label class="label">
      Discipline
      <select v-model="form.discipline" class="input">
        <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
      </select>
    </label>

    <template #footer>
      <button class="btn" type="button" @click="closeForm">Cancel</button>
      <button class="btn btn--primary" type="button" @click="save">{{ form.id ? 'Save changes' : 'Create deck' }}</button>
    </template>
  </BaseModal>

  <!-- delete -->
  <ConfirmDialog v-if="toDelete" @cancel="cancelDelete" @confirm="confirmDelete">
    <template #title>Delete “{{ toDelete.title }}”?</template>
    This removes the deck, its {{ toDelete.cards_count }} flashcards and every review logged on them.
    <template #confirm-label>Delete deck</template>
  </ConfirmDialog>

  <ImageLightbox v-if="lightbox" :images="lightbox.images" :index="lightbox.index" @close="closeLightbox" />

  <AppToast v-if="toast">{{ toast }}</AppToast>
</template>
