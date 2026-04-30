import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AdminSummaryCards } from "./AdminSummaryCards";

describe("AdminSummaryCards", () => {
  it("renders platform metrics", () => {
    render(
      <AdminSummaryCards
        summary={{
          total_links: 10,
          active_links: 8,
          deleted_links: 1,
          expired_links: 1,
          total_scans: 42,
          scans_today: 7,
          top_links_by_scan_count: []
        }}
      />
    );

    expect(screen.getByText("Total links")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
  });
});

