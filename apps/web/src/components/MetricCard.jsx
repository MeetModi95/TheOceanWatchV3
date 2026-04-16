function MetricCard({ title, value, hint, status = "neutral" }) {
  return (
    <div className={`metric-card ${status}`}>
      <div className="metric-card__header">
        <p className="metric-card__title">{title}</p>
        <span className={`metric-badge ${status}`}>
          {status === "good" && "Healthy"}
          {status === "warning" && "Watch"}
          {status === "danger" && "Critical"}
          {status === "neutral" && "Stable"}
        </span>
      </div>

      <h2 className="metric-card__value">{value}</h2>

      {hint && <p className="metric-card__hint">{hint}</p>}
    </div>
  );
}

export default MetricCard;