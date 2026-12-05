import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { GameBadge, GameButton, GameModal, PageHeader, ProgressBar } from "./GameUI";

describe("GameUI accessibility", () => {
  it("exposes progress as an accessible, clamped progressbar", () => {
    render(<ProgressBar value={150} max={100} label="Troops trained" />);
    const bar = screen.getByRole("progressbar", { name: "Troops trained" });
    expect(bar).toHaveAttribute("aria-valuenow", "100");
    expect(bar).toHaveAttribute("aria-valuemin", "0");
  });

  it("handles a zero or negative value", () => {
    render(<ProgressBar value={-5} />);
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "0");
  });

  it("renders buttons as type=button and honours disabled", async () => {
    const onClick = vi.fn();
    render(<GameButton onClick={onClick} disabled>Attack</GameButton>);
    const btn = screen.getByRole("button", { name: "Attack" });
    expect(btn).toHaveAttribute("type", "button");
    await userEvent.click(btn);
    expect(onClick).not.toHaveBeenCalled();
  });

  it("calls onClick for an enabled button", async () => {
    const onClick = vi.fn();
    render(<GameButton onClick={onClick}>Go</GameButton>);
    await userEvent.click(screen.getByRole("button", { name: "Go" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("shows a labelled modal dialog that can be closed", async () => {
    const onClose = vi.fn();
    render(<GameModal open onClose={onClose} title="Confirm"><p>Body</p></GameModal>);
    expect(screen.getByRole("dialog", { name: "Confirm" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Close modal" }));
    expect(onClose).toHaveBeenCalled();
  });

  it("does not render a closed modal", () => {
    render(<GameModal open={false} onClose={() => {}} title="Hidden">x</GameModal>);
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("renders breadcrumbs inside a labelled nav landmark", () => {
    render(
      <MemoryRouter>
        <PageHeader title="Dash" breadcrumbs={[{ label: "Home", to: "/" }, { label: "Dash" }]} />
      </MemoryRouter>,
    );
    expect(screen.getByRole("navigation", { name: "Breadcrumb" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Dash" })).toBeInTheDocument();
  });

  it("renders badges", () => {
    render(<GameBadge tone="green">Ready</GameBadge>);
    expect(screen.getByText("Ready")).toBeInTheDocument();
  });
});
