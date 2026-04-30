import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AnalyticsPanel } from "./AnalyticsPanel";

describe("AnalyticsPanel", () => {
  it("renders scan total and daily rows", () => {
    render(
      <AnalyticsPanel
        analytics={{
          token: "abc123",
          total_scans: 3,
          scans_by_day: [{ date: "2026-04-29", count: 3 }]
        }}
      />
    );

    expect(screen.getByText("3 total scans")).toBeInTheDocument();
    expect(screen.getByText("2026-04-29")).toBeInTheDocument();
  });
});

