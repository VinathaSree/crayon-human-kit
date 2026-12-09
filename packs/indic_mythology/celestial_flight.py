"""
celestial_flight.py — Natural Celestial Flying System for Kit v26.0.0
=====================================================================

Enables Indian mythological celestial beings (Hanuman, Vishnu, Shiva, Durga,
Indra, Ravana, Devas, Apsaras, and all registered kit canons) to fly naturally,
organically, and expressively across warm-crayon skies with full 3-View Parity
(`front`, `3/4`, and `side`) and cinema-grade secondary motion:

- Smooth organic **figure-8 hover micro-drift** & asymmetric 3-harmonic
  **breathing buoyancy curve** (never robotic linear sine).
- **Multi-harmonic velocity-lagged *uttariya* scarf ribbons** whose trailing
  zari tips whip organically with progressive phase lag.
- Subtle **relaxed trailing leg/ankle sway** (thigh -> shin -> ankle follow-through
  hierarchy) & **natural shoulder/arm balance adjustment** during glides, banks,
  and dives.
- **Multi-layer parallax cloud drift** (high cirrus, far cumulus, mid sunlit
  banks, and foreground wisps), **golden warm-crayon wind slipstream lines**,
  and **altitude-reactive ground shadow softening** with feathered penumbra.

Public API
----------
- `FLIGHT_MODES`:
    `("hover_levitate", "soar_glide", "divine_ascent", "rapid_swoop_dive", "aerial_bank_turn")`
- `FLIGHT_VIEWS`:
    `("front", "3/4", "side")`
- `flight_pose_dict(mode="soar_glide", phase=0.5, direction=1, altitude=120.0, view="side") -> dict`:
    Returns aerodynamic body pitch (`tilt_deg`), organic figure-8 micro-drift
    and breathing buoyancy (`bob_dy`, `bob_dx`, `buoyancy_breath`,
    `micro_drift_dx`, `micro_drift_dy`), phase-lagged bent/tucked knees and
    relaxed trailing ankle sway (`legs["L"/"R"]`, `trailing_ankle_sway`),
    natural shoulder/arm balance adjustments (`arm_swings`, `shoulder_balance`),
    velocity-lagged scarf whip phase (`scarf_phase`, `scarf_whip_lag`) and
    garment sway, plus altitude-reactive ground shadow metrics (`shadow_scale`,
    `shadow_opacity`, `shadow_softness`). Supports `"front"`, `"3/4"` (`"3-4"`,
    `"three_quarter"`), and `"side"` views. Directly compatible with
    `canon_pose_hook` and `Figure`.
- `flight_fx_svg(mode="soar_glide", phase=0.5, cx=640.0, cy=300.0, direction=1,
                 altitude=120.0, scale=1.0, uid=None, ..., view="side") -> str`:
    Renders warm-crayon billowing *uttariya* / divine scarf ribbons with
    4-harmonic velocity-lagged tip whip, soft sunlit cloud wisps, dual-tone
    golden wind-stream slipstream ribbons (profile, diagonal 3/4, or frontal
    radial rush), rising divine motes, and an altitude-softened ground shadow
    on the terrain below.
- `celestial_flight_frame(canon="hanuman", mode="soar_glide", phase=0.5,
                          direction=1, width=1280, height=720,
                          altitude=140.0, ..., view="side") -> str`:
    Renders a complete standalone 1280x720 warm-crayon SVG frame with 3-layer
    parallax cloudscape, distant horizon, altitude-softened ground shadow,
    aerodynamically pitched and organically posed celestial flyer in `"front"`,
    `"3/4"`, or `"side"` view, velocity-lagged scarf ribbons, golden wind
    slipstreams, and foreground cloud depth.
- `render_flight_catalog_sheet(width=1920, height=1080, view="side") -> str`:
    Renders a 5-panel warm-parchment editorial catalog showcasing all 5 natural
    flight modes across iconic beings (`hanuman` soar_glide, `vishnu`
    hover_levitate, `shiva` divine_ascent, `durga` rapid_swoop_dive, `indra`
    aerial_bank_turn) in the requested camera view (`"front"`, `"3/4"`, or
    `"side"`).

Palette Discipline
------------------
100% warm-crayon palette harmony using canonical swatches from `palette_audit`:
warm indigo/plum inks, parchment/ivory highlights, saffron/marigold/gold FX,
and sunlit sky tones with zero harsh digital extremes and zero duplicate IDs.
"""

from __future__ import annotations

import inspect
import itertools
import math
import re
from typing import Any, Dict, List, Optional, Tuple, Union

# ---------------------------------------------------------------------------
# Public Constants
# ---------------------------------------------------------------------------

FLIGHT_MODES: Tuple[str, ...] = (
    "hover_levitate",
    "soar_glide",
    "divine_ascent",
    "rapid_swoop_dive",
    "aerial_bank_turn",
)

FLIGHT_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "birdseye",
)

AERIAL_FRAMINGS: Tuple[str, ...] = (
    "aerial_34",
    "bird_eye_soar",
    "cloud_pierce_dive",
)

BIRDSEYE_REALMS: Tuple[str, ...] = (
    "ocean_lanka",
    "himalayan_clouds",
    "swarga_rings",
    "river_valley",
)

# Deities & celestial beings who canonically wear a flowing silk uttariya / dupatta
UTTARIYA_WEARERS = {
    "vishnu", "rama", "krishna", "indra", "durga", "lakshmi", "saraswati",
    "parvati", "surya", "brahma", "kartikeya", "sita", "chandika", "vaishnavi",
    "brahmani", "kaumari", "indrani", "aindri", "chandra", "vayu", "varuna",
    "agni", "yama", "kubera", "narada", "gandharva", "apsara",
}

# Multi-armed deities who receive aerodynamic multi-arm flight articulation
MULTI_ARM_DEITIES = {
    "durga", "vishnu", "shiva", "kali", "brahma", "ganesha", "ravana",
    "kartikeya", "chandika", "vaishnavi", "brahmani", "kaumari", "indrani", "aindri",
}

# Goddesses / celestial dancers who wear a billowing sari pallu ribbon in flight
SARI_PALLU_WEARERS = {
    "durga", "lakshmi", "saraswati", "parvati", "sita", "chandika",
    "vaishnavi", "brahmani", "kaumari", "indrani", "aindri", "apsara",
}

# Iconic 5-panel catalog lineup
CATALOG_LINEUP: Tuple[Tuple[str, str, str, float, int, float], ...] = (
    ("hanuman", "soar_glide", "Soar Glide — Hanuman", 0.42, 1, 155.0),
    ("vishnu", "hover_levitate", "Hover Levitate — Vishnu", 0.28, 1, 125.0),
    ("shiva", "divine_ascent", "Divine Ascent — Shiva", 0.55, 1, 190.0),
    ("durga", "rapid_swoop_dive", "Rapid Swoop Dive — Durga", 0.48, 1, 110.0),
    ("indra", "aerial_bank_turn", "Aerial Bank Turn — Indra", 0.62, -1, 165.0),
)

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette (aligned with palette_audit.CRAYON_PALETTE)
# ---------------------------------------------------------------------------

INK = "#2a1f45"
INK_DEEP = "#221638"
INK_OUT = "#1f1840"
SEPIA_UMBER = "#2c1d12"
SCENERY_INK = "#7a4e2c"
PLUM_SHADOW = "#5d4466"
AMBIENT_SHADOW = "#2b1e36"

PARCHMENT = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
CARD_CREAM = "#efdcae"
IVORY = "#faf2dc"
WARM_WHITE = "#fffaf0"
BUTTER_CREAM = "#fff8dc"
MORNING_HAZE = "#f6e2c0"
VELLUM_EDGE = "#c8a666"
FIBER_OCHRE = "#b49054"

VERMILION = "#e8372f"
CRIMSON_SILK = "#c0392b"
KUMKUM_RED = "#8e2a22"
TERRACOTTA = "#c94236"
SAFFRON = "#e8a13a"
MARIGOLD = "#e8a21e"
FOLK_OCHRE = "#c8962c"
BURNT_SIENNA = "#c98a4a"
ROYAL_INDIGO = "#2e3a6a"
PEACOCK_TEAL = "#3b7858"
LOTUS_ROSE = "#d1446a"

TEMPLE_GOLD = "#e0b44a"
GOLD_BRIGHT = "#e8c05c"
GOLD_RICH = "#e8b838"
GOLD_WARM = "#e8a838"
PARCHMENT_GOLD = "#e8cfa0"
GOLD_ANTIQUE = "#c8a04a"
GOLD_DEEP = "#9c6b1c"
GOLD_GLINT = "#fff3c0"

NOON_SKY = "#b8dce8"
SOFT_CELADON = "#e6f0da"
MORNING_PEACH = "#f9d6a0"
DUSK_CORAL = "#ed8b5a"
SAGE_HILL = "#c1d0b8"
MEADOW_MOSS = "#a9c1a0"
FOREST_LEAF = "#4a6a4a"
BARK_UMBER = "#8a5a2c"
SANDSTONE = "#c9b492"
DUSK_CLOUD = "#8ea4cc"

SOLAR_HALO = "#fffbe0"
AURA_CREAM = "#fff4ca"
DIVINE_AMBER = "#ffe27a"
SACRED_FLAME = "#e87a24"
EMBER_VERMILION = "#d95c26"
CELESTIAL_LILAC = "#b88cc8"
MOON_BEAM = "#c8dcff"
VAJRA_CERULEAN = "#6a9ed6"
LOTUS_BLUSH = "#ffd6e8"

# Character-harmonized uttariya scarf palette: (primary_silk, secondary_fold, gold_border)
_SCARF_PALETTES: Dict[str, Tuple[str, str, str]] = {
    "hanuman": (SAFFRON, VERMILION, GOLD_BRIGHT),
    "vishnu": (GOLD_RICH, MARIGOLD, SOLAR_HALO),
    "shiva": (IVORY, SACRED_FLAME, TEMPLE_GOLD),
    "durga": (CRIMSON_SILK, VERMILION, GOLD_BRIGHT),
    "indra": (ROYAL_INDIGO, VAJRA_CERULEAN, GOLD_BRIGHT),
    "ravana": (KUMKUM_RED, TERRACOTTA, GOLD_ANTIQUE),
    "rama": (SAFFRON, MARIGOLD, GOLD_BRIGHT),
    "krishna": (MARIGOLD, GOLD_RICH, SOLAR_HALO),
    "apsara": (LOTUS_ROSE, LOTUS_BLUSH, GOLD_BRIGHT),
    "gandharva": (CELESTIAL_LILAC, MORNING_PEACH, GOLD_BRIGHT),
    "surya": (SACRED_FLAME, GOLD_RICH, SOLAR_HALO),
    "vayu": (SOFT_CELADON, NOON_SKY, GOLD_GLINT),
    "agni": (EMBER_VERMILION, SAFFRON, DIVINE_AMBER),
    "lakshmi": (LOTUS_ROSE, SAFFRON, GOLD_BRIGHT),
    "parvati": (TERRACOTTA, SAFFRON, GOLD_BRIGHT),
    "saraswati": (IVORY, BUTTER_CREAM, TEMPLE_GOLD),
    "kali": (ROYAL_INDIGO, KUMKUM_RED, GOLD_ANTIQUE),
    "chandika": (CRIMSON_SILK, SACRED_FLAME, GOLD_BRIGHT),
    "brahma": (MORNING_PEACH, SAFFRON, TEMPLE_GOLD),
    "narada": (BUTTER_CREAM, SAFFRON, TEMPLE_GOLD),
}

# Character-harmonized flowing hair / jata strands in flight:
# (base_color, highlight_sheen, strand_count, style_tag)
_HAIR_FLIGHT_PALETTES: Dict[str, Tuple[str, str, int, str]] = {
    "shiva": (SEPIA_UMBER, BARK_UMBER, 4, "jata"),
    "kali": (INK_DEEP, PLUM_SHADOW, 5, "wild"),
    "durga": (INK_DEEP, PLUM_SHADOW, 4, "flowing"),
    "lakshmi": (INK_DEEP, SEPIA_UMBER, 3, "flowing"),
    "parvati": (INK_DEEP, SEPIA_UMBER, 3, "flowing"),
    "saraswati": (INK_DEEP, PLUM_SHADOW, 3, "flowing"),
    "sita": (INK_DEEP, SEPIA_UMBER, 3, "flowing"),
    "chandika": (INK_DEEP, PLUM_SHADOW, 4, "wild"),
    "apsara": (SEPIA_UMBER, BARK_UMBER, 3, "flowing"),
    "vishnu": (INK_DEEP, PLUM_SHADOW, 2, "locks"),
    "krishna": (INK_DEEP, PLUM_SHADOW, 2, "locks"),
    "rama": (INK_DEEP, SEPIA_UMBER, 2, "locks"),
    "hanuman": (BARK_UMBER, BURNT_SIENNA, 2, "locks"),
    "indra": (INK_DEEP, PLUM_SHADOW, 2, "locks"),
    "ravana": (INK_DEEP, PLUM_SHADOW, 3, "wild"),
    "narada": (SEPIA_UMBER, BARK_UMBER, 3, "jata"),
    "gandharva": (INK_DEEP, PLUM_SHADOW, 3, "flowing"),
}

# Character-harmonized dhoti / pitambara / tiger-skin / sari-pallu secondary cloth palettes:
# (primary_cloth, shadow_fold, zari_gold)
_SECONDARY_CLOTH_PALETTES: Dict[str, Tuple[str, str, str]] = {
    "durga": (CRIMSON_SILK, KUMKUM_RED, GOLD_BRIGHT),
    "vishnu": (GOLD_RICH, MARIGOLD, SOLAR_HALO),
    "shiva": (BURNT_SIENNA, BARK_UMBER, TEMPLE_GOLD),
    "kali": (KUMKUM_RED, TERRACOTTA, GOLD_ANTIQUE),
    "hanuman": (SAFFRON, VERMILION, GOLD_BRIGHT),
    "rama": (SAFFRON, MARIGOLD, GOLD_BRIGHT),
    "krishna": (MARIGOLD, GOLD_RICH, SOLAR_HALO),
    "indra": (ROYAL_INDIGO, VAJRA_CERULEAN, GOLD_BRIGHT),
    "lakshmi": (LOTUS_ROSE, CRIMSON_SILK, GOLD_BRIGHT),
    "parvati": (TERRACOTTA, SAFFRON, GOLD_BRIGHT),
    "saraswati": (IVORY, BUTTER_CREAM, TEMPLE_GOLD),
    "sita": (SAFFRON, MARIGOLD, GOLD_BRIGHT),
    "chandika": (CRIMSON_SILK, KUMKUM_RED, GOLD_BRIGHT),
    "apsara": (LOTUS_ROSE, LOTUS_BLUSH, GOLD_BRIGHT),
    "ravana": (KUMKUM_RED, ROYAL_INDIGO, GOLD_ANTIQUE),
    "narada": (BUTTER_CREAM, SAFFRON, TEMPLE_GOLD),
    "gandharva": (CELESTIAL_LILAC, MORNING_PEACH, GOLD_BRIGHT),
}

# Friendly aliases for generic mythological archetypes
_CANON_ALIASES: Dict[str, str] = {
    "deva": "surya",
    "devas": "surya",
    "devi": "durga",
    "apsaras": "apsara",
    "gandharvas": "gandharva",
    "asura": "ravana",
    "vanara": "hanuman",
    "celestial": "vishnu",
    "garuda_vishnu": "vishnu",
    "vishnu_garuda": "vishnu",
    "angel": "apsara",
    "rishi": "narada",
}

# Archetype-specific buoyancy & banking responsiveness:
# (buoyancy_amp_mult, bank_tilt_mult, cloth_whip_mult)
_ARCHETYPE_FLIGHT_TUNING: Dict[str, Tuple[float, float, float]] = {
    "hanuman": (1.10, 1.18, 1.15),
    "narada": (1.22, 0.92, 1.18),
    "vishnu": (1.06, 1.04, 1.12),
    "durga": (1.08, 1.16, 1.24),
    "shiva": (1.14, 1.05, 1.22),
    "gandharva": (1.20, 1.12, 1.25),
    "apsara": (1.24, 1.15, 1.28),
    "indra": (1.05, 1.14, 1.15),
}

# Sky theme per flight mode: (zenith, mid_sky, horizon, sun_core, cloud_shade, hill_far, hill_near)
_SKY_THEMES: Dict[str, Tuple[str, str, str, str, str, str, str]] = {
    "soar_glide": (
        NOON_SKY, MORNING_HAZE, MORNING_PEACH, SOLAR_HALO, DUSK_CLOUD, SAGE_HILL, MEADOW_MOSS
    ),
    "hover_levitate": (
        MOON_BEAM, SOFT_CELADON, BUTTER_CREAM, SOLAR_HALO, DUSK_CLOUD, SAGE_HILL, MEADOW_MOSS
    ),
    "divine_ascent": (
        VAJRA_CERULEAN, MORNING_PEACH, AURA_CREAM, DIVINE_AMBER, CELESTIAL_LILAC, DUSK_CLOUD, SAGE_HILL
    ),
    "rapid_swoop_dive": (
        DUSK_CLOUD, DUSK_CORAL, MORNING_PEACH, DIVINE_AMBER, PLUM_SHADOW, BURNT_SIENNA, SANDSTONE
    ),
    "aerial_bank_turn": (
        NOON_SKY, SOFT_CELADON, MORNING_PEACH, GOLD_GLINT, DUSK_CLOUD, SAGE_HILL, SANDSTONE
    ),
}

# Mode display metadata
_MODE_TITLES: Dict[str, Tuple[str, str]] = {
    "hover_levitate": ("Hover Levitate", "Figure-8 serene poise &amp; rising lotus motes"),
    "soar_glide": ("Soar Glide", "Aerodynamic forward lean &amp; trailing slipstream"),
    "divine_ascent": ("Divine Ascent", "Chest-lifted skyward surge &amp; updraft ribbons"),
    "rapid_swoop_dive": ("Rapid Swoop Dive", "Steep nose-down plunge &amp; swept-back arms"),
    "aerial_bank_turn": ("Aerial Bank Turn", "Carving arc bank &amp; centrifugal scarf sweep"),
}

# ---------------------------------------------------------------------------
# Internal Utilities & Sanitizers
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)


