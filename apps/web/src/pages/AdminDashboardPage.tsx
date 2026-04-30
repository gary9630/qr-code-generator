import { LogOut, RefreshCcw } from "lucide-react";
import { useEffect, useState } from "react";
import {
  AdminQrList,
  AdminSummary,
  adminLogout,
  getAdminAnalyticsSummary,
  getAdminQrLinks,
  getAdminScansByDay
} from "../lib/admin-api";
import { AdminQrLinksTable } from "../components/admin/AdminQrLinksTable";
import { AdminRecentScansTable } from "../components/admin/AdminRecentScansTable";
import { AdminScansChart } from "../components/admin/AdminScansChart";
import { AdminSummaryCards } from "../components/admin/AdminSummaryCards";

type Props = {
  onLoggedOut: () => void;
};

function lastSevenDays() {
  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - 6);
  return {
    from: start.toISOString().slice(0, 10),
    to: end.toISOString().slice(0, 10)
  };
}

export function AdminDashboardPage({ onLoggedOut }: Props) {
  const [summary, setSummary] = useState<AdminSummary | null>(null);
  const [points, setPoints] = useState<Array<{ date: string; count: number }>>([]);
  const [list, setList] = useState<AdminQrList | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function load(search?: string) {
    setError(null);
    try {
      const range = lastSevenDays();
      const [summaryResult, scansResult, listResult] = await Promise.all([
        getAdminAnalyticsSummary(),
        getAdminScansByDay(range),
        getAdminQrLinks({ search })
      ]);
      setSummary(summaryResult);
      setPoints(scansResult);
      setList(listResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load admin analytics.");
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function logout() {
    await adminLogout();
    onLoggedOut();
  }

  return (
    <main className="admin-dashboard">
      <header className="admin-header">
        <div>
          <h1>Admin dashboard</h1>
          <p>Platform-wide QR activity and operational review.</p>
        </div>
        <div className="button-row">
          <button type="button" onClick={() => load()}>
            <RefreshCcw aria-hidden="true" />
            Refresh
          </button>
          <button type="button" onClick={logout}>
            <LogOut aria-hidden="true" />
            Logout
          </button>
        </div>
      </header>
      {error ? <p className="error">{error}</p> : null}
      <AdminSummaryCards summary={summary} />
      <div className="admin-grid">
        <AdminScansChart points={points} />
        <AdminRecentScansTable summary={summary} />
      </div>
      <AdminQrLinksTable list={list} onSearch={(value) => load(value)} />
    </main>
  );
}

