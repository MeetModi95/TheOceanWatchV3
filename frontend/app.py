import streamlit as st
<<<<<<< Updated upstream
=======
import pandas as pd
>>>>>>> Stashed changes
import requests

import plotly.express as px
import plotly.graph_objects as go
from typing import Any, Dict, List, Optional

st.set_page_config(
    page_title="AI Ocean Data Site",
    page_icon="🌊",
    layout="wide",
)

API_URL = "http://localhost:8000"
REQUEST_TIMEOUT = 10


<<<<<<< Updated upstream
IS_DARK = st.session_state.theme 


"dark"
=======
# ----------------------------
# API HELPERS
# ----------------------------
def api_get(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
    url = f"{API_URL}{endpoint}"
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()
>>>>>>> Stashed changes


def safe_api_get(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
    try:
        return api_get(endpoint, params=params)
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed for {endpoint}: {e}")
        return None
    except ValueError as e:
        st.error(f"Invalid JSON response from {endpoint}: {e}")
        return None


# ----------------------------
# DATA NORMALIZATION HELPERS
# ----------------------------
def to_dataframe(data: Any) -> pd.DataFrame:
    if isinstance(data, list):
        return pd.DataFrame(data)
    if isinstance(data, dict):
        if "data" in data and isinstance(data["data"], list):
            return pd.DataFrame(data["data"])
        return pd.DataFrame([data])
    return pd.DataFrame()


def find_first_existing(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    for col in candidates:
        if col in df.columns:
            return col
    return None


def parse_dates_if_present(df: pd.DataFrame) -> pd.DataFrame:
    date_col = find_first_existing(df, ["date", "timestamp", "datetime", "created_at"])
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.sort_values(by=date_col)
    return df


def bool_series(df: pd.DataFrame, col_name: str) -> pd.Series:
    if col_name not in df.columns:
        return pd.Series(dtype=bool)

    col = df[col_name]

    if pd.api.types.is_bool_dtype(col):
        return col.fillna(False)

    normalized = (
        col.astype(str)
        .str.strip()
        .str.lower()
        .map(
            {
                "true": True,
                "1": True,
                "yes": True,
                "y": True,
                "false": False,
                "0": False,
                "no": False,
                "n": False,
            }
        )
    )

    return normalized.fillna(False)


def safe_metric_value(value: Any, decimals: int = 2) -> str:
    try:
        if value is None or pd.isna(value):
            return "N/A"
        return f"{float(value):.{decimals}f}"
    except Exception:
        return str(value)


# ----------------------------
# UI STYLING
# ----------------------------
st.markdown(
    """
    <style>
    /* ===== IMPORT GOOGLE FONT ===== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* ===== GLOBAL ===== */
    .stApp {
        background: linear-gradient(160deg, #070d1a 0%, #0c1929 40%, #0e2240 100%);
        font-family: 'Inter', sans-serif;
    }

    /* Force all text to be highly readable */
    .stApp, .stApp p, .stApp span, .stApp label, .stApp div {
        color: #e8ecf1 !important;
    }

    /* ===== HEADINGS ===== */
    .main-title {
        font-size: 2.6rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
        background: linear-gradient(135deg, #00d4ff, #00ffd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .subtitle {
        color: #b0c4d8 !important;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
        font-weight: 400;
    }

    h1, h2, h3, .stSubheader, [data-testid="stSubheader"] {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* ===== METRIC CARDS ===== */
    [data-testid="stMetric"] {
        background: rgba(13, 25, 50, 0.7);
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 14px;
        padding: 16px 20px;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        border-color: rgba(0, 212, 255, 0.5);
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.12);
        transform: translateY(-2px);
    }
    [data-testid="stMetricLabel"] {
        color: #7eb8d8 !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricDelta"] {
        color: #00ffd5 !important;
    }

    /* ===== CUSTOM CARD ===== */
    .card {
        background: rgba(16, 30, 56, 0.65);
        border: 1px solid rgba(0, 212, 255, 0.15);
        border-radius: 16px;
        padding: 22px;
        margin-bottom: 16px;
        backdrop-filter: blur(8px);
    }

    /* ===== TABS ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(10, 20, 40, 0.6);
        border-radius: 12px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8fa8c8 !important;
        font-weight: 600 !important;
        border-radius: 8px;
        padding: 8px 18px;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff !important;
        background: rgba(0, 212, 255, 0.08);
    }
    .stTabs [aria-selected="true"] {
        color: #00d4ff !important;
        background: rgba(0, 212, 255, 0.12) !important;
        border-bottom: 2px solid #00d4ff !important;
    }

    /* ===== SIDEBAR ===== */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1628 0%, #0d1f35 100%) !important;
        border-right: 1px solid rgba(0, 212, 255, 0.15);
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #00d4ff !important;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #c0d4e8 !important;
    }

    /* ===== SUCCESS / WARNING / ERROR ALERTS ===== */
    .stAlert {
        border-radius: 10px !important;
        font-weight: 500 !important;
    }
    [data-testid="stAlert"] p {
        font-size: 0.95rem !important;
    }

    /* ===== DATAFRAME ===== */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }

    /* ===== EXPANDER ===== */
    .streamlit-expanderHeader {
        color: #c0d8f0 !important;
        font-weight: 600 !important;
        background: rgba(13, 25, 50, 0.5);
        border-radius: 10px;
    }

    /* ===== SLIDER / SELECT ===== */
    .stSlider > div > div > div > div {
        background-color: #00d4ff !important;
    }

    /* ===== DIVIDER ===== */
    hr {
        border-color: rgba(0, 212, 255, 0.15) !important;
    }

    /* ===== CAPTION ===== */
    .stCaption, caption, small {
        color: #6b8aaa !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">🌊 AI Ocean Data Site</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Real-time coral reef health monitoring using live API data, anomaly detection, and predictions</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Settings")
    days = st.slider("Days to display", min_value=7, max_value=90, value=30, step=1)
    auto_refresh = st.selectbox("Refresh interval", ["Manual", "30s", "1m", "5m"], index=0)
    st.caption(f"Backend API: {API_URL}")


# ----------------------------
# LOAD LIVE DATA
# ----------------------------
health_resp = safe_api_get("/health")
stats_resp = safe_api_get("/stats")
latest_resp = safe_api_get("/data/latest")
timeseries_resp = safe_api_get("/data/timeseries", params={"days": days})
anomalies_resp = safe_api_get("/data/anomalies")

timeseries_df = parse_dates_if_present(to_dataframe(timeseries_resp))
anomalies_df = parse_dates_if_present(to_dataframe(anomalies_resp))

# Identify common columns defensively
date_col = find_first_existing(timeseries_df, ["date", "timestamp", "datetime", "created_at"])
sst_col = find_first_existing(timeseries_df, ["sst", "temperature", "sea_surface_temp"])
ph_col = find_first_existing(timeseries_df, ["ph", "pH"])
dhw_col = find_first_existing(timeseries_df, ["dhw"])
health_col = find_first_existing(timeseries_df, ["health_score", "reef_health_score", "score"])
anomaly_col = find_first_existing(timeseries_df, ["anomaly", "is_anomaly"])
forecast_ph_col = find_first_existing(timeseries_df, ["forecast_ph", "predicted_ph"])
forecast_sst_col = find_first_existing(timeseries_df, ["forecast_sst", "predicted_sst"])
lat_col = find_first_existing(timeseries_df, ["latitude", "lat"])
lon_col = find_first_existing(timeseries_df, ["longitude", "lon", "lng"])

anomaly_count = 0
if anomaly_col and not timeseries_df.empty:
    anomaly_count = int(bool_series(timeseries_df, anomaly_col).sum())
elif isinstance(stats_resp, dict):
    anomaly_count = int(stats_resp.get("anomalies_detected", 0) or 0)

# ----------------------------
# TOP STATUS ROW
# ----------------------------
col_a, col_b, col_c, col_d = st.columns(4)

with col_a:
    server_status = "Online" if isinstance(health_resp, dict) else "Offline"
    st.metric("Backend Status", server_status)

with col_b:
    avg_sst = None
    if isinstance(stats_resp, dict):
        avg_sst = stats_resp.get("avg_sst")
    elif sst_col and not timeseries_df.empty:
        avg_sst = timeseries_df[sst_col].mean()
    st.metric("Avg SST (°C)", safe_metric_value(avg_sst, 2))

with col_c:
    avg_ph = None
    if isinstance(stats_resp, dict):
        avg_ph = stats_resp.get("avg_ph")
    elif ph_col and not timeseries_df.empty:
        avg_ph = timeseries_df[ph_col].mean()
    st.metric("Avg pH", safe_metric_value(avg_ph, 2))

with col_d:
    avg_health = None
    if isinstance(stats_resp, dict):
        avg_health = stats_resp.get("avg_health_score")
    elif health_col and not timeseries_df.empty:
        avg_health = timeseries_df[health_col].mean()
    st.metric("Avg Health Score", safe_metric_value(avg_health, 1))

col_e, col_f = st.columns(2)
with col_e:
    st.metric("Anomalies Detected", anomaly_count)

with col_f:
    latest_date = "N/A"
    if isinstance(latest_resp, dict):
        latest_date = latest_resp.get("date") or latest_resp.get("timestamp") or "N/A"
    st.metric("Latest Observation", str(latest_date))


tabs = st.tabs(
    [
        "Overview",
        "Live Trends",
        "Predictions",
        "Anomalies",
        "Map View",
        "Raw Data",
    ]
)

# ----------------------------
# TAB 1: OVERVIEW
# ----------------------------
with tabs[0]:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Current Reef Condition")

    latest_df = to_dataframe(latest_resp)
    if isinstance(latest_resp, dict) and latest_resp:
        c1, c2, c3, c4 = st.columns(4)

        latest_sst = latest_resp.get("sst", latest_resp.get("temperature"))
        latest_ph = latest_resp.get("ph")
        latest_health = latest_resp.get("health_score", latest_resp.get("reef_health_score"))
        latest_anomaly = latest_resp.get("anomaly", latest_resp.get("is_anomaly"))

        with c1:
            st.metric("Latest SST (°C)", safe_metric_value(latest_sst, 2))
        with c2:
            st.metric("Latest pH", safe_metric_value(latest_ph, 2))
        with c3:
            st.metric("Latest Health Score", safe_metric_value(latest_health, 1))
        with c4:
            anomaly_text = "Yes" if str(latest_anomaly).lower() in ["true", "1", "yes"] else "No"
            st.metric("Current Anomaly", anomaly_text)

        if latest_anomaly in [True, "true", "True", 1, "1", "yes", "Yes"]:
            st.warning("⚠️ Latest record is flagged as an anomaly.")
        else:
            st.success("✅ Latest record appears normal.")
    else:
        st.info("No latest live data available.")

    st.markdown("</div>", unsafe_allow_html=True)

    if not timeseries_df.empty and date_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Health Trend Snapshot")

        if health_col:
            fig = px.line(
                timeseries_df,
                x=date_col,
                y=health_col,
                title="Reef Health Score Over Time",
                markers=True,
            )
            fig.update_layout(template="plotly_dark", height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Health score column not available in timeseries response.")
        st.markdown("</div>", unsafe_allow_html=True)


# ----------------------------
# TAB 2: LIVE TRENDS
# ----------------------------
with tabs[1]:
    if timeseries_df.empty or not date_col:
        st.info("No live timeseries data available.")
    else:
        row1_col1, row1_col2 = st.columns(2)
        row2_col1, row2_col2 = st.columns(2)

        with row1_col1:
            if sst_col:
                fig_sst = px.line(
                    timeseries_df,
                    x=date_col,
                    y=sst_col,
                    title="Sea Surface Temperature",
                    markers=True,
                )
                fig_sst.update_layout(template="plotly_dark", height=380)
                st.plotly_chart(fig_sst, use_container_width=True)
            else:
                st.info("SST field not available.")

        with row1_col2:
            if ph_col:
                fig_ph = px.line(
                    timeseries_df,
                    x=date_col,
                    y=ph_col,
                    title="pH Trend",
                    markers=True,
                )
                fig_ph.update_layout(template="plotly_dark", height=380)
                st.plotly_chart(fig_ph, use_container_width=True)
            else:
                st.info("pH field not available.")

        with row2_col1:
            if health_col:
                fig_health = px.line(
                    timeseries_df,
                    x=date_col,
                    y=health_col,
                    title="Health Score Trend",
                    markers=True,
                )
                fig_health.update_layout(template="plotly_dark", height=380)
                st.plotly_chart(fig_health, use_container_width=True)
            else:
                st.info("Health score field not available.")

        with row2_col2:
            if anomaly_col:
                anomaly_series = bool_series(timeseries_df, anomaly_col)
                counts_df = pd.DataFrame(
                    {
                        "Status": ["Normal", "Anomaly"],
                        "Count": [
                            int((~anomaly_series).sum()),
                            int(anomaly_series.sum()),
                        ],
                    }
                )
                fig_an = px.pie(
                    counts_df,
                    values="Count",
                    names="Status",
                    title="Normal vs Anomaly Distribution",
                )
                fig_an.update_layout(template="plotly_dark", height=380)
                st.plotly_chart(fig_an, use_container_width=True)
            else:
                st.info("Anomaly field not available.")


# ----------------------------
# TAB 3: PREDICTIONS
# ----------------------------
with tabs[2]:
    st.subheader("Forecasts and Predictions")

    has_prediction = any([forecast_ph_col, forecast_sst_col])

    if not timeseries_df.empty and date_col and has_prediction:
        pred_col1, pred_col2 = st.columns(2)

        with pred_col1:
            if forecast_ph_col and ph_col:
                fig_pred_ph = go.Figure()
                fig_pred_ph.add_trace(
                    go.Scatter(
                        x=timeseries_df[date_col],
                        y=timeseries_df[ph_col],
                        mode="lines+markers",
                        name="Actual pH",
                    )
                )
                fig_pred_ph.add_trace(
                    go.Scatter(
                        x=timeseries_df[date_col],
                        y=timeseries_df[forecast_ph_col],
                        mode="lines+markers",
                        name="Forecast pH",
                        line=dict(dash="dash"),
                    )
                )
                fig_pred_ph.update_layout(
                    template="plotly_dark",
                    title="Actual vs Forecast pH",
                    height=400,
                )
                st.plotly_chart(fig_pred_ph, use_container_width=True)
            elif forecast_ph_col:
                fig_only_pred_ph = px.line(
                    timeseries_df,
                    x=date_col,
                    y=forecast_ph_col,
                    title="Forecast pH",
                    markers=True,
                )
                fig_only_pred_ph.update_layout(template="plotly_dark", height=400)
                st.plotly_chart(fig_only_pred_ph, use_container_width=True)
            else:
                st.info("pH forecast not available.")

        with pred_col2:
            if forecast_sst_col and sst_col:
                fig_pred_sst = go.Figure()
                fig_pred_sst.add_trace(
                    go.Scatter(
                        x=timeseries_df[date_col],
                        y=timeseries_df[sst_col],
                        mode="lines+markers",
                        name="Actual SST",
                    )
                )
                fig_pred_sst.add_trace(
                    go.Scatter(
                        x=timeseries_df[date_col],
                        y=timeseries_df[forecast_sst_col],
                        mode="lines+markers",
                        name="Forecast SST",
                        line=dict(dash="dash"),
                    )
                )
                fig_pred_sst.update_layout(
                    template="plotly_dark",
                    title="Actual vs Forecast SST",
                    height=400,
                )
                st.plotly_chart(fig_pred_sst, use_container_width=True)
            elif forecast_sst_col:
                fig_only_pred_sst = px.line(
                    timeseries_df,
                    x=date_col,
                    y=forecast_sst_col,
                    title="Forecast SST",
                    markers=True,
                )
                fig_only_pred_sst.update_layout(template="plotly_dark", height=400)
                st.plotly_chart(fig_only_pred_sst, use_container_width=True)
            else:
                st.info("SST forecast not available.")
    else:
        st.info(
            "Prediction fields are not currently available from the API response. "
            "If backend starts returning fields like forecast_ph or forecast_sst, they will automatically appear here."
        )

    if isinstance(latest_resp, dict):
        st.markdown("### Latest Prediction Summary")
        c1, c2 = st.columns(2)
        with c1:
            latest_forecast_ph = latest_resp.get("forecast_ph", latest_resp.get("predicted_ph"))
            st.metric("Latest Forecast pH", safe_metric_value(latest_forecast_ph, 2))
        with c2:
            latest_forecast_sst = latest_resp.get("forecast_sst", latest_resp.get("predicted_sst"))
            st.metric("Latest Forecast SST", safe_metric_value(latest_forecast_sst, 2))


# ----------------------------
# TAB 4: ANOMALIES
# ----------------------------
with tabs[3]:
    st.subheader("Detected Anomalies")

    if anomalies_df.empty:
        st.success("No anomalies returned by the live API.")
    else:
        if anomaly_col and anomaly_col in anomalies_df.columns:
            anomalies_only = anomalies_df[bool_series(anomalies_df, anomaly_col)]
            if anomalies_only.empty:
                anomalies_only = anomalies_df
        else:
            anomalies_only = anomalies_df

        st.warning(f"{len(anomalies_only)} anomaly records found.")
        st.dataframe(anomalies_only, use_container_width=True)

        if date_col and health_col and date_col in anomalies_only.columns and health_col in anomalies_only.columns:
            fig_anomaly_timeline = px.scatter(
                anomalies_only,
                x=date_col,
                y=health_col,
                title="Anomaly Timeline by Health Score",
                color=health_col,
                hover_data=anomalies_only.columns,
            )
            fig_anomaly_timeline.update_layout(template="plotly_dark", height=420)
            st.plotly_chart(fig_anomaly_timeline, use_container_width=True)


# ----------------------------
# TAB 5: MAP VIEW
# ----------------------------
with tabs[4]:
    st.subheader("Spatial View")

    if timeseries_df.empty:
        st.info("No live spatial data available.")
    elif not lat_col or not lon_col:
        st.info("Latitude/Longitude fields are not available in the API response.")
    else:
        map_df = timeseries_df.copy()

        if health_col and health_col in map_df.columns:
            st.map(map_df[[lat_col, lon_col]].rename(columns={lat_col: "lat", lon_col: "lon"}))
            fig_map = px.scatter_mapbox(
                map_df,
                lat=lat_col,
                lon=lon_col,
                color=health_col,
                size=health_col,
                hover_data=map_df.columns,
                zoom=3,
                height=500,
                title="Coral Reef Health Spatial Distribution",
            )
        else:
            st.map(map_df[[lat_col, lon_col]].rename(columns={lat_col: "lat", lon_col: "lon"}))
            fig_map = px.scatter_mapbox(
                map_df,
                lat=lat_col,
                lon=lon_col,
                hover_data=map_df.columns,
                zoom=3,
                height=500,
                title="Live Observation Locations",
            )

        fig_map.update_layout(mapbox_style="open-street-map", template="plotly_dark")
        st.plotly_chart(fig_map, use_container_width=True)


# ----------------------------
# TAB 6: RAW DATA
# ----------------------------
with tabs[5]:
    st.subheader("Live API Responses")

    exp1, exp2, exp3, exp4, exp5 = st.expanders = (
        st.expander("Health Response"),
        st.expander("Stats Response"),
        st.expander("Latest Response"),
        st.expander("Timeseries Response"),
        st.expander("Anomalies Response"),
    )

    with exp1:
        st.json(health_resp if health_resp is not None else {})

    with exp2:
        st.json(stats_resp if stats_resp is not None else {})

    with exp3:
        st.json(latest_resp if latest_resp is not None else {})

    with exp4:
        st.dataframe(timeseries_df, use_container_width=True)

    with exp5:
        st.dataframe(anomalies_df, use_container_width=True)


st.divider()
st.caption("Real-time Coral Reef Health Monitoring | Live API + Forecasting + Anomaly Detection")