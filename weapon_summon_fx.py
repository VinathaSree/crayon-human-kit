"""weapon_summon_fx.py — Hand-Drawn 2.5D Shin-chan Warm-Crayon Magical Weapon Summon & Dismiss Studio.

Production SVG visual-effects module for Kit v23.0.0 Magical Weapon Summon/Dismiss & Celestial
Fist-Fight Studio. Implements magical weapon materialization (summon) and dematerialization
(dismiss/vanish) in an authentic Shin-chan warm-crayon grainy palette with Z-sandwich compositing:

5 Canonical Magical Summon/Dismiss Styles (``SUMMON_STYLES``)
-------------------------------------------------------------
  1. ``"divine_gold_motes"``   : Rotating golden mini-mandala seal + converging/dispersing
                                 antique-gold and warm parchment light motes + soft saffron
                                 flash halo + warm ink-indigo accents.
  2. ``"agni_ember_forge"``    : Swirling saffron and vermilion fire-scroll ribbons forging or
                                 dissolving the weapon into drifting embers.
  3. ``"vajra_thunder_snap"``  : Crackling ochre-gold and amber jagged hand-drawn lightning
                                 arcs snapping the weapon into or out of hand.
  4. ``"lotus_petal_bloom"``   : Swirling warm marigold and rose-lotus petals parting to reveal
                                 or whisk away the weapon.
  5. ``"asura_maya_dissolve"`` : Coiling twilight-plum, deep wine, and crimson-ember illusion
                                 smoke materializing or vanishing an Asura weapon.

10 Built-in 2.5D Warm-Crayon Weapons (``SUMMON_WEAPONS``)
---------------------------------------------------------
Standalone SVG builders centered at ``(0, 0)`` with hand-grip anchor:
``"trishula"``, ``"chakra"``, ``"gada"``, ``"vajra"``, ``"sword"``,
``"bow"``, ``"spear"``, ``"axe"``, ``"shankha"``, ``"lotus"``.

Public API
----------
- ``SUMMON_STYLES``
- ``SUMMON_WEAPONS``
- ``STYLE_PALETTES``
- ``build_weapon_svg(weapon_name="trishula", uid="wsf") -> str``
- ``render_weapon_summon_effect(weapon_svg, phase=0.5, mode="summon", style="divine_gold_motes",
                                cx=0.0, cy=0.0, scale=1.0, grainy=True, uid=None) -> str``
- ``summon_weapon_by_name(weapon_name="trishula", phase=0.5, mode="summon",
                          style="divine_gold_motes", cx=540.0, cy=540.0, scale=1.0,
                          angle_deg=0.0, grainy=True, uid=None) -> str``
- ``render_weapon_summon_catalog_sheet(w=1920, h=1080) -> str``

Design Guarantees
-----------------
- Pure Python 3 standard library only (zero third-party dependencies).
- 100% Shin-chan warm-crayon grainy palette hygiene (warm indigo ink, warm parchment, antique gold,
  saffron, vermilion, rose-lotus, and twilight-plum pigments only).
- Every ``<defs>`` ID is strictly prefixed with a unique ``uid`` (monotonic counter when omitted).
- Phase-safe clamping and finite-number guards on all numeric inputs.
"""

from __future__ import annotations

import html
import itertools
import math
import re
from typing import Callable, Dict, List, Optional, Tuple

__version__ = "27.0.0"
KIT_VERSION = "27.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "SUMMON_STYLES",
    "SUMMON_WEAPONS",
    "STYLE_PALETTES",
    "USAGE_NOTES",
    "build_weapon_svg",
    "resolve_figure_palm_anchor",
    "render_weapon_summon_effect",
    "summon_weapon_by_name",
    "weapon_summon_frame",
    "compute_summon_timing",
    "render_weapon_summon_catalog_sheet",
    "render_weapon_summon",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Constants (100% strict warm-crayon safe)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"        # Primary warm indigo crayon ink
INK_PLUM = "#221638"          # Deep plum-indigo shadow ink
INK_SEPIA = "#2c1d12"         # Warm sepia-umber woodcut ink
INK_EARTH = "#7a4e2c"         # Warm earthy sepia accent
SHADOW_PLUM = "#5d4466"       # Cool-warm cast shadow

PARCHMENT_MAIN = "#f4ead6"    # Primary warm storybook parchment
PARCHMENT_AGED = "#efe2c6"    # Aged parchment ground
PARCHMENT_CREAM = "#e8d5b0"   # Warm parchment-cream card strip
PARCHMENT_CORE = "#f7e9c6"    # Warm parchment light mote & radiant core
PARCHMENT_IVORY = "#faf2dc"   # Soft ivory highlight
GOLD_GLINT = "#fff3c0"        # Warm gold specular glint
SANDSTONE_WARM = "#c9b492"    # Warm sandstone midtone

SAFFRON_WARM = "#e89428"      # Swirling saffron fire & marigold petal
ANTIQUE_GOLD = "#e0b44a"      # Antique temple gold motes & mandala
BRIGHT_GOLD = "#e8c05c"       # Sunlit brass-gold highlight
AGED_GOLD = "#c8a04a"         # Weathered antique gold
FOLK_OCHRE = "#c8962c"        # Folk ochre lightning & rules
DEEP_GOLD = "#9c6b1c"         # Deep shaded gold
BRONZE_WARM = "#b9823c"       # Warm ritual bronze
AMBER_SPARK = "#d97a29"       # Warm amber thunder & ember
VERMILION_FLAME = "#c43c2e"   # Warm vermilion fire-scroll ribbon
CRIMSON_EMBER = "#b8323e"     # Warm crimson-ember asura accent
KUMKUM_RED = "#8e2a22"        # Deep folk kumkum red

ROSE_LOTUS = "#d97882"        # Warm drifting rose-lotus petal
ROSE_BLUSH = "#ebd0c8"        # Soft warm petal & conch highlight
ROSE_DEEP = "#a84458"         # Deep lotus shadow fold

TWILIGHT_PLUM = "#3b2a5a"     # Coiling twilight-plum maya smoke
DEEP_WINE = "#6e2438"         # Deep wine illusion smoke

STEEL_SILVER = "#c9cedc"      # Warm silver-steel highlight
STEEL_SLATE = "#aeb8cc"       # Muted weapon steel midtone
IRON_DUSK = "#8f9ab0"         # Shaded iron blade tone
WOOD_BARK = "#8a5a2c"         # Warm bow & spear shaft wood
WOOD_LIGHT = "#b47c44"        # Sunlit shaft highlight
LEAF_SAGE = "#4a6a4a"         # Muted lotus stem green
LEAF_LIGHT = "#769468"        # Soft lotus stem highlight

# ---------------------------------------------------------------------------
# Canonical Tuples, Style Palettes & Alias Maps
# ---------------------------------------------------------------------------
SUMMON_STYLES: Tuple[str, ...] = (
    "divine_gold_motes",
    "agni_ember_forge",
    "vajra_thunder_snap",
    "lotus_petal_bloom",
    "asura_maya_dissolve",
)

SUMMON_WEAPONS: Tuple[str, ...] = (
    "trishula",
    "chakra",
    "gada",
    "vajra",
    "sword",
    "bow",
    "spear",
    "axe",
    "shankha",
    "lotus",
)

_STYLE_ALIASES: Dict[str, str] = {
    "divine_gold_motes": "divine_gold_motes",
    "divine_light_materialize": "divine_gold_motes",
    "divine": "divine_gold_motes",
    "gold_motes": "divine_gold_motes",
    "gold": "divine_gold_motes",
    "mandala": "divine_gold_motes",
    "agni_ember_forge": "agni_ember_forge",
    "fire_burst_summon": "agni_ember_forge",
    "agni": "agni_ember_forge",
    "ember_forge": "agni_ember_forge",
    "fire": "agni_ember_forge",
    "flame": "agni_ember_forge",
    "vajra_thunder_snap": "vajra_thunder_snap",
    "thunder_forge_summon": "vajra_thunder_snap",
    "vajra": "vajra_thunder_snap",
    "thunder_snap": "vajra_thunder_snap",
    "thunder": "vajra_thunder_snap",
    "lightning": "vajra_thunder_snap",
    "lotus_petal_bloom": "lotus_petal_bloom",
    "lotus_bloom_summon": "lotus_petal_bloom",
    "lotus": "lotus_petal_bloom",
    "petal_bloom": "lotus_petal_bloom",
    "petals": "lotus_petal_bloom",
    "bloom": "lotus_petal_bloom",
    "asura_maya_dissolve": "asura_maya_dissolve",
    "dismiss_dissolve": "asura_maya_dissolve",
    "asura": "asura_maya_dissolve",
    "maya_dissolve": "asura_maya_dissolve",
    "maya": "asura_maya_dissolve",
    "smoke": "asura_maya_dissolve",
}

_WEAPON_ALIASES: Dict[str, str] = {
    "trishula": "trishula",
    "trident": "trishula",
    "chakra": "chakra",
    "sudarshana": "chakra",
    "discus": "chakra",
    "gada": "gada",
    "mace": "gada",
    "vajra": "vajra",
    "thunderbolt": "vajra",
    "sword": "sword",
    "khadga": "sword",
    "khanda": "sword",
    "blade": "sword",
    "bow": "bow",
    "kodanda": "bow",
    "dhanush": "bow",
    "spear": "spear",
    "vel": "spear",
    "shakti": "spear",
    "lance": "spear",
    "axe": "axe",
    "parashu": "axe",
    "shankha": "shankha",
    "conch": "shankha",
    "panchajanya": "shankha",
    "lotus": "lotus",
    "padma": "lotus",
}

STYLE_PALETTES: Dict[str, Dict[str, str]] = {
    "divine_gold_motes": {
        "primary": ANTIQUE_GOLD,
        "secondary": SAFFRON_WARM,
        "accent": PARCHMENT_CORE,
        "core": GOLD_GLINT,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_CORE,
        "grain_dark": DEEP_GOLD,
        "badge": ANTIQUE_GOLD,
        "label": "DIVINE GOLD MOTES",
    },
    "agni_ember_forge": {
        "primary": SAFFRON_WARM,
        "secondary": VERMILION_FLAME,
        "accent": ANTIQUE_GOLD,
        "core": PARCHMENT_CORE,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_CORE,
        "grain_dark": VERMILION_FLAME,
        "badge": VERMILION_FLAME,
        "label": "AGNI EMBER FORGE",
    },
    "vajra_thunder_snap": {
        "primary": FOLK_OCHRE,
        "secondary": AMBER_SPARK,
        "accent": BRIGHT_GOLD,
        "core": GOLD_GLINT,
        "ink": INK_INDIGO,
        "grain_light": GOLD_GLINT,
        "grain_dark": AMBER_SPARK,
        "badge": AMBER_SPARK,
        "label": "VAJRA THUNDER SNAP",
    },
    "lotus_petal_bloom": {
        "primary": SAFFRON_WARM,
        "secondary": ROSE_LOTUS,
        "accent": ROSE_BLUSH,
        "core": PARCHMENT_IVORY,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_CORE,
        "grain_dark": ROSE_LOTUS,
        "badge": ROSE_LOTUS,
        "label": "LOTUS PETAL BLOOM",
    },
    "asura_maya_dissolve": {
        "primary": TWILIGHT_PLUM,
        "secondary": DEEP_WINE,
        "accent": CRIMSON_EMBER,
        "core": SAFFRON_WARM,
        "ink": INK_PLUM,
        "grain_light": CRIMSON_EMBER,
        "grain_dark": TWILIGHT_PLUM,
        "badge": DEEP_WINE,
        "label": "ASURA MAYA DISSOLVE",
    },
}

_UID_COUNTER = itertools.count(1)
_UID_SAFE_RE = re.compile(r"[^A-Za-z0-9_-]+")


# ---------------------------------------------------------------------------
# Sanitization & Deterministic Crayon Math Helpers
# ---------------------------------------------------------------------------
def _finite(val: float, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(f) or math.isinf(f):
        return default
    return f


def _clamp01(val: float) -> float:
    f = _finite(val, 0.0)
    if f < 0.0:
        return 0.0
    if f > 1.0:
        return 1.0
    return f


def _normalize_style(style: str) -> str:
    if not isinstance(style, str):
        return "divine_gold_motes"
    key = style.strip().lower().replace("-", "_").replace(" ", "_")
    return _STYLE_ALIASES.get(key, "divine_gold_motes")


def _normalize_mode(mode: str) -> str:
    if not isinstance(mode, str):
        return "summon"
    key = mode.strip().lower()
    if key in ("dismiss", "vanish", "dematerialize", "despawn", "out", "hide"):
        return "dismiss"
    return "summon"


def _normalize_weapon(weapon_name: str) -> str:
    if not isinstance(weapon_name, str):
        return "trishula"
    key = weapon_name.strip().lower().replace("-", "_").replace(" ", "_")
    return _WEAPON_ALIASES.get(key, "trishula")


def _resolve_uid(uid: Optional[str]) -> str:
    if uid is None or not str(uid).strip():
        return f"wsf_{next(_UID_COUNTER)}"
    cleaned = _UID_SAFE_RE.sub("_", str(uid).strip()).strip("_")
    if not cleaned:
        return f"wsf_{next(_UID_COUNTER)}"
    if cleaned[0].isdigit():
        cleaned = f"u_{cleaned}"
    return cleaned


def _hash01(idx: int, salt: int = 0) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    x = math.sin((idx + 1) * 12.9898 + (salt + 1) * 78.233) * 43758.5453123
    return x - math.floor(x)


def _boil_step(phase: float) -> int:
    """Shin-chan 6-step hand-drawn boil step driven smoothly by phase."""
    return int(math.floor(_clamp01(phase) * 12.0)) % 6


def _spark_star(cx: float, cy: float, r_outer: float, fill: str, stroke: str,
                sw: float = 1.4, opacity: float = 0.92, rot_deg: float = 0.0) -> str:
    """Crisp 4-point hand-drawn warm crayon spark star."""
    r_in = r_outer * 0.28
    pts: List[str] = []
    rot = math.radians(rot_deg)
    for k in range(8):
        ang = rot + k * (math.pi / 4.0)
        rad = r_outer if (k % 2 == 0) else r_in
        pts.append(f"{cx + math.cos(ang) * rad:.1f},{cy + math.sin(ang) * rad:.1f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw:.1f}" stroke-linejoin="round" opacity="{opacity:.3f}"/>'
    )


def _lotus_petal_path(cx: float, cy: float, length: float, width: float, angle_deg: float,
                      fill: str, inner_fill: str, stroke: str, opacity: float = 0.9) -> str:
    """Hand-drawn cupped lotus / marigold petal."""
    hl = length * 0.5
    hw = width * 0.5
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({angle_deg:.1f})" opacity="{opacity:.3f}">'
        f'<path d="M 0,{-hl:.1f} Q {hw:.1f},{-hl * 0.25:.1f} {hw * 0.65:.1f},{hl * 0.55:.1f} '
        f'Q 0,{hl:.1f} {-hw * 0.65:.1f},{hl * 0.55:.1f} Q {-hw:.1f},{-hl * 0.25:.1f} 0,{-hl:.1f} Z" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M 0,{-hl * 0.68:.1f} Q {hw * 0.35:.1f},0 0,{hl * 0.52:.1f} '
        f'Q {-hw * 0.35:.1f},0 0,{-hl * 0.68:.1f} Z" fill="{inner_fill}" opacity="0.65"/>'
        f"</g>"
    )


def _crayon_grain_speckles(radius_x: float, radius_y: float, phase: float, intensity: float,
                           light_col: str, dark_col: str, ink_col: str, count: int = 34,
                           salt: int = 11) -> str:
    """Tactile Shin-chan warm-crayon paper-tooth grain speckles & micro-strokes."""
    if intensity <= 0.01:
        return ""
    boil = _boil_step(phase)
    parts: List[str] = ['<g class="crayon-grain-speckles">']
    for i in range(count):
        a = _hash01(i, salt + boil) * math.tau
        d = math.sqrt(_hash01(i + 53, salt + boil * 3))
        x = math.cos(a) * radius_x * (0.20 + 0.95 * d)
        y = math.sin(a) * radius_y * (0.20 + 0.95 * d)
        r = 1.1 + _hash01(i + 17, salt) * 2.4
        pick = i % 5
        if pick in (0, 1):
            col = light_col
            op = min(0.85, 0.32 + 0.45 * intensity)
        elif pick in (2, 3):
            col = dark_col
            op = min(0.75, 0.26 + 0.42 * intensity)
        else:
            col = ink_col
            op = min(0.50, 0.18 + 0.26 * intensity)
        if i % 3 == 0:
            # Tiny dry-crayon horizontal tooth dash
            dx = (2.2 + _hash01(i + 9, salt) * 3.8) * (1.0 if i % 2 == 0 else -1.0)
            dy = (_hash01(i + 29, salt) - 0.5) * 2.6
            parts.append(
                f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" '
                f'stroke="{col}" stroke-width="{r * 0.85:.1f}" stroke-linecap="round" opacity="{op:.3f}"/>'
            )
        else:
            parts.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" opacity="{op:.3f}"/>'
            )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 10 Built-in 2.5D Warm-Crayon Weapons (Centered at (0, 0) Hand-Grip Anchor)
# ---------------------------------------------------------------------------
def _weapon_trishula(uid: str) -> str:
    """Shiva's iconic 2.5D Trishula with hand-grip anchor at (0, 0) and sacred Damaru."""
    return (
        f'<g class="summon-weapon" data-weapon="trishula">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_tri_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{DEEP_GOLD}"/>'
        f'      <stop offset="45%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="100%" stop-color="{ANTIQUE_GOLD}"/>'
        f"    </linearGradient>"
        f'    <linearGradient id="{uid}_tri_steel" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{IRON_DUSK}"/>'
        f'      <stop offset="50%" stop-color="{STEEL_SILVER}"/>'
        f'      <stop offset="100%" stop-color="{STEEL_SLATE}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Long ceremonial shaft extending down & up from grip (0, 0)
        f'  <rect x="-5.5" y="-58" width="11" height="172" rx="4.5" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        # Vermilion & saffron hand-grip wrap centered at (0, 0)
        f'  <rect x="-7.5" y="-22" width="15" height="44" rx="4" '
        f'        fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <line x1="-6.5" y1="-12" x2="6.5" y2="-6" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
        f'  <line x1="-6.5" y1="0" x2="6.5" y2="6" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
        f'  <line x1="-6.5" y1="12" x2="6.5" y2="18" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
        # Lower spear butt-cap
        f'  <polygon points="-5.5,112 5.5,112 0,130" fill="{AGED_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
        # Sacred Damaru tied near upper neck
        f'  <g transform="translate(18,-44) rotate(14)">'
        f'    <path d="M -14,-11 L 14,-11 L 5,0 L 14,11 L -14,11 L -5,0 Z" '
        f'          fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'    <ellipse cx="0" cy="-11" rx="14" ry="3.5" fill="{PARCHMENT_CORE}" stroke="{INK_INDIGO}" stroke-width="1.8"/>'
        f'    <ellipse cx="0" cy="11" rx="14" ry="3.5" fill="{PARCHMENT_CORE}" stroke="{INK_INDIGO}" stroke-width="1.8"/>'
        f'    <line x1="-5" y1="0" x2="5" y2="0" stroke="{VERMILION_FLAME}" stroke-width="2.8"/>'
        f'    <path d="M 6,2 Q 16,10 12,20" fill="none" stroke="{VERMILION_FLAME}" stroke-width="2"/>'
        f'    <circle cx="12" cy="21" r="3" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.4"/>'
        f"  </g>"
        # Lotus collar base of prongs
        f'  <path d="M -18,-56 Q 0,-44 18,-56 L 13,-68 Q 0,-60 -13,-68 Z" '
        f'        fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linejoin="round"/>'
        # Left & right curved crescent outer prongs
        f'  <path d="M -10,-62 C -42,-68 -50,-100 -34,-128 C -30,-104 -22,-84 -8,-78 Z" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <path d="M 10,-62 C 42,-68 50,-100 34,-128 C 30,-104 22,-84 8,-78 Z" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        # Tall central lance prong
        f'  <path d="M -11,-66 L -7,-118 L 0,-152 L 7,-118 L 11,-66 Z" '
        f'        fill="url(#{uid}_tri_steel)" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'  <line x1="0" y1="-72" x2="0" y2="-136" stroke="{GOLD_GLINT}" stroke-width="2.2" stroke-linecap="round"/>'
        f'  <circle cx="0" cy="-64" r="7.5" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <circle cx="-2" cy="-66" r="2.2" fill="{GOLD_GLINT}"/>'
        f"</g>"
    )


