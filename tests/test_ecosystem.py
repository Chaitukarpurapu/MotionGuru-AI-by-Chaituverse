"""Comprehensive ecosystem tests: Analysis, 30 Captions, 28 SFX, NL Edits, VIDEO.md Decoder, API, and MP4 Render."""

import json
import shutil
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from engine.analyzer import analyze_media_bundle
from engine.audio import SFX_CATEGORIES, scan_sound_folder, synthesize_sfx
from engine.director import apply_natural_language_edit, decode_video_to_blueprint, direct_project
from engine.quality import run_quality_check
from engine.registry import BRAND_PROFILES, compile_production_prompt, resolve_asset_metaphor, unified_creative_search
from engine.rendering import (
    CAMERA_PRESETS,
    EXPORT_PRESETS,
    TRANSITION_PRESETS,
    create_synthetic_talking_head_fixture,
    render_project_to_media,
)
from engine.timeline import create_project, redo_project, set_layer_lock, set_scene_lock, undo_project
from engine.transcription import (
    CAPTION_STYLES,
    apply_brand_dictionary,
    ass_from_segments,
    json_from_segments,
    parse_vtt,
    render_caption_badge_rgba,
    score_readability,
    vtt_from_segments,
)


def test_thirty_caption_styles_and_multilingual():
    canonical = [k for k, v in CAPTION_STYLES.items() if v["id"] <= 30]
    assert len(canonical) == 30
    fixed = apply_brand_dictionary("chat gpt and anti gravity by chaitu verse")
    assert "ChatGPT" in fixed and "Antigravity" in fixed and "Chaituverse" in fixed

    segs = [{"start": 0.0, "end": 2.4, "text": "ChatGPT ippudu chaala evolve ayindi — తెలుగు", "words": [
        {"w": "ChatGPT", "s": 0.0, "e": 0.6},
        {"w": "ippudu", "s": 0.7, "e": 1.2},
        {"w": "evolve", "s": 1.3, "e": 2.0},
    ]}]
    vtt = vtt_from_segments(segs)
    assert vtt.startswith("WEBVTT")
    assert len(parse_vtt(vtt)) == 1
    assert "Dialogue:" in ass_from_segments(segs, style="active_word")
    assert "readability" in json.loads(json_from_segments(segs))
    assert score_readability(segs)["score"] >= 70
    badge = render_caption_badge_rgba("ChatGPT evolve ayindi", style="glassmorphism", active_word_index=1, width=720, height=1280)
    assert badge.size == (720, 1280)


def test_camera_transition_export_and_brand_registries():
    assert len(CAMERA_PRESETS) == 30
    assert any(c["mode"] == "real_3d" for c in CAMERA_PRESETS)
    assert any(c["mode"] == "2d_simulated" for c in CAMERA_PRESETS)
    assert len(TRANSITION_PRESETS) == 23
    assert len(EXPORT_PRESETS) >= 7
    assert len(BRAND_PROFILES) == 6
    assert compile_production_prompt("Tech ad")["role"]


def test_all_28_sfx_categories_and_duplicate_scan(tmp_path):
    assert len(SFX_CATEGORIES) == 28
    for kind in SFX_CATEGORIES:
        out = tmp_path / f"{kind}.wav"
        synthesize_sfx(kind, out, duration=0.12)
        with wave.open(str(out), "rb") as wf:
            assert wf.getnchannels() == 1
            assert wf.getframerate() == 48000
            assert wf.getnframes() > 4000

    # Duplicate check
    shutil.copyfile(tmp_path / "whoosh.wav", tmp_path / "whoosh_copy.wav")
    scan = scan_sound_folder(tmp_path)
    assert scan["count"] >= 28
    assert len(scan["duplicates"]) == 1


def test_contextual_disambiguation_and_search():
    claude_res = resolve_asset_metaphor("Claude AI automation tool")
    weather_res = resolve_asset_metaphor("heavy rain cloud")
    assert "Claude AI" in claude_res["resolved"]
    assert "Weather" in weather_res["resolved"]
    search = unified_creative_search("rotating globe and stock market chart")
    assert search["count"] > 0


