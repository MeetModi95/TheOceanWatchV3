import { NavLink } from "react-router-dom";

const tabs = [
  { to: "/overview", label: "🏠 Overview" },
  { to: "/map", label: "🗺 Map View" },
  { to: "/analytics", label: "📈 Analytics" },
  { to: "/anomaly", label: "⚠ Anomalies" },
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