import useDashboardData from "../hooks/useDashboardData";

export default function AnomalyPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading anomalies...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Anomaly Feed Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No anomaly snapshot exists yet.</p>
      </div>
    );
  }

  return (
    <div>
      <div className="full-panel" style={{ marginTop: 0, marginBottom: 20 }}>
        <div style={{ display: "flex", gap: 18, alignItems: "center" }}>
          <div style={{ fontSize: 56, fontWeight: 800, color: "#ff6688" }}>
            {data.anomaly_rows.length}
          </div>
          <div>
            <div className="panel-title" style={{ marginBottom: 6 }}>Live NOAA Anomalies</div>
            <div style={{ color: "#9cb5cf" }}>
              Stations flagged using SST anomaly and DHW thresholds
            </div>
          </div>
        </div>
      </div>

      <div className="full-panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Site</th>
                <th>Region</th>
                <th>SST (°C)</th>
                <th>DHW</th>
                <th>pH</th>
                <th>Health %</th>
              </tr>
            </thead>
            <tbody>
              {data.anomaly_rows.map((row, idx) => (
                <tr key={idx}>
                  <td>{row.date}</td>
                  <td>{row.site}</td>
                  <td>{row.region}</td>
                  <td>{row.sst}</td>
                  <td>{row.dhw}</td>
                  <td>{row.ph}</td>
                  <td>{row.health}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}