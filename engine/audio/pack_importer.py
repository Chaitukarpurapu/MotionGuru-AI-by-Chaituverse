"""Pro SFX Pack Extractor & Fast Semantic Indexer (keeps private third-party packs in gitignored sfx_pack/)."""

from __future__ import annotations

import json
import re
import wave
import zipfile
from pathlib import Path
from typing import Any

from .sound_vault import AUDIO_EXTENSIONS

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PACK_DIR = REPO_ROOT / "sfx_pack"
DEFAULT_INDEX_PATH = REPO_ROOT / "data" / "sfx_pack_index.json"

CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("whoosh_impact", ("whoosh impact", "woosh impact", "impact, sub", "wobbler, sub", "hit whoosh", "flash-riser", "flash riser")),
    ("reverse_whoosh", ("reverse", "suction", "rev whoosh")),
    ("whoosh", ("whoosh", "woosh", "swoosh", "whip", "fluid whoosh", "deep whoosh", "fast whoosh")),
    ("riser", ("riser", "rise", "build", "tension", "swell", "buildup", "power up")),
    ("sub_drop", ("sub, drop", "sub drop", "sub_drop", "808", "drop", "boom", "explosions", "explosion")),
    ("cinematic_hit", ("impact", "hit", "slam", "punch", "thud", "wobbler", "crash")),
    ("granular", ("granular", "splash", "warps", "gradient wipe", "transform, move")),
    ("glitch", ("glitch", "flicker", "stutter", "error", "static", "data", "communicationglitch")),
    ("digital_interface", ("sci fi", "sci-fi", "digital", "autofocus", "beep", "ping", "communicator", "alarm")),
    ("notification", ("notification", "notifications", "chime", "bell", "positive", "negative")),
    ("camera_shutter", ("shutter", "camera", "flash")),
    ("keyboard", ("typing", "keyboard", "keystroke", "type & delete", "typewritter", "type")),
    ("click", ("mouse", "click", "clicks", "button", "select", "touch screen", "switch", "tap", "snap", "enter")),
    ("pop", ("pop", "bubble", "bubbles", "sparkle", "shine", "beatbox")),
    ("mechanical", ("gear", "chain", "ratchet", "percussion")),
    ("paper_movement", ("paper", "book", "page")),
    ("comedy", ("cartoon", "cartoonish", "arcade", "boing")),
    ("countdown", ("countdown", "sliding count", "number", "timer", "clock", "ticking")),
    ("money", ("money", "coin", "cash", "change", "register")),
    ("nature", ("water", "wind", "fire", "animals", "rain")),
    ("horn", ("horn", "airhorn", "siren", "vehicles")),
]


def _classify_tags(rel_path: str) -> list[str]:
    low = rel_path.lower().replace("_", " ").replace("-", " ")
    tags: list[str] = []
    for cat, kws in CATEGORY_RULES:
        if any(kw in low for kw in kws):
            tags.append(cat)
    return tags or ["misc_fx"]


def _wav_duration(path: Path) -> float | None:
    if path.suffix.lower() != ".wav":
        return None
    try:
        with wave.open(str(path), "rb") as wf:
            fr = wf.getframerate()
            if fr > 0:
                return round(wf.getnframes() / float(fr), 3)
    except Exception:
        return None
    return None


def extract_sfx_zip(zip_path: Path, pack_root: Path = DEFAULT_PACK_DIR, *, subfolder: str | None = None) -> dict[str, Any]:
    """Safely extract audio assets from a ZIP archive into pack_root without Zip-Slip traversal."""
    zpath = Path(zip_path).resolve()
    if not zpath.is_file():
        raise FileNotFoundError(f"ZIP not found: {zpath}")
    dest_base = (Path(pack_root) / subfolder).resolve() if subfolder else Path(pack_root).resolve()
    dest_base.mkdir(parents=True, exist_ok=True)

    extracted = 0
    skipped = 0
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            raw_parts = [p for p in info.filename.replace("\\", "/").split("/") if p and p not in (".", "..")]
            if not raw_parts:
                continue
            safe_parts = [re.sub(r'[<>:"|?*]', "_", part).strip() or "item" for part in raw_parts]
            ext = Path(safe_parts[-1]).suffix.lower()
            if ext not in AUDIO_EXTENSIONS:
                skipped += 1
                continue
            target = (dest_base / Path(*safe_parts)).resolve()
            if not str(target).startswith(str(dest_base)):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.stat().st_size == info.file_size:
                extracted += 1
                continue
            with zf.open(info, "r") as src_f, open(target, "wb") as dst_f:
                dst_f.write(src_f.read())
            extracted += 1
    return {"zip": str(zpath), "dest": str(dest_base), "extracted": extracted, "skipped_non_audio": skipped}


