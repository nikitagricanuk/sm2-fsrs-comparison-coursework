<script setup lang="ts">
// Expects in scope:
//   user: { fullName: string, initials: string, isTeacher: boolean, isSuperuser: boolean, groupName?: string }
//   logout(): void
</script>

<template>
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

    <!-- Teacher -->
    <nav v-if="user.isTeacher" class="nav" aria-label="Main">
      <span class="nav__section">MANAGE</span>
      <RouterLink to="/disciplines">Disciplines</RouterLink>
      <RouterLink to="/groups">Groups</RouterLink>
      <RouterLink to="/decks">Decks</RouterLink>
      <RouterLink to="/reviews">Review logs</RouterLink>
      <span class="nav__section">RESEARCH</span>
      <RouterLink to="/analytics">SM-2 vs FSRS</RouterLink>
    </nav>

    <!-- Student -->
    <nav v-else class="nav" aria-label="Main">
      <RouterLink to="/" exact-active-class="router-link-active">Dashboard</RouterLink>
      <RouterLink to="/study">Study session</RouterLink>
      <RouterLink to="/progress">My progress</RouterLink>
    </nav>

    <div class="sidebar__foot">
      <a v-if="user.isSuperuser" href="/admin/" class="btn">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
          <path d="M8 1.5l5.5 2v4c0 3.2-2.3 5.8-5.5 7-3.2-1.2-5.5-3.8-5.5-7v-4z" />
        </svg>
        Django admin
      </a>

      <div class="user-chip">
        <div class="avatar" :class="{ 'avatar--student': !user.isTeacher }">{{ user.initials }}</div>
        <div class="user-chip__text">
          <span class="user-chip__name">{{ user.fullName }}</span>
          <span v-if="user.isTeacher" class="user-chip__role">
            Teacher<template v-if="user.isSuperuser"> · superuser</template>
          </span>
          <span v-else class="user-chip__role">Student<template v-if="user.groupName"> · {{ user.groupName }}</template></span>
        </div>
        <button class="icon-btn" type="button" aria-label="Sign out" @click="logout">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
            <path d="M6 2.5H3.5v11H6M10 5l3 3-3 3M13 8H6" />
          </svg>
        </button>
      </div>
    </div>
  </aside>
</template>
