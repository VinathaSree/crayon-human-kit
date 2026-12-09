"""projectile_engine.py — Unified Thrown-Weapon Attack, Multi-Target Ricochet & Return Physics Engine.

Built on top of `kit_v7.0.0_complete_verified` (`weapon_chakra`, `myth_regalia`, `crayon_human`,
`combat_motion`, `anim`, `shots`, `weapon_blunt_vajra`, `palette_audit`).

Provides a general-purpose, physics-driven 5-phase **Throw -> Attack -> Return -> Catch**
lifecycle AND a **Multi-Target Ricochet Chain** lifecycle for divine and martial thrown weapons:

Single-target lifecycle (`targets=None`, 100% backward compatible):
  1. Windup          (`t in [0.00, 0.18]`): Coiled athletic draw-back with charged glowing weapon.
  2. Outbound Attack (`t in [0.18, 0.44]`): Fast curved homing cubic Bezier flight, high-speed spin,
                                            3D perspective tilt, and weapon-specific ribbon/plasma/
                                            lightning/steel-blur trails.
  3. Strike & Impact (`t in [0.44, 0.58]`): Direct hit on target (orbiting slash for Chakra,
                                            sky-spark lightning bolt for Vajra, steel cleave for
                                            Parashu, fire burst for Trishula, solar pierce for Vel),
                                            triggering `shots.impact_frame()`, shockwave rings,
                                            sparks, camera shake, AND physically knocking back /
                                            recoiling the target figure with heel skid dust.
  4. Return Arc      (`t in [0.58, 0.86]`): Mid-air banking turn along a dramatic upper/lower
                                            returning Bezier curve, smoothly decelerating back
                                            toward the attacker's raised catching hand.
  5. Catch & Recover (`t in [0.86, 1.00]`): Bright catch starburst + shockwave ring at the
                                            attacker's hand/fingertip, hand absorption settle,
                                            and spinning hover or poised held recovery.

Multi-target ricochet chain lifecycle (`targets=[...]` with 2-3+ targets, or `ricochet_chain_frame`):
  For 3 targets:
    - Windup (`0.00-0.14`) -> Launch to Target 1 (`0.14-0.32`) -> Impact 1 + Target 1 knockback!
    - Sharp ricochet bank to Target 2 (`0.32-0.50`) -> Impact 2 + Target 2 knockback!
    - Ricochet to Target 3 (`0.50-0.66`) -> Impact 3 + Target 3 knockback!
    - Soaring Boomerang Return Arc (`0.66-0.88`) -> Fingertip/Hand Catch Starburst (`0.88-1.00`)!
  For 2 targets:
    - Windup (`0.00-0.14`) -> Launch to Target 1 (`0.14-0.38`) -> Impact 1 + Target 1 knockback!
    - Sharp ricochet / chain-lightning bank to Target 2 (`0.38-0.64`) -> Impact 2 + Target 2 knockback!
    - Soaring Boomerang Return Arc (`0.64-0.88`) -> Hand Catch Starburst (`0.88-1.00`)!

Supported built-in weapons (`WEAPONS` registry):
  - `chakra`   : Sudarshana spinning discus (3D tilt, fire spokes, orbiting slash, fingertip catch)
  - `vajra`    : Indra's crackling thunderbolt (jagged electric trail, sky-spark + chain lightning)
  - `parashu`  : End-over-end spinning battle-axe (circular steel blur ring, heavy cleave impact)
  - `trishula` : Blazing trident hurl + fire burst + mystical recall beam
  - `vel`      : Kartikeya's sacred spear with golden plasma streak + radiant return arc

Extensible via `ProjectileSpec` + `register_weapon()` so any future weapon plugs into the exact
same single-target and multi-target ricochet engine in 5 lines.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import itertools
import math
import os
import re
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
_KIT_CANDIDATES = [
    _HERE,
]
for _p in _KIT_CANDIDATES:
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import anim
import combat_motion as cm
import crayon_human as ch
from crayon_human import Figure, scene
import myth_regalia as rg
import shots
import weapon_chakra as wc

try:
    import weapon_blunt_vajra as wbv
except Exception:
    wbv = None

try:
    import palette_audit as _pa
except Exception:
    _pa = None


def _harm(hex_col: str, role: str = "fx") -> str:
    """Harmonize any color into the canonical warm crayon gamut via `palette_audit.harmonize_hex`."""
    if _pa is not None:
        return str(_pa.harmonize_hex(hex_col, role=role))
    return hex_col


# =====================================================================
# CONSTANTS & COLOR PALETTE (Strict 10/10 Warm Crayon-Anime Palette)
# =====================================================================

INK = "#1f1840"
GOLD = "#f5c528"
GOLD_L = "#fff4c2"
GOLD_HOT = "#fffbe0"
FIRE_ORANGE = "#e87a24"   # canonical CRAYON_PALETTE["divine_fx"]["sacred_flame"]
FIRE_DEEP = "#d95c26"     # canonical CRAYON_PALETTE["divine_fx"]["ember_vermilion"]
FIRE_AMBER = "#f0a430"
ELECTRIC_CYAN = "#c8dcff"  # canonical warm moon_beam (zero cold cyan)
ELECTRIC_BLUE = "#6a9ed6"  # canonical vajra_cerulean (zero neon RGB)
ELECTRIC_CORE = "#fffbe0"  # canonical solar_halo warm core
STEEL_LIGHT = "#e4e2d8"    # warm forged steel highlight
STEEL_MID = "#8f9ab0"      # warm slate steel
CRIMSON = "#c83b2b"

PHASE_BOUNDS = (
    ("windup", 0.00, 0.18),
    ("outbound", 0.18, 0.44),
    ("strike", 0.44, 0.58),
    ("return", 0.58, 0.86),
    ("catch", 0.86, 1.00),
)

FRONT_PHASE_BOUNDS = (
    ("windup", 0.00, 0.18),
    ("outbound", 0.18, 0.46),
    ("impact", 0.46, 0.58),
    ("return", 0.58, 0.86),
    ("catch", 0.86, 1.00),
)


def _normalize_view(view: Optional[str]) -> str:
    """Normalize view selector into `'side'`, `'front'`, `'three_quarter'`, `'high_angle_40'`, or `'birdseye_60'`."""
    if view is None:
        return "side"
    v = str(view).lower().strip().replace("-", "_").replace("/", "_").replace(" ", "_")
    if v in ("side", "profile"):
        return "side"
    if v in ("front", "frontal", "pov"):
        return "front"
    if v in ("three_quarter", "3_4", "34", "threequarter"):
        return "three_quarter"
    if v in ("high_angle_40", "high_40", "high_angle", "crane_40", "40", "40deg", "40_deg", "high"):
        return "high_angle_40"
    if v in (
        "birdseye_60", "birds_eye_60", "bird_eye_60", "birdseye", "birds_eye",
        "bird_eye", "bird_60", "overhead_60", "overhead", "top_down", "60", "60deg", "60_deg",
    ):
        return "birdseye_60"
    raise ValueError(
        f"Unknown view {view!r}. Supported: 'side', 'front', 'three_quarter', 'high_angle_40', 'birdseye_60'"
    )

_UID = itertools.count(1)


def _uid(prefix: str = "prj") -> str:
    return f"{prefix}_{next(_UID)}"


def _finite_num(val: Any, default: float) -> float:
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _finite_pt(pt: Any, default: Tuple[float, float]) -> Tuple[float, float]:
    try:
        return (_finite_num(pt[0], default[0]), _finite_num(pt[1], default[1]))
    except Exception:
        return (float(default[0]), float(default[1]))


def _clamp(v: float, lo: float, hi: float) -> float:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(lo)
    if not math.isfinite(fv):
        return float(hi) if fv > 0 else float(lo)
    return float(lo) if fv < lo else (float(hi) if fv > hi else fv)


def _clamp01(v: float) -> float:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(fv) or fv <= 0.0:
        return 0.0
    if fv >= 1.0:
        return 1.0
    return fv


def _clamp_pt(
    pt: Tuple[float, float],
    w: float,
    h: float,
    pad_x: float = 54.0,
    pad_y: float = 54.0,
) -> Tuple[float, float]:
    """Strictly clamp a 2D point inside the `[pad_x, w - pad_x] x [pad_y, h - pad_y]` safe frame."""
    px = min(float(pad_x), max(4.0, float(w) * 0.25))
    py = min(float(pad_y), max(4.0, float(h) * 0.25))
    return (_clamp(float(pt[0]), px, float(w) - px), _clamp(float(pt[1]), py, float(h) - py))


def _frame_clip_wrap(inner: str, w: int, h: int, uid: str) -> str:
    """Wrap rendered SVG layers in a strict `[0, 0, w, h]` clipPath so nothing ever crosses the frame border."""
    cid = f"{uid}_fclip"
    return (
        f'<g class="projectile-frame-clamped">'
        f'<defs><clipPath id="{cid}"><rect x="0" y="0" width="{int(w)}" height="{int(h)}"/></clipPath></defs>'
        f'<g clip-path="url(#{cid})">{inner}</g>'
        f'</g>'
    )


def _lerp(a: float, b: float, u: float) -> float:
    return float(a) + (float(b) - float(a)) * float(u)


def _ease(u: float, name: str = "inout") -> float:
    u = _clamp01(u)
    fn = anim.EASE.get(name)
    if fn is not None:
        return float(fn(u))
    return u * u * (3.0 - 2.0 * u)


def _hash01(n: float, seed: int = 1) -> float:
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _launch_accel_curve(u: float, whip: float = 0.34) -> float:
    """Cinema-grade projectile whip-acceleration curve (strictly monotonic on [0, 1]).

    Starts with a coiled kinetic snap out of the hand and accelerates smoothly
    into high-velocity terminal strike speed.
    """
    u = _clamp01(u)
    w = _clamp(whip, 0.0, 0.85)
    return w * (u ** 2.15) + (1.0 - w) * (u ** 1.18)


def _return_decel_curve(u: float, power: float = 1.62) -> float:
    """Cinema-grade magnetic ease-out deceleration curve for boomerang return arcs."""
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** max(1.05, float(power))


def _launch_anticipation_offset(u: float, fd: int, res_k: float) -> Tuple[float, float]:
    """Compute subtle coiled pull-back anticipation micro-arc during windup (u in [0, 1])."""
    u = _clamp01(u)
    # Coil backward peaking near u=0.68, then snap forward into release line at u=1.0
    coil = math.sin(math.pi * min(1.0, u / 0.86)) if u < 0.86 else -0.35 * math.sin(math.pi * (u - 0.86) / 0.14)
    dx = -float(fd) * 9.5 * res_k * coil
    dy = 4.5 * res_k * math.sin(math.pi * u)
    return dx, dy


def _launch_anticipation_scale(u: float) -> float:
    """Subtle anticipation charge pulse during windup (0.96 -> 1.04 -> 1.00)."""
    u = _clamp01(u)
    return 0.96 + 0.08 * math.sin(math.pi * (u ** 0.92))


def _impact_ripple_wave_path(
    cx: float,
    cy: float,
    r_base: float,
    lobes: int = 10,
    amp: float = 7.0,
    rot_rad: float = 0.0,
) -> str:
    """Build an organic hand-drawn scalloped impact burst ripple closed SVG path."""
    n = max(16, lobes * 4)
    pts: List[str] = []
    for i in range(n):
        ang = (i / float(n)) * math.tau + rot_rad
        rad = r_base + amp * math.sin(ang * lobes + rot_rad * 2.0)
        pts.append(f"{cx + math.cos(ang) * rad:.1f} {cy + math.sin(ang) * rad:.1f}")
    return "M" + " L".join(pts) + " Z"


def _render_crayon_energy_ribbon(
    pts: Sequence[Tuple[float, float]],
    max_w: float,
    primary: str,
    secondary: str,
    core: str,
    ink: str,
    phase: float,
    res_k: float,
    scales: Optional[Sequence[float]] = None,
) -> str:
    """Overlay hand-drawn warm-crayon energy ribbons, ink-edge speed contour & ember flecks."""
    n = len(pts)
    if n < 3:
        return ""
    sc_list = list(scales) if (scales is not None and len(scales) == n) else [1.0] * n

    strand_a: List[Tuple[float, float]] = []
    strand_b: List[Tuple[float, float]] = []
    for i, ((px, py), sc_i) in enumerate(zip(pts, sc_list)):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / l, dx / l
        env = math.sin(math.pi * _clamp01(u * 0.92 + 0.04))
        amp = max_w * 0.44 * sc_i * (0.28 + 0.72 * env)
        theta = u * 2.35 * math.tau - phase * 16.0
        oa = math.sin(theta) * amp
        ob = math.sin(theta + math.pi * 0.92) * amp * 0.78
        strand_a.append((px + nx * oa, py + ny * oa))
        strand_b.append((px + nx * ob, py + ny * ob))

    da = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in strand_a)
    db = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in strand_b)
    center_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    # Subtle hand-drawn warm-ink outer speed edge + twin weaving crayon energy filaments
    parts: List[str] = [
        f'<g class="crayon-energy-ribbon" pointer-events="none">',
        f'<path d="{da}" fill="none" stroke="{ink}" stroke-width="{max(1.4, 3.8 * res_k):.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.30"/>',
        f'<path d="{da}" fill="none" stroke="{primary}" stroke-width="{max(1.2, 2.6 * res_k):.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>',
        f'<path d="{db}" fill="none" stroke="{secondary}" stroke-width="{max(1.0, 2.2 * res_k):.1f}" '
        f'stroke-dasharray="{12.0 * res_k:.1f} {6.0 * res_k:.1f}" stroke-linecap="round" opacity="0.70"/>',
        f'<path d="{center_d}" fill="none" stroke="{core}" stroke-width="{max(1.0, 1.8 * res_k):.1f}" '
        f'stroke-linecap="round" opacity="0.76"/>',
    ]

    # Hand-drawn warm-crayon trailing ember flecks along ribbon wake
    seed_b = int(phase * 48) + 13
    step = max(2, n // 7)
    for k in range(1, n - 1, step):
        ex, ey = strand_a[k] if (k % 2 == 0) else strand_b[k]
        sc_k = sc_list[k]
        u_k = k / float(n - 1)
        r_fl = (1.8 + 2.4 * _hash01(k + seed_b, 37)) * res_k * sc_k * (0.45 + 0.55 * u_k)
        f_col = core if (k % 3 == 0) else (primary if k % 3 == 1 else secondary)
        parts.append(
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{r_fl:.1f}" fill="{f_col}" '
            f'stroke="{ink}" stroke-width="{0.8 * res_k:.1f}" opacity="{0.38 + 0.48 * u_k:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _cubic_bezier(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    u = _clamp01(u)
    m = 1.0 - u
    x = (
        m**3 * p0[0]
        + 3.0 * m**2 * u * p1[0]
        + 3.0 * m * u**2 * p2[0]
        + u**3 * p3[0]
    )
    y = (
        m**3 * p0[1]
        + 3.0 * m**2 * u * p1[1]
        + 3.0 * m * u**2 * p2[1]
        + u**3 * p3[1]
    )
    return (x, y)


def _cubic_bezier_tan(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    u = _clamp01(u)
    m = 1.0 - u
    dx = (
        3.0 * m**2 * (p1[0] - p0[0])
        + 6.0 * m * u * (p2[0] - p1[0])
        + 3.0 * u**2 * (p3[0] - p2[0])
    )
    dy = (
        3.0 * m**2 * (p1[1] - p0[1])
        + 6.0 * m * u * (p2[1] - p1[1])
        + 3.0 * u**2 * (p3[1] - p2[1])
    )
    return (dx, dy)


def _kf_dict(keys: Sequence[Tuple[Any, ...]], t: float) -> Dict[str, Any]:
    """Piecewise-eased dict keyframe evaluator."""
    try:
        ft = float(t)
    except (TypeError, ValueError):
        return dict(keys[0][1])
    if math.isnan(ft) or ft <= keys[0][0]:
        return dict(keys[0][1])
    t = ft
    for i in range(len(keys) - 1):
        k0, k1 = keys[i], keys[i + 1]
        if t <= k1[0]:
            span = max(1e-6, k1[0] - k0[0])
            u = (t - k0[0]) / span
            ename = k1[2] if len(k1) > 2 else "inout"
            eu = _ease(u, ename)
            d0, d1 = k0[1], k1[1]
            out: Dict[str, Any] = {}
            for key in set(d0) | set(d1):
                v0 = d0.get(key, d1.get(key))
                v1 = d1.get(key, d0.get(key))
                if isinstance(v0, (int, float)) and isinstance(v1, (int, float)):
                    out[key] = _lerp(float(v0), float(v1), eu)
                else:
                    out[key] = v1 if u >= 0.5 else v0
            return out
    return dict(keys[-1][1])


# =====================================================================
# DEFAULT CHARACTER SPECS (Distinct Mythology Cast per Weapon)
# =====================================================================

VISHNU_ATTACKER_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "blue",
    "hair": "long",
    "hair_color": "black",
    "lower": "dhoti",
    "lower_color": "#f0c846",
    "upper": "bare",
    "headwear": "kirita",
    "jewelry": ("earrings", "armlets", "bangles", "anklets"),
    "muscle": 0.62,
    "trim": "#e0b44a",
    "face": "oval",
}

INDRA_ATTACKER_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "tan",
    "hair": "long",
    "hair_color": "black",
    "lower": "dhoti",
    "lower_color": "#d9462b",
    "upper": "bare",
    "headwear": "kirita",
    "jewelry": ("earrings", "armlets", "bangles", "anklets"),
    "muscle": 0.72,
    "trim": "#f0c846",
    "face": "oval",
}

PARASHURAMA_ATTACKER_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "tan",
    "hair": "topknot",
    "hair_color": "black",
    "beard": "short",
    "lower": "dhoti",
    "lower_color": "#d97b29",
    "upper": "bare",
    "headwear": None,
    "jewelry": ("earrings", "armlets", "bangles"),
    "muscle": 0.85,
    "trim": "#e0b44a",
    "face": "square",
}

SHIVA_ATTACKER_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "fair",
    "hair": "topknot",
    "hair_color": "black",
    "lower": "dhoti",
    "lower_color": "#d6822c",
    "upper": "bare",
    "headwear": None,
    "jewelry": ("earrings", "armlets", "bangles", "anklets"),
    "muscle": 0.76,
    "trim": "#e0b44a",
    "face": "oval",
}

KARTIKEYA_ATTACKER_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "tan",
    "hair": "long",
    "hair_color": "black",
    "lower": "dhoti",
    "lower_color": "#c9322c",
    "upper": "bare",
    "headwear": "kirita",
    "jewelry": ("earrings", "armlets", "bangles", "anklets"),
    "muscle": 0.68,
    "trim": "#f5c528",
    "face": "oval",
}

ASURA_TARGET_SPEC: Dict[str, Any] = {
    "gender": "male",
    "skin": "brown",
    "hair": "long",
    "hair_color": "black",
    "beard": "short",
    "lower": "dhoti",
    "lower_color": "#7b2232",
    "upper": "bare",
    "headwear": None,
    "jewelry": ("earrings", "armlets", "bangles"),
    "muscle": 0.86,
    "trim": "#d8a84a",
    "face": "square",
}

# Distinct mythology enemy presets for multi-target ricochet formations
RICOCHET_TARGET_SPECS: Tuple[Dict[str, Any], ...] = (
    # Target 1: Vanguard crimson-dhoti swordsman
    dict(ASURA_TARGET_SPEC, hit_weapon="khadga"),
    # Target 2: Mid-line royal-plum mace warrior
    {
        "gender": "male",
        "skin": "dark",
        "hair": "topknot",
        "hair_color": "black",
        "beard": "short",
        "lower": "dhoti",
        "lower_color": "#3c2a5c",
        "upper": "bare",
        "headwear": None,
        "jewelry": ("earrings", "armlets", "bangles"),
        "muscle": 0.90,
        "trim": "#c8a04a",
        "face": "square",
        "hit_weapon": "gada_spiked",
    },
    # Target 3: Rear-guard burnt-ochre spearman
    {
        "gender": "male",
        "skin": "brown",
        "hair": "long",
        "hair_color": "black",
        "beard": "short",
        "lower": "dhoti",
        "lower_color": "#8f4a24",
        "upper": "bare",
        "headwear": None,
        "jewelry": ("earrings", "armlets", "bangles", "anklets"),
        "muscle": 0.84,
        "trim": "#e0b44a",
        "face": "square",
        "hit_weapon": "shula",
    },
)


# =====================================================================
# 1. EXTENSIBLE PROJECTILE SPEC & WEAPONS REGISTRY
# =====================================================================

@dataclass
class ProjectileSpec:
    """Extensible declarative specification for any thrown weapon in the 5-phase & ricochet engine.

    Plug in any new weapon in 5 lines::

        register_weapon("tomara", ProjectileSpec(
            name="tomara", label="Tomara Javelin", prop_name="tomara",
            returns=False, spin_mode="arrow_aligned", trail_style="golden_plasma",
        ))
    """

    name: str
    label: str
    prop_name: str
    returns: bool = True
    spin_mode: str = "tumble"  # "discus_3d" | "tumble" | "arrow_aligned"
    spin_rate: float = 4.0  # revolutions per flight segment
    trail_style: str = "fire_ribbon"  # "fire_ribbon" | "lightning" | "steel_blur" | "trident_beam" | "golden_plasma"
    impact_style: str = "orbit_slash"  # "orbit_slash" | "lightning_strike" | "heavy_cleave" | "fire_burst" | "solar_pierce"
    catch_style: str = "palm_grip"  # "fingertip" | "palm_grip"
    primary_color: str = GOLD
    secondary_color: str = FIRE_ORANGE
    glow_color: str = GOLD_L
    accent_color: str = FIRE_AMBER
    outbound_arc: float = -72.0  # px vertical curve offset (- = upward arc, + = low whip)
    return_arc: float = -235.0  # px dramatic soaring return arc
    scale: float = 1.0
    pivot_dy: float = -120.0  # local design-space Y center of mass
    hold_deg_windup: float = -62.0
    hold_deg_catch: float = 14.0
    default_attacker: Dict[str, Any] = field(default_factory=lambda: dict(cm.DEFAULT_HERO_SPEC))
    default_target: Dict[str, Any] = field(default_factory=lambda: dict(ASURA_TARGET_SPEC))
    default_backdrop: str = "dusk"
    custom_renderer: Optional[Callable[..., str]] = None


WEAPONS: Dict[str, ProjectileSpec] = {
    "chakra": ProjectileSpec(
        name="chakra",
        label="Sudarshana Chakra",
        prop_name="chakra_d",
        returns=True,
        spin_mode="discus_3d",
        spin_rate=6.0,
        trail_style="fire_ribbon",
        impact_style="orbit_slash",
        catch_style="fingertip",
        primary_color="#f5c528",
        secondary_color=FIRE_ORANGE,
        glow_color="#fff4c2",
        accent_color="#f0a430",
        outbound_arc=48.0,   # fast dipping-then-rising homing whip
        return_arc=-220.0,   # dramatic soaring upper boomerang return
        scale=1.0,
        pivot_dy=-92.0,
        hold_deg_windup=-45.0,
        hold_deg_catch=0.0,
        default_attacker=dict(VISHNU_ATTACKER_SPEC),
        default_target=dict(ASURA_TARGET_SPEC),
        default_backdrop="celestial",
    ),
    "vajra": ProjectileSpec(
        name="vajra",
        label="Indra's Vajra",
        prop_name="vajra",
        returns=True,
        spin_mode="tumble",
        spin_rate=4.6,
        trail_style="lightning",
        impact_style="lightning_strike",
        catch_style="palm_grip",
        primary_color="#e8c05c",
        secondary_color="#6a9ed6",
        glow_color="#fff4ca",
        accent_color="#c8dcff",
        outbound_arc=-88.0,
        return_arc=-215.0,
        scale=1.18,
        pivot_dy=-130.0,
        hold_deg_windup=-68.0,
        hold_deg_catch=18.0,
        default_attacker=dict(INDRA_ATTACKER_SPEC),
        default_target=dict(ASURA_TARGET_SPEC),
        default_backdrop="storm",
    ),
    "parashu": ProjectileSpec(
        name="parashu",
        label="Parashu Battle-Axe",
        prop_name="parashu",
        returns=True,
        spin_mode="tumble",
        spin_rate=3.8,
        trail_style="steel_blur",
        impact_style="heavy_cleave",
        catch_style="palm_grip",
        primary_color="#d4d6dc",
        secondary_color="#7b8fa8",
        glow_color="#fff4ca",
        accent_color="#ffd678",
        outbound_arc=-96.0,
        return_arc=-228.0,
        scale=0.88,
        pivot_dy=-115.0,
        hold_deg_windup=-70.0,
        hold_deg_catch=16.0,
        default_attacker=dict(PARASHURAMA_ATTACKER_SPEC),
        default_target=dict(ASURA_TARGET_SPEC),
        default_backdrop="dusk",
    ),
    "trishula": ProjectileSpec(
        name="trishula",
        label="Blazing Trishula",
        prop_name="trishula_d",
        returns=True,
        spin_mode="arrow_aligned",
        spin_rate=0.0,
        trail_style="trident_beam",
        impact_style="fire_burst",
        catch_style="palm_grip",
        primary_color="#e87a24",
        secondary_color="#c83b2b",
        glow_color="#fff0c4",
        accent_color="#d95c26",
        outbound_arc=-42.0,
        return_arc=-195.0,
        scale=0.86,
        pivot_dy=-145.0,
        hold_deg_windup=-58.0,
        hold_deg_catch=12.0,
        default_attacker=dict(SHIVA_ATTACKER_SPEC),
        default_target=dict(ASURA_TARGET_SPEC),
        default_backdrop="crimson",
    ),
    "vel": ProjectileSpec(
        name="vel",
        label="Kartikeya's Vel",
        prop_name="vel",
        returns=True,
        spin_mode="arrow_aligned",
        spin_rate=0.0,
        trail_style="golden_plasma",
        impact_style="solar_pierce",
        catch_style="palm_grip",
        primary_color="#f5c528",
        secondary_color="#e87a24",
        glow_color="#fff9d6",
        accent_color="#ffe270",
        outbound_arc=-48.0,
        return_arc=-205.0,
        scale=0.86,
        pivot_dy=-180.0,
        hold_deg_windup=-55.0,
        hold_deg_catch=10.0,
        default_attacker=dict(KARTIKEYA_ATTACKER_SPEC),
        default_target=dict(ASURA_TARGET_SPEC),
        default_backdrop="golden",
    ),
}


def register_weapon(name: str, spec: ProjectileSpec) -> ProjectileSpec:
    """Register a custom ProjectileSpec into the global WEAPONS registry."""
    key = str(name).lower().strip()
    WEAPONS[key] = spec
    return spec


def get_weapon_spec(weapon: Any) -> ProjectileSpec:
    """Resolve a weapon name or ProjectileSpec instance."""
    if isinstance(weapon, ProjectileSpec):
        return weapon
    key = str(weapon).lower().strip()
    aliases = {
        "sudarshana": "chakra",
        "sudarshana_chakra": "chakra",
        "discus": "chakra",
        "thunderbolt": "vajra",
        "axe": "parashu",
        "battle_axe": "parashu",
        "trident": "trishula",
        "spear": "vel",
    }
    key = aliases.get(key, key)
    if key not in WEAPONS:
        raise ValueError(f"Unknown weapon {weapon!r}. Supported: {sorted(WEAPONS.keys())}")
    return WEAPONS[key]


def get_front_phase_info(t: float) -> Tuple[str, float]:
    """Return `(phase_name, local_u in [0, 1])` for front/3-4 perspective POV timeline `t in [0, 1]`."""
    t = _clamp01(t)
    for name, t0, t1 in FRONT_PHASE_BOUNDS:
        if t <= t1 or name == "catch":
            u = _clamp01((t - t0) / max(1e-6, t1 - t0))
            return name, u
    return "catch", 1.0


def get_phase_info(t: float, view: str = "side") -> Tuple[str, float]:
    """Return `(phase_name, local_u in [0, 1])` for single-target normalized timeline `t in [0, 1]`."""
    if _normalize_view(view) in ("front", "three_quarter"):
        return get_front_phase_info(t)
    t = _clamp01(t)
    for name, t0, t1 in PHASE_BOUNDS:
        if t <= t1 or name == "catch":
            u = _clamp01((t - t0) / max(1e-6, t1 - t0))
            return name, u
    return "catch", 1.0


def get_ricochet_schedule(n_targets: int) -> Dict[str, Any]:
    """Return normalized timeline bounds for a multi-target ricochet chain (`n_targets >= 2`).

    3-target schedule (canonical):
      - Windup:    `0.00 -> 0.14`
      - Leg 1:     `0.14 -> 0.32` (Impact 1 at `0.32`)
      - Leg 2:     `0.32 -> 0.50` (Impact 2 at `0.50`)
      - Leg 3:     `0.50 -> 0.66` (Impact 3 at `0.66`)
      - Return:    `0.66 -> 0.88`
      - Catch:     `0.88 -> 1.00`

    2-target schedule:
      - Windup:    `0.00 -> 0.14`
      - Leg 1:     `0.14 -> 0.38` (Impact 1 at `0.38`)
      - Leg 2:     `0.38 -> 0.64` (Impact 2 at `0.64`)
      - Return:    `0.64 -> 0.88`
      - Catch:     `0.88 -> 1.00`
    """
    try:
        _nt_f = float(n_targets)
        n = max(2, int(_nt_f)) if math.isfinite(_nt_f) else 3
    except (TypeError, ValueError, OverflowError):
        n = 3
    windup_end = 0.14
    catch_start = 0.88

    if n == 3:
        legs = [(0.14, 0.32), (0.32, 0.50), (0.50, 0.66)]
        ret_start = 0.66
    elif n == 2:
        legs = [(0.14, 0.38), (0.38, 0.64)]
        ret_start = 0.64
    else:
        ret_start = 0.66
        span = (ret_start - windup_end) / float(n)
        legs = [
            (round(windup_end + i * span, 4), round(windup_end + (i + 1) * span, 4))
            for i in range(n)
        ]

    impacts = [t1 for (_, t1) in legs]
    return {
        "n_targets": n,
        "windup": (0.00, windup_end),
        "legs": legs,
        "impacts": impacts,
        "return": (ret_start, catch_start),
        "catch": (catch_start, 1.00),
    }


def get_ricochet_phase_info(t: float, n_targets: int = 3) -> Tuple[str, float, int]:
    """Return `(phase_name, local_u in [0, 1], leg_index)` for a multi-target ricochet timeline."""
    u = _clamp01(t)
    sched = get_ricochet_schedule(n_targets)
    w0, w1 = sched["windup"]
    if u < w1:
        return "windup", _clamp01((u - w0) / max(1e-6, w1 - w0)), -1

    # Highlight tight impact window right around each target strike (e.g. t=0.33 for hit_t=0.32)
    for idx, ht in enumerate(sched["impacts"]):
        if (ht - 0.015) <= u <= (ht + 0.025):
            iu = _clamp01((u - (ht - 0.015)) / 0.04)
            return f"impact_t{idx + 1}", iu, idx

    for idx, (l0, l1) in enumerate(sched["legs"]):
        if u <= l1:
            lu = _clamp01((u - l0) / max(1e-6, l1 - l0))
            pname = "launch_t1" if idx == 0 else f"ricochet_t{idx + 1}"
            return pname, lu, idx

    r0, r1 = sched["return"]
    if u < r1:
        ru = _clamp01((u - r0) / max(1e-6, r1 - r0))
        return "return", ru, n_targets

    c0, c1 = sched["catch"]
    return "catch", _clamp01((u - c0) / max(1e-6, c1 - c0)), n_targets + 1


# =====================================================================
# 2. ATTACKER & TARGET KINEMATIC POSES (Single & Multi-Target Synced)
# =====================================================================

def _attacker_pose(
    spec: ProjectileSpec,
    t: float,
    facing: int = 1,
    windup_end: float = 0.18,
    catch_start: float = 0.86,
) -> Dict[str, Any]:
    """Build synchronized side-view attacker pose supporting both single-target and ricochet timings."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    is_fingertip = (spec.catch_style == "fingertip")

    # Catch arm angles: extended clearly forward-up so Chakra/weapons NEVER overlap Kirita crown!
    c_u = 104.0 if is_fingertip else 90.0
    c_f = 144.0 if is_fingertip else 118.0
    c_hand = "point" if is_fingertip else "open"

    # Anchor key times dynamically to windup_end & catch_start (identical to original for 0.18 / 0.86!)
    t_coil = max(0.06, windup_end - 0.04)
    t_rel = windup_end + 0.01
    t_follow = min(catch_start - 0.30, t_rel + 0.15)
    t_hold = max(t_follow + 0.12, catch_start - 0.24)
    t_prep = catch_start - 0.12
    t_lock = catch_start - 0.01
    t_abs = min(0.95, catch_start + 0.03)

    keys = [
        # 0.00: Heroic overhead-back coiled windup (weapon held high in clear sky, zero border clip!)
        (0.00, dict(
            u_n=196, f_n=224, h_deg=spec.hold_deg_windup * 0.65,
            u_f=78, f_f=106, f_dx=74, b_dx=-126, hip=486, dx=-14,
            tilt=-10, lean=-5, ht=-3, sq=-0.04, fl=0.06, bl=0.0,
            hair=12, cloth=10, expr="stern", mouth="stern", hand_n="fist",
        )),
        # Peak deep athletic overhead-back coil (weapon blazing high behind shoulder!)
        (t_coil, dict(
            u_n=212, f_n=244, h_deg=spec.hold_deg_windup,
            u_f=94, f_f=114, f_dx=48, b_dx=-158, hip=456, dx=-34,
            tilt=-17, lean=-8, ht=-6, sq=-0.075, fl=0.16, bl=0.0,
            hair=22, cloth=19, expr="angry", mouth="grit", hand_n="fist",
        ), "in"),
        # Explosive whip-forward release!
        (t_rel, dict(
            u_n=96, f_n=112, h_deg=76,
            u_f=-18, f_f=12, f_dx=198, b_dx=-162, hip=448, dx=68,
            tilt=17, lean=8, ht=3, sq=0.075, fl=0.05, bl=0.0,
            hair=-24, cloth=-20, expr="angry", mouth="ah", hand_n="open",
        ), "in3"),
        # Dynamic follow-through watching outbound flight
        (t_follow, dict(
            u_n=104, f_n=118, h_deg=86,
            u_f=-34, f_f=-6, f_dx=210, b_dx=-168, hip=452, dx=82,
            tilt=15, lean=6, ht=2, sq=-0.02, fl=0.0, bl=0.0,
            hair=-14, cloth=-12, expr="stern", mouth="grit", hand_n="open",
        ), "out"),
        # Holding strong follow-through during target impact(s)
        (t_hold, dict(
            u_n=92, f_n=110, h_deg=78,
            u_f=-14, f_f=24, f_dx=184, b_dx=-146, hip=468, dx=64,
            tilt=10, lean=4, ht=1, sq=0.0, fl=0.0, bl=0.0,
            hair=-6, cloth=-6, expr="stern", mouth="stern", hand_n="open",
        ), "inout"),
        # Transitioning to poised catching stance, raising catching hand!
        (t_prep, dict(
            u_n=c_u - 12.0, f_n=c_f - 10.0, h_deg=spec.hold_deg_catch,
            u_f=26, f_f=68, f_dx=126, b_dx=-114, hip=498, dx=22,
            tilt=-2, lean=-1, ht=-4, sq=0.015, fl=0.0, bl=0.0,
            hair=6, cloth=5, expr="stern", mouth="stern", hand_n=c_hand,
        ), "inout"),
        # Hand raised & locked on incoming weapon
        (t_lock, dict(
            u_n=c_u, f_n=c_f, h_deg=spec.hold_deg_catch,
            u_f=18, f_f=60, f_dx=118, b_dx=-108, hip=504, dx=16,
            tilt=-3, lean=-1, ht=-5, sq=0.02, fl=0.0, bl=0.0,
            hair=10, cloth=8, expr="stern", mouth="stern", hand_n=c_hand,
        ), "out"),
        # Catch absorption recoil (subtle squash + hand dip!)
        (t_abs, dict(
            u_n=c_u - 10.0, f_n=c_f - 6.0, h_deg=spec.hold_deg_catch - 6.0,
            u_f=12, f_f=52, f_dx=128, b_dx=-116, hip=490, dx=8,
            tilt=-6, lean=-3, ht=-4, sq=-0.045, fl=0.0, bl=0.0,
            hair=14, cloth=12, expr="stern", mouth="mm", hand_n="point" if is_fingertip else "fist",
        ), "in"),
        # 1.00: Confident heroic recovery with weapon spinning/held!
        (1.00, dict(
            u_n=c_u - 2.0, f_n=c_f - 2.0, h_deg=spec.hold_deg_catch,
            u_f=20, f_f=62, f_dx=112, b_dx=-104, hip=508, dx=12,
            tilt=-2, lean=0, ht=-3, sq=0.0, fl=0.0, bl=0.0,
            hair=4, cloth=3, expr="happy" if is_fingertip else "stern", mouth="smile" if is_fingertip else "stern",
            hand_n="point" if is_fingertip else "fist",
        ), "out"),
    ]
    k = _kf_dict(keys, u)
    phase, _ = get_phase_info(u)

    near_arm = cm.side_arm(
        "near", fd, k["u_n"], k["f_n"], hand=k["hand_n"],
        hold=None, hold_deg=k["h_deg"],
    )
    far_arm = cm.side_arm(
        "far", fd, k["u_f"], k["f_f"], hand="open" if u < (t_prep - 0.04) else "fist",
        hold=None,
    )
    _, _, wn = cm.arm_joints_design("near", fd, k["u_n"], k["f_n"])
    _, _, wf = cm.arm_joints_design("far", fd, k["u_f"], k["f_f"])
    tip = cm.weapon_tip_design(wn, fd, k["h_deg"], length=220.0)

    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
    )

    dust_prog = _clamp01((u - windup_end) / 0.20) if windup_end <= u <= (windup_end + 0.20) else -1.0
    return dict(
        move="projectile_attacker",
        t=u,
        facing=fd,
        phase=phase,
        arms=[far_arm, near_arm],
        legs=legs,
        hip_h=k["hip"],
        dx=fd * k["dx"],
        dy=0.0,
        tilt=fd * k["tilt"],
        lean=fd * k["lean"],
        head_tilt=fd * k["ht"],
        squash_x=1.0 - k["sq"],
        squash_y=1.0 + k["sq"],
        hair_sway=fd * k["hair"],
        cloth_sway=fd * k["cloth"],
        pallu_sway=fd * k["cloth"] * 0.9,
        neck_sway=fd * k["cloth"] * 0.7,
        jewel_sway=fd * k["cloth"] * 0.85,
        expression=k["expr"],
        mouth=k["mouth"],
        brow_dy=0.0,
        gaze=(fd * 0.4, -0.15 if t_hold <= u <= catch_start else 0.0),
        eye_pop=0.25 if (windup_end - 0.02) <= u <= (windup_end + 0.10) else None,
        weapon_tip_design=tip,
        hand_near_design=wn,
        hand_far_design=wf,
        hold_deg=k["h_deg"],
        fx_spec=dict(
            dust_foot="back" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
        ),
    )