def _weapon_chakra(uid: str) -> str:
    """Sudarshana Chakra centered on finger-hub anchor (0, 0)."""
    teeth: List[str] = []
    spokes: List[str] = []
    n_teeth = 12
    for i in range(n_teeth):
        a0 = (i / n_teeth) * math.tau
        a1 = ((i + 0.48) / n_teeth) * math.tau
        a2 = ((i + 0.92) / n_teeth) * math.tau
        r_base = 66.0
        r_tip = 96.0
        p0 = (math.cos(a0) * r_base, math.sin(a0) * r_base)
        p1 = (math.cos(a1) * r_tip, math.sin(a1) * r_tip)
        p2 = (math.cos(a2) * r_base, math.sin(a2) * r_base)
        teeth.append(
            f'<path d="M {p0[0]:.1f},{p0[1]:.1f} Q {p1[0] * 1.06:.1f},{p1[1] * 1.06:.1f} '
            f'{p1[0]:.1f},{p1[1]:.1f} L {p2[0]:.1f},{p2[1]:.1f} Z" '
            f'fill="url(#{uid}_chk_gold)" stroke="{INK_INDIGO}" stroke-width="2.5" stroke-linejoin="round"/>'
        )
        sx = math.cos(a0) * 58.0
        sy = math.sin(a0) * 58.0
        spokes.append(
            f'<line x1="{math.cos(a0) * 18:.1f}" y1="{math.sin(a0) * 18:.1f}" '
            f'x2="{sx:.1f}" y2="{sy:.1f}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        )
    return (
        f'<g class="summon-weapon" data-weapon="chakra">'
        f"  <defs>"
        f'    <radialGradient id="{uid}_chk_gold" cx="42%" cy="38%" r="62%">'
        f'      <stop offset="0%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="55%" stop-color="{ANTIQUE_GOLD}"/>'
        f'      <stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f"    </radialGradient>"
        f"  </defs>"
        f'  {"".join(teeth)}'
        f'  <circle cx="0" cy="0" r="68" fill="url(#{uid}_chk_gold)" stroke="{INK_INDIGO}" stroke-width="3.2"/>'
        f'  <circle cx="0" cy="0" r="56" fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        f'  <circle cx="0" cy="0" r="44" fill="{PARCHMENT_CORE}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  {"".join(spokes)}'
        # Central finger-spin hub at (0, 0)
        f'  <circle cx="0" cy="0" r="22" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <circle cx="0" cy="0" r="12" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <circle cx="0" cy="0" r="4.5" fill="{INK_INDIGO}"/>'
        f"</g>"
    )


def _weapon_gada(uid: str) -> str:
    """Royal temple-gold Gada (mace) with hand-grip anchor at (0, 0)."""
    flutes = "".join(
        f'<path d="M {dx:.1f},-128 Q {dx * 1.35:.1f},-92 {dx * 0.72:.1f},-56" '
        f'fill="none" stroke="{INK_INDIGO}" stroke-width="2.1" opacity="0.72"/>'
        for dx in (-26, -13, 0, 13, 26)
    )
    return (
        f'<g class="summon-weapon" data-weapon="gada">'
        f"  <defs>"
        f'    <radialGradient id="{uid}_gada_head" cx="38%" cy="34%" r="65%">'
        f'      <stop offset="0%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="48%" stop-color="{ANTIQUE_GOLD}"/>'
        f'      <stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f"    </radialGradient>"
        f'    <linearGradient id="{uid}_gada_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{DEEP_GOLD}"/>'
        f'      <stop offset="50%" stop-color="{BRIGHT_GOLD}"/>'
        f'      <stop offset="100%" stop-color="{BRONZE_WARM}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Heavy tapered shaft
        f'  <path d="M -8,-58 L 8,-58 L 6,86 L -6,86 Z" '
        f'        fill="url(#{uid}_gada_shaft)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        # Vermilion hand-grip at (0, 0)
        f'  <rect x="-8.5" y="-22" width="17" height="44" rx="4.5" '
        f'        fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <line x1="-7.5" y1="-10" x2="7.5" y2="-4" stroke="{GOLD_GLINT}" stroke-width="2.1"/>'
        f'  <line x1="-7.5" y1="4" x2="7.5" y2="10" stroke="{GOLD_GLINT}" stroke-width="2.1"/>'
        # Pommel at base
        f'  <circle cx="0" cy="94" r="12" fill="url(#{uid}_gada_head)" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        # Lotus neck collar
        f'  <path d="M -22,-54 Q 0,-42 22,-54 L 16,-66 Q 0,-58 -16,-66 Z" '
        f'        fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="2.5" stroke-linejoin="round"/>'
        # Bulbous fluted mace head
        f'  <ellipse cx="0" cy="-94" rx="42" ry="44" fill="url(#{uid}_gada_head)" stroke="{INK_INDIGO}" stroke-width="3.2"/>'
        f"  {flutes}"
        # Ornate waist band & finial spire
        f'  <rect x="-42" y="-99" width="84" height="10" rx="4" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <circle cx="-18" cy="-94" r="3" fill="{GOLD_GLINT}"/>'
        f'  <circle cx="0" cy="-94" r="3.5" fill="{GOLD_GLINT}"/>'
        f'  <circle cx="18" cy="-94" r="3" fill="{GOLD_GLINT}"/>'
        f'  <path d="M -12,-134 Q 0,-142 12,-134 L 0,-158 Z" '
        f'        fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linejoin="round"/>'
        f"</g>"
    )


def _weapon_vajra(uid: str) -> str:
    """Indra's double-ended 5-prong Vajra thunderbolt with central grip at (0, 0)."""
    def _half(sign: int) -> str:
        s = float(sign)
        return (
            # Outer curved golden prongs
            f'<path d="M -14,{s * 24:.1f} C -42,{s * 42:.1f} -44,{s * 84:.1f} -8,{s * 116:.1f} '
            f'C -26,{s * 84:.1f} -22,{s * 54:.1f} -6,{s * 34:.1f} Z" '
            f'fill="url(#{uid}_vaj_gold)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M 14,{s * 24:.1f} C 42,{s * 42:.1f} 44,{s * 84:.1f} 8,{s * 116:.1f} '
            f'C 26,{s * 84:.1f} 22,{s * 54:.1f} 6,{s * 34:.1f} Z" '
            f'fill="url(#{uid}_vaj_gold)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
            # Central spear spike
            f'<polygon points="-7,{s * 24:.1f} 7,{s * 24:.1f} 0,{s * 124:.1f}" '
            f'fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linejoin="round"/>'
            # Lotus collar ring
            f'<rect x="-18" y="{s * 18 - 5:.1f}" width="36" height="10" rx="4" '
            f'fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        )

    return (
        f'<g class="summon-weapon" data-weapon="vajra">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_vaj_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{DEEP_GOLD}"/>'
        f'      <stop offset="48%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="100%" stop-color="{ANTIQUE_GOLD}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        f"  {_half(-1)}"
        f"  {_half(1)}"
        # Central hand-grip lotus sphere at (0, 0)
        f'  <ellipse cx="0" cy="0" rx="16" ry="20" fill="url(#{uid}_vaj_gold)" stroke="{INK_INDIGO}" stroke-width="3.0"/>'
        f'  <rect x="-14" y="-6" width="28" height="12" rx="4" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <circle cx="0" cy="0" r="4.5" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="1.6"/>'
        f"</g>"
    )


def _weapon_sword(uid: str) -> str:
    """Royal curved Indian Khadga sword with wrapped hilt anchored at (0, 0)."""
    return (
        f'<g class="summon-weapon" data-weapon="sword">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_swd_blade" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{IRON_DUSK}"/>'
        f'      <stop offset="46%" stop-color="{STEEL_SILVER}"/>'
        f'      <stop offset="100%" stop-color="{STEEL_SLATE}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Broad slightly curved Khadga blade rising from crossguard
        f'  <path d="M -11,-24 L -15,-122 Q -10,-152 6,-168 Q 22,-144 17,-106 L 11,-24 Z" '
        f'        fill="url(#{uid}_swd_blade)" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
        # Central fuller & gold spine glint
        f'  <line x1="0" y1="-32" x2="1" y2="-138" stroke="{INK_INDIGO}" stroke-width="2.0" opacity="0.65"/>'
        f'  <line x1="6" y1="-36" x2="8" y2="-132" stroke="{GOLD_GLINT}" stroke-width="1.8" opacity="0.8"/>'
        # Ornate curved temple-gold crossguard
        f'  <path d="M -36,-28 Q 0,-12 36,-28 L 30,-14 Q 0,-4 -30,-14 Z" '
        f'        fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        # Wrapped deep-wine hilt strictly centered at (0, 0)
        f'  <rect x="-8" y="-20" width="16" height="40" rx="4" '
        f'        fill="{DEEP_WINE}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <line x1="-7" y1="-12" x2="7" y2="-6" stroke="{ANTIQUE_GOLD}" stroke-width="2.1"/>'
        f'  <line x1="-7" y1="-1" x2="7" y2="5" stroke="{ANTIQUE_GOLD}" stroke-width="2.1"/>'
        f'  <line x1="-7" y1="10" x2="7" y2="16" stroke="{ANTIQUE_GOLD}" stroke-width="2.1"/>'
        # Pommel disc with crimson gem
        f'  <circle cx="0" cy="28" r="11" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <circle cx="0" cy="28" r="4.5" fill="{CRIMSON_EMBER}"/>'
        f"</g>"
    )


def _weapon_bow(uid: str) -> str:
    """Double-recurved Kodanda war bow with golden grip wrap anchored at (0, 0)."""
    return (
        f'<g class="summon-weapon" data-weapon="bow">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_bow_wood" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{WOOD_BARK}"/>'
        f'      <stop offset="50%" stop-color="{WOOD_LIGHT}"/>'
        f'      <stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Taut bowstring
        f'  <line x1="68" y1="-112" x2="68" y2="112" stroke="{PARCHMENT_IVORY}" stroke-width="2.6"/>'
        f'  <line x1="68" y1="-112" x2="68" y2="112" stroke="{INK_INDIGO}" stroke-width="1.2" stroke-dasharray="6 4"/>'
        # Double-recurved bow stave curving cleanly through grip (0, 0)
        f'  <path d="M 68,-114 Q -8,-88 -4,-34 Q -20,0 -4,34 Q -8,88 68,114 '
        f'           Q 8,78 10,30 Q -4,0 10,-30 Q 8,-78 68,-114 Z" '
        f'        fill="url(#{uid}_bow_wood)" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
        # Golden hand-grip wrap strictly centered at (0, 0)
        f'  <rect x="-8" y="-17" width="16" height="34" rx="4" '
        f'        fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        # Tip finials
        f'  <circle cx="68" cy="-112" r="5.5" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
        f'  <circle cx="68" cy="112" r="5.5" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
        # Nocked ceremonial golden arrow
        f'  <line x1="80" y1="0" x2="-48" y2="0" stroke="{BRONZE_WARM}" stroke-width="4.0" stroke-linecap="round"/>'
        f'  <line x1="80" y1="0" x2="-48" y2="0" stroke="{INK_INDIGO}" stroke-width="1.3"/>'
        f'  <polygon points="-66,0 -42,-9 -48,0 -42,9" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'  <polygon points="80,0 64,-8 70,0 64,8" fill="{ROSE_LOTUS}" stroke="{INK_INDIGO}" stroke-width="1.8"/>'
        f"</g>"
    )


def _weapon_spear(uid: str) -> str:
    """Kartikeya's Vel / Divine Shakti Spear with shaft grip anchored at (0, 0)."""
    return (
        f'<g class="summon-weapon" data-weapon="spear">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_vel_head" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{DEEP_GOLD}"/>'
        f'      <stop offset="48%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="100%" stop-color="{ANTIQUE_GOLD}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Wooden-bronze shaft
        f'  <rect x="-4.5" y="-66" width="9" height="186" rx="4" '
        f'        fill="{WOOD_BARK}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        # Grip wrap at (0, 0)
        f'  <rect x="-7" y="-22" width="14" height="44" rx="4" '
        f'        fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        f'  <line x1="-6" y1="-8" x2="6" y2="-2" stroke="{VERMILION_FLAME}" stroke-width="2.2"/>'
        f'  <line x1="-6" y1="6" x2="6" y2="12" stroke="{VERMILION_FLAME}" stroke-width="2.2"/>'
        # Butt spike
        f'  <polygon points="-4.5,118 4.5,118 0,136" fill="{AGED_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        # Vermilion tassel collar
        f'  <path d="M -14,-62 Q 0,-52 14,-62 L 10,-72 Q 0,-66 -10,-72 Z" '
        f'        fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        f'  <path d="M -10,-62 Q -22,-44 -16,-28" fill="none" stroke="{VERMILION_FLAME}" stroke-width="3.2" stroke-linecap="round"/>'
        # Leaf-shaped Vel spearhead
        f'  <path d="M 0,-158 C 20,-124 24,-90 0,-68 C -24,-90 -20,-124 0,-158 Z" '
        f'        fill="url(#{uid}_vel_head)" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'  <line x1="0" y1="-74" x2="0" y2="-148" stroke="{INK_INDIGO}" stroke-width="1.8" opacity="0.7"/>'
        # Sacred three vibhuti bars & kumkum dot on Vel face
        f'  <line x1="-7" y1="-102" x2="7" y2="-102" stroke="{PARCHMENT_IVORY}" stroke-width="2.0" stroke-linecap="round"/>'
        f'  <line x1="-8" y1="-96" x2="8" y2="-96" stroke="{PARCHMENT_IVORY}" stroke-width="2.0" stroke-linecap="round"/>'
        f'  <circle cx="0" cy="-99" r="2.6" fill="{VERMILION_FLAME}"/>'
        f"</g>"
    )


def _weapon_axe(uid: str) -> str:
    """Parashurama's crescent battle-axe (Parashu) with grip anchored at (0, 0)."""
    return (
        f'<g class="summon-weapon" data-weapon="axe">'
        f"  <defs>"
        f'    <linearGradient id="{uid}_axe_blade" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{IRON_DUSK}"/>'
        f'      <stop offset="55%" stop-color="{STEEL_SILVER}"/>'
        f'      <stop offset="100%" stop-color="{PARCHMENT_IVORY}"/>'
        f"    </linearGradient>"
        f"  </defs>"
        # Hardwood shaft
        f'  <rect x="-5.5" y="-128" width="11" height="232" rx="4.5" '
        f'        fill="{WOOD_BARK}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        # Hand-grip wrap centered at (0, 0)
        f'  <rect x="-8" y="-22" width="16" height="44" rx="4" '
        f'        fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <line x1="-7" y1="-10" x2="7" y2="-4" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
        f'  <line x1="-7" y1="4" x2="7" y2="10" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
        # Ornate bronze butt cap & top finial
        f'  <rect x="-7" y="96" width="14" height="12" rx="3" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <polygon points="-5.5,-126 5.5,-126 0,-144" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        # Sweeping crescent axe blade
        f'  <path d="M 5,-112 Q 36,-116 58,-138 C 72,-104 72,-66 54,-36 Q 34,-62 5,-68 Z" '
        f'        fill="url(#{uid}_axe_blade)" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
        # Golden mounting collar & rear counter-spike
        f'  <path d="M -5,-98 L -28,-88 L -5,-78 Z" '
        f'        fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.5" stroke-linejoin="round"/>'
        f'  <rect x="-9" y="-108" width="18" height="38" rx="4" '
        f'        fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <circle cx="0" cy="-89" r="4.5" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="1.6"/>'
        f"</g>"
    )


def _weapon_shankha(uid: str) -> str:
    """Panchajanya Sacred Conch (Shankha) cradled at palm anchor (0, 0)."""
    return (
        f'<g class="summon-weapon" data-weapon="shankha">'
        f"  <defs>"
        f'    <radialGradient id="{uid}_shk_shell" cx="38%" cy="35%" r="68%">'
        f'      <stop offset="0%" stop-color="{PARCHMENT_IVORY}"/>'
        f'      <stop offset="58%" stop-color="{PARCHMENT_MAIN}"/>'
        f'      <stop offset="100%" stop-color="{SANDSTONE_WARM}"/>'
        f"    </radialGradient>"
        f"  </defs>"
        # Spiral upper spire
        f'  <path d="M -22,-34 C -16,-62 -6,-82 0,-94 C 8,-80 18,-62 24,-34 Z" '
        f'        fill="url(#{uid}_shk_shell)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        # Main bulbous shell body centered on palm grip (0, 0)
        f'  <path d="M -38,-14 C -46,24 -28,68 0,88 C 28,68 48,26 42,-16 '
        f'           C 38,-44 18,-54 0,-54 C -20,-54 -34,-40 -38,-14 Z" '
        f'        fill="url(#{uid}_shk_shell)" stroke="{INK_INDIGO}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Warm rose-blush inner lip aperture
        f'  <path d="M 12,-28 C 34,-20 38,24 14,56 C 4,32 6,-4 12,-28 Z" '
        f'        fill="{ROSE_BLUSH}" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
        # Spiral ridge lines & ornamental gold bands
        f'  <path d="M -20,-42 Q 0,-32 22,-42" fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
        f'  <path d="M -14,-60 Q 0,-52 15,-60" fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="3.0" stroke-linecap="round"/>'
        f'  <path d="M -32,-6 Q -6,6 10,-6" fill="none" stroke="{INK_INDIGO}" stroke-width="1.8" opacity="0.65"/>'
        f'  <path d="M -28,22 Q -4,34 8,22" fill="none" stroke="{INK_INDIGO}" stroke-width="1.8" opacity="0.65"/>'
        # Sacred vermilion dot & gold finial tip
        f'  <circle cx="-10" cy="4" r="4.5" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="1.4"/>'
        f'  <circle cx="0" cy="-95" r="5" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
        f"</g>"
    )


def _weapon_lotus(uid: str) -> str:
    """Sacred 2.5D blooming Padma lotus with stem grip anchored at (0, 0)."""
    back_petals = "".join(
        _lotus_petal_path(dx, -64 + abs(dx) * 0.14, 68, 30, ang, ROSE_DEEP, ROSE_LOTUS, INK_INDIGO, 0.94)
        for dx, ang in ((-38, -46), (-20, -24), (20, 24), (38, 46))
    )
    front_petals = "".join(
        _lotus_petal_path(dx, -58 + abs(dx) * 0.12, 66, 32, ang, ROSE_LOTUS, ROSE_BLUSH, INK_INDIGO, 0.98)
        for dx, ang in ((-28, -32), (28, 32), (0, 0))
    )
    return (
        f'<g class="summon-weapon" data-weapon="lotus">'
        f"  <defs>"
        f'    <radialGradient id="{uid}_lot_core" cx="50%" cy="40%" r="60%">'
        f'      <stop offset="0%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="100%" stop-color="{SAFFRON_WARM}"/>'
        f"    </radialGradient>"
        f"  </defs>"
        # Graceful curved lotus stem held at (0, 0)
        f'  <path d="M 0,-32 Q -6,8 0,68 Q 4,84 2,96" fill="none" stroke="{INK_INDIGO}" stroke-width="10" stroke-linecap="round"/>'
        f'  <path d="M 0,-32 Q -6,8 0,68 Q 4,84 2,96" fill="none" stroke="{LEAF_SAGE}" stroke-width="5.6" stroke-linecap="round"/>'
        f'  <path d="M -1,-26 Q -5,8 -1,62" fill="none" stroke="{LEAF_LIGHT}" stroke-width="1.8" stroke-linecap="round"/>'
        # Small sepal leaves at base of bloom
        f'  <path d="M 0,-34 Q -28,-22 -36,-38 Q -16,-44 0,-34 Z" fill="{LEAF_SAGE}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        f'  <path d="M 0,-34 Q 28,-22 36,-38 Q 16,-44 0,-34 Z" fill="{LEAF_SAGE}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        # Layered cupped rose-lotus petals
        f"  {back_petals}"
        # Golden stamen crown
        f'  <ellipse cx="0" cy="-64" rx="22" ry="11" fill="url(#{uid}_lot_core)" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
        f'  <circle cx="-10" cy="-66" r="2.6" fill="{GOLD_GLINT}"/>'
        f'  <circle cx="0" cy="-69" r="3.0" fill="{GOLD_GLINT}"/>'
        f'  <circle cx="10" cy="-66" r="2.6" fill="{GOLD_GLINT}"/>'
        f"  {front_petals}"
        f"</g>"
    )


_WEAPON_BUILDERS: Dict[str, Callable[[str], str]] = {
    "trishula": _weapon_trishula,
    "chakra": _weapon_chakra,
    "gada": _weapon_gada,
    "vajra": _weapon_vajra,
    "sword": _weapon_sword,
    "bow": _weapon_bow,
    "spear": _weapon_spear,
    "axe": _weapon_axe,
    "shankha": _weapon_shankha,
    "lotus": _weapon_lotus,
}


def build_weapon_svg(weapon_name: str = "trishula", uid: Optional[str] = None) -> str:
    """Build a standalone 2.5D warm-crayon weapon SVG group centered at (0, 0) hand-grip anchor."""
    w_key = _normalize_weapon(weapon_name)
    u = _resolve_uid(uid)
    return _WEAPON_BUILDERS[w_key](u)


# ---------------------------------------------------------------------------
# Style-Specific Magical Summon/Dismiss Layer Builders
# ---------------------------------------------------------------------------
def _style_divine_gold_motes(phase: float, mode: str, vis: float, intensity: float,
                             uid: str, grainy: bool) -> Tuple[str, str]:
    """Rotating golden mini-mandala seal + converging/dispersing antique-gold & warm parchment motes."""
    back: List[str] = []
    front: List[str] = []
    boil = _boil_step(phase)
    # Direction: summon converges inward (progress 0->1), dismiss disperses outward
    travel = (1.0 - phase) if mode == "summon" else phase
    spin_deg = phase * 115.0 * (1.0 if mode == "summon" else -1.0)

    # Soft saffron flash halo behind weapon
    halo_r = 128.0 + 42.0 * intensity
    halo_op = min(0.88, 0.14 + 0.72 * intensity)
    back.append(
        f'<defs>'
        f'  <radialGradient id="{uid}_dgm_halo" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_CORE}" stop-opacity="{min(0.95, 0.35 + 0.58 * intensity):.3f}"/>'
        f'    <stop offset="48%" stop-color="{SAFFRON_WARM}" stop-opacity="{min(0.72, 0.18 + 0.50 * intensity):.3f}"/>'
        f'    <stop offset="82%" stop-color="{ANTIQUE_GOLD}" stop-opacity="{min(0.35, 0.08 + 0.24 * intensity):.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{halo_r:.1f}" fill="url(#{uid}_dgm_halo)" opacity="{halo_op:.3f}"/>'
    )

    # Rotating golden mini-mandala seal
    seal_r = 62.0 + 46.0 * (0.35 + 0.65 * intensity)
    seal_op = min(0.90, 0.16 + 0.74 * intensity)
    mandala_petals: List[str] = []
    for k in range(8):
        ang = k * 45.0
        mandala_petals.append(
            f'<g transform="rotate({ang:.1f})">'
            f'<path d="M 0,{-seal_r * 0.55:.1f} Q {seal_r * 0.18:.1f},{-seal_r * 0.80:.1f} '
            f'0,{-seal_r * 1.04:.1f} Q {-seal_r * 0.18:.1f},{-seal_r * 0.80:.1f} 0,{-seal_r * 0.55:.1f} Z" '
            f'fill="{PARCHMENT_CORE}" fill-opacity="0.28" stroke="{ANTIQUE_GOLD}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="{-seal_r * 0.86:.1f}" r="3.2" fill="{INK_INDIGO}" opacity="0.65"/>'
            f"</g>"
        )
    back.append(
        f'<g transform="translate(0,0) rotate({spin_deg:.1f})" opacity="{seal_op:.3f}">'
        f'  <circle cx="0" cy="0" r="{seal_r:.1f}" fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="3.0" stroke-dasharray="12 6"/>'
        f'  <circle cx="0" cy="0" r="{seal_r * 0.78:.1f}" fill="none" stroke="{INK_INDIGO}" stroke-width="1.7" opacity="0.72"/>'
        f'  <circle cx="0" cy="0" r="{seal_r * 0.52:.1f}" fill="none" stroke="{SAFFRON_WARM}" stroke-width="2.2"/>'
        f'  {"".join(mandala_petals)}'
        f"</g>"
    )

    # Converging / dispersing antique-gold & warm parchment light motes
    n_motes = 22
    for i in range(n_motes):
        base_a = (i / n_motes) * math.tau + _hash01(i, 3) * 0.45 + spin_deg * 0.012
        dist = 18.0 + (34.0 + _hash01(i + 7, 5) * 124.0) * (0.22 + 0.78 * travel)
        mx = math.cos(base_a) * dist * 0.92
        my = math.sin(base_a) * dist * 1.15
        mr = (2.6 + _hash01(i + 19, 2) * 5.2) * (0.55 + 0.55 * intensity)
        m_op = min(0.95, 0.28 + 0.65 * intensity)
        fill = PARCHMENT_CORE if (i % 3 == 0) else ANTIQUE_GOLD
        # Motion tail pointing along converge/disperse vector
        tail_sign = 1.0 if mode == "summon" else -1.0
        tx = mx + math.cos(base_a) * (10.0 + 14.0 * intensity) * tail_sign
        ty = my + math.sin(base_a) * (10.0 + 14.0 * intensity) * tail_sign
        target = front if (i % 2 == 0) else back
        target.append(
            f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" '
            f'stroke="{SAFFRON_WARM}" stroke-width="{max(1.2, mr * 0.48):.1f}" '
            f'stroke-linecap="round" opacity="{m_op * 0.58:.3f}"/>'
        )
        if i % 4 == 0:
            target.append(_spark_star(mx, my, mr * 2.1, fill, INK_INDIGO, 1.3, m_op, rot_deg=boil * 15.0 + i * 11.0))
        else:
            target.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{fill}" '
                f'stroke="{INK_INDIGO}" stroke-width="1.3" opacity="{m_op:.3f}"/>'
            )

    if grainy:
        front.append(_crayon_grain_speckles(110.0, 145.0, phase, intensity, PARCHMENT_CORE, ANTIQUE_GOLD, INK_INDIGO, 30, 13))
    return "".join(back), "".join(front)


def _style_agni_ember_forge(phase: float, mode: str, vis: float, intensity: float,
                            uid: str, grainy: bool) -> Tuple[str, str]:
    """Swirling saffron & vermilion fire-scroll ribbons forging or dissolving into drifting embers."""
    back: List[str] = []
    front: List[str] = []
    boil = _boil_step(phase)
    travel = (1.0 - phase) if mode == "summon" else phase

    # Warm ember forge glow
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_aef_glow" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_CORE}" stop-opacity="{min(0.90, 0.30 + 0.55 * intensity):.3f}"/>'
        f'    <stop offset="45%" stop-color="{SAFFRON_WARM}" stop-opacity="{min(0.75, 0.20 + 0.52 * intensity):.3f}"/>'
        f'    <stop offset="80%" stop-color="{VERMILION_FLAME}" stop-opacity="{min(0.45, 0.10 + 0.32 * intensity):.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<ellipse cx="0" cy="0" rx="{118 + 38 * intensity:.1f}" ry="{148 + 34 * intensity:.1f}" '
        f'fill="url(#{uid}_aef_glow)"/>'
    )

    # Swirling fire-scroll ribbons (back + front helix)
    for k in range(4):
        side = -1.0 if (k % 2 == 0) else 1.0
        y_off = -95.0 + k * 54.0 + (phase * 28.0 * (-1.0 if mode == "summon" else 1.0))
        amp = (56.0 + 34.0 * intensity) * (0.45 + 0.55 * travel)
        wob = ((boil % 3) - 1) * 4.5
        col = SAFFRON_WARM if (k % 2 == 0) else VERMILION_FLAME
        inner = PARCHMENT_CORE if (k % 2 == 0) else ANTIQUE_GOLD
        rib_op = min(0.92, 0.24 + 0.68 * intensity)
        path_d = (
            f"M {side * (-amp):.1f},{y_off + 36:.1f} "
            f"C {side * (-amp * 0.4):.1f},{y_off + 4 + wob:.1f} "
            f"{side * (amp * 0.9):.1f},{y_off - 14 - wob:.1f} "
            f"{side * (amp * 0.72):.1f},{y_off - 48:.1f} "
            f"C {side * (amp * 0.52):.1f},{y_off - 72:.1f} "
            f"{side * (amp * 0.12):.1f},{y_off - 64:.1f} "
            f"{side * (amp * 0.28):.1f},{y_off - 44:.1f}"
        )
        ribbon_svg = (
            f'<g opacity="{rib_op:.3f}">'
            f'<path d="{path_d}" fill="none" stroke="{INK_INDIGO}" stroke-width="{13.5 + 4.0 * intensity:.1f}" stroke-linecap="round"/>'
            f'<path d="{path_d}" fill="none" stroke="{col}" stroke-width="{9.2 + 3.0 * intensity:.1f}" stroke-linecap="round"/>'
            f'<path d="{path_d}" fill="none" stroke="{inner}" stroke-width="{3.6 + 1.4 * intensity:.1f}" stroke-linecap="round" opacity="0.82"/>'
            f"</g>"
        )
        if k < 2:
            back.append(ribbon_svg)
        else:
            front.append(ribbon_svg)

    # Drifting forged embers & flame tongues
    for i in range(20):
        ang = _hash01(i, 21) * math.tau
        rad = 24.0 + _hash01(i + 5, 23) * (88.0 + 52.0 * travel)
        ex = math.cos(ang) * rad * 0.88
        ey = math.sin(ang) * rad * 1.18 - phase * 22.0
        er = (2.4 + _hash01(i + 11, 27) * 4.8) * (0.6 + 0.45 * intensity)
        col = VERMILION_FLAME if (i % 3 == 0) else (SAFFRON_WARM if i % 3 == 1 else PARCHMENT_CORE)
        op = min(0.95, 0.25 + 0.68 * intensity)
        target = front if (i % 2 == 0) else back
        if i % 4 == 0:
            # Tiny licking flame droplet
            target.append(
                f'<path d="M {ex:.1f},{ey - er * 2.2:.1f} Q {ex + er * 1.3:.1f},{ey:.1f} {ex:.1f},{ey + er * 1.4:.1f} '
                f'Q {ex - er * 1.3:.1f},{ey:.1f} {ex:.1f},{ey - er * 2.2:.1f} Z" '
                f'fill="{col}" stroke="{INK_INDIGO}" stroke-width="1.3" opacity="{op:.3f}"/>'
            )
        else:
            target.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{col}" '
                f'stroke="{INK_INDIGO}" stroke-width="1.2" opacity="{op:.3f}"/>'
            )

    if grainy:
        front.append(_crayon_grain_speckles(115.0, 152.0, phase, intensity, PARCHMENT_CORE, VERMILION_FLAME, INK_INDIGO, 32, 29))
    return "".join(back), "".join(front)


