<script setup lang="ts">
import BaseModal from '../components/BaseModal.vue'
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

interface Question {
  id: number
  question_text: string
  options: { id: number; label: string; is_correct: boolean }[]
}

interface QuestionInput {
  question_text: string
  options: { id?: number; label: string; is_correct: boolean }[]
  correctOption: number | null
}

const test = ref<{ name: string } | null>(null)
const questions = ref<Question[]>([])
const loading = ref(false)
const questionToAdd = ref<QuestionInput>({
  question_text: '',
  options: [{ label: '', is_correct: false }, { label: '', is_correct: false }],
  correctOption: null,
})
const questionToEdit = ref<(QuestionInput & { id: number }) | null>(null)

async function fetchQuestions() {
  loading.value = true
  const r = await axios.get(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/questions/`)
  questions.value = r.data
  loading.value = false
}

async function onQuestionAdd(): Promise<void> {
  const question = questionToAdd.value
  await axios.post(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/questions/`, {
    question_text: question.question_text,
    options: question.options,
  })
  questionToAdd.value = {
    question_text: '',
    options: [{ label: '', is_correct: false }, { label: '', is_correct: false }],
    correctOption: null,
  }
  await fetchQuestions()
}

function onQuestionEditClick(row: Question): void {
  const correctOption = row.options.findIndex(option => option.is_correct)
  questionToEdit.value = {
    id: row.id,
    question_text: row.question_text,
    options: row.options.map(option => ({ ...option })),
    correctOption: correctOption === -1 ? null : correctOption,
  }
}

function removeOption(question: QuestionInput, index: number) {
  question.options.splice(index, 1)
  if (question.correctOption === index) {
    question.correctOption = null
  } else if (question.correctOption !== null && question.correctOption > index) {
    question.correctOption--
  }
}

function onCorrectOptionChange(question: QuestionInput) {
  question.options.forEach((option, index) => {
    option.is_correct = index === question.correctOption
  })
}

async function onUpdateQuestion(): Promise<void> {
  const question = questionToEdit.value
  if (!question) {
    return
  }
  await axios.put(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/questions/${question.id}/`, {
    question_text: question.question_text,
    options: question.options,
  })
  questionToEdit.value = null
  await fetchQuestions()
}

async function onRemoveClick(row: Question) {
  await axios.delete(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/questions/${row.id}/`, {})
  await fetchQuestions()
}

onBeforeMount(async () => {
  await profileStore.fetchMe()
  if (isTeacher.value || isSuperuser.value) {
    await fetchQuestions()
    const r = await axios.get(`/api/disciplines/${disciplineId.value}/tests/${testId.value}/`)
    test.value = r.data
  }
})
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs"><RouterLink to="/tests">Tests</RouterLink></span>
      <h1 class="page-title">{{ test?.name ?? 'Test questions' }}</h1>
    </div>
  </header>

  <section v-if="test && (isTeacher || isSuperuser)" class="card">
    <h2 class="section-title">New question</h2>
    <form class="label" @submit.prevent.stop="onQuestionAdd">
      <label class="label">Question<textarea v-model="questionToAdd.question_text" class="input" rows="3" required /></label>
      <div v-for="(option, index) in questionToAdd.options" :key="index" class="label label--inline">
        <label class="label">Option {{ index + 1 }}<input v-model="option.label" class="input" type="text" required></label>
        <button class="btn btn--sm" type="button" :disabled="questionToAdd.options.length === 1" :aria-label="`Remove option ${index + 1}`" @click="removeOption(questionToAdd, index)">Remove</button>
      </div>
      <div class="page-header__actions">
        <button class="btn btn--sm" type="button" @click="questionToAdd.options.push({ label: '', is_correct: false })">Add option</button>
      </div>
      <label class="label">Correct answer
        <select v-model="questionToAdd.correctOption" class="input" required @change="onCorrectOptionChange(questionToAdd)">
          <option :value="null" disabled>Select the correct answer</option>
          <option v-for="(option, index) in questionToAdd.options" :key="index" :value="index">{{ option.label || `Option ${index + 1}` }}</option>
        </select>
      </label>
      <div class="page-header__actions">
        <button class="btn btn--primary" type="submit">Add question</button>
      </div>
    </form>
  </section>

  <p v-if="!isTeacher && !isSuperuser" class="card muted">This view is available to teachers.</p>
  <section v-else class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <h2 class="section-title">Questions</h2>
      <span class="num muted">{{ questions.length }} questions</span>
    </div>
    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr><th>Question</th><th>Answer options</th><th class="table__actions"><span class="sr-only">Actions</span></th></tr>
        </thead>
        <tbody>
          <tr v-for="question in questions" :key="question.id">
            <td class="table__title">{{ question.question_text }}</td>
            <td><div v-for="option in question.options" :key="option.id">{{ option.label }}<span v-if="option.is_correct" class="hint"> · Correct</span></div></td>
            <td class="table__actions">
              <button class="icon-btn" type="button" :aria-label="`Edit question ${question.id}`" @click="onQuestionEditClick(question)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" :aria-label="`Delete question ${question.id}`" @click="onRemoveClick(question)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="loading"><td colspan="3" class="table__empty" role="status">Loading questions…</td></tr>
          <tr v-else-if="!questions.length"><td colspan="3" class="table__empty">No questions yet.</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <BaseModal v-if="questionToEdit && (isTeacher || isSuperuser)" @close="questionToEdit = null">
    <template #title>Edit question</template>
    <form id="edit-question-form" class="label" @submit.prevent.stop="onUpdateQuestion">
      <label class="label">Question<textarea v-model="questionToEdit.question_text" class="input" rows="3" required /></label>
      <div v-for="(option, index) in questionToEdit.options" :key="index" class="label label--inline">
        <label class="label">Option {{ index + 1 }}<input v-model="option.label" class="input" type="text" required></label>
        <button class="btn btn--sm" type="button" :disabled="questionToEdit.options.length === 1" :aria-label="`Remove option ${index + 1}`" @click="removeOption(questionToEdit, index)">Remove</button>
      </div>
      <div class="page-header__actions">
        <button class="btn btn--sm" type="button" @click="questionToEdit.options.push({ label: '', is_correct: false })">Add option</button>
      </div>
      <label class="label">Correct answer
          <select v-model="questionToEdit.correctOption" class="input" required @change="onCorrectOptionChange(questionToEdit)">
          <option :value="null" disabled>Select the correct answer</option>
          <option v-for="(option, index) in questionToEdit.options" :key="index" :value="index">{{ option.label || `Option ${index + 1}` }}</option>
        </select>
      </label>
    </form>
    <template #footer>
      <button class="btn" type="button" @click="questionToEdit = null">Cancel</button>
      <button class="btn btn--primary" type="submit" form="edit-question-form">Save changes</button>
    </template>
  </BaseModal>
</template>
