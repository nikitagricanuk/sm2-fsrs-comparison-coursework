<script setup lang="ts">
import { computed, onBeforeMount, ref } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const disciplineId = computed(() => Number(route.params.disciplineId))
const testId = computed(() => Number(route.params.testId))

interface Test {
  id: number
  name: string
  description: string | null
  discipline: number
}

interface Deck {
  id: number
  title: string
}

interface Question {
  id: number
  question_text: string
  options: { value: number; label: string }[]
}

interface Result {
  score: number
  total: number
  percentage: number
}

const test = ref<Test | null>(null)
const disciplineName = ref('')
const studyDecks = ref<Deck[]>([])
const loading = ref(false)
const error = ref<string | null>(null)

const questions = ref<Question[] | null>(null)
const starting = ref(false)
const startError = ref<string | null>(null)
const selectedAnswers = ref<Record<number, number>>({})
const answeredCount = computed(() => Object.keys(selectedAnswers.value).length)
const submitting = ref(false)
const submitError = ref<string | null>(null)
const result = ref<Result | null>(null)

async function fetchTest() {
  loading.value = true
  const testResponse = await axios.get(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/`)
  const disciplineResponse = await axios.get(`/api/disciplines/${disciplineId.value}/`)
  const decksResponse = await axios.get(`/api/disciplines/${disciplineId.value}/decks/`)
  test.value = testResponse.data
  disciplineName.value = disciplineResponse.data.name
  studyDecks.value = decksResponse.data.results
  loading.value = false
}

async function startAttempt() {
  starting.value = true
  const r = await axios.get(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/get-questions/`)
  questions.value = r.data.questions
  starting.value = false
}

function cancelAttempt() {
  questions.value = null
  selectedAnswers.value = {}
}

async function submitAttempt() {
  submitting.value = true
  const answers = Object.entries(selectedAnswers.value).map(([questionId, selectedOption]) => ({
    question_id: Number(questionId),
    selected_option: selectedOption,
  }))
  const r = await axios.post(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/submit/`, { answers })
  result.value = r.data
  submitting.value = false
}

onBeforeMount(fetchTest)
</script>

<template>
  <!-- Template bindings
    Route: /disciplines/:disciplineId/tests/:testId.
    test: { id, name, description, discipline } | null; disciplineName: string.
    studyDecks: { id, title }[] for this discipline; loading and error cover initial page data.
    questions: { id, question_text, options: { value: number | string, label: string }[] }[] | null.
    Keep questions null until startAttempt() loads get-questions; normalize option values for submit.
    starting and startError track that request. cancelAttempt() clears questions and answer state.
    selectedAnswers: record of question ID to option value; answeredCount counts selected questions.
    submitAttempt() sends { answers: [{ question_id, selected_option }] }; submitting and submitError track it.
    result: { score, total, percentage } | null, set from the submission response. percentage is 0–100.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/tests">Tests</RouterLink><template v-if="disciplineName"> / {{ disciplineName }}</template></span>
      <h1 class="page-title">{{ test?.name ?? 'Test' }}</h1>
    </div>
  </header>

  <p v-if="loading" class="card muted" role="status">Loading test…</p>
  <p v-else-if="error" class="alert alert--error" role="alert">{{ error }}</p>
  <p v-else-if="!test" class="card muted">This test is unavailable.</p>

  <section v-else-if="result" class="card" aria-labelledby="test-result-heading">
    <h2 id="test-result-heading" class="section-title">Your result</h2>
    <div class="stats-grid" role="status">
      <div class="stat">
        <span class="stat__label">Score</span>
        <strong class="stat__value">{{ result.percentage.toLocaleString(undefined, { maximumFractionDigits: 1 }) }}%</strong>
      </div>
      <div class="stat">
        <span class="stat__label">Correct answers</span>
        <strong class="stat__value">{{ result.score }} / {{ result.total }}</strong>
      </div>
    </div>
    <div class="page-header__actions">
      <RouterLink to="/tests" class="btn btn--primary">Back to tests</RouterLink>
    </div>
  </section>

  <template v-else-if="questions === null">
    <section class="card" aria-labelledby="test-prep-heading">
      <h2 id="test-prep-heading" class="section-title">Prepare with flashcards</h2>
      <p v-if="test.description" style="overflow-wrap: anywhere; white-space: pre-wrap">{{ test.description }}</p>
      <ul v-if="studyDecks.length" class="page-header__actions" style="list-style: none; margin: 0; padding: 0">
        <li v-for="deck in studyDecks" :key="deck.id">
          <RouterLink :to="`/study/${deck.id}`" :aria-label="`Study ${deck.title}`" class="btn">
            {{ deck.title }}
          </RouterLink>
        </li>
      </ul>
      <p v-else class="muted">There are no flashcard decks for this discipline yet.</p>
    </section>

    <section class="card" aria-labelledby="test-start-heading">
      <h2 id="test-start-heading" class="section-title">Ready to take the test?</h2>
      <p v-if="startError" class="alert alert--error" role="alert">{{ startError }}</p>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="button" :disabled="starting" @click="startAttempt">
          {{ starting ? 'Loading questions…' : 'Start test' }}
        </button>
      </div>
    </section>
  </template>

  <section v-else-if="!questions.length" class="card">
    <p class="muted">This test has no questions yet.</p>
    <div><button class="btn" type="button" @click="cancelAttempt">Back to preparation</button></div>
  </section>

  <form v-else class="label" style="gap: 16px" aria-labelledby="test-questions-heading"
        :aria-busy="submitting" @submit.prevent="submitAttempt">
    <div class="page-header">
      <h2 id="test-questions-heading" class="section-title">Questions</h2>
      <p class="num muted" role="status">{{ answeredCount }} of {{ questions.length }} answered</p>
    </div>

    <fieldset v-for="(question, index) in questions" :key="question.id" class="card"
              style="margin: 0; overflow-wrap: anywhere" :disabled="submitting">
      <legend class="section-title">Question {{ index + 1 }}</legend>
      <p :id="`test-question-${question.id}`" style="white-space: pre-wrap">{{ question.question_text }}</p>
      <label v-for="option in question.options" :key="option.value" class="label label--inline">
        <input v-model="selectedAnswers[question.id]" type="radio" :name="`question-${question.id}`"
               :value="option.value" :aria-describedby="`test-question-${question.id}`" required>
        {{ option.label }}
      </label>
    </fieldset>

    <p v-if="submitError" class="alert alert--error" role="alert">{{ submitError }}</p>
    <div class="page-header__actions">
      <button class="btn btn--primary" type="submit" :disabled="submitting">
        {{ submitting ? 'Submitting…' : 'Submit test' }}
      </button>
      <button class="btn" type="button" :disabled="submitting" @click="cancelAttempt">Cancel attempt</button>
    </div>
  </form>
</template>
