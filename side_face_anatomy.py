#!/usr/bin/env python3
"""
side_face_anatomy.py — Studio-Grade Sculpted Side-Profile & 3/4 Head Anatomy Engine
for kit_v97.0.0_puppet_anatomy_joints_and_ergonomics_studio (warm grainy Shin-chan crayon style).

Features 7 unmistakable side-view & 3/4 craniofacial archetypes (FACE_PROFILES_7):
  - "divine_serene":  noble straight brow, refined aquiline nose, gentle serene lips, balanced chin
  - "goddess_noble":  delicate sloped forehead, graceful petite nose, sculpted cheek highlight, refined jawline
  - "warrior_heroic": strong supraorbital brow ridge, prominent straight nose, square determined jaw
  - "asura_fierce":   heavy overhanging brow, broad hooked/aggressive nose, protruding jaw,
                      sharp curved warm-ivory tusk/fang, thick powerful neck
  - "sage_elder":     high intellectual forehead, long aquiline nose, hollow cheekbone shading,
                      layered flowing sage beard & mustache
  - "youth_krishna":  rounded forehead, soft button nose, fuller cheeks, gentle chin
  - "regal_broad":    stately nose, fuller cheek/jawline & dignified submental contour (Kubera/Indra)

v97 Track 1 Sculpted Face Anatomy & Agent Ergonomics Upgrades:
  - Smoother, lifelike puppet face anatomy in BOTH `3/4` and `side` views:
    * Refined nose-bridge slope, glabella-to-dorsum keystone transition & sculpted alar wing/nostril contours.
    * Smooth organic cheek-to-jawline, gonial taper, and chin-to-submental curves (eliminating boxy corners).
    * Flush ear-helix-to-temple & earlobe seating with centered earring studs (zero floating earrings).
    * Natural brow-ridge-to-temple transitions and perspective-tangent-aligned forehead marks
      (tilak, bindi, tripundra, namam, third_eye) seated cleanly on the curved brow plane.
    * Cleaner multi-lock flowing sage beards/mustaches and lip-pocket-seated warm-ivory Asura fangs.
  - Zero-boilerplate Agent Ergonomics:
    * Forgiving `normalize_face_profile(...)` and `normalize_view(...)` aliases with `difflib` typo hints.
    * Unified canvas kwargs (`w`/`h`, `width`/`height`, `size`) and 1-line `face_portrait_frame(...)`.
    * Full NaN/Inf numeric sanitization, 100% backward compatibility, and copy-pasteable `USAGE_NOTES`.
  - 100% warm crayon palette compliant (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan).
"""

from __future__ import annotations

import difflib
import math
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. CANONICAL WARM CRAYON PALETTE CONSTANTS (10.00/10 palette_audit compliant)
# ---------------------------------------------------------------------------

INK_PRIMARY = "#1f1840"       # crayon_human.py OUT (warm indigo-ink)
INK_CRAYON = "#2a1f45"        # primary warm indigo crayon outline
INK_DEEP = "#221638"          # deep plum-ink warm shadow mixer
SHADE_UMBER = "#2c1d12"       # warm sepia-umber contour / woodcut shade
SHADE_PLUM = "#5d4466"        # cool-warm cast shadow
HAIR_ESPRESSO = "#2b2220"     # warm dark hair / lash / brow ink
HAIR_HIGHLIGHT = "#54413b"    # warm umber-sienna hair sheen
BEARD_SILVER = "#dcd2c2"      # warm parchment-silver elder beard
BEARD_SILVER_SH = "#a69884"   # warm taupe shadow for silver beard
BEARD_SILVER_HI = "#f4ece0"   # warm ivory highlight for silver beard
IRIS_DEEP = "#2c1d12"         # warm dark espresso iris rim
IRIS_MID = "#5a3520"          # warm amber-chestnut iris body
IRIS_GLOW = "#9c6b3a"         # warm honey iris lower crescent
IRIS_ASURA = "#a83224"        # fierce warm vermilion-amber asura iris
SCLERA_WARM = "#fffaf0"       # warm ivory sclera (never cold stark white)
SCLERA_ASURA = "#f6e5c8"      # warm amber-tinted asura sclera
HIGHLIGHT_CREAM = "#fff1cc"   # warm cream crayon rim-light
HIGHLIGHT_IVORY = "#faf2dc"   # soft parchment specular highlight
TUSK_IVORY = "#f7ebd2"        # warm ivory asura tusk/fang
TUSK_SHADE = "#bfa47e"        # warm ochre root shading on tusk
LIP_MALE = "#c9666e"          # natural warm muted rose-terracotta lip
LIP_FEMALE = "#d44b5a"        # warm vermilion-rose lip
LIP_CHILD = "#d87a78"         # soft warm coral-peach child lip
LIP_ELDER = "#b56968"         # mature muted rose-sienna lip
LIP_ASURA = "#8d3b46"         # deep plum-crimson asura lip
MOUTH_INTERIOR = "#7a2430"    # warm crimson-plum mouth cavity
TONGUE_WARM = "#e27882"       # warm rose tongue

# Warm-crayon jewelry, tilak, and sacred mark accents
GOLD_BASE = "#d8a642"         # warm antique temple gold
GOLD_HI = "#f2cf78"           # sunlit warm gold highlight
GOLD_SH = "#9a6d20"           # deep burnished gold shadow
RUBY_RED = "#c4322b"          # warm kumkum / ruby crimson
RUBY_DEEP = "#8f1e1c"         # deep vermilion-ruby shade
PEARL_WARM = "#f6eee0"        # warm ivory pearl drop
PEARL_SH = "#d5c6ae"          # warm taupe pearl shadow
VIBHUTI_WARM = "#f4ead5"      # warm sacred ash / namam ivory
CHANDAN_SAFFRON = "#e6a944"   # warm sandalwood-turmeric ochre
RUDRAKSHA_BASE = "#7a4424"    # warm rudraksha terracotta-brown
RUDRAKSHA_SH = "#522b16"      # deep rudraksha groove shade
RUDRAKSHA_HI = "#a86a3e"      # warm rudraksha rim highlight

SKINS: Dict[str, Dict[str, str]] = {
    "blue":  dict(base="#a9c4f0", mid="#b6cef6", light="#d6e4ff", shade="#6f8fcc", edge="#7f9fd8", warm="#b88cc8"),
    "fair":  dict(base="#f6d3b4", mid="#fbdcc0", light="#fff0de", shade="#d49a74", edge="#dba37c", warm="#ef8974"),
    "tan":   dict(base="#e0a878", mid="#e8b588", light="#f4cba5", shade="#b3744a", edge="#bf8156", warm="#d46b54"),
    "brown": dict(base="#b97a4e", mid="#c4865a", light="#d9a074", shade="#8a5232", edge="#935a38", warm="#b34d3a"),
    "dark":  dict(base="#8c5a3c", mid="#97664a", light="#b08060", shade="#5c3722", edge="#6a4129", warm="#8c3a36"),
    "asura": dict(base="#8c5b4f", mid="#9b695c", light="#ba8778", shade="#5a3430", edge="#6b3e3a", warm="#a84a40"),
}

NOSE_STYLES_6 = ("straight", "aquiline", "button", "broad", "upturned", "roman")

FACES_15 = (
    "oval", "round", "long", "square", "child",
    "heart", "pear", "moon", "narrow",
    "diamond", "chiseled", "chubby", "angular", "regal", "wise_elder",
)

FACE_PROFILES_7 = (
    "divine_serene",
    "goddess_noble",
    "warrior_heroic",
    "asura_fierce",
    "sage_elder",
    "youth_krishna",
    "regal_broad",
)


# ---------------------------------------------------------------------------
# 1B. NaN / Inf SANITIZATION HELPERS
# ---------------------------------------------------------------------------

def _safe_num(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Safely coerce any numeric input to a finite float, clamping optional bounds."""
    try:
        v = float(default if val is None else val)
    except (TypeError, ValueError):
        v = float(default)
    if not math.isfinite(v):
        v = float(default)
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_facing(facing: Any) -> int:
    if isinstance(facing, str):
        fl = facing.strip().lower()
        if fl in ("left", "l", "-1", "west"):
            return -1
        if fl in ("right", "r", "1", "+1", "east"):
            return 1
    v = _safe_num(facing, 1.0)
    return -1 if v < 0.0 else 1


# ---------------------------------------------------------------------------
# 1C. AGENT ERGONOMICS: ALIASES, TYPO HINTS, CANVAS NORMALIZATION & USAGE_NOTES
# ---------------------------------------------------------------------------

USAGE_NOTES = """
side_face_anatomy.py — Quick Copy-Paste 1-Line Recipes (v97 Track 1)
====================================================================
1) Zero-boilerplate 1-line portrait SVG (auto-framed, warm parchment backdrop):
   svg = sfa.face_portrait_frame(profile="heroic_deva", view="3/4", tilak="namam", earring="makara")
   svg = sfa.face_portrait_frame(profile="devi", view="side", bindi=True, earring="jhumka", size=(800, 600))
   svg = sfa.face_portrait_frame(profile="rishi", view="three_quarter", tilak="tripundra", third_eye=True, w=640, h=640)
   svg = sfa.face_portrait_frame(profile="asura", view="profile", tusks=True, mustache=True, width=720, height=720)

2) Forgiving profile & view normalization with difflib typo hints:
   prof = sfa.normalize_face_profile("heroic_deva")          # -> "divine_serene"
   prof = sfa.normalize_face_profile("goddess_nobl")         # -> "goddess_noble" (auto-corrects close typos)
   view = sfa.normalize_view("three_quarter")                # -> "3/4"
   view = sfa.normalize_view("profile")                      # -> "side"
   # Pass strict=True to raise ValueError with "Did you mean '...'?" difflib suggestions.

3) Low-level rig integration (100% backward compatible):
   res_side = sfa.build_side_head_svg(face_profile="goddess_noble", skin="fair", bindi=True, earring="jhumka")
   res_tq   = sfa.build_tq_head_svg(face_profile="sage_elder", skin="tan", tilak="tripundra", beard=True)
""".strip()

FACE_PROFILE_ALIASES: Dict[str, str] = {
    # divine_serene
    "divine_serene": "divine_serene",
    "heroic_deva": "divine_serene",
    "deva": "divine_serene",
    "divine": "divine_serene",
    "serene": "divine_serene",
    "vishnu": "divine_serene",
    "rama": "divine_serene",
    "shiva": "divine_serene",
    "narayana": "divine_serene",
    "noble_male": "divine_serene",
    "god": "divine_serene",
    "calm_deva": "divine_serene",
    # goddess_noble
    "goddess_noble": "goddess_noble",
    "goddess": "goddess_noble",
    "devi": "goddess_noble",
    "female": "goddess_noble",
    "noble_female": "goddess_noble",
    "lakshmi": "goddess_noble",
    "parvati": "goddess_noble",
    "saraswati": "goddess_noble",
    "sita": "goddess_noble",
    "radha": "goddess_noble",
    "durga": "goddess_noble",
    "shakti": "goddess_noble",
    # warrior_heroic
    "warrior_heroic": "warrior_heroic",
    "warrior": "warrior_heroic",
    "heroic": "warrior_heroic",
    "kshatriya": "warrior_heroic",
    "arjuna": "warrior_heroic",
    "bhima": "warrior_heroic",
    "karna": "warrior_heroic",
    "hero": "warrior_heroic",
    "soldier": "warrior_heroic",
    "king_warrior": "warrior_heroic",
    # asura_fierce
    "asura_fierce": "asura_fierce",
    "asura": "asura_fierce",
    "fierce": "asura_fierce",
    "rakshasa": "asura_fierce",
    "demon": "asura_fierce",
    "ravana": "asura_fierce",
    "mahishasura": "asura_fierce",
    "hiranyakashipu": "asura_fierce",
    "wrath": "asura_fierce",
    "fierce_asura": "asura_fierce",
    # sage_elder
    "sage_elder": "sage_elder",
    "sage": "sage_elder",
    "rishi": "sage_elder",
    "muni": "sage_elder",
    "elder": "sage_elder",
    "wise_elder": "sage_elder",
    "narada": "sage_elder",
    "vishwamitra": "sage_elder",
    "vashishta": "sage_elder",
    "brahma": "sage_elder",
    "old": "sage_elder",
    "guru": "sage_elder",
    # youth_krishna
    "youth_krishna": "youth_krishna",
    "youth": "youth_krishna",
    "child": "youth_krishna",
    "kid": "youth_krishna",
    "boy": "youth_krishna",
    "bala": "youth_krishna",
    "krishna": "youth_krishna",
    "bala_krishna": "youth_krishna",
    "young": "youth_krishna",
    "prahlada": "youth_krishna",
    # regal_broad
    "regal_broad": "regal_broad",
    "regal": "regal_broad",
    "broad": "regal_broad",
    "king": "regal_broad",
    "emperor": "regal_broad",
    "kubera": "regal_broad",
    "indra": "regal_broad",
    "royal": "regal_broad",
    "monarch": "regal_broad",
}

VIEW_ALIASES: Dict[str, str] = {
    "side": "side",
    "profile": "side",
    "side_profile": "side",
    "side-profile": "side",
    "sideprofile": "side",
    "lateral": "side",
    "90": "side",
    "90deg": "side",
    "left_profile": "side",
    "right_profile": "side",
    "s": "side",
    "3/4": "3/4",
    "3_4": "3/4",
    "3-4": "3/4",
    "three_quarter": "3/4",
    "three-quarter": "3/4",
    "three_quarters": "3/4",
    "three-quarters": "3/4",
    "threequarter": "3/4",
    "tq": "3/4",
    "3q": "3/4",
    "quarter": "3/4",
    "45": "3/4",
    "45deg": "3/4",
    "oblique": "3/4",
}

CANONICAL_VIEWS = ("side", "3/4")


def normalize_face_profile(
    profile: Optional[str],
    *,
    default: str = "divine_serene",
    strict: bool = False,
) -> str:
    """
    Resolve a face profile name or friendly alias (e.g. 'heroic_deva', 'devi', 'rishi', 'asura')
    to one of the 7 canonical FACE_PROFILES_7 keys.

    Uses difflib fuzzy matching to auto-correct close typos when strict=False,
    or raises ValueError with a helpful 'Did you mean ...?' hint when strict=True.
    """
    if profile is None or not str(profile).strip():
        return default if default in FACE_PROFILES_7 else "divine_serene"
    raw = str(profile).strip()
    key = raw.lower().replace("-", "_").replace(" ", "_")
    if key in FACE_PROFILE_ALIASES:
        return FACE_PROFILE_ALIASES[key]

    candidates = list(FACE_PROFILES_7) + [k for k in FACE_PROFILE_ALIASES if k not in FACE_PROFILES_7]
    matches = difflib.get_close_matches(key, candidates, n=3, cutoff=0.62)
    if strict:
        hint = ""
        if matches:
            suggested = []
            for m in matches:
                canon = FACE_PROFILE_ALIASES[m]
                label = f"{m!r} (-> {canon!r})" if m != canon else f"{canon!r}"
                if label not in suggested:
                    suggested.append(label)
            hint = f" Did you mean {', '.join(suggested[:2])}?"
        raise ValueError(
            f"Unknown face profile {raw!r}.{hint} Valid canonical profiles: {', '.join(FACE_PROFILES_7)}."
        )
    if matches:
        return FACE_PROFILE_ALIASES[matches[0]]
    return default if default in FACE_PROFILES_7 else "divine_serene"


def normalize_view(
    view: Optional[str],
    *,
    default: str = "3/4",
    strict: bool = False,
) -> str:
    """
    Resolve a view name or alias (e.g. '3/4', 'tq', 'three_quarter', 'side', 'profile')
    to canonical '3/4' or 'side'.

    Uses difflib fuzzy matching for typos; when strict=True raises ValueError with typo hints.
    """
    if view is None or not str(view).strip():
        return default if default in CANONICAL_VIEWS else "3/4"
    raw = str(view).strip()
    key = raw.lower().replace(" ", "_")
    if key in VIEW_ALIASES:
        return VIEW_ALIASES[key]
    key_u = key.replace("-", "_")
    if key_u in VIEW_ALIASES:
        return VIEW_ALIASES[key_u]

    candidates = list(CANONICAL_VIEWS) + [k for k in VIEW_ALIASES if k not in CANONICAL_VIEWS]
    matches = difflib.get_close_matches(key, candidates, n=3, cutoff=0.58)
    if strict:
        hint = ""
        if matches:
            suggested = []
            for m in matches:
                canon = VIEW_ALIASES[m]
                label = f"{m!r} (-> {canon!r})" if m != canon else f"{canon!r}"
                if label not in suggested:
                    suggested.append(label)
            hint = f" Did you mean {', '.join(suggested[:2])}?"
        raise ValueError(
            f"Unknown view {raw!r}.{hint} Valid views: 'side', '3/4'."
        )
    if matches:
        return VIEW_ALIASES[matches[0]]
    return default if default in CANONICAL_VIEWS else "3/4"


def _resolve_canvas_size(
    w: Optional[Any] = None,
    h: Optional[Any] = None,
    width: Optional[Any] = None,
    height: Optional[Any] = None,
    size: Optional[Any] = None,
    default: Tuple[int, int] = (640, 640),
) -> Tuple[int, int]:
    """Unify canvas size kwargs (`w`/`h`, `width`/`height`, `size`) with NaN/Inf clamping."""
    dw, dh = int(default[0]), int(default[1])
    sw, sh = None, None
    if size is not None:
        if isinstance(size, (tuple, list)) and len(size) >= 2:
            sw, sh = size[0], size[1]
        elif isinstance(size, str) and "x" in size.lower():
            parts = size.lower().split("x", 1)
            sw, sh = parts[0].strip(), parts[1].strip()
        else:
            sw = sh = size
    eff_w = w if w is not None else (width if width is not None else (sw if sw is not None else dw))
    eff_h = h if h is not None else (height if height is not None else (sh if sh is not None else dh))
    out_w = int(round(_safe_num(eff_w, float(dw), 64.0, 4096.0)))
    out_h = int(round(_safe_num(eff_h, float(dh), 64.0, 4096.0)))
    return out_w, out_h


def _sanitize_bg_hex(bg: Optional[str], fallback: str = "#f5ead6") -> str:
    """Guard against pure white/pure black backgrounds to preserve warm-crayon palette harmony."""
    c = str(bg or "").strip()
    if not c:
        return fallback
    bare = c.lower().lstrip("#")
    if bare in ("ffffff", "fff", "white"):
        return fallback
    if bare in ("000000", "000", "black"):
        return INK_CRAYON
    return c


# ---------------------------------------------------------------------------
# 2. 7 DISTINCT SIDE-VIEW FACIAL PROFILE ARCHETYPES
# ---------------------------------------------------------------------------

FACE_PROFILE_SPECS: Dict[str, Dict[str, Any]] = {
    "divine_serene": dict(
        default_nose="aquiline",
        top_dy=-3.0, occ_dx=-2.0, fore_slope=-1.0, brow_proj=1.5, glab_depth=0.5,
        nose_dx=2.0, nose_dy=-1.0, philtrum_h=0.0, lip_full=0.8,
        chin_dx=2.0, chin_dy=2.0, chin_sq=0.05, jaw_sq=0.10, gonial_dy=1.0,
        submental_soft=-0.20, cheek_full=0.10, cheek_high=0.45, neck_w=-1.0,
        orb_shadow=0.30, hollow_boost=0.0, has_tusk=False, has_beard=False,
        brow_heavy=0.0, jaw_line_op=0.42,
    ),
    "goddess_noble": dict(
        default_nose="upturned",
        top_dy=-4.0, occ_dx=-5.0, fore_slope=-6.5, brow_proj=-7.0, glab_depth=-3.0,
        nose_dx=-6.5, nose_dy=-4.5, philtrum_h=-2.0, lip_full=2.0,
        chin_dx=-5.5, chin_dy=-4.0, chin_sq=-0.80, jaw_sq=-0.75, gonial_dy=-8.0,
        submental_soft=-0.35, cheek_full=0.22, cheek_high=0.85, neck_w=-10.0,
        orb_shadow=0.22, hollow_boost=-0.04, has_tusk=False, has_beard=False,
        brow_heavy=-2.2, jaw_line_op=0.28,
    ),
    "warrior_heroic": dict(
        default_nose="straight",
        top_dy=-4.0, occ_dx=2.0, fore_slope=4.5, brow_proj=11.0, glab_depth=4.5,
        nose_dx=5.5, nose_dy=0.5, philtrum_h=0.5, lip_full=-0.4,
        chin_dx=13.0, chin_dy=5.0, chin_sq=1.15, jaw_sq=1.20, gonial_dy=13.0,
        submental_soft=-0.55, cheek_full=-0.25, cheek_high=0.70, neck_w=10.0,
        orb_shadow=0.40, hollow_boost=0.08, has_tusk=False, has_beard=False,
        brow_heavy=2.2, jaw_line_op=0.62,
    ),
    "asura_fierce": dict(
        default_nose="roman",
        top_dy=4.0, occ_dx=10.0, fore_slope=10.5, brow_proj=19.0, glab_depth=8.0,
        nose_dx=11.0, nose_dy=4.5, philtrum_h=-1.5, lip_full=1.0,
        chin_dx=18.5, chin_dy=10.0, chin_sq=1.30, jaw_sq=1.30, gonial_dy=18.0,
        submental_soft=-0.10, cheek_full=0.35, cheek_high=0.60, neck_w=24.0,
        orb_shadow=0.58, hollow_boost=0.14, has_tusk=True, has_beard=False,
        brow_heavy=4.2, jaw_line_op=0.72,
    ),
    "sage_elder": dict(
        default_nose="aquiline",
        top_dy=-11.0, occ_dx=8.0, fore_slope=3.5, brow_proj=6.0, glab_depth=4.0,
        nose_dx=8.5, nose_dy=6.5, philtrum_h=4.0, lip_full=-1.8,
        chin_dx=4.0, chin_dy=13.0, chin_sq=0.25, jaw_sq=0.20, gonial_dy=6.0,
        submental_soft=0.35, cheek_full=-0.85, cheek_high=0.75, neck_w=-5.0,
        orb_shadow=0.46, hollow_boost=0.24, has_tusk=False, has_beard=True,
        brow_heavy=1.6, jaw_line_op=0.50,
    ),
    "youth_krishna": dict(
        default_nose="button",
        top_dy=2.0, occ_dx=-9.0, fore_slope=-6.0, brow_proj=-7.0, glab_depth=-4.0,
        nose_dx=-10.0, nose_dy=-6.0, philtrum_h=-3.5, lip_full=1.5,
        chin_dx=-9.5, chin_dy=-14.0, chin_sq=-0.70, jaw_sq=-0.65, gonial_dy=-12.0,
        submental_soft=0.55, cheek_full=1.25, cheek_high=-0.15, neck_w=-6.0,
        orb_shadow=0.18, hollow_boost=-0.12, has_tusk=False, has_beard=False,
        brow_heavy=-1.8, jaw_line_op=0.24,
    ),
    "regal_broad": dict(
        default_nose="broad",
        top_dy=2.0, occ_dx=-6.0, fore_slope=-1.5, brow_proj=2.5, glab_depth=0.5,
        nose_dx=3.0, nose_dy=1.5, philtrum_h=0.5, lip_full=1.4,
        chin_dx=6.0, chin_dy=-1.0, chin_sq=0.45, jaw_sq=0.65, gonial_dy=9.0,
        submental_soft=1.35, cheek_full=1.25, cheek_high=-0.10, neck_w=16.0,
        orb_shadow=0.28, hollow_boost=-0.10, has_tusk=False, has_beard=False,
        brow_heavy=1.0, jaw_line_op=0.44,
    ),
}


def infer_face_profile(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: str = "straight",
    expression: str = "calm",
    asura: bool = False,
    tusks: bool = False,
    face_profile: Optional[str] = None,
) -> str:
    """Resolve explicit or auto-inferred side-view face_profile from character traits."""
    if face_profile:
        fp_norm = normalize_face_profile(face_profile, default="", strict=False)
        if fp_norm in FACE_PROFILE_SPECS:
            return fp_norm
    expr_l = str(expression or "calm").lower().strip()
    face_l = str(face or "oval").lower().strip()
    age_l = str(age or "adult").lower().strip()
    gender_l = str(gender or "male").lower().strip()

    if asura or tusks or expr_l in ("asura", "asura_fierce", "wrath_asura"):
        return "asura_fierce"
    if age_l in ("elder", "old", "aged", "sage") or face_l == "wise_elder":
        return "sage_elder"
    if age_l in ("child", "infant", "kid", "youth") or face_l == "child":
        return "youth_krishna"
    if gender_l == "female":
        return "goddess_noble"
    if face_l in ("square", "chiseled", "angular"):
        return "warrior_heroic"
    if face_l in ("chubby", "round", "moon", "pear", "regal"):
        return "regal_broad"
    return "divine_serene"


def _resolve_skin(skin: Any) -> Dict[str, str]:
    if isinstance(skin, dict):
        base = skin.get("base", "#e0a878")
        out = dict(skin)
        if "warm" not in out:
            out["warm"] = _skin_warm_from_hex(base)
        return out
    return dict(SKINS.get(str(skin or "tan").lower(), SKINS["tan"]))


def _mix(hexc: str, f: float) -> str:
    """Darken (f < 1) or lighten (f > 1) a #rrggbb hex color while keeping warm chroma."""
    f = _safe_num(f, 1.0, 0.05, 2.0)
    c = str(hexc or "#c9666e").lstrip("#")
    if len(c) != 6:
        return "#c9666e"
    try:
        r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return "#c9666e"
    if f <= 1.0:
        r = max(24, int(r * f))
        g = max(18, int(g * f))
        b = max(22, int(b * f))
    else:
        k = min(1.0, f - 1.0)
        r = min(252, int(r + (252 - r) * k))
        g = min(246, int(g + (246 - g) * k))
        b = min(232, int(b + (232 - b) * k))
    return f"#{r:02x}{g:02x}{b:02x}"


def _skin_warm_from_hex(base_hex: str) -> str:
    b = str(base_hex or "").lower()
    for sk in SKINS.values():
        if sk["base"].lower() == b:
            return sk["warm"]
    c = b.lstrip("#")
    if len(c) == 6:
        try:
            r, g, bl = (int(c[i:i + 2], 16) for i in (0, 2, 4))
            r = min(252, int(r * 0.96 + 30))
            g = max(24, int(g * 0.72))
            bl = max(24, int(bl * 0.68))
            return f"#{r:02x}{g:02x}{bl:02x}"
        except ValueError:
            pass
    return "#d46b54"


def _resolve_hair_tones(hair_color: Optional[str], is_elder: bool = False) -> Tuple[str, str, str]:
    """Return (base, shadow, highlight) warm-crayon hair/beard tones."""
    hc = str(hair_color or "").strip()
    if hc and hc.lower() not in (HAIR_ESPRESSO, "#2b2220", "#1f1840", "black"):
        if hc.lower() in (BEARD_SILVER, "#dcd2c2", "#d8cfc0", "silver", "white", "grey", "gray"):
            return BEARD_SILVER, BEARD_SILVER_SH, BEARD_SILVER_HI
        return hc, _mix(hc, 0.76), _mix(hc, 1.24)
    if is_elder:
        return BEARD_SILVER, BEARD_SILVER_SH, BEARD_SILVER_HI
    return HAIR_ESPRESSO, INK_DEEP, HAIR_HIGHLIGHT


# ---------------------------------------------------------------------------
# 3. ANATOMICAL PROPORTION MATRIX FOR ALL 15 FACES
# ---------------------------------------------------------------------------

