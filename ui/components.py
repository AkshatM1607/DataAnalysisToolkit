"""
Reusable UI Components — KPI cards, insight cards, chat bubbles, etc.

DESIGN: Premium enterprise SaaS aesthetic.
Each function returns HTML rendered via st.markdown(unsafe_allow_html=True).
Components use CSS custom properties from styles.py for consistency.
"""

import streamlit as st
from ui.icons import get_icon


def render_kpi_card(icon: str, value: str, label: str, delta: str = None, delta_direction: str = "up"):
    """
    Render a minimal KPI card.

    Args:
        icon: Icon name (e.g., "bar-chart", "activity") or raw emoji as fallback
        value: Main metric value (e.g., "12,450")
        label: Description label (e.g., "Total Rows")
        delta: Change indicator (e.g., "+5.2%"), optional
        delta_direction: "up" (green) or "down" (red)
    """
    delta_html = ""
    if delta:
        cls = "kpi-delta kpi-delta-up" if delta_direction == "up" else "kpi-delta kpi-delta-down"
        # Use an SVG or simple arrow
        arrow = "↑" if delta_direction == "up" else "↓"
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'

    # Try fetching SVG from icons.py, fallback to raw string (emoji) if not found
    icon_html = get_icon(icon, size=22) or icon

    st.markdown(f"""
    <div class="kpi-card animate-fade-up">
        <div class="kpi-icon" style="color: var(--accent); opacity: 0.9;">{icon_html}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def render_insight_card(title: str, description: str, category: str = "info", severity: str = "info"):
    """Render a styled insight card with category and severity badges."""
    st.markdown(f"""
    <div class="insight-card animate-fade-up">
        <div style="margin-bottom: 0.5rem;">
            <span class="insight-badge badge-{category}">{category}</span>
            <span class="insight-badge badge-{severity}">{severity}</span>
        </div>
        <div class="insight-title">{title}</div>
        <div class="insight-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def render_chat_message(role: str, content: str):
    """Render a chat bubble for user or assistant."""
    css_class = "chat-user" if role == "user" else "chat-assistant"
    prefix = "You · " if role == "user" else "AI · "
    st.markdown(f"""
    <div class="{css_class} animate-fade-up">
        <span style="font-weight:600;font-size:0.72rem;opacity:0.6;display:block;margin-bottom:0.3rem;">{prefix}</span>
        {content}
    </div>
    """, unsafe_allow_html=True)


def render_quality_badge(score: float):
    """Render a color-coded data quality badge."""
    if score >= 90:
        cls, label = "quality-excellent", "Excellent"
    elif score >= 70:
        cls, label = "quality-good", "Good"
    elif score >= 50:
        cls, label = "quality-fair", "Fair"
    else:
        cls, label = "quality-poor", "Poor"

    st.markdown(f"""
    <div class="quality-badge {cls} animate-fade-in">
        {score:.0f}/100 · {label}
    </div>
    """, unsafe_allow_html=True)


def render_section_header(icon: str, title: str):
    """Render a styled section header."""
    icon_html = get_icon(icon, size=20) or icon
    st.markdown(f"""
    <div class="section-header animate-fade-in" style="display: flex; align-items: center; gap: 0.5rem; color: var(--text-primary);">
        <span style="color: var(--accent);">{icon_html}</span>
        {title}
    </div>
    """, unsafe_allow_html=True)


def render_loading_shimmer(count: int = 3):
    """Render shimmer loading placeholders."""
    for _ in range(count):
        st.markdown('<div class="loading-shimmer"></div>', unsafe_allow_html=True)


def render_divider():
    """Render a styled divider line."""
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


def render_empty_state(icon: str, title: str, description: str):
    """Render a centered empty state message."""
    icon_html = get_icon(icon, size=48) or icon
    st.markdown(f"""
    <div class="empty-state animate-fade-up">
        <div class="empty-state-icon" style="color: var(--text-tertiary); margin-bottom: 1rem;">{icon_html}</div>
        <div class="empty-state-title">{title}</div>
        <div class="empty-state-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)
