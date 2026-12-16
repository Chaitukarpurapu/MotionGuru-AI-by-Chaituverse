# moments.md — Tinglish / Hinglish Signature Captions Style Bible

## 1. Layout & Safe Zones (Measured for 720x1280 & 1080x1920)
- **Lower Caption Lane:** Centered `x = 0.50W`, vertical baseline `y = 0.76H–0.82H` (margin `>= 0.06W` left/right).
- **Top Headline / Slam Band:** Centered `x = 0.50W`, `y = 0.06H–0.14H` (use only when speaker face top `>= 0.16H`).
- **Reading Speed:** Target `12–16 chars/s` (`score_readability() >= 85/100`).

## 2. Dual-Font Typographic Pairings
| Preset ID | Display Face | Accent Brush / Secondary Face | Primary Color | Accent Color |
|---|---|---|---|---|
| `script_duo` | Impact / Condensed Uppercase | Brush Script / Italic `-5deg` | `#FDE047` | `#F43F5E` |
| `paper_tags` | Georgia Bold | Angled Kraft Tape Tags `-3deg/+2.5deg` | `#FFFFFF` | `#EA580C` |
| `mint_pop` | Impact Condensed | Tight Clean Label Above | `#FFFFFF` | `#34D399` |
| `red_signature` | Impact Heavy | Clean White Brush Script Overlay | `#EF4444` | `#FFFFFF` |
| `hand_underline` | Handwritten Cursive | Animated Marker Underline | `#FFFFFF` | `#F97316` |
| `active_word` | Sans Bold `800` | Soft Glow Cyan Pill | `#FFFFFF` | `#38BDF8` |

## 3. Moment Library
- **C1 · Phrase Lockup (Standard):** Appear at segment word start, keep 2–4 words grouped naturally, highlight active word in real time (`0.14s` release tail), hide completely during `>0.45s` breath pauses.
- **T1 · Top Keyword Extruded Slam:** Extruded 3D chrome focal keyword above presenter (`ExtrudedText3D`) anchored on opening hook or contrast turn.
- **E1 · 3D Glossy Emoji Accent:** `ThreeDEmoji` (`🤯`, `🚀`, `🔥`, `✨`) popping on reaction/punchline beats in upper corner negative space (`spring(omega=28, zeta=0.72)`).
