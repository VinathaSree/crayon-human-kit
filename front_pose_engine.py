"""front_pose_engine.py — Cinema-Grade Front-View Combat Stances & Pose Dynamics Engine (Kit v27.0.0).

Provides 8 expressive, anatomically grounded front-view combat stances & poses with smooth
3-act kinematic motion curves (`phase` in `0..1`: anticipation crouch/coil -> explosive
forward-projected snap/strike with overshoot -> damped follow-through settle), powered by
`kinematic_motion_core` (with graceful inline fallbacks), shoulder-height asymmetry,
knee-bend weight shifts, and 2.5D foreshortened weapon/guard depth cues:

  1. heroic_guard          : Asymmetric grounded warrior stance, foreshortened lead guard fist
  2. forward_lunge_strike  : Deep anticipation coil -> explosive foreshortened lunge thrust
  3. overhead_cleave_ready : Asymmetric diagonal two-handed hoist aloft, coiled to cleave down
  4. cross_arm_block       : Forearms slammed into 2.5D X-block brace with defensive hex shield
  5. low_sweep_crouch      : Weight-shifted coiled martial crouch with wide sweeping wind arc
  6. divine_wrath_roar     : Inward coil -> explosive Raudra power-up surge with fiery aura
  7. archer_front_aim      : Asymmetric down-barrel Dhanush draw, full-tension lock & release recoil
  8. victory_salute        : Athletic gather -> skyward weapon thrust & radiant hero settle

Clean API (100% backward compatible):
    from front_pose_engine import (
        FRONT_POSES, front_pose_params, front_pose_frame, render_pose_sheet,
        canon_pose_overrides, apply_front_pose_to_arms, pose_canon_figure,
    )
    params = front_pose_params("heroic_guard", phase=0.5)
    ov = canon_pose_overrides("forward_lunge_strike", phase=0.5, keep_weapons=True)
    fig = pose_canon_figure(myth_devi.chandika, "divine_wrath_roar", phase=0.5)
    svg = front_pose_frame("forward_lunge_strike", phase=0.5, figure_kwargs={"skin": "tan"})
    sheet_svg = render_pose_sheet(phase=0.5)
"""

from __future__ import annotations

import copy
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import crayon_human as ch
from crayon_human import Arm, Figure, GOLD, GOLD_D, OUT, RED, scene

# Register extended weapons/props from myth_regalia when present in the kit
try:
    import myth_regalia as _rg  # noqa: F401
except Exception:
    _rg = None

# Shared Disney 12-principles kinematic motion core (with graceful inline fallbacks)
try:
    import kinematic_motion_core as _kmc
except Exception:
    _kmc = None

KIT_VERSION = "27.0.0"
_UID = itertools.count(1)

# ---------------------------------------------------------------------------
# Warm Crayon Palette Constants (100% palette_audit compliant: warm inks, zero neon)
# ---------------------------------------------------------------------------
INK = "#1f1840"
INK_PLUM = "#2a1f45"
SHADOW_PLUM = "#2b1e36"
SHADOW_SOFT = "#5d4466"
PARCHMENT = "#f4ead6"
PARCHMENT_CARD = "#efe2c6"
PARCHMENT_EDGE = "#c8a666"
IVORY = "#faf2dc"
WARM_WHITE = "#fffaf0"
GOLD_LIGHT = "#fff3c0"
GOLD_BRIGHT = "#e8c05c"
GOLD_AMBER = "#ffe27a"
SAFFRON = "#e8a13a"
FLAME_ORANGE = "#e87a24"
EMBER_RED = "#d95c26"
CRIMSON = "#c0392b"
KUMKUM = "#8e2a22"
STEEL_LIGHT = "#c9cedc"
STEEL_MID = "#aeb8cc"
STEEL_SHADE = "#8f9ab0"
AURA_BLUE = "#c8dcff"
AURA_SKY = "#a9c4f0"
AURA_INDIGO = "#6f8fcc"
AURA_LILAC = "#b88cc8"
DUST_OCHRE = "#c9b492"
DUST_WARM = "#d8c4a0"

# Design-space constants matching crayon_human.Figure (adult, view="front")
DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 745.0
DESIGN_SHOULDER_Y = 985.0
DESIGN_HIP_Y = 1310.0
DESIGN_ANKLE_BASE_Y = 1850.0
DESIGN_SOLE_OFFSET_Y = 47.0  # ay + 22 (foot center) + 25 (sole half-height)
DESIGN_TILT_PIVOT = (540.0, 1230.0)
THIGH_L = 290.0
SHIN_L = 250.0
ARM_UL = 200.0
ARM_FL = 198.0


def _uid(prefix: str = "fpe") -> str:
    return f"{prefix}_{next(_UID)}"


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _clamp01(u: float) -> float:
    try:
        v = float(u)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(v):
        return 0.0
    return 0.0 if v <= 0.0 else (1.0 if v >= 1.0 else v)


def _safe_phase(phase: Any, default: float = 0.5) -> float:
    try:
        v = float(phase)
    except (TypeError, ValueError):
        return default
    return _clamp01(v) if math.isfinite(v) else default


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _breath_wave(phase: float) -> float:
    """Smooth 0 -> 1 -> 0 oscillation across phase in [0, 1]."""
    return 0.5 - 0.5 * math.cos(2.0 * math.pi * _clamp01(phase))


def _anticipation_snap_follow(
    phase: float,
    antic_end: float = 0.22,
    strike_peak: float = 0.52,
    antic_depth: float = -0.22,
    overshoot: float = 1.12,
) -> float:
    """Anticipation pullback -> fast anime snap -> overshoot -> damped settle.

    Uses `kinematic_motion_core.anticipation_snap_follow` when available, with an
    identical analytical inline fallback when imported standalone.
    """
    if _kmc is not None and hasattr(_kmc, "anticipation_snap_follow"):
        return float(
            _kmc.anticipation_snap_follow(
                phase,
                antic_end=antic_end,
                strike_peak=strike_peak,
                antic_depth=antic_depth,
                overshoot=overshoot,
            )
        )
    t = _clamp01(float(phase))
    a_end = _clamp(float(antic_end), 0.02, 0.85)
    s_peak = _clamp(float(strike_peak), a_end + 0.04, 0.96)
    a_depth = float(antic_depth)
    o_shoot = float(overshoot)

    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if t <= a_end:
        u = t / a_end
        return a_depth * (0.5 - 0.5 * math.cos(math.pi * u))
    if t <= s_peak:
        u = (t - a_end) / (s_peak - a_end)
        up = u ** 2.25
        vp = (1.0 - u) ** 2.25
        return a_depth + (o_shoot - a_depth) * (up / (up + vp))
    u = (t - s_peak) / (1.0 - s_peak)
    damped = math.exp(-4.2 * u) * math.cos(1.5 * math.pi * u) * (1.0 - u * u)
    return 1.0 + (o_shoot - 1.0) * damped


def _volume_squash(amount: float) -> Tuple[float, float]:
    """Exact volume-preserving `(sx, sy)` scale factors (`sx * sy == 1.0`)."""
    sy = _clamp(1.0 + float(amount), 0.78, 1.24)
    sx = 1.0 / sy
    return (round(sx, 5), round(sy, 5))


def _squash_stretch_factors(
    phase: float,
    peak_t: float = 0.5,
    amount: float = 0.08,
) -> Tuple[float, float]:
    """Volume-preserving squash/stretch envelope via `kinematic_motion_core` or inline fallback."""
    if _kmc is not None and hasattr(_kmc, "squash_stretch_factors"):
        sx, sy = _kmc.squash_stretch_factors(phase=phase, peak_t=peak_t, amount=amount)
        return (round(float(sx), 5), round(float(sy), 5))
    t = _clamp01(float(phase))
    pt = _clamp(float(peak_t), 0.01, 0.99)
    if t <= 0.0 or t >= 1.0 or abs(amount) < 1e-9:
        return (1.0, 1.0)
    u = (t / pt) if t <= pt else ((1.0 - t) / (1.0 - pt))
    s = math.sin(0.5 * math.pi * u)
    return _volume_squash(amount * (s * s))


def _motion_smear_arc(
    pivot_xy: Tuple[float, float],
    radius: float,
    start_deg: float,
    end_deg: float,
    thickness: float = 18.0,
    fill: str = GOLD_BRIGHT,
    stroke: str = FLAME_ORANGE,
) -> str:
    """Warm-crayon tapered crescent motion smear via `kinematic_motion_core` or inline fallback."""
    uid = _uid("fpe_sm")
    if _kmc is not None and hasattr(_kmc, "motion_smear_arc"):
        return str(
            _kmc.motion_smear_arc(
                pivot_xy=pivot_xy,
                radius=radius,
                start_deg=start_deg,
                end_deg=end_deg,
                thickness=thickness,
                fill=fill,
                stroke=stroke,
                uid=uid,
            )
        )
    px, py = float(pivot_xy[0]), float(pivot_xy[1])
    r = max(8.0, float(radius))
    a0 = math.radians(float(start_deg))
    a1 = math.radians(float(end_deg))
    am = 0.5 * (a0 + a1)
    x0, y0 = px + r * math.cos(a0), py + r * math.sin(a0)
    x1, y1 = px + r * math.cos(a1), py + r * math.sin(a1)
    xm, ym = px + (r + thickness * 0.85) * math.cos(am), py + (r + thickness * 0.85) * math.sin(am)
    xi, yi = px + max(2.0, r - thickness * 0.45) * math.cos(am), py + max(2.0, r - thickness * 0.45) * math.sin(am)
    return (
        f'<g id="{uid}" class="fpe-smear-fallback">'
        f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f} '
        f'Q{xi:.1f} {yi:.1f} {x0:.1f} {y0:.1f} Z" '
        f'fill="{fill}" fill-opacity="0.76" stroke="{stroke}" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round"/></g>'
    )


def _combat_dynamics_envelope(
    phase: float,
    antic_end: float = 0.22,
    strike_peak: float = 0.50,
    antic_depth: float = -0.24,
    overshoot: float = 1.14,
) -> Dict[str, float]:
    """Compute cinema-grade 3-act combat dynamics weights across `phase in [0, 1]`.

    Returns:
      - `u`      : clamped phase `[0, 1]`
      - `curve`  : signed anticipation-snap-follow progress (`antic_depth` .. `overshoot` -> `1.0`)
      - `antic`  : anticipation crouch/coil weight in `[0, 1]` peaking at `antic_end`
      - `impact` : explosive strike/peak weight in `[0, 1]` peaking at `strike_peak`
      - `settle` : damped follow-through settle progress in `[0, 1]` after `strike_peak`
      - `vel`    : normalized instantaneous curve velocity in `[-1, 1]` for cloth/hair inertia
    """
    u = _clamp01(phase)
    c = _anticipation_snap_follow(
        u,
        antic_end=antic_end,
        strike_peak=strike_peak,
        antic_depth=antic_depth,
        overshoot=overshoot,
    )
    dt = 0.015
    c_prev = _anticipation_snap_follow(
        max(0.0, u - dt),
        antic_end=antic_end,
        strike_peak=strike_peak,
        antic_depth=antic_depth,
        overshoot=overshoot,
    )
    c_next = _anticipation_snap_follow(
        min(1.0, u + dt),
        antic_end=antic_end,
        strike_peak=strike_peak,
        antic_depth=antic_depth,
        overshoot=overshoot,
    )
    vel = _clamp((c_next - c_prev) / max(1e-4, 2.0 * dt * 6.0), -1.0, 1.0)

    # Anticipation crouch bell peaking cleanly at antic_end (t ~ 0.15..0.24)
    if u <= antic_end:
        antic = math.sin(0.5 * math.pi * (u / max(1e-4, antic_end))) ** 1.4
    elif u < strike_peak:
        antic = math.cos(0.5 * math.pi * ((u - antic_end) / max(1e-4, strike_peak - antic_end))) ** 2.2
    else:
        antic = 0.0

    # Explosive strike/snap bell peaking at strike_peak (t ~ 0.50) with damped hold tail
    if u <= antic_end:
        impact = 0.0
    elif u <= strike_peak:
        impact = _clamp01((c - antic_depth) / max(1e-4, overshoot - antic_depth)) ** 1.25
    else:
        tail = (u - strike_peak) / max(1e-4, 1.0 - strike_peak)
        # Smooth damped settle from 1.0 down to ~0.46 at phase=1.0
        impact = _clamp01(0.46 + 0.54 * math.exp(-2.1 * tail) * math.cos(0.5 * math.pi * tail * 0.65))

    settle = 0.0 if u <= strike_peak else _smoothstep((u - strike_peak) / max(1e-4, 1.0 - strike_peak))
    return {
        "u": u,
        "curve": c,
        "antic": _clamp01(antic),
        "impact": _clamp01(impact),
        "settle": _clamp01(settle),
        "vel": vel,
    }


def _kf_interp(keys: List[Tuple[float, Dict[str, Any]]], phase: float) -> Dict[str, Any]:
    """Piecewise smoothstep interpolation across [(t, dict), ...]."""
    u = _clamp01(phase)
    if u <= keys[0][0]:
        return dict(keys[0][1])
    for i in range(len(keys) - 1):
        t0, d0 = keys[i]
        t1, d1 = keys[i + 1]
        if u <= t1:
            eu = _smoothstep((u - t0) / max(1e-6, t1 - t0))
            out: Dict[str, Any] = {}
            for k in set(d0) | set(d1):
                v0 = d0.get(k, d1.get(k))
                v1 = d1.get(k, d0.get(k))
                if isinstance(v0, (int, float)) and isinstance(v1, (int, float)):
                    out[k] = _lerp(float(v0), float(v1), eu)
                else:
                    out[k] = v1 if eu >= 0.5 else v0
            return out
    return dict(keys[-1][1])


# ---------------------------------------------------------------------------
# Front-View Kinematics & Grounding Helpers
# ---------------------------------------------------------------------------

def _arm_ik_front(
    side: str,
    tx: float,
    ty: float,
    sw: float = 140.0,
    ul: float = ARM_UL,
    fl: float = ARM_FL,
    dy: float = 0.0,
    prefer: str = "down",
) -> Tuple[float, float]:
    """2-bone front-view arm IK matching crayon_human.Arm.joints(sw).

    Returns (upper_deg, fore_deg) in Arm's outward-positive angle convention:
      0 deg   = straight down (+y)
      +90 deg = straight outward
      +180    = straight up (-y)
      -90 deg = straight inward across chest
    """
    sd = -1.0 if side == "L" else 1.0
    sx = DESIGN_HEAD_X + sd * sw
    sy = DESIGN_SHOULDER_Y + dy
    dx = (tx - sx) * sd
    dy_v = ty - sy
    d = math.hypot(dx, dy_v)
    d = max(abs(ul - fl) + 6.0, min(ul + fl - 2.0, d))
    cos_a = _clamp((ul * ul + d * d - fl * fl) / (2.0 * ul * d), -1.0, 1.0)
    alpha = math.acos(cos_a)
    phi = math.atan2(dx, dy_v)

    cands = []
    for th in (phi + alpha, phi - alpha):
        ex = sx + sd * ul * math.sin(th)
        ey = sy + ul * math.cos(th)
        fore = math.atan2((tx - ex) * sd, ty - ey)
        out_x = (ex - sx) * sd
        cands.append((th, fore, ey, out_x))

    if prefer == "out":
        best = max(cands, key=lambda c: c[3] + 0.18 * c[2])
    elif prefer == "high_out":
        best = max(cands, key=lambda c: c[3] - 0.35 * c[2])
    else:
        best = max(cands, key=lambda c: c[2] + 0.32 * c[3])

    return round(math.degrees(best[0]), 2), round(math.degrees(best[1]), 2)


