<script setup lang="ts">
import type { Participant } from '~/types/api'

const props = defineProps<{ eventId: number }>()

// Только в браузере (server: false): в HTML от сервера этого списка нет
const { data, status, error } = await useFetch<Participant[]>(() => `/bff/events/${props.eventId}/participants`, {
  server: false,
})
</script>

<template>
  <section class="participants" aria-live="polite">
    <h2>Участники<template v-if="data"> ({{ data.length }})</template></h2>
    <p v-if="error" class="form__error">Не удалось загрузить список участников</p>
    <p v-else-if="status !== 'success'" class="empty">Загружаем…</p>
    <p v-else-if="!data?.length" class="empty">Пока никто не записался</p>
    <ol v-else class="participants__list">
      <li v-for="p in data" :key="p.user_id">
        <span>{{ p.full_name }}</span>
        <time :datetime="p.created_at" class="participants__time">{{ formatDateTime(p.created_at) }}</time>
      </li>
    </ol>
  </section>
</template>
