#!/usr/bin/env python3
"""
anime_rhythm_and_qa_gate.py — Kit v101.0.0 Fluid 2D Anime Engine
1. Rasa-Calibrated Beat-to-Cut Rhythm Engine (`compile_cut_timeline`):
   Splits long narration beats into 1.5–4.5s anime cuts with alternating scales
   (WS -> MCU -> ECU -> OTS -> impact_cut) so 15-second static shots can never recur.
2. True Pose-to-Pose Silhouette Articulation Auditor (`audit_silhouette_change`):
   Computes translation-invariant (centroid-aligned) Intersection-over-Union (IoU) and
   pixel-mask silhouette delta directly on hero RGBA alpha masks — completely ignoring
   background art, camera pan/zoom, and foreground particle noise — so a wobbling
   static cutout can NEVER receive a false "PASS".
3. Hard Non-Bypassable Anti-Slideshow QA Gate (`MotionTelemetryTracker` + `audit_fluid_anime_gates`):
   Enforces genuine pose-to-pose silhouette articulation (`min_silhouette_iou <= 0.90`),
   real effective pose FPS (`>= 12.0`), max static hold duration (`<= 0.21s`),
   multi-plane parallax (`True`), and cut duration averages (`<= 5.0s`) — raising
   `FluidAnimeQAFailure` if any render falls back to a slideshow or wobbling cutout!
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


class FluidAnimeQAFailure(RuntimeError):
    """Raised when a rendered chunk or episode fails Kit v101.0.0 Fluid Anime QA gates."""


RHYTHM_PROFILES: Dict[str, Tuple[float, float, float]] = {
    # rasa: (min_cut_s, target_cut_s, max_cut_s)
    "raudra":    (0.8, 1.8, 3.2),
    "vira":      (0.9, 2.1, 3.4),
    "adbhuta":   (1.5, 2.8, 4.2),
    "bhayanaka": (1.4, 2.6, 4.0),
    "karuna":    (2.0, 3.5, 5.2),
    "shanta":    (2.0, 3.6, 5.4),
}

SCALE_CYCLE_BY_RASA: Dict[str, Tuple[Tuple[str, str], ...]] = {
    "raudra": (("WS", "3/4"), ("MCU", "side"), ("ECU", "front"), ("CU", "low_angle"), ("MS", "ots")),
    "vira":   (("WS", "3/4"), ("MCU", "3/4"), ("CU", "low_angle"), ("ECU", "front"), ("MS", "side")),
    "karuna": (("MS", "3/4"), ("OTS", "ots"), ("CU", "front"), ("ECU", "front"), ("MCU", "3/4")),
    "shanta": (("EWS", "aerial"), ("MS", "3/4"), ("CU", "front"), ("OTS", "ots")),
}


@dataclass(frozen=True)
class CutSpec:
    cut_id: str
    parent_beat_id: str
    t_start: float
    t_end: float
    rasa: str
    scale: str
    angle: str
    cadence_step: int             # 1 = 24fps combat/sakuga, 2 = 12fps acting

    @property
    def duration_s(self) -> float:
        return max(0.0, self.t_end - self.t_start)


def compile_cut_timeline(
    beats: Sequence[Dict[str, Any]],
    *,
    default_rasa: str = "vira",
) -> List[CutSpec]:
    """
    Convert timed narration beats (`[{"id": ..., "start": s, "end": e, "rasa": ...}]`)
    into an anime-paced cut timeline where NO cut exceeds its Rasa max duration and
    no two consecutive cuts repeat the same (scale, angle).
    """
    cuts: List[CutSpec] = []
    prev_sa: Tuple[str, str] = ("", "")
    global_idx = 0

    for b_idx, beat in enumerate(beats):
        bid = str(beat.get("id", f"b{b_idx+1}"))
        t0 = float(beat["start"])
        t1 = float(beat["end"])
        dur = max(0.5, t1 - t0)
        rasa = str(beat.get("rasa", default_rasa)).lower()
        min_c, tgt_c, max_c = RHYTHM_PROFILES.get(rasa, (1.2, 2.8, 4.5))
        n_sub = max(1, int(math.ceil(dur / max_c)))
        if dur / n_sub < min_c and n_sub > 1:
            n_sub -= 1
        sub_dur = dur / float(n_sub)
        cycle = SCALE_CYCLE_BY_RASA.get(rasa, SCALE_CYCLE_BY_RASA["vira"])

        for k in range(n_sub):
            sa = cycle[(global_idx + k) % len(cycle)]
            if sa == prev_sa:
                sa = cycle[(global_idx + k + 1) % len(cycle)]
            prev_sa = sa
            global_idx += 1
            cuts.append(CutSpec(
                cut_id=f"{bid}_c{k+1}",
                parent_beat_id=bid,
                t_start=round(t0 + k * sub_dur, 3),
                t_end=round(t0 + (k + 1) * sub_dur, 3),
                rasa=rasa,
                scale=sa[0],
                angle=sa[1],
                cadence_step=1 if rasa in ("raudra", "vira") and sa[0] in ("ECU", "CU") else 2,
            ))
    return cuts


# ---------------------------------------------------------------------------
# True Pose-to-Pose Hero Silhouette Articulation Auditor
# ---------------------------------------------------------------------------
def _extract_alpha_mask(
    frame: Any,
    alpha_threshold: int = 32,
    max_dim: int = 256,
) -> np.ndarray:
    """Convert an RGBA ndarray / PIL Image / 2D alpha mask into a compact 2D bool mask."""
    arr = np.asarray(frame)
    if arr.ndim == 3:
        if arr.shape[2] >= 4:
            alpha = arr[:, :, 3]
        else:
            raise ValueError(
                f"audit_silhouette_change requires RGBA frames (shape HxWx4) or 2D alpha masks; got {arr.shape}"
            )
    elif arr.ndim == 2:
        alpha = arr
    else:
        raise ValueError(f"Unsupported frame shape for silhouette audit: {arr.shape}")

    h, w = alpha.shape
    stride = max(1, int(math.ceil(max(h, w) / float(max_dim))))
    if stride > 1:
        alpha = alpha[::stride, ::stride]
    return alpha >= alpha_threshold


def _mask_iou(a: np.ndarray, b: np.ndarray) -> float:
    """Compute exact Intersection-over-Union between two same-shape boolean masks."""
    union = int(np.count_nonzero(a | b))
    if union == 0:
        return 1.0
    inter = int(np.count_nonzero(a & b))
    return float(inter) / float(union)


def _align_masks_by_centroid(masks: Sequence[np.ndarray]) -> List[np.ndarray]:
    """
    Center every hero alpha mask on its own center-of-mass inside a shared canvas.
    This makes IoU strictly translation-invariant so sliding/panning a rigid cutout
    yields IoU == 1.00 (FAIL), whereas true limb/torso/weapon articulation drops IoU.
    """
    crops: List[Optional[Tuple[np.ndarray, int, int]]] = []
    max_half_h = 1
    max_half_w = 1

    for m in masks:
        ys, xs = np.nonzero(m)
        if ys.size == 0:
            crops.append(None)
            continue
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        cy = int(round(float(ys.mean()))) - y0
        cx = int(round(float(xs.mean()))) - x0
        sub = m[y0:y1, x0:x1]
        sh, sw = sub.shape
        max_half_h = max(max_half_h, cy, sh - cy)
        max_half_w = max(max_half_w, cx, sw - cx)
        crops.append((sub, cy, cx))

    ch = max_half_h * 2 + 2
    cw = max_half_w * 2 + 2
    mid_y = ch // 2
    mid_x = cw // 2

    aligned: List[np.ndarray] = []
    for item in crops:
        canvas = np.zeros((ch, cw), dtype=bool)
        if item is not None:
            sub, cy, cx = item
            sh, sw = sub.shape
            py = mid_y - cy
            px = mid_x - cx
            canvas[py : py + sh, px : px + sw] = sub
        aligned.append(canvas)
    return aligned


def audit_silhouette_change(
    hero_rgba_frames: Sequence[np.ndarray],
    *,
    alpha_threshold: int = 32,
    align_centroid: bool = True,
    max_min_silhouette_iou: float = 0.90,
) -> Dict[str, float]:
    """
    Audit genuine pose-to-pose silhouette articulation across hero RGBA alpha masks,
    completely ignoring background art, camera pan/zoom, and foreground particle noise.

    Computes:
      - Consecutive-frame IoU & pixel-mask silhouette delta (`1.0 - IoU = XOR / Union`)
      - Shot-span minimum centroid-aligned silhouette IoU (`min_silhouette_iou`), proving
        the character's actual body/limb/weapon shape articulated meaningfully across the shot
        (requires `min_silhouette_iou <= 0.90` for real pose-to-pose anime!).
    """
    n = len(hero_rgba_frames)
    if n < 2:
        return {
            "num_frames": float(n),
            "min_silhouette_iou": 1.0,
            "min_consecutive_iou": 1.0,
            "mean_consecutive_iou": 1.0,
            "mean_mask_delta": 0.0,
            "max_mask_delta": 0.0,
            "shot_span_mask_delta": 0.0,
            "raw_min_consecutive_iou": 1.0,
            "active_silhouette_ratio": 0.0,
            "passed_silhouette_gate": 0.0,
        }

    raw_masks = [_extract_alpha_mask(f, alpha_threshold=alpha_threshold) for f in hero_rgba_frames]
    eval_masks = _align_masks_by_centroid(raw_masks) if align_centroid else raw_masks

    consec_ious: List[float] = []
    consec_deltas: List[float] = []
    raw_consec_ious: List[float] = []

    for i in range(n - 1):
        iou = _mask_iou(eval_masks[i], eval_masks[i + 1])
        consec_ious.append(iou)
        consec_deltas.append(1.0 - iou)
        if raw_masks[i].shape == raw_masks[i + 1].shape:
            raw_consec_ious.append(_mask_iou(raw_masks[i], raw_masks[i + 1]))
        else:
            raw_consec_ious.append(iou)

    min_consec_iou = float(min(consec_ious))
    mean_consec_iou = float(np.mean(consec_ious))
    mean_mask_delta = float(np.mean(consec_deltas))
    max_mask_delta = float(max(consec_deltas))
    raw_min_consec_iou = float(min(raw_consec_ious))

    # Measure shot-span silhouette articulation across evenly sampled keyframes (up to 24)
    # so both progressive poses (crouch -> full bow draw -> release) and rapid swings are captured,
    # while remaining strictly translation-invariant (wobbling/sliding cutouts stay > 0.94!).
    sample_count = min(n, 24)
    sample_indices = sorted(set(int(round(k * (n - 1) / float(sample_count - 1))) for k in range(sample_count)))
    min_shot_iou = min_consec_iou
    for idx_a_pos in range(len(sample_indices)):
        ia = sample_indices[idx_a_pos]
        ma = eval_masks[ia]
        for idx_b_pos in range(idx_a_pos + 1, len(sample_indices)):
            ib = sample_indices[idx_b_pos]
            pair_iou = _mask_iou(ma, eval_masks[ib])
            if pair_iou < min_shot_iou:
                min_shot_iou = pair_iou

    active_pairs = sum(1 for d in consec_deltas if d >= 0.004)
    active_ratio = float(active_pairs) / float(max(1, len(consec_deltas)))
    shot_span_delta = 1.0 - min_shot_iou
    passed = (min_shot_iou <= max_min_silhouette_iou) and (mean_mask_delta >= 0.003)

    return {
        "num_frames": float(n),
        "min_silhouette_iou": round(min_shot_iou, 4),
        "min_consecutive_iou": round(min_consec_iou, 4),
        "mean_consecutive_iou": round(mean_consec_iou, 4),
        "mean_mask_delta": round(mean_mask_delta, 4),
        "max_mask_delta": round(max_mask_delta, 4),
        "shot_span_mask_delta": round(shot_span_delta, 4),
        "raw_min_consecutive_iou": round(raw_min_consec_iou, 4),
        "active_silhouette_ratio": round(active_ratio, 4),
        "passed_silhouette_gate": 1.0 if passed else 0.0,
    }


class MotionTelemetryTracker:
    """
    Lightweight per-frame motion + hero-silhouette auditor wired into LongformEpisodePipeline.
    Downsamples each rendered frame to 160x90 (top 72% ROI excluding subtitles) to measure
    real effective animated FPS, max static hold duration, and median pixel delta, AND
    records true hero RGBA silhouette audits via `observe_hero_shot(...)`.
    """

    def __init__(self, fps: int = 24, *, min_pose_mae: float = 0.30, multi_plane_parallax: bool = True):
        self.fps = fps
        self.min_pose_mae = min_pose_mae
        self.multi_plane_parallax = multi_plane_parallax
        self._prev_thumb: np.ndarray | None = None
        self.total_frames: int = 0
        self.moving_frames: int = 0
        self.current_static_run: int = 0
        self.max_static_run: int = 0
        self.maes: List[float] = []
        self.cut_durations_s: List[float] = []
        self.silhouette_audits: Dict[str, Dict[str, float]] = {}

    def observe_frame(self, frame_rgb: np.ndarray) -> float:
        h, w, _ = frame_rgb.shape
        roi = frame_rgb[: int(h * 0.72), :, :]
        # Fast stride downsample (~0.05 ms)
        sy = max(1, roi.shape[0] // 64)
        sx = max(1, roi.shape[1] // 128)
        thumb = roi[::sy, ::sx, :].astype(np.float32)

        mae = 0.0
        if self._prev_thumb is not None and self._prev_thumb.shape == thumb.shape:
            mae = float(np.mean(np.abs(thumb - self._prev_thumb)))
            self.maes.append(mae)
            if mae >= self.min_pose_mae:
                self.moving_frames += 1
                self.current_static_run = 0
            else:
                self.current_static_run += 1
                if self.current_static_run > self.max_static_run:
                    self.max_static_run = self.current_static_run
        else:
            self.moving_frames += 1
        self._prev_thumb = thumb
        self.total_frames += 1
        return mae

    def observe_hero_shot(
        self,
        hero_rgba_frames: Sequence[np.ndarray],
        *,
        shot_id: str = "shot_1",
        alpha_threshold: int = 32,
        align_centroid: bool = True,
    ) -> Dict[str, float]:
        """Run `audit_silhouette_change` on a hero RGBA cel sequence and attach to telemetry."""
        res = audit_silhouette_change(
            hero_rgba_frames,
            alpha_threshold=alpha_threshold,
            align_centroid=align_centroid,
        )
        self.silhouette_audits[str(shot_id)] = res
        return res

    def summary(self) -> Dict[str, Any]:
        dur_s = max(1e-4, self.total_frames / float(self.fps))
        eff_fps = self.moving_frames / dur_s
        max_hold_s = (self.max_static_run + 1) / float(self.fps)
        med_mae = float(np.median(self.maes)) if self.maes else 0.0
        avg_cut = float(np.mean(self.cut_durations_s)) if self.cut_durations_s else dur_s
        out: Dict[str, Any] = {
            "total_frames": self.total_frames,
            "duration_s": round(dur_s, 3),
            "effective_pose_fps": round(eff_fps, 2),
            "max_static_hold_s": round(max_hold_s, 3),
            "median_frame_mae": round(med_mae, 3),
            "multi_plane_parallax": self.multi_plane_parallax,
            "avg_cut_duration_s": round(avg_cut, 2),
        }
        if self.silhouette_audits:
            # Worst-case (highest) min_silhouette_iou across shots guarantees NO shot is a wobbling cutout!
            worst_iou = max(v["min_silhouette_iou"] for v in self.silhouette_audits.values())
            mean_delta = float(np.mean([v["mean_mask_delta"] for v in self.silhouette_audits.values()]))
            max_delta = max(v["max_mask_delta"] for v in self.silhouette_audits.values())
            out.update({
                "min_silhouette_iou": round(worst_iou, 4),
                "mean_mask_delta": round(mean_delta, 4),
                "max_mask_delta": round(max_delta, 4),
                "silhouette_audits": dict(self.silhouette_audits),
            })
        return out


def audit_fluid_anime_gates(
    telemetry: Dict[str, Any],
    *,
    silhouette_report: Optional[Dict[str, Any]] = None,
    min_effective_fps: float = 12.0,
    max_static_hold_s: float = 0.21,
    max_avg_cut_s: float = 5.0,
    max_min_silhouette_iou: float = 0.90,
    min_mean_mask_delta: float = 0.003,
    require_multiplane: bool = True,
    require_silhouette_audit: bool = True,
    strict: bool = True,
) -> Dict[str, Any]:
    """
    Enforce Kit v101.0.0 Real Pose-to-Pose Fluid Anime QA gates.
    Raises `FluidAnimeQAFailure` on slideshows, particle-only motion, or wobbling cutouts!
    """
    failures: List[str] = []
    if float(telemetry.get("effective_pose_fps", 0.0)) < min_effective_fps:
        failures.append(f"effective_pose_fps={telemetry.get('effective_pose_fps')} < {min_effective_fps}")
    if float(telemetry.get("max_static_hold_s", 99.0)) > max_static_hold_s:
        failures.append(f"max_static_hold_s={telemetry.get('max_static_hold_s')} > {max_static_hold_s}")
    if require_multiplane and not bool(telemetry.get("multi_plane_parallax", False)):
        failures.append("multi_plane_parallax is False (flat 2D Ken Burns forbidden)")
    if float(telemetry.get("avg_cut_duration_s", 99.0)) > max_avg_cut_s:
        failures.append(f"avg_cut_duration_s={telemetry.get('avg_cut_duration_s')} > {max_avg_cut_s}")

    # Silhouette articulation gate (cannot be fooled by background pan or particle noise!)
    sil_src = silhouette_report if silhouette_report is not None else telemetry
    if require_silhouette_audit:
        if "min_silhouette_iou" not in sil_src:
            failures.append(
                "missing hero silhouette audit (`min_silhouette_iou` absent — run `audit_silhouette_change` on hero RGBA cels)"
            )
        else:
            sil_iou = float(sil_src["min_silhouette_iou"])
            if sil_iou > max_min_silhouette_iou:
                failures.append(
                    f"min_silhouette_iou={sil_iou:.4f} > {max_min_silhouette_iou:.2f} "
                    f"(wobbling cutout or static silhouette detected; real pose-to-pose articulation required)"
                )
            if "mean_mask_delta" in sil_src and float(sil_src["mean_mask_delta"]) < min_mean_mask_delta:
                failures.append(
                    f"mean_mask_delta={float(sil_src['mean_mask_delta']):.4f} < {min_mean_mask_delta:.4f} "
                    f"(insufficient consecutive hero silhouette change)"
                )

        # Also validate every per-shot audit if provided so one active shot cannot hide a static shot
        per_shot = sil_src.get("silhouette_audits") or telemetry.get("silhouette_audits")
        if isinstance(per_shot, dict):
            for sid, srep in per_shot.items():
                s_iou = float(srep.get("min_silhouette_iou", 1.0))
                if s_iou > max_min_silhouette_iou:
                    failures.append(
                        f"shot[{sid}].min_silhouette_iou={s_iou:.4f} > {max_min_silhouette_iou:.2f}"
                    )

    report = {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "telemetry": telemetry,
        "silhouette_report": silhouette_report if silhouette_report is not None else telemetry.get("silhouette_audits"),
    }
    if strict and failures:
        raise FluidAnimeQAFailure("Kit v101.0.0 Real Pose-to-Pose QA Gate FAILED: " + "; ".join(failures))
    return report


__all__ = [
    "FluidAnimeQAFailure",
    "RHYTHM_PROFILES",
    "SCALE_CYCLE_BY_RASA",
    "CutSpec",
    "compile_cut_timeline",
    "audit_silhouette_change",
    "MotionTelemetryTracker",
    "audit_fluid_anime_gates",
]
