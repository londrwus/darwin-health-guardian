// Calls — v3 "Litmus", 1:1 from design-assets/exports/calls-v3.jsx.
// Call log (expandable doctor notes) → guardian's line gradient panel →
// browser-call ghost row → order cards.
import { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { api } from "../lib/api";
import type {
  CallLogEntry,
  ClinicianSummary,
  Message,
  Order,
  RiskLevel,
} from "../lib/types";
import { dateTime, pounds } from "../lib/format";
import { startBrowserCall, type BrowserCall } from "../lib/webrtc";
import { useCall } from "../store/useCall";
import { useSession } from "../store/useSession";
import { Header, Screen } from "../components/AppShell";
import Backstage from "../components/Backstage";
import { GradientPanel, HeroEyebrow } from "../components/GradientPanel";
import { Card, Divider, PillButton, StatusTag, font } from "../components/kit";
import { EASE_OUT, Pop, Reveal, revealDelay } from "../components/motion";

const KIND_TITLE: Record<string, string> = {
  verify: "Check-in call",
  onboarding: "Welcome interview",
  now: "Quick chat",
};

const GUARDIAN_NUMBER: string =
  (import.meta.env.VITE_GUARDIAN_NUMBER as string | undefined) ??
  "+1 478 758 8446";

const VOICE_FAIL_MESSAGE =
  "Browser calling isn't available right now — the phone line still works.";

/** Demo personas carry pretend +1555 numbers — we can't really ring those. */
function isFakePhone(phone: string | null): boolean {
  return phone != null && phone.replace(/[^+\d]/g, "").startsWith("+1555");
}

/** Plain-English labels for SMS kinds (mono eyebrow inside the bubble). */
const SMS_KIND_LABEL: Record<string, string> = {
  payment_link: "PAYMENT LINK",
  gp_letter_link: "NOTE FOR YOUR GP",
  calendar_invite: "CALENDAR INVITE",
  evidence_link: "THE RESEARCH",
  recap: "RECAP",
};

/** Friendly text for the tappable link inside an SMS bubble. */
const SMS_LINK_LABEL: Record<string, string> = {
  payment_link: "Pay now",
  gp_letter_link: "Open the letter",
  calendar_invite: "Add to calendar",
  evidence_link: "Read the research",
  recap: "Open link",
};

/** One SMS the guardian texted you — a compact received-message bubble. */
function SmsBubble({ message }: { message: Message }) {
  const eyebrow = SMS_KIND_LABEL[message.kind] ?? "TEXT MESSAGE";
  const when = dateTime(message.created_at);
  return (
    <div style={{ display: "flex", justifyContent: "flex-start", paddingRight: 36 }}>
      <div
        style={{
          backgroundColor: "#FBFAF8",
          border: "1px solid #DDD8CF",
          borderRadius: 18,
          borderTopLeftRadius: 6,
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 6,
          maxWidth: "100%",
          padding: "11px 15px",
        }}
      >
        <div
          style={{
            alignItems: "center",
            display: "flex",
            gap: 8,
            justifyContent: "space-between",
          }}
        >
          <div style={{ alignItems: "center", display: "flex", gap: 6 }}>
            <svg width="12" height="12" viewBox="0 0 12 12" style={{ flexShrink: 0 }}>
              <path
                d="M10.5 5.75a4.25 4.25 0 0 1-4.25 4.25c-.7 0-1.36-.17-1.94-.47L1.5 10.5l.97-2.4A4.25 4.25 0 1 1 10.5 5.75Z"
                fill="none"
                stroke="#9A958B"
                strokeWidth="1.2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <span
              style={{
                color: "#9A958B",
                fontFamily: font.mono,
                fontSize: 9,
                fontWeight: 600,
                letterSpacing: "0.08em",
                lineHeight: "12px",
              }}
            >
              TEXT · {eyebrow}
            </span>
          </div>
          {message.status === "failed" ? (
            <StatusTag level="amber" label="NOT SENT" />
          ) : message.status === "in_app" ? (
            // In-app delivery is the product, not an error — Darwin's messages land here.
            <StatusTag neutral label="IN APP" />
          ) : (
            <StatusTag neutral label={message.status.toUpperCase()} />
          )}
        </div>
        <div
          style={{
            color: "#1D1D1F",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
            overflowWrap: "anywhere",
          }}
        >
          {message.body}
        </div>
        <div
          style={{
            alignItems: "center",
            display: "flex",
            gap: 10,
            justifyContent: "space-between",
          }}
        >
          {message.link ? (
            <a
              href={message.link}
              target="_blank"
              rel="noreferrer"
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 12.5,
                fontWeight: 600,
                lineHeight: "16px",
                textDecoration: "underline 1px",
                textUnderlinePosition: "from-font",
              }}
            >
              {SMS_LINK_LABEL[message.kind] ?? "Open link"}
            </a>
          ) : (
            <span />
          )}
          {when && (
            <span
              style={{
                color: "#9A958B",
                fontFamily: font.body,
                fontSize: 11,
                lineHeight: "14px",
              }}
            >
              {when}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

/** How fresh a message must be to earn the "New message from Darwin" strip. */
const FRESH_MESSAGE_MS = 24 * 60 * 60 * 1000;

/** The newest message, if it landed in the last 24 hours — else null. */
function freshestMessage(messages: Message[]): Message | null {
  let newest: Message | null = null;
  let newestTs = 0;
  for (const m of messages) {
    const ts = Date.parse(m.created_at) || 0;
    if (ts > newestTs) {
      newest = m;
      newestTs = ts;
    }
  }
  return newest && Date.now() - newestTs < FRESH_MESSAGE_MS ? newest : null;
}

/** Subtle strip at the top of the screen: Darwin's latest message, still fresh. */
function NewMessageStrip({ message }: { message: Message }) {
  return (
    <Card style={{ gap: 5, padding: "12px 20px" }}>
      <div style={{ alignItems: "center", display: "flex", gap: 6 }}>
        <div
          style={{
            backgroundColor: "#16A34A",
            borderRadius: 999,
            flexShrink: 0,
            height: 6,
            width: 6,
          }}
        />
        <span
          style={{
            color: "#166534",
            fontFamily: font.mono,
            fontSize: 9.5,
            fontWeight: 600,
            letterSpacing: "0.08em",
            lineHeight: "12px",
          }}
        >
          NEW MESSAGE FROM DARWIN
        </span>
      </div>
      <div
        style={{
          color: "#1D1D1F",
          fontFamily: font.body,
          fontSize: 13,
          lineHeight: "19px",
          overflowWrap: "anywhere",
        }}
      >
        {message.body}
      </div>
    </Card>
  );
}

/** Neutral chip text for the top-right of a call card. */
function chipLabel(call: CallLogEntry): string {
  if (call.status === "completed") return dateTime(call.started_at) || "DONE";
  if (call.status === "failed" || call.status === "not_dialed")
    return "DIDN'T CONNECT";
  return "QUEUED";
}

/** The four SBAR parts as compact labelled rows — they fade in ~40ms apart as the note opens. */
function SbarRows({ note }: { note: ClinicianSummary }) {
  const reduced = useReducedMotion();
  // Skip any part the backend left empty — no blank labelled rows.
  const rows: [string, string][] = (
    [
      ["SITUATION", note.situation],
      ["BACKGROUND", note.background],
      ["ASSESSMENT", note.assessment],
      ["RECOMMENDATION", note.recommendation],
    ] as [string, string][]
  ).filter(([, text]) => Boolean(text));
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      {rows.map(([label, text], i) => {
        const cells = (
          <>
            <div
              style={{
                boxSizing: "border-box",
                color: "#9A958B",
                flexShrink: 0,
                fontFamily: font.mono,
                fontSize: 9,
                fontWeight: 600,
                letterSpacing: "0.08em",
                lineHeight: "17px",
                width: 96,
              }}
            >
              {label}
            </div>
            <div
              style={{
                color: "#1D1D1F",
                flex: 1,
                fontFamily: font.body,
                fontSize: 12.5,
                lineHeight: "17px",
              }}
            >
              {text}
            </div>
          </>
        );
        if (reduced) {
          return (
            <div key={label} style={{ display: "flex", gap: 8 }}>
              {cells}
            </div>
          );
        }
        return (
          <motion.div
            key={label}
            style={{ display: "flex", gap: 8 }}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3, ease: EASE_OUT, delay: 0.12 + i * 0.04 }}
          >
            {cells}
          </motion.div>
        );
      })}
    </div>
  );
}

