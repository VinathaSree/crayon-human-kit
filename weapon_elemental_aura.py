"""weapon_elemental_aura.py — Hand-Drawn 2.5D Shin-chan Warm-Crayon Restrained Weapon Elemental Auras.

Production SVG visual-effects module upgraded in Kit v87.0.0 (Track A+B):
  - **Hilt-Clear, Blade-Locked Elemental Sheaths** (`hilt_clear=True` by default):
    Every elemental sheath (`agni_fire`, `vajra_thunder`, `rudra_ash`, `divine_gold` /
    `surya_radiance`, `shakti_crimson`, `varuna_wave` / `varuna_water`, `vayu_lotus_wind`,
    `asura_maya_smoke`) hugs the blade, prongs, or spinning rim tightly while keeping the
    hilt, crossguard, palm grip, and v80 wrist armour filigree 100% unobstructed.
  - **Hollow-Core Restraint**: Behind-weapon glow gradients use hollow-core falloff
    (center opacity <= 0.12, restrained rim peak <= 0.32) — zero muddy glow blobs covering
    hands, blades, or ornate filigree.
  - **Native 40°/60° Aerial Foreshortening**: Supports `view="front"`, `"3/4"`, `"side"`,
    `"high_angle_40"` (40° high-angle crane pitch), and `"birdseye_60"` (60° bird's-eye
    overhead pitch) with native coordinate projection, uniform calligraphic stroke weights,
    foreshortened aura ribbons, depth-compressed orbital arcs, and crisp aerial ember sparks.

Public API
----------
- ``WEAPON_AURA_ELEMENTS``
- ``WEAPON_AURA_PROFILES``
- ``WEAPON_AURA_VIEWS``
- ``ELEMENT_PALETTES``
- ``weapon_elemental_aura(cx=0.0, cy=0.0, t=0.5, element="agni_fire", weapon_shape="sword",
                          angle_deg=0.0, length=180.0, intensity=1.0, grainy=True, uid="wea",
                          view="front", hilt_clear=True) -> str``
- ``wrap_weapon_with_aura(weapon_svg, element="agni_fire", weapon_shape="sword", cx=0.0, cy=0.0,
                          angle_deg=0.0, length=180.0, t=0.5, intensity=1.0, grainy=True,
                          uid="wea", view="front", hilt_clear=True) -> str``
- ``render_weapon_aura_catalog_sheet(w=1920, h=1080) -> str``
"""

from __future__ import annotations

import itertools as _w4_it
_W4_UID_SEQ = _w4_it.count(1)


def _w4_uid(uid: str, default_prefix: str = "wea") -> str:
    if uid is None or uid == default_prefix:
        return f"{default_prefix}_{next(_W4_UID_SEQ)}"
    return str(uid)


import html
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

__version__ = "87.0.0"
KIT_VERSION = "87.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "WEAPON_AURA_ELEMENTS",
    "WEAPON_AURA_PROFILES",
    "WEAPON_AURA_VIEWS",
    "ELEMENT_PALETTES",
    "weapon_elemental_aura",
    "wrap_weapon_with_aura",
    "render_weapon_aura_catalog_sheet",
    "USAGE_NOTES",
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
PARCHMENT_CREAM = "#e8d5b0"   # Warm parchment-cream wind ribbon
PARCHMENT_CORE = "#f7e9c6"    # Warm parchment radiant core
PARCHMENT_IVORY = "#faf2dc"   # Soft ivory highlight
GOLD_GLINT = "#fff3c0"        # Warm gold specular glint
SANDSTONE_WARM = "#c9b492"    # Warm sandstone midtone

SAFFRON_FLAME = "#e89428"     # Curling saffron flame & marigold petal
TURMERIC_GOLD = "#e0b44a"     # Turmeric / temple gold
BRIGHT_GOLD = "#e8c05c"       # Sunlit brass-gold highlight
ANTIQUE_GOLD = "#c8a04a"      # Antique concentric solar gold
FOLK_OCHRE = "#c8962c"        # Folk ochre midtone
DEEP_GOLD = "#9c6b1c"         # Deep shaded gold
BRONZE_WARM = "#b9823c"       # Warm ritual bronze
AMBER_SPARK = "#d97a29"       # Warm amber thunder & ember
VERMILION_FLAME = "#c43c2e"   # Warm vermilion flame tongue
CRIMSON_EMBER = "#b8323e"     # Warm crimson-ember asura accent
KUMKUM_RED = "#8e2a22"        # Deep folk kumkum red

ROSE_LOTUS = "#d97882"        # Warm drifting rose-lotus petal
ROSE_BLUSH = "#ebd0c8"        # Soft warm petal highlight

TWILIGHT_PLUM = "#3b2a5a"     # Coiling twilight-plum maya smoke
DEEP_WINE = "#6e2438"         # Deep wine illusionary smoke

STEEL_SILVER = "#c9cedc"      # Warm silver-steel highlight
STEEL_SLATE = "#aeb8cc"       # Muted weapon steel midtone
IRON_DUSK = "#8f9ab0"         # Shaded iron blade tone
WOOD_BARK = "#8a5a2c"         # Warm bow / shaft wood
BLAZING_GOLD = "#f2c864"      # Blazing mid-ribbon solar gold
UMBER_RIM = "#5c261e"         # Burnt umber-vermilion outer brushstroke rim
SAGE_JADE_DEEP = "#36584c"    # Deep sage-jade Varuna current rim (zero cold cyan)
SAGE_JADE_MID = "#527d6c"     # Mid sage-jade swirling river current
SAGE_JADE_LIGHT = "#88ae9b"   # Light sage-jade translucent crest
SAGE_FOAM_TINT = "#d8e2d2"    # Warm sage-ivory foam tint
TEAL_OCHRE_MID = "#5a7662"    # Warm teal-ochre woodblock water midtone (zero cold cyan)
SAGE_PARCHMENT = "#d5dcc8"    # Soft sage-parchment wind ribbon tint
WARM_AMBER_GLOW = "#e69a32"   # Warm amber crackling lightning glow
SOLAR_OCHRE_DEEP = "#a87022"  # Deep solar ochre lotus-gold brushstroke rim

# v87 Rudra Ash (Sacred Vibhuti / Bhasma + Smoldering Rudra Coal) — 100% warm-crayon safe
ASH_DEEP_UMBER = "#4a3b48"    # Warm charcoal-plum ash outline
ASH_WARM_SLATE = "#7a7078"    # Warm plum-ash sheath body
ASH_SMOKE_MID = "#9a9092"     # Temple vibhuti ash midtone
ASH_PARCHMENT = "#dcd4c8"     # Pale sacred bhasma wisp highlight
RUDRA_COAL_EMBER = "#c4422c"  # Smoldering Rudra coal-ember spark

# v87 Shakti Crimson (Fierce Kumkum-Vermilion & Molten Gold) — 100% warm-crayon safe
SHAKTI_PLUM_INK = "#34182a"   # Deep wine-indigo calligraphic outline
SHAKTI_KUMKUM = "#9e2428"     # Sacred kumkum-crimson blade sheath
SHAKTI_VERMILION = "#c8382e"  # Vibrant warm vermilion-crimson edge
SHAKTI_ROSE_EMBER = "#df6e68" # Warm sindoor-rose highlight
SHAKTI_MARIGOLD = "#e6a43c"   # Molten marigold-gold inner glint

# ---------------------------------------------------------------------------
# Canonical Elemental Auras, Views & Alias Normalization
# ---------------------------------------------------------------------------
WEAPON_AURA_ELEMENTS: Tuple[str, ...] = (
    "agni_fire",
    "vajra_thunder",
    "surya_radiance",
    "varuna_water",
    "vayu_lotus_wind",
    "asura_maya_smoke",
    "rudra_ash",
    "shakti_crimson",
)

WEAPON_AURA_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

_ELEMENT_ALIASES: Dict[str, str] = {
    "agni_fire": "agni_fire",
    "agni": "agni_fire",
    "fire": "agni_fire",
    "flame": "agni_fire",
    "vajra_thunder": "vajra_thunder",
    "vajra_lightning": "vajra_thunder",
    "vajra": "vajra_thunder",
    "thunder": "vajra_thunder",
    "lightning": "vajra_thunder",
    "indra": "vajra_thunder",
    "indra_lightning": "vajra_thunder",
    "surya_radiance": "surya_radiance",
    "surya": "surya_radiance",
    "solar": "surya_radiance",
    "radiance": "surya_radiance",
    "divine": "surya_radiance",
    "divine_gold": "surya_radiance",
    "gold": "surya_radiance",
    "temple_gold": "surya_radiance",
    "brahma": "surya_radiance",
    "brahma_gold": "surya_radiance",
    "varuna_water": "varuna_water",
    "varuna_wave": "varuna_water",
    "wave_varuna": "varuna_water",
    "varuna": "varuna_water",
    "water": "varuna_water",
    "jal": "varuna_water",
    "jal_water": "varuna_water",
    "ocean": "varuna_water",
    "wave": "varuna_water",
    "vayu_lotus_wind": "vayu_lotus_wind",
    "lotus_wind": "vayu_lotus_wind",
    "vayu": "vayu_lotus_wind",
    "wind": "vayu_lotus_wind",
    "vayu_wind": "vayu_lotus_wind",
    "asura_maya_smoke": "asura_maya_smoke",
    "asura_smoke": "asura_maya_smoke",
    "asura": "asura_maya_smoke",
    "maya": "asura_maya_smoke",
    "smoke": "asura_maya_smoke",
    "rudra_ash": "rudra_ash",
    "rudra": "rudra_ash",
    "bhasma": "rudra_ash",
    "vibhuti": "rudra_ash",
    "ash": "rudra_ash",
    "shiva_ash": "rudra_ash",
    "virabhadra_ash": "rudra_ash",
    "shakti_crimson": "shakti_crimson",
    "shakti": "shakti_crimson",
    "crimson": "shakti_crimson",
    "devi_crimson": "shakti_crimson",
    "virabhadra_crimson": "shakti_crimson",
    "kumkum_crimson": "shakti_crimson",
}

ELEMENT_PALETTES: Dict[str, Dict[str, str]] = {
    "agni_fire": {
        "primary": SAFFRON_FLAME,
        "secondary": TURMERIC_GOLD,
        "accent": VERMILION_FLAME,
        "core": PARCHMENT_CORE,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_CORE,
        "grain_dark": VERMILION_FLAME,
        "label": "AGNI FIRE",
    },
    "vajra_thunder": {
        "primary": TURMERIC_GOLD,
        "secondary": AMBER_SPARK,
        "accent": PARCHMENT_MAIN,
        "core": GOLD_GLINT,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_MAIN,
        "grain_dark": DEEP_GOLD,
        "label": "VAJRA THUNDER",
    },
    "surya_radiance": {
        "primary": ANTIQUE_GOLD,
        "secondary": BRIGHT_GOLD,
        "accent": SAFFRON_FLAME,
        "core": PARCHMENT_CORE,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_IVORY,
        "grain_dark": FOLK_OCHRE,
        "label": "DIVINE GOLD",
    },
    "vayu_lotus_wind": {
        "primary": PARCHMENT_MAIN,
        "secondary": PARCHMENT_CREAM,
        "accent": ROSE_LOTUS,
        "core": SAFFRON_FLAME,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_IVORY,
        "grain_dark": INK_EARTH,
        "label": "VAYU LOTUS-WIND",
    },
    "asura_maya_smoke": {
        "primary": TWILIGHT_PLUM,
        "secondary": DEEP_WINE,
        "accent": CRIMSON_EMBER,
        "core": AMBER_SPARK,
        "ink": INK_PLUM,
        "grain_light": AMBER_SPARK,
        "grain_dark": INK_PLUM,
        "label": "ASURA MAYA SMOKE",
    },
    "varuna_water": {
        "primary": SAGE_JADE_MID,
        "secondary": SAGE_JADE_LIGHT,
        "accent": SAGE_JADE_DEEP,
        "core": PARCHMENT_IVORY,
        "ink": INK_INDIGO,
        "grain_light": PARCHMENT_IVORY,
        "grain_dark": SAGE_JADE_DEEP,
        "label": "VARUNA WAVE",
    },
    "rudra_ash": {
        "primary": ASH_WARM_SLATE,
        "secondary": ASH_SMOKE_MID,
        "accent": RUDRA_COAL_EMBER,
        "core": ASH_PARCHMENT,
        "ink": ASH_DEEP_UMBER,
        "grain_light": ASH_PARCHMENT,
        "grain_dark": RUDRA_COAL_EMBER,
        "label": "RUDRA ASH",
    },
    "shakti_crimson": {
        "primary": SHAKTI_KUMKUM,
        "secondary": SHAKTI_VERMILION,
        "accent": SHAKTI_ROSE_EMBER,
        "core": SHAKTI_MARIGOLD,
        "ink": SHAKTI_PLUM_INK,
        "grain_light": PARCHMENT_IVORY,
        "grain_dark": SHAKTI_KUMKUM,
        "label": "SHAKTI CRIMSON",
    },
}

# ---------------------------------------------------------------------------
# Weapon-Shape-Aware Geometry Profiles (9 canonical weapon shapes)
# ---------------------------------------------------------------------------
# Local coordinate convention at angle_deg=0.0:
#   - Origin (0, 0) is weapon center.
#   - Negative Y (-y, u -> 0.0) is the weapon tip / head / upper limb.
#   - Positive Y (+y, u -> 1.0) is the weapon grip / shaft / pommel.
#   - blade_u_range defines the active blade/prong zone (hilt-clear excludes the grip!).
#   - grip_u_exclude (optional) defines a central grip exclusion band for double-ended
#     weapons (vajra, bow) so hands gripping the center remain 100% unobstructed.
WEAPON_AURA_PROFILES: Dict[str, Dict[str, Any]] = {
    "trishula": {
        "envelope": "top_heavy",
        "rx_ratio": 0.27,
        "ry_ratio": 0.54,
        "focus_y_ratio": -0.34,
        "head_rx_ratio": 0.30,
        "head_ry_ratio": 0.24,
        "shaft_rx_ratio": 0.11,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.50),
        "grip_u_exclude": None,
        "focal_points": ((-0.20, -0.37), (0.0, -0.47), (0.20, -0.37)),
        "ring_scale": 0.28,
        "description": "Top-heavy three-pronged trident crown sheath with 100% clear lower shaft & palm grip.",
    },
    "sword": {
        "envelope": "elongated",
        "rx_ratio": 0.16,
        "ry_ratio": 0.55,
        "focus_y_ratio": -0.20,
        "head_rx_ratio": 0.17,
        "head_ry_ratio": 0.36,
        "shaft_rx_ratio": 0.12,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.61),
        "grip_u_exclude": None,
        "focal_points": ((0.0, -0.46), (-0.08, -0.22), (0.08, 0.02)),
        "ring_scale": 0.22,
        "description": "Blade-locked Khadga edge-to-tip sheath stopping cleanly above crossguard & palm grip.",
    },
    "gada": {
        "envelope": "top_heavy",
        "rx_ratio": 0.26,
        "ry_ratio": 0.53,
        "focus_y_ratio": -0.31,
        "head_rx_ratio": 0.29,
        "head_ry_ratio": 0.26,
        "shaft_rx_ratio": 0.10,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.52),
        "grip_u_exclude": None,
        "focal_points": ((0.0, -0.33), (-0.16, -0.27), (0.16, -0.27)),
        "ring_scale": 0.28,
        "description": "Heavy mace-head corona sheath keeping lower grip handle unobstructed.",
    },
    "chakra": {
        "envelope": "circular",
        "rx_ratio": 0.50,
        "ry_ratio": 0.50,
        "focus_y_ratio": 0.0,
        "head_rx_ratio": 0.50,
        "head_ry_ratio": 0.50,
        "shaft_rx_ratio": 0.44,
        "curvature": 1.0,
        "blade_u_range": (0.0, 1.0),
        "grip_u_exclude": None,
        "focal_points": (
            (0.0, -0.45),
            (0.39, -0.22),
            (0.39, 0.22),
            (0.0, 0.45),
            (-0.39, 0.22),
            (-0.39, -0.22),
        ),
        "ring_scale": 0.48,
        "description": "Annular spinning toothed-rim sheath keeping central finger-hub clear.",
    },
    "bow": {
        "envelope": "curved",
        "rx_ratio": 0.30,
        "ry_ratio": 0.55,
        "focus_y_ratio": 0.0,
        "head_rx_ratio": 0.28,
        "head_ry_ratio": 0.48,
        "shaft_rx_ratio": 0.22,
        "curvature": 0.42,
        "blade_u_range": (0.02, 0.98),
        "grip_u_exclude": (0.38, 0.62),
        "focal_points": ((0.14, -0.44), (-0.18, -0.24), (-0.18, 0.24), (0.14, 0.44)),
        "ring_scale": 0.30,
        "description": "Split upper/lower curved bow-limb sheath keeping central stave grip unobstructed.",
    },
    "vajra": {
        "envelope": "double_headed",
        "rx_ratio": 0.22,
        "ry_ratio": 0.55,
        "focus_y_ratio": 0.0,
        "head_rx_ratio": 0.24,
        "head_ry_ratio": 0.22,
        "shaft_rx_ratio": 0.12,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.98),
        "grip_u_exclude": (0.36, 0.64),
        "focal_points": ((0.0, -0.42), (0.0, 0.42)),
        "ring_scale": 0.24,
        "description": "Symmetric twin-prong thunderbolt sheath keeping central lotus grip clear.",
    },
    "spear": {
        "envelope": "elongated",
        "rx_ratio": 0.15,
        "ry_ratio": 0.56,
        "focus_y_ratio": -0.34,
        "head_rx_ratio": 0.18,
        "head_ry_ratio": 0.24,
        "shaft_rx_ratio": 0.09,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.48),
        "grip_u_exclude": None,
        "focal_points": ((0.0, -0.48), (0.0, -0.28), (0.0, -0.10)),
        "ring_scale": 0.21,
        "description": "Concentrated spearhead sheath keeping lower polearm shaft & hands clear.",
    },
    "axe": {
        "envelope": "top_heavy",
        "rx_ratio": 0.29,
        "ry_ratio": 0.53,
        "focus_y_ratio": -0.30,
        "head_rx_ratio": 0.32,
        "head_ry_ratio": 0.24,
        "shaft_rx_ratio": 0.10,
        "curvature": 0.18,
        "blade_u_range": (0.02, 0.52),
        "grip_u_exclude": None,
        "focal_points": ((0.20, -0.33), (0.22, -0.18), (-0.09, -0.28)),
        "ring_scale": 0.28,
        "description": "Crescent parashu axe-blade sheath keeping lower handle grip clear.",
    },
    "generic": {
        "envelope": "balanced",
        "rx_ratio": 0.22,
        "ry_ratio": 0.53,
        "focus_y_ratio": -0.16,
        "head_rx_ratio": 0.22,
        "head_ry_ratio": 0.30,
        "shaft_rx_ratio": 0.15,
        "curvature": 0.0,
        "blade_u_range": (0.02, 0.62),
        "grip_u_exclude": None,
        "focal_points": ((0.0, -0.38), (0.0, -0.14)),
        "ring_scale": 0.26,
        "description": "Balanced blade-locked sheath envelope for custom or mythic props.",
    },
}


