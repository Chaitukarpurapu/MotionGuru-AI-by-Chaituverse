"""Presenter segmentation (MediaPipe Tasks + OpenCV fallback) with temporal alpha matte export."""

from __future__ import annotations

import subprocess
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SELFIE_MODEL = REPO_ROOT / "data" / "models" / "selfie_segmenter.tflite"
SELFIE_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

_SEGMENTER_CACHE: dict[str, Any] = {}


def ensure_selfie_model(model_path: Path | None = None, *, allow_download: bool = True) -> Path | None:
    """Return path to MediaPipe float16 selfie_segmenter.tflite, downloading once into gitignored data/models/ if permitted."""
    target = Path(model_path) if model_path else DEFAULT_SELFIE_MODEL
    if target.is_file() and target.stat().st_size > 10_000:
        return target
    if not allow_download:
        return None
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(SELFIE_MODEL_URL, str(target))
        if target.is_file() and target.stat().st_size > 10_000:
            return target
    except Exception:
        return None
    return None


def _get_tasks_segmenter(model_path: Path):
    key = str(model_path.resolve())
    if key in _SEGMENTER_CACHE:
        return _SEGMENTER_CACHE[key]
    from mediapipe.tasks.python import BaseOptions, vision

    opts = vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=key),
        output_category_mask=False,
        output_confidence_masks=True,
    )
    seg = vision.ImageSegmenter.create_from_options(opts)
    _SEGMENTER_CACHE[key] = seg
    return seg


def _segment_tasks_conf(frame_rgb: np.ndarray, *, allow_download: bool = False) -> np.ndarray | None:
    """Run MediaPipe Tasks ImageSegmenter and return float32 [0..1] foreground confidence array."""
    model_p = ensure_selfie_model(allow_download=allow_download)
    if model_p is None:
        return None
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision  # noqa: F401
        seg = _get_tasks_segmenter(model_p)
        rgb = np.ascontiguousarray(frame_rgb, dtype=np.uint8)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        res = seg.segment(mp_img)
        if res.confidence_masks:
            return np.squeeze(np.asarray(res.confidence_masks[0].numpy_view(), dtype=np.float32))
    except Exception:
        return None
    return None


def segment_presenter_frame(
    frame_rgb: np.ndarray,
    face_box: dict[str, Any] | None = None,
    *,
    allow_download: bool = False,
) -> dict[str, Any]:
    """Attempt CPU presenter segmentation; fall back cleanly to safe side-panel layout when quality is low."""
    h, w = frame_rgb.shape[:2]

    # 1. Try MediaPipe Tasks ImageSegmenter (CPU float16 TFLite, Apache-2.0)
    conf_map = _segment_tasks_conf(frame_rgb, allow_download=allow_download)
    if conf_map is not None:
        mask = np.clip((conf_map - 0.20) / 0.36, 0.0, 1.0)
        mask_u8 = (mask * 255.0).astype(np.uint8)
        coverage = float(np.mean(mask_u8 > 80))
        conf = 0.90 if 0.04 <= coverage <= 0.78 else 0.45
        return {
            "method": "mediapipe_tasks_selfie",
            "mask": mask_u8,
            "coverage": round(coverage, 3),
            "confidence": conf,
            "allow_behind_presenter": conf >= 0.65,
            "composition_mode": "behind_presenter" if conf >= 0.65 else "safe_side_panel",
        }

    # 2. Try legacy MediaPipe Solutions Selfie Segmenter if installed
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "selfie_segmentation"):
            with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as seg:
                res = seg.process(frame_rgb)
                if res.segmentation_mask is not None:
                    mask = (res.segmentation_mask > 0.55).astype(np.uint8) * 255
                    coverage = float(np.mean(mask > 0))
                    conf = 0.88 if 0.10 <= coverage <= 0.72 else 0.45
                    return {
                        "method": "mediapipe_selfie",
                        "mask": mask,
                        "coverage": round(coverage, 3),
                        "confidence": conf,
                        "allow_behind_presenter": conf >= 0.65,
                        "composition_mode": "behind_presenter" if conf >= 0.65 else "safe_side_panel",
                    }
    except Exception:
        pass

    # 3. Try OpenCV GrabCut portrait mask seeded by face box
    if face_box and face_box.get("detected"):
        try:
            import cv2
            fx = int(face_box["x"] * w)
            fy = int(face_box["y"] * h)
            fw = int(face_box["w"] * w)
            fh = int(face_box["h"] * h)
            rect = (
                max(1, fx - int(fw * 0.9)),
                max(1, fy - int(fh * 0.4)),
                min(w - 2, int(fw * 2.8)),
                min(h - 2, int(fh * 4.5)),
            )
            if rect[2] > 20 and rect[3] > 20:
                mask = np.zeros((h, w), np.uint8)
                bg_model = np.zeros((1, 65), np.float64)
                fg_model = np.zeros((1, 65), np.float64)
                cv2.grabCut(frame_rgb, mask, rect, bg_model, fg_model, 2, cv2.GC_INIT_WITH_RECT)
                fg = np.where((mask == 2) | (mask == 0), 0, 255).astype(np.uint8)
                cov = float(np.mean(fg > 0))
                conf = 0.70 if 0.12 <= cov <= 0.68 else 0.42
                return {
                    "method": "opencv_grabcut",
                    "mask": fg,
                    "coverage": round(cov, 3),
                    "confidence": conf,
                    "allow_behind_presenter": conf >= 0.65,
                    "composition_mode": "behind_presenter" if conf >= 0.65 else "safe_side_panel",
                }
        except Exception:
            pass

    # 4. Safe fallback: recommend negative-space side-panel instead of risking ugly edge bleed
    return {
        "method": "safe_side_panel_fallback",
        "mask": None,
        "coverage": 0.0,
        "confidence": 0.35,
        "allow_behind_presenter": False,
        "composition_mode": "safe_side_panel",
    }


