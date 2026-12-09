#!/usr/bin/env python3
"""Cinema-grade Front-View Discus / Sudarshana Chakra Visual Effects Module.

Broadcast-sakuga front-view chakra VFX calibrated to the warm grainy Shin-chan
crayon palette (zero pure black, zero pure white, zero neon RGB, zero cold cyan).

Public API
----------
1. `front_chakra_spin_launch_frame(...)`
   - Finger-Synced Launch (0.00-0.22): revs directly on caster's raised right
     index fingertip with concentric warm-gold lotus petals, rotating
     Sanskrit-inspired calligraphic mantra glyphs, and swirling spark rings.
   - Foreshortened Camera-Rush (0.22-0.68): caster's hand opens in follow-through
     (no duplicate chakra on finger) as a giant foreshortened multi-layered
     serrated chakra hurtles straight toward the camera with 3-layer luminosity,
     perspective spiral slipstream, and radial anime speed needles.
   - Boomerang Return & Finger Catch (0.68-1.00): curves smoothly back onto the
     re-raised fingertip with a crisp 4-point golden catch glint (or slices past
     the camera off-screen when `return_to_hand=False`).
2. `front_chakra_slicing_barrage_frame(...)`
   - Dramatic double-arc diagonal figure-8 front slicing pass across the camera
     plane with blazing spark trails and stepped crescent afterimages.
3. `USAGE_NOTES` (structured production notes for directors and narration).
"""

from __future__ import annotations

import inspect
import itertools
import math
import re
from typing import Any, Dict, List, Optional, Tuple

__all__ = [
    "CHAKRA_WEAPONS",
    "USAGE_NOTES",
    "CHAKRA_FRONT_FX_USAGE_NOTES",
    "front_chakra_spin_launch_frame",
    "front_chakra_slicing_barrage_frame",
]

# ---------------------------------------------------------------------------
# 1. WARM GRAINY SHIN-CHAN CRAYON PALETTE (100% STRICT-FX COMPLIANT)
# ---------------------------------------------------------------------------

WARM_IVORY = "#faf2dc"
BRIGHT_GOLD = "#f6d47a"
ANTIQUE_GOLD = "#d49a38"
SAFFRON = "#e89c30"
VERMILION = "#c84228"
DEEP_CRIMSON = "#9b2a1c"
WARM_INK = "#2a1d14"

PARCHMENT_BG = "#f4ead6"
PARCHMENT_AGED = "#e4d2b4"
PARCHMENT_EDGE = "#c8ad85"
SANDSTONE = "#dbc5a2"
CLAY_MID = "#c4a782"
CLAY_DARK = "#a78968"
TERRACOTTA = "#9c6244"
SHADOW_PLUM = "#483344"

# Weapon-family palettes (all strictly warm-crayon compliant)
CHAKRA_WEAPONS: Dict[str, Dict[str, Any]] = {
    "sudarshana_chakra": {
        "label": "Sudarshana Chakra",
        "core": WARM_IVORY,
        "bright": BRIGHT_GOLD,
        "mid": SAFFRON,
        "antique": ANTIQUE_GOLD,
        "outer": VERMILION,
        "deep": DEEP_CRIMSON,
        "ink": WARM_INK,
        "accent": SAFFRON,
        "teeth": 28,
        "inner_teeth": 16,
        "style": "solar",
    },
    "kala_chakra": {
        "label": "Kala Chakra",
        "core": WARM_IVORY,
        "bright": BRIGHT_GOLD,
        "mid": ANTIQUE_GOLD,
        "antique": "#8c5b80",
        "outer": "#613860",
        "deep": "#3a223d",
        "ink": WARM_INK,
        "accent": "#7a4d72",
        "teeth": 24,
        "inner_teeth": 12,
        "style": "cosmic_time",
    },
    "vajra_chakra": {
        "label": "Vajra Chakra",
        "core": WARM_IVORY,
        "bright": BRIGHT_GOLD,
        "mid": SAFFRON,
        "antique": "#b86b24",
        "outer": "#d4882a",
        "deep": "#7c3f1c",
        "ink": WARM_INK,
        "accent": BRIGHT_GOLD,
        "teeth": 32,
        "inner_teeth": 16,
        "style": "thunder",
    },
}

_WEAPON_ALIASES: Dict[str, str] = {
    "sudarshana": "sudarshana_chakra",
    "sudarshana_chakra": "sudarshana_chakra",
    "chakra": "sudarshana_chakra",
    "discus": "sudarshana_chakra",
    "kala": "kala_chakra",
    "kala_chakra": "kala_chakra",
    "time_chakra": "kala_chakra",
    "vajra": "vajra_chakra",
    "vajra_chakra": "vajra_chakra",
    "thunder_chakra": "vajra_chakra",
}

# ---------------------------------------------------------------------------
# 2. STRUCTURED USAGE NOTES
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "front_chakra_spin_launch": {
        "title": "Front-View Sudarshana Chakra Finger-Synced Launch & Camera-Rush",
        "default_canon": "vishnu",
        "default_weapon": "sudarshana_chakra",
        "when_to_use": (
            "Use for climactic divine interventions, karmic reckonings, or "
            "unstoppable dharma-enforcement beats where Vishnu, Krishna, or a "
            "celestial guardian summons the spinning discus on a raised index "
            "finger, launches it straight into the viewer's plane, and optionally "
            "catches it on the boomerang return."
        ),
        "avoid_when": (
            "Avoid in quiet conversational scenes, early low-stakes skirmishes, "
            "or tight two-shot dialogues where a full-frame camera-rush would "
            "overpower subtle emotional acting."
        ),
        "narration_beats": [
            "0.00-0.22 (Finger-Synced Ignition): 'Upon his raised finger, a thousand suns awoke.'",
            "0.22-0.68 (Foreshortened Camera-Rush): 'He loosed the Sudarshana—tearing through illusion itself.'",
            "0.68-1.00 (Boomerang Catch / Clean Pass): 'Justice fulfilled, the sacred wheel returned to rest.'",
        ],
        "recommended_views": ["front", "low_angle_front", "hero_close_medium"],
        "recommended_sfx": [
            "0.00-0.22: Rising celestial Shankha overtone + metallic spinning-top harmonic rev-up",
            "0.22-0.68: Doppler razor-whoosh + blazing solar fire-wheel roar + sharp wind shear",
            "0.68-1.00: Curved return whistle + crisp temple-bell chime glint on finger catch",
        ],
    },
    "front_chakra_slicing_barrage": {
        "title": "Front-View Double-Arc Figure-8 Chakra Slicing Barrage",
        "default_canon": "krishna",
        "default_weapon": "sudarshana_chakra",
        "when_to_use": (
            "Use for high-tempo crowd-clearing, shattering incoming dark astras, "
            "or showcasing effortless divine mastery as the discus carves a blazing "
            "diagonal figure-8 across the foreground camera plane."
        ),
        "avoid_when": (
            "Avoid when a single deliberate, solemn strike is needed (use "
            "front_chakra_spin_launch instead for singular fateful impact)."
        ),
        "narration_beats": [
            "0.00-0.35 (First Diagonal Arc): 'With a gentle flick of the wrist, the wheel carved light across the sky.'",
            "0.35-0.72 (Foreground Cross-Cut): 'Left and right, every dark weapon fell severed in twin arcs of fire.'",
            "0.72-1.00 (Infinity Completion): 'Not a single shadow remained standing before the sacred discus.'",
        ],
        "recommended_views": ["front", "dynamic_medium_wide"],
        "recommended_sfx": [
            "0.00-0.35: Twin stereo-panned metallic blade whooshes + rising ember crackle",
            "0.35-0.72: Rapid double-doppler slicing sweep + resonant golden chime trails",
            "0.72-1.00: Crisp spark-shower decay + lingering warm harmonic hum",
        ],
    },
}

CHAKRA_FRONT_FX_USAGE_NOTES = USAGE_NOTES

# ---------------------------------------------------------------------------
# 3. SAFE MATH, SANITIZATION & SVG PATH HELPERS
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_CRAYON_DEF_RE = re.compile(r'<filter\s+id="crayon"[^>]*>.*?</filter>', re.DOTALL)
_HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")

