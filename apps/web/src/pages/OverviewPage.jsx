import MetricCard from "../components/MetricCard";
import useDashboardData from "../hooks/useDashboardData";
import api from "../services/api";
import { useState } from "react";

export default function OverviewPage() {
  const { data, loading, error } = useDashboardData(10000);
  const [refreshing, setRefreshing] = useState(false);

  const handleRefresh = async () => {
    try {
      setRefreshing(true);
      await api.post("/refresh/");
      window.location.reload();
    } catch (e) {
      console.error(e);
    } finally {
      setRefreshing(false);
    }
  };

  if (loading) return <div>Loading dashboard...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Dashboard Error</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>{data?.message || "No cached NOAA snapshot exists yet."}</p>
        <button onClick={handleRefresh} style={{ marginTop: "12px" }}>
          {refreshing ? "Refreshing..." : "Run NOAA Refresh"}
        </button>
      </div>
    );
  }

  const overview = data.overview;
  const allen = data.allen;
  const forecast = data.forecast;
  const prediction = data.prediction;

  return (
    <div>
      <div style={{ marginBottom: "16px" }}>
        <button onClick={handleRefresh}>
          {refreshing ? "Refreshing..." : "Refresh NOAA Data"}
        </button>
      </div>

      <div className="metrics-grid">
        <MetricCard label="Avg Sea Surface Temp" value={`${overview.sst_celsius}°C`} colorClass="orange" />
        <MetricCard label="Avg Ocean pH" value={overview.ph} colorClass="purple" />
        <MetricCard label="Avg Health Score" value={`${overview.health_score}%`} colorClass="green" />
        <MetricCard label="Anomalies Detected" value={overview.anomaly_count} colorClass="red" />
      </div>

      <div className="badges-row">
        <div className="badge-pill">NOAA Data Date: {data.noaa_data_date || "N/A"}</div>
        <div className="badge-pill">Fetched At: {data.last_fetched_at || "N/A"}</div>
        <div className="badge-pill">Refresh Status: {data.last_refresh_status || "N/A"}</div>
      </div>

      <div className="panel-grid">
        <div className="panel">
          <div className="panel-title">Overview Summary</div>
          <p>Region: {overview.reef_region}</p>
          <p>Station: {overview.station_name}</p>
          <p>Bleaching Probability: {(overview.bleaching_probability * 100).toFixed(0)}%</p>
          <p>Health Status: {overview.health_status}</p>
          <p>Forecast Trend: {forecast.trend}</p>
        </div>

        <div className="panel">
          <div className="panel-title">Allen Coral Atlas Context</div>
          <p>Source: {allen?.source || "N/A"}</p>
          <p>Geomorphic Class: {allen?.geomorphic_class || "N/A"}</p>
          <p>Benthic Class: {allen?.benthic_class || "N/A"}</p>
          <p>Access Mode: {allen?.access_mode || "N/A"}</p>
        </div>
      </div>

      <div className="panel-grid" style={{ marginTop: "20px" }}>
        <div className="panel">
          <div className="panel-title">Forecast Window</div>
          <p>7-day SST Forecast: {forecast.sst_forecast_7d}°C</p>
          <p>14-day SST Forecast: {forecast.sst_forecast_14d}°C</p>
          <p>7-day DHW Forecast: {forecast.dhw_forecast_7d}</p>
          <p>14-day DHW Forecast: {forecast.dhw_forecast_14d}</p>
        </div>

        <div className="panel">
          <div className="panel-title">Prediction Summary</div>
          <p>Risk Level: {prediction.risk_level}</p>
          <p>Risk Score: {prediction.risk_score}</p>
          <p>Confidence: {(prediction.confidence * 100).toFixed(0)}%</p>
          <p>Bleaching Probability: {(prediction.bleaching_probability * 100).toFixed(0)}%</p>
        </div>
      </div>

      <div className="panel-grid" style={{ marginTop: "20px" }}>
        <div className="panel">
          <div className="panel-title">Prevention Guidance</div>
          <ul>
            {data.prevention.recommended_actions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="panel">
          <div className="panel-title">Why Allen Matters</div>
          <p>
            Allen Coral Atlas adds reef habitat and geomorphic context to NOAA heat stress.
            This makes your platform more unique than a heat-only dashboard.
          </p>
        </div>
      </div>

      {data.last_refresh_error && (
        <div className="full-panel">
          <div className="panel-title">Latest Refresh Warning</div>
          <p>{data.last_refresh_error}</p>
        </div>
      )}
    </div>
  );
}