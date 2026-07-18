import { create } from "zustand";
import { api } from "../lib/api";
import { openNarrativeStream } from "../lib/sse";
import type { Narrative, NarrativeField, Predictions } from "../lib/types";

const EMPTY_NARRATIVE: Narrative = {
  headline: "",
  action: "",
  narrative: "",
  clinician_note: "",
};

export interface PredictionsState {
  data: Predictions | null;
  loading: boolean;
  error: string | null;
  /** wall-clock ms of the last fetch — powers the "ready in X.Xs" proof */
  wallMs: number | null;
  narrative: Narrative;
  streaming: boolean;
  narrativeDone: boolean;
  fetch: (userId: number) => Promise<void>;
  openNarrative: (userId: number) => void;
  closeNarrative: () => void;
  reset: () => void;
}

let closeStream: (() => void) | null = null;

export const usePredictions = create<PredictionsState>((set, get) => ({
  data: null,
  loading: false,
  error: null,
  wallMs: null,
  narrative: EMPTY_NARRATIVE,
  streaming: false,
  narrativeDone: false,

  fetch: async (userId) => {
    set({ loading: true, error: null });
    const t0 = performance.now();
    try {
      const data = await api.predictions(userId);
      set({ data, loading: false, wallMs: performance.now() - t0 });
    } catch (e) {
      set({ loading: false, error: e instanceof Error ? e.message : "Something went wrong." });
    }
  },

  openNarrative: (userId) => {
    if (get().streaming) return;
    closeStream?.();
    set({ narrative: EMPTY_NARRATIVE, streaming: true, narrativeDone: false });
    closeStream = openNarrativeStream(api.narrativeUrl(userId), {
      onDelta: (field: NarrativeField, text: string) =>
        set((s) => ({
          narrative: { ...s.narrative, [field]: s.narrative[field] + text },
        })),
      onComplete: (full) =>
        set({ narrative: full, streaming: false, narrativeDone: true }),
      onError: () => set({ streaming: false }),
    });
  },

  closeNarrative: () => {
    closeStream?.();
    closeStream = null;
    set({ streaming: false });
  },

  reset: () => {
    closeStream?.();
    closeStream = null;
    set({
      data: null,
      loading: false,
      error: null,
      wallMs: null,
      narrative: EMPTY_NARRATIVE,
      streaming: false,
      narrativeDone: false,
    });
  },
}));
