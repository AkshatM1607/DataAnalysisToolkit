"""
🚀 AI Analytics Platform — Main Entry Point

HOW TO RUN:
    streamlit run app.py

WHAT THIS FILE DOES:
1. Sets up the Streamlit page configuration.
2. Injects custom CSS for enterprise styling.
3. Renders sidebar navigation.
4. Handles file upload and session state.
5. Routes to the correct page based on navigation.

THIS IS THE ONLY FILE YOU RUN. Everything else is imported.
"""

import streamlit as st
import sys
import os

# ── Ensure project root is in Python path ──
# WHY: Python needs to know where to find our modules (config, core, ai, ui)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ── Page Config (MUST be first Streamlit command) ──
st.set_page_config(
    page_title="AI Analytics Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Import after page config ──
from ui.styles import inject_styles
from ui.components import render_empty_state
from core.data_loader import load_file, get_file_info
from ui.pages import p1_dashboard, p2_explorer, p3_insights, p4_chat, p5_ml, p6_reports


def main():
    """Main application function."""

    # ── Theme Toggle ──
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = True

    # ── Inject Styles ──
    inject_styles(dark_mode=st.session_state.dark_mode)

    # ══════════════════════════════════════════════════════
    # SIDEBAR
    # ══════════════════════════════════════════════════════
    with st.sidebar:
        # Brand
        st.markdown('<div class="brand-title">AI Analytics</div>', unsafe_allow_html=True)
        st.markdown('<div class="brand-subtitle">Enterprise Intelligence Platform</div>', unsafe_allow_html=True)

        # Theme toggle
        dark_mode = st.toggle("Dark mode", value=st.session_state.dark_mode)
        if dark_mode != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_mode
            st.rerun()

        st.markdown("---")

        # File Upload
        st.markdown("#### Data source")
        uploaded_file = st.file_uploader(
            "Drop your file here",
            type=["csv", "txt", "xlsx", "xls", "json", "pkl"],
            label_visibility="collapsed",
        )

        # Load sample data option
        if uploaded_file is None:
            st.caption("Or try a sample dataset")
            sample_files = {
                "Diabetes": os.path.join(PROJECT_ROOT, "Sample Data", "diabetes.csv"),
                "Salary": os.path.join(PROJECT_ROOT, "Sample Data", "salaryData.csv"),
            }
            for label, path in sample_files.items():
                if os.path.exists(path) and st.button(label, use_container_width=True):
                    import pandas as pd
                    st.session_state.df = pd.read_csv(path)
                    st.session_state.file_info = {"name": os.path.basename(path), "size_kb": os.path.getsize(path) / 1024, "type": "CSV"}
                    st.session_state.profile_stale = True
                    # Reset chat and insights on new data
                    st.session_state.pop("chat_engine", None)
                    st.session_state.pop("chat_messages", None)
                    st.session_state.pop("insights", None)
                    st.session_state.pop("exec_summary", None)
                    st.session_state.pop("recommendations", None)
                    st.rerun()

        # Handle uploaded file
        if uploaded_file is not None:
            try:
                df = load_file(uploaded_file)
                if "df" not in st.session_state or st.session_state.get("current_file") != uploaded_file.name:
                    st.session_state.df = df
                    st.session_state.file_info = get_file_info(uploaded_file)
                    st.session_state.current_file = uploaded_file.name
                    st.session_state.profile_stale = True
                    # Reset chat and insights on new data
                    st.session_state.pop("chat_engine", None)
                    st.session_state.pop("chat_messages", None)
                    st.session_state.pop("insights", None)
                    st.session_state.pop("exec_summary", None)
                    st.session_state.pop("recommendations", None)
            except Exception as e:
                st.error(f"❌ Error loading file: {e}")

        st.markdown("---")

        # Navigation
        if "df" in st.session_state:
            st.markdown("#### Navigation")
            page = st.radio(
                "Go to",
                [
                    "Dashboard",
                    "Data Explorer",
                    "AI Insights",
                    "AI Chat",
                    "ML Studio",
                    "Reports",
                ],
                label_visibility="collapsed",
            )

            # File info
            st.markdown("---")
            file_info = st.session_state.get("file_info", {})
            st.caption(f"**{file_info.get('name', 'Dataset')}**")
            st.caption(f"{st.session_state.df.shape[0]:,} rows · {st.session_state.df.shape[1]} cols")
            st.caption(f"{file_info.get('size_kb', 0):.1f} KB")
        else:
            page = None

        # Footer
        st.markdown("---")
        st.caption("v2.0 · AI Analytics Platform")

    # ══════════════════════════════════════════════════════
    # MAIN CONTENT
    # ══════════════════════════════════════════════════════

    if "df" not in st.session_state:
        dm = st.session_state.dark_mode
        txt1 = "#ECECEC" if dm else "#1A1A1A"
        txt2 = "#8B8B8B" if dm else "#6B6B6B"
        txt3 = "#5A5A5A" if dm else "#9B9B9B"
        txt4 = "#454545" if dm else "#BCBCBC"
        surf = "#18181B" if dm else "#FFFFFF"
        bdr = "rgba(255,255,255,0.06)" if dm else "rgba(0,0,0,0.06)"

        # Inject scoped welcome styles + HTML in one markdown call
        st.markdown(f"""
        <style>
            .wlc-wrap {{ max-width:640px; margin:5rem auto; padding:0 2rem; }}
            .wlc-title {{ font-size:1.6rem; font-weight:750; color:{txt1};
                letter-spacing:-0.035em; line-height:1.25; margin-bottom:0.75rem; }}
            .wlc-sub {{ font-size:0.92rem; color:{txt2}; line-height:1.7;
                max-width:480px; letter-spacing:-0.006em; }}
            .wlc-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:0.75rem;
                margin-top:2.5rem; max-width:480px; }}
            .wlc-card {{ background:{surf}; border:1px solid {bdr};
                border-radius:12px; padding:1.25rem; }}
            .wlc-card-title {{ font-size:0.82rem; font-weight:600; color:{txt1};
                margin-bottom:0.25rem; }}
            .wlc-card-desc {{ font-size:0.75rem; color:{txt3}; line-height:1.5; }}
            .wlc-footer {{ margin-top:2.5rem; font-size:0.78rem; color:{txt4}; }}
        </style>
        <div class="wlc-wrap animate-fade-in">
            <div class="wlc-title">AI Analytics Platform</div>
            <div class="wlc-sub">Upload any dataset to get AI-powered business insights,
                interactive visualizations, and automated machine learning.</div>
            <div class="wlc-grid">
                <div class="wlc-card animate-fade-up delay-100">
                    <div class="wlc-card-title">Dashboard</div>
                    <div class="wlc-card-desc">Auto-generated KPIs, quality scores, and correlation analysis.</div>
                </div>
                <div class="wlc-card animate-fade-up delay-200">
                    <div class="wlc-card-title">AI Insights</div>
                    <div class="wlc-card-desc">LLM-powered analysis with structured business recommendations.</div>
                </div>
                <div class="wlc-card animate-fade-up delay-300">
                    <div class="wlc-card-title">Chat with Data</div>
                    <div class="wlc-card-desc">Ask questions about your dataset in natural language.</div>
                </div>
                <div class="wlc-card animate-fade-up delay-300">
                    <div class="wlc-card-title">AutoML</div>
                    <div class="wlc-card-desc">Automatic model selection, training, and evaluation.</div>
                </div>
            </div>
            <div class="wlc-footer">Upload a dataset from the sidebar to get started.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── Route to pages ──
    df = st.session_state.df

    if page == "Dashboard":
        p1_dashboard.render(df)
    elif page == "Data Explorer":
        p2_explorer.render(df)
    elif page == "AI Insights":
        p3_insights.render(df)
    elif page == "AI Chat":
        p4_chat.render(df)
    elif page == "ML Studio":
        p5_ml.render(df)
    elif page == "Reports":
        p6_reports.render(df)
    else:
        p1_dashboard.render(df)


if __name__ == "__main__":
    main()
