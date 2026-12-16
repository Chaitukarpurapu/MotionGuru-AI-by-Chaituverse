# VIDEO.md — Open Video Blueprint Specification (`v1.0`)

**MotionGuru AI by Chaituverse** defines `VIDEO.md` as an open, versioned, human-readable and AI-agent-executable production blueprint for any video (filmed, AI-generated, animated, or coded).

## Design Rules
1. **Measured vs. Estimated Transparency:** Every property extracted from media must be labeled as `[MEASURED]` (directly probed via FFprobe, audio DSP, or frame pixels) or `[ESTIMATED]` (inferred from visual/editing heuristics such as likely lens focal length, lighting setup, or production method).
2. **No Fabricated Certainty:** Never claim exact knowledge of proprietary tools used to produce an external reference video unless metadata explicitly proves it.
3. **Companion Machine-Readable Bundle:** Every `VIDEO.md` directory pairs with 8 structured JSON files:
   - `VIDEO.json` — Top-level metadata, VIDEO DNA fingerprint, confidence summary
   - `TIMELINE.json` — Non-destructive multitrack timeline schema (`2.0`)
   - `ASSETS.json` — Asset manifest with license, source, attribution, and local/free alternative
   - `AUDIO.json` — Loudness, noise floor, speech rate, music presence, SFX cues
   - `CAMERA.json` — Shot camera presets, 3D vs 2D simulation classification, easing curves
   - `CAPTIONS.json` — Multilingual word/sentence segments, style preset, safe-zone check
   - `STYLE.json` — Color palette, typography system, editing intensity, visual hierarchy rules
   - `RENDER.json` — Deterministic render settings, performance mode, export preset, QC results

## Required `VIDEO.md` Sections
Every generated `VIDEO.md` includes these 17 standardized headings:
1. `# Video Overview`
2. `# Creative Direction`
3. `# Storytelling Structure`
4. `# Production Method`
5. `# Visual Design System`
6. `# Shot-by-Shot Breakdown`
7. `# Camera and Cinematography`
8. `# Motion Design`
9. `# Typography and Captions`
10. `# Lighting and Colour`
11. `# Sound Design`
12. `# Asset Manifest`
13. `# Technical Architecture`
14. `# Remake Instructions` (Traditional NLE, Code-based Three.js/Canvas, AI-assisted, CPU-friendly local)
15. `# Reusable Components`
16. `# Rendering and Export`
17. `# Quality Control`

## Working Example
See `examples/ai-technology-demo/VIDEO.md` and its 8 companion JSON files generated directly by MotionGuru's Reference Decoder & Director pipeline.
