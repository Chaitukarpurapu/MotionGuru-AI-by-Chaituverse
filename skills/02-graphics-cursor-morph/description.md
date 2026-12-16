# description.md — MotionGuru Cursor Morph Widget Specification

- **Canvas:** `1080x1080`, `30 fps`, `6.0 s` seamless loop (`180` frames), radial warm stone gradient (`#F0F0EB` center falling cleanly toward `#E6E6E0` edges).
- **Physics:** Closed-form underdamped spring `damped_spring(t, omega=26.0, zeta=0.72)` (`engine/timeline/schema.py`) interpolating shape width, height, corner radius, and cursor target path without hard cuts between states.
- **Shadow Model:** Gaussian blur (`radius=20`, `+18px` Y offset, `alpha=72` dark states / `alpha=35` white toast state).
- **Audio Sync (`mix_timeline_audio`):** `click` at `0.50s`, `pop` at `1.30s`, `whoosh` at `1.75s`, `notification` at `4.50s` normalized to `-16.0 LUFS`.
