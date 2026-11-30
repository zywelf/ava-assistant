# Settings of the embedding model. They are a FAMILY: if you change the model,
# check every value below, then run the migration and reindex.py.

EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"        # The model that turns text into numbers
EMBEDDING_DIMENSIONS = 384   # How many numbers the model gives: decided by the model
MAX_WORDS = 80              # Words per chunk: the model reads max 128 tokens, about 80 words
MAX_DISTANCE = 0.65           # Measured on real searches with THIS model: re-measure if it changes
