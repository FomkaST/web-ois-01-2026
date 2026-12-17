<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

// Одна форма для создания и изменения. Если передан event — это изменение.
const props = defineProps<{ event?: EventItem }>()

const editing = computed(() => !!props.event)

const { data: options } = await useFetch<{ clubs: Club[], rooms: Room[] }>('/bff/event-form')

const onlyClub = options.value?.clubs.length === 1 ? options.value.clubs[0]!.id : null

// При изменении дата и время берутся в Томске, а не в часовом поясе браузера
const start = props.event ? toTomskFields(props.event.starts_at) : null
const end = props.event ? toTomskFields(props.event.ends_at) : null

const form = reactive({
  title: props.event?.title ?? '',
  description: props.event?.description ?? '',
  club_id: (props.event?.club_id ?? onlyClub) as number | null,
  room_id: (props.event?.room_id ?? null) as number | null,
  date: start?.date ?? '',
  start: start?.time ?? '18:00',
  end: end?.time ?? '20:00',
  capacity: props.event?.capacity ?? 30,
})
const room = computed(() => options.value?.rooms.find(r => r.id === form.room_id))

const error = ref('')
const pending = ref(false)

async function submit() {
  error.value = ''
  pending.value = true
  const body = {
    title: form.title,
    description: form.description,
    room_id: form.room_id,
    starts_at: fromTomskFields(form.date, form.start),
    ends_at: fromTomskFields(form.date, form.end),
    capacity: form.capacity,
  }
  try {
    const saved = props.event
      ? await $fetch<EventItem>(`/bff/events/${props.event.id}`, { method: 'PATCH', body })
      : await $fetch<EventItem>('/bff/events', { method: 'POST', body: { ...body, club_id: form.club_id } })
    clearNuxtData() // страница мероприятия не должна показать старые данные из кеша
    await navigateTo(`/events/${saved.id}`)
  }
  catch (e) {
    error.value = apiErrorMessage(e)
  }
  finally {
    pending.value = false
  }
}
</script>

<template>
  <form class="form form--wide" @submit.prevent="submit">
    <h1>{{ editing ? 'Изменить мероприятие' : 'Новое мероприятие' }}</h1>

    <label class="field">
      <span>Название</span>
      <input v-model.trim="form.title" required minlength="3" maxlength="200">
    </label>

    <label class="field">
      <span>Описание</span>
      <textarea v-model.trim="form.description" rows="4" maxlength="5000" />
    </label>

    <div class="form__row">
      <label class="field">
        <span>Клуб</span>
        <!-- клуб у существующего мероприятия не меняется: API его не принимает -->
        <select v-model.number="form.club_id" required :disabled="editing">
          <option :value="null" disabled>Выберите клуб</option>
          <option v-for="club in options?.clubs" :key="club.id" :value="club.id">{{ club.name }}</option>
          <option v-if="editing && !options?.clubs.some(c => c.id === form.club_id)" :value="form.club_id!">
            {{ event?.club?.name }}
          </option>
        </select>
      </label>
      <label class="field">
        <span>Аудитория</span>
        <select v-model.number="form.room_id" required>
          <option :value="null" disabled>Выберите аудиторию</option>
          <option v-for="r in options?.rooms" :key="r.id" :value="r.id">{{ r.name }} — до {{ r.capacity }} мест</option>
        </select>
      </label>
    </div>

    <div class="form__row">
      <label class="field">
        <span>Дата</span>
        <input v-model="form.date" type="date" required>
      </label>
      <label class="field">
        <span>Начало</span>
        <input v-model="form.start" type="time" required>
      </label>
      <label class="field">
        <span>Конец</span>
        <input v-model="form.end" type="time" required>
      </label>
      <label class="field">
        <span>Мест</span>
        <input v-model.number="form.capacity" type="number" required min="1" :max="room?.capacity ?? 1000">
      </label>
    </div>

    <p class="form__hint">
      Время — по Томску.
      <template v-if="!editing">После создания мероприятие уходит на модерацию.</template>
    </p>
    <p v-if="error" class="form__error" role="alert">{{ error }}</p>
    <button class="button" :disabled="pending">
      {{ pending ? 'Сохраняем…' : editing ? 'Сохранить' : 'Создать' }}
    </button>
  </form>
</template>
