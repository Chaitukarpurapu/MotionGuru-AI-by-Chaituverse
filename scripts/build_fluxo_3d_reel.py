"""Render the showcase 9:16 Reel combining Dual-Font Script Captions, 3D Glossy Emojis, 3D Skills, and Pro SFX."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.media_tools import generate_contact_sheet
from engine.quality import run_quality_check
from engine.rendering.html_renderer import render_project_html_chromium
from engine.timeline import add_layer, create_project
from scripts.build_skydiving_reel import DEFAULT_SOURCE, OUT_DIR, SEGMENTS, WORDS


def build_fluxo_3d_reel(source_path: Path, out_dir: Path) -> dict[str, Any]:
    src = Path(source_path).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source video not found: {src}")
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-fluxo3d-") as tmp:
        cleaned_src = Path(tmp) / "cleaned_src.mp4"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(src), "-c:v", "copy",
                "-af", "highpass=f=90,afftdn=nf=-25",
                "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(cleaned_src),
            ],
            check=True,
        )

        project = create_project(
            name="Skydiving AI Reel v2 — Script Duo + 3D Emojis + 3D Skills",
            source_media=str(cleaned_src),
            width=720,
            height=1280,
            fps=24,
            duration=10.0,
            brand_id="chaituverse",
            performance_mode="balanced",
        )
        project["transcript"] = {"language": "tinglish", "words": WORDS, "segments": SEGMENTS}
        project["tracks"]["captions"] = {
            "style": "script_duo",
            "language": "tinglish",
            "y": 0.78,
            "safe_zone": True,
            "keywords": ["AI", "develop", "Eluru", "Aakasam"],
            "segments": SEGMENTS,
        }

        # 0.0s–2.4s: 3D Extruded Title + Mind-Blown Glossy 3D Emoji
        add_layer(project, {
            "id": "ext3d_01", "type": "threejs", "component": "ExtrudedText3D",
            "title": "AI EVOLVE", "start": 0.35, "end": 2.35,
            "position": {"x": 0.50, "y": 0.09}, "scale": 0.92, "accent": "#38BDF8", "depth": "safe_top_zone",
        })
        add_layer(project, {
            "id": "emoji_mindblown", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "🤯", "title": "Mind Blown", "start": 1.10, "end": 2.38,
            "position": {"x": 0.80, "y": 0.24}, "scale": 0.90, "accent": "#F59E0B", "depth": "safe_side_panel",
        })

        # 2.5s–5.8s: Wide Pullback Shot -> 3D Phone Skill + 3D Rocket Emoji
        add_layer(project, {
            "id": "phone3d_01", "type": "threejs", "component": "Phone3D",
            "title": "Eluru -> Sky", "subtitle": "Live Track 3D Skill",
            "start": 2.60, "end": 5.75, "position": {"x": 0.21, "y": 0.21},
            "scale": 0.74, "accent": "#38BDF8", "depth": "safe_sky_left",
        })
        add_layer(project, {
            "id": "emoji_rocket", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "🚀", "title": "Rocket", "start": 2.75, "end": 5.75,
            "position": {"x": 0.80, "y": 0.25}, "scale": 0.92, "accent": "#38BDF8", "depth": "safe_sky_right",
        })

        # 5.8s–9.8s: Push-in Punchline -> 3D Holographic Skill Card + Sparkle 3D Emoji
        add_layer(project, {
            "id": "skill3d_01", "type": "threejs", "component": "SkillCard3D",
            "kicker": "3D SKILL // LIVE SKY", "title": "AI Auto-Edit",
            "subtitle": "3D + Pro SFX + Script Duo", "start": 5.90, "end": 9.70,
            "position": {"x": 0.24, "y": 0.14}, "scale": 0.86, "accent": "#8B5CF6", "depth": "safe_sky_left",
        })
        add_layer(project, {
            "id": "emoji_sparkle", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "✨", "title": "Sparkle", "start": 6.10, "end": 9.75,
            "position": {"x": 0.80, "y": 0.22}, "scale": 0.90, "accent": "#38BDF8", "depth": "safe_sky_right",
        })

        # Synced Pro Sound Vault cues
        project["tracks"]["sfx_events"].extend([
            {"asset": "SFX Rensei uses the most/Granular, Button, Select (22).wav", "fallback": "click", "time": 0.35, "volume": 0.28},
            {"asset": "UI 2/Clicks/Pop Flash.wav", "fallback": "pop", "time": 1.10, "trim": 0.65, "fade_out": 0.25, "volume": 0.30},
            {"asset": "UI 2/wooshes/Whoosh Impact.wav", "fallback": "cinematic_hit", "time": 2.18, "trim": 1.45, "fade_out": 0.55, "volume": 0.36},
            {"asset": "SFX Rensei uses the most/Sliding Count Audio Extracted.wav", "fallback": "mechanical", "time": 2.65, "volume": 0.42},
            {"asset": "SFX Pack/Whoosh/ES_Whoosh_Reverse_3_-_SFX_Producer.mp3", "fallback": "reverse_whoosh", "time": 4.85, "trim": 1.25, "fade_in": 0.25, "fade_out": 0.18, "volume": 0.40},
            {"asset": "SFX Pack/Whoosh/ES_Whip_Whoosh_Swoosh_1_-_SFX_Producer.mp3", "fallback": "whoosh", "time": 5.95, "volume": 0.42},
            {"asset": "SFX Rensei uses the most/Impact, Sub, Drop.wav", "fallback": "sub_drop", "time": 7.62, "trim": 1.15, "fade_out": 0.55, "volume": 0.24},
            {"asset": "UI/Sparkle.mp3", "fallback": "logo_reveal", "time": 8.30, "trim": 1.25, "fade_out": 0.40, "volume": 0.58},
        ])

        out_mp4 = out_dir / "output_skydiving_3d_fluxo.mp4"
        render_info = render_project_html_chromium(project, out_mp4, fps=24)
        qc = run_quality_check(out_mp4, project=project)
        contact_png = out_dir / "contact_sheet_3d_fluxo.png"
        generate_contact_sheet(out_mp4, contact_png, cols=4, rows=3)

    return {"output": str(out_mp4), "contact_sheet": str(contact_png), "render": render_info, "qc": qc}


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3D + Emoji + Dual-Font Script showcase Reel")
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    args = parser.parse_args()
    print(json.dumps(build_fluxo_3d_reel(Path(args.source), Path(args.out_dir)), indent=2))


if __name__ == "__main__":
    main()
