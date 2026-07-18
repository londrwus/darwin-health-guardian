import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface SessionState {
  userId: number | null;
  name: string;
  phone: string | null;
  persona: string | null;
  /** true once the intro/onboarding flow has been completed on this device */
  onboarded: boolean;
  setUser: (u: {
    userId: number;
    name: string;
    phone?: string | null;
    persona?: string | null;
  }) => void;
  finishOnboarding: () => void;
  signOut: () => void;
}

export const useSession = create<SessionState>()(
  persist(
    (set) => ({
      userId: null,
      name: "",
      phone: null,
      persona: null,
      onboarded: false,
      setUser: ({ userId, name, phone = null, persona = null }) =>
        set({ userId, name, phone, persona }),
      finishOnboarding: () => set({ onboarded: true }),
      signOut: () =>
        set({ userId: null, name: "", phone: null, persona: null, onboarded: false }),
    }),
    { name: "beacon-session" },
  ),
);