def test_timeline_nl_edits_undo_redo_and_locks():
    proj = create_project(name="NL Test", duration=10.0)
    res1 = apply_natural_language_edit(proj, "5 seconds daggara globe add cheyi.")
    p1 = res1["project"]
    assert any(l["component"] == "RotatingGlobe" and abs(l["start"] - 5.0) < 0.01 for l in p1["tracks"]["motion_layers"])

    res2 = apply_natural_language_edit(p1, "Na face venakala ChatGPT logo pettu.")
    p2 = res2["project"]
    assert any(l["depth"] == "behind_presenter" and "ChatGPT" in l["title"] for l in p2["tracks"]["motion_layers"])

    res3 = apply_natural_language_edit(p2, "Captions konchem professional ga cheyi. Background music volume thagginchu.")
    p3 = res3["project"]
    assert p3["tracks"]["captions"]["style"] == "minimal_pro"
    assert p3["tracks"]["music"]["volume"] < 0.18

    undone = undo_project(p3)
    assert undone["tracks"]["captions"]["style"] != "minimal_pro" or undone["tracks"]["music"]["volume"] >= 0.18
    redone = redo_project(undone)
    assert redone["tracks"]["captions"]["style"] == "minimal_pro"

    # Scene & layer lock protection
    set_scene_lock(redone, "scene_01", True)
    with pytest.raises(ValueError, match="locked"):
        apply_natural_language_edit(redone, "First three seconds energetic ga undali.")
    layer_id = redone["tracks"]["motion_layers"][0]["id"]
    set_layer_lock(redone, layer_id, True)
    with pytest.raises(ValueError, match="locked"):
        from engine.timeline import update_layer
        update_layer(redone, layer_id, {"title": "Blocked"})


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="FFmpeg required")
def test_end_to_end_analysis_decode_render_and_qc(tmp_path):
    src = tmp_path / "synthetic_talk.mp4"
    create_synthetic_talking_head_fixture(src, width=360, height=640, fps=12, duration=4.0)

    words = [
        {"w": "ChatGPT", "s": 0.2, "e": 0.7},
        {"w": "ippudu", "s": 0.8, "e": 1.2},
        {"w": "evolve", "s": 1.3, "e": 1.9},
        {"w": "ayindi.", "s": 2.0, "e": 2.4},
        {"w": "Claude", "s": 2.5, "e": 3.0},
        {"w": "automate", "s": 3.1, "e": 3.8},
    ]
    analysis_dir = tmp_path / "analysis"
    analysis = analyze_media_bundle(src, output_dir=analysis_dir, transcript_words=words, language="tinglish")
    for fname in ("video.json", "audio.json", "transcript.json", "scenes.json", "speaker-tracking.json", "creative-direction.json"):
        assert (analysis_dir / fname).is_file()

    proj = create_project(name="EndToEndDemo", source_media=str(src), width=360, height=640, fps=12, duration=4.0, performance_mode="low_spec")
    directed = direct_project(proj, analysis, intensity="professional")
    assert len(directed["tracks"]["motion_layers"]) >= 3

    out_mp4 = tmp_path / "final_demo.mp4"
    res = render_project_to_media(directed, out_mp4, performance_mode="low_spec")
    assert out_mp4.is_file() and out_mp4.stat().st_size > 5000
    assert res["frames"] >= 40

    qc = run_quality_check(out_mp4, project=directed, expected_aspect="9:16")
    assert qc["status"] in ("PASS", "PASS_WITH_WARNINGS")

    bp_dir = tmp_path / "blueprint"
    decode_video_to_blueprint(out_mp4, output_dir=bp_dir, transcript_words=words, language="tinglish", timeline=directed)
    assert (bp_dir / "VIDEO.md").is_file()
    for comp in ("VIDEO.json", "TIMELINE.json", "ASSETS.json", "AUDIO.json", "CAMERA.json", "CAPTIONS.json", "STYLE.json", "RENDER.json"):
        assert (bp_dir / comp).is_file()


