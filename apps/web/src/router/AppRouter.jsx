import { Routes, Route, Navigate } from "react-router-dom";

import LoginPage from "../pages/LoginPage";
import RegisterPage from "../pages/RegisterPage";
import OverviewPage from "../pages/OverviewPage";
import MapPage from "../pages/MapPage";
import AnalyticsPage from "../pages/AnalyticsPage";
import AnomalyPage from "../pages/AnomalyPage";
import ReefHealthPage from "../pages/ReefHealthPage";
import PreventionPage from "../pages/PreventionPage";
import DashboardLayout from "../layouts/DashboardLayout";
import ProtectedRoute from "./ProtectedRoute";
import ForecastPage from "../pages/ForecastPage";
import PredictionPage from "../pages/PredictionPage";
export default function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/overview" element={<OverviewPage />} />
        <Route path="/map" element={<MapPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/anomaly" element={<AnomalyPage />} />
        <Route path="/reef-health" element={<ReefHealthPage />} />
        <Route path="/prevention" element={<PreventionPage />} />
        <Route path="/forecast" element={<ForecastPage />} />
        <Route path="/prediction" element={<PredictionPage />} />
      </Route>
    </Routes>
  );
}