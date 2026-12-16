"""Procedural 48kHz WAV Sound Vault (28 categories) + local/Drive folder index & duplicate detection."""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import wave
from pathlib import Path
from typing import Any

import numpy as np

SR = 48000
AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac", ".wma"}

SFX_CATEGORIES: dict[str, dict[str, Any]] = {
    "whoosh": {"group": "Transition", "duration": 0.55, "desc": "Airy directional sweep"},
    "reverse_whoosh": {"group": "Transition", "duration": 0.65, "desc": "Inward suction transition sweep"},
    "bass_impact": {"group": "Impact", "duration": 0.90, "desc": "Deep low-end punch impact"},
    "cinematic_hit": {"group": "Impact", "duration": 1.10, "desc": "Sub + sharp transient trailer hit"},
    "sub_drop": {"group": "Impact", "duration": 1.30, "desc": "Pitch-diving 808 sub drop"},
    "pop": {"group": "UI", "duration": 0.14, "desc": "Crisp organic UI bubble pop"},
    "click": {"group": "UI", "duration": 0.08, "desc": "Clean tactile micro click"},
    "notification": {"group": "UI", "duration": 0.35, "desc": "Two-tone harmonic interface chime"},
    "keyboard": {"group": "UI", "duration": 0.22, "desc": "Rapid mechanical keystroke burst"},
    "mouse": {"group": "UI", "duration": 0.09, "desc": "Double-transient mouse snap"},
    "camera_shutter": {"group": "Foley", "duration": 0.18, "desc": "Mechanical shutter snap + curtain"},
    "paper_movement": {"group": "Foley", "duration": 0.45, "desc": "Filtered rustle for editorial cards"},
    "glitch": {"group": "Digital", "duration": 0.30, "desc": "Quantized digital buffer stutter"},
    "digital_interface": {"group": "Digital", "duration": 0.40, "desc": "Futuristic HUD lock-on blip"},
    "scifi": {"group": "Digital", "duration": 0.75, "desc": "Modulated sci-fi holographic shimmer"},
    "transition": {"group": "Transition", "duration": 0.60, "desc": "Dual-band kinetic scene bridge"},
    "mechanical": {"group": "Foley", "duration": 0.38, "desc": "Precision servo/ratchet lock"},
    "money": {"group": "Accent", "duration": 0.50, "desc": "Crisp metallic coin/chime cascade"},
    "comedy": {"group": "Accent", "duration": 0.30, "desc": "Playful upward pitch boing"},
    "suspense": {"group": "Atmosphere", "duration": 1.60, "desc": "Dark low-mid tension swell"},
    "emotional": {"group": "Atmosphere", "duration": 1.50, "desc": "Warm harmonic pad swell"},
    "nature": {"group": "Atmosphere", "duration": 1.50, "desc": "Soft filtered wind breeze"},
    "crowd": {"group": "Atmosphere", "duration": 1.20, "desc": "Distant filtered room murmur"},
    "footsteps": {"group": "Foley", "duration": 0.80, "desc": "Double rhythmic thud transient"},
    "ambient": {"group": "Atmosphere", "duration": 2.00, "desc": "Subtle studio room air tone"},
    "riser": {"group": "Build", "duration": 1.40, "desc": "Accelerating pitch + noise build"},
    "downlifter": {"group": "Build", "duration": 1.20, "desc": "Descending release tail"},
    "logo_reveal": {"group": "Brand", "duration": 1.00, "desc": "Sparkling harmonic chord + sub anchor"},
}

# Phase 1 backward-compatible aliases
ALIASES = {
    "impact": "cinematic_hit",
    "sweep": "transition",
    "soft_whoosh": "whoosh",
}


def _env(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-t / max(decay, 1e-4))


