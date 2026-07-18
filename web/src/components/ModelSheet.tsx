// "How this works" sheet — the honest model card behind the predictions.
// Data: GET /about/model (trained meta OR the rules-only fallback shape).
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import type { ModelInfo } from "../lib/types";
import Sheet from "./Sheet";
import { Reveal } from "./motion";
import { Divider, PillButton, font } from "./kit";

/** Plain-English names for the model targets (reading age ~11). */
const TARGET_LABELS: Record<string, string> = {
  illness_risk: "ILLNESS SIGNAL",
  recovery_burnout: "RECOVERY SIGNAL",
  cardio_drift: "HEART SIGNAL",
  mobility_decline: "WALKING SIGNAL",
  sleep_degradation: "SLEEP SIGNAL",
  cycle_phase_shift: "CYCLE SIGNAL",
};

function targetLabel(key: string): string {
  return TARGET_LABELS[key] ?? key.replace(/_/g, " ").toUpperCase();
}

export default function ModelSheet({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const [info, setInfo] = useState<ModelInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!open) return;
    let cancelled = false;
    setError(null);
    api
      .aboutModel()
      .then((i) => {
        if (!cancelled) setInfo(i);
      })
      .catch(() => {
        if (!cancelled) setError("We couldn't load this right now.");
      });
    return () => {
      cancelled = true;
    };
  }, [open, attempt]);

  const trained = info && "version" in info ? info : null;
  const rulesOnly = info && !("version" in info) ? info : null;
  // Guard: a thin/odd payload must never crash the sheet.
  const targets = trained ? (trained.targets ?? {}) : {};
  const trainingSources = trained ? (trained.training_sources ?? []) : [];

  return (
    <Sheet open={open} onClose={onClose}>
      <Reveal order={0} style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <div
          style={{
            color: "#1D1D1F",
            fontFamily: font.display,
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: "-0.01em",
            lineHeight: "25px",
          }}
        >
          How this works
        </div>
        <div
          style={{
            color: "#8A867E",
            fontFamily: font.body,
            fontSize: 12,
            lineHeight: "16px",
          }}
        >
          What powers your predictions, with nothing hidden.
        </div>
      </Reveal>

      {error && (
        <Reveal
          order={1}
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 12,
            paddingTop: 16,
          }}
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
          <PillButton variant="secondary" onClick={() => setAttempt((n) => n + 1)}>
            Try again
          </PillButton>
        </Reveal>
      )}

      {!error && rulesOnly && (
        <Reveal
          order={1}
          style={{
            color: "#6B675F",
            fontFamily: font.body,
            fontSize: 13,
            lineHeight: "19px",
            paddingTop: 16,
          }}
        >
          {rulesOnly.message ||
            "Right now your predictions come from research-backed rules."}
        </Reveal>
      )}

      {!error && trained && (
        <div style={{ display: "flex", flexDirection: "column", paddingTop: 14 }}>
          {Object.entries(targets).map(([key, t], i) => (
            <Reveal
              key={key}
              order={1 + Math.min(i, 7)}
              style={{ display: "flex", flexDirection: "column" }}
            >
              {i > 0 && <Divider />}
              <div
                style={{
                  alignItems: "center",
                  display: "flex",
                  justifyContent: "space-between",
                  minHeight: 36,
                }}
              >
                <span
                  style={{
                    color: "#6B675F",
                    fontFamily: font.mono,
                    fontSize: 10,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                  }}
                >
                  {targetLabel(key)}
                </span>
                <span
                  style={{
                    color: "#1D1D1F",
                    fontFamily: font.mono,
                    fontSize: 10,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                  }}
                >
                  {Number.isFinite(t.auc_mean)
                    ? `${Math.round(t.auc_mean * 100)} / 100`
                    : "—"}
                </span>
              </div>
            </Reveal>
          ))}

          <Reveal
            order={2 + Math.min(Object.keys(targets).length, 7)}
            style={{
              display: "flex",
              flexDirection: "column",
              gap: 6,
              paddingTop: 14,
            }}
          >
            <div
              style={{
                color: "#6B675F",
                fontFamily: font.body,
                fontSize: 12,
                lineHeight: "16px",
              }}
            >
              Trained on synthetic days shaped by real research. Scores come
              from testing on days it had never seen.
            </div>
            {trainingSources.length > 0 && (
              <>
                <div
                  style={{
                    color: "#9A958B",
                    fontFamily: font.mono,
                    fontSize: 9.5,
                    fontWeight: 600,
                    letterSpacing: "0.08em",
                    lineHeight: "12px",
                    paddingTop: 6,
                  }}
                >
                  FOR THE CURIOUS
                </div>
                {trainingSources.map((s) => (
                  <div
                    key={s}
                    style={{
                      color: "#9A958B",
                      fontFamily: font.mono,
                      fontSize: 9.5,
                      fontWeight: 500,
                      lineHeight: "14px",
                    }}
                  >
                    {s}
                  </div>
                ))}
              </>
            )}
          </Reveal>
        </div>
      )}
    </Sheet>
  );
}
