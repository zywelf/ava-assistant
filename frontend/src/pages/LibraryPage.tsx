import { useState } from 'react'
import type { DocumentItem } from '../types'
import { useDocuments } from '../hooks/useDocuments'
import DocumentForm from '../components/DocumentForm'
import DocumentList from '../components/DocumentList'
import Section from '../components/Section'

function LibraryPage() {
  const { docs, loading, loadError, createDoc, updateDoc, removeDoc } = useDocuments()
  const [editingDoc, setEditingDoc] = useState<DocumentItem | null>(null)

  return (
    <div className="flex flex-col gap-6">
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
    </div>
  )
}

export default LibraryPage
