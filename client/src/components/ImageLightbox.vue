<script setup lang="ts">
// Full-screen image viewer (single cover image or an album).
// Expects props:  images: { src: string, caption?: string }[],  index: number
// Emits: close, prev, next, select(i)
</script>

<template>
  <div class="lightbox" role="dialog" aria-modal="true" aria-label="Image viewer">
    <div class="lightbox__top">
      <span class="lightbox__count">{{ index + 1 }} / {{ images.length }}</span>
      <button class="lightbox__btn" type="button" aria-label="Close viewer" @click="$emit('close')">
        <svg width="16" height="16" viewBox="0 0 16 16" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
          <path d="M4 4l8 8M12 4l-8 8" />
        </svg>
      </button>
    </div>

    <div class="lightbox__stage">
      <button v-if="images.length > 1" class="lightbox__btn" type="button" aria-label="Previous image" @click="$emit('prev')">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M10 3L5 8l5 5" />
        </svg>
      </button>
      <div class="lightbox__img" @click.self="$emit('close')">
        <img :src="images[index]?.src" :alt="images[index]?.caption ?? ''">
      </div>
      <button v-if="images.length > 1" class="lightbox__btn" type="button" aria-label="Next image" @click="$emit('next')">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M6 3l5 5-5 5" />
        </svg>
      </button>
    </div>

    <p v-if="images[index]?.caption" class="lightbox__caption">{{ images[index]?.caption }}</p>

    <div v-if="images.length > 1" class="lightbox__strip">
      <button
        v-for="(img, i) in images"
        :key="img.src"
        type="button"
        :class="{ 'is-active': i === index }"
        :aria-label="`Show image ${i + 1}`"
        @click="$emit('select', i)"
      >
        <img :src="img.src" alt="">
      </button>
    </div>
  </div>
</template>
