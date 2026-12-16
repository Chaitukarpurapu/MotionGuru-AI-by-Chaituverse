"""Unified Catalog Registry: 6 Brand Profiles, Prompt Hub (25 categories + compiler), Motion/Asset/Search Index."""

from __future__ import annotations

from typing import Any

from engine.audio import SFX_CATEGORIES
from engine.rendering.presets import CAMERA_PRESETS, EXPORT_PRESETS, PERFORMANCE_MODES, TRANSITION_PRESETS
from engine.transcription import CAPTION_STYLES, SUPPORTED_LANGUAGES

BRAND_PROFILES: list[dict[str, Any]] = [
    {
        "id": "chaituverse",
        "name": "CHAITUVERSE",
        "category": "Technology, AI & Personal Branding",
        "primary_color": "#8B5CF6",
        "secondary_color": "#38BDF8",
        "surface_color": "#0C0C0D",
        "font_head": "Poppins",
        "font_body": "Inter",
        "caption_style": "active_word",
        "preferred_transitions": ["whip_pan", "zoom_transition", "digital_scan"],
        "preferred_sfx": ["whoosh", "pop", "digital_interface", "cinematic_hit"],
        "language": "tinglish",
        "intensity": "professional",
        "aspect_ratio": "9:16",
        "intro": "Pattern interrupt hook with clean editorial card",
        "outro": "Chaituverse signature loop CTA",
        "safe_zone": {"top": 0.12, "bottom": 0.16, "sides": 0.08},
        "custom_instructions": "Use obsidian dark cards, restrained electric violet/cyan highlights, never cover presenter face.",
    },
    {
        "id": "swingdom",
        "name": "SWINGDOM",
        "category": "Professional Blue-Red Financial Education",
        "primary_color": "#2563EB",
        "secondary_color": "#EF4444",
        "surface_color": "#090D16",
        "font_head": "Inter",
        "font_body": "Inter",
        "caption_style": "finance",
        "preferred_transitions": ["directional_wipe", "match_cut"],
        "preferred_sfx": ["data", "click", "bass_impact", "money"],
        "language": "tinglish",
        "intensity": "clean",
        "aspect_ratio": "9:16",
        "intro": "Chart & price-action data hook",
        "outro": "Educational risk disclaimer + channel follow",
        "safe_zone": {"top": 0.12, "bottom": 0.15, "sides": 0.08},
        "custom_instructions": "Blue-red market duality, high-contrast candlestick/line visuals, crisp numeric counters.",
    },
    {
        "id": "sriyaveda",
        "name": "SRIYAVEDA SOLAR ENERGIES",
        "category": "Clean Commercial Marketing",
        "primary_color": "#10B981",
        "secondary_color": "#F59E0B",
        "surface_color": "#0B1410",
        "font_head": "Poppins",
        "font_body": "Inter",
        "caption_style": "minimal_pro",
        "preferred_transitions": ["luma_fade", "directional_wipe"],
        "preferred_sfx": ["whoosh", "notification", "nature"],
        "language": "te",
        "intensity": "clean",
        "aspect_ratio": "9:16",
        "intro": "Solar savings headline + clean energy graphic",
        "outro": "Verified inquiry CTA card",
        "safe_zone": {"top": 0.10, "bottom": 0.14, "sides": 0.08},
        "custom_instructions": "Clean commercial clarity, bright emerald/solar gold accents, honest ROI numbers only.",
    },
    {
        "id": "triashva",
        "name": "त्रिASHVA ORIGINALS",
        "category": "Luxury Black-and-Gold Fashion Branding",
        "primary_color": "#D4AF37",
        "secondary_color": "#F7E7CE",
        "surface_color": "#070709",
        "font_head": "Georgia",
        "font_body": "Inter",
        "caption_style": "luxury_fashion",
        "preferred_transitions": ["luma_fade", "light_leak", "match_cut"],
        "preferred_sfx": ["cinematic_hit", "reverse_whoosh", "ambient"],
        "language": "en",
        "intensity": "cinematic",
        "aspect_ratio": "9:16",
        "intro": "Slow architectural silhouette reveal",
        "outro": "Gold serif monogram lockup",
        "safe_zone": {"top": 0.12, "bottom": 0.15, "sides": 0.09},
        "custom_instructions": "Black and gold editorial restraint, slow eased camera glides, generous negative space.",
    },
    {
        "id": "vintage_dossier",
        "name": "VINTAGE DOSSIER",
        "category": "Archival Documentary Storytelling",
        "primary_color": "#DC2626",
        "secondary_color": "#E7DEC8",
        "surface_color": "#14110E",
        "font_head": "Georgia",
        "font_body": "Consolas",
        "caption_style": "documentary",
        "preferred_transitions": ["paper_tear", "film_burn", "page_flip"],
        "preferred_sfx": ["paper_movement", "camera_shutter", "suspense", "keyboard"],
        "language": "mixed",
        "intensity": "cinematic",
        "aspect_ratio": "16:9",
        "intro": "Redacted archival dossier & typewriter date stamp",
        "outro": "Case closed archival freeze frame",
        "safe_zone": {"top": 0.10, "bottom": 0.14, "sides": 0.08},
        "custom_instructions": "Paper textures, redaction bars, marker highlights, deliberate pacing with natural pauses.",
    },
    {
        "id": "devotional_stories",
        "name": "DEVOTIONAL STORIES",
        "category": "Cinematic Miniature Storytelling",
        "primary_color": "#F59E0B",
        "secondary_color": "#FDE68A",
        "surface_color": "#120D08",
        "font_head": "Georgia",
        "font_body": "Nirmala UI",
        "caption_style": "native_telugu",
        "preferred_transitions": ["ink_reveal", "light_leak", "luma_fade"],
        "preferred_sfx": ["emotional", "riser", "nature", "logo_reveal"],
        "language": "te",
        "intensity": "cinematic",
        "aspect_ratio": "9:16",
        "intro": "Warm temple-lamp atmosphere & Telugu narrative hook",
        "outro": "Respectful loop ending",
        "safe_zone": {"top": 0.12, "bottom": 0.16, "sides": 0.08},
        "custom_instructions": "Warm miniature lighting, respectful pacing, clean Telugu typography and calm ambient beds.",
    },
]

