import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import client from "../api/client";
import QuoteCard from "../components/QuoteCard";

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState({
    owned_total: 0,
    owned_completed: 0,
    owned_pending: 0,
    shared_total: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await client.get("/tasks/stats/");
        setStats(response.data);
      } catch (err) {
        console.error("Failed to fetch stats:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  return (
    <div className="dashboard" id="dashboard-page">
      <div className="dashboard-header">
        <h1>Welcome back, {user?.username} 👋</h1>
        <p>Here&apos;s an overview of your tasks</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value stat-value--total">
            {loading ? "—" : stats.owned_total}
          </div>
          <div className="stat-label">My Tasks</div>
        </div>
        <div className="stat-card">
          <div className="stat-value stat-value--completed">
            {loading ? "—" : stats.owned_completed}
          </div>
          <div className="stat-label">Completed</div>
        </div>
        <div className="stat-card">
          <div className="stat-value stat-value--pending">
            {loading ? "—" : stats.owned_pending}
          </div>
          <div className="stat-label">Pending</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: "var(--color-text-secondary)" }}>
            {loading ? "—" : stats.shared_total}
          </div>
          <div className="stat-label">Shared With Me</div>
        </div>
      </div>

      <QuoteCard />
    </div>
  );
}