def _level_legs(
    th_l: float,
    th_r: float,
    shin_wide: float = 4.0,
    shin_narrow_sign: float = 1.0,
) -> Dict[str, Dict[str, float]]:
    """Build front-view L/R leg specs whose ankles land on the EXACT same floor Y (ay_L == ay_R)."""
    if abs(th_l) >= abs(th_r):
        cos_w = math.cos(math.radians(th_l))
        cos_n = math.cos(math.radians(th_r))
        cos_sh_n = _clamp((THIGH_L * (cos_w - cos_n) + SHIN_L * math.cos(math.radians(shin_wide))) / SHIN_L, -1.0, 1.0)
        sh_r = shin_narrow_sign * math.degrees(math.acos(cos_sh_n))
        sh_l = shin_wide
    else:
        cos_w = math.cos(math.radians(th_r))
        cos_n = math.cos(math.radians(th_l))
        cos_sh_n = _clamp((THIGH_L * (cos_w - cos_n) + SHIN_L * math.cos(math.radians(shin_wide))) / SHIN_L, -1.0, 1.0)
        sh_l = shin_narrow_sign * math.degrees(math.acos(cos_sh_n))
        sh_r = shin_wide
    return {
        "L": {"thigh": round(th_l, 2), "shin": round(sh_l, 2), "lift": 0.0},
        "R": {"thigh": round(th_r, 2), "shin": round(sh_r, 2), "lift": 0.0},
    }


def _leg_ankle_design(side: str, leg_spec: Dict[str, float]) -> Tuple[float, float, float, float]:
    """Exact knee (kx, ky) and ankle (ax, ay) in Figure design space matching crayon_human._legs()."""
    sd = -1.0 if side == "L" else 1.0
    hx = DESIGN_HEAD_X + sd * 62.0
    lift = float(leg_spec.get("lift", 0.0))
    th = math.radians(float(leg_spec.get("thigh", 2.0)))
    sh = math.radians(float(leg_spec.get("shin", -1.0)))
    kx = hx + sd * THIGH_L * math.sin(th) * (1.0 - 0.25 * lift)
    ky = DESIGN_HIP_Y + THIGH_L * math.cos(th) - lift * 75.0
    ax = kx + sd * SHIN_L * math.sin(sh)
    ay = ky + SHIN_L * math.cos(sh) - lift * 44.0
    return kx, ky, ax, ay


