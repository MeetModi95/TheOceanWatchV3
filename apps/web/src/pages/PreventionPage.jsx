import useDashboardData from "../hooks/useDashboardData";

export default function PreventionPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading prevention guidance...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Prevention Guidance Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No prevention guidance exists yet.</p>
      </div>
    );
  }

  const prevention = data.prevention;
  const overview = data.overview;

  return (
    <div>
      <div className="panel-grid" style={{ marginBottom: "20px" }}>
        <div className="panel">
          <div className="panel-title">Current Risk Context</div>
          <p>Region: {overview.reef_region}</p>
          <p>Station: {overview.station_name}</p>
          <p>Risk Level: {prevention.risk_level}</p>
          <p>Priority: {prevention.priority}</p>
        </div>

        <div className="panel">
          <div className="panel-title">Prevention Rationale</div>
          <p>{prevention.rationale}</p>
        </div>
      </div>

      <div className="panel">
        <div className="panel-title">Recommended Actions</div>
        <ul>
          {prevention.recommended_actions.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}