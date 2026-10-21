<script setup lang="ts">
import BaseModal from '../components/BaseModal.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import ImageLightbox from '../components/ImageLightbox.vue'
import StatTile from '../components/StatTile.vue'
import AppToast from '../components/AppToast.vue'

// Expects in scope:
//   deck: { id, title, description, discipline_name, cover?: string, groups: { id, name }[] }
//   stats: { cards, dueToday, avgEase, avgStability, lapseRate }
//   cards: { id, front, back, image?: string, state: 'New'|'Learning'|'Review'|'Relearning', sm2: string, fsrs: string, due: string }[]
//   cardFilters: { front, back, state, minEase, minStability, dueBefore }   (v-model)
//   photos: { id, src, caption }[]
//   cardForm: { id?, front, back, imagePreview?: string } | null
//   openCreateCard() ; openEditCard(card) ; saveCard() ; onCardImagePicked(e) ; removeCardImage() ; closeCardForm()
//   cardToDelete: card | null ; askDeleteCard(card) ; confirmDeleteCard() ; cancelDeleteCard()
//   editDeck()                                        (opens the same deck modal as on DecksView, or navigate)
//   onPhotosPicked(e: Event) ; askDeletePhoto(photo)
//   lightbox: { images, index } | null ; openCover() ; openPhoto(i) ; openCardImage(card) ; closeLightbox() ; prev() ; next() ; select(i)
//   toast: string | null
</script>

