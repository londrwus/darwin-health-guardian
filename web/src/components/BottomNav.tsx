// Floating pill nav + bottom paper fade — geometry from the Paper export.
// In the artboard these are absolute at y756/y738 on an 844px screen; in the app
// they pin to the viewport bottom (safe-area aware) inside the phone column.
import { motion } from "framer-motion";
import { useLocation, useNavigate } from "react-router-dom";
import {
  CheckSquareIcon,
  LinkIcon,
  PhoneIcon,
  PulseIcon,
  SunIcon,
} from "./navIcons";

const TABS = [
  { path: "/connect", Icon: LinkIcon },
  { path: "/today", Icon: SunIcon },
  { path: "/timeline", Icon: PulseIcon },
  { path: "/plan", Icon: CheckSquareIcon },
  { path: "/calls", Icon: PhoneIcon },
] as const;

export default function BottomNav() {
  const { pathname } = useLocation();
  const navigate = useNavigate();

  return (
    <>
      <div
        aria-hidden
        style={{
          backgroundImage:
            "linear-gradient(in oklab 180deg, oklab(96.3% 0.002 0.005 / 0%) 0%, oklab(96.3% 0.002 0.005 / 85%) 45%, oklab(96.3% 0.002 0.005) 80%)",
          bottom: 0,
          height: 106,
          left: "50%",
          maxWidth: 430,
          pointerEvents: "none",
          position: "fixed",
          transform: "translateX(-50%)",
          width: "100%",
          zIndex: 5,
        }}
      />
      <nav
        aria-label="Main"
        style={{
          alignItems: "center",
          backgroundColor: "#FFFFFF",
          border: "1px solid #E3DED5",
          borderRadius: 999,
          bottom: "calc(18px + env(safe-area-inset-bottom))",
          boxShadow: "#2D281E1A 0px 10px 24px",
          display: "flex",
          gap: 4,
          left: "50%",
          padding: 8,
          position: "fixed",
          transform: "translateX(-50%)",
          zIndex: 6,
        }}
      >
        {TABS.map(({ path, Icon }) => {
          const active = pathname === path;
          return (
            <button
              key={path}
              type="button"
              aria-label={path.slice(1)}
              aria-current={active ? "page" : undefined}
              onClick={() => navigate(path)}
              style={{
                alignItems: "center",
                backgroundColor: "transparent",
                border: "none",
                borderRadius: 999,
                cursor: "pointer",
                display: "flex",
                flexShrink: 0,
                height: 46,
                justifyContent: "center",
                padding: 0,
                position: "relative",
                width: 46,
              }}
            >
              {active && (
                <motion.div
                  layoutId="nav-active"
                  transition={{ type: "spring", stiffness: 480, damping: 36 }}
                  style={{
                    backgroundColor: "#1D1D1F",
                    borderRadius: 999,
                    inset: 0,
                    position: "absolute",
                  }}
                />
              )}
              <div style={{ display: "flex", position: "relative" }}>
                <Icon
                  stroke={active ? "rgb(255, 255, 255)" : "rgb(154, 149, 139)"}
                  strokeWidth={active ? 2 : 1.6}
                />
              </div>
            </button>
          );
        })}
      </nav>
    </>
  );
}
