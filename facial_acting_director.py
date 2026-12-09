#!/usr/bin/env python3
"""
facial_acting_director.py — Kit v120.0.0 Living Facial Acting Pipeline
Unified deterministic facial acting controller:
  - Hybrid dry-audio RMS/spectral viseme lip-sync with 85ms visual anticipation
  - Framing-aware 3-shape Japanese kuchipaku quantization (WS on-3s, MS on-2s, CU/ECU expanded 6-viseme)
  - Multi-speaker isolated lip-sync track allocation (`build_multi_speaker_lipsync_tracks`)
  - 12-FPS-safe asymmetric natural blinking (55ms close -> 105ms full-closure hold -> 95ms open)
    with jittered intervals (2.1–3.4s normal, 2.6–3.8s fierce) and per-actor seed desync
  - Readable eye-lead gaze saccades (±8.5 px X, ±5.0 px Y) with crisp 85ms eye-dart transitions
  - 2–3 frame lagged head-follow deltas (`head_tilt_delta`, `head_nod_dy_delta`)
  - Dynamic silent `brow_dy` (±1.5 px breath + gaze/blink coupling)
  - Native expression mouth preservation (`viseme=None, mouth_open=None` when `speaking=False`)
"""
from __future__ import annotations

import math
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np


# Authentic 3-shape Japanese anime kuchipaku mapping (closed / half_open / wide_open)
KUCHIPAKU_MAP: Dict[str, Dict[str, Any]] = {
    "closed": {"viseme": "rest", "mouth_open": 0.0},
    "half_open": {"viseme": "oh", "mouth_open": 0.45},
    "wide_open": {"viseme": "ah", "mouth_open": 0.90},
}

_KUCHIPAKU_RANK: Dict[str, int] = {
    "closed": 0,
    "half_open": 1,
    "wide_open": 2,
}

_EXPANDED_VISEMES: Tuple[str, ...] = ("rest", "mm", "fv", "ee", "oh", "ah")


@dataclass(frozen=True)
class FacialActingState:
    emotion: str
    blink: float                         # 0.0 (open) .. 1.0 (closed)
    lid: float                           # base eyelid droop/squint
    gaze: Tuple[float, float]            # (gx, gy) design-space px
    brow_dy: float                       # -14 (raised) .. +12 (furrowed)
    viseme: Optional[str]                # None when silent; else "mm" | "ee" | "oh" | "ah" | "fv"
    mouth_open: Optional[float]          # None when silent; else 0.0 .. 1.0
    head_tilt: float                     # -8 .. +8 deg
    head_nod_dy: float                   # -6 .. +8 px
    head_tilt_delta: float = 0.0         # eye-lead lagged head tilt delta (deg)
    head_nod_dy_delta: float = 0.0       # eye-lead lagged head nod delta (px)
    lid_slope_deg: float = 0.0           # negative = fierce V-slant, positive = sad outer droop
    lower_lid_push: float = 0.0          # 0.0..0.45 cheek push on joy/smile/rage/squint
    glabella_tension: float = 0.0        # 0.0..1.0 brow-furrow crease intensity


