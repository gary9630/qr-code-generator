import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AdminScansChart } from "./AdminScansChart";

describe("AdminScansChart", () => {
  it("renders chart labels", () => {
    render(<AdminScansChart points={[{ date: "2026-04-29", count: 4 }]} />);

    expect(screen.getByText("Scans by day")).toBeInTheDocument();
    expect(screen.getByText("04-29")).toBeInTheDocument();
  });
});

