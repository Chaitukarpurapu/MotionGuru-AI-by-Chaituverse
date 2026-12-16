"""Original procedurally generated SFX (28 categories) and FFmpeg audio mixing."""

from __future__ import annotations

from pathlib import Path

from engine.audio import SFX_CATEGORIES, mix_timeline_audio, synthesize_sfx

SFX_KINDS = tuple(SFX_CATEGORIES.keys()) + ("impact", "sweep")


def generate_sfx(kind: str, output: Path, *, duration: float = 0.65, sample_rate: int = 48000):
    synthesize_sfx(kind, Path(output), duration=duration)
    return output


def mix_audio(
    video: Path,
    output: Path,
    *,
    music: Path | None = None,
    sfx: Path | None = None,
    music_volume: float = 0.2,
    sfx_volume: float = 0.6,
):
    if music is None and sfx is None:
        raise ValueError("Provide --music or --sfx")
    if not 0 <= music_volume <= 2 or not 0 <= sfx_volume <= 2:
        raise ValueError("Volumes must be between 0 and 2")
    events = [{"time": 0.0, "asset": str(sfx), "volume": sfx_volume}] if sfx else []
    mix_timeline_audio(
        Path(video),
        Path(output),
        sfx_events=events,
        music_path=Path(music) if music else None,
        music_volume=music_volume,
        sfx_volume=sfx_volume,
    )
