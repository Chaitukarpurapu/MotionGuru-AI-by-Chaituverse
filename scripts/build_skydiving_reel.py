"""Analyze an uploaded IG Reel / AI video, generate VIDEO.md + blueprints, and render a MotionGuru AI edit."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from engine.analyzer import analyze_media_bundle
from engine.director import decode_video_to_blueprint
from engine.media_tools import generate_contact_sheet
from engine.quality import run_quality_check
from engine.rendering.html_renderer import render_project_html_chromium
from engine.timeline import add_layer, create_project
from engine.transcription import ass_from_segments, srt_from_segments, vtt_from_segments

DEFAULT_SOURCE = Path(os.environ.get("MOTIONGURU_SKYDIVING_SOURCE", str(Path(__file__).resolve().parents[1] / "raw" / "skydiving.mp4")))
OUT_DIR = Path(__file__).resolve().parents[1] / "examples" / "skydiving-ai-reel"

# Timing verified from 0.2s RMS waveform envelope + 2fps contact sheet inspection
WORDS: list[dict[str, Any]] = [
    {"w": "AI", "s": 0.60, "e": 0.90},
    {"w": "entha", "s": 0.90, "e": 1.20},
    {"w": "develop", "s": 1.20, "e": 1.65},
    {"w": "ayindho", "s": 1.65, "e": 2.00},
    {"w": "thelusaa?", "s": 2.00, "e": 2.38},
    {"w": "Nenu", "s": 3.40, "e": 3.72},
    {"w": "Eluru", "s": 3.72, "e": 4.02},
    {"w": "lo", "s": 4.02, "e": 4.22},
    {"w": "intlo", "s": 4.22, "e": 4.55},
    {"w": "koorchoni...", "s": 4.55, "e": 5.05},
    {"w": "Aakasam", "s": 6.15, "e": 6.65},
    {"w": "lo", "s": 6.65, "e": 6.85},
    {"w": "nunchi", "s": 6.85, "e": 7.25},
    {"w": "meetho", "s": 7.80, "e": 8.15},
    {"w": "maatlauthunna.", "s": 8.15, "e": 8.80},
]

SEGMENTS: list[dict[str, Any]] = [
    {"start": 0.55, "end": 2.42, "text": "AI entha develop ayindho thelusaa?", "words": WORDS[0:5]},
    {"start": 3.35, "end": 5.10, "text": "Nenu Eluru lo intlo koorchoni...", "words": WORDS[5:10]},
    {"start": 6.10, "end": 7.30, "text": "Aakasam lo nunchi", "words": WORDS[10:13]},
    {"start": 7.75, "end": 8.95, "text": "meetho maatlauthunna.", "words": WORDS[13:15]},
]


def _append_skydiving_breakdown(base_md: str, qc: dict[str, Any] | None = None) -> str:
    extra = """
---

# Reverse-Engineered Production Breakdown (Skydiving AI Reel)

## Source Provenance & Observed Signals
- **[MEASURED] Stream Specs:** `720x1280` (`9:16` vertical), `24.0 fps` constant frame rate (`240` video frames, `10.00s` video / `10.03s` AAC audio), `48 kHz` stereo, `~3.22 Mb/s` H.264 High (`avc1`).
- **[MEASURED] Raw Audio Levels:** Mean `-19.1 dBFS`, Peak `-3.0 dBFS` (wind bed rises slightly between phrases, cleanly separable with an `85 Hz` high-pass filter + gentle `afftdn`).
- **[OBSERVED] Generation Provenance:** Container handler metadata carries `ISO Media file produced by Google Inc.` and a bottom-right sparkle watermark, indicating a generative AI video source (Veo / Gemini video generation) with synchronized Telugu dialogue + camera rig motion.

