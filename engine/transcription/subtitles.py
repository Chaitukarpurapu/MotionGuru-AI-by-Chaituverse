"""30 Caption Styles, multilingual dictionaries, readability scoring, and multi-format export."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

SUPPORTED_LANGUAGES = [
    {"id": "en", "name": "English"},
    {"id": "te", "name": "Telugu (తెలుగు)"},
    {"id": "te-latn", "name": "Roman Telugu"},
    {"id": "tinglish", "name": "Tinglish (Telugu + English)"},
    {"id": "hi", "name": "Hindi (हिन्दी)"},
    {"id": "hinglish", "name": "Hinglish (Hindi + English)"},
    {"id": "mixed", "name": "Mixed Multilingual"},
]

DEFAULT_BRAND_DICTIONARY = {
    "chat gpt": "ChatGPT",
    "chatgpt": "ChatGPT",
    "clod": "Claude",
    "cloud ai": "Claude AI",
    "claude": "Claude",
    "anti gravity": "Antigravity",
    "antigravity": "Antigravity",
    "chaitu verse": "Chaituverse",
    "chaituverse": "Chaituverse",
    "motion guru": "MotionGuru",
    "motionguru": "MotionGuru",
    "three js": "Three.js",
    "ffmpeg": "FFmpeg",
}

PROFANITY_WORDS = {"damn", "hell", "crap", "shit", "fuck"}

# All 30 requested caption styles + backward-compatible aliases for Phase 1
CAPTION_STYLES: dict[str, dict[str, Any]] = {
    "word_kinetic": {"id": 1, "name": "Word-by-Word Kinetic", "font": "Arial", "size": 78, "primary": "#FFFFFF", "accent": "#8B5CF6", "outline": "#000000", "border": 3, "words_per_line": 3, "mode": "active_word"},
    "active_word": {"id": 2, "name": "Active-Word Highlighting", "font": "Arial", "size": 74, "primary": "#E5E7EB", "accent": "#38BDF8", "outline": "#090A0F", "border": 3, "words_per_line": 4, "mode": "active_word"},
    "karaoke": {"id": 3, "name": "Karaoke Captions", "font": "Arial", "size": 68, "primary": "#FFFFFF", "accent": "#FACC15", "outline": "#000000", "border": 2, "words_per_line": 5, "mode": "karaoke"},
    "bold_podcast": {"id": 4, "name": "Bold Podcast Captions", "font": "Arial", "size": 86, "primary": "#FFFFFF", "accent": "#F97316", "outline": "#111115", "border": 4, "words_per_line": 3, "uppercase": True},
    "cinematic": {"id": 5, "name": "Cinematic Subtitles", "font": "Georgia", "size": 52, "primary": "#F3E9D2", "accent": "#E5C17A", "outline": "#000000", "border": 1, "words_per_line": 8},
    "editorial": {"id": 6, "name": "Editorial Typography", "font": "Georgia", "size": 64, "primary": "#F5F5F7", "accent": "#A78BFA", "outline": "#090A0F", "border": 2, "words_per_line": 5},
    "oversized_masked": {"id": 7, "name": "Oversized Masked Typography", "font": "Arial", "size": 108, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#090A0F", "border": 4, "words_per_line": 2, "uppercase": True},
    "extruded_3d": {"id": 8, "name": "3D Extruded Text", "font": "Arial", "size": 82, "primary": "#FFFFFF", "accent": "#8B5CF6", "outline": "#312E81", "border": 5, "words_per_line": 3},
    "behind_presenter": {"id": 9, "name": "Text Behind Presenter", "font": "Arial", "size": 112, "primary": "#E2E8F0", "accent": "#38BDF8", "outline": "#090A0F", "border": 3, "words_per_line": 2, "depth": "behind_presenter"},
    "typewriter": {"id": 10, "name": "Typewriter Captions", "font": "Consolas", "size": 56, "primary": "#E5E7EB", "accent": "#34D399", "outline": "#090A0F", "border": 2, "words_per_line": 6, "mode": "typewriter"},
    "handwritten": {"id": 11, "name": "Handwritten Captions", "font": "Segoe Print", "size": 64, "primary": "#FEF3C7", "accent": "#F59E0B", "outline": "#111827", "border": 2, "words_per_line": 4, "italic": True},
    "gradient": {"id": 12, "name": "Gradient Captions", "font": "Arial", "size": 74, "primary": "#A78BFA", "accent": "#38BDF8", "outline": "#090A0F", "border": 3, "words_per_line": 4},
    "minimal_mono": {"id": 13, "name": "Minimal Monochrome", "font": "Arial", "size": 50, "primary": "#E4E4E7", "accent": "#FFFFFF", "outline": "#09090B", "border": 1, "words_per_line": 7},
    "animated_outline": {"id": 14, "name": "Animated Outlined", "font": "Arial", "size": 80, "primary": "#090A0F", "accent": "#38BDF8", "outline": "#38BDF8", "border": 4, "words_per_line": 3},
    "glassmorphism": {"id": 15, "name": "Glassmorphism Captions", "font": "Arial", "size": 60, "primary": "#F8FAFC", "accent": "#8B5CF6", "outline": "#0F172A", "border": 2, "words_per_line": 5, "box_bg": (15, 23, 42, 175)},
    "meme": {"id": 16, "name": "Meme Captions", "font": "Impact", "size": 84, "primary": "#FFFFFF", "accent": "#FACC15", "outline": "#000000", "border": 5, "words_per_line": 4, "uppercase": True},
    "documentary": {"id": 17, "name": "Documentary Captions", "font": "Georgia", "size": 56, "primary": "#E7E5E4", "accent": "#D6D3D1", "outline": "#0C0A09", "border": 2, "words_per_line": 7, "box_bg": (12, 10, 9, 185)},
    "luxury_fashion": {"id": 18, "name": "Luxury Fashion Captions", "font": "Georgia", "size": 58, "primary": "#F7E7CE", "accent": "#D4AF37", "outline": "#09090B", "border": 1, "words_per_line": 5, "uppercase": True},
    "finance": {"id": 19, "name": "Finance Captions", "font": "Arial", "size": 66, "primary": "#FFFFFF", "accent": "#10B981", "outline": "#090A0F", "border": 3, "words_per_line": 4},
    "emotional_story": {"id": 20, "name": "Emotional Storytelling", "font": "Georgia", "size": 58, "primary": "#F8FAFC", "accent": "#F472B6", "outline": "#090A0F", "border": 2, "words_per_line": 6, "italic": True},
    "vertical_stacked": {"id": 21, "name": "Vertical Stacked", "font": "Arial", "size": 76, "primary": "#FFFFFF", "accent": "#8B5CF6", "outline": "#090A0F", "border": 3, "words_per_line": 2, "stacked": True},
    "dynamic_scale": {"id": 22, "name": "Dynamic Text Scaling", "font": "Arial", "size": 78, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#000000", "border": 3, "words_per_line": 3, "mode": "active_word"},
    "letter_stagger": {"id": 23, "name": "Letter-by-Letter Animation", "font": "Consolas", "size": 62, "primary": "#F8FAFC", "accent": "#A78BFA", "outline": "#090A0F", "border": 2, "words_per_line": 4, "mode": "letter"},
    "emoji_enhanced": {"id": 24, "name": "Emoji-Enhanced Captions", "font": "Arial", "size": 68, "primary": "#FFFFFF", "accent": "#FACC15", "outline": "#000000", "border": 3, "words_per_line": 4},
    "native_telugu": {"id": 25, "name": "Native Telugu Typography", "font": "Nirmala UI", "size": 66, "primary": "#FFFFFF", "accent": "#F59E0B", "outline": "#090A0F", "border": 3, "words_per_line": 4},
    "newspaper_headline": {"id": 26, "name": "Newspaper Headline", "font": "Georgia", "size": 64, "primary": "#111827", "accent": "#DC2626", "outline": "#F5F2EB", "border": 2, "words_per_line": 4, "box_bg": (245, 242, 235, 245)},
    "cutout_collage": {"id": 27, "name": "Cutout Collage", "font": "Arial", "size": 72, "primary": "#111827", "accent": "#8B5CF6", "outline": "#FFFFFF", "border": 2, "words_per_line": 3, "box_bg": (250, 250, 249, 245)},
    "number_counter": {"id": 28, "name": "Number Counter Captions", "font": "Arial", "size": 78, "primary": "#FFFFFF", "accent": "#10B981", "outline": "#090A0F", "border": 3, "words_per_line": 4},
    "marker_highlight": {"id": 29, "name": "Animated Marker Highlights", "font": "Arial", "size": 68, "primary": "#FFFFFF", "accent": "#FDE047", "outline": "#090A0F", "border": 2, "words_per_line": 4, "highlight_pill": True},
    "minimal_pro": {"id": 30, "name": "Minimal Professional", "font": "Arial", "size": 52, "primary": "#F4F4F5", "accent": "#38BDF8", "outline": "#090A0F", "border": 2, "words_per_line": 6},
    # Backward-compatible Phase 1 aliases
    "clean": {"id": 31, "name": "Clean (Legacy Alias)", "font": "Arial", "size": 56, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#000000", "border": 1, "words_per_line": 6},
    "pop": {"id": 32, "name": "Pop (Legacy Alias)", "font": "Arial", "size": 86, "primary": "#FACC15", "accent": "#FFFFFF", "outline": "#000000", "border": 3, "words_per_line": 3},
    "neon": {"id": 33, "name": "Neon (Legacy Alias)", "font": "Arial", "size": 72, "primary": "#65CDFB", "accent": "#FFFFFF", "outline": "#21111B", "border": 3, "words_per_line": 3},
    "minimal": {"id": 34, "name": "Minimal (Legacy Alias)", "font": "Arial", "size": 48, "primary": "#FFFFFF", "accent": "#D4D4D8", "outline": "#000000", "border": 1, "words_per_line": 7},
    "bold": {"id": 35, "name": "Bold (Legacy Alias)", "font": "Arial", "size": 88, "primary": "#FFFFFF", "accent": "#8B5CF6", "outline": "#101010", "border": 3, "words_per_line": 3},
    "lower-third": {"id": 36, "name": "Lower Third (Legacy Alias)", "font": "Arial", "size": 50, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#101010", "border": 3, "words_per_line": 6},
    # Hinglish / Tinglish Dual-Font Signature Lockups (Fluxo-inspired creator showcase templates)
    "lyrical_pop": {"id": 41, "name": "Lyrical Pop", "font": "Segoe UI", "size": 68, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#090A0F", "border": 2, "words_per_line": 3, "layout": "vertical_lyric", "glow": "#4338CA", "badge": "NEW"},
    "center_script": {"id": 42, "name": "Center Script", "font": "Brush Script MT", "size": 76, "primary": "#F8FAFC", "accent": "#EF4444", "outline": "#090A0F", "border": 2, "words_per_line": 4, "layout": "dual_script", "glow": "#0D9488", "badge": "NEW"},
    "script_lessons": {"id": 43, "name": "Script Lessons", "font": "Impact", "size": 74, "primary": "#FFFFFF", "accent": "#EF4444", "outline": "#090A0F", "border": 3, "words_per_line": 3, "layout": "script_overlay", "glow": "#475569", "badge": "NEW"},
    "hand_wiggle": {"id": 44, "name": "Hand Wiggle", "font": "Segoe Print", "size": 62, "primary": "#FFFFFF", "accent": "#38BDF8", "outline": "#090A0F", "border": 2, "words_per_line": 4, "layout": "hand_wiggle", "glow": "#0F766E", "badge": "NEW"},
    "hand_underline": {"id": 45, "name": "Hand Underline", "font": "Segoe Print", "size": 64, "primary": "#F8FAFC", "accent": "#F97316", "outline": "#090A0F", "border": 2, "words_per_line": 4, "layout": "hand_underline", "glow": "#312E81", "badge": "NEW"},
    "red_signature": {"id": 46, "name": "Red Signature", "font": "Impact", "size": 82, "primary": "#EF4444", "accent": "#FFFFFF", "outline": "#090A0F", "border": 3, "words_per_line": 3, "layout": "red_signature", "glow": "#881337", "badge": "NEW"},
    "glow_caps": {"id": 47, "name": "Glow Caps", "font": "Arial Black", "size": 66, "primary": "#FFFFFF", "accent": "#E2E8F0", "outline": "#090A0F", "border": 2, "words_per_line": 3, "uppercase": True, "layout": "glow_caps", "glow": "#0F766E", "badge": "NEW"},
    "italic_glow": {"id": 48, "name": "Italic Glow", "font": "Georgia", "size": 66, "primary": "#E2E8F0", "accent": "#FFFFFF", "outline": "#090A0F", "border": 2, "words_per_line": 3, "italic": True, "layout": "italic_glow", "glow": "#065F46", "badge": "NEW"},
    "mint_pop": {"id": 49, "name": "Mint Pop", "font": "Impact", "size": 86, "primary": "#FFFFFF", "accent": "#34D399", "outline": "#090A0F", "border": 3, "words_per_line": 3, "layout": "mint_pop", "glow": "#047857", "badge": "NEW"},
    "paper_tags": {"id": 50, "name": "Paper Tags", "font": "Georgia", "size": 64, "primary": "#FFFFFF", "accent": "#EA580C", "outline": "#1C1917", "border": 2, "words_per_line": 4, "layout": "paper_tags", "glow": "#3730A3", "badge": "NEW"},
    "kinetic_stack": {"id": 51, "name": "Kinetic Stack", "font": "Impact", "size": 90, "primary": "#FFFFFF", "accent": "#A3E635", "outline": "#090A0F", "border": 3, "words_per_line": 3, "uppercase": True, "stacked": True, "layout": "kinetic_stack", "glow": "#14532D", "badge": "POPULAR"},
    "script_duo": {"id": 52, "name": "Script Duo", "font": "Impact", "size": 82, "primary": "#FDE047", "accent": "#F43F5E", "outline": "#090A0F", "border": 3, "words_per_line": 3, "layout": "script_duo", "glow": "#581C87", "badge": "POPULAR"},
    "ekdam": {"id": 53, "name": "Ekdam", "font": "Arial Black", "size": 72, "primary": "#FFFFFF", "accent": "#FB923C", "outline": "#090A0F", "border": 2, "words_per_line": 3, "layout": "ekdam", "glow": "#064E3B", "badge": "NEW"},
    "zyada": {"id": 54, "name": "Zyada", "font": "Arial Black", "size": 64, "primary": "#FFFFFF", "accent": "#34D399", "outline": "#090A0F", "border": 2, "words_per_line": 4, "uppercase": True, "layout": "zyada", "glow": "#78350F", "badge": "NEW"},
    "ink_flow": {"id": 55, "name": "Ink Flow", "font": "Georgia", "size": 68, "primary": "#E5E7EB", "accent": "#FFFFFF", "outline": "#090A0F", "border": 2, "words_per_line": 4, "layout": "ink_flow", "glow": "#334155", "badge": "NEW"},
    "magazine": {"id": 56, "name": "Magazine", "font": "Georgia", "size": 68, "primary": "#FFFFFF", "accent": "#34D399", "outline": "#090A0F", "border": 2, "words_per_line": 4, "layout": "magazine", "glow": "#14532D", "badge": "POPULAR"},
}


def _hex_to_bgr_ass(hex_col: str) -> str:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return "&H00FFFFFF"
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()


def _hex_to_rgb(hex_col: str) -> tuple[int, int, int]:
    h = hex_col.lstrip("#")
    if len(h) != 6:
        return (255, 255, 255)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def apply_brand_dictionary(text: str, custom_dict: dict[str, str] | None = None) -> str:
    """Fix brand pronunciations, casing, and common Tinglish/ASR misspellings."""
    merged = dict(DEFAULT_BRAND_DICTIONARY)
    if custom_dict:
        merged.update({k.lower(): v for k, v in custom_dict.items()})
    out = text
    for wrong in sorted(merged.keys(), key=len, reverse=True):
        pattern = re.compile(r"\b" + re.escape(wrong) + r"\b", re.IGNORECASE)
        out = pattern.sub(merged[wrong], out)
    return out


def filter_profanity(text: str, *, enabled: bool = False, extra_words: set[str] | None = None) -> str:
    if not enabled:
        return text
    bad = PROFANITY_WORDS | {w.lower() for w in (extra_words or set())}
    tokens = text.split()
    out = []
    for tok in tokens:
        clean = re.sub(r"[^\w]", "", tok).lower()
        if clean in bad and len(clean) >= 2:
            out.append(tok[0] + "*" * (len(clean) - 1))
        else:
            out.append(tok)
    return " ".join(out)


def score_readability(segments: list[dict[str, Any]], *, max_chars_per_sec: float = 20.0) -> dict[str, Any]:
    """Evaluate caption pacing, line length, and viewer readability (0-100)."""
    if not segments:
        return {"score": 100, "avg_cps": 0.0, "max_words_per_segment": 0, "warnings": []}
    cps_vals = []
    max_words = 0
    warnings = []
    for seg in segments:
        dur = max(0.25, float(seg.get("end", 1.0)) - float(seg.get("start", 0.0)))
        txt = str(seg.get("text", "")).strip()
        cps = len(txt) / dur
        cps_vals.append(cps)
        wc = len(txt.split())
        max_words = max(max_words, wc)
        if cps > max_chars_per_sec:
            warnings.append(f"Fast caption at {seg.get('start', 0):.2f}s ({cps:.1f} chars/s)")
    avg_cps = round(sum(cps_vals) / len(cps_vals), 2)
    penalty = min(45, len(warnings) * 8 + max(0, (max_words - 7) * 5))
    return {
        "score": max(20, int(100 - penalty)),
        "avg_cps": avg_cps,
        "max_words_per_segment": max_words,
        "warnings": warnings[:5],
    }


def stamp(seconds: float, fmt: str = "srt") -> str:
    seconds = max(0.0, float(seconds))
    h = int(seconds // 3600)
    m = int(seconds // 60) % 60
    s = int(seconds) % 60
    if fmt == "ass":
        return f"{h}:{m:02d}:{s:02d}.{int(round((seconds % 1) * 100)):02d}"
    sep = "." if fmt == "vtt" else ","
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{int(round((seconds % 1) * 1000)):03d}"


def parse_srt(text: str) -> list[dict[str, Any]]:
    entries = []
    pattern = re.compile(r"(\d\d):(\d\d):(\d\d)[,.](\d+)\s*-->\s*(\d\d):(\d\d):(\d\d)[,.](\d+)")
    for block in re.split(r"\r?\n\s*\r?\n", text.strip()):
        lines = [x for x in block.splitlines() if x.strip()]
        if not lines:
            continue
        idx = next((i for i, line in enumerate(lines) if pattern.search(line)), None)
        if idx is None:
            continue
        m = pattern.search(lines[idx])
        assert m
        def _sec(part):
            hh, mm, ss, ms = part
            return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms.ljust(3, "0")[:3]) / 1000.0
        start, end = _sec(m.groups()[:4]), _sec(m.groups()[4:])
        if end <= start:
            raise ValueError("Subtitle end must be after start")
        entries.append({"start": start, "end": end, "text": " ".join(lines[idx + 1 :])})
    return entries


def parse_vtt(text: str) -> list[dict[str, Any]]:
    cleaned = re.sub(r"^WEBVTT.*?\n+", "", text.strip(), flags=re.IGNORECASE | re.DOTALL)
    return parse_srt(cleaned)


def srt_from_segments(segments: list[dict[str, Any]]) -> str:
    blocks = []
    for i, entry in enumerate(segments, 1):
        if float(entry["end"]) <= float(entry["start"]):
            continue
        blocks.append(f"{i}\n{stamp(entry['start'], 'srt')} --> {stamp(entry['end'], 'srt')}\n{str(entry['text']).strip()}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def vtt_from_segments(segments: list[dict[str, Any]]) -> str:
    blocks = ["WEBVTT"]
    for i, entry in enumerate(segments, 1):
        if float(entry["end"]) <= float(entry["start"]):
            continue
        blocks.append(f"{i}\n{stamp(entry['start'], 'vtt')} --> {stamp(entry['end'], 'vtt')}\n{str(entry['text']).strip()}")
    return "\n\n".join(blocks) + "\n"


def json_from_segments(segments: list[dict[str, Any]], *, style: str = "active_word", language: str = "tinglish") -> str:
    return json.dumps({
        "style": style,
        "language": language,
        "readability": score_readability(segments),
        "segments": segments,
    }, indent=2, ensure_ascii=False) + "\n"


def _detect_indic_font(text: str, default_font: str) -> str:
    if any(0x0C00 <= ord(ch) <= 0x0C7F for ch in text):
        return "Nirmala UI"
    if any(0x0900 <= ord(ch) <= 0x097F for ch in text):
        return "Nirmala UI"
    return default_font


def _safe_ass_text(text: str) -> str:
    return str(text).replace("{", "(").replace("}", ")").replace("\\", "\\\\").replace("\n", r"\N")


def ass_from_segments(
    segments: list[dict[str, Any]],
    *,
    style: str = "editorial",
    width: int = 1080,
    height: int = 1920,
    y_norm: float = 0.78,
    keywords: list[str] | None = None,
    brand_dict: dict[str, str] | None = None,
    censor_profanity: bool = False,
) -> str:
    """Generate ASS subtitles for any of the 30 MotionGuru styles (with optional word-level active highlight)."""
    if style not in CAPTION_STYLES:
        raise ValueError(f"Caption style not found: {style}")
    cfg = CAPTION_STYLES[style]
    all_text = " ".join(str(s.get("text", "")) for s in segments)
    font = _detect_indic_font(all_text, cfg["font"])
    size = max(16, round(cfg["size"] * height / 1920))
    primary = _hex_to_bgr_ass(cfg["primary"])
    accent = _hex_to_bgr_ass(cfg["accent"])
    outline = _hex_to_bgr_ass(cfg["outline"])
    margin_v = max(24, int(height * (1.0 - y_norm)))
    italic = -1 if cfg.get("italic") else 0
    border_style = 3 if cfg.get("box_bg") else 1

    header = f"""[Script Info]
