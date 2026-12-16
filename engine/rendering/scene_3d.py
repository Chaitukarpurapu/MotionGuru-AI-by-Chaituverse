"""Deterministic CPU 3D & Motion Graphics RGBA Compositors (Rotating Globe, Neural Net, Brand Cards, Workflows)."""

from __future__ import annotations

import math
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _hex_rgb(hex_col: str) -> tuple[int, int, int]:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return (56, 189, 248)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _font(size: int, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = (
        ["C:/Windows/Fonts/consolab.ttf", "DejaVuSansMono-Bold.ttf"]
        if mono
        else ["C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    )
    for c in cands:
        try:
            return ImageFont.truetype(c, max(10, int(size)))
        except OSError:
            continue
    return ImageFont.load_default()


def _project_point(x: float, y: float, z: float, yaw: float, pitch: float, radius: float, cx: float, cy: float) -> tuple[float, float, float]:
    """Rotate 3D point on unit sphere and project onto 2D plane."""
    # Yaw around Y
    x1 = x * math.cos(yaw) + z * math.sin(yaw)
    z1 = -x * math.sin(yaw) + z * math.cos(yaw)
    # Pitch around X
    y2 = y * math.cos(pitch) - z1 * math.sin(pitch)
    z2 = y * math.sin(pitch) + z1 * math.cos(pitch)
    persp = 2.6 / max(0.8, 2.6 - z2 * 0.65)
    return cx + x1 * radius * persp, cy + y2 * radius * persp, z2


def render_rotating_globe_rgba(
    size: int,
    *,
    progress: float = 0.0,
    accent: str = "#38BDF8",
    secondary: str = "#8B5CF6",
    rings: int = 10,
    particles: int = 24,
    neural_lines: bool = True,
) -> Image.Image:
    """Render a crisp 3D rotating wireframe globe + neural arcs + particles as transparent RGBA."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cx, cy = size * 0.5, size * 0.5
    radius = size * 0.34
    rgb1 = _hex_rgb(accent)
    rgb2 = _hex_rgb(secondary)

    # Outer volumetric rim glow
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - radius * 1.15, cy - radius * 1.15, cx + radius * 1.15, cy + radius * 1.15), fill=rgb1 + (42,))
    gd.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(9, 13, 24, 185), outline=rgb1 + (170,), width=3)
    glow = glow.filter(ImageFilter.GaussianBlur(max(2, size // 45)))
    im.alpha_composite(glow)
    draw = ImageDraw.Draw(im)

    yaw = progress * math.pi * 2.0
    pitch = 0.32

    # Meridians
    for m in range(rings):
        lon_base = (m / rings) * math.pi
        pts_front = []
        for step in range(29):
            lat = -math.pi / 2 + (step / 28) * math.pi
            x = math.cos(lat) * math.cos(lon_base)
            y = math.sin(lat)
            z = math.cos(lat) * math.sin(lon_base)
            px, py, pz = _project_point(x, y, z, yaw, pitch, radius, cx, cy)
            pts_front.append((px, py, pz))
        for i in range(len(pts_front) - 1):
            x0, y0, z0 = pts_front[i]
            x1, y1, z1 = pts_front[i + 1]
            alpha = 185 if (z0 + z1) * 0.5 > 0 else 45
            draw.line((x0, y0, x1, y1), fill=rgb1 + (alpha,), width=2 if alpha > 100 else 1)

    # Parallels
    for lat_deg in (-50, -25, 0, 25, 50):
        lat = math.radians(lat_deg)
        pts = []
        for step in range(33):
            lon = (step / 32) * math.pi * 2
            x = math.cos(lat) * math.cos(lon)
            y = math.sin(lat)
            z = math.cos(lat) * math.sin(lon)
            pts.append(_project_point(x, y, z, yaw, pitch, radius, cx, cy))
        for i in range(len(pts) - 1):
            x0, y0, z0 = pts[i]
            x1, y1, z1 = pts[i + 1]
            alpha = 195 if (z0 + z1) * 0.5 > 0 else 40
            col = rgb2 if lat_deg == 0 else rgb1
            draw.line((x0, y0, x1, y1), fill=col + (alpha,), width=2 if lat_deg == 0 else 1)

    # Neural nodes + glowing arcs
    if neural_lines:
        nodes_3d = [
            (0.6, 0.3, 0.74), (-0.55, 0.4, 0.73), (0.2, -0.6, 0.77),
            (-0.7, -0.25, 0.66), (0.75, -0.3, -0.58), (-0.2, 0.85, 0.48),
        ]
        proj = [_project_point(nx, ny, nz, yaw, pitch, radius * 1.03, cx, cy) for nx, ny, nz in nodes_3d]
        for i in range(len(proj)):
            x0, y0, z0 = proj[i]
            x1, y1, z1 = proj[(i + 1) % len(proj)]
            if z0 > -0.2 and z1 > -0.2:
                draw.line((x0, y0, x1, y1), fill=rgb2 + (210,), width=2)
            if z0 > -0.1:
                r_dot = max(3, size // 55)
                draw.ellipse((x0 - r_dot, y0 - r_dot, x0 + r_dot, y0 + r_dot), fill=(255, 255, 255, 245), outline=rgb2 + (255,), width=2)

    # Subtle orbital particles
    for p in range(particles):
        ang = yaw * 1.3 + (p / max(1, particles)) * math.pi * 2
        orbit_r = radius * (1.16 + 0.12 * math.sin(p * 1.7 + progress * 6.28))
        px = cx + math.cos(ang) * orbit_r
        py = cy + math.sin(ang) * orbit_r * 0.42
        pr = 2 if p % 3 else 3
        col = rgb2 if p % 2 else rgb1
        draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=col + (210,))

    return im


def render_brand_feature_card_rgba(
    title: str,
    subtitle: str = "AI Assistant",
    *,
    width: int = 380,
    height: int = 128,
    accent: str = "#8B5CF6",
    float_phase: float = 0.0,
) -> Image.Image:
    """Render an authorized editorial product/brand feature card with crisp geometric glyph."""
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    rgb = _hex_rgb(accent)
    pad = 8
    # Obsidian card with brushed rim
    draw.rounded_rectangle(
        (pad, pad, width - pad, height - pad),
        radius=20,
        fill=(14, 15, 22, 232),
        outline=rgb + (210,),
        width=2,
    )
    # Left geometric emblem (original procedural shape, no external trademark redistribution)
    bx, by, br = pad + 48, height // 2, 26
    draw.ellipse((bx - br, by - br, bx + br, by + br), fill=rgb + (38,), outline=rgb + (235,), width=2)
    for k in range(6):
        ang = float_phase * 1.2 + k * math.pi / 3
        x1 = bx + math.cos(ang) * (br * 0.55)
        y1 = by + math.sin(ang) * (br * 0.55)
        draw.line((bx, by, x1, y1), fill=(255, 255, 255, 225), width=2)

    f_title = _font(max(20, int(height * 0.27)))
    f_sub = _font(max(13, int(height * 0.16)), mono=True)
    draw.text((bx + br + 18, by - int(height * 0.22)), title, font=f_title, fill=(248, 250, 252, 255))
    draw.text((bx + br + 18, by + int(height * 0.09)), subtitle.upper(), font=f_sub, fill=rgb + (245,))
    return im


def render_workflow_diagram_rgba(
    nodes: list[str],
    *,
    width: int = 760,
    height: int = 150,
    progress: float = 0.5,
    accent: str = "#38BDF8",
) -> Image.Image:
    """Render an animated connected node workflow diagram."""
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    rgb = _hex_rgb(accent)
    draw.rounded_rectangle((4, 4, width - 5, height - 5), radius=20, fill=(11, 13, 20, 222), outline=(148, 163, 184, 90), width=2)

    count = max(2, len(nodes))
    xs = [int(width * (0.14 + 0.72 * i / (count - 1))) for i in range(count)]
    cy = height // 2
    # Connecting baseline + animated active pulse
    draw.line((xs[0], cy, xs[-1], cy), fill=(71, 85, 105, 180), width=4)
    active_x = xs[0] + (xs[-1] - xs[0]) * min(1.0, max(0.0, progress))
    draw.line((xs[0], cy, active_x, cy), fill=rgb + (240,), width=5)

    f_node = _font(max(14, int(height * 0.14)), mono=True)
    for idx, label in enumerate(nodes):
        nx = xs[idx]
        reached = active_x >= nx - 6
        box_w, box_h = 118, 48
        fill = rgb + (245,) if reached else (24, 28, 40, 240)
        txt_col = (10, 12, 18, 255) if reached else (226, 232, 240, 240)
        draw.rounded_rectangle((nx - box_w // 2, cy - box_h // 2, nx + box_w // 2, cy + box_h // 2), radius=12, fill=fill, outline=rgb + (210,), width=2)
        tw = draw.textlength(label, font=f_node)
        draw.text((nx - tw / 2, cy - 9), label, font=f_node, fill=txt_col)
    return im


def render_floating_interface_rgba(
    title: str,
    subtitle: str = "Automated Workspace",
    *,
    width: int = 400,
    height: int = 165,
    accent: str = "#8B5CF6",
    progress: float = 0.5,
) -> Image.Image:
    """Render a floating Antigravity-style glass workspace panel."""
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    rgb = _hex_rgb(accent)
    draw.rounded_rectangle((6, 6, width - 7, height - 7), radius=18, fill=(13, 14, 22, 234), outline=rgb + (200,), width=2)
    # Window dots
    for i, col in enumerate(((239, 68, 68, 220), (245, 158, 11, 220), (16, 185, 129, 220))):
        draw.ellipse((24 + i * 16, 20, 32 + i * 16, 28), fill=col)
    f_t = _font(22)
    f_s = _font(14, mono=True)
    draw.text((24, 44), title, font=f_t, fill=(248, 250, 252, 255))
    draw.text((24, 76), subtitle, font=f_s, fill=rgb + (240,))
    # Animated mini progress bar
    bar_w = width - 48
    draw.rounded_rectangle((24, height - 36, 24 + bar_w, height - 24), radius=6, fill=(39, 39, 52, 230))
    fill_w = max(14, int(bar_w * (0.25 + 0.75 * min(1.0, progress))))
    draw.rounded_rectangle((24, height - 36, 24 + fill_w, height - 24), radius=6, fill=rgb + (245,))
    return im
