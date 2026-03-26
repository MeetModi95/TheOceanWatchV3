import os
import streamlit as st
import pandas as pd
import pydeck as pdk
import requests
import plotly.express as px

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(
    page_title="Coral Reef Health Monitor",
    page_icon="🌊",
    layout="wide"
)

st.title("Coral Reef Health Monitor")
st.markdown("Real-time AI-powered ocean health monitoring")

# ----------------------------
# API Base URL (safe + configurable)
# ----------------------------
# Allows running with different backends without changing code.
# Example: export API_URL="http://localhost:8000"
API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
USE_MOCK = st.sidebar.toggle("Use mock data (no backend)", value=True)

# ----------------------------
# Helpers
# ----------------------------
@st.cache_data(ttl=30)
def fetch_json(path: str, params: dict | None = None):

    if USE_MOCK:
        # Mock responses
        if path == "stats":
            return {
                "avg_sst": 28.4,
                "avg_ph": 8.05,
                "avg_health_score": 74.2,
                "anomalies_detected": 2
            }, None

        elif "timeseries" in path:
            import datetime
            mock_data = []
            for i in range(30):
                mock_data.append({
                    "date": (datetime.datetime.today() - datetime.timedelta(days=i)).strftime("%Y-%m-%d"),
                    "sst": 27 + i * 0.05,
                    "ph": 8.1 - i * 0.001,
                    "health_score": 70 + i % 10,
                    "anomaly": i % 7 == 0,
                    "latitude": 25 + i * 0.1,
                    "longitude": -80 + i * 0.1
                })
            return mock_data, None

        elif path == "data/anomalies":
            return [
                {"date": "2025-02-20", "sst": 31.5, "ph": 7.8, "health_score": 45}
            ], None

        return None, "Unknown mock path"

    # REAL BACKEND MODE
    url = f"{API_URL}/{path}"
    try:
        r = requests.get(url, params=params, timeout=10)
        if not r.ok:
            return None, f"API error {r.status_code} for {path}"
        return r.json(), None
    except Exception as e:
        return None, str(e)

# ----------------------------
# Sidebar
# ----------------------------
with st.sidebar:
    st.header("Settings")
    time_range = st.slider("Days to display", 1, 90, 30)
    refresh_interval = st.selectbox("Refresh interval", ["5s", "30s", "1m", "5m"])
    st.divider()

# Optional auto-refresh hint (UI only)
st.caption(f"Refresh interval selected: {refresh_interval}")

tabs = st.tabs(["Overview", "Map View", "Analytics", "Anomalies"])

# ----------------------------
# TAB 1: Overview
# ----------------------------
with tabs[0]:
    col1, col2, col3, col4 = st.columns(4)

    stats, err = fetch_json("/stats")
    if err:
        st.error(f"Unable to load stats: {err}")
    else:
        # Use .get to avoid KeyError if backend changes fields
        with col1:
            st.metric("Avg SST (°C)", f"{float(stats.get('avg_sst', 0)):.2f}")
        with col2:
            st.metric("Avg pH", f"{float(stats.get('avg_ph', 0)):.2f}")
        with col3:
            st.metric("Avg Health Score", f"{float(stats.get('avg_health_score', 0)):.1f}")
        with col4:
            st.metric("Anomalies Detected", stats.get("anomalies_detected", 0))

    st.divider()

    latest, err = fetch_json("/data/latest")
    if err:
        st.info(f"Latest data not available: {err}")
    else:
        if isinstance(latest, dict) and latest.get("error"):
            st.info("No latest data available yet")
        else:
            c1, c2 = st.columns(2)
            with c1:
                st.info(f"Latest: {latest.get('date', 'N/A')}")
            with c2:
                if latest.get("anomaly"):
                    st.warning("ANOMALY DETECTED")
                else:
                    st.success("Normal")