def _next_uid(prefix: str = "cf") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "cf") -> str:
    if uid is None or not str(uid).strip():
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _sanitize_float(val: Any, default: float = 0.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(v) or math.isinf(v):
        return default
    return v


def _sanitize_phase(phase: Any, default: float = 0.5) -> float:
    v = _sanitize_float(phase, default)
    return max(0.0, min(1.0, v))


def _norm_direction(direction: Any) -> int:
    v = _sanitize_float(direction, 1.0)
    return -1 if v < 0 else 1


_BIRDSEYE_VIEW_TOKENS = {
    "birdseye", "bird_eye", "birds_eye", "birdeye", "bird_eye_soar",
    "top_down", "topdown", "overhead", "high_angle", "high_angle_flight",
    "high_angle_40", "birdseye_60", "elevated_50", "overhead_90",
}


def _is_birdseye_view(view: Any) -> bool:
    if view is None:
        return False
    s = str(view).strip().lower().replace("-", "_").replace(" ", "_")
    return s in _BIRDSEYE_VIEW_TOKENS


def _norm_view(view: Any) -> str:
    """Normalize camera view token to one of `'front'`, `'3/4'`, `'side'`, or `'birdseye'`."""
    if view is None:
        return "side"
    s = str(view).strip().lower().replace("-", "_").replace(" ", "_")
    if s in ("front", "frontal", "front_view"):
        return "front"
    if s in ("3/4", "3_4", "34", "three_quarter", "threequarter", "three_quarters", "tq"):
        return "3/4"
    if s in ("side", "profile", "side_view"):
        return "side"
    if s in _BIRDSEYE_VIEW_TOKENS:
        return "birdseye"
    if s in ("aerial_34", "cloud_pierce_dive", "aerial", "cloud_pierce"):
        return "3/4"
    return "side"


def _resolve_birdseye_realm(canon: str = "hanuman", mode: str = "soar_glide", realm: str = "auto") -> str:
    """Resolve bird's-eye backdrop realm (`ocean_lanka`, `himalayan_clouds`, `swarga_rings`, or `river_valley`)."""
    r = str(realm or "auto").strip().lower().replace("-", "_").replace(" ", "_")
    if r in BIRDSEYE_REALMS:
        return r
    aliases = {
        "ocean": "ocean_lanka",
        "lanka": "ocean_lanka",
        "sea": "ocean_lanka",
        "ocean_crossing": "ocean_lanka",
        "sagara": "ocean_lanka",
        "himalaya": "himalayan_clouds",
        "himalayas": "himalayan_clouds",
        "kailash": "himalayan_clouds",
        "mountains": "himalayan_clouds",
        "mountain_clouds": "himalayan_clouds",
        "swarga": "swarga_rings",
        "heaven": "swarga_rings",
        "cloud_rings": "swarga_rings",
        "vaikuntha": "swarga_rings",
        "valley": "river_valley",
        "river": "river_valley",
    }
    if r in aliases:
        return aliases[r]
    cname = _resolve_canon_name(canon or "hanuman")
    if cname in ("hanuman", "vanara", "rama", "sita", "ravana", "garuda", "jatayu", "sugriva", "angada", "lakshmana"):
        return "ocean_lanka"
    if cname in ("shiva", "durga", "parvati", "kali", "chandika", "kartikeya", "ganesha", "nandi", "kaumari"):
        return "himalayan_clouds"
    if cname in ("vishnu", "krishna", "indra", "surya", "brahma", "lakshmi", "saraswati", "narada", "gandharva", "apsara", "vayu", "agni", "chandra", "varuna", "vaishnavi"):
        return "swarga_rings"
    m = _norm_mode(mode)
    if m == "soar_glide":
        return "ocean_lanka"
    if m in ("divine_ascent", "rapid_swoop_dive", "hover_levitate"):
        return "swarga_rings"
    return "himalayan_clouds"


def _norm_framing(framing: Any, mode: str = "soar_glide", view: str = "side") -> str:
    """Normalize aerial cinema framing preset (`aerial_34`, `bird_eye_soar`, `cloud_pierce_dive`, or `classic`)."""
    raw_view = str(view or "").strip().lower().replace("-", "_").replace(" ", "_")
    s = str(framing or "auto").strip().lower().replace("-", "_").replace(" ", "_")
    if s in ("auto", "default", ""):
        if raw_view in _BIRDSEYE_VIEW_TOKENS:
            return "bird_eye_soar"
        if raw_view in ("cloud_pierce_dive", "cloud_pierce", "dive_pierce"):
            return "cloud_pierce_dive"
        m = _norm_mode(mode)
        if m == "rapid_swoop_dive":
            return "cloud_pierce_dive"
        return "aerial_34"
    if s in AERIAL_FRAMINGS:
        return s
    aliases = {
        "aerial": "aerial_34",
        "pushpaka": "aerial_34",
        "aerial_3_4": "aerial_34",
        "3_4_aerial": "aerial_34",
        "birdseye": "bird_eye_soar",
        "bird_eye": "bird_eye_soar",
        "birds_eye": "bird_eye_soar",
        "birdeye": "bird_eye_soar",
        "overhead": "bird_eye_soar",
        "top_down": "bird_eye_soar",
        "topdown": "bird_eye_soar",
        "high_angle": "bird_eye_soar",
        "cloud_pierce": "cloud_pierce_dive",
        "dive_pierce": "cloud_pierce_dive",
        "pierce": "cloud_pierce_dive",
        "classic": "classic",
        "legacy": "classic",
    }
    return aliases.get(s, "aerial_34")


def _altitude_scale_factor(altitude: float, framing: str = "aerial_34") -> float:
    """Dynamic perspective altitude scaling: higher altitude shrinks flyer slightly to sell vast sky depth."""
    alt = max(0.0, _sanitize_float(altitude, 140.0))
    base_mult = _clamp(1.0 + (140.0 - alt) * 0.00085, 0.78, 1.08)
    if framing == "bird_eye_soar":
        base_mult *= 0.90
    elif framing == "cloud_pierce_dive":
        base_mult *= 1.03
    return round(_clamp(base_mult, 0.72, 1.12), 3)


def _norm_mode(mode: Any) -> str:
    s = str(mode or "soar_glide").strip().lower().replace("-", "_").replace(" ", "_")
    if s in FLIGHT_MODES:
        return s
    aliases = {
        "hover": "hover_levitate",
        "levitate": "hover_levitate",
        "float": "hover_levitate",
        "soar": "soar_glide",
        "glide": "soar_glide",
        "fly": "soar_glide",
        "ascent": "divine_ascent",
        "ascend": "divine_ascent",
        "rise": "divine_ascent",
        "swoop": "rapid_swoop_dive",
        "dive": "rapid_swoop_dive",
        "plunge": "rapid_swoop_dive",
        "bank": "aerial_bank_turn",
        "turn": "aerial_bank_turn",
        "bank_turn": "aerial_bank_turn",
        "banking_turn": "aerial_bank_turn",
        "dive_strike": "rapid_swoop_dive",
        "buoyancy_hover": "hover_levitate",
        "vahana_soar": "soar_glide",
        "garuda_soar": "soar_glide",
    }
    return aliases.get(s, "soar_glide")


def _fmt(v: float) -> str:
    return f"{_sanitize_float(v, 0.0):.2f}"


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _clamp_pt(
    x: float,
    y: float,
    bounds: Optional[Tuple[float, float]] = None,
    margin: float = 20.0,
) -> Tuple[float, float]:
    """Sanitize NaN/Inf and optionally clamp a coordinate inside frame bounds to prevent border clipping."""
    sx = _sanitize_float(x, 0.0)
    sy = _sanitize_float(y, 0.0)
    if bounds is not None:
        bw = max(margin * 2.0 + 1.0, _sanitize_float(bounds[0], 1280.0))
        bh = max(margin * 2.0 + 1.0, _sanitize_float(bounds[1], 720.0))
        sx = _clamp(sx, margin, bw - margin)
        sy = _clamp(sy, margin, bh - margin)
    return (sx, sy)


def _shadow_metrics(altitude: float) -> Tuple[float, float]:
    """Compute altitude-scaled ground shadow scale & opacity (monotonic decay)."""
    alt = max(0.0, _sanitize_float(altitude, 120.0))
    shadow_scale = round(_clamp(math.exp(-alt / 260.0), 0.16, 1.0), 3)
    shadow_opacity = round(_clamp(0.42 * math.exp(-alt / 220.0), 0.05, 0.44), 3)
    return shadow_scale, shadow_opacity


def _shadow_softness(altitude: float) -> float:
    """Compute altitude-reactive ground shadow penumbra softness factor (monotonic increase)."""
    alt = max(0.0, _sanitize_float(altitude, 120.0))
    return round(_clamp(1.0 + ((alt / 150.0) ** 0.85) * 1.15, 1.0, 2.65), 3)


def _organic_buoyancy_curve(phase: float) -> Dict[str, float]:
    """Compute organic 3-harmonic breathing buoyancy, figure-8 micro-drift & lagged wave bases.

    Produces a smooth, periodic, non-robotic hovering rhythm with gentle apex hang
    (asymmetric inhale-lift / exhale-settle), Lissajous figure-8 micro-drift,
    analytical vertical velocity for cloth/scarf lag, and progressive phase-lagged
    harmonics for trailing limb follow-through (thigh -> shin -> ankle) and
    shoulder/arm counter-balance.
    """
    tau = 2.0 * math.pi * phase
    # Asymmetric breathing buoyancy: lingers softly near crest, settles gently in trough
    breath = (
        0.62 * math.sin(tau)
        + 0.26 * math.sin(2.0 * tau - 0.52)
        + 0.12 * math.cos(3.0 * tau - 1.10)
    )
    # Normalized vertical velocity derivative (drives scarf whip lag & limb drag)
    breath_vel = (
        0.62 * math.cos(tau)
        + 0.52 * math.cos(2.0 * tau - 0.52)
        - 0.36 * math.sin(3.0 * tau - 1.10)
    )
    # Organic figure-8 Lissajous micro-drift (never linear triangle or pure sine)
    fig8_x = 0.70 * math.sin(tau + 0.24) + 0.30 * math.sin(2.0 * tau - 0.42)
    fig8_y = (
        0.66 * math.sin(tau)
        + 0.24 * math.cos(2.0 * tau - 0.34)
        + 0.10 * math.sin(3.0 * tau + 0.18)
    )
    # Upward/downward buoyancy inertia lag (phase-delayed vertical follow-through)
    buoy_lag = (
        0.64 * math.sin(tau - 0.74)
        + 0.24 * math.sin(2.0 * tau - 1.22)
        + 0.12 * math.cos(3.0 * tau - 1.72)
    )
    # Smooth centripetal banking arc curve for carving aerial turns
    bank_arc = 0.76 * math.cos(tau - 0.22) + 0.24 * math.sin(2.0 * tau - 0.65)
    # Progressive follow-through phase lags (authentic 2D anime secondary motion)
    s_thigh = 0.78 * math.sin(tau - 0.62) + 0.22 * math.sin(2.0 * tau - 1.05)
    s_shin = 0.74 * math.sin(tau - 1.38) + 0.26 * math.sin(2.0 * tau - 1.92)
    s_ankle = 0.70 * math.sin(tau - 2.14) + 0.30 * math.sin(2.0 * tau - 2.75)
    s_shld = 0.76 * math.sin(tau - 0.94) + 0.24 * math.cos(2.0 * tau - 1.18)
    s_cloth = 0.72 * math.sin(tau - 1.18) + 0.28 * math.sin(2.0 * tau - 1.88)

    return {
        "tau": tau,
        "s1": math.sin(tau),
        "c1": math.cos(tau),
        "s2": math.sin(2.0 * tau),
        "breath": breath,
        "breath_vel": breath_vel,
        "buoy_lag": buoy_lag,
        "bank_arc": bank_arc,
        "fig8_x": fig8_x,
        "fig8_y": fig8_y,
        "s_thigh": s_thigh,
        "s_shin": s_shin,
        "s_ankle": s_ankle,
        "s_shld": s_shld,
        "s_cloth": s_cloth,
    }


def _flight_unit_vector(mode: str, direction: int, view: str = "side") -> Tuple[float, float]:
    """Return normalized (vx, vy) flight travel vector; cloth/hair traveling waves propagate opposite (-vx, -vy)."""
    m = _norm_mode(mode)
    d = _norm_direction(direction)
    v = _norm_view(view)
    if v == "birdseye":
        if m == "divine_ascent":
            vx, vy = 0.56 * d, -0.82
        elif m == "rapid_swoop_dive":
            vx, vy = 0.72 * d, 0.69
        elif m == "aerial_bank_turn":
            vx, vy = 0.88 * d, -0.46
        elif m == "hover_levitate":
            vx, vy = 0.42 * d, -0.34
        else:  # soar_glide
            vx, vy = 0.90 * d, -0.43
    elif v == "front":
        if m == "divine_ascent":
            vx, vy = 0.0, -1.0
        elif m == "rapid_swoop_dive":
            vx, vy = 0.0, 1.0
        elif m == "aerial_bank_turn":
            vx, vy = 0.86 * d, 0.32
        elif m == "hover_levitate":
            vx, vy = 0.0, -0.25
        else:
            vx, vy = 0.0, 0.35
    else:
        y_34 = 0.18 if v == "3/4" else 0.0
        if m == "divine_ascent":
            vx, vy = 0.22 * d, -0.97
        elif m == "rapid_swoop_dive":
            vx, vy = 0.76 * d, 0.65
        elif m == "aerial_bank_turn":
            vx, vy = 0.90 * d, 0.26 + y_34 * 0.5
        elif m == "hover_levitate":
            vx, vy = 0.32 * d, -0.22
        else:  # soar_glide
            vx, vy = 0.96 * d, 0.08 + y_34
    mag = math.hypot(vx, vy) or 1.0
    return (vx / mag, vy / mag)


# ---------------------------------------------------------------------------
# 1. Organic Aerodynamic Flight Pose Kinematics (3-View Parity + Secondary Motion)
# ---------------------------------------------------------------------------


def multi_arm_flight_articulation(
    mode: str = "soar_glide",
    phase: float = 0.5,
    direction: int = 1,
    view: str = "side",
    arm_count: int = 4,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> Dict[str, Any]:
    """Compute aerodynamic multi-arm flight articulation for 4-arm to 10-arm deities.

    Articulates primary and extra arms across `front`, `3/4`, and `side` views:
    - `rapid_swoop_dive`: Extra arms sweep sleekly backward like falcon wings along the dive vector.
    - `hover_levitate`: Arms poise in serene, weapon-ready lotus balance with 3-harmonic buoyancy lag.
    - `divine_ascent`: Extra arms flare skyward in an uplifted radiant crescent.
    - `soar_glide`: Lead arm reaches heroically forward while trailing & extra arms feather backward.
    - `aerial_bank_turn`: Outside-of-turn arms extend wide for aerodynamic counter-balance while
      inside-of-turn arms tuck smoothly into the banking arc.
    - `retract_extra_arms=True`: Marks extra arms beyond the primary pair for clean retraction.
    """
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    v = _norm_view(view)
    n_arms = max(2, min(12, int(_sanitize_float(arm_count, 4))))
    rt = _clamp(_sanitize_float(retract_t, 1.0), 0.0, 1.0)
    do_retract = bool(retract_extra_arms)

    kin = _organic_buoyancy_curve(p)
    tau = kin["tau"]
    breath = kin["breath"]
    s_shld = kin["s_shld"]
    c1 = kin["c1"]

    # Smooth banking tilt & buoyancy arc metadata
    if m == "aerial_bank_turn":
        bank_roll_deg = round((12.5 + 5.5 * c1 + 1.4 * breath) * d, 2)
        buoyancy_arc_dy = round(-9.5 * c1 - 2.8 * breath, 2)
    elif m == "rapid_swoop_dive":
        bank_roll_deg = round((6.5 + 2.2 * breath) * d, 2)
        buoyancy_arc_dy = round(6.0 * math.sin(math.pi * p) + 2.2 * breath, 2)
    elif m == "divine_ascent":
        bank_roll_deg = round((-3.2 - 1.6 * breath) * d, 2)
        buoyancy_arc_dy = round(-11.5 * math.sin(math.pi * p) - 3.4 * breath, 2)
    elif m == "hover_levitate":
        bank_roll_deg = round((2.4 * breath + 0.8 * s_shld) * d, 2)
        buoyancy_arc_dy = round(-8.2 * breath, 2)
    else:  # soar_glide
        bank_roll_deg = round((5.2 + 2.0 * breath) * d, 2)
        buoyancy_arc_dy = round(-6.8 * breath, 2)

    active_count = 2 if (do_retract and rt >= 0.85) else n_arms
    per_arm: List[Dict[str, Any]] = []

    for idx in range(n_arms):
        sd = -1 if (idx % 2 == 0) else 1
        tier = idx // 2  # 0 = primary pair, 1..4 = extra upper/back pairs
        tier_lag = math.sin(tau - 0.55 * tier - (0.32 if sd > 0 else 0.0))
        tier_lag2 = math.sin(2.0 * tau - 0.85 * tier)
        buoy_osc = 4.6 * tier_lag + 1.4 * tier_lag2
        dy_delta = round(-3.5 * tier * (0.4 + 0.6 * abs(breath)) + 2.2 * tier_lag, 2)

        if v == "side":
            # World-relative side angle: >0 forward along flight heading, <0 swept back behind flyer
            is_lead_side = (sd == -d)
            if m == "rapid_swoop_dive":
                # Falcon swept-back high-speed dive fan (all arms streamline backward cleanly)
                base_u = -48.0 - 15.0 * tier - (8.0 if not is_lead_side else 0.0)
                target_u = base_u + 2.6 * tier_lag + 1.2 * tier_lag2
                target_f = target_u + 14.0 - 2.0 * tier
                hold_delta = -22.0 * d
            elif m == "soar_glide":
                if tier == 0 and is_lead_side:
                    target_u = 42.0 + 4.2 * breath
                    target_f = 24.0 + 3.2 * tier_lag
                    hold_delta = 10.0 * d
                else:
                    base_u = -42.0 - 16.0 * tier - (6.0 if not is_lead_side else 0.0)
                    target_u = base_u + 3.4 * tier_lag
                    target_f = target_u + 16.0
                    hold_delta = -16.0 * d
            elif m == "hover_levitate":
                # Weapon-ready serene poise: primary forward, extra pairs arched & fanned
                if tier == 0:
                    target_u = (26.0 if is_lead_side else 10.0) + 4.2 * tier_lag
                    target_f = target_u + (42.0 if is_lead_side else 34.0)
                    hold_delta = 6.0 * d
                else:
                    base_u = (-34.0 - 16.0 * (tier - 1)) if is_lead_side else (34.0 + 14.0 * (tier - 1))
                    target_u = base_u + 4.0 * tier_lag
                    target_f = target_u + (24.0 if base_u > 0 else -18.0)
                    hold_delta = (8.0 if base_u > 0 else -10.0) * d
            elif m == "divine_ascent":
                if tier == 0:
                    target_u = (36.0 if is_lead_side else -26.0) + 4.5 * tier_lag
                    target_f = target_u + (32.0 if is_lead_side else -16.0)
                    hold_delta = 12.0 * d
                else:
                    base_u = (-44.0 - 14.0 * (tier - 1)) if is_lead_side else (44.0 + 14.0 * (tier - 1))
                    target_u = base_u + 4.2 * tier_lag
                    target_f = target_u + (22.0 if base_u > 0 else -16.0)
                    hold_delta = (14.0 if base_u > 0 else -14.0) * d
            else:  # aerial_bank_turn
                if tier == 0 and is_lead_side:
                    target_u = 34.0 + 5.5 * c1 + 2.5 * tier_lag
                    target_f = target_u + 26.0
                    hold_delta = 12.0 * d
                else:
                    base_u = -44.0 - 15.0 * tier - (8.0 if not is_lead_side else 0.0)
                    target_u = base_u + 4.8 * c1 + 2.8 * tier_lag
                    target_f = target_u + 18.0
                    hold_delta = -18.0 * d

            # Convert world-relative side angle to Arm(upper, fore) where u_ang = (sd * upper) * d
            c_upper = round(_clamp(target_u * sd * d, -148.0, 148.0), 2)
            c_fore = round(_clamp(target_f * sd * d, -168.0, 168.0), 2)

        elif v in ("3/4", "birdseye"):
            # In 3/4 & birdseye views: sd == -d is trailing/near side, sd == d is leading/far side
            is_trailing = (sd == -d)
            if m == "rapid_swoop_dive":
                if is_trailing:
                    c_upper = 78.0 + 17.0 * tier + 3.2 * tier_lag
                    c_fore = 108.0 + 15.0 * tier + 3.8 * tier_lag
                    hold_delta = -20.0 * sd
                else:
                    c_upper = 34.0 + 14.0 * tier + 2.8 * tier_lag
                    c_fore = 64.0 + 18.0 * tier + 3.2 * tier_lag
                    hold_delta = -10.0 * sd
            elif m == "hover_levitate":
                c_upper = (28.0 if tier == 0 else (62.0 + 18.0 * (tier - 1))) + (4.0 if is_trailing else 0.0) + buoy_osc * 0.85
                c_fore = (64.0 if tier == 0 else (154.0 + 8.0 * (tier - 1))) + buoy_osc
                hold_delta = 5.0 * sd * tier_lag
            elif m == "divine_ascent":
                c_upper = (44.0 if tier == 0 else (70.0 + 18.0 * (tier - 1))) + 4.4 * tier_lag
                c_fore = (96.0 if tier == 0 else (160.0 + 6.0 * (tier - 1))) + 4.8 * tier_lag
                hold_delta = 10.0 * sd
            elif m == "soar_glide":
                if is_trailing:
                    c_upper = 70.0 + 18.0 * tier + 3.6 * tier_lag
                    c_fore = 102.0 + 16.0 * tier + 4.2 * tier_lag
                    hold_delta = -14.0 * sd
                else:
                    c_upper = 42.0 + 16.0 * tier + 3.2 * tier_lag
                    c_fore = 78.0 + 18.0 * tier + 3.6 * tier_lag
                    hold_delta = 8.0 * sd
            else:  # aerial_bank_turn
                if is_trailing:
                    # Outside-of-turn arms extend wide for aerodynamic counter-balance
                    c_upper = 78.0 + 18.0 * tier + 5.8 * c1 + 3.2 * tier_lag
                    c_fore = 112.0 + 16.0 * tier + 5.2 * c1 + 3.6 * tier_lag
                    hold_delta = -18.0 * sd
                else:
                    # Inside-of-turn arms tuck sleekly into the banking curve
                    c_upper = 26.0 + 15.0 * tier - 4.2 * c1 + 2.8 * tier_lag
                    c_fore = 60.0 + 18.0 * tier - 3.8 * c1 + 3.2 * tier_lag
                    hold_delta = 10.0 * sd
            c_upper = round(_clamp(c_upper, 12.0, 152.0), 2)
            c_fore = round(_clamp(c_fore, 18.0, 178.0), 2)

        else:  # front
            bank_bias = (14.0 * sd * d) if m == "aerial_bank_turn" else 0.0
            if m == "rapid_swoop_dive":
                # Sleek swept-back V-wing silhouette
                c_upper = 38.0 + 26.0 * tier + 3.0 * tier_lag
                c_fore = 54.0 + 30.0 * tier + 3.6 * tier_lag
                hold_delta = -16.0 * sd
            elif m == "hover_levitate":
                # Majestic poised weapon-ready lotus hover (keeps upper chakra/shankha hands raised & aligned)
                c_upper = (26.0 if tier == 0 else (62.0 + 18.0 * (tier - 1))) + buoy_osc * 0.90
                c_fore = (56.0 if tier == 0 else (158.0 + 7.0 * (tier - 1))) + buoy_osc * 1.05
                hold_delta = 4.5 * sd * tier_lag
            elif m == "divine_ascent":
                # Radiant uplifted skyward crescent
                c_upper = (46.0 if tier == 0 else (72.0 + 18.0 * (tier - 1))) + 4.4 * tier_lag
                c_fore = (102.0 if tier == 0 else (162.0 + 6.0 * (tier - 1))) + 4.8 * tier_lag
                hold_delta = 10.0 * sd
            elif m == "soar_glide":
                c_upper = 42.0 + 24.0 * tier + 3.8 * tier_lag
                c_fore = 76.0 + 26.0 * tier + 4.2 * tier_lag
                hold_delta = -8.0 * sd
            else:  # aerial_bank_turn
                c_upper = 46.0 + 24.0 * tier + bank_bias + 4.8 * c1 * sd + 2.8 * tier_lag
                c_fore = 82.0 + 24.0 * tier + bank_bias * 0.8 + 4.4 * c1 * sd + 3.2 * tier_lag
                hold_delta = -12.0 * sd * d
            c_upper = round(_clamp(c_upper, 12.0, 154.0), 2)
            c_fore = round(_clamp(c_fore, 18.0, 178.0), 2)

        per_arm.append({
            "index": idx,
            "sd": sd,
            "tier": tier,
            "upper": c_upper,
            "fore": c_fore,
            "hold_angle_delta": round(hold_delta, 2),
            "dy_delta": dy_delta,
            "retracted": bool(do_retract and tier > 0),
        })

    return {
        "mode": m,
        "view": v,
        "direction": d,
        "arm_count": n_arms,
        "active_arm_count": active_count,
        "retract_extra_arms": do_retract,
        "retract_t": round(rt, 3),
        "bank_roll_deg": bank_roll_deg,
        "buoyancy_arc_dy": buoyancy_arc_dy,
        "arms": per_arm,
    }


def flight_pose_dict(
    mode: str = "soar_glide",
    phase: float = 0.5,
    direction: int = 1,
    altitude: float = 120.0,
    view: str = "side",
    canon: Optional[str] = None,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> Dict[str, Any]:
    """Compute natural aerodynamic flight kinematics & `canon_pose_hook`-compatible pose dict.

    Eliminates stiff standing-in-mid-air silhouettes across all 3 camera views
    (`"front"`, `"3/4"`, and `"side"`) by computing:
    - Organic aerodynamic body pitch (`tilt_deg`) + subtle internal spine `tilt`
      and counter-tilted `head_tilt` so the flyer gazes along the flight vector.
    - Asymmetric 3-harmonic breathing buoyancy & figure-8 micro-drift (`bob_dy`,
      `bob_dx`, `buoyancy_breath`, `micro_drift_dx`, `micro_drift_dy`).
    - Phase-lagged bent/tucked knees and relaxed trailing ankle sway
      (`legs["L"/"R"]` with thigh -> shin -> ankle follow-through).
    - Natural shoulder/arm balance adjustments (`arm_swings`, `shoulder_balance`)
      that feather organically during glides, banks, and dives.
    - Velocity-lagged scarf whip phase (`scarf_phase`, `scarf_whip_lag`) and
      dynamic hair/cloth/pallu follow-through sway.
    - Altitude-reactive ground shadow metrics (`shadow_scale`, `shadow_opacity`,
      `shadow_softness`).

    Parameters
    ----------
    mode : str
        One of `FLIGHT_MODES`.
    phase : float
        Normalized animation phase in `[0.0, 1.0]` (`NaN`/`Inf` sanitized to `0.5`).
    direction : int
        Horizontal flight heading: `+1` (flying right) or `-1` (flying left).
    altitude : float
        Height above terrain (`>= 0.0`). Higher altitude shrinks and softens
        the ground shadow.
    view : str
        Camera view: `"side"` (default, profile flight), `"3/4"` (diagonal
        three-quarter glide; accepts `"3-4"`, `"three_quarter"`), or `"front"`
        (majestic frontal hover/soar toward camera).
    """
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    alt = max(0.0, _sanitize_float(altitude, 120.0))
    v = _norm_view(view)
    is_birdseye = (v == "birdseye")
    v_kin = "3/4" if is_birdseye else v

    kin = _organic_buoyancy_curve(p)
    s1 = kin["s1"]
    c1 = kin["c1"]
    s2 = kin["s2"]
    breath = kin["breath"]
    breath_vel = kin["breath_vel"]
    fig8_x = kin["fig8_x"]
    fig8_y = kin["fig8_y"]
    s_thigh = kin["s_thigh"]
    s_shin = kin["s_shin"]
    s_ankle = kin["s_ankle"]
    s_shld = kin["s_shld"]
    s_cloth = kin["s_cloth"]

    shadow_scale, shadow_opacity = _shadow_metrics(alt)
    shadow_softness = _shadow_softness(alt)

    # Near / far leg mapping so lead vs trailing leg flips cleanly with heading
    lead_leg = "L" if d >= 0 else "R"
    trail_leg = "R" if d >= 0 else "L"

    # Defaults (populated per flight mode)
    tilt_deg = 0.0
    spine_tilt = 0.0
    head_tilt = 0.0
    bob_dy = 0.0
    bob_dx = 0.0
    micro_drift_dx = 0.0
    micro_drift_dy = 0.0
    bank_scale_x = 1.0
    expression = "calm"
    scarf_phase = (p + 0.15) % 1.0
    scarf_intensity = 1.0
    wind_speed = 1.0
    scarf_whip_lag = 0.35
    trailing_ankle_sway = 0.0
    shoulder_balance = 0.0

    # Leg angles: thigh > 0 forward, shin < 0 bent back naturally, foot > 0 relaxed pointed/dangling toes
    l_thigh, l_shin, l_lift, l_foot = 24.0, -44.0, 0.25, 32.0
    t_thigh, t_shin, t_lift, t_foot = -18.0, -28.0, 0.15, 36.0

    # Arm swings (compatible with canon_pose_hook / selective_arm_control)
    arm_swings: Dict[str, float] = {}
    hair_sway = -8.0 * d
    cloth_sway = -10.0 * d
    pallu_sway = -12.0 * d
    jewel_sway = -5.0 * d
    braid_sway = -9.0 * d
    neck_sway = 2.0 * d

    if m == "hover_levitate":
        # Serene organic figure-8 levitation: asymmetric breathing buoyancy + weightless ankle pendulum
        micro_drift_dx = 7.2 * fig8_x * d
        micro_drift_dy = -3.8 * fig8_y
        tilt_deg = (3.4 * breath - 1.8 + 0.9 * s_shld) * d
        spine_tilt = (2.4 * breath + 0.7 * s_shld) * d
        head_tilt = (-2.8 * breath - 0.6 * s_thigh) * d
        bob_dy = -13.5 * breath + micro_drift_dy
        bob_dx = micro_drift_dx
        expression = "calm"
        scarf_phase = (p * 0.85) % 1.0
        scarf_intensity = 0.76
        wind_speed = 0.48
        scarf_whip_lag = 0.38 + 0.18 * breath_vel
        trailing_ankle_sway = 7.5 * s_ankle
        shoulder_balance = 3.6 * s_shld

        # Graceful floating legs: poised lead knee, relaxed dangling trailing shin/ankle with lag
        l_thigh = 26.0 + 4.2 * s_thigh
        l_shin = -54.0 - 4.8 * s_shin
        l_lift = 0.32 + 0.06 * breath
        l_foot = 30.0 + 5.2 * s_ankle

        t_thigh = -10.0 - 4.2 * s_thigh
        t_shin = -26.0 - 6.0 * s_shin
        t_lift = 0.16 + 0.04 * s_thigh
        t_foot = 35.0 + trailing_ankle_sway

        arm_swings = {
            "L1": round(-12.0 + 4.8 * breath + shoulder_balance, 2),
            "R1": round(14.0 - 4.8 * breath + shoulder_balance * 0.75, 2),
            "L2": round(-22.0 + 4.2 * s_shld - shoulder_balance * 0.5, 2),
            "R2": round(22.0 - 4.2 * s_shld + shoulder_balance * 0.5, 2),
        }
        hair_sway = (-4.5 + 3.0 * s_cloth) * d
        cloth_sway = (-6.0 + 3.4 * s_cloth) * d
        pallu_sway = (-8.5 + 4.2 * s_ankle) * d
        jewel_sway = (-2.5 + 1.8 * s_shin) * d
        braid_sway = (-5.5 + 3.0 * s_cloth) * d

    elif m == "soar_glide":
        # Heroic forward aerodynamic soar: organic lift breathing, lagged trailing leg/ankle ripple & shoulder trim
        micro_drift_dx = 4.6 * fig8_x * d
        micro_drift_dy = -2.6 * fig8_y
        tilt_deg = (38.0 + 4.4 * breath + 1.1 * s_shld) * d
        spine_tilt = (12.0 + 1.4 * breath) * d
        head_tilt = (-20.0 - 1.2 * s_thigh) * d  # Counter-tilt to gaze along horizon
        bob_dy = -10.2 * breath + micro_drift_dy
        bob_dx = micro_drift_dx
        expression = "determined"
        scarf_phase = (p * 1.45) % 1.0
        scarf_intensity = 1.18
        wind_speed = 1.28
        scarf_whip_lag = 0.72 + 0.24 * breath_vel
        trailing_ankle_sway = 6.8 * s_ankle
        shoulder_balance = 5.4 * s_shld

        l_thigh = 36.0 + 4.6 * s_thigh
        l_shin = -58.0 - 5.4 * s_shin
        l_lift = 0.36 + 0.05 * breath
        l_foot = 34.0 + 4.2 * s_ankle

        t_thigh = -26.0 - 4.6 * s_thigh
        t_shin = -24.0 - 5.6 * s_shin
        t_lift = 0.12 + 0.02 * s_shin
        t_foot = 40.0 + trailing_ankle_sway

        # Forward-reaching lead arm + aerodynamically feathering trailing balance arm
        arm_swings = {
            "L1": round(-56.0 + 5.5 * breath + shoulder_balance * 0.65, 2),
            "R1": round(48.0 - 4.8 * s_shld - shoulder_balance * 0.90, 2),
            "L2": round(-40.0 + 4.4 * s_shld + shoulder_balance * 0.45, 2),
            "R2": round(54.0 - 4.6 * s_shin - shoulder_balance * 0.65, 2),
        }
        hair_sway = (-11.5 - 2.4 * s_cloth) * d
        cloth_sway = (-12.5 - 1.8 * s_cloth) * d
        pallu_sway = (-14.5 - 2.0 * s_ankle) * d
        jewel_sway = (-8.0 - 1.8 * s_shin) * d
        braid_sway = (-12.5 - 2.4 * s_cloth) * d

    elif m == "divine_ascent":
        # Majestic vertical ascent: chest-lifted surge, gentle figure-8 thermal drift, dangling ankle drag
        micro_drift_dx = 4.2 * fig8_x * d
        micro_drift_dy = -3.0 * fig8_y
        tilt_deg = (-12.0 - 3.4 * breath - 0.8 * s_shld) * d
        spine_tilt = (-7.0 - 1.2 * breath) * d
        head_tilt = (-8.0 - 1.0 * s_thigh) * d  # Looking upward toward celestial realms
        bob_dy = -19.5 * math.sin(math.pi * p) - 5.2 * breath + micro_drift_dy
        bob_dx = micro_drift_dx
        expression = "calm"
        scarf_phase = (p * 1.20) % 1.0
        scarf_intensity = 1.08
        wind_speed = 1.04
        scarf_whip_lag = 0.58 + 0.22 * breath_vel
        trailing_ankle_sway = 7.2 * s_ankle
        shoulder_balance = 4.6 * s_shld

        # Trailing dangling legs pulled gently downward by vertical air drag with lagged sway
        l_thigh = 18.0 + 3.6 * s_thigh
        l_shin = -42.0 - 4.8 * s_shin
        l_lift = 0.24 + 0.05 * breath
        l_foot = 38.0 + 4.5 * s_ankle

        t_thigh = -14.0 - 3.6 * s_thigh
        t_shin = -28.0 - 5.2 * s_shin
        t_lift = 0.10 + 0.02 * s_thigh
        t_foot = 42.0 + trailing_ankle_sway

        # Uplifted, expansive arms channeling rising updrafts with subtle shoulder trim
        arm_swings = {
            "L1": round(-42.0 + 5.4 * breath + shoulder_balance * 0.70, 2),
            "R1": round(-32.0 - 4.8 * breath - shoulder_balance * 0.65, 2),
            "L2": round(-52.0 + 4.4 * s_shld + shoulder_balance * 0.50, 2),
            "R2": round(-44.0 - 4.2 * s_shld - shoulder_balance * 0.50, 2),
        }
        hair_sway = (-7.0 + 3.0 * s_cloth) * d
        cloth_sway = (-9.0 + 2.8 * s_cloth) * d
        pallu_sway = (-11.0 + 3.6 * s_ankle) * d
        jewel_sway = (-5.5 + 2.0 * s_shin) * d
        braid_sway = (-8.5 + 3.0 * s_cloth) * d

    elif m == "rapid_swoop_dive":
        # Steep high-velocity nose-down dive: tight tucked lead knee, slipstream-vibrated trailing ankle, falcon trim
        micro_drift_dx = 5.4 * fig8_x * d
        micro_drift_dy = 2.4 * fig8_y
        tilt_deg = (50.0 + 4.8 * math.sin(math.pi * p) + 1.4 * breath) * d
        spine_tilt = (15.0 + 1.2 * breath) * d
        head_tilt = (-25.0 - 1.4 * s_thigh) * d  # Fierce gaze locked onto target below
        bob_dy = 11.8 * math.sin(math.pi * p) + 4.2 * breath + micro_drift_dy
        bob_dx = micro_drift_dx
        expression = "fierce"
        scarf_phase = (p * 1.95) % 1.0
        scarf_intensity = 1.42
        wind_speed = 1.70
        scarf_whip_lag = 1.05 + 0.30 * breath_vel
        trailing_ankle_sway = 5.2 * s_ankle + 1.8 * s2
        shoulder_balance = 6.2 * s_shld

        l_thigh = 44.0 + 3.8 * s_thigh
        l_shin = -68.0 - 4.4 * s_shin
        l_lift = 0.42 + 0.04 * breath
        l_foot = 42.0 + 3.4 * s_ankle

        t_thigh = -32.0 - 4.0 * s_thigh
        t_shin = -20.0 - 4.2 * s_shin
        t_lift = 0.08 + 0.015 * s_shin
        t_foot = 45.0 + trailing_ankle_sway

        # Falcon-like swept-back flight arms with dynamic aerodynamic shoulder balance
        arm_swings = {
            "L1": round(58.0 + 4.8 * breath + shoulder_balance * 0.70, 2),
            "R1": round(66.0 - 4.2 * s_shld - shoulder_balance * 0.80, 2),
            "L2": round(48.0 + 4.2 * s_shld + shoulder_balance * 0.55, 2),
            "R2": round(72.0 - 4.2 * s_shin - shoulder_balance * 0.65, 2),
            "L3": round(62.0 + 2.8 * s_shld, 2),
            "R3": round(68.0 - 2.8 * s_shld, 2),
            "L4": round(54.0 + 2.4 * s_shin, 2),
            "R4": round(60.0 - 2.4 * s_shin, 2),
        }
        hair_sway = (-14.0 - 1.8 * s_cloth) * d
        cloth_sway = (-13.5 - 1.2 * s_cloth) * d
        pallu_sway = (-15.5 - 1.4 * s_ankle) * d
        jewel_sway = (-10.0 - 1.6 * s_shin) * d
        braid_sway = (-14.0 - 1.8 * s_cloth) * d

    else:  # aerial_bank_turn
        # Sweeping carved bank turn: curved arc buoyancy, centrifugal trailing leg lag & wide shoulder balance
        micro_drift_dx = 11.8 * fig8_x * d
        micro_drift_dy = -3.4 * fig8_y
        tilt_deg = (28.0 + 7.2 * c1 + 1.8 * breath) * d
        spine_tilt = (10.0 + 2.8 * c1 + 1.0 * s_shld) * d
        head_tilt = (-16.0 - 2.8 * c1 - 0.8 * s_thigh) * d
        bob_dy = -13.6 * c1 + micro_drift_dy
        bob_dx = micro_drift_dx
        bank_scale_x = round(0.93 + 0.05 * abs(s1), 3)
        expression = "determined"
        scarf_phase = (p * 1.55) % 1.0
        scarf_intensity = 1.26
        wind_speed = 1.38
        scarf_whip_lag = 0.84 + 0.28 * breath_vel
        trailing_ankle_sway = 8.4 * s_ankle
        shoulder_balance = 7.4 * s_shld

        # Inside knee tucked high into the turn, outside leg trailed gracefully wide with lag
        l_thigh = 38.0 + 5.6 * s_thigh
        l_shin = -56.0 - 5.8 * s_shin
        l_lift = 0.38 + 0.05 * c1
        l_foot = 34.0 + 4.6 * s_ankle

        t_thigh = -22.0 - 5.4 * s_thigh
        t_shin = -34.0 - 6.2 * s_shin
        t_lift = 0.18 + 0.04 * s_shin
        t_foot = 38.0 + trailing_ankle_sway

        # Wide banking balance arms counter-trimming the carved turn
        arm_swings = {
            "L1": round(-44.0 + 7.2 * c1 + shoulder_balance * 0.85, 2),
            "R1": round(52.0 - 6.6 * c1 - shoulder_balance * 0.90, 2),
            "L2": round(-28.0 + 5.6 * s_shld + shoulder_balance * 0.60, 2),
            "R2": round(46.0 - 5.6 * s_shld - shoulder_balance * 0.65, 2),
        }
        hair_sway = (-11.0 + 3.4 * s_cloth) * d
        cloth_sway = (-12.0 + 2.8 * s_cloth) * d
        pallu_sway = (-14.5 + 3.8 * s_ankle) * d
        jewel_sway = (-7.5 + 2.2 * s_shin) * d
        braid_sway = (-11.5 + 3.0 * s_cloth) * d

    # -----------------------------------------------------------------------
    # View-Specific Kinematic Modulation (`"side"` preserved, `"3/4"` & `"front"` refined)
    # -----------------------------------------------------------------------
    if v_kin == "3/4":
        # Diagonal 3/4 glide: angled torso pitch, organic diagonal figure-8 drift, depth foreshortening
        if m == "hover_levitate":
            micro_drift_dx = 8.0 * fig8_x * d
            micro_drift_dy = -3.4 * fig8_y
            tilt_deg = (2.8 * breath - 1.5 + 0.7 * s_shld) * d
            spine_tilt = (2.0 * breath + 0.5 * s_shld) * d
            head_tilt = (-2.0 * breath - 0.5 * s_thigh) * d
            bob_dy = -13.0 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
        elif m == "soar_glide":
            micro_drift_dx = 6.8 * fig8_x * d
            micro_drift_dy = -2.4 * fig8_y
            tilt_deg = (26.0 + 3.4 * breath + 0.9 * s_shld) * d
            spine_tilt = (9.0 + 1.0 * breath) * d
            head_tilt = (-13.0 - 0.9 * s_thigh) * d
            bob_dy = -9.8 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 0.97
        elif m == "divine_ascent":
            micro_drift_dx = 4.8 * fig8_x * d
            micro_drift_dy = -2.8 * fig8_y
            tilt_deg = (-8.5 - 2.4 * breath - 0.6 * s_shld) * d
            spine_tilt = (-5.0 - 0.9 * breath) * d
            head_tilt = (-5.5 - 0.7 * s_thigh) * d
            bob_dy = -18.2 * math.sin(math.pi * p) - 4.8 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
        elif m == "rapid_swoop_dive":
            micro_drift_dx = 7.4 * fig8_x * d
            micro_drift_dy = 2.2 * fig8_y
            tilt_deg = (34.0 + 3.8 * math.sin(math.pi * p) + 1.1 * breath) * d
            spine_tilt = (11.0 + 1.0 * breath) * d
            head_tilt = (-16.0 - 1.0 * s_thigh) * d
            bob_dy = 10.8 * math.sin(math.pi * p) + 3.8 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 0.96
        else:  # aerial_bank_turn
            micro_drift_dx = 13.2 * fig8_x * d
            micro_drift_dy = -3.0 * fig8_y
            tilt_deg = (22.0 + 5.8 * c1 + 1.4 * breath) * d
            spine_tilt = (8.0 + 2.4 * c1 + 0.8 * s_shld) * d
            head_tilt = (-12.0 - 2.0 * c1 - 0.6 * s_thigh) * d
            bob_dy = -12.8 * c1 + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = round(0.92 + 0.05 * abs(s1), 3)

        # Slightly moderated leg spread for clean 3/4 silhouette while keeping lagged ankle sway
        l_thigh *= 0.86
        t_thigh *= 0.84
        hair_sway *= 0.88
        cloth_sway *= 0.88
        pallu_sway *= 0.90

    elif v_kin == "front":
        # Majestic frontal flight toward camera: organic breathing bob, figure-8 micro-drift & balanced arms
        if m == "hover_levitate":
            micro_drift_dx = 3.2 * fig8_x
            micro_drift_dy = -3.6 * fig8_y
            tilt_deg = 2.0 * breath + 0.6 * s_shld
            spine_tilt = 1.5 * breath
            head_tilt = -1.5 * breath
            bob_dy = -14.2 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
            arm_swings = {
                "L1": round(-14.0 + 4.2 * breath + shoulder_balance * 0.65, 2),
                "R1": round(14.0 - 4.2 * breath + shoulder_balance * 0.45, 2),
                "L2": round(-24.0 + 3.8 * s_shld, 2),
                "R2": round(24.0 - 3.8 * s_shld, 2),
            }
        elif m == "soar_glide":
            micro_drift_dx = 3.4 * fig8_x
            micro_drift_dy = -2.4 * fig8_y
            tilt_deg = 3.0 * breath + 0.8 * s_shld
            spine_tilt = 2.0 * breath
            head_tilt = -1.5 * breath
            bob_dy = -11.0 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
            arm_swings = {
                "L1": round(-32.0 + 4.8 * breath + shoulder_balance * 0.60, 2),
                "R1": round(32.0 - 4.8 * breath + shoulder_balance * 0.50, 2),
                "L2": round(-44.0 + 4.2 * s_shld, 2),
                "R2": round(44.0 - 4.2 * s_shld, 2),
            }
        elif m == "divine_ascent":
            micro_drift_dx = 2.6 * fig8_x
            micro_drift_dy = -2.8 * fig8_y
            tilt_deg = 1.6 * breath
            spine_tilt = 1.0 * breath
            head_tilt = -2.0 * abs(breath)
            bob_dy = -19.5 * math.sin(math.pi * p) - 4.8 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
            arm_swings = {
                "L1": round(-48.0 + 5.0 * breath + shoulder_balance * 0.55, 2),
                "R1": round(48.0 - 5.0 * breath - shoulder_balance * 0.55, 2),
                "L2": round(-58.0 + 4.2 * s_shld, 2),
                "R2": round(58.0 - 4.2 * s_shld, 2),
            }
        elif m == "rapid_swoop_dive":
            micro_drift_dx = 3.8 * fig8_x
            micro_drift_dy = 2.0 * fig8_y
            tilt_deg = (4.4 * breath + 0.9 * s_shld) * d
            spine_tilt = 2.8 * breath * d
            head_tilt = -2.4 * breath * d
            bob_dy = 10.2 * math.sin(math.pi * p) + 3.8 * breath + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = 1.0
            arm_swings = {
                "L1": round(38.0 + 4.8 * breath + shoulder_balance * 0.65, 2),
                "R1": round(-38.0 - 4.8 * breath - shoulder_balance * 0.65, 2),
                "L2": round(52.0 + 4.2 * s_shld, 2),
                "R2": round(-52.0 - 4.2 * s_shld, 2),
                "L3": round(46.0 + 2.4 * s_shld, 2),
                "R3": round(-46.0 - 2.4 * s_shld, 2),
                "L4": round(40.0 + 2.0 * s_shin, 2),
                "R4": round(-40.0 - 2.0 * s_shin, 2),
            }
        else:  # aerial_bank_turn
            micro_drift_dx = 8.4 * fig8_x * d
            micro_drift_dy = -2.8 * fig8_y
            tilt_deg = (13.5 + 3.4 * c1 + 1.0 * breath) * d
            spine_tilt = (5.5 + 2.0 * c1 + 0.6 * s_shld) * d
            head_tilt = (-6.0 - 1.5 * c1 - 0.5 * s_thigh) * d
            bob_dy = -12.2 * c1 + micro_drift_dy
            bob_dx = micro_drift_dx
            bank_scale_x = round(0.95 + 0.03 * abs(s1), 3)
            arm_swings = {
                "L1": round(-36.0 + 5.8 * c1 + shoulder_balance * 0.75, 2),
                "R1": round(42.0 - 5.8 * c1 - shoulder_balance * 0.75, 2),
                "L2": round(-26.0 + 5.0 * s_shld, 2),
                "R2": round(34.0 - 5.0 * s_shld, 2),
            }

        # Balanced, relaxed airborne leg posture in frontal view with phase-lagged ankle dangle
        if m in ("soar_glide", "rapid_swoop_dive"):
            # Foreshortened heroic knee-tuck for frontal soar & swoop dive
            l_thigh = 32.0 + 3.0 * s_thigh
            l_shin = -56.0 - 3.6 * s_shin
            l_lift = 0.42 + 0.04 * breath
            l_foot = 28.0 + 4.2 * s_ankle
            t_thigh = -10.0 - 2.8 * s_thigh
            t_shin = -22.0 - 3.4 * s_shin
            t_lift = 0.16 + 0.03 * s_shin
            t_foot = 30.0 + 5.2 * s_ankle
        else:
            l_thigh = 14.0 + 3.0 * s_thigh
            l_shin = -26.0 - 3.6 * s_shin
            l_lift = 0.22 + 0.04 * breath
            l_foot = 24.0 + 4.2 * s_ankle
            t_thigh = -8.0 - 2.8 * s_thigh
            t_shin = -18.0 - 3.4 * s_shin
            t_lift = 0.12 + 0.03 * s_shin
            t_foot = 28.0 + 5.2 * s_ankle

        # Gentle lagged rhythmic wind flutter for front-facing hair & cloth
        hair_sway = round(4.2 * s_cloth, 2)
        cloth_sway = round(5.6 * s_cloth, 2)
        pallu_sway = round(7.4 * s_ankle, 2)
        jewel_sway = round(2.8 * s_shin, 2)
        braid_sway = round(4.8 * s_cloth, 2)
        neck_sway = round(1.1 * breath, 2)

    legs_dict: Dict[str, Dict[str, float]] = {
        lead_leg: {
            "thigh": round(l_thigh, 2),
            "shin": round(l_shin, 2),
            "lift": round(l_lift, 3),
            "foot": round(l_foot, 2),
        },
        trail_leg: {
            "thigh": round(t_thigh, 2),
            "shin": round(t_shin, 2),
            "lift": round(t_lift, 3),
            "foot": round(t_foot, 2),
        },
    }

    # Archetype buoyancy & banking modulation (100% NaN/Inf safe)
    _cname = _resolve_canon_name(canon or "")
    _b_mult, _bank_mult, _whip_mult = _ARCHETYPE_FLIGHT_TUNING.get(_cname, (1.0, 1.0, 1.0))
    buoy_lag = kin["buoy_lag"]
    bank_arc = kin["bank_arc"]
    buoyancy_lag_dy = round((-6.2 * buoy_lag - 1.8 * breath_vel) * _b_mult, 2)
    bob_dy = bob_dy * (0.88 + 0.12 * _b_mult) + buoyancy_lag_dy * 0.35
    if m == "aerial_bank_turn":
        tilt_deg = tilt_deg + (3.2 * bank_arc * _bank_mult * d)
    scarf_whip_lag = scarf_whip_lag * _whip_mult

    # Explicit banking roll, torso pitch & hip pitch follow-through telemetry
    if m == "aerial_bank_turn":
        bank_roll_deg = round((14.5 + 5.8 * bank_arc + 1.5 * breath) * _bank_mult * d, 2)
    elif m == "rapid_swoop_dive":
        bank_roll_deg = round((7.2 + 2.4 * breath) * _bank_mult * d, 2)
    elif m == "divine_ascent":
        bank_roll_deg = round((-3.6 - 1.8 * buoy_lag) * _bank_mult * d, 2)
    elif m == "hover_levitate":
        bank_roll_deg = round((2.8 * breath + 1.2 * buoy_lag) * _bank_mult * d, 2)
    else:
        bank_roll_deg = round((5.8 + 2.2 * breath) * _bank_mult * d, 2)

    torso_pitch_deg = round(tilt_deg * 0.72 + spine_tilt * 0.45, 2)
    hip_pitch_deg = round(tilt_deg * 0.48 - 2.6 * buoy_lag * d, 2)
    fvec = _flight_unit_vector(m, d, v)

    return {
        "mode": m,
        "phase": round(p, 4),
        "direction": d,
        "altitude": round(alt, 2),
        # Aerodynamic pitch, organic breathing buoyancy, buoyancy lag & banking dynamics
        "tilt_deg": round(tilt_deg, 2),
        "tilt": round(spine_tilt, 2),
        "head_tilt": round(head_tilt, 2),
        "torso_pitch_deg": torso_pitch_deg,
        "hip_pitch_deg": hip_pitch_deg,
        "bank_roll_deg": bank_roll_deg,
        "bob_dy": round(bob_dy, 2),
        "bob_dx": round(bob_dx, 2),
        "buoyancy_breath": round(breath, 4),
        "buoyancy_lag_dy": buoyancy_lag_dy,
        "flight_vector": (round(fvec[0], 4), round(fvec[1], 4)),
        "micro_drift_dx": round(micro_drift_dx, 2),
        "micro_drift_dy": round(micro_drift_dy, 2),
        "bank_scale_x": bank_scale_x,
        # Character orientation & expression
        "view": v,
        "char_view": v_kin,
        "is_birdseye": is_birdseye,
        "birdseye_foreshorten_y": 0.80 if is_birdseye else 1.0,
        "facing": d,
        "expression": expression,
        # Organic airborne limbs (bent/tucked knees & lagged dangling ankles — never flat-footed)
        "legs": legs_dict,
        "arm_swings": arm_swings,
        "trailing_ankle_sway": round(trailing_ankle_sway, 2),
        "shoulder_balance": round(shoulder_balance, 2),
        # Scarf & garment billow physics (velocity-lagged whip)
        "scarf_phase": round(scarf_phase, 4),
        "scarf_intensity": round(scarf_intensity, 3),
        "scarf_whip_lag": round(scarf_whip_lag, 3),
        "wind_speed": round(wind_speed, 3),
        "hair_sway": round(hair_sway, 2),
        "cloth_sway": round(cloth_sway, 2),
        "pallu_sway": round(pallu_sway, 2),
        "jewel_sway": round(jewel_sway, 2),
        "braid_sway": round(braid_sway, 2),
        "neck_sway": round(neck_sway, 2),
        # Aerodynamic multi-arm flight articulation & smooth banking buoyancy
        "retract_extra_arms": bool(retract_extra_arms),
        "retract_t": round(_clamp(_sanitize_float(retract_t, 1.0), 0.0, 1.0), 3),
        "multi_arm_pose": multi_arm_flight_articulation(
            mode=m,
            phase=p,
            direction=d,
            view=v,
            arm_count=(8 if _resolve_canon_name(canon or "") == "durga" else 4),
            retract_extra_arms=bool(retract_extra_arms),
            retract_t=retract_t,
        ),
        # Altitude-reactive ground shadow
        "shadow_scale": shadow_scale,
        "shadow_opacity": shadow_opacity,
        "shadow_softness": shadow_softness,
    }


# ---------------------------------------------------------------------------
# 2. Warm-Crayon Flight FX SVG (Scarf Ribbons, Cloud Wisps, Slipstreams, Shadow)
# ---------------------------------------------------------------------------


def _build_ribbon_polygon(
    pts: List[Tuple[float, float]],
    half_widths: List[float],
) -> str:
    """Convert a spine polyline + half-width profile into a smooth closed SVG ribbon path."""
    n = len(pts)
    if n < 2:
        return ""
    top_edge: List[Tuple[float, float]] = []
    bot_edge: List[Tuple[float, float]] = []
    for i in range(n):
        x, y = pts[i]
        if i == 0:
            dx = pts[1][0] - x
            dy = pts[1][1] - y
        elif i == n - 1:
            dx = x - pts[i - 1][0]
            dy = y - pts[i - 1][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        mag = math.hypot(dx, dy) or 1.0
        nx = -dy / mag
        ny = dx / mag
        hw = half_widths[i]
        top_edge.append((x + nx * hw, y + ny * hw))
        bot_edge.append((x - nx * hw, y - ny * hw))

    cmds = [f"M {_fmt(top_edge[0][0])} {_fmt(top_edge[0][1])}"]
    for i in range(1, n - 1):
        mx = 0.5 * (top_edge[i][0] + top_edge[i + 1][0])
        my = 0.5 * (top_edge[i][1] + top_edge[i + 1][1])
        cmds.append(f"Q {_fmt(top_edge[i][0])} {_fmt(top_edge[i][1])} {_fmt(mx)} {_fmt(my)}")
    cmds.append(f"L {_fmt(top_edge[-1][0])} {_fmt(top_edge[-1][1])}")
    bot_rev = list(reversed(bot_edge))
    cmds.append(f"L {_fmt(bot_rev[0][0])} {_fmt(bot_rev[0][1])}")
    for i in range(1, n - 1):
        mx = 0.5 * (bot_rev[i][0] + bot_rev[i + 1][0])
        my = 0.5 * (bot_rev[i][1] + bot_rev[i + 1][1])
        cmds.append(f"Q {_fmt(bot_rev[i][0])} {_fmt(bot_rev[i][1])} {_fmt(mx)} {_fmt(my)}")
    cmds.append(f"L {_fmt(bot_rev[-1][0])} {_fmt(bot_rev[-1][1])}")
    cmds.append("Z")
    return " ".join(cmds)


def _polyline_path(pts: List[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    cmds = [f"M {_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
    for i in range(1, len(pts) - 1):
        xc = 0.5 * (pts[i][0] + pts[i + 1][0])
        yc = 0.5 * (pts[i][1] + pts[i + 1][1])
        cmds.append(f"Q {_fmt(pts[i][0])} {_fmt(pts[i][1])} {_fmt(xc)} {_fmt(yc)}")
    cmds.append(f"L {_fmt(pts[-1][0])} {_fmt(pts[-1][1])}")
    return " ".join(cmds)


def _scarf_ribbons_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    scarf_colors: Tuple[str, str, str],
    view: str = "side",
    whip_lag: Optional[float] = None,
    bounds: Optional[Tuple[float, float]] = None,
    canon: Optional[str] = None,
) -> str:
    """Render twin undulating warm-crayon *uttariya* / divine scarf ribbons with velocity-lagged tip whip."""
    d = direction
    s = scale
    v = _norm_view(view)
    _def_sc = (SAFFRON, VERMILION, GOLD_BRIGHT)
    if isinstance(scarf_colors, (list, tuple)) and len(scarf_colors) >= 1:
        _sc_vals = [str(c) if c else _def_sc[i] for i, c in enumerate(scarf_colors[:3])]
        while len(_sc_vals) < 3:
            _sc_vals.append(_def_sc[len(_sc_vals)])
        c_main, c_fold, c_gold = _sc_vals[0], _sc_vals[1], _sc_vals[2]
    else:
        c_main, c_fold, c_gold = _def_sc
    kin = _organic_buoyancy_curve(phase)
    tau = kin["tau"]
    breath_vel = kin["breath_vel"]

    # Velocity-coupled progressive tip whip lag
    mode_vel_map = {
        "hover_levitate": 0.48,
        "divine_ascent": 1.04,
        "soar_glide": 1.28,
        "aerial_bank_turn": 1.38,
        "rapid_swoop_dive": 1.70,
    }
    vel_factor = mode_vel_map.get(mode, 1.20)
    eff_whip_lag = (
        _sanitize_float(whip_lag, 0.55 * vel_factor)
        if whip_lag is not None
        else (0.55 * vel_factor + 0.22 * breath_vel)
    )
    anchor_dy = -2.2 * kin["breath"] * s

    def _emit_ribbon(
        pts: List[Tuple[float, float]],
        hws: List[float],
        fill_col: str,
        op: str,
        stroke_w: float,
        gold_w: float,
        add_zari_fork: bool,
    ) -> None:
        if bounds is not None:
            pts = [_clamp_pt(px, py, bounds, margin=22.0) for (px, py) in pts]
        ribbon_d = _build_ribbon_polygon(pts, hws)
        spine_d = _polyline_path(pts)
        # Soft warm silk shadow fold offset slightly below spine for 2.5D volume
        fold_pts = [_clamp_pt(px, py + 3.2 * s, bounds, margin=20.0) for (px, py) in pts]
        fold_d = _polyline_path(fold_pts)
        parts.append(
            f'<path d="{ribbon_d}" fill="{fill_col}" fill-opacity="{op}" '
            f'stroke="{INK}" stroke-width="{_fmt(stroke_w)}" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<path d="{fold_d}" fill="none" stroke="{c_fold}" '
            f'stroke-width="{_fmt(max(1.2, gold_w * 0.95))}" stroke-linecap="round" opacity="0.44"/>'
        )
        # Central warm zari gold border thread
        parts.append(
            f'<path d="{spine_d}" fill="none" stroke="{c_gold}" '
            f'stroke-width="{_fmt(gold_w)}" stroke-linecap="round" opacity="0.86"/>'
        )
        # Warm-crayon sunlit silk specular highlight
        parts.append(
            f'<path d="{spine_d}" fill="none" stroke="{SOLAR_HALO}" '
            f'stroke-width="{_fmt(1.0 * s)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(14 * s)} {_fmt(9 * s)}" opacity="0.60"/>'
        )
        # Delicate whipping zari tail-fork accent on the trailing tip
        if add_zari_fork and len(pts) >= 4:
            tx1, ty1 = pts[-1]
            tx0, ty0 = pts[-3]
            vx, vy = tx1 - tx0, ty1 - ty0
            vmag = math.hypot(vx, vy) or 1.0
            ux_t, uy_t = vx / vmag, vy / vmag
            nx_t, ny_t = -uy_t, ux_t
            tip_len = 14.0 * s
            tip_spread = 5.5 * s
            whip_flick = math.sin(tau * 2.1 - 2.6 + eff_whip_lag) * 4.5 * s
            f1x = tx1 + ux_t * tip_len + nx_t * (tip_spread + whip_flick)
            f1y = ty1 + uy_t * tip_len + ny_t * (tip_spread + whip_flick)
            f2x = tx1 + ux_t * (tip_len * 0.82) - nx_t * (tip_spread - whip_flick * 0.6)
            f2y = ty1 + uy_t * (tip_len * 0.82) - ny_t * (tip_spread - whip_flick * 0.6)
            parts.append(
                f'<path d="M {_fmt(tx1)} {_fmt(ty1)} L {_fmt(f1x)} {_fmt(f1y)} '
                f'M {_fmt(tx1)} {_fmt(ty1)} L {_fmt(f2x)} {_fmt(f2y)}" '
                f'fill="none" stroke="{c_gold}" stroke-width="{_fmt(2.0 * s)}" '
                f'stroke-linecap="round" opacity="0.88"/>'
            )

    parts: List[str] = [f'<g id="{uid}_scarves">']

    # --- FRONT VIEW: symmetric twin billowing ribbons with velocity-lagged whipping tips ---
    if v == "front":
        parts.append(
            f'<path d="M {_fmt(cx - 34.0 * s)} {_fmt(cy - 18.0 * s + anchor_dy)} '
            f'Q {_fmt(cx)} {_fmt(cy - 44.0 * s + anchor_dy * 1.2)} {_fmt(cx + 34.0 * s)} {_fmt(cy - 18.0 * s + anchor_dy)}" '
            f'fill="none" stroke="{c_main}" stroke-width="{_fmt(11.0 * s)}" '
            f'stroke-linecap="round" opacity="0.82"/>'
            f'<path d="M {_fmt(cx - 34.0 * s)} {_fmt(cy - 18.0 * s + anchor_dy)} '
            f'Q {_fmt(cx)} {_fmt(cy - 44.0 * s + anchor_dy * 1.2)} {_fmt(cx + 34.0 * s)} {_fmt(cy - 18.0 * s + anchor_dy)}" '
            f'fill="none" stroke="{c_gold}" stroke-width="{_fmt(2.2 * s)}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )
        if mode == "hover_levitate":
            # Graceful S-draped buoyant hover scarves (soft downward cascade + upward curl, never rigid wings)
            trails = [
                (-0.74, 0.67, 232.0 * s, 32.0 * s, 14.8 * s, 1.45, 0.0),
                (0.74, 0.67, 232.0 * s, 32.0 * s, 14.8 * s, 1.45, 0.52),
            ]
            anchor_offsets = [(-28.0 * s, -16.0 * s), (28.0 * s, -16.0 * s)]
        elif mode == "divine_ascent":
            trails = [
                (-0.46, 0.89, 262.0 * s, 25.0 * s, 15.0 * s, 1.65, 0.0),
                (0.46, 0.89, 262.0 * s, 25.0 * s, 15.0 * s, 1.65, 0.55),
            ]
            anchor_offsets = [(-24.0 * s, -16.0 * s), (24.0 * s, -16.0 * s)]
        elif mode == "rapid_swoop_dive":
            trails = [
                (-0.62, -0.78, 268.0 * s, 21.0 * s, 14.5 * s, 2.25, 0.0),
                (0.62, -0.78, 268.0 * s, 21.0 * s, 14.5 * s, 2.25, 0.48),
            ]
            anchor_offsets = [(-26.0 * s, -24.0 * s), (26.0 * s, -24.0 * s)]
        elif mode == "aerial_bank_turn":
            trails = [
                (-0.88, -0.30 * d, 252.0 * s, 30.0 * s, 15.0 * s, 1.75, 0.0),
                (0.84, 0.34 * d, 240.0 * s, 27.0 * s, 14.0 * s, 1.85, 0.92),
            ]
            anchor_offsets = [(-26.0 * s, -20.0 * s), (26.0 * s, -20.0 * s)]
        else:  # soar_glide
            trails = [
                (-0.88, -0.34, 256.0 * s, 27.0 * s, 15.0 * s, 1.75, 0.0),
                (0.88, -0.34, 256.0 * s, 27.0 * s, 15.0 * s, 1.75, 0.38),
            ]
            anchor_offsets = [(-26.0 * s, -22.0 * s), (26.0 * s, -22.0 * s)]

        for idx, (ux, uy, length, amp, max_hw, freq, ph_off) in enumerate(trails):
            ax = cx + anchor_offsets[idx][0]
            ay = cy + anchor_offsets[idx][1] + anchor_dy
            mag = math.hypot(ux, uy) or 1.0
            tx, ty = ux / mag, uy / mag
            nx, ny = (-ty, tx) if idx == 0 else (ty, -tx)

            n_pts = 40
            pts: List[Tuple[float, float]] = []
            hws: List[float] = []
            for i in range(n_pts):
                u = i / float(n_pts - 1)
                dist = u * length
                env = (u ** 0.76) * (1.0 - 0.08 * u)
                # Nonlinear progressive phase lag toward trailing tip
                lag_u = (u ** 1.42) * (1.05 + 0.55 * vel_factor)
                ph_u = u * freq * 2.0 * math.pi - tau * 1.65 - lag_u + ph_off
                wave = (
                    0.58 * math.sin(ph_u)
                    + 0.24 * math.sin(ph_u * 2.04 - 0.48)
                    + 0.11 * math.cos(ph_u * 3.12 - 0.85)
                    + 0.07 * math.sin(ph_u * 4.30 - 1.25)
                )
                # Traveling-wave tip-whip curl reacting to upward/downward buoyancy lag
                buoy_drape = (u ** 1.55) * (-14.0 * kin["buoy_lag"] * s)
                whip_curl = (u ** 2.55) * (amp * 0.58) * math.sin(tau * 1.95 - 2.45 + ph_off + eff_whip_lag)
                grace_arc = (
                    (32.0 * s * math.sin(math.pi * u) - 18.0 * s * (u ** 2.1))
                    if mode == "hover_levitate"
                    else (24.0 * s * (u ** 1.8) * (1.0 if mode != "divine_ascent" else -0.6))
                )
                off = env * amp * wave + whip_curl + grace_arc + buoy_drape
                px = ax + tx * dist + nx * off
                py = ay + ty * dist + ny * off
                pts.append((px, py))

                hw = max_hw * (0.46 + 0.54 * math.sin(math.pi * (0.15 + 0.72 * u))) * (1.0 - 0.58 * (u ** 2.3))
                hws.append(max(1.8 * s, hw))

            _emit_ribbon(pts, hws, c_main if idx == 0 else c_fold, "0.88", 1.8 * s, 2.3 * s, add_zari_fork=True)

        parts.append("</g>")
        return "".join(parts)

    # --- 3/4 VIEW: depth-layered trailing ribbons streaming diagonally back-and-away with tip whip ---
    _cname_sc = _resolve_canon_name(canon) if canon else ""
    _weapon_clear_devi = (_cname_sc in MULTI_ARM_DEITIES and _cname_sc in SARI_PALLU_WEARERS)
    if v == "3/4":
        if _weapon_clear_devi and mode in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
            # Route Durga / multi-arm Devi crimson-gold uttariya cleanly behind waist/lower-shoulder plane
            # along a lower sweeping corridor so it NEVER overlaps her upper multi-arm weapon cluster!
            trails = [
                (-0.96 * d, 0.24, 242.0 * s, 13.5 * s, 11.8 * s, 1.95, 0.0),
                (-0.90 * d, 0.38, 198.0 * s, 11.0 * s, 8.8 * s, 2.15, 1.60),
            ]
            anchor_offsets = [(-26.0 * d * s, 44.0 * s), (-16.0 * d * s, 56.0 * s)]
        elif mode == "hover_levitate":
            trails = [
                (-0.88 * d, -0.26, 232.0 * s, 27.0 * s, 14.5 * s, 1.35, 0.0),
                (-0.76 * d, 0.24, 192.0 * s, 22.0 * s, 11.0 * s, 1.45, 1.65),
            ]
            anchor_offsets = [(-16.0 * d * s, -16.0 * s), (12.0 * d * s, -12.0 * s)]
        elif mode == "divine_ascent":
            trails = [
                (-0.56 * d, 0.83, 272.0 * s, 26.0 * s, 15.0 * s, 1.65, 0.0),
                (-0.26 * d, 0.96, 232.0 * s, 22.0 * s, 11.5 * s, 1.75, 2.05),
            ]
            anchor_offsets = [(-18.0 * d * s, -12.0 * s), (12.0 * d * s, -10.0 * s)]
        elif mode == "rapid_swoop_dive":
            trails = [
                (-0.72 * d, -0.69, 302.0 * s, 20.0 * s, 15.0 * s, 2.35, 0.0),
                (-0.80 * d, -0.58, 242.0 * s, 16.0 * s, 11.0 * s, 2.55, 1.55),
            ]
            anchor_offsets = [(-10.0 * d * s, -14.0 * s), (10.0 * d * s, -8.0 * s)]
        elif mode == "aerial_bank_turn":
            trails = [
                (-0.86 * d, -0.38, 288.0 * s, 32.0 * s, 15.5 * s, 1.80, 0.0),
                (-0.78 * d, 0.16, 228.0 * s, 25.0 * s, 11.5 * s, 1.95, 1.85),
            ]
            anchor_offsets = [(-12.0 * d * s, -14.0 * s), (10.0 * d * s, -6.0 * s)]
        else:  # soar_glide
            trails = [
                (-0.86 * d, -0.32, 292.0 * s, 25.0 * s, 15.5 * s, 1.85, 0.0),
                (-0.92 * d, -0.14, 232.0 * s, 20.0 * s, 11.5 * s, 2.05, 1.65),
            ]
            anchor_offsets = [(-14.0 * d * s, -14.0 * s), (12.0 * d * s, -10.0 * s)]

        for idx, (ux, uy, length, amp, max_hw, freq, ph_off) in enumerate(trails):
            ax = cx + anchor_offsets[idx][0]
            ay = cy + anchor_offsets[idx][1] + anchor_dy
            mag = math.hypot(ux, uy) or 1.0
            tx, ty = ux / mag, uy / mag
            nx, ny = -ty, tx

            n_pts = 40
            pts = []
            hws = []
            depth_taper = 0.74 if idx == 1 else 0.62
            for i in range(n_pts):
                u = i / float(n_pts - 1)
                dist = u * length
                env = (u ** 0.78) * (1.0 - 0.12 * u)
                lag_u = (u ** 1.44) * (1.10 + 0.58 * vel_factor)
                ph_u = u * freq * 2.0 * math.pi - tau * 1.68 - lag_u + ph_off
                wave = (
                    0.58 * math.sin(ph_u)
                    + 0.24 * math.sin(ph_u * 2.06 - 0.45)
                    + 0.11 * math.cos(ph_u * 3.10 - 0.90)
                    + 0.07 * math.sin(ph_u * 4.35 - 1.20)
                )
                buoy_drape = (u ** 1.60) * (-12.5 * kin["buoy_lag"] * s)
                whip_curl = (u ** 2.55) * (amp * 0.60) * math.sin(tau * 1.98 - 2.40 + ph_off + eff_whip_lag)
                if _weapon_clear_devi and mode in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
                    arc_bend = (-10.0 * s * (u ** 1.8)) if idx == 0 else (-6.0 * s * (u ** 1.8))
                    off = env * amp * wave + whip_curl * 0.72 + buoy_drape * 0.65 + arc_bend
                    px = ax + tx * dist + nx * off
                    py = max(ay - 5.0 * s, ay + ty * dist + ny * off)
                else:
                    arc_bend = (46.0 * s * (u ** 1.95)) if mode == "aerial_bank_turn" else (16.0 * s * (u ** 1.9))
                    off = env * amp * wave + whip_curl + buoy_drape + arc_bend * (1.0 if idx == 0 else -0.55)
                    px = ax + tx * dist + nx * off
                    py = ay + ty * dist + ny * off
                pts.append((px, py))

                hw = (
                    max_hw
                    * (0.48 + 0.52 * math.sin(math.pi * (0.14 + 0.70 * u)))
                    * (1.0 - depth_taper * (u ** 2.1))
                )
                hws.append(max(1.7 * s, hw))

            _emit_ribbon(
                pts,
                hws,
                c_main if idx == 0 else c_fold,
                "0.92" if idx == 0 else "0.74",
                (1.8 if idx == 0 else 1.4) * s,
                (2.3 if idx == 0 else 1.8) * s,
                add_zari_fork=(idx == 0),
            )

        parts.append("</g>")
        return "".join(parts)

    # --- SIDE VIEW: canonical profile ribbons enhanced with velocity-lagged tip whip ---
    if _weapon_clear_devi and mode in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
        # Route multi-arm Devi uttariya cleanly behind waist/lower-shoulder plane, strictly below upper weapons
        trails = [
            (-0.96 * d, 0.22, 240.0 * s, 13.0 * s, 11.5 * s, 1.95, 0.0),
            (-0.90 * d, 0.36, 196.0 * s, 10.5 * s, 8.6 * s, 2.15, 1.75),
        ]
        anchor_offsets = [(-28.0 * d * s, 38.0 * s), (-18.0 * d * s, 50.0 * s)]
    elif mode == "hover_levitate":
        trails = [
            (-1.0 * d, -0.18, 218.0 * s, 27.0 * s, 14.0 * s, 1.35, 0.0),
            (-0.82 * d, 0.14, 182.0 * s, 23.0 * s, 12.0 * s, 1.25, 1.85),
        ]
        anchor_offsets = [(-14.0 * d * s, -12.0 * s), (-6.0 * d * s, -4.0 * s)]
    elif mode == "divine_ascent":
        trails = [
            (-0.42 * d, 0.92, 262.0 * s, 27.0 * s, 15.0 * s, 1.65, 0.0),
            (0.38 * d, 0.94, 242.0 * s, 25.0 * s, 13.0 * s, 1.55, 2.25),
        ]
        anchor_offsets = [(-16.0 * d * s, -8.0 * s), (16.0 * d * s, -6.0 * s)]
    elif mode == "rapid_swoop_dive":
        trails = [
            (-0.78 * d, -0.62, 298.0 * s, 19.0 * s, 15.0 * s, 2.35, 0.0),
            (-0.84 * d, -0.52, 248.0 * s, 16.0 * s, 12.0 * s, 2.55, 1.65),
        ]
        anchor_offsets = [(-4.0 * d * s, -6.0 * s), (-18.0 * d * s, 10.0 * s)]
    elif mode == "aerial_bank_turn":
        trails = [
            (-0.92 * d, -0.28, 282.0 * s, 33.0 * s, 15.5 * s, 1.80, 0.0),
            (-0.86 * d, 0.24, 236.0 * s, 27.0 * s, 12.5 * s, 1.95, 1.95),
        ]
        anchor_offsets = [(-4.0 * d * s, -10.0 * s), (-16.0 * d * s, 6.0 * s)]
    else:  # soar_glide
        trails = [
            (-0.98 * d, -0.10, 292.0 * s, 25.0 * s, 15.5 * s, 1.85, 0.0),
            (-0.96 * d, 0.12, 242.0 * s, 21.0 * s, 12.5 * s, 2.05, 1.75),
        ]
        anchor_offsets = [(-4.0 * d * s, -10.0 * s), (-16.0 * d * s, 8.0 * s)]

    for idx, (ux, uy, length, amp, max_hw, freq, ph_off) in enumerate(trails):
        ax = cx + anchor_offsets[idx][0]
        ay = cy + anchor_offsets[idx][1] + anchor_dy
        mag = math.hypot(ux, uy) or 1.0
        tx, ty = ux / mag, uy / mag
        nx, ny = -ty, tx

        n_pts = 40
        pts = []
        hws = []
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            dist = u * length
            env = (u ** 0.78) * (1.0 - 0.10 * u)
            lag_u = (u ** 1.45) * (1.12 + 0.60 * vel_factor)
            ph_u = u * freq * 2.0 * math.pi - tau * 1.68 - lag_u + ph_off
            wave = (
                0.58 * math.sin(ph_u)
                + 0.24 * math.sin(ph_u * 2.05 - 0.46)
                + 0.11 * math.cos(ph_u * 3.14 - 0.88)
                + 0.07 * math.sin(ph_u * 4.35 - 1.22)
            )
            buoy_drape = (u ** 1.58) * (-13.0 * kin["buoy_lag"] * s)
            whip_curl = (u ** 2.55) * (amp * 0.62) * math.sin(tau * 1.98 - 2.42 + ph_off + eff_whip_lag)
            if _weapon_clear_devi and mode in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
                arc_bend = (-8.0 * s * (u ** 1.8)) if idx == 0 else (-5.0 * s * (u ** 1.8))
                off = env * amp * wave + whip_curl * 0.72 + buoy_drape * 0.65 + arc_bend
                px = ax + tx * dist + nx * off
                py = max(ay - 5.0 * s, ay + ty * dist + ny * off)
            else:
                arc_bend = (48.0 * s * (u ** 1.95)) if mode == "aerial_bank_turn" else 0.0
                off = env * amp * wave + whip_curl + buoy_drape + arc_bend * (1.0 if idx == 0 else -0.6)
                px = ax + tx * dist + nx * off
                py = ay + ty * dist + ny * off
            pts.append((px, py))

            hw = max_hw * (0.48 + 0.52 * math.sin(math.pi * (0.15 + 0.72 * u))) * (1.0 - 0.58 * (u ** 2.3))
            hws.append(max(1.8 * s, hw))

        _emit_ribbon(
            pts,
            hws,
            c_main if idx == 0 else c_fold,
            "0.90" if idx == 0 else "0.80",
            1.8 * s,
            2.4 * s,
            add_zari_fork=(idx == 0),
        )

    parts.append("</g>")
    return "".join(parts)


def _wind_slipstreams_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    view: str = "side",
    bounds: Optional[Tuple[float, float]] = None,
) -> str:
    """Render golden wind-stream slipstream ribbons & velocity air arcs around the flyer."""
    d = direction
    s = scale
    v = _norm_view(view)
    tau = 2.0 * math.pi * phase
    parts: List[str] = [f'<g id="{uid}_slipstreams">']

    # --- FRONT VIEW: radial wind-stream lines radiating outward from behind the flyer ---
    if v == "front":
        if mode == "hover_levitate":
            # Concentric levitation ripples below + soft radial golden aura streaks
            for i in range(3):
                prog = (phase + i / 3.0) % 1.0
                rx = (64.0 + 82.0 * prog) * s
                ry = (14.0 + 18.0 * prog) * s
                ry_pos = cy + (148.0 + 36.0 * prog) * s
                op = max(0.08, (1.0 - prog) * 0.64)
                col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
                parts.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ry_pos)}" '
                    f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="none" '
                    f'stroke="{col}" stroke-width="{_fmt((2.8 - 1.2 * prog) * s)}" '
                    f'stroke-dasharray="{_fmt(22 * s)} {_fmt(10 * s)}" opacity="{_fmt(op)}"/>'
                )
            n_rays = 12
            for i in range(n_rays):
                ang = (2.0 * math.pi * i / n_rays) + 0.14 * math.sin(tau)
                r0 = (96.0 + 10.0 * math.sin(tau + i)) * s
                r1 = (195.0 + 24.0 * (i % 2)) * s
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.78
                x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1 * 0.78
                col = SOLAR_HALO if i % 2 == 0 else AURA_CREAM
                parts.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{col}" stroke-width="{_fmt(2.0 * s)}" stroke-linecap="round" opacity="0.46"/>'
                )
        elif mode == "divine_ascent":
            # Symmetric rising golden updrafts + upward-fanning radial wind-stream lines
            for i in range(6):
                side_s = -1.0 if i < 3 else 1.0
                rank = (i % 3) + 1
                x_off = side_s * (38.0 + rank * 38.0) * s
                y_start = cy + (205.0 - 18.0 * rank) * s
                y_end = cy - (165.0 + 18.0 * (rank % 2)) * s
                pts: List[Tuple[float, float]] = []
                for k in range(10):
                    u = k / 9.0
                    fan_x = x_off * (1.0 + 0.25 * u)
                    px = cx + fan_x + math.sin(u * 2.2 * math.pi - tau + i) * 10.0 * s
                    py = y_start + (y_end - y_start) * u
                    pts.append((px, py))
                col = DIVINE_AMBER if i % 2 == 0 else SOLAR_HALO
                sw = (2.8 if rank <= 2 else 1.8) * s
                parts.append(
                    f'<path d="{_polyline_path(pts)}" fill="none" stroke="{col}" '
                    f'stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                    f'stroke-dasharray="{_fmt(46 * s)} {_fmt(16 * s)}" opacity="0.68"/>'
                )
        elif mode == "rapid_swoop_dive":
            # High-velocity radial dive rush lines + warm-ivory shoulder compression halo
            n_rays = 18
            for i in range(n_rays):
                ang = (2.0 * math.pi * i / n_rays) + 0.06 * math.sin(tau)
                r0 = (78.0 + 14.0 * ((i + 1) % 2)) * s
                r1 = (310.0 + 45.0 * (i % 3)) * s
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.72
                x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1 * 0.72
                col = GOLD_BRIGHT if i % 2 == 0 else SAFFRON
                sw = (3.2 if i % 3 == 0 else 2.0) * s
                parts.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" opacity="0.68"/>'
                )
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 12.0 * s)}" '
                f'rx="{_fmt(105.0 * s)}" ry="{_fmt(54.0 * s)}" fill="none" '
                f'stroke="{SOLAR_HALO}" stroke-width="{_fmt(3.0 * s)}" '
                f'stroke-dasharray="{_fmt(32 * s)} {_fmt(14 * s)}" opacity="0.64"/>'
            )
        elif mode == "aerial_bank_turn":
            # Curved swirling radial bank wind-stream arcs around the flyer
            n_rays = 14
            for i in range(n_rays):
                ang = (2.0 * math.pi * i / n_rays)
                r0 = 88.0 * s
                r1 = (275.0 + 30.0 * (i % 2)) * s
                rm = 0.5 * (r0 + r1)
                swirl = 0.24 * d
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.74
                xm, ym = cx + math.cos(ang + swirl) * rm, cy + math.sin(ang + swirl) * rm * 0.74
                x1, y1 = cx + math.cos(ang + swirl * 1.45) * r1, cy + math.sin(ang + swirl * 1.45) * r1 * 0.74
                col = GOLD_BRIGHT if i % 2 == 0 else BUTTER_CREAM
                sw = (2.8 if i % 2 == 0 else 1.8) * s
                parts.append(
                    f'<path d="M {_fmt(x0)} {_fmt(y0)} Q {_fmt(xm)} {_fmt(ym)} {_fmt(x1)} {_fmt(y1)}" '
                    f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                    f'stroke-linecap="round" opacity="0.66"/>'
                )
        else:  # soar_glide
            # Crisp symmetric radial wind-stream lines rushing past shoulders toward camera
            n_rays = 16
            for i in range(n_rays):
                ang = (2.0 * math.pi * i / n_rays) + 0.05 * math.cos(tau)
                prog = (phase + (i % 4) * 0.25) % 1.0
                r0 = (86.0 + 22.0 * prog) * s
                r1 = (270.0 + 48.0 * (i % 2) + 28.0 * prog) * s
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0 * 0.72
                x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1 * 0.72
                col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
                sw = (2.9 if i % 3 == 0 else 1.9) * s
                parts.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                    f'stroke-dasharray="{_fmt(54 * s)} {_fmt(16 * s)}" opacity="0.64"/>'
                )

        parts.append("</g>")
        return "".join(parts)

    # --- 3/4 VIEW: diagonal perspective wind-stream slipstreams streaming back-and-away ---
    if v == "3/4":
        if mode == "hover_levitate":
            for i in range(3):
                prog = (phase + i / 3.0) % 1.0
                rx = (60.0 + 76.0 * prog) * s
                ry = (15.0 + 18.0 * prog) * s
                ry_pos = cy + (146.0 + 36.0 * prog) * s
                op = max(0.08, (1.0 - prog) * 0.62)
                col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
                parts.append(
                    f'<ellipse cx="{_fmt(cx - 8.0 * d * s)}" cy="{_fmt(ry_pos)}" '
                    f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="none" '
                    f'stroke="{col}" stroke-width="{_fmt((2.7 - 1.1 * prog) * s)}" '
                    f'stroke-dasharray="{_fmt(22 * s)} {_fmt(10 * s)}" opacity="{_fmt(op)}"/>'
                )
        elif mode == "divine_ascent":
            for i in range(5):
                x_off = (-92.0 + i * 46.0) * s
                y_start = cy + (205.0 - 20.0 * (i % 2)) * s
                y_end = cy - (158.0 + 18.0 * ((i + 1) % 2)) * s
                pts = []
                for k in range(10):
                    u = k / 9.0
                    px = cx + x_off - 32.0 * d * s * u + math.sin(u * 2.4 * math.pi - tau + i * 1.1) * 13.0 * s
                    py = y_start + (y_end - y_start) * u
                    pts.append((px, py))
                col = DIVINE_AMBER if i % 2 == 0 else SOLAR_HALO
                sw = (2.9 if i in (1, 2, 3) else 1.8) * s
                parts.append(
                    f'<path d="{_polyline_path(pts)}" fill="none" stroke="{col}" '
                    f'stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                    f'stroke-dasharray="{_fmt(48 * s)} {_fmt(18 * s)}" opacity="0.68"/>'
                )
        elif mode == "rapid_swoop_dive":
            for i in range(6):
                lat = (-84.0 + i * 34.0) * s
                sx = cx + (120.0 * d - lat * 0.32) * s
                sy = cy + (92.0 + lat * 0.50) * s
                ex = cx - (255.0 * d + lat * 0.18) * s
                ey = cy - (185.0 - lat * 0.34) * s
                mx = 0.5 * (sx + ex) + 12.0 * s * math.sin(tau + i)
                my = 0.5 * (sy + ey) - 9.0 * s * math.cos(tau + i)
                col = GOLD_BRIGHT if i % 2 == 0 else SAFFRON
                sw = (3.3 if i in (2, 3) else 1.9) * s
                parts.append(
                    f'<path d="M {_fmt(sx)} {_fmt(sy)} Q {_fmt(mx)} {_fmt(my)} {_fmt(ex)} {_fmt(ey)}" '
                    f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                    f'stroke-linecap="round" opacity="0.72"/>'
                )
        elif mode == "aerial_bank_turn":
            # Sweeping curved centripetal banking-turn arc ribbons + warm-gold slipstream wisps
            for i in range(6):
                r_off = (-86.0 + i * 34.0) * s
                x0 = cx + (122.0 * d) * s
                y0 = cy + (-54.0 + r_off * 0.58) * s
                x1 = cx - (28.0 * d) * s
                y1 = cy + (68.0 + r_off * 0.86) * s
                x2 = cx - (285.0 * d) * s
                y2 = cy + (-88.0 + r_off * 0.40 + 16.0 * math.sin(tau * 1.4 + i)) * s
                col = GOLD_BRIGHT if i % 2 == 0 else PARCHMENT_GOLD
                sw = (3.4 if i in (1, 2, 3, 4) else 2.1) * s
                parts.append(
                    f'<path d="M {_fmt(x0)} {_fmt(y0)} Q {_fmt(x1)} {_fmt(y1)} {_fmt(x2)} {_fmt(y2)}" '
                    f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                    f'stroke-linecap="round" stroke-dasharray="{_fmt(64 * s)} {_fmt(14 * s)}" opacity="0.78"/>'
                )
        else:  # soar_glide (diagonal 3/4 slipstreams converging softly back-and-away)
            for i in range(6):
                y_off = (-88.0 + i * 36.0) * s
                x_lead = cx + (105.0 - 14.0 * abs(i - 2.5)) * d * s
                y_lead = cy + y_off + 24.0 * s
                x_tail = cx - (270.0 + 20.0 * (i % 2)) * d * s
                y_tail = cy + y_off * 0.68 - 58.0 * s
                pts = []
                for k in range(10):
                    u = k / 9.0
                    px = x_lead + (x_tail - x_lead) * u
                    py = y_lead + (y_tail - y_lead) * u + math.sin(u * 2.2 * math.pi - tau * 1.4 + i) * 9.5 * s
                    pts.append((px, py))
                col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
                sw = (2.9 if i in (1, 2, 3, 4) else 1.7) * s
                parts.append(
                    f'<path d="{_polyline_path(pts)}" fill="none" stroke="{col}" '
                    f'stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                    f'stroke-dasharray="{_fmt(58 * s)} {_fmt(16 * s)}" opacity="0.66"/>'
                )

        parts.append("</g>")
        return "".join(parts)

    # --- SIDE VIEW (v24.0.0 canonical profile slipstreams, preserved 100%) ---
    if mode == "hover_levitate":
        # Concentric warm-gold levitation ripples beneath dangling feet
        for i in range(3):
            prog = (phase + i / 3.0) % 1.0
            rx = (58.0 + 78.0 * prog) * s
            ry = (14.0 + 18.0 * prog) * s
            ry_pos = cy + (148.0 + 38.0 * prog) * s
            op = max(0.08, (1.0 - prog) * 0.62)
            col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ry_pos)}" '
                f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="none" '
                f'stroke="{col}" stroke-width="{_fmt((2.8 - 1.2 * prog) * s)}" '
                f'stroke-dasharray="{_fmt(22 * s)} {_fmt(10 * s)}" opacity="{_fmt(op)}"/>'
            )
    elif mode == "divine_ascent":
        # Sweeping helical warm-gold & warm-parchment updraft ribbons spiraling gracefully around the ascender
        for i in range(5):
            side_s = -1.0 if i % 2 == 0 else 1.0
            rad_base = (52.0 + i * 26.0) * s
            y_start = cy + (215.0 - 22.0 * (i % 2)) * s
            y_end = cy - (168.0 + 18.0 * ((i + 1) % 2)) * s
            pts = []
            for k in range(14):
                u = k / 13.0
                taper_rad = rad_base * (1.22 - 0.42 * u)
                px = cx + side_s * taper_rad * math.cos(u * 1.45 * math.pi - tau * 1.2 + i * 0.85)
                py = y_start + (y_end - y_start) * u
                pts.append(_clamp_pt(px, py, bounds, margin=20.0))
            col = GOLD_BRIGHT if i % 2 == 0 else DIVINE_AMBER
            sw = (3.2 if i in (1, 2, 3) else 2.0) * s
            parts.append(
                f'<path d="{_polyline_path(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                f'stroke-dasharray="{_fmt(54 * s)} {_fmt(16 * s)}" opacity="0.76"/>'
            )
    elif mode == "rapid_swoop_dive":
        # High-velocity diagonal dive slipstreams + shoulder air-compression chevron
        for i in range(6):
            lat = (-88.0 + i * 36.0) * s
            sx = cx + (135.0 * d - lat * 0.35) * s
            sy = cy + (95.0 + lat * 0.55) * s
            ex = cx - (250.0 * d + lat * 0.25) * s
            ey = cy - (195.0 - lat * 0.48) * s
            mx = 0.5 * (sx + ex) + 14.0 * s * math.sin(tau + i)
            my = 0.5 * (sy + ey) - 10.0 * s * math.cos(tau + i)
            col = GOLD_BRIGHT if i % 2 == 0 else SAFFRON
            sw = (3.4 if i in (2, 3) else 2.0) * s
            parts.append(
                f'<path d="M {_fmt(sx)} {_fmt(sy)} Q {_fmt(mx)} {_fmt(my)} {_fmt(ex)} {_fmt(ey)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                f'stroke-linecap="round" opacity="0.72"/>'
            )
        # Subtle warm-ivory bow wave arc ahead of diving shoulders
        bx = cx + 62.0 * d * s
        by = cy + 38.0 * s
        parts.append(
            f'<path d="M {_fmt(bx - 36 * d * s)} {_fmt(by - 58 * s)} '
            f'Q {_fmt(bx + 26 * d * s)} {_fmt(by + 10 * s)} '
            f'{_fmt(bx - 48 * d * s)} {_fmt(by + 48 * s)}" '
            f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(3.2 * s)}" '
            f'stroke-linecap="round" opacity="0.70"/>'
        )
    elif mode == "aerial_bank_turn":
        # Sweeping centripetal curved slipstream trails hugging the banking turn
        for i in range(5):
            r_off = (-76.0 + i * 38.0) * s
            x0 = cx + (115.0 * d) * s
            y0 = cy + (-65.0 + r_off * 0.65) * s
            x1 = cx - (45.0 * d) * s
            y1 = cy + (48.0 + r_off * 0.85) * s
            x2 = cx - (255.0 * d) * s
            y2 = cy + (-42.0 + r_off * 0.55 + 16.0 * math.sin(tau + i)) * s
            col = GOLD_BRIGHT if i % 2 == 0 else BUTTER_CREAM
            sw = (3.0 if i in (1, 2, 3) else 1.8) * s
            parts.append(
                f'<path d="M {_fmt(x0)} {_fmt(y0)} Q {_fmt(x1)} {_fmt(y1)} {_fmt(x2)} {_fmt(y2)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                f'stroke-linecap="round" opacity="0.68"/>'
            )
    else:  # soar_glide
        # Horizontal undulating golden wind-stream ribbons streaming past shoulders & feet
        for i in range(5):
            y_off = (-86.0 + i * 44.0) * s
            x_lead = cx + (110.0 - 18.0 * abs(i - 2)) * d * s
            x_tail = cx - (275.0 + 24.0 * (i % 2)) * d * s
            pts = []
            for k in range(10):
                u = k / 9.0
                px = x_lead + (x_tail - x_lead) * u
                py = cy + y_off + math.sin(u * 2.2 * math.pi - tau * 1.4 + i * 0.9) * 11.0 * s
                pts.append((px, py))
            col = GOLD_BRIGHT if i % 2 == 0 else SOLAR_HALO
            sw = (3.0 if i in (1, 2, 3) else 1.8) * s
            parts.append(
                f'<path d="{_polyline_path(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{_fmt(sw)}" stroke-linecap="round" '
                f'stroke-dasharray="{_fmt(62 * s)} {_fmt(16 * s)}" opacity="0.66"/>'
            )

    # Delicate secondary golden warm-crayon slipstream highlight filaments
    if mode != "hover_levitate":
        for j in range(3):
            y_off = (-64.0 + j * 64.0) * s
            x_lead = cx + (96.0 - 16.0 * j) * d * s
            x_tail = cx - (240.0 + 30.0 * j) * d * s
            if mode == "divine_ascent":
                fx0 = cx + (-68.0 + j * 68.0) * s
                fy0 = cy + (185.0 - j * 16.0) * s
                fy1 = cy - (135.0 + j * 14.0) * s
                mx = fx0 + math.sin(tau * 1.4 + j * 1.3) * 14.0 * s
                my = 0.5 * (fy0 + fy1)
                parts.append(
                    f'<path d="M {_fmt(fx0)} {_fmt(fy0)} Q {_fmt(mx)} {_fmt(my)} {_fmt(fx0)} {_fmt(fy1)}" '
                    f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.35 * s)}" '
                    f'stroke-linecap="round" stroke-dasharray="{_fmt(28 * s)} {_fmt(18 * s)}" opacity="0.52"/>'
                )
            elif mode == "rapid_swoop_dive":
                sx_f = cx + (115.0 * d + (j - 1) * 34.0) * s
                sy_f = cy + (78.0 + (j - 1) * 32.0) * s
                ex_f = cx - (225.0 * d - (j - 1) * 28.0) * s
                ey_f = cy - (170.0 - (j - 1) * 28.0) * s
                parts.append(
                    f'<line x1="{_fmt(sx_f)}" y1="{_fmt(sy_f)}" x2="{_fmt(ex_f)}" y2="{_fmt(ey_f)}" '
                    f'stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.4 * s)}" stroke-linecap="round" '
                    f'stroke-dasharray="{_fmt(34 * s)} {_fmt(14 * s)}" opacity="0.54"/>'
                )
            else:
                my = cy + y_off + math.sin(tau * 1.5 + j * 1.2) * 10.0 * s
                parts.append(
                    f'<path d="M {_fmt(x_lead)} {_fmt(cy + y_off)} '
                    f'Q {_fmt(0.5 * (x_lead + x_tail))} {_fmt(my)} {_fmt(x_tail)} {_fmt(cy + y_off - 8.0 * s)}" '
                    f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.35 * s)}" '
                    f'stroke-linecap="round" stroke-dasharray="{_fmt(32 * s)} {_fmt(16 * s)}" opacity="0.50"/>'
                )

    # Warm-parchment & temple-gold painterly cloud slipstream ribbons + curling eddies
    # (gives every flight mode weightless, cinematic airflow with zero border clipping)
    n_stream = 3 if mode == "hover_levitate" else 4
    for si in range(n_stream):
        prog = (phase + si * 0.25) % 1.0
        col_rib = IVORY if (si % 2 == 0) else PARCHMENT_GOLD
        col_edge = GOLD_BRIGHT if (si % 2 == 0) else SOLAR_HALO
        s_pts: List[Tuple[float, float]] = []
        s_hws: List[float] = []
        n_seg = 18
        if v == "front":
            side_sign = -1.0 if (si % 2 == 0) else 1.0
            rank = (si // 2) + 1
            for k in range(n_seg):
                u = k / float(n_seg - 1)
                ang = (0.35 + 0.55 * rank) * side_sign + u * 0.55 * side_sign
                if mode == "divine_ascent":
                    px = cx + side_sign * (56.0 + rank * 44.0 + u * 48.0) * s + math.sin(u * 2.5 * math.pi - tau + si) * 11.0 * s
                    py = cy + (150.0 - u * 290.0 - prog * 28.0) * s
                elif mode == "rapid_swoop_dive":
                    px = cx + side_sign * (48.0 + rank * 36.0 + u * 125.0) * s
                    py = cy + (-20.0 - u * 165.0 + math.sin(u * 2.4 * math.pi - tau + si) * 9.0) * s
                else:
                    rad = (78.0 + rank * 26.0 + u * 165.0) * s
                    px = cx + math.sin(ang) * rad * 1.25
                    py = cy + math.cos(ang) * rad * 0.52 + math.sin(u * 2.2 * math.pi - tau + si) * 10.0 * s
                s_pts.append(_clamp_pt(px, py, bounds, margin=22.0))
                s_hws.append(max(0.7 * s, (4.8 - 0.7 * rank) * s * math.sin(math.pi * u)))
        else:
            lat = (-82.0 + si * 54.0) * s
            if mode == "divine_ascent":
                x0 = cx + lat * 1.05
                y0 = cy + (175.0 - 18.0 * (si % 2)) * s
                x1 = cx + lat * 1.25 - (28.0 * d if v == "3/4" else 0.0) * s
                y1 = cy - (155.0 + 16.0 * (si % 2)) * s
            elif mode == "rapid_swoop_dive":
                x0 = cx + (115.0 * d - lat * 0.25) * s
                y0 = cy + (78.0 + lat * 0.45) * s
                x1 = cx - (250.0 * d + lat * 0.20) * s
                y1 = cy - (170.0 - lat * 0.35) * s
            elif mode == "aerial_bank_turn":
                x0 = cx + (96.0 * d) * s
                y0 = cy + (-44.0 + lat * 0.65) * s
                x1 = cx - (248.0 * d) * s
                y1 = cy + (-56.0 + lat * 0.55) * s
            else:
                y_slope = -46.0 if v == "3/4" else 0.0
                x0 = cx + (95.0 - 14.0 * si) * d * s
                y0 = cy + lat * 0.85 + 16.0 * s
                x1 = cx - (255.0 + 20.0 * (si % 2)) * d * s
                y1 = cy + lat * 0.70 + y_slope * s
            for k in range(n_seg):
                u = k / float(n_seg - 1)
                arch = (32.0 * s * math.sin(math.pi * u)) if mode == "aerial_bank_turn" else 0.0
                wave = math.sin(u * 2.3 * math.pi - tau * 1.45 + si * 1.25) * (9.5 if mode != "hover_levitate" else 6.0) * s
                px = x0 + (x1 - x0) * u
                py = y0 + (y1 - y0) * u + wave + arch
                s_pts.append(_clamp_pt(px, py, bounds, margin=22.0))
                s_hws.append(max(0.7 * s, (5.2 - 0.5 * si) * s * math.sin(math.pi * u)))

        rib_d = _build_ribbon_polygon(s_pts, s_hws)
        sp_d = _polyline_path(s_pts)
        parts.append(
            f'<path d="{rib_d}" fill="{col_rib}" fill-opacity="0.56" stroke="none"/>'
            f'<path d="{sp_d}" fill="none" stroke="{col_edge}" stroke-width="{_fmt(1.85 * s)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(36 * s)} {_fmt(14 * s)}" opacity="0.76"/>'
        )
        # Soft curling cloud eddy at the trailing end of alternate slipstream ribbons
        if si % 2 == 0 and len(s_pts) >= 4:
            tx1, ty1 = s_pts[-1]
            tx0, ty0 = s_pts[-3]
            vm = math.hypot(tx1 - tx0, ty1 - ty0) or 1.0
            ux_e, uy_e = (tx1 - tx0) / vm, (ty1 - ty0) / vm
            nx_e, ny_e = -uy_e, ux_e
            es = 1.0 if si == 0 else -1.0
            er = 13.0 * s
            e1 = _clamp_pt(tx1 + ux_e * er * 1.2 + nx_e * er * 0.9 * es, ty1 + uy_e * er * 1.2 + ny_e * er * 0.9 * es, bounds, margin=18.0)
            e2 = _clamp_pt(tx1 + ux_e * er * 0.3 + nx_e * er * 1.6 * es, ty1 + uy_e * er * 0.3 + ny_e * er * 1.6 * es, bounds, margin=18.0)
            e3 = _clamp_pt(tx1 + ux_e * er * 0.8 + nx_e * er * 0.85 * es, ty1 + uy_e * er * 0.8 + ny_e * er * 0.85 * es, bounds, margin=18.0)
            parts.append(
                f'<path d="M {_fmt(tx1)} {_fmt(ty1)} C {_fmt(e1[0])} {_fmt(e1[1])} {_fmt(e2[0])} {_fmt(e2[1])} {_fmt(e3[0])} {_fmt(e3[1])}" '
                f'fill="none" stroke="{PARCHMENT}" stroke-width="{_fmt(2.0 * s)}" '
                f'stroke-linecap="round" opacity="0.68"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def _cloud_wisps_and_motes_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    view: str = "side",
) -> str:
    """Render soft warm-crayon cloud wisps and rising golden divine motes."""
    d = direction
    s = scale
    v = _norm_view(view)
    tau = 2.0 * math.pi * phase
    parts: List[str] = [f'<g id="{uid}_wisps_motes">']

    # Soft warm-crayon cloud wisps trailing/cushioning the flyer
    if v == "front":
        # Symmetric framing cloud wisps flanking the approaching flyer
        wisp_specs = [
            (-215.0, 128.0, 68.0, 19.0, 0.70),
            (215.0, 128.0, 68.0, 19.0, 0.70),
            (-155.0, 182.0, 56.0, 15.0, 0.58),
            (155.0, 182.0, 56.0, 15.0, 0.58),
        ]
        if mode == "divine_ascent":
            wisp_specs = [
                (-168.0, 174.0, 72.0, 20.0, 0.74),
                (168.0, 174.0, 72.0, 20.0, 0.74),
                (0.0, 202.0, 82.0, 21.0, 0.62),
                (-230.0, 108.0, 48.0, 14.0, 0.52),
            ]
        elif mode == "rapid_swoop_dive":
            wisp_specs = [
                (-205.0, -96.0, 58.0, 16.0, 0.64),
                (205.0, -96.0, 58.0, 16.0, 0.64),
                (-175.0, 154.0, 54.0, 15.0, 0.56),
                (175.0, 154.0, 54.0, 15.0, 0.56),
            ]
    elif v == "3/4":
        # Depth-layered diagonal foreground/receding cloud wisps
        wisp_specs = [
            (-235.0 * d, -48.0, 52.0, 14.0, 0.56),
            (-170.0 * d, 118.0, 68.0, 19.0, 0.72),
            (188.0 * d, 146.0, 78.0, 22.0, 0.68),
            (-22.0 * d, 186.0, 66.0, 18.0, 0.60),
        ]
        if mode == "divine_ascent":
            wisp_specs = [
                (-142.0 * d, 176.0, 70.0, 20.0, 0.74),
                (136.0 * d, 164.0, 66.0, 19.0, 0.70),
                (-18.0 * d, 196.0, 78.0, 21.0, 0.64),
                (-215.0 * d, 88.0, 46.0, 13.0, 0.52),
            ]
        elif mode == "rapid_swoop_dive":
            wisp_specs = [
                (-188.0 * d, -108.0, 56.0, 15.0, 0.66),
                (-260.0 * d, -148.0, 44.0, 12.0, 0.52),
                (165.0 * d, 134.0, 68.0, 18.0, 0.62),
                (-78.0 * d, 166.0, 58.0, 16.0, 0.56),
            ]
    else:  # side (preserved 100%)
        wisp_specs = [
            (-195.0 * d, 108.0, 64.0, 18.0, 0.70),
            (-265.0 * d, 48.0, 48.0, 14.0, 0.56),
            (175.0 * d, 130.0, 56.0, 16.0, 0.62),
            (-40.0 * d, 175.0, 72.0, 20.0, 0.64),
        ]
        if mode == "divine_ascent":
            wisp_specs = [
                (-118.0, 172.0, 68.0, 20.0, 0.74),
                (114.0, 166.0, 64.0, 19.0, 0.72),
                (0.0, 192.0, 80.0, 22.0, 0.66),
                (-198.0, 112.0, 48.0, 14.0, 0.52),
            ]
        elif mode == "rapid_swoop_dive":
            wisp_specs = [
                (-175.0 * d, -96.0, 60.0, 16.0, 0.68),
                (-245.0 * d, -138.0, 48.0, 14.0, 0.54),
                (-65.0 * d, 158.0, 58.0, 16.0, 0.58),
                (165.0 * d, 118.0, 46.0, 13.0, 0.52),
            ]

    # Foreground fast parallax drift coupled to mode flight vector
    fg_vx = -1.0 * d if mode not in ("hover_levitate", "divine_ascent") else (-0.28 * d)
    fg_vy = 1.0 if mode == "divine_ascent" else (-0.65 if mode == "rapid_swoop_dive" else 0.0)
    if v == "front":
        fg_vx = 0.0
    for idx, (ox, oy, rx, ry, op) in enumerate(wisp_specs):
        fg_shift_x = fg_vx * (phase - 0.5) * 44.0 * s * (0.85 + 0.25 * (idx % 2))
        fg_shift_y = fg_vy * (phase - 0.5) * 34.0 * s * (0.85 + 0.25 * (idx % 2))
        if v == "front":
            # Outward radial depth rush for approaching frontal flight
            fg_shift_x = (1.0 if ox >= 0 else -1.0) * (phase - 0.5) * 28.0 * s
        drift_x = math.sin(tau + idx * 1.4) * 8.0 * s + fg_shift_x
        drift_y = math.cos(tau + idx * 1.1) * 4.5 * s + fg_shift_y
        wx = cx + ox * s + drift_x
        wy = cy + oy * s + drift_y
        # Soft multi-puff warm-crayon cloud wisp
        parts.append(
            f'<g opacity="{_fmt(op)}">'
            f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy + 3.0 * s)}" '
            f'rx="{_fmt(rx * s)}" ry="{_fmt(ry * s)}" fill="{MORNING_PEACH}" opacity="0.55"/>'
            f'<ellipse cx="{_fmt(wx - 12.0 * s)}" cy="{_fmt(wy - 2.0 * s)}" '
            f'rx="{_fmt(rx * 0.66 * s)}" ry="{_fmt(ry * 0.85 * s)}" fill="{IVORY}"/>'
            f'<ellipse cx="{_fmt(wx + 14.0 * s)}" cy="{_fmt(wy)}" '
            f'rx="{_fmt(rx * 0.62 * s)}" ry="{_fmt(ry * 0.78 * s)}" fill="{WARM_WHITE}"/>'
            f'<path d="M {_fmt(wx - rx * 0.75 * s)} {_fmt(wy + ry * 0.35 * s)} '
            f'Q {_fmt(wx)} {_fmt(wy + ry * 0.85 * s)} {_fmt(wx + rx * 0.78 * s)} {_fmt(wy + ry * 0.30 * s)}" '
            f'fill="none" stroke="{SCENERY_INK}" stroke-width="{_fmt(1.1 * s)}" '
            f'stroke-linecap="round" opacity="0.32"/>'
            f'</g>'
        )

    # Rising golden divine motes / sparkles
    n_motes = 14
    for i in range(n_motes):
        ang = (i * 2.399963) + tau * 0.35
        rad = (48.0 + (i % 5) * 34.0) * s
        x_bias = 0.0 if (v == "front" or mode == "hover_levitate") else (35.0 * d * s)
        mx = cx + math.cos(ang) * rad * 1.35 - x_bias
        rise = ((phase + i * 0.13) % 1.0) * 55.0 * s
        my = cy + math.sin(ang) * rad * 0.75 + 22.0 * s - rise
        mr = (2.2 + (i % 3) * 1.35) * s
        col = SOLAR_HALO if i % 3 == 0 else (DIVINE_AMBER if i % 3 == 1 else GOLD_BRIGHT)
        op = 0.45 + 0.45 * math.sin(tau + i * 0.9) ** 2
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr * 1.9)}" '
            f'fill="{AURA_CREAM}" opacity="{_fmt(op * 0.32)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{col}" opacity="{_fmt(op)}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _ground_shadow_svg(
    cx: float,
    ground_y: float,
    altitude: float,
    scale: float,
    uid: str,
    x_offset: float = 0.0,
    bob_dy: float = 0.0,
) -> str:
    """Render an altitude-scaled, altitude-softened warm plum ground shadow with feathered penumbra."""
    eff_alt = max(0.0, _sanitize_float(altitude, 120.0) - _sanitize_float(bob_dy, 0.0) * 0.45)
    shadow_scale, shadow_opacity = _shadow_metrics(eff_alt)
    softness = _shadow_softness(eff_alt)

    # Core umbra contracts as altitude rises while outer penumbra feathers outward
    rx = 112.0 * scale * shadow_scale
    ry = 22.0 * scale * shadow_scale
    pen_rx = rx * (1.12 + 0.28 * (softness - 1.0))
    pen_ry = ry * (1.16 + 0.34 * (softness - 1.0))
    core_pct = int(round(_clamp(26.0 - 11.0 * (softness - 1.0), 6.0, 26.0)))
    mid_pct = int(round(_clamp(62.0 - 8.0 * (softness - 1.0), 46.0, 66.0)))
    sx = cx + x_offset
    return (
        f'<g id="{uid}_ground_shadow">'
        f'<defs>'
        f'<radialGradient id="{uid}_shgrad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{AMBIENT_SHADOW}" stop-opacity="{_fmt(shadow_opacity)}"/>'
        f'<stop offset="{core_pct}%" stop-color="{AMBIENT_SHADOW}" stop-opacity="{_fmt(shadow_opacity * 0.78)}"/>'
        f'<stop offset="{mid_pct}%" stop-color="{PLUM_SHADOW}" stop-opacity="{_fmt(shadow_opacity * 0.38)}"/>'
        f'<stop offset="100%" stop-color="{PLUM_SHADOW}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_shpen" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PLUM_SHADOW}" stop-opacity="{_fmt(shadow_opacity * 0.34)}"/>'
        f'<stop offset="55%" stop-color="{PLUM_SHADOW}" stop-opacity="{_fmt(shadow_opacity * 0.14)}"/>'
        f'<stop offset="100%" stop-color="{PLUM_SHADOW}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(ground_y)}" '
        f'rx="{_fmt(pen_rx)}" ry="{_fmt(pen_ry)}" fill="url(#{uid}_shpen)"/>'
        f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(ground_y)}" '
        f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="url(#{uid}_shgrad)"/>'
        f'</g>'
    )



