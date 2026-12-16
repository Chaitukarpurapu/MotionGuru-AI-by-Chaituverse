# Open-Source Repository Research (`docs/repository-research.md`)

**Verified Date:** 2026-12-14  
**Research Policy:** Every repository below was verified via the GitHub API (`api.github.com/repos/...`), official documentation/license checks, and/or direct local inspection. No repository is indiscriminately cloned into `MotionGuru-AI-by-Chaituverse`.

---

## 1. Core Requested Repositories

### 1.1 `remotion-dev/remotion`
- **URL:** https://github.com/remotion-dev/remotion
- **Purpose:** Programmatic video creation using React, TypeScript, and `@remotion/three`.
- **Useful Functionality:** Deterministic frame-by-frame React rendering, Three.js WebGL compositing, timeline sequencing.
- **License:** Custom Remotion License (`NOASSERTION` on GitHub). Free for individuals, non-profits, and for-profit companies with **up to 3 total headcount** (including contractors). Companies with 4+ headcount require a paid Company License.
- **Dependencies:** Node.js (`>=20.19` / `22+`), Chromium/Headless Chrome, FFmpeg.
- **Hardware Requirements:** CPU (headless Chromium software WebGL via SwiftShader works on laptops without GPU, though slower for complex 3D); GPU accelerates WebGL frames.
- **Integration Approach:** **Optional Adapter Only.** Core MotionGuru rendering never depends on Remotion so commercial users of all team sizes can edit and render freely without license fees. Optional export/bridge templates target `@remotion/cli` when installed by eligible users.
- **Maintenance Condition:** Actively maintained (`79,472` stars, pushed `2026-12-14`).
- **Limitations:** Team-size commercial license restriction; requires Node + Chromium binary overhead.

### 1.2 `FFmpeg/FFmpeg`
- **URL:** https://github.com/FFmpeg/FFmpeg
- **Purpose:** Industry-standard multimedia encoding, decoding, muxing, filtering, and probing engine.
- **Useful Functionality:** `ffprobe` metadata, `silencedetect`, `blackdetect`, `freezedetect`, `loudnorm` (`-14 LUFS`), `sidechaincompress` ducking, `libass` subtitle burning, `cas`/`unsharp`/`hqdn3d`, `zoompan`, `trim`/`concat`, H.264/WebM/MOV/GIF/WAV/MP3 export.
- **License:** LGPL v2.1+ (or GPL v2+/v3+ when compiled with `--enable-gpl` / `--enable-version3` like Gyan.dev full builds).
- **Dependencies:** Standalone system binary invoked safely via argument-array `subprocess.run`.
- **Hardware Requirements:** Runs well on CPU (`libx264 -preset fast` or `ultrafast` for proxies); supports optional NVENC/VAAPI/QSV when present.
- **Integration Approach:** **Core Backbone (`engine/media`, `engine/rendering`, `engine/audio`).** Executed exclusively as external CLI subprocess with argument arrays (never shell string interpolation, avoiding GPL static linking).
- **Maintenance Condition:** Extremely active (`69,468` stars, pushed `2026-12-14`).
- **Limitations:** Complex filter graphs require careful Windows path escaping (solved via `filter_complex_script` and temp ASS files).

### 1.3 `openai/whisper`
- **URL:** https://github.com/openai/whisper
- **Purpose:** General-purpose Transformer speech recognition and translation.
- **Useful Functionality:** Multilingual ASR across English, Telugu, Hindi, and mixed code-switching.
- **License:** MIT License (`114,722` stars, pushed `2026-08-31`).
- **Dependencies:** PyTorch, `tiktoken`, `numba`, FFmpeg.
- **Hardware Requirements:** Heavy RAM/VRAM on larger models; slower on CPU-only Windows laptops than CTranslate2.
- **Integration Approach:** **Optional Fallback.** Prefer `faster-whisper` on CPU laptops.

### 1.4 `SYSTRAN/faster-whisper`
- **URL:** https://github.com/SYSTRAN/faster-whisper
- **Purpose:** Fast CTranslate2 reimplementation of OpenAI Whisper with INT8 quantization.
- **Useful Functionality:** Up to ~4x faster CPU inference with INT8 (`device="cpu", compute_type="int8"`), `vad_filter=True`, and word-level timestamps (`word_timestamps=True`).
- **License:** MIT License (`27,505` stars, pushed `2026-11-25`).
- **Dependencies:** `ctranslate2`, `huggingface_hub`, `av` (PyAV), `tokenizers`.
- **Hardware Requirements:** Runs reliably on CPU-only Windows laptops (`tiny`/`base`/`small` INT8).
- **Integration Approach:** **Primary Optional Transcription Engine** (`[transcribe]` extra in `pyproject.toml`), with graceful degradation when models are not yet cached offline.
- **Limitations:** Word timestamps on fast code-switched Tinglish/Hinglish speech require human review and custom spelling/pronunciation correction.

