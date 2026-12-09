"""anime_cloth_hair_physics.py — Anime Cloth Tension, Garment Drag & Hair/Garland
Inertia Secondary-Motion Physics Engine (Kit v60.0.0).

Adapts Kyoto Animation (*Violet Evergarden* cloth tension & hem flutter),
Studio Ghibli (*Nausicaa* / *Princess Mononoke* wind-whipped drapes & hair locks),
and Ufotable (*Demon Slayer* dynamic whip-crack follow-through) into the warm
grainy Crayon Shin-chan / Indian storybook mythology aesthetic.

Strict Warm Crayon Palette Contract:
- Zero pure-black ink, zero pure-white highlights, zero neon RGB, zero cold cyan
  (H 175-205 deg with S > 0.55).
- Warm charcoal-plum / espresso inks, antique gold zari borders, vermilion/ochre/
  handloom-ivory/marigold fabrics, and sunlit cream-parchment highlights.

Public API:
- ClothMaterialSpec (dataclass)
- CLOTH_MATERIALS (5 built-in presets)
- register_cloth_material(name, spec, overwrite=False)
- unregister_cloth_material(name)
- list_cloth_materials()
- get_cloth_material(material)
- solve_cloth_chain(anchor_xy, length=160.0, nodes=9, material="silk_sari_pallu",
                    phase=0.5, velocity_xy=(0.0, 0.0), wind_xy=(1.0, 0.0), facing=1)
- render_cloth_ribbon_svg(anchor_xy, material="silk_sari_pallu", length=180.0,
                          width_px=34.0, phase=0.5, velocity_xy=(0.0, 0.0),
                          wind_xy=(1.0, 0.0), facing=1, view="side", uid=None)
- render_hair_inertia_svg(anchor_xy, material="flowing_jata_hair", strands=5,
                          length=150.0, phase=0.5, velocity_xy=(0.0, 0.0),
                          wind_xy=(1.0, 0.0), facing=1, view="3/4", uid=None)
- render_garland_pendulum_svg(neck_xy, material="marigold_mala_garland",
                              phase=0.5, accel_x=0.0, scale=1.0, view="front",
                              uid=None)
- cloth_hair_physics_frame(material="silk_sari_pallu", canon="durga", phase=0.5,
                           view="3/4", width=1280, height=720, bg="#f4ead6",
                           uid=None)
- USAGE_NOTES
"""

from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape as _xml_escape

try:
    import crayon_human as _ch
except Exception:
    _ch = None  # type: ignore[assignment]

KIT_VERSION = "60.0.0"

_UID_COUNTER = itertools.count(1)


def _next_uid(prefix: str = "achp") -> str:
    """Return a deterministic-format unique SVG ID prefix safe for XML attributes."""
    safe_prefix = re.sub(r"[^A-Za-z0-9_-]+", "_", str(prefix or "achp")).strip("_")
    if not safe_prefix or not safe_prefix[0].isalpha():
        safe_prefix = "achp_" + safe_prefix
    return f"{safe_prefix}_{next(_UID_COUNTER)}"