def _figure_ground_metrics(legs: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
    """Compute exact ankle/foot positions and vertical drop needed to lock planted feet to floor."""
    kL_x, kL_y, aL_x, aL_y = _leg_ankle_design("L", legs.get("L", {}))
    kR_x, kR_y, aR_x, aR_y = _leg_ankle_design("R", legs.get("R", {}))
    fL = (aL_x - 12.0, aL_y + 22.0)
    fR = (aR_x + 12.0, aR_y + 22.0)
    max_ay = max(aL_y, aR_y)
    dy_ground = DESIGN_ANKLE_BASE_Y - max_ay
    return {
        "knee_L": (kL_x, kL_y),
        "knee_R": (kR_x, kR_y),
        "ankle_L": (aL_x, aL_y),
        "ankle_R": (aR_x, aR_y),
        "foot_L": fL,
        "foot_R": fR,
        "max_ay": max_ay,
        "dy_ground": dy_ground,
    }


def _design_to_canvas(
    pt: Tuple[float, float],
    px: float,
    py: float,
    sc: float,
    ground_y: float,
    tilt_deg: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    upper_body: bool = True,
) -> Tuple[float, float]:
    """Transform a point from crayon_human design space into final SVG canvas coordinates."""
    x, y = float(pt[0]), float(pt[1])
    if upper_body and abs(tilt_deg) > 1e-3:
        tx0, ty0 = DESIGN_TILT_PIVOT
        rad = math.radians(tilt_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx0, dy0 = x - tx0, y - ty0
        x = tx0 + dx0 * c - dy0 * s
        y = ty0 + dx0 * s + dy0 * c
    cx = px + (x - DESIGN_HEAD_X) * sc
    cy = py + (y - DESIGN_HEAD_Y) * sc
    rx = (cx - px) * sx
    ry = (cy - ground_y) * sy
    return (px + rx, ground_y + ry)


def _available_prop(preferred: str, fallback: Optional[str] = None) -> Optional[str]:
    if preferred in ch.PROPS:
        return preferred
    if fallback and fallback in ch.PROPS:
        return fallback
    return None


# ---------------------------------------------------------------------------
# 8 Front-View Combat Pose Builders (Cinema-Grade 3-Act Dynamics & 2.5D Depth)
# ---------------------------------------------------------------------------

def _pose_heroic_guard(phase: float) -> Dict[str, Any]:
    """Asymmetric grounded warrior stance: anticipation dip -> foreshortened lead guard -> damped settle."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.22, strike_peak=0.50, antic_depth=-0.20, overshoot=1.10
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    b = _breath_wave(u)
    sway = math.sin(2.0 * math.pi * u)

    # Asymmetric knee-bend weight shift: left lead leg loads deeper, right rear leg braces wide
    th_l = 29.0 + 6.5 * antic + 4.5 * imp + 1.5 * b
    th_r = 22.0 + 4.0 * antic + 2.0 * imp + 1.0 * b
    legs = _level_legs(th_l, th_r, shin_wide=3.5 - 2.5 * antic - 1.5 * imp, shin_narrow_sign=1.0)

    # Shoulder-height asymmetry: lead L shoulder drops slightly forward, power R shoulder rides higher
    dy_l = round(-9.5 * imp + 5.0 * antic - 2.0 * b, 1)
    dy_r = round(7.5 * imp + 2.0 * antic - 1.5 * b, 1)

    # Foreshortened lead left guard fist projecting toward camera vs deeper chambered right fist
    ul_l = round(182.0 - 18.0 * imp + 5.0 * antic, 1)
    fl_l = round(174.0 - 18.0 * imp + 4.0 * antic, 1)
    ul_r = round(194.0 - 4.0 * imp, 1)
    fl_r = round(186.0 - 4.0 * imp, 1)

    tx_l = 446.0 - 16.0 * antic + 14.0 * c + 4.0 * sway
    ty_l = 958.0 + 22.0 * antic - 26.0 * imp - 8.0 * b
    tx_r = 656.0 + 14.0 * antic - 10.0 * c + 3.0 * sway
    ty_r = 1018.0 + 18.0 * antic - 14.0 * imp - 6.0 * b

    uL, fL = _arm_ik_front("L", tx_l, ty_l, ul=ul_l, fl=fl_l, dy=dy_l, prefer="down")
    uR, fR = _arm_ik_front("R", tx_r, ty_r, ul=ul_r, fl=fl_r, dy=dy_r, prefer="down")

    arms = [
        Arm("L", uL, fL, ul=ul_l, fl=fl_l, hand="fist", dy=dy_l),
        Arm("R", uR, fR, ul=ul_r, fl=fl_r, hand="fist", dy=dy_r),
    ]

    tilt = -2.4 - 2.4 * imp + 2.6 * antic + 1.0 * sway
    ht = 2.0 + 1.8 * imp - 1.8 * antic - 0.8 * sway
    sq_amt = -0.036 * antic + 0.022 * imp - 0.010 * b
    sx, sy = _volume_squash(sq_amt)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(4.5 + 5.0 * antic + 2.0 * b, 2),
        "expression": "stern",
        "mouth": "grit" if imp > 0.65 else "stern",
        "brow_dy": round(3.2 + 1.6 * imp, 2),
        "gaze": (-1.0 * imp, -0.8 * imp),
        "lid": round(0.12 - 0.04 * imp, 3),
        "hair_sway": round(3.0 * sway - 4.5 * vel, 2),
        "cloth_sway": round(2.5 * sway - 3.8 * vel, 2),
        "pallu_sway": round(4.2 * sway - 6.5 * vel, 2),
        "neck_sway": round(1.4 * sway - 1.5 * vel, 2),
        "jewel_sway": round(2.2 * sway - 3.0 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "heroic_guard",
        "fx_intensity": round(0.55 + 0.45 * imp, 3),
        "fx_extra": {"weight_bias": -0.35, "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_forward_lunge_strike(phase: float) -> Dict[str, Any]:
    """Deep anticipation crouch -> explosive foreshortened lunge thrust -> damped follow-through."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.24, strike_peak=0.50, antic_depth=-0.28, overshoot=1.18
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    # Positive drive in [0, 1.18] for explosive forward projection
    drive = max(0.0, c)

    # Knee-bend weight shift: anticipation loads back onto L (45 vs 32), strike drives onto R (34 vs 47)
    th_l = _clamp(35.0 + 10.5 * antic - 1.5 * drive, 26.0, 50.0)
    th_r = _clamp(32.0 - 2.0 * antic + 13.5 * drive, 26.0, 52.0)
    legs = _level_legs(th_l, th_r, shin_wide=-5.5 - 2.0 * imp, shin_narrow_sign=-1.0)

    # Strong shoulder-height asymmetry:
    # During anticipation R shoulder drops/coils back (+10), L shields high (-7).
    # During strike R drives aggressively high/forward (-15), trailing L drops/counterbalances (+12).
    dy_r = round(10.0 * antic - 14.5 * drive, 1)
    dy_l = round(-7.5 * antic + 11.5 * drive, 1)

    # Aggressive foreshortening on striking R arm as fist shoots straight toward camera
    ul_r = round(_clamp(178.0 + 8.0 * antic - 56.0 * drive, 108.0, 192.0), 1)
    fl_r = round(_clamp(166.0 + 8.0 * antic - 56.0 * drive, 98.0, 182.0), 1)

    tx_r = 654.0 + 28.0 * antic - 64.0 * drive
    ty_r = 1002.0 + 20.0 * antic - 30.0 * drive
    tx_l = 396.0 - 18.0 * antic - 22.0 * drive
    ty_l = 1138.0 - 26.0 * antic + 36.0 * drive

    uL, fL = _arm_ik_front("L", tx_l, ty_l, ul=194.0, fl=186.0, dy=dy_l, prefer="down")
    uR, fR = _arm_ik_front("R", tx_r, ty_r, ul=ul_r, fl=fl_r, dy=dy_r, prefer="down")

    arms = [
        Arm("L", uL, fL, ul=194, fl=186, hand="fist", dy=dy_l),
        Arm("R", uR, fR, ul=ul_r, fl=fl_r, hand="fist", dy=dy_r),
    ]

    tilt = -3.0 - 6.2 * antic + 9.2 * drive
    ht = 2.4 + 4.4 * antic - 5.8 * drive
    nod = 7.5 + 5.5 * antic + 2.0 * imp
    sq_amt = -0.064 * antic + 0.056 * imp
    sx, sy = _volume_squash(sq_amt)

    expr = "angry" if (imp > 0.35 or antic > 0.55) else "stern"
    mouth = "ah" if imp > 0.72 else "grit"

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": expr,
        "mouth": mouth,
        "brow_dy": round(4.6 + 1.8 * imp, 2),
        "gaze": (1.2 * imp, -1.2),
        "lid": round(0.10 - 0.04 * imp, 3),
        "hair_sway": round(-9.5 * imp - 4.0 * vel, 2),
        "cloth_sway": round(-7.5 * imp - 3.2 * vel, 2),
        "pallu_sway": round(-12.5 * imp - 5.0 * vel, 2),
        "neck_sway": round(-3.5 * imp - 1.5 * vel, 2),
        "jewel_sway": round(-6.0 * imp - 2.5 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "forward_lunge_strike",
        "fx_intensity": round(_clamp01(0.18 + 0.82 * imp), 3),
        "fx_extra": {"weight_bias": round(0.55 * drive - 0.35 * antic, 3), "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_overhead_cleave_ready(phase: float) -> Dict[str, Any]:
    """Asymmetric loading crouch -> explosive diagonal overhead hoist -> coiled cleave-ready hold."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.22, strike_peak=0.50, antic_depth=-0.22, overshoot=1.12
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    drive = max(0.0, c)

    # Asymmetric stance weight shift: load on L during crouch, plant power on R during overhead hoist
    th_l = _clamp(25.0 + 9.0 * antic + 2.5 * drive, 20.0, 40.0)
    th_r = _clamp(23.0 + 3.0 * antic + 12.0 * drive, 20.0, 42.0)
    legs = _level_legs(th_l, th_r, shin_wide=4.2 - 2.2 * imp, shin_narrow_sign=1.0)

    # Shoulder-height asymmetry: right power shoulder lifts higher (-40) than left guide shoulder (-24)
    # while keeping both upper angles well above |115 deg| for myth_indra._is_overhead_arm compatibility!
    dy_l = round(-18.0 + 6.0 * antic - 9.0 * drive, 1)
    dy_r = round(-26.0 + 4.0 * antic - 15.0 * drive, 1)

    wx_l = 58.0 + 8.0 * antic - 8.0 * drive
    wy_l = 568.0 + 26.0 * antic - 42.0 * drive
    wx_r = 46.0 + 6.0 * antic - 6.0 * drive
    wy_r = 552.0 + 22.0 * antic - 48.0 * drive

    # Slight 2.5D foreshortening on raised right power arm as greatsword angles forward over crown
    ul_r = round(242.0 - 10.0 * imp, 1)
    fl_r = round(236.0 - 10.0 * imp, 1)

    uL, fL = _arm_ik_front("L", DESIGN_HEAD_X - wx_l, wy_l, ul=242.0, fl=236.0, dy=dy_l, prefer="out")
    uR, fR = _arm_ik_front("R", DESIGN_HEAD_X + wx_r, wy_r, ul=ul_r, fl=fl_r, dy=dy_r, prefer="out")

    arms = [
        Arm("L", uL, fL, ul=242, fl=236, hand="fist", dy=dy_l),
        Arm("R", uR, fR, ul=ul_r, fl=fl_r, hand="fist", dy=dy_r),
    ]

    tilt = -1.2 - 3.6 * antic + 3.8 * drive
    ht = 1.0 + 2.5 * antic - 2.8 * drive
    nod = -2.5 + 4.5 * antic - 6.5 * drive
    sq_amt = -0.042 * antic + 0.052 * imp
    sx, sy = _volume_squash(sq_amt)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": "angry" if imp > 0.35 else "stern",
        "mouth": "ah" if (u > 0.85 or imp > 0.88) else ("grit" if imp > 0.30 else "stern"),
        "brow_dy": round(4.2 + 1.5 * imp, 2),
        "gaze": (0.0, -2.4),
        "lid": 0.06,
        "hair_sway": round(5.5 * imp + 3.5 * vel, 2),
        "cloth_sway": round(3.8 * imp + 2.5 * vel, 2),
        "pallu_sway": round(7.0 * imp + 4.5 * vel, 2),
        "neck_sway": round(1.5 * vel, 2),
        "jewel_sway": round(4.2 * imp + 2.5 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "overhead_cleave_ready",
        "fx_intensity": round(_clamp01(0.42 + 0.58 * imp), 3),
        "fx_extra": {"weight_bias": round(0.40 * drive - 0.30 * antic, 3), "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_cross_arm_block(phase: float) -> Dict[str, Any]:
    """Coiled readying -> explosive asymmetric 2.5D X-block impact brace -> damped guard settle."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.20, strike_peak=0.48, antic_depth=-0.22, overshoot=1.14
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    drive = max(0.0, c)

    # Asymmetric impact-absorbing knee bend: left brace leg drives deep (39), right anchors back (29)
    th_l = _clamp(26.0 + 4.0 * antic + 12.0 * drive, 22.0, 44.0)
    th_r = _clamp(24.0 + 7.5 * antic + 4.5 * drive, 20.0, 38.0)
    legs = _level_legs(th_l, th_r, shin_wide=3.0 - 3.5 * imp, shin_narrow_sign=1.0)

    # Shoulder-height asymmetry & 2.5D depth:
    # Left outer brace shoulder tucks low (+11), right foreground arm drives slightly higher (-5)
    # and foreshortens forward toward the incoming blow!
    dy_l = round(4.5 + 3.0 * antic + 6.5 * drive, 1)
    dy_r = round(2.5 + 2.0 * antic - 7.5 * drive, 1)

    ul_r = round(190.0 - 16.0 * imp, 1)
    fl_r = round(186.0 - 18.0 * imp, 1)

    # Keep both crossed arms well past midline (upper < -10, fore < -110) for myth_indra._is_cross_block_arms
    cx_l = 48.0 - 6.0 * antic + 12.0 * drive
    cy_l = 1036.0 + 10.0 * antic - 22.0 * drive
    cx_r = 50.0 - 6.0 * antic + 14.0 * drive
    cy_r = 1026.0 + 10.0 * antic - 26.0 * drive

    uL, fL = _arm_ik_front("L", DESIGN_HEAD_X + cx_l, cy_l, ul=192.0, fl=190.0, dy=dy_l, prefer="down")
    uR, fR = _arm_ik_front("R", DESIGN_HEAD_X - cx_r, cy_r, ul=ul_r, fl=fl_r, dy=dy_r, prefer="down")

    arms = [
        Arm("L", uL, fL, ul=192, fl=190, hand="fist", dy=dy_l),
        Arm("R", uR, fR, ul=ul_r, fl=fl_r, hand="fist", dy=dy_r),
    ]

    tilt = -2.2 * antic + 4.6 * drive
    ht = 1.8 * antic - 3.6 * drive
    nod = 5.5 + 3.5 * antic + 6.5 * imp
    # Heavy impact squash on brace peak (sy < 1, sx > 1)
    sq_amt = -0.022 * antic - 0.056 * imp
    sx, sy = _volume_squash(sq_amt)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": "angry" if imp > 0.35 else "stern",
        "mouth": "grit" if imp > 0.25 else "stern",
        "brow_dy": round(4.8 + 1.4 * imp, 2),
        "gaze": (0.8 * imp, -2.2),
        "lid": round(0.16 + 0.04 * imp, 3),
        "hair_sway": round(5.0 * imp + 3.5 * vel, 2),
        "cloth_sway": round(3.5 * imp + 2.2 * vel, 2),
        "pallu_sway": round(6.5 * imp + 4.0 * vel, 2),
        "neck_sway": round(1.8 * imp, 2),
        "jewel_sway": round(3.8 * imp + 2.0 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "cross_arm_block",
        "fx_intensity": round(_clamp01(0.45 + 0.55 * imp), 3),
        "fx_extra": {"weight_bias": round(-0.42 * drive, 3), "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_low_sweep_crouch(phase: float) -> Dict[str, Any]:
    """Coiled right-leg gather -> explosive wide asymmetric low sweep -> stabilized martial crouch."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.22, strike_peak=0.50, antic_depth=-0.26, overshoot=1.15
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    drive = max(0.0, c)

    # Strong asymmetric weight shift: anticipation gathers on R (38 vs 46), sweep plunges onto L (53 vs 40)
    th_l = _clamp(42.0 - 4.5 * antic + 10.5 * drive, 34.0, 54.0)
    th_r = _clamp(42.0 + 4.5 * antic - 2.0 * drive, 34.0, 50.0)
    legs = _level_legs(th_l, th_r, shin_wide=-12.5 - 2.0 * imp, shin_narrow_sign=-1.0)

    # Shoulder-height asymmetry: sweeping left shoulder plunges low (+18), counter-guard right lifts (-11)
    dy_l = round(6.0 - 4.0 * antic + 12.0 * drive, 1)
    dy_r = round(-3.0 - 5.0 * antic - 8.0 * drive, 1)

    # Foreshortened sweeping left arm whipping out wide toward camera-left
    ul_l = round(196.0 - 12.0 * imp, 1)
    fl_l = round(192.0 - 14.0 * imp, 1)

    tx_l = 310.0 + 96.0 * antic - 84.0 * drive
    ty_l = 1264.0 - 10.0 * antic - 28.0 * drive
    tx_r = 652.0 - 12.0 * antic - 10.0 * drive
    ty_r = 996.0 + 12.0 * antic - 32.0 * drive

    uL, fL = _arm_ik_front("L", tx_l, ty_l, ul=ul_l, fl=fl_l, dy=dy_l, prefer="down")
    uR, fR = _arm_ik_front("R", tx_r, ty_r, ul=192.0, fl=184.0, dy=dy_r, prefer="down")

    arms = [
        Arm("L", uL, fL, ul=ul_l, fl=fl_l, hand="open", dy=dy_l),
        Arm("R", uR, fR, ul=192, fl=184, hand="fist", dy=dy_r),
    ]

    tilt = -3.8 + 6.8 * antic - 5.6 * drive
    ht = 3.6 - 5.4 * antic + 4.2 * drive
    nod = 9.0 + 3.0 * antic + 4.5 * imp
    sq_amt = -0.042 * antic - 0.068 * imp
    sx, sy = _volume_squash(sq_amt)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": "angry" if imp > 0.65 else "stern",
        "mouth": "grit",
        "brow_dy": round(4.5 + 1.2 * imp, 2),
        "gaze": (-2.4, -2.0),
        "lid": 0.14,
        "hair_sway": round(9.5 * imp + 5.0 * vel, 2),
        "cloth_sway": round(7.2 * imp + 3.8 * vel, 2),
        "pallu_sway": round(12.5 * imp + 6.0 * vel, 2),
        "neck_sway": round(3.4 * imp + 1.6 * vel, 2),
        "jewel_sway": round(6.2 * imp + 3.0 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "low_sweep_crouch",
        "fx_intensity": round(_clamp01(0.35 + 0.65 * imp), 3),
        "fx_extra": {"weight_bias": round(-0.55 * drive + 0.35 * antic, 3), "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_divine_wrath_roar(phase: float) -> Dict[str, Any]:
    """Inward compression crouch -> explosive asymmetric Raudra roar -> trembling divine settle."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.22, strike_peak=0.48, antic_depth=-0.26, overshoot=1.16
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    drive = max(0.0, c)
    tremor = math.sin(2.0 * math.pi * u * 3.5) * 1.8 * imp

    # Asymmetric power-up leg plant: inward crouch gathers on L (33 vs 28), roar explodes onto R (26 vs 36)
    th_l = _clamp(25.0 + 8.0 * antic + 2.0 * drive, 20.0, 38.0)
    th_r = _clamp(24.0 + 4.0 * antic + 11.0 * drive, 20.0, 40.0)
    legs = _level_legs(th_l, th_r, shin_wide=5.0 + 2.0 * imp - 2.5 * antic, shin_narrow_sign=1.0)

    # Shoulder-height asymmetry + foreshortened surging L fist vs coiled R fist
    dy_l = round(4.0 * antic - 18.0 * drive, 1)
    dy_r = round(7.5 * antic - 9.5 * drive, 1)
    uL_ang = round(42.0 - 8.0 * antic + 19.0 * drive + tremor, 2)
    fL_ang = round(-10.0 + 5.0 * antic - 14.0 * drive, 2)
    uR_ang = round(44.0 - 6.0 * antic + 11.0 * drive - tremor, 2)
    fR_ang = round(-10.0 + 4.0 * antic - 8.0 * drive, 2)

    ul_l = round(198.0 - 15.0 * imp, 1)
    fl_l = round(188.0 - 14.0 * imp, 1)

    arms = [
        Arm("L", uL_ang, fL_ang, ul=ul_l, fl=fl_l, hand="fist", dy=dy_l),
        Arm("R", uR_ang, fR_ang, ul=198, fl=188, hand="fist", dy=dy_r),
    ]

    tilt = 2.6 * antic - 3.8 * drive + tremor * 0.55
    ht = 3.2 * antic - 9.0 * drive + tremor * 0.45
    nod = 3.0 + 6.5 * antic - 11.5 * drive
    sq_amt = -0.048 * antic + 0.046 * imp
    sx, sy = _volume_squash(sq_amt)

    expr_name = "fierce_raudra" if "fierce_raudra" in ch.EXPR else "angry"
    mouth = "ah" if imp > 0.42 else "grit"
    mopen = _clamp(0.35 - 0.15 * antic + 0.62 * imp, 0.18, 0.96)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": expr_name,
        "mouth": mouth,
        "mouth_open": round(mopen, 3),
        "brow_dy": round(5.2 + 2.2 * imp, 2),
        "eye_pop": round(1.04 + 0.12 * imp, 3),
        "gaze": (0.0, -2.5),
        "lid": 0.0,
        "hair_sway": round(10.5 * imp + tremor * 2.2 + 3.0 * vel, 2),
        "cloth_sway": round(8.5 * imp + 2.2 * vel, 2),
        "pallu_sway": round(13.5 * imp + 4.0 * vel, 2),
        "neck_sway": round(2.5 * tremor, 2),
        "jewel_sway": round(6.8 * imp + 2.0 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "divine_wrath_roar",
        "fx_intensity": round(_clamp01(0.40 + 0.60 * imp), 3),
        "fx_extra": {"weight_bias": round(0.42 * drive - 0.25 * antic, 3), "vel": round(vel, 3)},
        "phase": u,
    }


def _pose_archer_front_aim(phase: float) -> Dict[str, Any]:
    """Front-angled Dhanush draw: stance settle -> full-tension foreshortened aim -> release recoil."""
    u = _clamp01(phase)
    # 3-stage archery curve: draw build [0..0.48], taut full-draw lock [0.48..0.76], snap release [0.76..1.0]
    if u < 0.48:
        draw = _clamp01(0.42 + 0.58 * _anticipation_snap_follow(u / 0.48, antic_end=0.28, strike_peak=0.78, antic_depth=-0.12, overshoot=1.04))
        rel = 0.0
        recoil = 0.0
    elif u < 0.78:
        draw = 1.0
        rel = 0.0
        recoil = 0.0
    else:
        ru = (u - 0.78) / 0.22
        recoil = _anticipation_snap_follow(ru, antic_end=0.14, strike_peak=0.46, antic_depth=-0.08, overshoot=1.15)
        rel = 1.0 if ru >= 0.12 else 0.0
        draw = _clamp01(1.0 - 0.75 * max(0.0, recoil))

    antic = math.sin(math.pi * _clamp01(u / 0.30)) if u < 0.30 else 0.0

    # Asymmetric archer weight shift: weight anchored heavily on rear R leg (34) vs planted lead L (25)
    th_l = _clamp(24.0 + 3.0 * antic + 1.5 * draw - 1.5 * max(0.0, recoil), 20.0, 32.0)
    th_r = _clamp(29.0 + 4.0 * antic + 5.5 * draw + 2.0 * max(0.0, recoil), 25.0, 40.0)
    legs = _level_legs(th_l, th_r, shin_wide=4.5, shin_narrow_sign=1.0)

    # Distinct shoulder-height asymmetry: bow arm L locked lower (-6) & foreshortened toward camera,
    # draw arm R lifted high (-16) near cheek; snaps back cleanly on release!
    dy_l = round(-2.5 - 4.0 * draw - 3.5 * max(0.0, recoil), 1)
    dy_r = round(-6.5 - 10.5 * draw + 6.0 * max(0.0, recoil), 1)

    ul_l = round(_clamp(174.0 - 30.0 * draw + 8.0 * max(0.0, recoil), 136.0, 182.0), 1)
    fl_l = round(_clamp(164.0 - 30.0 * draw + 8.0 * max(0.0, recoil), 126.0, 172.0), 1)

    tx_l = 436.0 + 14.0 * draw - 10.0 * max(0.0, recoil)
    ty_l = 986.0 - 20.0 * draw - 12.0 * max(0.0, recoil)
    tx_r = 610.0 + 16.0 * draw + 74.0 * max(0.0, recoil)
    ty_r = 906.0 - 44.0 * draw + 16.0 * max(0.0, recoil)

    uL, fL = _arm_ik_front("L", tx_l, ty_l, ul=ul_l, fl=fl_l, dy=dy_l, prefer="down")
    uR, fR = _arm_ik_front("R", tx_r, ty_r, ul=192.0, fl=186.0, dy=dy_r, prefer="high_out")

    arms = [
        Arm("L", uL, fL, ul=ul_l, fl=fl_l, hand="grip", dy=dy_l),
        Arm("R", uR, fR, ul=192, fl=186, hand="open" if rel > 0.5 else "fist", dy=dy_r),
    ]

    tilt = -3.2 - 2.4 * draw + 2.2 * max(0.0, recoil)
    ht = 2.6 + 2.2 * draw - 1.4 * max(0.0, recoil)
    sq_amt = -0.022 * antic + 0.018 * draw - 0.024 * max(0.0, recoil)
    sx, sy = _volume_squash(sq_amt)

    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(3.0 + 1.5 * draw, 2),
        "expression": "stern",
        "mouth": "grit" if (draw > 0.85 and rel < 0.5) else "stern",
        "brow_dy": round(4.0 + 0.8 * draw, 2),
        "gaze": (-0.6 * draw, -0.4),
        "lid": round(0.18 + 0.04 * draw - 0.08 * rel, 3),
        "hair_sway": round(-3.5 * draw + 6.5 * max(0.0, recoil), 2),
        "cloth_sway": round(-2.6 * draw + 4.8 * max(0.0, recoil), 2),
        "pallu_sway": round(-5.2 * draw + 8.5 * max(0.0, recoil), 2),
        "neck_sway": round(-1.5 * draw + 2.0 * max(0.0, recoil), 2),
        "jewel_sway": round(-2.4 * draw + 4.0 * max(0.0, recoil), 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "archer_front_aim",
        "fx_intensity": round(_clamp01(draw if rel < 0.5 else 0.85), 3),
        "fx_extra": {
            "released": rel > 0.5,
            "draw": round(draw, 3),
            "recoil": round(max(0.0, recoil), 3),
            "weight_bias": 0.40,
        },
        "phase": u,
    }


def _pose_victory_salute(phase: float) -> Dict[str, Any]:
    """Athletic crouch gather -> triumphant skyward weapon thrust with overshoot -> proud hero settle."""
    dyn = _combat_dynamics_envelope(
        phase, antic_end=0.20, strike_peak=0.48, antic_depth=-0.22, overshoot=1.14
    )
    u, c, antic, imp, vel = dyn["u"], dyn["curve"], dyn["antic"], dyn["impact"], dyn["vel"]
    drive = max(0.0, c)
    b = _breath_wave(u)

    # Asymmetric triumphant plant: brief crouch gather -> proud weight shift onto right leg (18 vs 28)
    th_l = _clamp(20.0 + 8.0 * antic - 2.0 * drive, 16.0, 32.0)
    th_r = _clamp(22.0 + 4.0 * antic + 6.5 * drive, 18.0, 34.0)
    legs = _level_legs(th_l, th_r, shin_wide=5.0 - 1.0 * antic, shin_narrow_sign=1.0)

    # Strong shoulder-height asymmetry: left hip-planted shoulder drops (+10), right salute shoulder surges (-26)
    dy_l = round(4.0 + 4.0 * antic + 6.0 * drive, 1)
    dy_r = round(-6.0 + 10.0 * antic - 20.0 * drive, 1)

    uL, fL = _arm_ik_front("L", 404.0 - 8.0 * antic, 1222.0 + 14.0 * antic, ul=196.0, fl=190.0, dy=dy_l, prefer="out")
    uR = round(_clamp(134.0 - 18.0 * antic + 28.0 * drive, 108.0, 172.0), 2)
    fR = round(_clamp(152.0 - 18.0 * antic + 24.0 * drive, 122.0, 178.0), 2)
    weapon_prop = _available_prop("khadga_straight", fallback="trishula")

    arms = [
        Arm("L", uL, fL, ul=196, fl=190, hand="fist", dy=dy_l),
        Arm(
            "R",
            uR,
            fR,
            ul=200,
            fl=194,
            hand="fist",
            hold=weapon_prop,
            hold_angle=round(6.0 + 4.0 * drive, 1),
            dy=dy_r,
        ),
    ]

    tilt = -1.6 + 2.4 * antic - 3.8 * drive
    ht = -2.2 + 2.0 * antic - 4.0 * drive
    nod = -3.0 + 5.5 * antic - 7.5 * drive
    sq_amt = -0.042 * antic + 0.048 * imp
    sx, sy = _volume_squash(sq_amt)

    expr_name = "triumphant" if "triumphant" in ch.EXPR else "joy"
    fig_params = {
        "view": "front",
        "pose": "stand",
        "stance": "straight",
        "arms": arms,
        "legs": legs,
        "tilt": round(tilt, 2),
        "head_tilt": round(ht, 2),
        "head_nod_dy": round(nod, 2),
        "expression": expr_name,
        "mouth": "grin",
        "brow_dy": round(-3.0 - 1.2 * imp, 2),
        "gaze": (2.0, -3.2),
        "lid": 0.0,
        "hair_sway": round(4.0 + 3.5 * b + 3.5 * vel, 2),
        "cloth_sway": round(3.0 + 2.8 * b + 2.5 * vel, 2),
        "pallu_sway": round(5.5 + 4.0 * b + 4.5 * vel, 2),
        "neck_sway": round(1.8 * b + 1.2 * vel, 2),
        "jewel_sway": round(3.0 * b + 2.5 * vel, 2),
    }
    return {
        "figure_params": fig_params,
        "squash_x": sx,
        "squash_y": sy,
        "fx_kind": "victory_salute",
        "fx_intensity": round(_clamp01(0.55 + 0.45 * imp), 3),
        "fx_extra": {"weight_bias": round(0.35 * drive, 3), "vel": round(vel, 3)},
        "phase": u,
    }


# ---------------------------------------------------------------------------
# Public Registry: FRONT_POSES (8 Distinct Front-View Combat Stances)
# ---------------------------------------------------------------------------

FRONT_POSES: Dict[str, Dict[str, Any]] = {
    "heroic_guard": {
        "label": "Heroic Guard",
        "sanskrit": "Vira-Sthana",
        "description": "Wide grounded warrior stance, raised guard hands, determined gaze.",
        "builder": _pose_heroic_guard,
    },
    "forward_lunge_strike": {
        "label": "Forward Lunge Strike",
        "sanskrit": "Agragami-Prahara",
        "description": "Deep knee bend with foreshortened lead fist thrusting toward camera.",
        "builder": _pose_forward_lunge_strike,
    },
    "overhead_cleave_ready": {
        "label": "Overhead Cleave Ready",
        "sanskrit": "Urdhva-Khadga",
        "description": "Both arms raised high above crown, chest lifted, coiled to cleave down.",
        "builder": _pose_overhead_cleave_ready,
    },
    "cross_arm_block": {
        "label": "Cross-Arm Block",
        "sanskrit": "Vajra-Kavacha",
        "description": "Forearms crossed tightly across chest with defensive energy brace.",
        "builder": _pose_cross_arm_block,
    },
    "low_sweep_crouch": {
        "label": "Low Sweep Crouch",
        "sanskrit": "Simha-Nata",
        "description": "Low coiled martial crouch with wide stabilizing footwork.",
        "builder": _pose_low_sweep_crouch,
    },
    "divine_wrath_roar": {
        "label": "Divine Wrath Roar",
        "sanskrit": "Raudra-Garjana",
        "description": "Raudra power-up stance, fists clenched at sides, head tilted, fiery brows.",
        "builder": _pose_divine_wrath_roar,
    },
    "archer_front_aim": {
        "label": "Archer Front Aim",
        "sanskrit": "Dhanur-Lakshya",
        "description": "Front-angled bow draw aiming directly down-barrel toward viewer.",
        "builder": _pose_archer_front_aim,
    },
    "victory_salute": {
        "label": "Victory Salute",
        "sanskrit": "Vijaya-Mudra",
        "description": "Weapon and arm raised skyward in triumphant hero pose.",
        "builder": _pose_victory_salute,
    },
}


def _resolve_pose(pose_name: str) -> Dict[str, Any]:
    key = str(pose_name).strip().lower().replace("-", "_").replace(" ", "_")
    if key not in FRONT_POSES:
        valid = ", ".join(FRONT_POSES.keys())
        raise ValueError(f"Unknown front pose {pose_name!r}. Valid poses: {valid}")
    return FRONT_POSES[key]


def front_pose_params(pose_name: str, phase: float = 0.5) -> Dict[str, Any]:
    """Return clean pose/figure overrides compatible with `crayon_human.Figure`.

    Example:
        fig = crayon_human.Figure("hero", **front_pose_params("heroic_guard", phase=0.5))
    """
    spec = _resolve_pose(pose_name)
    state = spec["builder"](_safe_phase(phase, default=0.5))
    return dict(state["figure_params"])


# ---------------------------------------------------------------------------
# Canon-Compatible Pose Overrides, Multi-Arm Retargeting & Builder Wrapper
# ---------------------------------------------------------------------------

_SECONDARY_ARM_PROFILES: Dict[str, Dict[str, float]] = {
    "heroic_guard": {
        "du": 7.0, "df": 6.0, "ddy": -2.0, "wave_u": 4.0, "wave_f": 5.0, "tremor": 0.0,
    },
    "forward_lunge_strike": {
        "du": 14.0, "df": 10.0, "ddy": -5.0, "wave_u": 6.0, "wave_f": 8.0, "tremor": 0.0,
    },
    "overhead_cleave_ready": {
        "du": 18.0, "df": 14.0, "ddy": -9.0, "wave_u": 5.0, "wave_f": 6.0, "tremor": 0.0,
    },
    "cross_arm_block": {
        "du": 12.0, "df": -6.0, "ddy": -3.0, "wave_u": 3.5, "wave_f": 4.0, "tremor": 0.0,
    },
    "low_sweep_crouch": {
        "du": -10.0, "df": -12.0, "ddy": 8.0, "wave_u": 5.0, "wave_f": 6.0, "tremor": 0.0,
    },
    "divine_wrath_roar": {
        "du": 16.0, "df": 12.0, "ddy": -7.0, "wave_u": 4.0, "wave_f": 5.0, "tremor": 2.4,
    },
    "archer_front_aim": {
        "du": 9.0, "df": 7.0, "ddy": -3.0, "wave_u": 3.0, "wave_f": 3.5, "tremor": 0.0,
    },
    "victory_salute": {
        "du": 20.0, "df": 18.0, "ddy": -11.0, "wave_u": 4.5, "wave_f": 5.5, "tremor": 0.0,
    },
}

_CANON_SAFE_BODY_KEYS: Tuple[str, ...] = (
    "legs",
    "tilt",
    "head_tilt",
    "head_nod_dy",
    "mouth",
    "brow_dy",
    "gaze",
    "lid",
    "hair_sway",
    "cloth_sway",
    "pallu_sway",
    "neck_sway",
    "jewel_sway",
    "mouth_open",
    "eye_pop",
)

_DUP_KW_RE = re.compile(r"multiple values for keyword argument ['\"]([A-Za-z0-9_]+)['\"]")
_UNEXP_KW_RE = re.compile(r"unexpected keyword argument ['\"]([A-Za-z0-9_]+)['\"]")


def _norm_pose_key(pose_name: str) -> str:
    key = str(pose_name).strip().lower().replace("-", "_").replace(" ", "_")
    if key not in FRONT_POSES:
        valid = ", ".join(FRONT_POSES.keys())
        raise ValueError(f"Unknown front pose {pose_name!r}. Valid poses: {valid}")
    return key


def _clone_arm(arm: Arm, *, keep_props: bool = True) -> Arm:
    """Return an independent shallow copy of a `crayon_human.Arm`."""
    side = "L" if arm.sd < 0 else "R"
    return Arm(
        side=side,
        upper=float(arm.upper),
        fore=float(arm.fore),
        ul=float(arm.ul),
        fl=float(arm.fl),
        hand=arm.hand,
        hold=(arm.hold if keep_props else None),
        hold_angle=(float(arm.hold_angle) if keep_props else 0.0),
        dy=float(arm.dy),
        hold_dy=(float(arm.hold_dy) if keep_props else 0.0),
        hold_dx=(float(arm.hold_dx) if keep_props else 0.0),
        back=bool(getattr(arm, "back", False)),
    )


def _coerce_arms(base_arms: Optional[Sequence[Any]]) -> List[Arm]:
    """Normalize either `list[Arm]` or myth_shakti/myth_deva tuple specs into fresh `Arm` objects."""
    if not base_arms:
        return []
    out: List[Arm] = []
    for idx, entry in enumerate(base_arms):
        if isinstance(entry, Arm):
            out.append(_clone_arm(entry, keep_props=True))
        elif isinstance(entry, (tuple, list)) and len(entry) >= 4:
            hold, upper, fore, dy = entry[:4]
            hand = entry[4] if len(entry) > 4 else ("fist" if hold else "open")
            extra_kw = dict(entry[5]) if len(entry) > 5 and isinstance(entry[5], dict) else {}
            side = extra_kw.pop("side", "L" if idx % 2 == 0 else "R")
            out.append(Arm(side=side, upper=upper, fore=fore, hand=hand, hold=hold, dy=dy, **extra_kw))
        else:
            raise TypeError(
                f"Unsupported arm entry at index {idx}: expected crayon_human.Arm or arm-spec tuple, got {type(entry).__name__}"
            )
    return out


def _arm_to_pose_dict(arm: Arm, sw: float = 140.0) -> Dict[str, Any]:
    """Convert an `Arm` into a standardized L/R pose descriptor with angles and joint target offsets."""
    side = "L" if arm.sd < 0 else "R"
    (sx, sy), (ex, ey), (wx, wy) = arm.joints(sw)
    wrist_ang = round(math.degrees(math.atan2(wy - ey, wx - ex)) - 90.0, 2)
    return {
        "side": side,
        "upper": round(float(arm.upper), 2),
        "fore": round(float(arm.fore), 2),
        "wrist_angle": wrist_ang,
        "ul": round(float(arm.ul), 2),
        "fl": round(float(arm.fl), 2),
        "dy": round(float(arm.dy), 2),
        "hand": arm.hand,
        "hold": arm.hold,
        "hold_angle": round(float(arm.hold_angle), 2),
        "hold_dx": round(float(arm.hold_dx), 2),
        "hold_dy": round(float(arm.hold_dy), 2),
        "shoulder": (round(sx, 2), round(sy, 2)),
        "elbow": (round(ex, 2), round(ey, 2)),
        "wrist": (round(wx, 2), round(wy, 2)),
        "target_offset": (round(wx - sx, 2), round(wy - sy, 2)),
    }


def canon_pose_overrides(
    pose_name: str,
    phase: float = 0.5,
    keep_weapons: bool = True,
) -> Dict[str, Any]:
    """Return a standardized pose override dict safe for both canon builders and plain `Figure`.

    Includes:
      - `arm_pose`: L/R shoulder/elbow/wrist angles, limb lengths, hand state & joint target offsets
      - `legs`, `tilt`, `head_tilt`, `head_nod_dy`
      - `expression`, `mouth`, `brow_dy`, `gaze`, `lid` (plus `mouth_open`/`eye_pop` when active)
      - sway params: `hair_sway`, `cloth_sway`, `pallu_sway`, `neck_sway`, `jewel_sway`
      - `arms`: `[Arm, Arm]` for plain `Figure`
      - `squash_x`, `squash_y`, `fx_kind`, `fx_intensity`, `pose_name`, `phase`, `keep_weapons`
    """
    key = _norm_pose_key(pose_name)
    u = _safe_phase(phase, default=0.5)
    state = FRONT_POSES[key]["builder"](u)
    fp = dict(state["figure_params"])

    raw_arms = fp.get("arms") or [Arm("L", 9, 5), Arm("R", 9, 5)]
    cloned_arms = [_clone_arm(a, keep_props=keep_weapons) for a in raw_arms]
    arm_l = next((a for a in cloned_arms if a.sd < 0), cloned_arms[0])
    arm_r = next((a for a in cloned_arms if a.sd > 0), cloned_arms[-1])

    out: Dict[str, Any] = {
        "pose_name": key,
        "phase": u,
        "keep_weapons": bool(keep_weapons),
        "arm_pose": {
            "L": _arm_to_pose_dict(arm_l),
            "R": _arm_to_pose_dict(arm_r),
        },
        "arms": cloned_arms,
        "legs": copy.deepcopy(fp.get("legs") or {}),
        "tilt": float(fp.get("tilt", 0.0)),
        "head_tilt": float(fp.get("head_tilt", 0.0)),
        "head_nod_dy": float(fp.get("head_nod_dy", 0.0)),
        "expression": fp.get("expression", "stern"),
        "mouth": fp.get("mouth", "stern"),
        "brow_dy": float(fp.get("brow_dy", 0.0)),
        "gaze": tuple(fp.get("gaze", (0.0, 0.0))),
        "lid": float(fp.get("lid", 0.0)),
        "hair_sway": float(fp.get("hair_sway", 0.0)),
        "cloth_sway": float(fp.get("cloth_sway", 0.0)),
        "pallu_sway": float(fp.get("pallu_sway", 0.0)),
        "neck_sway": float(fp.get("neck_sway", 0.0)),
        "jewel_sway": float(fp.get("jewel_sway", 0.0)),
        "squash_x": float(state.get("squash_x", 1.0)),
        "squash_y": float(state.get("squash_y", 1.0)),
        "fx_kind": state.get("fx_kind", key),
        "fx_intensity": float(state.get("fx_intensity", 0.8)),
    }
    if "mouth_open" in fp:
        out["mouth_open"] = float(fp["mouth_open"])
    if "eye_pop" in fp:
        out["eye_pop"] = float(fp["eye_pop"])
    return out


def apply_front_pose_to_arms(
    base_arms: Optional[Sequence[Any]],
    pose_name: str,
    phase: float = 0.5,
    keep_props: bool = True,
) -> List[Arm]:
    """Retarget any canon figure's `list[Arm]` (2, 4, 8, or 10 arms) to a front-pose stance.

    - Primary L/R combat arms adopt the stance's exact shoulder/elbow/wrist kinematics and
      proportional foreshortening.
    - Extra divine arms (front or `back=True`) receive stance-matched dynamic radial fan,
      lift/drop, and recoil/tremor so all weapons stay cleanly separated.
    - Every held weapon/prop (`hold`, `hold_dx`, `hold_dy`, `back`) is preserved when
      `keep_props=True`. Input arms are never mutated in place.
    """
    key = _norm_pose_key(pose_name)
    u = _safe_phase(phase, default=0.5)
    ov = canon_pose_overrides(key, phase=u, keep_weapons=keep_props)

    arms = _coerce_arms(base_arms)
    if not arms:
        return list(ov["arms"])

    # Pick one primary front combat arm per side ("L" and "R")
    primary_idx: Dict[str, Optional[int]] = {"L": None, "R": None}
    for idx, arm in enumerate(arms):
        side = "L" if arm.sd < 0 else "R"
        if primary_idx[side] is None and not getattr(arm, "back", False):
            primary_idx[side] = idx
    for idx, arm in enumerate(arms):
        side = "L" if arm.sd < 0 else "R"
        if primary_idx[side] is None:
            primary_idx[side] = idx

    prof = _SECONDARY_ARM_PROFILES.get(key, _SECONDARY_ARM_PROFILES["heroic_guard"])
    b = _breath_wave(u)
    intensity = float(ov.get("fx_intensity", 0.8))
    scale = 0.60 + 0.40 * intensity
    tremor_base = math.sin(2.0 * math.pi * u * 3.0) * prof["tremor"] * intensity

    tier_counter = {"L": 0, "R": 0}
    posed: List[Arm] = []

    for idx, arm in enumerate(arms):
        side = "L" if arm.sd < 0 else "R"
        is_primary = (primary_idx[side] == idx)
        has_prop = bool(keep_props and arm.hold)

        if is_primary:
            target = ov["arm_pose"][side]
            new_upper = round(float(target["upper"]), 2)
            new_fore = round(float(target["fore"]), 2)
            new_ul = round(max(95.0, float(arm.ul) * (float(target["ul"]) / ARM_UL)), 1)
            new_fl = round(max(90.0, float(arm.fl) * (float(target["fl"]) / ARM_FL)), 1)
            new_dy = round(float(arm.dy) + float(target["dy"]) * 0.65, 1)

            if has_prop:
                # Give weapon-bearing primary arms clean facial/crown clearance so long props
                # (maces, tridents, vajra, swords) read heroically in open silhouette space.
                if key == "forward_lunge_strike" and side == "R":
                    new_upper = round(_clamp(new_upper + 18.0, 12.0, 165.0), 2)
                    new_fore = round(_clamp(new_fore + 22.0, -40.0, 165.0), 2)
                elif key == "heroic_guard":
                    new_upper = round(_clamp(new_upper + 14.0, 12.0, 165.0), 2)
                    new_fore = round(_clamp(new_fore + 16.0, -60.0, 165.0), 2)
                elif key == "victory_salute" and side == "R":
                    new_upper = round(_clamp(new_upper - 10.0, 110.0, 168.0), 2)
                    new_fore = round(_clamp(new_fore - 8.0, 125.0, 176.0), 2)
                if target["hand"] == "grip":
                    new_hand = "grip"
                elif arm.hand in ("fist", "grip", "open"):
                    new_hand = arm.hand
                else:
                    new_hand = "fist"
                delta_fore = new_fore - float(arm.fore)
                new_hold_ang = round(float(arm.hold_angle) + _clamp(delta_fore * 0.28, -32.0, 32.0), 1)
                if key == "forward_lunge_strike" and side == "R":
                    new_hold_ang = round(_clamp(new_hold_ang + 18.0, -45.0, 60.0), 1)
                new_hold = arm.hold
                new_hdx = float(arm.hold_dx)
                new_hdy = float(arm.hold_dy)
            else:
                new_hand = target["hand"]
                new_hold = None
                new_hold_ang = 0.0
                new_hdx = 0.0
                new_hdy = 0.0

            posed.append(
                Arm(
                    side=side,
                    upper=new_upper,
                    fore=new_fore,
                    ul=new_ul,
                    fl=new_fl,
                    hand=new_hand,
                    hold=new_hold,
                    hold_angle=new_hold_ang,
                    dy=new_dy,
                    hold_dy=new_hdy,
                    hold_dx=new_hdx,
                    back=bool(getattr(arm, "back", False)),
                )
            )
        else:
            tier_counter[side] += 1
            tier = tier_counter[side]
            tier_mul = 1.0 + 0.16 * (tier - 1)
            side_sign = -1.0 if side == "L" else 1.0
            tremor = tremor_base * side_sign

            # Extra divine arms fan dynamically outward/upward or recoil with stance energy
            du = (prof["du"] * scale + prof["wave_u"] * (b - 0.5)) * tier_mul + tremor
            df = (prof["df"] * scale + prof["wave_f"] * (b - 0.5)) * tier_mul - tremor * 0.5
            new_upper = round(_clamp(float(arm.upper) + du, 14.0, 168.0), 2)
            new_fore = round(_clamp(float(arm.fore) + df, -45.0, 178.0), 2)
            new_dy = round(float(arm.dy) + prof["ddy"] * scale * 0.65, 1)

            if has_prop:
                delta_fore = new_fore - float(arm.fore)
                new_hold_ang = round(float(arm.hold_angle) + _clamp(delta_fore * 0.25, -20.0, 20.0), 1)
                new_hold = arm.hold
                new_hdx = float(arm.hold_dx)
                new_hdy = float(arm.hold_dy)
                new_hand = arm.hand
            else:
                new_hold = None
                new_hold_ang = 0.0
                new_hdx = 0.0
                new_hdy = 0.0
                new_hand = arm.hand if arm.hand not in ("dhyana", "namaste") else "open"

            posed.append(
                Arm(
                    side=side,
                    upper=new_upper,
                    fore=new_fore,
                    ul=float(arm.ul),
                    fl=float(arm.fl),
                    hand=new_hand,
                    hold=new_hold,
                    hold_angle=new_hold_ang,
                    dy=new_dy,
                    hold_dy=new_hdy,
                    hold_dx=new_hdx,
                    back=bool(getattr(arm, "back", False)),
                )
            )

    return posed


def _repose_figure_arms(fig: Figure, posed_arms: List[Arm]) -> None:
    """Replace only the `Figure._arms()` layer entries with `posed_arms`, preserving overlays & shading."""
    if fig is None or not hasattr(fig, "layers") or not hasattr(fig, "_arms"):
        return

    old_ab = list(fig.layers.get("arms_back", []))
    old_a = list(fig.layers.get("arms", []))
    old_h = list(fig.layers.get("hands", []))
    skin_back_ref = f"url(#{fig.uid}_skin_back)"
    skin_ref = f"url(#{fig.uid}_skin)"
    had_back_shade = any(skin_back_ref in chunk for chunk in old_ab)

    # Measure exact chunk counts emitted by fig._arms() for the original arms in the current view
    fig.layers["arms_back"] = []
    fig.layers["arms"] = []
    fig.layers["hands"] = []
    fig._arms()
    n_ab = len(fig.layers["arms_back"])
    n_a = len(fig.layers["arms"])
    n_h = len(fig.layers["hands"])

    tail_ab = old_ab[n_ab:]
    tail_a = old_a[n_a:]
    tail_h = old_h[n_h:]

    # Rebuild arm & hand layers with the retargeted arms
    fig.layers["arms_back"] = []
    fig.layers["arms"] = []
    fig.layers["hands"] = []
    fig.arms = posed_arms
    fig._arms()

    if had_back_shade and fig.layers["arms_back"]:
        fig.layers["arms_back"] = [chunk.replace(skin_ref, skin_back_ref) for chunk in fig.layers["arms_back"]]

    if tail_ab:
        fig.layers["arms_back"].extend(tail_ab)
    if tail_a:
        fig.layers["arms"].extend(tail_a)
    if tail_h:
        fig.layers["hands"].extend(tail_h)


def pose_canon_figure(
    builder_fn: Callable[..., Any],
    pose_name: str,
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    **builder_kwargs: Any,
) -> Any:
    """Build ANY canon deity/asura figure OR plain `Figure` in one of the 8 front-pose stances.

    Works seamlessly with:
      - Plain `crayon_human.Figure`
      - Multi-arm goddesses (`myth_devi.chandika`, `myth_devi.durga`, `myth_devi.kali`, `myth_shakti.shakti`, ...)
      - Devas (`myth_indra.indra`, `myth_deva.deva`, `myth_kubera.kubera`, ...)
      - Trimurti & epics (`myth_gods.shiva`, `vishnu`, `brahma`, `krishna`, `rama`, `hanuman`, `ganesha`, ...)
      - Asuras (`myth_devi.raktabija`, `myth_asura.shumbha`, `mahisha`, `asura`, ...)

    Optional kwarg `keep_weapons` (default `True`) preserves every held weapon/prop while
    retargeting primary combat arms and dynamically fanning secondary divine arms.
    """
    key = _norm_pose_key(pose_name)
    u = _clamp01(phase)
    user_kw = dict(builder_kwargs)
    keep_weapons = bool(user_kw.pop("keep_weapons", True))
    ov = canon_pose_overrides(key, phase=u, keep_weapons=keep_weapons)

    # Case 1: Plain crayon_human.Figure (or subclass)
    if isinstance(builder_fn, type) and issubclass(builder_fn, Figure):
        uid = user_kw.pop("uid", _uid(f"fp_{key[:4]}"))
        call_kw: Dict[str, Any] = {
            "view": view,
            "facing": facing,
            "pose": "stand",
            "stance": "straight",
            "expression": ov["expression"],
        }
        for k in _CANON_SAFE_BODY_KEYS:
            if k in ov:
                call_kw[k] = copy.deepcopy(ov[k])
        user_arms = user_kw.pop("arms", None)
        if user_arms is not None:
            call_kw["arms"] = apply_front_pose_to_arms(user_arms, key, phase=u, keep_props=keep_weapons)
        else:
            call_kw["arms"] = list(ov["arms"])
        call_kw.update(user_kw)
        fig = builder_fn(uid, **call_kw)
        fig._front_pose = key
        fig._front_pose_phase = u
        fig._front_pose_squash = (ov["squash_x"], ov["squash_y"])
        return fig

    # Case 2: Canon deity/asura builder function (or functools.partial)
    sig = inspect.signature(builder_fn)
    params = sig.parameters
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    # If user explicitly supplied custom `arms`, retarget & apply after canon build so tuple-arm
    # builders (like chandika/devi_base) and fixed-arm builders (like indra/deva_base) never crash.
    explicit_user_arms = user_kw.pop("arms", None)

    injected_defaults: Dict[str, Any] = {}
    for k in _CANON_SAFE_BODY_KEYS:
        if k in ov and k not in user_kw:
            if has_var_kw or k in params:
                injected_defaults[k] = copy.deepcopy(ov[k])

    if "view" not in user_kw and (has_var_kw or "view" in params):
        injected_defaults["view"] = view
    if "facing" not in user_kw and (has_var_kw or "facing" in params):
        injected_defaults["facing"] = facing

    if "em" in params and "em" not in user_kw and "expression" not in user_kw:
        injected_defaults["em"] = ov["expression"]
    elif "expression" in params and "expression" not in user_kw and "em" not in user_kw:
        injected_defaults["expression"] = ov["expression"]

    # Build figure, gracefully shedding any pose-injected key that a specialized builder hardcodes
    # (e.g. myth_gods.brahma passes head_tilt internally for its side heads).
    fig = None
    for _ in range(len(injected_defaults) + 1):
        call_kw = dict(injected_defaults)
        call_kw.update(user_kw)
        try:
            fig = builder_fn(**call_kw)
            break
        except TypeError as exc:
            msg = str(exc)
            m = _DUP_KW_RE.search(msg) or _UNEXP_KW_RE.search(msg)
            if m and m.group(1) in injected_defaults:
                injected_defaults.pop(m.group(1), None)
                continue
            raise

    # Retarget arms on the constructed Figure (supports both Figure and MultiHead wrappers like Brahma)
    target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", None)
    if target_fig is not None and hasattr(target_fig, "arms"):
        src_arms = explicit_user_arms if explicit_user_arms is not None else target_fig.arms
        posed_arms = apply_front_pose_to_arms(src_arms, key, phase=u, keep_props=keep_weapons)
        _repose_figure_arms(target_fig, posed_arms)
        target_fig._front_pose = key
        target_fig._front_pose_phase = u
        target_fig._front_pose_squash = (ov["squash_x"], ov["squash_y"])

    if fig is not None:
        fig._front_pose = key
        fig._front_pose_phase = u
        fig._front_pose_squash = (ov["squash_x"], ov["squash_y"])
    return fig


# ---------------------------------------------------------------------------
# Warm-Crayon 2.5D Combat FX Overlays (bg_fx & fg_fx)
# ---------------------------------------------------------------------------

def _svg_ground_shadow(
    foot_l_c: Tuple[float, float],
    foot_r_c: Tuple[float, float],
    ground_y: float,
    sc: float,
    weight_bias: float = 0.0,
) -> str:
    """Grounded warm-plum floor contact shadows reflecting L/R knee-bend weight shift."""
    wb = _clamp(float(weight_bias), -0.7, 0.7)
    cx = 0.5 * (foot_l_c[0] + foot_r_c[0]) + wb * 24.0 * sc
    span = abs(foot_r_c[0] - foot_l_c[0])
    rx_all = max(135.0 * sc, span * 0.64 + 82.0 * sc)
    rx_l = (70.0 - 14.0 * wb) * sc
    rx_r = (70.0 + 14.0 * wb) * sc
    op_l = _clamp(0.24 - 0.06 * wb, 0.16, 0.34)
    op_r = _clamp(0.24 + 0.06 * wb, 0.16, 0.34)
    return (
        f'<g class="front-pose-ground" stroke="none">'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 4*sc:.1f}" rx="{rx_all:.1f}" ry="{22*sc:.1f}" fill="{SHADOW_PLUM}" opacity="0.16"/>'
        f'<ellipse cx="{foot_l_c[0]:.1f}" cy="{ground_y + 3*sc:.1f}" rx="{rx_l:.1f}" ry="{13*sc:.1f}" fill="{SHADOW_PLUM}" opacity="{op_l:.2f}"/>'
        f'<ellipse cx="{foot_r_c[0]:.1f}" cy="{ground_y + 3*sc:.1f}" rx="{rx_r:.1f}" ry="{13*sc:.1f}" fill="{SHADOW_PLUM}" opacity="{op_r:.2f}"/>'
        f'</g>'
    )


def _svg_heroic_guard_fx(cx: float, chest_y: float, ground_y: float, wL: Tuple[float, float], wR: Tuple[float, float], sc: float, intensity: float) -> Tuple[str, str]:
    """Layered 2.5D guard aura: closer/brighter lead-fist guard arc vs softer rear guard arc."""
    gid = _uid("hg")
    op = 0.48 + 0.36 * intensity
    bg = (
        f'<defs><radialGradient id="{gid}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{GOLD_LIGHT}" stop-opacity="{0.44 * op:.2f}"/>'
        f'<stop offset="0.58" stop-color="{GOLD_AMBER}" stop-opacity="{0.18 * op:.2f}"/>'
        f'<stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{chest_y:.1f}" r="{395*sc:.1f}" fill="url(#{gid}_aura)" stroke="none"/>'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 2*sc:.1f}" rx="{295*sc:.1f}" ry="{44*sc:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="{4.5*sc:.1f}" stroke-dasharray="{18*sc:.1f} {12*sc:.1f}" opacity="{0.52*op:.2f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 2*sc:.1f}" rx="{210*sc:.1f}" ry="{28*sc:.1f}" '
        f'fill="none" stroke="{SAFFRON}" stroke-width="{2.6*sc:.1f}" opacity="{0.36*op:.2f}"/>'
    )
    fg = (
        f'<g class="fx-heroic-guard" fill="none" stroke-linecap="round">'
        # Lead left guard arc (closer to camera: thicker + warm cream highlight core)
        f'<path d="M{wL[0]-62*sc:.1f} {wL[1]+34*sc:.1f} Q{wL[0]-82*sc:.1f} {wL[1]-22*sc:.1f} {wL[0]-18*sc:.1f} {wL[1]-62*sc:.1f}" '
        f'stroke="{GOLD_BRIGHT}" stroke-width="{8.0*sc:.1f}" opacity="{0.82*op:.2f}"/>'
        f'<path d="M{wL[0]-56*sc:.1f} {wL[1]+26*sc:.1f} Q{wL[0]-72*sc:.1f} {wL[1]-18*sc:.1f} {wL[0]-20*sc:.1f} {wL[1]-52*sc:.1f}" '
        f'stroke="{WARM_WHITE}" stroke-width="{3.2*sc:.1f}" opacity="{0.76*op:.2f}"/>'
        # Rear right guard arc (receded depth cue: softer & slimmer)
        f'<path d="M{wR[0]+48*sc:.1f} {wR[1]+22*sc:.1f} Q{wR[0]+62*sc:.1f} {wR[1]-18*sc:.1f} {wR[0]+16*sc:.1f} {wR[1]-46*sc:.1f}" '
        f'stroke="{SAFFRON}" stroke-width="{5.2*sc:.1f}" opacity="{0.60*op:.2f}"/>'
        f'</g>'
    )
    return bg, fg


def _svg_lunge_strike_fx(wR: Tuple[float, float], ground_y: float, cx: float, sc: float, intensity: float, sk: Dict[str, str]) -> Tuple[str, str]:
    """Radial thrust speed lines, crescent motion smear & foreshortened 2.5D foreground power fist."""
    gid = _uid("fls")
    tx, ty = wR
    rays = []
    for i in range(16):
        ang = (2.0 * math.pi * i) / 16.0 + 0.10
        r0 = (145.0 + (i % 3) * 30.0) * sc
        r1 = (365.0 + (i % 2) * 85.0) * sc
        x0, y0 = tx + math.cos(ang) * r0, ty + math.sin(ang) * r0
        x1, y1 = tx + math.cos(ang) * r1, ty + math.sin(ang) * r1
        col = GOLD_BRIGHT if i % 2 == 0 else FLAME_ORANGE
        rays.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{(4.2 + (i % 2) * 2.6)*sc:.1f}" stroke-linecap="round" opacity="{0.60 * intensity:.2f}"/>'
        )
    bg = (
        f'<g class="fx-lunge-rays">{"".join(rays)}'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 2*sc:.1f}" rx="{(250 + 60*intensity)*sc:.1f}" ry="{36*sc:.1f}" '
        f'fill="none" stroke="{SAFFRON}" stroke-width="{4.0*sc:.1f}" opacity="{0.42 * intensity:.2f}"/>'
        f'</g>'
    )

    smear = ""
    if intensity > 0.42:
        smear = _motion_smear_arc(
            pivot_xy=(tx + 24.0 * sc, ty + 16.0 * sc),
            radius=(118.0 + 30.0 * intensity) * sc,
            start_deg=210.0,
            end_deg=335.0,
            thickness=(18.0 + 10.0 * intensity) * sc,
            fill=GOLD_AMBER,
            stroke=EMBER_RED,
        )

    fs = sc * (1.26 + 0.46 * intensity)
    r_ring = (76.0 + 58.0 * intensity) * sc
    fg = (
        f'<defs><radialGradient id="{gid}_boom" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{WARM_WHITE}" stop-opacity="{0.78 * intensity:.2f}"/>'
        f'<stop offset="0.45" stop-color="{GOLD_AMBER}" stop-opacity="{0.48 * intensity:.2f}"/>'
        f'<stop offset="1" stop-color="{FLAME_ORANGE}" stop-opacity="0"/></radialGradient></defs>'
        f'<g class="fx-lunge-punch">'
        f'{smear}'
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_ring * 1.36:.1f}" fill="url(#{gid}_boom)" stroke="none"/>'
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{r_ring * 1.08:.1f}" ry="{r_ring * 0.92:.1f}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{7.2*sc:.1f}" opacity="{0.82*intensity:.2f}"/>'
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{r_ring * 1.32:.1f}" ry="{r_ring * 1.12:.1f}" '
        f'fill="none" stroke="{FLAME_ORANGE}" stroke-width="{4.6*sc:.1f}" stroke-dasharray="{22*sc:.1f} {14*sc:.1f}" opacity="{0.72*intensity:.2f}"/>'
        f'<g transform="translate({tx:.1f} {ty:.1f}) scale({fs:.4f})" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M-36 -30 Q-48 0 -36 34 Q-10 48 26 42 Q48 28 46 -8 Q42 -36 10 -40 Q-18 -42 -36 -30 Z" fill="{sk["mid"]}" stroke-width="6.5"/>'
        f'<path d="M-26 -24 Q0 -34 26 -22" fill="none" stroke="{sk["light"]}" stroke-width="5.8" opacity="0.78"/>'
        f'<path d="M-28 24 Q2 38 30 22" fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity="0.66"/>'
        f'<path d="M-26 -14 Q-16 -26 -6 -14 M-6 -16 Q4 -28 14 -16 M14 -14 Q24 -25 32 -12" fill="none" stroke="{INK}" stroke-width="5.0"/>'
        f'<path d="M-24 6 Q0 -2 28 6" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity="0.78"/>'
        f'<path d="M-32 10 Q-16 32 14 24 Q26 18 22 6 Q6 14 -14 6 Z" fill="{sk["light"]}" stroke="{INK}" stroke-width="5.2"/>'
        f'</g></g>'
    )
    return bg, fg


def _svg_overhead_cleave_fx(wL: Tuple[float, float], wR: Tuple[float, float], sc: float, intensity: float) -> Tuple[str, str]:
    """Two-handed golden great-khadga angled heroically along asymmetric wrists with blazing smear arc."""
    gid = _uid("ocl")
    mx = 0.5 * (wL[0] + wR[0])
    my = 0.5 * (wL[1] + wR[1]) - 18.0 * sc
    s = sc
    # Dynamic angle tracking asymmetric L/R wrist elevation for bold 2.5D diagonal read
    wrist_ang = math.degrees(math.atan2(wR[1] - wL[1], max(12.0, wR[0] - wL[0])))
    sword_rot = _clamp(-16.0 + wrist_ang * 0.65, -34.0, -8.0)

    smear = _motion_smear_arc(
        pivot_xy=(mx, my + 70.0 * s),
        radius=(225.0 + 25.0 * intensity) * s,
        start_deg=-152.0,
        end_deg=-28.0,
        thickness=(18.0 + 8.0 * intensity) * s,
        fill=GOLD_AMBER,
        stroke=FLAME_ORANGE,
    )

    bg = (
        f'<defs><radialGradient id="{gid}_chg" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{WARM_WHITE}" stop-opacity="{0.76 * intensity:.2f}"/>'
        f'<stop offset="0.48" stop-color="{GOLD_AMBER}" stop-opacity="{0.42 * intensity:.2f}"/>'
        f'<stop offset="1" stop-color="{FLAME_ORANGE}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{mx:.1f}" cy="{my - 45*s:.1f}" r="{245*s:.1f}" fill="url(#{gid}_chg)" stroke="none"/>'
        f'{smear}'
        f'<path d="M{mx - 235*s:.1f} {my + 95*s:.1f} Q{mx:.1f} {my - 210*s:.1f} {mx + 235*s:.1f} {my + 95*s:.1f}" '
        f'fill="none" stroke="{GOLD_AMBER}" stroke-width="{8.5*s:.1f}" stroke-linecap="round" opacity="{0.60 * intensity:.2f}"/>'
        f'<path d="M{mx - 195*s:.1f} {my + 75*s:.1f} Q{mx:.1f} {my - 175*s:.1f} {mx + 195*s:.1f} {my + 75*s:.1f}" '
        f'fill="none" stroke="{WARM_WHITE}" stroke-width="{4.5*s:.1f}" stroke-linecap="round" opacity="{0.74 * intensity:.2f}"/>'
    )

    fg = (
        f'<g transform="translate({mx:.1f} {my:.1f}) rotate({sword_rot:.1f}) scale({s:.4f})" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">'
        f'<line x1="-124" y1="0" x2="96" y2="0" stroke="{INK}" stroke-width="24"/>'
        f'<line x1="-124" y1="0" x2="96" y2="0" stroke="{CRIMSON}" stroke-width="14"/>'
        f'<line x1="-102" y1="0" x2="82" y2="0" stroke="{GOLD}" stroke-width="4" stroke-dasharray="10 12"/>'
        f'<circle cx="-132" cy="0" r="16" fill="{GOLD}" stroke-width="6"/>'
        f'<circle cx="-132" cy="0" r="6" fill="{CRIMSON}" stroke="none"/>'
        f'<path d="M92 -52 Q112 0 92 52 Q122 24 128 0 Q122 -24 92 -52 Z" fill="{GOLD}" stroke-width="6.5"/>'
        f'<path d="M114 -24 L310 -36 Q372 -28 402 0 Q372 28 310 36 L114 24 Z" fill="{STEEL_LIGHT}" stroke-width="7"/>'
        f'<path d="M122 -14 L314 -22 Q362 -15 384 0 L122 0 Z" fill="{WARM_WHITE}" opacity="0.68" stroke="none"/>'
        f'<path d="M122 2 L384 0 Q362 15 314 22 L122 14 Z" fill="{STEEL_SHADE}" opacity="0.52" stroke="none"/>'
        f'<line x1="130" y1="0" x2="338" y2="0" stroke="{GOLD}" stroke-width="5.5"/>'
        f'</g>'
    )
    return bg, fg


def _svg_cross_block_fx(wL: Tuple[float, float], wR: Tuple[float, float], sc: float, intensity: float) -> Tuple[str, str]:
    """2.5D Vajra-Kavacha perspective shield planes & directional deflection sparks."""
    gid = _uid("cab")
    cx = 0.5 * (wL[0] + wR[0])
    cy = 0.5 * (wL[1] + wR[1]) + 44.0 * sc
    s = sc

    bg = (
        f'<defs><radialGradient id="{gid}_shd" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{AURA_BLUE}" stop-opacity="{0.28 * intensity:.2f}"/>'
        f'<stop offset="0.62" stop-color="{GOLD_AMBER}" stop-opacity="{0.24 * intensity:.2f}"/>'
        f'<stop offset="1" stop-color="{AURA_INDIGO}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{265*s:.1f}" fill="url(#{gid}_shd)" stroke="none"/>'
    )

    # Outer 2.5D tilted perspective hex shield
    hex_pts = []
    r_hex = (160.0 + 20.0 * intensity) * s
    for i in range(6):
        ang = math.radians(i * 60.0 - 30.0)
        hex_pts.append(f"{cx + math.cos(ang)*r_hex*1.04:.1f},{cy + math.sin(ang)*r_hex*0.92:.1f}")
    hex_str = " ".join(hex_pts)

    # Inner foreground hex ring shifted slightly toward the lead forearm for 2.5D parallax
    in_cx, in_cy = cx - 8.0 * s, cy - 6.0 * s
    sparks = []
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        r0 = (126.0 + (i % 2) * 14.0) * s
        r1 = (196.0 + (i % 3) * 30.0) * s
        sparks.append(
            f'<line x1="{cx + math.cos(ang)*r0:.1f}" y1="{cy + math.sin(ang)*r0:.1f}" '
            f'x2="{cx + math.cos(ang)*r1:.1f}" y2="{cy + math.sin(ang)*r1:.1f}" '
            f'stroke="{GOLD_BRIGHT if i % 2 == 0 else AURA_INDIGO}" stroke-width="{5.2*s:.1f}" '
            f'stroke-linecap="round" opacity="{0.86 * intensity:.2f}"/>'
        )

    fg = (
        f'<g class="fx-cross-block">'
        f'<polygon points="{hex_str}" fill="none" stroke="{AURA_INDIGO}" stroke-width="{7.8*s:.1f}" stroke-linejoin="round" opacity="{0.76 * intensity:.2f}"/>'
        f'<polygon points="{hex_str}" fill="none" stroke="{WARM_WHITE}" stroke-width="{2.8*s:.1f}" stroke-linejoin="round" opacity="{0.84 * intensity:.2f}"/>'
        f'<ellipse cx="{in_cx:.1f}" cy="{in_cy:.1f}" rx="{126*s:.1f}" ry="{114*s:.1f}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{5.8*s:.1f}" stroke-dasharray="{26*s:.1f} {14*s:.1f}" opacity="{0.88 * intensity:.2f}"/>'
        + "".join(sparks) +
        f'</g>'
    )
    return bg, fg


def _svg_low_sweep_fx(wL: Tuple[float, float], foot_l: Tuple[float, float], foot_r: Tuple[float, float], ground_y: float, sc: float, intensity: float) -> Tuple[str, str]:
    """Sweeping low wind crescent smear & layered ground dust swirls from wide stabilizing crouch."""
    s = sc
    bg = (
        f'<g class="fx-sweep-dust" stroke="{DUST_OCHRE}" fill="{DUST_WARM}" stroke-linecap="round">'
        f'<ellipse cx="{foot_l[0] - 54*s:.1f}" cy="{ground_y - 6*s:.1f}" rx="{64*s:.1f}" ry="{22*s:.1f}" opacity="{0.58*intensity:.2f}" stroke-width="{3.5*s:.1f}"/>'
        f'<ellipse cx="{foot_l[0] - 96*s:.1f}" cy="{ground_y - 18*s:.1f}" rx="{38*s:.1f}" ry="{14*s:.1f}" opacity="{0.44*intensity:.2f}" stroke-width="{2.8*s:.1f}"/>'
        f'<ellipse cx="{foot_r[0] + 48*s:.1f}" cy="{ground_y - 6*s:.1f}" rx="{52*s:.1f}" ry="{18*s:.1f}" opacity="{0.52*intensity:.2f}" stroke-width="{3.5*s:.1f}"/>'
        f'</g>'
    )
    sx, sy = wL
    smear = _motion_smear_arc(
        pivot_xy=(sx + 110.0 * s, sy - 65.0 * s),
        radius=(155.0 + 25.0 * intensity) * s,
        start_deg=45.0,
        end_deg=155.0,
        thickness=(16.0 + 8.0 * intensity) * s,
        fill=SAFFRON,
        stroke=EMBER_RED,
    )
    fg = (
        f'<g class="fx-low-sweep" fill="none" stroke-linecap="round">'
        f'{smear}'
        f'<path d="M{sx + 230*s:.1f} {sy + 48*s:.1f} Q{sx + 75*s:.1f} {sy + 94*s:.1f} {sx - 54*s:.1f} {sy - 12*s:.1f}" '
        f'stroke="{SAFFRON}" stroke-width="{13.0*s:.1f}" opacity="{0.64 * intensity:.2f}"/>'
        f'<path d="M{sx + 208*s:.1f} {sy + 42*s:.1f} Q{sx + 70*s:.1f} {sy + 78*s:.1f} {sx - 44*s:.1f} {sy - 8*s:.1f}" '
        f'stroke="{WARM_WHITE}" stroke-width="{5.2*s:.1f}" opacity="{0.84 * intensity:.2f}"/>'
        f'</g>'
    )
    return bg, fg


def _svg_divine_wrath_fx(cx: float, chest_y: float, head_y: float, ground_y: float, sc: float, intensity: float) -> Tuple[str, str]:
    """Raudra power-up flaming prabhamandala aura, rising sacred fire tongues, and ground shockwave rings."""
    gid = _uid("dwr")
    s = sc
    flame_licks = []
    for deg, r_base, h_len, w_ang, col in (
        (-138, 175, 170, 22, EMBER_RED),
        (-112, 185, 215, 24, FLAME_ORANGE),
        (-86,  195, 228, 26, SAFFRON),
        (-58,  185, 205, 24, FLAME_ORANGE),
        (-34,  175, 165, 22, EMBER_RED),
        (-156, 165, 138, 18, SAFFRON),
        (-18,  165, 138, 18, SAFFRON),
    ):
        a0 = math.radians(deg - w_ang * 0.5)
        a1 = math.radians(deg + w_ang * 0.5)
        am = math.radians(deg)
        oy = chest_y - 35.0 * s
        x0, y0 = cx + math.cos(a0) * r_base * s, oy + math.sin(a0) * r_base * s
        x1, y1 = cx + math.cos(a1) * r_base * s, oy + math.sin(a1) * r_base * s
        xt = cx + math.cos(am) * (r_base + h_len * (0.72 + 0.36 * intensity)) * s
        yt = oy + math.sin(am) * (r_base + h_len * (0.72 + 0.36 * intensity)) * s
        flame_licks.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{cx + math.cos(am - 0.14)*(r_base + h_len*0.55)*s:.1f} '
            f'{oy + math.sin(am - 0.14)*(r_base + h_len*0.55)*s:.1f} {xt:.1f} {yt:.1f} '
            f'Q{cx + math.cos(am + 0.14)*(r_base + h_len*0.55)*s:.1f} '
            f'{oy + math.sin(am + 0.14)*(r_base + h_len*0.55)*s:.1f} {x1:.1f} {y1:.1f} Z" '
            f'fill="{col}" opacity="{0.44 * intensity:.2f}" stroke="none"/>'
        )
    bg = (
        f'<defs><radialGradient id="{gid}_wrath" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{GOLD_AMBER}" stop-opacity="{0.62 * intensity:.2f}"/>'
        f'<stop offset="0.52" stop-color="{FLAME_ORANGE}" stop-opacity="{0.34 * intensity:.2f}"/>'
        f'<stop offset="1" stop-color="{CRIMSON}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{chest_y - 35*s:.1f}" r="{445*s:.1f}" fill="url(#{gid}_wrath)" stroke="none"/>'
        + "".join(flame_licks) +
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 2*s:.1f}" rx="{(295 + 35*intensity)*s:.1f}" ry="{48*s:.1f}" '
        f'fill="none" stroke="{EMBER_RED}" stroke-width="{6.5*s:.1f}" opacity="{0.68 * intensity:.2f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y + 2*s:.1f}" rx="{(220 + 25*intensity)*s:.1f}" ry="{34*s:.1f}" '
        f'fill="none" stroke="{GOLD_AMBER}" stroke-width="{4.5*s:.1f}" opacity="{0.76 * intensity:.2f}"/>'
    )

    embers = []
    for k in range(10):
        ex = cx + ((k - 4.5) * 68.0) * s
        ey = chest_y + (120.0 - k * 34.0) * s
        er = (5.5 + (k % 3) * 2.4) * s
        embers.append(
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{GOLD_LIGHT if k % 2 == 0 else FLAME_ORANGE}" '
            f'opacity="{0.82 * intensity:.2f}" stroke="none"/>'
        )
    fg = (
        f'<g class="fx-wrath-embers">' + "".join(embers) +
        f'<path d="M{cx - 92*s:.1f} {head_y - 42*s:.1f} Q{cx - 132*s:.1f} {head_y - 82*s:.1f} {cx - 106*s:.1f} {head_y - 122*s:.1f}" '
        f'fill="none" stroke="{FLAME_ORANGE}" stroke-width="{6.5*s:.1f}" stroke-linecap="round" opacity="{0.82 * intensity:.2f}"/>'
        f'<path d="M{cx + 92*s:.1f} {head_y - 42*s:.1f} Q{cx + 132*s:.1f} {head_y - 82*s:.1f} {cx + 106*s:.1f} {head_y - 122*s:.1f}" '
        f'fill="none" stroke="{FLAME_ORANGE}" stroke-width="{6.5*s:.1f}" stroke-linecap="round" opacity="{0.82 * intensity:.2f}"/>'
        f'</g>'
    )
    return bg, fg


def _svg_archer_front_fx(
    wL: Tuple[float, float],
    wR: Tuple[float, float],
    sc: float,
    intensity: float,
    released: bool = False,
    recoil: float = 0.0,
) -> Tuple[str, str]:
    """Front-angled ornate Indian Dhanush bow, taut V-string, and foreshortened down-barrel arrow."""
    gid = _uid("arc")
    bx, by = wL
    dx_h, dy_h = wR
    s = sc

    # Dynamic bow flex under draw tension
    flex = (1.0 - 0.14 * intensity) if not released else (1.0 + 0.06 * recoil)
    top_tip = (bx - 76.0 * flex * s, by - 225.0 * flex * s)
    bot_tip = (bx + 54.0 * flex * s, by + 228.0 * flex * s)
    ctrl_top = (bx - 124.0 * s, by - 108.0 * s)
    ctrl_bot = (bx - 42.0 * s, by + 118.0 * s)
    bow_d = (
        f"M{top_tip[0]:.1f} {top_tip[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bx:.1f} {by:.1f} "
        f"Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {bot_tip[0]:.1f} {bot_tip[1]:.1f}"
    )

    bg = ""
    parts = [
        f'<defs><radialGradient id="{gid}_tip" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{WARM_WHITE}" stop-opacity="0.95"/>'
        f'<stop offset="0.45" stop-color="{GOLD_AMBER}" stop-opacity="0.62"/>'
        f'<stop offset="1" stop-color="{FLAME_ORANGE}" stop-opacity="0"/></radialGradient></defs>',
        '<g class="fx-archer-front" stroke-linecap="round" stroke-linejoin="round">',
    ]

    if not released:
        parts.append(
            f'<path d="M{top_tip[0]:.1f} {top_tip[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{bot_tip[0]:.1f} {bot_tip[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{5.4*s:.1f}"/>'
            f'<path d="M{top_tip[0]:.1f} {top_tip[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{bot_tip[0]:.1f} {bot_tip[1]:.1f}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6*s:.1f}"/>'
        )
    else:
        vib = 18.0 * (1.0 - 0.5 * recoil)
        mx = 0.5 * (top_tip[0] + bot_tip[0]) + vib * s
        my = 0.5 * (top_tip[1] + bot_tip[1])
        parts.append(
            f'<path d="M{top_tip[0]:.1f} {top_tip[1]:.1f} Q{mx:.1f} {my:.1f} {bot_tip[0]:.1f} {bot_tip[1]:.1f}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{3.4*s:.1f}"/>'
            f'<path d="M{top_tip[0]:.1f} {top_tip[1]:.1f} Q{mx - 24*s:.1f} {my:.1f} {bot_tip[0]:.1f} {bot_tip[1]:.1f}" '
            f'fill="none" stroke="{GOLD_AMBER}" stroke-width="{1.8*s:.1f}" opacity="0.55"/>'
        )

    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK}" stroke-width="{22.0*s:.1f}"/>'
        f'<path d="{bow_d}" fill="none" stroke="{KUMKUM}" stroke-width="{14.0*s:.1f}"/>'
        f'<path d="{bow_d}" fill="none" stroke="{GOLD}" stroke-width="{6.5*s:.1f}"/>'
        f'<circle cx="{top_tip[0]:.1f}" cy="{top_tip[1]:.1f}" r="{8.5*s:.1f}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{3.2*s:.1f}"/>'
        f'<circle cx="{bot_tip[0]:.1f}" cy="{bot_tip[1]:.1f}" r="{8.5*s:.1f}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{3.2*s:.1f}"/>'
        f'<rect x="{bx - 9*s:.1f}" y="{by - 20*s:.1f}" width="{18*s:.1f}" height="{40*s:.1f}" rx="{5*s:.1f}" '
        f'transform="rotate(-14 {bx:.1f} {by:.1f})" fill="{GOLD}" stroke="{INK}" stroke-width="{4.0*s:.1f}"/>'
    )

    tip_x = bx + (bx - dx_h) * 0.44
    tip_y = by + (by - dy_h) * 0.44
    tip_sc = 1.0 + 0.24 * intensity
    if not released:
        parts.append(
            f'<line x1="{dx_h:.1f}" y1="{dy_h:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" stroke="{INK}" stroke-width="{9.0*s:.1f}"/>'
            f'<line x1="{dx_h:.1f}" y1="{dy_h:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" stroke="{GOLD_BRIGHT}" stroke-width="{4.8*s:.1f}"/>'
            f'<path d="M{dx_h - 14*s:.1f} {dy_h - 14*s:.1f} L{dx_h + 10*s:.1f} {dy_h:.1f} L{dx_h - 12*s:.1f} {dy_h + 15*s:.1f} Z" '
            f'fill="{CRIMSON}" stroke="{INK}" stroke-width="{2.6*s:.1f}"/>'
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(44.0 + 20.0*intensity)*s:.1f}" fill="url(#{gid}_tip)" stroke="none"/>'
            f'<polygon points="{tip_x:.1f},{tip_y - 24*tip_sc*s:.1f} {tip_x + 22*tip_sc*s:.1f},{tip_y + 12*tip_sc*s:.1f} '
            f'{tip_x:.1f},{tip_y + 6*tip_sc*s:.1f} {tip_x - 22*tip_sc*s:.1f},{tip_y + 12*tip_sc*s:.1f}" '
            f'fill="{WARM_WHITE}" stroke="{INK}" stroke-width="{4.2*s:.1f}"/>'
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{6.8*tip_sc*s:.1f}" fill="{GOLD_AMBER}" stroke="none"/>'
        )
    else:
        parts.append(
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(78.0 + 24.0*recoil)*s:.1f}" fill="url(#{gid}_tip)" stroke="none"/>'
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(36.0 + 18.0*recoil)*s:.1f}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{5.5*s:.1f}"/>'
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(58.0 + 26.0*recoil)*s:.1f}" fill="none" stroke="{FLAME_ORANGE}" stroke-width="{3.2*s:.1f}" stroke-dasharray="{16*s:.1f} {10*s:.1f}" opacity="0.72"/>'
        )
    parts.append("</g>")
    return bg, "".join(parts)


