// Floating-nav icons — SVG paths verbatim from the Paper export (timeline-v3.jsx).
// Inactive stroke #9A958B @1.6; active = white stroke inside the ink circle (pulse uses 2).

export function LinkIcon({ stroke, strokeWidth = 1.6 }: { stroke: string; strokeWidth?: number }) {
  return (
    <svg width="21" height="21" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <path
        d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function SunIcon({ stroke, strokeWidth = 1.6 }: { stroke: string; strokeWidth?: number }) {
  return (
    <svg width="21" height="21" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <circle cx="12" cy="12" r="4" fill="none" stroke={stroke} strokeWidth={strokeWidth} />
      <path
        d="M12 2v2 M12 20v2 M4.93 4.93l1.41 1.41 M17.66 17.66l1.41 1.41 M2 12h2 M20 12h2 M4.93 19.07l1.41-1.41 M17.66 6.34l1.41-1.41"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}

export function PulseIcon({ stroke, strokeWidth = 1.6 }: { stroke: string; strokeWidth?: number }) {
  return (
    <svg width="21" height="21" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <path
        d="M22 12h-4l-3 9L9 3l-3 9H2"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function CheckSquareIcon({ stroke, strokeWidth = 1.6 }: { stroke: string; strokeWidth?: number }) {
  return (
    <svg width="21" height="21" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <path
        d="M9 11l3 3L22 4"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function PhoneIcon({ stroke, strokeWidth = 1.6 }: { stroke: string; strokeWidth?: number }) {
  return (
    <svg width="21" height="21" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
      <path
        d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.79 19.79 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
