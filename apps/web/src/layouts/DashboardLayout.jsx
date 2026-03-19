import { Outlet } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import TopTabs from "../components/TopTabs";

export default function DashboardLayout() {
  return (
    <div className="app-shell">
      <Sidebar />

      <main className="main-area">
        <div className="hero">
          <h1>🪸 Coral Reef Health Monitor</h1>
          <p>Real-time AI-powered ocean health monitoring · Powered by NOAA & Allen Coral Atlas</p>
        </div>

        <TopTabs />
        <Outlet />
      </main>
    </div>
  );
}