def build_pack_index(pack_root: Path = DEFAULT_PACK_DIR, index_path: Path = DEFAULT_INDEX_PATH) -> dict[str, Any]:
    """Fast-index local pro audio pack files by tags, folder, extension, and WAV duration."""
    root = Path(pack_root).resolve()
    if not root.is_dir():
        return {"pack_root": str(root), "exists": False, "count": 0, "categories": {}, "items": []}

    items: list[dict[str, Any]] = []
    cat_counts: dict[str, int] = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in AUDIO_EXTENSIONS:
            continue
        rel = str(p.relative_to(root)).replace("\\", "/")
        tags = _classify_tags(rel)
        for t in tags:
            cat_counts[t] = cat_counts.get(t, 0) + 1
        dur = _wav_duration(p)
        items.append({
            "name": p.stem,
            "rel": rel,
            "path": str(p),
            "ext": p.suffix.lower(),
            "size": p.stat().st_size,
            "duration": dur,
            "tags": tags,
        })

    payload = {
        "pack_root": str(root),
        "exists": True,
        "count": len(items),
        "categories": dict(sorted(cat_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "items": items,
    }
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def load_pack_index(index_path: Path = DEFAULT_INDEX_PATH) -> dict[str, Any]:
    if index_path.is_file():
        return json.loads(index_path.read_text(encoding="utf-8"))
    return build_pack_index(DEFAULT_PACK_DIR, index_path)


def search_pro_sfx(
    query: str = "",
    *,
    category: str = "",
    limit: int = 30,
    index_path: Path = DEFAULT_INDEX_PATH,
) -> list[dict[str, Any]]:
    """Rank pro SFX pack matches by filename, category tag, and WAV/FLAC preference."""
    idx = load_pack_index(index_path)
    items = idx.get("items", [])
    tokens = [t for t in re.split(r"[\s,_-]+", query.lower()) if t]
    cat_low = category.strip().lower()
    scored: list[tuple[int, dict[str, Any]]] = []
    for item in items:
        if cat_low and cat_low not in [t.lower() for t in item.get("tags", [])]:
            continue
        hay = f"{item['rel']} {' '.join(item['tags'])}".lower()
        score = sum(4 for tok in tokens if tok in item["name"].lower())
        score += sum(2 for tok in tokens if tok in hay)
        if not tokens:
            score = 2 if any(k in item["rel"] for k in ("RealEstate", "UI", "Rensei", "Trend")) else 1
        if score > 0:
            if item["ext"] in (".wav", ".flac"):
                score += 2
            scored.append((score, item))
    scored.sort(key=lambda pair: (-pair[0], len(pair[1]["name"])))
    return [pair[1] for pair in scored[:limit]]


def resolve_sfx_source(asset_or_query: str, *, prefer_pack: bool = True, pack_dir: Path = DEFAULT_PACK_DIR) -> Path | None:
    """Resolve an explicit path, relative sfx_pack file, or category name to a real file in sfx_pack if available."""
    raw = str(asset_or_query).strip()
    cand = Path(raw)
    if cand.is_file():
        return cand.resolve()
    if pack_dir.is_dir():
        rel_cand = (pack_dir / raw).resolve()
        if str(rel_cand).startswith(str(pack_dir.resolve())) and rel_cand.is_file():
            return rel_cand
    if not prefer_pack or not DEFAULT_INDEX_PATH.is_file():
        return None
    matches = search_pro_sfx(raw.replace("_", " "), limit=5)
    for m in matches:
        p = Path(m["path"])
        if p.is_file():
            return p
    return None
