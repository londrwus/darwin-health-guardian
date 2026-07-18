import { Outlet, useNavigate } from "react-router-dom";
import type { ReactNode } from "react";
import { useSession } from "../store/useSession";
import BottomNav from "./BottomNav";
import { PageTitle, font } from "./kit";

export default function AppShell() {
  return (
    <div className="app-frame">
      <Outlet />
      <BottomNav />
    </div>
  );
}

/** Standard screen scaffold: safe-area top, 20px side padding, room for the nav. */
export function Screen({ children }: { children: ReactNode }) {
  return (
    <div
      style={{
        boxSizing: "border-box",
        display: "flex",
        flexDirection: "column",
        minHeight: "100svh",
        paddingBottom: 140,
        paddingInline: 20,
        paddingTop: "calc(12px + env(safe-area-inset-top))",
      }}
    >
      {children}
    </div>
  );
}

/** Header row: page title + avatar (opens Profile). Long-press the title opens Backstage. */
export function Header({
  title,
  onTitleLongPress,
}: {
  title: string;
  onTitleLongPress?: () => void;
}) {
  const navigate = useNavigate();
  const name = useSession((s) => s.name);
  const initial = (name || "B").trim().charAt(0).toUpperCase() || "B";

  let pressTimer: ReturnType<typeof setTimeout> | undefined;
  const startPress = () => {
    if (!onTitleLongPress) return;
    pressTimer = setTimeout(onTitleLongPress, 650);
  };
  const cancelPress = () => clearTimeout(pressTimer);

  return (
    <div
      style={{
        alignItems: "center",
        display: "flex",
        flexShrink: 0,
        justifyContent: "space-between",
        paddingBottom: 14,
        paddingTop: 12,
      }}
    >
      <div
        onPointerDown={startPress}
        onPointerUp={cancelPress}
        onPointerLeave={cancelPress}
        style={{ userSelect: "none", WebkitUserSelect: "none" }}
      >
        <PageTitle>{title}</PageTitle>
      </div>
      <button
        type="button"
        aria-label="Profile"
        onClick={() => navigate("/profile")}
        style={{
          alignItems: "center",
          backgroundColor: "#1D1D1F",
          border: "none",
          borderRadius: 999,
          cursor: "pointer",
          display: "flex",
          flexShrink: 0,
          height: 36,
          justifyContent: "center",
          padding: 0,
          width: 36,
        }}
      >
        <span
          style={{
            color: "#F5F2EF",
            fontFamily: font.display,
            fontSize: 14,
            fontWeight: 600,
            lineHeight: "18px",
          }}
        >
          {initial}
        </span>
      </button>
    </div>
  );
}
