"""Versioned project JSON schema (`2.0`) and deterministic frame/keyframe calculations."""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

SCHEMA_VERSION = "2.0"

EASINGS = {
    "linear": lambda t: t,
    "ease-in": lambda t: t * t * t,
    "ease-out": lambda t: 1.0 - (1.0 - t) ** 3,
    "ease-in-out": lambda t: 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2,
    "smooth_scale": lambda t: 1.0 - (1.0 - t) ** 2.5,
    "spring": lambda t: 1.0 - math.exp(-6.5 * t) * math.cos(11.0 * t) if t < 1.0 else 1.0,
}

SUPPORTED_LAYER_TYPES = {
    "text", "caption", "motion", "threejs", "camera", "transition",
    "sfx", "music", "sticker", "asset", "broll", "chart", "counter",
    "rect", "circle", "line", "ui", "editorial", "logo",
}


def clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, float(val)))


def time_to_frame(seconds: float, fps: int) -> int:
    return max(0, int(round(float(seconds) * int(fps))))


def frame_to_time(frame: int, fps: int) -> float:
    return round(max(0, int(frame)) / max(1, int(fps)), 6)


def damped_spring(t: float, *, omega: float = 28.0, zeta: float = 0.72) -> float:
    """Closed-form underdamped spring response starting at 0 and settling at 1 (inspired by UI morph physics)."""
    if t <= 0.0:
        return 0.0
    z = max(0.05, min(0.99, float(zeta)))
    wd = float(omega) * math.sqrt(1.0 - z * z)
    decay = math.exp(-z * float(omega) * t)
    return float(1.0 - decay * (math.cos(wd * t) + (z * float(omega) / wd) * math.sin(wd * t)))


def ease_value(progress: float, easing: str = "ease-out") -> float:
    p = clamp(progress, 0.0, 1.0)
    if easing == "damped_spring":
        return damped_spring(p * 0.45)
    fn = EASINGS.get(easing, EASINGS["ease-out"])
    return float(fn(p))


def create_project(
    *,
    name: str = "Untitled MotionGuru Project",
    source_media: str | None = None,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    duration: float = 10.0,
    performance_mode: str = "low_spec",
    brand_id: str = "chaituverse",
) -> dict[str, Any]:
    """Create a complete schema 2.0 MotionGuru project dict."""
    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": SCHEMA_VERSION,
        "id": f"proj_{int(datetime.now(timezone.utc).timestamp())}",
        "name": name,
        "created_at": now,
        "updated_at": now,
        "source_media": [{"id": "src_main", "path": source_media}] if source_media else [],
        "metadata": {
            "width": width,
            "height": height,
            "fps": fps,
            "duration": round(float(duration), 3),
            "aspect": "9:16" if height > width else ("16:9" if width > height else "1:1"),
            "performance_mode": performance_mode,
        },
        "transcript": {"language": "en", "segments": [], "words": []},
        "scenes": [
            {"id": "scene_01", "name": "Opening Hook", "start": 0.0, "end": round(float(duration), 3), "locked": False}
        ],
        "tracks": {
            "video": [{"id": "v_main", "source": "src_main", "start": 0.0, "end": round(float(duration), 3)}] if source_media else [],
            "audio": [{"id": "a_voice", "source": "src_main", "volume": 1.0, "muted": False}] if source_media else [],
            "captions": {"style": "active_word", "language": "tinglish", "y": 0.74, "safe_zone": True, "keywords": []},
            "motion_layers": [],
            "camera_events": [],
            "transitions": [],
            "sfx_events": [],
            "music": None,
        },
        "keyframes": {},
        "assets": [],
        "brand": {
            "id": brand_id,
            "name": "CHAITUVERSE",
            "accent": "#8B5CF6",
            "secondary": "#38BDF8",
            "font_head": "Poppins",
            "font_body": "Inter",
        },
        "export_settings": {
            "preset": "instagram_reels" if height > width else "youtube_landscape",
            "format": "mp4",
            "resolution": f"{width}x{height}",
            "fps": fps,
            "loudness_lufs": -14.0,
            "keep_original_voice": True,
        },
        "locks": {"scenes": [], "layers": []},
        "edit_history": {"cursor": -1, "undo_stack": [], "redo_stack": []},
    }


def validate_project(project: dict[str, Any]) -> None:
    if not isinstance(project, dict):
        raise ValueError("Project must be a JSON object")
    meta = project.get("metadata", {})
    width = int(meta.get("width", 1080))
    height = int(meta.get("height", 1920))
    fps = int(meta.get("fps", 30))
    duration = float(meta.get("duration", 0))
    if width < 64 or height < 64 or width > 3840 or height > 3840 or width % 2 or height % 2:
        raise ValueError("Video width and height must be even integers between 64 and 3840")
    if not 1 <= fps <= 60:
        raise ValueError("FPS must be between 1 and 60")
    if not math.isfinite(duration) or duration <= 0 or duration > 3600:
        raise ValueError("Duration must be > 0 and <= 3600 seconds")

    tracks = project.get("tracks", {})
    for layer in tracks.get("motion_layers", []):
        if not isinstance(layer, dict):
            raise ValueError("Motion layer must be an object")
        ltype = layer.get("type", "motion")
        if ltype not in SUPPORTED_LAYER_TYPES:
            raise ValueError(f"Unsupported layer type: {ltype}")
        start = float(layer.get("start", 0.0))
        end = float(layer.get("end", duration))
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            raise ValueError(f"Invalid layer timing on '{layer.get('id', 'unknown')}': {start}..{end}")


def evaluate_layer_state(layer: dict[str, Any], timestamp: float) -> dict[str, Any]:
    """Deterministically evaluate layer opacity, position, and scale at a given timestamp."""
    start = float(layer.get("start", 0.0))
    end = float(layer.get("end", start + 1.0))
    if timestamp < start or timestamp > end or end <= start:
        return {"visible": False, "opacity": 0.0, "progress": 0.0}

    anim = layer.get("animation", {})
    entry_dur = max(0.05, float(anim.get("entry_duration", 0.35)))
    exit_dur = max(0.05, float(anim.get("exit_duration", 0.25)))
    easing = anim.get("easing", "ease-out")

    in_p = ease_value((timestamp - start) / entry_dur, easing)
    out_p = ease_value((end - timestamp) / exit_dur, "ease-in")
    vis = min(in_p, out_p)

    pos = layer.get("position", {"x": 0.5, "y": 0.5})
    base_x = float(pos.get("x", 0.5))
    base_y = float(pos.get("y", 0.5))
    base_scale = float(layer.get("scale", 1.0))
    base_opacity = float(layer.get("opacity", 1.0))

    entry_style = anim.get("entry", "smooth_scale")
    scale = base_scale * (0.82 + 0.18 * in_p) if entry_style in ("smooth_scale", "zoom") else base_scale
    offset_y = (1.0 - in_p) * 0.04 if entry_style == "fade_up" else 0.0

    return {
        "visible": True,
        "opacity": round(clamp(base_opacity * vis), 4),
        "x": round(base_x, 4),
        "y": round(base_y + offset_y, 4),
        "scale": round(scale, 4),
        "progress": round(clamp((timestamp - start) / (end - start)), 4),
        "entry_progress": round(in_p, 4),
    }
