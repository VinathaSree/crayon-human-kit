#!/usr/bin/env python3
"""
creature_vehicle_rig.py — Kit v112.0.0 Theatrical Sakuga Polish & Physics-Lock Animal, Mount & Vehicle Rig Engine
Kit v112.0.0 Upgrades:
  - Split Back/Front depth layering (layer='full'|'back'|'front') for chariot, chariot_sunken, and palace_pillar_shatter
    plus 'floorboard' socket (-92.0, +6.0) for true rider occlusion inside the ratha.
  - Anatomical equine 2-segment legs (_equine_limb_angles with strictly negative hind hock, fill-first tapered Bezier
    silhouettes with outer-only contour strokes, sloped trapezoidal hooves) & periodic modulo far-leg phasing (zero freeze).
  - Physics-locked no-slip chariot wheel (theta_wheel = delta_x / R_wheel * 180 / pi) & decoupled 4-beat gallop suspension.
Joint-controllable, pose-to-pose real-vector puppet rigs for mythological animals & vehicles:
  - GarudaEagleRig (garuda: 2-segment folding crimson-gold wings, Vaishnava crown, aquiline head, animated talons, fanned tail)
  - WarElephantRig (elephant: 2-segment articulated legs, flapping ear, royal howdah, nettipattam regalia, wrinkled trunk)
  - AiravataRig (airavata: Indra's sacred four-tusked ivory celestial elephant with 3-tier mukuta & lotus howdah)
  - WarHorseChariotRig (chariot: crimson-gold ratha, 12-spoke brass wheel, waving dhwaja banner, 2-segment galloping steed)
  - SunkenChariotRig (chariot_sunken: Karna Parva mud crater, splintered jammed wheel, tilted ratha, 2-segment rearing steed)
  - NandiBullRig (nandi: Shiva's sacred white bull with 2-segment legs, crescent horns, tripundra, hump, ghanta-mala bell garland)
  - SimhaLionRig (lion: Devi's golden lion with fluttering sculpted mane, 2-segment muscular legs & paws, crimson-gold caparison)
  - VrindavanCowRig (cow: gentle Gau Mata with 2-segment legs, dappled coat, marigold garland, tilak, gilded horn caps)
  - PalacePillarShatterRig (palace_pillar_shatter: carved sandstone pillar cracking & exploding in cosmic fire)
  - ShivaPinakaBowRig (shiva_pinaka_bow: celestial iron-and-gold bow resting, bending, and snapping in two)

Kit v111.0.0 Organic Biomechanics Overhaul:
  - Smooth C^1 Fritsch-Carlson / cubic Hermite spline evaluation across interior knots for all organic tracks
    (preserving crisp piecewise easing on mechanical/destructible tracks).
  - Per-channel phase-lag cascade (body_dy 0.00 -> body_pitch +0.02 -> neck +0.05 -> head +0.09 -> tail +0.11).
  - Analytical leg & wing velocities + true contralateral far-leg phasing (eliminating rocking-horse lockstep).
  - Nested 2-segment articulated limbs (upper -> joint cap -> lower/cannon -> hinged hoof/paw) and 2-segment folding Garuda wings.
  - Living secondary animation on ears, tail wave, mane flutter, dhwaja banner wave, and elephant apex tremor/breathing.

All rigs strictly honor warm-crayon palette harmony (0 pure black, 0 pure white, 0 neon RGB),
feature rich SVG gradient shading, >= 55 vector primitives, expressive anatomy, and expose
both direct joint angles, pose-to-pose keyframe tracks, and physical prop sockets (wheel_rim, reins, saddle).
"""
from __future__ import annotations

import io
import math
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cairosvg
import numpy as np
from PIL import Image

from sprite_rig_engine import eval_easing

INK = "#2a1d14"
INK_SOFT = "#3d2b1f"
HIGHLIGHT = "#f7eedc"


@dataclass(frozen=True)
class CreatureKeyframe:
    t: float
    easing: str = "ease_in_out"
    body_dx: float = 0.0
    body_dy: float = 0.0
    body_pitch_deg: float = 0.0
    neck_deg: float = 0.0
    head_deg: float = 0.0
    wing_l_deg: float = 0.0
    wing_r_deg: float = 0.0
    trunk_deg: float = 0.0
    front_leg_deg: float = 0.0
    hind_leg_deg: float = 0.0
    tail_deg: float = 0.0
    wheel_rot_deg: float = 0.0


_TRACK_FIELDS: Tuple[str, ...] = (
    "body_dx", "body_dy", "body_pitch_deg", "neck_deg", "head_deg",
    "wing_l_deg", "wing_r_deg", "trunk_deg", "front_leg_deg",
    "hind_leg_deg", "tail_deg", "wheel_rot_deg",
)

# Mechanical / destructible tracks retain crisp piecewise easing tension (no organic phase-lag cascade).
_MECHANICAL_TRACKS = frozenset({
    "pillar_intact",
    "pillar_crack_and_explode",
    "pinaka_resting",
    "pinaka_lift_and_snap",
    "pinaka_lift_bend",
    "pinaka_snap_climax",
})

# High-speed gallop/pounce tracks use periodic modulo lead-lag contralateral phasing
# (eliminating clamp freeze on frames 0..12); walk/march/stance tracks use (u + 0.50) % 1.0.
_GALLOP_LEAD_LAG_TRACKS = frozenset({
    "chariot_charge_impact",
    "lion_pounce",
})

# Physics-locked chariot wheel radius (px) and 4-beat gallop stride count (~2.0 strides/sec over 3.0s)
CHARIOT_WHEEL_RADIUS: float = 55.0
CHARIOT_GALLOP_STRIDES: float = 6.0

# Kit v135.0.0: Flagship 4-Horse Royal Ratha fit inside canonical viewBox="0 0 640 480"
# Local Ratha floorboard (-112, -94) maps cleanly onto creature local (-92.0, +6.0) with zero edge clipping.
_FLAGSHIP_RATHA_SCALE: float = 0.53
_FLAGSHIP_RATHA_OX: float = 112.0 * _FLAGSHIP_RATHA_SCALE - 92.0   # -32.64
_FLAGSHIP_RATHA_OY: float = 6.0 + 94.0 * _FLAGSHIP_RATHA_SCALE     # +55.82

# Per-channel phase-lag cascade: motion wave propagates organically from spine -> neck -> head -> tail.
_PHASE_LAG_MAP: Dict[str, float] = {
    "body_dy": 0.00,
    "body_pitch_deg": 0.02,
    "neck_deg": 0.05,
    "head_deg": 0.09,
    "trunk_deg": 0.10,
    "tail_deg": 0.11,
}


