"""
RAG Embeddings Module — Converts text to vectors for semantic search.

=== WHAT IS RAG? (Beginner Explanation) ===

RAG = Retrieval-Augmented Generation

Problem: You can't send an entire 100,000-row dataset to an LLM (too big).
Solution: RAG stores "summaries" of your data as vectors (numbers), and when
a user asks a question, it finds the most RELEVANT summaries and sends
only THOSE to the LLM.

Think of it like a library:
- Instead of reading every book to answer a question,
- You look at the index/catalog to find the RIGHT books,
- Then you only read those specific books.

=== WHAT ARE EMBEDDINGS? ===

Embeddings convert text into a list of numbers (a vector).
Similar text → similar numbers → we can find related content.

Example:
  "customer age" → [0.2, 0.8, 0.1, ...]
  "user years old" → [0.21, 0.79, 0.12, ...]  (similar!)
  "product price" → [0.9, 0.1, 0.7, ...]       (different!)

We use sentence-transformers to generate these embeddings locally (free).
"""

import hashlib
from typing import List

import pandas as pd


def generate_column_descriptions(df: pd.DataFrame) -> List[dict]:
    """
    Generate natural language descriptions for each column in the dataset.

    WHY: These text descriptions become the "documents" that RAG indexes.
    When a user asks "What affects churn?", RAG can find the column
    descriptions most relevant to "churn".

    Returns:
        List of dicts with 'text' (description) and 'metadata' (column info).
    """
    descriptions = []

    for col in df.columns:
        parts = [f"Column '{col}'"]

        # Data type
        dtype = str(df[col].dtype)
        parts.append(f"type: {dtype}")

        # Missing values
        missing = df[col].isnull().sum()
        parts.append(f"{missing} missing values ({missing / len(df) * 100:.1f}%)")

        # Unique values
        unique = df[col].nunique()
        parts.append(f"{unique} unique values")

        # Type-specific info
        if pd.api.types.is_numeric_dtype(df[col]):
            parts.append(f"range: [{df[col].min():.2f}, {df[col].max():.2f}]")
            parts.append(f"mean: {df[col].mean():.2f}")
            parts.append(f"median: {df[col].median():.2f}")
            parts.append(f"std dev: {df[col].std():.2f}")

            skew = df[col].skew()
            if abs(skew) > 1:
                parts.append(f"highly skewed ({skew:.2f})")
        else:
            top_vals = df[col].value_counts().head(5)
            top_str = ", ".join(f"'{k}'({v})" for k, v in top_vals.items())
            parts.append(f"top values: {top_str}")

        text = ". ".join(parts) + "."

        descriptions.append({
            "text": text,
            "metadata": {
                "column": col,
                "dtype": dtype,
                "is_numeric": pd.api.types.is_numeric_dtype(df[col]),
            },
        })

    # Add dataset-level description
    dataset_desc = (
        f"Dataset overview: {len(df)} rows, {len(df.columns)} columns. "
        f"Columns: {', '.join(df.columns.tolist())}. "
        f"Numeric columns: {', '.join(df.select_dtypes('number').columns.tolist())}. "
        f"Categorical columns: {', '.join(df.select_dtypes(['object', 'category']).columns.tolist())}."
    )
    descriptions.append({
        "text": dataset_desc,
        "metadata": {"column": "__dataset__", "dtype": "overview", "is_numeric": False},
    })

    return descriptions


def get_dataset_hash(df: pd.DataFrame) -> str:
    """
    Generate a unique hash for a dataset.

    WHY: We use this to check if we've already indexed this dataset.
    No need to re-index the same data.
    """
    hash_input = f"{len(df)}_{len(df.columns)}_{list(df.columns)}_{df.shape}"
    return hashlib.md5(hash_input.encode()).hexdigest()[:12]