Title: MotionGuru AI Captions ({cfg['name']})
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: MotionGuru,{font},{size},{primary},{accent},{outline},&H90000000,-1,{italic},0,0,100,100,0,0,{border_style},{cfg['border']},1,2,54,54,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    kw_set = {k.lower() for k in (keywords or [])}
    lines: list[str] = []
    for seg in segments:
        raw_txt = apply_brand_dictionary(str(seg.get("text", "")), brand_dict)
        raw_txt = filter_profanity(raw_txt, enabled=censor_profanity)
        if cfg.get("uppercase"):
            raw_txt = raw_txt.upper()
        words = seg.get("words")
        if words and cfg.get("mode") in ("active_word", "karaoke"):
            for idx, w in enumerate(words):
                ws = float(w.get("s", seg["start"]))
                we = float(w.get("e", seg["end"]))
                if we <= ws:
                    continue
                rendered_tokens = []
                for j, item in enumerate(words):
                    tok = apply_brand_dictionary(str(item.get("w", "")), brand_dict)
                    if cfg.get("uppercase"):
                        tok = tok.upper()
                    safe_tok = _safe_ass_text(tok)
                    is_hot = re.sub(r"[^\w]", "", tok).lower() in kw_set
                    if j == idx:
                        rendered_tokens.append(f"{{\\1c{accent}\\fscx112\\fscy112}}{safe_tok}{{\\r}}")
                    elif is_hot:
                        rendered_tokens.append(f"{{\\1c{accent}}}{safe_tok}{{\\r}}")
                    else:
                        rendered_tokens.append(safe_tok)
                lines.append(
                    f"Dialogue: 0,{stamp(ws, 'ass')},{stamp(we, 'ass')},MotionGuru,,0,0,0,,{' '.join(rendered_tokens)}"
                )
        else:
            safe_line = _safe_ass_text(raw_txt)
            if cfg.get("stacked"):
                safe_line = r"\N".join(safe_line.split(" "))
            lines.append(
                f"Dialogue: 0,{stamp(seg['start'], 'ass')},{stamp(seg['end'], 'ass')},MotionGuru,,0,0,0,,{safe_line}"
            )
    return header + "\n".join(lines) + ("\n" if lines else "")


