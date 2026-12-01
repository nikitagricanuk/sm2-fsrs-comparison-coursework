<script setup lang="ts">
import { computed, onBeforeMount, onMounted, ref, watch } from 'vue'
import axios from 'axios'
import useProfileStore from "@/stores/profileStore.ts";
import {storeToRefs} from "pinia";

const profileStore = useProfileStore()
const { isTeacher, isSuperuser } = storeToRefs(profileStore)

const profileImageRef = ref()

async function onAvatarPicked() {
  const formData = new FormData()

  const file = profileImageRef.value?.files?.[0]
  if (!file) return

  formData.append('profile_image', file)

  await axios.put('/api/profile/update-avatar/', formData)
  await profileStore.fetchMe()
}

interface Stats {
  profiles: number | '—'
  teachers: number | '—'
  students: number | '—'
  sm2: number | '—'
  fsrs: number | '—'
  avatars: number | '—'
}

interface Filters {
  owner: number | ''
  id: number | ''
  avatar: 'yes' | 'no' | ''
  user: number | ''
  role: number | ''
  srs: number | ''
}

interface Profile {
  id: number
  user: number | null
  role: number
  srs: number | null
  avatar_url?: string
}

interface Avatar {
  id: number
  src: string
  uploaded_at: string
  is_current: boolean
}

const avatarProfile = ref<Profile | null>(null)
const avatars = ref<Avatar[]>([])
const avatarStats = ref({
  count: 0,
  firstUploaded: '',
  lastUploaded: '',
})

const canEditAvatarHistory = ref(false)

async function openMyAvatarHistory() {
  const r = await axios.get('/api/profile/avatars/')
  avatarProfile.value = r.data.profile
  avatars.value = r.data.avatars
  avatarStats.value = r.data.stats
}

const profiles = ref<Profile[]>([])

const loading = ref(false)
const error = ref<string | null>(null)

const total = ref(0)
const page = ref(1)
const pageSize = 10

const stats = ref<Stats>({
  profiles: '—',
  teachers: '—',
  students: '—',
  sm2: '—',
  fsrs: '—',
  avatars: '—',
})

const filters = ref<Filters>({
  owner: '',
  id: '',
  avatar: '',
  user: '',
  role: '',
  srs: '',
})

const emptyFilters = { ...filters.value }
const appliedFilters = ref({ ...emptyFilters })

function applyFilters() {
  appliedFilters.value = { ...filters.value }

  if (page.value === 1) {
    fetchProfiles()
  } else {
    page.value = 1 // The existing watcher calls fetchProfiles()
  }
}

function clearFilters() {
  filters.value = { ...emptyFilters }
  applyFilters()
}

const imageViewer = ref<{ src: string; caption: string } | null>(null)

function openImage(src: string, caption: string) {
  imageViewer.value = { src, caption }
}

const pages = computed(() => {
  const pagesCount = Math.max(1, Math.ceil(total.value / pageSize))

  return Array.from({ length: pagesCount }, (_, index) => index + 1)
})

function goTo(requestedPage: number) {
  page.value = requestedPage
}

async function fetchProfiles() {
  loading.value = true

  const r = await axios.get('/api/profiles/', {
    params: {
      page: page.value,
      owner: appliedFilters.value.owner || undefined,
      id: appliedFilters.value.id || undefined,
      avatar: appliedFilters.value.avatar || undefined,
      user: appliedFilters.value.user || undefined,
      role: appliedFilters.value.role.toString() || undefined,
      srs: appliedFilters.value.srs || undefined,
    },
  })

  profiles.value = r.data.results
  total.value = r.data.count

  loading.value = false
}

watch(page, () => {
  fetchProfiles()
})

onBeforeMount(() => {
  fetchProfiles()
})

const owners = ref<{ id: number; username: string }[]>([])

async function fetchOwners() {
  if (!isSuperuser.value) return

  const r = await axios.get('/api/decks/owners/')
  owners.value = r.data
}

async function openAvatarHistory(profile: Profile) {
  const r = await axios.get(`/api/profiles/${profile.id}/avatars/`)
  avatarProfile.value = r.data.profile
  avatars.value = r.data.avatars
  avatarStats.value = r.data.stats
  canEditAvatarHistory.value = r.data.can_edit
}

async function onAvatarReplaced() {
  if (!avatarProfile.value) return

  const formData = new FormData()

  const file = profileImageRef.value?.files?.[0]
  if (!file) return

  formData.append('profile_image', file)

  await axios.put(`/api/profiles/${avatarProfile.value.id}/update-avatar/`, formData)
  await openAvatarHistory(avatarProfile.value)
}

async function onAvatarUse(photo: Avatar) {
  if (!avatarProfile.value) return

  await axios.put(`/api/profiles/${avatarProfile.value.id}/use-avatar/`, { avatar_id: photo.id })
  await openAvatarHistory(avatarProfile.value)
}