def _resolve_show_scarves(
    show_scarves: Union[str, bool] = "auto",
    canon: Optional[str] = None,
) -> bool:
    """Resolve whether silk *uttariya* scarf ribbons should be rendered for a flyer.

    - Explicit ``bool`` (``True`` / ``False``) is honored directly.
    - When ``show_scarves == "auto"``, scarves are enabled ONLY if the normalized
      ``canon`` belongs to ``UTTARIYA_WEARERS`` (defaulting to ``True`` only when
      no ``canon`` is supplied to generic ``flight_fx_svg``).
    """
    if isinstance(show_scarves, bool):
        return show_scarves
    tok = str(show_scarves or "auto").strip().lower()
    if tok in ("true", "1", "yes", "on"):
        return True
    if tok in ("false", "0", "no", "off"):
        return False
    if canon is None or not str(canon).strip():
        return True
    return _resolve_canon_name(canon) in UTTARIYA_WEARERS


def _aerodynamic_wake_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    view: str = "side",
    whip_lag: Optional[float] = None,
) -> str:
    """Render scarf-free aerodynamic flight FX for non-uttariya flyers (Hanuman, Shiva, Asuras, etc.).

    Combines three warm-crayon aerodynamic layers without inventing fake cloth scarves:
    1. Warm-parchment & pale-gold slipstream wind-ribbons & air-wake vortex curls
       (``#faf2dc``, ``#e8cfa0``, ``#e8a838``) peeling off shoulders, knees, and trailing edge.
    2. Expanding golden air-pressure / sonic launch rings behind feet/torso during
       ``soar_glide``, ``divine_ascent``, and ``rapid_swoop_dive`` (and gentle air
       pressure arcs for ``hover_levitate`` / ``aerial_bank_turn``).
    3. Streaking cloud-parting wisps & warm divine/ember wake motes conveying high-speed flight.
    """
    d = direction
    s = scale
    v = _norm_view(view)
    kin = _organic_buoyancy_curve(phase)
    tau = kin["tau"]
    breath_vel = kin["breath_vel"]

    mode_vel_map = {
        "hover_levitate": 0.50,
        "divine_ascent": 1.08,
        "soar_glide": 1.32,
        "aerial_bank_turn": 1.40,
        "rapid_swoop_dive": 1.75,
    }
    vel_factor = mode_vel_map.get(mode, 1.25)
    eff_lag = (
        _sanitize_float(whip_lag, 0.55 * vel_factor)
        if whip_lag is not None
        else (0.55 * vel_factor + 0.20 * breath_vel)
    )
    anchor_dy = -2.0 * kin["breath"] * s

    parts: List[str] = [f'<g id="{uid}_aero_wake">']

    # --- 1. Expanding golden air-pressure / sonic launch rings behind torso & feet ---
    if mode in ("soar_glide", "divine_ascent", "rapid_swoop_dive"):
        if v == "front":
            # Concentric forward-rush sonic pressure rings expanding behind the approaching flyer
            for i in range(3):
                prog = (phase + i / 3.0) % 1.0
                rx = (74.0 + 112.0 * prog) * s
                ry = (48.0 + 72.0 * prog) * s
                ring_y = cy + (18.0 + (24.0 if mode == "divine_ascent" else -10.0) * prog) * s
                op = max(0.10, (1.0 - prog) * 0.72)
                col = GOLD_WARM if i == 0 else (PARCHMENT_GOLD if i == 1 else IVORY)
                sw = (3.4 - 1.5 * prog) * s
                parts.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ring_y)}" '
                    f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="none" '
                    f'stroke="{col}" stroke-width="{_fmt(sw)}" '
                    f'stroke-dasharray="{_fmt(34 * s)} {_fmt(12 * s)}" opacity="{_fmt(op)}"/>'
                )
        else:
            # Tilted perspective air-pressure / sonic launch rings trailing behind feet/torso
            if mode == "divine_ascent":
                ring_dir_x, ring_dir_y = -0.18 * d if v == "3/4" else 0.0, 1.0
                ring_rot = -10.0 * d if v == "3/4" else 0.0
                base_rx, base_ry = 52.0, 16.0
                base_ox, base_oy = 0.0, 74.0
            elif mode == "rapid_swoop_dive":
                ring_dir_x, ring_dir_y = -0.74 * d, -0.67
                ring_rot = 44.0 * d
                base_rx, base_ry = 20.0, 62.0
                base_ox, base_oy = -48.0 * d, -42.0
            else:  # soar_glide
                ring_dir_x, ring_dir_y = -0.96 * d, -0.16 if v == "3/4" else 0.05
                ring_rot = (-14.0 if v == "3/4" else 8.0) * d
                base_rx, base_ry = 18.0, 58.0
                base_ox, base_oy = -62.0 * d, 14.0

            for i in range(3):
                prog = (phase + i / 3.0) % 1.0
                dist = (36.0 + 178.0 * prog) * s
                rcx = cx + base_ox * s + ring_dir_x * dist
                rcy = cy + base_oy * s + ring_dir_y * dist
                grow = 0.72 + 0.92 * prog
                rx = base_rx * grow * s
                ry = base_ry * grow * s
                op = max(0.10, (1.0 - prog) * 0.78)
                sw = (3.6 - 1.6 * prog) * s
                col = GOLD_WARM if i == 0 else (PARCHMENT_GOLD if i == 1 else IVORY)
                parts.append(
                    f'<g transform="rotate({_fmt(ring_rot)} {_fmt(rcx)} {_fmt(rcy)})" opacity="{_fmt(op)}">'
                    f'<ellipse cx="{_fmt(rcx)}" cy="{_fmt(rcy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                    f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                    f'stroke-dasharray="{_fmt(28 * s)} {_fmt(10 * s)}"/>'
                    f'<ellipse cx="{_fmt(rcx)}" cy="{_fmt(rcy)}" rx="{_fmt(rx * 0.78)}" ry="{_fmt(ry * 0.78)}" '
                    f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(max(1.0, sw * 0.48))}" opacity="0.62"/>'
                    f'</g>'
                )
    elif mode == "aerial_bank_turn":
        # Sweeping golden centrifugal pressure arcs along the banking trajectory
        for i in range(3):
            prog = (phase + i / 3.0) % 1.0
            rx = (22.0 + 20.0 * prog) * s
            ry = (54.0 + 46.0 * prog) * s
            rcx = cx - (58.0 + 132.0 * prog) * d * s
            rcy = cy + (10.0 - 24.0 * prog) * s
            op = max(0.10, (1.0 - prog) * 0.66)
            col = GOLD_WARM if i % 2 == 0 else PARCHMENT_GOLD
            parts.append(
                f'<ellipse cx="{_fmt(rcx)}" cy="{_fmt(rcy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'transform="rotate({_fmt(18.0 * d)} {_fmt(rcx)} {_fmt(rcy)})" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((3.0 - 1.2 * prog) * s)}" '
                f'stroke-dasharray="{_fmt(24 * s)} {_fmt(10 * s)}" opacity="{_fmt(op)}"/>'
            )
    else:  # hover_levitate
        # Serene warm-parchment & pale-gold levitation air-pressure cushion rings
        for i in range(2):
            prog = (phase + i * 0.5) % 1.0
            rx = (52.0 + 68.0 * prog) * s
            ry = (12.0 + 15.0 * prog) * s
            ry_pos = cy + (96.0 + 42.0 * prog) * s
            op = max(0.10, (1.0 - prog) * 0.58)
            col = PARCHMENT_GOLD if i == 0 else GOLD_WARM
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ry_pos)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((2.5 - 1.0 * prog) * s)}" '
                f'stroke-dasharray="{_fmt(20 * s)} {_fmt(9 * s)}" opacity="{_fmt(op)}"/>'
            )

    # --- 2. Warm-parchment & pale-gold slipstream wind-ribbons & air-wake curls ---
    if v == "front":
        if mode == "divine_ascent":
            ribbon_specs = [
                (-38.0, -8.0, -0.34, 0.94, 245.0, 20.0, 9.5, 1.55, 0.0, IVORY),
                (38.0, -8.0, 0.34, 0.94, 245.0, 20.0, 9.5, 1.55, 0.7, PARCHMENT_GOLD),
                (-22.0, 56.0, -0.18, 0.98, 210.0, 16.0, 7.2, 1.75, 1.4, GOLD_WARM),
            ]
        elif mode == "rapid_swoop_dive":
            ribbon_specs = [
                (-34.0, -18.0, -0.56, -0.83, 275.0, 17.0, 9.5, 2.20, 0.0, IVORY),
                (34.0, -18.0, 0.56, -0.83, 275.0, 17.0, 9.5, 2.20, 0.6, PARCHMENT_GOLD),
                (0.0, -34.0, 0.06 * d, -0.99, 235.0, 14.0, 7.5, 2.35, 1.3, GOLD_WARM),
            ]
        else:
            ribbon_specs = [
                (-34.0, -16.0, -0.86, -0.26, 235.0, 22.0, 9.2, 1.65, 0.0, IVORY),
                (34.0, -16.0, 0.86, -0.26, 235.0, 22.0, 9.2, 1.65, 0.55, PARCHMENT_GOLD),
                (-26.0, 48.0, -0.88, 0.24, 195.0, 17.0, 6.8, 1.85, 1.45, GOLD_WARM),
            ]
    else:
        # Side & 3/4 views: shoulder, knee, and trailing-edge slipstream wind ribbons
        y_bias = -0.22 if v == "3/4" else 0.0
        if mode == "divine_ascent":
            ribbon_specs = [
                (-24.0 * d, -14.0, -0.34 * d, 0.94, 255.0, 21.0, 9.8, 1.60, 0.0, IVORY),
                (20.0 * d, -6.0, 0.28 * d, 0.96, 235.0, 18.0, 8.2, 1.75, 1.5, PARCHMENT_GOLD),
                (-10.0 * d, 58.0, -0.14 * d, 0.99, 215.0, 15.0, 6.8, 1.90, 2.4, GOLD_WARM),
            ]
        elif mode == "rapid_swoop_dive":
            ribbon_specs = [
                (-6.0 * d, -22.0, -0.76 * d, -0.65, 310.0, 16.0, 10.2, 2.30, 0.0, IVORY),
                (-22.0 * d, 18.0, -0.82 * d, -0.57, 270.0, 14.0, 8.4, 2.45, 1.3, PARCHMENT_GOLD),
                (-36.0 * d, 56.0, -0.86 * d, -0.51, 225.0, 12.0, 6.6, 2.60, 2.2, GOLD_WARM),
            ]
        elif mode == "aerial_bank_turn":
            ribbon_specs = [
                (-8.0 * d, -22.0, -0.90 * d, -0.30 + y_bias * 0.4, 285.0, 26.0, 9.8, 1.80, 0.0, IVORY),
                (-22.0 * d, 20.0, -0.86 * d, 0.14 + y_bias * 0.3, 248.0, 22.0, 8.2, 1.95, 1.5, PARCHMENT_GOLD),
                (-36.0 * d, 56.0, -0.82 * d, 0.32, 205.0, 18.0, 6.4, 2.10, 2.5, GOLD_WARM),
            ]
        elif mode == "hover_levitate":
            ribbon_specs = [
                (-16.0 * d, -18.0, -0.94 * d, -0.14 + y_bias * 0.4, 198.0, 22.0, 8.2, 1.30, 0.0, IVORY),
                (-20.0 * d, 28.0, -0.88 * d, 0.18 + y_bias * 0.3, 174.0, 18.0, 6.8, 1.45, 1.6, PARCHMENT_GOLD),
                (-28.0 * d, 66.0, -0.80 * d, 0.28, 148.0, 14.0, 5.4, 1.60, 2.6, GOLD_WARM),
            ]
        else:  # soar_glide
            ribbon_specs = [
                (-8.0 * d, -22.0, -0.97 * d, -0.12 + y_bias, 308.0, 20.0, 10.2, 1.85, 0.0, IVORY),
                (-22.0 * d, 22.0, -0.95 * d, 0.08 + y_bias * 0.6, 268.0, 17.0, 8.4, 2.00, 1.4, PARCHMENT_GOLD),
                (-36.0 * d, 62.0, -0.92 * d, 0.22 + y_bias * 0.4, 224.0, 14.0, 6.6, 2.15, 2.3, GOLD_WARM),
            ]

    for idx, (ox, oy, ux, uy, length, amp, max_hw, freq, ph_off, fill_col) in enumerate(ribbon_specs):
        ax = cx + ox * s
        ay = cy + oy * s + anchor_dy
        mag = math.hypot(ux, uy) or 1.0
        tx, ty = ux / mag, uy / mag
        nx, ny = -ty, tx
        if v == "front" and ox > 0:
            nx, ny = ty, -tx

        n_pts = 34
        pts: List[Tuple[float, float]] = []
        hws: List[float] = []
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            dist = u * length * s
            env = (u ** 0.72) * (1.0 - 0.10 * u)
            lag_u = (u ** 1.38) * (1.0 + 0.52 * vel_factor)
            ph_u = u * freq * 2.0 * math.pi - tau * 1.75 - lag_u + ph_off
            wave = 0.62 * math.sin(ph_u) + 0.26 * math.sin(ph_u * 2.1 - 0.45) + 0.12 * math.cos(ph_u * 3.1 - 0.9)
            curl_tip = (u ** 2.7) * (amp * 0.48 * s) * math.sin(tau * 1.8 - 2.2 + ph_off + eff_lag)
            arc = (28.0 * s * (u ** 2)) if mode == "aerial_bank_turn" else 0.0
            off = env * (amp * s) * wave + curl_tip + arc * (1.0 if idx == 0 else -0.5)
            pts.append((ax + tx * dist + nx * off, ay + ty * dist + ny * off))
            # Taper sharply to zero at both leading peel-off and trailing dissipate tip
            hw = (max_hw * s) * math.sin(math.pi * (0.08 + 0.84 * u)) * (1.0 - 0.72 * (u ** 1.8))
            hws.append(max(0.8 * s, hw))

        ribbon_d = _build_ribbon_polygon(pts, hws)
        spine_d = _polyline_path(pts)
        op_fill = "0.62" if idx == 0 else ("0.52" if idx == 1 else "0.46")
        parts.append(
            f'<path d="{ribbon_d}" fill="{fill_col}" fill-opacity="{op_fill}" stroke="none"/>'
        )
        parts.append(
            f'<path d="{spine_d}" fill="none" stroke="{GOLD_WARM if idx != 2 else SOLAR_HALO}" '
            f'stroke-width="{_fmt((1.9 if idx == 0 else 1.35) * s)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(38 * s)} {_fmt(12 * s)}" opacity="0.72"/>'
        )
        # Air-wake vortex curl peeling off the trailing tip of each slipstream ribbon
        if len(pts) >= 5:
            tx1, ty1 = pts[-1]
            tx0, ty0 = pts[-4]
            vm = math.hypot(tx1 - tx0, ty1 - ty0) or 1.0
            vx, vy = (tx1 - tx0) / vm, (ty1 - ty0) / vm
            cnx, cny = -vy, vx
            csign = 1.0 if (idx % 2 == 0) else -1.0
            cr = (15.0 - 2.0 * idx) * s
            c1x = tx1 + vx * (cr * 1.4) + cnx * (cr * 0.9 * csign)
            c1y = ty1 + vy * (cr * 1.4) + cny * (cr * 0.9 * csign)
            c2x = tx1 + vx * (cr * 0.4) + cnx * (cr * 1.8 * csign)
            c2y = ty1 + vy * (cr * 0.4) + cny * (cr * 1.8 * csign)
            c3x = tx1 + vx * (cr * 0.95) + cnx * (cr * 1.05 * csign)
            c3y = ty1 + vy * (cr * 0.95) + cny * (cr * 1.05 * csign)
            curl_col = IVORY if idx == 0 else (PARCHMENT_GOLD if idx == 1 else GOLD_WARM)
            parts.append(
                f'<path d="M {_fmt(tx1)} {_fmt(ty1)} C {_fmt(c1x)} {_fmt(c1y)} {_fmt(c2x)} {_fmt(c2y)} {_fmt(c3x)} {_fmt(c3y)}" '
                f'fill="none" stroke="{curl_col}" stroke-width="{_fmt((2.2 - 0.3 * idx) * s)}" '
                f'stroke-linecap="round" opacity="0.74"/>'
            )

    # --- 3. Streaking cloud-parting wisps & warm divine/ember wake motes ---
    if mode == "divine_ascent":
        streak_dir_x, streak_dir_y = (-0.12 * d if v == "3/4" else 0.0), 1.0
    elif mode == "rapid_swoop_dive":
        streak_dir_x, streak_dir_y = (-0.75 * d if v != "front" else 0.0), -0.66
    else:
        streak_dir_x, streak_dir_y = (-1.0 * d if v != "front" else 0.0), (-0.12 if v == "3/4" else 0.0)

    # Cloud-parting swept wisps peeling outward from the flight corridor
    for j in range(4):
        side_s = -1.0 if j % 2 == 0 else 1.0
        rank = (j // 2) + 1
        prog = (phase + j * 0.23) % 1.0
        if v == "front":
            wx0 = cx + side_s * (68.0 + rank * 44.0 + prog * 24.0) * s
            wy0 = cy + (-32.0 + rank * 52.0) * s
            wx1 = wx0 + side_s * (88.0 + rank * 22.0) * s
            wy1 = wy0 + (18.0 * side_s * 0.25) * s
        else:
            wx0 = cx + streak_dir_x * (46.0 + prog * 120.0) * s + (-streak_dir_y) * side_s * (52.0 + rank * 28.0) * s
            wy0 = cy + streak_dir_y * (46.0 + prog * 120.0) * s + (streak_dir_x) * side_s * (52.0 + rank * 28.0) * s
            wlen = (78.0 + rank * 26.0) * s
            wx1 = wx0 + streak_dir_x * wlen + (-streak_dir_y) * side_s * 18.0 * s
            wy1 = wy0 + streak_dir_y * wlen + (streak_dir_x) * side_s * 18.0 * s
        wmx = 0.5 * (wx0 + wx1) + math.sin(tau + j * 1.4) * 7.0 * s
        wmy = 0.5 * (wy0 + wy1) + math.cos(tau + j * 1.2) * 5.0 * s
        wop = max(0.14, (1.0 - prog * 0.65) * 0.68)
        wcol = IVORY if j % 2 == 0 else PARCHMENT_GOLD
        parts.append(
            f'<path d="M {_fmt(wx0)} {_fmt(wy0)} Q {_fmt(wmx)} {_fmt(wmy)} {_fmt(wx1)} {_fmt(wy1)}" '
            f'fill="none" stroke="{wcol}" stroke-width="{_fmt((5.2 - rank * 1.1) * s)}" '
            f'stroke-linecap="round" opacity="{_fmt(wop)}"/>'
        )
        parts.append(
            f'<path d="M {_fmt(wx0)} {_fmt(wy0)} Q {_fmt(wmx)} {_fmt(wmy)} {_fmt(wx1)} {_fmt(wy1)}" '
            f'fill="none" stroke="{WARM_WHITE}" stroke-width="{_fmt((1.8 - rank * 0.3) * s)}" '
            f'stroke-linecap="round" opacity="{_fmt(wop * 0.85)}"/>'
        )

    # Warm divine & ember wake motes with short slipstream motion tails
    mote_cols = (IVORY, DIVINE_AMBER, GOLD_WARM, SACRED_FLAME, PARCHMENT_GOLD)
    for i in range(14):
        prog = (phase + i * 0.071) % 1.0
        spread = (((i * 37) % 11) - 5.0) * 18.0 * s
        if v == "front":
            ang = (i * 2.399963) + tau * 0.25
            rad = (68.0 + prog * 155.0) * s
            mx = cx + math.cos(ang) * rad * 1.22
            my = cy + math.sin(ang) * rad * 0.78
            tx_m = mx - math.cos(ang) * 14.0 * s
            ty_m = my - math.sin(ang) * 10.0 * s
        else:
            trail_d = (24.0 + prog * 245.0) * s
            mx = cx + streak_dir_x * trail_d + (-streak_dir_y) * spread
            my = cy + streak_dir_y * trail_d + (streak_dir_x) * spread
            tail_len = (10.0 + 16.0 * (1.0 - prog)) * s
            tx_m = mx - streak_dir_x * tail_len
            ty_m = my - streak_dir_y * tail_len
        mr = (1.8 + (i % 3) * 1.15) * s * (1.0 - 0.35 * prog)
        mcol = mote_cols[i % len(mote_cols)]
        mop = max(0.14, (1.0 - prog * 0.72) * (0.62 + 0.34 * math.sin(tau + i) ** 2))
        parts.append(
            f'<line x1="{_fmt(tx_m)}" y1="{_fmt(ty_m)}" x2="{_fmt(mx)}" y2="{_fmt(my)}" '
            f'stroke="{mcol}" stroke-width="{_fmt(max(0.9, mr * 0.85))}" '
            f'stroke-linecap="round" opacity="{_fmt(mop * 0.65)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr * 1.7)}" '
            f'fill="{AURA_CREAM}" opacity="{_fmt(mop * 0.28)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{mcol}" opacity="{_fmt(mop)}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _secondary_cloth_and_hair_svg(
    canon: str,
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    view: str = "side",
    pitch_deg: float = 0.0,
    char_scale: float = 0.24,
    bounds: Optional[Tuple[float, float]] = None,
    whip_lag: Optional[float] = None,
) -> str:
    """Render phase-lagged billowing sari pallu ribbons, dhoti tails, and flowing hair/jata strands.

    Anchors directly to the flyer's pitched head/crown (for hair/jata) and waist/shoulder
    (for sari pallu or dhoti/pitambara tails) in world coordinates, with strict frame-margin
    clamping (`bounds`) for zero border clipping and full NaN/Inf phase safety.
    """
    cname = _resolve_canon_name(canon)
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    s = max(0.25, _sanitize_float(scale, 1.0))
    cs = max(0.08, _sanitize_float(char_scale, 0.24))
    v = _norm_view(view)
    rad_p = math.radians(_sanitize_float(pitch_deg, 0.0))
    kin = _organic_buoyancy_curve(p)
    tau = kin["tau"]
    breath = kin["breath"]
    breath_vel = kin["breath_vel"]

    mode_vel_map = {
        "hover_levitate": 0.52,
        "divine_ascent": 1.06,
        "soar_glide": 1.32,
        "aerial_bank_turn": 1.42,
        "rapid_swoop_dive": 1.75,
    }
    vel = mode_vel_map.get(m, 1.25)
    eff_lag = _sanitize_float(whip_lag, 0.55 * vel) if whip_lag is not None else (0.55 * vel + 0.22 * breath_vel)

    def _rot_anchor(lx: float, ly: float) -> Tuple[float, float]:
        rx = cx + lx * math.cos(rad_p) - ly * math.sin(rad_p)
        ry = cy + lx * math.sin(rad_p) + ly * math.cos(rad_p)
        return _clamp_pt(rx, ry, bounds, margin=22.0)

    # Trailing flow vector strictly opposite the flight vector (-vx, -vy) with aerodynamic spread
    fvx, fvy = _flight_unit_vector(m, d, v)
    opp_x, opp_y = -fvx, -fvy
    if v == "front":
        if m == "divine_ascent":
            flow_pairs = [(-0.30, 0.95), (0.30, 0.95)]
        elif m == "rapid_swoop_dive":
            flow_pairs = [(-0.54, -0.84), (0.54, -0.84)]
        elif m == "aerial_bank_turn":
            flow_pairs = [(-0.88, -0.26 * d), (0.84, 0.30 * d)]
        elif m == "hover_levitate":
            flow_pairs = [(-0.62, 0.78), (0.62, 0.78)]
        else:
            flow_pairs = [(-0.82, 0.42), (0.82, 0.42)]
    else:
        y_slope = -0.16 if v == "3/4" else 0.0
        if m == "divine_ascent":
            flow_pairs = [(opp_x - 0.16 * d, max(0.85, opp_y)), (opp_x + 0.36 * d, max(0.88, opp_y))]
        elif m == "rapid_swoop_dive":
            flow_pairs = [(opp_x, opp_y), (opp_x - 0.08 * d, opp_y + 0.10)]
        elif m == "aerial_bank_turn":
            flow_pairs = [(opp_x, opp_y - 0.14 + y_slope), (opp_x + 0.08 * d, opp_y + 0.32 + y_slope * 0.5)]
        elif m == "hover_levitate":
            flow_pairs = [(-0.80 * d, 0.54), (-0.64 * d, 0.72)]
        else:  # soar_glide
            flow_pairs = [(opp_x, opp_y - 0.06 + y_slope), (opp_x + 0.06 * d, opp_y + 0.22 + y_slope * 0.6)]

    parts: List[str] = [f'<g id="{uid}_secondary_cloth_hair">']

    # --- 1. Flowing Hair / Jata Strands ---
    hair_spec = _HAIR_FLIGHT_PALETTES.get(cname)
    if hair_spec is not None:
        h_base, h_sheen, n_strands, h_style = hair_spec
        # Crown/nape anchor in character local space (tuned per hair style)
        head_ly = (-150.0 if h_style == "jata" else (-85.0 if h_style == "wild" else -120.0)) * cs
        for hi in range(n_strands):
            side_s = -1.0 if (hi % 2 == 0) else 1.0
            rank = (hi // 2)
            if v == "front":
                ax, ay = _rot_anchor(side_s * (58.0 + 18.0 * rank) * cs, head_ly + 14.0 * rank * cs)
                ux, uy = flow_pairs[0 if side_s < 0 else 1]
            else:
                ax, ay = _rot_anchor((-42.0 * d + side_s * 14.0) * cs, head_ly + 16.0 * rank * cs)
                ux, uy = flow_pairs[hi % len(flow_pairs)]
            mag = math.hypot(ux, uy) or 1.0
            tx, ty = ux / mag, uy / mag
            nx, ny = (-ty, tx) if (v != "front" or side_s < 0) else (ty, -tx)

            strand_len = (108.0 + 26.0 * (hi % 2) + (28.0 if h_style in ("wild", "jata") else 0.0)) * s
            strand_amp = (13.0 + 4.5 * rank) * s * (1.25 if h_style == "wild" else 1.0)
            max_hw = (5.6 if h_style == "jata" else (4.8 if h_style == "wild" else 4.0)) * s
            n_pts = 20
            pts: List[Tuple[float, float]] = []
            hws: List[float] = []
            ph_off = hi * 1.15 + 0.35 * rank
            for k in range(n_pts):
                u = k / float(n_pts - 1)
                lag = (u ** 1.48) * (1.15 + 0.58 * vel)
                ph_u = u * 1.9 * 2.0 * math.pi - tau * 1.75 - lag + ph_off
                wave = 0.62 * math.sin(ph_u) + 0.26 * math.sin(ph_u * 2.1 - 0.5) + 0.12 * math.cos(ph_u * 3.2 - 0.9)
                tip_whip = (u ** 2.5) * (strand_amp * 0.55) * math.sin(tau * 2.0 - 2.2 + ph_off + eff_lag)
                off = (u ** 0.72) * strand_amp * wave + tip_whip + (rank * 7.5 * s * u)
                px = ax + tx * (u * strand_len) + nx * off
                py = ay + ty * (u * strand_len) + ny * off
                pts.append(_clamp_pt(px, py, bounds, margin=20.0))
                hws.append(max(0.8 * s, max_hw * (1.0 - 0.82 * (u ** 1.35))))

            rd = _build_ribbon_polygon(pts, hws)
            sd_p = _polyline_path(pts)
            parts.append(
                f'<path d="{rd}" fill="{h_base}" fill-opacity="0.90" '
                f'stroke="{INK_DEEP}" stroke-width="{_fmt(1.1 * s)}" stroke-linejoin="round"/>'
                f'<path d="{sd_p}" fill="none" stroke="{h_sheen}" '
                f'stroke-width="{_fmt(1.15 * s)}" stroke-linecap="round" opacity="0.58"/>'
            )

    # --- 2. Billowing Sari Pallu Ribbon OR Phase-Lagged Dhoti / Waist Tails ---
    c_main, c_fold, c_gold = _SECONDARY_CLOTH_PALETTES.get(cname, (SAFFRON, VERMILION, GOLD_BRIGHT))
    is_sari = cname in SARI_PALLU_WEARERS
    is_multi_arm_sari = is_sari and (cname in MULTI_ARM_DEITIES)
    # Waist/hip anchor in local character space (Figure pivot is native y=745; waist is native y~1224 -> +479)
    waist_ly = ((425.0 if is_multi_arm_sari else 285.0) if is_sari else 220.0) * cs
    n_tails = 2
    for ti in range(n_tails):
        side_s = -1.0 if ti == 0 else 1.0
        if v == "front":
            ax, ay = _rot_anchor(side_s * (62.0 if is_sari else 44.0) * cs, (175.0 if is_sari else 175.0) * cs + 14.0 * ti * cs)
            ux, uy = flow_pairs[ti % len(flow_pairs)]
            if not is_sari and m == "hover_levitate":
                ux, uy = (side_s * 0.48, 0.88)
        elif is_multi_arm_sari and m in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
            # Clean waist/lower-hip trailing pallu route: flows behind waist & saree, zero upper weapon-cluster overlap
            ax, ay = _rot_anchor((-52.0 * d if ti == 0 else -28.0 * d) * cs, waist_ly + (34.0 * ti) * cs)
            ux, uy = (-0.95 * d, 0.26) if ti == 0 else (-0.88 * d, 0.42)
        else:
            ax, ay = _rot_anchor((-38.0 * d if ti == 0 else -12.0 * d) * cs, waist_ly + 24.0 * ti * cs)
            ux, uy = flow_pairs[ti % len(flow_pairs)]
        mag = math.hypot(ux, uy) or 1.0
        tx, ty = ux / mag, uy / mag
        nx, ny = (-ty, tx) if (v != "front" or side_s < 0) else (ty, -tx)

        tail_len = ((198.0 if ti == 0 else 148.0) if is_sari else (146.0 if ti == 0 else 118.0)) * s
        tail_amp = ((22.0 if ti == 0 else 17.0) if is_sari else (16.0 if ti == 0 else 13.0)) * s
        max_hw = ((15.5 if ti == 0 else 10.5) if is_sari else (10.5 if ti == 0 else 7.8)) * s
        freq = 1.65 + 0.25 * vel
        ph_off = ti * 1.72 + 0.55
        n_pts = 26
        pts = []
        hws = []
        for k in range(n_pts):
            u = k / float(n_pts - 1)
            lag = (u ** 1.44) * (1.18 + 0.62 * vel)
            ph_u = u * freq * 2.0 * math.pi - tau * 1.68 - lag + ph_off
            wave = (
                0.58 * math.sin(ph_u)
                + 0.26 * math.sin(ph_u * 2.05 - 0.45)
                + 0.16 * math.cos(ph_u * 3.10 - 0.90)
            )
            buoy_lag_off = (u ** 1.55) * (-11.0 * kin["buoy_lag"] * s)
            whip = (u ** 2.52) * (tail_amp * 0.58) * math.sin(tau * 1.96 - 2.38 + ph_off + eff_lag)
            bank_bend = (34.0 * s * (u ** 1.9)) if m == "aerial_bank_turn" else 0.0
            off = (
                (u ** 0.76) * tail_amp * wave
                + whip
                + buoy_lag_off
                + (14.0 * s * (u ** 1.8) + bank_bend) * (1.0 if ti == 0 else -0.58)
            )
            if is_multi_arm_sari and v != "front" and m in ("rapid_swoop_dive", "soar_glide", "aerial_bank_turn"):
                off = (
                    (u ** 0.76) * (tail_amp * 0.65) * wave
                    + whip * 0.65
                    + buoy_lag_off * 0.60
                    + (-8.0 * s * (u ** 1.8)) * (1.0 if ti == 0 else 0.6)
                )
                px = ax + tx * (u * tail_len * 0.88) + nx * off
                py = max(ay - 6.0 * s, ay + ty * (u * tail_len * 0.88) + ny * off)
            else:
                px = ax + tx * (u * tail_len) + nx * off
                py = ay + ty * (u * tail_len) + ny * off
            pts.append(_clamp_pt(px, py, bounds, margin=22.0))
            hw = max_hw * (0.45 + 0.55 * math.sin(math.pi * (0.14 + 0.72 * u))) * (1.0 - 0.52 * (u ** 2.1))
            hws.append(max(1.6 * s, hw))

        rd = _build_ribbon_polygon(pts, hws)
        sp_d = _polyline_path(pts)
        fold_pts = [_clamp_pt(px, py + 2.8 * s, bounds, margin=20.0) for (px, py) in pts]
        pleat_pts = [_clamp_pt(px, py - 2.4 * s, bounds, margin=20.0) for (px, py) in pts]
        parts.append(
            f'<path d="{rd}" fill="{c_main if ti == 0 else c_fold}" '
            f'fill-opacity="{"0.90" if ti == 0 else "0.78"}" '
            f'stroke="{INK}" stroke-width="{_fmt(1.5 * s)}" stroke-linejoin="round"/>'
            f'<path d="{_polyline_path(fold_pts)}" fill="none" stroke="{c_fold}" '
            f'stroke-width="{_fmt(1.65 * s)}" stroke-linecap="round" opacity="0.52"/>'
            f'<path d="{_polyline_path(pleat_pts)}" fill="none" stroke="{SOLAR_HALO}" '
            f'stroke-width="{_fmt(1.1 * s)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(14 * s)} {_fmt(10 * s)}" opacity="0.55"/>'
            f'<path d="{sp_d}" fill="none" stroke="{c_gold}" '
            f'stroke-width="{_fmt((2.4 if is_sari else 1.9) * s)}" stroke-linecap="round" opacity="0.88"/>'
        )
        # Subtle warm-gold slipstream wisp peeling off the trailing cloth tip
        if ti == 0 and len(pts) >= 4:
            tx1, ty1 = pts[-1]
            tx0, ty0 = pts[-4]
            vm = math.hypot(tx1 - tx0, ty1 - ty0) or 1.0
            ux_w, uy_w = (tx1 - tx0) / vm, (ty1 - ty0) / vm
            nx_w, ny_w = -uy_w, ux_w
            w_len = (46.0 + 18.0 * vel) * s
            w_mid = _clamp_pt(
                tx1 + ux_w * w_len * 0.52 + nx_w * (11.0 * math.sin(tau * 1.8 + eff_lag) * s),
                ty1 + uy_w * w_len * 0.52 + ny_w * (11.0 * math.sin(tau * 1.8 + eff_lag) * s),
                bounds,
                margin=18.0,
            )
            w_end = _clamp_pt(tx1 + ux_w * w_len, ty1 + uy_w * w_len, bounds, margin=18.0)
            parts.append(
                f'<path d="M {_fmt(tx1)} {_fmt(ty1)} Q {_fmt(w_mid[0])} {_fmt(w_mid[1])} {_fmt(w_end[0])} {_fmt(w_end[1])}" '
                f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.65 * s)}" '
                f'stroke-linecap="round" stroke-dasharray="{_fmt(22 * s)} {_fmt(8 * s)}" opacity="0.72"/>'
            )

    parts.append("</g>")
    return "".join(parts)




