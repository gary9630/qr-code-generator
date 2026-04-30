import { afterEach, describe, expect, it, vi } from "vitest";
import { createQr, deleteQr, getQrImageUrl, updateQr } from "./api";

const qrResponse = {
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
  management_key: "secret"
};

afterEach(() => {
  vi.restoreAllMocks();
});

describe("api client", () => {
  it("creates QR codes with JSON payloads", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: () => Promise.resolve(qrResponse) });
    vi.stubGlobal("fetch", fetchMock);

    const result = await createQr({
      url: "https://example.com",
      style: { theme: "cat", foreground: "#111827", background: "#fff7ed", accent: "#f97316" }
    });

    expect(result.token).toBe("abc123");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/qr/create",
      expect.objectContaining({ method: "POST", credentials: "include" })
    );
  });

  it("sends management key for protected updates and deletes", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: () => Promise.resolve(qrResponse) });
    vi.stubGlobal("fetch", fetchMock);

    await updateQr("abc123", { url: "https://new-url.com" }, "owner-key");
    await deleteQr("abc123", "owner-key");

    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      "/api/qr/abc123",
      expect.objectContaining({
        headers: expect.objectContaining({
          "Content-Type": "application/json",
          "X-QR-Management-Key": "owner-key"
        })
      })
    );
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      "/api/qr/abc123",
      expect.objectContaining({ method: "DELETE" })
    );
  });

  it("builds image URLs", () => {
    expect(getQrImageUrl("abc123")).toBe("/api/qr/abc123/image");
  });
});
