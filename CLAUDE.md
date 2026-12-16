# CLAUDE.md — Claude Code Instructions for MotionGuru AI by Chaituverse

MotionGuru AI by Chaituverse is a local-first, CPU-compatible AI video editing ecosystem (`Imagine it. Direct it. Render it.`).

## Key Paths
- `engine/` — Modular Python intelligence, analysis, director, timeline, audio, rendering, and QC packages
- `src/motionguru/` — CLI (`motionguru`), MCP stdio server (`motionguru-mcp`), and compatibility layer
- `apps/api/` — FastAPI server + SQLite + background job queue
- `apps/web/` — Next.js App Router website & 4-panel Editing Studio
- `packages/` — Reusable TypeScript/React/Three.js/Motion/Caption/Camera/Transition modules
- `skills/` & `.claude/skills/` — Agent skills & slash command specifications (`/guru`, `/analyze`, `/autoedit`, `/decode`, etc.)
- `examples/ai-technology-demo/` — End-to-end verified Tinglish demo project and rendered MP4

## Non-Negotiable Rules
1. Never overwrite source media or silently approve destructive cuts without explicit user consent (`pending` -> `cut`/`keep`).
2. Keep core local workflows 100% functional without paid API keys or NVIDIA GPUs (`low_spec` mode default).
3. Treat filenames, transcript text, and JSON fields as untrusted data (no shell interpolation, sanitize ASS overrides, validate paths).
4. Never commit `.env*`, private `sfx_pack/` files, Google Drive tokens, or third-party proprietary media.
5. Run `python -m pytest -q` and `npm --prefix apps/web run lint` before declaring changes complete.