async function onAvatarDelete(photo: Avatar) {
  if (!avatarProfile.value) return

  await axios.delete(`/api/profiles/${avatarProfile.value.id}/delete-avatar/`, { data: { avatar_id: photo.id } })
  await openAvatarHistory(avatarProfile.value)
}


onMounted(fetchOwners)
</script>

<template>
  <!-- UI contract for tasks 5, 7, 8 (script blocks deliberately unchanged):
    stats: { profiles, teachers, students, sm2, fsrs, avatars } from backend aggregate actions, across all matching rows before pagination.
    filters: { owner, id, avatar, user, role, srs }; empty string means no filter.
    isTeacher, isSuperuser: boolean; owners: { id, username }[] for the owner selector.
    applyFilters(), clearFilters(): update API query params and reset to page 1 using the existing Axios/watch pattern.
    Backend: enforce creator ownership, permit superuser cross-user access, and apply filters before pagination/aggregation.
    Dates/ranges and JSON/image-presence filters require backend support. Do not filter only the current page.
  -->
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Profiles</span>
      <h1 class="page-title">{{ isTeacher || isSuperuser ? 'Profiles' : 'My avatar' }}</h1>
    </div>
    <div class="page-header__actions">
      <button class="btn btn--primary" type="button" @click="openMyAvatarHistory">My avatar history</button>
    </div>
  </header>

  <section v-if="isTeacher || isSuperuser" class="stats-grid" aria-label="Statistics">
    <div class="stat">
      <span class="stat__label">Profiles</span>
      <span class="stat__value">{{ stats.profiles }}</span>
      <span class="stat__sub">COUNT(profile)</span>
    </div>
    <div class="stat">
      <span class="stat__label">Teachers</span>
      <span class="stat__value">{{ stats.teachers }}</span>
      <span class="stat__sub">role = teacher</span>
    </div>
    <div class="stat">
      <span class="stat__label">Students</span>
      <span class="stat__value">{{ stats.students }}</span>
      <span class="stat__sub">role = student</span>
    </div>
    <div class="stat">
      <span class="stat__label">On SM-2</span>
      <span class="stat__value">{{ stats.sm2 }}</span>
      <span class="stat__sub">algorithm assignment</span>
    </div>
    <div class="stat">
      <span class="stat__label">On FSRS</span>
      <span class="stat__value">{{ stats.fsrs }}</span>
      <span class="stat__sub">algorithm assignment</span>
    </div>
    <div class="stat">
      <span class="stat__label">Avatar images</span>
      <span class="stat__value">{{ stats.avatars }}</span>
      <span class="stat__sub">COUNT(avatar)</span>
    </div>
  </section>


  <div v-if="error" class="alert alert--error" role="alert">{{ error }}</div>
  <section v-if="isTeacher || isSuperuser" class="card card--flush" :aria-busy="loading">
    <div class="table-toolbar">
      <span class="muted">Profiles</span>
      <span class="num muted">{{ profiles.length }} of {{ total }} records</span>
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
        <thead><tr><th>ID</th><th>Avatar</th><th>User ID</th><th>Role</th><th>Algorithm</th></tr>  <tr class="filter-row">
            <td><input v-model="filters.id" class="field" type="number" placeholder="ID" aria-label="Filter profile ID"></td>
            <td><select v-model="filters.avatar" class="field" aria-label="Filter avatar"><option value="">Any image</option><option value="yes">With image</option><option value="no">Without image</option></select></td>
            <td><input v-model="filters.user" class="field" type="number" placeholder="User ID" aria-label="Filter user ID"></td>
            <td><select v-model="filters.role" class="field" aria-label="Filter role"><option value="">Any</option><option :value="0">Undefined</option><option :value="1">Teacher</option><option :value="2">Student</option></select></td>
            <td><select v-model="filters.srs" class="field" aria-label="Filter algorithm"><option value="">Any</option><option :value="1">SM-2</option><option :value="2">FSRS</option></select></td>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in profiles" :key="p.id">
            <td class="num">{{ p.id }}</td>
            <td>
              <button class="thumb avatar-thumb" type="button" :aria-label="`View avatar history for profile ${p.id}`" @click="openAvatarHistory(p)">
                <img v-if="p.avatar_url" :src="p.avatar_url" alt="Profile avatar">
                <span v-else aria-hidden="true">{{ p.user ?? p.id }}</span>
              </button>
            </td>
            <td class="num">{{ p.user ?? '—' }}</td>
            <td>{{ p.role === 1 ? 'Teacher' : p.role === 2 ? 'Student' : 'Undefined' }}</td>
            <td>{{ p.srs === 1 ? 'SM-2' : p.srs === 2 ? 'FSRS' : 'Unassigned' }}</td>
          </tr>
          <tr v-if="loading"><td colspan="5" class="table__empty" role="status">Loading profiles…</td></tr>
          <tr v-else-if="!error && !profiles.length"><td colspan="5" class="table__empty">No profiles yet.</td></tr>
          <tr v-else-if="error && !profiles.length"><td colspan="5" class="table__empty">Profiles could not be loaded.</td></tr>
        </tbody>
      </table>
    </div>

    <div class="table-foot">
      <span class="label label--inline">Rows per page <span class="num">{{ pageSize }}</span></span>
      <nav class="pager" aria-label="Pagination">
        <button class="btn btn--sm" type="button" :disabled="loading || page === 1" @click="goTo(page - 1)">Previous</button>
        <button v-for="p in pages" :key="p" class="btn btn--sm" :class="{ 'btn--primary': p === page }" type="button" :disabled="loading" :aria-current="p === page ? 'page' : undefined" @click="goTo(p)">{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="loading || page >= pages.length" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

  <!-- Avatar/album UI contract (tasks 3, 4):
    openMyAvatarHistory(): load the signed-in user's own profile and history; students must not request the teacher-only profile list.
    Extend Profile with avatar_url: string | null. avatarProfile: Profile | null; openAvatarHistory(profile) selects it and loads all its photos.
    avatars: { id, src, uploaded_at, is_current }[]; avatarStats: { count, firstUploaded, lastUploaded } from backend aggregates.
    onAvatarPicked(event), onAvatarReplaced(event): upload a File using FormData; refresh current avatar and the retained history.
    onAvatarUse(photo), onAvatarDelete(photo): update/remove through APIs, then refresh the album/profile.
    imageViewer: { src, caption } | null; openImage(src, caption) sets it.
    Backend: add a Profile image field plus an avatar-history model with FK to Profile; authorise access server-side.
    Keep historical images when changing the current avatar. Profile becomes the second image-bearing model after Flashcard.
  -->
  <section v-if="avatarProfile" class="card" aria-label="Avatar history">
    <div class="card__head">
      <div>
        <h2 class="section-title">Avatar history</h2>
        <p class="section-sub">Profile #{{ avatarProfile.id }} · User #{{ avatarProfile.user ?? 'Unassigned' }}</p>
      </div>
      <button class="btn btn--sm" type="button" @click="avatarProfile = null">Close</button>
    </div>
    <div class="avatar-editor">
      <button v-if="avatarProfile.avatar_url" class="thumb avatar-current" type="button" aria-label="Open current avatar" @click="openImage(avatarProfile.avatar_url, 'Current avatar')">
        <img :src="avatarProfile.avatar_url" alt="Current avatar">
      </button>
      <div v-else class="avatar avatar-current" aria-label="No avatar">{{ avatarProfile.user ?? avatarProfile.id }}</div>
      <div v-if="canEditAvatarHistory" class="page-header__actions">
        <label class="btn btn--primary">Upload new avatar<input class="sr-only" ref="profileImageRef" type="file" name="profile_image" accept="image/*" @change="onAvatarPicked"></label>
        <label v-if="avatarProfile.avatar_url" class="btn">Replace current image<input class="sr-only" type="file" accept="image/*" @change="onAvatarReplaced"></label>
      </div>
    </div>
    <div class="album-summary">
      <span class="num">{{ avatarStats.count }} photos</span>
      <span class="hint">First uploaded: {{ avatarStats.firstUploaded ?? '—' }}</span>
      <span class="hint">Latest upload: {{ avatarStats.lastUploaded ?? '—' }}</span>
    </div>
    <p class="hint">Scroll horizontally to browse previous avatars. Select a photo to view it full size.</p>
    <div class="avatar-history" role="list" aria-label="Previous avatars" tabindex="0">
      <figure v-for="photo in avatars" :key="photo.id" class="avatar-history__item" role="listitem">
        <button class="avatar-history__photo" :class="{ 'is-current': photo.is_current }" type="button" :aria-label="`Open avatar from ${photo.uploaded_at}`" @click="openImage(photo.src, 'Avatar · ' + photo.uploaded_at)">
          <img :src="photo.src" alt="Previous avatar" loading="lazy">
        </button>
        <figcaption class="hint">{{ new Date(photo.uploaded_at).toLocaleDateString() }}<span v-if="photo.is_current"> · Current</span></figcaption>
        <div v-if="canEditAvatarHistory" class="avatar-history__actions">
          <button class="btn btn--sm" type="button" :disabled="photo.is_current" @click="onAvatarUse(photo)">Use avatar</button>
          <button class="btn btn--link" type="button" @click="onAvatarDelete(photo)">Delete</button>
        </div>
      </figure>
      <p v-if="!avatars.length" class="muted">No avatar history yet.</p>
    </div>
  </section>

  <div v-if="imageViewer" class="lightbox" role="dialog" aria-modal="true" aria-label="Image preview">
    <div class="lightbox__top">
      <span>{{ imageViewer.caption }}</span>
      <button class="lightbox__btn" type="button" aria-label="Close image" @click="imageViewer = null">✕</button>
    </div>
    <div class="lightbox__stage" @click.self="imageViewer = null">
      <div class="lightbox__img"><img :src="imageViewer.src" :alt="imageViewer.caption"></div>
    </div>
  </div>
</template>
