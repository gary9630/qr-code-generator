export type AdminUser = {
  id: number;
  email: string;
  last_login_at: string | null;
};

export type AdminSummary = {
  total_links: number;
  active_links: number;
  deleted_links: number;
  expired_links: number;
  total_scans: number;
  scans_today: number;
  top_links_by_scan_count: Array<{ token: string; normalized_url: string; scan_count: number }>;
};

export type AdminQrList = {
  items: Array<{
    token: string;
    normalized_url: string;
    status: string;
    expires_at: string | null;
    created_at: string;
    updated_at: string;
  }>;
  total: number;
  page: number;
  page_size: number;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    },
    ...init
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body?.detail?.message ?? `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function adminLogin(input: { email: string; password: string }) {
  return request<{ user: AdminUser }>("/api/admin/auth/login", {
    method: "POST",
    body: JSON.stringify(input)
  });
}

export function adminLogout() {
  return request<{ ok: boolean }>("/api/admin/auth/logout", { method: "POST" });
}

export function getAdminMe() {
  return request<AdminUser>("/api/admin/auth/me");
}

export function getAdminAnalyticsSummary() {
  return request<AdminSummary>("/api/admin/analytics/summary");
}

export function getAdminScansByDay(range: { from: string; to: string }) {
  return request<Array<{ date: string; count: number }>>(
    `/api/admin/analytics/scans-by-day?from=${range.from}&to=${range.to}`
  );
}

export function getAdminQrLinks(filters: { status?: string; search?: string; page?: number } = {}) {
  const params = new URLSearchParams();
  if (filters.status) params.set("status", filters.status);
  if (filters.search) params.set("search", filters.search);
  if (filters.page) params.set("page", String(filters.page));
  const suffix = params.toString() ? `?${params}` : "";
  return request<AdminQrList>(`/api/admin/qr${suffix}`);
}

