import { create } from "zustand";
import { api, ApiError } from "../lib/api";
import type { CallKind } from "../lib/types";

export type CallUiStatus = "idle" | "dialing" | "ringing" | "not_dialed" | "error";

export interface CallState {
  status: CallUiStatus;
  /** phone number the guardian would ring (from a not_dialed response) */
  wouldCall: string | null;
  message: string | null;
  callNow: (userId: number, kind?: CallKind) => Promise<void>;
  reset: () => void;
}

export const useCall = create<CallState>((set) => ({
  status: "idle",
  wouldCall: null,
  message: null,

  callNow: async (userId, kind = "now") => {
    set({ status: "dialing", wouldCall: null, message: null });
    try {
      const res = await api.startCall(kind, userId);
      if (res.status === "initiated") {
        set({ status: "ringing", message: `Your phone is ringing on ${res.to}.` });
      } else {
        set({
          status: "not_dialed",
          wouldCall: res.would_call,
          message: "Calling isn't set up in this environment yet.",
        });
      }
    } catch (e) {
      // Backend detail strings are plain-English; anything else gets a friendly line.
      set({
        status: "error",
        message:
          e instanceof ApiError
            ? e.message
            : "We couldn't start the call just now. Please try again in a moment.",
      });
    }
  },

  reset: () => set({ status: "idle", wouldCall: null, message: null }),
}));
