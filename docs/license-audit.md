# License & Commercial Usage Audit (`docs/license-audit.md`)

**Verified Date:** 2026-12-14  
**Project License:** MIT (`LICENSE` — Copyright (c) 2026 Chaituverse)

## 1. Core Rule
All core code shipped inside `MotionGuru-AI-by-Chaituverse` is **MIT-licensed** and safe for personal, educational, open-source, and commercial usage without mandatory subscriptions or per-render fees. Any dependency with copyleft, headcount thresholds, non-compete clauses, or separate model/asset terms is isolated behind optional adapters and documented below.

## 2. Dependency & Tool License Matrix

| Component | License | Commercial Use | Redistribution in Repo | Constraints & Notes |
|---|---|---|---|---|
| **MotionGuru Core (`src/`, `engine/`, `apps/`, `packages/`)** | MIT | Yes | Yes | Keep `LICENSE` and `NOTICE.md`. |
| **Python stdlib / Pillow / NumPy / FastAPI / Uvicorn / Pydantic / Pytest** | PSF / MIT-CMU / BSD-3 / MIT | Yes | Installed via pip | Permissive OSS; safe for commercial products. |
| **FFmpeg / FFprobe** | LGPL v2.1+ or GPL v2+/v3+ | Yes | **Not bundled** (user system binary) | Invoked only via CLI subprocess (`subprocess.run`), never linked into Python C extensions. |
| **Three.js / R3F / Drei / Lottie-web / Motion / Tailwind / Lucide** | MIT / ISC | Yes | Installed via npm | Permissive frontend packages. |
| **OpenCV (`opencv-python`)** | Apache 2.0 / MIT | Yes | Optional pip extra | Pre-built wheels may bundle LGPL FFmpeg codecs; inspect wheel build for enterprise distribution. |
| **MediaPipe** | Apache 2.0 | Yes | Optional pip extra | Includes patent grant. Model files must retain Google terms/notices. |
| **PySceneDetect** | BSD 3-Clause | Yes | Optional pip extra | Retain copyright & non-endorsement notice. |
| **Faster-Whisper / OpenAI Whisper** | MIT | Yes | Optional pip extra | Model weights downloaded at runtime (`Hugging Face` / CTranslate2); check specific model card terms. |
| **WhisperX** | BSD 2-Clause | Yes | Optional pip extra | Optional `pyannote-audio` speaker diarization requires accepting Hugging Face gated license terms. |
| **ONNX Runtime** | MIT | Yes | Optional pip extra | Permissive CPU/GPU local inference runtime. |
| **HyperFrames (`heygen-com/hyperframes`)** | Apache 2.0 | Yes | Optional Node integration | Unrestricted commercial HTML-to-MP4 rendering. |
| **Remotion (`remotion-dev/remotion`)** | Custom Remotion License | Conditional | **Not required in core** | Free only for individuals, non-profits, and for-profit companies with **<= 3 total headcount**. Companies with 4+ headcount need a paid Remotion Company License. |
| **GSAP (`greensock/GSAP`)** | Webflow "No Charge" Standard License | Conditional | Optional export snippet only | Free for commercial sites/videos, **prohibits** building a competing visual no-code animation tool against Webflow. MotionGuru's own timeline studio uses an original MIT interpolation engine. |
| **`rany2/edge-tts`** | GPL-3.0 | Conditional | **Not vendored** | GPL-3.0 copyleft if imported/linked directly; supported only as an optional user-installed external CLI process. |
| **Third-party SFX Packs / Google Drive Libraries** | User-supplied | Depends on user's license | **Never committed** | `.gitignore` blocks private packs, `.wav`/`.mp3` user libraries, `.env`, and OAuth tokens. |
| **Brand Logos (ChatGPT, Claude, Antigravity, etc.)** | Trademarked by respective owners | Fair / nominative / authorized only | **Not redistributed** | MotionGuru renders authorized user-provided logos or clean original text/editorial cards rather than bundling trademarked third-party logos without permission. |
| **Fonts (Google Fonts / Noto Sans Telugu / Devanagari)** | SIL OFL 1.1 / Apache 2.0 | Yes | Optional local download / system fonts | Keep `OFL.txt` / license files alongside any bundled font. |

## 3. Compliance Checklist Before Merging New Dependencies
1. Verify SPDX license on PyPI/npm/GitHub before adding to `pyproject.toml` or `package.json`.
2. Reject GPL/AGPL libraries from direct Python/TypeScript imports inside MIT core packages.
3. Never commit API keys, Google Drive OAuth secrets, private media, or commercial SFX/template packs.
4. Clearly distinguish original synthesized assets from user-provided or external-linked assets in `ASSETS.json` and the UI Asset Hub.