# ---------------------------------------------------------------------------
# Deterministic Helpers, Aerial 40°/60° Projection & Hilt-Clear Mapping
# ---------------------------------------------------------------------------
def _sanitize_uid(uid: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", str(uid or "wea")).strip("_")
    return cleaned or "wea"


def _normalize_element(element: str) -> str:
    key = str(element or "agni_fire").strip().lower().replace("-", "_").replace(" ", "_")
    return _ELEMENT_ALIASES.get(key, "agni_fire")


def _normalize_shape(weapon_shape: str) -> str:
    key = str(weapon_shape or "sword").strip().lower().replace("-", "_").replace(" ", "_")
    return key if key in WEAPON_AURA_PROFILES else "generic"


def _safe_finite(val: Any, default: float) -> float:
    """Convert value to a finite float, falling back to ``default`` on NaN, +/-inf, or invalid input."""
    try:
        num = float(val)
    except (TypeError, ValueError):
        return float(default)
    return num if math.isfinite(num) else float(default)


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _safe_finite(val, lo)
    return max(lo, min(hi, v))


def _hash01(idx: int, seed: int = 17) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0) without global RNG state."""
    x = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return x - math.floor(x)


def _boil_step(t: float) -> int:
    """Discrete 6-step Shin-chan crayon line-boil cadence per animation cycle."""
    safe_t = _safe_finite(t, 0.5)
    return int(math.floor((safe_t % 1.0) * 6.0))


_VIEW_SCALES: Dict[str, Tuple[float, float]] = {
    "front": (1.00, 1.00),
    "3/4": (0.90, 1.00),
    "three_quarter": (0.90, 1.00),
    "side": (0.76, 1.02),
    "profile": (0.76, 1.02),
    "high_angle_40": (1.02, 0.766),
    "birdseye_60": (1.05, 0.520),
}


def _normalize_view(view: str) -> str:
    key = str(view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if key in ("3/4", "three_quarter", "3_4", "34"):
        return "3/4"
    if key in ("side", "profile", "side_left", "side_right"):
        return "side"
    if key in ("high_angle_40", "40", "40deg", "40_deg", "high_40", "high_angle", "crane_40", "aerial_40"):
        return "high_angle_40"
    if key in (
        "birdseye_60",
        "60",
        "60deg",
        "60_deg",
        "bird_60",
        "birds_eye_60",
        "bird_eye_60",
        "bird_eye",
        "overhead_60",
        "aerial_60",
    ):
        return "birdseye_60"
    return "front"


def _view_scale_xy(view: str) -> Tuple[float, float]:
    return _VIEW_SCALES.get(_normalize_view(view), (1.0, 1.0))


def _is_aerial_view(view: str) -> bool:
    return _normalize_view(view) in ("high_angle_40", "birdseye_60")


def _project_pt(x: float, y: float, view: str = "front") -> Tuple[float, float]:
    """Project local weapon-space coordinates into the target camera view with uniform strokes."""
    vx, vy = _view_scale_xy(view)
    return (x * vx, y * vy)


def _active_u_segments(profile: Dict[str, Any], hilt_clear: bool = True) -> List[Tuple[float, float]]:
    """Return active blade/prong u-segments, excluding the hilt/palm grip when ``hilt_clear=True``."""
    if not hilt_clear:
        return [(0.04, 0.94)]
    u0, u1 = profile.get("blade_u_range", (0.02, 0.62))
    exc = profile.get("grip_u_exclude")
    if exc is not None:
        g0, g1 = exc
        return [(u0, max(u0 + 0.08, g0 - 0.02)), (min(u1 - 0.08, g1 + 0.02), u1)]
    return [(u0, u1)]


def _map_active_u(profile: Dict[str, Any], frac: float, hilt_clear: bool = True) -> float:
    """Map normalized progress ``frac`` in [0, 1] into the active blade/prong u-range."""
    f = _clamp(_safe_finite(frac, 0.5), 0.0, 1.0)
    segs = _active_u_segments(profile, hilt_clear=hilt_clear)
    if len(segs) == 1:
        a, b = segs[0]
        return a + f * (b - a)
    # Split evenly between upper & lower prong segments (vajra, bow)
    if f < 0.5:
        a, b = segs[0]
        return a + (f * 2.0) * (b - a)
    a, b = segs[1]
    return a + ((f - 0.5) * 2.0) * (b - a)


def _active_focal_points(profile: Dict[str, Any], hilt_clear: bool = True) -> List[Tuple[float, float]]:
    """Return blade/prong focal points, filtering out any point inside a hand-grip zone."""
    fps = list(profile.get("focal_points", ((0.0, -0.35),)))
    if not hilt_clear or profile["envelope"] == "circular":
        return fps
    exc = profile.get("grip_u_exclude")
    u0, u1 = profile.get("blade_u_range", (0.02, 0.62))
    ry_r = max(0.2, float(profile.get("ry_ratio", 0.54)))
    out: List[Tuple[float, float]] = []
    for fx_r, fy_r in fps:
        u_est = (fy_r / ry_r + 1.0) * 0.5
        if exc is not None:
            if exc[0] <= u_est <= exc[1]:
                continue
        else:
            if u_est > u1 + 0.04:
                continue
        out.append((fx_r, fy_r))
    return out or fps[:1]


def _envelope_point(
    profile: Dict[str, Any],
    u: float,
    length: float,
    side: float = 0.0,
    radial_mul: float = 1.0,
    view: str = "front",
) -> Tuple[float, float]:
    """Sample a natively view-projected point along/around the weapon silhouette for u in [0.0, 1.0]."""
    u = _clamp(_safe_finite(u, 0.5), 0.0, 1.0)
    length = max(32.0, _safe_finite(length, 180.0))
    side = _safe_finite(side, 0.0)
    radial_mul = max(0.1, _safe_finite(radial_mul, 1.0))
    env = profile["envelope"]
    rx = profile["rx_ratio"] * length * radial_mul
    ry = profile["ry_ratio"] * length * radial_mul

    if env == "circular":
        ang = u * math.tau - math.pi * 0.5
        r_eff = rx * (1.0 + 0.12 * side)
        return _project_pt(math.cos(ang) * r_eff, math.sin(ang) * r_eff, view)

    y = (-1.0 + 2.0 * u) * ry

    if env == "curved":
        arc_x = (0.14 - profile["curvature"] * math.sin(u * math.pi)) * length
        width = rx * (0.26 + 0.40 * math.sin(u * math.pi))
        return _project_pt(arc_x + side * width, y, view)

    if env == "top_heavy":
        if u < 0.42:
            head_bulge = math.sin((u / 0.42) * math.pi)
            width = (profile["shaft_rx_ratio"] + (profile["head_rx_ratio"] - profile["shaft_rx_ratio"]) * head_bulge) * length * radial_mul
        else:
            width = profile["shaft_rx_ratio"] * length * radial_mul * (1.0 - 0.25 * (u - 0.42))
        x_bias = 0.08 * length if profile.get("curvature", 0.0) > 0.0 and u < 0.42 else 0.0
        return _project_pt(x_bias + side * width, y, view)

    if env == "double_headed":
        bell = abs(math.cos(u * math.pi))
        width = (profile["shaft_rx_ratio"] + (profile["head_rx_ratio"] - profile["shaft_rx_ratio"]) * (bell ** 1.35)) * length * radial_mul
        return _project_pt(side * width, y, view)

    taper = math.sin(min(1.0, u * 1.08) * math.pi)
    width = (profile["shaft_rx_ratio"] * 0.62 + (profile["head_rx_ratio"] - profile["shaft_rx_ratio"] * 0.32) * taper) * length * radial_mul
    return _project_pt(side * width, y, view)


def _hollow_blade_glow(
    profile: Dict[str, Any],
    length: float,
    intensity: float,
    uid: str,
    grad_suffix: str,
    core_col: str,
    mid_col: str,
    rim_col: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[str, str]:
    """Build a v87 hollow-core radial gradient & blade-locked ellipse (core opacity <= 0.12).

    Prevents muddy glow blobs from obscuring weapon details, hands, or v80 armour filigree.
    """
    vx, vy = _view_scale_xy(view)
    fy_raw = profile["focus_y_ratio"] * length
    if hilt_clear and profile["envelope"] in ("elongated", "balanced"):
        # Shift center firmly onto the blade zone (well above hilt/crossguard)
        fy_raw = min(fy_raw, -0.18 * length)
    elif hilt_clear and profile["envelope"] == "top_heavy":
        fy_raw = min(fy_raw, -0.32 * length)

    cx_g, cy_g = _project_pt(0.0, fy_raw, view)
    hrx = profile["head_rx_ratio"] * length * 1.24 * vx
    hry = profile["head_ry_ratio"] * length * (1.16 if hilt_clear else 1.42) * vy
    if profile["envelope"] == "circular":
        hrx = profile["rx_ratio"] * length * 1.26 * vx
        hry = profile["ry_ratio"] * length * 1.26 * vy

    op_core = _clamp(0.10 * intensity, 0.04, 0.12)
    op_mid = _clamp(0.24 * intensity, 0.08, 0.30)
    op_rim = _clamp(0.16 * intensity, 0.05, 0.22)
    gid = f"{uid}_{grad_suffix}"
    grad = (
        f'<radialGradient id="{gid}" cx="50%" cy="50%" r="52%">'
        f'<stop offset="0%" stop-color="{core_col}" stop-opacity="{op_core:.2f}"/>'
        f'<stop offset="34%" stop-color="{core_col}" stop-opacity="{op_core * 0.85:.2f}"/>'
        f'<stop offset="64%" stop-color="{mid_col}" stop-opacity="{op_mid:.2f}"/>'
        f'<stop offset="86%" stop-color="{rim_col}" stop-opacity="{op_rim:.2f}"/>'
        f'<stop offset="100%" stop-color="{rim_col}" stop-opacity="0"/>'
        f"</radialGradient>"
    )
    shape = (
        f'<ellipse cx="{cx_g:.1f}" cy="{cy_g:.1f}" rx="{hrx:.1f}" ry="{hry:.1f}" '
        f'fill="url(#{gid})"/>'
    )
    return grad, shape


def _aerial_foreshortened_halo(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    primary_col: str,
    core_col: str,
    ink_col: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str]]:
    """Emit crisp foreshortened overhead orbital aura arcs & sparks for 40°/60° aerial views."""
    vkey = _normalize_view(view)
    if vkey not in ("high_angle_40", "birdseye_60"):
        return [], []
    vx, vy = _view_scale_xy(vkey)
    lsc = _len_scale(length)
    phase = _safe_finite(t, 0.5) % 1.0
    boil = _boil_step(t)
    fy_raw = profile["focus_y_ratio"] * length
    if hilt_clear and profile["envelope"] in ("elongated", "balanced"):
        fy_raw = min(fy_raw, -0.22 * length)
    elif hilt_clear and profile["envelope"] == "top_heavy":
        fy_raw = min(fy_raw, -0.34 * length)
    cx_a, cy_a = _project_pt(0.0, fy_raw, vkey)

    # Overhead foreshortened orbital ellipse around blade/prong crown
    rx_o = max(length * 0.24, profile["head_rx_ratio"] * length * 1.32) * vx
    ry_o = rx_o * (0.42 if vkey == "birdseye_60" else 0.62)

    behind_a: List[str] = [f'<g class="weapon-aura-aerial-orbit" data-view="{vkey}">']
    front_a: List[str] = [f'<g class="weapon-aura-aerial-sparks" data-view="{vkey}">']

    # Open staggered 125-degree calligraphic sweep arcs (behind & front) for organic 3D aerial depth
    for half_idx, (a0, span_a, r_mul, target_l, op_m) in enumerate((
        (math.pi * 1.08, math.pi * 0.70, 0.96, behind_a, 0.68),
        (math.pi * 0.14, math.pi * 0.68, 1.04, front_a, 0.86),
    )):
        pts: List[Tuple[float, float]] = []
        steps = 12
        for k in range(steps + 1):
            frac = k / float(steps)
            ang = a0 + frac * span_a + phase * math.tau * 0.28
            # Slight organic spiral flare toward the trailing whip tip
            rad_flare = r_mul * (0.94 + 0.14 * frac)
            px = cx_a + math.cos(ang) * rx_o * rad_flare
            py = cy_a + math.sin(ang) * ry_o * rad_flare
            pts.append((px, py))
        d_orb = _brush_ribbon_poly(
            pts,
            max_hw=max(1.4, 2.5 * lsc * _clamp(intensity, 0.6, 1.25)),
            min_hw=0.22,
            pressure_bias=0.48,
            boil=boil,
            seed=191 + half_idx,
        )
        d_in = _brush_ribbon_poly(
            pts,
            max_hw=max(0.65, 1.05 * lsc * _clamp(intensity, 0.6, 1.25)),
            min_hw=0.14,
            pressure_bias=0.48,
            boil=boil,
            seed=199 + half_idx,
        )
        target_l.append(
            f'<path d="{d_orb}" fill="{primary_col}" fill-opacity="{_clamp(0.76 * op_m * intensity, 0.26, 0.90):.2f}" '
            f'stroke="{ink_col}" stroke-width="{max(0.7, 0.95 * lsc):.1f}" stroke-linejoin="round"/>'
        )
        target_l.append(
            f'<path d="{d_in}" fill="{core_col}" fill-opacity="{_clamp(0.86 * op_m * intensity, 0.30, 0.94):.2f}"/>'
        )

    # Crisp foreshortened aerial spark streaks orbiting the projected crown plane
    spark_n = 7 if vkey == "birdseye_60" else 5
    for i in range(spark_n):
        ang = (i / float(spark_n)) * math.tau + phase * math.tau * 0.65
        rad_m = 0.88 + 0.32 * _hash01(i + boil, 211)
        sx = cx_a + math.cos(ang) * rx_o * rad_m
        sy = cy_a + math.sin(ang) * ry_o * rad_m
        # Tangent streak along projected orbital velocity
        tx = -math.sin(ang) * length * 0.045
        ty = math.cos(ang) * length * 0.045 * (0.45 if vkey == "birdseye_60" else 0.64)
        sr = max(1.0, 1.65 * lsc * (0.7 + 0.5 * _hash01(i, 223)))
        front_a.append(
            f'<line x1="{sx - tx * 0.6:.1f}" y1="{sy - ty * 0.6:.1f}" x2="{sx + tx:.1f}" y2="{sy + ty:.1f}" '
            f'stroke="{primary_col}" stroke-width="{max(0.9, sr * 0.95):.1f}" stroke-linecap="round" '
            f'opacity="{_clamp(0.82 * intensity, 0.30, 0.92):.2f}"/>'
        )
        front_a.append(
            f'<circle cx="{sx + tx:.1f}" cy="{sy + ty:.1f}" r="{sr:.1f}" fill="{core_col}" '
            f'stroke="{ink_col}" stroke-width="{max(0.55, sr * 0.32):.1f}" '
            f'opacity="{_clamp(0.90 * intensity, 0.35, 0.96):.2f}"/>'
        )

    behind_a.append("</g>")
    front_a.append("</g>")
    return behind_a, front_a


def _crayon_grain_speckles(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    light_hex: str,
    dark_hex: str,
    ink_hex: str,
    seed: int = 11,
    view: str = "front",
    hilt_clear: bool = True,
) -> List[str]:
    """Emit tactile Shin-chan crayon grain tooth speckles & short dry-brush flecks (hilt-clear!)."""
    length = max(32.0, _safe_finite(length, 180.0))
    t = _safe_finite(t, 0.5)
    intensity = _clamp(_safe_finite(intensity, 1.0), 0.15, 2.2)
    boil = _boil_step(t)
    count = max(10, int(round(18 * intensity)))
    parts: List[str] = ['<g class="weapon-aura-crayon-grain">']
    for i in range(count):
        frac = _hash01(i * 3 + boil * 13, seed)
        u = _map_active_u(profile, frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 5 + boil * 7, seed + 3) * 2.0 - 1.0) * 1.06
        px, py = _envelope_point(profile, u, length, side=side, radial_mul=0.98, view=view)
        vx, vy = _view_scale_xy(view)
        jx = (_hash01(i * 7 + boil * 5, seed + 9) - 0.5) * length * 0.045 * vx
        jy = (_hash01(i * 11 + boil * 3, seed + 13) - 0.5) * length * 0.045 * vy
        x = px + jx
        y = py + jy
        r = max(0.8, length * (0.0040 + 0.0052 * _hash01(i + 21, seed)))
        op = _clamp((0.28 + 0.38 * _hash01(i * 2 + boil, seed + 5)) * intensity, 0.14, 0.78)
        mod = i % 5
        if mod == 0:
            ang = _hash01(i + boil, seed + 19) * math.tau
            dx = math.cos(ang) * r * 2.5
            dy = math.sin(ang) * r * 2.5
            parts.append(
                f'<line x1="{x - dx:.1f}" y1="{y - dy:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" '
                f'stroke="{ink_hex}" stroke-width="{max(0.75, r * 0.62):.1f}" '
                f'stroke-linecap="round" opacity="{op * 0.68:.2f}"/>'
            )
        elif mod in (1, 2):
            parts.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{light_hex}" fill-opacity="{op:.2f}"/>'
            )
        else:
            parts.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.90:.1f}" fill="{dark_hex}" fill-opacity="{op * 0.80:.2f}"/>'
            )
    parts.append("</g>")
    return parts


def _len_scale(length: float) -> float:
    """Smoothly bounded scale factor so short blades (45px) and long tridents (360px) stay balanced."""
    safe_len = max(32.0, _safe_finite(length, 180.0))
    return _clamp(safe_len / 180.0, 0.36, 2.25)


def _polyline_normals(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    n = len(pts)
    norms: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        norms.append((-dy / ln, dx / ln))
    return norms


def _brush_ribbon_poly(
    pts: Sequence[Tuple[float, float]],
    max_hw: float,
    min_hw: float = 0.25,
    taper_pow: float = 0.85,
    pressure_bias: float = 0.42,
    boil: int = 0,
    seed: int = 7,
) -> str:
    """Build a calligraphic variable-width brushstroke polygon tapering to needle-fine tips."""
    n = len(pts)
    if n < 2:
        return ""
    norms = _polyline_normals(pts)
    left_p: List[Tuple[float, float]] = []
    right_p: List[Tuple[float, float]] = []
    for i, ((x, y), (nx, ny)) in enumerate(zip(pts, norms)):
        u = i / float(n - 1)
        if u <= 0.0 or u >= 1.0:
            prof = 0.0
        elif u < pressure_bias:
            prof = math.sin((u / max(0.08, pressure_bias)) * (math.pi * 0.5)) ** taper_pow
        else:
            prof = math.sin(((1.0 - u) / max(0.08, 1.0 - pressure_bias)) * (math.pi * 0.5)) ** (taper_pow * 1.18)
        tooth = 1.0 + 0.14 * (_hash01(i * 7 + boil * 3, seed) - 0.5)
        hw = max(0.15, (min_hw + (max_hw - min_hw) * prof) * tooth)
        if i == 0 or i == n - 1:
            hw = max(0.15, min_hw * 0.55)
        left_p.append((x + nx * hw, y + ny * hw))
        right_p.append((x - nx * hw, y - ny * hw))
    poly = left_p + list(reversed(right_p))
    return "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in poly) + " Z"


def _brush_striation_path(
    pts: Sequence[Tuple[float, float]],
    offset_px: float,
    start_frac: float = 0.08,
    end_frac: float = 0.92,
) -> str:
    """Generate an offset dry-brush bristle / woodblock-print flow striation path along ``pts``."""
    n = len(pts)
    if n < 3:
        return ""
    norms = _polyline_normals(pts)
    i0 = max(0, int(round(start_frac * (n - 1))))
    i1 = min(n - 1, max(i0 + 1, int(round(end_frac * (n - 1)))))
    sub: List[Tuple[float, float]] = []
    for i in range(i0, i1 + 1):
        u = (i - i0) / float(max(1, i1 - i0))
        env = math.sin(u * math.pi) ** 0.55
        nx, ny = norms[i]
        sub.append((pts[i][0] + nx * offset_px * env, pts[i][1] + ny * offset_px * env))
    if len(sub) < 2:
        return ""
    segs = [f"M {sub[0][0]:.1f},{sub[0][1]:.1f}"]
    for k in range(1, len(sub) - 1):
        mx = (sub[k][0] + sub[k + 1][0]) * 0.5
        my = (sub[k][1] + sub[k + 1][1]) * 0.5
        segs.append(f"Q {sub[k][0]:.1f},{sub[k][1]:.1f} {mx:.1f},{my:.1f}")
    segs.append(f"L {sub[-1][0]:.1f},{sub[-1][1]:.1f}")
    return " ".join(segs)


def _sample_cubic(
    p0: Tuple[float, float],
    c1: Tuple[float, float],
    c2: Tuple[float, float],
    p3: Tuple[float, float],
    steps: int = 12,
) -> List[Tuple[float, float]]:
    out: List[Tuple[float, float]] = []
    for k in range(steps + 1):
        u = k / float(steps)
        m = 1.0 - u
        x = (m ** 3) * p0[0] + 3 * (m ** 2) * u * c1[0] + 3 * m * (u ** 2) * c2[0] + (u ** 3) * p3[0]
        y = (m ** 3) * p0[1] + 3 * (m ** 2) * u * c1[1] + 3 * m * (u ** 2) * c2[1] + (u ** 3) * p3[1]
        out.append((x, y))
    return out


def _tapered_lightning_poly(
    pts: Sequence[Tuple[float, float]],
    root_hw: float,
    tip_hw: float = 0.35,
) -> str:
    """Build a razor-tapered jagged lightning bolt polygon (broad charged root -> sharp needle tip)."""
    n = len(pts)
    if n < 2:
        return ""
    norms = _polyline_normals(pts)
    left_p: List[Tuple[float, float]] = []
    right_p: List[Tuple[float, float]] = []
    for i, ((x, y), (nx, ny)) in enumerate(zip(pts, norms)):
        u = i / float(n - 1)
        if i == 0 or i == n - 1:
            hw = 0.22
        elif u < 0.18:
            prof = 0.28 + 0.72 * (u / 0.18)
            hw = tip_hw + (root_hw - tip_hw) * prof
        else:
            prof = max(0.0, (1.0 - (u - 0.18) / 0.82) ** 1.18)
            hw = tip_hw + (root_hw - tip_hw) * prof
        left_p.append((x + nx * hw, y + ny * hw))
        right_p.append((x - nx * hw, y - ny * hw))
    poly = left_p + list(reversed(right_p))
    return "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in poly) + " Z"


def _sample_helical_runs(
    profile: Dict[str, Any],
    length: float,
    base_phase: float,
    turns: float,
    side_amp: float,
    radial_mul: float,
    boil: int,
    r_i: int,
    view: str = "front",
    hilt_clear: bool = True,
    steps: int = 20,
) -> List[Tuple[bool, List[Tuple[float, float]]]]:
    """Sample blade-locked helical front/behind runs per active u-segment (never bridging over a grip!)."""
    vx, vy = _view_scale_xy(view)
    all_runs: List[Tuple[bool, List[Tuple[float, float]]]] = []
    for seg_idx, (u_start, u_end) in enumerate(_active_u_segments(profile, hilt_clear=hilt_clear)):
        seg_steps = max(10, steps if len(_active_u_segments(profile, hilt_clear)) == 1 else steps // 2)
        cur_front = False
        cur_pts: List[Tuple[float, float]] = []
        for s_i in range(seg_steps + 1):
            frac = s_i / float(seg_steps)
            u = u_start + frac * (u_end - u_start)
            ang = base_phase + (frac + seg_idx * 0.5) * math.tau * turns
            is_front = math.cos(ang) >= 0.0
            side = math.sin(ang) * side_amp
            px, py = _envelope_point(profile, u, length, side=side, radial_mul=radial_mul, view=view)
            wob = math.sin(frac * 8.0 + boil * 0.9 + r_i + seg_idx) * length * 0.011 * vx
            pt = (px + wob, py - math.sin(frac * math.pi) * length * 0.015 * vy)
            if not cur_pts:
                cur_front = is_front
                cur_pts = [pt]
            elif is_front == cur_front:
                cur_pts.append(pt)
            else:
                cur_pts.append(pt)
                all_runs.append((cur_front, cur_pts))
                cur_front = is_front
                cur_pts = [pt]
        if len(cur_pts) >= 2:
            all_runs.append((cur_front, cur_pts))
    return all_runs


def _calligraphic_spine_curls(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    element_key: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str]]:
    """Emit restrained blade-locked calligraphic brushwork curls along the active blade/prongs."""
    safe_len = max(32.0, _safe_finite(length, 180.0))
    safe_t = _safe_finite(t, 0.5)
    safe_int = _clamp(_safe_finite(intensity, 1.0), 0.15, 2.2)
    lsc = _len_scale(safe_len)
    vx, vy = _view_scale_xy(view)
    phase = safe_t % 1.0
    boil = _boil_step(safe_t)
    pal = ELEMENT_PALETTES[element_key]

    ink_col = pal["ink"]
    prim_col = pal["primary"]
    sec_col = pal["secondary"]
    acc_col = pal["accent"]
    core_col = pal["core"]

    behind_curls: List[str] = [
        f'<g class="weapon-aura-calligraphic-spine" data-element="{html.escape(element_key)}">'
    ]
    front_curls: List[str] = [
        f'<g class="weapon-aura-calligraphic-curls" data-element="{html.escape(element_key)}">'
    ]

    # 1. Restrained blade-locked spine ribbon per active segment (never crosses grip!)
    for seg_idx, (u_a, u_b) in enumerate(_active_u_segments(profile, hilt_clear=hilt_clear)):
        spine_steps = 12
        center_pts: List[Tuple[float, float]] = []
        for k in range(spine_steps + 1):
            frac = k / float(spine_steps)
            u = u_a + frac * (u_b - u_a)
            wave = math.sin(frac * math.tau * 1.05 + phase * math.tau + seg_idx) * 0.24
            px, py = _envelope_point(profile, u, safe_len, side=wave, radial_mul=0.88, view=view)
            wob = math.sin(k * 1.9 + boil * 0.7) * safe_len * 0.0035 * vx
            center_pts.append((px + wob, py))

        ribbon_d = _brush_ribbon_poly(
            center_pts,
            max_hw=safe_len * 0.018 * _clamp(safe_int, 0.6, 1.30),
            min_hw=0.30,
            pressure_bias=0.36,
            boil=boil,
            seed=23 + seg_idx,
        )
        behind_curls.append(
            f'<path d="{ribbon_d}" fill="{prim_col}" fill-opacity="{_clamp(0.32 * safe_int, 0.12, 0.50):.2f}" '
            f'stroke="{ink_col}" stroke-width="{max(0.8, 1.1 * lsc):.1f}" stroke-linejoin="round" '
            f'opacity="{_clamp(0.70 * safe_int, 0.28, 0.86):.2f}"/>'
        )
        stri_d = _brush_striation_path(center_pts, offset_px=safe_len * 0.007, start_frac=0.10, end_frac=0.88)
        if stri_d:
            behind_curls.append(
                f'<path d="{stri_d}" fill="none" stroke="{core_col}" '
                f'stroke-width="{max(0.7, 0.95 * lsc * _clamp(safe_int, 0.7, 1.25)):.1f}" stroke-linecap="round" '
                f'opacity="{_clamp(0.68 * safe_int, 0.24, 0.86):.2f}"/>'
            )

    # 2. Restrained alternating calligraphic curls branching off the blade edge only
    curl_count = 4 if profile["envelope"] != "circular" else 5
    for idx in range(curl_count):
        frac = 0.08 + (idx / float(max(1, curl_count - 1))) * 0.82
        u = _map_active_u(profile, frac, hilt_clear=hilt_clear)
        side = -1.0 if idx % 2 == 0 else 1.0
        bx, by = _envelope_point(profile, u, safe_len, side=side * 0.68, radial_mul=0.92, view=view)
        reach = safe_len * (0.082 + 0.028 * _hash01(idx * 5 + boil, 139)) * _clamp(safe_int, 0.55, 1.25) * vx
        lift = safe_len * (0.056 + 0.020 * math.sin(phase * math.tau + idx * 1.4)) * vy
        sway = math.sin(phase * math.tau + idx * 1.7 + boil * 0.5) * safe_len * 0.014 * vx

        if element_key == "vajra_thunder":
            pts_bolt = [
                (bx, by),
                (bx + side * reach * 0.56 + sway, by - lift * 0.40),
                (bx + side * reach * 0.30 - sway * 0.45, by - lift * 0.76),
                (bx + side * reach * 1.02 + sway, by - lift * 1.12),
                (bx + side * reach * 0.78 + sway * 0.5, by - lift * 1.24),
            ]
            d_bolt = _tapered_lightning_poly(pts_bolt, root_hw=max(1.5, 2.9 * lsc * _clamp(safe_int, 0.65, 1.25)), tip_hw=0.28)
            d_core = _tapered_lightning_poly(pts_bolt, root_hw=max(0.75, 1.35 * lsc * _clamp(safe_int, 0.65, 1.25)), tip_hw=0.18)
            front_curls.append(
                f'<path d="{d_bolt}" fill="{sec_col}" stroke="{ink_col}" '
                f'stroke-width="{max(0.7, 0.95 * lsc):.1f}" stroke-linejoin="miter" opacity="0.88"/>'
            )
            front_curls.append(f'<path d="{d_core}" fill="{core_col}" opacity="0.94"/>')
            tipx, tipy = pts_bolt[-1]
            dot_r = max(0.85, 1.2 * lsc)
            front_curls.append(
                f'<circle cx="{tipx:.1f}" cy="{tipy:.1f}" r="{dot_r:.1f}" fill="{core_col}" '
                f'stroke="{ink_col}" stroke-width="{max(0.5, dot_r * 0.35):.1f}" opacity="0.90"/>'
            )
        else:
            c1 = (bx + side * reach * 0.74 + sway, by - lift * 0.16)
            c2 = (bx + side * reach * 1.12 + sway * 0.5, by - lift * 0.92)
            tip = (bx + side * reach * 0.54 + sway * 0.3, by - lift * 1.14)
            hook = (tip[0] - side * reach * 0.26, tip[1] + lift * 0.22)
            curl_pts = _sample_cubic((bx, by), c1, c2, tip, steps=9)
            curl_pts.append(((tip[0] + hook[0]) * 0.5 - side * reach * 0.06, tip[1] + lift * 0.04))
            curl_pts.append(hook)

            hw_main = max(1.5, 3.2 * lsc * _clamp(safe_int, 0.6, 1.25))
            d_outer = _brush_ribbon_poly(curl_pts, max_hw=hw_main, min_hw=0.22, pressure_bias=0.34, boil=boil, seed=31 + idx)
            d_inner = _brush_ribbon_poly(curl_pts, max_hw=hw_main * 0.42, min_hw=0.16, pressure_bias=0.32, boil=boil, seed=41 + idx)
            pig_col = acc_col if idx % 2 == 0 else prim_col
            hi_col = core_col if element_key != "asura_maya_smoke" else acc_col
            front_curls.append(
                f'<path d="{d_outer}" fill="{pig_col}" fill-opacity="{_clamp(0.82 * safe_int, 0.32, 0.92):.2f}" '
                f'stroke="{ink_col}" stroke-width="{max(0.7, 1.0 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            front_curls.append(
                f'<path d="{d_inner}" fill="{hi_col}" fill-opacity="{_clamp(0.82 * safe_int, 0.30, 0.94):.2f}"/>'
            )
            fx = tip[0] + side * safe_len * 0.020 * vx
            fy = tip[1] - safe_len * 0.018 * vy
            fr = max(0.85, 1.3 * lsc)
            front_curls.append(
                f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr:.1f}" fill="{hi_col}" '
                f'stroke="{ink_col}" stroke-width="{max(0.5, fr * 0.34):.1f}" '
                f'opacity="{_clamp(0.84 * safe_int, 0.30, 0.94):.2f}"/>'
            )

    behind_curls.append("</g>")
    front_curls.append("</g>")
    return behind_curls, front_curls


# ---------------------------------------------------------------------------
# Element Renderers (each returns (defs_list, behind_list, front_list))
# ---------------------------------------------------------------------------
def _tapered_ribbon_poly_pts(
    pts: Sequence[Tuple[float, float]],
    max_hw: float,
    min_hw: float = 0.45,
) -> str:
    return _brush_ribbon_poly(pts, max_hw=max_hw, min_hw=min_hw, taper_pow=0.82, pressure_bias=0.45)


def _s_curve_flame_path(
    bx: float,
    by: float,
    tx: float,
    ty: float,
    base_w: float,
    sway: float,
) -> str:
    """Calligraphic Hinokami Kagura S-curved flame tongue with organic teardrop root & curled brush tip."""
    dx = tx - bx
    dy = ty - by
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    rx = bx - ux * (base_w * 0.64)
    ry = by - uy * (base_w * 0.64)
    l1x = bx + ux * (ln * 0.24) + nx * (base_w * 0.90) + sway * 0.62
    l1y = by + uy * (ln * 0.24) + ny * (base_w * 0.90)
    l2x = bx + ux * (ln * 0.66) + nx * (base_w * 0.30) - sway * 0.52
    l2y = by + uy * (ln * 0.66) + ny * (base_w * 0.30)
    r2x = bx + ux * (ln * 0.64) - nx * (base_w * 0.40) - sway * 0.28
    r2y = by + uy * (ln * 0.64) - ny * (base_w * 0.40)
    r1x = bx + ux * (ln * 0.22) - nx * (base_w * 0.84) + sway * 0.48
    r1y = by + uy * (ln * 0.22) - ny * (base_w * 0.84)
    hx = tx + nx * (sway * 0.20) + ux * (base_w * 0.16)
    hy = ty + ny * (sway * 0.20) + uy * (base_w * 0.16)
    return (
        f"M {rx:.1f},{ry:.1f} "
        f"C {l1x:.1f},{l1y:.1f} {l2x:.1f},{l2y:.1f} {hx:.1f},{hy:.1f} "
        f"C {r2x:.1f},{r2y:.1f} {r1x:.1f},{r1y:.1f} {rx:.1f},{ry:.1f} Z"
    )


def _render_agni_fire(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Agni Fire (v87): Restrained hilt-clear, blade-locked calligraphic flame sheath."""
    pal = ELEMENT_PALETTES["agni_fire"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "agni_glow",
        PARCHMENT_IVORY, SAFFRON_FLAME, VERMILION_FLAME, view=view, hilt_clear=hilt_clear,
    )
    defs = [
        glow_grad,
        f'<linearGradient id="{uid}_agni_tongue" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{UMBER_RIM}" stop-opacity="0.90"/>'
        f'<stop offset="24%" stop-color="{VERMILION_FLAME}" stop-opacity="0.95"/>'
        f'<stop offset="64%" stop-color="{SAFFRON_FLAME}" stop-opacity="0.95"/>'
        f'<stop offset="88%" stop-color="{BLAZING_GOLD}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.98"/>'
        f"</linearGradient>",
    ]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Restrained blade-hugging helical flame-brush ribbons (2 sleek coils, hilt-clear!)
    for r_i in range(2):
        base_phase = phase * math.tau + r_i * math.pi
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=1.05, side_amp=0.88 + 0.14 * r_i,
            radial_mul=0.94, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=20,
        )
        max_hw = max(2.0, length * (0.023 - 0.003 * r_i) * _clamp(intensity, 0.58, 1.24))
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target = front if is_front_run else behind
            op_m = 0.78 if is_front_run else 0.74
            d_rim = _brush_ribbon_poly(run_pts, max_hw * 1.12, 0.30, pressure_bias=0.38, boil=boil, seed=11 + r_i)
            d_mid = _brush_ribbon_poly(run_pts, max_hw * 0.70, 0.22, pressure_bias=0.36, boil=boil, seed=21 + r_i)
            d_core = _brush_ribbon_poly(run_pts, max_hw * 0.28, 0.16, pressure_bias=0.35, boil=boil, seed=31 + r_i)
            target.append(
                f'<path d="{d_rim}" fill="{VERMILION_FLAME}" fill-opacity="{_clamp(0.84 * op_m * intensity, 0.28, 0.92):.2f}" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(0.8, 1.15 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            target.append(
                f'<path d="{d_mid}" fill="{SAFFRON_FLAME if r_i % 2 == 0 else BLAZING_GOLD}" '
                f'fill-opacity="{_clamp(0.90 * op_m * intensity, 0.32, 0.94):.2f}"/>'
            )
            target.append(
                f'<path d="{d_core}" fill="{PARCHMENT_IVORY}" '
                f'fill-opacity="{_clamp(0.88 * op_m * intensity, 0.28, 0.96):.2f}"/>'
            )

    # 2. Blade-locked curling flame tongues (strictly within active blade/prong zone)
    tongue_count = 8 if profile["envelope"] != "circular" else 10
    for i in range(tongue_count):
        frac = (i + 0.3) / float(tongue_count)
        u = _map_active_u(profile, frac, hilt_clear=hilt_clear)
        side = -1.0 if i % 2 == 0 else 1.0
        if profile["envelope"] == "circular":
            bx, by = _envelope_point(profile, u, length, side=0.22, radial_mul=0.90, view=view)
            out_ang = u * math.tau - math.pi * 0.5 + 0.36 * math.sin(phase * math.tau + i)
            t_len = length * (0.18 + 0.09 * _hash01(i + boil, 3)) * _clamp(intensity, 0.55, 1.25)
            tx = bx + math.cos(out_ang) * t_len * vx
            ty = by + math.sin(out_ang) * t_len * vy
        else:
            bx, by = _envelope_point(profile, u, length, side=side * 0.72, radial_mul=0.90, view=view)
            curl = side * length * (0.12 + 0.06 * math.sin(phase * math.tau + i * 1.45)) * vx
            rise = length * (0.14 + 0.08 * _hash01(i * 3 + boil, 7)) * _clamp(intensity, 0.55, 1.22) * vy
            tx = bx + curl * 0.80
            ty = by - rise

        w_base = length * (0.036 + 0.014 * (i % 3)) * _clamp(intensity, 0.55, 1.24)
        sway = math.sin(phase * math.tau + i * 1.7 + boil * 0.5) * w_base * 1.15
        d_outer = _s_curve_flame_path(bx, by, tx, ty, w_base * 1.08, sway)
        behind.append(
            f'<path d="{d_outer}" fill="url(#{uid}_agni_tongue)" fill-opacity="{_clamp(0.84 * intensity, 0.34, 0.94):.2f}" '
            f'stroke="{INK_SEPIA}" stroke-width="{max(0.8, 1.2 * lsc):.1f}" stroke-linejoin="round"/>'
        )
        mx_t = bx + (tx - bx) * 0.74 + sway * 0.12
        my_t = by + (ty - by) * 0.74
        d_mid = _s_curve_flame_path(bx, by, mx_t, my_t, w_base * 0.64, sway * 0.78)
        behind.append(
            f'<path d="{d_mid}" fill="{BLAZING_GOLD if i % 2 == 0 else SAFFRON_FLAME}" '
            f'fill-opacity="{_clamp(0.86 * intensity, 0.34, 0.94):.2f}"/>'
        )
        ix = bx + (tx - bx) * 0.50
        iy = by + (ty - by) * 0.50
        d_core = _s_curve_flame_path(bx, by, ix, iy, w_base * 0.28, sway * 0.48)
        behind.append(
            f'<path d="{d_core}" fill="{PARCHMENT_IVORY}" fill-opacity="{_clamp(0.90 * intensity, 0.36, 0.96):.2f}"/>'
        )

    # 3. Front flame wisps kissing active blade/prong focal points only
    for idx_fp, (fpx_r, fpy_r) in enumerate(_active_focal_points(profile, hilt_clear=hilt_clear)):
        fx, fy_p = _project_pt(fpx_r * length, fpy_r * length, view)
        sway = math.sin(phase * math.tau + idx_fp * 1.9) * length * 0.042 * vx
        f_h = length * (0.12 + 0.04 * (idx_fp % 2)) * _clamp(intensity, 0.55, 1.25) * vy
        f_w = length * 0.032 * _clamp(intensity, 0.55, 1.24)
        d_f_out = _s_curve_flame_path(fx, fy_p + f_w * 0.20, fx + sway * 0.90, fy_p - f_h, f_w, sway)
        front.append(
            f'<path d="{d_f_out}" fill="{SAFFRON_FLAME}" fill-opacity="{_clamp(0.78 * intensity, 0.28, 0.88):.2f}" '
            f'stroke="{UMBER_RIM}" stroke-width="{max(0.8, 1.1 * lsc):.1f}" stroke-linejoin="round"/>'
        )
        d_f_in = _s_curve_flame_path(fx, fy_p + f_w * 0.10, fx + sway * 0.48, fy_p - f_h * 0.54, f_w * 0.40, sway * 0.52)
        front.append(
            f'<path d="{d_f_in}" fill="{PARCHMENT_IVORY}" fill-opacity="{_clamp(0.90 * intensity, 0.36, 0.96):.2f}"/>'
        )

    # 4. Kinetic teardrop ember flicks rising strictly from blade/prong zone
    ember_count = max(10, int(round(16 * intensity)))
    for i in range(ember_count):
        frac = (i / float(ember_count) + phase * 0.48) % 1.0
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 3 + 1, 29) * 2.0 - 1.0) * 1.18
        ex, ey = _envelope_point(profile, u, length, side=side, radial_mul=1.06, view=view)
        ey -= phase * length * 0.07 * (0.4 + _hash01(i, 31)) * vy
        er = max(1.1, 1.9 * lsc * (0.65 + 0.65 * _hash01(i + 7, 37)))
        col = PARCHMENT_IVORY if i % 4 == 0 else (BLAZING_GOLD if i % 2 == 0 else VERMILION_FLAME)
        tilt = -90.0 + (_hash01(i, 41) - 0.5) * 34.0
        d_emb = (
            f"M {er * 2.4:.1f},0 Q {er * 0.35:.1f},{-er * 0.72:.1f} {-er * 1.5:.1f},0 "
            f"Q {er * 0.35:.1f},{er * 0.72:.1f} {er * 2.4:.1f},0 Z"
        )
        front.append(
            f'<path d="{d_emb}" transform="translate({ex:.1f},{ey:.1f}) rotate({tilt:.1f})" '
            f'fill="{col}" fill-opacity="{_clamp(0.88 * intensity, 0.34, 0.96):.2f}" '
            f'stroke="{INK_SEPIA}" stroke-width="{max(0.5, er * 0.24):.1f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, SAFFRON_FLAME, PARCHMENT_IVORY, INK_SEPIA, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "agni_fire", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=17, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_vajra_thunder(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Vajra Thunder (v87): Hilt-clear, blade-locked razor-tapered lightning crackles."""
    pal = ELEMENT_PALETTES["vajra_thunder"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "vajra_glow",
        PARCHMENT_IVORY, BLAZING_GOLD, WARM_AMBER_GLOW, view=view, hilt_clear=hilt_clear,
    )
    defs = [glow_grad]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Crackling electric corona arcs around active blade/prong focal points only
    for idx_fp, (fpx_r, fpy_r) in enumerate(_active_focal_points(profile, hilt_clear=hilt_clear)):
        fx, fy_p = _project_pt(fpx_r * length, fpy_r * length, view)
        cr = length * (0.105 + 0.024 * math.sin(phase * math.tau + idx_fp)) * _clamp(intensity, 0.6, 1.24)
        for arc_k in range(2):
            a_start = phase * math.tau + idx_fp * 1.7 + arc_k * math.pi
            arc_pts: List[Tuple[float, float]] = []
            for k in range(7):
                ang = a_start + (k / 6.0) * (math.pi * 0.76)
                jag = 1.0 + 0.22 * ((_hash01(k * 7 + idx_fp * 13 + arc_k * 19 + boil, 53) - 0.5) * 2.0)
                arc_pts.append((fx + math.cos(ang) * cr * jag * vx, fy_p + math.sin(ang) * cr * jag * vy))
            d_c_out = _brush_ribbon_poly(arc_pts, max_hw=max(1.3, 2.3 * lsc * _clamp(intensity, 0.6, 1.25)), min_hw=0.22, pressure_bias=0.5, boil=boil, seed=53 + idx_fp)
            d_c_in = _brush_ribbon_poly(arc_pts, max_hw=max(0.65, 1.05 * lsc * _clamp(intensity, 0.6, 1.25)), min_hw=0.14, pressure_bias=0.5, boil=boil, seed=63 + idx_fp)
            target_c = front if arc_k == 1 else behind
            target_c.append(
                f'<path d="{d_c_out}" fill="{WARM_AMBER_GLOW}" stroke="{INK_INDIGO}" '
                f'stroke-width="{max(0.6, 0.85 * lsc):.1f}" stroke-linejoin="miter" opacity="0.86"/>'
            )
            target_c.append(f'<path d="{d_c_in}" fill="{PARCHMENT_IVORY}" opacity="0.95"/>')

    # 2. Razor-tapered jagged forked lightning crackles strictly along active blade/prong segments
    segs_active = _active_u_segments(profile, hilt_clear=hilt_clear)
    arc_count = 7 if profile["envelope"] != "circular" else 8
    for a_i in range(arc_count):
        is_front = (a_i % 2 == 1)
        side = -1.0 if a_i % 2 == 0 else 1.0
        u_lo, u_hi = segs_active[a_i % len(segs_active)]
        span = max(0.12, u_hi - u_lo)
        f0 = ((a_i * 0.14 + phase * 0.22 + _hash01(a_i, 31) * 0.12) % 0.55)
        f1 = min(0.98, f0 + 0.34 + 0.18 * _hash01(a_i + boil, 37))
        u0 = u_lo + f0 * span
        u1 = u_lo + f1 * span
        segs = 6
        xy_pts: List[Tuple[float, float]] = []
        for s_i in range(segs + 1):
            frac = s_i / float(segs)
            u = u0 + (u1 - u0) * frac
            bow_base = (0.30 - 0.60 * frac) if (is_front and a_i % 3 == 0) else (0.68 + 0.36 * math.sin(frac * math.pi))
            bow = side * (bow_base + 0.16 * _hash01(a_i * 5 + s_i, 39))
            px, py = _envelope_point(profile, u, length, side=bow, radial_mul=0.98, view=view)
            if 0 < s_i < segs:
                zig_dir = 1.0 if _hash01(a_i * 13 + s_i * 3 + boil * 5, 41) > 0.46 else -1.0
                zig = zig_dir * length * (0.036 + 0.038 * _hash01(a_i * 11 + s_i + boil * 5, 43)) * vx
                px += zig
                py += (_hash01(a_i * 7 + s_i + boil * 3, 47) - 0.5) * length * 0.034 * vy
            xy_pts.append((px, py))

        root_hw = max(1.5, 3.1 * lsc * _clamp(intensity, 0.55, 1.24))
        target_list = front if is_front else behind
        d_halo = _tapered_lightning_poly(xy_pts, root_hw=root_hw * 1.24, tip_hw=0.30)
        d_mid = _tapered_lightning_poly(xy_pts, root_hw=root_hw * 0.80, tip_hw=0.22)
        d_core = _tapered_lightning_poly(xy_pts, root_hw=root_hw * 0.36, tip_hw=0.16)
        target_list.append(
            f'<path d="{d_halo}" fill="{AMBER_SPARK}" fill-opacity="{_clamp(0.84 * intensity, 0.34, 0.92):.2f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{max(0.8, 1.2 * lsc):.1f}" stroke-linejoin="miter"/>'
        )
        target_list.append(f'<path d="{d_mid}" fill="{BLAZING_GOLD}" fill-opacity="{_clamp(0.92 * intensity, 0.38, 0.96):.2f}"/>')
        target_list.append(f'<path d="{d_core}" fill="{PARCHMENT_IVORY}" fill-opacity="{_clamp(0.95 * intensity, 0.42, 0.98):.2f}"/>')

        for b_idx, node_idx in enumerate((2, 4)):
            if node_idx < len(xy_pts) - 1:
                bx0, by0 = xy_pts[node_idx]
                f_dir = side * (1.0 if b_idx == 0 else -0.75)
                f_len = length * (0.09 + 0.055 * _hash01(a_i * 19 + b_idx + boil, 59))
                bx1 = bx0 + f_dir * f_len * 0.52 * vx
                by1 = by0 + (_hash01(a_i * 23 + b_idx, 61) - 0.5) * f_len * 0.72 * vy
                bx2 = bx1 + f_dir * f_len * 0.54 * vx
                by2 = by1 + (_hash01(a_i * 29 + b_idx, 67) - 0.5) * f_len * 0.78 * vy
                fork_pts = [(bx0, by0), (bx1, by1), (bx2, by2)]
                d_fk_out = _tapered_lightning_poly(fork_pts, root_hw=root_hw * 0.58, tip_hw=0.20)
                d_fk_core = _tapered_lightning_poly(fork_pts, root_hw=root_hw * 0.26, tip_hw=0.14)
                target_list.append(
                    f'<path d="{d_fk_out}" fill="{WARM_AMBER_GLOW}" stroke="{INK_INDIGO}" '
                    f'stroke-width="{max(0.6, 0.9 * lsc):.1f}" stroke-linejoin="miter" opacity="0.88"/>'
                )
                target_list.append(f'<path d="{d_fk_core}" fill="{PARCHMENT_IVORY}" opacity="0.95"/>')

    # 3. Sharp 4-point electric discharge stars strictly around blade/prong zone
    star_anchors: List[Tuple[float, float]] = [
        _project_pt(fx_r * length, fy_r * length, view)
        for fx_r, fy_r in _active_focal_points(profile, hilt_clear=hilt_clear)
    ]
    for extra in range(5):
        u_s = _map_active_u(profile, (extra * 0.19 + 0.08 + phase * 0.25) % 0.95, hilt_clear=hilt_clear)
        side_s = 1.08 if extra % 2 == 0 else -1.08
        star_anchors.append(_envelope_point(profile, u_s, length, side=side_s, radial_mul=1.04, view=view))

    for s_idx, (sx, sy) in enumerate(star_anchors):
        pulse = 0.74 + 0.32 * math.sin(phase * math.tau + s_idx * 1.4 + boil * 0.6)
        r_out = length * (0.040 + 0.014 * (s_idx % 2)) * pulse * _clamp(intensity, 0.5, 1.26)
        r_in = r_out * 0.20
        rot = (s_idx * 23 + boil * 17) * math.pi / 180.0
        s_pts: List[str] = []
        for k in range(8):
            ang = rot + k * (math.pi / 4.0)
            rr = r_out if k % 2 == 0 else r_in
            s_pts.append(f"{sx + math.cos(ang) * rr:.1f},{sy + math.sin(ang) * rr:.1f}")
        col = PARCHMENT_IVORY if s_idx % 2 == 0 else BLAZING_GOLD
        front.append(
            f'<polygon points="{" ".join(s_pts)}" fill="{col}" stroke="{INK_INDIGO}" '
            f'stroke-width="{max(0.7, 0.95 * lsc):.1f}" stroke-linejoin="miter" '
            f'opacity="{_clamp(0.94 * intensity, 0.4, 0.98):.2f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, BLAZING_GOLD, PARCHMENT_IVORY, INK_INDIGO, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "vajra_thunder", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=47, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_surya_radiance(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Divine Gold / Surya Radiance (v87): Hilt-clear hollow-core temple-gold sheath & yantra arcs."""
    pal = ELEMENT_PALETTES["surya_radiance"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)
    fy_raw = profile["focus_y_ratio"] * length
    if hilt_clear and profile["envelope"] in ("elongated", "balanced"):
        fy_raw = min(fy_raw, -0.22 * length)
    cx_f, cy_f = _project_pt(0.0, fy_raw, view)
    ring_r = profile["ring_scale"] * length

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "surya_halo",
        PARCHMENT_IVORY, BLAZING_GOLD, SAFFRON_FLAME, view=view, hilt_clear=hilt_clear,
    )
    defs = [
        glow_grad,
        f'<linearGradient id="{uid}_lotus_gold" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{SOLAR_OCHRE_DEEP}" stop-opacity="0.86"/>'
        f'<stop offset="34%" stop-color="{SAFFRON_FLAME}" stop-opacity="0.90"/>'
        f'<stop offset="70%" stop-color="{BLAZING_GOLD}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.98"/>'
        f"</linearGradient>",
    ]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Foreshortened concentric hand-drawn temple-gold yantra rings around blade focus
    ring_specs = (
        (1.18, SAFFRON_FLAME, 3.0, "", 0.26),
        (1.10, ANTIQUE_GOLD, 2.0, f"{ring_r * 0.26:.1f} {ring_r * 0.12:.1f}", 0.80),
        (0.90, BLAZING_GOLD, 1.7, f"{ring_r * 0.16:.1f} {ring_r * 0.09:.1f}", 0.86),
        (0.72, PARCHMENT_IVORY, 1.2, f"{ring_r * 0.11:.1f} {ring_r * 0.06:.1f}", 0.82),
    )
    for mul, col, sw_base, dash, op in ring_specs:
        rrx = ring_r * mul * vx
        rry = ring_r * mul * vy
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        behind.append(
            f'<ellipse cx="{cx_f:.1f}" cy="{cy_f:.1f}" rx="{rrx:.1f}" ry="{rry:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{max(0.95, sw_base * lsc):.1f}"{dash_attr} '
            f'opacity="{_clamp(op * intensity, 0.20, 0.94):.2f}"/>'
        )

    # 2. Blade-locked calligraphic solar-gold silk brushwork wisps
    for r_i in range(2):
        base_phase = phase * math.tau + r_i * math.pi
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=1.08, side_amp=0.92 + 0.14 * r_i,
            radial_mul=0.95, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=20,
        )
        max_hw = max(2.1, length * (0.023 - 0.003 * r_i) * _clamp(intensity, 0.58, 1.25))
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target = front if is_front_run else behind
            op_m = 0.88 if is_front_run else 0.72
            d_gold = _brush_ribbon_poly(run_pts, max_hw * 1.10, 0.26, pressure_bias=0.40, boil=boil, seed=61 + r_i)
            d_core = _brush_ribbon_poly(run_pts, max_hw * 0.40, 0.16, pressure_bias=0.38, boil=boil, seed=71 + r_i)
            target.append(
                f'<path d="{d_gold}" fill="{BLAZING_GOLD if r_i % 2 == 0 else SAFFRON_FLAME}" '
                f'fill-opacity="{_clamp(0.82 * op_m * intensity, 0.28, 0.92):.2f}" '
                f'stroke="{SOLAR_OCHRE_DEEP}" stroke-width="{max(0.7, 1.0 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            target.append(
                f'<path d="{d_core}" fill="{PARCHMENT_IVORY}" '
                f'fill-opacity="{_clamp(0.88 * op_m * intensity, 0.30, 0.96):.2f}"/>'
            )

    # 3. Flowing S-curved lotus-petal solar-gold wisps projected around blade focus
    petal_count = 8
    for i in range(petal_count):
        ang = (i / float(petal_count)) * math.tau + phase * math.tau * 0.35
        swirl = 0.26 + 0.08 * math.sin(phase * math.tau * 2.0 + i * 1.3)
        r_in = ring_r * (0.76 if i % 2 == 0 else 0.86)
        r_out = ring_r * (1.36 if i % 2 == 0 else 1.18) * _clamp(intensity, 0.6, 1.24)
        bx = cx_f + math.cos(ang) * r_in * vx
        by = cy_f + math.sin(ang) * r_in * vy
        tx = cx_f + math.cos(ang + swirl) * r_out * vx
        ty = cy_f + math.sin(ang + swirl) * r_out * vy
        w_pet = ring_r * (0.19 if i % 2 == 0 else 0.14)
        sway_p = w_pet * 0.80 * (1.0 if i % 2 == 0 else -0.75)
        d_pet = _s_curve_flame_path(bx, by, tx, ty, w_pet, sway_p)
        fill_p = f"url(#{uid}_lotus_gold)" if i % 2 == 0 else BLAZING_GOLD
        behind.append(
            f'<path d="{d_pet}" fill="{fill_p}" fill-opacity="{_clamp(0.82 * intensity, 0.28, 0.92):.2f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{max(0.75, 1.05 * lsc):.1f}" stroke-linejoin="round"/>'
        )

    # 4. Front sun-glint cross flares on active blade focal points + sacred motes
    for idx_fp, (fpx_r, fpy_r) in enumerate(_active_focal_points(profile, hilt_clear=hilt_clear)):
        fx, fy_p = _project_pt(fpx_r * length, fpy_r * length, view)
        pulse = 0.78 + 0.24 * math.sin(phase * math.tau + idx_fp * 1.2)
        fl = length * 0.088 * pulse * _clamp(intensity, 0.55, 1.26)
        fw = fl * 0.16
        d_cross = (
            f"M {fx:.1f},{fy_p - fl:.1f} Q {fx + fw:.1f},{fy_p - fw:.1f} {fx + fl * 0.78:.1f},{fy_p:.1f} "
            f"Q {fx + fw:.1f},{fy_p + fw:.1f} {fx:.1f},{fy_p + fl:.1f} "
            f"Q {fx - fw:.1f},{fy_p + fw:.1f} {fx - fl * 0.78:.1f},{fy_p:.1f} "
            f"Q {fx - fw:.1f},{fy_p - fw:.1f} {fx:.1f},{fy_p - fl:.1f} Z"
        )
        front.append(
            f'<path d="{d_cross}" fill="{PARCHMENT_IVORY}" fill-opacity="{_clamp(0.92 * intensity, 0.35, 0.98):.2f}" '
            f'stroke="{ANTIQUE_GOLD}" stroke-width="{max(0.75, 1.0 * lsc):.1f}"/>'
        )

    mote_count = max(10, int(round(14 * intensity)))
    for i in range(mote_count):
        ang = (i / float(mote_count)) * math.tau + phase * math.tau * 0.5
        dist = ring_r * (0.72 + 0.72 * _hash01(i + 3, 61))
        mx = cx_f + math.cos(ang) * dist * vx
        my = cy_f + math.sin(ang) * dist * vy
        mr = max(1.1, 1.8 * lsc * (0.7 + 0.6 * _hash01(i + 9, 67)))
        col = PARCHMENT_IVORY if i % 2 == 0 else BLAZING_GOLD
        front.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{col}" '
            f'fill-opacity="{_clamp(0.86 * intensity, 0.3, 0.95):.2f}" '
            f'stroke="{DEEP_GOLD}" stroke-width="{max(0.5, mr * 0.28):.1f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, BLAZING_GOLD, PARCHMENT_IVORY, SOLAR_OCHRE_DEEP, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "surya_radiance", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=71, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_varuna_water(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Varuna Wave / Water (v87): Hilt-clear blade-locked warm-jade ukiyo-e crests (0 cold cyan)."""
    pal = ELEMENT_PALETTES["varuna_water"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "varuna_mist",
        PARCHMENT_IVORY, SAGE_JADE_LIGHT, TEAL_OCHRE_MID, view=view, hilt_clear=hilt_clear,
    )
    defs = [glow_grad]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Restrained blade-locked ukiyo-e warm-jade wave ribbons
    for r_i in range(2):
        base_phase = phase * math.tau + r_i * math.pi
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=0.92, side_amp=0.96 + 0.16 * r_i,
            radial_mul=0.96, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=22,
        )
        max_hw = max(2.8, length * (0.032 - 0.004 * r_i) * _clamp(intensity, 0.58, 1.25))
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target_list = front if is_front_run else behind
            op_mul = 0.90 if is_front_run else 0.74
            d_outer = _brush_ribbon_poly(run_pts, max_hw * 1.12, 0.32, pressure_bias=0.40, boil=boil, seed=71 + r_i)
            d_mid = _brush_ribbon_poly(run_pts, max_hw * 0.74, 0.24, pressure_bias=0.38, boil=boil, seed=81 + r_i)
            d_crest = _brush_ribbon_poly(run_pts, max_hw * 0.28, 0.14, pressure_bias=0.36, boil=boil, seed=91 + r_i)
            target_list.append(
                f'<path d="{d_outer}" fill="{SAGE_JADE_DEEP}" stroke="{INK_INDIGO}" '
                f'stroke-width="{max(0.8, 1.15 * lsc):.1f}" stroke-linejoin="round" '
                f'opacity="{_clamp(0.86 * op_mul * intensity, 0.30, 0.94):.2f}"/>'
            )
            mid_col = SAGE_JADE_MID if r_i == 0 else TEAL_OCHRE_MID
            target_list.append(
                f'<path d="{d_mid}" fill="{mid_col}" opacity="{_clamp(0.90 * op_mul * intensity, 0.34, 0.95):.2f}"/>'
            )
            target_list.append(
                f'<path d="{d_crest}" fill="{SAGE_FOAM_TINT}" opacity="{_clamp(0.86 * op_mul * intensity, 0.30, 0.94):.2f}"/>'
            )
            for s_off, s_col, s_w in ((max_hw * 0.44, PARCHMENT_IVORY, 1.0), (-max_hw * 0.34, SAGE_JADE_DEEP, 0.9)):
                d_str = _brush_striation_path(run_pts, offset_px=s_off, start_frac=0.10, end_frac=0.88)
                if d_str:
                    target_list.append(
                        f'<path d="{d_str}" fill="none" stroke="{s_col}" '
                        f'stroke-width="{max(0.6, s_w * lsc):.1f}" stroke-linecap="round" '
                        f'opacity="{_clamp(0.74 * op_mul * intensity, 0.24, 0.88):.2f}"/>'
                    )

    # 2. Hokusai curling foam-claw crests breaking off active blade edges only
    for ci in range(5):
        u = _map_active_u(profile, 0.08 + (ci / 4.0) * 0.80, hilt_clear=hilt_clear)
        side = -1.0 if ci % 2 == 0 else 1.0
        bx, by = _envelope_point(profile, u, length, side=side * 0.86, radial_mul=0.98, view=view)
        cr = length * (0.068 + 0.024 * _hash01(ci + boil, 79)) * _clamp(intensity, 0.58, 1.24)
        target_list = front if ci % 2 == 0 else behind
        for f_k, (ang_off, len_m, w_m) in enumerate(((-0.20, 1.05, 0.24), (0.08, 0.82, 0.20))):
            dx_f = side * cr * len_m * math.cos(ang_off) * vx
            dy_f = -cr * len_m * (0.76 + 0.20 * math.sin(ang_off)) * vy
            c1 = (bx + dx_f * 0.56, by + dy_f * 0.14)
            c2 = (bx + dx_f * 1.06, by + dy_f * 0.70)
            tip = (bx + dx_f * 0.72, by + dy_f * 1.00)
            f_pts = _sample_cubic((bx, by), c1, c2, tip, steps=8)
            f_pts.append((tip[0] - side * cr * 0.16 * vx, tip[1] + cr * 0.14 * vy))
            d_claw = _brush_ribbon_poly(f_pts, max_hw=max(1.4, cr * w_m), min_hw=0.20, pressure_bias=0.35, boil=boil, seed=101 + ci * 3 + f_k)
            target_list.append(
                f'<path d="{d_claw}" fill="{PARCHMENT_IVORY if f_k == 0 else SAGE_FOAM_TINT}" '
                f'stroke="{SAGE_JADE_DEEP}" stroke-width="{max(0.7, 0.95 * lsc):.1f}" stroke-linejoin="round" '
                f'opacity="{_clamp(0.90 * intensity, 0.34, 0.95):.2f}"/>'
            )

    # 3. Splashing warm-ivory & sage-jade spray droplets strictly around blade zone
    drop_count = max(10, int(round(16 * intensity)))
    for i in range(drop_count):
        frac = ((i / float(drop_count)) + phase * 0.48) % 1.0
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 5 + boil, 89) * 2.0 - 1.0) * 1.20
        dx, dy = _envelope_point(profile, u, length, side=side, radial_mul=1.06, view=view)
        dr = max(1.1, 1.8 * lsc * (0.65 + 0.75 * _hash01(i + 3, 97)))
        col = PARCHMENT_IVORY if i % 3 != 0 else SAGE_JADE_LIGHT
        tilt = -75.0 + side * 32.0
        d_drop = (
            f"M {dr * 1.9:.1f},0 Q {dr * 0.2:.1f},{-dr * 0.85:.1f} {-dr * 1.1:.1f},0 "
            f"Q {dr * 0.2:.1f},{dr * 0.85:.1f} {dr * 1.9:.1f},0 Z"
        )
        front.append(
            f'<path d="{d_drop}" transform="translate({dx:.1f},{dy:.1f}) rotate({tilt:.1f})" '
            f'fill="{col}" stroke="{SAGE_JADE_DEEP}" stroke-width="{max(0.55, dr * 0.26):.1f}" '
            f'opacity="{_clamp(0.88 * intensity, 0.34, 0.95):.2f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, SAGE_JADE_LIGHT, PARCHMENT_IVORY, SAGE_JADE_DEEP, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "varuna_water", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=83, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_vayu_lotus_wind(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Vayu Lotus-Wind (v87): Hilt-clear blade-locked sage-parchment slipstreams & drifting lotus petals."""
    pal = ELEMENT_PALETTES["vayu_lotus_wind"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "vayu_mist",
        PARCHMENT_IVORY, SAGE_PARCHMENT, SANDSTONE_WARM, view=view, hilt_clear=hilt_clear,
    )
    defs = [glow_grad]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    for r_i in range(3):
        base_phase = phase * math.tau + r_i * (math.tau / 3.0)
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=1.08, side_amp=0.98 + 0.14 * (r_i % 2),
            radial_mul=0.98, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=20,
        )
        max_hw = max(2.2, length * (0.026 - 0.003 * (r_i % 2)) * _clamp(intensity, 0.58, 1.25))
        rib_col = SAGE_PARCHMENT if r_i % 2 == 0 else PARCHMENT_CREAM
        edge_col = SAGE_JADE_MID if r_i % 2 == 0 else INK_EARTH
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target_list = front if is_front_run else behind
            op_mul = 0.88 if is_front_run else 0.68
            d_rib = _brush_ribbon_poly(run_pts, max_hw * 1.08, 0.22, pressure_bias=0.38, boil=boil, seed=111 + r_i)
            d_hi = _brush_ribbon_poly(run_pts, max_hw * 0.40, 0.15, pressure_bias=0.36, boil=boil, seed=121 + r_i)
            target_list.append(
                f'<path d="{d_rib}" fill="{rib_col}" fill-opacity="{_clamp(0.82 * op_mul * intensity, 0.28, 0.90):.2f}" '
                f'stroke="{SAGE_JADE_DEEP}" stroke-opacity="0.65" stroke-width="{max(0.65, 0.9 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            target_list.append(
                f'<path d="{d_hi}" fill="{PARCHMENT_IVORY}" fill-opacity="{_clamp(0.86 * op_mul * intensity, 0.28, 0.94):.2f}"/>'
            )
            d_slip = _brush_striation_path(run_pts, offset_px=max_hw * 0.56, start_frac=0.06, end_frac=0.92)
            if d_slip:
                target_list.append(
                    f'<path d="{d_slip}" fill="none" stroke="{edge_col}" '
                    f'stroke-width="{max(0.6, 0.85 * lsc):.1f}" stroke-linecap="round" '
                    f'opacity="{_clamp(0.70 * op_mul * intensity, 0.22, 0.84):.2f}"/>'
                )

    petal_count = max(8, int(round(12 * intensity)))
    for i in range(petal_count):
        frac = ((i / float(petal_count)) + phase * 0.52) % 1.0
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        ang = frac * math.tau * 2.0 + i * 0.9
        side = math.sin(ang) * (0.98 + 0.26 * _hash01(i, 83))
        px, py = _envelope_point(profile, u, length, side=side, radial_mul=1.08, view=view)
        prx = max(2.4, 4.1 * lsc * (0.75 + 0.45 * _hash01(i + 5, 89))) * _clamp(intensity, 0.6, 1.24)
        pry = prx * 0.54
        rot = (i * 41 + phase * 220 + boil * 9) % 360
        is_rose = (i % 2 == 0)
        p_fill = ROSE_LOTUS if is_rose else SAFFRON_FLAME
        p_hi = ROSE_BLUSH if is_rose else TURMERIC_GOLD
        target_list = front if math.cos(ang) >= -0.15 else behind
        d_pet = (
            f"M {-prx:.1f},0.0 Q {-prx * 0.25:.1f},{-pry * 1.15:.1f} {prx:.1f},0.0 "
            f"Q {-prx * 0.25:.1f},{pry * 1.15:.1f} {-prx:.1f},0.0 Z"
        )
        target_list.append(
            f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f})">'
            f'<path d="{d_pet}" fill="{p_fill}" fill-opacity="{_clamp(0.88 * intensity, 0.34, 0.95):.2f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{max(0.7, 0.95 * lsc):.1f}" stroke-linejoin="round"/>'
            f'<ellipse cx="{-prx * 0.12:.1f}" cy="{-pry * 0.16:.1f}" rx="{prx * 0.36:.1f}" ry="{pry * 0.24:.1f}" '
            f'fill="{p_hi}" fill-opacity="0.62"/>'
            f"</g>"
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, SAGE_PARCHMENT, PARCHMENT_IVORY, SAGE_JADE_DEEP, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "vayu_lotus_wind", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=97, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_asura_maya_smoke(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Asura Maya Smoke (v87): Hilt-clear blade-locked twilight-plum & deep wine illusion smoke."""
    pal = ELEMENT_PALETTES["asura_maya_smoke"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "maya_cloud",
        DEEP_WINE, TWILIGHT_PLUM, INK_PLUM, view=view, hilt_clear=hilt_clear,
    )
    defs = [glow_grad]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    puff_count = 10
    for i in range(puff_count):
        frac = ((i / float(puff_count)) + phase * 0.28) % 0.96 + 0.02
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        ang = frac * math.tau * 1.5 + i * 0.7
        side = math.sin(ang) * (0.88 + 0.20 * (i % 3) * 0.5)
        px, py = _envelope_point(profile, u, length, side=side, radial_mul=0.98, view=view)
        prx = length * (0.068 + 0.026 * _hash01(i + boil, 101)) * _clamp(intensity, 0.6, 1.24) * vx
        pry = prx * (0.60 + 0.22 * _hash01(i + 5, 103)) * (vy / max(0.4, vx))
        rot = math.sin(ang) * 24.0 + (i * 19) % 36 - 18
        is_front = (i % 3 == 0)
        target_list = front if is_front else behind
        fill_col = TWILIGHT_PLUM if i % 2 == 0 else DEEP_WINE
        stroke_col = CRIMSON_EMBER if i % 3 == 0 else INK_PLUM
        op = (0.52 if is_front else 0.66) * intensity
        target_list.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{prx:.1f}" ry="{max(2.0, pry):.1f}" '
            f'transform="rotate({rot:.1f} {px:.1f} {py:.1f})" '
            f'fill="{fill_col}" fill-opacity="{_clamp(op, 0.20, 0.80):.2f}" '
            f'stroke="{stroke_col}" stroke-width="{max(0.9, 1.15 * lsc):.1f}" '
            f'stroke-dasharray="{length * 0.04:.1f} {length * 0.02:.1f}"/>'
        )

    for w_i in range(4):
        side = -1.0 if w_i % 2 == 0 else 1.0
        f0 = 0.06 + w_i * 0.18
        f1 = min(0.96, f0 + 0.36)
        u0 = _map_active_u(profile, f0, hilt_clear=hilt_clear)
        um = _map_active_u(profile, (f0 + f1) * 0.5, hilt_clear=hilt_clear)
        u1 = _map_active_u(profile, f1, hilt_clear=hilt_clear)
        p0x, p0y = _envelope_point(profile, u0, length, side=side * 0.62, radial_mul=0.98, view=view)
        pmx, pmy = _envelope_point(profile, um, length, side=-side * 0.88, radial_mul=1.08, view=view)
        p1x, p1y = _envelope_point(profile, u1, length, side=side * 0.78, radial_mul=1.00, view=view)
        wob = math.sin(phase * math.tau + w_i * 1.8 + boil * 0.5) * length * 0.032 * vx
        d_wisp = f"M {p0x:.1f},{p0y:.1f} Q {pmx + wob:.1f},{pmy - length * 0.03 * vy:.1f} {p1x:.1f},{p1y:.1f}"
        col = CRIMSON_EMBER if w_i % 2 == 0 else AMBER_SPARK
        target_list = front if w_i % 2 == 0 else behind
        target_list.append(
            f'<path d="{d_wisp}" fill="none" stroke="{INK_PLUM}" '
            f'stroke-width="{max(2.0, 2.8 * lsc * intensity):.1f}" stroke-linecap="round" opacity="0.58"/>'
        )
        target_list.append(
            f'<path d="{d_wisp}" fill="none" stroke="{col}" '
            f'stroke-width="{max(1.1, 1.6 * lsc * intensity):.1f}" stroke-linecap="round" opacity="0.84"/>'
        )

    spark_count = max(6, int(round(10 * intensity)))
    for i in range(spark_count):
        frac = ((i / float(spark_count)) + phase * 0.4) % 0.96 + 0.02
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 3 + boil, 109) * 2.0 - 1.0) * 1.08
        sx, sy = _envelope_point(profile, u, length, side=side, radial_mul=1.04, view=view)
        sr = max(1.2, 1.8 * lsc * (0.7 + 0.6 * _hash01(i + 2, 113)))
        col = AMBER_SPARK if i % 2 == 0 else CRIMSON_EMBER
        front.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{col}" '
            f'fill-opacity="{_clamp(0.86 * intensity, 0.34, 0.95):.2f}" '
            f'stroke="{INK_PLUM}" stroke-width="{max(0.55, sr * 0.32):.1f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, TWILIGHT_PLUM, CRIMSON_EMBER, INK_PLUM, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "asura_maya_smoke", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity * 1.10, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=127, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_rudra_ash(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Rudra Ash (v87 NEW): Sacred Vibhuti / Bhasma ash ribbons & smoldering Rudra coal embers."""
    pal = ELEMENT_PALETTES["rudra_ash"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "rudra_ash_glow",
        ASH_PARCHMENT, ASH_SMOKE_MID, ASH_DEEP_UMBER, view=view, hilt_clear=hilt_clear,
    )
    defs = [
        glow_grad,
        f'<linearGradient id="{uid}_bhasma_sheath" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{ASH_DEEP_UMBER}" stop-opacity="0.86"/>'
        f'<stop offset="42%" stop-color="{ASH_WARM_SLATE}" stop-opacity="0.88"/>'
        f'<stop offset="78%" stop-color="{ASH_SMOKE_MID}" stop-opacity="0.90"/>'
        f'<stop offset="100%" stop-color="{ASH_PARCHMENT}" stop-opacity="0.94"/>'
        f"</linearGradient>",
    ]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Blade-hugging sacred vibhuti ash-smoke calligraphic ribbons (hilt-clear!)
    for r_i in range(2):
        base_phase = phase * math.tau + r_i * math.pi
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=0.96, side_amp=0.88 + 0.16 * r_i,
            radial_mul=0.94, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=20,
        )
        max_hw = max(2.2, length * (0.025 - 0.003 * r_i) * _clamp(intensity, 0.58, 1.24))
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target = front if is_front_run else behind
            op_m = 0.80 if is_front_run else 0.72
            d_outer = _brush_ribbon_poly(run_pts, max_hw * 1.14, 0.28, pressure_bias=0.40, boil=boil, seed=151 + r_i)
            d_inner = _brush_ribbon_poly(run_pts, max_hw * 0.52, 0.18, pressure_bias=0.38, boil=boil, seed=161 + r_i)
            target.append(
                f'<path d="{d_outer}" fill="url(#{uid}_bhasma_sheath)" '
                f'fill-opacity="{_clamp(0.84 * op_m * intensity, 0.28, 0.90):.2f}" '
                f'stroke="{ASH_DEEP_UMBER}" stroke-width="{max(0.75, 1.1 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            target.append(
                f'<path d="{d_inner}" fill="{ASH_PARCHMENT}" '
                f'fill-opacity="{_clamp(0.82 * op_m * intensity, 0.26, 0.92):.2f}"/>'
            )
            d_str = _brush_striation_path(run_pts, offset_px=max_hw * 0.42, start_frac=0.12, end_frac=0.86)
            if d_str:
                target.append(
                    f'<path d="{d_str}" fill="none" stroke="{RUDRA_COAL_EMBER}" '
                    f'stroke-width="{max(0.65, 0.9 * lsc):.1f}" stroke-linecap="round" '
                    f'opacity="{_clamp(0.68 * op_m * intensity, 0.22, 0.84):.2f}"/>'
                )

    # 2. Drifting curling bhasma ash plumes lifting off the blade/prongs
    plume_count = 7 if profile["envelope"] != "circular" else 8
    for i in range(plume_count):
        u = _map_active_u(profile, (i + 0.3) / float(plume_count), hilt_clear=hilt_clear)
        side = -1.0 if i % 2 == 0 else 1.0
        bx, by = _envelope_point(profile, u, length, side=side * 0.72, radial_mul=0.92, view=view)
        curl = side * length * (0.11 + 0.05 * math.sin(phase * math.tau + i * 1.4)) * vx
        rise = length * (0.15 + 0.08 * _hash01(i * 3 + boil, 173)) * _clamp(intensity, 0.55, 1.24) * vy
        tx, ty = bx + curl * 0.85, by - rise
        w_base = length * (0.032 + 0.012 * (i % 3)) * _clamp(intensity, 0.55, 1.22)
        sway = math.sin(phase * math.tau + i * 1.5 + boil * 0.4) * w_base * 1.10
        d_ash = _s_curve_flame_path(bx, by, tx, ty, w_base, sway)
        behind.append(
            f'<path d="{d_ash}" fill="{ASH_WARM_SLATE if i % 2 == 0 else ASH_SMOKE_MID}" '
            f'fill-opacity="{_clamp(0.76 * intensity, 0.28, 0.86):.2f}" '
            f'stroke="{ASH_DEEP_UMBER}" stroke-width="{max(0.75, 1.05 * lsc):.1f}" stroke-linejoin="round"/>'
        )
        d_ash_hi = _s_curve_flame_path(bx, by, bx + (tx - bx) * 0.56, by + (ty - by) * 0.56, w_base * 0.36, sway * 0.55)
        behind.append(
            f'<path d="{d_ash_hi}" fill="{ASH_PARCHMENT}" fill-opacity="{_clamp(0.78 * intensity, 0.28, 0.88):.2f}"/>'
        )

    # 3. Smoldering Rudra coal-ember sparks & sacred bhasma flakes rising off the blade
    ember_count = max(12, int(round(18 * intensity)))
    for i in range(ember_count):
        frac = (i / float(ember_count) + phase * 0.44) % 1.0
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 5 + boil, 181) * 2.0 - 1.0) * 1.18
        ex, ey = _envelope_point(profile, u, length, side=side, radial_mul=1.06, view=view)
        ey -= phase * length * 0.065 * (0.4 + _hash01(i, 191)) * vy
        er = max(1.1, 1.9 * lsc * (0.65 + 0.65 * _hash01(i + 4, 193)))
        if i % 3 == 0:
            # Smoldering Rudra coal ember
            front.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{RUDRA_COAL_EMBER}" '
                f'stroke="{ASH_DEEP_UMBER}" stroke-width="{max(0.5, er * 0.30):.1f}" '
                f'opacity="{_clamp(0.92 * intensity, 0.36, 0.98):.2f}"/>'
            )
            front.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er * 0.45:.1f}" fill="{BLAZING_GOLD}" '
                f'opacity="{_clamp(0.90 * intensity, 0.35, 0.96):.2f}"/>'
            )
        else:
            # Irregular hand-drawn sacred bhasma ash flake
            rot = (i * 37 + boil * 13) % 360
            d_flk = f"M {-er * 1.5:.1f},0 L 0,{-er * 0.7:.1f} L {er * 1.4:.1f},0.2 L 0,{er * 0.75:.1f} Z"
            front.append(
                f'<path d="{d_flk}" transform="translate({ex:.1f},{ey:.1f}) rotate({rot:.1f})" '
                f'fill="{ASH_PARCHMENT if i % 2 == 1 else ASH_SMOKE_MID}" '
                f'stroke="{ASH_DEEP_UMBER}" stroke-width="{max(0.45, er * 0.22):.1f}" '
                f'opacity="{_clamp(0.84 * intensity, 0.32, 0.92):.2f}"/>'
            )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, ASH_SMOKE_MID, RUDRA_COAL_EMBER, ASH_DEEP_UMBER, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "rudra_ash", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=197, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


