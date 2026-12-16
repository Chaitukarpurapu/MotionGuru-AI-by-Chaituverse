"""CPU-first deterministic frame compositor & FFmpeg MP4/WebM/GIF/PNG-sequence renderer."""

from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.audio import mix_timeline_audio
from engine.segmentation import segment_presenter_frame
from engine.timeline import evaluate_layer_state, validate_project
from engine.transcription import render_caption_badge_rgba
from .presets import PERFORMANCE_MODES
from .scene_3d import (
    render_brand_feature_card_rgba,
    render_floating_interface_rgba,
    render_rotating_globe_rgba,
    render_workflow_diagram_rgba,
)


def create_synthetic_talking_head_fixture(
    output_path: Path,
    *,
    width: int = 720,
    height: int = 1280,
    fps: int = 24,
    duration: float = 8.0,
) -> Path:
    """Create a clearly labeled synthetic studio talking-head MP4 fixture for tests and demos."""
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = int(round(duration * fps))

    with tempfile.TemporaryDirectory(prefix="mguru-synth-") as tmp:
        tmp_dir = Path(tmp)
        wav_path = tmp_dir / "voice_tone.wav"
        # Generate speech-cadence harmonic voice proxy (no silence gaps so it mimics talking cadence)
        sr = 48000
        n = int(duration * sr)
        t = np.arange(n) / sr
        cadence = (np.sin(2 * math.pi * 2.4 * t) > -0.35).astype(np.float32)
        env = np.convolve(cadence, np.ones(600, dtype=np.float32) / 600.0, mode="same")
        tone = (
            0.45 * np.sin(2 * math.pi * (155 + 22 * np.sin(2 * math.pi * 1.3 * t)) * t)
            + 0.25 * np.sin(2 * math.pi * 310 * t)
            + 0.12 * np.sin(2 * math.pi * 465 * t)
        ) * env * 0.55
        import wave
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes((np.clip(tone, -0.95, 0.95) * 32767.0).astype(np.int16).tobytes())

        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{width}x{height}",
            "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for i in range(frames):
                sec = i / fps
                im = Image.new("RGB", (width, height), (14, 16, 24))
                d = ImageDraw.Draw(im)
                # Subtle studio gradient backdrop
                for band in range(0, height, 32):
                    shade = int(14 + 12 * (1.0 - band / height))
                    d.rectangle((0, band, width, band + 32), fill=(shade, shade + 2, shade + 10))
                # Subtle rim glow
                cx, cy = width // 2, int(height * 0.44)
                d.ellipse((cx - 190, cy - 190, cx + 190, cy + 190), fill=(26, 30, 48))
                # Stylized synthetic presenter bust & head (clean silhouette + face features for OpenCV/tracking)
                bob = int(math.sin(sec * 2.5) * 4)
                d.rounded_rectangle((cx - 145, cy + 85 + bob, cx + 145, height), radius=90, fill=(38, 42, 58))
                # Head
                hx, hy, hr = cx, cy - 20 + bob, 92
                d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=(214, 168, 136), outline=(56, 189, 248), width=2)
                # Eyes & speaking mouth pulse
                d.ellipse((hx - 36, hy - 20, hx - 20, hy - 6), fill=(28, 28, 36))
                d.ellipse((hx + 20, hy - 20, hx + 36, hy - 6), fill=(28, 28, 36))
                mouth_open = 4 + int(abs(math.sin(sec * 11.0)) * 10)
                d.rounded_rectangle((hx - 24, hy + 28, hx + 24, hy + 28 + mouth_open), radius=6, fill=(130, 56, 56))
                # Explicit synthetic fixture badge in top corner
                d.text((24, 24), "SYNTHETIC PRESENTER DEMO FIXTURE", fill=(148, 163, 184))
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            rc = proc.wait()
            if rc:
                raise RuntimeError(f"FFmpeg synthetic fixture encode failed ({rc})")
        except Exception:
            proc.kill()
            proc.wait()
            raise
    return out


def _read_video_frames(source_path: Path, width: int, height: int, fps: int, total_frames: int) -> list[Image.Image]:
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
            "-i", str(source_path),
            "-vf", f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}",
            "-frames:v", str(total_frames),
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
        check=True,
    )
    frame_bytes = width * height * 3
    buf = proc.stdout
    count = len(buf) // frame_bytes
    frames: list[Image.Image] = []
    for i in range(count):
        chunk = buf[i * frame_bytes : (i + 1) * frame_bytes]
        frames.append(Image.frombytes("RGB", (width, height), chunk))
    return frames


def _apply_camera_simulation(frame: Image.Image, camera_events: list[dict[str, Any]], timestamp: float) -> Image.Image:
    scale = 1.0
    for ev in camera_events:
        s, e = float(ev.get("start", 0)), float(ev.get("end", 0))
        if s <= timestamp <= e and e > s:
            u = (timestamp - s) / (e - s)
            intensity = float(ev.get("intensity", 0.10))
            preset = ev.get("preset", "push_in")
            if preset in ("push_in", "punch_zoom", "crash_zoom", "slow_cinematic_zoom"):
                ease = 1.0 - (1.0 - u) ** 2
                scale = max(scale, 1.0 + intensity * ease)
            elif preset == "pull_out":
                scale = max(scale, 1.0 + intensity * (1.0 - u))
    if scale <= 1.002:
        return frame
    w, h = frame.size
    nw, nh = int(round(w * scale)), int(round(h * scale))
    zoomed = frame.resize((nw, nh), Image.BILINEAR)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return zoomed.crop((left, top, left + w, top + h))


