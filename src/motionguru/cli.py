"""MotionGuru AI CLI: smart cuts, motion graphics, 30 caption styles, 28 SFX, VIDEO.md decoder, NL edit, and QC."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .core import kept_intervals, make_silence_proposals, validate_proposals
from .media import detect_silences, probe, render_intervals


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The decisions document must be a JSON object")
    validate_proposals(data)
    return data


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cmd_analyze(args) -> None:
    source = Path(args.input).resolve()
    meta = probe(source)
    silences = detect_silences(source, meta["duration"], noise_db=args.noise_db, min_duration=args.min_silence) if meta["has_audio"] else []
    proposals = make_silence_proposals(silences, meta["duration"])
    project = {
        "schema_version": 1,
        "source": str(source),
        "duration": round(meta["duration"], 6),
        "has_audio": meta["has_audio"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "proposals": proposals,
    }
    save_json(Path(args.output), project)
    print(f"Video: {source.name} ({meta['duration']:.2f}s)")
    print(f"Proposed cuts: {len(proposals)} (all pending approval)")
    print(f"Review: motionguru review \"{args.output}\"")


def cmd_review(args) -> None:
    path = Path(args.decisions)
    project = load_json(path)
    for proposal in project["proposals"]:
        if proposal["decision"] != "pending":
            continue
        print(f"\n{proposal['id']}: {proposal['start']:.2f}-{proposal['end']:.2f}s — {proposal['reason']}")
        while True:
            decision = input("Cut this segment? [c]ut / [k]eep / [s]kip: ").strip().lower()
            if decision in ("c", "k", "s"):
                break
            print("Enter c, k or s.")
        if decision != "s":
            proposal["decision"] = "cut" if decision == "c" else "keep"
            save_json(path, project)
    pending = sum(p["decision"] == "pending" for p in project["proposals"])
    print(f"Saved decisions: {path}. Pending: {pending}")


def cmd_render(args) -> None:
    source = Path(args.input).resolve()
    output = Path(args.output).resolve()
    document = load_json(Path(args.decisions))
    if source != Path(document["source"]).resolve():
        raise ValueError("Source video differs from analyzed source; rerun analyze")
    actual = probe(source)
    if abs(actual["duration"] - document["duration"]) > 0.05:
        raise ValueError("Source duration has changed; rerun analyze")
    intervals = kept_intervals(document)
    render_intervals(source, output, intervals, actual["has_audio"])
    print(f"Saved edited MP4 to {output}")


def cmd_motion(args):
    from .motion import load_project, render_motion
    project = load_project(Path(args.project))
    result = render_motion(project, Path(args.output), preview=Path(args.preview) if args.preview else None)
    print(json.dumps(result, indent=2))


def cmd_captions(args):
    from .captions import ass_from_segments, json_from_segments, parse_srt, parse_vtt, srt_from_segments, transcribe, burn_ass, vtt_from_segments
    if args.caption_command == "transcribe":
        words = transcribe(Path(args.input), model_name=args.model, language=args.language)
        target = Path(args.output)
        if target.suffix.lower() == ".ass":
            target.write_text(ass_from_segments(words, style=args.style, width=args.width, height=args.height), encoding="utf-8")
        elif target.suffix.lower() == ".vtt":
            target.write_text(vtt_from_segments(words), encoding="utf-8")
        elif target.suffix.lower() == ".json":
            target.write_text(json_from_segments(words, style=args.style, language=args.language or "en"), encoding="utf-8")
        else:
            target.write_text(srt_from_segments(words), encoding="utf-8")
        print(f"Created {len(words)} timed caption segments: {target}")
    elif args.caption_command == "style":
        raw_text = Path(args.input).read_text(encoding="utf-8-sig")
        segments = parse_vtt(raw_text) if Path(args.input).suffix.lower() == ".vtt" else parse_srt(raw_text)
        target = Path(args.output)
        if target.suffix.lower() == ".vtt":
            target.write_text(vtt_from_segments(segments), encoding="utf-8")
        elif target.suffix.lower() == ".json":
            target.write_text(json_from_segments(segments, style=args.style), encoding="utf-8")
        else:
            target.write_text(ass_from_segments(segments, style=args.style, width=args.width, height=args.height), encoding="utf-8")
        print(f"Created {len(segments)} styled captions: {args.output}")
    elif args.caption_command == "burn":
        burn_ass(Path(args.input), Path(args.captions), Path(args.output))
        print(f"Saved captioned video: {args.output}")


def cmd_sfx(args):
    from .audio import generate_sfx
    generate_sfx(args.kind, Path(args.output), duration=args.duration)
    print(f"Created original {args.kind} SFX: {args.output}")


def cmd_mix(args):
    from .audio import mix_audio
    mix_audio(
        Path(args.input),
        Path(args.output),
        music=Path(args.music) if args.music else None,
        sfx=Path(args.sfx) if args.sfx else None,
        music_volume=args.music_volume,
        sfx_volume=args.sfx_volume,
    )
    print(f"Exported audio mix: {args.output}")


def cmd_studio(args):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    from .studio import asset_folder
    directory = asset_folder()
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    print(f"MotionGuru Scene Studio: http://127.0.0.1:{args.port}")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def cmd_doctor(args):
    from engine.security import check_hardware_profile
    print(json.dumps(check_hardware_profile(), indent=2))


def cmd_inspect_media(args):
    from engine.analyzer import analyze_media_bundle
    words = json.loads(Path(args.words).read_text(encoding="utf-8")) if args.words else None
    bundle = analyze_media_bundle(
        Path(args.input),
        output_dir=Path(args.output),
        transcript_words=words,
        language=args.language,
        try_whisper=args.whisper,
    )
    print(json.dumps({"output_dir": str(Path(args.output).resolve()), "scenes": bundle["scenes"]["count"], "entities": len(bundle["semantic"]["entities"])}, indent=2))


def cmd_decode(args):
    from engine.director import decode_video_to_blueprint
    words = json.loads(Path(args.words).read_text(encoding="utf-8")) if args.words else None
    out = Path(args.output)
    res = decode_video_to_blueprint(Path(args.input), output_dir=out, transcript_words=words, language=args.language)
    print(f"Generated VIDEO.md and 8 companion JSON files in {out}")
    print(json.dumps(res["dna"]["measured"], indent=2))


def cmd_director(args):
    from engine.analyzer import analyze_media_bundle
    from engine.director import direct_project
    from engine.timeline import create_project
    src = Path(args.input).resolve()
    words = json.loads(Path(args.words).read_text(encoding="utf-8")) if args.words else None
    analysis = analyze_media_bundle(src, transcript_words=words, language=args.language)
    v = analysis["video"]
    proj = create_project(name=src.stem, source_media=str(src), width=v["width"], height=v["height"], fps=int(round(v["fps"])), duration=v["duration"])
    directed = direct_project(proj, analysis, intensity=args.intensity)
    Path(args.output).write_text(json.dumps(directed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Directed project saved to {args.output} ({len(directed['tracks']['motion_layers'])} layers)")


def cmd_edit_nl(args):
    from engine.director import apply_natural_language_edit
    proj_path = Path(args.project)
    proj = json.loads(proj_path.read_text(encoding="utf-8"))
    res = apply_natural_language_edit(proj, args.instruction)
    out = Path(args.output) if args.output else proj_path
    out.write_text(json.dumps(res["project"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"updated": str(out), "changes": res["applied_changes"]}, indent=2, ensure_ascii=False))


def cmd_autoedit(args):
    from engine.analyzer import analyze_media_bundle
    from engine.director import direct_project
    from engine.quality import run_quality_check
    from engine.rendering import EXPORT_PRESETS, render_project_to_media
    from engine.timeline import create_project

    src = Path(args.input).resolve()
    words = json.loads(Path(args.words).read_text(encoding="utf-8")) if args.words else None
    analysis = analyze_media_bundle(src, transcript_words=words, language=args.language, try_whisper=args.whisper)
    preset_map = {"9:16": "instagram_reels", "16:9": "youtube_landscape", "1:1": "instagram_square", "4:5": "instagram_portrait"}
    preset = EXPORT_PRESETS.get(preset_map.get(args.aspect, "instagram_reels"), EXPORT_PRESETS["instagram_reels"])
    w, h = preset["width"], preset["height"]
    if args.low_spec:
        w, h = (720, 1280) if h > w else (1280, 720)
    proj = create_project(
        name=f"{src.stem}_autoedit",
        source_media=str(src),
        width=w,
        height=h,
        fps=24 if args.low_spec else 30,
        duration=analysis["video"]["duration"],
        performance_mode="low_spec" if args.low_spec else "balanced",
    )
    intensity = "professional" if args.style == "cinematic" else args.style
    directed = direct_project(proj, analysis, intensity=intensity if intensity in ("minimal", "clean", "professional", "dynamic", "cinematic", "high_energy", "experimental") else "professional")
    directed["tracks"]["captions"]["style"] = args.captions
    directed["tracks"]["captions"]["language"] = args.language
    if args.sfx == "off":
        directed["tracks"]["sfx_events"] = []

    out = Path(args.output).resolve()
    render_res = render_project_to_media(directed, out, performance_mode=proj["metadata"]["performance_mode"])
    qc = run_quality_check(out, project=directed)
    proj_out = out.with_suffix(".project.json")
    proj_out.write_text(json.dumps(directed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"render": render_res, "project": str(proj_out), "quality": qc["status"]}, indent=2))


def cmd_quality_check(args):
    from engine.quality import run_quality_check
    proj = json.loads(Path(args.project).read_text(encoding="utf-8")) if args.project else None
    report = run_quality_check(Path(args.video), project=proj, expected_aspect=args.aspect)
    print(json.dumps(report, indent=2))
    if report["status"] == "FAIL":
        raise SystemExit(1)


def cmd_api(args):
    import uvicorn
    uvicorn.run("apps.api.main:app", host=args.host, port=args.port, reload=False)


def cmd_render_html(args):
    from engine.rendering.html_renderer import render_project_html_chromium
    proj = json.loads(Path(args.project).read_text(encoding="utf-8"))
    res = render_project_html_chromium(proj, Path(args.output), fps=args.fps)
    print(json.dumps(res, indent=2))


def cmd_tools(args):
    from engine.media_tools import (
        apply_color_grade,
        clean_voice_audio,
        create_proxy_video,
        generate_contact_sheet,
        normalize_cfr_video,
        reframe_aspect,
    )
    src = Path(args.input)
    out = Path(args.output)
    if args.tool == "cfr":
        res = normalize_cfr_video(src, out, fps=args.fps)
    elif args.tool == "proxy":
        res = create_proxy_video(src, out, max_short_side=args.size)
    elif args.tool == "voice-clean":
        res = clean_voice_audio(src, out)
    elif args.tool == "reframe":
        res = reframe_aspect(src, out, aspect=args.aspect, mode=args.mode)
    elif args.tool == "grade":
        res = apply_color_grade(src, out, grade=args.grade)
    else:
        res = generate_contact_sheet(src, out)
    print(json.dumps(res, indent=2))


def main(argv=None) -> int:
    from .audio import SFX_KINDS
    parser = argparse.ArgumentParser(prog="motionguru", description="MotionGuru AI by Chaituverse — local-first AI video ecosystem")
    sub = parser.add_subparsers(dest="command", required=True)

    analyze = sub.add_parser("analyze", help="Propose silence cuts")
    analyze.add_argument("input")
    analyze.add_argument("--output", required=True)
    analyze.add_argument("--noise-db", type=int, default=-35)
    analyze.add_argument("--min-silence", type=float, default=0.65)
    analyze.set_defaults(func=cmd_analyze)

    review = sub.add_parser("review", help="Approve or keep proposed cuts")
    review.add_argument("decisions")
    review.set_defaults(func=cmd_review)

    render = sub.add_parser("render", help="Export manually approved edits")
    render.add_argument("input")
    render.add_argument("--decisions", required=True)
    render.add_argument("--output", required=True)
    render.set_defaults(func=cmd_render)

    motion = sub.add_parser("motion", help="Render JSON motion scenes as MP4 or PNG")
    motion.add_argument("project")
    motion.add_argument("--output", required=True)
    motion.add_argument("--preview", help="Write one PNG frame instead of rendering video")
    motion.set_defaults(func=cmd_motion)

    captions = sub.add_parser("captions", help="Transcribe, style (30 styles) or burn subtitles")
    caption_sub = captions.add_subparsers(dest="caption_command", required=True)

    transcribe_p = caption_sub.add_parser("transcribe")
    transcribe_p.add_argument("input")
    transcribe_p.add_argument("--output", required=True, help=".srt, .vtt, .ass or .json")
    transcribe_p.add_argument("--model", default="small")
    transcribe_p.add_argument("--language", default=None)
    transcribe_p.add_argument("--style", default="editorial")
    transcribe_p.add_argument("--width", type=int, default=1080)
    transcribe_p.add_argument("--height", type=int, default=1920)
    transcribe_p.set_defaults(func=cmd_captions)

    style_p = caption_sub.add_parser("style")
    style_p.add_argument("input", help="Source .srt or .vtt")
    style_p.add_argument("--output", required=True, help="Destination .ass, .vtt or .json")
    style_p.add_argument("--style", default="editorial")
    style_p.add_argument("--width", type=int, default=1080)
    style_p.add_argument("--height", type=int, default=1920)
    style_p.set_defaults(func=cmd_captions)

    burn_p = caption_sub.add_parser("burn")
    burn_p.add_argument("input", help="Input MP4")
    burn_p.add_argument("--captions", required=True, help="Styled .ass")
    burn_p.add_argument("--output", required=True)
    burn_p.set_defaults(func=cmd_captions)

    sfx = sub.add_parser("sfx", help="Synthesize original SFX WAV across 28 categories")
    sfx.add_argument("kind", choices=SFX_KINDS)
    sfx.add_argument("--duration", type=float, default=None)
    sfx.add_argument("--output", required=True)
    sfx.set_defaults(func=cmd_sfx)

    mix = sub.add_parser("mix", help="Mix voice, music and SFX into a video")
    mix.add_argument("input")
    mix.add_argument("--music")
    mix.add_argument("--sfx")
    mix.add_argument("--music-volume", type=float, default=0.2)
    mix.add_argument("--sfx-volume", type=float, default=0.6)
    mix.add_argument("--output", required=True)
    mix.set_defaults(func=cmd_mix)

    studio = sub.add_parser("studio", help="Launch lightweight local scene preview studio")
    studio.add_argument("--port", type=int, default=8765)
    studio.set_defaults(func=cmd_studio)

    doctor = sub.add_parser("doctor", help="Inspect hardware, FFmpeg, and Python modules")
    doctor.set_defaults(func=cmd_doctor)

    inspect_p = sub.add_parser("inspect-media", help="Generate full analysis/*.json intelligence bundle")
    inspect_p.add_argument("input")
    inspect_p.add_argument("--output", required=True)
    inspect_p.add_argument("--words", help="Optional word timestamps JSON file")
    inspect_p.add_argument("--language", default="tinglish")
    inspect_p.add_argument("--whisper", action="store_true")
    inspect_p.set_defaults(func=cmd_inspect_media)

    decode_p = sub.add_parser("decode", help="Reverse-engineer a video into VIDEO.md + 8 companion JSONs")
    decode_p.add_argument("input")
    decode_p.add_argument("--output", required=True)
    decode_p.add_argument("--words", help="Optional word timestamps JSON file")
    decode_p.add_argument("--language", default="tinglish")
    decode_p.set_defaults(func=cmd_decode)

    dir_p = sub.add_parser("director", help="Generate AI Creative Director timeline from footage")
    dir_p.add_argument("input")
    dir_p.add_argument("--output", required=True)
    dir_p.add_argument("--intensity", default="professional")
    dir_p.add_argument("--words")
    dir_p.add_argument("--language", default="tinglish")
    dir_p.set_defaults(func=cmd_director)

    nl_p = sub.add_parser("edit-nl", help="Apply English/Tinglish natural-language edit to project JSON")
    nl_p.add_argument("project")
    nl_p.add_argument("instruction")
    nl_p.add_argument("--output")
    nl_p.set_defaults(func=cmd_edit_nl)

    auto_p = sub.add_parser("autoedit", help="Full local auto-edit pipeline (analyze -> direct -> render -> QC)")
    auto_p.add_argument("input")
    auto_p.add_argument("--language", default="tinglish")
    auto_p.add_argument("--style", default="cinematic")
    auto_p.add_argument("--captions", default="active_word")
    auto_p.add_argument("--sfx", default="auto")
    auto_p.add_argument("--motion", default="balanced")
    auto_p.add_argument("--aspect", default="9:16")
    auto_p.add_argument("--words", help="Optional word timestamps JSON")
    auto_p.add_argument("--whisper", action="store_true")
    auto_p.add_argument("--low-spec", action="store_true", default=True)
    auto_p.add_argument("--output", required=True)
    auto_p.set_defaults(func=cmd_autoedit)

    qc_p = sub.add_parser("quality-check", help="Run automated video/audio/caption/creative QC")
    qc_p.add_argument("video")
    qc_p.add_argument("--project")
    qc_p.add_argument("--aspect")
    qc_p.set_defaults(func=cmd_quality_check)

    api_p = sub.add_parser("api", help="Start FastAPI backend server")
    api_p.add_argument("--host", default="127.0.0.1")
    api_p.add_argument("--port", type=int, default=8000)
    api_p.set_defaults(func=cmd_api)

    rhtml_p = sub.add_parser("render-html", help="Render schema 2.0 timeline using Chromium HTML5-to-MP4 bridge")
    rhtml_p.add_argument("project")
    rhtml_p.add_argument("--output", required=True)
    rhtml_p.add_argument("--fps", type=int, default=24)
    rhtml_p.set_defaults(func=cmd_render_html)

    tools_p = sub.add_parser("tools", help="Atomic FFmpeg utilities: cfr, proxy, voice-clean, reframe, grade, contact-sheet")
    tools_p.add_argument("tool", choices=["cfr", "proxy", "voice-clean", "reframe", "grade", "contact-sheet"])
    tools_p.add_argument("input")
    tools_p.add_argument("--output", required=True)
    tools_p.add_argument("--fps", type=int, default=30)
    tools_p.add_argument("--size", type=int, default=480)
    tools_p.add_argument("--aspect", default="9:16")
    tools_p.add_argument("--mode", default="crop")
    tools_p.add_argument("--grade", default="cinematic")
    tools_p.set_defaults(func=cmd_tools)

    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"MotionGuru error: {exc}", file=sys.stderr)
        return 1
    except __import__("subprocess").CalledProcessError as exc:
        print(f"FFmpeg failed (exit {exc.returncode}): {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
