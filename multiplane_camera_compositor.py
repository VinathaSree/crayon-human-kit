#!/usr/bin/env python3
"""
multiplane_camera_compositor.py — Kit v129.0.0 Theatrical Multiplane Camera Engine
True 5-plane 2.5D Multi-Plane Camera Rig running on-1s (24fps) over on-2s/on-1s characters:
  - far_bg:   0.15x pan, 0.25x zoom, 0.35x shake (sky, sun, distant ridges; supports 8% overscan)
  - mid_bg:   0.50x pan, 0.62x zoom, 0.70x shake (armies, chariots, tents, dust banks)
  - hero:     1.00x pan, 1.00x zoom, 1.00x shake (articulated native puppets; supports 8% overscan)
  - fg_actor: 1.35x pan, 1.25x zoom, 1.22x shake (OTS foreground actor plane, z=0.18, rack-focus DoF)
  - fg:       1.60x pan, 1.45x zoom, 1.38x shake (silhouettes, banners, sparks, bokeh)
Includes sub-pixel affine transforms (`compute_plane_affine`), 8% overscan crop safety
(zero BORDER_REPLICATE streaks), Dutch tilt, `warpPerspective` vertical keystone pitch
(`LOW_HERO` / `HIGH_GOD`), anti-aliased ImpactImpulse trauma shake + instant 1-frame
directional recoil punch, actor-to-actor rack-focus DoF, and declarative camera presets.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

import numpy as np
from PIL import Image, ImageFilter

try:
    import cv2  # type: ignore
    _HAS_CV2 = True
except Exception:
    cv2 = None
    _HAS_CV2 = False


# Kit v112.0.0: 8% overscan margin (+96px H / +54px V -> 1472x828 centered on 1280x720)
OVERSCAN_PAD_X_1280: int = 96
OVERSCAN_PAD_Y_720: int = 54


def get_overscan_padding(out_size: Tuple[int, int] = (1280, 720)) -> Tuple[int, int]:
    """Return symmetric (pad_x, pad_y) overscan pixels for `out_size` (+96, +54 for 1280x720)."""
    out_w, out_h = int(out_size[0]), int(out_size[1])
    pad_x = int(round(out_w * (OVERSCAN_PAD_X_1280 / 1280.0)))
    pad_y = int(round(out_h * (OVERSCAN_PAD_Y_720 / 720.0)))
    return pad_x, pad_y


@dataclass(frozen=True)
class PlaneDepthSpec:
    name: str
    z: float
    pan_mult: float
    zoom_mult: float
    roll_weight: float
    shake_weight: float


PLANE_SPECS_V101: Dict[str, PlaneDepthSpec] = {
    "far_bg":   PlaneDepthSpec("far_bg",   1.00, 0.15, 0.25, 0.80, 0.35),
    "mid_bg":   PlaneDepthSpec("mid_bg",   0.68, 0.50, 0.62, 0.92, 0.70),
    "hero":     PlaneDepthSpec("hero",     0.50, 1.00, 1.00, 1.00, 1.00),
    "fg_actor": PlaneDepthSpec("fg_actor", 0.18, 1.35, 1.25, 1.06, 1.22),
    "fg":       PlaneDepthSpec("fg",       0.06, 1.60, 1.45, 1.12, 1.38),
}

PLANE_DEPTHS: Dict[str, float] = {k: v.z for k, v in PLANE_SPECS_V101.items()}
PLANE_PARALLAX: Dict[str, float] = {k: v.pan_mult for k, v in PLANE_SPECS_V101.items()}


def get_plane_spec(name: str, *, floor_locked: bool = False) -> PlaneDepthSpec:
    """Return the effective PlaneDepthSpec for `name`, honoring `floor_locked` interior binding."""
    spec = PLANE_SPECS_V101[name]
    if floor_locked and name in ("far_bg", "mid_bg", "hero"):
        return PlaneDepthSpec(
            name=spec.name,
            z=spec.z,
            pan_mult=0.60,
            zoom_mult=0.70,
            roll_weight=0.80,
            shake_weight=0.70,
        )
    return spec


@dataclass(frozen=True)
class ImpactImpulse:
    t_hit: float               # normalized shot time [0..1]
    amp_xy: float = 22.0       # peak px displacement on hero plane (scalar or (dx, dy) tuple)
    amp_roll_deg: float = 2.6
    zoom_punch: float = 0.055  # +5.5% lens punch settling back
    decay_rate: float = 9.0
    freq_hz: float = 20.0
    instant_recoil: bool = False  # Kit v129.0.0: bypass 2-frame attack ramp for crisp 1-frame punch


@dataclass(frozen=True)
class CameraMoveV101:
    pan_start_xy: Tuple[float, float] = (0.0, 0.0)
    pan_end_xy: Tuple[float, float] = (0.0, 0.0)
    zoom_start: float = 1.0
    zoom_end: float = 1.0
    roll_start_deg: float = 0.0
    roll_end_deg: float = 0.0
    handheld_amp_px: float = 1.5
    impulses: Tuple[ImpactImpulse, ...] = ()
    focus_z_start: float = 0.50
    focus_z_end: float = 0.50
    pitch_start_deg: float = 0.0
    pitch_end_deg: float = 0.0


@dataclass(frozen=True)
class CameraStateEval:
    pan_x: float
    pan_y: float
    zoom: float
    roll_deg: float
    shake_x: float
    shake_y: float
    shake_roll: float
    focus_z: float
    pitch_deg: float = 0.0


CAMERA_GRAMMAR_PRESETS: Dict[str, Dict[str, Any]] = {
    "OTS_L": {
        "description": "Over-the-shoulder left: foreground actor silhouette left (z=0.18), hero right (z=0.50).",
        "fg_actor_side": "left",
        "hero_side": "right",
        "fg_actor_z": 0.18,
        "hero_z": 0.50,
        "fg_actor_silhouette_darken": 0.55,
        "allow_hero_dof": True,
        "pan_start_xy": (-10.0, 0.0),
        "pan_end_xy": (10.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.12,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 1.4,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "OTS_R": {
        "description": "Over-the-shoulder right: foreground actor silhouette right (z=0.18), hero left (z=0.50).",
        "fg_actor_side": "right",
        "hero_side": "left",
        "fg_actor_z": 0.18,
        "hero_z": 0.50,
        "fg_actor_silhouette_darken": 0.55,
        "allow_hero_dof": True,
        "pan_start_xy": (10.0, 0.0),
        "pan_end_xy": (-10.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.12,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 1.4,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "OTS_RACK_L": {
        "description": "Over-the-shoulder left with active actor-to-actor rack-focus (z=0.18 -> z=0.50).",
        "fg_actor_side": "left",
        "hero_side": "right",
        "fg_actor_z": 0.18,
        "hero_z": 0.50,
        "fg_actor_silhouette_darken": 0.55,
        "allow_hero_dof": True,
        "pan_start_xy": (-10.0, 0.0),
        "pan_end_xy": (10.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.12,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 1.4,
        "focus_z_start": 0.18,
        "focus_z_end": 0.50,
    },
    "OTS_RACK_R": {
        "description": "Over-the-shoulder right with active actor-to-actor rack-focus (z=0.18 -> z=0.50).",
        "fg_actor_side": "right",
        "hero_side": "left",
        "fg_actor_z": 0.18,
        "hero_z": 0.50,
        "fg_actor_silhouette_darken": 0.55,
        "allow_hero_dof": True,
        "pan_start_xy": (10.0, 0.0),
        "pan_end_xy": (-10.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.12,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 1.4,
        "focus_z_start": 0.18,
        "focus_z_end": 0.50,
    },
    "LOW_HERO": {
        "description": "Worm's-eye heroic upward keystone loom with subtle upward pan.",
        "allow_hero_dof": False,
        "pan_start_xy": (0.0, 14.0),
        "pan_end_xy": (0.0, -18.0),
        "zoom_start": 1.06,
        "zoom_end": 1.18,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 8.0,
        "pitch_end_deg": 11.0,
        "handheld_amp_px": 1.2,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "HIGH_GOD": {
        "description": "God's-eye downward keystone overview pulling back subtly.",
        "allow_hero_dof": False,
        "pan_start_xy": (0.0, -10.0),
        "pan_end_xy": (0.0, 12.0),
        "zoom_start": 1.14,
        "zoom_end": 1.04,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": -8.0,
        "pitch_end_deg": -10.0,
        "handheld_amp_px": 1.0,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "DUTCH_TENSION": {
        "description": "Dramatic diagonal Dutch tension tilt with heightened handheld energy.",
        "allow_hero_dof": False,
        "pan_start_xy": (-14.0, 4.0),
        "pan_end_xy": (14.0, -4.0),
        "zoom_start": 1.06,
        "zoom_end": 1.16,
        "roll_start_deg": -7.5,
        "roll_end_deg": -10.5,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 2.6,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "WHIP_PAN": {
        "description": "High-velocity horizontal whip pan across the scene.",
        "allow_hero_dof": False,
        "pan_start_xy": (-160.0, 0.0),
        "pan_end_xy": (160.0, 0.0),
        "zoom_start": 1.12,
        "zoom_end": 1.12,
        "roll_start_deg": 0.0,
        "roll_end_deg": 0.0,
        "pitch_start_deg": 0.0,
        "pitch_end_deg": 0.0,
        "handheld_amp_px": 1.0,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
}


def resolve_camera_grammar_preset(preset_name: str, duration_s: float = 3.0) -> Dict[str, Any]:
    """Resolve a declarative camera grammar preset into camera parameters and a CameraMoveV101."""
    key = str(preset_name).strip().upper()
    if key not in CAMERA_GRAMMAR_PRESETS:
        raise KeyError(
            f"Unknown camera grammar preset {preset_name!r}. "
            f"Valid presets: {sorted(CAMERA_GRAMMAR_PRESETS.keys())}"
        )
    spec = dict(CAMERA_GRAMMAR_PRESETS[key])
    spec["preset_name"] = key
    spec["duration_s"] = max(0.1, float(duration_s))
    spec["cam_move"] = CameraMoveV101(
        pan_start_xy=tuple(spec["pan_start_xy"]),
        pan_end_xy=tuple(spec["pan_end_xy"]),
        zoom_start=float(spec["zoom_start"]),
        zoom_end=float(spec["zoom_end"]),
        roll_start_deg=float(spec["roll_start_deg"]),
        roll_end_deg=float(spec["roll_end_deg"]),
        handheld_amp_px=float(spec["handheld_amp_px"]),
        focus_z_start=float(spec["focus_z_start"]),
        focus_z_end=float(spec["focus_z_end"]),
        pitch_start_deg=float(spec["pitch_start_deg"]),
        pitch_end_deg=float(spec["pitch_end_deg"]),
    )
    return spec


def evaluate_camera_move(move: CameraMoveV101, u: float, t_sec: float, *, shot_duration_s: float = 3.0) -> CameraStateEval:
    """Evaluate smooth sub-pixel camera state at normalized shot time `u` and wall time `t_sec`."""
    u = 0.0 if not math.isfinite(float(u)) else max(0.0, min(1.0, float(u)))
    t_sec = 0.0 if not math.isfinite(float(t_sec)) else float(t_sec)
    su = u * u * (3.0 - 2.0 * u)  # smoothstep
    pan_x = move.pan_start_xy[0] + (move.pan_end_xy[0] - move.pan_start_xy[0]) * su
    pan_y = move.pan_start_xy[1] + (move.pan_end_xy[1] - move.pan_start_xy[1]) * su
    zoom = move.zoom_start + (move.zoom_end - move.zoom_start) * su
    roll = move.roll_start_deg + (move.roll_end_deg - move.roll_start_deg) * su
    focus_z = move.focus_z_start + (move.focus_z_end - move.focus_z_start) * su
    pitch_deg = move.pitch_start_deg + (move.pitch_end_deg - move.pitch_start_deg) * su

    # Subtle organic handheld breathing
    sx = math.sin(t_sec * 1.9) * move.handheld_amp_px + math.cos(t_sec * 3.7) * (move.handheld_amp_px * 0.4)
    sy = math.cos(t_sec * 2.3) * (move.handheld_amp_px * 0.7)
    sroll = math.sin(t_sec * 1.4) * (move.handheld_amp_px * 0.08)

    # Kit v112.0.0 / v129.0.0: ImpactImpulse trauma shake + zoom punch
    # - instant_recoil=True: bypass soft 2-frame attack ramp, fire peak directional recoil at t >= t_hit
    #   with crisp exponential decay exp(-dt_sec * 18.0) and up to 24.0 px peak punch.
    # - instant_recoil=False (default): 2-frame smooth attack ramp, Nyquist-safe <= 5.5 Hz, smooth tail taper.
    dur_eff = max(0.5, float(shot_duration_s))
    for imp in move.impulses:
        dt_u = u - imp.t_hit
        if dt_u >= 0.0:
            dt_sec = dt_u * dur_eff
            freq = min(5.5, float(imp.freq_hz))
            if imp.instant_recoil:
                decay = max(18.0, float(imp.decay_rate))
                env = math.exp(-dt_sec * decay)
                env_taper = max(0.0, (env - 0.005) / 0.995)
                if env_taper > 0.0:
                    osc = math.cos(dt_sec * math.tau * freq)
                    osc2 = math.cos(dt_sec * math.tau * freq * 0.73)
                    if isinstance(imp.amp_xy, (tuple, list)):
                        amp_x = max(-24.0, min(24.0, float(imp.amp_xy[0])))
                        amp_y = max(-24.0, min(24.0, float(imp.amp_xy[1])))
                    else:
                        amp_x = max(-24.0, min(24.0, float(imp.amp_xy)))
                        amp_y = amp_x * 0.45
                    sx += amp_x * env_taper * osc
                    sy += amp_y * env_taper * osc2
                    sroll += float(imp.amp_roll_deg) * env_taper * osc
                    zoom_env = math.exp(-dt_sec * decay * 1.25)
                    zoom_taper = max(0.0, (zoom_env - 0.005) / 0.995)
                    zoom += float(imp.zoom_punch) * zoom_taper
            else:
                decay = max(10.0, float(imp.decay_rate))
                attack = min(1.0, dt_sec / 0.065) ** 2
                env = math.exp(-decay * dt_sec)
                env_taper = max(0.0, (env - 0.01) / 0.99)
                if env_taper > 0.0 and attack > 0.0:
                    osc = math.sin(dt_sec * math.tau * freq)
                    osc2 = math.sin(dt_sec * math.tau * freq * 0.73)
                    if isinstance(imp.amp_xy, (tuple, list)):
                        amp_x = max(-14.0, min(14.0, float(imp.amp_xy[0])))
                        amp_y = max(-14.0, min(14.0, float(imp.amp_xy[1])))
                    else:
                        amp_x = max(-14.0, min(14.0, float(imp.amp_xy)))
                        amp_y = amp_x * 0.65
                    sx += amp_x * env_taper * attack * osc
                    sy += amp_y * env_taper * attack * osc2
                    sroll += imp.amp_roll_deg * env_taper * attack * osc
                    zoom_env = math.exp(-decay * 1.4 * dt_sec)
                    zoom_taper = max(0.0, (zoom_env - 0.01) / 0.99)
                    zoom += imp.zoom_punch * zoom_taper * attack

    return CameraStateEval(pan_x, pan_y, zoom, roll, sx, sy, sroll, focus_z, pitch_deg)


def compute_plane_affine(
    spec: PlaneDepthSpec,
    cam: CameraStateEval,
    out_size: Tuple[int, int] = (1280, 720),
    *,
    in_size: Optional[Tuple[int, int]] = None,
    is_opaque: bool = False,
) -> np.ndarray:
    """
    Compute the 2x3 forward affine matrix mapping source plane pixels -> output pixels.

    Overscan-aware (Kit v112.0.0):
      - When `in_size` is larger than `out_size` (e.g. 1472x828 overscan centered on 1280x720),
        `base_scale` stays `1.0` so the central `out_size` region maps 1:1 with real overscan
        pixels absorbing pan/shake/roll without BORDER_REPLICATE streaks or CU/ECU edge clipping.
      - When `in_size` is omitted (`None`), `in_size` defaults to `out_size`, giving the exact
        affine transform for logical `out_size` hero/socket coordinates!
    """
    out_w, out_h = int(out_size[0]), int(out_size[1])
    if in_size is None:
        pw, ph = out_w, out_h
    else:
        pw, ph = int(in_size[0]), int(in_size[1])

    z_eff = 1.0 + (cam.zoom - 1.0) * spec.zoom_mult
    # Only upscale smaller opaque planes to cover output; preserve 1:1 scale for overscanned planes
    if is_opaque and (pw < out_w or ph < out_h):
        base_scale = max(1.0, out_w / float(pw), out_h / float(ph))
    else:
        base_scale = 1.0
    s = z_eff * base_scale

    sx_res = out_w / 1280.0
    sy_res = out_h / 720.0
    dx = (cam.pan_x * spec.pan_mult + cam.shake_x * spec.shake_weight) * sx_res
    dy = (cam.pan_y * spec.pan_mult + cam.shake_y * spec.shake_weight) * sy_res
    deg = cam.roll_deg * spec.roll_weight + cam.shake_roll * spec.shake_weight

    # Kit v133.0.0: Guarantee opaque backdrop planes (e.g. far_bg under DUTCH_TENSION)
    # cover all 4 output corners without BORDER_REPLICATE wedges at 16:9 or 9:16.
    if is_opaque and (abs(deg) > 1e-4 or abs(dx) > 1e-4 or abs(dy) > 1e-4):
        rad_abs = math.radians(abs(deg))
        c_r, s_r = math.cos(rad_abs), math.sin(rad_abs)
        margin = 2.5
        avail_hx = max(1.0, pw * 0.5 - margin)
        avail_hy = max(1.0, ph * 0.5 - margin)
        req_hx = (out_w * 0.5 + abs(dx)) * c_r + (out_h * 0.5 + abs(dy)) * s_r
        req_hy = (out_w * 0.5 + abs(dx)) * s_r + (out_h * 0.5 + abs(dy)) * c_r
        min_cover_s = max(req_hx / avail_hx, req_hy / avail_hy)
        if s < min_cover_s:
            s = min_cover_s

    rad = math.radians(deg)
    ca, sa = math.cos(rad) * s, math.sin(rad) * s
    cx_in, cy_in = pw * 0.5, ph * 0.5
    cx_out, cy_out = out_w * 0.5 + dx, out_h * 0.5 + dy

    tx = cx_out - (ca * cx_in - sa * cy_in)
    ty = cy_out - (sa * cx_in + ca * cy_in)
    return np.array([[ca, -sa, tx], [sa, ca, ty]], dtype=np.float64)


def transform_point_affine(M: np.ndarray, xy: Tuple[float, float]) -> Tuple[float, float]:
    """Transform a 2D point (x, y) by a 2x3 forward affine matrix `M`."""
    x, y = float(xy[0]), float(xy[1])
    return (
        float(M[0, 0] * x + M[0, 1] * y + M[0, 2]),
        float(M[1, 0] * x + M[1, 1] * y + M[1, 2]),
    )


def compute_keystone_homography(
    pitch_deg: float,
    out_size: Tuple[int, int] = (1280, 720),
) -> np.ndarray:
    """
    Compute a 3x3 vertical keystone homography for camera pitch (`LOW_HERO` / `HIGH_GOD`).

    - Positive `pitch_deg` (`LOW_HERO`, worm's-eye looking up): top narrows relative to bottom,
      with a subtle downward horizon shift so vertical lines converge heroically upward.
    - Negative `pitch_deg` (`HIGH_GOD`, top-down looking down): bottom narrows relative to top,
      with a subtle upward horizon shift.
    Expands the wider edge outward rather than shrinking the narrower edge inward so the
    entire `(out_w, out_h)` frame remains 100% covered with zero black corner wedges.
    """
    out_w, out_h = float(out_size[0]), float(out_size[1])
    pitch_clamped = max(-25.0, min(25.0, float(pitch_deg)))
    if abs(pitch_clamped) <= 1e-6:
        return np.eye(3, dtype=np.float64)

    strength = math.tan(math.radians(abs(pitch_clamped)))
    # Horizontal perspective flare on the wider edge (~9-11% per side at 10 deg)
    flare_x = out_w * min(0.22, strength * 0.58)
    # Subtle horizon vertical shift (~2-3% of frame height at 10 deg)
    shift_y = out_h * min(0.06, strength * 0.16)

    src = np.array(
        [
            [0.0, 0.0],
            [out_w, 0.0],
            [out_w, out_h],
            [0.0, out_h],
        ],
        dtype=np.float32,
    )

    if pitch_clamped > 0.0:
        # LOW_HERO: top narrower, bottom flares wider; subtle downward horizon shift
        dst = np.array(
            [
                [0.0, -shift_y],
                [out_w, -shift_y],
                [out_w + flare_x, out_h + shift_y],
                [-flare_x, out_h + shift_y],
            ],
            dtype=np.float32,
        )
    else:
        # HIGH_GOD: bottom narrower, top flares wider; subtle upward horizon shift
        dst = np.array(
            [
                [-flare_x, -shift_y],
                [out_w + flare_x, -shift_y],
                [out_w, out_h + shift_y],
                [0.0, out_h + shift_y],
            ],
            dtype=np.float32,
        )

    if _HAS_CV2:
        return cv2.getPerspectiveTransform(src, dst).astype(np.float64)

    # Pure-NumPy DLT fallback when cv2 is unavailable
    A = []
    b = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        b.append(u)
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        b.append(v)
    h = np.linalg.solve(np.array(A, dtype=np.float64), np.array(b, dtype=np.float64))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1.0]], dtype=np.float64)


def _apply_keystone_pitch(
    frame_rgb: np.ndarray,
    pitch_deg: float,
) -> np.ndarray:
    """Apply `warpPerspective` vertical keystone homography to a composited RGB frame."""
    out_h, out_w = frame_rgb.shape[:2]
    H = compute_keystone_homography(pitch_deg, (out_w, out_h))
    if _HAS_CV2:
        return cv2.warpPerspective(
            frame_rgb,
            H,
            (out_w, out_h),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )

    Hinv = np.linalg.inv(H)
    Hinv = Hinv / Hinv[2, 2]
    coeffs = (
        float(Hinv[0, 0]), float(Hinv[0, 1]), float(Hinv[0, 2]),
        float(Hinv[1, 0]), float(Hinv[1, 1]), float(Hinv[1, 2]),
        float(Hinv[2, 0]), float(Hinv[2, 1]),
    )
    im = Image.fromarray(frame_rgb, mode="RGB").transform(
        (out_w, out_h),
        Image.Transform.PERSPECTIVE,
        coeffs,
        resample=Image.Resampling.BILINEAR,
    )
    return np.asarray(im, dtype=np.uint8)


def _transform_plane(
    plane_arr: np.ndarray,
    out_w: int,
    out_h: int,
    spec: PlaneDepthSpec,
    cam: CameraStateEval,
    *,
    is_opaque: bool = False,
) -> np.ndarray:
    """Sub-pixel affine transform of a single depth plane using its parallax weights."""
    ph, pw = plane_arr.shape[:2]
    if ph == 0 or pw == 0 or plane_arr.size == 0:
        ch_n = plane_arr.shape[2] if plane_arr.ndim == 3 else 4
        return np.zeros((out_h, out_w, ch_n), dtype=np.uint8)
    M = compute_plane_affine(spec, cam, (out_w, out_h), in_size=(pw, ph), is_opaque=is_opaque)

    if _HAS_CV2:
        border = cv2.BORDER_REPLICATE if is_opaque else cv2.BORDER_CONSTANT
        if plane_arr.shape[2] == 4:
            # Kit v134.0.0: Premultiply RGB by alpha/255 before affine warp to eliminate dark halo fringe
            rgb_f = plane_arr[:, :, :3].astype(np.float32)
            a_f = plane_arr[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
            pm = np.concatenate([rgb_f * a_f, a_f], axis=-1)
            warped_pm = cv2.warpAffine(
                pm,
                M,
                (out_w, out_h),
                flags=cv2.INTER_LINEAR,
                borderMode=border,
                borderValue=(0.0, 0.0, 0.0, 0.0),
            )
            wa = warped_pm[:, :, 3:4]
            valid = wa > 1e-6
            unpremul = np.zeros_like(warped_pm[:, :, :3])
            np.divide(warped_pm[:, :, :3], wa, out=unpremul, where=valid)
            out_rgb = np.clip(np.rint(unpremul), 0.0, 255.0).astype(np.uint8)
            out_a = np.clip(np.rint(wa * 255.0), 0.0, 255.0).astype(np.uint8)
            return np.concatenate([out_rgb, out_a], axis=-1)
        return cv2.warpAffine(plane_arr, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=border, borderValue=(0, 0, 0))

    M3 = np.vstack([M, [0.0, 0.0, 1.0]])
    Minv = np.linalg.inv(M3)
    mode = "RGB" if plane_arr.shape[2] == 3 else "RGBA"
    im = Image.fromarray(plane_arr, mode=mode).transform(
        (out_w, out_h), Image.Transform.AFFINE,
        (Minv[0, 0], Minv[0, 1], Minv[0, 2], Minv[1, 0], Minv[1, 1], Minv[1, 2]),
        resample=Image.Resampling.BILINEAR,
    )
    return np.asarray(im, dtype=np.uint8)


def compose_multiplane_frame(
    planes: Dict[str, np.ndarray],
    cam: CameraStateEval,
    out_size: Tuple[int, int] = (1280, 720),
    *,
    dof_strength: float = 3.2,
    floor_locked: bool = False,
    allow_hero_dof: bool = False,
) -> np.ndarray:
    """
    Composite separated planes (`far_bg`, `mid_bg`, `hero`, `fg_actor`, `fg`) with differential
    2.5D parallax, overscan-safe cropping, actor-to-actor rack-focus DoF, and `warpPerspective`
    vertical keystone pitch into an RGB24 frame.
    """
    out_w, out_h = out_size
    canvas = np.full((out_h, out_w, 3), 28, dtype=np.uint8)
    has_fg_actor = ("fg_actor" in planes and planes["fg_actor"] is not None)
    actor_rack_active = has_fg_actor or bool(allow_hero_dof)

    for pname in ("far_bg", "mid_bg", "hero", "fg_actor", "fg"):
        if pname not in planes or planes[pname] is None:
            continue
        spec = get_plane_spec(pname, floor_locked=floor_locked)
        arr = planes[pname]
        is_opaque = (pname == "far_bg" and arr.shape[2] == 3)
        warped = _transform_plane(arr, out_w, out_h, spec, cam, is_opaque=is_opaque)

        # Rack-focus DoF blur when plane z deviates from cam.focus_z.
        # When `fg_actor` is present (or `allow_hero_dof=True`), both `fg_actor` (z=0.18) and
        # `hero` (z=0.50) participate in optical rack-focus with rich OTS bokeh (>=4.5px at dz=0.32).
        # When `fg_actor` is absent and `allow_hero_dof=False`, `hero` remains razor-sharp by default.
        dz = abs(spec.z - cam.focus_z)
        if pname in ("fg_actor", "hero") and actor_rack_active:
            blur_r = dz * float(dof_strength) * 4.8
        else:
            blur_r = dz * float(dof_strength)

        should_blur = blur_r >= 0.8 and (pname != "hero" or actor_rack_active)
        if warped.shape[2] == 3:
            if should_blur:
                if _HAS_CV2:
                    k_mult = 4.0 if blur_r >= 2.0 else 2.0
                    k = max(3, int(round(blur_r * k_mult)) | 1)
                    warped = cv2.GaussianBlur(warped, (k, k), blur_r)
                else:
                    warped = np.asarray(
                        Image.fromarray(warped, mode="RGB").filter(ImageFilter.GaussianBlur(radius=blur_r)),
                        dtype=np.uint8,
                    )
            canvas = warped
        elif should_blur:
            # Kit v133.0.0: Premultiply RGB by alpha/255 before Gaussian blur to eliminate dark halo
            rgb_f = warped[:, :, :3].astype(np.float32)
            a_f = warped[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
            pm_rgba = np.concatenate([rgb_f * a_f, a_f], axis=-1)
            if _HAS_CV2:
                k_mult = 4.0 if blur_r >= 2.0 else 2.0
                k = max(3, int(round(blur_r * k_mult)) | 1)
                pm_blurred = cv2.GaussianBlur(pm_rgba, (k, k), blur_r)
            else:
                pm_u8 = np.clip(
                    np.rint(np.concatenate([pm_rgba[:, :, :3], pm_rgba[:, :, 3:4] * 255.0], axis=-1)),
                    0,
                    255,
                ).astype(np.uint8)
                pm_u8_b = np.asarray(
                    Image.fromarray(pm_u8, mode="RGBA").filter(ImageFilter.GaussianBlur(radius=blur_r)),
                    dtype=np.float32,
                )
                pm_blurred = np.concatenate([pm_u8_b[:, :, :3], pm_u8_b[:, :, 3:4] * (1.0 / 255.0)], axis=-1)
            inv_a = np.clip(1.0 - pm_blurred[:, :, 3:4], 0.0, 1.0)
            canvas = np.clip(
                np.rint(pm_blurred[:, :, :3] + canvas.astype(np.float32) * inv_a),
                0,
                255,
            ).astype(np.uint8)
        else:
            a = warped[:, :, 3:4].astype(np.uint16)
            inv_a = np.uint16(255) - a
            canvas = (
                (warped[:, :, :3].astype(np.uint16) * a + canvas.astype(np.uint16) * inv_a + np.uint16(127))
                // np.uint16(255)
            ).astype(np.uint8)

    if abs(float(getattr(cam, "pitch_deg", 0.0))) > 0.25:
        canvas = _apply_keystone_pitch(canvas, float(cam.pitch_deg))

    return canvas
