import MetricCard from "../components/MetricCard";
import useDashboardData from "../hooks/useDashboardData";

export default function OverviewPage() {
  const { data, loading, error } = useDashboardData(10000);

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
        <p>{data?.details || "Run the refresh job once and this dashboard will start showing values."}</p>
      </div>
    );
  }

  const overview = data.overview;

  return (
    <div>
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
          <p>Forecast Trend: {data.forecast.trend}</p>
        </div>

        <div className="panel">
          <div className="panel-title">Prevention Guidance</div>
          <ul>
            {data.prevention.recommended_actions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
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