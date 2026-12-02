<script setup lang="ts">
import { onBeforeMount, ref } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

interface Avatar {
  id: number
  src: string
  uploaded_at: string
  is_current: boolean
}

const profileStore = useProfileStore()
const profileImageRef = ref<HTMLInputElement | null>(null)
const avatars = ref<Avatar[]>([])
const loading = ref(false)
const saving = ref(false)

async function fetchAvatars() {
  loading.value = true
  const r = await axios.get('/api/profile/avatars/')
  avatars.value = r.data.avatars
  loading.value = false
}

async function onAvatarPicked() {
  const input = profileImageRef.value
  const file = input?.files?.[0]
  if (!file) return

  const formData = new FormData()
  formData.append('profile_image', file)
  input.value = ''

  saving.value = true
  await axios.put('/api/profile/update-avatar/', formData)
  await fetchAvatars()
  await profileStore.fetchMe()
  saving.value = false
}

async function onAvatarUse(avatar: Avatar) {
  saving.value = true
  await axios.put(`/api/profile/avatars/${avatar.id}/use/`)
  await fetchAvatars()
  await profileStore.fetchMe()
  saving.value = false
}

async function onAvatarDelete(avatar: Avatar) {
  saving.value = true
  await axios.delete(`/api/profile/avatars/${avatar.id}/`, {})
  await fetchAvatars()
  await profileStore.fetchMe()
  saving.value = false
}

onBeforeMount(fetchAvatars)
</script>

<template>
  <header class="page-header gallery-header">
    <h1 class="page-title">My avatar</h1>
    <button class="btn btn--primary" type="button" :disabled="loading || saving" @click="profileImageRef?.click()">
      Upload avatar
    </button>
    <input ref="profileImageRef" type="file" accept="image/*" hidden @change="onAvatarPicked">
  </header>

  <p v-if="loading" class="muted" role="status">Loading avatars…</p>
  <ul v-else-if="avatars.length" class="avatar-gallery" aria-label="Your avatars" :aria-busy="saving">
    <li v-for="avatar in avatars" :key="avatar.id" class="avatar-tile">
      <img
        :src="avatar.src"
        :alt="`Avatar uploaded ${new Date(avatar.uploaded_at).toLocaleDateString()}`"
        loading="lazy"
      >
      <div class="avatar-tile__actions">
        <span v-if="avatar.is_current" class="avatar-tile__current">Current avatar</span>
        <button v-else class="btn btn--sm" type="button" :disabled="saving" @click="onAvatarUse(avatar)">
          Use avatar
        </button>
        <button class="btn btn--link btn--sm" type="button" :disabled="saving" @click="onAvatarDelete(avatar)">
          Delete
        </button>
      </div>
    </li>
  </ul>
  <p v-else class="muted">No avatars yet.</p>
</template>

<style scoped>
.gallery-header {
  align-items: center;
  max-width: 960px;
}

.avatar-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 160px), 1fr));
  gap: 16px;
  max-width: 960px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.avatar-tile {
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: var(--surface);
}

.avatar-tile img {
  display: block;
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  background: var(--surface-2);
}

.avatar-tile__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 4px;
  padding: 8px;
}

.avatar-tile__current {
  padding-inline: 4px;
  font-size: 12px;
  font-weight: 600;
}
</style>