## Shot-by-Shot & Camera Choreography
| Window | Framing | Camera Trajectory | Spoken Telugu / Tinglish | Energy / RMS Window |
|---|---|---|---|---|
| `0.0s – 2.2s` | Chest/Head Tight Close-Up (`CU`) | Locked stabilized eye-level lens on presenter face against golden clouds | *"AI entha develop ayindho thelusaa?"* (`0.60s–2.38s`) | Peak `0.221` at `0.8s` |
| `2.2s – 5.8s` | Dynamic Pull-Out to Full-Body Wide (`WS`) | Rapid ease-out virtual gimbal dolly-out revealing skydiving harness, open sky, arms spread & subtle city terrain below bottom-left cloud gaps | *"Nenu Eluru lo intlo koorchoni..."* (`3.40s–5.05s`) | Pause breath `2.4–3.2s` (`0.02–0.03`), Peak `0.217` at `3.8s` |
| `5.8s – 8.8s` | Wide Hold -> Smooth Dolly-In (`CU`) | Quick gesture beat (`~5.5s–6.0s`) followed by accelerated forward push-in back to upper chest framing | *"Aakasam lo nunchi / meetho maatlauthunna."* (`6.15s–8.80s`) | Breath gap `7.2–7.7s`, Peak `0.187` at `6.4s` |
| `8.8s – 10.0s` | Warm Close-Up Hold | Micro-handheld settle while smiling and chuckling into lens | Natural laugh (`9.0s–9.45s`) | RMS `0.070–0.088` |

## Negative Space & Safe Layer Placement
- **Close-Up Shots (`0.0s–2.5s`, `7.5s–10.0s`):** Head fills `y = 15%–60%`; black jumpsuit fills bottom center (`60%–100%`), providing high contrast for `active_word` white + `#38BDF8` cyan captions inside `y = 74%–84%`.
- **Wide Shot (`3.0s–6.5s`):** Presenter & outstretched arms occupy `y = 22%–72%`; upper sky corners (`y = 9%–18%`) remain completely open for `LocationPinCard` (`Eluru, AP · At Home`) and `AltitudeCounter` (`0 -> 12,400 FT`).

## AI Generative Recreation Prompt (Vertical 9:16 Single-Take Hook)
```text
Vertical 9:16 continuous single-take video of an expressive young South Asian male creator wearing a black skydiving jumpsuit and parachute harness suspended mid-air above warm golden sunset clouds.

[0s-2.2s] Tight eye-level chest close-up, confident smile, speaking directly to camera with crisp lip sync.
[2.2s-5.6s] Smooth dynamic virtual gimbal pull-back revealing full body hovering above dense sunset cumulus clouds and distant town lights far below while arms spread wide in excitement.
[5.6s-8.8s] Fluid push-in back to close-up as wind ripples fabric naturally.
[8.8s-10s] Warm laugh hold. Warm golden rim light on hair and shoulders, soft shallow atmospheric depth, photorealistic cinematography, 24fps.
```