def extract_presenter_matte_video(
    video_path: Path,
    out_matte_mp4: Path,
    *,
    width: int = 720,
    height: int = 1280,
    fps: int = 24,
    duration: float | None = None,
    intervals: list[tuple[float, float]] | None = None,
    allow_download: bool = True,
) -> dict[str, Any]:
    """Generate a temporally-smoothed grayscale luma matte MP4 (white=presenter inside behind_presenter windows)."""
    import cv2

    src = Path(video_path).resolve()
    out = Path(out_matte_mp4).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    model_p = ensure_selfie_model(allow_download=allow_download)
    if model_p is None:
        return {"enabled": False, "reason": "selfie_segmenter.tflite unavailable"}

    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        return {"enabled": False, "reason": f"Cannot open video {src}"}

    src_fps = float(cap.get(cv2.CAP_PROP_FPS) or fps or 24.0)
    src_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    total_dur = float(duration or (src_frames / max(1.0, src_fps)))
    total_out_frames = max(1, int(round(total_dur * fps)))

    ff_cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "gray",
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(out),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    black_frame = np.zeros((height, width), dtype=np.uint8).tobytes()
    prev_alpha: np.ndarray | None = None
    active_count = 0
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    try:
        for i in range(total_out_frames):
            t_sec = i / float(fps)
            in_window = True if not intervals else any(s0 <= t_sec <= e0 for s0, e0 in intervals)
            if not in_window:
                prev_alpha = None
                proc.stdin.write(black_frame)
                continue

            src_idx = min(max(0, int(round(t_sec * src_fps))), max(0, src_frames - 1))
            cap.set(cv2.CAP_PROP_POS_FRAMES, src_idx)
            ok, bgr = cap.read()
            if not ok:
                proc.stdin.write(black_frame)
                continue

            if bgr.shape[1] != width or bgr.shape[0] != height:
                bgr = cv2.resize(bgr, (width, height), interpolation=cv2.INTER_AREA)
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            conf_map = _segment_tasks_conf(rgb, allow_download=False)
            if conf_map is None:
                proc.stdin.write(black_frame)
                continue

            # Soft-threshold confidence preserving fingertips + subtle 2px close + 3px feather + temporal EMA
            alpha = np.clip((conf_map - 0.16) / 0.38, 0.0, 1.0)
            alpha = cv2.morphologyEx(alpha, cv2.MORPH_CLOSE, kernel)
            alpha = cv2.GaussianBlur(alpha, (5, 5), 0)
            if prev_alpha is not None:
                alpha = 0.72 * alpha + 0.28 * prev_alpha
            prev_alpha = alpha

            matte_u8 = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
            proc.stdin.write(matte_u8.tobytes())
            active_count += 1
    finally:
        cap.release()
        proc.stdin.close()
        ret = proc.wait()

    if ret != 0 or not out.is_file():
        return {"enabled": False, "reason": f"FFmpeg matte encode exited {ret}"}
    return {"enabled": True, "matte_path": str(out), "active_frames": active_count, "total_frames": total_out_frames}
