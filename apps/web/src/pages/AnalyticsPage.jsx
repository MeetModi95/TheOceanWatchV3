import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  CartesianGrid,
  AreaChart,
  Area,
} from "recharts";
import useDashboardData from "../hooks/useDashboardData";

export default function AnalyticsPage() {
  const { data, loading, error } = useDashboardData(10000);

  if (loading) return <div>Loading analytics...</div>;

  if (error) {
    return (
      <div className="full-panel">
        <div className="panel-title">Analytics Unavailable</div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data || data.status === "pending") {
    return (
      <div className="full-panel">
        <div className="panel-title">Awaiting First NOAA Sync</div>
        <p>No cached analytics data exists yet.</p>
      </div>
    );
  }

  const chartData = data.timeseries || [];
  const anomalyCount = data.overview?.anomaly_count || 0;
  const total = chartData.length || 1;

  const pieData = [
    { name: "Normal", value: Math.max(total - anomalyCount, 0) },
    { name: "Anomaly", value: anomalyCount },
  ];

  return (
    <div className="panel-grid">
      <div className="panel">
        <div className="panel-title">🌡 Sea Surface Temperature (°C)</div>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={chartData}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" />
            <XAxis dataKey="date" stroke="#88a5c0" />
            <YAxis stroke="#88a5c0" />
            <Tooltip />
            <Line type="monotone" dataKey="temp" stroke="#ffb027" strokeWidth={3} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="panel">
        <div className="panel-title">🧪 Ocean pH Level</div>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={chartData}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" />
            <XAxis dataKey="date" stroke="#88a5c0" />
            <YAxis stroke="#88a5c0" />
            <Tooltip />
            <Line type="monotone" dataKey="ph" stroke="#9f7cff" strokeWidth={3} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="panel">
        <div className="panel-title">💚 Reef Health Score (%)</div>
        <ResponsiveContainer width="100%" height={260}>
          <AreaChart data={chartData}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" />
            <XAxis dataKey="date" stroke="#88a5c0" />
            <YAxis stroke="#88a5c0" />
            <Tooltip />
            <Area type="monotone" dataKey="health" stroke="#33df9a" fill="rgba(51,223,154,0.2)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="panel">
        <div className="panel-title">📊 Data Distribution</div>
        <ResponsiveContainer width="100%" height={260}>
          <PieChart>
            <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={60} outerRadius={95}>
              <Cell fill="#1dc0db" />
              <Cell fill="#ff4d7c" />
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}