# ---------------------------------------------------------------------------
# 2b. Bird's-Eye High-Angle Perspective Ribbons, Cloud-Break Shockwaves & Shadow
# ---------------------------------------------------------------------------


def _birdseye_overhead_shadow_svg(
    cx: float,
    cy: float,
    altitude: float,
    scale: float,
    direction: int,
    mode: str,
    uid: str,
    bob_dy: float = 0.0,
    realm: str = "ocean_lanka",
) -> str:
    """Render foreshortened overhead flight silhouette shadow cast onto ocean/clouds below."""
    alt = max(0.0, _sanitize_float(altitude, 160.0))
    sc = max(0.25, _sanitize_float(scale, 1.0))
    d = _norm_direction(direction)
    m = _norm_mode(mode)
    sh_scale, sh_op = _shadow_metrics(alt)
    sh_soft = _shadow_softness(alt)

    # Offset shadow down-and-back proportionally to altitude to sell towering vertical height
    off_x = (-32.0 * d - alt * 0.24 * d) * sc
    off_y = (78.0 + alt * 0.42 + _sanitize_float(bob_dy, 0.0) * 0.30) * sc
    sx_c = _sanitize_float(cx, 640.0) + off_x
    sy_c = _sanitize_float(cy, 300.0) + off_y

    # Shadow tint harmonized to realm below (never pure black)
    sh_col = INK_DEEP if realm == "ocean_lanka" else (PLUM_SHADOW if realm == "himalayan_clouds" else AMBIENT_SHADOW)
    base_op = _clamp(sh_op * (0.95 if realm == "ocean_lanka" else 0.78), 0.06, 0.34)
    ang = (-24.0 if m in ("soar_glide", "aerial_bank_turn") else (28.0 if m == "rapid_swoop_dive" else -16.0)) * d

    rx_body = (46.0 * sh_scale + 16.0 * sh_soft) * sc
    ry_body = (18.0 * sh_scale + 6.0 * sh_soft) * sc
    rx_scarf = rx_body * 1.48
    ry_scarf = ry_body * 0.52

    return (
        f'<g id="{uid}_birdseye_shadow" transform="rotate({_fmt(ang)} {_fmt(sx_c)} {_fmt(sy_c)})">'
        # Soft outer altitude penumbra
        f'<ellipse cx="{_fmt(sx_c - 10.0 * d * sc)}" cy="{_fmt(sy_c + 4.0 * sc)}" '
        f'rx="{_fmt(rx_body * 1.55)}" ry="{_fmt(ry_body * 1.48)}" '
        f'fill="{sh_col}" opacity="{_fmt(base_op * 0.36)}"/>'
        # Foreshortened overhead torso & swept-arms silhouette shadow
        f'<ellipse cx="{_fmt(sx_c)}" cy="{_fmt(sy_c)}" '
        f'rx="{_fmt(rx_body)}" ry="{_fmt(ry_body)}" '
        f'fill="{sh_col}" opacity="{_fmt(base_op * 0.72)}"/>'
        # Swept-back wing/arm shadow lobes
        f'<ellipse cx="{_fmt(sx_c - 8.0 * d * sc)}" cy="{_fmt(sy_c - ry_body * 0.85)}" '
        f'rx="{_fmt(rx_body * 0.56)}" ry="{_fmt(ry_body * 0.42)}" '
        f'fill="{sh_col}" opacity="{_fmt(base_op * 0.52)}"/>'
        f'<ellipse cx="{_fmt(sx_c - 6.0 * d * sc)}" cy="{_fmt(sy_c + ry_body * 0.82)}" '
        f'rx="{_fmt(rx_body * 0.54)}" ry="{_fmt(ry_body * 0.40)}" '
        f'fill="{sh_col}" opacity="{_fmt(base_op * 0.52)}"/>'
        # Trailing scarf shadow ribbon
        f'<ellipse cx="{_fmt(sx_c - rx_body * 0.92 * d)}" cy="{_fmt(sy_c + 6.0 * sc)}" '
        f'rx="{_fmt(rx_scarf * 0.55)}" ry="{_fmt(ry_scarf)}" '
        f'fill="{sh_col}" opacity="{_fmt(base_op * 0.42)}"/>'
        f'</g>'
    )