### 1.5 `m-bain/whisperX`
- **URL:** https://github.com/m-bain/whisperX
- **Purpose:** Forced wav2vec2 alignment for tighter word timestamps and optional speaker diarization.
- **Useful Functionality:** Phoneme-level forced alignment when exact millisecond word sync is required; speaker diarization.
- **License:** BSD 2-Clause License (`26,808` stars, pushed `2026-11-21`). Optional `pyannote-audio` diarization uses separate Hugging Face gated model terms.
- **Dependencies:** PyTorch, `faster-whisper`, `transformers`, `torchaudio`, optional `pyannote.audio`.
- **Hardware Requirements:** Higher memory footprint than standalone `faster-whisper` due to wav2vec2 alignment model.
- **Integration Approach:** **Optional Adapter (`engine/transcription/`)** when `whisperx` is installed; `faster-whisper` remains the lightweight default.

### 1.6 `mrdoob/three.js`
- **URL:** https://github.com/mrdoob/three.js
- **Purpose:** Cross-browser 3D WebGL / WebGPU rendering library.
- **Useful Functionality:** Rotating 3D Earth/globes, neural network particle lines, holographic HUDs, PBR materials, orbit/dolly/arc camera rigs, GLTF/GLB loaders, deterministic frame rendering.
- **License:** MIT License (`121,168` stars, pushed `2026-12-14`).
- **Dependencies:** Zero mandatory runtime dependencies.
- **Hardware Requirements:** GPU-accelerated in browsers; software WebGL or 2D Canvas fallback provided for low-spec devices.
- **Integration Approach:** **Core 3D Web Engine** in `apps/web` and `packages/threejs/`.

### 1.7 `greensock/GSAP`
- **URL:** https://github.com/greensock/GSAP
- **Purpose:** High-precision JS animation tweening and timeline engine.
- **Useful Functionality:** Smooth scroll choreography, timeline easing, split/stagger motion curves.
- **License:** Proprietary "No Charge" Standard License (`32,253` stars, pushed `2026-11-04`). Free for commercial use including plugins, **except** building a competing visual no-code animation builder against Webflow.
- **Integration Approach:** **Export Target & Audited Reference.** Our visual studio editor timeline uses an original MIT deterministic interpolation/RAF engine (`packages/motion/`) to avoid any license conflict, while supporting GSAP code snippets for developer export.

### 1.8 `opencv/opencv` (`opencv-python`)
- **URL:** https://github.com/opencv/opencv
- **Purpose:** Computer vision for frame inspection, face detection, optical flow, and compositing.
- **Useful Functionality:** YuNet ONNX face detection, optical flow camera-motion estimation, dominant color extraction, histogram shot boundary detection, GrabCut fallback segmentation.
- **License:** Apache 2.0 (`92,048` stars, pushed `2026-12-14`); `opencv-python` wrapper is MIT.
- **Hardware Requirements:** Lightweight CPU execution with `numpy`.
- **Integration Approach:** **Core Optional Vision Analyzer (`[vision]` extra)** with pure-FFmpeg/NumPy/Pillow fallbacks when `cv2` is absent.

### 1.9 `google-ai-edge/mediapipe`
- **URL:** https://github.com/google-ai-edge/mediapipe
- **Purpose:** Cross-platform ML pipelines for Selfie Segmentation, Face Mesh, and Hand Landmarks.
- **Useful Functionality:** Separating foreground speaker from background so 3D globes, neural lines, and oversized titles sit cleanly **behind the presenter**.
- **License:** Apache 2.0 (`38,156` stars, pushed `2026-12-14`).
- **Hardware Requirements:** CPU-compatible TFLite runtime; 540px proxy processing keeps Windows CPU rendering responsive.
- **Integration Approach:** **Optional Segmentation Adapter (`engine/segmentation/`)** with automatic mask confidence check -> safe side-panel fallback when segmentation quality or `mediapipe` availability is insufficient.

### 1.10 `Breakthrough/PySceneDetect`
- **URL:** https://github.com/Breakthrough/PySceneDetect
- **Purpose:** Python/OpenCV shot and scene boundary detection (`ContentDetector`, `ThresholdDetector`, `AdaptiveDetector`).
- **Useful Functionality:** Automatic cut-point timestamps, editing rhythm calculation, average shot duration for `VIDEO DNA`.
- **License:** BSD 3-Clause (`5,830` stars, pushed `2026-12-05`).
- **Dependencies:** `numpy`, optional `opencv-python`.
- **Integration Approach:** **Primary Scene Detector** when installed, paired with an FFmpeg `scdet` / `select` + NumPy histogram detector fallback so shot detection always works out-of-the-box.

### 1.11 `airbnb/lottie-web`
- **URL:** https://github.com/airbnb/lottie-web
- **Purpose:** Vector JSON motion graphics renderer (Canvas/SVG/HTML).
- **Useful Functionality:** Lightweight resolution-independent animated icons, reactions, and stickers.
- **License:** MIT License (`32,969` stars, pushed `2025-09-01`, mature maintenance). Note: third-party Lottie JSON assets carry individual Lottie Simple Licenses.
- **Integration Approach:** **Supported Vector Asset Format** in `assets/lottie/` and Asset Hub (shipping only original MIT Lottie JSON fixtures).

