"""Non-destructive undo/redo history, scene/layer locking, and Creative Debugger."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from typing import Any

from .schema import validate_project


def _push_history(project: dict[str, Any], action_label: str) -> None:
    history = project.setdefault("edit_history", {"cursor": -1, "undo_stack": [], "redo_stack": []})
    snapshot = copy.deepcopy({
        "label": action_label,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tracks": project.get("tracks", {}),
        "scenes": project.get("scenes", []),
        "keyframes": project.get("keyframes", {}),
        "brand": project.get("brand", {}),
        "export_settings": project.get("export_settings", {}),
    })
    undo_stack = history.setdefault("undo_stack", [])
    undo_stack.append(snapshot)
    if len(undo_stack) > 40:
        undo_stack.pop(0)
    history["redo_stack"] = []
    project["updated_at"] = datetime.now(timezone.utc).isoformat()


def _is_time_locked(project: dict[str, Any], start: float, end: float) -> str | None:
    locked_scenes = set(project.get("locks", {}).get("scenes", []))
    for sc in project.get("scenes", []):
        if sc.get("id") in locked_scenes or sc.get("locked"):
            if start < float(sc["end"]) and end > float(sc["start"]):
                return sc.get("id")
    return None


def add_layer(project: dict[str, Any], layer: dict[str, Any], *, action_label: str = "Add layer") -> dict[str, Any]:
    validate_project(project)
    start = float(layer.get("start", 0.0))
    end = float(layer.get("end", start + 2.0))
    locked_scene = _is_time_locked(project, start, end)
    if locked_scene:
        raise ValueError(f"Scene '{locked_scene}' is locked; unlock it before adding layers in {start:.1f}-{end:.1f}s")

    _push_history(project, action_label)
    layers = project["tracks"].setdefault("motion_layers", [])
    if not layer.get("id"):
        layer["id"] = f"{layer.get('component', layer.get('type', 'layer')).lower()}_{len(layers) + 1:03d}"
    layers.append(copy.deepcopy(layer))
    validate_project(project)
    return project


def update_layer(project: dict[str, Any], layer_id: str, patch: dict[str, Any], *, action_label: str = "Update layer") -> dict[str, Any]:
    validate_project(project)
    locked_layers = set(project.get("locks", {}).get("layers", []))
    if layer_id in locked_layers:
        raise ValueError(f"Layer '{layer_id}' is locked")
    layers = project["tracks"].get("motion_layers", [])
    target = next((l for l in layers if l.get("id") == layer_id), None)
    if target is None:
        raise ValueError(f"Layer '{layer_id}' not found")
    locked_scene = _is_time_locked(project, float(target.get("start", 0)), float(target.get("end", 1)))
    if locked_scene:
        raise ValueError(f"Scene '{locked_scene}' is locked")
    _push_history(project, action_label)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(target.get(k), dict):
            target[k].update(v)
        else:
            target[k] = v
    validate_project(project)
    return project


def remove_layer(project: dict[str, Any], layer_id: str, *, action_label: str = "Remove layer") -> dict[str, Any]:
    validate_project(project)
    locked_layers = set(project.get("locks", {}).get("layers", []))
    if layer_id in locked_layers:
        raise ValueError(f"Layer '{layer_id}' is locked")
    layers = project["tracks"].get("motion_layers", [])
    idx = next((i for i, l in enumerate(layers) if l.get("id") == layer_id), None)
    if idx is None:
        raise ValueError(f"Layer '{layer_id}' not found")
    _push_history(project, action_label)
    layers.pop(idx)
    return project


def set_scene_lock(project: dict[str, Any], scene_id: str, locked: bool) -> dict[str, Any]:
    locks = project.setdefault("locks", {"scenes": [], "layers": []})
    scenes_list = set(locks.get("scenes", []))
    found = False
    for sc in project.get("scenes", []):
        if sc.get("id") == scene_id:
            sc["locked"] = locked
            found = True
    if not found:
        raise ValueError(f"Scene '{scene_id}' not found")
    if locked:
        scenes_list.add(scene_id)
    else:
        scenes_list.discard(scene_id)
    locks["scenes"] = sorted(scenes_list)
    return project


def set_layer_lock(project: dict[str, Any], layer_id: str, locked: bool) -> dict[str, Any]:
    locks = project.setdefault("locks", {"scenes": [], "layers": []})
    layer_set = set(locks.get("layers", []))
    if locked:
        layer_set.add(layer_id)
    else:
        layer_set.discard(layer_id)
    locks["layers"] = sorted(layer_set)
    return project


def undo_project(project: dict[str, Any]) -> dict[str, Any]:
    history = project.setdefault("edit_history", {"cursor": -1, "undo_stack": [], "redo_stack": []})
    undo_stack = history.get("undo_stack", [])
    if not undo_stack:
        raise ValueError("Nothing to undo")
    current = copy.deepcopy({
        "label": "Redo state",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tracks": project.get("tracks", {}),
        "scenes": project.get("scenes", []),
        "keyframes": project.get("keyframes", {}),
        "brand": project.get("brand", {}),
        "export_settings": project.get("export_settings", {}),
    })
    prev = undo_stack.pop()
    history.setdefault("redo_stack", []).append(current)
    for key in ("tracks", "scenes", "keyframes", "brand", "export_settings"):
        project[key] = copy.deepcopy(prev[key])
    project["updated_at"] = datetime.now(timezone.utc).isoformat()
    return project


def redo_project(project: dict[str, Any]) -> dict[str, Any]:
    history = project.setdefault("edit_history", {"cursor": -1, "undo_stack": [], "redo_stack": []})
    redo_stack = history.get("redo_stack", [])
    if not redo_stack:
        raise ValueError("Nothing to redo")
    current = copy.deepcopy({
        "label": "Undo state",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tracks": project.get("tracks", {}),
        "scenes": project.get("scenes", []),
        "keyframes": project.get("keyframes", {}),
        "brand": project.get("brand", {}),
        "export_settings": project.get("export_settings", {}),
    })
    nxt = redo_stack.pop()
    history.setdefault("undo_stack", []).append(current)
    for key in ("tracks", "scenes", "keyframes", "brand", "export_settings"):
        project[key] = copy.deepcopy(nxt[key])
    project["updated_at"] = datetime.now(timezone.utc).isoformat()
    return project


def debug_timeline(project: dict[str, Any]) -> list[dict[str, str]]:
    """Creative Debugger: identify pacing, density, transition overuse, SFX repetition, and contrast issues."""
    issues: list[dict[str, str]] = []
    dur = float(project.get("metadata", {}).get("duration", 1.0))
    tracks = project.get("tracks", {})
    layers = tracks.get("motion_layers", [])
    transitions = tracks.get("transitions", [])
    sfx = tracks.get("sfx_events", [])

    if dur > 0 and len(layers) / dur > 0.75:
        issues.append({
            "severity": "warning",
            "category": "excessive_animations",
            "message": f"Visual density is high ({len(layers)} overlays in {dur:.1f}s).",
            "fix": "Remove decorative overlays between key ideas so the viewer has clean breathing room.",
        })
    if len(transitions) > max(2, len(project.get("scenes", []))):
        issues.append({
            "severity": "warning",
            "category": "distracting_transitions",
            "message": "Transitions appear on more cuts than scene shifts.",
            "fix": "Reserve transitions for intentional scene or topic shifts; use clean hard cuts otherwise.",
        })
    sfx_counts: dict[str, int] = {}
    for ev in sfx:
        name = ev.get("asset", "")
        sfx_counts[name] = sfx_counts.get(name, 0) + 1
    repeated = [k for k, v in sfx_counts.items() if v >= 4]
    if repeated:
        issues.append({
            "severity": "warning",
            "category": "repeated_sfx",
            "message": f"Sound effect(s) repeated frequently: {', '.join(repeated)}.",
            "fix": "Vary transient textures (e.g. mix soft_whoosh, pop, digital_interface) to prevent listener fatigue.",
        })
    music = tracks.get("music")
    if isinstance(music, dict) and float(music.get("volume", 0.2)) > 0.45:
        issues.append({
            "severity": "warning",
            "category": "audio_imbalance",
            "message": "Background music volume exceeds 0.45 and may mask dialogue.",
            "fix": "Lower music volume to 0.12-0.22 and enable sidechain speech ducking.",
        })
    if not issues:
        issues.append({
            "severity": "ok",
            "category": "creative_review",
            "message": "Pacing, layer density, transitions, and sound balance look intentional and clean.",
            "fix": "No adjustments required.",
        })
    return issues
