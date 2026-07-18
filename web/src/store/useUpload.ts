import { create } from "zustand";
import { api, ApiError } from "../lib/api";
import type { UploadProgress } from "../lib/types";

const POLL_MS = 800;

export type UploadSource = "apple" | "oura" | "whoop";

export interface UploadState {
  uploadId: string | null;
  progress: UploadProgress | null;
  error: string | null;
  active: boolean;
  source: UploadSource;
  start: (userId: number, file: File, source?: UploadSource) => Promise<void>;
  reset: () => void;
}

let pollTimer: ReturnType<typeof setTimeout> | null = null;

async function poll(uploadId: string, set: (s: Partial<UploadState>) => void) {
  try {
    const progress = await api.uploadProgress(uploadId);
    set({ progress });
    if (progress.status === "done") {
      set({ active: false });
      return;
    }
    if (progress.status === "error") {
      set({
        active: false,
        error:
          progress.message ??
          "We couldn't read that file. Please export again from the Health app and retry.",
      });
      return;
    }
    pollTimer = setTimeout(() => poll(uploadId, set), POLL_MS);
  } catch {
    // transient poll failure — keep trying, the upload continues server-side
    pollTimer = setTimeout(() => poll(uploadId, set), POLL_MS * 2);
  }
}

export const useUpload = create<UploadState>((set) => ({
  uploadId: null,
  progress: null,
  error: null,
  active: false,
  source: "apple",

  start: async (userId, file, source = "apple") => {
    if (pollTimer) clearTimeout(pollTimer);
    set({ uploadId: null, progress: null, error: null, active: true, source });
    try {
      const { upload_id } =
        source === "apple"
          ? await api.uploadAppleExport(userId, file)
          : await api.uploadWearable(userId, source, file);
      set({ uploadId: upload_id });
      await poll(upload_id, set);
    } catch (e) {
      // Only backend detail strings are plain-English; network errors are jargon.
      set({
        active: false,
        error:
          e instanceof ApiError
            ? e.message
            : "The upload didn't start. Please check your connection and try again.",
      });
    }
  },

  reset: () => {
    if (pollTimer) clearTimeout(pollTimer);
    pollTimer = null;
    set({ uploadId: null, progress: null, error: null, active: false, source: "apple" });
  },
}));
