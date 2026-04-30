import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { QrDetailsPanel } from "./QrDetailsPanel";
import type { QrLink } from "../lib/api";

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
  style: { theme: "cat", foreground: "#111827", background: "#fff7ed", accent: "#f97316" }
};

describe("QrDetailsPanel", () => {
  it("renders empty state", () => {
    render(<QrDetailsPanel link={null} onUpdate={vi.fn()} onDelete={vi.fn()} />);

    expect(screen.getByText("No QR selected")).toBeInTheDocument();
  });

  it("updates and deletes selected links", async () => {
    const user = userEvent.setup();
    const onUpdate = vi.fn().mockResolvedValue(undefined);
    const onDelete = vi.fn().mockResolvedValue(undefined);
    render(<QrDetailsPanel link={link} managementKey="owner-key" onUpdate={onUpdate} onDelete={onDelete} />);

    await user.clear(screen.getByLabelText("Update destination"));
    await user.type(screen.getByLabelText("Update destination"), "https://new-url.com");
    await user.click(screen.getByRole("button", { name: "Update" }));
    await user.click(screen.getByRole("button", { name: "Delete QR" }));

    expect(onUpdate).toHaveBeenCalledWith("https://new-url.com");
    expect(onDelete).toHaveBeenCalled();
  });

  it("does not show success when update fails", async () => {
    const user = userEvent.setup();
    const onUpdate = vi.fn().mockRejectedValue(new Error("Valid management key is required"));
    render(<QrDetailsPanel link={link} managementKey="owner-key" onUpdate={onUpdate} onDelete={vi.fn()} />);

    await user.clear(screen.getByLabelText("Update destination"));
    await user.type(screen.getByLabelText("Update destination"), "https://fetchie.ai/");
    await user.click(screen.getByRole("button", { name: "Update" }));

    expect(await screen.findByText("Valid management key is required")).toBeInTheDocument();
    expect(screen.queryByText("Destination updated.")).not.toBeInTheDocument();
  });
});