def _target_pose(
    t: float,
    facing: int = -1,
    hit_weapon: str = "khadga",
    hit_t: float = 0.44,
    knockback_scale: float = 1.0,
) -> Dict[str, Any]:
    """Build synchronized target figure pose relative to `hit_t`:
    Menacing guard -> Alarm flinch (`hit_t - 0.02`) -> Violent chest-crunch impact (`hit_t + 0.04`) ->
    Peak knockback skid (`hit_t + 0.14`) -> Heel-catch deceleration (`hit_t + 0.28`) -> Staggered guard.
    """
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    kb = float(knockback_scale)

    t_guard = max(0.05, hit_t - 0.10)
    t_flinch = max(t_guard + 0.01, hit_t - 0.01)
    t_crunch = min(0.96, hit_t + 0.04)
    t_skid = min(0.97, hit_t + 0.14)
    t_heel = min(0.985, hit_t + 0.30)

    keys = [
        # Menacing forward-leaning rival guard
        (0.00, dict(
            u_n=54, f_n=104, h_deg=32, u_f=68, f_f=112,
            f_dx=108, b_dx=-102, hip=504, dx=0,
            tilt=6, lean=3, ht=2, sq=0.0, fl=0.0, bl=0.0,
            hair=2, cloth=2, expr="angry", mouth="grit", eye_pop=0.0,
        )),
        (t_guard, dict(
            u_n=62, f_n=112, h_deg=38, u_f=78, f_f=118,
            f_dx=116, b_dx=-108, hip=496, dx=8,
            tilt=8, lean=4, ht=2, sq=-0.02, fl=0.0, bl=0.0,
            hair=-4, cloth=-3, expr="angry", mouth="grit", eye_pop=0.1,
        ), "inout"),
        # Sudden alarm flinch just before strike!
        (t_flinch, dict(
            u_n=84, f_n=128, h_deg=18, u_f=96, f_f=138,
            f_dx=102, b_dx=-118, hip=488, dx=-6 * kb,
            tilt=-4, lean=-2, ht=-4, sq=-0.04, fl=0.0, bl=0.0,
            hair=8, cloth=6, expr="shock", mouth="oh", eye_pop=0.45,
        ), "in"),
        # DIRECT IMPACT! Violent chest-crunch & snap-back recoil!
        (t_crunch, dict(
            u_n=-18, f_n=28, h_deg=-42, u_f=122, f_f=152,
            f_dx=152, b_dx=-164, hip=462, dx=-76 * kb,
            tilt=-24, lean=-14, ht=-14, sq=-0.085, fl=0.38, bl=0.0,
            hair=28, cloth=26, expr="shock", mouth="ah", eye_pop=0.85,
        ), "in3"),
        # Peak knockback skid backward (sliding across ground, front foot lifted!)
        (t_skid, dict(
            u_n=-32, f_n=14, h_deg=-58, u_f=134, f_f=162,
            f_dx=178, b_dx=-186, hip=452, dx=-136 * kb,
            tilt=-28, lean=-16, ht=-16, sq=0.05, fl=0.28, bl=0.0,
            hair=34, cloth=30, expr="shock", mouth="ah", eye_pop=0.75,
        ), "out"),
        # Hard heel-catch skid deceleration
        (t_heel, dict(
            u_n=14, f_n=62, h_deg=-16, u_f=82, f_f=124,
            f_dx=156, b_dx=-158, hip=466, dx=-154 * kb,
            tilt=-14, lean=-8, ht=-8, sq=-0.055, fl=0.0, bl=0.0,
            hair=16, cloth=14, expr="angry", mouth="grit", eye_pop=0.3,
        ), "out"),
        # 1.00: Staggered/beaten low guard, clearly displaced backward!
        (1.00, dict(
            u_n=32, f_n=82, h_deg=14, u_f=54, f_f=96,
            f_dx=132, b_dx=-136, hip=476, dx=-148 * kb,
            tilt=-8, lean=-4, ht=-4, sq=-0.02, fl=0.0, bl=0.0,
            hair=6, cloth=5, expr="angry", mouth="grit", eye_pop=0.1,
        ), "inout"),
    ]
    k = _kf_dict(keys, u)
    near_arm = cm.side_arm(
        "near", fd, k["u_n"], k["f_n"], hand="fist",
        hold=hit_weapon, hold_deg=k["h_deg"],
    )
    far_arm = cm.side_arm(
        "far", fd, k["u_f"], k["f_f"], hand="open",
        hold=None,
    )
    _, _, wn = cm.arm_joints_design("near", fd, k["u_n"], k["f_n"])
    _, _, wf = cm.arm_joints_design("far", fd, k["u_f"], k["f_f"])
    tip = cm.weapon_tip_design(wn, fd, k["h_deg"], length=280.0)
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
    )

    # Skid dust during knockback slide!
    dust_start = hit_t + 0.03
    dust_prog = _clamp01((u - dust_start) / 0.28) if dust_start <= u <= (dust_start + 0.28) else -1.0
    return dict(
        move="projectile_target",
        t=u,
        facing=fd,
        arms=[far_arm, near_arm],
        legs=legs,
        hip_h=k["hip"],
        dx=fd * k["dx"],
        dy=0.0,
        tilt=fd * k["tilt"],
        lean=fd * k["lean"],
        head_tilt=fd * k["ht"],
        squash_x=1.0 - k["sq"],
        squash_y=1.0 + k["sq"],
        hair_sway=fd * k["hair"],
        cloth_sway=fd * k["cloth"],
        pallu_sway=fd * k["cloth"] * 0.9,
        neck_sway=fd * k["cloth"] * 0.7,
        jewel_sway=fd * k["cloth"] * 0.85,
        expression=k["expr"],
        mouth=k["mouth"],
        brow_dy=0.0,
        gaze=(fd * 0.4, -0.15 if (hit_t + 0.18) <= u <= 0.88 else 0.0),
        eye_pop=k["eye_pop"] if k["eye_pop"] > 0.05 else None,
        weapon_tip_design=tip,
        hand_near_design=wn,
        hand_far_design=wf,
        fx_spec=dict(
            dust_foot="back" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
        ),
    )


# =====================================================================
# 3. 5-PHASE & MULTI-TARGET RICOCHET FLIGHT PHYSICS ENGINE
# =====================================================================

@dataclass
class ProjectileKinematics:
    phase: str
    phase_u: float
    t: float
    x: float
    y: float
    tx: float
    ty: float
    angle_deg: float
    tilt_deg: float
    yaw_deg: float
    spin_speed: float
    glow: float
    scale: float
    is_held: bool
    trail_pts: List[Tuple[float, float]]
    impact_u: float  # -1 if inactive, else [0..1] (single-target or max active impact)
    catch_u: float   # -1 if inactive, else [0..1]
    orbit_front: bool = True
    impact_us: List[float] = field(default_factory=list)
    active_leg: int = -1
    trail_scales: List[float] = field(default_factory=list)
    persp_scale: float = 1.0


def _eval_flight_curve(
    spec: ProjectileSpec,
    t: float,
    release_pt: Tuple[float, float],
    strike_pt: Tuple[float, float],
    catch_pt: Tuple[float, float],
    facing: int,
    res_k: float,
) -> Tuple[Tuple[float, float], Tuple[float, float], bool]:
    """Evaluate continuous screen position `(x, y)` and tangent `(tx, ty)` for single-target `t in [0.18, 0.86]`."""
    fd = 1 if facing >= 0 else -1
    dx_span = strike_pt[0] - release_pt[0]

    # Outbound homing Bezier control points
    out_arc = spec.outbound_arc * res_k
    o_p0 = release_pt
    o_p1 = (release_pt[0] + dx_span * 0.32, release_pt[1] + out_arc * 1.15)
    o_p2 = (release_pt[0] + dx_span * 0.72, strike_pt[1] + out_arc * 0.55)
    o_p3 = strike_pt

    # Strike exit point (slightly past/around target for smooth banking into return arc)
    exit_pt = (strike_pt[0] + fd * 56.0 * res_k, strike_pt[1] - 46.0 * res_k)

    # Dramatic soaring return Bezier control points
    ret_arc = spec.return_arc * res_k
    r_p0 = exit_pt
    r_p1 = (strike_pt[0] + fd * 72.0 * res_k, strike_pt[1] + ret_arc * 0.96)
    r_p2 = (catch_pt[0] + dx_span * 0.28, catch_pt[1] + ret_arc * 0.98)
    r_p3 = catch_pt

    if t < 0.44:
        u_out = _clamp01((t - 0.18) / (0.44 - 0.18))
        eu = _launch_accel_curve(u_out, whip=0.34)
        pt = _cubic_bezier(o_p0, o_p1, o_p2, o_p3, eu)
        tan = _cubic_bezier_tan(o_p0, o_p1, o_p2, o_p3, eu)
        return pt, tan, True

    if t <= 0.58:
        u_st = _clamp01((t - 0.44) / (0.58 - 0.44))
        if spec.impact_style == "orbit_slash":
            ang = -math.pi * 0.85 + u_st * math.pi * 1.45
            rx = 74.0 * res_k
            ry = 34.0 * res_k
            cx = strike_pt[0] + fd * (18.0 + 26.0 * u_st) * res_k
            cy = strike_pt[1] - 18.0 * u_st * res_k
            px = cx + fd * math.cos(ang) * rx
            py = cy + math.sin(ang) * ry
            blend = _clamp01((u_st - 0.68) / 0.32)
            px = _lerp(px, exit_pt[0], blend)
            py = _lerp(py, exit_pt[1], blend)
            tx = -fd * math.sin(ang) * rx
            ty = math.cos(ang) * ry
            return (px, py), (tx, ty), (math.sin(ang) >= -0.15)
        else:
            eu = _ease(u_st, "out")
            bite_x = strike_pt[0] + fd * 28.0 * res_k * math.sin(math.pi * u_st)
            px = _lerp(bite_x, exit_pt[0], eu ** 1.35)
            py = _lerp(strike_pt[1], exit_pt[1], eu ** 1.15) - 18.0 * res_k * math.sin(math.pi * u_st)
            return (px, py), (exit_pt[0] - strike_pt[0], exit_pt[1] - strike_pt[1]), True

    # Return phase [0.58..0.86]
    u_ret = _clamp01((t - 0.58) / (0.86 - 0.58))
    if spec.returns:
        eu = _return_decel_curve(u_ret, power=1.62)
        pt = _cubic_bezier(r_p0, r_p1, r_p2, r_p3, eu)
        tan = _cubic_bezier_tan(r_p0, r_p1, r_p2, r_p3, eu)
        return pt, tan, True
    else:
        px = exit_pt[0] + fd * 420.0 * res_k * u_ret
        py = exit_pt[1] - 40.0 * res_k * u_ret
        return (px, py), (fd * 1.0, -0.1), True


def _eval_ricochet_curve(
    spec: ProjectileSpec,
    t: float,
    release_pt: Tuple[float, float],
    strike_pts: Sequence[Tuple[float, float]],
    catch_pt: Tuple[float, float],
    sched: Dict[str, Any],
    facing: int,
    res_k: float,
) -> Tuple[Tuple[float, float], Tuple[float, float], bool, int]:
    """Evaluate continuous piecewise Bezier ricochet chain for `t in [windup_end, catch_start]`.

    Produces crisp, high-energy banking arcs between consecutive targets (`strike_pts[i] -> strike_pts[i+1]`)
    followed by a soaring boomerang return arc from `strike_pts[-1]` back to `catch_pt`.
    """
    fd = 1 if facing >= 0 else -1
    legs = sched["legs"]
    pts = list(strike_pts) if strike_pts else []
    if not pts:
        pts.append((release_pt[0] + fd * 360.0 * res_k, release_pt[1] - 20.0 * res_k))
    while len(pts) < max(2, len(legs)):
        pts.append((pts[-1][0] + fd * 180.0 * res_k, pts[-1][1] - 18.0 * res_k))
    strike_pts = pts
    n_t = len(strike_pts)

    # 1. Check each outbound / ricochet leg
    for idx, (l0, l1) in enumerate(legs):
        if t <= l1 or (idx == n_t - 1 and not spec.returns):
            u_leg = _clamp01((t - l0) / max(1e-6, l1 - l0))
            p0 = release_pt if idx == 0 else strike_pts[idx - 1]
            p3 = strike_pts[idx]
            dx = p3[0] - p0[0]
            dy = p3[1] - p0[1]

            if idx == 0:
                # Explosive launch homing whip to Target 1
                arc_y = spec.outbound_arc * 0.85 * res_k
                p1 = (p0[0] + dx * 0.34, p0[1] + arc_y)
                p2 = (p0[0] + dx * 0.72, p3[1] + arc_y * 0.45)
                eu = _launch_accel_curve(u_leg, whip=0.32)
            else:
                # Sharp anime ricochet bank! Whip high/outward off previous target then snap into next target
                bank_dir = -1.0 if (idx % 2 == 1) else 0.78
                lift = (148.0 if idx % 2 == 1 else 96.0) * res_k * bank_dir
                # Crisp upward-forward bank off Target 1 clearing its head cleanly into Target 2!
                p1 = (p0[0] + dx * 0.24 - fd * 14.0 * res_k, p0[1] + lift)
                p2 = (p0[0] + dx * 0.76, p3[1] + lift * 0.52)
                eu = _ease(u_leg, "inout") * 0.35 + (u_leg ** 1.04) * 0.65

            pt = _cubic_bezier(p0, p1, p2, p3, eu)
            tan = _cubic_bezier_tan(p0, p1, p2, p3, eu)
            return pt, tan, True, idx

    # 2. Soaring Boomerang Return Arc from last target back to catching hand!
    r0, r1 = sched["return"]
    u_ret = _clamp01((t - r0) / max(1e-6, r1 - r0))
    last_pt = strike_pts[-1]
    dx_total = last_pt[0] - catch_pt[0]

    if spec.returns:
        # High sweeping overhead boomerang arc clearing all targets cleanly!
        ret_arc = min(spec.return_arc, -248.0) * res_k
        rp0 = last_pt
        rp1 = (last_pt[0] + fd * 96.0 * res_k, last_pt[1] + ret_arc * 1.04)
        rp2 = (catch_pt[0] + dx_total * 0.26, catch_pt[1] + ret_arc * 1.02)
        rp3 = catch_pt
        eu = _return_decel_curve(u_ret, power=1.56)
        pt = _cubic_bezier(rp0, rp1, rp2, rp3, eu)
        tan = _cubic_bezier_tan(rp0, rp1, rp2, rp3, eu)
        return pt, tan, True, n_t
    else:
        px = last_pt[0] + fd * 440.0 * res_k * u_ret
        py = last_pt[1] - 48.0 * res_k * u_ret
        return (px, py), (fd * 1.0, -0.12), True, n_t


