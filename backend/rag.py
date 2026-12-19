from models import SearchResult

# The rules the LLM must follow in every answer (the "system" message)
SYSTEM_PROMPT = """You are Ava, an assistant that answers questions about the user's documents.

Rules:
1. Answer using ONLY the numbered texts you receive.
2. If the answer is not in the texts, say that you don't know. Do NOT invent.
3. After each piece of information from a text, always write its number, like [1].
   If you don't know, write no number.
4. Answer in the same language as the question. Keep it short and clear.
"""


# The rules to turn a follow-up question into one that can be understood alone
REWRITE_PROMPT = """Rewrite the user's last question so it can be understood without the conversation.

Rules:
1. Use the conversation only to understand what the question is about.
2. Do NOT answer the question. Write only the rewritten question.
3. Keep the same language as the question.
4. If the question is already clear alone, write it unchanged.
5. Replace vague words like "it", "that" or "and the...?" with the subject they refer to, written in full.

Example:
Conversation: the user asked "What is Ava?"
Question: "And the frontend?"
Rewritten: "What is the frontend of Ava?"
"""


def build_messages(
    question: str, results: list[SearchResult], history: list | None = None
) -> list[dict]:
    """Build the messages for the LLM: the rules, the found texts and the question.

    Example: 3 search results + "Which backend?" to [system message, user message]
    """
    # Each found text becomes a numbered block, like "[1] (README.md · part 1)\n..."
    blocks = []
    for number, result in enumerate(results, start=1):
        blocks.append(
            f"[{number}] ({result.title} · part {result.position + 1})\n{result.content}"
        )

    # The texts, then the question
    user_content = "\n\n".join(blocks) + f"\n\nQuestion: {question}"

    # The old messages of the chat, in order: they help to understand the new question
    past = history_to_messages(history)

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *past,
        {"role": "user", "content": user_content},
    ]


def history_to_messages(history: list | None) -> list[dict]:
    """Turn the saved messages of a chat into messages for the LLM.

    Example: [Message(role="user", content="Hi")] → [{"role": "user", "content": "Hi"}]
    """
    return [
        {"role": message.role, "content": message.content}
        for message in (history or [])
    ]


def build_rewrite_messages(question: str, history: list) -> list[dict]:
    """Build the messages to turn a follow-up question into one that can be understood alone.

    Example: history about Ava + "And the frontend?" → messages that ask for "What is the frontend of Ava?"
    """
    past = history_to_messages(history)

    return [
        {"role": "system", "content": REWRITE_PROMPT},
        *past,
        {"role": "user", "content": f"Question to rewrite: {question}"},
    ]
