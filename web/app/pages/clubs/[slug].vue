<script setup lang="ts">
import type { Club, EventPage } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()

const slug = computed(() => String(route.params.slug))

const { data: club, error } = await useFetch<Club>(() => `/api/clubs/slug/${encodeURIComponent(slug.value)}`)

if (error.value) {
  const notFound = error.value.status === 404 || error.value.status === 422
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого клуба нет' : 'Не удалось загрузить клуб',
    fatal: true,
  })
}

// Опубликованные мероприятия клуба (API отдаёт только их), по возрастанию времени
const { data: afisha } = await useFetch<EventPage>('/api/events', {
  query: { club_id: computed(() => club.value?.id), size: 100 },
})

// Метатеги попадают в HTML от сервера: их читают роботы мессенджеров и поисковиков
const description = computed(() => club.value?.description ?? '')
useSeoMeta({
  title: () => club.value?.name,
  description,
  ogTitle: () => club.value?.name,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogUrl: () => `${config.public.siteUrl}/clubs/${slug.value}`,
  ogType: 'website',
  ogSiteName: 'WEB-ОИС',
  ogLocale: 'ru_RU',
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <div v-if="club">
    <NuxtLink to="/" class="back">← Вся афиша</NuxtLink>
    <h1>{{ club.name }}</h1>
    <p class="lead">{{ club.description }}</p>

    <p v-if="!afisha?.items.length" class="empty">У клуба пока нет мероприятий</p>

    <div v-else class="grid">
      <EventCard v-for="event in afisha.items" :key="event.id" :event="event" />
    </div>
  </div>
</template>
