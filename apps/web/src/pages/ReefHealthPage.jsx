import useDashboardData from "../hooks/useDashboardData";

export default function ReefHealthPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading reef health...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Reef Health Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No reef health snapshot exists yet.</p>
      </div>
    );
  }

  const health = data.health;
  const overview = data.overview;
  const allen = data.allen;

  return (
    <div>
      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-label">Health Score</div>
          <div className="metric-value green">{health.reef_health_score}%</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Health Status</div>
          <div className="metric-value orange">{health.status}</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Geomorphic Class</div>
          <div className="metric-value purple">{allen?.geomorphic_class || "N/A"}</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Benthic Class</div>
          <div className="metric-value red">{allen?.benthic_class || "N/A"}</div>
        </div>
      </div>

      <div className="panel-grid">
        <div className="panel">
          <div className="panel-title">Reef Health Summary</div>
          <p>Region: {overview.reef_region}</p>
          <p>Station: {overview.station_name}</p>
          <p>Current Health Score: {health.reef_health_score}%</p>
          <p>Status: {health.status}</p>
        </div>

        <div className="panel">
          <div className="panel-title">Habitat Context</div>
          <p>Allen Source: {allen?.source || "N/A"}</p>
          <p>Geomorphic Class: {allen?.geomorphic_class || "N/A"}</p>
          <p>Benthic Class: {allen?.benthic_class || "N/A"}</p>
        </div>
      </div>
    </div>
  );
}