/** Speakers that are our side of the call — everything else is the caller. */
const AGENT_NAMES = new Set(["agent", "assistant", "darwin", "beacon", "guardian"]);
/** Known speaker tags sometimes run together on one line in older transcripts —
 *  break before each so every turn gets its own bubble. */
const INLINE_SPEAKER = /\s+(?=(?:Agent|Assistant|Darwin|Beacon|User|Caller):\s)/g;
/** "Name: text" at the start of a line — a short name, a colon, then a space. */
const SPEAKER_LINE = /^([A-Za-z][A-Za-z .'-]{0,23}):\s+(\S.*)$/;

type Turn = { speaker: "agent" | "user"; text: string };

/** Split a transcript into chat turns. Returns null when there are no
 *  recognisable "Name:" lines — the caller falls back to plain paragraphs. */
function parseTranscript(raw: string): Turn[] | null {
  const turns: Turn[] = [];
  for (const line of raw.replace(INLINE_SPEAKER, "\n").split(/\r?\n/)) {
    const text = line.trim();
    if (!text) continue;
    const m = SPEAKER_LINE.exec(text);
    if (m) {
      turns.push({
        speaker: AGENT_NAMES.has(m[1].toLowerCase()) ? "agent" : "user",
        text: m[2],
      });
    } else if (turns.length > 0) {
      // A wrapped continuation of the previous turn.
      turns[turns.length - 1].text += ` ${text}`;
    } else {
      return null;
    }
  }
  return turns.length > 0 ? turns : null;
}

/** The conversation, rendered as chat bubbles — guardian on the left, you on
 *  the right. Transcripts without speaker labels render as plain paragraphs. */
function TranscriptView({ transcript }: { transcript: string }) {
  const turns = parseTranscript(transcript);
  if (turns === null) {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {transcript.split(/\r?\n+/).map((p, i) => (
          <div
            key={i}
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            {p.trim()}
          </div>
        ))}
      </div>
    );
  }
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      {turns.map((turn, i) => {
        const isAgent = turn.speaker === "agent";
        return (
          <div
            key={i}
            style={{
              display: "flex",
              justifyContent: isAgent ? "flex-start" : "flex-end",
              paddingLeft: isAgent ? 0 : 28,
              paddingRight: isAgent ? 28 : 0,
            }}
          >
            <div
              data-speaker={turn.speaker}
              style={{
                backgroundColor: isAgent ? "#FBFAF8" : "#1D1D1F",
                border: isAgent ? "1px solid #DDD8CF" : "none",
                borderRadius: 14,
                borderTopLeftRadius: isAgent ? 5 : 14,
                borderTopRightRadius: isAgent ? 14 : 5,
                boxSizing: "border-box",
                color: isAgent ? "#1D1D1F" : "#FFFFFF",
                fontFamily: font.body,
                fontSize: 12.5,
                lineHeight: "18px",
                padding: "8px 12px",
              }}
            >
              {turn.text}
            </div>
          </div>
        );
      })}
    </div>
  );
}