_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="3" seed="11" result="n"/>'
    '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.1" '
    'xChannelSelector="R" yChannelSelector="G"/>'
    '</filter>'
)


def _clean_uid(uid: Optional[str], prefix: str = "cfx") -> str:
    raw = str(uid).strip() if uid is not None else ""
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", raw)
    return cleaned if cleaned else f"{prefix}_{next(_UID_COUNTER)}"


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _clamp01(u: Any) -> float:
    try:
        v = float(u)
        if not math.isfinite(v):
            return 0.5
    except (TypeError, ValueError):
        return 0.5
    return _clamp(v, 0.0, 1.0)


def _safe_dim(val: Any, default: int, lo: int = 160, hi: int = 4096) -> int:
    try:
        iv = int(round(float(val)))
        return max(lo, min(hi, iv))
    except (TypeError, ValueError):
        return default


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(u: float) -> float:
    u = _clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(u: float) -> float:
    u = _clamp(u, 0.0, 1.0)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out_cubic(u: float) -> float:
    u = _clamp(u, 0.0, 1.0)
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0


def _bell(p: float, peak: float = 0.5, width: float = 0.25) -> float:
    if width <= 1e-6:
        return 0.0
    d = (p - peak) / width
    return math.exp(-d * d * 2.2)


def _hash01(idx: int, seed: int = 23) -> float:
    x = math.sin((idx + 1) * 12.9898 + seed * 78.233) * 43758.5453
    return x - math.floor(x)


def _fmt(v: float) -> str:
    return f"{v:.1f}"


