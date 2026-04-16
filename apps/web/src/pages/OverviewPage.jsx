import MetricCard from "../components/MetricCard";

function OverviewPage() {
  return (
    <div className="overview-page">
      <div className="kpi-grid">
        <MetricCard
          title="Avg Reef Health"
          value="82%"
          hint="Across monitored reefs"
          status="good"
        />
        <MetricCard
          title="Mean SST"
          value="28.1°C"
          hint="Slightly above baseline"
          status="warning"
        />
        <MetricCard
          title="Ocean pH"
          value="8.05"
          hint="Stable but monitored"
          status="neutral"
        />
        <MetricCard
          title="Bleaching Alerts"
          value="3"
          hint="Active stress signals"
          status="danger"
        />
      </div>

      <div className="section-card overview-summary">
        <div className="overview-summary__top">
          <div>
            <p className="overview-label">System Summary</p>
            <h3>Current reef conditions remain watchful but stable</h3>
          </div>
          <span className="overview-summary__status">Monitoring Active</span>
        </div>

        <p>
          Coral ecosystems are showing moderate thermal stress in selected reef
          zones. Temperature has moved above seasonal comfort levels in a few
          monitored regions, while pH trends remain relatively stable. The
          alerting and prediction systems are currently active and tracking new
          risk patterns.
        </p>
      </div>

      <div className="chart-grid">
        <div className="section-card chart-card">
          <div className="chart-card__top">
            <div>
              <p className="overview-label">Ocean Conditions</p>
              <h4>Sea Surface Temperature Trend</h4>
            </div>
            <span className="chart-card__tag">Last 7 days</span>
          </div>
          <div className="chart-placeholder">
            Replace this with your SST chart component
          </div>
        </div>

        <div className="section-card chart-card">
          <div className="chart-card__top">
            <div>
              <p className="overview-label">Chemistry</p>
              <h4>pH Variation</h4>
            </div>
            <span className="chart-card__tag">Live feed</span>
          </div>
          <div className="chart-placeholder">
            Replace this with your pH chart component
          </div>
        </div>
      </div>

      <div className="insights-grid">
        <div className="section-card insights-card">
          <p className="overview-label">Operational Insights</p>
          <h3>What the dashboard is telling you</h3>
          <ul>
            <li>Temperature has risen steadily over the last 7 days.</li>
            <li>pH is stable overall, with mild weakness in tropical zones.</li>
            <li>Bleaching risk is increasing near Florida reef regions.</li>
          </ul>
        </div>

        <div className="section-card action-card">
          <p className="overview-label">Suggested Action</p>
          <h3>Focus monitoring on high-risk reefs first</h3>
          <p>
            Prioritize reefs showing rising SST and repeated alert signals.
            These locations are more likely to cross bleaching thresholds soon.
          </p>
          <div className="action-pills">
            <span>Florida Keys</span>
            <span>Hawaii Reefs</span>
            <span>American Samoa</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default OverviewPage;