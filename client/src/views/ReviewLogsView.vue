<script setup lang="ts">
import { computed, onBeforeMount, ref, watch } from 'vue'
import axios from 'axios'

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
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Review logs</span>
      <h1 class="page-title">Review logs</h1>
    </div>
  </header>

  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Review logs</span>
      <span class="num muted">{{ logs.length }} of {{ total }} records</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>ID</th><th>Card ID</th><th>User ID</th><th>Algorithm</th><th>Rating</th><th>Reviewed</th><th>Details</th></tr></thead>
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
