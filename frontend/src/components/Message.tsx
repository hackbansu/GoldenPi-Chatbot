import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { ChatMessage } from '../api'

interface Props {
  message: ChatMessage
}

export default function Message({ message }: Props) {
  const isUser = message.role === 'user'

  if (!message.content) {
    return;
  }

  return (
    <div className={`message ${message.role}`}>
      <div className="message-header">
        <div className="message-avatar">{isUser ? 'Y' : 'G'}</div>
        <div className="role">{isUser ? 'You' : 'GoldenPi Assistant'}</div>
      </div>

      <div className="message-content">
        {isUser ? (
          message.content
        ) : (
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
        )}
      </div>
    </div>
  )
}
