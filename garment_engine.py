"""
garment_engine.py — Unified Parametric Multi-View Clothing Engine (Single-Source-of-Truth).

Solves the multi-view clothing problem architecturally:
  Instead of hand-coding 4 separate SVG drawings (Front, 3/4, Side R, Side L) for every new
  piece of clothing, creators define a garment ONCE as a declarative `GarmentSpec`.
  `render_garment(...)` projects that single specification onto a parametric 3D-to-2D
  anatomical `BodyEnvelope` matching `crayon_human.Figure` design space:
    - Center X:  540.0
    - Neck:      y ~ 912
    - Shoulders: y ~ 965
    - Waist:     y ~ 1212
    - Hips:      y ~ 1315 (leg IK origin: thigh=290, shin=250)
    - Knees:     y ~ 1600
    - Ankles:    y ~ 1840
    - Ground:    y ~ 1895

Canonical views synthesized automatically from ONE `GarmentSpec`:
  - `view="front"` (symmetric)
  - `view="three_quarter"`, `facing=+1` (3/4 Right) & `facing=-1` (3/4 Left, mirrored)
  - `view="side"`,          `facing=+1` (Side Right) & `facing=-1` (Side Left, mirrored)

Every call returns `(back_svg, front_svg)` matching `profile_cloth.py` conventions:
  - `back_svg`:  trailing hems, far-leg tubes, far sleeves, billowing pallu/shawl behind torso
  - `front_svg`: near-side torso/skirt wraps, knee-push silhouettes, pleats, collars, zari hems,
                 near sleeves/pauldrons, and front pallu/uttariya drapes.

Public API:
  - `GarmentSpec`
  - `GARMENTS`
  - `register_garment(spec, overwrite=True)`
  - `get_garment(name)`
  - `list_garments(slot=None, family=None)`
  - `render_garment(spec_or_name, view="front", facing=1, gender="male", build=1.0,
                    legs=None, cloth_sway=0.0, pallu_sway=0.0, ...)`
  - `render_outfit(specs_or_names, ...)`
  - `composite_on_figure(fig, specs_or_names, ..., clear_base_lower=True)`
  - `dress_figure(fig, *garment_names, clear_base_lower=True, ...)`
  - `resolve_garment_name(name)`
"""

from __future__ import annotations

import difflib
import math
import re
from dataclasses import dataclass, replace
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

try:
    import clothes_variety_v98 as _cv98
except Exception:
    _cv98 = None

# v98.0.0: De-blockified, de-cluttered S-curve garment dispatch map
_V98_CLEAN_UPGRADE_MAP: Dict[str, str] = {
    # All 12 new uncluttered varieties
    "banarasi_royal_sari_clean": "banarasi_royal_sari_clean",
    "nauvari_warrior_sari_clean": "nauvari_warrior_sari_clean",
    "kanchipuram_devi_sari_clean": "kanchipuram_devi_sari_clean",
    "pitambara_dhoti_clean": "pitambara_dhoti_clean",
    "vyaghracharma_shiva_clean": "vyaghracharma_shiva_clean",
    "kshatriya_war_angarkha_clean": "kshatriya_war_angarkha_clean",
    "asura_obsidian_war_drape_clean": "asura_obsidian_war_drape_clean",
    "rishi_valkala_drape_clean": "rishi_valkala_drape_clean",
    "royal_lehenga_choli_clean": "royal_lehenga_choli_clean",
    "court_sherwani_choga_clean": "court_sherwani_choga_clean",
    "forest_vanavasa_drape_clean": "forest_vanavasa_drape_clean",
    "celestial_apsara_silk_clean": "celestial_apsara_silk_clean",
    # Upgraded legacy presets -> clean S-curve silhouettes (100% backward compatible)
    "banarasi_brocade_sari": "banarasi_royal_sari_clean",
    "nauvari_veeragachche": "nauvari_warrior_sari_clean",
    "kanchipuram_temple_sari": "kanchipuram_devi_sari_clean",
    "royal_sari": "banarasi_royal_sari_clean",
    "sari": "banarasi_royal_sari_clean",
    "royal_pitambara_dhoti": "pitambara_dhoti_clean",
    "panchakacham_dhoti": "pitambara_dhoti_clean",
    "dhoti": "pitambara_dhoti_clean",
    "tiger": "vyaghracharma_shiva_clean",
    "kshatriya_angarkha": "kshatriya_war_angarkha_clean",
    "surya_divya_kavacha": "kshatriya_war_angarkha_clean",
    "asura_spiked_kavacha": "asura_obsidian_war_drape_clean",
    "asura_armour": "asura_obsidian_war_drape_clean",
    "rishi_valkala_bark": "rishi_valkala_drape_clean",
    "tapasvi_gerua_robe": "forest_vanavasa_drape_clean",
    "lehenga": "royal_lehenga_choli_clean",
    "royal_choga_overcoat": "court_sherwani_choga_clean",
    "apsara_ghagra_choli": "celestial_apsara_silk_clean",
}


def _v98_palette_for_spec(spec: "GarmentSpec", col: Optional[str] = None, tr: Optional[str] = None) -> Dict[str, str]:
    """Build palette overrides so upgraded legacy presets keep their canonical hues."""
    pal: Dict[str, str] = {}
    if spec.name in ("panchakacham_dhoti", "dhoti"):
        pal["primary"] = col or spec.color
        if spec.contrast_color:
            pal["secondary"] = spec.contrast_color
        if tr or spec.trim:
            pal["trim"] = tr or spec.trim
    elif spec.name == "surya_divya_kavacha":
        pal["secondary"] = col or spec.color
        pal["primary"] = "#b83624"
        pal["trim"] = tr or spec.trim
    else:
        if col and col != spec.color:
            pal["primary"] = col
        if tr and tr != spec.trim:
            pal["trim"] = tr
    return pal

# ---------------------------------------------------------------------------
# Warm Crayon / Folk-Art Palette & Constants (matches crayon_human & profile_cloth)
# ---------------------------------------------------------------------------
STROKE_INK = "#2a1f45"
OUT = "#1f1840"
SHADOW_INK = "#221638"
WARM_SHADOW = "#2c1d12"
GOLD = "#e0b44a"
GOLD_D = "#9c6b1c"
GOLD_L = "#fff4ca"
RED = "#e8372f"
CREAM = "#fff7e2"

VALID_SLOTS = ("upper", "lower", "over")
VALID_FAMILIES = (
    "wrap_drape",
    "tunic_top",
    "fitted_top",
    "trouser_leg",
    "flared_skirt",
    "shawl_stole",
    "armor_plate",
    "coat_over",
    "ascetic_drape",
)
VALID_LENGTHS = ("waist", "hip", "knee", "ankle")
VALID_COLLARS = ("round", "mandarin", "vneck", "scoop", "collar_tie")
VALID_SLEEVES = ("none", "short", "half", "full")
VALID_BORDERS = ("none", "plain", "zari_buti", "temple_border", "korvai_temple")
VALID_PATTERNS = (
    None,
    "stripes",
    "checks",
    "floral",
    "tiger",
    "brocade",
    "scales",
    "bark",
    "lamellar",
    "banarasi_buta",
    "korvai_checks",
    "quilted",
)
VALID_ARMOR_STYLES = (
    None,
    "classic",
    "asura",
    "deva",
    "surya_divya",
    "varman_lamellar",
    "charma_cuirass",
    "asura_spiked",
    "devi_shakti",
    "sainik_scale",
)
VALID_KACHCHA_TUCKS = ("standard", "veeragachche", "panchakacham")

_UID_SEQ = 0


def _next_uid(prefix: str = "ge") -> str:
    global _UID_SEQ
    _UID_SEQ += 1
    return f"{prefix}_{_UID_SEQ}"


