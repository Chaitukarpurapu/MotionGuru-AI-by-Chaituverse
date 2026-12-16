# Research Index (`RESEARCH.md`)

See the full audited technical evaluations in:
- [docs/repository-research.md](docs/repository-research.md) — Detailed evaluation of all 16 core open-source repositories + 13 supplementary video/animation projects (verified 2026-12-14).
- [docs/license-audit.md](docs/license-audit.md) — Commercial usage, redistribution, and compliance boundaries.
- [docs/dependency-map.md](docs/dependency-map.md) — CPU-first fallbacks and optional extras.
- [FREE_RESOURCES.md](FREE_RESOURCES.md) — Free-first catalog of motion, audio, stock, 3D, icon, typography, UI, and local AI resources.

## Key Architectural Takeaways from Research
1. **Unlimited Commercial Rendering:** Pairing Pillow + FFmpeg (`filter_complex_script`) with optional HyperFrames (`Apache 2.0`) avoids per-seat or team-size license triggers while running reliably on CPU-only Windows laptops.
2. **Human-Approved Cuts Over Blind Trimming:** `auto-editor` and basic dB thresholds cut meaningful pauses; MotionGuru keeps cuts proposal-first (`pending` -> `cut`/`keep`) with micro-fades and transcript remapping.
3. **Resilient Segmentation:** MediaPipe Selfie Segmentation provides behind-presenter text/3D placement, but drops cleanly to a safe negative-space side-panel composition whenever confidence drops or `mediapipe` is absent.
4. **Multilingual Code-Switched Speech:** Combining `faster-whisper` (`int8` CPU) with custom spelling/brand pronunciation dictionaries and transliteration rules handles English, Telugu, Tinglish, Hindi, and Hinglish without cloud dependencies.
