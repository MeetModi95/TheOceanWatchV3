import os
import base64
from pathlib import Path
import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go

try:
    from streamlit_autorefresh import st_autorefresh
    _HAS_AUTOREFRESH = True
except ImportError:
    st.error("Please install `streamlit-autorefresh` first to enable auto-refresh features.")
    _HAS_AUTOREFRESH = False

st.set_page_config(page_title=" Ocean Watch (v2)", page_icon="🌊", layout="wide")

API_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
REQUEST_TIMEOUT = 10

# ---------------------------------------------------------------------------
# Load background images as base64
# ---------------------------------------------------------------------------
_FRONTEND_DIR = Path(__file__).resolve().parent

@st.cache_data
def _load_bg_b64(filename: str) -> str:
    path = _FRONTEND_DIR / filename
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode()
    return ""

_BG_DARK  = _load_bg_b64("reef_bg.jpg")
_BG_LIGHT = _load_bg_b64("reef_bg_light.jpg")

# ---------------------------------------------------------------------------
# Theme state
# ---------------------------------------------------------------------------
if "theme" not in st.session_state:
    st.session_state.theme = "Dark"
is_dark = st.session_state.theme == "Dark"

# ---------------------------------------------------------------------------
# CSS — no animations, supports dark + light, coral reef photo background
# ---------------------------------------------------------------------------
def _css(dark: bool) -> str:
    bg_b64 = _BG_DARK if dark else _BG_LIGHT
    overlay = "rgba(0,15,28,0.35)" if dark else "rgba(255,255,255,0.62)"

    if dark:
        app_bg = f"""background: {overlay};"""
        card_bg      = "rgba(8,28,48,0.82)"
        card_border  = "rgba(126,207,237,0.18)"
        card_hover_b = "rgba(126,207,237,0.52)"
        card_shadow  = "0 0 26px rgba(126,207,237,0.1), 0 6px 18px rgba(0,0,0,0.32)"
        label_color  = "#7ecfed"
        value_color  = "#e8f4f8"
        sub_color    = "#4e7a8a"
        title_color  = "#7ecfed"
        title_shadow = "text-shadow: 0 0 32px rgba(126,207,237,0.22);"
        subtitle_col = "#7a9db0"
        note_color   = "#4e7a8a"
        note_border  = "rgba(126,207,237,0.2)"
        ok_bg        = "rgba(46,204,113,0.07)"
        ok_border    = "rgba(46,204,113,0.3)"
        ok_color     = "#a0e4b8"
        alert_bg     = "linear-gradient(135deg, rgba(231,76,60,0.1), rgba(231,76,60,0.04))"
        alert_border = "rgba(231,76,60,0.42)"
        alert_color  = "#f0b0aa"
        sidebar_bg   = "rgba(4,18,32,0.92)"
        sidebar_br   = "rgba(126,207,237,0.1)"
        tab_color    = "#7a9db0"
        tab_active   = "#7ecfed"
        block_pad    = "130px"
    else:
        app_bg = f"""background: {overlay};"""
        card_bg      = "rgba(255, 255, 255, 0.94)"
        card_border  = "rgba(14, 165, 233, 0.15)"
        card_hover_b = "rgba(14, 165, 233, 0.45)"
        card_shadow  = "0 8px 32px rgba(0, 60, 120, 0.14), 0 2px 8px rgba(0, 0, 0, 0.06)"
        label_color  = "#0369a1"
        value_color  = "#0c1e2d"
        sub_color    = "#475569"
        title_color  = "#0c1e2d"
        title_shadow = "text-shadow: 0 2px 8px rgba(2, 132, 199, 0.2);"
        subtitle_col = "#1e3a5f"
        note_color   = "#0f5e55"
        note_border  = "rgba(13, 148, 136, 0.4)"
        ok_bg        = "rgba(16, 185, 129, 0.12)"
        ok_border    = "rgba(5, 150, 105, 0.4)"
        ok_color     = "#065f46"
        alert_bg     = "rgba(220, 38, 38, 0.08)"
        alert_border = "rgba(220, 38, 38, 0.35)"
        alert_color  = "#991b1b"
        sidebar_bg   = "rgba(241, 248, 255, 0.97)"
        sidebar_br   = "rgba(14, 165, 233, 0.12)"
        tab_color    = "#334155"
        tab_active   = "#0284c7"
        block_pad    = "130px"

    if dark:
        title_grad = "linear-gradient(135deg, #7ecfed 0%, #4edfa0 50%, #7ecfed 100%)"
    else:
        title_grad = "linear-gradient(135deg, #0284c7 0%, #0d9488 50%, #0284c7 100%)"

    # Build light-mode override CSS as a plain string (avoids f-string brace escaping)
    if not dark:
        light_overrides = """
/* ── Sidebar text overrides for light mode ── */
[data-testid="stSidebar"] * { color: #1e293b !important; }
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #0369a1 !important;
    font-weight: 700;
    font-size: 1.05rem;
    letter-spacing: 0.02em;
    padding-bottom: 4px;
    border-bottom: 2px solid rgba(14,165,233,0.12);
    margin-bottom: 10px;
}
[data-testid="stSidebar"] .stMarkdown p { color: #334155 !important; font-size: 0.88rem; line-height: 1.5; }
[data-testid="stSidebar"] .stCaption { color: #64748b !important; }
[data-testid="stSidebar"] label { color: #1e293b !important; font-weight: 500; }
[data-testid="stSidebar"] .stSlider label { color: #0f172a !important; }
[data-testid="stSidebar"] .stSlider [data-testid="stTickBarMin"],
[data-testid="stSidebar"] .stSlider [data-testid="stTickBarMax"],
[data-testid="stSidebar"] .stSlider [data-testid="stThumbValue"] { color: #0284c7 !important; font-weight: 600; }
[data-testid="stSidebar"] .stRadio label span { color: #1e293b !important; }
[data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"] p { color: #334155 !important; font-weight: 500; }
[data-testid="stSidebar"] .stSelectbox label { color: #1e293b !important; }
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] {
    background: rgba(255,255,255,0.92) !important;
    background-color: rgba(255,255,255,0.92) !important;
    border-color: rgba(14,165,233,0.2) !important;
    border-radius: 8px !important;
    color: #1e293b !important;
}
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] * { color: #1e293b !important; }
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.92) !important;
    background-color: rgba(255,255,255,0.92) !important;
}
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div > div {
    background: transparent !important;
    background-color: transparent !important;
}
[data-testid="stSidebar"] .stSelectbox svg { fill: #0284c7 !important; }
[data-testid="stSidebar"] hr { border-color: rgba(14,165,233,0.1) !important; }
[data-testid="stSidebar"] .stSlider > div > div > div > div {
    background: linear-gradient(90deg, #0ea5e9, #06b6d4) !important;
}
/* ── Main content text overrides for light mode ── */
.main h1, .main h2, .main h3, .main h4 { color: #0c1e2d !important; }
.main .stMarkdown p { color: #1e293b !important; }
.main label { color: #1e293b !important; }
.main .stTabs [data-baseweb="tab-list"] { border-bottom-color: rgba(14,165,233,0.12) !important; }
/* Chart containers for light mode */
.main [data-testid="stPlotlyChart"] {
    background: rgba(255,255,255,0.6);
    border: 1px solid rgba(14,165,233,0.08);
    border-radius: 12px;
    padding: 4px;
    backdrop-filter: blur(8px);
}
/* Dataframe / expander styling */
.main [data-testid="stExpander"] {
    background: rgba(255,255,255,0.7) !important;
    border: 1px solid rgba(14,165,233,0.12) !important;
    border-radius: 10px !important;
    backdrop-filter: blur(6px);
}
.main [data-testid="stExpander"] summary span { color: #0369a1 !important; font-weight: 600; }
/* Download button */
.main .stDownloadButton button {
    background: linear-gradient(135deg, #0284c7, #0d9488) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: transform 0.15s, box-shadow 0.2s !important;
}
.main .stDownloadButton button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(2,132,199,0.3) !important;
}
/* Selectbox dropdown menu */
[data-baseweb="popover"] {
    background: rgba(255,255,255,0.97) !important;
    border: 1px solid rgba(14,165,233,0.12) !important;
    border-radius: 10px !important;
    box-shadow: 0 8px 32px rgba(0,50,100,0.12) !important;
    backdrop-filter: blur(12px) !important;
}
[data-baseweb="popover"] li { color: #1e293b !important; }
[data-baseweb="popover"] li:hover { background: rgba(14,165,233,0.08) !important; }
/* Streamlit info/success/warning/error boxes */
.stAlert {
    background: rgba(255,255,255,0.7) !important;
    border-radius: 10px !important;
    backdrop-filter: blur(6px) !important;
}
.stAlert p { color: #1e293b !important; }
"""
    else:
        light_overrides = ""

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@700;800;900&display=swap');
/* Blurred coral reef photo background */
.stApp::before {{
    content: "";
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background-image: url("data:image/jpeg;base64,{bg_b64}");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    filter: blur(6px) {'brightness(0.55)' if dark else 'brightness(1.15) saturate(0.9)'};
    transform: scale(1.05);
    z-index: -2;
}}
/* Color overlay on top of blurred image */
.stApp::after {{
    content: "";
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: {overlay};
    z-index: -1;
}}
.stApp {{
    {app_bg}
    min-height: 100vh;
    color: {value_color};
    position: relative;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}}
