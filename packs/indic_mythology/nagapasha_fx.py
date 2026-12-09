#!/usr/bin/env python3
"""nagapasha_fx.py — Celestial Nagapasha Weapon & Astra FX System for Kit v37.0.0.

Cinema-grade 2D/2.5D celestial Nagapasha Astra animations & visual effects inspired by
Indrajit's *Nagapasha Astra* (Ramayana Yuddha Kanda) and Lord Varuna's sacred *Pasha*,
crafted in the warm grainy Shin-chan crayon / Indian folk-art aesthetic.

Public API:
  - `nagapasha_cast_and_bind_frame(caster="varuna", target="mahisha", phase=0.5,
        view="side", width=1280, height=720, bg="#f4ead6", halo=False, uid=None)`
      3-stage dramatic casting & binding sequence:
        * 0.00-0.32 : Serpent Invocation & Whirl (uncoiling in caster's hand +
                      rotating warm-gold mantra seal + sage-gold venom mist)
        * 0.32-0.65 : Living Serpent Lunge (sinuous coiled serpents streaking across
                      the frame with flared hoods, fangs, speed arcs & golden trails)
        * 0.65-1.00 : Nagapasha Bandhana (glowing emerald-gold serpent coils wrapped
                      tightly around target's torso & arms + flaring guardian cobra
                      heads + pulsing restraint runes)
  - `front_nagapasha_lunge_frame(caster="ravana", phase=0.5, width=1280, height=720,
        bg="#f4ead6", uid=None)`
      Dramatic front-view camera-facing Nagapasha lunge with giant foreshortened
      flared king-cobra hood, glowing forehead nagamani jewel, curved warm-ivory
      fangs, forked crimson tongue, and spiraling golden-emerald binding coils.
  - `render_nagapasha_catalog_sheet(width=1920, height=1080)`
      Multi-panel exhibition showcase sheet of all phases, views, front lunge & prop.
  - `NAGAPASHA_USAGE_NOTES`
      Structured editorial & directing guide (`when_to_use`, `avoid_when`,
      `narration_beats`, `recommended_views`, `recommended_sfx`).

Reusable FX Primitives (also wired into `weapon_sacred.py`):
  - `braided_nagapasha_coil_svg(...)`
  - `cobra_head_svg(...)`
  - `mantra_seal_svg(...)`
  - `venom_mist_svg(...)`
  - `restraint_runes_svg(...)`

Palette Policy:
  100% warm grainy crayon palette: warm ink (#2a1d14), warm forest-jade (#3b7858 /
  #28543d), sunlit sage (#629c76 / #9cc498), antique gold (#d49a38 / #f6d47a),
  vermilion (#c84228), warm ivory (#faf2dc), parchment (#f4ead6).
  Zero pure black, zero pure white, zero neon RGB, zero cold cyan.
"""

from __future__ import annotations

import colorsys
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

__version__ = "38.0.0"
KIT_VERSION = "38.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "NAGAPASHA_USAGE_NOTES",
    "braided_nagapasha_coil_svg",
    "cobra_head_svg",
    "mantra_seal_svg",
    "venom_mist_svg",
    "restraint_runes_svg",
    "nagapasha_cast_and_bind_frame",
    "front_nagapasha_lunge_frame",
    "render_nagapasha_catalog_sheet",
]

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON NAGAPASHA PALETTE (palette_audit --strict-fx SAFE)
# ---------------------------------------------------------------------------

INK_WARM = "#2a1d14"        # Primary warm woodcut/crayon ink
INK_INDIGO = "#2a1f45"      # Secondary deep indigo-plum ink
INK_EARTH = "#5c3d28"       # Earthy umber linework
SHADOW_PLUM = "#5d4466"     # Cool-warm cast shadow

JADE_DEEP = "#28543d"       # Deep shaded forest-jade scales
JADE_MID = "#3b7858"        # Primary warm emerald-jade scales
JADE_LIGHT = "#629c76"      # Sunlit sage-jade scale highlight
SAGE_MIST = "#9cc498"       # Soft sage venom mist & belly rim
OLIVE_MIST = "#7b9c6e"      # Warm earthy venom mist midtone

GOLD_DEEP = "#9c6b1c"       # Burnished deep antique gold
GOLD_ANTIQUE = "#d49a38"    # Primary braided antique gold
GOLD_SAFFRON = "#e8a838"    # Warm saffron-gold accent
GOLD_BRIGHT = "#f6d47a"     # Glowing nagamani jewel & bright gold
GOLD_HALO = "#fff4ca"       # Soft warm incandescent core

VERMILION = "#c84228"       # Forked crimson tongue & restraint runes
KUMKUM_DEEP = "#8e2a22"     # Deep inner cobra jaw & crimson shadow
EMBER_WARM = "#d95c26"      # Warm ember spark accent

IVORY = "#faf2dc"           # Warm ivory fangs & specular glints
PARCHMENT_BG = "#f4ead6"    # Primary warm storybook parchment
PARCHMENT_AGED = "#efe2c6"  # Aged parchment vignette
PARCHMENT_EDGE = "#d2b682"  # Warm vellum card border
SANDSTONE = "#c9b492"       # Warm temple sandstone ground
CLAY_MID = "#b89568"        # Battlefield clay midtone
CLAY_DARK = "#8a5a3a"       # Shaded earth ridge
TERRACOTTA = "#8e3c2c"      # Rich terracotta rim shadow

# Canonical embedded crayon filter (deduplicated once per outer <svg>)
_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="5.5" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" '
    'values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)

_CRAYON_FILTER_RE = re.compile(
    r'<filter\b[^>]*\bid\s*=\s*["\']crayon["\'][^>]*>.*?</filter>',
    re.DOTALL | re.IGNORECASE,
)
_EMPTY_DEFS_RE = re.compile(r'<defs>\s*</defs>', re.DOTALL | re.IGNORECASE)
_SVG_OPEN_RE = re.compile(r'^<svg\b[^>]*>\s*', re.DOTALL | re.IGNORECASE)
_SVG_CLOSE_RE = re.compile(r'\s*</svg>\s*$', re.DOTALL | re.IGNORECASE)

# ---------------------------------------------------------------------------
# 2. STRUCTURED DIRECTING & USAGE NOTES
# ---------------------------------------------------------------------------

NAGAPASHA_USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for iconic mythic restraint, divine binding, or high-stakes turning points: "
        "Indrajit unleashing the Nagapasha Astra to bind Rama and Lakshmana in the Yuddha Kanda, "
        "Lord Varuna casting his sacred serpent-noose to restrain cosmic lawbreakers, or "
        "Chamunda/Varahi/Maheshvari snaring asuras mid-battle. Ideal when a scene shifts from "
        "open melee to sudden, inescapable divine capture."
    ),
    "avoid_when": (
        "Avoid during peaceful court dialogues, serene devotional darshan, or quick slicing "
        "melee exchanges where a multi-beat invocation-lunge-binding arc would clutter the "
        "composition or distract from a decisive sword/arrow finisher."
    ),
    "narration_beats": [
        "Beat 1 — Invocation & Whirl (phase 0.00-0.32): Whispered mantra invocation; "
        "the Nagapasha uncoils in the caster's hand as the golden yantra seal rotates and "
        "sage-gold venom mist rises ('chanting the ancient Naga mantra, the noose awoke').",
        "Beat 2 — Living Serpent Lunge (phase 0.32-0.65): Explosive action verb on narration "
        "('unleashed', 'streaked like emerald lightning', 'hissed across the battlefield') "
        "timed to the sinuous flared-hood serpent strike across center frame.",
        "Beat 3 — Nagapasha Bandhana (phase 0.65-1.00): Dramatic pause and gravity beat "
        "('coiled tight around limbs and chest, unbreakable by mortal strength') as glowing "
        "emerald-gold coils cinch around the target with guardian cobra heads and pulsing runes.",
        "Front Lunge Cutaway (front_nagapasha_lunge_frame): Drop in as a 0.6-1.0s POV shock "
        "cut right between Beat 2 and Beat 3 to make the viewer feel the flared king-cobra "
        "hood and spiraling coils hurtling straight at them.",
    ],
    "recommended_views": {
        "side": "Best for clear left-to-right spatial storytelling of the full cast, serpent trajectory, and target binding.",
        "three_quarter": "Best for cinematic 2.5D depth during heroic confrontation shots where both caster expression and target struggle must read clearly.",
        "front": "Use via `front_nagapasha_lunge_frame` for maximum POV dread and dramatic YouTube Short hook frames (0.0-1.5s scroll-stopper).",
    },
    "recommended_sfx": [
        "Invocation (0.00-0.32): Low resonant temple-bell hum + whispered Sanskrit mantra layer + dry serpent scale rustle.",
        "Lunge (0.32-0.65): Sharp whip-crack release + layered king-cobra hiss + whistling wind-arc whoosh.",
        "Bandhana (0.65-1.00): Heavy taut rope-cinch creak + deep metallic chain-lock chime + pulsing golden rune shimmer.",
        "Front Lunge POV: Sub-bass swell + close-mic aggressive cobra strike hiss + bright nagamani crystal ring.",
    ],
}

# ---------------------------------------------------------------------------
# 3. SAFE MATH, SANITIZATION & GEOMETRY HELPERS
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "naga") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "naga") -> str:
    if uid is None:
        return _next_uid(prefix)
    raw = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not raw or not raw[0].isalpha():
        raw = f"{prefix}_{raw}" if raw else _next_uid(prefix)
    return raw


def _safe_float(val: Any, default: float = 0.5) -> float:
    if val is None or isinstance(val, bool):
        return default
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(f) or math.isinf(f):
        return default
    return f


def _clamp(v: float, lo: float, hi: float) -> float:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(lo)
    if not math.isfinite(fv):
        return float(lo)
    return float(lo) if fv < lo else (float(hi) if fv > hi else fv)