MOTION_COMPONENTS = [
    # Typography (12)
    {"id": "kinetic_type", "group": "Typography", "name": "Kinetic Typography", "desc": "Staggered multi-weight words synchronized to speech rhythm."},
    {"id": "mask_reveal", "group": "Typography", "name": "Mask Reveal", "desc": "Sharp horizontal/vertical clip-path reveal from baseline."},
    {"id": "char_stagger", "group": "Typography", "name": "Character Stagger", "desc": "Per-glyph spring entrance with controlled overshoot."},
    {"id": "text_morph", "group": "Typography", "name": "Text Morphing", "desc": "Cross-blur interpolation between key terms."},
    {"id": "letter_rotation", "group": "Typography", "name": "Letter Rotation", "desc": "3D Y/X axis flip per character."},
    {"id": "text_tracking", "group": "Typography", "name": "Text Tracking", "desc": "Letter-spacing expansion during slow push-in."},
    {"id": "text_displacement", "group": "Typography", "name": "Text Displacement", "desc": "Turbulence/wave offset on kinetic headlines."},
    {"id": "perspective_type", "group": "Typography", "name": "Perspective Typography", "desc": "Tilted 3D plane headlines with soft vignette."},
    {"id": "depth_type", "group": "Typography", "name": "Depth Typography", "desc": "Layered foreground/behind-presenter depth separation."},
    {"id": "liquid_text", "group": "Typography", "name": "Liquid Text", "desc": "Organic fluid edge reveal for expressive openers."},
    {"id": "glitch_type", "group": "Typography", "name": "Glitch Typography", "desc": "Chromatic slice jitter for AI/tech emphasis."},
    {"id": "paper_type", "group": "Typography", "name": "Paper Texture Typography", "desc": "Warm archival ink on textured paper card."},
    # Business Graphics (11)
    {"id": "animated_chart", "group": "Business Graphics", "name": "Animated Charts", "desc": "Smooth spline draw with dynamic callout dot."},
    {"id": "bar_graph", "group": "Business Graphics", "name": "Bar Graphs", "desc": "Staggered vertical/horizontal comparative bars."},
    {"id": "line_graph", "group": "Business Graphics", "name": "Line Graphs", "desc": "Progressive trend line with gradient fill."},
    {"id": "candlestick_chart", "group": "Business Graphics", "name": "Candlestick Charts", "desc": "OHLC financial bars in Swingdom blue-red palette."},
    {"id": "progress_indicator", "group": "Business Graphics", "name": "Progress Indicators", "desc": "Circular & linear milestone progress meters."},
    {"id": "number_counter", "group": "Business Graphics", "name": "Number Counters", "desc": "Animated KPI tally with prefix/suffix formatting."},
    {"id": "comparison_card", "group": "Business Graphics", "name": "Comparison Cards", "desc": "Before vs After or Free vs Paid split cards."},
    {"id": "timeline_anim", "group": "Business Graphics", "name": "Timeline Animations", "desc": "Chronological milestone nodes with animated beam."},
    {"id": "workflow_diagram", "group": "Business Graphics", "name": "Workflow Diagrams", "desc": "Connected step-by-step pipeline nodes with pulse."},
    {"id": "animated_map", "group": "Business Graphics", "name": "Animated Maps", "desc": "Coordinate pin drops & route arcs."},
    {"id": "product_card", "group": "Business Graphics", "name": "Product Feature Cards", "desc": "Clean floating hardware/software callout card."},
    # UI Animations (10)
    {"id": "floating_browser", "group": "UI Animations", "name": "Floating Browser Windows", "desc": "Obsidian glass window with URL bar & depth shadow."},
    {"id": "search_bar", "group": "UI Animations", "name": "Search Bar Animation", "desc": "Typewriter query + instant suggestion dropdown."},
    {"id": "ai_chat_ui", "group": "UI Animations", "name": "AI Chat Interface", "desc": "Prompt bubble + streaming assistant card."},
    {"id": "notification_card", "group": "UI Animations", "name": "Notification Cards", "desc": "Stacked alert pills sliding smoothly into negative space."},
    {"id": "smartphone_mockup", "group": "UI Animations", "name": "Smartphone Mockups", "desc": "9:16 angled frame with glare reflection."},
    {"id": "desktop_ui", "group": "UI Animations", "name": "Desktop Interfaces", "desc": "Split-pane NLE / IDE demonstration frame."},
    {"id": "social_post", "group": "UI Animations", "name": "Social Media Posts", "desc": "Verified card frame for quote/thread highlights."},
    {"id": "code_editor", "group": "UI Animations", "name": "Code Editor Animations", "desc": "Syntax-colored terminal & Python/TS snippet reveal."},
    {"id": "cursor_move", "group": "UI Animations", "name": "Cursor Movements", "desc": "Smooth cubic-bezier pointer click & drag ripple."},
    {"id": "app_demo", "group": "UI Animations", "name": "App Interface Demos", "desc": "Zoomed feature spotlight on UI controls."},
    # Editorial Motion (10)
    {"id": "paper_tear", "group": "Editorial Motion", "name": "Paper Tear", "desc": "Deckled paper mask reveal for tactile edits."},
    {"id": "photo_collage", "group": "Editorial Motion", "name": "Photo Collage", "desc": "Tilted polaroid cards fanning cleanly across frame."},
    {"id": "newspaper_reveal", "group": "Editorial Motion", "name": "Newspaper Reveal", "desc": "Headline strip zoom with highlighter sweep."},
    {"id": "sticky_notes", "group": "Editorial Motion", "name": "Sticky Notes", "desc": "Tactile note cards with hand-drawn emphasis."},
    {"id": "document_drop", "group": "Editorial Motion", "name": "Document Drops", "desc": "Layered evidence sheets landing with soft thud."},
    {"id": "redaction_bar", "group": "Editorial Motion", "name": "Redaction Bars", "desc": "Animated black censor/reveal strip over text."},
    {"id": "marker_highlight", "group": "Editorial Motion", "name": "Marker Highlights", "desc": "Translucent highlighter stroke sweeping left-to-right."},
    {"id": "magnifying_glass", "group": "Editorial Motion", "name": "Magnifying Glass", "desc": "Optical circular lens scaling key screenshot details."},
    {"id": "evidence_board", "group": "Editorial Motion", "name": "Evidence Board", "desc": "Connected pins & string lines across clues."},
    {"id": "archival_treatment", "group": "Editorial Motion", "name": "Archival Footage Treatment", "desc": "Subtle film grain, vignette, and warm sepia curve."},
]