def _birdseye_perspective_ribbons_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    scarf_cols: Tuple[str, str, str],
    bounds: Optional[Tuple[float, float]] = None,
    whip_lag: float = 0.35,
    canon: Optional[str] = None,
) -> str:
    """Render long sinuous streaming uttariya/pallu ribbons tapering backward in bird's-eye perspective."""
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    sc = max(0.25, _sanitize_float(scale, 1.0))
    lag = _clamp(_sanitize_float(whip_lag, 0.35), 0.1, 1.2)
    tau = 2.0 * math.pi * p
    primary, secondary, gold_trim = scarf_cols
    cname = _resolve_canon_name(canon or "")

    vx, vy = _flight_unit_vector(m, d, "birdseye")
    tx, ty = -vx, -vy  # trailing unit vector opposite flight direction
    px, py = -ty, tx   # perpendicular unit vector for sinuous S-curve billow

    is_pallu = cname in SARI_PALLU_WEARERS
    n_ribbons = 3 if (is_pallu or cname in ("vishnu", "shiva", "indra")) else 2
    base_len = (310.0 if is_pallu else 275.0) * sc
    if m == "rapid_swoop_dive":
        base_len *= 1.16
    elif m == "hover_levitate":
        base_len *= 0.88

    parts: List[str] = [f'<g id="{uid}_birdseye_ribbons">']
    for r_idx in range(n_ribbons):
        lat_off = (-20.0 + r_idx * 20.0) * sc if n_ribbons == 3 else (-14.0 + r_idx * 28.0) * sc
        start_x = _sanitize_float(cx, 640.0) + tx * (18.0 * sc) + px * lat_off
        start_y = _sanitize_float(cy, 300.0) + ty * (18.0 * sc) + py * lat_off
        r_len = base_len * (1.08 if r_idx == 0 else (0.95 if r_idx == 1 else 0.82))
        w_start = (22.0 if r_idx == 0 else (16.5 if r_idx == 1 else 12.0)) * sc
        w_end = (2.8 if r_idx == 0 else 2.2) * sc

        centerline: List[Tuple[float, float]] = []
        widths: List[float] = []
        n_pts = 20
        for i in range(n_pts):
            t = i / float(n_pts - 1)
            dist = r_len * (t ** 0.94)
            # Lush organic S-curve billow growing toward trailing tip
            env = (t ** 1.05) * (1.0 - 0.08 * t)
            wave = (
                36.0 * math.sin(tau - 4.4 * t - r_idx * 1.35 - lag * 1.4)
                + 15.0 * math.sin(2.0 * tau - 7.8 * t + r_idx * 0.95)
                + 6.5 * math.cos(3.0 * tau - 10.5 * t)
            ) * env * sc
            splay = lat_off * (0.68 * t - 0.52 * (t ** 2))
            qx = start_x + tx * dist + px * (wave + splay)
            qy = start_y + ty * dist + py * (wave + splay)
            centerline.append(_clamp_pt(qx, qy, bounds=bounds, margin=14.0))
            w_t = w_start * ((1.0 - t) ** 1.20) + w_end * t
            widths.append(max(1.8, w_t))

        outer_d = _build_ribbon_polygon(centerline, widths)
        inner_widths = [max(0.9, w * 0.48) for w in widths]
        inner_d = _build_ribbon_polygon(centerline, inner_widths)
        edge_top = []
        edge_bot = []
        for idx_p, (pt_x, pt_y) in enumerate(centerline):
            w_h = widths[idx_p] * 0.44
            edge_top.append(_clamp_pt(pt_x + px * w_h, pt_y + py * w_h, bounds=bounds, margin=14.0))
            edge_bot.append(_clamp_pt(pt_x - px * w_h, pt_y - py * w_h, bounds=bounds, margin=14.0))
        zari_top = _polyline_path(edge_top)
        zari_bot = _polyline_path(edge_bot)

        fill_c = primary if r_idx != 1 else secondary
        fold_c = secondary if r_idx != 1 else primary
        op_r = 0.94 if r_idx == 0 else (0.86 if r_idx == 1 else 0.80)
        parts.append(
            f'<g opacity="{_fmt(op_r)}">'
            f'<path d="{outer_d}" fill="{fill_c}" stroke="{INK}" stroke-width="{_fmt(1.65 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{inner_d}" fill="{fold_c}" opacity="0.56"/>'
            f'<path d="{zari_top}" fill="none" stroke="{gold_trim}" stroke-width="{_fmt(2.2 * sc)}" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="{zari_bot}" fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(1.3 * sc)}" stroke-linecap="round" opacity="0.68"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def _birdseye_cloud_break_shockwaves_svg(
    mode: str,
    phase: float,
    cx: float,
    cy: float,
    direction: int,
    scale: float,
    uid: str,
    bounds: Optional[Tuple[float, float]] = None,
    realm: str = "ocean_lanka",
) -> str:
    """Render foreshortened bird's-eye cloud-break ring shockwaves & golden aerial slipstream."""
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    sc = max(0.25, _sanitize_float(scale, 1.0))

    vx, vy = _flight_unit_vector(m, d, "birdseye")
    tx, ty = -vx, -vy
    px, py = -ty, tx
    ang_deg = math.degrees(math.atan2(vy, vx))

    parts: List[str] = [f'<g id="{uid}_birdseye_shockwaves">']

    # 3 staggered expanding elliptical cloud-break rings trailing behind the flyer
    for ri in range(3):
        rp = (p + ri * 0.33) % 1.0
        trail_d = (22.0 + rp * 175.0) * sc
        rcx, rcy = _clamp_pt(
            _sanitize_float(cx, 640.0) + tx * trail_d,
            _sanitize_float(cy, 300.0) + ty * trail_d,
            bounds=bounds,
            margin=24.0,
        )
        rx_ring = (30.0 + rp * 48.0) * sc
        ry_ring = (72.0 + rp * 124.0) * sc
        op_ring = _clamp(0.76 * (1.0 - rp * 0.78), 0.12, 0.76)
        sw_outer = max(1.8, (6.2 - 3.0 * rp) * sc)
        sw_inner = max(1.1, (2.8 - 1.2 * rp) * sc)
        ring_col = SOLAR_HALO if realm == "swarga_rings" else WARM_WHITE
        glow_col = DIVINE_AMBER if realm == "swarga_rings" else GOLD_GLINT

        parts.append(
            f'<g transform="rotate({_fmt(ang_deg)} {_fmt(rcx)} {_fmt(rcy)})" opacity="{_fmt(op_ring)}">'
            f'<ellipse cx="{_fmt(rcx)}" cy="{_fmt(rcy)}" rx="{_fmt(rx_ring)}" ry="{_fmt(ry_ring)}" '
            f'fill="none" stroke="{ring_col}" stroke-width="{_fmt(sw_outer)}" '
            f'stroke-dasharray="{_fmt(32.0 * sc)} {_fmt(12.0 * sc)} {_fmt(18.0 * sc)} {_fmt(10.0 * sc)}" '
            f'stroke-linecap="round"/>'
            f'<ellipse cx="{_fmt(rcx)}" cy="{_fmt(rcy)}" rx="{_fmt(rx_ring * 0.85)}" ry="{_fmt(ry_ring * 0.87)}" '
            f'fill="none" stroke="{glow_col}" stroke-width="{_fmt(sw_inner)}" '
            f'stroke-dasharray="{_fmt(22.0 * sc)} {_fmt(14.0 * sc)}" stroke-linecap="round" opacity="0.86"/>'
            f'</g>'
        )

    # Diagonal golden slipstream speed-arcs & radiant motes along the bird's-eye wake
    for si in range(6):
        side_s = (-1.0 if si % 2 == 0 else 1.0) * (30.0 + (si // 2) * 38.0) * sc
        sp = (p * 1.6 + si * 0.17) % 1.0
        d0 = (-20.0 + sp * 78.0) * sc
        d1 = d0 + (108.0 + (si % 3) * 36.0) * sc
        x0, y0 = _clamp_pt(cx + tx * d0 + px * side_s, cy + ty * d0 + py * side_s, bounds=bounds, margin=16.0)
        x1, y1 = _clamp_pt(cx + tx * d1 + px * (side_s * 1.15), cy + ty * d1 + py * (side_s * 1.15), bounds=bounds, margin=16.0)
        op_s = _clamp(0.62 * (1.0 - abs(sp - 0.5) * 1.35), 0.16, 0.62)
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{SOLAR_HALO if si % 2 == 0 else GOLD_BRIGHT}" '
            f'stroke-width="{_fmt((2.6 if si % 2 == 0 else 1.8) * sc)}" '
            f'stroke-linecap="round" opacity="{_fmt(op_s)}"/>'
        )
        mx, my = _clamp_pt(
            cx + tx * (d0 + (d1 - d0) * 0.45) + px * (side_s * 1.08),
            cy + ty * (d0 + (d1 - d0) * 0.45) + py * (side_s * 1.08),
            bounds=bounds,
            margin=16.0,
        )
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt((3.6 - 0.4 * (si % 3)) * sc)}" '
            f'fill="{DIVINE_AMBER if si % 2 == 0 else WARM_WHITE}" opacity="{_fmt(op_s * 1.15)}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def flight_fx_svg(
    mode: str = "soar_glide",
    phase: float = 0.5,
    cx: float = 640.0,
    cy: float = 300.0,
    direction: int = 1,
    altitude: float = 120.0,
    scale: float = 1.0,
    uid: Optional[str] = None,
    scarf_colors: Optional[Tuple[str, str, str]] = None,
    ground_y: Optional[float] = None,
    view: str = "side",
    show_scarves: Union[str, bool] = "auto",
    canon: Optional[str] = None,
) -> str:
    """Render complete warm-crayon celestial flight FX as an embeddable SVG `<g>` group.

    Supports all 3 camera views (`"front"`, `"3/4"`, and `"side"`):
    - `"side"`: profile trailing scarf ribbons, aerodynamic slipstreams, cloud wisps & shadow.
    - `"3/4"`: depth-layered diagonal scarf ribbons streaming back-and-away, perspective
      diagonal slipstreams, depth-layered cloud wisps & altitude-scaled shadow.
    - `"front"`: symmetric twin billowing scarf ribbons behind shoulders, radial wind-stream
      lines, framing cloud wisps & centered ground shadow below.
    """
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    alt = max(0.0, _sanitize_float(altitude, 120.0))
    sc = max(0.25, _sanitize_float(scale, 1.0))
    v = _norm_view(view)
    fx_uid = _clean_uid(uid, prefix="cfx")
    _def_sc = (SAFFRON, VERMILION, GOLD_BRIGHT)
    if isinstance(scarf_colors, (list, tuple)) and len(scarf_colors) >= 1:
        _sc_vals = [str(c) if c else _def_sc[i] for i, c in enumerate(scarf_colors[:3])]
        while len(_sc_vals) < 3:
            _sc_vals.append(_def_sc[len(_sc_vals)])
        scols = (_sc_vals[0], _sc_vals[1], _sc_vals[2])
    else:
        scols = _def_sc

    eff_ground_y = (
        _sanitize_float(ground_y, cy + 195.0 * sc + alt * 0.72)
        if ground_y is not None
        else min(688.0, cy + 185.0 * sc + alt * 0.65)
    )
    if v == "front":
        sh_offset = (8.0 * d * sc) if m == "aerial_bank_turn" else 0.0
    elif v == "3/4":
        sh_offset = (-12.0 * d * sc) if m in ("soar_glide", "rapid_swoop_dive", "aerial_bank_turn") else 0.0
    else:
        sh_offset = (18.0 * d * sc) if m in ("rapid_swoop_dive", "aerial_bank_turn") else 0.0

    use_scarves = _resolve_show_scarves(show_scarves, canon)
    parts: List[str] = [f'<g id="{fx_uid}_root">']
    if v == "birdseye":
        b_realm = _resolve_birdseye_realm(canon or "hanuman", mode=m, realm="auto")
        parts.append(_birdseye_overhead_shadow_svg(cx, cy, alt, sc, d, m, fx_uid, realm=b_realm))
        parts.append(_birdseye_cloud_break_shockwaves_svg(m, p, cx, cy, d, sc, fx_uid, realm=b_realm))
        parts.append(_birdseye_perspective_ribbons_svg(m, p, cx, cy, d, sc, fx_uid, scols, canon=canon))
        parts.append(_cloud_wisps_and_motes_svg(m, p, cx, cy, d, sc, fx_uid, view="3/4"))
    else:
        parts.append(_ground_shadow_svg(cx, eff_ground_y, alt, sc, fx_uid, x_offset=sh_offset))
        parts.append(_wind_slipstreams_svg(m, p, cx, cy, d, sc, fx_uid, view=v))
        if use_scarves:
            parts.append(_scarf_ribbons_svg(m, p, cx, cy, d, sc, fx_uid, scols, view=v, canon=canon))
        else:
            parts.append(_aerodynamic_wake_svg(m, p, cx, cy, d, sc, fx_uid, view=v))
        parts.append(_cloud_wisps_and_motes_svg(m, p, cx, cy, d, sc, fx_uid, view=v))
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. Character Builder & Stabilizer (Compatible with All Registered Canons)
# ---------------------------------------------------------------------------


def _resolve_canon_name(canon: str) -> str:
    raw = str(canon or "hanuman").strip().lower().replace(" ", "_")
    return _CANON_ALIASES.get(raw, raw)


def _sculpt_soaring_saree_drape(char_obj: Any, pose: Optional[Dict[str, Any]] = None) -> None:
    """Sculpt organically wind-swept 3/4 & side soaring saree pleats with visible bare feet & golden anklets.

    Replaces the stiff rectangular standing saree skirt on flying devis (Durga, Lakshmi,
    Parvati, Saraswati, etc.) with a graceful, tapered wind-swept pleated saree trail
    streaming backward along the flight vector with golden zari hem ripples and cleanly
    visible ankles/feet (zero rigid block, zero border clipping).
    """
    p_info = pose if isinstance(pose, dict) else {}
    phase = _sanitize_phase(p_info.get("phase", 0.5), default=0.5)
    tau = 2.0 * math.pi * phase
    mode = _norm_mode(p_info.get("mode", "soar_glide"))

    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for fig in targets:
        layers = getattr(fig, "layers", None)
        if not isinstance(layers, dict):
            continue
        if getattr(fig, "lower", "none") != "sari":
            continue
        view_name = getattr(fig, "view", "front")
        if view_name not in ("three_quarter", "side"):
            continue

        lc = str(getattr(fig, "lc", CRIMSON_SILK) or CRIMSON_SILK)
        tr = str(getattr(fig, "trim", TEMPLE_GOLD) or TEMPLE_GOLD)
        by = _sanitize_float(getattr(fig, "by", 1330.0), 1330.0)
        bw = max(95.0, _sanitize_float(getattr(fig, "bw", 140.0), 140.0))

        # Harmonize fold shadow & highlight with the figure's saree color
        lc_low = lc.lower()
        if lc_low in (IVORY.lower(), WARM_WHITE.lower(), BUTTER_CREAM.lower(), PARCHMENT.lower()):
            fold_shade = SANDSTONE
            fold_hi = SOLAR_HALO
            shade_op = "0.42"
        elif lc_low in (LOTUS_ROSE.lower(), LOTUS_BLUSH.lower()):
            fold_shade = CRIMSON_SILK
            fold_hi = LOTUS_BLUSH
            shade_op = "0.46"
        else:
            fold_shade = KUMKUM_RED
            fold_hi = VERMILION
            shade_op = "0.52"

        flutter_a = 14.0 * math.sin(tau - 0.55) + 5.5 * math.sin(2.0 * tau - 1.15)
        flutter_b = 11.0 * math.cos(tau - 1.15) + 4.0 * math.sin(2.0 * tau - 1.80)

        wy = by - 106.0
        wx_back = 540.0 - bw * 0.88
        wx_front = 540.0 + bw * 0.84

        is_forward_soar = mode in ("soar_glide", "rapid_swoop_dive", "aerial_bank_turn")
        if is_forward_soar:
            speed_sweep = 1.18 if mode == "rapid_swoop_dive" else (1.08 if mode == "aerial_bank_turn" else 1.04)
            # Front hem hugs the tucked thigh smoothly and lifts well above BOTH ankles (y~1612..1794)
            front_hem_x = 540.0 + 28.0 - (24.0 * speed_sweep)
            front_hem_y = by + 186.0 + flutter_a * 0.22

            # Tapered wind-swept trailing silk tip streaming backward along the flight vector
            tip_x = 540.0 - (365.0 * speed_sweep) + flutter_a * 1.15
            tip_y = by + 178.0 + flutter_b * 1.05

            # Build 7-point undulating bottom hem from front_hem -> tip (graceful wind ripples)
            hem_pts: List[Tuple[float, float]] = []
            hem_inner_pts: List[Tuple[float, float]] = []
            n_hem = 7
            for i in range(n_hem):
                u = i / float(n_hem - 1)
                hx = front_hem_x + (tip_x - front_hem_x) * u
                # Gentle arched scoop over the calves so ankles/feet remain 100% uncovered,
                # plus progressive sinusoidal wind ripples toward the trailing tip
                arch = 54.0 * math.sin(math.pi * (u ** 0.85)) * (1.0 - 0.35 * u)
                ripple = (10.0 + 18.0 * (u ** 1.25)) * math.sin(u * 2.5 * math.pi - tau * 1.65 - 0.45)
                hy = front_hem_y + (tip_y - front_hem_y) * u + arch + ripple
                hem_pts.append((hx, hy))
                # Inner zari thread offset cleanly inside the cloth
                hem_inner_pts.append((hx + 4.0 * (1.0 - u), hy - (24.0 - 9.0 * u)))

            # Upper-back trailing edge tapers smoothly from waist-back down to tip_x, tip_y
            up_mid1_x = wx_back - 96.0 * speed_sweep
            up_mid1_y = wy + 68.0 + flutter_b * 0.35
            up_mid2_x = tip_x + 118.0 * speed_sweep
            up_mid2_y = tip_y - 84.0 + flutter_a * 0.65
            tip_top_x = tip_x + 12.0
            tip_top_y = tip_y - 26.0 + flutter_b * 0.45

            # Construct smooth rippling hem path using quadratic midpoints
            def _smooth_open_path(pts_list: List[Tuple[float, float]]) -> str:
                seg = [f"M {pts_list[0][0]:.1f} {pts_list[0][1]:.1f}"]
                for k in range(1, len(pts_list) - 1):
                    mx = 0.5 * (pts_list[k][0] + pts_list[k + 1][0])
                    my = 0.5 * (pts_list[k][1] + pts_list[k + 1][1])
                    seg.append(f"Q {pts_list[k][0]:.1f} {pts_list[k][1]:.1f} {mx:.1f} {my:.1f}")
                seg.append(f"L {pts_list[-1][0]:.1f} {pts_list[-1][1]:.1f}")
                return " ".join(seg)

            hem_d = _smooth_open_path(hem_pts)
            hem_inner_d = _smooth_open_path(hem_inner_pts)
            # Strip leading "M x y " from hem_d to chain directly onto main_d
            hem_chain = hem_d.split(" ", 3)[3]

            main_d = (
                f"M {wx_back:.1f} {wy:.1f} "
                f"L {wx_front:.1f} {wy:.1f} "
                f"C {wx_front + 22.0:.1f} {wy + 92.0:.1f} {front_hem_x + 76.0:.1f} {front_hem_y - 88.0:.1f} {front_hem_x:.1f} {front_hem_y:.1f} "
                f"{hem_chain} "
                f"Q {tip_x - 10.0:.1f} {tip_y - 14.0:.1f} {tip_top_x:.1f} {tip_top_y:.1f} "
                f"C {up_mid2_x:.1f} {up_mid2_y:.1f} {up_mid1_x:.1f} {up_mid1_y:.1f} {wx_back:.1f} {wy:.1f} Z"
            )
            shade_d = (
                f"M {wx_back:.1f} {wy + 12.0:.1f} "
                f"C {up_mid1_x + 12.0:.1f} {up_mid1_y + 10.0:.1f} {up_mid2_x + 10.0:.1f} {up_mid2_y + 16.0:.1f} {tip_top_x:.1f} {tip_top_y:.1f} "
                f"Q {tip_x - 6.0:.1f} {tip_y - 10.0:.1f} {tip_x:.1f} {tip_y:.1f} "
                f"Q {hem_pts[4][0]:.1f} {hem_pts[4][1] - 12.0:.1f} {hem_pts[2][0] - 10.0:.1f} {hem_pts[2][1] - 28.0:.1f} "
                f"C {wx_back + 44.0:.1f} {wy + 165.0:.1f} {wx_back + 62.0:.1f} {wy + 72.0:.1f} {wx_back + 54.0:.1f} {wy + 12.0:.1f} Z"
            )
            pleat_paths: List[str] = []
            for pi, t_frac in enumerate((0.14, 0.30, 0.48, 0.66, 0.82)):
                px0 = wx_back + (wx_front - wx_back) * t_frac
                py0 = wy + 12.0
                # Map pleats progressively along the flowing wind-swept trail
                h_idx = min(n_hem - 1, max(0, int(round((1.0 - t_frac) * (n_hem - 1)))))
                px1 = hem_pts[h_idx][0] + (10.0 if pi > 2 else 2.0)
                py1 = hem_pts[h_idx][1] - (18.0 + 4.0 * (pi % 2))
                pmx = 0.5 * (px0 + px1) - (38.0 * speed_sweep * (1.0 - 0.45 * t_frac))
                pmy = 0.5 * (py0 + py1) + (12.0 - 8.0 * t_frac)
                pleat_paths.append(
                    f'<path d="M {px0:.1f} {py0:.1f} Q {pmx:.1f} {pmy:.1f} {px1:.1f} {py1:.1f}" '
                    f'fill="none" stroke="{fold_shade}" stroke-width="6.0" stroke-linecap="round" opacity="0.58"/>'
                    f'<path d="M {px0 + 7.0:.1f} {py0 + 5.0:.1f} Q {pmx + 8.0:.1f} {pmy - 5.0:.1f} {px1 + 6.0:.1f} {py1 - 6.0:.1f}" '
                    f'fill="none" stroke="{fold_hi}" stroke-width="3.8" stroke-linecap="round" opacity="0.46"/>'
                )
        else:
            # Graceful buoyant downward drape with soft wind-rippled hem for hover_levitate / divine_ascent
            speed_sweep = 0.82 if mode == "divine_ascent" else 0.64
            front_hem_x = 540.0 + 68.0 - (18.0 * speed_sweep)
            front_hem_y = by + 224.0 + flutter_a * 0.25
            mid_hem_x = 540.0 - (52.0 * speed_sweep) + flutter_b * 0.45
            mid_hem_y = by + 278.0 - flutter_a * 0.30
            trail_x = 540.0 - (185.0 * speed_sweep) + flutter_a * 0.90
            trail_y = by + 242.0 + flutter_b * 0.70

            hem_d = (
                f"M {front_hem_x:.1f} {front_hem_y:.1f} "
                f"Q {mid_hem_x + 56.0:.1f} {mid_hem_y + 20.0:.1f} {mid_hem_x:.1f} {mid_hem_y:.1f} "
                f"Q {trail_x + 68.0:.1f} {trail_y + 28.0:.1f} {trail_x:.1f} {trail_y:.1f}"
            )
            hem_inner_d = (
                f"M {front_hem_x - 4.0:.1f} {front_hem_y - 20.0:.1f} "
                f"Q {mid_hem_x + 52.0:.1f} {mid_hem_y - 2.0:.1f} {mid_hem_x - 2.0:.1f} {mid_hem_y - 20.0:.1f} "
                f"Q {trail_x + 68.0:.1f} {trail_y + 6.0:.1f} {trail_x + 6.0:.1f} {trail_y - 18.0:.1f}"
            )
            main_d = (
                f"M {wx_back:.1f} {wy:.1f} "
                f"L {wx_front:.1f} {wy:.1f} "
                f"C {wx_front + 20.0:.1f} {wy + 115.0:.1f} {front_hem_x + 30.0:.1f} {front_hem_y - 72.0:.1f} {front_hem_x:.1f} {front_hem_y:.1f} "
                f"Q {mid_hem_x + 56.0:.1f} {mid_hem_y + 20.0:.1f} {mid_hem_x:.1f} {mid_hem_y:.1f} "
                f"Q {trail_x + 68.0:.1f} {trail_y + 28.0:.1f} {trail_x:.1f} {trail_y:.1f} "
                f"C {trail_x + 28.0:.1f} {trail_y - 110.0:.1f} {wx_back - 28.0:.1f} {wy + 110.0:.1f} {wx_back:.1f} {wy:.1f} Z"
            )
            shade_d = (
                f"M {wx_back:.1f} {wy + 14.0:.1f} "
                f"C {wx_back - 20.0:.1f} {wy + 115.0:.1f} {trail_x + 28.0:.1f} {trail_y - 100.0:.1f} {trail_x:.1f} {trail_y:.1f} "
                f"Q {trail_x + 62.0:.1f} {trail_y + 18.0:.1f} {mid_hem_x - 14.0:.1f} {mid_hem_y - 6.0:.1f} "
                f"C {mid_hem_x - 32.0:.1f} {wy + 190.0:.1f} {wx_back + 44.0:.1f} {wy + 88.0:.1f} {wx_back + 40.0:.1f} {wy + 10.0:.1f} Z"
            )
            pleat_paths = []
            for pi, t_frac in enumerate((0.20, 0.38, 0.56, 0.74)):
                px0 = wx_back + (wx_front - wx_back) * t_frac
                py0 = wy + 12.0
                px1 = trail_x + (front_hem_x - trail_x) * (t_frac * 0.88 + 0.04)
                py1 = trail_y + (front_hem_y - trail_y) * (t_frac * 0.88) + (22.0 if pi in (1, 2) else 4.0)
                pmx = 0.5 * (px0 + px1) - (20.0 * speed_sweep)
                pmy = 0.5 * (py0 + py1) + 16.0
                pleat_paths.append(
                    f'<path d="M {px0:.1f} {py0:.1f} Q {pmx:.1f} {pmy:.1f} {px1:.1f} {py1:.1f}" '
                    f'fill="none" stroke="{fold_shade}" stroke-width="6.0" stroke-linecap="round" opacity="0.56"/>'
                    f'<path d="M {px0 + 7.0:.1f} {py0 + 5.0:.1f} Q {pmx + 8.0:.1f} {pmy - 4.0:.1f} {px1 + 6.0:.1f} {py1 - 5.0:.1f}" '
                    f'fill="none" stroke="{fold_hi}" stroke-width="3.8" stroke-linecap="round" opacity="0.44"/>'
                )

        belt_d = (
            f"M {wx_back - 4.0:.1f} {wy - 6.0:.1f} "
            f"Q 540.0 {wy + 20.0:.1f} {wx_front + 4.0:.1f} {wy - 6.0:.1f} "
            f"L {wx_front + 2.0:.1f} {wy + 24.0:.1f} "
            f"Q 540.0 {wy + 48.0:.1f} {wx_back - 2.0:.1f} {wy + 24.0:.1f} Z"
        )

        drape_markup = (
            f'<g class="soaring-saree-drape">'
            f'<path d="{main_d}" fill="{lc}" stroke="{INK_OUT}" stroke-width="11" stroke-linejoin="round"/>'
            f'<path d="{shade_d}" fill="{fold_shade}" opacity="{shade_op}" stroke="none"/>'
            f'{"".join(pleat_paths)}'
            f'<path d="{hem_d}" fill="none" stroke="{tr}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="{hem_d}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="{hem_inner_d}" fill="none" stroke="{SOLAR_HALO}" stroke-width="5.0" stroke-dasharray="20 12" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="{main_d}" fill="none" stroke="{INK_OUT}" stroke-width="10.5" stroke-linejoin="round"/>'
            f'<path d="{belt_d}" fill="{GOLD_RICH}" stroke="{INK_OUT}" stroke-width="8.5" stroke-linejoin="round"/>'
            f'<circle cx="540" cy="{wy + 16.0:.1f}" r="14" fill="{GOLD_BRIGHT}" stroke="{INK_OUT}" stroke-width="5.5"/>'
            f'<circle cx="540" cy="{wy + 16.0:.1f}" r="6" fill="{VERMILION}" stroke="none"/>'
            f'</g>'
        )
        mirror_fn = getattr(fig, "_mirror", None)
        if callable(mirror_fn):
            drape_markup = mirror_fn(drape_markup)
        layers["lower2"] = [drape_markup]

        # Dynamically anchor payal anklet glints onto the actual rendered ankles (zero floating dots)
        legs_layer = layers.get("legs")
        if isinstance(legs_layer, list) and legs_layer:
            anklet_coords: List[Tuple[float, float]] = []
            for leg_el in legs_layer:
                s_el = str(leg_el)
                if "Q0 10" in s_el or "Q0 11" in s_el:
                    m_tr = re.search(r'translate\(\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*\)', s_el)
                    if m_tr:
                        anklet_coords.append((float(m_tr.group(1)), float(m_tr.group(2))))
            if anklet_coords:
                glint_bits: List[str] = ['<g class="soaring-payal-glints">']
                for ax_g, ay_g in anklet_coords[:2]:
                    glint_bits.append(
                        f'<circle cx="{ax_g + 4.0:.1f}" cy="{ay_g + 2.0:.1f}" r="7.0" '
                        f'fill="{GOLD_BRIGHT}" stroke="{INK_OUT}" stroke-width="3.0"/>'
                        f'<circle cx="{ax_g + 16.0:.1f}" cy="{ay_g:.1f}" r="4.8" '
                        f'fill="{SOLAR_HALO}" stroke="none"/>'
                    )
                glint_bits.append("</g>")
                # Note: anklet_coords were read from already-mirrored legs_layer, so do NOT double-mirror
                legs_layer.append("".join(glint_bits))

