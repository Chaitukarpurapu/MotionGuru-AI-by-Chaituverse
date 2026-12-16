"""Natural Language Timeline Editor supporting English + Telugu/Tinglish edit commands."""

from __future__ import annotations

import copy
import re
from typing import Any

from engine.timeline import validate_project
from engine.timeline.history import _is_time_locked, _push_history


def _extract_time_seconds(text: str, default: float = 5.0) -> float:
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:sec|secs|seconds|s\b|daggara)", text.lower())
    if m:
        return max(0.0, float(m.group(1)))
    return default


def _target_scene_window(project: dict[str, Any], low: str) -> tuple[float, float] | None:
    if "second scene" in low or "scene 2" in low:
        scenes = project.get("scenes", [])
        if len(scenes) >= 2:
            return float(scenes[1]["start"]), float(scenes[1]["end"])
    if "first three seconds" in low or "first 3 seconds" in low:
        return 0.0, min(3.0, float(project.get("metadata", {}).get("duration", 3.0)))
    return None


def apply_natural_language_edit(project: dict[str, Any], instruction: str) -> dict[str, Any]:
    """Translate English or Tinglish natural language commands into a single atomic undoable timeline edit."""
    text = (instruction or "").strip()
    if not text:
        raise ValueError("Instruction cannot be empty")
    validate_project(project)
    low = text.lower()
    proj = copy.deepcopy(project)
    _push_history(proj, f"NL: {text[:45]}")

    duration = float(proj.get("metadata", {}).get("duration", 10.0))
    window = _target_scene_window(proj, low)
    applied_changes: list[str] = []
    layers = proj["tracks"].setdefault("motion_layers", [])

    def _add_nl_layer(layer: dict[str, Any]) -> None:
        s0, s1 = float(layer["start"]), float(layer["end"])
        locked_scene = _is_time_locked(proj, s0, s1)
        if locked_scene:
            raise ValueError(f"Scene '{locked_scene}' is locked")
        if not layer.get("id"):
            layer["id"] = f"{layer.get('component', layer.get('type', 'layer')).lower()}_{len(layers) + 1:03d}"
        layers.append(layer)

    # 1. Add globe at timestamp ("5 seconds daggara globe add cheyi.")
    if "globe" in low or "earth" in low:
        t0 = _extract_time_seconds(low, default=min(5.0, max(0.5, duration * 0.4)))
        t1 = min(duration, t0 + 3.0)
        if t1 <= t0:
            t0 = max(0.0, duration - 3.0)
            t1 = duration
        _add_nl_layer({
            "type": "threejs",
            "component": "RotatingGlobe",
            "title": "3D GLOBE",
            "start": round(t0, 2),
            "end": round(t1, 2),
            "position": {"x": 0.72, "y": 0.34},
            "scale": 0.8,
            "depth": "behind_presenter" if "venakala" in low or "behind" in low else "safe_side_panel",
            "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
            "sound": {"asset": "whoosh", "offset": 0.0},
        })
        proj["tracks"].setdefault("sfx_events", []).append({"time": round(t0, 2), "asset": "whoosh", "volume": 0.65})
        applied_changes.append(f"Added RotatingGlobe from {t0:.2f}s to {t1:.2f}s with whoosh SFX.")

    # 2. Place brand logo behind face/presenter ("Na face venakala ChatGPT logo pettu.")
    if ("logo" in low or "chatgpt" in low or "claude" in low or "antigravity" in low) and ("venakala" in low or "behind" in low or "pettu" in low or "add" in low):
        brand = "ChatGPT" if "chatgpt" in low else ("Claude" if "claude" in low else ("Google Antigravity" if "antigravity" in low else "Brand Mark"))
        t0 = _extract_time_seconds(low, default=0.8)
        t1 = min(duration, t0 + 2.6)
        _add_nl_layer({
            "type": "logo",
            "component": "BrandFeatureCard",
            "title": brand,
            "subtitle": "Authorized Mark",
            "start": round(t0, 2),
            "end": round(t1, 2),
            "position": {"x": 0.5, "y": 0.36},
            "scale": 0.9,
            "depth": "behind_presenter",
            "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
            "sound": {"asset": "pop", "offset": 0.0},
        })
        applied_changes.append(f"Placed {brand} behind presenter at {t0:.2f}s-{t1:.2f}s.")

    # 3. Caption style / color tweaks
    if "caption" in low or "subtitle" in low:
        cap = proj["tracks"].setdefault("captions", {})
        if "professional" in low or "minimal" in low or "clean" in low:
            cap["style"] = "minimal_pro"
            applied_changes.append("Updated caption style to 'minimal_pro'.")
        if "white" in low:
            cap["color_override"] = "#FFFFFF"
            applied_changes.append("Changed caption primary/highlight color to white (#FFFFFF).")
        if "editorial" in low:
            cap["style"] = "editorial"
            applied_changes.append("Updated caption style to 'editorial'.")

    # 4. Background music volume down
    if "music" in low and ("thagginchu" in low or "lower" in low or "reduce" in low or "down" in low or "quieter" in low):
        mus = proj["tracks"].get("music")
        if not isinstance(mus, dict):
            mus = {"path": None, "volume": 0.18, "ducking": True}
            proj["tracks"]["music"] = mus
        cur_vol = float(mus.get("volume", 0.22))
        mus["volume"] = round(max(0.05, cur_vol * 0.6), 3)
        mus["ducking"] = True
        applied_changes.append(f"Reduced background music volume to {mus['volume']} with voice ducking enabled.")

    # 5. Energetic opening ("First three seconds energetic ga undali.")
    if "energetic" in low or ("first" in low and "second" in low):
        s0, s1 = window if window else (0.0, min(3.0, duration))
        locked_scene = _is_time_locked(proj, s0, s1)
        if locked_scene:
            raise ValueError(f"Scene '{locked_scene}' is locked")
        proj["tracks"].setdefault("camera_events", []).append({
            "preset": "punch_zoom",
            "mode": "2d_simulated",
            "start": s0,
            "end": s1,
            "intensity": 0.14,
            "easing": "ease-out",
        })
        proj["tracks"].setdefault("sfx_events", []).append({"time": s0, "asset": "cinematic_hit", "volume": 0.78})
        applied_changes.append(f"Applied energetic punch-zoom and cinematic hit across {s0:.1f}s-{s1:.1f}s.")

    # 6. Camera push-in
    if "push-in" in low or "push in" in low or "camera" in low:
        s0, s1 = window if window else (0.0, min(duration, 4.0))
        locked_scene = _is_time_locked(proj, s0, s1)
        if locked_scene:
            raise ValueError(f"Scene '{locked_scene}' is locked")
        proj["tracks"].setdefault("camera_events", []).append({
            "preset": "push_in",
            "mode": "2d_simulated",
            "start": s0,
            "end": s1,
            "intensity": 0.10,
            "easing": "ease-in-out",
        })
        applied_changes.append(f"Added smooth 2D simulated camera push-in ({s0:.1f}s-{s1:.1f}s).")

    # 7. Cinematic look
    if "cinematic" in low:
        proj["tracks"].setdefault("captions", {})["style"] = "cinematic"
        proj["color_grade"] = "cinematic"
        applied_changes.append("Applied cinematic color grade and cinematic subtitle styling.")

    # 8. Replace sticker with 3D object
    if "replace" in low and ("3d" in low or "sticker" in low):
        target = next((l for l in layers if l.get("type") in ("sticker", "asset", "emoji")), None)
        if target:
            target["type"] = "threejs"
            target["component"] = "RotatingGlobe"
            applied_changes.append(f"Replaced '{target['id']}' with 3D RotatingGlobe while preserving timing and position.")
        else:
            _add_nl_layer({
                "type": "threejs",
                "component": "TechIcon3D",
                "title": "3D AI CORE",
                "start": 1.0,
                "end": min(duration, 3.8),
                "position": {"x": 0.75, "y": 0.28},
                "scale": 0.85,
                "depth": "safe_side_panel",
                "animation": {"entry": "smooth_scale", "exit": "fade_out"},
            })
            applied_changes.append("Added 3D TechIcon3D object.")

    # 9. Keep original voice
    if "original voice" in low or "keep my voice" in low:
        proj.setdefault("export_settings", {})["keep_original_voice"] = True
        for a in proj["tracks"].get("audio", []):
            a["muted"] = False
        applied_changes.append("Locked original voice track active and unmuted.")

    # 10. Signature Hinglish/Tinglish dual-font caption lockups
    sig_map = {
        "script duo": "script_duo",
        "paper tags": "paper_tags",
        "mint pop": "mint_pop",
        "kinetic stack": "kinetic_stack",
        "red signature": "red_signature",
        "center script": "center_script",
        "hand underline": "hand_underline",
        "hand wiggle": "hand_wiggle",
        "lyrical pop": "lyrical_pop",
        "glow caps": "glow_caps",
        "italic glow": "italic_glow",
        "ekdam": "ekdam",
        "zyada": "zyada",
        "ink flow": "ink_flow",
        "magazine": "magazine",
        "script lessons": "script_lessons",
    }
    for kw, style_id in sig_map.items():
        if kw in low:
            proj["tracks"].setdefault("captions", {})["style"] = style_id
            applied_changes.append(f"Applied dual-font signature caption lockup '{style_id}'.")

    # 11. 3D Glossy Emoji Pop triggers
    if "emoji" in low or any(w in low for w in ("mindblown", "rocket", "fire emoji", "money emoji", "3d emoji")):
        t0 = _extract_time_seconds(low, default=min(1.5, max(0.3, duration * 0.2)))
        t1 = min(duration, t0 + 2.5)
        emoji_char = "🚀" if "rocket" in low else ("🔥" if "fire" in low else ("💰" if "money" in low else ("💡" if "idea" in low else "🤯")))
        glow_col = "#38BDF8" if "rocket" in low else ("#F97316" if "fire" in low else ("#10B981" if "money" in low else "#F59E0B"))
        _add_nl_layer({
            "type": "sticker",
            "component": "ThreeDEmoji",
            "emoji": emoji_char,
            "title": f"3D {emoji_char}",
            "start": round(t0, 2),
            "end": round(t1, 2),
            "position": {"x": 0.76, "y": 0.24},
            "scale": 1.0,
            "depth": "safe_side_panel",
            "accent": glow_col,
            "animation": {"entry": "spring", "exit": "fade_out", "easing": "ease-out"},
            "sound": {"asset": "pop", "offset": 0.0},
        })
        proj["tracks"].setdefault("sfx_events", []).append({"time": round(t0, 2), "asset": "pop", "volume": 0.55})
        applied_changes.append(f"Added 3D glossy emoji {emoji_char} ({t0:.2f}s–{t1:.2f}s) with spring pop SFX.")

    # 12. 3D Video Skills triggers (Phone3D, SkillCard3D, ExtrudedText3D, ParticleVortex3D, GridFloor3D)
    if any(k in low for k in ("3d phone", "3d skill", "skill card", "extruded", "vortex", "particle", "grid floor")):
        t0 = _extract_time_seconds(low, default=min(2.4, max(0.5, duration * 0.3)))
        t1 = min(duration, t0 + 3.2)
        if "phone" in low:
            comp, title = "Phone3D", "3D AI STUDIO"
        elif "extruded" in low:
            comp, title = "ExtrudedText3D", "AI EVOLVE"
        elif "vortex" in low or "particle" in low:
            comp, title = "ParticleVortex3D", "3D Particle Vortex"
        elif "grid" in low:
            comp, title = "GridFloor3D", "3D Horizon Grid"
        else:
            comp, title = "SkillCard3D", "AI 3D Skill Card"
        _add_nl_layer({
            "type": "threejs",
            "component": comp,
            "title": title,
            "start": round(t0, 2),
            "end": round(t1, 2),
            "position": {"x": 0.73, "y": 0.28},
            "scale": 0.9,
            "depth": "behind_presenter" if "behind" in low or "venakala" in low else "safe_side_panel",
            "accent": "#8B5CF6",
            "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
            "sound": {"asset": "whoosh", "offset": 0.0},
        })
        applied_changes.append(f"Added 3D skill '{comp}' ({t0:.2f}s–{t1:.2f}s).")

    # 13. Remove pauses proposal note
    if "pause" in low or "silence" in low:
        proj["pending_cut_request"] = {
            "mode": "propose_first",
            "note": "Silence intervals detected; review and confirm before destructive cut.",
        }
        applied_changes.append("Queued silence cut proposal for user review (non-destructive).")

    if not applied_changes:
        proj.setdefault("notes", []).append(text)
        applied_changes.append(f"Recorded instruction '{text}' into project notes.")

    validate_project(proj)
    return {"project": proj, "applied_changes": applied_changes, "instruction": text}
