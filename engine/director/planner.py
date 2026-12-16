"""AI Creative Director: sentence-by-sentence creative reasoning with visual hierarchy & restraint."""

from __future__ import annotations

import copy
from typing import Any

from engine.timeline import add_layer
from engine.tracking import pick_safe_graphic_position

EDITING_INTENSITIES = {
    "minimal": {"max_layers_per_10s": 1, "allow_camera": False, "caption_style": "minimal_pro", "sfx_gain": 0.45},
    "clean": {"max_layers_per_10s": 2, "allow_camera": True, "caption_style": "editorial", "sfx_gain": 0.55},
    "professional": {"max_layers_per_10s": 3, "allow_camera": True, "caption_style": "active_word", "sfx_gain": 0.65},
    "dynamic": {"max_layers_per_10s": 4, "allow_camera": True, "caption_style": "word_kinetic", "sfx_gain": 0.72},
    "cinematic": {"max_layers_per_10s": 3, "allow_camera": True, "caption_style": "cinematic", "sfx_gain": 0.75},
    "high_energy": {"max_layers_per_10s": 5, "allow_camera": True, "caption_style": "bold_podcast", "sfx_gain": 0.85},
    "experimental": {"max_layers_per_10s": 5, "allow_camera": True, "caption_style": "oversized_masked", "sfx_gain": 0.8},
}


def build_creative_plan(
    analysis: dict[str, Any],
    *,
    intensity: str = "professional",
    segmentation_confidence: float = 0.4,
) -> list[dict[str, Any]]:
    """Evaluate every transcript sentence across the 10 Creative Director questions."""
    cfg = EDITING_INTENSITIES.get(intensity, EDITING_INTENSITIES["professional"])
    sentences = analysis.get("transcript", {}).get("sentences", [])
    words = analysis.get("transcript", {}).get("words", [])
    tracking = analysis.get("speaker_tracking", {})
    duration = float(analysis.get("video", {}).get("duration", 8.0))
    can_behind = segmentation_confidence >= 0.65
    safe_pos = pick_safe_graphic_position(tracking)

    decisions: list[dict[str, Any]] = []
    last_visual_end = -1.0

    # If no sentences exist, inspect raw visual summary
    if not sentences:
        decisions.append({
            "sentence_id": "sent_01",
            "communicated": "Visual opening shot without spoken transcript",
            "requires_visual_support": intensity in ("dynamic", "cinematic", "high_energy"),
            "technique": "TitleLowerThird" if intensity != "minimal" else "none",
            "placement": "safe_side_panel" if not can_behind else "behind_presenter",
            "coordinates": safe_pos,
            "start": 0.3,
            "end": round(min(duration, 2.8), 2),
            "entry": "smooth_scale",
            "exit": "fade_out",
            "sfx": "whoosh",
            "camera_move": "push_in" if cfg["allow_camera"] else "none",
            "restraint_note": "Keep center clear; avoid unnecessary overlay clutter.",
        })
        return decisions

    for idx, sent in enumerate(sentences):
        text = str(sent.get("text", ""))
        low = text.lower()
        s_start = float(sent.get("start", 0.0))
        s_end = float(sent.get("end", min(duration, s_start + 2.5)))

        # Look for grounded entities or conceptual metaphors in this sentence
        planned_elements: list[dict[str, Any]] = []
        sent_words = [w for w in words if s_start - 0.15 <= float(w.get("s", 0)) <= s_end + 0.15]

        def _word_time(substr: str, fallback: float) -> float:
            for w in sent_words:
                if substr in w["w"].lower():
                    return float(w["s"])
            return fallback

        if "chatgpt" in low:
            t0 = _word_time("chatgpt", s_start)
            planned_elements.append({
                "component": "BrandFeatureCard",
                "type": "logo",
                "title": "ChatGPT",
                "subtitle": "AI Assistant",
                "accent": "#10A37F",
                "start": round(t0, 2),
                "end": round(min(duration, t0 + 2.2), 2),
                "position": {"x": 0.24, "y": 0.23} if safe_pos["x"] > 0.5 else {"x": 0.76, "y": 0.23},
                "scale": 0.85,
                "depth": "behind_presenter" if can_behind else "safe_side_panel",
                "animation": {"entry": "float_in", "exit": "fade_out", "easing": "ease-out"},
                "sound": {"asset": "pop", "offset": 0.0},
            })

        if "evolve" in low or "global" in low or "world" in low:
            t0 = _word_time("evolve", s_start + 0.4)
            planned_elements.append({
                "component": "RotatingGlobe",
                "type": "threejs",
                "title": "NEURAL EVOLUTION",
                "accent": "#38BDF8",
                "neural_lines": True,
                "particles": True,
                "start": round(t0, 2),
                "end": round(min(duration, t0 + 3.0), 2),
                "position": {"x": 0.5, "y": 0.40} if can_behind else dict(safe_pos),
                "scale": 0.9 if can_behind else 0.72,
                "depth": "behind_presenter" if can_behind else "safe_side_panel",
                "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
                "sound": {"asset": "whoosh", "offset": 0.0},
                "camera": "push_in" if cfg["allow_camera"] else "none",
            })

        if "claude" in low:
            t0 = _word_time("claude", s_start)
            planned_elements.append({
                "component": "BrandFeatureCard",
                "type": "logo",
                "title": "Claude",
                "subtitle": "Anthropic AI",
                "accent": "#D97757",
                "start": round(t0, 2),
                "end": round(min(duration, t0 + 2.3), 2),
                "position": {"x": 0.23, "y": 0.23},
                "scale": 0.82,
                "depth": "safe_side_panel",
                "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
                "sound": {"asset": "notification", "offset": 0.0},
            })

        if "antigravity" in low:
            t0 = _word_time("antigravity", s_start + 0.3)
            planned_elements.append({
                "component": "FloatingInterfaceCard",
                "type": "ui",
                "title": "Google Antigravity",
                "subtitle": "Agentic AI Workspace",
                "accent": "#8B5CF6",
                "parallax": True,
                "start": round(t0, 2),
                "end": round(min(duration, t0 + 2.5), 2),
                "position": {"x": 0.77, "y": 0.25},
                "scale": 0.84,
                "depth": "safe_side_panel",
                "animation": {"entry": "float_in", "exit": "fade_out", "easing": "spring"},
                "sound": {"asset": "digital_interface", "offset": 0.0},
            })

        if "automate" in low or "automatic" in low or "workflow" in low:
            t0 = _word_time("automate", s_start + 0.2)
            planned_elements.append({
                "component": "WorkflowDiagram",
                "type": "motion",
                "title": "AUTO-EDIT PIPELINE",
                "nodes": ["Script", "Voice", "3D FX", "MP4"],
                "accent": "#38BDF8",
                "start": round(t0, 2),
                "end": round(min(duration, max(t0 + 2.4, s_end)), 2),
                "position": {"x": 0.50, "y": 0.24},
                "scale": 0.88,
                "depth": "safe_side_panel",
                "animation": {"entry": "slide_up", "exit": "fade_out", "easing": "ease-out"},
                "sound": {"asset": "mechanical", "offset": 0.05},
            })

        # Restraint rule: if intensity is minimal, keep only top priority graphic
        if intensity == "minimal" and len(planned_elements) > 1:
            planned_elements = planned_elements[:1]

        requires_support = len(planned_elements) > 0
        if not requires_support and (s_start - last_visual_end) >= 1.5 and idx == 0 and intensity != "minimal":
            requires_support = True
            planned_elements.append({
                "component": "EditorialCallout",
                "type": "text",
                "title": text[:28].upper(),
                "accent": "#8B5CF6",
                "start": round(s_start, 2),
                "end": round(min(duration, s_start + 2.0), 2),
                "position": dict(safe_pos),
                "scale": 0.8,
                "depth": "safe_side_panel",
                "animation": {"entry": "fade_up", "exit": "fade_out"},
                "sound": {"asset": "pop", "offset": 0.0},
            })

        if planned_elements:
            last_visual_end = max(el["end"] for el in planned_elements)

        decisions.append({
            "sentence_id": sent.get("id", f"sent_{idx + 1:02d}"),
            "communicated": text,
            "requires_visual_support": requires_support,
            "technique": ", ".join(el["component"] for el in planned_elements) if planned_elements else "Clean presenter hold",
            "placement": planned_elements[0]["depth"] if planned_elements else "none",
            "coordinates": planned_elements[0]["position"] if planned_elements else safe_pos,
            "start": s_start,
            "end": s_end,
            "entry": planned_elements[0]["animation"]["entry"] if planned_elements else "none",
            "exit": planned_elements[0]["animation"]["exit"] if planned_elements else "none",
            "sfx": planned_elements[0]["sound"]["asset"] if planned_elements else "none",
            "camera_move": "push_in" if (cfg["allow_camera"] and any(el.get("camera") == "push_in" for el in planned_elements)) else "hold",
            "restraint_note": (
                "Removing overlapping graphics preserves presenter visibility."
                if not planned_elements
                else "Positioned in negative space / behind presenter to maintain hierarchy."
            ),
            "layers": planned_elements,
        })

    return decisions