def _style_vajra_thunder_snap(phase: float, mode: str, vis: float, intensity: float,
                              uid: str, grainy: bool) -> Tuple[str, str]:
    """Crackling ochre-gold & amber jagged hand-drawn lightning arcs snapping weapon in/out."""
    back: List[str] = []
    front: List[str] = []
    boil = _boil_step(phase)
    travel = (1.0 - phase) if mode == "summon" else phase

    # Snap flash burst behind weapon
    burst_r = 104.0 + 48.0 * intensity
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_vts_flash" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{GOLD_GLINT}" stop-opacity="{min(0.95, 0.35 + 0.60 * intensity):.3f}"/>'
        f'    <stop offset="46%" stop-color="{FOLK_OCHRE}" stop-opacity="{min(0.68, 0.16 + 0.48 * intensity):.3f}"/>'
        f'    <stop offset="82%" stop-color="{AMBER_SPARK}" stop-opacity="{min(0.32, 0.08 + 0.22 * intensity):.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{burst_r:.1f}" fill="url(#{uid}_vts_flash)"/>'
    )

    # Jagged thunder-snap polygon ring
    ring_pts: List[str] = []
    for k in range(16):
        a = (k / 16.0) * math.tau + boil * 0.12
        rr = (54.0 + 44.0 * intensity) * (1.22 if k % 2 == 0 else 0.78)
        ring_pts.append(f"{math.cos(a) * rr:.1f},{math.sin(a) * rr * 1.12:.1f}")
    back.append(
        f'<polygon points="{" ".join(ring_pts)}" fill="{GOLD_GLINT}" fill-opacity="{0.22 * intensity:.3f}" '
        f'stroke="{FOLK_OCHRE}" stroke-width="2.4" stroke-linejoin="round" opacity="{min(0.88, 0.20 + 0.66 * intensity):.3f}"/>'
    )

    # Crackling jagged hand-drawn lightning arcs
    n_arcs = 7
    for i in range(n_arcs):
        ang = (i / n_arcs) * math.tau + boil * 0.27
        r_start = 12.0 + 18.0 * travel
        r_end = 74.0 + 78.0 * (0.35 + 0.65 * intensity)
        pts: List[str] = []
        segs = 5
        for s in range(segs + 1):
            frac = s / float(segs)
            rr = r_start + (r_end - r_start) * frac
            jitter = 0.0 if (s == 0 or s == segs) else ((_hash01(i * 11 + s, 41 + boil) - 0.5) * 34.0)
            perp_x = -math.sin(ang) * jitter
            perp_y = math.cos(ang) * jitter
            px = math.cos(ang) * rr * 0.90 + perp_x
            py = math.sin(ang) * rr * 1.14 + perp_y
            pts.append(f"{px:.1f},{py:.1f}")
        pts_str = " ".join(pts)
        arc_op = min(0.95, 0.25 + 0.70 * intensity)
        bolt_svg = (
            f'<g opacity="{arc_op:.3f}">'
            f'<polyline points="{pts_str}" fill="none" stroke="{INK_INDIGO}" stroke-width="6.4" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<polyline points="{pts_str}" fill="none" stroke="{AMBER_SPARK if i % 2 == 0 else FOLK_OCHRE}" '
            f'stroke-width="4.0" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<polyline points="{pts_str}" fill="none" stroke="{GOLD_GLINT}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'
            f"</g>"
        )
        if i % 2 == 0:
            front.append(bolt_svg)
        else:
            back.append(bolt_svg)

    # Crackling spark stars around snap perimeter
    for i in range(12):
        a = _hash01(i, 47 + boil) * math.tau
        d = 28.0 + _hash01(i + 9, 51) * (92.0 + 46.0 * travel)
        sx = math.cos(a) * d * 0.92
        sy = math.sin(a) * d * 1.14
        sr = (5.0 + _hash01(i + 3, 53) * 7.0) * (0.55 + 0.55 * intensity)
        front.append(
            _spark_star(sx, sy, sr, GOLD_GLINT if i % 2 == 0 else BRIGHT_GOLD, INK_INDIGO,
                        1.4, min(0.95, 0.26 + 0.68 * intensity), rot_deg=i * 22.0 + boil * 18.0)
        )

    if grainy:
        front.append(_crayon_grain_speckles(118.0, 148.0, phase, intensity, GOLD_GLINT, AMBER_SPARK, INK_INDIGO, 30, 59))
    return "".join(back), "".join(front)


def _style_lotus_petal_bloom(phase: float, mode: str, vis: float, intensity: float,
                             uid: str, grainy: bool) -> Tuple[str, str]:
    """Swirling warm marigold & rose-lotus petals parting to reveal or whisk away the weapon."""
    back: List[str] = []
    front: List[str] = []
    boil = _boil_step(phase)
    # In summon, petals swirl outward/part as weapon reveals; in dismiss, they sweep across & whisk away
    parting = (0.28 + 0.72 * phase) if mode == "summon" else (0.28 + 0.72 * (1.0 - phase))
    swirl_deg = phase * 95.0 * (1.0 if mode == "summon" else -1.0)

    # Soft floral blush & warm marigold halo
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_lpb_glow" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{min(0.90, 0.30 + 0.56 * intensity):.3f}"/>'
        f'    <stop offset="48%" stop-color="{ROSE_BLUSH}" stop-opacity="{min(0.68, 0.18 + 0.48 * intensity):.3f}"/>'
        f'    <stop offset="82%" stop-color="{SAFFRON_WARM}" stop-opacity="{min(0.32, 0.08 + 0.22 * intensity):.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{122 + 36 * intensity:.1f}" fill="url(#{uid}_lpb_glow)"/>'
    )

    # Swirling breeze ribbons
    for r_idx in range(3):
        ry = -72.0 + r_idx * 58.0
        rx = 88.0 + 38.0 * parting
        r_op = min(0.75, 0.18 + 0.55 * intensity)
        ribbon = (
            f'<path d="M {-rx:.1f},{ry + 18:.1f} Q {-rx * 0.25:.1f},{ry - 24:.1f} '
            f'{rx * 0.32:.1f},{ry + 14:.1f} T {rx:.1f},{ry - 18:.1f}" '
            f'fill="none" stroke="{PARCHMENT_CORE}" stroke-width="5.5" stroke-linecap="round" opacity="{r_op:.3f}"/>'
            f'<path d="M {-rx:.1f},{ry + 18:.1f} Q {-rx * 0.25:.1f},{ry - 24:.1f} '
            f'{rx * 0.32:.1f},{ry + 14:.1f} T {rx:.1f},{ry - 18:.1f}" '
            f'fill="none" stroke="{ROSE_LOTUS}" stroke-width="1.8" stroke-dasharray="10 7" stroke-linecap="round" opacity="{r_op:.3f}"/>'
        )
        if r_idx == 1:
            front.append(ribbon)
        else:
            back.append(ribbon)

    # Parting swirling warm marigold & rose-lotus petals
    n_petals = 16
    for i in range(n_petals):
        ang = (i / n_petals) * math.tau + math.radians(swirl_deg)
        dist = 34.0 + (48.0 + _hash01(i, 67) * 86.0) * parting
        px = math.cos(ang) * dist * 0.95
        py = math.sin(ang) * dist * 1.12
        plen = (22.0 + _hash01(i + 5, 71) * 18.0) * (0.65 + 0.40 * intensity)
        pwid = plen * 0.52
        p_ang = math.degrees(ang) + 65.0 + boil * 4.0
        is_marigold = (i % 2 == 0)
        fill = SAFFRON_WARM if is_marigold else ROSE_LOTUS
        inner = GOLD_GLINT if is_marigold else ROSE_BLUSH
        p_op = min(0.94, 0.28 + 0.65 * intensity)
        petal_svg = _lotus_petal_path(px, py, plen, pwid, p_ang, fill, inner, INK_INDIGO, p_op)
        if i % 2 == 0:
            front.append(petal_svg)
        else:
            back.append(petal_svg)

    # Golden pollen motes
    for i in range(10):
        a = _hash01(i, 79 + boil) * math.tau
        d = 20.0 + _hash01(i + 4, 83) * 112.0
        front.append(
            f'<circle cx="{math.cos(a) * d:.1f}" cy="{math.sin(a) * d:.1f}" '
            f'r="{2.2 + _hash01(i, 89) * 2.6:.1f}" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" '
            f'stroke-width="1.0" opacity="{min(0.88, 0.25 + 0.62 * intensity):.3f}"/>'
        )

    if grainy:
        front.append(_crayon_grain_speckles(120.0, 148.0, phase, intensity, PARCHMENT_CORE, ROSE_LOTUS, INK_INDIGO, 28, 97))
    return "".join(back), "".join(front)


