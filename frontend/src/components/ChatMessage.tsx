import { useState } from 'react'
import type { Message } from '../types'

interface ChatMessageProps {
  message: Message
}

function ChatMessage({ message }: ChatMessageProps) {
  const [openSource, setOpenSource] = useState<number | null>(null)

  // The user's question: just the text, on the right
  if (message.role === 'user') {
    return <div className="self-end max-w-[80%] rounded-lg bg-zinc-800 px-4 py-2 text-zinc-100">{message.content}</div>
  }

  // Ava's answer: the text with clickable citations, then the cited sources
  return (
    <div className="flex flex-col gap-2">
      <p className="border-l-4 border-accent pl-4 text-zinc-100 whitespace-pre-wrap">
        {message.content.split(/(\[[\d,\s]+\])/).map((part, i) =>
          /^\[[\d,\s]+\]$/.test(part) ? (
            <span
              key={i}
              onClick={() => setOpenSource(Number(part.match(/\d+/)?.[0]))}
              className="text-accent font-semibold cursor-pointer"
            >
              {part}
            </span>
          ) : (
            part
          )
        )}
      </p>
      {message.sources.length > 0 && (
            <ol className="flex flex-col gap-2">
              {message.sources.map((source) => (
                <li
                  key={`${source.document_id}-${source.position}`}
                  onClick={() => setOpenSource(openSource === source.number ? null : source.number)}
                  className={`bg-zinc-950 border rounded-lg p-3 cursor-pointer hover:border-accent/50 transition-colors duration-300 ${
                    openSource === source.number ? 'border-accent' : 'border-zinc-800'
                  }`}
                >
                  <h3 className="text-sm font-semibold text-zinc-300">
                    <span className="text-accent mr-2">[{source.number}]</span>
                    {source.title}
                    <span className="text-zinc-500 font-normal"> · part {source.position + 1}</span>
                  </h3>
                  <p
                    className={`text-zinc-500 text-xs mt-1 ${openSource === source.number ? '' : 'line-clamp-2'}`}
                  >
                    {source.content}
                  </p>
                </li>
              ))}
            </ol>
          )}
    </div>
  )
}

export default ChatMessage
