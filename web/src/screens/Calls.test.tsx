// Calls screen tests — run against the REAL captured API fixtures via MSW.
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { http, HttpResponse } from "msw";
import { server, fixtures } from "../test/server";
import { API_BASE } from "../lib/api";
import { useCall } from "../store/useCall";
import { useSession } from "../store/useSession";
import Calls from "./Calls";

function renderCalls() {
  return render(
    <MemoryRouter>
      <Calls />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  useSession.getState().setUser({ userId: 6, name: "Sarah" });
  useCall.getState().reset();
});

describe("Calls", () => {
  it("renders the call log from the live fixture, newest first and expanded", async () => {
    renderCalls();

    // Newest completed call (call_id 15) is expanded: summary + SBAR note.
    expect(
      await screen.findByText(
        "The caller reported having a cold. The assistant advised rest.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByText("NOTE FOR YOUR DOCTOR")).toBeInTheDocument();
    expect(screen.getByText("SITUATION")).toBeInTheDocument();
    expect(screen.getByText("BACKGROUND")).toBeInTheDocument();
    expect(screen.getByText("ASSESSMENT")).toBeInTheDocument();
    expect(screen.getByText("RECOMMENDATION")).toBeInTheDocument();
    expect(screen.getByText("Caller reports having a cold.")).toBeInTheDocument();
    expect(
      screen.getByText("Flagged for illness (red) and sleep (amber) prior to call."),
    ).toBeInTheDocument();
    expect(screen.getByText("READY FOR YOUR GP")).toBeInTheDocument();
    // We never claim it was sent.
    expect(screen.queryByText(/SENT TO YOUR GP/)).not.toBeInTheDocument();

    // All fixture calls are verify → "Check-in call". Summary-less queued
    // attempts collapse to a single card (2 completed + 1 queued = 3).
    const completed = fixtures.callsSarah.calls.filter(
      (c) => c.summary !== null,
    ).length;
    expect(screen.getAllByText("Check-in call")).toHaveLength(completed + 1);

    // Orders fixture renders with confirmations (item capitalised).
    expect(screen.getByText("Repeat prescription")).toBeInTheDocument();
    expect(screen.getByText("Blood pressure test kit")).toBeInTheDocument();
    expect(screen.getByText("CONF #BX-74FRHO")).toBeInTheDocument();
    expect(screen.getByText("CONF #BX-5HJU6Y")).toBeInTheDocument();

    // Guardian line panel — Sarah's persona phone is a pretend +1555 number,
    // so she gets the add-your-mobile hint instead of a dead call button.
    expect(screen.getByText("+1 478 758 8446")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Call me now" })).toBeNull();
    expect(
      screen.getByText(/Add your real mobile in sign-up to get calls/),
    ).toBeInTheDocument();
  });

  it("shows queued calls as QUEUED with no doctor note", async () => {
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // The fixture's three summary-less queued attempts dedupe to one card.
    expect(screen.getAllByText("QUEUED")).toHaveLength(1);
    // Only the expanded completed call shows a note so far.
    expect(screen.getAllByText("NOTE FOR YOUR DOCTOR")).toHaveLength(1);
  });

  it("expands a collapsed completed call on tap", async () => {
    const user = userEvent.setup();
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // The older completed call (call_id 12) is collapsed behind a chevron row.
    // Collapsed rows, newest first: queued 14, quick chat 13, completed 12.
    expect(
      screen.queryByText(/Sarah reported having a cold this week/),
    ).not.toBeInTheDocument();
    await user.click(screen.getAllByText("See what was said")[2]);
    expect(
      screen.getByText(/Sarah reported having a cold this week/),
    ).toBeInTheDocument();
    expect(screen.getAllByText("NOTE FOR YOUR DOCTOR")).toHaveLength(2);
    // Its transcript renders as bubbles too — speaker turns were on one line.
    expect(
      screen.getByText(/Funny you should call, I have actually come down with a cold/),
    ).toBeInTheDocument();
  });

  it("expands a quick chat with no summary to transcript bubbles", async () => {
    const user = userEvent.setup();
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // The quick chat (call_id 13) has a transcript but no summary — it used
    // to be a dead row; now it opens like everything else.
    expect(screen.getByText("Quick chat")).toBeInTheDocument();
    expect(
      screen.queryByText("How are you feeling today?"),
    ).not.toBeInTheDocument();
    await user.click(screen.getAllByText("See what was said")[1]);

    // Guardian on the left, caller on the right.
    const agent = screen.getByText("How are you feeling today?");
    const caller = screen.getByText(
      "A bit tired but okay, my cold is nearly gone now.",
    );
    expect(agent).toHaveAttribute("data-speaker", "agent");
    expect(caller).toHaveAttribute("data-speaker", "user");
    // No doctor note claimed for a bare chat.
    expect(screen.getAllByText("NOTE FOR YOUR DOCTOR")).toHaveLength(1);
  });

  it("expands a call with nothing recorded to a friendly line", async () => {
    const user = userEvent.setup();
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // The queued attempt (call_id 14) has no transcript and no summary.
    await user.click(screen.getAllByText("See what was said")[0]);
    expect(
      screen.getByText("No conversation was recorded for this call."),
    ).toBeInTheDocument();
  });

  it("collapses the auto-expanded newest call when its header is tapped", async () => {
    const user = userEvent.setup();
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // Newest call (15) opens expanded; tapping its header row closes it.
    const summary = "The caller reported having a cold. The assistant advised rest.";
    expect(screen.getByText(summary)).toBeInTheDocument();
    await user.click(
      screen.getAllByRole("button", { name: /Check-in call/, expanded: true })[0],
    );
    await vi.waitFor(() =>
      expect(screen.queryByText(summary)).not.toBeInTheDocument(),
    );
  });

  it("shows a friendly empty state when there are no calls", async () => {
    server.use(
      http.get(`${API_BASE}/calls/:id`, () =>
        HttpResponse.json({ user_id: 6, calls: [] }),
      ),
    );
    renderCalls();

    expect(await screen.findByText("No calls yet")).toBeInTheDocument();
    expect(
      screen.getByText(
        "When your guardian checks in, the story of each call lands here.",
      ),
    ).toBeInTheDocument();
    // Guardian panel still shows.
    expect(screen.getByText("+1 478 758 8446")).toBeInTheDocument();
  });

  it("shows a plain error with retry when the call log fails", async () => {
    server.use(
      http.get(`${API_BASE}/calls/:id`, () =>
        HttpResponse.json({ detail: "boom" }, { status: 500 }),
      ),
    );
    renderCalls();

    expect(
      await screen.findByText("We couldn't load your calls. Please try again."),
    ).toBeInTheDocument();
    expect(screen.getByText("Try again")).toBeInTheDocument();
  });

  it("renders SMS bubbles with kind labels, status chips and a tappable link", async () => {
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // All three fixture texts show as bubbles in the feed. The newest one is
    // under 24h old, so its body ALSO appears in the "New message" strip.
    const [payment, invite, letter] = fixtures.messagesSarah.messages;
    expect(screen.getAllByText(payment.body)).toHaveLength(2);
    expect(screen.getByText(invite.body)).toBeInTheDocument();
    expect(screen.getByText(letter.body)).toBeInTheDocument();

    // The fresh-message strip sits at the top of the screen.
    expect(screen.getByText("NEW MESSAGE FROM DARWIN")).toBeInTheDocument();

    // Kind eyebrows.
    expect(screen.getByText("TEXT · PAYMENT LINK")).toBeInTheDocument();
    expect(screen.getByText("TEXT · CALENDAR INVITE")).toBeInTheDocument();
    expect(screen.getByText("TEXT · NOTE FOR YOUR GP")).toBeInTheDocument();

    // Status chips: two really sent, one delivered in-app (fake +1555 number).
    expect(screen.getAllByText("SENT")).toHaveLength(2);
    expect(screen.getByText("IN APP")).toBeInTheDocument();

    // The payment link is tappable and opens in a new tab.
    const pay = screen.getByRole("link", { name: "Pay now" });
    expect(pay).toHaveAttribute("href", payment.link);
    expect(pay).toHaveAttribute("target", "_blank");
    // A link-less text renders no anchor inside its bubble — just the body.
    expect(screen.queryByRole("link", { name: "Open the letter" })).toBeNull();
  }, 10_000);

  it("shows order status chips, prices and a Pay link built from the new fields", async () => {
    server.use(
      http.get(`${API_BASE}/orders/:id`, () =>
        HttpResponse.json({
          user_id: 6,
          orders: [
            {
              order_id: 9,
              item: "at-home HbA1c test kit",
              status: "pending",
              confirmation: "BX-PEND01",
              created_at: "2026-07-17T21:35:10+00:00",
              product_key: "hba1c_kit",
              price_pence: 3900,
              payment_link: "https://example.test/l/AbCd1234",
              paid_at: null,
            },
            {
              order_id: 8,
              item: "validated blood-pressure monitor",
              status: "paid",
              confirmation: "BX-PAID02",
              created_at: "2026-07-16T10:00:00+00:00",
              product_key: "bp_monitor",
              price_pence: 2499,
              payment_link: "https://example.test/l/EfGh5678",
              paid_at: "2026-07-16T10:05:00+00:00",
            },
            {
              order_id: 7,
              item: "vitamin D 10µg (90 tablets)",
              status: "confirmed",
              confirmation: "BX-CONF03",
              created_at: "2026-07-15T09:00:00+00:00",
              product_key: "vitamin_d",
              price_pence: 650,
              payment_link: null,
              paid_at: null,
            },
          ],
        }),
      ),
    );
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    // Chips: pending amber, paid green, confirmed green.
    expect(screen.getByText("WAITING FOR PAYMENT")).toBeInTheDocument();
    expect(screen.getByText("PAID")).toBeInTheDocument();
    expect(screen.getByText("CONFIRMED")).toBeInTheDocument();

    // Prices render as pounds (anchor on the order subtitle — the SMS bubble
    // body also mentions £39.00).
    expect(screen.getByText(/£39\.00 · Ordered/)).toBeInTheDocument();
    expect(screen.getByText(/£24\.99/)).toBeInTheDocument();
    expect(screen.getByText(/£6\.50/)).toBeInTheDocument();

    // Pending order gets a Pay link, paid order a receipt affordance.
    const pay = screen.getAllByRole("link", { name: "Pay now" });
    expect(
      pay.some((a) => a.getAttribute("href") === "https://example.test/l/AbCd1234"),
    ).toBe(true);
    expect(screen.getByRole("link", { name: "Receipt" })).toHaveAttribute(
      "href",
      "https://example.test/l/EfGh5678",
    );

    // Confirmation numbers still show.
    expect(screen.getByText("CONF #BX-PEND01")).toBeInTheDocument();
  }, 10_000);

  it("offers the doctor's-note PDF from the header area", async () => {
    renderCalls();
    const note = await screen.findByRole("link", {
      name: /Note for your doctor \(PDF\)/,
    });
    expect(note).toHaveAttribute("href", `${API_BASE}/gp-letter/6`);
    expect(note).toHaveAttribute("target", "_blank");
  });

  it("falls back to a friendly message when browser calling fails", async () => {
    const user = userEvent.setup();
    server.use(
      http.post(`${API_BASE}/realtime/webrtc-token`, () =>
        HttpResponse.json({ detail: "Voice isn't set up here." }, { status: 502 }),
      ),
    );
    renderCalls();
    await screen.findByText("READY FOR YOUR GP");

    await user.click(screen.getByText("Call from this browser instead"));
    expect(
      await screen.findByText(
        "Browser calling isn't available right now — the phone line still works.",
      ),
    ).toBeInTheDocument();
    // The screen survives — nothing crashed.
    expect(screen.getByText("+1 478 758 8446")).toBeInTheDocument();
  });

  it("Call me now POSTs /calls/now for a real-phone user and moves to ringing", async () => {
    // Presenter (user 9) has a real UK mobile in the seed fixture — the
    // phone-refresh fetch fills the session, so the call button appears.
    useSession.getState().setUser({ userId: 9, name: "You (Presenter)" });
    let dialed = 0;
    server.use(
      http.post(`${API_BASE}/calls/now`, () => {
        dialed += 1;
        return HttpResponse.json({
          call_id: 1,
          call_sid: "CA123",
          status: "initiated",
          to: "+447700900123",
        });
      }),
    );
    const user = userEvent.setup();
    renderCalls();

    const btn = await screen.findByRole("button", { name: "Call me now" });
    await user.click(btn);
    await vi.waitFor(() => expect(useCall.getState().status).toBe("ringing"));
    expect(dialed).toBe(1);
    // No fake tel: dead-click — the primary action really hit the backend.
    expect(useCall.getState().message).toContain("+447700900123");
  });

  it("shows the backend's plain-English error when the dial is refused", async () => {
    useSession.getState().setUser({ userId: 9, name: "You (Presenter)" });
    server.use(
      http.post(`${API_BASE}/calls/now`, () =>
        HttpResponse.json(
          {
            detail:
              "We can't ring that number from our line. Add your real mobile in sign-up to get calls.",
          },
          { status: 400 },
        ),
      ),
    );
    const user = userEvent.setup();
    renderCalls();

    await user.click(await screen.findByRole("button", { name: "Call me now" }));
    await vi.waitFor(() => expect(useCall.getState().status).toBe("error"));
    expect(useCall.getState().message).toContain("Add your real mobile");
    // The screen survives — nothing crashed.
    expect(screen.getByText("+1 478 758 8446")).toBeInTheDocument();
  });
});