def compute_projectile_trajectory(
    spec: ProjectileSpec,
    t: float,
    hand_pt: Tuple[float, float],
    release_pt: Tuple[float, float],
    strike_pt: Tuple[float, float],
    catch_pt: Tuple[float, float],
    hold_deg: float,
    facing: int = 1,
    w: int = 1280,
    h: int = 720,
) -> ProjectileKinematics:
    """Compute full 5-phase single-target physics kinematics for `spec` at normalized time `t in [0, 1]`."""
    _wf = _finite_num(w, 1280.0)
    _hf = _finite_num(h, 720.0)
    w = max(160, int(round(_wf))) if _wf > 0 else 1280
    h = max(160, int(round(_hf))) if _hf > 0 else 720
    t = _clamp01(t)
    fd = 1 if _finite_num(facing, 1.0) >= 0 else -1
    hold_deg = _finite_num(hold_deg, 0.0)
    _def_hand = (w * (0.25 if fd > 0 else 0.75), h * 0.50)
    hand_pt = _finite_pt(hand_pt, _def_hand)
    release_pt = _finite_pt(release_pt, hand_pt)
    strike_pt = _finite_pt(strike_pt, (release_pt[0] + fd * w * 0.45, release_pt[1]))
    catch_pt = _finite_pt(catch_pt, hand_pt)
    res_k = h / 720.0
    phase, u = get_phase_info(t)

    impact_u = _clamp01((t - 0.44) / 0.20) if 0.44 <= t <= 0.64 else -1.0
    catch_u = _clamp01((t - 0.86) / 0.14) if (spec.returns and t >= 0.86) else -1.0

    if phase == "windup":
        ant_dx, ant_dy = _launch_anticipation_offset(u, fd, res_k)
        ant_sc = _launch_anticipation_scale(u)
        if spec.spin_mode == "discus_3d":
            wx = hand_pt[0] - fd * 4.0 * res_k + ant_dx
            wy = hand_pt[1] - 28.0 * res_k + ant_dy
            ang = t * (1400.0 + 360.0 * (u ** 1.4))
            tilt = _lerp(18.0, 44.0, u ** 1.15)
            yaw = fd * _lerp(-16.0, 24.0, u)
            spd = _lerp(0.85, 1.72, u ** 1.2)
        else:
            wx = hand_pt[0] + ant_dx * 0.75
            wy = hand_pt[1] + ant_dy * 0.75
            ang = fd * (hold_deg - 10.0 * math.sin(math.pi * u))
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.25, 0.85, u ** 1.2)
        wx, wy = _clamp_pt((wx, wy), w, h, pad_x=42.0 * res_k, pad_y=42.0 * res_k)
        return ProjectileKinematics(
            phase=phase, phase_u=u, t=t,
            x=wx, y=wy, tx=float(fd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=0.75 + 0.75 * (u ** 1.3), scale=spec.scale * ant_sc,
            is_held=True, trail_pts=[], impact_u=impact_u, catch_u=catch_u,
            impact_us=[impact_u], active_leg=-1,
        )

    if phase == "catch" and spec.returns:
        if spec.catch_style == "fingertip":
            wx = hand_pt[0] + fd * 10.0 * res_k
            wy = hand_pt[1] - 34.0 * res_k
            ang = 1800.0 + u * 720.0
            tilt = _lerp(28.0, 12.0, _ease(u, "out"))
            yaw = fd * _lerp(-14.0, 4.0, _ease(u, "out"))
            spd = _lerp(1.35, 0.95, u)
        else:
            wx, wy = hand_pt
            ang = fd * _lerp(hold_deg - 16.0, hold_deg, _ease(u, "out"))
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.6, 0.15, u)
        wx, wy = _clamp_pt((wx, wy), w, h, pad_x=42.0 * res_k, pad_y=42.0 * res_k)
        return ProjectileKinematics(
            phase=phase, phase_u=u, t=t,
            x=wx, y=wy, tx=float(fd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=1.35 - 0.45 * u, scale=spec.scale,
            is_held=True, trail_pts=[], impact_u=impact_u, catch_u=catch_u,
            impact_us=[impact_u], active_leg=2,
        )

    # Airborne phases: outbound, strike, return (or post-pass if non-returning)
    pt, tan, orbit_front = _eval_flight_curve(
        spec, t, release_pt, strike_pt, catch_pt, fd, res_k,
    )
    tx, ty = tan
    tlen = max(1e-4, math.hypot(tx, ty))
    tx_n, ty_n = tx / tlen, ty / tlen
    tan_deg = math.degrees(math.atan2(ty_n, tx_n)) + 90.0

    trail_span = 0.14 if phase in ("outbound", "return") else 0.11
    n_trail = 16
    trail_pts: List[Tuple[float, float]] = []
    for i in range(n_trail):
        frac = i / float(n_trail - 1)
        ts = max(0.18, t - trail_span * (1.0 - frac))
        p_s, _, _ = _eval_flight_curve(
            spec, ts, release_pt, strike_pt, catch_pt, fd, res_k,
        )
        trail_pts.append(p_s)
    trail_pts[-1] = pt

    flight_elapsed = t - 0.18
    if spec.spin_mode == "discus_3d":
        ang = flight_elapsed * 360.0 * spec.spin_rate * 2.2
        if phase == "outbound":
            tilt = _lerp(56.0, 72.0, u)
            yaw = math.degrees(math.atan2(ty_n, tx_n)) * 0.45
            spd = 2.15
        elif phase == "strike":
            tilt = 66.0 - 12.0 * math.sin(math.pi * u)
            yaw = fd * (18.0 - 36.0 * u)
            spd = 2.35
        else:
            tilt = _lerp(68.0, 30.0, u ** 1.4)
            yaw = math.degrees(math.atan2(ty_n, tx_n)) * 0.25 * (1.0 - u)
            spd = _lerp(2.0, 1.35, u)
    elif spec.spin_mode == "tumble":
        ang = fd * (hold_deg + flight_elapsed * 360.0 * spec.spin_rate * 2.1)
        tilt = 0.0
        yaw = 0.0
        spd = 1.9 if phase != "return" else _lerp(1.8, 0.9, u)
    else:
        ang = tan_deg
        tilt = 0.0
        yaw = 0.0
        spd = 1.65 if phase != "return" else _lerp(1.5, 0.8, u)

    pad_x = max(64.0 * res_k, 0.055 * float(w))
    pad_y = max(64.0 * res_k, 0.090 * float(h))
    pt = _clamp_pt(pt, w, h, pad_x=pad_x, pad_y=pad_y)
    trail_pts = [_clamp_pt(p, w, h, pad_x=max(24.0 * res_k, 0.025 * float(w)), pad_y=max(24.0 * res_k, 0.035 * float(h))) for p in trail_pts]
    trail_pts[-1] = pt

    glow = 1.35 if phase == "strike" else (1.18 if phase == "outbound" else _lerp(1.20, 1.0, u))
    return ProjectileKinematics(
        phase=phase, phase_u=u, t=t,
        x=pt[0], y=pt[1], tx=tx_n, ty=ty_n,
        angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
        spin_speed=spd, glow=glow, scale=spec.scale,
        is_held=False, trail_pts=trail_pts,
        impact_u=impact_u, catch_u=catch_u, orbit_front=orbit_front,
        impact_us=[impact_u], active_leg=0,
    )


def compute_ricochet_trajectory(
    spec: ProjectileSpec,
    t: float,
    hand_pt: Tuple[float, float],
    release_pt: Tuple[float, float],
    strike_pts: Sequence[Tuple[float, float]],
    catch_pt: Tuple[float, float],
    hold_deg: float,
    facing: int = 1,
    w: int = 1280,
    h: int = 720,
) -> ProjectileKinematics:
    """Compute multi-target ricochet chain kinematics across `N >= 2` targets + boomerang return + catch."""
    t = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    res_k = h / 720.0
    pts = list(strike_pts) if strike_pts else []
    if not pts:
        pts.append((release_pt[0] + fd * 360.0 * res_k, release_pt[1] - 20.0 * res_k))
    while len(pts) < 2:
        pts.append((pts[-1][0] + fd * 180.0 * res_k, pts[-1][1] - 18.0 * res_k))
    strike_pts = pts
    n_t = len(strike_pts)
    sched = get_ricochet_schedule(n_t)
    w_end = sched["windup"][1]
    c_start = sched["catch"][0]
    impacts = sched["impacts"]

    phase, u, active_leg = get_ricochet_phase_info(t, n_t)

    # Per-target impact envelopes (each active for 0.16 timeline span right from hit_t)
    impact_dur = 0.16
    impact_us = [
        _clamp01((t - ht) / impact_dur) if (ht - 0.008) <= t <= (ht + impact_dur) else -1.0
        for ht in impacts
    ]
    active_impacts = [iu for iu in impact_us if iu >= 0.0]
    max_impact_u = min(active_impacts) if active_impacts else -1.0
    catch_u = _clamp01((t - c_start) / max(1e-6, 1.0 - c_start)) if (spec.returns and t >= c_start) else -1.0

    # 1. Windup (held at attacker's throwing hand)
    if t < w_end:
        wu = _clamp01(t / max(1e-6, w_end))
        if spec.spin_mode == "discus_3d":
            wx = hand_pt[0] - fd * 4.0 * res_k
            wy = hand_pt[1] - 28.0 * res_k
            ang = t * 1650.0
            tilt = _lerp(18.0, 44.0, wu)
            yaw = fd * _lerp(-14.0, 22.0, wu)
            spd = _lerp(0.95, 1.70, wu)
        else:
            wx, wy = hand_pt
            ang = fd * hold_deg
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.25, 0.75, wu)
        return ProjectileKinematics(
            phase="windup", phase_u=wu, t=t,
            x=wx, y=wy, tx=float(fd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=0.80 + 0.65 * wu, scale=spec.scale * 0.94,
            is_held=True, trail_pts=[], impact_u=max_impact_u, catch_u=catch_u,
            impact_us=impact_us, active_leg=-1,
        )

    # 2. Catch & Recover
    if t >= c_start and spec.returns:
        cu = _clamp01((t - c_start) / max(1e-6, 1.0 - c_start))
        if spec.catch_style == "fingertip":
            wx = hand_pt[0] + fd * 10.0 * res_k
            wy = hand_pt[1] - 32.0 * res_k
            ang = 2100.0 + cu * 720.0
            tilt = _lerp(28.0, 12.0, _ease(cu, "out"))
            yaw = fd * _lerp(-14.0, 4.0, _ease(cu, "out"))
            spd = _lerp(1.40, 0.95, cu)
        else:
            wx, wy = hand_pt
            ang = fd * _lerp(hold_deg - 16.0, hold_deg, _ease(cu, "out"))
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.65, 0.15, cu)
        return ProjectileKinematics(
            phase="catch", phase_u=cu, t=t,
            x=wx, y=wy, tx=float(fd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=1.38 - 0.45 * cu, scale=spec.scale * 0.94,
            is_held=True, trail_pts=[], impact_u=max_impact_u, catch_u=catch_u,
            impact_us=impact_us, active_leg=n_t + 1,
        )

    # 3. Airborne ricochet chain & soaring return arc
    pt, tan, orbit_front, leg_i = _eval_ricochet_curve(
        spec, t, release_pt, strike_pts, catch_pt, sched, fd, res_k,
    )
    tx, ty = tan
    tlen = max(1e-4, math.hypot(tx, ty))
    tx_n, ty_n = tx / tlen, ty / tlen
    tan_deg = math.degrees(math.atan2(ty_n, tx_n)) + 90.0

    # Longer, higher-resolution trail sampling so sharp V-shaped ricochet bends read clearly!
    trail_span = 0.17 if leg_i < n_t else 0.16
    n_trail = 22
    trail_pts: List[Tuple[float, float]] = []
    for i in range(n_trail):
        frac = i / float(n_trail - 1)
        ts = max(w_end, t - trail_span * (1.0 - frac))
        p_s, _, _, _ = _eval_ricochet_curve(
            spec, ts, release_pt, strike_pts, catch_pt, sched, fd, res_k,
        )
        trail_pts.append(p_s)
    trail_pts[-1] = pt

    flight_elapsed = t - w_end
    if spec.spin_mode == "discus_3d":
        ang = flight_elapsed * 360.0 * spec.spin_rate * 2.4
        if leg_i < n_t:
            tilt = 64.0 + 8.0 * math.sin(flight_elapsed * 18.0)
            yaw = math.degrees(math.atan2(ty_n, tx_n)) * 0.42
            spd = 2.35
        else:
            ru = _clamp01((t - sched["return"][0]) / max(1e-6, c_start - sched["return"][0]))
            tilt = _lerp(68.0, 28.0, ru ** 1.35)
            yaw = math.degrees(math.atan2(ty_n, tx_n)) * 0.25 * (1.0 - ru)
            spd = _lerp(2.1, 1.35, ru)
    elif spec.spin_mode == "tumble":
        ang = fd * (hold_deg + flight_elapsed * 360.0 * spec.spin_rate * 2.2)
        tilt = 0.0
        yaw = 0.0
        spd = 2.05 if leg_i < n_t else 1.45
    else:
        ang = tan_deg
        tilt = 0.0
        yaw = 0.0
        spd = 1.75 if leg_i < n_t else 1.25

    pad_x = max(64.0 * res_k, 0.055 * float(w))
    pad_y = max(64.0 * res_k, 0.090 * float(h))
    pt = _clamp_pt(pt, w, h, pad_x=pad_x, pad_y=pad_y)
    trail_pts = [_clamp_pt(p, w, h, pad_x=max(24.0 * res_k, 0.025 * float(w)), pad_y=max(24.0 * res_k, 0.035 * float(h))) for p in trail_pts]
    trail_pts[-1] = pt

    glow = 1.38 if max_impact_u >= 0.0 else (1.24 if leg_i < n_t else 1.12)
    return ProjectileKinematics(
        phase=phase, phase_u=u, t=t,
        x=pt[0], y=pt[1], tx=tx_n, ty=ty_n,
        angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
        spin_speed=spd, glow=glow, scale=spec.scale * 0.94,
        is_held=False, trail_pts=trail_pts,
        impact_u=max_impact_u, catch_u=catch_u, orbit_front=orbit_front,
        impact_us=impact_us, active_leg=leg_i,
    )


# =====================================================================
# 4. WEAPON-SPECIFIC TRAILS, IMPACT FX, RICOCHET FX, CATCH FX & RENDERERS
# =====================================================================

def _tapered_ribbon_poly(pts: Sequence[Tuple[float, float]], max_w: float) -> str:
    """Build a crisp tapered closed SVG polygon path along `pts` (tail -> head)."""
    n = len(pts)
    if n < 2:
        return ""
    left, right = [], []
    for i, (px, py) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / l, dx / l
        hw = max_w * 0.5 * (0.06 + 0.94 * (u ** 1.25)) * (1.0 - 0.35 * max(0.0, (u - 0.84) / 0.16))
        left.append((px + nx * hw, py + ny * hw))
        right.append((px - nx * hw, py - ny * hw))
    poly = left + list(reversed(right))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"


def _jagged_lightning_path(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    segs: int = 10,
    amp: float = 16.0,
    seed: int = 1,
) -> str:
    """Generate a deterministic hand-drawn anime jagged lightning polyline."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    l = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / l, dx / l
    pts = [p0]
    for i in range(1, segs):
        u = i / float(segs)
        env = math.sin(math.pi * u)
        jitter = (_hash01(i * 7.3 + seed * 3.1, seed) - 0.5) * 2.0 * amp * env
        pts.append((p0[0] + dx * u + nx * jitter, p0[1] + dy * u + ny * jitter))
    pts.append(p1)
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def _render_trail(
    spec: ProjectileSpec,
    kin: ProjectileKinematics,
    res_k: float,
    catch_pt: Tuple[float, float],
    uid: str,
) -> str:
    """Render weapon-specific flight trail along `kin.trail_pts`."""
    pts = kin.trail_pts
    if len(pts) < 2:
        return ""

    p_col = _harm(spec.primary_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")
    parts: List[str] = [f'<g class="projectile-trail-{spec.trail_style}" pointer-events="none">']
    style = spec.trail_style

    if style == "fire_ribbon":
        parts.append(
            wc.spiral_ribbon_trail(
                pts, width=30.0 * res_k, glow=kin.glow,
                phase=kin.t * 14.0, uid=f"{uid}_rib",
            )
        )

    elif style == "lightning":
        outer_d = _tapered_ribbon_poly(pts, 28.0 * res_k)
        inner_d = _tapered_ribbon_poly(pts, 11.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{ELECTRIC_BLUE}" opacity="0.34"/>'
            f'<path d="{inner_d}" fill="{ELECTRIC_CYAN}" opacity="0.62"/>'
        )
        seed_base = int(kin.t * 60) + 7
        for b_idx, (col, sw, amp) in enumerate([
            (ELECTRIC_BLUE, 6.2 * res_k, 17.0 * res_k),
            (ELECTRIC_CYAN, 3.6 * res_k, 13.0 * res_k),
            (ELECTRIC_CORE, 1.8 * res_k, 9.0 * res_k),
        ]):
            bolt_pts = [pts[0]]
            for i in range(1, len(pts) - 1):
                u = i / float(len(pts) - 1)
                x0, y0 = pts[i - 1]
                x1, y1 = pts[i + 1]
                l = max(1e-4, math.hypot(x1 - x0, y1 - y0))
                nx, ny = -(y1 - y0) / l, (x1 - x0) / l
                j = (_hash01(i * 11.7 + b_idx * 5.3 + seed_base, seed_base) - 0.5) * 2.0 * amp * (0.3 + 0.7 * u)
                bolt_pts.append((pts[i][0] + nx * j, pts[i][1] + ny * j))
            bolt_pts.append(pts[-1])
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in bolt_pts)
            parts.append(
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            )
        for k in range(3, len(pts) - 1, 3):
            px, py = pts[k]
            ang = (_hash01(k + seed_base, 19) * 2.0 - 1.0) * math.pi
            flen = (18.0 + 18.0 * _hash01(k * 3, 29)) * res_k
            fp = (px + math.cos(ang) * flen, py + math.sin(ang) * flen)
            parts.append(
                f'<path d="{_jagged_lightning_path((px, py), fp, segs=3, amp=6.0 * res_k, seed=k + seed_base)}" '
                f'fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{1.6 * res_k:.1f}" opacity="0.88"/>'
            )

    elif style == "steel_blur":
        outer_d = _tapered_ribbon_poly(pts, 38.0 * res_k)
        mid_d = _tapered_ribbon_poly(pts, 20.0 * res_k)
        inner_d = _tapered_ribbon_poly(pts, 8.5 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{STEEL_MID}" opacity="0.48"/>'
            f'<path d="{mid_d}" fill="{STEEL_LIGHT}" opacity="0.76"/>'
            f'<path d="{inner_d}" fill="#fffdf6" opacity="0.92"/>'
        )
        d_line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        parts.append(
            f'<path d="{d_line}" fill="none" stroke="#ffe49c" stroke-width="{3.0 * res_k:.1f}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )

    elif style == "trident_beam":
        outer_d = _tapered_ribbon_poly(pts, 30.0 * res_k)
        mid_d = _tapered_ribbon_poly(pts, 16.0 * res_k)
        core_d = _tapered_ribbon_poly(pts, 6.5 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{CRIMSON}" opacity="0.46"/>'
            f'<path d="{mid_d}" fill="#e87a24" opacity="0.72"/>'
            f'<path d="{core_d}" fill="#fff7d6" opacity="0.92"/>'
        )
        if kin.phase == "return":
            beam_op = 0.65 * math.sin(math.pi * _clamp01(kin.phase_u * 0.9 + 0.05))
            mx = 0.5 * (catch_pt[0] + kin.x)
            my = 0.5 * (catch_pt[1] + kin.y) - 24.0 * res_k
            bd = f"M{catch_pt[0]:.1f} {catch_pt[1]:.1f} Q{mx:.1f} {my:.1f} {kin.x:.1f} {kin.y:.1f}"
            parts.append(
                f'<path d="{bd}" fill="none" stroke="{FIRE_ORANGE}" stroke-width="{6.5 * res_k:.1f}" '
                f'stroke-dasharray="{14 * res_k:.1f} {8 * res_k:.1f}" opacity="{beam_op * 0.65:.3f}"/>'
                f'<path d="{bd}" fill="none" stroke="#fff6d0" stroke-width="{2.2 * res_k:.1f}" '
                f'opacity="{beam_op * 0.9:.3f}"/>'
            )

    else:  # golden_plasma (Vel & default)
        outer_d = _tapered_ribbon_poly(pts, 28.0 * res_k)
        mid_d = _tapered_ribbon_poly(pts, 15.0 * res_k)
        core_d = _tapered_ribbon_poly(pts, 6.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{s_col}" opacity="0.42"/>'
            f'<path d="{mid_d}" fill="{p_col}" opacity="0.76"/>'
            f'<path d="{core_d}" fill="#fffdf6" opacity="0.92"/>'
        )

    # Launch air-cone / muzzle whoosh ring at release moment (0.18 <= t <= 0.26)
    if kin.phase == "outbound" and 0.18 <= kin.t <= 0.26:
        lu = _clamp01((kin.t - 0.18) / 0.08)
        l_fade = (1.0 - lu) ** 1.25
        lx, ly = pts[0]
        l_ang = math.degrees(math.atan2(kin.ty, kin.tx))
        rx_c = (10.0 + 18.0 * lu) * res_k
        ry_c = (24.0 + 38.0 * lu) * res_k
        g_col = _harm(spec.glow_color, "fx")
        parts.append(
            f'<g class="projectile-launch-whoosh" transform="translate({lx:.1f} {ly:.1f}) rotate({l_ang:.1f})" opacity="{0.86 * l_fade:.3f}">'
            f'<ellipse cx="0" cy="0" rx="{rx_c:.1f}" ry="{ry_c:.1f}" fill="none" stroke="{g_col}" '
            f'stroke-width="{max(1.4, 4.8 * l_fade * res_k):.1f}"/>'
            f'<ellipse cx="{-10.0 * lu * res_k:.1f}" cy="0" rx="{rx_c * 0.72:.1f}" ry="{ry_c * 0.74:.1f}" '
            f'fill="none" stroke="{p_col}" stroke-width="{max(1.0, 2.4 * l_fade * res_k):.1f}" '
            f'stroke-dasharray="{10.0 * res_k:.1f} {6.0 * res_k:.1f}"/>'
            f"</g>"
        )

    # Trailing warm-crayon energy ribbons & ember flecks across all styles
    rib_core = ELECTRIC_CORE if style == "lightning" else GOLD_HOT
    rib_prim = ELECTRIC_CYAN if style == "lightning" else p_col
    rib_sec = ELECTRIC_BLUE if style == "lightning" else s_col
    parts.append(
        _render_crayon_energy_ribbon(
            pts, max_w=26.0 * res_k, primary=rib_prim, secondary=rib_sec,
            core=rib_core, ink=INK, phase=kin.t, res_k=res_k,
        )
    )

    parts.append("</g>")
    return "".join(parts)


def _render_ricochet_chain_fx(
    spec: ProjectileSpec,
    t: float,
    strike_pts: Sequence[Tuple[float, float]],
    impact_times: Sequence[float],
    res_k: float,
    uid: str,
) -> str:
    """Render persistent ricochet bank bursts and chain-lightning arcs linking struck targets."""
    parts: List[str] = [f'<g class="projectile-ricochet-chain-fx" pointer-events="none">']
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")
    n_t = len(strike_pts)

    # 1. Residual ricochet bounce star & expanding ring at each already-struck target
    for i in range(n_t):
        dt = t - impact_times[i]
        if 0.0 <= dt <= 0.26:
            fade = (1.0 - dt / 0.26) ** 1.2
            cx, cy = strike_pts[i]
            # Crisp 4-point ricochet spark star marking the bounce vertex
            r_out = (26.0 + 30.0 * (dt / 0.26)) * res_k
            r_in = 8.0 * res_k
            star_pts = []
            for k in range(8):
                ang = k * (math.pi / 4.0) + (0.25 if i % 2 else 0.0)
                rad = r_out if k % 2 == 0 else r_in
                star_pts.append(f"{cx + math.cos(ang) * rad:.1f},{cy + math.sin(ang) * rad:.1f}")
            parts.append(
                f'<polygon points="{" ".join(star_pts)}" fill="{g_col}" fill-opacity="{0.78 * fade:.3f}" '
                f'stroke="{a_col}" stroke-width="{2.0 * res_k:.1f}" stroke-opacity="{0.75 * fade:.3f}"/>'
            )

    # 2. Chain-lightning tether arcs between consecutive struck targets for lightning weapons (Vajra)!
    if spec.trail_style == "lightning":
        seed_t = int(t * 50) + 17
        for i in range(n_t - 1):
            t_hit_prev = impact_times[i]
            t_hit_next = impact_times[i + 1]
            # Active while arcing from Target i -> Target i+1 and crackling across both targets after Impact i+1!
            if t_hit_prev <= t <= (t_hit_next + 0.16):
                if t <= t_hit_next:
                    u_arc = _clamp01((t - t_hit_prev) / max(1e-6, t_hit_next - t_hit_prev))
                    p0 = strike_pts[i]
                    p1 = (
                        _lerp(p0[0], strike_pts[i + 1][0], u_arc),
                        _lerp(p0[1], strike_pts[i + 1][1], u_arc),
                    )
                    op = 0.88
                else:
                    fade = 1.0 - _clamp01((t - t_hit_next) / 0.16)
                    p0, p1 = strike_pts[i], strike_pts[i + 1]
                    op = 0.92 * fade
                if op > 0.05 and math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 18.0:
                    b1 = _jagged_lightning_path(p0, p1, segs=10, amp=22.0 * res_k, seed=seed_t + i * 11)
                    b2 = _jagged_lightning_path(p0, p1, segs=8, amp=14.0 * res_k, seed=seed_t + i * 23 + 5)
                    parts.append(
                        f'<path d="{b1}" fill="none" stroke="{ELECTRIC_BLUE}" stroke-width="{11.0 * res_k:.1f}" '
                        f'opacity="{0.46 * op:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
                        f'<path d="{b1}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{5.2 * res_k:.1f}" '
                        f'opacity="{0.86 * op:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
                        f'<path d="{b1}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{2.2 * res_k:.1f}" '
                        f'opacity="{0.96 * op:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
                        f'<path d="{b2}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{2.6 * res_k:.1f}" '
                        f'opacity="{0.72 * op:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
                    )
    else:
        # Subtle glowing ricochet kinetic arc echo linking previously bounced targets
        for i in range(n_t - 1):
            t_hit_prev = impact_times[i]
            t_hit_next = impact_times[i + 1]
            if t_hit_next <= t <= (t_hit_next + 0.18):
                fade = (1.0 - _clamp01((t - t_hit_next) / 0.18)) ** 1.25
                p0, p1 = strike_pts[i], strike_pts[i + 1]
                mx = 0.5 * (p0[0] + p1[0])
                my = 0.5 * (p0[1] + p1[1]) + (-68.0 if (i % 2 == 0) else 52.0) * res_k
                ad = f"M{p0[0]:.1f} {p0[1]:.1f} Q{mx:.1f} {my:.1f} {p1[0]:.1f} {p1[1]:.1f}"
                parts.append(
                    f'<path d="{ad}" fill="none" stroke="{s_col}" stroke-width="{5.5 * res_k:.1f}" '
                    f'stroke-dasharray="{18 * res_k:.1f} {10 * res_k:.1f}" opacity="{0.45 * fade:.3f}" '
                    f'stroke-linecap="round"/>'
                    f'<path d="{ad}" fill="none" stroke="{g_col}" stroke-width="{2.0 * res_k:.1f}" '
                    f'opacity="{0.72 * fade:.3f}" stroke-linecap="round"/>'
                )

    parts.append("</g>")
    return "".join(parts)


def _render_weapon_body(
    spec: ProjectileSpec,
    kin: ProjectileKinematics,
    sc: float,
    res_k: float,
    uid: str,
    max_radius: Optional[float] = None,
) -> str:
    """Render the weapon itself (spinning Chakra, crackling Vajra, blurred Parashu, blazing Trishula/Vel)."""
    if spec.custom_renderer is not None:
        return spec.custom_renderer(spec, kin, sc=sc, res_k=res_k, uid=uid)

    p_col = _harm(spec.primary_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")

    cx, cy = kin.x, kin.y
    parts: List[str] = []

    if spec.spin_mode == "discus_3d":
        radius = 44.0 * res_k * kin.scale
        if max_radius is not None:
            radius = min(radius, max(16.0, float(max_radius)))
        parts.append(
            wc.spinning_chakra(
                cx, cy, radius=radius,
                angle_deg=kin.angle_deg,
                spin_speed=kin.spin_speed,
                tilt_deg=kin.tilt_deg,
                glow=kin.glow,
                yaw_deg=kin.yaw_deg,
                color=p_col,
                core_color=GOLD_HOT,
                fire_color=s_col,
                ink=INK,
                uid=f"{uid}_chk",
                seed=int(kin.t * 40) + 3,
                sparks=True,
                ring_blur=True,
            )
        )
        return "".join(parts)

    prop_fn = ch.PROPS.get(spec.prop_name) or rg.PROPS.get(spec.prop_name)
    if prop_fn is None:
        raise ValueError(f"Prop {spec.prop_name!r} not found in crayon_human.PROPS or myth_regalia.PROPS")
    dummy_fig = Figure(f"{uid}_prop")
    prop_svg = prop_fn(dummy_fig)

    w_sc = sc * kin.scale
    parts.append(f'<g class="projectile-weapon-{spec.name}" transform="translate({cx:.1f} {cy:.1f})">')

    # 1. Radiant aura behind weapon
    aura_r = 68.0 * res_k * kin.scale * (0.85 + 0.25 * min(1.5, kin.glow))
    parts.append(
        f"<defs>"
        f'<radialGradient id="{uid}_waura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{g_col}" stop-opacity="{min(0.85, 0.55 * kin.glow):.3f}"/>'
        f'<stop offset="52%" stop-color="{a_col}" stop-opacity="{min(0.55, 0.30 * kin.glow):.3f}"/>'
        f'<stop offset="100%" stop-color="{s_col}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{aura_r:.1f}" fill="url(#{uid}_waura)"/>'
    )

    # 2. High-speed circular steel blur ring for spinning battle-axe (`parashu`)
    if spec.trail_style == "steel_blur" and not kin.is_held:
        rb = 54.0 * res_k * kin.scale
        parts.append(
            f'<g transform="rotate({kin.angle_deg:.1f})">'
            f'<circle cx="0" cy="0" r="{rb:.1f}" fill="none" stroke="{STEEL_MID}" '
            f'stroke-width="{20.0 * res_k:.1f}" stroke-dasharray="{85 * res_k:.1f} {35 * res_k:.1f}" stroke-opacity="0.32"/>'
            f'<circle cx="0" cy="0" r="{rb * 1.05:.1f}" fill="none" stroke="{STEEL_LIGHT}" '
            f'stroke-width="{7.0 * res_k:.1f}" stroke-dasharray="{68 * res_k:.1f} {42 * res_k:.1f}" stroke-opacity="0.72"/>'
            f'<circle cx="0" cy="0" r="{rb * 1.08:.1f}" fill="none" stroke="#fffdf6" '
            f'stroke-width="{3.2 * res_k:.1f}" stroke-dasharray="{52 * res_k:.1f} {56 * res_k:.1f}" stroke-opacity="0.92"/>'
            f'<circle cx="0" cy="0" r="{rb * 0.82:.1f}" fill="none" stroke="#ffd678" '
            f'stroke-width="{3.0 * res_k:.1f}" stroke-dasharray="{36 * res_k:.1f} {48 * res_k:.1f}" stroke-opacity="0.65"/>'
            f'</g>'
        )

    # 3. Weapon SVG rotated around its exact center of mass (`pivot_dy`)
    dy_shift = 0.0 if kin.is_held else -spec.pivot_dy
    parts.append(
        f'<g transform="rotate({kin.angle_deg:.2f}) scale({w_sc:.4f}) translate(0 {dy_shift:.1f})" '
        f'stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">'
        f"{prop_svg}"
        f"</g>"
    )

    # 4. Crackling electric arcs hugging the Vajra
    if spec.trail_style == "lightning":
        n_arcs = 4 if not kin.is_held else 3
        r_arc = (52.0 if not kin.is_held else 42.0) * res_k * kin.scale
        seed_t = int(kin.t * 60) + 13
        for a_i in range(n_arcs):
            a0 = (a_i * 2.0 * math.pi / n_arcs) + kin.t * 10.0
            a1 = a0 + 1.55
            p0 = (math.cos(a0) * r_arc * 0.55, math.sin(a0) * r_arc * 0.55)
            p1 = (math.cos(a1) * r_arc, math.sin(a1) * r_arc)
            jd = _jagged_lightning_path(p0, p1, segs=4, amp=9.0 * res_k, seed=seed_t + a_i * 7)
            parts.append(
                f'<path d="{jd}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{3.2 * res_k:.1f}" opacity="0.88"/>'
                f'<path d="{jd}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{1.4 * res_k:.1f}" opacity="0.96"/>'
            )

    # 5. Launch anticipation charge vortex during Windup (contracting rings + converging ticks + pre-release flash)
    if kin.phase == "windup" and kin.phase_u > 0.08:
        wu = _clamp01(kin.phase_u)
        cr_out = (30.0 + 38.0 * (1.0 - wu)) * res_k
        cr_in = (16.0 + 22.0 * (1.0 - wu)) * res_k
        parts.append(
            f'<g class="projectile-launch-anticipation" opacity="{min(0.92, 0.24 + 0.68 * wu):.3f}">'
            f'<circle cx="0" cy="0" r="{cr_out:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{3.8 * res_k:.1f}" stroke-dasharray="{14 * res_k:.1f} {8 * res_k:.1f}" opacity="0.38"/>'
            f'<circle cx="0" cy="0" r="{cr_out:.1f}" fill="none" stroke="{g_col}" '
            f'stroke-width="{2.6 * res_k:.1f}" stroke-dasharray="{14 * res_k:.1f} {8 * res_k:.1f}"/>'
            f'<circle cx="0" cy="0" r="{cr_in:.1f}" fill="none" stroke="{a_col}" '
            f'stroke-width="{1.8 * res_k:.1f}" opacity="0.82"/>'
        )
        # 6 converging anticipation energy ticks pulling into weapon core
        for ti in range(6):
            ta = ti * (math.tau / 6.0) + wu * 1.45
            d_far = (42.0 + 28.0 * (1.0 - wu)) * res_k
            d_near = (18.0 + 14.0 * (1.0 - wu)) * res_k
            parts.append(
                f'<line x1="{math.cos(ta) * d_far:.1f}" y1="{math.sin(ta) * d_far:.1f}" '
                f'x2="{math.cos(ta) * d_near:.1f}" y2="{math.sin(ta) * d_near:.1f}" '
                f'stroke="{g_col if ti % 2 == 0 else a_col}" stroke-width="{2.0 * res_k:.1f}" '
                f'stroke-linecap="round" opacity="{0.45 + 0.50 * wu:.3f}"/>'
            )
        # Crisp pre-release focal flash just before launch (wu > 0.74)
        if wu > 0.74:
            fu = _clamp01((wu - 0.74) / 0.26)
            fr = (14.0 + 22.0 * fu) * res_k
            parts.append(
                f'<circle cx="0" cy="0" r="{fr:.1f}" fill="{GOLD_HOT}" opacity="{0.65 * fu:.3f}"/>'
            )
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


def _render_impact_fx(
    spec: ProjectileSpec,
    impact_u: float,
    strike_pt: Tuple[float, float],
    w: int,
    h: int,
    res_k: float,
    uid: str,
    seed: int = 19,
    fx_scale: float = 1.0,
) -> str:
    """Render weapon-specific Strike & Impact FX (`shots.impact_frame` + shockwaves + sparks + lightning/slash)."""
    if impact_u < 0.0 or impact_u > 1.0:
        return ""
    u = _clamp01(impact_u)
    fade = (1.0 - u) ** 1.15
    exp_u = 1.0 - (1.0 - u) ** 2.2
    cx, cy = strike_pt
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")
    sk = res_k * float(fx_scale)

    parts: List[str] = [f'<g class="projectile-impact-{spec.impact_style}" pointer-events="none">']

    # Core shots.impact_frame() comic burst!
    parts.append(
        shots.impact_frame(
            w=w, h=h, cx=cx, cy=cy, t=u,
            color=g_col, accent=a_col, ink=INK,
            scale=0.80 * sk, flash=(u < 0.22), seed=seed,
        )
    )

    # Staggered multi-stage impact burst ripples (hot inner + dashed mid + organic scalloped outer pressure wave)
    r1 = (32.0 + 168.0 * exp_u) * sk
    r2 = (20.0 + 118.0 * (u ** 0.78)) * sk
    r3 = (44.0 + 204.0 * (u ** 0.68)) * sk
    ripple_d = _impact_ripple_wave_path(
        cx, cy, r_base=r3, lobes=10, amp=(6.5 + 5.0 * fade) * sk, rot_rad=u * 0.65 + (seed % 5) * 0.2
    )
    parts.append(
        f'<path d="{ripple_d}" fill="none" stroke="{INK}" '
        f'stroke-width="{max(1.2, 4.6 * fade * sk):.1f}" stroke-opacity="{0.30 * fade:.3f}"/>'
        f'<path d="{ripple_d}" fill="none" stroke="{a_col}" '
        f'stroke-width="{max(1.0, 2.8 * fade * sk):.1f}" stroke-dasharray="{18 * sk:.1f} {9 * sk:.1f}" '
        f'stroke-opacity="{0.68 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r1:.1f}" fill="none" stroke="{g_col}" '
        f'stroke-width="{max(1.5, 9.0 * (1.0 - 0.7 * u) * sk):.1f}" stroke-opacity="{0.88 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r2:.1f}" fill="none" stroke="{a_col}" '
        f'stroke-width="{max(1.2, 5.5 * (1.0 - 0.6 * u) * sk):.1f}" '
        f'stroke-dasharray="{26 * sk:.1f} {12 * sk:.1f}" stroke-opacity="{0.82 * fade:.3f}"/>'
    )
    # Warm-crayon ripple crest ember dots
    for ri in range(8):
        ra = ri * (math.tau / 8.0) + u * 0.45 + (seed % 7) * 0.1
        rd = r1 * (0.94 + 0.12 * (ri % 2))
        rx_d, ry_d = cx + math.cos(ra) * rd, cy + math.sin(ra) * rd
        parts.append(
            f'<circle cx="{rx_d:.1f}" cy="{ry_d:.1f}" r="{max(1.5, (3.6 - 1.6 * u) * sk):.1f}" '
            f'fill="{g_col if ri % 2 == 0 else a_col}" stroke="{INK}" stroke-width="{0.9 * sk:.1f}" '
            f'opacity="{0.84 * fade:.3f}"/>'
        )

    # Weapon-specific dramatic strike signature!
    if spec.impact_style == "lightning_strike":
        sky_pt = (_clamp(cx + 42.0 * sk, 12.0, float(w) - 12.0), max(8.0, 0.012 * float(h)))
        main_bolt = _jagged_lightning_path(sky_pt, (cx, cy), segs=12, amp=30.0 * sk, seed=seed + 22)
        branch1 = _jagged_lightning_path((cx + 12 * sk, cy * 0.45), (cx - 95 * sk, cy * 0.75), segs=6, amp=16 * sk, seed=seed + 34)
        branch2 = _jagged_lightning_path((cx + 22 * sk, cy * 0.55), (cx + 108 * sk, cy * 0.85), segs=6, amp=16 * sk, seed=seed + 48)
        parts.append(
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_BLUE}" stroke-width="{22.0 * sk * fade:.1f}" opacity="{0.52 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{11.0 * sk * fade:.1f}" opacity="{0.85 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{4.8 * sk * fade:.1f}" opacity="{0.98 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{branch1}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{5.2 * sk * fade:.1f}" opacity="{0.80 * fade:.3f}"/>'
            f'<path d="{branch1}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{2.2 * sk * fade:.1f}" opacity="{0.95 * fade:.3f}"/>'
            f'<path d="{branch2}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{4.8 * sk * fade:.1f}" opacity="{0.76 * fade:.3f}"/>'
            f'<path d="{branch2}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{2.0 * sk * fade:.1f}" opacity="{0.92 * fade:.3f}"/>'
        )

    elif spec.impact_style == "orbit_slash":
        rx = (84.0 + 36.0 * exp_u) * sk
        ry = (34.0 + 14.0 * exp_u) * sk
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-14 {cx:.1f} {cy:.1f})" fill="none" stroke="{FIRE_ORANGE}" '
            f'stroke-width="{12.0 * sk * fade:.1f}" stroke-opacity="{0.65 * fade:.3f}"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-14 {cx:.1f} {cy:.1f})" fill="none" stroke="{GOLD_HOT}" '
            f'stroke-width="{4.2 * sk * fade:.1f}" stroke-opacity="{0.94 * fade:.3f}"/>'
        )

    elif spec.impact_style == "heavy_cleave":
        r_sl = (98.0 + 44.0 * exp_u) * sk
        d_sl = (
            f"M{cx - r_sl * 0.72:.1f} {cy - r_sl * 0.68:.1f} "
            f"Q{cx + r_sl * 0.35:.1f} {cy - r_sl * 0.15:.1f} {cx + r_sl * 0.76:.1f} {cy + r_sl * 0.66:.1f} "
            f"Q{cx + r_sl * 0.10:.1f} {cy + r_sl * 0.08:.1f} {cx - r_sl * 0.72:.1f} {cy - r_sl * 0.68:.1f} Z"
        )
        parts.append(
            f'<path d="{d_sl}" fill="#fffdf6" fill-opacity="{0.90 * fade:.3f}" '
            f'stroke="{STEEL_MID}" stroke-width="{3.0 * sk:.1f}" stroke-opacity="{0.75 * fade:.3f}"/>'
        )

    # Flying impact sparks (12 radial shards)
    for i in range(12):
        ang = i * (2.0 * math.pi / 12.0) + 0.18 * (i % 3) + (seed % 7) * 0.05
        dist0 = (24.0 + 78.0 * exp_u) * sk
        dist1 = dist0 + (26.0 + 22.0 * (i % 2)) * (1.0 - 0.45 * u) * sk
        x0, y0 = cx + math.cos(ang) * dist0, cy + math.sin(ang) * dist0
        x1, y1 = cx + math.cos(ang) * dist1, cy + math.sin(ang) * dist1
        scol = g_col if i % 2 == 0 else a_col
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{scol}" stroke-width="{max(1.5, 4.2 * (1.0 - 0.55 * u) * sk):.1f}" '
            f'stroke-linecap="round" opacity="{0.92 * fade:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_catch_fx(
    spec: ProjectileSpec,
    catch_u: float,
    catch_pt: Tuple[float, float],
    res_k: float,
    uid: str,
) -> str:
    """Render bright Catch Starburst + shockwave ring at attacker's hand/fingertip."""
    if catch_u < 0.0 or catch_u > 1.0:
        return ""
    if spec.catch_style == "fingertip":
        return wc.catch_starburst(
            catch_pt[0], catch_pt[1], progress=catch_u * 0.62, scale=0.96 * res_k, uid=f"{uid}_cat",
        )
    u = _clamp01(catch_u)
    fade = (1.0 - u * 0.65) ** 1.05
    exp_u = 1.0 - (1.0 - u) ** 2.1
    cx, cy = catch_pt
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")
    r_glow = (68.0 + 92.0 * exp_u) * res_k
    r_ring = (24.0 + 118.0 * exp_u) * res_k
    n_sp = 10
    pts_out, pts_in = [], []
    for i in range(n_sp * 2):
        a = i * math.pi / n_sp - math.pi / 2.0
        rad = ((112.0 if i % 4 == 0 else 66.0) * (0.65 + 0.52 * exp_u) if i % 2 == 0 else 16.0) * res_k
        pts_out.append(f"{cx + math.cos(a) * rad:.1f},{cy + math.sin(a) * rad:.1f}")
        pts_in.append(f"{cx + math.cos(a) * rad * 0.58:.1f},{cy + math.sin(a) * rad * 0.58:.1f}")
    return (
        f'<g class="projectile-catch-starburst" pointer-events="none">'
        f"<defs>"
        f'<radialGradient id="{uid}_cg" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fffdf6" stop-opacity="{0.95 * fade:.3f}"/>'
        f'<stop offset="40%" stop-color="{a_col}" stop-opacity="{0.70 * fade:.3f}"/>'
        f'<stop offset="100%" stop-color="{s_col}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_glow:.1f}" fill="url(#{uid}_cg)"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring:.1f}" fill="none" stroke="{g_col}" '
        f'stroke-width="{max(1.5, 7.5 * (1.0 - 0.65 * u) * res_k):.1f}" stroke-opacity="{0.86 * fade:.3f}"/>'
        f'<polygon points="{" ".join(pts_out)}" fill="{a_col}" fill-opacity="{0.88 * fade:.3f}" '
        f'stroke="{g_col}" stroke-width="{1.8 * res_k:.1f}" stroke-opacity="{0.75 * fade:.3f}"/>'
        f'<polygon points="{" ".join(pts_in)}" fill="#fffdf6" fill-opacity="{0.96 * fade:.3f}"/>'
        f"</g>"
    )


def _select_backdrop(style: str, w: int, h: int, gy: float, flash_amt: float = 0.0) -> str:
    """Pick an atmospheric crayon backdrop matched to the weapon."""
    st = str(style or "dusk").lower().strip()
    if st == "celestial":
        return wc.chakra_backdrop(w=w, h=h, ground_y=gy, mood="celestial")
    if st == "storm" and wbv is not None:
        return wbv.storm_backdrop(w=w, h=h, gy=gy, flash_amt=flash_amt)
    if st == "crimson":
        return cm.combat_backdrop(w=w, h=h, gy=gy, palette="crimson")
    if st == "golden":
        return wc.chakra_backdrop(w=w, h=h, ground_y=gy, mood="golden")
    return cm.combat_backdrop(w=w, h=h, gy=gy, palette="dusk")



# =====================================================================
# 4B. CANON BUILDERS & TRUE WEAPON-LEAVES-HAND LIFECYCLE ENGINE
# =====================================================================

_WEAPON_PROP_FAMILIES: Dict[str, Tuple[str, ...]] = {
    "chakra": ("chakra", "chakra_d", "sudarshana", "sudarshana_chakra", "discus"),
    "trishula": ("trishula", "trishula_d", "shula", "trident"),
    "vajra": ("vajra", "vajra_d", "thunderbolt"),
    "parashu": ("parashu", "parashu_d", "dhuma_parashu", "axe"),
    "vel": ("vel", "vel_d", "shakti", "bhala", "spear"),
}


def weapon_prop_family(weapon: Any) -> Tuple[str, ...]:
    """Return all canonical prop names associated with `weapon` (str or ProjectileSpec)."""
    spec = get_weapon_spec(weapon) if not isinstance(weapon, ProjectileSpec) else weapon
    base = list(_WEAPON_PROP_FAMILIES.get(spec.name, ()))
    for cand in (spec.name, spec.prop_name, spec.prop_name.rstrip("_d")):
        c = str(cand or "").strip().lower()
        if c and c not in base:
            base.append(c)
    return tuple(base)


def resolve_canon_actor(canon_actor: Any) -> Tuple[str, Callable[..., Any]]:
    """Resolve a canon character name (e.g. `'chandika'`, `'vishnu'`, `'shiva'`, `'indra'`,
    `'durga'`, `'rama'`, `'raktabija'`, `'mahisha'`, `'shumbha'`) or callable builder
    to `(canonical_name, builder_fn)`."""
    if callable(canon_actor):
        return getattr(canon_actor, "__name__", "custom_canon"), canon_actor
    if hasattr(cm, "resolve_canon_actor"):
        return cm.resolve_canon_actor(canon_actor)
    raise ValueError(f"Unable to resolve canon_actor {canon_actor!r}")


def _prop_matches_weapon(hold_name: Optional[str], weapon: Any) -> bool:
    if not hold_name:
        return False
    hl = str(hold_name).strip().lower()
    fam = weapon_prop_family(weapon)
    if hl in fam:
        return True
    return any((f in hl or hl in f) for f in fam if len(f) >= 3)


def find_throwing_arm_index(
    arms: Sequence[Any],
    weapon: Any,
    view: str = "side",
    facing: int = 1,
) -> int:
    """Locate the index of the arm in `arms` that holds `weapon` (preferring foreground arms),
    falling back to the primary foreground throwing arm if the actor does not hold that weapon."""
    if not arms:
        return -1
    fd = 1 if facing >= 0 else -1
    matched: List[Tuple[int, int]] = []
    for idx, a in enumerate(arms):
        hold = getattr(a, "hold", None)
        if _prop_matches_weapon(hold, weapon):
            is_back = bool(getattr(a, "back", False))
            sd = int(getattr(a, "sd", 1))
            # Prefer foreground arm (`not is_back`) and near side in side view
            score = (0 if not is_back else 10) + (0 if (view == "side" and sd == -fd) else 2)
            matched.append((score, idx))
    if matched:
        matched.sort()
        return matched[0][1]

    # Fallback: pick foreground throwing arm (near side in side view, right/throw side in front)
    for idx, a in enumerate(arms):
        if not bool(getattr(a, "back", False)) and int(getattr(a, "sd", 1)) == (-fd if view == "side" else 1):
            return idx
    for idx, a in enumerate(arms):
        if not bool(getattr(a, "back", False)):
            return idx
    return 0


def _clone_ch_arm(a: Any, **updates: Any) -> ch.Arm:
    """Safely clone a `crayon_human.Arm` with selective attribute overrides."""
    side = updates.pop("side", "L" if getattr(a, "sd", 1) < 0 else "R")
    return ch.Arm(
        side=side,
        upper=updates.get("upper", float(getattr(a, "upper", 20.0))),
        fore=updates.get("fore", float(getattr(a, "fore", 40.0))),
        ul=updates.get("ul", float(getattr(a, "ul", 200.0))),
        fl=updates.get("fl", float(getattr(a, "fl", 198.0))),
        dy=updates.get("dy", float(getattr(a, "dy", 0.0))),
        hand=updates.get("hand", getattr(a, "hand", "open")),
        hold=updates.get("hold", getattr(a, "hold", None)),
        hold_angle=updates.get("hold_angle", float(getattr(a, "hold_angle", 0.0))),
        hold_dx=updates.get("hold_dx", float(getattr(a, "hold_dx", 0.0))),
        hold_dy=updates.get("hold_dy", float(getattr(a, "hold_dy", 0.0))),
        back=updates.get("back", bool(getattr(a, "back", False))),
    )


def strip_thrown_weapon_from_arms(
    arms: Sequence[Any],
    weapon: Any,
    *,
    in_flight: bool = True,
    hand_pose: str = "open",
    view: str = "side",
    facing: int = 1,
) -> Tuple[List[ch.Arm], int, Optional[str]]:
    """Strip the thrown weapon prop from the thrower's arm during flight so ZERO duplicate
    copy remains in the thrower's hand while the projectile is airborne.

    Returns `(updated_arms, throwing_arm_index, stripped_prop_name)`.
    """
    arm_list = list(arms or [])
    throw_idx = find_throwing_arm_index(arm_list, weapon, view=view, facing=facing)
    stripped_prop: Optional[str] = None
    out: List[ch.Arm] = []
    for idx, a in enumerate(arm_list):
        hold = getattr(a, "hold", None)
        if idx == throw_idx:
            if hold:
                stripped_prop = str(hold)
            if in_flight:
                out.append(_clone_ch_arm(a, hold=None, hand=hand_pose))
            else:
                out.append(_clone_ch_arm(a))
        elif in_flight and _prop_matches_weapon(hold, weapon):
            # Guard against any duplicate copy of the exact same thrown weapon on another arm
            if stripped_prop is None and hold:
                stripped_prop = str(hold)
            out.append(_clone_ch_arm(a, hold=None, hand="open"))
        else:
            out.append(_clone_ch_arm(a))
    return out, throw_idx, stripped_prop


def _filter_builder_kwargs(builder: Callable[..., Any], kwargs: Dict[str, Any]) -> Dict[str, Any]:
    """Filter kwargs safely against a canon builder's signature (like pose_canon_figure)."""
    import inspect
    sig = inspect.signature(builder)
    params = sig.parameters
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()):
        return dict(kwargs)
    return {k: v for k, v in kwargs.items() if k in params}


