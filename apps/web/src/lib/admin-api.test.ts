import { afterEach, describe, expect, it, vi } from "vitest";
import { adminLogin, getAdminQrLinks, getAdminScansByDay } from "./admin-api";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("admin api client", () => {
  it("logs in with credentials", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ user: { id: 1, email: "admin@example.com", last_login_at: null } })
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await adminLogin({ email: "admin@example.com", password: "change-me" });

    expect(result.user.email).toBe("admin@example.com");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/admin/auth/login",
      expect.objectContaining({ method: "POST", credentials: "include" })
    );
  });

  it("builds analytics and QR list query strings", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: () => Promise.resolve([]) })
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve({ items: [], total: 0, page: 1, page_size: 25 })
      });
    vi.stubGlobal("fetch", fetchMock);

    await getAdminScansByDay({ from: "2026-04-01", to: "2026-04-30" });
    await getAdminQrLinks({ status: "active", search: "example" });

    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      "/api/admin/analytics/scans-by-day?from=2026-04-01&to=2026-04-30",
      expect.any(Object)
    );
    expect(String(fetchMock.mock.calls[1][0])).toContain("/api/admin/qr?status=active&search=example");
  });
});

