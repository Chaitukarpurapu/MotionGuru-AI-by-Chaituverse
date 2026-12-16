"""CPU-first deterministic 2D/3D video rendering, camera/transition/export presets."""

from .presets import CAMERA_PRESETS, TRANSITION_PRESETS, EXPORT_PRESETS, PERFORMANCE_MODES
from .scene_3d import (
    render_rotating_globe_rgba,
    render_brand_feature_card_rgba,
    render_workflow_diagram_rgba,
    render_floating_interface_rgba,
)
from .renderer import render_project_to_media, create_synthetic_talking_head_fixture
from .html_renderer import render_project_html_chromium, render_project_pipe_chromium, render_project_still_chromium
from .cursor_morph import render_cursor_morph_widget

__all__ = [
    "CAMERA_PRESETS",
    "TRANSITION_PRESETS",
    "EXPORT_PRESETS",
    "PERFORMANCE_MODES",
    "render_rotating_globe_rgba",
    "render_brand_feature_card_rgba",
    "render_workflow_diagram_rgba",
    "render_floating_interface_rgba",
    "render_project_to_media",
    "create_synthetic_talking_head_fixture",
    "render_project_html_chromium",
    "render_project_pipe_chromium",
    "render_project_still_chromium",
    "render_cursor_morph_widget",
]