def _resolve_uid(uid: Optional[str], prefix: str = "achp") -> str:
    """Sanitize caller-provided uid or mint a fresh unique prefix when uid is None."""
    if uid is None or not str(uid).strip():
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _safe_float(val: Any, default: float = 0.0,
                lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Coerce value to finite float, replacing NaN/Inf/invalid values safely."""
    try:
        v = float(val)
    except (TypeError, ValueError):
        v = float(default)
    if not math.isfinite(v):
        v = float(default)
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_int(val: Any, default: int = 1,
              lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    """Coerce value to bounded int safely."""
    f = _safe_float(val, float(default))
    iv = int(round(f))
    if lo is not None and iv < lo:
        iv = lo
    if hi is not None and iv > hi:
        iv = hi
    return iv


def _safe_xy(xy: Any, default: Tuple[float, float] = (0.0, 0.0)) -> Tuple[float, float]:
    """Coerce a 2-tuple/sequence into a pair of finite floats."""
    try:
        seq = list(xy)
        if len(seq) >= 2:
            return (_safe_float(seq[0], default[0]), _safe_float(seq[1], default[1]))
    except Exception:
        pass
    return (float(default[0]), float(default[1]))


def _norm_view(view: Any) -> str:
    """Normalize camera view to 'front', '3/4', or 'side'."""
    v = str(view or "3/4").strip().lower()
    if v in ("front", "frontal", "f"):
        return "front"
    if v in ("side", "profile", "s"):
        return "side"
    return "3/4"


def _norm_facing(facing: Any) -> int:
    """Normalize horizontal facing direction to +1 (right) or -1 (left)."""
    f = _safe_float(facing, 1.0)
    return -1 if f < 0.0 else 1


def _safe_hex(color: Any, fallback: str = "#b83a2d") -> str:
    """Validate warm-crayon hex color string safely (reject pure black/white, neon RGB, cold cyan)."""
    s = str(color or "").strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return fallback
    r, g, b = int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)
    if max(r, g, b) <= 12 or min(r, g, b) >= 252:
        return fallback
    mx, mn = max(r, g, b) / 255.0, min(r, g, b) / 255.0
    d = mx - mn
    sat = 0.0 if mx == 0.0 else d / mx
    if sat >= 0.96 and mx >= 0.96:
        return fallback
    if d > 1e-6:
        if mx == r / 255.0:
            hue = (60.0 * (((g - b) / 255.0) / d)) % 360.0
        elif mx == g / 255.0:
            hue = 60.0 * (((b - r) / 255.0) / d + 2.0)
        else:
            hue = 60.0 * (((r - g) / 255.0) / d + 4.0)
        if 175.0 <= hue <= 205.0 and sat > 0.55:
            return fallback
    return s.lower()


# ============================================================================
# 1. TYPED DATACLASS & EXTENSIBLE CLOTH/HAIR/GARLAND MATERIAL REGISTRY
# ============================================================================


@dataclass(frozen=True)
class ClothMaterialSpec:
    """Physical and visual specification for a cloth, hair, or garland material.

    Required physical & palette fields:
    - mass: Relative fabric/strand weight (0.2 = featherweight silk, 2.5 = heavy garland).
    - stiffness: Bending resistance (0.1 = fluid silk, 0.9 = articulated garland).
    - air_drag: Aerodynamic coupling to wind & body velocity (0.2 - 1.6).
    - wave_speed: Traveling sinusoidal flutter frequency multiplier (0.4 - 2.5).
    - gravity_pull: Downward gravitational sag strength (0.2 - 2.0).
    - zari_border_col: Warm antique gold / accent border or rim highlight hex.
    - base_col: Primary warm crayon body color hex.
    - shadow_col: Deep warm fold-valley shadow color hex.
    """

    mass: float
    stiffness: float
    air_drag: float
    wave_speed: float
    gravity_pull: float
    zari_border_col: str
    base_col: str
    shadow_col: str
    highlight_col: str = "#efd79d"
    ink_col: str = "#2a1d3a"
    fringe_col: str = "#d89e38"
    accent_leaf_col: str = "#5b753a"
    description: str = ""
    category: str = "cloth"


_BUILTIN_CLOTH_MATERIALS: Dict[str, ClothMaterialSpec] = {
    "silk_sari_pallu": ClothMaterialSpec(
        mass=0.48,
        stiffness=0.22,
        air_drag=1.35,
        wave_speed=1.65,
        gravity_pull=0.58,
        zari_border_col="#d9a53b",
        base_col="#b83a2d",
        shadow_col="#762221",
        highlight_col="#e07454",
        ink_col="#2d1c2b",
        fringe_col="#deb048",
        description=(
            "Lightweight Banarasi crimson silk sari pallu with fluid S-curve "
            "ripples, whip-crack trailing tip, twin antique-gold zari borders, "
            "and delicate fluttering jhalar fringe tassels."
        ),
        category="cloth",
    ),
    "heavy_zari_drape": ClothMaterialSpec(
        mass=1.45,
        stiffness=0.62,
        air_drag=0.72,
        wave_speed=0.82,
        gravity_pull=1.38,
        zari_border_col="#e0b44a",
        base_col="#c67827",
        shadow_col="#7c4318",
        highlight_col="#e5ad5b",
        ink_col="#2e1e26",
        fringe_col="#cfa03e",
        description=(
            "Regal heavy brocade shawl/drape woven with dense zari threads; "
            "carries deep stately gravity sag, slower wave propagation, and "
            "pronounced sculpted fold creases."
        ),
        category="cloth",
    ),
    "cotton_uttariya": ClothMaterialSpec(
        mass=0.62,
        stiffness=0.36,
        air_drag=1.18,
        wave_speed=1.38,
        gravity_pull=0.74,
        zari_border_col="#c25e34",
        base_col="#e6d1a3",
        shadow_col="#b4925c",
        highlight_col="#f3e7cb",
        ink_col="#332324",
        fringe_col="#c96a3d",
        description=(
            "Breathable handloom khadi-cotton uttariya scarf in warm turmeric-"
            "ivory with terracotta-ochre woven edge bands and crisp airy "
            "billowing folds."
        ),
        category="cloth",
    ),
    "flowing_jata_hair": ClothMaterialSpec(
        mass=0.88,
        stiffness=0.44,
        air_drag=0.95,
        wave_speed=1.18,
        gravity_pull=1.02,
        zari_border_col="#a66f3e",
        base_col="#38252d",
        shadow_col="#231720",
        highlight_col="#c78c52",
        ink_col="#1e1522",
        fringe_col="#8c5a34",
        description=(
            "Multi-strand flowing locks and ascetic jata tresses with "
            "staggered tip inertia, tapering calligraphy tips, and warm "
            "sunlit bronze-amber rim highlights."
        ),
        category="hair",
    ),
    "marigold_mala_garland": ClothMaterialSpec(
        mass=1.85,
        stiffness=0.78,
        air_drag=0.46,
        wave_speed=0.68,
        gravity_pull=1.72,
        zari_border_col="#d8a23a",
        base_col="#d87826",
        shadow_col="#914217",
        highlight_col="#ecaa48",
        ink_col="#34201f",
        fringe_col="#c94b2d",
        accent_leaf_col="#5b753a",
        description=(
            "Articulated festive marigold and sacred tulsi garland swinging "
            "with heavy damped pendulum lag and secondary pendant tassel sway."
        ),
        category="garland",
    ),
}

CLOTH_MATERIALS: Dict[str, ClothMaterialSpec] = dict(_BUILTIN_CLOTH_MATERIALS)
_BUILTIN_NAMES = frozenset(_BUILTIN_CLOTH_MATERIALS.keys())


def register_cloth_material(
    name: str,
    spec: ClothMaterialSpec,
    overwrite: bool = False,
) -> ClothMaterialSpec:
    """Register a custom ClothMaterialSpec in CLOTH_MATERIALS.

    Raises ValueError if name is empty or already exists and overwrite is False,
    or TypeError if spec is not a ClothMaterialSpec.
    """
    key = str(name or "").strip().lower()
    if not key:
        raise ValueError("Material name must be a non-empty string.")
    if not isinstance(spec, ClothMaterialSpec):
        raise TypeError("spec must be an instance of ClothMaterialSpec.")
    if key in CLOTH_MATERIALS and not overwrite:
        raise ValueError(
            f"Cloth material '{key}' is already registered; pass overwrite=True to replace."
        )
    CLOTH_MATERIALS[key] = spec
    return spec


def unregister_cloth_material(name: str) -> bool:
    """Unregister a custom cloth material. Built-in presets are protected.

    Raises ValueError if attempting to unregister a built-in material.
    Returns True if a custom material was removed, False if not found.
    """
    key = str(name or "").strip().lower()
    if key in _BUILTIN_NAMES:
        raise ValueError(f"Cannot unregister built-in cloth material '{key}'.")
    return CLOTH_MATERIALS.pop(key, None) is not None


def list_cloth_materials() -> List[str]:
    """Return sorted list of all registered cloth/hair/garland material names."""
    return sorted(CLOTH_MATERIALS.keys())


def get_cloth_material(
    material: Union[str, ClothMaterialSpec] = "silk_sari_pallu",
) -> ClothMaterialSpec:
    """Resolve a material name or ClothMaterialSpec safely (fallback to silk_sari_pallu)."""
    if isinstance(material, ClothMaterialSpec):
        return material
    key = str(material or "silk_sari_pallu").strip().lower()
    return CLOTH_MATERIALS.get(key, CLOTH_MATERIALS["silk_sari_pallu"])


# ============================================================================
# 2. DETERMINISTIC MULTI-NODE SECONDARY-MOTION PHYSICS SOLVER
# ============================================================================


def solve_cloth_chain(
    anchor_xy: Tuple[float, float],
    length: float = 160.0,
    nodes: int = 9,
    material: Union[str, ClothMaterialSpec] = "silk_sari_pallu",
    phase: float = 0.5,
    velocity_xy: Tuple[float, float] = (0.0, 0.0),
    wind_xy: Tuple[float, float] = (1.0, 0.0),
    facing: int = 1,
) -> List[Tuple[float, float]]:
    """Deterministic, NaN/Inf-safe damped spring-wave cloth chain solver.

    Models:
    1. Trailing inertia lag opposite to anchor velocity_xy (strongest at tip).
    2. Traveling damped S-wave flutter & whip-crack tip follow-through on
       sudden acceleration/reversals.
    3. Material-weighted gravity sag (mass * gravity_pull) balanced against
       aerodynamic wind lift (air_drag).
    4. Exact inextensible segment-length projection so ribbons never stretch
       or collapse.

    Returns a list of `nodes` (x, y) tuples starting at `anchor_xy`.
    """
    ax, ay = _safe_xy(anchor_xy, (0.0, 0.0))
    total_len = _safe_float(length, 160.0, lo=4.0, hi=2400.0)
    n_nodes = _safe_int(nodes, 9, lo=2, hi=64)
    ph = _safe_float(phase, 0.5)
    vx, vy = _safe_xy(velocity_xy, (0.0, 0.0))
    wx, wy = _safe_xy(wind_xy, (1.0, 0.0))
    face = _norm_facing(facing)

    # Clamp extreme velocity/wind magnitudes so geometry stays bounded
    vx = _safe_float(vx, 0.0, lo=-40.0, hi=40.0)
    vy = _safe_float(vy, 0.0, lo=-40.0, hi=40.0)
    wx = _safe_float(wx, 1.0, lo=-12.0, hi=12.0)
    wy = _safe_float(wy, 0.0, lo=-12.0, hi=12.0)

    spec = get_cloth_material(material)
    mass = _safe_float(spec.mass, 0.7, lo=0.1, hi=5.0)
    stiff = _safe_float(spec.stiffness, 0.35, lo=0.05, hi=1.5)
    drag = _safe_float(spec.air_drag, 1.0, lo=0.05, hi=3.0)
    w_speed = _safe_float(_safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0), 1.2, lo=0.1, hi=4.0)
    grav = _safe_float(spec.gravity_pull, 0.8, lo=0.0, hi=4.0)

    seg_len = total_len / float(n_nodes - 1)

    # Primary trailing direction: behind the facing direction, pushed by wind
    # and dragged opposite to character velocity.
    aero_coupling = drag / (0.45 + 0.55 * mass)
    trail_x = (-float(face) * 0.65) + (wx * aero_coupling * 0.95) - (vx * aero_coupling * 0.24)
    trail_y = (grav * (0.45 + 0.35 * mass)) + (wy * aero_coupling * 0.55) - (vy * aero_coupling * 0.22)

    # Prevent degenerate zero vector
    t_mag = math.hypot(trail_x, trail_y)
    if t_mag < 1e-4:
        trail_x, trail_y = -float(face) * 0.85, 0.52
        t_mag = math.hypot(trail_x, trail_y)
    dir_x = trail_x / t_mag
    dir_y = trail_y / t_mag

    # Transverse normal vector for wave displacement
    perp_x = -dir_y
    perp_y = dir_x

    # Energy driving wave amplitude (wind + speed + baseline gentle breathing breeze)
    wind_mag = math.hypot(wx, wy)
    vel_mag = math.hypot(vx, vy)
    motion_energy = min(2.6, 0.32 + 0.52 * wind_mag + 0.14 * vel_mag)

    # Stiffness damps high-frequency ripple and tightens wave number
    flex = 1.0 / (0.55 + 1.15 * stiff)
    base_amp = total_len * 0.088 * flex * motion_energy
    wave_k = 3.2 + 2.4 * flex  # spatial frequency along chain

    # Whip-crack reversal pulse: sharpest near sudden stop / peak phase
    omega = ph * 2.0 * math.pi * w_speed

    raw_pts: List[Tuple[float, float]] = [(ax, ay)]
    for i in range(1, n_nodes):
        t = float(i) / float(n_nodes - 1)
        # Progressive lag: tip lags further behind anchor phase
        lag_theta = omega - t * wave_k * (0.85 + 0.25 * mass)
        # Primary traveling S-wave
        primary_wave = math.sin(lag_theta) * (t ** 1.15)
        # Secondary whip-crack harmonic concentrated near the free tip
        whip_wave = 0.34 * math.sin(2.0 * lag_theta - 0.65) * (t ** 2.05) * flex
        disp = base_amp * (primary_wave + whip_wave)

        # Gravity catenary sag increases down the length; eased slightly at high wind
        sag_scale = max(0.22, 1.0 - 0.18 * min(3.0, wind_mag + 0.2 * vel_mag))
        sag_y = total_len * 0.16 * grav * (0.45 + 0.35 * mass) * (t ** 1.45) * sag_scale

        # Subtle inertial horizontal stretch-back from velocity
        lag_x = -vx * (0.65 * aero_coupling) * (t ** 1.35) * (total_len / 160.0)
        lag_y = -vy * (0.55 * aero_coupling) * (t ** 1.35) * (total_len / 160.0)

        px = ax + dir_x * (t * total_len) + perp_x * disp + lag_x
        py = ay + dir_y * (t * total_len) + perp_y * disp + sag_y + lag_y
        raw_pts.append((px, py))

    # Forward inextensible constraint projection (guarantees exact segment lengths)
    pts: List[Tuple[float, float]] = [(ax, ay)]
    for i in range(1, n_nodes):
        prev_x, prev_y = pts[i - 1]
        cur_x, cur_y = raw_pts[i]
        dx = cur_x - prev_x
        dy = cur_y - prev_y
        dist = math.hypot(dx, dy)
        if dist < 1e-6 or not math.isfinite(dist):
            nx, ny = prev_x + dir_x * seg_len, prev_y + dir_y * seg_len
        else:
            nx = prev_x + (dx / dist) * seg_len
            ny = prev_y + (dy / dist) * seg_len
        pts.append((nx, ny))

    return pts


# ============================================================================
# 3. GEOMETRY & SMOOTH CURVE HELPERS
# ============================================================================


def _smooth_open_path(pts: Sequence[Tuple[float, float]]) -> str:
    """Build a smooth quadratic SVG path through a sequence of (x, y) points."""
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"
    if len(pts) == 2:
        return f"M {pts[0][0]:.2f},{pts[0][1]:.2f} L {pts[1][0]:.2f},{pts[1][1]:.2f}"
    parts = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        parts.append(f"Q {pts[i][0]:.2f},{pts[i][1]:.2f} {mx:.2f},{my:.2f}")
    parts.append(f"L {pts[-1][0]:.2f},{pts[-1][1]:.2f}")
    return " ".join(parts)


def _ribbon_polygon_path(
    top_pts: Sequence[Tuple[float, float]],
    bot_pts: Sequence[Tuple[float, float]],
) -> str:
    """Build a closed smooth SVG path tracing top_pts forward and bot_pts reversed."""
    if len(top_pts) < 2 or len(bot_pts) < 2:
        return ""
    rev_bot = list(reversed(bot_pts))
    parts = [f"M {top_pts[0][0]:.2f},{top_pts[0][1]:.2f}"]
    for i in range(1, len(top_pts) - 1):
        mx = 0.5 * (top_pts[i][0] + top_pts[i + 1][0])
        my = 0.5 * (top_pts[i][1] + top_pts[i + 1][1])
        parts.append(f"Q {top_pts[i][0]:.2f},{top_pts[i][1]:.2f} {mx:.2f},{my:.2f}")
    parts.append(f"L {top_pts[-1][0]:.2f},{top_pts[-1][1]:.2f}")
    parts.append(f"L {rev_bot[0][0]:.2f},{rev_bot[0][1]:.2f}")
    for i in range(1, len(rev_bot) - 1):
        mx = 0.5 * (rev_bot[i][0] + rev_bot[i + 1][0])
        my = 0.5 * (rev_bot[i][1] + rev_bot[i + 1][1])
        parts.append(f"Q {rev_bot[i][0]:.2f},{rev_bot[i][1]:.2f} {mx:.2f},{my:.2f}")
    parts.append(f"L {rev_bot[-1][0]:.2f},{rev_bot[-1][1]:.2f} Z")
    return " ".join(parts)


def _chain_normals(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Compute unit perpendicular normal at every node along a polyline chain."""
    n = len(pts)
    if n == 0:
        return []
    if n == 1:
        return [(0.0, -1.0)]
    norms: List[Tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            dx = pts[1][0] - pts[0][0]
            dy = pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx = pts[i][0] - pts[i - 1][0]
            dy = pts[i][1] - pts[i - 1][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        mag = math.hypot(dx, dy)
        if mag < 1e-6:
            norms.append((0.0, -1.0))
        else:
            norms.append((-dy / mag, dx / mag))
    return norms


# ============================================================================
# 4. HAND-DRAWN CLOTH RIBBON RENDERER (FOLDS + TWIN ZARI + JHALAR FRINGE)
# ============================================================================


def render_cloth_ribbon_svg(
    anchor_xy: Tuple[float, float],
    material: Union[str, ClothMaterialSpec] = "silk_sari_pallu",
    length: float = 180.0,
    width_px: float = 34.0,
    phase: float = 0.5,
    velocity_xy: Tuple[float, float] = (0.0, 0.0),
    wind_xy: Tuple[float, float] = (1.0, 0.0),
    facing: int = 1,
    view: str = "side",
    uid: Optional[str] = None,
) -> str:
    """Render a hand-drawn anime cloth ribbon (sari pallu, drape, or uttariya)
    with variable width, internal fold creases, twin golden zari borders, and
    fluttering jhalar fringe tassels.

    Supports 'front', '3/4', and 'side' camera views with foreshortening.
    Returns an SVG `<g>` fragment with self-contained `<defs>` gradients.
    """
    u = _resolve_uid(uid, "cloth")
    ax, ay = _safe_xy(anchor_xy, (0.0, 0.0))
    total_len = _safe_float(length, 180.0, lo=18.0, hi=1800.0)
    base_w = _safe_float(width_px, 34.0, lo=6.0, hi=260.0)
    ph = _safe_float(phase, 0.5)
    vx, vy = _safe_xy(velocity_xy, (0.0, 0.0))
    wx, wy = _safe_xy(wind_xy, (1.0, 0.0))
    face = _norm_facing(facing)
    vw = _norm_view(view)
    spec = get_cloth_material(material)

    # View-aware foreshortening & wind projection
    if vw == "front":
        eff_len = total_len * 0.78
        eff_w = base_w * 1.06
        eff_wind = (wx * 0.82 + 0.25 * float(face), wy + 0.28)
    elif vw == "3/4":
        eff_len = total_len * 0.92
        eff_w = base_w * 1.00
        eff_wind = (wx * 0.94, wy + 0.12)
    else:
        eff_len = total_len
        eff_w = base_w * 0.94
        eff_wind = (wx, wy)

    spine = solve_cloth_chain(
        anchor_xy=(ax, ay),
        length=eff_len,
        nodes=11,
        material=spec,
        phase=ph,
        velocity_xy=(vx, vy),
        wind_xy=eff_wind,
        facing=face,
    )
    norms = _chain_normals(spine)
    n = len(spine)

    # Variable-width ribbon envelope: gathered at anchor, billowing mid-belly,
    # graceful slight taper at trailing hem + subtle perspective pinch on turns
    top_edge: List[Tuple[float, float]] = []
    bot_edge: List[Tuple[float, float]] = []
    zari_top_inner: List[Tuple[float, float]] = []
    zari_bot_inner: List[Tuple[float, float]] = []
    crease_hi: List[Tuple[float, float]] = []
    crease_lo: List[Tuple[float, float]] = []

    zari_band_ratio = 0.19 if spec.category == "cloth" else 0.15

    for i, ((px, py), (nx, ny)) in enumerate(zip(spine, norms)):
        t = float(i) / float(n - 1)
        # Gathered at t=0 (0.62x), billows to 1.18x near t=0.58, settles to 0.92x at hem
        belly = 0.62 + 0.58 * math.sin(t * math.pi * 0.86) + 0.14 * t
        # Subtle twist-foreshortening modulation from wave phase
        _ws = _safe_float(_safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0), 1.0, lo=0.05, hi=10.0)
        twist = 1.0 - 0.14 * abs(math.sin(ph * 2.0 * math.pi * _ws - t * 3.8))
        half_w = 0.5 * eff_w * belly * twist

        top_edge.append((px + nx * half_w, py + ny * half_w))
        bot_edge.append((px - nx * half_w, py - ny * half_w))

        inner_w = half_w * (1.0 - zari_band_ratio * 2.0)
        zari_top_inner.append((px + nx * inner_w, py + ny * inner_w))
        zari_bot_inner.append((px - nx * inner_w, py - ny * inner_w))

        # Offset internal fold creases that weave slightly across the fabric
        fold_shift = 0.24 * math.sin(ph * 2.0 * math.pi * _ws - t * 4.5 + 0.4)
        crease_hi.append((px + nx * (half_w * (0.28 + fold_shift)), py + ny * (half_w * (0.28 + fold_shift))))
        crease_lo.append((px - nx * (half_w * (0.30 - fold_shift)), py - ny * (half_w * (0.30 - fold_shift))))

    body_d = _ribbon_polygon_path(top_edge, bot_edge)
    top_zari_d = _ribbon_polygon_path(top_edge, zari_top_inner)
    bot_zari_d = _ribbon_polygon_path(zari_bot_inner, bot_edge)
    crease_hi_d = _smooth_open_path(crease_hi[1:])
    crease_lo_d = _smooth_open_path(crease_lo[1:])
    mid_spine_d = _smooth_open_path(spine[1:-1])

    # Fluttering jhalar fringe tassels along the trailing hem (between top_edge[-1] and bot_edge[-1])
    tip_tx, tip_ty = top_edge[-1]
    tip_bx, tip_by = bot_edge[-1]
    prev_x, prev_y = spine[-2]
    end_x, end_y = spine[-1]
    t_dx = end_x - prev_x
    t_dy = end_y - prev_y
    t_mag = max(1e-4, math.hypot(t_dx, t_dy))
    t_ux, t_uy = t_dx / t_mag, t_dy / t_mag

    tassel_count = 6
    tassel_len = max(10.0, min(26.0, eff_w * 0.44))
    tassel_svg_parts: List[str] = []
    for k in range(tassel_count):
        frac = (k + 0.5) / float(tassel_count)
        sx = tip_tx + (tip_bx - tip_tx) * frac
        sy = tip_ty + (tip_by - tip_ty) * frac
        # Staggered flutter per tassel
        flutter = math.sin(ph * 2.0 * math.pi * _safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0) * 1.35 + k * 0.95) * 0.28
        cos_f, sin_f = math.cos(flutter), math.sin(flutter)
        dir_x = t_ux * cos_f - t_uy * sin_f
        dir_y = t_ux * sin_f + t_uy * cos_f + 0.16 * spec.gravity_pull
        d_mag = max(1e-4, math.hypot(dir_x, dir_y))
        dir_x, dir_y = dir_x / d_mag, dir_y / d_mag
        ex = sx + dir_x * tassel_len
        ey = sy + dir_y * tassel_len
        mx = 0.5 * (sx + ex) + (-dir_y) * (tassel_len * 0.14 * math.sin(ph * 6.28 + k))
        my = 0.5 * (sy + ey) + (dir_x) * (tassel_len * 0.14 * math.sin(ph * 6.28 + k))
        tassel_svg_parts.append(
            f'<path d="M {sx:.1f},{sy:.1f} Q {mx:.1f},{my:.1f} {ex:.1f},{ey:.1f}" '
            f'fill="none" stroke="{_safe_hex(spec.fringe_col, "#d89e38")}" '
            f'stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.1" '
            f'fill="{_safe_hex(spec.zari_border_col, "#d9a53b")}" '
            f'stroke="{_safe_hex(spec.ink_col, "#2a1d3a")}" stroke-width="0.9"/>'
        )

    # Woven zari dot motif along the borders
    zari_dots: List[str] = []
    for i in range(1, n - 1, 2):
        ztx = 0.5 * (top_edge[i][0] + zari_top_inner[i][0])
        zty = 0.5 * (top_edge[i][1] + zari_top_inner[i][1])
        zbx = 0.5 * (bot_edge[i][0] + zari_bot_inner[i][0])
        zby = 0.5 * (bot_edge[i][1] + zari_bot_inner[i][1])
        zari_dots.append(
            f'<circle cx="{ztx:.1f}" cy="{zty:.1f}" r="1.7" fill="{_safe_hex(spec.highlight_col, "#efd79d")}" fill-opacity="0.88"/>'
            f'<circle cx="{zbx:.1f}" cy="{zby:.1f}" r="1.7" fill="{_safe_hex(spec.highlight_col, "#efd79d")}" fill-opacity="0.88"/>'
        )

    base_col = _safe_hex(spec.base_col, "#b83a2d")
    shadow_col = _safe_hex(spec.shadow_col, "#762221")
    zari_col = _safe_hex(spec.zari_border_col, "#d9a53b")
    hi_col = _safe_hex(spec.highlight_col, "#efd79d")
    ink_col = _safe_hex(spec.ink_col, "#2a1d3a")

    return f"""<g id="{u}_cloth_ribbon" data-material="{_xml_escape(spec.category)}" data-view="{vw}">
  <defs>
    <linearGradient id="{u}_body_grad" x1="0%" y1="0%" x2="100%" y2="85%">
      <stop offset="0%" stop-color="{hi_col}"/>
      <stop offset="28%" stop-color="{base_col}"/>
      <stop offset="76%" stop-color="{base_col}"/>
      <stop offset="100%" stop-color="{shadow_col}"/>
    </linearGradient>
    <linearGradient id="{u}_zari_grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{hi_col}"/>
      <stop offset="45%" stop-color="{zari_col}"/>
      <stop offset="100%" stop-color="{shadow_col}"/>
    </linearGradient>
  </defs>
  <!-- Warm soft contact shadow under cloth -->
  <path d="{body_d}" transform="translate(3.5 6.0)" fill="{shadow_col}" fill-opacity="0.24"/>
  <!-- Fluttering jhalar fringe tassels -->
  <g id="{u}_jhalar_fringe">
    {"".join(tassel_svg_parts)}
  </g>
  <!-- Main hand-drawn cloth ribbon body -->
  <path d="{body_d}" fill="url(#{u}_body_grad)" stroke="{ink_col}" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"/>
  <!-- Twin golden zari edge borders -->
  <path d="{top_zari_d}" fill="url(#{u}_zari_grad)" fill-opacity="0.92" stroke="{ink_col}" stroke-width="1.2" stroke-linejoin="round"/>
  <path d="{bot_zari_d}" fill="url(#{u}_zari_grad)" fill-opacity="0.92" stroke="{ink_col}" stroke-width="1.2" stroke-linejoin="round"/>
  <!-- Woven zari shimmer dots -->
  <g id="{u}_zari_dots">{"".join(zari_dots)}</g>
  <!-- Internal Kyoto-Animation-style cloth tension fold creases -->
  <path d="{crease_lo_d}" fill="none" stroke="{shadow_col}" stroke-width="2.4" stroke-opacity="0.72" stroke-linecap="round"/>
  <path d="{crease_hi_d}" fill="none" stroke="{hi_col}" stroke-width="1.9" stroke-opacity="0.76" stroke-linecap="round"/>
  <path d="{mid_spine_d}" fill="none" stroke="{shadow_col}" stroke-width="1.3" stroke-opacity="0.45" stroke-dasharray="10 7" stroke-linecap="round"/>
  <!-- Hemline cross-stitch zari bar -->
  <line x1="{tip_tx:.1f}" y1="{tip_ty:.1f}" x2="{tip_bx:.1f}" y2="{tip_by:.1f}" stroke="{zari_col}" stroke-width="4.2" stroke-linecap="round"/>
  <line x1="{tip_tx:.1f}" y1="{tip_ty:.1f}" x2="{tip_bx:.1f}" y2="{tip_by:.1f}" stroke="{ink_col}" stroke-width="1.3" stroke-linecap="round"/>
</g>"""


# ============================================================================
# 5. MULTI-STRAND HAIR / JATA INERTIA RENDERER
# ============================================================================


def render_hair_inertia_svg(
    anchor_xy: Tuple[float, float],
    material: Union[str, ClothMaterialSpec] = "flowing_jata_hair",
    strands: int = 5,
    length: float = 150.0,
    phase: float = 0.5,
    velocity_xy: Tuple[float, float] = (0.0, 0.0),
    wind_xy: Tuple[float, float] = (1.0, 0.0),
    facing: int = 1,
    view: str = "3/4",
    uid: Optional[str] = None,
) -> str:
    """Render multi-strand tapered anime hair / ascetic jata locks with
    staggered tip inertia and warm sunlit rim highlights.

    Supports 'front', '3/4', and 'side' views.
    """
    u = _resolve_uid(uid, "hair")
    ax, ay = _safe_xy(anchor_xy, (0.0, 0.0))
    n_strands = _safe_int(strands, 5, lo=1, hi=18)
    base_len = _safe_float(length, 150.0, lo=20.0, hi=1400.0)
    ph = _safe_float(phase, 0.5)
    vx, vy = _safe_xy(velocity_xy, (0.0, 0.0))
    wx, wy = _safe_xy(wind_xy, (1.0, 0.0))
    face = _norm_facing(facing)
    vw = _norm_view(view)
    spec = get_cloth_material(material)

    base_col = _safe_hex(spec.base_col, "#38252d")
    shadow_col = _safe_hex(spec.shadow_col, "#231720")
    rim_col = _safe_hex(spec.zari_border_col, "#a66f3e")
    hi_col = _safe_hex(spec.highlight_col, "#c78c52")
    ink_col = _safe_hex(spec.ink_col, "#1e1522")

    strand_layers: List[str] = []

    for s in range(n_strands):
        # Center-normalized index in [-1, 1]
        u_idx = 0.0 if n_strands == 1 else (2.0 * s / float(n_strands - 1) - 1.0)
        # Staggered root offset, length, phase lag, and width per lock
        if vw == "front":
            root_dx = u_idx * 24.0
            root_dy = abs(u_idx) * 6.0
            s_face = -1 if u_idx >= 0 else 1
            s_wind = (wx * 0.85 + u_idx * 0.45, wy + 0.35)
            s_len = base_len * (0.94 - 0.14 * abs(u_idx))
        elif vw == "3/4":
            root_dx = u_idx * 14.0 - float(face) * 5.0
            root_dy = u_idx * 7.5
            s_face = face
            s_wind = (wx * 0.96, wy + u_idx * 0.24)
            s_len = base_len * (1.02 - 0.16 * abs(u_idx))
        else:
            root_dx = -float(face) * (3.0 + abs(u_idx) * 6.0)
            root_dy = u_idx * 11.0
            s_face = face
            s_wind = (wx, wy + u_idx * 0.28)
            s_len = base_len * (1.05 - 0.18 * abs(u_idx))

        # Staggered tip inertia phase offset (outer/lighter wisps lag more)
        stagger_phase = ph - 0.075 * s
        strand_spec = ClothMaterialSpec(
            mass=max(0.25, spec.mass * (0.84 + 0.16 * (1.0 - abs(u_idx)))),
            stiffness=max(0.12, spec.stiffness * (0.85 + 0.22 * (1.0 - abs(u_idx)))),
            air_drag=spec.air_drag * (0.92 + 0.22 * abs(u_idx)),
            wave_speed=_safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0) * (0.94 + 0.14 * (s % 3) * 0.5),
            gravity_pull=spec.gravity_pull,
            zari_border_col=rim_col,
            base_col=base_col,
            shadow_col=shadow_col,
            highlight_col=hi_col,
            ink_col=ink_col,
            category="hair",
        )

        spine = solve_cloth_chain(
            anchor_xy=(ax + root_dx, ay + root_dy),
            length=s_len,
            nodes=9,
            material=strand_spec,
            phase=stagger_phase,
            velocity_xy=(vx, vy),
            wind_xy=s_wind,
            facing=s_face,
        )
        norms = _chain_normals(spine)
        n = len(spine)

        # Tapered calligraphy lock width: full at root, pinches smoothly to razor tip
        root_w = max(8.0, min(26.0, base_len * 0.135)) * (1.05 - 0.25 * abs(u_idx))
        top_edge: List[Tuple[float, float]] = []
        bot_edge: List[Tuple[float, float]] = []
        rim_pts: List[Tuple[float, float]] = []

        for i, ((px, py), (nx, ny)) in enumerate(zip(spine, norms)):
            t = float(i) / float(n - 1)
            # Thick root, gentle swell at t=0.18, tapering smoothly to 0 at t=1.0
            taper = ((1.0 - t) ** 1.28) * (1.0 + 0.28 * math.sin(t * math.pi))
            hw = 0.5 * root_w * taper
            top_edge.append((px + nx * hw, py + ny * hw))
            bot_edge.append((px - nx * hw, py - ny * hw))
            if 0 < i < n - 1:
                rim_pts.append((px + nx * (hw * 0.62), py + ny * (hw * 0.62)))

        lock_d = _ribbon_polygon_path(top_edge, bot_edge)
        rim_d = _smooth_open_path(rim_pts)
        inner_d = _smooth_open_path(spine[1:-1])

        # Back locks use deeper shadow fill; foreground locks show richer warm tone
        is_back = (s < max(1, n_strands // 2))
        fill_col = shadow_col if is_back else f"url(#{u}_hair_grad)"
        rim_opacity = 0.45 if is_back else 0.82

        strand_layers.append(
            f'<g id="{u}_strand_{s}">'
            f'<path d="{lock_d}" fill="{fill_col}" stroke="{ink_col}" '
            f'stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{inner_d}" fill="none" stroke="{shadow_col}" '
            f'stroke-width="1.4" stroke-opacity="0.58" stroke-linecap="round"/>'
            f'<path d="{rim_d}" fill="none" stroke="{hi_col}" '
            f'stroke-width="2.0" stroke-opacity="{rim_opacity:.2f}" stroke-linecap="round"/>'
            f"</g>"
        )

    return f"""<g id="{u}_hair_inertia" data-strands="{n_strands}" data-view="{vw}">
  <defs>
    <linearGradient id="{u}_hair_grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{rim_col}"/>
      <stop offset="22%" stop-color="{base_col}"/>
      <stop offset="85%" stop-color="{base_col}"/>
      <stop offset="100%" stop-color="{shadow_col}"/>
    </linearGradient>
  </defs>
  {"".join(strand_layers)}
</g>"""


# ============================================================================
# 6. ARTICULATED MARIGOLD / TULSI GARLAND PENDULUM RENDERER
# ============================================================================


def render_garland_pendulum_svg(
    neck_xy: Tuple[float, float],
    material: Union[str, ClothMaterialSpec] = "marigold_mala_garland",
    phase: float = 0.5,
    accel_x: float = 0.0,
    scale: float = 1.0,
    view: str = "front",
    uid: Optional[str] = None,
) -> str:
    """Render an articulated marigold/tulsi garland (*pushpa-mala*) swinging
    with damped pendulum lag driven by `phase` and horizontal `accel_x`.

    Adapts geometry across 'front', '3/4', and 'side' views.
    """
    u = _resolve_uid(uid, "mala")
    nx, ny = _safe_xy(neck_xy, (0.0, 0.0))
    ph = _safe_float(phase, 0.5)
    ax_val = _safe_float(accel_x, 0.0, lo=-25.0, hi=25.0)
    sc = _safe_float(scale, 1.0, lo=0.25, hi=4.0)
    vw = _norm_view(view)
    spec = get_cloth_material(material)

    base_col = _safe_hex(spec.base_col, "#d87826")
    shadow_col = _safe_hex(spec.shadow_col, "#914217")
    gold_col = _safe_hex(spec.zari_border_col, "#d8a23a")
    hi_col = _safe_hex(spec.highlight_col, "#ecaa48")
    ink_col = _safe_hex(spec.ink_col, "#34201f")
    leaf_col = _safe_hex(spec.accent_leaf_col, "#5b753a")
    pendant_col = _safe_hex(spec.fringe_col, "#c94b2d")

    # Damped pendulum angle: lags behind horizontal acceleration + gentle swing
    _mass = max(0.05, _safe_float(spec.mass, 1.0, lo=0.05, hi=20.0))
    gravity_restore = max(0.4, _safe_float(spec.gravity_pull, 1.0, lo=0.4, hi=20.0))
    inertia_rad = math.atan2(-ax_val * 0.14 * _mass, 1.6 * gravity_restore)
    swing_rad = math.sin(ph * 2.0 * math.pi * _safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0)) * (0.24 / math.sqrt(_mass))
    pendulum_rad = max(-0.68, min(0.68, inertia_rad + swing_rad))

    # View-specific collar half-span & loop drop depth
    if vw == "front":
        half_span = 36.0 * sc
        drop_len = 112.0 * sc
        asym_shift = 0.0
    elif vw == "3/4":
        half_span = 29.0 * sc
        drop_len = 114.0 * sc
        asym_shift = 7.0 * sc
    else:
        half_span = 14.0 * sc
        drop_len = 116.0 * sc
        asym_shift = 12.0 * sc

    # Sample U-loop catenary in local garland space, then apply progressive pendulum swing
    n_beads = 15
    beads: List[Tuple[float, float, float]] = []  # (x, y, s in [-1, 1])
    for i in range(n_beads):
        s = -1.0 + 2.0 * float(i) / float(n_beads - 1)  # -1 = left neck, 0 = bottom, +1 = right neck
        depth_weight = 1.0 - (s * s)  # 0 at collar pins, 1 at lowest apex
        local_x = s * half_span + asym_shift * depth_weight
        local_y = drop_len * (depth_weight ** 0.82)

        # Rotate around collar midpoint proportional to depth_weight (flexible chain)
        ang = pendulum_rad * (0.25 + 0.85 * depth_weight)
        rx = local_x * math.cos(ang) - local_y * math.sin(ang)
        ry = local_x * math.sin(ang) + local_y * math.cos(ang)
        beads.append((nx + rx, ny + ry, s))

    thread_d = _smooth_open_path([(bx, by) for bx, by, _ in beads])

    # Render alternating marigold blossoms & tulsi leaves (back-to-front by y)
    blossom_parts: List[str] = []
    leaf_parts: List[str] = []
    r_base = 8.4 * sc

    for idx, (bx, by, s) in enumerate(beads):
        depth_w = 1.0 - s * s
        r = r_base * (0.76 + 0.34 * depth_w)
        # Sacred tulsi leaf pairs tucked between marigold blossoms
        if idx % 2 == 1:
            leaf_ang = (pendulum_rad * 57.3) + (28.0 if s < 0 else -28.0)
            leaf_parts.append(
                f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{r * 1.12:.1f}" ry="{r * 0.56:.1f}" '
                f'transform="rotate({leaf_ang:.1f} {bx:.1f} {by:.1f})" '
                f'fill="{leaf_col}" stroke="{ink_col}" stroke-width="{1.5 * sc:.1f}"/>'
            )

        # Warm marigold blossom with scalloped petal cluster + warm highlight
        blossom_col = base_col if idx % 3 != 0 else hi_col
        blossom_parts.append(
            f'<g id="{u}_flower_{idx}">'
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="{blossom_col}" '
            f'stroke="{ink_col}" stroke-width="{1.8 * sc:.1f}"/>'
            f'<circle cx="{bx - r * 0.22:.1f}" cy="{by - r * 0.24:.1f}" r="{r * 0.42:.1f}" '
            f'fill="{hi_col}" fill-opacity="0.72"/>'
            f'<circle cx="{bx + r * 0.14:.1f}" cy="{by + r * 0.16:.1f}" r="{r * 0.30:.1f}" '
            f'fill="{shadow_col}" fill-opacity="0.68"/>'
            f"</g>"
        )

    # Central hanging flower pendant & golden tassel at the bottom apex with extra lag
    apex_x, apex_y, _ = beads[n_beads // 2]
    pendant_lag = pendulum_rad * 1.38 + math.sin(ph * 2.0 * math.pi * _safe_float(spec.wave_speed, 1.0, lo=0.05, hi=10.0) - 0.8) * 0.16
    p_len = 24.0 * sc
    px_end = apex_x - math.sin(pendant_lag) * p_len
    py_end = apex_y + math.cos(pendant_lag) * p_len
    px_mid = 0.5 * (apex_x + px_end)
    py_mid = 0.5 * (apex_y + py_end)

    pendant_svg = (
        f'<g id="{u}_pendant">'
        f'<line x1="{apex_x:.1f}" y1="{apex_y:.1f}" x2="{px_end:.1f}" y2="{py_end:.1f}" '
        f'stroke="{gold_col}" stroke-width="{3.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<circle cx="{px_mid:.1f}" cy="{py_mid:.1f}" r="{6.2 * sc:.1f}" '
        f'fill="{pendant_col}" stroke="{ink_col}" stroke-width="{1.8 * sc:.1f}"/>'
        f'<circle cx="{px_end:.1f}" cy="{py_end:.1f}" r="{4.2 * sc:.1f}" '
        f'fill="{gold_col}" stroke="{ink_col}" stroke-width="{1.5 * sc:.1f}"/>'
        f"</g>"
    )

    return f"""<g id="{u}_garland_pendulum" data-view="{vw}">
  <!-- Soft contact shadow -->
  <path d="{thread_d}" transform="translate({2.5 * sc:.1f} {4.5 * sc:.1f})"
        fill="none" stroke="{shadow_col}" stroke-width="{r_base * 1.65:.1f}"
        stroke-opacity="0.18" stroke-linecap="round"/>
  <!-- Braided golden thread -->
  <path d="{thread_d}" fill="none" stroke="{gold_col}" stroke-width="{3.2 * sc:.1f}" stroke-linecap="round"/>
  <!-- Sacred tulsi leaves -->
  <g id="{u}_tulsi_leaves">{"".join(leaf_parts)}</g>
  <!-- Articulated marigold blossoms -->
  <g id="{u}_marigolds">{"".join(blossom_parts)}</g>
  <!-- Central hanging pendant tassel -->
  {pendant_svg}
</g>"""


# ============================================================================
# 7. CANON CHARACTER HELPER & STANDALONE 1280x720 SHOWCASE FRAME
# ============================================================================


def _render_canon_anchor_figure(
    canon: str,
    view: str,
    cx: float,
    gy: float,
    fig_scale: float,
    phase: float,
    uid: str,
) -> Tuple[str, Dict[str, Tuple[float, float]]]:
    """Render a kit canon character (e.g., durga, shiva, rama, krishna, hanuman)
    or a rich warm-crayon storybook fallback, returning (svg_str, anchor_points).
    """
    name = str(canon or "durga").strip().lower()
    vw = _norm_view(view)

    # Subtle dynamic motion sway (stride/wind lean)
    bob_y = math.sin(phase * 2.0 * math.pi) * (4.5 * (fig_scale / 0.34))
    sway_x = math.sin(phase * 2.0 * math.pi - 0.3) * 8.0
    sway_deg = math.sin(phase * 2.0 * math.pi + 0.4) * 1.15

    # Anchor coordinates aligned to crayon_human.Figure.place(cx, gy, fig_scale),
    # where local (540, 745) maps to (cx, gy) near the upper chest/shoulders.
    s = fig_scale
    if vw == "front":
        anchors = {
            "shoulder": (cx + sway_x - 78.0 * s, gy + bob_y + 155.0 * s),
            "hair": (cx + sway_x - 18.0 * s, gy + bob_y - 30.0 * s),
            "neck": (cx + sway_x, gy + bob_y + 115.0 * s),
        }
    elif vw == "side":
        anchors = {
            "shoulder": (cx + sway_x - 26.0 * s, gy + bob_y + 152.0 * s),
            "hair": (cx + sway_x - 42.0 * s, gy + bob_y - 25.0 * s),
            "neck": (cx + sway_x + 10.0 * s, gy + bob_y + 112.0 * s),
        }
    else:
        anchors = {
            "shoulder": (cx + sway_x - 62.0 * s, gy + bob_y + 155.0 * s),
            "hair": (cx + sway_x - 28.0 * s, gy + bob_y - 28.0 * s),
            "neck": (cx + sway_x + 4.0 * s, gy + bob_y + 115.0 * s),
        }

    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_devi", "myth_gods", "myth_cast", "myth_indra", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, name, None)
            if callable(fn):
                builder = fn
                break
        except Exception:
            continue

    if builder is not None:
        for kwargs in (
            {"uid": f"{uid}_fig", "em": "calm", "view": vw, "facing": 1},
            {"uid": f"{uid}_fig", "view": vw},
            {"uid": f"{uid}_fig"},
        ):
            try:
                fig = builder(**kwargs)
                if hasattr(fig, "place") and hasattr(fig, "svg"):
                    placed = fig.place(cx + sway_x, gy + bob_y, fig_scale).svg()
                    svg_out = (
                        f'<g id="{uid}_canon_wrap" '
                        f'transform="rotate({sway_deg:.2f} {cx + sway_x:.1f} {gy + 80.0:.1f})">'
                        f"{placed}</g>"
                    )
                    return (svg_out, anchors)
            except Exception:
                continue

    # Warm-crayon storybook fallback deity silhouette
    r = 66.0 * (fig_scale / 0.34)
    fallback_svg = f"""<g id="{uid}_fallback_canon" transform="translate({cx + sway_x:.1f} {gy + bob_y - 95.0:.1f}) rotate({sway_deg:.2f})">
  <circle cx="0" cy="{-r * 0.95:.1f}" r="{r * 1.05:.1f}" fill="#f1d382" fill-opacity="0.34" stroke="#bd812c" stroke-width="2.2"/>
  <path d="M {-r * 0.88:.1f},{r * 2.15:.1f} Q {-r * 0.96:.1f},{r * 0.15:.1f} 0,{-r * 0.08:.1f} Q {r * 0.96:.1f},{r * 0.15:.1f} {r * 0.88:.1f},{r * 2.15:.1f} Z"
        fill="#d66838" stroke="#2d1c2b" stroke-width="3.8" stroke-linejoin="round"/>
  <circle cx="0" cy="{-r * 0.65:.1f}" r="{r * 0.44:.1f}" fill="#e7b68a" stroke="#2d1c2b" stroke-width="3.4"/>
  <path d="M {-r * 0.38:.1f},{-r * 1.02:.1f} L 0,{-r * 1.82:.1f} L {r * 0.38:.1f},{-r * 1.02:.1f} Z"
        fill="#dfb148" stroke="#2d1c2b" stroke-width="3.0" stroke-linejoin="round"/>
</g>"""
    return (fallback_svg, anchors)


def _render_wind_ribbons_svg(
    width: float,
    height: float,
    phase: float,
    wind_xy: Tuple[float, float],
    uid: str,
) -> str:
    """Render subtle warm-parchment Studio Ghibli wind-gust lines across the sky."""
    wx, wy = wind_xy
    wind_dir = -1.0 if wx < 0 else 1.0
    parts: List[str] = []
    for k in range(5):
        y_base = height * (0.18 + 0.14 * k)
        scroll = ((phase * 1.4 + k * 0.23) % 1.0)
        x0 = width * (0.06 + 0.62 * scroll) if wind_dir > 0 else width * (0.94 - 0.62 * scroll)
        span = 115.0 + 38.0 * (k % 3)
        x1 = x0 + wind_dir * span
        yc = y_base + math.sin(phase * 6.28 + k * 1.3) * 14.0
        parts.append(
            f'<path d="M {x0:.1f},{y_base:.1f} Q {0.5 * (x0 + x1):.1f},{yc:.1f} {x1:.1f},{y_base + wy * 16.0:.1f}" '
            f'fill="none" stroke="#d8c39b" stroke-width="2.2" stroke-opacity="0.52" stroke-linecap="round"/>'
        )
    return f'<g id="{uid}_wind_ribbons">{"".join(parts)}</g>'


def cloth_hair_physics_frame(
    material: Union[str, ClothMaterialSpec] = "silk_sari_pallu",
    canon: str = "durga",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone SVG showcase frame demonstrating cloth
    tension, garment drag, hair inertia, or garland pendulum secondary motion.

    Embeds `crayon_human.DEFS` cleanly inside `<defs>` so `#crayon` is always
    valid. All IDs are unique per call, all labels are XML-escaped, and all
    elements stay safely inside frame borders.
    """
    u = _resolve_uid(uid, "achp_frame")
    w = _safe_int(width, 1280, lo=320, hi=3840)
    h = _safe_int(height, 720, lo=240, hi=2160)
    ph = _safe_float(phase, 0.5)
    vw = _norm_view(view)
    bg_col = _safe_hex(bg, "#f4ead6")

    mat_name = material if isinstance(material, str) else "custom_material"
    spec = get_cloth_material(material)

    # Dynamic motion profile across phase: surge -> whip-stop -> settle
    vel_x = math.cos(ph * 2.0 * math.pi) * 6.2
    vel_y = math.sin(ph * 4.0 * math.pi) * 1.4
    accel_x = -math.sin(ph * 2.0 * math.pi) * 9.5
    wind_x = -1.65 - 0.55 * math.sin(ph * 2.0 * math.pi)
    wind_y = -0.18 + 0.14 * math.cos(ph * 2.0 * math.pi)

    cx = w * 0.60 if spec.category == "cloth" else w * 0.54
    gy = h * 0.58
    fig_scale = 0.42 * (h / 720.0)

    canon_svg, anchors = _render_canon_anchor_figure(
        canon=canon,
        view=vw,
        cx=cx,
        gy=gy,
        fig_scale=fig_scale,
        phase=ph,
        uid=u,
    )

    # Build primary & companion physics layers based on material category
    back_fx_svg = ""
    front_fx_svg = ""

    if spec.category == "hair":
        back_fx_svg = render_hair_inertia_svg(
            anchor_xy=anchors["hair"],
            material=spec,
            strands=7,
            length=235.0 * (w / 1280.0),
            phase=ph,
            velocity_xy=(vel_x, vel_y),
            wind_xy=(wind_x, wind_y),
            facing=1,
            view=vw,
            uid=f"{u}_hair_main",
        )
        # Subtle secondary cotton scarf for layered depth
        front_fx_svg = render_cloth_ribbon_svg(
            anchor_xy=(anchors["shoulder"][0] - 8.0, anchors["shoulder"][1] + 18.0),
            material="cotton_uttariya",
            length=190.0 * (w / 1280.0),
            width_px=26.0 * (h / 720.0),
            phase=ph - 0.08,
            velocity_xy=(vel_x, vel_y),
            wind_xy=(wind_x, wind_y),
            facing=1,
            view=vw,
            uid=f"{u}_scarf_comp",
        )
    elif spec.category == "garland":
        # Background wind-blown hair for motion context
        back_fx_svg = render_hair_inertia_svg(
            anchor_xy=anchors["hair"],
            material="flowing_jata_hair",
            strands=5,
            length=175.0 * (w / 1280.0),
            phase=ph,
            velocity_xy=(vel_x, vel_y),
            wind_xy=(wind_x, wind_y),
            facing=1,
            view=vw,
            uid=f"{u}_hair_bg",
        )
        front_fx_svg = render_garland_pendulum_svg(
            neck_xy=anchors["neck"],
            material=spec,
            phase=ph,
            accel_x=accel_x,
            scale=0.92 * (h / 720.0),
            view=vw,
            uid=f"{u}_garland_main",
        )
    else:
        # Cloth ribbon (silk_sari_pallu, heavy_zari_drape, cotton_uttariya, or custom)
        back_fx_svg = render_hair_inertia_svg(
            anchor_xy=anchors["hair"],
            material="flowing_jata_hair",
            strands=5,
            length=185.0 * (w / 1280.0),
            phase=ph - 0.06,
            velocity_xy=(vel_x, vel_y),
            wind_xy=(wind_x, wind_y),
            facing=1,
            view=vw,
            uid=f"{u}_hair_bg",
        )
        front_fx_svg = render_cloth_ribbon_svg(
            anchor_xy=anchors["shoulder"],
            material=spec,
            length=295.0 * (w / 1280.0),
            width_px=52.0 * (h / 720.0),
            phase=ph,
            velocity_xy=(vel_x, vel_y),
            wind_xy=(wind_x, wind_y),
            facing=1,
            view=vw,
            uid=f"{u}_ribbon_main",
        )

    wind_svg = _render_wind_ribbons_svg(float(w), float(h), ph, (wind_x, wind_y), u)

    crayon_defs = _ch.DEFS if (_ch is not None and hasattr(_ch, "DEFS")) else ""

    # XML-escaped HUD title badge safely inset from borders
    title_label = _xml_escape(f"{mat_name.replace('_', ' ').title()}  •  {vw.upper()} View")
    meta_label = _xml_escape(
        f"mass={spec.mass:.2f}  stiff={spec.stiffness:.2f}  drag={spec.air_drag:.2f}  "
        f"grav={spec.gravity_pull:.2f}  phase={ph:.2f}"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {crayon_defs}
    <linearGradient id="{u}_sky_grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f7ecd4"/>
      <stop offset="58%" stop-color="{bg_col}"/>
      <stop offset="100%" stop-color="#e4cfa8"/>
    </linearGradient>
    <radialGradient id="{u}_sun_glow" cx="78%" cy="22%" r="42%">
      <stop offset="0%" stop-color="#f6e2ae" stop-opacity="0.88"/>
      <stop offset="60%" stop-color="#ebd09a" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#e4cfa8" stop-opacity="0.0"/>
    </radialGradient>
    <clipPath id="{u}_frame_clip">
      <rect x="0" y="0" width="{w}" height="{h}"/>
    </clipPath>
  </defs>
  <g id="{u}_scene_root" clip-path="url(#{u}_frame_clip)">
    <!-- Warm parchment backdrop & golden afternoon sun -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_sky_grad)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_sun_glow)"/>

    <!-- Distant warm sandstone temple horizon & courtyard ground -->
    <path d="M 0,{h * 0.72:.1f} Q {w * 0.25:.1f},{h * 0.67:.1f} {w * 0.52:.1f},{h * 0.71:.1f} T {w},{h * 0.70:.1f} L {w},{h} L 0,{h} Z"
          fill="#d9be92" stroke="#9e7d52" stroke-width="2.0"/>
    <ellipse cx="{cx:.1f}" cy="{h * 0.87:.1f}" rx="{w * 0.14:.1f}" ry="{h * 0.032:.1f}"
             fill="#8f6c45" fill-opacity="0.28"/>

    <!-- Subtle Ghibli wind-gust lines -->
    {wind_svg}

    <!-- Secondary motion behind figure (flowing hair/jata) -->
    <g filter="url(#crayon)">{back_fx_svg}</g>

    <!-- Canon deity figure -->
    {canon_svg}

    <!-- Primary foreground cloth ribbon or garland pendulum -->
    <g filter="url(#crayon)">{front_fx_svg}</g>

    <!-- Safe inset warm-parchment metadata badge -->
    <g id="{u}_hud_badge" transform="translate({16.0 * (w / 1280.0) + 6.0:.1f} {14.0 * (h / 720.0) + 6.0:.1f}) scale({max(0.64, w / 1280.0):.3f})">
      <rect x="0" y="0" width="448" height="62" rx="12" ry="12"
            fill="#f7ecd4" fill-opacity="0.92" stroke="#8a6235" stroke-width="2.2"/>
      <text x="16" y="27" font-family="Georgia, serif" font-size="18" font-weight="bold" fill="#2d1c2b">{title_label}</text>
      <text x="16" y="48" font-family="monospace" font-size="12.5" fill="#5e3e27">{meta_label}</text>
    </g>
  </g>
</svg>"""


# ============================================================================
# 8. STRUCTURED USAGE NOTES
# ============================================================================


USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_cloth_hair_physics",
    "version": KIT_VERSION,
    "palette_contract": (
        "Strictly warm grainy Crayon Shin-chan / Indian storybook palette: "
        "zero pure-black hex, zero pure-white hex, zero neon RGB, zero cold cyan "
        "(H 175-205 deg S>0.55). Uses warm plum/espresso inks, antique gold zari, "
        "vermilion silk, handloom turmeric-ivory cotton, and festive marigold."
    ),
    "when_to_use": [
        "Adding Kyoto Animation / Ghibli / Ufotable secondary-motion life to sari pallus, uttariya scarves, royal brocade drapes, ascetic jata hair, and marigold garlands.",
        "Communicating sudden velocity changes, dramatic halts, leaps, wind gusts, and chariot/vahana speed via realistic inertia lag and whip-crack tip follow-through.",
        "Rendering layered front, 3/4, and side deity shots where cloth and hair must wrap and trail consistently across camera angles.",
        "Building custom regional textiles (e.g., Banarasi brocade, Kerala kasavu, ochre ascetic robes) via register_cloth_material().",
    ],
    "avoid_when": [
        "Rigid architectural props, stone statues, or metal armor plates that should not deform with wind or wave flutter.",
        "Ultra-tight eye/lip micro-acting extreme close-ups where shoulders, neck garlands, and trailing cloth hems are completely off-frame.",
        "Single-frame impact whiteout/flash cuts where fine zari borders and jhalar fringe tassels cannot read.",
    ],
    "how_to_extend": (
        "Instantiate ClothMaterialSpec(mass=..., stiffness=..., air_drag=..., "
        "wave_speed=..., gravity_pull=..., zari_border_col=..., base_col=..., "
        "shadow_col=...) and register it with register_cloth_material('my_fabric', spec). "
        "Call solve_cloth_chain() for raw node coordinates, or compose "
        "render_cloth_ribbon_svg(), render_hair_inertia_svg(), and "
        "render_garland_pendulum_svg() inside scene_composer or standalone frames. "
        "Use unregister_cloth_material('my_fabric') to remove temporary custom presets "
        "(built-in presets are protected)."
    ),
    "recommended_views": {
        "silk_sari_pallu": ["side", "3/4", "front"],
        "heavy_zari_drape": ["3/4", "front", "side"],
        "cotton_uttariya": ["side", "3/4", "front"],
        "flowing_jata_hair": ["3/4", "side", "front"],
        "marigold_mala_garland": ["front", "3/4", "side"],
    },
    "recommended_sfx": {
        "silk_sari_pallu": ["page_turn_rustle", "petal_wind_chime"],
        "heavy_zari_drape": ["scroll_unroll", "page_turn_rustle"],
        "cotton_uttariya": ["page_turn_rustle", "blade_slash_whoosh"],
        "flowing_jata_hair": ["blade_slash_whoosh", "petal_wind_chime"],
        "marigold_mala_garland": ["petal_wind_chime", "temple_bell_ghanta"],
    },
    "presets": {k: v.description for k, v in _BUILTIN_CLOTH_MATERIALS.items()},
    "functions": [
        "register_cloth_material",
        "unregister_cloth_material",
        "list_cloth_materials",
        "get_cloth_material",
        "solve_cloth_chain",
        "render_cloth_ribbon_svg",
        "render_hair_inertia_svg",
        "render_garland_pendulum_svg",
        "cloth_hair_physics_frame",
    ],
}

__all__ = [
    "KIT_VERSION",
    "ClothMaterialSpec",
    "CLOTH_MATERIALS",
    "register_cloth_material",
    "unregister_cloth_material",
    "list_cloth_materials",
    "get_cloth_material",
    "solve_cloth_chain",
    "render_cloth_ribbon_svg",
    "render_hair_inertia_svg",
    "render_garland_pendulum_svg",
    "cloth_hair_physics_frame",
    "USAGE_NOTES",
]
