from functools import lru_cache
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL


@lru_cache  # Remember the result: the model is loaded only once
def get_model():
    """Give the model that turns text into numbers, loading it the first time.

    Example: 1st call loads it (a few seconds), the next calls give the same one instantly
    """
    return SentenceTransformer(EMBEDDING_MODEL)


def embed(text: str) -> list[float]:
    """Turn a text into a list of numbers that represent its meaning (384 with today's model).

    Texts with a similar meaning get similar numbers, like "car" and "auto"
    """
    vector = get_model().encode(text)
    return vector.tolist()  # From a numpy array to a normal Python list
