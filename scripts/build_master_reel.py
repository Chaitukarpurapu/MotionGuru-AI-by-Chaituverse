"""Stitch 1.mp4, 2.mp4, 3.mp4 + Three.js 3D Studio CTA into a CapCut/HyperFrames/ShotCraft-grade 30s Reel."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.analyzer import analyze_media_bundle
from engine.director import decode_video_to_blueprint
from engine.media_tools import generate_contact_sheet
from engine.quality import run_quality_check
from engine.rendering import render_project_pipe_chromium
from engine.segmentation import extract_presenter_matte_video
from engine.timeline import add_layer, create_project
from engine.transcription import ass_from_segments, srt_from_segments, syllable_spread_timings, vtt_from_segments

CLIP_1 = Path(os.environ.get("MOTIONGURU_CLIP1", str(REPO_ROOT / "raw" / "1.mp4")))
CLIP_2 = Path(os.environ.get("MOTIONGURU_CLIP2", str(REPO_ROOT / "raw" / "2.mp4")))
CLIP_3 = Path(os.environ.get("MOTIONGURU_CLIP3", str(REPO_ROOT / "raw" / "3.mp4")))
OUT_DIR = REPO_ROOT / "examples" / "complete-30s-ai-reel"


def _build_timeline_segments() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build exact speech-aligned phrase segments synced to measured 0.2s RMS envelopes across all 4 scenes."""
    specs: list[tuple[str, float, float, str, int]] = [
        # Scene 1: Skydiving + Behind-Presenter Eluru GeoMap (0.00 – 7.10s; trims hallucinated tail)
        ("AI ippudu entha evolve ayindho thelusa?", 0.35, 2.50, "script_duo", 6),
        ("Nenu Eluru lo intlo koorchoni", 2.85, 4.65, "script_duo", 6),
        ("direct ga sky lo", 4.70, 5.65, "script_duo", 4),
        ("nunchi meetho matladtunna.", 5.66, 6.95, "script_duo", 4),
        # Scene 2: Studio Desk Contrast + Physical Insert + Rewind Cut (7.10 – 16.70s)
        ("Normal ga oka 40-sec reel", 7.30, 9.10, "mint_pop", 5),
        ("edit cheyadaniki 4 hrs padtundi.", 9.12, 11.08, "mint_pop", 5),
        ("Kaani MotionGuru lo oka prompt isthe,", 11.20, 13.30, "mint_pop", 6),
        ("3D skills, pro sound effects", 13.38, 15.05, "mint_pop", 5),
        ("anni auto ga set avtay.", 15.08, 16.65, "mint_pop", 5),
        # Scene 3: Sunset Rooftop 3D Proof (16.70 – 26.70s)
        ("Ikkada choodandi—", 16.72, 17.75, "paper_tags", 3),
        ("Tinglish dual-font captions,", 17.85, 19.35, "paper_tags", 4),
        ("floating 3D phone mockups,", 19.45, 20.80, "script_duo", 5),
        ("glossy 3D emojis,", 20.85, 22.30, "script_duo", 4),
        ("and cinema whoosh impacts,", 22.35, 23.85, "script_duo", 5),
        ("anni oka normal Windows laptop", 23.95, 25.35, "mint_pop", 5),
        ("lo free ga render avtunnayi.", 25.38, 26.68, "mint_pop", 5),
        # Scene 4: Three.js 3D Monolith Floor CTA (26.70 – 30.00s)
        ("Comment GURU for repo link!", 27.15, 29.85, "script_duo", 5),
    ]
    segments: list[dict[str, Any]] = []
    all_words: list[dict[str, Any]] = []
    for text, s0, e0, style_id, chunk_lim in specs:
        res = syllable_spread_timings(text, start_sec=s0, end_sec=e0, max_words_per_chunk=chunk_lim)
        for seg in res["segments"]:
            seg["style"] = style_id
            segments.append(seg)
        all_words.extend(res["words"])
    return segments, all_words