# ---------------------------------------------------------------------------
# Color & Geometry Primitives
# ---------------------------------------------------------------------------
def _mix(hexc: str, f: float) -> str:
    """Darken (f < 1) or lighten (f > 1) a #rrggbb hex color."""
    c = (hexc or "#f2f0e6").lstrip("#")
    if len(c) != 6:
        return hexc or "#f2f0e6"
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f <= 1.0:
        r, g, b = (max(0, int(v * f)) for v in (r, g, b))
    else:
        k = min(1.0, f - 1.0)
        r, g, b = (min(255, int(v + (255 - v) * k)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def _safe_float(v: object, default: float = 0.0) -> float:
    try:
        f = float(v)
        return f if math.isfinite(f) else default
    except (TypeError, ValueError):
        return default


def _clamp(v: float, lo: float, hi: float) -> float:
    fv = _safe_float(v, lo)
    return lo if fv < lo else (hi if fv > hi else fv)


def _lerp(a: float, b: float, t: float) -> float:
    fa, fb, ft = _safe_float(a, 0.0), _safe_float(b, 0.0), _safe_float(t, 0.0)
    return fa + (fb - fa) * ft


def _qpt(p0: Tuple[float, float], pc: Tuple[float, float], p1: Tuple[float, float], t: float) -> Tuple[float, float]:
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * pc[0] + t * t * p1[0],
        u * u * p0[1] + 2.0 * u * t * pc[1] + t * t * p1[1],
    )


def _smooth_open(pts: Sequence[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    if len(pts) == 2:
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f}"
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        mx = (pts[i][0] + pts[i + 1][0]) * 0.5
        my = (pts[i][1] + pts[i + 1][1]) * 0.5
        d += f" Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}"
    d += f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    return d


def _close_edges(edge_a: Sequence[Tuple[float, float]], edge_b: Sequence[Tuple[float, float]]) -> str:
    br = list(edge_b)[::-1]
    d = _smooth_open(edge_a) + f" L{br[0][0]:.1f} {br[0][1]:.1f}"
    for i in range(1, len(br) - 1):
        mx = (br[i][0] + br[i + 1][0]) * 0.5
        my = (br[i][1] + br[i + 1][1]) * 0.5
        d += f" Q{br[i][0]:.1f} {br[i][1]:.1f} {mx:.1f} {my:.1f}"
    d += f" L{br[-1][0]:.1f} {br[-1][1]:.1f} Z"
    return d


def _ribbon_poly(
    pts: Sequence[Tuple[float, float]],
    widths: Sequence[float],
    asym_left: Optional[Sequence[float]] = None,
    asym_right: Optional[Sequence[float]] = None,
) -> Tuple[str, List[Tuple[float, float]], List[Tuple[float, float]]]:
    L: List[Tuple[float, float]] = []
    R: List[Tuple[float, float]] = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(i - 1, 0)]
        x1, y1 = pts[min(i + 1, n - 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        hw_l = widths[i] * 0.5 + (asym_left[i] if asym_left else 0.0)
        hw_r = widths[i] * 0.5 + (asym_right[i] if asym_right else 0.0)
        L.append((x + nx * hw_l, y + ny * hw_l))
        R.append((x - nx * hw_r, y - ny * hw_r))
    return _close_edges(L, R), L, R


def _mirror_wrap(back_svg: str, front_svg: str, facing: int, cx: float = 540.0) -> Tuple[str, str]:
    """Canonical asymmetric views (3/4, side) are built facing right (+1) and mirrored for facing left (-1)."""
    if facing >= 0:
        return back_svg, front_svg
    tf = f"translate({2.0 * cx:.1f} 0) scale(-1 1)"
    b = f'<g transform="{tf}">{back_svg}</g>' if back_svg else ""
    f = f'<g transform="{tf}">{front_svg}</g>' if front_svg else ""
    return b, f


def _safe_facing(facing: object, default: int = 1) -> int:
    f = _safe_float(facing, float(default))
    return 1 if f >= 0.0 else -1


_VIEW_ALIASES: Dict[str, str] = {
    "front": "front",
    "f": "front",
    "frontal": "front",
    "front_view": "front",
    "forward": "front",
    "straight": "front",
    "high_angle_40": "front",
    "40": "front",
    "40deg": "front",
    "high_angle": "front",
    "birdseye_60": "front",
    "birdseye": "front",
    "60": "front",
    "60deg": "front",
    "overhead": "front",
    "top_down": "front",
    "three_quarter": "three_quarter",
    "three_quarters": "three_quarter",
    "threequarter": "three_quarter",
    "three_quarter_left": "three_quarter",
    "three_quarter_right": "three_quarter",
    "three_quarter_view": "three_quarter",
    "3_4": "three_quarter",
    "3_4_view": "three_quarter",
    "3_4_left": "three_quarter",
    "3_4_right": "three_quarter",
    "34": "three_quarter",
    "3/4": "three_quarter",
    "3/4_left": "three_quarter",
    "3/4_right": "three_quarter",
    "3q": "three_quarter",
    "tq": "three_quarter",
    "quarter": "three_quarter",
    "side": "side",
    "s": "side",
    "profile": "side",
    "side_profile": "side",
    "side_view": "side",
    "side_left": "side",
    "side_right": "side",
    "left_profile": "side",
    "right_profile": "side",
    "profile_left": "side",
    "profile_right": "side",
}


def _normalize_view(view: Optional[str]) -> str:
    if view is None or str(view).strip() == "":
        return "front"
    v = re.sub(r"[\s\-]+", "_", str(view).strip().lower()).strip("_")
    v = re.sub(r"_+", "_", v)
    if v in _VIEW_ALIASES:
        return _VIEW_ALIASES[v]
    v_slash = v.replace("/", "_")
    if v_slash in _VIEW_ALIASES:
        return _VIEW_ALIASES[v_slash]
    close = difflib.get_close_matches(v, sorted(_VIEW_ALIASES.keys()), n=3, cutoff=0.5)
    hint = f" Did you mean: {', '.join(repr(c) for c in close)}?" if close else ""
    raise ValueError(
        f"Unsupported view {view!r}; expected 'front', 'three_quarter' (or '3/4'), or 'side'.{hint}"
    )


# ---------------------------------------------------------------------------
# Declarative GarmentSpec Dataclass
# ---------------------------------------------------------------------------
@dataclass
class GarmentSpec:
    """Single-Source-of-Truth declarative clothing specification.

    Define any garment ONCE; `render_garment()` synthesizes Front, 3/4 Right,
    3/4 Left, Side Right, and Side Left automatically.
    """

    name: str
    slot: str = "upper"                    # "upper" | "lower" | "over"
    family: str = "tunic_top"              # "wrap_drape" | "tunic_top" | "fitted_top" | "trouser_leg" | "flared_skirt" | "shawl_stole" | "armor_plate"
    length: str = "hip"                    # "waist" | "hip" | "knee" | "ankle"
    collar: str = "round"                  # "round" | "mandarin" | "vneck" | "scoop" | "collar_tie"
    sleeve: str = "none"                   # "none" | "short" | "half" | "full"
    flare: float = 0.0                     # 0.0 (fitted/straight) .. 1.0 (full royal flare)
    side_slit: float = 0.0                 # 0.0 (closed) .. 1.0 (high side slit)
    pleats: int = 0                        # number of kachcha/nivi/skirt pleats
    pallu: bool = False                    # shoulder-draped pallu / uttariya ribbon
    border_style: str = "none"             # "none" | "plain" | "zari_buti" | "temple_border"
    color: str = "#f2f0e6"
    trim: str = GOLD
    pattern: Optional[str] = None          # None | "stripes" | "checks" | "floral" | "tiger" | "brocade" | "scales"
    overlap: str = "none"                  # "none" | "angarkha" | "kachcha"
    tie_color: str = "#9e1c24"
    description: str = ""
    armor_style: Optional[str] = None      # None | "classic" | "asura" | "deva" | "surya_divya" | "varman_lamellar" | "charma_cuirass" | "asura_spiked" | "devi_shakti" | "sainik_scale"
    contrast_color: Optional[str] = None   # Contrast korvai border / lining / sash color
    channavira: bool = False               # Crossed warrior/deity chest-harness straps + boss
    krishnajina: bool = False              # Sacred spotted deer-skin ascetic shoulder sash
    kachcha_tuck: str = "standard"         # "standard" | "veeragachche" | "panchakacham"

    def __post_init__(self) -> None:
        if self.slot not in VALID_SLOTS:
            raise ValueError(f"Invalid slot {self.slot!r}; expected one of {VALID_SLOTS}")
        if self.family not in VALID_FAMILIES:
            raise ValueError(f"Invalid family {self.family!r}; expected one of {VALID_FAMILIES}")
        if self.length not in VALID_LENGTHS:
            raise ValueError(f"Invalid length {self.length!r}; expected one of {VALID_LENGTHS}")
        if self.collar not in VALID_COLLARS:
            raise ValueError(f"Invalid collar {self.collar!r}; expected one of {VALID_COLLARS}")
        if self.sleeve not in VALID_SLEEVES:
            raise ValueError(f"Invalid sleeve {self.sleeve!r}; expected one of {VALID_SLEEVES}")
        if self.border_style not in VALID_BORDERS:
            raise ValueError(f"Invalid border_style {self.border_style!r}; expected one of {VALID_BORDERS}")
        if self.pattern not in VALID_PATTERNS:
            raise ValueError(f"Invalid pattern {self.pattern!r}; expected one of {VALID_PATTERNS}")
        if self.armor_style not in VALID_ARMOR_STYLES:
            raise ValueError(f"Invalid armor_style {self.armor_style!r}; expected one of {VALID_ARMOR_STYLES}")
        if self.kachcha_tuck not in VALID_KACHCHA_TUCKS:
            raise ValueError(f"Invalid kachcha_tuck {self.kachcha_tuck!r}; expected one of {VALID_KACHCHA_TUCKS}")
        self.flare = _clamp(_safe_float(self.flare, 0.0), 0.0, 1.2)
        self.side_slit = _clamp(_safe_float(self.side_slit, 0.0), 0.0, 1.0)
        self.pleats = max(0, min(14, int(_safe_float(self.pleats, 0.0))))


# ---------------------------------------------------------------------------
# Procedural Crayon Patterns & Zari/Temple Borders
# ---------------------------------------------------------------------------
def _make_pattern(pattern: Optional[str], base_color: str, trim: str, uid: str) -> Tuple[str, str]:
    """Build an SVG <pattern> def for tactile fabrics and return `(defs_svg, fill_attr)`."""
    if not pattern:
        return "", base_color
    pid = f"{uid}_pat"
    dk = _mix(base_color, 0.72)
    lt = _mix(base_color, 1.28)
    tr_d = _mix(trim, 0.75)

    if pattern == "stripes":
        defs = (
            f'<defs><pattern id="{pid}" width="26" height="26" patternUnits="userSpaceOnUse">'
            f'<rect width="26" height="26" fill="{base_color}"/>'
            f'<path d="M8 0 V26" stroke="{dk}" stroke-width="5.5" opacity=".48"/>'
            f'<path d="M18 0 V26" stroke="{trim}" stroke-width="2.2" opacity=".45"/>'
            f'</pattern></defs>'
        )
    elif pattern == "checks":
        defs = (
            f'<defs><pattern id="{pid}" width="32" height="32" patternUnits="userSpaceOnUse">'
            f'<rect width="32" height="32" fill="{base_color}"/>'
            f'<path d="M0 16 H32 M16 0 V32" stroke="{dk}" stroke-width="4.5" opacity=".36"/>'
            f'<path d="M0 4 H32 M4 0 V32" stroke="{trim}" stroke-width="1.8" opacity=".35"/>'
            f'</pattern></defs>'
        )
    elif pattern == "floral":
        defs = (
            f'<defs><pattern id="{pid}" width="44" height="44" patternUnits="userSpaceOnUse">'
            f'<rect width="44" height="44" fill="{base_color}"/>'
            f'<g transform="translate(22 22)" opacity=".72">'
            f'<circle cx="0" cy="-7" r="4" fill="{trim}"/>'
            f'<circle cx="7" cy="0" r="4" fill="{trim}"/>'
            f'<circle cx="0" cy="7" r="4" fill="{trim}"/>'
            f'<circle cx="-7" cy="0" r="4" fill="{trim}"/>'
            f'<circle cx="0" cy="0" r="3.2" fill="{CREAM}"/>'
            f'</g>'
            f'<circle cx="4" cy="4" r="2.2" fill="{lt}" opacity=".55"/>'
            f'</pattern></defs>'
        )
    elif pattern == "tiger":
        defs = (
            f'<defs><pattern id="{pid}" width="110" height="82" patternUnits="userSpaceOnUse">'
            f'<rect width="110" height="82" fill="{base_color}"/>'
            f'<path d="M-6 18 Q26 30 56 16 Q82 6 116 20 L116 30 Q82 18 54 28 Q24 40 -6 28 Z" fill="{STROKE_INK}" opacity=".86"/>'
            f'<path d="M12 56 Q44 44 74 58 Q92 66 112 56 L112 65 Q90 74 70 65 Q42 54 12 64 Z" fill="{STROKE_INK}" opacity=".80"/>'
            f'<path d="M36 38 Q54 44 72 36" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".42" stroke-linecap="round"/>'
            f'</pattern></defs>'
        )
    elif pattern == "brocade":
        defs = (
            f'<defs><pattern id="{pid}" width="46" height="46" patternUnits="userSpaceOnUse">'
            f'<rect width="46" height="46" fill="{base_color}"/>'
            f'<path d="M23 4 L40 23 L23 42 L6 23 Z" fill="none" stroke="{trim}" stroke-width="2.1" opacity=".48"/>'
            f'<path d="M23 13 L30 23 L23 33 L16 23 Z" fill="{trim}" opacity=".52"/>'
            f'<circle cx="23" cy="23" r="3.0" fill="{GOLD_L}" opacity=".80"/>'
            f'<circle cx="0" cy="0" r="3.2" fill="{trim}" opacity=".45"/>'
            f'<circle cx="46" cy="46" r="3.2" fill="{trim}" opacity=".45"/>'
            f'</pattern></defs>'
        )
    elif pattern == "scales":
        defs = (
            f'<defs><pattern id="{pid}" width="44" height="32" patternUnits="userSpaceOnUse">'
            f'<rect width="44" height="32" fill="{base_color}"/>'
            f'<path d="M0 16 Q11 29 22 16 Q33 29 44 16" fill="none" stroke="{STROKE_INK}" stroke-width="2.8" opacity=".48"/>'
            f'<path d="M-11 0 Q0 13 11 0 M11 0 Q22 13 33 0 M33 0 Q44 13 55 0" fill="none" stroke="{STROKE_INK}" stroke-width="2.6" opacity=".44"/>'
            f'<path d="M4 13 Q11 20 18 13 M26 13 Q33 20 40 13" fill="none" stroke="{GOLD_L}" stroke-width="2.6" opacity=".68"/>'
            f'<path d="M0 32 Q11 27 22 32" fill="none" stroke="{tr_d}" stroke-width="2.0" opacity=".38"/>'
            f'</pattern></defs>'
        )
    elif pattern == "bark":
        defs = (
            f'<defs><pattern id="{pid}" width="54" height="72" patternUnits="userSpaceOnUse">'
            f'<rect width="54" height="72" fill="{base_color}"/>'
            f'<path d="M9 0 Q14 22 8 44 Q13 58 9 72" fill="none" stroke="{dk}" stroke-width="4.2" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M26 0 Q21 18 28 38 Q22 56 26 72" fill="none" stroke="{WARM_SHADOW}" stroke-width="3.0" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M42 0 Q46 24 40 48 Q45 62 42 72" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".54" stroke-linecap="round"/>'
            f'<path d="M16 14 Q20 34 15 54 M34 8 Q38 28 33 50" fill="none" stroke="{lt}" stroke-width="2.2" opacity=".40" stroke-linecap="round"/>'
            f'<ellipse cx="26" cy="36" rx="4.2" ry="7.5" fill="none" stroke="{WARM_SHADOW}" stroke-width="1.8" opacity=".42"/>'
            f'</pattern></defs>'
        )
    elif pattern == "lamellar":
        lace = "#7d2424"
        defs = (
            f'<defs><pattern id="{pid}" width="38" height="28" patternUnits="userSpaceOnUse">'
            f'<rect width="38" height="28" fill="{base_color}"/>'
            f'<rect x="1" y="1" width="17" height="12" rx="2.5" fill="{_mix(base_color, 1.06)}" stroke="{STROKE_INK}" stroke-width="2.0" opacity=".78"/>'
            f'<rect x="20" y="1" width="17" height="12" rx="2.5" fill="{_mix(base_color, 0.94)}" stroke="{STROKE_INK}" stroke-width="2.0" opacity=".78"/>'
            f'<rect x="-8" y="15" width="17" height="12" rx="2.5" fill="{_mix(base_color, 0.96)}" stroke="{STROKE_INK}" stroke-width="2.0" opacity=".78"/>'
            f'<rect x="11" y="15" width="17" height="12" rx="2.5" fill="{_mix(base_color, 1.08)}" stroke="{STROKE_INK}" stroke-width="2.0" opacity=".78"/>'
            f'<rect x="30" y="15" width="17" height="12" rx="2.5" fill="{_mix(base_color, 0.96)}" stroke="{STROKE_INK}" stroke-width="2.0" opacity=".78"/>'
            f'<path d="M4 3 H15 M23 3 H34 M14 17 H25" stroke="{GOLD_L}" stroke-width="1.9" opacity=".68" stroke-linecap="round"/>'
            f'<circle cx="9.5" cy="9" r="1.8" fill="{lace}"/><circle cx="28.5" cy="9" r="1.8" fill="{lace}"/>'
            f'<circle cx="19.5" cy="23" r="1.8" fill="{lace}"/>'
            f'</pattern></defs>'
        )
    elif pattern == "banarasi_buta":
        defs = (
            f'<defs><pattern id="{pid}" width="52" height="52" patternUnits="userSpaceOnUse">'
            f'<rect width="52" height="52" fill="{base_color}"/>'
            f'<path d="M0 26 L26 0 L52 26 L26 52 Z" fill="none" stroke="{trim}" stroke-width="1.8" opacity=".44"/>'
            f'<path d="M26 12 Q34 18 32 28 Q26 36 20 28 Q18 18 26 12 Z" fill="{trim}" opacity=".68"/>'
            f'<path d="M26 15 Q30 20 29 26 Q26 31 23 26 Q22 20 26 15 Z" fill="{GOLD_L}" opacity=".76"/>'
            f'<circle cx="26" cy="24" r="2.6" fill="{dk}" opacity=".72"/>'
            f'<circle cx="0" cy="0" r="3.6" fill="{trim}" opacity=".55"/>'
            f'<circle cx="52" cy="0" r="3.6" fill="{trim}" opacity=".55"/>'
            f'<circle cx="0" cy="52" r="3.6" fill="{trim}" opacity=".55"/>'
            f'<circle cx="52" cy="52" r="3.6" fill="{trim}" opacity=".55"/>'
            f'</pattern></defs>'
        )
    elif pattern == "korvai_checks":
        defs = (
            f'<defs><pattern id="{pid}" width="36" height="36" patternUnits="userSpaceOnUse">'
            f'<rect width="36" height="36" fill="{base_color}"/>'
            f'<path d="M0 18 H36 M18 0 V36" stroke="{dk}" stroke-width="2.4" opacity=".32"/>'
            f'<path d="M0 35 H36 M35 0 V36" stroke="{trim}" stroke-width="1.6" opacity=".46"/>'
            f'<path d="M18 13 L23 18 L18 23 L13 18 Z" fill="{trim}" opacity=".56"/>'
            f'<circle cx="18" cy="18" r="1.8" fill="{GOLD_L}" opacity=".84"/>'
            f'</pattern></defs>'
        )
    elif pattern == "quilted":
        defs = (
            f'<defs><pattern id="{pid}" width="36" height="36" patternUnits="userSpaceOnUse">'
            f'<rect width="36" height="36" fill="{base_color}"/>'
            f'<path d="M0 18 L18 0 L36 18 L18 36 Z" fill="none" stroke="{WARM_SHADOW}" stroke-width="2.4" opacity=".48"/>'
            f'<path d="M2 18 L18 2 L34 18 L18 34 Z" fill="none" stroke="{lt}" stroke-width="1.5" opacity=".34"/>'
            f'<circle cx="18" cy="0" r="2.4" fill="{trim}" stroke="{STROKE_INK}" stroke-width="1.1"/>'
            f'<circle cx="18" cy="36" r="2.4" fill="{trim}" stroke="{STROKE_INK}" stroke-width="1.1"/>'
            f'<circle cx="0" cy="18" r="2.4" fill="{trim}" stroke="{STROKE_INK}" stroke-width="1.1"/>'
            f'<circle cx="36" cy="18" r="2.4" fill="{trim}" stroke="{STROKE_INK}" stroke-width="1.1"/>'
            f'</pattern></defs>'
        )
    else:
        return "", base_color
    return defs, f"url(#{pid})"


def _render_border(
    pts: Sequence[Tuple[float, float]],
    style: str,
    trim: str = GOLD,
    w: float = 12.0,
    out_w: float = 22.0,
    temple_dir: float = -1.0,
    contrast: Optional[str] = None,
) -> str:
    """Render hem/edge border along polyline `pts` in one of 5 styles:
    'none' | 'plain' | 'zari_buti' | 'temple_border' | 'korvai_temple'."""
    if style == "none" or len(pts) < 2:
        return ""
    path_d = _smooth_open(pts)
    tr_d = _mix(trim, 0.66)
    tr_l = _mix(trim, 1.48)

    if style == "plain":
        return (
            f'<path d="{path_d}" fill="none" stroke="{STROKE_INK}" stroke-width="{out_w * 0.78:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity=".88"/>'
            f'<path d="{path_d}" fill="none" stroke="{trim}" stroke-width="{w * 0.80:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{path_d}" fill="none" stroke="{CREAM}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-dasharray="10 9" opacity=".55"/>'
        )

    # Rich woven zari band shared by zari_buti, temple_border, & korvai_temple
    base = (
        f'<path d="{path_d}" fill="none" stroke="{STROKE_INK}" stroke-width="{out_w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity=".92"/>'
        f'<path d="{path_d}" fill="none" stroke="{trim}" stroke-width="{w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{path_d}" fill="none" stroke="{GOLD_L}" stroke-width="{max(2.4, w * 0.28):.1f}" '
        f'stroke-linecap="round" opacity=".74"/>'
        f'<path d="{path_d}" fill="none" stroke="{tr_l}" stroke-width="{max(2.8, w * 0.36):.1f}" '
        f'stroke-linecap="round" stroke-dasharray="4 11" opacity=".94"/>'
        f'<path d="{path_d}" fill="none" stroke="{tr_d}" stroke-width="{max(2.0, w * 0.20):.1f}" '
        f'stroke-linecap="round" stroke-dasharray="2 13" stroke-dashoffset="6" opacity=".82"/>'
    )
    if style == "zari_buti":
        return base

    # Resample pts densely for clean uniform temple spires
    segs: List[Tuple[float, float]] = []
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(1, int(dist / 18.0))
        for s in range(steps):
            t = s / steps
            segs.append((_lerp(p0[0], p1[0], t), _lerp(p0[1], p1[1], t)))
    segs.append(pts[-1])

    korvai_band = ""
    spire_col = trim
    spire_h = max(15.0, w * 1.48)
    if style == "korvai_temple":
        k_col = contrast or "#7d162e"
        spire_col = k_col
        spire_h = max(18.0, w * 1.78)
        # Contrast Kanchipuram korvai silk border band offset inward along the hem
        k_pts = []
        for idx_s, (sx, sy) in enumerate(segs):
            p_prev = segs[max(0, idx_s - 1)]
            p_next = segs[min(len(segs) - 1, idx_s + 1)]
            dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            if ny * temple_dir < 0:
                nx, ny = -nx, -ny
            k_pts.append((sx + nx * (w * 0.92), sy + ny * (w * 0.92)))
        kd = _smooth_open(k_pts)
        korvai_band = (
            f'<path d="{kd}" fill="none" stroke="{STROKE_INK}" stroke-width="{w * 1.95:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity=".90"/>'
            f'<path d="{kd}" fill="none" stroke="{k_col}" stroke-width="{w * 1.45:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{kd}" fill="none" stroke="{trim}" stroke-width="{max(2.6, w * 0.28):.1f}" '
            f'stroke-linecap="round" stroke-dasharray="5 9" opacity=".92"/>'
        )

    spires = ""
    for i in range(0, len(segs) - 1):
        x0, y0 = segs[i]
        x1, y1 = segs[i + 1]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 6.0:
            continue
        nx, ny = -dy / ln, dx / ln
        if ny * temple_dir < 0:
            nx, ny = -nx, -ny
        base_off = (w * 1.55) if style == "korvai_temple" else 0.0
        bx0, by0 = x0 + nx * base_off, y0 + ny * base_off
        bx1, by1 = x1 + nx * base_off, y1 + ny * base_off
        mx, my = (bx0 + bx1) * 0.5 + nx * spire_h, (by0 + by1) * 0.5 + ny * spire_h
        spires += (
            f'<path d="M{bx0:.1f} {by0:.1f} L{mx:.1f} {my:.1f} L{bx1:.1f} {by1:.1f} Z" '
            f'fill="{spire_col}" stroke="{STROKE_INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        if i % 2 == 0:
            jx, jy = (bx0 + bx1) * 0.5 + nx * (spire_h * 0.38), (by0 + by1) * 0.5 + ny * (spire_h * 0.38)
            spires += f'<circle cx="{jx:.1f}" cy="{jy:.1f}" r="2.8" fill="{GOLD_L}" opacity=".92"/>'

    return spires + korvai_band + base


def _volume_shade(
    clip_id: str,
    x_left: float,
    x_right: float,
    y_top: float,
    y_bot: float,
    base_color: str,
    view: str,
    opacity_scale: float = 1.0,
) -> str:
    """Warm crayon directional lighting: sunlit leading edge + warm/cool core-shadow terminator."""
    dk = _mix(base_color, 0.70)
    lt = _mix(base_color, 1.32)
    w = max(20.0, x_right - x_left)
    h = max(20.0, y_bot - y_top)
    if view == "side":
        # In canonical side (+1 facing right): light hits front chest (+x), core shadow along back spine (-x)
        sh_x, sh_w = x_left - 12.0, w * 0.36
        hl_x, hl_w = x_right - w * 0.28, w * 0.32
        core_x, core_w = x_left + w * 0.16, w * 0.15
        extra_core = (
            f'<rect x="{core_x:.1f}" y="{y_top - 10:.1f}" width="{core_w:.1f}" height="{h + 30:.1f}" '
            f'fill="{WARM_SHADOW}" opacity="{0.14 * opacity_scale:.2f}"/>'
            f'<rect x="{sh_x:.1f}" y="{y_top - 10:.1f}" width="{sh_w * 0.55:.1f}" height="{h + 30:.1f}" '
            f'fill="{SHADOW_INK}" opacity="{0.12 * opacity_scale:.2f}"/>'
        )
    elif view == "three_quarter":
        # Light hits near/front side (+x slightly), warm/cool core shadow on trailing edge
        sh_x, sh_w = x_left - 12.0, w * 0.32
        hl_x, hl_w = x_right - w * 0.32, w * 0.34
        core_x, core_w = x_left + w * 0.14, w * 0.14
        extra_core = (
            f'<rect x="{core_x:.1f}" y="{y_top - 10:.1f}" width="{core_w:.1f}" height="{h + 30:.1f}" '
            f'fill="{WARM_SHADOW}" opacity="{0.12 * opacity_scale:.2f}"/>'
            f'<rect x="{sh_x:.1f}" y="{y_top - 10:.1f}" width="{sh_w * 0.50:.1f}" height="{h + 30:.1f}" '
            f'fill="{SHADOW_INK}" opacity="{0.10 * opacity_scale:.2f}"/>'
        )
    else:
        # Front view: warm sunlit left edge, cool right ambient occlusion (matches crayon_human)
        hl_x, hl_w = x_left - 12.0, w * 0.30
        sh_x, sh_w = x_right - w * 0.32, w * 0.34
        extra_core = ""

    rim_x = (x_left + 4.0) if view != "front" else (x_right - w * 0.12)
    rim_w = max(8.0, w * 0.08)
    return (
        f'<g clip-path="url(#{clip_id})" stroke="none">'
        f'<rect x="{sh_x:.1f}" y="{y_top - 10:.1f}" width="{sh_w:.1f}" height="{h + 30:.1f}" '
        f'fill="{dk}" opacity="{0.44 * opacity_scale:.2f}"/>'
        f'{extra_core}'
        f'<rect x="{hl_x:.1f}" y="{y_top - 10:.1f}" width="{hl_w:.1f}" height="{h + 30:.1f}" '
        f'fill="{lt}" opacity="{0.28 * opacity_scale:.2f}"/>'
        f'<rect x="{rim_x:.1f}" y="{y_top - 6:.1f}" width="{rim_w:.1f}" height="{h + 18:.1f}" '
        f'fill="{CREAM}" opacity="{0.12 * opacity_scale:.2f}"/>'
        f'<ellipse cx="{(x_left + x_right) * 0.5:.1f}" cy="{y_top + 6:.1f}" '
        f'rx="{w * 0.55:.1f}" ry="{min(22.0, h * 0.08):.1f}" fill="{SHADOW_INK}" opacity="{0.15 * opacity_scale:.2f}"/>'
        f'</g>'
    )


def _render_tension_folds(
    env: "BodyEnvelope",
    kind: str,
    clip_id: str,
    base_color: str,
    y_bot: float,
    spec: GarmentSpec,
) -> str:
    """Synthesize realistic fabric tension creases, waist gather lines, and warm crayon
    #221638/#2c1d12 directional core-shadow folds for Side & 3/4 anatomical S-curve views.
    Returns empty string for `view == 'front'` to keep front renders clean and unchanged."""
    if env.view == "front":
        lt = _mix(base_color, 1.32)
        f_parts: List[str] = []
        if kind in ("tunic_top", "fitted_top"):
            # Subtle waist gather & under-chest sculptural folds in Front view
            if y_bot > env.y_waist + 22.0:
                for sgn in (-1.0, 1.0):
                    wx = env.cx + sgn * (env.waist_r - env.cx) * 0.68
                    f_parts.append(
                        f'<path d="M{wx:.1f} {env.y_waist - 6:.1f} Q{wx + sgn * 10:.1f} {env.y_waist + 28:.1f} {wx + sgn * 16:.1f} {min(y_bot - 12.0, env.y_hip + 38.0):.1f}" '
                        f'fill="none" stroke="{WARM_SHADOW}" stroke-width="3.0" opacity=".20" stroke-linecap="round"/>'
                    )
            f_parts.append(
                f'<path d="M{env.sh_l + 24:.1f} {env.y_sh + 36:.1f} Q{env.cx - 28:.1f} {env.y_chest + 22:.1f} {env.waist_l + 18:.1f} {env.y_waist - 14:.1f}" '
                f'fill="none" stroke="{lt}" stroke-width="2.6" opacity=".22" stroke-linecap="round"/>'
            )
        elif kind in ("wrap_drape", "flared_skirt"):
            y_t = env.y_waist + 10.0
            for sgn in (-1.0, 1.0):
                wx = env.cx + sgn * (env.waist_r - env.cx) * 0.72
                f_parts.append(
                    f'<path d="M{wx:.1f} {y_t + 8:.1f} Q{wx + sgn * 16:.1f} {env.y_hip + 24:.1f} {wx + sgn * 24:.1f} {min(y_bot - 22.0, env.y_hip + 130.0):.1f}" '
                    f'fill="none" stroke="{WARM_SHADOW}" stroke-width="3.2" opacity=".22" stroke-linecap="round"/>'
                )
        elif kind == "armor_plate":
            # Burnished warm metallic diagonal specular highlight across cuirass
            f_parts.append(
                f'<path d="M{env.sh_l + 24:.1f} {env.y_sh + 10:.1f} L{env.sh_l + 68:.1f} {env.y_sh + 6:.1f} '
                f'L{env.waist_l + 44:.1f} {y_bot - 8:.1f} L{env.waist_l + 12:.1f} {y_bot - 8:.1f} Z" '
                f'fill="{GOLD_L}" opacity=".22" stroke="none"/>'
            )
        return f'<g clip-path="url(#{clip_id})">{"".join(f_parts)}</g>' if f_parts else ""

    lt = _mix(base_color, 1.34)
    is_side = (env.view == "side")
    f = (env.gender == "female")
    parts: List[str] = []

    if kind in ("tunic_top", "fitted_top"):
        # 1. Lumbar inward back-hollow core-shadow crescent (sculpts S-curve back depth)
        lx0 = env.scapula_l + (10.0 if is_side else 14.0)
        lx1 = env.lumbar_l + (18.0 if is_side else 20.0)
        lx2 = env.glute_l + (12.0 if is_side else 16.0)
        y_end_lum = min(y_bot - 8.0, env.y_glute + 10.0)
        parts.append(
            f'<path d="M{lx0 - 14:.1f} {env.y_scapula:.1f} Q{lx1 - 8:.1f} {env.y_lumbar:.1f} {lx2 - 14:.1f} {y_end_lum:.1f} '
            f'L{lx2 + 12:.1f} {y_end_lum:.1f} Q{lx1 + 16:.1f} {env.y_lumbar:.1f} {lx0 + 10:.1f} {env.y_scapula:.1f} Z" '
            f'fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
        )
        parts.append(
            f'<path d="M{lx0 + 2:.1f} {env.y_scapula + 18:.1f} Q{lx1 + 6:.1f} {env.y_lumbar:.1f} {lx2 + 2:.1f} {min(y_bot - 14.0, env.y_hip):.1f}" '
            f'fill="none" stroke="{WARM_SHADOW}" stroke-width="5.2" opacity=".28" stroke-linecap="round"/>'
        )

        # 2. Shoulder & armpit tension creases radiating toward bust/chest apex
        arm_x = (env.sh_l + env.sh_r) * 0.5 + (4.0 if is_side else -26.0)
        arm_y = env.y_sh + 64.0
        bust_x = env.chest_apex_r - (14.0 if is_side else 18.0)
        bust_y = env.y_chest_apex
        parts.append(
            f'<path d="M{arm_x - 8:.1f} {arm_y:.1f} Q{(arm_x + bust_x) * 0.5:.1f} {arm_y + 14:.1f} {bust_x - 10:.1f} {bust_y + 8:.1f}" '
            f'fill="none" stroke="{WARM_SHADOW}" stroke-width="3.6" opacity=".30" stroke-linecap="round"/>'
            f'<path d="M{arm_x - 4:.1f} {arm_y + 12:.1f} Q{(arm_x + bust_x) * 0.52:.1f} {arm_y + 28:.1f} {bust_x - 18:.1f} {bust_y + 24:.1f}" '
            f'fill="none" stroke="{SHADOW_INK}" stroke-width="2.8" opacity=".24" stroke-linecap="round"/>'
            f'<path d="M{arm_x - 6:.1f} {arm_y - 3:.1f} Q{(arm_x + bust_x) * 0.5:.1f} {arm_y + 10:.1f} {bust_x - 12:.1f} {bust_y + 4:.1f}" '
            f'fill="none" stroke="{lt}" stroke-width="2.2" opacity=".28" stroke-linecap="round"/>'
        )

        # 3. Bust / pectoral under-chest gravity core-shadow crease
        uc_y = env.y_under_chest + (4.0 if f else -4.0)
        if y_bot >= uc_y + 8.0:
            uc_x0 = (env.chest_l + env.chest_apex_r) * 0.52 if is_side else (env.cx_front - 10.0)
            uc_x1 = env.under_chest_r - (2.0 if is_side else 6.0)
            parts.append(
                f'<path d="M{uc_x0:.1f} {uc_y - 6:.1f} Q{(uc_x0 + uc_x1) * 0.55:.1f} {uc_y + (16.0 if f else 10.0):.1f} {uc_x1:.1f} {uc_y - 4:.1f}" '
                f'fill="none" stroke="{WARM_SHADOW}" stroke-width="{4.8 if f else 4.0:.1f}" opacity="{0.34 if f else 0.26:.2f}" stroke-linecap="round"/>'
                f'<path d="M{uc_x0 + 6:.1f} {uc_y + 2:.1f} Q{(uc_x0 + uc_x1) * 0.55:.1f} {uc_y + (22.0 if f else 15.0):.1f} {uc_x1 - 4:.1f} {uc_y + 2:.1f}" '
                f'fill="none" stroke="{SHADOW_INK}" stroke-width="3.0" opacity=".20" stroke-linecap="round"/>'
            )

        # 4. Waist gather lines & lower hip drape tension (for waist-and-below tops)
        if y_bot > env.y_waist + 28.0:
            w_span = max(24.0, env.waist_r - env.waist_l)
            for idx, frac in enumerate((0.26, 0.54, 0.78)):
                wx = env.waist_l + w_span * frac
                dx = (-14.0 if frac < 0.4 else (10.0 if frac > 0.65 else -2.0))
                dy = min(84.0, (y_bot - env.y_waist) * 0.45)
                col_f = WARM_SHADOW if idx % 2 == 0 else SHADOW_INK
                parts.append(
                    f'<path d="M{wx:.1f} {env.y_waist - 4:.1f} Q{wx + dx * 0.55:.1f} {env.y_waist + dy * 0.52:.1f} {wx + dx:.1f} {env.y_waist + dy:.1f}" '
                    f'fill="none" stroke="{col_f}" stroke-width="3.2" opacity=".26" stroke-linecap="round"/>'
                )

    elif kind in ("wrap_drape", "flared_skirt"):
        y_top = env.y_waist + 6.0
        # 1. Gluteal & trailing back core-shadow band along S-curve hip/back
        gl_x = env.glute_l + (10.0 if is_side else 14.0)
        parts.append(
            f'<path d="M{env.waist_l - 2:.1f} {y_top + 6:.1f} Q{gl_x - 8:.1f} {env.y_glute:.1f} {gl_x - 16:.1f} {min(y_bot - 16.0, env.y_glute + 190.0):.1f} '
            f'L{gl_x + 14:.1f} {min(y_bot - 16.0, env.y_glute + 190.0):.1f} Q{gl_x + 20:.1f} {env.y_glute:.1f} {env.waist_l + 22:.1f} {y_top + 6:.1f} Z" '
            f'fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
        )
        # 2. Sub-gluteal gravity fold (grounds the rear hip projection)
        sg_y = env.y_glute + 48.0
        if y_bot > sg_y + 30.0:
            parts.append(
                f'<path d="M{env.glute_l + 2:.1f} {sg_y:.1f} Q{env.glute_l + 32:.1f} {sg_y + 18:.1f} {env.cx + (6.0 if is_side else -24.0):.1f} {sg_y + 6:.1f}" '
                f'fill="none" stroke="{WARM_SHADOW}" stroke-width="4.4" opacity=".30" stroke-linecap="round"/>'
            )
        # 3. Waist gather lines radiating cleanly from waistband over hip/glute
        w_span = max(30.0, env.waist_r - env.waist_l)
        for idx, frac in enumerate((0.20, 0.44, 0.68, 0.86)):
            wx = env.waist_l + w_span * frac
            dx = (frac - 0.5) * (46.0 if is_side else 58.0) + env.cloth_sway * 5.0
            dy = min(135.0, (y_bot - y_top) * 0.28)
            col_f = WARM_SHADOW if idx % 2 == 0 else SHADOW_INK
            parts.append(
                f'<path d="M{wx:.1f} {y_top + 10:.1f} Q{wx + dx * 0.45:.1f} {y_top + dy * 0.55:.1f} {wx + dx:.1f} {y_top + dy:.1f}" '
                f'fill="none" stroke="{col_f}" stroke-width="3.4" opacity=".30" stroke-linecap="round"/>'
                f'<path d="M{wx + 4:.1f} {y_top + 13:.1f} Q{wx + dx * 0.45 + 4:.1f} {y_top + dy * 0.55:.1f} {wx + dx + 3:.1f} {y_top + dy - 4:.1f}" '
                f'fill="none" stroke="{lt}" stroke-width="2.0" opacity=".24" stroke-linecap="round"/>'
            )
        # 4. Stride knee-push gravity crease (wrap_drape in side view)
        if kind == "wrap_drape" and is_side and y_bot > env.y_knee - 40.0:
            kx = max(env.far_leg.knee[0], env.near_leg.knee[0], env.hip_r + 12.0)
            ky = min(env.far_leg.knee[1], env.near_leg.knee[1])
            parts.append(
                f'<path d="M{kx + 18:.1f} {ky - 12:.1f} Q{kx - 14:.1f} {ky + 26:.1f} {env.glute_l + 18:.1f} {ky + 58:.1f}" '
                f'fill="none" stroke="{WARM_SHADOW}" stroke-width="4.2" opacity=".28" stroke-linecap="round"/>'
                f'<path d="M{kx + 14:.1f} {ky - 20:.1f} Q{kx - 10:.1f} {ky + 14:.1f} {env.glute_l + 28:.1f} {ky + 36:.1f}" '
                f'fill="none" stroke="{lt}" stroke-width="2.6" opacity=".28" stroke-linecap="round"/>'
            )

    elif kind == "armor_plate":
        # Sculpted directional core-shadow under pectoral ridge & lumbar back bevel
        uc_y = env.y_under_chest - 2.0
        parts.append(
            f'<path d="M{env.scapula_l + 4:.1f} {env.y_scapula + 10:.1f} Q{env.lumbar_l + 10:.1f} {env.y_lumbar:.1f} {env.waist_l + 10:.1f} {env.y_waist + 10:.1f}" '
            f'fill="none" stroke="{SHADOW_INK}" stroke-width="7.0" opacity=".24" stroke-linecap="round"/>'
            f'<path d="M{(env.chest_l + env.chest_apex_r) * 0.48:.1f} {uc_y:.1f} Q{env.chest_apex_r - 12:.1f} {uc_y + 12:.1f} {env.under_chest_r:.1f} {uc_y - 2:.1f}" '
            f'fill="none" stroke="{WARM_SHADOW}" stroke-width="4.8" opacity=".32" stroke-linecap="round"/>'
        )

    if not parts:
        return ""
    return f'<g clip-path="url(#{clip_id})">{"".join(parts)}</g>' 


# ---------------------------------------------------------------------------
# Parametric Body Envelope (Single-Source-of-Truth Projection across All Views)
# ---------------------------------------------------------------------------
@dataclass
class LegJoints:
    hip: Tuple[float, float]
    knee: Tuple[float, float]
    ankle: Tuple[float, float]
    lift: float = 0.0
    is_far: bool = False


@dataclass
class ArmJoints:
    shoulder: Tuple[float, float]
    elbow: Tuple[float, float]
    wrist: Tuple[float, float]
    is_far: bool = False
    side_sign: int = 1  # -1 left, +1 right


@dataclass
class BodyEnvelope:
    """View-projected anatomical skeleton & silhouette bounds matching `crayon_human.Figure`."""

    view: str                  # "front" | "three_quarter" | "side"
    gender: str                # "male" | "female"
    build: float
    cx: float                  # torso visual center X
    cx_front: float            # projected front centerline (placket / pleats / collar center)
    # Left & right X bounds at key anatomical Y stations
    neck_l: float
    neck_r: float
    sh_l: float
    sh_r: float
    chest_l: float
    chest_r: float
    waist_l: float
    waist_r: float
    hip_l: float
    hip_r: float
    # Key Y stations
    y_neck: float = 910.0
    y_sh: float = 965.0
    y_scapula: float = 1008.0
    y_chest: float = 1048.0
    y_chest_apex: float = 1054.0
    y_under_chest: float = 1118.0
    y_lumbar: float = 1168.0
    y_waist: float = 1212.0
    y_abdomen: float = 1265.0
    y_glute: float = 1288.0
    y_hip: float = 1315.0
    y_knee: float = 1600.0
    y_ankle: float = 1838.0
    # Anatomical S-curve contour anchors (active in side & 3/4; mirrors base stations in front)
    scapula_l: float = 0.0
    chest_apex_r: float = 0.0
    under_chest_r: float = 0.0
    lumbar_l: float = 0.0
    abdomen_r: float = 0.0
    glute_l: float = 0.0
    thigh_bulge: float = 0.0
    calf_bulge: float = 0.0
    # Articulated limbs
    far_leg: LegJoints = None
    near_leg: LegJoints = None
    far_arm: ArmJoints = None
    near_arm: ArmJoints = None
    # Cloth physics & motion kinematics
    cloth_sway: float = 0.0
    pallu_sway: float = 0.0
    stride: float = 0.0
    kick_phase: float = 0.0


def build_envelope(
    view: str,
    gender: str = "male",
    build: float = 1.0,
    legs: Optional[dict] = None,
    cloth_sway: float = 0.0,
    pallu_sway: float = 0.0,
    stride: float = 0.0,
    kick_phase: float = 0.0,
) -> BodyEnvelope:
    """Compute canonical facing=+1 anatomical projection for Front, 3/4, or Side views."""
    f = (gender == "female")
    b = _clamp(_safe_float(build, 1.0), 0.72, 1.35)
    sw = (126.0 if f else 148.0) * b
    ww = (100.0 if f else 120.0) * b
    bw = (142.0 if f else 128.0) * b
    lg = legs if isinstance(legs, dict) else {}

    def _leg_sp(key: str) -> dict:
        v = lg.get(key, {})
        return v if isinstance(v, dict) else {}

    if view == "front":
        neck_l, neck_r = 540.0 - 38.0 * b, 540.0 + 38.0 * b
        sh_l, sh_r = 540.0 - sw, 540.0 + sw
        chest_l, chest_r = 540.0 - (sw * (0.94 if f else 0.98)), 540.0 + (sw * (0.94 if f else 0.98))
        waist_l, waist_r = 540.0 - ww, 540.0 + ww
        hip_l, hip_r = 540.0 - bw, 540.0 + bw
        cx_front = 540.0

        # Front legs (L = -1, R = +1)
        def _front_leg(key: str, sd: int) -> LegJoints:
            sp = _leg_sp(key)
            lift = _clamp(_safe_float(sp.get("lift", 0.0), 0.0), -1.0, 2.0)
            th = math.radians(_clamp(_safe_float(sp.get("thigh", 2.0), 2.0), -95.0, 95.0))
            sh = math.radians(_clamp(_safe_float(sp.get("shin", 0.0), 0.0), -110.0, 110.0))
            hx = 540.0 + sd * (54.0 if f else 58.0) * b
            hy = 1315.0
            kx = hx + sd * (290.0 * math.sin(th) * 0.45 + 6.0)
            ky = hy + 285.0 * math.cos(th) - lift * 62.0
            ax = kx + sd * (250.0 * math.sin(sh) * 0.40)
            ay = ky + 245.0 * math.cos(sh) - lift * 38.0
            return LegJoints((hx, hy), (kx, ky), (ax, ay), lift=lift, is_far=False)

        far_leg = _front_leg("L", -1)
        near_leg = _front_leg("R", +1)

        # Front arms (default relaxed stand matching crayon_human)
        far_arm = ArmJoints(
            shoulder=(sh_l + 6.0, 982.0),
            elbow=(sh_l - 22.0, 1218.0),
            wrist=(sh_l - 32.0, 1438.0),
            is_far=False,
            side_sign=-1,
        )
        near_arm = ArmJoints(
            shoulder=(sh_r - 6.0, 982.0),
            elbow=(sh_r + 22.0, 1218.0),
            wrist=(sh_r + 32.0, 1438.0),
            is_far=False,
            side_sign=+1,
        )
        scapula_l = chest_l
        chest_apex_r = chest_r
        under_chest_r = _lerp(chest_r, waist_r, 0.5)
        lumbar_l = waist_l
        abdomen_r = _lerp(waist_r, hip_r, 0.55)
        glute_l = hip_l
        thigh_bulge = 0.0
        calf_bulge = 0.0

    elif view == "three_quarter":
        # Canonical 3/4 facing right (+1): matches crayon_human._paths_tq with S-curve anatomy
        swL, swR = sw * 0.94, sw * 0.72
        wwL, wwR = ww * 0.94, ww * 0.72
        bwL, bwR = bw * 0.94, bw * 0.74
        neck_l, neck_r = 540.0 - 38.0 * b, 540.0 + 34.0 * b
        sh_l, sh_r = 540.0 - swL, 540.0 + swR
        chest_l, chest_r = 540.0 - swL * 0.96, 540.0 + swR * (1.14 if f else 1.06)
        waist_l, waist_r = 540.0 - wwL, 540.0 + wwR
        hip_l, hip_r = 540.0 - bwL, 540.0 + bwR
        cx_front = 540.0 + 26.0 * b
        # 3/4 anatomical S-curve contour anchors
        scapula_l = chest_l - (6.0 if f else 8.0) * b
        chest_apex_r = 540.0 + swR * (1.22 if f else 1.12)
        under_chest_r = 540.0 + wwR + (12.0 if f else 10.0) * b
        lumbar_l = waist_l + (10.0 if f else 6.0) * b
        abdomen_r = hip_r + (4.0 if f else 2.0) * b
        glute_l = hip_l - (12.0 if f else 7.0) * b
        thigh_bulge = (7.5 if f else 9.5) * b
        calf_bulge = (9.5 if f else 11.5) * b

        def _tq_leg(key: str, sd: int, is_far: bool) -> LegJoints:
            sp = _leg_sp(key)
            lift = _clamp(_safe_float(sp.get("lift", 0.0), 0.0), -1.0, 2.0)
            hx = 540.0 + sd * (42.0 if is_far else 48.0) * b
            hy = 1310.0
            th = math.radians(_clamp(_safe_float(sp.get("thigh", 4.0 if not is_far else -3.0), 4.0 if not is_far else -3.0), -95.0, 95.0))
            sh = math.radians(_clamp(_safe_float(sp.get("shin", -2.0 if not is_far else -4.0), -2.0 if not is_far else -4.0), -110.0, 110.0))
            kx = hx + sd * (12.0 if is_far else 8.0) + 10.0 + 180.0 * math.sin(th)
            ky = 1600.0 - lift * 62.0
            ax = kx + (2.0 if is_far else -2.0) + 140.0 * math.sin(sh)
            ay = 1848.0 - lift * 40.0
            return LegJoints((hx, hy), (kx, ky), (ax, ay), lift=lift, is_far=is_far)

        # In facing=+1, far is +1 (right/leading), near is -1 (left/trailing)
        far_leg = _tq_leg("R", +1, True)
        near_leg = _tq_leg("L", -1, False)

        far_arm = ArmJoints(
            shoulder=(sh_r - 6.0, 982.0),
            elbow=(sh_r + 16.0, 1216.0),
            wrist=(sh_r + 28.0, 1436.0),
            is_far=True,
            side_sign=+1,
        )
        near_arm = ArmJoints(
            shoulder=(sh_l + 6.0, 982.0),
            elbow=(sh_l - 22.0, 1218.0),
            wrist=(sh_l - 30.0, 1438.0),
            is_far=False,
            side_sign=-1,
        )

    else:  # view == "side" (canonical facing right +1, anatomical S-curve matching crayon_human._paths_side)
        db = b - 1.0
        neck_l = 480.0 - 12.0 * db
        neck_r = 572.0 + 10.0 * db
        sh_l = 466.0 - 22.0 * db
        sh_r = (598.0 + 16.0 * db) if f else (604.0 + 18.0 * db)
        scapula_l = 450.0 - 24.0 * db
        if f:
            chest_l = 456.0 - 22.0 * db
            chest_r = 540.0 + (96.0 + 28.0 * db)
            chest_apex_r = 540.0 + (104.0 + 30.0 * db)
            under_chest_r = 540.0 + (58.0 + 26.0 * db)
            lumbar_l = 486.0 - 18.0 * db
            waist_l = 482.0 - 18.0 * db
            waist_r = 540.0 + (48.0 + 26.0 * db)
            abdomen_r = 540.0 + (72.0 + 28.0 * db)
            glute_l = 442.0 - 22.0 * db
            hip_l = 448.0 - 22.0 * db
            hip_r = 540.0 + (70.0 + 28.0 * db)
            thigh_bulge = 12.5 * b
            calf_bulge = 13.5 * b
        else:
            chest_l = 454.0 - 24.0 * db
            chest_r = 540.0 + (90.0 + 32.0 * db)
            chest_apex_r = 540.0 + (98.0 + 34.0 * db)
            under_chest_r = 540.0 + (72.0 + 30.0 * db)
            lumbar_l = 480.0 - 20.0 * db
            waist_l = 478.0 - 20.0 * db
            waist_r = 540.0 + (60.0 + 32.0 * db)
            abdomen_r = 540.0 + (66.0 + 28.0 * db)
            glute_l = 450.0 - 22.0 * db
            hip_l = 454.0 - 22.0 * db
            hip_r = 540.0 + (65.0 + 28.0 * db)
            thigh_bulge = 15.0 * b
            calf_bulge = 16.0 * b
        cx_front = chest_apex_r - 12.0

        prof = lg.get("profile", 0)
        tl_, sl_ = 290.0, 250.0

        def _side_leg(key: str, is_far: bool) -> LegJoints:
            sp = _leg_sp(key)
            lift = _clamp(_safe_float(sp.get("lift", 0.0), 0.0), -1.0, 2.0)
            hx = 540.0 + (10.0 if is_far else -4.0)
            hy = 1310.0
            if prof:
                th = math.radians(_clamp(_safe_float(sp.get("thigh", 0.0), 0.0), -95.0, 95.0))
                sh = math.radians(_clamp(_safe_float(sp.get("shin", 0.0), 0.0), -110.0, 110.0))
                kx = hx + tl_ * math.sin(th)
                ky = hy + tl_ * math.cos(th)
                ax = kx + sl_ * math.sin(sh)
                ay = ky + sl_ * math.cos(sh)
            elif legs is not None:
                th = math.radians(_clamp(_safe_float(sp.get("thigh", 4.0 if not is_far else -4.0), 4.0 if not is_far else -4.0), -95.0, 95.0))
                sh = math.radians(_clamp(_safe_float(sp.get("shin", -2.0 if not is_far else -6.0), -2.0 if not is_far else -6.0), -110.0, 110.0))
                kx = hx + tl_ * math.sin(th)
                ky = hy + tl_ * math.cos(th) - lift * 65.0
                ax = kx + sl_ * math.sin(sh)
                ay = ky + sl_ * math.cos(sh) - lift * 40.0
            else:
                if is_far:
                    kx, ky = hx + 20.0, 1600.0
                    ax, ay = hx + 14.0, 1848.0
                else:
                    kx, ky = hx - 6.0, 1600.0
                    ax, ay = hx - 10.0, 1848.0
            return LegJoints((hx, hy), (kx, ky), (ax, ay), lift=lift, is_far=is_far)

        far_leg = _side_leg("R", True)
        near_leg = _side_leg("L", False)

        # Side arms (matches crayon_human._arms_side default stand)
        far_arm = ArmJoints(
            shoulder=(554.0, 984.0),
            elbow=(554.0 + 235.0 * math.sin(math.radians(12.0)), 984.0 + 235.0 * math.cos(math.radians(12.0))),
            wrist=(
                554.0 + 235.0 * math.sin(math.radians(12.0)) + 215.0 * math.sin(math.radians(24.0)),
                984.0 + 235.0 * math.cos(math.radians(12.0)) + 215.0 * math.cos(math.radians(24.0)),
            ),
            is_far=True,
            side_sign=+1,
        )
        near_arm = ArmJoints(
            shoulder=(530.0, 984.0),
            elbow=(530.0 + 235.0 * math.sin(math.radians(-4.0)), 984.0 + 235.0 * math.cos(math.radians(-4.0))),
            wrist=(
                530.0 + 235.0 * math.sin(math.radians(-4.0)) + 215.0 * math.sin(math.radians(10.0)),
                984.0 + 235.0 * math.cos(math.radians(-4.0)) + 215.0 * math.cos(math.radians(10.0)),
            ),
            is_far=False,
            side_sign=-1,
        )

    return BodyEnvelope(
        view=view,
        gender=gender,
        build=b,
        cx=540.0,
        cx_front=cx_front,
        neck_l=neck_l,
        neck_r=neck_r,
        sh_l=sh_l,
        sh_r=sh_r,
        chest_l=chest_l,
        chest_r=chest_r,
        waist_l=waist_l,
        waist_r=waist_r,
        hip_l=hip_l,
        hip_r=hip_r,
        scapula_l=scapula_l,
        chest_apex_r=chest_apex_r,
        under_chest_r=under_chest_r,
        lumbar_l=lumbar_l,
        abdomen_r=abdomen_r,
        glute_l=glute_l,
        thigh_bulge=thigh_bulge,
        calf_bulge=calf_bulge,
        far_leg=far_leg,
        near_leg=near_leg,
        far_arm=far_arm,
        near_arm=near_arm,
        cloth_sway=_clamp(_safe_float(cloth_sway, 0.0), -3.0, 3.0),
        pallu_sway=_clamp(_safe_float(pallu_sway, 0.0), -3.0, 3.0),
        stride=_clamp(_safe_float(lg.get("stride", stride) if stride == 0.0 else stride, 0.0), -2.5, 2.5),
        kick_phase=_clamp(_safe_float(lg.get("kick_phase", kick_phase) if kick_phase == 0.0 else kick_phase, 0.0), -2.5, 2.5),
    )


def _length_y(length: str, slot: str, family: str) -> float:
    """Resolve semantic garment length to vertical Y coordinate in crayon_human space."""
    if family == "trouser_leg":
        return {"waist": 1475.0, "hip": 1545.0, "knee": 1635.0, "ankle": 1835.0}[length]
    if slot == "lower":
        return {"waist": 1465.0, "hip": 1540.0, "knee": 1625.0, "ankle": 1836.0}[length]
    # upper / over
    return {"waist": 1132.0, "hip": 1272.0, "knee": 1572.0, "ankle": 1795.0}[length]


# ---------------------------------------------------------------------------
# Shared Collar, Sleeve & Pallu Synthesizers (View-Aware)
# ---------------------------------------------------------------------------
def _render_collar(env: BodyEnvelope, spec: GarmentSpec, col: str, trim: str) -> str:
    """Synthesize collar neckline in Front, 3/4, or Side view from `spec.collar`."""
    c_type = spec.collar
    dk = _mix(col, 0.68)
    lt = _mix(col, 1.30)
    y0 = env.y_neck

    if env.view == "side":
        nl, nr = env.neck_l, env.neck_r
        if c_type == "mandarin":
            d = f"M{nl + 4:.1f} {y0 - 20:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 - 10:.1f} {nr + 6:.1f} {y0 - 16:.1f} L{nr + 4:.1f} {y0 + 16:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 + 26:.1f} {nl + 2:.1f} {y0 + 12:.1f} Z"
            return (
                f'<path d="{d}" fill="{col}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
                f'<path d="M{nl + 6:.1f} {y0 - 12:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 - 2:.1f} {nr + 4:.1f} {y0 - 8:.1f}" '
                f'fill="none" stroke="{trim}" stroke-width="4.2" stroke-linecap="round"/>'
            )
        if c_type == "vneck":
            d = f"M{nl + 8:.1f} {y0 + 2:.1f} Q{nr - 8:.1f} {y0 + 48:.1f} {nr + 18:.1f} {y0 + 78:.1f}"
            return (
                f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="8.5" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="4.5" stroke-linecap="round"/>'
            )
        if c_type == "collar_tie":
            d = f"M{nl + 4:.1f} {y0 - 6:.1f} L{nr + 10:.1f} {y0 + 14:.1f} L{nr - 12:.1f} {y0 + 38:.1f} L{nl + 2:.1f} {y0 + 12:.1f} Z"
            tie = f"M{nr + 4:.1f} {y0 + 24:.1f} Q{env.chest_apex_r - 12:.1f} {y0 + 82:.1f} {env.chest_apex_r - 18:.1f} {y0 + 138:.1f} L{env.chest_apex_r - 30:.1f} {y0 + 154:.1f} L{env.chest_apex_r - 38:.1f} {y0 + 134:.1f} Q{env.chest_apex_r - 26:.1f} {y0 + 80:.1f} {nr - 4:.1f} {y0 + 24:.1f} Z"
            return (
                f'<path d="{tie}" fill="{spec.tie_color}" stroke="{STROKE_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="{lt}" stroke="{STROKE_INK}" stroke-width="6.0" stroke-linejoin="round"/>'
            )
        if c_type == "scoop":
            d = f"M{nl + 10:.1f} {y0 + 6:.1f} Q{nr - 6:.1f} {y0 + 48:.1f} {nr + 16:.1f} {y0 + 34:.1f}"
            return (
                f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.5" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="3.6" stroke-linecap="round"/>'
            )
        # round
        d = f"M{nl + 6:.1f} {y0 + 4:.1f} Q{(nl + nr) * 0.5 + 10:.1f} {y0 + 32:.1f} {nr + 8:.1f} {y0 + 12:.1f}"
        return f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linecap="round"/>'

    # Front or 3/4 view
    nl, nr = env.neck_l, env.neck_r
    cx_f = env.cx_front
    if c_type == "mandarin":
        band = (
            f"M{nl - 4:.1f} {y0 - 18:.1f} Q{cx_f:.1f} {y0 - 2:.1f} {nr + 4:.1f} {y0 - 18:.1f} "
            f"L{nr + 6:.1f} {y0 + 16:.1f} Q{cx_f:.1f} {y0 + 32:.1f} {nl - 6:.1f} {y0 + 16:.1f} Z"
        )
        placket = (
            f'<path d="M{cx_f:.1f} {y0 + 22:.1f} L{cx_f:.1f} {y0 + 132:.1f}" '
            f'stroke="{STROKE_INK}" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M{cx_f:.1f} {y0 + 24:.1f} L{cx_f:.1f} {y0 + 130:.1f}" '
            f'stroke="{trim}" stroke-width="3.4" stroke-linecap="round"/>'
        )
        btns = "".join(
            f'<circle cx="{cx_f:.1f}" cy="{y0 + 46 + i * 26:.1f}" r="4.2" fill="{trim}" stroke="{STROKE_INK}" stroke-width="2.2"/>'
            for i in range(3)
        )
        return (
            f'<path d="{band}" fill="{col}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M{nl - 2:.1f} {y0 - 10:.1f} Q{cx_f:.1f} {y0 + 6:.1f} {nr + 2:.1f} {y0 - 10:.1f}" '
            f'fill="none" stroke="{trim}" stroke-width="3.8" stroke-linecap="round"/>'
            + placket + btns
        )
    if c_type == "vneck":
        d = f"M{nl - 4:.1f} {y0 - 2:.1f} L{cx_f:.1f} {y0 + 84:.1f} L{nr + 4:.1f} {y0 - 2:.1f}"
        inner = f"M{nl + 2:.1f} {y0 + 4:.1f} L{cx_f:.1f} {y0 + 74:.1f} L{nr - 2:.1f} {y0 + 4:.1f}"
        return (
            f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="9.5" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="4.6" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{inner}" fill="none" stroke="{dk}" stroke-width="2.6" opacity=".46" stroke-linejoin="round"/>'
        )
    if c_type == "scoop":
        d = f"M{nl - 8:.1f} {y0 + 6:.1f} Q{cx_f:.1f} {y0 + 72:.1f} {nr + 8:.1f} {y0 + 6:.1f}"
        return (
            f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{trim}" stroke-width="4.0" stroke-linecap="round"/>'
        )
    if c_type == "collar_tie":
        lapel_l = f"M{nl - 6:.1f} {y0 - 4:.1f} L{cx_f - 4:.1f} {y0 + 34:.1f} L{nl - 18:.1f} {y0 + 42:.1f} Z"
        lapel_r = f"M{nr + 6:.1f} {y0 - 4:.1f} L{cx_f + 4:.1f} {y0 + 34:.1f} L{nr + 18:.1f} {y0 + 42:.1f} Z"
        tie = (
            f"M{cx_f - 10:.1f} {y0 + 28:.1f} L{cx_f + 10:.1f} {y0 + 28:.1f} "
            f"L{cx_f + 15:.1f} {y0 + 185:.1f} L{cx_f:.1f} {y0 + 206:.1f} L{cx_f - 15:.1f} {y0 + 185:.1f} Z"
        )
        knot = f"M{cx_f - 12:.1f} {y0 + 18:.1f} L{cx_f + 12:.1f} {y0 + 18:.1f} L{cx_f + 8:.1f} {y0 + 38:.1f} L{cx_f - 8:.1f} {y0 + 38:.1f} Z"
        return (
            f'<path d="M{cx_f:.1f} {y0 + 34:.1f} V{env.y_waist + 32:.1f}" stroke="{dk}" stroke-width="4.0" opacity=".55"/>'
            f'<path d="{tie}" fill="{spec.tie_color}" stroke="{STROKE_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="{knot}" fill="{_mix(spec.tie_color, 0.84)}" stroke="{STROKE_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="{lapel_l}" fill="{lt}" stroke="{STROKE_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
            f'<path d="{lapel_r}" fill="{lt}" stroke="{STROKE_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
        )
    # round
    d = f"M{nl - 2:.1f} {y0 + 4:.1f} Q{cx_f:.1f} {y0 + 44:.1f} {nr + 2:.1f} {y0 + 4:.1f}"
    return (
        f'<path d="{d}" fill="none" stroke="{STROKE_INK}" stroke-width="8.0" stroke-linecap="round"/>'
        f'<path d="M{nl + 4:.1f} {y0 + 12:.1f} Q{cx_f:.1f} {y0 + 50:.1f} {nr - 4:.1f} {y0 + 12:.1f}" '
        f'fill="none" stroke="{dk}" stroke-width="3.2" opacity=".50" stroke-linecap="round"/>'
    )


def _render_sleeves(
    env: BodyEnvelope,
    spec: GarmentSpec,
    fill_ref: str,
    col: str,
    trim: str,
    is_armor: bool = False,
) -> Tuple[str, str]:
    """Synthesize view-matched sleeves (short/half/full) or armor pauldrons.
    Returns `(far_sleeve_svg, near_sleeve_svg)` so far arm goes behind torso and near arm over torso."""
    if spec.sleeve == "none":
        return "", ""

    t_len = {"short": 0.42, "half": 0.82, "full": 1.88}[spec.sleeve]  # 0..1 upper arm, 1..2 forearm
    far_svg, near_svg = "", ""

    arms_to_draw = [env.far_arm, env.near_arm]
    for arm in arms_to_draw:
        S, E, W = arm.shoulder, arm.elbow, arm.wrist
        pts: List[Tuple[float, float]] = []
        ws: List[float] = []
        base_w = (76.0 if env.gender == "male" else 68.0) * env.build * (0.92 if arm.is_far else 1.0)
        if spec.family == "tunic_top":
            base_w *= 1.12
        if is_armor:
            base_w *= 1.18

        steps = 8 if t_len <= 1.0 else 12
        for i in range(steps + 1):
            u = (i / steps) * t_len
            if u <= 1.0:
                x = _lerp(S[0], E[0], u)
                y = _lerp(S[1], E[1], u)
                w = base_w * _lerp(1.06, 0.86, u)
            else:
                v = min(1.0, u - 1.0)
                x = _lerp(E[0], W[0], v)
                y = _lerp(E[1], W[1], v)
                w = base_w * _lerp(0.86, 0.68, v)
            pts.append((x, y))
            ws.append(w)

        poly_d, L_e, R_e = _ribbon_poly(pts, ws)
        c_use = _mix(col, 0.84) if arm.is_far else col
        fill_use = c_use if (arm.is_far or not fill_ref.startswith("url(")) else fill_ref
        dk = _mix(c_use, 0.72)
        lt = _mix(c_use, 1.28)

        # Rounded shoulder cap
        cap_r = ws[0] * 0.52
        cuff_pts = [L_e[-1], R_e[-1]]
        cuff_bdr = _render_border(
            cuff_pts,
            "zari_buti" if spec.border_style in ("zari_buti", "temple_border") else spec.border_style,
            trim=trim,
            w=7.5,
            out_w=14.0,
        )

        # Seamless shoulder blend: outer deltoid contour without harsh inner chest-seam circle
        blend_dx = -arm.side_sign * (cap_r * 0.34) if env.view != "side" else (6.0 if not arm.is_far else -4.0)
        slv = (
            f'<path d="{poly_d}" fill="{fill_use}" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
            f'<circle cx="{S[0]:.1f}" cy="{S[1]:.1f}" r="{cap_r:.1f}" fill="{fill_use}" stroke="{STROKE_INK}" stroke-width="6.8"/>'
            f'<ellipse cx="{S[0] + blend_dx:.1f}" cy="{S[1] + 6.0:.1f}" rx="{cap_r * 0.96:.1f}" ry="{cap_r * 0.92:.1f}" fill="{fill_use}" stroke="none"/>'
            f'<path d="{_smooth_open(L_e[1:-1])}" fill="none" stroke="{lt if not arm.is_far else dk}" stroke-width="5.5" opacity=".36" stroke-linecap="round"/>'
            f'<path d="{_smooth_open(R_e[1:-1])}" fill="none" stroke="{dk}" stroke-width="6.5" opacity=".40" stroke-linecap="round"/>'
            + cuff_bdr
        )

        if is_armor:
            # Layered golden pauldron plates over deltoid
            for tier, dy in enumerate((0.0, 26.0, 50.0)):
                rx = cap_r * (1.08 - tier * 0.10)
                ry = 22.0 - tier * 2.0
                slv += (
                    f'<path d="M{S[0] - rx:.1f} {S[1] + dy:.1f} Q{S[0]:.1f} {S[1] + dy - ry:.1f} {S[0] + rx:.1f} {S[1] + dy:.1f} '
                    f'Q{S[0]:.1f} {S[1] + dy + ry * 0.72:.1f} {S[0] - rx:.1f} {S[1] + dy:.1f} Z" '
                    f'fill="{_mix(c_use, 1.08 - tier * 0.08)}" stroke="{STROKE_INK}" stroke-width="5.8"/>'
                    f'<path d="M{S[0] - rx * 0.72:.1f} {S[1] + dy - 2:.1f} Q{S[0]:.1f} {S[1] + dy - ry * 0.65:.1f} {S[0] + rx * 0.72:.1f} {S[1] + dy - 2:.1f}" '
                    f'fill="none" stroke="{GOLD_L}" stroke-width="3.0" opacity=".78" stroke-linecap="round"/>'
                )

        if arm.is_far:
            far_svg += slv
        else:
            near_svg += slv

    return far_svg, near_svg


def _render_pallu(
    env: BodyEnvelope,
    spec: GarmentSpec,
    col: str,
    trim: str,
    uid: str,
) -> Tuple[str, str]:
    """Synthesize ceremonial diagonal pleated pallu / dupatta with dual golden zari borders
    and ornate trailing anchal consistently across Front, 3/4, and Side views."""
    sway = env.pallu_sway * 18.0 + env.cloth_sway * 10.0
    dk = _mix(col, 0.72)
    deep = _mix(col, 0.54)
    lt = _mix(col, 1.30)
    bdr_style = spec.border_style if spec.border_style != "none" else "zari_buti"
    is_royal = (spec.border_style == "temple_border" or spec.pattern == "brocade")

    def _pleat_lines(L_e: Sequence[Tuple[float, float]], R_e: Sequence[Tuple[float, float]], fracs: Sequence[float]) -> str:
        out = ""
        n_pts = min(len(L_e), len(R_e))
        for idx, frac in enumerate(fracs):
            pts_p = [
                (_lerp(L_e[k][0], R_e[k][0], frac), _lerp(L_e[k][1], R_e[k][1], frac))
                for k in range(n_pts)
            ]
            pts_h = [
                (_lerp(L_e[k][0], R_e[k][0], min(0.96, frac + 0.05)), _lerp(L_e[k][1], R_e[k][1], min(0.96, frac + 0.05)))
                for k in range(n_pts)
            ]
            c_sh = WARM_SHADOW if idx % 2 == 0 else deep
            out += (
                f'<path d="{_smooth_open(pts_p)}" fill="none" stroke="{c_sh}" '
                f'stroke-width="{3.8 if idx % 2 == 0 else 3.0:.1f}" opacity=".38" stroke-linecap="round"/>'
                f'<path d="{_smooth_open(pts_h)}" fill="none" stroke="{lt}" '
                f'stroke-width="2.1" opacity=".34" stroke-linecap="round"/>'
            )
        return out

    def _brocade_butis(L_e: Sequence[Tuple[float, float]], R_e: Sequence[Tuple[float, float]]) -> str:
        if not is_royal:
            return ""
        out = ""
        n_pts = min(len(L_e), len(R_e))
        for k in range(1, n_pts):
            for s in (0.35, 0.70):
                mx = _lerp(_lerp(L_e[k - 1][0], R_e[k - 1][0], 0.5), _lerp(L_e[k][0], R_e[k][0], 0.5), s)
                my = _lerp(_lerp(L_e[k - 1][1], R_e[k - 1][1], 0.5), _lerp(L_e[k][1], R_e[k][1], 0.5), s)
                out += (
                    f'<path d="M{mx:.1f} {my - 6.5:.1f} L{mx + 5.5:.1f} {my:.1f} L{mx:.1f} {my + 6.5:.1f} L{mx - 5.5:.1f} {my:.1f} Z" '
                    f'fill="{trim}" opacity=".62" stroke="none"/>'
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="2.0" fill="{GOLD_L}" opacity=".85"/>'
                )
        return out

    def _anchal_fringe(pL: Tuple[float, float], pR: Tuple[float, float], n_tassels: int = 7) -> str:
        out = ""
        for i in range(n_tassels):
            t = (i + 0.5) / n_tassels
            tx = _lerp(pL[0], pR[0], t)
            ty = _lerp(pL[1], pR[1], t)
            out += (
                f'<path d="M{tx:.1f} {ty + 4:.1f} L{tx + sway * 0.08:.1f} {ty + 22:.1f}" '
                f'stroke="{trim}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<circle cx="{tx + sway * 0.08:.1f}" cy="{ty + 24:.1f}" r="2.8" fill="{GOLD_L}" stroke="{STROKE_INK}" stroke-width="1.4"/>'
            )
        return out

    def _brooch(bx: float, by: float) -> str:
        if not is_royal:
            return ""
        return (
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="10.5" fill="{trim}" stroke="{STROKE_INK}" stroke-width="3.6"/>'
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5.0" fill="{RED}" stroke="{STROKE_INK}" stroke-width="2.0"/>'
            f'<circle cx="{bx - 2.0:.1f}" cy="{by - 2.0:.1f}" r="2.0" fill="{GOLD_L}" stroke="none"/>'
        )

    if env.view == "side":
        # Trailing billowing anchal behind shoulder/back (`back_svg`)
        trail_pts = [
            (env.sh_l + 34.0, env.y_sh - 16.0),
            (env.sh_l - 18.0 + sway * 0.35, 1138.0),
            (env.glute_l - 48.0 + sway * 0.75, 1348.0),
            (env.glute_l - 84.0 + sway * 1.15, 1568.0),
        ]
        trail_w = [54.0, 76.0, 96.0, 114.0]
        t_d, tL, tR = _ribbon_poly(trail_pts, trail_w)
        # Upper anchal band parallel to hem
        band_l = (_lerp(tL[-2][0], tL[-1][0], 0.80), _lerp(tL[-2][1], tL[-1][1], 0.80))
        band_r = (_lerp(tR[-2][0], tR[-1][0], 0.80), _lerp(tR[-2][1], tR[-1][1], 0.80))
        back_svg = (
            f'<path d="{t_d}" transform="translate(5 8)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
            f'<path d="{t_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
            + _pleat_lines(tL, tR, (0.28, 0.54, 0.76))
            + _render_border(tL, bdr_style, trim=trim, w=7.8, out_w=14.0)
            + _render_border([band_l, band_r], "zari_buti", trim=trim, w=7.0, out_w=12.5)
            + _render_border([tL[-1], tR[-1]], bdr_style, trim=trim, w=11.0, out_w=19.0)
            + _anchal_fringe(tL[-1], tR[-1], 6)
        )
        # Diagonal pleated pallu curving cleanly from shoulder crest -> bust/chest -> waist tuck
        front_pts = [
            (env.sh_l + 48.0, env.y_sh - 18.0),
            (env.chest_apex_r - 26.0, env.y_chest_apex + 12.0),
            (env.under_chest_r - 8.0, env.y_under_chest + 20.0),
            (env.waist_r - 16.0, env.y_waist + 12.0),
        ]
        front_w = [50.0, 74.0, 70.0, 56.0]
        f_d, fL, fR = _ribbon_poly(front_pts, front_w)
        clip_p = f"{uid}_palC"
        front_svg = (
            f'<defs><clipPath id="{clip_p}"><path d="{f_d}"/></clipPath></defs>'
            f'<path d="{f_d}" transform="translate(3 6)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
            f'<path d="{f_d}" fill="{col}" stroke="none"/>'
            f'<g clip-path="url(#{clip_p})">'
            + _brocade_butis(fL, fR)
            + _pleat_lines(fL, fR, (0.22, 0.46, 0.70, 0.86))
            + f'</g>'
            f'<path d="{f_d}" fill="none" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            + _render_border(fL, "zari_buti", trim=trim, w=5.8, out_w=11.0)
            + _render_border(fR, bdr_style, trim=trim, w=8.8, out_w=15.5)
            + _brooch(front_pts[0][0] + 6.0, front_pts[0][1] + 10.0)
        )
        return back_svg, front_svg

    if env.view == "three_quarter":
        # Drapes over near (left) shoulder, trails gracefully behind left side, crosses diagonally across chest to right waist tuck
        trail_pts = [
            (env.sh_l + 28.0, env.y_sh - 12.0),
            (env.sh_l - 26.0 + sway * 0.4, 1188.0),
            (env.sh_l - 54.0 + sway * 0.8, 1418.0),
            (env.sh_l - 70.0 + sway * 1.1, 1615.0),
        ]
        t_d, tL, tR = _ribbon_poly(trail_pts, [54.0, 76.0, 92.0, 104.0])
        band_l = (_lerp(tL[-2][0], tL[-1][0], 0.80), _lerp(tL[-2][1], tL[-1][1], 0.80))
        band_r = (_lerp(tR[-2][0], tR[-1][0], 0.80), _lerp(tR[-2][1], tR[-1][1], 0.80))
        back_svg = (
            f'<path d="{t_d}" transform="translate(4 7)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
            f'<path d="{t_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            + _pleat_lines(tL, tR, (0.28, 0.54, 0.76))
            + _render_border(tL, bdr_style, trim=trim, w=7.2, out_w=13.5)
            + _render_border([band_l, band_r], "zari_buti", trim=trim, w=6.8, out_w=12.0)
            + _render_border([tL[-1], tR[-1]], bdr_style, trim=trim, w=10.0, out_w=18.0)
            + _anchal_fringe(tL[-1], tR[-1], 6)
        )
        front_pts = [
            (env.sh_l + 32.0, env.y_sh - 16.0),
            (env.cx_front - 8.0, env.y_chest_apex + 16.0),
            (env.under_chest_r - 16.0, env.y_under_chest + 24.0),
            (env.waist_r - 4.0, env.y_waist + 12.0),
        ]
        f_d, fL, fR = _ribbon_poly(front_pts, [58.0, 84.0, 76.0, 64.0])
        clip_p = f"{uid}_palC"
        front_svg = (
            f'<defs><clipPath id="{clip_p}"><path d="{f_d}"/></clipPath></defs>'
            f'<path d="{f_d}" transform="translate(3 5)" fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
            f'<path d="{f_d}" fill="{col}" stroke="none"/>'
            f'<g clip-path="url(#{clip_p})">'
            + _brocade_butis(fL, fR)
            + _pleat_lines(fL, fR, (0.22, 0.45, 0.68, 0.85))
            + f'</g>'
            f'<path d="{f_d}" fill="none" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            + _render_border(fL, "zari_buti", trim=trim, w=6.0, out_w=11.5)
            + _render_border(fR, bdr_style, trim=trim, w=8.8, out_w=15.5)
            + _brooch(front_pts[0][0] + 6.0, front_pts[0][1] + 10.0)
        )
        return back_svg, front_svg

    # Front view: left shoulder diagonally across chest to right hip + trailing embroidered anchal behind left hip
    trail_pts = [
        (env.sh_l + 28.0, env.y_sh - 8.0),
        (env.sh_l - 22.0 + sway * 0.35, 1195.0),
        (env.sh_l - 40.0 + sway * 0.75, 1445.0),
        (env.sh_l - 50.0 + sway * 1.0, 1625.0),
    ]
    t_d, tL, tR = _ribbon_poly(trail_pts, [50.0, 68.0, 84.0, 96.0])
    band_l = (_lerp(tL[-2][0], tL[-1][0], 0.80), _lerp(tL[-2][1], tL[-1][1], 0.80))
    band_r = (_lerp(tR[-2][0], tR[-1][0], 0.80), _lerp(tR[-2][1], tR[-1][1], 0.80))
    back_svg = (
        f'<path d="{t_d}" transform="translate(4 7)" fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
        f'<path d="{t_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + _pleat_lines(tL, tR, (0.30, 0.56, 0.78))
        + _render_border(tL, bdr_style, trim=trim, w=7.0, out_w=13.0)
        + _render_border([band_l, band_r], "zari_buti", trim=trim, w=6.8, out_w=12.0)
        + _render_border([tL[-1], tR[-1]], bdr_style, trim=trim, w=10.0, out_w=18.0)
        + _anchal_fringe(tL[-1], tR[-1], 6)
    )
    front_pts = [
        (env.sh_l + 44.0, env.y_sh - 16.0),
        (env.cx - 14.0, 1074.0),
        (env.cx + 34.0, 1156.0),
        (env.waist_r - 8.0, env.y_waist + 12.0),
    ]
    f_d, fL, fR = _ribbon_poly(front_pts, [56.0, 82.0, 78.0, 62.0])
    clip_p = f"{uid}_palC"
    front_svg = (
        f'<defs><clipPath id="{clip_p}"><path d="{f_d}"/></clipPath></defs>'
        f'<path d="{f_d}" transform="translate(3 5)" fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
        f'<path d="{f_d}" fill="{col}" stroke="none"/>'
        f'<g clip-path="url(#{clip_p})">'
        + _brocade_butis(fL, fR)
        + _pleat_lines(fL, fR, (0.22, 0.45, 0.68, 0.85))
        + f'</g>'
        f'<path d="{f_d}" fill="none" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + _render_border(fL, "zari_buti", trim=trim, w=6.0, out_w=11.5)
        + _render_border(fR, bdr_style, trim=trim, w=9.0, out_w=16.0)
        + _brooch(front_pts[0][0] + 6.0, front_pts[0][1] + 10.0)
    )
    return back_svg, front_svg

# ---------------------------------------------------------------------------
# 7 Parametric Family Synthesizers (Each Works Across Front, 3/4, & Side)
# ---------------------------------------------------------------------------
def _render_channavira(
    env: BodyEnvelope,
    trim: str = GOLD,
    accent: str = "#8a2228",
) -> str:
    """Synthesize authentic Mahabharata / Kshatriya crossed chest-harness straps (`channavira`)
    with central embossed solar/lotus medallion boss across Front, 3/4, and Side views."""
    hi = GOLD_L
    if env.view == "side":
        s1 = [(env.sh_l + 18.0, env.y_sh - 6.0), (env.chest_apex_r - 12.0, env.y_chest_apex + 14.0), (env.waist_r + 2.0, env.y_waist - 8.0)]
        s2 = [(env.sh_r - 4.0, env.y_sh - 4.0), (env.cx + 4.0, env.y_chest + 24.0), (env.waist_l + 6.0, env.y_waist - 4.0)]
        d1, _, _ = _ribbon_poly(s1, [16.0, 18.0, 16.0])
        d2, _, _ = _ribbon_poly(s2, [14.0, 16.0, 14.0])
        bx, by, brx = env.chest_apex_r - 22.0, env.y_chest_apex + 18.0, 11.0
    else:
        s1 = [(env.sh_l + 28.0, env.y_sh - 8.0), (env.cx_front, env.y_chest + 18.0), (env.waist_r - 8.0, env.y_waist - 6.0)]
        s2 = [(env.sh_r - 28.0, env.y_sh - 8.0), (env.cx_front, env.y_chest + 18.0), (env.waist_l + 8.0, env.y_waist - 6.0)]
        d1, _, _ = _ribbon_poly(s1, [18.0, 20.0, 18.0])
        d2, _, _ = _ribbon_poly(s2, [18.0, 20.0, 18.0])
        bx, by, brx = env.cx_front, env.y_chest + 18.0, (16.0 if env.view == "three_quarter" else 19.0)
    return (
        f'<path d="{d2}" fill="{accent}" stroke="{STROKE_INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="{_smooth_open(s2)}" fill="none" stroke="{trim}" stroke-width="4.5" stroke-dasharray="6 7" stroke-linecap="round"/>'
        f'<path d="{d1}" fill="{accent}" stroke="{STROKE_INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="{_smooth_open(s1)}" fill="none" stroke="{trim}" stroke-width="4.8" stroke-dasharray="6 7" stroke-linecap="round"/>'
        f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{brx:.1f}" ry="18.0" fill="{trim}" stroke="{STROKE_INK}" stroke-width="4.4"/>'
        f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{brx * 0.55:.1f}" ry="10.0" fill="{accent}" stroke="{STROKE_INK}" stroke-width="2.4"/>'
        f'<circle cx="{bx - 2.5:.1f}" cy="{by - 3.0:.1f}" r="3.2" fill="{hi}" stroke="none"/>'
    )


def _synth_wrap_drape(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Dhoti, Sari, Tiger-Skin: gathered waist, stride-driven knee-push, kachcha/nivi pleats, optional pallu."""
    y_top = env.y_waist + 6.0
    y_bot = _length_y(spec.length, spec.slot, spec.family)
    sway_x = env.cloth_sway * 16.0
    dk, deep, lt = _mix(col, 0.74), _mix(col, 0.58), _mix(col, 1.30)
    is_tiger = (spec.pattern == "tiger")
    back_svg, front_svg = "", ""

    stride_mag = abs(env.stride)
    kick_mag = abs(env.kick_phase)
    motion_energy = _clamp(abs(env.cloth_sway) * 0.55 + stride_mag * 0.75 + kick_mag * 0.90, 0.0, 2.2)

    if env.view == "side":
        # Stride-driven knee-push + fluid motion-safe hem clearance!
        fl, nl = env.far_leg, env.near_leg
        stride_push = env.stride * 22.0 + env.kick_phase * 28.0
        lead_x = max(fl.knee[0], nl.knee[0], env.hip_r + 16.0) + max(0.0, stride_push) * 0.35
        trail_x = min(fl.knee[0], nl.knee[0], env.hip_l - 12.0) - abs(stride_push) * 0.22
        lead_a = max(fl.ankle[0], nl.ankle[0], env.hip_r + 10.0) + max(0.0, stride_push) * 0.55
        trail_a = min(fl.ankle[0], nl.ankle[0], env.hip_l - 22.0) - abs(stride_push) * 0.35
        lead_lift = max(0.0, fl.lift, nl.lift)
        trail_lift = max(0.0, min(fl.lift, nl.lift))
        eL = y_bot - 6.0 - trail_lift * 28.0 - motion_energy * 5.0
        eR = y_bot - 8.0 - lead_lift * 46.0 - kick_mag * 32.0
        hem_wave = (sway_x * 0.32) + (env.stride * 9.0) + (env.kick_phase * 11.0)

        # Front near-side sculpted drape
        xl0, xr0 = env.waist_l - 10.0, env.waist_r + 12.0
        xl1 = trail_a - 28.0 - spec.flare * 32.0 - motion_energy * 10.0 + sway_x
        xr1 = lead_a + 28.0 + spec.flare * 26.0 + motion_energy * 8.0 + sway_x * 0.5
        mid_l = (trail_x - 26.0 + sway_x * 0.4, _lerp(y_top, eL, 0.48))
        mid_r = (lead_x + 34.0 + sway_x * 0.25, _lerp(y_top, eR, 0.46))

        # Far-leg trailing cloth panel in back_svg (tucked cleanly inside lifted hem)
        back_pts_l = [(env.hip_l - 10.0, y_top + 10.0), (trail_x - 24.0 + sway_x * 0.5, _lerp(y_top, eL, 0.52)), (xl1 - 8.0, eL - 4.0)]
        back_pts_r = [(env.hip_r + 6.0, y_top + 10.0), (lead_x + 20.0, _lerp(y_top, eR, 0.52)), (xr1 - 10.0, eR - 6.0)]
        back_d = _close_edges(back_pts_l, back_pts_r)
        back_svg += f'<path d="{back_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'

        hem_pts = [
            (xl1, eL),
            (_lerp(xl1, xr1, 0.25), _lerp(eL, eR, 0.25) + 14.0 + hem_wave * 0.35),
            (_lerp(xl1, xr1, 0.50), _lerp(eL, eR, 0.50) + 18.0 - hem_wave * 0.18),
            (_lerp(xl1, xr1, 0.76), _lerp(eL, eR, 0.76) + 13.0 + hem_wave * 0.25),
            (xr1, eR),
        ]
        if is_tiger:
            # Organic jagged fur hem for Shiva's tiger skin
            hem_pts = [
                (xl1, eL - 10.0),
                (_lerp(xl1, xr1, 0.25), _lerp(eL, eR, 0.25) + 26.0),
                (_lerp(xl1, xr1, 0.50), _lerp(eL, eR, 0.50) - 12.0),
                (_lerp(xl1, xr1, 0.78), _lerp(eL, eR, 0.78) + 24.0),
                (xr1, eR - 10.0),
            ]
        # Anatomical S-curve drape: lumbar waist -> gluteal projection -> calf/ankle sweep
        left_edge = [
            (xl0, y_top),
            (env.glute_l - 14.0, env.y_glute),
            (env.hip_l - 12.0, env.y_hip + 26.0),
            (mid_l[0] - env.calf_bulge * 0.35, mid_l[1]),
            hem_pts[0],
        ]
        right_edge = [
            (xr0, y_top),
            (env.abdomen_r + 14.0, env.y_abdomen),
            (env.hip_r + 18.0, env.y_hip + 18.0),
            mid_r,
            hem_pts[-1],
        ]
        body_d = (
            _smooth_open(left_edge)
            + " " + _smooth_open(hem_pts).replace("M", "L", 1)
            + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
            + " Z"
        )
        pleat_cx = xr0 - 18.0
    else:
        # Front or 3/4 view with fluid motion-safe stride/sway/kick hem clearance
        pad = 14.0
        xl0, xr0 = env.waist_l - pad, env.waist_r + pad
        extra_f = spec.flare * 44.0 + motion_energy * 11.0
        ankle_min_x = min(env.far_leg.ankle[0], env.near_leg.ankle[0], env.far_leg.knee[0], env.near_leg.knee[0])
        ankle_max_x = max(env.far_leg.ankle[0], env.near_leg.ankle[0], env.far_leg.knee[0], env.near_leg.knee[0])
        xl1 = min(env.hip_l - 18.0 - extra_f + sway_x, ankle_min_x - 24.0 + sway_x * 0.4)
        xr1 = max(env.hip_r + 18.0 + extra_f + sway_x, ankle_max_x + 24.0 + sway_x * 0.4)
        # Map left/right leg lifts accurately for both front (far=L, near=R) and 3/4 (far=R, near=L)
        if env.view == "three_quarter":
            lift_l = max(0.0, env.near_leg.lift) * 48.0 + max(0.0, -env.kick_phase) * 28.0
            lift_r = max(0.0, env.far_leg.lift) * 48.0 + max(0.0, env.kick_phase) * 32.0
        else:
            lift_l = max(0.0, env.far_leg.lift) * 48.0 + max(0.0, -env.kick_phase) * 28.0
            lift_r = max(0.0, env.near_leg.lift) * 48.0 + max(0.0, env.kick_phase) * 28.0
        eL, eR = y_bot - lift_l, y_bot - lift_r
        hem_ripple = (sway_x * 0.24) + (env.stride * 7.5)
        hemC = (eL + eR) * 0.5 + 22.0 - motion_energy * 3.5

        if is_tiger:
            hem_pts = [
                (xl1, eL - 14.0),
                (_lerp(xl1, xr1, 0.24), eL + 24.0),
                (env.cx_front, hemC - 16.0),
                (_lerp(xl1, xr1, 0.76), eR + 24.0),
                (xr1, eR - 14.0),
            ]
        else:
            hem_pts = [
                (xl1, eL),
                (_lerp(xl1, env.cx_front, 0.5), eL + 22.0 + hem_ripple * 0.45),
                (env.cx_front + sway_x * 0.25, hemC),
                (_lerp(env.cx_front, xr1, 0.5), eR + 22.0 - hem_ripple * 0.45),
                (xr1, eR),
            ]
        if env.view == "three_quarter":
            left_edge = [
                (xl0, y_top),
                (env.glute_l - 12.0, env.y_glute),
                (env.hip_l - 16.0, env.y_hip + 22.0),
                (_lerp(env.hip_l, xl1, 0.6) - env.calf_bulge * 0.25, _lerp(env.y_hip, eL, 0.55)),
                hem_pts[0],
            ]
            right_edge = [
                (xr0, y_top),
                (env.abdomen_r + 12.0, env.y_abdomen),
                (env.hip_r + 16.0, env.y_hip + 16.0),
                (_lerp(env.hip_r, xr1, 0.6), _lerp(env.y_hip, eR, 0.55)),
                hem_pts[-1],
            ]
        else:
            left_edge = [(xl0, y_top), (env.hip_l - 16.0, env.y_hip), (_lerp(env.hip_l, xl1, 0.6), _lerp(env.y_hip, eL, 0.55)), hem_pts[0]]
            right_edge = [(xr0, y_top), (env.hip_r + 16.0, env.y_hip), (_lerp(env.hip_r, xr1, 0.6), _lerp(env.y_hip, eR, 0.55)), hem_pts[-1]]
        body_d = (
            _smooth_open(left_edge)
            + " " + _smooth_open(hem_pts).replace("M", "L", 1)
            + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
            + " Z"
        )
        pleat_cx = env.cx_front

    clip_id = f"{uid}_wdC"
    front_svg += (
        f'<defs><clipPath id="{clip_id}"><path d="{body_d}"/></clipPath></defs>'
        f'<path d="{body_d}" transform="translate(4 8)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
        f'<path d="{body_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_id, xl1, xr1, y_top, y_bot, col, env.view)
        + _render_tension_folds(env, "wrap_drape", clip_id, col, y_bot, spec)
    )

    # Center / front kachcha or nivi pleats
    if spec.pleats > 0:
        n_p = max(2, min(8, spec.pleats))
        span = 34.0 if env.view == "side" else (62.0 if env.view == "three_quarter" else 76.0)
        for i in range(n_p):
            t = (i / max(1, n_p - 1)) - 0.5
            px0 = pleat_cx + t * span * 0.45
            px1 = pleat_cx + t * span * 1.15 + sway_x * 0.65
            pmx = (px0 + px1) * 0.5 + (8.0 if env.view == "side" else t * 14.0) + sway_x * 0.22
            hem_y_t = _lerp(eL, eR, _clamp(t + 0.5, 0.0, 1.0))
            pmy = _lerp(y_top, hem_y_t, 0.52)
            py1 = hem_y_t + (10.0 if abs(t) < 0.25 else -2.0)
            front_svg += (
                f'<path d="M{px0:.1f} {y_top + 14:.1f} Q{pmx:.1f} {pmy:.1f} {px1:.1f} {py1:.1f}" '
                f'fill="none" stroke="{deep}" stroke-width="5.2" opacity=".46" stroke-linecap="round"/>'
                f'<path d="M{px0 + 4:.1f} {y_top + 18:.1f} Q{pmx + 4:.1f} {pmy:.1f} {px1 + 4:.1f} {py1 - 6:.1f}" '
                f'fill="none" stroke="{lt}" stroke-width="2.6" opacity=".42" stroke-linecap="round"/>'
            )

    # Authentic bifurcated kachcha leg tuck for Nauvari Veeragachche (9-yard warrior sari) & Panchakacham (5-tuck dhoti)
    if spec.kachcha_tuck in ("veeragachche", "panchakacham"):
        k_col = spec.contrast_color or trim
        is_veera = (spec.kachcha_tuck == "veeragachche")
        if env.view == "side":
            kx_arch = (xl1 + xr1) * 0.52
            arch_y = _lerp(env.y_hip, y_bot, 0.62 if is_veera else 0.56)
            tuck_pts = [
                (env.waist_r - 12.0, y_top + 16.0),
                (kx_arch + 14.0, arch_y),
                (xl1 + 26.0, y_bot - 14.0),
            ]
            front_svg += (
                f'<path d="M{xl1 + 22:.1f} {y_bot - 6:.1f} Q{kx_arch:.1f} {arch_y - 24:.1f} {xr1 - 18:.1f} {y_bot - 10:.1f}" '
                f'fill="none" stroke="{SHADOW_INK}" stroke-width="6.5" opacity=".42" stroke-linecap="round"/>'
                + _render_border(tuck_pts, "zari_buti", trim=k_col if not is_veera else trim, w=7.5, out_w=14.0)
            )
        else:
            cx_k = env.cx_front
            arch_y = _lerp(env.y_hip, y_bot, 0.42 if is_veera else 0.48)
            # Sculpted twin-leg kachcha drape arches curving around left & right thighs/calves
            arch_l = [(xl0 + 18.0, y_top + 28.0), (_lerp(xl1, cx_k, 0.44), arch_y + 38.0), (cx_k - 6.0, arch_y - 12.0)]
            arch_r = [(xr0 - 18.0, y_top + 28.0), (_lerp(xr1, cx_k, 0.44), arch_y + 38.0), (cx_k + 6.0, arch_y - 12.0)]
            # Lower bifurcated shadow cleft showing split-leg warrior mobility
            cleft_d = (
                f"M{cx_k - 22:.1f} {y_bot + 16:.1f} Q{cx_k:.1f} {arch_y + 68:.1f} {cx_k + 22:.1f} {y_bot + 16:.1f} "
                f"Q{cx_k:.1f} {y_bot + 26:.1f} {cx_k - 22:.1f} {y_bot + 16:.1f} Z"
            )
            front_svg += (
                f'<path d="{cleft_d}" fill="{SHADOW_INK}" opacity=".26" stroke="none"/>'
                f'<path d="{_smooth_open(arch_l)}" fill="none" stroke="{deep}" stroke-width="6.2" opacity=".52" stroke-linecap="round"/>'
                f'<path d="{_smooth_open(arch_r)}" fill="none" stroke="{deep}" stroke-width="6.2" opacity=".52" stroke-linecap="round"/>'
                + _render_border(arch_l, "zari_buti", trim=trim if is_veera else k_col, w=6.8, out_w=12.5)
                + _render_border(arch_r, "zari_buti", trim=trim if is_veera else k_col, w=6.8, out_w=12.5)
            )
            if not is_veera:
                # Panchakacham 5-fold central visiri (ceremonial fan cascade)
                fan_pts = [
                    (cx_k - 28.0, y_top + 16.0),
                    (cx_k - 36.0, _lerp(y_top, y_bot, 0.56)),
                    (cx_k - 42.0, y_bot - 12.0),
                    (cx_k, y_bot + 14.0),
                    (cx_k + 42.0, y_bot - 12.0),
                    (cx_k + 36.0, _lerp(y_top, y_bot, 0.56)),
                    (cx_k + 28.0, y_top + 16.0),
                ]
                fan_d = (
                    f"M{fan_pts[0][0]:.1f} {fan_pts[0][1]:.1f} L{fan_pts[2][0]:.1f} {fan_pts[2][1]:.1f} "
                    f"Q{cx_k:.1f} {y_bot + 24:.1f} {fan_pts[4][0]:.1f} {fan_pts[4][1]:.1f} "
                    f"L{fan_pts[6][0]:.1f} {fan_pts[6][1]:.1f} Z"
                )
                front_svg += f'<path d="{fan_d}" fill="{_mix(col, 1.04)}" stroke="{STROKE_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
                for fi in range(5):
                    ft = (fi / 4.0) - 0.5
                    fx0 = cx_k + ft * 42.0
                    fx1 = cx_k + ft * 72.0
                    front_svg += (
                        f'<path d="M{fx0:.1f} {y_top + 18:.1f} L{fx1:.1f} {y_bot - 4:.1f}" '
                        f'stroke="{deep}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
                    )
                front_svg += _render_border(
                    [(cx_k - 42.0, y_bot - 12.0), (cx_k, y_bot + 14.0), (cx_k + 42.0, y_bot - 12.0)],
                    "zari_buti", trim=k_col, w=8.0, out_w=14.5,
                )

    # Crisp ink outline & gathered waistband
    front_svg += (
        f'<path d="{body_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.2" stroke-linejoin="round"/>'
        + _render_border(hem_pts, spec.border_style, trim=trim, w=12.0, out_w=21.0, contrast=spec.contrast_color)
    )
    # Waistband sash / zari kamarbandh
    wb_pts = [(xl0, y_top + 4.0), ((xl0 + xr0) * 0.5, y_top + 16.0), (xr0, y_top + 4.0)]
    if spec.border_style != "none":
        wb_style = "korvai_temple" if spec.border_style == "korvai_temple" else "zari_buti"
        front_svg += _render_border(wb_pts, wb_style, trim=trim, w=9.5, out_w=17.0, contrast=spec.contrast_color)
    else:
        front_svg += (
            f'<path d="{_smooth_open(wb_pts)}" fill="none" stroke="{STROKE_INK}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="{_smooth_open(wb_pts)}" fill="none" stroke="{dk}" stroke-width="5.5" stroke-linecap="round"/>'
        )

    if spec.pallu:
        pb, pf = _render_pallu(env, spec, col, trim, uid)
        back_svg += pb
        front_svg += pf

    return back_svg, front_svg


def _synth_tunic_top(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Kurta, Royal Angarkha, Sherwani: continuous flowing shoulder-to-hem tunic with flare, side slits, angarkha wrap."""
    y_bot = _length_y(spec.length, spec.slot, spec.family)
    sway_x = env.cloth_sway * 14.0
    dk, deep, lt = _mix(col, 0.72), _mix(col, 0.56), _mix(col, 1.32)
    flare_px = spec.flare * (68.0 if env.view == "front" else (58.0 if env.view == "three_quarter" else 48.0))

    if env.view == "side":
        xl_hem = env.glute_l - 24.0 - flare_px + sway_x
        xr_hem = env.hip_r + 24.0 + flare_px * 0.85 + sway_x * 0.6
        # Full anatomical S-curve side tunic: scapula -> lumbar hollow -> gluteal swell -> hem
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 6.0, env.y_sh),
            (env.scapula_l - 7.0, env.y_scapula),
            (env.lumbar_l - 10.0, env.y_lumbar),
            (env.waist_l - 8.0, env.y_waist),
            (env.glute_l - 14.0, env.y_glute),
            (env.hip_l - 14.0, env.y_hip + 24.0),
            (xl_hem, y_bot),
        ]
        # Front edge: clavicle -> thoracic chest/bust projection -> under-chest drape -> waist -> hip -> hem
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 12.0, env.y_sh),
            (env.chest_apex_r + 9.0, env.y_chest_apex),
            (env.under_chest_r + 12.0, env.y_under_chest),
            (env.waist_r + 10.0, env.y_waist),
            (env.abdomen_r + 12.0, env.y_abdomen),
            (env.hip_r + 15.0, env.y_hip + 20.0),
            (xr_hem, y_bot),
        ]
        hem_pts = [
            (xl_hem, y_bot),
            (_lerp(xl_hem, xr_hem, 0.5), y_bot + 20.0),
            (xr_hem, y_bot - 4.0),
        ]
    elif env.view == "three_quarter":
        xl_hem = env.glute_l - 26.0 - flare_px + sway_x
        xr_hem = env.hip_r + 28.0 + flare_px + sway_x
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 4.0, env.y_sh),
            (env.scapula_l - 4.0, env.y_scapula),
            (env.lumbar_l - 10.0, env.y_lumbar),
            (env.waist_l - 8.0, env.y_waist),
            (env.glute_l - 14.0, env.y_glute),
            (env.hip_l - 18.0, env.y_hip + 20.0),
            (xl_hem, y_bot),
        ]
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 4.0, env.y_sh),
            (env.chest_apex_r + 6.0, env.y_chest_apex),
            (env.under_chest_r + 8.0, env.y_under_chest),
            (env.waist_r + 8.0, env.y_waist),
            (env.abdomen_r + 12.0, env.y_abdomen),
            (env.hip_r + 18.0, env.y_hip + 16.0),
            (xr_hem, y_bot),
        ]
        hem_pts = [
            (xl_hem, y_bot),
            (_lerp(xl_hem, env.cx_front, 0.5), y_bot + 22.0),
            (env.cx_front, y_bot + 28.0),
            (_lerp(env.cx_front, xr_hem, 0.5), y_bot + 22.0),
            (xr_hem, y_bot),
        ]
    else:
        xl_hem = env.hip_l - 28.0 - flare_px + sway_x
        xr_hem = env.hip_r + 28.0 + flare_px + sway_x
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 4.0, env.y_sh),
            (env.chest_l - 6.0, env.y_chest),
            (env.waist_l - 8.0, env.y_waist),
            (env.hip_l - 18.0, env.y_hip),
            (xl_hem, y_bot),
        ]
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 4.0, env.y_sh),
            (env.chest_r + 6.0, env.y_chest),
            (env.waist_r + 8.0, env.y_waist),
            (env.hip_r + 18.0, env.y_hip),
            (xr_hem, y_bot),
        ]
        hem_pts = [
            (xl_hem, y_bot),
            (_lerp(xl_hem, env.cx_front, 0.5), y_bot + 22.0),
            (env.cx_front, y_bot + 28.0),
            (_lerp(env.cx_front, xr_hem, 0.5), y_bot + 22.0),
            (xr_hem, y_bot),
        ]

    body_d = (
        _smooth_open(left_edge)
        + " " + _smooth_open(hem_pts).replace("M", "L", 1)
        + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
        + " Z"
    )
    clip_id = f"{uid}_tuC"

    far_slv, near_slv = _render_sleeves(env, spec, fill_ref, col, trim)
    back_svg = far_slv

    front_svg = (
        f'<defs><clipPath id="{clip_id}"><path d="{body_d}"/></clipPath></defs>'
        f'<path d="{body_d}" transform="translate(4 7)" fill="{SHADOW_INK}" opacity=".16" stroke="none"/>'
        f'<path d="{body_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_id, xl_hem, xr_hem, env.y_neck, y_bot, col, env.view)
        + _render_tension_folds(env, "tunic_top", clip_id, col, y_bot, spec)
    )

    # Flared skirt pleats below waist (e.g. Royal Angarkha / Anarkali)
    if spec.pleats > 0 and y_bot > env.y_waist + 90.0:
        n_p = max(2, min(10, spec.pleats))
        for i in range(n_p):
            t = (i + 0.5) / n_p
            x0 = _lerp(env.waist_l + 10.0, env.waist_r - 10.0, t)
            x1 = _lerp(xl_hem + 16.0, xr_hem - 16.0, t)
            front_svg += (
                f'<path d="M{x0:.1f} {env.y_waist + 10:.1f} Q{(x0 + x1) * 0.5:.1f} {(env.y_waist + y_bot) * 0.52:.1f} {x1:.1f} {y_bot + 8:.1f}" '
                f'fill="none" stroke="{deep}" stroke-width="4.2" opacity=".38" stroke-linecap="round"/>'
            )

    # Side slits (open cleanly at the hip/side!)
    if spec.side_slit > 0.05 and y_bot > env.y_hip + 50.0:
        slit_h = (y_bot - env.y_hip) * spec.side_slit
        y_slit = y_bot - slit_h
        if env.view == "side":
            sx = (xl_hem + xr_hem) * 0.52
            front_svg += (
                f'<path d="M{sx:.1f} {y_slit:.1f} L{sx - 12.0:.1f} {y_bot + 14:.1f} L{sx + 10.0:.1f} {y_bot + 14:.1f} Z" '
                f'fill="{SHADOW_INK}" opacity=".30" stroke="none"/>'
                f'<path d="M{sx:.1f} {y_slit:.1f} L{sx - 8.0:.1f} {y_bot + 12:.1f}" stroke="{STROKE_INK}" stroke-width="5.8" stroke-linecap="round"/>'
            )
        else:
            for sx, sgn in ((xl_hem + 8.0, 1.0), (xr_hem - 8.0, -1.0)):
                front_svg += (
                    f'<path d="M{sx + sgn * 4:.1f} {y_slit:.1f} L{sx:.1f} {y_bot - 4:.1f}" '
                    f'stroke="{STROKE_INK}" stroke-width="5.8" opacity=".68" stroke-linecap="round"/>'
                )

    # Diagonal Royal Angarkha chest wrap-over + gold dori tie-tassels
    if spec.overlap == "angarkha":
        if env.view == "side":
            ang_pts = [(env.neck_r - 12.0, env.y_neck + 24.0), (env.chest_r - 14.0, env.y_chest + 36.0), (env.waist_r - 22.0, env.y_waist - 8.0)]
            knot_x, knot_y = env.waist_r - 22.0, env.y_waist - 8.0
        else:
            ang_pts = [(env.neck_l + 8.0, env.y_neck + 16.0), (env.cx_front + 18.0, env.y_chest + 24.0), (env.waist_r - 14.0, env.y_waist - 8.0)]
            knot_x, knot_y = env.waist_r - 14.0, env.y_waist - 8.0
        front_svg += (
            _render_border(ang_pts, "zari_buti", trim=trim, w=8.5, out_w=15.0)
            # Decorative gold dori tie + hanging tassels
            + f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="8.5" fill="{trim}" stroke="{STROKE_INK}" stroke-width="4.2"/>'
            + f'<path d="M{knot_x:.1f} {knot_y + 6:.1f} Q{knot_x - 10:.1f} {knot_y + 42:.1f} {knot_x - 14:.1f} {knot_y + 68:.1f} '
            + f'M{knot_x:.1f} {knot_y + 6:.1f} Q{knot_x + 12:.1f} {knot_y + 38:.1f} {knot_x + 14:.1f} {knot_y + 62:.1f}" '
            + f'fill="none" stroke="{trim}" stroke-width="5.2" stroke-linecap="round"/>'
            + f'<circle cx="{knot_x - 14:.1f}" cy="{knot_y + 72:.1f}" r="6.0" fill="{RED}" stroke="{STROKE_INK}" stroke-width="3.0"/>'
            + f'<circle cx="{knot_x + 14:.1f}" cy="{knot_y + 66:.1f}" r="6.0" fill="{RED}" stroke="{STROKE_INK}" stroke-width="3.0"/>'
        )
        # Royal kamarbandh waist sash
        wb_pts = [(env.waist_l - 8.0, env.y_waist), ((env.waist_l + env.waist_r) * 0.5, env.y_waist + 14.0), (env.waist_r + 8.0, env.y_waist)]
        front_svg += _render_border(wb_pts, "zari_buti", trim=trim, w=11.0, out_w=19.0)

    # Optional crossed warrior channavira chest harness (e.g. kshatriya_angarkha)
    channa_svg = _render_channavira(env, trim=trim, accent=spec.tie_color or "#7c1d28") if spec.channavira else ""

    # Crisp outline, hem border, collar, and near sleeve
    front_svg += (
        f'<path d="{body_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.2" stroke-linejoin="round"/>'
        + _render_border(hem_pts, spec.border_style, trim=trim, w=12.0, out_w=21.0, contrast=spec.contrast_color)
        + channa_svg
        + _render_collar(env, spec, col, trim)
        + near_slv
    )

    if spec.pallu:
        pb, pf = _render_pallu(env, spec, col, trim, uid)
        back_svg += pb
        front_svg += pf

    return back_svg, front_svg