def _style_asura_maya_dissolve(phase: float, mode: str, vis: float, intensity: float,
                               uid: str, grainy: bool) -> Tuple[str, str]:
    """Coiling twilight-plum, deep wine & crimson-ember illusion smoke materializing/vanishing."""
    back: List[str] = []
    front: List[str] = []
    boil = _boil_step(phase)
    travel = (1.0 - phase) if mode == "summon" else phase
    coil_deg = phase * 88.0 * (-1.0 if mode == "summon" else 1.0)

    # Twilight-plum & deep wine maya vortex glow
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_amd_mist" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{CRIMSON_EMBER}" stop-opacity="{min(0.80, 0.24 + 0.52 * intensity):.3f}"/>'
        f'    <stop offset="46%" stop-color="{DEEP_WINE}" stop-opacity="{min(0.76, 0.22 + 0.52 * intensity):.3f}"/>'
        f'    <stop offset="80%" stop-color="{TWILIGHT_PLUM}" stop-opacity="{min(0.55, 0.14 + 0.38 * intensity):.3f}"/>'
        f'    <stop offset="100%" stop-color="{TWILIGHT_PLUM}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<ellipse cx="0" cy="0" rx="{126 + 38 * intensity:.1f}" ry="{150 + 36 * intensity:.1f}" '
        f'fill="url(#{uid}_amd_mist)"/>'
    )

    # Graceful dissolving rune ring locked to palm (0, 0)
    ring_r = 46.0 + 36.0 * (0.30 + 0.70 * travel)
    ring_op = min(0.84, 0.22 + 0.60 * intensity)
    back.append(
        f'<g transform="rotate({coil_deg:.1f})" opacity="{ring_op:.3f}">'
        f'  <circle cx="0" cy="0" r="{ring_r:.1f}" fill="none" stroke="{CRIMSON_EMBER}" stroke-width="2.4" stroke-dasharray="14 9"/>'
        f'  <circle cx="0" cy="0" r="{ring_r * 0.72:.1f}" fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="1.8" stroke-dasharray="7 7" opacity="0.80"/>'
        f"</g>"
    )

    # Graceful tapered maya wisps coiling delicately outward/inward from palm (0, 0)
    for k in range(6):
        ang = (k / 6.0) * math.tau + math.radians(coil_deg)
        r_in = 16.0 + 18.0 * travel
        r_mid = 52.0 + 30.0 * intensity
        r_out = 88.0 + 44.0 * travel
        x0, y0 = math.cos(ang) * r_in, math.sin(ang) * r_in
        x1, y1 = math.cos(ang + 0.55) * r_mid, math.sin(ang + 0.55) * r_mid * 1.08
        x2, y2 = math.cos(ang + 1.10) * r_out, math.sin(ang + 1.10) * r_out * 1.08 - 18.0 * travel
        col = TWILIGHT_PLUM if (k % 2 == 0) else DEEP_WINE
        wisp_op = min(0.72, 0.20 + 0.48 * intensity)
        wisp = (
            f'<g opacity="{wisp_op:.3f}">'
            f'<path d="M {x0:.1f},{y0:.1f} Q {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="{7.2 + 2.4 * intensity:.1f}" stroke-linecap="round" opacity="0.55"/>'
            f'<path d="M {x0:.1f},{y0:.1f} Q {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{4.8 + 1.8 * intensity:.1f}" stroke-linecap="round"/>'
            f'<path d="M {x0:.1f},{y0:.1f} Q {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{CRIMSON_EMBER if k % 2 == 0 else ANTIQUE_GOLD}" stroke-width="1.8" stroke-dasharray="8 6" stroke-linecap="round" opacity="0.86"/>'
            f"</g>"
        )
        if k < 3:
            back.append(wisp)
        else:
            front.append(wisp)

    # Dissolving warm-gold & crimson-ember shards drifting upward from palm
    for i in range(16):
        a = _hash01(i, 101) * math.tau + math.radians(coil_deg * 0.45)
        d = 24.0 + _hash01(i + 7, 103) * (66.0 + 48.0 * travel)
        sx = math.cos(a) * d * 0.90
        sy = math.sin(a) * d * 1.06 - 24.0 * travel
        sr = (4.2 + _hash01(i + 3, 107) * 5.2) * (0.55 + 0.50 * intensity)
        puff_col = TWILIGHT_PLUM if (i % 3 == 0) else (DEEP_WINE if i % 3 == 1 else CRIMSON_EMBER)
        p_op = min(0.78, 0.22 + 0.54 * intensity)
        target = front if (i % 3 == 0) else back
        if i % 2 == 0:
            target.append(
                _spark_star(sx, sy, sr * 1.35, ANTIQUE_GOLD if i % 4 == 0 else CRIMSON_EMBER, INK_PLUM,
                            1.1, min(0.92, 0.28 + 0.62 * intensity), rot_deg=boil * 14.0 + i * 19.0)
            )
        else:
            target.append(
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{puff_col}" '
                f'stroke="{INK_PLUM}" stroke-width="1.4" opacity="{p_op:.3f}"/>'
            )

    if grainy:
        front.append(_crayon_grain_speckles(122.0, 152.0, phase, intensity, CRIMSON_EMBER, TWILIGHT_PLUM, INK_PLUM, 34, 109))
    return "".join(back), "".join(front)


_STYLE_RENDERERS = {
    "divine_gold_motes": _style_divine_gold_motes,
    "agni_ember_forge": _style_agni_ember_forge,
    "vajra_thunder_snap": _style_vajra_thunder_snap,
    "lotus_petal_bloom": _style_lotus_petal_bloom,
    "asura_maya_dissolve": _style_asura_maya_dissolve,
}


def _view_ring_metrics(view: Optional[str] = None) -> Tuple[float, float, float]:
    """Return 2.5D perspective (rx_scale, ry_scale, tilt_deg) for front, 3/4, and side views."""
    v = str(view or "front").strip().lower()
    if v in ("side", "profile"):
        return (0.84, 1.04, -14.0)
    if v in ("3/4", "three_quarter", "tq"):
        return (0.92, 1.02, -8.0)
    return (1.00, 1.00, 0.0)


def _render_residual_motes_only(
    style: str,
    phase: float,
    mode: str,
    grainy: bool,
    uid: str,
    view: Optional[str] = None,
) -> str:
    """When vis <= 0.02: render ONLY fading residual motes (ZERO weapon_svg — truly empty hand)."""
    pal = STYLE_PALETTES[style]
    boil = _boil_step(phase)
    rx_s, ry_s, tilt_d = _view_ring_metrics(view)
    is_dismiss = (mode == "dismiss")
    parts: List[str] = [
        f"<defs>"
        f'  <radialGradient id="{uid}_res_glow" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY if is_dismiss else pal["core"]}" stop-opacity="{0.42 if is_dismiss else 0.48:.2f}"/>'
        f'    <stop offset="55%" stop-color="{ANTIQUE_GOLD if is_dismiss else pal["primary"]}" stop-opacity="0.22"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>",
        f'<circle cx="0" cy="0" r="76" fill="url(#{uid}_res_glow)"/>',
        f'<g transform="rotate({tilt_d:.1f}) scale({rx_s:.3f},{ry_s:.3f})">'
        f'  <circle cx="0" cy="0" r="{54 if is_dismiss else 46}" fill="none" stroke="{ANTIQUE_GOLD if is_dismiss else pal["primary"]}" '
        f'          stroke-width="2.0" stroke-dasharray="10 9" opacity="{0.40 if is_dismiss else 0.50:.2f}"/>'
        f'  <circle cx="0" cy="0" r="{34 if is_dismiss else 30}" fill="none" stroke="{PARCHMENT_IVORY}" '
        f'          stroke-width="1.4" stroke-dasharray="6 8" opacity="0.46"/>'
        f"</g>",
    ]
    for i in range(16):
        a = (i / 16.0) * math.tau + _hash01(i, 131) * 0.45
        d = 18.0 + _hash01(i + 5, 137) * 82.0
        mx = math.cos(a) * d * rx_s
        # In dismiss residual, motes gently buoy upward from the empty palm
        upward_lift = (34.0 + _hash01(i + 13, 143) * 58.0) if is_dismiss else 0.0
        my = math.sin(a) * d * 1.04 - upward_lift
        mr = 2.2 + _hash01(i + 9, 139) * 3.8
        col = PARCHMENT_IVORY if (i % 3 == 0) else (ANTIQUE_GOLD if i % 3 == 1 else pal["secondary"])
        op = 0.34 + _hash01(i + 2, 149) * 0.40
        if is_dismiss and i % 2 == 0:
            parts.append(
                f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{my + 12.0 + mr * 1.6:.1f}" '
                f'stroke="{SAFFRON_WARM}" stroke-width="{max(1.0, mr * 0.45):.1f}" stroke-linecap="round" opacity="{op * 0.52:.3f}"/>'
            )
        if i % 4 == 0:
            parts.append(_spark_star(mx, my, mr * 2.1, col, pal["ink"], 1.2, op, rot_deg=boil * 15.0 + i * 17.0))
        elif style == "lotus_petal_bloom" and i % 3 == 1:
            parts.append(_lotus_petal_path(mx, my, 16.0, 9.0, math.degrees(a) + 45.0, col, pal["accent"], pal["ink"], op))
        else:
            parts.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{col}" '
                f'stroke="{pal["ink"]}" stroke-width="1.1" opacity="{op:.3f}"/>'
            )
    if grainy:
        parts.append(_crayon_grain_speckles(78.0, 96.0, phase, 0.35, pal["grain_light"], pal["grain_dark"], pal["ink"], 16, 151))
    return "".join(parts)


def compute_summon_timing(phase: float, mode: str = "summon") -> Dict[str, object]:
    """Compute Sakuga 3-stage hand-anchored materialization, arm-catch recoil & smooth dismiss timing.

    Stages (indexed by visibility ``vis = phase`` for summon, ``1.0 - phase`` for dismiss):
      - ``vis <= 0.02``          : ``"residual"`` (empty palm + soft fading/ascending golden-ivory motes only)
      - ``0.02 < vis <= 0.35``   : ``"rune_formation"`` (dual counter-rotating sacred mantra rings + Kaneda spark ribbons)
      - ``0.35 < vis <= 0.75``   : ``"crystallize_forge"`` (weapon crystallizing with Kaneda trails + rising ember ribbons)
      - ``0.75 < vis < 0.98``    : ``"grip_settle"`` (crisp warm-ivory assembly star-glint + natural arm-catch settle recoil)
      - ``vis >= 0.98``          : ``"settled"`` (full solid weapon + resting warm shimmer & tip glint)
    """
    p = _clamp01(phase)
    m = _normalize_mode(mode)
    vis = p if m == "summon" else (1.0 - p)

    # Sakuga Kaneda inward ribbon envelope (summon only: active 0.04..0.82, peak ~0.46)
    if m == "summon" and 0.03 < vis < 0.84:
        kaneda_u = math.sin(math.pi * _clamp01((vis - 0.03) / 0.81)) ** 0.78
    else:
        kaneda_u = 0.0

    # Crisp warm-ivory assembly star-glint envelope (summon only: peaks sharply at vis ~0.78..0.86)
    if m == "summon" and 0.64 < vis <= 0.99:
        star_glint_u = math.sin(math.pi * _clamp01((vis - 0.64) / 0.35)) ** 1.05
    else:
        star_glint_u = 0.0

    # Smooth dismiss dissolution envelope (dismiss only: peaks mid-dissolve ~0.40..0.72)
    if m == "dismiss" and 0.02 < p < 0.99:
        dissolve_u = math.sin(math.pi * _clamp01(p)) ** 0.72
    else:
        dissolve_u = 0.0

    # Natural damped arm-catch settle recoil (summon catch dip & wrist settle in 0.60..0.98)
    if m == "summon" and 0.60 < vis < 0.98:
        catch_t = _clamp01((vis - 0.60) / 0.38)
        damped = math.exp(-3.4 * catch_t) * math.sin(catch_t * math.pi * 2.1)
        recoil_dy = round(5.6 * math.sin(catch_t * math.pi) * math.exp(-2.1 * catch_t), 3)
        recoil_dx = round(-2.4 * damped, 3)
        recoil_rot = round(-6.2 * damped, 3)
        recoil_scale = round(1.0 + 0.068 * math.exp(-3.1 * catch_t) * math.sin(catch_t * math.pi * 1.75), 4)
    elif m == "dismiss" and 0.02 < vis < 0.98:
        # Subtle weightless upward buoy lift as weapon dissolves into embers
        recoil_dx = 0.0
        recoil_dy = round(-5.2 * (1.0 - vis), 3)
        recoil_rot = round(2.8 * (1.0 - vis), 3)
        recoil_scale = round(0.92 + 0.08 * vis, 4)
    else:
        recoil_dx = 0.0
        recoil_dy = 0.0
        recoil_rot = 0.0
        recoil_scale = 1.0

    if vis <= 0.02 + 1e-9:
        return {
            "stage": "residual",
            "phase": p,
            "mode": m,
            "vis": vis,
            "w_opacity": 0.0,
            "w_scale": 0.56,
            "w_rot": 0.0,
            "rune_u": 0.0,
            "crystal_u": 0.0,
            "settle_u": 0.0,
            "vortex_u": 0.0,
            "snap_u": 0.0,
            "snap_flash": 0.0,
            "glint_u": 0.0,
            "intensity": 0.0,
            "kaneda_u": 0.0,
            "star_glint_u": 0.0,
            "dissolve_u": dissolve_u,
            "recoil_dx": 0.0,
            "recoil_dy": 0.0,
            "recoil_rot": 0.0,
            "recoil_scale": 1.0,
        }

    if vis <= 0.35:
        u_rune = _clamp01((vis - 0.02) / 0.33)
        w_opacity = 0.04 + 0.28 * (u_rune ** 1.30)
        w_scale = 0.58 + 0.26 * (u_rune ** 0.85)
        rot_sign = 1.0 if m == "summon" else -1.0
        w_rot = ((1.0 - u_rune) ** 1.45) * 10.0 * rot_sign
        intensity = 0.40 + 0.56 * (u_rune ** 0.82)
        return {
            "stage": "rune_formation",
            "phase": p,
            "mode": m,
            "vis": vis,
            "w_opacity": w_opacity,
            "w_scale": w_scale,
            "w_rot": w_rot,
            "rune_u": u_rune,
            "crystal_u": 0.0,
            "settle_u": 0.0,
            "vortex_u": u_rune,
            "snap_u": 0.0,
            "snap_flash": 0.0,
            "glint_u": 0.0,
            "intensity": intensity,
            "kaneda_u": kaneda_u,
            "star_glint_u": star_glint_u,
            "dissolve_u": dissolve_u,
            "recoil_dx": recoil_dx,
            "recoil_dy": recoil_dy,
            "recoil_rot": recoil_rot,
            "recoil_scale": recoil_scale,
        }

    if vis <= 0.75:
        u_cryst = _clamp01((vis - 0.35) / 0.40)
        w_opacity = min(0.98, 0.32 + 0.66 * (u_cryst ** 0.86))
        if u_cryst <= 0.72:
            w_scale = 0.84 + 0.20 * math.sin((u_cryst / 0.72) * (math.pi * 0.5))
        else:
            s_rem = _clamp01((u_cryst - 0.72) / 0.28)
            w_scale = 1.00 + 0.045 * (1.0 - s_rem)
        snap_flash = math.sin(math.pi * u_cryst) ** 1.12
        intensity = max(0.34, 0.98 - 0.40 * u_cryst)
        return {
            "stage": "crystallize_forge",
            "phase": p,
            "mode": m,
            "vis": vis,
            "w_opacity": w_opacity,
            "w_scale": w_scale,
            "w_rot": recoil_rot if m == "summon" else recoil_rot * 0.5,
            "rune_u": 1.0,
            "crystal_u": u_cryst,
            "settle_u": 0.0,
            "vortex_u": 1.0,
            "snap_u": u_cryst,
            "snap_flash": snap_flash,
            "glint_u": 0.0,
            "intensity": intensity,
            "kaneda_u": kaneda_u,
            "star_glint_u": star_glint_u,
            "dissolve_u": dissolve_u,
            "recoil_dx": recoil_dx,
            "recoil_dy": recoil_dy,
            "recoil_rot": recoil_rot,
            "recoil_scale": recoil_scale,
        }

    u_settle = _clamp01((vis - 0.75) / 0.25)
    stage = "settled" if vis >= 0.98 - 1e-9 else "grip_settle"
    settle_flash = math.sin(math.pi * _clamp01(u_settle / 0.85)) ** 1.10 if u_settle < 0.85 else 0.0
    intensity = 0.34 * (1.0 - u_settle)
    return {
        "stage": stage,
        "phase": p,
        "mode": m,
        "vis": vis,
        "w_opacity": 1.0,
        "w_scale": recoil_scale if (m == "summon" and stage == "grip_settle") else 1.0,
        "w_rot": recoil_rot if (m == "summon" and stage == "grip_settle") else 0.0,
        "rune_u": 1.0,
        "crystal_u": 1.0,
        "settle_u": u_settle,
        "vortex_u": 1.0,
        "snap_u": 1.0,
        "snap_flash": settle_flash,
        "glint_u": u_settle,
        "intensity": intensity,
        "kaneda_u": kaneda_u,
        "star_glint_u": star_glint_u,
        "dissolve_u": dissolve_u,
        "recoil_dx": recoil_dx,
        "recoil_dy": recoil_dy,
        "recoil_rot": recoil_rot,
        "recoil_scale": recoil_scale,
    }