FACE_ANATOMY_PROFILES: Dict[str, Dict[str, float]] = {
    "oval": dict(
        occ_dx=0.0, top_dy=0.0, fore_slope=0.0, brow_proj=0.0, glab_depth=0.0,
        nose_dx=0.0, nose_dy=0.0, philtrum_h=0.0, lip_full=0.0,
        chin_dx=0.0, chin_dy=0.0, chin_sq=0.0, jaw_sq=0.0, gonial_dy=0.0,
        submental_soft=0.0, cheek_full=0.0, cheek_high=0.0, neck_w=0.0,
        tq_brow=0.0, tq_cheek=0.0, tq_jaw=0.0, tq_chin_w=0.0,
    ),
    "round": dict(
        occ_dx=-6.0, top_dy=3.0, fore_slope=-2.5, brow_proj=-3.0, glab_depth=-2.0,
        nose_dx=-3.0, nose_dy=-2.0, philtrum_h=-2.0, lip_full=1.2,
        chin_dx=-5.0, chin_dy=-10.0, chin_sq=-0.55, jaw_sq=-0.50, gonial_dy=-8.0,
        submental_soft=0.55, cheek_full=1.05, cheek_high=-0.1, neck_w=4.0,
        tq_brow=-2.0, tq_cheek=8.0, tq_jaw=-0.35, tq_chin_w=5.0,
    ),
    "long": dict(
        occ_dx=6.0, top_dy=-8.0, fore_slope=2.0, brow_proj=1.0, glab_depth=1.0,
        nose_dx=2.0, nose_dy=4.0, philtrum_h=4.0, lip_full=-0.5,
        chin_dx=1.0, chin_dy=16.0, chin_sq=0.10, jaw_sq=0.15, gonial_dy=8.0,
        submental_soft=-0.20, cheek_full=-0.40, cheek_high=0.1, neck_w=-3.0,
        tq_brow=1.0, tq_cheek=-5.0, tq_jaw=0.10, tq_chin_w=-3.0,
    ),
    "square": dict(
        occ_dx=-4.0, top_dy=-2.0, fore_slope=-1.0, brow_proj=6.0, glab_depth=2.5,
        nose_dx=2.0, nose_dy=0.0, philtrum_h=0.0, lip_full=-0.5,
        chin_dx=9.0, chin_dy=-2.0, chin_sq=1.05, jaw_sq=1.05, gonial_dy=10.0,
        submental_soft=-0.35, cheek_full=0.15, cheek_high=0.25, neck_w=6.0,
        tq_brow=4.0, tq_cheek=2.0, tq_jaw=1.05, tq_chin_w=8.0,
    ),
    "child": dict(
        occ_dx=-10.0, top_dy=-2.0, fore_slope=-4.0, brow_proj=-4.0, glab_depth=-3.0,
        nose_dx=-9.0, nose_dy=-5.0, philtrum_h=-4.0, lip_full=0.8,
        chin_dx=-10.0, chin_dy=-22.0, chin_sq=-0.65, jaw_sq=-0.65, gonial_dy=-14.0,
        submental_soft=0.70, cheek_full=1.15, cheek_high=-0.20, neck_w=-4.0,
        tq_brow=-3.0, tq_cheek=8.0, tq_jaw=-0.45, tq_chin_w=5.0,
    ),
    "heart": dict(
        occ_dx=-4.0, top_dy=-2.0, fore_slope=-2.5, brow_proj=-2.0, glab_depth=-1.0,
        nose_dx=-2.0, nose_dy=-2.0, philtrum_h=-1.0, lip_full=1.0,
        chin_dx=-3.0, chin_dy=8.0, chin_sq=-0.85, jaw_sq=-0.80, gonial_dy=-6.0,
        submental_soft=-0.20, cheek_full=0.25, cheek_high=0.55, neck_w=-5.0,
        tq_brow=1.0, tq_cheek=4.0, tq_jaw=-0.85, tq_chin_w=-8.0,
    ),
    "pear": dict(
        occ_dx=4.0, top_dy=3.0, fore_slope=4.0, brow_proj=-2.0, glab_depth=-1.0,
        nose_dx=-1.0, nose_dy=1.0, philtrum_h=1.0, lip_full=0.5,
        chin_dx=6.0, chin_dy=-2.0, chin_sq=0.45, jaw_sq=0.70, gonial_dy=8.0,
        submental_soft=0.45, cheek_full=0.85, cheek_high=-0.30, neck_w=5.0,
        tq_brow=-3.0, tq_cheek=6.0, tq_jaw=0.75, tq_chin_w=6.0,
    ),
    "moon": dict(
        occ_dx=-12.0, top_dy=4.0, fore_slope=-4.0, brow_proj=-4.0, glab_depth=-2.5,
        nose_dx=-4.0, nose_dy=-3.0, philtrum_h=-2.0, lip_full=1.2,
        chin_dx=-4.0, chin_dy=-14.0, chin_sq=-0.55, jaw_sq=-0.55, gonial_dy=-8.0,
        submental_soft=0.85, cheek_full=1.35, cheek_high=-0.15, neck_w=6.0,
        tq_brow=-3.0, tq_cheek=11.0, tq_jaw=-0.45, tq_chin_w=6.0,
    ),
    "narrow": dict(
        occ_dx=12.0, top_dy=-7.0, fore_slope=3.0, brow_proj=0.0, glab_depth=1.5,
        nose_dx=1.0, nose_dy=2.0, philtrum_h=2.0, lip_full=-1.0,
        chin_dx=-4.0, chin_dy=14.0, chin_sq=-0.30, jaw_sq=-0.25, gonial_dy=4.0,
        submental_soft=-0.35, cheek_full=-0.70, cheek_high=0.35, neck_w=-6.0,
        tq_brow=0.0, tq_cheek=-8.0, tq_jaw=-0.30, tq_chin_w=-7.0,
    ),
    "diamond": dict(
        occ_dx=2.0, top_dy=-3.0, fore_slope=2.0, brow_proj=3.0, glab_depth=1.5,
        nose_dx=1.0, nose_dy=0.0, philtrum_h=0.0, lip_full=0.5,
        chin_dx=2.0, chin_dy=10.0, chin_sq=-0.65, jaw_sq=-0.55, gonial_dy=-2.0,
        submental_soft=-0.35, cheek_full=0.45, cheek_high=0.95, neck_w=-4.0,
        tq_brow=3.0, tq_cheek=8.0, tq_jaw=-0.65, tq_chin_w=-7.0,
    ),
    "chiseled": dict(
        occ_dx=-3.0, top_dy=-3.0, fore_slope=3.0, brow_proj=9.0, glab_depth=4.0,
        nose_dx=4.5, nose_dy=0.0, philtrum_h=0.0, lip_full=-0.5,
        chin_dx=11.0, chin_dy=5.0, chin_sq=1.20, jaw_sq=1.20, gonial_dy=12.0,
        submental_soft=-0.55, cheek_full=-0.35, cheek_high=0.75, neck_w=8.0,
        tq_brow=6.5, tq_cheek=4.0, tq_jaw=1.15, tq_chin_w=7.0,
    ),
    "chubby": dict(
        occ_dx=-10.0, top_dy=4.0, fore_slope=-3.0, brow_proj=-3.0, glab_depth=-2.0,
        nose_dx=-4.0, nose_dy=-2.5, philtrum_h=-2.0, lip_full=1.5,
        chin_dx=-6.0, chin_dy=-10.0, chin_sq=-0.65, jaw_sq=-0.60, gonial_dy=-2.0,
        submental_soft=1.65, cheek_full=1.60, cheek_high=-0.30, neck_w=14.0,
        tq_brow=-3.0, tq_cheek=14.0, tq_jaw=-0.45, tq_chin_w=8.0,
    ),
    "angular": dict(
        occ_dx=8.0, top_dy=-7.0, fore_slope=5.0, brow_proj=7.0, glab_depth=4.0,
        nose_dx=4.5, nose_dy=2.0, philtrum_h=1.0, lip_full=-1.5,
        chin_dx=7.0, chin_dy=14.0, chin_sq=0.65, jaw_sq=0.80, gonial_dy=10.0,
        submental_soft=-0.60, cheek_full=-0.85, cheek_high=0.85, neck_w=-4.0,
        tq_brow=5.5, tq_cheek=2.5, tq_jaw=0.80, tq_chin_w=-4.0,
    ),
    "regal": dict(
        occ_dx=-2.0, top_dy=-3.0, fore_slope=-1.5, brow_proj=1.5, glab_depth=1.0,
        nose_dx=2.5, nose_dy=-1.0, philtrum_h=0.0, lip_full=1.2,
        chin_dx=2.0, chin_dy=4.0, chin_sq=0.05, jaw_sq=0.15, gonial_dy=2.0,
        submental_soft=-0.30, cheek_full=0.10, cheek_high=0.50, neck_w=-2.0,
        tq_brow=2.0, tq_cheek=3.0, tq_jaw=0.10, tq_chin_w=-2.0,
    ),
    "wise_elder": dict(
        occ_dx=4.0, top_dy=-2.0, fore_slope=4.0, brow_proj=5.0, glab_depth=3.0,
        nose_dx=3.5, nose_dy=4.0, philtrum_h=3.0, lip_full=-1.5,
        chin_dx=4.0, chin_dy=10.0, chin_sq=0.35, jaw_sq=0.30, gonial_dy=6.0,
        submental_soft=0.55, cheek_full=-0.30, cheek_high=0.35, neck_w=1.0,
        tq_brow=4.0, tq_cheek=-2.0, tq_jaw=0.30, tq_chin_w=0.0,
    ),
}


# ---------------------------------------------------------------------------
# 4. ANATOMICAL LANDMARK METRICS (SIDE PROFILE)
# ---------------------------------------------------------------------------

def compute_side_head_metrics(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: Optional[str] = "straight",
    face_profile: Optional[str] = None,
    expression: str = "calm",
    asura: bool = False,
    tusks: bool = False,
) -> Dict[str, Any]:
    """
    Compute anatomically calibrated cranial & facial landmarks in canonical
    facing=+1 (right) design space (head center ~(540, 745)).

    Supports ALL 7 FACE_PROFILES_7 x ALL 15 FACES x gender x age x ALL 6 nose_styles.
    """
    face_key = face if face in FACE_ANATOMY_PROFILES else "oval"
    fp_base = FACE_ANATOMY_PROFILES[face_key]
    prof_name = infer_face_profile(
        face=face_key, gender=gender, age=age,
        nose_style=nose_style or "straight",
        expression=expression, asura=asura, tusks=tusks,
        face_profile=face_profile,
    )
    ps = FACE_PROFILE_SPECS[prof_name]

    # Blend base face proportions with strong archetype overrides so every profile is unmistakable
    fp = dict(fp_base)
    for k in (
        "occ_dx", "top_dy", "fore_slope", "brow_proj", "glab_depth",
        "nose_dx", "nose_dy", "philtrum_h", "lip_full",
        "chin_dx", "chin_dy", "chin_sq", "jaw_sq", "gonial_dy",
        "submental_soft", "cheek_full", "cheek_high", "neck_w",
    ):
        fp[k] = fp_base[k] * 0.40 + float(ps[k])

    is_female = str(gender).lower() == "female" or prof_name == "goddess_noble"
    age_l = str(age).lower()
    is_kid = age_l in ("child", "infant") or face_key == "child" or prof_name == "youth_krishna"
    is_elder = age_l == "elder" or face_key == "wise_elder" or prof_name == "sage_elder"
    is_asura = bool(asura or tusks or prof_name == "asura_fierce")

    # Nose style: respect explicit valid nose_style if non-default, otherwise use profile default
    ns_in = str(nose_style or "").lower().strip()
    if ns_in in ("classic", "", "auto"):
        ns = ps["default_nose"]
    elif ns_in in NOSE_STYLES_6:
        if face_profile and ns_in == "straight" and prof_name != "warrior_heroic":
            ns = ps["default_nose"]
        else:
            ns = ns_in
    else:
        ns = ps["default_nose"]

    # Gender & age modifiers layered cleanly onto face profile
    g_brow = -4.5 if is_female else 3.0
    g_fore = -3.0 if is_female else 2.5
    g_chin_dx = -4.0 if is_female else 3.5
    g_chin_dy = -4.0 if is_female else 2.5
    g_jaw_sq = -0.30 if is_female else 0.20
    g_nose_proj = -3.5 if is_female else 2.0
    g_neck = -5.0 if is_female else 3.5

    if is_kid and prof_name != "youth_krishna":
        g_brow = -4.0
        g_fore = -3.0
        g_chin_dx = -7.0
        g_chin_dy = -9.0
        g_jaw_sq = -0.40
        g_nose_proj = -8.0
        g_neck = -5.0
    elif is_kid:
        g_brow = -2.0
        g_fore = -1.5
        g_chin_dx = -3.0
        g_chin_dy = -4.0
        g_jaw_sq = -0.20
        g_nose_proj = -3.0
        g_neck = -3.0
    elif is_elder:
        g_brow += 1.5
        g_nose_proj += 2.0

    # Cranial vault landmarks (sculpted rounded occipital bulge + natural sub-occipital nape hollow)
    top_y = (614.0 if (is_kid and age_l in ("child", "infant")) else 594.0) + fp["top_dy"]
    occ_mod = _safe_num(fp["occ_dx"], 0.0, -16.0, 16.0)
    crown_x = 496.0 + occ_mod * 0.25
    occ_base_anchor = 390.0 if (is_kid and age_l in ("child", "infant")) else (
        393.0 if is_female else (395.0 if is_asura else (396.0 if is_elder else 391.0))
    )
    occ_x = occ_base_anchor + occ_mod * 0.42
    occ_y = 728.0 + (6.0 if is_asura else (-2.0 if is_female else (2.0 if is_elder else 0.0)))
    # Sub-occipital skull base curve tucking smoothly inward into the nape hollow
    occ_base_x = occ_x + (30.0 if is_kid else (36.0 if is_female else (27.0 if is_asura else (34.0 if is_elder else 33.0))))
    occ_base_y = occ_y + (64.0 if is_kid else (68.0 if is_female else (74.0 if is_asura else 70.0)))
    # Anatomical ear X estimate for nape indentation seating
    _ear_ref_x = (496.0 if is_kid else 500.0) + occ_mod * 0.26
    nape_x = _ear_ref_x - (26.0 if is_kid else (24.0 if is_female else (42.0 if is_asura else (28.0 if is_elder else 32.0))))
    nape_y = 820.0 if (is_kid and age_l in ("child", "infant")) else (
        824.0 if is_female else (836.0 if is_asura else 830.0)
    )

    # Forehead & glabella/nasion
    brow_x = (622.0 if (is_kid and age_l in ("child", "infant")) else 634.0) + fp["brow_proj"] * 0.80 + g_brow * 0.50
    brow_y = (732.0 if (is_kid and age_l in ("child", "infant")) else 720.0) + (5.0 if is_asura else (-3.0 if is_female else 0.0))
    fore_top_x = brow_x - (11.0 if is_kid else 16.0) - fp["fore_slope"] * 0.90 - g_fore * 0.55
    fore_top_y = top_y + (48.0 if is_kid else 54.0)

    # Glabella/nasion inward saddle
    glab_indent = max(4.0, (5.5 if is_kid else (8.5 if is_female else 11.5)) + fp["glab_depth"] * 0.72)
    glab_x = brow_x - glab_indent
    glab_y = (746.0 if (is_kid and age_l in ("child", "infant")) else 740.0) + (3.0 if is_asura else 0.0)

    # Eye (foreshortened side-profile socket sits cleanly behind nasion)
    eye_x = glab_x - (15.5 if is_kid else (21.0 if is_asura else 18.0))
    eye_y = (756.0 if (is_kid and age_l in ("child", "infant")) else 747.0) + (3.0 if is_asura else 0.0)

    # Ear (helix top ~brow/eye, lobe ~subnasale)
    ear_x = (496.0 if is_kid else 500.0) + fp["occ_dx"] * 0.30
    ear_y = (768.0 if is_kid else 766.0)

    # Nose projection & tip height across ALL 6 nose_styles + 7 face_profiles
    base_proj = (24.0 if (is_kid and age_l in ("child", "infant")) else 34.5) + g_nose_proj + fp["nose_dx"] * 0.72
    nose_dy_style = 0.0
    if ns == "straight":
        proj_mod = 0.0
    elif ns == "aquiline":
        proj_mod = 5.5
        nose_dy_style = 3.5
    elif ns == "button":
        proj_mod = -9.5
        nose_dy_style = -5.5
    elif ns == "broad":
        proj_mod = -1.5
        nose_dy_style = 2.5
    elif ns == "upturned":
        proj_mod = -4.0
        nose_dy_style = -6.5
    elif ns == "roman":
        proj_mod = 7.5
        nose_dy_style = 3.0
    else:
        proj_mod = 0.0

    nose_proj = max(14.0, base_proj + proj_mod)
    nose_x = glab_x + nose_proj
    nose_y = (786.0 if (is_kid and age_l in ("child", "infant")) else 792.0) + fp["nose_dy"] * 0.68 + nose_dy_style + (2.5 if is_elder else 0.0)
    subnasale_x = glab_x + (8.0 if is_kid else (14.0 if is_asura else 11.5))
    subnasale_y = nose_y + (10.0 if is_kid else (14.0 if ns in ("aquiline", "roman") else (8.5 if ns in ("upturned", "button") else 12.0)))

    # Chin, lips, and mentolabial sulcus
    chin_y = (868.0 if (is_kid and age_l in ("child", "infant")) else 892.0) + fp["chin_dy"] * 0.78 + g_chin_dy * 0.50
    chin_y = max(856.0, min(922.0, chin_y))

    lower_third = max(56.0, chin_y - subnasale_y)
    philtrum_len = lower_third * (0.20 if is_kid else 0.21) + fp["philtrum_h"] * 0.45
    lip_full = (1.4 if is_female else 0.0) + (0.4 if is_kid else 0.0) + fp["lip_full"] * 0.58

    upper_lip_y = subnasale_y + philtrum_len
    mouth_y = upper_lip_y + (9.5 if is_kid else 12.0) + lip_full * 0.30
    lower_lip_y = mouth_y + (9.5 if is_kid else 12.5) + lip_full * 0.50
    sulcus_y = lower_lip_y + (8.5 if is_kid else 11.5)

    upper_lip_x = subnasale_x + (3.2 if is_kid else 8.0) + lip_full * 0.65 + (3.5 if is_asura else 0.0)
    mouth_x = upper_lip_x - (9.0 if is_kid else 11.8)
    lower_lip_x = upper_lip_x - (2.8 if is_kid else 3.8) + lip_full * 0.50 + (4.5 if is_asura else 0.0)
    sulcus_x = lower_lip_x - (6.8 if is_kid else 10.2)

    chin_sq = max(-1.0, min(1.4, fp["chin_sq"] + g_jaw_sq * 0.45))
    jaw_sq = max(-1.0, min(1.4, fp["jaw_sq"] + g_jaw_sq * 0.45))
    chin_x = (subnasale_x - 3.5 if is_kid else subnasale_x + 4.0) + fp["chin_dx"] * 0.82 + g_chin_dx * 0.50
    chin_front_y = sulcus_y + (chin_y - sulcus_y) * (0.46 if chin_sq < 0 else 0.58)
    menton_x = chin_x - (18.0 if is_kid else 22.0) - chin_sq * 3.5

    gonial_x = ear_x + (16.0 if is_kid else 19.0) - jaw_sq * 5.0
    gonial_y = chin_y - (24.0 if is_kid else 30.0) + fp["gonial_dy"] * 0.62 + jaw_sq * 5.0
    submental_soft = fp["submental_soft"] + (0.20 if is_kid else 0.0) + (0.20 if is_elder else 0.0)

    # Neck coordinates (sub-occipital nape hollow -> cervical curve -> anatomical trapezius slope)
    neck_half = (35.0 if is_kid else 45.0) + g_neck * 0.60 + fp["neck_w"] * 0.72
    neck_bottom_y = 958.0 if not (is_kid and age_l in ("child", "infant")) else 938.0
    # Mid-cervical posterior hollow (gentle inward curve below skull base before flaring into trapezius)
    cerv_x = nape_x + (5.5 if is_female else (4.5 if (is_elder or is_kid) else (-2.0 if is_asura else 3.5)))
    cerv_y = nape_y + (neck_bottom_y - nape_y) * 0.36
    # Posterior trapezius slope endpoint flaring smoothly backward into upper back
    trap_slope_x = cerv_x - (16.0 if is_kid else (21.0 if is_female else (34.0 if is_asura else (23.0 if is_elder else 28.0))))
    neck_back_x = cerv_x
    neck_front_x = max(gonial_x + 24.0, nape_x + neck_half * 1.80)
    hyoid_x = neck_front_x - 2.0
    hyoid_y = chin_y + (2.0 if submental_soft <= 0.2 else 9.0 * submental_soft)

    return dict(
        face=face_key,
        face_profile=prof_name,
        profile_spec=ps,
        gender="female" if is_female else "male",
        age="child" if is_kid else ("elder" if is_elder else "adult"),
        nose_style=ns,
        is_kid=is_kid,
        is_female=is_female,
        is_elder=is_elder,
        is_asura=is_asura,
        has_tusk=bool(tusks or ps["has_tusk"]),
        has_beard=bool(ps["has_beard"]),
        fp=fp,
        # Cranium
        top_y=top_y, crown_x=crown_x, occ_x=occ_x, occ_y=occ_y,
        occ_base_x=occ_base_x, occ_base_y=occ_base_y,
        nape_x=nape_x, nape_y=nape_y,
        # Forehead / Brow / Eye / Ear
        fore_top_x=fore_top_x, fore_top_y=fore_top_y,
        brow_x=brow_x, brow_y=brow_y,
        glab_x=glab_x, glab_y=glab_y,
        eye_x=eye_x, eye_y=eye_y,
        ear_x=ear_x, ear_y=ear_y,
        # Nose
        nose_x=nose_x, nose_y=nose_y, nose_proj=nose_proj,
        subnasale_x=subnasale_x, subnasale_y=subnasale_y,
        # Lips & Chin
        upper_lip_x=upper_lip_x, upper_lip_y=upper_lip_y,
        mouth_x=mouth_x, mouth_y=mouth_y,
        lower_lip_x=lower_lip_x, lower_lip_y=lower_lip_y,
        sulcus_x=sulcus_x, sulcus_y=sulcus_y,
        chin_x=chin_x, chin_front_y=chin_front_y, chin_y=chin_y,
        menton_x=menton_x, chin_sq=chin_sq, jaw_sq=jaw_sq,
        gonial_x=gonial_x, gonial_y=gonial_y, submental_soft=submental_soft,
        # Neck
        neck_back_x=neck_back_x, neck_front_x=neck_front_x,
        cerv_x=cerv_x, cerv_y=cerv_y, trap_slope_x=trap_slope_x,
        hyoid_x=hyoid_x, hyoid_y=hyoid_y, neck_bottom_y=neck_bottom_y,
        # Compatibility keys for crayon_human.py _head_metrics_side
        jaw_x=chin_x, fore_x=fore_top_x, f=is_female,
    )


# ---------------------------------------------------------------------------
# 5. SCULPTED SIDE-PROFILE PATH BUILDERS (CRANIUM + 6 NOSES + LIPS + NECK)
# ---------------------------------------------------------------------------

def _viseme_to_mouth_open(viseme: Optional[str], mouth_open: float = 0.0) -> Tuple[str, float]:
    """Normalize viseme/mouth name and derive jaw-drop openness in [0, 1]."""
    v = str(viseme or "").lower().strip()
    vis_map = {
        "closed": 0.0, "mm": 0.0, "m": 0.0, "neutral": 0.0, "calm": 0.0, "smile": 0.0, "stern": 0.0,
        "fv": 0.16, "fierce": 0.18, "i": 0.30, "ee": 0.34, "u": 0.44, "oo": 0.44,
        "e": 0.50, "o": 0.58, "oh": 0.58, "surprised": 0.74, "a": 0.88, "ah": 0.88, "shout": 0.96,
    }
    mo = _safe_num(mouth_open, 0.0, 0.0, 1.0)
    if v in vis_map and mo <= 0.01:
        mo = vis_map[v]
    return v or "calm", max(0.0, min(1.0, mo))


