# Dependency & Compatibility Map (`docs/dependency-map.md`)

**Target Baseline Hardware:** Windows 10/11 laptop, CPU-only (no dedicated NVIDIA GPU required), Python `3.10+` (verified on `3.12.10`), Node.js `20+` (verified on `v26.15.0`), FFmpeg `6+` (verified on `9.1-full_build`).

## 1. Layer Architecture & Fallback Matrix

| Capability | Primary Core (Always Works Offline) | Enhanced Optional Layer | Low-Spec CPU Behavior |
|---|---|---|---|
| **Media Probe & Transcode** | `ffprobe` + `ffmpeg` subprocess | NVENC/QSV/AMF hardware encoder if detected | `libx264 -preset fast -crf 20`, 480p/720p proxy editing |
| **Scene Boundary Detection** | FFmpeg `scdet` + NumPy histogram delta | `PySceneDetect` (`ContentDetector`) + OpenCV | Frame-sampled at `2–5 fps` for fast CPU scan |
| **Face & Negative Space Tracking** | FFmpeg crop/safe-zone geometry | OpenCV Haar/YuNet ONNX + MediaPipe Selfie Segmenter | 540px downscaled proxy analysis; safe side-panel layout if segmentation confidence < `0.65` |
| **Speech & Word Timestamps** | SRT/VTT/JSON import + deterministic word timing | `faster-whisper` (`small`/`base`, `int8` CPU) or `whisperX` | `int8` quantized CPU inference + VAD filter |
| **2D Motion Graphics & Captions** | Pillow RGBA frame renderer + libass `.ass` filter | HTML5 Canvas / HyperFrames (Apache 2.0) / Playwright capture | Single-pass FFmpeg filter graph + PNG overlay cache |
| **3D Scenes & Camera Rigs** | Three.js WebGL + procedural 2D/3D projection fallback in Pillow | React Three Fiber / Drei / Blender headless | Automatic LOD reduction, particle count scaling, software Canvas2D 3D globe projection when GPU absent |
| **Sound Vault & Mastering** | Python stdlib + NumPy 48kHz procedural WAV synth (28 categories) + FFmpeg `sidechaincompress` + `loudnorm -14 LUFS` | User local `sfx_pack/` folder + authorized Google Drive OAuth folder sync | Cached waveform peaks + SHA-256 index in SQLite |
| **Web Studio & API** | Next.js App Router + FastAPI (or zero-dep stdlib HTTP fallback) + SQLite | PostgreSQL / BYOK LLM providers / Ollama local LLM | Web Workers for waveform & frame scrubbing; `prefers-reduced-motion` honored |

## 2. Python Package Dependency Graph (`pyproject.toml`)
- **Required (`pip install -e .`):**
  - `Pillow>=10.0` (frame rendering, typography, cards, thumbnails, QC frame check)
  - `numpy>=1.26` (audio DSP synthesis, frame analysis, histogram/RMS math)
  - `fastapi>=0.115`, `uvicorn>=0.30`, `pydantic>=2.0`, `python-multipart>=0.0.9` (Backend API & uploads)
- **Optional Extras:**
  - `[dev]`: `pytest>=8`, `httpx>=0.27`
  - `[vision]`: `opencv-python>=4.9`, `scenedetect>=0.6.4`, `mediapipe>=0.10`
  - `[transcribe]`: `faster-whisper>=1.1`
  - `[agents]`: `mcp>=1.1`
  - `[onnx]`: `onnxruntime>=1.19`

## 3. Frontend Dependency Graph (`apps/web/package.json`)
- **Core:** `next`, `react`, `react-dom`, `typescript`, `tailwindcss`, `lucide-react`, `three`, `@types/three`, `zustand`
- **Dev & Verification:** `@playwright/test`, `eslint`, `@tailwindcss/postcss`