def _xml_escape(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _safe_bg(bg: Any, default: str = PARCHMENT_BG) -> str:
    if bg is None:
        return default
    s = str(bg).strip()
    if s.lower() in ("none", "transparent", ""):
        return "none"
    if _HEX_RE.match(s):
        return s
    return default


def _resolve_weapon(weapon: Any) -> Tuple[str, Dict[str, Any]]:
    raw = str(weapon).strip().lower() if weapon is not None else ""
    key = _WEAPON_ALIASES.get(raw, raw)
    if key not in CHAKRA_WEAPONS:
        key = "sudarshana_chakra"
    return key, CHAKRA_WEAPONS[key]


def _strip_crayon_filter_defs(svg_text: str) -> str:
    return _CRAYON_DEF_RE.sub("", svg_text)


def _tapered_ribbon_path(
    pts: List[Tuple[float, float]],
    widths: List[float],
) -> str:
    """Build a closed smooth tapered polygon path along a polyline."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            dx = pts[1][0] - pts[0][0]
            dy = pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx = pts[-1][0] - pts[-2][0]
            dy = pts[-1][1] - pts[-2][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        hw = widths[i] * 0.5
        left_pts.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        right_pts.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    poly = left_pts + list(reversed(right_pts))
    return "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in poly) + " Z"


def _ember_spark_svg(
    x: float,
    y: float,
    angle_deg: float,
    length: float,
    width: float,
    fill: str,
    opacity: float = 0.90,
) -> str:
    hl = length * 0.5
    hw = width * 0.5
    return (
        f'<path d="M{_fmt(-hl)} 0 Q0 {_fmt(-hw)} {_fmt(hl)} 0 '
        f'Q0 {_fmt(hw)} {_fmt(-hl)} 0 Z" '
        f'transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(angle_deg)})" '
        f'fill="{fill}" opacity="{opacity:.3f}"/>'
    )


def _four_point_glint_svg(
    cx: float,
    cy: float,
    r_major: float,
    r_minor: float,
    rot_deg: float,
    core_col: str,
    glow_col: str,
    ink_col: str,
    opacity: float = 0.96,
) -> str:
    """Crisp 4-point sakuga golden catch glint with inner diamond core."""
    pts: List[Tuple[float, float]] = []
    for i in range(8):
        ang = i * (math.pi / 4.0)
        rad = r_major if (i % 2 == 0) else r_minor
        pts.append((math.cos(ang) * rad, math.sin(ang) * rad))
    d_outer = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts) + " Z"

    pts_in: List[Tuple[float, float]] = []
    for i in range(8):
        ang = i * (math.pi / 4.0)
        rad = (r_major * 0.58) if (i % 2 == 0) else (r_minor * 0.52)
        pts_in.append((math.cos(ang) * rad, math.sin(ang) * rad))
    d_inner = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts_in) + " Z"

    return (
        f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(rot_deg)})" '
        f'opacity="{opacity:.3f}">'
        f'<circle cx="0" cy="0" r="{_fmt(r_major * 0.34)}" fill="{glow_col}" opacity="0.48"/>'
        f'<path d="{d_outer}" fill="{glow_col}" stroke="{ink_col}" '
        f'stroke-width="{_fmt(max(1.2, r_major * 0.032))}" stroke-linejoin="round"/>'
        f'<path d="{d_inner}" fill="{core_col}"/>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 4. HAND-SYNCED FRONT CHARACTER BUILDER (ZERO DUPLICATE WEAPON ON FINGER)
# ---------------------------------------------------------------------------


def _build_hand_synced_character(
    canon: Any,
    fallback_canon: str,
    uid: str,
    cx: float,
    base_y: float,
    scale: float,
    halo: bool,
    expression: str,
    launch_upper: float,
    launch_fore: float,
    launch_hand: str = "open",
    torso_tilt: float = 0.0,
) -> Tuple[str, Tuple[float, float]]:
    """Build a front-view canon character with animated launching right arm and
    return `(svg_group, (fingertip_x, fingertip_y))` in exact canvas coordinates.

    Always passes `hide_hand_weapon=True` and `unarmed=True` so no static
    duplicate chakra remains on the character's finger after launch.
    """
    try:
        import kit_registry
        from crayon_human import Arm

        key = str(canon).strip().lower() if canon is not None else ""
        try:
            builder = kit_registry.get_character(key or fallback_canon)
        except (KeyError, ValueError, TypeError):
            builder = kit_registry.get_character(fallback_canon)

        sig = inspect.signature(builder)
        params = sig.parameters
        has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

        # Four-armed deities keep their signature upper-right launch arm (sd=+1)
        is_four_arm = key in ("vishnu", "durga", "shiva_nataraja", "lakshmi", "saraswati", "brahma", "ganesha")
        if is_four_arm:
            custom_arms = [
                Arm("L", 24, 18, hand="fist"),
                Arm("R", 24, 46, hand="open"),
                Arm("L", 58, 158, hand="open", dy=-12),
                Arm("R", launch_upper, launch_fore, hand=launch_hand, dy=-12),
            ]
        else:
            custom_arms = [
                Arm("L", 28, 34, hand="open"),
                Arm("R", launch_upper, launch_fore, hand=launch_hand, dy=-8),
            ]

        desired: Dict[str, Any] = {
            "uid": uid,
            "view": "front",
            "facing": 1,
            "halo": bool(halo),
            "hide_hand_weapon": True,
            "unarmed": True,
            "arms": custom_arms,
        }
        if "em" in params:
            desired["em"] = expression
        if "tilt" in params or has_varkw:
            desired["tilt"] = torso_tilt

        call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
        char_obj = builder(**call_kw)

        place_fn = getattr(char_obj, "place", None)
        if callable(place_fn):
            try:
                place_fn(cx, base_y, scale=scale, flip=False)
            except TypeError:
                place_fn(cx, base_y, scale)

        # Compute exact world-space fingertip of the launching right arm (last sd==1 arm)
        finger_world = (cx + 145.0 * scale, base_y - 12.0 * scale)
        arms_list = getattr(char_obj, "arms", None) or []
        right_arms = [a for a in arms_list if getattr(a, "sd", 0) == 1]
        if right_arms:
            la = right_arms[-1]
            sw_val = getattr(char_obj, "sw", 148)
            sw_arg = sw_val - 8 if sw_val != 148 else 140
            _S, E, W = la.joints(sw_arg)
            dx, dy = W[0] - E[0], W[1] - E[1]
            length = math.hypot(dx, dy) or 1.0
            # Index fingertip sits ~108 local units beyond wrist along forearm axis
            tip_x = W[0] + (dx / length) * 108.0
            tip_y = W[1] + (dy / length) * 108.0
            # Apply torso tilt around local pivot (540, 1230) if present
            tlt = float(getattr(char_obj, "tilt", 0.0) or 0.0)
            if abs(tlt) > 1e-4:
                rad = math.radians(tlt)
                px_l, py_l = 540.0, 1230.0
                rx = tip_x - px_l
                ry = tip_y - py_l
                tip_x = px_l + rx * math.cos(rad) - ry * math.sin(rad)
                tip_y = py_l + rx * math.sin(rad) + ry * math.cos(rad)
            px = float(getattr(char_obj, "px", cx))
            py = float(getattr(char_obj, "py", base_y))
            ps = float(getattr(char_obj, "ps", scale))
            finger_world = (
                px + (tip_x - 540.0) * ps,
                py + (tip_y - 745.0) * ps,
            )

        svg_fn = getattr(char_obj, "svg", None)
        raw_svg = str(svg_fn()) if callable(svg_fn) else str(char_obj)
        raw_svg = _strip_crayon_filter_defs(raw_svg)
        return f'<g id="{uid}_char">\n{raw_svg}\n</g>', finger_world
    except Exception:
        r_body = 58.0 * scale * 2.2
        fx = cx + r_body * 0.95
        fy = base_y - r_body * 0.35
        fb = (
            f'<g id="{uid}_char_fb" opacity="0.88">'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(base_y + r_body * 1.15)}" '
            f'rx="{_fmt(r_body * 0.72)}" ry="{_fmt(r_body * 0.95)}" '
            f'fill="{SAFFRON}" stroke="{WARM_INK}" stroke-width="3.2"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(base_y)}" r="{_fmt(r_body * 0.42)}" '
            f'fill="{BRIGHT_GOLD}" stroke="{WARM_INK}" stroke-width="3.2"/>'
            f'</g>'
        )
        return fb, (fx, fy)


# ---------------------------------------------------------------------------
# 5. BACKDROP, ANIME SPEED NEEDLES, SLIPSTREAM & MANTRA GLYPH RINGS
# ---------------------------------------------------------------------------


def _backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    focus_x: float,
    focus_y: float,
    intensity: float,
    accent: str,
) -> str:
    sc = min(w / 1280.0, h / 720.0)
    bg_safe = _safe_bg(bg, PARCHMENT_BG)
    gid_bg = f"{uid}_bg_rad"
    gid_grd = f"{uid}_grd_lin"
    gid_vig = f"{uid}_vig_rad"
    gy = h * 0.78

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{gid_bg}" cx="{(focus_x / w) * 100:.1f}%" '
        f'cy="{(focus_y / h) * 100:.1f}%" r="74%">'
        f'<stop offset="0%" stop-color="{WARM_IVORY}" stop-opacity="1.0"/>'
        f'<stop offset="48%" stop-color="{bg_safe if bg_safe != "none" else PARCHMENT_BG}" stop-opacity="1.0"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}" stop-opacity="1.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_grd}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.56"/>'
        f'<stop offset="50%" stop-color="{CLAY_MID}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{CLAY_DARK}" stop-opacity="0.84"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_vig}" cx="50%" cy="50%" r="64%">'
        f'<stop offset="56%" stop-color="{PARCHMENT_BG}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{TERRACOTTA}" stop-opacity="{0.14 + 0.14 * intensity:.3f}"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    if bg_safe != "none":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_bg})"/>')

    # Soft storybook sunburst rays radiating behind the action
    rays: List[str] = []
    n_rays = 20
    max_r = math.hypot(w, h) * 0.90
    for i in range(n_rays):
        a0 = (2.0 * math.pi * i) / n_rays + 0.06 * _hash01(i, 31)
        span = (0.036 + 0.030 * _hash01(i, 43)) * (0.72 + 0.50 * intensity)
        x1 = focus_x + math.cos(a0 - span) * max_r
        y1 = focus_y + math.sin(a0 - span) * max_r
        x2 = focus_x + math.cos(a0 + span) * max_r
        y2 = focus_y + math.sin(a0 + span) * max_r
        col = BRIGHT_GOLD if (i % 2 == 0) else accent
        op = (0.07 + 0.12 * intensity) * (0.7 + 0.4 * _hash01(i, 59))
        rays.append(
            f'<polygon points="{_fmt(focus_x)},{_fmt(focus_y)} {_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)}" '
            f'fill="{col}" opacity="{op:.3f}"/>'
        )
    parts.append(f'<g id="{uid}_rays">{"".join(rays)}</g>')

    # Ground horizon plane
    parts.append(
        f'<g id="{uid}_ground">'
        f'<path d="M0 {_fmt(gy)} Q{_fmt(w * 0.5)} {_fmt(gy - 12.0 * sc)} {w} {_fmt(gy)} '
        f'L{w} {h} L0 {h} Z" fill="url(#{gid_grd})"/>'
        f'<path d="M0 {_fmt(gy)} Q{_fmt(w * 0.5)} {_fmt(gy - 12.0 * sc)} {w} {_fmt(gy)}" '
        f'fill="none" stroke="{TERRACOTTA}" stroke-width="{_fmt(2.0 * sc)}" opacity="0.42"/>'
        f'</g>'
    )
    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_vig})" pointer-events="none"/>')
    return "\n".join(parts)


def _mantra_glyph_ring_svg(
    cx: float,
    cy: float,
    radius: float,
    rot_deg: float,
    pal: Dict[str, Any],
    sc: float,
    opacity: float,
    uid: str,
) -> str:
    """Rotating Sanskrit-inspired calligraphic mantra glyph ring (pure vector strokes)."""
    if opacity <= 0.02 or radius < 10.0:
        return ""
    glyphs: List[str] = []
    n_glyphs = 12
    g_h = max(6.0, radius * 0.19)
    stroke_w = max(1.3, 2.2 * sc * (radius / 75.0))
    stroke_w = _clamp(stroke_w, 1.2, 3.6 * sc)

    for i in range(n_glyphs):
        ang_deg = (360.0 * i) / n_glyphs
        kind = i % 4
        # Each glyph has a Devanagari-inspired top shirorekha bar + rhythmic curved strokes
        if kind == 0:
            gd = (
                f'M{_fmt(-g_h * 0.55)} {_fmt(-g_h * 0.45)} L{_fmt(g_h * 0.55)} {_fmt(-g_h * 0.45)} '
                f'M{_fmt(-g_h * 0.25)} {_fmt(-g_h * 0.45)} Q{_fmt(-g_h * 0.45)} 0 {_fmt(-g_h * 0.05)} {_fmt(g_h * 0.12)} '
                f'Q{_fmt(-g_h * 0.42)} {_fmt(g_h * 0.35)} {_fmt(g_h * 0.18)} {_fmt(g_h * 0.45)} '
                f'M{_fmt(g_h * 0.28)} {_fmt(-g_h * 0.42)} L{_fmt(g_h * 0.28)} {_fmt(g_h * 0.42)}'
            )
        elif kind == 1:
            gd = (
                f'M{_fmt(-g_h * 0.52)} {_fmt(-g_h * 0.45)} L{_fmt(g_h * 0.52)} {_fmt(-g_h * 0.45)} '
                f'M0 {_fmt(-g_h * 0.45)} L0 {_fmt(g_h * 0.44)} '
                f'M{_fmt(-g_h * 0.35)} {_fmt(-g_h * 0.08)} Q0 {_fmt(-g_h * 0.32)} {_fmt(g_h * 0.35)} {_fmt(-g_h * 0.05)} '
                f'Q{_fmt(g_h * 0.15)} {_fmt(g_h * 0.30)} {_fmt(-g_h * 0.26)} {_fmt(g_h * 0.36)}'
            )
        elif kind == 2:
            gd = (
                f'M{_fmt(-g_h * 0.50)} {_fmt(-g_h * 0.45)} L{_fmt(g_h * 0.50)} {_fmt(-g_h * 0.45)} '
                f'M{_fmt(-g_h * 0.30)} {_fmt(-g_h * 0.42)} Q{_fmt(g_h * 0.15)} {_fmt(-g_h * 0.05)} {_fmt(-g_h * 0.28)} {_fmt(g_h * 0.32)} '
                f'L{_fmt(g_h * 0.34)} {_fmt(g_h * 0.32)} '
                f'M{_fmt(g_h * 0.18)} {_fmt(-g_h * 0.42)} L{_fmt(g_h * 0.18)} {_fmt(g_h * 0.44)}'
            )
        else:
            gd = (
                f'M{_fmt(-g_h * 0.48)} {_fmt(-g_h * 0.45)} L{_fmt(g_h * 0.48)} {_fmt(-g_h * 0.45)} '
                f'M{_fmt(-g_h * 0.32)} {_fmt(-g_h * 0.10)} C{_fmt(-g_h * 0.32)} {_fmt(g_h * 0.40)} '
                f'{_fmt(g_h * 0.32)} {_fmt(g_h * 0.40)} {_fmt(g_h * 0.32)} {_fmt(-g_h * 0.10)} '
                f'M0 {_fmt(-g_h * 0.65)} Q{_fmt(g_h * 0.18)} {_fmt(-g_h * 0.78)} {_fmt(g_h * 0.36)} {_fmt(-g_h * 0.58)}'
            )
        glyphs.append(
            f'<g transform="rotate({_fmt(ang_deg)}) translate(0,{_fmt(-radius)})">'
            f'<path d="{gd}" fill="none" stroke="{pal["outer"]}" stroke-width="{_fmt(stroke_w * 1.45)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
            f'<path d="{gd}" fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(stroke_w * 0.90)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'</g>'
        )

    return (
        f'<g id="{uid}_mantra" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(rot_deg)})" '
        f'opacity="{opacity:.3f}">'
        f'<circle cx="0" cy="0" r="{_fmt(radius * 1.16)}" fill="none" stroke="{pal["bright"]}" '
        f'stroke-width="{_fmt(1.8 * sc)}" stroke-dasharray="{_fmt(10.0 * sc)} {_fmt(6.0 * sc)}" opacity="0.80"/>'
        f'<circle cx="0" cy="0" r="{_fmt(radius * 0.84)}" fill="none" stroke="{pal["antique"]}" '
        f'stroke-width="{_fmt(1.4 * sc)}" opacity="0.72"/>'
        f'{"".join(glyphs)}'
        f'</g>'
    )


def _radial_speed_needles_svg(
    w: int,
    h: int,
    fx: float,
    fy: float,
    intensity: float,
    phase: float,
    pal: Dict[str, Any],
    sc: float,
    uid: str,
) -> str:
    """Framing radial anime speed needles that make the viewer feel the camera-rush."""
    if intensity <= 0.04:
        return ""
    needles: List[str] = []
    n_lines = 52
    cx_n = _lerp(w * 0.50, fx, 0.32)
    cy_n = _lerp(h * 0.50, fy, 0.32)
    rx_max = w * 0.66
    ry_max = h * 0.68
    for i in range(n_lines):
        ang = (2.0 * math.pi * i) / n_lines + 0.040 * math.sin(phase * 14.0 + i * 1.7)
        frac_in = (0.62 + 0.18 * _hash01(i, 71)) * _lerp(1.12, 0.86, intensity)
        half_ang = (0.0055 + 0.0095 * _hash01(i, 83)) * (0.70 + 0.65 * intensity)
        x0 = cx_n + math.cos(ang) * rx_max * frac_in
        y0 = cy_n + math.sin(ang) * ry_max * frac_in
        x1 = cx_n + math.cos(ang - half_ang) * rx_max * 1.35
        y1 = cy_n + math.sin(ang - half_ang) * ry_max * 1.35
        x2 = cx_n + math.cos(ang + half_ang) * rx_max * 1.35
        y2 = cy_n + math.sin(ang + half_ang) * ry_max * 1.35
        col = pal["ink"] if (i % 5 == 0) else (pal["outer"] if (i % 3 == 0) else pal["antique"])
        op = (0.26 + 0.38 * _hash01(i, 97)) * intensity
        needles.append(
            f'<polygon points="{_fmt(x0)},{_fmt(y0)} {_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)}" '
            f'fill="{col}" opacity="{op:.3f}"/>'
        )
    return f'<g id="{uid}_speed_needles" pointer-events="none">{"".join(needles)}</g>'


def _perspective_slipstream_svg(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    end_r: float,
    spin_deg: float,
    intensity: float,
    pal: Dict[str, Any],
    sc: float,
    uid: str,
) -> str:
    """Perspective spiral slipstream ribbons cone-expanding from caster hand to giant chakra."""
    if intensity <= 0.05:
        return ""
    ribbons: List[str] = []
    n_strands = 5
    for s in range(n_strands):
        pts: List[Tuple[float, float]] = []
        ws: List[float] = []
        base_a = math.radians(spin_deg * 0.45 + s * (360.0 / n_strands))
        for k in range(18):
            u = k / 17.0
            cx = _lerp(start_x, end_x, u)
            cy = _lerp(start_y, end_y, u)
            rad = _lerp(18.0 * sc, end_r * 1.24, u ** 1.25)
            ang = base_a + u * 2.65
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad * 0.86))
            ws.append(_lerp(2.2 * sc, 16.0 * sc, u) * math.sin(u * math.pi) * intensity)
        col = pal["core"] if s % 3 == 0 else (pal["bright"] if s % 2 == 0 else pal["outer"])
        ribbons.append(
            f'<path d="{_tapered_ribbon_path(pts, ws)}" fill="{col}" '
            f'opacity="{(0.32 + 0.36 * (s % 2)) * intensity:.3f}"/>'
        )
    return f'<g id="{uid}_slipstream" filter="url(#crayon)">{"".join(ribbons)}</g>'


# ---------------------------------------------------------------------------
# 6. SAKUGA 3-LAYER WARM-CRAYON CHAKRA RENDERER (SUDARSHANA / KALA / VAJRA)
# ---------------------------------------------------------------------------


def _draw_sakuga_chakra(
    cx: float,
    cy: float,
    outer_r: float,
    spin_deg: float,
    squash_x: float,
    squash_y: float,
    tilt_deg: float,
    pal: Dict[str, Any],
    sc: float,
    uid: str,
    smear_strength: float = 0.85,
    glow_strength: float = 0.90,
    opacity: float = 1.0,
) -> str:
    """Render a multi-layered broadcast-sakuga Chakra with 3-layer luminosity:
    Layer 1: Blazing warm-ivory hub & lotus starburst
    Layer 2: Bright-gold / saffron filigree spokes & inner serrated lotus wheel
    Layer 3: Vermilion-crimson fiery outer serrated blades, smear crescents & sparks
    """
    if outer_r < 4.0 or opacity <= 0.02:
        return ""

    gid_aura = f"{uid}_aura"
    gid_rim = f"{uid}_rim"
    gid_hub = f"{uid}_hub"
    gid_ring = f"{uid}_ring"

    teeth = int(pal["teeth"])
    inner_teeth = int(pal["inner_teeth"])
    style = pal["style"]

    # Curved razor-swept serrated lotus-blade outer teeth (24-32 blades)
    outer_d_parts: List[str] = []
    step = (2.0 * math.pi) / teeth
    r_base = outer_r * 0.77
    r_tip = outer_r * 1.09
    for i in range(teeth):
        a0 = i * step
        a_ctrl = a0 + step * 0.36
        a_tip = a0 + step * 0.74
        a_val = a0 + step * 0.96
        x0, y0 = math.cos(a0) * r_base, math.sin(a0) * r_base
        xc, yc = math.cos(a_ctrl) * (outer_r * 1.01), math.sin(a_ctrl) * (outer_r * 1.01)
        xt, yt = math.cos(a_tip) * r_tip, math.sin(a_tip) * r_tip
        xv, yv = math.cos(a_val) * (r_base * 0.95), math.sin(a_val) * (r_base * 0.95)
        if i == 0:
            outer_d_parts.append(f"M{_fmt(x0)} {_fmt(y0)}")
        else:
            outer_d_parts.append(f"L{_fmt(x0)} {_fmt(y0)}")
        outer_d_parts.append(f"Q{_fmt(xc)} {_fmt(yc)} {_fmt(xt)} {_fmt(yt)} L{_fmt(xv)} {_fmt(yv)}")
    outer_d = " ".join(outer_d_parts) + " Z"

    # Counter-swept inner fiery lotus teeth
    inner_pts: List[Tuple[float, float]] = []
    istep = (2.0 * math.pi) / inner_teeth
    for i in range(inner_teeth):
        a0 = i * istep + 0.12
        a_tip = a0 + istep * 0.56
        inner_pts.append((math.cos(a0) * outer_r * 0.54, math.sin(a0) * outer_r * 0.54))
        inner_pts.append((math.cos(a_tip) * outer_r * 0.78, math.sin(a_tip) * outer_r * 0.78))
    inner_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in inner_pts) + " Z"

    # Ornate spokes + 8-petal glowing lotus hub
    spokes: List[str] = []
    petals: List[str] = []
    n_spokes = 12 if style == "cosmic_time" else 8
    for i in range(n_spokes):
        ang_deg = (360.0 * i) / n_spokes
        ang = math.radians(ang_deg)
        x2 = math.cos(ang) * outer_r * 0.74
        y2 = math.sin(ang) * outer_r * 0.74
        spokes.append(
            f'<line x1="0" y1="0" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{pal["ink"]}" stroke-width="{_fmt(max(1.5, outer_r * 0.022))}"/>'
            f'<line x1="0" y1="0" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{pal["bright"]}" stroke-width="{_fmt(max(0.9, outer_r * 0.011))}"/>'
        )

    for i in range(8):
        ang_deg = i * 45.0
        pr = outer_r * 0.36
        pw = outer_r * 0.145
        pcol = pal["core"] if (i % 2 == 0) else pal["bright"]
        petals.append(
            f'<path d="M0 0 Q{_fmt(pr * 0.52)} {_fmt(-pw)} {_fmt(pr)} 0 '
            f'Q{_fmt(pr * 0.52)} {_fmt(pw)} 0 0 Z" '
            f'transform="rotate({_fmt(ang_deg)})" '
            f'fill="{pcol}" stroke="{pal["outer"]}" '
            f'stroke-width="{_fmt(max(1.0, outer_r * 0.011))}"/>'
        )

    # Curved fiery motion-smear rings around perimeter (sakuga spin feel)
    smear_parts: List[str] = []
    if smear_strength > 0.05:
        for arm in range(6):
            base_a = math.radians(spin_deg * 0.55 + arm * 60.0)
            s_pts: List[Tuple[float, float]] = []
            s_w: List[float] = []
            for k in range(16):
                u = k / 15.0
                rad = outer_r * _lerp(0.98, 1.38, u)
                ang = base_a - u * 1.55
                s_pts.append((math.cos(ang) * rad, math.sin(ang) * rad))
                s_w.append(outer_r * 0.068 * (1.0 - u) * smear_strength)
            scol = pal["deep"] if arm % 3 == 0 else (pal["outer"] if arm % 2 == 0 else pal["bright"])
            smear_parts.append(
                f'<path d="{_tapered_ribbon_path(s_pts, s_w)}" fill="{scol}" '
                f'opacity="{(0.55 + 0.32 * (arm % 2)) * smear_strength:.3f}"/>'
            )

    # Weapon-family signature overlays
    style_extra: List[str] = []
    if style == "cosmic_time":
        # Kala Chakra: concentric astrolabe / chronometer time-tick ring
        ticks: List[str] = []
        for i in range(24):
            a = (2.0 * math.pi * i) / 24.0
            r0 = outer_r * (0.83 if i % 2 == 0 else 0.87)
            r1 = outer_r * 0.96
            ticks.append(
                f'<line x1="{_fmt(math.cos(a) * r0)}" y1="{_fmt(math.sin(a) * r0)}" '
                f'x2="{_fmt(math.cos(a) * r1)}" y2="{_fmt(math.sin(a) * r1)}" '
                f'stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.2, outer_r * 0.014))}"/>'
            )
        style_extra.append(
            f'<g transform="rotate({_fmt(-spin_deg * 0.4)})">'
            f'<circle cx="0" cy="0" r="{_fmt(outer_r * 0.90)}" fill="none" stroke="{pal["bright"]}" '
            f'stroke-width="{_fmt(max(1.4, outer_r * 0.016))}" stroke-dasharray="{_fmt(outer_r * 0.18)} {_fmt(outer_r * 0.08)}"/>'
            f'{"".join(ticks)}</g>'
        )
    elif style == "thunder":
        # Vajra Chakra: crackling warm-ivory/gold thunder arcs jumping around the serrated rim
        arcs: List[str] = []
        for b in range(6):
            a_start = math.radians(spin_deg * 0.8 + b * 60.0)
            arc_pts: List[Tuple[float, float]] = []
            for k in range(8):
                u = k / 7.0
                ang = a_start + u * 0.85
                jitter = (1.06 + 0.22 * math.sin(k * 2.9 + b * 1.7 + spin_deg * 0.05))
                rad = outer_r * jitter
                arc_pts.append((math.cos(ang) * rad, math.sin(ang) * rad))
            ad = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in arc_pts)
            arcs.append(
                f'<path d="{ad}" fill="none" stroke="{pal["mid"]}" '
                f'stroke-width="{_fmt(max(2.2, outer_r * 0.032))}" stroke-linecap="round" stroke-linejoin="round" opacity="0.80"/>'
                f'<path d="{ad}" fill="none" stroke="{pal["core"]}" '
                f'stroke-width="{_fmt(max(1.1, outer_r * 0.014))}" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        style_extra.append(f'<g id="{uid}_thunder_arcs">{"".join(arcs)}</g>')

    sw_main = _clamp(outer_r * 0.016, 1.3, 3.6 * sc)

    return (
        f'<g id="{uid}_grp" opacity="{opacity:.3f}">'
        f'<defs>'
        f'<radialGradient id="{gid_aura}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.96"/>'
        f'<stop offset="36%" stop-color="{pal["bright"]}" stop-opacity="0.78"/>'
        f'<stop offset="70%" stop-color="{pal["outer"]}" stop-opacity="0.44"/>'
        f'<stop offset="100%" stop-color="{pal["deep"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_rim}" cx="46%" cy="42%" r="58%">'
        f'<stop offset="0%" stop-color="{pal["core"]}"/>'
        f'<stop offset="35%" stop-color="{pal["bright"]}"/>'
        f'<stop offset="72%" stop-color="{pal["mid"]}"/>'
        f'<stop offset="100%" stop-color="{pal["outer"]}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_ring}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["mid"]}"/>'
        f'<stop offset="68%" stop-color="{pal["outer"]}"/>'
        f'<stop offset="100%" stop-color="{pal["deep"]}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_hub}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}"/>'
        f'<stop offset="52%" stop-color="{pal["bright"]}"/>'
        f'<stop offset="100%" stop-color="{pal["mid"]}"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(tilt_deg)}) scale({squash_x:.3f},{squash_y:.3f})">'
        # Layer 3a: Outer fiery luminosity halo
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 1.56)}" fill="url(#{gid_aura})" '
        f'opacity="{0.76 * glow_strength:.3f}"/>'
        # Layer 3b: Swept fiery motion-smear vortex ribbons
        f'<g filter="url(#crayon)">{"".join(smear_parts)}</g>'
        # Counter-rotating fiery speed-blur rings
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 1.15)}" fill="none" stroke="{pal["deep"]}" '
        f'stroke-width="{_fmt(outer_r * 0.055 * smear_strength)}" '
        f'stroke-dasharray="{_fmt(outer_r * 0.92)} {_fmt(outer_r * 0.30)}" '
        f'transform="rotate({_fmt(-spin_deg * 0.55)})" opacity="{0.65 * smear_strength:.3f}"/>'
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 1.05)}" fill="none" stroke="{pal["bright"]}" '
        f'stroke-width="{_fmt(outer_r * 0.036 * smear_strength)}" '
        f'stroke-dasharray="{_fmt(outer_r * 1.15)} {_fmt(outer_r * 0.36)}" '
        f'transform="rotate({_fmt(spin_deg * 0.85)})" opacity="{0.88 * smear_strength:.3f}"/>'
        # Layer 2 & 1: Main rotating serrated chakra body
        f'<g transform="rotate({_fmt(spin_deg)})">'
        f'<path d="{outer_d}" fill="url(#{gid_rim})" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(sw_main)}" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 0.77)}" fill="url(#{gid_ring})" '
        f'stroke="{pal["ink"]}" stroke-width="{_fmt(sw_main * 0.85)}"/>'
        f'<path d="{inner_d}" fill="{pal["mid"]}" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(sw_main * 0.72)}" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 0.56)}" fill="{pal["core"]}" '
        f'stroke="{pal["antique"]}" stroke-width="{_fmt(sw_main * 0.80)}" opacity="0.34"/>'
        f'{"".join(spokes)}'
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 0.39)}" fill="url(#{gid_hub})" '
        f'stroke="{pal["ink"]}" stroke-width="{_fmt(sw_main * 0.82)}"/>'
        f'{"".join(petals)}'
        # Layer 1: Blazing warm-ivory central lotus core
        f'<circle cx="0" cy="0" r="{_fmt(outer_r * 0.16)}" fill="{pal["core"]}" '
        f'stroke="{pal["mid"]}" stroke-width="{_fmt(sw_main * 0.75)}"/>'
        f'</g>'
        f'{"".join(style_extra)}'
        f'</g>'
        f'</g>'
    )


def _crayon_grain_layer(w: int, h: int, phase: float, uid: str) -> str:
    try:
        import anime_fx_crayon_grain as _grain

        return _grain.crayon_paper_grain_overlay(
            w=w,
            h=h,
            t=_clamp01(phase),
            intensity=0.14,
            tone="parchment",
            seed=38,
            uid=f"{uid}_grn",
        )
    except Exception:
        specks: List[str] = []
        for i in range(32):
            sx = _hash01(i, 91) * w
            sy = _hash01(i, 97) * h
            sr = 1.1 + _hash01(i, 101) * 2.0
            specks.append(
                f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" '
                f'fill="{PARCHMENT_EDGE}" opacity="0.16"/>'
            )
        return f'<g id="{uid}_grn_fb" pointer-events="none">{"".join(specks)}</g>'


def _wrap_svg(
    w: int,
    h: int,
    layers: List[str],
    effect_name: str,
    canon: str,
    weapon: str,
    phase: float,
) -> str:
    body = "\n".join(layer for layer in layers if layer)
    body = _strip_crayon_filter_defs(body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'data-effect="{_xml_escape(effect_name)}" '
        f'data-canon="{_xml_escape(canon)}" '
        f'data-weapon="{_xml_escape(weapon)}" '
        f'data-phase="{phase:.3f}" data-view="front">\n'
        f'<defs>{_CRAYON_FILTER_DEF}</defs>\n'
        f'{body}\n'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 7. EFFECT 1: FRONT CHAKRA SPIN-LAUNCH (FINGER-SYNC -> RUSH -> CATCH)
# ---------------------------------------------------------------------------


def front_chakra_spin_launch_frame(
    canon: str = "vishnu",
    weapon: str = "sudarshana_chakra",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    halo: bool = False,
    return_to_hand: bool = True,
    uid: Optional[str] = None,
) -> str:
    """Broadcast-sakuga Front-View Chakra Launch -> Foreshortened Camera-Rush -> Boomerang Catch.

    Phases:
      - 0.00-0.22: Finger-synced rev-up directly on caster's raised right index finger
                   with warm-gold lotus petals, rotating mantra glyphs, and spark rings.
      - 0.22-0.68: Caster's hand opens in follow-through (no duplicate chakra) as the
                   giant foreshortened serrated chakra tears straight toward the camera
                   with 3-layer luminosity, perspective slipstream, and radial speed needles.
      - 0.68-1.00: When `return_to_hand=True`, curves cleanly back along a fiery boomerang
                   arc and snaps onto the re-raised fingertip with a 4-point catch glint.
                   When `return_to_hand=False`, slices cleanly past the camera off-screen.
    """
    p = _clamp01(phase)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    tag = _clean_uid(uid, "cfxl")
    canon_key = str(canon).strip().lower() if canon is not None and str(canon).strip() else "vishnu"
    wep_key, pal = _resolve_weapon(weapon)

    # Character positioning & arm choreography across the 3 phases
    char_scale = sc * 0.38
    if p < 0.22:
        # Phase 1: Finger-Synced Launch rev-up
        u1 = _smoothstep(p / 0.22)
        char_x = _lerp(w * 0.38, w * 0.35, u1)
        char_y = h * 0.34
        launch_upper = _lerp(60.0, 64.0, u1)
        launch_fore = _lerp(168.0, 162.0, u1)
        torso_tilt = _lerp(-1.5, -3.0, u1)
        expr = "serene" if p < 0.14 else "determined"
    elif p < 0.68:
        # Phase 2: Foreshortened Camera-Rush (arm snaps open in follow-through!)
        u2 = _ease_out_cubic((p - 0.22) / 0.46)
        char_x = _lerp(w * 0.35, w * 0.29, u2)
        char_y = h * 0.34
        launch_upper = _lerp(64.0, 88.0, u2)
        launch_fore = _lerp(162.0, 118.0, u2)
        torso_tilt = _lerp(-3.0, 5.5, u2)
        expr = "fierce"
    else:
        # Phase 3: Boomerang Return & Catch (or follow-through hold if return_to_hand=False)
        u3 = _ease_in_out_cubic((p - 0.68) / 0.32)
        if return_to_hand:
            char_x = _lerp(w * 0.29, w * 0.37, u3)
            char_y = h * 0.34
            launch_upper = _lerp(88.0, 62.0, u3)
            launch_fore = _lerp(118.0, 166.0, u3)
            torso_tilt = _lerp(5.5, -1.0, u3)
            expr = "fierce" if u3 < 0.55 else "serene"
        else:
            char_x = _lerp(w * 0.29, w * 0.28, u3)
            char_y = h * 0.34
            launch_upper = _lerp(88.0, 82.0, u3)
            launch_fore = _lerp(118.0, 126.0, u3)
            torso_tilt = _lerp(5.5, 3.0, u3)
            expr = "fierce"

    char_svg, (fx_hand, fy_hand) = _build_hand_synced_character(
        canon_key,
        "vishnu",
        uid=f"{tag}_hero",
        cx=char_x,
        base_y=char_y,
        scale=char_scale,
        halo=halo,
        expression=expr,
        launch_upper=launch_upper,
        launch_fore=launch_fore,
        launch_hand="open",
        torso_tilt=torso_tilt,
    )

    # Chakra trajectory, foreshortening, and FX intensity per phase
    rush_peak = _bell(p, peak=0.56, width=0.22)
    spin_deg = p * 980.0
    mantra_op = 0.0
    slip_intensity = 0.0
    needle_intensity = 0.0
    catch_glint_u = 0.0
    return_arc_svg = ""
    chk_opacity = 1.0

    if p < 0.22:
        u1 = _smoothstep(p / 0.22)
        chk_x = fx_hand
        chk_y = fy_hand - 6.0 * sc
        outer_r = _lerp(38.0, 66.0, u1) * sc
        squash_x, squash_y = 1.0, _lerp(0.54, 0.72, u1)
        tilt_deg = _lerp(-14.0, -6.0, u1)
        mantra_op = 0.35 + 0.62 * u1
        smear_strength = _lerp(0.28, 0.65, u1)
        needle_intensity = 0.14 * u1
    elif p < 0.68:
        u2 = (p - 0.22) / 0.46
        u2_ease = _ease_out_cubic(u2)
        chk_x = _lerp(fx_hand, w * 0.60, u2_ease)
        chk_y = _lerp(fy_hand - 6.0 * sc, h * 0.49, u2_ease) - math.sin(u2 * math.pi) * 24.0 * sc
        outer_r = _lerp(66.0, 268.0, u2_ease ** 0.92) * sc
        squash_x = 1.0
        squash_y = _lerp(0.72, 0.95, u2_ease)
        tilt_deg = _lerp(-6.0, 8.0, u2_ease)
        mantra_op = max(0.0, 0.90 * (1.0 - u2 * 2.2))
        slip_intensity = math.sin(u2 * math.pi) * 0.92 + 0.18 * u2_ease
        needle_intensity = _clamp01(0.18 + 0.82 * math.sin(u2 * math.pi * 0.85))
        smear_strength = _lerp(0.65, 1.0, u2_ease)
    else:
        u3 = (p - 0.68) / 0.32
        if return_to_hand:
            # Boomerang curved return arc: sweeps wide upper-right then curves smoothly onto raised finger
            u3_curve = _ease_in_out_cubic(min(1.0, u3 / 0.82))
            p0 = (w * 0.60, h * 0.49)
            p1 = (w * 0.88, h * 0.16)
            p2 = (fx_hand, fy_hand - 6.0 * sc)
            inv = 1.0 - u3_curve
            chk_x = inv * inv * p0[0] + 2.0 * inv * u3_curve * p1[0] + u3_curve * u3_curve * p2[0]
            chk_y = inv * inv * p0[1] + 2.0 * inv * u3_curve * p1[1] + u3_curve * u3_curve * p2[1]
            outer_r = _lerp(268.0, 56.0, u3_curve ** 0.85) * sc
            squash_x = 1.0
            squash_y = _lerp(0.95, 0.62, u3_curve)
            tilt_deg = _lerp(8.0, -10.0, u3_curve)
            smear_strength = _lerp(0.92, 0.38, u3_curve)
            needle_intensity = max(0.0, 0.48 * (1.0 - u3_curve * 1.4))
            mantra_op = 0.72 * _smoothstep((u3 - 0.68) / 0.32)
            # Crisp 4-point golden catch glint as chakra snaps onto fingertip
            if u3 > 0.58:
                catch_glint_u = _bell((u3 - 0.58) / 0.42, peak=0.46, width=0.48)

            # Curved fiery boomerang return ribbon trail
            if u3 < 0.92:
                arc_pts: List[Tuple[float, float]] = []
                arc_ws: List[float] = []
                t_start = max(0.0, u3_curve - 0.58)
                for k in range(18):
                    tk = _lerp(t_start, u3_curve, k / 17.0)
                    ik = 1.0 - tk
                    ax = ik * ik * p0[0] + 2.0 * ik * tk * p1[0] + tk * tk * p2[0]
                    ay = ik * ik * p0[1] + 2.0 * ik * tk * p1[1] + tk * tk * p2[1]
                    arc_pts.append((ax, ay))
                    arc_ws.append(_lerp(4.0, 34.0, k / 17.0) * sc * (1.0 - 0.65 * u3_curve))
                fade_arc = _clamp01(1.0 - (u3 - 0.70) / 0.24)
                return_arc_svg = (
                    f'<g id="{tag}_ret_arc" filter="url(#crayon)" opacity="{0.82 * fade_arc:.3f}">'
                    f'<path d="{_tapered_ribbon_path(arc_pts, [w_i * 1.45 for w_i in arc_ws])}" fill="{pal["outer"]}" opacity="0.65"/>'
                    f'<path d="{_tapered_ribbon_path(arc_pts, arc_ws)}" fill="{pal["bright"]}" opacity="0.88"/>'
                    f'<path d="{_tapered_ribbon_path(arc_pts, [w_i * 0.42 for w_i in arc_ws])}" fill="{pal["core"]}"/>'
                    f'</g>'
                )
        else:
            # Clean off-screen camera slice-past
            u3_out = _ease_out_cubic(u3)
            chk_x = _lerp(w * 0.60, w * 1.28, u3_out)
            chk_y = _lerp(h * 0.49, h * 0.42, u3_out)
            outer_r = _lerp(268.0, 390.0, u3_out) * sc
            squash_x, squash_y = 1.0, _lerp(0.95, 1.0, u3_out)
            tilt_deg = _lerp(8.0, 18.0, u3_out)
            smear_strength = 1.0
            needle_intensity = _lerp(0.82, 0.20, u3_out)
            chk_opacity = _clamp01(1.0 - max(0.0, (u3 - 0.62) / 0.38))

    # Build foreground FX stack
    fx_parts: List[str] = []

    # Perspective spiral slipstream during camera-rush
    if slip_intensity > 0.05:
        fx_parts.append(
            _perspective_slipstream_svg(
                fx_hand, fy_hand, chk_x, chk_y, outer_r, spin_deg, slip_intensity, pal, sc, tag
            )
        )

    # Boomerang return ribbon behind chakra
    if return_arc_svg:
        fx_parts.append(return_arc_svg)

    # Rotating Sanskrit-inspired mantra glyph ring around finger during launch & catch
    if mantra_op > 0.03:
        fx_parts.append(
            _mantra_glyph_ring_svg(
                chk_x, chk_y, outer_r * 1.42, -spin_deg * 0.32, pal, sc, mantra_op, tag
            )
        )

    # Main 3-layer sakuga Chakra
    fx_parts.append(
        _draw_sakuga_chakra(
            chk_x,
            chk_y,
            outer_r,
            spin_deg,
            squash_x,
            squash_y,
            tilt_deg,
            pal,
            sc,
            uid=f"{tag}_main",
            smear_strength=smear_strength,
            glow_strength=0.88 + 0.12 * rush_peak,
            opacity=chk_opacity,
        )
    )

    # Swirling golden-vermilion ember sparks around the chakra
    sparks: List[str] = []
    n_sparks = 22
    for i in range(n_sparks):
        ang = (2.0 * math.pi * i) / n_sparks + math.radians(spin_deg * 0.38)
        dist = outer_r * (1.12 + 0.46 * _hash01(i, 409))
        sx = chk_x + math.cos(ang) * dist * squash_x
        sy = chk_y + math.sin(ang) * dist * squash_y
        tang_deg = math.degrees(ang) + 84.0
        col = pal["core"] if i % 4 == 0 else (pal["bright"] if i % 2 == 0 else pal["outer"])
        sparks.append(
            _ember_spark_svg(
                sx,
                sy,
                tang_deg,
                (12.0 + 22.0 * _hash01(i, 419)) * sc * _clamp(outer_r / (160.0 * sc), 0.45, 1.35),
                3.6 * sc,
                fill=col,
                opacity=0.88 * chk_opacity,
            )
        )
    fx_parts.append(f'<g id="{tag}_sparks">{"".join(sparks)}</g>')

    # Crisp 4-point golden catch glint + concentric catch ripple on fingertip
    if catch_glint_u > 0.04:
        fx_parts.append(
            f'<circle cx="{_fmt(chk_x)}" cy="{_fmt(chk_y)}" '
            f'r="{_fmt(outer_r * (1.25 + 0.75 * (1.0 - catch_glint_u)))}" '
            f'fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(3.2 * sc)}" '
            f'opacity="{0.78 * catch_glint_u:.3f}"/>'
        )
        fx_parts.append(
            _four_point_glint_svg(
                chk_x,
                chk_y,
                r_major=(68.0 * sc) * (0.65 + 0.55 * catch_glint_u),
                r_minor=(14.0 * sc) * (0.65 + 0.55 * catch_glint_u),
                rot_deg=12.0,
                core_col=pal["core"],
                glow_col=pal["bright"],
                ink_col=pal["outer"],
                opacity=0.96 * catch_glint_u,
            )
        )

    # Framing radial anime speed needles
    fx_parts.append(
        _radial_speed_needles_svg(
            w, h, chk_x, chk_y, needle_intensity, p, pal, sc, tag
        )
    )

    layers = [
        _backdrop_svg(
            w, h, bg, uid=tag, focus_x=chk_x, focus_y=chk_y, intensity=0.45 + 0.55 * rush_peak, accent=pal["accent"]
        ),
        char_svg,
        f'<g id="{tag}_fx">\n' + "\n".join(fx_parts) + "\n</g>",
        _crayon_grain_layer(w, h, p, tag),
    ]
    return _wrap_svg(w, h, layers, "front_chakra_spin_launch", canon_key, wep_key, p)


# ---------------------------------------------------------------------------
# 8. EFFECT 2: FRONT CHAKRA SLICING BARRAGE (DOUBLE-ARC FIGURE-8 PASS)
# ---------------------------------------------------------------------------


def front_chakra_slicing_barrage_frame(
    canon: str = "krishna",
    weapon: str = "sudarshana_chakra",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Dramatic double-arc diagonal figure-8 front slicing pass across the camera plane.

    Features blazing multi-layer spark ribbon trails, stepped crescent afterimages,
    perspective foreshortening across the foreground center, and diagonal speed needles.
    """
    p = _clamp01(phase)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    tag = _clean_uid(uid, "cfxb")
    canon_key = str(canon).strip().lower() if canon is not None and str(canon).strip() else "krishna"
    wep_key, pal = _resolve_weapon(weapon)

    # Parametric diagonal figure-8 (lemniscate) across the camera plane
    cx_fig = w * 0.53
    cy_fig = h * 0.51
    amp_x = w * 0.32
    amp_y = h * 0.20
    diag_rot = math.radians(-14.0)
    cos_r, sin_r = math.cos(diag_rot), math.sin(diag_rot)

    def _fig8_pt(ph: float) -> Tuple[float, float, float]:
        # theta sweeps a full infinity loop across phase 0..1
        th = ph * 2.0 * math.pi - math.pi * 0.15
        lx = amp_x * math.sin(th)
        ly = amp_y * math.sin(th) * math.cos(th) * 1.85
        wx = cx_fig + lx * cos_r - ly * sin_r
        wy = cy_fig + lx * sin_r + ly * cos_r
        # Depth factor: peaks when sweeping across foreground center (cos(th) near +-1)
        depth = 0.55 + 0.45 * abs(math.cos(th))
        return wx, wy, depth

    chk_x, chk_y, depth_now = _fig8_pt(p)

    # Caster stands centered-left with commanding conducting arm following the figure-8
    char_scale = sc * 0.37
    char_x = w * 0.44 - (chk_x - cx_fig) * 0.04
    char_y = h * 0.35
    arm_sweep = math.sin(p * 2.0 * math.pi)
    launch_upper = 74.0 + 18.0 * arm_sweep
    launch_fore = 136.0 - 22.0 * arm_sweep
    torso_tilt = 4.2 * arm_sweep

    char_svg, _hand_pt = _build_hand_synced_character(
        canon_key,
        "krishna",
        uid=f"{tag}_hero",
        cx=char_x,
        base_y=char_y,
        scale=char_scale,
        halo=halo,
        expression="fierce",
        launch_upper=launch_upper,
        launch_fore=launch_fore,
        launch_hand="open",
        torso_tilt=torso_tilt,
    )

    # Blazing double-arc figure-8 ribbon trail behind the current phase
    trail_pts: List[Tuple[float, float]] = []
    trail_ws: List[float] = []
    n_trail = 36
    trail_span = 0.46
    for k in range(n_trail):
        u = k / (n_trail - 1)
        tk = p - trail_span * (1.0 - u)
        tx, ty, td = _fig8_pt(tk)
        trail_pts.append((tx, ty))
        trail_ws.append((8.0 + 52.0 * (u ** 1.25)) * sc * (0.75 + 0.35 * td))

    # Faint ghost trace of the full double-arc so the figure-8 geometry reads immediately
    ghost_pts: List[Tuple[float, float]] = []
    ghost_ws: List[float] = []
    for k in range(48):
        tk = k / 47.0
        gx, gy, _gd = _fig8_pt(tk)
        ghost_pts.append((gx, gy))
        ghost_ws.append(10.0 * sc)

    fx_parts: List[str] = [
        f'<g id="{tag}_fig8_trails" filter="url(#crayon)">'
        f'<path d="{_tapered_ribbon_path(ghost_pts, ghost_ws)}" fill="{pal["mid"]}" opacity="0.18"/>'
        f'<path d="{_tapered_ribbon_path(trail_pts, [w_i * 1.42 for w_i in trail_ws])}" '
        f'fill="{pal["deep"]}" opacity="0.46"/>'
        f'<path d="{_tapered_ribbon_path(trail_pts, trail_ws)}" '
        f'fill="{pal["outer"]}" opacity="0.78"/>'
        f'<path d="{_tapered_ribbon_path(trail_pts, [w_i * 0.62 for w_i in trail_ws])}" '
        f'fill="{pal["bright"]}" opacity="0.90"/>'
        f'<path d="{_tapered_ribbon_path(trail_pts, [w_i * 0.26 for w_i in trail_ws])}" '
        f'fill="{pal["core"]}" opacity="0.96"/>'
        f'</g>'
    ]

    # 4 stepped crescent afterimages trailing along the figure-8 curve
    spin_deg = p * 1260.0
    after_offsets = [0.13, 0.09, 0.055, 0.028]
    for idx, off in enumerate(after_offsets):
        ax, ay, ad = _fig8_pt(p - off)
        ar = (105.0 + 68.0 * ad) * sc * (0.72 + 0.07 * idx)
        op = 0.22 + 0.14 * idx
        fx_parts.append(
            _draw_sakuga_chakra(
                ax,
                ay,
                ar,
                spin_deg - off * 900.0,
                squash_x=1.0,
                squash_y=0.64 + 0.24 * ad,
                tilt_deg=-16.0 + 14.0 * math.cos((p - off) * 2.0 * math.pi),
                pal=pal,
                sc=sc,
                uid=f"{tag}_aft_{idx}",
                smear_strength=0.45,
                glow_strength=0.48,
                opacity=op,
            )
        )

    # Primary razor-sharp foreground Chakra
    main_r = (102.0 + 72.0 * depth_now) * sc
    main_tilt = -16.0 + 18.0 * math.cos(p * 2.0 * math.pi)
    fx_parts.append(
        _draw_sakuga_chakra(
            chk_x,
            chk_y,
            main_r,
            spin_deg,
            squash_x=1.0,
            squash_y=0.66 + 0.26 * depth_now,
            tilt_deg=main_tilt,
            pal=pal,
            sc=sc,
            uid=f"{tag}_main",
            smear_strength=0.95,
            glow_strength=0.95,
            opacity=1.0,
        )
    )

    # Blazing cutting spark streaks bursting along the figure-8 tangent
    sparks: List[str] = []
    for i in range(28):
        u_s = _hash01(i, 503)
        tk = p - trail_span * 0.85 * u_s
        sx0, sy0, _sd = _fig8_pt(tk)
        sx1, sy1, _sd1 = _fig8_pt(tk + 0.01)
        tang = math.degrees(math.atan2(sy1 - sy0, sx1 - sx0))
        jitter_a = math.radians(tang + 90.0)
        off_d = (_hash01(i, 521) - 0.5) * 95.0 * sc
        sx = sx0 + math.cos(jitter_a) * off_d
        sy = sy0 + math.sin(jitter_a) * off_d
        col = pal["core"] if i % 4 == 0 else (pal["bright"] if i % 2 == 0 else pal["outer"])
        sparks.append(
            _ember_spark_svg(
                sx,
                sy,
                tang + (_hash01(i, 541) - 0.5) * 18.0,
                (18.0 + 30.0 * _hash01(i, 557)) * sc,
                4.0 * sc,
                fill=col,
                opacity=0.88 * (1.0 - 0.55 * u_s),
            )
        )
    fx_parts.append(f'<g id="{tag}_sparks">{"".join(sparks)}</g>')

    # Diagonal radial speed needles framing the barrage
    fx_parts.append(
        _radial_speed_needles_svg(
            w, h, cx_fig, cy_fig, 0.55 + 0.35 * depth_now, p, pal, sc, tag
        )
    )

    layers = [
        _backdrop_svg(
            w, h, bg, uid=tag, focus_x=chk_x, focus_y=chk_y, intensity=0.58 + 0.38 * depth_now, accent=pal["accent"]
        ),
        char_svg,
        f'<g id="{tag}_fx">\n' + "\n".join(fx_parts) + "\n</g>",
        _crayon_grain_layer(w, h, p, tag),
    ]
    return _wrap_svg(w, h, layers, "front_chakra_slicing_barrage", canon_key, wep_key, p)
