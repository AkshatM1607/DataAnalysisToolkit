"""
Page 3 — AI Insights: The USP page. Generate and display AI insights.
"""

import streamlit as st

from ai.insight_generator import generate_insights, generate_executive_summary, generate_recommendations, Insight
from ai.llm_provider import get_llm_provider
from core.data_profiler import generate_profile
from ui.components import (
    render_section_header, render_insight_card, render_divider,
    render_empty_state, render_loading_shimmer
)


def render(df):
    """Render the AI insights page."""
    render_section_header("insights", "AI-Powered Insights")
    st.caption("Generate intelligent business insights from your data using AI.")

    # ── LLM Provider Status ──
    try:
        llm = get_llm_provider()
        available = llm.is_available()
    except Exception:
        available = False

    if not available:
        st.warning(
            "⚠️ **LLM not configured.** Please set up your `.env` file:\n"
            "1. Copy `.env.example` to `.env`\n"
            "2. Add your free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)\n"
            "3. Restart the app\n\n"
            "Or use Ollama (local, free): `ollama pull llama3` then set `LLM_PROVIDER=ollama`"
        )
        return

    # ── Generate Insights Button ──
    col1, col2 = st.columns([2, 1])
    with col1:
        generate_btn = st.button("🧠 Generate AI Insights", type="primary", use_container_width=True)
    with col2:
        if st.button("🗑️ Clear Insights", use_container_width=True):
            st.session_state.pop("insights", None)
            st.session_state.pop("exec_summary", None)
            st.session_state.pop("recommendations", None)
            st.rerun()

    if generate_btn:
        with st.spinner("🔄 AI is analyzing your dataset... This may take 10-30 seconds."):
            try:
                profile = generate_profile(df)
                st.session_state.profile = profile

                # Generate insights
                insights = generate_insights(df, profile=profile, llm=llm)
                st.session_state.insights = insights

                # Generate executive summary
                if insights:
                    exec_summary = generate_executive_summary(df, insights, profile=profile, llm=llm)
                    st.session_state.exec_summary = exec_summary

                st.success(f"✅ Generated {len(insights)} insights!")
                st.rerun()

            except Exception as e:
                st.error(f"❌ Error generating insights: {str(e)}")
                st.info("💡 **Tip:** Check your API key and internet connection.")

    render_divider()

    # ── Display Insights ──
    if "insights" in st.session_state and st.session_state.insights:
        insights = st.session_state.insights

        # Executive Summary
        if "exec_summary" in st.session_state and st.session_state.exec_summary:
            render_section_header("reports", "Executive Summary")
            st.markdown(st.session_state.exec_summary)
            render_divider()

        # Filter by category
        render_section_header("zap", f"Insights ({len(insights)})")
        categories = list(set(i.category for i in insights))
        selected_cat = st.selectbox("Filter by category", ["All"] + categories)

        filtered = insights
        if selected_cat != "All":
            filtered = [i for i in insights if i.category == selected_cat]

        for insight in filtered:
            render_insight_card(
                title=insight.title,
                description=insight.description,
                category=insight.category,
                severity=insight.severity,
            )

        render_divider()

        # Recommendations
        render_section_header("target", "Recommendations")
        if st.button("📝 Generate Recommendations", use_container_width=True):
            with st.spinner("🔄 Generating strategic recommendations..."):
                try:
                    recs = generate_recommendations(df, insights, llm=llm)
                    st.session_state.recommendations = recs
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        if "recommendations" in st.session_state and st.session_state.recommendations:
            for rec in st.session_state.recommendations:
                if isinstance(rec, dict):
                    priority = rec.get("priority", "medium")
                    icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(priority, "⚪")
                    st.markdown(f"""
                    **{icon} {rec.get('title', 'Recommendation')}** `{priority}`

                    {rec.get('description', '')}

                    *Expected Impact: {rec.get('expected_impact', 'N/A')}*

                    ---
                    """)
    else:
        render_empty_state(
            "🧠", "Ready to Analyze",
            "Click 'Generate AI Insights' to get AI-powered analysis of your dataset."
        )
