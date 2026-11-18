<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (implemented below):
//   disciplines: Discipline[]; loading: boolean; error: string | null.
//   fetchDisciplines(): Promise<void> — GET /api/disciplines/, read results.
// Still to add (already bound below): total, page, pageSize: number; pages: number[]; goTo(page): Promise<void>.
// Update fetchDisciplines(page = 1) to request ?page=N and store results, count, and the loaded page.

import {ref, onBeforeMount, computed, watch} from 'vue'
  import axios from 'axios'

  interface Discipline {
    id: number
    name: string
    description: string
    teacher_name: string
    groups_info: { id: number; name: string }[]
    created_at: string
  }

  const disciplines = ref<Discipline[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const total = ref(0)
  const page = ref(1)
  const pageSize = 10

  async function fetchDisciplines() {
    loading.value = true

    const r = await axios.get('/api/disciplines/', {
      params: {
        page: page.value,
      },
    })

    disciplines.value = r.data.results
    total.value = r.data.count

    loading.value = false
  }

  watch(page, () => {
    fetchDisciplines()
  })

  const pages = computed(() => {
    const pagesCount = Math.max(1, Math.ceil(total.value / pageSize))

    return Array.from({ length: pagesCount }, (_, index) => index + 1)
  })

  function goTo(requestedPage: number) {
    page.value = requestedPage
  }

  onBeforeMount(() => {
    fetchDisciplines()
  })
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Disciplines</span>
      <h1 class="page-title">Disciplines</h1>
    </div>
  </header>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar"><span class="muted">Discipline list</span><span class="num muted">{{ disciplines.length }} of {{ total }} disciplines</span></div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>Name</th><th>Teacher</th><th>Groups</th><th>Created</th></tr></thead>
        <tbody>
          <tr v-for="d in disciplines" :key="d.id">
            <td><span class="table__title">{{ d.name }}</span><div class="table__desc">{{ d.description }}</div></td>
            <td>{{ d.teacher_name }}</td>
            <td><div class="chips"><span v-for="g in d.groups_info" :key="g.id" class="chip">{{ g.name }}</span></div></td>
            <td class="num muted">{{ new Date(d.created_at).toLocaleDateString() }}</td>
          </tr>
          <tr v-if="loading"><td colspan="4" class="table__empty" role="status">Loading disciplines…</td></tr>
          <tr v-else-if="!error && !disciplines.length"><td colspan="4" class="table__empty">No disciplines yet.</td></tr>
          <tr v-else-if="error"><td colspan="4" class="table__empty">Disciplines could not be loaded.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="table-foot">
      <span class="label label--inline">Rows per page <span class="num">{{ pageSize }}</span></span>
      <nav class="pager" aria-label="Discipline pagination">
        <button class="btn btn--sm" type="button" :disabled="loading || page === 1" @click="goTo(page - 1)">Previous</button>
        <button v-for="p in pages" :key="p" class="btn btn--sm" :class="{ 'btn--primary': p === page }" type="button" :disabled="loading" :aria-current="p === page ? 'page' : undefined" @click="goTo(p)">{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="loading || page >= pages.length" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

</template>
