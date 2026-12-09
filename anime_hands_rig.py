"""
anime_hands_rig.py — Articulated 5-Finger Theatrical Anime Hands & 3-Layer Weapon-Grip Rig
for Kit v126.0.0.

Pure SVG vector geometry with ZERO ``grow=15`` outline bloat:
- 3-tier theatrical line weights (outer silhouette ~2.8px, structural overlap ~1.7px,
  fine interior knuckle/crease ~0.8px, scaled by ``ps``).
- ``data-iro-fill="{base_skin}"`` attributes on primary skin contours for clean
  *iro-tore* (colored-line) integration.
- Strict 3-layer prop sandwiching (``palm_back`` -> ``prop_slot`` -> ``fingers_front``)
  for all 4 weapon-grip poses: ``bow_grip``, ``bow_draw_pinch``, ``sword_hilt_grip``,
  and ``trishul_grip``.
- 2 expressive open-hand poses: ``abhaya_mudra`` (with optional palm *chakra* motif)
  and ``dialogue_open``.
- Full support for ``front``, ``three_quarter`` (``3/4``), and ``side`` views, plus
  left/right ``side`` mirroring and directional ``light_dir_x`` *1-kage* / *2-kage* shading.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

__all__ = [
    "CANONICAL_HAND_POSES",
    "WEAPON_GRIP_POSES",
    "HAND_POSE_ALIASES",
    "resolve_hand_pose",
    "build_articulated_hand_svg",
    "render_hand_poses_sheet_svg",
]

CANONICAL_HAND_POSES: Tuple[str, ...] = (
    "bow_grip",
    "bow_draw_pinch",
    "sword_hilt_grip",
    "trishul_grip",
    "abhaya_mudra",
    "dialogue_open",
)

WEAPON_GRIP_POSES = frozenset({
    "bow_grip",
    "bow_draw_pinch",
    "sword_hilt_grip",
    "trishul_grip",
})

HAND_POSE_ALIASES: Dict[str, str] = {
    # Legacy core aliases (required)
    "fist": "sword_hilt_grip",
    "grip": "sword_hilt_grip",
    "hold": "trishul_grip",
    "open": "dialogue_open",
    "point": "dialogue_open",
    "bless": "abhaya_mudra",
    "draw": "bow_draw_pinch",
    "sword": "sword_hilt_grip",
    "trishul": "trishul_grip",
    "bow": "bow_grip",
    "mudra": "abhaya_mudra",
    "talk": "dialogue_open",
    # Extended kit compatibility aliases
    "abhaya": "abhaya_mudra",
    "varada": "abhaya_mudra",
    "chin_mudra": "abhaya_mudra",
    "blessing": "abhaya_mudra",
    "command_point": "dialogue_open",
    "flat": "dialogue_open",
    "relax": "dialogue_open",
    "relaxed": "dialogue_open",
    "gesture": "dialogue_open",
    "spear": "trishul_grip",
    "polearm": "trishul_grip",
    "staff": "trishul_grip",
    "gada": "trishul_grip",
    "mace": "trishul_grip",
    "pinch": "bow_draw_pinch",
    "nock": "bow_draw_pinch",
    "archery_draw": "bow_draw_pinch",
    "archery_grip": "bow_grip",
    "bow_hold": "bow_grip",
    "hilt": "sword_hilt_grip",
    "blade": "sword_hilt_grip",
    # Canonical self-mappings
    "bow_grip": "bow_grip",
    "bow_draw_pinch": "bow_draw_pinch",
    "sword_hilt_grip": "sword_hilt_grip",
    "trishul_grip": "trishul_grip",
    "abhaya_mudra": "abhaya_mudra",
    "dialogue_open": "dialogue_open",
}

DEFAULT_SKIN: Dict[str, str] = {
    "base": "#e0a878",
    "mid": "#e8b588",
    "light": "#f4cba5",
    "shade": "#b3744a",
    "edge": "#bf8156",
}

_ANIME_INK = "#24192e"
_CHAKRA_VERMILION = "#c84b31"
_CHAKRA_GOLD = "#d99b38"


# ---------------------------------------------------------------------------
# Color & Geometry Helpers
# ---------------------------------------------------------------------------

def _hex_to_rgb(hexc: str) -> Tuple[int, int, int]:
    c = (hexc or "#e0a878").strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6:
        return (224, 168, 120)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def _mix(hexc: str, factor: float) -> str:
    r, g, b = _hex_to_rgb(hexc)
    if factor <= 1.0:
        return _rgb_to_hex(int(r * factor), int(g * factor), int(b * factor))
    k = factor - 1.0
    return _rgb_to_hex(
        int(r + (255 - r) * k),
        int(g + (255 - g) * k),
        int(b + (255 - b) * k),
    )


def _blend(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    u = max(0.0, min(1.0, t))
    return _rgb_to_hex(
        int(r1 + (r2 - r1) * u),
        int(g1 + (g2 - g1) * u),
        int(b1 + (b2 - b1) * u),
    )


def _resolve_skin(sk: Optional[Dict[str, str]]) -> Dict[str, str]:
    src = dict(DEFAULT_SKIN)
    if sk:
        src.update({k: v for k, v in sk.items() if isinstance(v, str) and v})
    base = src["base"]
    shade = src.get("shade") or _mix(base, 0.78)
    light = src.get("light") or _mix(base, 1.24)
    mid = src.get("mid") or _blend(base, light, 0.30)
    edge = src.get("edge") or _blend(base, shade, 0.55)
    # Theatrical cel-shading stops:
    # 1-kage (primary cast/form shadow), 2-kage (deep occlusion pocket),
    # rear_fill / rear_fill2 (occluded inner phalanges)
    kage1 = _blend(shade, base, 0.18)
    kage2 = _mix(shade, 0.72)
    rear_fill = _blend(base, shade, 0.42)
    rear_fill2 = _blend(shade, kage2, 0.50)
    warm = src.get("warm") or _blend(base, "#d46b54", 0.32)
    ink = src.get("ink") or _ANIME_INK
    return {
        "base": base,
        "mid": mid,
        "light": light,
        "shade": shade,
        "edge": edge,
        "kage1": kage1,
        "kage2": kage2,
        "rear_fill": rear_fill,
        "rear_fill2": rear_fill2,
        "warm": warm,
        "ink": ink,
    }


def resolve_hand_pose(pose_kind: str) -> str:
    """Resolve any canonical or legacy pose name to one of the 6 canonical theatrical poses."""
    key = (pose_kind or "dialogue_open").strip().lower().replace("-", "_").replace(" ", "_")
    return HAND_POSE_ALIASES.get(key, "dialogue_open")


def _norm_view(view: str) -> str:
    v = (view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("3/4", "3_4", "tq", "three_quarter", "threequarter",
             "3/4_left", "3/4_right", "3_4_left", "3_4_right",
             "tq_left", "tq_right", "three_quarter_left", "three_quarter_right"):
        return "three_quarter"
    if v in ("side", "profile", "left", "right",
             "side_left", "side_right", "profile_left", "profile_right"):
        return "side"
    return "front"


def _quad_pt(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], t: float) -> Tuple[float, float]:
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def _sample_quad(
    p0: Tuple[float, float],
    pc: Tuple[float, float],
    p1: Tuple[float, float],
    steps: int = 8,
) -> List[Tuple[float, float]]:
    return [_quad_pt(p0, pc, p1, i / steps) for i in range(steps + 1)]


def _tapered_finger_path(
    pts: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    *,
    tip_extend: float = 0.72,
    base_cap: float = 0.25,
) -> str:
    """Construct a closed, organically tapered 3-phalanx finger contour from centerline + half-widths.

    Includes smooth quadratic fingertip rounding without any ``grow=15`` outline bloat.
    """
    n = len(pts)
    if n < 2:
        return ""
    left: List[Tuple[float, float]] = []
    right: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            tx, ty = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            tx, ty = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / length, tx / length
        hw = half_widths[i]
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))

    # Tip tangent
    tx_e = pts[-1][0] - pts[-2][0]
    ty_e = pts[-1][1] - pts[-2][1]
    l_e = math.hypot(tx_e, ty_e) or 1.0
    ux_e, uy_e = tx_e / l_e, ty_e / l_e
    tip_hw = half_widths[-1]
    tip_apex = (pts[-1][0] + ux_e * tip_hw * tip_extend * 1.45, pts[-1][1] + uy_e * tip_hw * tip_extend * 1.45)

    # Base tangent
    tx_s = pts[1][0] - pts[0][0]
    ty_s = pts[1][1] - pts[0][1]
    l_s = math.hypot(tx_s, ty_s) or 1.0
    ux_s, uy_s = tx_s / l_s, ty_s / l_s
    base_hw = half_widths[0]
    base_apex = (pts[0][0] - ux_s * base_hw * base_cap, pts[0][1] - uy_s * base_hw * base_cap)

    cmds = [f"M{left[0][0]:.2f} {left[0][1]:.2f}"]
    for i in range(1, n):
        cmds.append(f"L{left[i][0]:.2f} {left[i][1]:.2f}")
    cmds.append(f"Q{tip_apex[0]:.2f} {tip_apex[1]:.2f} {right[-1][0]:.2f} {right[-1][1]:.2f}")
    for i in range(n - 2, -1, -1):
        cmds.append(f"L{right[i][0]:.2f} {right[i][1]:.2f}")
    cmds.append(f"Q{base_apex[0]:.2f} {base_apex[1]:.2f} {left[0][0]:.2f} {left[0][1]:.2f} Z")
    return " ".join(cmds)


def _phalanx_widths(w_base: float, steps: int = 8, taper: float = 0.38) -> List[float]:
    """Generate 3-phalanx half-widths with subtle PIP/DIP joint contour modulation."""
    ws: List[float] = []
    for i in range(steps + 1):
        t = i / steps
        # Base linear+power taper
        w = w_base * (1.0 - taper * (t ** 1.08))
        # Subtle anatomical knuckle/joint swell at PIP (~0.36) and DIP (~0.68)
        pip_swell = 0.045 * w_base * math.exp(-((t - 0.36) / 0.10) ** 2)
        dip_swell = 0.032 * w_base * math.exp(-((t - 0.68) / 0.09) ** 2)
        ws.append(max(1.8, w + pip_swell + dip_swell))
    return ws


def _finger_crease_ticks(
    pts: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    stroke_col: str,
    sw_fine: float,
    joint_ts: Sequence[float] = (0.36, 0.68),
) -> str:
    """Delicate interior PIP/DIP crease ticks across a finger."""
    n = len(pts) - 1
    out: List[str] = []
    for jt in joint_ts:
        idx = max(1, min(n - 1, int(round(jt * n))))
        x, y = pts[idx]
        tx = pts[idx + 1][0] - pts[idx - 1][0]
        ty = pts[idx + 1][1] - pts[idx - 1][1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / length, tx / length
        hw = half_widths[idx] * 0.68
        p1x, p1y = x - nx * hw, y - ny * hw
        p2x, p2y = x + nx * hw, y + ny * hw
        cx, cy = x + (tx / length) * 1.1, y + (ty / length) * 1.1
        out.append(
            f'<path d="M{p1x:.2f} {p1y:.2f} Q{cx:.2f} {cy:.2f} {p2x:.2f} {p2y:.2f}" '
            f'fill="none" stroke="{stroke_col}" stroke-width="{sw_fine:.2f}" '
            f'stroke-linecap="round" opacity="0.62"/>'
        )
    return "".join(out)


def _finger_underside_kage(
    pts: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    kage_col: str,
    shadow_side: int = 1,
    opacity: float = 0.72,
) -> str:
    """Crisp *1-kage* cel-shading ribbon hugging the shadow edge of a finger."""
    n = len(pts)
    if n < 3:
        return ""
    outer: List[Tuple[float, float]] = []
    inner: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            tx, ty = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            tx, ty = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = (-ty / length) * shadow_side, (tx / length) * shadow_side
        hw = half_widths[i]
        outer.append((x + nx * hw * 0.94, y + ny * hw * 0.94))
        inner.append((x + nx * hw * 0.34, y + ny * hw * 0.34))

    cmds = [f"M{outer[0][0]:.2f} {outer[0][1]:.2f}"]
    for p in outer[1:]:
        cmds.append(f"L{p[0]:.2f} {p[1]:.2f}")
    for p in reversed(inner):
        cmds.append(f"L{p[0]:.2f} {p[1]:.2f}")
    cmds.append("Z")
    return f'<path d="{" ".join(cmds)}" fill="{kage_col}" stroke="none" opacity="{opacity:.2f}"/>'


def _wrist_tendon_taper(skin: Dict[str, str], sw_fine: float) -> str:
    """Organic wrist-entry blend and delicate flexor/extensor tendon tapers at (0, 0)."""
    return (
        f'<path d="M-13.5 -14.0 Q0 -17.5 13.5 -14.0 L15.0 3.0 Q0 7.0 -15.0 3.0 Z" '
        f'fill="{skin["base"]}" data-iro-fill="{skin["base"]}" stroke="none"/>'
        f'<path d="M-4.2 -10.5 Q-3.2 0.5 -5.0 11.0 M3.8 -10.5 Q2.8 0.5 4.4 10.0" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="{sw_fine:.2f}" '
        f'stroke-linecap="round" opacity="0.46"/>'
    )


def _wrap_prop_slot(prop_svg: str, prop_transform: str) -> str:
    if not prop_svg:
        return '<g data-hand-layer="prop_slot"></g>'
    if prop_transform:
        return f'<g data-hand-layer="prop_slot"><g transform="{prop_transform}">{prop_svg}</g></g>'
    return f'<g data-hand-layer="prop_slot">{prop_svg}</g>'


# ---------------------------------------------------------------------------
# 1. BOW GRIP (3-Layer Weapon Sandwich)
# ---------------------------------------------------------------------------

def _build_bow_grip(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
    prop_svg: str,
    prop_transform: str,
) -> str:
    """Extended stabilizing palm behind bow stave, thumb braced upward/across riser,
    4 distinct staggered tapered fingers wrapping front with 1-kage underside shading."""
    base = skin["base"]
    ink = skin["ink"]

    # Layer 1: palm_back (stabilizing palm + braced thumb base behind the stave)
    palm_d = (
        "M-14.5 -10.0 C-23.5 2.0 -26.5 18.0 -24.0 38.0 "
        "C-21.5 53.0 -8.0 60.5 6.0 59.0 "
        "C20.0 57.5 26.5 44.0 25.0 24.0 "
        "C23.5 8.0 19.5 -2.0 14.5 -10.0 Z"
    )
    palm_kage = (
        "M6.0 58.0 C19.0 56.0 25.5 43.0 24.0 24.0 "
        "C22.8 11.0 19.5 1.0 15.0 -7.0 C14.0 12.0 14.0 34.0 6.0 58.0 Z"
        if shadow_side >= 0 else
        "M-14.0 -7.0 C-22.5 4.0 -25.0 19.0 -23.0 38.0 "
        "C-20.5 51.0 -10.0 57.5 -2.0 58.0 C-11.0 38.0 -13.0 15.0 -14.0 -7.0 Z"
    )
    thenar_hl = (
        f'<path d="M-19.0 12.0 C-21.5 22.0 -19.5 34.0 -13.0 42.0" '
        f'fill="none" stroke="{skin["light"]}" stroke-width="{sw_mid * 1.15:.2f}" '
        f'stroke-linecap="round" opacity="0.58"/>'
    )
    palm_back = (
        f'<g data-hand-layer="palm_back">'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{palm_kage}" fill="{skin["kage1"]}" stroke="none" opacity="0.68"/>'
        f'{thenar_hl}'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
    )

    # Layer 2: prop_slot (bow riser/stave sits cleanly between palm_back & fingers_front)
    prop_slot = _wrap_prop_slot(prop_svg, prop_transform)

    # Layer 3: fingers_front (4 staggered tapered wrapping fingers + braced upward thumb)
    finger_specs = [
        ("pinky",  ((22.0, 46.0), (5.0, 49.5), (-13.0, 46.5)), 4.9),
        ("ring",   ((24.0, 36.0), (4.0, 39.0), (-16.5, 36.0)), 5.5),
        ("middle", ((25.0, 25.0), (3.5, 27.8), (-18.5, 25.2)), 5.8),
        ("index",  ((23.5, 14.0), (3.0, 16.5), (-17.5, 14.5)), 5.6),
    ]
    front_parts: List[str] = []
    for fname, (p0, pc, p1), hw0 in finger_specs:
        pts = _sample_quad(p0, pc, p1, steps=8)
        ws = _phalanx_widths(hw0, steps=8, taper=0.26)
        fd = _tapered_finger_path(pts, ws, tip_extend=0.58)
        front_parts.append(
            f'<path data-finger="{fname}" d="{fd}" fill="{base}" data-iro-fill="{base}" '
            f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        )
        # 1-kage underside shading on each wrapping finger
        front_parts.append(_finger_underside_kage(pts, ws, skin["kage1"], shadow_side=-shadow_side, opacity=0.72))
        front_parts.append(_finger_crease_ticks(pts, ws, skin["shade"], sw_fine, joint_ts=(0.38, 0.70)))

    # Thumb braced upward & across the upper bow riser
    th_pts = _sample_quad((-19.5, 14.0), (-25.0, 6.0), (-6.0, 9.5), steps=8)
    th_ws = _phalanx_widths(6.6, steps=8, taper=0.28)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.62)
    front_parts.append(
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.86:.2f}" stroke-linejoin="round"/>'
    )
    front_parts.append(_finger_underside_kage(th_pts, th_ws, skin["kage1"], shadow_side=shadow_side, opacity=0.62))
    front_parts.append(_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.52,)))
    front_parts.append(
        f'<path d="M-21.5 13.5 Q-19.0 16.0 -13.0 11.5" fill="none" '
        f'stroke="{skin["light"]}" stroke-width="{sw_fine * 1.4:.2f}" stroke-linecap="round" opacity="0.65"/>'
    )

    fingers_front = f'<g data-hand-layer="fingers_front">{"".join(front_parts)}</g>'
    return palm_back + prop_slot + fingers_front


# ---------------------------------------------------------------------------
# 2. BOW DRAW PINCH (3-Layer Weapon Sandwich)
# ---------------------------------------------------------------------------

def _build_bow_draw_pinch(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
    prop_svg: str,
    prop_transform: str,
) -> str:
    """Sculpted 3/4 dorsal-palmar draw hand: index + middle fingers hooked cleanly
    around a visible arrow-nock pinch pocket, braced thumb, and curled ring + pinky
    fingers with 2-kage inner-palm occlusion."""
    base = skin["base"]
    ink = skin["ink"]

    # Layer 1: palm_back (sculpted 3/4 palm + 2-kage inner-palm occlusion + curled ring & pinky + braced thumb)
    palm_d = (
        "M-14.0 -10.0 C-22.5 5.0 -24.0 24.0 -19.0 42.0 "
        "C-14.0 54.0 4.0 57.0 17.5 50.0 "
        "C24.5 44.0 25.0 26.0 21.0 10.0 "
        "C18.5 0.0 16.0 -5.0 13.5 -10.0 Z"
    )
    # 2-kage deep inner-palm occlusion recess under curled fingers
    palm_pocket = (
        "M-10.0 34.0 C-2.0 30.0 12.0 32.0 19.5 40.0 "
        "C16.0 52.0 0.0 55.0 -12.0 46.0 Z"
    )
    # Curled ring & pinky tucked into lower palm with 2-kage shadow
    ring_pts = _sample_quad((8.0, 44.0), (16.0, 56.0), (4.0, 52.0), steps=7)
    ring_ws = _phalanx_widths(5.2, steps=7, taper=0.25)
    ring_d = _tapered_finger_path(ring_pts, ring_ws, tip_extend=0.45)

    pinky_pts = _sample_quad((16.0, 38.0), (23.0, 49.0), (12.0, 47.0), steps=7)
    pinky_ws = _phalanx_widths(4.6, steps=7, taper=0.26)
    pinky_d = _tapered_finger_path(pinky_pts, pinky_ws, tip_extend=0.45)

    # Braced thumb anchored along the radial side
    th_pts = _sample_quad((-18.0, 10.0), (-29.0, 26.0), (-15.0, 41.0), steps=8)
    th_ws = _phalanx_widths(6.4, steps=8, taper=0.28)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.58)

    palm_back = (
        f'<g data-hand-layer="palm_back">'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{palm_pocket}" fill="{skin["kage2"]}" stroke="none" opacity="0.76"/>'
        f'<path data-finger="pinky" d="{pinky_d}" fill="{skin["rear_fill2"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        f'<path data-finger="ring" d="{ring_d}" fill="{skin["rear_fill"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.85:.2f}" stroke-linejoin="round"/>'
        f'{_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.50,))}'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
    )

    # Layer 2: prop_slot (arrow nock / bowstring inside the visible pinch pocket at y~58-66)
    prop_slot = _wrap_prop_slot(prop_svg, prop_transform)

    # Layer 3: fingers_front (index + middle hooked cleanly around the visible arrow-nock pinch pocket)
    # Notice the explicit gap between index (y~52..62) and middle (y~66..76) forming the nock pocket!
    idx_pts = _sample_quad((-14.0, 39.0), (-22.0, 59.0), (-6.0, 62.0), steps=8)
    idx_ws = _phalanx_widths(5.6, steps=8, taper=0.30)
    idx_d = _tapered_finger_path(idx_pts, idx_ws, tip_extend=0.56)

    mid_pts = _sample_quad((-2.0, 44.0), (-11.0, 68.0), (5.0, 72.0), steps=8)
    mid_ws = _phalanx_widths(5.7, steps=8, taper=0.30)
    mid_d = _tapered_finger_path(mid_pts, mid_ws, tip_extend=0.56)

    nock_pocket_arc = (
        f'<path d="M-9.5 62.5 Q-4.0 64.8 1.5 67.0" fill="none" '
        f'stroke="{skin["kage2"]}" stroke-width="{sw_fine * 1.25:.2f}" '
        f'stroke-linecap="round" opacity="0.58"/>'
    )

    fingers_front = (
        f'<g data-hand-layer="fingers_front">'
        f'<path data-finger="middle" d="{mid_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        f'{_finger_underside_kage(mid_pts, mid_ws, skin["kage1"], shadow_side=-shadow_side, opacity=0.72)}'
        f'{_finger_crease_ticks(mid_pts, mid_ws, skin["shade"], sw_fine, joint_ts=(0.40, 0.72))}'
        f'<path data-finger="index" d="{idx_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        f'{_finger_underside_kage(idx_pts, idx_ws, skin["kage1"], shadow_side=-shadow_side, opacity=0.68)}'
        f'{_finger_crease_ticks(idx_pts, idx_ws, skin["shade"], sw_fine, joint_ts=(0.40, 0.72))}'
        f'{nock_pocket_arc}'
        f'</g>'
    )
    return palm_back + prop_slot + fingers_front


# ---------------------------------------------------------------------------
# 3. SWORD HILT GRIP (3-Layer Weapon Sandwich, Diagonal +18° Axis)
# ---------------------------------------------------------------------------

def _build_sword_hilt_grip(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
    prop_svg: str,
    prop_transform: str,
) -> str:
    """Diagonal +18° grip axis, visible metacarpal knuckle ridge, 4 stacked tapered
    fingers wrapping diagonally across the hilt, and opposing thumb overlapping index
    middle phalanx."""
    base = skin["base"]
    ink = skin["ink"]

    # Layer 1: palm_back (metacarpal knuckle ridge + palm heel aligned to +18° diagonal axis)
    palm_d = (
        "M-14.5 -10.0 C-23.0 3.0 -26.0 19.0 -22.0 38.0 "
        "C-17.0 54.0 -2.0 62.0 14.0 56.0 "
        "C24.5 51.0 29.0 36.0 25.0 18.0 "
        "C22.0 5.0 18.5 -3.0 14.5 -10.0 Z"
    )
    # Visible metacarpal knuckle ridge along diagonal +18° line
    knuckle_ridge = (
        f'<path d="M16.0 9.0 Q21.5 14.0 23.0 21.0 M18.5 20.5 Q24.0 26.0 24.5 33.0 '
        f'M17.5 32.5 Q22.5 37.5 22.0 44.0" fill="none" stroke="{skin["light"]}" '
        f'stroke-width="{sw_fine * 1.6:.2f}" stroke-linecap="round" opacity="0.64"/>'
        f'<path d="M13.0 6.0 L21.0 47.0" fill="none" stroke="{skin["shade"]}" '
        f'stroke-width="{sw_fine:.2f}" stroke-linecap="round" opacity="0.40"/>'
    )
    palm_kage = (
        "M-14.0 -6.0 C-21.5 6.0 -23.5 21.0 -19.5 37.0 "
        "C-15.0 50.0 -4.0 56.5 6.0 56.5 C-5.0 42.0 -10.0 20.0 -14.0 -6.0 Z"
        if shadow_side < 0 else
        "M14.0 -6.0 C21.5 6.0 26.5 21.0 23.5 38.0 "
        "C20.5 50.0 12.0 56.0 4.0 56.5 C14.0 40.0 16.5 18.0 14.0 -6.0 Z"
    )
    palm_back = (
        f'<g data-hand-layer="palm_back">'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{palm_kage}" fill="{skin["kage1"]}" stroke="none" opacity="0.65"/>'
        f'{knuckle_ridge}'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
    )

    # Layer 2: prop_slot (tilted naturally with the +18° sword hilt axis if no explicit transform)
    effective_transform = prop_transform if prop_transform else "rotate(18 0 28)"
    prop_slot = _wrap_prop_slot(prop_svg, effective_transform)

    # Layer 3: fingers_front (4 stacked tapered fingers wrapping along +18° diagonal + opposing thumb)
    # +18° tilt: left-to-right rises/drops by tan(18°) ≈ 0.325 per unit x
    finger_specs = [
        ("pinky",  ((21.0, 42.0), (4.0, 49.5), (-12.0, 52.5)), 4.9),
        ("ring",   ((23.5, 31.5), (3.5, 39.0), (-15.0, 42.0)), 5.5),
        ("middle", ((25.0, 20.5), (3.0, 28.0), (-17.0, 31.5)), 5.9),
        ("index",  ((23.5,  9.5), (2.5, 17.0), (-16.0, 20.5)), 5.7),
    ]
    front_parts: List[str] = []
    for fname, (p0, pc, p1), hw0 in finger_specs:
        pts = _sample_quad(p0, pc, p1, steps=8)
        ws = _phalanx_widths(hw0, steps=8, taper=0.26)
        fd = _tapered_finger_path(pts, ws, tip_extend=0.56)
        front_parts.append(
            f'<path data-finger="{fname}" d="{fd}" fill="{base}" data-iro-fill="{base}" '
            f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        )
        front_parts.append(_finger_underside_kage(pts, ws, skin["kage1"], shadow_side=-shadow_side, opacity=0.72))
        front_parts.append(_finger_crease_ticks(pts, ws, skin["shade"], sw_fine, joint_ts=(0.36, 0.68)))

    # Opposing thumb overlapping the index middle phalanx (lock-down sword grip)
    th_pts = _sample_quad((-19.0, 7.0), (-26.0, 22.0), (4.5, 19.5), steps=8)
    th_ws = _phalanx_widths(6.5, steps=8, taper=0.28)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.60)
    front_parts.append(
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.86:.2f}" stroke-linejoin="round"/>'
    )
    front_parts.append(_finger_underside_kage(th_pts, th_ws, skin["kage2"], shadow_side=shadow_side, opacity=0.58))
    front_parts.append(_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.52,)))
    front_parts.append(
        f'<path d="M-20.5 13.0 Q-14.0 18.5 -3.0 18.0" fill="none" '
        f'stroke="{skin["light"]}" stroke-width="{sw_fine * 1.45:.2f}" stroke-linecap="round" opacity="0.65"/>'
    )

    fingers_front = f'<g data-hand-layer="fingers_front">{"".join(front_parts)}</g>'
    return palm_back + prop_slot + fingers_front


# ---------------------------------------------------------------------------
# 4. TRISHUL GRIP (3-Layer Weapon Sandwich, Vertical High-Torque Wrap)
# ---------------------------------------------------------------------------

def _build_trishul_grip(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
    prop_svg: str,
    prop_transform: str,
) -> str:
    """Vertical high-torque shaft wrap with wider palm heel, fanned opposing thumb grip,
    and stepped fingertip depth shading (rear_fill for occluded inner phalanges)."""
    base = skin["base"]
    ink = skin["ink"]

    # Layer 1: palm_back (wider high-torque palm heel + occluded inner phalanx fingertips in rear_fill)
    palm_d = (
        "M-16.5 -10.0 C-27.0 4.0 -29.5 22.0 -26.0 41.0 "
        "C-22.0 56.5 -7.0 63.0 9.0 61.5 "
        "C24.0 59.5 30.0 45.0 28.5 24.0 "
        "C27.0 8.0 22.0 -2.0 16.5 -10.0 Z"
    )
    # Stepped occluded inner phalanges peeking behind the shaft in rear_fill / rear_fill2
    occluded_tips = (
        f'<path d="M-21.0 14.0 C-26.0 16.0 -26.5 23.0 -20.5 25.0 Z" fill="{skin["rear_fill"]}" '
        f'stroke="{ink}" stroke-width="{sw_mid * 0.85:.2f}" stroke-linejoin="round"/>'
        f'<path d="M-22.0 25.5 C-27.5 27.5 -27.5 34.5 -21.0 36.5 Z" fill="{skin["rear_fill"]}" '
        f'stroke="{ink}" stroke-width="{sw_mid * 0.85:.2f}" stroke-linejoin="round"/>'
        f'<path d="M-20.0 37.5 C-25.0 39.5 -25.0 46.0 -18.5 47.5 Z" fill="{skin["rear_fill2"]}" '
        f'stroke="{ink}" stroke-width="{sw_mid * 0.85:.2f}" stroke-linejoin="round"/>'
    )
    heel_shadow = (
        "M-24.0 14.0 C-27.5 28.0 -24.0 46.0 -12.0 57.0 "
        "C-18.0 44.0 -19.5 28.0 -17.0 10.0 Z"
    )
    palm_back = (
        f'<g data-hand-layer="palm_back">'
        f'{occluded_tips}'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{heel_shadow}" fill="{skin["kage1"]}" stroke="none" opacity="0.65"/>'
        f'<path d="M-19.0 8.0 Q-14.0 26.0 -17.0 44.0" fill="none" stroke="{skin["shade"]}" '
        f'stroke-width="{sw_fine:.2f}" stroke-linecap="round" opacity="0.45"/>'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
    )

    # Layer 2: prop_slot (vertical trishul shaft)
    prop_slot = _wrap_prop_slot(prop_svg, prop_transform)

    # Layer 3: fingers_front (4 high-torque wrapping fingers with stepped fingertip depth + fanned opposing thumb)
    finger_specs = [
        ("pinky",  ((24.5, 48.0), (5.0, 50.0), (-15.0, 48.5)), 5.1, skin["rear_fill"]),
        ("ring",   ((27.0, 37.0), (4.5, 38.8), (-18.0, 37.2)), 5.7, base),
        ("middle", ((28.0, 25.5), (4.0, 27.0), (-19.5, 25.8)), 6.1, base),
        ("index",  ((26.5, 14.0), (4.0, 15.2), (-18.0, 14.2)), 5.8, skin["mid"]),
    ]
    front_parts: List[str] = []
    for fname, (p0, pc, p1), hw0, ffill in finger_specs:
        pts = _sample_quad(p0, pc, p1, steps=8)
        ws = _phalanx_widths(hw0, steps=8, taper=0.24)
        fd = _tapered_finger_path(pts, ws, tip_extend=0.55)
        front_parts.append(
            f'<path data-finger="{fname}" d="{fd}" fill="{ffill}" data-iro-fill="{base}" '
            f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        )
        # Stepped fingertip depth shading at the distal tip (inner occluded side)
        tip_x, tip_y = pts[-1]
        front_parts.append(
            f'<ellipse cx="{tip_x + 2.0:.2f}" cy="{tip_y:.2f}" rx="{ws[-1] * 0.85:.2f}" '
            f'ry="{ws[-1] * 0.72:.2f}" fill="{skin["rear_fill"]}" stroke="none" opacity="0.52"/>'
        )
        front_parts.append(_finger_underside_kage(pts, ws, skin["kage1"], shadow_side=-shadow_side, opacity=0.72))
        front_parts.append(_finger_crease_ticks(pts, ws, skin["shade"], sw_fine, joint_ts=(0.35, 0.68)))

    # Fanned opposing thumb bracing firmly across the upper shaft
    th_pts = _sample_quad((-21.5, 6.0), (-30.5, 21.0), (2.0, 22.5), steps=8)
    th_ws = _phalanx_widths(6.9, steps=8, taper=0.26)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.62)
    front_parts.append(
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.88:.2f}" stroke-linejoin="round"/>'
    )
    front_parts.append(_finger_underside_kage(th_pts, th_ws, skin["kage2"], shadow_side=shadow_side, opacity=0.56))
    front_parts.append(_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.50,)))
    front_parts.append(
        f'<path d="M-23.5 13.0 Q-16.0 20.5 -4.0 21.0" fill="none" '
        f'stroke="{skin["light"]}" stroke-width="{sw_fine * 1.5:.2f}" stroke-linecap="round" opacity="0.66"/>'
    )

    fingers_front = f'<g data-hand-layer="fingers_front">{"".join(front_parts)}</g>'
    return palm_back + prop_slot + fingers_front


# ---------------------------------------------------------------------------
# 5. ABHAYA MUDRA (Graceful Upright Blessing Palm)
# ---------------------------------------------------------------------------

def _build_abhaya_mudra(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
    show_chakra: bool,
) -> str:
    """Graceful upright blessing palm with 5 individually articulated 3-phalanx
    tapered fingers, inter-digital webbing shadow wedges, sculpted thenar thumb-mound
    plane, optional palm chakra motif, and 1-kage shadow along ulnar edge."""
    base = skin["base"]
    ink = skin["ink"]

    palm_d = (
        "M-15.0 -10.0 C-24.5 4.0 -27.5 22.0 -25.0 44.0 "
        "C-23.5 54.0 -12.0 58.5 0.0 59.0 "
        "C12.5 59.0 23.0 54.0 25.0 43.0 "
        "C27.0 24.0 24.0 6.0 15.0 -10.0 Z"
    )
    # 1-kage shadow along ulnar edge (pinky side, +x)
    ulnar_kage = (
        "M14.5 -8.0 C23.0 7.0 26.0 24.0 24.2 43.0 "
        "C22.5 52.5 14.5 57.0 8.5 58.0 "
        "C15.5 44.0 17.5 22.0 14.5 -8.0 Z"
    )
    # Sculpted thenar thumb-mound plane (radial/thumb side, -x)
    thenar_plane = (
        f'<path d="M-15.5 4.0 C-24.5 14.0 -24.5 31.0 -16.5 42.0 '
        f'C-9.5 39.0 -7.5 26.0 -10.5 11.0 Z" '
        f'fill="{skin["light"]}" stroke="none" opacity="0.42"/>'
        f'<path d="M-10.5 11.0 C-7.5 24.0 -10.0 37.5 -17.5 44.0" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="{sw_fine * 1.15:.2f}" '
        f'stroke-linecap="round" opacity="0.54"/>'
    )
    # Subtle palm life/heart/head creases
    palm_creases = (
        f'<path d="M-18.0 35.0 Q-2.0 30.5 16.5 34.0 M-14.0 43.0 Q2.0 39.5 19.0 41.5" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="{sw_fine:.2f}" '
        f'stroke-linecap="round" opacity="0.44"/>'
    )

    # Optional sacred palm chakra motif
    chakra_svg = ""
    if show_chakra:
        spokes = []
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            x1, y1 = math.cos(rad) * 3.4, 30.0 + math.sin(rad) * 3.4
            x2, y2 = math.cos(rad) * 9.0, 30.0 + math.sin(rad) * 9.0
            spokes.append(
                f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                f'stroke="{_CHAKRA_VERMILION}" stroke-width="{sw_fine * 0.95:.2f}" opacity="0.78"/>'
            )
        chakra_svg = (
            f'<g data-hand-motif="chakra">'
            f'<circle cx="0.0" cy="30.0" r="10.2" fill="none" stroke="{_CHAKRA_GOLD}" '
            f'stroke-width="{sw_fine * 1.4:.2f}" opacity="0.72"/>'
            f'<circle cx="0.0" cy="30.0" r="8.6" fill="none" stroke="{_CHAKRA_VERMILION}" '
            f'stroke-width="{sw_fine * 1.15:.2f}" opacity="0.80"/>'
            f'{"".join(spokes)}'
            f'<circle cx="0.0" cy="30.0" r="3.1" fill="{_CHAKRA_VERMILION}" stroke="none" opacity="0.82"/>'
            f'<circle cx="0.0" cy="30.0" r="1.3" fill="{_CHAKRA_GOLD}" stroke="none" opacity="0.90"/>'
            f'</g>'
        )

    # 5 individually articulated 3-phalanx tapered fingers
    finger_specs = [
        ("index",  ((-17.5, 51.0), (-19.5, 76.0), (-18.5, 102.0)), 5.8),
        ("middle", (( -5.8, 53.0), ( -6.0, 81.0), ( -5.5, 110.5)), 6.1),
        ("ring",   ((  6.2, 52.5), (  7.0, 79.0), (  7.8, 105.5)), 5.7),
        ("pinky",  (( 17.5, 49.5), ( 19.5, 71.0), ( 21.0,  92.0)), 4.9),
    ]
    finger_parts: List[str] = []
    for fname, (p0, pc, p1), hw0 in finger_specs:
        pts = _sample_quad(p0, pc, p1, steps=9)
        ws = _phalanx_widths(hw0, steps=9, taper=0.36)
        fd = _tapered_finger_path(pts, ws, tip_extend=0.72)
        finger_parts.append(
            f'<path data-finger="{fname}" d="{fd}" fill="{base}" data-iro-fill="{base}" '
            f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        )
        finger_parts.append(_finger_underside_kage(pts, ws, skin["kage1"], shadow_side=shadow_side, opacity=0.58))
        finger_parts.append(_finger_crease_ticks(pts, ws, skin["shade"], sw_fine, joint_ts=(0.35, 0.67)))

    # Inter-digital webbing shadow wedges between index-middle, middle-ring, ring-pinky
    webbing_wedges = (
        f'<path d="M-13.2 52.5 L-11.6 60.5 L-10.2 53.0 Z" fill="{skin["kage2"]}" stroke="none" opacity="0.68"/>'
        f'<path d="M-1.2 53.5 L0.2 61.5 L1.8 53.5 Z" fill="{skin["kage2"]}" stroke="none" opacity="0.68"/>'
        f'<path d="M10.8 52.0 L12.4 59.5 L13.8 51.0 Z" fill="{skin["kage2"]}" stroke="none" opacity="0.68"/>'
    )

    # Articulated thumb curving gracefully alongside the palm
    th_pts = _sample_quad((-21.0, 14.0), (-34.5, 32.0), (-29.0, 56.5), steps=8)
    th_ws = _phalanx_widths(6.6, steps=8, taper=0.34)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.68)
    thumb_svg = (
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.85:.2f}" stroke-linejoin="round"/>'
        f'{_finger_underside_kage(th_pts, th_ws, skin["kage1"], shadow_side=shadow_side, opacity=0.56)}'
        f'{_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.52,))}'
    )

    return (
        f'<g data-hand-layer="palm">'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{ulnar_kage}" fill="{skin["kage1"]}" stroke="none" opacity="0.66"/>'
        f'{thenar_plane}'
        f'{palm_creases}'
        f'{chakra_svg}'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
        f'<g data-hand-layer="fingers">'
        f'{"".join(finger_parts)}'
        f'<path d="M-22.0 46.0 Q0 49.5 21.5 45.5 L22.0 54.0 Q0 57.5 -22.5 54.0 Z" fill="{base}" data-iro-fill="{base}" stroke="none"/>'
        f'{webbing_wedges}'
        f'{thumb_svg}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 6. DIALOGUE OPEN (Asymmetric Relaxed Theatrical Gesture)
# ---------------------------------------------------------------------------

def _build_dialogue_open(
    skin: Dict[str, str],
    sw_outer: float,
    sw_mid: float,
    sw_fine: float,
    shadow_side: int,
) -> str:
    """Asymmetric relaxed theatrical gesture: index slightly extended, middle/ring
    gently curved, pinky softly lifted, natural abducted thumb, with delicate
    knuckle/palm crease lines and wrist-tendon tapers."""
    base = skin["base"]
    ink = skin["ink"]

    palm_d = (
        "M-14.5 -10.0 C-23.5 4.0 -26.5 22.0 -23.5 42.0 "
        "C-20.5 53.5 -9.0 58.0 3.0 57.5 "
        "C14.5 56.5 23.0 50.0 24.5 39.0 "
        "C26.0 21.0 22.5 5.0 14.5 -10.0 Z"
    )
    kage_palm = (
        "M13.5 -7.5 C21.5 6.0 25.0 22.0 23.5 39.0 "
        "C22.0 49.0 14.0 55.0 7.0 56.5 C15.0 42.0 16.5 20.0 13.5 -7.5 Z"
        if shadow_side >= 0 else
        "M-13.5 -7.5 C-22.0 6.0 -24.5 22.0 -22.0 41.0 "
        "C-19.5 51.0 -11.0 55.5 -4.0 56.5 C-12.5 41.0 -14.5 19.0 -13.5 -7.5 Z"
    )
    palm_creases = (
        f'<path d="M-15.5 14.0 C-10.0 24.0 -10.5 36.0 -16.5 44.0" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="{sw_fine:.2f}" stroke-linecap="round" opacity="0.50"/>'
        f'<path d="M-16.0 33.5 Q0.0 29.0 16.0 33.0 M-11.0 43.0 Q4.0 40.0 18.0 41.5" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="{sw_fine:.2f}" stroke-linecap="round" opacity="0.44"/>'
        f'<path d="M-18.0 12.0 C-21.5 21.0 -20.0 31.0 -15.0 37.5" '
        f'fill="none" stroke="{skin["light"]}" stroke-width="{sw_mid:.2f}" stroke-linecap="round" opacity="0.52"/>'
    )

    # Asymmetric relaxed finger articulation:
    # - index: slightly extended and expressive
    # - middle & ring: gently curved inward (slight foreshortening)
    # - pinky: softly lifted/abducted outward
    finger_specs = [
        ("ring",   ((  6.5, 51.0), (  9.5, 72.0), (  5.5,  91.0)), 5.5, skin["rear_fill"]),
        ("middle", (( -4.5, 52.5), ( -3.5, 76.0), ( -6.0,  98.5)), 5.9, base),
        ("pinky",  (( 17.5, 47.0), ( 26.0, 66.0), ( 31.5,  84.5)), 4.7, skin["mid"]),
        ("index",  ((-16.5, 50.0), (-21.0, 77.0), (-23.0, 105.0)), 5.7, skin["mid"]),
    ]
    finger_parts: List[str] = []
    for fname, (p0, pc, p1), hw0, ffill in finger_specs:
        pts = _sample_quad(p0, pc, p1, steps=9)
        ws = _phalanx_widths(hw0, steps=9, taper=0.36)
        fd = _tapered_finger_path(pts, ws, tip_extend=0.70)
        finger_parts.append(
            f'<path data-finger="{fname}" d="{fd}" fill="{ffill}" data-iro-fill="{base}" '
            f'stroke="{ink}" stroke-width="{sw_mid:.2f}" stroke-linejoin="round"/>'
        )
        finger_parts.append(_finger_underside_kage(pts, ws, skin["kage1"], shadow_side=shadow_side, opacity=0.58))
        finger_parts.append(_finger_crease_ticks(pts, ws, skin["shade"], sw_fine, joint_ts=(0.36, 0.68)))

    # Natural abducted thumb
    th_pts = _sample_quad((-19.5, 13.0), (-36.0, 26.0), (-41.5, 48.0), steps=8)
    th_ws = _phalanx_widths(6.5, steps=8, taper=0.35)
    th_d = _tapered_finger_path(th_pts, th_ws, tip_extend=0.68)
    thumb_svg = (
        f'<path data-finger="thumb" d="{th_d}" fill="{skin["mid"]}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer * 0.85:.2f}" stroke-linejoin="round"/>'
        f'{_finger_underside_kage(th_pts, th_ws, skin["kage1"], shadow_side=shadow_side, opacity=0.56)}'
        f'{_finger_crease_ticks(th_pts, th_ws, skin["shade"], sw_fine, joint_ts=(0.50,))}'
    )

    return (
        f'<g data-hand-layer="palm">'
        f'<path d="{palm_d}" fill="{base}" data-iro-fill="{base}" '
        f'stroke="{ink}" stroke-width="{sw_outer:.2f}" stroke-linejoin="round"/>'
        f'<path d="{kage_palm}" fill="{skin["kage1"]}" stroke="none" opacity="0.62"/>'
        f'{palm_creases}'
        f'{_wrist_tendon_taper(skin, sw_fine)}'
        f'</g>'
        f'<g data-hand-layer="fingers">'
        f'{"".join(finger_parts)}'
        f'<path d="M-21.0 45.0 Q2.0 49.5 21.5 43.0 L21.0 52.0 Q1.0 56.5 -21.5 52.5 Z" fill="{base}" data-iro-fill="{base}" stroke="none"/>'
        f'{thumb_svg}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Public Main API
# ---------------------------------------------------------------------------

def build_articulated_hand_svg(
    pose_kind: str,
    side: int = 1,
    view: str = "front",
    sk: Optional[Dict[str, str]] = None,
    sid: str = "h",
    light_dir_x: float = -0.7,
    ps: float = 1.0,
    *,
    prop_svg: str = "",
    prop_transform: str = "",
    show_chakra: bool = False,
) -> str:
    """Build an articulated 5-finger theatrical anime hand SVG group anchored at wrist (0, 0).

    Parameters
    ----------
    pose_kind:
        Canonical pose name (``bow_grip``, ``bow_draw_pinch``, ``sword_hilt_grip``,
        ``trishul_grip``, ``abhaya_mudra``, ``dialogue_open``) or any legacy alias in
        ``HAND_POSE_ALIASES``.
    side:
        ``1`` for canonical right-hand orientation, ``-1`` for mirrored left-hand orientation.
    view:
        ``"front"``, ``"three_quarter"`` (or ``"3/4"``), or ``"side"``.
    sk:
        Skin palette dict (expects ``base``, ``mid``, ``light``, ``shade``, ``edge``).
    sid:
        Unique SVG identifier prefix for the root hand group.
    light_dir_x:
        Horizontal key-light direction (negative = light from left, shadow on right).
    ps:
        Proportion / stroke scale factor (default ``1.0``).
    prop_svg:
        Optional SVG markup for a held weapon/prop sandwiched inside ``prop_slot``
        (for weapon-grip poses).
    prop_transform:
        Optional SVG ``transform`` applied to ``prop_svg`` inside ``prop_slot``.
    show_chakra:
        When ``True`` on ``abhaya_mudra``, renders a sacred palm *chakra* motif.
    """
    pose = resolve_hand_pose(pose_kind)
    v = _norm_view(view)
    skin = _resolve_skin(sk)
    sd = -1 if int(side) < 0 else 1
    ps_clamped = max(0.35, min(3.0, float(ps)))

    # 3-Tier Line Weights (zero grow=15 bloat)
    sw_outer = 2.8 * ps_clamped
    sw_mid = 1.7 * ps_clamped
    sw_fine = 0.8 * ps_clamped

    # Directional shadow side flips cleanly with light_dir_x and horizontal mirroring
    shadow_side = (1 if float(light_dir_x) <= 0.0 else -1) * sd

    # View foreshortening matrix preserving wrist origin at (0, 0)
    if v == "three_quarter":
        vx_scale = 0.86 * sd
        vy_scale = 1.00
        skew_part = f" skewY({-3.5:.2f})"
    elif v == "side":
        vx_scale = 0.72 * sd
        vy_scale = 1.02
        skew_part = f" skewY({-5.0:.2f})"
    else:
        vx_scale = 1.00 * sd
        vy_scale = 1.00
        skew_part = ""

    if pose == "bow_grip":
        body = _build_bow_grip(skin, sw_outer, sw_mid, sw_fine, shadow_side, prop_svg, prop_transform)
    elif pose == "bow_draw_pinch":
        body = _build_bow_draw_pinch(skin, sw_outer, sw_mid, sw_fine, shadow_side, prop_svg, prop_transform)
    elif pose == "sword_hilt_grip":
        body = _build_sword_hilt_grip(skin, sw_outer, sw_mid, sw_fine, shadow_side, prop_svg, prop_transform)
    elif pose == "trishul_grip":
        body = _build_trishul_grip(skin, sw_outer, sw_mid, sw_fine, shadow_side, prop_svg, prop_transform)
    elif pose == "abhaya_mudra":
        body = _build_abhaya_mudra(skin, sw_outer, sw_mid, sw_fine, shadow_side, show_chakra)
    else:
        body = _build_dialogue_open(skin, sw_outer, sw_mid, sw_fine, shadow_side)

    transform_str = f"scale({vx_scale:.3f} {vy_scale:.3f}){skew_part}"
    return (
        f'<g id="{sid}_hand_{pose}" data-hand-pose="{pose}" data-hand-view="{v}" '
        f'data-iro-fill="{skin["base"]}" transform="{transform_str}">'
        f'{body}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Visual QA Contact Sheet Helper
# ---------------------------------------------------------------------------

def _qa_sample_prop(pose: str) -> Tuple[str, str]:
    """Minimal stylized vector prop stubs for visual QA of 3-layer prop sandwiching."""
    if pose == "bow_grip":
        return (
            '<rect x="-7.5" y="-40" width="15" height="156" rx="5" fill="#7a4522" stroke="#24192e" stroke-width="2.4"/>'
            '<rect x="-8.5" y="10" width="17" height="40" rx="3" fill="#c99532" stroke="#24192e" stroke-width="1.8"/>',
            "",
        )
    if pose == "bow_draw_pinch":
        return (
            '<line x1="-18" y1="64" x2="72" y2="64" stroke="#8a5a2b" stroke-width="4.2" stroke-linecap="round"/>'
            '<path d="M-20 64 L-28 57 L-24 64 L-28 71 Z" fill="#d94e34" stroke="#24192e" stroke-width="1.4"/>'
            '<line x1="-18" y1="-24" x2="-18" y2="128" stroke="#e8dec4" stroke-width="2.0"/>',
            "",
        )
    if pose == "sword_hilt_grip":
        return (
            '<rect x="-7.5" y="-50" width="15" height="156" rx="4" fill="#5e2a2a" stroke="#24192e" stroke-width="2.2"/>'
            '<path d="M-28 -12 Q0 -20 28 -12 L24 -2 Q0 -8 -24 -2 Z" fill="#d9a438" stroke="#24192e" stroke-width="2.0"/>'
            '<circle cx="0" cy="108" r="10.5" fill="#d9a438" stroke="#24192e" stroke-width="2.0"/>',
            "rotate(18 0 28)",
        )
    if pose == "trishul_grip":
        return (
            '<rect x="-6.5" y="-40" width="13" height="162" rx="3" fill="#c99532" stroke="#24192e" stroke-width="2.2"/>'
            '<rect x="-8.0" y="6" width="16" height="6" rx="2" fill="#8f5b1e" stroke="#24192e" stroke-width="1.4"/>'
            '<rect x="-8.0" y="54" width="16" height="6" rx="2" fill="#8f5b1e" stroke="#24192e" stroke-width="1.4"/>',
            "",
        )
    return "", ""


def render_hand_poses_sheet_svg(sk: Optional[Dict[str, str]] = None) -> str:
    """Render all 6 canonical poses side-by-side on a warm parchment strip for automated visual QA."""
    skin = _resolve_skin(sk)
    cell_w = 240
    total_w = cell_w * len(CANONICAL_HAND_POSES)
    total_h = 340

    cells: List[str] = []
    for idx, pose in enumerate(CANONICAL_HAND_POSES):
        cx = idx * cell_w + cell_w // 2
        cy = 114
        prop_svg, prop_tf = _qa_sample_prop(pose)
        hand_svg = build_articulated_hand_svg(
            pose,
            side=1,
            view="front",
            sk=skin,
            sid=f"qa_{idx}",
            light_dir_x=-0.7,
            ps=1.0,
            prop_svg=prop_svg,
            prop_transform=prop_tf,
            show_chakra=(pose == "abhaya_mudra"),
        )
        # Subtle card divider & label
        cells.append(
            f'<g>'
            f'<rect x="{idx * cell_w + 12}" y="46" width="{cell_w - 24}" height="248" rx="12" '
            f'fill="#fbf5e6" stroke="#d8c8a8" stroke-width="1.5"/>'
            f'<g transform="translate({cx} {cy}) scale(1.22)">{hand_svg}</g>'
            f'<text x="{cx}" y="318" text-anchor="middle" font-family="sans-serif" '
            f'font-size="15" font-weight="600" fill="#3a2920">{pose}</text>'
            f'</g>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" '
        f'viewBox="0 0 {total_w} {total_h}">'
        f'<rect width="{total_w}" height="{total_h}" fill="#f3e9d2"/>'
        f'<text x="24" y="30" font-family="sans-serif" font-size="18" font-weight="700" fill="#2b1e17">'
        f'Kit v126.0.0 — Articulated 5-Finger Theatrical Hands &amp; 3-Layer Weapon-Grip QA Sheet'
        f'</text>'
        f'{"".join(cells)}'
        f'</svg>'
    )
