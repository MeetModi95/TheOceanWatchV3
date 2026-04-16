import useDashboardData from "../hooks/useDashboardData";

export default function PredictionPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading prediction...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Prediction Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No prediction snapshot exists yet.</p>
      </div>
    );
  }

  const prediction = data.prediction;

  return (
    <div className="panel-grid">
      <div className="panel">
        <div className="panel-title">Bleaching Risk Prediction</div>
        <p>Risk Level: {prediction.risk_level}</p>
        <p>Risk Score: {prediction.risk_score}</p>
        <p>Bleaching Probability: {(prediction.bleaching_probability * 100).toFixed(0)}%</p>
        <p>Confidence: {(prediction.confidence * 100).toFixed(0)}%</p>
      </div>

      <div className="panel">
        <div className="panel-title">Interpretation</div>
        <p>
          Prediction is based on SST anomaly, DHW, hotspot, and Allen Coral Atlas habitat context.
        </p>
      </div>
    </div>
  );
}