# AI Technology Demonstration (Tinglish Talking-Head)

This example demonstrates MotionGuru AI's end-to-end local CPU editing pipeline using an **explicitly labeled synthetic talking-head demonstration fixture** (`source_demo.mp4`).

## Script
> "ChatGPT ippudu chaala evolve ayindi. Claude and Antigravity laanti AI tools tho editing automate cheyochu."

## Included Artifacts
- `source_demo.mp4` — Synthetic studio talking-head fixture (720x1280, 24fps, 8.5s)
- `analysis/` — Structured `video.json`, `audio.json`, `transcript.json`, `scenes.json`, `speaker-tracking.json`, `creative-direction.json`
- `project.json` — Editable Schema 2.0 timeline featuring authorized ChatGPT/Claude/Antigravity cards, 3D RotatingGlobe, animated WorkflowDiagram, 2D simulated push-in camera, active-word Tinglish captions, and synced 48kHz WAV SFX
- `output_demo.mp4` — Rendered playable MP4 validated with FFprobe and MotionGuru AI Quality Control
- `VIDEO.md` + `VIDEO.json`, `TIMELINE.json`, `ASSETS.json`, `AUDIO.json`, `CAMERA.json`, `CAPTIONS.json`, `STYLE.json`, `RENDER.json`
- `qc_report.json` — Automated video/audio/caption quality validation output
- `preview_frame.png` — Extracted still frame at `2.3s` showing RotatingGlobe + ChatGPT card + active-word captions

## Reproduce Locally
```powershell
python scripts/build_demo.py
ffprobe -v error -show_format -show_streams examples/ai-technology-demo/output_demo.mp4
```