def _render_shakti_crimson(
    profile: Dict[str, Any],
    length: float,
    t: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[List[str], List[str], List[str]]:
    """Shakti Crimson (v87 NEW): Fierce blade-locked kumkum-crimson & molten-gold sheath."""
    pal = ELEMENT_PALETTES["shakti_crimson"]
    boil = _boil_step(t)
    phase = float(t) % 1.0
    lsc = _len_scale(length)
    vx, vy = _view_scale_xy(view)

    glow_grad, glow_shape = _hollow_blade_glow(
        profile, length, intensity, uid, "shakti_crimson_glow",
        SHAKTI_ROSE_EMBER, SHAKTI_VERMILION, SHAKTI_KUMKUM, view=view, hilt_clear=hilt_clear,
    )
    defs = [
        glow_grad,
        f'<linearGradient id="{uid}_shakti_flame" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{SHAKTI_PLUM_INK}" stop-opacity="0.90"/>'
        f'<stop offset="26%" stop-color="{SHAKTI_KUMKUM}" stop-opacity="0.95"/>'
        f'<stop offset="62%" stop-color="{SHAKTI_VERMILION}" stop-opacity="0.95"/>'
        f'<stop offset="88%" stop-color="{SHAKTI_ROSE_EMBER}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{SHAKTI_MARIGOLD}" stop-opacity="0.98"/>'
        f"</linearGradient>",
    ]
    behind: List[str] = [glow_shape]
    front: List[str] = []

    # 1. Razor-tapered kumkum-crimson calligraphic ribbons hugging the blade edge (hilt-clear!)
    for r_i in range(2):
        base_phase = phase * math.tau + r_i * math.pi
        runs = _sample_helical_runs(
            profile, length, base_phase, turns=1.10, side_amp=0.86 + 0.14 * r_i,
            radial_mul=0.93, boil=boil, r_i=r_i, view=view, hilt_clear=hilt_clear, steps=20,
        )
        max_hw = max(2.1, length * (0.024 - 0.003 * r_i) * _clamp(intensity, 0.58, 1.24))
        for is_front_run, run_pts in runs:
            if len(run_pts) < 3:
                continue
            target = front if is_front_run else behind
            op_m = 0.84 if is_front_run else 0.76
            d_rim = _brush_ribbon_poly(run_pts, max_hw * 1.14, 0.28, pressure_bias=0.38, boil=boil, seed=211 + r_i)
            d_mid = _brush_ribbon_poly(run_pts, max_hw * 0.68, 0.20, pressure_bias=0.36, boil=boil, seed=221 + r_i)
            d_core = _brush_ribbon_poly(run_pts, max_hw * 0.26, 0.14, pressure_bias=0.35, boil=boil, seed=231 + r_i)
            target.append(
                f'<path d="{d_rim}" fill="{SHAKTI_KUMKUM}" fill-opacity="{_clamp(0.88 * op_m * intensity, 0.32, 0.94):.2f}" '
                f'stroke="{SHAKTI_PLUM_INK}" stroke-width="{max(0.8, 1.15 * lsc):.1f}" stroke-linejoin="round"/>'
            )
            target.append(
                f'<path d="{d_mid}" fill="{SHAKTI_VERMILION if r_i == 0 else SHAKTI_ROSE_EMBER}" '
                f'fill-opacity="{_clamp(0.90 * op_m * intensity, 0.34, 0.95):.2f}"/>'
            )
            target.append(
                f'<path d="{d_core}" fill="{SHAKTI_MARIGOLD}" '
                f'fill-opacity="{_clamp(0.90 * op_m * intensity, 0.32, 0.96):.2f}"/>'
            )

    # 2. Fierce kumkum-sindoor calligraphic edge flares strictly along the blade/prongs
    flare_count = 7 if profile["envelope"] != "circular" else 9
    for i in range(flare_count):
        u = _map_active_u(profile, (i + 0.28) / float(flare_count), hilt_clear=hilt_clear)
        side = -1.0 if i % 2 == 0 else 1.0
        bx, by = _envelope_point(profile, u, length, side=side * 0.70, radial_mul=0.90, view=view)
        curl = side * length * (0.12 + 0.05 * math.sin(phase * math.tau + i * 1.5)) * vx
        rise = length * (0.16 + 0.09 * _hash01(i * 3 + boil, 241)) * _clamp(intensity, 0.55, 1.24) * vy
        tx, ty = bx + curl * 0.78, by - rise
        w_base = length * (0.034 + 0.013 * (i % 3)) * _clamp(intensity, 0.55, 1.22)
        sway = math.sin(phase * math.tau + i * 1.6 + boil * 0.5) * w_base * 1.15
        d_fl = _s_curve_flame_path(bx, by, tx, ty, w_base, sway)
        behind.append(
            f'<path d="{d_fl}" fill="url(#{uid}_shakti_flame)" fill-opacity="{_clamp(0.86 * intensity, 0.34, 0.94):.2f}" '
            f'stroke="{SHAKTI_PLUM_INK}" stroke-width="{max(0.8, 1.15 * lsc):.1f}" stroke-linejoin="round"/>'
        )
        d_fl_core = _s_curve_flame_path(bx, by, bx + (tx - bx) * 0.54, by + (ty - by) * 0.54, w_base * 0.32, sway * 0.52)
        behind.append(
            f'<path d="{d_fl_core}" fill="{SHAKTI_MARIGOLD}" fill-opacity="{_clamp(0.90 * intensity, 0.36, 0.96):.2f}"/>'
        )

    # 3. Fierce molten-gold & kumkum spark diamonds strictly around active blade zone
    spark_count = max(10, int(round(16 * intensity)))
    for i in range(spark_count):
        frac = (i / float(spark_count) + phase * 0.50) % 1.0
        u = _map_active_u(profile, 1.0 - frac, hilt_clear=hilt_clear)
        side = (_hash01(i * 5 + boil, 251) * 2.0 - 1.0) * 1.16
        sx, sy = _envelope_point(profile, u, length, side=side, radial_mul=1.05, view=view)
        sy -= phase * length * 0.06 * (0.4 + _hash01(i, 257)) * vy
        sr = max(1.2, 2.0 * lsc * (0.65 + 0.65 * _hash01(i + 3, 263)))
        col = SHAKTI_MARIGOLD if i % 3 == 0 else (PARCHMENT_IVORY if i % 3 == 1 else SHAKTI_VERMILION)
        d_dia = f"M 0,{-sr * 1.8:.1f} L {sr * 0.9:.1f},0 L 0,{sr * 1.8:.1f} L {-sr * 0.9:.1f},0 Z"
        front.append(
            f'<path d="{d_dia}" transform="translate({sx:.1f},{sy:.1f}) rotate({(i * 29) % 45 - 22:.1f})" '
            f'fill="{col}" stroke="{SHAKTI_PLUM_INK}" stroke-width="{max(0.5, sr * 0.25):.1f}" '
            f'opacity="{_clamp(0.92 * intensity, 0.36, 0.98):.2f}"/>'
        )

    ab_a, af_a = _aerial_foreshortened_halo(profile, length, t, intensity, SHAKTI_VERMILION, SHAKTI_MARIGOLD, SHAKTI_PLUM_INK, view, hilt_clear)
    behind.extend(ab_a)
    front.extend(af_a)

    cb_behind, cb_front = _calligraphic_spine_curls(profile, length, t, intensity, "shakti_crimson", view=view, hilt_clear=hilt_clear)
    behind.extend(cb_behind)
    front.extend(cb_front)

    if grainy:
        front.extend(
            _crayon_grain_speckles(
                profile, length, t, intensity, pal["grain_light"], pal["grain_dark"], pal["ink"],
                seed=269, view=view, hilt_clear=hilt_clear,
            )
        )
    return defs, behind, front


_ELEMENT_RENDERERS = {
    "agni_fire": _render_agni_fire,
    "vajra_thunder": _render_vajra_thunder,
    "surya_radiance": _render_surya_radiance,
    "varuna_water": _render_varuna_water,
    "vayu_lotus_wind": _render_vayu_lotus_wind,
    "asura_maya_smoke": _render_asura_maya_smoke,
    "rudra_ash": _render_rudra_ash,
    "shakti_crimson": _render_shakti_crimson,
}


# ---------------------------------------------------------------------------
# Public API Functions
# ---------------------------------------------------------------------------
def _build_aura_layers(
    *,
    t: float,
    element: str,
    weapon_shape: str,
    length: float,
    intensity: float,
    grainy: bool,
    uid: str,
    view: str = "front",
    hilt_clear: bool = True,
) -> Tuple[str, str, str, List[str], List[str], List[str]]:
    el_key = _normalize_element(element)
    sh_key = _normalize_shape(weapon_shape)
    view_key = _normalize_view(view)
    profile = WEAPON_AURA_PROFILES[sh_key]
    safe_t = _safe_finite(t, 0.5)
    safe_len = max(32.0, _safe_finite(length, 180.0))
    safe_int = _clamp(_safe_finite(intensity, 1.0), 0.15, 2.2)
    safe_uid = _sanitize_uid(uid)

    renderer = _ELEMENT_RENDERERS[el_key]
    defs, behind, front = renderer(
        profile, safe_len, safe_t, safe_int, bool(grainy), safe_uid,
        view=view_key, hilt_clear=bool(hilt_clear),
    )
    return el_key, sh_key, view_key, defs, behind, front


def weapon_elemental_aura(
    cx: float = 0.0,
    cy: float = 0.0,
    t: float = 0.5,
    element: str = "agni_fire",
    weapon_shape: str = "sword",
    angle_deg: float = 0.0,
    length: float = 180.0,
    intensity: float = 1.0,
    grainy: bool = True,
    uid: str = "wea",
    view: str = "front",
    hilt_clear: bool = True,
) -> str:
    """Render a standalone hilt-clear, blade-locked warm-crayon weapon elemental aura `<g>`.

    Supports ``view`` in ``("front", "3/4", "side", "high_angle_40", "birdseye_60")`` with
    native coordinate foreshortening (zero stroke-width distortion) and hollow-core restraint.
    """
    uid = _w4_uid(uid, "wea")
    safe_cx = _safe_finite(cx, 0.0)
    safe_cy = _safe_finite(cy, 0.0)
    safe_t = _safe_finite(t, 0.5)
    safe_angle = _safe_finite(angle_deg, 0.0)
    safe_len = max(32.0, _safe_finite(length, 180.0))
    safe_int = _clamp(_safe_finite(intensity, 1.0), 0.15, 2.2)
    el_key, sh_key, view_key, defs, behind, front = _build_aura_layers(
        t=safe_t,
        element=element,
        weapon_shape=weapon_shape,
        length=safe_len,
        intensity=safe_int,
        grainy=grainy,
        uid=uid,
        view=view,
        hilt_clear=hilt_clear,
    )
    parts: List[str] = [
        f'<g class="weapon-elemental-aura" data-element="{html.escape(el_key)}" '
        f'data-weapon-shape="{html.escape(sh_key)}" data-view="{html.escape(view_key)}" '
        f'data-hilt-clear="{"true" if hilt_clear else "false"}" '
        f'transform="translate({safe_cx:.2f},{safe_cy:.2f}) rotate({safe_angle:.2f})">'
    ]
    if defs:
        parts.append("  <defs>")
        for d in defs:
            parts.append(f"    {d}")
        parts.append("  </defs>")
    parts.append('  <g class="weapon-aura-behind">')
    parts.extend(f"    {item}" for item in behind)
    parts.append("  </g>")
    parts.append('  <g class="weapon-aura-front">')
    parts.extend(f"    {item}" for item in front)
    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


def wrap_weapon_with_aura(
    weapon_svg: str,
    element: str = "agni_fire",
    weapon_shape: str = "sword",
    cx: float = 0.0,
    cy: float = 0.0,
    angle_deg: float = 0.0,
    length: float = 180.0,
    t: float = 0.5,
    intensity: float = 1.0,
    grainy: bool = True,
    uid: str = "wea",
    view: str = "front",
    hilt_clear: bool = True,
) -> str:
    """Wrap ``weapon_svg`` in a hilt-clear, hollow-core behind-sheath + weapon + front-wisps Z-sandwich.

    Keeps the hilt, palm grip, and v80 wrist armour filigree 100% unobstructed when ``hilt_clear=True``
    across ``front``, ``3/4``, ``side``, ``high_angle_40``, and ``birdseye_60`` views.
    """
    weapon_svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", str(weapon_svg or ""))
    uid = _w4_uid(uid, "wea")
    safe_cx = _safe_finite(cx, 0.0)
    safe_cy = _safe_finite(cy, 0.0)
    safe_t = _safe_finite(t, 0.5)
    safe_angle = _safe_finite(angle_deg, 0.0)
    safe_len = max(32.0, _safe_finite(length, 180.0))
    safe_int = _clamp(_safe_finite(intensity, 1.0), 0.15, 2.2)
    el_key, sh_key, view_key, defs, behind, front = _build_aura_layers(
        t=safe_t,
        element=element,
        weapon_shape=weapon_shape,
        length=safe_len,
        intensity=safe_int,
        grainy=grainy,
        uid=uid,
        view=view,
        hilt_clear=hilt_clear,
    )
    tx = f"translate({safe_cx:.2f},{safe_cy:.2f}) rotate({safe_angle:.2f})"
    parts: List[str] = [
        f'<g class="weapon-aura-wrapped" data-element="{html.escape(el_key)}" '
        f'data-weapon-shape="{html.escape(sh_key)}" data-view="{html.escape(view_key)}" '
        f'data-hilt-clear="{"true" if hilt_clear else "false"}">'
    ]
    if defs:
        parts.append("  <defs>")
        for d in defs:
            parts.append(f"    {d}")
        parts.append("  </defs>")
    parts.append(f'  <g class="weapon-aura-behind" transform="{tx}">')
    parts.extend(f"    {item}" for item in behind)
    parts.append("  </g>")
    parts.append('  <g class="weapon-aura-subject">')
    parts.append(f"    {weapon_svg}")
    parts.append("  </g>")
    parts.append(f'  <g class="weapon-aura-front" transform="{tx}">')
    parts.extend(f"    {item}" for item in front)
    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Iconic 2.5D Hand-Drawn Crayon Weapons for the 5-Panel Catalog Sheet
# ---------------------------------------------------------------------------
def _draw_showcase_trishula(cx: float, cy: float, length: float, uid: str) -> str:
    s = length / 240.0
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">'
        f'  <defs>'
        f'    <linearGradient id="{uid}_tri_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{DEEP_GOLD}"/>'
        f'      <stop offset="45%" stop-color="{BRIGHT_GOLD}"/>'
        f'      <stop offset="100%" stop-color="{FOLK_OCHRE}"/>'
        f'    </linearGradient>'
        f'  </defs>'
        # Main vertical shaft
        f'  <rect x="-5.5" y="-58" width="11" height="176" rx="4" fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="3"/>'
        # Ornamental bands & damaru tie
        f'  <rect x="-10" y="-42" width="20" height="10" rx="3" fill="{VERMILION_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.4"/>'
        f'  <polygon points="-24,-22 24,-34 24,-10 -24,-22" fill="{SAFFRON_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.5" stroke-linejoin="round"/>'
        f'  <polygon points="24,-22 -24,-34 -24,-10 24,-22" fill="{PARCHMENT_CORE}" fill-opacity="0.55" stroke="{INK_INDIGO}" stroke-width="2.2" stroke-linejoin="round"/>'
        # Crescent collar supporting prongs
        f'  <path d="M -52,-56 Q -54,-30 0,-36 Q 54,-30 52,-56 Q 36,-44 0,-46 Q -36,-44 -52,-56 Z" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        # Left curved prong
        f'  <path d="M -46,-50 Q -62,-82 -44,-110 Q -34,-88 -30,-52 Z" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        # Right curved prong
        f'  <path d="M 46,-50 Q 62,-82 44,-110 Q 34,-88 30,-52 Z" '
        f'        fill="url(#{uid}_tri_gold)" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        # Center spear prong
        f'  <path d="M -12,-46 Q -14,-88 0,-124 Q 14,-88 12,-46 Z" '
        f'        fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        f'  <line x1="0" y1="-50" x2="0" y2="-112" stroke="{DEEP_GOLD}" stroke-width="2"/>'
        # Pommel finial
        f'  <polygon points="-7,114 7,114 0,130" fill="{TURMERIC_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f"</g>"
    )


