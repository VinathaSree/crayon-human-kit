"""combat_front_fx.py — Front-View Multi-Arm & Close-Quarters Perspective Combat VFX Library.

Authentic warm grainy Shin-chan crayon / Indian folk-art perspective combat visual effects
designed for front-facing and three-quarter-facing camera angles in `kit_v44.0.0`.

Eight signature front-camera VFX primitives (all returning valid SVG `<g>` fragments
with unique gradient IDs, NaN/Inf phase safety, clean zero-clip framing, and 100% warm
crayon palette compliance):
  1. `front_slash_arc(cx, cy, phase=0.5, angle=-30, scale=1.0, color="#e8a838", accent="#f2dfc0")`
     Sweeping foreshortened crescent blade/energy smear arcing across the camera plane with
     bold warm-crayon ink tapering, layered ivory-gold-vermilion energy cores, and spark chips.
  2. `front_thrust_rings(cx, cy, phase=0.5, scale=1.0, color="#e07030")`
     3D perspective radial shockwave cone & sonic rings rushing toward the viewer for front
     spear, punch, trishula, or vajra thrusts.
  3. `front_ground_shatter(cx, cy, phase=0.5, scale=1.0, color="#6d4c3d")`
     Perspective-foreshortened radial ground cracks + incandescent epicenter fissures +
     rising earthen crayon debris shards & spark chips for front Gada/stomp impacts.
  4. `front_impact_burst(cx, cy, phase=0.5, scale=1.0, color="#f2b84b")`
     Cross-parry & clash starburst with bold ink tapering, layered ivory-gold-vermilion
     energy core, foreshortened shock collars, and flying angular spark chips.
  5. `front_aura_flare(cx, cy, phase=0.5, scale=1.0, color="#d67a34", style="divine")`
     Rising front-facing divine shakti/raudra flame-petal energy aura framing a warrior or deity.
  6. `front_cross_parry_burst(cx, cy, phase=0.5, scale=1.0, angle=0.0, color="#e8a838", accent="#c94236")`
     Close-quarters crossed weapon parry X-flash with dual foreshortened shock rings,
     bold warm-crayon ink tapering, and directional flying spark chips.
  7. `front_shockwave_cone(cx, cy, phase=0.5, scale=1.0, angle=0.0, color="#e07030", accent="#f7edd8")`
     Conical Z-axis perspective shockwave funnel rushing toward the camera with Mach flutes,
     tapered pressure collars, and perspective-scaled spark chips.
  8. `front_multiarm_barrage(cx, cy, phase=0.5, scale=1.0, arms=6, color="#e8a838", accent="#c94236")`
     Frenetic multi-arm close-quarters flurry of staggered foreshortened slash smears,
     layered ivory-gold-vermilion cores, micro clash flashes, and flying spark chips.

Unified dispatcher & metadata:
  - `FRONT_FX` registry dict
  - `render_front_fx(name, cx, cy, phase=0.5, **kwargs)`
  - `preview_sheet(out_path=None, w=1600, h=960, phase=0.5)`
  - `composite_warrior_preview(out_path=None, w=1280, h=720, phase=0.5)`
  - `USAGE_NOTES` / `COMBAT_FRONT_FX_USAGE_NOTES`
"""

from __future__ import annotations

import colorsys
import itertools
import math
import os
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID = itertools.count(1)

# Canonical warm grainy Shin-chan crayon / Indian folk-art anchor colors
# (0 pure-black zero-luma black, 0 pure-white full-luma white, 0 neon RGB, 0 cold cyan 175-205 deg S>0.55)
INK = "#2a1f45"           # Primary warm indigo crayon ink
INK_DEEP = "#1f1840"      # Deep figure outline ink
SEPIA = "#2c1d12"         # Warm sepia-umber earth crack ink
UMBER_DARK = "#4a3022"    # Deep roasted earth shadow
EARTH_MID = "#8a5a3a"     # Warm terracotta-ochre earth
SAND_LIGHT = "#d8b482"    # Sunlit sandstone / dust highlight
CREAM_CORE = "#f7edd8"    # Warm ivory paper incandescent core
BUTTER_CREAM = "#f4e3c0"  # Warm aura / specular glint
GOLD_GLINT = "#f2dfc0"    # Bright gold highlight
SOLAR_HALO = "#f7edd8"    # Soft solar core
SAFFRON = "#e8a838"       # Warm saffron-gold energy
FLAME_WARM = "#e07030"    # Sacred flame orange
VERMILION = "#c94236"     # Folk terracotta-vermilion
CRIMSON_DEEP = "#8e2a22"  # Kumkum deep red
PARCHMENT_BG = "#f4ead6"  # Warm storybook parchment
NIGHT_VOID = "#1c1830"    # Warm indigo-plum night backdrop


def _uid(prefix: str = "cfx") -> str:
    return f"{prefix}_{next(_UID)}"


def _safe_float(v: Any, default: float = 0.0) -> float:
    """Convert any input to a finite float, guarding against None, NaN, and +/-Inf."""
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(fv):
        return default
    return fv


def _clamp(v: float, lo: float, hi: float) -> float:
    fv = _safe_float(v, lo)
    return lo if fv < lo else (hi if fv > hi else fv)


def _clamp01(u: Any) -> float:
    return _clamp(_safe_float(u, 0.5), 0.0, 1.0)


def _safe_scale(scale: Any, default: float = 1.0) -> float:
    return _clamp(_safe_float(scale, default), 0.05, 8.0)


def _safe_coord(v: Any) -> float:
    return _safe_float(v, 0.0)


def _safe_seed(seed: Any, default: int = 1) -> int:
    try:
        iv = int(_safe_float(seed, float(default)))
    except (TypeError, ValueError, OverflowError):
        return default
    return iv


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(idx: int, seed: int = 1) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    c = (hex_col or "#e8a838").strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6:
        return (232, 168, 56)
    try:
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    except ValueError:
        return (232, 168, 56)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _crayon_safe(hex_col: str) -> str:
    """Ensure any color stays strictly inside the warm crayon gamut (zero pure-black, zero pure-white, zero cold cyan, zero neon)."""
    r, g, b = _hex_to_rgb(hex_col)
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if v < 0.14:
        return INK_DEEP
    if s < 0.08 and v > 0.94:
        return CREAM_CORE
    h_deg = h * 360.0
    # Warm icy/cool cyan-blue whites into sunlit parchment
    if 170.0 <= h_deg <= 255.0 and v > 0.82:
        return BUTTER_CREAM if s < 0.16 else "#89b0ae"
    # Mute cold cyan / electric blue into dusty teal / sky-ochre
    if 170.0 <= h_deg <= 228.0 and s > 0.35:
        s = min(s, 0.32)
        v = min(v, 0.72)
    # Cap neon high-saturation pigments to rich hand-drawn crayon levels
    if s > 0.79 and v > 0.74:
        s = min(s, 0.78)
        v = min(v, 0.91)
    if v > 0.969:
        v = 0.965
    nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
    return _rgb_to_hex(nr * 255.0, ng * 255.0, nb * 255.0)


def _blend(c1: str, c2: str, t: float) -> str:
    t = _clamp01(t)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _crayon_safe(
        _rgb_to_hex(
            r1 + (r2 - r1) * t,
            g1 + (g2 - g1) * t,
            b1 + (b2 - b1) * t,
        )
    )


def _rad_glow(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    stops: List[Tuple[float, str, float]],
    prefix: str = "cfxg",
) -> str:
    gid = _uid(prefix)
    st = "".join(
        f'<stop offset="{_clamp01(o) * 100.0:.1f}%" stop-color="{_crayon_safe(c)}" stop-opacity="{_clamp01(op):.3f}"/>'
        for o, c, op in stops
    )
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{max(1.0, rx):.1f}" ry="{max(1.0, ry):.1f}" '
        f'fill="url(#{gid})" stroke="none"/>'
    )


