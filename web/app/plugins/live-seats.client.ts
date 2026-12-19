import type { SeatsUpdate } from '~/types/api'

export default defineNuxtPlugin(() => {
  const seats = useLiveSeats()
  const statuses = useLiveStatuses()
  const connection = useLiveConnection()

  onNuxtReady(() => {
    connectLive(
      '/bff/live/seats',
      {
        // снимок: после подключения (и после возвращения скрытой вкладки) числа берём целиком
        snapshot(message) {
          const items: SeatsUpdate[] = JSON.parse(message.data)
          seats.value = Object.fromEntries(items.map(item => [item.event_id, item.free_seats]))
          statuses.value = Object.fromEntries(items.map(item => [item.event_id, item.status]))
        },
        // одно изменение: записались, отменили, поменяли лимит, опубликовали, отклонили
        seats(message) {
          const { event_id, free_seats, status }: SeatsUpdate = JSON.parse(message.data)
          seats.value[event_id] = free_seats
          statuses.value[event_id] = status
        },
      },
      state => (connection.value = state),
    )
  })
})
