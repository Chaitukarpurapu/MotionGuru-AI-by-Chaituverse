"""Audio stream extraction, silence/filler/retake detection, clipping/noise metrics, and transcription."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

SR = 16000
WIN = 0.02
HARD_FILLERS = {"um", "umm", "uh", "uhh", "er", "erm", "hmm", "mm", "ah", "aah"}
SOFT_FILLERS = {"like", "basically", "actually", "literally", "so"}


def _extract_pcm_mono(path: Path) -> np.ndarray:
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32)


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    d = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0].tolist(), np.where(d == -1)[0].tolist()))


def _normalize_word(word: str) -> str:
    return re.sub(r"[^\w]+", "", word.lower())


def transcribe_optional_whisper(path: Path, language: str | None = None, model_name: str = "small") -> list[dict[str, Any]]:
    """Run local CPU INT8 faster-whisper if installed and cached."""
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(path), language=language, word_timestamps=True, vad_filter=True)
    words: list[dict[str, Any]] = []
    for seg in segments:
        if getattr(seg, "words", None):
            for w in seg.words:
                txt = (w.word or "").strip()
                if txt and w.end > w.start:
                    words.append({"w": txt, "s": round(float(w.start), 3), "e": round(float(w.end), 3), "conf": round(float(getattr(w, "probability", 0.85)), 3)})
        elif seg.end > seg.start and seg.text.strip():
            words.append({"w": seg.text.strip(), "s": round(float(seg.start), 3), "e": round(float(seg.end), 3), "conf": 0.8})
    return words


def _group_sentences(words: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not words:
        return []
    sentences: list[dict[str, Any]] = []
    cur: list[dict[str, Any]] = []
    for i, w in enumerate(words):
        cur.append(w)
        gap = (words[i + 1]["s"] - w["e"]) if i + 1 < len(words) else 1.0
        if re.search(r"[.!?]$", w["w"]) or gap > 0.65 or len(cur) >= 14:
            sentences.append({
                "id": f"sent_{len(sentences) + 1:02d}",
                "start": cur[0]["s"],
                "end": cur[-1]["e"],
                "text": " ".join(item["w"] for item in cur),
                "word_count": len(cur),
            })
            cur = []
    if cur:
        sentences.append({
            "id": f"sent_{len(sentences) + 1:02d}",
            "start": cur[0]["s"],
            "end": cur[-1]["e"],
            "text": " ".join(item["w"] for item in cur),
            "word_count": len(cur),
        })
    return sentences


def analyze_audio_stream(
    path: Path,
    meta: dict[str, Any],
    *,
    words: list[dict[str, Any]] | None = None,
    language: str | None = None,
    try_whisper: bool = False,
) -> dict[str, Any]:
    """Analyze audio health, pauses, fillers, retakes, clipping, noise, and transcript timings."""
    duration = float(meta["duration"])
    has_audio = bool(meta.get("has_audio"))

    word_list = list(words or [])
    transcription_source = "provided" if words else "none"
    if not word_list and has_audio and try_whisper:
        try:
            word_list = transcribe_optional_whisper(path, language=language)
            transcription_source = "faster-whisper"
        except Exception:
            transcription_source = "unavailable"

    silences: list[dict[str, Any]] = []
    clipping_samples = 0
    peak_db = -90.0
    rms_db = -90.0
    noise_floor_db = -60.0
    volume_consistency = 1.0
    music_presence_est = False

    if has_audio:
        pcm = _extract_pcm_mono(path)
        if pcm.size > 0:
            peak = float(np.max(np.abs(pcm)))
            peak_db = round(20.0 * np.log10(max(peak, 1e-9)), 2)
            clipping_samples = int(np.sum(np.abs(pcm) >= 0.985))
            rms = float(np.sqrt(np.mean(pcm.astype(np.float64) ** 2)))
            rms_db = round(20.0 * np.log10(max(rms, 1e-9)), 2)

            win_n = int(SR * WIN)
            blocks = pcm.size // win_n
            if blocks > 0:
                frame_rms = np.sqrt(np.mean(pcm[: blocks * win_n].reshape(blocks, win_n).astype(np.float64) ** 2, axis=1) + 1e-12)
                frame_db = 20.0 * np.log10(frame_rms)
                noise_floor_db = round(float(np.percentile(frame_db, 15)), 2)
                active_db = frame_db[frame_db > noise_floor_db + 6.0]
                if active_db.size > 2:
                    volume_consistency = round(max(0.0, 1.0 - float(np.std(active_db)) / 24.0), 3)
                thresh = max(float(np.percentile(frame_db, 95)) - 28.0, -50.0)
                loud = frame_db > thresh
                for s_idx, e_idx in _runs(~loud):
                    ts, te = round(s_idx * WIN, 3), round(min(duration, e_idx * WIN), 3)
                    if te - ts >= 0.45:
                        silences.append({"start": ts, "end": te, "duration": round(te - ts, 3)})

                # Continuous mid-energy floor across >70% of frames suggests background music/bed
                music_presence_est = bool(noise_floor_db > -38.0 and np.mean(frame_db > -40.0) > 0.72)

    fillers: list[dict[str, Any]] = []
    retakes: list[dict[str, Any]] = []
    for i, w in enumerate(word_list):
        nw = _normalize_word(w["w"])
        if nw in HARD_FILLERS or nw in SOFT_FILLERS:
            fillers.append({
                "word": w["w"],
                "start": w["s"],
                "end": w["e"],
                "kind": "hard_filler" if nw in HARD_FILLERS else "soft_hesitation",
                "confidence": 0.85 if nw in HARD_FILLERS else 0.55,
            })
        if i + 1 < len(word_list) and nw and nw == _normalize_word(word_list[i + 1]["w"]):
            retakes.append({
                "kind": "stutter",
                "phrase": w["w"],
                "start": w["s"],
                "end": word_list[i + 1]["s"],
                "confidence": 0.72,
            })

    # Detect 2- or 3-word repeated starts within 8s
    for i in range(max(0, len(word_list) - 2)):
        key2 = [_normalize_word(x["w"]) for x in word_list[i : i + 2]]
        if all(key2):
            for j in range(i + 2, len(word_list) - 1):
                if word_list[j]["s"] - word_list[i]["s"] > 8.0:
                    break
                if [_normalize_word(x["w"]) for x in word_list[j : j + 2]] == key2:
                    retakes.append({
                        "kind": "repeated_phrase",
                        "phrase": " ".join(key2),
                        "start": word_list[i]["s"],
                        "end": word_list[j]["s"],
                        "confidence": 0.65,
                    })
                    break

    sentences = _group_sentences(word_list)
    total_speech_sec = max(0.5, sum(max(0.05, w["e"] - w["s"]) for w in word_list)) if word_list else duration
    wpm = round((len(word_list) / total_speech_sec) * 60.0, 1) if word_list else 0.0

    return {
        "audio_metrics": {
            "has_audio": has_audio,
            "peak_db": peak_db,
            "rms_db": rms_db,
            "noise_floor_db": noise_floor_db,
            "clipping_detected": clipping_samples > 0,
            "clipping_samples": clipping_samples,
            "volume_consistency_score": volume_consistency,
            "music_presence_estimated": music_presence_est,
            "speaking_speed_wpm": wpm,
            "silence_count": len(silences),
            "silences": silences,
            "filler_count": len(fillers),
            "fillers": fillers,
            "retake_count": len(retakes),
            "retakes": retakes,
        },
        "transcript": {
            "language": language or "mixed",
            "source": transcription_source,
            "word_count": len(word_list),
            "text": " ".join(w["w"] for w in word_list),
            "sentences": sentences,
            "words": word_list,
        },
    }
