"""Small SQLite-backed RAG component for Kartify policy documents."""

# Read the API key and embedding-model setting.
import os
# Store policy text and vectors in SQLite.
import sqlite3
# Build a database path relative to this file.
from pathlib import Path

# Store and compare embedding vectors efficiently.
import numpy as np
# Request embeddings through the Great Learning-compatible client.
from langchain_openai import OpenAIEmbeddings


# Keep the database beside app.py and rag.py.
DB_PATH = Path(__file__).with_name("kartify.db")
# Use the Great Learning proxy for every embedding request.
GREAT_LEARNING_BASE = "https://aibe.mygreatlearning.com/openai/v1"


def _embedding_model() -> OpenAIEmbeddings:
    """Create the embedding client for the Great Learning proxy."""
    # Read the learner key without exposing it in source code.
    api_key = os.getenv("CODEX_LEARNER_KEY")
    # RAG is intentionally unavailable without the Great Learning key.
    if not api_key:
        raise RuntimeError(
            "Set CODEX_LEARNER_KEY before using RAG. "
            "Direct OpenAI API access is disabled."
        )

    # Configure the embedding model used to turn text into vectors.
    return OpenAIEmbeddings(
        # Allow Render or local settings to choose another supported model.
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        # Authenticate with the Great Learning learner key.
        api_key=api_key,
        # Ensure embeddings never go directly to the paid OpenAI endpoint.
        base_url=GREAT_LEARNING_BASE,
    )


def initialize_rag() -> None:
    """Create the knowledge table and embed the starter policy documents."""
    # Create the client used to embed new policy documents.
    embedding_model = _embedding_model()
    # Open the shared SQLite database.
    with sqlite3.connect(DB_PATH) as connection:
        # Create a table for policy text and its embedding vector.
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

        # These are the initial policy documents available to the agent.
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

        # Process each starter document independently.
        for title, content in documents:
            # Do not create duplicate embeddings when the app restarts.
            exists = connection.execute(
                "SELECT 1 FROM knowledge_documents WHERE title = ?",
                (title,),
            ).fetchone()
            if exists is None:
                # Convert the policy text into a numeric embedding vector.
                vector = np.asarray(
                    embedding_model.embed_query(content),
                    dtype=np.float32,
                )
                # Store the vector as bytes so SQLite can persist it.
                connection.execute(
                    """
                    INSERT INTO knowledge_documents (title, content, embedding)
                    VALUES (?, ?, ?)
                    """,
                    (title, content, vector.tobytes()),
                )


def search_documents(query: str, limit: int = 3) -> str:
    """Retrieve the policy documents most similar to a customer question."""
    # Create the same embedding client used during document setup.
    embedding_model = _embedding_model()
    # Convert the user's question into a vector.
    query_vector = np.asarray(
        embedding_model.embed_query(query),
        dtype=np.float32,
    )

    # Read all stored policy vectors from SQLite.
    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute(
            "SELECT title, content, embedding FROM knowledge_documents"
        ).fetchall()

    # Store each document together with its similarity score.
    results = []
    for title, content, raw_vector in rows:
        # Convert the stored bytes back into a NumPy vector.
        document_vector = np.frombuffer(raw_vector, dtype=np.float32)
        # Calculate the cosine-similarity denominator.
        denominator = np.linalg.norm(query_vector) * np.linalg.norm(document_vector)
        # Score how closely this document matches the question.
        score = float(np.dot(query_vector, document_vector) / denominator)
        # Keep the score and content for ranking.
        results.append((score, title, content))

    # Put the most relevant documents first.
    results.sort(reverse=True)
    # Return a safe response when no policy documents exist.
    if not results:
        return "No relevant policy was found."

    # Return only the top matching documents as context for the model.
    return "\n\n".join(
        f"{title}:\n{content}" for _, title, content in results[:limit]
    )