def _svg_victory_salute_fx(cx: float, wR: Tuple[float, float], sc: float, intensity: float) -> Tuple[str, str]:
    """Triumphant golden sunburst rays, rising flourish smear & floating victory sparkles."""
    gid = _uid("vic")
    s = sc
    rx, ry = wR[0], wR[1] - 40.0 * s
    rays = []
    for i in range(12):
        ang = (2.0 * math.pi * i) / 12.0
        r0 = 65.0 * s
        r1 = (240.0 + (i % 2) * 85.0) * s
        rays.append(
            f'<line x1="{rx + math.cos(ang)*r0:.1f}" y1="{ry + math.sin(ang)*r0:.1f}" '
            f'x2="{rx + math.cos(ang)*r1:.1f}" y2="{ry + math.sin(ang)*r1:.1f}" '
            f'stroke="{GOLD_BRIGHT if i % 2 == 0 else GOLD_AMBER}" stroke-width="{(5.0 + (i % 2)*2.0)*s:.1f}" '
            f'stroke-linecap="round" opacity="{0.54 * intensity:.2f}"/>'
        )
    smear = _motion_smear_arc(
        pivot_xy=(cx + 40.0 * s, ry + 160.0 * s),
        radius=(185.0 + 20.0 * intensity) * s,
        start_deg=-15.0,
        end_deg=-92.0,
        thickness=(14.0 + 6.0 * intensity) * s,
        fill=GOLD_AMBER,
        stroke=SAFFRON,
    )
    bg = (
        f'<defs><radialGradient id="{gid}_sun" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{WARM_WHITE}" stop-opacity="{0.74 * intensity:.2f}"/>'
        f'<stop offset="0.48" stop-color="{GOLD_AMBER}" stop-opacity="{0.38 * intensity:.2f}"/>'
        f'<stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{295*s:.1f}" fill="url(#{gid}_sun)" stroke="none"/>'
        f'{smear}'
        f'<g class="fx-victory-rays">{"".join(rays)}</g>'
    )
    stars = []
    for ox, oy, sr in ((-145, -70, 14), (115, -105, 16), (-180, 120, 11), (150, 75, 12)):
        sx_p = cx + ox * s
        sy_p = ry + oy * s
        r_s = sr * s
        stars.append(
            f'<path d="M{sx_p:.1f} {sy_p - r_s:.1f} Q{sx_p:.1f} {sy_p:.1f} {sx_p + r_s:.1f} {sy_p:.1f} '
            f'Q{sx_p:.1f} {sy_p:.1f} {sx_p:.1f} {sy_p + r_s:.1f} Q{sx_p:.1f} {sy_p:.1f} {sx_p - r_s:.1f} {sy_p:.1f} '
            f'Q{sx_p:.1f} {sy_p:.1f} {sx_p:.1f} {sy_p - r_s:.1f} Z" '
            f'fill="{WARM_WHITE}" stroke="{GOLD}" stroke-width="{2.0*s:.1f}" opacity="{0.88 * intensity:.2f}"/>'
        )
    return bg, f'<g class="fx-victory-stars">{"".join(stars)}</g>'