def _synth_fitted_top_parts(
    env: BodyEnvelope,
    spec: GarmentSpec,
    fill_ref: str,
    col: str,
    trim: str,
    uid: str,
) -> Tuple[str, str, str]:
    """T-shirt, Shirt, Uniform, Choli Blouse: returns `(far_sleeve_svg, torso_svg, near_sleeve_svg)`."""
    y_bot = _length_y(spec.length, spec.slot, spec.family)
    is_blouse = (spec.length == "waist")
    dk = _mix(col, 0.72)

    if env.view == "side":
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 4.0, env.y_sh),
            (env.scapula_l - 5.0, env.y_scapula),
            (env.chest_l - 3.0, env.y_chest + 18.0),
        ]
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 6.0, env.y_sh),
            (env.chest_apex_r + 6.0, env.y_chest_apex),
            (env.under_chest_r + 5.0, env.y_under_chest),
        ]
        if is_blouse:
            xl_b = env.lumbar_l - 8.0
            xr_b = env.under_chest_r + (6.0 if env.gender == "female" else 4.0)
            left_edge.append((xl_b, y_bot))
            right_edge.append((xr_b, y_bot))
        else:
            xl_b, xr_b = env.glute_l - 6.0, env.abdomen_r + 6.0
            left_edge.extend([(env.lumbar_l - 5.0, env.y_lumbar), (env.waist_l - 4.0, env.y_waist), (xl_b, y_bot)])
            right_edge.extend([(env.waist_r + 5.0, env.y_waist), (xr_b, y_bot)])
        hem_pts = [(xl_b, y_bot), ((xl_b + xr_b) * 0.5, y_bot + 12.0), (xr_b, y_bot)]
    elif env.view == "three_quarter":
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 2.0, env.y_sh),
            (env.scapula_l - 2.0, env.y_scapula),
            (env.chest_l - 2.0, env.y_chest + 16.0),
        ]
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 2.0, env.y_sh),
            (env.chest_apex_r + 4.0, env.y_chest_apex),
            (env.under_chest_r + 4.0, env.y_under_chest),
        ]
        if is_blouse:
            xl_b, xr_b = env.lumbar_l - 4.0, env.under_chest_r + 2.0
            left_edge.append((xl_b, y_bot))
            right_edge.append((xr_b, y_bot))
        else:
            xl_b, xr_b = env.glute_l - 6.0, env.abdomen_r + 6.0
            left_edge.extend([(env.lumbar_l - 4.0, env.y_lumbar), (env.waist_l - 4.0, env.y_waist), (xl_b, y_bot)])
            right_edge.extend([(env.waist_r + 4.0, env.y_waist), (xr_b, y_bot)])
        hem_pts = [(xl_b, y_bot), (env.cx_front, y_bot + 14.0), (xr_b, y_bot)]
    else:
        left_edge = [
            (env.neck_l, env.y_neck),
            (env.sh_l - 2.0, env.y_sh),
            (env.chest_l - 2.0, env.y_chest),
        ]
        right_edge = [
            (env.neck_r, env.y_neck),
            (env.sh_r + 2.0, env.y_sh),
            (env.chest_r + 2.0, env.y_chest),
        ]
        if is_blouse:
            xl_b, xr_b = env.waist_l - 2.0, env.waist_r + 2.0
            left_edge.append((xl_b, y_bot))
            right_edge.append((xr_b, y_bot))
        else:
            xl_b, xr_b = env.hip_l - 6.0, env.hip_r + 6.0
            left_edge.extend([(env.waist_l - 4.0, env.y_waist), (xl_b, y_bot)])
            right_edge.extend([(env.waist_r + 4.0, env.y_waist), (xr_b, y_bot)])
        hem_pts = [(xl_b, y_bot), (env.cx_front, y_bot + 14.0), (xr_b, y_bot)]

    body_d = (
        _smooth_open(left_edge)
        + " " + _smooth_open(hem_pts).replace("M", "L", 1)
        + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
        + " Z"
    )
    clip_id = f"{uid}_ftC"
    far_slv, near_slv = _render_sleeves(env, spec, fill_ref, col, trim)

    front_svg = (
        f'<defs><clipPath id="{clip_id}"><path d="{body_d}"/></clipPath></defs>'
        f'<path d="{body_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_id, xl_b, xr_b, env.y_neck, y_bot, col, env.view)
        + _render_tension_folds(env, "fitted_top", clip_id, col, y_bot, spec)
        + f'<path d="{body_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        + _render_border(hem_pts, spec.border_style, trim=trim, w=9.5, out_w=16.5)
        + _render_collar(env, spec, col, trim)
    )
    # Pocket accent for uniform/shirt
    if spec.collar == "collar_tie" and env.view != "side":
        px = env.cx_front - 58.0
        front_svg += (
            f'<rect x="{px:.1f}" y="1038" width="38" height="42" rx="6" fill="{dk}" opacity=".22" stroke="{STROKE_INK}" stroke-width="4.2"/>'
        )

    return far_slv, front_svg, near_slv


