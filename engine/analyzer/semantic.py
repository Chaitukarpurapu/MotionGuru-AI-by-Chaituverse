"""Semantic, entity, emotional context, and visual opportunity extraction."""

from __future__ import annotations

import re
from typing import Any

KNOWN_ENTITIES = {
    "chatgpt": {"category": "ai_assistant", "label": "ChatGPT", "disambiguation": "AI model by OpenAI"},
    "claude": {"category": "ai_assistant", "label": "Claude", "disambiguation": "AI assistant by Anthropic (not weather cloud)"},
    "antigravity": {"category": "ai_ide", "label": "Google Antigravity", "disambiguation": "Agentic AI IDE (not physics anti-gravity)"},
    "motionguru": {"category": "video_platform", "label": "MotionGuru AI", "disambiguation": "Chaituverse AI video editing ecosystem"},
    "chaituverse": {"category": "brand", "label": "Chaituverse", "disambiguation": "Creator brand"},
    "three.js": {"category": "tech_3d", "label": "Three.js", "disambiguation": "3D WebGL library"},
    "ffmpeg": {"category": "tech_video", "label": "FFmpeg", "disambiguation": "Multimedia encoding CLI"},
}

STOPWORDS = set(
    "the a an and or but so to of in on at for with is are was were be been it this that these those "
    "you your i we they he she as by from not do does did have has had will would can could just very "
    "really about into than then there here what when which who how also more most some any all out up "
    "ippudu chaala laanti tho mana kuda ga lo ni nu".split()
)

CONCEPT_VISUALS = {
    "evolve": ("RotatingGlobe", "threejs", "Global evolution / AI scale metaphor"),
    "global": ("RotatingGlobe", "threejs", "Worldwide scale visualization"),
    "world": ("RotatingGlobe", "threejs", "World / Earth visualization"),
    "automate": ("WorkflowDiagram", "motion", "Animated connected automation workflow"),
    "automatic": ("WorkflowDiagram", "motion", "Animated connected automation workflow"),
    "workflow": ("WorkflowDiagram", "motion", "Step-by-step node graph"),
    "money": ("StatCounter", "motion", "Financial metric & counter card"),
    "rupee": ("StatCounter", "motion", "Currency emphasis card"),
    "growth": ("GrowthLineChart", "chart", "Rising trend curve"),
    "chart": ("GrowthLineChart", "chart", "Animated chart"),
    "code": ("CodeEditorCard", "ui", "Syntax-highlighted code editor window"),
    "edit": ("TimelinePreviewCard", "ui", "Multitrack edit demonstration"),
    "video": ("TimelinePreviewCard", "ui", "Video frame breakdown"),
}


def analyze_transcript_semantics(
    words: list[dict[str, Any]],
    *,
    duration: float,
    visual: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Extract entities, keywords, emotion, story arc, and grounded visual opportunities."""
    full_text = " ".join(w["w"] for w in words).strip()
    low_text = full_text.lower()

    entities: list[dict[str, Any]] = []
    seen_entities: set[str] = set()
    keywords: list[str] = []
    seen_kw: set[str] = set()
    opportunities: list[dict[str, Any]] = []

    for w in words:
        clean = re.sub(r"[^\w.]+", "", w["w"]).lower()
        if not clean:
            continue
        if clean in KNOWN_ENTITIES and clean not in seen_entities:
            meta = KNOWN_ENTITIES[clean]
            seen_entities.add(clean)
            entities.append({
                "term": w["w"],
                "normalized": meta["label"],
                "category": meta["category"],
                "disambiguation": meta["disambiguation"],
                "timestamp": w["s"],
                "confidence": 0.94,
            })
            opportunities.append({
                "trigger_word": w["w"],
                "timestamp": w["s"],
                "component": "BrandFeatureCard",
                "layer_type": "logo",
                "title": meta["label"],
                "subtitle": meta["disambiguation"],
                "reason": f"Introduce authorized/clean card when '{meta['label']}' is spoken",
                "confidence": 0.9,
            })
        if clean in CONCEPT_VISUALS:
            comp, ltype, reason = CONCEPT_VISUALS[clean]
            opportunities.append({
                "trigger_word": w["w"],
                "timestamp": w["s"],
                "component": comp,
                "layer_type": ltype,
                "title": comp,
                "reason": reason,
                "confidence": 0.84,
            })
        if clean not in STOPWORDS and len(clean) >= 4 and clean not in seen_kw:
            seen_kw.add(clean)
            keywords.append(clean)

    # Disambiguate "cloud" vs "Claude" using surrounding context
    if "cloud" in low_text:
        ai_ctx = any(k in low_text for k in ("ai", "anthropic", "chatgpt", "antigravity", "tool", "code", "agent"))
        disambig = "AI / compute cloud context" if ai_ctx else "Atmospheric weather cloud"
        opportunities.append({
            "trigger_word": "cloud",
            "timestamp": next((w["s"] for w in words if "cloud" in w["w"].lower()), 0.0),
            "component": "CloudComputeCard" if ai_ctx else "WeatherCloudBadge",
            "layer_type": "motion",
            "reason": disambig,
            "confidence": 0.78,
        })

    emotion = "educational_energetic" if any(k in low_text for k in ("evolve", "automate", "ai", "fast", "new")) else "conversational"
    hook = " ".join(w["w"] for w in words[:8]) if words else "Visual opener (no spoken transcript provided)"
    cta = " ".join(w["w"] for w in words[-8:]) if len(words) > 8 else ""

    recommended_zone = (
        (visual or {}).get("speaker_tracking", {}).get("recommended_graphic_zone", "top_right")
    )

    return {
        "main_subject": entities[0]["normalized"] if entities else (keywords[0] if keywords else "Video footage"),
        "keywords": keywords[:12],
        "entities": entities,
        "emotional_context": emotion,
        "story_progression": [
            {"stage": "hook", "start": 0.0, "end": round(min(duration, 3.0), 2), "summary": hook},
            {"stage": "core_explanation", "start": round(min(duration, 3.0), 2), "end": round(max(3.0, duration * 0.8), 2), "summary": "Key concepts & tool explanation"},
            {"stage": "payoff_cta", "start": round(max(0.0, duration * 0.8), 2), "end": round(duration, 2), "summary": cta or "Closing takeaway"},
        ],
        "hook": hook,
        "educational_value": "Demonstrates spoken concepts with timed visual anchors" if entities or keywords else "Visual storytelling",
        "call_to_action": cta,
        "recommended_negative_space": recommended_zone,
        "creative_opportunities": opportunities,
        "confidence": 0.86 if words else 0.4,
    }