def _render_dual_mantra_rings(
    style: str,
    phase: float,
    mode: str,
    ring_u: float,
    uid: str,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render dual counter-rotating warm-gold sacred mantra rings locked at palm (0, 0).

    Outer ring spins clockwise with 12 sacred mantra glyph ticks and 8 lotus-diamond nodes;
    inner ring spins counter-clockwise with an interlocking 6-point sacred yantra star.
    Perspective-aware across ``front``, ``3/4``, and ``side`` views.
    """
    u = _clamp01(ring_u)
    if u <= 0.02:
        return "", ""
    pal = STYLE_PALETTES[style]
    boil = _boil_step(phase)
    rx_s, ry_s, tilt_d = _view_ring_metrics(view)
    spin_sign = 1.0 if mode == "summon" else -1.0

    # Counter-rotating angles
    rot_outer = (phase * 150.0 + boil * 3.5) * spin_sign
    rot_inner = -(phase * 218.0 + boil * 4.5) * spin_sign

    r_outer = 76.0 + 52.0 * (u ** 0.78)
    r_inner = r_outer * 0.64
    op_outer = min(0.94, 0.28 + 0.66 * u)
    op_inner = min(0.92, 0.30 + 0.62 * u)

    # Outer sacred ring: 12 Vedic mantra glyph ticks + 8 lotus-diamond nodes
    glyph_ticks: List[str] = []
    for k in range(12):
        ang = k * 30.0
        a_rad = math.radians(ang)
        r0 = r_outer * 0.85
        r1 = r_outer * 0.99
        x0, y0 = math.cos(a_rad) * r0, math.sin(a_rad) * r0
        x1, y1 = math.cos(a_rad) * r1, math.sin(a_rad) * r1
        # Crisp warm-gold mantra bar + warm-ivory dot
        glyph_ticks.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{PARCHMENT_IVORY if k % 2 == 0 else BRIGHT_GOLD}" stroke-width="2.4" stroke-linecap="round"/>'
        )
        # Short sacred syllable arc tick between spokes
        a_mid = math.radians(ang + 15.0)
        r_m = r_outer * 0.92
        mx, my = math.cos(a_mid) * r_m, math.sin(a_mid) * r_m
        glyph_ticks.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{2.4 if k % 2 == 0 else 1.8:.1f}" '
            f'fill="{GOLD_GLINT}" stroke="{pal["ink"]}" stroke-width="0.9"/>'
        )

    outer_nodes: List[str] = []
    for k in range(8):
        ang = k * 45.0
        outer_nodes.append(
            f'<g transform="rotate({ang:.1f})">'
            f'  <path d="M 0,{-r_outer * 0.82:.1f} L {r_outer * 0.08:.1f},{-r_outer * 0.98:.1f} '
            f'    L 0,{-r_outer * 1.13:.1f} L {-r_outer * 0.08:.1f},{-r_outer * 0.98:.1f} Z" '
            f'    fill="{GOLD_GLINT}" stroke="{pal["ink"]}" stroke-width="1.3" stroke-linejoin="round"/>'
            f"</g>"
        )

    # Inner counter-rotating sacred ring: interlocking 6-point yantra triangles + mantra beads
    tri_up: List[str] = []
    tri_dn: List[str] = []
    for k in range(3):
        a_u = math.radians(k * 120.0 - 90.0)
        a_d = math.radians(k * 120.0 + 90.0)
        tri_up.append(f"{math.cos(a_u) * r_inner * 0.92:.1f},{math.sin(a_u) * r_inner * 0.92:.1f}")
        tri_dn.append(f"{math.cos(a_d) * r_inner * 0.92:.1f},{math.sin(a_d) * r_inner * 0.92:.1f}")

    inner_beads = "".join(
        f'<circle cx="{math.cos(math.radians(k * 30.0)) * r_inner * 0.72:.1f}" '
        f'cy="{math.sin(math.radians(k * 30.0)) * r_inner * 0.72:.1f}" r="2.2" '
        f'fill="{PARCHMENT_IVORY}" stroke="{ANTIQUE_GOLD}" stroke-width="1.0"/>'
        for k in range(12)
    )

    back_svg = (
        f'<g class="sakuga-dual-mantra-rings" transform="rotate({tilt_d:.1f}) scale({rx_s:.3f},{ry_s:.3f})">'
        f'  <defs>'
        f'    <radialGradient id="{uid}_dmr_core" cx="50%" cy="50%" r="50%">'
        f'      <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{min(0.86, 0.28 + 0.56 * u):.3f}"/>'
        f'      <stop offset="48%" stop-color="{GOLD_GLINT}" stop-opacity="{min(0.62, 0.16 + 0.44 * u):.3f}"/>'
        f'      <stop offset="82%" stop-color="{ANTIQUE_GOLD}" stop-opacity="{min(0.32, 0.08 + 0.24 * u):.3f}"/>'
        f'      <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f'    </radialGradient>'
        f'  </defs>'
        f'  <circle cx="0" cy="0" r="{r_outer * 1.18:.1f}" fill="url(#{uid}_dmr_core)"/>'
        # Outer clockwise sacred mantra ring
        f'  <g class="mantra-ring-outer" transform="rotate({rot_outer:.1f})" opacity="{op_outer:.3f}">'
        f'    <circle cx="0" cy="0" r="{r_outer:.1f}" fill="none" stroke="{pal["ink"]}" stroke-width="5.2" opacity="0.46"/>'
        f'    <circle cx="0" cy="0" r="{r_outer:.1f}" fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="3.4"/>'
        f'    <circle cx="0" cy="0" r="{r_outer * 0.94:.1f}" fill="none" stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="16 8"/>'
        f'    <circle cx="0" cy="0" r="{r_outer * 0.83:.1f}" fill="none" stroke="{SAFFRON_WARM}" stroke-width="2.0" stroke-dasharray="10 6"/>'
        f'    {"".join(glyph_ticks)}'
        f'    {"".join(outer_nodes)}'
        f'  </g>'
        # Inner counter-rotating sacred yantra ring
        f'  <g class="mantra-ring-inner" transform="rotate({rot_inner:.1f})" opacity="{op_inner:.3f}">'
        f'    <circle cx="0" cy="0" r="{r_inner:.1f}" fill="none" stroke="{pal["ink"]}" stroke-width="3.8" opacity="0.42"/>'
        f'    <circle cx="0" cy="0" r="{r_inner:.1f}" fill="none" stroke="{BRIGHT_GOLD}" stroke-width="2.4" stroke-dasharray="12 5"/>'
        f'    <polygon points="{" ".join(tri_up)}" fill="{PARCHMENT_IVORY}" fill-opacity="0.16" stroke="{ANTIQUE_GOLD}" stroke-width="2.1" stroke-linejoin="round"/>'
        f'    <polygon points="{" ".join(tri_dn)}" fill="{GOLD_GLINT}" fill-opacity="0.14" stroke="{SAFFRON_WARM}" stroke-width="2.0" stroke-linejoin="round"/>'
        f'    {inner_beads}'
        f'  </g>'
        f'</g>'
    )

    # Subtle front-layer glowing arc sweep so rings feel 3D around the palm
    front_arc = (
        f'<g class="sakuga-mantra-front-arc" transform="rotate({tilt_d:.1f}) scale({rx_s:.3f},{ry_s:.3f})" '
        f'opacity="{min(0.84, 0.24 + 0.56 * u):.3f}">'
        f'  <path d="M {-r_inner * 0.95:.1f},{r_inner * 0.28:.1f} A {r_inner:.1f},{r_inner:.1f} 0 0,0 {r_inner * 0.95:.1f},{r_inner * 0.28:.1f}" '
        f'        fill="none" stroke="{pal["ink"]}" stroke-width="4.2" stroke-linecap="round" opacity="0.34"/>'
        f'  <path d="M {-r_inner * 0.95:.1f},{r_inner * 0.28:.1f} A {r_inner:.1f},{r_inner:.1f} 0 0,0 {r_inner * 0.95:.1f},{r_inner * 0.28:.1f}" '
        f'        fill="none" stroke="{GOLD_GLINT}" stroke-width="2.2" stroke-linecap="round"/>'
        f'</g>'
    )
    return back_svg, front_arc


def _render_kaneda_spark_ribbons(
    style: str,
    phase: float,
    vis: float,
    kaneda_u: float,
    uid: str,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render inward-converging Kaneda light-trail spark ribbons snapping into palm (0, 0)."""
    ku = _clamp01(kaneda_u)
    if ku <= 0.02:
        return "", ""
    pal = STYLE_PALETTES[style]
    boil = _boil_step(phase)
    rx_s, ry_s, _tilt_d = _view_ring_metrics(view)
    # As vis advances from 0 -> 0.80, ribbons race inward and tighten into (0, 0)
    converge = _clamp01(vis / 0.80)
    back: List[str] = []
    front: List[str] = []

    n_ribbons = 7
    for k in range(n_ribbons):
        base_ang = (k / float(n_ribbons)) * math.tau + _hash01(k, 233) * 0.35 + converge * 0.85
        curve_dir = 1.0 if (k % 2 == 0) else -1.0
        # Outer tail shrinks smoothly inward while leading head snaps right into the palm (0, 0)
        r_tail = (158.0 + _hash01(k + 3, 239) * 36.0) * (1.0 - 0.56 * converge)
        r_head = max(4.0, 58.0 * ((1.0 - converge) ** 1.35))
        r_ctrl1 = r_tail * 0.72
        r_ctrl2 = r_head + (r_tail - r_head) * 0.34

        a_tail = base_ang
        a_ctrl1 = base_ang + curve_dir * (0.58 + 0.16 * _hash01(k, 241))
        a_ctrl2 = base_ang + curve_dir * (1.08 + 0.18 * _hash01(k, 251))
        a_head = base_ang + curve_dir * (1.42 + 0.12 * converge)

        x0, y0 = math.cos(a_tail) * r_tail * rx_s, math.sin(a_tail) * r_tail * ry_s
        c1x, c1y = math.cos(a_ctrl1) * r_ctrl1 * rx_s, math.sin(a_ctrl1) * r_ctrl1 * ry_s
        c2x, c2y = math.cos(a_ctrl2) * r_ctrl2 * rx_s, math.sin(a_ctrl2) * r_ctrl2 * ry_s
        xh, yh = math.cos(a_head) * r_head * rx_s, math.sin(a_head) * r_head * ry_s

        d_rib = f"M {x0:.1f},{y0:.1f} C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {xh:.1f},{yh:.1f}"
        op = min(0.95, 0.32 + 0.62 * ku)
        mid_col = BRIGHT_GOLD if (k % 3 == 0) else (SAFFRON_WARM if k % 3 == 1 else pal["primary"])
        w_core = 2.0 + 1.8 * ku

        # Kaneda spark-trail ribbon + trailing afterimage dash + bright snapping spark head
        ribbon_svg = (
            f'<g class="kaneda-spark-ribbon" opacity="{op:.3f}">'
            f'  <path d="{d_rib}" fill="none" stroke="{pal["ink"]}" stroke-width="{w_core + 4.4:.1f}" '
            f'        stroke-linecap="round" opacity="0.40"/>'
            f'  <path d="{d_rib}" fill="none" stroke="{mid_col}" stroke-width="{w_core + 2.2:.1f}" '
            f'        stroke-linecap="round"/>'
            f'  <path d="{d_rib}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{w_core:.1f}" '
            f'        stroke-linecap="round" opacity="0.94"/>'
            # Trailing Kaneda afterimage spark dashes offset slightly behind curve
            f'  <path d="M {x0 * 0.94:.1f},{y0 * 0.94:.1f} Q {c1x * 0.92:.1f},{c1y * 0.92:.1f} {c2x * 0.96:.1f},{c2y * 0.96:.1f}" '
            f'        fill="none" stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="10 9 4 8" '
            f'        stroke-linecap="round" opacity="0.78"/>'
            # Bright snapping spark head racing into palm
            f'  {_spark_star(xh, yh, 7.5 + 7.0 * ku, PARCHMENT_IVORY, pal["ink"], 1.1, min(0.98, 0.45 + 0.52 * ku), rot_deg=boil * 18.0 + k * 23.0)}'
            f'</g>'
        )
        if k % 2 == 0:
            front.append(ribbon_svg)
        else:
            back.append(ribbon_svg)

    # Palm-convergence focal pinch spark at (0, 0)
    pinch_r = 10.0 + 16.0 * ku * converge
    front.append(
        f'<g class="kaneda-palm-pinch" opacity="{min(0.96, 0.35 + 0.60 * ku):.3f}">'
        f'  <circle cx="0" cy="0" r="{pinch_r * 0.62:.1f}" fill="{PARCHMENT_IVORY}" opacity="0.82"/>'
        f'  {_spark_star(0.0, 0.0, pinch_r * 1.45, GOLD_GLINT, pal["ink"], 1.2, 0.94, rot_deg=boil * 14.0)}'
        f'</g>'
    )
    return "".join(back), "".join(front)


def _render_rune_lotus_formation(
    style: str,
    phase: float,
    mode: str,
    rune_u: float,
    uid: str,
    grainy: bool,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render Stage 1 (vis in 0.02..0.35): dual counter-rotating warm-gold sacred mantra rings locked at palm."""
    pal = STYLE_PALETTES[style]
    u = _clamp01(rune_u)
    boil = _boil_step(phase)
    spin_dir = 1.0 if mode == "summon" else -1.0
    back: List[str] = []
    front: List[str] = []

    dmr_back, dmr_front = _render_dual_mantra_rings(style, phase, mode, 0.32 + 0.68 * u, f"{uid}_dmr", view=view)
    back.append(dmr_back)
    front.append(dmr_front)

    # Luminous palm core ignition
    r_aura = 44.0 + 58.0 * (u ** 0.85)
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_rune_aura" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{0.45 + 0.45 * u:.3f}"/>'
        f'    <stop offset="48%" stop-color="{GOLD_GLINT}" stop-opacity="{0.30 + 0.40 * u:.3f}"/>'
        f'    <stop offset="80%" stop-color="{pal["primary"]}" stop-opacity="{0.14 + 0.26 * u:.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{r_aura:.1f}" fill="url(#{uid}_rune_aura)"/>'
    )

    front.append(
        _spark_star(0.0, 0.0, 15.0 + 18.0 * u, PARCHMENT_IVORY, pal["ink"], 1.3, min(0.95, 0.42 + 0.52 * u),
                    rot_deg=(u * 95.0 + boil * 6.0) * spin_dir)
    )

    if grainy:
        front.append(
            _crayon_grain_speckles(
                84.0, 96.0, phase, 0.35 + 0.45 * u,
                PARCHMENT_IVORY, pal["grain_dark"], pal["ink"], 16, 191,
            )
        )
    return "".join(back), "".join(front)


def _render_crystallize_ember_ribbons(
    style: str,
    phase: float,
    mode: str,
    crystal_u: float,
    snap_flash: float,
    uid: str,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render Stage 2 (vis in 0.35..0.75): dual mantra rings + rising warm-gold forge ember ribbons from palm."""
    pal = STYLE_PALETTES[style]
    u = _clamp01(crystal_u)
    fl = _clamp01(snap_flash)
    boil = _boil_step(phase)
    back: List[str] = []
    front: List[str] = []

    # Keep dual counter-rotating warm-gold sacred mantra rings blazing strongly through crystallization
    ring_env = max(0.30, 1.0 - 0.55 * (u ** 1.35))
    dmr_back, dmr_front = _render_dual_mantra_rings(style, phase, mode, ring_env, f"{uid}_dmr2", view=view)
    back.append(dmr_back)
    front.append(dmr_front)

    halo_r = 46.0 + 72.0 * fl
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_cryst_halo" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{min(0.92, 0.40 + 0.52 * fl):.3f}"/>'
        f'    <stop offset="46%" stop-color="{GOLD_GLINT}" stop-opacity="{min(0.70, 0.24 + 0.44 * fl):.3f}"/>'
        f'    <stop offset="80%" stop-color="{pal["primary"]}" stop-opacity="{min(0.36, 0.10 + 0.26 * fl):.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<circle cx="0" cy="0" r="{halo_r:.1f}" fill="url(#{uid}_cryst_halo)"/>'
    )

    rise_dir = -1.0 if mode == "summon" else 1.0
    for k in range(4):
        side = -1.0 if (k % 2 == 0) else 1.0
        pts: List[str] = []
        n_seg = 11
        y_start = 46.0 - 24.0 * u if mode == "summon" else -120.0 + 36.0 * u
        y_span = 175.0 * (0.55 + 0.45 * u)
        for s in range(n_seg):
            frac = s / float(n_seg - 1)
            yy = y_start + rise_dir * frac * y_span
            helix_ang = frac * math.tau * 1.15 + u * 3.2 + k * (math.pi * 0.5)
            amp = (38.0 - 16.0 * u) * (0.45 + 0.55 * math.sin(frac * math.pi))
            xx = side * math.sin(helix_ang) * amp
            pts.append(f"{xx:.1f},{yy:.1f}")
        d_rib = "M " + " L ".join(pts)
        rib_op = min(0.92, 0.32 + 0.58 * fl)
        rib_col = BRIGHT_GOLD if (k % 2 == 0) else SAFFRON_WARM
        rib_svg = (
            f'<g class="weapon-ember-ribbon" opacity="{rib_op:.3f}">'
            f'  <path d="{d_rib}" fill="none" stroke="{pal["ink"]}" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round" opacity="0.42"/>'
            f'  <path d="{d_rib}" fill="none" stroke="{rib_col}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'  <path d="{d_rib}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            f"</g>"
        )
        if k < 2:
            back.append(rib_svg)
        else:
            front.append(rib_svg)

    for i in range(12):
        frac = ((i / 12.0) + u * 0.65) % 1.0
        ey = 48.0 - frac * 185.0
        ex = math.sin(frac * math.tau * 1.5 + i * 1.3) * (18.0 + 26.0 * (1.0 - u * 0.4))
        er = (2.4 + _hash01(i, 211) * 3.4) * (0.65 + 0.45 * fl)
        op = min(0.94, 0.30 + 0.62 * math.sin(frac * math.pi))
        if i % 3 == 0:
            front.append(_spark_star(ex, ey, er * 2.1, PARCHMENT_IVORY, pal["ink"], 1.1, op, rot_deg=boil * 12.0 + i * 21.0))
        else:
            front.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{ANTIQUE_GOLD if i % 2 == 0 else PARCHMENT_IVORY}" '
                f'stroke="{pal["ink"]}" stroke-width="1.0" opacity="{op:.3f}"/>'
            )

    return "".join(back), "".join(front)


