import { useEffect, useState, useCallback } from 'react'
import type { Conversation, Message } from '../types'
import {
  createConversation,
  deleteConversation,
  getConversations,
  getMessages,
  sendMessageStream,
} from '../api'

export function useConversations() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [thinking, setThinking] = useState<boolean>(false)
  const [error, setError] = useState<string>('')

  // Load the list of chats once, when the page opens
  useEffect(() => {
    getConversations()
      .then(setConversations)
      .catch((e) => setError(e instanceof Error ? e.message : 'Could not load your chats'))
  }, [])

  /** Open a chat: mark it as selected and load its messages. */
  const selectConversation = useCallback(async (id: number) => {
    try {
      setError('')
      setSelectedId(id)
      setMessages(await getMessages(id))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load your messages')
    }
  }, [])

  /** Go back to an empty chat, ready for a new question (saved only when the first question is sent). */
  const startNewChat = useCallback(() => {
    setSelectedId(null)
    setMessages([])
    setError('')
  }, [])

  /** Send a question in the open chat; if no chat is open, start one first. */
  async function sendQuestion(question: string): Promise<number | undefined> {
    try {
      setError('')
      setThinking(true)

      const tempMessage: Message = {
        id: -1, // fake id: the real one comes from the server
        role: 'user',
        content: question,
        sources: [],
        created_at: new Date().toISOString(), // "now" as text
      }
      const tempAnswer: Message = {
        id: -2, // fake id: the real one comes from the server
        role: 'assistant',
        content: '', // empty: it grows piece by piece
        sources: [],
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, tempMessage, tempAnswer])

      let id = selectedId
      if (id === null) {
        const conversation = await createConversation(question) // the question becomes the title
        setConversations((list) => [conversation, ...list]) // the new chat on top
        setSelectedId(conversation.id)
        id = conversation.id
      }

      await sendMessageStream(
        id,
        question,
        (piece) =>
          setMessages((prev) =>
            prev.map((m) => (m.id === tempAnswer.id ? { ...m, content: m.content + piece } : m))
          ),
        (sources) => setMessages((prev) => prev.map((m) => (m.id === tempAnswer.id ? { ...m, sources } : m)))
      )
      setMessages(await getMessages(id))
      return id
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not send your question')
    } finally {
      setThinking(false)
    }
  }

  /** Delete a chat; if it was the open one, go back to an empty chat. */
  async function removeConversation(id: number) {
    try {
      setError('')
      await deleteConversation(id)
      setConversations((list) => list.filter((c) => c.id !== id))
      if (id === selectedId) {
        startNewChat()
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not delete your chat')
    }
  }

  return {
    conversations,
    selectedId,
    messages,
    thinking,
    error,
    selectConversation,
    startNewChat,
    sendQuestion,
    removeConversation,
  }
}
