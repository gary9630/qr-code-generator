import type { QrLink } from "./api";

const KEY = "catqr.links";

export type StoredQrLink = QrLink & {
  management_key: string | null;
};

export function loadLinks(): StoredQrLink[] {
  try {
    return JSON.parse(window.localStorage.getItem(KEY) ?? "[]") as StoredQrLink[];
  } catch {
    return [];
  }
}

export function saveLink(link: QrLink): StoredQrLink[] {
  const existing = loadLinks().filter((item) => item.token !== link.token);
  const stored: StoredQrLink = {
    ...link,
    management_key: link.management_key ?? null
  };
  const next = [stored, ...existing].slice(0, 20);
  window.localStorage.setItem(KEY, JSON.stringify(next));
  return next;
}

export function updateStoredLink(link: QrLink): StoredQrLink[] {
  const existing = loadLinks();
  const previous = existing.find((item) => item.token === link.token);
  const next = [
    { ...link, management_key: previous?.management_key ?? link.management_key ?? null },
    ...existing.filter((item) => item.token !== link.token)
  ];
  window.localStorage.setItem(KEY, JSON.stringify(next));
  return next;
}
