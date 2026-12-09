"""
side_body_anatomy.py — Studio-Grade Realistic Side & 3/4 Human Torso, S-Curve Spine,
Seamless Neck-to-Shoulder & Hip-to-Thigh Puppet Anatomy + Ergonomics Engine (v99.0.0).

Features 8 unmistakable side & 3/4 body silhouettes (BODY_TYPES_6 + divine + vanara):
  - "athletic_hero" (alias: "heroic"): broad S-curved deltoids, sculpted chest plane, clean V-taper
  - "divine":        poised, noble deity proportions, serene upright chest & balanced shoulder sweep
  - "devi_graceful" (alias: "devi"):   slender trapezius sweep, sculpted bust, graceful waist & hip S-curve
  - "ascetic_lean"  (alias: "sage"):   slender dignified ribcage, subtle clavicular & costal planes
  - "asura_heavy"   (alias: "asura"):  massive barrel chest, sweeping traps & bull-neck, broad powerful hips
  - "royal_stout":   dignified full chest, warm rounded belly in both side & 3/4 views (Kubera/Indra)
  - "youth_slim"    (alias: "youth"):  slender youthful torso, softer proportions, gentle ribcage-to-hip taper
  - "vanara":        agile, compact broad-shouldered monkey-warrior torso with taut waist & athletic poise

v99.0.0 Upgrades:
  - Organic S-curved trapezius-to-deltoid slopes (zero neck-shoulder pinch points or boxy ribcages)
  - Natural upward-sweeping clavicular & sternal cel-shading planes + delto-pectoral transitions
  - Smooth lumbar-to-hip S-curves and continuous upper-thigh root overlaps for seamless leg attachment
  - Articulation-ready `breath`, `lean`, and `twist` morphs (all NaN/Inf safe)
  - Agent ergonomics: `BODY_TYPE_ALIASES`, `normalize_body_type(...)`, `normalize_view(...)` with
    `difflib` typo hints, `list_body_types()`, and one-line `render_side_torso_preset(...)`

100% warm grainy Shin-chan crayon palette compliant (0 pure black, 0 pure white, 0 neon RGB,
0 cold cyan) and 100% backward compatible with all existing signatures.
"""

from __future__ import annotations

import difflib
import itertools
import math
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    import crayon_human as _ch
    SKINS: Dict[str, Dict[str, str]] = _ch.SKINS
    OUT: str = _ch.OUT
    GOLD: str = _ch.GOLD
except Exception:
    OUT = "#1f1840"
    GOLD = "#f2c44d"
    SKINS = {
        "blue": {"base": "#a9c4f0", "mid": "#b6cef6", "light": "#d6e4ff", "shade": "#6f8fcc", "edge": "#7f9fd8"},
        "fair": {"base": "#f6d3b4", "mid": "#fbdcc0", "light": "#fff0de", "shade": "#d49a74", "edge": "#dba37c"},
        "tan": {"base": "#e0a878", "mid": "#e8b588", "light": "#f4cba5", "shade": "#b3744a", "edge": "#bf8156"},
        "brown": {"base": "#b97a4e", "mid": "#c4865a", "light": "#d9a074", "shade": "#8a5232", "edge": "#935a38"},
        "dark": {"base": "#8c5a3c", "mid": "#97664a", "light": "#b08060", "shade": "#5c3722", "edge": "#6a4129"},
    }

# Warm studio ink & shading constants (100% palette_audit compliant)
STROKE_INK = "#2a1f45"
SHADOW_PLUM = "#221638"
SHADOW_UMBER = "#2c1d12"
SUN_HIGHLIGHT = "#fff0c8"
WARM_BOUNCE = "#f4dfb8"
WARM_PARCHMENT = "#f6ebd4"
WARM_CARD_BG = "#f2e6cf"
WARM_BORDER = "#c98b5b"
WARM_TEXT = "#2c1d12"
WARM_MUTED = "#5c4636"

# Original 6-tuple preserved for 100% backward compatibility
BODY_TYPES_6 = (
    "athletic_hero",
    "asura_heavy",
    "devi_graceful",
    "ascetic_lean",
    "royal_stout",
    "youth_slim",
)

# Full v99.0.0 canonical tuple (all 8 builds)
BODY_TYPES_ALL = (
    "athletic_hero",
    "divine",
    "devi_graceful",
    "ascetic_lean",
    "asura_heavy",
    "royal_stout",
    "youth_slim",
    "vanara",
)

BODY_TYPE_SPECS: Dict[str, Dict[str, Any]] = {
    "athletic_hero": dict(
        build_def=1.04, muscle_def=0.78, posture_def=0.18,
        chest_dx=14.0, waist_dx=-6.0, belly_dx=-6.0, back_dx=-10.0,
        trap_hump=8.0, neck_thick=3.0, glute_dx=-6.0,
        shoulder_spread=16.0, limb_scale=1.06, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Heroic warrior build with broad S-curved deltoids, sculpted chest plane, and clean V-taper.",
    ),
    "divine": dict(
        build_def=1.06, muscle_def=0.68, posture_def=0.28,
        chest_dx=16.0, waist_dx=-7.0, belly_dx=-7.0, back_dx=-10.0,
        trap_hump=7.0, neck_thick=2.0, glute_dx=-5.0,
        shoulder_spread=20.0, limb_scale=1.06, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Poised, noble divine deity build with serene upright chest and graceful broad shoulders.",
    ),
    "asura_heavy": dict(
        build_def=1.28, muscle_def=1.0, posture_def=-0.10,
        chest_dx=42.0, waist_dx=26.0, belly_dx=24.0, back_dx=-34.0,
        trap_hump=30.0, neck_thick=20.0, glute_dx=-22.0,
        shoulder_spread=40.0, limb_scale=1.32, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Massive barrel-chested titan/asura build with sweeping traps, bull-neck, and heavy hips.",
    ),
    "devi_graceful": dict(
        build_def=0.94, muscle_def=0.05, posture_def=0.16,
        chest_dx=8.0, waist_dx=-6.0, belly_dx=-1.0, back_dx=3.0,
        trap_hump=0.0, neck_thick=-4.0, glute_dx=-10.0,
        shoulder_spread=4.0, limb_scale=0.88, is_female_body=True,
        default_gender="female", default_age="adult",
        summary="Graceful feminine deity build with slender neck-to-shoulder sweep, sculpted bust, and flowing hip S-curve.",
    ),
    "ascetic_lean": dict(
        build_def=0.82, muscle_def=-0.50, posture_def=-0.14,
        chest_dx=-10.0, waist_dx=-16.0, belly_dx=-14.0, back_dx=10.0,
        trap_hump=0.0, neck_thick=-8.0, glute_dx=10.0,
        shoulder_spread=-2.0, limb_scale=0.82, is_female_body=False,
        default_gender="male", default_age="elder",
        summary="Slender sage/rishi build with dignified lean ribcage, subtle clavicular planes, and natural shoulder taper.",
    ),
    "royal_stout": dict(
        build_def=1.24, muscle_def=0.05, posture_def=0.06,
        chest_dx=20.0, waist_dx=36.0, belly_dx=48.0, back_dx=-14.0,
        trap_hump=9.0, neck_thick=11.0, glute_dx=-12.0,
        shoulder_spread=18.0, limb_scale=1.16, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Dignified full-chested royal/merchant build with warm rounded belly in both side and 3/4 views.",
    ),
    "youth_slim": dict(
        build_def=0.86, muscle_def=-0.15, posture_def=0.10,
        chest_dx=-8.0, waist_dx=-11.0, belly_dx=-8.0, back_dx=9.0,
        trap_hump=0.0, neck_thick=-6.0, glute_dx=8.0,
        shoulder_spread=-4.0, limb_scale=0.84, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Slender youthful torso with softer proportions and gentle ribcage-to-hip taper.",
    ),
    "vanara": dict(
        build_def=1.08, muscle_def=0.88, posture_def=-0.06,
        chest_dx=22.0, waist_dx=-8.0, belly_dx=-8.0, back_dx=-14.0,
        trap_hump=15.0, neck_thick=8.0, glute_dx=-12.0,
        shoulder_spread=26.0, limb_scale=1.12, is_female_body=False,
        default_gender="male", default_age="adult",
        summary="Agile, compact monkey-warrior build with broad deltoids, deep chest, taut waist, and athletic poise.",
    ),
}

# Backward-compatible registry alias (also discovered by test_full_kit.py G14)
BODY_TYPES: Dict[str, Dict[str, Any]] = BODY_TYPE_SPECS

# Forgiving body_type alias map covering all canonical builds, crayon_human.BODY_TYPES & natural descriptors
BODY_TYPE_ALIASES: Dict[str, str] = {
    # Canonical 8
    "athletic_hero": "athletic_hero",
    "divine": "divine",
    "asura_heavy": "asura_heavy",
    "devi_graceful": "devi_graceful",
    "ascetic_lean": "ascetic_lean",
    "royal_stout": "royal_stout",
    "youth_slim": "youth_slim",
    "vanara": "vanara",
    # crayon_human.BODY_TYPES (all 7 explicitly mapped)
    "standard": "athletic_hero",
    "thin": "ascetic_lean",
    "athletic": "athletic_hero",
    "heavy_muscular": "asura_heavy",
    "pot_bellied": "royal_stout",
    "stout": "royal_stout",
    "elderly_frail": "ascetic_lean",
    # Natural descriptors — athletic_hero
    "normal": "athletic_hero",
    "average": "athletic_hero",
    "avg": "athletic_hero",
    "default": "athletic_hero",
    "balanced": "athletic_hero",
    "hero": "athletic_hero",
    "heroic": "athletic_hero",
    "warrior": "athletic_hero",
    "fit": "athletic_hero",
    "toned": "athletic_hero",
    "prince": "athletic_hero",
    "kshatriya": "athletic_hero",
    "archer": "athletic_hero",
    # Natural descriptors — divine
    "deva": "divine",
    "deity": "divine",
    "god": "divine",
    "celestial": "divine",
    "shiva": "divine",
    "mahadev": "divine",
    "vishnu": "divine",
    "rama": "divine",
    "krishna": "divine",
    "narayana": "divine",
    "noble": "divine",
    "radiant": "divine",
    # Natural descriptors — asura_heavy
    "muscular": "asura_heavy",
    "heavy": "asura_heavy",
    "asura": "asura_heavy",
    "titan": "asura_heavy",
    "giant": "asura_heavy",
    "bulky": "asura_heavy",
    "burly": "asura_heavy",
    "hulking": "asura_heavy",
    "massive": "asura_heavy",
    "brawny": "asura_heavy",
    "rakshasa": "asura_heavy",
    "demon": "asura_heavy",
    "brute": "asura_heavy",
    "ravana": "asura_heavy",
    "bhima": "asura_heavy",
    # Natural descriptors — devi_graceful
    "curvy": "devi_graceful",
    "devi": "devi_graceful",
    "goddess": "devi_graceful",
    "graceful": "devi_graceful",
    "feminine": "devi_graceful",
    "female": "devi_graceful",
    "woman": "devi_graceful",
    "hourglass": "devi_graceful",
    "voluptuous": "devi_graceful",
    "apsara": "devi_graceful",
    "dancer": "devi_graceful",
    "queen": "devi_graceful",
    "princess": "devi_graceful",
    "parvati": "devi_graceful",
    "lakshmi": "devi_graceful",
    "sita": "devi_graceful",
    "durga": "devi_graceful",
    # Natural descriptors — ascetic_lean
    "slim": "ascetic_lean",
    "lean": "ascetic_lean",
    "slender": "ascetic_lean",
    "elder": "ascetic_lean",
    "elderly": "ascetic_lean",
    "old": "ascetic_lean",
    "aged": "ascetic_lean",
    "frail": "ascetic_lean",
    "sage": "ascetic_lean",
    "rishi": "ascetic_lean",
    "muni": "ascetic_lean",
    "ascetic": "ascetic_lean",
    "sanyasi": "ascetic_lean",
    "gaunt": "ascetic_lean",
    "wiry": "ascetic_lean",
    "skinny": "ascetic_lean",
    "yogi": "ascetic_lean",
    # Natural descriptors — royal_stout
    "potbellied": "royal_stout",
    "plump": "royal_stout",
    "portly": "royal_stout",
    "rotund": "royal_stout",
    "heavyset": "royal_stout",
    "heavy_set": "royal_stout",
    "round": "royal_stout",
    "stocky": "royal_stout",
    "chubby": "royal_stout",
    "broad": "royal_stout",
    "royal": "royal_stout",
    "kubera": "royal_stout",
    "king": "royal_stout",
    "merchant": "royal_stout",
    # Natural descriptors — youth_slim
    "youth": "youth_slim",
    "young": "youth_slim",
    "boy": "youth_slim",
    "girl": "youth_slim",
    "child": "youth_slim",
    "kid": "youth_slim",
    "teen": "youth_slim",
    "teenager": "youth_slim",
    "adolescent": "youth_slim",
    "petite": "youth_slim",
    "juvenile": "youth_slim",
    "bala": "youth_slim",
    # Natural descriptors — vanara
    "monkey": "vanara",
    "monkey_warrior": "vanara",
    "hanuman": "vanara",
    "sugriva": "vanara",
    "bali": "vanara",
    "angada": "vanara",
    "agile": "vanara",
    "simian": "vanara",
}

VIEW_ALIASES: Dict[str, str] = {
    "side": "side",
    "profile": "side",
    "side_profile": "side",
    "side_r": "side",
    "side_l": "side",
    "side_right": "side",
    "side_left": "side",
    "lateral": "side",
    "three_quarter": "three_quarter",
    "three_quarters": "three_quarter",
    "three-quarter": "three_quarter",
    "threequarter": "three_quarter",
    "3/4": "three_quarter",
    "3_4": "three_quarter",
    "3-4": "three_quarter",
    "3q": "three_quarter",
    "tq": "three_quarter",
    "tq_r": "three_quarter",
    "tq_l": "three_quarter",
    "quarter": "three_quarter",
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "side_body_anatomy.py",
    "version": "v99.0.0",
    "purpose": (
        "Studio-grade 2.5D warm-crayon anatomical torso engine for Side ('side') and "
        "Three-Quarter ('three_quarter' / '3/4' / '3q' / 'tq') puppet rigs across 8 distinct "
        "body archetypes with organic S-curved neck-to-shoulder slopes, clavicular/sternal cel planes, "
        "continuous hip-to-thigh root overlaps, and breathing/lean/twist articulation."
    ),
    "quick_start": [
        "import side_body_anatomy as sba",
        "sba.list_body_types()  # -> ['athletic_hero', 'divine', 'devi_graceful', 'ascetic_lean', 'asura_heavy', 'royal_stout', 'youth_slim', 'vanara']",
        "res = sba.render_side_torso_preset('heroic', view='3/4', skin='tan', breath=0.4, lean=0.2)",
        "anc = sba.get_torso_anchors(view='side', body_type='vanara')",
    ],
    "primary_entrypoints": [
        "render_side_torso_preset(preset='heroic', view='side', skin='tan', include_neck=True, breath=0.0, lean=0.0, twist=0.0, **kwargs) -> Dict[str, Any]",
        "list_body_types(include_aliases=False) -> List[str] | Dict[str, Any]",
        "normalize_body_type(body_type, strict=False) -> str",
        "normalize_view(view='side', strict=False) -> str",
        "build_torso_svg(view='side'|'three_quarter', gender='male', age='adult', skin='tan', body_type=None, include_neck=False, breath=0.0, lean=0.0, twist=0.0, ...) -> Dict[str, Any]",
        "build_side_torso_svg(...) -> Dict[str, Any]",
        "build_tq_torso_svg(...) -> Dict[str, Any]",
        "get_torso_anchors(view='side'|'three_quarter', ...) -> Dict[str, Tuple[float, float]]",
        "infer_body_type(gender='male', age='adult', build=1.0, muscle=0.0, body_type=None, asura=False) -> str",
        "build_anatomy_showcase_svg(show_anchors=True) -> str",
    ],
    "body_types_canonical": list(BODY_TYPES_ALL),
    "body_type_aliases_supported": (
        "Accepts all 8 canonical builds (athletic_hero, divine, devi_graceful, ascetic_lean, "
        "asura_heavy, royal_stout, youth_slim, vanara), short forms (heroic, devi, sage, asura, youth), "
        "all 7 crayon_human.BODY_TYPES, natural descriptors, multi-word phrases, and difflib typo correction."
    ),
    "anchor_contract": {
        "neck_and_head": ["neck_top_front", "neck_top_back", "neck_front", "neck_back", "clavicle_notch"],
        "shoulders_and_limbs": [
            "near_shoulder", "far_shoulder", "deltoid_near", "deltoid_far",
            "near_hip", "far_hip", "near_thigh_root", "far_thigh_root",
        ],
        "garment_and_waist": [
            "iliac_crest", "pelvis_base", "bot_front", "bot_back",
            "hip_belt_left", "hip_belt_right", "waist_center",
        ],
    },
    "safety_guarantees": (
        "All numeric inputs (build, muscle, posture, stroke_width, facing, breath, lean, twist) "
        "are sanitized against NaN, Inf, None, and non-numeric strings. Unknown body_type or view "
        "names resolve via BODY_TYPE_ALIASES / VIEW_ALIASES + difflib fuzzy matching (or raise "
        "descriptive ValueError with 'Did you mean ...?' when strict=True). 100% warm crayon palette compliant."
    ),
}

_UID_GEN = itertools.count(1)


def _next_uid(prefix: str = "sba") -> str:
    return f"{prefix}_{next(_UID_GEN)}"


def _clamp(v: Any, lo: float, hi: float, default: Optional[float] = None) -> float:
    """NaN/Inf/None-safe numeric clamp."""
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return lo if default is None else default
    if not math.isfinite(fv):
        return lo if default is None else default
    return lo if fv < lo else (hi if fv > hi else fv)


def _clean_key(raw: Any) -> str:
    s = str(raw or "").lower().strip().replace("-", "_").replace(" ", "_")
    while "__" in s:
        s = s.replace("__", "_")
    return s


