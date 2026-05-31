"""
Vector Store Module — ChromaDB wrapper for RAG retrieval.

=== WHAT IS A VECTOR DATABASE? (Beginner Explanation) ===

A vector database stores text as numbers (vectors) and lets you search
by MEANING instead of exact words.

Regular database: "Find all rows where name = 'John'"
Vector database: "Find all content SIMILAR TO 'customer age demographics'"

ChromaDB is a simple, file-based vector DB. No server setup needed.
It stores everything in a local folder (vector_store/).

=== HOW IT WORKS ===
1. We take column descriptions and convert them to vectors (embeddings).
2. ChromaDB stores these vectors locally.
3. When a user asks a question, we convert the question to a vector.
4. ChromaDB finds the stored vectors most SIMILAR to the question.
5. We return the matching text descriptions as context for the LLM.
"""

import logging
from typing import List, Optional

import pandas as pd

from ai.rag.embeddings import generate_column_descriptions, get_dataset_hash

logger = logging.getLogger(__name__)

# Global variable to track if ChromaDB is available
_CHROMA_AVAILABLE = None


def _check_chroma():
    """Check if ChromaDB is installed."""
    global _CHROMA_AVAILABLE
    if _CHROMA_AVAILABLE is None:
        try:
            import chromadb
            _CHROMA_AVAILABLE = True
        except ImportError:
            _CHROMA_AVAILABLE = False
            logger.warning(
                "ChromaDB not installed. RAG features disabled. "
                "Install with: pip install chromadb"
            )
    return _CHROMA_AVAILABLE


class VectorStore:
    """
    Manages vector storage and retrieval using ChromaDB.

    USAGE:
        store = VectorStore()
        store.index_dataset(df, "my_dataset")
        results = store.query("What affects customer churn?", top_k=3)
    """

    def __init__(self, persist_dir: str = None):
        """
        Initialize the vector store.

        Args:
            persist_dir: Directory to store ChromaDB data.
                         If None, uses in-memory storage.
        """
        self._client = None
        self._collection = None
        self._persist_dir = persist_dir
        self._indexed_hash = None

    def _get_client(self):
        """Lazy-initialize ChromaDB client."""
        if self._client is None:
            if not _check_chroma():
                return None
            import chromadb
            if self._persist_dir:
                self._client = chromadb.PersistentClient(path=self._persist_dir)
            else:
                self._client = chromadb.Client()
        return self._client

    def index_dataset(self, df: pd.DataFrame, dataset_name: str = "default"):
        """
        Index a dataset's metadata into the vector store.

        WHAT HAPPENS:
        1. Generate text descriptions for each column.
        2. ChromaDB converts them to vectors internally.
        3. Stores vectors + original text for later retrieval.

        Args:
            df: The DataFrame to index.
            dataset_name: A name for this dataset's collection.
        """
        client = self._get_client()
        if client is None:
            return  # ChromaDB not available

        # Check if already indexed
        current_hash = get_dataset_hash(df)
        if current_hash == self._indexed_hash:
            return  # Already indexed this exact dataset

        # Create/reset collection
        collection_name = f"dataset_{dataset_name}"[:63]  # ChromaDB name limit
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

        self._collection = client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # Use cosine similarity
        )

        # Generate descriptions and add to collection
        descriptions = generate_column_descriptions(df)

        ids = [f"col_{i}" for i in range(len(descriptions))]
        documents = [d["text"] for d in descriptions]
        metadatas = [d["metadata"] for d in descriptions]

        self._collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )

        self._indexed_hash = current_hash
        logger.info(f"Indexed {len(descriptions)} documents for dataset '{dataset_name}'")

    def query(self, question: str, top_k: int = 5) -> List[str]:
        """
        Query the vector store for relevant context.

        WHAT HAPPENS:
        1. ChromaDB converts your question to a vector.
        2. Finds the top_k most similar stored vectors.
        3. Returns the original text descriptions.

        Args:
            question: Natural language question.
            top_k: Number of relevant results to return.

        Returns:
            List of relevant text descriptions.
        """
        if self._collection is None:
            return []

        try:
            results = self._collection.query(
                query_texts=[question],
                n_results=min(top_k, self._collection.count()),
            )
            return results["documents"][0] if results["documents"] else []
        except Exception as e:
            logger.error(f"Vector store query error: {e}")
            return []

    def is_indexed(self) -> bool:
        """Check if any dataset has been indexed."""
        return self._collection is not None and self._collection.count() > 0


# ── Fallback: Simple keyword-based retrieval ──
# Used when ChromaDB is NOT installed

class SimpleRetriever:
    """
    Fallback retriever using keyword matching.

    WHY: If a user doesn't install ChromaDB, we still provide
    basic retrieval using simple keyword matching.
    Not as good as vector search, but works without extra dependencies.
    """

    def __init__(self):
        self._descriptions = []

    def index_dataset(self, df: pd.DataFrame, dataset_name: str = "default"):
        """Index using simple text descriptions."""
        self._descriptions = generate_column_descriptions(df)

    def query(self, question: str, top_k: int = 5) -> List[str]:
        """Find relevant descriptions using keyword overlap."""
        if not self._descriptions:
            return []

        question_words = set(question.lower().split())
        scored = []
        for desc in self._descriptions:
            text = desc["text"].lower()
            # Count how many question words appear in the description
            score = sum(1 for word in question_words if word in text)
            scored.append((score, desc["text"]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [text for _, text in scored[:top_k]]

    def is_indexed(self) -> bool:
        return len(self._descriptions) > 0


def get_retriever(persist_dir: str = None):
    """
    Factory: return VectorStore if ChromaDB available, else SimpleRetriever.
    """
    if _check_chroma():
        return VectorStore(persist_dir=persist_dir)
    return SimpleRetriever()
