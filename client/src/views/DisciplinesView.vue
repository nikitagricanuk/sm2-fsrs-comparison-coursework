<script setup lang="ts">
// Original markup and script: git commit 8799320, same file path.
// Expects in scope (tutorial CRUD pattern; handlers are for you to implement):
//   DisciplineInput: { name: string; description: string; groups: number[] }.
//   disciplineToAdd: ref<DisciplineInput> — initialize every field used by the inline add form.
//   disciplineToEdit: ref<(DisciplineInput & { id: number }) | null> — initialize to null.
//   onDisciplineAdd(): Promise<void> — await axios.post("/api/disciplines/", payload); await fetchDisciplines().
//   onDisciplineEditClick(row: Discipline): void — copy row using { ...row } into disciplineToEdit.value.
//   onUpdateDiscipline(): Promise<void> — await axios.put("/api/disciplines/{id}/", payload); close edit modal; await fetchDisciplines().
//   onRemoveClick(row: Discipline): Promise<void> — await axios.delete("/api/disciplines/{id}/"); await fetchDisciplines().
//   Replace {id} with the edited/deleted row ID; exclude generated/read-only fields from write payloads.
//   Keep the example pagination pattern: ref(page), computed(pages), watch(page, fetch), onBeforeMount(fetch).
//   Use the current page in GET params; read results/count; set loading inside the fetch function.
//   Custom BaseModal replaces Bootstrap only for presentation; setting the edit ref to null closes it.
//   groups: ref<{ id: number; name: string }[]>; fetchGroups(): Promise<void> — load selector options on mount.
//   Load all group pages for the selector; copy group IDs from row.groups or row.groups_info into edit state.
//   Teacher is assigned by the backend; do not send teacher_name or groups_info.

