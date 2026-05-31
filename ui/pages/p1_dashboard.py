"""
Page 1 — Dashboard: Main KPI overview with AI insights.

This is the LANDING PAGE users see after uploading data.
Shows: KPIs, data quality, top insights, correlation highlights.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from core.data_profiler import generate_profile, detect_anomalies
from ui.components import (
    render_kpi_card, render_insight_card, render_quality_badge,
    render_section_header, render_divider, render_empty_state,
    render_loading_shimmer
)
from utils.helpers import format_number


def render(df):
    """Render the dashboard page."""
    # Generate profile (cached by Streamlit session)
    if "profile" not in st.session_state or st.session_state.get("profile_stale"):
        st.session_state.profile = generate_profile(df)
        st.session_state.profile_stale = False

    profile = st.session_state.profile

    # ── KPI Row ──
    render_section_header("dashboard", "Dataset Overview")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("table", f"{profile['n_rows']:,}", "Total Rows")
    with k2:
        render_kpi_card("bar-chart", str(profile['n_columns']), "Columns")
    with k3:
        missing_pct = round(profile['total_missing'] / max(profile['n_rows'] * profile['n_columns'], 1) * 100, 1)
        render_kpi_card(
            "warning", f"{missing_pct}%", "Missing Values",
            delta=f"{profile['total_missing']} cells",
            delta_direction="down" if missing_pct > 5 else "up"
        )
    with k4:
        render_kpi_card("database", f"{profile['memory_mb']} MB", "Memory Usage")

    render_divider()

    # ── Data Quality Score ──
    render_section_header("target", "Data Quality")
    q1, q2 = st.columns([1, 2])
    with q1:
        render_quality_badge(profile["quality_score"])
        st.caption(f"Duplicates: {profile['duplicate_rows']} rows")
        st.caption(f"Numeric: {len(profile['numeric_columns'])} | Categorical: {len(profile['categorical_columns'])}")
    with q2:
        # Missing values bar chart
        missing = {k: v for k, v in profile["missing_percentage"].items() if v > 0}
        if missing:
            fig = px.bar(
                x=list(missing.values()),
                y=list(missing.keys()),
                orientation='h',
                labels={"x": "Missing %", "y": "Column"},
                title="Missing Values by Column",
                color=list(missing.values()),
                color_continuous_scale="OrRd",
            )
            fig.update_layout(
                height=250, margin=dict(l=0, r=0, t=30, b=0),
                showlegend=False, coloraxis_showscale=False,
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8b92a5"),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ No missing values detected!")

    render_divider()

    # ── Correlation Highlights ──
    if profile["high_correlations"]:
        render_section_header("zap", "Key Correlations")
        for hc in profile["high_correlations"][:5]:
            icon = "🔴" if hc["strength"] == "strong" else "🟡"
            st.markdown(
                f"{icon} **{hc['column_1']}** ↔ **{hc['column_2']}**: "
                f"`{hc['correlation']}` ({hc['strength']})"
            )
        render_divider()

    # ── Correlation Heatmap ──
    if profile["numeric_columns"]:
        render_section_header("map", "Correlation Heatmap")
        corr_df = df[profile["numeric_columns"]].corr()
        fig = go.Figure(data=go.Heatmap(
            z=corr_df.values,
            x=corr_df.columns,
            y=corr_df.columns,
            colorscale="RdBu_r",
            zmid=0,
            text=corr_df.round(2).values,
            texttemplate="%{text}",
            textfont={"size": 10},
        ))
        fig.update_layout(
            height=400, margin=dict(l=0, r=0, t=10, b=0),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8b92a5"),
        )
        st.plotly_chart(fig, use_container_width=True)
        render_divider()

    # ── AI Insights Quick View ──
    render_section_header("insights", "AI Insights")
    if "insights" in st.session_state and st.session_state.insights:
        for insight in st.session_state.insights[:3]:
            render_insight_card(
                title=insight.title,
                description=insight.description,
                category=insight.category,
                severity=insight.severity,
            )
        st.caption("💡 View all insights in the **AI Insights** page.")
    else:
        render_empty_state(
            "brain", "No AI Insights Yet",
            "Go to the **AI Insights** page and click 'Generate Insights' to get started."
        )

    # ── Dataset Preview ──
    render_section_header("folder", "Data Preview")
    st.dataframe(df.head(20), use_container_width=True)
