#!/usr/bin/env python3
"""kinematic_motion_core.py — Cinema-Grade 2D/2.5D Animation Physics & Disney 12-Principles Core.

Shared kinematic motion, easing, inverse kinematics, secondary cloth physics,
and anime motion-smear toolkit for Kit v26.0.0 (`kit_v26.0.0_kinematic_motion_refined_studio`).

Provides:
  1. `anticipation_snap_follow(...)` — Disney anticipation pullback, fast strike snap,
     overshoot peak, and damped follow-through settle.
  2. `damped_bounce_height(...)`     — Parabolic gravity drop + realistic double-bounce
     damped restitution for falling weapons, crowns, and defeat landings.
  3. `squash_stretch_factors(...)`   — Exact volume-preserving `(sx, sy)` factors where
     `abs(sx * sy - 1.0) < 1e-6`.
  4. `squash_stretch_transform(...)` — Ready-to-embed SVG `transform` attribute string
     applying volume-preserving squash/stretch around pivot `(cx, cy)`.
  5. `solve_2bone_ik(...)`           — Exact analytical 2-bone Inverse Kinematics strictly
     preserving bone lengths `L1` and `L2` with NaN-free clamping for unreachable targets.
  6. `secondary_cloth_ribbon(...)`   — Velocity-lagged multi-harmonic undulating *uttariya* /
     scarf / dhoti-tail SVG `<g>` with warm-crayon gold border trim.
  7. `motion_smear_arc(...)`         — Tapered crescent anime motion-smear SVG `<g>` with
     warm-crayon speed ticks.

Palette policy: 100% Shin-chan warm-crayon parchment palette
(zero pure-black ink, zero pure-white highlights, zero neon RGBs, zero cold cyan).
"""

from __future__ import annotations

import itertools
import math

def _w3_fin(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)
import re
from typing import Dict, List, Optional, Tuple

KIT_VERSION = "26.0.0"

__all__ = [
    "KIT_VERSION",
    "CRAYON_MOTION_PALETTE",
    "anticipation_snap_follow",
    "damped_bounce_height",
    "squash_stretch_factors",
    "squash_stretch_transform",
    "solve_2bone_ik",
    "secondary_cloth_ribbon",
    "motion_smear_arc",
]

# Canonical warm-crayon motion palette (harmonized with palette_audit.py)
CRAYON_MOTION_PALETTE: Dict[str, str] = {
    "ink_umber": "#3a2c28",
    "ink_indigo": "#2a1f45",
    "cloth_terracotta": "#d96b38",
    "cloth_saffron": "#e8a13a",
    "gold_trim": "#e0b44a",
    "gold_deep": "#9c6b1c",
    "gold_glint": "#fff3c0",
    "aura_cream": "#fff4ca",
    "butter_cream": "#fff8dc",
    "smear_gold": "#f3c75f",
    "smear_stroke": "#c46b28",
    "ember_tick": "#d95c26",
}

_UID_COUNTER = itertools.count(1)
_HEX6_RE = re.compile(r"^#([0-9a-fA-F]{6})$")
_HEX3_RE = re.compile(r"^#([0-9a-fA-F]{3})$")
_ID_SAFE_RE = re.compile(r"[^A-Za-z0-9_-]+")


# ---------------------------------------------------------------------------
# Internal Math, Color & SVG Helpers
# ---------------------------------------------------------------------------

def _clamp(val: float, lo: float, hi: float) -> float:
    return lo if val < lo else (hi if val > hi else val)


def _clamp01(u: float) -> float:
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else float(u))


def _sanitize_uid(uid: Optional[str], prefix: str) -> str:
    if uid:
        cleaned = _ID_SAFE_RE.sub("_", str(uid).strip()).strip("_")
        if cleaned:
            if not cleaned[0].isalpha():
                cleaned = f"{prefix}_{cleaned}"
            return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _parse_hex_rgb(hex_col: str, fallback: Tuple[int, int, int] = (217, 107, 56)) -> Tuple[int, int, int]:
    s = str(hex_col).strip()
    m6 = _HEX6_RE.match(s)
    if m6:
        h = m6.group(1)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    m3 = _HEX3_RE.match(s)
    if m3:
        h = m3.group(1)
        return int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16)
    return fallback


