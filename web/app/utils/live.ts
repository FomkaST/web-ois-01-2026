export type LiveState = 'online' | 'reconnecting'

export interface LiveSource {
  close: () => void
}

const HIDDEN_CLOSE_MS = 60_000 // вкладка скрыта дольше минуты — поток закрываем
const RETRY_MS = 3_000

export function connectLive(
  url: string,
  listeners: Record<string, (message: MessageEvent) => void>,
  onState?: (state: LiveState) => void,
): LiveSource {
  let source: EventSource | null = null
  let retryTimer: ReturnType<typeof setTimeout> | undefined
  let hiddenTimer: ReturnType<typeof setTimeout> | undefined
  let suspended = false // поток закрыт из-за скрытой вкладки, переподключаться пока не надо
  let stopped = false

  function open() {
    if (source || suspended || stopped) return
    onState?.('reconnecting')
    const current = new EventSource(url)
    source = current

    current.addEventListener('open', () => onState?.('online'))
    current.addEventListener('error', () => {
      if (current.readyState === EventSource.CLOSED) {
        // браузер сдался (например, сервер ответил 404 или 500) и сам больше не переподключится
        current.close()
        source = null
        onState?.('reconnecting')
        retryTimer = setTimeout(open, RETRY_MS)
      }
      else {
        // CONNECTING: связь оборвалась, браузер пробует подключиться заново сам
        onState?.('reconnecting')
      }
    })
    for (const [name, listener] of Object.entries(listeners)) {
      current.addEventListener(name, listener as EventListener)
    }
  }

  function closeSource() {
    clearTimeout(retryTimer)
    source?.close()
    source = null
  }

  function onVisibilityChange() {
    if (document.visibilityState === 'hidden') {
      clearTimeout(hiddenTimer)
      hiddenTimer = setTimeout(() => {
        suspended = true
        closeSource()
      }, HIDDEN_CLOSE_MS)
    }
    else {
      clearTimeout(hiddenTimer)
      suspended = false
      open() // если поток закрывали — откроет заново; если нет — ничего не сделает
    }
  }

  document.addEventListener('visibilitychange', onVisibilityChange)
  open()

  return {
    close() {
      stopped = true
      document.removeEventListener('visibilitychange', onVisibilityChange)
      clearTimeout(hiddenTimer)
      closeSource()
    },
  }
}
