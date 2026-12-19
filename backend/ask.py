import re
from sqlalchemy.orm import Session
from models import CitedSource
import services
import rag
import llm
import logging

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


def answer_in_conversation(db: Session, conversation_id: int, question: str) -> dict:
    """Answer a question inside a chat: remember the past, save the question and the answer.

    Example: "What is Ava?" then "And the frontend?" → the second answer knows we talk about Ava
    """
    services.get_conversation(
        db, conversation_id
    )  # stops here if the chat doesn't exist
    history = services.get_history(
        db, conversation_id
    )  # 1. the past (BEFORE saving the question)
    services.add_message(db, conversation_id, "user", question)  # 2. save the question
    result = answer_question(db, question, history)  # 3. answer, with the history
    services.add_message(  # 4. save the answer with its sources
        db,
        conversation_id,
        "assistant",
        result["answer"],
        [source.model_dump() for source in result["sources"]],
    )
    return result