def _clamp01(v: float) -> float:
    return _clamp(v, 0.0, 1.0)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _ease_out(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_inout(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(n: int, seed: int = 13) -> float:
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.1f}"


def _norm_view(view: Optional[str]) -> str:
    if not view:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if vn in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if vn in ("front", "frontal", "front_view"):
        return "front"
    return "side"


def _safe_bg(bg: Any, default: str = PARCHMENT_BG) -> str:
    if not isinstance(bg, str) or not bg.strip():
        return default
    s = bg.strip()
    if s.lower() in ("none", "transparent"):
        return "none"
    c = s.lstrip("#")
    if len(c) == 3 and all(ch in "0123456789abcdefABCDEF" for ch in c):
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6 or not all(ch in "0123456789abcdefABCDEF" for ch in c):
        return default
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    h, sat, val = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if val < 0.14:
        return INK_WARM
    if sat < 0.08 and val > 0.94:
        return IVORY
    h_deg = h * 360.0
    if 175.0 <= h_deg <= 205.0 and sat > 0.55:
        sat = 0.34
        val = min(val, 0.72)
    if sat > 0.78 and val > 0.74:
        sat = 0.74
        val = min(val, 0.90)
    nr, ng, nb = colorsys.hsv_to_rgb(h, sat, val)
    return f"#{int(round(nr * 255)):02x}{int(round(ng * 255)):02x}{int(round(nb * 255)):02x}"


def _smooth_open_path(pts: List[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    parts = [f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        parts.append(f"Q{_fmt(pts[i][0])} {_fmt(pts[i][1])} {_fmt(mx)} {_fmt(my)}")
    parts.append(f"L{_fmt(pts[-1][0])} {_fmt(pts[-1][1])}")
    return " ".join(parts)


def _tapered_ribbon_path(
    pts: List[Tuple[float, float]],
    max_half_w: float = 16.0,
    taper_start: float = 0.12,
    taper_end: float = 0.18,
) -> str:
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        prof = (taper_start + (1.0 - taper_start) * (u ** 1.15)) * (
            1.0 - (1.0 - taper_end) * max(0.0, (u - 0.78) / 0.22) ** 1.4
        )
        hw = max(0.5, max_half_w * prof)
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
    poly = left_pts + list(reversed(right_pts))
    return "M" + " L".join(f"{_fmt(px)} {_fmt(py)}" for px, py in poly) + " Z"


def _star4_svg(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: Optional[float] = None,
    color: str = IVORY,
    op: float = 0.94,
    rot: float = 0.0,
) -> str:
    ri = r_inner if r_inner is not None else r_outer * 0.24
    pts = []
    for i in range(8):
        ang = math.radians(rot + i * 45.0)
        r = r_outer if (i % 2 == 0) else ri
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="{color}" opacity="{_clamp01(op):.3f}" stroke="none"/>'


def _strip_crayon_filter_defs(svg_text: str) -> str:
    cleaned = _CRAYON_FILTER_RE.sub("", svg_text)
    return _EMPTY_DEFS_RE.sub("", cleaned)


def _strip_outer_svg(svg_text: str) -> str:
    inner = _SVG_OPEN_RE.sub("", svg_text.strip())
    inner = _SVG_CLOSE_RE.sub("", inner)
    return _strip_crayon_filter_defs(inner)


# ---------------------------------------------------------------------------
# 4. REUSABLE CELESTIAL NAGAPASHA SVG PRIMITIVES (v38 REFINED)
# ---------------------------------------------------------------------------


def _belly_plates_svg(
    pts: List[Tuple[float, float]],
    width: float,
    opacity: float = 0.88,
    dark_tint: bool = False,
    step: int = 2,
) -> str:
    """Render patterned ventral serpent belly plates & golden scale ribs along a polyline."""
    if not pts or len(pts) < 3:
        return ""
    op = _clamp01(opacity)
    w = max(5.0, float(width))
    hw = w * 0.44
    plate_col = GOLD_ANTIQUE if dark_tint else GOLD_BRIGHT
    ridge_col = JADE_DEEP if dark_tint else INK_EARTH
    parts: List[str] = []
    n = len(pts)
    for i in range(1, n - 1, max(1, int(step))):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 1e-3:
            continue
        tx, ty = dx / ln, dy / ln
        nx, ny = -dy / ln, dx / ln
        cx, cy = pts[i]
        # Curved ventral scale rib bowed slightly along travel tangent
        p0x, p0y = cx - nx * hw, cy - ny * hw
        p1x, p1y = cx + nx * hw, cy + ny * hw
        ctrl_x, ctrl_y = cx + tx * (w * 0.24), cy + ty * (w * 0.24)
        parts.append(
            f'<path d="M{_fmt(p0x)} {_fmt(p0y)} Q{_fmt(ctrl_x)} {_fmt(ctrl_y)} {_fmt(p1x)} {_fmt(p1y)}" '
            f'fill="none" stroke="{ridge_col}" stroke-width="{_fmt(max(1.2, w * 0.14))}" '
            f'stroke-linecap="round" opacity="{0.62 * op:.3f}"/>'
        )
        # Alternating warm-gold belly band accent
        if (i // max(1, step)) % 2 == 0:
            p0x_g, p0y_g = cx - nx * (hw * 0.78), cy - ny * (hw * 0.78)
            p1x_g, p1y_g = cx + nx * (hw * 0.78), cy + ny * (hw * 0.78)
            cgx, cgy = cx + tx * (w * 0.16), cy + ty * (w * 0.16)
            parts.append(
                f'<path d="M{_fmt(p0x_g)} {_fmt(p0y_g)} Q{_fmt(cgx)} {_fmt(cgy)} {_fmt(p1x_g)} {_fmt(p1y_g)}" '
                f'fill="none" stroke="{plate_col}" stroke-width="{_fmt(max(1.4, w * 0.16))}" '
                f'stroke-linecap="round" opacity="{0.86 * op:.3f}"/>'
            )
    return "".join(parts)


def braided_nagapasha_coil_svg(
    path_d: str,
    width: float = 16.0,
    opacity: float = 1.0,
    glow: bool = True,
    dark_tint: bool = False,
    gold_braid: bool = True,
    pts: Optional[List[Tuple[float, float]]] = None,
    belly_plates: bool = True,
) -> str:
    """Render a luminous golden-banded emerald-jade braided celestial serpent coil
    with optional patterned ventral belly plates."""
    if not path_d:
        return ""
    op = _clamp01(opacity)
    w = max(4.0, float(width))
    c_body = JADE_DEEP if dark_tint else JADE_MID
    c_scale = JADE_MID if dark_tint else JADE_LIGHT
    c_gold = GOLD_DEEP if dark_tint else GOLD_ANTIQUE
    c_hi = GOLD_ANTIQUE if dark_tint else GOLD_BRIGHT
    parts: List[str] = []
    if glow:
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{GOLD_BRIGHT}" '
            f'stroke-width="{_fmt(w * 2.05)}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{0.22 * op:.3f}"/>'
        )
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{SAGE_MIST}" '
            f'stroke-width="{_fmt(w * 1.52)}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{0.18 * op:.3f}"/>'
        )
    # Crisp warm woodcut/crayon contour
    parts.append(
        f'<path d="{path_d}" fill="none" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(w + 5.6)}" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="{op:.3f}"/>'
    )
    # Base emerald-jade serpent body
    parts.append(
        f'<path d="{path_d}" fill="none" stroke="{c_body}" '
        f'stroke-width="{_fmt(w)}" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="{op:.3f}"/>'
    )
    # Deep forest-jade scale shadow texture
    parts.append(
        f'<path d="{path_d}" fill="none" stroke="{JADE_DEEP}" '
        f'stroke-width="{_fmt(w * 0.58)}" stroke-dasharray="{_fmt(w * 0.30)} {_fmt(w * 0.62)}" '
        f'stroke-linecap="round" opacity="{0.62 * op:.3f}"/>'
    )
    # Sunlit sage dorsal scale ridge
    parts.append(
        f'<path d="{path_d}" fill="none" stroke="{c_scale}" '
        f'stroke-width="{_fmt(w * 0.44)}" stroke-dasharray="{_fmt(w * 0.48)} {_fmt(w * 0.56)}" '
        f'stroke-linecap="round" opacity="{0.88 * op:.3f}"/>'
    )
    if gold_braid:
        # Golden-banded scale collars (transverse rings via short butt-capped dashes)
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{GOLD_DEEP}" '
            f'stroke-width="{_fmt(w * 0.94)}" stroke-dasharray="{_fmt(w * 0.22)} {_fmt(w * 1.18)}" '
            f'stroke-dashoffset="{_fmt(w * 0.30)}" stroke-linecap="butt" opacity="{0.82 * op:.3f}"/>'
        )
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{c_gold}" '
            f'stroke-width="{_fmt(w * 0.78)}" stroke-dasharray="{_fmt(w * 0.16)} {_fmt(w * 1.24)}" '
            f'stroke-dashoffset="{_fmt(w * 0.33)}" stroke-linecap="butt" opacity="{0.95 * op:.3f}"/>'
        )
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{c_hi}" '
            f'stroke-width="{_fmt(max(2.0, w * 0.24))}" stroke-dasharray="{_fmt(w * 0.36)} {_fmt(w * 1.04)}" '
            f'stroke-dashoffset="{_fmt(w * 0.26)}" stroke-linecap="round" opacity="{0.92 * op:.3f}"/>'
        )
    if belly_plates and pts and len(pts) >= 4:
        parts.append(_belly_plates_svg(pts, width=w, opacity=0.88 * op, dark_tint=dark_tint, step=2))
    return "".join(parts)


def cobra_head_svg(
    x: float,
    y: float,
    angle_deg: float = 0.0,
    scale: float = 1.0,
    facing: int = 1,
    uid: str = "ch",
    mouth_open: float = 0.85,
    tongue_flick: float = 0.8,
    glow_strength: float = 0.85,
    spectral_opacity: float = 1.0,
) -> str:
    """Flared hooded king-cobra head in side/angled profile with double-ringed royal hood
    spectacle markings (#f6d47a & #c84228), glowing forehead nagamani lotus-jewel halo,
    warm-ivory fangs, forked crimson tongue & gold-trimmed emerald-jade scales."""
    sc = max(0.2, float(scale))
    fd = 1 if facing >= 0 else -1
    mo = _clamp01(mouth_open)
    tf = _clamp01(tongue_flick)
    gs = _clamp01(glow_strength)
    sop = _clamp01(spectral_opacity)
    jaw_drop = 6.0 + 12.0 * mo
    t_ext = 15.0 + 19.0 * tf
    gid = f"{uid}_mani_g"

    inner = (
        f'<defs>'
        f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.94 * gs:.3f}"/>'
        f'<stop offset="38%" stop-color="{GOLD_BRIGHT}" stop-opacity="{0.70 * gs:.3f}"/>'
        f'<stop offset="72%" stop-color="{GOLD_ANTIQUE}" stop-opacity="{0.26 * gs:.3f}"/>'
        f'<stop offset="100%" stop-color="{GOLD_ANTIQUE}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        # Radiant nagamani lotus aura behind hood
        f'<circle cx="4" cy="-18" r="44" fill="url(#{gid})" stroke="none"/>'
        # Wide flared king-cobra hood (outer emerald-jade + warm ink contour)
        f'<path d="M-38 10 Q-46 -28 -18 -50 Q12 -60 34 -38 Q46 -18 30 8 Q10 24 -16 22 Z" '
        f'fill="{JADE_MID}" stroke="{INK_WARM}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Inner hood depth shadow & double gold-trimmed hood ridge
        f'<path d="M-27 7 Q-30 -24 -12 -38 Q8 -44 22 -28 Q31 -14 20 3 Q4 16 -16 14 Z" '
        f'fill="{JADE_DEEP}" stroke="{GOLD_ANTIQUE}" stroke-width="3.0"/>'
        f'<path d="M-34 4 Q-40 -26 -16 -44 Q12 -54 30 -34" '
        f'fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="M-30 0 Q-34 -24 -14 -40 Q10 -48 26 -30" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.8" opacity="0.86" stroke-linecap="round"/>'
        # Double-ringed royal hood spectacle markings (warm-gold #f6d47a & crimson #c84228) + bridge
        f'<path d="M-14 -20 Q-1 -14 12 -20" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M-13 -18 Q-1 -12 11 -18" fill="none" stroke="{VERMILION}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<circle cx="-15" cy="-24" r="6.2" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2"/>'
        f'<circle cx="-15" cy="-24" r="3.8" fill="none" stroke="{VERMILION}" stroke-width="1.8"/>'
        f'<circle cx="-15" cy="-24" r="1.6" fill="{GOLD_BRIGHT}" stroke="none"/>'
        f'<circle cx="11" cy="-24" r="6.2" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2"/>'
        f'<circle cx="11" cy="-24" r="3.8" fill="none" stroke="{VERMILION}" stroke-width="1.8"/>'
        f'<circle cx="11" cy="-24" r="1.6" fill="{GOLD_BRIGHT}" stroke="none"/>'
        # Patterned ventral hood belly ribs
        f'<path d="M-22 -6 Q-2 -14 16 -6 M-20 3 Q-2 -4 14 3 M-16 11 Q-2 5 11 11" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2" opacity="0.86" stroke-linecap="round"/>'
        # Upper snout & fierce angular brow crest
        f'<path d="M-12 -23 Q10 -36 34 -23 Q46 -15 54 -4 Q38 0 18 -2 Q0 -4 -12 -6 Z" '
        f'fill="{JADE_MID}" stroke="{INK_WARM}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-4 -21 Q16 -29 38 -17" fill="none" stroke="{JADE_LIGHT}" stroke-width="3.0" opacity="0.82"/>'
        # Open crimson inner mouth & hinged lower jaw
        f'<path d="M12 -3 L50 -4 L40 {_fmt(jaw_drop)} L10 {_fmt(jaw_drop * 0.6)} Z" '
        f'fill="{KUMKUM_DEEP}" stroke="{INK_WARM}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="M16 -1 L44 -2 L35 {_fmt(jaw_drop * 0.72)} L14 {_fmt(jaw_drop * 0.42)} Z" '
        f'fill="{VERMILION}" opacity="0.45" stroke="none"/>'
        f'<path d="M6 {_fmt(jaw_drop * 0.55)} Q24 {_fmt(jaw_drop + 6)} 44 {_fmt(jaw_drop - 1)} '
        f'Q26 {_fmt(jaw_drop + 13)} 4 {_fmt(jaw_drop + 3)} Z" '
        f'fill="{JADE_DEEP}" stroke="{INK_WARM}" stroke-width="3.6" stroke-linejoin="round"/>'
        # Warm-ivory curved venomous fangs (#faf2dc)
        f'<path d="M28 -3 L31 {_fmt(jaw_drop * 0.78)} L36 -2 Z M40 -3 L43 {_fmt(jaw_drop * 0.70)} L47 -3 Z" '
        f'fill="{IVORY}" stroke="{INK_WARM}" stroke-width="2.0" stroke-linejoin="round"/>'
        # Lower miniature fangs
        f'<path d="M24 {_fmt(jaw_drop * 0.85)} L27 {_fmt(jaw_drop * 0.52)} L30 {_fmt(jaw_drop * 0.88)} Z" '
        f'fill="{IVORY}" stroke="{INK_WARM}" stroke-width="1.5"/>'
        # Flicking forked crimson tongue (#c84228)
        f'<path d="M36 {_fmt(jaw_drop * 0.35)} Q{_fmt(45 + t_ext * 0.45)} {_fmt(jaw_drop * 0.25 - 4)} '
        f'{_fmt(47 + t_ext * 0.78)} {_fmt(jaw_drop * 0.15 - 2)} '
        f'M{_fmt(47 + t_ext * 0.72)} {_fmt(jaw_drop * 0.15 - 2)} L{_fmt(51 + t_ext)} {_fmt(jaw_drop * 0.15 - 10)} '
        f'M{_fmt(47 + t_ext * 0.72)} {_fmt(jaw_drop * 0.15 - 2)} L{_fmt(52 + t_ext)} {_fmt(jaw_drop * 0.15 + 7)}" '
        f'fill="none" stroke="{VERMILION}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
        # Fierce amber-gold eye with vertical slit pupil & brow ridge
        f'<ellipse cx="23" cy="-13" rx="6.8" ry="4.5" fill="{GOLD_BRIGHT}" stroke="{INK_WARM}" stroke-width="2.2"/>'
        f'<ellipse cx="24" cy="-13" rx="1.8" ry="3.9" fill="{INK_WARM}" stroke="none"/>'
        f'<circle cx="21.2" cy="-14.5" r="1.5" fill="{IVORY}" stroke="none"/>'
        f'<path d="M14 -18 Q23 -22 32 -16" fill="none" stroke="{INK_WARM}" stroke-width="2.6" stroke-linecap="round"/>'
        # Glowing forehead Nagamani lotus-jewel halo (#f6d47a)
        f'<circle cx="4" cy="-27" r="15" fill="{GOLD_BRIGHT}" opacity="{0.36 * gs:.3f}" stroke="none"/>'
        f'<path d="M4 -39 Q7 -33 4 -27 Q1 -33 4 -39 Z M14 -33 Q9 -29 4 -27 Q8 -31 14 -33 Z '
        f'M14 -21 Q8 -23 4 -27 Q9 -25 14 -21 Z M4 -15 Q1 -21 4 -27 Q7 -21 4 -15 Z '
        f'M-6 -21 Q-1 -25 4 -27 Q0 -23 -6 -21 Z M-6 -33 Q0 -31 4 -27 Q-1 -29 -6 -33 Z" '
        f'fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<circle cx="4" cy="-27" r="6.8" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="2.2"/>'
        f'<circle cx="4" cy="-27" r="4.4" fill="{GOLD_BRIGHT}" stroke="none"/>'
        f'<circle cx="2.5" cy="-28.5" r="1.7" fill="{IVORY}" stroke="none"/>'
        + _star4_svg(4, -27, 13.5 * (0.65 + 0.35 * gs), color=IVORY, op=0.94 * gs, rot=12.0)
    )
    return (
        f'<g transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(angle_deg)}) '
        f'scale({_fmt(sc * fd)},{_fmt(sc)})" opacity="{sop:.3f}">{inner}</g>'
    )


