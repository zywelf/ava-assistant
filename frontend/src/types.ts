export interface DocumentItem {
  id: number
  title: string
  content: string
}

export interface SearchResult {
  document_id: number
  title: string
  position: number
  content: string
  distance: number
}

export interface CitedSource extends SearchResult {
  number: number
}

export interface Conversation {
  id: number
  title: string
  created_at: string
}

export interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
  sources: CitedSource[]
  created_at: string
}

export type StreamPacket = { type: 'token'; content: string } | { type: 'sources'; sources: CitedSource[] }