### 1.12 `pmndrs/react-three-fiber` & `pmndrs/drei`
- **URLs:** https://github.com/pmndrs/react-three-fiber · https://github.com/pmndrs/drei
- **Purpose:** Declarative React renderer for Three.js and reusable 3D camera/material/environment helpers.
- **License:** Both MIT License (`34,375` & `10,278` stars, pushed `2026-12-08`).
- **Integration Approach:** Supported in `packages/threejs/` and inspectable/exportable R3F scenes (alongside direct `three` in `apps/web` for maximum React 19 / Next.js 16 stability and low-spec bundle size).

### 1.13 `heygen-com/hyperframes`
- **URL:** https://github.com/heygen-com/hyperframes
- **Purpose:** Open-source HTML/CSS/JS-to-MP4 rendering framework and AI agent video workflow.
- **Useful Functionality:** Browser-accurate CSS/SVG/Canvas/WebGL rendering into deterministic MP4 via Playwright/Chromium + FFmpeg, with zero seat/company limits.
- **License:** Apache 2.0 (`103,539` stars, pushed `2026-12-14`).
- **Dependencies:** Node.js (`>=22.19` upstream), Chromium/Playwright, FFmpeg.
- **Integration Approach:** **Recommended Unlimited-Commercial HTML-to-Video Render Path** alongside our built-in Pillow+FFmpeg CPU renderer and Playwright frame capture.

### 1.14 `WyattBlue/auto-editor`
- **URL:** https://github.com/WyattBlue/auto-editor
- **Purpose:** Effort-free automated silence and motion cutting CLI.
- **License:** Unlicense (`6,431` stars, pushed `2026-12-14`; rewritten in Nim; pre-compiled desktop/pro apps are paid).
- **Integration Approach:** **Architectural Reference Only.** MotionGuru implements its own Python+FFmpeg+NumPy **approval-first** cut proposer (`cuts.py` / `core.py`) because blind automated cuts risk deleting intentional pauses or important meaning.

### 1.15 `kkroening/ffmpeg-python`
- **URL:** https://github.com/kkroening/ffmpeg-python
- **Purpose:** Pythonic wrapper around FFmpeg complex filter graphs.
- **License:** Apache 2.0 (`11,031` stars, last pushed `2024-08-04`).
- **Limitations:** Stale/unmaintained upstream since 2024; poor Windows long-filter-graph ergonomics compared to `filter_complex_script`.
- **Integration Approach:** **Avoided as runtime dependency.** MotionGuru uses its own clean, zero-dependency, argument-array FFmpeg runner with `-filter_complex_script` support (`engine/rendering/`).

---

## 2. Supplementary Open-Source Ecosystem Repositories Evaluated

| Repository | Purpose | License | Stars (2026-12-14) | Integration Status |
|---|---|---|---|---|
| `motiondivision/motion` | React/JS smooth UI & timeline animation | MIT | 36,520 | Core frontend motion library option |
| `ManimCommunity/manim` | Mathematical & geometric explainer video engine | MIT | 44,098 | Optional explainer export adapter |
| `motion-canvas/motion-canvas` | TypeScript procedural vector video editor | MIT | 21,024 | Evaluated for procedural timeline patterns |
| `theatre-js/theatre` | 3D/DOM keyframe curve studio | Apache 2.0 | 13,314 | Low activity (`2024-08`); inspired timeline curve UI |
| `yt-dlp/yt-dlp` | Authorized reference media downloader | Unlicense | 215,480 | Optional CLI helper for user-authorized URLs |
| `rany2/edge-tts` | Free neural TTS (Telugu/English/Hindi + word timings) | GPL-3.0 (`NOASSERTION`) | 12,821 | Optional external subprocess integration only (isolated due to GPL-3.0) |
| `facebookresearch/sam2` | Segment Anything 2 video object segmentation | Apache 2.0 | 20,348 | Documented for GPU setups; CPU fallback uses MediaPipe/GrabCut |
| `DepthAnything/Depth-Anything-V2` | Monocular depth maps for parallax/3D occlusion | Apache 2.0 | 9,329 | Documented for GPU/ONNX optional parallax |
| `microsoft/onnxruntime` | Cross-platform quantized local ML inference | MIT | Active | Optional CPU ONNX inference backend (YuNet, depth, embeddings) |
| `adamgodigital/claude-reel-effects` | 55 talking-head face-tracked Reel effects | MIT | 28 | Inspiration & optional MIT-attributed effect patterns |
| `cth9191/animate` | 7 deterministic HTML5 `<canvas>` explainer styles | MIT | 2,967 | Inspiration for procedural canvas styles (`riso`, `cut-paper`, `math`, etc.) |
| `mromidev/claude-animated-shorts` | 2D toon characters in painted 3D Three.js world | MIT | 6,987 | Evaluated for 2D-in-3D diorama storytelling & QA checks |
| `alchaincyf/huashu-art-motion` | 53 art-history styles + 9 explainer grammars | MIT | 8,698 | Evaluated for art-style & grammar template blueprints |
