import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Live Status", to: "/" },
  { label: "Temp & pH", to: "/analytics" },
  { label: "Reef Health", to: "/reef-health" },
  { label: "Bleaching Events", to: "/anomalies" },
  { label: "Predictions", to: "/predictions" },
  { label: "Site Map", to: "/map" },
  { label: "Raw Data", to: "/data" },
  { label: "About", to: "/about" },
];

function Sidebar() {
  return (
    <div className="sidebar">
      <div className="sidebar-brand">
        <div className="sidebar-brand__badge">CW</div>
        <div>
          <p className="sidebar-eyebrow">Operational dashboard</p>
          <h2 className="sidebar-title">Coral Watch</h2>
        </div>
      </div>

      <div className="sidebar-block">
        <p className="sidebar-section-label">Navigation</p>
        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `sidebar-nav__item ${isActive ? "active" : ""}`
              }
            >
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="sidebar-block section-card sidebar-panel">
        <div className="sidebar-panel__header">
          <p className="sidebar-section-label">Filters</p>
          <span className="sidebar-panel__hint">Live</span>
        </div>

        <div className="sidebar-field">
          <label htmlFor="site">Select reef site</label>
          <select id="site" defaultValue="all">
            <option value="all">All monitored reefs</option>
            <option value="florida-keys">Florida Keys</option>
            <option value="hawaii">Hawaii Reefs</option>
            <option value="samoa">American Samoa</option>
          </select>
        </div>

        <div className="sidebar-field">
          <label htmlFor="window">Time window</label>
          <select id="window" defaultValue="7">
            <option value="1">Last 24 hours</option>
            <option value="7">Last 7 days</option>
            <option value="30">Last 30 days</option>
          </select>
        </div>

        <div className="sidebar-field">
          <label htmlFor="refresh">Auto refresh</label>
          <select id="refresh" defaultValue="15">
            <option value="off">Off</option>
            <option value="5">Every 5 min</option>
            <option value="15">Every 15 min</option>
            <option value="60">Every 1 hour</option>
          </select>
        </div>
      </div>

      <div className="section-card sidebar-panel sidebar-status">
        <div className="sidebar-panel__header">
          <p className="sidebar-section-label">System health</p>
          <span className="sidebar-status__dot" />
        </div>

        <div className="sidebar-stat-row">
          <span className="muted">API connection</span>
          <strong>Active</strong>
        </div>
        <div className="sidebar-stat-row">
          <span className="muted">Model pipeline</span>
          <strong>Ready</strong>
        </div>
        <div className="sidebar-stat-row">
          <span className="muted">Alert mode</span>
          <strong>Monitoring</strong>
        </div>
      </div>
    </div>
  );
}

export default Sidebar;