def _repose_canon_arms(fig: Any, posed_arms: List[ch.Arm]) -> None:
    """Replace only the figure's arm/hand layers with `posed_arms`, preserving crowns, saris, armor & halos."""
    import front_pose_engine as fpe
    target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", None)
    if target_fig is not None:
        fpe._repose_figure_arms(target_fig, posed_arms)


def _pose_canon_thrower_side_arms(
    base_arms: Sequence[Any],
    spec: ProjectileSpec,
    st_atk: Dict[str, Any],
    u: float,
    fd: int,
    *,
    release_t: float = 0.18,
    catch_t: float = 0.86,
) -> Tuple[List[ch.Arm], int, Optional[str], bool, str]:
    """Pose a canon deity/hero's arms in side view for the 5-phase throw lifecycle:
      - Throwing arm (`throw_idx`) matches `_attacker_pose`'s dynamic near arm, with `hold=None`
        (so `_render_weapon_body` draws the single glowing weapon in windup/catch and ZERO
        duplicate exists in hand during outbound/impact/return!).
      - During flight (`release_t <= u <= catch_t`), throwing hand switches to `"open"` empty follow-through.
      - All OTHER canon arms retain their authentic weapons and fan cleanly without occluding the throw!
    """
    arm_list = list(base_arms or [])
    throw_idx = find_throwing_arm_index(arm_list, spec, view="side", facing=fd)
    in_flight = (release_t <= u <= catch_t)
    weapon_in_hand = not in_flight
    is_fingertip = (spec.catch_style == "fingertip")

    # Near throwing arm from _attacker_pose (index 1 of st_atk["arms"] is near_arm, index 0 is far_arm)
    atk_near = st_atk["arms"][1]
    if in_flight:
        throw_hand = "open"
    elif u > catch_t:
        throw_hand = "point" if is_fingertip else "fist"
    else:
        throw_hand = "point" if (is_fingertip and u >= release_t - 0.05) else "fist"

    # Build the throwing arm cleanly in foreground (`back=False`, `sd=-fd`) with `hold=None`
    throwing_arm = _clone_ch_arm(
        atk_near,
        side="L" if (-fd) < 0 else "R",
        hand=throw_hand,
        hold=None,
        back=False,
        dy=0.0,
    )

    # Subtle side-view fan offsets for secondary canon arms so they stay heroic, visible, and unobstructed
    non_throw_indices = [i for i in range(len(arm_list)) if i != throw_idx]
    n_other = len(non_throw_indices)
    # Motion recoil wave for secondary arms during throw whip & catch
    whip_shift = -10.0 * math.sin(math.pi * _clamp01((u - release_t) / 0.25)) if release_t <= u <= (release_t + 0.25) else 0.0

    stripped_prop: Optional[str] = None
    if 0 <= throw_idx < len(arm_list) and getattr(arm_list[throw_idx], "hold", None):
        stripped_prop = str(arm_list[throw_idx].hold)

    posed: List[ch.Arm] = []
    other_rank = 0
    for idx, a in enumerate(arm_list):
        if idx == throw_idx:
            posed.append(throwing_arm)
            continue

        hold = getattr(a, "hold", None)
        # Strip any duplicate copy of the exact thrown weapon if present on another arm
        if _prop_matches_weapon(hold, spec):
            if stripped_prop is None and hold:
                stripped_prop = str(hold)
            hold = None

        # Fan secondary canon arms cleanly in side view so their weapons read crisply behind/below
        if n_other == 1:
            # 2-arm canon warrior: use _attacker_pose's far balancing arm with their off-hand weapon
            atk_far = st_atk["arms"][0]
            posed.append(_clone_ch_arm(
                atk_far,
                hold=hold,
                hold_angle=float(getattr(a, "hold_angle", 0.0)),
                hand="fist" if hold else getattr(atk_far, "hand", "open"),
                back=True,
            ))
        else:
            # 4-arm or 8-arm canon deity (Vishnu, Shiva, Indra, Chandika, Durga):
            # Distribute non-throwing arms in a crisp rear/lower heroic fan so the throwing arm is 100% clear!
            frac = other_rank / float(max(1, n_other - 1))  # 0.0 .. 1.0
            other_rank += 1
            # Upper fan angles from back-low (-52 deg) to back-high (-135 deg) & forward-low (+28 deg)
            if other_rank == 1:
                # One forward-low balancing arm (far side)
                u_ang = 26.0 + whip_shift * 0.5
                f_ang = 54.0 + whip_shift * 0.4
                dy_off = 14.0
            else:
                # Rear fan of divine arms holding gada/shankha/khadga/dhanush/padma/etc.
                fan_u = _lerp(-34.0, -138.0, frac) + whip_shift * 0.35
                u_ang = fan_u
                f_ang = fan_u + _lerp(28.0, 14.0, frac)
                dy_off = _lerp(18.0, -14.0, frac)
            # Use far side (`sd = fd`, `back = True`) so all secondary arms frame behind torso cleanly
            far_arm = cm.side_arm(
                "far", fd, u_ang, f_ang,
                hand="fist" if hold else "open",
                hold=hold,
                hold_deg=float(getattr(a, "hold_angle", 0.0)),
            )
            posed.append(_clone_ch_arm(
                far_arm,
                dy=dy_off,
                back=True,
                hold=hold,
                hold_angle=float(getattr(a, "hold_angle", 0.0)),
                hold_dx=float(getattr(a, "hold_dx", 0.0)),
                hold_dy=float(getattr(a, "hold_dy", 0.0)),
            ))

    # Ensure throwing arm is drawn LAST in foreground layer (not buried under other arms)
    return posed, throw_idx, stripped_prop, weapon_in_hand, throw_hand


def _render_canon_thrower_side(
    canon_thrower: Any,
    spec: ProjectileSpec,
    st_atk: Dict[str, Any],
    u: float,
    ax: float,
    gy: float,
    eff_sc: float,
    fd: int,
    uid: str,
    W: int,
    H: int,
    *,
    release_t: float = 0.18,
    catch_t: float = 0.86,
    attacker_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build and render a canon deity/hero thrower in side view with true weapon-leaves-hand lifecycle."""
    cname, builder = resolve_canon_actor(canon_thrower)
    res_k = H / 720.0

    build_kw: Dict[str, Any] = {
        "uid": uid,
        "view": "side",
        "facing": fd,
        "em": st_atk.get("expression", "angry"),
        "legs": st_atk["legs"],
        "tilt": st_atk["tilt"] * 0.65,
        "head_tilt": st_atk["head_tilt"] * 0.70,
        "hair_sway": st_atk.get("hair_sway", 0.0),
        "cloth_sway": st_atk.get("cloth_sway", 0.0),
        "pallu_sway": st_atk.get("pallu_sway", 0.0),
        "neck_sway": st_atk.get("neck_sway", 0.0),
        "jewel_sway": st_atk.get("jewel_sway", 0.0),
    }
    if attacker_overrides:
        for k, v in attacker_overrides.items():
            if k in ("em", "expression", "mouth", "gaze", "hair_sway", "cloth_sway", "pallu_sway"):
                build_kw[k] = v

    fig = builder(**_filter_builder_kwargs(builder, build_kw))
    target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", fig)
    base_arms = list(getattr(target_fig, "arms", []) or [])

    posed_arms, throw_idx, stripped_prop, weapon_in_hand, throw_hand = _pose_canon_thrower_side_arms(
        base_arms, spec, st_atk, u, fd, release_t=release_t, catch_t=catch_t,
    )
    _repose_canon_arms(fig, posed_arms)

    # Gentle dx/squash scaling so wide multi-arm deities stay cleanly inside frame borders
    n_arms = len(posed_arms)
    dx_mul = 0.65 if n_arms >= 4 else 0.85
    eff_px = float(ax) + st_atk["dx"] * eff_sc * dx_mul
    eff_py = float(gy) - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + st_atk["dy"] * eff_sc
    fig.place(eff_px, eff_py, eff_sc)

    sq_x = 1.0 + (st_atk["squash_x"] - 1.0) * 0.45
    sq_y = 1.0 + (st_atk["squash_y"] - 1.0) * 0.45
    lean_deg = st_atk["lean"] * 0.55
    wrapped = anim.wrap_squash_stretch(fig, eff_px, float(gy), sx=sq_x, sy=sq_y, deg=lean_deg)
    fig_svg = wrapped.svg()

    eff_tilt = float(getattr(target_fig, "tilt", st_atk["tilt"] * 0.65) or 0.0)
    hand_near_sc = cm.design_to_screen(
        st_atk["hand_near_design"], eff_px, eff_py, eff_sc, gy,
        tilt_deg=eff_tilt, lean_deg=lean_deg, sx=sq_x, sy=sq_y, upper_body=True,
    )
    head_sc = cm.design_to_screen(
        (cm.DESIGN_HEAD_X, cm.DESIGN_HEAD_Y), eff_px, eff_py, eff_sc, gy,
        tilt_deg=eff_tilt, lean_deg=lean_deg, sx=sq_x, sy=sq_y, upper_body=True,
    )

    # Ground contact shadow + launch foot dust (warm crayon plum)
    sh_rx = (98.0 if n_arms >= 4 else 86.0) * res_k
    sh_ry = 14.0 * res_k
    back_fx = (
        f'<ellipse cx="{eff_px:.1f}" cy="{gy + 3.0 * res_k:.1f}" rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" '
        f'fill="#221638" opacity="0.28"/>'
    )
    front_fx = ""
    if st_atk.get("dust_prog", -1.0) >= 0.0:
        du = _clamp01(st_atk["dust_prog"])
        fade = (1.0 - du) ** 1.3
        for di in range(3):
            dx_d = eff_px - fd * (36.0 + 28.0 * di + 44.0 * du) * res_k
            dy_d = gy - (8.0 + 14.0 * du + 6.0 * (di % 2)) * res_k
            dr = (12.0 + 10.0 * du) * res_k
            front_fx += (
                f'<ellipse cx="{dx_d:.1f}" cy="{dy_d:.1f}" rx="{dr * 1.3:.1f}" ry="{dr * 0.72:.1f}" '
                f'fill="#c9b492" opacity="{0.42 * fade:.3f}"/>'
            )

    return {
        "fig_svg": fig_svg,
        "back_fx": back_fx,
        "front_fx": front_fx,
        "anchors": {
            "hand_near": hand_near_sc,
            "head": head_sc,
            "feet": (eff_px, gy),
        },
        "canon_name": cname,
        "throwing_arm_index": throw_idx,
        "stripped_weapon_prop": stripped_prop,
        "weapon_in_hand": weapon_in_hand,
        "throwing_hand_pose": throw_hand,
        "eff_tilt": eff_tilt,
        "dx_mul": dx_mul,
        "sq_x": sq_x,
        "sq_y": sq_y,
        "lean_deg": lean_deg,
    }


def _render_canon_thrower_front(
    canon_thrower: Any,
    spec: ProjectileSpec,
    pose: Dict[str, Any],
    ax: float,
    gy: float,
    eff_sc: float,
    res_k: float,
    uid: str,
    *,
    attacker_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build and render a canon deity/hero thrower in front or 3/4 POV view with true weapon-leaves-hand lifecycle."""
    cname, builder = resolve_canon_actor(canon_thrower)
    u = float(pose.get("t", 0.0))
    view = pose["view"]
    fd = pose["facing"]
    in_flight = (0.18 <= u <= 0.86)
    weapon_in_hand = not in_flight
    is_fingertip = (spec.catch_style == "fingertip")
    throw_hand = "open" if in_flight else ("point" if (is_fingertip and u > 0.86) else "fist")

    build_kw: Dict[str, Any] = {
        "uid": uid,
        "view": view,
        "facing": fd,
        "em": pose.get("expression", "angry"),
        "tilt": pose["tilt"] * 0.65,
        "head_tilt": pose["head_tilt"] * 0.70,
        "hair_sway": pose.get("hair_sway", 0.0),
        "cloth_sway": pose.get("cloth_sway", 0.0),
        "pallu_sway": pose.get("pallu_sway", 0.0),
        "neck_sway": pose.get("neck_sway", 0.0),
        "jewel_sway": pose.get("jewel_sway", 0.0),
    }
    if view == "three_quarter" and pose.get("legs"):
        build_kw["legs"] = pose["legs"]
    if attacker_overrides:
        for k, v in attacker_overrides.items():
            if k in ("em", "expression", "mouth", "gaze", "hair_sway", "cloth_sway", "pallu_sway"):
                build_kw[k] = v

    fig = builder(**_filter_builder_kwargs(builder, build_kw))
    target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", fig)
    base_arms = list(getattr(target_fig, "arms", []) or [])

    throw_idx = find_throwing_arm_index(base_arms, spec, view=view, facing=fd)
    stripped_prop: Optional[str] = None
    if 0 <= throw_idx < len(base_arms) and getattr(base_arms[throw_idx], "hold", None):
        stripped_prop = str(base_arms[throw_idx].hold)

    # Pose's throwing arm is index 1 (right/throw side)
    pose_throw_arm = pose["arms"][1] if len(pose["arms"]) >= 2 else pose["arms"][0]
    posed_arms: List[ch.Arm] = []
    for idx, a in enumerate(base_arms):
        if idx == throw_idx:
            posed_arms.append(_clone_ch_arm(
                pose_throw_arm,
                hand=throw_hand,
                hold=None,
                back=False,
            ))
        else:
            hold = getattr(a, "hold", None)
            if _prop_matches_weapon(hold, spec):
                if stripped_prop is None and hold:
                    stripped_prop = str(hold)
                hold = None
            posed_arms.append(_clone_ch_arm(a, hold=hold))

    _repose_canon_arms(fig, posed_arms)

    eff_px = ax + pose["dx"] * eff_sc * 0.55
    eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + pose["dy"] * eff_sc * 0.55
    fig.place(eff_px, eff_py, eff_sc)
    raw_svg = fig.svg()

    sx = 1.0 + (pose["squash_x"] - 1.0) * 0.45
    sy = 1.0 + (pose["squash_y"] - 1.0) * 0.45
    if abs(sx - 1.0) > 1e-3 or abs(sy - 1.0) > 1e-3:
        fig_svg = (
            f'<g transform="translate({ax:.1f} {gy:.1f}) scale({sx:.4f} {sy:.4f}) '
            f'translate({-ax:.1f} {-gy:.1f})">{raw_svg}</g>'
        )
    else:
        fig_svg = raw_svg

    sh_rx = 98.0 * res_k
    sh_ry = 14.0 * res_k
    back_fx = (
        f'<ellipse cx="{eff_px:.1f}" cy="{gy + 3.0 * res_k:.1f}" rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" '
        f'fill="#221638" opacity="0.28"/>'
    )

    hand_pt, head_pt = _compute_front_hand_anchor(
        pose, spec, ax, gy, eff_sc, {}, res_k, is_catch=(pose["phase"] == "catch"),
    )
    return {
        "fig_svg": fig_svg,
        "back_fx": back_fx,
        "anchors": {
            "hand": hand_pt,
            "head": head_pt,
            "feet": (eff_px, gy),
        },
        "canon_name": cname,
        "throwing_arm_index": throw_idx,
        "stripped_weapon_prop": stripped_prop,
        "weapon_in_hand": weapon_in_hand,
        "throwing_hand_pose": throw_hand,
    }


def _finalize_projectile_output(
    inner: str,
    W: int,
    H: int,
    uid: str,
    *,
    boil: int = 0,
    layer_only: bool = False,
    transparent_bg: bool = False,
) -> str:
    """Wrap rendered projectile layers cleanly:
      - `layer_only=True`: raw compositable `<g class="projectile-engine-layer">` fragment (no `<svg>`).
      - `transparent_bg=True`: standalone `<svg>` with `crayon_human.DEFS` and 100% transparent background (alpha=0).
      - default: full `crayon_human.scene(...)` with warm crayon paper grain.
    """
    clipped = _frame_clip_wrap(inner, W, H, uid)
    if layer_only:
        return f'<g class="projectile-engine-layer" xmlns:xlink="http://www.w3.org/1999/xlink">{clipped}</g>'
    if transparent_bg:
        defs = ch.DEFS.replace('seed="4"', f'seed="{4 + boil * 7}"', 1) if boil else ch.DEFS
        svg_raw = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs>{clipped}</svg>'
        )
        dedupe = getattr(ch, "_dedupe_svg_defs", None)
        return dedupe(svg_raw) if callable(dedupe) else svg_raw
    return scene([], bg=clipped, w=W, h=H, boil=boil)


# =====================================================================
# 5. MULTI-TARGET STAGING HELPER
# =====================================================================

_LAYOUT_KEYS = {"x", "y", "ground", "scale", "sc", "hit_weapon", "weapon", "spec", "canon_target", "canon_actor"}


def _resolve_ricochet_targets(
    targets: Sequence[Any],
    spec: ProjectileSpec,
    W: int,
    H: int,
    ground: float,
    base_sc: float,
    fd: int,
) -> List[Dict[str, Any]]:
    """Normalize a list of 2+ target dicts/descriptors into staggered 2.5D battlefield placements."""
    n = len(targets)
    res_k = H / 720.0

    # Staggered depth presets (x_frac, ground_frac, sc_mult) so silhouettes NEVER collide!
    if n == 2:
        presets = [
            (0.55, min(0.92, ground + 0.02), 0.92),
            (0.83, max(0.76, ground - 0.05), 0.85),
        ]
    elif n == 3:
        presets = [
            (0.47, min(0.92, ground + 0.02), 0.88),
            (0.68, max(0.76, ground - 0.06), 0.80),
            (0.87, ground, 0.84),
        ]
    else:
        presets = []
        for i in range(n):
            frac = i / float(max(1, n - 1))
            xf = 0.42 + 0.44 * frac
            gf = ground + (0.02 if i % 2 == 0 else -0.05)
            sm = 0.86 if i % 2 == 0 else 0.80
            presets.append((xf, gf, sm))

    resolved: List[Dict[str, Any]] = []
    for idx, item in enumerate(targets):
        base_preset = dict(RICOCHET_TARGET_SPECS[idx % len(RICOCHET_TARGET_SPECS)])
        default_hit_w = base_preset.pop("hit_weapon", "khadga")
        xf, gf, sm = presets[idx]

        # Extract optional layout overrides without polluting crayon_human Figure kwargs
        fig_spec = dict(base_preset)
        raw_x: Optional[float] = None
        raw_gy: Optional[float] = None
        raw_sc: Optional[float] = None
        hit_w = default_hit_w
        c_tgt: Any = None

        if isinstance(item, str) or callable(item):
            c_tgt = item
        elif isinstance(item, dict):
            c_tgt = item.get("canon_target") or item.get("canon_actor")
            if "spec" in item and isinstance(item["spec"], dict):
                fig_spec.update(item["spec"])
            for k, v in item.items():
                if k not in _LAYOUT_KEYS:
                    fig_spec[k] = v
            if item.get("x") is not None:
                raw_x = float(item["x"])
            if item.get("y") is not None:
                raw_gy = float(item["y"])
            elif item.get("ground") is not None:
                raw_gy = H * float(item["ground"])
            if item.get("sc") is not None:
                raw_sc = float(item["sc"]) * res_k
            elif item.get("scale") is not None:
                raw_sc = float(item["scale"]) * base_sc * res_k
            if item.get("hit_weapon"):
                hit_w = str(item["hit_weapon"])
            elif item.get("weapon"):
                hit_w = str(item["weapon"])

        tx = raw_x if raw_x is not None else W * (xf if fd > 0 else (1.0 - xf))
        tgy = raw_gy if raw_gy is not None else H * gf
        tsc = raw_sc if raw_sc is not None else base_sc * sm * res_k

        resolved.append({
            "index": idx,
            "x": tx,
            "gy": tgy,
            "sc": tsc,
            "fig_spec": fig_spec,
            "hit_weapon": hit_w,
            "canon_target": c_tgt,
        })
    return resolved


# =====================================================================
# 6. MAIN ENTRYPOINTS: `throw_and_return_frame` & `ricochet_chain_frame`
# =====================================================================

def _render_multi_target_ricochet_frame(
    spec: ProjectileSpec,
    u: float,
    attacker: Optional[Dict[str, Any]],
    targets: Sequence[Any],
    *,
    W: int,
    H: int,
    ground: float,
    sc: float,
    bg: Optional[str],
    palette: Optional[str],
    fd: int,
    attacker_x: Optional[float],
    camera_shake: bool,
    boil: int,
    return_meta: bool,
    canon_thrower: Any = None,
    canon_target: Any = None,
    canon_targets: Optional[Sequence[Any]] = None,
    transparent_bg: bool = False,
    layer_only: bool = False,
    projectile_only: bool = False,
) -> Any:
    """Internal renderer for 2+ target ricochet chains + soaring boomerang return + catch."""
    res_k = H / 720.0
    n_t = len(targets)
    sched = get_ricochet_schedule(n_t)
    w_end = sched["windup"][1]
    c_start = sched["catch"][0]
    impacts = sched["impacts"]
    uid = _uid("ric")

    # Slight zoom-out for attacker so 3-target battlefield has heroic breathing room
    atk_sc = float(sc) * (0.90 if n_t >= 3 else 0.93) * res_k
    gy = H * float(ground)
    ax = float(attacker_x) if attacker_x is not None else W * ((0.185 if n_t >= 3 else 0.195) if fd > 0 else (0.815 if n_t >= 3 else 0.805))

    atk_spec = dict(spec.default_attacker)
    if attacker:
        atk_spec.update(attacker)

    tgt_list = _resolve_ricochet_targets(targets, spec, W, H, ground, float(sc), fd)

    # 1. Evaluate synced attacker & per-target poses (each target reacts to its own hit_t!)
    st_atk = _attacker_pose(spec, u, facing=fd, windup_end=w_end, catch_start=c_start)
    if canon_thrower is not None:
        res_atk = _render_canon_thrower_side(
            canon_thrower, spec, st_atk, u, ax, gy, atk_sc, fd,
            uid=f"{uid}_atk", W=W, H=H, release_t=w_end, catch_t=c_start,
            attacker_overrides=attacker,
        )
    else:
        res_atk = cm.render_fighter(
            st_atk, ax, gy, sc=atk_sc, fighter_spec=atk_spec,
            uid=f"{uid}_atk", w=W, h=H, include_speed_lines=False,
        )

    kb_scale = 0.56 if n_t >= 3 else 0.68
    res_tgts: List[Dict[str, Any]] = []
    for i, tinfo in enumerate(tgt_list):
        st_t = _target_pose(
            u, facing=-fd, hit_weapon=tinfo["hit_weapon"],
            hit_t=impacts[i], knockback_scale=kb_scale,
        )
        c_tgt = tinfo.get("canon_target")
        if c_tgt is None and canon_targets is not None and i < len(canon_targets):
            c_tgt = canon_targets[i]
        if c_tgt is None and canon_target is not None:
            c_tgt = canon_target
        r_t = cm.render_fighter(
            st_t, tinfo["x"], tinfo["gy"], sc=tinfo["sc"], fighter_spec=tinfo["fig_spec"],
            uid=f"{uid}_tgt{i}", w=W, h=H, include_speed_lines=False,
            canon_actor=c_tgt,
        )
        res_tgts.append(r_t)

    # 2. Exact anchor computation for release, each target's chest at impact, and catch!
    atk_dx_mul = float(res_atk.get("dx_mul", 1.0)) if canon_thrower is not None else 1.0
    def _anchor_hand_at(t_ref: float) -> Tuple[float, float]:
        st_r = _attacker_pose(spec, t_ref, facing=fd, windup_end=w_end, catch_start=c_start)
        eff_px = ax + st_r["dx"] * atk_sc * atk_dx_mul
        eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * atk_sc + st_r["dy"] * atk_sc
        t_deg = st_r["tilt"] * (0.65 if canon_thrower is not None else 1.0)
        l_deg = st_r["lean"] * (0.55 if canon_thrower is not None else 1.0)
        sx_r = (1.0 + (st_r["squash_x"] - 1.0) * 0.45) if canon_thrower is not None else st_r["squash_x"]
        sy_r = (1.0 + (st_r["squash_y"] - 1.0) * 0.45) if canon_thrower is not None else st_r["squash_y"]
        pt = cm.design_to_screen(
            st_r["hand_near_design"], eff_px, eff_py, atk_sc, gy,
            tilt_deg=t_deg, lean_deg=l_deg,
            sx=sx_r, sy=sy_r, upper_body=True,
        )
        if spec.catch_style == "fingertip" and t_ref >= (c_start - 0.04):
            return (pt[0] + fd * 10.0 * res_k, pt[1] - 32.0 * res_k)
        return pt

    def _anchor_target_chest_at(tinfo: Dict[str, Any], hit_t: float) -> Tuple[float, float]:
        st_r = _target_pose(
            hit_t, facing=-fd, hit_weapon=tinfo["hit_weapon"],
            hit_t=hit_t, knockback_scale=kb_scale,
        )
        tsc = tinfo["sc"]
        tgy = tinfo["gy"]
        eff_px = tinfo["x"] + st_r["dx"] * tsc
        eff_py = tgy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * tsc + st_r["dy"] * tsc
        return cm.design_to_screen(
            (cm.DESIGN_HEAD_X + (-fd) * 26.0, 1055.0), eff_px, eff_py, tsc, tgy,
            tilt_deg=st_r["tilt"], lean_deg=st_r["lean"],
            sx=st_r["squash_x"], sy=st_r["squash_y"], upper_body=True,
        )

    hand_now = res_atk["anchors"]["hand_near"]
    release_pt = _anchor_hand_at(w_end + 0.01)
    strike_pts = [_anchor_target_chest_at(tgt_list[i], impacts[i]) for i in range(n_t)]
    catch_pt = _anchor_hand_at(c_start)

    # 3. Compute multi-target ricochet trajectory kinematics
    kin = compute_ricochet_trajectory(
        spec, u,
        hand_pt=hand_now,
        release_pt=release_pt,
        strike_pts=strike_pts,
        catch_pt=catch_pt,
        hold_deg=st_atk["hold_deg"],
        facing=fd, w=W, h=H,
    )

    # 4. Backdrop (with storm lightning flash on EACH Vajra impact!)
    flash_amt = 0.0
    if spec.impact_style == "lightning_strike":
        for ht in impacts:
            if ht <= u <= ht + 0.11:
                flash_amt = max(flash_amt, 0.84 * math.sin(math.pi * _clamp01((u - ht) / 0.11)))
    if transparent_bg or layer_only or projectile_only:
        bg_svg = ""
    else:
        bg_svg = bg if bg is not None else _select_backdrop(
            palette or spec.default_backdrop, W, H, gy, flash_amt=flash_amt,
        )

    # 5. Speed lines during launch and high-speed ricochet legs!
    speed_svg = ""
    if (not (transparent_bg or layer_only or projectile_only)) and w_end <= u <= sched["return"][0]:
        sp_int = 0.44 * math.sin(math.pi * _clamp01((u - w_end) / max(1e-6, sched["return"][0] - w_end)))
        if sp_int > 0.04:
            speed_svg = shots.speed_lines(
                w=W, h=H, mode="horizontal", intensity=sp_int, t=u,
                cx=kin.x, cy=kin.y, color=_harm(spec.glow_color, "fx"), ink=INK,
                direction=fd, seed=31,
            )

    # 6. Warm golden light cast onto attacker during Chakra windup & catch!
    cast_light_svg = ""
    if spec.name == "chakra" and (kin.phase in ("windup", "catch")):
        lit_int = 0.65 if kin.phase == "windup" else 0.72 * (1.0 - 0.3 * kin.phase_u)
        cast_light_svg = wc.cast_golden_light(
            kin.x, kin.y,
            face_pt=res_atk["anchors"]["head"],
            hand_pt=hand_now,
            intensity=lit_int,
            radius=220.0 * res_k,
            uid=f"{uid}_lit",
        )

    # 7. Render trail, chain-ricochet FX, per-target impact FX, projectile body, and catch starburst
    trail_svg = _render_trail(spec, kin, res_k, catch_pt, uid=f"{uid}_tr")
    chain_fx_svg = _render_ricochet_chain_fx(spec, u, strike_pts, impacts, res_k, uid=f"{uid}_ch")
    proj_svg = _render_weapon_body(spec, kin, sc=atk_sc, res_k=res_k, uid=f"{uid}_wp")
    impacts_svg = "".join(
        _render_impact_fx(
            spec, kin.impact_us[i], strike_pts[i], W, H, res_k,
            uid=f"{uid}_imp{i}", seed=19 + i * 17,
            fx_scale=0.88 if n_t >= 3 else 0.94,
        )
        for i in range(n_t)
        if kin.impact_us[i] >= 0.0
    )
    catch_svg = _render_catch_fx(spec, kin.catch_u, (kin.x, kin.y), res_k, uid=f"{uid}_cat")

    # Depth-sort targets back-to-front by ground Y (`gy`) so closer foreground targets naturally overlap farther ones!
    sorted_idx = sorted(range(n_t), key=lambda idx: tgt_list[idx]["gy"])
    tgts_back_fx = "".join(res_tgts[i]["back_fx"] for i in sorted_idx)
    tgts_figs = "".join(res_tgts[i]["fig_svg"] + res_tgts[i]["front_fx"] for i in sorted_idx)

    if projectile_only:
        inner = chain_fx_svg + impacts_svg + trail_svg + catch_svg + proj_svg
    else:
        inner = (
            bg_svg
            + speed_svg
            + res_atk["back_fx"] + tgts_back_fx
            + res_atk["fig_svg"] + res_atk["front_fx"]
            + cast_light_svg
            + tgts_figs
            + chain_fx_svg
            + impacts_svg
            + trail_svg
            + catch_svg
            + proj_svg
        )

    # 8. Overscan-safe camera shake on EACH ricochet impact!
    shake = 0.0
    if camera_shake and not (transparent_bg or layer_only or projectile_only):
        for ht in impacts:
            if ht <= u <= ht + 0.10:
                su = _clamp01((u - ht) / 0.10)
                shake = max(shake, 14.0 * res_k * (1.0 - su))
    if shake > 0.25:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=u * 16.0)

    svg_out = _finalize_projectile_output(inner, W, H, uid, boil=boil, layer_only=layer_only, transparent_bg=transparent_bg)
    if not return_meta:
        return svg_out

    meta = dict(
        weapon=spec.name,
        mode="ricochet_chain",
        n_targets=n_t,
        phase=kin.phase,
        phase_u=kin.phase_u,
        active_leg=kin.active_leg,
        t=u,
        projectile_xy=(round(kin.x, 1), round(kin.y, 1)),
        release_pt=(round(release_pt[0], 1), round(release_pt[1], 1)),
        strike_pts=[(round(p[0], 1), round(p[1], 1)) for p in strike_pts],
        impact_times=list(impacts),
        impact_us=[round(v, 3) for v in kin.impact_us],
        catch_pt=(round(catch_pt[0], 1), round(catch_pt[1], 1)),
        attacker_anchors=res_atk["anchors"],
        target_anchors=[r["anchors"] for r in res_tgts],
        camera_shake=round(shake, 2),
    )
    return svg_out, meta