PROMPT_CATEGORIES = [
    "AI video editing", "Cinematic storytelling", "3D animation", "Three.js", "GSAP",
    "Remotion", "Motion graphics", "Sound design", "Caption design", "Instagram Reels",
    "YouTube Shorts", "Documentary", "Finance", "Fashion", "Product advertisements",
    "Business marketing", "Educational content", "Devotional storytelling", "AI technology",
    "Personal branding", "Thumbnail creation", "Reference analysis", "Scriptwriting",
    "Voice direction", "Visual effects",
]


def compile_production_prompt(goal: str, *, category: str = "AI video editing", tools: list[str] | None = None) -> dict[str, Any]:
    """Compile a simple user instruction into a 14-section structured creative production prompt."""
    clean_goal = (goal or "Create a clean AI talking-head explainer reel").strip()
    tool_list = tools or ["MotionGuru CLI", "Three.js", "FFmpeg", "Caption Studio"]
    return {
        "title": f"{category}: {clean_goal[:60]}",
        "category": category,
        "compatible_tools": tool_list,
        "role": "Senior Creative Director, Motion Designer, Cinematographer, and Sound Designer",
        "objective": clean_goal,
        "input_requirements": "Raw talking-head or screen video (1080p), clear dialogue track, optional brand colors/logo.",
        "creative_direction": "Maintain clean visual hierarchy on obsidian dark surfaces; deploy graphics only when supporting spoken meaning.",
        "scene_structure": "0-3s Pattern-interrupt Hook -> 3-12s Context & Stakes -> 12-30s Visual Proof -> Payoff + Seamless Loop.",
        "camera_instructions": "Use gentle 2D simulated push-in (1.00 -> 1.10 ease-in-out) on emphasis lines; reserve 3D orbit for WebGL scenes.",
        "lighting": "Balanced key with cool cyan/violet rim separation so foreground presenter stays legible against dark UI layers.",
        "motion_instructions": "Place RotatingGlobe or WorkflowDiagram in negative space / behind presenter; stagger entrances 0.35s ease-out.",
        "sound_design": "Pair UI cards with soft pop/digital_interface, globe with airy whoosh, duck music to -18dB under speech, master -14 LUFS.",
        "caption_instructions": "Active-word highlight inside platform safe margins (y=0.78); fix brand spelling via dictionary.",
        "technical_constraints": "CPU-compatible deterministic rendering; 1080x1920 (9:16) or 1920x1080 (16:9) H.264 yuv420p.",
        "negative_instructions": "Avoid constant zooming, random particles, neon clutter, illegible fast captions, or overwriting source media.",
        "expected_output": "Playable MP4 + editable schema-2.0 project JSON + VIDEO.md production blueprint.",
        "quality_checklist": [
            "Presenter face remains unobstructed throughout",
            "Zero black frames, frozen frames, or audio clipping",
            "Captions remain inside safe margins with strong contrast",
            "Every motion layer enters and exits purposefully",
        ],
    }


