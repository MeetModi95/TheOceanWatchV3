"""
Coral Reef Health Monitor — Premium Streamlit Dashboard
Ocean-themed dark UI with glassmorphism, custom KPI cards, and Plotly-dark charts.
"""

import streamlit as st
import pandas as pd
import pydeck as pdk
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ──────────────────────────────────────────────────────────────
# Page config
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Coral Reef Health Monitor",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "http://localhost:8000"

# ──────────────────────────────────────────────────────────────
# Theme state
# ──────────────────────────────────────────────────────────────
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

IS_DARK = st.session_state.theme == "dark"

# ──────────────────────────────────────────────────────────────
# Custom CSS — ocean dark theme
# ──────────────────────────────────────────────────────────────
_DARK_VARS = """
    --bg-primary: #0b1120;
    --bg-secondary: #111827;
    --bg-card: rgba(17, 24, 39, 0.7);
    --border-card: rgba(56, 189, 248, 0.15);
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --accent-teal: #06b6d4;
    --accent-cyan: #22d3ee;
    --accent-emerald: #10b981;
    --accent-amber: #f59e0b;
    --accent-rose: #f43f5e;
    --glass-bg: rgba(15, 23, 42, 0.6);
    --glass-border: rgba(56, 189, 248, 0.12);
    --bg-gradient: linear-gradient(145deg, #0b1120 0%, #0f172a 40%, #0c1929 100%);
    --sidebar-bg: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    --header-gradient: linear-gradient(135deg, #06b6d4, #22d3ee, #38bdf8);
    --kpi-sst-value: #fbbf24;
    --kpi-ph-value: #a78bfa;
    --kpi-health-value: #34d399;
    --kpi-anomaly-value: #fb7185;
    --footer-color: #475569;
    --info-color: #475569;
"""

_LIGHT_VARS = """
    --bg-primary: #f0f4f8;
    --bg-secondary: #ffffff;
    --bg-card: rgba(255, 255, 255, 0.85);
    --border-card: rgba(6, 182, 212, 0.18);
    --text-primary: #0f172a;
    --text-secondary: #475569;
    --accent-teal: #0891b2;
    --accent-cyan: #06b6d4;
    --accent-emerald: #059669;
    --accent-amber: #d97706;
    --accent-rose: #e11d48;
    --glass-bg: rgba(255, 255, 255, 0.7);
    --glass-border: rgba(6, 182, 212, 0.15);
    --bg-gradient: linear-gradient(145deg, #e0f2fe 0%, #f0f9ff 40%, #ecfeff 100%);
    --sidebar-bg: linear-gradient(180deg, #f0f9ff 0%, #e0f2fe 100%);
    --header-gradient: linear-gradient(135deg, #0891b2, #0e7490, #155e75);
    --kpi-sst-value: #b45309;
    --kpi-ph-value: #7c3aed;
    --kpi-health-value: #059669;
    --kpi-anomaly-value: #e11d48;
    --footer-color: #94a3b8;
    --info-color: #64748b;
"""

_theme_vars = _DARK_VARS if IS_DARK else _LIGHT_VARS

# Inject theme variables (f-string needed for interpolation)
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
:root {{
{_theme_vars}
}}
</style>
""", unsafe_allow_html=True)

# Inject CSS rules (regular string — no brace escaping needed)
st.markdown("""
<style>

/* ── Global ── */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: var(--bg-gradient) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stHeader"] { background: transparent !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--sidebar-bg) !important;
    border-right: 1px solid var(--glass-border) !important;
}
[data-testid="stSidebar"] * {
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] .stSlider > div > div > div {
    background: var(--accent-teal) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: transparent !important;
    border-bottom: 1px solid rgba(56, 189, 248, 0.1);
    padding-bottom: 0;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-secondary) !important;
    border: none !important;
    font-weight: 500;
    font-size: 0.95rem;
    padding: 10px 20px;
    border-radius: 8px 8px 0 0;
    transition: all 0.3s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--accent-cyan) !important;
    background: rgba(6, 182, 212, 0.06) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--accent-cyan) !important;
    border-bottom: 2px solid var(--accent-cyan) !important;
    background: rgba(6, 182, 212, 0.08) !important;
}
/* hide default tab highlight bar */
.stTabs [data-baseweb="tab-highlight"] { display: none; }

