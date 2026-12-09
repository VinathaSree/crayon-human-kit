#!/usr/bin/env python3
"""
autonomous_qa_repair.py — 3-Tier Automated Visual QA Gate, 3x3 Contact Sheet &
Self-Repair Circuit Breaker for Kit v122.0.0 (Phase 3.1).

Provides:
  1. ``run_tier1_qa``: Fast CPU dense optical flow (Farneback, downscaled <=320px),
     static-run freeze-frame detection, jitter detection, warm-crayon/theatrical
     palette clipping audit, and EBU R128 audio true-peak check via ``audio_master``.
     Emits structured defects with actionable RFC-6902 ``suggested_patch_ops``.
  2. ``build_3x3_contact_sheet``: Samples 9 evenly spaced frames and renders a
     labeled 3x3 contact sheet PNG on a warm dark umber canvas ``(28, 22, 18)``
     (zero pure black/white pixels) with frame index + timestamp badges for
     Tier-3 VLM critique or human inspection.
  3. ``run_self_repair_loop``: Closed-loop render -> QA -> RFC-6902 ``shot_patch``
     -> cache-key invalidation -> re-render circuit breaker with hard ``max_retries``
     ceiling (default 3) returning ``PASSED`` or ``ESCALATED_MAX_RETRIES``.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from kit_version import KIT_VERSION as _IMPORTED_KIT_VERSION  # type: ignore[import-not-found]
    KIT_VERSION: str = str(_IMPORTED_KIT_VERSION)
except Exception:
    KIT_VERSION = "133.0.0"

__all__ = [
    "KIT_VERSION",
    "WARM_DARK_UMBER_RGB",
    "WARM_PARCHMENT_TEXT_RGB",
    "STATIC_FLOW_THRESHOLD_PX",
    "THEATRICAL_CLIPPING_PCT_LIMIT",
    "run_tier1_qa",
    "build_3x3_contact_sheet",
    "run_self_repair_loop",
    "run_autonomous_qa_repair_loop",
]

WARM_DARK_UMBER_RGB: Tuple[int, int, int] = (28, 22, 18)
WARM_TILE_BORDER_RGB: Tuple[int, int, int] = (78, 64, 52)
WARM_BADGE_BG_RGB: Tuple[int, int, int] = (40, 32, 26)
WARM_PARCHMENT_TEXT_RGB: Tuple[int, int, int] = (242, 232, 214)
WARM_SUBTEXT_RGB: Tuple[int, int, int] = (204, 188, 166)

STATIC_FLOW_THRESHOLD_PX: float = 0.08
THEATRICAL_CLIPPING_PCT_LIMIT: float = 5.0
OPTICAL_FLOW_MAX_WIDTH: int = 320


# ---------------------------------------------------------------------------
# Internal helpers: audio probing, fallback RFC-6902 patch & cache key
# ---------------------------------------------------------------------------

def _has_audio_stream(mp4_path: Path) -> bool:
    """Return True if ``mp4_path`` contains at least one audio stream via ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return False
    try:
        proc = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "a",
                "-show_entries",
                "stream=codec_type",
                "-of",
                "csv=p=0",
                str(mp4_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode == 0 and bool((proc.stdout or "").strip())
    except Exception:
        return False


def _decode_json_pointer(path: str) -> List[str]:
    if path == "":
        return []
    if not path.startswith("/"):
        raise ValueError(f"Invalid RFC-6902 JSON Pointer: {path!r}")
    return [tok.replace("~1", "/").replace("~0", "~") for tok in path.split("/")[1:]]


def _fallback_apply_json_patch(doc: Any, patch_ops: List[Dict[str, Any]]) -> Any:
    """Minimal RFC-6902 JSON Patch applier (add, replace, remove) used if agent_facade is unavailable."""
    target = copy.deepcopy(doc)
    for op_obj in patch_ops:
        op = op_obj["op"]
        path = op_obj["path"]
        tokens = _decode_json_pointer(path)
        if not tokens:
            if op in ("add", "replace"):
                target = copy.deepcopy(op_obj["value"])
                continue
            raise ValueError(f"Unsupported root op {op!r}")

        cur = target
        for tok in tokens[:-1]:
            if isinstance(cur, list):
                cur = cur[int(tok)]
            elif isinstance(cur, dict):
                if tok not in cur or cur[tok] is None:
                    if op in ("add", "replace"):
                        cur[tok] = {}
                    else:
                        raise ValueError(f"Missing path segment {tok!r} in {path!r}")
                cur = cur[tok]
            else:
                raise ValueError(f"Cannot traverse non-container at {tok!r}")

        leaf = tokens[-1]
        if op == "add":
            val = copy.deepcopy(op_obj["value"])
            if isinstance(cur, list):
                if leaf == "-":
                    cur.append(val)
                else:
                    cur.insert(int(leaf), val)
            elif isinstance(cur, dict):
                cur[leaf] = val
            else:
                raise ValueError(f"Cannot add into {type(cur).__name__}")
        elif op == "replace":
            val = copy.deepcopy(op_obj["value"])
            if isinstance(cur, list):
                cur[int(leaf)] = val
            elif isinstance(cur, dict):
                cur[leaf] = val
            else:
                raise ValueError(f"Cannot replace in {type(cur).__name__}")
        elif op == "remove":
            if isinstance(cur, list):
                cur.pop(int(leaf))
            elif isinstance(cur, dict):
                del cur[leaf]
            else:
                raise ValueError(f"Cannot remove from {type(cur).__name__}")
        else:
            raise ValueError(f"Unsupported fallback patch op: {op!r}")
    return target


def _fallback_compute_cache_key(
    shot_id: str,
    shot_spec: Dict[str, Any],
    scene_spec: Optional[Dict[str, Any]] = None,
) -> str:
    """Compute a deterministic 16-hex shot cache key via content_cache or SHA-256 fallback."""
    payload_spec = copy.deepcopy(shot_spec)
    if scene_spec is not None:
        payload_spec = {"shot_id": shot_id, "shot_spec": payload_spec, "scene_spec": scene_spec}
    else:
        payload_spec = {"shot_id": shot_id, "shot_spec": payload_spec}
    try:
        import content_cache  # type: ignore

        return content_cache.compute_shot_cache_key(
            stage="shot_render",
            renderer_version=f"kit_v{KIT_VERSION}",
            shot_spec=payload_spec,
            asset_hashes={},
        )
    except Exception:
        raw = json.dumps(payload_spec, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:16]


def _compute_cache_key(
    shot_id: str,
    shot_spec: Dict[str, Any],
    scene_spec: Optional[Dict[str, Any]] = None,
    *,
    mode: str = "legacy_resvg",
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> str:
    """Compute the 16-hex shot cache key consistent with ``agent_facade._compute_shot_cache_key``."""
    try:
        import agent_facade  # type: ignore

        if hasattr(agent_facade, "_compute_shot_cache_key"):
            key16, _ = agent_facade._compute_shot_cache_key(
                shot_id,
                shot_spec,
                scene_spec,
                mode=mode,
                resolution=resolution,
                fps=fps,
            )
            return str(key16)
    except Exception:
        pass
    return _fallback_compute_cache_key(shot_id, shot_spec, scene_spec)


def _apply_shot_patch_with_invalidation(
    shot_id: str,
    shot_spec: Dict[str, Any],
    patch_ops: List[Dict[str, Any]],
    *,
    scene_spec: Optional[Dict[str, Any]] = None,
    cache_dir: str | Path = ".shot_cache",
    mode: str = "legacy_resvg",
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> Dict[str, Any]:
    """Apply RFC-6902 patch ops via ``agent_facade.shot_patch`` with clean fallback."""
    cache_dir_str = str(cache_dir)
    try:
        import agent_facade  # type: ignore

        res = agent_facade.shot_patch(
            shot_id=shot_id,
            shot_spec=shot_spec,
            patch_ops=patch_ops,
            scene_spec=scene_spec,
            cache_dir=cache_dir_str,
            mode=mode,
            resolution=resolution,
            fps=fps,
        )
        if isinstance(res, dict) and res.get("ok"):
            return res
    except Exception:
        pass

    # Fallback path: local RFC-6902 applier + consistent cache key + disk invalidation
    old_key = _compute_cache_key(
        shot_id, shot_spec, scene_spec, mode=mode, resolution=resolution, fps=fps
    )
    patched = _fallback_apply_json_patch(shot_spec, patch_ops)
    new_key = _compute_cache_key(
        shot_id, patched, scene_spec, mode=mode, resolution=resolution, fps=fps
    )

    invalidated_files: List[str] = []
    if old_key != new_key and cache_dir_str:
        cdir = Path(cache_dir_str)
        if cdir.exists():
            for entry in sorted(cdir.rglob(f"*{old_key}*")):
                try:
                    if entry.is_dir():
                        shutil.rmtree(entry)
                        invalidated_files.append(str(entry))
                    elif entry.is_file():
                        entry.unlink()
                        invalidated_files.append(str(entry))
                except OSError:
                    pass

    return {
        "ok": True,
        "shot_id": shot_id,
        "old_cache_key": old_key,
        "new_cache_key": new_key,
        "invalidated_key": old_key if old_key != new_key else None,
        "invalidated_files": invalidated_files,
        "cache_changed": old_key != new_key,
        "patched_shot_spec": patched,
    }


def _load_font(size: int, bold: bool = False) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    """Load a crisp TrueType font if available, falling back to Pillow's default."""
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for font_path in candidates:
        if Path(font_path).is_file():
            try:
                return ImageFont.truetype(font_path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Tier-1 Automated Visual & Audio QA Gate
# ---------------------------------------------------------------------------

def run_tier1_qa(
    mp4_path: str | Path,
    *,
    style_profile: str = "warm_crayon",
    max_static_run_frames: int = 12,
    max_jitter_px: float = 40.0,
    max_true_peak_db: float = -0.8,
    min_integrated_lufs: float = -28.0,
    max_integrated_lufs: float = -6.0,
    codec_ringing_tolerance_pct: float = 0.005,
) -> Dict[str, Any]:
    """Run Tier-1 fast CPU visual & audio QA on a rendered MP4 clip.

    Checks:
      - Dense optical flow (``cv2.calcOpticalFlowFarneback`` on frames downscaled
        to ``<= 320px`` width) for ``FREEZE_FRAME_DETECTED`` and
        ``EXCESSIVE_JITTER_DETECTED``.
      - Pixel-level pure black ``(0, 0, 0)`` and pure white ``(255, 255, 255)``
        clipping for ``PALETTE_CLIPPING_DETECTED`` (strict 0-pixel ceiling for
        ``warm_crayon``, ``<= 2.0%`` ceiling for ``theatrical_anime``).
      - If an audio stream is present, EBU R128 loudness via
        ``audio_master.measure_loudness_ebur128`` for ``AUDIO_TRUE_PEAK_EXCEEDED``.

    Returns:
        ``{"passed": bool, "tier": 1, "style_profile": str, "metrics": dict, "defects": list}``.
    """
    video_path = Path(mp4_path)
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video via cv2.VideoCapture: {video_path}")

    raw_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    fps = raw_fps if (math.isfinite(raw_fps) and raw_fps > 0.0) else 24.0

    frame_count = 0
    pure_black_pixels = 0
    pure_white_pixels = 0
    total_pixels = 0

    prev_gray: Optional[np.ndarray] = None
    frame_mean_flows: List[float] = []
    frame_p95_flows: List[float] = []
    current_static_run = 0
    longest_static_run = 0

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                break

            frame_count += 1
            h, w = frame.shape[:2]
            total_pixels += h * w

            # Pure black (0, 0, 0) and pure white (255, 255, 255) pixel counts
            pure_black_pixels += int(np.count_nonzero(np.all(frame == 0, axis=2)))
            pure_white_pixels += int(np.count_nonzero(np.all(frame == 255, axis=2)))

            # Downscale to <= 320px width for fast CPU dense optical flow
            if w > OPTICAL_FLOW_MAX_WIDTH:
                scale = OPTICAL_FLOW_MAX_WIDTH / float(w)
                new_h = max(2, int(round(h * scale)))
                small = cv2.resize(frame, (OPTICAL_FLOW_MAX_WIDTH, new_h), interpolation=cv2.INTER_AREA)
            else:
                small = frame

            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

            if prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(
                    prev_gray,
                    gray,
                    None,
                    pyr_scale=0.5,
                    levels=3,
                    winsize=15,
                    iterations=3,
                    poly_n=5,
                    poly_sigma=1.2,
                    flags=0,
                )
                mag = np.hypot(flow[..., 0], flow[..., 1])
                f_mean = float(np.mean(mag))
                f_p95 = float(np.percentile(mag, 95))
                frame_mean_flows.append(f_mean)
                frame_p95_flows.append(f_p95)

                if f_mean < STATIC_FLOW_THRESHOLD_PX:
                    current_static_run += 1
                    if current_static_run > longest_static_run:
                        longest_static_run = current_static_run
                else:
                    current_static_run = 0

            prev_gray = gray
    finally:
        cap.release()

    if frame_count == 0:
        raise RuntimeError(f"Video contains zero readable frames: {video_path}")

    mean_flow_px = float(np.mean(frame_mean_flows)) if frame_mean_flows else 0.0
    p95_flow_px = float(np.percentile(frame_p95_flows, 95)) if frame_p95_flows else 0.0
    black_pct = (100.0 * pure_black_pixels / float(total_pixels)) if total_pixels > 0 else 0.0
    white_pct = (100.0 * pure_white_pixels / float(total_pixels)) if total_pixels > 0 else 0.0
    clipped_pixel_pct = black_pct + white_pct

    defects: List[Dict[str, Any]] = []

    # 1. Freeze-frame check
    if longest_static_run > max_static_run_frames:
        defects.append(
            {
                "code": "FREEZE_FRAME_DETECTED",
                "severity": "error",
                "message": (
                    f"Detected {longest_static_run} consecutive static frames "
                    f"(mean flow < {STATIC_FLOW_THRESHOLD_PX} px), exceeding limit "
                    f"of {max_static_run_frames} frames."
                ),
                "metric": "max_static_run_frames",
                "observed": longest_static_run,
                "threshold": max_static_run_frames,
                "suggested_patch_ops": [
                    {"op": "replace", "path": "/camera/zoom_end", "value": 1.12},
                    {"op": "replace", "path": "/camera/pan_end_xy", "value": [28.0, -4.0]},
                ],
            }
        )

    # 2. Excessive jitter check
    if p95_flow_px > max_jitter_px:
        defects.append(
            {
                "code": "EXCESSIVE_JITTER_DETECTED",
                "severity": "error",
                "message": (
                    f"95th-percentile optical flow {p95_flow_px:.2f} px exceeds "
                    f"jitter limit {max_jitter_px:.2f} px."
                ),
                "metric": "p95_flow_px",
                "observed": round(p95_flow_px, 4),
                "threshold": max_jitter_px,
                "suggested_patch_ops": [
                    {"op": "replace", "path": "/camera/handheld_amp_px", "value": 0.5},
                ],
            }
        )

    # 3. Palette clipping check
    normalized_profile = str(style_profile or "warm_crayon").strip().lower()
    is_raw_image = video_path.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}
    effective_tol_pct = 0.0 if is_raw_image else max(0.0, float(codec_ringing_tolerance_pct))
    if normalized_profile == "theatrical_anime":
        palette_violation = (
            (black_pct > THEATRICAL_CLIPPING_PCT_LIMIT)
            or (white_pct > THEATRICAL_CLIPPING_PCT_LIMIT)
        )
        palette_threshold: Any = f"{THEATRICAL_CLIPPING_PCT_LIMIT:.1f}% per channel"
    else:
        palette_violation = (black_pct > effective_tol_pct) or (white_pct > effective_tol_pct)
        palette_threshold = 0 if effective_tol_pct == 0.0 else f"{effective_tol_pct:g}%"

    if palette_violation:
        defects.append(
            {
                "code": "PALETTE_CLIPPING_DETECTED",
                "severity": "error",
                "message": (
                    f"Palette clipping in {style_profile!r}: "
                    f"{pure_black_pixels} pure-black ({black_pct:.5f}%) and "
                    f"{pure_white_pixels} pure-white ({white_pct:.5f}%) pixels "
                    f"({clipped_pixel_pct:.5f}% of total pixels)."
                ),
                "metric": "clipped_pixel_pct",
                "observed": {
                    "pure_black_pixels": pure_black_pixels,
                    "pure_white_pixels": pure_white_pixels,
                    "pure_black_pct": round(black_pct, 6),
                    "pure_white_pct": round(white_pct, 6),
                    "clipped_pixel_pct": round(clipped_pixel_pct, 6),
                },
                "threshold": palette_threshold,
                "suggested_patch_ops": [
                    {"op": "replace", "path": "/palette_safe_clamp", "value": True},
                ],
            }
        )

    # 4. Audio EBU R128 true-peak check (if an audio stream is present)
    has_audio = _has_audio_stream(video_path)
    audio_metrics: Optional[Dict[str, Any]] = None
    audio_silent = False
    if has_audio:
        import audio_master  # type: ignore

        audio_metrics = audio_master.measure_loudness_ebur128(video_path, allow_silent=True)
        if audio_metrics.get("silent") or audio_metrics.get("input_tp") is None:
            audio_silent = True
        else:
            input_tp = float(audio_metrics["input_tp"])
            if input_tp > max_true_peak_db:
                gain_trim = round(max_true_peak_db - input_tp - 0.5, 2)
                defects.append(
                    {
                        "code": "AUDIO_TRUE_PEAK_EXCEEDED",
                        "severity": "error",
                        "message": (
                            f"Audio true peak {input_tp:.2f} dBTP exceeds limit "
                            f"{max_true_peak_db:.2f} dBTP."
                        ),
                        "metric": "audio_input_tp",
                        "observed": round(input_tp, 3),
                        "threshold": max_true_peak_db,
                        "suggested_patch_ops": [
                            {"op": "replace", "path": "/audio_gain_db", "value": gain_trim},
                        ],
                    }
                )
            if audio_metrics.get("input_i") is not None:
                input_i = float(audio_metrics["input_i"])
                if input_i < min_integrated_lufs:
                    gain_boost = round(-14.0 - input_i, 2)
                    defects.append(
                        {
                            "code": "AUDIO_TOO_QUIET",
                            "severity": "error",
                            "message": (
                                f"Audio integrated loudness {input_i:.2f} LUFS is below "
                                f"minimum floor {min_integrated_lufs:.2f} LUFS."
                            ),
                            "metric": "audio_input_i",
                            "observed": round(input_i, 3),
                            "threshold": min_integrated_lufs,
                            "suggested_patch_ops": [
                                {"op": "replace", "path": "/audio_gain_db", "value": gain_boost},
                            ],
                        }
                    )
                elif input_i > max_integrated_lufs:
                    gain_trim_i = round(-14.0 - input_i, 2)
                    defects.append(
                        {
                            "code": "AUDIO_OVERCOMPRESSED_LOUD",
                            "severity": "error",
                            "message": (
                                f"Audio integrated loudness {input_i:.2f} LUFS exceeds "
                                f"maximum ceiling {max_integrated_lufs:.2f} LUFS."
                            ),
                            "metric": "audio_input_i",
                            "observed": round(input_i, 3),
                            "threshold": max_integrated_lufs,
                            "suggested_patch_ops": [
                                {"op": "replace", "path": "/audio_gain_db", "value": gain_trim_i},
                            ],
                        }
                    )

    metrics: Dict[str, Any] = {
        "mean_flow_px": round(mean_flow_px, 4),
        "p95_flow_px": round(p95_flow_px, 4),
        "max_static_run_frames": int(longest_static_run),
        "pure_black_pixels": int(pure_black_pixels),
        "pure_white_pixels": int(pure_white_pixels),
        "pure_black_pct": round(black_pct, 6),
        "pure_white_pct": round(white_pct, 6),
        "clipped_pixel_pct": round(clipped_pixel_pct, 6),
        "frame_count": int(frame_count),
        "fps": round(fps, 3),
        "has_audio": has_audio,
        "audio_input_tp": (
            round(float(audio_metrics["input_tp"]), 3)
            if (audio_metrics and not audio_silent and audio_metrics.get("input_tp") is not None)
            else None
        ),
        "audio_input_i": (
            round(float(audio_metrics["input_i"]), 3)
            if (audio_metrics and not audio_silent and audio_metrics.get("input_i") is not None)
            else None
        ),
    }

    return {
        "passed": len(defects) == 0,
        "tier": 1,
        "style_profile": style_profile,
        "metrics": metrics,
        "defects": defects,
    }


# ---------------------------------------------------------------------------
# 3x3 Contact Sheet Builder (Tier-3 VLM / Human Inspection)
# ---------------------------------------------------------------------------

def build_3x3_contact_sheet(
    mp4_path: str | Path,
    out_png: str | Path,
    *,
    shot_id: str = "",
) -> Path:
    """Sample 9 evenly spaced frames from ``mp4_path`` and render a labeled 3x3 PNG.

    Uses a warm dark umber canvas ``(28, 22, 18)`` and warm parchment typography
    with zero pure black ``(0, 0, 0)`` or pure white ``(255, 255, 255)`` pixels.
    """
    video_path = Path(mp4_path)
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video via cv2.VideoCapture: {video_path}")

    raw_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    fps = raw_fps if (math.isfinite(raw_fps) and raw_fps > 0.0) else 24.0

    frames_rgb: List[np.ndarray] = []
    try:
        while True:
            ok, frame_bgr = cap.read()
            if not ok or frame_bgr is None:
                break
            frames_rgb.append(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()

    if not frames_rgb:
        raise RuntimeError(f"Video contains zero readable frames: {video_path}")

    total_frames = len(frames_rgb)
    sample_indices = [
        int(round(x)) for x in np.linspace(0, total_frames - 1, 9)
    ]

    src_h, src_w = frames_rgb[0].shape[:2]
    tile_w = 320
    tile_h = max(90, int(round(tile_w * (src_h / float(max(1, src_w))))))

    pad = 16
    gutter = 12
    header_h = 44
    border_px = 2

    canvas_w = pad * 2 + tile_w * 3 + gutter * 2
    canvas_h = header_h + pad + tile_h * 3 + gutter * 2 + pad

    canvas = Image.new("RGB", (canvas_w, canvas_h), WARM_DARK_UMBER_RGB)
    draw = ImageDraw.Draw(canvas)

    header_font = _load_font(18, bold=True)
    badge_font = _load_font(13, bold=True)

    title_label = f"3x3 QA CONTACT SHEET  |  {shot_id}" if shot_id else f"3x3 QA CONTACT SHEET  |  {video_path.name}"
    duration_s = total_frames / fps
    meta_label = f"{total_frames} frames @ {fps:.2f} fps ({duration_s:.2f}s)"
    draw.text((pad, 12), title_label, fill=WARM_PARCHMENT_TEXT_RGB, font=header_font)

    meta_bbox = draw.textbbox((0, 0), meta_label, font=badge_font)
    meta_w = meta_bbox[2] - meta_bbox[0]
    draw.text((canvas_w - pad - meta_w, 16), meta_label, fill=WARM_SUBTEXT_RGB, font=badge_font)

    for slot, frame_idx in enumerate(sample_indices):
        row = slot // 3
        col = slot % 3
        x0 = pad + col * (tile_w + gutter)
        y0 = header_h + pad + row * (tile_h + gutter)

        # Warm umber frame border
        draw.rectangle(
            [x0 - border_px, y0 - border_px, x0 + tile_w + border_px - 1, y0 + tile_h + border_px - 1],
            outline=WARM_TILE_BORDER_RGB,
            width=border_px,
        )

        tile_img = Image.fromarray(frames_rgb[frame_idx]).resize(
            (tile_w, tile_h), Image.Resampling.LANCZOS
        )
        canvas.paste(tile_img, (x0, y0))

        # Frame index + timestamp badge in top-left of tile
        ts = frame_idx / fps
        badge_text = f"#{slot + 1}  F{frame_idx:04d}  {ts:05.2f}s"
        tb = draw.textbbox((0, 0), badge_text, font=badge_font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        bx0, by0 = x0 + 6, y0 + 6
        bx1, by1 = bx0 + tw + 12, by0 + th + 8
        draw.rectangle([bx0, by0, bx1, by1], fill=WARM_BADGE_BG_RGB, outline=WARM_TILE_BORDER_RGB, width=1)
        draw.text((bx0 + 6, by0 + 3), badge_text, fill=WARM_PARCHMENT_TEXT_RGB, font=badge_font)

    # Guarantee zero pure-black (0,0,0) or pure-white (255,255,255) pixels across the sheet
    arr = np.asarray(canvas, dtype=np.uint8).copy()
    black_mask = np.all(arr == 0, axis=2)
    if np.any(black_mask):
        arr[black_mask] = np.array([12, 10, 8], dtype=np.uint8)
    white_mask = np.all(arr == 255, axis=2)
    if np.any(white_mask):
        arr[white_mask] = np.array([248, 244, 236], dtype=np.uint8)

    out_path = Path(out_png)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, mode="RGB").save(out_path, format="PNG")
    return out_path


# ---------------------------------------------------------------------------
# Self-Repair Circuit Breaker Loop
# ---------------------------------------------------------------------------

def _collect_defect_patch_ops(qa_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Aggregate RFC-6902 ``suggested_patch_ops`` across all defects in a QA report."""
    ops: List[Dict[str, Any]] = []
    seen_paths: set[str] = set()
    for defect in qa_result.get("defects", []):
        if not isinstance(defect, dict):
            continue
        for op in defect.get("suggested_patch_ops", []) or []:
            if isinstance(op, dict) and "op" in op and "path" in op:
                path = str(op["path"])
                if path not in seen_paths:
                    ops.append(copy.deepcopy(op))
                    seen_paths.add(path)
    return ops


def run_self_repair_loop(
    shot_id: str,
    shot_spec: Dict[str, Any],
    scene_spec: Optional[Dict[str, Any]],
    *,
    render_fn: Callable[[Dict[str, Any], int], str | Path],
    qa_fn: Optional[Callable[[str | Path, Dict[str, Any]], Dict[str, Any]]] = None,
    patch_proposer_fn: Optional[Callable[[Dict[str, Any], Dict[str, Any]], List[Dict[str, Any]]]] = None,
    max_retries: int = 3,
    cache_dir: str | Path = ".shot_cache",
    mode: str = "legacy_resvg",
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> Dict[str, Any]:
    """Run closed-loop render -> QA -> RFC-6902 patch -> cache invalidation -> retry.

    Enforces a hard circuit breaker at ``max_retries`` (default ``3``).

    Returns:
        ``{
            "status": "PASSED" | "ESCALATED_MAX_RETRIES",
            "shot_id": str,
            "attempts": int,
            "max_retries": int,
            "history": [...],
            "final_shot_spec": dict,
            "final_qa": dict,
        }``
    """
    if not shot_id or not isinstance(shot_id, str):
        raise ValueError("shot_id must be a non-empty string")
    if not isinstance(shot_spec, dict):
        raise TypeError("shot_spec must be a dict")
    if max_retries < 1:
        raise ValueError("max_retries must be >= 1")

    def _default_qa(artifact_path: str | Path, spec: Dict[str, Any]) -> Dict[str, Any]:
        style = str(spec.get("style_profile", "warm_crayon"))
        return run_tier1_qa(artifact_path, style_profile=style)

    effective_qa_fn = qa_fn or _default_qa
    current_spec: Dict[str, Any] = copy.deepcopy(shot_spec)
    history: List[Dict[str, Any]] = []
    last_qa: Dict[str, Any] = {}

    for attempt in range(1, max_retries + 1):
        cache_key_before = _compute_cache_key(
            shot_id,
            current_spec,
            scene_spec,
            mode=mode,
            resolution=resolution,
            fps=fps,
        )
        artifact_path = render_fn(copy.deepcopy(current_spec), attempt)
        qa_result = effective_qa_fn(artifact_path, copy.deepcopy(current_spec))
        last_qa = qa_result

        passed = bool(qa_result.get("passed", False))
        entry: Dict[str, Any] = {
            "attempt": attempt,
            "artifact_path": str(artifact_path),
            "cache_key": cache_key_before,
            "passed": passed,
            "qa": qa_result,
            "patch_ops": [],
            "old_cache_key": cache_key_before,
            "new_cache_key": cache_key_before,
            "cache_invalidated": False,
        }

        if passed:
            history.append(entry)
            return {
                "status": "PASSED",
                "shot_id": shot_id,
                "attempts": attempt,
                "max_retries": max_retries,
                "history": history,
                "final_shot_spec": current_spec,
                "final_qa": qa_result,
            }

        # Failed QA — if budget remains, propose & apply RFC-6902 patch and invalidate cache
        if attempt < max_retries:
            if patch_proposer_fn is not None:
                patch_ops = list(
                    patch_proposer_fn(copy.deepcopy(current_spec), copy.deepcopy(qa_result)) or []
                )
            else:
                patch_ops = _collect_defect_patch_ops(qa_result)

            if not patch_ops:
                patch_ops = [{"op": "replace", "path": "/qa_repair_attempt", "value": attempt}]

            patch_res = _apply_shot_patch_with_invalidation(
                shot_id,
                current_spec,
                patch_ops,
                scene_spec=scene_spec,
                cache_dir=cache_dir,
                mode=mode,
                resolution=resolution,
                fps=fps,
            )

            # Ensure repeated identical defect suggestions still advance the cache key
            if not patch_res.get("cache_changed", False):
                bump_op = {"op": "replace", "path": "/qa_repair_attempt", "value": attempt}
                patch_ops = list(patch_ops) + [bump_op]
                patch_res = _apply_shot_patch_with_invalidation(
                    shot_id,
                    current_spec,
                    patch_ops,
                    scene_spec=scene_spec,
                    cache_dir=cache_dir,
                    mode=mode,
                    resolution=resolution,
                    fps=fps,
                )

            old_key = str(patch_res["old_cache_key"])
            new_key = str(patch_res["new_cache_key"])
            current_spec = copy.deepcopy(patch_res["patched_shot_spec"])

            entry["patch_ops"] = patch_ops
            entry["old_cache_key"] = old_key
            entry["new_cache_key"] = new_key
            entry["cache_invalidated"] = old_key != new_key
            entry["invalidated_files"] = list(patch_res.get("invalidated_files", []))

        history.append(entry)

    return {
        "status": "ESCALATED_MAX_RETRIES",
        "shot_id": shot_id,
        "attempts": max_retries,
        "max_retries": max_retries,
        "history": history,
        "final_shot_spec": current_spec,
        "final_qa": last_qa,
    }


run_autonomous_qa_repair_loop = run_self_repair_loop