def test_fastapi_endpoints():
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/doctor").status_code == 200
    cat = client.get("/api/catalog").json()
    assert len(cat["caption_styles"]) == 30
    assert len(cat["camera_presets"]) == 30
    assert len(cat["transition_presets"]) == 23
    assert len(cat["sfx_categories"]) == 28
    assert client.get("/api/search?q=globe").json()["count"] > 0
    assert client.get("/api/sfx/whoosh.wav").status_code == 200
    assert len(client.get("/api/brands").json()) == 6
    assert len(client.get("/api/prompts").json()) == 25
    created = client.post("/api/projects", json={"name": "API Test", "duration": 8.0}).json()
    edited = client.post("/api/nl-edit", json={"project": created, "instruction": "5 seconds daggara globe add cheyi."}).json()
    assert len(edited["applied_changes"]) >= 1
    assert client.get("/api/demo-video").status_code == 200


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="FFmpeg required")
def test_media_tools_cfr_proxy_reframe_voice_grade_and_contact_sheet(tmp_path):
    from engine.media_tools import (
        apply_color_grade,
        clean_voice_audio,
        create_proxy_video,
        generate_contact_sheet,
        normalize_cfr_video,
        reframe_aspect,
    )
    from engine.analyzer import probe_video_metadata

    src = tmp_path / "src.mp4"
    create_synthetic_talking_head_fixture(src, width=360, height=640, fps=24, duration=2.0)

    cfr_out = tmp_path / "cfr.mp4"
    assert normalize_cfr_video(src, cfr_out, fps=30, preset="ultrafast")["fps"] == 30
    assert abs(probe_video_metadata(cfr_out)["fps"] - 30.0) < 0.2

    proxy_out = tmp_path / "proxy.mp4"
    p_res = create_proxy_video(src, proxy_out, max_short_side=240)
    assert p_res["meta"]["width"] == 240

    voice_out = tmp_path / "voice.mp4"
    clean_voice_audio(src, voice_out)
    assert voice_out.is_file() and voice_out.stat().st_size > 1000

    wide_out = tmp_path / "wide.mp4"
    r_res = reframe_aspect(src, wide_out, aspect="16:9", mode="blur_pad")
    assert r_res["width"] == 1920 and r_res["height"] == 1080

    grade_out = tmp_path / "grade.mp4"
    apply_color_grade(src, grade_out, grade="cinematic")
    assert grade_out.is_file()

    sheet_out = tmp_path / "sheet.png"
    generate_contact_sheet(src, sheet_out, cols=2, rows=2)
    assert sheet_out.is_file() and sheet_out.stat().st_size > 500


@pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("node") or not Path("apps/web/node_modules/playwright").exists(),
    reason="FFmpeg, Node, and Playwright required",
)
def test_chromium_html_render_backend(tmp_path):
    from engine.rendering.html_renderer import compile_project_to_html, render_project_html_chromium
    from engine.timeline import add_layer

    src = tmp_path / "src_html.mp4"
    create_synthetic_talking_head_fixture(src, width=360, height=640, fps=12, duration=1.5)
    proj = create_project(name="HTML Render Test", source_media=str(src), width=360, height=640, fps=12, duration=1.5)
    proj["transcript"]["words"] = [{"w": "MotionGuru", "s": 0.1, "e": 0.6}, {"w": "HTML5", "s": 0.7, "e": 1.3}]
    add_layer(proj, {
        "type": "threejs", "component": "RotatingGlobe", "title": "Globe",
        "start": 0.1, "end": 1.4, "position": {"x": 0.5, "y": 0.32}, "scale": 0.85,
        "depth": "safe_side_panel", "accent": "#38BDF8",
        "animation": {"entry": "smooth_scale", "exit": "fade_out", "easing": "ease-out"},
    })

    html_doc = compile_project_to_html(proj, transparent_bg=True)
    assert "window.__seekTo" in html_doc

    out_mp4 = tmp_path / "html_rendered.mp4"
    res = render_project_html_chromium(proj, out_mp4, fps=12)
    assert res["backend"] == "chromium_html"
    assert out_mp4.is_file() and out_mp4.stat().st_size > 3000
    qc = run_quality_check(out_mp4, project=proj, expected_aspect="9:16")
    assert qc["status"] in ("PASS", "PASS_WITH_WARNINGS")


