"""
Page 4 — AI Chat: Natural language querying over datasets.
"""

import streamlit as st

from ai.chat_engine import ChatEngine
from ai.llm_provider import get_llm_provider
from ui.components import render_section_header, render_chat_message, render_empty_state


def render(df):
    """Render the AI chat page."""
    render_section_header("chat", "AI Data Analyst Chat")
    st.caption("Ask questions about your dataset in plain English.")

    # ── LLM check ──
    try:
        llm = get_llm_provider()
        if not llm.is_available():
            st.warning("⚠️ LLM not configured. See the **AI Insights** page for setup instructions.")
            return
    except Exception:
        st.warning("⚠️ LLM not configured.")
        return

    # ── Initialize chat engine ──
    if "chat_engine" not in st.session_state:
        st.session_state.chat_engine = ChatEngine(df, llm=llm)
        st.session_state.chat_messages = []

    engine = st.session_state.chat_engine

    # ── Suggested Questions ──
    if not st.session_state.chat_messages:
        st.markdown("**💡 Suggested questions:**")
        suggestions = engine.get_suggested_questions()
        cols = st.columns(2)
        for i, suggestion in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(f"📌 {suggestion}", key=f"sugg_{i}", use_container_width=True):
                    st.session_state.pending_question = suggestion
                    st.rerun()

    # ── Chat History ──
    for msg in st.session_state.chat_messages:
        render_chat_message(msg["role"], msg["content"])

    # ── Chat Input ──
    # Check for pending question from suggestions
    pending = st.session_state.pop("pending_question", None)
    question = st.chat_input("Ask anything about your data...") or pending

    if question:
        # Add user message
        st.session_state.chat_messages.append({"role": "user", "content": question})
        render_chat_message("user", question)

        # Get AI response
        with st.spinner("🤔 Analyzing..."):
            try:
                answer = engine.ask(question)
                st.session_state.chat_messages.append({"role": "assistant", "content": answer})
                render_chat_message("assistant", answer)
            except Exception as e:
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.session_state.chat_messages.append({"role": "assistant", "content": error_msg})
                render_chat_message("assistant", error_msg)

        st.rerun()

    # ── Clear Chat ──
    st.markdown("---")
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_messages = []
        st.session_state.chat_engine = ChatEngine(df, llm=llm)
        st.rerun()
