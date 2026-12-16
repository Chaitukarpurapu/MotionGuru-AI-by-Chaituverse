"""Multilingual Caption Studio: 30 styles, Telugu/Tinglish/Hindi/Hinglish/English support, SRT/VTT/ASS/JSON."""

from .subtitles import (
    CAPTION_STYLES,
    DEFAULT_BRAND_DICTIONARY,
    SUPPORTED_LANGUAGES,
    apply_brand_dictionary,
    filter_profanity,
    score_readability,
    parse_srt,
    parse_vtt,
    srt_from_segments,
    vtt_from_segments,
    ass_from_segments,
    json_from_segments,
    render_caption_badge_rgba,
    syllable_spread_timings,
)

__all__ = [
    "CAPTION_STYLES",
    "DEFAULT_BRAND_DICTIONARY",
    "SUPPORTED_LANGUAGES",
    "apply_brand_dictionary",
    "filter_profanity",
    "score_readability",
    "parse_srt",
    "parse_vtt",
    "srt_from_segments",
    "vtt_from_segments",
    "ass_from_segments",
    "json_from_segments",
    "render_caption_badge_rgba",
    "syllable_spread_timings",
]
