<script setup lang="ts">
import BaseModal from '../components/BaseModal.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import StatTile from '../components/StatTile.vue'

// Expects in scope:
//   groups: { id, name, year, students_count, sm2_count, fsrs_count, created_at }[]
//   stats: { groups, students, sm2, fsrs }
//   filters: { name, year }   (v-model)
//   form: { id?, name, year } | null ; openCreate() ; openEdit(g) ; save() ; closeForm()
//   toDelete: group | null ; askDelete(g) ; confirmDelete() ; cancelDelete()
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Groups</span>
      <h1 class="page-title">Student groups</h1>
    </div>
    <div class="page-header__actions">
      <button class="btn btn--primary" type="button" @click="openCreate">New group</button>
    </div>
  </header>

  <section class="stats-grid">
    <StatTile><template #label>Groups</template>{{ stats.groups }}</StatTile>
    <StatTile><template #label>Students</template>{{ stats.students }}</StatTile>
    <StatTile><template #label>On SM-2</template><span class="text-sm2">{{ stats.sm2 }}</span></StatTile>
    <StatTile><template #label>On FSRS</template><span class="text-fsrs">{{ stats.fsrs }}</span></StatTile>
  </section>

  <section class="card card--flush">
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Name</th><th class="right">Year</th><th class="right">Students</th>
            <th class="right text-sm2">SM-2</th><th class="right text-fsrs">FSRS</th><th>Created</th>
            <th class="table__actions"><span class="sr-only">Actions</span></th>
          </tr>
          <tr class="filter-row">
            <td><input v-model="filters.name" class="field" type="search" placeholder="Contains…" aria-label="Filter by name"></td>
            <td><input v-model="filters.year" class="field right" type="number" placeholder="Year" aria-label="Filter by year"></td>
            <td /><td /><td /><td /><td />
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in groups" :key="g.id">
            <td class="table__title">{{ g.name }}</td>
            <td class="num right">{{ g.year }}</td>
            <td class="num right">{{ g.students_count }}</td>
            <td class="num right text-sm2">{{ g.sm2_count }}</td>
            <td class="num right text-fsrs">{{ g.fsrs_count }}</td>
            <td class="num muted">{{ g.created_at }}</td>
            <td class="table__actions">
              <button class="icon-btn" type="button" aria-label="Edit group" @click="openEdit(g)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" aria-label="Delete group" @click="askDelete(g)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="!groups.length"><td colspan="7" class="table__empty">No groups yet.</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <BaseModal v-if="form" @close="closeForm">
    <template #title>{{ form.id ? 'Edit group' : 'New group' }}</template>
    <label class="label">Name<input v-model="form.name" class="input" type="text" maxlength="100" required></label>
    <label class="label">Year<input v-model="form.year" class="input" type="number" min="2000" max="2100" required></label>
    <template #footer>
      <button class="btn" type="button" @click="closeForm">Cancel</button>
      <button class="btn btn--primary" type="button" @click="save">Save</button>
    </template>
  </BaseModal>

  <ConfirmDialog v-if="toDelete" @cancel="cancelDelete" @confirm="confirmDelete">
    <template #title>Delete “{{ toDelete.name }}”?</template>
    Students stay, but lose this group and its assigned decks.
  </ConfirmDialog>
</template>