def _studio_polish(y: np.ndarray, *, drive: float = 1.45, room_mix: float = 0.22) -> np.ndarray:
    """Apply soft harmonic saturation and multi-tap studio room diffusion."""
    sat = np.tanh(y * drive) / math.tanh(max(drive, 0.1))
    if room_mix <= 0.0 or y.size < 64:
        return sat
    wet = np.zeros_like(sat)
    for delay_ms, gain in ((11.3, 0.42), (19.7, 0.31), (31.1, 0.22), (47.3, 0.15), (67.9, 0.10)):
        d = int(SR * delay_ms / 1000.0)
        if d < sat.size:
            wet[d:] += sat[:-d] * gain
    out = sat * (1.0 - room_mix * 0.35) + wet * room_mix
    peak = float(np.max(np.abs(out))) + 1e-9
    return out * min(1.0, 0.94 / peak)


def _band_sweep(dur: float, f0: float, f1: float, rng: np.random.Generator) -> np.ndarray:
    n = max(int(dur * SR), 128)
    win_n, hop = 1024, 256
    noise = np.concatenate([rng.standard_normal(n), np.zeros(win_n)])
    win = np.hanning(win_n)
    freqs = np.fft.rfftfreq(win_n, 1.0 / SR)
    out = np.zeros_like(noise)
    frames = max(1, 1 + (len(noise) - win_n) // hop)
    for i in range(frames):
        u = min(1.0, (i * hop) / max(1, n))
        fc = f0 * ((f1 / max(1.0, f0)) ** u)
        mask = np.exp(-0.5 * (np.log2((freqs + 1.0) / max(1.0, fc)) / 0.55) ** 2)
        seg = noise[i * hop : i * hop + win_n] * win
        out[i * hop : i * hop + win_n] += np.fft.irfft(np.fft.rfft(seg) * mask) * win
    y = out[:n]
    return y / (np.max(np.abs(y)) + 1e-9)


def synthesize_sfx(
    kind: str,
    output: Path | None = None,
    *,
    duration: float | None = None,
    stereo: bool = False,
) -> np.ndarray:
    """Synthesize deterministic layered 48kHz WAV audio for any of the 28 SFX categories."""
    resolved = ALIASES.get(kind, kind)
    if resolved not in SFX_CATEGORIES:
        raise ValueError(f"Unknown SFX kind: {kind}")
    dur = float(duration if duration is not None else SFX_CATEGORIES[resolved]["duration"])
    if not 0.05 <= dur <= 10.0:
        raise ValueError("SFX duration must be between 0.05 and 10 seconds")

    rng = np.random.default_rng(abs(hash(resolved)) % 100000)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / max(dur, 1e-6)

    if resolved in ("whoosh", "transition"):
        low_air = _band_sweep(dur, 90, 320, rng) * (np.sin(np.pi * u) ** 1.1) * 0.52
        silk_air = _band_sweep(dur, 420, 6800, rng) * (np.sin(np.pi * u) ** 1.5) * 0.68
        transient = _band_sweep(dur, 3200, 750, rng) * np.exp(-((u - 0.42) ** 2) / 0.015) * 0.35
        y = _studio_polish(low_air + silk_air + transient, drive=1.5, room_mix=0.28) * 0.85
    elif resolved == "reverse_whoosh":
        suction = (1.0 - np.cos(u * math.pi * 0.5)) ** 2.4
        gate = np.minimum(1.0, (1.0 - u) * 28.0)
        y = _studio_polish((_band_sweep(dur, 140, 7200, rng) * 0.75 + _band_sweep(dur, 70, 260, rng) * 0.45) * suction * gate, drive=1.4, room_mix=0.18) * 0.86
    elif resolved in ("bass_impact", "cinematic_hit"):
        crack = rng.standard_normal(n) * _env(n, 0.0005, 0.008) * 0.55
        sub = np.sin(2 * math.pi * np.cumsum(36 + 108 * np.exp(-t / 0.055)) / SR) * _env(n, 0.002, 0.34)
        snap = _band_sweep(dur, 5200, 320, rng) * _env(n, 0.001, 0.06)
        y = _studio_polish(crack * 0.45 + sub * 0.90 + snap * 0.45, drive=1.9, room_mix=0.35) * 0.92
    elif resolved == "sub_drop":
        fund = np.sin(2 * math.pi * np.cumsum(96 * np.exp(-t / 0.42) + 27) / SR)
        harm = 0.25 * np.sin(4 * math.pi * np.cumsum(96 * np.exp(-t / 0.42) + 27) / SR)
        click = rng.standard_normal(n) * _env(n, 0.0005, 0.006) * 0.22
        y = _studio_polish((fund + harm) * _env(n, 0.003, 0.58) + click, drive=1.8, room_mix=0.22) * 0.90
    elif resolved == "pop":
        body = np.sin(2 * math.pi * np.cumsum(240 + 820 * np.exp(-t / 0.014)) / SR) * _env(n, 0.001, 0.032)
        air = rng.standard_normal(n) * _env(n, 0.0005, 0.007) * 0.28
        y = _studio_polish(body * 0.78 + air, drive=1.3, room_mix=0.16) * 0.78
    elif resolved in ("click", "mouse"):
        snap = rng.standard_normal(n) * _env(n, 0.0003, 0.005)
        thock = np.sin(2 * math.pi * np.cumsum(180 + 420 * np.exp(-t / 0.004)) / SR) * _env(n, 0.0005, 0.012)
        y = _studio_polish(snap * 0.65 + thock * 0.55, drive=1.4, room_mix=0.10) * 0.72
    elif resolved in ("notification", "digital_interface", "logo_reveal"):
        f1 = 587.33 if resolved == "notification" else (784.0 if resolved == "digital_interface" else 440.0)
        tone = (
            0.46 * np.sin(2 * math.pi * f1 * t)
            + 0.34 * np.sin(2 * math.pi * (f1 * 1.5) * t) * np.minimum(1.0, t / 0.02)
            + 0.22 * np.sin(2 * math.pi * (f1 * 2.002) * t) * np.exp(-t / 0.14)
        ) * _env(n, 0.005, dur * 0.40)
        sparkle = _band_sweep(dur, 2400, 6200, rng) * _env(n, 0.002, 0.04) * 0.18
        y = _studio_polish(tone + sparkle, drive=1.25, room_mix=0.30) * 0.75
    elif resolved in ("keyboard", "footsteps"):
        y = np.zeros(n)
        hits = 4 if resolved == "keyboard" else 3
        for h in range(hits):
            pos = int((h + 0.15) * (n / (hits + 0.4)))
            ln = min(int(0.055 * SR), n - pos)
            if ln > 0:
                base = 105.0 if resolved == "footsteps" else 1150.0 + h * 90.0
                thud = np.sin(2 * math.pi * base * np.arange(ln) / SR) + 0.45 * rng.standard_normal(ln)
                y[pos : pos + ln] += thud * _env(ln, 0.001, 0.014)
        y = _studio_polish(y, drive=1.4, room_mix=0.18) * 0.75
    elif resolved in ("camera_shutter", "mechanical"):
        part = int(n * 0.32)
        y = np.zeros(n)
        y[:part] = rng.standard_normal(part) * _env(part, 0.0005, 0.012) * 0.75
        y[part:] = (np.sin(2 * math.pi * 460 * np.arange(n - part) / SR) + 0.35 * rng.standard_normal(n - part)) * _env(n - part, 0.0008, 0.025) * 0.58
        y = _studio_polish(y, drive=1.5, room_mix=0.15)
    elif resolved == "paper_movement":
        y = _studio_polish(_band_sweep(dur, 1500, 5200, rng) * np.sin(np.pi * u), drive=1.2, room_mix=0.18) * 0.55
    elif resolved == "glitch":
        stutter = np.sign(np.sin(2 * math.pi * (280 + 680 * np.floor(u * 8)) * t)) * 0.38 + rng.standard_normal(n) * 0.28
        y = _studio_polish((np.round(stutter * 6) / 6) * np.sin(np.pi * u), drive=1.8, room_mix=0.14) * 0.65
    elif resolved == "money":
        bell = np.sin(2 * math.pi * 2093 * t) + 0.65 * np.sin(2 * math.pi * 2637 * t) + 0.35 * np.sin(2 * math.pi * 4186 * t)
        y = _studio_polish(bell * _env(n, 0.001, 0.16), drive=1.2, room_mix=0.28) * 0.62
    elif resolved == "comedy":
        y = _studio_polish(np.sin(2 * math.pi * np.cumsum(220 + 540 * u) / SR) * np.sin(np.pi * u), drive=1.3, room_mix=0.15) * 0.68
    elif resolved == "riser":
        sweep = _band_sweep(dur, 180, 8200, rng) * 0.65 + np.sin(2 * math.pi * np.cumsum(95 * (7 ** u)) / SR) * 0.40
        y = _studio_polish(sweep * (u ** 1.8) * np.minimum(1.0, (1.0 - u) * 32.0), drive=1.5, room_mix=0.30) * 0.85
    elif resolved == "downlifter":
        sweep = _band_sweep(dur, 6500, 110, rng) * 0.65 + np.sin(2 * math.pi * np.cumsum(520 * (0.18 ** u)) / SR) * 0.42
        y = _studio_polish(sweep * ((1 - u) ** 1.35), drive=1.4, room_mix=0.28) * 0.80
    else:  # scifi, suspense, emotional, nature, crowd, ambient
        base_f = 130.0 if resolved in ("suspense", "ambient") else 293.66
        y = _studio_polish(
            (0.42 * np.sin(2 * math.pi * base_f * t) + 0.34 * np.sin(2 * math.pi * (base_f * 1.5) * t) + 0.32 * _band_sweep(dur, 280, 1800, rng)) * np.sin(np.pi * u),
            drive=1.3,
            room_mix=0.32,
        ) * 0.55

    y = np.clip(y.astype(np.float32), -0.95, 0.95)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        if stereo:
            haas = max(1, int(0.008 * SR))
            right = np.roll(y, haas)
            right[:haas] *= 0.2
            interleaved = np.column_stack((y, right)).reshape(-1)
            pcm16 = (interleaved * 32767.0).astype(np.int16)
            ch = 2
        else:
            pcm16 = (y * 32767.0).astype(np.int16)
            ch = 1
        with wave.open(str(output), "wb") as wf:
            wf.setnchannels(ch)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm16.tobytes())
    return y