def _render_grip_settle_glint(
    style: str,
    settle_u: float,
    settle_flash: float,
    uid: str,
    star_glint_u: float = 0.0,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render Stage 3 (vis in 0.75..1.00): crisp warm-ivory assembly star-glint + shock ring + sheen sweep."""
    pal = STYLE_PALETTES[style]
    u = _clamp01(settle_u)
    fl = max(_clamp01(settle_flash), _clamp01(star_glint_u))
    rx_s, ry_s, tilt_d = _view_ring_metrics(view)
    back: List[str] = []
    front: List[str] = []

    if fl > 0.03:
        # Soft warm-ivory flare halo behind & around palm grip
        back.append(
            f"<defs>"
            f'  <radialGradient id="{uid}_sg_glow" cx="50%" cy="50%" r="50%">'
            f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{min(0.94, 0.42 + 0.52 * fl):.3f}"/>'
            f'    <stop offset="45%" stop-color="{GOLD_GLINT}" stop-opacity="{min(0.68, 0.22 + 0.44 * fl):.3f}"/>'
            f'    <stop offset="82%" stop-color="{ANTIQUE_GOLD}" stop-opacity="{min(0.32, 0.08 + 0.22 * fl):.3f}"/>'
            f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
            f"  </radialGradient>"
            f"</defs>"
            f'<circle cx="0" cy="0" r="{54.0 + 52.0 * fl:.1f}" fill="url(#{uid}_sg_glow)"/>'
        )

        # Crisp expanding warm-ivory & warm-gold double shock-halo ring
        r_ring = 22.0 + 78.0 * (u ** 0.72)
        front.append(
            f'<g class="sakuga-settle-shock-ring" transform="rotate({tilt_d:.1f}) scale({rx_s:.3f},{ry_s:.3f})" '
            f'opacity="{min(0.92, 0.88 * fl):.3f}">'
            f'  <circle cx="0" cy="0" r="{r_ring:.1f}" fill="none" stroke="{pal["ink"]}" '
            f'          stroke-width="{max(1.8, 5.2 * fl):.1f}" opacity="0.34"/>'
            f'  <circle cx="0" cy="0" r="{r_ring:.1f}" fill="none" stroke="{ANTIQUE_GOLD}" '
            f'          stroke-width="{max(1.4, 3.6 * fl):.1f}"/>'
            f'  <circle cx="0" cy="0" r="{r_ring * 0.82:.1f}" fill="none" stroke="{PARCHMENT_IVORY}" '
            f'          stroke-width="{max(1.1, 2.2 * fl):.1f}" stroke-dasharray="14 8"/>'
            f"</g>"
        )

        # Crisp warm-ivory Sakuga assembly star-glint (elongated 4-point cross-flare + 4 diagonal gold rays)
        r_cardinal_h = 52.0 + 68.0 * fl
        r_cardinal_v = 44.0 + 58.0 * fl
        r_diag = 22.0 + 30.0 * fl
        r_val = 6.2 + 5.2 * fl
        star_pts: List[str] = []
        inner_pts: List[str] = []
        for k in range(16):
            ang = k * (math.pi / 8.0) - math.pi * 0.5
            if k % 8 == 0:
                rad = r_cardinal_v
            elif k % 4 == 0:
                rad = r_cardinal_h
            elif k % 2 == 0:
                rad = r_diag
            else:
                rad = r_val
            star_pts.append(f"{math.cos(ang) * rad:.1f},{math.sin(ang) * rad:.1f}")
            inner_pts.append(f"{math.cos(ang) * rad * 0.62:.1f},{math.sin(ang) * rad * 0.62:.1f}")

        front.append(
            f'<g class="weapon-grip-settle-star sakuga-assembly-star-glint" opacity="{min(0.98, 0.96 * fl):.3f}">'
            f'  <polygon points="{" ".join(star_pts)}" fill="{GOLD_GLINT}" fill-opacity="0.88" '
            f'           stroke="{pal["ink"]}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'  <polygon points="{" ".join(inner_pts)}" fill="{PARCHMENT_IVORY}" fill-opacity="0.98"/>'
            # Razor-crisp warm-ivory cardinal gleam lines
            f'  <line x1="{-r_cardinal_h * 1.08:.1f}" y1="0" x2="{r_cardinal_h * 1.08:.1f}" y2="0" '
            f'        stroke="{PARCHMENT_IVORY}" stroke-width="{max(1.4, 2.8 * fl):.1f}" stroke-linecap="round"/>'
            f'  <line x1="0" y1="{-r_cardinal_v * 1.08:.1f}" x2="0" y2="{r_cardinal_v * 1.08:.1f}" '
            f'        stroke="{PARCHMENT_IVORY}" stroke-width="{max(1.4, 2.8 * fl):.1f}" stroke-linecap="round"/>'
            f'  <circle cx="0" cy="0" r="{7.5 + 5.5 * fl:.1f}" fill="{PARCHMENT_IVORY}" stroke="{ANTIQUE_GOLD}" stroke-width="1.8"/>'
            f"</g>"
        )

        # 4 micro-glint satellite sparks popping off the assembly star
        for i in range(4):
            a = math.radians(45.0 + i * 90.0 + u * 22.0)
            dd = 34.0 + 38.0 * u
            front.append(
                _spark_star(math.cos(a) * dd, math.sin(a) * dd, 6.5 + 5.5 * fl,
                            PARCHMENT_IVORY, pal["ink"], 1.1, min(0.94, 0.90 * fl), rot_deg=i * 30.0)
            )

    sweep_env = math.sin(math.pi * _clamp01(u * 0.92 + 0.04))
    sweep_y = 24.0 - 154.0 * u
    front.append(
        f"<defs>"
        f'  <linearGradient id="{uid}_glint_band" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'    <stop offset="0%" stop-color="{GOLD_GLINT}" stop-opacity="0"/>'
        f'    <stop offset="35%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{0.82 * sweep_env:.3f}"/>'
        f'    <stop offset="50%" stop-color="{GOLD_GLINT}" stop-opacity="{0.96 * sweep_env:.3f}"/>'
        f'    <stop offset="65%" stop-color="{BRIGHT_GOLD}" stop-opacity="{0.68 * sweep_env:.3f}"/>'
        f'    <stop offset="100%" stop-color="{ANTIQUE_GOLD}" stop-opacity="0"/>'
        f"  </linearGradient>"
        f"</defs>"
    )
    if sweep_env > 0.04:
        front.append(
            f'<g class="weapon-metallic-glint" transform="translate(0,{sweep_y:.1f}) rotate(-26)">'
            f'  <rect x="-56" y="-11" width="112" height="22" rx="11" fill="url(#{uid}_glint_band)"/>'
            f'  <line x1="-44" y1="0" x2="44" y2="0" stroke="{PARCHMENT_IVORY}" '
            f'        stroke-width="{max(1.3, 2.8 * sweep_env):.1f}" stroke-linecap="round" opacity="{0.90 * sweep_env:.3f}"/>'
            f"</g>"
        )
        front.append(
            _spark_star(12.0 * math.sin(u * math.pi), sweep_y - 3.0, 9.0 + 7.5 * sweep_env,
                        PARCHMENT_IVORY, pal["ink"], 1.1, min(0.95, 0.88 * sweep_env + 0.08), rot_deg=u * 40.0)
        )

    return "".join(back), "".join(front)


def _render_dismiss_dissolution(
    style: str,
    phase: float,
    vis: float,
    dissolve_u: float,
    uid: str,
    grainy: bool,
    view: Optional[str] = None,
) -> Tuple[str, str]:
    """Render smooth Sakuga dismiss / vanish dissolution across front, 3/4, and side views.

    Features:
      - Fading concentric lotus seal rings expanding gently from palm (0, 0)
      - Curling golden-ember disintegration wisps peeling upward off the weapon silhouette
      - Buoyant upward-drifting golden & warm-ivory motes with soft rise tails
    """
    du = _clamp01(dissolve_u)
    p = _clamp01(phase)
    if du <= 0.01:
        return "", ""
    pal = STYLE_PALETTES[style]
    boil = _boil_step(p)
    rx_s, ry_s, tilt_d = _view_ring_metrics(view)
    back: List[str] = []
    front: List[str] = []

    # 1. Warm fading dissolution aura
    aura_r = 104.0 + 52.0 * p
    aura_op = min(0.84, (0.24 + 0.56 * du) * (0.35 + 0.65 * vis))
    back.append(
        f"<defs>"
        f'  <radialGradient id="{uid}_dis_aura" cx="50%" cy="46%" r="54%">'
        f'    <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="{0.65 * du:.3f}"/>'
        f'    <stop offset="46%" stop-color="{ANTIQUE_GOLD}" stop-opacity="{0.44 * du:.3f}"/>'
        f'    <stop offset="78%" stop-color="{SAFFRON_WARM}" stop-opacity="{0.22 * du:.3f}"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>"
        f'<ellipse cx="0" cy="{-18.0 * p:.1f}" rx="{aura_r * rx_s:.1f}" ry="{aura_r * 1.12:.1f}" '
        f'fill="url(#{uid}_dis_aura)" opacity="{aura_op:.3f}"/>'
    )

    # 2. Fading lotus seal rings expanding smoothly outward from palm (0, 0)
    r_lotus_out = 58.0 + 68.0 * (p ** 0.78)
    r_lotus_in = r_lotus_out * 0.62
    fade_op = min(0.88, (0.28 + 0.58 * du) * (0.28 + 0.72 * (vis ** 0.65)))
    rot_l1 = -p * 78.0
    rot_l2 = p * 54.0

    lotus_petals: List[str] = []
    for k in range(8):
        ang = k * 45.0
        lotus_petals.append(
            f'<g transform="rotate({ang:.1f})">'
            f'  <path d="M 0,{-r_lotus_in * 0.68:.1f} Q {r_lotus_in * 0.30:.1f},{-r_lotus_in * 1.02:.1f} '
            f'    0,{-r_lotus_in * 1.38:.1f} Q {-r_lotus_in * 0.30:.1f},{-r_lotus_in * 1.02:.1f} 0,{-r_lotus_in * 0.68:.1f} Z" '
            f'    fill="{ROSE_BLUSH if k % 2 == 0 else PARCHMENT_IVORY}" fill-opacity="0.34" '
            f'    stroke="{ANTIQUE_GOLD}" stroke-width="2.0" stroke-dasharray="9 5"/>'
            f"</g>"
        )

    back.append(
        f'<g class="dismiss-fading-lotus-seal" transform="rotate({tilt_d:.1f}) scale({rx_s:.3f},{ry_s:.3f})" '
        f'opacity="{fade_op:.3f}">'
        f'  <g transform="rotate({rot_l1:.1f})">'
        f'    <circle cx="0" cy="0" r="{r_lotus_out:.1f}" fill="none" stroke="{ANTIQUE_GOLD}" '
        f'            stroke-width="2.8" stroke-dasharray="14 9"/>'
        f'    <circle cx="0" cy="0" r="{r_lotus_out * 0.88:.1f}" fill="none" stroke="{PARCHMENT_IVORY}" '
        f'            stroke-width="1.6" stroke-dasharray="8 8" opacity="0.82"/>'
        f'  </g>'
        f'  <g transform="rotate({rot_l2:.1f})">'
        f'    <circle cx="0" cy="0" r="{r_lotus_in:.1f}" fill="none" stroke="{SAFFRON_WARM}" '
        f'            stroke-width="2.0" stroke-dasharray="10 7" opacity="0.84"/>'
        f'    {"".join(lotus_petals)}'
        f'  </g>'
        f"</g>"
    )

    # 3. Golden-ember disintegration wisps peeling upward & outward off the weapon silhouette
    n_wisps = 8
    for k in range(n_wisps):
        side = -1.0 if (k % 2 == 0) else 1.0
        y_base = 34.0 - (k / float(n_wisps - 1)) * 158.0
        drift_x = side * (22.0 + 58.0 * p + _hash01(k, 263) * 28.0) * rx_s
        drift_y = -(36.0 + 78.0 * p + _hash01(k + 5, 269) * 26.0)
        x0 = side * (6.0 + _hash01(k, 271) * 14.0) * rx_s
        y0 = y_base - 14.0 * p
        c1x = x0 + drift_x * 0.42
        c1y = y0 + drift_y * 0.32 + side * 12.0 * math.sin(p * 5.0 + k)
        c2x = x0 + drift_x * 0.78
        c2y = y0 + drift_y * 0.74 - side * 10.0 * math.cos(p * 4.5 + k)
        x2 = x0 + drift_x
        y2 = y0 + drift_y

        d_wisp = f"M {x0:.1f},{y0:.1f} C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {x2:.1f},{y2:.1f}"
        w_op = min(0.92, 0.28 + 0.62 * du)
        w_col = ANTIQUE_GOLD if (k % 3 == 0) else (SAFFRON_WARM if k % 3 == 1 else AMBER_SPARK)
        wisp_svg = (
            f'<g class="dismiss-ember-wisp" opacity="{w_op:.3f}">'
            f'  <path d="{d_wisp}" fill="none" stroke="{pal["ink"]}" stroke-width="{5.6 + 1.8 * du:.1f}" '
            f'        stroke-linecap="round" opacity="0.34"/>'
            f'  <path d="{d_wisp}" fill="none" stroke="{w_col}" stroke-width="{3.6 + 1.4 * du:.1f}" '
            f'        stroke-linecap="round"/>'
            f'  <path d="{d_wisp}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="1.5" '
            f'        stroke-dasharray="14 6 6 8" stroke-linecap="round" opacity="0.90"/>'
            f'  <circle cx="{x2:.1f}" cy="{y2:.1f}" r="{2.4 + 2.0 * du:.1f}" fill="{GOLD_GLINT}" '
            f'          stroke="{pal["ink"]}" stroke-width="1.0"/>'
            f"</g>"
        )
        if k % 2 == 0:
            front.append(wisp_svg)
        else:
            back.append(wisp_svg)

    # 4. Dissolving golden-ember flakes & upward drifting motes
    n_motes = 22
    for i in range(n_motes):
        seed_x = (_hash01(i, 281) - 0.5) * 145.0 * rx_s
        sway = math.sin(p * math.tau * 1.2 + i * 0.9) * 14.0
        mx = seed_x * (0.45 + 0.72 * p) + sway
        base_y = 44.0 - _hash01(i + 7, 283) * 155.0
        rise = (26.0 + _hash01(i + 11, 293) * 96.0) * p
        my = base_y - rise
        mr = (2.2 + _hash01(i + 17, 307) * 4.0) * (0.55 + 0.50 * du)
        m_op = min(0.94, 0.28 + 0.64 * du)
        m_col = PARCHMENT_IVORY if (i % 4 == 0) else (GOLD_GLINT if i % 4 == 1 else (SAFFRON_WARM if i % 4 == 2 else ANTIQUE_GOLD))
        target = front if (i % 2 == 0) else back
        # Soft vertical upward-drift tail
        target.append(
            f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx - sway * 0.18:.1f}" y2="{my + 10.0 + 16.0 * p:.1f}" '
            f'stroke="{ANTIQUE_GOLD}" stroke-width="{max(1.0, mr * 0.45):.1f}" stroke-linecap="round" opacity="{m_op * 0.55:.3f}"/>'
        )
        if i % 5 == 0:
            target.append(_spark_star(mx, my, mr * 2.0, PARCHMENT_IVORY, pal["ink"], 1.1, m_op, rot_deg=boil * 12.0 + i * 19.0))
        elif i % 3 == 0:
            # Tiny diamond ember flake peeling off the weapon
            target.append(
                f'<polygon points="{mx:.1f},{my - mr * 1.4:.1f} {mx + mr * 0.9:.1f},{my:.1f} '
                f'{mx:.1f},{my + mr * 1.4:.1f} {mx - mr * 0.9:.1f},{my:.1f}" '
                f'fill="{m_col}" stroke="{pal["ink"]}" stroke-width="1.0" opacity="{m_op:.3f}"/>'
            )
        else:
            target.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{m_col}" '
                f'stroke="{pal["ink"]}" stroke-width="1.1" opacity="{m_op:.3f}"/>'
            )

    if grainy:
        front.append(_crayon_grain_speckles(112.0, 152.0, p, 0.28 + 0.44 * du, PARCHMENT_IVORY, ANTIQUE_GOLD, pal["ink"], 22, 311))
    return "".join(back), "".join(front)


def _render_settling_shimmer(style: str, phase: float, grainy: bool, uid: str) -> str:
    """When vis >= 0.98: subtle settling shimmer + resting metallic tip glint locked at palm (0, 0)."""
    pal = STYLE_PALETTES[style]
    boil = _boil_step(phase)
    parts: List[str] = [
        f"<defs>"
        f'  <radialGradient id="{uid}_set_glow" cx="50%" cy="50%" r="50%">'
        f'    <stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.28"/>'
        f'    <stop offset="62%" stop-color="{pal["primary"]}" stop-opacity="0.11"/>'
        f'    <stop offset="100%" stop-color="{PARCHMENT_MAIN}" stop-opacity="0"/>'
        f"  </radialGradient>"
        f"</defs>",
        f'<circle cx="0" cy="0" r="92" fill="url(#{uid}_set_glow)"/>',
    ]
    for i in range(8):
        a = (i / 8.0) * math.tau + 0.35
        d = 48.0 + _hash01(i, 163) * 46.0
        sx = math.cos(a) * d * 0.86
        sy = math.sin(a) * d * 1.12
        if i % 2 == 0:
            parts.append(_spark_star(sx, sy, 6.0, pal["core"], pal["ink"], 1.1, 0.60, rot_deg=boil * 10.0 + i * 24.0))
        else:
            parts.append(
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.4" fill="{pal["primary"]}" '
                f'stroke="{pal["ink"]}" stroke-width="1.0" opacity="0.50"/>'
            )
    parts.append(
        _spark_star(10.0, -96.0, 9.0, GOLD_GLINT, pal["ink"], 1.2, 0.82, rot_deg=boil * 8.0 + 12.0)
    )
    if grainy:
        parts.append(_crayon_grain_speckles(78.0, 112.0, phase, 0.20, pal["grain_light"], pal["grain_dark"], pal["ink"], 12, 173))
    return "".join(parts)


# ---------------------------------------------------------------------------
# Exact Caster Palm/Grip Anchor Resolution Across Side, 3/4 & Front Views
# ---------------------------------------------------------------------------
def _compute_figure_arm_palm_local(body: object, chosen: object, arms: list) -> Tuple[float, float, float]:
    """Compute exact local-space ``(palm_lx, palm_ly, forearm_ang_deg)`` matching ``crayon_human.Figure``."""
    view = str(getattr(body, "view", "front") or "front").strip().lower()
    fd = int(getattr(body, "facing", 1) or 1)
    fd = 1 if fd >= 0 else -1
    pf = bool(getattr(body, "pf", False))
    age = str(getattr(body, "age", "adult") or "adult").strip().lower()
    is_kid = age in ("child", "infant")
    sw = _finite(getattr(body, "sw", 148.0), 148.0)

    if view == "side":
        is_far = (getattr(chosen, "sd", 1) == fd) or bool(getattr(chosen, "back", False))
        bm_fn = getattr(body, "_body_metrics_side", None)
        bm = bm_fn() if callable(bm_fn) else {"db": 0.5}
        db = _finite(bm.get("db", 0.5), 0.5)
        prof = (getattr(body, "legs", None) or {}).get("profile", 0)
        is_default_stand = (
            not prof and len(arms) == 2
            and all(getattr(a, "upper", 0) == 9 and getattr(a, "fore", 0) == 5 and not getattr(a, "hold", None) for a in arms)
        )
        af = (0.78 if age == "infant" else 0.84) if is_kid else 1.0
        ul = _finite(getattr(chosen, "ul", 200.0), 200.0) * af
        fl = _finite(getattr(chosen, "fl", 198.0), 198.0) * af
        if bool(getattr(body, "_bt_active", False)) and not is_kid:
            bx_sh = _finite(bm.get("bx_sh", 540.0), 540.0)
            chest_x = _finite(bm.get("chest_x", 540.0), 540.0)
            sh_cx = (bx_sh + chest_x) * 0.5 - 6.0
            sx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0)
            sy = 982.0 + _finite(getattr(chosen, "dy", 0.0), 0.0) + _finite(getattr(body, "_bt_droop", 0.0), 0.0)
        else:
            sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
            sy = 982.0 + _finite(getattr(chosen, "dy", 0.0), 0.0)
        if is_kid:
            sy = 905.0 + (sy - 905.0) * 0.88
        a_sd = getattr(chosen, "sd", 1)
        a_up = _finite(getattr(chosen, "upper", 0.0), 0.0)
        a_fo = _finite(getattr(chosen, "fore", 0.0), 0.0)
        if is_default_stand:
            u_ang = 12.0 if is_far else -7.0
            f_ang = 26.0 if is_far else 11.0
        elif prof:
            u_ang = (a_sd * a_up) * fd
            bend = 22.0 if u_ang > 4.0 else 12.0
            f_ang = u_ang + bend
        else:
            u_ang = (a_sd * a_up) * fd
            raw_f = (a_sd * a_fo) * fd
            if (a_sd * fd) < 0 and a_fo > a_up:
                f_ang = min(u_ang - 6.0, raw_f)
            else:
                f_ang = max(u_ang + 6.0, raw_f)
        ex = sx + fd * ul * math.sin(math.radians(u_ang))
        ey = sy + ul * math.cos(math.radians(u_ang))
        wx = ex + fd * fl * math.sin(math.radians(f_ang))
        wy = ey + fl * math.cos(math.radians(f_ang))
        E, W = (ex, ey), (wx, wy)
    elif view in ("three_quarter", "3/4", "tq"):
        is_far = (getattr(chosen, "sd", 1) == fd) or bool(getattr(chosen, "back", False))
        sw_a = (sw * (0.72 if is_far else 0.94)) - (10.0 if is_kid else 6.0)
        _ul0, _fl0 = chosen.ul, chosen.fl
        if is_kid:
            af = 0.78 if age == "infant" else 0.84
            chosen.ul, chosen.fl = _ul0 * af, _fl0 * af
        S, E, W = chosen.joints(sw_a)
        chosen.ul, chosen.fl = _ul0, _fl0
        if is_kid:
            dy_k = (905.0 + (S[1] - 905.0) * 0.88) - S[1]
            E = (E[0], E[1] + dy_k)
            W = (W[0], W[1] + dy_k)
    else:
        _ul0, _fl0 = chosen.ul, chosen.fl
        if is_kid:
            af = 0.78 if age == "infant" else 0.84
            chosen.ul, chosen.fl = _ul0 * af, _fl0 * af
            S, E, W = chosen.joints(sw - 10.0 if sw != 148.0 else 140.0)
            chosen.ul, chosen.fl = _ul0, _fl0
            dy_k = (905.0 + (S[1] - 905.0) * 0.88) - S[1]
            E = (E[0], E[1] + dy_k)
            W = (W[0], W[1] + dy_k)
        else:
            S, E, W = chosen.joints(sw - 8.0 if sw != 148.0 else 140.0)

    fdx = W[0] - E[0]
    fdy = W[1] - E[1]
    flen = math.hypot(fdx, fdy) or 1.0
    palm_lx = W[0] + (fdx / flen) * 26.0
    palm_ly = W[1] + (fdy / flen) * 26.0

    tilt_deg = _finite(getattr(body, "tilt", 0.0), 0.0)
    if abs(tilt_deg) > 1e-3:
        piv_y = 1230.0 if getattr(body, "pose", "stand") == "stand" else 1300.0
        rad_t = math.radians(tilt_deg)
        dx_p = palm_lx - 540.0
        dy_p = palm_ly - piv_y
        palm_lx = 540.0 + dx_p * math.cos(rad_t) - dy_p * math.sin(rad_t)
        palm_ly = piv_y + dx_p * math.sin(rad_t) + dy_p * math.cos(rad_t)

    forearm_ang = math.degrees(math.atan2(fdy, fdx * (-1.0 if pf else 1.0)))
    return (palm_lx, palm_ly, forearm_ang)


def _select_caster_arm_index(fig: object, hand: str = "right", arm_index: Optional[int] = None) -> int:
    """Resolve the active raised/extended summoning arm index for palm-anchored weapon summon/dismiss.

    Across ``side``, ``3/4``, and ``front`` views, scores candidate arms by forward/outward reach AND
    vertical elevation so weapons always materialize cleanly inside the deity's raised or extended
    summoning palm rather than low resting hip/dhoti arms.
    """
    body = getattr(fig, "main", None) or getattr(fig, "fig", None) or getattr(fig, "base", None) or fig
    arms = list(getattr(body, "arms", []) or [])
    if not arms:
        return -1
    if arm_index is not None:
        idx_i = int(_finite(arm_index, -1))
        if 0 <= idx_i < len(arms):
            return idx_i

    view = str(getattr(body, "view", getattr(fig, "view", "front")) or "front").strip().lower()
    fd = int(getattr(body, "facing", getattr(fig, "facing", 1)) or 1)
    fd = 1 if fd >= 0 else -1
    want_left = str(hand or "right").strip().lower() in ("left", "l", "hand_left")
    target_sd = -1 if want_left else 1

    # Precompute local palm coordinates for every arm once
    palms: List[Tuple[int, float, float, bool]] = []
    for i, a in enumerate(arms):
        plx, ply, _ = _compute_figure_arm_palm_local(body, a, arms)
        palms.append((i, plx, ply, bool(getattr(a, "back", False))))

    if view == "side":
        # Prefer arms extending forward in front of the torso and raised above hip/dhoti level.
        fwd_pool = [p for p in palms if (p[1] - 540.0) * fd > 120.0]
        pool = fwd_pool if fwd_pool else palms

        def _side_score(item: Tuple[int, float, float, bool]) -> float:
            _idx, plx, ply, is_back = item
            fwd = (plx - 540.0) * fd
            lift = max(0.0, 1260.0 - ply)
            return fwd + 0.38 * lift + (18.0 if not is_back else 0.0)

        return max(pool, key=_side_score)[0]

    # Front and 3/4 views: include all arms on the requested side (including upper raised multi-arms)
    # and prefer extended + raised summoning hands over low resting hands.
    cand = [p for p in palms if getattr(arms[p[0]], "sd", 1) == target_sd]
    pool = cand if cand else palms

    def _front_score(item: Tuple[int, float, float, bool]) -> float:
        _idx, plx, ply, is_back = item
        reach_x = abs(plx - 540.0)
        lift = max(0.0, 1260.0 - ply)
        return reach_x + 0.48 * lift + (30.0 if not is_back else 0.0)

    return max(pool, key=_front_score)[0]


def resolve_figure_palm_anchor(
    fig: object,
    hand: str = "right",
    arm_index: Optional[int] = None,
) -> Tuple[float, float, float]:
    """Compute exact world-space ``(palm_x, palm_y, forearm_angle_deg)`` for a ``Figure`` or ``MultiHead`` wrapper."""
    body = getattr(fig, "main", None) or getattr(fig, "fig", None) or getattr(fig, "base", None) or fig
    px = _finite(getattr(fig, "px", getattr(body, "px", 0.0)), 0.0)
    py = _finite(getattr(fig, "py", getattr(body, "py", 0.0)), 0.0)
    ps = max(0.01, _finite(getattr(fig, "ps", getattr(body, "ps", 1.0)), 1.0))
    pf = bool(getattr(fig, "pf", getattr(body, "pf", False)))
    sx_world = -ps if pf else ps

    arms = list(getattr(body, "arms", []) or [])
    if not arms:
        return (px, py, -12.0)

    chosen_idx = _select_caster_arm_index(fig, hand=hand, arm_index=arm_index)
    if chosen_idx < 0 or chosen_idx >= len(arms):
        return (px, py, -12.0)

    palm_lx, palm_ly, forearm_ang = _compute_figure_arm_palm_local(body, arms[chosen_idx], arms)
    world_x = px + (palm_lx - 540.0) * sx_world
    world_y = py + (palm_ly - 745.0) * ps
    return (round(world_x, 2), round(world_y, 2), round(forearm_ang, 2))


# ---------------------------------------------------------------------------
# Required Public API
# ---------------------------------------------------------------------------
def render_weapon_summon_effect(
    weapon_svg: str,
    phase: float = 0.5,
    mode: str = "summon",
    style: str = "divine_gold_motes",
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    grainy: bool = True,
    uid: Optional[str] = None,
    view: Optional[str] = None,
) -> str:
    """Render a Sakuga magical weapon summon (materialization) or dismiss (vanish dissolution) SVG group.

    Implements cinema-grade 3-stage palm-locked Sakuga materialization & smooth dismiss dissolution:
      - **Summon**:
        1. ``0.00 -> 0.35``: Dual counter-rotating warm-gold sacred mantra rings + Kaneda spark ribbons
        2. ``0.35 -> 0.75``: Weapon crystallizing with inward-converging Kaneda trails + rising ember ribbons
        3. ``0.75 -> 1.00``: Crisp warm-ivory assembly star-glint + natural arm-catch settle recoil + metallic sheen
      - **Dismiss**:
        Smooth golden-ember disintegration wisps, fading lotus seal rings, and upward drifting motes across
        ``front``, ``3/4``, and ``side`` views.
    """
    if isinstance(weapon_svg, str) and weapon_svg.strip():
        import xml.etree.ElementTree as _ET
        try:
            _ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">{weapon_svg}</svg>')
        except _ET.ParseError:
            weapon_svg = "<g/>"
    p = _clamp01(phase)
    m = _normalize_mode(mode)
    st = _normalize_style(style)
    x = _finite(cx, 0.0)
    y = _finite(cy, 0.0)
    sc = max(0.05, abs(_finite(scale, 1.0)))
    u = _resolve_uid(uid)

    timing = compute_summon_timing(p, m)
    vis = float(timing["vis"])
    stage = str(timing["stage"])
    weapon_body = weapon_svg if isinstance(weapon_svg, str) else ""

    wrapper_open = (
        f'<g class="weapon-summon-fx" data-style="{html.escape(st)}" '
        f'data-mode="{html.escape(m)}" data-stage="{html.escape(stage)}" '
        f'data-phase="{p:.3f}" data-vis="{vis:.3f}" '
        f'transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})">'
    )

    if stage == "residual":
        motes_only = _render_residual_motes_only(st, p, m, bool(grainy), u, view=view)
        return f"{wrapper_open}{motes_only}</g>"

    if stage == "settled":
        shimmer = _render_settling_shimmer(st, p, bool(grainy), u)
        _, glint_front = _render_grip_settle_glint(
            st, float(timing["settle_u"]), float(timing["snap_flash"]), f"{u}_setgl",
            star_glint_u=float(timing["star_glint_u"]), view=view,
        )
        return (
            f"{wrapper_open}"
            f'<g class="weapon-summon-shimmer">{shimmer}</g>'
            f'<g class="weapon-summon-body" opacity="1.000">{weapon_body}</g>'
            f'<g class="weapon-summon-glint">{glint_front}</g>'
            f"</g>"
        )

    w_opacity = float(timing["w_opacity"])
    w_scale = float(timing["w_scale"])
    w_rot = float(timing["w_rot"])
    intensity = float(timing["intensity"])
    recoil_dx = float(timing["recoil_dx"])
    recoil_dy = float(timing["recoil_dy"])
    kaneda_u = float(timing["kaneda_u"])
    star_glint_u = float(timing["star_glint_u"])
    dissolve_u = float(timing["dissolve_u"])

    back_fx, front_fx = _STYLE_RENDERERS[st](p, m, vis, intensity, u, bool(grainy))
    extra_back_parts: List[str] = []
    extra_front_parts: List[str] = []

    if m == "dismiss":
        # Dedicated smooth Sakuga dismiss dissolution: golden-ember wisps + fading lotus seal rings + upward motes
        dis_b, dis_f = _render_dismiss_dissolution(st, p, vis, dissolve_u, f"{u}_dis", bool(grainy), view=view)
        extra_back_parts.append(dis_b)
        extra_front_parts.append(dis_f)
    else:
        if stage == "rune_formation":
            eb, ef = _render_rune_lotus_formation(
                st, p, m, float(timing["rune_u"]), f"{u}_rnf", bool(grainy), view=view
            )
            extra_back_parts.append(eb)
            extra_front_parts.append(ef)
        elif stage == "crystallize_forge":
            eb, ef = _render_crystallize_ember_ribbons(
                st, p, m, float(timing["crystal_u"]), float(timing["snap_flash"]), f"{u}_cry", view=view
            )
            extra_back_parts.append(eb)
            extra_front_parts.append(ef)
        elif stage == "grip_settle":
            eb, ef = _render_grip_settle_glint(
                st, float(timing["settle_u"]), float(timing["snap_flash"]), f"{u}_gst",
                star_glint_u=star_glint_u, view=view,
            )
            extra_back_parts.append(eb)
            extra_front_parts.append(ef)

        # Inward-converging Kaneda light-trail spark ribbons snapping into palm during summon
        if kaneda_u > 0.02:
            kb, kf = _render_kaneda_spark_ribbons(st, p, vis, kaneda_u, f"{u}_kan", view=view)
            extra_back_parts.append(kb)
            extra_front_parts.append(kf)

        # Early assembly star-glint anticipation peak at end of crystallize_forge
        if stage == "crystallize_forge" and star_glint_u > 0.03:
            gb, gf = _render_grip_settle_glint(
                st, 0.12, star_glint_u * 0.85, f"{u}_pregl", star_glint_u=star_glint_u, view=view
            )
            extra_back_parts.append(gb)
            extra_front_parts.append(gf)

    tf_parts: List[str] = []
    if abs(recoil_dx) > 1e-2 or abs(recoil_dy) > 1e-2:
        tf_parts.append(f"translate({recoil_dx:.2f},{recoil_dy:.2f})")
    tf_parts.append(f"scale({w_scale:.4f})")
    if abs(w_rot) > 1e-3:
        tf_parts.append(f"rotate({w_rot:.2f})")
    body_tf = " ".join(tf_parts)

    return (
        f"{wrapper_open}"
        f'<g class="weapon-summon-back">{back_fx}{"".join(extra_back_parts)}</g>'
        f'<g class="weapon-summon-body" opacity="{w_opacity:.3f}" transform="{body_tf}">'
        f"{weapon_body}"
        f"</g>"
        f'<g class="weapon-summon-front">{front_fx}{"".join(extra_front_parts)}</g>'
        f"</g>"
    )


def summon_weapon_by_name(
    weapon_name: str = "trishula",
    phase: float = 0.5,
    mode: str = "summon",
    style: str = "divine_gold_motes",
    cx: float = 540.0,
    cy: float = 540.0,
    scale: float = 1.0,
    angle_deg: float = 0.0,
    grainy: bool = True,
    uid: Optional[str] = None,
    view: Optional[str] = None,
    flip_x: bool = False,
) -> str:
    """Build a named 2.5D warm-crayon weapon and apply magical summon/dismiss FX at (cx, cy)."""
    w_key = _normalize_weapon(weapon_name)
    ang = _finite(angle_deg, 0.0)
    u = _resolve_uid(uid)
    raw_weapon = _WEAPON_BUILDERS[w_key](f"{u}_w")
    tf_list: List[str] = []
    if abs(ang) > 1e-4:
        tf_list.append(f"rotate({ang:.2f})")
    if flip_x:
        tf_list.append("scale(-1,1)")
    if tf_list:
        weapon_svg = f'<g transform="{" ".join(tf_list)}">{raw_weapon}</g>'
    else:
        weapon_svg = raw_weapon
    return render_weapon_summon_effect(
        weapon_svg=weapon_svg,
        phase=phase,
        mode=mode,
        style=style,
        cx=cx,
        cy=cy,
        scale=scale,
        grainy=grainy,
        uid=u,
        view=view,
    )


# ---------------------------------------------------------------------------
# 2-Row Warm-Parchment Showcase Catalog Sheet (1920x1080)
# ---------------------------------------------------------------------------
def render_weapon_summon_catalog_sheet(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 2-row warm-parchment showcase of magical weapon summon/dismiss FX.

    Row 1: 5-stage Trishula summon progression (phase = 0.0, 0.25, 0.50, 0.75, 1.0 from empty
           golden sparks to full solid Trishula).
    Row 2: All 5 magical styles on 5 iconic weapons:
           - Trishula + Gold Motes
           - Gada + Agni Forge
           - Vajra + Thunder Snap
           - Chakra + Lotus Bloom
           - Khadga + Asura Maya Dissolve
    """
    wi = max(640, int(_finite(w, 1920)))
    hi = max(360, int(_finite(h, 1080)))
    margin_x = max(28, int(wi * 0.022))
    header_h = max(86, int(hi * 0.105))
    footer_m = max(22, int(hi * 0.024))
    gap_x = max(16, int(wi * 0.012))
    gap_y = max(20, int(hi * 0.022))
    row_banner_h = max(28, int(hi * 0.028))

    cols = 5
    card_w = (wi - 2 * margin_x - gap_x * (cols - 1)) / float(cols)
    avail_h = hi - header_h - footer_m - gap_y - 2 * row_banner_h
    card_h = avail_h / 2.0
    label_h = max(58.0, card_h * 0.175)
    stage_h = card_h - label_h - 14.0
    weapon_scale = min(card_w / 320.0, stage_h / 320.0) * 1.06

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wi} {hi}" width="{wi}" height="{hi}">',
        f'  <rect x="0" y="0" width="{wi}" height="{hi}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="12" y="12" width="{wi - 24}" height="{hi - 24}" rx="14" fill="none" stroke="{INK_INDIGO}" stroke-width="3.2"/>',
        f'  <rect x="19" y="19" width="{wi - 38}" height="{hi - 38}" rx="9" fill="none" stroke="{FOLK_OCHRE}" stroke-width="1.5"/>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.48)}" font-family="Georgia, serif" '
        f'font-size="{max(24, int(hi * 0.030))}" font-weight="700" fill="{INK_INDIGO}">'
        f"MAGICAL WEAPON SUMMON &amp; DISMISS FX STUDIO — 5 CRAYON STYLES</text>",
        f'  <text x="{margin_x}" y="{int(header_h * 0.78)}" font-family="sans-serif" '
        f'font-size="{max(13, int(hi * 0.014))}" fill="{INK_EARTH}">'
        f"Kit v{KIT_VERSION} • Sakuga Dual Mantra Rings, Kaneda Ribbons &amp; Ember Dissolve • 10 Grip-Anchored Weapons</text>",
        f'  <line x1="{margin_x}" y1="{header_h - 8}" x2="{wi - margin_x}" y2="{header_h - 8}" '
        f'stroke="{FOLK_OCHRE}" stroke-width="2.2"/>',
    ]

    # Row 1 Banner: 5-Stage Trishula Summon Progression
    r1_banner_y = header_h + 2
    r1_cards_y = r1_banner_y + row_banner_h
    parts.append(
        f'  <text x="{margin_x}" y="{r1_banner_y + int(row_banner_h * 0.72)}" font-family="Georgia, serif" '
        f'font-size="{max(15, int(hi * 0.016))}" font-weight="700" fill="{INK_INDIGO}">'
        f"ROW 1 • 5-STAGE TRISHULA SUMMON PROGRESSION (EMPTY GOLDEN SPARKS TO FULL TRISHULA)</text>"
    )

    row1_stages = (
        ("0.00", "EMPTY GOLDEN SPARKS", "vis=0.00 • ZERO weapon", 0.00),
        ("0.25", "DUAL MANTRA RINGS", "vis=0.25 • Kaneda gather", 0.25),
        ("0.50", "KANEDA SUMMON BURST", "vis=0.50 • max intensity", 0.50),
        ("0.75", "STAR-GLINT SETTLE", "vis=0.75 • catch recoil", 0.75),
        ("1.00", "FULL TRISHULA", "vis=1.00 • solid + shimmer", 1.00),
    )

    for idx, (ph_lbl, title, sub, ph_val) in enumerate(row1_stages):
        cx_card = margin_x + idx * (card_w + gap_x)
        cy_card = r1_cards_y
        sx = cx_card + 8.0
        sy = cy_card + 8.0
        sw = card_w - 16.0
        mid_x = sx + sw * 0.50
        mid_y = sy + stage_h * 0.56
        clip_id = f"wsf_cat_r1_clip_{idx}"
        uid_p = f"wsf_cat_r1_{idx}"

        fx_svg = summon_weapon_by_name(
            weapon_name="trishula",
            phase=ph_val,
            mode="summon",
            style="divine_gold_motes",
            cx=mid_x,
            cy=mid_y,
            scale=weapon_scale,
            angle_deg=-10.0,
            grainy=True,
            uid=uid_p,
        )
        strip_y = cy_card + card_h - label_h
        parts.append(f'  <g class="summon-catalog-r1" data-phase="{ph_val:.2f}">')
        parts.append(f'    <defs><clipPath id="{clip_id}"><rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{stage_h:.1f}" rx="8"/></clipPath></defs>')
        parts.append(f'    <rect x="{cx_card:.1f}" y="{cy_card:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="11" fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.5"/>')
        parts.append(f'    <rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{stage_h:.1f}" rx="8" fill="{PARCHMENT_AGED}" stroke="{FOLK_OCHRE}" stroke-width="1.3"/>')
        parts.append(f'    <circle cx="{mid_x:.1f}" cy="{mid_y:.1f}" r="14" fill="none" stroke="{SANDSTONE_WARM}" stroke-width="1.3" stroke-dasharray="4 4" opacity="0.7"/>')
        parts.append(f'    <g clip-path="url(#{clip_id})">{fx_svg}</g>')
        parts.append(f'    <rect x="{cx_card + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" rx="8" fill="{PARCHMENT_CREAM}"/>')
        parts.append(f'    <line x1="{cx_card + 2:.1f}" y1="{strip_y:.1f}" x2="{cx_card + card_w - 2:.1f}" y2="{strip_y:.1f}" stroke="{INK_INDIGO}" stroke-width="1.2" opacity="0.45"/>')
        parts.append(f'    <rect x="{cx_card + 10:.1f}" y="{strip_y + 10:.1f}" width="46" height="24" rx="5" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.4"/>')
        parts.append(f'    <text x="{cx_card + 33:.1f}" y="{strip_y + 27:.1f}" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="{INK_INDIGO}">{ph_lbl}</text>')
        parts.append(f'    <text x="{cx_card + 64:.1f}" y="{strip_y + 26:.1f}" font-family="Georgia, serif" font-size="13.5" font-weight="700" fill="{INK_INDIGO}">{html.escape(title)}</text>')
        parts.append(f'    <text x="{cx_card + 64:.1f}" y="{strip_y + 45:.1f}" font-family="monospace" font-size="11.5" fill="{INK_EARTH}">{html.escape(sub)}</text>')
        parts.append("  </g>")

    # Row 2 Banner: All 5 Magical Styles on 5 Iconic Weapons
    r2_banner_y = r1_cards_y + card_h + gap_y
    r2_cards_y = r2_banner_y + row_banner_h
    parts.append(
        f'  <text x="{margin_x}" y="{r2_banner_y + int(row_banner_h * 0.72)}" font-family="Georgia, serif" '
        f'font-size="{max(15, int(hi * 0.016))}" font-weight="700" fill="{INK_INDIGO}">'
        f"ROW 2 • ALL 5 MAGICAL SUMMON &amp; DISSOLVE STYLES ON 5 ICONIC WEAPONS</text>"
    )

    row2_panels = (
        ("01", "TRISHULA + GOLD MOTES", "divine_gold_motes", "trishula", "summon", 0.52, -10.0, PARCHMENT_AGED),
        ("02", "GADA + AGNI FORGE", "agni_ember_forge", "gada", "summon", 0.54, 12.0, PARCHMENT_AGED),
        ("03", "VAJRA + THUNDER SNAP", "vajra_thunder_snap", "vajra", "summon", 0.50, 14.0, PARCHMENT_AGED),
        ("04", "CHAKRA + LOTUS BLOOM", "lotus_petal_bloom", "chakra", "summon", 0.55, 0.0, PARCHMENT_AGED),
        ("05", "KHADGA + EMBER DISSOLVE", "asura_maya_dissolve", "sword", "dismiss", 0.48, 12.0, PARCHMENT_CREAM),
    )

    for idx, (num, title, st_key, w_key, m_key, ph_val, ang_deg, stage_bg) in enumerate(row2_panels):
        cx_card = margin_x + idx * (card_w + gap_x)
        cy_card = r2_cards_y
        sx = cx_card + 8.0
        sy = cy_card + 8.0
        sw = card_w - 16.0
        mid_x = sx + sw * 0.50
        mid_y = sy + stage_h * (0.50 if w_key == "chakra" else 0.57)
        clip_id = f"wsf_cat_r2_clip_{idx}"
        uid_p = f"wsf_cat_r2_{idx}"
        sc_eff = weapon_scale * (0.96 if w_key == "chakra" else 1.02)

        fx_svg = summon_weapon_by_name(
            weapon_name=w_key,
            phase=ph_val,
            mode=m_key,
            style=st_key,
            cx=mid_x,
            cy=mid_y,
            scale=sc_eff,
            angle_deg=ang_deg,
            grainy=True,
            uid=uid_p,
        )
        pal = STYLE_PALETTES[st_key]
        strip_y = cy_card + card_h - label_h
        parts.append(f'  <g class="summon-catalog-r2" data-style="{html.escape(st_key)}" data-weapon="{html.escape(w_key)}">')
        parts.append(f'    <defs><clipPath id="{clip_id}"><rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{stage_h:.1f}" rx="8"/></clipPath></defs>')
        parts.append(f'    <rect x="{cx_card:.1f}" y="{cy_card:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="11" fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.5"/>')
        parts.append(f'    <rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{stage_h:.1f}" rx="8" fill="{stage_bg}" stroke="{FOLK_OCHRE}" stroke-width="1.3"/>')
        parts.append(f'    <circle cx="{mid_x:.1f}" cy="{mid_y:.1f}" r="{min(sw, stage_h) * 0.34:.1f}" fill="none" stroke="{SANDSTONE_WARM}" stroke-width="1.2" stroke-dasharray="6 5" opacity="0.55"/>')
        parts.append(f'    <g clip-path="url(#{clip_id})">{fx_svg}</g>')
        parts.append(f'    <rect x="{cx_card + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" rx="8" fill="{PARCHMENT_CREAM}"/>')
        parts.append(f'    <line x1="{cx_card + 2:.1f}" y1="{strip_y:.1f}" x2="{cx_card + card_w - 2:.1f}" y2="{strip_y:.1f}" stroke="{INK_INDIGO}" stroke-width="1.2" opacity="0.45"/>')
        parts.append(f'    <rect x="{cx_card + 10:.1f}" y="{strip_y + 10:.1f}" width="34" height="24" rx="5" fill="{pal["badge"]}" stroke="{INK_INDIGO}" stroke-width="1.4"/>')
        badge_txt_col = INK_INDIGO if st_key == "divine_gold_motes" else PARCHMENT_IVORY
        parts.append(f'    <text x="{cx_card + 27:.1f}" y="{strip_y + 27:.1f}" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="{badge_txt_col}">{num}</text>')
        parts.append(f'    <text x="{cx_card + 52:.1f}" y="{strip_y + 26:.1f}" font-family="Georgia, serif" font-size="12.8" font-weight="700" fill="{INK_INDIGO}">{html.escape(title)}</text>')
        parts.append(f'    <text x="{cx_card + 52:.1f}" y="{strip_y + 45:.1f}" font-family="monospace" font-size="11.0" fill="{INK_EARTH}">{html.escape(st_key)} • {html.escape(m_key)}</text>')
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)


