// "Ask why" sheet — question in, grounded answer out (POST /predictions/{id}/ask).
// Refusals show the redirect chip. Styled per the "Ask why v3" artboard.
import { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { api } from "../lib/api";
import type { AskResponse } from "../lib/types";
import { useSession } from "../store/useSession";
import Sheet from "./Sheet";
import { EASE_OUT, Reveal } from "./motion";
import { StatusTag, font } from "./kit";

interface Exchange {
  question: string;
  reply: AskResponse | null; // null while in flight
}

export default function AskSheet({
  open,
  onClose,
  seedQuestion,
}: {
  open: boolean;
  onClose: () => void;
  seedQuestion?: string;
}) {
  const reduced = useReducedMotion();
  const userId = useSession((s) => s.userId);
  const [input, setInput] = useState(seedQuestion ?? "");
  const [exchanges, setExchanges] = useState<Exchange[]>([]);

  const send = async () => {
    const question = input.trim();
    if (!question || !userId) return;
    setInput("");
    // Remember which exchange this reply belongs to — a second quick question
    // must not steal (or lose) the first answer.
    const idx = exchanges.length;
    setExchanges((xs) => [...xs, { question, reply: null }]);
    let reply: AskResponse;
    try {
      reply = await api.ask(userId, question);
    } catch {
      reply = {
        answer: "Sorry, I couldn't look that up right now. Please try again.",
        grounded: false,
        refused: true,
        redirect: "",
      };
    }
    setExchanges((xs) => xs.map((x, i) => (i === idx ? { ...x, reply } : x)));
  };

  return (
    <Sheet open={open} onClose={onClose}>
      <Reveal
        order={0}
        style={{
          display: "flex",
          flexDirection: "column",
          gap: 4,
          paddingBottom: 16,
        }}
      >
        <div
          style={{
            color: "#1D1D1F",
            fontFamily: font.display,
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: "-0.01em",
            lineHeight: "26px",
          }}
        >
          Ask why
        </div>
        <div
          style={{
            color: "#8A867E",
            fontFamily: font.body,
            fontSize: 12,
            lineHeight: "16px",
          }}
        >
          Answers come only from your own data.
        </div>
      </Reveal>

      <Reveal
        order={1}
        style={{
          display: "flex",
          flexDirection: "column",
          flexGrow: 1,
          minHeight: 120,
        }}
      >
        {exchanges.map((x, i) => (
          <div key={i} style={{ display: "flex", flexDirection: "column" }}>
            <div
              style={{
                display: "flex",
                justifyContent: "flex-end",
                paddingBottom: 10,
                paddingTop: i > 0 ? 14 : 0,
              }}
            >
              <motion.div
                initial={reduced ? false : { opacity: 0, x: 12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, ease: EASE_OUT }}
                style={{
                  backgroundColor: "#EBE7E0",
                  borderRadius: 16,
                  boxSizing: "border-box",
                  color: "#1D1D1F",
                  fontFamily: font.body,
                  fontSize: 13,
                  lineHeight: "19px",
                  maxWidth: 240,
                  padding: "9px 14px",
                }}
              >
                {x.question}
              </motion.div>
            </div>
            {x.reply === null ? (
              <motion.div
                animate={reduced ? { opacity: 1 } : { opacity: [0.45, 1, 0.45] }}
                transition={
                  reduced
                    ? { duration: 0 }
                    : { duration: 1.6, ease: "easeInOut", repeat: Infinity }
                }
                style={{
                  color: "#9A958B",
                  fontFamily: font.mono,
                  fontSize: 10,
                  fontWeight: 500,
                  letterSpacing: "0.08em",
                }}
              >
                CHECKING YOUR DATA…
              </motion.div>
            ) : (
              <motion.div
                initial={reduced ? false : { opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.35, ease: EASE_OUT }}
                style={{
                  alignItems: "flex-start",
                  backgroundColor: "#FFFFFF",
                  border: "1px solid #E8E4DD",
                  borderRadius: 16,
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                  padding: 14,
                }}
              >
                {/* True refusals always carry a redirect (GP/pharmacist/111);
                    refused with no redirect means the lookup itself failed. */}
                {x.reply.refused && x.reply.redirect ? (
                  <StatusTag neutral label="OUT OF MY LANE" />
                ) : x.reply.refused ? (
                  <StatusTag neutral label="CAN'T CHECK RIGHT NOW" />
                ) : (
                  <StatusTag level="green" label="FROM YOUR OWN DATA" />
                )}
                <div
                  style={{
                    color: "#1D1D1F",
                    fontFamily: font.body,
                    fontSize: 13,
                    lineHeight: "19px",
                  }}
                >
                  {x.reply.answer ||
                    "Sorry, I couldn't look that up right now. Please try again."}
                </div>
                {x.reply.redirect && (
                  <div
                    style={{
                      alignItems: "center",
                      backgroundColor: "#FBFAF8",
                      border: "1px solid #EFECE6",
                      borderRadius: 999,
                      display: "flex",
                      gap: 6,
                      padding: "6px 12px",
                      width: "fit-content",
                    }}
                  >
                    <div
                      style={{
                        color: "#1D1D1F",
                        fontFamily: font.body,
                        fontSize: 12,
                        fontWeight: 500,
                        lineHeight: "16px",
                      }}
                    >
                      See your {x.reply.redirect}
                    </div>
                    <svg width="10" height="10" viewBox="0 0 10 10" style={{ flexShrink: 0 }}>
                      <path
                        d="M1 5H9M9 5L5.5 1.5M9 5L5.5 8.5"
                        fill="none"
                        stroke="#6B675F"
                        strokeWidth="1.4"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </div>
                )}
              </motion.div>
            )}
          </div>
        ))}
      </Reveal>

      <Reveal
        order={2}
        style={{ alignItems: "center", display: "flex", gap: 10, paddingTop: 16 }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Ask about your results…"
          style={{
            backgroundColor: "#FBFAF8",
            border: "1px solid #DDD8CF",
            borderRadius: 999,
            boxSizing: "border-box",
            color: "#1D1D1F",
            flexGrow: 1,
            fontFamily: font.body,
            fontSize: 13.5,
            height: 46,
            lineHeight: "18px",
            minWidth: 0,
            outline: "none",
            paddingInline: 18,
          }}
        />
        <motion.button
          type="button"
          aria-label="Send"
          onClick={send}
          whileTap={{ scale: 0.94 }}
          style={{
            alignItems: "center",
            backgroundColor: "#1D1D1F",
            border: "none",
            borderRadius: 999,
            cursor: "pointer",
            display: "flex",
            flexShrink: 0,
            height: 46,
            justifyContent: "center",
            width: 46,
          }}
        >
          <svg width="14" height="14" viewBox="0 0 14 14" style={{ flexShrink: 0 }}>
            <path
              d="M7 12V2M7 2L2.5 6.5M7 2L11.5 6.5"
              fill="none"
              stroke="#FFFFFF"
              strokeWidth="1.6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </motion.button>
      </Reveal>
    </Sheet>
  );
}
