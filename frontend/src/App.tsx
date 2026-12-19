import { useEffect, useState } from 'react'
import { useConversations } from './hooks/useConversations'
import ChatList from './components/ChatList'
import { NavLink, Route, Routes, useNavigate } from 'react-router'
import ChatPage from './pages/ChatPage'
import LibraryPage from './pages/LibraryPage'
import SearchPage from './pages/SearchPage'

function App() {
  const [mode, setMode] = useState<'ultron' | 'vision'>('ultron')
  const chat = useConversations()
  const navigate = useNavigate()

  const navClass = ({ isActive }: { isActive: boolean }) =>
    `rounded-lg px-3 py-2 text-sm transition ${isActive ? 'bg-zinc-800 text-zinc-100' : 'text-zinc-400 hover:bg-zinc-900'}`

  const chatPage = (
    <ChatPage
      messages={chat.messages}
      thinking={chat.thinking}
      error={chat.error}
      onSend={chat.sendQuestion}
      onOpen={chat.selectConversation}
      onNew={chat.startNewChat}
    />
  )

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

        <nav className="flex flex-col gap-1">
          <NavLink to="/library" className={navClass}>
            Library
          </NavLink>
          <NavLink to="/search" className={navClass}>
            Semantic search
          </NavLink>
        </nav>

        <ChatList
          conversations={chat.conversations}
          selectedId={chat.selectedId}
          onDelete={async (id) => {
            await chat.removeConversation(id)
            if (id === chat.selectedId) navigate('/')
          }}
          onNewChat={() => navigate('/')} // go to the chat page
          onSelect={(id) => navigate(`/chat/${id}`)}
        />
      </aside>

      {/* CENTER: the open chat */}
      <main className="flex-1 h-screen overflow-y-auto p-8">
        <div className="max-w-3xl mx-auto h-full">
          <Routes>
            <Route path="/" element={chatPage} />
            <Route path="/chat/:id" element={chatPage} />
            <Route path="/library" element={<LibraryPage />} />
            <Route path="/search" element={<SearchPage />} />
          </Routes>
        </div>
      </main>
    </div>
  )
}

export default App