def build_master_reel(c1: Path, c2: Path, c3: Path, out_dir: Path) -> dict[str, Any]:
    for p in (c1, c2, c3):
        if not Path(p).is_file():
            raise FileNotFoundError(f"Missing clip: {p}")
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-master-") as tmp:
        tmp_dir = Path(tmp)
        p1, p2, p3, p4 = tmp_dir / "c1.mp4", tmp_dir / "c2.mp4", tmp_dir / "c3.mp4", tmp_dir / "cta.mp4"
        stitched = tmp_dir / "stitched_raw.mp4"
        matte_mp4 = tmp_dir / "presenter_matte.mp4"

        # Preprocess each clip: CapCut-style sharpening + crisp contrast grade + gentle motivated push-in + clean stitch tail fade
        clip_specs = [
            (c1, p1, 7.10, "1.0+0.008*t"),       # subtle forward tension over skydiving
            (c2, p2, 9.60, "1.0+0.006*t"),       # progressive push into MotionGuru workflow
            (c3, p3, 10.00, "1.0+0.007*t"),      # clean rooftop push keeping full ending word
        ]
        for src, dst, dur, zoom_expr in clip_specs:
            fade_st = max(0.1, dur - 0.06)
            vf = (
                f"fps=24,scale=w=trunc(iw*({zoom_expr})/2)*2:h=-2:eval=frame,"
                f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,"
                f"unsharp=5:5:0.80:5:5:0.35,eq=contrast=1.06:saturation=1.09:brightness=0.01"
            )
            subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                    "-i", str(src), "-t", f"{dur:.3f}",
                    "-vf", vf,
                    "-af", f"highpass=f=85,afftdn=nf=-24,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={fade_st:.3f}:d=0.06",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", str(dst),
                ],
                check=True,
            )

        # Clean 3.30s dark obsidian backdrop plate for real Three.js Studio3DStage CTA
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-f", "lavfi", "-i", "color=c=#060913:s=720x1280:r=24:d=3.30",
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000:d=3.30",
                "-vf", "setsar=1",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(p4),
            ],
            check=True,
        )

        # Concat all 4 parts cleanly into a single 30.0s master source
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(p1), "-i", str(p2), "-i", str(p3), "-i", str(p4),
                "-filter_complex", "[0:v][0:a][1:v][1:a][2:v][2:a][3:v][3:a]concat=n=4:v=1:a=1[v][a]",
                "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(stitched),
            ],
            check=True,
        )

        # Extract temporally smoothed MediaPipe neural presenter matte during Eluru GeoMap window (2.60 - 7.08s)
        matte_info = extract_presenter_matte_video(
            stitched,
            matte_mp4,
            width=720,
            height=1280,
            fps=24,
            duration=30.0,
            intervals=[(2.60, 7.08)],
            allow_download=True,
        )
        use_matte = matte_mp4 if matte_info.get("enabled") else None

        segments, words = _build_timeline_segments()
        project = create_project(
            name="MotionGuru 30s Pro CapCut + ShotCraft + Three.js Reel",
            source_media=str(stitched),
            width=720,
            height=1280,
            fps=24,
            duration=30.0,
            brand_id="chaituverse",
            performance_mode="balanced",
        )
        project["transcript"] = {"language": "tinglish", "words": words, "segments": segments}
        project["scenes"] = [
            {"id": "scene_01", "name": "Skydiving Hook + Eluru Behind-Presenter Map", "start": 0.0, "end": 7.10, "locked": False},
            {"id": "scene_02", "name": "Studio Contrast + Physical Insert + Rewind Cut", "start": 7.10, "end": 16.70, "locked": False},
            {"id": "scene_03", "name": "Rooftop 3D Proof", "start": 16.70, "end": 26.70, "locked": False},
            {"id": "scene_04", "name": "Three.js Monolith Floor CTA", "start": 26.70, "end": 30.00, "locked": False},
        ]
        project["tracks"]["captions"] = {
            "style": "script_duo",
            "language": "tinglish",
            "y": 0.78,
            "safe_zone": True,
            "keywords": ["AI", "evolve", "Eluru", "MotionGuru", "3D", "GURU"],
            "segments": segments,
        }

        # HyperFrames vertical micro-telemetry margins across the full reel
        add_layer(project, {
            "id": "edge_meta", "type": "motion", "component": "EdgeMicroCredit",
            "title": "CHAITUVERSE • MOTIONGURU AI",
            "subtitle": "THREEJS + SHOTCRAFTS + CAPCUT ENGINE",
            "start": 0.20, "end": 29.85,
            "position": {"x": 0.50, "y": 0.50}, "accent": "#38BDF8", "depth": "safe_margin",
        })

        # Scene 1: Real Three.js Chrome 3D Title + Behind-Presenter Eluru GeoMap + Behind Typography
        add_layer(project, {
            "id": "s1_metal", "type": "threejs", "component": "MetalType3D",
            "title": "AI EVOLVE", "finish": "chrome", "start": 0.35, "end": 2.45,
            "position": {"x": 0.50, "y": 0.11}, "scale": 0.88, "accent": "#38BDF8", "depth": "safe_top_zone",
        })
        add_layer(project, {
            "id": "s1_mindblown", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "🤯", "title": "Mind Blown", "start": 1.05, "end": 2.45,
            "position": {"x": 0.81, "y": 0.24}, "scale": 0.86, "accent": "#F59E0B", "depth": "safe_side_panel",
        })
        add_layer(project, {
            "id": "s1_behind_type", "type": "motion", "component": "BehindTypeMask",
            "title": "ELURU", "start": 2.65, "end": 7.05,
            "position": {"x": 0.50, "y": 0.175}, "scale": 1.05, "accent": "#38BDF8",
            "depth": "behind_presenter" if use_matte else "safe_top_zone",
        })
        add_layer(project, {
            "id": "s1_eluru_map", "type": "motion", "component": "GeoMapPin",
            "title": "ELURU, AP", "coords": "16.71°N  81.09°E",
            "start": 2.65, "end": 7.05,
            "position": {"x": 0.50, "y": 0.44}, "pin_x": 0.77, "pin_y": 0.34,
            "width_frac": 0.88, "height_frac": 0.40,
            "accent": "#F43F5E",
            "depth": "behind_presenter" if use_matte else "safe_side_panel",
        })
        add_layer(project, {
            "id": "s1_alt", "type": "motion", "component": "AltitudeCounter",
            "title": "SKY ALTITUDE", "from_val": 0, "to_val": 12400, "unit": "FT",
            "start": 4.45, "end": 7.05, "position": {"x": 0.24, "y": 0.11}, "accent": "#8B5CF6", "depth": "safe_sky_left",
        })

        # Scene 2: Studio Contrast -> Editorial Physical Paper Insert -> Rewind Cut -> RackFocus MotionGuru
        add_layer(project, {
            "id": "s2_paper", "type": "editorial", "component": "PhysicalInsert",
            "kicker": "MANUAL TIMELINE", "title": "4 HRS / REEL", "subtitle": "Keyframes + captions + SFX",
            "start": 7.45, "end": 11.00, "position": {"x": 0.22, "y": 0.20}, "scale": 0.86, "tilt": -4.0, "depth": "safe_side_panel",
        })
        add_layer(project, {
            "id": "s2_rewind", "type": "transition", "component": "RewindGlitchCut",
            "title": "<< AUTO-EDIT", "start": 11.02, "end": 11.38,
            "position": {"x": 0.50, "y": 0.14}, "accent": "#EF4444", "depth": "full_frame",
        })
        add_layer(project, {
            "id": "s2_rack", "type": "motion", "component": "RackFocusCard",
            "kicker": "1 PROMPT -> AUTOMATED", "title": "MOTIONGURU AI",
            "start": 11.42, "end": 16.55, "position": {"x": 0.73, "y": 0.15}, "accent": "#34D399", "depth": "safe_side_panel",
        })
        add_layer(project, {
            "id": "s2_bolt", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "⚡", "title": "Fast AI", "start": 13.38, "end": 16.55,
            "position": {"x": 0.19, "y": 0.23}, "scale": 0.86, "accent": "#FACC15", "depth": "safe_side_panel",
        })

        # Scene 3: Sunset Rooftop 3D Proof
        add_layer(project, {
            "id": "s3_phone", "type": "threejs", "component": "Phone3D",
            "title": "MotionGuru 3D", "subtitle": "Script Duo + Pro FX",
            "start": 19.35, "end": 22.35, "position": {"x": 0.20, "y": 0.22}, "scale": 0.72, "accent": "#38BDF8", "depth": "safe_sky_left",
        })
        add_layer(project, {
            "id": "s3_rocket", "type": "sticker", "component": "ThreeDEmoji",
            "emoji": "🚀", "title": "Rocket", "start": 20.85, "end": 23.85,
            "position": {"x": 0.81, "y": 0.21}, "scale": 0.88, "accent": "#38BDF8", "depth": "safe_sky_right",
        })
        add_layer(project, {
            "id": "s3_wave", "type": "motion", "component": "AudioWaveformBar",
            "title": "SFX WAVEFORM", "start": 22.35, "end": 23.85,
            "position": {"x": 0.80, "y": 0.34}, "accent": "#38BDF8", "depth": "safe_side_panel",
        })
        add_layer(project, {
            "id": "s3_cpu", "type": "motion", "component": "HudBadge",
            "kicker": "WINDOWS LAPTOP", "title": "FREE LOCAL RENDER",
            "start": 24.00, "end": 26.60, "position": {"x": 0.50, "y": 0.085}, "accent": "#34D399", "depth": "safe_top_zone",
        })

        # Scene 4: 3d-type-v1.mp4 Style Real Three.js Mirror-Floor Studio Monolith End-Card
        add_layer(project, {
            "id": "s4_stage3d", "type": "threejs", "component": "Studio3DStage",
            "title": "GURU", "finish": "chrome", "theme": "emerald", "bg_alpha": 0.98,
            "start": 26.70, "end": 29.98, "position": {"x": 0.50, "y": 0.45}, "scale": 1.0, "accent": "#34D399", "depth": "full_frame",
        })
        add_layer(project, {
            "id": "s4_cta_card", "type": "threejs", "component": "SkillCard3D",
            "kicker": "CHAITUVERSE // MIT OPEN SOURCE", "title": "Comment GURU", "subtitle": "Full GitHub Studio + Recipes + SFX",
            "start": 26.85, "end": 29.95, "position": {"x": 0.50, "y": 0.22}, "scale": 0.96, "accent": "#8B5CF6", "depth": "safe_top_zone",
        })

        # Choreographed Pro SFX Pack Cues synced cleanly to hits, rewind cut, & Eluru pin lock
        project["tracks"]["sfx_events"].extend([
            {"asset": "SFX Rensei uses the most/Granular, Button, Select (22).wav", "fallback": "click", "time": 0.35, "volume": 0.28},
            {"asset": "UI 2/Clicks/Pop Flash.wav", "fallback": "pop", "time": 1.05, "trim": 0.65, "fade_out": 0.25, "volume": 0.28},
            {"asset": "UI 2/wooshes/Whoosh Impact.wav", "fallback": "cinematic_hit", "time": 2.45, "trim": 1.45, "fade_out": 0.55, "volume": 0.36},
            {"asset": "SFX Rensei uses the most/Sliding Count Audio Extracted.wav", "fallback": "mechanical", "time": 2.75, "volume": 0.38},
            {"asset": "SFX Pack/Whoosh/ES_Whip_Whoosh_Swoosh_1_-_SFX_Producer.mp3", "fallback": "whoosh", "time": 7.05, "volume": 0.45},
            {"asset": "SFX Rensei uses the most/Glitch, Flicker, Text (2).wav", "fallback": "glitch", "time": 11.02, "trim": 0.45, "fade_out": 0.12, "volume": 0.38},
            {"asset": "SFX Rensei uses the most/Enter.wav", "fallback": "notification", "time": 11.40, "trim": 0.65, "fade_out": 0.20, "volume": 0.32},
            {"asset": "SFX Rensei uses the most/Granular, Button, Select (22).wav", "fallback": "click", "time": 13.40, "volume": 0.28},
            {"asset": "SFX Pack/Whoosh/ES_Whoosh_Reverse_3_-_SFX_Producer.mp3", "fallback": "reverse_whoosh", "time": 15.65, "trim": 1.10, "fade_in": 0.20, "fade_out": 0.15, "volume": 0.38},
            {"asset": "UI 2/Clicks/Pop Flash.wav", "fallback": "pop", "time": 19.35, "trim": 0.65, "fade_out": 0.25, "volume": 0.30},
            {"asset": "UI 2/wooshes/Whoosh Impact.wav", "fallback": "cinematic_hit", "time": 22.35, "trim": 1.35, "fade_out": 0.50, "volume": 0.36},
            {"asset": "SFX Rensei uses the most/Impact, Sub, Drop.wav", "fallback": "sub_drop", "time": 23.75, "trim": 1.05, "fade_out": 0.50, "volume": 0.24},
            {"asset": "SFX Pack/Whoosh/ES_Whip_Whoosh_Swoosh_1_-_SFX_Producer.mp3", "fallback": "whoosh", "time": 26.65, "volume": 0.48},
            {"asset": "SFX Rensei uses the most/Impact, Sub, Drop.wav", "fallback": "bass_impact", "time": 26.82, "trim": 1.25, "fade_out": 0.45, "volume": 0.46},
            {"asset": "UI/Sparkle.mp3", "fallback": "logo_reveal", "time": 27.15, "trim": 1.40, "fade_out": 0.45, "volume": 0.50},
        ])

        out_mp4 = out_dir / "output_master_reel.mp4"
        render_info = render_project_pipe_chromium(project, out_mp4, fps=24, matte_video=use_matte)
        qc = run_quality_check(out_mp4, project=project, expected_aspect="9:16")
        contact_png = out_dir / "contact_sheet.png"
        generate_contact_sheet(out_mp4, contact_png, cols=5, rows=3)

        analysis = analyze_media_bundle(stitched, transcript_words=words, language="tinglish")
        decode_video_to_blueprint(out_mp4, output_dir=out_dir, transcript_words=words, language="tinglish", timeline=project)

    portable = json.loads(json.dumps(project))
    portable["source_media"][0]["path"] = "1.mp4 + 2.mp4 + 3.mp4"
    (out_dir / "project.json").write_text(json.dumps(portable, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "qc_report.json").write_text(json.dumps(qc, indent=2) + "\n", encoding="utf-8")
    (out_dir / "captions.srt").write_text(srt_from_segments(segments), encoding="utf-8")
    (out_dir / "captions.vtt").write_text(vtt_from_segments(segments), encoding="utf-8")
    (out_dir / "captions.ass").write_text(ass_from_segments(segments, style="script_duo"), encoding="utf-8")
    (out_dir / "analysis").mkdir(parents=True, exist_ok=True)
    (out_dir / "analysis" / "video.json").write_text(json.dumps(analysis["video"], indent=2) + "\n", encoding="utf-8")

    return {"output": str(out_mp4), "contact_sheet": str(contact_png), "matte": matte_info, "render": render_info, "qc": qc}


def main() -> None:
    parser = argparse.ArgumentParser(description="Stitch & render complete 30s CapCut+ShotCraft+Three.js MotionGuru Reel")
    parser.add_argument("--clip1", default=str(CLIP_1))
    parser.add_argument("--clip2", default=str(CLIP_2))
    parser.add_argument("--clip3", default=str(CLIP_3))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    args = parser.parse_args()
    res = build_master_reel(Path(args.clip1), Path(args.clip2), Path(args.clip3), Path(args.out_dir))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
