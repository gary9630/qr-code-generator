import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { AdminLoginPage } from "./AdminLoginPage";
import * as adminApi from "../lib/admin-api";

describe("AdminLoginPage", () => {
  it("calls login and reports success to parent", async () => {
    const user = userEvent.setup();
    vi.spyOn(adminApi, "adminLogin").mockResolvedValue({
      user: { id: 1, email: "admin@example.com", last_login_at: null }
    });
    const onLoggedIn = vi.fn();
    render(<AdminLoginPage onLoggedIn={onLoggedIn} />);

    await user.click(screen.getByRole("button", { name: "Sign in" }));

    expect(onLoggedIn).toHaveBeenCalled();
  });
});

