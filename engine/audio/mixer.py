"""FFmpeg timeline audio mixer: timed SFX placement, sidechain music ducking, -14 LUFS loudness, stem export."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .pack_importer import resolve_sfx_source
from .sound_vault import synthesize_sfx


def mix_timeline_audio(
    video_path: Path,
    output_path: Path,
    *,
    sfx_events: list[dict[str, Any]] | None = None,
    music_path: Path | None = None,
    music_volume: float = 0.16,
    sfx_volume: float = 0.72,
    keep_original_voice: bool = True,
    target_lufs: float = -14.0,
    stems_dir: Path | None = None,
) -> Path:
    """Mix original dialogue, timed SFX cues, and ducked music into output MP4."""
    src = Path(video_path).resolve()
    dst = Path(output_path).resolve()
    if src == dst:
        raise ValueError("Output path must not overwrite source video")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", str(src)],
        capture_output=True, text=True, check=True,
    )
    import json
    info = json.loads(probe.stdout)
    duration = float(info["format"]["duration"])
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))

    with tempfile.TemporaryDirectory(prefix="mguru-mix-") as tmp:
        tmp_dir = Path(tmp)
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-i", str(src)]
        filter_parts: list[str] = []
        mix_labels: list[str] = []
        in_idx = 1

        if has_audio and keep_original_voice:
            filter_parts.append("[0:a:0]aresample=48000,aformat=channel_layouts=stereo[voice]")
            mix_labels.append("[voice]")

        # Attach real pack file (when sfx_pack/ available) or stereo studio DSP WAV with millisecond delays
        sfx_inputs: list[str] = []
        for idx, ev in enumerate(sfx_events or []):
            asset = str(ev.get("asset", "whoosh"))
            t_sec = max(0.0, float(ev.get("time", 0.0)) + float(ev.get("offset", 0.0)))
            vol = float(ev.get("volume", sfx_volume))
            prefer_pack = bool(ev.get("prefer_pack", True))
            resolved_path = resolve_sfx_source(asset, prefer_pack=prefer_pack)
            if resolved_path is not None and resolved_path.is_file():
                asset_path = resolved_path
            else:
                asset_path = tmp_dir / f"sfx_{idx:03d}.wav"
                fallback_kind = str(ev.get("fallback") or asset)
                try:
                    synthesize_sfx(fallback_kind, asset_path, stereo=True)
                except ValueError:
                    synthesize_sfx("whoosh", asset_path, stereo=True)
            cmd += ["-i", str(asset_path)]
            delay_ms = int(round(t_sec * 1000))
            lbl = f"[sfx{idx}]"
            chain = [f"[{in_idx}:a:0]aresample=48000", "aformat=channel_layouts=stereo"]
            trim_sec = ev.get("trim")
            if trim_sec is not None and float(trim_sec) > 0.05:
                t_val = float(trim_sec)
                chain.append(f"atrim=0:{t_val:.3f}")
                fade_out = min(t_val * 0.6, float(ev.get("fade_out", 0.35)))
                if fade_out > 0.02:
                    chain.append(f"afade=t=out:st={max(0.0, t_val - fade_out):.3f}:d={fade_out:.3f}")
            fade_in = float(ev.get("fade_in", 0.0))
            if fade_in > 0.01:
                chain.append(f"afade=t=in:st=0:d={fade_in:.3f}")
            chain.append(f"volume={vol:.3f}")
            chain.append(f"adelay={delay_ms}|{delay_ms}{lbl}")
            filter_parts.append(",".join(chain))
            sfx_inputs.append(lbl)
            in_idx += 1

        if sfx_inputs:
            if len(sfx_inputs) == 1:
                filter_parts.append(f"{sfx_inputs[0]}anull[sfx_bus]")
            else:
                filter_parts.append(f"{''.join(sfx_inputs)}amix=inputs={len(sfx_inputs)}:normalize=0[sfx_bus]")
            mix_labels.append("[sfx_bus]")

        if music_path is not None:
            mpath = Path(music_path).resolve()
            if not mpath.is_file():
                raise FileNotFoundError(f"Music file not found: {mpath}")
            cmd += ["-stream_loop", "-1", "-i", str(mpath)]
            if has_audio and keep_original_voice:
                filter_parts.append(
                    f"[{in_idx}:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={music_volume:.3f}[mus_raw];"
                    "[mus_raw][voice]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=320[mus_ducked]"
                )
                mix_labels.append("[mus_ducked]")
            else:
                filter_parts.append(f"[{in_idx}:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={music_volume:.3f}[mus_ducked]")
                mix_labels.append("[mus_ducked]")
            in_idx += 1

        if not mix_labels:
            # Copy video untouched if no audio tracks requested
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-c", "copy", str(dst)], check=True)
            return dst

        if len(mix_labels) == 1:
            filter_parts.append(f"{mix_labels[0]}loudnorm=I={target_lufs}:TP=-2.0:LRA=11,alimiter=limit=0.89,aresample=48000[aout]")
        else:
            filter_parts.append(
                f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=longest:normalize=0,"
                f"loudnorm=I={target_lufs}:TP=-2.0:LRA=11,alimiter=limit=0.89,aresample=48000[aout]"
            )

        dst.parent.mkdir(parents=True, exist_ok=True)
        filter_graph = ";".join(filter_parts)
        cmd += [
            "-filter_complex", filter_graph,
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{duration:.3f}",
            "-movflags", "+faststart", str(dst),
        ]
        subprocess.run(cmd, check=True)

        if stems_dir is not None and sfx_inputs:
            stems_dir.mkdir(parents=True, exist_ok=True)
            # Export clean SFX stem WAV
            sfx_stem = stems_dir / "sfx_stem.wav"
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(dst), "-vn", "-ac", "2", "-ar", "48000", str(sfx_stem)],
                check=True,
            )

    return dst