def _parse_build(build: Any) -> float:
    """Safely convert numeric or named build strings ('avg', 'slim', 'heavy', etc.) to finite float."""
    if isinstance(build, (int, float)):
        return _clamp(build, 0.5, 2.0, 1.0)
    s = _clean_key(build or "1.0")
    named = {
        "slim": 0.86, "slender": 0.84, "lean": 0.82, "ascetic": 0.82, "thin": 0.82, "sage": 0.82,
        "frail": 0.80, "elderly_frail": 0.80, "petite": 0.84, "youth": 0.86,
        "avg": 1.0, "average": 1.0, "normal": 1.0, "standard": 1.0, "athletic": 1.04, "heroic": 1.04,
        "divine": 1.06, "vanara": 1.08,
        "curvy": 0.96, "graceful": 0.94, "devi": 0.94,
        "broad": 1.12, "stout": 1.22, "pot_bellied": 1.24, "plump": 1.20,
        "heavy": 1.26, "heavy_muscular": 1.28, "muscular": 1.22, "asura": 1.28, "titan": 1.30,
    }
    if s in named:
        return named[s]
    return _clamp(s, 0.5, 2.0, 1.0)


def normalize_body_type(
    body_type: Optional[str],
    default: str = "athletic_hero",
    strict: bool = False,
) -> str:
    """Normalize a body type name or alias with forgiving difflib typo hints.

    When `strict=False` (default), fuzzy-matches minor typos and falls back to `default`.
    When `strict=True`, raises ValueError with a helpful 'Did you mean ...?' suggestion.
    """
    if body_type is None or not str(body_type).strip():
        return default
    raw = str(body_type).strip()
    bt = _clean_key(raw)
    if bt in BODY_TYPE_SPECS:
        return bt
    if bt in BODY_TYPE_ALIASES:
        return BODY_TYPE_ALIASES[bt]
    # Token fallback for multi-word descriptors (e.g. "broad_muscular_hero", "curvy_goddess")
    tokens = [tok for tok in bt.split("_") if tok]
    for tok in tokens:
        if tok in BODY_TYPE_ALIASES:
            return BODY_TYPE_ALIASES[tok]
    # Fuzzy difflib matching against canonical keys + aliases
    candidates = list(BODY_TYPE_ALIASES.keys())
    close = difflib.get_close_matches(bt, candidates, n=3, cutoff=0.68)
    if close:
        resolved = BODY_TYPE_ALIASES[close[0]]
        if not strict:
            return resolved
        hint = ", ".join(dict.fromkeys(BODY_TYPE_ALIASES[c] for c in close))
        raise ValueError(
            f"Unknown body_type {raw!r}. Did you mean {hint}? "
            f"Valid canonical body types: {', '.join(BODY_TYPES_ALL)}"
        )
    if strict:
        raise ValueError(
            f"Unknown body_type {raw!r}. "
            f"Valid canonical body types: {', '.join(BODY_TYPES_ALL)}"
        )
    return default


def normalize_view(
    view: Optional[str] = "side",
    default: str = "side",
    strict: bool = False,
) -> str:
    """Normalize view selector to 'side' or 'three_quarter' with difflib typo hints."""
    if view is None or not str(view).strip():
        return default
    raw = str(view).strip()
    v_low = raw.lower()
    if v_low in VIEW_ALIASES:
        return VIEW_ALIASES[v_low]
    vk = _clean_key(raw)
    if vk in VIEW_ALIASES:
        return VIEW_ALIASES[vk]
    close = difflib.get_close_matches(vk, list(VIEW_ALIASES.keys()), n=2, cutoff=0.65)
    if close:
        resolved = VIEW_ALIASES[close[0]]
        if not strict:
            return resolved
        raise ValueError(
            f"Unknown view {raw!r}. Did you mean {resolved!r}? Valid views: 'side', 'three_quarter' ('3/4')."
        )
    if strict:
        raise ValueError(
            f"Unknown view {raw!r}. Valid views: 'side', 'three_quarter' ('3/4')."
        )
    return default


def list_body_types(include_aliases: bool = False) -> Any:
    """Discovery helper listing all canonical body types (and optionally summaries + aliases)."""
    if not include_aliases:
        return list(BODY_TYPES_ALL)
    alias_map: Dict[str, List[str]] = {k: [] for k in BODY_TYPES_ALL}
    for alias, canon in BODY_TYPE_ALIASES.items():
        if canon in alias_map and alias != canon:
            alias_map[canon].append(alias)
    return {
        k: {
            "summary": BODY_TYPE_SPECS[k].get("summary", ""),
            "default_gender": BODY_TYPE_SPECS[k].get("default_gender", "male"),
            "default_age": BODY_TYPE_SPECS[k].get("default_age", "adult"),
            "aliases": sorted(alias_map[k]),
        }
        for k in BODY_TYPES_ALL
    }


def infer_body_type(
    gender: str = "male",
    age: str = "adult",
    build: Any = 1.0,
    muscle: float = 0.0,
    body_type: Optional[str] = None,
    asura: bool = False,
) -> str:
    """Resolve explicit, aliased, or auto-inferred side/3/4 body_type from character traits."""
    if body_type is not None and str(body_type).strip():
        bt = _clean_key(body_type)
        if bt in BODY_TYPE_SPECS:
            return bt
        if bt in BODY_TYPE_ALIASES:
            return BODY_TYPE_ALIASES[bt]
        tokens = [tok for tok in bt.split("_") if tok]
        for tok in tokens:
            if tok in BODY_TYPE_ALIASES:
                return BODY_TYPE_ALIASES[tok]
        close = difflib.get_close_matches(bt, list(BODY_TYPE_ALIASES.keys()), n=1, cutoff=0.72)
        if close:
            return BODY_TYPE_ALIASES[close[0]]

    g = str(gender or "male").lower().strip()
    a = str(age or "adult").lower().strip()
    b = _parse_build(build)
    m = _clamp(muscle if muscle is not None else 0.0, -2.0, 2.0, 0.0)

    if asura:
        return "asura_heavy"
    if a in ("child", "infant", "kid", "youth", "teen", "teenager", "boy", "girl"):
        return "youth_slim"
    if g in ("female", "f", "woman", "girl", "devi", "goddess"):
        return "devi_graceful"
    if a in ("elder", "old", "aged", "sage", "elderly", "rishi") or (b <= 0.89 and m <= -0.10):
        return "ascetic_lean"
    if b >= 1.14 and m >= 0.45:
        return "asura_heavy"
    if b >= 1.14:
        return "royal_stout"
    return "athletic_hero"


def resolve_body_type(body_type: Optional[str] = None, **kwargs: Any) -> str:
    """Ergonomic alias for infer_body_type."""
    return infer_body_type(body_type=body_type, **kwargs)


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    h = hx.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    return (
        f"#{int(_clamp(round(r), 0, 255)):02x}"
        f"{int(_clamp(round(g), 0, 255)):02x}"
        f"{int(_clamp(round(b), 0, 255)):02x}"
    )


def _blend_hex(c1: str, c2: str, t: float) -> str:
    t = _clamp(t, 0.0, 1.0, 0.5)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    )


def _resolve_skin(skin: Any) -> Dict[str, str]:
    if isinstance(skin, dict):
        base = str(skin.get("base", SKINS["tan"]["base"]))
        return {
            "base": base,
            "mid": str(skin.get("mid", base)),
            "light": str(skin.get("light", SKINS["tan"]["light"])),
            "shade": str(skin.get("shade", SKINS["tan"]["shade"])),
            "edge": str(skin.get("edge", skin.get("shade", SKINS["tan"]["edge"]))),
        }
    return SKINS.get(str(skin or "tan").lower().strip(), SKINS["tan"])


def _skin_subsurface(sk: Dict[str, str]) -> str:
    """Warm terracotta subsurface scattering tone derived from skin base."""
    return _blend_hex(sk["shade"], "#d9825b", 0.45)


def _skin_core_shadow(sk: Dict[str, str]) -> str:
    """Deep warm core shadow blending skin shade with warm plum/umber."""
    r, g, b = _hex_to_rgb(sk["base"])
    anchor = SHADOW_PLUM if b > r else _blend_hex(SHADOW_UMBER, SHADOW_PLUM, 0.48)
    return _blend_hex(sk["shade"], anchor, 0.56)


def _compute_params(
    gender: str = "male",
    age: str = "adult",
    build: Any = 1.0,
    muscle: float = 0.0,
    posture: float = 0.0,
    body_type: Optional[str] = None,
    asura: bool = False,
    breath: float = 0.0,
    lean: float = 0.0,
    twist: float = 0.0,
) -> Dict[str, Any]:
    """Normalize anatomical morph & articulation parameters across all 8 body types."""
    bt = infer_body_type(
        gender=gender, age=age, build=build, muscle=muscle, body_type=body_type, asura=asura
    )
    bspec = BODY_TYPE_SPECS[bt]

    g_raw = str(gender or "male").lower().strip()
    g = "female" if (g_raw in ("female", "f", "woman", "girl", "devi", "goddess") or bt == "devi_graceful") else "male"
    a_raw = str(age or "adult").lower().strip()
    if a_raw in ("child", "infant", "kid"):
        a = "child"
    elif a_raw in ("elder", "old", "aged", "sage", "elderly", "rishi"):
        a = "elder"
    else:
        a = "adult"

    b_in = _parse_build(build)
    if body_type and abs(b_in - 1.0) < 1e-3:
        b = _clamp(float(bspec["build_def"]), 0.78, 1.32, 1.0)
    else:
        b = _clamp(b_in, 0.78, 1.32, 1.0)

    m_in = _clamp(muscle if muscle is not None else 0.0, -0.75, 1.0, 0.0)
    if body_type and abs(m_in) < 1e-3:
        m = _clamp(float(bspec["muscle_def"]), -0.75, 1.0, 0.0)
    else:
        m = m_in

    p_in = _clamp(posture if posture is not None else 0.0, -1.0, 1.0, 0.0)
    p = _clamp(p_in if abs(p_in) > 1e-3 else float(bspec["posture_def"]), -1.0, 1.0, 0.0)

    br = _clamp(breath, -1.0, 1.0, 0.0)
    ln_pose = _clamp(lean, -1.0, 1.0, 0.0)
    tw = _clamp(twist, -1.0, 1.0, 0.0)

    slender_t = _clamp((1.0 - b) / 0.18, 0.0, 1.0, 0.0)
    stout_t = _clamp((b - 1.0) / 0.25, 0.0, 1.0, 0.0)
    lean_t = _clamp(-m / 0.60, 0.0, 1.0, 0.0)
    sculpt_t = _clamp(m, 0.0, 1.0, 0.0)

    if a == "child":
        sculpt_t = 0.0
        lean_t = 0.0
        kyphosis = 0.0
        posture_eff = 0.0
    elif a == "elder" or bt == "ascetic_lean":
        sculpt_t *= 0.20
        kyphosis = 0.75 if a == "elder" else 0.30
        posture_eff = _clamp(p - (0.35 if a == "elder" else 0.12), -1.0, 1.0, 0.0)
    else:
        kyphosis = 0.0
        posture_eff = p

    return {
        "body_type": bt,
        "body_spec": bspec,
        "gender": g,
        "is_female": (g == "female"),
        "age": a,
        "is_child": (a == "child"),
        "is_elder": (a == "elder"),
        "is_asura": (bt == "asura_heavy"),
        "is_vanara": (bt == "vanara"),
        "is_divine": (bt == "divine"),
        "build": b,
        "muscle": m,
        "slender_t": slender_t,
        "stout_t": stout_t,
        "lean_t": lean_t,
        "sculpt_t": sculpt_t,
        "kyphosis": kyphosis,
        "posture": posture_eff,
        "breath": br,
        "lean": ln_pose,
        "twist": tw,
    }


def _dorsal_curve_spec(pr: Dict[str, Any]) -> Dict[str, float]:
    """Archetype-scaled S-curve dorsal sculpting parameters across all 8 BODY_TYPE_SPECS."""
    bt = pr["body_type"]
    specs = {
        "athletic_hero": {
            "thorax_out": 9.0, "lumbar_in": 4.0, "glute_out": 9.5,
            "scap_op": 0.42, "spine_op": 0.36, "lumbar_sh": 0.38,
        },
        "divine": {
            "thorax_out": 8.5, "lumbar_in": 4.0, "glute_out": 9.0,
            "scap_op": 0.38, "spine_op": 0.34, "lumbar_sh": 0.36,
        },
        "asura_heavy": {
            "thorax_out": 8.0, "lumbar_in": 5.0, "glute_out": 8.5,
            "scap_op": 0.48, "spine_op": 0.42, "lumbar_sh": 0.42,
        },
        "devi_graceful": {
            "thorax_out": 11.5, "lumbar_in": 2.5, "glute_out": 7.5,
            "scap_op": 0.30, "spine_op": 0.30, "lumbar_sh": 0.34,
        },
        "royal_stout": {
            "thorax_out": 9.5, "lumbar_in": 5.5, "glute_out": 9.0,
            "scap_op": 0.28, "spine_op": 0.30, "lumbar_sh": 0.34,
        },
        "ascetic_lean": {
            "thorax_out": 9.5, "lumbar_in": 4.5, "glute_out": 11.5,
            "scap_op": 0.38, "spine_op": 0.36, "lumbar_sh": 0.34,
        },
        "youth_slim": {
            "thorax_out": 8.5, "lumbar_in": 5.0, "glute_out": 10.5,
            "scap_op": 0.26, "spine_op": 0.28, "lumbar_sh": 0.30,
        },
        "vanara": {
            "thorax_out": 10.5, "lumbar_in": 5.5, "glute_out": 11.0,
            "scap_op": 0.46, "spine_op": 0.40, "lumbar_sh": 0.40,
        },
    }
    return specs.get(bt, specs["athletic_hero"])


