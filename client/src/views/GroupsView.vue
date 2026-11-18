<script setup lang="ts">
  // Original markup and script: git commit 8799320, same file path.
  import {computed, onBeforeMount, ref, watch} from "vue";
  import axios from "axios";

  interface Group {
    id: number
    name: string
    year: number
    created_at: string
  }

  const groups = ref<Group[]>([])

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

  async function fetchGroups() {
    loading.value = true

    const r = await axios.get('/api/groups/', {
      params: {
        page: page.value,
      },
    })

    groups.value = r.data.results
    total.value = r.data.count

    loading.value = false
  }

  watch(page, () => {
    fetchGroups()
  })

  onBeforeMount(() => {
    fetchGroups()
  })

  // Expects in scope (to add in this script; already bound in the template):
  //   Group: { id: number; name: string; year: number; created_at: string }.
  //   groups: Group[]; loading: boolean; error: string | null.
  //   total, page, pageSize: number; pages: number[]; goTo(page): Promise<void>.
  //   fetchGroups(page?): Promise<void> — GET /api/groups/?page=N; read results and count.
  //   Call fetchGroups on mount; update groups, total, page, loading, and error after requests.

</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Groups</span>
      <h1 class="page-title">Student groups</h1>
    </div>
  </header>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Group list</span>
      <span class="num muted">{{ groups.length }} of {{ total }} groups</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th>Name</th><th class="right">Year</th><th>Created</th></tr></thead>
        <tbody>
          <tr v-for="g in groups" :key="g.id">
            <td class="table__title">{{ g.name }}</td>
            <td class="num right">{{ g.year }}</td>
            <td class="num muted">{{ new Date(g.created_at).toLocaleDateString() }}</td>
          </tr>
          <tr v-if="loading"><td colspan="3" class="table__empty" role="status">Loading groups…</td></tr>
          <tr v-else-if="!error && !groups.length"><td colspan="3" class="table__empty">No groups yet.</td></tr>
          <tr v-else-if="error && !groups.length"><td colspan="3" class="table__empty">Groups could not be loaded.</td></tr>
        </tbody>
      </table>
    </div>
    <div class="table-foot">
      <span class="label label--inline">Rows per page <span class="num">{{ pageSize }}</span></span>
      <nav class="pager" aria-label="Group pagination">
        <button class="btn btn--sm" type="button" :disabled="loading || page === 1" @click="goTo(page - 1)">Previous</button>
        <button v-for="p in pages" :key="p" class="btn btn--sm" :class="{ 'btn--primary': p === page }" type="button" :disabled="loading" :aria-current="p === page ? 'page' : undefined" @click="goTo(p)">{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="loading || page >= pages.length" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

</template>
