import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import api from "../services/api";
import { useStation } from "../context/StationContext";

const pinIcon = L.divIcon({
  html: `<div style="font-size: 28px; line-height: 28px;">📍</div>`,
  className: "emoji-marker",
  iconSize: [30, 30],
  iconAnchor: [15, 30],
  popupAnchor: [0, -30],
});

export default function MapPage() {
  const [stations, setStations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { setStationId } = useStation();
  const navigate = useNavigate();

  useEffect(() => {
    let timer;

    const loadStations = async () => {
      try {
        const res = await api.get("/stations");
        setStations(res.data.stations || []);
        setError("");
      } catch (err) {
        setError("Failed to load NOAA stations");
      } finally {
        setLoading(false);
      }
    };

    loadStations();
    timer = setInterval(loadStations, 10000);

    return () => clearInterval(timer);
  }, []);

  const handleStationClick = (station) => {
    setStationId(station.id);
    navigate("/overview");
  };

  if (loading) return <div>Loading map...</div>;
  if (error) return <div>{error}</div>;

  return (
    <div className="full-panel">
      <div className="panel-title">NOAA Station Map View</div>

      <MapContainer center={[23.5, -79]} zoom={4} scrollWheelZoom={true}>
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {stations.map((station) => (
          <Marker
            key={station.id}
            position={[station.lat, station.lng]}
            icon={pinIcon}
            eventHandlers={{
              click: () => handleStationClick(station),
            }}
          >
            <Popup>
              <strong>{station.name}</strong>
              <br />
              Region: {station.region}
              <br />
              Lat: {station.lat}
              <br />
              Lng: {station.lng}
              <br />
              <br />
              Click marker to load this station in dashboard
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}