def _smooth_open_path(pts: List[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    parts = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        parts.append(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}")
    parts.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return " ".join(parts)


def _smooth_closed_path(pts: List[Tuple[float, float]]) -> str:
    n = len(pts)
    if n < 3:
        return ""
    start_x = 0.5 * (pts[-1][0] + pts[0][0])
    start_y = 0.5 * (pts[-1][1] + pts[0][1])
    parts = [f"M{start_x:.1f} {start_y:.1f}"]
    for i in range(n):
        nxt = pts[(i + 1) % n]
        mx = 0.5 * (pts[i][0] + nxt[0])
        my = 0.5 * (pts[i][1] + nxt[1])
        parts.append(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}")
    parts.append("Z")
    return " ".join(parts)


def _wobbly_ellipse_pts(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    n: int = 36,
    wobble: float = 0.022,
    seed: int = 1,
) -> List[Tuple[float, float]]:
    """Organic hand-drawn crayon ellipse contour."""
    pts = []
    for i in range(n):
        th = (2.0 * math.pi * i) / n
        jit = (
            math.sin(th * 3.0 + seed * 1.3) * 0.48
            + math.cos(th * 5.0 - seed * 2.1) * 0.32
            + math.sin(th * 7.0 + seed * 0.7) * 0.20
        ) * wobble
        r_mult = 1.0 + jit
        pts.append((cx + math.cos(th) * rx * r_mult, cy + math.sin(th) * ry * r_mult))
    return pts


def _tapered_ribbon_path(
    pts: List[Tuple[float, float]],
    half_widths: List[float],
) -> str:
    """Build a crisp closed tapered crescent/ribbon polygon around a centerline."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        hw = max(0.0, half_widths[i])
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))

    def _qseg(plist: List[Tuple[float, float]]) -> str:
        s = []
        for idx in range(1, len(plist) - 1):
            mx = 0.5 * (plist[idx][0] + plist[idx + 1][0])
            my = 0.5 * (plist[idx][1] + plist[idx + 1][1])
            s.append(f"Q{plist[idx][0]:.1f} {plist[idx][1]:.1f} {mx:.1f} {my:.1f}")
        return " ".join(s)

    rp = right_pts[::-1]
    return (
        f"M{pts[0][0]:.1f} {pts[0][1]:.1f} "
        f"{_qseg(left_pts)} "
        f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f} "
        f"{_qseg(rp)} "
        f"L{pts[0][0]:.1f} {pts[0][1]:.1f} Z"
    )


def _tapered_arc_ring_path(
    rx: float,
    ry: float,
    deg0: float,
    deg1: float,
    max_hw: float,
    steps: int = 20,
    wobble: float = 0.014,
    seed: int = 1,
    cx: float = 0.0,
    cy: float = 0.0,
) -> str:
    """Variable-width crescent arc segment along an ellipse (bold warm-crayon ink tapering)."""
    pts: List[Tuple[float, float]] = []
    hws: List[float] = []
    for i in range(steps + 1):
        t = i / float(steps)
        th = math.radians(deg0 + (deg1 - deg0) * t)
        jit = math.sin(th * 5.0 + seed * 1.7) * wobble
        pts.append((cx + math.cos(th) * rx * (1.0 + jit), cy + math.sin(th) * ry * (1.0 + jit)))
        # Crisp razor taper at both ends, bold hand-inked belly in center
        hws.append(max_hw * (math.sin(math.pi * t) ** 0.85))
    return _tapered_ribbon_path(pts, hws)


def _diamond_glint(cx: float, cy: float, r: float, fill: str, opacity: float = 0.92, rot: float = 0.0) -> str:
    """4-pointed folk-art / sakuga star glint."""
    rx = max(1.0, r)
    ry = rx * 0.22
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})" opacity="{_clamp01(opacity):.3f}">'
        f'<path d="M0 {-rx:.1f} Q{ry * 0.55:.1f} {-ry * 0.55:.1f} {rx:.1f} 0 '
        f'Q{ry * 0.55:.1f} {ry * 0.55:.1f} 0 {rx:.1f} '
        f'Q{-ry * 0.55:.1f} {ry * 0.55:.1f} {-rx:.1f} 0 '
        f'Q{-ry * 0.55:.1f} {-ry * 0.55:.1f} 0 {-rx:.1f} Z" fill="{_crayon_safe(fill)}" stroke="none"/>'
        f"</g>"
    )


def _spark_chip(
    cx: float,
    cy: float,
    size: float,
    rot: float,
    fill: str,
    ink_col: str = INK,
    opacity: float = 0.94,
    core_fill: Optional[str] = None,
) -> str:
    """Faceted angular sakuga spark chip with warm-crayon ink outline & ivory glint."""
    s = max(1.6, size)
    pts = (
        f"{-s * 1.15:.1f},0.0 "
        f"{-s * 0.18:.1f},{-s * 0.46:.1f} "
        f"{s * 1.35:.1f},{-s * 0.06:.1f} "
        f"{s * 0.14:.1f},{s * 0.52:.1f}"
    )
    sw = max(0.85, min(2.2, s * 0.24))
    out = (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})" opacity="{_clamp01(opacity):.3f}">'
        f'<polygon points="{pts}" fill="{_crayon_safe(fill)}" stroke="{_crayon_safe(ink_col)}" '
        f'stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
    )
    if core_fill:
        cpts = f"{-s * 0.52:.1f},0.0 0.0,{-s * 0.20:.1f} {s * 0.68:.1f},0.0 0.0,{s * 0.22:.1f}"
        out += f'<polygon points="{cpts}" fill="{_crayon_safe(core_fill)}" stroke="none" opacity="0.92"/>'
    out += "</g>"
    return out


def _tapered_streak(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    fill: str,
    opacity: float = 0.88,
    ink_col: Optional[str] = None,
) -> str:
    """Sleek perspective-tapered ember/speed streak (razor tail -> bold head -> sharp tip)."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 0.5:
        return ""
    nx, ny = -dy / ln, dx / ln
    xm = x0 + dx * 0.72
    ym = y0 + dy * 0.72
    hw = max(0.7, half_w)
    d = (
        f"M{x0:.1f} {y0:.1f} "
        f"L{xm + nx * hw:.1f} {ym + ny * hw:.1f} "
        f"L{x1:.1f} {y1:.1f} "
        f"L{xm - nx * hw:.1f} {ym - ny * hw:.1f} Z"
    )
    stroke_attr = (
        f'stroke="{_crayon_safe(ink_col)}" stroke-width="{max(0.8, hw * 0.42):.1f}" stroke-linejoin="round"'
        if ink_col
        else 'stroke="none"'
    )
    return f'<path d="{d}" fill="{_crayon_safe(fill)}" {stroke_attr} opacity="{_clamp01(opacity):.3f}"/>'


def _needle_ray_path(
    ang: float,
    r0: float,
    r1: float,
    half_w: float,
    aspect: float = 1.0,
) -> str:
    """Sleek needle-tapered speed-line ray (narrow tail -> bold mid -> razor tip)."""
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    rm = r0 + (r1 - r0) * 0.34
    x0, y0 = ca * r0, sa * r0 * aspect
    x1, y1 = ca * r1, sa * r1 * aspect
    xl, yl = ca * rm + nx * half_w, (sa * rm + ny * half_w) * aspect
    xr, yr = ca * rm - nx * half_w, (sa * rm - ny * half_w) * aspect
    return f"M{x0:.1f} {y0:.1f} L{xl:.1f} {yl:.1f} L{x1:.1f} {y1:.1f} L{xr:.1f} {yr:.1f} Z"


# ===========================================================================
# 1. FRONT SLASH ARC — foreshortened crescent blade smear across camera plane
# ===========================================================================

def front_slash_arc(
    cx: float,
    cy: float,
    phase: float = 0.5,
    angle: float = -30.0,
    scale: float = 1.0,
    color: str = "#e8a838",
    accent: str = "#f2dfc0",
    seed: int = 1,
) -> str:
    """Sweeping foreshortened crescent blade/energy smear arcing across the camera plane.

    Upgraded with bold warm-crayon ink tapering, layered ivory-gold-vermilion energy cores,
    foreshortened perspective wind-shear ribbons, and flying angular spark chips.

    Args:
        cx, cy: Visual center of the slash arc in canvas coordinates.
        phase: Animation progress in [0.0, 1.0] (0.5 = peak blade sweep across camera).
        angle: Tilt angle of the slash plane in degrees (e.g. -30 diagonal cleave, 0 horizontal).
        scale: Uniform scale multiplier.
        color: Primary warm-crayon blade energy hue.
        accent: Bright inner core/edge highlight hue.
        seed: Deterministic variation seed for sparks and dry-brush streaks.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    ang_f = _safe_float(angle, -30.0)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 1)

    col = _crayon_safe(color)
    acc = _crayon_safe(accent)
    verm = _blend(col, VERMILION, 0.56)
    ember = _blend(col, FLAME_WARM, 0.48)
    deep = _blend(verm, CRIMSON_DEEP, 0.55)
    rim_ink = _blend(deep, INK, 0.66)

    if u <= 0.01 or u >= 0.995:
        env = 0.16 if u <= 0.01 else 0.12
    else:
        fade_in = _ease_out_cubic(min(1.0, u / 0.14))
        fade_out = 1.0 - _ease_in_out(max(0.0, (u - 0.72) / 0.28))
        env = max(0.12, fade_in * fade_out)

    # Grand foreshortened crescent sweeping across camera plane, cleanly bounded for zero clipping
    rx = 188.0 * sc
    ry = 80.0 * sc
    y_center_shift = 44.0 * sc

    lead_deg = -144.0 + 150.0 * _ease_out_cubic(min(1.0, u * 1.12))
    tail_deg = max(-162.0, lead_deg - (116.0 + 42.0 * math.sin(math.pi * u)))
    if lead_deg - tail_deg < 30.0:
        tail_deg = lead_deg - 30.0

    n = 32
    center_pts: List[Tuple[float, float]] = []
    ink_w: List[float] = []
    verm_w: List[float] = []
    gold_w: List[float] = []
    core_w: List[float] = []

    for i in range(n + 1):
        t = i / float(n)
        deg = tail_deg + (lead_deg - tail_deg) * t
        rad = math.radians(deg)
        # Perspective bulge: near-camera belly swells dramatically toward viewer
        persp = 1.0 + 0.36 * (math.sin(math.pi * t) ** 1.15)
        wob = math.sin(t * 11.0 + sd * 1.9) * 1.6 * sc
        px = math.cos(rad) * rx
        py = math.sin(rad) * ry + y_center_shift + wob
        center_pts.append((px, py))

        # Razor tail (t=0) -> bold sakuga belly (t~0.68) -> needle blade tip (t=1)
        profile = (t ** 1.08) * (1.0 - 0.94 * max(0.0, (t - 0.68) / 0.32) ** 1.28)
        base_hw = 33.0 * sc * persp * profile
        ink_w.append(base_hw * 1.38 + 3.4 * sc * math.sin(math.pi * t))
        verm_w.append(base_hw * 1.18)
        gold_w.append(base_hw * 0.84)
        core_w.append(base_hw * 0.40)

    gid_gold = _uid("slag")
    gid_verm = _uid("slav")
    gdef = (
        f"<defs>"
        f'<linearGradient id="{gid_verm}" x1="0%" y1="65%" x2="100%" y2="35%">'
        f'<stop offset="0%" stop-color="{deep}" stop-opacity="0.18"/>'
        f'<stop offset="32%" stop-color="{verm}" stop-opacity="0.92"/>'
        f'<stop offset="72%" stop-color="{ember}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0.96"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gid_gold}" x1="0%" y1="60%" x2="100%" y2="40%">'
        f'<stop offset="0%" stop-color="{ember}" stop-opacity="0.22"/>'
        f'<stop offset="30%" stop-color="{col}" stop-opacity="0.95"/>'
        f'<stop offset="78%" stop-color="{acc}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.98"/>'
        f"</linearGradient>"
        f"</defs>"
    )

    parts: List[str] = [
        f'<g data-fx="front_slash_arc" transform="translate({cx_f:.1f} {cy_f:.1f}) rotate({ang_f:.1f})" '
        f'opacity="{env:.3f}" pointer-events="none">',
        gdef,
    ]

    # 1. Atmospheric vermilion-saffron energy bloom behind the blade sweep
    mid_pt = center_pts[int(n * 0.60)]
    parts.append(
        _rad_glow(
            mid_pt[0],
            mid_pt[1],
            rx * 0.80,
            ry * 0.92,
            [(0.0, col, 0.34), (0.46, verm, 0.20), (1.0, deep, 0.0)],
            prefix="slg",
        )
    )

    # 2. Secondary foreshortened parallax wind-shear wake ribbon behind the primary arc
    wake_pts = [(p[0] * 0.93 - 12.0 * sc, p[1] + 15.0 * sc) for p in center_pts[2:-2]]
    wake_w = [w * 0.44 for w in verm_w[2:-2]]
    if len(wake_pts) >= 4:
        parts.append(
            f'<path d="{_tapered_ribbon_path(wake_pts, wake_w)}" fill="{deep}" opacity="0.46" stroke="none"/>'
        )

    # 3. Bold warm-crayon tapered ink outer silhouette (thickens on camera-facing belly)
    d_ink = _tapered_ribbon_path(center_pts, ink_w)
    parts.append(f'<path d="{d_ink}" fill="{rim_ink}" opacity="0.88" stroke="none"/>')

    # 4. Layered vermilion-crimson heat envelope
    d_verm = _tapered_ribbon_path(center_pts, verm_w)
    parts.append(f'<path d="{d_verm}" fill="url(#{gid_verm})" stroke="none" opacity="0.95"/>')

    # 5. Saffron-gold mid energy crescent
    d_gold = _tapered_ribbon_path(center_pts[2:], gold_w[2:])
    parts.append(f'<path d="{d_gold}" fill="url(#{gid_gold})" stroke="none" opacity="0.96"/>')

    # 6. Bold hand-drawn crayon dry-brush & ink-tapered speed tooth streaks inside the crescent
    for k in range(5):
        off_frac = -0.70 + 0.35 * k
        streak_pts = []
        for i in range(4, n):
            x, y = center_pts[i]
            x0, y0 = center_pts[i - 1]
            x1, y1 = center_pts[min(n, i + 1)]
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            streak_pts.append((x + nx * verm_w[i] * off_frac, y + ny * verm_w[i] * off_frac))
        sd_path = _smooth_open_path(streak_pts)
        scol = rim_ink if k in (0, 4) else (CREAM_CORE if k == 2 else (acc if k == 3 else verm))
        dash_a = (22.0 + k * 6.0) * sc
        dash_b = (7.0 + k * 3.0) * sc
        parts.append(
            f'<path d="{sd_path}" fill="none" stroke="{scol}" '
            f'stroke-width="{max(1.2, (2.8 - 0.25 * k) * sc):.1f}" '
            f'stroke-dasharray="{dash_a:.1f} {dash_b:.1f}" stroke-linecap="round" '
            f'opacity="{0.76 - 0.06 * k:.2f}"/>'
        )

    # 7. Incandescent ivory-cream razor core ribbon hugging the leading edge
    d_core = _tapered_ribbon_path(center_pts[5:], core_w[5:])
    parts.append(f'<path d="{d_core}" fill="{CREAM_CORE}" opacity="0.95" stroke="none"/>')

    # 8. Camera-facing foreshortened outer shock-edge crescent (parallax rushing toward lens)
    echo_pts = [(p[0] * 1.05, p[1] - 13.0 * sc) for p in center_pts[7:]]
    echo_w = [max(0.4, w * 0.22) for w in gold_w[7:]]
    if len(echo_pts) >= 4:
        parts.append(
            f'<path d="{_tapered_ribbon_path(echo_pts, echo_w)}" fill="{acc}" '
            f'stroke="{rim_ink}" stroke-width="{max(0.8, 1.2 * sc):.1f}" stroke-opacity="0.55" opacity="0.82"/>'
        )

    # 9. Leading-edge sakuga cross-flash + blade glint
    tip_x, tip_y = center_pts[-1]
    parts.append(_diamond_glint(tip_x, tip_y, 26.0 * sc, CREAM_CORE, opacity=0.98, rot=12.0))
    parts.append(_diamond_glint(tip_x, tip_y, 16.0 * sc, verm, opacity=0.80, rot=57.0))
    parts.append(_diamond_glint(tip_x, tip_y, 11.0 * sc, col, opacity=0.92, rot=12.0))

    # 10. Flying angular spark chips & perspective-tapered ember streaks whipping off the arc
    for k in range(14):
        frac = 0.20 + 0.76 * (k / 13.0)
        idx = min(n - 1, max(1, int(frac * n)))
        px, py = center_pts[idx]
        r1 = _hash01(k * 3 + 1, sd)
        r2 = _hash01(k * 3 + 2, sd)
        r3 = _hash01(k * 3 + 3, sd)
        tx = center_pts[idx][0] - center_pts[idx - 1][0]
        ty = center_pts[idx][1] - center_pts[idx - 1][1]
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        nx, ny = -ty, tx
        spread = ((r1 - 0.48) * 68.0) * sc
        sx0 = px + nx * spread
        sy0 = py + ny * spread
        slen = (14.0 + 22.0 * r2) * sc
        sx1 = sx0 + tx * slen + nx * (spread * 0.18)
        sy1 = sy0 + ty * slen + ny * (spread * 0.18)
        scol = CREAM_CORE if k % 3 == 0 else (col if k % 3 == 1 else verm)
        parts.append(
            _tapered_streak(sx0, sy0, sx1, sy1, (1.6 + 1.5 * r3) * sc, scol, opacity=0.90)
        )
        if k % 2 == 0:
            chip_rot = math.degrees(math.atan2(sy1 - sy0, sx1 - sx0))
            parts.append(
                _spark_chip(
                    sx1,
                    sy1,
                    (3.4 + 3.0 * r2) * sc,
                    chip_rot,
                    fill=col if k % 4 == 0 else verm,
                    ink_col=rim_ink,
                    opacity=0.95,
                    core_fill=CREAM_CORE,
                )
            )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 2. FRONT THRUST RINGS — 3D perspective radial shockwave cone & sonic rings
# ===========================================================================

def front_thrust_rings(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    color: str = "#e07030",
    accent: str = "#f4e3c0",
    tilt: float = 0.0,
    aspect: float = 0.84,
    seed: int = 2,
) -> str:
    """3D perspective radial shockwave cone & concentric sonic rings rushing toward the viewer.

    Ideal for front-camera spear, trishula, vajra, or fist thrusts punching down the Z-axis.
    Upgraded with conical Mach-flute ribs, bold warm-crayon ink-tapered crescent collars,
    layered ivory-gold-vermilion energy cores, zero-clip framing, and rushing spark chips.

    Args:
        cx, cy: Focal tip of the thrust in canvas coordinates.
        phase: Expansion progress in [0.0, 1.0].
        scale: Uniform scale multiplier.
        color: Primary warm-crayon shockwave hue.
        accent: Inner luminous highlight hue.
        tilt: Optional rotation angle in degrees.
        aspect: Vertical/horizontal perspective ratio (0.84 = slight 3/4 compression, 1.0 = dead-on).
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    tilt_f = _safe_float(tilt, 0.0)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 2)

    col = _crayon_safe(color)
    acc = _crayon_safe(accent)
    verm = _blend(col, VERMILION, 0.48)
    gold = _blend(col, SAFFRON, 0.55)
    deep = _blend(verm, CRIMSON_DEEP, 0.50)
    rim_ink = _blend(deep, INK, 0.68)
    asp = _clamp(_safe_float(aspect, 0.84), 0.45, 1.15)

    fade_master = 1.0 - max(0.0, (u - 0.78) / 0.22) * 0.72
    parts: List[str] = [
        f'<g data-fx="front_thrust_rings" transform="translate({cx_f:.1f} {cy_f:.1f}) rotate({tilt_f:.1f})" '
        f'opacity="{fade_master:.3f}" pointer-events="none">'
    ]

    # 1. Perspective conical tunnel bloom (cleanly bounded within ~124*sc)
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            124.0 * sc,
            124.0 * sc * asp,
            [(0.0, CREAM_CORE, 0.82), (0.26, gold, 0.50), (0.62, verm, 0.22), (1.0, deep, 0.0)],
            prefix="thg",
        )
    )

    # 2. Radial Mach-cone perspective flutes rushing from deep focal tip outward toward camera
    for k in range(20):
        ang = math.radians(k * 18.0 + (_hash01(k, sd) - 0.5) * 6.0)
        r_in = (16.0 + 10.0 * _hash01(k + 20, sd) + 8.0 * u) * sc
        r_out = (84.0 + 38.0 * _hash01(k + 40, sd) + 14.0 * u) * sc
        hw = (2.8 + 2.4 * (k % 3)) * sc
        wcol = CREAM_CORE if k % 4 == 0 else (gold if k % 2 == 0 else verm)
        if k % 3 == 0:
            # Bold ink-backed conical rib for strong depth readability
            parts.append(
                f'<path d="{_needle_ray_path(ang, r_in, r_out * 1.03, hw * 1.35, aspect=asp)}" '
                f'fill="{rim_ink}" opacity="0.48" stroke="none"/>'
            )
        parts.append(
            f'<path d="{_needle_ray_path(ang, r_in, r_out, hw, aspect=asp)}" '
            f'fill="{wcol}" opacity="{0.42 + 0.24 * (k % 2):.2f}" stroke="none"/>'
        )

    # 3. Four staggered Z-axis perspective shockwave collars advancing toward the camera
    # Subtle Z-axis perspective drift (outer near-camera rings expand wider & bolder with tapered ink arcs)
    ring_specs = [
        (0.00, 0.30, 1.00),  # innermost near weapon tip
        (0.24, 0.54, 0.94),  # mid-inner sonic collar
        (0.50, 0.80, 0.86),  # mid-outer pressure wave
        (0.76, 1.04, 0.74),  # nearest camera-edge shock ring (bounded cleanly inside panel)
    ]
    for idx, (offset, base_mult, base_op) in enumerate(ring_specs):
        ru = _clamp01(0.16 + offset * 0.70 + (u - 0.5) * 0.45)
        rx = (22.0 + 96.0 * _ease_out_cubic(ru)) * base_mult * sc
        ry = rx * asp
        z_thick = (3.6 + 6.8 * (idx / 3.0)) * (1.0 - 0.28 * max(0.0, ru - 0.7)) * sc
        op = base_op * (1.0 - 0.38 * max(0.0, ru - 0.65))

        ring_pts = _wobbly_ellipse_pts(0.0, 0.0, rx, ry, n=36, wobble=0.013 + 0.002 * idx, seed=sd + idx * 5)
        rd = _smooth_closed_path(ring_pts)

        # Base ink contour + vermilion heat body + saffron-gold highlight
        parts.append(
            f'<path d="{rd}" fill="none" stroke="{rim_ink}" '
            f'stroke-width="{z_thick + 3.4 * sc:.1f}" opacity="{op * 0.58:.3f}"/>'
            f'<path d="{rd}" fill="none" stroke="{verm if idx % 2 == 0 else col}" '
            f'stroke-width="{z_thick:.1f}" opacity="{op * 0.86:.3f}"/>'
            f'<path d="{rd}" fill="none" stroke="{gold if idx >= 1 else acc}" '
            f'stroke-width="{max(1.4, z_thick * 0.46):.1f}" opacity="{op * 0.92:.3f}"/>'
        )

        # Bold warm-crayon ink-tapered crescent pressure arcs around each ring (sakuga thickness variation)
        n_arcs = 2 + (idx % 2)
        for a_i in range(n_arcs):
            deg_start = idx * 48.0 + a_i * (360.0 / n_arcs) + u * 55.0
            span = 96.0 + 26.0 * (idx / 3.0)
            arc_ink = _tapered_arc_ring_path(
                rx * 1.01, ry * 1.01, deg_start, deg_start + span,
                max_hw=z_thick * 0.85, steps=16, wobble=0.014, seed=sd + idx * 11 + a_i,
            )
            arc_core = _tapered_arc_ring_path(
                rx, ry, deg_start + 6.0, deg_start + span - 6.0,
                max_hw=z_thick * 0.42, steps=14, wobble=0.010, seed=sd + idx * 11 + a_i,
            )
            parts.append(
                f'<path d="{arc_ink}" fill="{rim_ink}" opacity="{op * 0.72:.3f}" stroke="none"/>'
                f'<path d="{arc_core}" fill="{CREAM_CORE if idx >= 1 else acc}" opacity="{op * 0.92:.3f}" stroke="none"/>'
            )

    # 4. Incandescent ivory-gold-vermilion focal pierce core
    core_r = (20.0 + 10.0 * math.sin(math.pi * u)) * sc
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            core_r * 2.1,
            core_r * 2.1 * asp,
            [(0.0, CREAM_CORE, 0.98), (0.38, gold, 0.82), (0.72, verm, 0.42), (1.0, deep, 0.0)],
            prefix="thc",
        )
    )
    parts.append(_diamond_glint(0.0, 0.0, core_r * 1.50, CREAM_CORE, opacity=0.98, rot=0.0))
    parts.append(_diamond_glint(0.0, 0.0, core_r * 1.02, verm, opacity=0.78, rot=45.0))
    parts.append(_diamond_glint(0.0, 0.0, core_r * 0.72, gold, opacity=0.92, rot=22.5))

    # 5. Perspective-rushing faceted spark chips & tapered streaks rocketing toward camera
    for k in range(12):
        a = math.radians(k * 30.0 + 11.0 + (_hash01(k + 60, sd) - 0.5) * 12.0)
        d0 = (36.0 + 54.0 * _hash01(k + 80, sd) + 18.0 * u) * sc
        d1 = min(122.0 * sc, d0 + (14.0 + 16.0 * _hash01(k + 90, sd)) * sc)
        x0, y0 = math.cos(a) * d0, math.sin(a) * d0 * asp
        x1, y1 = math.cos(a) * d1, math.sin(a) * d1 * asp
        scol = CREAM_CORE if k % 3 == 0 else (gold if k % 3 == 1 else verm)
        parts.append(_tapered_streak(x0, y0, x1, y1, (1.8 + 1.4 * (k % 2)) * sc, scol, opacity=0.90))
        parts.append(
            _spark_chip(
                x1,
                y1,
                (3.2 + 2.8 * _hash01(k + 100, sd)) * sc,
                math.degrees(math.atan2(y1 - y0, x1 - x0)),
                fill=gold if k % 2 == 0 else verm,
                ink_col=rim_ink,
                opacity=0.94,
                core_fill=CREAM_CORE,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 3. FRONT GROUND SHATTER — perspective radial ground cracks + rising debris
# ===========================================================================

def front_ground_shatter(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    color: str = "#6d4c3d",
    accent: str = "#e8a838",
    seed: int = 3,
) -> str:
    """Perspective-foreshortened radial ground cracks + rising earthen crayon debris shards.

    Anchored at the ground impact point `(cx, cy)` for front-view Gada/mace slams or divine stomps.
    Upgraded with bold tapered sepia-ink fissures, glowing ivory-gold-vermilion epicenter seams,
    tapered motion trails on tumbling earth shards, and flying impact spark chips.

    Args:
        cx, cy: Ground impact epicenter in canvas coordinates.
        phase: Shatter & debris rise progress in [0.0, 1.0].
        scale: Uniform scale multiplier.
        color: Primary earthen rock/soil crayon hue.
        accent: Subtle warm shock-glow & sunlit dust hue.
        seed: Deterministic variation seed for crack branches and shards.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 3)

    earth = _crayon_safe(color)
    earth_dk = _blend(earth, SEPIA, 0.58)
    earth_lt = _blend(earth, SAND_LIGHT, 0.58)
    dust_warm = _blend(earth, SAND_LIGHT, 0.68)
    dust_light = _blend(earth, PARCHMENT_BG, 0.72)
    acc = _crayon_safe(accent)
    verm = _blend(acc, VERMILION, 0.52)

    crack_grow = _ease_out_cubic(min(1.0, u / 0.34))
    debris_arc = math.sin(math.pi * min(1.0, max(0.06, u) * 0.96))
    dust_exp = _ease_out_cubic(u)
    dust_fade = (1.0 - max(0.0, (u - 0.55) / 0.45)) * 0.90
    crack_fade = 1.0 - max(0.0, (u - 0.80) / 0.20) * 0.42

    parts: List[str] = [
        f'<g data-fx="front_ground_shatter" transform="translate({cx_f:.1f} {cy_f:.1f})" pointer-events="none">'
    ]

    # 1. Perspective-foreshortened crater depression basin (ground plane squash ~0.30)
    cr_rx = (92.0 + 44.0 * crack_grow) * sc
    cr_ry = cr_rx * 0.30
    crater_pts = _wobbly_ellipse_pts(0.0, 0.0, cr_rx, cr_ry, n=28, wobble=0.048, seed=sd)
    parts.append(
        f'<path d="{_smooth_closed_path(crater_pts)}" fill="{earth_dk}" '
        f'opacity="{0.48 * crack_fade:.3f}" stroke="none"/>'
    )
    inner_pts = _wobbly_ellipse_pts(0.0, 2.0 * sc, cr_rx * 0.56, cr_ry * 0.56, n=22, wobble=0.052, seed=sd + 4)
    parts.append(
        f'<path d="{_smooth_closed_path(inner_pts)}" fill="{SEPIA}" '
        f'opacity="{0.60 * crack_fade:.3f}" stroke="none"/>'
    )

    # 2. Expanding ground-hugging perspective shockwave collar with ink-tapered crescent rims
    if dust_fade > 0.05:
        sw_rx = (74.0 + 116.0 * dust_exp) * sc
        sw_ry = sw_rx * 0.27
        sw_pts = _wobbly_ellipse_pts(0.0, 2.0 * sc, sw_rx, sw_ry, n=32, wobble=0.024, seed=sd + 9)
        sw_d = _smooth_closed_path(sw_pts)
        parts.append(
            f'<path d="{sw_d}" fill="none" stroke="{SEPIA}" '
            f'stroke-width="{max(2.4, 8.6 * (1.0 - 0.45 * u) * sc):.1f}" '
            f'opacity="{0.44 * dust_fade:.3f}"/>'
            f'<path d="{sw_d}" fill="none" stroke="{verm}" '
            f'stroke-width="{max(2.0, 6.2 * (1.0 - 0.48 * u) * sc):.1f}" '
            f'opacity="{0.66 * dust_fade:.3f}"/>'
            f'<path d="{sw_d}" fill="none" stroke="{acc}" '
            f'stroke-width="{max(1.4, 3.2 * (1.0 - 0.5 * u) * sc):.1f}" '
            f'stroke-dasharray="{22 * sc:.1f} {10 * sc:.1f}" '
            f'opacity="{0.84 * dust_fade:.3f}"/>'
        )
        # Bold tapered front shockwave lip rushing toward camera
        front_lip = _tapered_arc_ring_path(
            sw_rx, sw_ry, 18.0, 162.0,
            max_hw=max(2.0, 5.2 * (1.0 - 0.4 * u) * sc), steps=18, wobble=0.018, seed=sd + 13, cy=2.0 * sc
        )
        parts.append(f'<path d="{front_lip}" fill="{CREAM_CORE}" opacity="{0.74 * dust_fade:.3f}" stroke="none"/>')

    # 3. Perspective-foreshortened tapered radial fissure cracks + glowing inner magma seams
    crack_angles = [-168, -142, -112, -74, -40, -14, 15, 42, 72, 108, 138, 164]
    for idx, deg in enumerate(crack_angles):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        persp_z = 1.0 + 0.44 * max(0.0, sa) - 0.24 * max(0.0, -sa)
        reach = (82.0 + 62.0 * _hash01(idx + 11, sd)) * persp_z * crack_grow * sc
        pts = [(0.0, 0.0)]
        hws = [max(2.4, 4.8 * persp_z * sc)]
        for step in range(1, 5):
            frac = step / 4.0
            j = (_hash01(idx * 7 + step, sd) - 0.5) * 16.0 * sc * (1.0 - 0.3 * frac)
            px = ca * reach * frac - sa * j * 0.45
            py = sa * reach * frac * 0.33 + ca * j * 0.22
            pts.append((px, py))
            hws.append(max(0.4, (4.8 * persp_z * (1.0 - 0.82 * frac)) * sc))
        d_main = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        d_taper = _tapered_ribbon_path(pts, hws)
        sw = max(1.8, (3.8 * persp_z) * sc)
        parts.append(
            f'<path d="{d_main}" fill="none" stroke="{earth_lt}" '
            f'stroke-width="{sw + 2.4 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" '
            f'opacity="{0.52 * crack_fade:.3f}" transform="translate(0 {-1.8 * sc:.1f})"/>'
            f'<path d="{d_taper}" fill="{SEPIA}" opacity="{0.94 * crack_fade:.3f}" stroke="none"/>'
        )
        # Incandescent vermilion-gold seam near epicenter
        if u < 0.82 and len(pts) >= 3:
            seam_d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f} L{pts[2][0]:.1f} {pts[2][1]:.1f}"
            seam_op = (1.0 - u / 0.82) * 0.86
            parts.append(
                f'<path d="{seam_d}" fill="none" stroke="{verm}" stroke-width="{max(1.4, sw * 0.65):.1f}" '
                f'stroke-linecap="round" opacity="{seam_op:.3f}"/>'
                f'<path d="{seam_d}" fill="none" stroke="{CREAM_CORE}" stroke-width="{max(0.8, sw * 0.28):.1f}" '
                f'stroke-linecap="round" opacity="{seam_op * 0.92:.3f}"/>'
            )
        if idx % 2 == 0 and len(pts) >= 4:
            bx, by = pts[2]
            b_ang = rad + (0.38 if idx % 4 == 0 else -0.38)
            b_len = reach * 0.34
            bx2 = bx + math.cos(b_ang) * b_len
            by2 = by + math.sin(b_ang) * b_len * 0.33
            parts.append(
                f'<path d="M{bx:.1f} {by:.1f} L{bx2:.1f} {by2:.1f}" fill="none" stroke="{SEPIA}" '
                f'stroke-width="{max(1.3, sw * 0.56):.1f}" stroke-linecap="round" '
                f'opacity="{0.84 * crack_fade:.3f}"/>'
            )

    # 4. Warm ivory-gold-vermilion impact flash glow at crater core
    if u < 0.80:
        flash_op = (1.0 - u / 0.80) * 0.78
        parts.append(
            _rad_glow(
                0.0,
                -4.0 * sc,
                84.0 * sc,
                34.0 * sc,
                [
                    (0.0, CREAM_CORE, flash_op),
                    (0.36, acc, flash_op * 0.68),
                    (0.70, verm, flash_op * 0.32),
                    (1.0, earth, 0.0),
                ],
                prefix="gsh",
            )
        )

    # 5. Soft billowing warm-ochre crayon dust clouds
    if dust_fade > 0.05:
        for k in range(10):
            a = math.radians(-172.0 + k * 38.0 + (_hash01(k + 30, sd) - 0.5) * 12.0)
            dist = (48.0 + 68.0 * dust_exp) * sc
            px = math.cos(a) * dist
            py = math.sin(a) * dist * 0.26 - (10.0 + 16.0 * dust_exp) * sc
            pr = (18.0 + 15.0 * _hash01(k + 50, sd)) * (0.72 + 0.50 * dust_exp) * sc
            puff_pts = _wobbly_ellipse_pts(px, py, pr * 1.32, pr * 0.76, n=14, wobble=0.14, seed=sd + k * 3)
            parts.append(
                f'<path d="{_smooth_closed_path(puff_pts)}" fill="{dust_warm}" stroke="none" '
                f'opacity="{0.36 * dust_fade:.3f}"/>'
            )
            inner_puff = _wobbly_ellipse_pts(px, py - pr * 0.16, pr * 0.82, pr * 0.46, n=12, wobble=0.12, seed=sd + k * 7)
            parts.append(
                f'<path d="{_smooth_closed_path(inner_puff)}" fill="{dust_light}" stroke="none" '
                f'opacity="{0.30 * dust_fade:.3f}"/>'
            )

    # 6. Well-distributed rising & tumbling earthen crayon debris shards with tapered smear trails
    shard_specs = []
    n_shards = 13
    for i in range(n_shards):
        slot = -1.0 + 2.0 * (i / float(n_shards - 1))
        r1 = _hash01(i * 5 + 1, sd)
        r2 = _hash01(i * 5 + 2, sd)
        r3 = _hash01(i * 5 + 3, sd)
        lat = (slot * 140.0 + (r1 - 0.5) * 24.0) * (0.42 + 0.56 * dust_exp) * sc
        depth_y = (r2 - 0.35) * 30.0 * sc
        persp_sz = 1.0 + 0.34 * (depth_y / (30.0 * sc))
        dome_boost = 1.0 - 0.28 * abs(slot)
        rise = (28.0 + (78.0 + 42.0 * r3) * dome_boost) * debris_arc * sc
        sx = lat
        sy = depth_y - rise
        sz = (6.5 + 10.2 * r2) * persp_sz * sc * (1.0 - 0.16 * u)
        rot = (1.0 if slot >= 0 else -1.0) * (u * 210.0 + i * 47.0)
        shard_specs.append((depth_y, sx, sy, sz, rot, i))

    shard_specs.sort(key=lambda item: item[0])
    shard_fade = 1.0 - max(0.0, (u - 0.75) / 0.25) * 0.75
    for _, sx, sy, sz, rot, idx in shard_specs:
        # Tapered motion smear ribbon instead of a uniform stick
        parts.append(
            _tapered_streak(
                sx * 0.80,
                sy + 26.0 * sc,
                sx,
                sy,
                max(1.4, sz * 0.24),
                dust_warm,
                opacity=0.46 * shard_fade,
            )
        )
        p_main = (
            f"{-sz * 0.95:.1f},{sz * 0.42:.1f} "
            f"{-sz * 0.38:.1f},{-sz * 0.88:.1f} "
            f"{sz * 0.76:.1f},{-sz * 0.45:.1f} "
            f"{sz * 0.98:.1f},{sz * 0.48:.1f} "
            f"{sz * 0.12:.1f},{sz * 0.82:.1f}"
        )
        p_top = (
            f"{-sz * 0.88:.1f},{sz * 0.18:.1f} "
            f"{-sz * 0.38:.1f},{-sz * 0.88:.1f} "
            f"{sz * 0.76:.1f},{-sz * 0.45:.1f} "
            f"{sz * 0.16:.1f},{sz * 0.08:.1f}"
        )
        parts.append(
            f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({rot:.1f})" opacity="{shard_fade:.3f}">'
            f'<polygon points="{p_main}" fill="{earth}" stroke="{INK}" '
            f'stroke-width="{max(1.5, 2.4 * sc):.1f}" stroke-linejoin="round"/>'
            f'<polygon points="{p_top}" fill="{earth_lt}" stroke="none" opacity="0.84"/>'
            f"</g>"
        )

    # 7. Hot impact spark chips erupting from the shatter core
    for k in range(8):
        slot = -0.9 + 1.8 * (k / 7.0)
        r1 = _hash01(k + 120, sd)
        sx = slot * (85.0 + 45.0 * dust_exp) * sc
        sy = -(24.0 + 72.0 * r1 * debris_arc) * sc
        parts.append(
            _spark_chip(
                sx,
                sy,
                (3.0 + 2.4 * r1) * sc,
                slot * 42.0 - 65.0,
                fill=acc if k % 2 == 0 else verm,
                ink_col=SEPIA,
                opacity=0.88 * shard_fade,
                core_fill=CREAM_CORE,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 4. FRONT IMPACT BURST — cross-parry starburst + ink tapering + spark chips
# ===========================================================================

def front_impact_burst(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    color: str = "#f2b84b",
    accent: str = "#ce5e32",
    seed: int = 4,
) -> str:
    """Radial crayon starburst + cross-parry flash + speed-lines + flying spark chips.

    Upgraded with bold warm-crayon ink tapering, layered ivory-gold-vermilion energy cores,
    foreshortened parry cross-blades, zero-clip framing, and faceted flying spark chips.

    Args:
        cx, cy: Clash epicenter in canvas coordinates.
        phase: Burst expansion progress in [0.0, 1.0].
        scale: Uniform scale multiplier.
        color: Primary golden-amber burst hue.
        accent: Secondary warm ember-vermilion contrast hue.
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 4)

    col = _crayon_safe(color)
    acc = _crayon_safe(accent)
    verm = _blend(acc, VERMILION, 0.55)
    deep = _blend(verm, CRIMSON_DEEP, 0.52)
    core = CREAM_CORE
    glint = BUTTER_CREAM
    ink_edge = _blend(deep, INK, 0.72)

    exp = _ease_out_cubic(min(1.0, u * 1.25))
    fade = 1.0 - max(0.0, (u - 0.66) / 0.34) * 0.80
    star_scale = (0.48 + 0.58 * math.sin(math.pi * min(1.0, u * 1.15))) * sc

    parts: List[str] = [
        f'<g data-fx="front_impact_burst" transform="translate({cx_f:.1f} {cy_f:.1f})" '
        f'opacity="{fade:.3f}" pointer-events="none">'
    ]

    # 1. Warm radiant clash bloom (cleanly bounded within ~130*sc for zero border clipping)
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            130.0 * sc,
            130.0 * sc,
            [(0.0, core, 0.90), (0.28, col, 0.56), (0.62, verm, 0.24), (1.0, deep, 0.0)],
            prefix="ibg",
        )
    )

    # 2. Razor needle-tapered speed-line rays fanning outward (bounded <= 132*sc)
    for k in range(22):
        ang = math.radians(k * (360.0 / 22.0) + (_hash01(k, sd) - 0.5) * 7.0)
        r0 = (22.0 + 14.0 * _hash01(k + 15, sd) + 10.0 * exp) * sc
        r1 = (84.0 + 36.0 * _hash01(k + 30, sd) + 14.0 * exp) * sc
        hw = (3.0 + 2.8 * _hash01(k + 45, sd)) * sc
        wcol = glint if k % 3 == 0 else (col if k % 3 == 1 else verm)
        if k % 3 == 1:
            parts.append(
                f'<path d="{_needle_ray_path(ang, r0, r1 * 1.02, hw * 1.35)}" '
                f'fill="{ink_edge}" opacity="0.46" stroke="none"/>'
            )
        parts.append(
            f'<path d="{_needle_ray_path(ang, r0, r1, hw)}" '
            f'fill="{wcol}" opacity="{0.52 + 0.24 * (k % 2):.2f}" stroke="none"/>'
        )

    # 3. Foreshortened tilted clash-ring collars with bold ink-tapered crescent arcs
    for r_idx, (rot_d, r_mult, c_ring) in enumerate(((-26.0, 1.0, verm), (34.0, 0.78, col))):
        rx = (52.0 + 44.0 * exp) * r_mult * sc
        ry = rx * 0.42
        rpts = _wobbly_ellipse_pts(0.0, 0.0, rx, ry, n=28, wobble=0.022, seed=sd + r_idx * 7)
        parts.append(
            f'<g transform="rotate({rot_d:.1f})">'
            f'<path d="{_smooth_closed_path(rpts)}" fill="none" stroke="{ink_edge}" '
            f'stroke-width="{max(2.2, (6.2 - 1.4 * r_idx) * (1.0 - 0.30 * u) * sc):.1f}" opacity="0.54"/>'
            f'<path d="{_smooth_closed_path(rpts)}" fill="none" stroke="{c_ring}" '
            f'stroke-width="{max(1.6, (4.2 - 1.0 * r_idx) * (1.0 - 0.30 * u) * sc):.1f}" '
            f'stroke-dasharray="{(28 - r_idx * 6) * sc:.1f} {12 * sc:.1f}" stroke-linecap="round" '
            f'opacity="{0.84 - 0.12 * r_idx:.2f}"/>'
            f'<path d="{_tapered_arc_ring_path(rx, ry, -20.0 + u * 40.0, 130.0 + u * 40.0, max_hw=(3.6 - 0.8 * r_idx) * sc, steps=14, seed=sd + r_idx)}" '
            f'fill="{core}" opacity="0.88" stroke="none"/>'
            f"</g>"
        )

    # 4. Bold cross-parry X-clash blades cutting diagonally across the epicenter
    for p_rot in (-34.0, 34.0):
        bl = (96.0 + 24.0 * exp) * sc
        bw = (13.5 * (1.0 - 0.25 * u)) * sc
        pts_blade = [(-bl, 0.0), (-bl * 0.42, 0.0), (0.0, 0.0), (bl * 0.42, 0.0), (bl, 0.0)]
        ink_bw = [0.0, bw * 0.72, bw * 1.28, bw * 0.72, 0.0]
        verm_bw = [0.0, bw * 0.54, bw * 0.96, bw * 0.54, 0.0]
        core_bw = [0.0, bw * 0.26, bw * 0.48, bw * 0.26, 0.0]
        parts.append(
            f'<g transform="rotate({p_rot:.1f})">'
            f'<path d="{_tapered_ribbon_path(pts_blade, ink_bw)}" fill="{ink_edge}" opacity="0.72" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts_blade, verm_bw)}" fill="{verm}" opacity="0.88" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts_blade, core_bw)}" fill="{core}" opacity="0.96" stroke="none"/>'
            f"</g>"
        )

    # 5. Multi-layered jagged hand-drawn crayon starburst (ink -> vermilion -> saffron-gold -> ivory)
    def _starburst_poly(n_spikes: int, r_outer_base: float, r_inner_base: float, rot_off: float, s_off: int) -> str:
        pts_s = []
        for i in range(n_spikes * 2):
            ang = math.radians(i * (180.0 / n_spikes) + rot_off)
            if i % 2 == 0:
                rr = r_outer_base * (0.74 + 0.46 * _hash01(i + s_off, sd))
            else:
                rr = r_inner_base * (0.82 + 0.30 * _hash01(i + s_off + 30, sd))
            pts_s.append((math.cos(ang) * rr, math.sin(ang) * rr))
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_s)

    p_ink = _starburst_poly(14, 102.0 * star_scale, 31.0 * star_scale, 8.0, 10)
    p_outer = _starburst_poly(14, 94.0 * star_scale, 28.0 * star_scale, 8.0, 10)
    p_mid = _starburst_poly(12, 70.0 * star_scale, 22.0 * star_scale, 21.0, 50)
    p_inner = _starburst_poly(10, 42.0 * star_scale, 15.0 * star_scale, 5.0, 90)

    parts.append(
        f'<polygon points="{p_ink}" fill="{ink_edge}" stroke="none" opacity="0.86"/>'
        f'<polygon points="{p_outer}" fill="{verm}" stroke="{ink_edge}" '
        f'stroke-width="{max(1.4, 2.2 * sc):.1f}" stroke-linejoin="round" opacity="0.94"/>'
        f'<polygon points="{p_mid}" fill="{col}" stroke="{verm}" '
        f'stroke-width="{max(1.2, 1.8 * sc):.1f}" stroke-linejoin="round" opacity="0.96"/>'
        f'<polygon points="{p_inner}" fill="{core}" stroke="none" opacity="0.98"/>'
    )

    # 6. Crackling energy arcs snapping off the impact core
    for k in range(5):
        ang = math.radians(k * 72.0 + 18.0 + (_hash01(k + 120, sd) - 0.5) * 18.0)
        arc_len = (64.0 + 36.0 * _hash01(k + 130, sd)) * sc * (0.62 + 0.42 * exp)
        apts = [(0.0, 0.0)]
        for st in range(1, 5):
            fr = st / 4.0
            jit = (_hash01(k * 9 + st, sd) - 0.5) * 20.0 * sc
            px = math.cos(ang) * arc_len * fr - math.sin(ang) * jit
            py = math.sin(ang) * arc_len * fr + math.cos(ang) * jit
            apts.append((px, py))
        ad = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in apts)
        parts.append(
            f'<path d="{ad}" fill="none" stroke="{ink_edge}" stroke-width="{max(2.4, 5.0 * sc):.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.48"/>'
            f'<path d="{ad}" fill="none" stroke="{verm}" stroke-width="{max(1.8, 3.4 * sc):.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
            f'<path d="{ad}" fill="none" stroke="{glint}" stroke-width="{max(1.1, 1.8 * sc):.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>'
        )

    # 7. Flying faceted spark chips & tapered streaks shooting outward (bounded cleanly)
    for k in range(16):
        ang = math.radians(k * (360.0 / 16.0) + (_hash01(k + 150, sd) - 0.5) * 14.0)
        d0 = min(124.0 * sc, (48.0 + 54.0 * _hash01(k + 165, sd) + 22.0 * exp) * sc)
        tail = (14.0 + 16.0 * _hash01(k + 180, sd)) * sc
        x1, y1 = math.cos(ang) * d0, math.sin(ang) * d0
        x0, y0 = math.cos(ang) * max(12.0 * sc, d0 - tail), math.sin(ang) * max(12.0 * sc, d0 - tail)
        ecol = core if k % 3 == 0 else (col if k % 3 == 1 else verm)
        parts.append(_tapered_streak(x0, y0, x1, y1, (1.8 + 1.2 * (k % 2)) * sc, ecol, opacity=0.90))
        if k % 4 == 0:
            parts.append(
                _diamond_glint(x1, y1, (7.0 + 3.5 * _hash01(k + 190, sd)) * sc, core, opacity=0.96, rot=math.degrees(ang))
            )
        else:
            parts.append(
                _spark_chip(
                    x1,
                    y1,
                    (3.2 + 2.8 * _hash01(k + 200, sd)) * sc,
                    math.degrees(ang),
                    fill=col if k % 2 == 0 else verm,
                    ink_col=ink_edge,
                    opacity=0.95,
                    core_fill=core,
                )
            )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 5. FRONT AURA FLARE — rising divine shakti/raudra flame-petal energy aura