def mantra_seal_svg(
    cx: float,
    cy: float,
    radius: float,
    rot_deg: float = 0.0,
    opacity: float = 0.88,
) -> str:
    """Rotating double-ring Sanskrit-inspired golden mantra chakra with counter-rotating
    inner yantra, lotus petals, and stylized Devanagari-inspired mantra glyphs."""
    op = _clamp01(opacity)
    if op < 0.02 or radius < 4.0:
        return ""
    r = float(radius)
    inner_rot = -rot_deg * 1.45
    parts: List[str] = [f'<g transform="translate({_fmt(cx)},{_fmt(cy)})" opacity="{op:.3f}">']

    # Soft luminous warm-gold chakra backing glow
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r * 1.06)}" fill="{GOLD_BRIGHT}" opacity="0.16" stroke="none"/>'
    )

    # --- OUTER ROTATING RING (Sanskrit-inspired mantra band + 12 lotus petals) ---
    parts.append(f'<g transform="rotate({_fmt(rot_deg)})">')
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r)}" fill="none" stroke="{GOLD_DEEP}" stroke-width="4.4" opacity="0.88"/>'
        f'<circle cx="0" cy="0" r="{_fmt(r)}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.82)}" fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.76)}" fill="none" stroke="{VERMILION}" '
        f'stroke-width="2.0" stroke-dasharray="9 6" opacity="0.84"/>'
    )
    # 12 stylized Sanskrit-inspired calligraphic mantra glyphs around outer double-ring band
    for i in range(12):
        ang = i * 30.0
        g_y = -r * 0.91
        gw = r * 0.085
        gh = r * 0.085
        # Shirorekha (top bar) + curved Devanagari-inspired hook & dot
        glyph_d = (
            f"M{_fmt(-gw)} {_fmt(g_y - gh * 0.45)} H{_fmt(gw)} "
            f"M{_fmt(gw * 0.25)} {_fmt(g_y - gh * 0.45)} V{_fmt(g_y + gh * 0.55)} "
            f"M{_fmt(-gw * 0.55)} {_fmt(g_y - gh * 0.15)} Q{_fmt(-gw * 0.1)} {_fmt(g_y + gh * 0.45)} "
            f"{_fmt(gw * 0.25)} {_fmt(g_y + gh * 0.10)}"
        )
        parts.append(
            f'<g transform="rotate({_fmt(ang)})">'
            f'<path d="{glyph_d}" fill="none" stroke="{VERMILION if i % 2 == 0 else GOLD_DEEP}" '
            f'stroke-width="{_fmt(max(1.8, r * 0.022))}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            f'<circle cx="0" cy="{_fmt(-r * 1.00)}" r="{_fmt(max(2.0, r * 0.028))}" '
            f'fill="{GOLD_BRIGHT}" stroke="{GOLD_DEEP}" stroke-width="1.2"/>'
            f'</g>'
        )
    # 8 outer sacred lotus petals bridging outer & inner rings
    for i in range(8):
        ang = i * 45.0
        parts.append(
            f'<path d="M0 {_fmt(-r * 0.54)} Q{_fmt(r * 0.14)} {_fmt(-r * 0.68)} 0 {_fmt(-r * 0.81)} '
            f'Q{_fmt(-r * 0.14)} {_fmt(-r * 0.68)} 0 {_fmt(-r * 0.54)} Z" '
            f'transform="rotate({_fmt(ang)})" fill="{GOLD_BRIGHT}" fill-opacity="0.28" '
            f'stroke="{GOLD_DEEP}" stroke-width="1.8"/>'
        )
    parts.append("</g>")

    # --- INNER COUNTER-ROTATING RING (Shatkona Yantra + Naga Bindu) ---
    parts.append(f'<g transform="rotate({_fmt(inner_rot)})">')
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.56)}" fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.50)}" fill="none" stroke="{GOLD_BRIGHT}" '
        f'stroke-width="1.8" stroke-dasharray="6 5"/>'
    )
    tri1 = []
    tri2 = []
    for k in range(3):
        a1 = math.radians(-90.0 + k * 120.0)
        a2 = math.radians(90.0 + k * 120.0)
        tri1.append((r * 0.48 * math.cos(a1), r * 0.48 * math.sin(a1)))
        tri2.append((r * 0.48 * math.cos(a2), r * 0.48 * math.sin(a2)))
    d1 = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in tri1) + " Z"
    d2 = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in tri2) + " Z"
    parts.append(f'<path d="{d1}" fill="none" stroke="{GOLD_DEEP}" stroke-width="3.2"/>')
    parts.append(f'<path d="{d1}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.6"/>')
    parts.append(f'<path d="{d2}" fill="none" stroke="{VERMILION}" stroke-width="2.4" opacity="0.88"/>')
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.14)}" fill="{GOLD_BRIGHT}" stroke="{VERMILION}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="0" r="{_fmt(r * 0.06)}" fill="{IVORY}" stroke="none"/>'
    )
    parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


def venom_mist_svg(
    cx: float,
    cy: float,
    radius: float,
    phase: float = 0.5,
    opacity: float = 0.58,
    seed: int = 19,
) -> str:
    """Warm jade-gold billowing celestial serpent mist clouds & curling wisps (strictly warm-crayon safe)."""
    op = _clamp01(opacity)
    if op < 0.02:
        return ""
    if not isinstance(phase, (int, float)) or not math.isfinite(phase):
        phase = 0.5
    if not isinstance(cx, (int, float)) or not math.isfinite(cx):
        cx = 0.0
    if not isinstance(cy, (int, float)) or not math.isfinite(cy):
        cy = 0.0
    if not isinstance(radius, (int, float)) or not math.isfinite(radius) or radius <= 0.0:
        radius = 80.0
    parts: List[str] = [f'<g opacity="{op:.3f}">']
    for i in range(8):
        ang = (i / 8.0) * 2.0 * math.pi + phase * 1.4 + _hash01(i, seed) * 0.6
        dist = radius * (0.24 + 0.62 * _hash01(i, seed + 3))
        px = cx + math.cos(ang) * dist * 1.18
        py = cy + math.sin(ang) * dist * 0.72 - phase * 22.0 * _hash01(i, seed + 5)
        rx = radius * (0.26 + 0.24 * _hash01(i, seed + 7))
        ry = rx * (0.56 + 0.22 * _hash01(i, seed + 11))
        col = SAGE_MIST if i % 3 == 0 else (GOLD_BRIGHT if i % 3 == 1 else JADE_LIGHT)
        p_op = 0.22 + 0.22 * _hash01(i, seed + 17)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'fill="{col}" opacity="{p_op:.3f}" stroke="none"/>'
        )
    # Swirling jade-gold misty wisps & curling ribbons
    for k in range(5):
        a0 = k * 1.28 + phase * 2.6
        sx = cx + math.cos(a0) * radius * 0.38
        sy = cy + math.sin(a0) * radius * 0.28
        mx = cx + math.cos(a0 + 0.85) * radius * 0.92
        my = cy + math.sin(a0 + 0.85) * radius * 0.60 - 18.0
        ex = cx + math.cos(a0 + 1.65) * radius * 1.24
        ey = cy + math.sin(a0 + 1.65) * radius * 0.48 - 34.0
        col_w = JADE_LIGHT if k % 3 == 0 else (GOLD_BRIGHT if k % 3 == 1 else SAGE_MIST)
        parts.append(
            f'<path d="M{_fmt(sx)} {_fmt(sy)} Q{_fmt(mx)} {_fmt(my)} {_fmt(ex)} {_fmt(ey)}" '
            f'fill="none" stroke="{col_w}" '
            f'stroke-width="{_fmt(max(2.4, radius * 0.052))}" stroke-linecap="round" opacity="0.54"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def restraint_runes_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pulse: float = 0.85,
    phase: float = 0.8,
) -> str:
    """Pulsing warm-gold & crimson Nagapasha Bandhana seal runes orbiting a bound target."""
    p = _clamp01(pulse)
    if p < 0.04:
        return ""
    if not isinstance(phase, (int, float)) or not math.isfinite(phase):
        phase = 0.8
    if not isinstance(cx, (int, float)) or not math.isfinite(cx):
        cx = 0.0
    if not isinstance(cy, (int, float)) or not math.isfinite(cy):
        cy = 0.0
    if not isinstance(rx, (int, float)) or not math.isfinite(rx) or rx <= 0.0:
        rx = 60.0
    if not isinstance(ry, (int, float)) or not math.isfinite(ry) or ry <= 0.0:
        ry = 90.0
    parts: List[str] = [f'<g opacity="{0.96 * p:.3f}">']
    # Concentric inclined locking Bandhana seal rings (upper chest, mid waist, lower ankles)
    ring_specs = [
        (cy - ry * 0.46, rx * 1.14, ry * 0.22, VERMILION, 3.0, "10 7"),
        (cy, rx * 1.30, ry * 0.30, GOLD_ANTIQUE, 4.8, "18 9"),
        (cy + ry * 0.56, rx * 1.06, ry * 0.20, GOLD_BRIGHT, 3.4, "12 8"),
    ]
    for ry_c, rrx, rry, col, sw, dash in ring_specs:
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ry_c)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
            f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(sw + 1.8)}" '
            f'stroke-dasharray="{dash}" opacity="{0.36 * p:.3f}"/>'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ry_c)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
            f'stroke-dasharray="{dash}" opacity="{0.90 * p:.3f}"/>'
        )
    # 8 floating sacred Bandhana lotus-diamond seal runes with miniature Sanskrit-inspired ticks
    for i in range(8):
        ang = (i / 8.0) * 2.0 * math.pi + phase * 1.8
        gx = cx + math.cos(ang) * rx * 1.28
        gy = cy + math.sin(ang) * ry * 0.78
        sz = 11.5 + 3.8 * math.sin(phase * 10.0 + i)
        parts.append(
            f'<g transform="translate({_fmt(gx)},{_fmt(gy)})">'
            f'<path d="M0 {_fmt(-sz)} L{_fmt(sz * 0.76)} 0 L0 {_fmt(sz)} L{_fmt(-sz * 0.76)} 0 Z" '
            f'fill="{GOLD_BRIGHT}" fill-opacity="0.46" stroke="{INK_WARM}" stroke-width="2.4"/>'
            f'<path d="M0 {_fmt(-sz * 0.78)} L{_fmt(sz * 0.58)} 0 L0 {_fmt(sz * 0.78)} L{_fmt(-sz * 0.58)} 0 Z" '
            f'fill="none" stroke="{VERMILION}" stroke-width="1.8"/>'
            # Miniature Bandhana glyph stroke inside rune
            f'<path d="M{_fmt(-sz * 0.34)} {_fmt(-sz * 0.22)} H{_fmt(sz * 0.34)} '
            f'M0 {_fmt(-sz * 0.22)} V{_fmt(sz * 0.30)}" '
            f'fill="none" stroke="{INK_WARM}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="0" cy="0" r="{_fmt(sz * 0.18)}" fill="{IVORY}" stroke="none"/>'
            f'</g>'
        )
    parts.append("</g>")
    return "".join(parts)


