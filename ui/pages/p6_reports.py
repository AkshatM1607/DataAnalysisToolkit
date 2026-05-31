"""
Page 6 — Reports: Executive summary and data export.
"""

import streamlit as st
import json

from core.data_profiler import generate_profile, detect_anomalies, get_profile_summary_text
from ai.insight_generator import generate_executive_summary, generate_anomaly_explanations
from ai.llm_provider import get_llm_provider
from ui.components import render_section_header, render_divider, render_empty_state


def render(df):
    """Render the reports page."""
    render_section_header("reports", "Reports & Export")

    tab1, tab2, tab3 = st.tabs(["Executive Summary", "Anomaly Report", "Full Profile"])

    # ═══════ TAB 1: Executive Summary ═══════
    with tab1:
        if "exec_summary" in st.session_state and st.session_state.exec_summary:
            st.markdown("### AI-Generated Executive Summary")
            st.markdown(st.session_state.exec_summary)

            # Download as text
            st.download_button(
                "Download Summary",
                data=st.session_state.exec_summary,
                file_name="executive_summary.md",
                mime="text/markdown",
            )
        else:
            render_empty_state(
                "file-text", "No Executive Summary Yet",
                "Generate insights first on the **AI Insights** page."
            )

    # ═══════ TAB 2: Anomaly Report ═══════
    with tab2:
        anomalies = detect_anomalies(df)
        if anomalies:
            st.markdown(f"### {len(anomalies)} Columns with Anomalies Detected")

            for a in anomalies:
                st.markdown(
                    f"**{a['column']}**: {a['count']} outliers ({a['percentage']}%) "
                    f"— Range: [{a['lower_bound']}, {a['upper_bound']}]"
                )

            # AI explanation
            try:
                llm = get_llm_provider()
                if llm.is_available():
                    if st.button("Get AI Explanation for Anomalies"):
                        with st.spinner("Analyzing anomalies..."):
                            explanations = generate_anomaly_explanations(df, llm=llm)
                            for exp in explanations:
                                if isinstance(exp, dict):
                                    st.markdown(f"""
                                    ---
                                    **📌 {exp.get('column', 'Unknown')}**

                                    {exp.get('explanation', '')}

                                    **Possible Causes:** {', '.join(exp.get('possible_causes', []))}

                                    **Action:** {exp.get('recommended_action', 'N/A')}
                                    """)
            except Exception:
                pass
        else:
            st.success("No significant anomalies detected in the dataset!")

    # ═══════ TAB 3: Full Profile ═══════
    with tab3:
        profile = st.session_state.get("profile") or generate_profile(df)

        st.markdown("### Full Dataset Profile")
        st.json(json.loads(json.dumps(profile, default=str)))

        # Download profile
        profile_text = get_profile_summary_text(profile)
        st.download_button(
            "Download Profile Report",
            data=profile_text,
            file_name="dataset_profile.txt",
            mime="text/plain",
        )
