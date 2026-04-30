import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { QrCreateForm } from "./QrCreateForm";

describe("QrCreateForm", () => {
  it("submits URL, expiration, and style", async () => {
    const user = userEvent.setup();
    const onCreate = vi.fn().mockResolvedValue({ token: "abc123" });
    render(<QrCreateForm onCreate={onCreate} />);

    await user.clear(screen.getByLabelText("Destination URL"));
    await user.type(screen.getByLabelText("Destination URL"), "https://example.com");
    await user.click(screen.getByRole("button", { name: "Create QR" }));

    expect(onCreate).toHaveBeenCalledWith(
      expect.objectContaining({
        url: "https://example.com",
        style: expect.objectContaining({ theme: "cat" })
      })
    );
  });

  it("shows validation when URL is empty", async () => {
    const user = userEvent.setup();
    const onCreate = vi.fn();
    render(<QrCreateForm onCreate={onCreate} />);

    await user.clear(screen.getByLabelText("Destination URL"));
    await user.click(screen.getByRole("button", { name: "Create QR" }));

    expect(screen.getByText("Enter a URL before creating a QR code.")).toBeInTheDocument();
    expect(onCreate).not.toHaveBeenCalled();
  });
});

