<script setup lang="ts">
import type { EventItem } from '~/types/api'

definePageMeta({ middleware: 'auth' })
useSeoMeta({ title: 'Изменить мероприятие', robots: 'noindex' })

const route = useRoute()
const user = useUser()

const { data: event, error } = await useFetch<EventItem>(() => `/api/events/${route.params.id}`)

if (error.value) {
  const notFound = error.value.status === 404 || error.value.status === 422
  throw createError({
    status: notFound ? 404 : 502,
    statusText: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого мероприятия нет' : 'Не удалось загрузить мероприятие',
    fatal: true,
  })
}

// Прямой заход по адресу: чужое мероприятие менять нельзя. Настоящую проверку делает API (403 на PATCH),
// здесь мы просто не показываем форму, которая всё равно не сработает.
if (event.value && !canManage(user.value, event.value)) {
  throw createError({
    status: 403,
    statusText: 'Forbidden',
    message: 'Менять мероприятие могут организаторы его клуба и администратор',
    fatal: true,
  })
}
</script>

<template>
  <div v-if="event">
    <NuxtLink :to="`/events/${event.id}`" class="back">← К мероприятию</NuxtLink>
    <EventForm :event="event" />
  </div>
</template>