# =====================================================================
# 6B. FRONT-VIEW & 3/4-VIEW PERSPECTIVE THROW & RETURN POV ENGINE
# =====================================================================

def _front_attacker_pose(
    spec: ProjectileSpec,
    t: float,
    view: str = "front",
    facing: int = 1,
) -> Dict[str, Any]:
    """Build synchronized front-view or 3/4-view hero/deity throwing & catching pose.

    Timeline:
      - Windup (`0.00-0.18`): Hero raises weapon high & clear of crown, coiled athletic stance.
      - Outbound (`0.18-0.46`): Explosive whip-forward throw toward camera, heroic follow-through.
      - Impact (`0.46-0.58`): Commanding follow-through behind blazing foreground impact.
      - Return (`0.58-0.86`): Smooth weight shift & raised open/fingertip catching hand.
      - Catch (`0.86-1.00`): Subtle absorption recoil & radiant heroic recovery.
    """
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    is_fingertip = (spec.catch_style == "fingertip")
    is_tq = (view == "three_quarter")

    # Throwing side: viewer's right ('R') when fd>0 in front view, or leading/near side in 3/4
    throw_side = "R" if fd >= 0 else "L"
    off_side = "L" if throw_side == "R" else "R"
    throw_sd = 1 if throw_side == "R" else -1

    # Raised catch angles keep weapon cleanly beside/above shoulder with ZERO crown overlap
    c_u = 132.0 if is_fingertip else 124.0
    c_f = 166.0 if is_fingertip else 156.0
    c_hand = "open"

    keys = [
        # 0.00: Heroic raised-weapon windup (glowing clearly in open sky beside Kirita crown)
        (0.00, dict(
            u_t=136.0, f_t=158.0, h_deg=spec.hold_deg_windup * 0.45,
            u_o=42.0, f_o=74.0, hand_t="open" if is_fingertip else "fist", hand_o="open",
            dx=-throw_sd * 6.0, dy=0.0, tilt=-throw_sd * 4.5, ht=-throw_sd * 2.0,
            sq=-0.025, hair=8.0, cloth=6.0, expr="stern", mouth="stern",
            leg_l_th=11.0, leg_l_sh=-4.0, leg_r_th=11.0, leg_r_sh=-4.0,
        )),
        # 0.14: Peak coiled windup right before launch
        (0.14, dict(
            u_t=150.0, f_t=170.0, h_deg=spec.hold_deg_windup * 0.62,
            u_o=62.0, f_o=106.0, hand_t="open" if is_fingertip else "fist", hand_o="open",
            dx=-throw_sd * 14.0, dy=4.0, tilt=-throw_sd * 8.5, ht=-throw_sd * 4.0,
            sq=-0.055, hair=16.0, cloth=13.0, expr="angry", mouth="grit",
            leg_l_th=13.0, leg_l_sh=-5.0, leg_r_th=13.0, leg_r_sh=-5.0,
        ), "in"),
        # 0.21: Explosive snap-throw straight toward camera (foreshortened heroic thrust arm!)
        (0.21, dict(
            u_t=106.0, f_t=116.0, fl_t=152.0, h_deg=24.0,
            u_o=64.0, f_o=98.0, hand_t="open", hand_o="fist",
            dx=throw_sd * 14.0, dy=-4.0, tilt=throw_sd * 8.5, ht=throw_sd * 2.5,
            sq=0.055, hair=-18.0, cloth=-16.0, expr="angry", mouth="ah",
            leg_l_th=14.0, leg_l_sh=-5.0, leg_r_th=14.0, leg_r_sh=-5.0,
        ), "in3"),
        # 0.36: Strong dynamic follow-through watching weapon roar into foreground
        (0.36, dict(
            u_t=92.0, f_t=104.0, fl_t=162.0, h_deg=18.0,
            u_o=52.0, f_o=82.0, hand_t="open", hand_o="fist",
            dx=throw_sd * 16.0, dy=-2.0, tilt=throw_sd * 6.5, ht=throw_sd * 2.0,
            sq=0.01, hair=-12.0, cloth=-10.0, expr="stern", mouth="grit",
            leg_l_th=13.0, leg_l_sh=-4.0, leg_r_th=13.0, leg_r_sh=-4.0,
        ), "out"),
        # 0.56: Commanding follow-through held behind foreground impact!
        (0.56, dict(
            u_t=86.0, f_t=96.0, fl_t=178.0, h_deg=14.0,
            u_o=42.0, f_o=64.0, hand_t="open", hand_o="fist",
            dx=throw_sd * 10.0, dy=0.0, tilt=throw_sd * 4.5, ht=throw_sd * 1.5,
            sq=0.0, hair=-6.0, cloth=-5.0, expr="stern", mouth="stern",
            leg_l_th=11.0, leg_l_sh=-4.0, leg_r_th=11.0, leg_r_sh=-4.0,
        ), "inout"),
        # 0.74: Raising catching arm cleanly out & up, tracking incoming boomerang arc
        (0.74, dict(
            u_t=c_u - 10.0, f_t=c_f - 10.0, h_deg=spec.hold_deg_catch,
            u_o=32.0, f_o=24.0, hand_t=c_hand, hand_o="fist",
            dx=-throw_sd * 2.0, dy=0.0, tilt=-throw_sd * 2.5, ht=throw_sd * 3.0,
            sq=0.01, hair=7.0, cloth=6.0, expr="stern", mouth="stern",
            leg_l_th=10.0, leg_l_sh=-3.0, leg_r_th=10.0, leg_r_sh=-3.0,
        ), "inout"),
        # 0.85: Catching hand locked & glowing for incoming catch!
        (0.85, dict(
            u_t=c_u, f_t=c_f, h_deg=spec.hold_deg_catch,
            u_o=28.0, f_o=20.0, hand_t=c_hand, hand_o="fist",
            dx=-throw_sd * 4.0, dy=0.0, tilt=-throw_sd * 3.0, ht=throw_sd * 2.0,
            sq=0.015, hair=10.0, cloth=8.0, expr="stern", mouth="stern",
            leg_l_th=10.0, leg_l_sh=-3.0, leg_r_th=10.0, leg_r_sh=-3.0,
        ), "out"),
        # 0.89: Catch absorption recoil (subtle squash + slight arm dip)
        (0.89, dict(
            u_t=c_u - 8.0, f_t=c_f - 7.0, h_deg=spec.hold_deg_catch - 6.0,
            u_o=26.0, f_o=18.0, hand_t="open" if is_fingertip else "fist", hand_o="fist",
            dx=-throw_sd * 6.0, dy=4.0, tilt=-throw_sd * 5.0, ht=throw_sd * 1.0,
            sq=-0.042, hair=13.0, cloth=11.0, expr="stern", mouth="mm",
            leg_l_th=11.0, leg_l_sh=-4.0, leg_r_th=11.0, leg_r_sh=-4.0,
        ), "in"),
        # 1.00: Confident heroic front/3-4 recovery with weapon blazing at fingertips/palm!
        (1.00, dict(
            u_t=c_u - 2.0, f_t=c_f - 2.0, h_deg=spec.hold_deg_catch,
            u_o=24.0, f_o=16.0, hand_t="open" if is_fingertip else "fist", hand_o="fist",
            dx=0.0, dy=0.0, tilt=-throw_sd * 1.5, ht=0.0,
            sq=0.0, hair=4.0, cloth=3.0,
            expr="happy" if is_fingertip else "stern",
            mouth="smile" if is_fingertip else "stern",
            leg_l_th=9.0, leg_l_sh=-3.0, leg_r_th=9.0, leg_r_sh=-3.0,
        ), "out"),
    ]
    k = _kf_dict(keys, u)
    phase, phase_u = get_front_phase_info(u)

    # In 3/4 view, keep throwing arm in front (back=False) for clear silhouette
    arm_throw = ch.Arm(
        throw_side, upper=k["u_t"], fore=k["f_t"], fl=float(k.get("fl_t", 198.0)),
        hand=k["hand_t"], hold=None, back=False,
    )
    arm_off = ch.Arm(
        off_side, upper=k["u_o"], fore=k["f_o"],
        hand=k["hand_o"], hold=None, back=is_tq and (off_side == ("R" if fd > 0 else "L")),
    )

    legs_dict = None if is_tq else {
        "L": {"thigh": k["leg_l_th"], "shin": k["leg_l_sh"], "lift": 0.0},
        "R": {"thigh": k["leg_r_th"], "shin": k["leg_r_sh"], "lift": 0.0},
    }

    # Subtle dynamic gaze tracking the weapon
    if u < 0.18:
        gaze = (throw_sd * 0.25, -0.20)
    elif u < 0.58:
        gaze = (0.0, 0.05)
    elif u < 0.86:
        gaze = (throw_sd * 0.40, -0.25)
    else:
        gaze = (throw_sd * 0.20, -0.15)

    return dict(
        view=view,
        t=u,
        phase=phase,
        phase_u=phase_u,
        facing=fd,
        throw_side=throw_side,
        throw_sd=throw_sd,
        arm_throw=arm_throw,
        arm_off=arm_off,
        arms=[arm_off, arm_throw],
        legs=legs_dict,
        dx=k["dx"],
        dy=k["dy"],
        tilt=k["tilt"],
        head_tilt=k["ht"],
        squash_x=1.0 - k["sq"],
        squash_y=1.0 + k["sq"],
        hair_sway=throw_sd * k["hair"],
        cloth_sway=throw_sd * k["cloth"],
        pallu_sway=throw_sd * k["cloth"] * 0.85,
        neck_sway=throw_sd * k["cloth"] * 0.65,
        jewel_sway=throw_sd * k["cloth"] * 0.80,
        expression=k["expr"],
        mouth=k["mouth"],
        gaze=gaze,
        eye_pop=0.26 if 0.16 <= u <= 0.28 else None,
        hold_deg=k["h_deg"],
    )


def _front_design_to_screen(
    pt: Tuple[float, float],
    eff_px: float,
    eff_py: float,
    eff_sc: float,
    ax: float,
    gy: float,
    tilt_deg: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    upper_body: bool = True,
) -> Tuple[float, float]:
    """Map a design-space point `(x, y)` on a front/3-4 `Figure` to exact screen coordinates."""
    x, y = float(pt[0]), float(pt[1])
    if upper_body and abs(tilt_deg) > 1e-4:
        tx0, ty0 = 540.0, 1230.0
        rad = math.radians(tilt_deg)
        dx, dy = x - tx0, y - ty0
        x = tx0 + dx * math.cos(rad) - dy * math.sin(rad)
        y = ty0 + dx * math.sin(rad) + dy * math.cos(rad)
    scr_x = eff_px + (x - 540.0) * eff_sc
    scr_y = eff_py + (y - 745.0) * eff_sc
    # Apply ground-pivoted squash/stretch wrapper around (ax, gy)
    scr_x = ax + (scr_x - ax) * sx
    scr_y = gy + (scr_y - gy) * sy
    return (scr_x, scr_y)


