---
name: "02-graphics-cursor-morph"
description: "Generates a seamless 1080x1080 damped-spring Cursor Morph UI Widget motion graphic MP4 (Button -> Loader -> Check -> Music Player -> Volume Slider -> Toast -> Button) from custom labels using MotionGuru's Pillow/NumPy rawvideo pipe + Pro SFX."
---

# 02 · Cursor Morph Widget Motion Graphic

Engine implementation: [description.md](description.md) & `engine/rendering/cursor_morph.py`.

## Collect Parameters
1. `button_label` (max 14 chars, e.g. `Generate Reel`)
2. `track_title` (max 22 chars, e.g. `MotionGuru 3D Mix`)
3. `track_subtitle` (max 24 chars)
4. `toast_text` (max 28 chars)
5. `accent_hex` (default `#8B5CF6`)

## Render Locally (Zero Browser Needed)
```python
from pathlib import Path
from engine.rendering import render_cursor_morph_widget

render_cursor_morph_widget(
    Path("examples/cursor-morph-widget/cursor_morph_demo.mp4"),
    button_label="Generate Reel",
    track_title="MotionGuru 3D Mix",
    track_subtitle="Chaituverse Studio",
    toast_text="Rendered 1080p Ready",
    accent_hex="#8B5CF6",
)
```

## Mandatory Visual Verification
Inspect contact sheet stills (`generate_contact_sheet`) before delivering to confirm zero clipped labels, crisp Gaussian drop shadows, smooth damped-spring shapes, and `-16 LUFS` synced UI click/pop/notification SFX.
