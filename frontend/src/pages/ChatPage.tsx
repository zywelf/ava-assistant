import { uploadDocument } from '../api'
import ChatWindow from '../components/ChatWindow'
import DocumentUpload from '../components/DocumentUpload'
import type { Message } from '../types'

interface ChatPageProps {
  messages: Message[]
  thinking: boolean
  error: string
  onSend: (question: string) => void
}

function ChatPage({ messages, thinking, error, onSend }: ChatPageProps) {
  return (
    <>
      <ChatWindow messages={messages} thinking={thinking} error={error} onSend={onSend} />
      <DocumentUpload
        onUpload={async (file) => {
          await uploadDocument(file)
        }}
      />
    </>
  )
}

export default ChatPage
