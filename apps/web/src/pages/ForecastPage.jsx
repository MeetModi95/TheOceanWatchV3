import useDashboardData from "../hooks/useDashboardData";

export default function ForecastPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading forecast...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Forecast Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No forecast data exists yet.</p>
      </div>
    );
  }

  const forecast = data.forecast;

  return (
    <div className="panel-grid">
      <div className="panel">
        <div className="panel-title">Sea Surface Temperature Forecast</div>
        <p>7-day Forecast: {forecast.sst_forecast_7d}°C</p>
        <p>14-day Forecast: {forecast.sst_forecast_14d}°C</p>
        <p>Trend: {forecast.trend}</p>
      </div>

      <div className="panel">
        <div className="panel-title">Bleaching Stress Forecast</div>
        <p>7-day DHW Forecast: {forecast.dhw_forecast_7d}</p>
        <p>14-day DHW Forecast: {forecast.dhw_forecast_14d}</p>
      </div>
    </div>
  );
}