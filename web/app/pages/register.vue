<script setup lang="ts">
import type { User } from '~/types/api'

const route = useRoute()
const user = useUser()

const fullName = ref('')
const email = ref('')
const password = ref('')
const errors = reactive({ email: '', password: '', full_name: '', common: '' })
const pending = ref(false)

const next = computed(() => {
  const value = String(route.query.next ?? '/')
  return value.startsWith('/') && !value.startsWith('//') && !value.startsWith('/\\') ? value : '/'
})

type Problem = { loc?: unknown[], msg?: string }

// Раскладывает ответ API по полям формы
function showErrors(e: unknown) {
  Object.assign(errors, { email: '', password: '', full_name: '', common: '' })
  const status = (e as { status?: number })?.status
  const data = (e as { data?: { detail?: unknown, registered?: boolean } })?.data
  const detail = data?.detail

  if (status === 409) {
    errors.email = 'Этот email уже зарегистрирован'
  }
  else if (status === 422 && Array.isArray(detail)) {
    for (const item of detail as Problem[]) {
      const field = String(item.loc?.at(-1) ?? '')
      if (field === 'password') errors.password = 'Пароль — не короче 15 символов'
      else if (field === 'email') errors.email = 'Проверьте адрес почты'
      else if (field === 'full_name') errors.full_name = 'Укажите имя: от 2 до 200 символов'
      else errors.common = apiErrorMessage(e)
    }
  }
  else {
    errors.common = apiErrorMessage(e)
  }
}

async function submit() {
  pending.value = true
  Object.assign(errors, { email: '', password: '', full_name: '', common: '' })
  try {
    user.value = await $fetch<User>('/bff/register', {
      method: 'POST',
      body: { full_name: fullName.value.trim(), email: email.value.trim(), password: password.value },
    })
    await navigateTo(next.value)
  }
  catch (e) {
    showErrors(e)
  }
  finally {
    pending.value = false
  }
}

useSeoMeta({ title: 'Регистрация', robots: 'noindex' })
</script>

<template>
  <form class="form" @submit.prevent="submit">
    <h1>Регистрация</h1>

    <label class="field">
      <span>Имя</span>
      <input v-model="fullName" autocomplete="name" required minlength="2" maxlength="200" :aria-invalid="!!errors.full_name">
      <small v-if="errors.full_name" class="form__error">{{ errors.full_name }}</small>
    </label>

    <label class="field">
      <span>Email</span>
      <input v-model="email" type="email" autocomplete="username" required :aria-invalid="!!errors.email">
      <small v-if="errors.email" class="form__error">{{ errors.email }}</small>
    </label>

    <label class="field">
      <span>Пароль</span>
      <input
        v-model="password"
        type="password"
        autocomplete="new-password"
        required
        minlength="15"
        :aria-invalid="!!errors.password"
      >
      <small class="form__hint">Не короче 15 символов</small>
      <small v-if="errors.password" class="form__error">{{ errors.password }}</small>
    </label>

    <p v-if="errors.common" class="form__error" role="alert">
      {{ errors.common }}
      <NuxtLink v-if="errors.common.startsWith('Аккаунт создан')" :to="{ path: '/login', query: { next } }">Войти</NuxtLink>
    </p>
    <button class="button" :disabled="pending">{{ pending ? 'Регистрируем…' : 'Зарегистрироваться' }}</button>
    <p class="form__hint">Уже есть аккаунт? <NuxtLink :to="{ path: '/login', query: { next } }">Войти</NuxtLink></p>
  </form>
</template>
