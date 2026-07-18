# Beacon v3 "Litmus" — Style Guide (source of truth)

Distilled 1:1 from the four Paper artboards (390×844 iPhone screens): `timeline-v3.jsx`, `today-v3.jsx`, `plan-v3.jsx`, `calls-v3.jsx` in this folder. Every value below is copied verbatim from the extracted inline-styles JSX. Implementers should treat this file + the JSX files as the complete spec.

---

## 1. Color palette

### Neutrals (warm paper system)
| Token | Value | Role |
|---|---|---|
| Paper | `#F5F2EF` | Screen background on every screen. Its oklab form `oklab(96.3% 0.002 0.005)` is used in the bottom fade gradient. Also the avatar initial text color on the dark avatar. |
| Ink | `#1D1D1F` | Primary text (titles, stats, checklist items), black pill CTA bg, avatar bg, active nav circle bg, dark hero panel base bg (Plan, Calls), chart line, progress-bar/ring fill, checked-checkbox fill, home indicator. |
| Card white | `#FFFFFF` | Card backgrounds, nav pill bg, active segment bg, white CTA pills on dark heroes, secondary button bg, flag-dot outline strokes (SVG `stroke="#FFFFFF"`). |
| Subdued card | `#FBFAF8` | "Locked" Recovery card bg (Today), action-chip bg (Calls doctor note). |
| Pure black | `#000000` | iOS status bar text + glyphs only. |

