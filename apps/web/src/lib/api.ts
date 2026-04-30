export type QrStyle = {
  theme: "classic" | "cat";
  foreground: string;
  background: string;
  accent: string;
};

export type QrLink = {
  token: string;
  short_url: string;
  qr_code_url: string;
  original_url: string;
  normalized_url: string;
  status: string;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
  style: QrStyle;
  management_key?: string | null;
};

export type QrAnalytics = {
  token: string;
  total_scans: number;
  scans_by_day: Array<{ date: string; count: number }>;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = {
    "Content-Type": "application/json",
    ...(init?.headers ?? {})
  };
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: "include",
    headers
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body?.detail?.message ?? `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function createQr(input: { url: string; expires_at?: string | null; style: QrStyle }) {
  return request<QrLink>("/api/qr/create", {
    method: "POST",
    body: JSON.stringify(input)
  });
}

export function getQr(token: string) {
  return request<QrLink>(`/api/qr/${token}`);
}

export function updateQr(
  token: string,
  input: { url?: string; expires_at?: string | null; style?: QrStyle },
  managementKey?: string | null
) {
  return request<QrLink>(`/api/qr/${token}`, {
    method: "PATCH",
    headers: managementKey ? { "X-QR-Management-Key": managementKey } : undefined,
    body: JSON.stringify(input)
  });
}

export function deleteQr(token: string, managementKey?: string | null) {
  return request<{ token: string; status: string }>(`/api/qr/${token}`, {
    method: "DELETE",
    headers: managementKey ? { "X-QR-Management-Key": managementKey } : undefined
  });
}

export function getAnalytics(token: string) {
  return request<QrAnalytics>(`/api/qr/${token}/analytics`);
}

export function getQrImageUrl(token: string) {
  return `${API_BASE}/api/qr/${token}/image`;
}
