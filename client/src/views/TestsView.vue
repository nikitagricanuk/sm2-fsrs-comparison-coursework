<script setup lang="ts">
import {computed, onBeforeMount, ref, watch} from "vue";
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()

const { isTeacher, isSuperuser } = storeToRefs(profileStore)

interface Discipline {
  id: number
  name: string
}

interface Test {
  id: number
  name: string
  description: string | null
  discipline: number
  created_at: string
}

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
  const r = await axios.get('/api/disciplines/')
  disciplines.value = r.data.results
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
      <span class="crumbs"><RouterLink to="/">Home</RouterLink></span>
      <h1 class="page-title">Tests</h1>
      <p class="section-sub">
        {{ isTeacher || isSuperuser
          ? 'Review student results and flashcard activity by discipline.'
          : 'Study your flashcards, then take a test when you feel ready.' }}
      </p>
    </div>
  </header>

  <section class="card card--flush" aria-labelledby="available-tests-heading" :aria-busy="loading">
    <div class="table-toolbar">
      <h2 id="available-tests-heading" class="section-title">Available tests</h2>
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
      <ul aria-label="Tests in the selected discipline" style="list-style: none; margin: 0; padding: 0">
        <li v-for="test in tests" :key="test.id" class="table-toolbar">
          <div style="flex: 1 1 240px; min-width: 0; overflow-wrap: anywhere">
            <h3 class="section-title">{{ test.name }}</h3>
            <p v-if="test.description" class="section-sub">{{ test.description }}</p>
          </div>
          <RouterLink
            v-if="isTeacher || isSuperuser"
            :to="`/disciplines/${test.discipline}/tests/${test.id}/performance`"
            :aria-label="`View performance for ${test.name}`"
            class="btn btn--sm"
          >View performance</RouterLink>
          <RouterLink
            v-else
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
</template>