### Muted ink ramp (warm greys, dark → light)
| Value | Role |
|---|---|
| `#6B675F` | Secondary body text, mono citation links, inactive segment label, mono tag text on neutral `#EBE7E0` tags, "YOU FELT ILL" chart annotation, small SVG icon strokes (chips, chevron, external-link arrow). |
| `#8A867E` | Card subtitles ("each night, while you sleep"), stat unit text ("breaths a minute last night"), light helper text next to status line. |
| `#9A958B` | Tertiary: timestamps ("Tuesday 11 March, 6:31 pm"), goal index numbers, completed (struck-through) checklist text, icon strokes (padlock, package), "your usual range" in-chart caption, inactive nav icon stroke (`rgb(154, 149, 139)` = #9A958B). |
| `#A8A399` | Chart axis labels only (y-axis numbers, "2 WEEKS AGO"/"YESTERDAY", meter scale numbers). |

### Warm-grey surfaces & lines
| Value | Role |
|---|---|
| `#EBE7E0` | Warm-grey track: segmented-control track, progress-bar track, progress-ring track, meter track (Today), neutral tag bg ("58 SEC", "3 MIN", "LOCKED", "YOUR GOALS"). |
| `#E8E4DD` | Standard card border (1px). |
| `#E3DED5` | Nav pill border, active-segment border (1px). |
| `#DDD8CF` | Locked-card border + its white secondary button border. |
| `#EFECE6` | Chart horizontal gridlines, action-chip border. |
| `#F0EDE7` | 1px hairline divider inside cards. |
| `#CFC9BF` | Unchecked checkbox circle border (1.5px). |
| `#D9D4CB` | Vertical event marker line in the Timeline chart. |
| `#D9D3C9` | Inactive dots in the Calls dot-strip (14-day history). |

### Status colors (dot / text / 10%-tint bg)
| Status | Dot & accent | Text | Tag bg (tint) |
|---|---|---|---|
| Red — "NEEDS A LOOK" | `#DC2626` | `#A61B1B` | `#DC26261A` (= #DC2626 @ 10%) |
| Amber — "KEEPING WATCH" | `#D97706` | `#92580A` | `#F99C001F` (= #F99C00 @ 12%) |
| Green — "ALL CLEAR" / "READY IN…" / "SENT TO YOUR GP" | `#16A34A` | `#166534` | `#16A34A1A` (= #16A34A @ 10%) |
| Neutral — "LOCKED", "58 SEC", "YOUR GOALS" | (no dot) | `#6B675F` | `#EBE7E0` (solid, not tint) |

### In-SVG translucent fills (charts)
- `#1D1D1F0D` — "your usual range" baseline band on the Timeline line chart (5% ink).
- `rgb(29 29 31 / 22%)` — "YOUR USUAL" zone marker on the Today meter.
- `rgb(217 119 6 / 18%)` — amber zone of the Today meter.
- `rgb(220 38 38 / 14%)` — red zone of the Today meter AND the red comparison bar on Calls.
- `rgb(29 29 31 / 14%)` — neutral comparison bar on Calls ("USUAL NIGHT").
- `rgb(29 29 31 / 75%)` — sleep bedtime bars (Today card B).
- `rgb(29 29 31 / 70%)` — energy mini-columns (Plan goal 02).
- Highlight bar in both bar charts: solid `#16A34A` (latest/last bar).

### Overlay text & shadow
- `#FFFFFFD9` — hero eyebrow text on gradient panels (85% white).
- `#FFFFFF` — hero headline/body on gradient panels.
- `#2D281E1A` — nav pill drop shadow color.

---

## 2. Typography

Fonts: **Instrument Sans** (display/UI), **JetBrains Mono** (data, tags, labels), **Inter** (body). Stacks as written in JSX: `"Instrument Sans", system-ui, sans-serif` / `"JetBrains Mono", system-ui, sans-serif` / `"Inter", system-ui, sans-serif`. Status-bar clock is `system-ui, sans-serif`.

| Role | Family | Size/Line | Weight | Letter-spacing | Color |
|---|---|---|---|---|---|
| Page title ("Timeline", "Today", "Your plan", "Calls") | Instrument Sans | 28/34 | 700 | -0.02em | #1D1D1F |
| Hero headline (Timeline) | Instrument Sans | 20/26 | 600 | -0.01em | #FFFFFF |
| Hero headline (Plan) | Instrument Sans | 18/23 | 600 | — | #FFFFFF |
| Hero body (Today "Beacon's take", streams like chat) | Inter | 13/19 | 400 | — | #FFFFFF (ends with `▏` cursor glyph) |
| Hero eyebrow ("GUARDIAN · CHECKED 7:02 AM") | JetBrains Mono | 10/12 | 600 | 0.12em | #FFFFFFD9 |
| Card title, large (Timeline metric cards) | Instrument Sans | 17/22 | 600 | -0.01em | #1D1D1F |
| Card title, standard (Today/Plan/Calls) | Instrument Sans | 16/21 or 16/20 | 600 | -0.01em | #1D1D1F (#6B675F when locked) |
| Card subtitle | Inter | 12/16 | 400 | — | #8A867E |
| Big stat number (Timeline) | JetBrains Mono | 33/36 | 500 | -0.04em | #1D1D1F |
| Big stat number (Today) | JetBrains Mono | 30/32 | 600 | -0.04em | #1D1D1F |
| Stat unit text | Inter | 13/20 (Timeline) or 12/16 (Today) | 400 | — | #8A867E |
| Delta value ("2.3" beside up-arrow) | JetBrains Mono | 13/16 | 600 | — | #DC2626 |
| Delta caption ("2.3 ABOVE YOUR USUAL") | JetBrains Mono | 10/12 | 600 | 0.08em | #A61B1B |
| Status tag text (all caps) | JetBrains Mono | 9.5 or 10 /12 | 600 | 0.08em | status text color |
| Citation link ("BASED ON: WHOOP BREATHING STUDY (2020)") | JetBrains Mono | 10/12 | 500 | 0.08em (Today; none on Timeline) | #6B675F, `textDecoration: underline 1px`, `textUnderlinePosition: from-font` |
| Chart axis labels / x-labels ("2 WEEKS AGO") | JetBrains Mono | 9–9.5/12 | 500 | — | #A8A399 |
| In-chart annotation ("FLAGGED", "YOU FELT ILL", "NOW", "YOUR USUAL") | JetBrains Mono | 8.5–9 | 600 | 0.08em (where set) | #A61B1B red / #6B675F neutral |
| Insight line (bold body) | Inter | 13/19 | 500 | — | #1D1D1F |
| Body / card copy | Inter | 13/19 | 400 | — | #6B675F |
| CTA button label | Instrument Sans | 14.5/18 (cards), 14/18 (Plan hero), 13/16 (Calls "Call now") | 600 | — | #FFFFFF on black, #1D1D1F on white |
| Segmented control label | Inter | 13/16 | 600 active / 500 inactive | — | #1D1D1F active / #6B675F inactive |
| Checklist item | Inter | 13.5/18 | 400 | — | #1D1D1F; done: #9A958B + `line-through 1px` |
| Goal index ("01") | JetBrains Mono | 11/14 | 600 | — | #9A958B |
| Goal title | Instrument Sans | 14.5/18 | 600 | — | #1D1D1F |
| Progress caption ("5,400 / 8,000 TODAY", "68%") | JetBrains Mono | 10/12 | 500 | 0.08em | #6B675F |
| Timestamp / sub-meta | Inter | 11.5/14 | 400 | — | #9A958B |
| Small link row ("Note for your doctor") | Inter | 12.5/16 | 400 | — | #6B675F |
| Chip label ("Rest", "Fluids") | Inter | 12/16 | 500 | — | #1D1D1F |
| Mono meta ("CONF #BC-2481", "SENT TO YOUR GP…") | JetBrains Mono | 9.5–10/12 | 500–600 | 0.08em | #6B675F |
| Phone number | JetBrains Mono | 18/22 | 600 | — | #FFFFFF |
| Avatar initial "S" | Instrument Sans | 14/18 | 600 | #F5F2EF |
| iOS clock "9:41" | system-ui | 17/22 | 600 | — | #000000 |

Root artboard sets `fontSynthesis: none`, `WebkitFontSmoothing: antialiased`, `MozOsxFontSmoothing: grayscale` (some screens also set a default `fontSize: 12px / lineHeight: 16px` on the root).

---

## 3. Spacing & shape

- **Screen**: 390×844, `overflow: clip`, bg `#F5F2EF`, column flex.
- **Side margins**: 20px (`paddingInline: '20px'`) → content width **350px** on all cards/heroes. Status bar uses 24px inline.
- **Status bar**: paddingTop 21, paddingBottom 19; clock left, 82×22 SVG (signal/wifi/battery, black, battery shell at 0.35 opacity) right.
- **Header row**: paddingTop 12, paddingBottom 14; page title left; avatar right = 36×36 circle, bg #1D1D1F, radius 999.
- **Section rhythm**: blocks separated by `paddingBottom: 16px` (Timeline, Today) or tighter `10px` (Plan) / `8px` (Calls).
- **Card**: radius **20px**, 1px solid `#E8E4DD`, bg #FFFFFF, padding 20 (variants: `paddingBlock 16 / paddingInline 20` on Plan checklist, `14/20` and `13/20` on Calls compact cards). Internal column gaps 4–15px depending on density.
- **Status tag**: radius **7px**, `paddingBlock 5 / paddingInline 9`, gap 6 between 6×6 dot (radius 999) and label.
- **Gradient hero panel**: width 350, radius 20, `overflow: clip`, `position: relative`, padding 18, column, `justifyContent: flex-end`, gap 6–8. Heights: Timeline **128px**, Today **112px**, Plan **158px** (fits CTA), Calls **132px**. Background is an absolutely-positioned `<div>` with `backgroundImage: url(...)`, `backgroundSize: cover`, `backgroundPosition: 50%`: 350×350 at `top: -60px` (Timeline) or `top: -80px` (Today, Plan); Calls uses 560×560 at `left: -110px, top: -180px`. Plan and Calls panels additionally set `backgroundColor: #1D1D1F` beneath the image. All text/CTA children are `position: relative` to sit above the image.
- **Black pill CTA**: height **46px**, radius 999, bg #1D1D1F, centered label, full card width. Secondary variant: bg #FFFFFF + 1px #DDD8CF border, ink label. On-hero white CTAs: 44px full-width (Plan, with 16×12 voice icon, gap 8) and 38px with `paddingInline 18` (Calls "Call now").
- **Range picker (segmented)**: track bg `#EBE7E0`, radius 999, padding 2, gap 2, `width: fit-content`. Each segment radius 999, `paddingBlock 7 / paddingInline 16`. Active: bg #FFFFFF + 1px #E3DED5 border. Inactive: transparent.
- **Floating pill nav**: `position: absolute; left: 71px; top: 756px`. White pill: bg #FFFFFF, 1px #E3DED5 border, radius 999, padding 8, gap 4, shadow `#2D281E1A 0px 10px 24px`. Five 46×46 circular slots (radius 999); icons are 21×21 SVGs, `strokeWidth 1.6`, inactive stroke `rgb(154, 149, 139)`. Active slot: bg `#1D1D1F` circle, icon stroke `rgb(255, 255, 255)` (the pulse icon uses strokeWidth 2). Icon order left→right: link/connect, sun (Today), pulse/activity (Timeline), check-square (Plan), phone (Calls).
- **Bottom fade**: absolute 390×106 at `top: 738px`: `linear-gradient(in oklab 180deg, oklab(96.3% 0.002 0.005 / 0%) 0%, oklab(96.3% 0.002 0.005 / 85%) 45%, oklab(96.3% 0.002 0.005) 80%)` — paper fading in under the nav.
- **Home indicator**: 134×5, radius 999, #1D1D1F, absolute `left: 128px, top: 831px`.
- **Divider**: 1×full-width, `#F0EDE7`.
- **Progress bar**: 8px tall, radius 999, track #EBE7E0, fill #1D1D1F (width `round(68%, 1px)`).
- **Progress ring**: 46×46 SVG, circle r=19, strokeWidth 5, track #EBE7E0, arc #1D1D1F with `strokeLinecap round`, `strokeDasharray "59.7 119.4"` (=2/4), rotated -90°, center label JetBrains Mono 10/600.
- **Checklist row**: `minHeight 40`, gap 12. Checkbox 22×22 circle — done: bg #1D1D1F with white 11×9 check (stroke 1.6); todo: bg #FFFFFF, 1.5px #CFC9BF border.
- **Action chip**: radius 999, bg #FBFAF8, 1px #EFECE6 border, `paddingBlock 6 / paddingInline 12`, gap 6, 14×14 icon stroke #6B675F @1.5.

---

## 4. Component inventory

1. **Status bar** — row: "9:41" (system-ui 17/600) centered in left half; 82×22 black SVG cluster right. Inline 24, top 21, bottom 19.
2. **Header + avatar** — space-between row: page title (Instrument Sans 28/700/-0.02em) + 36px ink circle with initial "S" (14/600, color #F5F2EF).
3. **Gradient hero panel** — rounded 20 clip, bottom-anchored column: mono eyebrow (10/600/0.12em, #FFFFFFD9) → white headline (Instrument Sans 18–20/600); optional white CTA pill. Remote gradient image srcs (one per screen):
   - Timeline: `https://app.paper.design/file-assets/01KXS8F9N0WH2034CWX5JBH4WH/3JSPA7F7MS23SJMHCC1YB5224B.webp`
   - Today: `https://app.paper.design/file-assets/01KXS8F9N0WH2034CWX5JBH4WH/5ECP83FWQSCKDTCZC8HZN7375K.webp`
   - Plan: `https://app.paper.design/file-assets/01KXS8F9N0WH2034CWX5JBH4WH/5RMC1BVZ0QTT8S1ERTANAAZBH9.webp`
   - Calls: `https://app.paper.design/file-assets/01KXS8F9N0WH2034CWX5JBH4WH/4TJ6P9QKQ5Y1FM5EFMMCB2TE57.webp`
4. **Range picker** — segmented pill on #EBE7E0 track; "2 weeks" active (white + #E3DED5 border, Inter 13/600), "3 months" / "This year" inactive (Inter 13/500 #6B675F).
5. **Metric card (Timeline)** — structure: header row (title 17/600 + subtitle 12 #8A867E | status tag) → stat row (mono 33/500 stat + unit + red arrow (11×11 SVG stroke #DC2626 @1.7) + mono red delta) → chart (310×170 SVG) → x-labels row → insight (Inter 13/500 ink) → citation row (underlined mono + 10×10 external-arrow SVG) → black pill CTA "Ask why we flagged this". Collapsed variant = header row only (Resting heart rate, amber tag).
6. **Status tags** — dot + mono uppercase: red `#DC26261A`/`#A61B1B`/dot `#DC2626`; amber `#F99C001F`/`#92580A`/dot `#D97706`; green `#16A34A1A`/`#166534`/dot `#16A34A`; neutral `#EBE7E0`/`#6B675F` (no dot).
7. **Line chart (Timeline)** — 310×170 SVG: 3 gridlines `#EFECE6` at y 20/85/150; y labels 18/16/14 (mono 9.5/500 #A8A399); baseline band `rect y=114 h=33 rx=2 fill=#1D1D1F0D` captioned "your usual range" (mono 9, #9A958B, right-anchored); vertical event line `#D9D4CB` with "YOU FELT ILL" label (mono 9/600 #6B675F); data path stroke `#1D1D1F` @2, round caps; end dot r4 ink w/ 2px white stroke; flag dots r5 `#D97706` and r5.5 `#DC2626` (white 2px strokes), "FLAGGED" above red dot (mono 9/600/0.08em #A61B1B).
8. **Meter / severity strip (Today)** — 310×58 SVG: full-width track `rect h=14 rx=7 #EBE7E0`; amber zone `rgb(217 119 6 / 18%)`; red zone `rgb(220 38 38 / 14%)` rx7; "usual" marker `rect rx=3 rgb(29 29 31 / 22%)` labeled "YOUR USUAL" below (mono 8.5/600 #6B675F); "NOW" above (mono 8.5 #A61B1B) with r8 `#DC2626` dot, 2.5px white stroke; scale numbers 13/17/19 (mono 9/500 #A8A399).
9. **Sleep bar chart (Today)** — 310×56 SVG, 14 bars w=14 rx=4, spacing ~22.77; fill `rgb(29 29 31 / 75%)`, last bar solid `#16A34A`.
10. **Locked card (Today)** — bg #FBFAF8, border #DDD8CF; padlock icon (#9A958B strokes), muted title, "LOCKED" neutral tag, body copy, white secondary button "Connect a wearable" (46px, #DDD8CF border).
11. **Goals card (Plan)** — "YOUR GOALS" neutral tag; numbered rows (mono index 11/600 #9A958B, fixed 22px slot) with goal title 14.5/600; row 01 has progress bar + caption row; row 02 has 84×26 energy-columns SVG (7 bars w=8 rx=2.5, `rgb(29 29 31 / 70%)`, last `#16A34A`); rows split by #F0EDE7 divider.
12. **Weekly checklist card (Plan)** — header "This week" + 46px progress ring "2/4"; 4 rows minHeight 40: done rows (ink circle + white check, struck grey text) then todo rows (outlined circle, ink text).
13. **Call log card (Calls)** — title + duration tag ("58 SEC" neutral) / timestamp; summary body (Inter 13/19 #6B675F); divider; "NOTE FOR YOUR DOCTOR" mono heading (9.5/600/0.08em); **comparison bars** 308×58 SVG: neutral bar `rx=9 rgb(29 29 31 / 14%)` labeled "USUAL NIGHT" + value "14.8" (mono 10.5/600 #6B675F); red bar `rgb(220 38 38 / 14%)` labeled "LAST 2 NIGHTS" + red dot r5.5 + "17.1 /MIN" (mono 10.5/700 #A61B1B); **dot strip** 308×18 SVG: 12 dots r4.5 `#D9D3C9`, then r5.5 `#D97706` and r5.5 `#DC2626` with 1.5px white strokes; mono caption "BREATHING +2.1/MIN ABOVE USUAL · 2 NIGHTS"; row of 3 action chips (Rest / Fluids / Check in 48h); green-dot status line "SENT TO YOUR GP · TUE 6:32 PM".
14. **Collapsed call card (Calls)** — title + "3 MIN" tag / timestamp / chevron-down + "Note for your doctor" link row (Inter 12.5 #6B675F).
15. **Guardian line hero (Calls)** — dark gradient panel: mono eyebrow "YOUR GUARDIAN'S LINE · ANY TIME"; row: phone number (mono 18/600 white) + white "Call now" pill (38px, ink 13/600 label).
16. **Order card (Calls)** — single-row card (`paddingBlock 13`): package icon (18×18, #9A958B @1.4) + title "Test kit ordered" (Instrument Sans 14/600/-0.01em) over "Arrives Thursday" (Inter 11.5 #9A958B) | right mono "CONF #BC-2481" (10/600/0.08em #6B675F).
17. **Floating pill nav / bottom fade / home indicator** — see §3.

---

## 5. Per-screen layout recipes (top → bottom)

All screens: status bar → header+avatar → content sections → (absolute overlay: bottom fade at y738, nav pill at y756, home indicator at y831).

**Timeline** (hero at TOP): header "Timeline" → gradient hero (128px, "GUARDIAN · CHECKED 7:02 AM" / "One thing needs your eyes today, Sarah.") → range picker → full metric card (Breathing rate, red tag, stat 17.1, line chart, insight, citation, CTA) → collapsed metric card (Resting heart rate, amber tag; clipped by fade).

**Today** (gradient panel MID-PAGE): header "Today" → status line (7px green dot + "READY IN 1.4 SECONDS" mono green + "fresh from last night's data" Inter #8A867E) → prediction card ("You might be coming down with something", red tag, stat 17.1 + delta, meter SVG, body, black CTA "See what to do", citation) → **"BEACON'S TAKE" gradient panel** (112px, streaming Inter body ending in `▏`) → sleep card ("Your sleep is steady", green tag, bar chart, body) → locked Recovery card (clipped by fade).

**Plan** (gradient CTA at BOTTOM of content): header "Your plan" → goals card (YOUR GOALS tag, goal 01 with progress bar 68%, divider, goal 02 with energy columns) → weekly checklist card ("This week", 2/4 ring, 4 items) → **check-in call gradient panel** (158px, "NEXT CHECK-IN CALL · TUE 22 JULY, 6:30 PM" / "Anything on your mind? Don't wait." / white 44px CTA "Call my guardian now" with voice icon).

**Calls** (guardian-line gradient at BOTTOM): header "Calls" → full call-log card (Check-in call, doctor note, comparison bars, dot strip, chips, GP status) → collapsed call card (Welcome interview) → **guardian's line gradient panel** (132px, phone number + "Call now" pill) → order card (Test kit ordered; clipped by fade).

Nav active state per screen: Timeline → 3rd slot (pulse), Today → 2nd (sun), Plan → 4th (check-square), Calls → 5th (phone).
