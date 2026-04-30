import { render, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { QrWorkspace } from "./App";
import type { QrAnalytics, QrLink } from "./lib/api";
import { getAnalytics, getQr } from "./lib/api";
import { saveLink } from "./lib/storage";

vi.mock("./lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./lib/api")>();
  return {
    ...actual,
    createQr: vi.fn(),
    deleteQr: vi.fn(),
    getAnalytics: vi.fn(),
    getQr: vi.fn(),
    updateQr: vi.fn()
  };
});

const staleLink: QrLink = {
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

const freshLink: QrLink = {
  ...staleLink,
  original_url: "https://fetchie.ai/",
  normalized_url: "https://fetchie.ai/",
  updated_at: "2026-04-29T00:01:00Z",
  management_key: null
};

const analytics: QrAnalytics = {
  token: "abc123",
  total_scans: 0,
  scans_by_day: []
};

beforeEach(() => {
  window.localStorage.clear();
  vi.mocked(getQr).mockReset();
  vi.mocked(getAnalytics).mockReset();
});

describe("QrWorkspace", () => {
  it("refreshes stored selected links from the API on load", async () => {
    saveLink(staleLink);
    vi.mocked(getQr).mockResolvedValue(freshLink);
    vi.mocked(getAnalytics).mockResolvedValue(analytics);

    render(<QrWorkspace />);

    await waitFor(() => {
      expect(screen.getAllByText("https://fetchie.ai/")).toHaveLength(2);
    });

    expect(getQr).toHaveBeenCalledWith("abc123");
    expect(within(screen.getByRole("table")).getByText("https://fetchie.ai/")).toBeInTheDocument();
    expect(screen.queryByText("https://example.com/")).not.toBeInTheDocument();
    expect(JSON.parse(window.localStorage.getItem("catqr.links") ?? "[]")[0]).toMatchObject({
      management_key: "owner-key",
      normalized_url: "https://fetchie.ai/"
    });
  });
});
