"""Offline system TTF/OTF glyph outline extractor to inline SVG for Three.js SVGLoader + ExtrudeGeometry."""

from __future__ import annotations

from pathlib import Path


def _find_font_path(preferred: str | None = None) -> Path | None:
    cands = []
    if preferred:
        cands.append(Path(preferred))
    cands.extend([
        Path(r"C:\Windows\Fonts\impact.ttf"),
        Path(r"C:\Windows\Fonts\ariblk.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ])
    for c in cands:
        if c.is_file():
            return c
    return None


def text_to_svg_markup(text: str, *, font_path: str | None = None, letter_spacing: float = 0.04) -> str:
    """Convert any text string into a centered inline SVG string ready for Three.js SVGLoader -> ExtrudeGeometry."""
    fp = _find_font_path(font_path)
    if fp is None:
        return ""
    try:
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.ttLib import TTFont
    except ImportError:
        return ""

    tt = TTFont(str(fp))
    cmap = tt.getBestCmap() or {}
    glyph_set = tt.getGlyphSet()
    hmtx = tt["hmtx"].metrics
    units_per_em = float(tt["head"].unitsPerEm or 1000.0)
    scale = 100.0 / units_per_em  # Normalize cap height to ~100 SVG units

    paths: list[str] = []
    cursor_x = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if not gname or ch == " ":
            adv = hmtx.get(gname, (int(units_per_em * 0.32), 0))[0] if gname else int(units_per_em * 0.32)
            cursor_x += adv * scale
            continue
        pen = SVGPathPen(glyph_set)
        glyph_set[gname].draw(pen)
        d = pen.getCommands()
        adv_w = hmtx.get(gname, (int(units_per_em * 0.6), 0))[0] * scale
        if d:
            # Flip Y (TTF Y-up -> SVG Y-down) and translate to cursor_x
            paths.append(
                f'<path transform="translate({cursor_x:.2f},100) scale({scale:.5f},{-scale:.5f})" fill="#ffffff" d="{d}"/>'
            )
        cursor_x += adv_w + units_per_em * scale * letter_spacing

    width = max(10.0, cursor_x)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.1f} 120">{"".join(paths)}</svg>'
