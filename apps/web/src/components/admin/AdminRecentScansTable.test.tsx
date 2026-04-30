import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AdminRecentScansTable } from "./AdminRecentScansTable";

describe("AdminRecentScansTable", () => {
  it("renders top links", () => {
    render(
      <AdminRecentScansTable
        summary={{
          total_links: 1,
          active_links: 1,
          deleted_links: 0,
          expired_links: 0,
          total_scans: 3,
          scans_today: 3,
          top_links_by_scan_count: [{ token: "abc123", normalized_url: "https://example.com/", scan_count: 3 }]
        }}
      />
    );

    expect(screen.getByText("Top links")).toBeInTheDocument();
    expect(screen.getByText("abc123")).toBeInTheDocument();
  });
});

