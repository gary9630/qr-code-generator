import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { AdminQrLinksTable } from "./AdminQrLinksTable";

describe("AdminQrLinksTable", () => {
  it("renders rows and forwards search input", async () => {
    const user = userEvent.setup();
    const onSearch = vi.fn();
    render(
      <AdminQrLinksTable
        onSearch={onSearch}
        list={{
          total: 1,
          page: 1,
          page_size: 25,
          items: [
            {
              token: "abc123",
              normalized_url: "https://example.com/",
              status: "active",
              expires_at: null,
              created_at: "2026-04-29T00:00:00Z",
              updated_at: "2026-04-29T00:00:00Z"
            }
          ]
        }}
      />
    );

    expect(screen.getByText("abc123")).toBeInTheDocument();
    await user.type(screen.getByPlaceholderText("Search token or URL"), "abc");
    expect(onSearch).toHaveBeenLastCalledWith("abc");
  });
});

