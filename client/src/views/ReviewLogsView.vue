<script setup lang="ts">
import { computed, onBeforeMount, onMounted, ref, watch } from 'vue'
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()
const { isSuperuser } = storeToRefs(profileStore)

interface Stats {
  reviews: number | '—'
  today: number | '—'
  passRate: string | number
  sm2Share: string | number
  fsrsShare: string | number
}

interface Filters {
  owner: number | ''
  id: number | ''
  card: number | ''
  user: number | ''
  algorithm: number | ''
  rating: number | ''
  from: string
  to: string
  logData: string
}

interface ReviewLog {
  id: number
  card: number
  user: number
  algorithm: number
  rating: number
  reviewed_at: string
  log_data: unknown
}

const logs = ref<ReviewLog[]>([])

const loading = ref(false)
const error = ref<string | null>(null)

const total = ref(0)
const page = ref(1)
const pageSize = 10

const stats = ref<Stats>({
  reviews: '—',
  today: '—',
  passRate: '—',
  sm2Share: '—',
  fsrsShare: '—',
})

const filters = ref<Filters>({
  owner: '',
  id: '',
  card: '',
  user: '',
  algorithm: '',
  rating: '',
  from: '',
  to: '',
  logData: '',
})

const emptyFilters = { ...filters.value }
const appliedFilters = ref({ ...emptyFilters })

function applyFilters() {
  appliedFilters.value = { ...filters.value }

  if (page.value === 1) {
    fetchLogs()
  } else {
    page.value = 1 // The existing watcher calls fetchLogs()
  }
}

function clearFilters() {
  filters.value = { ...emptyFilters }
  applyFilters()
}

const pages = computed(() => {
  const pagesCount = Math.max(1, Math.ceil(total.value / pageSize))

  return Array.from({ length: pagesCount }, (_, index) => index + 1)
})

function goTo(requestedPage: number) {
  page.value = requestedPage
}

async function fetchLogs() {
  loading.value = true

  const r = await axios.get('/api/review-logs/', {
    params: {
      page: page.value,
      owner: appliedFilters.value.owner || undefined,
      id: appliedFilters.value.id || undefined,
      card: appliedFilters.value.card || undefined,
      user: appliedFilters.value.user || undefined,
      algorithm: appliedFilters.value.algorithm || undefined,
      rating: appliedFilters.value.rating || undefined,
      from: appliedFilters.value.from || undefined,
      to: appliedFilters.value.to || undefined,
      logData: appliedFilters.value.logData.trim() || undefined,
    },
  })

  logs.value = r.data.results
  total.value = r.data.count

  loading.value = false
}

watch(page, () => {
  fetchLogs()
})

onBeforeMount(() => {
  fetchLogs()
})

const owners = ref<{ id: number; username: string }[]>([])

async function fetchOwners() {
  if (!isSuperuser.value) return

  const r = await axios.get('/api/decks/owners/')
  owners.value = r.data
}

onMounted(fetchOwners)
</script>

