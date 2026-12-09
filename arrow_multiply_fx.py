#!/usr/bin/env python3
"""arrow_multiply_fx.py — Multiplying Arrows Mid-Flight Engine (Bana-Varsha / Astra-Vrishti).

Production SVG visual-effects and scene module for Kit v26.0.0
(`kit_v26.0.0_kinematic_motion_refined_studio`). Implements the iconic
Indian mythological *Bana-Varsha* (rain of arrows) and *Astra-Vrishti*
(celestial volley) mid-flight arrow multiplication in authentic 2.5D
warm-crayon storybook anime style with crisp **Double-Ring Multiplication Pulses**
(`1 -> 3` ring at `t=0.22`, `3 -> 15` ring at `t=0.38`), staggered parabolic
lead/trail arrow spacing, warm-crayon wind streaks, and full **3-View Parity**
(`"front"`, `"3/4"`, and `"side"`).

4-Phase Double-Ring Multiplication Lifecycle
--------------------------------------------
  1. Single Divine Launch   (`0.00 -> 0.22`):
     A single glowing divine arrow shoots out from `start_xy` with crisp
     feathered fletching, bow-release shock ring, and a warm-crayon speed trail.
  2. Primary Pulse Split    (`0.22 -> 0.38`):
     At `t=0.22`, the arrow pierces the primary sacred multiplication pulse ring
     (`1 -> 3`), splitting cleanly into 3 streaking arrows approaching the secondary ring.
  3. Secondary Pulse Volley (`0.38 -> 0.85`):
     At `t=0.38`, a larger secondary multiplication pulse ring (`3 -> 15`) erupts,
     fanning the full volley (`split_count`, clamped `3..35`) in staggered parabolic
     lead/trail echelons with sweeping warm-crayon wind streaks across `side`, `3/4`,
     and `front` views.
  4. Convergence & Impact   (`0.85 -> 1.00`):
     Leading arrows converge and strike near `target_xy` (or burst toward the
     camera plane in `front` view) with layered warm-crayon impact starbursts
     and shockwave rings while trailing ranks arrive.

3-View Perspective Parity (`ARROW_MULTIPLY_VIEWS`)
--------------------------------------------------
  - ``"side"``  : Classic v24.0.0 left-to-right fanned parabolic volley.
  - ``"3/4"``   : Diagonal 2.5D depth perspective — archer & target in 3/4 view
                  with an angled elliptical multiplication seal and an arrow swarm
                  scaling progressively larger from back-left to front-right.
  - ``"front"`` : Head-on radial *Bana-Varsha* starburst volley — front-facing
                  archer fires through a circular sacred mandala seal, splitting
                  into concentric radial rings of foreshortened glowing arrowheads
                  expanding toward the viewer with speed streaks.

5 Elemental Volley Styles (`ARROW_MULTIPLY_STYLES`)
---------------------------------------------------
  - ``"divine_gold"``   : Rama-Bana / Brahma-Bana golden sunlight volley
  - ``"agni_fire"``     : Agneyastra saffron-vermilion blazing arrows
  - ``"vayu_wind"``     : Vayavyastra sage-celadon gale spirals
  - ``"indra_thunder"`` : Indrastra cerulean-ochre crackling thunderbolts
  - ``"maya_shadow"``   : Asura Mayastra twilight-plum and wine illusion barbs

Public API
----------
  - ``ARROW_MULTIPLY_STYLES``
  - ``ARROW_MULTIPLY_VIEWS``
  - ``STYLE_PALETTES``
  - ``render_multiplying_arrows(..., view="side") -> str``
  - ``arrow_multiply_frame(..., view="side") -> str``
  - ``render_arrow_multiply_catalog_sheet(width=1920, height=1080, view="side") -> str``

Palette Policy
--------------
100% Shin-chan warm-crayon storybook palette hygiene: warm indigo/sepia ink,
warm parchment highlights, antique temple gold, saffron, vermilion, sage,
cerulean-indigo, and twilight-plum pigments only.
"""

from __future__ import annotations

import html
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

__version__ = "26.0.0"
KIT_VERSION = "26.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "ARROW_MULTIPLY_STYLES",
    "ARROW_MULTIPLY_VIEWS",
    "STYLE_PALETTES",
    "render_multiplying_arrows",
    "arrow_multiply_frame",
    "render_arrow_multiply_catalog_sheet",
]

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE TOKENS (100% palette_audit --strict-fx safe)
# ---------------------------------------------------------------------------

INK_INDIGO = "#2a1f45"        # Primary warm indigo crayon outline
INK_DEEP = "#1f1840"          # Deep warm figure outline
INK_PLUM = "#221638"          # Deep plum-indigo shadow ink
INK_SEPIA = "#2c1d12"         # Warm sepia-umber woodcut ink
INK_EARTH = "#7a4e2c"         # Warm earthy sepia accent
SHADOW_PLUM = "#5d4466"       # Cool-warm cast shadow

PARCHMENT_MAIN = "#f4ead6"    # Primary warm storybook paper
PARCHMENT_AGED = "#efe2c6"    # Secondary parchment ground
PARCHMENT_CREAM = "#efdcae"   # Warm card cream strip
PARCHMENT_IVORY = "#faf2dc"   # Soft ivory highlight
WARM_CREAM = "#fffaf0"        # Soft paper highlight
SOLAR_HALO = "#fffbe0"        # Brightest sunlit solar core
AURA_CREAM = "#fff4ca"        # Warm aura cream core
GOLD_GLINT = "#fff3c0"        # Warm gold specular glint

DIVINE_AMBER = "#ffe27a"      # Warm amber glow
BRIGHT_GOLD = "#e8c05c"       # Sunlit brass-gold highlight
TEMPLE_GOLD = "#e0b44a"       # Canonical temple gold
ANTIQUE_GOLD = "#c8a04a"      # Weathered antique gold
FOLK_OCHRE = "#c8962c"        # Folk ochre rules & accents
DEEP_GOLD = "#9c6b1c"         # Burnished deep gold

SAFFRON_WARM = "#e8a13a"      # Warm saffron energy
SACRED_FLAME = "#e87a24"      # Harmonized sacred fire orange
EMBER_VERMILION = "#d95c26"   # Harmonized deep fire orange
VERMILION_FLAME = "#c43c2e"   # Warm vermilion fire ribbon
TERRACOTTA = "#c94236"        # Warm terracotta fletching
CRIMSON_EMBER = "#b8323e"     # Asura crimson ember
KUMKUM_RED = "#8e2a22"        # Deep folk kumkum red

CELADON_SOFT = "#e6f0da"      # Soft noon horizon celadon
MEADOW_MOSS = "#a9c1a0"       # Muted wind-sage midtone
LEAF_LIGHT = "#769468"        # Soft sage wind ribbon
FOREST_LEAF = "#4a6a4a"       # Deep sage wind accent

MOON_BEAM = "#c8dcff"         # Warm moonlight storm highlight
VAJRA_CERULEAN = "#6a9ed6"    # Harmonized thunder-blue glow
ROYAL_INDIGO = "#2e3a6a"      # Deep royal indigo
DUSK_CLOUD = "#8ea4cc"        # Evening sky blue-slate
WARM_SILVER = "#c9cedc"       # Warm silver-steel highlight
IRON_DUSK = "#8f9ab0"         # Shaded iron shaft tone

ROSE_BLUSH = "#ebd0c8"        # Soft warm petal blush
ROSE_LOTUS = "#d97882"        # Warm rose-lotus ember
MIST_LILAC = "#9c7ca8"        # Twilight mist lilac
DEEP_WINE = "#6e2438"         # Deep wine illusion shade
TWILIGHT_PLUM = "#3b2a5a"     # Coiling twilight-plum maya smoke

BARK_UMBER = "#8a5a2c"        # Warm teak arrow shaft
DARK_WOOD = "#5c3722"         # Charred ironwood shaft
SANDSTONE = "#c9b492"         # Warm temple sandstone
CLAY_GROUND = "#b89568"       # Warm battlefield earth
CLAY_SHADE = "#967249"        # Shaded earth ridge
MORNING_PEACH = "#f9d6a0"     # Warm horizon glow
DUSK_CORAL = "#ed8b5a"        # Warm evening coral

# ---------------------------------------------------------------------------
# 2. CANONICAL STYLE & VIEW REGISTRIES
# ---------------------------------------------------------------------------

ARROW_MULTIPLY_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

_VIEW_ALIASES: Dict[str, str] = {
    "side": "side",
    "profile": "side",
    "lateral": "side",
    "3/4": "3/4",
    "3-4": "3/4",
    "3_4": "3/4",
    "three_quarter": "3/4",
    "three-quarter": "3/4",
    "threequarter": "3/4",
    "oblique": "3/4",
    "diagonal": "3/4",
    "front": "front",
    "frontal": "front",
    "head_on": "front",
    "head-on": "front",
    "forward": "front",
    "radial": "front",
}

ARROW_MULTIPLY_STYLES: Tuple[str, ...] = (
    "divine_gold",
    "agni_fire",
    "vayu_wind",
    "indra_thunder",
    "maya_shadow",
)

_STYLE_ALIASES: Dict[str, str] = {
    "divine_gold": "divine_gold",
    "divine": "divine_gold",
    "gold": "divine_gold",
    "rama": "divine_gold",
    "brahma": "divine_gold",
    "agni_fire": "agni_fire",
    "agni": "agni_fire",
    "fire": "agni_fire",
    "flame": "agni_fire",
    "agneyastra": "agni_fire",
    "vayu_wind": "vayu_wind",
    "vayu": "vayu_wind",
    "wind": "vayu_wind",
    "gale": "vayu_wind",
    "vayavyastra": "vayu_wind",
    "indra_thunder": "indra_thunder",
    "indra": "indra_thunder",
    "thunder": "indra_thunder",
    "vajra": "indra_thunder",
    "lightning": "indra_thunder",
    "indrastra": "indra_thunder",
    "maya_shadow": "maya_shadow",
    "maya": "maya_shadow",
    "shadow": "maya_shadow",
    "asura": "maya_shadow",
    "mayastra": "maya_shadow",
}

STYLE_PALETTES: Dict[str, Dict[str, str]] = {
    "divine_gold": {
        "core": SOLAR_HALO,
        "bright": DIVINE_AMBER,
        "mid": TEMPLE_GOLD,
        "deep": DEEP_GOLD,
        "trail": SAFFRON_WARM,
        "fletch": TERRACOTTA,
        "fletch_hi": PARCHMENT_MAIN,
        "shaft": BARK_UMBER,
        "collar": BRIGHT_GOLD,
        "ink": INK_INDIGO,
        "sky_top": PARCHMENT_IVORY,
        "sky_mid": PARCHMENT_MAIN,
        "sky_bot": MORNING_PEACH,
        "badge": TEMPLE_GOLD,
        "badge_text": INK_INDIGO,
        "label": "DIVINE GOLD",
        "subtitle": "Bana-Varsha · Solar Volley",
    },
    "agni_fire": {
        "core": AURA_CREAM,
        "bright": SAFFRON_WARM,
        "mid": SACRED_FLAME,
        "deep": VERMILION_FLAME,
        "trail": EMBER_VERMILION,
        "fletch": SACRED_FLAME,
        "fletch_hi": DIVINE_AMBER,
        "shaft": DARK_WOOD,
        "collar": TEMPLE_GOLD,
        "ink": INK_SEPIA,
        "sky_top": PARCHMENT_AGED,
        "sky_mid": MORNING_PEACH,
        "sky_bot": DUSK_CORAL,
        "badge": EMBER_VERMILION,
        "badge_text": PARCHMENT_IVORY,
        "label": "AGNI FIRE",
        "subtitle": "Agneyastra · Blazing Rain",
    },
    "vayu_wind": {
        "core": PARCHMENT_IVORY,
        "bright": CELADON_SOFT,
        "mid": MEADOW_MOSS,
        "deep": FOREST_LEAF,
        "trail": LEAF_LIGHT,
        "fletch": CELADON_SOFT,
        "fletch_hi": WARM_SILVER,
        "shaft": IRON_DUSK,
        "collar": WARM_SILVER,
        "ink": INK_INDIGO,
        "sky_top": CELADON_SOFT,
        "sky_mid": PARCHMENT_MAIN,
        "sky_bot": PARCHMENT_AGED,
        "badge": FOREST_LEAF,
        "badge_text": PARCHMENT_IVORY,
        "label": "VAYU WIND",
        "subtitle": "Vayavyastra · Gale Spirals",
    },
    "indra_thunder": {
        "core": SOLAR_HALO,
        "bright": MOON_BEAM,
        "mid": VAJRA_CERULEAN,
        "deep": ROYAL_INDIGO,
        "trail": BRIGHT_GOLD,
        "fletch": BRIGHT_GOLD,
        "fletch_hi": MOON_BEAM,
        "shaft": ROYAL_INDIGO,
        "collar": TEMPLE_GOLD,
        "ink": INK_DEEP,
        "sky_top": DUSK_CLOUD,
        "sky_mid": PARCHMENT_MAIN,
        "sky_bot": PARCHMENT_AGED,
        "badge": VAJRA_CERULEAN,
        "badge_text": INK_DEEP,
        "label": "INDRA THUNDER",
        "subtitle": "Indrastra · Vajra Bolts",
    },
    "maya_shadow": {
        "core": ROSE_BLUSH,
        "bright": ROSE_LOTUS,
        "mid": DEEP_WINE,
        "deep": TWILIGHT_PLUM,
        "trail": MIST_LILAC,
        "fletch": CRIMSON_EMBER,
        "fletch_hi": ROSE_LOTUS,
        "shaft": INK_PLUM,
        "collar": ROSE_LOTUS,
        "ink": INK_PLUM,
        "sky_top": MIST_LILAC,
        "sky_mid": PARCHMENT_AGED,
        "sky_bot": PARCHMENT_CREAM,
        "badge": DEEP_WINE,
        "badge_text": PARCHMENT_IVORY,
        "label": "MAYA SHADOW",
        "subtitle": "Mayastra · Illusion Barbs",
    },
}