def _build_nose_bridge_segment(hm: Dict[str, Any]) -> str:
    """
    Build the exact anterior nasal bridge-to-tip-to-subnasale SVG path segment
    from (glab_x, glab_y) down to (subnasale_x, subnasale_y) for ALL 6 nose_styles.
    """
    gx, gy = hm["glab_x"], hm["glab_y"]
    nx, ny = hm["nose_x"], hm["nose_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]
    ns = hm["nose_style"]
    is_kid = hm["is_kid"]
    is_asura = hm.get("is_asura", False)

    dx = nx - gx
    dy = ny - gy

    if is_asura and ns in ("roman", "aquiline", "broad"):
        # Sculpted hooked asura nasal bridge with smooth sellion-to-dorsum arch & rounded fierce lobule
        hook_x = gx + dx * 0.44 + 6.2
        hook_y = gy + dy * 0.35 - 1.8
        tip_bot_x = nx - 5.8
        tip_bot_y = ny + 9.4
        col_x = sx + (nx - sx) * 0.46
        col_y = sy + 2.2
        return (
            f"C{gx + dx*0.18 + 2.6:.1f} {gy + dy*0.14 - 0.8:.1f} {hook_x + 2.2:.1f} {hook_y - 2.6:.1f} {hook_x:.1f} {hook_y:.1f} "
            f"C{hook_x + (nx - hook_x)*0.56 + 1.8:.1f} {hook_y + (ny - hook_y)*0.54:.1f} {nx + 2.2:.1f} {ny - 5.2:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 2.2:.1f} {ny + 5.4:.1f} {tip_bot_x + 4.4:.1f} {tip_bot_y + 2.2:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{col_x:.1f} {col_y:.1f} {sx:.1f} {sy:.1f} "
        )
    if ns == "aquiline":
        hump_x = gx + dx * 0.48 + 3.4
        hump_y = gy + dy * 0.40 - 1.8
        tip_bot_x = nx - 4.0
        tip_bot_y = ny + 7.4
        col_x = sx + (nx - sx) * 0.45
        col_y = sy + 1.1
        return (
            f"C{gx + dx*0.22 + 1.4:.1f} {gy + dy*0.16 + 0.4:.1f} {hump_x + 1.4:.1f} {hump_y - 2.4:.1f} {hump_x:.1f} {hump_y:.1f} "
            f"C{hump_x + (nx - hump_x)*0.56 + 1.0:.1f} {hump_y + (ny - hump_y)*0.52:.1f} {nx + 1.4:.1f} {ny - 4.4:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 1.6:.1f} {ny + 4.6:.1f} {tip_bot_x + 3.0:.1f} {tip_bot_y + 1.4:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{col_x:.1f} {col_y:.1f} {sx:.1f} {sy:.1f} "
        )
    elif ns == "roman":
        ridge_x = gx + dx * 0.38 + 4.6
        ridge_y = gy + dy * 0.32 - 1.4
        tip_bot_x = nx - 4.2
        tip_bot_y = ny + 7.8
        col_x = sx + (nx - sx) * 0.45
        col_y = sy + 1.2
        return (
            f"C{gx + dx*0.16 + 1.8:.1f} {gy + dy*0.14:.1f} {ridge_x + 1.2:.1f} {ridge_y - 1.8:.1f} {ridge_x:.1f} {ridge_y:.1f} "
            f"C{ridge_x + (nx - ridge_x)*0.50 + 0.9:.1f} {ridge_y + (ny - ridge_y)*0.52:.1f} {nx + 1.3:.1f} {ny - 4.4:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 1.6:.1f} {ny + 4.8:.1f} {tip_bot_x + 3.0:.1f} {tip_bot_y + 1.3:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{col_x:.1f} {col_y:.1f} {sx:.1f} {sy:.1f} "
        )
    elif ns == "button":
        mid_x = gx + dx * 0.48 - 2.4
        mid_y = gy + dy * 0.56 + 1.6
        tip_bot_x = nx - 3.6
        tip_bot_y = ny + 6.0
        return (
            f"C{gx + dx*0.18 - 0.8:.1f} {gy + dy*0.30 + 1.4:.1f} {mid_x:.1f} {mid_y:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 3.4:.1f} {ny + 2.8:.1f} {tip_bot_x + 3.4:.1f} {tip_bot_y + 1.6:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{sx + (tip_bot_x - sx)*0.48:.1f} {sy + 0.6:.1f} {sx:.1f} {sy:.1f} "
        )
    elif ns == "upturned":
        # Graceful petite Devi nose: fluid concave dorsum, soft rounded lobule, smooth columella
        mid_x = gx + dx * 0.46 - 3.2
        mid_y = gy + dy * 0.58 + 2.2
        tip_bot_x = nx - 3.6
        tip_bot_y = ny + 5.8
        return (
            f"C{gx + dx*0.20 - 1.0:.1f} {gy + dy*0.34 + 1.8:.1f} {mid_x:.1f} {mid_y:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 2.8:.1f} {ny + 2.2:.1f} {tip_bot_x + 3.4:.1f} {tip_bot_y + 1.5:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{sx + (tip_bot_x - sx)*0.50:.1f} {sy - 0.4:.1f} {sx:.1f} {sy:.1f} "
        )
    elif ns == "broad":
        tip_bot_x = nx - 6.2
        tip_bot_y = ny + 10.0
        return (
            f"C{gx + dx*0.28 - 1.0:.1f} {gy + dy*0.30 + 2.2:.1f} {nx - dx*0.20 + 2.2:.1f} {ny - 10.0:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + 5.4:.1f} {ny + 5.2:.1f} {tip_bot_x + 5.6:.1f} {tip_bot_y + 3.2:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{sx + (tip_bot_x - sx)*0.46:.1f} {sy + 2.2:.1f} {sx:.1f} {sy:.1f} "
        )
    else:
        tip_r = 3.8 if is_kid else 5.0
        tip_bot_x = nx - (3.2 if is_kid else 4.2)
        tip_bot_y = ny + (6.0 if is_kid else 7.4)
        return (
            f"C{gx + dx*0.32:.1f} {gy + dy*0.30:.1f} {nx - dx*0.24:.1f} {ny - dy*0.24:.1f} {nx:.1f} {ny:.1f} "
            f"C{nx + tip_r*0.52:.1f} {ny + tip_r*0.72:.1f} {tip_bot_x + 2.6:.1f} {tip_bot_y + 1.1:.1f} {tip_bot_x:.1f} {tip_bot_y:.1f} "
            f"Q{sx + (tip_bot_x - sx)*0.46:.1f} {sy + 0.4:.1f} {sx:.1f} {sy:.1f} "
        )


def build_side_head_paths(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: Optional[str] = "straight",
    mouth_open: float = 0.0,
    face_profile: Optional[str] = None,
    expression: str = "calm",
    asura: bool = False,
    tusks: bool = False,
    viseme: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build seamless, anatomically sculpted SVG paths for a true side-profile head & neck
    supporting all 7 FACE_PROFILES_7 and smooth viseme jaw-drop lip-sync.
    """
    hm = compute_side_head_metrics(
        face=face, gender=gender, age=age, nose_style=nose_style,
        face_profile=face_profile, expression=expression, asura=asura, tusks=tusks,
    )
    vis, mo = _viseme_to_mouth_open(viseme, mouth_open)
    hm["viseme"] = vis
    hm["mouth_open"] = mo

    chin_drop = mo * (30.0 if not hm["is_kid"] else 19.0)
    jaw_back = mo * 6.5
    oh_push = 5.5 if vis == "oh" else 0.0

    top_y = hm["top_y"]
    crown_x = hm["crown_x"]
    occ_x, occ_y = hm["occ_x"], hm["occ_y"]
    nape_x, nape_y = hm["nape_x"], hm["nape_y"]
    fx, fy = hm["fore_top_x"], hm["fore_top_y"]
    bx, by = hm["brow_x"], hm["brow_y"]
    gx, gy = hm["glab_x"], hm["glab_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]

    ulx, uly = hm["upper_lip_x"] + oh_push, hm["upper_lip_y"]
    mx, my = hm["mouth_x"], hm["mouth_y"]
    llx, lly = hm["lower_lip_x"] + oh_push * 0.8 - jaw_back * 0.45, hm["lower_lip_y"] + chin_drop * 0.65
    slx, sly = hm["sulcus_x"] - jaw_back * 0.65, hm["sulcus_y"] + chin_drop * 0.80
    cx, cfy = hm["chin_x"] - jaw_back * 0.85, hm["chin_front_y"] + chin_drop * 0.92
    cy = hm["chin_y"] + chin_drop
    ment_x = hm["menton_x"] - jaw_back * 0.70
    gon_x, gon_y = hm["gonial_x"], hm["gonial_y"] + chin_drop * 0.25
    hy_x, hy_y = hm["hyoid_x"], hm["hyoid_y"] + chin_drop * 0.20

    # Store dynamic jaw-drop lip/chin coords in hm for mouth/tusk/beard alignment
    hm["dyn_ulx"], hm["dyn_uly"] = ulx, uly
    hm["dyn_llx"], hm["dyn_lly"] = llx, lly
    hm["dyn_cx"], hm["dyn_cy"] = cx, cy
    hm["dyn_chin_drop"] = chin_drop

    # Smooth forehead-to-brow-ridge transition (organic cranial convexity -> supraorbital prominence -> sellion)
    fore_ctrl_x = fx + (8.0 if hm["is_kid"] else (7.2 if hm["is_female"] else (2.4 if hm["is_asura"] else 4.4)))
    fore_ctrl_y = fy + (by - fy) * 0.44
    brow_ctrl_x = bx + (8.2 if hm["is_asura"] else (5.0 if hm["face_profile"] == "warrior_heroic" else (1.8 if hm["is_female"] or hm["is_kid"] else 3.8)))

    nose_seg = _build_nose_bridge_segment(hm)

    # Refined philtrum concave curve into Cupid's bow lip crest
    phil_ctrl_x = sx - (2.2 if hm["is_kid"] else 3.2)
    phil_ctrl_y = sy + (uly - sy) * 0.62

    if mo > 0.04:
        mouth_back_x = mx - (14.0 if vis in ("ah", "ee", "shout") else 10.0) * mo
        mouth_back_y = my + chin_drop * 0.34
        lips_seg = (
            f"Q{phil_ctrl_x:.1f} {phil_ctrl_y:.1f} {ulx:.1f} {uly:.1f} "
            f"C{ulx + 2.4:.1f} {uly + 3.0:.1f} {ulx - 1.0:.1f} {my - 2.2:.1f} {mx + 4.0:.1f} {my - 1.0:.1f} "
            f"Q{mouth_back_x + 4.0:.1f} {my + 1.0:.1f} {mouth_back_x:.1f} {mouth_back_y:.1f} "
            f"Q{mouth_back_x + 6.0:.1f} {lly - 5.0:.1f} {llx - 2.0:.1f} {lly - 6.0:.1f} "
            f"C{llx + 4.2:.1f} {lly - 1.8:.1f} {llx + 2.2:.1f} {lly + 4.6:.1f} {slx:.1f} {sly:.1f} "
        )
    else:
        lips_seg = (
            f"Q{phil_ctrl_x:.1f} {phil_ctrl_y:.1f} {ulx:.1f} {uly:.1f} "
            f"C{ulx + 2.6:.1f} {uly + 3.2:.1f} {ulx - 1.6:.1f} {my - 1.4:.1f} {mx + 4.2:.1f} {my:.1f} "
            f"C{llx + 3.4:.1f} {my + 1.6:.1f} {llx + 3.8:.1f} {lly + 3.0:.1f} {llx - 1.0:.1f} {lly + 5.8:.1f} "
            f"Q{slx - 1.4:.1f} {sly - 1.4:.1f} {slx:.1f} {sly:.1f} "
        )

    csq = hm["chin_sq"]
    chin_ctrl1_x = cx + (2.4 + 2.4 * max(0.0, csq))
    chin_ctrl1_y = sly + (cfy - sly) * 0.46
    chin_ctrl2_x = cx + (1.2 + 1.8 * max(0.0, csq))
    chin_ctrl2_y = cy - (5.2 if csq > 0.3 else 2.0)

    soft = hm["submental_soft"]
    subm_mid_x = (ment_x + hy_x) * 0.52
    if soft > 1.0:
        subm_seg = (
            f"C{ment_x - 9.0:.1f} {cy + 5.5:.1f} {subm_mid_x + 6.0:.1f} {cy + 12.5:.1f} {subm_mid_x - 4.0:.1f} {cy + 10.5:.1f} "
            f"Q{hy_x + 5.0:.1f} {hy_y + 3.0:.1f} {hy_x:.1f} {hy_y:.1f} "
        )
    else:
        # Gentle anatomical upward curve from menton into hyoid throat angle (no flat horizontal shelf)
        subm_lift = -3.8 if hm["is_female"] else (-2.6 if not hm["is_kid"] else 1.5)
        subm_mid_y = cy + (subm_lift if soft <= 0.1 else 5.8 * soft)
        subm_seg = (
            f"C{ment_x - 10.0:.1f} {cy + 0.5:.1f} {subm_mid_x + 4.0:.1f} {subm_mid_y:.1f} {hy_x:.1f} {hy_y:.1f} "
        )

    obx, oby = hm["occ_base_x"], hm["occ_base_y"]
    head_outline_d = (
        f"M{nape_x:.1f} {nape_y:.1f} "
        f"C{nape_x - 6.0:.1f} {nape_y - 14.0:.1f} {obx + 12.0:.1f} {oby + 16.0:.1f} {obx:.1f} {oby:.1f} "
        f"C{obx - 20.0:.1f} {oby - 16.0:.1f} {occ_x - 4.0:.1f} {occ_y + 42.0:.1f} {occ_x:.1f} {occ_y:.1f} "
        f"C{occ_x + 1.0:.1f} {occ_y - 66.0:.1f} {crown_x - 74.0:.1f} {top_y + 2.0:.1f} {crown_x:.1f} {top_y:.1f} "
        f"C{crown_x + 64.0:.1f} {top_y + 1.0:.1f} {fx - 12.0:.1f} {top_y + 18.0:.1f} {fx:.1f} {fy:.1f} "
        f"C{fore_ctrl_x:.1f} {fore_ctrl_y:.1f} {brow_ctrl_x:.1f} {by - 14.0:.1f} {bx:.1f} {by:.1f} "
        f"C{bx + 1.5:.1f} {by + 8.5:.1f} {gx + 2.0:.1f} {gy - 6.0:.1f} {gx:.1f} {gy:.1f} "
        + nose_seg
        + lips_seg
        + f"C{chin_ctrl1_x:.1f} {chin_ctrl1_y:.1f} {chin_ctrl2_x:.1f} {chin_ctrl2_y:.1f} {cx - 2.5:.1f} {cy - 4.0:.1f} "
        f"Q{cx - 8.5:.1f} {cy + 2.0:.1f} {ment_x:.1f} {cy:.1f} "
        + subm_seg.strip()
    )

    head_d = head_outline_d + f" Q{gon_x + 4.0:.1f} {gon_y + 8.0:.1f} {nape_x:.1f} {nape_y:.1f} Z"

    nbx = hm["neck_back_x"]
    nfx = hm["neck_front_x"]
    nby = hm["neck_bottom_y"]
    cerv_x = hm["cerv_x"]
    cerv_y = hm["cerv_y"]
    trap_x = hm["trap_slope_x"]
    # Align anterior neck collar cleanly to side_body_anatomy.py torso anchors
    if hm["is_female"]:
        collar_x = 556.0
    elif hm["is_asura"]:
        collar_x = 580.0
    elif hm["is_elder"]:
        collar_x = 566.0
    elif hm["is_kid"]:
        collar_x = 558.0
    else:
        collar_x = 568.0
    adams = 3.6 if (not hm["is_female"] and not hm["is_kid"]) else 0.0
    throat_mid_y = hy_y + (nby - hy_y) * 0.44

    # Anatomical posterior neck S-curve: sub-occipital nape hollow -> cervical concavity -> trapezius slope
    trap_ctrl1_x = cerv_x - (4.0 if hm["is_female"] else (10.0 if hm["is_asura"] else 6.0))
    trap_ctrl1_y = cerv_y + (nby - cerv_y) * 0.42
    trap_ctrl2_x = trap_x + (10.0 if hm["is_female"] else (14.0 if hm["is_asura"] else 12.0))
    trap_ctrl2_y = nby - 22.0

    neck_back_d = (
        f"M{nape_x:.1f} {nape_y:.1f} "
        f"C{nape_x + 3.5:.1f} {nape_y + 18.0:.1f} {cerv_x + 2.0:.1f} {cerv_y - 16.0:.1f} {cerv_x:.1f} {cerv_y:.1f} "
        f"C{trap_ctrl1_x:.1f} {trap_ctrl1_y:.1f} {trap_ctrl2_x:.1f} {trap_ctrl2_y:.1f} {trap_x:.1f} {nby - 4.0:.1f}"
    )
    neck_front_d = (
        f"M{hy_x:.1f} {hy_y:.1f} "
        f"C{hy_x + 1.0:.1f} {hy_y + 10.0:.1f} {nfx + adams:.1f} {throat_mid_y - 6.0:.1f} {nfx + adams:.1f} {throat_mid_y:.1f} "
        f"C{nfx + adams - 1.0:.1f} {throat_mid_y + 12.0:.1f} {collar_x - 2.0:.1f} {nby - 18.0:.1f} {collar_x:.1f} {nby - 4.0:.1f}"
    )
    neck_d = (
        f"M{nape_x:.1f} {nape_y - 24.0:.1f} "
        f"L{nape_x:.1f} {nape_y:.1f} "
        f"C{nape_x + 3.5:.1f} {nape_y + 18.0:.1f} {cerv_x + 2.0:.1f} {cerv_y - 16.0:.1f} {cerv_x:.1f} {cerv_y:.1f} "
        f"C{trap_ctrl1_x:.1f} {trap_ctrl1_y:.1f} {trap_ctrl2_x:.1f} {trap_ctrl2_y:.1f} {trap_x - 2.0:.1f} {nby + 12.0:.1f} "
        f"Q{(trap_x + collar_x) * 0.5:.1f} {nby + 28.0:.1f} {collar_x:.1f} {nby + 12.0:.1f} "
        f"C{collar_x - 2.0:.1f} {nby - 18.0:.1f} {nfx + adams - 1.0:.1f} {throat_mid_y + 12.0:.1f} {nfx + adams:.1f} {throat_mid_y:.1f} "
        f"C{nfx + adams:.1f} {throat_mid_y - 6.0:.1f} {hy_x + 1.0:.1f} {hy_y + 10.0:.1f} {hy_x:.1f} {hy_y:.1f} "
        f"L{hy_x - 8.0:.1f} {hy_y - 24.0:.1f} Z"
    )

    # Smooth organic mandibular/gonial curve tapering naturally into pre-auricular cheek plane
    gon_ctrl_x = gon_x + 8.0
    gon_ctrl_y = min(hy_y + 2.0, gon_y + 7.5)
    jaw_contour_d = (
        f"M{hy_x + 4.0:.1f} {hy_y - 1.5:.1f} "
        f"C{(hy_x + gon_x)*0.56:.1f} {hy_y - 1.0:.1f} {gon_ctrl_x + 12.0:.1f} {gon_ctrl_y + 2.5:.1f} {gon_x + 4.0:.1f} {gon_y - 5.0:.1f} "
        f"C{gon_x - 1.5:.1f} {gon_y - 19.0:.1f} {hm['ear_x'] + 4.0:.1f} {hm['ear_y'] + 40.0:.1f} {hm['ear_x'] + 6.5:.1f} {hm['ear_y'] + 24.0:.1f}"
    )

    scm_d = (
        f"M{hm['ear_x'] - 8.0:.1f} {hm['ear_y'] + 34.0:.1f} "
        f"Q{hm['ear_x'] + 16.0:.1f} {hy_y + 16.0:.1f} {collar_x - 10.0:.1f} {nby - 10.0:.1f}"
    )
    trap_ridge_d = (
        f"M{nape_x + 8.0:.1f} {nape_y + 12.0:.1f} "
        f"C{cerv_x + 12.0:.1f} {cerv_y + 6.0:.1f} {trap_x + 26.0:.1f} {nby - 28.0:.1f} {trap_x + 16.0:.1f} {nby - 6.0:.1f}"
    )

    return dict(
        head_d=head_d,
        head_outline_d=head_outline_d,
        neck_d=neck_d,
        neck_back_d=neck_back_d,
        neck_front_d=neck_front_d,
        jaw_contour_d=jaw_contour_d,
        scm_d=scm_d,
        trap_ridge_d=trap_ridge_d,
        hm=hm,
    )


# ---------------------------------------------------------------------------
# 6. PAINTERLY WARM-CRAYON 2.5D FACIAL FORM SHADING
# ---------------------------------------------------------------------------

def build_side_face_shading(
    hm: Dict[str, Any],
    paths: Dict[str, Any],
    sk: Dict[str, str],
    uid: str = "sfa",
) -> Tuple[str, str]:
    """Generate warm-crayon painterly 2.5D facial form shading clipped inside the head silhouette."""
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    shade = sk["shade"]
    light = sk["light"]
    ex, ey = hm["eye_x"], hm["eye_y"]
    nx, ny = hm["nose_x"], hm["nose_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]
    fx, fy = hm["fore_top_x"], hm["fore_top_y"]
    bx, by = hm["brow_x"], hm["brow_y"]
    gx, gy = hm["glab_x"], hm["glab_y"]
    ox = hm["occ_x"]
    ty = hm["top_y"]
    cx, cy = hm["chin_x"], hm["chin_y"]
    gon_x, gon_y = hm["gonial_x"], hm["gonial_y"]
    slx, sly = hm["sulcus_x"], hm["sulcus_y"]
    ulx, uly = hm.get("dyn_ulx", hm["upper_lip_x"]), hm.get("dyn_uly", hm["upper_lip_y"])
    cheek_f = hm["fp"]["cheek_full"]
    cheek_h = hm["fp"]["cheek_high"]
    ps = hm.get("profile_spec") or FACE_PROFILE_SPECS["divine_serene"]

    hollow_op = max(0.08, min(0.54, 0.24 - cheek_f * 0.14 + float(ps.get("hollow_boost", 0.0))))
    orb_op = float(ps.get("orb_shadow", 0.34))

    defs = (
        f'<clipPath id="{uid}_headC"><path d="{paths["head_d"]}"/></clipPath>'
        f'<clipPath id="{uid}_neckC"><path d="{paths["neck_d"]}"/></clipPath>'
        f'<linearGradient id="{uid}_skinG" x1="88%" y1="14%" x2="12%" y2="86%">'
        f'<stop offset="0%" stop-color="{light}"/>'
        f'<stop offset="38%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="76%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{shade}"/></linearGradient>'
        f'<linearGradient id="{uid}_backSh" x1="0%" y1="45%" x2="58%" y2="50%">'
        f'<stop offset="0%" stop-color="{INK_DEEP}" stop-opacity=".36"/>'
        f'<stop offset="52%" stop-color="{shade}" stop-opacity=".18"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="{uid}_subW" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{warm}" stop-opacity=".54"/>'
        f'<stop offset="55%" stop-color="{warm}" stop-opacity=".22"/>'
        f'<stop offset="100%" stop-color="{warm}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}_specH" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{HIGHLIGHT_CREAM}" stop-opacity=".62"/>'
        f'<stop offset="58%" stop-color="{light}" stop-opacity=".22"/>'
        f'<stop offset="100%" stop-color="{light}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}_orbSh" cx="55%" cy="45%" r="52%">'
        f'<stop offset="0%" stop-color="{SHADE_PLUM}" stop-opacity="{orb_op:.2f}"/>'
        f'<stop offset="62%" stop-color="{shade}" stop-opacity="{orb_op * 0.50:.2f}"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}_hollowSh" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{shade}" stop-opacity="{hollow_op:.2f}"/>'
        f'<stop offset="55%" stop-color="{shade}" stop-opacity="{hollow_op*0.48:.2f}"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{uid}_jawSh" x1="50%" y1="0%" x2="50%" y2="100%">'
        f'<stop offset="0%" stop-color="{shade}" stop-opacity="0"/>'
        f'<stop offset="55%" stop-color="{shade}" stop-opacity=".20"/>'
        f'<stop offset="100%" stop-color="{INK_DEEP}" stop-opacity=".28"/></linearGradient>'
        f'<linearGradient id="{uid}_neckCastSh" x1="45%" y1="0%" x2="55%" y2="100%">'
        f'<stop offset="0%" stop-color="{INK_DEEP}" stop-opacity=".40"/>'
        f'<stop offset="48%" stop-color="{shade}" stop-opacity=".22"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="0"/></linearGradient>'
    )

    zyg_x = ex - 22.0
    zyg_y = ey + 34.0 - cheek_h * 6.5
    chk_rx = 34.0 + max(-8.0, cheek_f * 9.0)
    chk_ry = 22.0 + max(-4.0, cheek_f * 5.0)
    hol_x = (zyg_x + gon_x) * 0.52 + 12.0
    hol_y = (zyg_y + gon_y) * 0.52 + 6.0

    spec_op = 0.88 if hm["face_profile"] == "goddess_noble" else 0.76
    orb_rx = 34.0 if hm["is_asura"] else 28.0
    orb_ry = 24.0 if hm["is_asura"] else 20.0

    shading_parts: List[str] = [
        f'<g clip-path="url(#{uid}_headC)" stroke="none">',
        f'<rect x="{ox - 20:.0f}" y="{ty - 10:.0f}" width="320" height="370" fill="url(#{uid}_backSh)"/>',
        # Temple plane subtle sculpt
        f'<ellipse cx="{ex - 36:.1f}" cy="{by - 12:.1f}" rx="26" ry="20" fill="{shade}" opacity=".16"/>',
        # Orbital socket depth
        f'<ellipse cx="{ex + 2:.1f}" cy="{ey - 4:.1f}" rx="{orb_rx:.1f}" ry="{orb_ry:.1f}" fill="url(#{uid}_orbSh)"/>',
        f'<ellipse cx="{ex - 16:.1f}" cy="{ey - 16:.1f}" rx="22" ry="11" transform="rotate(-10 {ex-16:.1f} {ey-16:.1f})" fill="url(#{uid}_orbSh)" opacity=".72"/>',
        # Zygomatic cheekbone specular & sub-malar hollow
        f'<ellipse cx="{zyg_x + 5:.1f}" cy="{zyg_y - 4:.1f}" rx="{chk_rx*0.86:.1f}" ry="15" fill="url(#{uid}_specH)" opacity="{spec_op:.2f}"/>',
        f'<ellipse cx="{hol_x:.1f}" cy="{hol_y:.1f}" rx="42" ry="24" transform="rotate(-24 {hol_x:.1f} {hol_y:.1f})" fill="url(#{uid}_hollowSh)"/>',
        # Warm subsurface cheek & nose tip flush
        f'<ellipse cx="{zyg_x + 8:.1f}" cy="{zyg_y + 12:.1f}" rx="{chk_rx:.1f}" ry="{chk_ry:.1f}" fill="url(#{uid}_subW)" opacity="{0.66 if (hm["is_female"] or hm["is_kid"]) else 0.44:.2f}"/>',
        f'<ellipse cx="{nx - 9:.1f}" cy="{ny + 2:.1f}" rx="14" ry="10" fill="url(#{uid}_subW)" opacity=".55"/>',
        # Under-nose, philtrum shadow, and mentolabial sulcus depth
        f'<ellipse cx="{sx - 4:.1f}" cy="{sy + 4:.1f}" rx="14" ry="6" transform="rotate(-8 {sx-4:.1f} {sy+4:.1f})" fill="{SHADE_UMBER}" opacity=".22"/>',
        f'<ellipse cx="{slx - 2:.1f}" cy="{sly + 1:.1f}" rx="12" ry="5.5" fill="{SHADE_UMBER}" opacity=".24"/>',
        f'<rect x="{ox:.0f}" y="{gon_y - 4:.0f}" width="280" height="62" fill="url(#{uid}_jawSh)"/>',
        # Forehead, brow crest, nasal ridge, philtrum ridge, and chin pad warm rim highlights
        f'<ellipse cx="{fx - 16:.1f}" cy="{fy + 16:.1f}" rx="28" ry="16" fill="url(#{uid}_specH)" opacity=".54"/>',
        f'<path d="M{fx - 3:.1f} {fy + 4:.1f} Q{bx + 1:.1f} {by - 10:.1f} {bx - 2:.1f} {by:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="5.0" opacity=".50" stroke-linecap="round"/>',
        f'<path d="M{gx + 3:.1f} {gy + 5:.1f} Q{(gx+nx)*0.5:.1f} {(gy+ny)*0.5 - 2:.1f} {nx - 3:.1f} {ny - 1:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="4.8" opacity=".60" stroke-linecap="round"/>',
        f'<path d="M{sx - 1.0:.1f} {sy + 2.0:.1f} Q{ulx - 4.0:.1f} {(sy + uly)*0.5:.1f} {ulx - 2.0:.1f} {uly - 2.0:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="2.6" opacity=".42" stroke-linecap="round"/>',
        f'<path d="M{cx - 4:.1f} {hm["chin_front_y"] - 6:.1f} Q{cx - 2:.1f} {hm["chin_front_y"] + 4:.1f} {cx - 6:.1f} {cy - 5:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>',
        # Warm-crayon occipital dome shading & sub-occipital nape hollow occlusion
        f'<ellipse cx="{ox + 26:.1f}" cy="{hm["occ_y"] + 46:.1f}" rx="44" ry="34" '
        f'transform="rotate(24 {ox + 26:.1f} {hm["occ_y"] + 46:.1f})" fill="{shade}" opacity=".26"/>',
        f'<ellipse cx="{hm["nape_x"] - 10:.1f}" cy="{hm["nape_y"] - 10:.1f}" rx="28" ry="18" '
        f'transform="rotate(28 {hm["nape_x"] - 10:.1f} {hm["nape_y"] - 10:.1f})" fill="{SHADE_UMBER}" opacity=".20"/>',
        f'<path d="M{ox + 18:.1f} {hm["occ_y"] - 42:.1f} Q{hm["crown_x"] - 24:.1f} {ty + 18:.1f} {hm["crown_x"] + 28:.1f} {ty + 16:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="4.6" opacity=".32" stroke-linecap="round"/>',
        '</g>',
    ]

    return defs, "".join(shading_parts)


# ---------------------------------------------------------------------------
# 7. ANATOMICAL SIDE-PROFILE FEATURES (NECK, EAR, EYE, BROW, NOSE, LIPS, TUSK, BEARD, MARKS)
# ---------------------------------------------------------------------------

def build_side_neck_svg(hm: Dict[str, Any], paths: Dict[str, Any], sk: Dict[str, str], uid: str = "sfa") -> str:
    """Render seamless anatomical neck with sub-occipital nape shadow, trapezius slope contour, SCM tendon, and clean outlines."""
    shade = sk["shade"]
    nbx, nfx = hm["neck_back_x"], hm["neck_front_x"]
    hy_y, nby = hm["hyoid_y"], hm["neck_bottom_y"]
    nape_x, nape_y = hm["nape_x"], hm["nape_y"]
    cerv_x = hm.get("cerv_x", nbx)
    cerv_y = hm.get("cerv_y", nape_y + (nby - nape_y) * 0.36)
    trap_x = hm.get("trap_slope_x", nbx - 20.0)
    trap_ridge_d = paths.get("trap_ridge_d", "")
    # Curved posterior neck & trapezius core shadow band following the S-curve
    post_sh_d = (
        f"M{nape_x - 16.0:.1f} {nape_y - 12.0:.1f} "
        f"L{nape_x + 24.0:.1f} {nape_y - 6.0:.1f} "
        f"C{cerv_x + 24.0:.1f} {cerv_y + 4.0:.1f} {trap_x + 36.0:.1f} {nby - 18.0:.1f} {trap_x + 28.0:.1f} {nby + 20.0:.1f} "
        f"L{trap_x - 18.0:.1f} {nby + 20.0:.1f} "
        f"C{trap_x + 2.0:.1f} {nby - 22.0:.1f} {cerv_x - 8.0:.1f} {cerv_y:.1f} {nape_x - 16.0:.1f} {nape_y - 12.0:.1f} Z"
    )
    trap_ridge_svg = (
        f'<path d="{trap_ridge_d}" fill="none" stroke="{shade}" stroke-width="3.0" opacity=".42" stroke-linecap="round"/>'
    ) if trap_ridge_d else ""
    return (
        f'<path d="{paths["neck_d"]}" fill="url(#{uid}_skinG)" stroke="none"/>'
        f'<g clip-path="url(#{uid}_neckC)" stroke="none">'
        f'<rect x="{min(nbx, trap_x) - 24:.0f}" y="{min(hm["gonial_y"], nape_y) - 28:.0f}" width="{(nfx - min(nbx, trap_x)) + 74:.0f}" height="92" '
        f'fill="url(#{uid}_neckCastSh)"/>'
        # Sub-occipital nape hollow cast shadow directly beneath the skull base
        f'<ellipse cx="{nape_x + 6.0:.1f}" cy="{nape_y + 8.0:.1f}" rx="24" ry="15" '
        f'transform="rotate(14 {nape_x + 6.0:.1f} {nape_y + 8.0:.1f})" fill="{SHADE_UMBER}" opacity=".26"/>'
        # Posterior cervical & trapezius slope warm-crayon form shadow
        f'<path d="{post_sh_d}" fill="{shade}" opacity=".32"/>'
        # Subtle warm rim bounce along posterior trapezius curve & anterior throat
        f'<path d="M{cerv_x + 6.0:.1f} {cerv_y + 6.0:.1f} Q{trap_x + 20.0:.1f} {nby - 22.0:.1f} {trap_x + 12.0:.1f} {nby - 6.0:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="3.4" opacity=".24" stroke-linecap="round"/>'
        f'<path d="M{nfx - 10:.1f} {hy_y + 12:.1f} Q{nfx + 2:.1f} {(hy_y+nby)*0.52:.1f} {nfx + 3:.1f} {nby - 8:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="5.5" opacity=".34" stroke-linecap="round"/>'
        '</g>'
        f'{trap_ridge_svg}'
        f'<path d="{paths["scm_d"]}" fill="none" stroke="{shade}" stroke-width="3.4" opacity=".46" stroke-linecap="round"/>'
        f'<path d="{paths["neck_back_d"]}" fill="none" stroke="{INK_PRIMARY}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="{paths["neck_front_d"]}" fill="none" stroke="{INK_PRIMARY}" stroke-width="6.5" stroke-linecap="round"/>'
    )


def _render_ornate_earring_svg(lx: float, ly: float, scale: float, style: Optional[str]) -> str:
    """Render an ornate Indian earring anchored precisely to earlobe point (lx, ly)."""
    st = str(style or "").lower().strip()
    if not st or st in ("none", "off", "false"):
        return ""
    s = _safe_num(scale, 1.0, 0.5, 1.6)
    if st in ("makara", "makara_kundala", "asura_ring"):
        # Coiled royal gold makara-kundala with ruby cabochon, dorsal fin curl & bead drop
        return (
            f'<g class="ornate-earring-makara">'
            # Pierced gold anchor stud
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{4.2*s:.1f}" fill="{GOLD_BASE}" stroke="{INK_PRIMARY}" stroke-width="{2.2*s:.1f}"/>'
            # Coiled makara-kundala crescent hoop
            f'<path d="M{lx - 2*s:.1f} {ly + 3*s:.1f} '
            f'C{lx - 15*s:.1f} {ly + 8*s:.1f} {lx - 17*s:.1f} {ly + 28*s:.1f} {lx - 2*s:.1f} {ly + 32*s:.1f} '
            f'C{lx + 14*s:.1f} {ly + 34*s:.1f} {lx + 20*s:.1f} {ly + 16*s:.1f} {lx + 11*s:.1f} {ly + 8*s:.1f} '
            f'Q{lx + 16*s:.1f} {ly + 3*s:.1f} {lx + 8*s:.1f} {ly + 2*s:.1f} '
            f'C{lx + 11*s:.1f} {ly + 14*s:.1f} {lx + 6*s:.1f} {ly + 23*s:.1f} {lx - 2*s:.1f} {ly + 22*s:.1f} '
            f'C{lx - 8*s:.1f} {ly + 21*s:.1f} {lx - 7*s:.1f} {ly + 10*s:.1f} {lx - 1*s:.1f} {ly + 6*s:.1f} Z" '
            f'fill="{GOLD_BASE}" stroke="{INK_PRIMARY}" stroke-width="{2.6*s:.1f}" stroke-linejoin="round"/>'
            # Gold highlight arc
            f'<path d="M{lx - 9*s:.1f} {ly + 15*s:.1f} Q{lx - 6*s:.1f} {ly + 27*s:.1f} {lx + 5*s:.1f} {ly + 27*s:.1f}" '
            f'fill="none" stroke="{GOLD_HI}" stroke-width="{2.4*s:.1f}" stroke-linecap="round"/>'
            # Ruby cabochon & hanging pearl bead
            f'<circle cx="{lx + 9*s:.1f}" cy="{ly + 16*s:.1f}" r="{3.6*s:.1f}" fill="{RUBY_RED}" stroke="{INK_PRIMARY}" stroke-width="{1.6*s:.1f}"/>'
            f'<circle cx="{lx + 8*s:.1f}" cy="{ly + 15*s:.1f}" r="{1.1*s:.1f}" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
            f'<circle cx="{lx - 1*s:.1f}" cy="{ly + 36*s:.1f}" r="{3.2*s:.1f}" fill="{PEARL_WARM}" stroke="{INK_PRIMARY}" stroke-width="{1.6*s:.1f}"/>'
            '</g>'
        )
    if st in ("jhumka", "devi_jhumka", "bell"):
        # Ornate Devi jhumka: floral gold stud + domed fluted bell + warm pearl fringe
        return (
            f'<g class="ornate-earring-jhumka">'
            # Lotus stud on lobe
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{5.5*s:.1f}" fill="{GOLD_BASE}" stroke="{INK_PRIMARY}" stroke-width="{2.2*s:.1f}"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{2.5*s:.1f}" fill="{RUBY_RED}" stroke="none"/>'
            f'<circle cx="{lx - 0.8*s:.1f}" cy="{ly - 0.8*s:.1f}" r="{0.9*s:.1f}" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
            # Connecting gold link
            f'<circle cx="{lx:.1f}" cy="{ly + 7.5*s:.1f}" r="{2.2*s:.1f}" fill="{GOLD_HI}" stroke="{INK_PRIMARY}" stroke-width="{1.4*s:.1f}"/>'
            # Domed jhumka bell canopy
            f'<path d="M{lx - 5.5*s:.1f} {ly + 11*s:.1f} '
            f'Q{lx:.1f} {ly + 7*s:.1f} {lx + 5.5*s:.1f} {ly + 11*s:.1f} '
            f'C{lx + 11*s:.1f} {ly + 16*s:.1f} {lx + 13*s:.1f} {ly + 24*s:.1f} {lx + 12*s:.1f} {ly + 27*s:.1f} '
            f'Q{lx:.1f} {ly + 30.5*s:.1f} {lx - 12*s:.1f} {ly + 27*s:.1f} '
            f'C{lx - 13*s:.1f} {ly + 24*s:.1f} {lx - 11*s:.1f} {ly + 16*s:.1f} {lx - 5.5*s:.1f} {ly + 11*s:.1f} Z" '
            f'fill="{GOLD_BASE}" stroke="{INK_PRIMARY}" stroke-width="{2.4*s:.1f}" stroke-linejoin="round"/>'
            # Engraved dome ribs & highlight
            f'<path d="M{lx - 9*s:.1f} {ly + 22*s:.1f} Q{lx:.1f} {ly + 25*s:.1f} {lx + 9*s:.1f} {ly + 22*s:.1f}" '
            f'fill="none" stroke="{GOLD_SH}" stroke-width="{1.8*s:.1f}" stroke-linecap="round"/>'
            f'<path d="M{lx - 3*s:.1f} {ly + 13*s:.1f} Q{lx - 5*s:.1f} {ly + 19*s:.1f} {lx - 4*s:.1f} {ly + 24*s:.1f}" '
            f'fill="none" stroke="{GOLD_HI}" stroke-width="{2.0*s:.1f}" stroke-linecap="round"/>'
            # Warm pearl fringe drops
            f'<circle cx="{lx - 8.5*s:.1f}" cy="{ly + 31*s:.1f}" r="{2.4*s:.1f}" fill="{PEARL_WARM}" stroke="{INK_PRIMARY}" stroke-width="{1.3*s:.1f}"/>'
            f'<circle cx="{lx - 3.0*s:.1f}" cy="{ly + 33*s:.1f}" r="{2.6*s:.1f}" fill="{PEARL_WARM}" stroke="{INK_PRIMARY}" stroke-width="{1.3*s:.1f}"/>'
            f'<circle cx="{lx + 3.0*s:.1f}" cy="{ly + 33*s:.1f}" r="{2.6*s:.1f}" fill="{PEARL_WARM}" stroke="{INK_PRIMARY}" stroke-width="{1.3*s:.1f}"/>'
            f'<circle cx="{lx + 8.5*s:.1f}" cy="{ly + 31*s:.1f}" r="{2.4*s:.1f}" fill="{PEARL_WARM}" stroke="{INK_PRIMARY}" stroke-width="{1.3*s:.1f}"/>'
            '</g>'
        )
    if st in ("rudraksha", "sage", "bead"):
        # Sacred rudraksha bead flush-seated via pierced gold lobe stud + gold suspension cap
        return (
            f'<g class="ornate-earring-rudraksha">'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{3.2*s:.1f}" fill="{GOLD_BASE}" stroke="{INK_PRIMARY}" stroke-width="{1.8*s:.1f}"/>'
            f'<path d="M{lx:.1f} {ly + 2.8*s:.1f} L{lx:.1f} {ly + 8.5*s:.1f}" '
            f'fill="none" stroke="{GOLD_BASE}" stroke-width="{2.2*s:.1f}" stroke-linecap="round"/>'
            f'<ellipse cx="{lx:.1f}" cy="{ly + 8.8*s:.1f}" rx="{3.6*s:.1f}" ry="{1.6*s:.1f}" fill="{GOLD_HI}" stroke="{INK_PRIMARY}" stroke-width="{1.2*s:.1f}"/>'
            f'<circle cx="{lx:.1f}" cy="{ly + 15.5*s:.1f}" r="{7.2*s:.1f}" fill="{RUDRAKSHA_BASE}" stroke="{INK_PRIMARY}" stroke-width="{2.4*s:.1f}"/>'
            f'<path d="M{lx - 4.4*s:.1f} {ly + 12*s:.1f} Q{lx - 1.0*s:.1f} {ly + 15.5*s:.1f} {lx - 3.6*s:.1f} {ly + 20*s:.1f} '
            f'M{lx + 3.8*s:.1f} {ly + 11.5*s:.1f} Q{lx + 1.2*s:.1f} {ly + 15.5*s:.1f} {lx + 4.0*s:.1f} {ly + 20*s:.1f}" '
            f'fill="none" stroke="{RUDRAKSHA_SH}" stroke-width="{1.6*s:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{lx - 2.2*s:.1f}" cy="{ly + 12.8*s:.1f}" r="{1.6*s:.1f}" fill="{RUDRAKSHA_HI}" stroke="none"/>'
            '</g>'
        )
    # Default: classic royal gold kundala ring
    return (
        f'<g class="ornate-earring-kundala">'
        f'<circle cx="{lx:.1f}" cy="{ly + 12*s:.1f}" r="{10.5*s:.1f}" fill="none" stroke="{INK_PRIMARY}" stroke-width="{5.6*s:.1f}"/>'
        f'<circle cx="{lx:.1f}" cy="{ly + 12*s:.1f}" r="{10.5*s:.1f}" fill="none" stroke="{GOLD_BASE}" stroke-width="{3.2*s:.1f}"/>'
        f'<path d="M{lx - 7*s:.1f} {ly + 8*s:.1f} A{10.5*s:.1f} {10.5*s:.1f} 0 0 0 {lx + 4*s:.1f} {ly + 21*s:.1f}" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="{1.8*s:.1f}" stroke-linecap="round"/>'
        '</g>'
    )


def build_side_ear_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    uid: str = "sfa",
    earring: Optional[str] = None,
) -> str:
    """Sculpted anatomical ear: outer helix rim, antihelix Y-fold, concha hollow, tragus, warm lobe & optional ornate earring."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    ex, ey = hm["ear_x"], hm["ear_y"]
    s = 0.86 if hm["is_kid"] else (0.92 if hm["is_female"] else (1.06 if hm.get("is_asura") else 1.0))
    shade = sk["shade"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    # Flush piercing anchor centered inside the earlobe flesh (zero floating earrings)
    lobe_x = ex + 1.5 * s
    lobe_y = ey + 25.5 * s
    earring_svg = _render_ornate_earring_svg(lobe_x, lobe_y, s, earring)
    return (
        f'<g class="side-ear">'
        # Seamless pre-auricular skin bridge seating ear root flush into temple/cheek
        f'<path d="M{ex + 10*s:.1f} {ey - 26*s:.1f} L{ex + 16*s:.1f} {ey - 20*s:.1f} '
        f'L{ex + 16*s:.1f} {ey + 22*s:.1f} L{ex + 10*s:.1f} {ey + 26*s:.1f} Z" '
        f'fill="url(#{uid}_skinG)" stroke="none"/>'
        f'<path d="M{ex + 10*s:.1f} {ey - 27*s:.1f} '
        f'C{ex - 10*s:.1f} {ey - 42*s:.1f} {ex - 27*s:.1f} {ey - 17*s:.1f} {ex - 21*s:.1f} {ey + 8*s:.1f} '
        f'C{ex - 17*s:.1f} {ey + 27*s:.1f} {ex - 5*s:.1f} {ey + 38*s:.1f} {ex + 6*s:.1f} {ey + 34*s:.1f} '
        f'Q{ex + 13*s:.1f} {ey + 30*s:.1f} {ex + 13*s:.1f} {ey + 19*s:.1f}" '
        f'fill="url(#{uid}_skinG)" stroke="{INK_PRIMARY}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
        # Outer helix rim highlight
        f'<path d="M{ex + 5*s:.1f} {ey - 28*s:.1f} C{ex - 11*s:.1f} {ey - 35*s:.1f} {ex - 21*s:.1f} {ey - 14*s:.1f} {ex - 17*s:.1f} {ey + 8*s:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="{2.6*s:.1f}" opacity=".50" stroke-linecap="round"/>'
        # Warm subsurface earlobe flush
        f'<ellipse cx="{ex - 1*s:.1f}" cy="{ey + 25*s:.1f}" rx="{9.5*s:.1f}" ry="{8.5*s:.1f}" fill="{warm}" opacity=".38" stroke="none"/>'
        # Deep concha bowl shadow
        f'<ellipse cx="{ex - 1*s:.1f}" cy="{ey + 4*s:.1f}" rx="{9.5*s:.1f}" ry="{14.5*s:.1f}" fill="{shade}" opacity=".46" stroke="none"/>'
        f'<ellipse cx="{ex + 2*s:.1f}" cy="{ey + 5*s:.1f}" rx="{5.0*s:.1f}" ry="{8.5*s:.1f}" fill="{SHADE_UMBER}" opacity=".24" stroke="none"/>'
        # Antihelix ridge & upper crus
        f'<path d="M{ex + 5*s:.1f} {ey - 19*s:.1f} C{ex - 12*s:.1f} {ey - 23*s:.1f} {ex - 14*s:.1f} {ey + 8*s:.1f} {ex - 3*s:.1f} {ey + 21*s:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="{4.0*s:.1f}" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M{ex - 8*s:.1f} {ey - 10*s:.1f} Q{ex - 1*s:.1f} {ey - 15*s:.1f} {ex + 4*s:.1f} {ey - 10*s:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="{2.6*s:.1f}" opacity=".64" stroke-linecap="round"/>'
        # Tragus & intertragic notch
        f'<path d="M{ex + 10*s:.1f} {ey - 5*s:.1f} Q{ex + 1*s:.1f} {ey + 4*s:.1f} {ex + 8*s:.1f} {ey + 14*s:.1f} '
        f'Q{ex + 4*s:.1f} {ey + 21*s:.1f} {ex - 1*s:.1f} {ey + 20*s:.1f}" '
        f'fill="none" stroke="{INK_CRAYON}" stroke-width="{3.0*s:.1f}" opacity=".70" stroke-linecap="round"/>'
        f'{earring_svg}'
        '</g>'
    )


def build_side_hairline_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: str = HAIR_ESPRESSO,
) -> str:
    """Smooth temple hairline, rounded occipital crown seating & tapered nape hairline in side profile."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    h_base, h_sh, h_hi = _resolve_hair_tones(hair_color, is_elder=hm.get("is_elder", False))
    fx, fy = hm["fore_top_x"], hm["fore_top_y"]
    ex, ey = hm["ear_x"], hm["ear_y"]
    bx, by = hm["brow_x"], hm["brow_y"]
    ox, oy = hm["occ_x"], hm["occ_y"]
    obx = hm.get("occ_base_x", ox + 33.0)
    oby = hm.get("occ_base_y", oy + 70.0)
    top_y = hm["top_y"]
    crown_x = hm["crown_x"]
    nape_x, nape_y = hm["nape_x"], hm["nape_y"]

    # Archetype-calibrated occipital hair lift & clean nape taper seating
    vol = 4.5 if hm["is_female"] else (5.5 if hm["is_elder"] else (3.0 if hm.get("is_asura") else 3.8))
    nape_seat_x = nape_x + (3.0 if hm["is_female"] else (1.5 if hm["is_elder"] else 2.0))
    nape_seat_y = nape_y + (3.0 if hm["is_elder"] else (1.0 if hm.get("is_asura") else -2.0))
    sb_y = ey + (10.0 if hm["is_female"] else (22.0 if hm["is_elder"] else 16.0))

    hair_cap_d = (
        f"M{nape_seat_x:.1f} {nape_seat_y:.1f} "
        f"C{nape_x - 6.5:.1f} {nape_y - 14.0:.1f} {obx + 10.0:.1f} {oby + 17.0:.1f} {obx - vol*0.5:.1f} {oby + 1.0:.1f} "
        f"C{obx - 22.0:.1f} {oby - 16.0:.1f} {ox - 4.0 - vol:.1f} {oy + 42.0:.1f} {ox - vol:.1f} {oy:.1f} "
        f"C{ox + 1.0 - vol*0.6:.1f} {oy - 68.0:.1f} {crown_x - 76.0:.1f} {top_y - vol*0.7:.1f} {crown_x:.1f} {top_y - vol:.1f} "
        f"C{crown_x + 64.0:.1f} {top_y - vol*0.6:.1f} {fx - 10.0:.1f} {top_y + 14.0:.1f} {fx + 1.0:.1f} {fy + 6.0:.1f} "
        f"C{fx - 14.0:.1f} {fy + 16.0:.1f} {ex + 44.0:.1f} {by - 28.0:.1f} {ex + 32.0:.1f} {by - 6.0:.1f} "
        f"C{ex + 22.0:.1f} {ey - 22.0:.1f} {ex + 20.0:.1f} {ey - 6.0:.1f} {ex + 16.0:.1f} {sb_y:.1f} "
        f"Q{ex + 8.0:.1f} {sb_y - 4.0:.1f} {ex + 8.0:.1f} {ey - 26.0:.1f} "
        f"C{ex - 16.0:.1f} {ey - 40.0:.1f} {ex - 32.0:.1f} {ey - 10.0:.1f} {ex - 25.0:.1f} {ey + 24.0:.1f} "
        f"C{ex - 21.0:.1f} {ey + 40.0:.1f} {nape_x - 2.0:.1f} {nape_y - 16.0:.1f} {nape_seat_x:.1f} {nape_seat_y:.1f} Z"
    )
    return (
        f'<g class="side-hairline">'
        f'<path d="{hair_cap_d}" fill="{h_base}" stroke="{INK_PRIMARY}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Warm specular crown-to-occiput parallel flow strokes (zero harsh crossing)
        f'<path d="M{ox + 20.0:.1f} {oy - 42.0:.1f} Q{crown_x + 6.0:.1f} {top_y + 15.0:.1f} {fx - 16.0:.1f} {fy + 8.0:.1f}" '
        f'fill="none" stroke="{h_hi}" stroke-width="4.2" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M{ox + 12.0:.1f} {oy + 2.0:.1f} Q{ox + 14.0:.1f} {oy - 32.0:.1f} {ox + 34.0:.1f} {oy - 58.0:.1f}" '
        f'fill="none" stroke="{h_hi}" stroke-width="3.0" opacity=".34" stroke-linecap="round"/>'
        f'<path d="M{ex + 22.0:.1f} {by - 20.0:.1f} Q{ex + 16.0:.1f} {ey - 16.0:.1f} {ex + 14.0:.1f} {sb_y - 4.0:.1f}" '
        f'fill="none" stroke="{h_hi}" stroke-width="2.6" opacity=".46" stroke-linecap="round"/>'
        # Sub-occipital nape shadow contour following rounded skull base into nape hollow
        f'<path d="M{ox + 14.0:.1f} {oy + 20.0:.1f} Q{obx + 4.0:.1f} {oby - 6.0:.1f} {nape_seat_x - 4.0:.1f} {nape_seat_y - 8.0:.1f}" '
        f'fill="none" stroke="{h_sh}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
        '</g>'
    )


def build_side_forehead_mark_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    tilak: Optional[str] = None,
    bindi: bool = False,
    third_eye: bool = False,
) -> str:
    """
    Perspective-foreshortened forehead marks (tilak, tripundra, namam, bindi, third_eye)
    seated strictly along the anterior forehead slope so nothing floats off the brow in side view.
    """
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    t_style = str(tilak or "").lower().strip()
    if not t_style and not bindi and not third_eye:
        return ""

    fx, fy = hm["fore_top_x"], hm["fore_top_y"]
    bx, by = hm["brow_x"], hm["brow_y"]
    # Exact forehead slope tangent angle (for true perspective-aligned marks seated inside contour)
    slope_deg = math.degrees(math.atan2(by - fy, bx - fx)) - 90.0

    # Point along forehead curve at parameter t in [0, 1] from brow (0) up to hairline (1)
    # Includes subtle outward cranial convexity so marks hug the curved forehead cleanly without clipping the ink rim
    def _fore_pt(t: float, inset: float = 6.2) -> Tuple[float, float]:
        bulge = 2.4 * math.sin(math.pi * max(0.0, min(1.0, t)))
        x = bx + (fx - bx) * t + bulge - inset
        y = by + (fy - by) * t
        return x, y

    parts: List[str] = ['<g class="side-forehead-mark">']

    if t_style in ("namam", "vaishnava", "urdhvapundra"):
        # Perspective-foreshortened vertical white U-tilak hugging the brow curve + crimson srichurnam center
        x0, y0 = _fore_pt(0.10, inset=6.4)
        x1, y1 = _fore_pt(0.56, inset=7.2)
        parts.append(
            f'<path d="M{x1 - 4.2:.1f} {y1:.1f} Q{(x0 + x1)*0.5 - 3.2:.1f} {(y0 + y1)*0.5:.1f} {x0 - 3.8:.1f} {y0:.1f} '
            f'Q{x0 - 0.8:.1f} {y0 + 3.0:.1f} {x0 + 0.8:.1f} {y0 - 0.5:.1f} '
            f'Q{(x0 + x1)*0.5 + 1.0:.1f} {(y0 + y1)*0.5:.1f} {x1 + 0.4:.1f} {y1 + 1.0:.1f}" '
            f'fill="none" stroke="{VIBHUTI_WARM}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{x1 - 1.8:.1f} {y1 + 3.5:.1f} Q{(x0 + x1)*0.5 - 1.0:.1f} {(y0 + y1)*0.5 + 1.0:.1f} {x0 - 1.4:.1f} {y0 - 0.5:.1f}" '
            f'fill="none" stroke="{RUBY_RED}" stroke-width="2.3" stroke-linecap="round"/>'
        )
    elif t_style in ("tripundra", "shaiva", "vibhuti"):
        # 3 curved horizontal vibhuti bands wrapping backward around the temple contour
        for idx, t_h in enumerate((0.15, 0.31, 0.47)):
            px, py = _fore_pt(t_h, inset=5.8)
            span = 24.0 - idx * 1.6
            parts.append(
                f'<path d="M{px - span:.1f} {py + 2.2:.1f} Q{px - span*0.42:.1f} {py - 1.4:.1f} {px:.1f} {py:.1f}" '
                f'fill="none" stroke="{VIBHUTI_WARM}" stroke-width="3.6" opacity=".94" stroke-linecap="round"/>'
            )
        if not third_eye:
            dx, dy = _fore_pt(0.30, inset=6.6)
            parts.append(
                f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="2.4" ry="3.8" '
                f'transform="rotate({slope_deg:.1f} {dx:.1f} {dy:.1f})" fill="{RUBY_RED}" stroke="{INK_CRAYON}" stroke-width="1.0"/>'
            )
    elif t_style in ("tilak", "chandan", "shakta", "royal"):
        # Elongated teardrop chandan/kumkum tilak tangent-aligned & seated flush inside the brow plane
        x0, y0 = _fore_pt(0.11, inset=6.6)
        x1, y1 = _fore_pt(0.47, inset=7.4)
        fill_c = CHANDAN_SAFFRON if t_style == "chandan" else RUBY_RED
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f} C{x1 + 2.4:.1f} {(y0 + y1)*0.5:.1f} {x0 + 2.2:.1f} {y0 + 1.6:.1f} {x0:.1f} {y0 + 1.2:.1f} '
            f'C{x0 - 3.4:.1f} {y0 + 0.4:.1f} {x1 - 4.0:.1f} {(y0 + y1)*0.5:.1f} {x1:.1f} {y1:.1f} Z" '
            f'fill="{fill_c}" stroke="{INK_CRAYON}" stroke-width="1.2"/>'
        )

    if bindi:
        bx_m, by_m = _fore_pt(0.14, inset=6.4)
        parts.append(
            f'<ellipse cx="{bx_m:.1f}" cy="{by_m:.1f}" rx="2.4" ry="4.8" '
            f'transform="rotate({slope_deg:.1f} {bx_m:.1f} {by_m:.1f})" fill="{RUBY_RED}" stroke="{INK_PRIMARY}" stroke-width="1.2"/>'
            f'<circle cx="{bx_m - 0.5:.1f}" cy="{by_m - 1.3:.1f}" r="0.9" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
        )

    if third_eye:
        tx, ty = _fore_pt(0.32, inset=6.8)
        parts.append(
            f'<g transform="rotate({slope_deg:.1f} {tx:.1f} {ty:.1f})">'
            f'<path d="M{tx:.1f} {ty - 12.0:.1f} Q{tx + 4.4:.1f} {ty:.1f} {tx:.1f} {ty + 12.0:.1f} '
            f'Q{tx - 4.6:.1f} {ty:.1f} {tx:.1f} {ty - 12.0:.1f} Z" '
            f'fill="{SCLERA_ASURA if hm.get("is_asura") else SCLERA_WARM}" stroke="{INK_PRIMARY}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<ellipse cx="{tx + 0.4:.1f}" cy="{ty:.1f}" rx="1.9" ry="4.8" fill="{IRIS_ASURA}" stroke="none"/>'
            f'<ellipse cx="{tx + 0.6:.1f}" cy="{ty:.1f}" rx="1.0" ry="2.4" fill="{INK_DEEP}" stroke="none"/>'
            f'<circle cx="{tx + 1.0:.1f}" cy="{ty - 1.8:.1f}" r="1.0" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
            '</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def build_side_eye_brow_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    uid: str = "sfa",
    expression: str = "calm",
    hair_color: str = HAIR_ESPRESSO,
    blink: float = 0.0,
    brow_dy: float = 0.0,
) -> str:
    """True foreshortened side-profile almond/lotus eye & sculpted tapering brow with smooth blink (0.0 -> 1.0)."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    ex, ey = hm["eye_x"], hm["eye_y"]
    bx, by = hm["brow_x"], hm["brow_y"]
    is_f = hm["is_female"]
    is_kid = hm["is_kid"]
    is_asura = hm.get("is_asura", False)
    ps = hm.get("profile_spec") or FACE_PROFILE_SPECS["divine_serene"]
    shade = sk["shade"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    bcol, _, bhi = _resolve_hair_tones(hair_color, is_elder=hm.get("is_elder", False))

    expr = str(expression or "calm").lower()
    brow_tilt = 7.5 if is_asura else 0.0
    brow_lift = (3.5 if is_asura else 0.0) + _safe_num(brow_dy, 0.0, -24.0, 24.0)
    eye_h = 13.5 if is_kid else (12.8 if is_f else (10.2 if is_asura else 11.2))
    if expr in ("angry", "fierce_raudra", "fierce"):
        brow_tilt = max(brow_tilt, 8.5)
        brow_lift += 3.5
        eye_h *= 0.86
    elif expr in ("stern", "scheming"):
        brow_tilt = max(brow_tilt, 5.5)
        brow_lift += 2.0
        eye_h *= 0.90
    elif expr in ("sad", "worried", "weeping", "cry"):
        brow_tilt = -6.5
        brow_lift -= 1.5
    elif expr in ("surprised", "awe_wonder", "shocked", "excited"):
        brow_lift -= 6.5
        eye_h *= 1.24
    elif expr in ("devotional", "meditative", "sleepy"):
        eye_h *= 0.55

    # Sculpted tapering eyebrow with fine layered hair-stroke highlights
    arch_boost = -3.8 if is_f else (0.0 if not is_asura else 1.5)
    b_x0, b_y0 = ex - 27.0, by + 2.5 + brow_lift - brow_tilt * 0.42
    b_xm, b_ym = ex + 2.0, by - 5.5 + arch_boost + brow_lift + brow_tilt * 0.08
    b_x1, b_y1 = bx - 3.0, by + 1.5 + brow_lift + brow_tilt * 0.72
    bw = max(3.8, (5.4 if is_f else (4.8 if is_kid else 8.4)) + float(ps.get("brow_heavy", 0.0)))
    brow_svg = (
        f'<g class="side-brow">'
        f'<path d="M{b_x0:.1f} {b_y0 + 1.2:.1f} '
        f'Q{b_xm:.1f} {b_ym - bw*0.58:.1f} {b_x1:.1f} {b_y1 - bw*0.48:.1f} '
        f'Q{b_x1 + 2.2:.1f} {b_y1 + bw*0.32:.1f} {b_x1 - 3.2:.1f} {b_y1 + bw*0.52:.1f} '
        f'Q{b_xm:.1f} {b_ym + bw*0.38:.1f} {b_x0:.1f} {b_y0 + 1.8:.1f} Z" '
        f'fill="{bcol}" stroke="{INK_CRAYON}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<path d="M{b_x0 + 6.0:.1f} {b_y0 - 0.5:.1f} Q{b_xm:.1f} {b_ym - bw*0.22:.1f} {b_x1 - 5.0:.1f} {b_y1 - bw*0.14:.1f}" '
        f'fill="none" stroke="{bhi}" stroke-width="1.8" opacity=".52" stroke-linecap="round"/>'
        '</g>'
    )

    bl = _safe_num(blink, 0.0, 0.0, 1.0)
    if expr == "meditative" or bl >= 0.88:
        lash_cl = (
            f'<path d="M{ex + 13:.1f} {ey + 2.0:.1f} Q{ex + 19:.1f} {ey + 0.5:.1f} {ex + 22:.1f} {ey - 2.8:.1f}" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="3.0" stroke-linecap="round"/>'
        ) if is_f else ""
        eye_svg = (
            f'<path d="M{ex - 17:.1f} {ey - 6:.1f} Q{ex + 1:.1f} {ey - 12.5:.1f} {ex + 15:.1f} {ey - 4:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="2.6" opacity=".60" stroke-linecap="round"/>'
            f'<path d="M{ex - 18:.1f} {ey + 1:.1f} Q{ex + 2:.1f} {ey + 10.5:.1f} {ex + 16:.1f} {ey + 2:.1f}" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="5.0" stroke-linecap="round"/>'
            + lash_cl
        )
        return brow_svg + eye_svg

    open_f = 1.0 - bl * 0.84
    eff_h = eye_h * open_f
    x_back = ex - (15.5 if is_kid else 19.0)
    x_up_f = ex + (11.5 if is_kid else 13.8)
    x_lo_f = ex + (8.8 if is_kid else 10.8)
    y_up = ey - eff_h * 0.90
    y_lo = ey + eye_h * (0.74 * open_f + 0.14 * (1.0 - open_f))

    # Graceful almond/lotus eye contour
    eye_d = (
        f"M{x_back:.1f} {ey + 1.8:.1f} "
        f"C{x_back + 6.0:.1f} {y_up - 4.2:.1f} {ex + 4.5:.1f} {y_up - 3.6:.1f} {x_up_f:.1f} {ey - 3.2 * open_f:.1f} "
        f"Q{x_up_f + 2.4:.1f} {ey + 2.6:.1f} {x_lo_f:.1f} {y_lo:.1f} "
        f"C{ex + 1.0:.1f} {y_lo + 3.0:.1f} {x_back + 6.0:.1f} {y_lo + 1.8:.1f} {x_back:.1f} {ey + 1.8:.1f} Z"
    )
    cid = f"{uid}_seyeC"
    ix = x_up_f - 5.2
    iy = ey + 0.4
    irx = 5.0 if is_kid else (4.8 if is_f else 4.6)
    iry = min(eye_h * 0.86, 10.2 if is_kid else 9.4)

    sclera_col = SCLERA_ASURA if is_asura else SCLERA_WARM
    iris_body = IRIS_ASURA if is_asura else IRIS_MID

    lashes = ""
    if is_f:
        # Expressive winged lotus upper-lash sweep + outer kajal flick
        lashes = (
            f'<path d="M{x_back - 3.5:.1f} {ey + 1.2:.1f} Q{x_back + 2.0:.1f} {ey + 3.0:.1f} {x_back + 5.0:.1f} {ey + 1.0:.1f}" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M{x_up_f - 1.5:.1f} {ey - 3.8*open_f:.1f} q7 -4.5 11.5 -10.5 '
            f'M{x_up_f - 5.5:.1f} {ey - 5.8*open_f:.1f} q6 -5.5 9.5 -11.0" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.9" stroke-linecap="round"/>'
        )
    elif is_kid:
        lashes = (
            f'<path d="M{x_up_f - 1.5:.1f} {ey - 3.5*open_f:.1f} q5.5 -3.5 8.5 -6.8" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.5" stroke-linecap="round"/>'
        )
    else:
        lashes = (
            f'<path d="M{x_up_f - 1.0:.1f} {ey - 3.2*open_f:.1f} q4.5 -2.2 7.0 -4.8" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.2" stroke-linecap="round"/>'
        )

    eye_svg = (
        f'<g class="side-eye">'
        # Upper eyelid crease & subtle lower lid fold
        f'<path d="M{x_back + 1.0:.1f} {y_up - 3.5:.1f} Q{ex - 1.0:.1f} {y_up - 11.2:.1f} {x_up_f + 1.2:.1f} {ey - 8.8*open_f:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="2.8" opacity=".66" stroke-linecap="round"/>'
        f'<path d="M{x_back + 4.0:.1f} {y_lo + 4.8:.1f} Q{ex:.1f} {y_lo + 7.8:.1f} {x_lo_f:.1f} {y_lo + 4.6:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
        f'<clipPath id="{cid}"><path d="{eye_d}"/></clipPath>'
        f'<path d="{eye_d}" fill="{sclera_col}" stroke="{INK_PRIMARY}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<g clip-path="url(#{cid})" stroke="none">'
        # Subtle inner-canthus warm tint & upper lid cast shadow
        f'<circle cx="{x_back + 2.5:.1f}" cy="{ey + 1.6:.1f}" r="3.4" fill="{warm}" opacity=".42"/>'
        f'<rect x="{x_back - 2:.0f}" y="{y_up - 4:.0f}" width="42" height="{max(3.0, eff_h*0.48):.1f}" fill="{SHADE_PLUM}" opacity=".26"/>'
        # Multi-layered lotus iris + honey lower crescent + deep pupil
        f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{irx:.1f}" ry="{iry:.1f}" fill="{IRIS_DEEP}"/>'
        f'<ellipse cx="{ix:.1f}" cy="{iy + 0.5:.1f}" rx="{irx*0.80:.1f}" ry="{iry*0.82:.1f}" fill="{iris_body}"/>'
        f'<ellipse cx="{ix:.1f}" cy="{iy + iry*0.32:.1f}" rx="{irx*0.58:.1f}" ry="{iry*0.30:.1f}" fill="{IRIS_GLOW}" opacity=".78"/>'
        f'<ellipse cx="{ix + 0.6:.1f}" cy="{iy:.1f}" rx="{irx*0.44:.1f}" ry="{iry*0.48:.1f}" fill="{INK_DEEP}"/>'
        # Twin warm-ivory specular glints (never pure white #ffffff)
        f'<circle cx="{ix + 1.6:.1f}" cy="{iy - 3.0:.1f}" r="2.4" fill="{SCLERA_WARM}"/>'
        f'<circle cx="{ix - 1.2:.1f}" cy="{iy + 2.5:.1f}" r="1.2" fill="{HIGHLIGHT_IVORY}" opacity=".88"/>'
        '</g>'
        # Crisp bold upper lash rim
        f'<path d="M{x_back - 1.5:.1f} {ey + 1.4:.1f} C{x_back + 5.5:.1f} {y_up - 4.4:.1f} {ex + 4.5:.1f} {y_up - 3.8:.1f} {x_up_f + 1.8:.1f} {ey - 3.4*open_f:.1f}" '
        f'fill="none" stroke="{INK_PRIMARY}" stroke-width="5.4" stroke-linecap="round"/>'
        + lashes
        + '</g>'
    )
    return brow_svg + eye_svg


def build_side_nose_wing_svg(hm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Sculpted nasal alar wing (ala), alar crease, foreshortened nostril & warm tip highlight across ALL 6 nose_styles."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    nx, ny = hm["nose_x"], hm["nose_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]
    ns = hm["nose_style"]
    shade = sk["shade"]

    if hm.get("is_asura"):
        wing_back, wing_h, nos_rx, nos_ry = 26.5, 14.5, 7.0, 3.6
    elif ns == "broad":
        wing_back, wing_h, nos_rx, nos_ry = 25.0, 13.2, 6.2, 3.1
    elif ns == "button":
        wing_back, wing_h, nos_rx, nos_ry = 14.5, 7.8, 3.4, 2.0
    elif ns == "upturned":
        wing_back, wing_h, nos_rx, nos_ry = 16.0, 8.4, 3.9, 2.3
    elif ns in ("aquiline", "roman"):
        wing_back, wing_h, nos_rx, nos_ry = 21.0, 10.4, 4.8, 2.3
    else:
        wing_back, wing_h, nos_rx, nos_ry = 18.8, 9.6, 4.2, 2.2

    if hm["is_kid"]:
        wing_back *= 0.78
        wing_h *= 0.78
        nos_rx *= 0.76
        nos_ry *= 0.80

    ala_x = max(sx - 7.5, nx - wing_back)
    ala_y = sy - 2.0
    nos_x = ala_x + wing_back * 0.42
    nos_y = sy - 1.2

    return (
        f'<g class="side-nose-wing">'
        # Soft alar base & crease cast shadow
        f'<ellipse cx="{ala_x + 3.5:.1f}" cy="{ala_y + 2.0:.1f}" rx="{wing_back*0.38:.1f}" ry="{wing_h*0.34:.1f}" fill="{shade}" opacity=".24" stroke="none"/>'
        # Sculpted organic alar wing contour (graceful C-curl tucking toward subnasale)
        f'<path d="M{ala_x + 1.2:.1f} {ala_y - wing_h*0.58:.1f} '
        f'C{ala_x - 4.8:.1f} {ala_y - 0.4:.1f} {ala_x + 2.0:.1f} {ala_y + 5.6:.1f} {ala_x + 12.8:.1f} {ala_y + 1.8:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="3.4" opacity=".84" stroke-linecap="round"/>'
        # Subtle warm alar dome highlight + supratip lobule specular
        f'<path d="M{ala_x + 2.4:.1f} {ala_y - wing_h*0.30:.1f} Q{ala_x + 6.4:.1f} {ala_y - 3.8:.1f} {ala_x + 11.0:.1f} {ala_y - 1.2:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
        f'<ellipse cx="{nx - 5.4:.1f}" cy="{ny - 1.0:.1f}" rx="3.5" ry="2.2" fill="{HIGHLIGHT_CREAM}" opacity=".50" stroke="none"/>'
        # Tapered teardrop nostril recess tucked naturally beneath the alar rim
        f'<path d="M{nos_x - nos_rx*1.05:.1f} {nos_y + 0.6:.1f} '
        f'Q{nos_x - nos_rx*0.15:.1f} {nos_y - nos_ry*1.25:.1f} {nos_x + nos_rx*1.05:.1f} {nos_y - 0.6:.1f} '
        f'Q{nos_x + nos_rx*0.10:.1f} {nos_y + nos_ry*1.05:.1f} {nos_x - nos_rx*1.05:.1f} {nos_y + 0.6:.1f} Z" '
        f'fill="{SHADE_UMBER}" opacity=".80" stroke="none"/>'
        '</g>'
    )


def build_side_mouth_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    expression: str = "calm",
    viseme: Optional[str] = None,
    mouth_open: float = 0.0,
) -> str:
    """Anatomical side-profile lips (Cupid's bow upper lip, shaded lower lip), open viseme cavity, and oral commissure."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    ulx = hm.get("dyn_ulx", hm["upper_lip_x"])
    uly = hm.get("dyn_uly", hm["upper_lip_y"])
    mx, my = hm["mouth_x"], hm["mouth_y"]
    llx = hm.get("dyn_llx", hm["lower_lip_x"])
    lly = hm.get("dyn_lly", hm["lower_lip_y"])
    expr = str(expression or "calm").lower()
    vis, mo = _viseme_to_mouth_open(viseme or hm.get("viseme"), max(_safe_num(mouth_open, 0.0), _safe_num(hm.get("mouth_open", 0.0))))

    if hm.get("is_asura"):
        lip_col = LIP_ASURA
    elif hm["is_kid"]:
        lip_col = LIP_CHILD
    elif hm["is_elder"]:
        lip_col = LIP_ELDER
    elif hm["is_female"]:
        lip_col = LIP_FEMALE
    else:
        lip_col = LIP_MALE

    lip_up = _mix(lip_col, 0.82)
    lip_lo_sh = _mix(lip_col, 0.88)
    corner_x = mx - (13.0 if hm["is_kid"] else 18.5)

    if mo > 0.04:
        chin_drop = hm.get("dyn_chin_drop", mo * 24.0)
        cav_top = uly + 2.5
        cav_bot = lly - 3.5
        mouth_back_x = mx - (14.0 if vis in ("ah", "ee", "shout") else 10.0) * mo
        mouth_back_y = my + chin_drop * 0.34
        cav_d = (
            f"M{ulx - 1.5:.1f} {cav_top:.1f} "
            f"Q{mouth_back_x - 3.0:.1f} {mouth_back_y:.1f} {llx - 1.5:.1f} {cav_bot:.1f} "
            f"L{ulx - 5.0:.1f} {cav_bot - 1.5:.1f} L{ulx - 1.5:.1f} {cav_top:.1f} Z"
        )
        teeth = ""
        if vis in ("ah", "ee", "fierce", "shout") or mo >= 0.30:
            th = 6.8 if mo >= 0.65 else 5.2
            teeth = (
                f'<path d="M{ulx - 3.0:.1f} {cav_top + 1.0:.1f} L{mouth_back_x + 11.0:.1f} {cav_top + 2.5:.1f} '
                f'L{mouth_back_x + 12.5:.1f} {cav_top + th + 2.0:.1f} L{ulx - 4.0:.1f} {cav_top + th:.1f} Z" '
                f'fill="{SCLERA_WARM}" stroke="none"/>'
            )
        tongue = ""
        if vis in ("ah", "surprised", "shout") or mo >= 0.60:
            tongue = (
                f'<ellipse cx="{mouth_back_x + 11.5:.1f}" cy="{cav_bot - 3.8:.1f}" '
                f'rx="8.5" ry="4.5" fill="{TONGUE_WARM}" stroke="none"/>'
            )
        return (
            f'<g class="side-mouth-open">'
            f'<path d="{cav_d}" fill="{MOUTH_INTERIOR}" stroke="none"/>'
            f'{teeth}{tongue}'
            f'<path d="M{ulx - 0.5:.1f} {uly:.1f} Q{mx - 2.0:.1f} {uly - 2.0:.1f} {mouth_back_x + 2.0:.1f} {my + 2.0:.1f} '
            f'Q{mx + 1.0:.1f} {my + 2.0:.1f} {ulx - 1.5:.1f} {uly + 4.5:.1f} Z" fill="{lip_up}" opacity=".88" stroke="none"/>'
            f'<path d="M{llx - 0.5:.1f} {lly + 2.0:.1f} Q{mx - 2.0:.1f} {lly + 5.0:.1f} {mouth_back_x + 3.0:.1f} {lly - 4.5:.1f} '
            f'Q{mx + 1.0:.1f} {lly - 4.5:.1f} {llx - 1.5:.1f} {lly - 2.5:.1f} Z" fill="{lip_col}" opacity=".90" stroke="none"/>'
            f'<ellipse cx="{llx - 5.0:.1f}" cy="{lly - 1.2:.1f}" rx="3.8" ry="1.8" fill="{HIGHLIGHT_CREAM}" opacity=".48" stroke="none"/>'
            f'<path d="M{ulx - 1.0:.1f} {cav_top:.1f} Q{mouth_back_x - 2.0:.1f} {mouth_back_y:.1f} {llx - 1.0:.1f} {cav_bot:.1f}" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="3.2" stroke-linecap="round"/>'
            '</g>'
        )

    corner_dy = -5.8 if (expr in ("smile", "joy", "triumphant", "smirk_mischief") or vis == "smile") else (
        5.0 if (expr in ("sad", "stern", "worried", "angry", "fierce_raudra") or vis == "stern" or hm.get("is_asura")) else -1.5
    )

    return (
        f'<g class="side-mouth">'
        # Upper lip (deeper shadowed plane with Cupid's bow sweep)
        f'<path d="M{ulx - 0.6:.1f} {uly + 0.6:.1f} '
        f'C{mx + 1.5:.1f} {uly + 2.8:.1f} {mx - 4.0:.1f} {uly + 3.6:.1f} {corner_x + 4.0:.1f} {my + corner_dy*0.62:.1f} '
        f'Q{mx + 1.0:.1f} {my + 1.2:.1f} {mx + 4.2:.1f} {my:.1f} '
        f'Q{ulx + 1.4:.1f} {my - 2.6:.1f} {ulx - 0.6:.1f} {uly + 0.6:.1f} Z" '
        f'fill="{lip_up}" opacity=".88" stroke="none"/>'
        # Lower lip (full warm-lit pillow + underside shadow + specular sheen)
        f'<path d="M{mx + 3.6:.1f} {my + 0.5:.1f} '
        f'Q{mx - 3.0:.1f} {my + 2.2:.1f} {corner_x + 4.5:.1f} {my + corner_dy*0.52 + 1.0:.1f} '
        f'Q{mx - 1.0:.1f} {lly + 5.6:.1f} {llx - 1.2:.1f} {lly + 4.8:.1f} '
        f'Q{llx + 2.8:.1f} {my + 4.2:.1f} {mx + 3.6:.1f} {my + 0.5:.1f} Z" '
        f'fill="{lip_col}" opacity=".90" stroke="none"/>'
        f'<path d="M{corner_x + 8.0:.1f} {lly + 2.2:.1f} Q{mx + 0.5:.1f} {lly + 5.5:.1f} {llx - 1.5:.1f} {lly + 4.5:.1f}" '
        f'fill="none" stroke="{lip_lo_sh}" stroke-width="2.2" opacity=".56" stroke-linecap="round"/>'
        f'<ellipse cx="{llx - 5.2:.1f}" cy="{lly - 1.4:.1f}" rx="4.4" ry="2.1" fill="{HIGHLIGHT_CREAM}" opacity=".52" stroke="none"/>'
        # Crisp oral commissure & subtle smile/corner dimple
        f'<path d="M{mx + 4.2:.1f} {my:.1f} Q{mx - 6.0:.1f} {my + 1.4:.1f} {corner_x:.1f} {my + corner_dy:.1f}" '
        f'fill="none" stroke="{INK_PRIMARY}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<circle cx="{corner_x - 1.5:.1f}" cy="{my + corner_dy + 0.5:.1f}" r="2.4" fill="{sk["shade"]}" opacity=".52" stroke="none"/>'
        '</g>'
    )


def build_side_tusk_svg(hm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Sharpened, organically curved warm-ivory Asura canine tusk & upper fang rooted in lip pocket."""
    if not isinstance(hm, dict) or "mouth_y" not in hm:
        hm = compute_side_head_metrics(face_profile="asura_fierce")
    if not hm.get("has_tusk", False):
        return ""
    mx, my = hm["mouth_x"], hm["mouth_y"]
    llx = hm.get("dyn_llx", hm["lower_lip_x"])
    lly = hm.get("dyn_lly", hm["lower_lip_y"])
    uly = hm.get("dyn_uly", hm["upper_lip_y"])

    # Razor-tapered warm-ivory lower canine tusk emerging cleanly from lower-lip pocket
    bx, by = mx + 0.5, lly - 1.0
    tip_x, tip_y = llx + 19.5, my - 25.0
    tusk_d = (
        f"M{bx - 5.2:.1f} {by + 2.0:.1f} "
        f"C{bx + 9.0:.1f} {by - 2.5:.1f} {tip_x + 2.2:.1f} {tip_y + 14.0:.1f} {tip_x:.1f} {tip_y:.1f} "
        f"C{tip_x - 6.8:.1f} {tip_y + 10.0:.1f} {bx - 0.5:.1f} {by - 10.5:.1f} {bx - 9.0:.1f} {by - 2.2:.1f} Z"
    )
    # Sharp secondary upper fang peeking cleanly below upper lip
    ux, uy = mx + 3.5, uly + 7.2
    upper_fang_d = (
        f"M{ux - 3.6:.1f} {uy:.1f} "
        f"Q{ux - 0.8:.1f} {uy + 6.8:.1f} {ux + 1.6:.1f} {uy + 11.5:.1f} "
        f"Q{ux + 3.0:.1f} {uy + 5.2:.1f} {ux + 3.8:.1f} {uy - 1.0:.1f} Z"
    )
    return (
        f'<g class="side-asura-tusk">'
        f'<path d="{upper_fang_d}" fill="{TUSK_IVORY}" stroke="{INK_PRIMARY}" stroke-width="2.5" stroke-linejoin="round"/>'
        f'<path d="{tusk_d}" fill="{TUSK_IVORY}" stroke="{INK_PRIMARY}" stroke-width="3.4" stroke-linejoin="round"/>'
        # Warm ochre root shading & sculpted lower-lip canine pocket overlap
        f'<path d="M{bx - 6.0:.1f} {by + 0.5:.1f} Q{bx + 1.8:.1f} {by - 3.0:.1f} {bx + 5.2:.1f} {by - 7.5:.1f}" '
        f'fill="none" stroke="{TUSK_SHADE}" stroke-width="3.6" opacity=".78" stroke-linecap="round"/>'
        f'<path d="M{bx - 10.5:.1f} {by - 1.0:.1f} Q{bx - 5.5:.1f} {by + 4.8:.1f} {bx + 1.5:.1f} {by + 3.2:.1f}" '
        f'fill="{LIP_ASURA}" stroke="{INK_PRIMARY}" stroke-width="2.2" stroke-linecap="round"/>'
        # Crisp warm-cream enamel edge highlight
        f'<path d="M{bx + 2.8:.1f} {by - 5.8:.1f} Q{tip_x - 2.4:.1f} {tip_y + 9.5:.1f} {tip_x - 1.2:.1f} {tip_y + 3.2:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="2.4" opacity=".86" stroke-linecap="round"/>'
        '</g>'
    )


def build_side_mustache_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: Optional[str] = None,
    style: str = "royal",
) -> str:
    """Layered royal handlebar/imperial mustache sweeping smoothly across the upper lip in side profile."""
    if not isinstance(hm, dict) or "mouth_y" not in hm:
        hm = compute_side_head_metrics()
    b_base, b_sh, b_hi = _resolve_hair_tones(hair_color, is_elder=hm.get("is_elder", False))
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]
    mx, my = hm["mouth_x"], hm["mouth_y"]
    ulx = hm.get("dyn_ulx", hm["upper_lip_x"])
    uly = hm.get("dyn_uly", hm["upper_lip_y"])

    curl_up = -12.0 if style in ("royal", "handlebar", "warrior") else 10.0
    tusk_lift = -4.0 if hm.get("has_tusk", False) else 0.0
    stache_d = (
        f"M{sx + 1.5:.1f} {sy + 2.5:.1f} "
        f"C{ulx + 3.0:.1f} {uly - 2.0 + tusk_lift:.1f} {mx - 1.0:.1f} {my + 6.0 + tusk_lift:.1f} {mx - 22.0:.1f} {my + 9.0 + tusk_lift:.1f} "
        f"C{mx - 34.0:.1f} {my + 10.0 + tusk_lift:.1f} {mx - 38.0:.1f} {my + 2.0 + curl_up + tusk_lift:.1f} {mx - 30.0:.1f} {my - 2.0 + curl_up + tusk_lift:.1f} "
        f"C{mx - 28.0:.1f} {my + 4.0 + curl_up*0.4 + tusk_lift:.1f} {mx - 19.0:.1f} {my + 2.5 + tusk_lift:.1f} {mx - 8.0:.1f} {uly + 0.5 + tusk_lift:.1f} "
        f"Q{sx - 4.5:.1f} {sy + 5.2:.1f} {sx + 1.5:.1f} {sy + 2.5:.1f} Z"
    )
    return (
        f'<g class="side-royal-mustache">'
        f'<path d="{stache_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M{sx - 1.0:.1f} {sy + 5.5:.1f} Q{mx - 6.0:.1f} {my + 6.5:.1f} {mx - 24.0:.1f} {my + 7.5 + curl_up*0.35:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.4" opacity=".64" stroke-linecap="round"/>'
        f'<path d="M{mx - 2.0:.1f} {my + 7.5:.1f} Q{mx - 16.0:.1f} {my + 10.5:.1f} {mx - 28.0:.1f} {my + 5.0 + curl_up*0.5:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="2.2" opacity=".56" stroke-linecap="round"/>'
        '</g>'
    )