def _draw_showcase_vajra(cx: float, cy: float, length: float, uid: str) -> str:
    s = length / 240.0
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">'
        f'  <defs>'
        f'    <linearGradient id="{uid}_vaj_metal" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{BRONZE_WARM}"/>'
        f'      <stop offset="50%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="100%" stop-color="{TURMERIC_GOLD}"/>'
        f'    </linearGradient>'
        f'  </defs>'
        # Central lotus grip
        f'  <rect x="-12" y="-34" width="24" height="68" rx="9" fill="url(#{uid}_vaj_metal)" stroke="{INK_INDIGO}" stroke-width="3"/>'
        f'  <ellipse cx="0" cy="0" rx="18" ry="12" fill="{AMBER_SPARK}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        f'  <circle cx="0" cy="0" r="6" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2"/>'
        # Top prong crown (3 curved ribs)
        f'  <path d="M -14,-34 Q -46,-68 -24,-108 Q -12,-82 -6,-36 Z" fill="url(#{uid}_vaj_metal)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <path d="M 14,-34 Q 46,-68 24,-108 Q 12,-82 6,-36 Z" fill="url(#{uid}_vaj_metal)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <path d="M -8,-34 Q -10,-80 0,-118 Q 10,-80 8,-34 Z" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        # Bottom symmetric prong crown
        f'  <path d="M -14,34 Q -46,68 -24,108 Q -12,82 -6,36 Z" fill="url(#{uid}_vaj_metal)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <path d="M 14,34 Q 46,68 24,108 Q 12,82 6,36 Z" fill="url(#{uid}_vaj_metal)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <path d="M -8,34 Q -10,80 0,118 Q 10,80 8,34 Z" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        f"</g>"
    )


