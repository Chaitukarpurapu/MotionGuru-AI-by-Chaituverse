"""Intelligent Video, Visual, Audio, and Semantic Analysis Engine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .video import analyze_video_visuals, probe_video_metadata
from .audio import analyze_audio_stream
from .semantic import analyze_transcript_semantics


def analyze_media_bundle(
    source_path: Path,
    *,
    output_dir: Path | None = None,
    transcript_words: list[dict[str, Any]] | None = None,
    language: str | None = None,
    try_whisper: bool = False,
) -> dict[str, Any]:
    """Run complete video, visual, audio, and semantic analysis and optionally save analysis/*.json."""
    src = Path(source_path).resolve()
    video_meta = probe_video_metadata(src)
    visual = analyze_video_visuals(src, video_meta)
    audio = analyze_audio_stream(
        src,
        video_meta,
        words=transcript_words,
        language=language,
        try_whisper=try_whisper,
    )
    semantics = analyze_transcript_semantics(
        audio["transcript"]["words"],
        duration=video_meta["duration"],
        visual=visual,
    )

    bundle = {
        "video": video_meta,
        "scenes": visual["scenes"],
        "speaker_tracking": visual["speaker_tracking"],
        "visual_summary": visual["summary"],
        "audio": audio["audio_metrics"],
        "transcript": audio["transcript"],
        "semantic": semantics,
        "creative_direction": semantics["creative_opportunities"],
    }

    if output_dir is not None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        files = {
            "video.json": {**video_meta, **visual["summary"]},
            "audio.json": audio["audio_metrics"],
            "transcript.json": audio["transcript"],
            "scenes.json": visual["scenes"],
            "speaker-tracking.json": visual["speaker_tracking"],
            "creative-direction.json": semantics,
        }
        for fname, payload in files.items():
            (out / fname).write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return bundle


__all__ = [
    "analyze_media_bundle",
    "probe_video_metadata",
    "analyze_video_visuals",
    "analyze_audio_stream",
    "analyze_transcript_semantics",
]