def _struggle_sparks_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    sc: float,
    phase: float,
    pulse: float = 0.85,
) -> str:
    """Subtle target struggle/restraint sparks and tension ticks popping off taut coils."""
    parts: List[str] = []
    # Tension shock-arcs & ember-gold sparks at shoulder, elbow, waist, and knee stress points
    stress_pts = [
        (cx - rx * 0.96, cy - ry * 0.42, -150.0),
        (cx + rx * 0.96, cy - ry * 0.20, -25.0),
        (cx - rx * 0.88, cy + ry * 0.22, 165.0),
        (cx + rx * 0.88, cy + ry * 0.48, 22.0),
        (cx - rx * 0.72, cy + ry * 0.78, 155.0),
    ]
    for idx, (px, py, base_deg) in enumerate(stress_pts):
        flicker = 0.65 + 0.35 * math.sin(phase * 14.0 + idx * 1.9)
        op = _clamp01(pulse * flicker)
        # 3 crisp radiating tension ticks
        for k in (-1, 0, 1):
            ang = math.radians(base_deg + k * 24.0)
            r0 = 6.0 * sc
            r1 = (18.0 + 7.0 * (1 if k == 0 else 0)) * sc
            x0, y0 = px + math.cos(ang) * r0, py + math.sin(ang) * r0
            x1, y1 = px + math.cos(ang) * r1, py + math.sin(ang) * r1
            parts.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{EMBER_WARM if k == 0 else GOLD_BRIGHT}" '
                f'stroke-width="{_fmt((2.8 if k == 0 else 2.0) * sc)}" '
                f'stroke-linecap="round" opacity="{0.88 * op:.3f}"/>'
            )
        # Crisp warm-ivory impact star at coil pinch point
        parts.append(
            _star4_svg(px, py, (9.0 + 4.0 * flicker) * sc, color=IVORY, op=0.92 * op, rot=idx * 19.0 + phase * 40.0)
        )
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. CANON CHARACTER INTEGRATION & WARM CRAYON ARENA BACKDROP
# ---------------------------------------------------------------------------


def _build_canon_char(
    canon: Any,
    fallback: str,
    view: str,
    facing: int,
    pose_dict: Dict[str, Any],
    uid: str,
    cx: float,
    base_y: float,
    scale: float,
    halo: bool = False,
    hide_hand_weapon: bool = True,
) -> str:
    """Safely instantiate any canon deity/asura from `kit_registry`."""
    try:
        import myth_regalia  # noqa: F401 — ensures upgraded Celestial Nagapasha is active
        import kit_registry

        key = str(canon).strip().lower() if canon is not None else ""
        try:
            builder = kit_registry.get_character(key or fallback)
        except (KeyError, ValueError, TypeError):
            builder = kit_registry.get_character(fallback)

        sig = inspect.signature(builder)
        params = sig.parameters
        has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

        desired: Dict[str, Any] = {
            "uid": uid,
            "view": view,
            "facing": 1 if facing >= 0 else -1,
            "hide_hand_weapon": hide_hand_weapon,
            "pose_dict": pose_dict,
            "halo": bool(halo),
        }
        if "em" in params:
            desired["em"] = pose_dict.get("expression", "fierce")

        call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
        char_obj = builder(**call_kw)

        place_fn = getattr(char_obj, "place", None)
        if callable(place_fn):
            try:
                place_fn(cx, base_y, scale=scale, flip=False)
            except TypeError:
                place_fn(cx, base_y, scale)

        svg_fn = getattr(char_obj, "svg", None)
        raw_svg = str(svg_fn()) if callable(svg_fn) else str(char_obj)
        raw_svg = _strip_crayon_filter_defs(raw_svg)
        return f'<g id="{uid}_char">\n{raw_svg}\n</g>'
    except Exception:
        r = 62.0 * scale * 2.2
        return (
            f'<g id="{uid}_char_fb" opacity="0.88">'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(base_y + r * 1.05)}" rx="{_fmt(r * 0.68)}" '
            f'ry="{_fmt(r * 0.96)}" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="3.2"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(base_y)}" r="{_fmt(r * 0.42)}" '
            f'fill="{PARCHMENT_EDGE}" stroke="{INK_WARM}" stroke-width="3.2"/>'
            f'</g>'
        )


def _nagapasha_arena_backdrop(
    w: int,
    h: int,
    bg: str,
    uid: str,
    focus_x: float,
    focus_y: float,
    intensity: float = 0.65,
    ground_y_frac: float = 0.80,
) -> str:
    """Warm grainy storybook battlefield backdrop with golden-sage celestial glow & sandstone earth."""
    sc = min(w / 1280.0, h / 720.0)
    bg_safe = _safe_bg(bg, PARCHMENT_BG)
    gy = h * ground_y_frac
    gid_bg = f"{uid}_bg"
    gid_grd = f"{uid}_grd"
    gid_vig = f"{uid}_vig"

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{gid_bg}" cx="{(focus_x / max(1, w)) * 100:.1f}%" '
        f'cy="{(focus_y / max(1, h)) * 100:.1f}%" r="74%">'
        f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="1.0"/>'
        f'<stop offset="48%" stop-color="{bg_safe if bg_safe != "none" else PARCHMENT_BG}" stop-opacity="1.0"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}" stop-opacity="1.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_grd}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.62"/>'
        f'<stop offset="52%" stop-color="{CLAY_MID}" stop-opacity="0.76"/>'
        f'<stop offset="100%" stop-color="{CLAY_DARK}" stop-opacity="0.86"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_vig}" cx="50%" cy="50%" r="66%">'
        f'<stop offset="56%" stop-color="{PARCHMENT_BG}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{JADE_DEEP}" stop-opacity="{0.14 + 0.12 * intensity:.3f}"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    if bg_safe != "none":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_bg})"/>')

    # Soft celestial radial rays in warm antique gold & sage
    n_rays = 16
    max_r = math.hypot(w, h) * 0.86
    for i in range(n_rays):
        a0 = (2.0 * math.pi * i) / n_rays + 0.06 * _hash01(i, 31)
        span = (0.038 + 0.032 * _hash01(i, 43)) * (0.75 + 0.45 * intensity)
        x1 = focus_x + math.cos(a0 - span) * max_r
        y1 = focus_y + math.sin(a0 - span) * max_r
        x2 = focus_x + math.cos(a0 + span) * max_r
        y2 = focus_y + math.sin(a0 + span) * max_r
        col = GOLD_BRIGHT if (i % 2 == 0) else SAGE_MIST
        op = (0.07 + 0.09 * intensity) * (0.7 + 0.35 * _hash01(i, 59))
        parts.append(
            f'<path d="M{_fmt(focus_x)} {_fmt(focus_y)} L{_fmt(x1)} {_fmt(y1)} '
            f'L{_fmt(x2)} {_fmt(y2)} Z" fill="{col}" opacity="{op:.3f}" stroke="none"/>'
        )

    # Distant folk-art temple horizon ridge
    parts.append(
        f'<path d="M0 {_fmt(gy)} Q{_fmt(w * 0.22)} {_fmt(gy - 42 * sc)} {_fmt(w * 0.46)} {_fmt(gy - 14 * sc)} '
        f'Q{_fmt(w * 0.74)} {_fmt(gy - 52 * sc)} {_fmt(w)} {_fmt(gy - 12 * sc)} '
        f'L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" fill="{PARCHMENT_EDGE}" opacity="0.42" stroke="none"/>'
    )
    # Sandstone & clay battleground plane
    parts.append(
        f'<rect x="0" y="{_fmt(gy)}" width="{w}" height="{_fmt(h - gy)}" fill="url(#{gid_grd})"/>'
    )
    parts.append(
        f'<line x1="0" y1="{_fmt(gy)}" x2="{w}" y2="{_fmt(gy)}" '
        f'stroke="{INK_EARTH}" stroke-width="{_fmt(2.4 * sc)}" opacity="0.48"/>'
    )
    # Subtle parchment fiber grain strokes
    for f_idx in range(10):
        fx0 = w * _hash01(f_idx, 71)
        fy0 = h * (0.08 + 0.70 * _hash01(f_idx, 73))
        flen = (38.0 + 64.0 * _hash01(f_idx, 79)) * sc
        parts.append(
            f'<line x1="{_fmt(fx0)}" y1="{_fmt(fy0)}" x2="{_fmt(fx0 + flen)}" y2="{_fmt(fy0 + 2.5 * sc)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.34"/>'
        )
    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_vig})" pointer-events="none"/>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. MAIN API 1: NAGAPASHA CAST & BIND FRAME (3-STAGE SEQUENCE, v38 REFINED)
# ---------------------------------------------------------------------------


