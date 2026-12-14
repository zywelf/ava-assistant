from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from db_models import Document, Chunk, Conversation, Message
from models import DocumentCreate, SearchResult
from embeddings import embed
from chunking import chunk_text
import hashlib
from config import EMBEDDING_MODEL, MAX_DISTANCE

# The real work of the app. These functions don't know anything about HTTP:
# they get data, use the database and give data back


def compute_hash(text: str) -> str:
    """Give the fingerprint of a text: same text, same fingerprint.

    Example: "ciao" and "ciao" → the same 64 characters, "Ciao" → completely different
    """
    return hashlib.sha256(text.encode()).hexdigest()


class DocumentNotFoundError(Exception):
    """No document has this id, like asking for document 9999 when there are only 10."""

    pass


class DuplicateDocumentError(Exception):
    """A document with the same content is already saved, even if it has another name."""

    pass


def get_documents(db: Session):
    """Return all the documents."""
    return db.scalars(select(Document)).all()


def get_document(db: Session, doc_id: int):
    """Give one document from its id.

    Raise DocumentNotFoundError if no document has this id
    """

    doc = db.get(Document, doc_id)

    if doc is None:
        raise DocumentNotFoundError(f"Document {doc_id} not found")
    return doc


def search_documents(db: Session, keyword: str):
    """Find the documents that contain a word (upper or lower case doesn't matter).

    Example: "auto" finds "Auto" and "AUTO", but not "macchina"
    """
    return db.scalars(
        select(Document).where(Document.content.ilike(f"%{keyword}%"))
    ).all()


def save_chunks(db: Session, document: Document):
    """Split the document content in chunks and save them, each with its embedding.

    Example: a long text becomes chunks 0, 1, 2... all linked to this document
    """
    for position, text in enumerate(chunk_text(document.content)):
        db.add(
            Chunk(
                document_id=document.id,
                position=position,
                content=text,
                embedding=embed(text),  # The embedding of this chunk only
                embedding_model=EMBEDDING_MODEL,  # Remember which model made this embedding
            )
        )


def create_document(db: Session, doc: DocumentCreate):
    """Save a new document and its chunks.

    Raises DuplicateDocumentError if a document with the same content already exists
    """
    content_hash = compute_hash(doc.content)

    # The guard: is this content already saved?
    existing = db.scalars(
        select(Document).where(Document.content_hash == content_hash)
    ).first()
    if existing:
        raise DuplicateDocumentError(f'Already uploaded as "{existing.title}"')

    new_doc = Document(title=doc.title, content=doc.content, content_hash=content_hash)
    db.add(new_doc)
    db.flush()  # Send the document to the DB to get its id, without saving yet
    save_chunks(db, new_doc)
    db.commit()  # Save the document and its chunks together
    db.refresh(new_doc)
    return new_doc


def delete_document(db: Session, doc_id):
    """Delete a document. Its chunks are deleted by the database (cascade).

    Raises DocumentNotFoundError if no document has this id
    """
    doc = db.get(Document, doc_id)
    if doc is None:
        raise DocumentNotFoundError(f"Document {doc_id} not found")
    db.delete(doc)
    db.commit()


def update_document(db: Session, doc_id, doc: DocumentCreate):
    """Change the title and the content of a document, and redo its chunks.

    Raises DocumentNotFoundError if no document has this id,
    and DuplicateDocumentError if another document has the same content
    """

    existing = db.get(Document, doc_id)
    if existing is None:
        raise DocumentNotFoundError(f"Document {doc_id} not found")

    content_hash = compute_hash(doc.content)
    duplicate = db.scalars(
        select(Document).where(
            Document.content_hash == content_hash,
            Document.id != doc_id,
        )
    ).first()
    if duplicate:
        raise DuplicateDocumentError(f'Already uploaded as "{duplicate.title}"')

    existing.title = doc.title
    existing.content = doc.content
    existing.content_hash = content_hash

    rebuild_chunks(db, existing)  # The old chunks belong to the old content
    db.commit()
    return existing


def semantic_search(db: Session, query: str, limit: int = 3) -> list[SearchResult]:
    """Find the chunks closest in meaning to the query.

    Example: "backend tech" finds the README part about FastAPI and PostgreSQL
    """
    query_vector = embed(query)
    distance_rule = Chunk.embedding.cosine_distance(query_vector)
    rows = db.execute(
        select(Chunk, Document.title, distance_rule.label("distance"))
        .join(Document, Chunk.document_id == Document.id)
        .where(distance_rule < MAX_DISTANCE)
        .order_by(distance_rule)  # Compare with the CHUNK, not the document
        .limit(limit)
    ).all()

    # Turn each row (chunk, title, distance) into a result
    return [
        SearchResult(
            document_id=chunk.document_id,
            title=title,
            position=chunk.position,
            content=chunk.content,
            distance=distance,
        )
        for chunk, title, distance in rows
    ]


def rebuild_chunks(db: Session, document: Document):
    """Delete the chunks of a document and make them again from its content.

    Use it when the content changes, or to redo all the chunks (reindex)
    """
    # Delete the old chunks
    db.execute(delete(Chunk).where(Chunk.document_id == document.id))
    # Make the new chunks from the content
    save_chunks(db, document)


def create_conversation(db: Session, title: str) -> Conversation:
    """Start a new chat with Ava.

    Example: "What is Ava built with?" → a conversation with id 1 and that title
    """
    conversation = Conversation(title=title)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def add_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    sources: list | None = None,
) -> Message:
    """Save one message of a conversation, from the user or from Ava.

    Example: role "assistant", content "FastAPI [1]", sources [the README chunk]
    """
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        sources=sources or [],  # no sources -> empty list
    )
    db.add(message)
    db.commit()
    return message


def get_history(db: Session, conversation_id: int) -> list[Message]:
    """Give all the messages of a conversation, from the oldest to the newest.

    Example: conversation 1 → [question, answer, question, answer]
    """
    return db.scalars(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)  # oldest first
    ).all()


class ConversationNotFoundError(Exception):
    """No conversation has this id, like asking for chat 9999 when there are only 3."""

    pass


def get_conversation(db: Session, conversation_id: int) -> Conversation:
    """Give one conversation from its id.

    Raises ConversationNotFoundError if no conversation has this id
    """
    conversation = db.get(Conversation, conversation_id)
    if conversation is None:
        raise ConversationNotFoundError(f"Conversation {conversation_id} not found")
    return conversation


def delete_conversation(db: Session, conversation_id: int):
    """Delete a conversation. Its messages are deleted by the database (cascade).

    Raises ConversationNotFoundError if no conversation has this id
    """
    conversation = get_conversation(
        db, conversation_id
    )  # the guard is inside get_conversation
    db.delete(conversation)
    db.commit()


def list_conversations(db: Session) -> list[Conversation]:
    """Give all the chats, the newest first.

    Example: chat created today, then the one from yesterday
    """
    return db.scalars(
        select(Conversation).order_by(
            Conversation.created_at.desc(), Conversation.id.desc()
        )
    ).all()
