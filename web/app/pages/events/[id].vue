<script setup lang="ts">
import type { EventItem } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const connection = useLiveConnection()

const { data: event, error, refresh } = await useFetch<EventItem>(() => `/api/events/${route.params.id}`)

if (error.value) {
  const notFound = error.value.status === 404 || error.value.status === 422
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого мероприятия нет' : 'Не удалось загрузить мероприятие',
    fatal: true,
  })
}

const STATUS: Record<string, string> = {
  pending: 'На модерации',
  rejected: 'Отклонено',
  cancelled: 'Отменено',
}

// Статус мог измениться уже после загрузки страницы (отменили, отклонили, опубликовали)
const status = useEventStatus(() => event.value ?? { id: 0, status: 'pending' })

// Связь пропала и вернулась (в том числе после скрытой вкладки): страницу мероприятия обновляем,
// потому что поток шлёт снимок только по опубликованным мероприятиям
let wasOnline = false
watch(connection, (now, before) => {
  if (now === 'online') {
    if (wasOnline && before === 'reconnecting') refresh()
    wasOnline = true
  }
})

const when = computed(() =>
    event.value ? `${formatDate(event.value.starts_at)}, ${formatTimeRange(event.value.starts_at, event.value.ends_at)}` : '',
)

const description = computed(() =>
    event.value ? `${when.value}, ${event.value.room.name}. ${event.value.description}` : '',
)

useSeoMeta({
  title: () => event.value?.title,
  description,
  ogTitle: () => event.value?.title,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogImageWidth: 1200,
  ogImageHeight: 630,
  ogUrl: () => `${config.public.siteUrl}/events/${route.params.id}`,
  ogType: 'website',
  ogSiteName: 'WEB-ОИС',
  ogLocale: 'ru_RU',
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <article v-if="event" class="event">
    <NuxtLink to="/" class="back">← Вся афиша</NuxtLink>
    <p class="card__club">{{ event.club?.name }}</p>
    <h1>{{ event.title }}</h1>

    <dl class="facts">
      <dt>Когда</dt>
      <dd>{{ when }}</dd>
      <dt>Где</dt>
      <dd>{{ event.room?.name }}, {{ event.room?.building }}</dd>
      <dt>Места</dt>
      <dd><SeatsLabel :event="event" show-capacity /></dd>
      <template v-if="status === 'published'">
        <dt>Сейчас смотрят</dt>
        <dd><ViewersLabel :key="event.id" :event-id="event.id" /></dd>
      </template>
    </dl>

    <p class="event__description">{{ event.description }}</p>

    <RegisterButton v-if="status === 'published'" :event="event" @changed="refresh()" />
    <p v-else class="event__status" role="status">{{ STATUS[status] ?? 'Запись закрыта' }}</p>
  </article>
</template>