function CallCard({
  call,
  expanded,
  onToggle,
}: {
  call: CallLogEntry;
  expanded: boolean;
  onToggle: () => void;
}) {
  const reduced = useReducedMotion();
  // Loose != catches absent (undefined) fields too — a bare call has no note.
  const hasNote = call.summary != null || call.clinician_summary != null;
  const hasTranscript = call.transcript != null && call.transcript.trim() !== "";
  const subtitle = dateTime(call.started_at);
  const showNote = expanded;
  const noteContent = (
    <>
      {hasTranscript && (
        <>
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.mono,
              fontSize: 9.5,
              fontWeight: 600,
              letterSpacing: "0.08em",
              lineHeight: "12px",
            }}
          >
            WHAT WAS SAID
          </div>
          <TranscriptView transcript={call.transcript as string} />
          {hasNote && <Divider />}
        </>
      )}
      {!hasTranscript && !hasNote && (
        <div
          style={{
            color: "#6B675F",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
          }}
        >
          No conversation was recorded for this call.
        </div>
      )}
      {call.summary && (
        <div
          style={{
            color: "#6B675F",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
          }}
        >
          {call.summary}
        </div>
      )}
      {call.clinician_summary && (
        <>
          <Divider />
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.mono,
              fontSize: 9.5,
              fontWeight: 600,
              letterSpacing: "0.08em",
              lineHeight: "12px",
            }}
          >
            NOTE FOR YOUR DOCTOR
          </div>
          <SbarRows note={call.clinician_summary} />
          <div
            style={{
              alignItems: "center",
              display: "flex",
              gap: 6,
              paddingTop: 2,
            }}
          >
            <div
              style={{
                backgroundColor: "#16A34A",
                borderRadius: 999,
                flexShrink: 0,
                height: 6,
                width: 6,
              }}
            />
            <div
              style={{
                color: "#166534",
                fontFamily: font.mono,
                fontSize: 9.5,
                fontWeight: 500,
                letterSpacing: "0.08em",
                lineHeight: "12px",
              }}
            >
              READY FOR YOUR GP
            </div>
          </div>
        </>
      )}
    </>
  );
  return (
    <Card
      style={
        showNote
          ? { gap: 7, padding: 20 }
          : { gap: 6, padding: "14px 20px" }
      }
    >
      <button
        type="button"
        onClick={onToggle}
        aria-expanded={expanded}
        style={{
          background: "none",
          border: "none",
          cursor: "pointer",
          display: "flex",
          flexDirection: "column",
          gap: 3,
          padding: 0,
          textAlign: "left",
          width: "100%",
        }}
      >
        <div
          style={{
            alignItems: "center",
            display: "flex",
            justifyContent: "space-between",
            width: "100%",
          }}
        >
          <div
            style={{
              color: "#1D1D1F",
              fontFamily: font.display,
              fontSize: 16,
              fontWeight: 600,
              letterSpacing: "-0.01em",
              lineHeight: "20px",
            }}
          >
            {KIND_TITLE[call.kind] ?? "Call"}
          </div>
          <StatusTag neutral label={chipLabel(call)} />
        </div>
        {subtitle && (
          <div
            style={{
              color: "#9A958B",
              fontFamily: font.body,
              fontSize: 11.5,
              lineHeight: "14px",
            }}
          >
            {subtitle}
          </div>
        )}
      </button>

      {!showNote && (
        <button
          type="button"
          onClick={onToggle}
          style={{
            alignItems: "center",
            background: "none",
            border: "none",
            cursor: "pointer",
            display: "flex",
            gap: 6,
            padding: 0,
            textAlign: "left",
          }}
        >
          <svg width="12" height="12" viewBox="0 0 12 12" style={{ flexShrink: 0 }}>
            <path
              d="M3 4.5L6 7.5L9 4.5"
              fill="none"
              stroke="#6B675F"
              strokeWidth="1.4"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <span
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 12.5,
              lineHeight: "16px",
            }}
          >
            See what was said
          </span>
        </button>
      )}

      {reduced ? (
        showNote && (
          <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
            {noteContent}
          </div>
        )
      ) : (
        <AnimatePresence initial={false}>
          {showNote && (
            <motion.div
              key="note"
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.35, ease: EASE_OUT }}
              style={{
                display: "flex",
                flexDirection: "column",
                gap: 7,
                overflow: "hidden",
              }}
            >
              {noteContent}
            </motion.div>
          )}
        </AnimatePresence>
      )}
    </Card>
  );
}

