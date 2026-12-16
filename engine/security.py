"""Security, path validation, hardware diagnostics, and safe subprocess utilities."""

from __future__ import annotations

import importlib
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable

ALLOWED_MEDIA_EXTENSIONS = {
    ".mp4", ".mov", ".webm", ".mkv", ".avi",
    ".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac",
    ".png", ".jpg", ".jpeg", ".webp", ".svg",
    ".srt", ".vtt", ".ass", ".json", ".glb", ".gltf",
}

MAX_UPLOAD_BYTES = int(os.environ.get("MOTIONGURU_MAX_UPLOAD_MB", "512")) * 1024 * 1024


def safe_resolve_path(user_path: str | Path, base_dir: Path | None = None) -> Path:
    """Resolve a path and prevent null-byte injection or escaping an authorized base directory."""
    raw = str(user_path)
    if "\x00" in raw:
        raise ValueError("Invalid null byte in path")
    candidate = Path(raw).resolve()
    if base_dir is not None:
        root = base_dir.resolve()
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"Path '{candidate}' escapes allowed workspace '{root}'") from exc
    return candidate


def validate_upload_filename(filename: str, allowed_exts: Iterable[str] = ALLOWED_MEDIA_EXTENSIONS) -> str:
    """Sanitize an uploaded filename and verify its extension is allowed."""
    if not filename or "\x00" in filename:
        raise ValueError("Invalid upload filename")
    clean = Path(filename).name.strip()
    if not clean or clean in (".", ".."):
        raise ValueError("Invalid upload filename")
    ext = Path(clean).suffix.lower()
    allowed = {e.lower() for e in allowed_exts}
    if ext not in allowed:
        raise ValueError(f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(allowed))}")
    return clean


def run_ffmpeg_cmd(args: list[str], *, cwd: Path | None = None, timeout: int = 300) -> subprocess.CompletedProcess:
    """Execute FFmpeg/FFprobe safely with shell=False and explicit argument list."""
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True,
    )


def _probe_module(mod_name: str, attr: str = "__version__") -> dict:
    try:
        mod = importlib.import_module(mod_name)
        return {"available": True, "version": str(getattr(mod, attr, "installed"))}
    except Exception:
        return {"available": False, "version": None}


def check_hardware_profile() -> dict:
    """Inspect local CPU, RAM, FFmpeg filters, GPU availability, and optional AI extras honestly."""
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    ffmpeg_filters = ""
    encoders = ""
    if ffmpeg_path:
        try:
            ffmpeg_filters = subprocess.run([ffmpeg_path, "-hide_banner", "-filters"], capture_output=True, text=True, timeout=15).stdout
            encoders = subprocess.run([ffmpeg_path, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=15).stdout
        except Exception:
            pass

    nvenc = "h264_nvenc" in encoders
    qsv = "h264_qsv" in encoders
    amf = "h264_amf" in encoders
    has_libass = " ass " in ffmpeg_filters
    has_blackdetect = " blackdetect " in ffmpeg_filters
    has_freezedetect = " freezedetect " in ffmpeg_filters

    ram_gb: float | None = None
    try:
        import ctypes
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        if platform.system() == "Windows":
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                ram_gb = round(stat.ullTotalPhys / (1024 ** 3), 2)
    except Exception:
        pass

    recommended_mode = "gpu_accelerated" if nvenc else ("balanced" if (os.cpu_count() or 2) >= 8 else "low_spec")

    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "python": sys.version.split()[0],
        "cpu_cores": os.cpu_count() or 1,
        "ram_gb": ram_gb,
        "gpu_nvenc": nvenc,
        "gpu_qsv": qsv,
        "gpu_amf": amf,
        "recommended_performance_mode": recommended_mode,
        "tools": {
            "ffmpeg": bool(ffmpeg_path),
            "ffprobe": bool(ffprobe_path),
            "libass": has_libass,
            "blackdetect": has_blackdetect,
            "freezedetect": has_freezedetect,
        },
        "python_modules": {
            "pillow": _probe_module("PIL"),
            "numpy": _probe_module("numpy"),
            "fastapi": _probe_module("fastapi"),
            "opencv": _probe_module("cv2"),
            "scenedetect": _probe_module("scenedetect"),
            "faster_whisper": _probe_module("faster_whisper"),
            "mediapipe": _probe_module("mediapipe"),
            "onnxruntime": _probe_module("onnxruntime"),
            "mcp": _probe_module("mcp"),
        },
    }
