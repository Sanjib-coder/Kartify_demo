"""Small SQLite-backed RAG component for Kartify policy documents."""

import os
import sqlite3
from pathlib import Path

import numpy as np
from langchain_openai import OpenAIEmbeddings


DB_PATH = Path(__file__).with_name("kartify.db")
GREAT_LEARNING_BASE = "https://aibe.mygreatlearning.com/openai/v1"


def _embedding_model() -> OpenAIEmbeddings:
    """Create the embedding client for the Great Learning proxy."""
    api_key = os.getenv("CODEX_LEARNER_KEY")
    if not api_key:
        raise RuntimeError(
            "Set CODEX_LEARNER_KEY before using RAG. "
            "Direct OpenAI API access is disabled."
        )

    return OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        api_key=api_key,
        base_url=GREAT_LEARNING_BASE,
    )


def initialize_rag() -> None:
    """Create the knowledge table and embed the starter policy documents."""
    embedding_model = _embedding_model()
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                content TEXT NOT NULL,
                embedding BLOB NOT NULL
            )
            """
        )

        documents = [
            (
                "Return policy",
                "Customers may return an item within 7 days. "
                "The item must be sealed and unused.",
            ),
            (
                "Delivery policy",
                "Confirmed orders are dispatched through the assigned "
                "shipping partner. Customers can use the tracking number "
                "to follow shipment progress.",
            ),
        ]

        for title, content in documents:
            exists = connection.execute(
                "SELECT 1 FROM knowledge_documents WHERE title = ?",
                (title,),
            ).fetchone()
            if exists is None:
                vector = np.asarray(
                    embedding_model.embed_query(content),
                    dtype=np.float32,
                )
                connection.execute(
                    """
                    INSERT INTO knowledge_documents (title, content, embedding)
                    VALUES (?, ?, ?)
                    """,
                    (title, content, vector.tobytes()),
                )


def search_documents(query: str, limit: int = 3) -> str:
    """Retrieve the policy documents most similar to a customer question."""
    embedding_model = _embedding_model()
    query_vector = np.asarray(
        embedding_model.embed_query(query),
        dtype=np.float32,
    )

    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute(
            "SELECT title, content, embedding FROM knowledge_documents"
        ).fetchall()

    results = []
    for title, content, raw_vector in rows:
        document_vector = np.frombuffer(raw_vector, dtype=np.float32)
        denominator = np.linalg.norm(query_vector) * np.linalg.norm(document_vector)
        score = float(np.dot(query_vector, document_vector) / denominator)
        results.append((score, title, content))

    results.sort(reverse=True)
    if not results:
        return "No relevant policy was found."

    return "\n\n".join(
        f"{title}:\n{content}" for _, title, content in results[:limit]
    )