def _hash01(a: float, b: float = 0.0) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0)."""
    v = math.sin(a * 12.9898 + b * 78.233 + 37.719) * 43758.5453
    return v - math.floor(v)


def build_lipsync_track(
    dry_wav_path: str | Path,
    *,
    fps: int = 24,
    anticipation_ms: float = 85.0,
) -> List[Tuple[str, float]]:
    """
    Analyze a DRY narration/dialogue WAV stem and return per-frame (viseme, mouth_open)
    shifted earlier by `anticipation_ms` (standard anime 2-frame visual lead).
    """
    p = Path(dry_wav_path)
    if not p.exists():
        return []
    with wave.open(str(p), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())

    dtype = np.int16 if sw == 2 else np.int8
    samples = np.frombuffer(raw, dtype=dtype).astype(np.float32)
    if n_ch > 1:
        samples = samples.reshape(-1, n_ch).mean(axis=1)
    peak = float(np.max(np.abs(samples))) + 1e-6
    samples /= peak

    hop = max(1, int(round(sr / float(fps))))
    n_frames = max(1, len(samples) // hop)
    raw_track: List[Tuple[str, float]] = []
    smooth_open = 0.0

    for i in range(n_frames):
        seg = samples[i * hop : (i + 1) * hop]
        if len(seg) < 16:
            raw_track.append(("rest", 0.0))
            continue
        rms = float(np.sqrt(np.mean(seg * seg)))
        zcr = float(np.mean(np.abs(np.diff(np.sign(seg)))) * 0.5)

        target_open = min(1.0, max(0.0, (rms - 0.035) * 4.2))
        alpha = 0.65 if target_open > smooth_open else 0.35
        smooth_open = alpha * target_open + (1.0 - alpha) * smooth_open

        if smooth_open < 0.08:
            vis = "rest"
        elif zcr > 0.34 and smooth_open < 0.28:
            vis = "fv"
        elif zcr > 0.22 and smooth_open < 0.35:
            vis = "ee"
        elif smooth_open > 0.58:
            vis = "ah"
        elif smooth_open > 0.30:
            vis = "oh"
        else:
            vis = "mm"
        raw_track.append((vis, round(smooth_open, 3)))

    # 85ms visual anticipation (shift track 2 frames earlier)
    lead = max(0, int(round((anticipation_ms / 1000.0) * fps)))
    if lead > 0 and len(raw_track) > lead:
        return raw_track[lead:] + [("rest", 0.0)] * lead
    return raw_track


def _unpack_lipsync_frame(frame: Union[Dict[str, Any], Tuple[str, float]]) -> Tuple[str, float, Dict[str, Any]]:
    """Extract (viseme, mouth_open, extra_fields) from either a dict or a (viseme, mouth_open) tuple."""
    if isinstance(frame, dict):
        vis = str(frame.get("viseme") or "rest").strip().lower()
        mo = float(frame.get("mouth_open") or 0.0)
        return vis, mo, dict(frame)
    vis = str(frame[0] or "rest").strip().lower()
    mo = float(frame[1] or 0.0)
    return vis, mo, {}


def _classify_kuchipaku_state(viseme: str, mouth_open: float) -> str:
    """Classify a raw viseme + mouth_open into one of 3 Japanese kuchipaku states."""
    vis = str(viseme or "rest").strip().lower()
    mo = float(mouth_open or 0.0)
    if vis in ("", "rest", "none", "closed") or mo < 0.14:
        return "closed"
    if vis == "ah" or mo >= 0.58:
        return "wide_open"
    return "half_open"


def quantize_kuchipaku_track(
    raw_track: Sequence[Union[Dict[str, Any], Tuple[str, float]]],
    *,
    framing: str = "MS",
    cadence_step: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Framing-aware Japanese 3-shape kuchipaku lip-sync quantizer:
      - framing == "WS": default cadence_step=3 (on-3s 8fps hold), strictly 3 shapes
        (closed->rest/0.0, half_open->oh/0.45, wide_open->ah/0.90) with kuchipaku_state.
      - framing == "MS": default cadence_step=2 (on-2s 12fps hold), strictly 3 shapes
        with kuchipaku_state.
      - framing in ("CU", "ECU"): preserves full expanded 6-viseme detail
        ("rest", "mm", "fv", "ee", "oh", "ah") and smooth continuous mouth_open
        envelope, while adding kuchipaku_state for telemetry.
    """
    if not raw_track:
        return []

    framing_norm = str(framing or "MS").strip().upper()
    n = len(raw_track)

    if framing_norm in ("CU", "ECU"):
        out_cu: List[Dict[str, Any]] = []
        for entry in raw_track:
            vis, mo, extra = _unpack_lipsync_frame(entry)
            if vis not in _EXPANDED_VISEMES:
                vis = "rest" if mo < 0.08 else ("ah" if mo > 0.58 else ("oh" if mo > 0.30 else "mm"))
            mo_clamped = round(max(0.0, min(1.0, mo)), 3)
            state = _classify_kuchipaku_state(vis, mo_clamped)
            row = dict(extra)
            row["viseme"] = vis
            row["mouth_open"] = mo_clamped
            row["kuchipaku_state"] = state
            out_cu.append(row)
        return out_cu

    if cadence_step is None:
        step = 3 if framing_norm == "WS" else 2
    else:
        step = max(1, int(cadence_step))

    out: List[Dict[str, Any]] = []
    for block_start in range(0, n, step):
        block_end = min(n, block_start + step)
        # Pick the peak (most open) kuchipaku state across the hold block so vocal
        # openings are never dropped on-2s / on-3s while holding steady across the step.
        best_state = "closed"
        best_rank = -1
        for idx in range(block_start, block_end):
            vis, mo, _ = _unpack_lipsync_frame(raw_track[idx])
            st = _classify_kuchipaku_state(vis, mo)
            rk = _KUCHIPAKU_RANK[st]
            if rk > best_rank:
                best_rank = rk
                best_state = st

        mapped = KUCHIPAKU_MAP[best_state]
        for idx in range(block_start, block_end):
            _, _, extra = _unpack_lipsync_frame(raw_track[idx])
            row = dict(extra)
            row["viseme"] = mapped["viseme"]
            row["mouth_open"] = mapped["mouth_open"]
            row["kuchipaku_state"] = best_state
            out.append(row)

    return out


