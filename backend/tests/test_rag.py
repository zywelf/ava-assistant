from models import SearchResult
from rag import build_messages, SYSTEM_PROMPT
from db_models import Message


def test_message_have_rules_texts_and_question():
    """The system message has the rules, the user message has numbered texts and the question."""
    results = [
        SearchResult(document_id=1, title="A.md", position=0, content="first text", distance=0.3),
        SearchResult(document_id=2, title="B.md", position=4, content="second text", distance=0.4),
    ]

    messages = build_messages("What is Ava?", results)

    assert messages[0]["role"] == "system"
    assert messages[0]["content"] == SYSTEM_PROMPT
    user = messages[1]["content"]
    assert "[1] (A.md · part 1)" in user
    assert "[2] (B.md · part 5)" in user # the second text: careful with "part"
    assert "Question: What is Ava?" in user


def test_history_goes_between_rules_and_new_question():
    """The old messages go in the middle, in order, with their own role."""
    results = [
        SearchResult(document_id=1, title="A.md", position=0, content="first text", distance=0.3)
    ]
    history = [
        Message(role="user", content="What is Ava?"),
        Message(role="assistant", content="A document assistant [1]."),
    ]

    messages = build_messages("And the frontend?", results, history)

    assert len(messages) == 4
    assert [m["role"] for m in messages] == ["system", "user", "assistant", "user"]
    assert messages[2]["content"] == "A document assistant [1]."
    assert "Question: And the frontend?" in messages[3]["content"]