# ---------------------------------------------------------------------------
# Frame Renderer & 2x4 Contact Sheet Helper
# ---------------------------------------------------------------------------

def _default_warrior_kwargs() -> Dict[str, Any]:
    """Sensible heroic Indian mythic warrior defaults when caller omits figure_kwargs."""
    return {
        "gender": "male",
        "skin": "tan",
        "hair": "warrior_topknot",
        "hair_color": "black",
        "lower": "dhoti",
        "lower_color": "#c0392b",
        "upper": "bare",
        "jewelry": ("earrings", "armlets", "bangles", "anklets"),
        "armlet": "gold",
        "trim": GOLD,
        "muscle": 0.45,
        "face": "chiseled",
    }


def _build_pose_elements(
    pose_name: str,
    phase: float,
    figure_kwargs: Optional[Dict[str, Any]],
    cx: float,
    ground_y: float,
    sc: float,
    include_fx: bool,
    uid_prefix: str = "hero",
) -> Tuple[str, str, str]:
    """Build (bg_fx, figure_svg, fg_fx) placed cleanly with planted feet locked to `ground_y`."""
    spec = _resolve_pose(pose_name)
    state = spec["builder"](_clamp01(phase))
    pose_kw = dict(state["figure_params"])

    merged = _default_warrior_kwargs()
    merged.update(pose_kw)
    if figure_kwargs:
        merged.update(figure_kwargs)
    merged["view"] = "front"

    fig = Figure(_uid(uid_prefix), **merged)

    gm = _figure_ground_metrics(merged.get("legs") or {})
    head_to_sole = (gm["max_ay"] + DESIGN_SOLE_OFFSET_Y) - DESIGN_HEAD_Y
    py = ground_y - head_to_sole * sc
    fig.place(cx, py, sc)

    sx_sq = float(state.get("squash_x", 1.0))
    sy_sq = float(state.get("squash_y", 1.0))
    tilt_deg = float(merged.get("tilt", 0.0))

    raw_fig_svg = fig.svg()
    if abs(sx_sq - 1.0) > 1e-3 or abs(sy_sq - 1.0) > 1e-3:
        fig_svg = (
            f'<g transform="translate({cx:.1f} {ground_y:.1f}) scale({sx_sq:.4f} {sy_sq:.4f}) '
            f'translate({-cx:.1f} {-ground_y:.1f})">{raw_fig_svg}</g>'
        )
    else:
        fig_svg = raw_fig_svg

    fx_extra = state.get("fx_extra") or {}
    weight_bias = float(fx_extra.get("weight_bias", 0.0))
    foot_l_c = _design_to_canvas(gm["foot_L"], cx, py, sc, ground_y, tilt_deg=0.0, sx=sx_sq, sy=sy_sq, upper_body=False)
    foot_r_c = _design_to_canvas(gm["foot_R"], cx, py, sc, ground_y, tilt_deg=0.0, sx=sx_sq, sy=sy_sq, upper_body=False)
    ground_shadow = _svg_ground_shadow(foot_l_c, foot_r_c, ground_y, sc, weight_bias=weight_bias)

    if not include_fx:
        return ground_shadow, fig_svg, ""

    sw_eff = fig.sw - 8.0 if fig.sw != 148.0 else 140.0
    arms_list = merged.get("arms") or []
    arm_l = next((a for a in arms_list if a.sd < 0), None)
    arm_r = next((a for a in arms_list if a.sd > 0), None)
    wL_d = arm_l.joints(sw_eff)[2] if arm_l else (400.0, 1150.0)
    wR_d = arm_r.joints(sw_eff)[2] if arm_r else (680.0, 1150.0)

    wL_c = _design_to_canvas(wL_d, cx, py, sc, ground_y, tilt_deg=tilt_deg, sx=sx_sq, sy=sy_sq, upper_body=True)
    wR_c = _design_to_canvas(wR_d, cx, py, sc, ground_y, tilt_deg=tilt_deg, sx=sx_sq, sy=sy_sq, upper_body=True)
    chest_c = _design_to_canvas((DESIGN_HEAD_X, 1085.0), cx, py, sc, ground_y, tilt_deg=tilt_deg, sx=sx_sq, sy=sy_sq, upper_body=True)
    head_c = _design_to_canvas((DESIGN_HEAD_X, DESIGN_HEAD_Y), cx, py, sc, ground_y, tilt_deg=tilt_deg, sx=sx_sq, sy=sy_sq, upper_body=True)

    fx_kind = state.get("fx_kind", "")
    fx_int = float(state.get("fx_intensity", 0.8))
    fx_bg, fx_fg = "", ""
    if fx_kind == "heroic_guard":
        fx_bg, fx_fg = _svg_heroic_guard_fx(cx, chest_c[1], ground_y, wL_c, wR_c, sc, fx_int)
    elif fx_kind == "forward_lunge_strike":
        fx_bg, fx_fg = _svg_lunge_strike_fx(wR_c, ground_y, cx, sc, fx_int, fig.sk)
    elif fx_kind == "overhead_cleave_ready":
        fx_bg, fx_fg = _svg_overhead_cleave_fx(wL_c, wR_c, sc, fx_int)
    elif fx_kind == "cross_arm_block":
        fx_bg, fx_fg = _svg_cross_block_fx(wL_c, wR_c, sc, fx_int)
    elif fx_kind == "low_sweep_crouch":
        fx_bg, fx_fg = _svg_low_sweep_fx(wL_c, foot_l_c, foot_r_c, ground_y, sc, fx_int)
    elif fx_kind == "divine_wrath_roar":
        fx_bg, fx_fg = _svg_divine_wrath_fx(cx, chest_c[1], head_c[1], ground_y, sc, fx_int)
    elif fx_kind == "archer_front_aim":
        released = bool(fx_extra.get("released", False))
        recoil = float(fx_extra.get("recoil", 0.0))
        fx_bg, fx_fg = _svg_archer_front_fx(wL_c, wR_c, sc, fx_int, released=released, recoil=recoil)
    elif fx_kind == "victory_salute":
        fx_bg, fx_fg = _svg_victory_salute_fx(cx, wR_c, sc, fx_int)

    return fx_bg + ground_shadow, fig_svg, fx_fg