def _compute_front_hand_anchor(
    pose: Dict[str, Any],
    spec: ProjectileSpec,
    ax: float,
    gy: float,
    eff_sc: float,
    atk_spec: Dict[str, Any],
    res_k: float,
    is_catch: bool = False,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Compute exact `(hand_screen_pt, head_screen_pt)` for a front/3-4 Figure pose."""
    view = pose["view"]
    fd = pose["facing"]
    arm_t: ch.Arm = pose["arm_throw"]

    # Match Figure's exact shoulder width calculation (`crayon_human.Figure.__init__`)
    build = float(atk_spec.get("build", 1.0))
    muscle = float(atk_spec.get("muscle", 0.0))
    gender = atk_spec.get("gender", "male")
    base_sw = 132.0 if gender == "female" else 148.0
    sw = base_sw * build * (1.0 + 0.14 * max(0.0, muscle))

    if view == "three_quarter":
        is_far = (arm_t.sd == fd) or arm_t.back
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
    else:
        sw_a = (sw - 8.0) if abs(sw - 148.0) > 1e-3 else 140.0

    _, E, W = arm_t.joints(sw_a)
    # Advance along forearm direction from wrist W to palm/fingertip center (+44 design px)
    fdx, fdy = W[0] - E[0], W[1] - E[1]
    flen = max(1e-4, math.hypot(fdx, fdy))
    ext = 48.0 if (spec.catch_style == "fingertip") else 34.0
    palm_design = (W[0] + fdx / flen * ext, W[1] + fdy / flen * ext)

    eff_px = ax + pose["dx"] * eff_sc
    eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + pose["dy"] * eff_sc

    hand_pt = _front_design_to_screen(
        palm_design, eff_px, eff_py, eff_sc, ax, gy,
        tilt_deg=pose["tilt"], sx=pose["squash_x"], sy=pose["squash_y"], upper_body=True,
    )
    head_pt = _front_design_to_screen(
        (540.0, 745.0), eff_px, eff_py, eff_sc, ax, gy,
        tilt_deg=pose["tilt"], sx=pose["squash_x"], sy=pose["squash_y"], upper_body=True,
    )
    if spec.catch_style == "fingertip":
        # Hover Sudarshana Chakra cleanly just above the raised index/fingertips
        lift_y = (30.0 if is_catch else 26.0) * res_k
        shift_x = pose["throw_sd"] * 6.0 * res_k
        hand_pt = (hand_pt[0] + shift_x, hand_pt[1] - lift_y)
    return hand_pt, head_pt


def _render_front_attacker(
    pose: Dict[str, Any],
    spec: ProjectileSpec,
    ax: float,
    gy: float,
    eff_sc: float,
    atk_spec: Dict[str, Any],
    res_k: float,
    uid: str,
) -> Dict[str, Any]:
    """Render front-view or 3/4-view hero/deity via `crayon_human.Figure` with grounded shadow & motion."""
    eff_px = ax + pose["dx"] * eff_sc
    eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + pose["dy"] * eff_sc

    fig_kw = dict(atk_spec)
    fig_kw.update(
        view=pose["view"],
        facing=pose["facing"],
        arms=pose["arms"],
        legs=pose["legs"],
        tilt=pose["tilt"],
        head_tilt=pose["head_tilt"],
        hair_sway=pose["hair_sway"],
        cloth_sway=pose["cloth_sway"],
        pallu_sway=pose["pallu_sway"],
        neck_sway=pose["neck_sway"],
        jewel_sway=pose["jewel_sway"],
        expression=pose["expression"],
        mouth=pose["mouth"],
        gaze=pose["gaze"],
        eye_pop=pose["eye_pop"],
    )
    fig = Figure(uid, **fig_kw).place(eff_px, eff_py, eff_sc)
    raw_svg = fig.svg()

    sx, sy = pose["squash_x"], pose["squash_y"]
    if abs(sx - 1.0) > 1e-3 or abs(sy - 1.0) > 1e-3:
        fig_svg = (
            f'<g transform="translate({ax:.1f} {gy:.1f}) scale({sx:.4f} {sy:.4f}) '
            f'translate({-ax:.1f} {-gy:.1f})">{raw_svg}</g>'
        )
    else:
        fig_svg = raw_svg

    # Grounded contact shadow ellipse under hero's feet
    sh_rx = 92.0 * res_k
    sh_ry = 14.0 * res_k
    back_fx = (
        f'<ellipse cx="{eff_px:.1f}" cy="{gy + 3.0 * res_k:.1f}" rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" '
        f'fill="#221638" opacity="0.28"/>'
    )

    hand_pt, head_pt = _compute_front_hand_anchor(
        pose, spec, ax, gy, eff_sc, atk_spec, res_k, is_catch=(pose["phase"] == "catch"),
    )
    return {
        "fig_svg": fig_svg,
        "back_fx": back_fx,
        "anchors": {
            "hand": hand_pt,
            "head": head_pt,
            "feet": (eff_px, gy),
        },
    }


def _eval_front_perspective_curve(
    spec: ProjectileSpec,
    t: float,
    release_pt: Tuple[float, float],
    impact_pt: Tuple[float, float],
    catch_pt: Tuple[float, float],
    throw_sd: int,
    w: int,
    h: int,
    res_k: float,
) -> Tuple[Tuple[float, float], Tuple[float, float], float]:
    """Evaluate continuous 3D perspective path `((x, y), (tx, ty), persp_scale)` for `t in [0.18, 0.86]`.

    - Outbound (`0.18-0.46`): Launches straight toward foreground camera plane with dramatic
      3D perspective scaling (`0.55x -> 2.10x`) and subtle kinetic whip curve.
    - Foreground Impact (`0.46-0.58`): Blazing camera-plane strike (`2.10x -> 2.18x -> 2.00x`)
      with short foreground slash/bank motion.
    - Boomerang Return (`0.58-0.86`): Loops wide along a sweeping curved boomerang arc,
      shrinking smoothly back in perspective (`2.00x -> 0.65x`) toward hero's catching hand.
    """
    sd = 1 if throw_sd >= 0 else -1
    W, H = float(w), float(h)

    # Outbound Bezier: raised hand -> sweeping perspective curve straight into foreground camera plane!
    o_p0 = release_pt
    o_p1 = (
        _lerp(release_pt[0], impact_pt[0], 0.28) + sd * 92.0 * res_k,
        _lerp(release_pt[1], impact_pt[1], 0.24) - 42.0 * res_k,
    )
    o_p2 = (
        _lerp(release_pt[0], impact_pt[0], 0.74) + sd * 54.0 * res_k,
        _lerp(release_pt[1], impact_pt[1], 0.80) + 18.0 * res_k,
    )
    o_p3 = impact_pt

    # Foreground exit point at end of impact window (t=0.58)
    exit_pt = (
        _clamp(impact_pt[0] + sd * 96.0 * res_k, W * 0.14, W * 0.86),
        _clamp(impact_pt[1] - 42.0 * res_k, H * 0.20, H * 0.74),
    )

    # Wide sweeping boomerang return arc (curves wide out to the side & high across sky, then drops to catch_pt!)
    wide_x = W * (0.88 if sd > 0 else 0.12)
    r_p0 = exit_pt
    r_p1 = (wide_x, _clamp(impact_pt[1] - 115.0 * res_k, H * 0.14, H * 0.50))
    r_p2 = (
        _lerp(wide_x, catch_pt[0], 0.42),
        max(H * 0.10, catch_pt[1] - 185.0 * res_k),
    )
    r_p3 = catch_pt

    if t < 0.46:
        u_out = _clamp01((t - 0.18) / (0.46 - 0.18))
        eu = _launch_accel_curve(u_out, whip=0.36)
        pt = _cubic_bezier(o_p0, o_p1, o_p2, o_p3, eu)
        tan = _cubic_bezier_tan(o_p0, o_p1, o_p2, o_p3, eu)
        # Dramatic 3D perspective scaling: 0.55x -> 2.10x (accelerating like 1/z camera projection!)
        persp_s = _lerp(0.55, 2.10, u_out ** 1.35)
        return pt, tan, persp_s

    if t <= 0.58:
        u_imp = _clamp01((t - 0.46) / (0.58 - 0.46))
        eu = _ease(u_imp, "inout")
        # Foreground camera-plane slash & bank into boomerang exit
        px = _lerp(impact_pt[0], exit_pt[0], eu ** 1.25) + sd * 18.0 * res_k * math.sin(math.pi * u_imp)
        py = _lerp(impact_pt[1], exit_pt[1], eu ** 1.15) - 14.0 * res_k * math.sin(math.pi * u_imp)
        tx = exit_pt[0] - impact_pt[0] + sd * 24.0 * res_k
        ty = exit_pt[1] - impact_pt[1]
        # Peak foreground scale pulse (2.10x -> 2.18x -> 2.00x)
        persp_s = _lerp(2.10, 2.00, u_imp) + 0.10 * math.sin(math.pi * u_imp)
        return (px, py), (tx, ty), persp_s

    # Boomerang return phase [0.58..0.86]
    u_ret = _clamp01((t - 0.58) / (0.86 - 0.58))
    if spec.returns:
        eu = _return_decel_curve(u_ret, power=1.54)
        pt = _cubic_bezier(r_p0, r_p1, r_p2, r_p3, eu)
        tan = _cubic_bezier_tan(r_p0, r_p1, r_p2, r_p3, eu)
        # Smooth perspective shrink back toward hero's catching hand: 2.00x -> 0.65x
        persp_s = _lerp(2.00, 0.65, u_ret ** 0.85)
        return pt, tan, persp_s
    else:
        px = exit_pt[0] + sd * 460.0 * res_k * u_ret
        py = exit_pt[1] - 110.0 * res_k * u_ret
        persp_s = _lerp(2.00, 2.60, u_ret)
        return (px, py), (sd * 1.0, -0.24), persp_s


def compute_front_perspective_trajectory(
    spec: ProjectileSpec,
    t: float,
    hand_pt: Tuple[float, float],
    release_pt: Tuple[float, float],
    impact_pt: Tuple[float, float],
    catch_pt: Tuple[float, float],
    hold_deg: float,
    throw_sd: int = 1,
    w: int = 1280,
    h: int = 720,
) -> ProjectileKinematics:
    """Compute 5-phase front-view / 3/4-view 3D perspective throw & boomerang return kinematics."""
    _wf = _finite_num(w, 1280.0)
    _hf = _finite_num(h, 720.0)
    w = max(160, int(round(_wf))) if _wf > 0 else 1280
    h = max(160, int(round(_hf))) if _hf > 0 else 720
    t = _clamp01(t)
    sd = 1 if _finite_num(throw_sd, 1.0) >= 0 else -1
    hold_deg = _finite_num(hold_deg, 0.0)
    _def_hand = (w * 0.50, h * 0.50)
    hand_pt = _finite_pt(hand_pt, _def_hand)
    release_pt = _finite_pt(release_pt, hand_pt)
    impact_pt = _finite_pt(impact_pt, (w * 0.50 + sd * w * 0.12, h * 0.58))
    catch_pt = _finite_pt(catch_pt, hand_pt)
    res_k = h / 720.0
    phase, u = get_front_phase_info(t)

    impact_u = _clamp01((t - 0.46) / 0.16) if 0.46 <= t <= 0.62 else -1.0
    catch_u = _clamp01((t - 0.86) / 0.14) if (spec.returns and t >= 0.86) else -1.0

    # 1. Windup (0.00-0.18): Raised & glowing brightly in hero's hand
    if phase == "windup":
        persp_s = _lerp(0.62, 0.68, u) if spec.spin_mode == "discus_3d" else _lerp(0.76, 0.82, u)
        if spec.spin_mode == "discus_3d":
            ang = t * 1550.0
            tilt = _lerp(18.0, 34.0, u)
            yaw = sd * _lerp(-10.0, 14.0, u)
            spd = _lerp(0.95, 1.75, u)
        else:
            ang = sd * hold_deg
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.25, 0.85, u)
        return ProjectileKinematics(
            phase=phase, phase_u=u, t=t,
            x=hand_pt[0], y=hand_pt[1], tx=float(sd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=0.88 + 0.68 * u, scale=spec.scale * persp_s,
            is_held=True, trail_pts=[], impact_u=impact_u, catch_u=catch_u,
            orbit_front=True, impact_us=[impact_u], active_leg=-1,
            trail_scales=[], persp_scale=persp_s,
        )

    # 2. Catch (0.86-1.00): Radiant fingertip/hand catch in front view
    if phase == "catch" and spec.returns:
        persp_s = _lerp(0.65, 0.68, _ease(u, "out")) if spec.spin_mode == "discus_3d" else _lerp(0.76, 0.80, _ease(u, "out"))
        if spec.catch_style == "fingertip":
            ang = 2000.0 + u * 720.0
            tilt = _lerp(24.0, 10.0, _ease(u, "out"))
            yaw = sd * _lerp(-12.0, 2.0, _ease(u, "out"))
            spd = _lerp(1.45, 0.95, u)
        else:
            ang = sd * _lerp(hold_deg - 16.0, hold_deg, _ease(u, "out"))
            tilt = 0.0
            yaw = 0.0
            spd = _lerp(0.70, 0.15, u)
        return ProjectileKinematics(
            phase=phase, phase_u=u, t=t,
            x=hand_pt[0], y=hand_pt[1], tx=float(sd), ty=0.0,
            angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
            spin_speed=spd, glow=1.42 - 0.45 * u, scale=spec.scale * persp_s,
            is_held=True, trail_pts=[], impact_u=impact_u, catch_u=catch_u,
            orbit_front=True, impact_us=[impact_u], active_leg=2,
            trail_scales=[], persp_scale=persp_s,
        )

    # 3. Airborne 3D perspective phases (outbound, impact, return)
    pt, tan, persp_s = _eval_front_perspective_curve(
        spec, t, release_pt, impact_pt, catch_pt, sd, w, h, res_k,
    )
    tx, ty = tan
    tlen = max(1e-4, math.hypot(tx, ty))
    tx_n, ty_n = tx / tlen, ty / tlen
    tan_deg = math.degrees(math.atan2(ty_n, tx_n)) + 90.0

    # Sample perspective trail with matching per-point 3D scale!
    trail_span = 0.22 if phase == "outbound" else (0.14 if phase == "impact" else 0.18)
    n_trail = 20
    trail_pts: List[Tuple[float, float]] = []
    trail_scales: List[float] = []
    for i in range(n_trail):
        frac = i / float(n_trail - 1)
        ts = max(0.18, t - trail_span * (1.0 - frac))
        p_s, _, s_s = _eval_front_perspective_curve(
            spec, ts, release_pt, impact_pt, catch_pt, sd, w, h, res_k,
        )
        trail_pts.append(p_s)
        trail_scales.append(s_s)
    trail_pts[-1] = pt
    trail_scales[-1] = persp_s

    flight_elapsed = t - 0.18
    if spec.spin_mode == "discus_3d":
        ang = flight_elapsed * 360.0 * spec.spin_rate * 2.3
        if phase == "outbound":
            # Tilts open toward camera as it rockets into the foreground!
            tilt = _lerp(52.0, 22.0, u ** 0.9)
            yaw = sd * _lerp(18.0, -8.0, u)
            spd = 2.35
        elif phase == "impact":
            tilt = 22.0 + 18.0 * u
            yaw = sd * (-12.0 + 30.0 * u)
            spd = 2.50
        else:
            # Tilted dynamic boomerang bank smoothing back to flat fingertip hover
            tilt = _lerp(62.0, 26.0, u ** 1.25)
            yaw = math.degrees(math.atan2(ty_n, tx_n)) * 0.25 * (1.0 - u)
            spd = _lerp(2.15, 1.35, u)
    elif spec.spin_mode == "tumble":
        ang = sd * (hold_deg + flight_elapsed * 360.0 * spec.spin_rate * 2.15)
        tilt = 0.0
        yaw = 0.0
        spd = 2.05 if phase != "return" else _lerp(1.9, 0.95, u)
    else:
        ang = tan_deg
        tilt = 0.0
        yaw = 0.0
        spd = 1.75 if phase != "return" else _lerp(1.55, 0.85, u)

    glow = 1.50 if phase == "impact" else (1.28 if phase == "outbound" else _lerp(1.25, 1.05, u))
    return ProjectileKinematics(
        phase=phase, phase_u=u, t=t,
        x=pt[0], y=pt[1], tx=tx_n, ty=ty_n,
        angle_deg=ang, tilt_deg=tilt, yaw_deg=yaw,
        spin_speed=spd, glow=glow, scale=spec.scale * persp_s,
        is_held=False, trail_pts=trail_pts,
        impact_u=impact_u, catch_u=catch_u, orbit_front=True,
        impact_us=[impact_u], active_leg=0,
        trail_scales=trail_scales, persp_scale=persp_s,
    )


def _tapered_persp_ribbon_poly(
    pts: Sequence[Tuple[float, float]],
    scales: Sequence[float],
    base_w: float,
) -> str:
    """Build a 3D perspective-scaled tapered closed SVG polygon along `(pts, scales)`."""
    n = len(pts)
    if n < 2:
        return ""
    left, right = [], []
    for i, (px, py) in enumerate(pts):
        u = i / float(n - 1)
        sc_i = scales[i] if i < len(scales) else 1.0
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / l, dx / l
        # Envelope tapers cleanly at tail & head while widening strongly with 3D perspective scale!
        env = (0.10 + 0.90 * (u ** 1.05)) * (1.0 - 0.30 * max(0.0, (u - 0.86) / 0.14))
        hw = base_w * 0.5 * sc_i * env
        left.append((px + nx * hw, py + ny * hw))
        right.append((px - nx * hw, py - ny * hw))
    poly = left + list(reversed(right))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"


def _render_perspective_trail(
    spec: ProjectileSpec,
    kin: ProjectileKinematics,
    res_k: float,
    catch_pt: Tuple[float, float],
    uid: str,
) -> str:
    """Render 3D perspective-widening spiralling fire/lightning/plasma trail for front & 3/4 POV."""
    pts = kin.trail_pts
    scales = kin.trail_scales or [kin.persp_scale] * len(pts)
    n = len(pts)
    if n < 2:
        return ""

    p_col = _harm(spec.primary_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")
    style = spec.trail_style

    parts: List[str] = [f'<g class="projectile-persp-trail-{style}" pointer-events="none">']

    # Compute local perpendicular normals for helical spiral strands
    normals: List[Tuple[float, float]] = []
    for i in range(n):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = max(1e-4, math.hypot(dx, dy))
        normals.append((-dy / l, dx / l))

    # Build 2 counter-wound perspective-expanding helical spiral polylines!
    phase_spin = kin.t * 22.0
    turns = 2.4 if kin.phase in ("outbound", "impact") else 1.8
    spiral_a: List[Tuple[float, float]] = []
    spiral_b: List[Tuple[float, float]] = []
    for i, ((px, py), (nx, ny), sc_i) in enumerate(zip(pts, normals, scales)):
        u = i / float(n - 1)
        env = math.sin(math.pi * min(1.0, u * 0.94 + 0.03))
        base_amp = 36.0 if kin.phase == "outbound" else 28.0
        amp = (base_amp * res_k) * sc_i * (0.30 + 0.70 * env)
        theta = u * turns * 2.0 * math.pi - phase_spin
        off_a = math.sin(theta) * amp
        off_b = math.sin(theta + math.pi) * amp * 0.84
        spiral_a.append((px + nx * off_a, py + ny * off_a))
        spiral_b.append((px + nx * off_b, py + ny * off_b))

    # Add 3D perspective wake rings along outbound trajectory so Z-depth rush reads immediately!
    if kin.phase == "outbound":
        for ring_i in (5, 10, 15):
            if ring_i < n - 1:
                rx_c, ry_c = pts[ring_i]
                sc_r = scales[ring_i]
                rad_x = 34.0 * res_k * sc_r
                rad_y = 22.0 * res_k * sc_r
                op_r = 0.28 + 0.34 * (ring_i / float(n))
                r_col = ELECTRIC_CYAN if style == "lightning" else (GOLD_L if style == "fire_ribbon" else a_col)
                parts.append(
                    f'<ellipse cx="{rx_c:.1f}" cy="{ry_c:.1f}" rx="{rad_x:.1f}" ry="{rad_y:.1f}" '
                    f'fill="none" stroke="{r_col}" stroke-width="{max(1.4, 3.0 * sc_r * res_k):.1f}" '
                    f'stroke-dasharray="{18 * res_k * sc_r:.1f} {10 * res_k * sc_r:.1f}" '
                    f'stroke-opacity="{op_r:.3f}"/>'
                )

    if style == "fire_ribbon":
        # Perspective-widening blazing fire core + double-helix golden fire spirals + embers!
        outer_d = _tapered_persp_ribbon_poly(pts, scales, 44.0 * res_k)
        mid_d = _tapered_persp_ribbon_poly(pts, scales, 24.0 * res_k)
        core_d = _tapered_persp_ribbon_poly(pts, scales, 10.0 * res_k)
        sp_a_d = _tapered_persp_ribbon_poly(spiral_a, scales, 16.0 * res_k)
        sp_b_d = _tapered_persp_ribbon_poly(spiral_b, scales, 12.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{FIRE_DEEP}" opacity="0.38"/>'
            f'<path d="{mid_d}" fill="{FIRE_ORANGE}" opacity="0.68"/>'
            f'<path d="{core_d}" fill="{GOLD_HOT}" opacity="0.90"/>'
            f'<path d="{sp_a_d}" fill="{GOLD}" opacity="0.82"/>'
            f'<path d="{sp_b_d}" fill="{FIRE_AMBER}" opacity="0.72"/>'
        )
        # Luminous spiral edge strokes & flying perspective fire embers
        da = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in spiral_a)
        db = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in spiral_b)
        parts.append(
            f'<path d="{da}" fill="none" stroke="{GOLD_HOT}" stroke-width="{2.6 * res_k:.1f}" '
            f'stroke-linecap="round" opacity="0.88"/>'
            f'<path d="{db}" fill="none" stroke="{GOLD_L}" stroke-width="{2.0 * res_k:.1f}" '
            f'stroke-linecap="round" opacity="0.76"/>'
        )
        seed_b = int(kin.t * 48) + 5
        for k in range(2, n - 1, 2):
            ex, ey = spiral_a[k] if k % 4 == 0 else spiral_b[k]
            sc_k = scales[k]
            r_emb = (2.8 + 3.2 * _hash01(k + seed_b, 11)) * res_k * sc_k
            parts.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{r_emb:.1f}" '
                f'fill="{GOLD_HOT if k % 4 == 0 else FIRE_AMBER}" opacity="0.86"/>'
            )

    elif style == "lightning":
        # Perspective electric funnel + spiralling jagged lightning bolts + branching forks!
        outer_d = _tapered_persp_ribbon_poly(pts, scales, 42.0 * res_k)
        inner_d = _tapered_persp_ribbon_poly(pts, scales, 16.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{ELECTRIC_BLUE}" opacity="0.34"/>'
            f'<path d="{inner_d}" fill="{ELECTRIC_CYAN}" opacity="0.62"/>'
        )
        seed_base = int(kin.t * 60) + 11
        for b_idx, (col, base_sw, base_amp, strand) in enumerate([
            (ELECTRIC_BLUE, 7.5 * res_k, 18.0 * res_k, pts),
            (ELECTRIC_CYAN, 4.4 * res_k, 14.0 * res_k, spiral_a),
            (ELECTRIC_CORE, 2.2 * res_k, 10.0 * res_k, spiral_b),
        ]):
            bolt_pts = [strand[0]]
            for i in range(1, n - 1):
                sc_i = scales[i]
                nx, ny = normals[i]
                j = (_hash01(i * 11.3 + b_idx * 5.7 + seed_base, seed_base) - 0.5) * 2.0 * base_amp * sc_i
                bolt_pts.append((strand[i][0] + nx * j, strand[i][1] + ny * j))
            bolt_pts.append(pts[-1])
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in bolt_pts)
            sw = base_sw * (0.65 + 0.55 * kin.persp_scale)
            parts.append(
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            )
        # Crackling perspective side-forks
        for k in range(3, n - 1, 3):
            px, py = pts[k]
            sc_k = scales[k]
            ang = (_hash01(k + seed_base, 19) * 2.0 - 1.0) * math.pi
            flen = (20.0 + 22.0 * _hash01(k * 3, 29)) * res_k * sc_k
            fp = (px + math.cos(ang) * flen, py + math.sin(ang) * flen)
            jd = _jagged_lightning_path((px, py), fp, segs=3, amp=7.0 * res_k * sc_k, seed=k + seed_base)
            parts.append(
                f'<path d="{jd}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{2.8 * res_k:.1f}" opacity="0.80"/>'
                f'<path d="{jd}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{1.4 * res_k:.1f}" opacity="0.94"/>'
            )

    elif style == "steel_blur":
        outer_d = _tapered_persp_ribbon_poly(pts, scales, 44.0 * res_k)
        mid_d = _tapered_persp_ribbon_poly(pts, scales, 22.0 * res_k)
        sp_d = _tapered_persp_ribbon_poly(spiral_a, scales, 12.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{STEEL_MID}" opacity="0.44"/>'
            f'<path d="{mid_d}" fill="{STEEL_LIGHT}" opacity="0.74"/>'
            f'<path d="{sp_d}" fill="#fffdf6" opacity="0.86"/>'
        )

    elif style == "trident_beam":
        outer_d = _tapered_persp_ribbon_poly(pts, scales, 40.0 * res_k)
        mid_d = _tapered_persp_ribbon_poly(pts, scales, 20.0 * res_k)
        sp_d = _tapered_persp_ribbon_poly(spiral_a, scales, 12.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{CRIMSON}" opacity="0.44"/>'
            f'<path d="{mid_d}" fill="{FIRE_ORANGE}" opacity="0.72"/>'
            f'<path d="{sp_d}" fill="{GOLD_HOT}" opacity="0.88"/>'
        )
        if kin.phase == "return":
            beam_op = 0.62 * math.sin(math.pi * _clamp01(kin.phase_u * 0.9 + 0.05))
            mx = 0.5 * (catch_pt[0] + kin.x)
            my = 0.5 * (catch_pt[1] + kin.y) - 24.0 * res_k
            bd = f"M{catch_pt[0]:.1f} {catch_pt[1]:.1f} Q{mx:.1f} {my:.1f} {kin.x:.1f} {kin.y:.1f}"
            parts.append(
                f'<path d="{bd}" fill="none" stroke="{FIRE_ORANGE}" stroke-width="{6.0 * res_k:.1f}" '
                f'stroke-dasharray="{14 * res_k:.1f} {8 * res_k:.1f}" opacity="{beam_op * 0.65:.3f}"/>'
                f'<path d="{bd}" fill="none" stroke="{GOLD_HOT}" stroke-width="{2.2 * res_k:.1f}" '
                f'opacity="{beam_op * 0.90:.3f}"/>'
            )

    else:  # golden_plasma (Vel & default)
        outer_d = _tapered_persp_ribbon_poly(pts, scales, 38.0 * res_k)
        mid_d = _tapered_persp_ribbon_poly(pts, scales, 18.0 * res_k)
        sp_d = _tapered_persp_ribbon_poly(spiral_a, scales, 11.0 * res_k)
        parts.append(
            f'<path d="{outer_d}" fill="{s_col}" opacity="0.42"/>'
            f'<path d="{mid_d}" fill="{p_col}" opacity="0.74"/>'
            f'<path d="{sp_d}" fill="{g_col}" opacity="0.88"/>'
        )

    # Overlay hand-drawn warm-crayon energy ribbon filaments & ember flecks in 3D perspective
    p_rib_core = ELECTRIC_CORE if style == "lightning" else GOLD_HOT
    p_rib_prim = ELECTRIC_CYAN if style == "lightning" else p_col
    p_rib_sec = ELECTRIC_BLUE if style == "lightning" else s_col
    parts.append(
        _render_crayon_energy_ribbon(
            pts, max_w=28.0 * res_k, primary=p_rib_prim, secondary=p_rib_sec,
            core=p_rib_core, ink=INK, phase=kin.t, res_k=res_k, scales=scales,
        )
    )

    parts.append("</g>")
    return "".join(parts)


def _render_foreground_impact_fx(
    spec: ProjectileSpec,
    impact_u: float,
    impact_pt: Tuple[float, float],
    w: int,
    h: int,
    res_k: float,
    uid: str,
    seed: int = 29,
) -> str:
    """Render blazing camera-plane foreground impact starburst, concentric shockwave rings & shards."""
    if impact_u < 0.0 or impact_u > 1.0:
        return ""
    u = _clamp01(impact_u)
    fade = (1.0 - u) ** 1.08
    exp_u = 1.0 - (1.0 - u) ** 2.1
    cx, cy = impact_pt
    g_col = _harm(spec.glow_color, "fx")
    a_col = _harm(spec.accent_color, "fx")
    s_col = _harm(spec.secondary_color, "fx")

    parts: List[str] = [f'<g class="projectile-fg-impact-{spec.impact_style}" pointer-events="none">']

    # Strict starburst / ripple radius cap: never exceed min(w, h) * 0.42 or clip left/right borders!
    max_fx_r = min(float(w), float(h)) * 0.42
    edge_r = max(48.0, min(cx, float(w) - cx, cy, float(h) - cy) * 0.86)
    cap_r = min(max_fx_r, edge_r)
    fx_k = min(res_k, cap_r / 340.0)

    # 1. Core dramatic impact starburst via shots.impact_frame (capped cleanly inside portrait & landscape!)
    parts.append(
        shots.impact_frame(
            w=w, h=h, cx=cx, cy=cy, t=u,
            color=g_col, accent=a_col, ink=INK,
            scale=min(1.18 * res_k, cap_r / 275.0), flash=(u < 0.28), seed=seed,
        )
    )

    # 2. Concentric camera-plane impact burst ripples (scalloped outer + solid + dashed mid + hot inner)
    r1 = min(cap_r * 0.92, (78.0 + 285.0 * exp_u) * fx_k)
    r2 = min(cap_r * 0.68, (48.0 + 198.0 * (u ** 0.82)) * fx_k)
    r3 = min(cap_r * 0.45, (26.0 + 126.0 * (u ** 0.72)) * fx_k)
    r_wave = min(cap_r * 0.96, (96.0 + 320.0 * (u ** 0.70)) * fx_k)
    fg_ripple_d = _impact_ripple_wave_path(
        cx, cy, r_base=r_wave, lobes=12, amp=(10.0 + 7.5 * fade) * fx_k, rot_rad=u * 0.55 + (seed % 7) * 0.15
    )
    parts.append(
        f'<path d="{fg_ripple_d}" fill="none" stroke="{INK}" '
        f'stroke-width="{max(1.6, 5.5 * fade * fx_k):.1f}" stroke-opacity="{0.28 * fade:.3f}"/>'
        f'<path d="{fg_ripple_d}" fill="none" stroke="{a_col}" '
        f'stroke-width="{max(1.4, 3.6 * fade * fx_k):.1f}" stroke-dasharray="{24 * fx_k:.1f} {12 * fx_k:.1f}" '
        f'stroke-opacity="{0.66 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r1:.1f}" fill="none" stroke="{g_col}" '
        f'stroke-width="{max(2.0, 12.0 * (1.0 - 0.65 * u) * fx_k):.1f}" stroke-opacity="{0.86 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r2:.1f}" fill="none" stroke="{a_col}" '
        f'stroke-width="{max(1.6, 7.5 * (1.0 - 0.58 * u) * fx_k):.1f}" '
        f'stroke-dasharray="{34 * fx_k:.1f} {14 * fx_k:.1f}" stroke-opacity="{0.82 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r3:.1f}" fill="none" stroke="{s_col}" '
        f'stroke-width="{max(1.4, 5.0 * (1.0 - 0.50 * u) * fx_k):.1f}" stroke-opacity="{0.76 * fade:.3f}"/>'
    )

    # 3. Blazing foreground starburst polygon right behind the foreground weapon
    n_sp = 12
    star_out, star_in = [], []
    for i in range(n_sp * 2):
        ang = i * math.pi / n_sp - math.pi / 2.0
        raw_rad = ((215.0 if i % 4 == 0 else 132.0) * (0.68 + 0.48 * exp_u) if i % 2 == 0 else 44.0) * fx_k
        rad = min(cap_r * 0.94, raw_rad)
        star_out.append(f"{cx + math.cos(ang) * rad:.1f},{cy + math.sin(ang) * rad:.1f}")
        star_in.append(f"{cx + math.cos(ang) * rad * 0.55:.1f},{cy + math.sin(ang) * rad * 0.55:.1f}")
    parts.append(
        f'<polygon points="{" ".join(star_out)}" fill="{a_col}" fill-opacity="{0.52 * fade:.3f}" '
        f'stroke="{g_col}" stroke-width="{2.2 * res_k:.1f}" stroke-opacity="{0.70 * fade:.3f}"/>'
        f'<polygon points="{" ".join(star_in)}" fill="{g_col}" fill-opacity="{0.72 * fade:.3f}"/>'
    )

    # 4. Weapon-specific foreground camera-plane strike signature
    if spec.impact_style == "lightning_strike":
        sky_pt = (cx + 48.0 * res_k, -20.0)
        main_bolt = _jagged_lightning_path(sky_pt, (cx, cy), segs=12, amp=36.0 * res_k, seed=seed + 19)
        b_left = _jagged_lightning_path((cx, cy), (cx - 260.0 * res_k, cy + 120.0 * res_k), segs=7, amp=24.0 * res_k, seed=seed + 31)
        b_right = _jagged_lightning_path((cx, cy), (cx + 270.0 * res_k, cy - 95.0 * res_k), segs=7, amp=24.0 * res_k, seed=seed + 43)
        parts.append(
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_BLUE}" stroke-width="{26.0 * res_k * fade:.1f}" opacity="{0.50 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{13.0 * res_k * fade:.1f}" opacity="{0.86 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{main_bolt}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{5.6 * res_k * fade:.1f}" opacity="{0.98 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{b_left}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{6.5 * res_k * fade:.1f}" opacity="{0.82 * fade:.3f}"/>'
            f'<path d="{b_left}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{2.6 * res_k * fade:.1f}" opacity="{0.95 * fade:.3f}"/>'
            f'<path d="{b_right}" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="{6.0 * res_k * fade:.1f}" opacity="{0.80 * fade:.3f}"/>'
            f'<path d="{b_right}" fill="none" stroke="{ELECTRIC_CORE}" stroke-width="{2.4 * res_k * fade:.1f}" opacity="{0.94 * fade:.3f}"/>'
        )
    elif spec.impact_style == "orbit_slash":
        rx = (165.0 + 78.0 * exp_u) * res_k
        ry = (76.0 + 36.0 * exp_u) * res_k
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-16 {cx:.1f} {cy:.1f})" fill="none" stroke="{FIRE_ORANGE}" '
            f'stroke-width="{16.0 * res_k * fade:.1f}" stroke-opacity="{0.68 * fade:.3f}"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-16 {cx:.1f} {cy:.1f})" fill="none" stroke="{GOLD_HOT}" '
            f'stroke-width="{5.5 * res_k * fade:.1f}" stroke-opacity="{0.95 * fade:.3f}"/>'
        )
    elif spec.impact_style == "heavy_cleave":
        r_sl = (165.0 + 68.0 * exp_u) * res_k
        d_sl = (
            f"M{cx - r_sl * 0.78:.1f} {cy - r_sl * 0.66:.1f} "
            f"Q{cx + r_sl * 0.35:.1f} {cy - r_sl * 0.14:.1f} {cx + r_sl * 0.80:.1f} {cy + r_sl * 0.64:.1f} "
            f"Q{cx + r_sl * 0.10:.1f} {cy + r_sl * 0.08:.1f} {cx - r_sl * 0.78:.1f} {cy - r_sl * 0.66:.1f} Z"
        )
        parts.append(
            f'<path d="{d_sl}" fill="#fffdf6" fill-opacity="{0.90 * fade:.3f}" '
            f'stroke="{STEEL_MID}" stroke-width="{3.6 * res_k:.1f}" stroke-opacity="{0.76 * fade:.3f}"/>'
        )

    # 5. 16 radial foreground impact shards bursting outward (capped inside min(w,h)*0.42 & margins)
    for i in range(16):
        ang = i * (2.0 * math.pi / 16.0) + 0.14 * (i % 3)
        dist0 = min(cap_r * 0.72, (62.0 + 135.0 * exp_u) * fx_k)
        dist1 = min(cap_r * 0.96, dist0 + (48.0 + 36.0 * (i % 2)) * (1.0 - 0.38 * u) * fx_k)
        x0, y0 = cx + math.cos(ang) * dist0, cy + math.sin(ang) * dist0
        x1, y1 = cx + math.cos(ang) * dist1, cy + math.sin(ang) * dist1
        scol = g_col if i % 2 == 0 else a_col
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{scol}" stroke-width="{max(2.0, 5.5 * (1.0 - 0.50 * u) * res_k):.1f}" '
            f'stroke-linecap="round" opacity="{0.90 * fade:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_front_perspective_frame(
    spec: ProjectileSpec,
    u: float,
    attacker: Optional[Dict[str, Any]],
    *,
    view: str,
    W: int,
    H: int,
    ground: float,
    sc: float,
    bg: Optional[str],
    palette: Optional[str],
    fd: int,
    attacker_x: Optional[float],
    camera_shake: bool,
    boil: int,
    return_meta: bool,
    canon_thrower: Any = None,
    transparent_bg: bool = False,
    layer_only: bool = False,
    projectile_only: bool = False,
) -> Any:
    """Render a complete SVG frame for Front-View or 3/4-View 3D Perspective Throw & Return POV."""
    res_k = H / 720.0
    # Portrait-safe scale so full-body hero fits cleanly on vertical 1080x1920 Shorts without clipping!
    fig_k = min(res_k, W / 640.0) if H > W * 1.15 else res_k
    eff_sc = float(sc) * 0.90 * fig_k
    gy = H * float(ground)
    uid = _uid("fpv")

    atk_spec = dict(spec.default_attacker)
    if attacker:
        atk_spec.update(attacker)

    pose_now = _front_attacker_pose(spec, u, view=view, facing=fd)
    throw_sd = pose_now["throw_sd"]
    if attacker_x is not None:
        ax = float(attacker_x)
    elif view == "three_quarter":
        ax = W * (0.41 if fd >= 0 else 0.59)
    else:
        # Counter-offset hero slightly opposite the throwing-hand side so the front-view
        # projectile lane stays cleanly clear of Vishnu's face and torso
        ax = W * (0.40 if throw_sd > 0 else 0.60)
    if canon_thrower is not None:
        res_atk = _render_canon_thrower_front(
            canon_thrower, spec, pose_now, ax, gy, eff_sc, res_k,
            uid=f"{uid}_atk", attacker_overrides=attacker,
        )
    else:
        res_atk = _render_front_attacker(
            pose_now, spec, ax, gy, eff_sc, atk_spec, res_k, uid=f"{uid}_atk",
        )

    # Exact hand anchor helper at any timeline timestamp
    def _anchor_hand_at(t_ref: float, is_catch: bool = False) -> Tuple[float, float]:
        p_ref = _front_attacker_pose(spec, t_ref, view=view, facing=fd)
        h_pt, _ = _compute_front_hand_anchor(
            p_ref, spec, ax, gy, eff_sc, atk_spec, res_k, is_catch=is_catch,
        )
        return h_pt

    hand_now = res_atk["anchors"]["hand"]
    release_pt = _anchor_hand_at(0.18, is_catch=False)
    catch_pt = _anchor_hand_at(0.86, is_catch=True)

    # Foreground camera-plane impact center (offset laterally along throwing-hand side
    # in front view so the projectile never obliterates the deity's face/torso!)
    if view == "three_quarter":
        impact_pt = (W * (0.64 if fd >= 0 else 0.36), H * 0.52)
    else:
        impact_x = _clamp(W * (0.69 if throw_sd > 0 else 0.31), W * 0.25, W * 0.75)
        impact_pt = (impact_x, H * 0.55)

    kin = compute_front_perspective_trajectory(
        spec, u,
        hand_pt=hand_now,
        release_pt=release_pt,
        impact_pt=impact_pt,
        catch_pt=catch_pt,
        hold_deg=pose_now["hold_deg"],
        throw_sd=throw_sd,
        w=W, h=H,
    )

    # 1. Atmospheric backdrop (with storm flash on Vajra foreground impact!)
    flash_amt = 0.0
    if spec.impact_style == "lightning_strike" and 0.46 <= u <= 0.59:
        flash_amt = 0.88 * math.sin(math.pi * _clamp01((u - 0.46) / 0.13))
    if transparent_bg or layer_only or projectile_only:
        bg_svg = ""
    else:
        bg_svg = bg if bg is not None else _select_backdrop(
            palette or spec.default_backdrop, W, H, gy, flash_amt=flash_amt,
        )

    # 2. Dramatic RADIAL speed lines rushing outward from hero/release vanish point during outbound & impact!
    speed_svg = ""
    if (not (transparent_bg or layer_only or projectile_only)) and 0.18 <= u <= 0.56:
        if u <= 0.46:
            sp_int = 0.72 * math.sin(math.pi * _clamp01((u - 0.18) / 0.28) * 0.85 + 0.15)
        else:
            sp_int = 0.78 * (1.0 - _clamp01((u - 0.46) / 0.10))
        if sp_int > 0.05:
            speed_svg = shots.speed_lines(
                w=W, h=H, mode="radial", intensity=sp_int, t=u,
                cx=release_pt[0], cy=release_pt[1],
                color=_harm(spec.glow_color, "fx"), ink=INK,
                direction=throw_sd, seed=41,
            )

    # 3. Warm golden/divine light cast onto front/3-4 hero's face & raised hand during windup & catch!
    cast_light_svg = ""
    if kin.phase in ("windup", "catch"):
        lit_int = (0.70 if kin.phase == "windup" else 0.76 * (1.0 - 0.28 * kin.phase_u))
        if spec.name == "chakra":
            cast_light_svg = wc.cast_golden_light(
                kin.x, kin.y,
                face_pt=res_atk["anchors"]["head"],
                hand_pt=hand_now,
                intensity=lit_int,
                radius=240.0 * res_k,
                uid=f"{uid}_lit",
            )
        else:
            g_col = _harm(spec.glow_color, "fx")
            a_col = _harm(spec.accent_color, "fx")
            r_lit = 175.0 * res_k
            cast_light_svg = (
                f'<g class="projectile-front-cast-light" pointer-events="none">'
                f"<defs>"
                f'<radialGradient id="{uid}_flit" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="{g_col}" stop-opacity="{0.52 * lit_int:.3f}"/>'
                f'<stop offset="55%" stop-color="{a_col}" stop-opacity="{0.24 * lit_int:.3f}"/>'
                f'<stop offset="100%" stop-color="{a_col}" stop-opacity="0"/>'
                f"</radialGradient>"
                f"</defs>"
                f'<circle cx="{kin.x:.1f}" cy="{kin.y:.1f}" r="{r_lit:.1f}" fill="url(#{uid}_flit)"/>'
                f"</g>"
            )

    # 4. Perspective trail, foreground impact FX, weapon body (capped by min(W, H) * 0.42 & borders!), catch starburst
    fx_res_k = min(res_k, (min(float(W), float(H)) * 0.42) / 240.0)
    max_chakra_r = min(
        min(float(W), float(H)) * 0.42 * 0.44,
        max(32.0, min(kin.x, float(W) - kin.x) * 0.50),
    )
    trail_svg = _render_perspective_trail(spec, kin, fx_res_k, catch_pt, uid=f"{uid}_ptr")
    impact_svg = _render_foreground_impact_fx(spec, kin.impact_u, impact_pt, W, H, res_k, uid=f"{uid}_fimp")
    proj_svg = _render_weapon_body(
        spec, kin, sc=eff_sc, res_k=fx_res_k, uid=f"{uid}_wp", max_radius=max_chakra_r,
    )
    catch_svg = _render_catch_fx(spec, kin.catch_u, (kin.x, kin.y), fx_res_k, uid=f"{uid}_cat")

    if projectile_only:
        inner = trail_svg + impact_svg + catch_svg + proj_svg
    else:
        inner = (
            bg_svg
            + speed_svg
            + res_atk["back_fx"]
            + res_atk["fig_svg"]
            + cast_light_svg
            + trail_svg
            + impact_svg
            + catch_svg
            + proj_svg
        )

    # 5. Strong camera-plane screen shake during foreground impact (0.46-0.59)!
    shake = 0.0
    if camera_shake and not (transparent_bg or layer_only or projectile_only) and 0.46 <= u <= 0.59:
        su = _clamp01((u - 0.46) / 0.13)
        shake = 22.0 * res_k * (1.0 - su)
    if shake > 0.25:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.05, shake=shake, t=u * 16.0)

    svg_out = _finalize_projectile_output(inner, W, H, uid, boil=boil, layer_only=layer_only, transparent_bg=transparent_bg)
    if not return_meta:
        return svg_out

    meta = dict(
        weapon=spec.name,
        view=view,
        mode="front_perspective_pov" if view == "front" else "three_quarter_perspective_pov",
        phase=kin.phase,
        phase_u=kin.phase_u,
        t=u,
        persp_scale=round(kin.persp_scale, 3),
        projectile_xy=(round(kin.x, 1), round(kin.y, 1)),
        release_pt=(round(release_pt[0], 1), round(release_pt[1], 1)),
        impact_pt=(round(impact_pt[0], 1), round(impact_pt[1], 1)),
        catch_pt=(round(catch_pt[0], 1), round(catch_pt[1], 1)),
        attacker_anchors=res_atk["anchors"],
        camera_shake=round(shake, 2),
    )
    return svg_out, meta

def throw_and_return_frame(
    weapon: Any,
    t: float,
    attacker: Optional[Dict[str, Any]] = None,
    target: Optional[Dict[str, Any]] = None,
    *,
    targets: Optional[Sequence[Any]] = None,
    canon_thrower: Any = None,
    canon_target: Any = None,
    canon_targets: Optional[Sequence[Any]] = None,
    transparent_bg: bool = False,
    layer_only: bool = False,
    projectile_only: bool = False,
    view: str = "side",
    w: int = 1280,
    h: int = 720,
    ground: float = 0.88,
    sc: float = 0.35,
    bg: Optional[str] = None,
    palette: Optional[str] = None,
    facing: int = 1,
    attacker_x: Optional[float] = None,
    target_x: Optional[float] = None,
    camera_shake: bool = True,
    boil: int = 0,
    return_meta: bool = False,
) -> Any:
    """Render a complete SVG frame of the 5-phase **Throw -> Attack -> Return -> Catch**
    (or **Multi-Target Ricochet Chain** when `targets` has 2+ entries) engine.

    Parameters
    ----------
    weapon : str or ProjectileSpec
        Weapon key from `WEAPONS` (`"chakra"`, `"vajra"`, `"parashu"`, `"trishula"`, `"vel"`)
        or a custom `ProjectileSpec`.
    t : float
        Normalized timeline in `[0.0, 1.0]`.
    attacker, target : dict, optional
        Optional `crayon_human.Figure` style dicts overriding the weapon's iconic default cast.
    targets : sequence of dict, optional
        When provided with 2 or 3+ target specs/descriptors, runs the full multi-target
        ricochet chain (Windup -> Target 1 -> Impact 1 -> Ricochet Bank -> Target 2 -> ...
        -> Boomerang Return Arc -> Catch Starburst) with staggered depth staging and
        individual knockback recoil per target! When `None`, runs the exact 100% backward-compatible
        single-target 5-phase engine.
    w, h : int
        Output frame dimensions (default 1280x720).
    return_meta : bool
        If True, returns `(svg_str, meta_dict)` with phase, kinematics, and anchor coordinates.
    """
    spec = get_weapon_spec(weapon)
    try:
        fw = float(w)
        W = max(160, int(round(fw))) if (math.isfinite(fw) and fw > 0) else 1280
    except (TypeError, ValueError):
        W = 1280
    try:
        fh = float(h)
        H = max(160, int(round(fh))) if (math.isfinite(fh) and fh > 0) else 720
    except (TypeError, ValueError):
        H = 720
    try:
        fsc = float(sc)
        sc = _clamp(fsc, 0.05, 4.0) if (math.isfinite(fsc) and fsc > 0.0) else 0.35
    except (TypeError, ValueError):
        sc = 0.35
    try:
        fg = float(ground)
        ground = _clamp(fg, 0.2, 0.98) if math.isfinite(fg) else 0.88
    except (TypeError, ValueError):
        ground = 0.88
    if attacker_x is not None:
        try:
            fax = float(attacker_x)
            attacker_x = min(float(W), fax) if (math.isfinite(fax) and fax >= 0.0) else None
        except (TypeError, ValueError):
            attacker_x = None
    if target_x is not None:
        try:
            ftx = float(target_x)
            target_x = min(float(W), ftx) if (math.isfinite(ftx) and ftx >= 0.0) else None
        except (TypeError, ValueError):
            target_x = None
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    view_norm = _normalize_view(view)

    # Dispatch Front-View & 3/4-View 3D Perspective POV engine when requested
    if view_norm in ("front", "three_quarter"):
        return _render_front_perspective_frame(
            spec, u, attacker,
            view=view_norm, W=W, H=H, ground=ground, sc=sc, bg=bg, palette=palette,
            fd=fd, attacker_x=attacker_x, camera_shake=camera_shake,
            boil=boil, return_meta=return_meta,
            canon_thrower=canon_thrower,
            transparent_bg=transparent_bg,
            layer_only=layer_only,
            projectile_only=projectile_only,
        )

    # Dispatch multi-target ricochet chain when `targets` or `canon_targets` has 2+ entries
    if targets is None and canon_targets is not None and len(list(canon_targets)) >= 2:
        targets = [{"canon_target": ct} for ct in canon_targets]
    if targets is not None:
        t_seq = list(targets)
        if len(t_seq) >= 2:
            return _render_multi_target_ricochet_frame(
                spec, u, attacker, t_seq,
                W=W, H=H, ground=ground, sc=sc, bg=bg, palette=palette,
                fd=fd, attacker_x=attacker_x, camera_shake=camera_shake,
                boil=boil, return_meta=return_meta,
                canon_thrower=canon_thrower,
                canon_target=canon_target,
                canon_targets=canon_targets,
                transparent_bg=transparent_bg,
                layer_only=layer_only,
                projectile_only=projectile_only,
            )
        elif len(t_seq) == 1 and target is None and isinstance(t_seq[0], dict):
            target = {k: v for k, v in t_seq[0].items() if k not in _LAYOUT_KEYS}
            if target_x is None and t_seq[0].get("x") is not None:
                target_x = float(t_seq[0]["x"])

    # ---- Single-target 5-phase path (with clean overhead foreshortening for high_angle_40 / birdseye_60) ----
    is_overhead = view_norm in ("high_angle_40", "birdseye_60")
    is_birds = view_norm == "birdseye_60"
    pitch_sy = 0.72 if is_birds else (0.85 if is_overhead else 1.0)
    res_k = H / 720.0
    eff_sc = float(sc) * res_k * (0.82 if is_birds else (0.90 if is_overhead else 1.0))
    gy = H * (0.74 if is_birds else (0.81 if is_overhead else float(ground)))
    uid = _uid("trf")

    atk_spec = dict(spec.default_attacker)
    if attacker:
        atk_spec.update(attacker)
    tgt_spec = dict(spec.default_target)
    if target:
        tgt_spec.update(target)

    default_ax_frac = 0.24 if canon_thrower is not None else 0.22
    ax = float(attacker_x) if attacker_x is not None else W * (default_ax_frac if fd > 0 else (1.0 - default_ax_frac))
    tx = float(target_x) if target_x is not None else W * (0.75 if fd > 0 else 0.25)

    st_atk = _attacker_pose(spec, u, facing=fd)
    st_tgt = _target_pose(u, facing=-fd)

    if canon_thrower is not None:
        res_atk = _render_canon_thrower_side(
            canon_thrower, spec, st_atk, u, ax, gy, eff_sc, fd,
            uid=f"{uid}_atk", W=W, H=H, release_t=0.18, catch_t=0.86,
            attacker_overrides=attacker,
        )
    else:
        res_atk = cm.render_fighter(
            st_atk, ax, gy, sc=eff_sc, fighter_spec=atk_spec,
            uid=f"{uid}_atk", w=W, h=H, include_speed_lines=False,
        )

    res_tgt = cm.render_fighter(
        st_tgt, tx, gy, sc=eff_sc, fighter_spec=tgt_spec,
        uid=f"{uid}_tgt", w=W, h=H, include_speed_lines=False,
        canon_actor=canon_target,
    )

    atk_dx_mul = float(res_atk.get("dx_mul", 1.0)) if canon_thrower is not None else 1.0
    def _anchor_hand_at(t_ref: float) -> Tuple[float, float]:
        st_r = _attacker_pose(spec, t_ref, facing=fd)
        eff_px = ax + st_r["dx"] * eff_sc * atk_dx_mul
        eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + st_r["dy"] * eff_sc
        t_deg = st_r["tilt"] * (0.65 if canon_thrower is not None else 1.0)
        l_deg = st_r["lean"] * (0.55 if canon_thrower is not None else 1.0)
        sx_r = (1.0 + (st_r["squash_x"] - 1.0) * 0.45) if canon_thrower is not None else st_r["squash_x"]
        sy_r = (1.0 + (st_r["squash_y"] - 1.0) * 0.45) if canon_thrower is not None else st_r["squash_y"]
        pt = cm.design_to_screen(
            st_r["hand_near_design"], eff_px, eff_py, eff_sc, gy,
            tilt_deg=t_deg, lean_deg=l_deg,
            sx=sx_r, sy=sy_r, upper_body=True,
        )
        if spec.catch_style == "fingertip" and t_ref >= 0.80:
            return (pt[0] + fd * 10.0 * res_k, pt[1] - 34.0 * res_k)
        return pt

    def _anchor_target_chest_at(t_ref: float) -> Tuple[float, float]:
        st_r = _target_pose(t_ref, facing=-fd)
        eff_px = tx + st_r["dx"] * eff_sc
        eff_py = gy - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * eff_sc + st_r["dy"] * eff_sc
        return cm.design_to_screen(
            (cm.DESIGN_HEAD_X + (-fd) * 26.0, 1055.0), eff_px, eff_py, eff_sc, gy,
            tilt_deg=st_r["tilt"], lean_deg=st_r["lean"],
            sx=st_r["squash_x"], sy=st_r["squash_y"], upper_body=True,
        )

    def _oh_pt(pt: Tuple[float, float]) -> Tuple[float, float]:
        if not is_overhead:
            return pt
        return (pt[0], gy + (pt[1] - gy) * pitch_sy)

    hand_now = _oh_pt(res_atk["anchors"]["hand_near"])
    release_pt = _oh_pt(_anchor_hand_at(0.19))
    strike_pt = _oh_pt(_anchor_target_chest_at(0.45))
    catch_pt = _oh_pt(_anchor_hand_at(0.86))

    kin = compute_projectile_trajectory(
        spec, u,
        hand_pt=hand_now,
        release_pt=release_pt,
        strike_pt=strike_pt,
        catch_pt=catch_pt,
        hold_deg=st_atk["hold_deg"],
        facing=fd, w=W, h=H,
    )

    flash_amt = 0.0
    if spec.impact_style == "lightning_strike" and 0.44 <= u <= 0.56:
        flash_amt = 0.82 * math.sin(math.pi * _clamp01((u - 0.44) / 0.12))
    if transparent_bg or layer_only or projectile_only:
        bg_svg = ""
    else:
        bg_svg = bg if bg is not None else _select_backdrop(
            palette or spec.default_backdrop, W, H, gy, flash_amt=flash_amt,
        )

    speed_svg = ""
    if (not (transparent_bg or layer_only or projectile_only)) and 0.18 <= u <= 0.46:
        sp_int = 0.58 * math.sin(math.pi * _clamp01((u - 0.18) / 0.28))
        if sp_int > 0.04:
            speed_svg = shots.speed_lines(
                w=W, h=H, mode="horizontal", intensity=sp_int, t=u,
                cx=kin.x, cy=kin.y, color=_harm(spec.glow_color, "fx"), ink=INK,
                direction=fd, seed=31,
            )

    cast_light_svg = ""
    if spec.name == "chakra" and (kin.phase in ("windup", "catch")):
        lit_int = 0.65 if kin.phase == "windup" else 0.72 * (1.0 - 0.3 * kin.phase_u)
        cast_light_svg = wc.cast_golden_light(
            kin.x, kin.y,
            face_pt=res_atk["anchors"]["head"],
            hand_pt=hand_now,
            intensity=lit_int,
            radius=220.0 * res_k,
            uid=f"{uid}_lit",
        )

    trail_svg = _render_trail(spec, kin, res_k, catch_pt, uid=f"{uid}_tr")
    proj_svg = _render_weapon_body(spec, kin, sc=eff_sc, res_k=res_k, uid=f"{uid}_wp")
    impact_svg = _render_impact_fx(spec, kin.impact_u, strike_pt, W, H, res_k, uid=f"{uid}_imp")
    catch_svg = _render_catch_fx(spec, kin.catch_u, (kin.x, kin.y), res_k, uid=f"{uid}_cat")

    overhead_ground_svg = ""
    atk_fig_svg = res_atk["fig_svg"]
    tgt_fig_svg = res_tgt["fig_svg"]
    if is_overhead:
        # Foreshorten fighters cleanly around their ground contact points & add overhead arena depth cues
        atk_fig_svg = (
            f'<g class="overhead-foreshorten-atk" '
            f'transform="translate({ax:.1f} {gy:.1f}) scale(1 {pitch_sy:.3f}) translate({-ax:.1f} {-gy:.1f})">'
            f'{atk_fig_svg}</g>'
        )
        tgt_fig_svg = (
            f'<g class="overhead-foreshorten-tgt" '
            f'transform="translate({tx:.1f} {gy:.1f}) scale(1 {pitch_sy:.3f}) translate({-tx:.1f} {-gy:.1f})">'
            f'{tgt_fig_svg}</g>'
        )
        arena_cx = (ax + tx) * 0.5
        arena_rx = max(W * 0.34, abs(tx - ax) * 0.64)
        arena_ry = arena_rx * (0.28 if is_birds else 0.19)
        proj_sh_y = gy + (18.0 if is_birds else 10.0) * res_k
        proj_sh_rx = (34.0 if not kin.is_held else 20.0) * res_k
        proj_sh_ry = proj_sh_rx * (0.34 if is_birds else 0.24)
        overhead_ground_svg = (
            f'<g class="projectile-overhead-plane" pointer-events="none">'
            f'<ellipse cx="{arena_cx:.1f}" cy="{gy + 8.0 * res_k:.1f}" '
            f'rx="{arena_rx:.1f}" ry="{arena_ry:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{1.8 * res_k:.1f}" '
            f'stroke-dasharray="{18.0 * res_k:.1f} {12.0 * res_k:.1f}" opacity="0.24"/>'
            f'<ellipse cx="{arena_cx:.1f}" cy="{gy + 8.0 * res_k:.1f}" '
            f'rx="{arena_rx * 0.62:.1f}" ry="{arena_ry * 0.62:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{1.3 * res_k:.1f}" '
            f'stroke-dasharray="{10.0 * res_k:.1f} {10.0 * res_k:.1f}" opacity="0.18"/>'
            f'<ellipse cx="{kin.x:.1f}" cy="{proj_sh_y:.1f}" '
            f'rx="{proj_sh_rx:.1f}" ry="{proj_sh_ry:.1f}" '
            f'fill="{INK}" opacity="{0.24 if not kin.is_held else 0.12:.2f}"/>'
            f'</g>'
        )

    tgt_layer = tgt_fig_svg + res_tgt["front_fx"]
    if kin.orbit_front:
        weapon_and_tgt = tgt_layer + impact_svg + trail_svg + proj_svg
    else:
        weapon_and_tgt = trail_svg + proj_svg + tgt_layer + impact_svg

    if projectile_only:
        inner = impact_svg + trail_svg + proj_svg + catch_svg
    else:
        inner = (
            bg_svg
            + overhead_ground_svg
            + speed_svg
            + res_atk["back_fx"] + res_tgt["back_fx"]
            + atk_fig_svg + res_atk["front_fx"]
            + cast_light_svg
            + weapon_and_tgt
            + catch_svg
        )

    shake = 0.0
    if camera_shake and not (transparent_bg or layer_only or projectile_only) and 0.44 <= u <= 0.59:
        su = _clamp01((u - 0.44) / 0.15)
        shake = 16.0 * res_k * (1.0 - su)
    if shake > 0.25:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=u * 14.0)

    svg_out = _finalize_projectile_output(inner, W, H, uid, boil=boil, layer_only=layer_only, transparent_bg=transparent_bg)
    if not return_meta:
        return svg_out

    meta = dict(
        weapon=spec.name,
        view=view_norm,
        phase=kin.phase,
        phase_u=kin.phase_u,
        t=u,
        projectile_xy=(round(kin.x, 1), round(kin.y, 1)),
        release_pt=(round(release_pt[0], 1), round(release_pt[1], 1)),
        strike_pt=(round(strike_pt[0], 1), round(strike_pt[1], 1)),
        catch_pt=(round(catch_pt[0], 1), round(catch_pt[1], 1)),
        attacker_anchors=res_atk["anchors"],
        target_anchors=res_tgt["anchors"],
        camera_shake=round(shake, 2),
        weapon_in_hand=bool(res_atk.get("weapon_in_hand", kin.is_held)),
        throwing_arm_index=res_atk.get("throwing_arm_index", -1),
        stripped_weapon_prop=res_atk.get("stripped_weapon_prop"),
        throwing_hand_pose=res_atk.get("throwing_hand_pose", "open" if not kin.is_held else "fist"),
        canon_thrower=res_atk.get("canon_name") if canon_thrower is not None else None,
        canon_target=(resolve_canon_actor(canon_target)[0] if canon_target is not None else None),
    )
    return svg_out, meta


def ricochet_chain_frame(
    weapon: Any,
    t: float,
    n_targets: int = 3,
    *,
    targets: Optional[Sequence[Any]] = None,
    attacker: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Any:
    """Clean convenience wrapper for rendering a multi-target ricochet chain & boomerang return frame.

    Automatically provisions `n_targets` (2 or 3+) distinct mythology Asura targets when `targets`
    is omitted, and forwards all rendering options (`w`, `h`, `ground`, `sc`, `bg`, `palette`,
    `facing`, `camera_shake`, `boil`, `return_meta`) to `throw_and_return_frame`.
    """
    if targets is None:
        try:
            _nt_f = float(n_targets)
            n = max(2, int(_nt_f)) if math.isfinite(_nt_f) else 3
        except (TypeError, ValueError, OverflowError):
            n = 3
        resolved_targets = [dict(RICOCHET_TARGET_SPECS[i % len(RICOCHET_TARGET_SPECS)]) for i in range(n)]
    else:
        resolved_targets = list(targets)
    return throw_and_return_frame(
        weapon, t, attacker=attacker, targets=resolved_targets, **kwargs,
    )


# Clean public aliases for all throw/flight entrypoints
throw_frame = throw_and_return_frame
projectile_frame = throw_and_return_frame
ricochet_frame = ricochet_chain_frame


# =====================================================================
# 6B. TWO-SIDED ASTRA BEAM CLASH SCENE HELPER (Kit v17.0.0 -> v46.0.0)
# =====================================================================

_BEAM_CLASH_STYLES: Dict[str, Tuple[str, str, str]] = {
    "gold_brahmastra": ("#f5c528", "#e87a24", "#fffbe0"),
    "crimson_asura": ("#c83b2b", "#8e2a22", "#ffd6a8"),
    "blue_varunastra": ("#6a9ed6", "#2e3a6a", "#c8dcff"),
    "flame_agneya": ("#e87a24", "#c83b2b", "#fff4c2"),
    "violet_narayanastra": ("#b88cc8", "#5d4466", "#fff4ca"),
}


def _beam_clash_combat_pose(
    facing: int,
    pressure: float,
    phase: float,
    *,
    is_multi_head: bool = False,
) -> Dict[str, Any]:
    """Compute dynamic ``bias``-driven combat bracing pose, cloth/hair blowback & forward casting arms."""
    fd = 1 if int(facing) >= 0 else -1
    pr = _clamp01(float(pressure))
    flutter_a = math.sin(float(phase) * math.tau * 3.0 + (0.0 if fd > 0 else 1.3))
    flutter_b = math.cos(float(phase) * math.tau * 4.0 + (0.4 if fd > 0 else 2.1))

    # Planted athletic bracing stance: lead leg bent forward, rear leg dug wide behind
    lead_key = "R" if fd > 0 else "L"
    rear_key = "L" if fd > 0 else "R"
    legs = {
        lead_key: {
            "thigh": 26.0 + 9.0 * pr,
            "shin": 4.0 - 5.0 * pr,
            "foot": 2.0,
        },
        rear_key: {
            "thigh": -(22.0 + 10.0 * pr),
            "shin": -(28.0 + 9.0 * pr),
            "foot": -6.0,
        },
    }

    # Both arms raised & thrust forward toward the clash point at shoulder/chest height
    # In _arms_side: u_ang = (a.sd * a.upper) * fd, raw_f = (a.sd * a.fore) * fd.
    # For far arm (a.sd * fd == +1): positive upper/fore -> forward.
    # For near arm (a.sd * fd == -1): negative upper/fore -> forward.
    u_far = 52.0 + 8.0 * (1.0 - pr) + 2.4 * flutter_a
    f_far = 86.0 + 5.0 * (1.0 - pr) + 1.8 * flutter_b
    u_near = 38.0 + 8.0 * (1.0 - pr) - 2.0 * flutter_a
    f_near = 80.0 + 6.0 * (1.0 - pr) + 1.5 * flutter_b

    far_side = "R" if fd > 0 else "L"
    near_side = "L" if fd > 0 else "R"
    arms = [
        ch.Arm(side=far_side, upper=u_far, fore=f_far, hand="open", back=True),
        ch.Arm(side=near_side, upper=-u_near, fore=-f_near, hand="open", back=False),
    ]

    # Dynamic bracing lean driven by bias pressure:
    # Pushing forward (low pr) -> lean forward into the beam (+fd).
    # Pushed back (high pr) -> lean back against recoil (-fd) while digging heels in!
    lean_raw = fd * (7.5 - 14.5 * pr) + 1.4 * flutter_a
    # For MultiHead (e.g. Ravana), keep Figure.tilt gentle and apply cohesive whole-body lean around feet
    fig_tilt = lean_raw * (0.35 if is_multi_head else 1.0)
    whole_lean = lean_raw * (0.65 if is_multi_head else 0.0)

    # Strong outward energy wind blowing cloth, hair & jewelry AWAY from the central clash core
    wind_dir = -float(fd)
    cloth_sway = wind_dir * (9.5 + 7.0 * pr + 2.4 * flutter_a)
    hair_sway = wind_dir * (15.0 + 12.0 * pr + 4.2 * flutter_b)
    pallu_sway = wind_dir * (16.0 + 11.0 * pr + 3.6 * flutter_a)
    jewel_sway = wind_dir * (9.0 + 7.0 * pr + 2.6 * flutter_b)

    return {
        "legs": legs,
        "arms": arms,
        "tilt": fig_tilt,
        "whole_lean": whole_lean,
        "head_tilt": -fd * (2.5 + 4.5 * pr),
        "cloth_sway": cloth_sway,
        "hair_sway": hair_sway,
        "pallu_sway": pallu_sway,
        "jewel_sway": jewel_sway,
        "mouth_open": 0.56 + 0.34 * pr,
        "brow_dy": 4.2,
    }


def _resolve_beam_clash_actor(
    canon: Any,
    *,
    facing: int,
    uid: str,
    pose_kw: Optional[Dict[str, Any]] = None,
) -> Tuple[Any, bool]:
    """Resolve a canon warrior via ``kit_registry.get_character`` with clean ``crayon_human.Figure`` fallback.

    Applies dynamic combat bracing ``pose_kw`` (``arms``, ``legs``, ``tilt``, ``cloth_sway``,
    ``hair_sway``, ``pallu_sway``, ``jewel_sway``, ``head_tilt``, ``mouth_open``, ``brow_dy``)
    when supported by the character builder.

    Returns ``(actor_obj, needs_flip)`` where ``actor_obj`` is a ``Figure`` or ``MultiHead`` (or
    compatible object exposing ``.place(...)`` and ``.svg()``).
    """
    import inspect

    if hasattr(canon, "place") and hasattr(canon, "svg"):
        return canon, False

    fd = 1 if int(facing) >= 0 else -1
    pkw = dict(pose_kw or {})
    pkw.pop("whole_lean", None)
    builder: Optional[Callable[..., Any]] = None

    if callable(canon):
        builder = canon
    elif isinstance(canon, str) and canon.strip():
        try:
            import kit_registry as _kr
            builder = _kr.get_character(canon.strip())
        except Exception:
            builder = None

    if builder is not None:
        try:
            sig = inspect.signature(builder)
            params = sig.parameters
            accepts_var_kw = any(
                p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
            )
            base_kw: Dict[str, Any] = {}
            if "uid" in params or accepts_var_kw:
                base_kw["uid"] = uid
            if "em" in params:
                base_kw["em"] = "angry"
            elif "expression" in params:
                base_kw["expression"] = "angry"
            if "view" in params or accepts_var_kw:
                base_kw["view"] = "side"
            used_facing = False
            if "facing" in params or accepts_var_kw:
                base_kw["facing"] = fd
                used_facing = True

            full_kw = dict(base_kw)
            for k, v in pkw.items():
                if k in params or accepts_var_kw:
                    full_kw[k] = v

            actor = None
            try:
                actor = builder(**full_kw)
            except Exception:
                actor = builder(**base_kw)
            if actor is not None and hasattr(actor, "place") and hasattr(actor, "svg"):
                return actor, (not used_facing and fd < 0)
        except Exception:
            pass

    # Clean fallback to crayon_human.Figure (100% warm-crayon palette + combat bracing)
    fb_extra = {
        k: pkw[k]
        for k in ("arms", "legs", "tilt", "head_tilt", "cloth_sway", "hair_sway",
                  "pallu_sway", "jewel_sway", "mouth_open", "brow_dy")
        if k in pkw
    }
    if fd >= 0:
        fallback_fig = Figure(
            uid=uid,
            gender="male",
            skin="blue",
            hair="long",
            hair_color="black",
            lower="dhoti",
            lower_color="#f0c846",
            upper="bare",
            headwear="kirita",
            jewelry=("earrings", "armlets", "bangles", "anklets"),
            muscle=0.68,
            trim="#e0b44a",
            expression="angry",
            view="side",
            facing=1,
            **fb_extra,
        )
    else:
        fallback_fig = Figure(
            uid=uid,
            gender="male",
            skin="brown",
            hair="long",
            hair_color="black",
            beard="short",
            lower="dhoti",
            lower_color="#7b2232",
            upper="bare",
            headwear="kirita",
            jewelry=("earrings", "armlets", "bangles", "anklets"),
            muscle=0.84,
            trim="#d8a84a",
            expression="angry",
            view="side",
            facing=-1,
            **fb_extra,
        )
    return fallback_fig, False


def _estimate_actor_horizontal_overhang(actor: Any, facing: int) -> Tuple[float, float]:
    """Return ``(left_overhang_local, right_overhang_local)`` in Figure local units around ``px``.

    Accurately measures ``MultiHead.extras`` (e.g. Ravana's 10 heads in side view) so portrait
    framing never clips outer heads against the left or right border.
    """
    fd = 1 if int(facing) >= 0 else -1
    left_ov = 175.0
    right_ov = 175.0
    extras = getattr(actor, "extras", None)
    if extras:
        dx_scale = 0.68
        rear_shift = -42.0 * fd
        for item in extras:
            try:
                dx = float(item[0])
                f = float(item[2])
            except Exception:
                continue
            adj_dx = dx * dx_scale + rear_shift
            head_half = 165.0 * f
            left_ov = max(left_ov, -(adj_dx - head_half))
            right_ov = max(right_ov, adj_dx + head_half)
    return left_ov, right_ov


def _compute_beam_origin_from_actor(
    actor: Any,
    px: float,
    py: float,
    scale: float,
    *,
    flip: bool = False,
    facing: int = 1,
    whole_lean_deg: float = 0.0,
    whole_pivot: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[float, float]:
    """Compute exact world-space ``(hx, hy)`` beam origin anchored to the caster's extended hand or weapon."""
    fd = 1 if int(facing) >= 0 else -1
    fig = getattr(actor, "main", actor)
    sx_sc = -float(scale) if flip else float(scale)
    sy_sc = float(scale)

    # Default local anchor if Figure internals unavailable
    best_lx = 540.0 + fd * 395.0
    best_ly = 990.0

    arms = getattr(fig, "arms", None)
    if arms and hasattr(fig, "_body_metrics_side"):
        try:
            bm = fig._body_metrics_side()
            is_kid = bool(bm.get("is_kid", False))
            bt_active = bool(getattr(fig, "_bt_active", False))
            bt_droop = float(getattr(fig, "_bt_droop", 0.0))
            prof = (getattr(fig, "legs", None) or {}).get("profile", 0)

            candidates: List[Tuple[float, float, float]] = []
            for a in arms:
                is_far = (a.sd == fd) or bool(getattr(a, "back", False))
                ul = float(a.ul) * ((0.78 if getattr(fig, "age", "adult") == "infant" else 0.84) if is_kid else 1.0)
                fl = float(a.fl) * ((0.78 if getattr(fig, "age", "adult") == "infant" else 0.84) if is_kid else 1.0)
                if bt_active and not is_kid:
                    sh_cx = (float(bm["bx_sh"]) + float(bm["chest_x"])) * 0.5 - 6.0
                    shx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0)
                    shy = 982.0 + float(a.dy) + bt_droop
                else:
                    shx = 540.0 + (fd * (14.0 + 14.0 * float(bm["db"])) if is_far else -fd * (14.0 + 12.0 * float(bm["db"])))
                    shy = 982.0 + float(a.dy)
                if is_kid:
                    shy = 905.0 + (shy - 905.0) * 0.88

                if prof:
                    u_ang = (a.sd * float(a.upper)) * fd
                    bend = 22.0 if u_ang > 4.0 else 12.0
                    f_ang = u_ang + bend
                else:
                    u_ang = (a.sd * float(a.upper)) * fd
                    raw_f = (a.sd * float(a.fore)) * fd
                    if (a.sd * fd) < 0 and float(a.fore) > float(a.upper):
                        f_ang = min(u_ang - 6.0, raw_f)
                    else:
                        f_ang = max(u_ang + 6.0, raw_f)

                ex = shx + fd * ul * math.sin(math.radians(u_ang))
                ey = shy + ul * math.cos(math.radians(u_ang))
                wx = ex + fd * fl * math.sin(math.radians(f_ang))
                wy = ey + fl * math.cos(math.radians(f_ang))

                # Extend slightly from wrist to palm / bow-nock / weapon emission tip
                has_weapon = bool(getattr(a, "hold", None))
                tip_ext = 58.0 if has_weapon else 38.0
                fx_dir = fd * math.sin(math.radians(f_ang))
                fy_dir = math.cos(math.radians(f_ang))
                tx = wx + fx_dir * tip_ext
                ty = wy + fy_dir * tip_ext
                # Score by forward reach toward opponent (plus slight bonus for weapon-holding hand)
                forward_reach = (tx - 540.0) * fd + (16.0 if has_weapon else 0.0)
                candidates.append((forward_reach, tx, ty))

            if candidates:
                candidates.sort(key=lambda item: item[0], reverse=True)
                best_lx, best_ly = candidates[0][1], candidates[0][2]
        except Exception:
            pass

    # Apply Figure.tilt rotation around hip pivot (540, 1230)
    tlt = float(getattr(fig, "tilt", 0.0) or 0.0)
    if abs(tlt) > 1e-4:
        piv_x, piv_y = (540.0, 1230.0) if getattr(fig, "pose", "stand") == "stand" else (540.0, 1300.0)
        rad = math.radians(tlt)
        dx, dy = best_lx - piv_x, best_ly - piv_y
        rx = piv_x + dx * math.cos(rad) - dy * math.sin(rad)
        ry = piv_y + dx * math.sin(rad) + dy * math.cos(rad)
    else:
        rx, ry = best_lx, best_ly

    # Transform to world SVG coordinates via Figure.place(px, py, scale, flip)
    wx_out = float(px) + (rx - 540.0) * sx_sc
    wy_out = float(py) + (ry - 745.0) * sy_sc

    # Apply cohesive whole-actor bracing lean (used for MultiHead actors)
    if abs(whole_lean_deg) > 1e-4:
        wrad = math.radians(whole_lean_deg)
        dx, dy = wx_out - whole_pivot[0], wy_out - whole_pivot[1]
        wx_out = whole_pivot[0] + dx * math.cos(wrad) - dy * math.sin(wrad)
        wy_out = whole_pivot[1] + dx * math.sin(wrad) + dy * math.cos(wrad)

    return wx_out, wy_out


def _place_beam_clash_actor(
    actor: Any,
    x: float,
    y: float,
    scale: float,
    *,
    flip: bool = False,
    whole_lean_deg: float = 0.0,
    whole_pivot: Tuple[float, float] = (0.0, 0.0),
) -> str:
    """Place either ``crayon_human.Figure`` or ``myth_cast.MultiHead`` cleanly and return its SVG fragment."""
    try:
        placed = actor.place(x, y, scale, flip)
    except TypeError:
        placed = actor.place(x, y, scale)
    target = placed if (placed is not None and hasattr(placed, "svg")) else actor
    raw_svg = target.svg() if hasattr(target, "svg") else str(target)
    if abs(whole_lean_deg) > 1e-3:
        return (
            f'<g transform="rotate({whole_lean_deg:.2f} {whole_pivot[0]:.1f} {whole_pivot[1]:.1f})">'
            f'{raw_svg}</g>'
        )
    return raw_svg


def _render_anime_fx_safe(
    fx_name: str,
    w: int,
    h: int,
    phase: float,
    **kwargs: Any,
) -> Tuple[str, bool]:
    """Invoke ``anime_fx_engine.render_anime_fx`` safely, returning ``(svg, ok)``."""
    try:
        import anime_fx_engine as _afe
        out = _afe.render_anime_fx(fx_name, int(w), int(h), float(phase), **kwargs)
        return (out if isinstance(out, str) else str(out)), True
    except Exception:
        return "", False


def _render_organic_ground_shock(
    cx: float,
    ground_y: float,
    left_foot_x: float,
    right_foot_x: float,
    phase: float,
    bias: float,
    sx_k: float,
    sy_k: float,
    uid: str,
) -> str:
    """Render organic warm-terracotta ground-shock crater, fissures, dust plumes & rock clods.

    Strictly confined between the two combatants' stances (no geometric cubes overlapping feet)
    and 100% warm grainy Shin-chan crayon palette.
    """
    sc = min(sx_k, sy_k)
    gap_half = max(65.0 * sx_k, (right_foot_x - left_foot_x) * 0.42)
    crater_cx = _clamp(cx, left_foot_x + 76.0 * sx_k, right_foot_x - 76.0 * sx_k)
    crater_rx = min(138.0 * sx_k, gap_half * 0.78)
    crater_ry = 34.0 * sy_k
    pulse = 1.0 + 0.08 * math.sin(float(phase) * math.tau * 2.0)

    parts: List[str] = [
        f'<g class="beam-clash-ground-shock" id="{uid}_gshock">',
        f'<defs>'
        f'<radialGradient id="{uid}_gglare" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff4c2" stop-opacity="0.52"/>'
        f'<stop offset="45%" stop-color="#f5c528" stop-opacity="0.34"/>'
        f'<stop offset="78%" stop-color="#e87a24" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="#d95c26" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_crater" cx="50%" cy="48%" r="52%">'
        f'<stop offset="0%" stop-color="#6e4832" stop-opacity="0.82"/>'
        f'<stop offset="65%" stop-color="#9c6a46" stop-opacity="0.64"/>'
        f'<stop offset="100%" stop-color="#c49a68" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>',
        # Warm light glare cast onto the battlefield floor beneath the clash vortex
        f'<ellipse cx="{crater_cx:.1f}" cy="{ground_y + 4.0 * sy_k:.1f}" '
        f'rx="{crater_rx * 1.55 * pulse:.1f}" ry="{crater_ry * 1.55 * pulse:.1f}" '
        f'fill="url(#{uid}_gglare)"/>',
        # Scorched terracotta crater basin
        f'<ellipse cx="{crater_cx:.1f}" cy="{ground_y:.1f}" '
        f'rx="{crater_rx:.1f}" ry="{crater_ry:.1f}" fill="url(#{uid}_crater)"/>',
        f'<ellipse cx="{crater_cx:.1f}" cy="{ground_y:.1f}" '
        f'rx="{crater_rx * 0.88:.1f}" ry="{crater_ry * 0.78:.1f}" fill="none" '
        f'stroke="#6e4832" stroke-width="{2.6 * sc:.1f}" stroke-dasharray="14 7" opacity="0.72"/>',
    ]

    # Radial jagged warm-earth fissures inside the crater
    n_fissures = 9
    for i in range(n_fissures):
        ang = (i / float(n_fissures)) * math.tau + 0.18
        r1 = 0.18
        r2 = 0.58 + 0.14 * _hash01(i, 19)
        r3 = 0.96 + 0.12 * _hash01(i, 41)
        x1 = crater_cx + math.cos(ang) * crater_rx * r1
        y1 = ground_y + math.sin(ang) * crater_ry * r1
        x2 = crater_cx + math.cos(ang + 0.14) * crater_rx * r2
        y2 = ground_y + math.sin(ang + 0.14) * crater_ry * r2
        x3 = crater_cx + math.cos(ang - 0.08) * crater_rx * r3
        y3 = ground_y + math.sin(ang - 0.08) * crater_ry * r3
        parts.append(
            f'<polyline points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f}" '
            f'fill="none" stroke="#2a1f45" stroke-width="{2.2 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.62"/>'
        )

    # Billowing organic warm-ochre dust puffs hugging the crater rim (clear of feet)
    puff_specs = (
        (-0.88, -6.0, 34.0, 20.0, "#e8d4b0"),
        (-0.52, -12.0, 40.0, 22.0, "#efe2c6"),
        (-0.14, -8.0, 36.0, 19.0, "#d6b88c"),
        (0.24, -13.0, 42.0, 23.0, "#e8d4b0"),
        (0.62, -9.0, 38.0, 20.0, "#efe2c6"),
        (0.92, -5.0, 32.0, 18.0, "#d6b88c"),
    )
    for idx, (ux, dy_p, rx_p, ry_p, col_p) in enumerate(puff_specs):
        drift = math.sin(float(phase) * math.tau + idx * 1.1) * 6.0 * sx_k
        px_p = crater_cx + ux * crater_rx * 0.92 + drift
        py_p = ground_y + dy_p * sy_k + 2.5 * sy_k * math.cos(float(phase) * math.tau * 2.0 + idx)
        # Organic 3-lobe cloud silhouette
        r_x = rx_p * sc * (0.94 + 0.08 * pulse)
        r_y = ry_p * sc
        d_puff = (
            f"M{px_p - r_x:.1f} {py_p + r_y * 0.35:.1f} "
            f"Q{px_p - r_x * 0.85:.1f} {py_p - r_y * 0.72:.1f} {px_p - r_x * 0.28:.1f} {py_p - r_y * 0.58:.1f} "
            f"Q{px_p + r_x * 0.06:.1f} {py_p - r_y * 1.12:.1f} {px_p + r_x * 0.45:.1f} {py_p - r_y * 0.52:.1f} "
            f"Q{px_p + r_x * 0.98:.1f} {py_p - r_y * 0.45:.1f} {px_p + r_x * 0.92:.1f} {py_p + r_y * 0.38:.1f} "
            f"Q{px_p:.1f} {py_p + r_y * 0.65:.1f} {px_p - r_x:.1f} {py_p + r_y * 0.35:.1f} Z"
        )
        parts.append(
            f'<path d="{d_puff}" fill="{col_p}" stroke="#6e4832" '
            f'stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round" opacity="0.86"/>'
        )

    # Organic hand-drawn warm-terracotta rock pebbles & soil clods arcing up from crater center
    # (Strictly irregular rounded organic pebbles — NEVER geometric cubes!)
    rock_colors = ("#b86b42", "#9c5a38", "#c88656", "#8c5234", "#d49b6a")
    for k in range(11):
        cycle = (float(phase) * 1.65 + k * 0.137) % 1.0
        spread_dir = -1.0 if (k % 2 == 0) else 1.0
        mag = 0.15 + 0.72 * _hash01(k, 73)
        rx_off = spread_dir * mag * crater_rx * 0.78 * (0.45 + 0.55 * cycle)
        # Parabolic arc upward from crater floor
        arc_h = (55.0 + 92.0 * _hash01(k, 97)) * sy_k
        ry_off = -4.0 * arc_h * cycle * (1.0 - cycle) - 6.0 * sy_k
        px_r = crater_cx + rx_off
        py_r = ground_y + ry_off
        rad_r = (4.8 + 6.2 * _hash01(k, 53)) * sc * (1.0 - 0.35 * cycle)
        rot_r = float(phase) * 260.0 * spread_dir + k * 41.0
        col_r = rock_colors[k % len(rock_colors)]
        # Irregular 6-point rounded terracotta pebble path
        pts_r: List[str] = []
        for v in range(6):
            va = (v / 6.0) * math.tau
            vr = rad_r * (0.72 + 0.38 * _hash01(k * 7 + v, 113))
            pts_r.append(f"{math.cos(va) * vr:.1f} {math.sin(va) * vr:.1f}")
        d_rock = "M" + " L".join(pts_r) + " Z"
        op_r = 0.90 * math.sin(math.pi * _clamp01(cycle * 0.92 + 0.04))
        parts.append(
            f'<g transform="translate({px_r:.1f} {py_r:.1f}) rotate({rot_r:.1f})" opacity="{op_r:.2f}">'
            f'<path d="{d_rock}" fill="{col_r}" stroke="#2a1f45" stroke-width="{1.8 * sc:.1f}" '
            f'stroke-linejoin="round"/>'
            f'<circle cx="{-rad_r * 0.22:.1f}" cy="{-rad_r * 0.22:.1f}" r="{rad_r * 0.26:.1f}" '
            f'fill="#e8c89c" opacity="0.52"/>'
            f'</g>'
        )

    # Subtle heel-skid exertion dust wisps behind each fighter's rear bracing heel
    for side_sign, foot_x in ((-1, left_foot_x - 76.0 * sx_k), (1, right_foot_x + 76.0 * sx_k)):
        for m in range(2):
            fx = foot_x + side_sign * (14.0 + m * 22.0) * sx_k
            fy = ground_y - (4.0 + m * 9.0) * sy_k
            rx_d = (20.0 - m * 5.0) * sc
            ry_d = (10.0 - m * 2.5) * sc
            parts.append(
                f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="{rx_d:.1f}" ry="{ry_d:.1f}" '
                f'fill="#e8d4b0" stroke="#8c5a3c" stroke-width="{1.5 * sc:.1f}" opacity="{0.66 - m * 0.18:.2f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def _render_upgraded_beam_clash(
    w: int,
    h: int,
    phase: float,
    *,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    left_style: str,
    right_style: str,
    bias: float,
    uid: str,
) -> str:
    """Render cinema-grade warm-crayon dual Astra beams, hand/weapon muzzle flares,
    multi-layered blazing warm-ivory/gold/vermilion energy vortex & directional spark sprays.

    Strictly obeys the warm grainy Shin-chan crayon palette (0 pure black, 0 pure white,
    0 neon RGB, 0 cold cyan).
    """
    b = _clamp(float(bias), 0.22, 0.78)
    cx = x0 + (x1 - x0) * b
    cy = y0 + (y1 - y0) * b
    sc = min(w / 1080.0, h / 1400.0)

    l_pri, l_sec, l_core = _BEAM_CLASH_STYLES.get(
        str(left_style).strip().lower(), _BEAM_CLASH_STYLES["gold_brahmastra"]
    )
    r_pri, r_sec, r_core = _BEAM_CLASH_STYLES.get(
        str(right_style).strip().lower(), _BEAM_CLASH_STYLES["crimson_asura"]
    )
    pulse = 1.0 + 0.11 * math.sin(float(phase) * math.tau * 2.0)
    pulse_b = 1.0 + 0.09 * math.cos(float(phase) * math.tau * 3.0)

    # Beam thickness scales subtly with which side is pushing harder
    bw_l = (24.0 + 10.0 * (b - 0.30)) * sc * pulse
    bw_r = (24.0 + 10.0 * (0.70 - b)) * sc * pulse_b
    vortex_r = 52.0 * sc * pulse

    def _wavy_beam_poly(
        ax: float,
        ay: float,
        bx: float,
        by: float,
        w_start: float,
        w_end: float,
        amp: float,
        freq: float,
        flow_sign: float,
        steps: int = 18,
    ) -> str:
        dx, dy = bx - ax, by - ay
        dist = max(1e-3, math.hypot(dx, dy))
        nx, ny = -dy / dist, dx / dist
        top_pts: List[str] = []
        bot_pts: List[str] = []
        for i in range(steps + 1):
            u = i / float(steps)
            px = ax + dx * u
            py = ay + dy * u
            half_w = _lerp(w_start, w_end, u ** 0.85)
            # Flowing organic plasma wave moving from caster toward clash core
            env = math.sin(math.pi * _clamp01(u * 0.90 + 0.05))
            wave_t = math.sin(u * freq * math.tau - flow_sign * float(phase) * math.tau * 4.0) * amp * env
            wave_b = math.sin(u * freq * math.tau - flow_sign * float(phase) * math.tau * 4.0 + 1.8) * amp * env
            top_pts.append(f"{px + nx * (half_w + wave_t):.1f},{py + ny * (half_w + wave_t):.1f}")
            bot_pts.append(f"{px - nx * (half_w + wave_b):.1f},{py - ny * (half_w + wave_b):.1f}")
        bot_pts.reverse()
        return "M" + " L".join(top_pts + bot_pts) + " Z"

    def _helical_ribbon(
        ax: float,
        ay: float,
        bx: float,
        by: float,
        amp: float,
        phase_off: float,
        steps: int = 20,
    ) -> str:
        dx, dy = bx - ax, by - ay
        dist = max(1e-3, math.hypot(dx, dy))
        nx, ny = -dy / dist, dx / dist
        pts: List[str] = []
        for i in range(steps + 1):
            u = i / float(steps)
            px = ax + dx * u
            py = ay + dy * u
            env = 0.35 + 0.65 * u
            off = math.sin(u * 3.0 * math.tau - float(phase) * math.tau * 5.0 + phase_off) * amp * env
            pts.append(f"{px + nx * off:.1f} {py + ny * off:.1f}")
        return "M" + " L".join(pts)

    # 1. Left & right beam envelopes + cores + helical plasma ribbons
    l_halo_d = _wavy_beam_poly(x0, y0, cx, cy, bw_l * 0.85, bw_l * 1.65, 9.0 * sc, 2.2, 1.0)
    l_outer_d = _wavy_beam_poly(x0, y0, cx, cy, bw_l * 0.56, bw_l * 1.12, 6.2 * sc, 2.8, 1.0)
    l_core_d = _wavy_beam_poly(x0, y0, cx, cy, bw_l * 0.24, bw_l * 0.50, 2.6 * sc, 3.2, 1.0)
    l_rib_a = _helical_ribbon(x0, y0, cx, cy, bw_l * 0.82, 0.0)
    l_rib_b = _helical_ribbon(x0, y0, cx, cy, bw_l * 0.64, math.pi)

    r_halo_d = _wavy_beam_poly(x1, y1, cx, cy, bw_r * 0.85, bw_r * 1.65, 9.0 * sc, 2.2, 1.0)
    r_outer_d = _wavy_beam_poly(x1, y1, cx, cy, bw_r * 0.56, bw_r * 1.12, 6.2 * sc, 2.8, 1.0)
    r_core_d = _wavy_beam_poly(x1, y1, cx, cy, bw_r * 0.24, bw_r * 0.50, 2.6 * sc, 3.2, 1.0)
    r_rib_a = _helical_ribbon(x1, y1, cx, cy, bw_r * 0.82, 0.7)
    r_rib_b = _helical_ribbon(x1, y1, cx, cy, bw_r * 0.64, 0.7 + math.pi)

    # 2. Hand / Weapon-anchored muzzle flares at (x0, y0) and (x1, y1)
    def _muzzle_flare(mx: float, my: float, pri: str, sec: str, core: str, dir_x: float, m_r: float) -> str:
        petals: List[str] = []
        for i in range(8):
            ang = (i / 8.0) * math.tau + float(phase) * 3.5 * dir_x
            r_in = m_r * 0.36
            r_out = m_r * (1.35 if i % 2 == 0 else 0.88)
            x_a = mx + math.cos(ang - 0.18) * r_in
            y_a = my + math.sin(ang - 0.18) * r_in
            x_tip = mx + math.cos(ang) * r_out + dir_x * m_r * 0.22
            y_tip = my + math.sin(ang) * r_out
            x_b = mx + math.cos(ang + 0.18) * r_in
            y_b = my + math.sin(ang + 0.18) * r_in
            petals.append(
                f'<path d="M{x_a:.1f} {y_a:.1f} Q{x_tip:.1f} {y_tip:.1f} {x_b:.1f} {y_b:.1f} Z" '
                f'fill="{pri if i % 2 == 0 else sec}" opacity="0.82"/>'
            )
        return (
            f'<g class="beam-muzzle-flare">'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{m_r * 1.15:.1f}" fill="{pri}" opacity="0.28"/>'
            f'{"".join(petals)}'
            f'<ellipse cx="{mx + dir_x * m_r * 0.18:.1f}" cy="{my:.1f}" '
            f'rx="{m_r * 0.44:.1f}" ry="{m_r * 0.72:.1f}" fill="none" stroke="{core}" '
            f'stroke-width="{2.6 * sc:.1f}" opacity="0.88"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{m_r * 0.48:.1f}" fill="{core}" '
            f'stroke="{INK}" stroke-width="{1.8 * sc:.1f}" opacity="0.96"/>'
            f'</g>'
        )

    muzzle_l = _muzzle_flare(x0, y0, l_pri, l_sec, l_core, 1.0, bw_l * 0.92)
    muzzle_r = _muzzle_flare(x1, y1, r_pri, r_sec, r_core, -1.0, bw_r * 0.92)

    # 3. Multi-layered blazing warm-ivory / gold / vermilion energy vortex at (cx, cy)
    vortex_arms: List[str] = []
    n_arms = 6
    rot_base = float(phase) * math.tau * 1.8
    for i in range(n_arms):
        a0 = rot_base + (i / float(n_arms)) * math.tau
        a_mid = a0 + 0.62
        a_tip = a0 + 1.28
        r0 = vortex_r * 0.34
        r_mid = vortex_r * 1.18
        r_tip = vortex_r * 1.82
        p0x, p0y = cx + math.cos(a0) * r0, cy + math.sin(a0) * r0
        pm1x, pm1y = cx + math.cos(a_mid) * (r_mid + 12.0 * sc), cy + math.sin(a_mid) * (r_mid + 12.0 * sc)
        ptx, pty = cx + math.cos(a_tip) * r_tip, cy + math.sin(a_tip) * r_tip
        pm2x, pm2y = cx + math.cos(a_mid - 0.18) * (r_mid - 14.0 * sc), cy + math.sin(a_mid - 0.18) * (r_mid - 14.0 * sc)
        p1x, p1y = cx + math.cos(a0 + 0.34) * (r0 * 1.15), cy + math.sin(a0 + 0.34) * (r0 * 1.15)
        arm_col = "#c83b2b" if (i % 3 == 0) else ("#e87a24" if i % 3 == 1 else "#f5c528")
        vortex_arms.append(
            f'<path d="M{p0x:.1f} {p0y:.1f} Q{pm1x:.1f} {pm1y:.1f} {ptx:.1f} {pty:.1f} '
            f'Q{pm2x:.1f} {pm2y:.1f} {p1x:.1f} {p1y:.1f} Z" '
            f'fill="{arm_col}" stroke="#2a1f45" stroke-width="{1.6 * sc:.1f}" '
            f'stroke-linejoin="round" opacity="0.82"/>'
        )

    # Inner golden scalloped corona + incandescent warm-ivory starburst
    corona_d = _impact_ripple_wave_path(cx, cy, vortex_r * 0.96, lobes=10, amp=11.0 * sc, rot_rad=-rot_base * 0.8)
    star_pts: List[str] = []
    for i in range(20):
        ang = (i / 20.0) * math.tau + rot_base * 0.65
        rr = vortex_r * ((1.28 + 0.18 * math.sin(i * 1.7 + float(phase) * 9.0)) if i % 2 == 0 else 0.52)
        star_pts.append(f"{cx + math.cos(ang) * rr:.1f},{cy + math.sin(ang) * rr:.1f}")

    # Vertical shear energy arcs whipping up/down from clash interface
    shear_tilt = (b - 0.5) * 0.65
    arcs: List[str] = []
    for i in range(6):
        side_v = -1.0 if i < 3 else 1.0
        spread = ((i % 3) - 1) * 0.42 + shear_tilt
        base_ang = side_v * (math.pi * 0.5) + spread
        r_a = vortex_r * 0.58
        r_b = vortex_r * (1.35 + 0.25 * _hash01(i, 31))
        r_c = vortex_r * (2.05 + 0.35 * _hash01(i, 67))
        jiggle = math.sin(float(phase) * math.tau * 4.0 + i * 1.9) * 0.16
        ax1, ay1 = cx + math.cos(base_ang) * r_a, cy + math.sin(base_ang) * r_a
        ax2, ay2 = cx + math.cos(base_ang + 0.20 + jiggle) * r_b, cy + math.sin(base_ang + 0.20 + jiggle) * r_b
        ax3, ay3 = cx + math.cos(base_ang - 0.12 + jiggle) * r_c, cy + math.sin(base_ang - 0.12 + jiggle) * r_c
        col_a = "#fff4c2" if i % 2 == 0 else ("#f5c528" if i % 3 == 1 else "#e87a24")
        arcs.append(
            f'<polyline points="{ax1:.1f},{ay1:.1f} {ax2:.1f},{ay2:.1f} {ax3:.1f},{ay3:.1f}" '
            f'fill="none" stroke="#2a1f45" stroke-width="{5.2 * sc:.1f}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.34"/>'
            f'<polyline points="{ax1:.1f},{ay1:.1f} {ax2:.1f},{ay2:.1f} {ax3:.1f},{ay3:.1f}" '
            f'fill="none" stroke="{col_a}" stroke-width="{3.0 * sc:.1f}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.92"/>'
        )

    # 4. Directional spark sprays & warm ember flecks along the clash shear plane
    sparks: List[str] = []
    spark_cols = ("#fffbe0", "#fff4c2", "#f5c528", "#f0a430", "#e87a24", "#c83b2b")
    for k in range(24):
        cyc = (float(phase) * 2.2 + k * 0.091) % 1.0
        # Predominantly spray upward & downward along the clash shear plane, fanned by bias
        vert_sign = -1.0 if (k % 2 == 0) else 1.0
        fan = (_hash01(k, 17) - 0.5) * 1.55 + shear_tilt * 0.9
        ang = vert_sign * (math.pi * 0.5) + fan
        dist_s = vortex_r * (0.72 + 2.35 * (cyc ** 0.78))
        sx_p = cx + math.cos(ang) * dist_s
        sy_p = cy + math.sin(ang) * dist_s
        sp_len = (10.0 + 18.0 * _hash01(k, 83)) * sc * (1.0 - 0.45 * cyc)
        sp_w = (2.6 + 2.8 * _hash01(k, 29)) * sc * (1.0 - 0.40 * cyc)
        col_s = spark_cols[k % len(spark_cols)]
        op_s = 0.94 * math.sin(math.pi * _clamp01(cyc * 0.90 + 0.05))
        deg_s = math.degrees(ang)
        if k % 3 == 0:
            # Glowing ember fleck
            sparks.append(
                f'<circle cx="{sx_p:.1f}" cy="{sy_p:.1f}" r="{sp_w * 0.95:.1f}" '
                f'fill="{col_s}" stroke="#2a1f45" stroke-width="{0.9 * sc:.1f}" opacity="{op_s:.2f}"/>'
            )
        else:
            # Tapered directional flame-diamond streak
            sparks.append(
                f'<g transform="translate({sx_p:.1f} {sy_p:.1f}) rotate({deg_s:.1f})" opacity="{op_s:.2f}">'
                f'<polygon points="{sp_len:.1f},0 0,{sp_w:.1f} {-sp_len * 0.55:.1f},0 0,{-sp_w:.1f}" '
                f'fill="{col_s}" stroke="#2a1f45" stroke-width="{0.9 * sc:.1f}" stroke-linejoin="round"/>'
                f'</g>'
            )

    return (
        f'<g class="astra-beam-clash-upgraded" id="{uid}">'
        f'<defs>'
        f'<linearGradient id="{uid}_lg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{l_sec}" stop-opacity="0.94"/>'
        f'<stop offset="58%" stop-color="{l_pri}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{l_core}" stop-opacity="1.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_rg" x1="1" y1="0" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="{r_sec}" stop-opacity="0.94"/>'
        f'<stop offset="58%" stop-color="{r_pri}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{r_core}" stop-opacity="1.0"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_vbloom" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fffbe0" stop-opacity="0.98"/>'
        f'<stop offset="32%" stop-color="#f5c528" stop-opacity="0.78"/>'
        f'<stop offset="64%" stop-color="#e87a24" stop-opacity="0.44"/>'
        f'<stop offset="86%" stop-color="#c83b2b" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="#c83b2b" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_vcore" cx="48%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="#fffbe0" stop-opacity="1.0"/>'
        f'<stop offset="55%" stop-color="#fff4c2" stop-opacity="0.96"/>'
        f'<stop offset="88%" stop-color="#f5c528" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="#e87a24" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
        # Atmospheric beam glow halos
        f'<path d="{l_halo_d}" fill="{l_pri}" opacity="0.26"/>'
        f'<path d="{r_halo_d}" fill="{r_pri}" opacity="0.26"/>'
        # Left & right undulating warm-crayon plasma beams
        f'<path d="{l_outer_d}" fill="url(#{uid}_lg)" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'<path d="{l_core_d}" fill="{l_core}" opacity="0.94"/>'
        f'<path d="{l_rib_a}" fill="none" stroke="{l_core}" stroke-width="{2.4 * sc:.1f}" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="{l_rib_b}" fill="none" stroke="{l_sec}" stroke-width="{2.0 * sc:.1f}" stroke-dasharray="14 8" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{r_outer_d}" fill="url(#{uid}_rg)" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'<path d="{r_core_d}" fill="{r_core}" opacity="0.94"/>'
        f'<path d="{r_rib_a}" fill="none" stroke="{r_core}" stroke-width="{2.4 * sc:.1f}" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="{r_rib_b}" fill="none" stroke="{r_sec}" stroke-width="{2.0 * sc:.1f}" stroke-dasharray="14 8" stroke-linecap="round" opacity="0.72"/>'
        # Hand/weapon-anchored muzzle flares
        f'{muzzle_l}{muzzle_r}'
        # Multi-layered blazing warm-ivory / gold / vermilion energy vortex core
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{vortex_r * 2.15:.1f}" fill="url(#{uid}_vbloom)"/>'
        f'{"".join(vortex_arms)}'
        f'<path d="{corona_d}" fill="#f5c528" fill-opacity="0.54" stroke="#d95c26" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'<polygon points="{" ".join(star_pts)}" fill="#fff4c2" stroke="#d95c26" stroke-width="{2.4 * sc:.1f}" stroke-linejoin="round"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{vortex_r * 0.66:.1f}" fill="url(#{uid}_vcore)"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{vortex_r * 0.34:.1f}" fill="#fffbe0" opacity="0.98"/>'
        f'{"".join(arcs)}'
        f'{"".join(sparks)}'
        f'</g>'
    )


def _fallback_astra_beam_clash(
    w: int,
    h: int,
    phase: float,
    *,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    left_style: str,
    right_style: str,
    bias: float,
    uid: str,
) -> str:
    """Backward-compatible alias delegating to the upgraded warm-crayon energy vortex renderer."""
    return _render_upgraded_beam_clash(
        w,
        h,
        phase,
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        left_style=left_style,
        right_style=right_style,
        bias=bias,
        uid=uid,
    )


def beam_clash_frame(
    left_canon: str = "rama",
    right_canon: str = "ravana",
    phase: float = 0.5,
    left_style: str = "gold_brahmastra",
    right_style: str = "crimson_asura",
    w: int = 1080,
    h: int = 1400,
    bg: str = "#f4ead6",
    include_grain: bool = True,
    uid: str = "bcl",
) -> str:
    """Render a dramatic two-sided Astra beam clash scene between two canon mythology warriors.

    v46.0.0 upgrades:
      - Dynamic ``bias``-driven combat bracing stance (wide planted legs, lean, cloth/hair blowback,
        exertion micro-shake & recoil shift) replacing frozen idle poses.
      - Dynamic hand/weapon-anchored beam origins ``(x0, y0)`` & ``(x1, y1)`` with muzzle flares.
      - Multi-layered blazing warm-ivory/gold/vermilion energy vortex core with directional spark
        sprays and organic warm-terracotta ground-shock crater/debris (zero geometric cubes).
      - Multi-head portrait framing protection (e.g. ``ravana`` in ``1080x1400``) ensuring zero
        border clipping.

    Returns a complete standalone ``<svg xmlns="http://www.w3.org/2000/svg" ...>`` string.
    """
    try:
        fph = float(phase)
        phase = fph if math.isfinite(fph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5
    if uid is None or uid == "bcl":
        uid = _uid("bcl")
    else:
        _uid_clean = re.sub(r"[^A-Za-z0-9_-]+", "_", str(uid).strip()).strip("_")
        if not _uid_clean:
            uid = _uid("bcl")
        elif not _uid_clean[0].isalpha():
            uid = f"bcl_{_uid_clean}"
        else:
            uid = _uid_clean
    try:
        fw = float(w)
        W = max(160, int(round(fw))) if (math.isfinite(fw) and fw > 0) else 1080
    except (TypeError, ValueError):
        W = 1080
    try:
        fh = float(h)
        H = max(160, int(round(fh))) if (math.isfinite(fh) and fh > 0) else 1400
    except (TypeError, ValueError):
        H = 1400
    p = _clamp01(float(phase))
    sx_k = W / 1080.0
    sy_k = H / 1400.0
    sc_k = min(sx_k, sy_k)

    # Sinusoidal clash struggle bias (ranges ~0.31..0.59; lower = left pushed back, higher = right pushed back)
    bias = 0.45 + 0.14 * math.sin(p * math.tau)
    pressure_l = _clamp01((0.60 - bias) / 0.30)
    pressure_r = _clamp01((bias - 0.30) / 0.30)

    # Pre-detect multi-head canons so MultiHead uses cohesive whole-body lean & safe portrait framing
    _l_name = left_canon.strip().lower() if isinstance(left_canon, str) else ""
    _r_name = right_canon.strip().lower() if isinstance(right_canon, str) else ""
    _l_hint_mh = _l_name in ("ravana", "brahma", "kartikeya_six", "shanmukha") or bool(getattr(left_canon, "extras", None))
    _r_hint_mh = _r_name in ("ravana", "brahma", "kartikeya_six", "shanmukha") or bool(getattr(right_canon, "extras", None))

    pose_l = _beam_clash_combat_pose(1, pressure_l, p, is_multi_head=_l_hint_mh)
    pose_r = _beam_clash_combat_pose(-1, pressure_r, p, is_multi_head=_r_hint_mh)

    # 1. Resolve both canon warriors with dynamic combat bracing poses
    left_actor, left_flip = _resolve_beam_clash_actor(left_canon, facing=1, uid=f"{uid}_l", pose_kw=pose_l)
    right_actor, right_flip = _resolve_beam_clash_actor(right_canon, facing=-1, uid=f"{uid}_r", pose_kw=pose_r)

    l_is_mh = bool(getattr(left_actor, "extras", None))
    r_is_mh = bool(getattr(right_actor, "extras", None))
    any_mh = l_is_mh or r_is_mh

    # 2. Zero-clipping portrait framing & scale for multi-head canons (e.g. ravana in 1080x1400)
    is_portrait = (W / float(max(1, H))) < 1.0
    if any_mh and is_portrait:
        actor_scale = 0.46 * sc_k
    elif any_mh:
        actor_scale = 0.54 * sc_k
    else:
        actor_scale = 0.56 * sc_k

    l_ov_left, _ = _estimate_actor_horizontal_overhang(left_actor, facing=1)
    _, r_ov_right = _estimate_actor_horizontal_overhang(right_actor, facing=-1)

    safe_margin = 28.0 * sx_k
    max_recoil_px = 20.0 * sx_k
    max_shake_px = 6.0 * sx_k

    min_left_x = safe_margin + l_ov_left * actor_scale + max_recoil_px + max_shake_px
    max_right_x = W - safe_margin - r_ov_right * actor_scale - max_recoil_px - max_shake_px

    base_left_x = max(168.0 * sx_k, min_left_x)
    base_right_x = min(855.0 * sx_k, max_right_x)
    # Keep healthy central beam span even on ultra-narrow frames
    if base_right_x - base_left_x < 420.0 * sx_k:
        mid_x = W * 0.5
        half_span = max(210.0 * sx_k, (W - 2.0 * safe_margin) * 0.34)
        base_left_x = max(min_left_x, mid_x - half_span)
        base_right_x = min(max_right_x, mid_x + half_span)

    # Dynamic bias-driven recoil shift + trembling exertion micro-shake + bracing crouch drop
    recoil_l = -(pressure_l - 0.5) * 2.0 * max_recoil_px
    recoil_r = +(pressure_r - 0.5) * 2.0 * max_recoil_px
    shake_lx = (2.0 + 3.0 * pressure_l) * sx_k * math.sin(p * math.tau * 9.0 + 0.3)
    shake_ly = (1.4 + 2.2 * pressure_l) * sy_k * math.cos(p * math.tau * 11.0 + 0.9)
    shake_rx = (2.0 + 3.0 * pressure_r) * sx_k * math.sin(p * math.tau * 9.0 + 2.1)
    shake_ry = (1.4 + 2.2 * pressure_r) * sy_k * math.cos(p * math.tau * 11.0 + 2.7)

    left_x = _clamp(base_left_x + recoil_l + shake_lx, safe_margin + l_ov_left * actor_scale, W * 0.42)
    right_x = _clamp(base_right_x + recoil_r + shake_rx, W * 0.58, W - safe_margin - r_ov_right * actor_scale)

    base_actor_y = (565.0 if (any_mh and is_portrait) else 520.0) * sy_k
    left_y = base_actor_y + (12.0 + 14.0 * pressure_l) * sy_k + shake_ly
    right_y = base_actor_y + (12.0 + 14.0 * pressure_r) * sy_k + shake_ry

    # Feet Y in world space: local feet ~1855, origin ~745 -> dy ~1110 * actor_scale
    feet_dy = 1105.0 * actor_scale
    left_foot_y = left_y + feet_dy
    right_foot_y = right_y + feet_dy
    ground_y = min(H - 110.0 * sy_k, max(left_foot_y, right_foot_y) - 6.0 * sy_k)

    whole_lean_l = float(pose_l.get("whole_lean", 0.0)) if l_is_mh else 0.0
    whole_lean_r = float(pose_r.get("whole_lean", 0.0)) if r_is_mh else 0.0

    # 3. Hand/Weapon-anchored beam origins computed directly from placed warriors' extended hands
    x0, y0 = _compute_beam_origin_from_actor(
        left_actor, left_x, left_y, actor_scale,
        flip=left_flip, facing=1,
        whole_lean_deg=whole_lean_l, whole_pivot=(left_x, left_foot_y),
    )
    x1, y1 = _compute_beam_origin_from_actor(
        right_actor, right_x, right_y, actor_scale,
        flip=right_flip, facing=-1,
        whole_lean_deg=whole_lean_r, whole_pivot=(right_x, right_foot_y),
    )
    clash_x = x0 + (x1 - x0) * bias
    clash_y = y0 + (y1 - y0) * bias

    # Place both warriors
    left_svg = _place_beam_clash_actor(
        left_actor, left_x, left_y, actor_scale,
        flip=left_flip, whole_lean_deg=whole_lean_l, whole_pivot=(left_x, left_foot_y),
    )
    right_svg = _place_beam_clash_actor(
        right_actor, right_x, right_y, actor_scale,
        flip=right_flip, whole_lean_deg=whole_lean_r, whole_pivot=(right_x, right_foot_y),
    )

    _bg_raw = str(bg or "#f4ead6").strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{3,8}|[A-Za-z]{3,24}", _bg_raw):
        _bg_raw = "#f4ead6"
    bg_col = _harm(_bg_raw, role="fill")

    # 4. Background parchment + warm sunlit battlefield horizon wash
    horizon_y = ground_y - 125.0 * sy_k
    bg_layer = (
        f'<g class="beam-clash-bg">'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{bg_col}"/>'
        f'<rect x="0" y="{horizon_y:.1f}" width="{W}" height="{H - horizon_y:.1f}" '
        f'fill="#efe2c6" opacity="0.68"/>'
        f'<line x1="0" y1="{horizon_y:.1f}" x2="{W}" y2="{horizon_y:.1f}" '
        f'stroke="#c8a666" stroke-width="2.5" opacity="0.55"/>'
        f'</g>'
    )

    # 5. Radial speed lines behind warriors centered on the dynamic clash core
    speed_svg, _ = _render_anime_fx_safe(
        "speed_lines_radial",
        W,
        H,
        p,
        intensity=0.52,
        cx=clash_x,
        cy=clash_y,
        uid=f"{uid}_spd",
    )

    # 6. Organic warm-terracotta ground shockwave, dust plumes & rock clods (zero cubes, clear of feet)
    shock_svg = _render_organic_ground_shock(
        clash_x,
        ground_y,
        left_x,
        right_x,
        p,
        bias,
        sx_k,
        sy_k,
        uid,
    )

    # 7. Upgraded dual Astra plasma beams, muzzle flares, multi-layered energy vortex & spark sprays
    beam_svg = _render_upgraded_beam_clash(
        W,
        H,
        p,
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        left_style=left_style,
        right_style=right_style,
        bias=bias,
        uid=f"{uid}_beam",
    )

    # 8. Optional crayon / Shin-chan paper grain overlay
    grain_svg = ""
    if include_grain:
        grain_svg, grain_ok = _render_anime_fx_safe(
            "crayon_paper_grain_overlay",
            W,
            H,
            p,
            intensity=0.16,
            uid=f"{uid}_grn",
        )
        if not grain_ok:
            grain_svg = (
                f'<rect class="crayon-paper-grain-fallback" x="0" y="0" width="{W}" height="{H}" '
                f'fill="#f4ead6" filter="url(#paper)" opacity="0.16" style="mix-blend-mode:multiply"/>'
            )

    inner = bg_layer + speed_svg + shock_svg + left_svg + right_svg + beam_svg + grain_svg
    clipped = _frame_clip_wrap(inner, W, H, uid)
    svg_raw = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<defs>{ch.DEFS}</defs>{clipped}</svg>'
    )
    dedupe = getattr(ch, "_dedupe_svg_defs", None)
    svg_out = dedupe(svg_raw) if callable(dedupe) else svg_raw
    for _fid in ("bgcrayon", "crayon", "paper"):
        svg_out = svg_out.replace(f'id="{_fid}"', f'id="{uid}_{_fid}"')
        svg_out = svg_out.replace(f'url(#{_fid})', f'url(#{uid}_{_fid})')
    return svg_out


# =====================================================================
# 7. CONTACT STRIP RENDERERS (cairosvg + PIL — NEVER Chromium!)
# =====================================================================

DEFAULT_QA_TIMES = (0.05, 0.22, 0.36, 0.48, 0.56, 0.70, 0.84, 0.96)
DEFAULT_FRONT_POV_QA_TIMES = (0.08, 0.24, 0.38, 0.48, 0.54, 0.68, 0.78, 0.92)
DEFAULT_RICOCHET_QA_TIMES_3 = (0.08, 0.23, 0.33, 0.42, 0.51, 0.66, 0.77, 0.92)
DEFAULT_RICOCHET_QA_TIMES_2 = (0.08, 0.26, 0.39, 0.51, 0.65, 0.74, 0.84, 0.92)


def render_contact_strip(
    weapon: Any,
    out_png: str,
    times: Sequence[float] = DEFAULT_QA_TIMES,
    frame_size: Tuple[int, int] = (640, 360),
    cols: int = 4,
    **frame_kw: Any,
) -> str:
    """Render a labeled multi-frame contact strip PNG via `cairosvg` + PIL."""
    import io
    import cairosvg
    from PIL import Image, ImageDraw

    spec = get_weapon_spec(weapon)
    fw, fh = int(frame_size[0]), int(frame_size[1])
    n = len(times)
    cols = max(1, min(int(cols), n))
    rows = math.ceil(n / cols)
    pad = 8
    header_h = 34
    label_h = 22

    sheet_w = cols * fw + (cols + 1) * pad
    sheet_h = header_h + rows * (fh + label_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 20, 40))
    draw = ImageDraw.Draw(sheet)

    tgts = frame_kw.get("targets")
    view_norm = _normalize_view(frame_kw.get("view", "side"))
    is_front_pov = view_norm in ("front", "three_quarter")
    is_ricochet = (not is_front_pov) and tgts is not None and len(tgts) >= 2
    if is_front_pov:
        v_lbl = "FRONT-VIEW POV" if view_norm == "front" else "3/4-VIEW POV"
        title = (
            f"PROJECTILE ENGINE  |  {spec.label.upper()}  |  "
            f"{v_lbl} PERSPECTIVE THROW -> FG IMPACT -> BOOMERANG RETURN -> CATCH"
        )
    elif is_ricochet:
        n_t = len(tgts)
        title = (
            f"PROJECTILE ENGINE  |  {spec.label.upper()}  |  "
            f"{n_t}-TARGET RICOCHET CHAIN -> BOOMERANG RETURN -> CATCH"
        )
    else:
        title = f"PROJECTILE ENGINE  |  {spec.label.upper()}  |  5-PHASE THROW -> STRIKE -> RETURN -> CATCH"
    draw.text((pad + 4, 10), title, fill=(255, 240, 196))

    for idx, t_val in enumerate(times):
        svg_str = throw_and_return_frame(spec, float(t_val), w=1280, h=720, **frame_kw)
        png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), output_width=fw, output_height=fh)
        im = Image.open(io.BytesIO(png_bytes)).convert("RGB")

        r, c = divmod(idx, cols)
        x0 = pad + c * (fw + pad)
        y0 = header_h + r * (fh + label_h + pad)
        sheet.paste(im, (x0, y0))

        if is_front_pov:
            phase_name, _ = get_front_phase_info(float(t_val))
        elif is_ricochet:
            phase_name, _, _ = get_ricochet_phase_info(float(t_val), len(tgts))
        else:
            phase_name, _ = get_phase_info(float(t_val))
        lbl = f"#{idx + 1}  t={float(t_val):.2f}  [{phase_name.upper()}]"
        draw.rectangle([x0, y0 + fh, x0 + fw, y0 + fh + label_h], fill=(34, 26, 52))
        draw.text((x0 + 8, y0 + fh + 5), lbl, fill=(245, 225, 175))

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    return out_png


