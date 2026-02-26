import streamlit as st
import requests
import pandas as pd

API = "http://127.0.0.1:8000"

st.set_page_config(layout="wide")
st.title("🌊 Coral Reef Health Monitor")

try:
    r = requests.get(f"{API}/data/latest", timeout=5)
    data = r.json()

  # <- shows what frontend receives

    if "latitude" not in data:
        st.error("Latitude missing from API")
        st.stop()

    lat = float(data["latitude"])
    lon = float(data["longitude"])

    st.metric("Sea Temperature °C", data["sst"])
    st.metric("Health Score", data["health_score"])
    st.write("Reef:", data["reef"])
    st.write("Source:", data["source"])

    st.subheader("Reef Location")

    map_df = pd.DataFrame({
    "lat": [lat],
    "lon": [lon]
    })

    st.write("MAP DF:", map_df)   # debug line

    st.map(map_df, zoom=5, use_container_width=True)

except Exception as e:
    st.error(f"ERROR: {e}")