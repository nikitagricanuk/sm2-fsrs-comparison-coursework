<script setup lang="ts">
import { computed, onBeforeMount, ref, watch } from 'vue'
import axios from 'axios'

interface Profile {
  id: number
  user: number | null
  role: number
  srs: number | null
}

const profiles = ref<Profile[]>([])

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

async function fetchProfiles() {
  loading.value = true

  const r = await axios.get('/api/profiles/', {
    params: {
      page: page.value,
    },
  })

  profiles.value = r.data.results
  total.value = r.data.count

  loading.value = false
}

watch(page, () => {
  fetchProfiles()
})

onBeforeMount(() => {
  fetchProfiles()
})
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Profiles</span>
      <h1 class="page-title">Profiles</h1>
    </div>
  </header>

  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Profiles</span>
      <span class="num muted">{{ profiles.length }} of {{ total }} records</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>ID</th><th>User ID</th><th>Role</th><th>Algorithm</th></tr></thead>
        <tbody>
          <tr v-for="p in profiles" :key="p.id">
            <td class="num">{{ p.id }}</td>
            <td class="num">{{ p.user ?? '—' }}</td>
            <td>{{ p.role === 1 ? 'Teacher' : p.role === 2 ? 'Student' : 'Undefined' }}</td>
            <td>{{ p.srs === 1 ? 'SM-2' : p.srs === 2 ? 'FSRS' : 'Unassigned' }}</td>
          </tr>
          <tr v-if="loading"><td colspan="4" class="table__empty" role="status">Loading profiles…</td></tr>
          <tr v-else-if="!error && !profiles.length"><td colspan="4" class="table__empty">No profiles yet.</td></tr>
          <tr v-else-if="error && !profiles.length"><td colspan="4" class="table__empty">Profiles could not be loaded.</td></tr>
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