# ===========================================================================

_AURA_STYLES: Dict[str, Dict[str, str]] = {
    "divine": dict(outer="#d67a34", mid="#eba834", inner="#f2d694", core="#f7edd8", ink="#4a2414"),
    "raudra": dict(outer="#9e241e", mid="#c94236", inner="#e8a838", core="#f7edd8", ink="#2a1426"),
    "shakti": dict(outer="#c94236", mid="#dc8234", inner="#f0c888", core="#f7edd8", ink="#3a182a"),
    "cosmic": dict(outer="#4f5e6e", mid="#769aa2", inner="#ded7c8", core="#f6ead2", ink="#1f1840"),
    "shaiva": dict(outer="#4f6078", mid="#8ca6ae", inner="#ebe1d6", core="#f7edd8", ink="#221638"),
    "vaishnava": dict(outer="#c88a28", mid="#e8b848", inner="#f2dfc0", core="#f7edd8", ink="#4a2e14"),
}


def _flame_petal_path(
    bx: float,
    by: float,
    height: float,
    width: float,
    lean: float,
    wave: float,
    sharpness: float = 0.0,
) -> str:
    """Sinuous Indian lotus-flame / shakti tongue rising from a smoothly rounded base at (bx, by)."""
    tx = bx + lean
    ty = by - height
    c1x = bx - width * 1.05 + wave * 0.72
    c1y = by - height * (0.32 - 0.05 * sharpness)
    c2x = bx - width * (0.34 - 0.14 * sharpness) + lean * 0.62 - wave * 0.95
    c2y = by - height * 0.70
    c3x = bx + width * (0.34 - 0.14 * sharpness) + lean * 0.62 - wave * 0.55
    c3y = by - height * 0.70
    c4x = bx + width * 1.05 + wave * 0.72
    c4y = by - height * (0.32 - 0.05 * sharpness)
    base_dip = width * 0.34
    return (
        f"M{bx - width * 0.48:.1f} {by:.1f} "
        f"C{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {tx:.1f} {ty:.1f} "
        f"C{c3x:.1f} {c3y:.1f} {c4x:.1f} {c4y:.1f} {bx + width * 0.48:.1f} {by:.1f} "
        f"Q{bx:.1f} {by + base_dip:.1f} {bx - width * 0.48:.1f} {by:.1f} Z"
    )


