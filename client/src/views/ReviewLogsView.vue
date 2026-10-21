<script setup lang="ts">
import ConfirmDialog from '../components/ConfirmDialog.vue'
import StatTile from '../components/StatTile.vue'

// Expects in scope:
//   user: { isSuperuser: boolean }
//   users: { id, name }[] ; decks: { id, title }[]
//   logs: { id, user_name, card_front, deck_title, algorithm: 'SM-2' | 'FSRS', rating: 'Again'|'Hard'|'Good'|'Easy', reviewed_at }[]
//   total: number
//   stats: { reviews, today, passRate, sm2Share, fsrsShare }
//   filters: { user, card, deck, algorithm, rating, from, to }   (v-model)
//   page, pages: number[], pageSize ; goTo(p)
//   toDelete: log | null ; askDelete(log) ; confirmDelete() ; cancelDelete()
</script>

<template>
  <header class="page-header">
    <div class="page-header__titles">
      <span class="crumbs">Manage / Review logs</span>
      <h1 class="page-title">Review logs</h1>
    </div>
    <div class="page-header__actions">
      <label v-if="user.isSuperuser" class="label label--inline">
        User
        <select v-model="filters.user" class="input" style="width: 180px">
          <option value="">All users</option>
          <option v-for="u in users" :key="u.id" :value="u.id">{{ u.name }}</option>
        </select>
      </label>
    </div>
  </header>

  <section class="stats-grid">
    <StatTile><template #label>Reviews</template>{{ stats.reviews }}<template #sub>COUNT(reviewlog)</template></StatTile>
    <StatTile><template #label>Today</template>{{ stats.today }}</StatTile>
    <StatTile><template #label>Pass rate</template>{{ stats.passRate }}<template #sub>Hard + Good + Easy</template></StatTile>
    <StatTile><template #label>SM-2 / FSRS</template>{{ stats.sm2Share }} / {{ stats.fsrsShare }}<template #sub>share of reviews</template></StatTile>
  </section>

  <section class="card card--flush">
    <div class="table-toolbar">
      <span class="section-sub">Every rating a student submits is logged here</span>
      <span class="num muted">{{ logs.length }} of {{ total }} reviews</span>
    </div>

    <div class="table-wrap">
      <table class="table" style="min-width: 900px">
        <thead>
          <tr>
            <th>Student</th>
            <th>Card</th>
            <th>Deck</th>
            <th>Scheduler</th>
            <th>Rating</th>
            <th>Reviewed at</th>
            <th class="table__actions"><span class="sr-only">Actions</span></th>
          </tr>
          <tr class="filter-row">
            <td>
              <select v-model="filters.user" class="field" aria-label="Filter by student">
                <option value="">Any</option>
                <option v-for="u in users" :key="u.id" :value="u.id">{{ u.name }}</option>
              </select>
            </td>
            <td><input v-model="filters.card" class="field" type="search" placeholder="Contains…" aria-label="Filter by card"></td>
            <td>
              <select v-model="filters.deck" class="field" aria-label="Filter by deck">
                <option value="">Any</option>
                <option v-for="d in decks" :key="d.id" :value="d.id">{{ d.title }}</option>
              </select>
            </td>
            <td>
              <select v-model="filters.algorithm" class="field" aria-label="Filter by scheduler">
                <option value="">Any</option>
                <option value="1">SM-2</option>
                <option value="2">FSRS</option>
              </select>
            </td>
            <td>
              <select v-model="filters.rating" class="field" aria-label="Filter by rating">
                <option value="">Any</option>
                <option value="1">Again</option>
                <option value="2">Hard</option>
                <option value="3">Good</option>
                <option value="4">Easy</option>
              </select>
            </td>
            <td style="display: flex; gap: 6px">
              <input v-model="filters.from" class="field" type="date" aria-label="From date">
              <input v-model="filters.to" class="field" type="date" aria-label="To date">
            </td>
            <td />
          </tr>
        </thead>
        <tbody>
          <tr v-for="l in logs" :key="l.id">
            <td>{{ l.user_name }}</td>
            <td style="font-weight: 500">{{ l.card_front }}</td>
            <td class="muted">{{ l.deck_title }}</td>
            <td><span class="pill" :class="l.algorithm === 'SM-2' ? 'pill--sm2' : 'pill--fsrs'">{{ l.algorithm }}</span></td>
            <td><span class="pill" :class="`pill--${l.rating.toLowerCase()}`">{{ l.rating }}</span></td>
            <td class="num muted">{{ l.reviewed_at }}</td>
            <td class="table__actions">
              <button class="icon-btn" type="button" aria-label="Delete log entry" @click="askDelete(l)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="!logs.length">
            <td colspan="7" class="table__empty">No reviews match these filters.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="table-foot">
      <label class="label label--inline">
        Rows per page
        <select v-model="pageSize" class="field" style="width: 72px">
          <option :value="20">20</option>
          <option :value="50">50</option>
          <option :value="100">100</option>
        </select>
      </label>
      <nav class="pager" aria-label="Pagination">
        <button class="btn btn--sm" type="button" :disabled="page === 1" @click="goTo(page - 1)">Previous</button>
        <button
          v-for="p in pages"
          :key="p"
          class="btn btn--sm"
          :class="{ 'btn--primary': p === page }"
          type="button"
          :aria-current="p === page ? 'page' : undefined"
          @click="goTo(p)"
        >{{ p }}</button>
        <button class="btn btn--sm" type="button" :disabled="page === pages[pages.length - 1]" @click="goTo(page + 1)">Next</button>
      </nav>
    </div>
  </section>

  <ConfirmDialog v-if="toDelete" @cancel="cancelDelete" @confirm="confirmDelete">
    <template #title>Delete this review?</template>
    It will no longer count towards the analytics.
  </ConfirmDialog>
</template>
