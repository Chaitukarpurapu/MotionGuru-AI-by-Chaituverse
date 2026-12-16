# MotionGuru AI by Chaituverse

> **Imagine it. Direct it. Render it.**  
> A **100% Free, Local-First, CPU-Compatible AI Video Editing Ecosystem** for creators, developers, and agencies — combining **CapCut-style depth editing**, **Three.js 3D mirror studio stages**, **MediaPipe behind-presenter segmentation**, **46 multilingual Tinglish/Hinglish/Telugu caption styles**, **4,210+ Pro SFX**, and **`VIDEO.md` reverse-engineering blueprints**.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000.svg)](apps/web/package.json)
[![Three.js r187](https://img.shields.io/badge/Three.js-r187%20MIT-049EF4.svg)](docs/hyperframes-shotcraft-architecture.md)
[![CPU Friendly](https://img.shields.io/badge/Windows%20CPU-Zero%20Paid%20APIs-10B981.svg)](docs/QUICKSTART.md)

<p align="center">
  <img src="docs/media/hero-banner.webp" alt="MotionGuru AI by Chaituverse — 3D Motion, Captions & Sound Engine" width="100%" />
</p>

## Before & After Creative Vision *(Visual Direction)*

| Raw Studio Clip *(Before)* | AI-Directed 3D Typography + Globe + Tinglish Captions *(After)* |
| :---: | :---: |
| <img src="docs/media/concept-before.webp" alt="Raw Studio Clip Before Editing" width="320" /> | <img src="docs/media/concept-after.webp" alt="AI-Directed 3D Typography, Globe, and Captions" width="320" /> |

---

## Why Creators & Developers Switch to MotionGuru AI

Most AI editing repos either charge recurring SaaS fees, rely on paid cloud GPU APIs, or wrap React **Remotion** (which requires a paid Company License once a team exceeds 3 people). **MotionGuru AI keeps every core pipeline MIT / Apache-2.0 and runnable offline on a standard Windows CPU laptop:**

| Feature Category | Proprietary / Paid-Limited Tools | MotionGuru AI (MIT / Apache-2.0 Local Engine) |
|---|---|---|
| **3D Extruded Typography & Mirror Stage** | Cinema 4D, After Effects Element 3D, or `@remotion/three` | Offline `fontTools` TTF→SVG + **Three.js r187** (`SVGLoader`, `ExtrudeGeometry`, `Reflector` mirror floor, volumetric spotlights, stone/spark debris) |
| **Behind-Presenter Map & Type Depth** | CapCut Pro Cutout / Paid Cloud Matting | **MediaPipe Tasks `ImageSegmenter`** (~250 KB CPU XNNPACK) + dual-plane zero-disk Chromium→FFmpeg alpha pipe |
| **Multilingual Kinetic Captions** | Submagic / FluxoCut ($19–$49/mo) | **46 Caption Styles** (30 core + 16 dual-font Hinglish/Tinglish templates: `script_duo`, `mint_pop`, `paper_tags`, `kinetic_stack`, native Telugu Unicode) |
| **HyperFrames & ShotCraft Workflows** | Paid Research Previews / Remotion Commercial Tier | Open shot cookbook + `PhysicalInsert`, `RackFocusCard`, `RewindGlitchCut`, `EdgeMicroCredit`, `GeoMapPin`, `Studio3DStage` |
| **Sound Design & Mastering** | Paid SFX Subscriptions | **28 Synthesized 48kHz WAV Generators** + Local Pack Indexer (SHA-256) + FFmpeg sidechain ducking + `-14 LUFS` `loudnorm` |
| **Reverse-Engineering Blueprints** | Manual breakdowns | Automated `VIDEO.md` (17 sections) + 8 machine-readable JSON companion files separating `[MEASURED]` facts from `[ESTIMATED]` cues |

Deep dive with runnable snippets: [docs/hyperframes-shotcraft-architecture.md](docs/hyperframes-shotcraft-architecture.md)

---

## Complete End-to-End 30s Demo Showcase

Explore [`examples/complete-30s-ai-reel/`](examples/complete-30s-ai-reel/README.md) (`scripts/build_master_reel.py`), which edits raw creator talking-head clips into a mastered 9:16 Tinglish reel featuring:

1. **Behind-Presenter Geo Radar Map (`02.65–07.05s`):** MediaPipe matte extracts the skydiving speaker silhouette in front of an animated coastal Andhra Pradesh vector map locking onto **Eluru (`16.71°N 81.09°E`)** + giant `"ELURU"` depth typography.
2. **HyperFrames Editorial & Rewind Beats (`07.10–16.70s`):** `PhysicalInsert` paper callout (`4 HRS / REEL`), VHS `<< AUTO-EDIT` `RewindGlitchCut`, `RackFocusCard`, and crisp `mint_pop` captions.
3. **Rooftop 3D Proof (`16.70–26.70s`):** Isometric `Phone3D`, glossy `ThreeDEmoji`, live pulsing `AudioWaveformBar`, and `paper_tags` → `script_duo` → `mint_pop` rhythm switches.
4. **Three.js Wet Mirror Studio End-Card (`26.70–30.00s`):** Sculpted chrome **`GURU`** monolith landing onto a reflective `Reflector` studio floor with volumetric spotlight beams and Pro `-14 LUFS` SFX hits.

### Verified CPU-Rendered Outputs (`Chromium Pipe + Three.js + MediaPipe`)

| Behind-Presenter Eluru Geo Map (`GeoMapPin`) | Three.js Wet Mirror Floor (`Studio3DStage`) | Zero-Disk Pipe UI & 3D Emojis |
| :---: | :---: | :---: |
| <img src="docs/media/render-geomap-behind.webp" alt="Behind-Presenter Eluru Geo Radar Map" width="260" /> | <img src="docs/media/render-3d-stage.webp" alt="Three.js Wet Mirror Floor Extruded GURU Monolith" width="260" /> | <img src="docs/media/render-pipe-2s.webp" alt="Zero-Disk Pipe 3D Phone and Emoji Preview" width="260" /> |

<p align="center">
  <img src="docs/media/render-30s-sheet.webp" alt="Complete 30s Stitched 9:16 Tinglish Reel — 15-Frame Contact Sheet" width="100%" />
</p>
<p align="center">
  <sub>Actual 15-frame contact sheet exported from <code>output_master_reel.mp4</code> (720×1280 @ 24fps, QC <code>PASS</code>, -14 LUFS)</sub>
</p>

<p align="center">
  <img src="examples/cursor-morph-widget/contact_sheet.png" alt="Zero-Disk Pillow Cursor Morph UI Widget Render" width="92%" />
</p>
<p align="center">
  <sub>Deterministic Python + Pillow damped-spring Cursor Morph UI Widget render (12-frame contact sheet)</sub>
</p>

### 35 Creative Styles & Visual Direction Boards

<p align="center">
  <img src="docs/media/style-matrix-35.webp" alt="MotionGuru AI 35 Creative Direction Styles" width="100%" />
</p>

| Presenter & Explainer | Photography & Cameras | 3D Emojis & Carousels |
| :---: | :---: | :---: |
| <img src="docs/media/board-presenter.webp" alt="Presenter & Explainer Style Board" width="290" /> | <img src="docs/media/board-photo.webp" alt="Photography & Camera Style Board" width="290" /> | <img src="docs/media/board-emoji-carousel.webp" alt="3D Emojis & Swipe Carousels Style Board" width="290" /> |
| **Illustrated Storytelling** | **Handcrafted Clay, Paper & Felt** | **Kinetic Motion, Glass UI & Portal FX** |
| <img src="docs/media/board-illustrated.webp" alt="Illustrated Storytelling Style Board" width="290" /> | <img src="docs/media/board-handcrafted.webp" alt="Handcrafted Clay Paper & Felt Style Board" width="290" /> | <img src="docs/media/board-motion.webp" alt="Kinetic Motion & VFX Style Board" width="290" /> |

Plus see the synthetic talking-head starter fixture in [`examples/ai-technology-demo/`](examples/ai-technology-demo/README.md).

---

## Architecture

```text
Next.js 16 Studio (apps/web, 21 Pages)   CLI (src/motionguru)   MCP & Claude Skills (.claude-plugin/, skills/)
               \                                  |                                  /
                +---------------------------------+---------------------------------+
                                                  |
                                  FastAPI + SQLite (apps/api)
                                                  |
     +-------------------+------------------+-----+-------------+-------------------+-------------------+
     v                   v                  v                   v                   v                   v
 Analyzer        Segmentation        Transcription         Director            Sound Vault         Rendering
(FFprobe/CV)  (MediaPipe Matte)   (46 Styles/Tinglish)   (VIDEO.md/NL)       (SFX/-14 LUFS)    (Three.js + FFmpeg)
                                                  |
                                     AI Quality Control (validator.py)
```

---

## Windows Quick Start (CPU Laptop Ready)

**Prerequisites:** Python `3.10+`, Node.js `20+`, FFmpeg & FFprobe on `PATH`.

```powershell
git clone https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse.git
cd MotionGuru-AI-by-Chaituverse
.\setup.ps1
.\start.ps1
```

Then open:
- **Web Studio & Shot Cookbook:** `http://127.0.0.1:3000` (`/studio`, `/motion`, `/3d`, `/captions`, `/decode`)
- **FastAPI Backend Docs:** `http://127.0.0.1:8000/docs`

### Essential CLI Commands

```powershell
# Inspect local hardware, FFmpeg filters, and active modules
motionguru doctor

# Auto-edit a Tinglish talking-head clip with CPU-safe pipeline
motionguru autoedit input.mp4 --language tinglish --style cinematic --captions script_duo --sfx auto --aspect 9:16 --output output.mp4

# Apply natural-language edits in Tinglish or English
motionguru edit-nl output.project.json "5 seconds daggara globe add cheyi." --output output.project.json

# Reverse-engineer any reference video into VIDEO.md + 8 companion JSONs
motionguru decode input.mp4 --output blueprint/

# Validate output MP4 streams, black/freeze frames, clipping & caption pacing
motionguru quality-check output.mp4 --project output.project.json
```

---

## Verification & Testing

```powershell
# Python engine + segmentation + Three.js pipeline + FastAPI integration tests
.\.venv\Scripts\python.exe -m pytest -q

# Frontend TypeScript, ESLint, Next.js build & Playwright desktop/mobile E2E suite
cd apps\web
npm run typecheck
npm run lint
npm run build
npx playwright test
```

---

## License, Hardware Honesty & Author

- **License:** MIT ([LICENSE](LICENSE)). Third-party tool evaluations and license boundaries (including Remotion's <=3 headcount rule, GSAP's non-compete, and optional `edge-tts` GPL isolation) are audited in [docs/license-audit.md](docs/license-audit.md) and [docs/repository-research.md](docs/repository-research.md).
- **Hardware Truth:** Core analysis, 46 caption styles, 28 SFX synthesis, MediaPipe CPU segmentation (~250 KB float16 model), and Three.js SwiftShader / Pillow+FFmpeg video rendering execute locally on CPU-only Windows laptops without a dedicated GPU.
- **Author:** **Chaitanya Kishore Karpurapu** · **Chaituverse** (`github.com/Chaitukarpurapu`)
