import { useEffect, useState } from 'react'
import type { DocumentItem } from './types'
import { useDocuments } from './hooks/useDocuments'
import DocumentForm from './components/DocumentForm'
import DocumentList from './components/DocumentList'
import DocumentUpload from './components/DocumentUpload'
import DocumentSearch from './components/DocumentSearch'
import Section from './components/Section'
import { useConversations } from './hooks/useConversations'
import ChatList from './components/ChatList'
import ChatWindow from './components/ChatWindow'

function App() {
  const { docs, loading, loadError, createDoc, updateDoc, removeDoc, uploadDoc } = useDocuments()
  const [editingDoc, setEditingDoc] = useState<DocumentItem | null>(null)
  const [mode, setMode] = useState<'ultron' | 'vision'>('ultron')
  const chat = useConversations()

  useEffect(() => {
    document.documentElement.dataset.mode = mode
  }, [mode])

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex">
      {/* SIDEBAR: the chats and the library */}
      <aside className="w-80 shrink-0 border-r border-zinc-800 p-4 flex flex-col gap-6 overflow-y-auto h-screen overflow-x-hidden">
        <h1 className="text-3xl font-bold tracking-tight">
          <button
            type="button"
            onClick={() => setMode((m) => (m === 'ultron' ? 'vision' : 'ultron'))}
            aria-label="Toggle theme mode"
            className="text-accent cursor-pointer"
          >
            ⬢
          </button>{' '}
          AVA
        </h1>

        <ChatList
          conversations={chat.conversations}
          selectedId={chat.selectedId}
          onSelect={chat.selectConversation}
          onDelete={chat.removeConversation}
          onNewChat={chat.startNewChat}
        />

        <h2 className="text-xs uppercase tracking-wide text-zinc-500">Library</h2>
        {/* move here: Upload, Semantic Search, Your documents, New document (in this order) */}
        <Section title="Upload a file" description="Supported formats: TXT, MD, CSV, LOG, PDF">
          <DocumentUpload onUpload={uploadDoc} />
        </Section>
        <Section title="Semantic Search" description="Search by meaning, not by exact words">
          <DocumentSearch />
        </Section>
        <Section title={`Your documents (${docs.length})`} description="All your saved documents">
          {loading ? (
            <div className="flex justify-center py-10">
              <div className="h-8 w-8 border-4 border-zinc-700 border-t-accent rounded-full animate-spin"></div>
            </div>
          ) : loadError ? (
            <p className="text-red-500 text-center py-10">{loadError}</p>
          ) : (
            <DocumentList docs={docs} onEdit={(doc) => setEditingDoc(doc)} onDelete={removeDoc} />
          )}
        </Section>
        <Section
          title={editingDoc ? 'Edit document' : 'New document'}
          description={editingDoc ? `Editing "${editingDoc.title}"` : 'Write a title and content by hand'}
        >
          <DocumentForm
            key={editingDoc?.id ?? 'new'}
            editingDoc={editingDoc}
            onCreate={createDoc}
            onUpdate={updateDoc}
            onCancel={() => setEditingDoc(null)}
          />
        </Section>
      </aside>

      {/* CENTER: the open chat */}
      <main className="flex-1 h-screen overflow-y-auto p-8">
        <div className="max-w-3xl mx-auto">
          <ChatWindow
            messages={chat.messages}
            thinking={chat.thinking}
            error={chat.error}
            onSend={chat.sendQuestion}
          />
        </div>
      </main>
    </div>
  )
}

export default App
