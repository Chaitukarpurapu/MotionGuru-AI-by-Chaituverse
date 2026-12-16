"""MotionGuru AI FastAPI Backend: SQLite state, background render queue, NL editing, Search, QC, and Sound Vault."""

from __future__ import annotations

import json
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from engine.analyzer import analyze_media_bundle
from engine.audio import SFX_CATEGORIES, load_pack_index, scan_sound_folder, search_pro_sfx, synthesize_sfx
from engine.audio.pack_importer import DEFAULT_PACK_DIR
from engine.director import (
    EDITING_INTENSITIES,
    apply_natural_language_edit,
    decode_video_to_blueprint,
    direct_project,
)
from engine.quality import run_quality_check
from engine.registry import (
    BRAND_PROFILES,
    MOTION_COMPONENTS,
    PROMPT_CATEGORIES,
    compile_production_prompt,
    get_initial_prompts,
    resolve_asset_metaphor,
    unified_creative_search,
)
from engine.rendering import (
    CAMERA_PRESETS,
    EXPORT_PRESETS,
    PERFORMANCE_MODES,
    TRANSITION_PRESETS,
    create_synthetic_talking_head_fixture,
    render_project_to_media,
)
from engine.rendering.html_renderer import render_project_html_chromium
from engine.media_tools import (
    apply_color_grade,
    clean_voice_audio,
    create_proxy_video,
    generate_contact_sheet,
    normalize_cfr_video,
    reframe_aspect,
)
from engine.security import MAX_UPLOAD_BYTES, check_hardware_profile, safe_resolve_path, validate_upload_filename
from engine.timeline import create_project, redo_project, set_layer_lock, set_scene_lock, undo_project
from engine.transcription import (
    CAPTION_STYLES,
    SUPPORTED_LANGUAGES,
    ass_from_segments,
    json_from_segments,
    score_readability,
    srt_from_segments,
    vtt_from_segments,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("MOTIONGURU_DATA_DIR", str(REPO_ROOT / "data")))
DB_PATH = Path(os.environ.get("MOTIONGURU_DB_PATH", str(DATA_DIR / "motionguru.db")))
UPLOAD_DIR = DATA_DIR / "uploads"
EXPORT_DIR = DATA_DIR / "exports"
SFX_CACHE_DIR = DATA_DIR / "sfx_cache"