import BaseModal from '../components/BaseModal.vue'
import {ref, onBeforeMount, onMounted, computed, watch} from 'vue'
  import axios from 'axios'
  import useProfileStore from "@/stores/profileStore.ts";
  import {storeToRefs} from "pinia";

  const profileStore = useProfileStore()
  const { isTeacher, isSuperuser } = storeToRefs(profileStore)

  interface Stats {
    disciplines: number | '—'
    decks: number | '—'
    groups: number | '—'
  }

  interface Filters {
    owner: number | ''
    name: string
    description: string
    teacher: string
    group: number | ''
    createdFrom: string
    createdTo: string
  }

  interface Discipline {
    id: number
    name: string
    description: string
    teacher_name: string
    groups_info: { id: number; name: string }[]
    created_at: string
  }

  interface Group {
    id: number
    name: string
    year: number
    created_at: string
  }

  const disciplines = ref<Discipline[]>([])
  const groups = ref<Group[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const total = ref(0)
  const page = ref(1)
  const pageSize = 10

  const stats = ref<Stats>({
    disciplines: '—',
    decks: '—',
    groups: '—',
  })

  const filters = ref<Filters>({
    owner: '',
    name: '',
    description: '',
    teacher: '',
    group: '',
    createdFrom: '',
    createdTo: '',
  })

  const emptyFilters = { ...filters.value }
  const appliedFilters = ref({ ...emptyFilters })

  function applyFilters() {
    appliedFilters.value = { ...filters.value }

    if (page.value === 1) {
      fetchDisciplines()
    } else {
      page.value = 1 // The existing watcher calls fetchDisciplines()
    }
  }

  function clearFilters() {
    filters.value = { ...emptyFilters }
    applyFilters()
  }

  async function fetchDisciplines() {
    loading.value = true

    const r = await axios.get('/api/disciplines/', {
      params: {
        page: page.value,
        owner: appliedFilters.value.owner || undefined,
        name: appliedFilters.value.name.trim() || undefined,
        description: appliedFilters.value.description.trim() || undefined,
        teacher: appliedFilters.value.teacher.trim() || undefined,
        group: appliedFilters.value.group || undefined,
        createdFrom: appliedFilters.value.createdFrom || undefined,
        createdTo: appliedFilters.value.createdTo || undefined,
      },
    })

    disciplines.value = r.data.results
    total.value = r.data.count

    loading.value = false
  }

  async function fetchGroups() {
    loading.value = true
    const r = await axios.get('/api/groups/', {
      params: {
        page: page.value,
      }
    })
    groups.value = r.data.results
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
    fetchGroups()
  })

  interface DisciplineInput {
    name: string,
    description: string,
    groups: number[]
  }

  const disciplineToAdd = ref<DisciplineInput>({
    name: '',
    description: '',
    groups: []
  })

  const disciplineToEdit = ref<(DisciplineInput & { id: number }) | null>(null)

  async function onDisciplineAdd(): Promise<void> {
    await axios.post('/api/disciplines/', disciplineToAdd.value)
    disciplineToAdd.value = { name: '', description: '', groups: [] }
    await fetchDisciplines()
  }

  function onDisciplineEditClick(row: Discipline): void {
    disciplineToEdit.value = {
      id: row.id,
      name: row.name,
      description: row.description,
      groups: row.groups_info.map(group => group.id)
    }
  }

  async function onUpdateDiscipline(): Promise<void> {
    if (!disciplineToEdit.value) { return }
    await axios.put(`/api/disciplines/${disciplineToEdit.value.id}/`, disciplineToEdit.value)
    disciplineToEdit.value = null
    await fetchDisciplines()
  }

  async function onRemoveClick(row: Discipline): Promise<void> {
    await axios.delete(`/api/disciplines/${row.id}/`, {})
    if (page.value > 1 && disciplines.value.length === 1) {
      goTo(page.value - 1)
    } else {
      await fetchDisciplines()
    }
  }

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
    stats: { disciplines, decks, groups } from backend aggregate actions, across all matching rows before pagination.
    filters: { owner, name, description, teacher, group, createdFrom, createdTo }; empty string means no filter.
    isTeacher, isSuperuser: boolean; owners: { id, username }[] for the owner selector.
    applyFilters(), clearFilters(): update API query params and reset to page 1 using the existing Axios/watch pattern.
    Backend: enforce creator ownership, permit superuser cross-user access, and apply filters before pagination/aggregation.
    Dates/ranges and JSON/image-presence filters require backend support. Do not filter only the current page.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Disciplines</span>
      <h1 class="page-title">Disciplines</h1>
    </div>
  </header>

  <section class="stats-grid" aria-label="Statistics">
    <div class="stat">
      <span class="stat__label">Disciplines</span>
      <span class="stat__value">{{ stats.disciplines }}</span>
      <span class="stat__sub">COUNT(discipline)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Decks</span>
      <span class="stat__value">{{ stats.decks }}</span>
      <span class="stat__sub">across disciplines</span>
    </div>
    <div class="stat">
      <span class="stat__label">Groups enrolled</span>
      <span class="stat__value">{{ stats.groups }}</span>
      <span class="stat__sub">distinct groups</span>
    </div>
  </section>


  <section v-if="isTeacher || isSuperuser" class="card">
    <h2 class="section-title">New discipline</h2>
    <form class="label" @submit.prevent.stop="onDisciplineAdd">
      <label class="label">Name<input v-model="disciplineToAdd.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="disciplineToAdd.description" class="input" rows="3" /></label>
      <label class="label">Groups
        <select v-model="disciplineToAdd.groups" class="input" multiple style="height: 120px; padding: 6px">
          <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
        </select>
        <span class="hint">Hold Ctrl/Cmd to pick several.</span>
      </label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add discipline</button>
      </div>
    </form>
  </section>
  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar"><span class="muted">Discipline list</span><span class="num muted">{{ disciplines.length }} of {{ total }} disciplines</span></div>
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
        <thead><tr><th>Name</th><th>Teacher</th><th>Groups</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>  <tr class="filter-row">
            <td><div class="filter-fields"><input v-model="filters.name" class="field" type="search" placeholder="Name contains…" aria-label="Filter discipline name"><input v-model="filters.description" class="field" type="search" placeholder="Description contains…" aria-label="Filter discipline description"></div></td>
            <td><input v-model="filters.teacher" class="field" type="search" placeholder="Contains…" aria-label="Filter teacher name"></td>
            <td><select v-model="filters.group" class="field" aria-label="Filter group"><option value="">Any group</option><option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option></select></td>
            <td><div class="filter-fields"><input v-model="filters.createdFrom" class="field" type="date" placeholder="" aria-label="Created on or after"><input v-model="filters.createdTo" class="field" type="date" placeholder="" aria-label="Created on or before"></div></td>
            <td></td>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in disciplines" :key="d.id">
            <td><span class="table__title">{{ d.name }}</span><div class="table__desc">{{ d.description }}</div></td>
            <td>{{ d.teacher_name }}</td>
            <td><div class="chips"><span v-for="g in d.groups_info" :key="g.id" class="chip">{{ g.name }}</span></div></td>
            <td class="num muted">{{ new Date(d.created_at).toLocaleDateString() }}</td>

            <td class="table__actions">
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Edit discipline ${d.id}`" @click="onDisciplineEditClick(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button v-if="isTeacher || isSuperuser" class="icon-btn" type="button" :aria-label="`Delete discipline ${d.id}`" @click="onRemoveClick(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="loading"><td colspan="5" class="table__empty" role="status">Loading disciplines…</td></tr>
          <tr v-else-if="!error && !disciplines.length"><td colspan="5" class="table__empty">No disciplines yet.</td></tr>
          <tr v-else-if="error"><td colspan="5" class="table__empty">Disciplines could not be loaded.</td></tr>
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

  <BaseModal v-if="disciplineToEdit && (isTeacher || isSuperuser)" @close="disciplineToEdit = null">
    <template #title>Edit discipline</template>
    <form id="edit-discipline-form" class="label" @submit.prevent.stop="onUpdateDiscipline">
      <label class="label">Name<input v-model="disciplineToEdit.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="disciplineToEdit.description" class="input" rows="3" /></label>
      <label class="label">Groups
        <select v-model="disciplineToEdit.groups" class="input" multiple style="height: 120px; padding: 6px">
          <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
        </select>
        <span class="hint">Hold Ctrl/Cmd to pick several.</span>
      </label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="disciplineToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-discipline-form">Save changes</button>
    </template>
  </BaseModal>
</template>