def render_ricochet_contact_strip(
    weapon: Any,
    out_png: str,
    n_targets: int = 3,
    times: Optional[Sequence[float]] = None,
    frame_size: Tuple[int, int] = (640, 360),
    cols: int = 4,
    targets: Optional[Sequence[Any]] = None,
    **frame_kw: Any,
) -> str:
    """Convenience wrapper to render an 8-frame Multi-Target Ricochet Chain contact strip via cairosvg + PIL."""
    n = len(targets) if targets is not None else max(2, int(n_targets))
    if targets is None:
        targets = [dict(RICOCHET_TARGET_SPECS[i % len(RICOCHET_TARGET_SPECS)]) for i in range(n)]
    if times is None:
        times = DEFAULT_RICOCHET_QA_TIMES_2 if n == 2 else DEFAULT_RICOCHET_QA_TIMES_3
    return render_contact_strip(
        weapon, out_png, times=times, frame_size=frame_size, cols=cols,
        targets=targets, **frame_kw,
    )


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    for w_key in ("chakra", "vajra", "parashu"):
        out_path = os.path.join(out_dir, f"qa_strip_{w_key}.png")
        render_contact_strip(w_key, out_path)
        print(f"Rendered: {out_path}")
    r3_path = os.path.join(out_dir, "qa_ricochet3_chakra.png")
    render_ricochet_contact_strip("chakra", r3_path, n_targets=3)
    print(f"Rendered: {r3_path}")
    r2_path = os.path.join(out_dir, "qa_ricochet2_vajra.png")
    render_ricochet_contact_strip("vajra", r2_path, n_targets=2)
    print(f"Rendered: {r2_path}")
