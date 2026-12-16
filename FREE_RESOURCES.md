# Free-First Resource Registry (`FREE_RESOURCES.md`)

**Verified Date:** 2026-12-14  
**Policy:** Every third-party platform or tool has distinct terms. Free access does **not** imply permission to redistribute third-party files inside this GitHub repository. Always verify current license URLs and attribution rules before commercial publishing.

| Resource | Website | Category | Free Tier | Commercial Use | Attribution | API | Local / Open Alternative |
|---|---|---|---|---|---|---|---|
| **FFmpeg** | https://ffmpeg.org | Video Processing | 100% Free | Yes (LGPL/GPL CLI) | License notice | CLI / subprocess | Native core binary |
| **HyperFrames** | https://github.com/heygen-com/hyperframes | HTML-to-Video | 100% Free (Apache 2.0) | Yes | Apache 2.0 | CLI / Node | MotionGuru CPU Renderer |
| **Three.js** | https://threejs.org | 3D & WebGL | 100% Free (MIT) | Yes | MIT notice | JS SDK | Built into `apps/web` |
| **React Three Fiber / Drei** | https://github.com/pmndrs/react-three-fiber | 3D React | 100% Free (MIT) | Yes | MIT notice | JS/TS | Three.js direct |
| **Faster-Whisper** | https://github.com/SYSTRAN/faster-whisper | Local Speech AI | 100% Free (MIT) | Yes | MIT notice | Python API | Vosk / Whisper.cpp |
| **WhisperX** | https://github.com/m-bain/whisperX | Word Alignment | 100% Free (BSD-2) | Yes (diarization gated) | BSD-2 notice | Python API | Faster-Whisper |
| **PySceneDetect** | https://github.com/Breakthrough/PySceneDetect | Scene Detection | 100% Free (BSD-3) | Yes | BSD-3 notice | Python/CLI | FFmpeg `scdet` |
| **MediaPipe** | https://developers.google.com/mediapipe | Person Segmentation | 100% Free (Apache 2.0) | Yes | Apache 2.0 | Python/JS | OpenCV GrabCut / Safe Side-Panel |
| **OpenCV** | https://opencv.org | Computer Vision | 100% Free (Apache 2.0) | Yes | Apache 2.0 | Python/C++ | Pillow + NumPy |
| **Lottie-web** | https://github.com/airbnb/lottie-web | Vector Motion Player | 100% Free (MIT) | Yes | MIT (assets vary) | JS SDK | SVG / Canvas animations |
| **Motion (Framer)** | https://motion.dev | UI Motion | 100% Free (MIT) | Yes | MIT notice | React/JS | CSS keyframes |
| **GSAP** | https://gsap.com | JS Tweening | Free ("No Charge" Standard) | Yes (non-compete vs Webflow builder) | GreenSock terms | JS SDK | Motion / CSS / MotionGuru MIT Timeline |
| **Remotion** | https://remotion.dev | React Video | Free <=3 headcount | Paid for 4+ companies | Remotion License | Node/CLI | HyperFrames (Apache 2.0) / MotionGuru |
| **Blender** | https://www.blender.org | 3D CGI Suite | 100% Free (GPL) | Yes | None for renders | Python CLI | Three.js WebGL |
| **Ollama** | https://ollama.com | Local LLMs | 100% Free (MIT) | Yes (model weights vary) | Per model | Local REST API | Heuristic / Rule Planner |
| **ONNX Runtime** | https://onnxruntime.ai | Quantized ML | 100% Free (MIT) | Yes | MIT notice | Python/JS | NumPy / PyTorch CPU |
| **Pexels / Unsplash / Pixabay** | https://pexels.com | Stock Video & Photos | Free tier | Yes (verify prohibited uses) | Recommended/varies | REST API (key) | Synthetic Canvas / B-roll |
| **Mixkit / Coverr** | https://mixkit.co | Stock & SFX | Free items | Yes (Mixkit License; no stock resale) | Not required for most | No public API | MotionGuru 28-SFX Synth |
| **Freesound** | https://freesound.org | Sound Effects | Free | Varies (CC0 vs CC-BY vs NC) | Check per clip | REST API (key) | MotionGuru 28-SFX Synth |
| **BBC Sound Effects** | https://sound-effects.bbcrewind.co.uk | SFX Archive | Personal/Educational/Research free | Paid commercial license required | Yes | No | MotionGuru 28-SFX Synth |
| **Poly Haven / ambientCG** | https://polyhaven.com · https://ambientcg.com | 3D PBR & HDRIs | 100% Free (CC0) | Yes | Not required (CC0) | JSON API | Procedural Three.js materials |
| **Quaternius / Kenney** | https://quaternius.com · https://kenney.nl | 3D Models & Game Assets | 100% Free (CC0) | Yes | Not required (CC0) | Direct ZIP | Procedural Three.js primitives |
| **Lucide / Tabler / Simple Icons** | https://lucide.dev · https://simpleicons.org | SVG Icons | MIT / ISC / CC0 (marks trademarked) | Yes (respect brand trademarks) | MIT/ISC | npm / CDN | Original SVG icons |
| **OpenMoji / Twemoji** | https://openmoji.org | Emojis | CC-BY-SA 4.0 / CC-BY 4.0 | Yes with attribution | **Required** | CDN / SVG | Unicode / original vector badges |
| **Google Fonts / Fontshare** | https://fonts.google.com | Typography | Free | Yes (SIL OFL / freeware) | Keep OFL.txt | CSS/API | System fonts / Noto Sans |
| **Shadertoy / Codrops / CodePen** | https://shadertoy.com | Shader & Motion Inspiration | Mixed per author | Check individual pen/shader license | Per author | Embed/view | Original GLSL/CSS in repo |