# ----------------------------
# TAB 2: Map View
# ----------------------------
with tabs[1]:
    data, err = fetch_json("/data/timeseries", params={"days": time_range})
    if err:
        st.error(f"Map error: {err}")
    else:
        if isinstance(data, list) and data:
            df = pd.DataFrame(data)

            required_cols = {"latitude", "longitude", "sst", "ph", "health_score"}
            missing = required_cols - set(df.columns)
            if missing:
                st.warning(f"Map cannot render — missing fields: {', '.join(sorted(missing))}")
            else:
                # Make sure numeric
                for c in ["latitude", "longitude", "health_score"]:
                    df[c] = pd.to_numeric(df[c], errors="coerce")

                df = df.dropna(subset=["latitude", "longitude"])
                if df.empty:
                    st.warning("No valid latitude/longitude rows to display.")
                else:
                    # Safer colors: clamp health_score to 0..100
                    hs = df["health_score"].fillna(0).clip(0, 100)
                    df["_r"] = (hs * 2.55).astype(int)
                    df["_g"] = (255 - hs * 2.55).astype(int)

                    st.pydeck_chart(
                        pdk.Deck(
                            # Using default style avoids requiring a Mapbox token
                            map_style=None,
                            initial_view_state=pdk.ViewState(
                                latitude=float(df["latitude"].mean()),
                                longitude=float(df["longitude"].mean()),
                                zoom=3,
                                pitch=30,
                            ),
                            layers=[
                                pdk.Layer(
                                    "ScatterplotLayer",
                                    data=df,
                                    get_position="[longitude, latitude]",
                                    get_color="[ _r, _g, 0 ]",
                                    get_radius=50000,
                                    pickable=True,
                                )
                            ],
                            tooltip={
                                "text": "SST: {sst} °C\npH: {ph}\nHealth: {health_score}%"
                            },
                        )
                    )
        else:
            st.warning("No spatial data available")

# ----------------------------
# TAB 3: Analytics
# ----------------------------
with tabs[2]:
    data, err = fetch_json("/data/timeseries", params={"days": time_range})
    if err:
        st.error(f"Analytics data unavailable: {err}")
    else:
        if isinstance(data, list) and data:
            df = pd.DataFrame(data)
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"], errors="coerce")

            # Only plot if columns exist
            c1, c2 = st.columns(2)

            with c1:
                if {"date", "sst"}.issubset(df.columns):
                    st.plotly_chart(
                        px.line(df, x="date", y="sst", title="Sea Surface Temperature Trend"),
                        use_container_width=True
                    )
                else:
                    st.info("SST chart not available (missing date/sst).")

            with c2:
                if {"date", "ph"}.issubset(df.columns):
                    st.plotly_chart(
                        px.line(df, x="date", y="ph", title="pH Trend"),
                        use_container_width=True
                    )
                else:
                    st.info("pH chart not available (missing date/ph).")

            c3, c4 = st.columns(2)

            with c3:
                if {"date", "health_score"}.issubset(df.columns):
                    st.plotly_chart(
                        px.line(df, x="date", y="health_score", title="Reef Health Score"),
                        use_container_width=True
                    )
                else:
                    st.info("Health score chart not available (missing date/health_score).")

            with c4:
                if "anomaly" in df.columns:
                    anomaly_counts = df["anomaly"].fillna(False).value_counts()
                    st.plotly_chart(
                        px.pie(
                            values=anomaly_counts.values,
                            names=[("Anomaly" if x else "Normal") for x in anomaly_counts.index],
                            title="Data Distribution",
                        ),
                        use_container_width=True
                    )
                else:
                    st.info("Anomaly distribution not available (missing anomaly).")
        else:
            st.warning("No analytics data available")

# ----------------------------
# TAB 4: Anomalies
# ----------------------------
with tabs[3]:
    anomalies, err = fetch_json("/data/anomalies")
    if err:
        st.error(f"Unable to fetch anomalies: {err}")
    else:
        if isinstance(anomalies, list) and anomalies:
            df_anom = pd.DataFrame(anomalies)
            st.warning(f"{len(anomalies)} anomalies detected")
            st.dataframe(df_anom, use_container_width=True)
        else:
            st.success("No anomalies detected")

st.divider()
st.caption("AI Ocean Data Site | Real-time Monitoring | Powered by NOAA + ML")