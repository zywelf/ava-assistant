import type { Conversation } from '../types'

interface ChatListProps {
  conversations: Conversation[]
  selectedId: number | null
  onSelect: (id: number) => void
  onDelete: (id: number) => void
  onNewChat: () => void
}

function ChatList({ conversations, selectedId, onSelect, onDelete, onNewChat }: ChatListProps) {
  return (
    <div className="flex flex-col gap-3">
      <button
        onClick={onNewChat}
        className="rounded-lg bg-accent-strong px-4 py-2 text-sm font-semibold text-accent-contrast hover:bg-accent transition"
      >
        + New Chat
      </button>

      {conversations.length === 0 ? (
        <p className="text-zinc-500 text-sm">No chat created yet</p>
      ) : (
        <ul className="flex flex-col gap-1">
          {conversations.map((conversation) => (
            <li
              key={conversation.id}
              onClick={() => onSelect(conversation.id)}
              className={`flex items-center justify-between gap-2 rounded-lg px-3 py-2 text-sm cursor-pointer transition ${selectedId === conversation.id ? 'bg-zinc-800 text-zinc-100' : 'text-zinc-400 hover:bg-zinc-900'}`}
            >
              <span className="truncate">{conversation.title}</span>
              <button
                onClick={(e) => {
                  e.stopPropagation() // Stop the click here, or the <li> would also open the chat we are deleting
                  onDelete(conversation.id)
                }}
                aria-label="Delete chat"
                className="text-zinc-500 hover:text-red-500"
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export default ChatList