CREATURE_TRACKS: Dict[str, Tuple[CreatureKeyframe, ...]] = {
    "garuda_swoop_strike": (
        CreatureKeyframe(0.00, "ease_in_out", body_dx=-90, body_dy=-45, body_pitch_deg=-14, wing_l_deg=-48, wing_r_deg=-42, neck_deg=8, tail_deg=-10),
        CreatureKeyframe(0.28, "anticipate_back", body_dx=-40, body_dy=-68, body_pitch_deg=-22, wing_l_deg=-68, wing_r_deg=-62, neck_deg=14, tail_deg=-18),
        CreatureKeyframe(0.55, "ease_in_cubic", body_dx=25, body_dy=38, body_pitch_deg=24, wing_l_deg=54, wing_r_deg=48, neck_deg=-18, head_deg=-10, tail_deg=22),
        CreatureKeyframe(0.75, "ease_out_quint", body_dx=75, body_dy=12, body_pitch_deg=-6, wing_l_deg=-35, wing_r_deg=-30, neck_deg=6, tail_deg=-8),
        CreatureKeyframe(1.00, "overshoot_spring", body_dx=110, body_dy=-38, body_pitch_deg=-16, wing_l_deg=-52, wing_r_deg=-46, neck_deg=10, tail_deg=-12),
    ),
    "elephant_rear_trump": (
        CreatureKeyframe(0.00, "ease_in_out", body_dy=8, body_pitch_deg=0, neck_deg=0, trunk_deg=18, front_leg_deg=0, hind_leg_deg=0, tail_deg=4),
        CreatureKeyframe(0.28, "anticipate_back", body_dy=24, body_pitch_deg=8, neck_deg=10, trunk_deg=42, front_leg_deg=-18, hind_leg_deg=14, tail_deg=12),
        CreatureKeyframe(0.56, "ease_out_quint", body_dy=-44, body_pitch_deg=-26, neck_deg=-18, head_deg=-14, trunk_deg=-68, front_leg_deg=-52, hind_leg_deg=24, tail_deg=-20),
        CreatureKeyframe(0.67, "ease_in_out", body_dy=-46, body_pitch_deg=-27, neck_deg=-20, head_deg=-16, trunk_deg=-72, front_leg_deg=-55, hind_leg_deg=25, tail_deg=-22),
        CreatureKeyframe(0.78, "ease_in_out", body_dy=-41, body_pitch_deg=-24, neck_deg=-17, head_deg=-13, trunk_deg=-62, front_leg_deg=-48, hind_leg_deg=23, tail_deg=-17),
        CreatureKeyframe(1.00, "overshoot_spring", body_dy=16, body_pitch_deg=4, neck_deg=4, trunk_deg=24, front_leg_deg=8, hind_leg_deg=-4, tail_deg=6),
    ),
    "chariot_charge_impact": (
        CreatureKeyframe(0.00, "linear", body_dx=-60.0, body_dy=1.0, body_pitch_deg=-1.5, front_leg_deg=-32, hind_leg_deg=28, wheel_rot_deg=0.0),
        CreatureKeyframe(0.35, "ease_in_cubic", body_dx=-4.0, body_dy=-2.0, body_pitch_deg=-2.2, front_leg_deg=38, hind_leg_deg=-34, wheel_rot_deg=58.34),
        CreatureKeyframe(0.62, "ease_out_quint", body_dx=50.0, body_dy=-2.4, body_pitch_deg=-2.8, neck_deg=-12, front_leg_deg=-55, hind_leg_deg=36, wheel_rot_deg=114.59),
        CreatureKeyframe(0.80, "overshoot_spring", body_dx=76.0, body_dy=2.2, body_pitch_deg=2.4, neck_deg=6, front_leg_deg=24, hind_leg_deg=-22, wheel_rot_deg=141.68),
        CreatureKeyframe(1.00, "ease_in_out", body_dx=100.0, body_dy=0.0, body_pitch_deg=-1.0, front_leg_deg=-26, hind_leg_deg=24, wheel_rot_deg=166.68),
    ),
    "pillar_intact": (
        CreatureKeyframe(0.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(0.50, body_dy=0.0, body_pitch_deg=0.2, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(1.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
    ),
    "pinaka_resting": (
        CreatureKeyframe(0.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(0.50, body_dy=-2.0, body_pitch_deg=0.3, neck_deg=5.0, front_leg_deg=0.0, wheel_rot_deg=15.0),
        CreatureKeyframe(1.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=30.0),
    ),
    "pinaka_lift_and_snap": (
        CreatureKeyframe(0.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=10.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(0.35, body_dy=-48.0, body_pitch_deg=-8.0, neck_deg=65.0, front_leg_deg=0.0, wheel_rot_deg=35.0),
        CreatureKeyframe(0.62, body_dy=-68.0, body_pitch_deg=-12.0, neck_deg=100.0, front_leg_deg=15.0, wheel_rot_deg=70.0),
        CreatureKeyframe(0.76, body_dy=-62.0, body_pitch_deg=4.0, neck_deg=100.0, front_leg_deg=85.0, wheel_rot_deg=110.0),
        CreatureKeyframe(1.00, body_dy=-54.0, body_pitch_deg=0.0, neck_deg=100.0, front_leg_deg=100.0, wheel_rot_deg=140.0),
    ),
    "pinaka_lift_bend": (
        CreatureKeyframe(0.00, "ease_in_out", body_dy=0.0, body_pitch_deg=0.0, neck_deg=8.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(0.32, "ease_in_cubic", body_dy=-46.0, body_pitch_deg=-7.0, neck_deg=48.0, front_leg_deg=0.0, wheel_rot_deg=30.0),
        CreatureKeyframe(0.68, "ease_out_quint", body_dy=-68.0, body_pitch_deg=-12.0, neck_deg=96.0, front_leg_deg=0.0, wheel_rot_deg=65.0),
        CreatureKeyframe(1.00, "ease_in_out", body_dy=-66.0, body_pitch_deg=-10.0, neck_deg=100.0, front_leg_deg=0.0, wheel_rot_deg=80.0),
    ),
    "pinaka_snap_climax": (
        CreatureKeyframe(0.00, "ease_in_out", body_dy=-66.0, body_pitch_deg=-10.0, neck_deg=100.0, front_leg_deg=8.0, wheel_rot_deg=70.0),
        CreatureKeyframe(0.28, "anticipate_back", body_dy=-70.0, body_pitch_deg=-13.0, neck_deg=100.0, front_leg_deg=20.0, wheel_rot_deg=85.0),
        CreatureKeyframe(0.55, "ease_out_quint", body_dy=-62.0, body_pitch_deg=6.0, neck_deg=100.0, front_leg_deg=88.0, wheel_rot_deg=115.0),
        CreatureKeyframe(0.80, "overshoot_spring", body_dy=-56.0, body_pitch_deg=-2.0, neck_deg=100.0, front_leg_deg=100.0, wheel_rot_deg=135.0),
        CreatureKeyframe(1.00, "ease_in_out", body_dy=-54.0, body_pitch_deg=0.0, neck_deg=100.0, front_leg_deg=100.0, wheel_rot_deg=145.0),
    ),
    "pillar_crack_and_explode": (
        CreatureKeyframe(0.00, body_dy=0.0, body_pitch_deg=0.0, neck_deg=0.0, front_leg_deg=0.0, wheel_rot_deg=0.0),
        CreatureKeyframe(0.28, body_dy=-2.0, body_pitch_deg=1.5, neck_deg=25.0, front_leg_deg=10.0, wheel_rot_deg=18.0),
        CreatureKeyframe(0.55, body_dy=-4.0, body_pitch_deg=-2.5, neck_deg=65.0, front_leg_deg=35.0, wheel_rot_deg=55.0),
        CreatureKeyframe(0.78, body_dy=-8.0, body_pitch_deg=3.0, neck_deg=95.0, front_leg_deg=82.0, wheel_rot_deg=100.0),
        CreatureKeyframe(1.00, body_dy=-6.0, body_pitch_deg=-1.0, neck_deg=100.0, front_leg_deg=100.0, wheel_rot_deg=120.0),
    ),
    "chariot_wheel_sink": (
        CreatureKeyframe(0.00, "ease_in_out", body_dx=-22, body_dy=0, body_pitch_deg=0, neck_deg=-6, head_deg=0, front_leg_deg=-10, hind_leg_deg=12, tail_deg=-8, wheel_rot_deg=0),
        CreatureKeyframe(0.28, "ease_in_cubic", body_dx=-8, body_dy=10, body_pitch_deg=5, neck_deg=-14, head_deg=-6, front_leg_deg=-28, hind_leg_deg=22, tail_deg=10, wheel_rot_deg=24),
        CreatureKeyframe(0.50, "anticipate_back", body_dx=2, body_dy=17, body_pitch_deg=9, neck_deg=-22, head_deg=-10, front_leg_deg=-38, hind_leg_deg=28, tail_deg=18, wheel_rot_deg=15),
        CreatureKeyframe(0.76, "overshoot_spring", body_dx=16, body_dy=31, body_pitch_deg=16, neck_deg=-28, head_deg=-14, front_leg_deg=-52, hind_leg_deg=36, tail_deg=24, wheel_rot_deg=22),
        CreatureKeyframe(1.00, "ease_in_out", body_dx=24, body_dy=34, body_pitch_deg=18, neck_deg=-26, head_deg=-12, front_leg_deg=-48, hind_leg_deg=32, tail_deg=20, wheel_rot_deg=19),
    ),
    "lion_pounce": (
        CreatureKeyframe(0.00, "ease_in_out", body_dx=-80, body_dy=28, body_pitch_deg=10, neck_deg=8, front_leg_deg=-22, hind_leg_deg=32, tail_deg=24),
        CreatureKeyframe(0.32, "anticipate_back", body_dx=-95, body_dy=42, body_pitch_deg=16, neck_deg=14, front_leg_deg=-34, hind_leg_deg=46, tail_deg=38),
        CreatureKeyframe(0.62, "ease_out_quint", body_dx=35, body_dy=-52, body_pitch_deg=-18, neck_deg=-16, front_leg_deg=54, hind_leg_deg=-48, tail_deg=-26),
        CreatureKeyframe(1.00, "overshoot_spring", body_dx=95, body_dy=18, body_pitch_deg=4, neck_deg=2, front_leg_deg=18, hind_leg_deg=-10, tail_deg=12),
    ),
    "nandi_noble_stance": (
        CreatureKeyframe(0.00, "ease_in_out", body_dx=-20, body_dy=4, body_pitch_deg=2, neck_deg=-4, head_deg=-2, front_leg_deg=-10, hind_leg_deg=10, tail_deg=-12),
        CreatureKeyframe(0.50, "ease_in_out", body_dx=4, body_dy=-12, body_pitch_deg=-6, neck_deg=-20, head_deg=-14, front_leg_deg=-22, hind_leg_deg=14, tail_deg=20),
        CreatureKeyframe(1.00, "ease_in_out", body_dx=22, body_dy=0, body_pitch_deg=-2, neck_deg=-12, head_deg=-6, front_leg_deg=14, hind_leg_deg=-12, tail_deg=8),
    ),
}


# ---------------------------------------------------------------------------
# C^1 Fritsch-Carlson / Cubic Hermite Spline Engine & Biomechanics Helpers
# ---------------------------------------------------------------------------

_SPLINE_CACHE: Dict[str, Tuple[Tuple[float, ...], Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]]]] = {}


def _compute_pchip_tangents(ts: Tuple[float, ...], ys: Tuple[float, ...]) -> Tuple[float, ...]:
    """Compute shape-preserving C^1 Fritsch-Carlson cubic Hermite tangents at every knot."""
    n = len(ts)
    if n < 2:
        return tuple(0.0 for _ in range(n))
    hs = [max(1e-6, ts[i + 1] - ts[i]) for i in range(n - 1)]
    ds = [(ys[i + 1] - ys[i]) / hs[i] for i in range(n - 1)]
    if n == 2:
        return (ds[0], ds[0])

    m = [0.0] * n
    for k in range(1, n - 1):
        if ds[k - 1] * ds[k] > 0.0:
            w1 = 2.0 * hs[k] + hs[k - 1]
            w2 = hs[k] + 2.0 * hs[k - 1]
            m[k] = (w1 + w2) / (w1 / ds[k - 1] + w2 / ds[k])
        else:
            m[k] = 0.0

    # Non-centered 3-point shape-preserving endpoint tangents
    m0 = ((2.0 * hs[0] + hs[1]) * ds[0] - hs[0] * ds[1]) / (hs[0] + hs[1])
    if m0 * ds[0] <= 0.0:
        m0 = 0.0
    elif ds[0] * ds[1] < 0.0 and abs(m0) > 3.0 * abs(ds[0]):
        m0 = 3.0 * ds[0]
    m[0] = m0

    mn = ((2.0 * hs[-1] + hs[-2]) * ds[-1] - hs[-1] * ds[-2]) / (hs[-1] + hs[-2])
    if mn * ds[-1] <= 0.0:
        mn = 0.0
    elif ds[-1] * ds[-2] < 0.0 and abs(mn) > 3.0 * abs(ds[-1]):
        mn = 3.0 * ds[-1]
    m[-1] = mn
    return tuple(m)


def _get_track_spline(track_id: str) -> Tuple[Tuple[float, ...], Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]]]:
    cached = _SPLINE_CACHE.get(track_id)
    if cached is not None:
        return cached
    kfs = CREATURE_TRACKS.get(track_id, CREATURE_TRACKS["garuda_swoop_strike"])
    ts = tuple(kf.t for kf in kfs)
    ch_map: Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {}
    for f in _TRACK_FIELDS:
        ys = tuple(float(getattr(kf, f)) for kf in kfs)
        ch_map[f] = (ys, _compute_pchip_tangents(ts, ys))
    entry = (ts, ch_map)
    _SPLINE_CACHE[track_id] = entry
    return entry


def _eval_hermite_with_vel(
    ts: Tuple[float, ...],
    ys: Tuple[float, ...],
    ms: Tuple[float, ...],
    u: float,
) -> Tuple[float, float]:
    """Evaluate C^1 cubic Hermite spline and analytical derivative dy/du at u in [0, 1]."""
    n = len(ts)
    if n == 0:
        return 0.0, 0.0
    if n == 1:
        return ys[0], 0.0
    u = max(ts[0], min(ts[-1], float(u)))
    idx = n - 2
    for i in range(n - 1):
        if ts[i] <= u <= ts[i + 1]:
            idx = i
            break
    h = max(1e-6, ts[idx + 1] - ts[idx])
    s = (u - ts[idx]) / h
    s2 = s * s
    s3 = s2 * s

    h00 = 2.0 * s3 - 3.0 * s2 + 1.0
    h10 = s3 - 2.0 * s2 + s
    h01 = -2.0 * s3 + 3.0 * s2
    h11 = s3 - s2
    val = h00 * ys[idx] + h10 * h * ms[idx] + h01 * ys[idx + 1] + h11 * h * ms[idx + 1]

    dh00 = 6.0 * s2 - 6.0 * s
    dh10 = 3.0 * s2 - 4.0 * s + 1.0
    dh01 = -6.0 * s2 + 6.0 * s
    dh11 = 3.0 * s2 - 2.0 * s
    vel = (dh00 * ys[idx] + dh10 * h * ms[idx] + dh01 * ys[idx + 1] + dh11 * h * ms[idx + 1]) / h
    return val, vel


def _quad_limb_angles(
    rot_deg: float,
    vel: float,
    *,
    is_front: bool,
    is_heavy: bool = False,
) -> Tuple[float, float]:
    """Compute (lower_joint_deg, foot_hinge_deg) for a 2-segment articulated quadruped limb."""
    if is_front:
        if is_heavy:
            knee = max(2.0, min(32.0, 5.0 + max(0.0, -rot_deg) * 0.32 + max(0.0, -vel) * 0.08))
        else:
            knee = max(2.0, min(48.0, 8.0 + max(0.0, -rot_deg) * 0.48 + max(0.0, -vel) * 0.12))
    else:
        if is_heavy:
            knee = max(-24.0, min(16.0, -4.0 - max(0.0, rot_deg) * 0.24 + vel * 0.06))
        else:
            knee = max(-38.0, min(24.0, -8.0 - max(0.0, rot_deg) * 0.36 + vel * 0.09))
    foot = max(-26.0, min(26.0, -0.35 * (rot_deg + knee) + vel * 0.04))
    return knee, foot


def _equine_limb_angles(
    rot_deg: float,
    vel: float,
    *,
    is_front: bool,
) -> Tuple[float, float]:
    """Compute anatomical equine (joint_deg, hoof_deg) for 2-segment horse limbs.

    - Front carpus (knee): folds cleanly backward in swing, straightens under load.
    - Hind hock: strictly negative [-48.0, -4.0], mathematically preventing backward hyperextension.
    - Hoof/pastern: counter-rotates to keep hoof sole level on stance and flicks back on lift-off.
    """
    if is_front:
        joint = max(4.0, min(68.0, 4.0 + max(0.0, -rot_deg) * 0.72 + max(0.0, -vel) * 0.14))
        hoof = max(
            -32.0,
            min(
                42.0,
                -0.65 * (rot_deg + joint)
                + max(0.0, joint - 10.0) * 0.35
                + max(0.0, -vel) * 0.04,
            ),
        )
    else:
        joint = max(-48.0, min(-4.0, -6.0 - max(0.0, rot_deg) * 0.45 - max(0.0, -vel) * 0.10))
        hoof = max(
            -32.0,
            min(
                42.0,
                -0.65 * (rot_deg + joint)
                + max(0.0, -joint - 12.0) * 0.28
                + max(0.0, vel) * 0.04,
            ),
        )
    return joint, hoof


def _eval_equine_gallop_leg(phi: float, *, is_front: bool) -> Tuple[float, float]:
    """Evaluate periodic 4-beat equine gallop upper-limb angle & velocity at phi in [0, 1)."""
    p = phi % 1.0
    w = 2.0 * math.pi * p
    if is_front:
        ang = -4.0 - 44.0 * math.sin(w - 0.35) + 8.0 * math.cos(2.0 * w - 0.50)
        vel = (
            -44.0 * 2.0 * math.pi * math.cos(w - 0.35)
            - 8.0 * 4.0 * math.pi * math.sin(2.0 * w - 0.50)
        ) * 0.65
    else:
        ang = 4.0 + 42.0 * math.sin(w - 0.25) - 6.0 * math.cos(2.0 * w - 0.40)
        vel = (
            42.0 * 2.0 * math.pi * math.cos(w - 0.25)
            + 6.0 * 4.0 * math.pi * math.sin(2.0 * w - 0.40)
        ) * 0.65
    return ang, vel


def _garuda_wing_fold_deg(wing_deg: float, wing_vel: float) -> float:
    """Fold outer hand primaries ~+35° on upstroke and fan open on power downstroke."""
    if wing_vel < 0.0:
        up_factor = min(1.0, abs(wing_vel) / 140.0)
        return max(0.0, min(38.0, 10.0 + 28.0 * up_factor + max(0.0, -wing_deg) * 0.08))
    down_factor = min(1.0, wing_vel / 180.0)
    return max(-12.0, min(18.0, 6.0 - 16.0 * down_factor))


def evaluate_creature_track(track_id: str, u: float) -> Dict[str, float]:
    """Interpolate a creature/vehicle pose-to-pose keyframe track at u in [0, 1].

    Organic animal/mount tracks use smooth C^1 Fritsch-Carlson cubic Hermite splines
    with per-channel phase-lag cascade (spine -> neck -> head -> tail), analytical
    leg/wing velocities, and true contralateral far-leg phasing.
    Mechanical/destructible tracks retain crisp piecewise easing tension.
    """
    resolved_id = track_id if track_id in CREATURE_TRACKS else "garuda_swoop_strike"
    kfs = CREATURE_TRACKS[resolved_id]
    u = max(0.0, min(1.0, float(u)))

    if resolved_id in _MECHANICAL_TRACKS:
        k0, k1 = kfs[0], kfs[-1]
        for i in range(len(kfs) - 1):
            if kfs[i].t <= u <= kfs[i + 1].t:
                k0, k1 = kfs[i], kfs[i + 1]
                break
        span = max(1e-5, k1.t - k0.t)
        loc_u = eval_easing((u - k0.t) / span, k1.easing)
        out = {f: getattr(k0, f) + (getattr(k1, f) - getattr(k0, f)) * loc_u for f in _TRACK_FIELDS}
        out["front_leg_vel"] = 0.0
        out["hind_leg_vel"] = 0.0
        out["wing_l_vel"] = 0.0
        out["wing_r_vel"] = 0.0
        out["far_front_leg_deg"] = out["front_leg_deg"]
        out["far_hind_leg_deg"] = out["hind_leg_deg"]
        out["far_front_leg_vel"] = 0.0
        out["far_hind_leg_vel"] = 0.0
        out["phase_u"] = u
        return out

    ts, ch_map = _get_track_spline(resolved_id)
    out: Dict[str, float] = {}
    vels: Dict[str, float] = {}
    for f in _TRACK_FIELDS:
        lag = _PHASE_LAG_MAP.get(f, 0.0)
        u_eff = max(0.0, min(1.0, u - lag))
        ys, ms = ch_map[f]
        val, vel = _eval_hermite_with_vel(ts, ys, ms, u_eff)
        out[f] = val
        vels[f] = vel

    # Living breathing / muscle tremor during reared trumpet apex on elephant_rear_trump
    if resolved_id == "elephant_rear_trump" and 0.50 <= u <= 0.84:
        env = math.sin(math.pi * (u - 0.50) / 0.34) ** 2
        out["body_dy"] += 1.8 * env * math.sin(u * 26.0)
        out["body_pitch_deg"] += 0.9 * env * math.sin(u * 26.0 - 0.4)
        out["head_deg"] += 1.6 * env * math.sin(u * 30.0 - 0.7)
        out["trunk_deg"] += 3.2 * env * math.sin(u * 34.0 - 1.0)
        out["front_leg_deg"] += 2.0 * env * math.sin(u * 22.0)

    out["horse_dy"] = 0.0
    out["horse_pitch_deg"] = 0.0
    out["horse_scale_x"] = 1.0
    out["horse_scale_y"] = 1.0

    # True contralateral phasing for far legs (eliminates rocking-horse lockstep and u=0..0.18 clamp freeze)
    if resolved_id == "chariot_charge_impact":
        n_strides = CHARIOT_GALLOP_STRIDES
        phi = (u * n_strides) % 1.0
        phi_far_front = (phi - 0.22) % 1.0
        phi_far_hind = (phi - 0.20) % 1.0

        f_val, f_vel = _eval_equine_gallop_leg(phi, is_front=True)
        h_val, h_vel = _eval_equine_gallop_leg(phi, is_front=False)
        far_f_val, far_f_vel = _eval_equine_gallop_leg(phi_far_front, is_front=True)
        far_h_val, far_h_vel = _eval_equine_gallop_leg(phi_far_hind, is_front=False)

        out["front_leg_deg"] = f_val
        out["hind_leg_deg"] = h_val
        vels["front_leg_deg"] = f_vel
        vels["hind_leg_deg"] = h_vel

        # Decoupled 4-beat gallop horse suspension (extended airborne reach + gathered suspension)
        w = 2.0 * math.pi * phi
        ext = max(0.0, math.sin(w - 0.30))
        gath = max(0.0, -math.sin(w - 0.30))
        out["horse_scale_x"] = 1.0 + 0.06 * ext - 0.04 * gath
        out["horse_scale_y"] = 1.0 - 0.04 * ext + 0.04 * gath
        out["horse_dy"] = -10.0 * (gath ** 1.4) - 5.5 * (ext ** 1.4) + 2.8 * (math.cos(w - 0.30) ** 2)
        out["horse_pitch_deg"] = -7.5 * math.cos(w - 0.15)
        out["neck_deg"] = -6.0 - 11.0 * math.sin(w - 0.65)
        out["head_deg"] = 4.0 + 8.0 * math.sin(w - 0.95)
        out["tail_deg"] = 12.0 + 14.0 * math.sin(w - 1.10)

        # Keep chariot chassis grounded with subtle +/-2.5px road bounce and damped +/-3 deg pitch
        road_bounce = 2.2 * math.sin(2.0 * w + 0.4)
        out["body_dy"] = max(-2.5, min(2.5, out["body_dy"] * 0.35 + road_bounce * 0.75))
        out["body_pitch_deg"] = max(-3.0, min(3.0, out["body_pitch_deg"] * 0.65 + 1.1 * math.sin(w - 0.2)))

        # Physics-locked no-slip chariot wheel rotation: theta = delta_x / R_wheel * 180 / pi
        body_dx_0 = float(kfs[0].body_dx)
        delta_x_total = out["body_dx"] - body_dx_0
        out["wheel_rot_deg"] = (delta_x_total / CHARIOT_WHEEL_RADIUS) * (180.0 / math.pi)
    elif resolved_id in _GALLOP_LEAD_LAG_TRACKS:
        n_strides = 1.0
        phi = (u * n_strides) % 1.0
        phi_far_front = (phi - 0.22) % 1.0
        phi_far_hind = (phi - 0.20) % 1.0
        far_f_val, far_f_vel = _eval_hermite_with_vel(
            ts, ch_map["front_leg_deg"][0], ch_map["front_leg_deg"][1], phi_far_front
        )
        far_h_val, far_h_vel = _eval_hermite_with_vel(
            ts, ch_map["hind_leg_deg"][0], ch_map["hind_leg_deg"][1], phi_far_hind
        )
    else:
        u_far = (u + 0.50) % 1.0
        far_f_val, far_f_vel = _eval_hermite_with_vel(
            ts, ch_map["front_leg_deg"][0], ch_map["front_leg_deg"][1], u_far
        )
        far_h_val, far_h_vel = _eval_hermite_with_vel(
            ts, ch_map["hind_leg_deg"][0], ch_map["hind_leg_deg"][1], u_far
        )

    out["front_leg_vel"] = vels["front_leg_deg"]
    out["hind_leg_vel"] = vels["hind_leg_deg"]
    out["wing_l_vel"] = vels["wing_l_deg"]
    out["wing_r_vel"] = vels["wing_r_deg"]
    out["far_front_leg_deg"] = far_f_val
    out["far_hind_leg_deg"] = far_h_val
    out["far_front_leg_vel"] = far_f_vel
    out["far_hind_leg_vel"] = far_h_vel
    out["phase_u"] = u
    return out


# ---------------------------------------------------------------------------
# Studio-Grade Warm-Crayon Rig Builders (each returns (defs_svg, body_svg))
# ---------------------------------------------------------------------------

def _build_garuda(
    uid: str,
    neck: float,
    head: float,
    wl: float,
    wr: float,
    hleg: float,
    tail: float,
    *,
    wl_vel: float = 0.0,
    wr_vel: float = 0.0,
    pitch: float = 0.0,
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Divine Golden-Crimson Eagle-King Garuda with 2-segment folding wings, crown, animated talons & fanned tail."""
    defs = (
        f'<linearGradient id="{uid}_wfar" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#9e321a"/><stop offset="55%" stop-color="#c44724"/><stop offset="100%" stop-color="#d89238"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_wnear" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#b8381c"/><stop offset="50%" stop-color="#da5428"/><stop offset="100%" stop-color="#f0c25c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_body" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f2d698"/><stop offset="60%" stop-color="#e2b45c"/><stop offset="100%" stop-color="#be8230"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f5d988"/><stop offset="50%" stop-color="#d89c36"/><stop offset="100%" stop-color="#9a641c"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_chest" cx="45%" cy="35%" r="60%">'
        f'<stop offset="0%" stop-color="#f6e2b2"/><stop offset="70%" stop-color="#dfb158"/><stop offset="100%" stop-color="#b67a2a"/>'
        f'</radialGradient>'
    )
    p: List[str] = []

    fold_l = _garuda_wing_fold_deg(wl, wl_vel)
    fold_r = _garuda_wing_fold_deg(wr, wr_vel)
    swoop_strike = max(0.0, min(1.0, (pitch + 8.0) / 30.0))
    wave_s = math.sin(phase_u * 4.0 * math.pi)

    # 1) Far 2-segment folding wing: inner arm (coverts) -> wrist joint -> outer hand primaries
    far_coverts = "".join(
        f'<path d="M{-24 - i*20} {-20 - i*4} Q{-52 - i*20} {-44 - i*5} {-80 - i*18} {-20 - i*3} '
        f'Q{-50 - i*16} {-6 - i*2} {-20 - i*16} {-8} Z" '
        f'fill="#a8341c" stroke="{INK}" stroke-width="2.2"/>'
        for i in range(4)
    )
    far_primaries = "".join(
        f'<path d="M{-98 - i*16} {-42 + i*3} C{-140 - i*20} {-62 + i*2} {-184 - i*16} {-46 + i*6} {-214 - i*12} {-18 + i*10} '
        f'C{-172 - i*12} {-20 + i*8} {-132 - i*12} {-14 + i*6} {-94 - i*12} {-24 + i*4} Z" '
        f'fill="url(#{uid}_wfar)" stroke="{INK}" stroke-width="2.8"/>'
        for i in range(6)
    )
    p.append(
        f'<g transform="rotate({wr:.1f} -12 -18)">'
        f'<path d="M-10 -18 C-48 -78 -86 -82 -114 -48 C-86 -18 -54 10 -18 16 Z" '
        f'fill="url(#{uid}_wfar)" stroke="{INK}" stroke-width="4.0"/>'
        f'{far_coverts}'
        f'<path d="M-22 -24 C-56 -64 -84 -66 -108 -46" fill="none" stroke="#ebbc58" stroke-width="4.2" stroke-linecap="round"/>'
        f'<g transform="rotate({fold_r:.1f} -106 -46)">'
        f'<path d="M-106 -46 C-152 -88 -206 -76 -242 -16 C-188 -26 -140 2 -102 -12 Z" '
        f'fill="url(#{uid}_wfar)" stroke="{INK}" stroke-width="3.8"/>'
        f'{far_primaries}'
        f'<path d="M-106 -46 C-148 -68 -188 -60 -218 -20" fill="none" stroke="#ebbc58" stroke-width="3.8" stroke-linecap="round"/>'
        f'</g></g>'
    )

    # 2) Fanned sacred tail feathers with dynamic splay & living secondary wave
    tail_splay = 1.0 + 0.16 * swoop_strike + 0.06 * wave_s
    tail_plumes = "".join(
        f'<g transform="rotate({ang * tail_splay + wave_s * (i - 2) * 1.4:.1f} -68 20)">'
        f'<path d="M-68 20 Q-122 {6 + i*2} -162 {14 + i*2} Q-148 {30 + i*2} -66 32 Z" '
        f'fill="{"#d48a2e" if i % 2 == 0 else "#b83c20"}" stroke="{INK}" stroke-width="3"/>'
        f'<line x1="-74" y1="25" x2="-148" y2="{22 + i*2}" stroke="#f2cf78" stroke-width="1.8"/>'
        f'</g>'
        for i, ang in enumerate((-22, -11, 0, 11, 22))
    )
    p.append(f'<g transform="rotate({tail:.1f} -68 20)">{tail_plumes}</g>')

    # 3) Articulated 2-segment raptor talons: tuck streamlined on glide, thrust forward & splay on swoop strike
    talon_base = hleg * 0.45 + 22.0 - swoop_strike * 58.0 + wave_s * 3.0
    tarsus_bend = -16.0 + swoop_strike * 34.0
    claw_spread = 1.0 + swoop_strike * 0.45
    p.append(
        # Far talon
        f'<g transform="rotate({talon_base - 10:.1f} -22 36)">'
        f'<path d="M-36 32 Q-42 64 -26 78 L-10 74 Q-6 52 -14 30 Z" fill="#c89238" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="-18" cy="76" r="8" fill="#c89238" stroke="{INK}" stroke-width="2.4"/>'
        f'<g transform="rotate({tarsus_bend - 6:.1f} -18 76)">'
        f'<path d="M-24 76 L-30 104 L-16 104 L-12 74 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3"/>'
        f'<ellipse cx="-22" cy="96" rx="10" ry="4" fill="#e8b84c" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-28 104 Q{-42 - 6*claw_spread:.1f} 118 {-34 - 5*claw_spread:.1f} 128 '
        f'M-20 104 Q-20 122 {-8 + 4*claw_spread:.1f} 128 '
        f'M-14 104 Q{2 + 8*claw_spread:.1f} 118 {8 + 10*claw_spread:.1f} 126" '
        f'fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
        f'</g></g>'
        # Near talon
        f'<g transform="rotate({talon_base + 8:.1f} 10 38)">'
        f'<path d="M-4 34 Q-10 66 8 82 L24 76 Q28 52 18 32 Z" fill="#dca444" stroke="{INK}" stroke-width="3.4"/>'
        f'<circle cx="15" cy="78" r="8.5" fill="#dca444" stroke="{INK}" stroke-width="2.5"/>'
        f'<g transform="rotate({tarsus_bend + 4:.1f} 15 78)">'
        f'<path d="M8 78 L4 108 L18 108 L22 76 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3"/>'
        f'<ellipse cx="12" cy="98" rx="10" ry="4" fill="#f0c45e" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M4 108 Q{-10 - 6*claw_spread:.1f} 122 {-2 - 5*claw_spread:.1f} 132 '
        f'M12 108 Q14 126 {26 + 5*claw_spread:.1f} 132 '
        f'M20 108 Q{36 + 8*claw_spread:.1f} 122 {40 + 10*claw_spread:.1f} 130" '
        f'fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
        f'</g></g>'
    )

    # 4) Sculpted torso, scalloped breast plumage, crimson sash & chest necklace
    breast_scales = "".join(
        f'<path d="M{-38 + i*18} {4 + (i%2)*8} Q{-28 + i*18} {18 + (i%2)*8} {-18 + i*18} {4 + (i%2)*8}" '
        f'fill="none" stroke="#9e6420" stroke-width="2.4" stroke-linecap="round"/>'
        for i in range(5)
    )
    p.append(
        f'<ellipse cx="0" cy="10" rx="80" ry="44" fill="url(#{uid}_chest)" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-66 14 Q0 46 66 12 Q44 46 -44 44 Z" fill="#b47628" opacity="0.45"/>'
        f'{breast_scales}'
        f'<path d="M-46 -22 Q-10 38 42 24 L36 38 Q-14 52 -54 -8 Z" fill="#b4341e" stroke="#e8b84c" stroke-width="3"/>'
        f'<path d="M18 -24 Q46 6 24 34" fill="none" stroke="url(#{uid}_gold)" stroke-width="5.5" stroke-linecap="round"/>'
        f'<circle cx="34" cy="12" r="7.5" fill="#c43422" stroke="#f2cf78" stroke-width="2.5"/>'
        f'<circle cx="34" cy="12" r="2.8" fill="{HIGHLIGHT}"/>'
    )

    # 5) Articulated neck & regal aquiline head with Vaishnava crown, fluttering crest & expressive eye
    crest_flutter = -head * 0.28 + wave_s * 5.0
    p.append(
        f'<g transform="rotate({neck:.1f} 56 -6)">'
        f'<path d="M38 -16 Q72 -54 100 -44 Q92 -4 56 16 Z" fill="url(#{uid}_body)" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M46 -4 Q64 -20 76 -6 Q62 8 44 6 Z" fill="#f3dcb0" stroke="#b67a2a" stroke-width="2"/>'
        f'<path d="M54 -20 Q72 -34 86 -20" fill="none" stroke="#b67a2a" stroke-width="2.4" stroke-linecap="round"/>'
        f'<g transform="translate(98 -44) rotate({head:.1f})">'
        f'<g transform="rotate({crest_flutter:.1f} -18 -8)">'
        f'<path d="M-18 -14 Q-44 -28 -50 -10 Q-34 -4 -18 -2 Z" fill="#c44422" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M-20 -2 Q-46 -8 -48 10 Q-30 12 -18 8 Z" fill="#d89634" stroke="{INK}" stroke-width="2.6"/>'
        f'</g>'
        f'<circle cx="0" cy="0" r="28" fill="#f2dcb0" stroke="{INK}" stroke-width="4"/>'
        # Tiered Vaishnava Kirita-Mukuta crown
        f'<path d="M-18 -22 L-12 -50 L0 -64 L12 -50 L18 -22 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M-20 -20 Q0 -28 20 -20 L16 -12 Q0 -18 -16 -12 Z" fill="#b8341e" stroke="#f2cf78" stroke-width="2.2"/>'
        f'<circle cx="0" cy="-34" r="5" fill="#c43422" stroke="#f5d988" stroke-width="2"/>'
        f'<circle cx="0" cy="-50" r="3.5" fill="#2c6e78" stroke="#f5d988" stroke-width="1.6"/>'
        f'<circle cx="0" cy="-65" r="4" fill="#f5d988" stroke="{INK}" stroke-width="2"/>'
        # Aquiline hooked beak (upper + lower mandible + cere + nostril)
        f'<path d="M18 -10 Q52 -12 60 12 Q46 18 40 24 Q34 12 16 10 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.4"/>'
        f'<path d="M16 10 Q38 14 44 20 Q28 24 12 16 Z" fill="#b87e28" stroke="{INK}" stroke-width="2.8"/>'
        f'<ellipse cx="28" cy="-1" rx="3.2" ry="2" fill="{INK_SOFT}"/>'
        # Urdhva-pundra tilak
        f'<path d="M12 -18 L15 -10 L18 -18" fill="none" stroke="#c43422" stroke-width="2.2" stroke-linecap="round"/>'
        # Layered fierce eagle eye
        f'<ellipse cx="8" cy="-4" rx="8.5" ry="5.5" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="9.5" cy="-4" r="4.2" fill="#c8741e"/>'
        f'<circle cx="10.2" cy="-4" r="2.2" fill="{INK}"/>'
        f'<circle cx="11.5" cy="-5.6" r="1.3" fill="{HIGHLIGHT}"/>'
        f'<path d="M-2 -11 Q10 -15 20 -8" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
        f'</g></g>'
    )

    # 6) Near 2-segment folding wing: inner arm (coverts + golden armlet) -> wrist joint -> outer hand primaries
    near_coverts = "".join(
        f'<path d="M{-4 - i*20} {-16 - i*5} Q{-38 - i*20} {-54 - i*7} {-74 - i*18} {-24 - i*4} '
        f'Q{-40 - i*16} {-4 - i*2} {-4 - i*16} {-4} Z" '
        f'fill="#c43c20" stroke="{INK}" stroke-width="2.4"/>'
        for i in range(5)
    )
    near_primaries = "".join(
        f'<path d="M{-104 - i*16} {-54 + i*4} C{-148 - i*22} {-84 + i*2} {-196 - i*18} {-74 + i*6} {-232 - i*12} {-34 + i*11} '
        f'C{-186 - i*14} {-34 + i*8} {-140 - i*14} {-18 + i*6} {-98 - i*14} {-26 + i*5} Z" '
        f'fill="url(#{uid}_wnear)" stroke="{INK}" stroke-width="3"/>'
        f'<line x1="{-108 - i*15}" y1="{-44 + i*4}" x2="{-214 - i*12}" y2="{-32 + i*10}" stroke="#f3cf76" stroke-width="1.8" opacity="0.85"/>'
        for i in range(6)
    )
    p.append(
        f'<g transform="rotate({wl:.1f} 12 -14)">'
        f'<path d="M14 -14 C-28 -96 -78 -104 -116 -62 C-82 -26 -42 14 4 24 Z" '
        f'fill="url(#{uid}_wnear)" stroke="{INK}" stroke-width="4.4"/>'
        f'{near_coverts}'
        f'<path d="M-8 -18 C-48 -72 -82 -78 -112 -58" fill="none" stroke="#f5d478" stroke-width="4.8" stroke-linecap="round"/>'
        f'<ellipse cx="6" cy="-6" rx="14" ry="8" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.6"/>'
        f'<g transform="rotate({fold_l:.1f} -112 -58)">'
        f'<path d="M-112 -58 C-162 -114 -216 -102 -254 -34 C-194 -38 -144 -6 -104 -20 Z" '
        f'fill="url(#{uid}_wnear)" stroke="{INK}" stroke-width="4.2"/>'
        f'{near_primaries}'
        f'<path d="M-112 -58 C-158 -90 -198 -82 -232 -38" fill="none" stroke="#f5d478" stroke-width="4.4" stroke-linecap="round"/>'
        f'<circle cx="-112" cy="-58" r="7" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
        f'</g></g>'
    )
    return defs, "".join(p)


def _build_elephant(
    uid: str,
    neck: float,
    head: float,
    trunk: float,
    fleg: float,
    hleg: float,
    tail: float,
    *,
    is_airavata: bool = False,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Royal War Elephant OR Indra's sacred four-tusked ivory elephant Airavata with 2-segment legs & living ear/tail."""
    if is_airavata:
        skin_hi, skin_mid, skin_lo = "#f6eedc", "#eadfc8", "#cfc0a2"
        skin_far = "#d8cab0"
        cloth_hi, cloth_lo = "#be3424", "#861e14"
        accent = "#2c6e78"
        ear_in = "#e4cbb4"
    else:
        skin_hi, skin_mid, skin_lo = "#9e948a", "#847a70", "#645b53"
        skin_far = "#6e655d"
        cloth_hi, cloth_lo = "#c43e26", "#8c2414"
        accent = "#d89c36"
        ear_in = "#a68a7c"

    ff_rot = (fleg * 0.72 - 8.0) if far_fleg is None else far_fleg
    fh_rot = (hleg * 0.72 + 8.0) if far_hleg is None else far_hleg

    defs = (
        f'<linearGradient id="{uid}_skin" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{skin_hi}"/><stop offset="58%" stop-color="{skin_mid}"/><stop offset="100%" stop-color="{skin_lo}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_skin_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{skin_mid}"/><stop offset="100%" stop-color="{skin_far}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_cloth" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{cloth_hi}"/><stop offset="100%" stop-color="{cloth_lo}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="52%" stop-color="#daa038"/><stop offset="100%" stop-color="#9e681e"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_head" cx="42%" cy="32%" r="62%">'
        f'<stop offset="0%" stop-color="{skin_hi}"/><stop offset="70%" stop-color="{skin_mid}"/><stop offset="100%" stop-color="{skin_lo}"/>'
        f'</radialGradient>'
    )
    p: List[str] = []

    def _leg(x: float, rot: float, vel: float, fill_ref: str, is_far: bool, is_front: bool) -> str:
        knee, foot = _quad_limb_angles(rot, vel, is_front=is_front, is_heavy=True)
        nails = "".join(
            f'<ellipse cx="{x - 12 + i*12}" cy="144" rx="5.2" ry="4" fill="#efe2c4" stroke="{INK}" stroke-width="2"/>'
            for i in range(3)
        )
        return (
            f'<g transform="rotate({rot:.1f} {x} 44)">'
            # Upper pillar segment
            f'<path d="M{x-20} 40 C{x-24} 66 {x-22} 84 {x-18} 96 L{x+18} 96 C{x+22} 84 {x+24} 66 {x+20} 40 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="4.2"/>'
            # Rounded knee cap & skin fold
            f'<ellipse cx="{x}" cy="94" rx="18" ry="11" fill="{fill_ref}" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M{x-14} 90 Q{x} 96 {x+14} 90" fill="none" stroke="{INK_SOFT}" stroke-width="2.2" opacity="0.6"/>'
            # Nested lower column rotating at knee
            f'<g transform="rotate({knee:.1f} {x} 94)">'
            f'<path d="M{x-18} 94 C{x-20} 112 {x-20} 128 {x-19} 142 L{x+19} 142 C{x+20} 128 {x+20} 112 {x+18} 94 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="4.0"/>'
            f'<path d="M{x-13} 108 Q{x} 113 {x+13} 108" fill="none" stroke="{INK_SOFT}" stroke-width="2" opacity="0.5"/>'
            f'<path d="M{x-19} 130 Q{x} 136 {x+19} 130" fill="none" stroke="url(#{uid}_gold)" stroke-width="5.5"/>'
            + ("" if is_far else f'<circle cx="{x}" cy="134" r="4" fill="#f5d478" stroke="{INK}" stroke-width="1.6"/>')
            # Hinged padded foot + toenails
            + f'<g transform="rotate({foot:.1f} {x} 142)">'
            f'<path d="M{x-20} 138 L{x-20} 146 Q{x} 152 {x+20} 146 L{x+20} 138 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.4"/>'
            f'{nails}'
            f'</g></g></g>'
        )

    # 1) Articulated tail with phase-lagged secondary tuft wave
    tail_tip = tail * 0.42 + 9.0 * math.sin(phase_u * 4.0 * math.pi - 0.8)
    p.append(
        f'<g transform="rotate({tail:.1f} -112 6)">'
        f'<path d="M-112 6 Q-148 34 -140 80" fill="none" stroke="{skin_lo}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<path d="M-112 6 Q-148 34 -140 80" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
        f'<g transform="rotate({tail_tip:.1f} -138 76)">'
        f'<path d="M-140 76 Q-152 94 -138 104 Q-126 94 -134 76 Z" fill="#4c3828" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle cx="-138" cy="76" r="4.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>'
        f'</g></g>'
    )

    # 2) Contralateral far legs
    p.append(_leg(-56, fh_rot, far_hvel, f"url(#{uid}_skin_far)", True, False))
    p.append(_leg(48, ff_rot, far_fvel, f"url(#{uid}_skin_far)", True, True))

    # 3) Ornate Golden Howdah (royal seat canopy on back)
    p.append(
        f'<g transform="translate(-6 -64)">'
        f'<path d="M-48 16 L48 16 L40 -18 L-40 -18 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M-36 -18 L-36 -48 M36 -18 L36 -48" stroke="url(#{uid}_gold)" stroke-width="5.5" stroke-linecap="round"/>'
        f'<path d="M-44 -48 Q0 -76 44 -48 Z" fill="url(#{uid}_cloth)" stroke="#f0c45c" stroke-width="3.2"/>'
        f'<circle cx="0" cy="-68" r="6" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-30 2 L30 2 L26 -14 L-26 -14 Z" fill="{accent}" stroke="#f2cf78" stroke-width="2"/>'
        + (
            f'<line x1="0" y1="-74" x2="0" y2="-92" stroke="#d89c36" stroke-width="3.5"/>'
            f'<path d="M-24 -90 Q0 -106 24 -90 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.5"/>'
            if is_airavata else ""
        )
        + "</g>"
    )

    # 4) Massive sculpted elephant body + near 2-segment legs
    p.append(
        f'<ellipse cx="-4" cy="6" rx="118" ry="76" fill="url(#{uid}_skin)" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-92 38 Q-4 76 86 38 Q48 78 -56 76 Z" fill="{skin_lo}" opacity="0.5"/>'
        f'<path d="M-64 -26 Q-46 -4 -58 26" fill="none" stroke="{INK_SOFT}" stroke-width="2.6" opacity="0.45"/>'
        f'<path d="M48 -24 Q64 2 52 28" fill="none" stroke="{INK_SOFT}" stroke-width="2.6" opacity="0.45"/>'
    )
    p.append(_leg(-78, hleg, hvel, f"url(#{uid}_skin)", False, False))
    p.append(_leg(64, fleg, fvel, f"url(#{uid}_skin)", False, True))

    # 5) Embroidered Silk Caparison (Jhool) with zari border, lotus motifs & hanging gold bells
    tassels = "".join(
        f'<line x1="{-52 + i*24}" y1="30" x2="{-52 + i*24}" y2="44" stroke="#e8b84c" stroke-width="2.6"/>'
        f'<circle cx="{-52 + i*24}" cy="46" r="4.8" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>'
        for i in range(5)
    )
    motifs = "".join(
        f'<polygon points="{-36 + i*34},-18 {-26 + i*34},-28 {-16 + i*34},-18 {-26 + i*34},-8" '
        f'fill="#f2cf78" stroke="{INK_SOFT}" stroke-width="1.6"/>'
        for i in range(3)
    )
    p.append(
        f'<path d="M-72 -52 L64 -52 L58 24 Q-4 48 -64 24 Z" fill="url(#{uid}_cloth)" stroke="#e8b84c" stroke-width="5"/>'
        f'<path d="M-64 -44 L56 -44 L50 18 Q-4 38 -56 18 Z" fill="none" stroke="#f5d988" stroke-width="2.2" stroke-dasharray="7 5"/>'
        f'{motifs}'
        f'<circle cx="-4" cy="6" r="11" fill="{accent}" stroke="#f2cf78" stroke-width="2.4"/>'
        f'<circle cx="-4" cy="6" r="4.5" fill="#f5d988"/>'
        f'{tassels}'
        f'<path d="M58 -38 Q98 -6 84 36" fill="none" stroke="#e8b84c" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="86" cy="38" r="8" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.4"/>'
    )

    # 6) Articulated head, crown/nettipattam, flapping ear, tusks & curling trunk
    trunk_wrinkles = "".join(
        f'<path d="M{-4 + i*4} {18 + i*12} Q{12 + i*4} {22 + i*12} {22 + i*2} {16 + i*12}" '
        f'fill="none" stroke="{INK_SOFT}" stroke-width="2.2" opacity="0.65"/>'
        for i in range(6)
    )
    if is_airavata:
        tusks = (
            f'<path d="M36 14 Q78 24 96 -6 Q72 34 30 26 Z" fill="#f7eedc" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M32 24 Q74 38 92 14 Q64 46 24 34 Z" fill="#f2e6ce" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M26 32 Q62 50 78 30 Q54 56 20 42 Z" fill="#efe0c2" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M40 6 Q76 12 90 -18 Q70 20 34 16 Z" fill="#f7eedc" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="66" cy="14" r="4" fill="#d89c36" stroke="{INK}" stroke-width="1.5"/>'
        )
        headgear = (
            f'<path d="M-16 -44 L-6 -76 L14 -94 L34 -76 L44 -44 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M-18 -42 Q14 -52 46 -42 L42 -32 Q14 -40 -14 -32 Z" fill="{cloth_hi}" stroke="#f5d988" stroke-width="2.4"/>'
            f'<circle cx="14" cy="-58" r="6" fill="#2c6e78" stroke="#f5d988" stroke-width="2"/>'
            f'<circle cx="14" cy="-76" r="4.5" fill="#c43422" stroke="#f5d988" stroke-width="1.8"/>'
            f'<circle cx="14" cy="-95" r="4.5" fill="#f5d988" stroke="{INK}" stroke-width="2"/>'
        )
    else:
        tusks = (
            f'<path d="M36 18 Q78 34 94 4 Q68 44 28 32 Z" fill="#f4e8ce" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M74 18 L92 6 L82 26 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M30 28 Q64 42 78 22 Q56 48 22 38 Z" fill="#e8dac0" stroke="{INK}" stroke-width="2.6"/>'
        )
        headgear = (
            f'<path d="M-12 -44 Q14 -62 42 -42 L36 -18 Q14 -28 -8 -18 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="16" cy="-36" r="6.5" fill="#c43422" stroke="#f5d988" stroke-width="2"/>'
            f'<circle cx="0" cy="-32" r="3.5" fill="#f5d988" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="32" cy="-32" r="3.5" fill="#f5d988" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M10 -22 L16 -12 L22 -22" fill="none" stroke="#c43422" stroke-width="2.6" stroke-linecap="round"/>'
        )

    ear_flap = -head * 0.30 + 7.5 * math.sin(phase_u * 4.0 * math.pi + 0.5)
    p.append(
        f'<g transform="translate(96 -22) rotate({neck:.1f})">'
        f'<g transform="rotate({head:.1f} 14 0)">'
        f'<circle cx="14" cy="0" r="54" fill="url(#{uid}_head)" stroke="{INK}" stroke-width="5"/>'
        # Living flapping scalloped ear with inner shade & ornament
        f'<g transform="rotate({ear_flap:.1f} -10 -10)">'
        f'<path d="M-10 -34 C-50 -40 -62 6 -44 40 C-26 52 -4 38 -2 14 Z" fill="url(#{uid}_skin_far)" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M-16 -22 C-42 -24 -48 6 -36 28 C-24 36 -12 24 -10 10 Z" fill="{ear_in}" opacity="0.55"/>'
        f'<circle cx="-30" cy="36" r="5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
        f'</g>'
        # Articulated curling trunk with wrinkles & gold band
        f'<g transform="translate(52 16) rotate({trunk:.1f})">'
        f'<path d="M0 0 C28 24 44 62 28 102 C18 118 -2 114 -4 96 C6 92 14 82 12 66 C8 46 -4 28 -16 14 Z" '
        f'fill="url(#{uid}_skin)" stroke="{INK}" stroke-width="4.4"/>'
        f'{trunk_wrinkles}'
        f'<path d="M10 42 Q26 44 30 38" fill="none" stroke="url(#{uid}_gold)" stroke-width="4.5" stroke-linecap="round"/>'
        f'<circle cx="12" cy="102" r="3.5" fill="{INK_SOFT}"/>'
        f'</g>'
        f'{tusks}{headgear}'
        # Expressive layered elephant eye
        f'<ellipse cx="30" cy="-10" rx="8.5" ry="6" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="31.5" cy="-10" r="4.2" fill="#7c4c24"/>'
        f'<circle cx="32.2" cy="-10" r="2.2" fill="{INK}"/>'
        f'<circle cx="33.5" cy="-11.6" r="1.4" fill="{HIGHLIGHT}"/>'
        f'<path d="M20 -18 Q32 -23 42 -15" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M22 -2 Q32 2 40 -3" fill="none" stroke="{INK_SOFT}" stroke-width="2" opacity="0.6"/>'
        f'</g></g>'
    )
    return defs, "".join(p)


def _build_nandi(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    *,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Shiva's Sacred White Bull Nandi with 2-segment legs, crescent horns, hump, tripundra & bell garland."""
    ff_rot = (fleg * 0.72 - 10.0) if far_fleg is None else far_fleg
    fh_rot = (hleg * 0.72 + 10.0) if far_hleg is None else far_hleg

    defs = (
        f'<linearGradient id="{uid}_coat" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f6eedc"/><stop offset="60%" stop-color="#ebe0ca"/><stop offset="100%" stop-color="#d2c2a6"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_coat_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#dfd3ba"/><stop offset="100%" stop-color="#bfb094"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_cloth" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#c43a24"/><stop offset="100%" stop-color="#861e12"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="50%" stop-color="#daa038"/><stop offset="100%" stop-color="#9e681e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_horn" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#b88434"/><stop offset="60%" stop-color="#e8b852"/><stop offset="100%" stop-color="#f6df98"/>'
        f'</linearGradient>'
    )
    p: List[str] = []

    def _bull_leg(x: float, rot: float, vel: float, fill_ref: str, is_front: bool) -> str:
        knee, foot = _quad_limb_angles(rot, vel, is_front=is_front, is_heavy=False)
        return (
            f'<g transform="rotate({rot:.1f} {x} 38)">'
            # Upper muscular leg
            f'<path d="M{x-16} 34 L{x-13} 84 L{x+13} 84 L{x+16} 34 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            # Rounded knee cap
            f'<ellipse cx="{x}" cy="84" rx="12.5" ry="7.5" fill="{fill_ref}" stroke="{INK}" stroke-width="2.6"/>'
            # Nested lower cannon rotating at knee
            f'<g transform="rotate({knee:.1f} {x} 84)">'
            f'<path d="M{x-12} 84 L{x-11} 124 L{x+11} 124 L{x+12} 84 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M{x-12} 116 Q{x} 120 {x+12} 116" fill="none" stroke="url(#{uid}_gold)" stroke-width="4.5"/>'
            # Hinged cloven hoof
            f'<g transform="rotate({foot:.1f} {x} 124)">'
            f'<path d="M{x-13} 124 L{x-14} 138 L{x-1} 138 L{x} 130 L{x+1} 138 L{x+14} 138 L{x+13} 124 Z" '
            f'fill="#4e3826" stroke="{INK}" stroke-width="2.6"/>'
            f'</g></g></g>'
        )

    # 1) Swishing tail with phase-lagged tuft wave
    tail_tip = tail * 0.45 + 10.0 * math.sin(phase_u * 4.0 * math.pi - 0.9)
    p.append(
        f'<g transform="rotate({tail:.1f} -102 6)">'
        f'<path d="M-102 6 Q-140 34 -130 78" fill="none" stroke="#dfd2b8" stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M-102 6 Q-140 34 -130 78" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
        f'<g transform="rotate({tail_tip:.1f} -128 74)">'
        f'<path d="M-130 74 Q-144 96 -128 106 Q-114 96 -124 74 Z" fill="#6e4e30" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle cx="-128" cy="74" r="4" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.6"/>'
        f'</g></g>'
    )

    # 2) Contralateral far legs
    p.append(_bull_leg(-52, fh_rot, far_hvel, f"url(#{uid}_coat_far)", False))
    p.append(_bull_leg(46, ff_rot, far_fvel, f"url(#{uid}_coat_far)", True))

    # 3) Muscular body, iconic sacred hump, dewlap & near 2-segment legs
    p.append(
        f'<ellipse cx="0" cy="8" rx="106" ry="58" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-84 36 Q0 64 82 32 Q48 68 -52 66 Z" fill="#c8b89a" opacity="0.5"/>'
        f'<path d="M14 -40 Q46 -88 78 -36 Q48 -28 14 -40 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M62 24 Q86 42 74 58 Q56 48 44 38 Z" fill="#efe4ce" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M58 34 Q72 44 68 52" fill="none" stroke="{INK_SOFT}" stroke-width="2" opacity="0.6"/>'
    )
    p.append(_bull_leg(-72, hleg, hvel, f"url(#{uid}_coat)", False))
    p.append(_bull_leg(62, fleg, fvel, f"url(#{uid}_coat)", True))

    # 4) Embroidered temple saddlecloth (Jhool) + hanging tassels + ghanta-mala bell garland
    tassels = "".join(
        f'<line x1="{-46 + i*20}" y1="26" x2="{-46 + i*20}" y2="38" stroke="#e8b84c" stroke-width="2.4"/>'
        f'<circle cx="{-46 + i*20}" cy="40" r="4.2" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.6"/>'
        for i in range(5)
    )
    bells = "".join(
        f'<g transform="translate({54 + i*9} {-18 + i*11})">'
        f'<path d="M-5 -2 L5 -2 L7 8 L-7 8 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="0" cy="9" r="2.2" fill="#9e681e"/>'
        f'</g>'
        for i in range(4)
    )
    p.append(
        f'<path d="M-62 -40 L48 -40 L42 22 Q-6 44 -54 22 Z" fill="url(#{uid}_cloth)" stroke="#e8b84c" stroke-width="4.8"/>'
        f'<path d="M-54 -32 L40 -32 L34 16 Q-6 34 -46 16 Z" fill="none" stroke="#f5d988" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<polygon points="-6,-18 6,-6 -6,6 -18,-6" fill="#f2cf78" stroke="{INK_SOFT}" stroke-width="1.8"/>'
        f'<circle cx="-6" cy="-6" r="4" fill="#c43422"/>'
        f'{tassels}'
        f'<path d="M48 -32 Q84 0 74 34" fill="none" stroke="#c43a24" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M48 -32 Q84 0 74 34" fill="none" stroke="#f2cf78" stroke-width="2.5" stroke-dasharray="5 4"/>'
        f'{bells}'
    )

    # 5) Articulated neck & noble bull head with crescent horns, Tripundra, living ear & devoted eye
    ear_flick = -head * 0.25 + 5.5 * math.sin(phase_u * 4.0 * math.pi + 0.4)
    p.append(
        f'<g transform="translate(88 -18) rotate({neck:.1f})">'
        f'<path d="M-24 22 Q4 -20 34 -26 L44 6 Q18 30 -16 32 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="4"/>'
        f'<g transform="translate(26 -16) rotate({head:.1f})">'
        f'<path d="M-4 -14 Q-16 -64 -38 -74 Q-4 -66 10 -16 Z" fill="url(#{uid}_horn)" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M12 -14 Q32 -66 10 -78 Q42 -66 26 -10 Z" fill="url(#{uid}_horn)" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="-12" cy="-42" r="3.5" fill="#c43422" stroke="#f5d988" stroke-width="1.4"/>'
        f'<circle cx="22" cy="-42" r="3.5" fill="#c43422" stroke="#f5d988" stroke-width="1.4"/>'
        f'<g transform="rotate({ear_flick:.1f} -10 -2)">'
        f'<path d="M-12 -8 Q-36 -14 -40 4 Q-22 14 -8 6 Z" fill="#e6dac2" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M-14 -2 Q-30 -4 -32 4 Q-20 8 -12 4 Z" fill="#d8b49c" opacity="0.65"/>'
        f'</g>'
        f'<path d="M-16 -14 Q14 -28 42 -6 Q52 12 36 28 Q12 32 -14 16 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="4.2"/>'
        f'<ellipse cx="38" cy="14" rx="11" ry="12" fill="#d8c0a8" stroke="{INK}" stroke-width="2.6"/>'
        f'<ellipse cx="41" cy="10" rx="3.2" ry="2.2" fill="{INK_SOFT}"/>'
        f'<path d="M28 22 Q38 26 46 21" fill="none" stroke="{INK_SOFT}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<line x1="6" y1="-16" x2="22" y2="-12" stroke="#8a7a68" stroke-width="2.4" stroke-linecap="round"/>'
        f'<line x1="6" y1="-11" x2="22" y2="-7" stroke="#8a7a68" stroke-width="2.4" stroke-linecap="round"/>'
        f'<line x1="6" y1="-6" x2="22" y2="-2" stroke="#8a7a68" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="14" cy="-9" r="3" fill="#c43422"/>'
        f'<ellipse cx="14" cy="4" rx="7.5" ry="5.2" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="15.5" cy="4" r="3.8" fill="#5c361a"/>'
        f'<circle cx="16.2" cy="4" r="2" fill="{INK}"/>'
        f'<circle cx="17.4" cy="2.6" r="1.2" fill="{HIGHLIGHT}"/>'
        f'<path d="M5 -2 Q15 -6 24 0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
        f'</g></g>'
    )
    return defs, "".join(p)


def _build_cow(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    *,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Gentle Vrindavan Cow (Gau Mata) with 2-segment legs, dappled coat, marigold garland & devotional cloth."""
    ff_rot = (fleg * 0.72 - 10.0) if far_fleg is None else far_fleg
    fh_rot = (hleg * 0.72 + 10.0) if far_hleg is None else far_hleg

    defs = (
        f'<linearGradient id="{uid}_coat" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f6eedc"/><stop offset="60%" stop-color="#ede2cc"/><stop offset="100%" stop-color="#d4c4a8"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_coat_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#e0d4bc"/><stop offset="100%" stop-color="#c2b296"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_patch" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#c8864c"/><stop offset="100%" stop-color="#965a2c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_cloth" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#d85a26"/><stop offset="100%" stop-color="#9c2c16"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="100%" stop-color="#c48a2a"/>'
        f'</linearGradient>'
    )
    p: List[str] = []

    def _cow_leg(x: float, rot: float, vel: float, fill_ref: str, is_front: bool) -> str:
        knee, foot = _quad_limb_angles(rot, vel, is_front=is_front, is_heavy=False)
        return (
            f'<g transform="rotate({rot:.1f} {x} 30)">'
            # Upper leg
            f'<path d="M{x-12} 26 L{x-10} 72 L{x+10} 72 L{x+12} 26 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            # Rounded knee cap
            f'<ellipse cx="{x}" cy="72" rx="9.5" ry="6" fill="{fill_ref}" stroke="{INK}" stroke-width="2.4"/>'
            # Nested lower cannon rotating at knee
            f'<g transform="rotate({knee:.1f} {x} 72)">'
            f'<path d="M{x-9} 72 L{x-8} 106 L{x+8} 106 L{x+9} 72 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{x-9} 98 Q{x} 102 {x+9} 98" fill="none" stroke="url(#{uid}_gold)" stroke-width="3.8"/>'
            # Hinged cloven hoof
            f'<g transform="rotate({foot:.1f} {x} 106)">'
            f'<path d="M{x-10} 106 L{x-11} 118 L{x-1} 118 L{x} 111 L{x+1} 118 L{x+11} 118 L{x+10} 106 Z" '
            f'fill="#543c2a" stroke="{INK}" stroke-width="2.4"/>'
            f'</g></g></g>'
        )

    # 1) Graceful tail with phase-lagged tuft wave
    tail_tip = tail * 0.45 + 9.0 * math.sin(phase_u * 4.0 * math.pi - 0.8)
    p.append(
        f'<g transform="rotate({tail:.1f} -86 6)">'
        f'<path d="M-86 6 Q-120 34 -112 72" fill="none" stroke="#e2d5bc" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M-86 6 Q-120 34 -112 72" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<g transform="rotate({tail_tip:.1f} -109 68)">'
        f'<path d="M-112 68 Q-124 88 -110 96 Q-98 88 -106 68 Z" fill="#8e5e34" stroke="{INK}" stroke-width="2.4"/>'
        f'</g></g>'
    )

    # 2) Contralateral far legs
    p.append(_cow_leg(-40, fh_rot, far_hvel, f"url(#{uid}_coat_far)", False))
    p.append(_cow_leg(36, ff_rot, far_fvel, f"url(#{uid}_coat_far)", True))

    # 3) Gentle cow body, dappled patches, soft hump, dewlap & near 2-segment legs
    p.append(
        f'<ellipse cx="0" cy="6" rx="88" ry="48" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="4.2"/>'
        f'<ellipse cx="-24" cy="-6" rx="28" ry="19" fill="url(#{uid}_patch)" opacity="0.78"/>'
        f'<ellipse cx="32" cy="14" rx="18" ry="12" fill="url(#{uid}_patch)" opacity="0.65"/>'
        f'<ellipse cx="-54" cy="14" rx="14" ry="10" fill="url(#{uid}_patch)" opacity="0.6"/>'
        f'<path d="M16 -34 Q38 -62 60 -32 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M52 22 Q70 36 60 48 Q46 40 38 30 Z" fill="#f0e6d2" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M-36 44 Q-20 62 -4 46 Z" fill="#e6c6b0" stroke="{INK}" stroke-width="2.4"/>'
    )
    p.append(_cow_leg(-56, hleg, hvel, f"url(#{uid}_coat)", False))
    p.append(_cow_leg(50, fleg, fvel, f"url(#{uid}_coat)", True))

    # 4) Saffron-crimson devotional cloth + marigold garland + brass bell
    tassels = "".join(
        f'<line x1="{-34 + i*16}" y1="18" x2="{-34 + i*16}" y2="28" stroke="#e8b84c" stroke-width="2.2"/>'
        f'<circle cx="{-34 + i*16}" cy="30" r="3.6" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.5"/>'
        for i in range(5)
    )
    marigolds = "".join(
        f'<circle cx="{46 + i*6}" cy="{-24 + i*11}" r="6.2" fill="{"#e88c28" if i % 2 == 0 else "#f2b838"}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="{46 + i*6}" cy="{-24 + i*11}" r="2.2" fill="#c43422"/>'
        for i in range(5)
    )
    p.append(
        f'<path d="M-44 -34 L38 -34 L34 14 Q-2 30 -38 14 Z" fill="url(#{uid}_cloth)" stroke="#f0c45c" stroke-width="4"/>'
        f'<path d="M-36 -26 L30 -26 L26 8 Q-2 22 -30 8 Z" fill="none" stroke="#f6dc8a" stroke-width="1.8" stroke-dasharray="5 4"/>'
        f'<circle cx="-3" cy="-8" r="7" fill="#f2cf78" stroke="{INK_SOFT}" stroke-width="1.6"/>'
        f'<circle cx="-3" cy="-8" r="3" fill="#c43422"/>'
        f'{tassels}'
        f'{marigolds}'
        f'<path d="M68 24 L78 24 L80 34 L66 34 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="73" cy="36" r="2.6" fill="#9e681e"/>'
    )

    # 5) Articulated neck & gentle expressive head with gilded horns, living ear & tilak
    ear_flick = -head * 0.25 + 6.0 * math.sin(phase_u * 4.0 * math.pi + 0.6)
    p.append(
        f'<g transform="translate(74 -14) rotate({neck:.1f})">'
        f'<path d="M-18 16 Q6 -18 30 -22 L38 6 Q16 24 -12 26 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="3.8"/>'
        f'<g transform="translate(22 -12) rotate({head:.1f})">'
        f'<path d="M-2 -14 Q-10 -46 -26 -50 Q-2 -44 8 -14 Z" fill="#cca056" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M10 -14 Q22 -48 6 -54 Q30 -46 20 -10 Z" fill="#d8aa5c" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle cx="-22" cy="-48" r="3.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="10" cy="-52" r="3.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.5"/>'
        f'<g transform="rotate({ear_flick:.1f} -10 -2)">'
        f'<path d="M-10 -6 Q-34 -8 -36 10 Q-18 18 -6 6 Z" fill="#e6dac2" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M-12 0 Q-28 0 -28 10 Q-16 12 -10 4 Z" fill="#dfb8a2" opacity="0.65"/>'
        f'</g>'
        f'<path d="M-14 -12 Q12 -24 38 -4 Q46 12 32 24 Q10 28 -12 14 Z" fill="url(#{uid}_coat)" stroke="{INK}" stroke-width="3.8"/>'
        f'<ellipse cx="34" cy="12" rx="10" ry="10.5" fill="#e4c2ae" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="37" cy="9" rx="2.8" ry="2" fill="{INK_SOFT}"/>'
        f'<path d="M26 19 Q34 23 41 18" fill="none" stroke="{INK_SOFT}" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M12 -14 L14 -4 L16 -14" fill="none" stroke="#c43422" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="14" cy="-9" r="2.2" fill="#f2cf78"/>'
        f'<ellipse cx="14" cy="3" rx="7.5" ry="5.5" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="15.5" cy="3" r="4" fill="#5e3a1e"/>'
        f'<circle cx="16.2" cy="3" r="2.1" fill="{INK}"/>'
        f'<circle cx="17.5" cy="1.4" r="1.4" fill="{HIGHLIGHT}"/>'
        f'<path d="M6 -3 Q15 -7 23 -1" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
        f'</g></g>'
    )
    return defs, "".join(p)


def _build_lion(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    *,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Devi's Golden Simha Lion with 2-segment muscular legs/paws, fluttering sculpted mane & crimson saddlecloth."""
    ff_rot = (fleg * 0.72 - 12.0) if far_fleg is None else far_fleg
    fh_rot = (hleg * 0.72 + 12.0) if far_hleg is None else far_hleg

    defs = (
        f'<linearGradient id="{uid}_fur" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f0c05e"/><stop offset="58%" stop-color="#da9b3a"/><stop offset="100%" stop-color="#b47422"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_fur_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#c88a32"/><stop offset="100%" stop-color="#9c621c"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_mane" cx="45%" cy="40%" r="60%">'
        f'<stop offset="0%" stop-color="#b86026"/><stop offset="60%" stop-color="#8c421c"/><stop offset="100%" stop-color="#5c2812"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_cloth" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#c83822"/><stop offset="100%" stop-color="#861c12"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="50%" stop-color="#daa038"/><stop offset="100%" stop-color="#9e681e"/>'
        f'</linearGradient>'
    )
    p: List[str] = []

    def _lion_leg(x: float, rot: float, vel: float, fill_ref: str, is_front: bool) -> str:
        knee, foot = _quad_limb_angles(rot, vel, is_front=is_front, is_heavy=False)
        return (
            f'<g transform="rotate({rot:.1f} {x} 34)">'
            # Upper muscular thigh / arm
            f'<path d="M{x-17} 30 Q{x-20} 58 {x-13} 84 L{x+13} 84 Q{x+18} 56 {x+15} 30 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.8"/>'
            # Rounded knee / elbow joint cap
            f'<circle cx="{x}" cy="84" r="13" fill="{fill_ref}" stroke="{INK}" stroke-width="2.8"/>'
            # Nested lower forearm / shin rotating at knee
            f'<g transform="rotate({knee:.1f} {x} 84)">'
            f'<path d="M{x-12} 84 L{x-13} 118 Q{x} 124 {x+15} 118 L{x+12} 84 Z" '
            f'fill="{fill_ref}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M{x-12} 108 Q{x} 112 {x+14} 108" fill="none" stroke="url(#{uid}_gold)" stroke-width="4.2"/>'
            # Hinged clawed paw
            f'<g transform="rotate({foot:.1f} {x+2} 118)">'
            f'<ellipse cx="{x+4}" cy="122" rx="16" ry="9" fill="{fill_ref}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M{x-4} 126 L{x-6} 134 M{x+4} 128 L{x+4} 135 M{x+12} 126 L{x+16} 133" '
            f'fill="none" stroke="#f4e6c8" stroke-width="3" stroke-linecap="round"/>'
            f'</g></g></g>'
        )

    # 1) Lashing tufted tail with secondary whip follow-through
    tail_tip = tail * 0.48 + 12.0 * math.sin(phase_u * 4.0 * math.pi - 1.0)
    p.append(
        f'<g transform="rotate({tail:.1f} -98 4)">'
        f'<path d="M-98 4 Q-148 -30 -142 18 Q-138 36 -156 26" fill="none" stroke="#da9b3a" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M-98 4 Q-148 -30 -142 18 Q-138 36 -156 26" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
        f'<g transform="rotate({tail_tip:.1f} -152 28)">'
        f'<path d="M-150 24 Q-174 12 -176 32 Q-160 44 -146 32 Z" fill="url(#{uid}_mane)" stroke="{INK}" stroke-width="2.8"/>'
        f'</g></g>'
    )

    # 2) Contralateral far legs
    p.append(_lion_leg(-50, fh_rot, far_hvel, f"url(#{uid}_fur_far)", False))
    p.append(_lion_leg(44, ff_rot, far_fvel, f"url(#{uid}_fur_far)", True))

    # 3) Athletic muscular golden torso + near 2-segment legs
    p.append(
        f'<ellipse cx="0" cy="8" rx="100" ry="50" fill="url(#{uid}_fur)" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-78 32 Q-4 58 76 28 Q42 62 -48 58 Z" fill="#f3d488" opacity="0.55"/>'
        f'<path d="M-46 -18 Q-28 4 -42 26" fill="none" stroke="#9e621c" stroke-width="2.6" opacity="0.55"/>'
        f'<path d="M46 -20 Q62 2 48 24" fill="none" stroke="#9e621c" stroke-width="2.6" opacity="0.55"/>'
    )
    p.append(_lion_leg(-70, hleg, hvel, f"url(#{uid}_fur)", False))
    p.append(_lion_leg(58, fleg, fvel, f"url(#{uid}_fur)", True))

    # 4) Devi's Crimson-Gold Saddlecloth + chest sun-medallion
    tassels = "".join(
        f'<line x1="{-44 + i*18}" y1="22" x2="{-44 + i*18}" y2="33" stroke="#e8b84c" stroke-width="2.2"/>'
        f'<circle cx="{-44 + i*18}" cy="35" r="3.8" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.5"/>'
        for i in range(5)
    )
    p.append(
        f'<path d="M-58 -36 L38 -36 L32 18 Q-10 36 -52 18 Z" fill="url(#{uid}_cloth)" stroke="#f0c45c" stroke-width="4.5"/>'
        f'<path d="M-50 -28 L30 -28 L24 12 Q-10 26 -44 12 Z" fill="none" stroke="#f6dc8a" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<polygon points="-10,-18 2,-6 -10,6 -22,-6" fill="#f2cf78" stroke="{INK_SOFT}" stroke-width="1.6"/>'
        f'<circle cx="-10" cy="-6" r="3.8" fill="#c43422"/>'
        f'{tassels}'
        f'<path d="M38 -26 Q72 2 62 34" fill="none" stroke="#e8b84c" stroke-width="5.5" stroke-linecap="round"/>'
        f'<circle cx="64" cy="12" r="8" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="64" cy="12" r="3.5" fill="#c43422"/>'
    )

    # 5) Articulated neck + fluttering multi-layered mane + reactive ears + regal fierce head
    mane_flutter = -neck * 0.22 + 5.5 * math.sin(phase_u * 6.0 * math.pi)
    mane_scale = 1.0 + 0.03 * math.sin(phase_u * 4.0 * math.pi + 0.7)
    ear_pin = -neck * 0.20 + 4.0 * math.sin(phase_u * 4.0 * math.pi)
    mane_tufts = "".join(
        f'<path d="M{6 + 44*math.cos(math.radians(a)):.1f} {44*math.sin(math.radians(a)):.1f} '
        f'Q{6 + 68*math.cos(math.radians(a + 12)):.1f} {68*math.sin(math.radians(a + 12)):.1f} '
        f'{6 + 46*math.cos(math.radians(a + 26)):.1f} {46*math.sin(math.radians(a + 26)):.1f} Z" '
        f'fill="{"#7a3616" if i % 2 == 0 else "#9e4c20"}" stroke="{INK}" stroke-width="2.6"/>'
        for i, a in enumerate(range(0, 360, 30))
    )
    inner_tufts = "".join(
        f'<path d="M{10 + 30*math.cos(math.radians(a)):.1f} {30*math.sin(math.radians(a)):.1f} '
        f'Q{10 + 48*math.cos(math.radians(a + 18)):.1f} {48*math.sin(math.radians(a + 18)):.1f} '
        f'{10 + 32*math.cos(math.radians(a + 36)):.1f} {32*math.sin(math.radians(a + 36)):.1f} Z" '
        f'fill="#b66024" stroke="{INK_SOFT}" stroke-width="1.8" opacity="0.85"/>'
        for a in range(15, 375, 45)
    )
    p.append(
        f'<g transform="translate(82 -14) rotate({neck:.1f})">'
        f'<g transform="rotate({head:.1f} 10 0)">'
        f'<g transform="translate(6 0) rotate({mane_flutter:.1f}) scale({mane_scale:.3f}) translate(-6 0)">'
        f'{mane_tufts}'
        f'<circle cx="6" cy="0" r="52" fill="url(#{uid}_mane)" stroke="{INK}" stroke-width="4.2"/>'
        f'{inner_tufts}'
        f'</g>'
        f'<g transform="rotate({ear_pin:.1f} 6 -33)">'
        f'<circle cx="-12" cy="-32" r="11" fill="#e4a848" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="-12" cy="-32" r="5" fill="#9c5826"/>'
        f'<circle cx="24" cy="-34" r="11" fill="#e4a848" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="24" cy="-34" r="5" fill="#9c5826"/>'
        f'</g>'
        f'<circle cx="18" cy="0" r="34" fill="url(#{uid}_fur)" stroke="{INK}" stroke-width="4"/>'
        f'<ellipse cx="34" cy="12" rx="18" ry="14" fill="#f3d68c" stroke="{INK}" stroke-width="3"/>'
        f'<polygon points="36,2 48,2 42,10" fill="#6e2e1c" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M24 18 Q36 28 48 18 Q44 30 34 30 Q26 30 24 18 Z" fill="#7c2218" stroke="{INK}" stroke-width="2.4"/>'
        f'<polygon points="29,19 32,26 35,19" fill="#f6eedc" stroke="{INK}" stroke-width="1.2"/>'
        f'<polygon points="41,19 44,26 47,19" fill="#f6eedc" stroke="{INK}" stroke-width="1.2"/>'
        f'<line x1="40" y1="12" x2="58" y2="8" stroke="{INK_SOFT}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<line x1="40" y1="15" x2="58" y2="16" stroke="{INK_SOFT}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<polygon points="16,-28 24,-18 16,-12 8,-18" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="16" cy="-19" r="3" fill="#c43422"/>'
        f'<ellipse cx="26" cy="-8" rx="8" ry="5.5" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="27.5" cy="-8" r="4" fill="#d48018"/>'
        f'<circle cx="28" cy="-8" r="2.2" fill="{INK}"/>'
        f'<circle cx="29.4" cy="-9.5" r="1.3" fill="{HIGHLIGHT}"/>'
        f'<path d="M16 -15 Q26 -19 36 -11" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
        f'</g></g>'
    )
    return defs, "".join(p)


def _build_war_steed(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    *,
    rearing: bool = False,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
    horse_dy: float = 0.0,
    horse_pitch_deg: float = 0.0,
    horse_scale_x: float = 1.0,
    horse_scale_y: float = 1.0,
) -> str:
    """Shared studio-grade golden-white war steed with anatomical 2-segment Bezier legs & decoupled gallop suspension."""
    tx, ty, tilt = (116.0, -14.0, -8.0) if rearing else (115.0, -6.0, 0.0)
    ff_rot = (fleg * 0.72 - 12.0) if far_fleg is None else far_fleg
    fh_rot = (hleg * 0.72 + 12.0) if far_hleg is None else far_hleg

    def _bezier_equine_leg(
        x0: float,
        y0: float,
        a1_deg: float,
        a2_deg: float,
        hoof_deg: float,
        l1: float,
        l2: float,
        w_top_f: float,
        w_top_r: float,
        w_mid_f: float,
        w_mid_r: float,
        w_bot_f: float,
        w_bot_r: float,
        fill_hex: str,
        is_far: bool,
    ) -> str:
        """Render a continuous fill-first tapered Bezier 2-segment equine leg with outer-only contour & sloped hoof."""
        r1 = math.radians(a1_deg)
        r2 = math.radians(a2_deg)
        # Joint (knee/hock) and fetlock coordinates in horse-local space
        kx = x0 - l1 * math.sin(r1)
        ky = y0 + l1 * math.cos(r1)
        fx = kx - l2 * math.sin(r2)
        fy = ky + l2 * math.cos(r2)

        # Front (+x at rest) unit normals for upper, lower, and bisected joint
        n1x, n1y = math.cos(r1), math.sin(r1)
        n2x, n2y = math.cos(r2), math.sin(r2)
        bmx, bmy = n1x + n2x, n1y + n2y
        bmag = math.hypot(bmx, bmy)
        if bmag < 1e-4:
            nmx, nmy = n1x, n1y
        else:
            nmx, nmy = bmx / bmag, bmy / bmag

        # Silhouette control points along front (f) and rear (r) edges
        tfx, tfy = x0 + n1x * w_top_f, y0 + n1y * w_top_f
        trx, try_ = x0 - n1x * w_top_r, y0 - n1y * w_top_r

        # Upper-segment muscular midpoint (tapered forearm / gaskin)
        m1x, m1y = 0.5 * (x0 + kx), 0.5 * (y0 + ky)
        u_mid_f = 0.52 * w_top_f + 0.48 * w_mid_f + 0.9
        u_mid_r = 0.56 * w_top_r + 0.44 * w_mid_r + 1.4
        m1fx, m1fy = m1x + n1x * u_mid_f, m1y + n1y * u_mid_f
        m1rx, m1ry = m1x - n1x * u_mid_r, m1y - n1y * u_mid_r

        # Knee / hock joint silhouette points
        kfx, kfy = kx + nmx * w_mid_f, ky + nmy * w_mid_f
        krx, kry = kx - nmx * w_mid_r, ky - nmy * w_mid_r

        # Lower-segment slender cannon midpoint
        m2x, m2y = 0.5 * (kx + fx), 0.5 * (ky + fy)
        l_mid_f = 0.45 * w_mid_f + 0.55 * w_bot_f - 0.3
        l_mid_r = 0.45 * w_mid_r + 0.55 * w_bot_r - 0.3
        m2fx, m2fy = m2x + n2x * l_mid_f, m2y + n2y * l_mid_f
        m2rx, m2ry = m2x - n2x * l_mid_r, m2y - n2y * l_mid_r

        # Fetlock base points
        bfx, bfy = fx + n2x * w_bot_f, fy + n2y * w_bot_f
        brx, bry = fx - n2x * w_bot_r, fy - n2y * w_bot_r

        # Fill-first continuous silhouette (zero internal hinge lines or ball-joint rings)
        fill_d = (
            f"M{tfx:.1f} {tfy:.1f} "
            f"Q{m1fx:.1f} {m1fy:.1f} {kfx:.1f} {kfy:.1f} "
            f"Q{m2fx:.1f} {m2fy:.1f} {bfx:.1f} {bfy:.1f} "
            f"L{brx:.1f} {bry:.1f} "
            f"Q{m2rx:.1f} {m2ry:.1f} {krx:.1f} {kry:.1f} "
            f"Q{m1rx:.1f} {m1ry:.1f} {trx:.1f} {try_:.1f} Z"
        )
        # Outer-only contour strokes (front edge & rear edge, never crossing the joint)
        front_edge_d = (
            f"M{tfx:.1f} {tfy:.1f} "
            f"Q{m1fx:.1f} {m1fy:.1f} {kfx:.1f} {kfy:.1f} "
            f"Q{m2fx:.1f} {m2fy:.1f} {bfx:.1f} {bfy:.1f}"
        )
        rear_edge_d = (
            f"M{trx:.1f} {try_:.1f} "
            f"Q{m1rx:.1f} {m1ry:.1f} {krx:.1f} {kry:.1f} "
            f"Q{m2rx:.1f} {m2ry:.1f} {brx:.1f} {bry:.1f}"
        )

        # Gold fetlock ornament on near legs
        anklet = ""
        if not is_far:
            ax = kx - (l2 - 6.0) * math.sin(r2)
            ay = ky + (l2 - 6.0) * math.cos(r2)
            anklet = (
                f'<line x1="{ax - n2x * (w_bot_r + 0.6):.1f}" y1="{ay - n2y * (w_bot_r + 0.6):.1f}" '
                f'x2="{ax + n2x * (w_bot_f + 0.6):.1f}" y2="{ay + n2y * (w_bot_f + 0.6):.1f}" '
                f'stroke="url(#{uid}_gold)" stroke-width="3.6" stroke-linecap="round"/>'
            )

        # Sloped trapezoidal equine hoof rotating at fetlock/pastern
        hoof_abs = a2_deg + hoof_deg
        hoof_svg = (
            f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({hoof_abs:.1f})">'
            f'<path d="M-4.6 -1.0 L-5.6 9.8 L8.4 9.8 L5.0 -1.0 Z" '
            f'fill="#4d3422" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<line x1="-3.5" y1="8.2" x2="6.8" y2="8.2" stroke="#7c5638" stroke-width="1.4" opacity="0.7"/>'
            f'</g>'
        )

        return (
            f'<g>'
            f'<path d="{fill_d}" fill="{fill_hex}" stroke="none"/>'
            f'<path d="{front_edge_d}" fill="none" stroke="{INK}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{rear_edge_d}" fill="none" stroke="{INK}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
            f'{anklet}{hoof_svg}'
            f'</g>'
        )

    def _horse_leg_hind(x: float, rot: float, vel: float, fill_hex: str, is_far: bool) -> str:
        hock_deg, hoof_deg = _equine_limb_angles(rot, vel, is_front=False)
        a1 = rot + 14.0
        a2 = a1 + hock_deg
        return _bezier_equine_leg(
            x, 18.0, a1, a2, hoof_deg,
            l1=38.0, l2=34.0,
            w_top_f=11.0, w_top_r=12.2,
            w_mid_f=5.8, w_mid_r=7.6,
            w_bot_f=4.4, w_bot_r=4.6,
            fill_hex=fill_hex, is_far=is_far,
        )

    def _horse_leg_front(x: float, rot: float, vel: float, fill_hex: str, is_far: bool) -> str:
        carpus_deg, hoof_deg = _equine_limb_angles(rot, vel, is_front=True)
        base_ang = -22.0 if rearing else -10.0
        extra_bend = 16.0 if rearing else 0.0
        a1 = rot + base_ang
        a2 = a1 + carpus_deg + extra_bend
        return _bezier_equine_leg(
            x, 14.0, a1, a2, hoof_deg,
            l1=38.0, l2=36.0,
            w_top_f=9.2, w_top_r=10.2,
            w_mid_f=6.0, w_mid_r=5.6,
            w_bot_f=4.3, w_bot_r=4.5,
            fill_hex=fill_hex, is_far=is_far,
        )

    # Phase-staggered fluttering mane locks
    mane_locks = "".join(
        f'<g transform="rotate({-neck * 0.18 + 8.0 * math.sin(phase_u * 6.0 * math.pi - i * 0.7):.1f} {-8 - i*2} {-10 - i*10})">'
        f'<path d="M{-6 - i*2} {-6 - i*10} Q{-24 - i*3} {-16 - i*10} {-10 - i*1} {-24 - i*9} Z" '
        f'fill="{"#d89c36" if i % 2 == 0 else "#e8bc54"}" stroke="{INK}" stroke-width="2.2"/>'
        f'</g>'
        for i in range(4)
    )
    tail_wave = tail * 0.40 + 10.0 * math.sin(phase_u * 6.0 * math.pi - 0.9)
    ear_swivel = -head * 0.25 + 5.0 * math.sin(phase_u * 4.0 * math.pi)
    return (
        f'<g transform="translate({tx:.1f} {ty + horse_dy:.1f}) rotate({tilt + horse_pitch_deg:.1f})">'
        # Flowing golden tail with secondary wave
        f'<g transform="rotate({tail:.1f} -56 -2)">'
        f'<path d="M-56 -2 Q-80 -12 -86 14 Q-70 12 -54 8 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.8"/>'
        f'<g transform="rotate({tail_wave:.1f} -78 10)">'
        f'<path d="M-72 4 Q-96 -2 -104 26 Q-84 18 -72 34 Q-66 20 -68 10 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M-74 6 Q-90 4 -94 22" fill="none" stroke="#f6df98" stroke-width="2.4" stroke-linecap="round"/>'
        f'</g></g>'
        # Contralateral far 2-segment Bezier legs
        + _horse_leg_hind(-26.0, fh_rot, far_hvel, "#d8c8a8", True)
        + _horse_leg_front(28.0, ff_rot, far_fvel, "#dfd0b2", True)
        # Muscular equine torso with 4-beat gallop stretch/squash (scaleX(1.06) scaleY(0.96) on extended airborne reach)
        + f'<g transform="scale({horse_scale_x:.3f} {horse_scale_y:.3f})">'
        f'<ellipse cx="0" cy="4" rx="64" ry="33" fill="url(#{uid}_horse)" stroke="{INK}" stroke-width="4.4"/>'
        f'<path d="M-46 20 Q0 38 46 18 Q24 38 -28 36 Z" fill="#ccb894" opacity="0.5"/>'
        f'</g>'
        # Near 2-segment Bezier legs
        + _horse_leg_hind(-40.0, hleg, hvel, "#eee2c8", False)
        + _horse_leg_front(38.0, fleg, fvel, "#f3e8d2", False)
        # Saddlecloth & breastplate following torso stretch
        + f'<g transform="scale({horse_scale_x:.3f} {horse_scale_y:.3f})">'
        f'<path d="M-32 -24 L30 -24 L24 20 Q0 32 -26 20 Z" fill="url(#{uid}_chariot_red)" stroke="#e8b84c" stroke-width="4"/>'
        f'<path d="M-24 -18 L22 -18 L18 14 Q0 24 -18 14 Z" fill="none" stroke="#f6dc8a" stroke-width="1.8" stroke-dasharray="5 4"/>'
        f'<circle cx="0" cy="-2" r="6" fill="url(#{uid}_gold)" stroke="{INK_SOFT}" stroke-width="1.5"/>'
        f'<path d="M34 -18 Q58 2 40 26" fill="none" stroke="url(#{uid}_gold)" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="46" cy="4" r="6.5" fill="#c43422" stroke="#f5d988" stroke-width="2"/>'
        f'</g>'
        # Articulated arched neck + fluttering mane + sculpted expressive head
        f'<g transform="translate(46 -12) rotate({neck:.1f})">'
        f'{mane_locks}'
        f'<path d="M-14 14 Q4 -26 18 -50 L48 -40 L34 -14 Q18 10 12 20 Z" fill="url(#{uid}_horse)" stroke="{INK}" stroke-width="4"/>'
        f'<g transform="translate(36 -40) rotate({head:.1f})">'
        f'<path d="M-4 -14 Q-12 -36 4 -40 Q10 -26 4 -12 Z" fill="#c43822" stroke="#f2cf78" stroke-width="2"/>'
        f'<g transform="rotate({ear_swivel:.1f} -4 -10)">'
        f'<path d="M-10 -10 L-4 -28 L6 -10 Z" fill="#e6d6b6" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M-6 -12 L-3 -22 L2 -12 Z" fill="#d8b69e" opacity="0.65"/>'
        f'</g>'
        f'<path d="M-14 -12 L28 -4 Q34 4 24 16 L-12 12 Z" fill="url(#{uid}_horse)" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M18 -6 L14 14 M-4 -12 L-8 12" fill="none" stroke="#b8341e" stroke-width="3"/>'
        f'<line x1="18" y1="12" x2="-14" y2="20" stroke="#d89c36" stroke-width="3.2"/>'
        f'<circle cx="16" cy="11" r="3.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.4"/>'
        f'<ellipse cx="4" cy="-2" rx="6" ry="4.4" fill="{HIGHLIGHT}" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="5.2" cy="-2" r="2.8" fill="#5c361a"/>'
        f'<circle cx="5.8" cy="-2" r="1.5" fill="{INK}"/>'
        f'<circle cx="6.8" cy="-3.2" r="1" fill="{HIGHLIGHT}"/>'
        f'<ellipse cx="22" cy="5" rx="3" ry="2.2" fill="#8c2c1a"/>'
        f'</g></g></g>'
    )


def _build_chariot(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    wrot: float,
    *,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
    horse_dy: float = 0.0,
    horse_pitch_deg: float = 0.0,
    horse_scale_x: float = 1.0,
    horse_scale_y: float = 1.0,
    layer: str = "full",
) -> Tuple[str, str]:
    """Royal War Chariot (Ratha) with split back/front depth layering, 12-spoke brass wheel, dhwaja banner & 2-segment steed."""
    defs = (
        f'<linearGradient id="{uid}_chariot_red" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#c84024"/><stop offset="58%" stop-color="#a6301a"/><stop offset="100%" stop-color="#761e10"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_chariot_inner" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#7c2414"/><stop offset="65%" stop-color="#5a180e"/><stop offset="100%" stop-color="#3c120a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="52%" stop-color="#daa038"/><stop offset="100%" stop-color="#9e681e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold_far" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#c49442"/><stop offset="100%" stop-color="#78501a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_horse" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f6eedc"/><stop offset="62%" stop-color="#ede0c6"/><stop offset="100%" stop-color="#d2c0a0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_wood" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#8c5c32"/><stop offset="100%" stop-color="#5a381c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_banner" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#d84a22"/><stop offset="100%" stop-color="#a42814"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_dust" cx="46%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="#e4c38e" stop-opacity="0.72"/>'
        f'<stop offset="56%" stop-color="#c99b5e" stop-opacity="0.44"/>'
        f'<stop offset="100%" stop-color="#a67642" stop-opacity="0.0"/>'
        f'</radialGradient>'
    )
    back_p: List[str] = []
    front_p: List[str] = []

    # Warm-ochre Kurukshetra hoof dust puff kinematics (scaled by gallop speed & stride phase)
    gallop_vel = math.hypot(fvel, hvel) + 0.5 * math.hypot(far_fvel, far_hvel)
    dust_scale = max(0.42, min(1.18, 0.42 + gallop_vel / 360.0))
    stride_phi = (phase_u * CHARIOT_GALLOP_STRIDES) % 1.0

    def _dust_puff_svg(
        base_x: float,
        base_y: float,
        rx0: float,
        ry0: float,
        phase_off: float,
        drift_x: float,
        base_op: float,
    ) -> str:
        p_u = (stride_phi + phase_off) % 1.0
        life = 0.45 + 0.55 * math.sin(math.pi * p_u)
        px = base_x + drift_x * p_u * dust_scale
        py = base_y - 4.5 * p_u * dust_scale
        rx = rx0 * dust_scale * (0.78 + 0.36 * p_u)
        ry = ry0 * dust_scale * (0.76 + 0.34 * p_u)
        op = min(0.82, base_op * life * (0.72 + 0.28 * dust_scale))
        return (
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="url(#{uid}_dust)" opacity="{op:.2f}"/>'
        )

    # ---- BACK LAYER: far wheel, dhwaja banner, quiver, recessed interior wall + floorboard, far rail, yoke, reins, steed ----
    if layer in ("full", "back"):
        # 1) Darkened far wheel behind the chariot axle
        far_spokes = "".join(
            f'<line x1="0" y1="-50" x2="0" y2="50" stroke="#5c3a1e" stroke-width="5" transform="rotate({i*30 + wrot:.1f})"/>'
            f'<line x1="0" y1="-50" x2="0" y2="50" stroke="#a67c34" stroke-width="1.8" transform="rotate({i*30 + wrot:.1f})"/>'
            for i in range(6)
        )
        back_p.append(
            f'<g transform="translate(-84 32) scale(0.92)">'
            f'<circle cx="0" cy="0" r="53" fill="none" stroke="{INK}" stroke-width="9"/>'
            f'<circle cx="0" cy="0" r="50" fill="none" stroke="url(#{uid}_gold_far)" stroke-width="4.5"/>'
            f'{far_spokes}'
            f'<circle cx="0" cy="0" r="11" fill="url(#{uid}_gold_far)" stroke="{INK}" stroke-width="2.6"/>'
            f'</g>'
        )

        # 2) Dynamically waving royal dhwaja war banner & rear arrow quiver
        b_phase = phase_u * 6.0 * math.pi + wrot * 0.03
        w1 = 6.5 * math.sin(b_phase)
        w2 = 9.0 * math.sin(b_phase - 1.4)
        back_p.append(
            f'<line x1="-144" y1="-72" x2="-152" y2="-142" stroke="url(#{uid}_wood)" stroke-width="5.5" stroke-linecap="round"/>'
            f'<polygon points="-152,-156 -158,-140 -146,-140" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M-152 -138 Q-184 {-134 + w1:.1f} -216 {-122 + w2:.1f} L-198 {-112 + w1*0.6:.1f} '
            f'L-214 {-100 + w2:.1f} Q-184 {-102 + w1:.1f} -148 -106 Z" '
            f'fill="url(#{uid}_banner)" stroke="#f0c45c" stroke-width="3"/>'
            f'<circle cx="-178" cy="{-116 + w1*0.55:.1f}" r="8" fill="url(#{uid}_gold)" stroke="{INK_SOFT}" stroke-width="1.6"/>'
            f'<path d="M-156 -66 L-142 -66 L-146 -22 L-160 -22 Z" fill="url(#{uid}_wood)" stroke="#d89c36" stroke-width="2.4"/>'
            f'<line x1="-152" y1="-66" x2="-156" y2="-84" stroke="#e8c882" stroke-width="2.5"/>'
            f'<line x1="-146" y1="-66" x2="-146" y2="-86" stroke="#e8c882" stroke-width="2.5"/>'
        )

        # 3) Recessed interior back wall + shaded floorboard (y = -74..+14) + far railing
        back_p.append(
            f'<path d="M-158 14 L-26 14 L-38 -74 L-146 -74 Z" fill="url(#{uid}_chariot_inner)" stroke="{INK}" stroke-width="3.6"/>'
            f'<line x1="-148" y1="-44" x2="-36" y2="-44" stroke="#3c140c" stroke-width="2.0" opacity="0.65"/>'
            f'<line x1="-152" y1="-16" x2="-32" y2="-16" stroke="#3c140c" stroke-width="2.0" opacity="0.65"/>'
            # Shaded floorboard deck where rider stands at floorboard socket (-92, +6)
            f'<path d="M-160 14 L-24 14 L-28 2 L-156 2 Z" fill="#4f311a" stroke="{INK}" stroke-width="2.4"/>'
            f'<line x1="-154" y1="8" x2="-30" y2="8" stroke="#6c4526" stroke-width="2.0" opacity="0.75"/>'
            # Far arched railing
            f'<path d="M-148 -74 Q-92 -124 -36 -74" fill="none" stroke="url(#{uid}_gold_far)" stroke-width="6.0" stroke-linecap="round"/>'
            # Yoke pole & reins
            f'<line x1="-22" y1="8" x2="98" y2="-6" stroke="url(#{uid}_wood)" stroke-width="8.5" stroke-linecap="round"/>'
            f'<line x1="-22" y1="8" x2="98" y2="-6" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M-36 -46 Q34 -36 106 -22" fill="none" stroke="#e8b84c" stroke-width="3.2"/>'
        )

        # 3b) Rear warm-ochre kicked-up hoof dust puffs (behind far hooves)
        back_p.append(
            _dust_puff_svg(66.0, 91.0, 22.0, 9.0, 0.10, -26.0, 0.62)
            + _dust_puff_svg(122.0, 92.0, 20.0, 8.0, 0.60, -24.0, 0.56)
        )

        # 4) Galloping Golden-White War Steed (decoupled 4-beat gallop suspension)
        back_p.append(
            _build_war_steed(
                uid, neck, head, fleg, hleg, tail,
                rearing=False, fvel=fvel, hvel=hvel,
                far_fleg=far_fleg, far_hleg=far_hleg,
                far_fvel=far_fvel, far_hvel=far_hvel,
                phase_u=phase_u,
                horse_dy=horse_dy,
                horse_pitch_deg=horse_pitch_deg,
                horse_scale_x=horse_scale_x,
                horse_scale_y=horse_scale_y,
            )
        )

    # ---- FRONT LAYER: near armored crimson-gold box panel, lotus medallion, bumper scroll, handrail lip, 12-spoke near wheel ----
    if layer in ("full", "front"):
        studs = "".join(
            f'<circle cx="{-148 + i*22}" cy="4" r="3" fill="#f5d988" stroke="{INK}" stroke-width="1.2"/>'
            for i in range(6)
        )
        lotus_petals = "".join(
            f'<ellipse cx="{-92 + 10*math.cos(math.radians(a)):.1f}" cy="{-34 + 10*math.sin(math.radians(a)):.1f}" '
            f'rx="4.2" ry="2.2" fill="#f5d988" stroke="{INK_SOFT}" stroke-width="0.9" '
            f'transform="rotate({a} {-92 + 10*math.cos(math.radians(a)):.1f} {-34 + 10*math.sin(math.radians(a)):.1f})"/>'
            for a in range(0, 360, 45)
        )
        front_p.append(
            # Near armored crimson-gold side/front box panel
            f'<path d="M-164 14 L-20 14 L-34 -74 L-150 -74 Z" fill="url(#{uid}_chariot_red)" stroke="#e8b84c" stroke-width="5"/>'
            f'<path d="M-154 -30 L-26 -30" stroke="#f0c45c" stroke-width="4.2"/>'
            f'<path d="M-136 -10 L-48 -10 L-54 -58 L-130 -58 Z" fill="#8a2616" stroke="#e8b84c" stroke-width="3"/>'
            # Lotus medallion
            f'{lotus_petals}'
            f'<circle cx="-92" cy="-34" r="14" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="-92" cy="-34" r="6" fill="#b8341e"/>'
            f'{studs}'
            # Gold front bumper scroll
            f'<path d="M-24 -64 Q-2 -68 2 -46 Q-8 -36 -26 -38" fill="none" stroke="url(#{uid}_gold)" stroke-width="5.5" stroke-linecap="round"/>'
            # Top handrail lip
            f'<path d="M-152 -74 L-32 -74" fill="none" stroke="url(#{uid}_gold)" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M-152 -74 L-32 -74" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" opacity="0.65"/>'
            f'<circle cx="-150" cy="-74" r="5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="-34" cy="-74" r="5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>'
        )

        # 12-Spoke Brass & Teak Near War Wheel with rotating spokes, rim rivets & lotus hub
        spokes = "".join(
            f'<line x1="0" y1="-52" x2="0" y2="52" stroke="#8a5a2c" stroke-width="5.5" transform="rotate({i*30 + wrot:.1f})"/>'
            f'<line x1="0" y1="-52" x2="0" y2="52" stroke="#f0c45c" stroke-width="2.4" transform="rotate({i*30 + wrot:.1f})"/>'
            for i in range(6)
        )
        rivets = "".join(
            f'<circle cx="{48*math.cos(math.radians(i*45 + wrot)):.1f}" cy="{48*math.sin(math.radians(i*45 + wrot)):.1f}" '
            f'r="2.6" fill="#f6dc8a" stroke="{INK}" stroke-width="1.2"/>'
            for i in range(8)
        )
        front_p.append(
            f'<g transform="translate(-92 38)">'
            f'<circle cx="0" cy="0" r="55" fill="none" stroke="{INK}" stroke-width="10"/>'
            f'<circle cx="0" cy="0" r="52" fill="none" stroke="url(#{uid}_gold)" stroke-width="5.5"/>'
            f'<circle cx="0" cy="0" r="44" fill="none" stroke="#7c4e24" stroke-width="3.2"/>'
            f'{spokes}{rivets}'
            f'<circle cx="0" cy="0" r="13" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="0" cy="0" r="5.5" fill="#7c4e24" stroke="{INK}" stroke-width="1.8"/>'
            f'</g>'
        )

        # Foreground warm-ochre kicked-up hoof dust puffs trailing behind near hooves
        front_p.append(
            _dust_puff_svg(48.0, 93.0, 25.0, 10.0, 0.35, -28.0, 0.66)
            + _dust_puff_svg(136.0, 94.0, 19.0, 8.0, 0.82, -22.0, 0.58)
        )

    return defs, "".join(back_p) + "".join(front_p)


def _build_flagship_chariot(
    uid: str,
    wrot: float,
    *,
    phase_u: float = 0.0,
    layer: str = "full",
    faction: str = "pandava_gold",
    horses: int = 4,
    banner_emblem: Optional[str] = None,
) -> Tuple[str, str]:
    """Kit v135.0.0: Flagship 4-horse gilded royal Ratha backed by war_crowd_engine.draw_war_chariot_ratha.

    Fitted cleanly inside viewBox="0 0 640 480" with split back/front depth layering so mounted
    heroes stand inside the gilded chhatri pavilion behind the ornate front parapet & 12-spoke wheel.
    """
    from packs.indic_mythology import war_crowd_engine as _wce

    ratha_svg = _wce.draw_war_chariot_ratha(
        cx=_FLAGSHIP_RATHA_OX,
        cy=_FLAGSHIP_RATHA_OY,
        t=float(phase_u),
        scale=_FLAGSHIP_RATHA_SCALE,
        faction=faction,
        horses=horses,
        facing=1,
        dust=True,
        uid=f"{uid}_rth",
        view="side",
        banner_emblem=banner_emblem,
        layer=layer,
        wheel_rot_deg=wrot,
    )
    return "", ratha_svg


def _build_chariot_sunken(
    uid: str,
    neck: float,
    head: float,
    fleg: float,
    hleg: float,
    tail: float,
    wrot: float,
    *,
    fvel: float = 0.0,
    hvel: float = 0.0,
    far_fleg: float | None = None,
    far_hleg: float | None = None,
    far_fvel: float = 0.0,
    far_hvel: float = 0.0,
    phase_u: float = 0.0,
    horse_dy: float = 0.0,
    horse_pitch_deg: float = 0.0,
    horse_scale_x: float = 1.0,
    horse_scale_y: float = 1.0,
    layer: str = "full",
) -> Tuple[str, str]:
    """Karna Parva Sunken/Broken War Chariot with split back/front depth layering, mud crater, splintered wheel & rearing steed."""
    defs = (
        f'<linearGradient id="{uid}_chariot_red" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#c43e22"/><stop offset="60%" stop-color="#9e2e18"/><stop offset="100%" stop-color="#6e1c10"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_chariot_inner" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#762214"/><stop offset="65%" stop-color="#54160c"/><stop offset="100%" stop-color="#38100a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6dc8a"/><stop offset="50%" stop-color="#daa038"/><stop offset="100%" stop-color="#9a641c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold_far" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#b88a3c"/><stop offset="100%" stop-color="#6e4818"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_horse" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f6eedc"/><stop offset="62%" stop-color="#ede0c6"/><stop offset="100%" stop-color="#d2c0a0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_mud" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#845c3c"/><stop offset="55%" stop-color="#68462c"/><stop offset="100%" stop-color="#482e1c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_banner" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#d44622"/><stop offset="100%" stop-color="#9a2614"/>'
        f'</linearGradient>'
    )
    back_p: List[str] = []
    front_p: List[str] = []

    if layer in ("full", "back"):
        # 1) Back rim of the warm-crayon earth/mud crater + darkened far wheel
        far_spokes = "".join(
            f'<line x1="0" y1="-48" x2="0" y2="48" stroke="#5a381c" stroke-width="5" transform="rotate({i*30 + wrot:.1f})"/>'
            for i in range(6)
        )
        back_p.append(
            f'<path d="M-168 44 Q-132 18 -92 22 Q-52 18 -16 46 L-20 92 Q-92 108 -164 90 Z" '
            f'fill="#4f3422" stroke="{INK}" stroke-width="4"/>'
            f'<g transform="translate(-84 36) rotate(8) skewX(-4) scale(0.90)">'
            f'<circle cx="0" cy="0" r="52" fill="none" stroke="{INK}" stroke-width="8"/>'
            f'<circle cx="0" cy="0" r="49" fill="none" stroke="url(#{uid}_gold_far)" stroke-width="4"/>'
            f'{far_spokes}'
            f'<circle cx="0" cy="0" r="10" fill="url(#{uid}_gold_far)" stroke="{INK}" stroke-width="2.5"/>'
            f'</g>'
        )

        # 2) Tilted dhwaja banner, quiver, recessed interior wall + floorboard, far rail, yoke & reins
        b_phase = phase_u * 5.0 * math.pi + wrot * 0.04
        w1 = 5.5 * math.sin(b_phase)
        w2 = 8.0 * math.sin(b_phase - 1.3)
        back_p.append(
            f'<g transform="rotate(6 -92 38)">'
            f'<line x1="-142" y1="-72" x2="-150" y2="-138" stroke="#7a502c" stroke-width="5" stroke-linecap="round"/>'
            f'<polygon points="-150,-152 -156,-136 -144,-136" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M-150 -134 Q-180 {-128 + w1:.1f} -210 {-114 + w2:.1f} L-194 {-106 + w1*0.6:.1f} '
            f'L-208 {-96 + w2:.1f} Q-180 {-100 + w1:.1f} -148 -106 Z" '
            f'fill="url(#{uid}_banner)" stroke="#e8b84c" stroke-width="3"/>'
            f'<circle cx="-176" cy="{-114 + w1*0.5:.1f}" r="7" fill="url(#{uid}_gold)" stroke="{INK_SOFT}" stroke-width="1.5"/>'
            # Rear arrow quiver
            f'<path d="M-156 -66 L-142 -66 L-146 -22 L-160 -22 Z" fill="#6e4626" stroke="#d89c36" stroke-width="2.2"/>'
            f'<line x1="-152" y1="-66" x2="-156" y2="-82" stroke="#e8c882" stroke-width="2.4"/>'
            f'<line x1="-146" y1="-66" x2="-146" y2="-84" stroke="#e8c882" stroke-width="2.4"/>'
            # Recessed interior back wall & shaded floorboard
            f'<path d="M-158 14 L-26 14 L-38 -74 L-146 -74 Z" fill="url(#{uid}_chariot_inner)" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M-160 14 L-24 14 L-28 2 L-156 2 Z" fill="#4d301a" stroke="{INK}" stroke-width="2.2"/>'
            # Far railing
            f'<path d="M-148 -74 Q-92 -120 -36 -74" fill="none" stroke="url(#{uid}_gold_far)" stroke-width="5.8"/>'
            # Yoke pole & strained reins
            f'<line x1="-22" y1="8" x2="96" y2="-10" stroke="#6c4a2a" stroke-width="8" stroke-linecap="round"/>'
            f'<line x1="-22" y1="8" x2="96" y2="-10" stroke="{INK}" stroke-width="2.5"/>'
            f'<line x1="-38" y1="-44" x2="86" y2="-20" stroke="#e8b84c" stroke-width="3" stroke-dasharray="6 4"/>'
            f'</g>'
        )

        # 3) Strained golden-white war steed rearing forward trying to pull free
        back_p.append(
            _build_war_steed(
                uid, neck, head, fleg, hleg, tail,
                rearing=True, fvel=fvel, hvel=hvel,
                far_fleg=far_fleg, far_hleg=far_hleg,
                far_fvel=far_fvel, far_hvel=far_hvel,
                phase_u=phase_u,
                horse_dy=horse_dy,
                horse_pitch_deg=horse_pitch_deg,
                horse_scale_x=horse_scale_x,
                horse_scale_y=horse_scale_y,
            )
        )

    if layer in ("full", "front"):
        # 1) Tilted near crimson-gold armored box panel, lotus medallion, bumper scroll & handrail lip
        front_p.append(
            f'<g transform="rotate(6 -92 38)">'
            f'<path d="M-164 14 L-20 14 L-36 -74 L-150 -74 Z" fill="url(#{uid}_chariot_red)" stroke="#e8b84c" stroke-width="5"/>'
            f'<path d="M-154 -28 L-28 -28" stroke="#f0c45c" stroke-width="4"/>'
            f'<path d="M-134 -10 L-50 -10 L-56 -56 L-128 -56 Z" fill="#8a2816" stroke="#e8b84c" stroke-width="3"/>'
            f'<circle cx="-92" cy="-33" r="13" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="-92" cy="-33" r="5" fill="#a8321c"/>'
            f'<path d="M-26 -62 Q-4 -66 0 -46 Q-10 -36 -28 -38" fill="none" stroke="url(#{uid}_gold)" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M-152 -74 L-34 -74" fill="none" stroke="url(#{uid}_gold)" stroke-width="6.5" stroke-linecap="round"/>'
            f'<circle cx="-150" cy="-74" r="4.6" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="-36" cy="-74" r="4.6" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.6"/>'
            f'</g>'
        )

        # 2) Cracked & splintered near wooden chariot wheel jammed at an angle in the mud
        intact_spokes = "".join(
            f'<line x1="0" y1="-52" x2="0" y2="52" stroke="#8c5a2b" stroke-width="6" transform="rotate({deg + wrot:.1f})"/>'
            f'<line x1="0" y1="-52" x2="0" y2="52" stroke="#e8b84c" stroke-width="2.5" transform="rotate({deg + wrot:.1f})"/>'
            for deg in (0, 60, 120)
        )
        splintered_spokes = (
            f'<g transform="rotate({30 + wrot:.1f})">'
            f'<path d="M0 -50 L-3 -16 L6 -8" fill="none" stroke="#946338" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M-5 12 L2 28 L-9 48" fill="none" stroke="#7a502c" stroke-width="5.5" stroke-linecap="round"/>'
            f'<polygon points="4,-14 14,-22 10,-6" fill="#c99448" stroke="{INK}" stroke-width="2"/>'
            f'</g>'
            f'<g transform="rotate({90 + wrot:.1f})">'
            f'<path d="M0 -50 L4 -22 L-6 -12" fill="none" stroke="#946338" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M5 10 L-4 32 L7 48" fill="none" stroke="#7a502c" stroke-width="5.5" stroke-linecap="round"/>'
            f'<polygon points="-6,-18 -17,-26 -11,-9" fill="#c99448" stroke="{INK}" stroke-width="2"/>'
            f'</g>'
        )
        front_p.append(
            f'<g transform="translate(-92 42) rotate(11) skewX(-6)">'
            f'<circle cx="0" cy="0" r="54" fill="none" stroke="{INK}" stroke-width="9"/>'
            f'<circle cx="0" cy="0" r="52" fill="none" stroke="url(#{uid}_gold)" stroke-width="5"/>'
            f'<path d="M-38 -36 L-28 -26 L-34 -18" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>'
            f'<path d="M36 -38 L24 -28 L32 -20" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>'
            f'{intact_spokes}{splintered_spokes}'
            f'<circle cx="0" cy="0" r="12" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.5"/>'
            f'<circle cx="0" cy="0" r="5" fill="#7a502c"/>'
            f'</g>'
        )

        # 3) Foreground warm-crayon earth/mud crater enveloping the lower half of the sunken wheel
        front_p.append(
            f'<path d="M-172 64 Q-152 38 -126 48 Q-102 36 -74 48 Q-44 34 -16 62 '
            f'Q-8 84 -32 96 Q-92 110 -154 96 Q-178 86 -172 64 Z" '
            f'fill="url(#{uid}_mud)" stroke="{INK}" stroke-width="4.5"/>'
            f'<path d="M-156 72 Q-122 56 -92 66 Q-62 54 -28 74 Q-64 96 -124 94 Z" fill="#8c6240" opacity="0.82"/>'
            f'<ellipse cx="-142" cy="54" rx="14" ry="8" fill="#5c3d28" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cx="-42" cy="56" rx="15" ry="9" fill="#5c3d28" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="-116" cy="40" r="5.5" fill="#6b482e" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="-64" cy="36" r="6" fill="#6b482e" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M-136 82 Q-92 92 -48 80" fill="none" stroke="#4f3422" stroke-width="4" stroke-linecap="round"/>'
        )

    return defs, "".join(back_p) + "".join(front_p)


def _build_palace_pillar_shatter(
    pose: Dict[str, float],
    *,
    uid: str,
    layer: str = "full",
) -> Tuple[str, str]:
    """Carved sandstone & gold Indian palace pillar with split back/front depth layering for Narasimha emergence."""
    crack = max(0.0, min(1.0, float(pose.get("neck_deg", 0.0)) / 100.0))
    burst = max(0.0, min(1.0, float(pose.get("front_leg_deg", 0.0)) / 100.0))
    shudder = float(pose.get("body_pitch_deg", 0.0))
    split_dx = burst * 78.0
    split_dy = burst * 34.0
    glow_r = 26.0 + crack * 55.0 + burst * 95.0

    defs_inner = (
        f'<linearGradient id="{uid}_stone" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#9e6d44"/><stop offset="28%" stop-color="#d6a56e"/>'
        f'<stop offset="62%" stop-color="#c48d56"/><stop offset="100%" stop-color="#7c4f2d"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f5d57a"/><stop offset="50%" stop-color="#d4962e"/>'
        f'<stop offset="100%" stop-color="#8c5a18"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_plinth" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#b87c4a"/><stop offset="100%" stop-color="#694022"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_fire" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fef4c6" stop-opacity="0.98"/>'
        f'<stop offset="42%" stop-color="#f4a836" stop-opacity="0.90"/>'
        f'<stop offset="78%" stop-color="#d65420" stop-opacity="0.65"/>'
        f'<stop offset="100%" stop-color="#9e2a16" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_flame_fg" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#d84e1c" stop-opacity="0.92"/>'
        f'<stop offset="52%" stop-color="#f4a234" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="#fae49e" stop-opacity="0.72"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_shard" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#dfb27c"/><stop offset="100%" stop-color="#7a4c2a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_shard_bevel" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f7de9c" stop-opacity="0.78"/>'
        f'<stop offset="55%" stop-color="#e4b672" stop-opacity="0.42"/>'
        f'<stop offset="100%" stop-color="#b87642" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_ember_streak" x1="1" y1="0" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#f8df8c" stop-opacity="0.95"/>'
        f'<stop offset="45%" stop-color="#e45a1e" stop-opacity="0.86"/>'
        f'<stop offset="100%" stop-color="#a82216" stop-opacity="0.0"/>'
        f'</linearGradient>'
    )

    back_parts: List[str] = []
    front_parts: List[str] = []

    # ---- BACK LAYER: inner cosmic glow, fractured sandstone column, capital, cracks, rear falling rubble ----
    if layer in ("full", "back"):
        if crack > 0.05 or burst > 0.05:
            back_parts.append(f'<circle cx="0" cy="-15" r="{glow_r:.1f}" fill="url(#{uid}_fire)"/>')
            for idx, ang in enumerate(range(-150, 180, 30)):
                rad = math.radians(ang)
                r1 = 22.0 + burst * 28.0
                r2 = 45.0 + crack * 45.0 + burst * 115.0 + (idx % 2) * 18.0
                x1, y1 = math.cos(rad) * r1, -15.0 + math.sin(rad) * r1
                x2, y2 = math.cos(rad) * r2, -15.0 + math.sin(rad) * r2
                back_parts.append(
                    f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                    f'stroke="#fae296" stroke-width="{2.2 + burst*2.4:.1f}" stroke-linecap="round" '
                    f'opacity="{min(0.95, 0.35 + crack*0.6):.2f}"/>'
                )

        # Plinth & base lotus molding
        back_parts.append(f'<path d="M -98 165 L 98 165 L 88 138 L -88 138 Z" fill="url(#{uid}_plinth)" stroke="{INK}" stroke-width="3.2"/>')
        back_parts.append(f'<path d="M -84 138 L 84 138 L 74 114 L -74 114 Z" fill="url(#{uid}_stone)" stroke="{INK}" stroke-width="3.0"/>')
        back_parts.append(f'<path d="M -78 134 L 78 134 L 74 126 L -74 126 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.0"/>')
        for lx in range(-58, 66, 20):
            back_parts.append(f'<path d="M {lx-9} 138 Q {lx} 118 {lx+9} 138 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')

        # Left splitting column half
        left_g = [f'<g transform="translate({-split_dx:.1f},{-split_dy*0.45:.1f}) rotate({-burst*22.0 + shudder:.1f})">']
        left_g.append(f'<path d="M -56 114 L -52 -130 L 0 -130 L -6 -60 L 4 0 L -8 62 L 0 114 Z" fill="url(#{uid}_stone)" stroke="{INK}" stroke-width="3.2"/>')
        for fx in (-42, -28, -14):
            left_g.append(f'<line x1="{fx}" y1="-116" x2="{fx-2}" y2="104" stroke="#6f4628" stroke-width="2.2" opacity="0.72"/>')
        for by in (-96, -34, 34, 92):
            left_g.append(f'<path d="M -55 {by} L -4 {by} L -4 {by+12} L -55 {by+12} Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')
            left_g.append(f'<circle cx="-36" cy="{by+6}" r="3.2" fill="#f7e4a4" stroke="{INK}" stroke-width="1.2"/>')
            left_g.append(f'<circle cx="-18" cy="{by+6}" r="3.2" fill="#f7e4a4" stroke="{INK}" stroke-width="1.2"/>')
        left_g.append('</g>')
        back_parts.extend(left_g)

        # Right splitting column half
        right_g = [f'<g transform="translate({split_dx:.1f},{-split_dy*0.35:.1f}) rotate({burst*24.0 - shudder:.1f})">']
        right_g.append(f'<path d="M 0 114 L -8 62 L 4 0 L -6 -60 L 0 -130 L 52 -130 L 56 114 Z" fill="url(#{uid}_stone)" stroke="{INK}" stroke-width="3.2"/>')
        for fx in (14, 28, 42):
            right_g.append(f'<line x1="{fx}" y1="-116" x2="{fx+2}" y2="104" stroke="#6f4628" stroke-width="2.2" opacity="0.72"/>')
        for by in (-96, -34, 34, 92):
            right_g.append(f'<path d="M 4 {by} L 55 {by} L 55 {by+12} L 4 {by+12} Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')
            right_g.append(f'<circle cx="18" cy="{by+6}" r="3.2" fill="#f7e4a4" stroke="{INK}" stroke-width="1.2"/>')
            right_g.append(f'<circle cx="36" cy="{by+6}" r="3.2" fill="#f7e4a4" stroke="{INK}" stroke-width="1.2"/>')
        right_g.append('</g>')
        back_parts.extend(right_g)

        # Capital
        back_parts.append(f'<g transform="translate(0,{-burst*42.0:.1f}) rotate({burst*9.0:.1f})">')
        back_parts.append(f'<path d="M -78 -130 L 78 -130 L 90 -158 L -90 -158 Z" fill="url(#{uid}_stone)" stroke="{INK}" stroke-width="3.2"/>')
        back_parts.append(f'<path d="M -94 -158 L 94 -158 L 98 -178 L -98 -178 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="3.0"/>')
        for cx in range(-64, 70, 22):
            back_parts.append(f'<path d="M {cx-10} -130 Q {cx} -154 {cx+10} -130 Z" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')
        back_parts.append('</g>')

        # Inner crack lightning
        if crack > 0.05:
            back_parts.append(f'<path d="M -4 -126 L -18 -76 L 12 -32 L -16 14 L 14 58 L -6 112" fill="none" stroke="#fae8a4" stroke-width="{2.6 + crack*4.5:.1f}" stroke-linecap="round"/>')
            back_parts.append(f'<path d="M -18 -76 L -44 -54 M 12 -32 L 42 -18 M -16 14 L -48 34 M 14 58 L 46 72" fill="none" stroke="#f4b23c" stroke-width="{2.0 + crack*2.5:.1f}" stroke-linecap="round"/>')

        # Rear falling rubble chunks
        rear_rubble = [
            (-75, -80, -110, -55, 22), (78, -72, 115, -45, -28),
            (-40, -118, -78, -96, 18), (44, -114, 82, -92, -22),
        ]
        for sx0, sy0, dx, dy, rot in rear_rubble:
            sx = sx0 * (0.45 + 0.55 * crack) + dx * burst
            sy = sy0 * (0.45 + 0.55 * crack) + dy * burst
            sc = 0.55 + 0.55 * max(crack, burst)
            back_parts.append(
                f'<g transform="translate({sx:.1f},{sy:.1f}) rotate({rot*(0.5+burst):.1f}) scale({sc:.2f})">'
                f'<polygon points="-15,-7 4,-14 16,-2 8,13 -11,10" fill="url(#{uid}_shard)" stroke="{INK}" stroke-width="2.2"/>'
                f'</g>'
            )

    # ---- FRONT LAYER: foreground flying sandstone shards + dramatic fire/ember tongues crossing in front of Narasimha ----
    if layer in ("full", "front"):
        fg_shards = [
            (-92, -12, -135, -18, 35, 1.05),
            (96, -8, 138, -22, -32, 1.08),
            (-68, 48, -112, 24, 42, 0.96),
            (74, 52, 118, 28, -40, 1.00),
            (-26, -34, -64, -46, -24, 0.88),
            (30, 16, 68, 12, 30, 0.92),
        ]
        for sx0, sy0, dx, dy, rot, base_sc in fg_shards:
            sx = sx0 * (0.45 + 0.55 * crack) + dx * burst
            sy = sy0 * (0.45 + 0.55 * crack) + dy * burst
            sc = base_sc * (0.55 + 0.65 * max(crack, burst))
            front_parts.append(
                f'<g transform="translate({sx:.1f},{sy:.1f}) rotate({rot*(0.5+burst):.1f}) scale({sc:.2f})">'
                f'<polygon points="-18,-9 5,-16 20,-2 10,15 -13,12" fill="url(#{uid}_shard)" stroke="{INK}" stroke-width="2.4"/>'
                f'<polygon points="-16,-8 4,-14 17,-2 7,-1 -9,-2" fill="url(#{uid}_shard_bevel)"/>'
                f'<path d="M 18 -1 L 9 13 L -11 10" fill="none" stroke="#5c361c" stroke-width="1.5" stroke-linecap="round" opacity="0.68"/>'
                f'<path d="M-13 -6 L4 -12 L15 -2" fill="none" stroke="#f8df8c" stroke-width="1.8" stroke-linecap="round" opacity="0.88"/>'
                f'<circle cx="15" cy="-10" r="3.8" fill="#fae296"/>'
                f'</g>'
            )

        # Dramatic foreground fire/ember tongues sweeping across the front of Narasimha
        f_amp = 0.30 + 0.70 * max(crack, burst)
        tongue_specs = [
            (-58, 74, -22, 12, -46, -54),
            (54, 68, 18, 8, 44, -62),
            (-18, 92, 14, 24, -12, -42),
            (24, 86, -12, 18, 28, -36),
        ]
        for bx, by, cx1, cy1, tx, ty in tongue_specs:
            ox = bx * (0.65 + 0.35 * burst)
            oy = by * (0.85 + 0.15 * burst)
            ex = tx * (0.55 + 0.85 * f_amp)
            ey = ty * (0.55 + 0.85 * f_amp)
            front_parts.append(
                f'<path d="M {ox - 10:.1f} {oy:.1f} '
                f'Q {cx1 - 14:.1f} {cy1:.1f} {ex:.1f} {ey:.1f} '
                f'Q {cx1 + 14:.1f} {cy1 + 8:.1f} {ox + 10:.1f} {oy:.1f} Z" '
                f'fill="url(#{uid}_flame_fg)" stroke="#d8581e" stroke-width="1.6" opacity="{min(0.92, 0.35 + 0.57 * f_amp):.2f}"/>'
            )

        # Foreground glowing ember sparks
        embers = [
            (-82, -52, 4.2), (86, -44, 4.5), (-48, 22, 3.6),
            (52, 28, 3.8), (-16, -68, 4.0), (22, -62, 3.5),
            (-108, 18, 3.4), (112, 14, 3.6),
        ]
        for ex0, ey0, er in embers:
            ex = ex0 * (0.55 + 0.75 * max(crack, burst))
            ey = ey0 * (0.55 + 0.75 * max(crack, burst))
            front_parts.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er * (0.7 + 0.5 * f_amp):.1f}" '
                f'fill="#fae49e" stroke="#e06824" stroke-width="1.4" opacity="{min(0.95, 0.45 + 0.50 * f_amp):.2f}"/>'
            )

        # Crisp warm-gold/crimson foreground ember streaks radiating from the shatter core
        if crack > 0.05 or burst > 0.05:
            streak_specs = [
                (-152, 34, 62, 3.2),
                (-124, 28, 76, 3.6),
                (-48, 30, 74, 3.5),
                (-18, 36, 66, 3.0),
                (16, 36, 68, 3.1),
                (46, 30, 72, 3.4),
                (132, 30, 70, 3.3),
                (158, 34, 60, 2.9),
            ]
            s_amp = max(crack, burst)
            for s_ang, r_in, s_len, s_w in streak_specs:
                r0 = r_in + burst * 26.0
                length = s_len * (0.45 + 0.85 * s_amp)
                half_w = s_w * (0.65 + 0.45 * s_amp)
                s_op = min(0.92, 0.36 + 0.56 * s_amp)
                front_parts.append(
                    f'<g transform="translate(0,-12) rotate({s_ang:.1f})">'
                    f'<polygon points="{r0:.1f},0 {r0 + length * 0.72:.1f},{-half_w * 0.55:.1f} '
                    f'{r0 + length:.1f},0 {r0 + length * 0.72:.1f},{half_w * 0.55:.1f}" '
                    f'fill="url(#{uid}_ember_streak)" opacity="{s_op:.2f}"/>'
                    f'<line x1="{r0 + length * 0.42:.1f}" y1="0" x2="{r0 + length * 0.96:.1f}" y2="0" '
                    f'stroke="#fae49e" stroke-width="{max(1.1, half_w * 0.42):.1f}" '
                    f'stroke-linecap="round" opacity="{min(0.95, s_op + 0.05):.2f}"/>'
                    f'</g>'
                )

    return defs_inner, "".join(back_parts) + "".join(front_parts)


def _render_shiva_pinaka_bow_svg(pose: Dict[str, float], *, uid: str) -> Tuple[str, str]:
    """Studio-grade ornate celestial Shiva Pinaka bow resting on royal iron chest, bending and snapping in two."""
    bend = max(0.0, min(1.0, float(pose.get("neck_deg", 0.0)) / 100.0))
    snap = max(0.0, min(1.0, float(pose.get("front_leg_deg", 0.0)) / 100.0))
    dy = float(pose.get("body_dy", 0.0))

    defs = (
        f'<linearGradient id="{uid}_iron" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#6c6d78"/><stop offset="45%" stop-color="#484a54"/><stop offset="100%" stop-color="#2c2d34"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f8dc86"/><stop offset="50%" stop-color="#d4962e"/><stop offset="100%" stop-color="#875416"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_chest" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#8f4a28"/><stop offset="100%" stop-color="#4e2614"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fef5c8" stop-opacity="0.96"/>'
        f'<stop offset="45%" stop-color="#f2b242" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="#c85820" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_crimson" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#a82c22"/><stop offset="100%" stop-color="#6e1814"/>'
        f'</linearGradient>'
    )
    parts = []
    parts.append(f'<g transform="translate(0,{-dy*0.85:.1f})">')
    parts.append(f'<rect x="-155" y="72" width="310" height="58" rx="8" fill="url(#{uid}_chest)" stroke="{INK}" stroke-width="3.2"/>')
    parts.append(f'<rect x="-148" y="80" width="296" height="42" rx="4" fill="url(#{uid}_crimson)" stroke="url(#{uid}_gold)" stroke-width="2.4"/>')
    for rx in (-110, -55, 0, 55, 110):
        parts.append(f'<rect x="{rx-8}" y="72" width="16" height="58" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{rx}" cy="101" r="4.5" fill="#fae49e" stroke="{INK}" stroke-width="1.2"/>')
    for wx in (-122, -48, 48, 122):
        parts.append(f'<circle cx="{wx}" cy="138" r="20" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.6"/>')
        parts.append(f'<circle cx="{wx}" cy="138" r="11" fill="url(#{uid}_iron)" stroke="{INK}" stroke-width="1.6"/>')
        for sp in (0, 60, 120):
            r = math.radians(sp)
            parts.append(f'<line x1="{wx-math.cos(r)*18:.1f}" y1="{138-math.sin(r)*18:.1f}" x2="{wx+math.cos(r)*18:.1f}" y2="{138+math.sin(r)*18:.1f}" stroke="{INK}" stroke-width="1.8"/>')
    parts.append('</g>')

    aura_r = 45.0 + bend * 45.0 + snap * 105.0
    parts.append(f'<circle cx="0" cy="-22" r="{aura_r:.1f}" fill="url(#{uid}_aura)"/>')
    if snap > 0.08:
        for idx, ang in enumerate(range(-160, 180, 24)):
            rad = math.radians(ang)
            r1 = 18.0 + snap * 24.0
            r2 = 62.0 + snap * 120.0 + (idx % 2) * 24.0
            parts.append(f'<line x1="{math.cos(rad)*r1:.1f}" y1="{-22+math.sin(rad)*r1:.1f}" x2="{math.cos(rad)*r2:.1f}" y2="{-22+math.sin(rad)*r2:.1f}" stroke="#fae49c" stroke-width="{2.4+snap*2.4:.1f}" stroke-linecap="round"/>')

    arc_drop = bend * 52.0
    sep_x = snap * 54.0
    sep_rot = snap * 28.0

    parts.append(f'<g transform="translate({-sep_x:.1f},{-snap*16:.1f}) rotate({-sep_rot:.1f})">')
    parts.append(
        f'<path d="M 0 -22 C -55 {-48-arc_drop*0.3:.1f} -135 {-30+arc_drop*0.4:.1f} -178 {18+arc_drop:.1f} '
        f'L -168 {30+arc_drop:.1f} C -126 {-12+arc_drop*0.4:.1f} -52 {-28-arc_drop*0.3:.1f} 0 -4 Z" '
        f'fill="url(#{uid}_iron)" stroke="{INK}" stroke-width="3.2"/>'
    )
    for gx, gy in ((-42, -28), (-96, -18), (-148, 6)):
        parts.append(f'<circle cx="{gx}" cy="{gy+arc_drop*0.35:.1f}" r="9.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{gx}" cy="{gy+arc_drop*0.35:.1f}" r="4.0" fill="#a82c22"/>')
    parts.append(f'<circle cx="-178" cy="{24+arc_drop:.1f}" r="11" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.0"/>')
    parts.append('</g>')

    parts.append(f'<g transform="translate({sep_x:.1f},{-snap*16:.1f}) rotate({sep_rot:.1f})">')
    parts.append(
        f'<path d="M 0 -22 C 55 {-48-arc_drop*0.3:.1f} 135 {-30+arc_drop*0.4:.1f} 178 {18+arc_drop:.1f} '
        f'L 168 {30+arc_drop:.1f} C 126 {-12+arc_drop*0.4:.1f} 52 {-28-arc_drop*0.3:.1f} 0 -4 Z" '
        f'fill="url(#{uid}_iron)" stroke="{INK}" stroke-width="3.2"/>'
    )
    for gx, gy in ((42, -28), (96, -18), (148, 6)):
        parts.append(f'<circle cx="{gx}" cy="{gy+arc_drop*0.35:.1f}" r="9.5" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{gx}" cy="{gy+arc_drop*0.35:.1f}" r="4.0" fill="#a82c22"/>')
    parts.append(f'<circle cx="178" cy="{24+arc_drop:.1f}" r="11" fill="url(#{uid}_gold)" stroke="{INK}" stroke-width="2.0"/>')
    parts.append('</g>')

    if snap < 0.25:
        pull_y = 24 + arc_drop + bend * 46.0
        parts.append(f'<path d="M -176 {24+arc_drop:.1f} L 0 {pull_y:.1f} L 176 {24+arc_drop:.1f}" fill="none" stroke="#f7e4a4" stroke-width="3.2"/>')
    else:
        parts.append(f'<path d="M {-172-sep_x:.1f} {22+arc_drop:.1f} Q {-90-sep_x:.1f} {62:.1f} {-45-sep_x:.1f} {42:.1f}" fill="none" stroke="#f7e4a4" stroke-width="2.6"/>')
        parts.append(f'<path d="M {172+sep_x:.1f} {22+arc_drop:.1f} Q {90+sep_x:.1f} {62:.1f} {45+sep_x:.1f} {42:.1f}" fill="none" stroke="#f7e4a4" stroke-width="2.6"/>')
        parts.append(f'<polygon points="0,-58 14,-28 42,-22 12,-8 22,22 0,4 -22,22 -12,-8 -42,-22 -14,-28" fill="#fef4c4" stroke="#d87a24" stroke-width="2.2"/>')

    return defs, "".join(parts)



# Kit v146.0.0 Track 8A: Flagship Vahanas from packs/indic_mythology/myth_vahana.py
# Mapping: creature_kind -> (myth_vahana_name, scale, ox, oy, (saddle_lx, saddle_ly))
_FLAGSHIP_VAHANA_SPECS: Dict[str, Tuple[str, float, float, float, Tuple[float, float]]] = {
    "garuda":    ("garuda",   0.34,  19.4, 117.3, (  4.4,   6.5)),
    "nandi":     ("nandi",    0.46, -18.4, 121.0, (-18.4, -63.0)),
    "lion":      ("lion",     0.34, -11.2,  92.8, (-18.0, -30.3)),
    "airavata":  ("airavata", 0.38, -38.4, 106.4, (-42.2, -85.5)),
    "elephant":  ("airavata", 0.38, -38.4, 106.4, (-42.2, -85.5)),
    "peacock":   ("peacock",  0.42,  58.0, 129.4, ( 45.4,  -9.2)),
    "pushpaka":  ("pushpaka", 0.34,  -7.8,  95.2, ( -7.8, -34.0)),
    "hamsa":     ("hamsa",    0.35,   3.1, 103.6, ( -0.4, -11.9)),
    "swan":      ("hamsa",    0.35,   3.1, 103.6, ( -0.4, -11.9)),
    "mushika":   ("mushika",  0.50, -14.0,  85.5, (-23.0, -45.5)),
    "mouse":     ("mushika",  0.50, -14.0,  85.5, (-23.0, -45.5)),
    "war_steed": ("ashva",    0.40, -10.8, 128.0, (-10.8, -21.6)),
    "ashva":     ("ashva",    0.40, -10.8, 128.0, (-10.8, -21.6)),
}

_HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")


def _clamp_svg_gamut(svg: str, lo: int = 12, hi: int = 242) -> str:
    """Clamp all SVG hex colors into warm-crayon [lo, hi] gamut (strictly inside [10, 244])."""
    def _repl(m: re.Match[str]) -> str:
        hx = m.group(1)
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        r = max(lo, min(hi, int(hx[0:2], 16)))
        g = max(lo, min(hi, int(hx[2:4], 16)))
        b = max(lo, min(hi, int(hx[4:6], 16)))
        return f"#{r:02x}{g:02x}{b:02x}"
    return _HEX_COLOR_RE.sub(_repl, svg)


def _build_flagship_vahana(
    kind: str,
    uid: str,
    *,
    layer: str = "full",
    phase_u: float = 0.0,
) -> Tuple[str, str]:
    """Render a flagship mount from packs/indic_mythology/myth_vahana.py fitted to 640x480."""
    if layer == "front":
        return "", ""
    from packs.indic_mythology import myth_vahana as _mv
    canon, sc, ox, oy, _ = _FLAGSHIP_VAHANA_SPECS[kind]
    mt = _mv.Mount(canon, phase=float(phase_u))
    body_svg = (
        f'<g id="{uid}_vh" transform="translate({ox:.1f} {oy:.1f}) scale({sc:.4f})" '
        f'stroke="{_mv.INK}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">'
        f'{mt.svg_body}</g>'
    )
    return "", body_svg


def render_creature_svg(
    kind: str,
    pose: Dict[str, float],
    *,
    width: int = 640,
    height: int = 480,
    facing: int = 1,
    uid: str = "cr",
    layer: str = "full",
    chariot_faction: str = "pandava_gold",
    chariot_horses: int = 4,
    chariot_banner_emblem: Optional[str] = None,
) -> str:
    """Render an articulated vector creature or vehicle SVG with real joint transforms."""
    cx, cy = 640.0 * 0.5 + facing * pose.get("body_dx", 0.0), 480.0 * 0.55 + pose.get("body_dy", 0.0)
    pitch = pose.get("body_pitch_deg", 0.0)
    neck = pose.get("neck_deg", 0.0)
    head = pose.get("head_deg", 0.0)
    wl = pose.get("wing_l_deg", 0.0)
    wr = pose.get("wing_r_deg", 0.0)
    trunk = pose.get("trunk_deg", 0.0)
    fleg = pose.get("front_leg_deg", 0.0)
    hleg = pose.get("hind_leg_deg", 0.0)
    tail = pose.get("tail_deg", 0.0)
    wrot = pose.get("wheel_rot_deg", 0.0)

    fvel = pose.get("front_leg_vel", 0.0)
    hvel = pose.get("hind_leg_vel", 0.0)
    far_fleg = pose.get("far_front_leg_deg")
    far_hleg = pose.get("far_hind_leg_deg")
    far_fvel = pose.get("far_front_leg_vel", fvel * 0.7)
    far_hvel = pose.get("far_hind_leg_vel", hvel * 0.7)
    wl_vel = pose.get("wing_l_vel", 0.0)
    wr_vel = pose.get("wing_r_vel", wl_vel * 0.9)
    phase_u = pose.get("phase_u", 0.0)
    horse_dy = pose.get("horse_dy", 0.0)
    horse_pitch_deg = pose.get("horse_pitch_deg", 0.0)
    horse_scale_x = pose.get("horse_scale_x", 1.0)
    horse_scale_y = pose.get("horse_scale_y", 1.0)

    flip = f"scale({facing} 1)"

    k = str(kind or "").strip().lower()
    if k in _FLAGSHIP_VAHANA_SPECS:
        defs_svg, body_svg = _build_flagship_vahana(k, uid, layer=layer, phase_u=phase_u)
    elif k == "garuda":
        defs_svg, body_svg = _build_garuda(
            uid, neck, head, wl, wr, hleg, tail,
            wl_vel=wl_vel, wr_vel=wr_vel, pitch=pitch, phase_u=phase_u,
        )
    elif k == "elephant":
        defs_svg, body_svg = _build_elephant(
            uid, neck, head, trunk, fleg, hleg, tail,
            is_airavata=False, fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
        )
    elif k == "airavata":
        defs_svg, body_svg = _build_elephant(
            uid, neck, head, trunk, fleg, hleg, tail,
            is_airavata=True, fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
        )
    elif k == "cow":
        defs_svg, body_svg = _build_cow(
            uid, neck, head, fleg, hleg, tail,
            fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
        )
    elif k == "nandi":
        defs_svg, body_svg = _build_nandi(
            uid, neck, head, fleg, hleg, tail,
            fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
        )
    elif k == "lion":
        defs_svg, body_svg = _build_lion(
            uid, neck, head, fleg, hleg, tail,
            fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
        )
    elif k == "shiva_pinaka_bow":
        defs_svg, body_svg = _render_shiva_pinaka_bow_svg(pose, uid=uid)
    elif k == "palace_pillar_shatter":
        defs_svg, body_svg = _build_palace_pillar_shatter(pose, uid=uid, layer=layer)
    elif k == "chariot_sunken":
        defs_svg, body_svg = _build_chariot_sunken(
            uid, neck, head, fleg, hleg, tail, wrot,
            fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
            horse_dy=horse_dy, horse_pitch_deg=horse_pitch_deg,
            horse_scale_x=horse_scale_x, horse_scale_y=horse_scale_y,
            layer=layer,
        )
    elif k == "chariot_simple":
        defs_svg, body_svg = _build_chariot(
            uid, neck, head, fleg, hleg, tail, wrot,
            fvel=fvel, hvel=hvel,
            far_fleg=far_fleg, far_hleg=far_hleg,
            far_fvel=far_fvel, far_hvel=far_hvel, phase_u=phase_u,
            horse_dy=horse_dy, horse_pitch_deg=horse_pitch_deg,
            horse_scale_x=horse_scale_x, horse_scale_y=horse_scale_y,
            layer=layer,
        )
    elif k in ("chariot", "ratha", "war_chariot", "war_ratha", "flagship_chariot", "flagship_ratha"):
        defs_svg, body_svg = _build_flagship_chariot(
            uid, wrot,
            phase_u=phase_u,
            layer=layer,
            faction=chariot_faction,
            horses=chariot_horses,
            banner_emblem=chariot_banner_emblem,
        )
    else:
        raise ValueError(f"Unsupported creature/vehicle kind: {kind!r}")

    svg_out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 640 480">'
        f'<defs>{defs_svg}</defs>'
        f'<g id="{uid}_root" transform="translate({cx:.1f} {cy:.1f}) {flip} rotate({pitch:.1f})">'
        + body_svg
        + "</g></svg>"
    )
    return _clamp_svg_gamut(svg_out)


def rasterize_creature_rgba(
    kind: str,
    track_id: str,
    u: float,
    *,
    width: int = 640,
    height: int = 480,
    facing: int = 1,
    uid: str = "cr",
    layer: str = "full",
    chariot_faction: str = "pandava_gold",
    chariot_horses: int = 4,
    chariot_banner_emblem: Optional[str] = None,
) -> np.ndarray:
    """Evaluate pose-to-pose creature/vehicle track and rasterize transparent RGBA."""
    pose = evaluate_creature_track(track_id, u)
    svg = render_creature_svg(
        kind,
        pose,
        width=width,
        height=height,
        facing=facing,
        uid=uid,
        layer=layer,
        chariot_faction=chariot_faction,
        chariot_horses=chariot_horses,
        chariot_banner_emblem=chariot_banner_emblem,
    )
    png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=width, output_height=height)
    arr = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"), dtype=np.uint8).copy()
    mask = arr[:, :, 3] > 0
    if mask.any():
        arr[mask, :3] = np.clip(arr[mask, :3], 10, 244)
    return arr


def get_creature_saddle_xy(
    kind: str,
    pose: Dict[str, float],
    *,
    width: int = 640,
    height: int = 480,
    facing: int = 1,
) -> Tuple[float, float]:
    """Kit v106.0.0: Exact animated saddle/howdah attachment point in creature RGBA coords."""
    cx = 640.0 * 0.5 + facing * pose.get("body_dx", 0.0)
    cy = 480.0 * 0.55 + pose.get("body_dy", 0.0)
    pitch = math.radians(pose.get("body_pitch_deg", 0.0))
    local_offsets = {
        "lion":           (-8.0, -44.0),
        "nandi":          (-10.0, -52.0),
        "cow":            (-4.0, -42.0),
        "airavata":       (-6.0, -82.0),
        "elephant":       (-6.0, -82.0),
        "garuda":         (-6.0, -34.0),
        "chariot":        (-92.0, -32.0),
        "chariot_simple": (-92.0, -76.0),
        "chariot_sunken": (-92.0, -72.0),
    }
    k_low = str(kind or "").strip().lower()
    if k_low in _FLAGSHIP_VAHANA_SPECS:
        lx, ly = _FLAGSHIP_VAHANA_SPECS[k_low][4]
    else:
        lx, ly = local_offsets.get(kind, (0.0, -48.0))
    rx = lx * math.cos(pitch) - ly * math.sin(pitch)
    ry = lx * math.sin(pitch) + ly * math.cos(pitch)
    sx = width / 640.0
    sy = height / 480.0
    return (round((cx + facing * rx) * sx, 1), round((cy + ry) * sy, 1))


def get_creature_prop_socket_xy(
    kind: str,
    socket_name: str,
    pose: Dict[str, float],
    *,
    facing: int = 1,
    width: int = 640,
    height: int = 480,
) -> Tuple[float, float]:
    """Kit v108.0.0: Exact animated prop/grip socket coordinates in creature RGBA space.

    Supports:
      - ``"wheel_rim"`` on ``"chariot_sunken"`` and ``"chariot"`` (top rim grip for lifting/steadying)
      - ``"reins"`` on chariots and all mounts (driver/rider rein or neck-strap grip)
      - ``"saddle"`` on all mounts and chariots (delegates to ``get_creature_saddle_xy``)
    """
    if socket_name == "saddle":
        return get_creature_saddle_xy(kind, pose, width=width, height=height, facing=facing)

    cx = 640.0 * 0.5 + facing * pose.get("body_dx", 0.0)
    cy = 480.0 * 0.55 + pose.get("body_dy", 0.0)
    pitch = math.radians(pose.get("body_pitch_deg", 0.0))

    # Account for _build_chariot_sunken inner <g transform="rotate(6 -92 38)"> tilt on floorboard (-92, 6)
    _t6 = math.radians(6.0)
    _sunken_fb_x = -92.0 - (6.0 - 38.0) * math.sin(_t6)
    _sunken_fb_y = 38.0 + (6.0 - 38.0) * math.cos(_t6)

    socket_table: Dict[str, Dict[str, Tuple[float, float]]] = {
        "floorboard": {
            "chariot":        (-92.0, 6.0),
            "chariot_simple": (-92.0, 6.0),
            "chariot_sunken": (_sunken_fb_x, _sunken_fb_y),
        },
        "wheel_rim": {
            "chariot_sunken": (-92.0, -10.0),
            "chariot":        (-93.1, -16.3),
            "chariot_simple": (-92.0, -16.0),
        },
        "reins": {
            "chariot":        (-45.4, -24.7),
            "chariot_simple": (-24.0, -46.0),
            "chariot_sunken": (-26.0, -42.0),
            "elephant":       (64.0, -46.0),
            "airavata":       (64.0, -48.0),
            "nandi":          (56.0, -34.0),
            "lion":           (54.0, -28.0),
            "cow":            (46.0, -24.0),
            "garuda":         (42.0, -22.0),
            "peacock":        (62.0, -34.0),
            "pushpaka":       (48.0, -26.0),
            "hamsa":          (46.0, -24.0),
            "swan":           (46.0, -24.0),
            "mushika":        (42.0, -18.0),
            "mouse":          (42.0, -18.0),
            "war_steed":      (58.0, -36.0),
            "ashva":          (58.0, -36.0),
        },
    }

    per_kind = socket_table.get(socket_name, {})
    if kind not in per_kind:
        return get_creature_saddle_xy(kind, pose, width=width, height=height, facing=facing)

    lx, ly = per_kind[kind]
    rx = lx * math.cos(pitch) - ly * math.sin(pitch)
    ry = lx * math.sin(pitch) + ly * math.cos(pitch)
    sx = width / 640.0
    sy = height / 480.0
    return (round((cx + facing * rx) * sx, 1), round((cy + ry) * sy, 1))