def _sanjeevani_mountain_svg(cx: float, cy: float, scale: float = 1.0, phase: float = 0.5, uid: str = "sanj") -> str:
    """Render the iconic glowing Dronagiri / Sanjeevani mountain peak cradled on Hanuman's palm."""
    s = max(0.3, _sanitize_float(scale, 1.0))
    p = _sanitize_phase(phase, default=0.5)
    tau = 2.0 * math.pi * p
    pulse = 0.85 + 0.15 * math.sin(tau)

    def pt(dx: float, dy: float) -> str:
        return f"{cx + dx * s:.1f} {cy + dy * s:.1f}"

    parts: List[str] = [f'<g id="{uid}_sanjeevani_peak">']
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy - 145.0 * s:.1f}" rx="{235.0 * s:.1f}" ry="{185.0 * s:.1f}" '
        f'fill="{DIVINE_AMBER}" opacity="{0.26 * pulse:.3f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy - 155.0 * s:.1f}" rx="{165.0 * s:.1f}" ry="{130.0 * s:.1f}" '
        f'fill="{SOLAR_HALO}" opacity="{0.36 * pulse:.3f}"/>'
    )
    rock_d = (
        f"M {pt(-155, -24)} "
        f"L {pt(-192, -92)} L {pt(-136, -158)} L {pt(-98, -228)} "
        f"L {pt(-28, -315)} L {pt(14, -342)} L {pt(64, -264)} "
        f"L {pt(126, -214)} L {pt(184, -124)} L {pt(158, -32)} "
        f"Q {pt(68, 12)} {pt(0, 14)} Q {pt(-78, 12)} {pt(-155, -24)} Z"
    )
    shade_d = (
        f"M {pt(-155, -24)} L {pt(-192, -92)} L {pt(-136, -158)} L {pt(-98, -228)} "
        f"L {pt(-28, -315)} L {pt(14, -342)} L {pt(-12, -196)} L {pt(-52, -112)} "
        f"L {pt(-14, 12)} Q {pt(-82, 10)} {pt(-155, -24)} Z"
    )
    sunlit_d = (
        f"M {pt(14, -342)} L {pt(64, -264)} L {pt(126, -214)} L {pt(184, -124)} "
        f"L {pt(158, -32)} L {pt(62, -62)} L {pt(28, -172)} Z"
    )
    parts.append(
        f'<path d="{rock_d}" fill="{BURNT_SIENNA}" stroke="{INK_OUT}" stroke-width="{11.0 * s:.1f}" stroke-linejoin="round"/>'
        f'<path d="{shade_d}" fill="{BARK_UMBER}" opacity="0.72" stroke="none"/>'
        f'<path d="{sunlit_d}" fill="{SANDSTONE}" opacity="0.62" stroke="none"/>'
    )
    herb_terraces = [
        f"M {pt(-132, -152)} Q {pt(-84, -182)} {pt(-32, -156)} Q {pt(-64, -118)} {pt(-126, -118)} Z",
        f"M {pt(-46, -278)} Q {pt(12, -322)} {pt(58, -256)} Q {pt(14, -222)} {pt(-42, -238)} Z",
        f"M {pt(22, -194)} Q {pt(88, -218)} {pt(142, -148)} Q {pt(84, -124)} {pt(26, -152)} Z",
        f"M {pt(-92, -74)} Q {pt(-12, -104)} {pt(88, -66)} Q {pt(22, -32)} {pt(-78, -38)} Z",
    ]
    for hi, hd in enumerate(herb_terraces):
        hcol = FOREST_LEAF if hi % 2 == 0 else MEADOW_MOSS
        parts.append(
            f'<path d="{hd}" fill="{hcol}" stroke="{SEPIA_UMBER}" stroke-width="{5.5 * s:.1f}" stroke-linejoin="round"/>'
        )
    parts.append(
        f'<path d="M {pt(-88, -110)} L {pt(-56, -54)} M {pt(44, -138)} L {pt(92, -76)} '
        f'M {pt(-18, -232)} L {pt(8, -162)}" fill="none" stroke="{SEPIA_UMBER}" '
        f'stroke-width="{5.2 * s:.1f}" stroke-linecap="round" opacity="0.58"/>'
    )
    herbs = [
        (-14, -304, 15.0), (24, -274, 13.0), (-74, -164, 12.5),
        (74, -178, 14.0), (4, -148, 13.5), (-32, -78, 11.5), (108, -116, 11.0),
    ]
    for idx_h, (hx, hy, hr) in enumerate(herbs):
        tw = 0.72 + 0.28 * math.sin(tau * 1.5 + idx_h * 1.1)
        parts.append(
            f'<circle cx="{cx + hx * s:.1f}" cy="{cy + hy * s:.1f}" r="{hr * 1.75 * s:.1f}" '
            f'fill="{DIVINE_AMBER}" opacity="{0.42 * tw:.3f}"/>'
            f'<circle cx="{cx + hx * s:.1f}" cy="{cy + hy * s:.1f}" r="{hr * s:.1f}" '
            f'fill="{SOLAR_HALO}" stroke="{SACRED_FLAME}" stroke-width="{3.2 * s:.1f}"/>'
        )
    parts.append(
        f'<path d="M {pt(-176, -42)} Q {pt(-96, -12)} {pt(-18, -26)} Q {pt(76, -8)} {pt(172, -46)}" '
        f'fill="none" stroke="{WARM_WHITE}" stroke-width="{18.0 * s:.1f}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M {pt(-162, -38)} Q {pt(-78, -14)} {pt(14, -24)} Q {pt(96, -14)} {pt(158, -40)}" '
        f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{6.5 * s:.1f}" stroke-linecap="round" opacity="0.78"/>'
    )
    parts.append(
        f'<path d="{rock_d}" fill="none" stroke="{INK_OUT}" stroke-width="{10.0 * s:.1f}" stroke-linejoin="round"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _apply_sanjeevani_carry_pose(char_obj: Any, pose: Dict[str, Any], uid: str) -> None:
    """Raise Hanuman's free palm overhead and anchor the glowing Sanjeevani mountain peak directly onto it."""
    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    phase = _sanitize_phase(pose.get("phase", 0.5), default=0.5)
    for fig in targets:
        arms = getattr(fig, "arms", None)
        layers = getattr(fig, "layers", None)
        arms_fn = getattr(fig, "_arms", None)
        if not (isinstance(arms, list) and isinstance(layers, dict) and callable(arms_fn)):
            continue
        free_arm = None
        for a in arms:
            if not getattr(a, "hold", None):
                free_arm = a
                break
        if free_arm is None and arms:
            free_arm = arms[0]
        if free_arm is not None:
            v = _norm_view(pose.get("view", getattr(fig, "view", "3/4")))
            if v == "side":
                free_arm.upper = 132.0
                free_arm.fore = 152.0
            else:
                free_arm.upper = 144.0
                free_arm.fore = 166.0
            for lay_key in ("arms_back", "arms", "hands"):
                if lay_key in layers:
                    layers[lay_key] = []
            arms_fn()

        # Derive (palm_x, palm_y) directly from free_arm forward-kinematics wrist endpoint
        fig_view = str(getattr(fig, "view", "front") or "front").lower().strip()
        palm_x, palm_y = 248.0, 575.0
        apply_mirror = True
        if free_arm is not None:
            fd_f = getattr(fig, "facing", 1)
            is_kid = getattr(fig, "age", "adult") in ("child", "infant")
            af = (0.78 if getattr(fig, "age", "adult") == "infant" else 0.84) if is_kid else 1.0
            droop = float(getattr(fig, "_bt_droop", 0.0) or 0.0)
            if fig_view == "side":
                apply_mirror = False
                bm_fn = getattr(fig, "_body_metrics_side", None)
                bm = bm_fn() if callable(bm_fn) else {"db": 0.0, "bx_sh": 520.0, "chest_x": 560.0}
                is_far = (free_arm.sd == fd_f) or getattr(free_arm, "back", False)
                ul_s = free_arm.ul * af
                fl_s = free_arm.fl * af
                if getattr(fig, "_bt_active", False) and not is_kid:
                    _sh_cx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
                    sx_s = _sh_cx + (fd_f * 14.0 if is_far else -fd_f * 14.0)
                    sy_s = 982.0 + free_arm.dy + droop
                else:
                    sx_s = 540.0 + (fd_f * (14.0 + 14.0 * bm.get("db", 0.0)) if is_far else -fd_f * (14.0 + 12.0 * bm.get("db", 0.0)))
                    sy_s = 982.0 + free_arm.dy
                if is_kid:
                    sy_s = 905.0 + (sy_s - 905.0) * 0.88
                prof = (getattr(fig, "legs", None) or {}).get("profile", 0)
                u_ang = (free_arm.sd * free_arm.upper) * fd_f
                if prof:
                    f_ang = u_ang + (22.0 if u_ang > 4.0 else 12.0)
                else:
                    raw_f = (free_arm.sd * free_arm.fore) * fd_f
                    if (free_arm.sd * fd_f) < 0 and free_arm.fore > free_arm.upper:
                        f_ang = min(u_ang - 6.0, raw_f)
                    else:
                        f_ang = max(u_ang + 6.0, raw_f)
                ex_s = sx_s + fd_f * ul_s * math.sin(math.radians(u_ang))
                ey_s = sy_s + ul_s * math.cos(math.radians(u_ang))
                wx_s = ex_s + fd_f * fl_s * math.sin(math.radians(f_ang))
                wy_s = ey_s + fl_s * math.cos(math.radians(f_ang))
                palm_x, palm_y = wx_s, wy_s - 18.0
            elif fig_view == "three_quarter":
                is_far = (free_arm.sd == fd_f) or getattr(free_arm, "back", False)
                sw_val = float(getattr(fig, "sw", 148.0))
                sw_a = (sw_val * (0.72 if is_far else 0.94)) - (10.0 if is_kid else 6.0)
                _ul0, _fl0 = free_arm.ul, free_arm.fl
                free_arm.ul, free_arm.fl = _ul0 * af, _fl0 * af
                S_j, _, W_j = free_arm.joints(sw_a)
                free_arm.ul, free_arm.fl = _ul0, _fl0
                wy_q = W_j[1] + ((905.0 + (S_j[1] - 905.0) * 0.88) - S_j[1] if is_kid else droop)
                palm_x, palm_y = W_j[0], wy_q - 18.0
            else:
                sw_val = float(getattr(fig, "sw", 148.0))
                sw_a = (sw_val - 10.0 if sw_val != 148.0 else 140.0) if is_kid else (sw_val - 8.0 if sw_val != 148.0 else 140.0)
                _ul0, _fl0 = free_arm.ul, free_arm.fl
                free_arm.ul, free_arm.fl = _ul0 * af, _fl0 * af
                S_j, _, W_j = free_arm.joints(sw_a)
                free_arm.ul, free_arm.fl = _ul0, _fl0
                wy_f = W_j[1] + ((905.0 + (S_j[1] - 905.0) * 0.88) - S_j[1] if is_kid else droop)
                palm_x, palm_y = W_j[0], wy_f - 18.0

        mtn_svg = _sanjeevani_mountain_svg(palm_x, palm_y, scale=1.02, phase=phase, uid=uid)
        mirror_fn = getattr(fig, "_mirror", None)
        if apply_mirror and callable(mirror_fn):
            mtn_svg = mirror_fn(mtn_svg)
        layers.setdefault("top", []).append(mtn_svg)
        break


def _stabilize_flight_lower_drape(char_obj: Any, pose: Optional[Dict[str, Any]] = None) -> None:
    """Keep dhoti/sari lower garment compact & pleated during airborne leg tucks, and sculpt soaring sarees."""
    _sculpt_soaring_saree_drape(char_obj, pose=pose)
    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for fig in targets:
        legs = getattr(fig, "legs", None)
        layers = getattr(fig, "layers", None)
        lower_fn = getattr(fig, "_lower_side", None)
        if not (isinstance(legs, dict) and isinstance(layers, dict) and callable(lower_fn)):
            continue
        if getattr(fig, "view", "front") != "side":
            continue
        if getattr(fig, "lower", "none") not in ("dhoti", "skirt", "tiger"):
            continue
        orig_legs = {k: (dict(v) if isinstance(v, dict) else v) for k, v in legs.items()}
        clamped_legs: Dict[str, Any] = {}
        needs_clamp = False
        for k, v in orig_legs.items():
            if isinstance(v, dict) and "thigh" in v:
                th = _sanitize_float(v["thigh"], 0.0)
                if abs(th) > 28.0:
                    needs_clamp = True
                nv = dict(v)
                nv["thigh"] = _clamp(th, -24.0, 28.0)
                clamped_legs[k] = nv
            else:
                clamped_legs[k] = v
        if not needs_clamp:
            continue
        try:
            fig.legs = clamped_legs
            layers["lower2"] = []
            lower_fn()
        finally:
            fig.legs = orig_legs


def _apply_multi_arm_flight_pose(
    char_obj: Any,
    pose: Dict[str, Any],
    canon: str,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> None:
    """Articulate multi-armed deity limbs aerodynamically (or retract extra arms cleanly)."""
    cname = _resolve_canon_name(canon)
    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for fig in targets:
        arms = getattr(fig, "arms", None)
        layers = getattr(fig, "layers", None)
        arms_fn = getattr(fig, "_arms", None)
        if not (isinstance(arms, list) and isinstance(layers, dict) and callable(arms_fn)):
            continue
        if len(arms) <= 2 and cname not in MULTI_ARM_DEITIES:
            continue

        v = _norm_view(pose.get("view", getattr(fig, "view", "side")))
        d = _norm_direction(pose.get("direction", getattr(fig, "facing", 1)))
        m = _norm_mode(pose.get("mode", "soar_glide"))
        p = _sanitize_phase(pose.get("phase", 0.5), default=0.5)
        rt = _clamp(_sanitize_float(retract_t, 1.0), 0.0, 1.0)

        # Optional clean retraction of extra arms via selective_arm_control
        if bool(retract_extra_arms) and len(arms) > 2:
            left_cands = [i for i, a in enumerate(arms) if getattr(a, "sd", -1) < 0 and not getattr(a, "back", False)]
            right_cands = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0 and not getattr(a, "back", False)]
            if not left_cands:
                left_cands = [i for i, a in enumerate(arms) if getattr(a, "sd", -1) < 0]
            if not right_cands:
                right_cands = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0]
            l_idx = left_cands[0] if left_cands else 0
            r_idx = right_cands[0] if right_cands else (1 if len(arms) > 1 else 0)
            keep_ids = [l_idx] + ([r_idx] if r_idx != l_idx else [])
            try:
                import selective_arm_control as sac
                fig_view = "three_quarter" if v == "3/4" else v
                retracted = sac.apply_arm_retraction(
                    arms,
                    keep_indices=keep_ids,
                    retract_t=rt,
                    view=fig_view,
                    facing=d,
                )
                if retracted:
                    arms = list(retracted)
                    fig.arms = arms
            except Exception:
                arms = [arms[i] for i in keep_ids if i < len(arms)]
                fig.arms = arms

        art = multi_arm_flight_articulation(
            mode=m,
            phase=p,
            direction=d,
            view=v,
            arm_count=len(arms),
            retract_extra_arms=bool(retract_extra_arms),
            retract_t=rt,
        )
        # Pair articulation specs cleanly by arm side (sd) & tier
        left_specs = [sp for sp in art["arms"] if sp["sd"] < 0]
        right_specs = [sp for sp in art["arms"] if sp["sd"] > 0]
        li = 0
        ri = 0
        for a in arms:
            sd = getattr(a, "sd", -1)
            if sd < 0:
                sp = left_specs[min(li, len(left_specs) - 1)] if left_specs else art["arms"][0]
                li += 1
            else:
                sp = right_specs[min(ri, len(right_specs) - 1)] if right_specs else art["arms"][-1]
                ri += 1
            a.upper = sp["upper"]
            a.fore = sp["fore"]
            if hasattr(a, "dy"):
                a.dy = _sanitize_float(getattr(a, "dy", 0.0), 0.0) + sp["dy_delta"] * 0.65
            if hasattr(a, "hold_angle") and getattr(a, "hold", None):
                a.hold_angle = _sanitize_float(getattr(a, "hold_angle", 0.0), 0.0) + sp["hold_angle_delta"]

        # Rebuild arm & hand layers cleanly with the new aerodynamic multi-arm poses
        for lay_key in ("arms_back", "arms", "hands"):
            if lay_key in layers:
                layers[lay_key] = []
        arms_fn()


def _build_flying_character(
    canon: str,
    pose: Dict[str, Any],
    uid: str,
    unarmed: bool = False,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
    carry_sanjeevani: bool = False,
) -> Any:
    """Build any registered celestial being with natural flight pose parameters."""
    import kit_registry

    cname = _resolve_canon_name(canon)
    try:
        builder = kit_registry.get_character(cname)
    except Exception:
        builder = kit_registry.get_character("hanuman")

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    # Pass sanitized pose_dict (cloth_sway / pallu_sway clamped for clean drapery)
    hook_pose = dict(pose)
    hook_pose["cloth_sway"] = _clamp(_sanitize_float(hook_pose.get("cloth_sway"), 0.0), -14.0, 14.0)
    hook_pose["pallu_sway"] = _clamp(_sanitize_float(hook_pose.get("pallu_sway"), 0.0), -16.0, 16.0)

    _raw_pose_view = pose.get("char_view", pose.get("view", "side"))
    _builder_view = "3/4" if _raw_pose_view == "birdseye" else _raw_pose_view
    desired: Dict[str, Any] = {
        "uid": uid,
        "view": _builder_view,
        "facing": pose.get("facing", 1),
        "pose_dict": hook_pose,
        "hide_hand_weapon": bool(unarmed),
    }
    if "em" in params:
        desired["em"] = pose.get("expression", "calm")
    if "arm_swings" in params and pose.get("arm_swings"):
        desired["arm_swings"] = pose["arm_swings"]

    call_kw: Dict[str, Any] = {}
    for k, v in desired.items():
        if k in params or has_varkw:
            call_kw[k] = v

    char_obj = builder(**call_kw)
    _stabilize_flight_lower_drape(char_obj, pose=pose)
    _apply_multi_arm_flight_pose(
        char_obj,
        pose=pose,
        canon=cname,
        retract_extra_arms=retract_extra_arms,
        retract_t=retract_t,
    )
    if bool(carry_sanjeevani) and cname == "hanuman":
        _apply_sanjeevani_carry_pose(char_obj, pose=pose, uid=uid)
    return char_obj


def _safe_place_character(
    char_obj: Any, x: float, y: float, scale: float = 1.0, flip: bool = False
) -> Any:
    place_fn = getattr(char_obj, "place", None)
    if not callable(place_fn):
        return char_obj
    try:
        return place_fn(x, y, scale=scale, flip=flip)
    except TypeError:
        try:
            return place_fn(x, y, scale, flip)
        except TypeError:
            return place_fn(x, y, scale)


def _extract_character_svg(char_obj: Any) -> str:
    svg_fn = getattr(char_obj, "svg", None)
    if callable(svg_fn):
        return str(svg_fn())
    return str(char_obj)


# ---------------------------------------------------------------------------
# 4. Warm-Crayon Parallax Sky & Cloudscape Backdrop (3-View Depth)
# ---------------------------------------------------------------------------


def _crayon_cirrus_wisp_svg(
    cx: float,
    cy: float,
    w: float,
    h: float,
    opacity: float = 0.44,
) -> str:
    """Render a soft high-altitude warm-crayon cirrus streak (Layer 1 slow parallax)."""
    return (
        f'<g opacity="{_fmt(opacity)}">'
        f'<path d="M {_fmt(cx - w * 0.5)} {_fmt(cy)} '
        f'Q {_fmt(cx - w * 0.15)} {_fmt(cy - h)} {_fmt(cx + w * 0.18)} {_fmt(cy - h * 0.25)} '
        f'T {_fmt(cx + w * 0.5)} {_fmt(cy + h * 0.12)}" '
        f'fill="none" stroke="{WARM_WHITE}" stroke-width="{_fmt(max(2.0, h * 0.55))}" '
        f'stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M {_fmt(cx - w * 0.38)} {_fmt(cy + h * 0.22)} '
        f'Q {_fmt(cx)} {_fmt(cy - h * 0.35)} {_fmt(cx + w * 0.42)} {_fmt(cy + h * 0.26)}" '
        f'fill="none" stroke="{MORNING_PEACH}" stroke-width="{_fmt(max(1.4, h * 0.32))}" '
        f'stroke-linecap="round" opacity="0.52"/>'
        f'</g>'
    )


def _crayon_cloud_bank_svg(
    cx: float,
    cy: float,
    w: float,
    h: float,
    shade_col: str,
    opacity: float = 0.88,
) -> str:
    """Render a painterly multi-puff warm-crayon cumulus cloud cluster with sunlit crown & warm parchment volume."""
    return (
        f'<g opacity="{_fmt(opacity)}">'
        # Soft atmospheric underside shadow
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + h * 0.28)}" '
        f'rx="{_fmt(w * 0.54)}" ry="{_fmt(h * 0.34)}" fill="{shade_col}" opacity="0.30"/>'
        # Warm-parchment / peach mid-base volume
        f'<ellipse cx="{_fmt(cx - w * 0.14)}" cy="{_fmt(cy + h * 0.14)}" '
        f'rx="{_fmt(w * 0.38)}" ry="{_fmt(h * 0.36)}" fill="{PARCHMENT}"/>'
        f'<ellipse cx="{_fmt(cx + w * 0.18)}" cy="{_fmt(cy + h * 0.16)}" '
        f'rx="{_fmt(w * 0.34)}" ry="{_fmt(h * 0.34)}" fill="{MORNING_HAZE}"/>'
        # Sculpted billowing cumulus puffs (5 asymmetric domes instead of flat pancakes)
        f'<ellipse cx="{_fmt(cx - w * 0.32)}" cy="{_fmt(cy + h * 0.06)}" '
        f'rx="{_fmt(w * 0.22)}" ry="{_fmt(h * 0.38)}" fill="{IVORY}"/>'
        f'<ellipse cx="{_fmt(cx + w * 0.31)}" cy="{_fmt(cy + h * 0.08)}" '
        f'rx="{_fmt(w * 0.23)}" ry="{_fmt(h * 0.36)}" fill="{IVORY}"/>'
        f'<ellipse cx="{_fmt(cx - w * 0.12)}" cy="{_fmt(cy - h * 0.12)}" '
        f'rx="{_fmt(w * 0.25)}" ry="{_fmt(h * 0.48)}" fill="{WARM_WHITE}"/>'
        f'<ellipse cx="{_fmt(cx + w * 0.12)}" cy="{_fmt(cy - h * 0.08)}" '
        f'rx="{_fmt(w * 0.26)}" ry="{_fmt(h * 0.44)}" fill="{WARM_WHITE}"/>'
        f'<ellipse cx="{_fmt(cx - w * 0.02)}" cy="{_fmt(cy - h * 0.22)}" '
        f'rx="{_fmt(w * 0.21)}" ry="{_fmt(h * 0.38)}" fill="{SOLAR_HALO}" opacity="0.72"/>'
        # Hand-drawn crayon billowing crown & underside ink accents
        f'<path d="M {_fmt(cx - w * 0.44)} {_fmt(cy + h * 0.18)} '
        f'Q {_fmt(cx - w * 0.16)} {_fmt(cy + h * 0.34)} {_fmt(cx + w * 0.06)} {_fmt(cy + h * 0.28)} '
        f'Q {_fmt(cx + w * 0.28)} {_fmt(cy + h * 0.32)} {_fmt(cx + w * 0.46)} {_fmt(cy + h * 0.16)}" '
        f'fill="none" stroke="{SCENERY_INK}" stroke-width="1.35" '
        f'stroke-linecap="round" opacity="0.30"/>'
        f'</g>'
    )


def _cloud_parallax_streaks_svg(
    mode: str,
    phase: float,
    direction: int,
    width: float,
    height: float,
    view: str = "side",
    layer: str = "mid",
) -> str:
    """Render depth-layered warm-parchment cloud parallax streaks & warm-gold speed wisps.

    Adapts geometry cleanly to all 5 flight modes (`soar_glide`, `hover_levitate`,
    `divine_ascent`, `rapid_swoop_dive`, `aerial_bank_turn`) and all 3 views
    (`front`, `3/4`, `side`), with zero pure-white/black/cyan drift.
    """
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    v = _norm_view(view)
    W = max(320.0, _sanitize_float(width, 1280.0))
    H = max(180.0, _sanitize_float(height, 720.0))
    tau = 2.0 * math.pi * p

    is_fg = (layer == "fg")
    n_streaks = 5 if is_fg else 8
    speed_mult = 2.15 if is_fg else 1.25
    base_op = 0.46 if is_fg else 0.54
    parts: List[str] = [f'<g opacity="{_fmt(base_op)}">']

    for i in range(n_streaks):
        prog = (p * speed_mult + i / float(n_streaks)) % 1.0
        col_main = WARM_WHITE if (is_fg and i % 2 == 0) else (IVORY if i % 2 == 0 else PARCHMENT_GOLD)
        col_gold = GOLD_GLINT if i % 2 == 0 else GOLD_BRIGHT
        sw_main = (5.5 + (i % 3) * 2.2) if is_fg else (4.2 + (i % 3) * 1.8)

        if v == "front":
            # Radial perspective cloud parallax streaks expanding past the approaching flyer
            ang = (2.0 * math.pi * i / float(n_streaks)) + 0.18 * (1.0 if is_fg else -1.0)
            r0 = (0.16 + 0.14 * prog) * min(W, H)
            r1 = r0 + (0.16 + 0.08 * (i % 2)) * min(W, H)
            cx0, cy0 = W * 0.5, H * 0.46
            x0 = cx0 + math.cos(ang) * r0 * 1.45
            y0 = cy0 + math.sin(ang) * r0 * 0.78
            x1 = cx0 + math.cos(ang) * r1 * 1.45
            y1 = cy0 + math.sin(ang) * r1 * 0.78
            if m == "aerial_bank_turn":
                swirl = 0.22 * d
                xm = cx0 + math.cos(ang + swirl) * 0.5 * (r0 + r1) * 1.45
                ym = cy0 + math.sin(ang + swirl) * 0.5 * (r0 + r1) * 0.78
                d_str = f"M {_fmt(x0)} {_fmt(y0)} Q {_fmt(xm)} {_fmt(ym)} {_fmt(x1)} {_fmt(y1)}"
            else:
                d_str = f"M {_fmt(x0)} {_fmt(y0)} L {_fmt(x1)} {_fmt(y1)}"
        elif m == "divine_ascent":
            # Vertical rising warm-parchment updraft cloud streaks streaming past the ascending deity
            x_base = W * (0.08 + 0.84 * ((i * 0.6180339) % 1.0))
            y_bot = (prog * (H + 220.0)) - 110.0
            slen = (115.0 + 48.0 * (i % 3)) * (1.15 if is_fg else 0.90)
            mx = x_base + math.sin(tau + i * 1.3) * 16.0
            d_str = (
                f"M {_fmt(x_base)} {_fmt(y_bot - slen)} "
                f"Q {_fmt(mx)} {_fmt(y_bot - slen * 0.5)} {_fmt(x_base)} {_fmt(y_bot)}"
            )
        elif m == "rapid_swoop_dive":
            # Steep diagonal plunge cloud streaks rushing up-and-back opposite dive vector
            x_start = ((i * 211.0 - prog * W * 1.15 * d) % (W + 240.0)) - 120.0
            y_start = H * (0.14 + 0.62 * ((i * 0.37) % 1.0))
            slen = (165.0 + 55.0 * (i % 3)) * (1.2 if is_fg else 0.95)
            x_end = x_start - 0.78 * d * slen
            y_end = y_start - 0.62 * slen
            d_str = f"M {_fmt(x_start)} {_fmt(y_start)} L {_fmt(x_end)} {_fmt(y_end)}"
        elif m == "aerial_bank_turn":
            # Sweeping curved centripetal cloud parallax arcs conveying banked aerial carving
            x_lead = ((i * 227.0 - prog * W * 1.1 * d) % (W + 300.0)) - 150.0
            y_base = H * (0.16 + 0.56 * ((i * 0.43) % 1.0))
            slen = (210.0 + 60.0 * (i % 3)) * (1.18 if is_fg else 0.92)
            x_mid = x_lead - 0.50 * d * slen
            y_mid = y_base + (38.0 + 14.0 * (i % 2))
            x_tail = x_lead - d * slen
            y_tail = y_base - (24.0 + 10.0 * (i % 2))
            d_str = (
                f"M {_fmt(x_lead)} {_fmt(y_base)} "
                f"Q {_fmt(x_mid)} {_fmt(y_mid)} {_fmt(x_tail)} {_fmt(y_tail)}"
            )
        else:
            # Horizontal (or gentle 3/4 diagonal) warm-parchment cloud speed streaks
            y_slope = -0.18 if v == "3/4" else 0.0
            v_scale = 0.45 if m == "hover_levitate" else 1.25
            x_lead = ((i * 239.0 - prog * W * v_scale * d) % (W + 320.0)) - 160.0
            y_base = H * (0.14 + 0.60 * ((i * 0.47) % 1.0))
            slen = (155.0 + 68.0 * (i % 3)) * (0.65 if m == "hover_levitate" else 1.15)
            x_tail = x_lead - d * slen
            y_tail = y_base + y_slope * slen
            ym = 0.5 * (y_base + y_tail) + math.sin(tau + i * 1.1) * 9.0
            d_str = (
                f"M {_fmt(x_lead)} {_fmt(y_base)} "
                f"Q {_fmt(0.5 * (x_lead + x_tail))} {_fmt(ym)} {_fmt(x_tail)} {_fmt(y_tail)}"
            )

        parts.append(
            f'<path d="{d_str}" fill="none" stroke="{col_main}" '
            f'stroke-width="{_fmt(sw_main)}" stroke-linecap="round" opacity="0.62"/>'
            f'<path d="{d_str}" fill="none" stroke="{col_gold}" '
            f'stroke-width="{_fmt(max(1.2, sw_main * 0.28))}" stroke-linecap="round" '
            f'stroke-dasharray="36 16" opacity="0.58"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _distant_mountain_peaks_svg(
    W: float,
    H: float,
    hy: float,
    phase: float,
    direction: int,
    hill_far: str,
    cloud_shade: str,
    uid: str,
    tilt_deg: float = 0.0,
) -> str:
    """Render curved horizon & organic craggy sunlit Himalayan mountain ranges rising through golden haze."""
    d = _norm_direction(direction)
    drift = (phase * 42.0 * -d) % (W * 0.45)
    parts: List[str] = [f'<g id="{uid}_peaks" transform="rotate({_fmt(tilt_deg)} {_fmt(W * 0.5)} {_fmt(hy)})">']

    # Gentle convex planetary horizon curvature glow
    parts.append(
        f'<path d="M {-W * 0.12:.1f} {_fmt(hy + 32.0)} '
        f'Q {_fmt(W * 0.5)} {_fmt(hy - 32.0)} {_fmt(W * 1.12)} {_fmt(hy + 32.0)} '
        f'L {_fmt(W * 1.12)} {_fmt(H * 1.18)} L {-W * 0.12:.1f} {_fmt(H * 1.18)} Z" '
        f'fill="{MORNING_HAZE}" opacity="0.58"/>'
    )

    # Far misty Himalayan ridgeline (multi-shoulder organic peaks, never simple triangles)
    far_ridge = [
        (-0.12, 0.05), (-0.02, -0.02), (0.05, -0.06), (0.11, -0.03), (0.17, -0.09),
        (0.22, -0.05), (0.28, -0.02), (0.35, -0.08), (0.41, -0.11), (0.47, -0.05),
        (0.54, -0.03), (0.62, -0.09), (0.68, -0.06), (0.76, -0.12), (0.83, -0.05),
        (0.91, -0.08), (0.98, -0.03), (1.12, 0.05),
    ]
    far_pts: List[str] = []
    for px_r, py_r in far_ridge:
        px = px_r * W + drift * 0.28
        arc_dy = ((px / W - 0.5) ** 2) * (H * 0.08)
        far_pts.append(f"{_fmt(px)},{_fmt(hy + py_r * H + arc_dy)}")
    parts.append(
        f'<polygon points="{" ".join(far_pts)} {_fmt(W * 1.15)},{_fmt(H * 1.18)} {_fmt(-W * 0.15)},{_fmt(H * 1.18)}" '
        f'fill="{cloud_shade}" opacity="0.44"/>'
    )

    # Mid organic Himalayan massifs with shoulder ridges & sunlit warm-ivory snow slopes
    massifs = [
        (0.08, -0.085, 0.24),
        (0.32, -0.118, 0.28),
        (0.62, -0.105, 0.26),
        (0.88, -0.124, 0.28),
    ]
    for mx_r, my_r, mw_r in massifs:
        cx_m = ((mx_r * W + drift * 0.52 + W * 0.25) % (W * 1.38)) - W * 0.18
        arc_dy = ((cx_m / W - 0.5) ** 2) * (H * 0.075)
        top_y = hy + my_r * H + arc_dy
        base_y = hy + 68.0 + arc_dy
        hw = mw_r * W * 0.56
        # Asymmetric craggy massif polygon (west shoulder -> main summit -> east spur)
        m_pts = [
            (cx_m - hw, base_y),
            (cx_m - hw * 0.56, base_y - (base_y - top_y) * 0.52),
            (cx_m - hw * 0.34, base_y - (base_y - top_y) * 0.62),
            (cx_m - hw * 0.06, top_y),
            (cx_m + hw * 0.22, base_y - (base_y - top_y) * 0.70),
            (cx_m + hw * 0.44, base_y - (base_y - top_y) * 0.54),
            (cx_m + hw, base_y),
        ]
        poly_str = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in m_pts)
        # Sunlit snow face on right/sunward slope
        snow_pts = [
            (cx_m - hw * 0.06, top_y),
            (cx_m + hw * 0.22, base_y - (base_y - top_y) * 0.70),
            (cx_m + hw * 0.44, base_y - (base_y - top_y) * 0.54),
            (cx_m + hw * 0.18, base_y - (base_y - top_y) * 0.38),
            (cx_m + hw * 0.02, base_y - (base_y - top_y) * 0.52),
            (cx_m - hw * 0.14, base_y - (base_y - top_y) * 0.64),
        ]
        snow_str = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in snow_pts)
        parts.append(
            f'<polygon points="{poly_str}" fill="{hill_far}" opacity="0.68"/>'
            f'<polygon points="{snow_str}" fill="{WARM_WHITE}" opacity="0.58"/>'
            f'<polyline points="{poly_str}" fill="none" stroke="{SCENERY_INK}" '
            f'stroke-width="1.25" stroke-linejoin="round" opacity="0.28"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _billowing_cloud_ridge_svg(
    W: float,
    H: float,
    y_base: float,
    amp_h: float,
    drift_x: float,
    fill_top: str,
    fill_body: str,
    shade_col: str,
    n_domes: int = 8,
    seed: int = 0,
    opacity: float = 0.92,
) -> str:
    """Render a continuous Miyazaki/Pushpaka-style billowing cumulus cloud-sea horizon ridge."""
    step = (W + 240.0) / float(n_domes)
    x0 = -120.0 + (drift_x % step) - step
    # Build continuous scalloped dome crown spanning left to right
    crown_segs: List[str] = [f"M {_fmt(x0)} {_fmt(y_base + amp_h * 0.4)}"]
    rim_segs: List[str] = [f"M {_fmt(x0)} {_fmt(y_base + amp_h * 0.4)}"]
    cur_x = x0
    for i in range(n_domes + 3):
        h_var = amp_h * (0.72 + 0.42 * abs(math.sin((i + seed) * 1.37)))
        w_seg = step * (0.86 + 0.24 * math.sin((i + seed) * 2.1))
        nxt_x = cur_x + w_seg
        cp1_x = cur_x + w_seg * 0.16
        cp1_y = y_base - h_var * 0.92
        cp2_x = cur_x + w_seg * 0.84
        cp2_y = y_base - h_var * 0.98
        end_y = y_base + amp_h * (0.12 + 0.16 * math.cos((i + seed) * 1.7))
        seg = f"C {_fmt(cp1_x)} {_fmt(cp1_y)} {_fmt(cp2_x)} {_fmt(cp2_y)} {_fmt(nxt_x)} {_fmt(end_y)}"
        crown_segs.append(seg)
        rim_segs.append(seg)
        cur_x = nxt_x

    body_d = " ".join(crown_segs) + f" L {_fmt(W + 160.0)} {_fmt(H + 40.0)} L {_fmt(-160.0)} {_fmt(H + 40.0)} Z"
    rim_d = " ".join(rim_segs)
    # Soft sunlit upper highlight band just below the scalloped crown
    return (
        f'<g opacity="{_fmt(opacity)}">'
        f'<path d="{body_d}" fill="{fill_body}"/>'
        f'<path d="{rim_d}" fill="none" stroke="{fill_top}" stroke-width="{_fmt(max(7.0, amp_h * 0.22))}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
        f'<path d="{rim_d}" fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(max(2.6, amp_h * 0.08))}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>'
        f'<path d="{rim_d}" fill="none" stroke="{shade_col}" stroke-width="1.3" '
        f'stroke-linecap="round" opacity="0.24" transform="translate(0 {_fmt(amp_h * 0.36)})"/>'
        f'</g>'
    )


