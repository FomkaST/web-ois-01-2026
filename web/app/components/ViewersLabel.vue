<script setup lang="ts">
const props = defineProps<{ eventId: number }>()

const viewers = ref<number | null>(null)
let source: LiveSource | undefined

onMounted(() => {
  source = connectLive(`/bff/live/events/${props.eventId}/viewers`, {
    viewers(message) {
      viewers.value = JSON.parse(message.data).viewers
    },
  })
})

// ушли со страницы — поток закрываем, зрителем быть перестаём
onBeforeUnmount(() => source?.close())
</script>

<template>
  <span class="viewers">{{ viewers ?? '…' }}</span>
</template>
