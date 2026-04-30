import { beforeEach, describe, expect, it } from "vitest";
import { loadLinks, saveLink, updateStoredLink } from "./storage";
import type { QrLink } from "./api";

const link: QrLink = {
  token: "abc123",
  short_url: "http://test/r/abc123",
  qr_code_url: "http://test/api/qr/abc123/image",
  original_url: "https://example.com",
  normalized_url: "https://example.com/",
  status: "active",
  expires_at: null,
  created_at: "2026-04-29T00:00:00Z",
  updated_at: "2026-04-29T00:00:00Z",
  style: { theme: "cat", foreground: "#111827", background: "#fff7ed", accent: "#f97316" },
  management_key: "owner-key"
};

beforeEach(() => {
  window.localStorage.clear();
});

describe("storage", () => {
  it("saves created links with management key", () => {
    saveLink(link);

    expect(loadLinks()[0].management_key).toBe("owner-key");
  });

  it("preserves management key when updating metadata", () => {
    saveLink(link);
    updateStoredLink({ ...link, normalized_url: "https://new-url.com/", management_key: null });

    const [updated] = loadLinks();
    expect(updated.normalized_url).toBe("https://new-url.com/");
    expect(updated.management_key).toBe("owner-key");
  });
});