def _load_pil_font(preferred: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"C:/Windows/Fonts/{preferred.lower().replace(' ', '')}.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/NirmalaB.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, max(12, int(size)))
        except OSError:
            continue
    return ImageFont.load_default()


def render_caption_badge_rgba(
    text: str,
    *,
    style: str = "active_word",
    active_word_index: int | None = None,
    width: int = 1080,
    height: int = 1920,
    y_norm: float = 0.78,
) -> Image.Image:
    """Render a transparent RGBA caption frame overlay in Pillow for deterministic compositing."""
    cfg = CAPTION_STYLES.get(style, CAPTION_STYLES["active_word"])
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    font_size = max(18, int(round(cfg["size"] * height / 1920)))
    font = _load_pil_font(cfg["font"], font_size)

    display_text = text.upper() if cfg.get("uppercase") else text
    tokens = display_text.split()
    if not tokens:
        return canvas

    if cfg.get("mode") == "typewriter" and active_word_index is not None:
        tokens = tokens[: max(1, active_word_index + 1)]

    # Measure total width with spacing
    space_w = int(font_size * 0.34)
    widths = [int(draw.textlength(tok, font=font)) for tok in tokens]
    total_w = sum(widths) + space_w * max(0, len(tokens) - 1)
    max_w = int(width * 0.86)
    if total_w > max_w and font_size > 20:
        scale_down = max_w / max(1, total_w)
        font_size = max(18, int(font_size * scale_down))
        font = _load_pil_font(cfg["font"], font_size)
        widths = [int(draw.textlength(tok, font=font)) for tok in tokens]
        total_w = sum(widths) + space_w * max(0, len(tokens) - 1)

    cx = width // 2
    cy = int(height * y_norm)
    pad_x, pad_y = int(font_size * 0.45), int(font_size * 0.3)

    if cfg.get("box_bg"):
        draw.rounded_rectangle(
            (cx - total_w // 2 - pad_x, cy - font_size // 2 - pad_y, cx + total_w // 2 + pad_x, cy + font_size // 2 + pad_y),
            radius=int(font_size * 0.35),
            fill=cfg["box_bg"],
            outline=(255, 255, 255, 45),
            width=2,
        )

    primary_rgb = _hex_to_rgb(cfg["primary"]) + (255,)
    accent_rgb = _hex_to_rgb(cfg["accent"]) + (255,)
    outline_rgb = _hex_to_rgb(cfg["outline"]) + (255,)

    cursor_x = cx - total_w // 2
    for idx, tok in enumerate(tokens):
        w = widths[idx]
        is_active = active_word_index is not None and idx == active_word_index
        if is_active and cfg.get("highlight_pill"):
            draw.rounded_rectangle(
                (cursor_x - 8, cy - font_size // 2 - 6, cursor_x + w + 8, cy + font_size // 2 + 8),
                radius=10,
                fill=accent_rgb,
            )
            fill = (12, 12, 15, 255)
        else:
            fill = accent_rgb if is_active else primary_rgb
        draw.text(
            (cursor_x, cy - font_size // 2),
            tok,
            font=font,
            fill=fill,
            stroke_width=max(1, int(cfg.get("border", 2))),
            stroke_fill=outline_rgb,
        )
        cursor_x += w + space_w
    return canvas


def syllable_spread_timings(
    text: str,
    start_sec: float = 0.0,
    end_sec: float = 3.0,
    *,
    max_words_per_chunk: int = 4,
) -> dict[str, Any]:
    """Spread Tinglish/Hinglish words over a speech interval using syllable weight + punctuation pauses."""
    tokens = [t for t in (text or "").strip().split() if t]
    if not tokens:
        return {"words": [], "segments": []}
    s0 = max(0.0, float(start_sec))
    e0 = max(s0 + 0.25, float(end_sec))
    weights: list[float] = []
    for tok in tokens:
        base = float(len(re.sub(r"[^A-Za-z0-9\u0C00-\u0C7F\u0900-\u097F]", "", tok)) + 2)
        if tok.endswith((",", ";")):
            base += 1.5
        elif tok.endswith((".", "!", "?")):
            base += 3.0
        weights.append(base)
    total_w = max(1.0, sum(weights))
    span = e0 - s0
    cursor = s0
    words: list[dict[str, Any]] = []
    for tok, wt in zip(tokens, weights):
        dur = span * (wt / total_w)
        words.append({"w": tok, "s": round(cursor, 3), "e": round(cursor + dur, 3)})
        cursor += dur

    segments: list[dict[str, Any]] = []
    cur: list[dict[str, Any]] = []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words_per_chunk or w["w"].endswith((".", "!", "?", ",")):
            segments.append({
                "start": cur[0]["s"],
                "end": cur[-1]["e"],
                "text": " ".join(x["w"] for x in cur),
                "words": cur,
            })
            cur = []
    if cur:
        segments.append({"start": cur[0]["s"], "end": cur[-1]["e"], "text": " ".join(x["w"] for x in cur), "words": cur})
    return {"words": words, "segments": segments}