def _side_geometry(pr: Dict[str, Any], include_neck: bool = False) -> Dict[str, Any]:
    """Compute C1-continuous anatomical S-curve control points & anchors for Side Profile (right-facing).

    v99.0.0: Sculpted rounded pectoral planes (no pointed cones), organic S-curved trapezius-to-deltoid
    nape slopes, smooth lumbar-to-hip curves, and continuous upper-thigh root overlaps.
    """
    bs = pr["body_spec"]
    dspec = _dorsal_curve_spec(pr)
    f = pr["is_female"]
    child = pr["is_child"]
    sl = pr["slender_t"]
    st = pr["stout_t"]
    sc = pr["sculpt_t"]
    ln = pr["lean_t"]
    ky = pr["kyphosis"]
    po = pr["posture"]
    br = pr["breath"]
    lean = pr["lean"]
    tw = pr["twist"]

    # Breathing & combat-lean articulation offsets (pelvis stays grounded, upper torso breathes/leans)
    lean_nk = 16.0 * lean
    lean_ch = 11.0 * lean
    lean_wa = 4.5 * lean
    br_chest = 6.5 * br
    br_lift = -4.0 * br

    fwd_shift = 11.0 * ky - 4.0 * po + lean_nk
    back_kyph = 14.0 * ky

    ch_off = float(bs["chest_dx"])
    wa_off = float(bs["waist_dx"])
    be_off = float(bs["belly_dx"])
    bk_off = float(bs["back_dx"])
    tr_off = float(bs["trap_hump"])
    nk_off = float(bs["neck_thick"])
    gl_off = float(bs["glute_dx"])

    if child:
        nk_top_y = 968.0 + br_lift * 0.4
        nk_fx, nk_fy = 558.0 + lean_nk * 0.6, 1020.0 + br_lift * 0.4
        nk_bx, nk_by = 498.0 + lean_nk * 0.5, 1018.0 + br_lift * 0.4
        nk_top_fx, nk_top_bx = 554.0 + lean_nk * 0.7, 502.0 + lean_nk * 0.6

        chest_x = 594.0 + 12.0 * st - 8.0 * sl + br_chest * 0.6 + lean_ch * 0.6
        chest_y = 1106.0 + br_lift * 0.5
        belly_x = 616.0 + 14.0 * st - 8.0 * sl + br_chest * 0.35 + lean_wa * 0.6
        belly_y = 1226.0
        pelvis_fx, pelvis_fy = 598.0 + 8.0 * st, 1304.0
        bot_fx, bot_bx, bot_y = 588.0, 482.0, 1354.0

        glute_x = 462.0 - 8.0 * st + 6.0 * sl
        glute_y = 1290.0
        lumbar_x = 492.0 - 6.0 * st + 4.0 * sl + lean_wa * 0.4
        lumbar_y = 1208.0
        thorax_bx = 468.0 - 6.0 * st + 6.0 * sl + lean_ch * 0.5
        thorax_by = 1108.0 + br_lift * 0.5

        if include_neck:
            front_start = (
                f"M{nk_top_fx:.1f} {nk_top_y + 8:.1f} "
                f"C{nk_top_fx - 2:.1f} 996 {nk_fx - 2:.1f} 1010 {nk_fx + 8:.1f} {nk_fy + 6:.1f} "
                f"C{nk_fx + 22:.1f} 1044 {chest_x + 2:.1f} 1072 {chest_x:.1f} {chest_y:.1f} "
            )
            back_end = (
                f"C{thorax_bx - 2:.1f} 1066 {nk_bx - 16:.1f} 1040 {nk_bx - 2:.1f} {nk_by + 2:.1f} "
                f"C{nk_bx + 4:.1f} 1002 {nk_top_bx + 1:.1f} 986 {nk_top_bx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_fx:.1f} {nk_fy:.1f} "
                f"C{nk_fx + 20:.1f} 1042 {chest_x + 2:.1f} 1072 {chest_x:.1f} {chest_y:.1f} "
            )
            back_end = f"C{thorax_bx - 2:.1f} 1066 {nk_bx - 16:.1f} 1040 {nk_bx:.1f} {nk_by:.1f}"

        front_d = (
            front_start
            + f"C{chest_x - 2:.1f} 1144 {belly_x + 4:.1f} 1184 {belly_x:.1f} {belly_y:.1f} "
            + f"C{belly_x - 2:.1f} 1264 {pelvis_fx + 3:.1f} 1286 {pelvis_fx:.1f} {pelvis_fy:.1f} "
            + f"C{pelvis_fx - 3:.1f} 1328 {bot_fx + 4:.1f} 1342 {bot_fx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_bx:.1f} {bot_y:.1f} "
            f"C{bot_bx - 14:.1f} 1338 {glute_x - 2:.1f} 1318 {glute_x:.1f} {glute_y:.1f} "
            f"C{glute_x + 1:.1f} 1254 {lumbar_x - 2:.1f} 1236 {lumbar_x:.1f} {lumbar_y:.1f} "
            f"C{lumbar_x + 2:.1f} 1170 {thorax_bx - 2:.1f} 1146 {thorax_bx:.1f} {thorax_by:.1f} "
            + back_end
        )
        pelvis_mid_x = (bot_bx + bot_fx) * 0.5
        hip_span = max(20.0, (bot_fx - bot_bx) * 0.24)
        anchors = {
            "neck_top_front": (nk_top_fx, nk_top_y + 8.0),
            "neck_top_back": (nk_top_bx, nk_top_y),
            "neck_front": (nk_fx, nk_fy),
            "neck_back": (nk_bx, nk_by),
            "clavicle_notch": (nk_fx + 6.0, nk_fy + 16.0),
            "near_shoulder": (526.0 + lean_ch * 0.5, 1058.0 + br_lift * 0.5),
            "far_shoulder": (552.0 + lean_ch * 0.6, 1052.0 + br_lift * 0.5),
            "deltoid_near": (522.0 + lean_ch * 0.5, 1062.0 + br_lift * 0.5),
            "deltoid_far": (556.0 + lean_ch * 0.6, 1054.0 + br_lift * 0.5),
            "chest_apex": (chest_x, chest_y),
            "thorax_back": (thorax_bx, thorax_by),
            "waist_front": (belly_x, 1212.0),
            "waist_back": (lumbar_x, lumbar_y),
            "waist_center": ((lumbar_x + belly_x) * 0.5, 1210.0),
            "iliac_crest": (pelvis_mid_x + 2.0, 1274.0),
            "glute_apex": (glute_x, glute_y),
            "near_hip": (pelvis_mid_x - hip_span * 0.42, 1308.0),
            "far_hip": (pelvis_mid_x + hip_span * 0.56, 1304.0),
            "near_thigh_root": (pelvis_mid_x - hip_span * 0.44, bot_y + 10.0),
            "far_thigh_root": (pelvis_mid_x + hip_span * 0.54, bot_y + 8.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_fx, bot_y),
            "bot_back": (bot_bx, bot_y),
            "hip_belt_left": (bot_bx, 1310.0),
            "hip_belt_right": (bot_fx, 1310.0),
        }
        contour_pts = {
            "upper_chest": (chest_x - 8.0, 1068.0),
            "chest": (chest_x, chest_y),
            "waist": (belly_x, 1212.0),
            "belly": (belly_x, belly_y),
        }
    elif f:
        # devi_graceful / Female classical side profile:
        # Organic slender neck -> S-curved nape-to-trapezius sweep -> naturally sculpted bust ->
        # balanced (non-pinched) lumbar-to-hip S-curve -> continuous upper-thigh root overlap
        nk_top_y = 878.0 + br_lift * 0.45
        nk_fx = 560.0 + fwd_shift * 0.85 + nk_off * 0.22
        nk_fy = 952.0 + br_lift * 0.45
        nk_bx = 496.0 + fwd_shift * 0.50 - nk_off * 0.22
        nk_by = 948.0 + br_lift * 0.45
        nk_top_fx = nk_fx - 3.0 + 5.0 * ky
        nk_top_bx = nk_bx + 3.0 + 5.0 * ky

        bust_x = 626.0 + ch_off * 0.45 + 18.0 * st - 9.0 * sl + fwd_shift * 0.72 + br_chest + 4.0 * abs(tw)
        bust_y = 1072.0 + 4.0 * ky + br_lift * 0.6
        underbust_x = 588.0 + 16.0 * st - 9.0 * sl + fwd_shift * 0.40 + br_chest * 0.35
        underbust_y = 1118.0 + br_lift * 0.3
        waist_fx = 578.0 + wa_off * 0.30 + 22.0 * st - 8.0 * sl + lean_wa
        waist_fy = 1184.0
        belly_x = 602.0 + be_off * 0.30 + 20.0 * st - 7.0 * sl + lean_wa * 0.45
        belly_y = 1266.0
        pelvis_fx = 598.0 + 15.0 * st - 7.0 * sl
        pelvis_fy = 1324.0
        bot_fx = 588.0 + 13.0 * st - 6.0 * sl
        bot_bx = 462.0 - 15.0 * st + 9.0 * sl
        bot_y = 1362.0

        glute_x = _clamp(436.0 + gl_off * 0.38 - 16.0 * st + 9.0 * sl - dspec["glute_out"], 394.0, 500.0)
        glute_y = 1286.0
        # Softer, fuller lumbar sweep (no over-pinched hourglass waist)
        lumbar_x = _clamp(482.0 - 14.0 * st + 9.0 * sl + dspec["lumbar_in"] + lean_wa * 0.5, 444.0, 524.0)
        lumbar_y = 1184.0
        thorax_bx = _clamp(462.0 + bk_off * 0.32 - 12.0 * st + 7.0 * sl - back_kyph - dspec["thorax_out"] + lean_ch * 0.55, 396.0, 505.0)
        thorax_by = 1052.0 + br_lift * 0.5

        if include_neck:
            front_start = (
                f"M{nk_top_fx:.1f} {nk_top_y + 10:.1f} "
                f"C{nk_top_fx - 2:.1f} {nk_top_y + 38:.1f} {nk_fx - 2:.1f} {nk_fy - 14:.1f} {nk_fx + 9:.1f} {nk_fy + 10:.1f} "
                f"C{nk_fx + 24:.1f} {nk_fy + 32:.1f} {bust_x + 2:.1f} {bust_y - 42:.1f} {bust_x:.1f} {bust_y:.1f} "
            )
            back_end = (
                f"C{thorax_bx - 2:.1f} {thorax_by - 40:.1f} {nk_bx - 22:.1f} {nk_by + 30:.1f} {nk_bx - 4:.1f} {nk_by + 2:.1f} "
                f"C{nk_bx + 4:.1f} {nk_by - 24:.1f} {nk_top_bx + 2:.1f} {nk_top_y + 24:.1f} {nk_top_bx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_fx:.1f} {nk_fy:.1f} "
                f"C{nk_fx + 22:.1f} {nk_fy + 30:.1f} {bust_x + 2:.1f} {bust_y - 42:.1f} {bust_x:.1f} {bust_y:.1f} "
            )
            back_end = f"C{thorax_bx - 2:.1f} {thorax_by - 40:.1f} {nk_bx - 22:.1f} {nk_by + 30:.1f} {nk_bx:.1f} {nk_by:.1f}"

        front_d = (
            front_start
            + f"C{bust_x - 2:.1f} {bust_y + 26:.1f} {underbust_x + 14:.1f} {underbust_y - 10:.1f} {underbust_x:.1f} {underbust_y:.1f} "
            + f"C{underbust_x - 7:.1f} 1140 {waist_fx - 2:.1f} 1160 {waist_fx:.1f} {waist_fy:.1f} "
            + f"C{waist_fx + 3:.1f} 1216 {belly_x + 4:.1f} 1242 {belly_x:.1f} {belly_y:.1f} "
            + f"C{belly_x:.1f} 1296 {pelvis_fx + 3:.1f} 1312 {pelvis_fx:.1f} {pelvis_fy:.1f} "
            + f"C{pelvis_fx - 3:.1f} 1342 {bot_fx + 4:.1f} 1354 {bot_fx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_bx:.1f} {bot_y:.1f} "
            f"C{bot_bx - 16:.1f} {bot_y - 18:.1f} {glute_x - 3:.1f} {glute_y + 36:.1f} {glute_x:.1f} {glute_y:.1f} "
            f"C{glute_x + 2:.1f} {glute_y - 46:.1f} {lumbar_x - 3:.1f} {lumbar_y + 44:.1f} {lumbar_x:.1f} {lumbar_y:.1f} "
            f"C{lumbar_x + 3:.1f} {lumbar_y - 48:.1f} {thorax_bx - 2:.1f} {thorax_by + 54:.1f} {thorax_bx:.1f} {thorax_by:.1f} "
            + back_end
        )
        pelvis_mid_x = (bot_bx + bot_fx) * 0.5
        hip_span = max(24.0, (bot_fx - bot_bx) * 0.24)
        sh_mid_x = (thorax_bx + bust_x) * 0.46
        anchors = {
            "neck_top_front": (nk_top_fx, nk_top_y + 10.0),
            "neck_top_back": (nk_top_bx, nk_top_y),
            "neck_front": (nk_fx, nk_fy),
            "neck_back": (nk_bx, nk_by),
            "clavicle_notch": (nk_fx + 4.0, nk_fy + 22.0),
            "near_shoulder": (sh_mid_x + 18.0 + lean_ch * 0.45 - 4.0 * tw, 998.0 + br_lift * 0.6),
            "far_shoulder": (sh_mid_x + 50.0 + lean_ch * 0.60 + 6.0 * tw, 992.0 + br_lift * 0.6),
            "deltoid_near": (sh_mid_x + 12.0 + lean_ch * 0.45 - 4.0 * tw, 1004.0 + br_lift * 0.6),
            "deltoid_far": (sh_mid_x + 56.0 + lean_ch * 0.60 + 6.0 * tw, 996.0 + br_lift * 0.6),
            "chest_apex": (bust_x, bust_y),
            "thorax_back": (thorax_bx, thorax_by),
            "waist_front": (waist_fx, waist_fy),
            "waist_back": (lumbar_x, lumbar_y),
            "waist_center": ((lumbar_x + waist_fx) * 0.5, waist_fy),
            "iliac_crest": (pelvis_mid_x + 4.0, 1258.0),
            "glute_apex": (glute_x, glute_y),
            "near_hip": (pelvis_mid_x - hip_span * 0.45, 1308.0),
            "far_hip": (pelvis_mid_x + hip_span * 0.55, 1304.0),
            "near_thigh_root": (pelvis_mid_x - hip_span * 0.48, bot_y + 10.0),
            "far_thigh_root": (pelvis_mid_x + hip_span * 0.54, bot_y + 8.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_fx, bot_y),
            "bot_back": (bot_bx, bot_y),
            "hip_belt_left": (bot_bx, 1308.0),
            "hip_belt_right": (bot_fx, 1308.0),
        }
        contour_pts = {
            "upper_chest": (nk_fx + 26.0, 1004.0),
            "chest": (bust_x, bust_y),
            "waist": (waist_fx, waist_fy),
            "belly": (belly_x, belly_y),
        }
    else:
        # Male / Archetype side profiles: athletic_hero, divine, asura_heavy, ascetic_lean, royal_stout, youth_slim, vanara
        # v99.0.0: Broad, flat-convex masculine pectoral plane (eliminating pointed cone/beak!),
        # S-curved nape-to-trapezius slope, smooth ribcage-to-lumbar-to-hip sweep & continuous thigh root
        nk_top_y = 876.0 + 10.0 * ky + br_lift * 0.45
        nk_fx = 566.0 + fwd_shift * 0.85 + nk_off * 0.44
        nk_fy = 952.0 + 5.0 * ky + br_lift * 0.45
        nk_bx = 490.0 + fwd_shift * 0.50 - nk_off * 0.48
        nk_by = 948.0 + 5.0 * ky - tr_off * 0.30 + br_lift * 0.45
        nk_top_fx = nk_fx - 3.0 + 10.0 * ky
        nk_top_bx = nk_bx + 4.0 + 10.0 * ky

        # Sculpted broad chest plateau (upper_pec close to pec_x so profile reads masculine & strong, not pointy!)
        pec_x = 616.0 + ch_off * 0.72 + 12.0 * st - 10.0 * sl + 8.0 * sc - 4.0 * ln + lean_ch * 0.85 + br_chest + 4.0 * abs(tw)
        pec_y = 1064.0 + 7.0 * ky + br_lift * 0.55
        upper_pec_x = pec_x - (5.0 if sc > 0.25 else 7.0)
        upper_pec_y = 1018.0 + 7.0 * ky - tr_off * 0.18 + br_lift * 0.65
        # Smooth lower-pec tuck into ribcage (no harsh shelf notch)
        subpec_x = pec_x - (13.0 + 4.0 * sc - 5.0 * st)
        subpec_y = 1106.0 + 5.0 * ky + br_lift * 0.30

        waist_fx = 592.0 + wa_off * 0.80 + 16.0 * st - 10.0 * sl - 4.0 * ln + 5.0 * ky + lean_wa
        waist_fy = 1190.0
        belly_x = 596.0 + be_off * 0.86 + 18.0 * st - 9.0 * sl - 4.0 * ln + 8.0 * ky + lean_wa * 0.45 + br_chest * 0.25
        belly_y = 1258.0
        pelvis_fx = 592.0 + be_off * 0.45 + 14.0 * st - 7.0 * sl + 3.0 * ky
        pelvis_fy = 1324.0
        bot_fx = 586.0 + be_off * 0.34 + 11.0 * st - 7.0 * sl
        bot_bx = 472.0 + gl_off * 0.52 - 10.0 * st + 7.0 * sl
        bot_y = 1362.0

        glute_x = _clamp(
            458.0 + gl_off * 0.78 - 10.0 * st + 9.0 * sl - 4.0 * sc + 3.0 * ln + 3.0 * ky - dspec["glute_out"],
            390.0, 505.0,
        )
        glute_y = 1286.0
        lumbar_x = _clamp(
            482.0 + bk_off * 0.42 - 11.0 * st + 7.0 * sl + 2.0 * sc - 2.0 * ky + dspec["lumbar_in"] + lean_wa * 0.45,
            440.0, 528.0,
        )
        lumbar_y = 1188.0
        thorax_bx = _clamp(
            456.0 + bk_off * 0.78 - 10.0 * st + 6.0 * sl - 6.0 * sc + 3.0 * ln - back_kyph - dspec["thorax_out"] + lean_ch * 0.55,
            388.0, 505.0,
        )
        thorax_by = 1046.0 + 5.0 * ky - tr_off * 0.30 + br_lift * 0.50

        # Organic S-curved nape-to-trapezius control points (zero pinch!)
        trap_ctrl_x = nk_bx - 22.0 - tr_off * 0.46
        trap_ctrl_y = nk_by + 24.0 - tr_off * 0.14

        if include_neck:
            nk_sweep_x = nk_fx + (6.0 if sl > 0.35 else 10.0)
            front_start = (
                f"M{nk_top_fx:.1f} {nk_top_y + 10:.1f} "
                f"C{nk_top_fx - 2:.1f} {nk_top_y + 42:.1f} {nk_fx - 2:.1f} {nk_fy - 12:.1f} {nk_sweep_x:.1f} {nk_fy + 10:.1f} "
                f"C{nk_sweep_x + 12:.1f} {nk_fy + 28:.1f} {upper_pec_x - 3:.1f} {upper_pec_y - 24:.1f} {upper_pec_x:.1f} {upper_pec_y:.1f} "
            )
            back_end = (
                f"C{thorax_bx - 2 - tr_off * 0.20:.1f} {thorax_by - 42:.1f} "
                f"{trap_ctrl_x:.1f} {trap_ctrl_y:.1f} {nk_bx - 4:.1f} {nk_by + 2:.1f} "
                f"C{nk_bx + 6:.1f} {nk_by - 24:.1f} {nk_top_bx + 3:.1f} {nk_top_y + 24:.1f} {nk_top_bx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_fx:.1f} {nk_fy:.1f} "
                f"C{nk_fx + 20:.1f} {nk_fy + 24:.1f} {upper_pec_x - 4:.1f} {upper_pec_y - 22:.1f} {upper_pec_x:.1f} {upper_pec_y:.1f} "
            )
            back_end = (
                f"C{thorax_bx - 2 - tr_off * 0.20:.1f} {thorax_by - 42:.1f} "
                f"{trap_ctrl_x:.1f} {trap_ctrl_y:.1f} {nk_bx:.1f} {nk_by:.1f}"
            )

        # Broad masculine chest plateau -> smooth ribcage-to-waist-to-hip sweep -> continuous thigh root
        front_d = (
            front_start
            + f"C{upper_pec_x + 6:.1f} {upper_pec_y + 18:.1f} {pec_x + 3:.1f} {pec_y - 20:.1f} {pec_x:.1f} {pec_y:.1f} "
            + f"C{pec_x - 2:.1f} {pec_y + 20:.1f} {subpec_x + 9:.1f} {subpec_y - 12:.1f} {subpec_x:.1f} {subpec_y:.1f} "
            + f"C{subpec_x - 5:.1f} 1138 {waist_fx - 2:.1f} 1164 {waist_fx:.1f} {waist_fy:.1f} "
            + f"C{waist_fx + 2:.1f} 1218 {belly_x + 4:.1f} 1236 {belly_x:.1f} {belly_y:.1f} "
            + f"C{belly_x - 2:.1f} 1288 {pelvis_fx + 3:.1f} 1310 {pelvis_fx:.1f} {pelvis_fy:.1f} "
            + f"C{pelvis_fx - 3:.1f} 1344 {bot_fx + 4:.1f} 1354 {bot_fx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_bx:.1f} {bot_y:.1f} "
            f"C{bot_bx - 16:.1f} {bot_y - 18:.1f} {glute_x - 3:.1f} {glute_y + 36:.1f} {glute_x:.1f} {glute_y:.1f} "
            f"C{glute_x + 2:.1f} {glute_y - 46:.1f} {lumbar_x - 3:.1f} {lumbar_y + 44:.1f} {lumbar_x:.1f} {lumbar_y:.1f} "
            f"C{lumbar_x + 3:.1f} {lumbar_y - 48:.1f} {thorax_bx - 2:.1f} {thorax_by + 54:.1f} {thorax_bx:.1f} {thorax_by:.1f} "
            + back_end
        )
        pelvis_mid_x = (bot_bx + bot_fx) * 0.5
        hip_span = max(24.0, (bot_fx - bot_bx) * 0.26)
        anchors = {
            "neck_top_front": (nk_top_fx, nk_top_y + 10.0),
            "neck_top_back": (nk_top_bx, nk_top_y),
            "neck_front": (nk_fx, nk_fy),
            "neck_back": (nk_bx, nk_by),
            "clavicle_notch": (nk_fx + 5.0, nk_fy + 22.0),
            "near_shoulder": (520.0 + lean_ch * 0.45 + bk_off * 0.22 - 5.0 * tw, 998.0 + 9.0 * ky - tr_off * 0.22 + br_lift * 0.6),
            "far_shoulder": (558.0 + lean_ch * 0.65 + ch_off * 0.30 + 7.0 * tw, 992.0 + 9.0 * ky - tr_off * 0.16 + br_lift * 0.6),
            "deltoid_near": (514.0 + lean_ch * 0.45 + bk_off * 0.22 - 5.0 * tw, 1004.0 + 9.0 * ky - tr_off * 0.20 + br_lift * 0.6),
            "deltoid_far": (564.0 + lean_ch * 0.65 + ch_off * 0.30 + 7.0 * tw, 996.0 + 9.0 * ky - tr_off * 0.14 + br_lift * 0.6),
            "chest_apex": (pec_x, pec_y),
            "subpec": (subpec_x, subpec_y),
            "thorax_back": (thorax_bx, thorax_by),
            "waist_front": (waist_fx, waist_fy),
            "waist_back": (lumbar_x, lumbar_y),
            "waist_center": ((lumbar_x + waist_fx) * 0.5, (lumbar_y + waist_fy) * 0.5),
            "iliac_crest": (pelvis_mid_x + 4.0 + wa_off * 0.10, 1260.0),
            "glute_apex": (glute_x, glute_y),
            "near_hip": (pelvis_mid_x - hip_span * 0.46, 1308.0),
            "far_hip": (pelvis_mid_x + hip_span * 0.56, 1304.0),
            "near_thigh_root": (pelvis_mid_x - hip_span * 0.48, bot_y + 11.0),
            "far_thigh_root": (pelvis_mid_x + hip_span * 0.54, bot_y + 9.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_fx, bot_y),
            "bot_back": (bot_bx, bot_y),
            "hip_belt_left": (bot_bx, 1308.0),
            "hip_belt_right": (bot_fx, 1308.0),
        }
        contour_pts = {
            "upper_chest": (upper_pec_x, upper_pec_y),
            "chest": (pec_x, pec_y),
            "waist": (waist_fx, waist_fy),
            "belly": (belly_x, belly_y),
        }

    bot_fx, bot_y = anchors["bot_front"]
    bot_bx, _ = anchors["bot_back"]
    # Continuous rounded pelvic-to-upper-thigh root overlap curve (eliminates rigid cut-off seam!)
    pelvis_join = (
        f" C{bot_fx - 8:.1f} {bot_y + 20:.1f} {bot_bx + 8:.1f} {bot_y + 20:.1f} {bot_bx:.1f} {bot_y:.1f} "
    )
    torso_fill_d = front_d + pelvis_join + back_d[back_d.find("C"):] + " Z"
    torso_outline_d = front_d + " " + back_d
    return {
        "front_d": front_d,
        "back_d": back_d,
        "torso_fill_d": torso_fill_d,
        "torso_outline_d": torso_outline_d,
        "anchors": anchors,
        "contour_pts": contour_pts,
    }