<template>
  <header class="deck-head">
    <button class="deck-head__cover" type="button" aria-label="Open cover image" :disabled="!deck.cover" @click="openCover">
      <img v-if="deck.cover" :src="deck.cover" alt="">
      <span class="deck-head__cover-tag">Cover</span>
    </button>

    <div class="deck-head__info">
      <span class="crumbs"><RouterLink to="/decks">Decks</RouterLink> / {{ deck.discipline_name }}</span>
      <h1 class="page-title">{{ deck.title }}</h1>
      <p style="color: var(--ink-2); max-width: 640px">{{ deck.description }}</p>
      <div class="chips" style="margin-top: 4px">
        <span v-for="g in deck.groups" :key="g.id" class="chip" style="font-size: 12px; padding: 3px 10px">{{ g.name }}</span>
      </div>
    </div>

    <div class="page-header__actions" style="align-items: flex-start">
      <button class="btn" type="button" @click="editDeck">Edit deck</button>
      <button class="btn btn--primary" type="button" @click="openCreateCard">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M8 3v10M3 8h10" /></svg>
        Add card
      </button>
    </div>
  </header>

  <section class="stats-grid" aria-label="Card statistics">
    <StatTile><template #label>Cards</template>{{ stats.cards }}</StatTile>
    <StatTile><template #label>Due today</template>{{ stats.dueToday }}</StatTile>
    <StatTile><template #label>Avg ease factor · SM-2</template><span class="text-sm2">{{ stats.avgEase }}</span></StatTile>
    <StatTile><template #label>Avg stability · FSRS</template><span class="text-fsrs">{{ stats.avgStability }}</span></StatTile>
    <StatTile><template #label>Lapse rate</template>{{ stats.lapseRate }}</StatTile>
  </section>

  <section class="card card--flush">
    <div class="card__head">
      <h2 class="section-title" style="font-size: 16px">Flashcards</h2>
      <span class="num muted">{{ cards.length }} cards</span>
    </div>

    <div class="table-wrap">
      <table class="table" style="min-width: 960px">
        <thead>
          <tr>
            <th style="width: 64px">Image</th>
            <th>Front</th>
            <th>Back</th>
            <th>State</th>
            <th class="right text-sm2">SM-2 EF · int.</th>
            <th class="right text-fsrs">FSRS S · D</th>
            <th>Next due</th>
            <th class="table__actions"><span class="sr-only">Actions</span></th>
          </tr>
          <tr class="filter-row">
            <td />
            <td><input v-model="cardFilters.front" class="field" type="search" placeholder="Contains…" aria-label="Filter by front"></td>
            <td><input v-model="cardFilters.back" class="field" type="search" placeholder="Contains…" aria-label="Filter by back"></td>
            <td>
              <select v-model="cardFilters.state" class="field" aria-label="Filter by state">
                <option value="">Any</option>
                <option>New</option>
                <option>Learning</option>
                <option>Review</option>
                <option>Relearning</option>
              </select>
            </td>
            <td><input v-model="cardFilters.minEase" class="field right" type="number" step="0.1" placeholder="EF ≥" aria-label="Minimum ease factor"></td>
            <td><input v-model="cardFilters.minStability" class="field right" type="number" step="0.1" placeholder="S ≥" aria-label="Minimum stability"></td>
            <td><input v-model="cardFilters.dueBefore" class="field" type="date" aria-label="Due before"></td>
            <td />
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in cards" :key="c.id">
            <td>
              <button v-if="c.image" class="thumb" type="button" aria-label="Open card image" @click="openCardImage(c)">
                <img :src="c.image" alt="">
              </button>
              <span v-else class="muted">—</span>
            </td>
            <td style="font-weight: 500">{{ c.front }}</td>
            <td style="color: var(--ink-2)">{{ c.back }}</td>
            <td><span class="pill" :class="`pill--${c.state.toLowerCase()}`">{{ c.state }}</span></td>
            <td class="num right text-sm2">{{ c.sm2 }}</td>
            <td class="num right text-fsrs">{{ c.fsrs }}</td>
            <td class="num muted">{{ c.due }}</td>
            <td class="table__actions">
              <button class="icon-btn" type="button" aria-label="Edit card" @click="openEditCard(c)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M10.5 2.5l3 3L6 13H3v-3z" /></svg>
              </button>
              <button class="icon-btn" type="button" aria-label="Delete card" @click="askDeleteCard(c)">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.7 9h5.6l.7-9" /></svg>
              </button>
            </td>
          </tr>
          <tr v-if="!cards.length">
            <td colspan="8" class="table__empty">No cards yet. Add the first one.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <section class="card">
    <div class="card__head">
      <div style="display: flex; flex-direction: column; gap: 2px">
        <h2 class="section-title" style="font-size: 16px">Photo album</h2>
        <span class="section-sub">Diagrams and slides attached to this deck · {{ photos.length }} photos</span>
      </div>
      <label class="btn">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M8 11V3m0 0L5 6m3-3l3 3M2.5 13.5h11" /></svg>
        Upload photos
        <input class="sr-only" type="file" accept="image/*" multiple @change="onPhotosPicked">
      </label>
    </div>

    <div class="album">
      <div v-for="(p, i) in photos" :key="p.id" style="position: relative">
        <button class="album__item" type="button" :aria-label="`Open photo ${p.caption}`" style="width: 100%" @click="openPhoto(i)">
          <img :src="p.src" alt="">
          <span v-if="p.caption" class="album__caption">{{ p.caption }}</span>
        </button>
        <button class="icon-btn album__remove" type="button" aria-label="Delete photo" @click="askDeletePhoto(p)">
          <svg width="14" height="14" viewBox="0 0 12 12" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 3l6 6M9 3l-6 6" /></svg>
        </button>
      </div>
      <label class="album__drop">
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M10 4v12M4 10h12" /></svg>
        Add images
        <input class="sr-only" type="file" accept="image/*" multiple @change="onPhotosPicked">
      </label>
    </div>
  </section>

  <!-- card create / edit -->
  <BaseModal v-if="cardForm" @close="closeCardForm">
    <template #title>{{ cardForm.id ? 'Edit card' : 'New card' }}</template>

    <label class="label">Front<input v-model="cardForm.front" class="input" type="text" maxlength="100" required></label>
    <label class="label">Back<input v-model="cardForm.back" class="input" type="text" maxlength="100" required></label>

    <div class="label">
      Image (optional)
      <div class="image-field">
        <div class="image-field__preview">
          <img v-if="cardForm.imagePreview" :src="cardForm.imagePreview" alt="">
        </div>
        <div class="image-field__actions">
          <div class="image-field__buttons">
            <label class="btn btn--sm">
              {{ cardForm.imagePreview ? 'Replace' : 'Upload' }}
              <input class="sr-only" type="file" accept="image/*" @change="onCardImagePicked">
            </label>
            <button v-if="cardForm.imagePreview" class="btn btn--sm" type="button" style="color: var(--danger)" @click="removeCardImage">Remove</button>
          </div>
          <span class="hint">Shown on the question side</span>
        </div>
      </div>
    </div>

    <template #footer>
      <button class="btn" type="button" @click="closeCardForm">Cancel</button>
      <button class="btn btn--primary" type="button" @click="saveCard">{{ cardForm.id ? 'Save changes' : 'Add card' }}</button>
    </template>
  </BaseModal>

  <ConfirmDialog v-if="cardToDelete" @cancel="cancelDeleteCard" @confirm="confirmDeleteCard">
    <template #title>Delete “{{ cardToDelete.front }}”?</template>
    The card and its review history will be removed.
    <template #confirm-label>Delete card</template>
  </ConfirmDialog>

  <ImageLightbox
    v-if="lightbox"
    :images="lightbox.images"
    :index="lightbox.index"
    @close="closeLightbox"
    @prev="prev"
    @next="next"
    @select="select"
  />

  <AppToast v-if="toast">{{ toast }}</AppToast>
</template>

<style scoped>
.deck-head {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  align-items: stretch;
}
.deck-head__cover {
  width: 168px;
  height: 128px;
  flex: none;
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  padding: 0;
  overflow: hidden;
  cursor: zoom-in;
  background: var(--line-soft);
  position: relative;
}
.deck-head__cover:disabled { cursor: default; }
.deck-head__cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
.deck-head__cover-tag {
  position: absolute;
  left: 8px;
  bottom: 8px;
  font-size: 11px;
  font-weight: 600;
  background: #FFFFFF;
  color: var(--ink);
  padding: 3px 8px;
  border-radius: 999px;
}
.deck-head__info {
  flex: 1 1 320px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.album__remove {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 28px;
  height: 28px;
  background: rgba(255, 255, 255, .9);
}
</style>
