---
name: "03-ai-3d-story-director"
description: "Directs and renders 9:16 3D storytelling Reels combining syllable-aligned Tinglish/Hinglish voiceovers, 3D Extruded Titles, Phone3D, SkillCard3D, 3D Glossy Emojis, and Pro Sound Vault SFX via MotionGuru's zero-disk image2pipe Chromium renderer."
---

# 03 · AI 3D Story & Reel Director

Engine guide: [system.md](system.md).

## Workflow
1. Write or ingest script; compute word timings (`syllable_spread_timings()` or ASR/TTS `WordBoundary` timestamps).
2. Plan up to `6` purposeful layers (`ExtrudedText3D`, `ThreeDEmoji`, `Phone3D`, `SkillCard3D`, `ParticleVortex3D`, `RotatingGlobe`) strictly inside open negative space so presenter stays clear.
3. Preview key timestamps using `render_project_still_chromium(..., timestamp_sec=t)` before full encode.
4. Encode via zero-disk pipe `render_project_pipe_chromium(project, out_mp4)` and run `run_quality_check()`.
