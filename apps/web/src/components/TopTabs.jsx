import { NavLink } from "react-router-dom";

const tabs = [
  { label: "Live Status", to: "/" },
  { label: "Temp & pH", to: "/analytics" },
  { label: "Reef Health", to: "/reef-health" },
  { label: "Bleaching Events", to: "/anomalies" },
  { label: "Predictions", to: "/predictions" },
  { label: "Site Map", to: "/map" },
  { label: "Raw Data", to: "/data" },
  { label: "About", to: "/about" },
];

function TopTabs() {
  return (
    <div className="top-tabs glass-panel">
      <div className="top-tabs__scroller">
        {tabs.map((tab) => (
          <NavLink
            key={tab.to}
            to={tab.to}
            end={tab.to === "/"}
            className={({ isActive }) =>
              `top-tabs__item ${isActive ? "active" : ""}`
            }
          >
            {tab.label}
          </NavLink>
        ))}
      </div>
    </div>
  );
}

export default TopTabs;