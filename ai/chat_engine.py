"""
Chat Engine Module — Natural language querying over datasets.

WHY THIS FILE EXISTS:
- Users can ask plain English questions like "What affects churn?"
- The chat engine maintains conversation history for follow-up questions.
- Integrates RAG to find relevant dataset context before answering.

HOW IT WORKS:
1. User types a question.
2. RAG retrieves relevant column descriptions.
3. Question + context + chat history → sent to LLM.
4. LLM returns a natural language answer.
5. Answer displayed in a chat interface.
"""

from dataclasses import dataclass, field
from typing import List, Optional

import pandas as pd

from ai.llm_provider import get_llm_provider, LLMProvider
from ai.prompts import SYSTEM_PROMPT, QUERY_PROMPT
from ai.rag.vector_store import get_retriever
from core.data_profiler import generate_profile, get_profile_summary_text
from utils.helpers import truncate_df_for_prompt


@dataclass
class ChatMessage:
    """A single message in the chat."""
    role: str       # "user" or "assistant"
    content: str


class ChatEngine:
    """
    Conversational AI engine for dataset Q&A.

    USAGE:
        engine = ChatEngine(df)
        answer = engine.ask("What columns have the most missing values?")
        answer = engine.ask("Tell me more about that column")  # follow-up
    """

    def __init__(self, df: pd.DataFrame, llm: LLMProvider = None):
        self.df = df
        self.llm = llm or get_llm_provider()
        self.history: List[ChatMessage] = []
        self.profile = generate_profile(df)
        self.profile_text = get_profile_summary_text(self.profile)
        self.sample_data = truncate_df_for_prompt(df, max_rows=5)

        # Initialize RAG retriever
        self.retriever = get_retriever()
        self.retriever.index_dataset(df)

    def ask(self, question: str) -> str:
        """
        Ask a question about the dataset.

        Args:
            question: Natural language question.

        Returns:
            AI-generated answer string.
        """
        # Step 1: Get relevant context from RAG
        rag_results = self.retriever.query(question, top_k=5)
        rag_context = ""
        if rag_results:
            rag_context = "=== RELEVANT CONTEXT FROM RAG ===\n"
            rag_context += "\n".join(f"  • {r}" for r in rag_results)

        # Step 2: Format chat history (last 6 messages for context window)
        recent_history = self.history[-6:]
        chat_history_text = ""
        if recent_history:
            chat_history_text = "\n".join(
                f"{msg.role.upper()}: {msg.content}" for msg in recent_history
            )

        # Step 3: Build prompt
        prompt = QUERY_PROMPT.format(
            profile_text=self.profile_text,
            sample_data=self.sample_data,
            rag_context=rag_context,
            chat_history=chat_history_text or "No previous messages.",
            question=question,
        )

        # Step 4: Get LLM response
        answer = self.llm.generate(prompt, system_prompt=SYSTEM_PROMPT)

        # Step 5: Update history
        self.history.append(ChatMessage(role="user", content=question))
        self.history.append(ChatMessage(role="assistant", content=answer))

        return answer

    def get_suggested_questions(self) -> List[str]:
        """
        Generate suggested questions based on the dataset.

        WHY: Helps users who don't know what to ask.
        """
        suggestions = []
        columns = self.df.columns.tolist()

        if len(columns) >= 2:
            suggestions.append(f"What is the relationship between {columns[0]} and {columns[1]}?")

        numeric_cols = self.df.select_dtypes(include=["number"]).columns.tolist()
        if numeric_cols:
            suggestions.append(f"What are the key statistics for {numeric_cols[0]}?")
            suggestions.append("Which columns have the strongest correlations?")

        cat_cols = self.df.select_dtypes(include=["object"]).columns.tolist()
        if cat_cols:
            suggestions.append(f"What is the distribution of {cat_cols[0]}?")

        missing = self.df.isnull().sum()
        if missing.sum() > 0:
            suggestions.append("Which columns have missing values and how should I handle them?")

        suggestions.append("Give me an overall summary of this dataset.")
        suggestions.append("What are the potential data quality issues?")

        return suggestions[:6]

    def clear_history(self):
        """Clear conversation history."""
        self.history = []