# ---------------------------------------------------------------------------
# 3. NUMERIC SANITIZATION & GEOMETRY HELPERS
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "amf") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "amf") -> str:
    if uid is None:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _finite(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return float(default)
    if math.isnan(f) or math.isinf(f):
        return float(default)
    return f


def _clamp(val: float, lo: float, hi: float) -> float:
    return lo if val < lo else (hi if val > hi else float(val))


def _clamp01(val: float) -> float:
    return _clamp(val, 0.0, 1.0)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _ease_out(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) * (1.0 - u)


def _ease_inout(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(idx: float, seed: int = 17) -> float:
    v = math.sin(float(idx) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{v:.1f}"


def _norm_style(style: Optional[str]) -> str:
    if not style:
        return "divine_gold"
    key = str(style).strip().lower().replace("-", "_").replace(" ", "_")
    return _STYLE_ALIASES.get(key, "divine_gold")


def _norm_view(view: Optional[str]) -> str:
    if not view:
        return "side"
    key = str(view).strip().lower().replace(" ", "_")
    return _VIEW_ALIASES.get(key, "side")


def _quad_bezier(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    u = _clamp01(u)
    m = 1.0 - u
    x = m * m * p0[0] + 2.0 * m * u * p1[0] + u * u * p2[0]
    y = m * m * p0[1] + 2.0 * m * u * p1[1] + u * u * p2[1]
    return (x, y)


def _quad_bezier_tan(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    u = _clamp01(u)
    m = 1.0 - u
    dx = 2.0 * m * (p1[0] - p0[0]) + 2.0 * u * (p2[0] - p1[0])
    dy = 2.0 * m * (p1[1] - p0[1]) + 2.0 * u * (p2[1] - p1[1])
    return (dx, dy)


def _starburst_path(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 8,
    rot_deg: float = 0.0,
    seed: int = 11,
) -> str:
    pts: List[str] = []
    n = max(4, int(points))
    for i in range(n * 2):
        ang = math.radians(rot_deg + i * (180.0 / n))
        is_out = (i % 2 == 0)
        jitter = 0.86 + 0.28 * _hash01(i, seed)
        rad = (r_outer if is_out else r_inner) * jitter
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad
        pts.append(f"{'M' if i == 0 else 'L'}{_fmt(px)},{_fmt(py)}")
    pts.append("Z")
    return " ".join(pts)


# ---------------------------------------------------------------------------
# 4. SACRED MULTIPLICATION SEALS, ARROW GEOMETRY & ELEMENTAL FX BUILDERS
# ---------------------------------------------------------------------------


def _render_sacred_seal(
    cx: float,
    cy: float,
    flight_deg: float,
    radius: float,
    spin_deg: float,
    alpha: float,
    pal: Dict[str, str],
    style: str,
    uid: str,
    aspect_x: float = 0.42,
    tilt_deg: float = 0.0,
) -> str:
    """Render the mid-air foreshortened sacred multiplication yantra/mandala ring.

    `aspect_x = 0.42` yields the classic side-profile gate; `aspect_x = 0.66` with
    a slight `tilt_deg` yields the angled elliptical 3/4 multiplication seal.
    """
    if alpha <= 0.02 or radius <= 2.0:
        return ""

    rx = radius * _clamp(aspect_x, 0.25, 1.0)
    ry = radius
    rot_total = flight_deg + tilt_deg
    parts: List[str] = [
        f'<g class="arrow-multiply-seal" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(rot_total)})" '
        f'opacity="{_clamp01(alpha):.3f}">',
        # Soft luminous bloom behind gate
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx * 1.65)}" ry="{_fmt(ry * 1.28)}" '
        f'fill="url(#{uid}_seal_glow)" opacity="0.88"/>',
        # Outer dashed warm-crayon yantra ring
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx * 1.12)}" ry="{_fmt(ry * 1.12)}" '
        f'fill="none" stroke="{pal["mid"]}" stroke-width="{_fmt(max(1.8, radius * 0.048))}" '
        f'stroke-dasharray="{_fmt(radius * 0.18)} {_fmt(radius * 0.10)}" stroke-linecap="round"/>',
        # Main crisp hand-drawn seal ring
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
        f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(max(1.4, radius * 0.036))}" opacity="0.72"/>',
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx * 0.94)}" ry="{_fmt(ry * 0.94)}" '
        f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(max(1.6, radius * 0.042))}" opacity="0.92"/>',
        # Inner sacred ring
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx * 0.56)}" ry="{_fmt(ry * 0.56)}" '
        f'fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.2, radius * 0.030))}" '
        f'stroke-dasharray="{_fmt(radius * 0.12)} {_fmt(radius * 0.08)}"/>',
    ]

    # 8 rotating lotus-petal / diamond nodes around the foreshortened seal perimeter
    petal_n = 8
    for i in range(petal_n):
        ang = math.radians(spin_deg + i * (360.0 / petal_n))
        px = math.cos(ang) * rx
        py = math.sin(ang) * ry
        pr = max(2.2, radius * 0.075)
        col = pal["core"] if i % 2 == 0 else pal["bright"]
        parts.append(
            f'  <circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr)}" '
            f'fill="{col}" stroke="{pal["ink"]}" stroke-width="1.1"/>'
        )
        # Radial sacred spoke toward center
        ix = math.cos(ang) * rx * 0.56
        iy = math.sin(ang) * ry * 0.56
        parts.append(
            f'  <line x1="{_fmt(ix)}" y1="{_fmt(iy)}" x2="{_fmt(px)}" y2="{_fmt(py)}" '
            f'stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.0, radius * 0.022))}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )

    # Central bright split flash star
    star_d = _starburst_path(0.0, 0.0, radius * 0.44, radius * 0.14, points=6, rot_deg=spin_deg * 0.6, seed=29)
    parts.append(
        f'  <path d="{star_d}" fill="{pal["core"]}" stroke="{pal["mid"]}" '
        f'stroke-width="1.4" stroke-linejoin="round" opacity="0.92"/>'
    )

    # Elemental split sparks erupting forward from the seal
    for i in range(8):
        ang = math.radians(-58.0 + i * (116.0 / 7.0) + math.sin(spin_deg * 0.04 + i) * 5.0)
        r0 = radius * (0.35 + 0.15 * _hash01(i, 31))
        r1 = radius * (0.95 + 0.55 * _hash01(i, 37))
        sx0, sy0 = math.cos(ang) * r0 * 0.7, math.sin(ang) * r0
        sx1, sy1 = math.cos(ang) * r1 * 1.15, math.sin(ang) * r1
        if style == "indra_thunder":
            mx = (sx0 + sx1) * 0.5 + (6.0 if i % 2 == 0 else -6.0)
            my = (sy0 + sy1) * 0.5 + (-7.0 if i % 2 == 0 else 7.0)
            parts.append(
                f'  <polyline points="{_fmt(sx0)},{_fmt(sy0)} {_fmt(mx)},{_fmt(my)} {_fmt(sx1)},{_fmt(sy1)}" '
                f'fill="none" stroke="{pal["trail"]}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        else:
            parts.append(
                f'  <line x1="{_fmt(sx0)}" y1="{_fmt(sy0)}" x2="{_fmt(sx1)}" y2="{_fmt(sy1)}" '
                f'stroke="{pal["bright"] if i % 2 == 0 else pal["trail"]}" '
                f'stroke-width="{_fmt(max(1.3, radius * 0.032))}" stroke-linecap="round" opacity="0.86"/>'
            )
        parts.append(
            f'  <circle cx="{_fmt(sx1)}" cy="{_fmt(sy1)}" r="{_fmt(max(1.8, radius * 0.042))}" '
            f'fill="{pal["core"]}" opacity="0.90"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _render_front_mandala_seal(
    cx: float,
    cy: float,
    radius: float,
    spin_deg: float,
    alpha: float,
    pal: Dict[str, str],
    style: str,
    uid: str,
) -> str:
    """Render a full front-facing circular sacred Ashtadala yantra/mandala multiplication seal."""
    if alpha <= 0.02 or radius <= 3.0:
        return ""

    r = float(radius)
    parts: List[str] = [
        f'<g class="arrow-front-mandala" transform="translate({_fmt(cx)},{_fmt(cy)})" '
        f'opacity="{_clamp01(alpha):.3f}">',
        # Wide luminous aura bloom
        f'  <circle cx="0" cy="0" r="{_fmt(r * 1.48)}" fill="url(#{uid}_seal_glow)" opacity="0.90"/>',
        # Outer dashed sacred chakra halo
        f'  <circle cx="0" cy="0" r="{_fmt(r * 1.14)}" fill="none" stroke="{pal["mid"]}" '
        f'stroke-width="{_fmt(max(1.8, r * 0.044))}" '
        f'stroke-dasharray="{_fmt(r * 0.16)} {_fmt(r * 0.10)}" stroke-linecap="round" '
        f'transform="rotate({_fmt(spin_deg * 0.5)})"/>',
        # Main warm-indigo hand-inked mandala perimeter + core highlight
        f'  <circle cx="0" cy="0" r="{_fmt(r)}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(max(1.6, r * 0.036))}" opacity="0.72"/>',
        f'  <circle cx="0" cy="0" r="{_fmt(r * 0.94)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{_fmt(max(1.8, r * 0.042))}" opacity="0.92"/>',
    ]

    # Two rotated inscribed sacred yantra squares (8-point temple star geometry)
    sq_r = r * 0.72
    for sq_i, sq_rot in enumerate((spin_deg * 0.35, spin_deg * 0.35 + 45.0)):
        pts_sq: List[str] = []
        for k in range(4):
            a = math.radians(sq_rot + k * 90.0)
            pts_sq.append(f"{_fmt(math.cos(a) * sq_r)},{_fmt(math.sin(a) * sq_r)}")
        parts.append(
            f'  <polygon points="{" ".join(pts_sq)}" fill="none" '
            f'stroke="{pal["bright"] if sq_i == 0 else pal["trail"]}" '
            f'stroke-width="{_fmt(max(1.2, r * 0.026))}" stroke-linejoin="round" opacity="0.80"/>'
        )

    # Inner lotus circle
    parts.append(
        f'  <circle cx="0" cy="0" r="{_fmt(r * 0.52)}" fill="none" stroke="{pal["bright"]}" '
        f'stroke-width="{_fmt(max(1.3, r * 0.030))}" '
        f'stroke-dasharray="{_fmt(r * 0.10)} {_fmt(r * 0.07)}"/>'
    )

    # 8 lotus petals & perimeter nodes
    for i in range(8):
        ang = math.radians(spin_deg + i * 45.0)
        ang_l = math.radians(spin_deg + i * 45.0 - 14.0)
        ang_r = math.radians(spin_deg + i * 45.0 + 14.0)
        px = math.cos(ang) * r
        py = math.sin(ang) * r
        mx1, my1 = math.cos(ang_l) * r * 0.76, math.sin(ang_l) * r * 0.76
        mx2, my2 = math.cos(ang_r) * r * 0.76, math.sin(ang_r) * r * 0.76
        ix, iy = math.cos(ang) * r * 0.52, math.sin(ang) * r * 0.52
        parts.append(
            f'  <path d="M{_fmt(ix)},{_fmt(iy)} Q{_fmt(mx1)},{_fmt(my1)} {_fmt(px)},{_fmt(py)} '
            f'Q{_fmt(mx2)},{_fmt(my2)} {_fmt(ix)},{_fmt(iy)} Z" '
            f'fill="{pal["bright"] if i % 2 == 0 else pal["mid"]}" '
            f'stroke="{pal["ink"]}" stroke-width="1.0" opacity="0.46"/>'
        )
        pr = max(2.2, r * 0.068)
        parts.append(
            f'  <circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr)}" '
            f'fill="{pal["core"] if i % 2 == 0 else pal["bright"]}" '
            f'stroke="{pal["ink"]}" stroke-width="1.1"/>'
        )

    # Central starburst flash core
    star_d = _starburst_path(0.0, 0.0, r * 0.42, r * 0.14, points=8, rot_deg=-spin_deg * 0.7, seed=43)
    parts.append(
        f'  <path d="{star_d}" fill="{pal["core"]}" stroke="{pal["mid"]}" '
        f'stroke-width="1.4" stroke-linejoin="round" opacity="0.94"/>'
    )

    # Radial elemental sparks bursting outward around 360 deg
    for i in range(12):
        ang = math.radians(i * 30.0 + spin_deg * 0.25)
        r0 = r * (0.85 + 0.12 * _hash01(i, 53))
        r1 = r * (1.28 + 0.36 * _hash01(i, 59))
        x0, y0 = math.cos(ang) * r0, math.sin(ang) * r0
        x1, y1 = math.cos(ang) * r1, math.sin(ang) * r1
        if style == "indra_thunder":
            mid_ang = ang + (0.12 if i % 2 == 0 else -0.12)
            rm = (r0 + r1) * 0.52
            mx, my = math.cos(mid_ang) * rm, math.sin(mid_ang) * rm
            parts.append(
                f'  <polyline points="{_fmt(x0)},{_fmt(y0)} {_fmt(mx)},{_fmt(my)} {_fmt(x1)},{_fmt(y1)}" '
                f'fill="none" stroke="{pal["trail"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        else:
            parts.append(
                f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{pal["bright"] if i % 2 == 0 else pal["trail"]}" '
                f'stroke-width="{_fmt(max(1.3, r * 0.028))}" stroke-linecap="round" opacity="0.82"/>'
            )
        parts.append(
            f'  <circle cx="{_fmt(x1)}" cy="{_fmt(y1)}" r="{_fmt(max(1.7, r * 0.036))}" '
            f'fill="{pal["core"]}" opacity="0.88"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _render_arrow_trail(
    trail_pts: Sequence[Tuple[float, float]],
    pal: Dict[str, str],
    style: str,
    scale: float,
    alpha: float,
    seed: int,
) -> str:
    """Render curved warm-crayon speed streak and elemental motes behind an arrow."""
    if len(trail_pts) < 2 or alpha <= 0.02:
        return ""
    pts_str = " ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in trail_pts)
    parts: List[str] = [f'<g class="arrow-trail" opacity="{_clamp01(alpha):.3f}">']

    # Outer soft warm-crayon motion ribbon
    parts.append(
        f'  <polyline points="{pts_str}" fill="none" stroke="{pal["trail"]}" '
        f'stroke-width="{_fmt(max(1.6, 6.2 * scale))}" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="0.40"/>'
    )
    # Inner bright streak
    parts.append(
        f'  <polyline points="{pts_str}" fill="none" stroke="{pal["bright"]}" '
        f'stroke-width="{_fmt(max(1.0, 2.8 * scale))}" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="0.72"/>'
    )

    # Style-specific elemental accents along the trail
    if style == "indra_thunder" and len(trail_pts) >= 3:
        zig_pts: List[str] = []
        for idx, (px, py) in enumerate(trail_pts):
            jit = (1.0 if (idx + seed) % 2 == 0 else -1.0) * (5.5 * scale)
            zig_pts.append(f"{_fmt(px)},{_fmt(py + jit)}")
        parts.append(
            f'  <polyline points="{" ".join(zig_pts)}" fill="none" stroke="{pal["core"]}" '
            f'stroke-width="{_fmt(max(1.0, 1.8 * scale))}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.82"/>'
        )
    elif style == "vayu_wind" and len(trail_pts) >= 3:
        # Swirling wind dash arcs
        parts.append(
            f'  <polyline points="{pts_str}" fill="none" stroke="{pal["deep"]}" '
            f'stroke-width="{_fmt(max(1.0, 1.6 * scale))}" stroke-dasharray="{_fmt(10*scale)} {_fmt(7*scale)}" '
            f'stroke-linecap="round" opacity="0.58"/>'
        )
    elif style == "maya_shadow" and len(trail_pts) >= 3:
        for idx in range(1, len(trail_pts), 2):
            px, py = trail_pts[idx]
            rx = (6.5 + 3.0 * _hash01(idx, seed)) * scale
            ry = (3.4 + 1.8 * _hash01(idx, seed + 3)) * scale
            parts.append(
                f'  <ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="{pal["deep"]}" opacity="0.34"/>'
            )

    # Trailing elemental motes / sparks
    mote_n = min(4, len(trail_pts) - 1)
    for m_i in range(mote_n):
        px, py = trail_pts[m_i]
        ox = (_hash01(m_i, seed + 13) - 0.5) * 14.0 * scale
        oy = (_hash01(m_i, seed + 19) - 0.5) * 14.0 * scale
        mr = (1.6 + 2.0 * _hash01(m_i, seed + 23)) * scale
        m_col = pal["core"] if m_i % 2 == 0 else pal["bright"]
        parts.append(
            f'  <circle cx="{_fmt(px + ox)}" cy="{_fmt(py + oy)}" r="{_fmt(mr)}" '
            f'fill="{m_col}" opacity="{0.50 + 0.35 * (m_i / max(1, mote_n)):.2f}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _render_single_arrow(
    x: float,
    y: float,
    angle_deg: float,
    length: float,
    pal: Dict[str, str],
    style: str,
    scale: float,
    alpha: float,
    uid: str,
    is_hero: bool = False,
) -> str:
    """Render a crisp 2.5D hand-drawn divine arrow with feathered fletching and glowing tip."""
    if alpha <= 0.02:
        return ""

    L = max(32.0, length * scale)
    tail_x = -L * 0.60
    tip_x = L * 0.40
    shaft_h = max(1.8, (3.6 if is_hero else 2.8) * scale)
    head_len = max(12.0, L * 0.25)
    head_w = max(4.6, (7.6 if is_hero else 6.0) * scale)
    fletch_len = max(12.0, L * 0.24)
    fletch_w = max(5.0, (8.8 if is_hero else 7.0) * scale)
    sw_ink = max(0.9, (1.7 if is_hero else 1.25) * scale)

    parts: List[str] = [
        f'<g class="divine-arrow" transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(angle_deg)})" '
        f'opacity="{_clamp01(alpha):.3f}">',
        # Glowing aura ellipse behind the arrowhead
        f'  <ellipse cx="{_fmt(tip_x - head_len * 0.35)}" cy="0" '
        f'rx="{_fmt(head_len * 1.15)}" ry="{_fmt(head_w * 1.75)}" '
        f'fill="url(#{uid}_tip_glow)" opacity="{0.92 if is_hero else 0.78:.2f}"/>',
        # Upper & lower crisp feathered fletching vanes
        f'  <path d="M{_fmt(tail_x + 2.0)},{_fmt(-shaft_h * 0.45)} '
        f'L{_fmt(tail_x - fletch_len * 0.22)},{_fmt(-fletch_w)} '
        f'L{_fmt(tail_x + fletch_len * 0.58)},{_fmt(-fletch_w * 0.82)} '
        f'L{_fmt(tail_x + fletch_len)},{_fmt(-shaft_h * 0.45)} Z" '
        f'fill="{pal["fletch"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink)}" stroke-linejoin="round"/>',
        f'  <path d="M{_fmt(tail_x + 2.0)},{_fmt(shaft_h * 0.45)} '
        f'L{_fmt(tail_x - fletch_len * 0.22)},{_fmt(fletch_w)} '
        f'L{_fmt(tail_x + fletch_len * 0.58)},{_fmt(fletch_w * 0.82)} '
        f'L{_fmt(tail_x + fletch_len)},{_fmt(shaft_h * 0.45)} Z" '
        f'fill="{pal["fletch"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink)}" stroke-linejoin="round"/>',
        # Fletching feather highlight ribs
        f'  <line x1="{_fmt(tail_x + 2.0)}" y1="{_fmt(-shaft_h * 0.9)}" '
        f'x2="{_fmt(tail_x + fletch_len * 0.52)}" y2="{_fmt(-fletch_w * 0.68)}" '
        f'stroke="{pal["fletch_hi"]}" stroke-width="{_fmt(max(0.8, 1.3 * scale))}" stroke-linecap="round"/>',
        f'  <line x1="{_fmt(tail_x + 2.0)}" y1="{_fmt(shaft_h * 0.9)}" '
        f'x2="{_fmt(tail_x + fletch_len * 0.52)}" y2="{_fmt(fletch_w * 0.68)}" '
        f'stroke="{pal["fletch_hi"]}" stroke-width="{_fmt(max(0.8, 1.3 * scale))}" stroke-linecap="round"/>',
        # Arrow shaft body + specular highlight
        f'  <rect x="{_fmt(tail_x)}" y="{_fmt(-shaft_h * 0.5)}" '
        f'width="{_fmt(L - head_len * 0.72)}" height="{_fmt(shaft_h)}" rx="{_fmt(shaft_h * 0.45)}" '
        f'fill="{pal["shaft"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink)}"/>',
        f'  <line x1="{_fmt(tail_x + fletch_len * 0.9)}" y1="{_fmt(-shaft_h * 0.16)}" '
        f'x2="{_fmt(tip_x - head_len * 0.82)}" y2="{_fmt(-shaft_h * 0.16)}" '
        f'stroke="{pal["bright"]}" stroke-width="{_fmt(max(0.7, 1.1 * scale))}" stroke-linecap="round" opacity="0.80"/>',
        # Ornate metallic binding collars
        f'  <rect x="{_fmt(tail_x + fletch_len - 1.5)}" y="{_fmt(-shaft_h * 0.78)}" '
        f'width="{_fmt(max(2.6, 4.2 * scale))}" height="{_fmt(shaft_h * 1.56)}" rx="1.2" '
        f'fill="{pal["collar"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.75)}"/>',
        f'  <rect x="{_fmt(tip_x - head_len * 1.05)}" y="{_fmt(-shaft_h * 0.82)}" '
        f'width="{_fmt(max(3.0, 4.8 * scale))}" height="{_fmt(shaft_h * 1.64)}" rx="1.2" '
        f'fill="{pal["collar"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.75)}"/>',
        # Sculpted leaf/diamond divine arrowhead
        f'  <path d="M{_fmt(tip_x)},0 '
        f'L{_fmt(tip_x - head_len * 0.78)},{_fmt(-head_w)} '
        f'L{_fmt(tip_x - head_len * 0.56)},0 '
        f'L{_fmt(tip_x - head_len * 0.78)},{_fmt(head_w)} Z" '
        f'fill="{pal["mid"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink)}" stroke-linejoin="round"/>',
        # Glowing arrowhead core ridge
        f'  <path d="M{_fmt(tip_x - 1.5)},0 '
        f'L{_fmt(tip_x - head_len * 0.62)},{_fmt(-head_w * 0.45)} '
        f'L{_fmt(tip_x - head_len * 0.46)},0 '
        f'L{_fmt(tip_x - head_len * 0.62)},{_fmt(head_w * 0.45)} Z" '
        f'fill="{pal["core"]}" opacity="0.94"/>',
    ]

    # Subtle style-specific elemental flourish on tip
    if style == "agni_fire":
        parts.append(
            f'  <path d="M{_fmt(tip_x + 2.0)},0 Q{_fmt(tip_x - head_len * 0.4)},{_fmt(-head_w * 1.5)} '
            f'{_fmt(tip_x - head_len * 1.15)},{_fmt(-head_w * 0.55)}" '
            f'fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.0, 1.8 * scale))}" stroke-linecap="round"/>'
        )
    elif style == "vayu_wind":
        parts.append(
            f'  <ellipse cx="{_fmt(tip_x - head_len * 0.45)}" cy="0" '
            f'rx="{_fmt(head_len * 0.25)}" ry="{_fmt(head_w * 1.25)}" '
            f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(max(0.9, 1.4 * scale))}" opacity="0.80"/>'
        )
    elif style == "indra_thunder":
        parts.append(
            f'  <polyline points="{_fmt(tip_x - head_len)},{_fmt(-head_w * 0.9)} '
            f'{_fmt(tip_x - head_len * 0.5)},{_fmt(-head_w * 1.4)} '
            f'{_fmt(tip_x - head_len * 0.15)},{_fmt(-head_w * 0.35)}" '
            f'fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.0, 1.6 * scale))}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif style == "maya_shadow":
        parts.append(
            f'  <path d="M{_fmt(tip_x - head_len * 0.4)},{_fmt(-head_w * 0.9)} '
            f'Q{_fmt(tip_x - head_len * 1.2)},{_fmt(-head_w * 1.3)} '
            f'{_fmt(tip_x - head_len * 1.7)},{_fmt(-head_w * 0.2)}" '
            f'fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.0, 1.6 * scale))}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _render_front_foreshortened_arrow(
    x: float,
    y: float,
    radial_deg: float,
    origin_xy: Tuple[float, float],
    pal: Dict[str, str],
    style: str,
    scale: float,
    alpha: float,
    uid: str,
    is_hero: bool = False,
    seed: int = 17,
) -> str:
    """Render a dramatic foreshortened head-on arrow surging toward the viewer.

    Includes a radial perspective speed streak from `origin_xy`, receding
    foreshortened cross-fletching, compact foreshortened shaft, and a bold
    glowing 3D arrowhead pointing outward/forward toward the camera.
    """
    if alpha <= 0.02:
        return ""

    ox, oy = origin_xy
    dist_o = math.hypot(x - ox, y - oy)
    parts: List[str] = [f'<g class="front-foreshortened-arrow" opacity="{_clamp01(alpha):.3f}">']

    # 1. Radial perspective speed streak receding back toward the sacred mandala
    if dist_o > 8.0:
        t_tail = _clamp(0.22 + 0.28 * _hash01(seed, 19), 0.18, 0.52)
        tx0 = _lerp(ox, x, t_tail)
        ty0 = _lerp(oy, y, t_tail)
        mx = _lerp(tx0, x, 0.55)
        my = _lerp(ty0, y, 0.55)
        perp_x = -(y - oy) / max(1.0, dist_o)
        perp_y = (x - ox) / max(1.0, dist_o)
        w_tip = max(2.0, (5.8 if is_hero else 4.2) * scale)
        # Tapered speed wedge pointing back to origin
        parts.append(
            f'  <path d="M{_fmt(tx0)},{_fmt(ty0)} '
            f'L{_fmt(x + perp_x * w_tip)},{_fmt(y + perp_y * w_tip)} '
            f'L{_fmt(x - perp_x * w_tip)},{_fmt(y - perp_y * w_tip)} Z" '
            f'fill="{pal["trail"]}" opacity="0.34"/>'
        )
        parts.append(
            f'  <line x1="{_fmt(tx0)}" y1="{_fmt(ty0)}" x2="{_fmt(x)}" y2="{_fmt(y)}" '
            f'stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.2, 2.6 * scale))}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )
        if style == "indra_thunder":
            jit = (6.0 if seed % 2 == 0 else -6.0) * scale
            parts.append(
                f'  <polyline points="{_fmt(tx0)},{_fmt(ty0)} '
                f'{_fmt(mx + perp_x * jit)},{_fmt(my + perp_y * jit)} {_fmt(x)},{_fmt(y)}" '
                f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(max(1.1, 1.9 * scale))}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>'
            )
        elif style == "vayu_wind":
            parts.append(
                f'  <line x1="{_fmt(tx0)}" y1="{_fmt(ty0)}" x2="{_fmt(x)}" y2="{_fmt(y)}" '
                f'stroke="{pal["deep"]}" stroke-width="{_fmt(max(1.0, 1.7 * scale))}" '
                f'stroke-dasharray="{_fmt(9 * scale)} {_fmt(6 * scale)}" stroke-linecap="round" opacity="0.62"/>'
            )
        elif style == "maya_shadow":
            parts.append(
                f'  <ellipse cx="{_fmt(mx)}" cy="{_fmt(my)}" rx="{_fmt(7.5 * scale)}" ry="{_fmt(4.2 * scale)}" '
                f'fill="{pal["deep"]}" opacity="0.38"/>'
            )
        # Trailing elemental spark mote
        parts.append(
            f'  <circle cx="{_fmt(mx + perp_x * 4.5 * scale)}" cy="{_fmt(my + perp_y * 4.5 * scale)}" '
            f'r="{_fmt(max(1.4, 2.2 * scale))}" fill="{pal["core"]}" opacity="0.82"/>'
        )

    # 2. Foreshortened arrow body oriented radially outward (0 deg = along radial_deg)
    shaft_len = max(10.0, (24.0 if is_hero else 18.0) * scale)
    head_r = max(8.5, (16.5 if is_hero else 12.6) * scale)
    head_w = max(6.8, (13.2 if is_hero else 10.2) * scale)
    fletch_r = max(7.0, (13.5 if is_hero else 10.5) * scale)
    sw_ink = max(1.0, (1.9 if is_hero else 1.45) * scale)

    parts.append(f'  <g transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(radial_deg)})">')
    # Luminous head-on glow aura
    parts.append(
        f'    <circle cx="{_fmt(head_r * 0.12)}" cy="0" r="{_fmt(head_r * 1.55)}" '
        f'fill="url(#{uid}_tip_glow)" opacity="{0.94 if is_hero else 0.82:.2f}"/>'
    )
    # Foreshortened feathered cross-fletching peeking behind shaft
    fx = -shaft_len
    parts.append(
        f'    <path d="M{_fmt(fx)},0 L{_fmt(fx - fletch_r * 0.55)},{_fmt(-fletch_r)} '
        f'L{_fmt(fx + fletch_r * 0.45)},{_fmt(-fletch_r * 0.58)} Z" '
        f'fill="{pal["fletch"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.85)}" stroke-linejoin="round"/>'
    )
    parts.append(
        f'    <path d="M{_fmt(fx)},0 L{_fmt(fx - fletch_r * 0.55)},{_fmt(fletch_r)} '
        f'L{_fmt(fx + fletch_r * 0.45)},{_fmt(fletch_r * 0.58)} Z" '
        f'fill="{pal["fletch"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.85)}" stroke-linejoin="round"/>'
    )
    # Short foreshortened wooden/metallic shaft tapering back
    parts.append(
        f'    <path d="M{_fmt(fx)},{_fmt(-2.0 * scale)} L0,{_fmt(-3.6 * scale)} '
        f'L0,{_fmt(3.6 * scale)} L{_fmt(fx)},{_fmt(2.0 * scale)} Z" '
        f'fill="{pal["shaft"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.85)}" stroke-linejoin="round"/>'
    )
    # Metallic binding collar ring seen nearly head-on
    parts.append(
        f'    <ellipse cx="{_fmt(-head_r * 0.25)}" cy="0" rx="{_fmt(3.4 * scale)}" ry="{_fmt(5.4 * scale)}" '
        f'fill="{pal["collar"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink * 0.80)}"/>'
    )
    # Bold foreshortened 3D diamond/tri-blade arrowhead surging toward viewer
    parts.append(
        f'    <path d="M{_fmt(head_r)},0 '
        f'L{_fmt(-head_r * 0.32)},{_fmt(-head_w)} '
        f'L{_fmt(-head_r * 0.08)},0 '
        f'L{_fmt(-head_r * 0.32)},{_fmt(head_w)} Z" '
        f'fill="{pal["mid"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(sw_ink)}" stroke-linejoin="round"/>'
    )
    # Bright faceted ridge & glowing point core
    parts.append(
        f'    <path d="M{_fmt(head_r * 0.86)},0 '
        f'L{_fmt(-head_r * 0.16)},{_fmt(-head_w * 0.50)} '
        f'L{_fmt(head_r * 0.08)},0 '
        f'L{_fmt(-head_r * 0.16)},{_fmt(head_w * 0.50)} Z" '
        f'fill="{pal["core"]}" opacity="0.96"/>'
    )
    parts.append(
        f'    <circle cx="{_fmt(head_r * 0.52)}" cy="0" r="{_fmt(max(1.8, 3.0 * scale))}" '
        f'fill="{pal["core"]}" opacity="0.95"/>'
    )

    # Subtle elemental ring / spark around foreshortened tip
    if style == "agni_fire":
        parts.append(
            f'    <circle cx="0" cy="0" r="{_fmt(head_w * 1.08)}" fill="none" '
            f'stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.0, 1.8 * scale))}" '
            f'stroke-dasharray="{_fmt(6 * scale)} {_fmt(5 * scale)}" opacity="0.80"/>'
        )
    elif style == "vayu_wind":
        parts.append(
            f'    <ellipse cx="0" cy="0" rx="{_fmt(head_r * 0.72)}" ry="{_fmt(head_w * 1.18)}" '
            f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(max(1.0, 1.6 * scale))}" opacity="0.82"/>'
        )
    elif style == "indra_thunder":
        parts.append(
            f'    <polyline points="{_fmt(-head_r * 0.4)},{_fmt(-head_w * 1.15)} '
            f'{_fmt(head_r * 0.35)},{_fmt(-head_w * 0.75)} {_fmt(head_r * 0.85)},0" '
            f'fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.1, 1.8 * scale))}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif style == "maya_shadow":
        parts.append(
            f'    <circle cx="{_fmt(-head_r * 0.2)}" cy="0" r="{_fmt(head_w * 1.05)}" '
            f'fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.0, 1.7 * scale))}" opacity="0.72"/>'
        )

    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


def _render_impact_burst(
    cx: float,
    cy: float,
    u_imp: float,
    pal: Dict[str, str],
    style: str,
    scale: float,
    uid: str,
    seed: int = 41,
) -> str:
    """Render a warm-crayon convergence impact burst near target_xy."""
    u = _clamp01(u_imp)
    if u <= 0.01:
        return ""
    env = math.sin(u * math.pi * 0.88) * (1.0 - 0.25 * u)
    r_core = (22.0 + 38.0 * _ease_out(u)) * scale
    r_ring = (18.0 + 68.0 * _ease_out(u)) * scale
    alpha = _clamp01(0.35 + 0.65 * env)

    parts: List[str] = [
        f'<g class="arrow-impact-burst" transform="translate({_fmt(cx)},{_fmt(cy)})" opacity="{alpha:.3f}">',
        f'  <circle cx="0" cy="0" r="{_fmt(r_core * 1.35)}" fill="url(#{uid}_seal_glow)" opacity="0.82"/>',
        f'  <circle cx="0" cy="0" r="{_fmt(r_ring)}" fill="none" stroke="{pal["mid"]}" '
        f'stroke-width="{_fmt(max(1.4, 3.6 * scale * (1.0 - 0.5 * u)))}" '
        f'stroke-dasharray="{_fmt(14 * scale)} {_fmt(8 * scale)}" opacity="{0.82 * (1.0 - 0.4 * u):.2f}"/>',
    ]

    star_d = _starburst_path(0.0, 0.0, r_core, r_core * 0.34, points=8, rot_deg=seed * 7.0 + u * 25.0, seed=seed)
    parts.append(
        f'  <path d="{star_d}" fill="{pal["bright"]}" stroke="{pal["deep"]}" '
        f'stroke-width="{_fmt(max(1.2, 2.0 * scale))}" stroke-linejoin="round" opacity="0.92"/>'
    )
    inner_star = _starburst_path(0.0, 0.0, r_core * 0.56, r_core * 0.20, points=6, rot_deg=seed * 11.0, seed=seed + 5)
    parts.append(
        f'  <path d="{inner_star}" fill="{pal["core"]}" opacity="0.96"/>'
    )

    # Flying impact splinters & elemental sparks
    for i in range(6):
        ang = math.radians(i * 60.0 + _hash01(i, seed) * 35.0)
        d0 = r_core * 0.65
        d1 = r_ring * (0.92 + 0.35 * _hash01(i, seed + 7))
        x0, y0 = math.cos(ang) * d0, math.sin(ang) * d0
        x1, y1 = math.cos(ang) * d1, math.sin(ang) * d1
        parts.append(
            f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{pal["trail"] if i % 2 == 0 else pal["core"]}" '
            f'stroke-width="{_fmt(max(1.1, 2.2 * scale))}" stroke-linecap="round"/>'
        )
        parts.append(
            f'  <circle cx="{_fmt(x1)}" cy="{_fmt(y1)}" r="{_fmt(max(1.6, 2.8 * scale))}" '
            f'fill="{pal["core"]}"/>'
        )

    if style == "indra_thunder":
        # Mini crackling bolt arcs around impact
        for i in range(3):
            ang = math.radians(i * 120.0 + 25.0)
            p1x, p1y = math.cos(ang) * r_core * 0.7, math.sin(ang) * r_core * 0.7
            p2x, p2y = math.cos(ang + 0.25) * r_ring * 0.85, math.sin(ang + 0.25) * r_ring * 0.85
            p3x, p3y = math.cos(ang - 0.12) * r_ring * 1.18, math.sin(ang - 0.12) * r_ring * 1.18
            parts.append(
                f'  <polyline points="{_fmt(p1x)},{_fmt(p1y)} {_fmt(p2x)},{_fmt(p2y)} {_fmt(p3x)},{_fmt(p3y)}" '
                f'fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.2, 2.1 * scale))}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )

    parts.append("</g>")
    return "\n".join(parts)


def _render_multiplication_pulse_ring(
    cx: float,
    cy: float,
    flight_deg: float,
    base_radius: float,
    pulse_u: float,
    pal: Dict[str, str],
    style: str,
    uid: str,
    ring_kind: str = "primary-1-to-3",
    view: str = "side",
    aspect_x: float = 0.42,
    tilt_deg: float = 0.0,
) -> str:
    """Render a crisp double-layered expanding multiplication pulse ring (`1->3` at t=0.22 or `3->15` at t=0.38)."""
    u = _clamp01(pulse_u)
    if u <= 0.001 or u >= 0.999 or base_radius <= 2.0:
        return ""

    vw = _norm_view(view)
    u_e = _ease_out(u)
    alpha = _clamp01(math.sin(min(1.0, u * 1.12) * math.pi * 0.85) * (1.0 - 0.35 * u))
    if alpha <= 0.02:
        return ""

    r_outer = base_radius * (0.72 + 0.92 * u_e)
    r_inner = base_radius * (0.52 + 0.64 * u_e)
    sw_main = max(1.4, base_radius * 0.055 * (1.0 - 0.45 * u))
    sw_inner = max(1.0, base_radius * 0.032 * (1.0 - 0.35 * u))
    is_sec = ring_kind == "secondary-3-to-15"
    tick_n = 12 if is_sec else 8

    if vw == "front":
        parts: List[str] = [
            f'<g class="arrow-multiply-pulse-ring" data-pulse-ring="{ring_kind}" data-view="front" '
            f'transform="translate({_fmt(cx)},{_fmt(cy)})" opacity="{alpha:.3f}">',
            f'  <circle cx="0" cy="0" r="{_fmt(r_outer)}" fill="none" stroke="{pal["ink"]}" '
            f'stroke-width="{_fmt(sw_main + 1.3)}" opacity="0.52"/>',
            f'  <circle cx="0" cy="0" r="{_fmt(r_outer)}" fill="none" stroke="{pal["mid"] if is_sec else pal["bright"]}" '
            f'stroke-width="{_fmt(sw_main)}" stroke-dasharray="{_fmt(r_outer * 0.16)} {_fmt(r_outer * 0.09)}" '
            f'stroke-linecap="round"/>',
            f'  <circle cx="0" cy="0" r="{_fmt(r_inner)}" fill="none" stroke="{pal["core"]}" '
            f'stroke-width="{_fmt(sw_inner)}" opacity="0.94"/>',
        ]
        for k in range(tick_n):
            ang = math.radians(k * (360.0 / tick_n) + u * 28.0)
            x0, y0 = math.cos(ang) * (r_inner * 0.96), math.sin(ang) * (r_inner * 0.96)
            x1, y1 = math.cos(ang) * (r_outer * 1.14), math.sin(ang) * (r_outer * 1.14)
            parts.append(
                f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{pal["core"] if k % 2 == 0 else pal["trail"]}" '
                f'stroke-width="{_fmt(max(1.1, sw_inner))}" stroke-linecap="round"/>'
            )
        parts.append("</g>")
        return "\n".join(parts)

    rx_o = r_outer * _clamp(aspect_x, 0.28, 0.85)
    ry_o = r_outer
    rx_i = r_inner * _clamp(aspect_x, 0.28, 0.85)
    ry_i = r_inner
    rot_tot = flight_deg + tilt_deg
    parts = [
        f'<g class="arrow-multiply-pulse-ring" data-pulse-ring="{ring_kind}" data-view="{vw}" '
        f'transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(rot_tot)})" opacity="{alpha:.3f}">',
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx_o)}" ry="{_fmt(ry_o)}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(sw_main + 1.2)}" opacity="0.50"/>',
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx_o)}" ry="{_fmt(ry_o)}" fill="none" '
        f'stroke="{pal["mid"] if is_sec else pal["bright"]}" stroke-width="{_fmt(sw_main)}" '
        f'stroke-dasharray="{_fmt(ry_o * 0.17)} {_fmt(ry_o * 0.10)}" stroke-linecap="round"/>',
        f'  <ellipse cx="0" cy="0" rx="{_fmt(rx_i)}" ry="{_fmt(ry_i)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{_fmt(sw_inner)}" opacity="0.94"/>',
    ]
    for k in range(tick_n):
        ang = math.radians(k * (360.0 / tick_n) + u * 24.0)
        x0, y0 = math.cos(ang) * rx_i, math.sin(ang) * ry_i
        x1, y1 = math.cos(ang) * (rx_o * 1.15), math.sin(ang) * (ry_o * 1.15)
        parts.append(
            f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{pal["core"] if k % 2 == 0 else pal["trail"]}" '
            f'stroke-width="{_fmt(max(1.0, sw_inner))}" stroke-linecap="round" opacity="0.88"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _render_crayon_wind_streaks(
    p0: Tuple[float, float],
    p2: Tuple[float, float],
    nx: float,
    ny: float,
    max_loft: float,
    u_prog: float,
    pal: Dict[str, str],
    scale: float,
    view: str = "side",
) -> str:
    """Render sweeping hand-drawn warm-crayon wind streaks framing the arrow volley across all 3 views."""
    u = _clamp01(u_prog)
    if u <= 0.02:
        return ""
    vw = _norm_view(view)
    alpha = _clamp01(0.58 * math.sin(min(1.0, u * 1.15) * math.pi * 0.88) + 0.18)
    parts: List[str] = [f'<g class="arrow-wind-streaks" data-view="{vw}" opacity="{alpha:.3f}">']

    if vw == "front":
        cx, cy = p0
        r_reach = max(60.0, max_loft)
        # Radial foreshortened warm-crayon wind rush lines + slipstream curl arcs
        for i in range(10):
            ang = math.radians(i * 36.0 + 14.0 + u * 8.0)
            r0 = r_reach * (0.18 + 0.22 * _hash01(i, 401)) * (0.45 + 0.55 * u)
            r1 = r_reach * (0.64 + 0.34 * _hash01(i, 409)) * (0.50 + 0.52 * u)
            x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
            x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
            parts.append(
                f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{PARCHMENT_IVORY if i % 2 == 0 else pal["bright"]}" '
                f'stroke-width="{_fmt(max(1.1, (1.8 + 1.2 * (i % 2)) * scale))}" '
                f'stroke-dasharray="{_fmt(14 * scale)} {_fmt(8 * scale)}" stroke-linecap="round" opacity="0.72"/>'
            )
        # Concentric wind-slipstream curl arcs
        for k in range(3):
            r_arc = r_reach * (0.36 + 0.24 * k) * (0.52 + 0.50 * u)
            a_s = math.radians(k * 115.0 + 20.0 + u * 25.0)
            a_e = a_s + math.radians(62.0)
            ax0, ay0 = cx + math.cos(a_s) * r_arc, cy + math.sin(a_s) * r_arc
            ax1, ay1 = cx + math.cos(a_e) * r_arc, cy + math.sin(a_e) * r_arc
            am = (a_s + a_e) * 0.5
            mx, my = cx + math.cos(am) * (r_arc * 1.12), cy + math.sin(am) * (r_arc * 1.12)
            parts.append(
                f'  <path d="M{_fmt(ax0)},{_fmt(ay0)} Q{_fmt(mx)},{_fmt(my)} {_fmt(ax1)},{_fmt(ay1)}" '
                f'fill="none" stroke="{pal["trail"] if k % 2 == 0 else PARCHMENT_IVORY}" '
                f'stroke-width="{_fmt(max(1.2, 2.2 * scale))}" stroke-linecap="round" opacity="0.64"/>'
            )
        parts.append("</g>")
        return "\n".join(parts)

    # Side & 3/4 sweeping curved parabolic wind ribbons
    lane_specs = (-1.05, -0.58, 0.0, 0.56, 1.02)
    for idx, lane_f in enumerate(lane_specs):
        u_head = _clamp01(0.18 + 0.82 * u - abs(lane_f) * 0.08)
        u_tail = max(0.0, u_head - (0.34 + 0.08 * (1.0 - abs(lane_f))))
        if u_head - u_tail < 0.05:
            continue
        mid_x = _lerp(p0[0], p2[0], 0.48) + nx * (max_loft * lane_f + max_loft * 0.14)
        mid_y = _lerp(p0[1], p2[1], 0.48) + ny * (max_loft * lane_f + max_loft * 0.14)
        ctrl = (mid_x, mid_y)
        pts = [_quad_bezier(p0, ctrl, p2, _lerp(u_tail, u_head, k / 5.0)) for k in range(6)]
        d_str = "M" + " L".join(f"{_fmt(px)},{_fmt(py)}" for px, py in pts)
        depth_w = (1.0 + 0.35 * max(0.0, lane_f)) if vw == "3/4" else 1.0
        sw_base = max(1.1, (2.4 if idx % 2 == 0 else 1.7) * scale * depth_w)
        col = PARCHMENT_IVORY if idx % 2 == 0 else pal["bright"]
        parts.append(
            f'  <path d="{d_str}" fill="none" stroke="{col}" stroke-width="{_fmt(sw_base)}" '
            f'stroke-dasharray="{_fmt(18 * scale)} {_fmt(9 * scale)}" stroke-linecap="round" opacity="0.72"/>'
        )
        parts.append(
            f'  <path d="{d_str}" fill="none" stroke="{pal["trail"]}" stroke-width="{_fmt(max(0.8, sw_base * 0.55))}" '
            f'stroke-dasharray="{_fmt(10 * scale)} {_fmt(14 * scale)}" stroke-linecap="round" opacity="0.52"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 5. CORE PUBLIC ENGINE: render_multiplying_arrows (3-VIEW PARITY)
# ---------------------------------------------------------------------------


def _render_multiplying_arrows_front(
    p: float,
    sx: float,
    sy: float,
    tx: float,
    ty: float,
    n_arrows: int,
    st_key: str,
    pal: Dict[str, str],
    sp_deg: float,
    sc: float,
    tag: str,
    defs_svg: str,
) -> str:
    """Internal head-on radial *Bana-Varsha* starburst renderer for `view="front"` with double-ring pulse."""
    cx, cy = sx, sy
    raw_dist = math.hypot(tx - sx, ty - sy)
    if raw_dist >= 36.0:
        r_max = _clamp(raw_dist * 0.92, 95.0 * sc, 460.0 * sc)
    else:
        r_max = 260.0 * sc

    spread_gain = _clamp(sp_deg / 28.0, 0.55, 1.45)
    r_reach = r_max * _clamp(0.76 + 0.24 * spread_gain, 0.68, 1.25)
    seal1_r = _clamp(r_reach * 0.22, 26.0 * sc, 88.0 * sc)
    seal2_r = _clamp(r_reach * 0.36, 40.0 * sc, 138.0 * sc)

    layers: List[str] = [defs_svg]

    # ------------------------------------------------------------------
    # PHASE 1: 0.00 -> 0.22 — Single glowing arrow surges head-on toward viewer
    # ------------------------------------------------------------------
    if p < 0.22:
        u = _ease_out(p / 0.22)
        rel_r = (14.0 + 44.0 * u) * sc
        rel_alpha = _clamp01(0.88 * (1.0 - 0.58 * u))
        layers.append(
            f'<g class="arrow-front-launch-ring" transform="translate({_fmt(cx)},{_fmt(cy)})" '
            f'opacity="{rel_alpha:.3f}">'
            f'<circle cx="0" cy="0" r="{_fmt(rel_r)}" fill="none" stroke="{pal["bright"]}" '
            f'stroke-width="{_fmt(max(1.5, 3.4 * sc))}" stroke-dasharray="{_fmt(11 * sc)} {_fmt(6 * sc)}"/>'
            f'<circle cx="0" cy="0" r="{_fmt(rel_r * 0.52)}" fill="url(#{tag}_seal_glow)"/>'
            f'</g>'
        )

        if u > 0.35:
            seal_u = (u - 0.35) / 0.65
            layers.append(
                _render_front_mandala_seal(
                    cx, cy, radius=seal1_r * (0.42 + 0.62 * seal_u),
                    spin_deg=seal_u * 48.0, alpha=seal_u * 0.78, pal=pal, style=st_key, uid=tag,
                )
            )

        hero_r = r_reach * 0.08 * u
        hero_sc = sc * (0.68 + 0.68 * u)
        layers.append(
            _render_front_foreshortened_arrow(
                cx, cy + hero_r * 0.25, radial_deg=90.0, origin_xy=(cx, cy),
                pal=pal, style=st_key, scale=hero_sc, alpha=1.0, uid=tag, is_hero=True, seed=7,
            )
        )

    # ------------------------------------------------------------------
    # PHASE 2: 0.22 -> 0.38 — Primary Pulse Ring (1 -> 3) at t=0.22
    # ------------------------------------------------------------------
    elif p < 0.38:
        u = (p - 0.22) / 0.16
        u_e = _ease_out(u)

        # Primary mandala seal + crisp 1->3 expanding pulse ring
        layers.append(
            _render_front_mandala_seal(
                cx, cy, radius=seal1_r * (1.02 + 0.24 * math.sin(u * math.pi * 0.75)),
                spin_deg=48.0 + u * 96.0, alpha=0.95, pal=pal, style=st_key, uid=tag,
            )
        )
        layers.append(
            _render_multiplication_pulse_ring(
                cx, cy, 0.0, seal1_r * 1.12, u * 0.78, pal, st_key, tag,
                ring_kind="primary-1-to-3", view="front",
            )
        )

        # Pre-shimmer of outer secondary ring (3 -> 15) as t approaches 0.38
        if u > 0.58:
            pre_u = (u - 0.58) / 0.42
            layers.append(
                _render_front_mandala_seal(
                    cx, cy, radius=seal2_r * (0.72 + 0.28 * pre_u),
                    spin_deg=-pre_u * 40.0, alpha=pre_u * 0.55, pal=pal, style=st_key, uid=tag,
                )
            )

        layers.append(_render_crayon_wind_streaks((cx, cy), (tx, ty), 0.0, -1.0, r_reach * 0.55, u, pal, sc, view="front"))

        # Crisp 1 -> 3 triangular radial split expanding toward secondary ring
        ring_specs: List[Tuple[float, float, float, bool]] = [
            (-90.0, 0.18 + 0.24 * u_e, 1.12 + 0.12 * u_e, True),
            (30.0, 0.18 + 0.24 * u_e, 0.94 + 0.16 * u_e, False),
            (150.0, 0.18 + 0.24 * u_e, 0.94 + 0.16 * u_e, False),
        ]
        draw_items: List[Tuple[float, str]] = []
        for idx, (ang_deg, rad_f, asc, is_h) in enumerate(ring_specs):
            rad_px = r_reach * rad_f
            ang_r = math.radians(ang_deg)
            ax = cx + math.cos(ang_r) * rad_px
            ay = cy + math.sin(ang_r) * rad_px
            chunk = _render_front_foreshortened_arrow(
                ax, ay, radial_deg=ang_deg, origin_xy=(cx, cy),
                pal=pal, style=st_key, scale=sc * asc, alpha=1.0, uid=tag, is_hero=is_h, seed=101 + idx * 11,
            )
            draw_items.append((asc, chunk))

        for _, chunk in sorted(draw_items, key=lambda item: item[0]):
            layers.append(chunk)

    # ------------------------------------------------------------------
    # PHASE 3 (0.38 -> 0.85) & PHASE 4 (0.85 -> 1.00):
    # Secondary Pulse Ring (3 -> 15) at t=0.38 + Staggered Radial Rings + Wind Streaks
    # ------------------------------------------------------------------
    else:
        u_total = (p - 0.38) / 0.62

        # Lingering Ring 1 (1 -> 3) fading cleanly behind
        if p < 0.50:
            r1_fade = _clamp01(1.0 - (p - 0.38) / 0.12)
            layers.append(
                _render_multiplication_pulse_ring(
                    cx, cy, 0.0, seal1_r * 1.18, 0.78 + 0.20 * (1.0 - r1_fade), pal, st_key, tag,
                    ring_kind="primary-1-to-3", view="front",
                )
            )

        # Secondary Multiplication Ring (3 -> 15) erupting sharply at t=0.38!
        if p < 0.72:
            u_r2 = (p - 0.38) / 0.34
            seal_fade = _clamp01(1.0 - u_r2)
            layers.append(
                _render_front_mandala_seal(
                    cx, cy, radius=seal2_r * (1.02 + 0.20 * math.sin(min(1.0, u_r2 * 1.5) * math.pi * 0.65)),
                    spin_deg=144.0 + u_total * 145.0, alpha=seal_fade * 0.90, pal=pal, style=st_key, uid=tag,
                )
            )
            layers.append(
                _render_multiplication_pulse_ring(
                    cx, cy, 0.0, seal2_r * 1.15, u_r2, pal, st_key, tag,
                    ring_kind="secondary-3-to-15", view="front",
                )
            )

        # Warm-crayon radial wind streaks & speed lines
        layers.append(_render_crayon_wind_streaks((cx, cy), (tx, ty), 0.0, -1.0, r_reach, u_total, pal, sc, view="front"))

        ray_alpha = _clamp01(0.45 * (1.0 - 0.45 * u_total))
        ray_parts: List[str] = [f'<g class="front-radial-speedlines" opacity="{ray_alpha:.3f}">']
        for r_i in range(18):
            r_ang = math.radians(r_i * 20.0 + _hash01(r_i, 61) * 9.0)
            r0 = seal1_r * (0.45 + 0.35 * _hash01(r_i, 67))
            r1 = r_reach * (0.72 + 0.48 * _hash01(r_i, 73)) * (0.55 + 0.55 * u_total)
            ray_parts.append(
                f'  <line x1="{_fmt(cx + math.cos(r_ang) * r0)}" y1="{_fmt(cy + math.sin(r_ang) * r0)}" '
                f'x2="{_fmt(cx + math.cos(r_ang) * r1)}" y2="{_fmt(cy + math.sin(r_ang) * r1)}" '
                f'stroke="{pal["trail"] if r_i % 2 == 0 else pal["bright"]}" '
                f'stroke-width="{_fmt(max(1.0, (1.4 + 1.8 * _hash01(r_i, 79)) * sc))}" stroke-linecap="round"/>'
            )
        ray_parts.append("</g>")
        layers.append("\n".join(ray_parts))

        # Staggered 3-tier concentric radial echelons (lead outer, mid ring, trailing inner)
        in_flight_items: List[Tuple[float, str]] = []
        impact_bursts: List[str] = []

        golden_step = 137.507764
        for i in range(n_arrows):
            if i == 0:
                ring_idx = 0
                ang_deg = 90.0
                base_rad_ratio = 0.28
            else:
                ring_idx = (i - 1) % 3
                ang_deg = (i * golden_step + ring_idx * 21.0) % 360.0
                base_rad_ratio = (1.02, 0.74, 0.48)[ring_idx] + (_hash01(i, 83) - 0.5) * 0.10

            # Crisp 3-tier lead/mid/trail lag separation
            tier_lag = (0.00, 0.11, 0.22)[ring_idx]
            lag = _clamp(tier_lag + (_hash01(i, 71) - 0.5) * 0.03, 0.0, 0.27)
            t_raw = (u_total * 1.32) - lag
            if t_raw <= 0.02:
                continue

            ang_r = math.radians(ang_deg)
            if t_raw < 1.0:
                u_exp = _ease_out(_clamp01(t_raw))
                rad_px = r_reach * base_rad_ratio * (0.24 + 0.84 * u_exp)
                ax = cx + math.cos(ang_r) * rad_px
                ay = cy + math.sin(ang_r) * rad_px
                depth_sc = (0.58 + 0.96 * u_exp) * (1.14 - 0.15 * ring_idx)
                chunk = _render_front_foreshortened_arrow(
                    ax, ay, radial_deg=ang_deg, origin_xy=(cx, cy),
                    pal=pal, style=st_key, scale=sc * depth_sc, alpha=1.0, uid=tag,
                    is_hero=(i == 0 or (ring_idx == 0 and i <= 3)), seed=210 + i * 13,
                )
                in_flight_items.append((depth_sc, chunk))
            else:
                u_imp = _clamp01((t_raw - 1.0) / 0.36)
                if u_imp < 0.88:
                    rad_px = r_reach * base_rad_ratio * 1.04
                    ix = cx + math.cos(ang_r) * rad_px
                    iy = cy + math.sin(ang_r) * rad_px
                    stride = 1 if n_arrows <= 15 else (2 if n_arrows <= 25 else 3)
                    if i % stride == 0 or i < 4:
                        impact_bursts.append(
                            _render_impact_burst(
                                ix, iy, u_imp, pal, st_key,
                                sc * (0.85 + 0.40 * (1.0 - ring_idx * 0.25)), tag, seed=320 + i * 17,
                            )
                        )

        if p >= 0.85:
            u_p4 = _clamp01((p - 0.85) / 0.15)
            ring_r = r_reach * (0.35 + 0.68 * _ease_out(u_p4))
            layers.append(
                f'<g class="front-convergence-shockwave" transform="translate({_fmt(cx)},{_fmt(cy)})" '
                f'opacity="{0.82 * (1.0 - 0.35 * u_p4):.3f}">'
                f'  <circle cx="0" cy="0" r="{_fmt(ring_r)}" fill="none" stroke="{pal["bright"]}" '
                f'stroke-width="{_fmt(max(2.0, 5.2 * sc * (1.0 - 0.35 * u_p4)))}" '
                f'stroke-dasharray="{_fmt(18 * sc)} {_fmt(10 * sc)}"/>'
                f'  <circle cx="0" cy="0" r="{_fmt(ring_r * 0.72)}" fill="none" stroke="{pal["core"]}" '
                f'stroke-width="{_fmt(max(1.4, 3.0 * sc))}" opacity="0.72"/>'
                f'</g>'
            )
            layers.append(_render_impact_burst(cx, cy, u_p4, pal, st_key, sc * 1.28, tag, seed=911))

        for _, chunk in sorted(in_flight_items, key=lambda item: item[0]):
            layers.append(chunk)
        layers.extend(impact_bursts)

    inner = "\n".join(ch for ch in layers if ch)
    return (
        f'<g id="{tag}" class="arrow-multiply-fx" data-style="{html.escape(st_key)}" '
        f'data-view="front" data-phase="{p:.3f}" data-count="{n_arrows}">\n'
        f"{inner}\n"
        f"</g>"
    )


def _render_multiplying_arrows_34(
    p: float,
    sx: float,
    sy: float,
    tx: float,
    ty: float,
    n_arrows: int,
    st_key: str,
    pal: Dict[str, str],
    sp_deg: float,
    sc: float,
    tag: str,
    defs_svg: str,
) -> str:
    """Internal diagonal 2.5D depth swarm renderer for `view="3/4"` with double-ring pulse & wind streaks."""
    dx = tx - sx
    dy = ty - sy
    dist = max(80.0, math.hypot(dx, dy))
    base_rad = math.atan2(dy, dx)
    base_deg = math.degrees(base_rad)
    nx = -math.sin(base_rad)
    ny = math.cos(base_rad)
    if ny > 0.0:
        nx, ny = -nx, -ny

    # Primary Ring 1 (1 -> 3 at t=0.22) at 24% & Secondary Ring 2 (3 -> 15 at t=0.38) at 44%
    seal1_x = _lerp(sx, tx, 0.24) + nx * (dist * 0.035)
    seal1_y = _lerp(sy, ty, 0.24) + ny * (dist * 0.035)
    seal1_pt = (seal1_x, seal1_y)

    seal2_x = _lerp(sx, tx, 0.44) + nx * (dist * 0.055)
    seal2_y = _lerp(sy, ty, 0.44) + ny * (dist * 0.055)
    seal2_pt = (seal2_x, seal2_y)

    base_arrow_len = _clamp(dist * 0.125, 62.0, 118.0)

    def _depth_scale(u_prog: float, lane_f: float = 0.0) -> float:
        u_c = _clamp01(u_prog)
        z_ramp = 0.60 + 0.84 * (u_c ** 1.15)
        lane_bias = 1.0 + 0.14 * lane_f
        return _clamp(z_ramp * lane_bias, 0.45, 1.78)

    layers: List[str] = [defs_svg]

    # ------------------------------------------------------------------
    # PHASE 1: 0.00 -> 0.22 — Single arrow launches toward Primary Ring 1
    # ------------------------------------------------------------------
    if p < 0.22:
        u = _ease_out(p / 0.22)
        ctrl = (_lerp(sx, seal1_x, 0.5) + nx * dist * 0.03, _lerp(sy, seal1_y, 0.5) + ny * dist * 0.03)
        ax, ay = _quad_bezier((sx, sy), ctrl, seal1_pt, u)
        tdx, tdy = _quad_bezier_tan((sx, sy), ctrl, seal1_pt, u)
        ang_deg = math.degrees(math.atan2(tdy, tdx))

        rel_r = (12.0 + 32.0 * u) * sc * 0.72
        rel_alpha = _clamp01(0.84 * (1.0 - 0.62 * u))
        layers.append(
            f'<g class="arrow-launch-ring-34" transform="translate({_fmt(sx)},{_fmt(sy)}) rotate({_fmt(base_deg + 14.0)})" '
            f'opacity="{rel_alpha:.3f}">'
            f'<ellipse cx="0" cy="0" rx="{_fmt(rel_r * 0.62)}" ry="{_fmt(rel_r)}" '
            f'fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.4, 2.9 * sc))}" '
            f'stroke-dasharray="{_fmt(9 * sc)} {_fmt(5 * sc)}"/>'
            f'<circle cx="0" cy="0" r="{_fmt(10.0 * sc * (1.0 - 0.4 * u))}" fill="url(#{tag}_seal_glow)"/>'
            f'</g>'
        )

        if u > 0.42:
            seal_u = (u - 0.42) / 0.58
            layers.append(
                _render_sacred_seal(
                    seal1_x, seal1_y, base_deg, radius=(18.0 + 34.0 * seal_u) * sc * 0.88,
                    spin_deg=seal_u * 45.0, alpha=seal_u * 0.72, pal=pal, style=st_key, uid=tag,
                    aspect_x=0.66, tilt_deg=14.0,
                )
            )

        z_sc = _depth_scale(u * 0.24, 0.0)
        trail_pts = [_quad_bezier((sx, sy), ctrl, seal1_pt, max(0.0, u - k * 0.14)) for k in range(5, -1, -1)]
        layers.append(_render_arrow_trail(trail_pts, pal, st_key, sc * z_sc * 1.12, 0.92, seed=17))
        layers.append(
            _render_single_arrow(
                ax, ay, ang_deg, base_arrow_len * 1.08, pal, st_key, sc * z_sc * 1.08, 1.0, tag, is_hero=True
            )
        )

    # ------------------------------------------------------------------
    # PHASE 2: 0.22 -> 0.38 — Primary Pulse Ring (1 -> 3 at t=0.22)
    # ------------------------------------------------------------------
    elif p < 0.38:
        u = (p - 0.22) / 0.16
        u_e = _ease_out(u)

        layers.append(
            f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" x2="{_fmt(seal1_x)}" y2="{_fmt(seal1_y)}" '
            f'stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.4, 3.8 * sc * (1.0 - 0.52 * u)))}" '
            f'stroke-linecap="round" opacity="{0.40 * (1.0 - 0.52 * u):.2f}"/>'
        )

        seal1_rad = (46.0 + 26.0 * math.sin(u * math.pi * 0.72)) * sc * 0.92
        layers.append(
            _render_sacred_seal(
                seal1_x, seal1_y, base_deg, radius=seal1_rad, spin_deg=45.0 + u * 105.0,
                alpha=0.95, pal=pal, style=st_key, uid=tag, aspect_x=0.66, tilt_deg=14.0,
            )
        )
        layers.append(
            _render_multiplication_pulse_ring(
                seal1_x, seal1_y, base_deg, 50.0 * sc * 0.92, u * 0.78, pal, st_key, tag,
                ring_kind="primary-1-to-3", view="3/4", aspect_x=0.66, tilt_deg=14.0,
            )
        )

        # Pre-shimmer of Secondary Ring 2 (3 -> 15) as arrows approach t=0.38
        if u > 0.55:
            pre_u = (u - 0.55) / 0.45
            layers.append(
                _render_sacred_seal(
                    seal2_x, seal2_y, base_deg, radius=(24.0 + 46.0 * pre_u) * sc * 1.06,
                    spin_deg=-pre_u * 42.0, alpha=pre_u * 0.62, pal=pal, style=st_key, uid=tag,
                    aspect_x=0.66, tilt_deg=14.0,
                )
            )

        # Crisp 1 -> 3 split arrows fanning from seal1_pt to seal2_pt
        fan_specs = (
            (0.0, 0.0),
            (-0.62, 0.06),
            (0.62, 0.06),
        )
        reach_base = dist * (0.06 + 0.17 * u_e)
        spread_rad = math.radians(sp_deg * 0.85)
        arrow_draw_list: List[Tuple[float, str]] = []
        for idx, (fan_f, lag) in enumerate(fan_specs):
            local_r = max(16.0, reach_base * (1.0 - lag))
            ang_rad = base_rad + fan_f * spread_rad
            end_x = seal1_x + math.cos(ang_rad) * local_r
            end_y = seal1_y + math.sin(ang_rad) * local_r
            ctrl_x = _lerp(seal1_x, end_x, 0.48) + nx * (fan_f * local_r * 0.16)
            ctrl_y = _lerp(seal1_y, end_y, 0.48) + ny * (fan_f * local_r * 0.16)
            tdx, tdy = _quad_bezier_tan(seal1_pt, (ctrl_x, ctrl_y), (end_x, end_y), 0.98)
            ang_deg = math.degrees(math.atan2(tdy, tdx))

            prog_u = _clamp01(0.24 + (local_r / max(1.0, dist)) * 0.76)
            z_sc = _depth_scale(prog_u, lane_f=-fan_f * 0.85)

            trail_pts = [_quad_bezier(seal1_pt, (ctrl_x, ctrl_y), (end_x, end_y), k / 4.0) for k in range(5)]
            tr_svg = _render_arrow_trail(trail_pts, pal, st_key, sc * z_sc, 0.88, seed=111 + idx * 7)
            ar_svg = _render_single_arrow(
                end_x, end_y, ang_deg, base_arrow_len, pal, st_key, sc * z_sc, 1.0, tag, is_hero=(idx == 0),
            )
            arrow_draw_list.append((z_sc, tr_svg + "\n" + ar_svg))

        for _, chunk in sorted(arrow_draw_list, key=lambda item: item[0]):
            layers.append(chunk)

    # ------------------------------------------------------------------
    # PHASE 3 (0.38 -> 0.85) & PHASE 4 (0.85 -> 1.00):
    # Secondary Pulse Ring (3 -> 15 at t=0.38) + Staggered 2.5D Swarm + Wind Streaks
    # ------------------------------------------------------------------
    else:
        u_total = (p - 0.38) / 0.62

        # Fading Primary Ring 1 behind
        if p < 0.52:
            r1_fade = _clamp01(1.0 - (p - 0.38) / 0.14)
            layers.append(
                _render_sacred_seal(
                    seal1_x, seal1_y, base_deg, radius=54.0 * sc * 0.88, spin_deg=150.0 + u_total * 90.0,
                    alpha=r1_fade * 0.55, pal=pal, style=st_key, uid=tag, aspect_x=0.66, tilt_deg=14.0,
                )
            )
            layers.append(
                _render_multiplication_pulse_ring(
                    seal1_x, seal1_y, base_deg, 50.0 * sc * 0.92, 0.78 + 0.20 * (1.0 - r1_fade), pal, st_key, tag,
                    ring_kind="primary-1-to-3", view="3/4", aspect_x=0.66, tilt_deg=14.0,
                )
            )

        # Secondary Multiplication Ring 2 (3 -> 15) erupting sharply at t=0.38!
        if p < 0.68:
            u_r2 = (p - 0.38) / 0.30
            seal2_fade = _clamp01(1.0 - u_r2)
            layers.append(
                _render_sacred_seal(
                    seal2_x, seal2_y, base_deg, radius=(74.0 - 14.0 * u_r2) * sc * 1.06,
                    spin_deg=160.0 + u_total * 145.0, alpha=seal2_fade * 0.92, pal=pal, style=st_key, uid=tag,
                    aspect_x=0.66, tilt_deg=14.0,
                )
            )
            layers.append(
                _render_multiplication_pulse_ring(
                    seal2_x, seal2_y, base_deg, 76.0 * sc * 1.08, u_r2, pal, st_key, tag,
                    ring_kind="secondary-3-to-15", view="3/4", aspect_x=0.66, tilt_deg=14.0,
                )
            )

        spread_tan = math.tan(math.radians(sp_deg))
        max_loft = dist * _clamp(spread_tan * 0.66, 0.16, 0.58)

        # Sweeping 2.5D diagonal warm-crayon wind streaks
        layers.append(_render_crayon_wind_streaks(seal2_pt, (tx, ty), nx, ny, max_loft, u_total, pal, sc, view="3/4"))

        in_flight_items: List[Tuple[float, str]] = []
        impact_bursts: List[str] = []

        for i in range(n_arrows):
            fan_f = 0.0 if n_arrows == 1 else (2.0 * i / float(n_arrows - 1)) - 1.0
            # Structured 3-tier lead/mid/trail echelon lag spacing
            tier_idx = i % 3
            tier_lag = (0.00, 0.105, 0.210)[tier_idx]
            edge_lag = abs(fan_f) * 0.095
            jitter_lag = (_hash01(i, 71) - 0.5) * 0.025
            lag = _clamp(tier_lag + edge_lag + jitter_lag, 0.0, 0.30)
            t_raw = (u_total * 1.335) - lag

            loft_bias = dist * 0.065
            loft_i = loft_bias + (fan_f * max_loft) + (_hash01(i, 83) - 0.5) * (max_loft * 0.14)
            mid_x = _lerp(seal2_x, tx, 0.46 + 0.09 * _hash01(i, 89)) + nx * loft_i
            mid_y = _lerp(seal2_y, ty, 0.46 + 0.09 * _hash01(i, 89)) + ny * loft_i

            tgt_spread = (18.0 + 44.0 * sc)
            ti_x = tx + (_hash01(i, 97) - 0.5) * tgt_spread * 0.72 + nx * (fan_f * tgt_spread * 0.88)
            ti_y = ty + (_hash01(i, 103) - 0.5) * tgt_spread * 0.72 + ny * (fan_f * tgt_spread * 0.88)

            p0 = seal2_pt
            p1 = (mid_x, mid_y)
            p2 = (ti_x, ti_y)

            if t_raw <= 0.02:
                continue

            if t_raw < 1.0:
                u_arc = _clamp01(t_raw)
                ax, ay = _quad_bezier(p0, p1, p2, u_arc)
                tdx, tdy = _quad_bezier_tan(p0, p1, p2, u_arc)
                ang_deg = math.degrees(math.atan2(tdy, tdx))

                depth_u = 0.44 + 0.56 * u_arc
                z_sc = _depth_scale(depth_u, lane_f=-fan_f * 0.85) * (0.94 + 0.12 * _hash01(i, 109))

                trail_span = (0.22 if tier_idx == 0 else 0.17) + 0.05 * u_arc
                trail_pts = [
                    _quad_bezier(p0, p1, p2, max(0.0, u_arc - trail_span * (k / 4.0)))
                    for k in range(4, -1, -1)
                ]
                tr_alpha = _clamp01(0.56 + 0.36 * u_arc)
                tr_svg = _render_arrow_trail(trail_pts, pal, st_key, sc * z_sc, tr_alpha, seed=220 + i * 11)
                ar_svg = _render_single_arrow(
                    ax, ay, ang_deg, base_arrow_len, pal, st_key, sc * z_sc, 1.0, tag,
                    is_hero=(abs(fan_f) < 0.09 or (tier_idx == 0 and abs(fan_f) < 0.36)),
                )
                in_flight_items.append((z_sc, tr_svg + "\n" + ar_svg))
            else:
                u_imp = _clamp01((t_raw - 1.0) / 0.36)
                if u_imp < 0.85:
                    stride = 1 if n_arrows <= 15 else (2 if n_arrows <= 25 else 3)
                    if i % stride == 0 or abs(fan_f) < 0.12:
                        impact_bursts.append(
                            _render_impact_burst(
                                ti_x, ti_y, u_imp, pal, st_key,
                                sc * (1.02 + 0.38 * (1.0 - abs(fan_f))), tag, seed=340 + i * 13,
                            )
                        )
                    trail_pts = [
                        _quad_bezier(p0, p1, p2, max(0.0, 1.0 - 0.14 * (k / 3.0)))
                        for k in range(3, -1, -1)
                    ]
                    in_flight_items.append(
                        (
                            0.95,
                            _render_arrow_trail(
                                trail_pts, pal, st_key, sc * 1.15, 0.55 * (1.0 - u_imp), seed=420 + i
                            ),
                        )
                    )

        if p >= 0.85:
            u_p4 = _clamp01((p - 0.85) / 0.15)
            layers.append(_render_impact_burst(tx, ty, u_p4, pal, st_key, sc * 1.62, tag, seed=921))

        for _, chunk in sorted(in_flight_items, key=lambda item: item[0]):
            layers.append(chunk)
        layers.extend(impact_bursts)

    inner = "\n".join(ch for ch in layers if ch)
    return (
        f'<g id="{tag}" class="arrow-multiply-fx" data-style="{html.escape(st_key)}" '
        f'data-view="3/4" data-phase="{p:.3f}" data-count="{n_arrows}">\n'
        f"{inner}\n"
        f"</g>"
    )


def render_multiplying_arrows(
    phase: float = 0.5,
    start_xy: Tuple[float, float] = (260.0, 340.0),
    target_xy: Tuple[float, float] = (1040.0, 360.0),
    split_count: int = 15,
    style: str = "divine_gold",
    spread_deg: float = 28.0,
    scale: float = 1.0,
    uid: Optional[str] = None,
    view: str = "side",
) -> str:
    """Render a mid-flight multiplying arrow volley (*Bana-Varsha* / *Astra-Vrishti*) as an SVG `<g>`.

    Parameters
    ----------
    phase : float
        Normalized animation phase in `[0.0, 1.0]`:
          - `0.00 -> 0.22`: Single glowing divine arrow shoots out from `start_xy`.
          - `0.22 -> 0.38`: Primary multiplication pulse ring (`1 -> 3` at `t=0.22`) splits
            into 3 arrows streaking toward the secondary pulse ring.
          - `0.38 -> 0.85`: Secondary multiplication pulse ring (`3 -> 15` at `t=0.38`) erupts;
            full multiplied volley (`split_count`, clamped `3..35`) fans out in staggered
            parabolic lead/trail echelons with warm-crayon wind streaks across `side`, `3/4`,
            and `front` views.
          - `0.85 -> 1.00`: Leading arrows converge/impact near `target_xy` (or camera plane
            in `front` view) with warm-crayon impact bursts while trailing arrows arrive.
    start_xy : tuple[float, float]
        Launch anchor `(x, y)` (typically the archer's bow release point).
    target_xy : tuple[float, float]
        Target impact center `(x, y)` (in `front` view, distance from `start_xy` calibrates
        the radial expansion reach).
    split_count : int
        Number of arrows in the full multiplied volley (clamped to `3..35`).
    style : str
        One of `ARROW_MULTIPLY_STYLES`:
        `("divine_gold", "agni_fire", "vayu_wind", "indra_thunder", "maya_shadow")`.
    spread_deg : float
        Angular spread of the multiplying fan in degrees (clamped to `6.0..65.0`).
    scale : float
        Uniform visual scale factor (clamped to `0.2..4.0`).
    uid : Optional[str]
        Optional unique prefix for SVG `<defs>` gradient IDs.
    view : str
        Camera perspective: `"side"` (default), `"3/4"` (diagonal 2.5D depth swarm), or
        `"front"` (head-on radial *Bana-Varsha* starburst).
    """
    p = _clamp01(_finite(phase, 0.5))
    sx = _finite(start_xy[0] if len(start_xy) >= 2 else 260.0, 260.0)
    sy = _finite(start_xy[1] if len(start_xy) >= 2 else 340.0, 340.0)
    tx = _finite(target_xy[0] if len(target_xy) >= 2 else 1040.0, 1040.0)
    ty = _finite(target_xy[1] if len(target_xy) >= 2 else 360.0, 360.0)

    n_arrows = max(3, min(35, int(round(_finite(split_count, 15)))))
    st_key = _norm_style(style)
    pal = STYLE_PALETTES[st_key]
    sp_deg = _clamp(_finite(spread_deg, 28.0), 6.0, 65.0)
    sc = _clamp(_finite(scale, 1.0), 0.2, 4.0)
    tag = _clean_uid(uid, prefix="amf")
    vw = _norm_view(view)

    defs_svg = (
        f'<defs>'
        f'<radialGradient id="{tag}_tip_glow" cx="55%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.92"/>'
        f'<stop offset="45%" stop-color="{pal["bright"]}" stop-opacity="0.58"/>'
        f'<stop offset="100%" stop-color="{pal["mid"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_seal_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.86"/>'
        f'<stop offset="48%" stop-color="{pal["bright"]}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{pal["mid"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    if vw == "front":
        return _render_multiplying_arrows_front(
            p=p, sx=sx, sy=sy, tx=tx, ty=ty, n_arrows=n_arrows, st_key=st_key,
            pal=pal, sp_deg=sp_deg, sc=sc, tag=tag, defs_svg=defs_svg,
        )

    if vw == "3/4":
        return _render_multiplying_arrows_34(
            p=p, sx=sx, sy=sy, tx=tx, ty=ty, n_arrows=n_arrows, st_key=st_key,
            pal=pal, sp_deg=sp_deg, sc=sc, tag=tag, defs_svg=defs_svg,
        )

    # ------------------------------------------------------------------
    # DEFAULT "side" VIEW (Double-Ring Pulse + Staggered Lead/Trail + Wind Streaks)
    # ------------------------------------------------------------------
    dx = tx - sx
    dy = ty - sy
    dist = max(80.0, math.hypot(dx, dy))
    base_rad = math.atan2(dy, dx)
    base_deg = math.degrees(base_rad)
    nx = -math.sin(base_rad)
    ny = math.cos(base_rad)
    if ny > 0.0:
        nx, ny = -nx, -ny

    # Primary Ring 1 (1 -> 3 at t=0.22) at 24% & Secondary Ring 2 (3 -> 15 at t=0.38) at 43%
    seal1_x = _lerp(sx, tx, 0.24) + nx * (dist * 0.032)
    seal1_y = _lerp(sy, ty, 0.24) + ny * (dist * 0.032)
    seal1_pt = (seal1_x, seal1_y)

    seal2_x = _lerp(sx, tx, 0.43) + nx * (dist * 0.052)
    seal2_y = _lerp(sy, ty, 0.43) + ny * (dist * 0.052)
    seal2_pt = (seal2_x, seal2_y)

    base_arrow_len = _clamp(dist * 0.125, 62.0, 118.0)

    layers: List[str] = [defs_svg]

    # ------------------------------------------------------------------
    # PHASE 1: 0.00 -> 0.22 — Single glowing divine arrow shoots out
    # ------------------------------------------------------------------
    if p < 0.22:
        u = _ease_out(p / 0.22)
        ctrl = (_lerp(sx, seal1_x, 0.5) + nx * dist * 0.025, _lerp(sy, seal1_y, 0.5) + ny * dist * 0.025)
        ax, ay = _quad_bezier((sx, sy), ctrl, seal1_pt, u)
        tdx, tdy = _quad_bezier_tan((sx, sy), ctrl, seal1_pt, u)
        ang_deg = math.degrees(math.atan2(tdy, tdx))

        rel_r = (14.0 + 36.0 * u) * sc
        rel_alpha = _clamp01(0.85 * (1.0 - 0.65 * u))
        layers.append(
            f'<g class="arrow-launch-ring" transform="translate({_fmt(sx)},{_fmt(sy)}) rotate({_fmt(base_deg)})" '
            f'opacity="{rel_alpha:.3f}">'
            f'<ellipse cx="0" cy="0" rx="{_fmt(rel_r * 0.36)}" ry="{_fmt(rel_r)}" '
            f'fill="none" stroke="{pal["bright"]}" stroke-width="{_fmt(max(1.5, 3.2 * sc))}" '
            f'stroke-dasharray="{_fmt(10 * sc)} {_fmt(6 * sc)}"/>'
            f'<circle cx="0" cy="0" r="{_fmt(12.0 * sc * (1.0 - 0.4 * u))}" fill="url(#{tag}_seal_glow)"/>'
            f'</g>'
        )

        if u > 0.45:
            seal_u = (u - 0.45) / 0.55
            layers.append(
                _render_sacred_seal(
                    seal1_x, seal1_y, base_deg, radius=(18.0 + 32.0 * seal_u) * sc,
                    spin_deg=seal_u * 45.0, alpha=seal_u * 0.68, pal=pal, style=st_key, uid=tag,
                )
            )

        trail_pts = [_quad_bezier((sx, sy), ctrl, seal1_pt, max(0.0, u - k * 0.14)) for k in range(5, -1, -1)]
        layers.append(_render_arrow_trail(trail_pts, pal, st_key, sc * 1.22, 0.94, seed=7))
        layers.append(
            _render_single_arrow(
                ax, ay, ang_deg, base_arrow_len * 1.12, pal, st_key, sc * 1.14, 1.0, tag, is_hero=True
            )
        )

    # ------------------------------------------------------------------
    # PHASE 2: 0.22 -> 0.38 — Primary Pulse Ring (1 -> 3 at t=0.22)
    # ------------------------------------------------------------------
    elif p < 0.38:
        u = (p - 0.22) / 0.16
        u_e = _ease_out(u)

        layers.append(
            f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" x2="{_fmt(seal1_x)}" y2="{_fmt(seal1_y)}" '
            f'stroke="{pal["trail"]}" stroke-width="{_fmt(max(1.5, 4.5 * sc * (1.0 - 0.55 * u)))}" '
            f'stroke-linecap="round" opacity="{0.42 * (1.0 - 0.55 * u):.2f}"/>'
        )

        seal1_rad = (46.0 + 26.0 * math.sin(u * math.pi * 0.72)) * sc
        layers.append(
            _render_sacred_seal(
                seal1_x, seal1_y, base_deg, radius=seal1_rad, spin_deg=45.0 + u * 105.0,
                alpha=0.96, pal=pal, style=st_key, uid=tag,
            )
        )
        layers.append(
            _render_multiplication_pulse_ring(
                seal1_x, seal1_y, base_deg, 50.0 * sc, u * 0.78, pal, st_key, tag,
                ring_kind="primary-1-to-3", view="side", aspect_x=0.42,
            )
        )

        # Pre-shimmer of Secondary Ring 2 (3 -> 15) right before t=0.38
        if u > 0.55:
            pre_u = (u - 0.55) / 0.45
            layers.append(
                _render_sacred_seal(
                    seal2_x, seal2_y, base_deg, radius=(24.0 + 46.0 * pre_u) * sc,
                    spin_deg=-pre_u * 42.0, alpha=pre_u * 0.62, pal=pal, style=st_key, uid=tag,
                )
            )

        # Crisp 1 -> 3 split arrows fanning from seal1_pt to seal2_pt
        fan_specs = (
            (0.0, 1.0, 0.0),
            (-0.58, 0.90, 0.06),
            (0.58, 0.90, 0.06),
        )
        reach_base = dist * (0.06 + 0.165 * u_e)
        spread_rad = math.radians(sp_deg * 0.85)
        arrow_draw_list: List[Tuple[float, str]] = []
        for idx, (fan_f, asc, lag) in enumerate(fan_specs):
            local_r = max(16.0, reach_base * (1.0 - lag))
            ang_rad = base_rad + fan_f * spread_rad
            end_x = seal1_x + math.cos(ang_rad) * local_r
            end_y = seal1_y + math.sin(ang_rad) * local_r
            ctrl_x = _lerp(seal1_x, end_x, 0.48) + nx * (fan_f * local_r * 0.15)
            ctrl_y = _lerp(seal1_y, end_y, 0.48) + ny * (fan_f * local_r * 0.15)
            tdx, tdy = _quad_bezier_tan(seal1_pt, (ctrl_x, ctrl_y), (end_x, end_y), 0.98)
            ang_deg = math.degrees(math.atan2(tdy, tdx))

            trail_pts = [_quad_bezier(seal1_pt, (ctrl_x, ctrl_y), (end_x, end_y), k / 4.0) for k in range(5)]
            tr_svg = _render_arrow_trail(trail_pts, pal, st_key, sc * asc, 0.88, seed=101 + idx * 7)
            ar_svg = _render_single_arrow(
                end_x, end_y, ang_deg, base_arrow_len, pal, st_key, sc * asc, 1.0, tag, is_hero=(idx == 0),
            )
            arrow_draw_list.append((end_y, tr_svg + "\n" + ar_svg))

        for _, chunk in sorted(arrow_draw_list, key=lambda item: item[0]):
            layers.append(chunk)

    # ------------------------------------------------------------------
    # PHASE 3 (0.38 -> 0.85) & PHASE 4 (0.85 -> 1.00):
    # Secondary Pulse Ring (3 -> 15 at t=0.38) + Staggered Lead/Trail Volley + Wind Streaks
    # ------------------------------------------------------------------
    else:
        u_total = (p - 0.38) / 0.62

        # Lingering Primary Ring 1 fading gracefully behind
        if p < 0.52:
            r1_fade = _clamp01(1.0 - (p - 0.38) / 0.14)
            layers.append(
                _render_sacred_seal(
                    seal1_x, seal1_y, base_deg, radius=54.0 * sc, spin_deg=150.0 + u_total * 90.0,
                    alpha=r1_fade * 0.55, pal=pal, style=st_key, uid=tag,
                )
            )
            layers.append(
                _render_multiplication_pulse_ring(
                    seal1_x, seal1_y, base_deg, 50.0 * sc, 0.78 + 0.20 * (1.0 - r1_fade), pal, st_key, tag,
                    ring_kind="primary-1-to-3", view="side", aspect_x=0.42,
                )
            )

        # Secondary Multiplication Ring 2 (3 -> 15) erupting cleanly at t=0.38!
        if p < 0.68:
            u_r2 = (p - 0.38) / 0.30
            seal2_fade = _clamp01(1.0 - u_r2)
            layers.append(
                _render_sacred_seal(
                    seal2_x, seal2_y, base_deg, radius=(74.0 - 14.0 * u_r2) * sc,
                    spin_deg=160.0 + u_total * 145.0, alpha=seal2_fade * 0.92, pal=pal, style=st_key, uid=tag,
                )
            )
            layers.append(
                _render_multiplication_pulse_ring(
                    seal2_x, seal2_y, base_deg, 76.0 * sc, u_r2, pal, st_key, tag,
                    ring_kind="secondary-3-to-15", view="side", aspect_x=0.42,
                )
            )

        spread_tan = math.tan(math.radians(sp_deg))
        max_loft = dist * _clamp(spread_tan * 0.62, 0.14, 0.56)

        # Sweeping parabolic warm-crayon wind streaks framing the volley
        layers.append(_render_crayon_wind_streaks(seal2_pt, (tx, ty), nx, ny, max_loft, u_total, pal, sc, view="side"))

        in_flight_items: List[Tuple[float, str]] = []
        impact_bursts: List[str] = []

        for i in range(n_arrows):
            fan_f = 0.0 if n_arrows == 1 else (2.0 * i / float(n_arrows - 1)) - 1.0

            # Structured 3-tier lead/mid/trail echelon lag spacing
            tier_idx = i % 3
            tier_lag = (0.00, 0.105, 0.210)[tier_idx]
            edge_lag = abs(fan_f) * 0.095
            jitter_lag = (_hash01(i, 71) - 0.5) * 0.025
            lag = _clamp(tier_lag + edge_lag + jitter_lag, 0.0, 0.30)

            t_raw = (u_total * 1.335) - lag

            loft_bias = dist * 0.075
            loft_i = loft_bias + (fan_f * max_loft) + (_hash01(i, 83) - 0.5) * (max_loft * 0.14)
            mid_x = _lerp(seal2_x, tx, 0.48 + 0.08 * _hash01(i, 89)) + nx * loft_i
            mid_y = _lerp(seal2_y, ty, 0.48 + 0.08 * _hash01(i, 89)) + ny * loft_i

            tgt_spread = (14.0 + 36.0 * sc)
            ti_x = tx + (_hash01(i, 97) - 0.5) * tgt_spread * 0.70 + nx * (fan_f * tgt_spread * 0.85)
            ti_y = ty + (_hash01(i, 103) - 0.5) * tgt_spread * 0.70 + ny * (fan_f * tgt_spread * 0.85)

            p0 = seal2_pt
            p1 = (mid_x, mid_y)
            p2 = (ti_x, ti_y)

            asc = (0.80 + 0.24 * (1.0 - abs(fan_f) * 0.65) + 0.06 * _hash01(i, 109))

            if t_raw <= 0.02:
                continue

            if t_raw < 1.0:
                u_arc = _clamp01(t_raw)
                ax, ay = _quad_bezier(p0, p1, p2, u_arc)
                tdx, tdy = _quad_bezier_tan(p0, p1, p2, u_arc)
                ang_deg = math.degrees(math.atan2(tdy, tdx))

                trail_span = (0.22 if tier_idx == 0 else 0.17) + 0.05 * (1.0 - abs(fan_f))
                trail_pts = [
                    _quad_bezier(p0, p1, p2, max(0.0, u_arc - trail_span * (k / 4.0)))
                    for k in range(4, -1, -1)
                ]
                tr_alpha = _clamp01(0.58 + 0.34 * (1.0 - abs(fan_f) * 0.4))
                tr_svg = _render_arrow_trail(trail_pts, pal, st_key, sc * asc, tr_alpha, seed=200 + i * 11)
                ar_svg = _render_single_arrow(
                    ax, ay, ang_deg, base_arrow_len, pal, st_key, sc * asc, 1.0, tag,
                    is_hero=(abs(fan_f) < 0.09 or (tier_idx == 0 and abs(fan_f) < 0.36)),
                )
                in_flight_items.append((ay, tr_svg + "\n" + ar_svg))
            else:
                u_imp = _clamp01((t_raw - 1.0) / 0.36)
                if u_imp < 0.85:
                    stride = 1 if n_arrows <= 15 else (2 if n_arrows <= 25 else 3)
                    if i % stride == 0 or abs(fan_f) < 0.12:
                        impact_bursts.append(
                            _render_impact_burst(
                                ti_x, ti_y, u_imp, pal, st_key,
                                sc * (0.78 + 0.34 * (1.0 - abs(fan_f))), tag, seed=300 + i * 13,
                            )
                        )
                    trail_pts = [
                        _quad_bezier(p0, p1, p2, max(0.0, 1.0 - 0.14 * (k / 3.0)))
                        for k in range(3, -1, -1)
                    ]
                    in_flight_items.append(
                        (
                            ti_y - 10.0,
                            _render_arrow_trail(
                                trail_pts, pal, st_key, sc * asc * 0.85, 0.55 * (1.0 - u_imp), seed=400 + i
                            ),
                        )
                    )

        if p >= 0.85:
            u_p4 = _clamp01((p - 0.85) / 0.15)
            layers.append(_render_impact_burst(tx, ty, u_p4, pal, st_key, sc * 1.48, tag, seed=901))

        for _, chunk in sorted(in_flight_items, key=lambda item: item[0]):
            layers.append(chunk)
        layers.extend(impact_bursts)

    inner = "\n".join(ch for ch in layers if ch)
    return (
        f'<g id="{tag}" class="arrow-multiply-fx" data-style="{html.escape(st_key)}" '
        f'data-view="side" data-phase="{p:.3f}" data-count="{n_arrows}">\n'
        f"{inner}\n"
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 6. CHARACTER & SCENE HELPERS FOR STANDALONE FRAME: arrow_multiply_frame
# ---------------------------------------------------------------------------


def _build_scene_character(
    canon_name: str,
    facing: int,
    role: str,
    phase: float,
    uid: str,
    view: str = "side",
) -> Optional[Any]:
    """Resolve a canon character via `kit_registry.get_character` with 3-view support."""
    try:
        import kit_registry
    except Exception:
        return None

    vw = _norm_view(view)
    name_clean = str(canon_name or ("rama" if role == "archer" else "ravana")).strip().lower()
    builder = None
    for cand in (name_clean, "rama" if role == "archer" else "ravana"):
        try:
            builder = kit_registry.get_character(cand)
            break
        except Exception:
            continue
    if builder is None:
        return None

    canon_vw = "three_quarter" if vw == "3/4" else vw

    # Heroic archer release pose (via weapon_archery if available) vs bracing/recoiling target pose
    if role == "archer":
        pose_dict = None
        try:
            import weapon_archery as _wa

            arch_t = 0.34 if phase < 0.22 else 0.58
            pose_dict = _wa.rapid_arrow_volley(arch_t, facing=facing, view=canon_vw)
        except Exception:
            recoil = 1.0 if phase >= 0.12 else (phase / 0.12)
            pose_dict = {
                "body_lean": 6.0 - 3.0 * recoil,
                "expression": "determined" if phase < 0.4 else "fierce",
            }
        hide_wpn = True
    else:
        hit_recoil = _clamp01((phase - 0.72) / 0.28) if phase >= 0.72 else 0.0
        pose_dict = {
            "body_lean": -4.0 - 12.0 * hit_recoil,
            "expression": "shocked" if hit_recoil > 0.25 else "angry",
        }
        hide_wpn = False

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(pm.kind == inspect.Parameter.VAR_KEYWORD for pm in params.values())
    desired: Dict[str, Any] = {
        "uid": uid,
        "view": canon_vw,
        "facing": facing,
        "pose_dict": pose_dict,
        "hide_hand_weapon": hide_wpn,
    }
    if "em" in params:
        desired["em"] = pose_dict.get("expression", "fierce") if isinstance(pose_dict, dict) else "fierce"

    call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
    try:
        return builder(**call_kw)
    except Exception:
        try:
            return builder(uid=uid, view=canon_vw, facing=facing)
        except Exception:
            return None


def _archer_front_wrist_screen(
    archer_obj: Any,
    archer_x: float,
    archer_y: float,
    archer_sc: float,
    view: str,
    fallback_xy: Tuple[float, float],
) -> Tuple[float, float]:
    """Compute pixel-exact screen-space coordinates of the archer's extended bow-holding wrist.

    Inspects ALL arms (including `back=True` arms such as Rama's extended left bow arm),
    maps `3/4` -> `three_quarter`, and applies any `body_lean` pivot rotation around `(540, 1230)`.
    """
    if archer_obj is None:
        return fallback_xy
    arms = getattr(archer_obj, "arms", None)
    if not arms:
        return fallback_xy
    vw = _norm_view(view)
    canon_vw = "three_quarter" if vw == "3/4" else vw
    sw = float(getattr(archer_obj, "sw", 140.0))
    fd = 1 if int(getattr(archer_obj, "facing", 1)) >= 0 else -1
    lean_deg = float(getattr(archer_obj, "body_lean", 0.0) or 0.0)
    lean_rad = math.radians(lean_deg)
    cos_l = math.cos(lean_rad)
    sin_l = math.sin(lean_rad)

    def _apply_lean(pt: Tuple[float, float]) -> Tuple[float, float]:
        if abs(lean_deg) < 0.05:
            return pt
        dx_l = pt[0] - 540.0
        dy_l = pt[1] - 1230.0
        return (540.0 + dx_l * cos_l - dy_l * sin_l, 1230.0 + dx_l * sin_l + dy_l * cos_l)

    try:
        import multi_arm_combat as _mac
        wrists: List[Tuple[float, float]] = []
        for arm in arms:
            _, _, w_pt = _mac._arm_joints_for_view(arm, sw=sw, view=canon_vw, facing=fd, fig=archer_obj)
            wrists.append(_apply_lean(w_pt))
        if not wrists:
            return fallback_xy

        if vw == "front":
            # Anchor cleanly at chest/hand height centered in front of the archer
            avg_y = sum(w[1] for w in wrists) / float(len(wrists))
            sy = archer_y + (avg_y - 745.0) * archer_sc
            return (archer_x, sy)

        # Side & 3/4: choose the arm extending furthest forward in the facing direction
        best_w = max(wrists, key=lambda w: w[0] * fd)
        sx = archer_x + (best_w[0] - 540.0) * archer_sc
        sy = archer_y + (best_w[1] - 745.0) * archer_sc
        if abs(sx - archer_x) < 520.0 * archer_sc and abs(sy - archer_y) < 520.0 * archer_sc:
            return (sx, sy)
    except Exception:
        pass
    return fallback_xy


def _place_character_safe(char_obj: Any, x: float, y: float, scale: float) -> str:
    if char_obj is None:
        return ""
    place_fn = getattr(char_obj, "place", None)
    if callable(place_fn):
        try:
            place_fn(x, y, scale=scale, flip=False)
        except TypeError:
            try:
                place_fn(x, y, scale)
            except TypeError:
                pass
    svg_fn = getattr(char_obj, "svg", None)
    return str(svg_fn()) if callable(svg_fn) else str(char_obj)


def _render_fallback_archer_bow(
    cx: float,
    cy: float,
    sc: float,
    pal: Dict[str, str],
    view: str = "side",
    phase: float = 0.5,
) -> str:
    """Clean celestial Kodanda recurve bow with grip centered at (0, 0) (exact bow-hand wrist)."""
    vw = _norm_view(view)
    bh = 104.0 * sc
    glint_col = pal.get("glint", WARM_CREAM)

    if vw == "front":
        bw = 15.0 * sc
        return (
            f'<g class="celestial-bow-overlay-front" transform="translate({_fmt(cx)},{_fmt(cy)})">'
            f'  <path d="M0,{_fmt(-bh * 0.90)} Q{_fmt(bw)},0 0,{_fmt(bh * 0.90)}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(8.6 * sc)}" stroke-linecap="round"/>'
            f'  <path d="M0,{_fmt(-bh * 0.90)} Q{_fmt(bw)},0 0,{_fmt(bh * 0.90)}" '
            f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(5.0 * sc)}" stroke-linecap="round"/>'
            f'  <line x1="{_fmt(-bw * 0.30)}" y1="{_fmt(-bh * 0.88)}" '
            f'x2="{_fmt(-bw * 0.30)}" y2="{_fmt(bh * 0.88)}" '
            f'stroke="{PARCHMENT_IVORY}" stroke-width="{_fmt(1.8 * sc)}" opacity="0.90"/>'
            f'  <circle cx="0" cy="0" r="{_fmt(6.0 * sc)}" '
            f'fill="{glint_col}" stroke="{pal["ink"]}" stroke-width="1.3"/>'
            f'</g>'
        )

    bw = (28.0 if vw == "3/4" else 36.0) * sc
    rot_attr = ' rotate(7.0)' if vw == "3/4" else ""
    # Grip sits at x=0, y=0 (exact bow-hand wrist); bow limbs curve cleanly behind to x=-bw*1.08
    tip_x = -bw * 1.08
    # Bowstring pulls back slightly during earliest release (phase < 0.12), then vibrates taut
    pull_x = tip_x - (16.0 * sc * (1.0 - phase / 0.12)) if phase < 0.12 else tip_x
    return (
        f'<g class="celestial-bow-overlay" transform="translate({_fmt(cx)},{_fmt(cy)}){rot_attr}">'
        # Bowstring anchored at upper & lower tips
        f'  <polyline points="{_fmt(tip_x)},{_fmt(-bh)} {_fmt(pull_x)},0 {_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{_fmt(2.0 * sc)}" stroke-linejoin="round" opacity="0.92"/>'
        # Outer warm-indigo inked Kodanda recurve limb (passes right through grip at 0,0)
        f'  <path d="M{_fmt(tip_x)},{_fmt(-bh)} '
        f'C{_fmt(bw * 0.36)},{_fmt(-bh * 0.56)} {_fmt(bw * 0.36)},{_fmt(bh * 0.56)} '
        f'{_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(9.0 * sc)}" stroke-linecap="round"/>'
        # Inner temple-gold bow body
        f'  <path d="M{_fmt(tip_x)},{_fmt(-bh)} '
        f'C{_fmt(bw * 0.36)},{_fmt(-bh * 0.56)} {_fmt(bw * 0.36)},{_fmt(bh * 0.56)} '
        f'{_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(5.4 * sc)}" stroke-linecap="round"/>'
        # Decorative gold tip caps
        f'  <circle cx="{_fmt(tip_x)}" cy="{_fmt(-bh)}" r="{_fmt(3.4 * sc)}" fill="{BRIGHT_GOLD}" stroke="{pal["ink"]}" stroke-width="1.1"/>'
        f'  <circle cx="{_fmt(tip_x)}" cy="{_fmt(bh)}" r="{_fmt(3.4 * sc)}" fill="{BRIGHT_GOLD}" stroke="{pal["ink"]}" stroke-width="1.1"/>'
        # Grip wrap + glowing arrow-rest launch node right at (0, 0)
        f'  <rect x="{_fmt(-4.2 * sc)}" y="{_fmt(-11.0 * sc)}" width="{_fmt(8.4 * sc)}" height="{_fmt(22.0 * sc)}" '
        f'rx="{_fmt(2.5 * sc)}" fill="{DEEP_GOLD}" stroke="{pal["ink"]}" stroke-width="1.2"/>'
        f'  <circle cx="{_fmt(3.5 * sc)}" cy="0" r="{_fmt(5.2 * sc)}" '
        f'fill="{glint_col}" stroke="{pal["ink"]}" stroke-width="1.2"/>'
        f'</g>'
    )


def _battlefield_backdrop_svg(
    w: int,
    h: int,
    pal: Dict[str, str],
    uid: str,
    view: str = "side",
) -> str:
    """Warm-crayon Kurukshetra/Lanka battlefield sky, clouds, hills, and ground."""
    vw = _norm_view(view)
    ground_y = h * (0.76 if vw == "3/4" else 0.78)
    sun_x = w * (0.50 if vw == "front" else (0.28 if vw == "3/4" else 0.24))
    sun_y = h * (0.34 if vw == "front" else 0.24)

    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["sky_top"]}"/>'
        f'<stop offset="56%" stop-color="{pal["sky_mid"]}"/>'
        f'<stop offset="100%" stop-color="{pal["sky_bot"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.88"/>'
        f'<stop offset="48%" stop-color="{CLAY_GROUND}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{CLAY_SHADE}" stop-opacity="0.90"/>'
        f'</linearGradient>'
        f'</defs>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_sky)"/>',
        # Soft sunlit halo in sky
        f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(min(w, h) * (0.20 if vw == "front" else 0.16))}" '
        f'fill="{SOLAR_HALO}" opacity="0.48"/>',
        # Storybook warm crayon clouds
        f'<ellipse cx="{_fmt(w * 0.24)}" cy="{_fmt(h * 0.18)}" rx="{_fmt(w * 0.11)}" ry="{_fmt(h * 0.045)}" '
        f'fill="{PARCHMENT_IVORY}" opacity="0.52"/>',
        f'<ellipse cx="{_fmt(w * 0.72)}" cy="{_fmt(h * 0.16)}" rx="{_fmt(w * 0.13)}" ry="{_fmt(h * 0.05)}" '
        f'fill="{PARCHMENT_IVORY}" opacity="0.44"/>',
        # Distant warm sandstone hill silhouettes
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.22)},{_fmt(ground_y - h * 0.12)} '
        f'{_fmt(w * 0.48)},{_fmt(ground_y - h * 0.03)} T{w},{_fmt(ground_y - h * 0.05)} '
        f'L{w},{h} L0,{h} Z" fill="{SANDSTONE}" opacity="0.45"/>',
        # Ground plane
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16.0)} {w},{_fmt(ground_y)} '
        f'L{w},{h} L0,{h} Z" fill="url(#{uid}_gnd)"/>',
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16.0)} {w},{_fmt(ground_y)}" '
        f'fill="none" stroke="{INK_EARTH}" stroke-width="2.2" stroke-dasharray="22 10" opacity="0.48"/>',
    ]

    if vw == "front":
        # Centered archer cast shadow + subtle perspective battlefield lines converging to center
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.865)}" rx="{_fmt(w * 0.11)}" ry="{_fmt(h * 0.026)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.30"/>'
        )
    elif vw == "3/4":
        # Diagonal 2.5D depth ground ridge + staggered cast shadows (back-left archer, front-right target)
        parts.append(
            f'<line x1="{_fmt(w * 0.06)}" y1="{_fmt(h * 0.77)}" x2="{_fmt(w * 0.94)}" y2="{_fmt(h * 0.91)}" '
            f'stroke="{INK_EARTH}" stroke-width="1.6" stroke-dasharray="16 12" opacity="0.30"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.175)}" cy="{_fmt(h * 0.795)}" rx="{_fmt(w * 0.072)}" ry="{_fmt(h * 0.019)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.26"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.815)}" cy="{_fmt(h * 0.862)}" rx="{_fmt(w * 0.112)}" ry="{_fmt(h * 0.026)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.30"/>'
        )
    else:
        # Classic side-view cast shadows under archer and target
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.16)}" cy="{_fmt(h * 0.855)}" rx="{_fmt(w * 0.085)}" ry="{_fmt(h * 0.022)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.84)}" cy="{_fmt(h * 0.855)}" rx="{_fmt(w * 0.105)}" ry="{_fmt(h * 0.024)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
        )

    return "\n".join(parts)



