"""Cursor Morph Widget Renderer: closed-form damped springs, rawvideo FFmpeg pipe, and pro SFX sync."""

from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine.audio import mix_timeline_audio
from engine.timeline.schema import damped_spring

_WIN_FONTS = Path(r"C:\Windows\Fonts")


def _load_font(size: int, *, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [_WIN_FONTS / "consola.ttf", _WIN_FONTS / "lucon.ttf"]
        if mono
        else [_WIN_FONTS / "segoeuib.ttf", _WIN_FONTS / "arialbd.ttf", _WIN_FONTS / "arial.ttf"]
    )
    for p in candidates:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), max(8, int(size)))
            except Exception:
                continue
    return ImageFont.load_default()


def _hex_rgb(hex_col: str) -> tuple[int, int, int]:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return (56, 189, 248)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    c = max(0.0, min(1.0, u))
    return (
        int(round(_lerp(c0[0], c1[0], c))),
        int(round(_lerp(c0[1], c1[1], c))),
        int(round(_lerp(c0[2], c1[2], c))),
    )


def _eval_morph_state(t: float, params: dict[str, Any]) -> dict[str, Any]:
    """Evaluate continuous spring-driven shape dimensions, fill color, cursor position, and active stage."""
    keyframes = [
        # (time, w, h, radius, is_dark, stage_id)
        (0.00, 340.0, 108.0, 54.0, 1.0, "button"),
        (0.65, 118.0, 118.0, 59.0, 1.0, "loader"),
        (1.30, 120.0, 120.0, 60.0, 1.0, "check"),
        (1.75, 576.0, 316.0, 42.0, 1.0, "player"),
        (3.45, 560.0, 96.0, 48.0, 1.0, "slider"),
        (4.50, 490.0, 96.0, 48.0, 0.0, "toast"),
        (5.30, 340.0, 108.0, 54.0, 1.0, "button_end"),
    ]
    w, h, rad, dark = keyframes[0][1], keyframes[0][2], keyframes[0][3], keyframes[0][4]
    stage = "button"
    for i in range(1, len(keyframes)):
        t_k, kw, kh, kr, kd, st = keyframes[i]
        if t >= t_k:
            sp = damped_spring(t - t_k, omega=26.0, zeta=0.72)
            w = _lerp(w, kw, sp)
            h = _lerp(h, kh, sp)
            rad = _lerp(rad, kr, sp)
            dark = _lerp(dark, kd, min(1.0, max(0.0, (t - t_k) / 0.18)))
            stage = st

    # Cursor path & click pulse
    if t < 0.45:
        u = damped_spring(t / 0.45 * 0.4, omega=18.0, zeta=0.9)
        cx, cy = _lerp(820.0, 565.0, u), _lerp(820.0, 550.0, u)
    elif t < 1.85:
        cx, cy = 565.0, 550.0
    elif t < 3.45:
        u = min(1.0, (t - 1.85) / 0.45)
        cx, cy = _lerp(565.0, 540.0 + (u * 120.0 if t > 2.4 else 0.0), u), _lerp(550.0, 620.0, u)
    elif t < 4.50:
        u = max(0.0, min(1.0, (t - 3.60) / 0.70))
        cx, cy = _lerp(360.0, 740.0, u), 540.0
    else:
        u = min(1.0, (t - 4.50) / 0.85)
        cx, cy = _lerp(740.0, 820.0, u), _lerp(540.0, 820.0, u)

    click_scale = 0.84 if (0.50 <= t <= 0.64 or 4.35 <= t <= 4.48) else 1.0
    return {
        "w": w, "h": h, "r": min(rad, h * 0.5),
        "bg": _lerp_rgb((252, 252, 250), (14, 16, 22), dark),
        "dark": dark, "stage": stage, "cx": cx, "cy": cy, "click": click_scale,
        "params": params,
    }