def build_kuchipaku_track(
    audio_wav: str | Path,
    *,
    fps: int = 24,
    framing: str = "MS",
    cadence_step: Optional[int] = None,
    anticipation_ms: float = 85.0,
) -> List[Dict[str, Any]]:
    """
    Analyze a DRY dialogue WAV via `build_lipsync_track` and apply framing-aware
    Japanese kuchipaku quantization via `quantize_kuchipaku_track`.
    """
    raw = build_lipsync_track(audio_wav, fps=fps, anticipation_ms=anticipation_ms)
    return quantize_kuchipaku_track(raw, framing=framing, cadence_step=cadence_step)


def build_multi_speaker_lipsync_tracks(
    dialogue_lines: Sequence[Dict[str, Any]],
    total_duration_s: float,
    *,
    fps: int = 24,
    framing: str = "MS",
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Build speaker-isolated lip-sync tracks for a multi-speaker shot.
    Each entry in `dialogue_lines` has:
      {"actor_slot": "actor1"|"actor2"|"narrator", "start_s": float,
       "wav_path": str | Path, "framing": Optional[str]}
    Allocates zeroed/closed frame arrays of length `max(1, int(round(total_duration_s * fps)))`
    for each active `actor_slot`, then stamps each line's quantized track strictly into
    `[start_frame : start_frame + len(line_track)]` for that `actor_slot` only.
    """
    total_frames = max(1, int(round(float(total_duration_s) * float(fps))))
    tracks: Dict[str, List[Dict[str, Any]]] = {}

    for line in dialogue_lines:
        slot = str(line["actor_slot"])
        if slot not in tracks:
            tracks[slot] = [
                {
                    "viseme": KUCHIPAKU_MAP["closed"]["viseme"],
                    "mouth_open": KUCHIPAKU_MAP["closed"]["mouth_open"],
                    "kuchipaku_state": "closed",
                }
                for _ in range(total_frames)
            ]

    for line in dialogue_lines:
        slot = str(line["actor_slot"])
        start_s = float(line.get("start_s", 0.0))
        wav_path = line["wav_path"]
        line_framing = line.get("framing") or framing
        line_cadence = line.get("cadence_step", None)
        anticipation_ms = float(line.get("anticipation_ms", 85.0))

        line_track = build_kuchipaku_track(
            wav_path,
            fps=fps,
            framing=line_framing,
            cadence_step=line_cadence,
            anticipation_ms=anticipation_ms,
        )
        start_frame = int(round(start_s * float(fps)))
        dst = tracks[slot]
        for offset, frame_data in enumerate(line_track):
            fi = start_frame + offset
            if 0 <= fi < total_frames:
                dst[fi] = dict(frame_data)

    return tracks


def _blink_envelope(dt: float) -> float:
    """12-FPS-safe asymmetric blink envelope (255ms total: 55ms close, 105ms hold >=0.95, 95ms open).
    Because the full-closure plateau is 105ms (> 83.3ms frame step at 12fps), on-twos sampling
    is mathematically guaranteed to capture at least 1 closed cel per blink."""
    if dt < 0.0 or dt >= 0.255:
        return 0.0
    if dt < 0.055:
        return dt / 0.055
    if dt < 0.160:  # 105ms full-closure plateau (>= 95ms)
        return 1.0
    return max(0.0, 1.0 - (dt - 0.160) / 0.095)


def eval_blink(
    t_sec: float,
    *,
    seed: int = 0,
    emotion: str = "determined",
    transition_times: Sequence[float] = (),
) -> float:
    """Deterministic 12-FPS-safe asymmetric natural blink with jittered per-cycle intervals
    (2.1–3.4s normal, 2.6–3.8s fierce) and per-actor seed desynchronization."""
    best = 0.0
    # Force transition blink on emotion changes
    for tt in transition_times:
        val = _blink_envelope(t_sec - tt)
        if val > best:
            best = val

    em_l = str(emotion or "determined").strip().lower()
    if em_l in ("fierce", "fierce_raudra", "determined", "angry", "stern"):
        iv_lo, iv_hi = 2.6, 3.8
    elif em_l in ("sad", "worried", "weeping", "cry"):
        iv_lo, iv_hi = 1.7, 2.5
    else:
        iv_lo, iv_hi = 2.1, 3.4

    # Deterministic per-seed initial blink onset in [0.42s, 1.92s] so:
    #  1) actor1 (seed=0) and actor2 (seed=1) blink asynchronously, and
    #  2) every 3.0s shot captures at least one full blink even at 12fps.
    t_blink = 0.42 + _hash01(float(seed) + 1.13, 7.31) * 1.50
    if t_sec < 0.0:
        return best

    # Walk deterministic jittered intervals up to t_sec
    step_idx = 0
    while t_blink <= t_sec + 0.30 and step_idx < 5000:
        dt = t_sec - t_blink
        if 0.0 <= dt < 0.255:
            val = _blink_envelope(dt)
            if val > best:
                best = val
            break
        if t_blink > t_sec:
            break
        step_idx += 1
        jitter = _hash01(float(step_idx) * 1.73 + float(seed) * 5.17, float(seed) + 19.3)
        t_blink += iv_lo + jitter * (iv_hi - iv_lo)

    return best


_GAZE_BUCKET_CACHE: Dict[Tuple[int, int, Tuple[float, float]], Tuple[float, float]] = {}

_RESTING_EMOTION_LID: Dict[str, float] = {
    "determined": 0.14,
    "fierce": 0.18,
    "fierce_raudra": 0.18,
    "angry": 0.18,
    "serene": 0.08,
    "calm": 0.08,
    "peaceful": 0.08,
    "sad": 0.28,
    "weeping": 0.28,
    "worried": 0.22,
    "stern": 0.22,
    "joy": 0.16,
    "awe": 0.02,
    "meditative": 0.78,
}

# Coupled brow-lid acting presets: (lid_slope_deg, lower_lid_push, glabella_tension)
#   lid_slope_deg    : negative = fierce V-slant, positive = sad outer droop
#   lower_lid_push   : 0.0..0.45 lower eyelid cheek push (joy/smile/rage/squint)
#   glabella_tension : 0.0..1.0 medial brow-furrow crease intensity
_EMOTION_BROW_LID_PRESETS: Dict[str, Tuple[float, float, float]] = {
    "fierce":        (-11.0, 0.26, 0.90),
    "fierce_raudra": (-12.5, 0.30, 0.95),
    "raudra":        (-12.5, 0.30, 0.95),
    "angry":         (-10.5, 0.24, 0.85),
    "rage":          (-12.0, 0.32, 0.95),
    "wrath":         (-12.0, 0.28, 0.92),
    "stern":         (-7.5,  0.18, 0.65),
    "determined":    (-5.5,  0.12, 0.45),
    "joy":           (1.0,   0.38, 0.0),
    "smile":         (0.5,   0.28, 0.0),
    "happy":         (1.0,   0.34, 0.0),
    "laugh":         (1.5,   0.42, 0.0),
    "sad":           (9.0,   0.08, 0.35),
    "grief":         (11.5,  0.16, 0.52),
    "weeping":       (11.0,  0.18, 0.50),
    "cry":           (11.0,  0.20, 0.55),
    "worried":       (7.5,   0.06, 0.40),
    "surprised":     (0.0,   0.0,  0.0),
    "shock":         (-2.0,  0.0,  0.18),
    "awe":           (0.0,   0.0,  0.0),
    "devotion":      (1.0,   0.08, 0.0),
    "meditative":    (2.0,   0.04, 0.0),
    "calm":          (0.0,   0.0,  0.0),
    "serene":        (0.0,   0.0,  0.0),
    "peaceful":      (0.0,   0.0,  0.0),
    "neutral":       (0.0,   0.0,  0.0),
}


def _raw_gaze_bucket(bucket: int, seed: int, base_target: Tuple[float, float]) -> Tuple[float, float]:
    f1 = _hash01(float(bucket), float(seed) + 1.0)
    f2 = _hash01(float(bucket) * 3.17 + 11.4, float(seed) * 2.31 + 5.7)
    gx = base_target[0] + (f1 - 0.5) * 17.0  # ±8.5 px design-space travel
    gy = base_target[1] + (f2 - 0.5) * 10.0  # ±5.0 px design-space travel
    return (gx, gy)


def _gaze_bucket_target(bucket: int, seed: int, base_target: Tuple[float, float]) -> Tuple[float, float]:
    """Deterministic gaze target for a saccade hold bucket (±8.5 px X, ±5.0 px Y),
    guaranteeing minimum inter-bucket travel >= 6.0 design px so eyes never stall."""
    bt = (float(base_target[0]), float(base_target[1]))
    key = (int(bucket), int(seed), bt)
    cached = _GAZE_BUCKET_CACHE.get(key)
    if cached is not None:
        return cached

    if bucket <= -2:
        val = _raw_gaze_bucket(bucket, seed, bt)
        _GAZE_BUCKET_CACHE[key] = val
        return val

    # Iteratively populate from -2 up to `bucket` to avoid deep recursion on long shots
    start_b = -2
    for b in range(bucket - 1, -3, -1):
        if (b, int(seed), bt) in _GAZE_BUCKET_CACHE:
            start_b = b
            break
    if (start_b, int(seed), bt) not in _GAZE_BUCKET_CACHE:
        _GAZE_BUCKET_CACHE[(start_b, int(seed), bt)] = _raw_gaze_bucket(start_b, seed, bt)

    prev_x, prev_y = _GAZE_BUCKET_CACHE[(start_b, int(seed), bt)]
    for b in range(start_b + 1, int(bucket) + 1):
        gx, gy = _raw_gaze_bucket(b, seed, bt)
        if math.hypot(gx - prev_x, gy - prev_y) < 6.0:
            # Flip sign relative to base_target first
            ox = gx - bt[0]
            oy = gy - bt[1]
            gx = bt[0] - ox
            gy = bt[1] - oy
            if math.hypot(gx - prev_x, gy - prev_y) < 6.0:
                # Guarantee >= 6.0 px travel away from previous bucket
                sign_x = -1.0 if (prev_x - bt[0]) >= 0.0 else 1.0
                gx = bt[0] + sign_x * max(6.5, min(8.5, abs(ox) + 4.5))
                if math.hypot(gx - prev_x, gy - prev_y) < 6.0:
                    gx = prev_x + sign_x * 6.5
                    gx = max(bt[0] - 8.5, min(bt[0] + 8.5, gx))
        _GAZE_BUCKET_CACHE[(b, int(seed), bt)] = (gx, gy)
        prev_x, prev_y = gx, gy

    return _GAZE_BUCKET_CACHE[key]


def eval_gaze(
    t_sec: float,
    *,
    seed: int = 0,
    base_target: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[float, float]:
    """Step-and-hold physiological eye saccades with readable design-space travel
    (±8.5 px X, ±5.0 px Y) and crisp 85ms eye-dart transitions (never sine-wave float!)."""
    period = 1.35
    dart_dur = 0.085  # ~2 frames at 24fps: crisp dart, then steady hold
    t_shifted = float(t_sec) + (float(seed) * 0.43)
    bucket = int(math.floor(t_shifted / period))
    local_t = t_shifted - bucket * period

    curr_x, curr_y = _gaze_bucket_target(bucket, seed, base_target)
    if local_t < dart_dur:
        prev_x, prev_y = _gaze_bucket_target(bucket - 1, seed, base_target)
        u = max(0.0, min(1.0, local_t / dart_dur))
        # Smoothstep for crisp saccade acceleration/deceleration
        s = u * u * (3.0 - 2.0 * u)
        gx = prev_x + (curr_x - prev_x) * s
        gy = prev_y + (curr_y - prev_y) * s
    else:
        gx, gy = curr_x, curr_y

    return (round(gx, 2), round(gy, 2))


def evaluate_facial_acting(
    t_sec: float,
    *,
    emotion_arc: Sequence[Tuple[float, str]] = ((0.0, "determined"),),
    speaking: bool = False,
    lipsync_track: Optional[Sequence[Union[Tuple[str, float], Dict[str, Any]]]] = None,
    fps: int = 24,
    seed: int = 0,
    base_gaze: Tuple[float, float] = (0.0, 0.0),
) -> FacialActingState:
    """Evaluate complete FacialActingState at exact timestamp `t_sec`."""
    active_em = emotion_arc[0][1]
    trans_times: List[float] = []
    for idx, (te, em) in enumerate(emotion_arc):
        if idx > 0:
            trans_times.append(te)
        if t_sec >= te:
            active_em = em

    blink = eval_blink(t_sec, seed=seed, emotion=active_em, transition_times=trans_times)
    gaze = eval_gaze(t_sec, seed=seed, base_target=base_gaze)

    # Eye-lead head follow-through: 2–3 frame lag behind gaze shifts
    lag_sec = 2.5 / float(max(1, fps))
    gaze_lag = eval_gaze(max(0.0, t_sec - lag_sec), seed=seed, base_target=base_gaze)
    dgx_lag = gaze_lag[0] - base_gaze[0]
    dgy_lag = gaze_lag[1] - base_gaze[1]
    head_tilt_delta = max(-6.0, min(6.0, dgx_lag * 0.42))
    head_nod_dy_delta = max(-5.0, min(5.0, dgy_lag * 0.55))

    viseme: Optional[str] = None
    mouth_open: Optional[float] = None
    if speaking and lipsync_track:
        fi = min(len(lipsync_track) - 1, max(0, int(round(t_sec * fps))))
        entry = lipsync_track[fi]
        if isinstance(entry, dict):
            v_raw = entry.get("viseme", "rest")
            mo_raw = entry.get("mouth_open", 0.0)
        else:
            v_raw, mo_raw = entry
        if str(v_raw or "").strip().lower() in ("", "rest", "none") and float(mo_raw or 0.0) < 0.05:
            viseme = None
            mouth_open = None
        else:
            viseme = v_raw
            mouth_open = round(float(mo_raw), 3)
    elif speaking:
        # Procedural syllable cadence fallback when no dry WAV provided
        cyc = math.sin(t_sec * 16.5 + seed) * 0.5 + 0.5
        mo_val = cyc * 0.72
        if mo_val > 0.52:
            viseme = "ah"
            mouth_open = round(mo_val, 3)
        elif mo_val > 0.28:
            viseme = "oh"
            mouth_open = round(mo_val, 3)
        else:
            viseme = None
            mouth_open = None

    # Micro head-nod & dynamic brow emphasis
    if speaking:
        mo_eff = float(mouth_open or 0.0)
        head_nod_dy = mo_eff * 3.8 + math.sin(t_sec * 2.4 + seed) * 1.2
        head_tilt = math.sin(t_sec * 1.1 + seed) * 2.6
        brow_dy = -mo_eff * 4.5 + math.sin(t_sec * 1.45 + seed * 0.7) * 0.8
    else:
        head_nod_dy = math.sin(t_sec * 1.6 + seed) * 1.4
        head_tilt = math.sin(t_sec * 0.75 + seed) * 1.5
        base_brow = 2.0 if active_em in ("fierce", "fierce_raudra", "determined", "angry", "stern") else -1.5
        breath_brow = math.sin(t_sec * 1.45 + seed * 0.7) * 3.5  # ±3.5 px breath/reaction travel
        gaze_brow = -(gaze[1] - base_gaze[1]) * 0.35             # subtle brow lift on upward gaze
        blink_brow = blink * 3.0                                 # +3.0 px blink-coupled brow dip
        t_shifted_b = float(t_sec) + (float(seed) * 0.43)
        local_sac_t = t_shifted_b - math.floor(t_shifted_b / 1.35) * 1.35
        saccade_lift = -3.5 * math.exp(-local_sac_t / 0.12) if local_sac_t < 0.35 else 0.0
        brow_dy = base_brow + breath_brow + gaze_brow + blink_brow + saccade_lift

    em_key = str(active_em or "determined").strip().lower()
    base_lid = _RESTING_EMOTION_LID.get(em_key, 0.10)
    gaze_lid = 0.08 * max(0.0, gaze[1] / 5.0)
    pre_blink = eval_blink(t_sec + 0.085, seed=seed, emotion=active_em, transition_times=trans_times)
    pre_blink_lid = 0.12 * pre_blink * max(0.0, 1.0 - blink)
    lid = round(max(0.0, min(0.85, base_lid + gaze_lid + pre_blink_lid)), 3)

    # Coupled brow-lid acting (Kit v126.0.0)
    base_slope, base_push, base_glab = _EMOTION_BROW_LID_PRESETS.get(em_key, (0.0, 0.0, 0.0))
    if em_key in ("calm", "serene", "peaceful", "neutral"):
        lid_slope_deg = 0.0
        lower_lid_push = 0.0
        glabella_tension = 0.0
    else:
        # Subtle dynamic coupling with brow_dy and speaking energy
        brow_furrow_extra = max(0.0, (brow_dy - 1.5) * 0.03) if base_glab > 0.0 else 0.0
        speak_push_extra = float(mouth_open or 0.0) * 0.06 if base_push > 0.0 else 0.0
        slope_breath = math.sin(t_sec * 1.3 + seed * 0.9) * 0.45 if abs(base_slope) > 0.5 else 0.0
        lid_slope_deg = max(-18.0, min(18.0, base_slope + slope_breath))
        lower_lid_push = max(0.0, min(0.45, base_push + speak_push_extra))
        glabella_tension = max(0.0, min(1.0, base_glab + brow_furrow_extra))

    return FacialActingState(
        emotion=active_em,
        blink=round(blink, 3),
        lid=lid,
        gaze=gaze,
        brow_dy=round(brow_dy, 2),
        viseme=viseme,
        mouth_open=mouth_open,
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        head_tilt_delta=round(head_tilt_delta, 2),
        head_nod_dy_delta=round(head_nod_dy_delta, 2),
        lid_slope_deg=round(lid_slope_deg, 2),
        lower_lid_push=round(lower_lid_push, 3),
        glabella_tension=round(glabella_tension, 3),
    )


# Convenience alias for coupled brow-lid facial acting direction
direct_facial_acting = evaluate_facial_acting