/** Status chip tone/text per order status (contract: pending amber, paid green). */
const ORDER_CHIP: Record<string, { level?: RiskLevel; label: string }> = {
  pending: { level: "amber", label: "WAITING FOR PAYMENT" },
  paid: { level: "green", label: "PAID" },
  confirmed: { level: "green", label: "CONFIRMED" },
};

/** Order card: package icon + item + status chip; price, pay/receipt link and
 *  mono confirmation when present. The chip pops in slightly after the row's
 *  reveal (popDelay in seconds). */
function OrderCard({ order, popDelay = 0 }: { order: Order; popDelay?: number }) {
  const title = order.item
    ? order.item.charAt(0).toUpperCase() + order.item.slice(1)
    : "Your order";
  const when = dateTime(order.created_at ?? null);
  const chip = ORDER_CHIP[order.status] ?? {
    label: (order.status || "ORDERED").toUpperCase(),
  };
  const price = order.price_pence != null ? pounds(order.price_pence) : null;
  // Pending → pay it; paid → the same link doubles as the receipt trail.
  const linkLabel =
    order.status === "pending"
      ? "Pay now"
      : order.status === "paid"
        ? "Receipt"
        : null;
  const showLink = Boolean(order.payment_link && linkLabel);
  return (
    <Card
      style={{
        alignItems: "center",
        flexDirection: "row",
        justifyContent: "space-between",
        padding: "13px 20px",
      }}
    >
      <div style={{ alignItems: "center", display: "flex", gap: 10 }}>
        <svg width="18" height="18" viewBox="0 0 18 18" style={{ flexShrink: 0 }}>
          <path
            d="M15.75 12V6a1.5 1.5 0 0 0-.75-1.3L9.75 1.7a1.5 1.5 0 0 0-1.5 0L3 4.7A1.5 1.5 0 0 0 2.25 6v6a1.5 1.5 0 0 0 .75 1.3l5.25 3a1.5 1.5 0 0 0 1.5 0l5.25-3a1.5 1.5 0 0 0 .75-1.3Z"
            fill="none"
            stroke="#9A958B"
            strokeWidth="1.4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M2.45 5.22 9 9l6.55-3.78"
            fill="none"
            stroke="#9A958B"
            strokeWidth="1.4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M9 16.56V9"
            fill="none"
            stroke="#9A958B"
            strokeWidth="1.4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
          <div
            style={{
              color: "#1D1D1F",
              fontFamily: font.display,
              fontSize: 14,
              fontWeight: 600,
              letterSpacing: "-0.01em",
              lineHeight: "18px",
            }}
          >
            {title}
          </div>
          {(when || price) && (
            <div
              style={{
                color: "#9A958B",
                fontFamily: font.body,
                fontSize: 11.5,
                lineHeight: "14px",
              }}
            >
              {[price, when ? `Ordered ${when}` : null]
                .filter(Boolean)
                .join(" · ")}
            </div>
          )}
          {showLink && (
            <a
              href={order.payment_link as string}
              target="_blank"
              rel="noreferrer"
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 12.5,
                fontWeight: 600,
                lineHeight: "16px",
                paddingTop: 2,
                textDecoration: "underline 1px",
                textUnderlinePosition: "from-font",
                width: "fit-content",
              }}
            >
              {linkLabel}
            </a>
          )}
        </div>
      </div>
      <div
        style={{
          alignItems: "flex-end",
          display: "flex",
          flexDirection: "column",
          flexShrink: 0,
          gap: 6,
        }}
      >
        <Pop delay={popDelay}>
          <StatusTag level={chip.level} neutral={!chip.level} label={chip.label} />
        </Pop>
        {order.confirmation && (
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.mono,
              fontSize: 10,
              fontWeight: 600,
              letterSpacing: "0.08em",
              lineHeight: "12px",
            }}
          >
            CONF #{order.confirmation}
          </div>
        )}
      </div>
    </Card>
  );
}