def _draw_showcase_chakra(cx: float, cy: float, length: float, uid: str) -> str:
    r = length * 0.43
    teeth: List[str] = []
    n_teeth = 16
    for i in range(n_teeth):
        a0 = (i / float(n_teeth)) * math.tau
        a_mid = ((i + 0.58) / float(n_teeth)) * math.tau
        a1 = ((i + 1.0) / float(n_teeth)) * math.tau
        x0, y0 = math.cos(a0) * r * 0.84, math.sin(a0) * r * 0.84
        xm, ym = math.cos(a_mid) * r * 1.12, math.sin(a_mid) * r * 1.12
        x1, y1 = math.cos(a1) * r * 0.84, math.sin(a1) * r * 0.84
        teeth.append(f"L {x0:.1f},{y0:.1f} L {xm:.1f},{ym:.1f} L {x1:.1f},{y1:.1f}")
    tooth_path = "M " + teeth[0][2:] + " " + " ".join(teeth[1:]) + " Z"

    spokes: List[str] = []
    for k in range(8):
        ang = (k / 8.0) * math.tau
        spokes.append(
            f'<line x1="{math.cos(ang) * r * 0.24:.1f}" y1="{math.sin(ang) * r * 0.24:.1f}" '
            f'x2="{math.cos(ang) * r * 0.72:.1f}" y2="{math.sin(ang) * r * 0.72:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="3.2" stroke-linecap="round"/>'
        )
        spokes.append(
            f'<line x1="{math.cos(ang) * r * 0.24:.1f}" y1="{math.sin(ang) * r * 0.24:.1f}" '
            f'x2="{math.cos(ang) * r * 0.72:.1f}" y2="{math.sin(ang) * r * 0.72:.1f}" '
            f'stroke="{BRIGHT_GOLD}" stroke-width="1.6" stroke-linecap="round"/>'
        )

    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        f'  <defs>'
        f'    <radialGradient id="{uid}_chk_gold" cx="42%" cy="38%" r="60%">'
        f'      <stop offset="0%" stop-color="{GOLD_GLINT}"/>'
        f'      <stop offset="55%" stop-color="{TURMERIC_GOLD}"/>'
        f'      <stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f'    </radialGradient>'
        f'  </defs>'
        f'  <path d="{tooth_path}" fill="url(#{uid}_chk_gold)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'  <circle cx="0" cy="0" r="{r * 0.78:.1f}" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        f'  <circle cx="0" cy="0" r="{r * 0.64:.1f}" fill="{PARCHMENT_CORE}" fill-opacity="0.42" stroke="{DEEP_GOLD}" stroke-width="2"/>'
        + "".join(spokes)
        + f'  <circle cx="0" cy="0" r="{r * 0.26:.1f}" fill="{SAFFRON_FLAME}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        + f'  <circle cx="0" cy="0" r="{r * 0.12:.1f}" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2"/>'
        + "</g>"
    )


