<script setup lang="ts">
import BaseModal from '../components/BaseModal.vue'
import {computed, onBeforeMount, ref, watch} from "vue";
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()

const { isTeacher, isSuperuser, userName } = storeToRefs(profileStore)

interface Discipline {
  id: number
  name: string
  teacher_name: string
}

interface Test {
  id: number
  name: string
  description: string | null
  discipline: number
  created_at: string
}

interface TestInput {
  name: string
  description: string
  discipline: number | ''
}

const testToAdd = ref<TestInput>({ name: '', description: '', discipline: '' })
const testToEdit = ref<(TestInput & { id: number }) | null>(null)

const disciplines = ref<Discipline[]>([])
const selectedDisciplineId = ref<number | ''>('')

const tests = ref<Test[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const page = ref(1)
const total = ref(0)
const pageSize = 10

const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

async function fetchDisciplines() {
  loading.value = true
  const all: Discipline[] = []
  for (let page = 1; ; page += 1) {
    const r = await axios.get('/api/disciplines/', { params: { page } })
    all.push(...r.data.results)
    if (!r.data.next) break
  }
  disciplines.value = all
  loading.value = false
}

async function fetchTests() {
  loading.value = true
  const r = await axios.get(`/api/disciplines/${selectedDisciplineId.value}/tests/`, {
    params: { page: page.value },
  })
  tests.value = r.data.results
  total.value = r.data.count
  loading.value = false
}

function onDisciplineChange() {
  if (page.value === 1) {
    fetchTests()
  } else {
    page.value = 1
  }
}

function goTo(requestedPage: number) {
  page.value = requestedPage
}

async function onTestAdd(): Promise<void> {
  const { name, description, discipline } = testToAdd.value
  await axios.post(`/api/disciplines/${discipline}/tests/`, { name, description })
  testToAdd.value = { name: '', description: '', discipline: '' }
  selectedDisciplineId.value = discipline
  onDisciplineChange()
}

function onTestEditClick(row: Test): void {
  testToEdit.value = {
    id: row.id,
    name: row.name,
    description: row.description ?? '',
    discipline: row.discipline,
  }
}

async function onUpdateTest(): Promise<void> {
  if (!testToEdit.value) {
    return
  }
  const { id, name, description, discipline } = testToEdit.value
  await axios.put(`/api/disciplines/${discipline}/tests/${id}/`, { name, description })
  testToEdit.value = null
  await fetchTests()
}

async function onRemoveClick(row: Test): Promise<void> {
  await axios.delete(`/api/disciplines/${row.discipline}/tests/${row.id}/`, {})
  if (page.value > 1 && tests.value.length === 1) {
    goTo(page.value - 1)
  } else {
    await fetchTests()
  }
}

watch(page, fetchTests)
onBeforeMount(fetchDisciplines)
</script>

<template>
  <!-- Template bindings
    Route: /tests. isTeacher and isSuperuser come from the profile store.
    disciplines: { id, name }[]; selectedDisciplineId: number | ''.
    tests: { id, name, description, discipline }[] from the selected discipline.
    loading, error, page and pageCount track the current list request.
    onDisciplineChange() loads the selected discipline's tests from page 1; goTo(page) changes pages.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span v-if="isTeacher || isSuperuser" class="crumbs">Manage / Tests</span>
      <span v-else-if="profileStore.isAuthenticated" class="crumbs"><RouterLink to="/decks">My decks</RouterLink></span>
      <h1 class="page-title">Tests</h1>
      <p v-if="!isTeacher && !isSuperuser" class="section-sub">Study your flashcards, then take a test when you feel ready.</p>
    </div>
  </header>

  <section v-if="isTeacher || isSuperuser" class="card">
    <h2 class="section-title">New test</h2>
    <form class="label" @submit.prevent.stop="onTestAdd">
      <label class="label">Name<input v-model="testToAdd.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="testToAdd.description" class="input" rows="3" required /></label>
      <label class="label">Discipline
        <select v-model="testToAdd.discipline" class="input" required>
          <option disabled value="">Select a discipline</option>
          <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
        </select>
      </label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add test</button>
      </div>
    </form>
  </section>

  <section class="card card--flush" aria-labelledby="available-tests-heading" :aria-busy="loading">
    <div class="table-toolbar">
      <h2 id="available-tests-heading" class="section-title">{{ isTeacher || isSuperuser ? 'Test list' : 'Available tests' }}</h2>
      <label class="label label--inline">
        Discipline
        <select v-model="selectedDisciplineId" class="input" @change="onDisciplineChange">
          <option value="" disabled>Select a discipline</option>
          <option v-for="discipline in disciplines" :key="discipline.id" :value="discipline.id">
            {{ discipline.name }}
          </option>
        </select>
      </label>
    </div>

    <p v-if="loading" class="table__empty" role="status">Loading tests…</p>
    <p v-else-if="error" class="alert alert--error" role="alert">{{ error }}</p>
    <p v-else-if="!disciplines.length" class="table__empty">No disciplines are available.</p>
    <p v-else-if="selectedDisciplineId === ''" class="table__empty">Choose a discipline to see its tests.</p>
    <p v-else-if="!tests.length" class="table__empty">There are no tests for this discipline yet.</p>

    <template v-else>
      <div v-if="isTeacher || isSuperuser" class="table-wrap">
        <table class="table">
          <thead>
            <tr><th>Name</th><th>Discipline</th><th>Created</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>
          </thead>
          <tbody>
            <tr v-for="test in tests" :key="test.id">
              <td><span class="table__title">{{ test.name }}</span><div class="table__desc">{{ test.description }}</div></td>
              <td>{{ disciplines.find(item => item.id === test.discipline)?.name ?? `Discipline #${test.discipline}` }}</td>
              <td class="num muted">{{ new Date(test.created_at).toLocaleDateString() }}</td>
              <td class="table__actions">
                <RouterLink v-if="isSuperuser || disciplines.find(item => item.id === test.discipline)?.teacher_name === userName" :to="`/disciplines/${test.discipline}/tests/${test.id}/questions`" :aria-label="`Manage questions for ${test.name}`" class="btn btn--sm">Manage questions</RouterLink>
                <RouterLink :to="`/disciplines/${test.discipline}/tests/${test.id}/performance`" :aria-label="`View performance for ${test.name}`" class="btn btn--sm">View performance</RouterLink>
                <button class="icon-btn" type="button" :aria-label="`Edit test ${test.id}`" @click="onTestEditClick(test)">
                  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
                </button>
                <button class="icon-btn" type="button" :aria-label="`Delete test ${test.id}`" @click="onRemoveClick(test)">
                  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 2.5h3M4.5 4.5l.7 9h5.6l.7-9" /></svg>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <ul v-else aria-label="Tests in the selected discipline" style="list-style: none; margin: 0; padding: 0">
        <li v-for="test in tests" :key="test.id" class="table-toolbar">
          <div style="flex: 1 1 240px; min-width: 0; overflow-wrap: anywhere">
            <h3 class="section-title">{{ test.name }}</h3>
            <p v-if="test.description" class="section-sub">{{ test.description }}</p>
          </div>
          <RouterLink
            :to="`/disciplines/${test.discipline}/tests/${test.id}`"
            :aria-label="`Open ${test.name}`"
            class="btn btn--primary btn--sm"
          >Open test</RouterLink>
        </li>
      </ul>

      <nav v-if="pageCount > 1" class="table-foot" aria-label="Test pages">
        <span class="num muted">Page {{ page }} of {{ pageCount }}</span>
        <div class="pager">
          <button class="btn btn--sm" type="button" :disabled="page <= 1" @click="goTo(page - 1)">
            Previous
          </button>
          <button class="btn btn--sm" type="button" :disabled="page >= pageCount" @click="goTo(page + 1)">
            Next
          </button>
        </div>
      </nav>
    </template>
  </section>

  <BaseModal v-if="testToEdit && (isTeacher || isSuperuser)" @close="testToEdit = null">
    <template #title>Edit test</template>
    <form id="edit-test-form" class="label" @submit.prevent.stop="onUpdateTest">
      <label class="label">Name<input v-model="testToEdit.name" class="input" type="text" maxlength="100" required></label>
      <label class="label">Description<textarea v-model="testToEdit.description" class="input" rows="3" required /></label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="testToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-test-form">Save changes</button>
    </template>
  </BaseModal>
</template>