def front_pose_frame(
    pose_name: str,
    phase: float = 0.5,
    figure_kwargs: Optional[Dict[str, Any]] = None,
    w: int = 1080,
    h: int = 1680,
    bg: str = PARCHMENT,
    include_fx: bool = True,
) -> str:
    """Render a complete, valid warm-crayon SVG frame for one of the 8 front-view combat poses."""
    phase = _safe_phase(phase, default=0.5)
    try:
        fw = float(w)
        w = max(160, int(round(fw))) if math.isfinite(fw) else 1080
    except (TypeError, ValueError):
        w = 1080
    try:
        fh = float(h)
        h = max(160, int(round(fh))) if math.isfinite(fh) else 1680
    except (TypeError, ValueError):
        h = 1680
    _resolve_pose(pose_name)
    cx = w * 0.5
    ground_y = h * 0.89
    sc = min(w / 1080.0, h / 1680.0) * 0.84

    if isinstance(bg, str) and bg.lstrip().startswith("<"):
        bg_layer = bg
    else:
        bg_col = bg if bg else PARCHMENT
        gid = _uid("bg")
        bg_layer = (
            f'<defs><radialGradient id="{gid}_v" cx="50%" cy="46%" r="62%">'
            f'<stop offset="0" stop-color="{IVORY}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{bg_col}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="{bg_col}"/>'
            f'<rect width="{w}" height="{h}" fill="url(#{gid}_v)"/>'
            f'<line x1="{w*0.10:.1f}" y1="{ground_y + 4*sc:.1f}" x2="{w*0.90:.1f}" y2="{ground_y + 4*sc:.1f}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="{3.0*sc:.1f}" stroke-linecap="round" opacity="0.55"/>'
        )

    bg_fx, fig_svg, fg_fx = _build_pose_elements(
        pose_name=pose_name,
        phase=phase,
        figure_kwargs=figure_kwargs,
        cx=cx,
        ground_y=ground_y,
        sc=sc,
        include_fx=include_fx,
        uid_prefix=f"fp_{pose_name[:4]}",
    )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>{ch.DEFS}</defs>'
        f'{bg_layer}{bg_fx}{fig_svg}{fg_fx}'
        f'<rect width="{w}" height="{h}" filter="url(#paper)" opacity="0.22" style="mix-blend-mode:multiply"/>'
        f'</svg>'
    )
    return ch._dedupe_svg_defs(svg)


