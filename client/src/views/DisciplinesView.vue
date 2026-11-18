<script setup lang="ts">
import { ref, computed, onBeforeMount } from 'vue'
import axios from 'axios'
import BaseModal from '../components/BaseModal.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import StatTile from '../components/StatTile.vue'

const disciplines = ref<any[]>([])
const groups = ref<any[]>([])
const filters = ref({ name: '', teacher: '', group: '' })
const form = ref<any>(null)       // null = modal closed
const toDelete = ref<any>(null)

async function fetchDisciplines() {
  const r = await axios.get('/api/disciplines/')
  disciplines.value = r.data.results
}

async function fetchGroups() {
  const r = await axios.get('/api/groups/')
  groups.value = r.data.results
}

onBeforeMount(() => {
  fetchDisciplines()
  fetchGroups()
})

const stats = computed(() => ({
  disciplines: disciplines.value.length,
  decks: disciplines.value.reduce((sum, d) => sum + d.decks_count, 0),
  groups: groups.value.length,
}))

function openCreate() {
  form.value = { name: '', description: '', groups: [] }
}

function openEdit(d: any) {
  form.value = { id: d.id, name: d.name, description: d.description, groups: [...d.groups] }
}

function closeForm() {
  form.value = null
}

async function save() {
  if (form.value.id) {
    await axios.put(`/api/disciplines/${form.value.id}/`, form.value)
  } else {
    await axios.post('/api/disciplines/', form.value)
  }
  form.value = null
  await fetchDisciplines()
}

function askDelete(d: any) {
  toDelete.value = d
}

function cancelDelete() {
  toDelete.value = null
}

async function confirmDelete() {
  await axios.delete(`/api/disciplines/${toDelete.value.id}/`)
  toDelete.value = null
  await fetchDisciplines()
}
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Disciplines</span>
      <h1 class="page-title">Disciplines</h1>
    </div>
    <div class="page-header__actions">
      <button class="btn btn--primary" type="button" @click="openCreate">New discipline</button>
    </div>
  </header>

  <section class="stats-grid">
    <StatTile><template #label>Disciplines</template>{{ stats.disciplines }}</StatTile>
    <StatTile><template #label>Decks</template>{{ stats.decks }}</StatTile>
    <StatTile><template #label>Groups enrolled</template>{{ stats.groups }}</StatTile>
  </section>

  <section class="card card--flush">
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Name</th><th>Teacher</th><th>Groups</th><th class="right">Decks</th><th>Created</th>
            <th class="table__actions"><span class="sr-only">Actions</span></th>
          </tr>
          <tr class="filter-row">
            <td><input v-model="filters.name" class="field" type="search" placeholder="Contains…" aria-label="Filter by name"></td>
            <td><input v-model="filters.teacher" class="field" type="search" placeholder="Contains…" aria-label="Filter by teacher"></td>
            <td>
              <select v-model="filters.group" class="field" aria-label="Filter by group">
                <option value="">Any</option>
                <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
              </select>
            </td>
            <td /><td /><td />
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in disciplines" :key="d.id">
            <td>
              <span class="table__title">{{ d.name }}</span>
              <div class="table__desc">{{ d.description }}</div>
            </td>
            <td>{{ d.teacher_name }}</td>
            <td><div class="chips"><span v-for="g in d.groups" :key="g.id" class="chip" style="font-size: 12px; padding: 2px 8px">{{ g.name }}</span></div></td>
            <td class="num right">{{ d.decks_count }}</td>
            <td class="num muted">{{ d.created_at }}</td>
            <td class="table__actions">
              <button class="icon-btn" type="button" aria-label="Edit discipline" @click="openEdit(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" aria-label="Delete discipline" @click="askDelete(d)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="!disciplines.length"><td colspan="6" class="table__empty">No disciplines yet.</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <BaseModal v-if="form" @close="closeForm">
    <template #title>{{ form.id ? 'Edit discipline' : 'New discipline' }}</template>
    <label class="label">Name<input v-model="form.name" class="input" type="text" maxlength="100" required></label>
    <label class="label">Description<textarea v-model="form.description" class="input" rows="3" /></label>
    <label class="label">
      Groups
      <select v-model="form.groups" class="input" multiple style="height: 120px; padding: 6px">
        <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
      </select>
      <span class="hint">Hold Ctrl/Cmd to pick several</span>
    </label>
    <template #footer>
      <button class="btn" type="button" @click="closeForm">Cancel</button>
      <button class="btn btn--primary" type="button" @click="save">Save</button>
    </template>
  </BaseModal>

  <ConfirmDialog v-if="toDelete" @cancel="cancelDelete" @confirm="confirmDelete">
    <template #title>Delete “{{ toDelete.name }}”?</template>
    All {{ toDelete.decks_count }} decks in this discipline and their cards will be removed.
  </ConfirmDialog>
</template>
