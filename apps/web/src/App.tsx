import { useEffect, useState } from "react";
import { Cat, Shield } from "lucide-react";
import "./styles/globals.css";
import { AnalyticsPanel } from "./components/AnalyticsPanel";
import { QrCreateForm } from "./components/QrCreateForm";
import { QrDetailsPanel } from "./components/QrDetailsPanel";
import { QrHistoryTable } from "./components/QrHistoryTable";
import { QrPreview } from "./components/QrPreview";
import { createQr, deleteQr, getAnalytics, getQr, QrAnalytics, QrLink, updateQr } from "./lib/api";
import { loadLinks, saveLink, StoredQrLink, updateStoredLink } from "./lib/storage";
import { AdminDashboardPage } from "./pages/AdminDashboardPage";
import { AdminLoginPage } from "./pages/AdminLoginPage";

export function App() {
  const isAdminRoute = window.location.pathname.startsWith("/admin");
  const [adminAuthed, setAdminAuthed] = useState(window.location.pathname === "/admin");
  if (isAdminRoute) {
    return adminAuthed ? (
      <AdminDashboardPage onLoggedOut={() => setAdminAuthed(false)} />
    ) : (
      <AdminLoginPage onLoggedIn={() => setAdminAuthed(true)} />
    );
  }
  return <QrWorkspace />;
}

export function QrWorkspace() {
  const [links, setLinks] = useState<StoredQrLink[]>(() => loadLinks());
  const [selected, setSelected] = useState<StoredQrLink | null>(links[0] ?? null);
  const [analytics, setAnalytics] = useState<QrAnalytics | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function refreshAnalytics(link: QrLink | null) {
    if (!link) {
      setAnalytics(null);
      return;
    }
    try {
      setAnalytics(await getAnalytics(link.token));
    } catch {
      setAnalytics(null);
    }
  }

  async function syncStoredLink(link: StoredQrLink) {
    try {
      const latest = await getQr(link.token);
      const next = updateStoredLink({
        ...latest,
        management_key: link.management_key ?? latest.management_key ?? null
      });
      const refreshed = next.find((item) => item.token === latest.token) ?? null;
      setLinks(next);
      setSelected((current) => (current?.token === latest.token ? refreshed : current));
      await refreshAnalytics(latest);
    } catch {
      await refreshAnalytics(link);
    }
  }

  useEffect(() => {
    if (!selected) {
      setAnalytics(null);
      return;
    }
    void syncStoredLink(selected);
  }, [selected?.token]);

  async function handleCreate(input: Parameters<typeof createQr>[0]) {
    const created = await createQr(input);
    const next = saveLink(created);
    setLinks(next);
    setSelected(next[0]);
    await refreshAnalytics(created);
    return created;
  }

  async function handleUpdate(url: string) {
    if (!selected) return;
    setError(null);
    try {
      const updated = await updateQr(selected.token, { url }, selected.management_key);
      const next = updateStoredLink(updated);
      setLinks(next);
      setSelected(next.find((item) => item.token === updated.token) ?? null);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unable to update QR code.";
      setError(message);
      throw new Error(message);
    }
  }

  async function handleDelete() {
    if (!selected) return;
    setError(null);
    try {
      await deleteQr(selected.token, selected.management_key);
      const updated = { ...selected, status: "deleted" };
      const next = updateStoredLink(updated);
      setLinks(next);
      setSelected(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to delete QR code.");
    }
  }

  function handleSelect(link: StoredQrLink) {
    if (selected?.token === link.token) {
      void syncStoredLink(link);
      return;
    }
    setSelected(link);
  }

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="/">
          <Cat aria-hidden="true" />
          <span>CatQR Studio</span>
        </a>
        <a className="admin-link" href="/admin">
          <Shield aria-hidden="true" />
          Admin
        </a>
      </header>
      <section className="hero-workspace">
        <div>
          <h1>Dynamic QR codes with a softer edge.</h1>
          <p>Create a short URL, keep the QR image stable, and change the destination whenever the owner key allows it.</p>
        </div>
      </section>
      {error ? <p className="error page-error">{error}</p> : null}
      <section className="workspace-grid">
        <QrCreateForm onCreate={handleCreate} />
        <QrPreview link={selected} />
        <QrDetailsPanel
          link={selected}
          managementKey={selected?.management_key}
          onUpdate={handleUpdate}
          onDelete={handleDelete}
        />
      </section>
      <section className="secondary-grid">
        <AnalyticsPanel analytics={analytics} />
        <QrHistoryTable links={links} onSelect={handleSelect} />
      </section>
    </main>
  );
}
