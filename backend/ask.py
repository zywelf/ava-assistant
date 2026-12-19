import re
from sqlalchemy.orm import Session
from models import CitedSource
import services
import rag
import llm
import logging

logger = logging.getLogger(__name__)    # a diary named after this file: "ask"
logger.setLevel(logging.INFO)   # show INFO lines too (alembic.ini hides everything below WARNING)

# What Ava says when the search finds nothing (used also by evals.py)
NOT_FOUND_ANSWER = "I couldn't find anything about this in your documents."


def answer_question(db: Session, question: str, history: list | None = None) -> dict:
    """Answer a question using the user's documents.

    Example: "What is a chunk?" to {"answer": "A piece of a document [1]", "sources": [...]}
    """
    # Search with a question that can be understood alone
    search_question = question
    if history:  # only if there is a history: the first question is already clear
        rewrite = rag.build_rewrite_messages(question, history)
        search_question = llm.chat(rewrite)
        logger.info("Rewritten question: %s -> %s", question, search_question)
    results = services.semantic_search(db, search_question)
    if not results:
        return {
            "answer": NOT_FOUND_ANSWER,
            "sources": [],
        }
    # The answer uses the ORIGINAL question, plus the history
    messages = rag.build_messages(question, results, history)
    answer = llm.chat(messages)

    cited = re.findall(r"\[([\d,\s]+)\]", answer)   # "[1, 2] ... [3]" to ["1, 2", "3"]
    cited_numbers = {
        int(n)
        for group in cited
        for n in re.findall(r"\d+", group)          # "1, 2" to ["1", "2"]
    }                                               # → {1, 2, 3}

    sources = [
        CitedSource(**chunk.model_dump(), number=number)
        for number, chunk in enumerate(results, start=1)
        if number in cited_numbers
    ]
    return {"answer": answer, "sources": sources}


def answer_in_conversation(db: Session, conversation_id: int, question: str) -> dict:
    """Answer a question inside a chat: remember the past, save the question and the answer.

    Example: "What is Ava?" then "And the frontend?" → the second answer knows we talk about Ava
    """
    services.get_conversation(db, conversation_id)                          # stops here if the chat doesn't exist
    history = services.get_history(db, conversation_id)                     # 1. the past (BEFORE saving the question)
    services.add_message(db, conversation_id, "user", question)             # 2. save the question
    result = answer_question(db, question, history)                         # 3. answer, with the history
    services.add_message(                                                   # 4. save the answer with its sources
        db,
        conversation_id,
        "assistant",
        result["answer"],
        [source.model_dump() for source in result["sources"]],
    )
    return result
