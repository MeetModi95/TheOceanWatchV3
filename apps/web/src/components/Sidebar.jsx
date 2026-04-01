import { useEffect, useState } from "react";
import api from "../services/api";
import { useStation } from "../context/StationContext";

export default function Sidebar() {
  const [stations, setStations] = useState([]);
  const { stationId, setStationId } = useStation();

  useEffect(() => {
    api.get("/stations/")
      .then((res) => setStations(res.data.stations || []))
      .catch(() => {});
  }, []);

  return (
    <aside className="sidebar">
      <div>
        <div className="sidebar-section">
          <div className="sidebar-title">⚙ Dashboard Settings</div>

          <div className="settings-card">
            <label className="label">Selected NOAA Station</label>
            <select
              className="select-input"
              value={stationId ?? ""}
              onChange={(e) => setStationId(Number(e.target.value))}
            >
              <option value="">Default station</option>
              {stations.map((station) => (
                <option key={station.id} value={station.id}>
                  {station.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="sidebar-section status-card">
          <div className="sidebar-title">🌍 System Status</div>
          <div className="status-line">
            API: <span className="status-dot" /> Online
          </div>
          <div className="status-line">
            Station: {stationId ? `#${stationId}` : "Default"}
          </div>
        </div>
      </div>

      <div className="sidebar-footer">
        <div>Data: NOAA CRW + Allen Coral Atlas</div>
        <div>ML: Forecast + Prediction + Anomaly</div>
        <div>v1.0.0</div>
      </div>
    </aside>
  );
}