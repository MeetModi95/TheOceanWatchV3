import { useEffect, useState } from "react";
import api from "../services/api";
import { useStation } from "../context/StationContext";

export default function useDashboardData(refreshMs = 10000) {
  const { stationId } = useStation();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let timer;
    let mounted = true;

    const load = async () => {
      try {
        setLoading(true);

        const res = await api.get("/dashboard/summary", {
          params: stationId ? { station_id: stationId } : {},
          timeout: 12000,
        });

        if (!mounted) return;

        setData(res.data);

        if (res.data.status === "error") {
          setError(res.data.message || "NOAA live feed unavailable");
        } else {
          setError("");
        }
      } catch (err) {
        if (!mounted) return;
        setError("Failed to load dashboard data");
      } finally {
        if (mounted) setLoading(false);
      }
    };

    load();
    timer = setInterval(load, refreshMs);

    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, [refreshMs, stationId]);

  return { data, loading, error };
}