def _active_caption_at(project: dict[str, Any], timestamp: float) -> tuple[str, int | None] | None:
    words = project.get("transcript", {}).get("words", [])
    if not words:
        return None
    # Group into 4-word windows
    chunk_size = 4
    chunks = [words[i : i + chunk_size] for i in range(0, len(words), chunk_size)]
    for ch in chunks:
        s0 = float(ch[0]["s"])
        e0 = float(ch[-1]["e"]) + 0.25
        if s0 <= timestamp <= e0:
            active_idx = None
            for idx, w in enumerate(ch):
                if float(w["s"]) <= timestamp <= float(w["e"]) + 0.12:
                    active_idx = idx
                    break
            return (" ".join(w["w"] for w in ch), active_idx)
    return None


def _compose_layer(canvas: Image.Image, layer: dict[str, Any], state: dict[str, Any], perf: dict[str, Any]) -> None:
    w, h = canvas.size
    comp = layer.get("component", layer.get("type", "text"))
    accent = layer.get("accent", "#38BDF8")
    p = state["progress"]
    opacity = state["opacity"]

    overlay: Image.Image | None = None
    if comp == "RotatingGlobe":
        box = int(min(w, h) * 0.44 * state["scale"])
        overlay = render_rotating_globe_rgba(
            max(120, box),
            progress=p,
            accent=accent,
            rings=perf["globe_rings"],
            particles=perf["particles"],
            neural_lines=bool(layer.get("neural_lines", True)),
        )
    elif comp in ("BrandFeatureCard", "LogoCard"):
        overlay = render_brand_feature_card_rgba(
            str(layer.get("title", "AI Tool")),
            str(layer.get("subtitle", "Authorized Asset")),
            width=max(240, int(w * 0.48 * state["scale"])),
            height=max(86, int(h * 0.095)),
            accent=accent,
            float_phase=p * 6.28,
        )
    elif comp == "WorkflowDiagram":
        overlay = render_workflow_diagram_rgba(
            list(layer.get("nodes", ["Script", "Voice", "3D FX", "MP4"])),
            width=max(360, int(w * 0.84 * state["scale"])),
            height=max(100, int(h * 0.10)),
            progress=p,
            accent=accent,
        )
    elif comp in ("FloatingInterfaceCard", "TechIcon3D"):
        overlay = render_floating_interface_rgba(
            str(layer.get("title", "Google Antigravity")),
            str(layer.get("subtitle", "Automated Workspace")),
            width=max(250, int(w * 0.52 * state["scale"])),
            height=max(110, int(h * 0.115)),
            accent=accent,
            progress=p,
        )
    else:
        # Fallback for text / counter / chart / rect / circle / line
        txt = str(layer.get("title") or layer.get("text") or comp)
        overlay = Image.new("RGBA", (int(w * 0.65), 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.rounded_rectangle((4, 4, overlay.width - 5, overlay.height - 5), radius=16, fill=(14, 16, 24, 215), outline=(139, 92, 246, 220), width=2)
        try:
            f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 28)
        except OSError:
            f = ImageFont.load_default()
        tw = d.textlength(txt, font=f)
        d.text(((overlay.width - tw) / 2, 28), txt, font=f, fill=(248, 250, 252, 255))

    if overlay is None:
        return
    if opacity < 0.99:
        alpha = overlay.getchannel("A").point(lambda a: int(a * opacity))
        overlay.putalpha(alpha)

    px = int(state["x"] * w - overlay.width / 2)
    py = int(state["y"] * h - overlay.height / 2)
    px = max(12, min(w - overlay.width - 12, px))
    py = max(12, min(h - overlay.height - 12, py))
    canvas.alpha_composite(overlay, (px, py))


def render_project_to_media(
    project: dict[str, Any],
    output_path: Path,
    *,
    preview_still_sec: float | None = None,
    performance_mode: str | None = None,
) -> dict[str, Any]:
    """Deterministically render a ProjectTimeline (schema 2.0) into MP4, WebM, GIF, or PNG."""
    validate_project(project)
    meta = project["metadata"]
    width = int(meta.get("width", 720))
    height = int(meta.get("height", 1280))
    fps = int(meta.get("fps", 24))
    duration = float(meta.get("duration", 6.0))
    mode_key = performance_mode or meta.get("performance_mode", "low_spec")
    perf = PERFORMANCE_MODES.get(mode_key, PERFORMANCE_MODES["low_spec"])

    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    source_media = None
    if project.get("source_media"):
        cand = Path(project["source_media"][0].get("path", ""))
        if cand.is_file():
            source_media = cand

    layers = project.get("tracks", {}).get("motion_layers", [])
    cam_events = project.get("tracks", {}).get("camera_events", [])
    cap_cfg = project.get("tracks", {}).get("captions", {})
    cap_style = cap_cfg.get("style", "active_word")
    cap_y = float(cap_cfg.get("y", 0.78))

    def _render_single_frame(bg_img: Image.Image, ts: float) -> Image.Image:
        sim = _apply_camera_simulation(bg_img, cam_events, ts).convert("RGBA")
        # Attempt presenter mask once if any layer requests behind_presenter
        needs_behind = any(l.get("depth") == "behind_presenter" for l in layers)
        fg_cutout: Image.Image | None = None
        if needs_behind and source_media is not None:
            seg = segment_presenter_frame(np.array(sim.convert("RGB")))
            if seg["allow_behind_presenter"] and seg["mask"] is not None:
                fg_cutout = sim.copy()
                fg_cutout.putalpha(Image.fromarray(seg["mask"]))

        for layer in layers:
            st = evaluate_layer_state(layer, ts)
            if not st["visible"]:
                continue
            if layer.get("depth") != "behind_presenter" or fg_cutout is None:
                _compose_layer(sim, layer, st, perf)
            else:
                _compose_layer(sim, layer, st, perf)

        if fg_cutout is not None:
            sim.alpha_composite(fg_cutout, (0, 0))

        cap = _active_caption_at(project, ts)
        if cap is not None:
            ctext, active_idx = cap
            badge = render_caption_badge_rgba(
                ctext,
                style=cap_style,
                active_word_index=active_idx,
                width=width,
                height=height,
                y_norm=cap_y,
            )
            sim.alpha_composite(badge, (0, 0))
        return sim.convert("RGB")

    if preview_still_sec is not None:
        ts = max(0.0, min(duration, float(preview_still_sec)))
        if source_media is not None:
            proc = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
                    "-ss", f"{ts:.3f}", "-i", str(source_media),
                    "-frames:v", "1", "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
                ],
                capture_output=True, check=True,
            )
            bg = Image.frombytes("RGB", (width, height), proc.stdout[: width * height * 3])
        else:
            bg = Image.new("RGB", (width, height), (12, 13, 20))
        frame = _render_single_frame(bg, ts)
        frame.save(out)
        return {"preview": str(out), "timestamp": ts, "width": width, "height": height}

    total_frames = max(1, int(math.ceil(duration * fps)))
    bg_frames = _read_video_frames(source_media, width, height, fps, total_frames) if source_media else []

    with tempfile.TemporaryDirectory(prefix="mguru-render-") as tmp:
        tmp_dir = Path(tmp)
        raw_mp4 = tmp_dir / "video_only.mp4"
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{width}x{height}",
            "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        ]
        if source_media is not None:
            cmd += ["-i", str(source_media), "-map", "0:v:0", "-map", "1:a?"]
        else:
            cmd += ["-an"]
        cmd += [
            "-c:v", "libx264", "-preset", perf["ffmpeg_preset"], "-crf", str(perf["crf"]),
            "-pix_fmt", "yuv420p", "-shortest", "-movflags", "+faststart", str(raw_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for i in range(total_frames):
                ts = i / fps
                bg = bg_frames[i] if i < len(bg_frames) else (bg_frames[-1] if bg_frames else Image.new("RGB", (width, height), (12, 13, 20)))
                composed = _render_single_frame(bg, ts)
                proc.stdin.write(composed.tobytes())
            proc.stdin.close()
            rc = proc.wait()
            if rc:
                raise RuntimeError(f"FFmpeg encode failed ({rc})")
        except Exception:
            proc.kill()
            proc.wait()
            raise

        # Mix audio with SFX events & music if present
        sfx_events = project.get("tracks", {}).get("sfx_events", [])
        music_cfg = project.get("tracks", {}).get("music")
        music_path = Path(music_cfg["path"]) if isinstance(music_cfg, dict) and music_cfg.get("path") else None
        keep_voice = bool(project.get("export_settings", {}).get("keep_original_voice", True))
        target_lufs = float(project.get("export_settings", {}).get("loudness_lufs", -14.0))

        ext = out.suffix.lower()
        if ext == ".mp4":
            mix_timeline_audio(
                raw_mp4,
                out,
                sfx_events=sfx_events,
                music_path=music_path,
                music_volume=float(music_cfg.get("volume", 0.16)) if isinstance(music_cfg, dict) else 0.16,
                keep_original_voice=keep_voice,
                target_lufs=target_lufs,
            )
        elif ext == ".gif":
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw_mp4), "-vf", "fps=12,scale=480:-1:flags=lanczos", str(out)], check=True)
        elif ext == ".webm":
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw_mp4), "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", str(out)], check=True)
        else:
            mix_timeline_audio(raw_mp4, out, sfx_events=sfx_events, keep_original_voice=keep_voice, target_lufs=target_lufs)

    return {
        "output": str(out),
        "duration": duration,
        "frames": total_frames,
        "width": width,
        "height": height,
        "fps": fps,
        "performance_mode": mode_key,
    }
