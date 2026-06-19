import { v4 as uuidv4 } from 'uuid'

export type ChatMessage = {
  role: 'user' | 'assistant'
  content: string
}

const SESSION_ID_KEY = 'goldenpi_session_id'

export function getSessionId(): string {
  let id = localStorage.getItem(SESSION_ID_KEY)
  if (!id) {
    id = uuidv4()
    localStorage.setItem(SESSION_ID_KEY, id)
  }
  return id
}

export function clearSession(): void {
  localStorage.removeItem(SESSION_ID_KEY)
}

export async function sendMessage(
  message: string,
  history: ChatMessage[],
  onEvent: (event: string, data: any) => void,
): Promise<void> {
  const response = await fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: getSessionId(),
      message,
      history,
    }),
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(`Server error: ${response.status} ${text}`)
  }

  const reader = response.body?.getReader()
  if (!reader) {
    throw new Error('No response body')
  }

  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    let currentEvent: string | null = null
    for (const line of lines) {
      if (line.startsWith('event:')) {
        currentEvent = line.slice(6).trim()
      } else if (line.startsWith('data:') && currentEvent) {
        const dataText = line.slice(5).trim()
        try {
          const data = JSON.parse(dataText)
          onEvent(currentEvent, data)
        } catch {
          onEvent(currentEvent, dataText)
        }
        currentEvent = null
      }
    }
  }
}