def _cumulus_sea_strata_svg(
    W: float,
    H: float,
    sea_top_y: float,
    phase: float,
    direction: int,
    cloud_shade: str,
    uid: str,
    framing: str = "aerial_34",
) -> str:
    """Render deep sunlit multi-strata cumulus sea below the celestial flyer."""
    d = _norm_direction(direction)
    sy = H / 720.0
    parts: List[str] = [f'<g id="{uid}_cumulus_sea">']

    if framing == "bird_eye_soar":
        # Expansive aerial river-valley & hill tapestry visible far below the cloud deck
        parts.append(
            f'<rect x="0" y="{_fmt(sea_top_y)}" width="{_fmt(W)}" height="{_fmt(H - sea_top_y)}" '
            f'fill="{SAGE_HILL}" opacity="0.62"/>'
            f'<path d="M 0 {_fmt(sea_top_y + H * 0.16)} Q {_fmt(W * 0.28)} {_fmt(sea_top_y + H * 0.08)} '
            f'{_fmt(W * 0.56)} {_fmt(sea_top_y + H * 0.22)} T {_fmt(W)} {_fmt(sea_top_y + H * 0.14)} '
            f'L {_fmt(W)} {_fmt(H)} L 0 {_fmt(H)} Z" fill="{MEADOW_MOSS}" opacity="0.56"/>'
            f'<path d="M {_fmt(W * 0.12)} {_fmt(sea_top_y)} '
            f'C {_fmt(W * 0.28)} {_fmt(sea_top_y + H * 0.18)} {_fmt(W * 0.44)} {_fmt(sea_top_y + H * 0.12)} {_fmt(W * 0.54)} {_fmt(sea_top_y + H * 0.34)} '
            f'C {_fmt(W * 0.64)} {_fmt(sea_top_y + H * 0.56)} {_fmt(W * 0.42)} {_fmt(sea_top_y + H * 0.64)} {_fmt(W * 0.66)} {_fmt(H)}" '
            f'fill="none" stroke="{NOON_SKY}" stroke-width="{_fmt(26.0 * (W / 1280.0))}" stroke-linecap="round" opacity="0.68"/>'
            f'<path d="M {_fmt(W * 0.12)} {_fmt(sea_top_y)} '
            f'C {_fmt(W * 0.28)} {_fmt(sea_top_y + H * 0.18)} {_fmt(W * 0.44)} {_fmt(sea_top_y + H * 0.12)} {_fmt(W * 0.54)} {_fmt(sea_top_y + H * 0.34)} '
            f'C {_fmt(W * 0.64)} {_fmt(sea_top_y + H * 0.56)} {_fmt(W * 0.42)} {_fmt(sea_top_y + H * 0.64)} {_fmt(W * 0.66)} {_fmt(H)}" '
            f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(7.5 * (W / 1280.0))}" stroke-linecap="round" opacity="0.62"/>'
        )
        # Overhead drifting cloud islands + lower cumulus sea shelf along bottom edge
        drift_far = (phase * 110.0 * -d) % (W + 320.0)
        drift_near = (phase * 185.0 * -d) % (W + 360.0)
        overhead_clusters = [
            (0.14, 0.36, 260.0, 92.0, drift_far, 0.84),
            (0.84, 0.40, 280.0, 96.0, drift_far, 0.86),
            (0.24, 0.72, 320.0, 112.0, drift_near, 0.90),
            (0.78, 0.76, 340.0, 118.0, drift_near, 0.90),
        ]
        for rx, ry, cw, ch, dr, op in overhead_clusters:
            cx_c = (rx * W + dr) % (W + cw) - cw * 0.5
            cy_c = ry * H
            parts.append(
                f'<ellipse cx="{_fmt(cx_c + 24.0)}" cy="{_fmt(cy_c + ch * 0.34)}" '
                f'rx="{_fmt(cw * 0.44)}" ry="{_fmt(ch * 0.34)}" fill="{PLUM_SHADOW}" opacity="0.18"/>'
            )
            parts.append(_crayon_cloud_bank_svg(cx_c, cy_c, cw * (W / 1280.0), ch * sy, cloud_shade, opacity=op))
        parts.append(
            _billowing_cloud_ridge_svg(
                W, H, H * 0.91, 56.0 * sy, phase * 220.0 * -d,
                WARM_WHITE, IVORY, cloud_shade, n_domes=7, seed=4, opacity=0.92,
            )
        )
    else:
        # 4 continuous overlapping sunlit Pushpaka-grade cumulus cloud-sea strata!
        strata_specs = [
            (0.02, 46.0 * sy, 58.0, WARM_WHITE, MORNING_HAZE, 9, 1, 0.78),
            (0.11, 58.0 * sy, 108.0, WARM_WHITE, PARCHMENT, 8, 3, 0.86),
            (0.21, 72.0 * sy, 168.0, SOLAR_HALO, IVORY, 7, 5, 0.93),
            (0.32, 84.0 * sy, 235.0, SOLAR_HALO, WARM_WHITE, 6, 8, 0.96),
        ]
        for y_off_r, amp_h, spd, top_c, body_c, domes, sd_i, op in strata_specs:
            parts.append(
                _billowing_cloud_ridge_svg(
                    W, H, sea_top_y + y_off_r * H, amp_h, phase * spd * -d,
                    top_c, body_c, cloud_shade, n_domes=domes, seed=sd_i, opacity=op,
                )
            )

    parts.append("</g>")
    return "".join(parts)


def _pushpaka_foreground_cloud_wisps_svg(
    mode: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
    uid: str,
    framing: str = "aerial_34",
) -> str:
    """Render fast-passing foreground cloud wisps at frame edges for Pushpaka-grade depth & speed."""
    d = _norm_direction(direction)
    p = _sanitize_phase(phase, default=0.5)
    m = _norm_mode(mode)
    sx = W / 1280.0
    sy = H / 720.0
    parts: List[str] = [f'<g id="{uid}_fg_cloud_wisps">']

    if framing == "cloud_pierce_dive":
        parts.append(
            _crayon_cloud_bank_svg(W * 0.08, H * 0.14, 340.0 * sx, 110.0 * sy, DUSK_CORAL, opacity=0.62)
        )
        parts.append(
            _crayon_cloud_bank_svg(W * 0.92, H * 0.86, 420.0 * sx, 130.0 * sy, DUSK_CORAL, opacity=0.72)
        )
        r_prog = (p * 1.4) % 1.0
        for ri in range(2):
            rp = (r_prog + ri * 0.45) % 1.0
            rx_r = (68.0 + rp * 165.0) * sx
            ry_r = (32.0 + rp * 74.0) * sy
            op_r = max(0.08, 0.48 * (1.0 - rp))
            parts.append(
                f'<ellipse cx="{_fmt(W * 0.52 - 28.0 * d * sx)}" cy="{_fmt(H * 0.46 - 16.0 * sy)}" '
                f'rx="{_fmt(rx_r)}" ry="{_fmt(ry_r)}" fill="none" stroke="{WARM_WHITE}" '
                f'stroke-width="{_fmt((4.5 - 2.2 * rp) * sx)}" stroke-dasharray="28 14" '
                f'transform="rotate({_fmt(-32.0 * d)} {_fmt(W * 0.52)} {_fmt(H * 0.46)})" opacity="{_fmt(op_r)}"/>'
            )

    fg_specs = [
        (0.14, 0.90, 340.0, 74.0, 265.0, 0.52),
        (0.82, 0.93, 380.0, 82.0, 310.0, 0.56),
        (0.90, 0.10, 240.0, 42.0, 230.0, 0.36),
        (0.08, 0.12, 220.0, 38.0, 210.0, 0.32),
    ]
    for fx_r, fy_r, cw, ch, spd, op in fg_specs:
        w_s = cw * sx
        h_s = ch * sy
        if m == "divine_ascent":
            cx_w = fx_r * W
            cy_w = (fy_r * H + p * spd * sy) % (H + h_s * 2.0) - h_s
        else:
            cx_w = (fx_r * W + p * spd * -d * sx) % (W + w_s) - w_s * 0.5
            cy_w = fy_r * H
        parts.append(
            f'<g opacity="{_fmt(op)}">'
            f'<ellipse cx="{_fmt(cx_w)}" cy="{_fmt(cy_w)}" rx="{_fmt(w_s * 0.52)}" ry="{_fmt(h_s * 0.44)}" fill="{WARM_WHITE}"/>'
            f'<ellipse cx="{_fmt(cx_w - w_s * 0.24)}" cy="{_fmt(cy_w + h_s * 0.10)}" rx="{_fmt(w_s * 0.32)}" ry="{_fmt(h_s * 0.34)}" fill="{IVORY}"/>'
            f'<ellipse cx="{_fmt(cx_w + w_s * 0.26)}" cy="{_fmt(cy_w + h_s * 0.08)}" rx="{_fmt(w_s * 0.30)}" ry="{_fmt(h_s * 0.32)}" fill="{MORNING_PEACH}" opacity="0.65"/>'
            f'<path d="M {_fmt(cx_w - w_s * 0.46)} {_fmt(cy_w - h_s * 0.12)} '
            f'Q {_fmt(cx_w)} {_fmt(cy_w - h_s * 0.36)} {_fmt(cx_w + w_s * 0.46)} {_fmt(cy_w - h_s * 0.08)}" '
            f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(3.2 * sx)}" stroke-linecap="round" opacity="0.72"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)



def _birdseye_world_backdrop_svg(
    mode: str,
    phase: float,
    direction: int,
    width: int,
    height: int,
    uid: str,
    flyer_cx: float,
    flyer_cy: float,
    altitude: float = 180.0,
    canon: str = "hanuman",
    realm: str = "auto",
) -> str:
    """Render high-angle bird's-eye overhead world parallax below the flying deity.

    Realms (100% warm grainy Shin-chan crayon palette):
    - `ocean_lanka`: Warm-indigo ocean expanse with scrolling perspective wave-crest foam
      ribbons, organic sunlit Golden Lanka island & Trikuta spires, and drifting cloud islands
      casting soft warm-indigo shadows onto the sea below.
    - `himalayan_clouds`: Continuous overlapping high-angle Himalayan snow-capped ridge
      chains, misty glacier valley river, and drifting alpine cloud sea below.
    - `swarga_rings`: Unbroken concentric billowing Swarga cloud rings radiating around a
      luminous golden-amber heavenly portal with converging divine light shafts.
    - `river_valley`: High-angle sacred river-valley tapestry with parallax hills & clouds.
    """
    W = float(width)
    H = float(height)
    sx = W / 1280.0
    sy = H / 720.0
    d = _norm_direction(direction)
    p = _sanitize_phase(phase, default=0.5)
    b_realm = _resolve_birdseye_realm(canon, mode=mode, realm=realm)

    parts: List[str] = [f'<g id="{uid}_birdseye_world">']

    if b_realm == "ocean_lanka":
        x1_g = "100%" if d >= 0 else "0%"
        x2_g = "0%" if d >= 0 else "100%"
        parts.append(
            f'<defs>'
            f'<linearGradient id="{uid}_ocean_bg" x1="{x1_g}" y1="0%" x2="{x2_g}" y2="100%">'
            f'<stop offset="0%" stop-color="{MORNING_PEACH}"/>'
            f'<stop offset="15%" stop-color="{DUSK_CLOUD}"/>'
            f'<stop offset="46%" stop-color="{ROYAL_INDIGO}"/>'
            f'<stop offset="100%" stop-color="{INK_DEEP}"/>'
            f'</linearGradient>'
            f'<radialGradient id="{uid}_lanka_glow" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.78"/>'
            f'<stop offset="52%" stop-color="{DIVINE_AMBER}" stop-opacity="0.30"/>'
            f'<stop offset="100%" stop-color="{MORNING_PEACH}" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="url(#{uid}_ocean_bg)"/>'
        )
        # Painterly ocean depth current bands
        for bi in range(4):
            by_b = H * (0.24 + bi * 0.20)
            parts.append(
                f'<path d="M 0 {_fmt(by_b)} Q {_fmt(W * 0.32)} {_fmt(by_b - 28.0 * sy)} '
                f'{_fmt(W * 0.66)} {_fmt(by_b + 22.0 * sy)} T {_fmt(W)} {_fmt(by_b - 12.0 * sy)} '
                f'L {_fmt(W)} {_fmt(H)} L 0 {_fmt(H)} Z" '
                f'fill="{INK_DEEP if bi % 2 else ROYAL_INDIGO}" opacity="{_fmt(0.14 + bi * 0.05)}"/>'
            )

        lanka_x = W * (0.88 if d >= 0 else 0.12)
        lanka_y = H * 0.15
        parts.append(
            f'<ellipse cx="{_fmt(lanka_x)}" cy="{_fmt(lanka_y)}" '
            f'rx="{_fmt(W * 0.36)}" ry="{_fmt(H * 0.25)}" fill="url(#{uid}_lanka_glow)"/>'
            f'<path d="M {_fmt(lanka_x)} {_fmt(lanka_y + 26.0 * sy)} '
            f'Q {_fmt(W * 0.52)} {_fmt(H * 0.44)} {_fmt(W * (0.14 if d >= 0 else 0.86))} {_fmt(H * 0.96)}" '
            f'fill="none" stroke="{MORNING_HAZE}" stroke-width="{_fmt(125.0 * sx)}" stroke-linecap="round" opacity="0.11"/>'
        )

        # 3 parallax strata of perspective ocean swells & warm-ivory foam wave crests
        swell_strata = [
            (0.16, 0.42, 8, 50.0, 96.0, 6.0, 0.36),
            (0.42, 0.72, 9, 96.0, 152.0, 10.0, 0.48),
            (0.72, 0.96, 7, 158.0, 215.0, 14.0, 0.56),
        ]
        for s_idx, (ymin_r, ymax_r, cnt, spd, ww, ampy, op_w) in enumerate(swell_strata):
            w_s = ww * sx
            a_s = ampy * sy
            for wi in range(cnt):
                wx_base = ((wi * 187.0 + s_idx * 91.0) % W)
                wx = (wx_base + p * spd * -d * sx) % (W + w_s * 1.4) - w_s * 0.7
                wy = (ymin_r + (ymax_r - ymin_r) * ((wi * 0.618 + s_idx * 0.23) % 1.0)) * H
                parts.append(
                    f'<path d="M {_fmt(wx - w_s * 0.5)} {_fmt(wy + a_s * 0.6)} '
                    f'Q {_fmt(wx)} {_fmt(wy - a_s * 0.5)} {_fmt(wx + w_s * 0.5)} {_fmt(wy + a_s * 0.5)}" '
                    f'fill="none" stroke="{INK_DEEP}" stroke-width="{_fmt((4.2 + s_idx * 1.5) * sy)}" '
                    f'stroke-linecap="round" opacity="{_fmt(op_w * 0.55)}"/>'
                )
                crest_col = SOLAR_HALO if (wi % 3 == 0) else (MORNING_HAZE if s_idx == 0 else IVORY)
                parts.append(
                    f'<path d="M {_fmt(wx - w_s * 0.44)} {_fmt(wy)} '
                    f'Q {_fmt(wx - w_s * 0.12)} {_fmt(wy - a_s)} {_fmt(wx + w_s * 0.14)} {_fmt(wy - a_s * 0.22)} '
                    f'T {_fmt(wx + w_s * 0.46)} {_fmt(wy - a_s * 0.35)}" '
                    f'fill="none" stroke="{crest_col}" stroke-width="{_fmt((2.2 + s_idx * 0.9) * sy)}" '
                    f'stroke-linecap="round" opacity="{_fmt(op_w)}"/>'
                )

        # Organic Golden Lanka Peninsula & Trikuta Citadel on leading corner
        lx = W * (0.87 if d >= 0 else 0.13)
        ly = H * 0.15
        ld = 1.0 if d >= 0 else -1.0
        parts.append(
            f'<g id="{uid}_golden_lanka">'
            # Organic coastline surf rings
            f'<path d="M {_fmt(lx - 185.0 * ld * sx)} {_fmt(ly - 24.0 * sy)} '
            f'Q {_fmt(lx - 140.0 * ld * sx)} {_fmt(ly + 82.0 * sy)} {_fmt(lx - 12.0 * ld * sx)} {_fmt(ly + 96.0 * sy)} '
            f'Q {_fmt(lx + 115.0 * ld * sx)} {_fmt(ly + 104.0 * sy)} {_fmt(lx + 185.0 * ld * sx)} {_fmt(ly + 42.0 * sy)}" '
            f'fill="none" stroke="{WARM_WHITE}" stroke-width="{_fmt(4.0 * sx)}" stroke-dasharray="22 10" stroke-linecap="round" opacity="0.62"/>'
            # Sandy golden shoreline cove
            f'<path d="M {_fmt(lx - 168.0 * ld * sx)} {_fmt(ly - 42.0 * sy)} '
            f'C {_fmt(lx - 154.0 * ld * sx)} {_fmt(ly + 46.0 * sy)} {_fmt(lx - 68.0 * ld * sx)} {_fmt(ly + 86.0 * sy)} '
            f'{_fmt(lx + 24.0 * ld * sx)} {_fmt(ly + 76.0 * sy)} '
            f'C {_fmt(lx + 112.0 * ld * sx)} {_fmt(ly + 66.0 * sy)} {_fmt(lx + 165.0 * ld * sx)} {_fmt(ly + 16.0 * sy)} '
            f'{_fmt(lx + 168.0 * ld * sx)} {_fmt(ly - 48.0 * sy)} Z" fill="{SANDSTONE}" opacity="0.92"/>'
            # Lush emerald Trikuta jungle hills
            f'<path d="M {_fmt(lx - 142.0 * ld * sx)} {_fmt(ly - 46.0 * sy)} '
            f'C {_fmt(lx - 126.0 * ld * sx)} {_fmt(ly + 32.0 * sy)} {_fmt(lx - 48.0 * ld * sx)} {_fmt(ly + 66.0 * sy)} '
            f'{_fmt(lx + 28.0 * ld * sx)} {_fmt(ly + 56.0 * sy)} '
            f'C {_fmt(lx + 102.0 * ld * sx)} {_fmt(ly + 44.0 * sy)} {_fmt(lx + 148.0 * ld * sx)} {_fmt(ly - 4.0 * sy)} '
            f'{_fmt(lx + 150.0 * ld * sx)} {_fmt(ly - 50.0 * sy)} Z" fill="{FOREST_LEAF}" opacity="0.94"/>'
            f'<ellipse cx="{_fmt(lx - 44.0 * ld * sx)}" cy="{_fmt(ly + 16.0 * sy)}" rx="{_fmt(54.0 * sx)}" ry="{_fmt(24.0 * sy)}" fill="{MEADOW_MOSS}" opacity="0.78"/>'
            f'<ellipse cx="{_fmt(lx + 42.0 * ld * sx)}" cy="{_fmt(ly + 18.0 * sy)}" rx="{_fmt(48.0 * sx)}" ry="{_fmt(22.0 * sy)}" fill="{SAGE_HILL}" opacity="0.65"/>'
            # Golden Lanka citadel walls & Trikuta shikharas
            f'<rect x="{_fmt(lx - 66.0 * sx)}" y="{_fmt(ly - 2.0 * sy)}" width="{_fmt(132.0 * sx)}" height="{_fmt(16.0 * sy)}" rx="{_fmt(4.0 * sx)}" '
            f'fill="{TEMPLE_GOLD}" stroke="{SCENERY_INK}" stroke-width="{_fmt(1.4 * sx)}"/>'
            f'<path d="M {_fmt(lx - 58.0 * sx)} {_fmt(ly)} '
            f'L {_fmt(lx - 44.0 * sx)} {_fmt(ly - 26.0 * sy)} L {_fmt(lx - 26.0 * sx)} {_fmt(ly - 2.0 * sy)} '
            f'L {_fmt(lx - 4.0 * sx)} {_fmt(ly - 46.0 * sy)} L {_fmt(lx + 20.0 * sx)} {_fmt(ly - 2.0 * sy)} '
            f'L {_fmt(lx + 40.0 * sx)} {_fmt(ly - 30.0 * sy)} L {_fmt(lx + 58.0 * sx)} {_fmt(ly)} Z" '
            f'fill="{GOLD_RICH}" stroke="{SCENERY_INK}" stroke-width="{_fmt(1.6 * sx)}" stroke-linejoin="round"/>'
            f'<path d="M {_fmt(lx - 4.0 * sx)} {_fmt(ly - 46.0 * sy)} L {_fmt(lx + 8.0 * sx)} {_fmt(ly - 14.0 * sy)} '
            f'L {_fmt(lx - 14.0 * sx)} {_fmt(ly - 14.0 * sy)} Z" fill="{SOLAR_HALO}" opacity="0.86"/>'
            f'<circle cx="{_fmt(lx - 4.0 * sx)}" cy="{_fmt(ly - 50.0 * sy)}" r="{_fmt(5.0 * sx)}" fill="{SOLAR_HALO}"/>'
            f'</g>'
        )

        # Mid-altitude overhead cumulus cloud islands with soft warm-indigo shadows cast on the ocean
        cloud_islands = [
            (0.16, 0.24, 240.0, 78.0, 95.0, 0.86),
            (0.68, 0.34, 210.0, 68.0, 115.0, 0.82),
            (0.24, 0.78, 300.0, 96.0, 165.0, 0.90),
            (0.80, 0.80, 320.0, 102.0, 185.0, 0.90),
        ]
        for rx_c, ry_c, cw, ch, spd_c, op_c in cloud_islands:
            cw_s = cw * sx
            ch_s = ch * sy
            cx_c = (rx_c * W + p * spd_c * -d * sx) % (W + cw_s * 1.2) - cw_s * 0.6
            cy_c = ry_c * H
            parts.append(
                f'<ellipse cx="{_fmt(cx_c - 26.0 * d * sx)}" cy="{_fmt(cy_c + ch_s * 0.58)}" '
                f'rx="{_fmt(cw_s * 0.46)}" ry="{_fmt(ch_s * 0.36)}" fill="{INK_DEEP}" opacity="0.28"/>'
            )
            parts.append(_crayon_cloud_bank_svg(cx_c, cy_c, cw_s, ch_s, DUSK_CLOUD, opacity=op_c))

    elif b_realm == "himalayan_clouds":
        # Continuous overlapping high-angle Himalayan snow-capped ridge chains (never isolated pyramids)
        parts.append(
            f'<defs>'
            f'<linearGradient id="{uid}_him_bg" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{DUSK_CLOUD}"/>'
            f'<stop offset="48%" stop-color="{ROYAL_INDIGO}"/>'
            f'<stop offset="100%" stop-color="{PLUM_SHADOW}"/>'
            f'</linearGradient>'
            f'<radialGradient id="{uid}_him_sun" cx="50%" cy="18%" r="62%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.56"/>'
            f'<stop offset="52%" stop-color="{MORNING_PEACH}" stop-opacity="0.24"/>'
            f'<stop offset="100%" stop-color="{DUSK_CLOUD}" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="url(#{uid}_him_bg)"/>'
            f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="url(#{uid}_him_sun)"/>'
        )
        # 3 continuous overlapping Himalayan ridge strata with sunlit snow crests & valley mist
        ridge_strata = [
            # (base_y_r, amp_r, speed, rock_col, snow_col, mist_op)
            (0.24, 0.13, 44.0, DUSK_CLOUD, WARM_WHITE, 0.24),
            (0.50, 0.15, 86.0, ROYAL_INDIGO, IVORY, 0.28),
            (0.76, 0.16, 134.0, PLUM_SHADOW, PARCHMENT, 0.32),
        ]
        for r_i, (by_r, amp_r, spd_r, rock_c, snow_c, m_op) in enumerate(ridge_strata):
            by = H * by_r
            amp = H * amp_r
            sh_x = (p * spd_r * -d * sx) % (W * 0.45)
            n_seg = 18
            step_x = (W * 2.2) / float(n_seg)
            x_start = -W * 0.60 + sh_x
            ridge_pts: List[Tuple[float, float]] = []
            for k in range(n_seg + 4):
                xk = x_start + k * step_x
                yk = by - amp * (0.48 + 0.52 * abs(math.sin(k * 1.15 + r_i * 1.7)))
                ridge_pts.append((xk, yk))
            poly_d = f"M {_fmt(ridge_pts[0][0])} {_fmt(H)} " + " ".join(
                f"L {_fmt(rxp)} {_fmt(ryp)}" for rxp, ryp in ridge_pts
            ) + f" L {_fmt(ridge_pts[-1][0])} {_fmt(H)} Z"
            parts.append(f'<path d="{poly_d}" fill="{rock_c}" opacity="0.88"/>')
            # Sunlit snow-cap facets draped organically along every peak crest
            for k in range(1, len(ridge_pts) - 1):
                pk_x, pk_y = ridge_pts[k]
                prev_x, prev_y = ridge_pts[k - 1]
                next_x, next_y = ridge_pts[k + 1]
                if pk_y <= prev_y and pk_y <= next_y:
                    lx_s = pk_x + (prev_x - pk_x) * 0.56
                    ly_s = pk_y + (prev_y - pk_y) * 0.56 + 18.0 * sy
                    rx_s = pk_x + (next_x - pk_x) * 0.64
                    ry_s = pk_y + (next_y - pk_y) * 0.64 + 14.0 * sy
                    mx_s = pk_x + 10.0 * sx
                    my_s = pk_y + 38.0 * sy
                    parts.append(
                        f'<path d="M {_fmt(pk_x)} {_fmt(pk_y)} L {_fmt(rx_s)} {_fmt(ry_s)} '
                        f'Q {_fmt(mx_s + 18.0 * sx)} {_fmt(my_s + 8.0 * sy)} {_fmt(mx_s)} {_fmt(my_s)} '
                        f'Q {_fmt(pk_x - 16.0 * sx)} {_fmt(my_s - 6.0 * sy)} {_fmt(lx_s)} {_fmt(ly_s)} Z" '
                        f'fill="{snow_c}" opacity="0.90"/>'
                        f'<path d="M {_fmt(pk_x)} {_fmt(pk_y)} L {_fmt(rx_s * 0.72 + pk_x * 0.28)} {_fmt(ry_s * 0.72 + pk_y * 0.28)} '
                        f'L {_fmt(mx_s)} {_fmt(my_s * 0.78 + pk_y * 0.22)} Z" fill="{SOLAR_HALO}" opacity="0.65"/>'
                    )
            # Soft golden-warm alpine valley mist band separating ridge tiers
            parts.append(
                f'<rect x="0" y="{_fmt(by + amp * 0.08)}" width="{_fmt(W)}" height="{_fmt(H * 0.14)}" '
                f'fill="{MORNING_HAZE}" opacity="{_fmt(m_op)}"/>'
            )

        # Winding sacred glacier river gleaming through the gorge
        rv_shift = (p * 64.0 * -d) * sx
        parts.append(
            f'<path d="M {_fmt(W * 0.06 + rv_shift * 0.25)} {_fmt(H * 0.16)} '
            f'C {_fmt(W * 0.28 + rv_shift * 0.35)} {_fmt(H * 0.34)} {_fmt(W * 0.46 + rv_shift * 0.45)} {_fmt(H * 0.38)} '
            f'{_fmt(W * 0.56 + rv_shift * 0.55)} {_fmt(H * 0.62)} '
            f'S {_fmt(W * 0.78 + rv_shift * 0.65)} {_fmt(H * 0.86)} {_fmt(W * 0.94 + rv_shift * 0.75)} {_fmt(H)}" '
            f'fill="none" stroke="{NOON_SKY}" stroke-width="{_fmt(18.0 * sx)}" stroke-linecap="round" opacity="0.54"/>'
            f'<path d="M {_fmt(W * 0.06 + rv_shift * 0.25)} {_fmt(H * 0.16)} '
            f'C {_fmt(W * 0.28 + rv_shift * 0.35)} {_fmt(H * 0.34)} {_fmt(W * 0.46 + rv_shift * 0.45)} {_fmt(H * 0.38)} '
            f'{_fmt(W * 0.56 + rv_shift * 0.55)} {_fmt(H * 0.62)} '
            f'S {_fmt(W * 0.78 + rv_shift * 0.65)} {_fmt(H * 0.86)} {_fmt(W * 0.94 + rv_shift * 0.75)} {_fmt(H)}" '
            f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(5.5 * sx)}" stroke-linecap="round" opacity="0.56"/>'
        )
        # Scrolling Himalayan cloud sea & overhead cumulus pillows
        him_clouds = [
            (0.12, 0.32, 340.0, 98.0, 118.0, 0.86),
            (0.86, 0.36, 360.0, 104.0, 128.0, 0.88),
            (0.28, 0.78, 380.0, 114.0, 185.0, 0.92),
            (0.76, 0.84, 400.0, 120.0, 205.0, 0.92),
        ]
        for rx_c, ry_c, cw, ch, spd_c, op_c in him_clouds:
            cw_s = cw * sx
            ch_s = ch * sy
            cx_c = (rx_c * W + p * spd_c * -d * sx) % (W + cw_s * 1.2) - cw_s * 0.6
            cy_c = ry_c * H
            parts.append(
                f'<ellipse cx="{_fmt(cx_c + 20.0 * sx)}" cy="{_fmt(cy_c + ch_s * 0.46)}" '
                f'rx="{_fmt(cw_s * 0.45)}" ry="{_fmt(ch_s * 0.34)}" fill="{INK_DEEP}" opacity="0.22"/>'
            )
            parts.append(_crayon_cloud_bank_svg(cx_c, cy_c, cw_s, ch_s, CELESTIAL_LILAC, opacity=op_c))

    elif b_realm == "swarga_rings":
        # Unbroken concentric billowing Swarga cloud rings around a luminous heavenly portal
        v_cx = W * 0.50 + (20.0 * d * sx)
        v_cy = H * 0.55
        parts.append(
            f'<defs>'
            f'<radialGradient id="{uid}_swarga_core" cx="50%" cy="54%" r="66%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
            f'<stop offset="22%" stop-color="{DIVINE_AMBER}"/>'
            f'<stop offset="48%" stop-color="{MORNING_PEACH}"/>'
            f'<stop offset="74%" stop-color="{CELESTIAL_LILAC}"/>'
            f'<stop offset="100%" stop-color="{ROYAL_INDIGO}"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="url(#{uid}_swarga_core)"/>'
        )
        # Converging golden divine light shafts streaming into the Swarga cloud vortex
        for bi in range(10):
            ang_b = (bi / 10.0) * 2.0 * math.pi + p * 0.42
            bx_out = v_cx + math.cos(ang_b) * W * 0.76
            by_out = v_cy + math.sin(ang_b) * H * 0.76
            bx_out2 = v_cx + math.cos(ang_b + 0.14) * W * 0.76
            by_out2 = v_cy + math.sin(ang_b + 0.14) * H * 0.76
            parts.append(
                f'<polygon points="{_fmt(v_cx)},{_fmt(v_cy)} {_fmt(bx_out)},{_fmt(by_out)} {_fmt(bx_out2)},{_fmt(by_out2)}" '
                f'fill="{SOLAR_HALO}" opacity="0.18"/>'
            )
        # 4 unbroken overlapping scalloped Swarga cloud rings (outer -> inner)
        ring_specs = [
            # (rx_r, ry_r, n_puffs, puff_rx, puff_ry, fill_c, shade_c, rot_spd, op)
            (0.58, 0.54, 22, 165.0, 96.0, WARM_WHITE, CELESTIAL_LILAC, 0.22, 0.94),
            (0.42, 0.39, 18, 132.0, 76.0, IVORY, MORNING_PEACH, -0.34, 0.90),
            (0.28, 0.25, 16, 94.0, 54.0, AURA_CREAM, DIVINE_AMBER, 0.48, 0.84),
            (0.16, 0.14, 12, 58.0, 34.0, SOLAR_HALO, MORNING_PEACH, -0.62, 0.74),
        ]
        for r_idx, (rx_r, ry_r, n_puffs, prx, pry, fc, sc_c, rspd, op_r) in enumerate(ring_specs):
            pulse = 1.0 + 0.04 * math.sin(2.0 * math.pi * p + r_idx * 1.1)
            r_rx = W * rx_r * pulse
            r_ry = H * ry_r * pulse
            # Continuous soft base torus ring behind overlapping puffs so there are zero gaps
            parts.append(
                f'<ellipse cx="{_fmt(v_cx)}" cy="{_fmt(v_cy)}" rx="{_fmt(r_rx)}" ry="{_fmt(r_ry)}" '
                f'fill="none" stroke="{sc_c}" stroke-width="{_fmt(pry * 1.18 * sy)}" opacity="{_fmt(op_r * 0.56)}"/>'
            )
            for pi in range(n_puffs):
                th = (pi / float(n_puffs)) * 2.0 * math.pi + p * rspd * d + r_idx * 0.35
                cx_p = v_cx + math.cos(th) * r_rx
                cy_p = v_cy + math.sin(th) * r_ry
                prx_s = prx * sx * (0.92 + 0.14 * math.sin(pi * 2.3 + r_idx))
                pry_s = pry * sy * (0.92 + 0.14 * math.cos(pi * 1.9 + r_idx))
                parts.append(
                    f'<g opacity="{_fmt(op_r)}">'
                    f'<ellipse cx="{_fmt(cx_p)}" cy="{_fmt(cy_p + pry_s * 0.18)}" '
                    f'rx="{_fmt(prx_s * 0.96)}" ry="{_fmt(pry_s * 0.82)}" fill="{sc_c}" opacity="0.48"/>'
                    f'<ellipse cx="{_fmt(cx_p)}" cy="{_fmt(cy_p)}" '
                    f'rx="{_fmt(prx_s)}" ry="{_fmt(pry_s)}" fill="{fc}"/>'
                    f'<ellipse cx="{_fmt(cx_p - prx_s * 0.18)}" cy="{_fmt(cy_p - pry_s * 0.12)}" '
                    f'rx="{_fmt(prx_s * 0.58)}" ry="{_fmt(pry_s * 0.62)}" fill="{SOLAR_HALO}" opacity="0.64"/>'
                    f'</g>'
                )
            # Crisp golden celestial mandala arc rim on inner edge of each cloud ring
            parts.append(
                f'<ellipse cx="{_fmt(v_cx)}" cy="{_fmt(v_cy)}" rx="{_fmt(r_rx * 0.88)}" ry="{_fmt(r_ry * 0.88)}" '
                f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{_fmt((2.4 - r_idx * 0.3) * sx)}" '
                f'stroke-dasharray="26 14" opacity="{_fmt(0.62 - r_idx * 0.08)}"/>'
            )

    else:  # river_valley
        parts.append(
            f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="{SAGE_HILL}"/>'
            f'<path d="M 0 {_fmt(H * 0.20)} Q {_fmt(W * 0.30)} {_fmt(H * 0.10)} {_fmt(W * 0.58)} {_fmt(H * 0.26)} '
            f'T {_fmt(W)} {_fmt(H * 0.18)} L {_fmt(W)} {_fmt(H)} L 0 {_fmt(H)} Z" fill="{MEADOW_MOSS}" opacity="0.72"/>'
            f'<path d="M {_fmt(W * 0.14)} 0 C {_fmt(W * 0.34)} {_fmt(H * 0.24)} {_fmt(W * 0.44)} {_fmt(H * 0.32)} '
            f'{_fmt(W * 0.56)} {_fmt(H * 0.58)} S {_fmt(W * 0.66)} {_fmt(H * 0.86)} {_fmt(W * 0.78)} {_fmt(H)}" '
            f'fill="none" stroke="{NOON_SKY}" stroke-width="{_fmt(34.0 * sx)}" stroke-linecap="round" opacity="0.76"/>'
            f'<path d="M {_fmt(W * 0.14)} 0 C {_fmt(W * 0.34)} {_fmt(H * 0.24)} {_fmt(W * 0.44)} {_fmt(H * 0.32)} '
            f'{_fmt(W * 0.56)} {_fmt(H * 0.58)} S {_fmt(W * 0.66)} {_fmt(H * 0.86)} {_fmt(W * 0.78)} {_fmt(H)}" '
            f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(9.0 * sx)}" stroke-linecap="round" opacity="0.65"/>'
        )
        for rx_c, ry_c, cw, ch, spd_c, op_c in (
            (0.18, 0.28, 260.0, 86.0, 95.0, 0.86),
            (0.82, 0.32, 280.0, 92.0, 110.0, 0.88),
            (0.26, 0.78, 320.0, 108.0, 160.0, 0.90),
            (0.78, 0.80, 340.0, 114.0, 180.0, 0.90),
        ):
            cw_s, ch_s = cw * sx, ch * sy
            cx_c = (rx_c * W + p * spd_c * -d * sx) % (W + cw_s * 1.2) - cw_s * 0.6
            cy_c = ry_c * H
            parts.append(
                f'<ellipse cx="{_fmt(cx_c + 22.0 * sx)}" cy="{_fmt(cy_c + ch_s * 0.44)}" '
                f'rx="{_fmt(cw_s * 0.44)}" ry="{_fmt(ch_s * 0.34)}" fill="{PLUM_SHADOW}" opacity="0.22"/>'
            )
            parts.append(_crayon_cloud_bank_svg(cx_c, cy_c, cw_s, ch_s, DUSK_CLOUD, opacity=op_c))

    # Subtle radiant golden rim-halo behind the overhead flyer so silhouette pops against any realm
    halo_r = min(W, H) * 0.26
    parts.append(
        f'<defs>'
        f'<radialGradient id="{uid}_flyer_rim" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.60"/>'
        f'<stop offset="52%" stop-color="{DIVINE_AMBER}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{MORNING_PEACH}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<circle cx="{_fmt(flyer_cx)}" cy="{_fmt(flyer_cy)}" r="{_fmt(halo_r)}" fill="url(#{uid}_flyer_rim)"/>'
    )

    parts.append("</g>")
    return "".join(parts)


