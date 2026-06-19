import { useEffect, useRef, useState } from 'react'
import { type ChatMessage, sendMessage } from '../api'
import Message from './Message'

const PROGRESS_LABELS: Record<string, string> = {
  rewriting: 'Understanding your question…',
  tool_call_goldenpi_list_bonds: 'Searching GoldenPi bonds…',
  tool_call_goldenpi_search_bonds: 'Searching GoldenPi bonds…',
  tool_call_goldenpi_get_bond_details: 'Fetching bond details…',
}

const EXAMPLE_PROMPTS = [
  'Show me AAA rated bonds with highest yield',
  'What is the minimum investment for corporate bonds?',
  'Compare tax-free vs taxable bonds',
]

export default function Chat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [progress, setProgress] = useState<string[]>([])
  const abortRef = useRef(false)
  const chatContainerRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const wasLoadingRef = useRef(false)

  useEffect(() => {
    chatContainerRef.current?.scrollTo({
      top: chatContainerRef.current.scrollHeight,
      behavior: 'smooth',
    })
  }, [messages])

  useEffect(() => {
    const isTouch =
      typeof window !== 'undefined' &&
      window.matchMedia('(pointer: coarse)').matches
    if (wasLoadingRef.current && !isLoading && !isTouch) {
      inputRef.current?.focus({ preventScroll: true })
    }
    wasLoadingRef.current = isLoading
  }, [isLoading])

  const handleSubmit = async () => {
    if (!input.trim() || isLoading) return

    const userMessage: ChatMessage = { role: 'user', content: input.trim() }
    const updatedMessages = [...messages, userMessage]
    setMessages(updatedMessages)
    setInput('')
    setIsLoading(true)
    setProgress([])
    abortRef.current = false

    const assistantMessage: ChatMessage = { role: 'assistant', content: '' }
    setMessages([...updatedMessages, assistantMessage])

    try {
      await sendMessage(userMessage.content, updatedMessages, (event, data) => {
        if (abortRef.current) return

        if (event === 'token') {
          setProgress((prev) => prev.filter((p) => !p.startsWith('Understanding')))
          assistantMessage.content += data.token
          setMessages((prev) => {
            const next = [...prev]
            next[next.length - 1] = { ...assistantMessage }
            return next
          })
        } else if (event === 'tool_call') {
          const label = PROGRESS_LABELS[`tool_call_${data.tool}`] || `Running ${data.tool}…`
          setProgress((prev) => [...prev, label])
        } else if (event === 'tool_result') {
          setProgress((prev) => prev.filter((p) => !p.includes(data.tool?.replace('goldenpi_', ''))))
        } else if (event === 'done') {
          setProgress([])
        }
      })
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Unknown error'
      assistantMessage.content = `Sorry, something went wrong: ${errorMsg}`
      setMessages((prev) => {
        const next = [...prev]
        next[next.length - 1] = assistantMessage
        return next
      })
    } finally {
      setIsLoading(false)
      setProgress([])
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleExampleClick = (text: string) => {
    setInput(text)
  }

  return (
    <div className="app">
      <div className="header">
        <img
          src="/goldenpi-logo.svg"
          alt="GoldenPi"
          className="header-logo"
        />
        <p className="header-tagline">Ask about bonds, investing, or discover live bond data</p>
      </div>

      <div className="chat-container" ref={chatContainerRef}>
        {messages.length === 0 && (
          <div className="empty-state">
            <div className="empty-state-title">Welcome to GoldenPi Bond Assistant</div>
            <div className="empty-state-subtitle">
              Your AI companion for bond investing. Ask anything about fixed-income products,
              taxation, or explore live bonds from GoldenPi.
            </div>
            <div className="empty-state-examples">
              {EXAMPLE_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  className="empty-state-example"
                  onClick={() => handleExampleClick(prompt)}
                  disabled={isLoading}
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((msg, index) => (
          <Message key={index} message={msg} />
        ))}
        {isLoading && (
          <div className="assistant">
            <div className="progress-container">
              <span className="progress-chip">
                {progress[0] ?? 'Thinking…'}
              </span>
            </div>
          </div>
        )}
      </div>

      <div className="input-container">
        <textarea
          ref={inputRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about bonds, tax, or find bonds..."
          rows={1}
        />
        <button onClick={handleSubmit} disabled={isLoading || !input.trim()} aria-label="Send">
          <span className="send-text">Send</span>
          <svg
            className="send-icon"
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>
    </div>
  )
}
