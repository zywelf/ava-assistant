import ask
from models import SearchResult
from db_models import Message


def test_no_result_does_not_call_the_llm(monkeypatch):
    """When the search finds nothing, Ava answers by itself and never calls the LLM."""

    # The fake search: always finds nothing
    def fake_search(db, question):
        return []

    # The fake LLM: writes down that it was called
    llm_calls = []

    def fake_chat(messages):
        llm_calls.append(messages)
        return "fake answer"

    monkeypatch.setattr(ask.services, "semantic_search", fake_search)
    monkeypatch.setattr(ask.llm, "chat", fake_chat)

    result = ask.answer_question(db=None, question="carbonara recipe")

    assert result["sources"] == []
    assert llm_calls == []  # the LLM must NEVER be called


def make_result(title: str) -> SearchResult:
    """A fake result, only the title changes.

    Example: make_result("A.md") → a SearchResult with title "A.md"
    """
    return SearchResult(
        document_id=1, title=title, position=0, content="some text", distance=0.3
    )


def test_only_cited_sources_are_kept_with_their_number(monkeypatch):
    """If the answer cites only [2], only the second source is shown, with number 2."""

    def fake_search(db, question):
        return [make_result("A.md"), make_result("B.md")]

    def fake_chat(messages):
        return "Ava is a document assistant [2]."  # an answer that cites only the second text

    monkeypatch.setattr(ask.services, "semantic_search", fake_search)
    monkeypatch.setattr(ask.llm, "chat", fake_chat)

    result = ask.answer_question(db=None, question="What is Ava?")

    sources = result["sources"]
    assert len(sources) == 1
    assert sources[0].title == "B.md"
    assert sources[0].number == 2


def test_citations_in_one_bracket_are_all_kept(monkeypatch):
    """If the answer writes [1, 2], both sources are shown."""

    def fake_search(db, question):
        return [make_result("A.md"), make_result("B.md")]

    def fake_chat(messages):
        return "Ava Assistant is a full-stack document assistant: a REST API backend with a React frontend to upload, store, search and manage documents. [1, 2]"   # the real answer we saw today

    monkeypatch.setattr(ask.services, "semantic_search", fake_search)
    monkeypatch.setattr(ask.llm, "chat", fake_chat)

    result = ask.answer_question(db=None, question="What is Ava?")

    assert [source.number for source in result["sources"]] == [1, 2]


def test_invented_citation_shows_no_source(monkeypatch):
    """If the answer cites [3] but only 2 texts were found, no source is shown."""

    def fake_search(db, question):
        return [make_result("A.md"), make_result("B.md")]

    def fake_chat(messages):
        return "0.84 · 0.89 · 0.89 [3]"

    monkeypatch.setattr(ask.services, "semantic_search", fake_search)
    monkeypatch.setattr(ask.llm, "chat", fake_chat)

    result = ask.answer_question(db=None, question="What is Ava?")

    assert result["sources"] == []


def test_follow_up_question_is_rewritten_only_for_the_search(monkeypatch):
    """With a history, the search gets the rewritten question, the answer gets the original one."""
    searched = []
    answered = []

    def fake_search(db, question):
        searched.append(question)
        return [make_result("README.md")]

    def fake_chat(messages):
        if messages[0]["content"] == ask.rag.REWRITE_PROMPT:  # the rewrite call
            return "What is the frontend of Ava built with?"
        answered.append(messages[-1]["content"])  # the answer call: last message
        return "React [1]."

    monkeypatch.setattr(ask.services, "semantic_search", fake_search)
    monkeypatch.setattr(ask.llm, "chat", fake_chat)

    history = [
        Message(role="user", content="What is Ava?"),
        Message(role="assistant", content="A document assistant [1]."),
    ]
    ask.answer_question(db=None, question="And the frontend?", history=history)

    assert searched == ["What is the frontend of Ava built with?"]  # the search got the rewritten question
    assert "Question: And the frontend?" in answered[0]  # the answer got the original one