def _sky_backdrop_svg(
    mode: str,
    phase: float,
    direction: int,
    width: int,
    height: int,
    uid: str,
    flyer_cx: float,
    flyer_cy: float,
    view: str = "side",
    framing: str = "aerial_34",
    altitude: float = 140.0,
) -> str:
    """Render warm-crayon celestial sky, sunlit halo, 3-layer parallax clouds, and distant terrain."""
    zenith, mid_sky, horizon, sun_col, cloud_shade, hill_far, hill_near = _SKY_THEMES.get(
        mode, _SKY_THEMES["soar_glide"]
    )
    W = float(width)
    H = float(height)
    d = direction
    v = _norm_view(view)

    # Mode-aware 3-layer parallax velocity multipliers (cirrus 0.42x, far 0.85x, mid 1.45x)
    mode_px = {
        "hover_levitate": (0.38, 0.06),
        "soar_glide": (1.25, 0.0),
        "divine_ascent": (0.30, 0.95),
        "rapid_swoop_dive": (1.72, -0.78),
        "aerial_bank_turn": (1.42, 0.22),
    }
    vx_m, vy_m = mode_px.get(mode, (1.0, 0.0))
    drift_cirrus_x = (phase * 52.0 * -d * vx_m) % W
    drift_far_x = (phase * 102.0 * -d * vx_m) % W
    drift_mid_x = (phase * 195.0 * -d * vx_m) % W
    drift_far_y = (phase - 0.5) * 46.0 * vy_m
    drift_mid_y = (phase - 0.5) * 82.0 * vy_m

    parts: List[str] = [
        f'<defs>',
        f'<linearGradient id="{uid}_sky" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{zenith}"/>',
        f'<stop offset="56%" stop-color="{mid_sky}"/>',
        f'<stop offset="100%" stop-color="{horizon}"/>',
        f'</linearGradient>',
        f'<radialGradient id="{uid}_halo" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{sun_col}" stop-opacity="0.72"/>',
        f'<stop offset="48%" stop-color="{AURA_CREAM}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{MORNING_PEACH}" stop-opacity="0"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_ground" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{hill_near}"/>',
        f'<stop offset="100%" stop-color="{SANDSTONE}"/>',
        f'</linearGradient>',
        f'</defs>',
    ]

    # Sky wash
    parts.append(f'<rect width="{_fmt(W)}" height="{_fmt(H)}" fill="url(#{uid}_sky)"/>')

    # Celestial sunlit radial glow behind the flyer
    halo_r = min(W, H) * (0.40 if v == "front" else 0.36)
    parts.append(
        f'<circle cx="{_fmt(flyer_cx)}" cy="{_fmt(flyer_cy - 18.0)}" '
        f'r="{_fmt(halo_r)}" fill="url(#{uid}_halo)"/>'
    )

    # Sunbeams tailored to camera view
    if v == "front":
        for i in range(5):
            spread = (i - 2) * 140.0
            parts.append(
                f'<polygon points="{_fmt(flyer_cx + spread * 0.20)},0 '
                f'{_fmt(flyer_cx + spread * 0.20 + 54.0)},0 '
                f'{_fmt(flyer_cx + spread * 1.45 + 115.0)},{_fmt(H * 0.84)} '
                f'{_fmt(flyer_cx + spread * 1.45)},{_fmt(H * 0.84)}" '
                f'fill="{SOLAR_HALO}" opacity="0.12"/>'
            )
    else:
        beam_x = W * (0.20 if d >= 0 else 0.80)
        for i in range(4):
            bx0 = beam_x + (i - 1.5) * 95.0
            bx1 = bx0 + 260.0 * d
            parts.append(
                f'<polygon points="{_fmt(bx0)},0 {_fmt(bx0 + 62.0)},0 '
                f'{_fmt(bx1 + 145.0)},{_fmt(H * 0.82)} {_fmt(bx1)},{_fmt(H * 0.82)}" '
                f'fill="{SOLAR_HALO}" opacity="0.14"/>'
            )

    # Layer 1: High-altitude slow-drifting warm-crayon cirrus streaks
    cirrus_specs = [
        (0.18, 0.10, 210.0, 14.0, 0.42),
        (0.56, 0.08, 250.0, 16.0, 0.38),
        (0.86, 0.13, 190.0, 12.0, 0.40),
    ]
    for cx_r, cy_r, cw, ch, op in cirrus_specs:
        if v == "front":
            cx_c = cx_r * W + (cx_r - 0.5) * (phase - 0.5) * 32.0
        else:
            cx_c = (cx_r * W + drift_cirrus_x) % (W + cw) - cw * 0.5
        parts.append(_crayon_cirrus_wisp_svg(cx_c, cy_r * H + drift_far_y * 0.35, cw, ch, opacity=op))

    # Layer 2: Far parallax cumulus cloud layer
    if v == "3/4":
        far_clouds = [
            (0.14, 0.20, 190.0, 50.0, 0.62),
            (0.42, 0.16, 240.0, 62.0, 0.70),
            (0.76, 0.24, 215.0, 56.0, 0.66),
            (0.92, 0.36, 260.0, 68.0, 0.74),
        ]
        for fx_r, fy_r, cw, ch, op in far_clouds:
            cx_c = (fx_r * W + drift_far_x * 0.78) % (W + cw) - cw * 0.5
            parts.append(_crayon_cloud_bank_svg(cx_c, fy_r * H + drift_far_y, cw, ch, cloud_shade, opacity=op))
    elif v == "front":
        far_clouds = [
            (0.14, 0.22, 260.0, 68.0, 0.74),
            (0.86, 0.22, 260.0, 68.0, 0.74),
            (0.32, 0.15, 200.0, 52.0, 0.62),
            (0.68, 0.15, 200.0, 52.0, 0.62),
        ]
        for fx_r, fy_r, cw, ch, op in far_clouds:
            expand_x = (fx_r - 0.5) * (phase - 0.5) * 44.0
            bob_c = math.sin(2.0 * math.pi * phase + fx_r * 6.0) * 7.0 + drift_far_y
            parts.append(_crayon_cloud_bank_svg(fx_r * W + expand_x, fy_r * H + bob_c, cw, ch, cloud_shade, opacity=op))
    else:
        far_clouds = [
            (0.16, 0.24, 240.0, 62.0),
            (0.52, 0.18, 290.0, 74.0),
            (0.84, 0.28, 250.0, 66.0),
        ]
        for fx_r, fy_r, cw, ch in far_clouds:
            cx_c = (fx_r * W + drift_far_x) % (W + cw) - cw * 0.5
            parts.append(_crayon_cloud_bank_svg(cx_c, fy_r * H + drift_far_y, cw, ch, cloud_shade, opacity=0.72))

    # Pushpaka-Grade Aerial Vista vs Classic Terrain
    fr = _norm_framing(framing, mode=mode, view=v)
    alt_n = _clamp(_sanitize_float(altitude, 140.0) / 260.0, 0.20, 1.35)

    if fr in ("aerial_34", "bird_eye_soar", "cloud_pierce_dive"):
        if fr == "bird_eye_soar":
            hy = H * _clamp(0.24 - 0.04 * (alt_n - 0.5), 0.16, 0.28)
            sea_top_y = hy + H * 0.04
            tilt_h = 2.0 * d
        elif fr == "cloud_pierce_dive":
            hy = H * _clamp(0.64 - 0.08 * (alt_n - 0.5), 0.52, 0.70)
            sea_top_y = hy + H * 0.03
            tilt_h = -8.5 * d
        else:  # aerial_34
            hy = H * _clamp(0.58 - 0.09 * (alt_n - 0.5), 0.45, 0.66)
            sea_top_y = hy + H * 0.06
            tilt_h = 0.0

        parts.append(_distant_mountain_peaks_svg(W, H, hy, phase, d, hill_far, cloud_shade, uid, tilt_deg=tilt_h))
        parts.append(_cumulus_sea_strata_svg(W, H, sea_top_y, phase, d, cloud_shade, uid, framing=fr))
    else:
        hy = H * 0.84
        parts.append(
            f'<path d="M 0 {_fmt(hy + 12)} '
            f'Q {_fmt(W * 0.18)} {_fmt(hy - 42)} {_fmt(W * 0.38)} {_fmt(hy - 6)} '
            f'T {_fmt(W * 0.74)} {_fmt(hy - 22)} '
            f'Q {_fmt(W * 0.90)} {_fmt(hy - 36)} {_fmt(W)} {_fmt(hy + 4)} '
            f'L {_fmt(W)} {_fmt(H)} L 0 {_fmt(H)} Z" '
            f'fill="{hill_far}" opacity="0.78"/>'
        )
        parts.append(
            f'<path d="M 0 {_fmt(H * 0.89)} '
            f'Q {_fmt(W * 0.26)} {_fmt(H * 0.855)} {_fmt(W * 0.52)} {_fmt(H * 0.885)} '
            f'T {_fmt(W)} {_fmt(H * 0.875)} '
            f'L {_fmt(W)} {_fmt(H)} L 0 {_fmt(H)} Z" '
            f'fill="url(#{uid}_ground)"/>'
        )
        parts.append(
            f'<path d="M 0 {_fmt(H * 0.89)} '
            f'Q {_fmt(W * 0.26)} {_fmt(H * 0.855)} {_fmt(W * 0.52)} {_fmt(H * 0.885)} '
            f'T {_fmt(W)} {_fmt(H * 0.875)}" '
            f'fill="none" stroke="{SCENERY_INK}" stroke-width="1.6" opacity="0.38"/>'
        )
        mid_clouds = [
            (0.18, 0.58, 330.0, 86.0, 0.84),
            (0.54, 0.64, 270.0, 70.0, 0.76),
            (0.84, 0.48, 310.0, 82.0, 0.84),
        ]
        for mx_r, my_r, cw, ch, op in mid_clouds:
            cx_c = (mx_r * W + drift_mid_x * 0.88) % (W + cw) - cw * 0.5
            parts.append(_crayon_cloud_bank_svg(cx_c, my_r * H + drift_mid_y, cw, ch, cloud_shade, opacity=op))

    parts.append(_cloud_parallax_streaks_svg(mode, phase, d, W, H, view=v, layer="mid"))

    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. Standalone 1280x720 Celestial Flight Frame (3-View Parity)
# ---------------------------------------------------------------------------



def _get_crayon_defs() -> str:
    try:
        import crayon_human as _ch_mod
        return str(getattr(_ch_mod, "DEFS", "") or "")
    except Exception:
        return ""

def celestial_flight_frame(
    canon: str = "hanuman",
    mode: str = "soar_glide",
    phase: float = 0.5,
    direction: int = 1,
    width: int = 1280,
    height: int = 720,
    altitude: float = 140.0,
    scale: float = 0.24,
    unarmed: bool = False,
    uid: Optional[str] = None,
    view: str = "side",
    show_scarves: Union[str, bool] = "auto",
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
    framing: str = "auto",
    carry_sanjeevani: bool = False,
    _embed_crayon_defs: bool = True,
    birdseye_realm: str = "auto",
) -> str:
    """Render a complete standalone SVG frame of a celestial being flying naturally.

    Supports full 3-View Parity (`"front"`, `"3/4"`, and `"side"`) and Pushpaka-Grade
    Aerial Cinema Framings (`"aerial_34"`, `"bird_eye_soar"`, `"cloud_pierce_dive"`):
    - Deep sunlit cumulus sea below, curved horizon & distant Himalayan/sacred peaks,
      passing foreground cloud wisps, and dynamic altitude perspective scaling.
    - `carry_sanjeevani=True` for Hanuman renders the glowing Dronagiri / Sanjeevani
      mountain peak cradled heroically on his raised palm.
    - Sculpted wind-swept soaring saree pleats with visible bare feet & golden anklets
      and weapon-clear trailing crimson-gold pallu/uttariya routing for Durga & Devis.
    - Cleanly embeds `crayon_human.DEFS` with full NaN/Inf safety.
    """
    m = _norm_mode(mode)
    p = _sanitize_phase(phase, default=0.5)
    d = _norm_direction(direction)
    alt = max(0.0, _sanitize_float(altitude, 140.0))
    fr = _norm_framing(framing, mode=m, view=view)
    v = _norm_view(view)
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(180, int(_sanitize_float(height, 720)))
    frame_uid = _clean_uid(uid, prefix="cff")
    cname = _resolve_canon_name(canon)

    pose = flight_pose_dict(
        mode=m,
        phase=p,
        direction=d,
        altitude=alt,
        view=v,
        canon=cname,
        retract_extra_arms=retract_extra_arms,
        retract_t=retract_t,
    )

    sx = W / 1280.0
    sy = H / 720.0
    alt_scale_mult = _altitude_scale_factor(alt, framing=fr)
    char_scale = max(0.07, _sanitize_float(scale, 0.24) * alt_scale_mult) * min(sx, sy)

    is_birdseye = (v == "birdseye" or fr == "bird_eye_soar")
    b_realm = _resolve_birdseye_realm(cname, mode=m, realm=birdseye_realm) if is_birdseye else "river_valley"

    alt_lift = _clamp(alt * 0.35, 0.0, 95.0) * sy
    if is_birdseye:
        # Place flyer slightly off-center toward leading trajectory to leave dramatic room for perspective ribbons
        center_ratio = 0.54 if d >= 0 else 0.46
        base_cx = _clamp(W * center_ratio + pose["bob_dx"] * sx, W * 0.34, W * 0.66)
        base_cy = H * 0.46 - alt_lift * 0.25 + pose["bob_dy"] * sy
        base_cy = _clamp(base_cy, H * 0.34, H * 0.54)
        ground_y = _clamp(base_cy + (155.0 + alt * 0.32) * sy, H * 0.66, H * 0.88)
    else:
        center_ratio = 0.50 if v == "front" else 0.52
        base_cx = W * center_ratio + pose["bob_dx"] * sx
        base_cy = H * 0.46 - alt_lift * 0.72 + pose["bob_dy"] * sy
        base_cy = _clamp(base_cy, H * 0.32, H * 0.49)
        ground_y = H * 0.88

    scarf_cols = _SCARF_PALETTES.get(cname, (SAFFRON, VERMILION, GOLD_BRIGHT))

    char_obj = _build_flying_character(
        canon=cname,
        pose=pose,
        uid=f"{frame_uid}_char",
        unarmed=unarmed,
        retract_extra_arms=retract_extra_arms,
        retract_t=retract_t,
        carry_sanjeevani=carry_sanjeevani,
    )
    _safe_place_character(char_obj, base_cx, base_cy, scale=char_scale, flip=False)
    char_svg = _extract_character_svg(char_obj)

    if is_birdseye:
        extra_bird_pitch = (14.0 if m == "rapid_swoop_dive" else (11.0 if m in ("soar_glide", "aerial_bank_turn") else 6.0)) * d
        pitch = _clamp(pose["tilt_deg"] + extra_bird_pitch, -58.0, 58.0)
        bank_sx = pose["bank_scale_x"] * 1.03
        bird_sy = 0.80 if m in ("soar_glide", "rapid_swoop_dive", "aerial_bank_turn") else 0.85
    else:
        pitch = pose["tilt_deg"]
        bank_sx = pose["bank_scale_x"]
        bird_sy = 1.0
    if abs(bank_sx - 1.0) > 1e-3 or abs(bird_sy - 1.0) > 1e-3:
        char_transform = (
            f"translate({_fmt(base_cx)} {_fmt(base_cy)}) "
            f"rotate({_fmt(pitch)}) "
            f"scale({_fmt(bank_sx)} {_fmt(bird_sy)}) "
            f"translate({_fmt(-base_cx)} {_fmt(-base_cy)})"
        )
    else:
        char_transform = f"rotate({_fmt(pitch)} {_fmt(base_cx)} {_fmt(base_cy)})"

    if v == "front":
        sh_offset = (8.0 * d * sx) if m == "aerial_bank_turn" else 0.0
    elif v == "3/4":
        sh_offset = (-14.0 * d * sx) if m in ("soar_glide", "rapid_swoop_dive", "aerial_bank_turn") else 0.0
    else:
        sh_offset = (22.0 * d * sx) if m in ("rapid_swoop_dive", "aerial_bank_turn") else 0.0

    crayon_defs_block = ""
    if _embed_crayon_defs:
        _cdefs = _get_crayon_defs().strip()
        if _cdefs:
            crayon_defs_block = f"<defs>{_cdefs}</defs>"

    if is_birdseye:
        parts: List[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
            crayon_defs_block,
            _birdseye_world_backdrop_svg(
                m, p, d, W, H, frame_uid, base_cx, base_cy,
                altitude=alt, canon=cname, realm=b_realm,
            ),
            _birdseye_overhead_shadow_svg(
                base_cx, base_cy, alt, min(sx, sy), d, m, f"{frame_uid}_sh",
                bob_dy=pose["bob_dy"], realm=b_realm,
            ),
            _birdseye_cloud_break_shockwaves_svg(
                m, p, base_cx, base_cy, d, min(sx, sy), f"{frame_uid}_sw",
                bounds=(float(W), float(H)), realm=b_realm,
            ),
            _birdseye_perspective_ribbons_svg(
                m, p, base_cx, base_cy, d, min(sx, sy), f"{frame_uid}_rib",
                scarf_cols, bounds=(float(W), float(H)),
                whip_lag=pose["scarf_whip_lag"], canon=cname,
            ),
            _secondary_cloth_and_hair_svg(
                canon=cname,
                mode=m,
                phase=p,
                cx=base_cx,
                cy=base_cy,
                direction=d,
                scale=min(sx, sy),
                uid=f"{frame_uid}_sec",
                view="3/4",
                pitch_deg=pitch,
                char_scale=char_scale,
                bounds=(float(W), float(H)),
                whip_lag=pose["scarf_whip_lag"],
            ),
            f'<g id="{frame_uid}_flyer" transform="{char_transform}">',
            char_svg,
            "</g>",
            _cloud_wisps_and_motes_svg(m, p, base_cx, base_cy, d, min(sx, sy), f"{frame_uid}_fg", view="3/4"),
            _pushpaka_foreground_cloud_wisps_svg(m, p, d, float(W), float(H), f"{frame_uid}_pw", framing="bird_eye_soar"),
            f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="8" '
            f'fill="none" stroke="{VELLUM_EDGE}" stroke-width="2.2" opacity="0.55"/>',
            "</svg>",
        ]
    else:
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
            crayon_defs_block,
            _sky_backdrop_svg(m, p, d, W, H, frame_uid, base_cx, base_cy, view=v, framing=fr, altitude=alt),
            _ground_shadow_svg(
                base_cx, ground_y, alt, min(sx, sy), f"{frame_uid}_sh",
                x_offset=sh_offset, bob_dy=pose["bob_dy"],
            ),
            _wind_slipstreams_svg(
                m, p, base_cx, base_cy, d, min(sx, sy), f"{frame_uid}_fx", view=v, bounds=(float(W), float(H))
            ),
            (
                _scarf_ribbons_svg(
                    m,
                    p,
                    base_cx - (235.0 * char_scale) * math.sin(math.radians(pitch)),
                    base_cy + (235.0 * char_scale) * math.cos(math.radians(pitch)),
                    d,
                    min(sx, sy),
                    f"{frame_uid}_fx",
                    scarf_cols,
                    view=v,
                    whip_lag=pose["scarf_whip_lag"],
                    bounds=(float(W), float(H)),
                    canon=cname,
                )
                if _resolve_show_scarves(show_scarves, cname)
                else _aerodynamic_wake_svg(
                    m,
                    p,
                    base_cx - (185.0 * char_scale) * math.sin(math.radians(pitch)),
                    base_cy + (185.0 * char_scale) * math.cos(math.radians(pitch)),
                    d,
                    min(sx, sy),
                    f"{frame_uid}_fx",
                    view=v,
                    whip_lag=pose["scarf_whip_lag"],
                )
            ),
            _secondary_cloth_and_hair_svg(
                canon=cname,
                mode=m,
                phase=p,
                cx=base_cx,
                cy=base_cy,
                direction=d,
                scale=min(sx, sy),
                uid=f"{frame_uid}_sec",
                view=v,
                pitch_deg=pitch,
                char_scale=char_scale,
                bounds=(float(W), float(H)),
                whip_lag=pose["scarf_whip_lag"],
            ),
            f'<g id="{frame_uid}_flyer" transform="{char_transform}">',
            char_svg,
            "</g>",
            _cloud_wisps_and_motes_svg(m, p, base_cx, base_cy, d, min(sx, sy), f"{frame_uid}_fg", view=v),
            _cloud_parallax_streaks_svg(m, p, d, float(W), float(H), view=v, layer="fg"),
            _pushpaka_foreground_cloud_wisps_svg(m, p, d, float(W), float(H), f"{frame_uid}_pw", framing=fr),
            f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="8" '
            f'fill="none" stroke="{VELLUM_EDGE}" stroke-width="2.2" opacity="0.55"/>',
            "</svg>",
        ]
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. Five-Panel Editorial Flight Catalog Sheet (3-View Parity)
# ---------------------------------------------------------------------------


def _strip_outer_svg(svg_str: str) -> str:
    """Extract inner SVG markup from a standalone `<svg ...>...</svg>` document."""
    m_open = re.search(r"<svg\b[^>]*>", svg_str, flags=re.IGNORECASE)
    m_close = svg_str.rfind("</svg>")
    if m_open and m_close != -1:
        return svg_str[m_open.end():m_close]
    return svg_str


def render_flight_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: str = "side",
) -> str:
    """Render a 5-panel warm-parchment catalog showcasing all 5 natural flight modes.

    Supports `"front"`, `"3/4"` (`"3-4"`, `"three_quarter"`), and `"side"` views.

    Showcases:
      1. Soar Glide        — Hanuman
      2. Hover Levitate    — Vishnu
      3. Divine Ascent     — Shiva
      4. Rapid Swoop Dive  — Durga
      5. Aerial Bank Turn  — Indra
    """
    W = max(960, int(_sanitize_float(width, 1920)))
    H = max(540, int(_sanitize_float(height, 1080)))
    v = _norm_view(view)
    sheet_uid = _next_uid("cfcat")

    sx = W / 1920.0
    sy = H / 1080.0

    header_h = 112.0 * sy
    margin_x = 34.0 * sx
    margin_b = 26.0 * sy
    gap_x = 24.0 * sx
    gap_y = 22.0 * sy

    avail_h = H - header_h - margin_b - gap_y
    row_h = avail_h * 0.5
    card_w_top = (W - 2.0 * margin_x - 2.0 * gap_x) / 3.0
    card_w_bot = card_w_top * 1.12
    bot_total_w = 2.0 * card_w_bot + gap_x
    bot_start_x = (W - bot_total_w) * 0.5

    slots: List[Tuple[float, float, float, float]] = [
        (margin_x + i * (card_w_top + gap_x), header_h, card_w_top, row_h)
        for i in range(3)
    ] + [
        (bot_start_x + i * (card_w_bot + gap_x), header_h + row_h + gap_y, card_w_bot, row_h)
        for i in range(2)
    ]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"<defs>{_get_crayon_defs()}",
        f'<linearGradient id="{sheet_uid}_bg" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{IVORY}"/>',
        f'<stop offset="50%" stop-color="{PARCHMENT}"/>',
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>',
        "</linearGradient>",
        f'<linearGradient id="{sheet_uid}_hdr" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'<stop offset="0%" stop-color="{CARD_CREAM}"/>',
        f'<stop offset="50%" stop-color="{BUTTER_CREAM}"/>',
        f'<stop offset="100%" stop-color="{CARD_CREAM}"/>',
        "</linearGradient>",
    ]

    for idx, (cx, cy, cw, ch) in enumerate(slots):
        pad = 10.0 * sx
        art_h = ch - 78.0 * sy
        parts.append(
            f'<clipPath id="{sheet_uid}_clip_{idx}">'
            f'<rect x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(cw - 2.0 * pad)}" height="{_fmt(art_h)}" rx="{_fmt(10.0 * sx)}"/>'
            "</clipPath>"
        )
    parts.append("</defs>")

    # Parchment sheet background & double editorial border
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{sheet_uid}_bg)"/>')
    parts.append(
        f'<rect x="{_fmt(12.0 * sx)}" y="{_fmt(12.0 * sy)}" '
        f'width="{_fmt(W - 24.0 * sx)}" height="{_fmt(H - 24.0 * sy)}" '
        f'rx="{_fmt(14.0 * sx)}" fill="none" stroke="{FOLK_OCHRE}" stroke-width="{_fmt(3.2 * sx)}"/>'
    )
    parts.append(
        f'<rect x="{_fmt(18.0 * sx)}" y="{_fmt(18.0 * sy)}" '
        f'width="{_fmt(W - 36.0 * sx)}" height="{_fmt(H - 36.0 * sy)}" '
        f'rx="{_fmt(10.0 * sx)}" fill="none" stroke="{INK}" stroke-width="{_fmt(1.4 * sx)}" opacity="0.52"/>'
    )

    # Header banner
    view_suffix = ""
    if v == "front":
        view_suffix = " (FRONT VIEW)"
    elif v == "3/4":
        view_suffix = " (3/4 VIEW)"
    elif v == "birdseye":
        view_suffix = " (BIRD'S-EYE VIEW)"

    parts.append(
        f'<rect x="{_fmt(margin_x)}" y="{_fmt(24.0 * sy)}" '
        f'width="{_fmt(W - 2.0 * margin_x)}" height="{_fmt(72.0 * sy)}" '
        f'rx="{_fmt(12.0 * sx)}" fill="url(#{sheet_uid}_hdr)" '
        f'stroke="{GOLD_DEEP}" stroke-width="{_fmt(2.4 * sx)}"/>'
    )
    parts.append(
        f'<text x="{_fmt(W * 0.5)}" y="{_fmt(58.0 * sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(29.0 * sy)}" font-weight="bold" '
        f'fill="{INK}">CELESTIAL FLIGHT SYSTEM — 5 NATURAL FLIGHT MODES{view_suffix}</text>'
    )
    parts.append(
        f'<text x="{_fmt(W * 0.5)}" y="{_fmt(83.0 * sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(14.5 * sy)}" '
        f'fill="{SCENERY_INK}">Aerodynamic Pitch  •  Tucked Knees &amp; Dangling Ankles  •  '
        f'Billowing Uttariya Ribbons  •  Altitude-Scaled Ground Shadows</text>'
    )

    # Render each of the 5 catalog panels
    for idx, ((canon, mode, label, phase, direction, altitude), (cx, cy, cw, ch)) in enumerate(
        zip(CATALOG_LINEUP, slots)
    ):
        pad = 10.0 * sx
        art_x = cx + pad
        art_y = cy + pad
        art_w = cw - 2.0 * pad
        art_h = ch - 78.0 * sy

        # Card frame
        parts.append(
            f'<rect x="{_fmt(cx)}" y="{_fmt(cy)}" width="{_fmt(cw)}" height="{_fmt(ch)}" '
            f'rx="{_fmt(12.0 * sx)}" fill="{CARD_CREAM}" '
            f'stroke="{GOLD_DEEP}" stroke-width="{_fmt(2.2 * sx)}"/>'
        )

        # Render full 1280x720 flight scene & embed inside clipped nested <svg>
        scene_svg = celestial_flight_frame(
            canon=canon,
            mode=mode,
            phase=phase,
            direction=direction,
            width=1280,
            height=720,
            altitude=altitude,
            scale=0.195,
            uid=f"{sheet_uid}_p{idx}",
            view=v,
            _embed_crayon_defs=False,
        )
        inner_scene = _strip_outer_svg(scene_svg)
        parts.append(
            f'<g clip-path="url(#{sheet_uid}_clip_{idx})">'
            f'<svg x="{_fmt(art_x)}" y="{_fmt(art_y)}" width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">'
            f'{inner_scene}'
            "</svg>"
            "</g>"
        )
        parts.append(
            f'<rect x="{_fmt(art_x)}" y="{_fmt(art_y)}" width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'rx="{_fmt(10.0 * sx)}" fill="none" stroke="{INK}" stroke-width="{_fmt(1.6 * sx)}" opacity="0.62"/>'
        )

        # Caption bar below artwork
        pose_info = flight_pose_dict(mode=mode, phase=phase, direction=direction, altitude=altitude, view=v)
        subtitle = _MODE_TITLES.get(mode, (mode, ""))[1]
        cap_y = art_y + art_h + 26.0 * sy
        parts.append(
            f'<text x="{_fmt(cx + 16.0 * sx)}" y="{_fmt(cap_y)}" '
            f'font-family="Georgia, serif" font-size="{_fmt(18.5 * sy)}" font-weight="bold" '
            f'fill="{INK}">{idx + 1}. {label}</text>'
        )
        parts.append(
            f'<text x="{_fmt(cx + 16.0 * sx)}" y="{_fmt(cap_y + 22.0 * sy)}" '
            f'font-family="Georgia, serif" font-size="{_fmt(13.0 * sy)}" '
            f'fill="{SCENERY_INK}">{subtitle}</text>'
        )
        # Compact telemetry pill on right side of caption bar
        pill_w = 192.0 * sx
        pill_x = cx + cw - pill_w - 14.0 * sx
        pill_y = art_y + art_h + 12.0 * sy
        parts.append(
            f'<rect x="{_fmt(pill_x)}" y="{_fmt(pill_y)}" width="{_fmt(pill_w)}" height="{_fmt(42.0 * sy)}" '
            f'rx="{_fmt(8.0 * sx)}" fill="{BUTTER_CREAM}" stroke="{VELLUM_EDGE}" stroke-width="{_fmt(1.4 * sx)}"/>'
        )
        parts.append(
            f'<text x="{_fmt(pill_x + pill_w * 0.5)}" y="{_fmt(pill_y + 17.5 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(11.5 * sy)}" font-weight="bold" '
            f'fill="{INK}">pitch {pose_info["tilt_deg"]:+.1f}°  •  alt {int(altitude)}px</text>'
        )
        parts.append(
            f'<text x="{_fmt(pill_x + pill_w * 0.5)}" y="{_fmt(pill_y + 34.0 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(11.0 * sy)}" '
            f'fill="{SCENERY_INK}">{v}  •  sh {pose_info["shadow_scale"]:.2f}x  •  op {pose_info["shadow_opacity"]:.2f}</text>'
        )

    parts.append("</svg>")
    return "".join(parts)


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for any aerial mythological shot where gods, devis, vanaras, rishis, or celestials "
        "(Hanuman, Narada, Garuda-mounted Vishnu, Durga, Shiva, Kali, Indra, Ravana, Gandharvas, "
        "Apsaras) hover, soar, ascend, swoop-dive, or carve banking turns across warm-crayon skies "
        "in `front`, `3/4`, or `side` views. Features upward/downward buoyancy inertia lag, tilted "
        "banking posture (`bank_roll_deg`, `torso_pitch_deg`, `hip_pitch_deg`), painterly cumulus "
        "clouds with depth-layered warm-parchment parallax streaks, aerodynamic multi-arm articulation "
        "(or sleek 2-arm retraction via `retract_extra_arms=True`), traveling-wave phase-lagged "
        "uttariya scarves, sari pallu, pleated dhoti tails, flowing hair/jata streams opposite the "
        "flight vector, warm-gold slipstream wisps, and full NaN/Inf phase safety."
    ),
    "avoid_when": (
        "Avoid for grounded temple dialogue, seated throne scenes, or foot-planted melee duels "
        "where contact shadows and ground-weight shifts are required."
    ),
    "multi_arm_flight_modes": {
        "rapid_swoop_dive": "Extra arms streamline swept-back like falcon wings along the dive vector.",
        "hover_levitate": "Primary and extra arms poise weapon-ready with 3-harmonic breathing buoyancy.",
        "divine_ascent": "Chest-lifted skyward surge with radiant uplifted multi-arm crescent.",
        "soar_glide": "Lead arm reaches forward while trailing and extra arms feather aerodynamically.",
        "aerial_bank_turn": "Outside-of-turn arms extend wide for counter-balance while inside arms tuck.",
        "retract_extra_arms": "Set `retract_extra_arms=True` to tuck extra arms cleanly into a sleek 2-arm silhouette.",
    },
    "narration_beats": [
        "celestial_entry",
        "divine_descent",
        "sky_pursuit",
        "aerial_bank_maneuver",
        "serene_levitation",
    ],
    "aerial_framings": {
        "aerial_34": "Pushpaka-grade elevated 3/4 sky vista with deep sunlit cumulus sea, curved horizon, distant Himalayan peaks, and passing foreground wisps.",
        "bird_eye_soar": "High-angle bird's-eye overhead flight composition (`view='birdseye'` / `'top_down'`) with foreshortened overhead silhouettes, perspective-tapering uttariya/pallu ribbons, cloud-break ring shockwaves, and distant ocean/mountain/Swarga parallax below.",
        "cloud_pierce_dive": "Dramatic tilted cloud-break canyon plunge with golden-coral rim-lit parted cloud walls and expanding mist shockwaves.",
    },
    "birdseye_realms": {
        "ocean_lanka": "Warm-indigo ocean-crossing expanse with scrolling perspective wave-crest foam, distant Golden Lanka shore & Trikuta spires, and cloud-island shadows (auto-selected for Hanuman, Rama, Ravana).",
        "himalayan_clouds": "High-angle Himalayan snow-capped ridge massif, glacier gorge river, and drifting alpine cloud sea below (auto-selected for Shiva, Durga, Parvati, Kali).",
        "swarga_rings": "Concentric perspective elliptical Swarga cloud rings radiating around a luminous golden heavenly portal with converging light shafts (auto-selected for Vishnu, Indra, Surya, Lakshmi, Narada).",
        "river_valley": "High-angle sacred river-valley tapestry with meandering golden-lit river and drifting overhead cloud islands.",
    },
    "special_features": {
        "birdseye_high_angle_flight": "Pass `view='birdseye'` or `view='top_down'` (and optional `birdseye_realm='auto'|'ocean_lanka'|'himalayan_clouds'|'swarga_rings'|'river_valley'`) for foreshortened overhead flight silhouettes, long streaming uttariya/pallu ribbons in perspective, cloud-break ring shockwaves, and altitude-reactive overhead shadows.",
        "carry_sanjeevani": "Set `carry_sanjeevani=True` for `canon='hanuman'` to render the glowing Dronagiri/Sanjeevani mountain peak cradled on his raised palm.",
        "durga_soaring_saree": "Automatically sculpts wind-swept 3/4 & side soaring saree pleats with visible bare feet/anklets and routes crimson-gold pallu/uttariya cleanly behind her torso clear of her upper weapon cluster.",
        "dynamic_altitude_scaling": "Automatically scales flyer perspective, horizon elevation, and cloud-sea depth across altitude ranges for Hanuman, Vishnu, Durga, Shiva, Narada, and all registered canons.",
    },
    "recommended_views": ["side", "3/4", "front", "birdseye"],
    "recommended_sfx": [
        "celestial_wind_rush",
        "divine_aura_hum",
        "cloth_billow_whoosh",
        "swoop_dive_air_cut",
        "temple_chime_shimmer",
    ],
}


__all__ = [
    "FLIGHT_MODES",
    "FLIGHT_VIEWS",
    "AERIAL_FRAMINGS",
    "BIRDSEYE_REALMS",
    "UTTARIYA_WEARERS",
    "MULTI_ARM_DEITIES",
    "SARI_PALLU_WEARERS",
    "CATALOG_LINEUP",
    "USAGE_NOTES",
    "multi_arm_flight_articulation",
    "flight_pose_dict",
    "flight_fx_svg",
    "celestial_flight_frame",
    "render_flight_catalog_sheet",
]
