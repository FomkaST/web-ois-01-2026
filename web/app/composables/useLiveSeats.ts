import type { MaybeRefOrGetter } from 'vue'
import type { EventItem } from '~/types/api'

// свободные места по номеру мероприятия, как их прислал поток
export const useLiveSeats = () => useState<Record<number, number>>('live-seats', () => ({}))

// статус мероприятия по номеру, как его прислал поток (published, cancelled, rejected ...)
export const useLiveStatuses = () => useState<Record<number, string>>('live-statuses', () => ({}))

// состояние связи для индикатора в шапке; idle — пока скрипты ещё не запустились
export const useLiveConnection = () => useState<'idle' | LiveState>('live-connection', () => 'idle')

// Актуальный статус: сначала то, что пришло по потоку, иначе то, что загрузила страница
export function useEventStatus(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'status'>>) {
  const statuses = useLiveStatuses()
  return computed(() => {
    const { id, status } = toValue(event)
    return statuses.value[id] ?? status
  })
}

// Свободные места: у неопубликованного (отменённого, отклонённого) мероприятия мест нет
export function useFreeSeats(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'free_seats' | 'status'>>) {
  const live = useLiveSeats()
  const status = useEventStatus(event)
  return computed(() => {
    const { id, free_seats } = toValue(event)
    if (status.value !== 'published') return 0
    return live.value[id] ?? free_seats
  })
}
