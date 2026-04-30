import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AdminQrDetailDrawer } from "./AdminQrDetailDrawer";

describe("AdminQrDetailDrawer", () => {
  it("renders nothing without token", () => {
    const { container } = render(<AdminQrDetailDrawer />);
    expect(container).toBeEmptyDOMElement();
  });

  it("renders selected token", () => {
    render(<AdminQrDetailDrawer token="abc123" />);
    expect(screen.getByText("abc123")).toBeInTheDocument();
  });
});

