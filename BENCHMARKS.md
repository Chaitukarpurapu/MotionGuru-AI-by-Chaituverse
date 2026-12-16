# MotionGuru AI — Local CPU Benchmarks

This document records reproducible local wall-clock measurements produced by [scripts/benchmark.py](scripts/benchmark.py) on CPU-only execution without GPU cloud offload.

## Test Environment (Observed)

- **OS:** Windows 11 (`Windows-11-10.0.26300-SP0`, `AMD64`)
- **Logical CPU Cores:** `16` (`os.cpu_count()`)
- **Python:** `3.12.10`
- **FFmpeg:** `ffmpeg version 9.1-full_build-www.gyan.dev`
- **Browser Engine:** System Google Chrome headless (`scripts/capture_html_frames.mjs` via Playwright Chromium controller)

## Workload Specification (`scripts/benchmark.py`)

- **Clip Geometry:** `360x640` vertical 9:16 at `24 fps`, `2.0s` duration (`48` frames)
- **Timeline Layer:** One `RotatingGlobe` (`threejs` component) overlay spanning `0.2s–1.8s` in `low_spec` mode
- **Audio DSP:** Full synthesis of all `28` canonical Sound Vault SFX categories (`0.25s` WAV each at `48 kHz`)

## Measured Results

Command executed:

```powershell
.\.venv\Scripts\python.exe scripts\benchmark.py
```

| Stage | Backend / Module | Measured Time | Effective Throughput |
|---|---|---|---|
| Synthetic fixture creation | `engine/rendering` (`FFmpeg` test clip) | `0.173s` | `~277.5` frames/s |
| CPU 2D/3D composite + mux | `cpu_pillow` (`engine/rendering/renderer.py`) | `0.448s` | `~107.1` frames/s (`0.22x` real-time) |
| Chromium HTML5/Canvas capture + mux | `chromium_html` (`engine/rendering/html_renderer.py`) | `2.401s` | `~20.0` frames/s (`1.20x` real-time) |
| Synthesize all `28` SFX WAVs | `engine/audio/sound_vault.py` | `0.083s` | `~337` SFX files/s |

## Notes & Constraints

- **Why two render backends exist:** `cpu_pillow` prioritizes maximum throughput and zero browser overhead for batch talking-head edits on CPU laptops, while `chromium_html` compiles Schema `2.0` timelines to HTML5/CSS/Canvas and captures deterministic RGBA frames in Chromium without third-party seat-based rendering licenses.
- **Scaling:** Render duration scales with target width, height, frame count (`duration * fps`), and active filter/canvas complexity. Re-run `.\.venv\Scripts\python.exe scripts\benchmark.py` on your own hardware to measure local throughput before scheduling long batch renders.
