export default function MetricCard({ label, value, colorClass }) {
    return (
      <div className="metric-card">
        <div className="metric-label">{label}</div>
        <div className={`metric-value ${colorClass}`}>{value}</div>
      </div>
    );
  }