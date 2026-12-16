# Architecture Decode: Skill-Based AI Video Ecosystems (`claude-editing-skills`)

Forensic engineering breakdown of `pihu26112005/claude-editing-skills` (`plugin v0.57.0`, `MIT`) inspected directly from its archive source, showing **how AI and rendering technology work** without paid video-model API credits—and how those exact techniques are implemented in **MotionGuru AI by Chaituverse**.

---

## 1. Core Design Philosophy

Instead of hardcoding one giant prompt or charging cloud GPU render credits, the ecosystem packages each video style as a self-contained **Agent Skill Folder** inside a `.claude-plugin` marketplace repository (`plugin.json` + `marketplace.json`):

1. **`SKILL.md` (Agent State Machine):** Strict `C0..C5` input case table (ask missing inputs once cleanly), hard `"Footage is sacred"` fidelity guards, word-for-word caption audits, contact-sheet QA gates before final encode, and **Dual-Output choice**:
   - **Option A:** Render final MP4 locally via Python + Chromium/Pillow + FFmpeg.
   - **Option B:** Emit a customized **Google Flow / Veo Master Prompt** (`google_flow_prompts/*/prompt.md`).
2. **`moments.md` / `description.md` / `system.md` (Deterministic Style Bible):** Frame-measured layout fractions (`y = 0.79H`), exact typography scales/optical sizes, closed-form damped spring equations (`omega`, `zeta`), colors, and named visual moments (`T1`, `C1`, `K1`, `E1`).

---

## 2. Three Zero-Credit Rendering Pipelines Decoded

| Pipeline Pattern | Reference Example | How Frames Are Rendered | Audio & Timing Strategy |
|---|---|---|---|
| **A. Pure Pillow + NumPy Raw Pipe** | `155-ai-website-showcase-reel`, `110-graphics-cursor-morph-widget` | Pure Python vector drawing + Gaussian shadows + closed-form `damped_spring(t, omega, zeta)` writing RGB frames directly to FFmpeg `rawvideo` stdin (`0` PNG disk files). | Pre-planned beat timeline synced with UI clicks/whooshes (`-14 LUFS`). |
| **B. Headless Chrome `canvas.toDataURL` Pipe + Debug Stills** | `170-ai-deadpan-3d-story`, `176-ai-maps-graphics-story` | Local HTTP static server + Playwright Chromium running deterministic `window.draw(t)` at exact `t = i / fps`. Captures `still t1,t2` QA images first, then pipes frames directly into `ffmpeg -f image2pipe -i -`. | Free `edge-tts` (`WordBoundary` millisecond timestamps) or `silencedetect` + **syllable-weight spreading** (`len(word) + 2`) across Devanagari/Roman Hinglish scripts. |
| **C. Open Public-Domain 3D/Geo Assets** | `170` (Rocketbox), `176` (Maps), Google Fonts | Downloads MIT **Microsoft Rocketbox** rigged avatars (`AK_01..52` ARKit morphs + two-bone IK), NASA Blue Marble + Natural Earth map polygons, and SIL OFL Variable TTFs on setup. | Modular `sound.json` referencing dialogue line anchors (`"line.start+0.2"`, `"line.3"`). |

---

## 3. Native Implementations Added to MotionGuru AI

- **Zero-Disk Chromium Streamer & Still QA Mode:** [`scripts/stream_canvas_frames.mjs`](../scripts/stream_canvas_frames.mjs) + `render_project_pipe_chromium` & `render_project_still_chromium` in [`engine/rendering/html_renderer.py`](../engine/rendering/html_renderer.py).
- **Closed-Form Damped Spring Physics (`damped_spring`):** Added to [`engine/timeline/schema.py`](../engine/timeline/schema.py) and powering [`engine/rendering/cursor_morph.py`](../engine/rendering/cursor_morph.py) (`1080x1080 @ 30fps` seamless Cursor Morph UI widget loop piped to FFmpeg with Pro SFX sync).
- **Syllable-Weight Hinglish/Tinglish Aligner (`syllable_spread_timings`):** Added to [`engine/transcription/subtitles.py`](../engine/transcription/subtitles.py).
- **Claude Code / AGY Plugin & Dual-Output Skill Bibles:** Added [`.claude-plugin/plugin.json`](../.claude-plugin/plugin.json), [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json), modular skill packs under [`skills/`](../skills), and matching Google Flow master prompts under [`google_flow_prompts/`](../google_flow_prompts).
