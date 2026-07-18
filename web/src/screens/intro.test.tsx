// Intro flow tests: Welcome (carousel + navigation) and SignUp (create user).
import { beforeEach, describe, expect, it } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import Welcome from "./Welcome";
import SignUp from "./SignUp";
import { useSession } from "../store/useSession";

function renderIntro(initial: string) {
  return render(
    <MemoryRouter initialEntries={[initial]}>
      <Routes>
        <Route path="/welcome" element={<Welcome />} />
        <Route path="/signup" element={<SignUp />} />
        <Route path="/connect" element={<div>connect probe</div>} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  useSession.getState().signOut();
});

describe("Welcome", () => {
  it("renders the hero headline and value rows", () => {
    renderIntro("/welcome");
    expect(screen.getByText("We see it coming, before you feel it.")).toBeInTheDocument();
    expect(screen.getByText("YOUR HEALTH GUARDIAN")).toBeInTheDocument();
    expect(screen.getByText("Your watch and phone already know")).toBeInTheDocument();
    expect(screen.getByText("Every alert backed by research")).toBeInTheDocument();
  });

  it("tapping a dot swaps the hero slide", async () => {
    const user = userEvent.setup();
    renderIntro("/welcome");
    await user.click(screen.getByRole("button", { name: "Go to slide 2" }));
    expect(screen.getByText("A real call when something drifts.")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Go to slide 3" }));
    expect(
      screen.getByText("Backed by research, honest about limits."),
    ).toBeInTheDocument();
  });

  it("Get started navigates to /signup", async () => {
    const user = userEvent.setup();
    renderIntro("/welcome");
    await user.click(screen.getByRole("button", { name: "Get started" }));
    expect(screen.getByText("Set up your Darwin")).toBeInTheDocument();
  });

  it("Try a demo person navigates to /connect without a session", async () => {
    const user = userEvent.setup();
    renderIntro("/welcome");
    await user.click(screen.getByRole("button", { name: "Try a demo person" }));
    expect(screen.getByText("connect probe")).toBeInTheDocument();
    expect(useSession.getState().userId).toBeNull();
  });
});

describe("SignUp", () => {
  it("keeps the CTA disabled until a name is typed", async () => {
    const user = userEvent.setup();
    renderIntro("/signup");
    const cta = screen.getByRole("button", { name: "Create my Darwin" });
    expect(cta).toBeDisabled();
    await user.type(screen.getByLabelText("YOUR NAME"), "Priya");
    expect(cta).toBeEnabled();
  });

  it("creates the user, stores the session and navigates to /connect", async () => {
    const user = userEvent.setup();
    renderIntro("/signup");
    await user.type(screen.getByLabelText("YOUR NAME"), "Priya");
    await user.type(screen.getByLabelText("MOBILE NUMBER"), "+44 7700 900123");
    await user.click(screen.getByRole("button", { name: "Create my Darwin" }));

    await waitFor(() => {
      expect(useSession.getState().userId).toBe(99);
    });
    expect(useSession.getState().name).toBe("Priya");
    expect(useSession.getState().onboarded).toBe(true);
    expect(screen.getByText("connect probe")).toBeInTheDocument();
  });
});