def build_side_beard_svg(
    hm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: Optional[str] = None,
    beard_style: str = "sage_flowing",
) -> str:
    """Multi-layered flowing side-profile sage beard & sweeping mustache aligned to jaw & chin landmarks."""
    if not isinstance(hm, dict) or "chin_x" not in hm or "chin_y" not in hm:
        hm = compute_side_head_metrics(face_profile="sage_elder")
    ex, ey = hm["ear_x"], hm["ear_y"]
    cx = hm.get("dyn_cx", hm["chin_x"])
    cy = hm.get("dyn_cy", hm["chin_y"])
    mx, my = hm["mouth_x"], hm["mouth_y"]
    llx = hm.get("dyn_llx", hm["lower_lip_x"])
    lly = hm.get("dyn_lly", hm["lower_lip_y"])
    gon_x, gon_y = hm["gonial_x"], hm["gonial_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]

    b_base, b_sh, b_hi = _resolve_hair_tones(hair_color, is_elder=(hm.get("is_elder", False) or beard_style == "sage_flowing"))

    # Cascading layered side sage beard with organic sculpted multi-lock wave & tapered tip
    tip_y = cy + (132.0 if beard_style == "sage_flowing" else 44.0)
    tip_x = cx - 4.0
    beard_d = (
        f"M{ex + 13:.1f} {ey + 6:.1f} "
        f"C{ex + 24:.1f} {ey + 36:.1f} {mx - 20:.1f} {my + 16:.1f} {llx - 2:.1f} {lly + 5:.1f} "
        f"C{cx + 12:.1f} {cy + 12:.1f} {cx + 18:.1f} {cy + 58:.1f} {tip_x + 2:.1f} {tip_y:.1f} "
        f"C{tip_x - 10:.1f} {tip_y - 2:.1f} {tip_x - 18:.1f} {tip_y - 16:.1f} {tip_x - 26:.1f} {tip_y - 14:.1f} "
        f"C{tip_x - 36:.1f} {tip_y - 26:.1f} {gon_x + 22:.1f} {cy + 62:.1f} {gon_x + 4:.1f} {gon_y + 18:.1f} "
        f"C{ex + 2:.1f} {ey + 48:.1f} {ex + 2:.1f} {ey + 24:.1f} {ex + 13:.1f} {ey + 6:.1f} Z"
    )
    # Natural sweeping layered sage mustache flowing seamlessly into beard cheek
    stache_d = (
        f"M{sx + 2:.1f} {sy + 3:.1f} "
        f"C{mx + 15:.1f} {my - 2:.1f} {mx + 8:.1f} {my + 19:.1f} {mx - 18:.1f} {my + 31:.1f} "
        f"C{mx - 30:.1f} {my + 34:.1f} {mx - 36:.1f} {my + 22:.1f} {mx - 24:.1f} {my + 13:.1f} "
        f"C{mx - 11:.1f} {my + 8:.1f} {mx - 3:.1f} {my + 1:.1f} {sx - 6:.1f} {sy + 6:.1f} Z"
    )
    return (
        f'<g class="side-sage-beard">'
        f'<path d="{beard_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Under-chin and jaw shadow layer
        f'<path d="M{gon_x + 10:.1f} {gon_y + 10:.1f} C{gon_x + 34:.1f} {cy + 36:.1f} {tip_x - 22:.1f} {tip_y - 24:.1f} {tip_x - 16:.1f} {tip_y - 10:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="5.4" opacity=".66" stroke-linecap="round"/>'
        f'<path d="M{ex + 12:.1f} {ey + 28:.1f} Q{gon_x + 18:.1f} {gon_y + 32:.1f} {tip_x - 28:.1f} {tip_y - 26:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="3.8" opacity=".52" stroke-linecap="round"/>'
        # Flowing sunlit wave locks
        f'<path d="M{cx - 2:.1f} {cy + 14:.1f} C{cx + 10:.1f} {cy + 48:.1f} {tip_x + 4:.1f} {tip_y - 36:.1f} {tip_x - 2:.1f} {tip_y - 10:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="4.4" opacity=".78" stroke-linecap="round"/>'
        f'<path d="M{cx - 18:.1f} {cy + 16:.1f} C{cx - 6:.1f} {cy + 52:.1f} {tip_x - 12:.1f} {tip_y - 34:.1f} {tip_x - 14:.1f} {tip_y - 16:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="3.6" opacity=".64" stroke-linecap="round"/>'
        f'<path d="M{ex + 18:.1f} {ey + 18:.1f} Q{mx - 18:.1f} {my + 32:.1f} {cx - 26:.1f} {cy + 42:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="3.0" opacity=".52" stroke-linecap="round"/>'
        # Sweeping layered mustache
        f'<path d="{stache_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.8" stroke-linejoin="round"/>'
        f'<path d="M{sx - 1:.1f} {sy + 6:.1f} Q{mx + 4:.1f} {my + 10:.1f} {mx - 20:.1f} {my + 22:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.6" opacity=".72" stroke-linecap="round"/>'
        '</g>'
    )


def build_side_age_lines_svg(hm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Delicate, warm sculptural age lines (forehead furrows, crow's feet, nasolabial fold) for elder / sage_elder."""
    if not isinstance(hm, dict) or "brow_y" not in hm:
        hm = compute_side_head_metrics()
    if not hm["is_elder"]:
        return ""
    shade = sk["shade"]
    fx, fy = hm["fore_top_x"], hm["fore_top_y"]
    ex, ey = hm["eye_x"], hm["eye_y"]
    sx, sy = hm["subnasale_x"], hm["subnasale_y"]
    mx, my = hm["mouth_x"], hm["mouth_y"]
    return (
        f'<g class="side-age-lines" fill="none" stroke="{shade}" stroke-width="2.6" opacity=".64" stroke-linecap="round">'
        f'<path d="M{fx - 34:.1f} {fy + 16:.1f} Q{fx - 12:.1f} {fy + 14:.1f} {fx + 2:.1f} {fy + 18:.1f}"/>'
        f'<path d="M{fx - 26:.1f} {fy + 30:.1f} Q{fx - 8:.1f} {fy + 28:.1f} {fx + 4:.1f} {fy + 32:.1f}"/>'
        f'<path d="M{ex - 20:.1f} {ey - 2:.1f} l-11 -4 M{ex - 20:.1f} {ey + 5:.1f} l-12 3"/>'
        f'<path d="M{sx - 12:.1f} {sy + 2:.1f} Q{mx - 18:.1f} {my - 6:.1f} {mx - 22:.1f} {my + 16:.1f}"/>'
        '</g>'
    )


# ---------------------------------------------------------------------------
# 8. COMPLETE SIDE-PROFILE HEAD BUILDER (PUBLIC ENTRYPOINT)
# ---------------------------------------------------------------------------

def build_side_head_svg(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: Optional[str] = "straight",
    skin: Any = "tan",
    expression: str = "calm",
    uid: str = "sfa",
    facing: int = 1,
    hair_color: str = HAIR_ESPRESSO,
    mouth_open: float = 0.0,
    include_neck: bool = True,
    include_shading: bool = True,
    include_ear: bool = True,
    include_features: bool = True,
    face_profile: Optional[str] = None,
    asura: bool = False,
    tusks: bool = False,
    blink: float = 0.0,
    viseme: Optional[str] = None,
    beard: Optional[bool] = None,
    brow_dy: float = 0.0,
    mustache: Optional[bool] = None,
    tilak: Optional[str] = None,
    bindi: Optional[bool] = None,
    third_eye: bool = False,
    earring: Optional[str] = None,
    hairline: bool = True,
) -> Dict[str, Any]:
    """
    Build a complete, anatomically sculpted side-profile head in warm crayon style
    supporting all 7 FACE_PROFILES_7, ornate earrings, perspective-foreshortened forehead marks,
    hairline seating, tusks, royal mustache, flowing sage beard, blink, and viseme lip-sync.
    """
    sk = _resolve_skin(skin)
    mo_clean = _safe_num(mouth_open, 0.0, 0.0, 1.0)
    bl_clean = _safe_num(blink, 0.0, 0.0, 1.0)
    bdy_clean = _safe_num(brow_dy, 0.0, -24.0, 24.0)
    face_dir = _safe_facing(facing)

    paths = build_side_head_paths(
        face=face, gender=gender, age=age, nose_style=nose_style, mouth_open=mo_clean,
        face_profile=face_profile, expression=expression, asura=asura, tusks=tusks, viseme=viseme,
    )
    hm = paths["hm"]
    defs_svg, shading_svg = build_side_face_shading(hm, paths, sk, uid=uid)

    parts: List[str] = []
    if include_neck:
        parts.append(build_side_neck_svg(hm, paths, sk, uid=uid))

    parts.append(f'<path d="{paths["head_d"]}" fill="url(#{uid}_skinG)" stroke="none"/>')

    if include_shading:
        parts.append(shading_svg)

    parts.append(
        f'<path d="{paths["head_outline_d"]}" fill="none" stroke="{INK_PRIMARY}" stroke-width="6.5" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )
    ps = hm.get("profile_spec") or FACE_PROFILE_SPECS["divine_serene"]
    jaw_op = float(ps.get("jaw_line_op", 0.42))
    parts.append(
        f'<path d="{paths["jaw_contour_d"]}" fill="none" stroke="{INK_CRAYON}" stroke-width="3.6" '
        f'opacity="{jaw_op:.2f}" stroke-linecap="round"/>'
    )

    if hairline:
        parts.append(build_side_hairline_svg(hm, sk, hair_color=hair_color))

    if include_features:
        parts.append(
            build_side_eye_brow_svg(
                hm, sk, uid=uid, expression=expression,
                hair_color=hair_color, blink=bl_clean, brow_dy=bdy_clean,
            )
        )
        parts.append(build_side_nose_wing_svg(hm, sk))
        parts.append(
            build_side_mouth_svg(
                hm, sk, expression=expression, viseme=viseme, mouth_open=mo_clean,
            )
        )
        show_beard = hm.get("has_beard", False) if beard is None else bool(beard)
        if show_beard:
            parts.append(build_side_beard_svg(hm, sk, hair_color=hair_color))
        elif bool(mustache):
            parts.append(build_side_mustache_svg(hm, sk, hair_color=hair_color))
        if hm.get("has_tusk", False):
            parts.append(build_side_tusk_svg(hm, sk))
        parts.append(build_side_age_lines_svg(hm, sk))
        parts.append(
            build_side_forehead_mark_svg(
                hm, sk, tilak=tilak, bindi=bool(bindi), third_eye=bool(third_eye),
            )
        )

    if include_ear:
        parts.append(build_side_ear_svg(hm, sk, uid=uid, earring=earring))

    inner_svg = "".join(parts)
    if face_dir < 0:
        svg = f'<g transform="translate(1080 0) scale(-1 1)">{inner_svg}</g>'
    else:
        svg = f'<g>{inner_svg}</g>'

    return dict(defs=defs_svg, svg=svg, paths=paths, hm=hm)


# ---------------------------------------------------------------------------
# 9. TRUE 3/4 HEAD ANATOMY ENGINE (FULL CLOSE-UP SCULPTED PORTRAIT)
# ---------------------------------------------------------------------------

def compute_tq_head_metrics(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: str = "straight",
    face_profile: Optional[str] = None,
    expression: str = "calm",
    asura: bool = False,
    tusks: bool = False,
) -> Dict[str, Any]:
    """
    Compute anatomically calibrated 3/4-view (facing right-3/4, +x) head & facial landmarks.
    Features real far-side silhouette (supraorbital brow -> orbital dip -> zygomatic cheekbone ->
    sub-malar taper -> sculpted chin -> smooth near jaw angle) plus perspective-calibrated
    eye, brow, nose, mouth, forehead-mark, tusk, and beard anchors.
    """
    face_key = face if face in FACE_ANATOMY_PROFILES else "oval"
    fp_base = FACE_ANATOMY_PROFILES[face_key]
    prof_name = infer_face_profile(
        face=face_key, gender=gender, age=age, nose_style=nose_style,
        expression=expression, asura=asura, tusks=tusks, face_profile=face_profile,
    )
    ps = FACE_PROFILE_SPECS[prof_name]
    fp = dict(fp_base)

    is_female = str(gender).lower() == "female" or prof_name == "goddess_noble"
    age_l = str(age).lower()
    is_kid = age_l in ("child", "infant") or face_key == "child" or prof_name == "youth_krishna"
    is_elder = age_l == "elder" or face_key == "wise_elder" or prof_name == "sage_elder"
    is_asura = bool(asura or tusks or prof_name == "asura_fierce")

    ns_in = str(nose_style or "").lower().strip()
    ns = ns_in if ns_in in NOSE_STYLES_6 else ps["default_nose"]

    hw = (118.0 if is_kid else (110.0 if is_female else (122.0 if is_asura else 117.0))) + fp["tq_cheek"] * 0.42
    top_y = (604.0 if is_kid else 594.0) + fp["top_dy"] * 0.8 + float(ps["top_dy"]) * 0.35
    chin_y = (868.0 if is_kid else 892.0) + fp["chin_dy"] * 0.65 + float(ps["chin_dy"]) * 0.35 + (-5.0 if is_female else 3.0)
    chin_y = max(858.0, min(918.0, chin_y))

    chin_x = 572.0 + fp["chin_dx"] * 0.30 + (3.0 if is_asura else (2.0 if not is_female else -2.0))
    near_temple_x = 540.0 - hw + 2.0
    near_ear_x = near_temple_x + 6.0
    near_ear_y = 766.0 if not is_kid else 764.0
    # Sculpted tapering near-jawline (eliminates boxy lower-left corner while keeping warrior/asura strength)
    near_jaw_x = 540.0 - hw * (0.74 if is_kid else (0.68 if is_female else (0.76 if is_asura else 0.72))) - fp["tq_jaw"] * 5.0
    near_jaw_y = chin_y - (34.0 if is_kid else 42.0) + fp["gonial_dy"] * 0.40

    far_fore_x = 540.0 + hw - 14.0
    far_brow_x = far_fore_x + (1.2 if is_kid else (2.4 if is_female else (7.8 if is_asura else 4.8))) + fp["tq_brow"] * 0.52
    far_brow_y = (717.0 if not is_kid else 726.0) + (4.0 if is_asura else 0.0)
    orb_dip_depth = 4.2 if is_kid else (5.0 if is_female else (8.8 if is_asura else 6.6))
    far_orb_x = far_brow_x - orb_dip_depth
    far_orb_y = (746.0 if not is_kid else 754.0) + (2.0 if is_asura else 0.0)
    # Smooth zygomatic cheek swell (organic contour without harsh outward spike)
    cheek_bump = (6.8 if is_kid else (6.5 if is_female else 7.8)) + fp["tq_cheek"] * 0.50
    far_cheek_x = far_orb_x + cheek_bump
    far_cheek_y = 782.0 if not is_kid else 788.0
    far_jaw_x = far_cheek_x - (13.0 if is_kid else (20.0 if is_female else 17.5)) + fp["tq_jaw"] * 5.8
    far_jaw_y = chin_y - (34.0 if is_kid else 42.0) + fp["gonial_dy"] * 0.34

    neck_half = (38.0 if is_kid else (37.0 if is_female else (54.0 if is_asura else 46.0))) + fp["neck_w"] * 0.45

    # Perspective-calibrated 3/4 facial midline (shifted right of 540 by ~40px)
    mid_x = 582.0 + (4.0 if is_asura else (-2.0 if is_female else 0.0))
    eye_y = (748.0 if not is_kid else 758.0) + (3.0 if is_asura else 0.0)
    near_eye_x = mid_x - (44.0 if is_female else 46.0)
    far_eye_x = min(far_orb_x - 20.0, mid_x + (33.0 if is_female else 35.0))
    brow_y = eye_y - (25.0 if is_female else (20.0 if is_asura else 23.0))

    # Nose landmarks in 3/4 view
    nose_bridge_x = mid_x + 2.0
    nose_bridge_y = eye_y - 4.0
    nose_proj = 15.0 if ns in ("aquiline", "roman") else (8.0 if ns in ("button", "upturned") else 12.0)
    nose_tip_x = mid_x + nose_proj + (4.0 if is_asura else 0.0)
    nose_tip_y = (792.0 if not is_kid else 786.0) + (-4.0 if ns in ("upturned", "button") else (4.0 if is_elder else 0.0))
    subnasale_x = mid_x + 4.0
    subnasale_y = nose_tip_y + (12.0 if not is_kid else 9.0)

    # Mouth landmarks in 3/4 view
    mouth_cx = mid_x - 3.0
    mouth_y = subnasale_y + (22.0 if not is_kid else 17.0)
    upper_lip_y = mouth_y - (7.5 if is_female else 6.5)
    lower_lip_y = mouth_y + (10.5 if is_female else 9.0)

    return dict(
        face=face_key,
        face_profile=prof_name,
        profile_spec=ps,
        gender="female" if is_female else "male",
        age="child" if is_kid else ("elder" if is_elder else "adult"),
        nose_style=ns,
        is_kid=is_kid,
        is_female=is_female,
        is_elder=is_elder,
        is_asura=is_asura,
        has_tusk=bool(tusks or ps["has_tusk"]),
        has_beard=bool(ps["has_beard"]),
        fp=fp,
        hw=hw,
        top_y=top_y,
        chin_x=chin_x,
        chin_y=chin_y,
        near_temple_x=near_temple_x,
        near_ear_x=near_ear_x,
        near_ear_y=near_ear_y,
        near_jaw_x=near_jaw_x,
        near_jaw_y=near_jaw_y,
        far_fore_x=far_fore_x,
        far_brow_x=far_brow_x,
        far_brow_y=far_brow_y,
        far_orb_x=far_orb_x,
        far_orb_y=far_orb_y,
        far_cheek_x=far_cheek_x,
        far_cheek_y=far_cheek_y,
        far_jaw_x=far_jaw_x,
        far_jaw_y=far_jaw_y,
        neck_half=neck_half,
        mid_x=mid_x,
        eye_y=eye_y,
        near_eye_x=near_eye_x,
        far_eye_x=far_eye_x,
        brow_y=brow_y,
        nose_bridge_x=nose_bridge_x,
        nose_bridge_y=nose_bridge_y,
        nose_tip_x=nose_tip_x,
        nose_tip_y=nose_tip_y,
        subnasale_x=subnasale_x,
        subnasale_y=subnasale_y,
        mouth_cx=mouth_cx,
        mouth_y=mouth_y,
        upper_lip_y=upper_lip_y,
        lower_lip_y=lower_lip_y,
    )


def build_tq_head_paths(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: str = "straight",
    jaw_drop: float = 0.0,
    face_profile: Optional[str] = None,
    expression: str = "calm",
    asura: bool = False,
    tusks: bool = False,
) -> Dict[str, Any]:
    """Build true sculpted 3/4 head & neck SVG paths with smooth organic jawline transition."""
    tm = compute_tq_head_metrics(
        face=face, gender=gender, age=age, nose_style=nose_style,
        face_profile=face_profile, expression=expression, asura=asura, tusks=tusks,
    )
    jd = _safe_num(jaw_drop, 0.0, 0.0, 40.0)
    tm["dyn_jaw_drop"] = jd
    ty = tm["top_y"]
    cx = tm["chin_x"]
    cy = tm["chin_y"] + jd
    ntx = tm["near_temple_x"]
    njx, njy = tm["near_jaw_x"], tm["near_jaw_y"] + jd * 0.45
    ffx = tm["far_fore_x"]
    fbx, fby = tm["far_brow_x"], tm["far_brow_y"]
    fox, foy = tm["far_orb_x"], tm["far_orb_y"]
    fcx, fcy = tm["far_cheek_x"], tm["far_cheek_y"]
    fjx, fjy = tm["far_jaw_x"], tm["far_jaw_y"] + jd * 0.55
    chin_w = (24.0 if tm["is_kid"] else (15.0 if tm["is_female"] else 20.0)) + tm["fp"]["tq_chin_w"] * 0.52

    # Fluid, sculpted 3/4 cranial, temple-to-brow, zygomatic, and mandibular taper (zero boxy corners)
    head_d = (
        f"M{ntx:.1f} 696.0 "
        f"C{ntx - 2.0:.1f} {ty + 24.0:.1f} {534.0 - tm['hw']*0.42:.1f} {ty:.1f} 534.0 {ty:.1f} "
        f"C{534.0 + tm['hw']*0.48:.1f} {ty:.1f} {ffx - 6.0:.1f} {ty + 26.0:.1f} {ffx:.1f} 684.0 "
        f"C{ffx + 2.2:.1f} 699.0 {fbx + 1.2:.1f} {fby - 12.0:.1f} {fbx:.1f} {fby:.1f} "
        f"C{fbx - 0.8:.1f} {fby + 11.0:.1f} {fox - 1.0:.1f} {foy - 10.0:.1f} {fox:.1f} {foy:.1f} "
        f"C{fox + 1.4:.1f} {foy + 12.0:.1f} {fcx + 2.2:.1f} {fcy - 14.0:.1f} {fcx:.1f} {fcy:.1f} "
        f"C{fcx - 3.0:.1f} {fcy + 20.0:.1f} {fjx + 4.5:.1f} {fjy - 12.0:.1f} {fjx:.1f} {fjy:.1f} "
        f"C{fjx - 4.5:.1f} {fjy + 19.0:.1f} {cx + chin_w * 0.92:.1f} {cy - 1.5:.1f} {cx:.1f} {cy:.1f} "
        f"C{cx - chin_w * 1.15:.1f} {cy + 0.8:.1f} {njx + 22.0:.1f} {njy + 16.0:.1f} {njx:.1f} {njy - 6.0:.1f} "
        f"C{njx - 10.0:.1f} {njy - 26.0:.1f} {ntx - 1.5:.1f} 762.0 {ntx:.1f} 696.0 Z"
    )

    nk = tm["neck_half"]
    neck_d = (
        f"M{536.0 - nk:.1f} 848.0 "
        f"Q{536.0 - nk - 4.0:.1f} 898.0 {536.0 - nk - 10.0:.1f} 944.0 "
        f"Q544.0 972.0 {544.0 + nk + 4.0:.1f} 944.0 "
        f"Q{544.0 + nk - 2.0:.1f} 898.0 {544.0 + nk - 4.0:.1f} 848.0 Z"
    )

    return dict(head_d=head_d, neck_d=neck_d, tm=tm)


def build_tq_ear_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    uid: str = "tqfa",
    earring: Optional[str] = None,
) -> str:
    """Ornate 3/4 near ear with sculpted helix, antihelix, concha hollow, tragus, warm lobe & earring anchor."""
    ex, ey = tm["near_ear_x"] - 2.0, tm["near_ear_y"]
    s = 0.86 if tm["is_kid"] else (0.92 if tm["is_female"] else (1.06 if tm.get("is_asura") else 1.0))
    shade = sk["shade"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    # Flush piercing anchor inside the lobe flesh (zero floating earrings)
    earring_svg = _render_ornate_earring_svg(ex + 1.5 * s, ey + 23.0 * s, s * 0.94, earring)
    return (
        f'<g class="tq-ear">'
        # Seamless skin bridge merging ear helix root & lobe flush into near cheek/temple
        f'<path d="M{ex + 9*s:.1f} {ey - 23*s:.1f} L{ex + 15*s:.1f} {ey - 17*s:.1f} '
        f'L{ex + 15*s:.1f} {ey + 22*s:.1f} L{ex + 8*s:.1f} {ey + 26*s:.1f} Z" '
        f'fill="url(#{uid}_tqSkinG)" stroke="none"/>'
        f'<path d="M{ex + 10*s:.1f} {ey - 24*s:.1f} '
        f'C{ex - 12*s:.1f} {ey - 33*s:.1f} {ex - 22*s:.1f} {ey - 6*s:.1f} {ex - 16*s:.1f} {ey + 14*s:.1f} '
        f'C{ex - 12*s:.1f} {ey + 28*s:.1f} {ex - 1*s:.1f} {ey + 35*s:.1f} {ex + 9*s:.1f} {ey + 27*s:.1f}" '
        f'fill="url(#{uid}_tqSkinG)" stroke="{INK_PRIMARY}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M{ex + 5*s:.1f} {ey - 23*s:.1f} C{ex - 11*s:.1f} {ey - 25*s:.1f} {ex - 16*s:.1f} {ey - 4*s:.1f} {ex - 12*s:.1f} {ey + 12*s:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="{2.2*s:.1f}" opacity=".48" stroke-linecap="round"/>'
        f'<ellipse cx="{ex - 1*s:.1f}" cy="{ey + 22*s:.1f}" rx="{7.5*s:.1f}" ry="{7.0*s:.1f}" fill="{warm}" opacity=".36" stroke="none"/>'
        f'<ellipse cx="{ex - 2*s:.1f}" cy="{ey + 3*s:.1f}" rx="{7.5*s:.1f}" ry="{12.5*s:.1f}" fill="{shade}" opacity=".44" stroke="none"/>'
        f'<path d="M{ex + 4*s:.1f} {ey - 13*s:.1f} C{ex - 10*s:.1f} {ey - 13*s:.1f} {ex - 10*s:.1f} {ey + 10*s:.1f} {ex + 1*s:.1f} {ey + 18*s:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="{3.6*s:.1f}" opacity=".74" stroke-linecap="round"/>'
        f'<path d="M{ex + 8*s:.1f} {ey - 2*s:.1f} Q{ex + 2*s:.1f} {ey + 5*s:.1f} {ex + 7*s:.1f} {ey + 12*s:.1f}" '
        f'fill="none" stroke="{INK_CRAYON}" stroke-width="{2.6*s:.1f}" opacity=".68" stroke-linecap="round"/>'
        f'{earring_svg}'
        '</g>'
    )


def build_tq_hairline_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: str = HAIR_ESPRESSO,
) -> str:
    """Smooth 3/4 forehead/temple hairline & near sideburn seating."""
    h_base, h_sh, h_hi = _resolve_hair_tones(hair_color, is_elder=tm.get("is_elder", False))
    ty = tm["top_y"]
    ntx = tm["near_temple_x"]
    ffx = tm["far_fore_x"]
    ex, ey = tm["near_ear_x"], tm["near_ear_y"]
    mid_x = tm["mid_x"]
    hw = tm["hw"]
    sb_y = ey + (12.0 if tm["is_female"] else (22.0 if tm["is_elder"] else 18.0))

    # Organic seated hairline cap hugging cranial dome & tapering into near temple/sideburn
    hair_d = (
        f"M{ntx + 1.0:.1f} {ey - 26.0:.1f} "
        f"C{ntx - 3.0:.1f} {ty + 22.0:.1f} {534.0 - hw*0.44:.1f} {ty - 3.0:.1f} 534.0 {ty - 4.0:.1f} "
        f"C{534.0 + hw*0.50:.1f} {ty - 3.0:.1f} {ffx - 2.0:.1f} {ty + 24.0:.1f} {ffx + 2.0:.1f} 680.0 "
        f"C{ffx - 6.0:.1f} 668.0 {mid_x + 24.0:.1f} {ty + 54.0:.1f} {mid_x - 2.0:.1f} {ty + 56.0:.1f} "
        f"C{mid_x - 42.0:.1f} {ty + 58.0:.1f} {ntx + 34.0:.1f} 686.0 {ntx + 24.0:.1f} {ey - 30.0:.1f} "
        f"Q{ntx + 18.0:.1f} {ey - 4.0:.1f} {ntx + 15.0:.1f} {sb_y:.1f} "
        f"Q{ntx + 6.0:.1f} {sb_y - 4.0:.1f} {ntx + 1.0:.1f} {ey - 26.0:.1f} Z"
    )
    return (
        f'<g class="tq-hairline">'
        f'<path d="{hair_d}" fill="{h_base}" stroke="{INK_PRIMARY}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M{ntx + 22.0:.1f} {ty + 46.0:.1f} Q544.0 {ty + 14.0:.1f} {ffx - 26.0:.1f} {ty + 44.0:.1f}" '
        f'fill="none" stroke="{h_hi}" stroke-width="4.2" opacity=".54" stroke-linecap="round"/>'
        f'<path d="M{ntx + 14.0:.1f} {ey - 34.0:.1f} Q{ntx + 12.0:.1f} {ey - 10.0:.1f} {ntx + 12.0:.1f} {sb_y - 4.0:.1f}" '
        f'fill="none" stroke="{h_sh}" stroke-width="2.6" opacity=".46" stroke-linecap="round"/>'
        '</g>'
    )


def build_tq_eye_brow_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    uid: str = "tqfa",
    expression: str = "calm",
    hair_color: str = HAIR_ESPRESSO,
    blink: float = 0.0,
    brow_dy: float = 0.0,
) -> str:
    """Sculpted 3/4 near + foreshortened far almond/lotus eyes, upper-lash sweep, warm-ivory twin glints & tapering brows."""
    is_f = tm["is_female"]
    is_kid = tm["is_kid"]
    is_asura = tm.get("is_asura", False)
    ps = tm.get("profile_spec") or FACE_PROFILE_SPECS["divine_serene"]
    shade = sk["shade"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    bcol, _, bhi = _resolve_hair_tones(hair_color, is_elder=tm.get("is_elder", False))

    expr = str(expression or "calm").lower()
    brow_tilt = 7.5 if is_asura else 0.0
    brow_lift = (3.0 if is_asura else 0.0) + _safe_num(brow_dy, 0.0, -24.0, 24.0)
    eye_h = 13.8 if is_kid else (12.8 if is_f else (10.4 if is_asura else 11.2))
    if expr in ("angry", "fierce_raudra", "fierce"):
        brow_tilt = max(brow_tilt, 8.5)
        brow_lift += 3.5
        eye_h *= 0.86
    elif expr in ("stern", "scheming"):
        brow_tilt = max(brow_tilt, 5.5)
        brow_lift += 2.0
        eye_h *= 0.90
    elif expr in ("sad", "worried", "weeping", "cry"):
        brow_tilt = -6.0
        brow_lift -= 1.5
    elif expr in ("surprised", "awe_wonder", "shocked", "excited"):
        brow_lift -= 6.0
        eye_h *= 1.22
    elif expr in ("devotional", "meditative", "sleepy"):
        eye_h *= 0.56

    bl = _safe_num(blink, 0.0, 0.0, 1.0)
    open_f = 1.0 - bl * 0.84
    ey = tm["eye_y"]
    by = tm["brow_y"]
    sclera_col = SCLERA_ASURA if is_asura else SCLERA_WARM
    iris_body = IRIS_ASURA if is_asura else IRIS_MID
    bw = max(3.8, (5.2 if is_f else (4.6 if is_kid else 8.0)) + float(ps.get("brow_heavy", 0.0)))

    def _one_eye(cx: float, w_scale: float, is_near: bool, tag: str) -> str:
        rx = (22.0 if is_f else (20.0 if is_kid else 21.0)) * w_scale
        eff_h = eye_h * open_f * (1.0 if is_near else 0.95)
        # Tapering sculpted eyebrow
        if is_near:
            x0, x1 = cx - rx * 1.24, cx + rx * 1.05
            y0 = by + 2.0 + brow_lift - brow_tilt * 0.45
            ym = by - (6.0 if is_f else 3.5) + brow_lift
            y1 = by + 1.2 + brow_lift + brow_tilt * 0.65
        else:
            x0, x1 = cx - rx * 1.05, cx + rx * 1.15
            y0 = by + 1.2 + brow_lift + brow_tilt * 0.65
            ym = by - (5.5 if is_f else 3.2) + brow_lift
            y1 = by + 2.2 + brow_lift - brow_tilt * 0.45
        xm = (x0 + x1) * 0.5
        brow_s = (
            f'<path d="M{x0:.1f} {y0 + 1.0:.1f} Q{xm:.1f} {ym - bw*0.58:.1f} {x1:.1f} {y1 - bw*0.44:.1f} '
            f'Q{x1 + 1.5:.1f} {y1 + bw*0.36:.1f} {x1 - 2.0:.1f} {y1 + bw*0.48:.1f} '
            f'Q{xm:.1f} {ym + bw*0.36:.1f} {x0:.1f} {y0 + 1.8:.1f} Z" '
            f'fill="{bcol}" stroke="{INK_CRAYON}" stroke-width="1.1" stroke-linejoin="round"/>'
            f'<path d="M{x0 + 4.0:.1f} {y0 - 0.5:.1f} Q{xm:.1f} {ym - bw*0.20:.1f} {x1 - 4.0:.1f} {y1 - bw*0.12:.1f}" '
            f'fill="none" stroke="{bhi}" stroke-width="1.6" opacity=".50" stroke-linecap="round"/>'
        )
        if expr == "meditative" or bl >= 0.88:
            return (
                brow_s
                + f'<path d="M{cx - rx*0.9:.1f} {ey - 6.0:.1f} Q{cx:.1f} {ey - 12.0:.1f} {cx + rx*0.9:.1f} {ey - 5.0:.1f}" '
                f'fill="none" stroke="{shade}" stroke-width="2.4" opacity=".58" stroke-linecap="round"/>'
                f'<path d="M{cx - rx:.1f} {ey + 1.0:.1f} Q{cx:.1f} {ey + 9.5:.1f} {cx + rx:.1f} {ey + 1.0:.1f}" '
                f'fill="none" stroke="{INK_PRIMARY}" stroke-width="4.6" stroke-linecap="round"/>'
            )

        eye_d = (
            f"M{cx - rx:.1f} {ey + 1.2:.1f} "
            f"C{cx - rx*0.45:.1f} {ey - eff_h*1.12:.1f} {cx + rx*0.45:.1f} {ey - eff_h*1.08:.1f} {cx + rx:.1f} {ey + 0.4:.1f} "
            f"C{cx + rx*0.48:.1f} {ey + eff_h*0.92:.1f} {cx - rx*0.48:.1f} {ey + eff_h*0.94:.1f} {cx - rx:.1f} {ey + 1.2:.1f} Z"
        )
        cid = f"{uid}_tqE_{tag}"
        ix = cx + (2.6 if is_near else 1.8)
        iy = ey + 0.4
        irx = (8.8 if is_kid else (8.4 if is_f else 7.8)) * w_scale
        iry = min(eff_h * 0.88, 9.6 if is_kid else 8.8)

        lash_s = ""
        if is_f:
            if is_near:
                lash_s = (
                    f'<path d="M{cx - rx + 1.0:.1f} {ey + 0.8:.1f} q-6.5 -4.0 -9.5 -8.5 '
                    f'M{cx - rx + 5.0:.1f} {ey - eff_h*0.42:.1f} q-5.5 -4.2 -8.0 -8.0" '
                    f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.7" stroke-linecap="round"/>'
                )
            else:
                lash_s = (
                    f'<path d="M{cx + rx - 1.0:.1f} {ey + 0.2:.1f} q5.5 -3.8 8.0 -7.5" '
                    f'fill="none" stroke="{INK_PRIMARY}" stroke-width="2.6" stroke-linecap="round"/>'
                )
        return (
            brow_s
            + f'<path d="M{cx - rx*0.85:.1f} {ey - eff_h*0.95 - 3.5:.1f} Q{cx:.1f} {ey - eff_h*1.25 - 6.5:.1f} {cx + rx*0.85:.1f} {ey - eff_h*0.85 - 3.0:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="2.5" opacity=".62" stroke-linecap="round"/>'
            f'<clipPath id="{cid}"><path d="{eye_d}"/></clipPath>'
            f'<path d="{eye_d}" fill="{sclera_col}" stroke="{INK_PRIMARY}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<g clip-path="url(#{cid})" stroke="none">'
            f'<circle cx="{cx + (rx - 2.0 if is_near else -rx + 2.0):.1f}" cy="{ey + 1.2:.1f}" r="3.2" fill="{warm}" opacity=".42"/>'
            f'<rect x="{cx - rx - 2:.0f}" y="{ey - eff_h - 4:.0f}" width="{rx*2 + 4:.0f}" height="{max(3.0, eff_h*0.46):.1f}" fill="{SHADE_PLUM}" opacity=".24"/>'
            f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{irx:.1f}" ry="{iry:.1f}" fill="{IRIS_DEEP}"/>'
            f'<ellipse cx="{ix:.1f}" cy="{iy + 0.5:.1f}" rx="{irx*0.80:.1f}" ry="{iry*0.82:.1f}" fill="{iris_body}"/>'
            f'<ellipse cx="{ix:.1f}" cy="{iy + iry*0.30:.1f}" rx="{irx*0.58:.1f}" ry="{iry*0.28:.1f}" fill="{IRIS_GLOW}" opacity=".78"/>'
            f'<ellipse cx="{ix + 0.5:.1f}" cy="{iy:.1f}" rx="{irx*0.45:.1f}" ry="{iry*0.48:.1f}" fill="{INK_DEEP}"/>'
            # Warm-ivory twin specular glints (never pure white)
            f'<circle cx="{ix + 2.4*w_scale:.1f}" cy="{iy - 2.8:.1f}" r="{2.4*w_scale:.1f}" fill="{SCLERA_WARM}"/>'
            f'<circle cx="{ix - 2.0*w_scale:.1f}" cy="{iy + 2.4:.1f}" r="{1.2*w_scale:.1f}" fill="{HIGHLIGHT_IVORY}" opacity=".88"/>'
            '</g>'
            f'<path d="M{cx - rx - 1.2:.1f} {ey + 1.2:.1f} C{cx - rx*0.45:.1f} {ey - eff_h*1.16:.1f} {cx + rx*0.45:.1f} {ey - eff_h*1.12:.1f} {cx + rx + 1.2:.1f} {ey + 0.4:.1f}" '
            f'fill="none" stroke="{INK_PRIMARY}" stroke-width="{5.0 if is_near else 4.5:.1f}" stroke-linecap="round"/>'
            + lash_s
        )

    return (
        '<g class="tq-eyes-brows">'
        + _one_eye(tm["near_eye_x"], 1.0, True, "near")
        + _one_eye(tm["far_eye_x"], 0.78, False, "far")
        + "</g>"
    )


def build_tq_nose_svg(tm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Sculpted 3/4 nose bridge slope, warm dorsal highlight, subtle nostril wing contour & alar shadow."""
    bx, by = tm["nose_bridge_x"], tm["nose_bridge_y"]
    tx, ty = tm["nose_tip_x"], tm["nose_tip_y"]
    sx, sy = tm["subnasale_x"], tm["subnasale_y"]
    ns = tm["nose_style"]
    shade = sk["shade"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    is_asura = tm.get("is_asura", False)

    hump_dx = 4.5 if (ns in ("aquiline", "roman") or is_asura) else (-2.5 if ns in ("upturned", "button") else 1.0)
    wing_w = 16.0 if (ns == "broad" or is_asura) else (10.0 if ns in ("button", "upturned") else 12.5)
    wing_x = sx - wing_w

    # Graceful 3/4 nasal bridge: brow-keystone shadow -> fluid bridge slope -> rounded tip -> columella
    mid_bx = bx + (tx - bx) * 0.44 + hump_dx * 0.58
    mid_by = by + (ty - by) * 0.48
    keystone_d = (
        f"M{bx + 4.5:.1f} {by - 12.0:.1f} "
        f"Q{bx + 1.0:.1f} {by - 4.0:.1f} {bx:.1f} {by + 2.0:.1f} "
        f"Q{bx + 2.0 + hump_dx*0.45:.1f} {(by + mid_by)*0.5:.1f} {mid_bx:.1f} {mid_by:.1f}"
    )
    nose_tip_d = (
        f"M{mid_bx:.1f} {mid_by:.1f} "
        f"C{mid_bx + (tx - mid_bx)*0.54 + hump_dx*0.30:.1f} {mid_by + (ty - mid_by)*0.48:.1f} {tx + 2.4:.1f} {ty - 7.0:.1f} {tx:.1f} {ty:.1f} "
        f"C{tx + 1.2:.1f} {ty + 5.2:.1f} {sx + 5.0:.1f} {sy + 2.0:.1f} {sx:.1f} {sy:.1f}"
    )
    # Soft side-plane shadow on near side of bridge & under tip
    bridge_sh = (
        f"M{bx - 5.0:.1f} {by - 4.0:.1f} "
        f"Q{bx - 8.5:.1f} {(by + ty)*0.52:.1f} {wing_x - 2.5:.1f} {sy - 1.5:.1f} "
        f"Q{sx - 4.0:.1f} {sy + 5.2:.1f} {tx - 2.5:.1f} {ty + 2.2:.1f} "
        f"Q{mid_bx - 1.0:.1f} {mid_by:.1f} {bx - 5.0:.1f} {by - 4.0:.1f} Z"
    )
    nos_rx = 4.4 if is_asura else 3.4
    return (
        f'<g class="tq-nose">'
        f'<path d="{bridge_sh}" fill="{shade}" opacity=".24" stroke="none"/>'
        f'<ellipse cx="{tx - 4.0:.1f}" cy="{ty + 1.0:.1f}" rx="9.0" ry="6.2" fill="{warm}" opacity=".34" stroke="none"/>'
        # Warm dorsal bridge highlight & tip specular dot
        f'<path d="M{bx - 0.8:.1f} {by + 4.5:.1f} Q{mid_bx - 2.2:.1f} {mid_by:.1f} {tx - 3.8:.1f} {ty - 1.2:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="3.2" opacity=".60" stroke-linecap="round"/>'
        f'<ellipse cx="{tx - 4.2:.1f}" cy="{ty - 0.6:.1f}" rx="2.9" ry="1.9" fill="{HIGHLIGHT_CREAM}" opacity=".58" stroke="none"/>'
        f'<path d="{keystone_d}" fill="none" stroke="{shade}" stroke-width="2.6" opacity=".62" stroke-linecap="round"/>'
        f'<path d="{nose_tip_d}" fill="none" stroke="{INK_PRIMARY}" stroke-width="{3.3 if tm["is_female"] else 3.9:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        # Sculpted near nostril wing contour + alar dome highlight + comma-shaped nostril + far nostril hint
        f'<path d="M{wing_x + 2.5:.1f} {sy - 9.0:.1f} C{wing_x - 4.2:.1f} {sy - 1.8:.1f} {wing_x + 2.2:.1f} {sy + 3.6:.1f} {wing_x + 9.8:.1f} {sy + 0.9:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="3.1" opacity=".84" stroke-linecap="round"/>'
        f'<path d="M{wing_x + 3.5:.1f} {sy - 5.2:.1f} Q{wing_x + 6.5:.1f} {sy - 6.0:.1f} {wing_x + 9.2:.1f} {sy - 3.6:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="1.8" opacity=".46" stroke-linecap="round"/>'
        f'<path d="M{wing_x + 6.5 - nos_rx:.1f} {sy - 0.2:.1f} Q{wing_x + 6.5:.1f} {sy - 3.2:.1f} {wing_x + 6.5 + nos_rx:.1f} {sy - 1.0:.1f} '
        f'Q{wing_x + 6.5:.1f} {sy + 1.2:.1f} {wing_x + 6.5 - nos_rx:.1f} {sy - 0.2:.1f} Z" '
        f'fill="{SHADE_UMBER}" opacity=".78" stroke="none"/>'
        f'<ellipse cx="{sx + 4.8:.1f}" cy="{sy - 1.2:.1f}" rx="2.3" ry="1.3" fill="{SHADE_UMBER}" opacity=".54" stroke="none"/>'
        '</g>'
    )


def build_tq_mouth_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    expression: str = "calm",
    viseme: Optional[str] = None,
    mouth_open: float = 0.0,
) -> str:
    """Sculpted 3/4 lips (Cupid's bow upper lip, philtrum hint, shaded lower lip, warm highlight & viseme support)."""
    mcx = tm["mouth_cx"]
    jd = _safe_num(tm.get("dyn_jaw_drop", 0.0), 0.0, 0.0, 40.0)
    my = tm["mouth_y"] + jd * 0.20
    uly = tm["upper_lip_y"]
    lly = tm["lower_lip_y"] + jd * 0.55
    expr = str(expression or "calm").lower()
    vis, mo = _viseme_to_mouth_open(viseme, max(_safe_num(mouth_open, 0.0), jd / 30.0))

    if tm.get("is_asura"):
        lip_col = LIP_ASURA
    elif tm["is_kid"]:
        lip_col = LIP_CHILD
    elif tm["is_elder"]:
        lip_col = LIP_ELDER
    elif tm["is_female"]:
        lip_col = LIP_FEMALE
    else:
        lip_col = LIP_MALE

    lip_up = _mix(lip_col, 0.82)
    lip_lo_sh = _mix(lip_col, 0.88)
    w_near = 25.0 if tm["is_asura"] else (19.0 if tm["is_kid"] else (21.0 if tm["is_female"] else 23.0))
    w_far = w_near * 0.72
    lx0, rx0 = mcx - w_near, mcx + w_far

    corner_dy = -5.2 if (expr in ("smile", "joy", "triumphant", "smirk_mischief") or vis == "smile") else (
        4.6 if (expr in ("sad", "stern", "worried", "angry", "fierce_raudra") or vis == "stern" or tm.get("is_asura")) else -1.2
    )

    # Subtle philtrum highlight above Cupid's bow
    phil_svg = (
        f'<path d="M{mcx - 2.0:.1f} {tm["subnasale_y"] + 2.0:.1f} Q{mcx:.1f} {(tm["subnasale_y"] + uly)*0.5:.1f} {mcx + 1.0:.1f} {uly - 1.0:.1f}" '
        f'fill="none" stroke="{sk["shade"]}" stroke-width="2.0" opacity=".32" stroke-linecap="round"/>'
    )

    if mo > 0.06:
        open_h = 8.0 + mo * 22.0
        cav_d = (
            f"M{lx0 + 2.0:.1f} {my + corner_dy*0.4:.1f} "
            f"Q{mcx + 2.0:.1f} {uly + 3.0:.1f} {rx0 - 1.0:.1f} {my + corner_dy*0.35:.1f} "
            f"Q{mcx + 1.0:.1f} {my + open_h:.1f} {lx0 + 2.0:.1f} {my + corner_dy*0.4:.1f} Z"
        )
        teeth = (
            f'<path d="M{lx0 + 6.0:.1f} {my + 1.5:.1f} Q{mcx + 2.0:.1f} {uly + 4.5:.1f} {rx0 - 4.0:.1f} {my + 1.2:.1f} '
            f'L{rx0 - 5.0:.1f} {my + 6.5:.1f} Q{mcx + 2.0:.1f} {my + 8.0:.1f} {lx0 + 7.0:.1f} {my + 6.5:.1f} Z" '
            f'fill="{SCLERA_WARM}" stroke="none"/>'
        )
        tongue = (
            f'<ellipse cx="{mcx:.1f}" cy="{my + open_h - 4.5:.1f}" rx="{w_near*0.42:.1f}" ry="4.2" fill="{TONGUE_WARM}" stroke="none"/>'
        ) if open_h > 13.0 else ""
        return (
            f'<g class="tq-mouth-open">{phil_svg}'
            f'<path d="{cav_d}" fill="{MOUTH_INTERIOR}" stroke="{INK_PRIMARY}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'{teeth}{tongue}'
            f'<path d="M{lx0:.1f} {my + corner_dy*0.4:.1f} Q{mcx - 5.0:.1f} {uly - 2.0:.1f} {mcx + 2.0:.1f} {uly + 0.5:.1f} '
            f'Q{mcx + 8.0:.1f} {uly - 1.5:.1f} {rx0:.1f} {my + corner_dy*0.35:.1f} '
            f'Q{mcx + 2.0:.1f} {my + 2.0:.1f} {lx0:.1f} {my + corner_dy*0.4:.1f} Z" fill="{lip_up}" opacity=".88" stroke="none"/>'
            f'<path d="M{lx0 + 3.0:.1f} {my + open_h*0.45:.1f} Q{mcx + 1.0:.1f} {my + open_h + 7.5:.1f} {rx0 - 2.0:.1f} {my + open_h*0.42:.1f} '
            f'Q{mcx + 1.0:.1f} {my + open_h - 0.5:.1f} {lx0 + 3.0:.1f} {my + open_h*0.45:.1f} Z" fill="{lip_col}" opacity=".90" stroke="none"/>'
            f'<ellipse cx="{mcx + 1.0:.1f}" cy="{my + open_h + 2.8:.1f}" rx="5.0" ry="1.8" fill="{HIGHLIGHT_CREAM}" opacity=".46" stroke="none"/>'
            '</g>'
        )

    return (
        f'<g class="tq-mouth">{phil_svg}'
        # Upper lip with Cupid's bow peaks
        f'<path d="M{lx0:.1f} {my + corner_dy:.1f} '
        f'Q{mcx - 7.0:.1f} {uly - 2.2:.1f} {mcx + 1.0:.1f} {uly + 1.0:.1f} '
        f'Q{mcx + 8.0:.1f} {uly - 2.0:.1f} {rx0:.1f} {my + corner_dy*0.85:.1f} '
        f'Q{mcx + 1.5:.1f} {my + 2.2:.1f} {lx0:.1f} {my + corner_dy:.1f} Z" '
        f'fill="{lip_up}" opacity=".88" stroke="none"/>'
        # Lower lip pillow + underside shadow + warm cream highlight
        f'<path d="M{lx0 + 2.0:.1f} {my + corner_dy*0.85:.1f} '
        f'Q{mcx + 1.5:.1f} {my + 2.4:.1f} {rx0 - 1.5:.1f} {my + corner_dy*0.75:.1f} '
        f'Q{mcx + 1.5:.1f} {lly + 4.8:.1f} {lx0 + 2.0:.1f} {my + corner_dy*0.85:.1f} Z" '
        f'fill="{lip_col}" opacity=".90" stroke="none"/>'
        f'<path d="M{mcx - 10.0:.1f} {lly + 1.2:.1f} Q{mcx + 1.5:.1f} {lly + 4.6:.1f} {mcx + 10.0:.1f} {lly + 0.8:.1f}" '
        f'fill="none" stroke="{lip_lo_sh}" stroke-width="2.2" opacity=".56" stroke-linecap="round"/>'
        f'<ellipse cx="{mcx + 1.5:.1f}" cy="{lly - 3.2:.1f}" rx="5.8" ry="2.2" fill="{HIGHLIGHT_CREAM}" opacity=".54" stroke="none"/>'
        # Crisp expressive mouth line + corner dimples + mentolabial shadow
        f'<path d="M{lx0 - 1.0:.1f} {my + corner_dy:.1f} Q{mcx + 1.5:.1f} {my + 2.4:.1f} {rx0 + 0.5:.1f} {my + corner_dy*0.85:.1f}" '
        f'fill="none" stroke="{INK_PRIMARY}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<ellipse cx="{mcx + 1.0:.1f}" cy="{lly + 9.5:.1f}" rx="11.0" ry="3.8" fill="{SHADE_UMBER}" opacity=".18" stroke="none"/>'
        '</g>'
    )


def build_tq_forehead_mark_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    tilak: Optional[str] = None,
    bindi: bool = False,
    third_eye: bool = False,
) -> str:
    """Perspective-foreshortened forehead marks seated squarely along the 3/4 forehead midline."""
    t_style = str(tilak or "").lower().strip()
    if not t_style and not bindi and not third_eye:
        return ""
    mx = tm["mid_x"] + 2.0
    by = tm["brow_y"]
    parts: List[str] = ['<g class="tq-forehead-mark">']

    if t_style in ("namam", "vaishnava", "urdhvapundra"):
        # Perspective-foreshortened U-shaped Vaishnava namam wrapping gently with the 3/4 brow cylinder
        parts.append(
            f'<path d="M{mx - 9.8:.1f} {by - 37.0:.1f} Q{mx - 8.6:.1f} {by - 20.0:.1f} {mx - 7.4:.1f} {by - 4.0:.1f} '
            f'Q{mx - 0.4:.1f} {by + 2.8:.1f} {mx + 6.0:.1f} {by - 4.0:.1f} '
            f'Q{mx + 6.8:.1f} {by - 20.0:.1f} {mx + 7.0:.1f} {by - 35.5:.1f}" '
            f'fill="none" stroke="{VIBHUTI_WARM}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{mx - 0.6:.1f} {by - 31.5:.1f} Q{mx - 0.4:.1f} {by - 18.0:.1f} {mx - 0.6:.1f} {by - 3.8:.1f}" '
            f'fill="none" stroke="{RUBY_RED}" stroke-width="3.0" stroke-linecap="round"/>'
        )
    elif t_style in ("tripundra", "shaiva", "vibhuti"):
        # 3 perspective-curved horizontal vibhuti bands wrapping around the 3/4 brow cylinder
        for idx, dy in enumerate((-9.5, -20.5, -31.5)):
            w_l = 34.0 - idx * 2.2
            w_r = 21.0 - idx * 1.4
            # Subtle warm shade under-stroke so vibhuti reads crisply across all skin tones
            parts.append(
                f'<path d="M{mx - w_l:.1f} {by + dy + 3.2:.1f} Q{mx + 1.0:.1f} {by + dy - 3.2:.1f} {mx + w_r:.1f} {by + dy + 2.6:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="5.0" opacity=".28" stroke-linecap="round"/>'
                f'<path d="M{mx - w_l:.1f} {by + dy + 2.6:.1f} Q{mx + 1.0:.1f} {by + dy - 3.8:.1f} {mx + w_r:.1f} {by + dy + 2.0:.1f}" '
                f'fill="none" stroke="{VIBHUTI_WARM}" stroke-width="3.8" opacity=".95" stroke-linecap="round"/>'
            )
        if not third_eye:
            parts.append(
                f'<ellipse cx="{mx:.1f}" cy="{by - 21.5:.1f}" rx="4.0" ry="4.5" fill="{RUBY_RED}" stroke="{INK_CRAYON}" stroke-width="1.2"/>'
            )
    elif t_style in ("tilak", "chandan", "shakta", "royal"):
        fill_c = CHANDAN_SAFFRON if t_style == "chandan" else RUBY_RED
        parts.append(
            f'<path d="M{mx:.1f} {by - 34.0:.1f} C{mx + 5.0:.1f} {by - 18.0:.1f} {mx + 4.5:.1f} {by - 4.0:.1f} {mx:.1f} {by - 2.0:.1f} '
            f'C{mx - 5.5:.1f} {by - 4.0:.1f} {mx - 6.0:.1f} {by - 18.0:.1f} {mx:.1f} {by - 34.0:.1f} Z" '
            f'fill="{fill_c}" stroke="{INK_CRAYON}" stroke-width="1.2"/>'
        )

    if bindi:
        parts.append(
            f'<ellipse cx="{mx:.1f}" cy="{by - 8.5:.1f}" rx="5.0" ry="6.2" fill="{RUBY_RED}" stroke="{INK_PRIMARY}" stroke-width="1.4"/>'
            f'<circle cx="{mx - 1.2:.1f}" cy="{by - 10.2:.1f}" r="1.4" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
        )

    if third_eye:
        ty = by - 22.0
        parts.append(
            f'<path d="M{mx:.1f} {ty - 14.0:.1f} Q{mx + 8.0:.1f} {ty:.1f} {mx:.1f} {ty + 14.0:.1f} '
            f'Q{mx - 9.0:.1f} {ty:.1f} {mx:.1f} {ty - 14.0:.1f} Z" '
            f'fill="{SCLERA_ASURA if tm.get("is_asura") else SCLERA_WARM}" stroke="{INK_PRIMARY}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<ellipse cx="{mx:.1f}" cy="{ty:.1f}" rx="3.4" ry="6.2" fill="{IRIS_ASURA}" stroke="none"/>'
            f'<ellipse cx="{mx + 0.4:.1f}" cy="{ty:.1f}" rx="1.7" ry="3.2" fill="{INK_DEEP}" stroke="none"/>'
            f'<circle cx="{mx + 1.4:.1f}" cy="{ty - 2.4:.1f}" r="1.4" fill="{HIGHLIGHT_CREAM}" stroke="none"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def build_tq_tusk_svg(tm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Twin curved warm-ivory Asura fangs (full near tusk + foreshortened far tusk) in 3/4 view."""
    if not tm.get("has_tusk", False):
        return ""
    mcx = tm["mouth_cx"]
    jd = _safe_num(tm.get("dyn_jaw_drop", 0.0), 0.0, 0.0, 40.0)
    my = tm["mouth_y"] + jd * 0.25
    lly = tm["lower_lip_y"] + jd * 0.55

    # Near curved lower canine tusk
    nx0, ny0 = mcx - 20.0, lly - 2.0
    ntx, nty = mcx - 34.0, my - 26.0
    near_tusk = (
        f"M{nx0 - 4.0:.1f} {ny0 + 1.0:.1f} "
        f"C{nx0 - 15.0:.1f} {ny0 - 4.0:.1f} {ntx - 2.0:.1f} {nty + 14.0:.1f} {ntx:.1f} {nty:.1f} "
        f"C{ntx + 9.0:.1f} {nty + 10.0:.1f} {nx0 + 2.0:.1f} {ny0 - 11.0:.1f} {nx0 + 5.5:.1f} {ny0 - 2.0:.1f} Z"
    )
    # Far foreshortened curved lower canine tusk
    fx0, fy0 = mcx + 14.0, lly - 2.5
    ftx, fty = mcx + 27.0, my - 23.0
    far_tusk = (
        f"M{fx0 + 3.5:.1f} {fy0 + 1.0:.1f} "
        f"C{fx0 + 13.0:.1f} {fy0 - 4.0:.1f} {ftx + 2.0:.1f} {fty + 13.0:.1f} {ftx:.1f} {fty:.1f} "
        f"C{ftx - 8.0:.1f} {fty + 9.0:.1f} {fx0 - 2.0:.1f} {fy0 - 10.0:.1f} {fx0 - 4.5:.1f} {fy0 - 2.0:.1f} Z"
    )
    return (
        f'<g class="tq-asura-tusks">'
        f'<path d="{far_tusk}" fill="{TUSK_IVORY}" stroke="{INK_PRIMARY}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M{fx0 - 1.0:.1f} {fy0 - 1.0:.1f} Q{fx0 + 5.0:.1f} {fy0 - 4.0:.1f} {fx0 + 7.0:.1f} {fy0 - 7.0:.1f}" '
        f'fill="none" stroke="{TUSK_SHADE}" stroke-width="3.0" opacity=".72" stroke-linecap="round"/>'
        f'<path d="{near_tusk}" fill="{TUSK_IVORY}" stroke="{INK_PRIMARY}" stroke-width="3.4" stroke-linejoin="round"/>'
        f'<path d="M{nx0 + 1.0:.1f} {ny0 - 1.0:.1f} Q{nx0 - 5.0:.1f} {ny0 - 4.0:.1f} {nx0 - 7.0:.1f} {ny0 - 7.0:.1f}" '
        f'fill="none" stroke="{TUSK_SHADE}" stroke-width="3.2" opacity=".74" stroke-linecap="round"/>'
        f'<path d="M{nx0 - 3.0:.1f} {ny0 - 6.0:.1f} Q{ntx + 2.0:.1f} {nty + 9.0:.1f} {ntx + 1.5:.1f} {nty + 3.0:.1f}" '
        f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="2.2" opacity=".82" stroke-linecap="round"/>'
        '</g>'
    )


def build_tq_mustache_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: Optional[str] = None,
    style: str = "royal",
) -> str:
    """Asymmetric perspective-foreshortened layered royal mustache in 3/4 view."""
    b_base, b_sh, b_hi = _resolve_hair_tones(hair_color, is_elder=tm.get("is_elder", False))
    mcx = tm["mouth_cx"] + 1.0
    uly = tm["upper_lip_y"]
    my = tm["mouth_y"]
    curl = -10.0 if style in ("royal", "handlebar", "warrior") else 8.0

    near_d = (
        f"M{mcx:.1f} {uly - 4.5:.1f} "
        f"C{mcx - 14.0:.1f} {uly - 5.0:.1f} {mcx - 29.0:.1f} {my + 11.0:.1f} {mcx - 44.0:.1f} {my + 5.0 + curl*0.65:.1f} "
        f"C{mcx - 51.0:.1f} {my - 1.0 + curl:.1f} {mcx - 42.0:.1f} {my - 6.0 + curl:.1f} {mcx - 37.5:.1f} {my + 0.5 + curl*0.3:.1f} "
        f"C{mcx - 26.0:.1f} {my + 0.5:.1f} {mcx - 14.0:.1f} {uly + 6.0:.1f} {mcx:.1f} {uly + 4.5:.1f} Z"
    )
    far_d = (
        f"M{mcx:.1f} {uly - 4.5:.1f} "
        f"C{mcx + 11.0:.1f} {uly - 4.5:.1f} {mcx + 23.0:.1f} {my + 9.0:.1f} {mcx + 33.0:.1f} {my + 4.5 + curl*0.55:.1f} "
        f"C{mcx + 38.0:.1f} {my - 0.5 + curl*0.85:.1f} {mcx + 31.0:.1f} {my - 5.0 + curl*0.85:.1f} {mcx + 27.5:.1f} {my + 0.5 + curl*0.25:.1f} "
        f"C{mcx + 18.0:.1f} {my + 0.5:.1f} {mcx + 10.0:.1f} {uly + 5.5:.1f} {mcx:.1f} {uly + 4.5:.1f} Z"
    )
    return (
        f'<g class="tq-royal-mustache">'
        f'<path d="{far_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="{near_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.4" stroke-linejoin="round"/>'
        f'<path d="M{mcx - 4.0:.1f} {uly + 0.5:.1f} Q{mcx - 20.0:.1f} {my + 2.5:.1f} {mcx - 36.0:.1f} {my + 2.0 + curl*0.4:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.2" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M{mcx + 3.0:.1f} {uly + 0.5:.1f} Q{mcx + 15.0:.1f} {my + 2.5:.1f} {mcx + 26.0:.1f} {my + 2.0 + curl*0.35:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.0" opacity=".56" stroke-linecap="round"/>'
        '</g>'
    )


def build_tq_beard_svg(
    tm: Dict[str, Any],
    sk: Dict[str, str],
    hair_color: Optional[str] = None,
    beard_style: str = "sage_flowing",
) -> str:
    """Flowing multi-layered 3/4 sage beard & sweeping mustache wrapping cleanly from near sideburn around chin & far jaw."""
    b_base, b_sh, b_hi = _resolve_hair_tones(hair_color, is_elder=(tm.get("is_elder", False) or beard_style == "sage_flowing"))
    ex, ey = tm["near_ear_x"], tm["near_ear_y"]
    njx, njy = tm["near_jaw_x"], tm["near_jaw_y"]
    fjx, fjy = tm["far_jaw_x"], tm["far_jaw_y"]
    cx, cy = tm["chin_x"], tm["chin_y"] + _safe_num(tm.get("dyn_jaw_drop", 0.0))
    mcx, my = tm["mouth_cx"], tm["mouth_y"]
    uly = tm["upper_lip_y"]
    lly = tm["lower_lip_y"]

    tip_y = cy + (128.0 if beard_style == "sage_flowing" else 42.0)
    tip_x = cx - 4.0

    # Sculpted multi-lock flowing 3/4 sage beard with organic wavy taper
    beard_d = (
        f"M{ex + 10.0:.1f} {ey + 10.0:.1f} "
        f"C{ex + 22.0:.1f} {ey + 44.0:.1f} {mcx - 32.0:.1f} {my + 22.0:.1f} {mcx - 15.0:.1f} {lly + 8.0:.1f} "
        f"Q{mcx + 2.0:.1f} {lly + 13.0:.1f} {mcx + 17.0:.1f} {lly + 6.0:.1f} "
        f"Q{fjx - 2.0:.1f} {fjy - 16.0:.1f} {fjx + 4.0:.1f} {fjy - 2.0:.1f} "
        f"C{fjx + 7.0:.1f} {cy + 40.0:.1f} {tip_x + 30.0:.1f} {tip_y - 26.0:.1f} {tip_x + 14.0:.1f} {tip_y - 14.0:.1f} "
        f"C{tip_x + 10.0:.1f} {tip_y - 4.0:.1f} {tip_x + 4.0:.1f} {tip_y + 2.0:.1f} {tip_x - 2.0:.1f} {tip_y:.1f} "
        f"C{tip_x - 18.0:.1f} {tip_y - 4.0:.1f} {tip_x - 26.0:.1f} {tip_y - 18.0:.1f} {tip_x - 34.0:.1f} {tip_y - 16.0:.1f} "
        f"C{njx + 2.0:.1f} {cy + 56.0:.1f} {njx - 4.0:.1f} {njy + 8.0:.1f} {njx - 4.0:.1f} {njy + 4.0:.1f} "
        f"C{ex - 3.0:.1f} {ey + 48.0:.1f} {ex + 2.0:.1f} {ey + 24.0:.1f} {ex + 10.0:.1f} {ey + 10.0:.1f} Z"
    )
    # Soft, organically curved flowing sage mustache (replaces stiff inverted-V)
    stache_l = (
        f"M{mcx + 1.0:.1f} {uly - 2.5:.1f} "
        f"C{mcx - 12.0:.1f} {uly - 4.5:.1f} {mcx - 28.0:.1f} {my + 2.0:.1f} {mcx - 40.0:.1f} {my + 22.0:.1f} "
        f"C{mcx - 32.0:.1f} {my + 26.0:.1f} {mcx - 20.0:.1f} {my + 16.0:.1f} {mcx - 12.0:.1f} {my + 6.5:.1f} "
        f"Q{mcx - 4.0:.1f} {uly + 7.5:.1f} {mcx + 1.0:.1f} {uly + 4.8:.1f} Z"
    )
    stache_r = (
        f"M{mcx + 1.0:.1f} {uly - 2.5:.1f} "
        f"C{mcx + 11.0:.1f} {uly - 4.0:.1f} {mcx + 24.0:.1f} {my + 2.0:.1f} {mcx + 31.0:.1f} {my + 20.0:.1f} "
        f"C{mcx + 24.0:.1f} {my + 23.0:.1f} {mcx + 15.0:.1f} {my + 14.0:.1f} {mcx + 10.0:.1f} {my + 6.0:.1f} "
        f"Q{mcx + 4.0:.1f} {uly + 7.0:.1f} {mcx + 1.0:.1f} {uly + 4.8:.1f} Z"
    )
    return (
        f'<g class="tq-sage-beard">'
        f'<path d="{beard_d}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="5.0" stroke-linejoin="round"/>'
        # Sculpted shadow locks for multi-strand volume
        f'<path d="M{njx + 10.0:.1f} {njy + 14.0:.1f} C{njx + 20.0:.1f} {cy + 44.0:.1f} {tip_x - 26.0:.1f} {tip_y - 24.0:.1f} {tip_x - 18.0:.1f} {tip_y - 12.0:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="5.0" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M{mcx - 12.0:.1f} {lly + 18.0:.1f} C{cx - 10.0:.1f} {cy + 48.0:.1f} {tip_x - 8.0:.1f} {tip_y - 36.0:.1f} {tip_x - 4.0:.1f} {tip_y - 8.0:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M{mcx + 12.0:.1f} {lly + 16.0:.1f} C{cx + 16.0:.1f} {cy + 44.0:.1f} {tip_x + 18.0:.1f} {tip_y - 38.0:.1f} {tip_x + 12.0:.1f} {tip_y - 16.0:.1f}" '
        f'fill="none" stroke="{b_sh}" stroke-width="3.4" opacity=".48" stroke-linecap="round"/>'
        # Sunlit S-curved silver highlight strands
        f'<path d="M{cx + 2.0:.1f} {cy + 14.0:.1f} C{cx + 8.0:.1f} {cy + 50.0:.1f} {tip_x + 4.0:.1f} {tip_y - 32.0:.1f} {tip_x:.1f} {tip_y - 8.0:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="4.4" opacity=".82" stroke-linecap="round"/>'
        f'<path d="M{cx - 24.0:.1f} {cy + 16.0:.1f} C{cx - 20.0:.1f} {cy + 54.0:.1f} {tip_x - 20.0:.1f} {tip_y - 32.0:.1f} {tip_x - 16.0:.1f} {tip_y - 14.0:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="3.6" opacity=".70" stroke-linecap="round"/>'
        f'<path d="M{fjx - 4.0:.1f} {fjy + 12.0:.1f} Q{tip_x + 20.0:.1f} {cy + 52.0:.1f} {tip_x + 12.0:.1f} {tip_y - 22.0:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="3.2" opacity=".62" stroke-linecap="round"/>'
        # Under-lip soul-patch shadow + flowing mustache
        f'<ellipse cx="{mcx + 1.0:.1f}" cy="{lly + 10.5:.1f}" rx="12.0" ry="4.5" fill="{b_sh}" opacity=".42" stroke="none"/>'
        f'<path d="{stache_r}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="{stache_l}" fill="{b_base}" stroke="{INK_PRIMARY}" stroke-width="3.4" stroke-linejoin="round"/>'
        f'<path d="M{mcx - 3.0:.1f} {uly + 0.5:.1f} Q{mcx - 20.0:.1f} {my + 5.0:.1f} {mcx - 33.0:.1f} {my + 17.5:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.5" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M{mcx + 3.0:.1f} {uly + 0.5:.1f} Q{mcx + 16.0:.1f} {my + 5.0:.1f} {mcx + 25.0:.1f} {my + 15.5:.1f}" '
        f'fill="none" stroke="{b_hi}" stroke-width="2.2" opacity=".68" stroke-linecap="round"/>'
        '</g>'
    )


def build_tq_age_lines_svg(tm: Dict[str, Any], sk: Dict[str, str]) -> str:
    """Delicate warm sculptural age lines for 3/4 elder/sage portraits."""
    if not tm.get("is_elder", False):
        return ""
    shade = sk["shade"]
    mx = tm["mid_x"]
    by = tm["brow_y"]
    ey = tm["eye_y"]
    nx = tm["near_eye_x"]
    sx, sy = tm["subnasale_x"], tm["subnasale_y"]
    mcx, my = tm["mouth_cx"], tm["mouth_y"]
    return (
        f'<g class="tq-age-lines" fill="none" stroke="{shade}" stroke-width="2.4" opacity=".62" stroke-linecap="round">'
        f'<path d="M{mx - 42.0:.1f} {by - 42.0:.1f} Q{mx:.1f} {by - 46.0:.1f} {mx + 30.0:.1f} {by - 41.0:.1f}"/>'
        f'<path d="M{mx - 36.0:.1f} {by - 28.0:.1f} Q{mx:.1f} {by - 32.0:.1f} {mx + 26.0:.1f} {by - 27.0:.1f}"/>'
        f'<path d="M{nx - 24.0:.1f} {ey - 2.0:.1f} l-10 -4 M{nx - 24.0:.1f} {ey + 5.0:.1f} l-11 3"/>'
        f'<path d="M{sx - 18.0:.1f} {sy + 2.0:.1f} Q{mcx - 28.0:.1f} {my - 2.0:.1f} {mcx - 30.0:.1f} {my + 16.0:.1f}"/>'
        '</g>'
    )


def build_tq_head_svg(
    face: str = "oval",
    gender: str = "male",
    age: str = "adult",
    nose_style: str = "straight",
    skin: Any = "tan",
    expression: str = "calm",
    uid: str = "tqfa",
    facing: int = 1,
    hair_color: str = HAIR_ESPRESSO,
    jaw_drop: float = 0.0,
    include_neck: bool = True,
    include_shading: bool = True,
    include_ear: bool = True,
    include_features: bool = True,
    face_profile: Optional[str] = None,
    asura: bool = False,
    tusks: bool = False,
    blink: float = 0.0,
    viseme: Optional[str] = None,
    mouth_open: float = 0.0,
    beard: Optional[bool] = None,
    mustache: Optional[bool] = None,
    brow_dy: float = 0.0,
    tilak: Optional[str] = None,
    bindi: Optional[bool] = None,
    third_eye: bool = False,
    earring: Optional[str] = None,
    hairline: bool = True,
) -> Dict[str, Any]:
    """
    Build a complete sculpted 3/4-view close-up head with warm crayon form shading,
    expressive almond/lotus eyes, sculpted nose & lips, ornate ear & earring anchor,
    smooth hairline/temple seating, perspective-foreshortened forehead marks, tusks,
    layered royal mustache, and flowing sage beard.
    """
    sk = _resolve_skin(skin)
    jd_clean = _safe_num(jaw_drop, 0.0, 0.0, 40.0)
    mo_clean = _safe_num(mouth_open, 0.0, 0.0, 1.0)
    bl_clean = _safe_num(blink, 0.0, 0.0, 1.0)
    bdy_clean = _safe_num(brow_dy, 0.0, -24.0, 24.0)
    face_dir = _safe_facing(facing)

    # Derive jaw drop from mouth_open if caller only passed mouth_open/viseme
    vis_norm, mo_eff = _viseme_to_mouth_open(viseme, mo_clean)
    if jd_clean <= 0.1 and mo_eff > 0.04:
        jd_clean = mo_eff * 22.0

    paths = build_tq_head_paths(
        face=face, gender=gender, age=age, nose_style=nose_style, jaw_drop=jd_clean,
        face_profile=face_profile, expression=expression, asura=asura, tusks=tusks,
    )
    tm = paths["tm"]
    warm = sk.get("warm") or _skin_warm_from_hex(sk["base"])
    shade = sk["shade"]
    light = sk["light"]

    defs = (
        f'<clipPath id="{uid}_tqHeadC"><path d="{paths["head_d"]}"/></clipPath>'
        f'<clipPath id="{uid}_tqNeckC"><path d="{paths["neck_d"]}"/></clipPath>'
        f'<linearGradient id="{uid}_tqSkinG" x1="82%" y1="18%" x2="14%" y2="85%">'
        f'<stop offset="0%" stop-color="{light}"/>'
        f'<stop offset="40%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="76%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{shade}"/></linearGradient>'
        f'<radialGradient id="{uid}_tqSubW" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{warm}" stop-opacity=".54"/>'
        f'<stop offset="60%" stop-color="{warm}" stop-opacity=".20"/>'
        f'<stop offset="100%" stop-color="{warm}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}_tqSpec" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{HIGHLIGHT_CREAM}" stop-opacity=".58"/>'
        f'<stop offset="100%" stop-color="{light}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{uid}_tqSideSh" x1="0%" y1="45%" x2="48%" y2="52%">'
        f'<stop offset="0%" stop-color="{INK_DEEP}" stop-opacity=".28"/>'
        f'<stop offset="55%" stop-color="{shade}" stop-opacity=".14"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="0"/></linearGradient>'
    )

    parts: List[str] = []
    if include_neck:
        nk = tm["neck_half"]
        parts.append(
            f'<path d="{paths["neck_d"]}" fill="url(#{uid}_tqSkinG)" stroke="none"/>'
            f'<g clip-path="url(#{uid}_tqNeckC)" stroke="none">'
            f'<path d="M{536-nk-12:.0f} 846 H{544+nk+10:.0f} V902 Q554 926 {536-nk-12:.0f} 894 Z" fill="{INK_DEEP}" opacity=".34"/>'
            f'</g>'
            f'<path d="{paths["neck_d"]}" fill="none" stroke="{INK_PRIMARY}" stroke-width="6.5" stroke-linejoin="round"/>'
        )

    parts.append(f'<path d="{paths["head_d"]}" fill="url(#{uid}_tqSkinG)" stroke="none"/>')

    if include_shading:
        parts.append(
            f'<g clip-path="url(#{uid}_tqHeadC)" stroke="none">'
            f'<rect x="{tm["near_temple_x"]-12:.0f}" y="{tm["top_y"]-8:.0f}" width="260" height="340" fill="url(#{uid}_tqSideSh)"/>'
            # Subtle brow-ridge-to-temple plane sculpt on near & far temples
            f'<ellipse cx="{tm["near_temple_x"] + 26:.1f}" cy="{tm["brow_y"] - 8:.1f}" rx="22" ry="26" fill="{shade}" opacity=".16"/>'
            f'<ellipse cx="{tm["far_fore_x"] - 10:.1f}" cy="{tm["far_brow_y"] - 14:.1f}" rx="16" ry="22" fill="{shade}" opacity=".12"/>'
            # Orbital brow-socket subtle depth for both eyes
            f'<ellipse cx="{tm["near_eye_x"]:.1f}" cy="{tm["eye_y"] - 4:.1f}" rx="28" ry="18" fill="{SHADE_PLUM}" opacity="{0.28 if tm["is_asura"] else 0.16:.2f}"/>'
            f'<ellipse cx="{tm["far_eye_x"]:.1f}" cy="{tm["eye_y"] - 4:.1f}" rx="22" ry="16" fill="{SHADE_PLUM}" opacity="{0.26 if tm["is_asura"] else 0.14:.2f}"/>'
            # Cheekbone warm specular & blush
            f'<ellipse cx="{tm["far_cheek_x"] - 14:.1f}" cy="{tm["far_cheek_y"] - 6:.1f}" rx="20" ry="13" fill="url(#{uid}_tqSpec)" opacity=".72"/>'
            f'<ellipse cx="{tm["far_cheek_x"] - 16:.1f}" cy="{tm["far_cheek_y"] + 8:.1f}" rx="24" ry="17" fill="url(#{uid}_tqSubW)" opacity="{0.58 if tm["is_female"] else 0.42:.2f}"/>'
            f'<ellipse cx="{540.0 - tm["hw"]*0.22:.1f}" cy="{tm["eye_y"] + 46:.1f}" rx="30" ry="20" fill="url(#{uid}_tqSubW)" opacity="{0.56 if tm["is_female"] else 0.40:.2f}"/>'
            # Chin highlight & far-rim warm light
            f'<ellipse cx="{tm["chin_x"] - 2:.1f}" cy="{tm["chin_y"] - 16:.1f}" rx="15" ry="9" fill="url(#{uid}_tqSpec)" opacity=".50"/>'
            f'<path d="M{tm["far_brow_x"] - 3:.1f} {tm["far_brow_y"] - 8:.1f} '
            f'Q{tm["far_orb_x"] - 2:.1f} {tm["far_orb_y"]:.1f} {tm["far_cheek_x"] - 3:.1f} {tm["far_cheek_y"] + 4:.1f}" '
            f'fill="none" stroke="{HIGHLIGHT_CREAM}" stroke-width="4.5" opacity=".52" stroke-linecap="round"/>'
            '</g>'
        )

    parts.append(
        f'<path d="{paths["head_d"]}" fill="none" stroke="{INK_PRIMARY}" stroke-width="6.5" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )

    if hairline:
        parts.append(build_tq_hairline_svg(tm, sk, hair_color=hair_color))

    if include_features:
        parts.append(
            build_tq_eye_brow_svg(
                tm, sk, uid=uid, expression=expression,
                hair_color=hair_color, blink=bl_clean, brow_dy=bdy_clean,
            )
        )
        parts.append(build_tq_nose_svg(tm, sk))
        parts.append(
            build_tq_mouth_svg(
                tm, sk, expression=expression, viseme=vis_norm, mouth_open=mo_eff,
            )
        )
        show_beard = tm.get("has_beard", False) if beard is None else bool(beard)
        if show_beard:
            parts.append(build_tq_beard_svg(tm, sk, hair_color=hair_color))
        elif bool(mustache):
            parts.append(build_tq_mustache_svg(tm, sk, hair_color=hair_color))
        if tm.get("has_tusk", False):
            parts.append(build_tq_tusk_svg(tm, sk))
        parts.append(build_tq_age_lines_svg(tm, sk))
        parts.append(
            build_tq_forehead_mark_svg(
                tm, sk, tilak=tilak, bindi=bool(bindi), third_eye=bool(third_eye),
            )
        )

    if include_ear:
        parts.append(build_tq_ear_svg(tm, sk, uid=uid, earring=earring))

    inner_svg = "".join(parts)
    if face_dir < 0:
        svg = f'<g transform="translate(1080 0) scale(-1 1)">{inner_svg}</g>'
    else:
        svg = f'<g>{inner_svg}</g>'

    return dict(defs=defs, svg=svg, paths=paths, tm=tm)


# ---------------------------------------------------------------------------
# 10. ZERO-BOILERPLATE 1-LINE PORTRAIT HELPER (AGENT ERGONOMICS)
# ---------------------------------------------------------------------------

_PROFILE_SMART_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "divine_serene":  dict(skin="blue",  gender="male",   age="adult", face="oval"),
    "goddess_noble":  dict(skin="fair",  gender="female", age="adult", face="heart"),
    "warrior_heroic": dict(skin="tan",   gender="male",   age="adult", face="chiseled"),
    "asura_fierce":   dict(skin="asura", gender="male",   age="adult", face="square", tusks=True),
    "sage_elder":     dict(skin="tan",   gender="male",   age="elder", face="wise_elder", beard=True),
    "youth_krishna":  dict(skin="blue",  gender="male",   age="child", face="child"),
    "regal_broad":    dict(skin="tan",   gender="male",   age="adult", face="regal"),
}


def face_portrait_frame(
    profile: str = "heroic_deva",
    view: str = "3/4",
    *,
    w: Optional[Any] = None,
    h: Optional[Any] = None,
    width: Optional[Any] = None,
    height: Optional[Any] = None,
    size: Optional[Any] = None,
    bg: str = "#f5ead6",
    padding: float = 0.08,
    zoom: float = 1.0,
    facing: Any = 1,
    skin: Optional[Any] = None,
    gender: Optional[str] = None,
    age: Optional[str] = None,
    face: Optional[str] = None,
    expression: str = "calm",
    nose_style: Optional[str] = None,
    hair_color: Optional[str] = None,
    tilak: Optional[str] = None,
    bindi: Optional[bool] = None,
    third_eye: bool = False,
    earring: Optional[str] = None,
    beard: Optional[bool] = None,
    mustache: Optional[bool] = None,
    tusks: Optional[bool] = None,
    asura: Optional[bool] = None,
    blink: float = 0.0,
    mouth_open: float = 0.0,
    viseme: Optional[str] = None,
    brow_dy: float = 0.0,
    hairline: bool = True,
    include_neck: bool = True,
    include_shading: bool = True,
    include_ear: bool = True,
    include_features: bool = True,
    title: Optional[str] = None,
    uid: str = "sfa_pf",
    strict: bool = False,
) -> str:
    """
    Zero-boilerplate 1-line standalone portrait SVG generator for both `3/4` and `side` views.

    Accepts forgiving profile aliases ('heroic_deva', 'devi', 'rishi', 'asura', ...),
    forgiving view aliases ('3/4', 'tq', 'three_quarter', 'side', 'profile', ...),
    unified canvas kwargs (`w`/`h`, `width`/`height`, `size`), and full NaN/Inf guards.
    Returns a complete, CairoSVG-ready `<svg ...>...</svg>` string in the warm crayon palette.
    """
    prof = normalize_face_profile(profile, strict=strict)
    vw = normalize_view(view, strict=strict)
    cw, ch = _resolve_canvas_size(w=w, h=h, width=width, height=height, size=size, default=(640, 640))
    pad = _safe_num(padding, 0.08, 0.0, 0.35)
    zm = _safe_num(zoom, 1.0, 0.35, 2.5)
    face_dir = _safe_facing(facing)
    bg_hex = _sanitize_bg_hex(bg, "#f5ead6")

    defaults = _PROFILE_SMART_DEFAULTS.get(prof, _PROFILE_SMART_DEFAULTS["divine_serene"])
    eff_skin = defaults["skin"] if skin is None else skin
    eff_gender = defaults["gender"] if gender is None else gender
    eff_age = defaults["age"] if age is None else age
    eff_face = defaults["face"] if face is None else face
    eff_tusks = bool(defaults.get("tusks", False)) if tusks is None else bool(tusks)
    eff_asura = (prof == "asura_fierce" or eff_tusks) if asura is None else bool(asura)
    eff_beard = defaults.get("beard", None) if beard is None else bool(beard)
    eff_hair = HAIR_ESPRESSO if hair_color is None else hair_color

    common_kwargs: Dict[str, Any] = dict(
        face=eff_face,
        gender=eff_gender,
        age=eff_age,
        nose_style=nose_style or "straight",
        skin=eff_skin,
        expression=expression,
        uid=uid,
        facing=face_dir,
        hair_color=eff_hair,
        include_neck=include_neck,
        include_shading=include_shading,
        include_ear=include_ear,
        include_features=include_features,
        face_profile=prof,
        asura=eff_asura,
        tusks=eff_tusks,
        blink=_safe_num(blink, 0.0, 0.0, 1.0),
        viseme=viseme,
        mouth_open=_safe_num(mouth_open, 0.0, 0.0, 1.0),
        beard=eff_beard,
        mustache=mustache,
        brow_dy=_safe_num(brow_dy, 0.0, -24.0, 24.0),
        tilak=tilak,
        bindi=bindi,
        third_eye=bool(third_eye),
        earring=earring,
        hairline=hairline,
    )

    if vw == "side":
        res = build_side_head_svg(**common_kwargs)
    else:
        res = build_tq_head_svg(**common_kwargs)

    # Auto-frame canonical head (centered around (540, 775), approx span 360x410)
    avail_w = cw * (1.0 - 2.0 * pad)
    avail_h = ch * (1.0 - 2.0 * pad)
    base_scale = min(avail_w / 370.0, avail_h / 420.0) * zm
    center_y = 790.0 if eff_beard else 775.0
    tx = cw * 0.50 - 540.0 * base_scale
    ty = ch * 0.52 - center_y * base_scale

    title_svg = ""
    if title:
        safe_title = (
            str(title)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        pill_w = min(cw - 24, max(180, len(str(title)) * 9 + 36))
        title_svg = (
            f'<rect x="12" y="12" width="{pill_w}" height="30" rx="7" fill="{INK_CRAYON}" opacity="0.88"/>'
            f'<text x="24" y="32" font-family="DejaVu Sans, sans-serif" font-size="14" '
            f'font-weight="bold" fill="{HIGHLIGHT_IVORY}">{safe_title}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">'
        f'<defs>{res["defs"]}</defs>'
        f'<rect x="0" y="0" width="{cw}" height="{ch}" fill="{bg_hex}"/>'
        f'<g transform="translate({tx:.2f} {ty:.2f}) scale({base_scale:.4f})">{res["svg"]}</g>'
        f'{title_svg}'
        f'</svg>'
    )
