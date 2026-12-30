import os
import numpy as np
import psycopg
from psycopg.rows import dict_row
from pgvector.psycopg import register_vector
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.expanduser("~/ai-engineer/.env"))
llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
EMBED_MODEL = os.environ["EMBED_MODEL"]
DB_URL = os.environ["DATABASE_URL"]

# Qwen3-Embedding finds better matches when questions carry a short instruction
QUERY_PREFIX = "Instruct: Given a patient's question, retrieve clinic information that answers it\nQuery: "

def embed(texts):
    """Turn a list of texts into vectors with the embedding model in Ollama."""
    resp = llm.embeddings.create(model=EMBED_MODEL, input=texts)
    return [np.array(d.embedding, dtype=np.float32) for d in resp.data]

def connect():
    """Connect to PostgreSQL; rows come back as dictionaries, vectors as numpy arrays."""
    conn = psycopg.connect(DB_URL, row_factory=dict_row)
    register_vector(conn)
    return conn

def search(question, k=4):
    """Return the k chunks closest in meaning to the question."""
    qvec = embed([QUERY_PREFIX + question])[0]
    with connect() as conn:
        return conn.execute(
            # <=> is the cosine distance operator for pgvector, means a higher score is better
            """SELECT file, section, content, 1 - (embedding <=> %s) AS score
               FROM faq_chunks
               ORDER BY embedding <=> %s
               LIMIT %s""",
            (qvec, qvec, k),
        ).fetchall()