import { createRouter, createWebHistory } from 'vue-router'
import useProfileStore from '@/stores/profileStore'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/login', name: 'login', component: () => import('../views/LoginView.vue'), meta: { bare: true } },

    // student
    { path: '/', name: 'start', children: [] },
    { path: '/study/:deckId?', name: 'study', component: () => import('../views/StudyView.vue'), meta: { bare: true } },
    { path: '/tests', name: 'tests', component: () => import('../views/TestsView.vue') },
    { path: '/disciplines/:disciplineId/tests/:testId', name: 'test-attempt', component: () => import('../views/TestAttemptView.vue') },
    { path: '/progress', name: 'progress', component: () => import('../views/ProgressView.vue') },
    { path: '/my-avatar', name: 'my-avatar', component: () => import('../views/MyAvatarView.vue') },

    // teacher / manage
    { path: '/disciplines', name: 'disciplines', component: () => import('../views/DisciplinesView.vue') },
    { path: '/disciplines/:disciplineId/tests/:testId/questions', name: 'test-questions', component: () => import('../views/TestQuestionsView.vue') },
    { path: '/disciplines/:disciplineId/tests/:testId/performance', name: 'test-performance', component: () => import('../views/TestPerformanceView.vue') },
    { path: '/groups', name: 'groups', component: () => import('../views/GroupsView.vue') },
    { path: '/decks', name: 'decks', component: () => import('../views/DecksView.vue') },
    { path: '/decks/:id', name: 'deck', component: () => import('../views/DeckDetailView.vue') },
    { path: '/profiles', name: 'profiles', component: () => import('../views/ProfilesView.vue') },
    { path: '/reviews', name: 'reviews', component: () => import('../views/ReviewLogsView.vue') },

    // research
    { path: '/analytics', name: 'analytics', component: () => import('../views/AnalyticsView.vue') },
  ],
})

let initialProfile: Promise<void> | undefined

router.beforeEach(async (to) => {
  const profile = useProfileStore()
  initialProfile ??= profile.fetchMe().catch(() => {})

  if (to.name === 'decks' || to.name === 'deck') {
    await initialProfile
  }

  if (to.name === 'start') {
    await initialProfile
    if (!profile.isAuthenticated) return { name: 'login' }
    return { name: profile.isTeacher || profile.isSuperuser ? 'disciplines' : 'decks' }
  }

  if (to.name === 'my-avatar' || to.name === 'profiles') {
    await initialProfile
    if (!profile.isAuthenticated) return { name: 'login' }
    if (to.name === 'profiles' && !profile.isTeacher && !profile.isSuperuser) {
      return { name: 'my-avatar' }
    }
  }
})

export default router
