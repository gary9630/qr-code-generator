import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { QrHistoryTable } from "./QrHistoryTable";
import type { StoredQrLink } from "../lib/storage";

const link: StoredQrLink = {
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

describe("QrHistoryTable", () => {
  it("renders empty history", () => {
    render(<QrHistoryTable links={[]} onSelect={vi.fn()} />);

    expect(screen.getByText("No QR codes in this browser yet.")).toBeInTheDocument();
  });

  it("selects a stored link", async () => {
    const user = userEvent.setup();
    const onSelect = vi.fn();
    render(<QrHistoryTable links={[link]} onSelect={onSelect} />);

    await user.click(screen.getByRole("button", { name: "Select" }));

    expect(onSelect).toHaveBeenCalledWith(link);
  });
});

