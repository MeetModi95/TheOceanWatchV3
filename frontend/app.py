import streamlit as st
import requests
import math
from streamlit_folium import st_folium
import folium

# =====================================
# CONFIG
# =====================================
API = "http://127.0.0.1:8000"

st.set_page_config(layout="wide")
st.title("🌊 AI Coral Reef Health Monitor")

# =====================================
# NOAA STATIONS (US)
# =====================================
NOAA_STATIONS = {
    "8724580": {"name": "Florida Keys", "lat": 24.5551, "lon": -81.8083},
    "8723970": {"name": "Sombrero Key", "lat": 24.7113, "lon": -81.1065},
    "9414290": {"name": "San Francisco", "lat": 37.8063, "lon": -122.4659}
}

# =====================================
# DISTANCE FUNCTION
# =====================================
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# =====================================
# LOAD INITIAL DATA
# =====================================
try:
    r = requests.get(f"{API}/data/latest", timeout=5)
    data = r.json()
except:
    st.error("Backend not running")
    st.stop()

if "latitude" not in data:
    st.error("Invalid API response")
    st.stop()

# =====================================
# DASHBOARD METRICS
# =====================================
col1, col2 = st.columns(2)

with col1:
    st.metric("🌡 Sea Temperature (°C)", data.get("sst", "N/A"))

with col2:
    st.metric("❤️ Health Score", data.get("health_score", "N/A"))

st.write("Source:", data.get("source", "NOAA"))

st.divider()

# =====================================
# MAP
# =====================================
st.subheader("🌍 Select Ocean Location")

m = folium.Map(location=[25, -80], zoom_start=4)

# Add NOAA station markers
for station_id, station in NOAA_STATIONS.items():
    folium.Marker(
        location=[station["lat"], station["lon"]],
        popup=f"{station['name']} ({station_id})",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(m)

map_data = st_folium(m, height=500, width=900)

# =====================================
# USER CLICK LOGIC
# =====================================
if map_data and map_data.get("last_clicked"):

    clicked_lat = map_data["last_clicked"]["lat"]
    clicked_lon = map_data["last_clicked"]["lng"]

    st.success(f"Selected Location: {clicked_lat:.4f}, {clicked_lon:.4f}")

    # ---------------------------------
    # FIND NEAREST STATIONS
    # ---------------------------------
    distances = []

    for station_id, station in NOAA_STATIONS.items():
        dist = calculate_distance(
            clicked_lat,
            clicked_lon,
            station["lat"],
            station["lon"]
        )
        distances.append((station_id, station["name"], dist))

    distances.sort(key=lambda x: x[2])
    nearest_stations = distances[:3]

    station_options = {
        f"{name} ({round(dist,1)} km)": station_id
        for station_id, name, dist in nearest_stations
    }

    selected_label = st.selectbox(
        "Select Nearby NOAA Station:",
        list(station_options.keys())
    )

    selected_station = station_options[selected_label]

    # ---------------------------------
    # ANALYZE
    # ---------------------------------
    try:
        response = requests.post(
            f"{API}/analyze/location",
            json={
                "latitude": clicked_lat,
                "longitude": clicked_lon,
                "station_id": selected_station
            },
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()

            st.divider()
            st.subheader("🤖 AI Reef Analysis")

            c1, c2, c3 = st.columns(3)

            c1.metric("🌡 SST", result.get("sst", "N/A"))
            c2.metric("🧪 pH", result.get("ph", "N/A"))
            c3.metric("❤️ Health", result.get("health_score", "N/A"))

            if result.get("anomaly"):
                st.error("⚠️ Coral Stress / Bleaching Risk Detected")
            else:
                st.success("✅ Reef Condition Normal")

        else:
            st.error("Analysis API failed")

    except Exception as e:
        st.error(f"Analysis Error: {e}")