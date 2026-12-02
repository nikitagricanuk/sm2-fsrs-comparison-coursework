<script setup lang="ts">
import { computed, onBeforeMount, ref } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()
const { isTeacher, isSuperuser } = storeToRefs(profileStore)

const route = useRoute()
const disciplineId = computed(() => Number(route.params.disciplineId))
const testId = computed(() => Number(route.params.testId))

interface Attempt {
  id: number
  studentName: string
  groupName?: string
  submitted_at: string
  correct_count: number
  question_count: number
  passed?: boolean | null
  flashcardStats: { cardsReviewed: number; reviewCount: number } | null
}

const test = ref<{ name: string } | null>(null)
const disciplineName = ref('')
const attempts = ref<Attempt[]>([])
const loading = ref(false)
const error = ref<string | null>(null)

async function fetchPerformance() {
  loading.value = true
  const reportResponse = await axios.get(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/performance/`)
  const disciplineResponse = await axios.get(`/api/disciplines/${disciplineId.value}/`)
  test.value = reportResponse.data.test
  attempts.value = reportResponse.data.attempts
  disciplineName.value = disciplineResponse.data.name
  loading.value = false
}

onBeforeMount(async () => {
  await profileStore.fetchMe()
  if (isTeacher.value || isSuperuser.value) await fetchPerformance()
})
</script>

<template>
  <!-- Template bindings
    Route: /disciplines/:disciplineId/tests/:testId/performance.
    isTeacher and isSuperuser come from the profile store; test: { name } | null; disciplineName: string.
    loading and error track the report request. attempts contains one row per submitted attempt:
    { id, studentName, groupName?, submitted_at, correct_count, question_count, passed?, flashcardStats }.
    flashcardStats: { cardsReviewed, reviewCount } | null. Aggregate the student's distinct cards and review
    events in this test's discipline up to submission. Use null for unavailable stats and zero for no activity.
    passed is optional until a pass/fail outcome is available.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/tests">Tests</RouterLink><template v-if="disciplineName"> / {{ disciplineName }}</template></span>
      <h1 class="page-title">Test performance</h1>
      <p v-if="(isTeacher || isSuperuser) && test" class="section-sub">{{ test.name }}</p>
    </div>
  </header>

  <p v-if="!isTeacher && !isSuperuser" class="card muted">This view is available to teachers.</p>
  <p v-else-if="loading" class="card muted" role="status">Loading test performance…</p>
  <p v-else-if="error" class="alert alert--error" role="alert">{{ error }}</p>
  <p v-else-if="!test" class="card muted">This test is unavailable.</p>

  <section v-else class="card card--flush" aria-labelledby="attempts-heading">
    <div class="card__head">
      <div>
        <h2 id="attempts-heading" class="section-title">Student attempts</h2>
        <p v-if="attempts.length" id="attempts-caption" class="section-sub">
          Flashcard activity covers this discipline up to each attempt’s submission.
        </p>
      </div>
    </div>

    <p v-if="!attempts.length" class="table__empty">No students have submitted this test yet.</p>

    <div v-else class="table-wrap" role="region" aria-labelledby="attempts-heading" tabindex="0">
      <table class="table" aria-describedby="attempts-caption">
        <thead>
          <tr>
            <th scope="col">Student</th>
            <th scope="col">Submitted</th>
            <th scope="col">Test score</th>
            <th scope="col">Cards reviewed</th>
            <th scope="col">Total reviews</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="attempt in attempts" :key="attempt.id">
            <td>
              <span class="table__title">{{ attempt.studentName }}</span>
              <p v-if="attempt.groupName" class="table__desc">{{ attempt.groupName }}</p>
            </td>
            <td>
              <time class="num" :datetime="attempt.submitted_at">{{ new Date(attempt.submitted_at).toLocaleString() }}</time>
            </td>
            <td>
              <span class="num">{{ attempt.correct_count }} / {{ attempt.question_count }}</span>
              <p v-if="attempt.passed != null" class="table__desc">
                <span class="pill" :class="attempt.passed ? 'pill--review' : 'pill--relearning'">
                  {{ attempt.passed ? 'Passed' : 'Did not pass' }}
                </span>
              </p>
            </td>
            <template v-if="attempt.flashcardStats">
              <td class="num">{{ attempt.flashcardStats.cardsReviewed }}</td>
              <td class="num">{{ attempt.flashcardStats.reviewCount }}</td>
            </template>
            <td v-else colspan="2" class="muted">Flashcard data unavailable</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