def _synth_fitted_top(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """T-shirt, Shirt, Uniform, Choli Blouse: form-fitting torso contour matching gender & view."""
    far_slv, torso_svg, near_slv = _synth_fitted_top_parts(env, spec, fill_ref, col, trim, uid)
    return far_slv, torso_svg + near_slv


def _is_sari_spec(spec: GarmentSpec) -> bool:
    """Return True when `spec` is a sari or ghagra-choli requiring a fitted matching choli/blouse."""
    nm = (spec.name or "").strip().lower()
    if nm in (
        "sari",
        "royal_sari",
        "nauvari_veeragachche",
        "banarasi_brocade_sari",
        "kanchipuram_temple_sari",
        "apsara_ghagra_choli",
    ):
        return True
    return (
        spec.slot == "lower"
        and spec.family in ("wrap_drape", "flared_skirt")
        and spec.pallu
        and ("sari" in nm or "veeragachche" in nm or "choli" in nm)
    )


def _make_sari_choli_spec(spec: GarmentSpec, col: str, trim: str) -> GarmentSpec:
    """Synthesize a fitted matching choli/blouse with short sleeves and zari sleeve border."""
    nm = (spec.name or "").strip().lower()
    if nm == "kanchipuram_temple_sari" and spec.contrast_color:
        choli_col = spec.contrast_color
    elif nm == "apsara_ghagra_choli" and spec.contrast_color:
        choli_col = _mix(spec.contrast_color, 0.88)
    else:
        choli_col = _mix(col, 0.86)
    return GarmentSpec(
        name=f"{spec.name}_choli",
        slot="upper",
        family="fitted_top",
        length="waist",
        collar="scoop",
        sleeve="short",
        border_style="zari_buti",
        color=choli_col,
        trim=trim,
        pattern="brocade" if nm in ("banarasi_brocade_sari", "apsara_ghagra_choli") else None,
        description=f"Auto-matched fitted choli blouse with zari sleeve border for {spec.name}",
    )


def _synth_trouser_leg(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Trousers, Pyjama, Shorts, Salwar: hip yoke + articulated twin leg tubes following stride IK."""
    y_top = env.y_waist + 8.0
    y_bot = _length_y(spec.length, spec.slot, spec.family)
    dk = _mix(col, 0.76)
    is_salwar = (spec.flare >= 0.35 and spec.pleats > 0)

    def _leg_tube(leg: LegJoints, is_far: bool) -> str:
        H, K, A = leg.hip, leg.knee, leg.ankle
        # Clip length to y_bot
        total_dy = max(1.0, A[1] - H[1])
        frac = _clamp((y_bot - H[1]) / total_dy, 0.28, 1.0)
        pts: List[Tuple[float, float]] = []
        ws: List[float] = []
        asym_l: List[float] = []
        asym_r: List[float] = []
        steps = 10 if env.view in ("side", "three_quarter") else 8
        base_w = (96.0 if env.gender == "male" else 92.0) * env.build
        flare_m = 1.0 + spec.flare * 0.72
        c_thigh = ((H[0] + K[0]) * 0.5 + env.thigh_bulge, (H[1] + K[1]) * 0.5 + 6.0)
        c_shin = ((K[0] + A[0]) * 0.5 - env.calf_bulge, (K[1] + A[1]) * 0.5 - 12.0)
        for i in range(steps + 1):
            u = (i / steps) * frac
            if u <= 0.52:
                t = u / 0.52
                if env.view in ("side", "three_quarter"):
                    x, y = _qpt(H, c_thigh, K, t)
                    al = env.thigh_bulge * 0.35 * math.sin(t * math.pi)
                    ar = (1.0 - t) * env.calf_bulge * 0.35
                else:
                    x, y = _lerp(H[0], K[0], t), _lerp(H[1], K[1], t)
                    al, ar = 0.0, 0.0
                w = base_w * _lerp(1.12, 0.88, t) * (flare_m if not is_salwar else _lerp(1.38, 1.48, t))
            else:
                t = (u - 0.52) / 0.48
                if env.view in ("side", "three_quarter"):
                    x, y = _qpt(K, c_shin, A, t)
                    calf_wave = math.sin(math.pow(max(0.0, t), 0.78) * math.pi)
                    al = 0.0
                    ar = env.calf_bulge * (0.78 if not is_salwar else 0.42) * calf_wave
                else:
                    x, y = _lerp(K[0], A[0], t), _lerp(K[1], A[1], t)
                    al, ar = 0.0, 0.0
                if is_salwar:
                    # Billowing salwar tapers neatly into a zari ankle cuff
                    w = base_w * _lerp(1.42, 0.68, t)
                else:
                    w = base_w * _lerp(0.88, 0.72 if env.view in ("side", "three_quarter") else 0.74, t) * flare_m
            pts.append((x, y))
            ws.append(w)
            asym_l.append(al)
            asym_r.append(ar)

        # In downward chains (dy > 0), L_e is right (+x, front) and R_e is left (-x, back/calf)
        if env.view in ("side", "three_quarter"):
            poly_d, L_e, R_e = _ribbon_poly(pts, ws, asym_left=asym_l, asym_right=asym_r)
        else:
            poly_d, L_e, R_e = _ribbon_poly(pts, ws)
        c_u = _mix(col, 0.84) if is_far else col
        fill_u = c_u if (is_far or not fill_ref.startswith("url(")) else fill_ref
        cd = _mix(c_u, 0.70)
        cuff_bdr = _render_border([L_e[-1], R_e[-1]], spec.border_style, trim=trim, w=8.5, out_w=15.0)
        extra_folds = ""
        if env.view in ("side", "three_quarter") and len(R_e) >= 5:
            extra_folds += (
                f'<path d="{_smooth_open(R_e[1:-1])}" fill="none" stroke="{SHADOW_INK}" '
                f'stroke-width="{6.8 if not is_far else 5.0:.1f}" opacity=".24" stroke-linecap="round"/>'
            )
            if frac > 0.58:
                ki = max(1, min(len(pts) - 2, int(round(steps * 0.52 / frac))))
                kx_b, ky_b = R_e[ki]
                kx_c, ky_c = pts[ki]
                extra_folds += (
                    f'<path d="M{kx_b + 6:.1f} {ky_b - 6:.1f} Q{(kx_b + kx_c) * 0.55:.1f} {ky_b + 4:.1f} {kx_c + 8:.1f} {ky_c - 2:.1f}" '
                    f'fill="none" stroke="{WARM_SHADOW}" stroke-width="3.4" opacity=".32" stroke-linecap="round"/>'
                    f'<path d="M{kx_b + 8:.1f} {ky_b + 10:.1f} Q{(kx_b + kx_c) * 0.52:.1f} {ky_b + 18:.1f} {kx_c + 2:.1f} {ky_c + 12:.1f}" '
                    f'fill="none" stroke="{SHADOW_INK}" stroke-width="2.6" opacity=".24" stroke-linecap="round"/>'
                )
        return (
            f'<path d="{poly_d}" fill="{fill_u}" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
            f'<path d="{_smooth_open(pts[1:-1])}" fill="none" stroke="{cd}" stroke-width="4.5" opacity=".42" stroke-linecap="round"/>'
            + extra_folds
            + cuff_bdr
        )

    far_svg = _leg_tube(env.far_leg, is_far=(env.view != "front"))
    near_svg = _leg_tube(env.near_leg, is_far=False)

    # Hip yoke joining both legs cleanly at waist/hips (with gluteal S-curve in side & 3/4)
    xl0, xr0 = env.waist_l - 8.0, env.waist_r + 8.0
    if env.view in ("side", "three_quarter"):
        xl1 = env.glute_l - (4.0 if env.view == "side" else 10.0)
        xr1 = env.abdomen_r + (6.0 if env.view == "side" else 10.0)
        yoke_d = (
            f"M{xl0:.1f} {y_top:.1f} L{xr0:.1f} {y_top:.1f} "
            f"C{xr1 + 6:.1f} {env.y_abdomen - 10:.1f} {xr1 + 4:.1f} {env.y_hip + 14:.1f} {xr1 - 4:.1f} {env.y_hip + 54:.1f} "
            f"Q{(xl1 + xr1) * 0.5:.1f} {env.y_hip + 76:.1f} {xl1 + 14:.1f} {env.y_hip + 52:.1f} "
            f"C{xl1 - 4:.1f} {env.y_glute + 18:.1f} {xl1 - 4:.1f} {env.y_glute - 18:.1f} {xl0:.1f} {y_top:.1f} Z"
        )
    else:
        xl1, xr1 = env.hip_l - 12.0, env.hip_r + 12.0
        yoke_d = (
            f"M{xl0:.1f} {y_top:.1f} L{xr0:.1f} {y_top:.1f} "
            f"Q{xr1 + 6:.1f} {env.y_hip:.1f} {xr1:.1f} {env.y_hip + 52:.1f} "
            f"Q{(xl1 + xr1) * 0.5:.1f} {env.y_hip + 78:.1f} {xl1:.1f} {env.y_hip + 52:.1f} "
            f"Q{xl1 - 6:.1f} {env.y_hip:.1f} {xl0:.1f} {y_top:.1f} Z"
        )
    yoke_folds = ""
    if env.view in ("side", "three_quarter"):
        yoke_folds = (
            f'<path d="M{xl0 + 18:.1f} {y_top + 20:.1f} Q{xl1 + 14:.1f} {env.y_glute + 4:.1f} {xl1 + 24:.1f} {env.y_hip + 38:.1f}" '
            f'fill="none" stroke="{WARM_SHADOW}" stroke-width="3.6" opacity=".28" stroke-linecap="round"/>'
            f'<path d="M{(xl0 + xr0) * 0.55:.1f} {y_top + 22:.1f} Q{(xl1 + xr1) * 0.56:.1f} {env.y_glute + 14:.1f} {(xl1 + xr1) * 0.52:.1f} {env.y_hip + 46:.1f}" '
            f'fill="none" stroke="{SHADOW_INK}" stroke-width="3.2" opacity=".24" stroke-linecap="round"/>'
        )
    yoke = (
        f'<path d="{yoke_d}" fill="{fill_ref}" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        f'<path d="M{xl0:.1f} {y_top + 14:.1f} Q{(xl0 + xr0) * 0.5:.1f} {y_top + 22:.1f} {xr0:.1f} {y_top + 14:.1f}" '
        f'fill="none" stroke="{dk}" stroke-width="6.5" opacity=".68"/>'
        + yoke_folds
    )
    if env.view == "front":
        return "", far_svg + near_svg + yoke
    return far_svg, near_svg + yoke


def _synth_flared_skirt(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Skirt, Royal Lehenga: fitted waistband, dramatic A-line flare, radial pleats, rich temple/zari hem."""
    y_top = env.y_waist + 4.0
    y_bot = _length_y(spec.length, spec.slot, spec.family)
    sway_x = env.cloth_sway * 18.0
    dk, deep, lt = _mix(col, 0.72), _mix(col, 0.56), _mix(col, 1.32)

    motion_e = _clamp(abs(env.cloth_sway) * 0.5 + abs(env.stride) * 0.7 + abs(env.kick_phase) * 0.85, 0.0, 2.2)
    flare_w = 42.0 + spec.flare * (128.0 if env.view == "front" else (110.0 if env.view == "three_quarter" else 95.0)) + motion_e * 12.0
    xl0, xr0 = env.waist_l - 8.0, env.waist_r + 8.0
    ankle_min_x = min(env.far_leg.ankle[0], env.near_leg.ankle[0])
    ankle_max_x = max(env.far_leg.ankle[0], env.near_leg.ankle[0])
    xl1 = min(env.hip_l - flare_w + sway_x, ankle_min_x - 28.0 + sway_x * 0.5)
    xr1 = max(env.hip_r + flare_w + sway_x * 0.7, ankle_max_x + 28.0 + sway_x * 0.5)
    lift_l = max(0.0, env.far_leg.lift if env.view == "front" else env.near_leg.lift) * 34.0 + max(0.0, -env.kick_phase) * 22.0
    lift_r = max(0.0, env.near_leg.lift if env.view == "front" else env.far_leg.lift) * 34.0 + max(0.0, env.kick_phase) * 26.0
    eL_sk, eR_sk = y_bot - lift_l, y_bot - lift_r

    # Scalloped wavy hem matching pleats + fluid motion phase
    n_sc = max(4, spec.pleats)
    wave_phase = env.cloth_sway * 0.45 + env.stride * 0.55 + env.kick_phase * 0.65
    hem_pts: List[Tuple[float, float]] = []
    for i in range(n_sc + 1):
        t = i / n_sc
        hx = _lerp(xl1, xr1, t)
        base_y = _lerp(eL_sk, eR_sk, t)
        wave = math.sin(t * math.pi * n_sc + wave_phase) * (10.0 + motion_e * 2.5) + math.sin(t * math.pi) * 24.0
        hem_pts.append((hx, base_y + wave))

    if env.view in ("side", "three_quarter"):
        left_edge = [
            (xl0, y_top),
            (env.glute_l - 16.0, env.y_glute),
            (env.hip_l - 22.0, env.y_hip + 24.0),
            (_lerp(env.glute_l, xl1, 0.58), _lerp(env.y_hip, y_bot, 0.55)),
            hem_pts[0],
        ]
        right_edge = [
            (xr0, y_top),
            (env.abdomen_r + 14.0, env.y_abdomen),
            (env.hip_r + 20.0, env.y_hip + 18.0),
            (_lerp(env.hip_r, xr1, 0.58), _lerp(env.y_hip, y_bot, 0.55)),
            hem_pts[-1],
        ]
    else:
        left_edge = [(xl0, y_top), (env.hip_l - 18.0, env.y_hip), (_lerp(env.hip_l, xl1, 0.58), _lerp(env.y_hip, y_bot, 0.55)), hem_pts[0]]
        right_edge = [(xr0, y_top), (env.hip_r + 18.0, env.y_hip), (_lerp(env.hip_r, xr1, 0.58), _lerp(env.y_hip, y_bot, 0.55)), hem_pts[-1]]
    body_d = (
        _smooth_open(left_edge)
        + " " + _smooth_open(hem_pts).replace("M", "L", 1)
        + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
        + " Z"
    )
    clip_id = f"{uid}_skC"

    # Back hem inner lining shadow (adds 3D bell-skirt depth!)
    back_svg = (
        f'<path d="M{xl1 + 12:.1f} {y_bot + 4:.1f} Q{(xl1 + xr1) * 0.5:.1f} {y_bot - 22:.1f} {xr1 - 12:.1f} {y_bot + 4:.1f} '
        f'Q{(xl1 + xr1) * 0.5:.1f} {y_bot + 38:.1f} {xl1 + 12:.1f} {y_bot + 4:.1f} Z" '
        f'fill="{deep}" stroke="{STROKE_INK}" stroke-width="5.5"/>'
    )

    front_svg = (
        f'<defs><clipPath id="{clip_id}"><path d="{body_d}"/></clipPath></defs>'
        f'<path d="{body_d}" transform="translate(5 9)" fill="{SHADOW_INK}" opacity=".20" stroke="none"/>'
        f'<path d="{body_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_id, xl1, xr1, y_top, y_bot, col, env.view)
        + _render_tension_folds(env, "flared_skirt", clip_id, col, y_bot, spec)
    )

    # Radial vertical pleats fanning smoothly from waist to scalloped hem
    if spec.pleats > 0:
        for i in range(1, n_sc):
            t = i / n_sc
            px0 = _lerp(xl0 + 12.0, xr0 - 12.0, t)
            px1, py1 = hem_pts[i]
            front_svg += (
                f'<path d="M{px0:.1f} {y_top + 14:.1f} Q{_lerp(px0, px1, 0.45):.1f} {_lerp(y_top, py1, 0.48):.1f} {px1:.1f} {py1 - 6:.1f}" '
                f'fill="none" stroke="{deep}" stroke-width="4.6" opacity=".46" stroke-linecap="round"/>'
                f'<path d="M{px0 + 5:.1f} {y_top + 18:.1f} Q{_lerp(px0, px1, 0.45) + 5:.1f} {_lerp(y_top, py1, 0.48):.1f} {px1 + 5:.1f} {py1 - 10:.1f}" '
                f'fill="none" stroke="{lt}" stroke-width="2.6" opacity=".38" stroke-linecap="round"/>'
            )

    wb_pts = [(xl0, y_top + 4.0), ((xl0 + xr0) * 0.5, y_top + 16.0), (xr0, y_top + 4.0)]
    front_svg += (
        f'<path d="{body_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.2" stroke-linejoin="round"/>'
        + _render_border(hem_pts, spec.border_style, trim=trim, w=14.0, out_w=24.0)
        + _render_border(wb_pts, "zari_buti" if spec.border_style != "none" else "plain", trim=trim, w=10.0, out_w=18.0)
    )

    if spec.pallu:
        pb, pf = _render_pallu(env, spec, col, trim, uid)
        back_svg += pb
        front_svg += pf

    return back_svg, front_svg


def _synth_shawl_stole(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Shawl, Angavastra / Uttariya: flowing S-curve shoulder drape with billowing trailing ribbons."""
    sway = env.pallu_sway * 20.0 + env.cloth_sway * 12.0
    dk = _mix(col, 0.72)
    lt = _mix(col, 1.30)
    y_end = _length_y(spec.length, spec.slot, spec.family)
    bdr = spec.border_style if spec.border_style != "none" else "zari_buti"

    if env.view == "side":
        # Trailing ribbon behind back + graceful S-curved uttariya over near shoulder & chest
        b_pts = [
            (env.sh_l + 20.0, env.y_sh - 14.0),
            (env.sh_l - 38.0 + sway * 0.45, 1150.0),
            (env.sh_l - 86.0 + sway * 0.90, _lerp(1150.0, y_end, 0.55)),
            (env.sh_l - 116.0 + sway * 1.25, y_end + 18.0),
        ]
        b_d, bL, bR = _ribbon_poly(b_pts, [48.0, 66.0, 78.0, 88.0])
        back_svg = (
            f'<path d="{b_d}" transform="translate(5 8)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
            f'<path d="{b_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
            + _render_border([bL[-1], bR[-1]], bdr, trim=trim, w=10.5, out_w=18.5)
        )
        f_pts = [
            (env.sh_l + 24.0, env.y_sh - 16.0),
            (env.chest_apex_r - 24.0, env.y_chest_apex + 14.0),
            (env.under_chest_r + 4.0, env.y_under_chest + 32.0),
            (env.waist_r + 14.0, env.y_waist + 28.0),
            (env.abdomen_r + 16.0 + sway * 0.50, min(y_end, 1445.0)),
        ]
        f_d, fL, fR = _ribbon_poly(f_pts, [46.0, 64.0, 66.0, 68.0, 72.0])
        front_svg = (
            f'<path d="{f_d}" transform="translate(4 6)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
            f'<path d="{f_d}" fill="{fill_ref}" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
            f'<path d="{_smooth_open(f_pts)}" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".44"/>'
            f'<path d="{_smooth_open(fL[1:])}" fill="none" stroke="{WARM_SHADOW}" stroke-width="4.8" opacity=".30" stroke-linecap="round"/>'
            + _render_border(fR, bdr, trim=trim, w=8.0, out_w=14.5)
            + _render_border([fL[-1], fR[-1]], bdr, trim=trim, w=10.0, out_w=18.0)
        )
        return back_svg, front_svg

    # Front or 3/4 view: classic mythological uttariya sweeping over left shoulder & dipping gracefully across waist/elbow
    loop_back_l = [
        (env.sh_l + 18.0, env.y_sh - 10.0),
        (env.sh_l - 48.0 + sway * 0.45, 1190.0),
        (env.sh_l - 72.0 + sway * 0.90, y_end),
    ]
    loop_back_r = [
        (env.sh_r - 12.0, env.y_chest + 36.0),
        (env.sh_r + 44.0 + sway * 0.45, 1235.0),
        (env.sh_r + 62.0 + sway * 0.85, y_end - 12.0),
    ]
    bl_d, blL, blR = _ribbon_poly(loop_back_l, [44.0, 62.0, 74.0])
    br_d, brL, brR = _ribbon_poly(loop_back_r, [42.0, 58.0, 70.0])
    back_svg = (
        f'<path d="{bl_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + _render_border([blL[-1], blR[-1]], bdr, trim=trim, w=9.5, out_w=17.0)
        + f'<path d="{br_d}" fill="{dk}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + _render_border([brL[-1], brR[-1]], bdr, trim=trim, w=9.0, out_w=16.5)
    )
    chest_pts = [
        (env.sh_l + 22.0, env.y_sh - 6.0),
        (env.cx_front - 14.0, 1138.0),
        (env.waist_r + 12.0, 1195.0),
        (env.sh_r + 16.0, env.y_chest + 42.0),
    ]
    c_d, cL, cR = _ribbon_poly(chest_pts, [48.0, 66.0, 62.0, 46.0])
    front_svg = (
        f'<path d="{c_d}" fill="{fill_ref}" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
        f'<path d="{_smooth_open(chest_pts)}" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".44"/>'
        + _render_border(cL, bdr, trim=trim, w=8.2, out_w=15.0)
    )
    return back_svg, front_svg


def _resolve_armor_style(spec: GarmentSpec) -> str:
    if spec.armor_style:
        return spec.armor_style
    nm = (spec.name or "").lower()
    if "surya_divya" in nm:
        return "surya_divya"
    if "varman" in nm or "lamellar" in nm:
        return "varman_lamellar"
    if "charma" in nm:
        return "charma_cuirass"
    if "asura_spiked" in nm:
        return "asura_spiked"
    if "devi" in nm or "shakti" in nm:
        return "devi_shakti"
    if "sainik" in nm or "scale_mail" in nm:
        return "sainik_scale"
    if "asura" in nm or "raktabija" in nm:
        return "asura"
    if "deva" in nm or "kavacha" in nm or "surya" in nm:
        return "deva"
    return "classic"


def _render_pauldrons(
    env: BodyEnvelope,
    spec: GarmentSpec,
    col: str,
    trim: str,
    style: str,
) -> Tuple[str, str]:
    """Synthesize anatomically fitted layered shoulder pauldrons across Front, 3/4, and Side.
    Returns `(far_pauldron_svg, near_pauldron_svg)`."""
    if spec.sleeve == "none":
        return "", ""

    is_asura = style in ("asura", "asura_spiked")
    is_spiked = (style == "asura_spiked")
    is_deva = style in ("deva", "surya_divya")
    is_surya = (style == "surya_divya")
    is_charma = (style == "charma_cuirass")
    is_devi = (style == "devi_shakti")
    is_sainik = (style == "sainik_scale")
    iron = "#5a3948" if is_spiked else ("#4f5468" if is_asura else ("#9c6b1c" if is_deva else ("#6b4228" if is_charma else "#5a5e70")))
    iron_hi = "#c99662" if is_spiked else ("#8f9ab0" if is_asura else (GOLD_L if is_deva else "#d9b478"))
    hi = "#f0c97a" if is_spiked else ("#e3b868" if is_asura else (GOLD_L if (is_deva or is_devi) else "#ebd088"))

    far_svg, near_svg = "", ""
    for arm in (env.far_arm, env.near_arm):
        S, E = arm.shoulder, arm.elbow
        base_r = (48.0 if env.gender == "male" else 42.0) * env.build * (0.90 if arm.is_far else 1.0)
        c_use = _mix(col, 0.80) if arm.is_far else col
        c_dk = _mix(c_use, 0.68)
        c_lt = _mix(c_use, 1.18)

        # Direction vector from shoulder toward elbow for bicep guard cuff
        dx, dy = E[0] - S[0], E[1] - S[1]
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        # Outward flare direction for pauldron cap
        out_x = (-1.0 if arm.side_sign < 0 else 1.0) if env.view != "side" else (-0.45 if not arm.is_far else 0.55)

        pld = ""
        # 1. Under-pauldron armored bicep cuff hugging upper arm
        c0 = (S[0] + ux * 36.0, S[1] + uy * 36.0)
        c1 = (S[0] + ux * 88.0, S[1] + uy * 88.0)
        cuff_d, _, _ = _ribbon_poly([c0, c1], [base_r * 1.48, base_r * 1.32])
        pld += (
            f'<path d="{cuff_d}" fill="{c_dk}" stroke="{STROKE_INK}" stroke-width="6.0" stroke-linejoin="round"/>'
            f'<path d="M{c1[0] - base_r * 0.52:.1f} {c1[1] - 4:.1f} Q{c1[0]:.1f} {c1[1] + 8:.1f} {c1[0] + base_r * 0.52:.1f} {c1[1] - 4:.1f}" '
            f'fill="none" stroke="{trim}" stroke-width="5.2" stroke-linecap="round"/>'
        )

        # 2. Asura / Surya / Devi specialty pauldron crests & spikes
        if is_asura:
            sp_bx = S[0] + out_x * (base_r * 0.55)
            sp_by = S[1] - base_r * 0.52
            if env.view == "side":
                tip_x = S[0] - (42.0 if not arm.is_far else -30.0)
                tip_y = S[1] - base_r * 1.82
            else:
                tip_x = S[0] + out_x * (base_r * 1.56)
                tip_y = S[1] - base_r * 1.54
            pld += (
                f'<path d="M{sp_bx - 14:.1f} {sp_by + 10:.1f} L{tip_x:.1f} {tip_y:.1f} L{sp_bx + 16:.1f} {sp_by + 16:.1f} Z" '
                f'fill="{iron}" stroke="{STROKE_INK}" stroke-width="5.6" stroke-linejoin="round"/>'
                f'<path d="M{sp_bx - 4:.1f} {sp_by + 8:.1f} L{tip_x:.1f} {tip_y + 4:.1f}" '
                f'fill="none" stroke="{iron_hi}" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>'
            )
            if is_spiked:
                # Secondary curved plum-bronze demon shoulder horn + lower blade spike
                sp2_x = S[0] + out_x * (base_r * 0.82)
                sp2_y = S[1] + 6.0
                t2_x = S[0] + out_x * (base_r * 1.82)
                t2_y = S[1] - base_r * 0.56
                pld += (
                    f'<path d="M{sp2_x - 10:.1f} {sp2_y - 6:.1f} Q{(sp2_x + t2_x) * 0.5:.1f} {t2_y + 6:.1f} {t2_x:.1f} {t2_y:.1f} '
                    f'L{sp2_x + 8:.1f} {sp2_y + 14:.1f} Z" fill="{trim}" stroke="{STROKE_INK}" stroke-width="4.8" stroke-linejoin="round"/>'
                )
        elif is_surya:
            # Karna Surya sun-ray shoulder crest
            for r_ang in (-48, -18, 12):
                rad = math.radians(r_ang if out_x >= 0 else (180 - r_ang))
                rx0, ry0 = S[0] + math.cos(rad) * (base_r * 0.68), S[1] - 12.0 + math.sin(rad) * (base_r * 0.52)
                rx1, ry1 = S[0] + math.cos(rad) * (base_r * 1.48), S[1] - 14.0 + math.sin(rad) * (base_r * 1.24)
                pld += (
                    f'<path d="M{rx0:.1f} {ry0:.1f} L{rx1:.1f} {ry1:.1f}" '
                    f'stroke="{STROKE_INK}" stroke-width="7.2" stroke-linecap="round"/>'
                    f'<path d="M{rx0:.1f} {ry0:.1f} L{rx1:.1f} {ry1:.1f}" '
                    f'stroke="{GOLD_L}" stroke-width="3.6" stroke-linecap="round"/>'
                )
        elif is_devi:
            # Graceful winged-lotus filigree shoulder crest for Devi Shakti corselet
            wx = S[0] + out_x * (base_r * 1.16)
            wy = S[1] - 18.0
            pld += (
                f'<path d="M{S[0]:.1f} {S[1] - 14:.1f} Q{wx:.1f} {wy - 22:.1f} {wx + out_x * 16:.1f} {wy + 4:.1f} '
                f'Q{S[0] + out_x * base_r * 0.5:.1f} {S[1] + 6:.1f} {S[0]:.1f} {S[1] - 14:.1f} Z" '
                f'fill="{trim}" stroke="{STROKE_INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            )

        # 3. Three overlapping sculpted curved pauldron lames (bottom to top for proper overlap)
        for tier in (2, 1, 0):
            ty = S[1] - 8.0 + tier * 24.0
            tx = S[0] + out_x * (8.0 - tier * 2.0)
            rx = base_r * (1.22 - tier * 0.11)
            ry_top = 28.0 - tier * 3.5
            ry_bot = 18.0 - tier * 2.0
            lame_col = _mix(c_use, 1.12 - tier * 0.11)
            if is_asura and tier == 1:
                lame_col = iron
            lame_d = (
                f"M{tx - rx:.1f} {ty + 6:.1f} "
                f"Q{tx:.1f} {ty - ry_top:.1f} {tx + rx:.1f} {ty + 6:.1f} "
                f"Q{tx:.1f} {ty + ry_bot:.1f} {tx - rx:.1f} {ty + 6:.1f} Z"
            )
            pld += (
                f'<path d="{lame_d}" fill="{lame_col}" stroke="{STROKE_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
                f'<path d="M{tx - rx * 0.72:.1f} {ty + 1:.1f} Q{tx:.1f} {ty - ry_top * 0.64:.1f} {tx + rx * 0.72:.1f} {ty + 1:.1f}" '
                f'fill="none" stroke="{hi}" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>'
            )
            if tier == 0:
                # Top pauldron crest rivets / Deva lotus trim
                if is_deva:
                    pld += (
                        f'<path d="M{tx - rx * 0.52:.1f} {ty - 4:.1f} L{tx:.1f} {ty - ry_top - 6:.1f} L{tx + rx * 0.52:.1f} {ty - 4:.1f}" '
                        f'fill="none" stroke="{trim}" stroke-width="4.5" stroke-linejoin="round"/>'
                        f'<circle cx="{tx:.1f}" cy="{ty - 6:.1f}" r="5.0" fill="{RED}" stroke="{STROKE_INK}" stroke-width="2.4"/>'
                    )
                else:
                    for rdx in (-rx * 0.42, 0.0, rx * 0.42):
                        pld += f'<circle cx="{tx + rdx:.1f}" cy="{ty - 4:.1f}" r="3.6" fill="{hi}" stroke="{STROKE_INK}" stroke-width="2.0"/>'

        if arm.is_far:
            far_svg += pld
        else:
            near_svg += pld

    return far_svg, near_svg


def _synth_armor_plate_parts(
    env: BodyEnvelope,
    spec: GarmentSpec,
    fill_ref: str,
    col: str,
    trim: str,
    uid: str,
) -> Tuple[str, str, str, str]:
    """Unified multi-view Chest Armour / Kavacha synthesizer (Front, 3/4, Side).

    Returns `(war_dhoti_back, far_pauldron_svg, cuirass_torso_svg, near_pauldron_svg)` so
    `composite_on_figure` can depth-sort the near pauldron cleanly into `arms` above the near arm
    while keeping the ribbed cuirass + gorget + belt + tassets in `upper` (zero arm occlusion,
    zero bare-chest reversion in 3/4 or side view!).
    """
    style = _resolve_armor_style(spec)
    is_asura = style in ("asura", "asura_spiked")
    is_spiked = (style == "asura_spiked")
    is_deva = style in ("deva", "surya_divya")
    is_surya = (style == "surya_divya")
    is_lamellar = (style == "varman_lamellar")
    is_charma = (style == "charma_cuirass")
    is_devi = (style == "devi_shakti")
    is_sainik = (style == "sainik_scale")

    dk, deep, lt = _mix(col, 0.66), _mix(col, 0.48), _mix(col, 1.36)
    hi = "#f0c97a" if is_spiked else ("#e3b868" if is_asura else (GOLD_L if (is_deva or is_devi) else "#ebd088"))
    iron = "#5a3948" if is_spiked else ("#4f5468" if is_asura else ("#9c6b1c" if is_deva else ("#633a22" if is_charma else "#5a5e70")))
    gem_col = "#c94228" if is_spiked else ("#a8322a" if is_asura else ("#d4481e" if is_deva else ("#c41e3a" if is_devi else RED)))
    gem_hi = "#f4986e" if is_asura else GOLD_L

    dhoti_back = ""
    torso_svg = ""

    # 1. Optional war-dhoti underneath when length extends to knee/ankle (e.g. warrior_kavacha_dhoti)
    if spec.length in ("knee", "ankle"):
        dhoti_sub = replace(
            spec,
            slot="lower",
            family="wrap_drape",
            color=_mix(RED, 0.86),
            trim=col,
            pattern=None,
            pallu=False,
        )
        db, df = _synth_wrap_drape(env, dhoti_sub, dhoti_sub.color, dhoti_sub.color, dhoti_sub.trim, f"{uid}_wd")
        dhoti_back += db
        torso_svg += df

    # 2. Anatomically fitted Cuirass envelope (neck -> shoulders -> chest -> waist belt)
    # Devi Shakti corselet stops cleanly at the high waist to layer gracefully over saris
    y_belt = (env.y_waist - 14.0) if is_devi else (env.y_waist + 20.0)
    if env.view == "side":
        left_edge = [
            (env.neck_l - 4.0, env.y_neck),
            (env.sh_l - 10.0, env.y_sh),
            (env.scapula_l - 10.0, env.y_scapula),
            (env.lumbar_l - 10.0, env.y_lumbar),
            (env.waist_l - 8.0, y_belt),
        ]
        right_edge = [
            (env.neck_r + 6.0, env.y_neck),
            (env.sh_r + 14.0, env.y_sh),
            (env.chest_apex_r + 14.0, env.y_chest_apex),
            (env.under_chest_r + 14.0, env.y_under_chest),
            (env.waist_r + 12.0, y_belt),
        ]
        belt_pts = [
            (env.waist_l - 12.0, y_belt),
            ((env.waist_l + env.waist_r) * 0.5 + 8.0, y_belt + 18.0),
            (env.waist_r + 15.0, y_belt),
        ]
    elif env.view == "three_quarter":
        left_edge = [
            (env.neck_l - 6.0, env.y_neck + 2.0),
            (env.sh_l + 16.0, env.y_sh - 18.0),
            (env.sh_l - 12.0, env.y_sh - 2.0),
            (env.scapula_l - 8.0, env.y_scapula),
            (env.lumbar_l - 10.0, env.y_lumbar),
            (env.waist_l - 8.0, y_belt),
        ]
        right_edge = [
            (env.neck_r + 6.0, env.y_neck + 2.0),
            (env.sh_r - 12.0, env.y_sh - 16.0),
            (env.sh_r + 12.0, env.y_sh - 2.0),
            (env.chest_apex_r + 10.0, env.y_chest_apex),
            (env.under_chest_r + 10.0, env.y_under_chest),
            (env.waist_r + 8.0, y_belt),
        ]
        belt_pts = [
            (env.waist_l - 12.0, y_belt),
            (env.cx_front, y_belt + 22.0),
            (env.waist_r + 12.0, y_belt),
        ]
    else:
        left_edge = [
            (env.neck_l - 6.0, env.y_neck + 2.0),
            (env.sh_l + 18.0, env.y_sh - 20.0),
            (env.sh_l - 14.0, env.y_sh - 2.0),
            (env.chest_l - 10.0, env.y_chest),
            (env.waist_l - 8.0, y_belt),
        ]
        right_edge = [
            (env.neck_r + 6.0, env.y_neck + 2.0),
            (env.sh_r - 18.0, env.y_sh - 20.0),
            (env.sh_r + 14.0, env.y_sh - 2.0),
            (env.chest_r + 10.0, env.y_chest),
            (env.waist_r + 8.0, y_belt),
        ]
        belt_pts = [
            (env.waist_l - 12.0, y_belt),
            (env.cx_front, y_belt + 24.0),
            (env.waist_r + 12.0, y_belt),
        ]

    body_d = (
        _smooth_open(left_edge)
        + " " + _smooth_open(belt_pts).replace("M", "L", 1)
        + " " + _smooth_open(right_edge[::-1]).replace("M", "L", 1)
        + " Z"
    )
    clip_id = f"{uid}_arC"

    # 3. Layered shoulder pauldrons
    far_pld, near_pld = _render_pauldrons(env, spec, col, trim, style)

    # 4. Cuirass base fill + upper pectoral yoke + 4 articulated lamellar ribs (all cleanly clipped!)
    xl_c = min(env.sh_l, env.chest_l, env.scapula_l) - 18.0
    xr_c = max(env.sh_r, env.chest_r, env.chest_apex_r) + 18.0
    cx_m = (env.chest_apex_r - 14.0) if env.view == "side" else env.cx_front
    cy_m = env.y_chest + 2.0

    # Upper pectoral yoke plate (brighter burnished chest plate above lamellar ribs)
    y_yoke = env.y_chest + 36.0
    if env.view == "side":
        yoke_d = (
            f"M{xl_c:.1f} {env.y_neck - 8:.1f} L{xr_c:.1f} {env.y_neck - 8:.1f} "
            f"L{xr_c:.1f} {y_yoke - 6:.1f} Q{cx_m - 20:.1f} {y_yoke + 20:.1f} {xl_c:.1f} {y_yoke - 16:.1f} Z"
        )
    else:
        yoke_d = (
            f"M{xl_c:.1f} {env.y_neck - 8:.1f} L{xr_c:.1f} {env.y_neck - 8:.1f} "
            f"L{xr_c:.1f} {y_yoke - 12:.1f} Q{cx_m:.1f} {y_yoke + 26:.1f} {xl_c:.1f} {y_yoke - 12:.1f} Z"
        )

    # Articulated horizontal lamellar ribs below pectoral yoke
    lames_svg = ""
    for k in range(4):
        yk = y_yoke + 14.0 + k * 34.0
        if yk > y_belt - 12.0:
            break
        if env.view == "side":
            ld = f"M{xl_c:.1f} {yk - 12:.1f} Q{(xl_c + xr_c) * 0.52:.1f} {yk + 16:.1f} {xr_c:.1f} {yk - 2:.1f}"
            lh = f"M{xl_c + 6:.1f} {yk - 17:.1f} Q{(xl_c + xr_c) * 0.52:.1f} {yk + 10:.1f} {xr_c - 4:.1f} {yk - 7:.1f}"
        else:
            ld = f"M{xl_c:.1f} {yk - 10:.1f} Q{cx_m:.1f} {yk + 22:.1f} {xr_c:.1f} {yk - 10:.1f}"
            lh = f"M{xl_c + 6:.1f} {yk - 16:.1f} Q{cx_m:.1f} {yk + 16:.1f} {xr_c - 6:.1f} {yk - 16:.1f}"
        lames_svg += (
            f'<path d="{ld}" fill="none" stroke="{deep}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="{ld}" fill="none" stroke="{STROKE_INK}" stroke-width="2.6" opacity=".52" stroke-linecap="round"/>'
            f'<path d="{lh}" fill="none" stroke="{hi}" stroke-width="3.2" opacity=".78" stroke-linecap="round"/>'
        )

    # Central vertical sternum ridge
    if env.view == "side":
        ridge_svg = (
            f'<path d="M{env.chest_apex_r + 6:.1f} {env.y_sh + 16:.1f} Q{env.chest_apex_r + 12:.1f} {env.y_chest_apex:.1f} {env.waist_r + 4:.1f} {y_belt - 6:.1f}" '
            f'fill="none" stroke="{hi}" stroke-width="4.2" opacity=".70" stroke-linecap="round"/>'
        )
    else:
        ridge_svg = (
            f'<path d="M{cx_m:.1f} {env.y_neck + 26:.1f} L{cx_m:.1f} {y_belt + 10:.1f}" '
            f'stroke="{deep}" stroke-width="7.0" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M{cx_m - 3.5:.1f} {env.y_neck + 28:.1f} L{cx_m - 3.5:.1f} {y_belt + 8:.1f}" '
            f'stroke="{hi}" stroke-width="2.8" opacity=".74" stroke-linecap="round"/>'
        )

    # Perimeter rivets on upper chest yoke
    rivets_svg = ""
    if env.view == "side":
        r_pts = [(env.sh_l + 26.0, env.y_sh + 34.0), (env.cx + 12.0, env.y_sh + 46.0), (env.chest_apex_r - 28.0, env.y_sh + 40.0)]
    else:
        r_pts = [
            (_lerp(env.sh_l + 24.0, env.sh_r - 24.0, (i + 0.5) / 6.0), env.y_sh + 26.0 + 16.0 * math.sin((i + 0.5) / 6.0 * math.pi))
            for i in range(6)
        ]
    for rx_p, ry_p in r_pts:
        rivets_svg += f'<circle cx="{rx_p:.1f}" cy="{ry_p:.1f}" r="3.8" fill="{hi}" stroke="{STROKE_INK}" stroke-width="2.0"/>'

    # 5. View-foreshortened Chest Medallion / Surya Disc / Filigree / War-Boss
    med_rx = 12.5 if env.view == "side" else (21.0 if env.view == "three_quarter" else 26.0)
    med_ry = 24.0 if env.view == "side" else 26.0
    if is_surya:
        med_rx *= 1.38
        med_ry *= 1.38
    med_svg = ""
    if is_surya:
        # Karna's radiant 12-ray Surya Divya Kavacha sun-disc mandala
        for ang in range(0, 360, 30):
            rad = math.radians(ang)
            r_in = 1.05
            r_out = 1.82 if (ang % 60 == 0) else 1.52
            x0_r = cx_m + med_rx * r_in * math.cos(rad)
            y0_r = cy_m + med_ry * r_in * math.sin(rad)
            x1_r = cx_m + med_rx * r_out * math.cos(rad)
            y1_r = cy_m + med_ry * r_out * math.sin(rad)
            med_svg += (
                f'<path d="M{x0_r:.1f} {y0_r:.1f} L{x1_r:.1f} {y1_r:.1f}" '
                f'stroke="{STROKE_INK}" stroke-width="6.4" stroke-linecap="round"/>'
                f'<path d="M{x0_r:.1f} {y0_r:.1f} L{x1_r:.1f} {y1_r:.1f}" '
                f'stroke="{GOLD_L}" stroke-width="3.4" stroke-linecap="round"/>'
            )
    elif is_deva:
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            x0_r = cx_m + (med_rx + 3.0) * math.cos(rad)
            y0_r = cy_m + (med_ry + 3.0) * math.sin(rad)
            x1_r = cx_m + (med_rx + 15.0) * math.cos(rad)
            y1_r = cy_m + (med_ry + 15.0) * math.sin(rad)
            med_svg += f'<path d="M{x0_r:.1f} {y0_r:.1f} L{x1_r:.1f} {y1_r:.1f}" stroke="{GOLD_L}" stroke-width="3.6" stroke-linecap="round"/>'
    elif is_devi and env.view != "side":
        # Ornate crimson-gold Devi lotus filigree pectoral scrolls
        for sgn in (-1.0, 1.0):
            fx0, fy0 = cx_m + sgn * 18.0, cy_m + 6.0
            fx1, fy1 = cx_m + sgn * 68.0, cy_m - 12.0
            med_svg += (
                f'<path d="M{fx0:.1f} {fy0:.1f} Q{cx_m + sgn * 44:.1f} {cy_m + 24:.1f} {fx1:.1f} {fy1:.1f} '
                f'Q{cx_m + sgn * 48:.1f} {cy_m - 26:.1f} {fx0:.1f} {fy0 - 12:.1f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
                f'<circle cx="{cx_m + sgn * 50:.1f}" cy="{cy_m:.1f}" r="4.8" fill="{GOLD_L}" stroke="{STROKE_INK}" stroke-width="2.0"/>'
            )
    elif is_charma:
        # Studded Kshatriya war-hide crossed leather chest lacing
        for sgn in (-1.0, 1.0):
            med_svg += (
                f'<path d="M{cx_m - sgn * 36:.1f} {cy_m - 26:.1f} L{cx_m + sgn * 36:.1f} {cy_m + 38:.1f}" '
                f'stroke="{spec.contrast_color or "#59331c"}" stroke-width="8.5" stroke-linecap="round"/>'
                f'<path d="M{cx_m - sgn * 36:.1f} {cy_m - 26:.1f} L{cx_m + sgn * 36:.1f} {cy_m + 38:.1f}" '
                f'stroke="{trim}" stroke-width="3.2" stroke-dasharray="3 12" stroke-linecap="round"/>'
            )
    elif is_sainik:
        # Overlapping brass scale-mail breastplate patch over quilted kurpasaka
        sc_w = 54.0 if env.view == "side" else (88.0 if env.view == "three_quarter" else 112.0)
        sc_d = (
            f"M{cx_m - sc_w * 0.55:.1f} {env.y_sh + 34:.1f} L{cx_m + sc_w * 0.55:.1f} {env.y_sh + 34:.1f} "
            f"L{cx_m + sc_w * 0.48:.1f} {y_belt - 16:.1f} Q{cx_m:.1f} {y_belt + 6:.1f} {cx_m - sc_w * 0.48:.1f} {y_belt - 16:.1f} Z"
        )
        med_svg += f'<path d="{sc_d}" fill="{trim}" opacity=".82" stroke="{STROKE_INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        for row in range(4):
            ry_s = env.y_sh + 52.0 + row * 28.0
            if ry_s > y_belt - 20.0:
                break
            med_svg += (
                f'<path d="M{cx_m - sc_w * 0.44:.1f} {ry_s:.1f} Q{cx_m - sc_w * 0.22:.1f} {ry_s + 14:.1f} {cx_m:.1f} {ry_s:.1f} '
                f'Q{cx_m + sc_w * 0.22:.1f} {ry_s + 14:.1f} {cx_m + sc_w * 0.44:.1f} {ry_s:.1f}" '
                f'fill="none" stroke="{STROKE_INK}" stroke-width="3.4" opacity=".68"/>'
                f'<path d="M{cx_m - sc_w * 0.38:.1f} {ry_s - 3:.1f} Q{cx_m:.1f} {ry_s + 7:.1f} {cx_m + sc_w * 0.38:.1f} {ry_s - 3:.1f}" '
                f'fill="none" stroke="{GOLD_L}" stroke-width="2.2" opacity=".76"/>'
            )

    bezel_fill = iron if is_asura else trim
    med_svg += (
        f'<ellipse cx="{cx_m:.1f}" cy="{cy_m:.1f}" rx="{med_rx:.1f}" ry="{med_ry:.1f}" '
        f'fill="{bezel_fill}" stroke="{STROKE_INK}" stroke-width="5.2"/>'
        f'<ellipse cx="{cx_m:.1f}" cy="{cy_m:.1f}" rx="{med_rx * 0.58:.1f}" ry="{med_ry * 0.58:.1f}" '
        f'fill="{gem_col}" stroke="{STROKE_INK}" stroke-width="3.2"/>'
        f'<ellipse cx="{cx_m - med_rx * 0.18:.1f}" cy="{cy_m - med_ry * 0.18:.1f}" rx="{med_rx * 0.20:.1f}" ry="{med_ry * 0.20:.1f}" '
        f'fill="{gem_hi}" stroke="none"/>'
    )
    if spec.channavira or is_lamellar:
        med_svg = _render_channavira(env, trim=trim, accent=spec.contrast_color or "#7d2424") + med_svg

    # 6. Sculpted Gorget (neck armor guard)
    nl, nr = env.neck_l, env.neck_r
    y0 = env.y_neck
    if env.view == "side":
        gorget_d = (
            f"M{nl - 4:.1f} {y0 - 8:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 + 10:.1f} {nr + 12:.1f} {y0 - 4:.1f} "
            f"L{nr + 14:.1f} {y0 + 28:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 + 44:.1f} {nl - 8:.1f} {y0 + 24:.1f} Z"
        )
        gorget_hi = f"M{nl + 2:.1f} {y0 + 4:.1f} Q{(nl + nr) * 0.5 + 8:.1f} {y0 + 22:.1f} {nr + 10:.1f} {y0 + 8:.1f}"
    else:
        gorget_d = (
            f"M{nl - 12:.1f} {y0 - 6:.1f} Q{env.cx_front:.1f} {y0 + 24:.1f} {nr + 12:.1f} {y0 - 6:.1f} "
            f"L{nr + 22:.1f} {y0 + 30:.1f} Q{env.cx_front:.1f} {y0 + 62:.1f} {nl - 22:.1f} {y0 + 30:.1f} Z"
        )
        gorget_hi = f"M{nl - 6:.1f} {y0 + 8:.1f} Q{env.cx_front:.1f} {y0 + 38:.1f} {nr + 6:.1f} {y0 + 8:.1f}"
    gorget_svg = (
        f'<path d="{gorget_d}" fill="{_mix(col, 1.08)}" stroke="{STROKE_INK}" stroke-width="6.0" stroke-linejoin="round"/>'
        f'<path d="{gorget_hi}" fill="none" stroke="{hi}" stroke-width="4.0" opacity=".84" stroke-linecap="round"/>'
    )

    # 7. Overlapping Articulated Waist Tassets hanging below the war-belt
    tasset_svg = ""
    tasset_n = 4 if env.view == "side" else (5 if env.view == "three_quarter" else 6)
    x_tl = env.waist_l - 4.0
    x_tr = env.waist_r + (6.0 if env.view == "side" else 4.0)
    span_t = max(40.0, x_tr - x_tl)
    for i in range(tasset_n):
        t = (i + 0.5) / tasset_n
        tx = _lerp(x_tl, x_tr, t)
        tw = (span_t / tasset_n) * 0.56
        # Foreshorten edge tassets slightly in side & 3/4 views for 3D wrap
        if env.view == "side" and (i == 0 or i == tasset_n - 1):
            tw *= 0.80
        ty0 = y_belt + 12.0
        center_dist = abs(t - (0.58 if env.view == "three_quarter" else 0.50))
        t_scale = 0.54 if is_devi else 1.0
        ty1 = ty0 + (94.0 if center_dist < 0.22 else (82.0 if center_dist < 0.36 else 70.0)) * t_scale
        t_col = _mix(col, 0.90 if i % 2 else 1.06)
        if is_asura and i % 2 == 1:
            t_col = _mix(col, 0.78)
        if is_spiked:
            # Jagged angular demon war-tassets
            td = (
                f"M{tx - tw:.1f} {ty0:.1f} L{tx + tw:.1f} {ty0:.1f} "
                f"L{tx + tw * 0.72:.1f} {ty1 - 22:.1f} L{tx:.1f} {ty1 + 10:.1f} L{tx - tw * 0.72:.1f} {ty1 - 22:.1f} Z"
            )
        elif is_devi:
            # Scalloped lotus-petal waist peplum for warrior goddess corselet
            td = (
                f"M{tx - tw:.1f} {ty0:.1f} L{tx + tw:.1f} {ty0:.1f} "
                f"Q{tx + tw * 0.92:.1f} {ty1:.1f} {tx:.1f} {ty1 + 8:.1f} Q{tx - tw * 0.92:.1f} {ty1:.1f} {tx - tw:.1f} {ty0:.1f} Z"
            )
        else:
            td = (
                f"M{tx - tw:.1f} {ty0:.1f} L{tx + tw:.1f} {ty0:.1f} "
                f"L{tx + tw * 0.84:.1f} {ty1 - 16:.1f} Q{tx:.1f} {ty1 + 4:.1f} {tx - tw * 0.84:.1f} {ty1 - 16:.1f} Z"
            )
        tasset_svg += (
            f'<path d="{td}" transform="translate(2 5)" fill="{SHADOW_INK}" opacity=".20" stroke="none"/>'
            f'<path d="{td}" fill="{t_col}" stroke="{STROKE_INK}" stroke-width="5.4" stroke-linejoin="round"/>'
            f'<path d="M{tx - tw * 0.38:.1f} {ty0 + 14:.1f} L{tx - tw * 0.28:.1f} {ty1 - 18:.1f}" '
            f'fill="none" stroke="{hi}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
            f'<circle cx="{tx:.1f}" cy="{ty0 + 12:.1f}" r="3.4" fill="{hi}" stroke="{STROKE_INK}" stroke-width="1.8"/>'
        )
        if is_deva:
            tasset_svg += (
                f'<path d="M{tx - tw * 0.52:.1f} {ty1 - 22:.1f} L{tx:.1f} {ty1 - 8:.1f} L{tx + tw * 0.52:.1f} {ty1 - 22:.1f}" '
                f'fill="none" stroke="{trim}" stroke-width="2.8" stroke-linejoin="round"/>'
            )

    # 8. Ornate Riveted Waist War-Belt / Mekhala Girdle
    belt_w = 24.0
    belt_d, bL, bR = _ribbon_poly(belt_pts, [belt_w, belt_w + 4.0, belt_w])
    belt_svg = (
        f'<path d="{belt_d}" fill="{iron if is_asura else dk}" stroke="{STROKE_INK}" stroke-width="6.2" stroke-linejoin="round"/>'
        + _render_border(belt_pts, "temple_border" if is_deva else "zari_buti", trim=trim, w=9.5, out_w=16.5)
    )
    # Central waist buckle boss
    bx_m = (env.waist_r - 6.0) if env.view == "side" else env.cx_front
    by_m = y_belt + (8.0 if env.view == "side" else 14.0)
    b_rx = 10.0 if env.view == "side" else 17.0
    belt_svg += (
        f'<ellipse cx="{bx_m:.1f}" cy="{by_m:.1f}" rx="{b_rx:.1f}" ry="14.5" fill="{trim}" stroke="{STROKE_INK}" stroke-width="4.4"/>'
        f'<ellipse cx="{bx_m:.1f}" cy="{by_m:.1f}" rx="{b_rx * 0.5:.1f}" ry="7.2" fill="{gem_col}" stroke="{STROKE_INK}" stroke-width="2.4"/>'
    )

    # Assemble cuirass torso layer (tassets underneath waist belt, cuirass + ribs + medallion + gorget on top)
    torso_svg += (
        tasset_svg
        + f'<defs><clipPath id="{clip_id}"><path d="{body_d}"/></clipPath></defs>'
        + f'<path d="{body_d}" transform="translate(4 7)" fill="{SHADOW_INK}" opacity=".22" stroke="none"/>'
        + f'<path d="{body_d}" fill="{fill_ref}" stroke="none"/>'
        + f'<g clip-path="url(#{clip_id})">'
        + f'<path d="{yoke_d}" fill="{_mix(col, 1.12)}" stroke="{deep}" stroke-width="4.5" opacity=".90"/>'
        + lames_svg
        + ridge_svg
        + rivets_svg
        + f'<path d="M{xl_c + 26:.1f} {env.y_sh:.1f} L{xl_c + 64:.1f} {env.y_sh:.1f} L{env.cx + 12:.1f} {y_belt:.1f} L{env.cx - 24:.1f} {y_belt:.1f} Z" fill="{hi}" opacity=".20" stroke="none"/>'
        + f'</g>'
        + _volume_shade(clip_id, env.sh_l, env.sh_r, env.y_neck, y_belt, col, env.view, opacity_scale=1.15)
        + _render_tension_folds(env, "armor_plate", clip_id, col, y_belt, spec)
        + f'<path d="{body_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.4" stroke-linejoin="round"/>'
        + med_svg
        + belt_svg
        + gorget_svg
    )

    return dhoti_back, far_pld, torso_svg, near_pld


def _synth_armor_plate(env: BodyEnvelope, spec: GarmentSpec, fill_ref: str, col: str, trim: str, uid: str) -> Tuple[str, str]:
    """Mythic Chest Armour / Asura Lamellar / Deva Kavacha Armor: anatomically fitted
    ribbed cuirass, gorget, layered pauldrons, ornate mekhala belt, and overlapping waist tassets."""
    dhoti_back, far_pld, torso_svg, near_pld = _synth_armor_plate_parts(env, spec, fill_ref, col, trim, uid)
    return dhoti_back + far_pld, torso_svg + near_pld

def _synth_ascetic_drape(
    env: BodyEnvelope,
    spec: GarmentSpec,
    fill_ref: str,
    col: str,
    trim: str,
    uid: str,
) -> Tuple[str, str]:
    """Rishi Valkala Bark-Cloth & Tapasvi Gerua Robe: single-shoulder diagonal yogic drape,
    braided munja/saffron waist cord, pleated lower wrap, and optional sacred krishnajina deer-skin sash."""
    y_bot = _length_y(spec.length, "lower", "wrap_drape")
    dk, deep, lt = _mix(col, 0.72), _mix(col, 0.56), _mix(col, 1.30)

    # 1. Lower wrap drape (using wrap_drape engine with ascetic length & color)
    lower_sub = replace(
        spec,
        slot="lower",
        family="wrap_drape",
        pallu=False,
        border_style=spec.border_style,
    )
    back_svg, front_svg = _synth_wrap_drape(env, lower_sub, fill_ref, col, trim, f"{uid}_al")

    # 2. Single-shoulder diagonal upper ascetic drape (left shoulder across chest to right waist)
    if env.view == "side":
        diag_pts = [
            (env.sh_l + 26.0, env.y_sh - 14.0),
            (env.chest_apex_r - 18.0, env.y_chest_apex + 16.0),
            (env.under_chest_r - 4.0, env.y_under_chest + 24.0),
            (env.waist_r + 6.0, env.y_waist + 16.0),
        ]
        u_d, uL, uR = _ribbon_poly(diag_pts, [62.0, 92.0, 88.0, 74.0])
    elif env.view == "three_quarter":
        diag_pts = [
            (env.sh_l + 22.0, env.y_sh - 14.0),
            (env.cx_front - 14.0, env.y_chest_apex + 18.0),
            (env.under_chest_r - 14.0, env.y_under_chest + 26.0),
            (env.waist_r + 4.0, env.y_waist + 14.0),
        ]
        u_d, uL, uR = _ribbon_poly(diag_pts, [68.0, 98.0, 92.0, 78.0])
    else:
        diag_pts = [
            (env.sh_l + 30.0, env.y_sh - 14.0),
            (env.cx - 18.0, env.y_chest + 18.0),
            (env.cx + 34.0, env.y_under_chest + 26.0),
            (env.waist_r + 2.0, env.y_waist + 14.0),
        ]
        u_d, uL, uR = _ribbon_poly(diag_pts, [70.0, 102.0, 96.0, 82.0])

    clip_u = f"{uid}_asU"
    upper_svg = (
        f'<defs><clipPath id="{clip_u}"><path d="{u_d}"/></clipPath></defs>'
        f'<path d="{u_d}" transform="translate(3 6)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
        f'<path d="{u_d}" fill="{fill_ref}" stroke="none"/>'
        f'<g clip-path="url(#{clip_u})">'
        f'<path d="{_smooth_open(diag_pts)}" fill="none" stroke="{WARM_SHADOW}" stroke-width="5.2" opacity=".32" stroke-linecap="round"/>'
        f'<path d="{_smooth_open(uL)}" fill="none" stroke="{lt}" stroke-width="3.6" opacity=".34" stroke-linecap="round"/>'
        f'<path d="{_smooth_open(uR)}" fill="none" stroke="{deep}" stroke-width="4.4" opacity=".36" stroke-linecap="round"/>'
        f'</g>'
        f'<path d="{u_d}" fill="none" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
        + _render_border(uR, "plain", trim=trim, w=7.0, out_w=13.0)
    )

    # 3. Optional sacred Krishnajina (spotted deer-skin) diagonal shoulder sash
    if spec.krishnajina:
        k_col = spec.contrast_color or "#c48e4c"
        k_spot = "#4e321e"
        if env.view == "side":
            k_pts = [
                (env.sh_l + 38.0, env.y_sh - 18.0),
                (env.chest_apex_r - 22.0, env.y_chest_apex + 14.0),
                (env.waist_r - 6.0, env.y_waist + 18.0),
            ]
        else:
            k_pts = [
                (env.sh_l + 44.0, env.y_sh - 18.0),
                (env.cx_front - 6.0, env.y_chest + 24.0),
                (env.waist_r - 12.0, env.y_waist + 18.0),
            ]
        k_d, kL, kR = _ribbon_poly(k_pts, [32.0, 44.0, 38.0])
        spots = ""
        for t_s, off_x in ((0.22, -4.0), (0.38, 6.0), (0.52, -5.0), (0.68, 5.0), (0.82, -3.0)):
            sx = _lerp(k_pts[0][0], k_pts[-1][0], t_s) + off_x
            sy = _lerp(k_pts[0][1], k_pts[-1][1], t_s)
            spots += (
                f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="4.6" ry="3.2" fill="{k_spot}" opacity=".76"/>'
                f'<circle cx="{sx + 5.0:.1f}" cy="{sy - 3.0:.1f}" r="2.2" fill="{CREAM}" opacity=".74"/>'
            )
        upper_svg += (
            f'<path d="{k_d}" fill="{k_col}" stroke="{STROKE_INK}" stroke-width="5.6" stroke-linejoin="round"/>'
            + spots
        )

    # 4. Braided munja-grass / saffron ascetic waist cord
    wb_pts = [(env.waist_l - 10.0, env.y_waist + 10.0), ((env.waist_l + env.waist_r) * 0.5, env.y_waist + 22.0), (env.waist_r + 10.0, env.y_waist + 10.0)]
    cord_d = _smooth_open(wb_pts)
    upper_svg += (
        f'<path d="{cord_d}" fill="none" stroke="{STROKE_INK}" stroke-width="12.0" stroke-linecap="round"/>'
        f'<path d="{cord_d}" fill="none" stroke="{trim}" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="{cord_d}" fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-dasharray="5 7" stroke-linecap="round" opacity=".68"/>'
    )

    if spec.pallu:
        pb, pf = _render_pallu(env, spec, spec.contrast_color or col, trim, f"{uid}_ap")
        back_svg += pb
        upper_svg += pf

    return back_svg, front_svg + upper_svg


def _synth_coat_over(
    env: BodyEnvelope,
    spec: GarmentSpec,
    fill_ref: str,
    col: str,
    trim: str,
    uid: str,
) -> Tuple[str, str]:
    """Royal Choga Overcoat: open-front epic court overcoat with brocade lapels, zari trim,
    crimson silk inner lining, full cuffed sleeves, and flowing back coat-tail across Front, 3/4, Side."""
    y_bot = _length_y(spec.length, "upper", "tunic_top")
    sway_x = env.cloth_sway * 16.0
    dk, lt = _mix(col, 0.70), _mix(col, 1.30)
    lining = spec.contrast_color or "#8c2334"
    flare_px = spec.flare * (72.0 if env.view == "front" else 56.0)

    far_slv, near_slv = _render_sleeves(env, spec, fill_ref, col, trim)

    if env.view == "side":
        # Open-front side profile coat sweeping behind back and opening near chest/waist
        xl_hem = env.glute_l - 32.0 - flare_px + sway_x
        xr_hem = env.hip_r + 12.0 + flare_px * 0.35 + sway_x * 0.5
        left_edge = [
            (env.neck_l - 4.0, env.y_neck),
            (env.sh_l - 10.0, env.y_sh),
            (env.scapula_l - 12.0, env.y_scapula),
            (env.glute_l - 22.0, env.y_glute),
            (xl_hem, y_bot),
        ]
        front_open_edge = [
            (env.neck_r - 2.0, env.y_neck + 4.0),
            (env.chest_apex_r - 12.0, env.y_chest_apex),
            (env.waist_r - 18.0, env.y_waist + 10.0),
            (xr_hem, y_bot - 6.0),
        ]
        hem_pts = [(xl_hem, y_bot), ((xl_hem + xr_hem) * 0.5, y_bot + 20.0), (xr_hem, y_bot - 6.0)]
        coat_d = (
            _smooth_open(left_edge)
            + " " + _smooth_open(hem_pts).replace("M", "L", 1)
            + " " + _smooth_open(front_open_edge[::-1]).replace("M", "L", 1)
            + " Z"
        )
        # Inner silk lining peek behind back hem
        back_tail = (
            f'<path d="M{xl_hem - 10:.1f} {y_bot - 12:.1f} L{xr_hem + 14:.1f} {y_bot - 16:.1f} '
            f'Q{(xl_hem + xr_hem) * 0.5:.1f} {y_bot + 30:.1f} {xl_hem - 10:.1f} {y_bot - 12:.1f} Z" '
            f'fill="{lining}" stroke="{STROKE_INK}" stroke-width="5.6"/>'
        )
        clip_c = f"{uid}_coS"
        front_svg = (
            f'<defs><clipPath id="{clip_c}"><path d="{coat_d}"/></clipPath></defs>'
            f'<path d="{coat_d}" transform="translate(4 7)" fill="{SHADOW_INK}" opacity=".20" stroke="none"/>'
            f'<path d="{coat_d}" fill="{fill_ref}" stroke="none"/>'
            + _volume_shade(clip_c, xl_hem, xr_hem, env.y_neck, y_bot, col, env.view)
            + f'<path d="{coat_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.2" stroke-linejoin="round"/>'
            + _render_border(front_open_edge, "zari_buti", trim=trim, w=10.0, out_w=17.5)
            + _render_border(hem_pts, spec.border_style, trim=trim, w=11.5, out_w=20.0)
            + near_slv
        )
        return far_slv + back_tail, front_svg

    # Front or 3/4 view: twin open-front sweeping panels framing the inner garment!
    gap_top = 18.0 if env.view == "front" else 14.0
    gap_bot = 66.0 if env.view == "front" else 52.0
    xl_hem = env.hip_l - 34.0 - flare_px + sway_x
    xr_hem = env.hip_r + 34.0 + flare_px + sway_x

    # Back coat-tail + crimson lining visible between the open front panels
    tail_d = (
        f"M{env.sh_l + 10:.1f} {env.y_sh:.1f} L{env.sh_r - 10:.1f} {env.y_sh:.1f} "
        f"L{xr_hem - 10:.1f} {y_bot + 10:.1f} Q{env.cx_front:.1f} {y_bot + 30:.1f} {xl_hem + 10:.1f} {y_bot + 10:.1f} Z"
    )
    back_svg = (
        far_slv
        + f'<path d="{tail_d}" fill="{lining}" stroke="{STROKE_INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + f'<path d="M{xl_hem + 14:.1f} {y_bot + 6:.1f} Q{env.cx_front:.1f} {y_bot + 24:.1f} {xr_hem - 14:.1f} {y_bot + 6:.1f}" '
        f'fill="none" stroke="{trim}" stroke-width="7.5" stroke-linecap="round"/>'
    )

    # Left open panel
    l_out = [(env.neck_l - 4.0, env.y_neck), (env.sh_l - 8.0, env.y_sh), (env.waist_l - 12.0, env.y_waist), (env.hip_l - 22.0, env.y_hip), (xl_hem, y_bot)]
    l_in = [(env.neck_l + 6.0, env.y_neck + 6.0), (env.cx_front - gap_top, env.y_chest + 18.0), (env.cx_front - gap_top * 1.4, env.y_waist + 16.0), (env.cx_front - gap_bot, y_bot + 8.0)]
    l_hem = [(xl_hem, y_bot), (_lerp(xl_hem, env.cx_front - gap_bot, 0.5), y_bot + 16.0), (env.cx_front - gap_bot, y_bot + 8.0)]
    lp_d = _smooth_open(l_out) + " " + _smooth_open(l_hem).replace("M", "L", 1) + " " + _smooth_open(l_in[::-1]).replace("M", "L", 1) + " Z"

    # Right open panel
    r_out = [(env.neck_r + 4.0, env.y_neck), (env.sh_r + 8.0, env.y_sh), (env.waist_r + 12.0, env.y_waist), (env.hip_r + 22.0, env.y_hip), (xr_hem, y_bot)]
    r_in = [(env.neck_r - 6.0, env.y_neck + 6.0), (env.cx_front + gap_top, env.y_chest + 18.0), (env.cx_front + gap_top * 1.4, env.y_waist + 16.0), (env.cx_front + gap_bot, y_bot + 8.0)]
    r_hem = [(xr_hem, y_bot), (_lerp(xr_hem, env.cx_front + gap_bot, 0.5), y_bot + 16.0), (env.cx_front + gap_bot, y_bot + 8.0)]
    rp_d = _smooth_open(r_out) + " " + _smooth_open(r_hem).replace("M", "L", 1) + " " + _smooth_open(r_in[::-1]).replace("M", "L", 1) + " Z"

    clip_l, clip_r = f"{uid}_coL", f"{uid}_coR"
    front_svg = (
        f'<defs><clipPath id="{clip_l}"><path d="{lp_d}"/></clipPath><clipPath id="{clip_r}"><path d="{rp_d}"/></clipPath></defs>'
        f'<path d="{lp_d}" transform="translate(3 6)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
        f'<path d="{lp_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_l, xl_hem, env.cx_front, env.y_neck, y_bot, col, env.view)
        + f'<path d="{lp_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        + _render_border(l_in, "zari_buti", trim=trim, w=9.5, out_w=16.5)
        + _render_border(l_hem, spec.border_style, trim=trim, w=11.0, out_w=19.0)
        + f'<path d="{rp_d}" transform="translate(3 6)" fill="{SHADOW_INK}" opacity=".18" stroke="none"/>'
        + f'<path d="{rp_d}" fill="{fill_ref}" stroke="none"/>'
        + _volume_shade(clip_r, env.cx_front, xr_hem, env.y_neck, y_bot, col, env.view)
        + f'<path d="{rp_d}" fill="none" stroke="{STROKE_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        + _render_border(r_in, "zari_buti", trim=trim, w=9.5, out_w=16.5)
        + _render_border(r_hem, spec.border_style, trim=trim, w=11.0, out_w=19.0)
        + near_slv
    )
    return back_svg, front_svg


_FAMILY_DISPATCH = {
    "wrap_drape": _synth_wrap_drape,
    "tunic_top": _synth_tunic_top,
    "fitted_top": _synth_fitted_top,
    "trouser_leg": _synth_trouser_leg,
    "flared_skirt": _synth_flared_skirt,
    "shawl_stole": _synth_shawl_stole,
    "armor_plate": _synth_armor_plate,
    "coat_over": _synth_coat_over,
    "ascetic_drape": _synth_ascetic_drape,
}


# ---------------------------------------------------------------------------
# Built-In Garment Registry + Custom Registration API
# ---------------------------------------------------------------------------
GARMENTS: Dict[str, GarmentSpec] = {}

GARMENT_ALIASES: Dict[str, str] = {
    "saree": "sari",
    "royal_saree": "royal_sari",
    "banarasi_sari": "banarasi_brocade_sari",
    "banarasi_saree": "banarasi_brocade_sari",
    "banarasi_brocade_saree": "banarasi_brocade_sari",
    "banarasi": "banarasi_brocade_sari",
    "kanchipuram_korvai_sari": "kanchipuram_temple_sari",
    "kanchipuram_korvai_saree": "kanchipuram_temple_sari",
    "kanchipuram_sari": "kanchipuram_temple_sari",
    "kanchipuram_saree": "kanchipuram_temple_sari",
    "kanchipuram_temple_saree": "kanchipuram_temple_sari",
    "kanjeevaram_sari": "kanchipuram_temple_sari",
    "kanjeevaram_saree": "kanchipuram_temple_sari",
    "kanjeevaram": "kanchipuram_temple_sari",
    "nauvari": "nauvari_veeragachche",
    "nauvari_sari": "nauvari_veeragachche",
    "nauvari_saree": "nauvari_veeragachche",
    "veeragachche": "nauvari_veeragachche",
    "panchakacham": "panchakacham_dhoti",
    "panchakacham_veshti": "panchakacham_dhoti",
    "veshti": "panchakacham_dhoti",
    "mundu": "panchakacham_dhoti",
    "pitambara": "royal_pitambara_dhoti",
    "pitambara_dhoti": "royal_pitambara_dhoti",
    "peetambara": "royal_pitambara_dhoti",
    "peetambara_dhoti": "royal_pitambara_dhoti",
    "royal_peetambara_dhoti": "royal_pitambara_dhoti",
    "valkala": "rishi_valkala_bark",
    "valkala_bark": "rishi_valkala_bark",
    "rishi_valkala": "rishi_valkala_bark",
    "bark_robe": "rishi_valkala_bark",
    "gerua_robe": "tapasvi_gerua_robe",
    "saffron_robe": "tapasvi_gerua_robe",
    "sanyasi_robe": "tapasvi_gerua_robe",
    "tapasvi_robe": "tapasvi_gerua_robe",
    "ghagra_choli": "apsara_ghagra_choli",
    "ghagra": "apsara_ghagra_choli",
    "chaniya_choli": "apsara_ghagra_choli",
    "choga": "royal_choga_overcoat",
    "royal_choga": "royal_choga_overcoat",
    "overcoat": "royal_choga_overcoat",
    "angarkha": "royal_angarkha",
    "armor": "armour",
    "chest_armor": "armour",
    "chest_armour": "armour",
    "kavacha": "deva_kavacha",
    "asura_armor": "asura_armour",
    "surya_kavacha": "surya_divya_kavacha",
    "karna_kavacha": "surya_divya_kavacha",
    "devi_corselet": "devi_shakti_corselet",
    "devi_armour": "devi_shakti_corselet",
    "devi_armor": "devi_shakti_corselet",
    "choli": "blouse",
    "uttariya": "angavastra",
    "dupatta": "angavastra",
    "odhani": "angavastra",
    "tiger_skin": "tiger",
    "vyaghra_charma": "tiger",
    "pants": "trousers",
    "pajama": "pyjama",
    "t_shirt": "tshirt",
    "tee": "tshirt",
}


def _normalize_garment_key(name: str) -> str:
    k = re.sub(r"[\s\-]+", "_", str(name or "").strip().lower()).strip("_")
    return re.sub(r"_+", "_", k)


def resolve_garment_name(name: str) -> str:
    """Resolve a garment name or forgiving alias (hyphens/spaces/saree spellings) to its canonical registry key."""
    key = _normalize_garment_key(name)
    if key in GARMENTS:
        return key
    if key in GARMENT_ALIASES and GARMENT_ALIASES[key] in GARMENTS:
        return GARMENT_ALIASES[key]
    if key.endswith("_saree") and (key[:-6] + "_sari") in GARMENTS:
        return key[:-6] + "_sari"
    candidates = sorted(set(GARMENTS.keys()) | set(GARMENT_ALIASES.keys()))
    close = difflib.get_close_matches(key, candidates, n=4, cutoff=0.45)
    resolved_hints = []
    for c in close:
        target = GARMENT_ALIASES.get(c, c)
        label = f"{c!r} (-> {target!r})" if target != c else repr(c)
        if label not in resolved_hints:
            resolved_hints.append(label)
    hint = f" Did you mean: {', '.join(resolved_hints)}?" if resolved_hints else ""
    raise KeyError(
        f"Unknown garment {name!r}.{hint} Available ({len(GARMENTS)}): {sorted(GARMENTS.keys())}"
    )


def register_garment(spec: GarmentSpec, overwrite: bool = True) -> GarmentSpec:
    """Register a declarative `GarmentSpec` once — immediately available in all 4+ views."""
    key = _normalize_garment_key(spec.name)
    if not overwrite and key in GARMENTS:
        raise ValueError(f"Garment {key!r} is already registered.")
    GARMENTS[key] = spec
    return spec


def get_garment(name: str) -> GarmentSpec:
    return GARMENTS[resolve_garment_name(name)]


def list_garments(slot: Optional[str] = None, family: Optional[str] = None) -> List[str]:
    out = []
    for k, sp in GARMENTS.items():
        if slot and sp.slot != slot:
            continue
        if family and sp.family != family:
            continue
        out.append(k)
    return sorted(out)


def _register_builtin_garments() -> None:
    """Pre-register all 16 standard kit garments + 2 custom showcase garments."""
    builtins = [
        # ---- Standard Lower Garments ----
        GarmentSpec("dhoti", slot="lower", family="wrap_drape", length="ankle",
                    pleats=5, border_style="zari_buti", color="#f2f0e6", trim=GOLD,
                    overlap="kachcha", description="Classic pleated Indian dhoti with woven zari border"),
        GarmentSpec("sari", slot="lower", family="wrap_drape", length="ankle",
                    pleats=6, pallu=True, border_style="temple_border", color="#c62828", trim=GOLD,
                    description="Traditional draped sari with nivi pleats, temple border, and shoulder pallu"),
        GarmentSpec("trousers", slot="lower", family="trouser_leg", length="ankle",
                    flare=0.0, border_style="none", color="#3a455c", trim="#2a1f45",
                    description="Tailored full-length trousers"),
        GarmentSpec("pyjama", slot="lower", family="trouser_leg", length="ankle",
                    flare=0.18, border_style="plain", color="#f4efe2", trim="#d8c7a3",
                    description="Relaxed cotton pyjama"),
        GarmentSpec("skirt", slot="lower", family="flared_skirt", length="knee",
                    flare=0.45, pleats=5, border_style="plain", color="#2d6a8e", trim=GOLD,
                    description="Knee-length pleated flared skirt"),
        GarmentSpec("shorts", slot="lower", family="trouser_leg", length="waist",
                    flare=0.08, border_style="none", color="#4e5d4c", trim="#2a1f45",
                    description="Mid-thigh casual shorts"),
        GarmentSpec("tiger", slot="lower", family="wrap_drape", length="knee",
                    pleats=3, border_style="none", color="#e68a24", trim=STROKE_INK, pattern="tiger",
                    description="Shiva's sacred vyaghra-charma tiger-skin wrap"),
        GarmentSpec("lehenga", slot="lower", family="flared_skirt", length="ankle",
                    flare=0.88, pleats=7, pallu=True, border_style="temple_border",
                    color="#b81d48", trim=GOLD, pattern="brocade",
                    description="Royal flared bridal/devotional lehenga with temple border & dupatta"),
        GarmentSpec("salwar", slot="lower", family="trouser_leg", length="ankle",
                    flare=0.42, pleats=4, border_style="zari_buti", color="#e8b84b", trim=GOLD,
                    description="Pleated billowing salwar tapering to zari ankle cuffs"),

        # ---- Standard Upper Garments ----
        GarmentSpec("kurta", slot="upper", family="tunic_top", length="knee",
                    collar="mandarin", sleeve="full", flare=0.14, side_slit=0.45,
                    border_style="zari_buti", color="#e67e22", trim=GOLD,
                    description="Classic knee-length Indian kurta with mandarin collar & side slits"),
        GarmentSpec("tshirt", slot="upper", family="fitted_top", length="hip",
                    collar="round", sleeve="short", border_style="none", color="#3b82b6", trim=CREAM,
                    description="Casual crew-neck short-sleeve t-shirt"),
        GarmentSpec("shirt", slot="upper", family="fitted_top", length="hip",
                    collar="collar_tie", sleeve="full", border_style="plain", color="#e8eef5", trim="#c8d4e3",
                    description="Button-down collared shirt"),
        GarmentSpec("uniform", slot="upper", family="fitted_top", length="hip",
                    collar="collar_tie", sleeve="short", border_style="plain", color="#f5f6fa", trim="#2f4b7c",
                    tie_color="#9e1c24", description="School/academy uniform shirt with tie"),
        GarmentSpec("blouse", slot="upper", family="fitted_top", length="waist",
                    collar="scoop", sleeve="short", border_style="zari_buti", color="#b71c1c", trim=GOLD,
                    description="Fitted choli blouse with scoop neck and zari hem"),

        # ---- Standard Over-Garments ----
        GarmentSpec("shawl", slot="over", family="shawl_stole", length="hip",
                    pallu=True, border_style="zari_buti", color="#6d214f", trim=GOLD, pattern="brocade",
                    description="Woven wool/silk shoulder shawl"),
        GarmentSpec("angavastra", slot="over", family="shawl_stole", length="knee",
                    pallu=True, border_style="temple_border", color="#e9ac42", trim=GOLD,
                    description="Sacred flowing uttariya / angavastra stole"),
    ]
    for sp in builtins:
        register_garment(sp)

    # ---- 2 Brand-New Custom Garments (~5 lines each, auto-generating all 4 views!) ----
    register_garment(GarmentSpec(
        name="royal_angarkha", slot="upper", family="tunic_top", length="knee",
        collar="vneck", sleeve="full", flare=0.82, side_slit=0.22, pleats=6,
        border_style="temple_border", color="#7d1935", trim="#e8be52",
        pattern="brocade", overlap="angarkha",
        description="Royal Rajasthani court flared angarkha with diagonal zari tie-tassels",
    ))
    register_garment(GarmentSpec(
        name="warrior_kavacha_dhoti", slot="upper", family="armor_plate", length="knee",
        collar="mandarin", sleeve="short", flare=0.12, pleats=5,
        border_style="temple_border", color="#c9932c", trim="#fff2b8",
        pattern="scales", armor_style="deva",
        description="Mythic Surya-crested golden kavacha armor + layered pauldrons + crimson war-dhoti",
    ))

    # ---- Unified Multi-View Chest Armour / Kavacha & Ceremonial Royal Sari ----
    register_garment(GarmentSpec(
        name="armour", slot="upper", family="armor_plate", length="hip",
        collar="mandarin", sleeve="short",
        border_style="zari_buti", color="#b9823c", trim=GOLD,
        pattern="scales", armor_style="classic",
        description="Anatomically fitted Kshatriya ribbed cuirass + layered pauldrons + waist tassets",
    ))
    register_garment(GarmentSpec(
        name="asura_armour", slot="upper", family="armor_plate", length="hip",
        collar="mandarin", sleeve="short",
        border_style="plain", color="#a86e2e", trim="#e3b868",
        pattern=None, armor_style="asura",
        description="Heavy Asura forged bronze-iron lamellar cuirass + spiked pauldrons + studded waist tassets",
    ))
    register_garment(GarmentSpec(
        name="deva_kavacha", slot="upper", family="armor_plate", length="hip",
        collar="mandarin", sleeve="short",
        border_style="temple_border", color=GOLD, trim=GOLD_L,
        pattern="scales", armor_style="deva",
        description="Radiant Deva Surya-crested golden kavacha cuirass + lotus pauldrons + temple-border tassets",
    ))
    register_garment(GarmentSpec(
        name="royal_sari", slot="lower", family="wrap_drape", length="ankle",
        pleats=7, pallu=True, border_style="temple_border",
        color="#a8243a", trim=GOLD, pattern="brocade",
        description="Ceremonial royal brocade sari with nivi pleats, temple zari border, and diagonal pleated pallu",
    ))
    # ---- Kit v80.0.0: 9 New Authentic Indian Mythological/Historical Clothes ----
    v80_clothes = [
        GarmentSpec(
            name="nauvari_veeragachche", slot="lower", family="wrap_drape", length="ankle",
            pleats=6, pallu=True, border_style="temple_border",
            color="#b82936", trim=GOLD, contrast_color="#2e5945",
            overlap="kachcha", kachcha_tuck="veeragachche",
            description="Authentic 9-yard Maratha/Deccan warrior-tucked sari with bifurcated kachcha leg drape & temple border",
        ),
        GarmentSpec(
            name="banarasi_brocade_sari", slot="lower", family="wrap_drape", length="ankle",
            pleats=7, pallu=True, border_style="zari_buti",
            color="#a61c2b", trim=GOLD, pattern="banarasi_buta",
            description="Opulent Varanasi crimson-gold silk sari woven with kadhua gold-zari floral buta motifs",
        ),
        GarmentSpec(
            name="kanchipuram_temple_sari", slot="lower", family="wrap_drape", length="ankle",
            pleats=7, pallu=True, border_style="korvai_temple",
            color="#c97a1d", trim=GOLD, contrast_color="#7d162e", pattern="korvai_checks",
            description="South Indian Kanchipuram mulberry silk sari with contrast korvai maroon band & gopuram temple-border hem",
        ),
        GarmentSpec(
            name="panchakacham_dhoti", slot="lower", family="wrap_drape", length="ankle",
            pleats=7, border_style="temple_border",
            color="#f5ecd8", trim=GOLD, contrast_color="#9e2429",
            overlap="kachcha", kachcha_tuck="panchakacham",
            description="Ceremonial 5-tuck Vedic/Vijayanagara panchakacham dhoti with central visiri fan pleats & crimson-gold kara border",
        ),
        GarmentSpec(
            name="royal_pitambara_dhoti", slot="lower", family="wrap_drape", length="ankle",
            pleats=7, border_style="temple_border",
            color="#e6b338", trim=GOLD, contrast_color="#9e2429",
            overlap="kachcha", kachcha_tuck="panchakacham",
            description="Sacred Vishnu/Krishna golden-yellow silk pitambara dhoti with pleated visiri cascade & crimson-gold temple border",
        ),
        GarmentSpec(
            name="kshatriya_angarkha", slot="upper", family="tunic_top", length="knee",
            collar="vneck", sleeve="full", flare=0.52, side_slit=0.32, pleats=5,
            border_style="zari_buti", color="#b83b24", trim=GOLD,
            overlap="angarkha", tie_color="#7c1d28", channavira=True,
            description="Overlapping tied warrior-prince angarkha tunic with side dori tassels & channavira chest harness",
        ),
        GarmentSpec(
            name="rishi_valkala_bark", slot="upper", family="ascetic_drape", length="knee",
            collar="vneck", sleeve="none", pleats=4,
            border_style="plain", color="#9e7448", trim="#6e4b2a",
            contrast_color="#c48e4c", pattern="bark", krishnajina=True,
            description="Textured forest-sage valkala bark-cloth single-shoulder drape with munja waist cord & krishnajina deer-skin sash",
        ),
        GarmentSpec(
            name="tapasvi_gerua_robe", slot="upper", family="ascetic_drape", length="ankle",
            collar="scoop", sleeve="none", pleats=6, pallu=True,
            border_style="plain", color="#cc6224", trim="#8f3b14",
            contrast_color="#e08338",
            description="Layered saffron-ochre gerua ascetic robe with diagonal shoulder fold & cascading ankle drape",
        ),
        GarmentSpec(
            name="apsara_ghagra_choli", slot="lower", family="flared_skirt", length="ankle",
            flare=0.95, pleats=9, pallu=True, border_style="temple_border",
            color="#c93652", trim=GOLD, contrast_color="#e89c38", pattern="floral",
            description="Celestial dancer flared 9-pleat ghagra lehenga with auto-matched embroidered choli & flowing odhani",
        ),
        GarmentSpec(
            name="royal_choga_overcoat", slot="over", family="coat_over", length="ankle",
            collar="vneck", sleeve="full", flare=0.45,
            border_style="zari_buti", color="#4a2342", trim=GOLD,
            contrast_color="#8c2334", pattern="brocade",
            description="Epic royal court open-front choga overcoat in plum-wine brocade with zari lapels & crimson silk lining",
        ),
    ]
    for sp in v80_clothes:
        register_garment(sp)

    # ---- Kit v80.0.0: 6 New Authentic Indian Armours (Varman / Kavacha) ----
    v80_armours = [
        GarmentSpec(
            name="surya_divya_kavacha", slot="upper", family="armor_plate", length="hip",
            collar="mandarin", sleeve="short", border_style="temple_border",
            color="#e3b142", trim=GOLD_L, pattern="scales", armor_style="surya_divya",
            description="Karna's radiant Surya Divya Kavacha golden chestplate with 12-ray embossed sun-disc mandala & solar pauldrons",
        ),
        GarmentSpec(
            name="varman_lamellar", slot="upper", family="armor_plate", length="hip",
            collar="mandarin", sleeve="short", border_style="zari_buti",
            color="#b07b38", trim=GOLD, contrast_color="#7d2424",
            pattern="lamellar", armor_style="varman_lamellar", channavira=True,
            description="Mahabharata Varman overlapping gilded bronze/leather lamellar plate armour with channavira cross-straps",
        ),
        GarmentSpec(
            name="charma_cuirass", slot="upper", family="armor_plate", length="hip",
            collar="round", sleeve="short", border_style="plain",
            color="#7d4a2b", trim="#d49b42", contrast_color="#59331c",
            pattern=None, armor_style="charma_cuirass",
            description="Studded Kshatriya boiled war-hide charma cuirass with brass rivets, cross-lacing & bronze-rimmed pauldrons",
        ),
        GarmentSpec(
            name="asura_spiked_kavacha", slot="upper", family="armor_plate", length="hip",
            collar="mandarin", sleeve="short", border_style="plain",
            color="#5e3946", trim="#c4863c", contrast_color="#3e2430",
            pattern=None, armor_style="asura_spiked",
            description="Ribbed warm-sepia/plum-bronze Asura demon war-plate with multi-spiked shoulder pauldrons & jagged tassets (zero pure black)",
        ),
        GarmentSpec(
            name="devi_shakti_corselet", slot="upper", family="armor_plate", length="waist",
            collar="scoop", sleeve="short", border_style="temple_border",
            color="#a82032", trim=GOLD, contrast_color="#e0b44a",
            pattern="brocade", armor_style="devi_shakti",
            description="Ornate crimson-gold filigree warrior-goddess breastplate corselet with lotus peplum designed to layer over a sari",
        ),
        GarmentSpec(
            name="sainik_scale_mail", slot="upper", family="armor_plate", length="hip",
            collar="round", sleeve="half", border_style="plain",
            color="#9c7a44", trim="#d9a84e", contrast_color="#6e5334",
            pattern="quilted", armor_style="sainik_scale",
            description="Epic infantry quilted kurpasaka padded tunic overlaid with interlocking brass scale-mail chest guard",
        ),
    ]
    for sp in v80_armours:
        register_garment(sp)

    # ---- Kit v98.0.0: 12 De-Cluttered, S-Curve Indian Clothing Varieties ----
    if _cv98 is not None:
        for _vkey, _vmeta in _cv98.CLOTHES_VARIETIES.items():
            _vpal = _vmeta["palette"]
            register_garment(GarmentSpec(
                name=_vkey,
                slot=_vmeta["slot"],
                family="wrap_drape" if _vmeta["slot"] == "lower" else "tunic_top",
                length="ankle",
                pleats=4,
                pallu=(_vmeta["category"] in ("sari", "royal", "celestial")),
                border_style="plain",
                color=_vpal["primary"],
                trim=_vpal["trim"],
                contrast_color=_vpal.get("secondary"),
                description=_vmeta["description"],
            ))



_register_builtin_garments()


# ---------------------------------------------------------------------------
# Primary Multi-View Synthesis Entry Point
# ---------------------------------------------------------------------------
def render_garment(
    spec_or_name: Union[GarmentSpec, str],
    view: str = "front",
    facing: int = 1,
    gender: str = "male",
    build: float = 1.0,
    legs: Optional[dict] = None,
    cloth_sway: float = 0.0,
    pallu_sway: float = 0.0,
    color: Optional[str] = None,
    trim: Optional[str] = None,
    pattern: Optional[str] = "__KEEP__",
    uid: Optional[str] = None,
    pallu: Optional[bool] = None,
    auto_blouse: bool = True,
    stride: float = 0.0,
    kick_phase: float = 0.0,
) -> Tuple[str, str]:
    """Synthesize `(back_svg, front_svg)` for ANY `GarmentSpec` in Front, 3/4 R/L, or Side R/L.

    Parameters
    ----------
    spec_or_name : GarmentSpec | str
        Either a registered garment name in `GARMENTS` or an inline `GarmentSpec`.
    view : str
        "front" | "three_quarter" (or "3_4") | "side"
    facing : int
        +1 (facing right, canonical) or -1 (facing left, cleanly mirrored).
    gender : str
        "male" | "female"
    build : float
        Body build multiplier (0.72 .. 1.35, default 1.0).
    legs : dict | None
        Optional `crayon_human.Figure` legs stride dict (drives side-view knee push & leg tubes).
    cloth_sway : float
        Horizontal cloth motion sway (-2.0 .. +2.0).
    pallu_sway : float
        Trailing pallu/shawl wave sway (-2.0 .. +2.0).
    color, trim, pattern : optional runtime overrides.

    Returns
    -------
    (back_svg, front_svg) : tuple[str, str]
    """
    spec = get_garment(spec_or_name) if isinstance(spec_or_name, str) else spec_or_name
    if pallu is not None and spec.pallu != bool(pallu):
        spec = replace(spec, pallu=bool(pallu))
    v_norm = _normalize_view(view)
    fd = _safe_facing(facing, 1)
    uid_use = uid or _next_uid(spec.name[:4])

    col = color or spec.color
    tr = trim or spec.trim
    pat = spec.pattern if pattern == "__KEEP__" else pattern

    c_sw = _safe_float(cloth_sway, 0.0)
    p_sw = _safe_float(pallu_sway, 0.0)
    st_v = _safe_float(stride, 0.0)
    kp_v = _safe_float(kick_phase, 0.0)
    env = build_envelope(
        view=v_norm,
        gender=gender,
        build=_safe_float(build, 1.0),
        legs=legs,
        cloth_sway=c_sw * (fd if v_norm != "front" else 1.0),
        pallu_sway=p_sw * (fd if v_norm != "front" else 1.0),
        stride=st_v * (fd if v_norm != "front" else 1.0),
        kick_phase=kp_v,
    )

    v98_style = _V98_CLEAN_UPGRADE_MAP.get(spec.name)
    if _cv98 is not None and v98_style is not None:
        v98_pal = _v98_palette_for_spec(spec, color, trim)
        return _cv98.render_clothes_variety(
            v98_style,
            view=v_norm,
            facing=fd,
            palette=v98_pal or None,
            phase=0.0,
            uid=uid_use,
            gender=gender,
            build=_safe_float(build, 1.0),
            cloth_sway=c_sw,
            pallu_sway=p_sw,
            stride=st_v,
        )

    pat_defs, fill_ref = _make_pattern(pat, col, tr, uid_use)
    synth_fn = _FAMILY_DISPATCH[spec.family]
    back_svg, front_svg = synth_fn(env, spec, fill_ref, col, tr, uid_use)

    # Guarantee zero bare upper torso for sari / royal_sari across front, 3/4, and side views
    if auto_blouse and _is_sari_spec(spec):
        choli_spec = _make_sari_choli_spec(spec, col, tr)
        ch_far, ch_torso, ch_near = _synth_fitted_top_parts(
            env, choli_spec, choli_spec.color, choli_spec.color, tr, f"{uid_use}_ch"
        )
        back_svg = ch_far + back_svg
        front_svg = ch_torso + ch_near + front_svg

    if pat_defs:
        front_svg = pat_defs + front_svg

    if v_norm in ("three_quarter", "side") and fd < 0:
        back_svg, front_svg = _mirror_wrap(back_svg, front_svg, fd, cx=540.0)

    return back_svg, front_svg


def render_outfit(
    specs_or_names: Sequence[Union[GarmentSpec, str]],
    view: str = "front",
    facing: int = 1,
    gender: str = "male",
    build: float = 1.0,
    legs: Optional[dict] = None,
    cloth_sway: float = 0.0,
    pallu_sway: float = 0.0,
    stride: float = 0.0,
    kick_phase: float = 0.0,
) -> Tuple[str, str]:
    """Render a layered outfit (automatically sorted lower -> upper -> over) as `(back_svg, front_svg)`."""
    slot_order = {"lower": 0, "upper": 1, "over": 2}
    resolved = [get_garment(s) if isinstance(s, str) else s for s in specs_or_names]
    resolved.sort(key=lambda sp: slot_order.get(sp.slot, 1))

    has_upper = any(sp.slot == "upper" for sp in resolved)
    backs, fronts = [], []
    for sp in resolved:
        b, f = render_garment(
            sp,
            view=view,
            facing=facing,
            gender=gender,
            build=build,
            legs=legs,
            cloth_sway=cloth_sway,
            pallu_sway=pallu_sway,
            auto_blouse=(not has_upper),
            stride=stride,
            kick_phase=kick_phase,
        )
        if b:
            backs.append(b)
        if f:
            fronts.append(f)
    return "".join(backs), "".join(fronts)


def _spec_covers_lower(spec: GarmentSpec) -> bool:
    """Return True when `spec` renders a full lower garment that replaces `crayon_human.Figure`'s default dhoti."""
    v98_style = _V98_CLEAN_UPGRADE_MAP.get(spec.name)
    if _cv98 is not None and v98_style in _cv98.CLOTHES_VARIETIES:
        if _cv98.CLOTHES_VARIETIES[v98_style].get("covers_lower"):
            return True
    return (
        spec.slot == "lower"
        or spec.family == "ascetic_drape"
        or (spec.family == "armor_plate" and spec.length in ("knee", "ankle"))
    )


def _clear_base_lower_on_figure(fig) -> bool:
    """Suppress `crayon_human.Figure`'s pre-built default lower garment (`fig.lower='dhoti'`) so it never bleeds behind hems."""
    if getattr(fig, "_ge_base_lower_cleared", False):
        return False
    base_lower = getattr(fig, "lower", None)
    if base_lower is None or str(base_lower).strip().lower() == "none":
        try:
            setattr(fig, "_ge_base_lower_cleared", True)
        except Exception:
            pass
        return False
    # If crayon_human already skipped legacy lower via _ge_lower, don't clear newly added garment_engine chunks
    if not getattr(fig, "_ge_lower", None):
        layers = getattr(fig, "layers", None)
        if isinstance(layers, dict):
            if "lower2" in layers and isinstance(layers["lower2"], list):
                layers["lower2"].clear()
            if getattr(fig, "pose", None) == "seat" and "lower" in layers and isinstance(layers["lower"], list):
                layers["lower"].clear()
    try:
        fig.lower = "none"
    except Exception:
        pass
    try:
        setattr(fig, "_ge_base_lower_cleared", True)
    except Exception:
        pass
    return True


def composite_on_figure(
    fig,
    specs_or_names: Union[GarmentSpec, str, Sequence[Union[GarmentSpec, str]]],
    cloth_sway: Optional[float] = None,
    pallu_sway: Optional[float] = None,
    clear_base_lower: bool = True,
    stride: Optional[float] = None,
    kick_phase: Optional[float] = None,
) -> None:
    """Composite one or more `GarmentSpec` clothes cleanly onto a `crayon_human.Figure` mannequin.

    Automatically clears `crayon_human.Figure`'s default white `fig.lower="dhoti"` bleed when
    compositing any lower or full-body garment (`clear_base_lower=True`), reads `view`, `facing`,
    `gender`, `build`, `legs`, `cloth_sway`, `pallu_sway`, `stride`, and `kick_phase` from `fig`,
    and injects `back_svg` / `front_svg` into the exact depth-sorted Figure layers.
    """
    if not hasattr(fig, "add") and hasattr(fig, "main"):
        fig = fig.main
    items = [specs_or_names] if isinstance(specs_or_names, (GarmentSpec, str)) else list(specs_or_names)
    slot_order = {"lower": 0, "upper": 1, "over": 2}
    resolved = [get_garment(s) if isinstance(s, str) else s for s in items]
    resolved.sort(key=lambda sp: slot_order.get(sp.slot, 1))

    if clear_base_lower and any(_spec_covers_lower(sp) for sp in resolved):
        _clear_base_lower_on_figure(fig)

    view = getattr(fig, "view", "front") or "front"
    facing = _safe_facing(getattr(fig, "facing", 1), 1)
    gender = getattr(fig, "gender", "male")
    base_sw = 126.0 if gender == "female" else 148.0
    build = _safe_float(getattr(fig, "sw", base_sw), base_sw) / base_sw
    legs = getattr(fig, "legs", None)
    c_sway = _safe_float(getattr(fig, "cloth_sway", 0.0) if cloth_sway is None else cloth_sway, 0.0)
    p_sway = _safe_float(getattr(fig, "pallu_sway", 0.0) if pallu_sway is None else pallu_sway, 0.0)
    st_val = _safe_float(getattr(fig, "stride", 0.0) if stride is None else stride, 0.0)
    kp_val = _safe_float(getattr(fig, "kick_phase", 0.0) if kick_phase is None else kick_phase, 0.0)

    has_upper = any(sp.slot == "upper" for sp in resolved)
    for sp in resolved:
        v98_style = _V98_CLEAN_UPGRADE_MAP.get(sp.name)
        if _cv98 is not None and v98_style is not None:
            v_norm = _normalize_view(view)
            fd = _safe_facing(facing, 1)
            v98_pal = _v98_palette_for_spec(sp)
            v98_layers = _cv98.render_clothes_variety_layers(
                v98_style,
                view=v_norm,
                facing=fd,
                palette=v98_pal or None,
                phase=0.0,
                uid=_next_uid(sp.name[:4]),
                gender=gender,
                build=build,
                cloth_sway=c_sway,
                pallu_sway=p_sway,
                stride=st_val,
            )
            if v98_layers.get("back"):
                fig.add("back", v98_layers["back"])
            if v98_layers.get("lower"):
                fig.add("lower2", v98_layers["lower"])
            if v98_layers.get("upper"):
                fig.add("arms" if v_norm == "front" else "upper", v98_layers["upper"])
            if v98_layers.get("over"):
                fig.add("front", v98_layers["over"])
            continue

        # When a lower garment (sari/lehenga) has a shoulder pallu, split the pallu into the
        # 'front' layer so it drapes naturally OVER any blouse/upper garment!
        if sp.slot == "lower" and sp.pallu:
            sp_base = replace(sp, pallu=False)
            b_svg, f_svg = render_garment(
                sp_base, view=view, facing=facing, gender=gender, build=build,
                legs=legs, cloth_sway=c_sway, pallu_sway=p_sway, auto_blouse=False,
                stride=st_val, kick_phase=kp_val,
            )
            if b_svg:
                fig.add("back", b_svg)
            if f_svg:
                fig.add("lower2", f_svg)

            v_norm = _normalize_view(view)
            fd = _safe_facing(facing, 1)
            env = build_envelope(
                view=v_norm, gender=gender, build=build, legs=legs,
                cloth_sway=c_sway * (fd if v_norm != "front" else 1.0),
                pallu_sway=p_sway * (fd if v_norm != "front" else 1.0),
                stride=st_val * (fd if v_norm != "front" else 1.0),
                kick_phase=kp_val,
            )
            # Auto-blouse: whenever sari / royal_sari is composited without an explicit upper,
            # automatically render a fitted matching choli with zari sleeve border (zero bare torso!).
            if (not has_upper) and _is_sari_spec(sp):
                choli_spec = _make_sari_choli_spec(sp, sp.color, sp.trim)
                ch_far, ch_torso, ch_near = _synth_fitted_top_parts(
                    env, choli_spec, choli_spec.color, choli_spec.color, sp.trim, _next_uid("choli")
                )
                if v_norm in ("three_quarter", "side") and fd < 0:
                    ch_far, ch_torso = _mirror_wrap(ch_far, ch_torso, fd, cx=540.0)
                    _, ch_near = _mirror_wrap("", ch_near, fd, cx=540.0)
                if ch_far:
                    fig.add("arms_back", ch_far)
                if ch_torso:
                    fig.add("arms" if v_norm == "front" else "upper", ch_torso)
                if ch_near:
                    fig.add("arms", ch_near)

            pb, pf = _render_pallu(env, sp, sp.color, sp.trim, _next_uid("pal"))
            if v_norm in ("three_quarter", "side") and fd < 0:
                pb, pf = _mirror_wrap(pb, pf, fd, cx=540.0)
            if pb:
                fig.add("back", pb)
            if pf:
                fig.add("front", pf)
            continue

        # Split armor_plate cleanly into depth-sorted layers so cuirass/tassets sit in `upper`
        # (never hiding the near arm in 3/4 or side view) while pauldrons wrap `arms_back` & `arms`!
        if sp.family == "armor_plate":
            v_norm = _normalize_view(view)
            fd = _safe_facing(facing, 1)
            uid_use = _next_uid(sp.name[:4])
            env = build_envelope(
                view=v_norm, gender=gender, build=build, legs=legs,
                cloth_sway=c_sway * (fd if v_norm != "front" else 1.0),
                pallu_sway=p_sway * (fd if v_norm != "front" else 1.0),
                stride=st_val * (fd if v_norm != "front" else 1.0),
                kick_phase=kp_val,
            )
            pat_defs, fill_ref = _make_pattern(sp.pattern, sp.color, sp.trim, uid_use)
            dh_back, far_pld, torso_arm, near_pld = _synth_armor_plate_parts(
                env, sp, fill_ref, sp.color, sp.trim, uid_use
            )
            if pat_defs:
                torso_arm = pat_defs + torso_arm
            if v_norm in ("three_quarter", "side") and fd < 0:
                dh_back, far_pld = _mirror_wrap(dh_back, far_pld, fd, cx=540.0)
                torso_arm, near_pld = _mirror_wrap(torso_arm, near_pld, fd, cx=540.0)
            if dh_back:
                fig.add("back", dh_back)
            if far_pld:
                fig.add("arms_back", far_pld)
            if torso_arm:
                # In front view, crayon_human._arms draws a bare-skin deltoid bridge in `arms`,
                # so place the front cuirass in `arms` (before pauldrons) to cover it cleanly;
                # in 3/4 and side views, keep the cuirass in `upper` so the near arm hangs naturally in front!
                fig.add("arms" if v_norm == "front" else "upper", torso_arm)
            if near_pld:
                fig.add("arms", near_pld)
            continue

        b_svg, f_svg = render_garment(
            sp,
            view=view,
            facing=facing,
            gender=gender,
            build=build,
            legs=legs,
            cloth_sway=c_sway,
            pallu_sway=p_sway,
            auto_blouse=(not has_upper),
            stride=st_val,
            kick_phase=kp_val,
        )
        if b_svg:
            if sp.slot == "upper":
                back_layer = "arms_back"
            elif sp.family == "trouser_leg":
                back_layer = "lower"
            else:
                back_layer = "back"
            fig.add(back_layer, b_svg)
        if f_svg:
            if sp.slot == "lower":
                fig.add("lower2", f_svg)
            elif sp.slot == "upper":
                # Place sleeved/armored tops (and front-view ascetic single-shoulder drapes) on 'arms'
                # so sleeves/shoulder straps wrap seamlessly over the deltoid bridge
                v_norm_u = _normalize_view(view)
                target_layer = (
                    "arms"
                    if (sp.sleeve != "none" or sp.family == "armor_plate" or (sp.family == "ascetic_drape" and v_norm_u == "front"))
                    else "upper"
                )
                fig.add(target_layer, f_svg)
            else:
                fig.add("front", f_svg)


def dress_figure(
    fig,
    *garment_names: Union[GarmentSpec, str, Sequence[Union[GarmentSpec, str]]],
    clear_base_lower: bool = True,
    cloth_sway: Optional[float] = None,
    pallu_sway: Optional[float] = None,
    stride: Optional[float] = None,
    kick_phase: Optional[float] = None,
):
    """One-liner ergonomic helper to dress a `crayon_human.Figure` in 1 line and return `fig`.

    Accepts variadic garment names/specs (or a single sequence), automatically clears default
    `fig.lower='dhoti'` bleed when any lower/full-body garment is composited, resolves forgiving
    garment aliases, and returns `fig` for fluent chaining:
        `svg = dress_figure(Figure('sita', gender='female', view='3/4'), 'kanchipuram_korvai_sari').svg()`
    """
    flat: List[Union[GarmentSpec, str]] = []
    for item in garment_names:
        if isinstance(item, (GarmentSpec, str)):
            flat.append(item)
        else:
            flat.extend(item)
    if flat:
        composite_on_figure(
            fig,
            flat,
            cloth_sway=cloth_sway,
            pallu_sway=pallu_sway,
            clear_base_lower=clear_base_lower,
            stride=stride,
            kick_phase=kick_phase,
        )
    return fig


# ---------------------------------------------------------------------------
# Kit v95.0.0 USAGE_NOTES (38 Registered Authentic Indian Clothes & Armours)
# ---------------------------------------------------------------------------
USAGE_NOTES = {
    "module": "garment_engine.py",
    "version": "95.0.0",
    "summary": (
        "Unified parametric multi-view clothing & Indian mythological armour engine "
        "(Front, 3/4 R/L, Side R/L) with zero-bleed base-lower clearing, fluid motion-safe "
        "saree/dhoti hems, forgiving garment/view aliases + difflib hints, and 1-line dress_figure()."
    ),
    "v95_upgrades": [
        "Automatic lower-dhoti bleed clearing in composite_on_figure(..., clear_base_lower=True) across front/3/4/side",
        "Fluid motion-safe saree/dhoti/skirt hems driven by stride, cloth_sway, and kick_phase with full NaN/Inf safety",
        "Forgiving garment & view alias resolution (e.g., kanchipuram_korvai_sari, saree, 3/4, profile) + difflib typo hints",
        "One-liner dress_figure(fig, *garment_names, clear_base_lower=True) fluent helper",
        "Added royal_pitambara_dhoti (Vishnu/Krishna golden silk pitambara dhoti)",
    ],
    "new_v80_clothes": [
        "nauvari_veeragachche",
        "banarasi_brocade_sari",
        "kanchipuram_temple_sari",
        "panchakacham_dhoti",
        "royal_pitambara_dhoti",
        "kshatriya_angarkha",
        "rishi_valkala_bark",
        "tapasvi_gerua_robe",
        "apsara_ghagra_choli",
        "royal_choga_overcoat",
    ],
    "new_v80_armours": [
        "surya_divya_kavacha",
        "varman_lamellar",
        "charma_cuirass",
        "asura_spiked_kavacha",
        "devi_shakti_corselet",
        "sainik_scale_mail",
    ],
    "aliases": dict(GARMENT_ALIASES),
    "families": list(VALID_FAMILIES),
    "armor_styles": [s for s in VALID_ARMOR_STYLES if s],
    "patterns": [p for p in VALID_PATTERNS if p],
    "borders": list(VALID_BORDERS),
    "quick_examples": [
        "dress_figure(Figure('sita', gender='female', view='3/4'), 'kanchipuram_korvai_sari').svg()",
        "dress_figure(Figure('krishna', gender='male', view='front'), 'royal_pitambara_dhoti', 'angavastra').svg()",
        "composite_on_figure(fig, ['nauvari_veeragachche', 'devi_shakti_corselet'])",
        "composite_on_figure(fig, ['rishi_valkala_bark'])  # auto-clears default white fig.lower='dhoti'",
        "render_garment('banarasi_brocade_sari', view='side', facing=1, cloth_sway=0.8, stride=0.6, kick_phase=0.4)",
    ],
}