def _shade_warm_hex(hex_col: str, factor: float = 0.78) -> str:
    """Create a warm-crayon shadow shade of `hex_col` while avoiding pure black."""
    r, g, b = _parse_hex_rgb(hex_col)
    # Blend slightly toward warm umber (#3a2c28) so shadows stay painterly and rich
    sr = max(42, min(245, int(round(r * factor + 58 * (1.0 - factor) * 0.35))))
    sg = max(32, min(242, int(round(g * factor + 44 * (1.0 - factor) * 0.30))))
    sb = max(28, min(235, int(round(b * factor + 40 * (1.0 - factor) * 0.25))))
    return f"#{sr:02x}{sg:02x}{sb:02x}"


def _tint_warm_hex(hex_col: str, blend: float = 0.28) -> str:
    """Create a warm-crayon sunlit highlight tint toward butter cream (#fff8dc)."""
    r, g, b = _parse_hex_rgb(hex_col)
    t = _clamp01(blend)
    tr = max(42, min(252, int(round(r + (255 - r) * t))))
    tg = max(32, min(248, int(round(g + (248 - g) * t))))
    tb = max(28, min(220, int(round(b + (220 - b) * t))))
    return f"#{tr:02x}{tg:02x}{tb:02x}"


def _catmull_rom_svg_path(pts: List[Tuple[float, float]], closed: bool = False) -> str:
    """Convert a polyline into a smooth cubic Bezier SVG path using Catmull-Rom tangents."""
    n = len(pts)
    if n == 0:
        return ""
    if n == 1:
        return f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"
    if n == 2:
        tail = " Z" if closed else ""
        return f"M {pts[0][0]:.2f} {pts[0][1]:.2f} L {pts[1][0]:.2f} {pts[1][1]:.2f}{tail}"

    cmds = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    seg_count = n if closed else (n - 1)
    for i in range(seg_count):
        p0 = pts[(i - 1) % n] if closed else pts[max(0, i - 1)]
        p1 = pts[i % n]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed else pts[min(n - 1, i + 2)]

        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        cmds.append(
            f"C {c1x:.2f} {c1y:.2f} {c2x:.2f} {c2y:.2f} {p2[0]:.2f} {p2[1]:.2f}"
        )
    if closed:
        cmds.append("Z")
    return " ".join(cmds)


# ---------------------------------------------------------------------------
# 1. Anticipation -> Fast Snap -> Overshoot -> Damped Follow-Through
# ---------------------------------------------------------------------------

def anticipation_snap_follow(
    phase: float,
    antic_end: float = 0.22,
    strike_peak: float = 0.52,
    antic_depth: float = -0.22,
    overshoot: float = 1.12,
) -> float:
    """Disney 12-principles action curve: anticipation pullback, crisp snap, damped settle.

    Parameters
    ----------
    phase : float
        Normalized action progress in ``[0.0, 1.0]``.
    antic_end : float
        Phase where anticipation wind-up reaches maximum pullback ``antic_depth``.
    strike_peak : float
        Phase where the fast strike reaches peak ``overshoot``.
    antic_depth : float
        Negative pullback value at ``antic_end`` (default ``-0.22``).
    overshoot : float
        Peak follow-through overshoot at ``strike_peak`` (default ``1.12``).

    Returns
    -------
    float
        Smooth kinematic progress value:
        - ``0.0`` at ``phase = 0.0``
        - Smooth negative pullback down to ``antic_depth`` over ``[0, antic_end]``
        - Fast anime snap up to ``overshoot`` over ``[antic_end, strike_peak]``
        - Damped settle toward ``1.0`` over ``[strike_peak, 1.0]``
    """
    phase = _w3_fin(phase, 0.0)
    t = _clamp01(float(phase))
    a_end = _clamp(float(antic_end), 0.02, 0.85)
    s_peak = _clamp(float(strike_peak), a_end + 0.04, 0.96)
    a_depth = float(antic_depth)
    o_shoot = float(overshoot)

    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0

    # Segment 1: Smooth cosine ease-in-out wind-up pullback [0, antic_end]
    if t <= a_end:
        u = t / a_end
        pull = 0.5 - 0.5 * math.cos(math.pi * u)
        return a_depth * pull

    # Segment 2: Fast power-sigmoid snap from antic_depth -> overshoot [antic_end, strike_peak]
    if t <= s_peak:
        u = (t - a_end) / (s_peak - a_end)
        # Steep anime snap S-curve with zero endpoint slope and punchy mid-acceleration
        up = u ** 2.25
        vp = (1.0 - u) ** 2.25
        snap = up / (up + vp)
        return a_depth + (o_shoot - a_depth) * snap

    # Segment 3: Damped harmonic settle from overshoot -> 1.0 [strike_peak, 1.0]
    u = (t - s_peak) / (1.0 - s_peak)
    delta = o_shoot - 1.0
    damped = math.exp(-4.2 * u) * math.cos(1.5 * math.pi * u) * (1.0 - u * u)
    return 1.0 + delta * damped


