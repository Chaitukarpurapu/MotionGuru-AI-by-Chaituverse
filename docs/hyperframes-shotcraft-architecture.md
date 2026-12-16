# HyperFrames, `3d-type-v1` & ShotCraft Architecture inside MotionGuru AI

This document maps every visual effect observed in modern code-driven video editing systems — **`video-shotcraft`** (shot recipes + workbench), **`@liu8in` / HyperFrames** (behind-subject typography, rack focus, physical inserts, edge telemetry), **`3d-type-v1.mp4`** (monumental 3D studio typography on a wet mirror floor), and **CapCut Pro workflows** — directly to MotionGuru AI's **100% free, local CPU, MIT / Apache-2.0** codebase.

---

## 1. Free Open-Source Stack Comparison (Zero Paid Subscriptions, Zero Team-Size Lock-in)

| Capability | Commercial / Limited Alternative | MotionGuru AI Open Implementation (MIT / Apache-2.0) | Where It Lives in This Repo |
|---|---|---|---|
| **3D Extruded Typography & Mirror Floor** | Cinema 4D, Element 3D, or Remotion `@remotion/three` (4+ team commercial license) | Offline `fontTools` TTF→SVG outline extractor + **Three.js r187** (`SVGLoader`, `ExtrudeGeometry`, `Reflector` wet floor, `SpotLight`, `DodecahedronGeometry` debris) inside local Chrome SwiftShader WebGL | `engine/rendering/font_geometry.py`, `engine/rendering/html_renderer.py` (`Studio3DStage`, `MetalType3D`) |
| **Person Cutout & Map Behind Presenter** | CapCut Pro Cutout / After Effects Roto Brush / Paid Cloud Matting APIs | **MediaPipe Tasks `ImageSegmenter`** (`selfie_segmenter.tflite`, ~250 KB CPU XNNPACK, temporal EMA smoothing + morphological feathering) + OpenCV `grabCut` fallback + safe side-panel fallback | `engine/segmentation/__init__.py` (`extract_presenter_matte_video`, `segment_presenter_frame`) |
| **Dual-Plane Depth Compositing** | NLE multi-track alpha mattes (`Premiere` / `CapCut` track nesting) | Two-stage Playwright→FFmpeg zero-disk PNG pipe (`behind_plane.mov` + `matte` `alphamerge` + `fg` overlay in one FFmpeg filtergraph) | `scripts/stream_canvas_frames.mjs`, `engine/rendering/html_renderer.py` (`render_project_pipe_chromium`) |
| **Animated Geo Map + Location Pin** | After Effects GEOlayers 3 / paid map plugins | `GeoMapPin` procedural vector cartography canvas (`coastline`, river splines, highway arc, zooming anchor, sonar radar rings, teardrop pin, parabolic flight path) composited behind speaker matte | `engine/rendering/html_renderer.py` (`drawBehindGeoMap`), `examples/complete-30s-ai-reel/` |
| **CapCut Sharpness & Camera Push-In** | CapCut Desktop Filters + Keyframe Zoom | FFmpeg `unsharp=5:5:0.80:5:5:0.35`, `eq` contrast/saturation pass, per-frame dynamic zoom expression + `setsar=1`, motivated `camera_events` | `scripts/build_master_reel.py`, `engine/rendering/presets.py` |
| **Dual-Font Hinglish / Tinglish Captions** | FluxoCut / Submagic / Captions App paid subscriptions | **46 Caption Styles** (30 core + 16 Fluxo-style dual-font templates like `script_duo`, `mint_pop`, `paper_tags`, `kinetic_stack`), `syllable_spread_timings`, SRT/VTT/ASS/JSON + burned MP4 | `engine/transcription/subtitles.py`, `engine/rendering/html_renderer.py` |
| **Pro Sound Design & Mastering** | Epidemic / Artlist SFX subscriptions | **4,210 indexed SFX files** (`pack_importer.py` SHA-256 index) + **28 Procedural 48kHz WAV generators** + FFmpeg `-14 LUFS` `loudnorm` + sidechain dialogue ducking | `engine/audio/sound_vault.py`, `engine/audio/mixer.py`, `engine/audio/pack_importer.py` |
| **Shot Reverse-Engineering** | Manual editing breakdowns | `VIDEO.md` + 8 machine-readable JSON blueprints separating `[MEASURED]` metrics from `[ESTIMATED]` timing/camera inference | `engine/director/decoder.py`, `examples/*/VIDEO.md` |

