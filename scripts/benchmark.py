"""Reproducible local CPU benchmark comparing CPU Pillow+FFmpeg, Chromium HTML5-to-MP4, and SFX DSP."""

from __future__ import annotations

import json
import tempfile
import time
from pathlib import Path

from engine.audio import SFX_CATEGORIES, synthesize_sfx
from engine.rendering import create_synthetic_talking_head_fixture, render_project_to_media
from engine.rendering.html_renderer import render_project_html_chromium
from engine.timeline import add_layer, create_project


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="mguru-bench-") as tmp:
        tmp_dir = Path(tmp)
        src = tmp_dir / "src_2s.mp4"
        t0 = time.perf_counter()
        create_synthetic_talking_head_fixture(src, width=360, height=640, fps=24, duration=2.0)
        t_fixture = round(time.perf_counter() - t0, 3)

        proj = create_project(name="Benchmark", source_media=str(src), width=360, height=640, fps=24, duration=2.0, performance_mode="low_spec")
        add_layer(proj, {
            "type": "threejs", "component": "RotatingGlobe", "title": "3D Globe",
            "start": 0.2, "end": 1.8, "position": {"x": 0.5, "y": 0.35}, "scale": 0.85,
            "depth": "safe_side_panel", "accent": "#38BDF8",
            "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
        })

        t1 = time.perf_counter()
        render_project_to_media(proj, tmp_dir / "cpu_out.mp4", performance_mode="low_spec")
        t_cpu = round(time.perf_counter() - t1, 3)

        t2 = time.perf_counter()
        render_project_html_chromium(proj, tmp_dir / "html_out.mp4", fps=24)
        t_html = round(time.perf_counter() - t2, 3)

        t3 = time.perf_counter()
        for k in SFX_CATEGORIES:
            synthesize_sfx(k, tmp_dir / f"{k}.wav", duration=0.25)
        t_sfx = round(time.perf_counter() - t3, 3)

        report = {
            "test_clip": "360x640 @ 24fps, 2.0s (48 frames)",
            "synthetic_fixture_sec": t_fixture,
            "cpu_pillow_render_sec": t_cpu,
            "chromium_html_render_sec": t_html,
            "all_28_sfx_synthesis_sec": t_sfx,
        }
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
