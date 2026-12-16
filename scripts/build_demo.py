"""Build and validate the first complete working Tinglish AI demo in examples/ai-technology-demo/."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from engine.analyzer import analyze_media_bundle
from engine.director import decode_video_to_blueprint, direct_project
from engine.quality import run_quality_check
from engine.rendering import create_synthetic_talking_head_fixture, render_project_to_media
from engine.timeline import create_project

DEMO_DIR = Path(__file__).resolve().parents[1] / "examples" / "ai-technology-demo"


def main() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    words = json.loads((DEMO_DIR / "words.json").read_text(encoding="utf-8"))

    src_mp4 = DEMO_DIR / "source_demo.mp4"
    create_synthetic_talking_head_fixture(src_mp4, width=720, height=1280, fps=24, duration=8.5)

    analysis = analyze_media_bundle(
        src_mp4,
        output_dir=DEMO_DIR / "analysis",
        transcript_words=words,
        language="tinglish",
    )

    proj = create_project(
        name="AI Technology Evolution — Tinglish Demo",
        source_media="examples/ai-technology-demo/source_demo.mp4",
        width=720,
        height=1280,
        fps=24,
        duration=8.5,
        performance_mode="low_spec",
    )
    directed = direct_project(proj, analysis, intensity="professional", segmentation_confidence=0.45)
    directed["tracks"]["captions"]["style"] = "active_word"
    directed["tracks"]["captions"]["language"] = "tinglish"
    (DEMO_DIR / "project.json").write_text(json.dumps(directed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Render using full source path in memory while keeping relative reference in project.json
    render_proj = json.loads(json.dumps(directed))
    render_proj["source_media"] = [{"id": "src_main", "path": str(src_mp4)}]
    out_mp4 = DEMO_DIR / "output_demo.mp4"
    render_res = render_project_to_media(render_proj, out_mp4, performance_mode="low_spec")

    preview_png = DEMO_DIR / "preview_frame.png"
    render_project_to_media(render_proj, preview_png, preview_still_sec=2.3, performance_mode="low_spec")

    qc = run_quality_check(out_mp4, project=render_proj, expected_aspect="9:16")
    (DEMO_DIR / "qc_report.json").write_text(json.dumps(qc, indent=2) + "\n", encoding="utf-8")

    decode_video_to_blueprint(out_mp4, output_dir=DEMO_DIR, transcript_words=words, language="tinglish", timeline=directed)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(out_mp4)],
        capture_output=True, text=True, check=True,
    )
    print("Render summary:", json.dumps(render_res, indent=2))
    print("QC status:", qc["status"])
    print("FFprobe streams:", len(json.loads(probe.stdout)["streams"]))


if __name__ == "__main__":
    main()