def resolve_asset_metaphor(query: str) -> dict[str, Any]:
    """Context-aware semantic resolver for emojis, stickers, icons, and 3D metaphors."""
    import re
    q = (query or "").strip().lower()
    tokens = set(re.findall(r"[a-z0-9]+", q))
    if "claude" in tokens and bool(tokens & {"ai", "anthropic", "tool", "tools", "chatgpt", "code", "agent"}):
        return {"query": query, "resolved": "Claude AI Feature Card", "kind": "brand_card", "disambiguation": "AI assistant context (not weather cloud)", "styles": ["professional", "minimal", "playful"]}
    if "cloud" in tokens and not bool(tokens & {"ai", "anthropic"}):
        return {"query": query, "resolved": "Weather / Cloud Icon", "kind": "svg_icon", "disambiguation": "Atmospheric/storage cloud context", "styles": ["minimal", "playful"]}
    mapping = [
        (("money", "rupee", "cash", "income", "profit"), "Rupee Symbol, Coins & Growth Spark", "sticker"),
        (("growth", "grow", "scale", "rise"), "Rising Line Chart & Growing Sprout", "motion"),
        (("think", "idea", "question", "why"), "Question Mark & Thought Bubble", "sticker"),
        (("success", "win", "award", "trophy"), "Trophy & Subtle Celebration Pulse", "lottie"),
        (("warning", "alert", "danger", "error"), "High-Contrast Alert Triangle", "svg_icon"),
        (("tech", "ai", "cpu", "evolve", "network"), "3D Rotating Globe & Neural Network", "threejs"),
        (("travel", "trip", "flight", "map"), "Animated Route Map & Airplane Pin", "motion"),
        (("career", "job", "resume", "interview"), "Resume Card & Laptop Workspace", "ui"),
    ]
    for keys, label, kind in mapping:
        if tokens & set(keys):
            return {"query": query, "resolved": label, "kind": kind, "disambiguation": "Context matched", "styles": ["professional", "playful", "minimal"]}
    return {"query": query, "resolved": f"Editorial Vector Badge ({query or 'Concept'})", "kind": "svg_icon", "disambiguation": "General visual metaphor", "styles": ["professional", "minimal", "playful"]}