def test_stereo_dsp_and_pro_pack_importer_security(tmp_path):
    from engine.audio import build_pack_index, search_pro_sfx

    stereo_wav = tmp_path / "UI 2" / "Whoosh Impact.wav"
    synthesize_sfx("cinematic_hit", stereo_wav, duration=0.35, stereo=True)
    with wave.open(str(stereo_wav), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getframerate() == 48000

    idx_path = tmp_path / "pack_idx.json"
    idx = build_pack_index(tmp_path, idx_path)
    assert idx["count"] == 1
    assert idx["categories"]["whoosh_impact"] == 1
    hits = search_pro_sfx("whoosh impact", index_path=idx_path)
    assert len(hits) == 1 and hits[0]["name"] == "Whoosh Impact"

    client = TestClient(app)
    r_pack = client.get("/api/sfx/pack?q=whoosh")
    assert r_pack.status_code == 200
    r_bad = client.get("/api/sfx/pack/stream?rel=../../secret.txt")
    assert r_bad.status_code in (400, 404)


def test_fluxo_caption_presets_3d_emoji_and_skills_nl_and_html():
    from engine.rendering.html_renderer import compile_project_to_html

    client = TestClient(app)
    cat = client.get("/api/catalog").json()
    assert len(cat["signature_caption_presets"]) == 16

    proj = create_project(name="3D Skills + Emojis", duration=10.0)
    res = apply_natural_language_edit(proj, "Use script duo captions. Add 3d rocket emoji at 1.5s. Add 3d phone skill at 3.0s.")
    p2 = res["project"]
    assert p2["tracks"]["captions"]["style"] == "script_duo"
    assert any(l["component"] == "ThreeDEmoji" and l.get("emoji") == "🚀" for l in p2["tracks"]["motion_layers"])
    assert any(l["component"] == "Phone3D" for l in p2["tracks"]["motion_layers"])

    html = compile_project_to_html(p2, transparent_bg=True)
    assert "draw3DEmoji" in html and "mg-phone3d" in html and "script_duo" in html


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="FFmpeg required")
def test_spring_syllable_pipe_renderer_cursor_morph_and_plugin(tmp_path):
    from engine.rendering import render_cursor_morph_widget, render_project_pipe_chromium, render_project_still_chromium
    from engine.timeline import add_layer, damped_spring
    from engine.transcription import syllable_spread_timings

    # Spring converges toward 1.0 with slight underdamped overshoot
    assert damped_spring(0.0) == 0.0
    assert 0.9 < damped_spring(0.25) < 1.15
    assert abs(damped_spring(2.0) - 1.0) < 0.01

    ts = syllable_spread_timings("MotionGuru Tinglish caption test.", start_sec=0.2, end_sec=2.2)
    assert len(ts["words"]) == 4 and len(ts["segments"]) >= 1

    plugin_meta = json.loads(Path(".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    assert plugin_meta["name"] == "motionguru-ai-by-chaituverse"
    assert Path("skills/01-caption-tinglish-didone/SKILL.md").is_file()
    assert Path("google_flow_prompts/01-caption-tinglish-didone/prompt.md").is_file()

    # Pure Pillow/NumPy rawvideo Cursor Morph UI render (small resolution for fast CI check)
    cm_mp4 = tmp_path / "cm_test.mp4"
    res_cm = render_cursor_morph_widget(cm_mp4, size=360, fps=12, duration=1.5)
    assert cm_mp4.is_file() and cm_mp4.stat().st_size > 2000 and res_cm["frames"] == 18

    # Still + zero-disk image2pipe Chromium render if Chrome & Playwright present
    if shutil.which("node") and Path("apps/web/node_modules/playwright").exists():
        proj = create_project(name="Pipe CI", width=360, height=640, fps=12, duration=1.0)
        add_layer(proj, {"type": "threejs", "component": "Phone3D", "title": "Pipe", "start": 0.1, "end": 0.9, "position": {"x": 0.5, "y": 0.4}, "scale": 0.8})
        still_png = tmp_path / "still.png"
        render_project_still_chromium(proj, still_png, timestamp_sec=0.4)
        assert still_png.is_file() and still_png.stat().st_size > 500
        pipe_mp4 = tmp_path / "pipe.mp4"
        res_pipe = render_project_pipe_chromium(proj, pipe_mp4, fps=12)
        assert res_pipe["backend"] == "chromium_pipe" and pipe_mp4.is_file() and pipe_mp4.stat().st_size > 2000

