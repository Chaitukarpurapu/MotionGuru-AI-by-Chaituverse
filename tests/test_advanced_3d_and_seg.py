"""Unit tests for offline TTF->SVG Three.js extrusion, behind-presenter segmentation, and HyperFrames components."""

from __future__ import annotations

import numpy as np

from engine.rendering.font_geometry import text_to_svg_markup
from engine.rendering.html_renderer import compile_project_to_html
from engine.segmentation import segment_presenter_frame
from engine.timeline import add_layer, create_project


def test_text_to_svg_markup_generates_paths() -> None:
    svg = text_to_svg_markup("GURU")
    assert svg.startswith("<svg")
    assert "<path" in svg


def test_compile_project_includes_threejs_and_behind_presenter_layers() -> None:
    proj = create_project(name="AdvTest", width=720, height=1280, fps=24, duration=8.0)
    add_layer(proj, {
        "id": "m1", "type": "motion", "component": "GeoMapPin",
        "title": "ELURU, AP", "coords": "16.71°N 81.09°E", "depth": "behind_presenter",
        "start": 0.5, "end": 4.0, "position": {"x": 0.5, "y": 0.44},
    })
    add_layer(proj, {
        "id": "t1", "type": "motion", "component": "BehindTypeMask",
        "title": "ELURU", "depth": "behind_presenter", "start": 0.5, "end": 4.0,
        "position": {"x": 0.5, "y": 0.18},
    })
    add_layer(proj, {
        "id": "p1", "type": "editorial", "component": "PhysicalInsert",
        "title": "4 HRS", "start": 1.0, "end": 3.5, "position": {"x": 0.2, "y": 0.2},
    })
    add_layer(proj, {
        "id": "s1", "type": "threejs", "component": "Studio3DStage",
        "title": "GURU", "finish": "chrome", "theme": "emerald", "start": 4.0, "end": 8.0,
        "position": {"x": 0.5, "y": 0.45},
    })

    html = compile_project_to_html(proj, transparent_bg=True)
    assert "clip-path: polygon(2px 0, 100% 0, 100% 100%, 0 100%, 0 2px)" in html
    assert "PROJECT_SVGS" in html
    assert "ELURU, AP" in html
    assert "__setPlaneMode" in html
    assert "__hasBehindAt" in html


def test_segment_presenter_frame_safe_contract() -> None:
    blank = np.zeros((128, 96, 3), dtype=np.uint8)
    out = segment_presenter_frame(blank, allow_download=False)
    assert out["composition_mode"] in {"behind_presenter", "safe_side_panel"}
    assert "confidence" in out
