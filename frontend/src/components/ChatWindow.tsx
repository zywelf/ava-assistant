import type { Message } from '../types'
import { useEffect, useRef, useState } from 'react'
import ChatMessage from './ChatMessage'
import { ArrowRight, Paperclip, Plus } from 'lucide-react'

interface ChatWindowProps {
  messages: Message[]
  thinking: boolean
  error: string
  onSend: (question: string) => void
  onUpload: (file: File) => Promise<void>
}

function ChatWindow({ messages, thinking, error, onSend, onUpload }: ChatWindowProps) {
  const [question, setQuestion] = useState<string>('')
  const [menuOpen, setMenuOpen] = useState<boolean>(false)
  const [uploadError, setUploadError] = useState<string>('')
  const [uploadSuccess, setUploadSuccess] = useState<string>('')
  const [inputKey, setInputKey] = useState<number>(0)
  const [uploading, setUploading] = useState<boolean>(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const bottomRef = useRef<HTMLDivElement>(null) // a remote pointed at the end of the chat

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function handleSubmit() {
    onSend(question)
    setQuestion('') // empty the box, ready for the next question
  }

  async function handleUpload(file: File) {
    try {
      setUploadError('')
      setUploading(true)
      await onUpload(file)
      setUploadSuccess(`"${file.name}" uploaded successfully`)
      setTimeout(() => setUploadSuccess(''), 3000)
    } catch (e) {
      setUploadError(e instanceof Error ? e.message : 'Upload failed')
    } finally {
      setUploading(false)
      setInputKey((k) => k + 1) // reset the file box, so the same file can be picked again
    }
  }

  const form = (
    <form
      onSubmit={(e) => {
        e.preventDefault() // Stop the page from reloading
        handleSubmit()
      }}
      className="relative w-full max-w-2xl mx-auto"
    >
      <div className="flex items-center gap-2 bg-zinc-950 border border-zinc-700 rounded-2xl px-3 py-2 focus-within:ring-2 focus-within:ring-accent">
        <button
          type="button" // not a send button: it only opens the menu
          onClick={() => setMenuOpen((m) => (m ? false : true))}
          aria-label="Add"
          title="Add"
          disabled={uploading}
          className="rounded-full p-1.5 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-100 transition cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Plus size={18} />
        </button>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your documents..."
          className="flex-1 min-w-0 bg-transparent py-1 text-zinc-100 placeholder-zinc-500 focus:outline-none"
        />
        <button
          disabled={question.trim() === '' || thinking}
          aria-label="Send"
          title="Send"
          className="rounded-full p-1.5 bg-accent-strong text-accent-contrast hover:bg-accent transition cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
        >
          <ArrowRight size={18} />
        </button>
      </div>
      {uploading && <p className="mt-2 text-sm text-zinc-500 animate-pulse">Uploading…</p>}
      {uploadError && <p className="mt-2 text-sm text-red-500">{uploadError}</p>}
      {uploadSuccess && <p className="mt-2 text-sm text-emerald-500">{uploadSuccess}</p>}

      {/* The menu above the box */}
      {menuOpen && (
        <div className="absolute bottom-full left-0 mb-2 w-56 rounded-xl border border-zinc-800 bg-zinc-900 p-1 shadow-lg">
          <button
            type="button"
            onClick={() => {
              setMenuOpen(false) // close the menu
              fileInputRef.current?.click() // press the hidden file box
            }}
            className="w-full flex items-center gap-3 rounded-lg px-3 py-2 text-left hover:bg-zinc-800 transition cursor-pointer"
          >
            <Paperclip size={16} className="mt-0.5 text-zinc-400" />
            <span>
              <span className="block text-sm">Upload a file</span>
              <span className="block text-xs text-zinc-500">TXT, MD, CSV, LOG, PDF</span>
            </span>
          </button>
        </div>
      )}
      <input
        key={inputKey}
        ref={fileInputRef}
        type="file"
        accept=".txt,.md,.csv,.log,.pdf" // only the formats Ava can read
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0] ?? null
          if (file) handleUpload(file)
        }}
      />
    </form>
  )

  const isEmpty = messages.length === 0 && !thinking
  const last = messages[messages.length - 1]
  const waiting = thinking && last?.content === '' // Ava hasn't written anything yet

  if (isEmpty) {
    return (
      <div className="h-full flex flex-col items-center justify-center gap-6">
        <h1 className="text-3xl font-semibold">Where should we begin?</h1>
        {form}
        {error && <p className="text-red-500 text-sm">{error}</p>}
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col gap-4">
      <div className="flex-1 overflow-y-auto flex flex-col gap-6 no-scrollbar">
        {messages
          .filter((m) => m.content !== '')
          .map((message) => (
            <ChatMessage key={message.id} message={message} />
          ))}

        {waiting && <p className="text-zinc-500 text-sm animate-pulse">Thinking…</p>}
        {error && <p className="text-red-500 text-sm">{error}</p>}
        <div ref={bottomRef} />
      </div>
      {form}
    </div>
  )
}

export default ChatWindow
