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


def build_messages(question: str, results: list[SearchResult], history: list | None = None) -> list[dict]:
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
    past = [
        {"role": message.role, "content": message.content}
        for message in (history or [])
    ]

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *past,
        {"role": "user", "content": user_content},
    ]