def compute_audio_waveform(path: Path, *, bins: int = 48) -> dict[str, Any]:
    """Extract normalized waveform peaks, duration, and RMS loudness from any audio file."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    )
    pcm = np.frombuffer(proc.stdout, dtype=np.float32)
    if pcm.size == 0:
        return {"duration": 0.0, "rms_db": -90.0, "peaks": [0.0] * bins}
    dur = round(pcm.size / 16000.0, 3)
    rms = float(np.sqrt(np.mean(pcm.astype(np.float64) ** 2)))
    rms_db = round(20.0 * math.log10(max(rms, 1e-9)), 2)
    step = max(1, pcm.size // bins)
    peaks = [round(float(np.max(np.abs(pcm[i * step : min(pcm.size, (i + 1) * step)]))), 3) for i in range(bins)]
    return {"duration": dur, "rms_db": rms_db, "peaks": peaks}


def scan_sound_folder(folder: Path) -> dict[str, Any]:
    """Recursively index local sound library with duplicate detection, tags, duration, and loudness."""
    root = Path(folder).resolve()
    if not root.is_dir():
        return {"folder": str(root), "exists": False, "items": [], "duplicates": []}
    seen_hashes: dict[str, str] = {}
    items: list[dict[str, Any]] = []
    duplicates: list[dict[str, str]] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in AUDIO_EXTENSIONS:
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        if sha in seen_hashes:
            duplicates.append({"duplicate": str(p), "original": seen_hashes[sha], "hash": sha})
        else:
            seen_hashes[sha] = str(p)
        category_guess = p.parent.name if p.parent != root else "uncategorized"
        try:
            wf = compute_audio_waveform(p, bins=24)
        except Exception:
            wf = {"duration": 0.0, "rms_db": -90.0, "peaks": []}
        items.append({
            "name": p.stem,
            "path": str(p),
            "category": category_guess.lower(),
            "hash": sha,
            "duration": wf["duration"],
            "rms_db": wf["rms_db"],
            "peaks": wf["peaks"],
            "tags": [w.lower() for w in p.stem.replace("-", "_").split("_") if w],
        })
    return {"folder": str(root), "exists": True, "count": len(items), "items": items, "duplicates": duplicates}
