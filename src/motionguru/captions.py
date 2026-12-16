"""SRT, VTT, JSON, and 30 stylized ASS captions; optional offline faster-whisper transcription."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from shutil import copyfile

from engine.transcription.subtitles import (
    CAPTION_STYLES,
    ass_from_segments as _engine_ass,
    json_from_segments,
    parse_srt,
    parse_vtt,
    srt_from_segments,
    stamp as _engine_stamp,
    vtt_from_segments,
)

STYLES = {
    name: (
        cfg["font"],
        cfg["size"],
        "&H00FFFFFF",
        "&H00000000",
        cfg.get("border", 2),
    )
    for name, cfg in CAPTION_STYLES.items()
}


def stamp(seconds: float, ass: bool = False) -> str:
    return _engine_stamp(seconds, "ass" if ass else "srt")


def ass_from_segments(segments: list[dict], *, style: str = "editorial", width: int = 1080, height: int = 1920) -> str:
    return _engine_ass(segments, style=style, width=width, height=height)


def transcribe(media_path: Path, *, model_name: str = "small", language: str | None = None) -> list[dict]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Install transcription extras: pip install -e '.[transcribe]'") from exc
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(media_path), language=language, word_timestamps=True, vad_filter=True)
    words = []
    for segment in segments:
        if segment.words:
            for word in segment.words:
                if word.end > word.start and word.word.strip():
                    words.append({"start": word.start, "end": word.end, "text": word.word.strip()})
        elif segment.end > segment.start:
            words.append({"start": segment.start, "end": segment.end, "text": segment.text.strip()})
    return words


def burn_ass(video: Path, captions: Path, output: Path):
    """Use a short temporary ASS filename to avoid Windows FFmpeg filter path parsing."""
    from .media import probe, require_tools
    require_tools()
    if video.resolve() == output.resolve():
        raise ValueError("Cannot overwrite the original video")
    if not captions.is_file():
        raise FileNotFoundError(captions)
    meta = probe(video)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="motionguru-captions-") as folder:
        copyfile(captions, Path(folder) / "captions.ass")
        cmd = [
            "ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", str(video.resolve()),
            "-vf", "ass=captions.ass", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        ]
        if meta["has_audio"]:
            cmd += ["-c:a", "aac", "-b:a", "192k"]
        else:
            cmd += ["-an"]
        cmd += ["-movflags", "+faststart", str(output.resolve())]
        subprocess.run(cmd, cwd=folder, check=True)


__all__ = [
    "STYLES",
    "CAPTION_STYLES",
    "stamp",
    "parse_srt",
    "parse_vtt",
    "srt_from_segments",
    "vtt_from_segments",
    "ass_from_segments",
    "json_from_segments",
    "transcribe",
    "burn_ass",
]