## Instagram 4-Part "Impossible Location" Trend Blueprint (For Your 4-Reel Series)
To turn this single format into a **4-part Instagram Trend Series** with consistent **MotionGuru AI** identity:
1. **Reel 01 — Skydiving Above Home (`examples/skydiving-ai-reel`):** Pull-out above golden sunset clouds (`LocationPinCard: Eluru, AP` -> `AltitudeCounter: 12,400 FT`).
2. **Reel 02 — Cockpit / Jet Wing Above Storms:** Tight visor close-up pulling out to cockpit/clouds (`hud` airspeed counter `0 -> 580 KTS`, `whoosh` + `mechanical` SFX).
3. **Reel 03 — Snowy Himalayan Ridge at Sunrise:** Hook close-up pulling back via drone reveal across ridge (`LocationPinCard: Sitting in Bedroom` -> `ELEV: 18,200 FT`).
4. **Reel 04 — Deep-Sea Bioluminescent Trench Dive:** Glass visor reflection pulling back into glowing underwater canyon (`DEPTH: -3,400 M`, `sub_drop` + `sci_fi` SFX).
"""
    if qc is not None:
        extra += f"\n## Verified Post-Render Quality Check\n- **QC Status:** `{qc.get('status')}`\n- **Passed Checks:** `{len(qc.get('passed', []))}` (`Warnings: {len(qc.get('warnings', []))}`, `Failures: {len(qc.get('failures', []))}`)\n"
    return base_md + extra


def build_skydiving_reel(source_path: Path, out_dir: Path) -> dict[str, Any]:
    src = Path(source_path).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source video not found: {src}")
    out_dir.mkdir(parents=True, exist_ok=True)
    analysis_dir = out_dir / "analysis"
    analysis_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-sky-") as tmp:
        tmp_dir = Path(tmp)
        cleaned_src = tmp_dir / "cleaned_voice_src.mp4"
        # Gentle wind-rumble suppression without harming genuine skydiving atmosphere
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(src),
                "-c:v", "copy",
                "-af", "highpass=f=90,afftdn=nf=-25",
                "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(cleaned_src),
            ],
            check=True,
        )

        # Run full MotionGuru analyzer on original clip
        analysis = analyze_media_bundle(src, transcript_words=WORDS, language="tinglish")
        analysis["transcript"]["segments"] = SEGMENTS
        for key, filename in [
            ("video", "video.json"),
            ("audio", "audio.json"),
            ("transcript", "transcript.json"),
            ("scenes", "scenes.json"),
            ("speaker_tracking", "speaker-tracking.json"),
        ]:
            (analysis_dir / filename).write_text(json.dumps(analysis[key], indent=2) + "\n", encoding="utf-8")

        # Build Schema 2.0 project referencing cleaned source audio
        project = create_project(
            name="Skydiving AI Reel — MotionGuru AI Edit",
            source_media=str(cleaned_src),
            width=720,
            height=1280,
            fps=24,
            duration=10.0,
            brand_id="chaituverse",
            performance_mode="balanced",
        )
        project["transcript"] = analysis["transcript"]
        project["scenes"] = analysis["scenes"]["boundaries"]
        project["tracks"]["captions"] = {
            "style": "active_word",
            "language": "tinglish",
            "y": 0.78,
            "safe_zone": True,
            "keywords": ["AI", "develop", "Eluru", "Aakasam"],
            "segments": SEGMENTS,
        }
        project["tracks"]["camera_events"] = [
            {"id": "cam_pullout", "preset": "dolly_out", "mode": "source_baked", "start": 2.2, "end": 5.8, "note": "Source single-take pullback CU -> WS"},
            {"id": "cam_pushin", "preset": "push_in", "mode": "source_baked", "start": 5.8, "end": 8.4, "note": "Source single-take push-in WS -> CU"},
        ]

        # Intentional HUD & telemetry graphics strictly in verified negative sky space
        add_layer(project, {
            "id": "hud_hook", "type": "motion", "component": "HudBadge",
            "kicker": "CHAITUVERSE // REEL LAB", "title": "AI REALITY CHECK",
            "start": 0.4, "end": 2.35, "position": {"x": 0.50, "y": 0.085}, "accent": "#38BDF8",
            "depth": "safe_top_zone", "sound": {"asset": "pop", "offset": 0.05},
        })
        add_layer(project, {
            "id": "wave_hook", "type": "motion", "component": "AudioWaveformBar",
            "start": 0.5, "end": 2.35, "position": {"x": 0.50, "y": 0.14}, "accent": "#38BDF8",
            "depth": "safe_top_zone",
        })
        add_layer(project, {
            "id": "pin_eluru", "type": "motion", "component": "LocationPinCard",
            "kicker": "GPS ORIGIN", "title": "Eluru, AP (At Home)",
            "start": 2.55, "end": 5.75, "position": {"x": 0.30, "y": 0.095}, "accent": "#F59E0B",
            "depth": "safe_sky_left", "sound": {"asset": "notification", "offset": 0.2},
        })
        add_layer(project, {
            "id": "alt_counter", "type": "motion", "component": "AltitudeCounter",
            "title": "LIVE ALTITUDE", "from_val": 0, "to_val": 12400, "unit": "FT",
            "start": 2.55, "end": 5.75, "position": {"x": 0.74, "y": 0.115}, "accent": "#8B5CF6",
            "depth": "safe_sky_right",
        })
        add_layer(project, {
            "id": "hud_live", "type": "motion", "component": "HudBadge",
            "kicker": "MOTIONGURU AI", "title": "LIVE FROM THE SKY",
            "start": 5.95, "end": 9.65, "position": {"x": 0.50, "y": 0.085}, "accent": "#38BDF8",
            "depth": "safe_top_zone",
        })
        add_layer(project, {
            "id": "wave_live", "type": "motion", "component": "AudioWaveformBar",
            "start": 6.1, "end": 9.45, "position": {"x": 0.50, "y": 0.14}, "accent": "#8B5CF6",
            "depth": "safe_top_zone",
        })

        # Pro Sound Vault cues auditioned from local sfx_pack/ (with upgraded DSP fallback)
        project["tracks"]["sfx_events"].extend([
            {
                "asset": "SFX Rensei uses the most/Granular, Button, Select (22).wav",
                "fallback": "click",
                "time": 0.40,
                "volume": 0.28,
            },
            {
                "asset": "UI 2/wooshes/Whoosh Impact.wav",
                "fallback": "cinematic_hit",
                "time": 2.15,
                "trim": 1.45,
                "fade_out": 0.55,
                "volume": 0.36,
            },
            {
                "asset": "SFX Rensei uses the most/Sliding Count Audio Extracted.wav",
                "fallback": "mechanical",
                "time": 2.62,
                "volume": 0.45,
            },
            {
                "asset": "SFX Pack/Whoosh/ES_Whoosh_Reverse_3_-_SFX_Producer.mp3",
                "fallback": "reverse_whoosh",
                "time": 4.85,
                "trim": 1.25,
                "fade_in": 0.25,
                "fade_out": 0.18,
                "volume": 0.42,
            },
            {
                "asset": "SFX Rensei uses the most/Granular, Button, Select (22).wav",
                "fallback": "click",
                "time": 5.92,
                "volume": 0.24,
            },
            {
                "asset": "SFX Pack/Whoosh/ES_Whip_Whoosh_Swoosh_1_-_SFX_Producer.mp3",
                "fallback": "whoosh",
                "time": 5.95,
                "volume": 0.42,
            },
            {
                "asset": "SFX Rensei uses the most/Impact, Sub, Drop.wav",
                "fallback": "sub_drop",
                "time": 7.62,
                "trim": 1.15,
                "fade_out": 0.55,
                "volume": 0.24,
            },
            {
                "asset": "UI/Sparkle.mp3",
                "fallback": "logo_reveal",
                "time": 8.85,
                "trim": 1.10,
                "fade_out": 0.40,
                "volume": 0.55,
            },
        ])

        # Render final MP4 via deterministic Chromium HTML5 + FFmpeg backend
        out_mp4 = out_dir / "output_skydiving_reel.mp4"
        render_info = render_project_html_chromium(project, out_mp4, fps=24)
        qc = run_quality_check(out_mp4, project=project)

        # Create visual contact sheet for QA inspection
        contact_png = out_dir / "contact_sheet_after.png"
        generate_contact_sheet(out_mp4, contact_png, cols=4, rows=3)

        # Create Before vs After side-by-side comparison MP4 (1440x1280)
        before_after_mp4 = out_dir / "before_after.mp4"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(src), "-i", str(out_mp4),
                "-filter_complex",
                "[0:v]fps=24,scale=720:1280[v0];[1:v]fps=24,scale=720:1280[v1];[v0][v1]hstack=inputs=2[comp]",
                "-map", "[comp]", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", "10.000", "-movflags", "+faststart",
                str(before_after_mp4),
            ],
            check=True,
        )

    # Save portable project.json pointing cleanly to filename rather than temp dir
    portable_project = json.loads(json.dumps(project))
    portable_project["source_media"][0]["path"] = src.name
    (out_dir / "project.json").write_text(json.dumps(portable_project, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "qc_report.json").write_text(json.dumps(qc, indent=2) + "\n", encoding="utf-8")

    # Export captions in SRT / VTT / ASS
    (out_dir / "captions.srt").write_text(srt_from_segments(SEGMENTS), encoding="utf-8")
    (out_dir / "captions.vtt").write_text(vtt_from_segments(SEGMENTS), encoding="utf-8")
    (out_dir / "captions.ass").write_text(ass_from_segments(SEGMENTS, style="active_word"), encoding="utf-8")

    # Generate full VIDEO.md + 8 companion JSONs and enrich VIDEO.md
    blueprint = decode_video_to_blueprint(src, output_dir=out_dir, transcript_words=WORDS, language="tinglish", timeline=portable_project)
    enriched_md = _append_skydiving_breakdown(blueprint["video_md"], qc)
    (out_dir / "VIDEO.md").write_text(enriched_md, encoding="utf-8")
    (analysis_dir / "creative-direction.json").write_text(json.dumps(blueprint["analysis"]["semantic"], indent=2) + "\n", encoding="utf-8")

    return {"output": str(out_mp4), "before_after": str(before_after_mp4), "contact_sheet": str(contact_png), "render": render_info, "qc": qc}


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze and render MotionGuru edit of skydiving IG Reel")
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    args = parser.parse_args()
    res = build_skydiving_reel(Path(args.source), Path(args.out_dir))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