# Convenience alias for name-based weapon summon/dismiss calls
render_weapon_summon = summon_weapon_by_name


def _render_palm_grip_clasp(
    hx: float,
    hy: float,
    angle_deg: float,
    fig_scale: float,
    skin_pal: Optional[Dict[str, str]],
    vis: float,
    weapon_name: str,
) -> str:
    """Render warm-crayon curled fingers & thumb clasping the weapon handle when materialized.

    Skipped for ``chakra`` (which spins poised on the raised fingertip) and when ``vis < 0.52``.
    """
    w_key = _normalize_weapon(weapon_name)
    if w_key == "chakra" or vis < 0.52:
        return ""
    clasp_op = _clamp01((vis - 0.52) / 0.28)
    if clasp_op <= 0.02:
        return ""

    sk = skin_pal if isinstance(skin_pal, dict) else {}
    sk_base = sk.get("base") or PARCHMENT_CREAM
    sk_shade = sk.get("shade") or SANDSTONE_WARM
    sk_light = sk.get("light") or PARCHMENT_IVORY
    sc = max(0.05, _finite(fig_scale, 0.165))
    r_grip = max(3.6, 28.0 * sc)
    sw = max(0.95, 6.2 * sc)
    ang = _finite(angle_deg, 0.0)

    # Three snug curled knuckles + opposing thumb pad wrapped right across the grip wrap
    fy0 = -r_grip * 0.72
    fy1 = 0.0
    fy2 = r_grip * 0.72
    fw = r_grip * 1.65
    fh = r_grip * 0.62
    return (
        f'<g class="weapon-palm-grip-clasp" transform="translate({hx:.2f},{hy:.2f}) rotate({ang:.2f})" '
        f'opacity="{clasp_op:.3f}">'
        f'  <rect x="{-fw * 0.52:.2f}" y="{fy0 - fh * 0.5:.2f}" width="{fw:.2f}" height="{fh:.2f}" rx="{fh * 0.48:.2f}" '
        f'        fill="{sk_base}" stroke="{INK_INDIGO}" stroke-width="{sw:.2f}"/>'
        f'  <rect x="{-fw * 0.56:.2f}" y="{fy1 - fh * 0.5:.2f}" width="{fw * 1.06:.2f}" height="{fh:.2f}" rx="{fh * 0.48:.2f}" '
        f'        fill="{sk_base}" stroke="{INK_INDIGO}" stroke-width="{sw:.2f}"/>'
        f'  <rect x="{-fw * 0.50:.2f}" y="{fy2 - fh * 0.5:.2f}" width="{fw * 0.96:.2f}" height="{fh:.2f}" rx="{fh * 0.48:.2f}" '
        f'        fill="{sk_shade}" stroke="{INK_INDIGO}" stroke-width="{sw:.2f}"/>'
        # Opposing thumb knuckle locking the grip from the top-inner edge
        f'  <ellipse cx="{-fw * 0.18:.2f}" cy="{fy0 - fh * 0.55:.2f}" rx="{fw * 0.42:.2f}" ry="{fh * 0.42:.2f}" '
        f'           fill="{sk_light}" stroke="{INK_INDIGO}" stroke-width="{sw * 0.92:.2f}"/>'
        f"</g>"
    )


