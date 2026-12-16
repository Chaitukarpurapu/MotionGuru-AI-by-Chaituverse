# system.md — MotionGuru 3D Story Director System Rules

1. **Zero Disk Thrashing:** Stream deterministic browser frames via `scripts/stream_canvas_frames.mjs` (`-f image2pipe -c:v png -i -`) directly into `libx264`.
2. **Restrained Hierarchy:** Max `6` foreground overlays per `10s` reel (`0` QC density warnings); hold face/hands 100% clear during speech.
3. **Audio First:** Apply `-14 LUFS` `loudnorm`, `highpass=f=90`, and timed `sfx_events` tucked neatly inside natural breaths and camera cuts.
4. **Still & Contact-Sheet Gate:** Always inspect still captures (`still <tSec>`) and `contact_sheet.png` before sharing final MP4.