/* ── Metric cards (default st.metric override) ── */
[data-testid="stMetric"] {
    background: var(--bg-card);
    backdrop-filter: blur(12px);
    border: 1px solid var(--border-card);
    border-radius: 14px;
    padding: 18px 20px;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(6, 182, 212, 0.12);
}
[data-testid="stMetric"] label {
    color: var(--text-secondary) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-weight: 700 !important;
    font-size: 1.75rem !important;
}

/* ── DataFrame / tables ── */
[data-testid="stDataFrame"], .stDataFrame {
    background: var(--bg-card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 12px !important;
    overflow: hidden;
}

/* ── Alerts (st.success, st.warning, st.error, st.info) ── */
.stAlert {
    border-radius: 10px !important;
    border: none !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Dividers ── */
hr {
    border-color: rgba(56, 189, 248, 0.08) !important;
}

/* ── Custom KPI card ── */
.kpi-row {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
}
.kpi-card {
    flex: 1;
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    border: 1px solid var(--border-card);
    border-radius: 16px;
    padding: 22px 24px;
    text-align: center;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    position: relative;
    overflow: hidden;
}
.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(6, 182, 212, 0.15);
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 16px 16px 0 0;
}
.kpi-card .kpi-icon { font-size: 1.8rem; margin-bottom: 6px; }
.kpi-card .kpi-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94a3b8;
    margin-bottom: 4px;
    font-weight: 500;
}
.kpi-card .kpi-value {
    font-size: 2rem;
    font-weight: 700;
    color: #f1f5f9;
}
.kpi-sst::before { background: linear-gradient(90deg, #f59e0b, #f97316); }
.kpi-ph::before  { background: linear-gradient(90deg, #8b5cf6, #6366f1); }
.kpi-health::before { background: linear-gradient(90deg, #10b981, #06b6d4); }
.kpi-anomaly::before { background: linear-gradient(90deg, #f43f5e, #e11d48); }

.kpi-sst .kpi-value { color: var(--kpi-sst-value); }
.kpi-ph .kpi-value  { color: var(--kpi-ph-value); }
.kpi-health .kpi-value { color: var(--kpi-health-value); }
.kpi-anomaly .kpi-value { color: var(--kpi-anomaly-value); }

/* ── Status badges ── */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 20px;
    border-radius: 50px;
    font-weight: 600;
    font-size: 0.9rem;
}
.status-normal {
    background: rgba(16, 185, 129, 0.12);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.25);
}
.status-anomaly {
    background: rgba(244, 63, 94, 0.12);
    color: #fb7185;
    border: 1px solid rgba(244, 63, 94, 0.25);
    animation: pulse-red 2s infinite;
}
@keyframes pulse-red {
    0%, 100% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.3); }
    50% { box-shadow: 0 0 0 8px rgba(244, 63, 94, 0); }
}

/* ── Header ── */
.dashboard-header {
    text-align: center;
    padding: 20px 0 10px 0;
}
.dashboard-header h1 {
    font-size: 2.2rem;
    font-weight: 700;
    background: var(--header-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}
.dashboard-header p {
    color: var(--info-color);
    font-size: 0.95rem;
    font-weight: 400;
}

/* ── Footer ── */
.dashboard-footer {
    text-align: center;
    padding: 30px 0 10px 0;
    border-top: 1px solid rgba(56, 189, 248, 0.08);
    margin-top: 40px;
    color: var(--footer-color);
    font-size: 0.8rem;
}
.dashboard-footer a { color: #06b6d4; text-decoration: none; }

/* ── Anomaly summary card ── */
.anomaly-summary {
    background: linear-gradient(135deg, rgba(244,63,94,0.08) 0%, rgba(239,68,68,0.04) 100%);
    border: 1px solid rgba(244, 63, 94, 0.18);
    border-radius: 14px;
    padding: 20px 26px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 16px;
}
.anomaly-summary .anomaly-count {
    font-size: 2.4rem;
    font-weight: 700;
    color: #fb7185;
}
.anomaly-summary .anomaly-label {
    font-size: 0.9rem;
    color: #94a3b8;
}

/* ── Section subheadings ── */
.section-subhead {
    color: #64748b;
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
    margin: 20px 0 10px 0;
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# Header
# ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="dashboard-header">
    <h1>🌊 Coral Reef Health Monitor</h1>
    <p>Real-time AI-powered ocean health monitoring &nbsp;·&nbsp; Powered by NOAA &amp; Machine Learning</p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Dashboard Settings")
    st.markdown("---")

    # Theme toggle
    theme_label = "🌙 Dark Mode" if IS_DARK else "☀️ Light Mode"
    if st.button(theme_label, use_container_width=True, key="theme_toggle"):
        st.session_state.theme = "light" if IS_DARK else "dark"
        st.rerun()

    st.markdown("")
    time_range = st.slider("📅 Days to display", 1, 90, 30)
    st.markdown("")
    refresh_interval = st.selectbox("🔄 Refresh interval", ["5s", "30s", "1m", "5m"])

    # Reef status indicator
    st.markdown("---")
    st.markdown("### 🐠 System Status")
    try:
        health = requests.get(f"{API_URL}/health", timeout=3).json()
        st.markdown(f"**API:** 🟢 Online")
    except Exception:
        st.markdown(f"**API:** 🔴 Offline")
    st.markdown(f"**Updated:** {datetime.now().strftime('%H:%M:%S')}")

    st.markdown("---")
    st.markdown(
        f"<div style='color:var(--footer-color); font-size:0.75rem; padding-top:10px;'>"
        "Data: NOAA CRW · Allen Coral Atlas<br>"
        "ML: LSTM + Isolation Forest<br>"
        "v1.0.0"
        "</div>",
        unsafe_allow_html=True,
    )

# ──────────────────────────────────────────────────────────────
# Plotly theme helper (adapts to light / dark)
# ──────────────────────────────────────────────────────────────
if IS_DARK:
    PLOTLY_LAYOUT = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#94a3b8"),
        title_font=dict(size=15, color="#e2e8f0"),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis=dict(gridcolor="rgba(56,189,248,0.06)", showline=False),
        yaxis=dict(gridcolor="rgba(56,189,248,0.06)", showline=False),
        hoverlabel=dict(
            bgcolor="#1e293b",
            bordercolor="rgba(56,189,248,0.2)",
            font=dict(color="#e2e8f0", family="Inter"),
        ),
    )
else:
    PLOTLY_LAYOUT = dict(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#334155"),
        title_font=dict(size=15, color="#0f172a"),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis=dict(gridcolor="rgba(6,182,212,0.08)", showline=False),
        yaxis=dict(gridcolor="rgba(6,182,212,0.08)", showline=False),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="rgba(6,182,212,0.25)",
            font=dict(color="#0f172a", family="Inter"),
        ),
    )

MAP_STYLE = (
    "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json"
    if IS_DARK
    else "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json"
)

TOOLTIP_BG = "#1e293b" if IS_DARK else "#ffffff"
TOOLTIP_TEXT = "#e2e8f0" if IS_DARK else "#0f172a"
TOOLTIP_BORDER = "rgba(56,189,248,0.2)" if IS_DARK else "rgba(6,182,212,0.25)"

COLORS = {
    "teal": "#06b6d4" if IS_DARK else "#0891b2",
    "cyan": "#22d3ee" if IS_DARK else "#06b6d4",
    "emerald": "#10b981" if IS_DARK else "#059669",
    "amber": "#f59e0b" if IS_DARK else "#d97706",
    "rose": "#f43f5e" if IS_DARK else "#e11d48",
    "violet": "#8b5cf6" if IS_DARK else "#7c3aed",
}

# ──────────────────────────────────────────────────────────────
# Tabs
# ──────────────────────────────────────────────────────────────
tabs = st.tabs(["🏠 Overview", "🗺️ Map View", "📈 Analytics", "⚠️ Anomalies"])

# ═══════════════════════════════════════════════════════════════
# TAB 1 — Overview
# ═══════════════════════════════════════════════════════════════
with tabs[0]:
    try:
        stats = requests.get(f"{API_URL}/stats", timeout=5).json()

        # Custom KPI row
        st.markdown(f"""
        <div class="kpi-row">
            <div class="kpi-card kpi-sst">
                <div class="kpi-icon">🌡️</div>
                <div class="kpi-label">Avg Sea Surface Temp</div>
                <div class="kpi-value">{stats['avg_sst']:.2f}°C</div>
            </div>
            <div class="kpi-card kpi-ph">
                <div class="kpi-icon">🧪</div>
                <div class="kpi-label">Avg Ocean pH</div>
                <div class="kpi-value">{stats['avg_ph']:.2f}</div>
            </div>
            <div class="kpi-card kpi-health">
                <div class="kpi-icon">💚</div>
                <div class="kpi-label">Avg Health Score</div>
                <div class="kpi-value">{stats['avg_health_score']:.1f}%</div>
            </div>
            <div class="kpi-card kpi-anomaly">
                <div class="kpi-icon">⚠️</div>
                <div class="kpi-label">Anomalies Detected</div>
                <div class="kpi-value">{stats['anomalies_detected']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    except Exception:
        st.error("⚡ Unable to connect to API — is the backend running on port 8000?")

    # Latest reading
    try:
        latest = requests.get(f"{API_URL}/data/latest", timeout=5).json()
        if "error" not in latest:
            st.markdown('<div class="section-subhead">Latest Reading</div>', unsafe_allow_html=True)
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.markdown(
                    f'<span class="status-badge status-normal">📅 &nbsp;{latest.get("date", "N/A")}</span>',
                    unsafe_allow_html=True,
                )
            with col2:
                if latest.get("anomaly"):
                    st.markdown(
                        '<span class="status-badge status-anomaly">🔴 &nbsp;ANOMALY DETECTED</span>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<span class="status-badge status-normal">🟢 &nbsp;All Systems Normal</span>',
                        unsafe_allow_html=True,
                    )
            with col3:
                st.markdown(
                    f"<div style='text-align:right;color:#64748b;padding-top:10px;font-size:0.85rem;'>"
                    f"SST <b style='color:#fbbf24'>{latest.get('sst', 'N/A')}°C</b> &nbsp; "
                    f"pH <b style='color:#a78bfa'>{latest.get('ph', 'N/A')}</b></div>",
                    unsafe_allow_html=True,
                )
    except Exception:
        pass

    # Quick mini-chart in overview (SST sparkline)
    try:
        ts_data = requests.get(f"{API_URL}/data/timeseries?days=14", timeout=5).json()
        if isinstance(ts_data, list) and ts_data:
            df_mini = pd.DataFrame(ts_data)
            df_mini["date"] = pd.to_datetime(df_mini["date"])
            # aggregate by date for a clean sparkline
            df_agg = df_mini.groupby("date").agg({"sst": "mean", "health_score": "mean"}).reset_index()

            st.markdown('<div class="section-subhead">14-Day Trend</div>', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df_agg["date"], y=df_agg["sst"],
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color=COLORS["amber"], width=2),
                    fillcolor="rgba(245,158,11,0.08)",
                    name="SST",
                ))
                fig.update_layout(
                    **PLOTLY_LAYOUT,
                    title="Sea Surface Temperature (°C)",
                    height=220,
                    showlegend=False,
                    margin=dict(l=40, r=10, t=40, b=30),
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=df_agg["date"], y=df_agg["health_score"],
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color=COLORS["emerald"], width=2),
                    fillcolor="rgba(16,185,129,0.08)",
                    name="Health",
                ))
                fig2.update_layout(
                    **PLOTLY_LAYOUT,
                    title="Reef Health Score (%)",
                    height=220,
                    showlegend=False,
                    margin=dict(l=40, r=10, t=40, b=30),
                )
                st.plotly_chart(fig2, use_container_width=True)
    except Exception:
        pass

# ═══════════════════════════════════════════════════════════════
# TAB 2 — Map View
# ═══════════════════════════════════════════════════════════════
with tabs[1]:
    try:
        data = requests.get(f"{API_URL}/data/timeseries?days={time_range}", timeout=10).json()

        if isinstance(data, list) and data:
            df = pd.DataFrame(data)

            def _health_color(score):
                t = max(0, min(score, 100)) / 100
                r = int(255 * (1 - t))
                g = int(200 * t)
                return [r, g, 80, 190]

            df["color"] = df["health_score"].apply(_health_color)

            # Deduplicate to latest reading per site for cleaner map
            df_map = df.sort_values("date", ascending=False).drop_duplicates(
                subset=["latitude", "longitude"], keep="first"
            )

            n_sites = df_map.shape[0]
            n_regions = df_map["region"].nunique() if "region" in df_map.columns else "?"

            st.pydeck_chart(
                pdk.Deck(
                    map_style=MAP_STYLE,
                    initial_view_state=pdk.ViewState(
                        latitude=24.5,
                        longitude=-82.0,
                        zoom=3.8,
                        pitch=25,
                    ),
                    layers=[
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=df_map,
                            get_position="[longitude, latitude]",
                            get_color="color",
                            get_radius=35000,
                            radius_min_pixels=5,
                            radius_max_pixels=18,
                            pickable=True,
                            opacity=0.9,
                        )
                    ],
                    tooltip={
                        "html": (
                            "<div style='font-family:Inter,sans-serif;padding:10px;min-width:180px;'>"
                            "<b style='color:#22d3ee;font-size:1rem;'>🌊 {site_name}</b><br/>"
                            "<span style='color:#64748b;font-size:0.8rem;'>{region}</span><hr style='border-color:rgba(56,189,248,0.15);margin:6px 0;'/>"
                            "<span style='color:#94a3b8;'>SST:</span> <b style='color:#fbbf24;'>{sst} °C</b><br/>"
                            "<span style='color:#94a3b8;'>pH:</span> <b style='color:#a78bfa;'>{ph}</b><br/>"
                            "<span style='color:#94a3b8;'>DHW:</span> <b>{dhw}</b><br/>"
                            "<span style='color:#94a3b8;'>Health:</span> <b style='color:#34d399;'>{health_score}%</b>"
                            "</div>"
                        ),
                        "style": {
                            "backgroundColor": TOOLTIP_BG,
                            "color": TOOLTIP_TEXT,
                            "border": f"1px solid {TOOLTIP_BORDER}",
                            "borderRadius": "12px",
                        },
                    },
                ),
                height=550,
            )

            # Legend & stats
            st.markdown(
                f"<div style='display:flex;gap:24px;justify-content:center;padding:12px 0;color:#64748b;font-size:0.8rem;'>"
                f"<span>🟢 Healthy (&gt;70)</span>"
                f"<span>🟡 Moderate (40–70)</span>"
                f"<span>🔴 Critical (&lt;40)</span>"
                f"<span style='margin-left:20px;'>📍 <b style='color:#e2e8f0;'>{n_sites}</b> sites across <b style='color:#e2e8f0;'>{n_regions}</b> U.S. reef regions</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.warning("No spatial data available")
    except Exception as e:
        st.error(f"Map error: {e}")

# ═══════════════════════════════════════════════════════════════
# TAB 3 — Analytics
# ═══════════════════════════════════════════════════════════════
with tabs[2]:
    try:
        data = requests.get(f"{API_URL}/data/timeseries?days={time_range}", timeout=10).json()

        if isinstance(data, list) and data:
            df = pd.DataFrame(data)
            df["date"] = pd.to_datetime(df["date"])
            df_agg = df.groupby("date").agg(
                sst=("sst", "mean"),
                ph=("ph", "mean"),
                health_score=("health_score", "mean"),
            ).reset_index()

            col1, col2 = st.columns(2)

            # SST
            with col1:
                fig_sst = go.Figure()
                fig_sst.add_trace(go.Scatter(
                    x=df_agg["date"], y=df_agg["sst"],
                    mode="lines",
                    line=dict(color=COLORS["amber"], width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(245,158,11,0.06)",
                    name="SST",
                ))
                fig_sst.update_layout(**PLOTLY_LAYOUT, title="🌡️ Sea Surface Temperature (°C)", height=320)
                st.plotly_chart(fig_sst, use_container_width=True)

            # pH
            with col2:
                fig_ph = go.Figure()
                fig_ph.add_trace(go.Scatter(
                    x=df_agg["date"], y=df_agg["ph"],
                    mode="lines",
                    line=dict(color=COLORS["violet"], width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(139,92,246,0.06)",
                    name="pH",
                ))
                fig_ph.update_layout(**PLOTLY_LAYOUT, title="🧪 Ocean pH Level", height=320)
                st.plotly_chart(fig_ph, use_container_width=True)

            col1, col2 = st.columns(2)

            # Health Score
            with col1:
                fig_health = go.Figure()
                fig_health.add_trace(go.Scatter(
                    x=df_agg["date"], y=df_agg["health_score"],
                    mode="lines",
                    line=dict(color=COLORS["emerald"], width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(16,185,129,0.06)",
                    name="Health",
                ))
                fig_health.update_layout(**PLOTLY_LAYOUT, title="💚 Reef Health Score (%)", height=320)
                st.plotly_chart(fig_health, use_container_width=True)

            # Anomaly distribution donut
            with col2:
                anomaly_counts = df["anomaly"].value_counts()
                labels = ["Normal" if not x else "Anomaly" for x in anomaly_counts.index]
                colors = [COLORS["teal"] if l == "Normal" else COLORS["rose"] for l in labels]

                fig_donut = go.Figure(data=[go.Pie(
                    labels=labels,
                    values=anomaly_counts.values,
                    hole=0.55,
                    marker=dict(colors=colors, line=dict(color="#0f172a", width=2)),
                    textfont=dict(color="#e2e8f0", size=13),
                    hoverinfo="label+percent+value",
                )])
                fig_donut.update_layout(
                    **PLOTLY_LAYOUT,
                    title="📊 Data Distribution",
                    height=320,
                    showlegend=True,
                    legend=dict(font=dict(color="#94a3b8")),
                )
                st.plotly_chart(fig_donut, use_container_width=True)
    except Exception:
        st.error("Analytics data unavailable")

# ═══════════════════════════════════════════════════════════════
# TAB 4 — Anomalies
# ═══════════════════════════════════════════════════════════════
with tabs[3]:
    try:
        anomalies = requests.get(f"{API_URL}/data/anomalies", timeout=10).json()

        if isinstance(anomalies, list) and anomalies:
            # Summary card
            st.markdown(f"""
            <div class="anomaly-summary">
                <div class="anomaly-count">{len(anomalies)}</div>
                <div>
                    <div style="color:#e2e8f0; font-weight:600; font-size:1rem;">Anomalies Detected</div>
                    <div class="anomaly-label">Showing the 50 most recent events flagged by the Isolation Forest model</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            df_anomalies = pd.DataFrame(anomalies)

            # Rename columns for display
            display_cols = {
                "date": "Date",
                "site_name": "Site",
                "region": "Region",
                "sst": "SST (°C)",
                "dhw": "DHW",
                "ph": "pH",
                "health_score": "Health %",
            }
            df_display = df_anomalies[[c for c in display_cols if c in df_anomalies.columns]].rename(columns=display_cols)

            st.dataframe(
                df_display,
                use_container_width=True,
                height=400,
            )
        else:
            st.success("🎉 No anomalies detected — reef conditions are healthy!")
    except Exception:
        st.error("Unable to fetch anomalies")

# ──────────────────────────────────────────────────────────────
# Footer
# ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="dashboard-footer">
    🌊 <b>Coral Reef Health Monitor</b> v1.0.0 &nbsp;·&nbsp;
    NOAA CRW &nbsp;·&nbsp; Allen Coral Atlas &nbsp;·&nbsp; GOA-ON &nbsp;·&nbsp;
    LSTM + Isolation Forest &nbsp;·&nbsp;
    {datetime.now().strftime("%B %d, %Y %H:%M")}
</div>
""", unsafe_allow_html=True)