def _draw_showcase_bow(cx: float, cy: float, length: float, uid: str) -> str:
    s = length / 240.0
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">'
        f'  <defs>'
        f'    <linearGradient id="{uid}_bow_wood" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'      <stop offset="0%" stop-color="{TURMERIC_GOLD}"/>'
        f'      <stop offset="50%" stop-color="{WOOD_BARK}"/>'
        f'      <stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f'    </linearGradient>'
        f'  </defs>'
        # Taut bowstring
        f'  <line x1="34" y1="-112" x2="34" y2="112" stroke="{PARCHMENT_IVORY}" stroke-width="2.6"/>'
        f'  <line x1="34" y1="-112" x2="34" y2="112" stroke="{INK_INDIGO}" stroke-width="1.2" stroke-dasharray="6 4"/>'
        # Double-recurved Kodanda bow stave
        f'  <path d="M 34,-114 Q -46,-88 -42,-34 Q -62,0 -42,34 Q -46,88 34,114 '
        f'           Q -28,78 -26,30 Q -44,0 -26,-30 Q -28,-78 34,-114 Z" '
        f'        fill="url(#{uid}_bow_wood)" stroke="{INK_INDIGO}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Gold grip wrap & ornamental collars
        f'  <rect x="-54" y="-16" width="16" height="32" rx="4" fill="{TURMERIC_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        f'  <circle cx="34" cy="-112" r="5.5" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="2"/>'
        f'  <circle cx="34" cy="112" r="5.5" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="2"/>'
        # Nocked ceremonial arrow
        f'  <line x1="48" y1="0" x2="-68" y2="0" stroke="{BRONZE_WARM}" stroke-width="4.2" stroke-linecap="round"/>'
        f'  <line x1="48" y1="0" x2="-68" y2="0" stroke="{INK_INDIGO}" stroke-width="1.4"/>'
        f'  <polygon points="-86,0 -62,-9 -68,0 -62,9" fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'  <polygon points="48,0 32,-8 38,0 32,8" fill="{ROSE_LOTUS}" stroke="{INK_INDIGO}" stroke-width="1.8"/>'
        f"</g>"
    )