def direct_project(
    project: dict[str, Any],
    analysis: dict[str, Any],
    *,
    intensity: str = "professional",
    segmentation_confidence: float = 0.4,
) -> dict[str, Any]:
    """Populate a timeline project with AI Creative Director decisions, camera push-ins, and SFX."""
    proj = copy.deepcopy(project)
    cfg = EDITING_INTENSITIES.get(intensity, EDITING_INTENSITIES["professional"])
    decisions = build_creative_plan(
        analysis,
        intensity=intensity,
        segmentation_confidence=segmentation_confidence,
    )

    proj["transcript"] = analysis.get("transcript", proj.get("transcript", {}))
    proj["scenes"] = analysis.get("scenes", {}).get("boundaries", proj.get("scenes", []))
    proj["tracks"].setdefault("captions", {})["style"] = cfg["caption_style"]

    for dec in decisions:
        for layer in dec.get("layers", []):
            add_layer(proj, layer, action_label=f"Director add {layer['component']}")
            snd = layer.get("sound")
            if isinstance(snd, dict) and snd.get("asset"):
                proj["tracks"].setdefault("sfx_events", []).append({
                    "time": round(float(layer["start"]) + float(snd.get("offset", 0.0)), 3),
                    "asset": snd["asset"],
                    "volume": cfg["sfx_gain"],
                    "reason": f"Sync to {layer['component']}",
                })
        if dec.get("camera_move") == "push_in":
            proj["tracks"].setdefault("camera_events", []).append({
                "preset": "push_in",
                "mode": "2d_simulated",
                "start": dec["start"],
                "end": dec["end"],
                "intensity": 0.10,
                "easing": "ease-in-out",
            })

    proj["creative_director"] = {
        "intensity": intensity,
        "segmentation_confidence": segmentation_confidence,
        "sentence_decisions": [{k: v for k, v in d.items() if k != "layers"} for d in decisions],
    }
    return proj
