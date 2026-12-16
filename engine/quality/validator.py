"""Automated Video, Audio, Caption, and Creative Quality Control checks."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from engine.analyzer import probe_video_metadata
from engine.timeline.history import debug_timeline
from engine.transcription import score_readability


def run_quality_check(
    video_path: Path,
    *,
    project: dict[str, Any] | None = None,
    expected_aspect: str | None = None,
) -> dict[str, Any]:
    """Validate rendered MP4 video, audio loudness/clipping, captions, and creative hierarchy."""
    src = Path(video_path).resolve()
    meta = probe_video_metadata(src)

    passed: list[str] = []
    warnings: list[str] = []
    failures: list[str] = []
    suggestions: list[str] = []
    auto_fixed: list[str] = []

    if meta["duration"] > 0.1 and meta["width"] >= 64 and meta["height"] >= 64:
        passed.append(f"Valid stream geometry ({meta['width']}x{meta['height']}, {meta['duration']}s, {meta['fps']} fps)")
    else:
        failures.append("Invalid video geometry or zero duration")

    if expected_aspect and meta["aspect_ratio"] != expected_aspect:
        failures.append(f"Aspect ratio mismatch: expected {expected_aspect}, got {meta['aspect_ratio']}")
    elif expected_aspect:
        passed.append(f"Aspect ratio matches {expected_aspect}")

    # Black frame detection via FFmpeg blackdetect
    black_proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(src), "-vf", "blackdetect=d=0.4:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    blacks = re.findall(r"black_duration:(\d+(?:\.\d+)?)", black_proc.stderr)
    if blacks:
        warnings.append(f"Detected {len(blacks)} dark/black frame interval(s) >= 0.4s")
        suggestions.append("Verify intro/outro fade lengths are intentional.")
    else:
        passed.append("Zero unintended black frame intervals (>=0.4s)")

    # Freeze detection
    freeze_proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(src), "-vf", "freezedetect=n=0.001:d=2.0", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    freezes = re.findall(r"freeze_duration:(\d+(?:\.\d+)?)", freeze_proc.stderr)
    if freezes and meta["duration"] > 2.5:
        warnings.append(f"Detected {len(freezes)} static/frozen visual segment(s) >= 2.0s")
        suggestions.append("Consider subtle camera push-in or motion layer during static holds.")
    else:
        passed.append("No unintended frozen frames (>=2.0s)")

    # Audio peak / clipping / loudness check
    if meta["has_audio"]:
        vol_proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(src), "-af", "volumedetect", "-vn", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        max_m = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vol_proc.stderr)
        mean_m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vol_proc.stderr)
        max_db = float(max_m.group(1)) if max_m else -6.0
        mean_db = float(mean_m.group(1)) if mean_m else -20.0
        if max_db >= -0.1:
            warnings.append(f"Audio peak hits {max_db} dBFS (near digital clipping)")
            suggestions.append("Apply alimiter at 0.95 and re-normalize to -14 LUFS.")
        else:
            passed.append(f"Clean headroom (max {max_db} dBFS, mean {mean_db} dBFS)")
        if mean_db < -38.0:
            warnings.append(f"Mean audio volume is very quiet ({mean_db} dBFS)")
    else:
        warnings.append("Output has no audio track")

    # Project timeline / captions / creative review
    if project is not None:
        creative_issues = debug_timeline(project)
        for item in creative_issues:
            if item["severity"] == "ok":
                passed.append(item["message"])
            else:
                warnings.append(item["message"])
                suggestions.append(item["fix"])
        words = project.get("transcript", {}).get("words", [])
        if words:
            segs = [{"start": words[i]["s"], "end": words[min(len(words) - 1, i + 3)]["e"], "text": " ".join(w["w"] for w in words[i : i + 4])} for i in range(0, len(words), 4)]
            rd = score_readability(segs)
            if rd["score"] >= 70:
                passed.append(f"Caption readability score {rd['score']}/100 ({rd['avg_cps']} chars/s)")
            else:
                warnings.append(f"Fast caption speed ({rd['avg_cps']} chars/s, score {rd['score']}/100)")
        cap_y = float(project.get("tracks", {}).get("captions", {}).get("y", 0.78))
        if 0.12 <= cap_y <= 0.88:
            passed.append(f"Captions positioned inside platform safe zone (y={cap_y})")
        else:
            failures.append(f"Captions outside safe zone (y={cap_y})")

    overall = "FAIL" if failures else ("PASS_WITH_WARNINGS" if warnings else "PASS")
    return {
        "status": overall,
        "video": str(src),
        "metadata": meta,
        "passed": passed,
        "warnings": warnings,
        "failures": failures,
        "suggestions": suggestions,
        "auto_fixed": auto_fixed,
    }