def render_cursor_morph_widget(
    output_path: Path,
    *,
    button_label: str = "Generate Reel",
    track_title: str = "MotionGuru 3D Mix",
    track_subtitle: str = "Chaituverse Studio",
    toast_text: str = "Rendered 1080p Ready",
    accent_hex: str = "#8B5CF6",
    size: int = 1080,
    fps: int = 30,
    duration: float = 6.0,
) -> dict[str, Any]:
    """Render seamless 1:1 damped-spring UI Cursor Morph animation via FFmpeg rawvideo pipe."""
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    accent = _hex_rgb(accent_hex)
    total_frames = max(2, int(round(duration * fps)))
    scale = size / 1080.0

    # Prebuild crisp subtle warm editorial background gradient (like cursor-morph canvas)
    yy, xx = np.mgrid[0:size, 0:size]
    nx = (xx - size * 0.5) / (size * 0.5)
    ny = (yy - size * 0.5) / (size * 0.5)
    dist = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.35) ** 1.4
    bg_arr = np.zeros((size, size, 3), dtype=np.uint8)
    bg_arr[..., 0] = np.clip(240 - dist * 10, 0, 255).astype(np.uint8)
    bg_arr[..., 1] = np.clip(240 - dist * 10, 0, 255).astype(np.uint8)
    bg_arr[..., 2] = np.clip(235 - dist * 12, 0, 255).astype(np.uint8)
    base_bg = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")

    f_btn = _load_font(int(36 * scale))
    f_title = _load_font(int(34 * scale))
    f_sub = _load_font(int(24 * scale))
    f_mono = _load_font(int(20 * scale), mono=True)

    with tempfile.TemporaryDirectory(prefix="mguru-cmorph-") as tmp:
        raw_mp4 = Path(tmp) / "morph_silent.mp4"
        ff = subprocess.Popen(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                "-an", "-movflags", "+faststart", str(raw_mp4),
            ],
            stdin=subprocess.PIPE,
        )
        assert ff.stdin is not None
        params = {"button": button_label, "title": track_title, "sub": track_subtitle, "toast": toast_text}

        for i in range(total_frames):
            t = i / float(fps)
            st = _eval_morph_state(t, params)
            w, h, rad = st["w"] * scale, st["h"] * scale, st["r"] * scale
            x0, y0 = (size - w) * 0.5, (size - h) * 0.5
            x1, y1 = x0 + w, y0 + h

            frame = base_bg.copy()
            # Drop shadow
            shad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            sd = ImageDraw.Draw(shad)
            s_alpha = 72 if st["dark"] > 0.5 else 35
            sd.rounded_rectangle((x0, y0 + 18 * scale, x1, y1 + 18 * scale), radius=rad, fill=(0, 0, 0, s_alpha))
            shad = shad.filter(ImageFilter.GaussianBlur(radius=int(20 * scale)))
            frame = Image.alpha_composite(frame, shad)

            # Main pill body
            layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle((x0, y0, x1, y1), radius=rad, fill=st["bg"] + (255,), outline=(255, 255, 255, 28), width=2)

            stage = st["stage"]
            if stage in ("button", "button_end"):
                tw = d.textlength(button_label, font=f_btn)
                d.text(((size - tw) * 0.5, size * 0.5 - 20 * scale), button_label, font=f_btn, fill=(248, 250, 252, 255))
            elif stage == "loader":
                ang = (t - 0.65) * 480.0
                pad = 30 * scale
                d.ellipse((x0 + pad, y0 + pad, x1 - pad, y1 - pad), outline=(255, 255, 255, 50), width=max(4, int(8 * scale)))
                d.arc((x0 + pad, y0 + pad, x1 - pad, y1 - pad), start=ang, end=ang + 110, fill=accent + (255,), width=max(4, int(8 * scale)))
            elif stage == "check":
                cx0, cy0 = size * 0.5, size * 0.5
                d.line([(cx0 - 20 * scale, cy0 + 2 * scale), (cx0 - 4 * scale, cy0 + 18 * scale), (cx0 + 24 * scale, cy0 - 16 * scale)], fill=(52, 211, 153, 255), width=max(4, int(9 * scale)), joint="curve")
            elif stage == "player":
                ax0, ay0 = x0 + 28 * scale, y0 + 28 * scale
                d.rounded_rectangle((ax0, ay0, ax0 + 108 * scale, ay0 + 108 * scale), radius=24 * scale, fill=accent + (255,))
                d.text((ax0 + 132 * scale, ay0 + 14 * scale), track_title, font=f_title, fill=(255, 255, 255, 255))
                d.text((ax0 + 132 * scale, ay0 + 60 * scale), track_subtitle, font=f_sub, fill=(148, 163, 184, 255))
                bar_y = y1 - 78 * scale
                for b in range(5):
                    bh = (10 + 18 * abs(math.sin(t * 9.0 + b * 1.1))) * scale
                    bx = x1 - (102 - b * 15) * scale
                    d.rounded_rectangle((bx, bar_y + 28 * scale - bh * 0.5, bx + 7 * scale, bar_y + 28 * scale + bh * 0.5), radius=4, fill=(56, 189, 248, 255))
                prog = max(0.05, min(0.95, (t - 1.75) / 1.65))
                d.rounded_rectangle((ax0, bar_y, x1 - 28 * scale, bar_y + 10 * scale), radius=5, fill=(255, 255, 255, 40))
                d.rounded_rectangle((ax0, bar_y, ax0 + (w - 56 * scale) * prog, bar_y + 10 * scale), radius=5, fill=accent + (255,))
                d.text((ax0, bar_y + 20 * scale), "0:12 / 0:30", font=f_mono, fill=(148, 163, 184, 255))
            elif stage == "slider":
                u = max(0.08, min(1.0, (t - 3.45) / 0.85))
                tx0, tx1 = x0 + 84 * scale, x1 - 36 * scale
                d.ellipse((x0 + 30 * scale, size * 0.5 - 14 * scale, x0 + 58 * scale, size * 0.5 + 14 * scale), fill=accent + (255,))
                d.rounded_rectangle((tx0, size * 0.5 - 8 * scale, tx1, size * 0.5 + 8 * scale), radius=8, fill=(255, 255, 255, 45))
                d.rounded_rectangle((tx0, size * 0.5 - 8 * scale, tx0 + (tx1 - tx0) * u, size * 0.5 + 8 * scale), radius=8, fill=(255, 255, 255, 255))
            elif stage == "toast":
                tw = d.textlength(toast_text, font=f_sub)
                d.ellipse((x0 + 30 * scale, size * 0.5 - 12 * scale, x0 + 54 * scale, size * 0.5 + 12 * scale), fill=(16, 185, 129, 255))
                d.text(((size - tw) * 0.5 + 14 * scale, size * 0.5 - 14 * scale), toast_text, font=f_sub, fill=(15, 23, 42, 255))

            # Cursor arrow
            cs = st["click"] * scale
            mx, my = st["cx"] * scale, st["cy"] * scale
            poly = [
                (mx, my),
                (mx, my + 34 * cs),
                (mx + 10 * cs, my + 26 * cs),
                (mx + 18 * cs, my + 40 * cs),
                (mx + 25 * cs, my + 37 * cs),
                (mx + 16 * cs, my + 23 * cs),
                (mx + 27 * cs, my + 22 * cs),
            ]
            d.polygon(poly, fill=(10, 12, 18, 255), outline=(255, 255, 255, 255), width=max(2, int(3 * scale)))

            frame = Image.alpha_composite(frame, layer).convert("RGB")
            ff.stdin.write(frame.tobytes())

        ff.stdin.close()
        ret = ff.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg cursor morph encode exited with {ret}")

        # Add clean UI SFX sync onto cursor beats via MotionGuru Audio Mixer
        sfx_events = [
            {"asset": "click", "time": 0.50, "volume": 0.55},
            {"asset": "pop", "time": 1.30, "volume": 0.50},
            {"asset": "whoosh", "time": 1.75, "volume": 0.35},
            {"asset": "notification", "time": 4.50, "volume": 0.45},
        ]
        mix_timeline_audio(raw_mp4, out, sfx_events=sfx_events, keep_original_voice=False, target_lufs=-16.0)

    return {"output": str(out), "width": size, "height": size, "fps": fps, "duration": duration, "frames": total_frames}
