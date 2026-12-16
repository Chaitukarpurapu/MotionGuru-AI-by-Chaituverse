# MotionGuru AI by Chaituverse — Ecosystem Architecture

```text
+-----------------------------------------------------------------------------+
|   User Interfaces & AI Coding Assistants                                    |
|   Next.js Studio (apps/web) · CLI (src/motionguru) · MCP · Claude/Codex     |
+------------------------------------+----------------------------------------+
                                     |
                                     v
+-----------------------------------------------------------------------------+
|   API & Orchestration Layer (apps/api/main.py — FastAPI + SQLite + Queue)   |
+------------------------------------+----------------------------------------+
                                     |
      +--------------+---------------+---------------+--------------+
      v              v               v               v              v
+-----------+  +------------+  +------------+  +-----------+  +-----------+
| Analyzer  |  |Transcript  |  |  Director  |  |  Audio    |  | Rendering |
| Metadata  |  |En/Te/Hi/   |  | 10-Q Plan  |  | 28 SFX    |  | CPU-First |
| Scenes    |  |Tinglish    |  | NL Edits   |  | Ducking   |  | Pillow +  |
| Face/Space|  |Brand Dict  |  | Decoder    |  | -14 LUFS  |  | FFmpeg +  |
| Colors    |  |SRT/VTT/ASS |  | VIDEO.md   |  | Drive/Dir |  | WebGL/3D  |
+-----+-----+  +-----+------+  +-----+------+  +-----+-----+  +-----+-----+
      |              |               |               |              |
      +--------------+---------------+---------------+--------------+
                                     |
                                     v
+-----------------------------------------------------------------------------+
|   Versioned Project Timeline (schema 2.0) + AI Quality Control Validator    |
+-----------------------------------------------------------------------------+
```

## Core Design Guarantees
1. **CPU-First Determinism:** Every frame, camera curve, 3D globe projection, caption highlight, and SFX timestamp calculates deterministically without requiring GPU hardware.
2. **Non-Destructive Timeline & History:** Source media is never overwritten; edits mutate `ProjectTimeline` with full undo/redo snapshots, scene locks, and layer locks.
3. **Graceful Optional Upgrades:** OpenCV, MediaPipe, Faster-Whisper, WhisperX, PySceneDetect, ONNX Runtime, Ollama, and Google Drive OAuth enhance results when installed/configured, while pure-Python/FFmpeg/Pillow/NumPy engines always run offline out of the box.
4. **Assistant-Neutral Shared Engine:** Next.js UI, FastAPI endpoints, CLI subcommands, MCP tools, and 51+ slash commands execute the exact same Python engine modules.
