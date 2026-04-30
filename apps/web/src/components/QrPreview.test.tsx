import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { QrPreview } from "./QrPreview";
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

describe("QrPreview", () => {
  it("renders empty state", () => {
    render(<QrPreview link={null} />);

    expect(screen.getByText("Create a QR to preview")).toBeInTheDocument();
  });

  it("renders generated image and download action", () => {
    render(<QrPreview link={link} />);

    expect(screen.getByAltText("QR code for http://test/r/abc123")).toHaveAttribute(
      "src",
      "/api/qr/abc123/image"
    );
    expect(screen.getByRole("link", { name: "PNG" })).toHaveAttribute("download", "abc123.png");
  });
});