def _ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    SFX_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _db() -> sqlite3.Connection:
    _ensure_dirs()
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            payload TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS render_jobs (
            id TEXT PRIMARY KEY,
            project_id TEXT,
            status TEXT NOT NULL,
            progress INTEGER NOT NULL,
            output_path TEXT,
            error TEXT,
            quality_report TEXT,
            updated_at TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS brands (
            id TEXT PRIMARY KEY,
            payload TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS prompts (
            id TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            payload TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS favorites (
            key TEXT PRIMARY KEY,
            kind TEXT NOT NULL,
            payload TEXT NOT NULL
        )"""
    )
    conn.commit()
    return conn


def _seed_defaults() -> None:
    conn = _db()
    if conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0] == 0:
        for b in BRAND_PROFILES:
            conn.execute("INSERT INTO brands (id, payload) VALUES (?, ?)", (b["id"], json.dumps(b)))
    if conn.execute("SELECT COUNT(*) FROM prompts").fetchone()[0] == 0:
        for idx, p in enumerate(get_initial_prompts(), 1):
            pid = f"prompt_{idx:02d}"
            p["id"] = pid
            conn.execute("INSERT INTO prompts (id, category, payload) VALUES (?, ?, ?)", (pid, p["category"], json.dumps(p)))
    conn.commit()
    conn.close()


_seed_defaults()

app = FastAPI(
    title="MotionGuru AI by Chaituverse API",
    version="1.0.0",
    description="Local-first AI video analysis, Creative Director, 30 Caption Styles, 28 SFX, VIDEO.md decoder, and CPU-first rendering.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "http://127.0.0.1:3010",
        "http://localhost:3010",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProjectCreateReq(BaseModel):
    name: str = "New MotionGuru Edit"
    width: int = 1080
    height: int = 1920
    fps: int = 30
    duration: float = 10.0
    source_media: str | None = None
    brand_id: str = "chaituverse"
    performance_mode: str = "low_spec"


class NLEditReq(BaseModel):
    project: dict[str, Any]
    instruction: str


class LockReq(BaseModel):
    project: dict[str, Any]
    target_id: str
    locked: bool


class RenderReq(BaseModel):
    project: dict[str, Any]
    preset: str = "instagram_reels"
    format: str = "mp4"
    performance_mode: str = "low_spec"
    backend: str = "cpu_pillow"


class MediaToolReq(BaseModel):
    source_path: str
    aspect: str = "9:16"
    mode: str = "crop"
    grade: str = "cinematic"
    fps: int = 30


class DecodeReq(BaseModel):
    source_path: str | None = None
    language: str = "tinglish"
    words: list[dict[str, Any]] | None = None


class CaptionPreviewReq(BaseModel):
    text: str
    style: str = "active_word"
    language: str = "tinglish"
    export_format: str = "ass"


class PromptCompileReq(BaseModel):
    goal: str
    category: str = "AI video editing"
    tools: list[str] | None = None


class FavoriteReq(BaseModel):
    key: str
    kind: str
    payload: dict[str, Any]


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "product": "MotionGuru AI by Chaituverse", "local_first": True}


@app.get("/api/doctor")
def doctor() -> dict[str, Any]:
    return check_hardware_profile()


@app.get("/api/catalog")
def catalog() -> dict[str, Any]:
    return {
        "caption_styles": [
            {"id": k, **v} for k, v in CAPTION_STYLES.items() if v.get("id", 99) <= 30
        ],
        "signature_caption_presets": [
            {"id": k, **v} for k, v in CAPTION_STYLES.items() if 40 <= v.get("id", 0) <= 60
        ],
        "languages": SUPPORTED_LANGUAGES,
        "camera_presets": CAMERA_PRESETS,
        "transition_presets": TRANSITION_PRESETS,
        "sfx_categories": [{"id": k, **v} for k, v in SFX_CATEGORIES.items()],
        "motion_components": MOTION_COMPONENTS,
        "export_presets": EXPORT_PRESETS,
        "performance_modes": PERFORMANCE_MODES,
        "editing_intensities": EDITING_INTENSITIES,
        "prompt_categories": PROMPT_CATEGORIES,
    }


@app.get("/api/search")
def search(q: str = Query("", description="Natural language query")) -> dict[str, Any]:
    return unified_creative_search(q)


@app.get("/api/assets/metaphor")
def asset_metaphor(q: str = Query(..., min_length=1)) -> dict[str, Any]:
    return resolve_asset_metaphor(q)


@app.post("/api/captions/export")
def export_captions(req: CaptionPreviewReq) -> dict[str, Any]:
    tokens = req.text.split()
    dur = max(1.5, len(tokens) * 0.42)
    step = dur / max(1, len(tokens))
    words = [{"w": t, "s": round(i * step, 3), "e": round((i + 1) * step, 3)} for i, t in enumerate(tokens)]
    segs = [{"start": 0.0, "end": round(dur, 3), "text": req.text, "words": words}]
    fmt = req.export_format.lower()
    if fmt == "srt":
        content = srt_from_segments(segs)
    elif fmt == "vtt":
        content = vtt_from_segments(segs)
    elif fmt == "json":
        content = json_from_segments(segs, style=req.style, language=req.language)
    else:
        content = ass_from_segments(segs, style=req.style)
    return {"format": fmt, "style": req.style, "readability": score_readability(segs), "content": content}


@app.get("/api/sfx")
def list_sfx(folder: str | None = None) -> dict[str, Any]:
    local_scan = scan_sound_folder(safe_resolve_path(folder)) if folder else None
    return {
        "categories": [{"id": k, **v} for k, v in SFX_CATEGORIES.items()],
        "local_folder": local_scan,
        "google_drive_configured": bool(os.environ.get("GOOGLE_DRIVE_CLIENT_ID")),
    }


@app.get("/api/sfx/pack")
def list_pro_pack_sfx(q: str = "", category: str = "", limit: int = Query(36, ge=1, le=200)) -> dict[str, Any]:
    idx = load_pack_index()
    matches = search_pro_sfx(q, category=category, limit=limit)
    enriched = [
        {
            "name": m["name"],
            "rel": m["rel"],
            "ext": m["ext"],
            "duration": m.get("duration"),
            "size": m.get("size"),
            "tags": m.get("tags", []),
            "stream_url": f"/api/sfx/pack/stream?rel={quote(m['rel'])}",
        }
        for m in matches
    ]
    return {
        "exists": bool(idx.get("exists")),
        "count": idx.get("count", 0),
        "categories": idx.get("categories", {}),
        "items": enriched,
    }


@app.get("/api/sfx/pack/stream")
def stream_pro_pack_sfx(rel: str = Query(..., min_length=1)):
    if not DEFAULT_PACK_DIR.is_dir():
        raise HTTPException(status_code=404, detail="Local sfx_pack folder not initialized")
    try:
        target = safe_resolve_path(DEFAULT_PACK_DIR / rel, DEFAULT_PACK_DIR)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid SFX path") from exc
    if not target.is_file():
        raise HTTPException(status_code=404, detail="SFX file not found")
    return FileResponse(path=str(target), filename=target.name)


@app.get("/api/sfx/{kind}.wav")
def get_sfx_wav(kind: str, duration: float | None = None, stereo: bool = True) -> Response:
    _ensure_dirs()
    out = SFX_CACHE_DIR / f"{kind}{'_st' if stereo else ''}.wav"
    try:
        synthesize_sfx(kind, out, duration=duration, stereo=stereo)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(content=out.read_bytes(), media_type="audio/wav")


@app.get("/api/brands")
def get_brands() -> list[dict[str, Any]]:
    conn = _db()
    rows = conn.execute("SELECT payload FROM brands ORDER BY id").fetchall()
    conn.close()
    return [json.loads(r["payload"]) for r in rows]


@app.put("/api/brands/{brand_id}")
def save_brand(brand_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    payload["id"] = brand_id
    conn = _db()
    conn.execute("INSERT OR REPLACE INTO brands (id, payload) VALUES (?, ?)", (brand_id, json.dumps(payload)))
    conn.commit()
    conn.close()
    return payload


@app.get("/api/prompts")
def list_prompts() -> list[dict[str, Any]]:
    conn = _db()
    rows = conn.execute("SELECT payload FROM prompts ORDER BY id").fetchall()
    conn.close()
    return [json.loads(r["payload"]) for r in rows]


@app.post("/api/prompts/compile")
def compile_prompt(req: PromptCompileReq) -> dict[str, Any]:
    return compile_production_prompt(req.goal, category=req.category, tools=req.tools)


@app.get("/api/projects")
def list_projects() -> list[dict[str, Any]]:
    conn = _db()
    rows = conn.execute("SELECT id, name, payload, updated_at FROM projects ORDER BY updated_at DESC").fetchall()
    conn.close()
    return [{"id": r["id"], "name": r["name"], "updated_at": r["updated_at"], "project": json.loads(r["payload"])} for r in rows]


@app.post("/api/projects")
def save_new_project(req: ProjectCreateReq) -> dict[str, Any]:
    proj = create_project(
        name=req.name,
        width=req.width,
        height=req.height,
        fps=req.fps,
        duration=req.duration,
        source_media=req.source_media,
        brand_id=req.brand_id,
        performance_mode=req.performance_mode,
    )
    conn = _db()
    conn.execute("INSERT OR REPLACE INTO projects (id, name, payload, updated_at) VALUES (?, ?, ?, ?)", (proj["id"], proj["name"], json.dumps(proj), proj["updated_at"]))
    conn.commit()
    conn.close()
    return proj


@app.put("/api/projects/{project_id}")
def update_saved_project(project_id: str, proj: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    proj["id"] = project_id
    proj["updated_at"] = now
    conn = _db()
    conn.execute("INSERT OR REPLACE INTO projects (id, name, payload, updated_at) VALUES (?, ?, ?, ?)", (project_id, proj.get("name", project_id), json.dumps(proj), now))
    conn.commit()
    conn.close()
    return proj


@app.post("/api/upload")
async def upload_media(file: UploadFile = File(...)) -> dict[str, Any]:
    _ensure_dirs()
    clean_name = validate_upload_filename(file.filename or "upload.mp4")
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Upload exceeds configured max upload size")
    saved_name = f"{uuid.uuid4().hex[:8]}_{clean_name}"
    dst = safe_resolve_path(UPLOAD_DIR / saved_name, UPLOAD_DIR)
    dst.write_bytes(content)
    return {
        "path": str(dst),
        "filename": clean_name,
        "saved_name": saved_name,
        "stream_url": f"/api/media/{saved_name}",
        "bytes": len(content),
    }


@app.get("/api/media/{filename}")
def stream_media(filename: str):
    _ensure_dirs()
    clean = validate_upload_filename(filename)
    target = safe_resolve_path(UPLOAD_DIR / clean, UPLOAD_DIR)
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(path=str(target), filename=target.name)


@app.get("/api/demo-video")
def stream_demo_video():
    demo = REPO_ROOT / "examples" / "ai-technology-demo" / "output_demo.mp4"
    if not demo.is_file():
        raise HTTPException(status_code=404, detail="Demo MP4 not built yet")
    return FileResponse(path=str(demo), media_type="video/mp4", filename="output_demo.mp4")


@app.post("/api/tools/reframe")
def api_reframe(req: MediaToolReq) -> dict[str, Any]:
    _ensure_dirs()
    src = safe_resolve_path(req.source_path)
    out = EXPORT_DIR / f"reframe_{uuid.uuid4().hex[:8]}.mp4"
    res = reframe_aspect(src, out, aspect=req.aspect, mode=req.mode)
    res["download_url"] = f"/api/exports/{out.name}"
    return res


@app.post("/api/tools/voice-clean")
def api_voice_clean(req: MediaToolReq) -> dict[str, Any]:
    _ensure_dirs()
    src = safe_resolve_path(req.source_path)
    out = EXPORT_DIR / f"voice_{uuid.uuid4().hex[:8]}.mp4"
    res = clean_voice_audio(src, out)
    res["download_url"] = f"/api/exports/{out.name}"
    return res


@app.post("/api/tools/grade")
def api_grade(req: MediaToolReq) -> dict[str, Any]:
    _ensure_dirs()
    src = safe_resolve_path(req.source_path)
    out = EXPORT_DIR / f"grade_{uuid.uuid4().hex[:8]}.mp4"
    res = apply_color_grade(src, out, grade=req.grade)
    res["download_url"] = f"/api/exports/{out.name}"
    return res


@app.post("/api/tools/cfr")
def api_cfr(req: MediaToolReq) -> dict[str, Any]:
    _ensure_dirs()
    src = safe_resolve_path(req.source_path)
    out = EXPORT_DIR / f"cfr_{uuid.uuid4().hex[:8]}.mp4"
    res = normalize_cfr_video(src, out, fps=req.fps)
    res["download_url"] = f"/api/exports/{out.name}"
    return res


@app.get("/api/exports/{filename}")
def download_export_file(filename: str):
    _ensure_dirs()
    clean = validate_upload_filename(filename)
    target = safe_resolve_path(EXPORT_DIR / clean, EXPORT_DIR)
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Export file not found")
    return FileResponse(path=str(target), filename=target.name)


@app.post("/api/nl-edit")
def nl_edit(req: NLEditReq) -> dict[str, Any]:
    try:
        return apply_natural_language_edit(req.project, req.instruction)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/timeline/undo")
def timeline_undo(project: dict[str, Any]) -> dict[str, Any]:
    try:
        return undo_project(project)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/timeline/redo")
def timeline_redo(project: dict[str, Any]) -> dict[str, Any]:
    try:
        return redo_project(project)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/timeline/lock-scene")
def timeline_lock_scene(req: LockReq) -> dict[str, Any]:
    return set_scene_lock(req.project, req.target_id, req.locked)


@app.post("/api/timeline/lock-layer")
def timeline_lock_layer(req: LockReq) -> dict[str, Any]:
    return set_layer_lock(req.project, req.target_id, req.locked)


@app.post("/api/decode")
def decode_video(req: DecodeReq) -> dict[str, Any]:
    _ensure_dirs()
    if req.source_path:
        src = safe_resolve_path(req.source_path)
    else:
        src = UPLOAD_DIR / "demo_reference_fixture.mp4"
        if not src.is_file():
            create_synthetic_talking_head_fixture(src, width=720, height=1280, fps=24, duration=8.0)
    words = req.words or [
        {"w": "ChatGPT", "s": 0.3, "e": 0.9},
        {"w": "ippudu", "s": 1.0, "e": 1.4},
        {"w": "chaala", "s": 1.5, "e": 1.9},
        {"w": "evolve", "s": 2.0, "e": 2.6},
        {"w": "ayindi.", "s": 2.7, "e": 3.2},
        {"w": "Claude", "s": 3.5, "e": 4.0},
        {"w": "and", "s": 4.1, "e": 4.3},
        {"w": "Antigravity", "s": 4.4, "e": 5.1},
        {"w": "tools", "s": 5.2, "e": 5.6},
        {"w": "automate", "s": 5.9, "e": 6.6},
        {"w": "cheyochu.", "s": 6.7, "e": 7.4},
    ]
    res = decode_video_to_blueprint(src, transcript_words=words, language=req.language)
    return {"video_md": res["video_md"], "dna": res["dna"], "companions": res["companions"]}


@app.post("/api/analyze")
def analyze_video(req: DecodeReq) -> dict[str, Any]:
    _ensure_dirs()
    src = safe_resolve_path(req.source_path) if req.source_path else (UPLOAD_DIR / "demo_reference_fixture.mp4")
    if not src.is_file():
        create_synthetic_talking_head_fixture(src, width=720, height=1280, fps=24, duration=8.0)
    analysis = analyze_media_bundle(src, transcript_words=req.words, language=req.language)
    proj = create_project(
        name=src.stem,
        source_media=str(src),
        width=analysis["video"]["width"],
        height=analysis["video"]["height"],
        fps=int(round(analysis["video"]["fps"])),
        duration=analysis["video"]["duration"],
    )
    directed = direct_project(proj, analysis, intensity="professional")
    return {"analysis": analysis, "directed_project": directed}


def _run_render_job(job_id: str, project: dict[str, Any], out_path: Path, perf_mode: str, backend: str) -> None:
    conn = _db()
    try:
        conn.execute("UPDATE render_jobs SET status=?, progress=?, updated_at=? WHERE id=?", ("rendering", 25, datetime.now(timezone.utc).isoformat(), job_id))
        conn.commit()
        if backend == "chromium_html":
            render_project_html_chromium(project, out_path)
        else:
            render_project_to_media(project, out_path, performance_mode=perf_mode)
        qc = run_quality_check(out_path, project=project)
        conn.execute(
            "UPDATE render_jobs SET status=?, progress=?, output_path=?, quality_report=?, updated_at=? WHERE id=?",
            ("completed", 100, str(out_path), json.dumps(qc), datetime.now(timezone.utc).isoformat(), job_id),
        )
        conn.commit()
    except Exception as exc:
        conn.execute(
            "UPDATE render_jobs SET status=?, progress=?, error=?, updated_at=? WHERE id=?",
            ("failed", 0, str(exc), datetime.now(timezone.utc).isoformat(), job_id),
        )
        conn.commit()
    finally:
        conn.close()


@app.post("/api/render")
def start_render(req: RenderReq) -> dict[str, Any]:
    _ensure_dirs()
    job_id = f"job_{uuid.uuid4().hex[:10]}"
    ext = req.format.lower().lstrip(".")
    if ext not in ("mp4", "webm", "gif"):
        ext = "mp4"
    out_path = EXPORT_DIR / f"{job_id}.{ext}"
    now = datetime.now(timezone.utc).isoformat()
    conn = _db()
    conn.execute(
        "INSERT INTO render_jobs (id, project_id, status, progress, output_path, error, quality_report, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (job_id, req.project.get("id"), "queued", 5, str(out_path), None, None, now),
    )
    conn.commit()
    conn.close()
    t = threading.Thread(target=_run_render_job, args=(job_id, req.project, out_path, req.performance_mode, req.backend), daemon=True)
    t.start()
    return {"job_id": job_id, "status": "queued", "progress": 5, "backend": req.backend}


@app.get("/api/render/{job_id}")
def render_status(job_id: str) -> dict[str, Any]:
    conn = _db()
    row = conn.execute("SELECT * FROM render_jobs WHERE id=?", (job_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Render job not found")
    return {
        "job_id": row["id"],
        "status": row["status"],
        "progress": row["progress"],
        "output_path": row["output_path"],
        "download_url": f"/api/render/{job_id}/download" if row["status"] == "completed" else None,
        "error": row["error"],
        "quality_report": json.loads(row["quality_report"]) if row["quality_report"] else None,
    }


@app.get("/api/render/{job_id}/download")
def download_render(job_id: str):
    conn = _db()
    row = conn.execute("SELECT output_path, status FROM render_jobs WHERE id=?", (job_id,)).fetchone()
    conn.close()
    if row is None or row["status"] != "completed" or not row["output_path"]:
        raise HTTPException(status_code=404, detail="Rendered file unavailable")
    p = Path(row["output_path"])
    if not p.is_file():
        raise HTTPException(status_code=404, detail="Rendered file missing on disk")
    return FileResponse(path=str(p), filename=p.name)


@app.get("/api/favorites")
def list_favorites() -> list[dict[str, Any]]:
    conn = _db()
    rows = conn.execute("SELECT key, kind, payload FROM favorites ORDER BY key").fetchall()
    conn.close()
    return [{"key": r["key"], "kind": r["kind"], **json.loads(r["payload"])} for r in rows]


@app.post("/api/favorites")
def save_favorite(req: FavoriteReq) -> dict[str, Any]:
    conn = _db()
    conn.execute("INSERT OR REPLACE INTO favorites (key, kind, payload) VALUES (?, ?, ?)", (req.key, req.kind, json.dumps(req.payload)))
    conn.commit()
    conn.close()
    return {"saved": req.key}


@app.delete("/api/favorites/{key}")
def delete_favorite(key: str) -> dict[str, Any]:
    conn = _db()
    conn.execute("DELETE FROM favorites WHERE key=?", (key,))
    conn.commit()
    conn.close()
    return {"deleted": key}
