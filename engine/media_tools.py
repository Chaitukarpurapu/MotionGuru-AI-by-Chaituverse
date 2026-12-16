"""Atomic FFmpeg NLE Utility Toolkit: VFR->CFR normalize, CPU proxies, reframe, voice clean, grades, contact sheets."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from engine.analyzer import probe_video_metadata

COLOR_GRADES: dict[str, str] = {
    "clean": "eq=contrast=1.04:saturation=1.05",
    "cinematic": "curves=all='0/0 0.25/0.21 0.75/0.8 1/1',colorbalance=rs=.04:bs=-.04:rh=-.02:bh=.04,eq=contrast=1.07:saturation=1.08",
    "warm": "colorbalance=rs=.06:gs=.01:bs=-.06:rh=.04:bh=-.04,eq=saturation=1.1",
    "cool": "colorbalance=rs=-.05:bs=.07:rh=-.03:bh=.05,eq=saturation=1.05",
    "archival": "hue=s=0.45,curves=all='0/0.04 0.5/0.5 1/0.92',vignette=angle=PI/5",
    "high_contrast": "eq=contrast=1.18:saturation=1.12:gamma=0.96",
}


def normalize_cfr_video(
    source: Path,
    output: Path,
    *,
    fps: int = 30,
    preset: str = "veryfast",
) -> dict[str, Any]:
    """Normalize variable-frame-rate phone footage to constant frame rate (CFR) H.264/AAC."""
    src, dst = Path(source).resolve(), Path(output).resolve()
    if src == dst:
        raise ValueError("Output cannot overwrite source file")
    meta = probe_video_metadata(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-i", str(src),
        "-vf", f"fps={int(fps)}",
        "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", preset, "-crf", "19", "-pix_fmt", "yuv420p",
    ]
    if meta["has_audio"]:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return {"output": str(dst), "fps": fps, "source_fps": meta["fps"]}


def create_proxy_video(
    source: Path,
    output: Path,
    *,
    max_short_side: int = 480,
) -> dict[str, Any]:
    """Generate a lightweight CPU editing proxy for responsive scrubbing on low-spec laptops."""
    src, dst = Path(source).resolve(), Path(output).resolve()
    if src == dst:
        raise ValueError("Proxy cannot overwrite source file")
    meta = probe_video_metadata(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if meta["width"] <= meta["height"]:
        vf = f"scale={max_short_side}:-2:flags=fast_bilinear"
    else:
        vf = f"scale=-2:{max_short_side}:flags=fast_bilinear"
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-i", str(src), "-vf", vf,
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24", "-pix_fmt", "yuv420p",
    ]
    if meta["has_audio"]:
        cmd += ["-c:a", "aac", "-b:a", "96k"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return {"proxy": str(dst), "meta": probe_video_metadata(dst)}


def clean_voice_audio(source: Path, output: Path, *, target_lufs: float = -14.0) -> dict[str, Any]:
    """Apply high-pass rumble removal, gentle FFT denoise, compression, and -14 LUFS loudness."""
    src, dst = Path(source).resolve(), Path(output).resolve()
    if src == dst:
        raise ValueError("Output cannot overwrite source")
    meta = probe_video_metadata(src)
    if not meta["has_audio"]:
        raise ValueError("Source media has no audio stream")
    dst.parent.mkdir(parents=True, exist_ok=True)
    af = f"highpass=f=85,afftdn=nf=-22,acompressor=threshold=-20dB:ratio=3:attack=12:release=140,loudnorm=I={target_lufs}:TP=-2.0:LRA=11,alimiter=limit=0.90,aresample=48000"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(src), "-c:v", "copy", "-af", af,
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst),
        ],
        check=True,
    )
    return {"output": str(dst), "target_lufs": target_lufs}


def reframe_aspect(
    source: Path,
    output: Path,
    *,
    aspect: str = "9:16",
    mode: str = "crop",
    focus_x: float = 0.5,
) -> dict[str, Any]:
    """Convert video aspect ratio (9:16, 16:9, 1:1, 4:5) via center/face-tracked crop or blurred background pad."""
    dims = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
    if aspect not in dims:
        raise ValueError(f"Unsupported aspect '{aspect}'. Use: {', '.join(dims)}")
    tw, th = dims[aspect]
    src, dst = Path(source).resolve(), Path(output).resolve()
    if src == dst:
        raise ValueError("Output cannot overwrite source")
    meta = probe_video_metadata(src)
    dst.parent.mkdir(parents=True, exist_ok=True)

    if mode == "blur_pad":
        vf = (
            f"split=2[bg][fg];"
            f"[bg]scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},boxblur=24:4[bgb];"
            f"[fg]scale={tw}:{th}:force_original_aspect_ratio=decrease[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2"
        )
    else:
        fx = max(0.0, min(1.0, float(focus_x)))
        vf = f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}:(iw-{tw})*{fx:.3f}:(ih-{th})/2"

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-i", str(src), "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
    ]
    if meta["has_audio"]:
        cmd += ["-c:a", "copy"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return {"output": str(dst), "aspect": aspect, "width": tw, "height": th, "mode": mode}


def apply_color_grade(source: Path, output: Path, *, grade: str = "cinematic") -> dict[str, Any]:
    """Apply curated FFmpeg color grading curve without altering audio."""
    if grade not in COLOR_GRADES:
        raise ValueError(f"Unknown grade '{grade}'. Choices: {', '.join(COLOR_GRADES)}")
    src, dst = Path(source).resolve(), Path(output).resolve()
    if src == dst:
        raise ValueError("Output cannot overwrite source")
    meta = probe_video_metadata(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-i", str(src), "-vf", COLOR_GRADES[grade],
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
    ]
    if meta["has_audio"]:
        cmd += ["-c:a", "copy"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return {"output": str(dst), "grade": grade}


def generate_contact_sheet(source: Path, output_png: Path, *, cols: int = 4, rows: int = 3) -> dict[str, Any]:
    """Generate a visual frame-inspection contact sheet grid for QA review."""
    src, dst = Path(source).resolve(), Path(output_png).resolve()
    meta = probe_video_metadata(src)
    total = max(1, cols * rows)
    interval_fps = max(0.1, total / max(0.5, meta["duration"]))
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(src),
            "-vf", f"fps={interval_fps:.4f},scale=320:-2,tile={cols}x{rows}",
            "-frames:v", "1", str(dst),
        ],
        check=True,
    )
    return {"contact_sheet": str(dst), "grid": f"{cols}x{rows}"}