_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)

def arrow_multiply_frame(
    archer: str = "rama",
    target: str = "ravana",
    phase: float = 0.55,
    split_count: int = 15,
    style: str = "divine_gold",
    width: int = 1280,
    height: int = 720,
    spread_deg: float = 28.0,
    crayon_grain: bool = True,
    uid: Optional[str] = None,
    view: str = "side",
) -> str:
    """Render a complete standalone SVG scene showing an archer firing a multiplying arrow volley.

    Parameters
    ----------
    archer : str
        Canon character name (default `"rama"`).
    target : str
        Canon target character name in `"side"` and `"3/4"` views (default `"ravana"`).
        In `"front"` view, the camera takes the target's POV as the volley bursts head-on.
    phase : float
        Animation phase in `[0.0, 1.0]`.
    split_count : int
        Total arrows in the multiplied volley (clamped `3..35`).
    style : str
        One of `ARROW_MULTIPLY_STYLES`.
    width, height : int
        Output canvas dimensions (default `1280 x 720`).
    spread_deg : float
        Angular spread of the multiplying fan in degrees.
    crayon_grain : bool
        If True and `anime_fx_crayon_grain` is available, adds a subtle warm-crayon overlay.
    uid : Optional[str]
        Optional unique prefix for SVG `<defs>` IDs.
    view : str
        Camera perspective: `"side"` (default), `"3/4"`, or `"front"`.
    """
    W = max(320, int(_finite(width, 1280)))
    H = max(200, int(_finite(height, 720)))
    p = _clamp01(_finite(phase, 0.55))
    st_key = _norm_style(style)
    pal = STYLE_PALETTES[st_key]
    tag = _clean_uid(uid, prefix="amscene")
    vw = _norm_view(view)

    layers: List[str] = [_battlefield_backdrop_svg(W, H, pal, tag, view=vw)]

    unit_sc = min(W / 1280.0, H / 720.0)
    char_scale = unit_sc * 0.295

    if vw == "front":
        # Centered front-facing archer anchored to ground shadow (H * 0.865) across all aspect ratios
        archer_sc = char_scale * 1.02
        ground_y_front = H * 0.865
        archer_x = W * 0.50
        archer_y = ground_y_front - 945.2 * archer_sc
        archer_obj = _build_scene_character(
            archer, facing=1, role="archer", phase=p, uid=f"{tag}_arch", view="front"
        )
        archer_svg = _place_character_safe(archer_obj, archer_x, archer_y, scale=archer_sc)
        if archer_svg:
            layers.append(f'<g id="{tag}_archer_layer">\n{archer_svg}\n</g>')

        bow_x, bow_y = _archer_front_wrist_screen(
            archer_obj, archer_x, archer_y, archer_sc, view="front",
            fallback_xy=(archer_x, archer_y + 203.4 * archer_sc),
        )
        bow_y = _clamp(bow_y + 131.6 * archer_sc, archer_y + 227.3 * archer_sc, archer_y + 370.9 * archer_sc)
        layers.append(_render_fallback_archer_bow(bow_x, bow_y, unit_sc * 0.84, pal, view="front", phase=p))

        start_xy = (bow_x, bow_y)
        # Radial reach spans cleanly toward the viewer edges
        target_xy = (bow_x, bow_y + min(W, H) * 0.46)
        layers.append(
            render_multiplying_arrows(
                phase=p,
                start_xy=start_xy,
                target_xy=target_xy,
                split_count=split_count,
                style=st_key,
                spread_deg=spread_deg,
                scale=unit_sc * 1.0,
                uid=f"{tag}_fx",
                view="front",
            )
        )

    elif vw == "3/4":
        # Diagonal 2.5D depth: archer & target anchored cleanly to their ground shadows
        archer_sc = char_scale * 0.86
        archer_x = W * 0.175
        archer_y = H * 0.795 - 1050.0 * archer_sc

        target_sc = char_scale * 1.02
        target_x = W * 0.815
        target_y = H * 0.862 - 933.2 * target_sc

        archer_obj = _build_scene_character(
            archer, facing=1, role="archer", phase=p, uid=f"{tag}_arch", view="3/4"
        )
        target_obj = _build_scene_character(
            target, facing=-1, role="target", phase=p, uid=f"{tag}_tgt", view="3/4"
        )

        archer_svg = _place_character_safe(archer_obj, archer_x, archer_y, scale=archer_sc)
        target_svg = _place_character_safe(target_obj, target_x, target_y, scale=target_sc)

        # Back-to-front composition: archer (back-left) -> bow -> target (front-right) -> 2.5D arrow swarm
        if archer_svg:
            layers.append(f'<g id="{tag}_archer_layer">\n{archer_svg}\n</g>')

        bow_x, bow_y = _archer_front_wrist_screen(
            archer_obj, archer_x, archer_y, archer_sc, view="3/4",
            fallback_xy=(archer_x + 280.0 * archer_sc, archer_y + 26.0 * archer_sc),
        )
        layers.append(_render_fallback_archer_bow(bow_x, bow_y, unit_sc * 0.78, pal, view="3/4", phase=p))

        if target_svg:
            layers.append(f'<g id="{tag}_target_layer">\n{target_svg}\n</g>')

        start_xy = (bow_x + 4.0 * unit_sc, bow_y)
        target_xy = (W * 0.785, target_y + 270.4 * target_sc)
        layers.append(
            render_multiplying_arrows(
                phase=p,
                start_xy=start_xy,
                target_xy=target_xy,
                split_count=split_count,
                style=st_key,
                spread_deg=spread_deg,
                scale=unit_sc * 1.0,
                uid=f"{tag}_fx",
                view="3/4",
            )
        )

    else:
        # Classic side view anchored firmly to ground shadow (H * 0.855) & char_scale
        # (100% identical on 1280x720 landscape AND zero floating on 1080x1920 vertical Shorts!)
        ground_y_side = H * 0.855
        base_y = ground_y_side - 927.46 * char_scale
        archer_x = W * 0.155
        target_x = W * 0.845

        archer_obj = _build_scene_character(
            archer, facing=1, role="archer", phase=p, uid=f"{tag}_arch", view="side"
        )
        target_obj = _build_scene_character(
            target, facing=-1, role="target", phase=p, uid=f"{tag}_tgt", view="side"
        )

        target_svg = _place_character_safe(target_obj, target_x, base_y, scale=char_scale)
        archer_svg = _place_character_safe(archer_obj, archer_x, base_y, scale=char_scale)

        if target_svg:
            layers.append(f'<g id="{tag}_target_layer">\n{target_svg}\n</g>')
        if archer_svg:
            layers.append(f'<g id="{tag}_archer_layer">\n{archer_svg}\n</g>')

        bow_x, bow_y = _archer_front_wrist_screen(
            archer_obj, archer_x, base_y, char_scale, view="side",
            fallback_xy=(archer_x + 345.0 * char_scale, base_y + 18.0 * char_scale),
        )
        start_xy = (bow_x + 4.0 * unit_sc, bow_y)
        target_xy = (W * 0.805, base_y + 170.85 * char_scale)

        bow_sc = unit_sc * 0.86
        layers.append(_render_fallback_archer_bow(bow_x, bow_y, bow_sc, pal, view="side", phase=p))

        layers.append(
            render_multiplying_arrows(
                phase=p,
                start_xy=start_xy,
                target_xy=target_xy,
                split_count=split_count,
                style=st_key,
                spread_deg=spread_deg,
                scale=unit_sc * 1.0,
                uid=f"{tag}_fx",
                view="side",
            )
        )

    if crayon_grain:
        try:
            import anime_fx_crayon_grain as _grain

            layers.append(
                _grain.crayon_paper_grain_overlay(
                    w=W, h=H, t=p, intensity=0.16, tone="parchment", seed=19, uid=f"{tag}_grn"
                )
            )
        except Exception:
            pass

    body = "\n".join(layers)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f"<defs>{_CRAYON_FILTER_DEF}</defs>\n"
        f"{body}\n"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 7. 2-ROW WARM-PARCHMENT CATALOG SHEET: render_arrow_multiply_catalog_sheet