def render_pose_sheet(
    phase: float = 0.5,
    figure_kwargs: Optional[Dict[str, Any]] = None,
    include_fx: bool = True,
    cols: int = 4,
    cell_w: int = 540,
    cell_h: int = 840,
    bg: str = PARCHMENT,
    out_svg: Optional[str] = None,
    out_png: Optional[str] = None,
) -> str:
    """Render all 8 front-view combat stances side-by-side in a clean 2x4 contact sheet SVG.

    Optionally writes `out_svg` and/or renders `out_png` via `cairosvg`.
    Returns the complete contact sheet SVG string.
    """
    pose_names = list(FRONT_POSES.keys())
    cols = max(1, int(cols))
    rows = (len(pose_names) + cols - 1) // cols
    pad = 28
    header_h = 92
    total_w = cols * cell_w + (cols + 1) * pad
    total_h = header_h + rows * cell_h + (rows + 1) * pad

    cards: List[str] = []
    for idx, pname in enumerate(pose_names):
        spec = FRONT_POSES[pname]
        r, c = divmod(idx, cols)
        x0 = pad + c * (cell_w + pad)
        y0 = header_h + pad + r * (cell_h + pad)
        clip_id = _uid(f"clip_{idx}")

        cx = x0 + cell_w * 0.5
        ground_y = y0 + cell_h * 0.855
        sc = min(cell_w / 1080.0, cell_h / 1680.0) * 0.79

        bg_fx, fig_svg, fg_fx = _build_pose_elements(
            pose_name=pname,
            phase=phase,
            figure_kwargs=figure_kwargs,
            cx=cx,
            ground_y=ground_y,
            sc=sc,
            include_fx=include_fx,
            uid_prefix=f"sh{idx}",
        )

        card_bg = (
            f'<rect x="{x0}" y="{y0}" width="{cell_w}" height="{cell_h}" rx="18" '
            f'fill="{PARCHMENT_CARD}" stroke="{PARCHMENT_EDGE}" stroke-width="3.5"/>'
            f'<line x1="{x0 + 44}" y1="{ground_y + 3*sc:.1f}" x2="{x0 + cell_w - 44}" y2="{ground_y + 3*sc:.1f}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="2.2" opacity="0.65"/>'
        )
        banner = (
            f'<rect x="{x0 + 16}" y="{y0 + cell_h - 84}" width="{cell_w - 32}" height="68" rx="12" '
            f'fill="{IVORY}" stroke="{PARCHMENT_EDGE}" stroke-width="2.2" opacity="0.95"/>'
            f'<text x="{cx:.1f}" y="{y0 + cell_h - 52}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="22" font-weight="700" text-anchor="middle" fill="{INK}">'
            f'{idx + 1}. {spec["label"]}</text>'
            f'<text x="{cx:.1f}" y="{y0 + cell_h - 26}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="15" font-weight="600" text-anchor="middle" fill="{SHADOW_SOFT}">'
            f'{pname}  ({spec["sanskrit"]})</text>'
        )
        cards.append(
            f'<defs><clipPath id="{clip_id}"><rect x="{x0 + 2}" y="{y0 + 2}" width="{cell_w - 4}" height="{cell_h - 4}" rx="16"/></clipPath></defs>'
            f'{card_bg}'
            f'<g clip-path="url(#{clip_id})">{bg_fx}{fig_svg}{fg_fx}</g>'
            f'{banner}'
        )

    title_bar = (
        f'<text x="{total_w * 0.5:.1f}" y="46" font-family="DejaVu Sans, sans-serif" '
        f'font-size="34" font-weight="700" text-anchor="middle" fill="{INK}">'
        f'Front-View Combat Stances &amp; Pose Engine (8 Stances, phase={_clamp01(phase):.2f})</text>'
        f'<text x="{total_w * 0.5:.1f}" y="76" font-family="DejaVu Sans, sans-serif" '
        f'font-size="17" font-weight="600" text-anchor="middle" fill="{SHADOW_SOFT}">'
        f'front_pose_engine.py  |  3-Act Kinematic Dynamics, Foreshortening &amp; Warm Crayon FX</text>'
    )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">'
        f'<defs>{ch.DEFS}</defs>'
        f'<rect width="{total_w}" height="{total_h}" fill="{bg}"/>'
        f'{title_bar}'
        f'{"".join(cards)}'
        f'</svg>'
    )
    svg = ch._dedupe_svg_defs(svg)

    if out_svg:
        os.makedirs(os.path.dirname(os.path.abspath(out_svg)), exist_ok=True)
        with open(out_svg, "w", encoding="utf-8") as fh:
            fh.write(svg)

    if out_png:
        import cairosvg  # lazy import so pure-SVG callers don't require cairosvg at import time

        os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=out_png)

    return svg


__all__ = [
    "FRONT_POSES",
    "front_pose_params",
    "front_pose_frame",
    "render_pose_sheet",
    "canon_pose_overrides",
    "apply_front_pose_to_arms",
    "pose_canon_figure",
]