def _tq_geometry(pr: Dict[str, Any], include_neck: bool = False) -> Dict[str, Any]:
    """Compute true foreshortened 3/4 torso silhouette with organic S-curved trapezius-to-deltoid
    shoulders, non-boxy V-tapered ribcage, smooth lumbar-to-hip curves & continuous thigh root overlap."""
    bt = pr["body_type"]
    bs = pr["body_spec"]
    f = pr["is_female"]
    child = pr["is_child"]
    sl = pr["slender_t"]
    st = pr["stout_t"]
    sc = pr["sculpt_t"]
    ln = pr["lean_t"]
    ky = pr["kyphosis"]
    po = pr["posture"]
    br = pr["breath"]
    lean = pr["lean"]
    tw = pr["twist"]

    lean_x = 12.0 * lean
    br_exp = 5.0 * br
    br_lift = -4.0 * br
    tw_shift = 12.0 * tw

    fwd = 9.0 * ky - 3.0 * po + lean_x * 0.8
    ch_off = float(bs["chest_dx"]) * 0.56
    wa_off = float(bs["waist_dx"]) * 0.58
    be_off = float(bs["belly_dx"]) * 0.54
    tr_off = float(bs["trap_hump"])
    nk_off = float(bs["neck_thick"])
    sh_sp = float(bs.get("shoulder_spread", 12.0))

    if child:
        nk_top_y = 968.0 + br_lift * 0.4
        nk_rx, nk_ry = 568.0 + lean_x * 0.5, 1018.0 + br_lift * 0.4
        nk_lx, nk_ly = 504.0 + lean_x * 0.4, 1018.0 + br_lift * 0.4
        nk_top_rx, nk_top_lx = 566.0 + lean_x * 0.6, 506.0 + lean_x * 0.5

        far_sh_x, far_sh_y = 620.0 + 8.0 * st - 6.0 * sl + lean_x * 0.5 + tw_shift * 0.4, 1058.0 + br_lift * 0.5
        near_sh_x, near_sh_y = 458.0 - 8.0 * st + 6.0 * sl + lean_x * 0.4 + tw_shift * 0.3, 1062.0 + br_lift * 0.5
        chest_rx = 618.0 + 10.0 * st - 8.0 * sl + br_exp * 0.6 + lean_x * 0.4
        belly_rx = 626.0 + 14.0 * st - 8.0 * sl + br_exp * 0.3
        hip_rx = 616.0 + 10.0 * st - 8.0 * sl
        bot_rx, bot_lx, bot_y = 602.0, 474.0, 1354.0

        hip_lx = 462.0 - 10.0 * st + 8.0 * sl
        waist_lx = 476.0 - 8.0 * st + 6.0 * sl
        lat_lx = 468.0 - 8.0 * st + 6.0 * sl

        if include_neck:
            front_start = (
                f"M{nk_top_rx:.1f} {nk_top_y + 6:.1f} "
                f"C{nk_top_rx:.1f} 996 {nk_rx + 2:.1f} 1010 {nk_rx + 14:.1f} {nk_ry + 12:.1f} "
                f"C{nk_rx + 30:.1f} 1030 {far_sh_x - 8:.1f} {far_sh_y - 16:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = (
                f"C{near_sh_x + 8:.1f} {near_sh_y - 16:.1f} {nk_lx - 22:.1f} 1030 {nk_lx - 10:.1f} {nk_ly + 10:.1f} "
                f"C{nk_lx:.1f} 1004 {nk_top_lx:.1f} 988 {nk_top_lx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_rx:.1f} {nk_ry:.1f} "
                f"C{nk_rx + 26:.1f} 1028 {far_sh_x - 8:.1f} {far_sh_y - 16:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = f"C{near_sh_x + 8:.1f} {near_sh_y - 16:.1f} {nk_lx - 22:.1f} 1030 {nk_lx:.1f} {nk_ly:.1f}"

        front_d = (
            front_start
            + f"C{far_sh_x + 8:.1f} 1084 {chest_rx + 2:.1f} 1112 {chest_rx:.1f} 1138 "
            + f"C{chest_rx - 2:.1f} 1172 {belly_rx + 4:.1f} 1206 {belly_rx:.1f} 1244 "
            + f"C{belly_rx - 2:.1f} 1280 {hip_rx + 2:.1f} 1304 {hip_rx:.1f} 1324 "
            + f"C{hip_rx - 3:.1f} 1340 {bot_rx + 3:.1f} 1348 {bot_rx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_lx:.1f} {bot_y:.1f} "
            f"C{bot_lx - 10:.1f} 1338 {hip_lx:.1f} 1316 {hip_lx:.1f} 1288 "
            f"C{hip_lx + 2:.1f} 1248 {waist_lx - 2:.1f} 1222 {waist_lx:.1f} 1194 "
            f"C{waist_lx + 2:.1f} 1156 {lat_lx - 2:.1f} 1122 {lat_lx:.1f} 1090 "
            f"C{lat_lx - 4:.1f} 1076 {near_sh_x - 4:.1f} {near_sh_y + 14:.1f} {near_sh_x:.1f} {near_sh_y:.1f} "
            + back_end
        )
        sternum_x = 562.0 + tw_shift * 0.55
        pelvis_mid_x = (bot_lx + bot_rx) * 0.5
        anchors = {
            "neck_top_front": (nk_top_rx, nk_top_y + 6.0),
            "neck_top_back": (nk_top_lx, nk_top_y),
            "neck_front": (nk_rx, nk_ry),
            "neck_back": (nk_lx, nk_ly),
            "clavicle_notch": (sternum_x, 1034.0 + br_lift * 0.4),
            "near_shoulder": (near_sh_x + (nk_lx - near_sh_x) * 0.38, near_sh_y + 10.0),
            "far_shoulder": (far_sh_x - (far_sh_x - nk_rx) * 0.34, far_sh_y + 6.0),
            "deltoid_near": (near_sh_x + 8.0, near_sh_y + 14.0),
            "deltoid_far": (far_sh_x - 8.0, far_sh_y + 10.0),
            "sternum_top": (sternum_x, 1034.0 + br_lift * 0.4),
            "sternum_mid": (sternum_x + 4.0, 1106.0),
            "waist_center": (sternum_x + 4.0, 1218.0),
            "iliac_crest": (hip_lx + (hip_rx - hip_lx) * 0.26, 1276.0),
            "near_hip": (bot_lx + (bot_rx - bot_lx) * 0.30, 1308.0),
            "far_hip": (bot_lx + (bot_rx - bot_lx) * 0.72, 1304.0),
            "near_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.28, bot_y + 10.0),
            "far_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.72, bot_y + 8.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_rx, bot_y),
            "bot_back": (bot_lx, bot_y),
            "hip_belt_left": (bot_lx, 1310.0),
            "hip_belt_right": (bot_rx, 1310.0),
        }
        contour_pts = {
            "far_sh": (far_sh_x, far_sh_y),
            "far_chest": (chest_rx, 1138.0),
            "far_waist": (belly_rx, 1244.0),
            "far_hip": (hip_rx, 1324.0),
            "near_sh": (near_sh_x, near_sh_y),
            "near_rib": (lat_lx, 1090.0),
            "near_waist": (waist_lx, 1194.0),
            "near_hip": (hip_lx, 1288.0),
        }
    elif f:
        # devi_graceful 3/4: organic S-curved slender neck -> graceful concave trapezius slope ->
        # rounded deltoid shoulder cap -> sculpted bust -> balanced ribcage-to-waist taper ->
        # sweeping hourglass hip curve -> continuous upper-thigh root overlap
        nk_top_y = 878.0 + br_lift * 0.45
        nk_rx = 572.0 + fwd * 0.85
        nk_ry = 948.0 + br_lift * 0.45
        nk_lx = 504.0 + fwd * 0.45
        nk_ly = 948.0 + br_lift * 0.45
        nk_top_rx = nk_rx - 3.0 + 4.0 * ky
        nk_top_lx = nk_lx + 3.0 + 4.0 * ky

        # Smooth, natural deltoid caps broader than the ribcage (no bottle-neck!)
        far_sh_x = 632.0 + 14.0 * st - 9.0 * sl + fwd * 0.7 + tw_shift * 0.45
        far_sh_y = 1002.0 + 4.0 * ky + br_lift * 0.65
        far_bust_x = 640.0 + 20.0 * st - 10.0 * sl + 3.0 * sc + fwd * 0.6 + br_exp + tw_shift * 0.35
        far_bust_y = 1078.0 + 4.0 * ky + br_lift * 0.45
        far_waist_x = 602.0 + 22.0 * st - 10.0 * sl + lean_x * 0.3
        far_waist_y = 1184.0
        far_hip_x = 634.0 + 20.0 * st - 9.0 * sl
        far_hip_y = 1290.0
        bot_rx = 618.0 + 16.0 * st - 8.0 * sl
        bot_lx = 452.0 - 18.0 * st + 11.0 * sl
        bot_y = 1362.0

        near_hip_x = 434.0 - 20.0 * st + 12.0 * sl - 3.0 * sc
        near_hip_y = 1286.0
        near_waist_x = 480.0 - 16.0 * st + 10.0 * sl + 3.0 * sc + lean_x * 0.25
        near_waist_y = 1184.0
        near_rib_x = 458.0 - 13.0 * st + 9.0 * sl - 4.0 * ky + lean_x * 0.45
        near_rib_y = 1078.0 + br_lift * 0.4
        near_sh_x = 446.0 - 14.0 * st + 9.0 * sl + lean_x * 0.5 + tw_shift * 0.30
        near_sh_y = 1006.0 + 4.0 * ky + br_lift * 0.65

        # S-curved trapezius midpoints for organic concave-to-convex shoulder sweep
        trap_mid_rx = nk_rx + (far_sh_x - nk_rx) * 0.52
        trap_mid_ry = nk_ry + (far_sh_y - nk_ry) * 0.56
        trap_mid_lx = nk_lx - (nk_lx - near_sh_x) * 0.52
        trap_mid_ly = nk_ly + (near_sh_y - nk_ly) * 0.56

        if include_neck:
            front_start = (
                f"M{nk_top_rx:.1f} {nk_top_y + 8:.1f} "
                f"C{nk_top_rx - 1:.1f} {nk_top_y + 38:.1f} {nk_rx + 1:.1f} {nk_ry - 10:.1f} {nk_rx + 12:.1f} {nk_ry + 14:.1f} "
                f"C{trap_mid_rx:.1f} {trap_mid_ry:.1f} {far_sh_x - 10:.1f} {far_sh_y - 16:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = (
                f"C{near_sh_x + 10:.1f} {near_sh_y - 16:.1f} {trap_mid_lx:.1f} {trap_mid_ly:.1f} {nk_lx - 12:.1f} {nk_ly + 14:.1f} "
                f"C{nk_lx - 1:.1f} {nk_ly - 12:.1f} {nk_top_lx + 1:.1f} {nk_top_y + 24:.1f} {nk_top_lx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_rx:.1f} {nk_ry:.1f} "
                f"C{trap_mid_rx:.1f} {trap_mid_ry:.1f} {far_sh_x - 10:.1f} {far_sh_y - 16:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = (
                f"C{near_sh_x + 10:.1f} {near_sh_y - 16:.1f} {trap_mid_lx:.1f} {trap_mid_ly:.1f} {nk_lx:.1f} {nk_ly:.1f}"
            )

        front_d = (
            front_start
            + f"C{far_sh_x + 10:.1f} {far_sh_y + 24:.1f} {far_bust_x + 4:.1f} {far_bust_y - 26:.1f} {far_bust_x:.1f} {far_bust_y:.1f} "
            + f"C{far_bust_x - 4:.1f} 1112 {far_waist_x + 10:.1f} 1140 {far_waist_x:.1f} {far_waist_y:.1f} "
            + f"C{far_waist_x - 2:.1f} 1222 {far_hip_x + 4:.1f} 1252 {far_hip_x:.1f} {far_hip_y:.1f} "
            + f"C{far_hip_x - 2:.1f} 1328 {bot_rx + 4:.1f} 1348 {bot_rx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_lx:.1f} {bot_y:.1f} "
            f"C{bot_lx - 12:.1f} 1340 {near_hip_x - 3:.1f} 1318 {near_hip_x:.1f} {near_hip_y:.1f} "
            f"C{near_hip_x + 3:.1f} 1244 {near_waist_x - 5:.1f} 1218 {near_waist_x:.1f} {near_waist_y:.1f} "
            f"C{near_waist_x + 4:.1f} 1146 {near_rib_x - 4:.1f} 1114 {near_rib_x:.1f} {near_rib_y:.1f} "
            f"C{near_rib_x - 6:.1f} 1046 {near_sh_x - 6:.1f} {near_sh_y + 22:.1f} {near_sh_x:.1f} {near_sh_y:.1f} "
            + back_end
        )
        sternum_x = 574.0 + fwd * 0.55 + tw_shift * 0.65
        pelvis_mid_x = (bot_lx + bot_rx) * 0.5
        anchors = {
            "neck_top_front": (nk_top_rx, nk_top_y + 8.0),
            "neck_top_back": (nk_top_lx, nk_top_y),
            "neck_front": (nk_rx, nk_ry),
            "neck_back": (nk_lx, nk_ly),
            "clavicle_notch": (sternum_x, 978.0 + br_lift * 0.45),
            "near_shoulder": (near_sh_x + (nk_lx - near_sh_x) * 0.36, near_sh_y + 6.0),
            "far_shoulder": (far_sh_x - (far_sh_x - nk_rx) * 0.32, far_sh_y + 4.0),
            "deltoid_near": (near_sh_x + 8.0, near_sh_y + 14.0),
            "deltoid_far": (far_sh_x - 8.0, far_sh_y + 12.0),
            "sternum_top": (sternum_x, 978.0 + br_lift * 0.45),
            "sternum_mid": (sternum_x + 6.0, 1072.0 + br_lift * 0.3),
            "waist_center": (near_waist_x + (far_waist_x - near_waist_x) * 0.60, near_waist_y),
            "iliac_crest": (near_hip_x + (far_hip_x - near_hip_x) * 0.28, 1254.0),
            "near_hip": (bot_lx + (bot_rx - bot_lx) * 0.30, 1308.0),
            "far_hip": (bot_lx + (bot_rx - bot_lx) * 0.72, 1304.0),
            "near_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.28, bot_y + 10.0),
            "far_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.72, bot_y + 8.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_rx, bot_y),
            "bot_back": (bot_lx, bot_y),
            "hip_belt_left": (bot_lx, 1308.0),
            "hip_belt_right": (bot_rx, 1308.0),
        }
        contour_pts = {
            "far_sh": (far_sh_x, far_sh_y),
            "far_chest": (far_bust_x, far_bust_y),
            "far_waist": (far_waist_x, far_waist_y),
            "far_hip": (far_hip_x, far_hip_y),
            "near_sh": (near_sh_x, near_sh_y),
            "near_rib": (near_rib_x, near_rib_y),
            "near_waist": (near_waist_x, near_waist_y),
            "near_hip": (near_hip_x, near_hip_y),
        }
    else:
        # Male / Archetype 3/4 profiles: athletic_hero, divine, asura_heavy, ascetic_lean, royal_stout, youth_slim, vanara
        # v99.0.0: Deltoid shoulder caps sit BROADER than the lower ribcage/lats so every build has a
        # lifelike organic S-curved trapezius -> rounded deltoid -> tapered ribcage -> smooth hip flow!
        nk_top_y = 876.0 + 10.0 * ky + br_lift * 0.45
        nk_rx = 580.0 + fwd * 0.85 + nk_off * 0.28
        nk_ry = 946.0 + 5.0 * ky + br_lift * 0.45
        nk_lx = 496.0 + fwd * 0.45 - nk_off * 0.30
        nk_ly = 946.0 + 5.0 * ky + br_lift * 0.45
        nk_top_rx = nk_rx - 3.0 + 8.0 * ky
        nk_top_lx = nk_lx + 3.0 + 8.0 * ky

        trap_lift = tr_off * 0.26
        # Broad sculpted deltoid shoulder caps (always wider than ribcage/pec for natural anatomy!)
        far_sh_x = 636.0 + sh_sp * 0.80 + ch_off * 0.30 + 10.0 * st - 10.0 * sl + 8.0 * sc - 3.0 * ln + fwd * 0.70 + br_exp * 0.5 + tw_shift * 0.45
        far_sh_y = 1004.0 + 9.0 * ky - trap_lift * 0.50 + br_lift * 0.65
        # Chest/pec tucks smoothly just inside the deltoid dome (zero pear/vase bulge!)
        far_pec_x = far_sh_x - (11.0 + 4.0 * sc - 4.0 * st) + br_exp * 0.75
        far_pec_y = 1076.0 + 7.0 * ky + br_lift * 0.40

        stout_belly_bulge = 22.0 if bt == "royal_stout" else max(0.0, be_off * 0.22)
        far_waist_x = 610.0 + wa_off * 0.65 + 16.0 * st - 11.0 * sl + 1.0 * sc - 5.0 * ln + 5.0 * ky + stout_belly_bulge * 0.45 + lean_x * 0.30
        far_waist_y = 1190.0
        far_hip_x = 622.0 + wa_off * 0.46 + 16.0 * st - 9.0 * sl + 2.0 * sc + stout_belly_bulge * 0.76
        far_hip_y = 1286.0 if bt == "royal_stout" else 1292.0

        bot_rx = 610.0 + wa_off * 0.38 + 14.0 * st - 9.0 * sl
        bot_lx = 464.0 - 14.0 * st + 9.0 * sl - (9.0 if bt == "asura_heavy" else 0.0)
        bot_y = 1362.0

        near_hip_x = 450.0 - 15.0 * st + 11.0 * sl - 4.0 * sc - (8.0 if bt == "asura_heavy" else 0.0)
        near_hip_y = 1288.0
        near_waist_x = 474.0 - 16.0 * st + 9.0 * sl + 4.0 * sc - (5.0 if bt == "asura_heavy" else 0.0) + lean_x * 0.25
        near_waist_y = 1190.0
        # Broad near deltoid cap tapering cleanly inward into the sculpted latissimus/ribcage
        near_sh_x = 436.0 - sh_sp * 0.85 - ch_off * 0.28 - 10.0 * st + 10.0 * sl - 9.0 * sc + 4.0 * ln + lean_x * 0.50 - br_exp * 0.4 + tw_shift * 0.30
        near_sh_y = 1008.0 + 9.0 * ky - trap_lift * 0.50 + br_lift * 0.65
        near_lat_x = near_sh_x + (18.0 + 4.0 * sc - 4.0 * st) - 5.0 * ky
        near_lat_y = 1078.0 + 6.0 * ky + br_lift * 0.40

        # Organic S-curved trapezius-to-deltoid slope (handles follow a natural concave-to-convex S-sweep)
        trap_mid_rx = nk_rx + (far_sh_x - nk_rx) * 0.46
        trap_mid_ry = nk_ry + (far_sh_y - nk_ry) * 0.44 - trap_lift * 0.40
        trap_mid_lx = nk_lx - (nk_lx - near_sh_x) * 0.46
        trap_mid_ly = nk_ly + (near_sh_y - nk_ly) * 0.44 - trap_lift * 0.40

        if include_neck:
            front_start = (
                f"M{nk_top_rx:.1f} {nk_top_y + 8:.1f} "
                f"C{nk_top_rx - 2:.1f} {nk_top_y + 40:.1f} {nk_rx + 1:.1f} {nk_ry - 8:.1f} {nk_rx + 14:.1f} {nk_ry + 12:.1f} "
                f"C{trap_mid_rx:.1f} {trap_mid_ry:.1f} {far_sh_x - 6:.1f} {far_sh_y - 20:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = (
                f"C{near_sh_x + 6:.1f} {near_sh_y - 20:.1f} {trap_mid_lx:.1f} {trap_mid_ly:.1f} {nk_lx - 14:.1f} {nk_ly + 12:.1f} "
                f"C{nk_lx - 1:.1f} {nk_ly - 12:.1f} {nk_top_lx + 2:.1f} {nk_top_y + 24:.1f} {nk_top_lx:.1f} {nk_top_y:.1f}"
            )
        else:
            front_start = (
                f"M{nk_rx:.1f} {nk_ry:.1f} "
                f"C{trap_mid_rx:.1f} {trap_mid_ry:.1f} {far_sh_x - 6:.1f} {far_sh_y - 20:.1f} {far_sh_x:.1f} {far_sh_y:.1f} "
            )
            back_end = (
                f"C{near_sh_x + 6:.1f} {near_sh_y - 20:.1f} {trap_mid_lx:.1f} {trap_mid_ly:.1f} {nk_lx:.1f} {nk_ly:.1f}"
            )

        # C1-continuous rounded deltoid dome -> clean tapered ribcage/pec -> athletic waist -> smooth hip & thigh root
        front_d = (
            front_start
            + f"C{far_sh_x + 6:.1f} {far_sh_y + 20:.1f} {far_pec_x + 8:.1f} {far_pec_y - 26:.1f} {far_pec_x:.1f} {far_pec_y:.1f} "
            + f"C{far_pec_x - 5:.1f} 1118 {far_waist_x + 7:.1f} 1148 {far_waist_x:.1f} {far_waist_y:.1f} "
            + f"C{far_waist_x + 2:.1f} 1226 {far_hip_x + 5:.1f} 1254 {far_hip_x:.1f} {far_hip_y:.1f} "
            + f"C{far_hip_x - 3:.1f} 1328 {bot_rx + 4:.1f} 1348 {bot_rx:.1f} {bot_y:.1f}"
        )
        back_d = (
            f"M{bot_lx:.1f} {bot_y:.1f} "
            f"C{bot_lx - 10:.1f} 1340 {near_hip_x - 3:.1f} 1318 {near_hip_x:.1f} {near_hip_y:.1f} "
            f"C{near_hip_x + 3:.1f} 1246 {near_waist_x - 5:.1f} 1222 {near_waist_x:.1f} {near_waist_y:.1f} "
            f"C{near_waist_x + 3:.1f} 1146 {near_lat_x - 5:.1f} 1116 {near_lat_x:.1f} {near_lat_y:.1f} "
            f"C{near_lat_x - 10:.1f} 1050 {near_sh_x - 6:.1f} {near_sh_y + 20:.1f} {near_sh_x:.1f} {near_sh_y:.1f} "
            + back_end
        )
        sternum_x = 574.0 + fwd * 0.55 + tw_shift * 0.65
        pelvis_mid_x = (bot_lx + bot_rx) * 0.5
        anchors = {
            "neck_top_front": (nk_top_rx, nk_top_y + 8.0),
            "neck_top_back": (nk_top_lx, nk_top_y),
            "neck_front": (nk_rx, nk_ry),
            "neck_back": (nk_lx, nk_ly),
            "clavicle_notch": (sternum_x, 978.0 + 7.0 * ky + br_lift * 0.45),
            "near_shoulder": (near_sh_x + (nk_lx - near_sh_x) * 0.36, near_sh_y + 6.0),
            "far_shoulder": (far_sh_x - (far_sh_x - nk_rx) * 0.34, far_sh_y + 4.0),
            "deltoid_near": (near_sh_x + 10.0, near_sh_y + 16.0),
            "deltoid_far": (far_sh_x - 10.0, far_sh_y + 14.0),
            "sternum_top": (sternum_x, 978.0 + 7.0 * ky + br_lift * 0.45),
            "sternum_mid": (sternum_x + 6.0, 1072.0 + 7.0 * ky + br_lift * 0.30),
            "waist_center": (near_waist_x + (far_waist_x - near_waist_x) * 0.58, near_waist_y),
            "iliac_crest": (near_hip_x + (far_hip_x - near_hip_x) * 0.28, 1258.0),
            "near_hip": (bot_lx + (bot_rx - bot_lx) * 0.30, 1310.0),
            "far_hip": (bot_lx + (bot_rx - bot_lx) * 0.72, 1306.0),
            "near_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.28, bot_y + 11.0),
            "far_thigh_root": (bot_lx + (bot_rx - bot_lx) * 0.72, bot_y + 9.0),
            "pelvis_base": (pelvis_mid_x, bot_y),
            "bot_front": (bot_rx, bot_y),
            "bot_back": (bot_lx, bot_y),
            "hip_belt_left": (bot_lx, 1308.0),
            "hip_belt_right": (bot_rx, 1308.0),
        }
        contour_pts = {
            "far_sh": (far_sh_x, far_sh_y),
            "far_chest": (far_pec_x, far_pec_y),
            "far_waist": (far_waist_x, far_waist_y),
            "far_hip": (far_hip_x, far_hip_y),
            "near_sh": (near_sh_x, near_sh_y),
            "near_rib": (near_lat_x, near_lat_y),
            "near_waist": (near_waist_x, near_waist_y),
            "near_hip": (near_hip_x, near_hip_y),
        }

    bot_rx, bot_y = anchors["bot_front"]
    bot_lx, _ = anchors["bot_back"]
    # Continuous rounded pelvic-to-upper-thigh root overlap curve (zero rigid cut-off seam!)
    pelvis_join = (
        f" C{bot_rx - 10:.1f} {bot_y + 22:.1f} {bot_lx + 10:.1f} {bot_y + 22:.1f} {bot_lx:.1f} {bot_y:.1f} "
    )
    torso_fill_d = front_d + pelvis_join + back_d[back_d.find("C"):] + " Z"
    torso_outline_d = front_d + " " + back_d
    return {
        "front_d": front_d,
        "back_d": back_d,
        "torso_fill_d": torso_fill_d,
        "torso_outline_d": torso_outline_d,
        "anchors": anchors,
        "sternum_x": sternum_x,
        "contour_pts": contour_pts,
    }


def _build_neck_internal_shading(view: str, pr: Dict[str, Any], geom: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Internal jaw cast-shadow, suprasternal hollow & SCM tendon inside the seamlessly merged neck."""
    anc = geom["anchors"]
    top_fx, top_fy = anc["neck_top_front"]
    top_bx, top_by = anc["neck_top_back"]
    nk_fx, nk_fy = anc["neck_front"]
    nk_bx, nk_by = anc["neck_back"]
    sh = sk["shade"]
    lt = sk["light"]
    child = pr["is_child"]

    jaw_sh = (
        f'<path d="M{top_bx - 8:.1f} {top_by - 6:.1f} L{top_fx + 8:.1f} {top_fy - 4:.1f} '
        f'L{top_fx + 4:.1f} {top_fy + 30:.1f} Q{(top_bx + top_fx) * 0.5:.1f} {top_fy + 40:.1f} '
        f'{top_bx - 6:.1f} {top_by + 22:.1f} Z" fill="{sh}" opacity="0.30" stroke="none"/>'
    )
    if child:
        return jaw_sh
    scm_x0 = top_bx + (18.0 if view == "side" else 14.0)
    scm_x1 = nk_fx - (8.0 if view == "side" else 16.0)
    scm = (
        f'<path d="M{scm_x0:.1f} {top_by + 16:.1f} Q{(scm_x0 + scm_x1) * 0.5 + 4:.1f} {(top_by + nk_fy) * 0.54:.1f} {scm_x1:.1f} {nk_fy + 16:.1f}" '
        f'fill="none" stroke="{sh}" stroke-width="3.4" opacity="0.34" stroke-linecap="round"/>'
        f'<path d="M{scm_x0 + 5:.1f} {top_by + 20:.1f} Q{(scm_x0 + scm_x1) * 0.5 + 9:.1f} {(top_by + nk_fy) * 0.54:.1f} {scm_x1 + 4:.1f} {nk_fy + 12:.1f}" '
        f'fill="none" stroke="{lt}" stroke-width="2.2" opacity="0.28" stroke-linecap="round"/>'
    )
    # Soft trapezius collar plane blending neck base smoothly into upper shoulder slope
    if view != "side":
        trap_sh = (
            f'<path d="M{nk_bx - 16:.1f} {nk_by + 14:.1f} Q{nk_bx + 4:.1f} {nk_by + 26:.1f} {nk_bx + 24:.1f} {nk_by + 20:.1f} '
            f'Q{nk_bx + 4:.1f} {nk_by + 34:.1f} {nk_bx - 18:.1f} {nk_by + 22:.1f} Z" '
            f'fill="{sh}" opacity="0.20" stroke="none"/>'
        )
        return jaw_sh + scm + trap_sh
    return jaw_sh + scm


def _build_side_anatomy_layers(
    u: str,
    pr: Dict[str, Any],
    geom: Dict[str, Any],
    sk: Dict[str, str],
    include_neck: bool = False,
) -> Tuple[List[str], str]:
    """Build 2.5D cylindrical directional crayon shading, clavicular/sternal cel planes,
    lumbar-to-hip shading & continuous upper-thigh root overlap shadow."""
    bt = pr["body_type"]
    f = pr["is_female"]
    child = pr["is_child"]
    elder = pr["is_elder"]
    sc = pr["sculpt_t"]
    ln = pr["lean_t"]
    sl = pr["slender_t"]
    st = pr["stout_t"]
    ky = pr["kyphosis"]
    anc = geom["anchors"]
    cpts = geom.get("contour_pts", {})

    core_sh = _skin_core_shadow(sk)
    sub_warm = _skin_subsurface(sk)
    sh = sk["shade"]
    lt = sk["light"]

    defs = [
        f'<linearGradient id="{u}_tsk" x1="1" y1="0.08" x2="0" y2="0.92">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="28%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="64%" stop-color="{sk["base"]}"/>'
        f'<stop offset="88%" stop-color="{sk["shade"]}"/>'
        f'<stop offset="100%" stop-color="{core_sh}"/></linearGradient>',
        f'<linearGradient id="{u}_bsh" x1="0" y1="0.5" x2="1" y2="0.5">'
        f'<stop offset="0%" stop-color="{core_sh}" stop-opacity="0.48"/>'
        f'<stop offset="54%" stop-color="{sh}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{sub_warm}" stop-opacity="0"/></linearGradient>',
        f'<path id="{u}_tp" d="{geom["torso_fill_d"]}"/>'
        f'<clipPath id="{u}_tc"><use href="#{u}_tp" xlink:href="#{u}_tp"/></clipPath>',
    ]

    dspec = _dorsal_curve_spec(pr)
    dorsal_umber = _blend_hex(sk["shade"], SHADOW_UMBER, 0.48)
    dorsal_sepia = _blend_hex(sk["shade"], "#6e472f", 0.40)

    wb_x, wb_y = anc["waist_back"]
    wf_x, wf_y = anc["waist_front"]
    ch_x, ch_y = anc["chest_apex"]
    gl_x, gl_y = anc["glute_apex"]
    nk_fx, nk_fy = anc["neck_front"]
    nk_bx, nk_by = anc["neck_back"]
    ic_x, ic_y = anc["iliac_crest"]
    bot_fx, bot_y = anc["bot_front"]
    bot_bx, _ = anc["bot_back"]
    tb_x, tb_y = anc.get("thorax_back", (nk_bx - 28.0, 1048.0))
    be_x, be_y = cpts.get("belly", (wf_x, wf_y + 64.0))

    layers: List[str] = []

    # 1. Warm core back shadow band hugging the true S-curve spine
    back_sh_d = (
        f"M340 860 L{nk_bx + 36:.1f} 860 "
        f"C{nk_bx + 20:.1f} {nk_by + 44:.1f} {tb_x + 52:.1f} {tb_y - 20:.1f} {tb_x + 46:.1f} {tb_y + 22:.1f} "
        f"C{tb_x + 40:.1f} {tb_y + 74:.1f} {wb_x + 36:.1f} {wb_y - 44:.1f} {wb_x + 34:.1f} {wb_y:.1f} "
        f"C{wb_x + 32:.1f} {wb_y + 44:.1f} {gl_x + 68:.1f} {gl_y - 16:.1f} {gl_x + 76:.1f} 1390 "
        f"L340 1390 Z"
    )
    layers.append(f'<path d="{back_sh_d}" fill="url(#{u}_bsh)" stroke="none"/>')

    # 1b. Sculpted warm-umber dorsal rim & lumbar-lordosis concavity cel plane
    lumbar_sh_op = dspec["lumbar_sh"] * (0.65 if child else 1.0)
    lumbar_pocket_d = (
        f"M{tb_x + 2:.1f} {tb_y + 38:.1f} "
        f"C{tb_x + 12:.1f} {tb_y + 84:.1f} {wb_x + 2:.1f} {wb_y - 38:.1f} {wb_x + 2:.1f} {wb_y:.1f} "
        f"C{wb_x + 2:.1f} {wb_y + 36:.1f} {gl_x + 10:.1f} {gl_y - 36:.1f} {gl_x + 4:.1f} {gl_y - 12:.1f} "
        f"C{gl_x + 26:.1f} {gl_y - 34:.1f} {wb_x + 22:.1f} {wb_y + 28:.1f} {wb_x + 20:.1f} {wb_y:.1f} "
        f"C{wb_x + 20:.1f} {wb_y - 34:.1f} {tb_x + 24:.1f} {tb_y + 78:.1f} {tb_x + 2:.1f} {tb_y + 38:.1f} Z"
    )
    layers.append(
        f'<path d="{lumbar_pocket_d}" fill="{dorsal_umber}" opacity="{lumbar_sh_op * 0.40:.2f}" stroke="none"/>'
    )

    spine_op = dspec["spine_op"] * (0.65 if child else 1.0)
    spine_groove_d = (
        f"M{nk_bx - 2:.1f} {nk_by + 16:.1f} "
        f"C{tb_x + 8:.1f} {tb_y - 24:.1f} {tb_x + 12:.1f} {tb_y + 26:.1f} {tb_x + 14:.1f} {tb_y + 52:.1f} "
        f"C{wb_x + 8:.1f} {wb_y - 42:.1f} {wb_x + 10:.1f} {wb_y:.1f} {wb_x + 12:.1f} {wb_y + 28:.1f} "
        f"C{gl_x + 18:.1f} {gl_y - 34:.1f} {gl_x + 16:.1f} {gl_y - 8:.1f} {gl_x + 18:.1f} {gl_y + 18:.1f}"
    )
    layers.append(
        f'<path d="{spine_groove_d}" fill="none" stroke="{dorsal_sepia}" '
        f'stroke-width="{4.0 + 1.1 * sc:.1f}" opacity="{spine_op:.2f}" stroke-linecap="round"/>'
    )

    # 1c. Scapula 3D crescent cel-shading plane & gluteal-to-upper-thigh root transition shadow
    if not child:
        scap_op = dspec["scap_op"]
        scap_d = (
            f"M{tb_x + 14:.1f} {tb_y - 26:.1f} "
            f"C{tb_x + 36:.1f} {tb_y - 10:.1f} {tb_x + 42:.1f} {tb_y + 22:.1f} {tb_x + 26:.1f} {tb_y + 54:.1f} "
            f"C{tb_x + 30:.1f} {tb_y + 24:.1f} {tb_x + 24:.1f} {tb_y - 6:.1f} {tb_x + 14:.1f} {tb_y - 26:.1f} Z"
        )
        layers.append(
            f'<path d="{scap_d}" fill="{dorsal_umber}" opacity="{scap_op * 0.40:.2f}" stroke="none"/>'
        )
        layers.append(
            f'<path d="M{tb_x + 16:.1f} {tb_y - 22:.1f} Q{tb_x + 36:.1f} {tb_y + 10:.1f} {tb_x + 24:.1f} {tb_y + 48:.1f}" '
            f'fill="none" stroke="{dorsal_sepia}" stroke-width="{2.6 + 1.1 * sc:.1f}" opacity="{scap_op * 0.70:.2f}" stroke-linecap="round"/>'
        )
        layers.append(
            f'<path d="M{tb_x + 26:.1f} {tb_y - 14:.1f} Q{tb_x + 42:.1f} {tb_y + 8:.1f} {tb_x + 34:.1f} {tb_y + 34:.1f}" '
            f'fill="none" stroke="{lt}" stroke-width="2.8" opacity="{scap_op * 0.50:.2f}" stroke-linecap="round"/>'
        )
        # Gluteal-shelf / upper-thigh root cel shadow blending hip into thigh cleanly
        glute_sh_d = (
            f"M{gl_x + 4:.1f} {gl_y + 16:.1f} "
            f"Q{gl_x + 20:.1f} {gl_y + 48:.1f} {bot_bx + 44:.1f} {bot_y + 4:.1f} "
            f"Q{gl_x + 10:.1f} {bot_y + 2:.1f} {gl_x + 4:.1f} {gl_y + 16:.1f} Z"
        )
        layers.append(
            f'<path d="{glute_sh_d}" fill="{dorsal_umber}" opacity="{lumbar_sh_op * 0.44:.2f}" stroke="none"/>'
        )

    # Continuous lower hip-to-thigh root overlap cel-shading band (softens lower pelvis seam)
    pelvis_root_d = (
        f"M{bot_bx - 12:.1f} {bot_y - 18:.1f} "
        f"Q{(bot_bx + bot_fx) * 0.5:.1f} {bot_y + 6:.1f} {bot_fx + 12:.1f} {bot_y - 16:.1f} "
        f"L{bot_fx + 12:.1f} {bot_y + 28:.1f} L{bot_bx - 12:.1f} {bot_y + 28:.1f} Z"
    )
    layers.append(f'<path d="{pelvis_root_d}" fill="{sh}" opacity="0.24" stroke="none"/>')

    # Warm subsurface terminator glow right along the shadow edge
    term_d = (
        f"M{nk_bx + 34:.1f} 968 "
        f"C{tb_x + 46:.1f} {tb_y + 24:.1f} {wb_x + 38:.1f} {wb_y - 36:.1f} {wb_x + 36:.1f} {wb_y:.1f} "
        f"Q{gl_x + 66:.1f} 1278 {gl_x + 70:.1f} 1350"
    )
    layers.append(
        f'<path d="{term_d}" fill="none" stroke="{sub_warm}" stroke-width="15" opacity="0.24" stroke-linecap="round"/>'
    )

    # 2. Sunlit front-edge warm cream crayon rim highlight hugging the anterior silhouette
    rim_d = (
        f"M{nk_fx + 5:.1f} {nk_fy + 18:.1f} "
        f"Q{ch_x - 3:.1f} {ch_y - 16:.1f} {ch_x - 7:.1f} {ch_y + 18:.1f} "
        f"Q{wf_x - 7:.1f} {wf_y - 10:.1f} {be_x - 7:.1f} {be_y + 10:.1f}"
    )
    layers.append(
        f'<path d="{rim_d}" fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="8.5" opacity="0.44" stroke-linecap="round"/>'
    )

    # 2b. Subtle rear reflected warm bounce rim tracing the S-curve back silhouette
    bounce_d = (
        f"M{nk_bx - 8:.1f} {nk_by + 28:.1f} "
        f"C{tb_x + 4:.1f} {tb_y - 16:.1f} {tb_x + 6:.1f} {tb_y + 36:.1f} {wb_x + 5:.1f} {wb_y:.1f} "
        f"C{wb_x + 4:.1f} {wb_y + 36:.1f} {gl_x + 6:.1f} {gl_y - 30:.1f} {gl_x + 7:.1f} {gl_y + 14:.1f}"
    )
    layers.append(
        f'<path d="{bounce_d}" fill="none" stroke="{WARM_BOUNCE}" stroke-width="4.0" opacity="0.26" stroke-linecap="round"/>'
    )

    if include_neck:
        layers.append(_build_neck_internal_shading("side", pr, geom, sk))

    anat: List[str] = []
    if child:
        anat.append(
            f'<ellipse cx="{ch_x - 16:.1f}" cy="{ch_y + 114:.1f}" rx="28" ry="36" '
            f'fill="{lt}" opacity="0.30" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{wb_x + 16:.1f} {wb_y - 24:.1f} Q{wb_x + 24:.1f} {wb_y:.1f} {wb_x + 14:.1f} {wb_y + 28:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.28" stroke-linecap="round"/>'
        )
    elif f:
        # Soft clavicular cel-shading plane + delicate upper highlight
        anat.append(
            f'<path d="M{nk_fx - 26:.1f} {nk_fy + 22:.1f} Q{nk_fx - 4:.1f} {nk_fy + 32:.1f} {nk_fx + 14:.1f} {nk_fy + 26:.1f} '
            f'Q{nk_fx - 4:.1f} {nk_fy + 42:.1f} {nk_fx - 26:.1f} {nk_fy + 30:.1f} Z" fill="{sh}" opacity="0.24" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{nk_fx - 24:.1f} {nk_fy + 23:.1f} Q{nk_fx - 4:.1f} {nk_fy + 33:.1f} {nk_fx + 14:.1f} {nk_fy + 27:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.40" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{nk_fx - 20:.1f} {nk_fy + 19:.1f} Q{nk_fx - 4:.1f} {nk_fy + 27:.1f} {nk_fx + 10:.1f} {nk_fy + 23:.1f}" '
            f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="2.2" opacity="0.36" stroke-linecap="round"/>'
        )
        # Sculpted bust under-plane cel shadow
        anat.append(
            f'<path d="M{ch_x - 52:.1f} {ch_y + 14:.1f} Q{ch_x - 24:.1f} {ch_y + 40:.1f} {ch_x - 8:.1f} {ch_y + 22:.1f} '
            f'Q{ch_x - 26:.1f} {ch_y + 50:.1f} {ch_x - 56:.1f} {ch_y + 24:.1f} Z" '
            f'fill="{sh}" opacity="0.32" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{ch_x - 54:.1f} {ch_y + 18:.1f} Q{ch_x - 26:.1f} {ch_y + 42:.1f} {ch_x - 6:.1f} {ch_y + 22:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.4" opacity="0.48" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{ch_x - 36:.1f} {ch_y - 26:.1f} Q{ch_x - 14:.1f} {ch_y - 12:.1f} {ch_x - 8:.1f} {ch_y + 6:.1f}" '
            f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="4.0" opacity="0.40" stroke-linecap="round"/>'
        )
        # Smooth iliac crest & upper-thigh trochanter contour
        anat.append(
            f'<path d="M{ic_x - 24:.1f} {ic_y - 6:.1f} Q{ic_x + 8:.1f} {ic_y + 8:.1f} {ic_x + 36:.1f} {ic_y + 30:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.34" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{wb_x + 12:.1f} {wb_y - 24:.1f} Q{wb_x + 22:.1f} {wb_y + 4:.1f} {gl_x + 34:.1f} {gl_y - 22:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.8" opacity="0.30" stroke-linecap="round"/>'
        )
    else:
        # Organic clavicular & sternal cel-shading planes (warm shaded volume, never a thin wire bar)
        clav_y = nk_fy + 22.0 + 4.0 * ky
        clav_op = 0.52 if (bt == "ascetic_lean" or sl > 0.3 or ln > 0.3 or elder) else 0.42
        anat.append(
            f'<path d="M{nk_fx - 34:.1f} {clav_y - 4:.1f} Q{nk_fx - 6:.1f} {clav_y + 10:.1f} {nk_fx + 18:.1f} {clav_y + 2:.1f} '
            f'Q{nk_fx - 6:.1f} {clav_y + 22:.1f} {nk_fx - 34:.1f} {clav_y + 8:.1f} Z" '
            f'fill="{sh}" opacity="{clav_op * 0.46:.2f}" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{nk_fx - 30:.1f} {clav_y - 1:.1f} Q{nk_fx - 6:.1f} {clav_y + 11:.1f} {nk_fx + 16:.1f} {clav_y + 3:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.4" opacity="{clav_op:.2f}" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{nk_fx - 26:.1f} {clav_y - 5:.1f} Q{nk_fx - 6:.1f} {clav_y + 5:.1f} {nk_fx + 12:.1f} {clav_y - 1:.1f}" '
            f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="2.4" opacity="0.34" stroke-linecap="round"/>'
        )

        # Sweeping upper trapezius-to-deltoid ridge for muscular/heroic/vanara/asura builds
        if bt in ("asura_heavy", "vanara") or sc >= 0.65:
            trap_op = 0.48 if bt == "asura_heavy" else 0.34
            anat.append(
                f'<path d="M{nk_bx + 8:.1f} {nk_by + 8:.1f} Q{nk_bx + 36:.1f} {nk_by + 34:.1f} {nk_fx - 26:.1f} {clav_y + 16:.1f}" '
                f'fill="none" stroke="{sh}" stroke-width="{3.6 + 1.4 * sc:.1f}" opacity="{trap_op:.2f}" stroke-linecap="round"/>'
            )

        # Sculpted pectoral cel-shading plane (soft under-pec volume + sunlit upper-pec plane)
        pec_op = _clamp(0.38 + 0.32 * sc - 0.14 * st - 0.12 * ln - 0.10 * ky + (0.10 if bt == "asura_heavy" else 0.0), 0.22, 0.74)
        pec_w = 3.4 + 1.6 * sc
        pec_sh_d = (
            f"M{ch_x - 68:.1f} {ch_y + 12:.1f} "
            f"Q{ch_x - 30:.1f} {ch_y + 24 + 4 * sc:.1f} {ch_x - 6:.1f} {ch_y + 16:.1f} "
            f"Q{ch_x - 28:.1f} {ch_y + 38 + 5 * sc:.1f} {ch_x - 70:.1f} {ch_y + 24:.1f} Z"
        )
        anat.append(f'<path d="{pec_sh_d}" fill="{sh}" opacity="{pec_op * 0.48:.2f}" stroke="none"/>')
        anat.append(
            f'<path d="M{ch_x - 70:.1f} {ch_y + 14:.1f} Q{ch_x - 30:.1f} {ch_y + 27 + 4 * sc:.1f} {ch_x - 5:.1f} {ch_y + 16:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{pec_w:.1f}" opacity="{pec_op:.2f}" stroke-linecap="round"/>'
        )
        if sc > 0.25:
            anat.append(
                f'<path d="M{ch_x - 46:.1f} {ch_y - 26:.1f} Q{ch_x - 16:.1f} {ch_y - 14:.1f} {ch_x - 8:.1f} {ch_y + 6:.1f}" '
                f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="{3.6 + 1.6 * sc:.1f}" opacity="{0.34 + 0.14 * sc:.2f}" stroke-linecap="round"/>'
            )

        lat_op = _clamp(0.26 + 0.30 * sc, 0.18, 0.60)
        anat.append(
            f'<path d="M{nk_bx + 26:.1f} 1028 Q{nk_bx + 34:.1f} 1088 {wb_x + 42:.1f} 1152" '
            f'fill="none" stroke="{sh}" stroke-width="{3.0 + 1.5 * sc:.1f}" opacity="{lat_op:.2f}" stroke-linecap="round"/>'
        )

        if sc >= 0.25:
            ser_op = _clamp(0.20 + 0.28 * sc, 0.20, 0.48)
            for idx in range(3):
                sy = 1114.0 + idx * 17.5
                sx = wf_x - 42.0 - idx * 3.0
                anat.append(
                    f'<path d="M{sx - 16:.1f} {sy - 6:.1f} Q{sx:.1f} {sy + 2:.1f} {sx + 12:.1f} {sy + 8:.1f}" '
                    f'fill="none" stroke="{sh}" stroke-width="2.8" opacity="{ser_op:.2f}" stroke-linecap="round"/>'
                )

        if bt == "ascetic_lean" or ln >= 0.25 or sl >= 0.45:
            rib_op = _clamp(0.24 + 0.24 * max(ln, sl), 0.24, 0.48)
            for idx in range(3):
                ry = 1116.0 + idx * 16.0
                rx = wf_x - 32.0 - idx * 2.0
                anat.append(
                    f'<path d="M{rx - 16:.1f} {ry - 4:.1f} Q{rx:.1f} {ry + 4:.1f} {rx + 16:.1f} {ry + 6:.1f}" '
                    f'fill="none" stroke="{sh}" stroke-width="2.4" opacity="{rib_op:.2f}" stroke-linecap="round"/>'
                )

        if sc >= 0.25 and bt != "royal_stout":
            ab_op = _clamp(0.20 + 0.26 * sc, 0.18, 0.48)
            anat.append(
                f'<path d="M{wf_x - 24:.1f} 1122 Q{wf_x - 18:.1f} 1178 {wf_x - 22:.1f} 1236" '
                f'fill="none" stroke="{sh}" stroke-width="3.2" opacity="{ab_op:.2f}" stroke-linecap="round"/>'
            )
            for ty in (1146.0, 1184.0, 1222.0):
                anat.append(
                    f'<path d="M{wf_x - 22:.1f} {ty:.1f} Q{wf_x - 10:.1f} {ty + 4:.1f} {wf_x - 4:.1f} {ty + 2:.1f}" '
                    f'fill="none" stroke="{sh}" stroke-width="2.4" opacity="{ab_op * 0.72:.2f}" stroke-linecap="round"/>'
                )

        # Smooth oblique & iliac-to-thigh root transition contour
        ob_op = _clamp(0.28 + 0.22 * sc - 0.10 * st, 0.18, 0.52)
        anat.append(
            f'<path d="M{ic_x - 18:.1f} {ic_y - 16:.1f} Q{ic_x + 12:.1f} {ic_y + 4:.1f} {wf_x - 14:.1f} {ic_y + 42:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{3.0 + 1.0 * sc:.1f}" opacity="{ob_op:.2f}" stroke-linecap="round"/>'
        )
        if sc >= 0.30:
            anat.append(
                f'<path d="M{ic_x - 14:.1f} {ic_y - 22:.1f} Q{ic_x + 12:.1f} {ic_y - 4:.1f} {wf_x - 18:.1f} {ic_y + 26:.1f}" '
                f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="2.4" opacity="0.28" stroke-linecap="round"/>'
            )

        if bt == "royal_stout" or (st >= 0.35 and sc < 0.35):
            anat.append(
                f'<path d="M{wf_x - 42:.1f} 1272 Q{wf_x - 10:.1f} 1290 {be_x - 6:.1f} 1278" '
                f'fill="none" stroke="{sh}" stroke-width="3.4" opacity="{0.32 + 0.15 * st:.2f}" stroke-linecap="round"/>'
            )
            anat.append(
                f'<ellipse cx="{be_x - 24:.1f}" cy="1234" rx="28" ry="34" fill="{SUN_HIGHLIGHT}" opacity="0.22" stroke="none"/>'
            )

        if elder:
            anat.append(
                f'<path d="M{nk_bx - 4:.1f} 1010 Q{nk_bx - 20:.1f} 1058 {nk_bx - 2:.1f} 1110" '
                f'fill="none" stroke="{sh}" stroke-width="3.2" opacity="0.40" stroke-linecap="round"/>'
            )

        anat.append(
            f'<path d="M{wb_x + 14:.1f} {wb_y - 34:.1f} Q{wb_x + 22:.1f} {wb_y:.1f} {gl_x + 32:.1f} {gl_y - 20:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.32" stroke-linecap="round"/>'
        )

    crayon_grain = (
        f'<path d="M{wb_x + 22:.1f} 1084 L{wb_x + 42:.1f} 1076 '
        f'M{wb_x + 18:.1f} 1118 L{wb_x + 40:.1f} 1110 '
        f'M{wb_x + 20:.1f} 1154 L{wb_x + 38:.1f} 1146" '
        f'fill="none" stroke="{core_sh}" stroke-width="2.2" opacity="0.15" stroke-linecap="round"/>'
    )

    inner_svg = (
        f'<g clip-path="url(#{u}_tc)">'
        f'{"".join(layers)}'
        f'{"".join(anat)}'
        f'{crayon_grain}'
        f'</g>'
    )
    return defs, inner_svg


def _build_tq_anatomy_layers(
    u: str,
    pr: Dict[str, Any],
    geom: Dict[str, Any],
    sk: Dict[str, str],
    include_neck: bool = False,
) -> Tuple[List[str], str]:
    """Build true 3/4 foreshortened chest, organic upward-sweeping clavicular & sternal cel-shading
    planes, delto-pectoral transitions, contour-hugging rim light & continuous hip-to-thigh root shadow."""
    bt = pr["body_type"]
    f = pr["is_female"]
    child = pr["is_child"]
    elder = pr["is_elder"]
    sc = pr["sculpt_t"]
    ln = pr["lean_t"]
    sl = pr["slender_t"]
    st = pr["stout_t"]
    ky = pr["kyphosis"]
    anc = geom["anchors"]
    sx = geom["sternum_x"]
    cpts = geom.get("contour_pts", {})

    core_sh = _skin_core_shadow(sk)
    sub_warm = _skin_subsurface(sk)
    sh = sk["shade"]
    lt = sk["light"]

    defs = [
        f'<linearGradient id="{u}_tsk" x1="0.96" y1="0.06" x2="0.04" y2="0.92">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="36%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="70%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}"/></linearGradient>',
        f'<linearGradient id="{u}_bsh" x1="0" y1="0.5" x2="1" y2="0.5">'
        f'<stop offset="0%" stop-color="{core_sh}" stop-opacity="0.46"/>'
        f'<stop offset="52%" stop-color="{sh}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{sub_warm}" stop-opacity="0"/></linearGradient>',
        f'<path id="{u}_tp" d="{geom["torso_fill_d"]}"/>'
        f'<clipPath id="{u}_tc"><use href="#{u}_tp" xlink:href="#{u}_tp"/></clipPath>',
    ]

    near_sh = anc["near_shoulder"]
    far_sh = anc["far_shoulder"]
    st_top = anc["sternum_top"]
    st_mid = anc["sternum_mid"]
    wc = anc["waist_center"]
    ic = anc["iliac_crest"]
    bot_rx, bot_y = anc["bot_front"]
    bot_lx, _ = anc["bot_back"]

    # Silhouette-hugging contour coordinates for rim-light and flank shadow
    fsh_x, fsh_y = cpts.get("far_sh", (far_sh[0] + 18.0, far_sh[1]))
    fch_x, fch_y = cpts.get("far_chest", (fsh_x - 8.0, 1076.0))
    fwa_x, fwa_y = cpts.get("far_waist", (fch_x - 24.0, 1190.0))
    fhi_x, fhi_y = cpts.get("far_hip", (fwa_x + 12.0, 1292.0))
    nsh_x, nsh_y = cpts.get("near_sh", (near_sh[0] - 20.0, near_sh[1]))
    nrb_x, nrb_y = cpts.get("near_rib", (nsh_x + 18.0, 1078.0))
    nwa_x, nwa_y = cpts.get("near_waist", (nrb_x + 26.0, 1190.0))
    nhi_x, nhi_y = cpts.get("near_hip", (nwa_x - 20.0, 1288.0))

    layers: List[str] = []

    # 1. Near-side cylindrical core shadow hugging the near deltoid -> lat -> waist -> hip curve
    back_sh_d = (
        f"M340 860 L{nsh_x + 54:.1f} 860 "
        f"C{nrb_x + 42:.1f} {nrb_y - 18:.1f} {nwa_x + 40:.1f} {nwa_y - 30:.1f} {nwa_x + 36:.1f} {nwa_y:.1f} "
        f"C{nwa_x + 32:.1f} {nwa_y + 38:.1f} {nhi_x + 54:.1f} {nhi_y - 12:.1f} {nhi_x + 60:.1f} 1390 "
        f"L340 1390 Z"
    )
    layers.append(f'<path d="{back_sh_d}" fill="url(#{u}_bsh)" stroke="none"/>')
    layers.append(
        f'<path d="M{nsh_x + 50:.1f} {nsh_y + 6:.1f} C{nrb_x + 40:.1f} {nrb_y + 10:.1f} {nwa_x + 36:.1f} {nwa_y:.1f} {nhi_x + 54:.1f} 1350" '
        f'fill="none" stroke="{sub_warm}" stroke-width="14" opacity="0.22" stroke-linecap="round"/>'
    )

    # 1b. Continuous pelvic-to-upper-thigh root cel shadow band & subtle inguinal V-fold
    pelvis_root_d = (
        f"M{bot_lx - 14:.1f} {bot_y - 20:.1f} "
        f"Q{(bot_lx + bot_rx) * 0.5:.1f} {bot_y + 8:.1f} {bot_rx + 14:.1f} {bot_y - 18:.1f} "
        f"L{bot_rx + 14:.1f} {bot_y + 28:.1f} L{bot_lx - 14:.1f} {bot_y + 28:.1f} Z"
    )
    layers.append(f'<path d="{pelvis_root_d}" fill="{sh}" opacity="0.22" stroke="none"/>')

    # 2. Sunlit far-side cream crayon rim highlight hugging the ACTUAL far silhouette
    rim_d = (
        f"M{fsh_x - 6:.1f} {fsh_y + 8:.1f} "
        f"C{fsh_x + 2:.1f} {fsh_y + 34:.1f} {fch_x - 3:.1f} {fch_y - 20:.1f} {fch_x - 6:.1f} {fch_y + 8:.1f} "
        f"C{fch_x - 10:.1f} {fch_y + 44:.1f} {fwa_x - 4:.1f} {fwa_y - 34:.1f} {fwa_x - 6:.1f} {fwa_y:.1f} "
        f"C{fwa_x - 4:.1f} {fwa_y + 34:.1f} {fhi_x - 4:.1f} {fhi_y - 24:.1f} {fhi_x - 7:.1f} {fhi_y + 18:.1f}"
    )
    layers.append(
        f'<path d="{rim_d}" fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="8.0" opacity="0.42" stroke-linecap="round"/>'
    )

    if include_neck:
        layers.append(_build_neck_internal_shading("three_quarter", pr, geom, sk))

    anat: List[str] = []
    if child:
        anat.append(
            f'<path d="M{st_top[0] - 32:.1f} {st_top[1] + 4:.1f} Q{st_top[0]:.1f} {st_top[1] + 12:.1f} {st_top[0] + 24:.1f} {st_top[1] + 2:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.30" stroke-linecap="round"/>'
        )
        anat.append(
            f'<ellipse cx="{wc[0] + 8:.1f}" cy="{wc[1] + 18:.1f}" rx="36" ry="40" fill="{lt}" opacity="0.30" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{wc[0] + 8:.1f} {wc[1] + 34:.1f} Q{wc[0] + 12:.1f} {wc[1] + 39:.1f} {wc[0] + 8:.1f} {wc[1] + 42:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.38" stroke-linecap="round"/>'
        )
    elif f:
        # Organic upward-sweeping anatomical clavicles + suprasternal hollow cel plane (zero straight bar!)
        notch_y = st_top[1] + 18.0
        clav_ny = near_sh[1] - 20.0
        clav_fy = far_sh[1] - 18.0
        # Suprasternal hollow + soft sub-clavicular cel planes
        anat.append(
            f'<ellipse cx="{st_top[0]:.1f}" cy="{notch_y - 3:.1f}" rx="12" ry="6.5" '
            f'fill="{sh}" opacity="0.22" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{near_sh[0] + 6:.1f} {clav_ny + 2:.1f} Q{(near_sh[0] + st_top[0]) * 0.5 + 2:.1f} {notch_y + 10:.1f} {st_top[0] - 8:.1f} {notch_y + 2:.1f} '
            f'Q{(near_sh[0] + st_top[0]) * 0.5 + 2:.1f} {notch_y + 17:.1f} {near_sh[0] + 10:.1f} {clav_ny + 8:.1f} Z" '
            f'fill="{sh}" opacity="0.20" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{near_sh[0] + 6:.1f} {clav_ny:.1f} C{near_sh[0] + 30:.1f} {clav_ny + 8:.1f} {st_top[0] - 24:.1f} {notch_y + 5:.1f} {st_top[0] - 8:.1f} {notch_y:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.40" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{st_top[0] + 8:.1f} {notch_y:.1f} C{st_top[0] + 22:.1f} {notch_y + 4:.1f} {far_sh[0] - 22:.1f} {clav_fy + 6:.1f} {far_sh[0] - 4:.1f} {clav_fy:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.7" opacity="0.34" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{near_sh[0] + 16:.1f} {clav_ny - 2:.1f} Q{(near_sh[0] + st_top[0]) * 0.5 + 2:.1f} {notch_y + 1:.1f} {st_top[0] - 12:.1f} {notch_y - 3:.1f}" '
            f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="2.0" opacity="0.30" stroke-linecap="round"/>'
        )
        # Sculpted bust cel planes
        nb_x = sx - 36.0
        nb_y = 1076.0
        anat.append(
            f'<path d="M{nb_x - 32:.1f} {nb_y + 10:.1f} C{nb_x - 16:.1f} {nb_y + 38:.1f} {sx - 12:.1f} {nb_y + 36:.1f} {sx - 4:.1f} {nb_y + 10:.1f} '
            f'C{sx - 14:.1f} {nb_y + 44:.1f} {nb_x - 18:.1f} {nb_y + 46:.1f} {nb_x - 34:.1f} {nb_y + 20:.1f} Z" '
            f'fill="{sh}" opacity="0.32" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{nb_x - 32:.1f} {nb_y + 12:.1f} C{nb_x - 16:.1f} {nb_y + 38:.1f} {sx - 12:.1f} {nb_y + 36:.1f} {sx - 4:.1f} {nb_y + 12:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.4" opacity="0.48" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{sx + 10:.1f} {nb_y + 12:.1f} C{sx + 24:.1f} {nb_y + 34:.1f} {sx + 48:.1f} {nb_y + 32:.1f} {sx + 58:.1f} {nb_y + 10:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.2" opacity="0.44" stroke-linecap="round"/>'
        )
        anat.append(
            f'<ellipse cx="{nb_x + 4:.1f}" cy="{nb_y - 12:.1f}" rx="18" ry="12" fill="{SUN_HIGHLIGHT}" opacity="0.22" stroke="none"/>'
        )
        # Subtle ribcage-to-waist shading & inguinal hip-to-thigh root V-contour
        anat.append(
            f'<path d="M{st_mid[0]:.1f} {st_mid[1] + 24:.1f} Q{wc[0] + 4:.1f} {wc[1] - 18:.1f} {wc[0]:.1f} {wc[1] + 36:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.2" opacity="0.18" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{wc[0]:.1f} {wc[1] + 44:.1f} Q{wc[0] + 4:.1f} {wc[1] + 50:.1f} {wc[0]:.1f} {wc[1] + 54:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.8" opacity="0.36" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{ic[0] - 8:.1f} {ic[1] - 2:.1f} Q{ic[0] + 22:.1f} {ic[1] + 16:.1f} {wc[0] - 12:.1f} {ic[1] + 50:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.0" opacity="0.32" stroke-linecap="round"/>'
        )
    else:
        # Male / Archetype 3/4: natural upward-sweeping S-curved clavicles + suprasternal hollow +
        # sub-clavicular & sternal cel-shading planes + delto-pectoral shoulder-to-chest transition
        clav_op = 0.50 if (bt == "ascetic_lean" or sl > 0.3 or ln > 0.3 or elder) else 0.40
        notch_y = st_top[1] + 20.0
        clav_ny = near_sh[1] - 26.0
        clav_fy = far_sh[1] - 24.0

        # Suprasternal (jugular) hollow shadow
        anat.append(
            f'<path d="M{st_top[0] - 16:.1f} {notch_y - 5:.1f} Q{st_top[0]:.1f} {notch_y + 11:.1f} {st_top[0] + 15:.1f} {notch_y - 5:.1f} '
            f'Q{st_top[0]:.1f} {notch_y + 2:.1f} {st_top[0] - 16:.1f} {notch_y - 5:.1f} Z" '
            f'fill="{sh}" opacity="{clav_op * 0.58:.2f}" stroke="none"/>'
        )
        # Sub-clavicular cel-shading planes (warm volume beneath both clavicles, zero ruler-straight bar!)
        anat.append(
            f'<path d="M{near_sh[0] + 4:.1f} {clav_ny + 2:.1f} C{near_sh[0] + 32:.1f} {clav_ny + 10:.1f} {st_top[0] - 28:.1f} {notch_y + 8:.1f} {st_top[0] - 8:.1f} {notch_y + 2:.1f} '
            f'C{st_top[0] - 28:.1f} {notch_y + 16:.1f} {near_sh[0] + 34:.1f} {clav_ny + 22:.1f} {near_sh[0] + 8:.1f} {clav_ny + 10:.1f} Z" '
            f'fill="{sh}" opacity="{clav_op * 0.42:.2f}" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{st_top[0] + 8:.1f} {notch_y + 2:.1f} C{st_top[0] + 24:.1f} {notch_y + 7:.1f} {far_sh[0] - 24:.1f} {clav_fy + 8:.1f} {far_sh[0] - 2:.1f} {clav_fy + 2:.1f} '
            f'C{far_sh[0] - 24:.1f} {clav_fy + 16:.1f} {st_top[0] + 24:.1f} {notch_y + 15:.1f} {st_top[0] + 8:.1f} {notch_y + 8:.1f} Z" '
            f'fill="{sh}" opacity="{clav_op * 0.34:.2f}" stroke="none"/>'
        )
        # Near clavicle (natural upward S-sweep from notch to acromion)
        anat.append(
            f'<path d="M{near_sh[0] + 4:.1f} {clav_ny:.1f} C{near_sh[0] + 32:.1f} {clav_ny + 10:.1f} {st_top[0] - 28:.1f} {notch_y + 6:.1f} {st_top[0] - 8:.1f} {notch_y:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="3.2" opacity="{clav_op:.2f}" stroke-linecap="round"/>'
        )
        # Far clavicle (foreshortened natural upward bow)
        anat.append(
            f'<path d="M{st_top[0] + 8:.1f} {notch_y:.1f} C{st_top[0] + 24:.1f} {notch_y + 5:.1f} {far_sh[0] - 24:.1f} {clav_fy + 7:.1f} {far_sh[0] - 2:.1f} {clav_fy:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.9" opacity="{clav_op * 0.85:.2f}" stroke-linecap="round"/>'
        )
        # Warm cream clavicular ridge highlight
        anat.append(
            f'<path d="M{near_sh[0] + 16:.1f} {clav_ny - 3:.1f} Q{(near_sh[0] + st_top[0]) * 0.5 + 2:.1f} {notch_y + 1:.1f} {st_top[0] - 16:.1f} {notch_y - 3:.1f}" '
            f'fill="none" stroke="{SUN_HIGHLIGHT}" stroke-width="2.2" opacity="0.30" stroke-linecap="round"/>'
        )

        # Sternum / manubrium warm tapered cel-shading plane between pectorals
        py = 1082.0 + 7.0 * ky
        sternum_sh_d = (
            f"M{st_top[0] - 8:.1f} {notch_y + 8:.1f} "
            f"L{st_top[0] + 9:.1f} {notch_y + 8:.1f} "
            f"Q{sx + 7:.1f} {(notch_y + py) * 0.5:.1f} {sx + 6:.1f} {py - 4:.1f} "
            f"L{sx - 5:.1f} {py - 4:.1f} "
            f"Q{sx - 6:.1f} {(notch_y + py) * 0.5:.1f} {st_top[0] - 8:.1f} {notch_y + 8:.1f} Z"
        )
        anat.append(
            f'<path d="{sternum_sh_d}" fill="{sh}" opacity="{0.18 + 0.14 * sc:.2f}" stroke="none"/>'
        )

        # Delto-pectoral groove & rounded deltoid cap shading (blends shoulder seamlessly into chest!)
        anat.append(
            f'<path d="M{near_sh[0] + 2:.1f} {near_sh[1] + 4:.1f} Q{near_sh[0] + 18:.1f} {py - 28:.1f} {near_sh[0] + 14:.1f} {py - 4:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{2.8 + 1.2 * sc:.1f}" opacity="{0.26 + 0.20 * sc:.2f}" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{far_sh[0] - 2:.1f} {far_sh[1] + 4:.1f} Q{far_sh[0] - 14:.1f} {py - 28:.1f} {far_sh[0] - 12:.1f} {py - 6:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{2.4 + 1.0 * sc:.1f}" opacity="{0.22 + 0.16 * sc:.2f}" stroke-linecap="round"/>'
        )

        # Sculpted pectorals with warm cel-shading underside
        pec_op = _clamp(0.36 + 0.32 * sc - 0.14 * st - 0.12 * ln - 0.10 * ky, 0.22, 0.72)
        pec_w = 3.4 + 1.6 * sc
        anat.append(
            f'<path d="M{near_sh[0] + 14:.1f} {py - 6:.1f} Q{(near_sh[0] + sx) * 0.5 + 8:.1f} {py + 16 + 5 * sc:.1f} {sx - 4:.1f} {py - 4:.1f} '
            f'Q{(near_sh[0] + sx) * 0.5 + 6:.1f} {py + 26 + 6 * sc:.1f} {near_sh[0] + 12:.1f} {py + 6:.1f} Z" '
            f'fill="{sh}" opacity="{pec_op * 0.44:.2f}" stroke="none"/>'
        )
        anat.append(
            f'<path d="M{near_sh[0] + 12:.1f} {py - 4:.1f} Q{(near_sh[0] + sx) * 0.5 + 8:.1f} {py + 16 + 5 * sc:.1f} {sx - 4:.1f} {py - 4:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{pec_w:.1f}" opacity="{pec_op:.2f}" stroke-linecap="round"/>'
        )
        far_pec_end_x = min(fch_x - 8.0, sx + 70.0 + 14.0 * sc)
        anat.append(
            f'<path d="M{sx + 6:.1f} {py - 4:.1f} Q{(sx + far_pec_end_x) * 0.5:.1f} {py + 14 + 4 * sc:.1f} {far_pec_end_x:.1f} {py - 6:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{pec_w * 0.90:.1f}" opacity="{pec_op * 0.88:.2f}" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{sx + 1:.1f} {py - 38:.1f} Q{sx + 3:.1f} {py - 18:.1f} {sx + 1:.1f} {py - 2:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{2.5 + 1.2 * sc:.1f}" opacity="{pec_op * 0.64:.2f}" stroke-linecap="round"/>'
        )
        la_op = _clamp(0.20 + 0.26 * sc - 0.08 * st, 0.14, 0.48)
        anat.append(
            f'<path d="M{sx + 1:.1f} {py + 16:.1f} Q{wc[0] + 6:.1f} {wc[1] - 10:.1f} {wc[0] - 2:.1f} {wc[1] + 46:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{2.3 + 0.9 * sc:.1f}" opacity="{la_op:.2f}" stroke-linecap="round"/>'
        )
        anat.append(
            f'<path d="M{wc[0] - 2:.1f} {wc[1] + 42:.1f} Q{wc[0] + 4:.1f} {wc[1] + 48:.1f} {wc[0] - 1:.1f} {wc[1] + 52:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="2.8" opacity="0.38" stroke-linecap="round"/>'
        )
        # Smooth oblique & inguinal hip-to-thigh root transition
        ob_op = _clamp(0.26 + 0.24 * sc - 0.10 * st, 0.18, 0.50)
        anat.append(
            f'<path d="M{ic[0] - 8:.1f} {ic[1] - 8:.1f} Q{ic[0] + 24:.1f} {ic[1] + 16:.1f} {wc[0] - 10:.1f} {ic[1] + 52:.1f}" '
            f'fill="none" stroke="{sh}" stroke-width="{3.0 + 1.0 * sc:.1f}" opacity="{ob_op:.2f}" stroke-linecap="round"/>'
        )
        if bt == "royal_stout" or (st >= 0.45 and sc < 0.35):
            anat.append(
                f'<path d="M{wc[0] - 44:.1f} 1268 Q{wc[0] + 6:.1f} 1294 {fhi_x - 16:.1f} 1272" '
                f'fill="none" stroke="{sh}" stroke-width="3.2" opacity="{0.30 + 0.14 * st:.2f}" stroke-linecap="round"/>'
            )
            anat.append(
                f'<ellipse cx="{wc[0] + 14:.1f}" cy="1236" rx="34" ry="38" fill="{SUN_HIGHLIGHT}" opacity="0.20" stroke="none"/>'
            )

    crayon_grain = (
        f'<path d="M{nrb_x + 20:.1f} 1094 L{nrb_x + 42:.1f} 1086 '
        f'M{nwa_x + 12:.1f} 1134 L{nwa_x + 34:.1f} 1126 '
        f'M{nwa_x + 14:.1f} 1176 L{nwa_x + 34:.1f} 1168" '
        f'fill="none" stroke="{core_sh}" stroke-width="2.2" opacity="0.15" stroke-linecap="round"/>'
    )

    inner_svg = (
        f'<g clip-path="url(#{u}_tc)">'
        f'{"".join(layers)}'
        f'{"".join(anat)}'
        f'{crayon_grain}'
        f'</g>'
    )
    return defs, inner_svg


def build_side_torso_svg(
    uid: Optional[str] = None,
    gender: str = "male",
    age: str = "adult",
    skin: Any = "tan",
    build: Any = 1.0,
    muscle: float = 0.0,
    posture: float = 0.0,
    facing: int = 1,
    include_neck: bool = False,
    stroke_width: float = 7.5,
    body_type: Optional[str] = None,
    asura: bool = False,
    breath: float = 0.0,
    lean: float = 0.0,
    twist: float = 0.0,
) -> Dict[str, Any]:
    """Build a realistic 2.5D anatomical Side-Profile Human Torso supporting all 8 body archetypes."""
    u = str(uid) if uid else _next_uid("st")
    stroke_width = _clamp(stroke_width, 1.0, 20.0, 7.5)
    facing_val = -1 if _clamp(facing, -1.0, 1.0, 1.0) < 0 else 1
    sk = _resolve_skin(skin)
    pr = _compute_params(
        gender=gender, age=age, build=build, muscle=muscle, posture=posture,
        body_type=body_type, asura=asura, breath=breath, lean=lean, twist=twist,
    )
    geom = _side_geometry(pr, include_neck=include_neck)
    defs, inner_svg = _build_side_anatomy_layers(u, pr, geom, sk, include_neck=include_neck)

    body = (
        f'<use href="#{u}_tp" xlink:href="#{u}_tp" fill="url(#{u}_tsk)" stroke="none"/>'
        f'{inner_svg}'
        f'<path d="{geom["torso_outline_d"]}" fill="none" stroke="{OUT}" '
        f'stroke-width="{stroke_width:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    if facing_val < 0:
        svg = f'<g class="side-body-torso" transform="translate(1080 0) scale(-1 1)">{body}</g>'
    else:
        svg = f'<g class="side-body-torso">{body}</g>'

    return {
        "uid": u,
        "view": "side",
        "body_type": pr["body_type"],
        "defs": defs,
        "svg": svg,
        "clip_id": f"{u}_tc",
        "torso_fill_d": geom["torso_fill_d"],
        "torso_outline_d": geom["torso_outline_d"],
        "anchors": geom["anchors"],
        "params": pr,
    }


def build_tq_torso_svg(
    uid: Optional[str] = None,
    gender: str = "male",
    age: str = "adult",
    skin: Any = "tan",
    build: Any = 1.0,
    muscle: float = 0.0,
    posture: float = 0.0,
    facing: int = 1,
    include_neck: bool = False,
    stroke_width: float = 7.5,
    body_type: Optional[str] = None,
    asura: bool = False,
    breath: float = 0.0,
    lean: float = 0.0,
    twist: float = 0.0,
) -> Dict[str, Any]:
    """Build a realistic foreshortened 3/4 Human Torso supporting all 8 body archetypes."""
    u = str(uid) if uid else _next_uid("tq")
    stroke_width = _clamp(stroke_width, 1.0, 20.0, 7.5)
    facing_val = -1 if _clamp(facing, -1.0, 1.0, 1.0) < 0 else 1
    sk = _resolve_skin(skin)
    pr = _compute_params(
        gender=gender, age=age, build=build, muscle=muscle, posture=posture,
        body_type=body_type, asura=asura, breath=breath, lean=lean, twist=twist,
    )
    geom = _tq_geometry(pr, include_neck=include_neck)
    defs, inner_svg = _build_tq_anatomy_layers(u, pr, geom, sk, include_neck=include_neck)

    body = (
        f'<use href="#{u}_tp" xlink:href="#{u}_tp" fill="url(#{u}_tsk)" stroke="none"/>'
        f'{inner_svg}'
        f'<path d="{geom["torso_outline_d"]}" fill="none" stroke="{OUT}" '
        f'stroke-width="{stroke_width:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    if facing_val < 0:
        svg = f'<g class="tq-body-torso" transform="translate(1080 0) scale(-1 1)">{body}</g>'
    else:
        svg = f'<g class="tq-body-torso">{body}</g>'

    return {
        "uid": u,
        "view": "three_quarter",
        "body_type": pr["body_type"],
        "defs": defs,
        "svg": svg,
        "clip_id": f"{u}_tc",
        "torso_fill_d": geom["torso_fill_d"],
        "torso_outline_d": geom["torso_outline_d"],
        "anchors": geom["anchors"],
        "params": pr,
    }


def build_torso_svg(view: str = "side", **kwargs: Any) -> Dict[str, Any]:
    """Unified dispatcher for Side (`view='side'`) and 3/4 (`view='three_quarter'|'3/4'|'3q'|'tq'`) torsos."""
    v = normalize_view(view, default="side", strict=False)
    if v == "three_quarter":
        return build_tq_torso_svg(**kwargs)
    return build_side_torso_svg(**kwargs)


def render_side_torso_preset(
    preset: str = "heroic",
    view: str = "side",
    skin: Any = "tan",
    include_neck: bool = True,
    facing: int = 1,
    breath: float = 0.0,
    lean: float = 0.0,
    twist: float = 0.0,
    stroke_width: float = 7.5,
    uid: Optional[str] = None,
    strict: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """One-line ergonomic preset renderer with forgiving body_type & view normalization.

    Example:
        res = render_side_torso_preset("divine", view="3/4", skin="blue", breath=0.4)
    """
    bt = normalize_body_type(preset, default="athletic_hero", strict=strict)
    v = normalize_view(view, default="side", strict=strict)
    spec = BODY_TYPE_SPECS[bt]
    gender = kwargs.pop("gender", spec.get("default_gender", "male"))
    age = kwargs.pop("age", spec.get("default_age", "adult"))
    res = build_torso_svg(
        view=v,
        uid=uid,
        gender=gender,
        age=age,
        skin=skin,
        facing=facing,
        include_neck=include_neck,
        stroke_width=stroke_width,
        body_type=bt,
        breath=breath,
        lean=lean,
        twist=twist,
        **kwargs,
    )
    res["preset"] = bt
    res["normalized_body_type"] = bt
    res["normalized_view"] = v
    return res


def get_torso_anchors(
    view: str = "side",
    gender: str = "male",
    age: str = "adult",
    build: Any = 1.0,
    muscle: float = 0.0,
    posture: float = 0.0,
    body_type: Optional[str] = None,
    asura: bool = False,
    breath: float = 0.0,
    lean: float = 0.0,
    twist: float = 0.0,
) -> Dict[str, Tuple[float, float]]:
    """Return exact computed anatomical joint & landmark anchors for rig attachment."""
    pr = _compute_params(
        gender=gender, age=age, build=build, muscle=muscle, posture=posture,
        body_type=body_type, asura=asura, breath=breath, lean=lean, twist=twist,
    )
    v = normalize_view(view, default="side", strict=False)
    geom = _tq_geometry(pr) if v == "three_quarter" else _side_geometry(pr)
    return geom["anchors"]


# =============================================================================
# STUDIO ANATOMY SHOWCASE RENDERER (Visual QA via cairosvg + PIL)
# =============================================================================

SHOWCASE_ARCHETYPES: List[Dict[str, Any]] = [
    {
        "label": "Athletic Hero",
        "subtitle": "body_type=athletic_hero",
        "body_type": "athletic_hero",
        "gender": "male",
        "age": "adult",
        "skin": "tan",
        "build": 1.04,
        "muscle": 0.80,
        "posture": 0.15,
        "wrap_color": "#c84638",
    },
    {
        "label": "Asura Heavy",
        "subtitle": "body_type=asura_heavy",
        "body_type": "asura_heavy",
        "gender": "male",
        "age": "adult",
        "skin": "dark",
        "build": 1.26,
        "muscle": 0.95,
        "posture": -0.10,
        "wrap_color": "#6e2932",
    },
    {
        "label": "Devi Graceful",
        "subtitle": "body_type=devi_graceful",
        "body_type": "devi_graceful",
        "gender": "female",
        "age": "adult",
        "skin": "fair",
        "build": 0.94,
        "muscle": 0.05,
        "posture": 0.14,
        "wrap_color": "#b83b5e",
    },
    {
        "label": "Ascetic Lean",
        "subtitle": "body_type=ascetic_lean",
        "body_type": "ascetic_lean",
        "gender": "male",
        "age": "elder",
        "skin": "tan",
        "build": 0.82,
        "muscle": -0.50,
        "posture": -0.14,
        "wrap_color": "#d98236",
    },
    {
        "label": "Royal Stout",
        "subtitle": "body_type=royal_stout",
        "body_type": "royal_stout",
        "gender": "male",
        "age": "adult",
        "skin": "brown",
        "build": 1.24,
        "muscle": 0.05,
        "posture": 0.06,
        "wrap_color": "#7b3f61",
    },
    {
        "label": "Youth Slim",
        "subtitle": "body_type=youth_slim",
        "body_type": "youth_slim",
        "gender": "male",
        "age": "adult",
        "skin": "blue",
        "build": 0.86,
        "muscle": -0.15,
        "posture": 0.08,
        "wrap_color": "#e09f3e",
    },
]


def _showcase_context_overlay(
    view: str,
    arch: Dict[str, Any],
    anc: Dict[str, Tuple[float, float]],
    clip_id: str,
) -> str:
    """Clean anatomical context: proportioned ghosted head & draped dhoti-waist skirt aligned to hip anchors."""
    top_fx, top_fy = anc["neck_top_front"]
    top_bx, top_by = anc["neck_top_back"]
    bot_fx, bot_y = anc["bot_front"]
    bot_bx, _ = anc["bot_back"]
    is_child = arch.get("age") == "child"
    is_female = arch.get("gender") == "female"
    wrap_col = arch.get("wrap_color", "#c84638")
    wrap_sh = _blend_hex(wrap_col, SHADOW_PLUM, 0.34)

    h_cx = (top_fx + top_bx) * 0.5 + (14.0 if view == "side" else 8.0)
    h_cy = top_by - (50.0 if is_child else 58.0)
    h_rx = 54.0 if is_child else (52.0 if is_female else 56.0)
    h_ry = 62.0 if is_child else (66.0 if is_female else 70.0)

    head_ghost = (
        f'<g opacity="0.30">'
        f'<ellipse cx="{h_cx:.1f}" cy="{h_cy:.1f}" rx="{h_rx:.1f}" ry="{h_ry:.1f}" '
        f'fill="#e8d6b8" stroke="{WARM_MUTED}" stroke-width="4.2" stroke-dasharray="8 6"/>'
        f'</g>'
    )

    belt_y = 1310.0 if is_child else 1308.0
    hem_y = 1384.0
    stout_pad = max(0.0, (_parse_build(arch.get("build", 1.0)) - 1.0) / 0.25) * 6.0
    left_x = bot_bx - 8.0
    right_x = bot_fx + 8.0 + stout_pad
    mid_x = (left_x + right_x) * 0.5
    skirt_d = (
        f"M{left_x:.1f} {belt_y:.1f} "
        f"Q{mid_x:.1f} {belt_y + 18:.1f} {right_x:.1f} {belt_y:.1f} "
        f"L{right_x + 4:.1f} {hem_y:.1f} "
        f"Q{mid_x:.1f} {hem_y + 12:.1f} {left_x - 4:.1f} {hem_y:.1f} Z"
    )
    waist_wrap = (
        f'<g>'
        f'<path d="{skirt_d}" fill="{wrap_col}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M{left_x:.1f} {belt_y:.1f} Q{left_x + 36:.1f} {belt_y + 10:.1f} {left_x + 44:.1f} {belt_y + 12:.1f} '
        f'L{left_x + 38:.1f} {hem_y + 4:.1f} L{left_x - 4:.1f} {hem_y:.1f} Z" fill="{wrap_sh}" opacity="0.34" stroke="none"/>'
        f'<path d="M{left_x + 2:.1f} {belt_y + 2:.1f} Q{mid_x:.1f} {belt_y + 20:.1f} {right_x - 2:.1f} {belt_y + 2:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="9.5" stroke-linecap="round"/>'
        f'<path d="M{left_x + 2:.1f} {belt_y + 2:.1f} Q{mid_x:.1f} {belt_y + 20:.1f} {right_x - 2:.1f} {belt_y + 2:.1f}" '
        f'fill="none" stroke="{OUT}" stroke-width="4.0" stroke-linecap="round"/>'
        f'</g>'
    )

    nsh = anc["near_shoulder"]
    ic = anc["iliac_crest"]
    markers = (
        f'<g opacity="0.62">'
        f'<circle cx="{nsh[0]:.1f}" cy="{nsh[1]:.1f}" r="5.5" fill="{GOLD}" stroke="{STROKE_INK}" stroke-width="2.5"/>'
        f'<circle cx="{ic[0]:.1f}" cy="{ic[1]:.1f}" r="4.8" fill="#d9825b" stroke="{STROKE_INK}" stroke-width="2.2"/>'
        f'</g>'
    )
    return head_ghost + waist_wrap + markers


def build_anatomy_showcase_svg(show_anchors: bool = True) -> str:
    """Build the full 2x6 Side R & 3/4 R Body Anatomy Showcase SVG."""
    W, H = 2520, 1540
    margin_x = 52
    col_gap = 26
    n_cols = len(SHOWCASE_ARCHETYPES)
    card_w = (W - 2 * margin_x - (n_cols - 1) * col_gap) / n_cols
    card_h = 630
    row_ys = [150, 835]

    all_defs: List[str] = [
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="3" seed="7" result="noise"/>'
        '<feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>'
        '</filter>',
        f'<linearGradient id="bg_parch" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f9f0dc"/>'
        f'<stop offset="100%" stop-color="{WARM_PARCHMENT}"/></linearGradient>',
    ]

    cards_svg: List[str] = []
    row_titles = [
        ("SIDE PROFILE (SIDE R) — DISTINCT BODY ARCHETYPES (2.5D WARM CRAYON v99.0.0)", "side"),
        ("THREE-QUARTER VIEW (3/4 R) — DISTINCT BODY ARCHETYPES", "three_quarter"),
    ]

    for r_idx, (r_title, view_name) in enumerate(row_titles):
        ry = row_ys[r_idx]
        cards_svg.append(
            f'<text x="{margin_x}" y="{ry - 16}" font-family="Georgia, serif" font-size="22" '
            f'font-weight="bold" fill="{WARM_TEXT}" letter-spacing="0.8">{r_title}</text>'
        )
        for c_idx, arch in enumerate(SHOWCASE_ARCHETYPES):
            cx = margin_x + c_idx * (card_w + col_gap)
            uid = f"sh_{r_idx}_{c_idx}"
            res = build_torso_svg(
                view=view_name,
                uid=uid,
                gender=arch["gender"],
                age=arch["age"],
                skin=arch["skin"],
                build=arch["build"],
                muscle=arch["muscle"],
                posture=arch["posture"],
                body_type=arch["body_type"],
                facing=1,
                include_neck=True,
                stroke_width=7.5,
            )
            all_defs.extend(res["defs"])

            cards_svg.append(
                f'<rect x="{cx:.1f}" y="{ry:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="18" '
                f'fill="{WARM_CARD_BG}" stroke="{WARM_BORDER}" stroke-width="2.5"/>'
            )

            fig_scale = 0.75
            fig_cx = cx + card_w * 0.50
            fig_cy = ry + 365.0
            cards_svg.append(
                f'<line x1="{fig_cx:.1f}" y1="{ry + 72:.1f}" x2="{fig_cx:.1f}" y2="{ry + card_h - 62:.1f}" '
                f'stroke="{WARM_BORDER}" stroke-width="1.6" stroke-dasharray="6 6" opacity="0.45"/>'
            )
            for gy_des in (954.0, 1072.0, 1188.0, 1308.0):
                gy = fig_cy + (gy_des - 1140.0) * fig_scale
                cards_svg.append(
                    f'<line x1="{cx + 22:.1f}" y1="{gy:.1f}" x2="{cx + card_w - 22:.1f}" y2="{gy:.1f}" '
                    f'stroke="{WARM_BORDER}" stroke-width="1.1" opacity="0.24"/>'
                )

            ctx_svg = _showcase_context_overlay(view_name, arch, res["anchors"], res["clip_id"]) if show_anchors else ""
            cards_svg.append(
                f'<g transform="translate({fig_cx:.1f} {fig_cy:.1f}) scale({fig_scale:.3f}) translate(-540 -1140)" '
                f'filter="url(#crayon)">'
                f'{res["svg"]}{ctx_svg}</g>'
            )
            cards_svg.append(
                f'<text x="{cx + card_w * 0.5:.1f}" y="{ry + 36:.1f}" text-anchor="middle" '
                f'font-family="Georgia, serif" font-size="22" font-weight="bold" fill="{WARM_TEXT}">{arch["label"]}</text>'
            )
            cards_svg.append(
                f'<text x="{cx + card_w * 0.5:.1f}" y="{ry + card_h - 20:.1f}" text-anchor="middle" '
                f'font-family="DejaVu Sans, sans-serif" font-size="14" fill="{WARM_MUTED}">{arch["subtitle"]}</text>'
            )

    header = (
        f'<rect x="0" y="0" width="{W}" height="96" fill="{OUT}"/>'
        f'<text x="{margin_x}" y="60" font-family="Georgia, serif" font-size="34" font-weight="bold" fill="{WARM_PARCHMENT}">'
        f'SIDE &amp; 3/4 HUMAN BODY ANATOMY — v99.0.0 LIFELIKE SILHOUETTES</text>'
        f'<text x="{W - margin_x}" y="58" text-anchor="end" font-family="DejaVu Sans, sans-serif" '
        f'font-size="18" fill="{GOLD}">side_body_anatomy.py · Warm Crayon 10/10</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<defs>{"".join(all_defs)}</defs>'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#bg_parch)"/>'
        f'{header}'
        f'{"".join(cards_svg)}'
        f'</svg>'
    )
