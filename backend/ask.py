import re
from sqlalchemy.orm import Session
from models import CitedSource
import services
import rag
import llm
import logging
import json

logger = logging.getLogger(__name__)  # a diary named after this file: "ask"
# Show INFO lines too (alembic.ini hides everything below WARNING)
logger.setLevel(logging.INFO)

# What Ava says when the search finds nothing (used also by evals.py)
NOT_FOUND_ANSWER = "I couldn't find anything about this in your documents."


def find_results(db: Session, question: str, history: list | None = None) -> list:
    """Find the document parts that can answer the question (rewritten first if there is a history).

    Example: "And the frontend?" after a chat about Ava -> searches "What is the frontend of Ava?"
    """
    # Search with a question that can be understood alone
    search_question = question
    if history:  # only if there is a history: the first question is already clear
        rewrite = rag.build_rewrite_messages(question, history)
        search_question = llm.chat(rewrite)
        logger.info("Rewritten question: %s -> %s", question, search_question)
    results = services.semantic_search(db, search_question)
    return results


def pick_cited_sources(answer: str, results: list) -> list[CitedSource]:
    """Keep only the sources the answer cites, each with its number.

    Example: "Ava is a assistant [1]" + 3 results to [first result, with number 1]
    """
    cited = re.findall(r"\[([\d,\s]+)\]", answer)  # "[1, 2] ... [3]" to ["1, 2", "3"]
    cited_numbers = {
        int(n)
        for group in cited
        for n in re.findall(r"\d+", group)  # "1, 2" to ["1", "2"]
    }  # → {1, 2, 3}

    sources = [
        CitedSource(**chunk.model_dump(), number=number)
        for number, chunk in enumerate(results, start=1)
        if number in cited_numbers
    ]
    return sources


def packet(data: dict) -> str:
    """Turn a dict into one line of the stream.

    Example: {"type": "token", "content": "Ava"} to '{"type": "token", "content": "Ava"}\n'
    """
    return json.dumps(data) + "\n"


def answer_question(db: Session, question: str, history: list | None = None) -> dict:
    """Answer a question using the user's documents.

    Example: "What is a chunk?" to {"answer": "A piece of a document [1]", "sources": [...]}
    """
    results = find_results(db, question, history)
    if not results:
        return {
            "answer": NOT_FOUND_ANSWER,
            "sources": [],
        }
    # The answer uses the ORIGINAL question, plus the history
    messages = rag.build_messages(question, results, history)
    answer = llm.chat(messages)
    return {"answer": answer, "sources": pick_cited_sources(answer, results)}


def stream_in_conversation(db: Session, conversation_id: int, question: str):
    """Answer inside a chat, one piece at a time, then send the sources and save everything.

    Example: "What is Ava?" gives a "token" packet for each piece, then one "sources" packet
    """
    # Before the stream: errors here still become a normal 404 or 503
    # Stops here if the chat doesn't exist
    services.get_conversation(db, conversation_id)
    # 1. the past (BEFORE saving the question)
    history = services.get_history(db, conversation_id)
    # 2. save the question
    services.add_message(db, conversation_id, "user", question)
    results = find_results(db, question, history)

    def generate():
        answer = ""
        sources = []
        if results:
            # The answer uses the ORIGINAL question, plus the history
            messages = rag.build_messages(question, results, history)
            for piece in llm.chat_stream(messages):
                answer += piece  # glue the pieces: "Ava" + " is" to "Ava is"
                yield packet({"type": "token", "content": piece})
            sources = pick_cited_sources(answer, results)
        else:
            answer = NOT_FOUND_ANSWER
            yield packet({"type": "token", "content": answer})
        source_dicts = [
            source.model_dump() for source in sources
        ]  # CitedSource objects to plain dicts
        services.add_message(  # 4. save the answer with its sources
            db,
            conversation_id,
            "assistant",
            answer,
            source_dicts,
        )
        yield packet({"type": "sources", "sources": source_dicts})

    return generate()