# ---------------------------------------------------------------------------
# 2. Parabolic Gravity Drop + Double-Bounce Damped Restitution
# ---------------------------------------------------------------------------

def damped_bounce_height(
    phase: float,
    impact_t: float = 0.68,
    restitution: float = 0.34,
) -> float:
    """Parabolic gravity drop followed by realistic double-bounce damped restitution.

    Normalized height starts at ``1.0`` (``phase = 0.0``), falls under constant
    gravity to ``0.0`` at ``impact_t``, then executes two damped parabolic rebounds
    with peak heights ``restitution`` and ``restitution ** 2``, settling cleanly to
    ``0.0`` at ``phase = 1.0``.

    Parameters
    ----------
    phase : float
        Normalized fall/landing progress in ``[0.0, 1.0]``.
    impact_t : float
        Normalized time of first ground impact in ``(0.05, 0.95)``.
    restitution : float
        Bounce height restitution ratio in ``[0.0, 0.95]``.

    Returns
    -------
    float
        Non-negative normalized height above ground in ``[0.0, 1.0]``.
    """
    phase = _w3_fin(phase, 0.0)
    t = _clamp01(float(phase))
    t_imp = _clamp(float(impact_t), 0.05, 0.95)
    e = _clamp(float(restitution), 0.0, 0.95)

    # Initial parabolic free-fall under gravity: h(t) = 1 - (t / t_imp)^2
    if t <= t_imp:
        u = t / t_imp
        return max(0.0, 1.0 - u * u)

    if e <= 1e-6 or t >= 1.0:
        return 0.0

    # Distribute remaining time across 2 bounces proportional to sqrt(height)
    rem = 1.0 - t_imp
    sqrt_e = math.sqrt(e)
    w1 = 1.0 / (1.0 + sqrt_e)
    t_b1_end = t_imp + rem * w1

    # First damped rebound: peak height = e
    if t <= t_b1_end:
        u = (t - t_imp) / max(1e-9, (t_b1_end - t_imp))
        return max(0.0, 4.0 * e * u * (1.0 - u))

    # Second damped rebound: peak height = e^2
    u = (t - t_b1_end) / max(1e-9, (1.0 - t_b1_end))
    return max(0.0, 4.0 * (e * e) * u * (1.0 - u))


# ---------------------------------------------------------------------------
# 3 & 4. Volume-Preserving Squash & Stretch
# ---------------------------------------------------------------------------

def squash_stretch_factors(
    phase: float,
    peak_t: float = 0.5,
    amount: float = 0.14,
) -> Tuple[float, float]:
    """Compute exact volume-preserving `(sx, sy)` squash-and-stretch scale factors.

    Guarantees ``abs(sx * sy - 1.0) < 1e-6`` for all inputs, smoothly peaking at
    ``peak_t`` and returning cleanly to ``(1.0, 1.0)`` at ``phase = 0.0`` and ``1.0``.

    Parameters
    ----------
    phase : float
        Normalized progress in ``[0.0, 1.0]``.
    peak_t : float
        Phase at which deformation reaches maximum amplitude (default ``0.5``).
    amount : float
        Peak stretch amplitude along Y (positive stretches Y & squashes X;
        negative squashes Y & stretches X).

    Returns
    -------
    tuple[float, float]
        Volume-preserving ``(sx, sy)`` scale factors.
    """
    phase = _w3_fin(phase, 0.0)
    t = _clamp01(float(phase))
    pt = _clamp(float(peak_t), 0.01, 0.99)
    amt = _clamp(float(amount), -0.65, 1.50)

    if t <= 0.0 or t >= 1.0 or abs(amt) < 1e-12:
        return (1.0, 1.0)

    if t <= pt:
        u = t / pt
    else:
        u = (1.0 - t) / (1.0 - pt)

    # Smooth C1 bell envelope peaking at 1.0 when t == peak_t
    s = math.sin(0.5 * math.pi * u)
    env = s * s

    sy = 1.0 + amt * env
    sx = 1.0 / sy
    return (sx, sy)