type VoiceState = "idle" | "connecting" | "active" | "failed";

/** One row of the chronological feed: a call card or an SMS bubble. */
type FeedItem =
  | { type: "call"; ts: number; call: CallLogEntry }
  | { type: "sms"; ts: number; message: Message };

/** Merge calls + texts into one newest-first feed. Calls without a timestamp
 *  (older rows) fall back to their call_id as the sort key — tiny numbers, so
 *  they keep their relative order below anything with a real timestamp. */
function buildFeed(calls: CallLogEntry[], messages: Message[]): FeedItem[] {
  const items: FeedItem[] = calls.map((call) => ({
    type: "call",
    ts: call.started_at ? Date.parse(call.started_at) || call.call_id : call.call_id,
    call,
  }));
  for (const message of messages) {
    items.push({ type: "sms", ts: Date.parse(message.created_at) || 0, message });
  }
  return items.sort((a, b) => b.ts - a.ts);
}

export default function Calls() {
  const userId = useSession((s) => s.userId);
  const phone = useSession((s) => s.phone);
  const setUser = useSession((s) => s.setUser);
  const callNow = useCall((s) => s.callNow);
  const callStatus = useCall((s) => s.status);
  const [backstage, setBackstage] = useState(false);
  const [calls, setCalls] = useState<CallLogEntry[] | null>(null);
  const [orders, setOrders] = useState<Order[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<Set<number>>(new Set());
  const [voice, setVoice] = useState<VoiceState>("idle");
  const browserCall = useRef<BrowserCall | null>(null);

  const load = useCallback(async () => {
    if (userId == null) return;
    setError(null);
    setCalls(null);
    const [c, o, m] = await Promise.allSettled([
      api.calls(userId),
      api.orders(userId),
      api.getMessages(userId),
    ]);
    if (c.status === "fulfilled") {
      const sorted = [...(c.value.calls ?? [])].sort(
        (a, b) => b.call_id - a.call_id,
      );
      // Failed/queued dial attempts with no summary stack up one card per try —
      // keep only the newest so retries don't clutter the log.
      const seenEmptyAttempt = new Set<string>();
      const deduped = sorted.filter((call) => {
        const isEmptyAttempt =
          call.summary == null &&
          call.transcript == null &&
          (call.status === "queued" || call.status === "not_dialed" || call.status === "failed");
        if (!isEmptyAttempt) return true;
        const key = `${call.kind}:${call.status}`;
        if (seenEmptyAttempt.has(key)) return false;
        seenEmptyAttempt.add(key);
        return true;
      });
      setCalls(deduped);
      setExpanded(new Set(deduped.length ? [deduped[0].call_id] : []));
    } else {
      setError("We couldn't load your calls. Please try again.");
    }
    setOrders(o.status === "fulfilled" ? (o.value.orders ?? []) : []);
    // Messages endpoint may not exist yet — the screen works without bubbles.
    setMessages(m.status === "fulfilled" ? (m.value.messages ?? []) : []);
  }, [userId]);

  useEffect(() => {
    void load();
  }, [load]);

  // Refresh the phone number from the backend — sessions saved before we
  // stored phones would otherwise hide the "Call me now" button forever.
  useEffect(() => {
    if (userId == null) return;
    let cancelled = false;
    api
      .getUser(userId)
      .then((u) => {
        if (cancelled) return;
        setUser({
          userId: u.user_id,
          name: u.name,
          phone: u.phone_e164,
          persona: u.persona,
        });
      })
      .catch(() => {
        /* keep the session copy */
      });
    return () => {
      cancelled = true;
    };
  }, [userId, setUser]);

  // Quiet 5s poll of texts + orders so a payment flipping to "paid" (or a new
  // SMS landing mid-demo) shows up live, without re-running the full loader.
  useEffect(() => {
    if (userId == null) return;
    const tick = async () => {
      const [o, m] = await Promise.allSettled([
        api.orders(userId),
        api.getMessages(userId),
      ]);
      if (o.status === "fulfilled") setOrders(o.value.orders ?? []);
      if (m.status === "fulfilled") setMessages(m.value.messages ?? []);
    };
    const timer = setInterval(() => void tick(), 5000);
    return () => clearInterval(timer);
  }, [userId]);

  // Hang up cleanly if the screen unmounts mid-call.
  useEffect(
    () => () => {
      browserCall.current?.stop();
      browserCall.current = null;
    },
    [],
  );

  const onBrowserCall = async () => {
    if (userId == null || voice === "connecting") return;
    if (voice === "active") {
      browserCall.current?.stop();
      browserCall.current = null;
      setVoice("idle");
      return;
    }
    setVoice("connecting");
    try {
      browserCall.current = await startBrowserCall(userId, () => {
        // Call dropped on its own — back to the idle offer, honestly.
        browserCall.current = null;
        setVoice("idle");
      });
      setVoice("active");
    } catch {
      setVoice("failed");
    }
  };

  const telHref = `tel:${GUARDIAN_NUMBER.replace(/[^+\d]/g, "")}`;
  const hasRealPhone = Boolean(phone) && !isFakePhone(phone);
  const loading = calls === null && error === null;
  // One chronological feed: call cards with SMS bubbles slotted in by time.
  const feed = buildFeed(calls ?? [], calls === null ? [] : messages);
  // Darwin's latest message, surfaced at the top while it's under a day old.
  const freshMessage = freshestMessage(messages);
  // Cascade order: feed (stagger capped) → guardian panel → browser row → orders.
  const panelOrder = feed.length > 0 ? Math.min(feed.length, 7) : 1;

  return (
    <Screen>
      <Header title="Calls" onTitleLongPress={() => setBackstage(true)} />

      {freshMessage && (
        <Reveal order={0} style={{ paddingBottom: 12 }}>
          <NewMessageStrip message={freshMessage} />
        </Reveal>
      )}

      {userId != null && (
        <Reveal order={0} style={{ paddingBottom: 12 }}>
          <a
            href={api.gpLetterUrl(userId)}
            target="_blank"
            rel="noreferrer"
            style={{
              alignItems: "center",
              backgroundColor: "#FFFFFF",
              border: "1px solid #DDD8CF",
              borderRadius: 999,
              boxSizing: "border-box",
              color: "#1D1D1F",
              display: "flex",
              fontFamily: font.display,
              fontSize: 13.5,
              fontWeight: 600,
              gap: 8,
              height: 40,
              justifyContent: "center",
              lineHeight: "17px",
              textDecoration: "none",
              width: "100%",
            }}
          >
            <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
              <path
                d="M8.75 1.75H3.5a1.17 1.17 0 0 0-1.17 1.17v8.16a1.17 1.17 0 0 0 1.17 1.17h7a1.17 1.17 0 0 0 1.17-1.17V4.67L8.75 1.75Z"
                fill="none"
                stroke="#1D1D1F"
                strokeWidth="1.2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <path
                d="M8.75 1.75v2.92h2.92M4.96 7.58h4.08M4.96 9.63h4.08"
                fill="none"
                stroke="#1D1D1F"
                strokeWidth="1.2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            Note for your doctor (PDF)
          </a>
        </Reveal>
      )}

      {error && (
        <Reveal
          order={0}
          style={{ display: "flex", flexDirection: "column", gap: 14, paddingBottom: 8 }}
        >
          <div
            style={{
              color: "#6B675F",
              fontFamily: font.body,
              fontSize: 13,
              lineHeight: "19px",
            }}
          >
            {error}
          </div>
          <PillButton variant="secondary" onClick={() => void load()}>
            Try again
          </PillButton>
        </Reveal>
      )}

      {calls !== null && calls.length === 0 && (
        <Reveal order={0} style={{ paddingBottom: 8 }}>
          <Card style={{ gap: 6 }}>
            <div
              style={{
                color: "#1D1D1F",
                fontFamily: font.display,
                fontSize: 16,
                fontWeight: 600,
                letterSpacing: "-0.01em",
                lineHeight: "20px",
              }}
            >
              No calls yet
            </div>
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 13,
                lineHeight: "19px",
              }}
            >
              When your guardian checks in, the story of each call lands here.
            </div>
          </Card>
        </Reveal>
      )}

      {feed.map((item, i) => (
        <Reveal
          key={item.type === "call" ? `c${item.call.call_id}` : `m${item.message.id}`}
          order={Math.min(i, 6)}
          style={{ paddingBottom: 8 }}
        >
          {item.type === "call" ? (
            <CallCard
              call={item.call}
              expanded={expanded.has(item.call.call_id)}
              onToggle={() =>
                setExpanded((prev) => {
                  const next = new Set(prev);
                  if (next.has(item.call.call_id)) next.delete(item.call.call_id);
                  else next.add(item.call.call_id);
                  return next;
                })
              }
            />
          ) : (
            <SmsBubble message={item.message} />
          )}
        </Reveal>
      ))}

      {!loading && (
        <>
          <Reveal order={panelOrder} style={{ paddingBottom: 8 }}>
            <GradientPanel variant="calls" height={156} gap={7}>
              <HeroEyebrow>YOUR GUARDIAN'S LINE · ANY TIME</HeroEyebrow>
              <div
                style={{
                  alignItems: "center",
                  display: "flex",
                  justifyContent: "space-between",
                  position: "relative",
                }}
              >
                {/* tel: link — the "call us from your phone" path on mobile. */}
                <a
                  href={telHref}
                  style={{
                    color: "#FFFFFF",
                    fontFamily: font.mono,
                    fontSize: 18,
                    fontWeight: 600,
                    lineHeight: "22px",
                    textDecoration: "none",
                  }}
                >
                  {GUARDIAN_NUMBER}
                </a>
                {hasRealPhone && (
                  <button
                    type="button"
                    onClick={() => {
                      if (userId != null && callStatus !== "dialing")
                        void callNow(userId);
                    }}
                    style={{
                      alignItems: "center",
                      backgroundColor: "#FFFFFF",
                      border: "none",
                      borderRadius: 999,
                      boxSizing: "border-box",
                      color: "#1D1D1F",
                      cursor: "pointer",
                      display: "flex",
                      flexShrink: 0,
                      fontFamily: font.display,
                      fontSize: 13,
                      fontWeight: 600,
                      height: 38,
                      justifyContent: "center",
                      lineHeight: "16px",
                      paddingInline: 18,
                    }}
                  >
                    {callStatus === "dialing" ? "Calling…" : "Call me now"}
                  </button>
                )}
              </div>
              <div
                style={{
                  color: "#FFFFFFD9",
                  fontFamily: font.body,
                  fontSize: 11.5,
                  lineHeight: "15px",
                  position: "relative",
                }}
              >
                {hasRealPhone
                  ? "We'll ring your mobile — or call us any time from your phone."
                  : "Add your real mobile in sign-up to get calls — or ring us from your phone."}
              </div>
            </GradientPanel>
          </Reveal>

          <Reveal
            order={panelOrder + 1}
            style={{
              alignItems: "center",
              display: "flex",
              flexDirection: "column",
              gap: 4,
              paddingBottom: 16,
            }}
          >
            <button
              type="button"
              onClick={() => void onBrowserCall()}
              style={{
                background: "none",
                border: "none",
                color: "#6B675F",
                cursor: "pointer",
                fontFamily: font.body,
                fontSize: 12.5,
                lineHeight: "16px",
                padding: "8px 12px",
              }}
            >
              {voice === "active"
                ? "Hang up"
                : voice === "connecting"
                  ? "Connecting…"
                  : "Call from this browser instead"}
            </button>
            {voice === "failed" && (
              <div
                style={{
                  color: "#6B675F",
                  fontFamily: font.body,
                  fontSize: 12.5,
                  lineHeight: "16px",
                  textAlign: "center",
                }}
              >
                {VOICE_FAIL_MESSAGE}
              </div>
            )}
          </Reveal>

          {orders.map((order, i) => {
            const rowOrder = panelOrder + 2 + Math.min(i, 3);
            return (
              <Reveal
                key={order.order_id}
                order={rowOrder}
                style={{ paddingBottom: 8 }}
              >
                <OrderCard
                  order={order}
                  popDelay={revealDelay(rowOrder) + 0.15}
                />
              </Reveal>
            );
          })}
        </>
      )}

      <Backstage open={backstage} onClose={() => setBackstage(false)} />
    </Screen>
  );
}