<template>
  <!-- UI contract for tasks 5, 7, 8 (script blocks deliberately unchanged):
    stats: { reviews, today, passRate, sm2Share, fsrsShare } from backend aggregate actions, across all matching rows before pagination.
    filters: { owner, id, card, user, algorithm, rating, from, to, logData }; empty string means no filter.
    isSuperuser: boolean; owners: { id, username }[] for the owner selector.
    applyFilters(), clearFilters(): update API query params and reset to page 1 using the existing Axios/watch pattern.
    Backend: enforce creator ownership, permit superuser cross-user access, and apply filters before pagination/aggregation.
    Dates/ranges and JSON/image-presence filters require backend support. Do not filter only the current page.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Review logs</span>
      <h1 class="page-title">Review logs</h1>
    </div>
  </header>

  <section class="stats-grid" aria-label="Statistics">
    <div class="stat">
      <span class="stat__label">Reviews</span>
      <span class="stat__value">{{ stats.reviews }}</span>
      <span class="stat__sub">COUNT(reviewlog)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Today</span>
      <span class="stat__value">{{ stats.today }}</span>
      <span class="stat__sub">reviews since midnight</span>
    </div>
    <div class="stat">
      <span class="stat__label">Pass rate</span>
      <span class="stat__value">{{ stats.passRate }}</span>
      <span class="stat__sub">Hard + Good + Easy</span>
    </div>
    <div class="stat">
      <span class="stat__label">SM-2 share</span>
      <span class="stat__value">{{ stats.sm2Share }}</span>
      <span class="stat__sub">percentage of reviews</span>
    </div>
    <div class="stat">
      <span class="stat__label">FSRS share</span>
      <span class="stat__value">{{ stats.fsrsShare }}</span>
      <span class="stat__sub">percentage of reviews</span>
    </div>
  </section>


  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Review logs</span>
      <span class="num muted">{{ logs.length }} of {{ total }} records</span>
    </div>
  <div v-if="isSuperuser" class="table-toolbar">
    <label class="label label--inline">Owner
      <select v-model="filters.owner" class="input">
        <option value="">All users</option>
        <option v-for="u in owners" :key="u.id" :value="u.id">{{ u.username }}</option>
      </select>
    </label>
  </div>
  <div class="filter-actions">
    <button class="btn btn--sm" type="button" @click="applyFilters">Apply filters</button>
    <button class="btn btn--sm" type="button" @click="clearFilters">Clear filters</button>
  </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>ID</th><th>Card ID</th><th>User ID</th><th>Algorithm</th><th>Rating</th><th>Reviewed</th><th>Details</th></tr>  <tr class="filter-row">
            <td><input v-model="filters.id" class="field" type="number" placeholder="ID" aria-label="Filter review ID"></td>
            <td><input v-model="filters.card" class="field" type="number" placeholder="Card ID" aria-label="Filter card ID"></td>
            <td><input v-model="filters.user" class="field" type="number" placeholder="User ID" aria-label="Filter user ID"></td>
            <td><select v-model="filters.algorithm" class="field" aria-label="Filter algorithm"><option value="">Any</option><option :value="1">SM-2</option><option :value="2">FSRS</option></select></td>
            <td><select v-model="filters.rating" class="field" aria-label="Filter rating"><option value="">Any</option><option :value="1">Again</option><option :value="2">Hard</option><option :value="3">Good</option><option :value="4">Easy</option></select></td>
            <td><div class="filter-fields"><input v-model="filters.from" class="field" type="datetime-local" placeholder="" aria-label="Reviewed on or after"><input v-model="filters.to" class="field" type="datetime-local" placeholder="" aria-label="Reviewed on or before"></div></td>
            <td><input v-model="filters.logData" class="field" type="search" placeholder="Contains…" aria-label="Filter log data"></td>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in logs" :key="log.id">
            <td class="num">{{ log.id }}</td>
            <td class="num">{{ log.card }}</td>
            <td class="num">{{ log.user }}</td>
            <td>{{ log.algorithm === 1 ? 'SM-2' : 'FSRS' }}</td>
            <td>{{ log.rating === 1 ? 'Again' : log.rating === 2 ? 'Hard' : log.rating === 3 ? 'Good' : 'Easy' }}</td>
            <td class="num muted">{{ new Date(log.reviewed_at).toLocaleString() }}</td>
            <td><details><summary>Log data</summary><pre>{{ JSON.stringify(log.log_data, null, 2) }}</pre></details></td>
          </tr>
          <tr v-if="loading"><td colspan="7" class="table__empty" role="status">Loading review logs…</td></tr>
          <tr v-else-if="!error && !logs.length"><td colspan="7" class="table__empty">No review logs yet.</td></tr>
          <tr v-else-if="error && !logs.length"><td colspan="7" class="table__empty">Review logs could not be loaded.</td></tr>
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