def squash_stretch_transform(
    cx: float,
    cy: float,
    phase: float,
    axis_deg: float = 0.0,
    amount: float = 0.14,
) -> str:
    """Return a clean SVG `transform` attribute value applying squash/stretch around `(cx, cy)`.

    Embed directly on any SVG group: ``<g transform="{squash_stretch_transform(...)}">``.

    Parameters
    ----------
    cx, cy : float
        Pivot center in SVG user coordinates.
    phase : float
        Normalized progress in ``[0.0, 1.0]``.
    axis_deg : float
        Orientation angle in degrees of the stretch axis (default ``0.0`` = vertical Y).
    amount : float
        Peak squash/stretch magnitude (default ``0.14``).

    Returns
    -------
    str
        SVG transform list string.
    """
    phase = _w3_fin(phase, 0.0)
    cx_f = float(cx)
    cy_f = float(cy)
    ang = float(axis_deg)
    sx, sy = squash_stretch_factors(phase=phase, peak_t=0.5, amount=amount)

    parts: List[str] = [f"translate({cx_f:.2f} {cy_f:.2f})"]
    if abs(ang) >= 1e-4:
        parts.append(f"rotate({ang:.3f})")
    parts.append(f"scale({sx:.6f} {sy:.6f})")
    if abs(ang) >= 1e-4:
        parts.append(f"rotate({-ang:.3f})")
    parts.append(f"translate({-cx_f:.2f} {-cy_f:.2f})")
    return " ".join(parts)


# ---------------------------------------------------------------------------
# 5. Exact Analytical 2-Bone Inverse Kinematics
# ---------------------------------------------------------------------------

