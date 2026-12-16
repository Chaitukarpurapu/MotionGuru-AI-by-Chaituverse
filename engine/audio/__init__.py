"""Intelligent Sound Vault: 28 SFX categories, local/Drive folder discovery, duplicate & loudness checks, FFmpeg mixer."""

from __future__ import annotations

import hashlib
import math
import os
import wave
from pathlib import Path
from typing import Any

import numpy as np

from .sound_vault import (
    SFX_CATEGORIES,
    SR,
    synthesize_sfx,
    scan_sound_folder,
    compute_audio_waveform,
)
from .mixer import mix_timeline_audio
from .pack_importer import build_pack_index, extract_sfx_zip, load_pack_index, resolve_sfx_source, search_pro_sfx

__all__ = [
    "SFX_CATEGORIES",
    "SR",
    "synthesize_sfx",
    "scan_sound_folder",
    "compute_audio_waveform",
    "mix_timeline_audio",
    "extract_sfx_zip",
    "build_pack_index",
    "load_pack_index",
    "search_pro_sfx",
    "resolve_sfx_source",
]