def nagapasha_cast_and_bind_frame(
    caster: str = "varuna",
    target: str = "mahisha",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Render a cinema-grade Celestial Nagapasha cast-and-bind frame across 3 stages:
      - 0.00-0.32 : Serpent Invocation & Whirl (double-ring Sanskrit-inspired golden mantra
                    chakra behind caster's wrist + 3 awakening emerald-gold spectral cobras
                    rising from the uncoiling noose + warm jade-gold mist wisps)
      - 0.32-0.65 : Multi-Headed Living Serpent Surge (3 intertwined sinusoidal emerald-gold
                    cobras with patterned belly plates, flaring double-ring spectacle hoods,
                    open fanged jaws, forked crimson tongues & braided golden-ember trails)
      - 0.65-1.00 : Nagapasha Bandhana (tight 3D-layered front/back constriction coils wrapping
                    target's torso, arms & legs + pulsing warm-gold bandhana seal runes +
                    3 flanking guardian cobra heads + subtle target struggle/restraint sparks)
    """
    u = _clamp01(_safe_float(phase, 0.5))
    vn = _norm_view(view)
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "nagabind")

    # Stage decomposition
    if u < 0.32:
        stage = "invocation"
        su = _clamp01(u / 0.32)
    elif u < 0.65:
        stage = "lunge"
        su = _clamp01((u - 0.32) / 0.33)
    else:
        stage = "bandhana"
        su = _clamp01((u - 0.65) / 0.35)

    # Spatial anchors
    gy = h * 0.82
    char_sc = 0.335 * sc
    if vn == "three_quarter":
        caster_x = w * 0.255
        target_x = w * 0.745
    else:
        caster_x = w * 0.235
        target_x = w * 0.765
    # Design head Y=745, ground Y=1898 -> base_y (head_y on screen)
    char_head_y = gy - (1898.0 - 745.0) * char_sc

    # Dynamic casting hand anchor (screen space)
    if stage == "invocation":
        hand_x = caster_x + (76.0 + 18.0 * math.sin(su * math.pi)) * sc
        hand_y = char_head_y + (96.0 - 22.0 * su) * sc
        caster_pose = dict(
            expression="stern",
            tilt=-4.0 - 4.0 * su,
            head_tilt=-3.0,
            cloth_sway=-10.0 * su,
            hair_sway=-8.0 * su,
        )
        target_pose = dict(
            expression="angry",
            tilt=3.0,
            head_tilt=1.0,
            cloth_sway=4.0,
        )
    elif stage == "lunge":
        hand_x = caster_x + (112.0 + 26.0 * _ease_out(su)) * sc
        hand_y = char_head_y + (78.0 + 8.0 * math.sin(su * math.pi)) * sc
        caster_pose = dict(
            expression="fierce",
            tilt=10.0 * _ease_out(su),
            head_tilt=3.0,
            cloth_sway=18.0 * _ease_out(su),
            hair_sway=16.0 * _ease_out(su),
        )
        target_pose = dict(
            expression="shocked" if su > 0.50 else "angry",
            tilt=-6.0 * _ease_out(su),
            head_tilt=-4.0 * su,
            cloth_sway=-14.0 * su,
        )
    else:
        hand_x = caster_x + (108.0 - 14.0 * su) * sc
        hand_y = char_head_y + (84.0 - 8.0 * su) * sc
        caster_pose = dict(
            expression="stern",
            tilt=4.0 - 3.0 * su,
            head_tilt=1.0,
            cloth_sway=8.0,
            hair_sway=6.0,
        )
        target_pose = dict(
            expression="shocked",
            tilt=-8.0 + 3.5 * math.sin(su * 5.0 * math.pi),
            head_tilt=-6.0,
            cloth_sway=-16.0,
        )

    # Target torso & leg binding center
    tgt_torso_x = target_x
    tgt_torso_y = char_head_y + 158.0 * sc

    focus_x = hand_x if stage == "invocation" else (0.5 * (hand_x + tgt_torso_x) if stage == "lunge" else tgt_torso_x)
    focus_y = hand_y if stage == "invocation" else tgt_torso_y
    backdrop_svg = _nagapasha_arena_backdrop(
        w=w, h=h, bg=bg, uid=u_id, focus_x=focus_x, focus_y=focus_y,
        intensity=0.58 + 0.35 * (0.5 if stage == "invocation" else 1.0),
        ground_y_frac=0.82,
    )

    # Build characters
    char_view = vn if vn in ("side", "three_quarter") else "side"
    caster_svg = _build_canon_char(
        caster, "varuna", view=char_view, facing=1, pose_dict=caster_pose,
        uid=f"{u_id}_cst", cx=caster_x, base_y=char_head_y, scale=char_sc,
        halo=halo, hide_hand_weapon=True,
    )
    target_svg = _build_canon_char(
        target, "mahisha", view=char_view, facing=-1, pose_dict=target_pose,
        uid=f"{u_id}_tgt", cx=target_x, base_y=char_head_y, scale=char_sc,
        halo=False, hide_hand_weapon=False,
    )

    # Ground contact shadows
    shadows_svg = (
        f'<ellipse cx="{_fmt(caster_x)}" cy="{_fmt(gy + 3 * sc)}" rx="{_fmt(88 * sc)}" '
        f'ry="{_fmt(14 * sc)}" fill="{INK_WARM}" opacity="0.26"/>'
        f'<ellipse cx="{_fmt(target_x)}" cy="{_fmt(gy + 3 * sc)}" rx="{_fmt(94 * sc)}" '
        f'ry="{_fmt(15 * sc)}" fill="{INK_WARM}" opacity="0.28"/>'
    )

    back_fx: List[str] = []
    mid_fx: List[str] = []
    front_fx: List[str] = []

    # ------------------------------------------------------------------
    # STAGE 1 (0.00-0.32): SERPENT INVOCATION & WHIRL
    # ------------------------------------------------------------------
    if stage == "invocation":
        # 1a. Rotating double-ring Sanskrit-inspired golden mantra chakra behind caster's wrist
        seal_r = (86.0 + 52.0 * _ease_out(su)) * sc
        back_fx.append(
            mantra_seal_svg(hand_x, hand_y - 12.0 * sc, seal_r, rot_deg=su * 145.0, opacity=0.68 + 0.28 * su)
        )
        # 1b. Warm jade-gold mist wisps rising around wrist & noose
        back_fx.append(
            venom_mist_svg(hand_x + 14.0 * sc, hand_y + 10.0 * sc, (92.0 + 48.0 * su) * sc, phase=su, opacity=0.52 + 0.30 * su, seed=21)
        )
        # 1c. Primary uncoiling golden-emerald Nagapasha noose spiraling from caster's wrist
        n_pts = 34
        coil_pts: List[Tuple[float, float]] = []
        coil_back_pts: List[Tuple[float, float]] = []
        for i in range(n_pts):
            t = i / float(n_pts - 1)
            ang = -math.pi * 0.68 + t * (2.55 * math.pi) + su * 2.0
            rad = (28.0 + (78.0 + 42.0 * su) * (t ** 0.85)) * sc
            px = hand_x + math.cos(ang) * rad * 1.12
            py = hand_y + math.sin(ang) * rad * 0.72 - 16.0 * sc * t
            if t < 0.44:
                coil_back_pts.append((px, py))
            else:
                coil_pts.append((px, py))
        if len(coil_back_pts) >= 2:
            back_fx.append(
                braided_nagapasha_coil_svg(
                    _smooth_open_path(coil_back_pts), width=14.0 * sc, opacity=0.92,
                    dark_tint=True, pts=coil_back_pts, belly_plates=True,
                )
            )
        if len(coil_pts) >= 2:
            front_fx.append(
                braided_nagapasha_coil_svg(
                    _smooth_open_path(coil_pts), width=17.5 * sc, opacity=1.0,
                    glow=True, pts=coil_pts, belly_plates=True,
                )
            )
            hx, hy = coil_pts[-1]
            px_prev, py_prev = coil_pts[-2]
            head_ang = math.degrees(math.atan2(hy - py_prev, hx - px_prev)) * 0.42
            front_fx.append(
                cobra_head_svg(
                    hx, hy, angle_deg=head_ang, scale=(0.86 + 0.22 * su) * sc,
                    facing=1, uid=f"{u_id}_inv_h0", mouth_open=0.65 + 0.30 * su,
                    tongue_flick=0.70 + 0.30 * su, glow_strength=0.82 + 0.18 * su,
                )
            )
        # 1d. Two additional awakening emerald-gold spectral cobras rising from the uncoiling noose (total 3 cobras!)
        rise = 0.55 + 0.45 * _ease_out(su)
        awakening_specs = [
            # (dx_end, dy_end, ctrl_dx, ctrl_dy, h_scale, ang_deg, layer_back, spec_op)
            (118.0, -118.0, 26.0, -88.0, 0.78, -22.0, True, 0.88),
            (132.0, 74.0, 56.0, 62.0, 0.74, 14.0, False, 0.92),
        ]
        for a_idx, (edx, edy, cdx, cdy, h_sc, ang_d, is_bk, s_op) in enumerate(awakening_specs):
            s_pts = []
            for j in range(18):
                tj = j / 17.0
                ex = hand_x + edx * rise * sc
                ey = hand_y + edy * rise * sc
                mx = hand_x + cdx * rise * sc
                my = hand_y + cdy * rise * sc
                # Quadratic Bezier + subtle spectral undulation
                bx = (1 - tj) ** 2 * hand_x + 2 * (1 - tj) * tj * mx + tj ** 2 * ex
                by = (1 - tj) ** 2 * hand_y + 2 * (1 - tj) * tj * my + tj ** 2 * ey
                by += math.sin(tj * 2.5 * math.pi + su * 4.0 + a_idx * 1.7) * 10.0 * sc * math.sin(math.pi * tj)
                s_pts.append((bx, by))
            layer = back_fx if is_bk else front_fx
            layer.append(
                braided_nagapasha_coil_svg(
                    _smooth_open_path(s_pts), width=12.0 * sc, opacity=s_op,
                    glow=True, dark_tint=is_bk, pts=s_pts, belly_plates=True,
                )
            )
            layer.append(
                cobra_head_svg(
                    s_pts[-1][0], s_pts[-1][1], angle_deg=ang_d, scale=h_sc * rise * sc,
                    facing=1, uid=f"{u_id}_inv_s{a_idx}", mouth_open=0.75 + 0.20 * su,
                    tongue_flick=0.80, glow_strength=0.90, spectral_opacity=s_op,
                )
            )
        # Swirling warm-gold invocation sparks & mist motes
        for k in range(12):
            ka = k * 0.56 + su * 3.8
            kr = (60.0 + 82.0 * _hash01(k, 17)) * sc
            sx = hand_x + math.cos(ka) * kr
            sy = hand_y + math.sin(ka) * kr * 0.72
            front_fx.append(
                _star4_svg(sx, sy, (6.5 + 5.8 * _hash01(k, 23)) * sc, color=GOLD_BRIGHT if k % 2 == 0 else IVORY, op=0.88)
            )

    # ------------------------------------------------------------------
    # STAGE 2 (0.32-0.65): MULTI-HEADED LIVING SERPENT SURGE
    # ------------------------------------------------------------------
    elif stage == "lunge":
        ext = _ease_out(su)
        # Rotating double-ring mantra seal flaring at launch wrist
        back_fx.append(
            mantra_seal_svg(hand_x, hand_y, 98.0 * sc, rot_deg=145.0 + su * 195.0, opacity=0.74 * (1.0 - 0.48 * su))
        )
        back_fx.append(
            venom_mist_svg(
                _lerp(hand_x, tgt_torso_x, 0.38 * ext),
                hand_y + 10.0 * sc,
                120.0 * sc,
                phase=0.32 + su * 0.5,
                opacity=0.52,
                seed=37,
            )
        )
        # 3 intertwined sinusoidal emerald-gold cobras streaking across the frame
        serpents = [
            # (y_off, reach_mul, amp_base, h_sc, coil_w, is_back, phase_off, freq)
            (-56.0, 0.88, 56.0, 0.90, 14.5, True, 1.35, 1.65),
            (58.0, 0.84, 52.0, 0.88, 14.0, False, 2.75, 1.50),
            (0.0, 1.00, 70.0, 1.18, 20.0, False, 0.0, 1.55),
        ]
        for s_idx, (y_off, reach_mul, amp_base, h_sc, coil_w, is_back, phase_off, freq) in enumerate(serpents):
            reach = _lerp(0.32, 0.97, ext) * reach_mul
            end_x = _lerp(hand_x + 42.0 * sc, tgt_torso_x - 32.0 * sc, reach)
            end_y = _lerp(hand_y, tgt_torso_y + y_off * sc, reach)
            n_pts = 34
            s_pts: List[Tuple[float, float]] = []
            for i in range(n_pts):
                t = i / float(n_pts - 1)
                bx = _lerp(hand_x, end_x, t)
                by = _lerp(hand_y, end_y, t)
                env = math.sin(math.pi * t) * (0.48 + 0.52 * t)
                wave = math.sin(2.0 * math.pi * (freq * t - su * 1.85) + phase_off)
                wy = by - amp_base * sc * env * wave
                s_pts.append((bx, wy))
            path_d = _smooth_open_path(s_pts)
            target_layer = mid_fx if is_back else front_fx

            # Braided golden-ember trails (outer ember ribbon + inner bright gold core + braided spark filament)
            ember_ribbon_d = _tapered_ribbon_path(s_pts[3:], max_half_w=(coil_w * 1.45) * sc)
            gold_ribbon_d = _tapered_ribbon_path(s_pts[6:], max_half_w=(coil_w * 0.95) * sc)
            target_layer.append(
                f'<path d="{ember_ribbon_d}" fill="{EMBER_WARM}" opacity="{0.18 if is_back else 0.26:.3f}" stroke="none"/>'
                f'<path d="{gold_ribbon_d}" fill="{GOLD_BRIGHT}" opacity="{0.26 if is_back else 0.36:.3f}" stroke="none"/>'
            )
            # Braided golden-ember wake strands weaving around each serpent
            braid_a = [(px - 8.0 * sc, py + math.sin(idx * 0.75 + phase_off) * (coil_w * 0.85) * sc) for idx, (px, py) in enumerate(s_pts[4:-2])]
            braid_b = [(px - 12.0 * sc, py - math.sin(idx * 0.75 + phase_off) * (coil_w * 0.85) * sc) for idx, (px, py) in enumerate(s_pts[4:-2])]
            target_layer.append(
                f'<path d="{_smooth_open_path(braid_a)}" fill="none" stroke="{GOLD_SAFFRON}" '
                f'stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round" opacity="0.72"/>'
                f'<path d="{_smooth_open_path(braid_b)}" fill="none" stroke="{EMBER_WARM}" '
                f'stroke-width="{_fmt(2.4 * sc)}" stroke-dasharray="14 8" stroke-linecap="round" opacity="0.68"/>'
            )

            # Main emerald-gold serpent body with patterned belly plates
            target_layer.append(
                braided_nagapasha_coil_svg(
                    path_d, width=coil_w * sc, opacity=0.95 if is_back else 1.0,
                    glow=True, dark_tint=is_back, pts=s_pts, belly_plates=True,
                )
            )

            # Speed arc lines flanking the primary king-cobra surge
            if s_idx == 2:
                arc_pts_top = [(px - 18.0 * sc, py - 38.0 * sc) for px, py in s_pts[8:28]]
                arc_pts_bot = [(px - 14.0 * sc, py + 40.0 * sc) for px, py in s_pts[6:26]]
                front_fx.append(
                    f'<path d="{_smooth_open_path(arc_pts_top)}" fill="none" stroke="{GOLD_BRIGHT}" '
                    f'stroke-width="{_fmt(4.4 * sc)}" stroke-linecap="round" opacity="0.78"/>'
                    f'<path d="{_smooth_open_path(arc_pts_bot)}" fill="none" stroke="{EMBER_WARM}" '
                    f'stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round" opacity="0.66"/>'
                )

            # Flared king-cobra head at the leading tip of each streaking serpent
            hx, hy = s_pts[-1]
            px_p, py_p = s_pts[-3]
            ang = math.degrees(math.atan2(hy - py_p, hx - px_p)) * 0.50
            target_layer.append(
                cobra_head_svg(
                    hx, hy, angle_deg=ang, scale=h_sc * sc, facing=1,
                    uid=f"{u_id}_lng_{s_idx}", mouth_open=0.96, tongue_flick=0.98, glow_strength=0.98,
                )
            )
        # Flying golden-ember trail sparks
        for m in range(18):
            mx = _lerp(hand_x + 28.0 * sc, tgt_torso_x - 16.0 * sc, _hash01(m, 41))
            my = tgt_torso_y + (_hash01(m, 47) - 0.5) * 210.0 * sc
            col_sp = EMBER_WARM if m % 3 == 0 else (GOLD_BRIGHT if m % 3 == 1 else IVORY)
            front_fx.append(
                _star4_svg(
                    mx, my, (5.5 + 6.5 * _hash01(m, 53)) * sc,
                    color=col_sp, op=0.90, rot=m * 24.0,
                )
            )

    # ------------------------------------------------------------------
    # STAGE 3 (0.65-1.00): NAGAPASHA BANDHANA (3D TORSO/ARM/LEG BINDING)
    # ------------------------------------------------------------------
    else:
        cinch = _ease_out(su)
        pulse = 0.74 + 0.26 * math.sin(su * 6.0 * math.pi)
        coil_rx = (88.0 - 18.0 * cinch) * sc
        coil_ry = (22.0 - 3.0 * cinch) * sc

        # Soft golden-emerald binding aura & venom mist behind target
        gid_aura = f"{u_id}_bind_aura"
        back_fx.append(
            f'<defs><radialGradient id="{gid_aura}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{GOLD_BRIGHT}" stop-opacity="{0.54 * pulse:.3f}"/>'
            f'<stop offset="55%" stop-color="{SAGE_MIST}" stop-opacity="{0.28 * pulse:.3f}"/>'
            f'<stop offset="100%" stop-color="{JADE_MID}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="{_fmt(tgt_torso_x)}" cy="{_fmt(tgt_torso_y + 24.0 * sc)}" '
            f'rx="{_fmt(coil_rx * 2.15)}" ry="{_fmt(210.0 * sc)}" fill="url(#{gid_aura})"/>'
        )
        back_fx.append(
            venom_mist_svg(tgt_torso_x, tgt_torso_y + 38.0 * sc, 132.0 * sc, phase=0.65 + su * 0.35, opacity=0.48, seed=61)
        )
        # Rotating command mantra chakra at caster's wrist
        back_fx.append(
            mantra_seal_svg(hand_x, hand_y, 64.0 * sc, rot_deg=315.0 + su * 95.0, opacity=0.72)
        )

        # 7 tight 3D-layered front/back constriction coils wrapping torso, arms, AND legs!
        # (dy_from_torso, rx_mul, tilt_dir, coil_w)
        coil_layers = [
            (-78.0, 0.90, -1.0, 15.5),  # upper chest / shoulders
            (-42.0, 1.04, 1.0, 17.0),   # upper arms & ribs
            (-4.0, 1.06, -1.0, 17.5),   # forearms & solar plexus
            (34.0, 1.00, 1.0, 16.5),    # waist & elbows
            (72.0, 0.94, -1.0, 16.0),   # hips / upper thighs
            (114.0, 0.84, 1.0, 14.8),   # knees
            (154.0, 0.76, -1.0, 14.0),  # lower shins / ankles
        ]
        for dy_c, rx_mul, t_dir, cw in coil_layers:
            cy_c = tgt_torso_y + dy_c * sc
            tilt_c = 6.5 * t_dir * sc
            rx_c = coil_rx * rx_mul
            # Back arc (pi -> 2*pi, shaded behind target body)
            b_pts = [
                (
                    tgt_torso_x + rx_c * math.cos(math.pi + i * math.pi / 14.0),
                    cy_c + coil_ry * math.sin(math.pi + i * math.pi / 14.0) + tilt_c * math.cos(math.pi + i * math.pi / 14.0),
                )
                for i in range(15)
            ]
            back_fx.append(
                braided_nagapasha_coil_svg(
                    _smooth_open_path(b_pts), width=(cw - 2.2) * sc, opacity=0.94,
                    glow=True, dark_tint=True, pts=b_pts, belly_plates=False,
                )
            )
            # Front arc (0 -> pi, tightly clasping front of target with belly plates)
            f_pts = [
                (
                    tgt_torso_x + rx_c * math.cos(i * math.pi / 14.0),
                    cy_c + coil_ry * math.sin(i * math.pi / 14.0) + tilt_c * math.cos(i * math.pi / 14.0),
                )
                for i in range(15)
            ]
            front_fx.append(
                braided_nagapasha_coil_svg(
                    _smooth_open_path(f_pts), width=cw * sc, opacity=1.0,
                    glow=True, dark_tint=False, pts=f_pts, belly_plates=True,
                )
            )

        # Diagonal cross-chest constriction sash coil locking arms to torso
        diag_pts = [
            (tgt_torso_x - coil_rx * 0.94, tgt_torso_y - 68.0 * sc),
            (tgt_torso_x - coil_rx * 0.25, tgt_torso_y - 12.0 * sc),
            (tgt_torso_x + coil_rx * 0.35, tgt_torso_y + 38.0 * sc),
            (tgt_torso_x + coil_rx * 0.90, tgt_torso_y + 76.0 * sc),
        ]
        front_fx.append(
            braided_nagapasha_coil_svg(
                _smooth_open_path(diag_pts), width=15.5 * sc, opacity=0.98,
                glow=True, pts=diag_pts, belly_plates=True,
            )
        )

        # Taut golden-emerald binding tether from caster's wrist to target's central knot
        knot_x = tgt_torso_x - coil_rx * 0.96
        knot_y = tgt_torso_y + 2.0 * sc
        sag = (20.0 - 15.0 * cinch) * sc
        tether_pts = [
            (
                _lerp(hand_x, knot_x, i / 14.0),
                _lerp(hand_y, knot_y, i / 14.0)
                + sag * math.sin(math.pi * (i / 14.0))
                + 10.0 * sc * math.sin(2.5 * math.pi * (i / 14.0) - su * 3.0) * math.sin(math.pi * (i / 14.0)),
            )
            for i in range(15)
        ]
        front_fx.append(
            braided_nagapasha_coil_svg(
                _smooth_open_path(tether_pts), width=13.5 * sc, opacity=1.0,
                glow=True, pts=tether_pts, belly_plates=True,
            )
        )
        # Golden Bandhana binding knot clasp
        front_fx.append(
            f'<circle cx="{_fmt(knot_x)}" cy="{_fmt(knot_y)}" r="{_fmt(12.0 * sc)}" '
            f'fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="{_fmt(3.2 * sc)}"/>'
            f'<circle cx="{_fmt(knot_x)}" cy="{_fmt(knot_y)}" r="{_fmt(5.4 * sc)}" fill="{VERMILION}"/>'
            + _star4_svg(knot_x, knot_y, (24.0 + 6.0 * pulse) * sc, color=IVORY, op=0.95, rot=18.0)
        )

        # 3 flanking guardian cobra heads hissing around the bound target (clear of face!)
        front_fx.append(
            cobra_head_svg(
                tgt_torso_x - coil_rx * 1.18, tgt_torso_y - 78.0 * sc,
                angle_deg=-16.0, scale=0.88 * sc, facing=1,
                uid=f"{u_id}_grd_l", mouth_open=0.94, tongue_flick=0.94, glow_strength=pulse,
            )
        )
        front_fx.append(
            cobra_head_svg(
                tgt_torso_x + coil_rx * 1.16, tgt_torso_y - 42.0 * sc,
                angle_deg=14.0, scale=0.84 * sc, facing=-1,
                uid=f"{u_id}_grd_r", mouth_open=0.90, tongue_flick=0.90, glow_strength=pulse,
            )
        )
        front_fx.append(
            cobra_head_svg(
                tgt_torso_x - coil_rx * 0.92, tgt_torso_y + 106.0 * sc,
                angle_deg=-10.0, scale=0.78 * sc, facing=1,
                uid=f"{u_id}_grd_b", mouth_open=0.86, tongue_flick=0.86, glow_strength=pulse,
            )
        )

        # Pulsing warm-gold Bandhana seal runes orbiting target torso & legs
        front_fx.append(
            restraint_runes_svg(tgt_torso_x, tgt_torso_y + 28.0 * sc, coil_rx * 1.08, 172.0 * sc, pulse=pulse, phase=su)
        )
        # Subtle target struggle/restraint sparks popping off taut coils
        front_fx.append(
            _struggle_sparks_svg(tgt_torso_x, tgt_torso_y + 24.0 * sc, coil_rx * 1.02, 148.0 * sc, sc=sc, phase=su, pulse=pulse)
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}</defs>'
        f'{backdrop_svg}'
        f'{shadows_svg}'
        f'{"".join(back_fx)}'
        f'{caster_svg}'
        f'{"".join(mid_fx)}'
        f'{target_svg}'
        f'{"".join(front_fx)}'
        f'</svg>'
    )
    return svg


# ---------------------------------------------------------------------------
# 7. MAIN API 2: FRONT-VIEW CAMERA-FACING NAGAPASHA LUNGE (v38 REFINED)
# ---------------------------------------------------------------------------


def _front_cobra_hood_svg(
    cx: float,
    cy: float,
    scale: float,
    uid: str,
    phase: float = 0.5,
) -> str:
    """Dramatic foreshortened giant king-cobra head hurtling straight toward the camera:
    wide flared gold-rimmed hood with double-ringed royal spectacle markings (#f6d47a & #c84228),
    layered emerald-jade scale chevrons, glowing forehead nagamani lotus-jewel halo,
    open fanged jaws & lashing forked crimson tongue."""
    sc = max(0.35, float(scale))
    gid_mani = f"{uid}_fmani"
    gid_hood = f"{uid}_fhood"
    gid_mouth = f"{uid}_fmouth"
    tongue_wave = math.sin(phase * 14.0) * 11.0

    # Sculpted emerald-jade dorsal scale chevrons across the flared hood wings
    chevrons: List[str] = []
    for side in (-1, 1):
        for r_i, (hx, hy, hw) in enumerate([(106, -54, 24), (124, -14, 26), (112, 26, 22), (86, 62, 18)]):
            x0 = side * (hx - hw * 0.6)
            x1 = side * hx
            x2 = side * (hx + hw * 0.5)
            chevrons.append(
                f'<path d="M{_fmt(x0)} {_fmt(hy - 8)} Q{_fmt(x1)} {_fmt(hy + 6)} {_fmt(x2)} {_fmt(hy - 6)}" '
                f'fill="none" stroke="{JADE_LIGHT}" stroke-width="3.6" stroke-linecap="round" opacity="0.62"/>'
            )

    inner = (
        f'<defs>'
        f'<radialGradient id="{gid_mani}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="0.98"/>'
        f'<stop offset="34%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.82"/>'
        f'<stop offset="70%" stop-color="{GOLD_ANTIQUE}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{GOLD_ANTIQUE}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_hood}" cx="50%" cy="34%" r="66%">'
        f'<stop offset="0%" stop-color="{JADE_LIGHT}"/>'
        f'<stop offset="52%" stop-color="{JADE_MID}"/>'
        f'<stop offset="100%" stop-color="{JADE_DEEP}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_mouth}" cx="50%" cy="44%" r="56%">'
        f'<stop offset="0%" stop-color="{VERMILION}"/>'
        f'<stop offset="68%" stop-color="{KUMKUM_DEEP}"/>'
        f'<stop offset="100%" stop-color="{INK_WARM}"/>'
        f'</radialGradient>'
        f'</defs>'
        # Radiant golden-sage halo behind the looming cobra hood
        f'<ellipse cx="0" cy="-22" rx="196" ry="152" fill="url(#{gid_mani})" opacity="0.62"/>'
        # Wide dramatic flared King-Cobra hood (broad angular-organic cobra wings tapering to coiled neck)
        f'<path d="M0 -148 C68 -148 148 -108 176 -36 C192 8 166 56 116 92 '
        f'C80 116 38 134 0 144 C-38 134 -80 116 -116 92 C-166 56 -192 8 -176 -36 '
        f'C-148 -108 -68 -148 0 -148 Z" '
        f'fill="url(#{gid_hood})" stroke="{INK_WARM}" stroke-width="8.5" stroke-linejoin="round"/>'
        # Ornate double gold-rimmed hood flare border
        f'<path d="M-162 -30 C-138 -94 -64 -132 0 -132 C64 -132 138 -94 162 -30 '
        f'C174 8 150 48 104 80 C72 102 36 118 0 128 C-36 118 -72 102 -104 80 C-150 48 -174 8 -162 -30 Z" '
        f'fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="6.8" stroke-linejoin="round"/>'
        f'<path d="M-148 -24 C-126 -80 -58 -116 0 -116 C58 -116 126 -80 148 -24" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-dasharray="14 8" opacity="0.88"/>'
        f'{"".join(chevrons)}'
        # Double-ringed royal hood spectacle markings (warm-gold #f6d47a & crimson #c84228) + ornate bridge
        f'<path d="M-98 22 Q-46 50 0 42 Q46 50 98 22" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M-94 26 Q-46 54 0 46 Q46 54 94 26" fill="none" stroke="{VERMILION}" stroke-width="2.8" stroke-linecap="round"/>'
        # Left royal spectacle double-ring
        f'<ellipse cx="-106" cy="-14" rx="28" ry="36" fill="{JADE_DEEP}" stroke="{GOLD_BRIGHT}" stroke-width="4.6"/>'
        f'<ellipse cx="-106" cy="-14" rx="19" ry="25" fill="none" stroke="{VERMILION}" stroke-width="4.2"/>'
        f'<ellipse cx="-106" cy="-14" rx="9" ry="13" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="2.4"/>'
        f'<circle cx="-106" cy="-16" r="3.6" fill="{IVORY}" opacity="0.85"/>'
        # Right royal spectacle double-ring
        f'<ellipse cx="106" cy="-14" rx="28" ry="36" fill="{JADE_DEEP}" stroke="{GOLD_BRIGHT}" stroke-width="4.6"/>'
        f'<ellipse cx="106" cy="-14" rx="19" ry="25" fill="none" stroke="{VERMILION}" stroke-width="4.2"/>'
        f'<ellipse cx="106" cy="-14" rx="9" ry="13" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="2.4"/>'
        f'<circle cx="106" cy="-16" r="3.6" fill="{IVORY}" opacity="0.85"/>'
        # Ventral hood belly-plate scale ribs
        f'<path d="M-98 62 Q0 88 98 62 M-78 86 Q0 108 78 86 M-54 108 Q0 124 54 108" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.0" opacity="0.78" stroke-linecap="round"/>'
        # Fierce foreshortened angular King-Cobra skull & furrowed brow ridges
        f'<path d="M-66 -52 L-42 -84 Q0 -106 42 -84 L66 -52 Q80 -16 60 22 Q0 38 -60 22 Q-80 -16 -66 -52 Z" '
        f'fill="{JADE_MID}" stroke="{INK_WARM}" stroke-width="7.0" stroke-linejoin="round"/>'
        # Raised brow armor plates & nasal bridge scales
        f'<path d="M-56 -46 Q-28 -68 0 -54 Q28 -68 56 -46" fill="none" stroke="{JADE_LIGHT}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M-54 -40 L-12 -22 L0 -30 L12 -22 L54 -40" fill="none" stroke="{INK_WARM}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>'
        # Fierce slanted golden-amber eyes with razor slit pupils
        f'<path d="M-58 -32 Q-34 -44 -14 -22 Q-36 -10 -58 -32 Z" fill="{GOLD_BRIGHT}" stroke="{INK_WARM}" stroke-width="3.6"/>'
        f'<ellipse cx="-35" cy="-26" rx="3.0" ry="9.2" fill="{INK_WARM}"/>'
        f'<circle cx="-40" cy="-30" r="2.8" fill="{IVORY}"/>'
        f'<path d="M58 -32 Q34 -44 14 -22 Q36 -10 58 -32 Z" fill="{GOLD_BRIGHT}" stroke="{INK_WARM}" stroke-width="3.6"/>'
        f'<ellipse cx="35" cy="-26" rx="3.0" ry="9.2" fill="{INK_WARM}"/>'
        f'<circle cx="30" cy="-30" r="2.8" fill="{IVORY}"/>'
        # Wide-open roaring crimson jaws hurtling at camera!
        f'<path d="M-50 4 Q0 -12 50 4 Q58 50 36 82 Q0 100 -36 82 Q-58 50 -50 4 Z" '
        f'fill="url(#{gid_mouth})" stroke="{INK_WARM}" stroke-width="6.4" stroke-linejoin="round"/>'
        # Inner throat depth shadow & gum ridge
        f'<ellipse cx="0" cy="44" rx="22" ry="26" fill="{INK_WARM}" opacity="0.46"/>'
        # Dramatic curved warm-ivory upper & lower venomous fangs (#faf2dc)
        f'<path d="M-40 8 Q-33 42 -20 62 Q-23 32 -18 6 Z" fill="{IVORY}" stroke="{INK_WARM}" stroke-width="3.4" stroke-linejoin="round"/>'
        f'<path d="M40 8 Q33 42 20 62 Q23 32 18 6 Z" fill="{IVORY}" stroke="{INK_WARM}" stroke-width="3.4" stroke-linejoin="round"/>'
        f'<path d="M-26 80 L-19 56 L-12 82 Z M26 80 L19 56 L12 82 Z" fill="{IVORY}" stroke="{INK_WARM}" stroke-width="2.8"/>'
        # Flicking forked crimson tongue lashing down-forward
        f'<path d="M0 54 Q{_fmt(tongue_wave * 0.5)} 90 {_fmt(tongue_wave)} 118 '
        f'M{_fmt(tongue_wave)} 114 L{_fmt(tongue_wave - 18)} 142 '
        f'M{_fmt(tongue_wave)} 114 L{_fmt(tongue_wave + 18)} 142" '
        f'fill="none" stroke="{VERMILION}" stroke-width="6.2" stroke-linecap="round" stroke-linejoin="round"/>'
        # Blazing forehead Nagamani lotus-jewel halo (#f6d47a / #faf2dc)
        f'<circle cx="0" cy="-76" r="40" fill="url(#{gid_mani})"/>'
        # 8-petal golden lotus crown bezel behind forehead jewel
        f'<path d="M0 -114 Q10 -94 0 -76 Q-10 -94 0 -114 Z '
        f'M26 -102 Q14 -86 0 -76 Q10 -92 26 -102 Z '
        f'M36 -76 Q18 -68 0 -76 Q18 -84 36 -76 Z '
        f'M26 -50 Q10 -60 0 -76 Q14 -66 26 -50 Z '
        f'M0 -38 Q-10 -58 0 -76 Q10 -58 0 -38 Z '
        f'M-26 -50 Q-14 -66 0 -76 Q-10 -60 -26 -50 Z '
        f'M-36 -76 Q-18 -84 0 -76 Q-18 -68 -36 -76 Z '
        f'M-26 -102 Q-10 -92 0 -76 Q-14 -86 -26 -102 Z" '
        f'fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<path d="M0 -98 L16 -76 L0 -54 L-16 -76 Z" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="4.0" stroke-linejoin="round"/>'
        f'<path d="M0 -90 L11 -76 L0 -62 L-11 -76 Z" fill="{GOLD_BRIGHT}" stroke="none"/>'
        f'<circle cx="-3" cy="-80" r="4.2" fill="{IVORY}" stroke="none"/>'
        + _star4_svg(0, -76, 34.0, color=IVORY, op=0.96, rot=phase * 45.0)
        + _star4_svg(0, -76, 20.0, color=GOLD_BRIGHT, op=0.92, rot=45.0 + phase * 45.0)
    )
    return f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) scale({_fmt(sc)})">{inner}</g>'


def front_nagapasha_lunge_frame(
    caster: str = "ravana",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    uid: Optional[str] = None,
) -> str:
    """Dramatic front-view camera-facing Nagapasha lunge:
    foreshortened giant king-cobra head hurtling straight toward camera with wide flared
    gold-rimmed hood, glowing nagamani lotus-jewel halo, open fanged jaws, crimson tongue,
    and spiraling multi-layer binding coils + radial speed lines."""
    u = _clamp01(_safe_float(phase, 0.5))
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "fnaga")

    cx = w * 0.50
    cy = h * 0.48
    gy = h * 0.80
    ext = _ease_out(u)

    backdrop_svg = _nagapasha_arena_backdrop(
        w=w, h=h, bg=bg, uid=u_id, focus_x=cx, focus_y=cy, intensity=0.68 + 0.32 * ext, ground_y_frac=0.80
    )

    # Dynamic radial anime/woodcut speed lines converging on center frame (tapered wedges + crisp strokes)
    speed_parts: List[str] = []
    for i in range(36):
        ang = (2.0 * math.pi * i) / 36.0 + 0.03 * _hash01(i, 91)
        r_in = (135.0 + 75.0 * _hash01(i, 97)) * sc * (1.12 - 0.32 * ext)
        r_out = math.hypot(w, h) * 0.74
        x0, y0 = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
        x1, y1 = cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out
        col = GOLD_ANTIQUE if i % 4 == 0 else (JADE_MID if i % 4 == 1 else (VERMILION if i % 4 == 2 else EMBER_WARM))
        if i % 3 == 0:
            # Tapered speed wedge for dramatic sakuga impact
            perp_x, perp_y = -math.sin(ang), math.cos(ang)
            hw = (4.0 + 4.5 * _hash01(i, 103)) * sc
            speed_parts.append(
                f'<path d="M{_fmt(x0)} {_fmt(y0)} L{_fmt(x1 + perp_x * hw)} {_fmt(y1 + perp_y * hw)} '
                f'L{_fmt(x1 - perp_x * hw)} {_fmt(y1 - perp_y * hw)} Z" '
                f'fill="{col}" opacity="{0.18 + 0.18 * ext:.3f}" stroke="none"/>'
            )
        else:
            speed_parts.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{col}" stroke-width="{_fmt((2.0 + 2.8 * _hash01(i, 101)) * sc)}" '
                f'opacity="{0.26 + 0.28 * ext:.3f}" stroke-linecap="round"/>'
            )

    # Caster shifted off-center left so Ravana's fierce face & crown stay 100% unobstructed
    # while the giant king-cobra hood lunges forward off-center right/lower!
    caster_cx = w * 0.29
    lunge_cx = w * 0.62
    lunge_cy = cy + 36.0 * sc

    char_sc = 0.325 * sc
    char_head_y = gy - (1898.0 - 745.0) * char_sc - 22.0 * sc
    caster_pose = dict(
        expression="fierce",
        tilt=0.0,
        head_tilt=-2.0,
        cloth_sway=14.0 * ext,
        hair_sway=12.0 * ext,
    )
    caster_svg = _build_canon_char(
        caster, "ravana", view="front", facing=1, pose_dict=caster_pose,
        uid=f"{u_id}_fcst", cx=caster_cx, base_y=char_head_y, scale=char_sc,
        halo=False, hide_hand_weapon=False,
    )

    # Rotating giant double-ring Sanskrit-inspired golden mantra chakra behind the lunging cobra
    seal_svg = mantra_seal_svg(
        lunge_cx, lunge_cy - 12.0 * sc, (165.0 + 72.0 * ext) * sc,
        rot_deg=u * 210.0, opacity=0.68 + 0.24 * ext,
    )
    mist_svg = venom_mist_svg(lunge_cx, lunge_cy + 14.0 * sc, (185.0 + 78.0 * ext) * sc, phase=u, opacity=0.52, seed=107)

    # Spiraling multi-layer golden-emerald binding coils hurtling toward foreground!
    # Cleanly framed elliptically around lunge_cx so Ravana's face on the left stays crystal-clear.
    spiral_back: List[str] = []
    spiral_front: List[str] = []
    for arm_idx in range(3):
        a_offset = arm_idx * (2.0 * math.pi / 3.0) + u * 2.4 + 0.45
        n_pts = 34
        pts_coil: List[Tuple[float, float]] = []
        for i in range(n_pts):
            t = i / float(n_pts - 1)
            ang = a_offset + t * 2.85 * math.pi
            rad_x = (36.0 + (265.0 + 110.0 * ext) * (t ** 1.25)) * sc
            rad_y = (26.0 + (175.0 + 68.0 * ext) * (t ** 1.25)) * sc
            px = lunge_cx + math.cos(ang) * rad_x
            py = lunge_cy + math.sin(ang) * rad_y + 8.0 * sc * t
            pts_coil.append((px, py))
        d_back = _smooth_open_path(pts_coil[:16])
        d_front = _smooth_open_path(pts_coil[14:])
        spiral_back.append(
            braided_nagapasha_coil_svg(
                d_back, width=(11.0 + 5.0 * ext) * sc, opacity=0.88,
                dark_tint=True, pts=pts_coil[:16], belly_plates=False,
            )
        )
        spiral_front.append(
            braided_nagapasha_coil_svg(
                d_front, width=(17.5 + 10.0 * ext) * sc, opacity=0.98,
                glow=True, pts=pts_coil[14:], belly_plates=True,
            )
        )
        # Flanking darting cobra heads on outer spirals (clamped safely inside viewport margins)
        if arm_idx < 2:
            tip_x, tip_y = pts_coil[-1]
            tip_x = _clamp(tip_x, 95.0 * sc, w - 95.0 * sc)
            tip_y = _clamp(tip_y, 92.0 * sc, h - 82.0 * sc)
            prev_x, prev_y = pts_coil[-3]
            tip_ang = math.degrees(math.atan2(tip_y - prev_y, tip_x - prev_x))
            spiral_front.append(
                cobra_head_svg(
                    tip_x, tip_y, angle_deg=tip_ang * 0.30,
                    scale=(0.66 + 0.26 * ext) * sc,
                    facing=1 if tip_x >= cx else -1,
                    uid=f"{u_id}_flk_{arm_idx}", mouth_open=0.92, tongue_flick=0.94, glow_strength=0.92,
                )
            )

    # Expanding perspective binding rings zooming past the lens around lunge axis
    ring_parts: List[str] = []
    for r_idx in range(3):
        ru = (u * 1.35 + r_idx * 0.33) % 1.0
        rrx = (95.0 + 350.0 * (ru ** 1.38)) * sc
        rry = rrx * 0.60
        rop = math.sin(math.pi * ru) * 0.72
        ring_parts.append(
            f'<ellipse cx="{_fmt(lunge_cx)}" cy="{_fmt(lunge_cy)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
            f'fill="none" stroke="{GOLD_BRIGHT if r_idx % 2 == 0 else EMBER_WARM}" '
            f'stroke-width="{_fmt((2.8 + 4.8 * ru) * sc)}" stroke-dasharray="22 14" opacity="{rop:.3f}"/>'
        )

    # Giant foreshortened camera-facing King-Cobra hood offset right & downward so Ravana's face stays unobstructed!
    hood_scale = (0.72 + 0.54 * ext) * sc
    hood_cx = w * 0.65
    hood_cy = cy + (66.0 - 6.0 * ext) * sc
    front_hood = _front_cobra_hood_svg(hood_cx, hood_cy, scale=hood_scale, uid=u_id, phase=u)

    # Foreground sparks & glowing ember-gold dust motes
    sparks = []
    for k in range(16):
        ang = (k / 16.0) * 2.0 * math.pi + u * 1.6
        dist = (165.0 + 225.0 * _hash01(k, 113)) * sc
        sx = cx + math.cos(ang) * dist * 1.25
        sy = cy + math.sin(ang) * dist * 0.74
        col_s = IVORY if k % 3 == 0 else (GOLD_BRIGHT if k % 3 == 1 else EMBER_WARM)
        sparks.append(
            _star4_svg(sx, sy, (7.0 + 7.2 * _hash01(k, 127)) * sc, color=col_s, op=0.92, rot=k * 20.0)
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}</defs>'
        f'{backdrop_svg}'
        f'{"".join(speed_parts)}'
        f'{seal_svg}'
        f'{caster_svg}'
        f'{mist_svg}'
        f'{"".join(spiral_back)}'
        f'{"".join(ring_parts)}'
        f'{"".join(spiral_front)}'
        f'{front_hood}'
        f'{"".join(sparks)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 8. MAIN API 3: EXHIBITION CATALOG SHEET
# ---------------------------------------------------------------------------


def render_nagapasha_catalog_sheet(width: int = 1920, height: int = 1080) -> str:
    """Render a 6-panel warm storybook showcase sheet of the Celestial Nagapasha Weapon & FX System."""
    w = max(960, int(width))
    h = max(540, int(height))
    sc = min(w / 1920.0, h / 1080.0)
    u_id = _clean_uid(None, "ncat")

    header_h = 88.0 * sc
    pad = 24.0 * sc
    cols, rows = 3, 2
    cell_w = (w - pad * (cols + 1)) / cols
    cell_h = (h - header_h - pad * (rows + 1)) / rows
    cap_h = 34.0 * sc

    panels = [
        ("1. Invocation & Whirl (side, 0.15)", nagapasha_cast_and_bind_frame("varuna", "mahisha", 0.15, "side", 640, 360, uid=f"{u_id}_p1")),
        ("2. Living Serpent Lunge (side, 0.50)", nagapasha_cast_and_bind_frame("varuna", "mahisha", 0.50, "side", 640, 360, uid=f"{u_id}_p2")),
        ("3. Nagapasha Bandhana (side, 0.85)", nagapasha_cast_and_bind_frame("varuna", "mahisha", 0.85, "side", 640, 360, uid=f"{u_id}_p3")),
        ("4. Bandhana 3/4 Depth (3-4, 0.85)", nagapasha_cast_and_bind_frame("varuna", "mahisha", 0.85, "3-4", 640, 360, uid=f"{u_id}_p4")),
        ("5. Front Camera-Facing Lunge (ravana, 0.60)", front_nagapasha_lunge_frame("ravana", 0.60, 640, 360, uid=f"{u_id}_p5")),
    ]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<defs>{_CRAYON_FILTER_DEF}</defs>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_BG}"/>',
        f'<rect x="{_fmt(10 * sc)}" y="{_fmt(10 * sc)}" width="{_fmt(w - 20 * sc)}" height="{_fmt(h - 20 * sc)}" '
        f'rx="{_fmt(14 * sc)}" fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="{_fmt(3.2 * sc)}"/>',
        # Header banner
        f'<text x="{_fmt(w * 0.5)}" y="{_fmt(46 * sc)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(30 * sc)}" font-weight="bold" fill="{INK_WARM}">'
        f'CELESTIAL NAGAPASHA WEAPON &amp; FX CATALOG (Kit v{KIT_VERSION})</text>',
        f'<text x="{_fmt(w * 0.5)}" y="{_fmt(72 * sc)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(15 * sc)}" fill="{INK_EARTH}">'
        f'Warm Forest-Jade (#3b7858 / #28543d) • Antique Gold (#d49a38 / #f6d47a) • Vermilion (#c84228) • Warm Ivory (#faf2dc)</text>',
    ]

    for idx, (label, panel_svg) in enumerate(panels):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (cell_w + pad)
        y0 = header_h + pad + row * (cell_h + pad)
        img_h = cell_h - cap_h
        inner = _strip_outer_svg(panel_svg)
        parts.append(
            f'<rect x="{_fmt(x0)}" y="{_fmt(y0)}" width="{_fmt(cell_w)}" height="{_fmt(cell_h)}" '
            f'rx="{_fmt(10 * sc)}" fill="{PARCHMENT_AGED}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<svg x="{_fmt(x0 + 4 * sc)}" y="{_fmt(y0 + 4 * sc)}" width="{_fmt(cell_w - 8 * sc)}" '
            f'height="{_fmt(img_h - 4 * sc)}" viewBox="0 0 640 360" preserveAspectRatio="xMidYMid slice">'
            f'{inner}</svg>'
            f'<rect x="{_fmt(x0)}" y="{_fmt(y0 + img_h)}" width="{_fmt(cell_w)}" height="{_fmt(cap_h)}" '
            f'rx="{_fmt(6 * sc)}" fill="{INK_WARM}"/>'
            f'<text x="{_fmt(x0 + cell_w * 0.5)}" y="{_fmt(y0 + img_h + cap_h * 0.68)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(15 * sc)}" font-weight="bold" fill="{IVORY}">'
            f'{_xml_escape(label)}</text>'
        )

    # Panel 6: Celestial Nagapasha Prop Close-Up + Palette Swatches
    x6 = pad + 2 * (cell_w + pad)
    y6 = header_h + pad + 1 * (cell_h + pad)
    img_h6 = cell_h - cap_h
    try:
        import propslib
        prop_svg = propslib.nagapasha(None)
    except Exception:
        prop_svg = cobra_head_svg(0, -60, 0, 1.0, 1, f"{u_id}_p6h")

    swatches = [
        (JADE_MID, "Jade"),
        (JADE_DEEP, "Deep"),
        (GOLD_ANTIQUE, "Gold"),
        (GOLD_BRIGHT, "Mani"),
        (VERMILION, "Fang/Tongue"),
        (IVORY, "Ivory"),
        (INK_WARM, "Ink"),
    ]
    sw_parts = []
    sw_start_x = x6 + 22.0 * sc
    sw_y = y6 + img_h6 - 42.0 * sc
    sw_step = (cell_w - 44.0 * sc) / len(swatches)
    for si, (shx, sname) in enumerate(swatches):
        sx = sw_start_x + si * sw_step + sw_step * 0.5
        sw_parts.append(
            f'<circle cx="{_fmt(sx)}" cy="{_fmt(sw_y)}" r="{_fmt(13 * sc)}" '
            f'fill="{shx}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
            f'<text x="{_fmt(sx)}" y="{_fmt(sw_y + 26 * sc)}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="{_fmt(10.5 * sc)}" fill="{INK_WARM}">{_xml_escape(sname)}</text>'
        )

    parts.append(
        f'<rect x="{_fmt(x6)}" y="{_fmt(y6)}" width="{_fmt(cell_w)}" height="{_fmt(cell_h)}" '
        f'rx="{_fmt(10 * sc)}" fill="{IVORY}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}"/>'
        f'<g transform="translate({_fmt(x6 + cell_w * 0.50)},{_fmt(y6 + img_h6 * 0.62)}) scale({_fmt(1.18 * sc)})" '
        f'stroke="{INK_WARM}" stroke-linecap="round" stroke-linejoin="round">{prop_svg}</g>'
        f'{"".join(sw_parts)}'
        f'<rect x="{_fmt(x6)}" y="{_fmt(y6 + img_h6)}" width="{_fmt(cell_w)}" height="{_fmt(cap_h)}" '
        f'rx="{_fmt(6 * sc)}" fill="{INK_WARM}"/>'
        f'<text x="{_fmt(x6 + cell_w * 0.5)}" y="{_fmt(y6 + img_h6 + cap_h * 0.68)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(15 * sc)}" font-weight="bold" fill="{IVORY}">'
        f'6. Celestial Nagapasha Prop &amp; Crayon Palette</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


USAGE_NOTES = NAGAPASHA_USAGE_NOTES
