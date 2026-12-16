---
name: motionguru-3d-fx
description: Add 3D glossy emojis, 3D video skills (ExtrudedText3D, Phone3D, SkillCard3D, ParticleVortex3D, GridFloor3D, RotatingGlobe), and dual-font Hinglish/Tinglish caption lockups to MotionGuru AI timelines and MP4 exports.
---

# MotionGuru 3D Emojis, 3D Skills & Dual-Font Captions

Use this skill whenever transforming raw talking-head Reels with 3D motion skills, glossy 3D emojis, or dual-font mixed-script captions (`script_duo`, `paper_tags`, `mint_pop`, `red_signature`, `center_script`, `kinetic_stack`, `hand_underline`).

## 1. Dual-Font Caption Presets
Set `project["tracks"]["captions"]["style"]` to any signature lockup ID:
- `lyrical_pop`, `center_script`, `script_lessons`, `hand_wiggle`, `hand_underline`
- `red_signature`, `glow_caps`, `italic_glow`, `mint_pop`, `paper_tags`
- `kinetic_stack`, `script_duo`, `ekdam`, `zyada`, `ink_flow`, `magazine`

All `16` lockups render deterministically in both `/captions` (`apps/web`) and `render_project_html_chromium` (`engine/rendering/html_renderer.py`).

## 2. 3D Glossy Emojis (`ThreeDEmoji`)
Add a layer with `"component": "ThreeDEmoji"`:
```json
{
  "type": "sticker",
  "component": "ThreeDEmoji",
  "emoji": "🤯",
  "start": 1.0,
  "end": 2.4,
  "position": {"x": 0.78, "y": 0.24},
  "scale": 0.95,
  "accent": "#F59E0B",
  "depth": "safe_side_panel"
}
```
Supported presets cover `🤯`, `🚀`, `🔥`, `💡`, `⚡`, `💰`, `✨`, `🎯`, `🎙️`, `🤖`.

## 3. Reusable 3D Video Skills
Add any component under `"tracks.motion_layers"` and render via `chromium_html`:
- `ExtrudedText3D`: 10-slice Z-depth metallic title (`"title": "AI SKILLS"`)
- `Phone3D`: Perspective animated titanium smartphone mockup (`"title"`, `"subtitle"`)
- `SkillCard3D`: Tilting 3D holographic skill badge (`"kicker"`, `"title"`, `"subtitle"`)
- `ParticleVortex3D`: Depth-sorted 3D bokeh/data field
- `GridFloor3D`: Perspective cyber grid plane
- `RotatingGlobe`: Wireframe orbital sphere

## 4. Natural Language Shortcuts
In `motionguru edit-nl` or Studio:
- `"Use script duo captions"`
- `"1.2s add 3d rocket emoji"`
- `"3 seconds daggara 3d phone skill add cheyi"`
- `"Add 3d extruded AI SKILLS behind me"`
