"""Render working demonstrations of the decoded pipe architectures:
1. Pure Pillow/NumPy rawvideo pipe 1:1 Cursor Morph Widget (`examples/cursor-morph-widget/cursor_morph_demo.mp4`)
2. Zero-disk Chromium `image2pipe` Reel + QA still (`examples/skydiving-ai-reel/output_skydiving_pipe.mp4`)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.media_tools import generate_contact_sheet
from engine.quality import run_quality_check
from engine.rendering import (
    render_cursor_morph_widget,
    render_project_pipe_chromium,
    render_project_still_chromium,
)
from engine.timeline import add_layer, create_project
from engine.transcription import syllable_spread_timings


def main() -> None:
    # 1. Pure Python Pillow/NumPy damped-spring UI morph loop (no browser)
    cm_dir = REPO_ROOT / "examples" / "cursor-morph-widget"
    cm_mp4 = cm_dir / "cursor_morph_demo.mp4"
    cm_info = render_cursor_morph_widget(
        cm_mp4,
        button_label="Generate Reel",
        track_title="MotionGuru 3D Mix",
        track_subtitle="Chaituverse Studio",
        toast_text="Rendered 1080p Ready",
        accent_hex="#8B5CF6",
        size=1080,
        fps=30,
        duration=6.0,
    )
    cm_sheet = cm_dir / "contact_sheet.png"
    generate_contact_sheet(cm_mp4, cm_sheet, cols=4, rows=3)
    cm_qc = run_quality_check(cm_mp4, expected_aspect="1:1")
    (cm_dir / "qc_report.json").write_text(json.dumps(cm_qc, indent=2) + "\n", encoding="utf-8")

    # 2. Zero-disk Chromium image2pipe Reel using syllable_spread_timings + still QA check
    pipe_dir = REPO_ROOT / "examples" / "pipe-render-demo"
    pipe_dir.mkdir(parents=True, exist_ok=True)
    ts = syllable_spread_timings(
        "AI evolve avuthondi. MotionGuru 3D pipe!",
        start_sec=0.3,
        end_sec=4.6,
        max_words_per_chunk=3,
    )
    proj = create_project(
        name="Pipe Streaming + Syllable Timing Demo",
        width=720,
        height=1280,
        fps=24,
        duration=5.0,
        brand_id="chaituverse",
        performance_mode="low_spec",
    )
    proj["transcript"] = {"language": "tinglish", "words": ts["words"], "segments": ts["segments"]}
    proj["tracks"]["captions"] = {"style": "mint_pop", "language": "tinglish", "y": 0.78, "safe_zone": True, "segments": ts["segments"]}
    add_layer(proj, {
        "id": "ext_pipe", "type": "threejs", "component": "ExtrudedText3D", "title": "ZERO-DISK PIPE",
        "start": 0.2, "end": 4.8, "position": {"x": 0.5, "y": 0.14}, "scale": 0.72, "accent": "#34D399", "depth": "safe_top_zone",
    })
    add_layer(proj, {
        "id": "phone_pipe", "type": "threejs", "component": "Phone3D", "title": "Mint Pop AI",
        "subtitle": "Pipe 24fps Stream", "start": 0.5, "end": 4.7, "position": {"x": 0.5, "y": 0.45}, "scale": 0.92, "accent": "#38BDF8", "depth": "safe_side_panel",
    })
    add_layer(proj, {
        "id": "emoji_pipe", "type": "sticker", "component": "ThreeDEmoji", "emoji": "⚡", "title": "Bolt",
        "start": 1.4, "end": 4.5, "position": {"x": 0.80, "y": 0.27}, "scale": 0.9, "accent": "#FACC15", "depth": "safe_side_panel",
    })
    proj["tracks"]["sfx_events"].extend([
        {"asset": "pop", "time": 0.3, "volume": 0.45},
        {"asset": "whoosh", "time": 1.4, "volume": 0.42},
        {"asset": "notification", "time": 3.2, "volume": 0.40},
    ])

    still_png = pipe_dir / "still_preview_2s.png"
    still_info = render_project_still_chromium(proj, still_png, timestamp_sec=2.0)
    pipe_mp4 = pipe_dir / "pipe_showcase.mp4"
    pipe_info = render_project_pipe_chromium(proj, pipe_mp4, fps=24)
    pipe_sheet = pipe_dir / "contact_sheet.png"
    generate_contact_sheet(pipe_mp4, pipe_sheet, cols=4, rows=2)
    pipe_qc = run_quality_check(pipe_mp4, project=proj, expected_aspect="9:16")
    (pipe_dir / "qc_report.json").write_text(json.dumps(pipe_qc, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "cursor_morph": {"info": cm_info, "qc": cm_qc["status"]},
        "pipe_demo": {"still": still_info, "info": pipe_info, "qc": pipe_qc["status"]},
    }, indent=2))


if __name__ == "__main__":
    main()
