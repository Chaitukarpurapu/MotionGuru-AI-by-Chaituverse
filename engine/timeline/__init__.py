"""Versioned, non-destructive multitrack timeline schema, keyframes, locks, and undo/redo history."""

from .schema import (
    SCHEMA_VERSION,
    create_project,
    validate_project,
    time_to_frame,
    frame_to_time,
    damped_spring,
    ease_value,
    evaluate_layer_state,
)
from .history import (
    add_layer,
    update_layer,
    remove_layer,
    set_scene_lock,
    set_layer_lock,
    undo_project,
    redo_project,
    debug_timeline,
)

__all__ = [
    "SCHEMA_VERSION",
    "create_project",
    "validate_project",
    "time_to_frame",
    "frame_to_time",
    "damped_spring",
    "ease_value",
    "evaluate_layer_state",
    "add_layer",
    "update_layer",
    "remove_layer",
    "set_scene_lock",
    "set_layer_lock",
    "undo_project",
    "redo_project",
    "debug_timeline",
]