def _draw_showcase_sword(cx: float, cy: float, length: float, uid: str) -> str:
    s = length / 240.0
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">'
        f'  <defs>'
        f'    <linearGradient id="{uid}_swd_blade" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'      <stop offset="0%" stop-color="{IRON_DUSK}"/>'
        f'      <stop offset="48%" stop-color="{STEEL_SILVER}"/>'
        f'      <stop offset="100%" stop-color="{STEEL_SLATE}"/>'
        f'    </linearGradient>'
        f'  </defs>'
        # Broad curved Khadga blade
        f'  <path d="M -12,48 L -16,-78 Q -12,-112 4,-126 Q 22,-104 18,-62 L 12,48 Z" '
        f'        fill="url(#{uid}_swd_blade)" stroke="{INK_INDIGO}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Central fuller groove
        f'  <line x1="0" y1="40" x2="1" y2="-96" stroke="{INK_INDIGO}" stroke-width="2.2" opacity="0.65"/>'
        # Ornate crossguard
        f'  <path d="M -38,44 Q 0,58 38,44 L 32,58 Q 0,68 -32,58 Z" '
        f'        fill="{TURMERIC_GOLD}" stroke="{INK_INDIGO}" stroke-width="3" stroke-linejoin="round"/>'
        # Wrapped crimson hilt & pommel
        f'  <rect x="-8" y="58" width="16" height="44" rx="4" fill="{DEEP_WINE}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        f'  <line x1="-7" y1="68" x2="7" y2="74" stroke="{TURMERIC_GOLD}" stroke-width="2.2"/>'
        f'  <line x1="-7" y1="80" x2="7" y2="86" stroke="{TURMERIC_GOLD}" stroke-width="2.2"/>'
        f'  <circle cx="0" cy="110" r="11" fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        f'  <circle cx="0" cy="110" r="4.5" fill="{CRIMSON_EMBER}"/>'
        f"</g>"
    )


