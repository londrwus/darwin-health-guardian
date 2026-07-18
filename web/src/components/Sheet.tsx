// Bottom-sheet primitive: scrim + white sheet rising from the bottom.
// Geometry from the Backstage/Ask artboards (radius 24 top, drag handle 36×4 #CFC9BF).
// Motion: scrim fades, sheet springs up from below; both reverse on close.
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import type { ReactNode } from "react";

export default function Sheet({
  open,
  onClose,
  children,
  maxHeight = "82svh",
}: {
  open: boolean;
  onClose: () => void;
  children: ReactNode;
  maxHeight?: string;
}) {
  const reduced = useReducedMotion();
  return (
    <AnimatePresence>
      {open && (
        <div
          role="dialog"
          aria-modal="true"
          style={{
            inset: 0,
            position: "fixed",
            zIndex: 40,
            display: "flex",
            alignItems: "flex-end",
            justifyContent: "center",
          }}
        >
          <motion.div
            aria-hidden
            onClick={onClose}
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.25 }}
            style={{
              backgroundColor: "rgba(29, 29, 31, 0.4)",
              inset: 0,
              position: "absolute",
            }}
          />
          <motion.div
            initial={reduced ? false : { y: "100%" }}
            animate={{ y: 0 }}
            exit={reduced ? { opacity: 0 } : { y: "100%" }}
            transition={
              reduced
                ? { duration: 0.15 }
                : { type: "spring", stiffness: 380, damping: 38 }
            }
            style={{
              backgroundColor: "#FFFFFF",
              borderRadius: "24px 24px 0 0",
              boxSizing: "border-box",
              display: "flex",
              flexDirection: "column",
              maxHeight,
              maxWidth: 430,
              overflowY: "auto",
              padding: 20,
              paddingBottom: "calc(20px + env(safe-area-inset-bottom))",
              position: "relative",
              width: "100%",
            }}
          >
            <div
              aria-hidden
              style={{
                alignSelf: "center",
                backgroundColor: "#CFC9BF",
                borderRadius: 999,
                flexShrink: 0,
                height: 4,
                marginBottom: 14,
                width: 36,
              }}
            />
            {children}
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