---

## 2. Exact Code Cookbook for Reference Techniques

### 2.1 Behind-Presenter Location Map Pin (Eluru / Any City)

When a creator mentions a city (`"Nenu Eluru lo intlo koorchoni..."`), place BOTH oversized typography and an animated zooming radar map **behind** the speaker rather than in a corner pill:

1. Extract the temporal presenter matte across the speaking window (`[2.60s, 7.08s]`):
   ```python
   from engine.segmentation import extract_presenter_matte_video
   matte = extract_presenter_matte_video(
       stitched_mp4, matte_mp4, width=720, height=1280, fps=24, intervals=[(2.60, 7.08)]
   )
   ```
2. Add `BehindTypeMask` and `GeoMapPin` layers flagged `"depth": "behind_presenter"`:
   ```python
   add_layer(project, {
       "id": "s1_behind_type", "type": "motion", "component": "BehindTypeMask",
       "title": "ELURU", "start": 2.65, "end": 7.05,
       "position": {"x": 0.50, "y": 0.175}, "scale": 1.05, "depth": "behind_presenter",
   })
   add_layer(project, {
       "id": "s1_eluru_map", "type": "motion", "component": "GeoMapPin",
       "title": "ELURU, AP", "coords": "16.71°N  81.09°E",
       "start": 2.65, "end": 7.05,
       "position": {"x": 0.50, "y": 0.44}, "pin_x": 0.77, "pin_y": 0.34,
       "depth": "behind_presenter", "accent": "#F43F5E",
   })
   ```
3. Render through the 3-layer zero-disk FFmpeg compositor (`render_project_pipe_chromium(project, out_mp4, matte_video=matte_mp4)`).

### 2.2 Monumental 3D Typography + Wet Mirror Floor (`3d-type-v1.mp4` Style)

```python
add_layer(project, {
    "id": "s4_stage3d",
    "type": "threejs",
    "component": "Studio3DStage",
    "title": "GURU",
    "finish": "chrome",     # "chrome" (metallic bevel) or "concrete" (stone matte)
    "theme": "emerald",     # "cyber" (#05070e), "crimson" (#180307), or "emerald" (#03180b)
    "bg_alpha": 0.98,
    "start": 26.70,
    "end": 29.98,
    "position": {"x": 0.50, "y": 0.45},
    "scale": 1.0,
    "accent": "#34D399",
})
```

### 2.3 HyperFrames (`@liu8in`) Editorial Storytelling Components

- **`PhysicalInsert`** — Tilted cream/kraft card with masking tape and hand-circled red stat (`"4 HRS / REEL"`).
- **`RewindGlitchCut`** — Horizontal RGB static bands, top/bottom film sprockets, and `<< AUTO-EDIT` terminal badge for contrast beat transitions.
- **`RackFocusCard`** — Foreground keyword snapping crisp (`blur(0px)`) while blurred context recedes smoothly behind it.
- **`EdgeMicroCredit`** — Unobtrusive vertical rotated telemetry rails along the 9:16 left/right frame margins.

---

## 3. Working Complete 30-Second Master Example

See [`examples/complete-30s-ai-reel/`](../examples/complete-30s-ai-reel/README.md) and [`scripts/build_master_reel.py`](../scripts/build_master_reel.py) for the complete end-to-end stitch + segmentation + Three.js + GeoMap + Pro SFX `-14 LUFS` output verified by `qc_report.json` (`PASS`).
