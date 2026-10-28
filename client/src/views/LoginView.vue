<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const error = ref<string | null>(null)
const loading = ref(false)

async function login() {
  loading.value = true
  error.value = null
  try {
    await profileStore.login(username.value, password.value)
    router.push('/')
  } catch {
    error.value = 'Wrong username or password'  // backend answered 403
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login">
    <section class="login__aside">
      <div class="brand" style="padding: 0">
        <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
          <rect x="3" y="7" width="17" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2" />
          <rect x="8" y="3" width="17" height="14" rx="3" fill="currentColor" />
        </svg>
        <span class="brand__name" style="font-size: 17px">Recall Lab</span>
      </div>

      <div class="login__pitch">
        <svg viewBox="0 0 400 160" class="chart" aria-hidden="true">
          <line x1="0" y1="150" x2="400" y2="150" stroke="#3A404C" />
          <path d="M0 10 C 60 60, 120 100, 400 138" fill="none" stroke="#F59E0B" stroke-width="2.5" stroke-dasharray="7 4" />
          <path d="M0 10 C 80 30, 180 50, 400 78" fill="none" stroke="#7AA2F7" stroke-width="2.5" />
        </svg>
        <h1 class="login__headline">Learn the deck. Help measure how memory fades.</h1>
        <p class="login__lead">
          Teachers publish decks for their groups; students review them on a schedule.
          Every rating feeds a comparison of two spaced-repetition algorithms.
        </p>
      </div>

      <span style="font-size: 12px; color: #A7B0BE">Course lab · Django + Vue</span>
    </section>

    <section class="login__form-wrap">
      <form class="login__form" @submit.prevent="login">
        <div style="display: flex; flex-direction: column; gap: 6px">
          <h2 style="font-size: 26px; font-weight: 700">Sign in</h2>
          <p class="muted">Use the account your teacher or admin created.</p>
        </div>

        <label class="label">
          Username
          <input v-model="username" class="input input--lg" type="text" autocomplete="username" required>
        </label>

        <label class="label">
          Password
          <input v-model="password" class="input input--lg" type="password" autocomplete="current-password" required>
        </label>

        <div v-if="error" class="alert alert--error" role="alert">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" style="flex: none; margin-top: 1px">
            <circle cx="8" cy="8" r="6.5" /><path d="M8 4.5v4M8 11v.5" />
          </svg>
          {{ error }}
        </div>

        <button class="btn btn--primary btn--lg btn--block" type="submit" :disabled="loading">
          {{ loading ? 'Signing in…' : 'Sign in' }}
        </button>
      </form>
    </section>
  </div>
</template>

<style scoped>
.login {
  min-height: 100vh;
  display: flex;
  flex-wrap: wrap;
}
.login__aside {
  flex: 1 1 420px;
  background: var(--ink);
  color: #FFFFFF;
  padding: 48px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 40px;
}
.login__pitch {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 460px;
}
.login__headline {
  font-size: 34px;
  line-height: 1.15;
  font-weight: 600;
  letter-spacing: -0.01em;
}
.login__lead {
  font-size: 15px;
  line-height: 1.5;
  color: #C5CAD3;
}
.login__form-wrap {
  flex: 1 1 420px;
  padding: 48px 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.login__form {
  width: 100%;
  max-width: 380px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
@media (max-width: 640px) {
  .login__aside { padding: 32px 20px; }
  .login__headline { font-size: 26px; }
}
</style>