.reef-card {{
    background: {card_bg};
    border: 1px solid {card_border};
    border-radius: 16px;
    padding: 20px 24px 18px;
    transition: border-color 0.3s, box-shadow 0.3s, transform 0.25s;
    backdrop-filter: blur(14px);
    margin-bottom: 2px;
    min-height: 108px;
    {'box-shadow: 0 4px 20px rgba(0,50,100,0.07); border-top: 3px solid rgba(14,165,233,0.12);' if not dark else ''}
}}
.reef-card:hover {{
    border-color: {card_hover_b};
    box-shadow: {card_shadow};
    transform: translateY(-3px);
}}
.card-label {{
    font-size: 0.73rem;
    color: {label_color};
    text-transform: uppercase;
    letter-spacing: 0.09em;
    font-weight: 600;
    margin-bottom: 7px;
}}
.card-value {{
    font-size: 1.9rem;
    font-weight: 700;
    color: {value_color};
    line-height: 1.1;
}}
.card-sub {{
    font-size: 0.75rem;
    color: {sub_color};
    margin-top: 5px;
}}
.card-badge {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.73rem;
    font-weight: 600;
    margin-top: 6px;
}}
.live-dot {{
    display: inline-block;
    width: 9px; height: 9px;
    border-radius: 50%;
    vertical-align: middle;
    margin-right: 6px;
}}
.dot-online  {{ background: #2ecc71; }}
.dot-offline {{ background: #e74c3c; }}
.dot-warning {{ background: #f39c12; }}
.dash-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.6rem;
    font-weight: 900;
    background: {title_grad};
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
    {title_shadow}
    margin-bottom: 0.2rem;
    line-height: 1.15;
}}
.dash-subtitle {{
    color: {subtitle_col};
    font-size: 0.92rem;
    font-weight: 500;
    margin-bottom: 1.5rem;
    letter-spacing: 0.01em;
}}
.alert-box {{
    background: {alert_bg};
    border: 1px solid {alert_border};
    border-radius: 12px;
    padding: 14px 20px;
    font-size: 0.88rem;
    font-weight: 500;
    color: {alert_color};
    margin-bottom: 14px;
    backdrop-filter: blur(8px);
    {'border-left: 4px solid rgba(220,38,38,0.6);' if not dark else ''}
}}
.ok-box {{
    background: {ok_bg};
    border: 1px solid {ok_border};
    border-radius: 12px;
    padding: 14px 20px;
    font-size: 0.88rem;
    font-weight: 500;
    color: {ok_color};
    margin-bottom: 14px;
    backdrop-filter: blur(8px);
    {'border-left: 4px solid rgba(5,150,105,0.5);' if not dark else ''}
}}
.reef-note {{
    color: {note_color};
    font-size: 0.82rem;
    margin-bottom: 14px;
    border-left: 2px solid {note_border};
    padding-left: 10px;
    line-height: 1.55;
}}
.reef-floor {{
    position: fixed;
    bottom: 0; left: 0;
    width: 100%;
    pointer-events: none;
    z-index: 0;
}}
.main .block-container {{
    padding-bottom: {block_pad} !important;
}}
[data-testid="stSidebar"] {{
    background: {sidebar_bg} !important;
    border-right: 1px solid {sidebar_br} !important;
    backdrop-filter: blur(18px);
    {'box-shadow: 4px 0 24px rgba(0,50,100,0.05);' if not dark else ''}
}}
/* Tab styling */
.stTabs [data-baseweb="tab-list"] button {{
    color: {tab_color} !important;
    font-weight: 500;
}}
.stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {{
    color: {tab_active} !important;
    font-weight: 700;
}}
{light_overrides}
</style>
"""

st.markdown(_css(is_dark), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Coral reef floor SVG (static, theme-aware)
# ---------------------------------------------------------------------------
def _reef_svg(dark: bool) -> str:
    wave_fill   = "rgba(0,18,34,0.90)"    if dark else "rgba(235,248,255,0.85)"
    opacity_cor = "0.70"                  if dark else "0.60"
    opacity_swg = "0.55"                  if dark else "0.45"
    return f"""
<div class="reef-floor">
<svg width="100%" height="115" viewBox="0 0 1440 115"
     preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M0,82 Q180,46 360,70 Q540,92 720,56 Q900,22 1080,60 Q1260,94 1440,74 L1440,115 L0,115 Z"
        fill="{wave_fill}"/>
  <g opacity="{opacity_cor}">
    <line x1="148" y1="102" x2="148" y2="72" stroke="#c0392b" stroke-width="3.5" stroke-linecap="round"/>
    <line x1="148" y1="83"  x2="136" y2="70" stroke="#c0392b" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="148" y1="78"  x2="161" y2="66" stroke="#c0392b" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="148" y1="72"  x2="141" y2="62" stroke="#c0392b" stroke-width="2"   stroke-linecap="round"/>
    <circle cx="148" cy="72" r="3"   fill="#e74c3c"/>
    <circle cx="136" cy="70" r="2.5" fill="#e74c3c"/>
    <circle cx="161" cy="66" r="2.5" fill="#e74c3c"/>
    <circle cx="141" cy="62" r="2"   fill="#ff6b6b"/>
  </g>
  <g opacity="{opacity_swg}">
    <path d="M308,108 C306,92 313,84 308,74 C303,64 310,57 308,50"
          stroke="#27ae60" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <path d="M320,110 C318,94 324,86 320,76 C316,66 322,59 320,52"
          stroke="#2ecc71" stroke-width="2"   fill="none" stroke-linecap="round"/>
  </g>
  <g opacity="{opacity_cor}">
    <line x1="520" y1="104" x2="520" y2="68" stroke="#e67e22" stroke-width="3"   stroke-linecap="round"/>
    <line x1="520" y1="86"  x2="506" y2="73" stroke="#e67e22" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="520" y1="81"  x2="534" y2="68" stroke="#e67e22" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="520" y1="68"  x2="511" y2="58" stroke="#e67e22" stroke-width="2"   stroke-linecap="round"/>
    <line x1="520" y1="68"  x2="529" y2="58" stroke="#e67e22" stroke-width="2"   stroke-linecap="round"/>
    <circle cx="520" cy="68" r="3"   fill="#f39c12"/>
    <circle cx="506" cy="73" r="2.5" fill="#f39c12"/>
    <circle cx="534" cy="68" r="2.5" fill="#f39c12"/>
    <circle cx="511" cy="58" r="2"   fill="#f5c842"/>
    <circle cx="529" cy="58" r="2"   fill="#f5c842"/>
  </g>
  <g opacity="{opacity_swg}">
    <path d="M718,110 C716,95 722,87 718,77 C714,67 720,60 718,53"
          stroke="#1abc9c" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  </g>
  <g opacity="{opacity_cor}">
    <line x1="952" y1="102" x2="952" y2="70" stroke="#8e44ad" stroke-width="3"   stroke-linecap="round"/>
    <line x1="952" y1="83"  x2="940" y2="71" stroke="#8e44ad" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="952" y1="78"  x2="965" y2="65" stroke="#8e44ad" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="952" y1="70"  x2="944" y2="60" stroke="#8e44ad" stroke-width="2"   stroke-linecap="round"/>
    <circle cx="952" cy="70" r="3"   fill="#9b59b6"/>
    <circle cx="940" cy="71" r="2.5" fill="#9b59b6"/>
    <circle cx="965" cy="65" r="2.5" fill="#a29bfe"/>
    <circle cx="944" cy="60" r="2"   fill="#a29bfe"/>
  </g>
  <g opacity="{opacity_swg}">
    <path d="M1148,108 C1146,92 1152,84 1148,74 C1144,64 1150,57 1148,50"
          stroke="#27ae60" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <path d="M1160,110 C1158,95 1163,87 1160,78"
          stroke="#2ecc71" stroke-width="2"   fill="none" stroke-linecap="round"/>
  </g>
  <g opacity="{opacity_cor}">
    <line x1="1302" y1="102" x2="1302" y2="73" stroke="#c0392b" stroke-width="3"   stroke-linecap="round"/>
    <line x1="1302" y1="83"  x2="1290" y2="71" stroke="#c0392b" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="1302" y1="78"  x2="1315" y2="66" stroke="#c0392b" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="1302" cy="73" r="3"   fill="#e74c3c"/>
    <circle cx="1290" cy="71" r="2.5" fill="#e74c3c"/>
    <circle cx="1315" cy="66" r="2.5" fill="#ff6b6b"/>
  </g>
</svg>
</div>"""

st.markdown(_reef_svg(is_dark), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Chart theme helpers
# ---------------------------------------------------------------------------
PLOT_TPL   = "plotly_dark" if is_dark else "plotly"
PLOT_BG    = "rgba(6,22,38,0.55)"       if is_dark else "rgba(255, 255, 255, 0.5)"
PAPER_BG   = "rgba(0,0,0,0)"
GRID_COL   = "rgba(126,207,237,0.07)"   if is_dark else "rgba(0, 0, 0, 0.06)"
FONT_COL   = "#9ab8c8"                  if is_dark else "#475569"
SST_COL    = "#e07b5c"                  if is_dark else "#f97316"
PH_COL     = "#5cbde0"                  if is_dark else "#0ea5e9"
HEALTH_COL = "#5ce09e"                  if is_dark else "#10b981"
ACCENT_COL = "#7ecfed"                  if is_dark else "#0284c7"
FORECAST_COL = "#b2bec3"                if is_dark else "#94a3b8"

def _base(fig, height=360):
    fig.update_layout(
        template=PLOT_TPL, height=height,
        paper_bgcolor=PAPER_BG, plot_bgcolor=PLOT_BG,
        margin=dict(t=40, b=30, l=0, r=0),
        font=dict(family="Inter, sans-serif", size=12, color=FONT_COL),
        xaxis=dict(gridcolor=GRID_COL, showline=False),
        yaxis=dict(gridcolor=GRID_COL, showline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)",
                    bordercolor="rgba(126,207,237,0.15)" if is_dark else "rgba(14,165,233,0.12)", borderwidth=1),
        title_font=dict(family="Inter, sans-serif", size=15, color="#9ab8c8" if is_dark else "#0369a1"),
    )
    return fig

def _range_sel():
    return dict(rangeselector=dict(
        buttons=[
            dict(count=7,  label="7d",  step="day", stepmode="backward"),
            dict(count=14, label="14d", step="day", stepmode="backward"),
            dict(count=30, label="30d", step="day", stepmode="backward"),
            dict(step="all", label="All"),
        ],
        bgcolor="rgba(8,28,48,0.85)" if is_dark else "rgba(255, 255, 255, 0.85)",
        activecolor="rgba(126,207,237,0.25)" if is_dark else "rgba(14, 165, 233, 0.15)",
        bordercolor="rgba(126,207,237,0.2)"  if is_dark else "rgba(14, 165, 233, 0.2)",
        font=dict(color=ACCENT_COL, size=11),
    ))

# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------
def api_get(endpoint, params=None):
    r = requests.get(f"{API_URL}{endpoint}", params=params, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    return r.json()

def safe_get(endpoint, params=None):
    try:
        return api_get(endpoint, params)
    except requests.exceptions.RequestException as e:
        st.error(f"API error ({endpoint}): {e}")
    except ValueError as e:
        st.error(f"Bad JSON ({endpoint}): {e}")
    return None

def to_df(data):
    if isinstance(data, list): return pd.DataFrame(data)
    if isinstance(data, dict):
        if "data" in data and isinstance(data["data"], list):
            return pd.DataFrame(data["data"])
        return pd.DataFrame([data])
    return pd.DataFrame()

def find_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
    return None

def parse_dates(df):
    dc = find_col(df, ["date","timestamp","datetime","created_at"])
    if dc:
        df[dc] = pd.to_datetime(df[dc], errors="coerce")
        df = df.sort_values(dc)
    return df

def bool_s(df, col):
    if col not in df.columns: return pd.Series(dtype=bool)
    s = df[col]
    if pd.api.types.is_bool_dtype(s): return s.fillna(False)
    return (s.astype(str).str.strip().str.lower()
              .map({"true":True,"1":True,"yes":True,
                    "false":False,"0":False,"no":False})
              .fillna(False))

def fmt(v, d=2):
    try:
        if v is None or pd.isna(v): return "N/A"
        return f"{float(v):.{d}f}"
    except: return str(v)

def hlabel(score, warn, crit):
    try: s = float(score)
    except: return "Unknown", "#888"
    if s >= warn:  return "Healthy",  "#2ecc71"
    if s >= crit:  return "At Risk",  "#f39c12"
    return              "Critical", "#e74c3c"

def card(label, value, sub=None, badge=None, badge_color=None, dot_cls=None):
    dot  = f'<span class="live-dot {dot_cls}"></span>' if dot_cls else ""
    bdg  = (f'<div><span class="card-badge" style="background:{badge_color}22;'
            f'color:{badge_color};border:1px solid {badge_color}55;">'
            f'{badge}</span></div>') if badge else ""
    sub_ = f'<div class="card-sub">{sub}</div>' if sub else ""
    return (f'<div class="reef-card"><div class="card-label">{dot}{label}</div>'
            f'<div class="card-value">{value}</div>{sub_}{bdg}</div>')

# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
st.markdown('<div class="dash-title">🌊 Coral Watch</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎛️ Controls")

    # Theme toggle
    picked = st.radio("Theme", ["Dark", "Light"],
                      index=0 if is_dark else 1, horizontal=True)
    if picked != st.session_state.theme:
        st.session_state.theme = picked
        st.rerun()

    st.divider()
    days = st.slider("Days to show", 7, 90, 30)
    auto_refresh = st.selectbox("Auto-refresh", ["Off", "30s", "1m", "5m"])
    if _HAS_AUTOREFRESH and auto_refresh != "Off":
        ms = {"30s": 30_000, "1m": 60_000, "5m": 300_000}[auto_refresh]
        st_autorefresh(interval=ms, key="reef_refresh")

    st.divider()
    
    # NEW LOCATION SELECTION
    st.markdown("### 📍 Location")
    sites_r = safe_get("/sites")
    available_sites = ["All Sites"]
    if isinstance(sites_r, list):
        available_sites.extend([s.get("name") for s in sites_r if s.get("name")])
    if "selected_site" not in st.session_state:
        st.session_state.selected_site = "All Sites"
    # Ensure selected site is valid
    if st.session_state.selected_site not in available_sites:
        st.session_state.selected_site = "All Sites"
    
    selected = st.selectbox("Selected Site", available_sites, index=available_sites.index(st.session_state.selected_site))
    if selected != st.session_state.selected_site:
        st.session_state.selected_site = selected
        st.rerun()

    st.divider()
    st.markdown("### ⚡ Alert Thresholds")
    warn_t = st.slider("Warning below", 50, 80, 65,
                       help="Score below this → At Risk")
    crit_t = st.slider("Critical below", 20, 60, 40,
                       help="Score below this → Critical")
    if crit_t >= warn_t:
        st.warning("Critical must be less than Warning.")
        crit_t = warn_t - 5

    st.divider()
    st.caption(f"🔌 API Endpoint:\n{API_URL}")

# ---------------------------------------------------------------------------
# Fetch
# ---------------------------------------------------------------------------
health_r = safe_get("/health")
stats_r  = safe_get("/stats")
latest_r = safe_get("/data/latest")
ts_r     = safe_get("/data/timeseries", {"days": days})
anom_r   = safe_get("/data/anomalies")

full_ts_df = parse_dates(to_df(ts_r))
full_anom_df = parse_dates(to_df(anom_r))
date_c   = find_col(full_ts_df, ["date","timestamp","datetime","created_at"])
sst_c    = find_col(full_ts_df, ["sst","temperature","sea_surface_temp"])
ph_c     = find_col(full_ts_df, ["ph","pH"])
dhw_c    = find_col(full_ts_df, ["dhw"])
health_c = find_col(full_ts_df, ["health_score","reef_health_score","score"])
anom_c   = find_col(full_ts_df, ["anomaly","is_anomaly"])
lat_c    = find_col(full_ts_df, ["latitude","lat"])
lon_c    = find_col(full_ts_df, ["longitude","lon","lng"])
forecast_ph_col = find_col(full_ts_df, ["forecast_ph", "predicted_ph"])
forecast_sst_col = find_col(full_ts_df, ["forecast_sst", "predicted_sst"])
loc_name_col = find_col(full_ts_df, ["location_name", "location"])

sel_site = st.session_state.get("selected_site", "All Sites")

if sel_site != "All Sites" and loc_name_col and not full_ts_df.empty:
    ts_df = full_ts_df[full_ts_df[loc_name_col] == sel_site].copy()
    if not full_anom_df.empty and loc_name_col in full_anom_df.columns:
        anom_df = full_anom_df[full_anom_df[loc_name_col] == sel_site].copy()
    else:
        anom_df = full_anom_df
        
    if not ts_df.empty:
        latest_r = ts_df.iloc[-1].to_dict() if len(ts_df) > 0 else {}
        stats_r = {
            "avg_health_score": float(ts_df[health_c].mean()) if health_c and health_c in ts_df.columns else 0,
            "avg_sst": float(ts_df[sst_c].mean()) if sst_c and sst_c in ts_df.columns else 0,
            "avg_ph": float(ts_df[ph_c].mean()) if ph_c and ph_c in ts_df.columns else 0,
            "anomalies_detected": int(bool_s(ts_df, anom_c).sum()) if anom_c and anom_c in ts_df.columns else 0
        }
    else:
        latest_r = {}
        stats_r = {}
else:
    ts_df = full_ts_df.copy()
    anom_df = full_anom_df.copy()

anom_count = 0
if anom_c and not ts_df.empty:
    anom_count = int(bool_s(ts_df, anom_c).sum())
elif isinstance(stats_r, dict):
    anom_count = int(stats_r.get("anomalies_detected", 0) or 0)

avg_health = (stats_r.get("avg_health_score") if isinstance(stats_r, dict)
              else (ts_df[health_c].mean() if health_c and not ts_df.empty else None))
avg_sst    = (stats_r.get("avg_sst") if isinstance(stats_r, dict)
              else (ts_df[sst_c].mean() if sst_c and not ts_df.empty else None))
avg_ph     = (stats_r.get("avg_ph") if isinstance(stats_r, dict)
              else (ts_df[ph_c].mean() if ph_c and not ts_df.empty else None))

h_label, h_color = hlabel(avg_health, warn_t, crit_t)

# ---------------------------------------------------------------------------
# Top metric cards
# ---------------------------------------------------------------------------
server_ok = isinstance(health_r, dict)
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    dot = "dot-online" if server_ok else "dot-offline"
    st.markdown(card("Backend Status",
                     "Online" if server_ok else "Offline",
                     sub="API reachable" if server_ok else "Check server",
                     dot_cls=dot), unsafe_allow_html=True)
with c2:
    st.markdown(card("Mean SST", f"{fmt(avg_sst)} °C",
                     sub=f"{days}-day window"), unsafe_allow_html=True)
with c3:
    ph_ok = avg_ph is not None and float(avg_ph) >= 8.1
    st.markdown(card("Mean pH", fmt(avg_ph, 3),
                     sub="Within safe range" if ph_ok else "Below 8.1 — acidifying"),
                unsafe_allow_html=True)
with c4:
    st.markdown(card("Avg Health Score", f"{fmt(avg_health, 1)} / 100",
                     badge=h_label, badge_color=h_color), unsafe_allow_html=True)
with c5:
    ac = "#e74c3c" if anom_count > 0 else "#2ecc71"
    st.markdown(card("Bleaching Events", str(anom_count),
                     sub="stress events flagged" if anom_count > 0 else "clear",
                     badge="⚠ Active" if anom_count > 0 else "✓ Clear",
                     badge_color=ac), unsafe_allow_html=True)

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tabs = st.tabs(["Live Status", "Temp & pH", "Reef Health",
                "Bleaching Events", "Predictions", "Site Map", "Raw Data", "About"])

# ── Live Status ──────────────────────────────────────────────────────────────
with tabs[0]:
    if isinstance(latest_r, dict) and latest_r:
        l_sst    = latest_r.get("sst")
        l_ph     = latest_r.get("ph")
        l_dhw    = latest_r.get("dhw")
        l_health = latest_r.get("health_score")
        l_anom   = latest_r.get("anomaly")
        l_date   = latest_r.get("date") or "N/A"
        is_anom  = str(l_anom).lower() in ["true","1","yes"]
        lh_lbl, lh_col = hlabel(l_health, warn_t, crit_t)

        a, b, c, d = st.columns(4)
        with a: st.markdown(card("Sea Surface Temp", f"{fmt(l_sst)} °C",
                                 sub=f"as of {l_date}"), unsafe_allow_html=True)
        with b:
            ph_ok = l_ph is not None and float(l_ph) >= 8.1
            st.markdown(card("Ocean pH", fmt(l_ph, 2), sub="safe ≥ 8.1",
                             badge="OK" if ph_ok else "Low",
                             badge_color="#2ecc71" if ph_ok else "#e74c3c"),
                        unsafe_allow_html=True)
        with c: st.markdown(card("Degree Heating Wks", fmt(l_dhw, 2),
                                 sub="watch >4 · alert >8"),
                             unsafe_allow_html=True)
        with d: st.markdown(card("Health Score", f"{fmt(l_health, 1)} / 100",
                                 badge=lh_lbl, badge_color=lh_col),
                             unsafe_allow_html=True)

        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        if is_anom:
            st.markdown(
                '<div class="alert-box">⚠ Latest reading flagged as a bleaching stress event — '
                'DHW and/or SST anomaly exceeded the watch threshold.</div>',
                unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="ok-box">✓ Latest reading ({l_date}) is within normal bounds.</div>',
                unsafe_allow_html=True)
    else:
        st.info("Waiting for data from the API.")

    if not ts_df.empty and date_c and health_c:
        st.markdown(f"#### Health score — last {days} days")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=ts_df[date_c], y=ts_df[health_c],
            fill="tozeroy",
            fillcolor=f"{'rgba(126,207,237,0.08)' if is_dark else 'rgba(14, 165, 233, 0.15)'}",
            line=dict(color=ACCENT_COL, width=2),
            mode="lines",
            name="Health Score",
            showlegend=False,
            hovertemplate="<b>%{x|%b %d}</b><br>Health: %{y:.1f}<extra></extra>",
        ))
        fig.add_hline(y=warn_t, line_dash="dot", line_color="#f39c12",
                      annotation_text=f"Warning ({warn_t})",
                      annotation_font=dict(color="#f39c12", size=11))
        fig.add_hline(y=crit_t, line_dash="dot", line_color="#e74c3c",
                      annotation_text=f"Critical ({crit_t})",
                      annotation_font=dict(color="#e74c3c", size=11))
        fig.add_hrect(y0=0,      y1=crit_t, fillcolor="#e74c3c", opacity=0.04, line_width=0)
        fig.add_hrect(y0=crit_t, y1=warn_t, fillcolor="#f39c12", opacity=0.03, line_width=0)
        fig.update_layout(xaxis_title=None, yaxis_title="Score (0–100)",
                          yaxis=dict(range=[0,105]),
                          xaxis=dict(**_range_sel(), gridcolor=GRID_COL))
        _base(fig, 340)
        st.plotly_chart(fig, use_container_width=True)

# ── Temp & pH ─────────────────────────────────────────────────────────────
with tabs[1]:
    st.markdown(
        '<div class="reef-note">SST from NOAA CoralTemp 5km daily composites. '
        'pH from in-situ sensors where available. DHW accumulates when SST '
        'stays above the maximum monthly mean — the primary bleaching driver.</div>',
        unsafe_allow_html=True)

    if ts_df.empty or not date_c:
        st.info("No timeseries data available.")
    else:
        r1c1, r1c2 = st.columns(2)
        r2c1, r2c2 = st.columns(2)

        with r1c1:
            if sst_c:
                fig = px.line(ts_df, x=date_c, y=sst_c,
                              title="Sea Surface Temperature (°C)",
                              color_discrete_sequence=[SST_COL])
                fig.update_traces(line_width=2, mode="lines+markers", marker_size=4,
                                  hovertemplate="<b>%{x|%b %d}</b><br>SST: %{y:.2f}°C<extra></extra>")
                fig.update_xaxes(**_range_sel())
                _base(fig, 330)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("SST not in API response.")

        with r1c2:
            if ph_c:
                fig = px.line(ts_df, x=date_c, y=ph_c,
                              title="Ocean pH",
                              color_discrete_sequence=[PH_COL])
                fig.update_traces(line_width=2,
                                  hovertemplate="<b>%{x|%b %d}</b><br>pH: %{y:.3f}<extra></extra>")
                fig.add_hline(y=8.1, line_dash="dot", line_color="#f39c12",
                              annotation_text="Safe lower limit (8.1)",
                              annotation_position="bottom right",
                              annotation_font=dict(color="#f39c12", size=11))
                fig.add_hrect(y0=0, y1=8.1, fillcolor="#e74c3c", opacity=0.04, line_width=0)
                fig.update_xaxes(**_range_sel())
                _base(fig, 330)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("pH not in API response.")

        with r2c1:
            if dhw_c:
                fig = px.bar(ts_df, x=date_c, y=dhw_c,
                             title="Degree Heating Weeks (DHW)",
                             color=dhw_c,
                             color_continuous_scale=["#2ecc71","#f39c12","#e74c3c"],
                             range_color=[0,12])
                fig.update_traces(
                    hovertemplate="<b>%{x|%b %d}</b><br>DHW: %{y:.2f}°C-wks<extra></extra>")
                fig.add_hline(y=4, line_dash="dot", line_color="#f39c12",
                              annotation_text="Watch (4)",
                              annotation_font=dict(color="#f39c12", size=11))
                fig.add_hline(y=8, line_dash="dot", line_color="#e74c3c",
                              annotation_text="Alert (8)",
                              annotation_font=dict(color="#e74c3c", size=11))
                _base(fig, 350)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("DHW not in API response.")

        with r2c2:
            if sst_c and ph_c:
                fig = px.scatter(ts_df, x=sst_c, y=ph_c,
                                 title="SST vs pH",
                                 color=health_c if health_c else None,
                                 color_continuous_scale=["#e74c3c","#f39c12","#2ecc71"],
                                 labels={sst_c:"SST (°C)", ph_c:"pH"})
                fig.update_traces(marker_size=7,
                                  marker_line_width=0.5,
                                  marker_line_color="rgba(255,255,255,0.2)",
                                  hovertemplate="SST: %{x:.2f}°C<br>pH: %{y:.3f}<extra></extra>")
                fig.add_hline(y=8.1, line_dash="dot", line_color="#f39c12", opacity=0.5)
                _base(fig, 350)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Need both SST and pH for correlation plot.")

# ── Reef Health ──────────────────────────────────────────────────────────────
with tabs[2]:
    st.markdown(
        f'<div class="reef-note">Health score = reef baseline − (SST × 1.5 + DHW × 5). '
        f'Thresholds adjustable in sidebar — currently Warning &lt; {warn_t}, '
        f'Critical &lt; {crit_t}.</div>',
        unsafe_allow_html=True)

    if ts_df.empty or not health_c:
        st.info("No health score data available.")
    else:
        h1, h2 = st.columns(2)
        with h1:
            fig = px.histogram(ts_df, x=health_c, nbins=20,
                               title="Health Score Distribution",
                               color_discrete_sequence=[HEALTH_COL])
            fig.update_traces(marker_line_width=0.5,
                              marker_line_color="rgba(0,0,0,0.3)")
            fig.add_vline(x=warn_t, line_dash="dot", line_color="#f39c12",
                          annotation_text=f"Warning ({warn_t})",
                          annotation_font=dict(color="#f39c12", size=11))
            fig.add_vline(x=crit_t, line_dash="dot", line_color="#e74c3c",
                          annotation_text=f"Critical ({crit_t})",
                          annotation_font=dict(color="#e74c3c", size=11))
            fig.update_layout(xaxis_title="Health Score", yaxis_title="# Readings")
            _base(fig, 360)
            st.plotly_chart(fig, use_container_width=True)

        with h2:
            if anom_c:
                a_s = bool_s(ts_df, anom_c)
                cdf = pd.DataFrame({
                    "Status": ["Normal","Stress Event"],
                    "Count":  [int((~a_s).sum()), int(a_s.sum())],
                })
                fig = px.pie(cdf, values="Count", names="Status",
                             title="Reading Classification", hole=0.42,
                             color="Status",
                             color_discrete_map={"Normal": HEALTH_COL,
                                                 "Stress Event": SST_COL})
                fig.update_traces(textfont_size=13,
                                  hovertemplate="%{label}: %{value} readings<extra></extra>")
                _base(fig, 360)
                st.plotly_chart(fig, use_container_width=True)

        if date_c:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts_df[date_c], y=ts_df[health_c],
                mode="lines+markers",
                line=dict(color=f"{'rgba(92,224,158,0.5)' if is_dark else 'rgba(16, 185, 129, 0.5)'}", width=1.5),
                marker=dict(size=6, color=ts_df[health_c],
                            colorscale=["#e74c3c","#f39c12","#2ecc71"],
                            cmin=0, cmax=100, showscale=False),
                hovertemplate="<b>%{x|%b %d}</b><br>Health: %{y:.1f}<extra></extra>",
            ))
            fig.add_hrect(y0=0,      y1=crit_t, fillcolor="#e74c3c", opacity=0.05, line_width=0)
            fig.add_hrect(y0=crit_t, y1=warn_t, fillcolor="#f39c12", opacity=0.04, line_width=0)
            fig.update_layout(title="Score Over Time (dots coloured by value)",
                              xaxis_title=None, yaxis_title="Health Score")
            fig.update_xaxes(**_range_sel())
            _base(fig, 300)
            st.plotly_chart(fig, use_container_width=True)

# ── Bleaching Events ──────────────────────────────────────────────────────────
with tabs[3]:
    if anom_df.empty:
        st.success("No anomalies returned by the API for this period.")
    else:
        a_date   = find_col(anom_df, ["date","timestamp","datetime"])
        a_health = find_col(anom_df, ["health_score","reef_health_score"])
        a_flag   = find_col(anom_df, ["anomaly","is_anomaly"])

        anom_only = anom_df[bool_s(anom_df, a_flag)] if a_flag else anom_df
        if anom_only.empty: anom_only = anom_df

        st.markdown(
            f'<div class="alert-box">⚠ {len(anom_only)} bleaching stress event(s) on record '
            f'— SST anomaly flagged by IsolationForest.</div>',
            unsafe_allow_html=True)

        if a_date and a_health and a_date in anom_only.columns:
            sizes = [max(5, 20 - v) for v in anom_only[a_health].fillna(50)]
            fig = px.scatter(anom_only, x=a_date, y=a_health,
                             color=a_health, size=sizes,
                             color_continuous_scale=["#e74c3c","#f39c12","#2ecc71"],
                             range_color=[0,100],
                             title="Health Score at Time of Each Event",
                             hover_data=anom_only.columns,
                             labels={a_health:"Health Score"})
            fig.update_traces(
                hovertemplate="<b>%{x|%b %d}</b><br>Health: %{y:.1f}<extra></extra>")
            _base(fig, 380)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("##### Event records")
        st.dataframe(anom_only, use_container_width=True)
        st.download_button("Download events CSV", anom_only.to_csv(index=False),
                           file_name="bleaching_events.csv", mime="text/csv")


# ── Predictions ─────────────────────────────────────────────────────────────────
with tabs[4]:
    st.markdown(
        '<div class="reef-note">Comparing historical neural network forecasts against actual recorded values. '
        'Helps track predictive accuracy.</div>',
        unsafe_allow_html=True)

    has_prediction = any([forecast_ph_col, forecast_sst_col])

    if not ts_df.empty and date_c and has_prediction:
        pred_col1, pred_col2 = st.columns(2)

        with pred_col1:
            if forecast_ph_col and ph_c:
                fig_pred_ph = go.Figure()
                fig_pred_ph.add_trace(
                    go.Scatter(x=ts_df[date_c], y=ts_df[ph_c], mode="lines+markers", name="Actual pH", marker=dict(color=PH_COL))
                )
                fig_pred_ph.add_trace(
                    go.Scatter(x=ts_df[date_c], y=ts_df[forecast_ph_col], mode="lines+markers", name="Forecast pH", line=dict(dash="dash", color=FORECAST_COL))
                )
                fig_pred_ph.update_layout(title="Actual vs Forecast pH")
                _base(fig_pred_ph, 400)
                st.plotly_chart(fig_pred_ph, use_container_width=True)
            elif forecast_ph_col:
                fig_only_pred_ph = px.line(ts_df, x=date_c, y=forecast_ph_col, title="Forecast pH", markers=True)
                _base(fig_only_pred_ph, 400)
                st.plotly_chart(fig_only_pred_ph, use_container_width=True)
            else:
                st.info("pH forecast not available.")

        with pred_col2:
            if forecast_sst_col and sst_c:
                fig_pred_sst = go.Figure()
                fig_pred_sst.add_trace(
                    go.Scatter(x=ts_df[date_c], y=ts_df[sst_c], mode="lines+markers", name="Actual SST", marker=dict(color=SST_COL))
                )
                fig_pred_sst.add_trace(
                    go.Scatter(x=ts_df[date_c], y=ts_df[forecast_sst_col], mode="lines+markers", name="Forecast SST", line=dict(dash="dash", color=FORECAST_COL))
                )
                fig_pred_sst.update_layout(title="Actual vs Forecast SST")
                _base(fig_pred_sst, 400)
                st.plotly_chart(fig_pred_sst, use_container_width=True)
            elif forecast_sst_col:
                fig_only_pred_sst = px.line(ts_df, x=date_c, y=forecast_sst_col, title="Forecast SST", markers=True)
                _base(fig_only_pred_sst, 400)
                st.plotly_chart(fig_only_pred_sst, use_container_width=True)
            else:
                st.info("SST forecast not available.")
    else:
        st.info(
            "Prediction fields are not currently available from the API response. "
        )

    if isinstance(latest_r, dict):
        st.markdown("### Latest Prediction Summary")
        c1, c2 = st.columns(2)
        with c1:
            latest_forecast_ph = latest_r.get("forecast_ph", latest_r.get("predicted_ph"))
            st.markdown(card("Latest Forecast pH", fmt(latest_forecast_ph, 2), sub="Predicted value"), unsafe_allow_html=True)
        with c2:
            latest_forecast_sst = latest_r.get("forecast_sst", latest_r.get("predicted_sst"))
            st.markdown(card("Latest Forecast SST", fmt(latest_forecast_sst, 2), sub="Predicted value"), unsafe_allow_html=True)


# ── Site Map ──────────────────────────────────────────────────────────────────
with tabs[5]:
    st.markdown(
        '<div class="reef-note">Each point is a US reef monitoring site. '
        'Color = health score (green → healthy, red → critical). '
        'Bubble size = stress level (larger = more stressed). '
        'Choose a map style below for the best view.</div>',
        unsafe_allow_html=True)

    if ts_df.empty:
        st.info("No data available.")
    elif not lat_c or not lon_c:
        st.info("Lat/lon not returned by the API.")
    else:
        map_df = full_ts_df.dropna(subset=[lat_c, lon_c]).copy()

        # --- Map style selector ---
        MAP_STYLES = {
            "🛰️ Satellite":       "white-bg",      # ESRI satellite tiles
            "🌊 Ocean Blue":       "white-bg",      # ESRI Ocean basemap
            "🗺️ Street Map":      "open-street-map",
            "⬛ Dark":             "carto-darkmatter",
            "⬜ Light":            "carto-positron",
        }
        style_pick = st.selectbox("Map Style", list(MAP_STYLES.keys()),
                                  index=0, key="map_style_pick")
        mapbox_style = MAP_STYLES[style_pick]

        # Custom tile layers for satellite / ocean
        tile_layers = []
        if style_pick == "🛰️ Satellite":
            tile_layers = [dict(
                below="traces",
                sourcetype="raster",
                sourceattribution="Esri, Maxar, Earthstar Geographics",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/"
                        "World_Imagery/MapServer/tile/{z}/{y}/{x}"],
            )]
        elif style_pick == "🌊 Ocean Blue":
            tile_layers = [dict(
                below="traces",
                sourcetype="raster",
                sourceattribution="Esri Ocean Basemap",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/"
                        "Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}"],
            )]

        # --- Build map figure ---
        loc_name_c = find_col(map_df, ["location_name"])
        hover_cols = [c for c in map_df.columns if c not in ("_stress",)]

        if health_c and health_c in map_df.columns:
            map_df["_stress"] = (100 - map_df[health_c].clip(0, 100)).clip(2)
            fig = px.scatter_mapbox(
                map_df, lat=lat_c, lon=lon_c,
                color=health_c, size="_stress", size_max=22,
                color_continuous_scale=["#e74c3c", "#f39c12", "#2ecc71"],
                range_color=[0, 100],
                hover_name=loc_name_c if loc_name_c else None,
                hover_data={c: True for c in hover_cols if c != "_stress" and c != loc_name_c},
                zoom=3, height=600, title="Reef Health by Location")
        else:
            fig = px.scatter_mapbox(map_df, lat=lat_c, lon=lon_c,
                                    hover_data=hover_cols, zoom=3, height=600)

        # Improve marker visibility
        fig.update_traces(
            marker=dict(
                opacity=0.88,
                sizemin=5,
            ),
        )

        layout_opts = dict(
            mapbox_style=mapbox_style,
            mapbox_layers=tile_layers if tile_layers else [],
            mapbox_center=dict(lat=24.5, lon=-80.0),  # Center on Florida/Caribbean
            mapbox_zoom=3,
            paper_bgcolor=PAPER_BG,
            template=PLOT_TPL,
            margin=dict(t=40, b=10, l=0, r=0),
            coloraxis_colorbar=dict(
                title=dict(text="Health Score", font=dict(color=FONT_COL, size=12)),
                tickfont=dict(color=FONT_COL),
                len=0.6,
                thickness=15,
                bgcolor="rgba(0,0,0,0.3)" if is_dark else "rgba(255,255,255,0.5)",
            ),
        )
        fig.update_layout(**layout_opts)
        
        selection = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points", key="reef_map")
        if selection and "selection" in selection and "points" in selection["selection"] and len(selection["selection"]["points"]) > 0:
            selected_point = selection["selection"]["points"][0]
            if "pointIndex" in selected_point:
                pt_idx = selected_point["pointIndex"]
                if pt_idx < len(map_df) and loc_name_c:
                    clicked_site = map_df.iloc[pt_idx][loc_name_c]
                    if clicked_site and clicked_site != st.session_state.get("selected_site"):
                        st.session_state.selected_site = str(clicked_site)
                        st.rerun()

# ── Raw Data ──────────────────────────────────────────────────────────────────
with tabs[6]:
    st.caption("Raw API responses — for debugging and data export.")
    with st.expander("Health check"):   st.json(health_r or {})
    with st.expander("Stats"):          st.json(stats_r  or {})
    with st.expander("Latest reading"): st.json(latest_r or {})
    with st.expander(f"Timeseries ({len(ts_df)} rows)"):
        st.dataframe(ts_df, use_container_width=True)
        if not ts_df.empty:
            st.download_button("Download CSV", ts_df.to_csv(index=False),
                               file_name="timeseries.csv", mime="text/csv")
    with st.expander(f"Anomaly records ({len(anom_df)} rows)"):
        st.dataframe(anom_df, use_container_width=True)

# ── About ──────────────────────────────────────────────────────────────────
with tabs[7]:
    st.markdown("### 🌊 About Coral Watch")
    st.markdown("Coral Watch is a highly responsive, **live-feed dashboard** engineered to monitor and predict the health of major US coral reefs. By aggregating live oceanographic telemetry and employing predictive machine learning, the system alerts researchers to active bleaching stress events in real-time.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
"""<div class="reef-card" style="margin-bottom: 20px;">
<div class="card-label" style="color: #0ea5e9; font-size: 0.9rem; margin-bottom: 12px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700;">🛰️ Live Data Feeds</div>
<div style="font-size: 0.9rem; line-height: 1.6; color: inherit;">
<p style="margin-top: 0;">Continuous telemetry is aggregated from major scientific sources:</p>
<ul style="padding-left: 20px; margin-bottom: 0;">
<li style="margin-bottom: 8px;"><b>NOAA CoralTemp</b>: Operational 5km daily composite satellite telemetry for Sea Surface Temperature (SST).</li>
<li style="margin-bottom: 8px;"><b>In-Situ Sensors</b>: Real-time Ocean pH monitoring.</li>
<li><b>Allen Coral Atlas</b>: Benthic maps and precise reef footprints.</li>
</ul></div></div>""", unsafe_allow_html=True)
        
        st.markdown(
"""<div class="reef-card">
<div class="card-label" style="color: #8b5cf6; font-size: 0.9rem; margin-bottom: 12px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700;">🧠 Machine Learning (ML)</div>
<div style="font-size: 0.9rem; line-height: 1.6; color: inherit;">
<p style="margin-top: 0;">Dynamic ecosystem predictions via our ML pipeline:</p>
<ul style="padding-left: 20px; margin-bottom: 0;">
<li style="margin-bottom: 8px;"><b>LSTM Forecasting</b>: 7-layer Long Short-Term Memory neural networks perform timeseries regression to project 7-day future SST and pH trends.</li>
<li><b>Anomaly Detection</b>: Pre-trained Isolation Forest algorithms identify subtle sub-surface bleaching stress events, strictly adhering to NOAA alert thresholds (DHW > 8).</li>
</ul></div></div>""", unsafe_allow_html=True)

    with col2:
        st.markdown(
f"""<div class="reef-card" style="margin-bottom: 20px;">
<div class="card-label" style="color: #f59e0b; font-size: 0.9rem; margin-bottom: 12px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700;">⚙️ System Components & APIs</div>
<div style="font-size: 0.9rem; line-height: 1.6; color: inherit;">
<p style="margin-top: 0;">Operating on a robust, asynchronous tech stack:</p>
<ul style="padding-left: 20px; margin-bottom: 0;">
<li style="margin-bottom: 8px;"><b>Backend API</b>: A dedicated FastAPI server fetching, formatting, and serving live ocean metrics securely at <a style="color: #7ecfed;">{API_URL}</a>.</li>
<li><b>Frontend Dashboard</b>: This Streamlit interface utilizes auto-refresh caching loops and Plotly for seamless geospatial and timeseries visualization.</li>
</ul></div></div>""", unsafe_allow_html=True)

        st.markdown(
"""<div class="reef-card">
<div class="card-label" style="color: #22c55e; font-size: 0.9rem; margin-bottom: 12px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700;">📊 Health Index Logic</div>
<div style="font-size: 0.9rem; line-height: 1.6; color: inherit;">
<p style="margin-top: 0; margin-bottom: 12px;">A responsive 100-point composite reef viability score algorithmically computed per location using real-time data penalization:</p>
<div style="background: rgba(0,0,0,0.15); padding: 14px; border-radius: 8px; font-family: Consolas, monospace; font-size: 0.85rem; border: 1px solid rgba(126,207,237,0.15);">
Score = 100<br>
&nbsp;&nbsp;− (Max(0, SST - 27) * 6.0)<br>
&nbsp;&nbsp;− (DHW * 5.0)<br>
&nbsp;&nbsp;− (Max(0, 8.1 - pH) * 30.0)
</div></div></div>""", unsafe_allow_html=True)

