import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { AdminDashboardPage } from "./AdminDashboardPage";
import * as adminApi from "../lib/admin-api";

describe("AdminDashboardPage", () => {
  it("loads dashboard analytics and logs out", async () => {
    vi.spyOn(adminApi, "getAdminAnalyticsSummary").mockResolvedValue({
      total_links: 1,
      active_links: 1,
      deleted_links: 0,
      expired_links: 0,
      total_scans: 4,
      scans_today: 2,
      top_links_by_scan_count: [{ token: "abc123", normalized_url: "https://example.com/", scan_count: 4 }]
    });
    vi.spyOn(adminApi, "getAdminScansByDay").mockResolvedValue([{ date: "2026-04-29", count: 4 }]);
    vi.spyOn(adminApi, "getAdminQrLinks").mockResolvedValue({
      total: 1,
      page: 1,
      page_size: 25,
      items: [
        {
          token: "abc123",
          normalized_url: "https://example.com/",
          status: "active",
          expires_at: null,
          created_at: "2026-04-29T00:00:00Z",
          updated_at: "2026-04-29T00:00:00Z"
        }
      ]
    });
    vi.spyOn(adminApi, "adminLogout").mockResolvedValue({ ok: true });
    const onLoggedOut = vi.fn();
    const user = userEvent.setup();

    render(<AdminDashboardPage onLoggedOut={onLoggedOut} />);

    await waitFor(() => expect(screen.getAllByText("abc123").length).toBeGreaterThan(0));
    await user.click(screen.getByRole("button", { name: "Logout" }));

    expect(onLoggedOut).toHaveBeenCalled();
  });
});
