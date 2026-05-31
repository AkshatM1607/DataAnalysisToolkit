"""
Custom CSS Styles — Premium Enterprise SaaS Design System.

DESIGN PHILOSOPHY:
- Calm editorial minimalism inspired by Linear, Stripe, Notion, Vercel
- Typography-first hierarchy with Inter font
- Warm whites, charcoal black, muted grays, soft beige accents
- Subtle borders instead of heavy shadows
- Large spacing, rounded corners, modular card layout
- Quiet luxury interface — intelligent, premium, trustworthy
"""

import streamlit as st


def inject_styles(dark_mode: bool = True):
    """Inject the premium enterprise CSS design system."""

    css = f"""
    <style>
        /* ═══════════════════════════════════════════════════════
           TYPOGRAPHY — Inter with precise hierarchy
           ═══════════════════════════════════════════════════════ */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;450;500;550;600;700;800&display=swap');

        /* ═══════════════════════════════════════════════════════
           DESIGN TOKENS — Vibrant Premium Palette (Navy/Cream)
           ═══════════════════════════════════════════════════════ */
        :root {{
            /* ── Surface colors ── */
            /* Dark: Deep Navy Slate | Light: Warm Pearl/Cream */
            --bg-app:        {"#0B0F19" if dark_mode else "#F8F9FA"};
            --bg-surface:    {"#111827" if dark_mode else "#FFFFFF"};
            --bg-elevated:   {"#1F2937" if dark_mode else "#F3F4F6"};
            --bg-hover:      {"#374151" if dark_mode else "#E5E7EB"};
            --bg-active:     {"#4B5563" if dark_mode else "#D1D5DB"};
            --bg-subtle:     {"#0F172A" if dark_mode else "#FDFDFD"};

            /* ── Text colors ── */
            --text-primary:   {"#F9FAFB" if dark_mode else "#111827"};
            --text-secondary: {"#D1D5DB" if dark_mode else "#4B5563"};
            --text-tertiary:  {"#9CA3AF" if dark_mode else "#6B7280"};
            --text-muted:     {"#6B7280" if dark_mode else "#9CA3AF"};

            /* ── Border colors ── */
            --border-default:  {"rgba(255,255,255,0.08)" if dark_mode else "rgba(0,0,0,0.08)"};
            --border-subtle:   {"rgba(255,255,255,0.04)" if dark_mode else "rgba(0,0,0,0.04)"};
            --border-emphasis: {"rgba(255,255,255,0.15)" if dark_mode else "rgba(0,0,0,0.15)"};

            /* ── Accent — Vibrant Indigo ── */
            --accent:         {"#6366F1" if dark_mode else "#4F46E5"};
            --accent-subtle:  {"rgba(99,102,241,0.15)" if dark_mode else "rgba(79,70,229,0.1)"};
            --accent-hover:   {"rgba(99,102,241,0.25)" if dark_mode else "rgba(79,70,229,0.15)"};

            /* ── Semantic ── */
            --success:        {"#10B981" if dark_mode else "#059669"};
            --success-subtle: {"rgba(16,185,129,0.15)" if dark_mode else "rgba(5,150,105,0.1)"};
            --warning:        {"#F59E0B" if dark_mode else "#D97706"};
            --warning-subtle: {"rgba(245,158,11,0.15)" if dark_mode else "rgba(217,119,6,0.1)"};
            --danger:         {"#EF4444" if dark_mode else "#DC2626"};
            --danger-subtle:  {"rgba(239,68,68,0.15)" if dark_mode else "rgba(220,38,38,0.1)"};
            --info:           {"#3B82F6" if dark_mode else "#2563EB"};
            --info-subtle:    {"rgba(59,130,246,0.15)" if dark_mode else "rgba(37,99,235,0.1)"};

            /* ── Spacing ── */
            --space-xs: 0.25rem;
            --space-sm: 0.5rem;
            --space-md: 0.75rem;
            --space-lg: 1rem;
            --space-xl: 1.5rem;
            --space-2xl: 2rem;
            --space-3xl: 3rem;

            /* ── Radius ── */
            --radius-sm: 6px;
            --radius-md: 8px;
            --radius-lg: 12px;
            --radius-xl: 16px;

            /* ── Shadows — very subtle ── */
            --shadow-sm: 0 1px 2px rgba(0,0,0,{"0.3" if dark_mode else "0.05"});
            --shadow-md: 0 4px 12px rgba(0,0,0,{"0.4" if dark_mode else "0.08"});

            /* ── Transitions ── */
            --ease: cubic-bezier(0.4, 0, 0.2, 1);
            --duration: 200ms;
        }}

        /* ═══════════════════════════════════════════════════════
           ANIMATIONS
           ═══════════════════════════════════════════════════════ */
        @keyframes fadeUp {{
            from {{ opacity: 0; transform: translateY(12px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        
        .animate-fade-up {{
            animation: fadeUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }}
        
        .animate-fade-in {{
            animation: fadeIn 0.5s ease-out forwards;
        }}
        
        /* Stagger delays */
        .delay-100 {{ animation-delay: 100ms; }}
        .delay-200 {{ animation-delay: 200ms; }}
        .delay-300 {{ animation-delay: 300ms; }}

        /* ═══════════════════════════════════════════════════════
           GLOBAL RESET & BASE
           ═══════════════════════════════════════════════════════ */
        .stApp {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
            letter-spacing: -0.011em;
        }}

        /* Remove default Streamlit header bar */
        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        /* ═══════════════════════════════════════════════════════
           SIDEBAR — Clean, minimal navigation
           ═══════════════════════════════════════════════════════ */
        [data-testid="stSidebar"] {{
            background: {"#111113" if dark_mode else "#FAFAF9"} !important;
            border-right: 1px solid var(--border-default) !important;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            padding-top: 1.5rem !important;
        }}

        /* Sidebar radio buttons — clean nav items */
        [data-testid="stSidebar"] .stRadio > div {{
            gap: 2px !important;
        }}
        [data-testid="stSidebar"] .stRadio label {{
            font-size: 0.85rem !important;
            font-weight: 450 !important;
            color: var(--text-secondary) !important;
            padding: 0.5rem 0.75rem !important;
            border-radius: var(--radius-md) !important;
            transition: all var(--duration) var(--ease) !important;
            cursor: pointer !important;
        }}
        [data-testid="stSidebar"] .stRadio label:hover {{
            color: var(--text-primary) !important;
            background: var(--bg-hover) !important;
        }}
        [data-testid="stSidebar"] .stRadio label[data-checked="true"],
        [data-testid="stSidebar"] .stRadio input:checked + label {{
            color: var(--text-primary) !important;
            background: var(--bg-active) !important;
            font-weight: 550 !important;
        }}

        /* Sidebar buttons (sample data) */
        [data-testid="stSidebar"] .stButton > button {{
            background: var(--bg-elevated) !important;
            color: var(--text-secondary) !important;
            border: 1px solid var(--border-default) !important;
            border-radius: var(--radius-md) !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            padding: 0.45rem 0.75rem !important;
            transition: all var(--duration) var(--ease) !important;
        }}
        [data-testid="stSidebar"] .stButton > button:hover {{
            background: var(--bg-hover) !important;
            color: var(--text-primary) !important;
            border-color: var(--border-emphasis) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           METRICS — Refined, understated
           ═══════════════════════════════════════════════════════ */
        [data-testid="stMetric"] {{
            background: var(--bg-surface) !important;
            border: 1px solid var(--border-default) !important;
            border-radius: var(--radius-lg) !important;
            padding: var(--space-xl) !important;
        }}
        [data-testid="stMetricLabel"] {{
            font-size: 0.72rem !important;
            font-weight: 550 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.06em !important;
            color: var(--text-tertiary) !important;
        }}
        [data-testid="stMetricValue"] {{
            font-size: 1.5rem !important;
            font-weight: 700 !important;
            color: var(--text-primary) !important;
            letter-spacing: -0.025em !important;
        }}

        /* ═══════════════════════════════════════════════════════
           BUTTONS — Quiet, purposeful
           ═══════════════════════════════════════════════════════ */
        .stButton > button {{
            background: var(--bg-elevated) !important;
            color: var(--text-primary) !important;
            border: 1px solid var(--border-default) !important;
            border-radius: var(--radius-md) !important;
            font-family: 'Inter', sans-serif !important;
            font-size: 0.82rem !important;
            font-weight: 550 !important;
            padding: 0.5rem 1rem !important;
            transition: all var(--duration) var(--ease) !important;
            letter-spacing: -0.006em !important;
        }}
        .stButton > button:hover {{
            background: var(--bg-hover) !important;
            border-color: var(--border-emphasis) !important;
        }}
        .stButton > button:active {{
            transform: scale(0.98) !important;
        }}

        /* Primary button — subtle accent */
        .stButton > button[kind="primary"],
        button[data-testid="stBaseButton-primary"] {{
            background: var(--accent) !important;
            color: #FFFFFF !important;
            border: 1px solid transparent !important;
        }}
        .stButton > button[kind="primary"]:hover,
        button[data-testid="stBaseButton-primary"]:hover {{
            opacity: 0.9 !important;
        }}

        /* ═══════════════════════════════════════════════════════
           TABS — Clean, inline
           ═══════════════════════════════════════════════════════ */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0 !important;
            border-bottom: 1px solid var(--border-default) !important;
            background: transparent !important;
        }}
        .stTabs [data-baseweb="tab"] {{
            font-family: 'Inter', sans-serif !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            color: var(--text-tertiary) !important;
            border-bottom: 2px solid transparent !important;
            border-radius: 0 !important;
            padding: 0.6rem 1rem !important;
            background: transparent !important;
            transition: all var(--duration) var(--ease) !important;
        }}
        .stTabs [data-baseweb="tab"]:hover {{
            color: var(--text-primary) !important;
        }}
        .stTabs [aria-selected="true"] {{
            color: var(--text-primary) !important;
            font-weight: 600 !important;
            border-bottom-color: var(--accent) !important;
        }}
        .stTabs [data-baseweb="tab-highlight"] {{
            background-color: var(--accent) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           DATAFRAME — Clean table styling
           ═══════════════════════════════════════════════════════ */
        [data-testid="stDataFrame"] {{
            border: 1px solid var(--border-default) !important;
            border-radius: var(--radius-lg) !important;
            overflow: hidden !important;
        }}

        /* ═══════════════════════════════════════════════════════
           SELECT / MULTISELECT / INPUT — Refined form controls
           ═══════════════════════════════════════════════════════ */
        .stSelectbox > div > div,
        .stMultiSelect > div > div,
        .stTextInput > div > div > input {{
            border-radius: var(--radius-md) !important;
            font-size: 0.85rem !important;
            font-family: 'Inter', sans-serif !important;
        }}

        /* ═══════════════════════════════════════════════════════
           FILE UPLOADER — Minimal
           ═══════════════════════════════════════════════════════ */
        [data-testid="stFileUploader"] {{
            border-radius: var(--radius-lg) !important;
        }}
        [data-testid="stFileUploader"] section {{
            border: 1px dashed var(--border-emphasis) !important;
            border-radius: var(--radius-lg) !important;
            padding: var(--space-lg) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           TOGGLE — Cleaner
           ═══════════════════════════════════════════════════════ */
        .stToggle label {{
            font-size: 0.82rem !important;
            font-weight: 450 !important;
        }}

        /* ═══════════════════════════════════════════════════════
           ALERTS — Understated
           ═══════════════════════════════════════════════════════ */
        .stAlert {{
            border-radius: var(--radius-md) !important;
            font-size: 0.85rem !important;
            border-left-width: 3px !important;
        }}

        /* ═══════════════════════════════════════════════════════
           DOWNLOAD BUTTON — Consistent
           ═══════════════════════════════════════════════════════ */
        [data-testid="stDownloadButton"] > button {{
            background: var(--bg-elevated) !important;
            border: 1px solid var(--border-default) !important;
            border-radius: var(--radius-md) !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            color: var(--text-secondary) !important;
        }}
        [data-testid="stDownloadButton"] > button:hover {{
            background: var(--bg-hover) !important;
            color: var(--text-primary) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           CHAT INPUT — Clean bar
           ═══════════════════════════════════════════════════════ */
        [data-testid="stChatInput"] {{
            border-radius: var(--radius-lg) !important;
        }}
        [data-testid="stChatInput"] textarea {{
            font-family: 'Inter', sans-serif !important;
            font-size: 0.85rem !important;
        }}

        /* ═══════════════════════════════════════════════════════
           EXPANDER — Minimal
           ═══════════════════════════════════════════════════════ */
        .streamlit-expanderHeader {{
            font-size: 0.85rem !important;
            font-weight: 550 !important;
            border-radius: var(--radius-md) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           CUSTOM COMPONENTS — KPI, Insight, Chat, etc.
           ═══════════════════════════════════════════════════════ */

        /* ── KPI Card ── */
        .kpi-card {{
            background: var(--bg-surface);
            border: 1px solid var(--border-default);
            border-radius: var(--radius-lg);
            padding: 1.25rem 1.5rem;
            transition: border-color var(--duration) var(--ease);
            position: relative;
        }}
        .kpi-card:hover {{
            border-color: var(--border-emphasis);
        }}
        .kpi-icon {{
            font-size: 1.15rem;
            margin-bottom: 0.75rem;
            opacity: 0.7;
        }}
        .kpi-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: var(--text-primary);
            letter-spacing: -0.03em;
            line-height: 1.1;
        }}
        .kpi-label {{
            font-size: 0.7rem;
            font-weight: 550;
            color: var(--text-tertiary);
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-top: 0.4rem;
        }}
        .kpi-delta {{
            font-size: 0.72rem;
            font-weight: 500;
            margin-top: 0.35rem;
            display: inline-flex;
            align-items: center;
            gap: 0.2rem;
            padding: 0.15rem 0.45rem;
            border-radius: var(--radius-sm);
        }}
        .kpi-delta-up {{
            color: var(--success);
            background: var(--success-subtle);
        }}
        .kpi-delta-down {{
            color: var(--danger);
            background: var(--danger-subtle);
        }}

        /* ── Insight Card ── */
        .insight-card {{
            background: var(--bg-surface);
            border: 1px solid var(--border-default);
            border-radius: var(--radius-lg);
            padding: 1.25rem 1.5rem;
            margin-bottom: 0.75rem;
            transition: border-color var(--duration) var(--ease);
        }}
        .insight-card:hover {{
            border-color: var(--border-emphasis);
        }}
        .insight-title {{
            font-size: 0.9rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 0.4rem;
            letter-spacing: -0.01em;
            line-height: 1.4;
        }}
        .insight-desc {{
            font-size: 0.82rem;
            color: var(--text-secondary);
            line-height: 1.65;
            letter-spacing: -0.006em;
        }}
        .insight-badge {{
            display: inline-flex;
            align-items: center;
            padding: 0.15rem 0.55rem;
            border-radius: 100px;
            font-size: 0.65rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-right: 0.35rem;
        }}
        .badge-trend        {{ background: var(--accent-subtle);  color: var(--accent); }}
        .badge-correlation   {{ background: var(--success-subtle); color: var(--success); }}
        .badge-anomaly       {{ background: var(--danger-subtle);  color: var(--danger); }}
        .badge-distribution  {{ background: var(--warning-subtle); color: var(--warning); }}
        .badge-quality       {{ background: var(--info-subtle);    color: var(--info); }}
        .badge-recommendation {{ background: var(--accent-subtle); color: var(--accent); }}
        .badge-info          {{ background: var(--info-subtle);    color: var(--info); }}
        .badge-warning       {{ background: var(--warning-subtle); color: var(--warning); }}
        .badge-critical      {{ background: var(--danger-subtle);  color: var(--danger); }}

        /* ── Chat Bubbles ── */
        .chat-user {{
            background: var(--accent);
            color: #FFFFFF;
            border-radius: var(--radius-lg) var(--radius-lg) var(--radius-sm) var(--radius-lg);
            padding: 0.75rem 1rem;
            margin: 0.4rem 0;
            max-width: 78%;
            margin-left: auto;
            font-size: 0.85rem;
            line-height: 1.55;
        }}
        .chat-assistant {{
            background: var(--bg-elevated);
            color: var(--text-primary);
            border: 1px solid var(--border-default);
            border-radius: var(--radius-lg) var(--radius-lg) var(--radius-lg) var(--radius-sm);
            padding: 0.75rem 1rem;
            margin: 0.4rem 0;
            max-width: 85%;
            font-size: 0.85rem;
            line-height: 1.65;
        }}

        /* ── Section Header ── */
        .section-header {{
            font-size: 0.95rem;
            font-weight: 650;
            color: var(--text-primary);
            margin: 2rem 0 0.75rem 0;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            letter-spacing: -0.015em;
        }}

        /* ── Quality Badge ── */
        .quality-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.4rem 0.85rem;
            border-radius: 100px;
            font-weight: 600;
            font-size: 0.78rem;
            letter-spacing: -0.006em;
        }}
        .quality-excellent {{ background: var(--success-subtle); color: var(--success); }}
        .quality-good      {{ background: var(--info-subtle);    color: var(--info); }}
        .quality-fair       {{ background: var(--warning-subtle); color: var(--warning); }}
        .quality-poor       {{ background: var(--danger-subtle);  color: var(--danger); }}

        /* ── Divider ── */
        .divider {{
            height: 1px;
            background: var(--border-default);
            margin: 1.75rem 0;
        }}

        /* ── Empty State ── */
        .empty-state {{
            text-align: center;
            padding: 3.5rem 1.5rem;
        }}
        .empty-state-icon {{
            font-size: 2rem;
            margin-bottom: 0.75rem;
            opacity: 0.5;
        }}
        .empty-state-title {{
            font-size: 0.95rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 0.35rem;
            letter-spacing: -0.01em;
        }}
        .empty-state-desc {{
            font-size: 0.82rem;
            color: var(--text-tertiary);
            line-height: 1.5;
        }}

        /* ── Brand ── */
        .brand-title {{
            font-size: 0.92rem;
            font-weight: 700;
            color: var(--text-primary);
            letter-spacing: -0.025em;
            margin-bottom: 0.15rem;
        }}
        .brand-subtitle {{
            font-size: 0.7rem;
            font-weight: 450;
            color: var(--text-tertiary);
            letter-spacing: 0.02em;
            margin-bottom: 1.25rem;
        }}

        /* ── Loading Shimmer — very subtle ── */
        @keyframes shimmer {{
            0% {{ background-position: -200% 0; }}
            100% {{ background-position: 200% 0; }}
        }}
        .loading-shimmer {{
            background: linear-gradient(90deg,
                var(--bg-surface) 25%,
                var(--bg-hover) 50%,
                var(--bg-surface) 75%);
            background-size: 200% 100%;
            animation: shimmer 2s infinite;
            border-radius: var(--radius-md);
            height: 72px;
            margin: 0.5rem 0;
            border: 1px solid var(--border-subtle);
        }}

        /* ═══════════════════════════════════════════════════════
           PLOTLY CHART OVERRIDES — Clean background
           ═══════════════════════════════════════════════════════ */
        .js-plotly-plot .plotly .main-svg {{
            border-radius: var(--radius-lg) !important;
        }}

        /* ═══════════════════════════════════════════════════════
           SCROLLBAR — Minimal
           ═══════════════════════════════════════════════════════ */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        ::-webkit-scrollbar-thumb {{
            background: {"rgba(255,255,255,0.08)" if dark_mode else "rgba(0,0,0,0.1)"};
            border-radius: 100px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: {"rgba(255,255,255,0.15)" if dark_mode else "rgba(0,0,0,0.18)"};
        }}

        /* ═══════════════════════════════════════════════════════
           CAPTION / SMALL TEXT
           ═══════════════════════════════════════════════════════ */
        .stCaption, [data-testid="stCaption"] {{
            font-size: 0.72rem !important;
            color: var(--text-muted) !important;
            letter-spacing: 0.01em !important;
        }}

        /* ═══════════════════════════════════════════════════════
           MARKDOWN OVERRIDES
           ═══════════════════════════════════════════════════════ */
        .stMarkdown h4 {{
            font-size: 0.88rem !important;
            font-weight: 650 !important;
            color: var(--text-primary) !important;
            letter-spacing: -0.01em !important;
            margin-top: 1.25rem !important;
            margin-bottom: 0.5rem !important;
        }}
        .stMarkdown p {{
            font-size: 0.85rem !important;
            line-height: 1.6 !important;
            color: var(--text-secondary) !important;
        }}
        .stMarkdown code {{
            font-size: 0.78rem !important;
            padding: 0.15rem 0.4rem !important;
            border-radius: var(--radius-sm) !important;
            background: var(--bg-elevated) !important;
            border: 1px solid var(--border-subtle) !important;
        }}
        .stMarkdown hr {{
            border-color: var(--border-default) !important;
            margin: 1.5rem 0 !important;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
