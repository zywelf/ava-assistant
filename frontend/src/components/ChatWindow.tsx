import type { Message } from '../types'
import { useState } from 'react'
import ChatMessage from './ChatMessage'

interface ChatWindowProps {
  messages: Message[]
  thinking: boolean
  error: string
  onSend: (question: string) => void
}

function ChatWindow({ messages, thinking, error, onSend }: ChatWindowProps) {
  const [question, setQuestion] = useState<string>('')

  function handleSubmit() {
    onSend(question)
    setQuestion('') // empty the box, ready for the next question
  }

  return (
    <div className="flex flex-col gap-4">
      {messages.length === 0 && !thinking && <p className="text-zinc-500 text-center py-10">Ask something about your documents</p>}

      {messages.map((message) => (
        <ChatMessage key={message.id} message={message} />
      ))}

      {thinking && <p className="text-zinc-500 text-sm animate-pulse">Thinking…</p>}
      {error && <p className="text-red-500 text-sm">{error}</p>}

      <form
        onSubmit={(e) => {
          e.preventDefault() // Stop the page from reloading
          handleSubmit()
        }}
        className="flex gap-3"
      >
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your documents..."
          className="flex-1 bg-zinc-950 border border-zinc-700 rounded px-3 py-2 text-zinc-100 placeholder-zinc-500 focus:outline-none focus:ring-2 focus:ring-accent"
        />
        <button
          disabled={question.trim() === '' || thinking}
          className="bg-accent-strong text-accent-contrast rounded px-4 py-2 font-medium hover:bg-accent transition uppercase tracking-wide disabled:cursor-not-allowed disabled:opacity-50"
        >
          Ask
        </button>
      </form>
    </div>
  )
}

export default ChatWindow
