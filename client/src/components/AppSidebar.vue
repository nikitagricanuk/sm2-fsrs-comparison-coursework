<script setup lang="ts">
  import axios from 'axios'
  import { ref } from 'vue'
  import useProfileStore from '@/stores/profileStore'
  import { storeToRefs } from 'pinia'
  import { RouterLink, useRoute, useRouter } from 'vue-router'
  import BaseModal from './BaseModal.vue'
  import QrcodeVue from 'qrcode.vue'

  const profileStore = useProfileStore()
  const route = useRoute()
  const router = useRouter()
  const totpCode = ref('')
  const totpMessage = ref('')
  const validatingTotp = ref(false)

  const totpSetupOpen = ref(false)
  const totpSetupUrl = ref('')
  const totpSetupSecret = ref('')
  const totpSetupError = ref('')
  const loadingTotpSetup = ref(false)

  const {
    isAuthenticated,
    isTeacher,
    isSuperuser,
    userName,
    avatar_url
  } = storeToRefs(profileStore)

  async function logout() {
    await profileStore.logout()
    if (route.name === 'my-avatar') await router.replace({ name: 'login' })
  }

  async function validateTotp() {
    validatingTotp.value = true
    totpMessage.value = ''

    const r = await axios.post('/api/profile/validate-totp/', { key: totpCode.value })
    if (r.data.status === 'ok') {
      totpCode.value = ''
      totpMessage.value = 'Verified for 30 seconds.'
    } else {
      totpMessage.value = 'Invalid code. Try again.'
    }
    validatingTotp.value = false
  }

  async function openTotpSetup() {
    totpSetupOpen.value = true
    loadingTotpSetup.value = true
    totpSetupError.value = ''
    totpSetupUrl.value = ''
    totpSetupSecret.value = ''

    const r = await axios.post('/api/profile/refresh-totp/')
    totpSetupUrl.value = r.data.url
    totpSetupSecret.value = r.data.secret
    loadingTotpSetup.value = false
  }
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
      <span class="nav__section">BROWSE</span>
      <RouterLink to="/disciplines">Disciplines</RouterLink>
      <RouterLink to="/groups">Student groups</RouterLink>
      <RouterLink to="/decks">Decks</RouterLink>
      <RouterLink to="/tests">Tests</RouterLink>
      <RouterLink to="/profiles">Profiles</RouterLink>
      <RouterLink to="/reviews">Review logs</RouterLink>
    </nav>
    <nav v-else-if="isAuthenticated" class="nav" aria-label="Student navigation">
      <RouterLink to="/decks">My decks</RouterLink>
      <RouterLink to="/study">Study session</RouterLink>
      <RouterLink to="/tests">Tests</RouterLink>
    </nav>
    <div class="sidebar__foot">
      <form v-if="isAuthenticated" class="sidebar__otp" @submit.prevent="validateTotp">
        <label for="sidebar-totp">Authenticator code</label>
        <input
          id="sidebar-totp"
          v-model="totpCode"
          class="field"
          type="text"
          inputmode="numeric"
          autocomplete="one-time-code"
          maxlength="6"
          required
        >
        <button class="btn" type="submit" :disabled="validatingTotp || totpCode.length !== 6">
          {{ validatingTotp ? 'Verifying…' : 'Verify code' }}
        </button>
        <p v-if="totpMessage" class="sidebar__otp-message" role="status">{{ totpMessage }}</p>
        <button class="btn btn--link sidebar__otp-setup" type="button" @click="openTotpSetup">
          Set up authenticator
        </button>
      </form>
      <a href="/admin/" class="btn">Django admin</a>
      <RouterLink v-if="!isAuthenticated" to="/login" class="btn">Sign in</RouterLink>
      <button v-else class="btn" type="button" @click="logout">Sign out</button>
      <component
        :is="isAuthenticated ? RouterLink : 'div'"
        :to="isAuthenticated ? { name: 'my-avatar' } : undefined"
        class="user-chip"
      >
        <div class="avatar">
          <img v-if="avatar_url" :src="avatar_url" alt="" class="avatar-image">
          <span v-else aria-hidden="true">RL</span>
        </div>
        <div class="user-chip__text">
          <span class="user-chip__name">{{ userName ?? 'Guest' }}</span>
          <span class="user-chip__role">{{ isAuthenticated ? 'My avatar' : 'Not signed in' }}</span>
        </div>
      </component>
    </div>
  </aside>

  <BaseModal v-if="totpSetupOpen" @close="totpSetupOpen = false">
    <template #title>Set up authenticator</template>

    <p v-if="loadingTotpSetup" class="muted" role="status">Generating setup code…</p>
    <p v-else-if="totpSetupError" class="muted" role="alert">{{ totpSetupError }}</p>
    <template v-else>
      <div class="totp-setup">
        <QrcodeVue :value="totpSetupUrl" :size="180" level="M" render-as="svg" />
      </div>
      <p class="hint">
        Scan this QR code with an authenticator app (Google Authenticator, 1Password, Aegis, …),
        or enter the secret below manually.
      </p>
      <code class="totp-secret">{{ totpSetupSecret }}</code>
      <p class="hint">
        Then type the 6-digit code from the app into the Authenticator code field in the sidebar.
        Opening this dialog generates a new secret and replaces any previously configured authenticator.
      </p>
    </template>

    <template #footer>
      <button class="btn" type="button" @click="totpSetupOpen = false">Close</button>
    </template>
  </BaseModal>
</template>

<style scoped>
.sidebar__otp-setup {
  align-self: flex-start;
  padding: 0;
  text-decoration: underline;
}

.totp-setup {
  display: flex;
  justify-content: center;
  padding: 8px 0;
  background: #FFFFFF;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius);
}

.totp-secret {
  font: 500 14px var(--mono);
  letter-spacing: .08em;
  text-align: center;
  word-break: break-all;
  padding: 10px;
  background: var(--surface-2);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-sm);
  user-select: all;
}
</style>
