import { NavLink } from "react-router-dom";

const tabs = [
  { to: "/overview", label: "🏠 Overview" },
  { to: "/forecast", label: "📡 Forecast" },
  { to: "/prediction", label: "🧠 Prediction" },
  { to: "/map", label: "🗺 Map View" },
  { to: "/analytics", label: "📈 Analytics" },
  { to: "/anomaly", label: "⚠ Anomalies" },
  { to: "/reef-health", label: "💚 Reef Health" },
  { to: "/prevention", label: "🛡 Prevention" },
];

export default function TopTabs() {
  return (
    <div className="top-tabs">
      {tabs.map((tab) => (
        <NavLink
          key={tab.to}
          to={tab.to}
          className={({ isActive }) => (isActive ? "tab-link active-tab" : "tab-link")}
        >
          {tab.label}
        </NavLink>
      ))}
    </div>
  );
}