---
name: "01-caption-tinglish-didone"
description: "Applies MotionGuru's signature Hinglish/Tinglish dual-font or Butter-Didone caption system over untouched footage, delivering either a rendered H.264 MP4 via MotionGuru's pipe renderer or a customized Google Flow master prompt."
---

# 01 · Tinglish / Hinglish Signature Captions (`SKILL.md`)

Style bible lives in [moments.md](moments.md). Always read it before planning.

## 1. Input Cases & Gate
| Case | User Supplied | Action |
|---|---|---|
| C0 | Nothing | Ask once: (1) video or script topic, (2) language profile (`tinglish`/`hinglish`/`te`/`en`), (3) render MP4 or Google Flow prompt. |
| C1 | Script only | Run `syllable_spread_timings()` (`engine/transcription/subtitles.py`) and ask whether to render locally or export Flow prompt. |
| C2 | Video + Script | Proceed immediately. |
| C3 | Video only | Inspect RMS speech bursts (`silencedetect` / ASR) and lock verified words before placing captions. |

## 2. Hard Rules
1. **Footage is sacred:** Never crop-distort faces, change speed, or overwrite the source recording (`-c:a copy` voice preservation when unmixed).
2. **Word-for-word audit:** Every caption chunk + top slam word must match the speaker's exact script/transcription.
3. **Never cover a speaking face:** Keep lower captions inside `y = 0.72H–0.84H` and place giant top slam titles only when face top sits below `0.15H`.
4. **QA Contact Sheet Mandatory:** Run `generate_contact_sheet()` + `run_quality_check()` before delivering `output.mp4`.

## 3. Execution Options
- **Local MP4 Render (MotionGuru Pipe Engine):** Configure `project["tracks"]["captions"]["style"]` (`script_duo`, `paper_tags`, `mint_pop`, `red_signature`, `italic_glow`, `active_word`) and render with `render_project_pipe_chromium()`.
- **Google Flow Master Prompt:** Load `google_flow_prompts/01-caption-tinglish-didone/prompt.md`, inject `SCRIPT` and accent hex, and return ready-to-paste prompt.
