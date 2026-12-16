"""Face-aware safe positioning and negative-space placement helpers."""

from __future__ import annotations

from typing import Any


ZONE_COORDS = {
    "top_left": {"x": 0.24, "y": 0.22},
    "top_right": {"x": 0.76, "y": 0.22},
    "bottom_left": {"x": 0.24, "y": 0.74},
    "bottom_right": {"x": 0.76, "y": 0.74},
    "top_center": {"x": 0.50, "y": 0.18},
    "bottom_center": {"x": 0.50, "y": 0.78},
}


def pick_safe_graphic_position(
    speaker_tracking: dict[str, Any] | None = None,
    *,
    preferred_zone: str | None = None,
    avoid_caption_y: float = 0.74,
) -> dict[str, float]:
    """Return normalized (x, y) coordinates inside clean negative space that avoid the speaker face and captions."""
    if preferred_zone and preferred_zone in ZONE_COORDS:
        return dict(ZONE_COORDS[preferred_zone])

    if not speaker_tracking:
        return dict(ZONE_COORDS["top_right"])

    zone = speaker_tracking.get("recommended_graphic_zone")
    if zone in ZONE_COORDS:
        coord = dict(ZONE_COORDS[zone])
        if abs(coord["y"] - avoid_caption_y) < 0.12:
            coord["y"] = 0.22
        return coord

    face_center = speaker_tracking.get("average_face_center", {"x": 0.5, "y": 0.38})
    fx = float(face_center.get("x", 0.5))
    return {"x": 0.76 if fx <= 0.52 else 0.24, "y": 0.24}
