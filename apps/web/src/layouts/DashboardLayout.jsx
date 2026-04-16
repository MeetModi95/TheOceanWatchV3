import { Outlet } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import TopTabs from "../components/TopTabs";

function DashboardLayout() {
  return (
    <div className="shell">
      <div className="dashboard-shell">
        <aside className="dashboard-sidebar glass-panel">
          <Sidebar />
        </aside>

        <main className="dashboard-main">
          <section className="dashboard-hero glass-panel">
            <div className="dashboard-hero__content">
              <div className="status-pill">Live coral intelligence platform</div>
              <h1 className="page-title">Coral Watch</h1>
              <p className="page-subtitle">
                Monitor reef stress, bleaching exposure, ocean chemistry, and
                short-term prediction signals in one operational dashboard.
              </p>
            </div>
          </section>

          <section className="dashboard-tabs-wrap">
            <TopTabs />
          </section>

          <section className="dashboard-content">
            <Outlet />
          </section>
        </main>
      </div>
    </div>
  );
}

export default DashboardLayout;