def unified_creative_search(query: str) -> dict[str, Any]:
    """Search across effects, motion, camera, transitions, captions, SFX, prompts, and free tools."""
    q = (query or "").strip().lower()
    tokens = [t for t in q.replace("-", " ").split() if len(t) > 1]

    def _matches(text: str) -> bool:
        if not tokens:
            return True
        low = text.lower()
        return any(t in low for t in tokens)

    # Natural language phrase intent boosters
    results: list[dict[str, Any]] = []
    for m in MOTION_COMPONENTS:
        blob = f"{m['name']} {m['group']} {m['desc']}"
        if _matches(blob) or ("chart" in q and "chart" in m["id"]) or ("paper" in q and "paper" in m["id"]):
            results.append({"type": "motion", "id": m["id"], "title": m["name"], "category": m["group"], "desc": m["desc"], "free": True, "commercial": True, "route": "/motion"})

    for c in CAMERA_PRESETS:
        blob = f"{c['name']} {c['mode']} {c['desc']} {c['use_case']}"
        if _matches(blob) or ("camera" in q and c["id"] in ("push_in", "punch_zoom", "dolly_in", "handheld_sim")):
            results.append({"type": "camera", "id": c["id"], "title": f"{c['name']} ({c['mode']})", "category": "Camera Lab", "desc": c["desc"], "free": True, "commercial": True, "route": "/camera"})

    for tr in TRANSITION_PRESETS:
        if _matches(f"{tr['name']} {tr['context']}"):
            results.append({"type": "transition", "id": tr["id"], "title": tr["name"], "category": "Transitions", "desc": tr["context"], "free": True, "commercial": True, "route": "/transitions"})

    for k, sfx in SFX_CATEGORIES.items():
        if _matches(f"{k} {sfx['group']} {sfx['desc']}") or ("sound" in q and k in ("whoosh", "cinematic_hit", "bass_impact", "money", "logo_reveal")):
            results.append({"type": "sfx", "id": k, "title": f"SFX: {k}", "category": sfx["group"], "desc": sfx["desc"], "free": True, "commercial": True, "route": "/sound"})

    for k, cap in CAPTION_STYLES.items():
        if cap["id"] <= 30 and (_matches(f"{k} {cap['name']}") or ("behind" in q and "behind" in k) or ("telugu" in q and "telugu" in k)):
            results.append({"type": "caption", "id": k, "title": cap["name"], "category": "Caption Lab", "desc": f"Font: {cap['font']}, {cap['words_per_line']} words/line", "free": True, "commercial": True, "route": "/captions"})

    if any(w in q for w in ("globe", "earth", "3d", "neural", "hologram", "stock", "product")):
        results.insert(0, {"type": "3d", "id": "rotating_globe", "title": "Rotating 3D Globe & Neural Connections", "category": "3D Library", "desc": "Three.js & CPU fallback globe with meridian lines and particle arcs.", "free": True, "commercial": True, "route": "/3d"})

    return {
        "query": query,
        "count": len(results),
        "results": results[:36],
        "metaphor": resolve_asset_metaphor(query) if query else None,
    }


def get_initial_prompts() -> list[dict[str, Any]]:
    """Build structured 14-section starter prompts across all 25 Prompt Hub categories."""
    return [compile_production_prompt(f"Direct a high-retention {cat.lower()} video with clear hierarchy", category=cat) for cat in PROMPT_CATEGORIES]