# ---------------------------------------------------------------------------


def render_arrow_multiply_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: str = "side",
) -> str:
    """Render a 2-row warm-parchment showcase catalog sheet of the Multiplying Arrows Engine.

    Row 1: 5-stage multiplication progression (`t = 0.10, 0.28, 0.48, 0.70, 0.92`) in `divine_gold`.
    Row 2: All 5 elemental volley styles (`divine_gold`, `agni_fire`, `vayu_wind`,
           `indra_thunder`, `maya_shadow`) at peak sky-filling barrage (`t = 0.62`).

    Supports full 3-view parity via `view` (`"side"`, `"3/4"`, or `"front"`).
    """
    wi = max(640, int(_finite(width, 1920)))
    hi = max(360, int(_finite(height, 1080)))
    vw = _norm_view(view)
    vw_slug = vw.replace("/", "_")
    vw_label = {"side": "SIDE VIEW", "3/4": "3/4 DEPTH VIEW", "front": "FRONT RADIAL VIEW"}[vw]

    margin_x = max(26, int(wi * 0.020))
    header_h = max(84, int(hi * 0.102))
    footer_m = max(20, int(hi * 0.022))
    gap_x = max(14, int(wi * 0.011))
    gap_y = max(18, int(hi * 0.020))
    row_banner_h = max(26, int(hi * 0.027))

    cols = 5
    card_w = (wi - 2 * margin_x - gap_x * (cols - 1)) / float(cols)
    avail_h = hi - header_h - footer_m - gap_y - 2 * row_banner_h
    card_h = avail_h / 2.0
    label_h = max(56.0, card_h * 0.18)
    stage_h = card_h - label_h - 14.0

    def _card_endpoints(sx: float, sy: float, sw: float, sh: float) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        if vw == "front":
            cx_c = sx + sw * 0.50
            cy_c = sy + sh * 0.50
            return ((cx_c, cy_c), (cx_c, cy_c + min(sw, sh) * 0.46))
        if vw == "3/4":
            return ((sx + sw * 0.11, sy + sh * 0.34), (sx + sw * 0.88, sy + sh * 0.72))
        return ((sx + sw * 0.10, sy + sh * 0.56), (sx + sw * 0.90, sy + sh * 0.52))

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wi} {hi}" width="{wi}" height="{hi}">',
        f'  <defs>{_CRAYON_FILTER_DEF}</defs>',
        f'  <rect x="0" y="0" width="{wi}" height="{hi}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="12" y="12" width="{wi - 24}" height="{hi - 24}" rx="14" '
        f'fill="none" stroke="{INK_INDIGO}" stroke-width="3.2"/>',
        f'  <rect x="19" y="19" width="{wi - 38}" height="{hi - 38}" rx="9" '
        f'fill="none" stroke="{FOLK_OCHRE}" stroke-width="1.5"/>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.48)}" font-family="Georgia, serif" '
        f'font-size="{max(22, int(hi * 0.029))}" font-weight="700" fill="{INK_INDIGO}">'
        f"MULTIPLYING ARROWS MID-FLIGHT ENGINE ({vw_label})</text>",
        f'  <text x="{margin_x}" y="{int(header_h * 0.78)}" font-family="sans-serif" '
        f'font-size="{max(13, int(hi * 0.014))}" fill="{INK_EARTH}">'
        f"Kit v{KIT_VERSION} • 5-Stage Multiplication Progression &amp; 5 Elemental Volley Styles • 3-View Parity ({html.escape(vw)}) • 100% Warm-Crayon Palette</text>",
        f'  <line x1="{margin_x}" y1="{header_h - 8}" x2="{wi - margin_x}" y2="{header_h - 8}" '
        f'stroke="{FOLK_OCHRE}" stroke-width="2.2"/>',
    ]

    # ---- ROW 1: 5-Stage Multiplication Progression ----
    r1_banner_y = header_h + 2
    r1_cards_y = r1_banner_y + row_banner_h
    parts.append(
        f'  <text x="{margin_x}" y="{r1_banner_y + int(row_banner_h * 0.72)}" font-family="Georgia, serif" '
        f'font-size="{max(14, int(hi * 0.0155))}" font-weight="700" fill="{INK_INDIGO}">'
        f"ROW 1 • 5-STAGE MULTIPLICATION PROGRESSION (DIVINE GOLD · 15-ARROW VOLLEY · {vw_label})</text>"
    )

    row1_stages = (
        ("0.10", "SINGLE LAUNCH", "0.00-0.22 · 1 divine arrow", 0.10),
        ("0.25", "RING 1 PULSE (1->3)", "t=0.22 · primary split ring", 0.25),
        ("0.42", "RING 2 PULSE (3->15)", "t=0.38 · 15-arrow burst", 0.42),
        ("0.68", "STAGGERED BARRAGE", "lead/trail + wind streaks", 0.68),
        ("0.92", "CONVERGENCE IMPACT", "0.85-1.00 · impact bursts", 0.92),
    )

    fx_sc_card = min(card_w / 360.0, stage_h / 280.0) * (0.64 if vw == "front" else 0.72)

    for idx, (ph_lbl, title, sub, ph_val) in enumerate(row1_stages):
        cx_card = margin_x + idx * (card_w + gap_x)
        cy_card = r1_cards_y
        sx = cx_card + 8.0
        sy = cy_card + 8.0
        sw = card_w - 16.0
        clip_id = f"amf_cat_{vw_slug}_r1_clip_{idx}"
        uid_p = f"amf_cat_{vw_slug}_r1_{idx}"

        st_pt, tg_pt = _card_endpoints(sx, sy, sw, stage_h)

        fx_svg = render_multiplying_arrows(
            phase=ph_val,
            start_xy=st_pt,
            target_xy=tg_pt,
            split_count=15,
            style="divine_gold",
            spread_deg=30.0,
            scale=fx_sc_card,
            uid=uid_p,
            view=vw,
        )
        strip_y = cy_card + card_h - label_h
        parts.append(f'  <g class="arrow-catalog-r1" data-view="{html.escape(vw)}" data-phase="{ph_val:.2f}">')
        parts.append(
            f'    <defs><clipPath id="{clip_id}"><rect x="{_fmt(sx)}" y="{_fmt(sy)}" '
            f'width="{_fmt(sw)}" height="{_fmt(stage_h)}" rx="8"/></clipPath></defs>'
        )
        parts.append(
            f'    <rect x="{_fmt(cx_card)}" y="{_fmt(cy_card)}" width="{_fmt(card_w)}" height="{_fmt(card_h)}" '
            f'rx="11" fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        )
        parts.append(
            f'    <rect x="{_fmt(sx)}" y="{_fmt(sy)}" width="{_fmt(sw)}" height="{_fmt(stage_h)}" '
            f'rx="8" fill="{PARCHMENT_AGED}" stroke="{FOLK_OCHRE}" stroke-width="1.3"/>'
        )
        # Subtle launch & target markers
        parts.append(
            f'    <circle cx="{_fmt(st_pt[0])}" cy="{_fmt(st_pt[1])}" r="6" '
            f'fill="none" stroke="{SANDSTONE}" stroke-width="1.3" stroke-dasharray="3 3"/>'
        )
        if vw != "front":
            parts.append(
                f'    <circle cx="{_fmt(tg_pt[0])}" cy="{_fmt(tg_pt[1])}" r="8" '
                f'fill="none" stroke="{TERRACOTTA}" stroke-width="1.3" stroke-dasharray="3 3" opacity="0.55"/>'
            )
        parts.append(f'    <g clip-path="url(#{clip_id})">{fx_svg}</g>')
        parts.append(
            f'    <rect x="{_fmt(cx_card + 2)}" y="{_fmt(strip_y)}" width="{_fmt(card_w - 4)}" '
            f'height="{_fmt(label_h - 2)}" rx="8" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{_fmt(cx_card + 2)}" y1="{_fmt(strip_y)}" '
            f'x2="{_fmt(cx_card + card_w - 2)}" y2="{_fmt(strip_y)}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.2" opacity="0.45"/>'
        )
        parts.append(
            f'    <rect x="{_fmt(cx_card + 10)}" y="{_fmt(strip_y + 10)}" width="46" height="24" rx="5" '
            f'fill="{TEMPLE_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.3"/>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 33)}" y="{_fmt(strip_y + 27)}" text-anchor="middle" '
            f'font-family="monospace" font-size="12.5" font-weight="700" fill="{INK_INDIGO}">{ph_lbl}</text>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 64)}" y="{_fmt(strip_y + 26)}" font-family="Georgia, serif" '
            f'font-size="13.5" font-weight="700" fill="{INK_INDIGO}">{html.escape(title)}</text>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 64)}" y="{_fmt(strip_y + 44)}" font-family="monospace" '
            f'font-size="11.0" fill="{INK_EARTH}">{html.escape(sub)}</text>'
        )
        parts.append("  </g>")

    # ---- ROW 2: All 5 Elemental Volley Styles ----
    r2_banner_y = r1_cards_y + card_h + gap_y
    r2_cards_y = r2_banner_y + row_banner_h
    parts.append(
        f'  <text x="{margin_x}" y="{r2_banner_y + int(row_banner_h * 0.72)}" font-family="Georgia, serif" '
        f'font-size="{max(14, int(hi * 0.0155))}" font-weight="700" fill="{INK_INDIGO}">'
        f"ROW 2 • ALL 5 ELEMENTAL VOLLEY STYLES (PHASE 0.62 · 15-ARROW BARRAGE · {vw_label})</text>"
    )

    for idx, st_key in enumerate(ARROW_MULTIPLY_STYLES):
        pal = STYLE_PALETTES[st_key]
        cx_card = margin_x + idx * (card_w + gap_x)
        cy_card = r2_cards_y
        sx = cx_card + 8.0
        sy = cy_card + 8.0
        sw = card_w - 16.0
        clip_id = f"amf_cat_{vw_slug}_r2_clip_{idx}"
        uid_p = f"amf_cat_{vw_slug}_r2_{idx}"

        st_pt, tg_pt = _card_endpoints(sx, sy, sw, stage_h)

        fx_svg = render_multiplying_arrows(
            phase=0.62,
            start_xy=st_pt,
            target_xy=tg_pt,
            split_count=15,
            style=st_key,
            spread_deg=32.0,
            scale=fx_sc_card,
            uid=uid_p,
            view=vw,
        )
        strip_y = cy_card + card_h - label_h
        num_str = f"0{idx + 1}"
        parts.append(f'  <g class="arrow-catalog-r2" data-view="{html.escape(vw)}" data-style="{html.escape(st_key)}">')
        parts.append(
            f'    <defs><clipPath id="{clip_id}"><rect x="{_fmt(sx)}" y="{_fmt(sy)}" '
            f'width="{_fmt(sw)}" height="{_fmt(stage_h)}" rx="8"/></clipPath></defs>'
        )
        parts.append(
            f'    <rect x="{_fmt(cx_card)}" y="{_fmt(cy_card)}" width="{_fmt(card_w)}" height="{_fmt(card_h)}" '
            f'rx="11" fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        )
        parts.append(
            f'    <rect x="{_fmt(sx)}" y="{_fmt(sy)}" width="{_fmt(sw)}" height="{_fmt(stage_h)}" '
            f'rx="8" fill="{pal["sky_mid"]}" stroke="{FOLK_OCHRE}" stroke-width="1.3"/>'
        )
        parts.append(f'    <g clip-path="url(#{clip_id})">{fx_svg}</g>')
        parts.append(
            f'    <rect x="{_fmt(cx_card + 2)}" y="{_fmt(strip_y)}" width="{_fmt(card_w - 4)}" '
            f'height="{_fmt(label_h - 2)}" rx="8" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{_fmt(cx_card + 2)}" y1="{_fmt(strip_y)}" '
            f'x2="{_fmt(cx_card + card_w - 2)}" y2="{_fmt(strip_y)}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.2" opacity="0.45"/>'
        )
        parts.append(
            f'    <rect x="{_fmt(cx_card + 10)}" y="{_fmt(strip_y + 10)}" width="34" height="24" rx="5" '
            f'fill="{pal["badge"]}" stroke="{INK_INDIGO}" stroke-width="1.3"/>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 27)}" y="{_fmt(strip_y + 27)}" text-anchor="middle" '
            f'font-family="monospace" font-size="12.5" font-weight="700" fill="{pal["badge_text"]}">{num_str}</text>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 52)}" y="{_fmt(strip_y + 26)}" font-family="Georgia, serif" '
            f'font-size="13.5" font-weight="700" fill="{INK_INDIGO}">{html.escape(pal["label"])}</text>'
        )
        parts.append(
            f'    <text x="{_fmt(cx_card + 52)}" y="{_fmt(strip_y + 44)}" font-family="monospace" '
            f'font-size="11.0" fill="{INK_EARTH}">{html.escape(pal["subtitle"])}</text>'
        )
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for iconic Indian mythological Bana-Varsha (rain of arrows) and Astra-Vrishti "
        "(divine multiplying arrow volley) sequences—such as Rama vs Ravana, Arjuna vs Karna/Kauravas, "
        "or Lakshmana vs Indrajit—where a single invoked arrow pierces glowing mantra rings to multiply "
        "progressively (1 -> 3 -> 9 -> 27+) across side, 3/4, or front radial views."
    ),
    "avoid_when": (
        "Avoid during quiet dialogue, devotional meditation, single-target stealth archery, or "
        "close-quarters melee clashes where a sky-filling celestial volley would obscure acting beats."
    ),
    "narration_beats": [
        "astra_invocation",
        "bana_varsha_volley",
        "divine_escalation",
        "climax_barrage",
        "sky_darkening_salvo",
    ],
    "recommended_views": ["side", "3/4", "front"],
    "recommended_sfx": [
        "bowstring_twang_divine",
        "mantra_chime_resonance",
        "arrow_whoosh_volley",
        "celestial_wind_rush",
        "impact_thunder_thump",
    ],
}
