<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (tutorial CRUD pattern; handlers are for you to implement):
//   GroupInput: { name: string; year: number }.
//   groupToAdd: ref<GroupInput> — initialize every field used by the inline add form.
//   groupToEdit: ref<(GroupInput & { id: number }) | null> — initialize to null.
//   onGroupAdd(): Promise<void> — await axios.post("/api/groups/", payload); await fetchGroups().
//   onGroupEditClick(row: Group): void — copy row using { ...row } into groupToEdit.value.
//   onUpdateGroup(): Promise<void> — await axios.put("/api/groups/{id}/", payload); close edit modal; await fetchGroups().
//   onRemoveClick(row: Group): Promise<void> — await axios.delete("/api/groups/{id}/"); await fetchGroups().
//   Replace {id} with the edited/deleted row ID; exclude generated/read-only fields from write payloads.
//   Keep the example pagination pattern: ref(page), computed(pages), watch(page, fetch), onBeforeMount(fetch).
//   Use the current page in GET params; read results/count; set loading inside the fetch function.
//   Custom BaseModal replaces Bootstrap only for presentation; setting the edit ref to null closes it.

import BaseModal from '../components/BaseModal.vue'
import {computed, onBeforeMount, onMounted, ref, watch} from "vue";
  import axios from "axios";
  import useProfileStore from "@/stores/profileStore.ts";
  import {storeToRefs} from "pinia";

  const profileStore = useProfileStore()
  const { isTeacher, isSuperuser } = storeToRefs(profileStore)

  interface Stats {
    groups: number | '—'
    minYear: number | '—'
    maxYear: number | '—'
    avgYear: number | '—'
  }

  interface Filters {
    owner: number | ''
    name: string
    year: number | ''
    createdFrom: string
    createdTo: string
  }

  interface Group {
    id: number
    name: string
    year: number
    created_at: string
  }

  interface GroupInput {
    name: string
    year: number | ''
  }

  const groupToAdd = ref<GroupInput>({ name: '', year: '' })
  const groupToEdit = ref<(GroupInput & { id: number }) | null>(null)

  const groups = ref<Group[]>([])

  const loading = ref(false)
  const error = ref<string | null>(null)

  const total = ref(0)
  const page = ref(1)
  const pageSize = 10

  const stats = ref<Stats>({
    groups: '—',
    minYear: '—',
    maxYear: '—',
    avgYear: '—',
  })

  const filters = ref<Filters>({
    owner: '',
    name: '',
    year: '',
    createdFrom: '',
    createdTo: '',
  })

  const emptyFilters = { ...filters.value }
  const appliedFilters = ref({ ...emptyFilters })

  function applyFilters() {
    appliedFilters.value = { ...filters.value }

    if (page.value === 1) {
      fetchGroups()
    } else {
      page.value = 1 // The existing watcher calls fetchGroups()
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

  async function fetchGroups() {
    loading.value = true

    const r = await axios.get('/api/groups/', {
      params: {
        page: page.value,
        owner: appliedFilters.value.owner || undefined,
        name: appliedFilters.value.name.trim() || undefined,
        year: appliedFilters.value.year.toString() || undefined,
        createdFrom: appliedFilters.value.createdFrom || undefined,
        createdTo: appliedFilters.value.createdTo || undefined,
      },
    })

    groups.value = r.data.results
    total.value = r.data.count

    loading.value = false
  }

  watch(page, () => {
    fetchGroups()
  })

  async function onGroupAdd(): Promise<void> {
    await axios.post('/api/groups/', groupToAdd.value)
    groupToAdd.value = { name: '', year: '' }
    await fetchGroups()
  }

  function onGroupEditClick(row: Group): void {
    groupToEdit.value = {
      id: row.id,
      name: row.name,
      year: row.year,
    }
  }

  async function onUpdateGroup(): Promise<void> {
    if (!groupToEdit.value) {
      return
    }
    await axios.put(`/api/groups/${groupToEdit.value.id}/`, groupToEdit.value)
    groupToEdit.value = null
    await fetchGroups()
  }

  async function onRemoveClick(row: Group): Promise<void> {
    await axios.delete(`/api/groups/${row.id}/`, {})
    if (page.value > 1 && groups.value.length === 1) {
      goTo(page.value - 1)
    } else {
      await fetchGroups()
    }
  }

  onBeforeMount(() => {
    fetchGroups()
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
    stats: { groups, minYear, maxYear, avgYear } from backend aggregate actions, across all matching rows before pagination.
    filters: { owner, name, year, createdFrom, createdTo }; empty string means no filter.
    isTeacher, isSuperuser: boolean; owners: { id, username }[] for the owner selector.
    applyFilters(), clearFilters(): update API query params and reset to page 1 using the existing Axios/watch pattern.
    Backend: enforce creator ownership, permit superuser cross-user access, and apply filters before pagination/aggregation.
    Dates/ranges and JSON/image-presence filters require backend support. Do not filter only the current page.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Groups</span>
      <h1 class="page-title">Student groups</h1>
    </div>
  </header>

  <section class="stats-grid" aria-label="Statistics">
    <div class="stat">
      <span class="stat__label">Groups</span>
      <span class="stat__value">{{ stats.groups }}</span>
      <span class="stat__sub">COUNT(group)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Earliest year</span>
      <span class="stat__value">{{ stats.minYear }}</span>
      <span class="stat__sub">MIN(year)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Latest year</span>
      <span class="stat__value">{{ stats.maxYear }}</span>
      <span class="stat__sub">MAX(year)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Average year</span>
      <span class="stat__value">{{ stats.avgYear }}</span>
      <span class="stat__sub">AVG(year)</span>
    </div>
  </section>


  <section v-if="isTeacher || isSuperuser" class="card">
    <h2 class="section-title">New group</h2>
    <form class="label" @submit.prevent.stop="onGroupAdd">
      <label class="label">Name<input v-model="groupToAdd.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Year<input v-model.number="groupToAdd.year" class="input" type="number" min="-32768" max="32767" step="1" required></label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add group</button>
      </div>
    </form>
  </section>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Group list</span>
      <span class="num muted">{{ groups.length }} of {{ total }} groups</span>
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
        <thead><tr><th>Name</th><th class="right">Year</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>  <tr class="filter-row">
            <td><input v-model="filters.name" class="field" type="search" placeholder="Contains…" aria-label="Filter group name"></td>
            <td><input v-model="filters.year" class="field" type="number" placeholder="Year" aria-label="Filter year"></td>
            <td><div class="filter-fields"><input v-model="filters.createdFrom" class="field" type="date" placeholder="" aria-label="Created on or after"><input v-model="filters.createdTo" class="field" type="date" placeholder="" aria-label="Created on or before"></div></td>
            <td></td>
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in groups" :key="g.id">
            <td class="table__title">{{ g.name }}</td>
            <td class="num right">{{ g.year }}</td>
            <td class="num muted">{{ new Date(g.created_at).toLocaleDateString() }}</td>

            <td class="table__actions">
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Edit group ${g.id}`" @click="onGroupEditClick(g)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Delete group ${g.id}`" @click="onRemoveClick(g)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="loading"><td colspan="4" class="table__empty" role="status">Loading groups…</td></tr>
          <tr v-else-if="!error && !groups.length"><td colspan="4" class="table__empty">No groups yet.</td></tr>
          <tr v-else-if="error && !groups.length"><td colspan="4" class="table__empty">Groups could not be loaded.</td></tr>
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

  <BaseModal v-if="groupToEdit && (isTeacher || isSuperuser)" @close="groupToEdit = null">
    <template #title>Edit group</template>
    <form id="edit-group-form" class="label" @submit.prevent.stop="onUpdateGroup">
      <label class="label">Name<input v-model="groupToEdit.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Year<input v-model.number="groupToEdit.year" class="input" type="number" min="-32768" max="32767" step="1" required></label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="groupToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-group-form">Save changes</button>
    </template>
  </BaseModal>
</template>
