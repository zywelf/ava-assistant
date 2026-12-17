import { uploadDocument } from '../api'
import ChatWindow from '../components/ChatWindow'
import DocumentUpload from '../components/DocumentUpload'
import type { Message } from '../types'
import { useEffect } from 'react'
import { useNavigate, useParams } from 'react-router'

interface ChatPageProps {
  messages: Message[]
  thinking: boolean
  error: string
  onSend: (question: string) => Promise<number | undefined>
  onOpen: (id: number) => void
  onNew: () => void
}

function ChatPage({ messages, thinking, error, onSend, onOpen, onNew }: ChatPageProps) {
  const { id } = useParams() // "/chat/5" → id = "5" (text!)
  const navigate = useNavigate()

  useEffect(() => {
    if (id) {
      onOpen(Number(id)) // the id arrives as text: turn it into a number
    } else {
      onNew() // no id in the address: an empty chat
    }
  }, [id, onOpen, onNew]) // run again every time the id in the address changes

  async function handleSend(question: string) {
    const newId = await onSend(question)
    if (newId && !id) navigate(`/chat/${newId}`) // only when the chat was just created
  }

  return (
    <>
      <ChatWindow messages={messages} thinking={thinking} error={error} onSend={handleSend} />
      <DocumentUpload
        onUpload={async (file) => {
          await uploadDocument(file)
        }}
      />
    </>
  )
}

export default ChatPage