def render_weapon_aura_catalog_sheet(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 5-panel warm-parchment showcase of all 5 weapon-attached elemental auras.

    Showcases 5 iconic 2.5D hand-drawn crayon weapons, each wrapped in its animated grainy aura:
      1. Trishula + Agni Fire
      2. Vajra + Vajra Thunder
      3. Sudarshana Chakra + Surya Radiance
      4. Kodanda Bow + Vayu Lotus-Wind
      5. Khadga Sword + Asura Maya Smoke
    """
    wi = int(w)
    hi = int(h)
    margin_x = max(28, int(wi * 0.022))
    header_h = max(92, int(hi * 0.115))
    footer_m = max(26, int(hi * 0.028))
    gap_x = max(18, int(wi * 0.013))

    cols = 5
    card_w = (wi - 2 * margin_x - gap_x * (cols - 1)) / float(cols)
    card_h = hi - header_h - footer_m
    label_h = max(84.0, card_h * 0.145)
    stage_h = card_h - label_h - 20.0
    weapon_len = min(card_w * 0.72, stage_h * 0.62)

    panels = (
        ("01", "TRISHULA", "AGNI FIRE", "agni_fire", "trishula", -10.0, _draw_showcase_trishula, PARCHMENT_AGED),
        ("02", "VAJRA", "VAJRA THUNDER", "vajra_thunder", "vajra", 12.0, _draw_showcase_vajra, PARCHMENT_AGED),
        ("03", "SUDARSHANA CHAKRA", "SURYA RADIANCE", "surya_radiance", "chakra", 0.0, _draw_showcase_chakra, PARCHMENT_AGED),
        ("04", "KODANDA BOW", "VAYU LOTUS-WIND", "vayu_lotus_wind", "bow", -6.0, _draw_showcase_bow, PARCHMENT_AGED),
        ("05", "KHADGA SWORD", "ASURA MAYA SMOKE", "asura_maya_smoke", "sword", 14.0, _draw_showcase_sword, PARCHMENT_CREAM),
    )

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wi} {hi}" width="{wi}" height="{hi}">',
        f'  <rect x="0" y="0" width="{wi}" height="{hi}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="12" y="12" width="{wi - 24}" height="{hi - 24}" rx="14" fill="none" stroke="{INK_INDIGO}" stroke-width="3.2"/>',
        f'  <rect x="19" y="19" width="{wi - 38}" height="{hi - 38}" rx="9" fill="none" stroke="{FOLK_OCHRE}" stroke-width="1.5"/>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.48)}" font-family="Georgia, serif" '
        f'font-size="{max(26, int(hi * 0.032))}" font-weight="700" fill="{INK_INDIGO}">'
        f"WEAPON-ATTACHED ELEMENTAL AURA STUDIO — 5 CRAYON ELEMENTS</text>",
        f'  <text x="{margin_x}" y="{int(header_h * 0.78)}" font-family="sans-serif" '
        f'font-size="{max(14, int(hi * 0.015))}" fill="{INK_EARTH}">'
        f"Kit v{KIT_VERSION} • 2.5D Shin-chan Warm-Crayon Grainy Auras • Shape-Aware Z-Sandwich Compositing</text>",
        f'  <line x1="{margin_x}" y1="{header_h - 10}" x2="{wi - margin_x}" y2="{header_h - 10}" '
        f'stroke="{FOLK_OCHRE}" stroke-width="2.2"/>',
    ]

    for idx, (num, w_title, el_title, el_key, sh_key, ang_deg, draw_fn, stage_bg) in enumerate(panels):
        cx_card = margin_x + idx * (card_w + gap_x)
        cy_card = header_h
        stage_x = cx_card + 10.0
        stage_y = cy_card + 10.0
        stage_w = card_w - 20.0
        mid_x = stage_x + stage_w * 0.5
        mid_y = stage_y + stage_h * 0.52
        clip_id = f"wea_cat_clip_{idx}"
        uid_panel = f"wea_cat_{idx}"

        eff_len = weapon_len * 0.80 if sh_key == "chakra" else weapon_len
        weapon_raw = f'<g transform="rotate({ang_deg:.1f} {mid_x:.1f} {mid_y:.1f})">{draw_fn(mid_x, mid_y, eff_len, uid_panel)}</g>'
        wrapped_svg = wrap_weapon_with_aura(
            weapon_raw,
            element=el_key,
            weapon_shape=sh_key,
            cx=mid_x,
            cy=mid_y,
            angle_deg=ang_deg,
            length=eff_len,
            t=0.45 + idx * 0.08,
            intensity=1.08,
            grainy=True,
            uid=uid_panel,
        )

        pal = ELEMENT_PALETTES[el_key]
        parts.append(f'  <g class="weapon-aura-panel" data-element="{html.escape(el_key)}" data-weapon-shape="{html.escape(sh_key)}">')
        parts.append(f'    <defs><clipPath id="{clip_id}"><rect x="{stage_x:.1f}" y="{stage_y:.1f}" width="{stage_w:.1f}" height="{stage_h:.1f}" rx="8"/></clipPath></defs>')
        # Card frame
        parts.append(
            f'    <rect x="{cx_card:.1f}" y="{cy_card:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="12" '
            f'fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.8"/>'
        )
        # Inner stage ground
        parts.append(
            f'    <rect x="{stage_x:.1f}" y="{stage_y:.1f}" width="{stage_w:.1f}" height="{stage_h:.1f}" rx="8" '
            f'fill="{stage_bg}" stroke="{FOLK_OCHRE}" stroke-width="1.4"/>'
        )
        # Subtle warm storybook corner ornament in stage
        parts.append(
            f'    <circle cx="{mid_x:.1f}" cy="{mid_y:.1f}" r="{min(stage_w, stage_h) * 0.36:.1f}" '
            f'fill="none" stroke="{SANDSTONE_WARM}" stroke-width="1.4" stroke-dasharray="8 6" opacity="0.55"/>'
        )
        # Wrapped weapon + aura clipped cleanly inside stage
        parts.append(f'    <g clip-path="url(#{clip_id})">')
        parts.append(wrapped_svg)
        parts.append("    </g>")
        # Footer strip
        strip_y = cy_card + card_h - label_h
        parts.append(
            f'    <rect x="{cx_card + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" '
            f'rx="8" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{cx_card + 2:.1f}" y1="{strip_y:.1f}" x2="{cx_card + card_w - 2:.1f}" y2="{strip_y:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.4" opacity="0.45"/>'
        )
        # Number badge
        badge_bg = AMBER_SPARK if el_key == "vajra_thunder" else (ROSE_LOTUS if el_key == "vayu_lotus_wind" else pal["accent"])
        parts.append(
            f'    <rect x="{cx_card + 12:.1f}" y="{strip_y + 14:.1f}" width="38" height="28" rx="6" '
            f'fill="{badge_bg}" stroke="{INK_INDIGO}" stroke-width="1.5"/>'
        )
        parts.append(
            f'    <text x="{cx_card + 31:.1f}" y="{strip_y + 33:.1f}" text-anchor="middle" '
            f'font-family="monospace" font-size="14" font-weight="700" fill="{PARCHMENT_IVORY}">{num}</text>'
        )
        # Weapon + element titles
        parts.append(
            f'    <text x="{cx_card + 60:.1f}" y="{strip_y + 30:.1f}" font-family="Georgia, serif" '
            f'font-size="16" font-weight="700" fill="{INK_INDIGO}">{html.escape(w_title)}</text>'
        )
        parts.append(
            f'    <text x="{cx_card + 60:.1f}" y="{strip_y + 52:.1f}" font-family="sans-serif" '
            f'font-size="13" font-weight="700" fill="{INK_EARTH}">{html.escape(el_title)}</text>'
        )
        parts.append(
            f'    <text x="{cx_card + 14:.1f}" y="{strip_y + label_h - 14:.1f}" font-family="monospace" '
            f'font-size="11.5" fill="{SHADOW_PLUM}">shape={html.escape(sh_key)} • grainy=True</text>'
        )
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)


USAGE_NOTES = {
    "weapon_elemental_aura": {
        "when_to_use": (
            "Attach restrained, hilt-clear, blade-locked warm Shin-chan crayon elemental sheaths "
            "to held weapons during Astra invocations, Virabhadra/Daksha Yagna duels, and aerial "
            "combat shots. Supports agni_fire, vajra_thunder, rudra_ash (sacred bhasma + coal embers), "
            "divine_gold/surya_radiance, shakti_crimson (kumkum-vermilion + molten gold), "
            "varuna_wave/varuna_water (warm-jade Hokusai crests, zero cold cyan), vayu_lotus_wind, "
            "and asura_maya_smoke with hollow-core glow restraint (core opacity <= 0.12) so hands, "
            "hilt grips, and v80 armour filigree stay 100% unobstructed across front, 3/4, side, "
            "high_angle_40, and birdseye_60 views."
        ),
        "avoid_when": "Avoid attaching bright elemental sheaths to uncharged ceremonial props during calm court dialogue.",
        "narration_beats": [
            "astra_charge",
            "elemental_clash",
            "virabhadra_wrath_ignite",
            "weapon_blessing",
            "divine_strike_release",
            "aerial_40_60_duel",
        ],
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "fire_whoosh_ignite",
            "vajra_lightning_crack",
            "petal_wind_chime",
            "astra_charge_hum",
            "blade_slash_whoosh",
        ],
        "v87_upgrades": [
            "Hilt-clear blade-locked sheaths (hilt_clear=True default) keeping palm grips & v80 wrist bracers 100% unobstructed",
            "Hollow-core behind-blade glow restraint (core stop-opacity <= 0.12, zero muddy blobs)",
            "New first-class rudra_ash & shakti_crimson sheaths plus varuna_wave & divine_gold aliases",
            "Native 40° (high_angle_40) and 60° (birdseye_60) foreshortened coordinate projection & aerial orbital arcs",
        ],
    }
}