def weapon_summon_frame(
    canon: str = "shiva",
    weapon_name: str = "trishula",
    phase: float = 0.5,
    mode: str = "summon",
    style: str = "divine_light_materialize",
    view: str = "side",
    hand: str = "right",
    w: int = 640,
    h: int = 360,
    bg: str = PARCHMENT_MAIN,
    grainy: bool = True,
    angle_deg: Optional[float] = None,
    weapon_scale: float = 0.48,
    uid: Optional[str] = None,
) -> str:
    """Render a complete hand-anchored caster + Sakuga weapon summon/dismiss SVG frame.

    Locks both the dual counter-rotating sacred mantra rings / fading lotus seals and the
    materializing/dissolving weapon strictly onto the caster's live raised/extended summoning
    palm coordinates across ``side``, ``3/4``, and ``front`` views with natural arm-catch settle
    recoil and curled-finger grip clasp.
    """
    wi = max(320, int(_finite(w, 640)))
    hi = max(240, int(_finite(h, 360)))
    u = _resolve_uid(uid)
    w_key = _normalize_weapon(weapon_name)
    vw_norm = str(view or "side").strip().lower()
    if vw_norm in ("3/4", "three_quarter", "tq"):
        vw_fig = "3/4"
    elif vw_norm in ("front", "frontal"):
        vw_fig = "front"
    else:
        vw_fig = "side"

    timing = compute_summon_timing(phase, mode)
    vis = float(timing["vis"])
    recoil_rot = float(timing["recoil_rot"])
    recoil_dy = float(timing["recoil_dy"])

    fig_svg = ""
    skin_pal: Optional[Dict[str, str]] = None
    hx, hy = wi * 0.52, hi * 0.48
    ang_use = -12.0 if angle_deg is None else _finite(angle_deg, -12.0)
    flip_bow = False
    px = wi * 0.45
    py = hi * 0.42 + (recoil_dy * 0.14 if _normalize_mode(mode) == "summon" else 0.0)
    fig_scale = min(wi / 640.0, hi / 360.0) * 0.165

    try:
        import canon_pose_hook as _cph  # type: ignore

        fig = _cph.build_canon_with_pose(canon, view=vw_fig, hide_hand_weapon=True)
        fig.place(px, py, fig_scale)
        body = getattr(fig, "main", None) or getattr(fig, "fig", None) or getattr(fig, "base", None) or fig
        skin_pal = getattr(body, "sk", None) if isinstance(getattr(body, "sk", None), dict) else None
        arms = list(getattr(body, "arms", []) or [])
        a_idx = _select_caster_arm_index(fig, hand=hand)

        # Apply subtle natural arm-catch settle recoil to the exact locked summoning arm before palm lookup
        if _normalize_mode(mode) == "summon" and abs(recoil_rot) > 0.05 and 0 <= a_idx < len(arms):
            arm = arms[a_idx]
            if hasattr(arm, "fore"):
                arm.fore = _finite(getattr(arm, "fore", 0.0), 0.0) - recoil_rot * 1.15
            if hasattr(arm, "upper"):
                arm.upper = _finite(getattr(arm, "upper", 0.0), 0.0) - recoil_rot * 0.35

        hx, hy, fore_ang = resolve_figure_palm_anchor(fig, hand=hand, arm_index=a_idx if 0 <= a_idx < len(arms) else None)
        fig_svg = fig.svg()

        # Poise Sudarshana Chakra gently at the raised fingertip so spinning rim clears the wrist
        if w_key == "chakra":
            rad_f = math.radians(fore_ang)
            tip_off = 22.0 * fig_scale
            hx = round(hx + math.cos(rad_f) * tip_off, 2)
            hy = round(hy + math.sin(rad_f) * tip_off, 2)

        # Orient Kodanda bow so bow belly & arrow always point outward/forward away from the archer
        if w_key == "bow" and hx > px:
            flip_bow = True

        if angle_deg is None:
            if w_key == "chakra":
                ang_use = 0.0
            elif w_key == "bow":
                ang_use = 0.0 if vw_fig == "side" else (6.0 if hx > px else -6.0)
            elif vw_fig == "side":
                ang_use = 12.0 if hx >= px else -12.0
            elif vw_fig == "3/4":
                ang_use = 10.0 if hx >= px else -10.0
            else:
                ang_use = 10.0 if hx >= px else -10.0
    except Exception:
        hx, hy = wi * 0.50, hi * 0.50

    w_sc = max(0.10, _finite(weapon_scale, 0.48)) * min(wi / 640.0, hi / 360.0)
    fx_svg = summon_weapon_by_name(
        weapon_name=weapon_name,
        phase=phase,
        mode=mode,
        style=style,
        cx=hx,
        cy=hy,
        scale=w_sc,
        angle_deg=ang_use,
        grainy=grainy,
        uid=f"{u}_fx",
        view=vw_fig,
        flip_x=flip_bow,
    )
    clasp_svg = _render_palm_grip_clasp(
        hx=hx,
        hy=hy,
        angle_deg=ang_use,
        fig_scale=fig_scale,
        skin_pal=skin_pal,
        vis=vis,
        weapon_name=weapon_name,
    )

    _ch_ws_defs = ''
    try:
        import crayon_human as _ch_mod
        _ch_ws_defs = f'<defs>{getattr(_ch_mod, "DEFS", "")}</defs>'
    except Exception:
        pass
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {wi} {hi}" width="{wi}" height="{hi}">{_ch_ws_defs}'
        f'  <rect x="0" y="0" width="{wi}" height="{hi}" fill="{html.escape(bg)}"/>'
        f'  <ellipse cx="{px:.1f}" cy="{hi * 0.91:.1f}" rx="{wi * 0.135:.1f}" ry="{hi * 0.036:.1f}" '
        f'fill="{SANDSTONE_WARM}" opacity="0.55"/>'
        f"  {fig_svg}"
        f"  {fx_svg}"
        f"  {clasp_svg}"
        f"</svg>"
    )


USAGE_NOTES: Dict[str, Dict[str, object]] = {
    "weapon_summon_fx": {
        "when_to_use": (
            "Summon or dismiss divine, heroic, or asura weapons directly into or out of a "
            "caster's palm during Astra invocations, battle-entry beats, or post-combat weapon dismissal. "
            "Features Sakuga dual counter-rotating warm-gold sacred mantra rings, inward-converging "
            "Kaneda light-trail spark ribbons snapping into the palm, crisp warm-ivory assembly star-glint, "
            "natural arm-catch settle recoil, and smooth golden-ember dismiss dissolution with fading lotus "
            "seal rings and upward drifting motes across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid triggering summon bursts on weapons that are already continuously held across "
            "adjacent dialogue cuts or calm narrative exposition."
        ),
        "narration_beats": [
            "astra_invocation",
            "weapon_manifestation",
            "divine_blessing_reveal",
            "post_battle_dismissal",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "weapon_summon_shimmer",
            "divine_aura_shimmer",
            "weapon_dismiss_vanish",
        ],
    },
    "divine_light_materialize": {
        "when_to_use": (
            "Primary Sakuga divine materialization for Shiva, Vishnu, Rama, or Krishna calling a "
            "sacred weapon through dual counter-rotating warm-gold mantra rings, inward Kaneda spark "
            "ribbons, and a crisp warm-ivory assembly star-glint with natural arm-catch settle recoil."
        ),
        "avoid_when": "Avoid for demonic/asura illusions where twilight-plum smoke fits better.",
        "narration_beats": ["divine_weapon_reveal", "heroic_stance_entry", "trishula_summon"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["weapon_summon_shimmer", "temple_bell_resonance"],
    },
    "lotus_bloom_summon": {
        "when_to_use": (
            "Graceful blooming marigold and rose-lotus petal summon with dual warm-gold sacred rings "
            "for Devi/Durga, Lakshmi, Vishnu's Sudarshana Chakra, or sacred Padma/Shankha reveals."
        ),
        "avoid_when": "Avoid for harsh thunderous or wrathful battle-rage strikes.",
        "narration_beats": ["devi_manifestation", "graceful_boon_grant", "chakra_reveal"],
        "recommended_views": ["3/4", "front", "side"],
        "recommended_sfx": ["weapon_summon_shimmer", "chime_lotus_bloom"],
    },
    "thunder_forge_summon": {
        "when_to_use": (
            "High-energy ochre-gold lightning snap paired with inward Kaneda spark ribbons and "
            "arm-catch settle recoil for Indra's Vajra, Kartikeya's Vel, or mid-battle counter-summons."
        ),
        "avoid_when": "Avoid in quiet temple or meditative blessing beats.",
        "narration_beats": ["vajra_call", "storm_clash_entry", "sudden_counter_summon"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["thunder_crack_bolt", "weapon_summon_shimmer"],
    },
    "fire_burst_summon": {
        "when_to_use": (
            "Agni-forged saffron and vermilion fire-scroll summon with converging Kaneda trails and "
            "warm-ivory assembly glint for Gada, Agneyastra, Hanuman, or fiery warrior weapons."
        ),
        "avoid_when": "Avoid for cool moonlit, aquatic, or serene meditative scenes.",
        "narration_beats": ["agni_astra_call", "wrathful_mace_summon", "battle_oath"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["fire_whoosh_burst", "weapon_summon_shimmer"],
    },
    "dismiss_dissolve": {
        "when_to_use": (
            "Smooth palm-anchored Sakuga weapon dematerialization with golden-ember disintegration "
            "wisps, fading lotus seal rings, and upward drifting motes across front, 3/4, and side views."
        ),
        "avoid_when": "Avoid when a weapon is physically dropped or shattered in combat.",
        "narration_beats": ["post_battle_calm", "asura_maya_vanish", "weapon_sheathe_dissolve"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["weapon_dismiss_vanish", "wind_chime_fade"],
    },
}