def solve_2bone_ik(
    root_xy: Tuple[float, float],
    target_xy: Tuple[float, float],
    L1: float,
    L2: float,
    bend_dir: int = 1,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Exact analytical 2-bone Inverse Kinematics solver.

    Strictly preserves both bone lengths ``dist(root, joint) == L1`` and
    ``dist(joint, end) == L2`` across reachable, over-extended, and inner-deadzone
    targets without ever producing NaN.

    Parameters
    ----------
    root_xy : tuple[float, float]
        Shoulder/hip root coordinates ``(x, y)``.
    target_xy : tuple[float, float]
        Desired wrist/ankle effector target ``(x, y)``.
    L1 : float
        Upper-limb bone length (must be positive).
    L2 : float
        Lower-limb bone length (must be positive).
    bend_dir : int
        Elbow/knee bend polarity: ``>= 0`` bends counter-clockwise (+1),
        ``< 0`` bends clockwise (-1).

    Returns
    -------
    tuple[tuple[float, float], tuple[float, float]]
        ``(joint_xy, end_xy)`` with exact bone-length invariants.
    """
    root_xy = (_w3_fin(root_xy[0], 0.0), _w3_fin(root_xy[1], 0.0))
    target_xy = (_w3_fin(target_xy[0], root_xy[0]), _w3_fin(target_xy[1], root_xy[1]))
    L1 = max(1e-3, _w3_fin(L1, 1.0))
    L2 = max(1e-3, _w3_fin(L2, 1.0))
    rx, ry = float(root_xy[0]), float(root_xy[1])
    tx, ty = float(target_xy[0]), float(target_xy[1])
    l1 = max(1e-6, float(L1))
    l2 = max(1e-6, float(L2))
    sign = 1.0 if int(bend_dir) >= 0 else -1.0

    dx = tx - rx
    dy = ty - ry
    d = math.hypot(dx, dy)
    theta = math.atan2(dy, dx) if d > 1e-12 else 0.0

    max_reach = l1 + l2
    min_reach = abs(l1 - l2)

    # Case 1: Target beyond or at full extension -> clamp smoothly along theta
    if d >= max_reach - 1e-12:
        ux = math.cos(theta)
        uy = math.sin(theta)
        jx = rx + l1 * ux
        jy = ry + l1 * uy
        ex = jx + l2 * ux
        ey = jy + l2 * uy
        return ((jx, jy), (ex, ey))

    # Case 2: Target inside inner dead-zone (including d == 0) -> fold cleanly along theta
    if d <= min_reach + 1e-12:
        ux = math.cos(theta)
        uy = math.sin(theta)
        if l1 >= l2:
            jx = rx + l1 * ux
            jy = ry + l1 * uy
            ex = jx - l2 * ux
            ey = jy - l2 * uy
        else:
            jx = rx - l1 * ux
            jy = ry - l1 * uy
            ex = jx + l2 * ux
            ey = jy + l2 * uy
        return ((jx, jy), (ex, ey))

    # Case 3: Interior reachable target -> analytical Law of Cosines
    cos_alpha = _clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    alpha = math.acos(cos_alpha)
    joint_ang = theta + sign * alpha

    jx = rx + l1 * math.cos(joint_ang)
    jy = ry + l1 * math.sin(joint_ang)

    # Re-project lower bone to exact L2 length toward target for machine-precision invariance
    ex_dx = tx - jx
    ex_dy = ty - jy
    ex_len = math.hypot(ex_dx, ex_dy)
    if ex_len > 1e-12:
        ex = jx + l2 * (ex_dx / ex_len)
        ey = jy + l2 * (ex_dy / ex_len)
    else:
        ex = jx + l2 * math.cos(joint_ang)
        ey = jy + l2 * math.sin(joint_ang)

    return ((jx, jy), (ex, ey))


# ---------------------------------------------------------------------------
# 6. Velocity-Lagged Secondary Cloth Ribbon (Uttariya / Scarf / Dhoti-Tail)
# ---------------------------------------------------------------------------

def secondary_cloth_ribbon(
    anchor_xy: Tuple[float, float],
    velocity_xy: Tuple[float, float],
    phase: float,
    length: float = 110.0,
    width: float = 18.0,
    fill: str = "#d96b38",
    stroke: str = "#3a2c28",
    uid: Optional[str] = None,
) -> str:
    """Render a velocity-lagged multi-harmonic undulating *uttariya* / scarf SVG `<g>`.

    Features Shin-chan warm-crayon shading, dual golden *zari* border trim,
    interior silk crease highlight, and decorative folk-art hem tassels.

    Parameters
    ----------
    anchor_xy : tuple[float, float]
        Shoulder or waist attachment point ``(x, y)``.
    velocity_xy : tuple[float, float]
        Character motion velocity ``(vx, vy)``; ribbon trails opposite to motion.
    phase : float
        Animation cycle phase (arbitrary float, periodic over ``1.0``).
    length : float
        Ribbon length in SVG units (default ``110.0``).
    width : float
        Nominal ribbon width in SVG units (default ``18.0``).
    fill : str
        Warm-crayon primary cloth fill hex (default ``"#d96b38"``).
    stroke : str
        Warm-crayon outline ink hex (default ``"#3a2c28"``).
    uid : Optional[str]
        Optional unique ID prefix; auto-generated uniquely if omitted.

    Returns
    -------
    str
        Self-contained SVG ``<g>`` markup with unique internal IDs.
    """
    phase = _w3_fin(phase, 0.0)
    gid = _sanitize_uid(uid, "kmc_cloth")
    ax, ay = float(anchor_xy[0]), float(anchor_xy[1])
    vx, vy = float(velocity_xy[0]), float(velocity_xy[1])
    L = max(12.0, float(length))
    W = max(4.0, float(width))
    ph = float(phase)

    speed = math.hypot(vx, vy)
    speed_norm = min(1.0, speed / 120.0)

    # Trailing direction opposite velocity, blended with subtle gravity drape when slow
    if speed > 1e-3:
        raw_tx = -vx / speed
        raw_ty = -vy / speed + 0.28 * (1.0 - 0.65 * speed_norm)
    else:
        raw_tx = -0.82
        raw_ty = 0.57
    t_len = math.hypot(raw_tx, raw_ty)
    tx, ty = raw_tx / max(1e-9, t_len), raw_ty / max(1e-9, t_len)
    nx, ny = -ty, tx

    # Multi-harmonic traveling wave spine
    n_pts = 15
    amp = (0.095 + 0.085 * speed_norm) * L
    gravity_sag = (1.0 - 0.65 * speed_norm) * 0.16 * L
    omega = 2.0 * math.pi * ph

    spine: List[Tuple[float, float]] = []
    for i in range(n_pts):
        s = i / float(n_pts - 1)
        envelope = s ** 1.15
        wave = (
            math.sin(3.3 * math.pi * s - omega)
            + 0.42 * math.sin(6.1 * math.pi * s - 2.0 * omega + 0.85)
            + 0.16 * math.sin(9.2 * math.pi * s - 3.0 * omega + 1.65)
        )
        disp = amp * envelope * wave
        sx = ax + tx * (s * L) + nx * disp
        sy = ay + ty * (s * L) + ny * disp + gravity_sag * (s * s)
        spine.append((sx, sy))

    # Build upper, lower, gold-trim, and highlight rails using local normals
    upper: List[Tuple[float, float]] = []
    lower: List[Tuple[float, float]] = []
    trim_top: List[Tuple[float, float]] = []
    trim_bot: List[Tuple[float, float]] = []
    highlight: List[Tuple[float, float]] = []

    for i, (px, py) in enumerate(spine):
        s = i / float(n_pts - 1)
        p_prev = spine[max(0, i - 1)]
        p_next = spine[min(n_pts - 1, i + 1)]
        ldx = p_next[0] - p_prev[0]
        ldy = p_next[1] - p_prev[1]
        ll = math.hypot(ldx, ldy)
        if ll > 1e-9:
            lnx, lny = -ldy / ll, ldx / ll
        else:
            lnx, lny = nx, ny

        # Graceful flared folk-art uttariya width profile
        half_w = 0.5 * W * (0.76 + 0.34 * math.sin(math.pi * (s ** 0.82)) + 0.14 * s)
        upper.append((px + lnx * half_w, py + lny * half_w))
        lower.append((px - lnx * half_w, py - lny * half_w))
        trim_top.append((px + lnx * (half_w * 0.78), py + lny * (half_w * 0.78)))
        trim_bot.append((px - lnx * (half_w * 0.78), py - lny * (half_w * 0.78)))
        highlight.append((px + lnx * (half_w * 0.24), py + lny * (half_w * 0.24)))

    # Smooth ribbon silhouette: upper rail forward -> slight swallowtail notch -> lower rail back
    end_mid_x = 0.5 * (upper[-1][0] + lower[-1][0]) - tx * (W * 0.16)
    end_mid_y = 0.5 * (upper[-1][1] + lower[-1][1]) - ty * (W * 0.16)
    outline_pts = upper + [(end_mid_x, end_mid_y)] + list(reversed(lower))
    body_d = _catmull_rom_svg_path(outline_pts, closed=True)
    trim_top_d = _catmull_rom_svg_path(trim_top, closed=False)
    trim_bot_d = _catmull_rom_svg_path(trim_bot, closed=False)
    hl_d = _catmull_rom_svg_path(highlight[1:-1], closed=False)

    # Decorative golden zari hem band near tail (station -2)
    hem_p1 = upper[-2]
    hem_p2 = lower[-2]
    hem_band_d = f"M {hem_p1[0]:.2f} {hem_p1[1]:.2f} L {hem_p2[0]:.2f} {hem_p2[1]:.2f}"

    # Three short golden fringe tassels extending from the tail hem
    end_dx = spine[-1][0] - spine[-2][0]
    end_dy = spine[-1][1] - spine[-2][1]
    end_l = max(1e-9, math.hypot(end_dx, end_dy))
    etx, ety = end_dx / end_l, end_dy / end_l
    tassel_len = max(5.0, W * 0.34)
    tassel_paths: List[str] = []
    for frac in (0.18, 0.50, 0.82):
        bx = upper[-1][0] * (1.0 - frac) + lower[-1][0] * frac
        by = upper[-1][1] * (1.0 - frac) + lower[-1][1] * frac
        tassel_paths.append(
            f'<line x1="{bx:.2f}" y1="{by:.2f}" '
            f'x2="{bx + etx * tassel_len:.2f}" y2="{by + ety * tassel_len:.2f}" '
            f'stroke="{CRAYON_MOTION_PALETTE["gold_trim"]}" stroke-width="2.1" '
            f'stroke-linecap="round" />'
        )

    fill_hi = _tint_warm_hex(fill, 0.22)
    fill_sh = _shade_warm_hex(fill, 0.74)
    gold_trim = CRAYON_MOTION_PALETTE["gold_trim"]
    gold_deep = CRAYON_MOTION_PALETTE["gold_deep"]
    cream_hl = CRAYON_MOTION_PALETTE["aura_cream"]

    grad_id = f"{gid}_grad"
    return (
        f'<g id="{gid}" data-kmc="secondary-cloth-ribbon">\n'
        f'  <defs>\n'
        f'    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{fill_hi}" />\n'
        f'      <stop offset="55%" stop-color="{fill}" />\n'
        f'      <stop offset="100%" stop-color="{fill_sh}" />\n'
        f'    </linearGradient>\n'
        f'  </defs>\n'
        f'  {"".join(tassel_paths)}\n'
        f'  <path id="{gid}_body" d="{body_d}" fill="url(#{grad_id})" '
        f'stroke="{stroke}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />\n'
        f'  <path id="{gid}_trim_top" d="{trim_top_d}" fill="none" '
        f'stroke="{gold_trim}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.92" />\n'
        f'  <path id="{gid}_trim_bot" d="{trim_bot_d}" fill="none" '
        f'stroke="{gold_trim}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.92" />\n'
        f'  <path id="{gid}_zari_hem" d="{hem_band_d}" fill="none" '
        f'stroke="{gold_deep}" stroke-width="3.2" stroke-linecap="round" stroke-opacity="0.72" />\n'
        f'  <path id="{gid}_zari_glint" d="{hem_band_d}" fill="none" '
        f'stroke="{gold_trim}" stroke-width="1.8" stroke-linecap="round" />\n'
        f'  <path id="{gid}_crease_hl" d="{hl_d}" fill="none" '
        f'stroke="{cream_hl}" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.44" />\n'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 7. Tapered Crescent Anime Motion-Smear Arc
# ---------------------------------------------------------------------------

def motion_smear_arc(
    pivot_xy: Tuple[float, float],
    radius: float,
    start_deg: float,
    end_deg: float,
    thickness: float = 22.0,
    fill: str = "#f3c75f",
    stroke: str = "#c46b28",
    uid: Optional[str] = None,
) -> str:
    """Render a tapered crescent anime motion-smear SVG `<g>` with warm-crayon speed ticks.

    Parameters
    ----------
    pivot_xy : tuple[float, float]
        Center of rotation ``(cx, cy)`` for the weapon/limb swing.
    radius : float
        Nominal smear arc radius in SVG units.
    start_deg : float
        Trailing tail start angle in degrees.
    end_deg : float
        Leading strike-head end angle in degrees.
    thickness : float
        Peak radial crescent thickness in SVG units (default ``22.0``).
    fill : str
        Warm-crayon smear body fill hex (default ``"#f3c75f"``).
    stroke : str
        Warm-crayon smear outline/tick hex (default ``"#c46b28"``).
    uid : Optional[str]
        Optional unique ID prefix; auto-generated uniquely if omitted.

    Returns
    -------
    str
        Self-contained SVG ``<g>`` markup with unique internal IDs.
    """
    gid = _sanitize_uid(uid, "kmc_smear")
    px, py = float(pivot_xy[0]), float(pivot_xy[1])
    r = max(6.0, float(radius))
    thick = max(2.5, float(thickness))

    a0 = math.radians(float(start_deg))
    a1 = math.radians(float(end_deg))
    da = a1 - a0
    if abs(da) < 1e-4:
        da = math.radians(45.0)
        a1 = a0 + da

    # Sample tapered crescent outer & inner rims (peaking near leading head u ~ 0.74)
    n_seg = 18
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    core_outer: List[Tuple[float, float]] = []
    core_inner: List[Tuple[float, float]] = []

    for i in range(n_seg + 1):
        u = i / float(n_seg)
        ang = a0 + da * u
        ca, sa = math.cos(ang), math.sin(ang)

        # Asymmetric anime crescent envelope: sharp tail -> thick leading belly -> razor tip
        taper = math.sin(math.pi * (u ** 0.72)) ** 0.85
        r_out = r + 0.55 * thick * taper
        r_in = max(2.0, r - 0.45 * thick * taper)
        outer_pts.append((px + r_out * ca, py + r_out * sa))
        inner_pts.append((px + r_in * ca, py + r_in * sa))

        # Hot cream core spans leading 70% of the arc
        if u >= 0.28:
            cu = (u - 0.28) / 0.72
            ctaper = math.sin(math.pi * (cu ** 0.78)) ** 0.90
            cr_out = r + 0.26 * thick * ctaper
            cr_in = max(2.0, r - 0.14 * thick * ctaper)
            core_outer.append((px + cr_out * ca, py + cr_out * sa))
            core_inner.append((px + cr_in * ca, py + cr_in * sa))

    crescent_pts = outer_pts + list(reversed(inner_pts[1:-1]))
    crescent_d = _catmull_rom_svg_path(crescent_pts, closed=True)

    core_d = ""
    if len(core_outer) >= 3:
        core_pts = core_outer + list(reversed(core_inner[1:-1]))
        core_d = _catmull_rom_svg_path(core_pts, closed=True)

    # Warm-crayon concentric speed ticks trailing along the swing arc
    tick_specs = (
        (0.06, 0.52, r + 0.66 * thick, 2.0, 0.72, stroke),
        (0.16, 0.70, r - 0.52 * thick, 1.8, 0.62, CRAYON_MOTION_PALETTE["ember_tick"]),
        (0.24, 0.84, r + 0.20 * thick, 1.6, 0.58, stroke),
        (0.02, 0.36, r - 0.16 * thick, 1.5, 0.46, CRAYON_MOTION_PALETTE["gold_deep"]),
    )
    tick_elems: List[str] = []
    for idx, (u_start, u_end, tr, sw, op, col) in enumerate(tick_specs):
        tr_safe = max(2.0, tr)
        t_pts: List[Tuple[float, float]] = []
        for k in range(7):
            uk = u_start + (u_end - u_start) * (k / 6.0)
            ang = a0 + da * uk
            t_pts.append((px + tr_safe * math.cos(ang), py + tr_safe * math.sin(ang)))
        td = _catmull_rom_svg_path(t_pts, closed=False)
        tick_elems.append(
            f'  <path id="{gid}_tick_{idx}" d="{td}" fill="none" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" '
            f'stroke-opacity="{op:.2f}" />'
        )

    # Directional gradient from tail -> leading edge
    x1 = px + r * math.cos(a0)
    y1 = py + r * math.sin(a0)
    x2 = px + r * math.cos(a1)
    y2 = py + r * math.sin(a1)

    tail_col = CRAYON_MOTION_PALETTE["cloth_saffron"]
    head_col = CRAYON_MOTION_PALETTE["aura_cream"]
    core_col = CRAYON_MOTION_PALETTE["butter_cream"]
    grad_id = f"{gid}_grad"

    core_elem = (
        f'  <path id="{gid}_core" d="{core_d}" fill="{core_col}" fill-opacity="0.72" />\n'
        if core_d
        else ""
    )

    return (
        f'<g id="{gid}" data-kmc="motion-smear-arc">\n'
        f'  <defs>\n'
        f'    <linearGradient id="{grad_id}" gradientUnits="userSpaceOnUse" '
        f'x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}">\n'
        f'      <stop offset="0%" stop-color="{tail_col}" stop-opacity="0.16" />\n'
        f'      <stop offset="52%" stop-color="{fill}" stop-opacity="0.80" />\n'
        f'      <stop offset="100%" stop-color="{head_col}" stop-opacity="0.96" />\n'
        f'    </linearGradient>\n'
        f'  </defs>\n'
        f'  <path id="{gid}_crescent" d="{crescent_d}" fill="url(#{grad_id})" '
        f'stroke="{stroke}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" />\n'
        f'{core_elem}'
        f'{chr(10).join(tick_elems)}\n'
        f'</g>'
    )
