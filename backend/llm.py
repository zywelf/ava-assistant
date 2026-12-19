import os
import httpx
import json

# Where Ollama runs and which model to use (can be changed in .env)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")


def chat(messages: list[dict]) -> str:
    """Send messages to the LLM and return its answer.

    Example: chat([{"role": "user", "content": "Hi!"}]) to "Hello! How can I help?"
    """
    res = httpx.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=60,
    )
    res.raise_for_status()
    return res.json()["message"]["content"]


def chat_stream(messages: list[dict]):
    """Send messages to the LLM and give back its answer one piece at a time.
    
    Example: chat_stream([{"role": "user", "content": "Hi!"}]) gives "Hello", "!", "How", ...
    """
    with httpx.stream(  # like httpx.post, but reads the answer while it arrives
        "POST",
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": True,
            "options": {"temperature": 0},
        },
        timeout=60,
    ) as res:
        res.raise_for_status()
        for line in res.iter_lines():  # Ollama send one JSON per line
            if not line:
                continue  # skip empty lines
            data = json.loads(line)  # '{"message": {"content": "The"}}' to a dict
            yield data["message"]["content"] # give back this piece, then wait for the next line
