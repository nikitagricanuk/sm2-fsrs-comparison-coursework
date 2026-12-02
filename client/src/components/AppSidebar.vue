<script setup lang="ts">
  // Original markup and script: git commit 8799320, same file path.
  import useProfileStore from '@/stores/profileStore'
  import { storeToRefs } from 'pinia'

  const profileStore = useProfileStore()

  const {
    isAuthenticated,
    isTeacher,
    isSuperuser,
    userName,
    avatar_url
  } = storeToRefs(profileStore)

  async function logout() {
    await profileStore.logout()
  }

  // Expects in scope (to add in this script; already bound in the template):
  //   isAuthenticated: boolean; userName: string | null — from profileStore via storeToRefs.
  //   logout(): Promise<void> — call profileStore.logout(), then navigate to /login.
</script>

<template>
  <!-- Additional UI scope: isTeacher, isSuperuser: boolean; currentAvatarUrl: string | null from the profile store.
    These template guards are navigation only; backend permissions must enforce roles and ownership.
  -->
  <aside class="sidebar">
    <div class="brand">
      <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
        <rect x="3" y="7" width="17" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2" />
        <rect x="8" y="3" width="17" height="14" rx="3" fill="currentColor" />
      </svg>
      <div class="brand__text">
        <span class="brand__name">Recall Lab</span>
        <span class="brand__sub">Flashcard testing</span>
      </div>
    </div>
    <nav v-if="isTeacher || isSuperuser" class="nav" aria-label="Teacher navigation">
      <RouterLink to="/" exact-active-class="router-link-active">Home</RouterLink>
      <span class="nav__section">BROWSE</span>
      <RouterLink to="/disciplines">Disciplines</RouterLink>
      <RouterLink to="/groups">Student groups</RouterLink>
      <RouterLink to="/decks">Decks</RouterLink>
      <RouterLink to="/tests">Tests</RouterLink>
      <RouterLink to="/profiles">Profiles</RouterLink>
      <RouterLink to="/reviews">Review logs</RouterLink>
    </nav>
    <nav v-else-if="isAuthenticated" class="nav" aria-label="Student navigation">
      <RouterLink to="/" exact-active-class="router-link-active">My decks</RouterLink>
      <RouterLink to="/study">Study session</RouterLink>
      <RouterLink to="/tests">Tests</RouterLink>
      <RouterLink to="/profiles">My avatar</RouterLink>
    </nav>
    <div class="sidebar__foot">
      <a href="/admin/" class="btn">Django admin</a>
      <RouterLink v-if="!isAuthenticated" to="/login" class="btn">Sign in</RouterLink>
      <button v-else class="btn" type="button" @click="logout">Sign out</button>
      <div class="user-chip">
        <div class="avatar">
          <img v-if="avatar_url" :src="avatar_url" alt="Your avatar" class="avatar-image">
          <span v-else>RL</span>
        </div>
        <div class="user-chip__text">
          <span class="user-chip__name">{{ userName ?? 'Guest' }}</span>
          <span class="user-chip__role">{{ isAuthenticated ? 'Signed in' : 'Not signed in' }}</span>
        </div>
      </div>
    </div>
  </aside>

</template>