def front_aura_flare(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    color: str = "#d67a34",
    style: str = "divine",
    seed: int = 5,
) -> str:
    """Rising front-facing divine shakti/raudra flame-petal energy aura framing a warrior or deity.

    Designed to sit naturally behind (or around) a front-view `crayon_human.Figure` centered at `(cx, cy)`.
    Upgraded with bold warm-crayon ink-tapered flame silhouettes, layered ivory-gold-vermilion
    inner tongues, and rising faceted spark chips.

    Args:
        cx, cy: Center of the framed warrior/deity torso in canvas coordinates.
        phase: Continuous animation phase in [0.0, 1.0] (drives flame lick, shimmer, and rising embers).
        scale: Uniform scale multiplier.
        color: Primary outer aura hue (blended harmoniously with the chosen `style` preset).
        style: Aura mood preset: "divine", "raudra", "shakti", "cosmic", "shaiva", or "vaishnava".
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _safe_float(phase, 0.5)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 5)

    st_key = (style or "divine").strip().lower()
    pal = dict(_AURA_STYLES.get(st_key, _AURA_STYLES["divine"]))

    user_col = _crayon_safe(color)
    if st_key == "divine" and user_col != _crayon_safe("#d67a34"):
        pal["outer"] = user_col
        pal["mid"] = _blend(user_col, SAFFRON, 0.42)
        pal["inner"] = _blend(user_col, BUTTER_CREAM, 0.58)
    elif st_key not in _AURA_STYLES:
        pal["outer"] = user_col
        pal["mid"] = _blend(user_col, BUTTER_CREAM, 0.35)
        pal["inner"] = _blend(user_col, CREAM_CORE, 0.65)

    is_fierce = st_key in ("raudra", "shakti")
    sharp = 0.78 if is_fierce else 0.22
    cyc = (u % 1.0) * 2.0 * math.pi
    pulse = 1.0 + 0.045 * math.sin(cyc)

    gid_outer = _uid("auo")
    gid_inner = _uid("aui")
    gid_core = _uid("auc")
    gdefs = (
        f"<defs>"
        f'<linearGradient id="{gid_outer}" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["outer"]}" stop-opacity="0.94"/>'
        f'<stop offset="52%" stop-color="{pal["mid"]}" stop-opacity="0.86"/>'
        f'<stop offset="100%" stop-color="{pal["inner"]}" stop-opacity="0.28"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gid_inner}" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["mid"]}" stop-opacity="0.92"/>'
        f'<stop offset="55%" stop-color="{pal["inner"]}" stop-opacity="0.86"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="0.32"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gid_core}" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["inner"]}" stop-opacity="0.92"/>'
        f'<stop offset="65%" stop-color="{pal["core"]}" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="0.24"/>'
        f"</linearGradient>"
        f"</defs>"
    )

    parts: List[str] = [
        f'<g data-fx="front_aura_flare" data-style="{st_key}" '
        f'transform="translate({cx_f:.1f} {cy_f:.1f})" pointer-events="none">',
        gdefs,
    ]

    # 1. Soft rising ambient prabhamandala radiance behind figure
    parts.append(
        _rad_glow(
            0.0,
            -10.0 * sc,
            175.0 * sc * pulse,
            210.0 * sc * pulse,
            [
                (0.0, pal["core"], 0.56),
                (0.34, pal["mid"], 0.38),
                (0.68, pal["outer"], 0.18),
                (1.0, pal["outer"], 0.0),
            ],
            prefix="aub",
        )
    )

    # 2. Sacred prabhamandala halo ring behind upper shoulders/head
    halo_y = -60.0 * sc
    halo_r = 96.0 * sc * pulse
    halo_pts = _wobbly_ellipse_pts(0.0, halo_y, halo_r, halo_r * 0.96, n=36, wobble=0.018, seed=sd)
    parts.append(
        f'<path d="{_smooth_closed_path(halo_pts)}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{max(2.6, 6.6 * sc):.1f}" opacity="0.38"/>'
        f'<path d="{_smooth_closed_path(halo_pts)}" fill="none" stroke="{pal["mid"]}" '
        f'stroke-width="{max(2.0, 4.8 * sc):.1f}" opacity="0.62"/>'
        f'<path d="{_smooth_closed_path(halo_pts)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{max(1.2, 2.2 * sc):.1f}" stroke-dasharray="{14 * sc:.1f} {8 * sc:.1f}" '
        f'opacity="0.84"/>'
    )

    # 3. Ground-level perspective energy ring + warm base glow
    base_y = 148.0 * sc
    base_pts = _wobbly_ellipse_pts(0.0, base_y, 130.0 * sc * pulse, 31.0 * sc * pulse, n=32, wobble=0.022, seed=sd + 3)
    parts.append(
        _rad_glow(
            0.0,
            base_y,
            134.0 * sc,
            36.0 * sc,
            [(0.0, pal["inner"], 0.58), (0.55, pal["outer"], 0.32), (1.0, pal["outer"], 0.0)],
            prefix="aug",
        )
        + f'<path d="{_smooth_closed_path(base_pts)}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{max(2.4, 6.2 * sc):.1f}" opacity="0.45"/>'
        f'<path d="{_smooth_closed_path(base_pts)}" fill="none" stroke="{pal["mid"]}" '
        f'stroke-width="{max(1.8, 4.2 * sc):.1f}" opacity="0.78"/>'
        f'<path d="{_smooth_closed_path(base_pts)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{max(1.2, 2.0 * sc):.1f}" stroke-dasharray="{18 * sc:.1f} {10 * sc:.1f}" '
        f'opacity="0.86"/>'
    )

    # 4. Outer crown of tall sinuous rising flame-petals with bold warm-crayon ink contour
    outer_specs = [
        (-94.0, 140.0, 182.0, 45.0, -38.0, -1.0),
        (94.0, 140.0, 182.0, 45.0, 38.0, 1.0),
        (-68.0, 148.0, 250.0, 52.0, -26.0, -1.0),
        (68.0, 148.0, 250.0, 52.0, 26.0, 1.0),
        (-40.0, 150.0, 296.0, 56.0, -15.0, -0.7),
        (40.0, 150.0, 296.0, 56.0, 15.0, 0.7),
        (0.0, 148.0, 316.0, 66.0, 0.0, 0.3),
    ]
    for idx, (xo, yo, ht, wd, lean0, wdir) in enumerate(outer_specs):
        sway = (wdir * (16.0 if is_fierce else 11.0) + math.sin(cyc + idx * 1.15 + sd) * (12.0 if is_fierce else 8.0)) * sc
        h_mod = ht * (0.94 + 0.10 * math.sin(cyc * 1.5 + idx * 0.9)) * sc
        d_pet = _flame_petal_path(
            xo * sc, yo * sc, h_mod, wd * sc, lean0 * sc + sway * 0.45, sway, sharpness=sharp
        )
        parts.append(
            f'<path d="{d_pet}" fill="url(#{gid_outer})" stroke="{pal["ink"]}" '
            f'stroke-width="{max(1.8, 3.0 * sc):.1f}" stroke-opacity="0.62" stroke-linejoin="round"/>'
        )

    # 5. Mid/inner vibrant lotus-flame tongues + incandescent ivory core tongues
    inner_specs = [
        (-72.0, 148.0, 154.0, 33.0, -21.0, -0.9),
        (72.0, 148.0, 154.0, 33.0, 21.0, 0.9),
        (-42.0, 152.0, 214.0, 38.0, -10.0, -0.6),
        (42.0, 152.0, 214.0, 38.0, 10.0, 0.6),
        (-16.0, 152.0, 242.0, 36.0, -5.0, -0.3),
        (16.0, 152.0, 242.0, 36.0, 5.0, 0.3),
    ]
    for idx, (xo, yo, ht, wd, lean0, wdir) in enumerate(inner_specs):
        sway = (wdir * (12.0 if is_fierce else 8.0) + math.cos(cyc + idx * 1.35 + sd) * (10.0 if is_fierce else 6.0)) * sc
        h_mod = ht * (0.92 + 0.12 * math.cos(cyc * 2.0 + idx * 1.2)) * sc
        d_pet = _flame_petal_path(
            xo * sc, yo * sc, h_mod, wd * sc, lean0 * sc + sway * 0.40, sway, sharpness=sharp * 0.85
        )
        parts.append(f'<path d="{d_pet}" fill="url(#{gid_inner})" stroke="none" opacity="0.88"/>')
        if idx >= 2:
            d_core = _flame_petal_path(
                xo * sc, yo * sc, h_mod * 0.68, wd * 0.50 * sc, (lean0 * 0.7) * sc + sway * 0.28, sway * 0.7, sharpness=sharp
            )
            parts.append(f'<path d="{d_core}" fill="url(#{gid_core})" stroke="none" opacity="0.84"/>')

    # 6. Crayon dry-brush ascending energy wisps hugging the outer silhouette
    for side in (-1.0, 1.0):
        for k in range(2):
            wpts = []
            for s in range(7):
                t = s / 6.0
                wx = side * (90.0 + k * 20.0 - 26.0 * t + math.sin(t * 4.5 + cyc + k) * 14.0) * sc
                wy = (142.0 - 275.0 * t) * sc
                wpts.append((wx, wy))
            parts.append(
                f'<path d="{_smooth_open_path(wpts)}" fill="none" stroke="{pal["core"] if k == 0 else pal["mid"]}" '
                f'stroke-width="{max(1.3, (2.8 - 0.7 * k) * sc):.1f}" '
                f'stroke-dasharray="{(22 - k * 5) * sc:.1f} {(10 + k * 4) * sc:.1f}" '
                f'stroke-linecap="round" opacity="{0.76 - 0.14 * k:.2f}"/>'
            )

    # 7. Rising sacred spark chips & diamond glints drifting upward
    for k in range(14):
        frac = ((k / 14.0) + (u % 1.0) * 0.85) % 1.0
        side_x = (_hash01(k + 10, sd) - 0.5) * 228.0 * sc
        drift_x = side_x + math.sin(frac * 5.0 + k) * 15.0 * sc
        ey = (142.0 - 322.0 * frac) * sc
        e_op = math.sin(math.pi * frac) * 0.94
        er = (2.4 + 2.4 * _hash01(k + 30, sd)) * sc
        if k % 4 == 0:
            parts.append(_diamond_glint(drift_x, ey, er * 2.5, pal["core"], opacity=e_op, rot=0.0))
        elif k % 2 == 0:
            parts.append(
                _spark_chip(
                    drift_x,
                    ey,
                    er * 1.4,
                    -90.0 + math.sin(frac * 6.0 + k) * 22.0,
                    fill=pal["inner"],
                    ink_col=pal["ink"],
                    opacity=e_op,
                    core_fill=pal["core"],
                )
            )
        else:
            ecol = pal["core"] if k % 3 == 0 else (pal["inner"] if k % 3 == 1 else pal["mid"])
            parts.append(
                f'<circle cx="{drift_x:.1f}" cy="{ey:.1f}" r="{er:.1f}" '
                f'fill="{ecol}" stroke="none" opacity="{e_op:.3f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 6. FRONT CROSS-PARRY BURST — close-quarters weapon parry X-clash & sparks
# ===========================================================================

def front_cross_parry_burst(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    angle: float = 0.0,
    color: str = "#e8a838",
    accent: str = "#c94236",
    seed: int = 6,
) -> str:
    """Close-quarters crossed weapon parry X-flash with dual shock collars and flying spark chips.

    Ideal for front-view sword/trishula/gada parries, multi-arm weapon blocks, and high-impact
    steel-on-steel clashes facing the camera.

    Args:
        cx, cy: Exact blade-clash intersection point in canvas coordinates.
        phase: Parry burst progress in [0.0, 1.0].
        scale: Uniform scale multiplier.
        angle: Overall rotation tilt of the X-parry in degrees.
        color: Primary saffron-gold energy core hue.
        accent: Outer vermilion-crimson heat rim hue.
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    ang_f = _safe_float(angle, 0.0)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 6)

    col = _crayon_safe(color)
    verm = _crayon_safe(accent)
    deep = _blend(verm, CRIMSON_DEEP, 0.52)
    ink_col = _blend(deep, INK, 0.72)

    exp = _ease_out_cubic(min(1.0, u * 1.28))
    fade = 1.0 - max(0.0, (u - 0.68) / 0.32) * 0.78

    parts: List[str] = [
        f'<g data-fx="front_cross_parry_burst" transform="translate({cx_f:.1f} {cy_f:.1f}) rotate({ang_f:.1f})" '
        f'opacity="{fade:.3f}" pointer-events="none">'
    ]

    # 1. Radiant parry core bloom
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            122.0 * sc,
            122.0 * sc,
            [(0.0, CREAM_CORE, 0.92), (0.30, col, 0.56), (0.65, verm, 0.24), (1.0, deep, 0.0)],
            prefix="cpb",
        )
    )

    # 2. Dual foreshortened counter-tilted shockwave rings
    for idx, (r_rot, r_mult) in enumerate(((-28.0, 1.0), (28.0, 0.80))):
        rx = (48.0 + 62.0 * exp) * r_mult * sc
        ry = rx * 0.36
        pts = _wobbly_ellipse_pts(0.0, 0.0, rx, ry, n=28, wobble=0.018, seed=sd + idx * 5)
        parts.append(
            f'<g transform="rotate({r_rot:.1f})">'
            f'<path d="{_smooth_closed_path(pts)}" fill="none" stroke="{ink_col}" '
            f'stroke-width="{max(2.0, (6.0 - idx) * (1.0 - 0.3 * u) * sc):.1f}" opacity="0.58"/>'
            f'<path d="{_smooth_closed_path(pts)}" fill="none" stroke="{verm if idx == 0 else col}" '
            f'stroke-width="{max(1.4, (3.8 - 0.6 * idx) * (1.0 - 0.3 * u) * sc):.1f}" '
            f'stroke-dasharray="{26 * sc:.1f} {10 * sc:.1f}" opacity="0.86"/>'
            f'<path d="{_tapered_arc_ring_path(rx, ry, -10.0 + u * 50.0, 145.0 + u * 50.0, max_hw=3.2 * sc, steps=14, seed=sd + idx)}" '
            f'fill="{CREAM_CORE}" opacity="0.90" stroke="none"/>'
            f"</g>"
        )

    # 3. Bold intersecting X-parry energy blades (ink -> vermilion -> gold -> ivory core)
    for b_idx, b_rot in enumerate((-38.0, 38.0)):
        bl = (108.0 + 26.0 * exp) * (1.0 if b_idx == 0 else 0.92) * sc
        bw = (18.0 * (1.0 - 0.22 * u)) * sc
        pts = [(-bl, 0.0), (-bl * 0.45, 0.0), (0.0, 0.0), (bl * 0.45, 0.0), (bl, 0.0)]
        w_ink = [0.0, bw * 0.72, bw * 1.24, bw * 0.72, 0.0]
        w_verm = [0.0, bw * 0.56, bw * 0.96, bw * 0.56, 0.0]
        w_gold = [0.0, bw * 0.38, bw * 0.66, bw * 0.38, 0.0]
        w_core = [0.0, bw * 0.18, bw * 0.34, bw * 0.18, 0.0]
        parts.append(
            f'<g transform="rotate({b_rot:.1f})">'
            f'<path d="{_tapered_ribbon_path(pts, w_ink)}" fill="{ink_col}" opacity="0.86" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts, w_verm)}" fill="{verm}" opacity="0.94" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts, w_gold)}" fill="{col}" opacity="0.96" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts, w_core)}" fill="{CREAM_CORE}" opacity="0.98" stroke="none"/>'
            f"</g>"
        )

    # 4. Crisp central parry diamond flare
    flare_r = (36.0 + 14.0 * math.sin(math.pi * u)) * sc
    parts.append(_diamond_glint(0.0, 0.0, flare_r * 1.15, ink_col, opacity=0.52, rot=0.0))
    parts.append(_diamond_glint(0.0, 0.0, flare_r, CREAM_CORE, opacity=0.98, rot=0.0))
    parts.append(_diamond_glint(0.0, 0.0, flare_r * 0.68, col, opacity=0.90, rot=45.0))

    # 5. Directional flying spark chips erupting out of the 4 parry quadrants
    for k in range(18):
        quad = (k % 4) * 90.0
        ang = math.radians(quad + (_hash01(k + 10, sd) - 0.5) * 34.0)
        d0 = (26.0 + 58.0 * _hash01(k + 30, sd) + 30.0 * exp) * sc
        d1 = min(132.0 * sc, d0 + (16.0 + 18.0 * _hash01(k + 50, sd)) * sc)
        x0, y0 = math.cos(ang) * d0, math.sin(ang) * d0
        x1, y1 = math.cos(ang) * d1, math.sin(ang) * d1
        scol = CREAM_CORE if k % 3 == 0 else (col if k % 3 == 1 else verm)
        parts.append(_tapered_streak(x0, y0, x1, y1, (1.8 + 1.4 * (k % 2)) * sc, scol, opacity=0.92))
        parts.append(
            _spark_chip(
                x1,
                y1,
                (3.4 + 2.8 * _hash01(k + 70, sd)) * sc,
                math.degrees(ang),
                fill=col if k % 2 == 0 else verm,
                ink_col=ink_col,
                opacity=0.96,
                core_fill=CREAM_CORE,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 7. FRONT SHOCKWAVE CONE — conical Z-axis perspective blast rushing at camera
# ===========================================================================

def front_shockwave_cone(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    angle: float = 0.0,
    color: str = "#e07030",
    accent: str = "#f7edd8",
    aspect: float = 0.82,
    seed: int = 7,
) -> str:
    """Radial Z-axis shockwave cone rushing directly toward the camera lens.

    Features a vanishing-point focal blast, perspective-flared conical flutes, bold warm-crayon
    ink-tapered Mach collars, and perspective-scaled flying spark chips.

    Args:
        cx, cy: Deep focal apex of the shockwave cone in canvas coordinates.
        phase: Expansion progress in [0.0, 1.0].
        scale: Uniform scale multiplier.
        angle: Rotation angle of the cone in degrees.
        color: Primary flame-vermilion shockwave hue.
        accent: Incandescent ivory-gold core highlight hue.
        aspect: Vertical/horizontal perspective squash ratio.
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _clamp01(phase)
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    ang_f = _safe_float(angle, 0.0)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 7)
    asp = _clamp(_safe_float(aspect, 0.82), 0.45, 1.15)

    col = _crayon_safe(color)
    acc = _crayon_safe(accent)
    verm = _blend(col, VERMILION, 0.56)
    gold = _blend(col, SAFFRON, 0.54)
    deep = _blend(verm, CRIMSON_DEEP, 0.52)
    ink_col = _blend(deep, INK, 0.70)

    exp = _ease_out_cubic(min(1.0, u * 1.18))
    fade = 1.0 - max(0.0, (u - 0.78) / 0.22) * 0.74

    parts: List[str] = [
        f'<g data-fx="front_shockwave_cone" transform="translate({cx_f:.1f} {cy_f:.1f}) rotate({ang_f:.1f})" '
        f'opacity="{fade:.3f}" pointer-events="none">'
    ]

    # 1. Deep conical tunnel radiance
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            128.0 * sc,
            128.0 * sc * asp,
            [(0.0, CREAM_CORE, 0.88), (0.30, gold, 0.54), (0.64, verm, 0.24), (1.0, deep, 0.0)],
            prefix="swc",
        )
    )

    # 2. Perspective conical Mach flutes fanning from deep apex out toward camera
    for k in range(16):
        th = math.radians(k * 22.5 + (_hash01(k, sd) - 0.5) * 6.0)
        r0 = (14.0 + 10.0 * _hash01(k + 10, sd)) * sc
        r1 = (92.0 + 34.0 * _hash01(k + 25, sd) + 10.0 * exp) * sc
        hw = (3.4 + 2.6 * (k % 3)) * sc
        parts.append(
            f'<path d="{_needle_ray_path(th, r0, r1 * 1.02, hw * 1.32, aspect=asp)}" '
            f'fill="{ink_col}" opacity="0.45" stroke="none"/>'
            f'<path d="{_needle_ray_path(th, r0, r1, hw, aspect=asp)}" '
            f'fill="{gold if k % 2 == 0 else verm}" opacity="{0.50 + 0.22 * (k % 2):.2f}" stroke="none"/>'
        )

    # 3. Staggered perspective Mach pressure collars (outer collars shift slightly forward & bolder)
    for idx in range(4):
        z_t = (idx + 0.35 + u * 0.55) / 4.2
        rx = (24.0 + 102.0 * _ease_out_cubic(min(1.0, z_t))) * sc
        ry = rx * asp
        z_w = (3.2 + 5.8 * (idx / 3.0)) * sc
        op = (0.94 - 0.14 * idx) * (1.0 - 0.30 * max(0.0, z_t - 0.75))
        pts = _wobbly_ellipse_pts(0.0, 0.0, rx, ry, n=32, wobble=0.015, seed=sd + idx * 9)
        rd = _smooth_closed_path(pts)
        parts.append(
            f'<path d="{rd}" fill="none" stroke="{ink_col}" stroke-width="{z_w + 3.0 * sc:.1f}" opacity="{op * 0.56:.3f}"/>'
            f'<path d="{rd}" fill="none" stroke="{verm if idx % 2 == 0 else gold}" stroke-width="{z_w:.1f}" opacity="{op * 0.86:.3f}"/>'
        )
        # Bold tapered crescent shock lips on alternating sides
        for s_i in range(2):
            d0 = idx * 55.0 + s_i * 180.0 + u * 65.0
            parts.append(
                f'<path d="{_tapered_arc_ring_path(rx, ry, d0, d0 + 108.0, max_hw=z_w * 0.72, steps=16, seed=sd + idx * 7 + s_i)}" '
                f'fill="{acc}" opacity="{op * 0.90:.3f}" stroke="none"/>'
            )

    # 4. Vanishing-point focal blast core
    core_r = (22.0 + 10.0 * math.sin(math.pi * u)) * sc
    parts.append(_diamond_glint(0.0, 0.0, core_r * 1.55, CREAM_CORE, opacity=0.98, rot=0.0))
    parts.append(_diamond_glint(0.0, 0.0, core_r * 0.96, verm, opacity=0.82, rot=45.0))

    # 5. Perspective-scaled flying spark chips rushing out of the cone toward the viewer
    for k in range(14):
        th = math.radians(k * (360.0 / 14.0) + 12.0 + (_hash01(k + 50, sd) - 0.5) * 12.0)
        z_frac = 0.35 + 0.65 * _hash01(k + 70, sd)
        d0 = (32.0 + 62.0 * z_frac + 18.0 * exp) * sc
        d1 = min(126.0 * sc, d0 + (12.0 + 18.0 * z_frac) * sc)
        x0, y0 = math.cos(th) * d0, math.sin(th) * d0 * asp
        x1, y1 = math.cos(th) * d1, math.sin(th) * d1 * asp
        parts.append(
            _tapered_streak(x0, y0, x1, y1, (1.4 + 2.0 * z_frac) * sc, CREAM_CORE if k % 3 == 0 else gold, opacity=0.90)
        )
        parts.append(
            _spark_chip(
                x1,
                y1,
                (2.6 + 3.6 * z_frac) * sc,
                math.degrees(math.atan2(y1 - y0, x1 - x0)),
                fill=gold if k % 2 == 0 else verm,
                ink_col=ink_col,
                opacity=0.95,
                core_fill=CREAM_CORE,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# 8. FRONT MULTI-ARM BARRAGE — staggered foreshortened flurry of weapon smears
# ===========================================================================

def front_multiarm_barrage(
    cx: float,
    cy: float,
    phase: float = 0.5,
    scale: float = 1.0,
    arms: int = 6,
    color: str = "#e8a838",
    accent: str = "#c94236",
    seed: int = 8,
) -> str:
    """Frenetic multi-arm close-quarters flurry of foreshortened weapon & fist slash smears.

    Designed for multi-armed deities and warriors (Durga, Kali, Shiva, Ravana, Kartavirya)
    unleashing rapid front-view strikes toward the camera.

    Args:
        cx, cy: Center of the multi-arm combat flurry in canvas coordinates.
        phase: Continuous flurry cycle phase in [0.0, 1.0].
        scale: Uniform scale multiplier.
        arms: Number of active strike arcs in the barrage (clamped to 2..12).
        color: Primary saffron-gold blade energy hue.
        accent: Vermilion-crimson heat rim hue.
        seed: Deterministic variation seed.

    Returns:
        Valid SVG `<g>` fragment string.
    """
    u = _safe_float(phase, 0.5) % 1.0
    cx_f, cy_f = _safe_coord(cx), _safe_coord(cy)
    sc = _safe_scale(scale, 1.0)
    sd = _safe_seed(seed, 8)
    n_arms = max(2, min(12, _safe_seed(arms, 6)))

    col = _crayon_safe(color)
    verm = _crayon_safe(accent)
    deep = _blend(verm, CRIMSON_DEEP, 0.54)
    ink_col = _blend(deep, INK, 0.72)

    parts: List[str] = [
        f'<g data-fx="front_multiarm_barrage" data-arms="{n_arms}" '
        f'transform="translate({cx_f:.1f} {cy_f:.1f})" pointer-events="none">'
    ]

    # 1. Central flurry kinetic aura glow
    parts.append(
        _rad_glow(
            0.0,
            0.0,
            138.0 * sc,
            116.0 * sc,
            [(0.0, CREAM_CORE, 0.42), (0.42, col, 0.28), (0.76, verm, 0.14), (1.0, deep, 0.0)],
            prefix="mab",
        )
    )

    # 2. Staggered foreshortened multi-arm crescent strike smears arranged symmetrically left/right
    for i in range(n_arms):
        side = -1.0 if i % 2 == 0 else 1.0
        tier = (i // 2) / max(1.0, (n_arms - 1) / 2.0)  # 0.0 .. 1.0 from top to bottom
        local_u = (u + i * (1.0 / n_arms)) % 1.0
        env = math.sin(math.pi * local_u) ** 0.72
        if env < 0.08:
            continue

        # Position each arm's strike arc around the torso fan without clipping outer borders
        ox = side * (42.0 + 38.0 * (0.4 + 0.6 * math.sin(math.pi * tier))) * sc
        oy = (-66.0 + 132.0 * tier) * sc
        tilt = side * (-36.0 + 64.0 * tier) + (local_u - 0.5) * 18.0 * side

        rx = (76.0 + 26.0 * _hash01(i + 5, sd)) * sc
        ry = (34.0 + 10.0 * _hash01(i + 15, sd)) * sc
        lead = -140.0 + 148.0 * _ease_out_cubic(local_u)
        tail = lead - (95.0 + 35.0 * env)

        pts: List[Tuple[float, float]] = []
        w_ink: List[float] = []
        w_verm: List[float] = []
        w_gold: List[float] = []
        w_core: List[float] = []
        steps = 16
        for s in range(steps + 1):
            t = s / float(steps)
            rad = math.radians(tail + (lead - tail) * t)
            px = math.cos(rad) * rx * side
            py = math.sin(rad) * ry + 16.0 * sc
            pts.append((px, py))
            prof = (t ** 1.05) * (1.0 - 0.92 * max(0.0, (t - 0.68) / 0.32) ** 1.3)
            hw = (16.5 * (0.75 + 0.35 * env)) * sc * prof
            w_ink.append(hw * 1.42 + 2.0 * sc * math.sin(math.pi * t))
            w_verm.append(hw * 1.15)
            w_gold.append(hw * 0.80)
            w_core.append(hw * 0.36)

        parts.append(
            f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({tilt:.1f})" opacity="{0.28 + 0.72 * env:.3f}">'
            f'<path d="{_tapered_ribbon_path(pts, w_ink)}" fill="{ink_col}" opacity="0.84" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts, w_verm)}" fill="{verm}" opacity="0.92" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts, w_gold)}" fill="{col}" opacity="0.95" stroke="none"/>'
            f'<path d="{_tapered_ribbon_path(pts[3:], w_core[3:])}" fill="{CREAM_CORE}" opacity="0.96" stroke="none"/>'
            f'{_diamond_glint(pts[-1][0], pts[-1][1], (11.0 + 8.0 * env) * sc, CREAM_CORE, opacity=0.95, rot=18.0 * side)}'
            f"</g>"
        )

    # 3. Rapid flying spark chips spraying outward from the multi-arm flurry
    for k in range(14):
        ang = math.radians(k * (360.0 / 14.0) + u * 90.0 + (_hash01(k + 40, sd) - 0.5) * 14.0)
        d0 = (56.0 + 48.0 * _hash01(k + 60, sd)) * sc
        d1 = min(136.0 * sc, d0 + (14.0 + 16.0 * _hash01(k + 80, sd)) * sc)
        x0, y0 = math.cos(ang) * d0, math.sin(ang) * d0 * 0.76
        x1, y1 = math.cos(ang) * d1, math.sin(ang) * d1 * 0.76
        parts.append(
            _tapered_streak(x0, y0, x1, y1, (1.6 + 1.2 * (k % 2)) * sc, CREAM_CORE if k % 3 == 0 else col, opacity=0.88)
        )
        parts.append(
            _spark_chip(
                x1,
                y1,
                (3.0 + 2.4 * _hash01(k + 95, sd)) * sc,
                math.degrees(math.atan2(y1 - y0, x1 - x0)),
                fill=col if k % 2 == 0 else verm,
                ink_col=ink_col,
                opacity=0.94,
                core_fill=CREAM_CORE,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ===========================================================================
# UNIFIED DISPATCHER & REGISTRY
# ===========================================================================

FRONT_FX: Dict[str, Callable[..., str]] = {
    "slash_arc": front_slash_arc,
    "thrust_rings": front_thrust_rings,
    "ground_shatter": front_ground_shatter,
    "impact_burst": front_impact_burst,
    "aura_flare": front_aura_flare,
    "cross_parry_burst": front_cross_parry_burst,
    "shockwave_cone": front_shockwave_cone,
    "multiarm_barrage": front_multiarm_barrage,
}


def render_front_fx(name: str, cx: float, cy: float, phase: float = 0.5, **kwargs: Any) -> str:
    """Unified dispatcher for front-view perspective combat VFX primitives.

    Accepts canonical names (`"slash_arc"`, `"thrust_rings"`, `"ground_shatter"`,
    `"impact_burst"`, `"aura_flare"`, `"cross_parry_burst"`, `"shockwave_cone"`,
    `"multiarm_barrage"`) as well as `"front_"`-prefixed aliases.
    """
    key = (name or "").strip().lower()
    if key.startswith("front_"):
        key = key[6:]
    if key not in FRONT_FX:
        valid = ", ".join(sorted(FRONT_FX.keys()))
        raise ValueError(f"Unknown front FX primitive {name!r}. Valid choices: {valid}")
    return FRONT_FX[key](cx, cy, phase=phase, **kwargs)


# ===========================================================================
# STRUCTURED USAGE NOTES & DIRECTING GUIDE
# ===========================================================================

COMBAT_FRONT_FX_USAGE_NOTES: Dict[str, Any] = {
    "module": "combat_front_fx.py",
    "version": "44.0.0",
    "palette_contract": {
        "style": "Warm grainy Shin-chan crayon / Indian folk-art sakuga",
        "forbidden": ["pure black (zero-luma black)", "pure white (full-luma white)", "neon RGB", "cold cyan (H 175-205, S>0.55)"],
        "energy_stack": ["ink silhouette (#2a1f45 / #4a1c1c)", "vermilion heat (#c94236)", "saffron gold (#e8a838)", "ivory core (#f7edd8)"],
    },
    "safety_guarantees": [
        "All numeric parameters (phase, cx, cy, scale, angle, tilt, aspect) are NaN/Inf-guarded.",
        "Every SVG gradient and clipPath ID is allocated via monotonic `_uid()` with zero collisions.",
        "Outer FX radii are cleanly bounded for zero border clipping in standard 16:9 and 2x2 review panels.",
        "100% backward compatible with all v10-v43 call signatures and FRONT_FX registry keys.",
    ],
    "layering_order": [
        "1. Background / battlefield sky & ground",
        "2. `front_aura_flare` (behind warrior/deity torso)",
        "3. `front_ground_shatter` (anchored at warrior's feet)",
        "4. Front-view `crayon_human.Figure` / multi-arm deity",
        "5. `front_multiarm_barrage` / `front_slash_arc` / `front_thrust_rings` / `front_shockwave_cone`",
        "6. `front_cross_parry_burst` / `front_impact_burst` (topmost foreground clash plane)",
    ],
    "primitives": {
        "front_slash_arc": {
            "role": "Foreshortened crescent weapon cleave sweeping across the camera plane.",
            "peak_phase": "0.35-0.65",
            "sfx_pairing": "sword_slash / blade_whoosh",
        },
        "front_thrust_rings": {
            "role": "3D Z-axis perspective shockwave cone & sonic rings for trishula/spear/fist thrusts.",
            "peak_phase": "0.30-0.68",
            "sfx_pairing": "sonic_boom / energy_beam",
        },
        "front_ground_shatter": {
            "role": "Perspective crater fissures with glowing seams, dust collars, and tumbling earth shards.",
            "peak_phase": "0.25-0.60",
            "sfx_pairing": "ground_shatter / heavy_impact",
        },
        "front_impact_burst": {
            "role": "High-energy front clash starburst with cross-parry blades and faceted spark chips.",
            "peak_phase": "0.30-0.58",
            "sfx_pairing": "weapon_clash / thunder_crack",
        },
        "front_aura_flare": {
            "role": "Continuous looping rising lotus-flame shakti/raudra aura framing a front-view figure.",
            "peak_phase": "0.00-1.00 (seamless cyclic)",
            "sfx_pairing": "divine_aura / fire_roar",
        },
        "front_cross_parry_burst": {
            "role": "Close-quarters steel-on-steel X-parry flash with dual foreshortened shock rings.",
            "peak_phase": "0.25-0.55",
            "sfx_pairing": "sword_clash / metal_parry",
        },
        "front_shockwave_cone": {
            "role": "Conical Z-axis Mach pressure funnel rushing straight toward the camera lens.",
            "peak_phase": "0.30-0.70",
            "sfx_pairing": "shockwave_blast / vajra_boom",
        },
        "front_multiarm_barrage": {
            "role": "Frenetic multi-arm flurry of staggered foreshortened weapon smears for 4-20 armed deities.",
            "peak_phase": "0.00-1.00 (seamless cyclic)",
            "sfx_pairing": "multi_slash_flurry / blade_whoosh",
        },
    },
}

USAGE_NOTES: Dict[str, Any] = COMBAT_FRONT_FX_USAGE_NOTES


# ===========================================================================
# PREVIEW & QA SHOWCASE HELPERS
# ===========================================================================

def _save_svg_or_png(svg_str: str, out_path: str, w: int, h: int) -> str:
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    if out_path.lower().endswith(".png"):
        import cairosvg
        cairosvg.svg2png(
            bytestring=svg_str.encode("utf-8"),
            write_to=out_path,
            output_width=int(w),
            output_height=int(h),
        )
    else:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(svg_str)
    return out_path


def preview_sheet(
    out_path: Optional[str] = None,
    w: int = 1600,
    h: int = 960,
    phase: float = 0.5,
) -> str:
    """Build a 6-panel warm-crayon showcase sheet of front-view combat FX.

    If `out_path` is provided, writes `.svg` or renders `.png` via `cairosvg` and returns `out_path`.
    Otherwise returns the complete standalone SVG string.
    """
    u = _clamp01(phase)
    cols, rows = 3, 2
    pad = 24
    header_h = 68
    cw = (w - pad * (cols + 1)) / cols
    ch = (h - header_h - pad * (rows + 1)) / rows

    cards = [
        (
            "1. front_slash_arc",
            "Foreshortened Crescent Blade Smear",
            lambda x, y: front_slash_arc(x, y - 6.0, phase=u, angle=-24.0, scale=1.02, color="#e8a838", accent="#f2dfc0"),
            NIGHT_VOID,
        ),
        (
            "2. front_thrust_rings",
            "3D Perspective Shockwave Cone &amp; Rings",
            lambda x, y: front_thrust_rings(x, y - 8.0, phase=u, scale=0.98, color="#e07030"),
            NIGHT_VOID,
        ),
        (
            "3. front_ground_shatter",
            "Perspective Cracks &amp; Rising Earth Shards",
            lambda x, y: (
                f'<rect x="{x - cw * 0.46:.1f}" y="{y - 12:.1f}" width="{cw * 0.92:.1f}" height="{ch * 0.36:.1f}" '
                f'rx="8" fill="#d9c29c" opacity="0.45"/>'
                + front_ground_shatter(x, y + 36.0, phase=u, scale=1.02, color="#6d4c3d")
            ),
            "#ead9b8",
        ),
        (
            "4. front_impact_burst",
            "Cross-Parry Starburst &amp; Spark Chips",
            lambda x, y: front_impact_burst(x, y - 10.0, phase=u, scale=0.96, color="#f2b84b"),
            NIGHT_VOID,
        ),
        (
            "5. front_multiarm_barrage",
            "Multi-Arm Close-Quarters Barrage Smears",
            lambda x, y: front_multiarm_barrage(x, y - 6.0, phase=u, scale=1.00, arms=6, color="#e8a838", accent="#c94236"),
            NIGHT_VOID,
        ),
        (
            "6. front_aura_flare (raudra)",
            "Fierce Raudra Flame-Petal Aura Variant",
            lambda x, y: front_aura_flare(x, y + 12.0, phase=u, scale=0.80, color="#9e241e", style="raudra"),
            "#221426",
        ),
    ]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="#f4ead6"/>',
        f'<text x="{w / 2:.1f}" y="42" font-family="DejaVu Sans, sans-serif" font-size="26" '
        f'font-weight="700" text-anchor="middle" fill="#2a1f45">'
        f'Front-View Perspective Combat FX Showcase (phase={u:.2f})</text>',
    ]

    for idx, (title, subtitle, fn, bg_col) in enumerate(cards):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad + col_i * (cw + pad)
        y0 = header_h + pad + row_i * (ch + pad)
        cx = x0 + cw * 0.5
        cy = y0 + ch * 0.48
        cid = _uid("clip")
        is_light = bg_col == "#ead9b8"
        title_col = "#2a1f45" if is_light else "#f4e3c0"
        sub_col = "#5c3d28" if is_light else "#d8c4a0"

        parts.append(
            f'<defs><clipPath id="{cid}">'
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="14"/>'
            f"</clipPath></defs>"
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="14" '
            f'fill="{bg_col}" stroke="#7a4e2c" stroke-width="2.5"/>'
            f'<g clip-path="url(#{cid})">{fn(cx, cy)}</g>'
            f'<text x="{x0 + 16:.1f}" y="{y0 + ch - 30:.1f}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="16" font-weight="700" fill="{title_col}">{title}</text>'
            f'<text x="{x0 + 16:.1f}" y="{y0 + ch - 12:.1f}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="12" fill="{sub_col}">{subtitle}</text>'
        )

    parts.append("</svg>")
    svg_str = "".join(parts)
    if out_path:
        return _save_svg_or_png(svg_str, out_path, w, h)
    return svg_str


def composite_warrior_preview(
    out_path: Optional[str] = None,
    w: int = 1280,
    h: int = 720,
    phase: float = 0.5,
) -> str:
    """Render a heroic front-view `crayon_human.Figure` warrior layered with front-view combat FX."""
    import crayon_human as ch
    try:
        import myth_regalia  # noqa: F401
    except Exception:
        pass
    u = _clamp01(phase)
    weapon = "khadga" if "khadga" in getattr(ch, "PROPS", {}) else None

    arms = [
        ch.Arm("L", upper=42, fore=18, hand="fist", hold=None),
        ch.Arm("R", upper=58, fore=92, hand="fist", hold=weapon, hold_angle=26),
    ]
    warrior = ch.Figure(
        "front_warrior",
        gender="male",
        pose="stand",
        skin="tan",
        hair="warrior_topknot",
        hair_color="black",
        expression="angry",
        lower="dhoti",
        lower_color="#c0392b",
        upper="bare",
        trim="#e0b44a",
        jewelry=("earrings", "armlets", "bangles"),
        arms=arms,
        build=1.12,
        muscle=0.65,
        stance="wide",
        face="chiseled",
    )

    cx = w * 0.50
    feet_y = h * 0.85
    fig_scale = 0.34
    head_y = feet_y - 1150.0 * fig_scale
    warrior.place(cx, head_y, fig_scale)
    torso_y = head_y + 390.0 * fig_scale

    sky_gid = _uid("csky")
    gnd_gid = _uid("cgnd")
    bg_layer = (
        f"<defs>"
        f'<linearGradient id="{sky_gid}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#1e2448"/>'
        f'<stop offset="56%" stop-color="#48365c"/>'
        f'<stop offset="100%" stop-color="#c97a4a"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gnd_gid}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#8a5a3a"/>'
        f'<stop offset="100%" stop-color="#4a3022"/>'
        f"</linearGradient>"
        f"</defs>"
        f'<rect width="{w}" height="{h}" fill="url(#{sky_gid})"/>'
        f'<rect x="0" y="{h * 0.68:.1f}" width="{w}" height="{h * 0.32:.1f}" fill="url(#{gnd_gid})"/>'
        + front_aura_flare(cx, torso_y + 12.0, phase=u, scale=1.32, color="#d67a34", style="divine")
        + front_ground_shatter(cx, feet_y + 6.0, phase=u, scale=1.24, color="#6d4c3d")
    )

    fg_layer = (
        front_slash_arc(cx + 38.0, torso_y + 44.0, phase=u, angle=-18.0, scale=1.36, color="#e8a838", accent="#f2dfc0")
        + front_impact_burst(cx + 258.0, torso_y - 14.0, phase=u, scale=0.82, color="#f2b84b")
        + front_thrust_rings(cx - 245.0, torso_y + 8.0, phase=u, scale=0.76, color="#e07030")
        + f'<text x="{w * 0.5:.1f}" y="42" font-family="DejaVu Sans, sans-serif" font-size="22" '
        f'font-weight="700" text-anchor="middle" fill="#f4e3c0">'
        f'Front-View Warrior + Perspective Combat FX Composite</text>'
    )

    svg_str = ch.scene(
        [warrior],
        bg=bg_layer,
        fg=fg_layer,
        w=w,
        h=h,
    )
    if out_path:
        return _save_svg_or_png(svg_str, out_path, w, h)
    return svg_str


__all__ = [
    "FRONT_FX",
    "COMBAT_FRONT_FX_USAGE_NOTES",
    "USAGE_NOTES",
    "front_slash_arc",
    "front_thrust_rings",
    "front_ground_shatter",
    "front_impact_burst",
    "front_aura_flare",
    "front_cross_parry_burst",
    "front_shockwave_cone",
    "front_multiarm_barrage",
    "render_front_fx",
    "preview_sheet",
    "composite_warrior_preview",
]
