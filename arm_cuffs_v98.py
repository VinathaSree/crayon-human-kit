"""Sculpted Cylindrical 3D Arm/Bicep Cuffs (Keyura/Angada) & Wrist Cuffs (Kankana) (v98.0.0).

Replaces legacy flat oval/trapezoid armlets and wrist bands with 8 distinct,
uncluttered, 3D-wrapped Indian mythological cuff varieties across ``front``,
``3/4`` (``three_quarter``), and ``side`` views:

1. ``lotus_keyura_royal``    — Curved pointed lotus-crest gold armlet + clean royal wrist cuff
2. ``devi_filigree_angada``  — Delicate sculpted gold-and-pearl scalloped bicep cuff + stacked thin bangles
3. ``rudraksha_naga_band``   — Organic warm-terracotta rudraksha bead coil / subtle coiled serpent band
4. ``kshatriya_war_vambrace``— Beveled bronze-gold warrior bicep guard + tapered wrist vambrace
5. ``asura_spiked_cuff``     — Sweeping curved-wing obsidian-bronze armlet & clawed wrist guard
6. ``surya_ray_armlet``      — Sunlit gold band with clean crescent/ray crest + solar wrist cuff
7. ``vanara_temple_band``    — Thick hammered antique-gold bicep band & matching temple kada
8. ``sage_kusha_cord``       — Natural woven kusha/terracotta sacred thread band & wrist raksha

Every cuff follows cylindrical arm-wrap curvature along the limb contour,
features clean 2-tone cel shading, 1 crisp focal gem or sculpted lotus/wing
crest that rotates in 2.5D across ``front`` / ``3/4`` / ``side``, and casts
a warm-sepia contact shadow onto the skin beneath.

Strictly obeys the warm grainy Shin-chan crayon palette:
- 0 pure black
- 0 pure white
- 0 neon RGB
- 0 cold cyan (175-205 deg, S > 0.55)
"""

from __future__ import annotations

import html
import math
from typing import Any, Dict, Optional, Sequence, Tuple

__all__ = [
    "ARM_CUFF_VARIETIES",
    "SUPPORTED_VIEWS",
    "USAGE_NOTES",
    "resolve_arm_cuff_variety",
    "render_bicep_cuff",
    "render_wrist_cuff",
    "render_arm_cuffs_catalog_sheet",
]

# ---------------------------------------------------------------------------
# Warm Grainy Shin-chan Crayon Palette (Palette-Audit 10.00/10 Strict)
# ---------------------------------------------------------------------------
INK_OUT = "#2a1f45"
INK_DEEP = "#1f1840"
SEPIA_SHADOW = "#5c3924"
SEPIA_SOFT = "#784c31"
WARM_SPEC = "#f8e8c0"
PEARL_CREAM = "#f4ebd6"
PEARL_SHADE = "#d8c9a8"

# Royal / Sunlit / Antique Gold
GOLD_MAIN = "#e0b44a"
GOLD_LIGHT = "#f5dc96"
GOLD_SHADE = "#a87926"
GOLD_DEEP = "#754e16"

SUN_GOLD = "#ebb83f"
SUN_LIGHT = "#fae39e"
SUN_SHADE = "#b87a1d"

ANTIQUE_GOLD = "#cfa042"
ANTIQUE_LIGHT = "#ebca7c"
ANTIQUE_SHADE = "#8c611c"
ANTIQUE_COPPER = "#b06d30"

# Bronze / Warrior Vambrace
BRONZE_MAIN = "#bd833e"
BRONZE_LIGHT = "#e3b978"
BRONZE_SHADE = "#7d4e1e"
LEATHER_STRAP = "#6e4226"

# Asura Obsidian-Bronze
ASURA_MAIN = "#4a2c3e"
ASURA_LIGHT = "#784e66"
ASURA_SHADE = "#2e1a28"
ASURA_BRASS = "#c7943e"
ASURA_BRASS_HI = "#ebd088"
ASURA_CRIMSON = "#b83330"

# Gems & Lac (Warm, Non-Neon, Non-Cyan)
RUBY_MAIN = "#c43832"
RUBY_HI = "#f0a28a"
RUBY_SHADE = "#82201d"
JADE_MAIN = "#467a54"
JADE_LIGHT = "#6fa37c"
JADE_SHADE = "#2e5439"
LAC_VERMILION = "#c24433"
LAC_SHADE = "#8a291e"

# Rudraksha & Naga
RUDRA_MAIN = "#8f4c26"
RUDRA_LIGHT = "#bf7645"
RUDRA_SHADE = "#592b12"
NAGA_JADE = "#487354"
NAGA_LIGHT = "#719e7a"
NAGA_SHADE = "#2d4d37"

# Sage Kusha & Sacred Thread
KUSHA_MAIN = "#c79e52"
KUSHA_LIGHT = "#e3c584"
KUSHA_SHADE = "#8c672b"
OCHRE_CORD = "#c96e2c"
OCHRE_SHADE = "#8c4416"

# Catalog Sheet Backdrop
BG_PARCHMENT = "#f4ead6"
BG_CARD = "#faf2e1"
BG_HEADER = "#e6d5b8"
SKIN_DEMO = "#e0a878"
SKIN_DEMO_LIGHT = "#f2c8a2"
SKIN_DEMO_SHADE = "#b3744a"

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "three_quarter", "side")

# ---------------------------------------------------------------------------
# Public Catalog of 8 Sculpted Arm & Wrist Cuff Varieties
# ---------------------------------------------------------------------------
ARM_CUFF_VARIETIES: Dict[str, Dict[str, Any]] = {
    "lotus_keyura_royal": {
        "label": "Lotus Keyura (Royal)",
        "sanskrit": "Padma-Keyura & Ratna-Kankana",
        "description": "Curved pointed lotus-crest gold armlet with single ruby cabochon and clean beveled wrist cuff.",
        "bicep_height_ratio": 0.44,
        "wrist_height_ratio": 0.42,
        "recommended_for": ("vishnu", "rama", "krishna", "indra", "brahma", "deva", "king"),
    },
    "devi_filigree_angada": {
        "label": "Devi Filigree Angada",
        "sanskrit": "Suvarna-Angada & Kankana-Valaya",
        "description": "Delicate sculpted gold-and-pearl scalloped bicep cuff paired with stacked thin gold & vermilion bangles.",
        "bicep_height_ratio": 0.46,
        "wrist_height_ratio": 0.48,
        "recommended_for": ("durga", "lakshmi", "parvati", "saraswati", "sita", "radha", "kali", "devi"),
    },
    "rudraksha_naga_band": {
        "label": "Rudraksha & Naga Band",
        "sanskrit": "Rudraksha-Keyura & Naga-Valaya",
        "description": "Organic warm-terracotta rudraksha bead coil with subtle coiled serpent accent and matching wrist band.",
        "bicep_height_ratio": 0.42,
        "wrist_height_ratio": 0.40,
        "recommended_for": ("shiva", "rudra", "bhairava", "virabhadra", "nandi", "ascetic"),
    },
    "kshatriya_war_vambrace": {
        "label": "Kshatriya War Vambrace",
        "sanskrit": "Bahu-Trana & Prakoshtha-Kavacha",
        "description": "Beveled bronze-gold warrior bicep guard with central ridge and tapered forearm-wrist vambrace.",
        "bicep_height_ratio": 0.50,
        "wrist_height_ratio": 0.62,
        "recommended_for": ("arjuna", "bhishma", "lakshmana", "kartikeya", "abhimanyu", "warrior", "kshatriya"),
    },
    "asura_spiked_cuff": {
        "label": "Asura Spiked Cuff",
        "sanskrit": "Danava-Keyura & Nakha-Kankana",
        "description": "Sweeping curved-wing obsidian-bronze armlet with crimson focal gem and clawed obsidian-bronze wrist guard.",
        "bicep_height_ratio": 0.52,
        "wrist_height_ratio": 0.54,
        "recommended_for": ("ravana", "kumbhakarna", "mahishasura", "raktabija", "indrajit", "asura", "duryodhana"),
    },
    "surya_ray_armlet": {
        "label": "Surya Ray Armlet",
        "sanskrit": "Surya-Keyura & Arka-Kankana",
        "description": "Sunlit gold band crowned with a crisp solar crescent and three sculpted rays plus matching wrist cuff.",
        "bicep_height_ratio": 0.46,
        "wrist_height_ratio": 0.44,
        "recommended_for": ("surya", "karna", "agni", "aditya", "chandra"),
    },
    "vanara_temple_band": {
        "label": "Vanara Temple Band",
        "sanskrit": "Sthula-Kada & Temple Band",
        "description": "Thick hammered antique-gold bicep band with sculptural bevels and heavy matching temple wrist kada.",
        "bicep_height_ratio": 0.48,
        "wrist_height_ratio": 0.46,
        "recommended_for": ("hanuman", "sugriva", "vali", "angada", "bhima", "vanara"),
    },
    "sage_kusha_cord": {
        "label": "Sage Kusha Cord",
        "sanskrit": "Kusha-Bandha & Raksha-Sutra",
        "description": "Natural woven kusha-grass and warm terracotta sacred thread band with knotted wrist raksha.",
        "bicep_height_ratio": 0.34,
        "wrist_height_ratio": 0.34,
        "recommended_for": ("narada", "vasishta", "vishwamitra", "durvasa", "vyasa", "valmiki", "sage", "rishi"),
    },
}

USAGE_NOTES = (
    "arm_cuffs_v98.py exports render_bicep_cuff(), render_wrist_cuff(), "
    "resolve_arm_cuff_variety(), ARM_CUFF_VARIETIES, and render_arm_cuffs_catalog_sheet(). "
    "Local cuff coordinates expect angle_deg = degrees(atan2(dy, dx)) - 90 so -y points "
    "proximally toward the shoulder/elbow and +y points distally toward the elbow/wrist. "
    "All numeric inputs are NaN/Inf-guarded and all colors pass palette_audit --strict --strict-fx."
)


# ---------------------------------------------------------------------------
# Numeric & View Sanitizers (NaN / Inf Safe)
# ---------------------------------------------------------------------------
def _fin(val: Any, default: float = 0.0) -> float:
    """Return a finite float, falling back to *default* for None/NaN/Inf."""
    try:
        f = float(val)
        return f if math.isfinite(f) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, _fin(val, lo)))


def _norm_view(view: Optional[str]) -> str:
    v = (str(view or "front")).strip().lower()
    if v in ("3/4", "three_quarter", "three-quarter", "tq", "34"):
        return "three_quarter"
    if v in ("side", "profile", "left", "right"):
        return "side"
    return "front"


def _norm_facing(facing: Any) -> int:
    f = _fin(facing, 1.0)
    return -1 if f < 0 else 1


def _view_shift(view: str, facing: int, rx: float) -> float:
    """Horizontal 2.5D cylindrical offset for the centerpiece gem/crest."""
    if view == "side":
        return facing * rx * 0.32
    if view == "three_quarter":
        return facing * rx * 0.20
    return 0.0


def _view_bow(view: str, rx: float) -> float:
    """Cylindrical downward arc curvature across the front of the limb."""
    if view == "side":
        return rx * 0.24
    if view == "three_quarter":
        return rx * 0.28
    return rx * 0.30


# ---------------------------------------------------------------------------
# Auto-Selection Resolver (100% Backward Compatible with crayon_human.py)
# ---------------------------------------------------------------------------
def resolve_arm_cuff_variety(
    armlet: Optional[str] = "gold",
    jewelry: Sequence[str] = (),
    uid: str = "",
    upper: Optional[str] = None,
    lower: Optional[str] = None,
    gender: str = "male",
    trim: Optional[str] = None,
    style_hint: Optional[str] = None,
) -> str:
    """Resolve the best arm/wrist cuff variety from character or explicit inputs."""
    for cand in (style_hint, armlet):
        if cand:
            key = str(cand).strip().lower()
            if key in ARM_CUFF_VARIETIES:
                return key

    arm_low = str(armlet or "").strip().lower()
    uid_low = str(uid or "").strip().lower()
    low_garment = str(lower or "").strip().lower()
    up_garment = str(upper or "").strip().lower()
    gen_low = str(gender or "male").strip().lower()
    jew_set = {str(j).strip().lower() for j in (jewelry or ())}

    # Explicit legacy aliases
    if arm_low in ("serpent", "naga", "rudraksha", "shiva"):
        return "rudraksha_naga_band"
    if arm_low in ("asura", "spiked", "obsidian", "ravana", "demon"):
        return "asura_spiked_cuff"
    if arm_low in ("surya", "sun", "solar", "karna"):
        return "surya_ray_armlet"
    if arm_low in ("warrior", "kshatriya", "vambrace", "bronze", "armor"):
        return "kshatriya_war_vambrace"
    if arm_low in ("vanara", "hanuman", "temple", "kada"):
        return "vanara_temple_band"
    if arm_low in ("sage", "kusha", "rishi", "cord", "thread", "ascetic"):
        return "sage_kusha_cord"
    if arm_low in ("devi", "filigree", "goddess", "pearl", "regal"):
        return "devi_filigree_angada"

    # Character & garment heuristics
    if low_garment == "tiger" or any(
        uid_low.startswith(p) or p in uid_low
        for p in ("shiva", "rudra", "bhairav", "virabhadra", "nandi")
    ) or uid_low in ("sh", "sh_front", "sh_three_quarter", "sh_side", "sh_tq"):
        return "rudraksha_naga_band"

    if any(
        k in uid_low
        for k in ("ravana", "rav", "rv_", "kumbh", "asura", "mahish", "rakta", "indrajit", "taraka", "hiranya", "shumbha", "duryod")
    ):
        return "asura_spiked_cuff"

    if any(k in uid_low for k in ("surya", "karna", "krn", "aditya", "agni")):
        return "surya_ray_armlet"

    if any(k in uid_low for k in ("hanuman", "vanara", "sugriva", "vali", "angada", "bhima")) or uid_low in ("hn", "hm"):
        return "vanara_temple_band"

    if low_garment == "bark" or any(
        k in uid_low for k in ("sage", "rishi", "narada", "vasishta", "vishwamitra", "durvasa", "vyasa", "valmiki", "drona", "agastya", "parashurama")
    ):
        return "sage_kusha_cord"

    if any(
        k in uid_low
        for k in ("arjuna", "arj", "abhimanyu", "bhishma", "lakshmana", "kartikeya", "skanda", "warrior", "kshatriya", "soldier", "guard")
    ):
        return "kshatriya_war_vambrace"

    if "regal_arms" in jew_set or gen_low == "female" or up_garment == "blouse" or low_garment == "sari":
        return "devi_filigree_angada"

    return "lotus_keyura_royal"


# ---------------------------------------------------------------------------
# Internal Cylindrical Band & Contact Shadow Primitives
# ---------------------------------------------------------------------------
def _band_path(rx: float, hh: float, bow: float, taper: float = 0.94, lip: float = 2.0) -> str:
    """Curved cylindrical band hugging the limb from -rx..+rx, -hh..+hh."""
    rb = rx * taper
    return (
        f"M{-rx:.1f} {-hh:.1f} "
        f"Q0 {-hh + bow:.1f} {rx:.1f} {-hh:.1f} "
        f"Q{rx + lip:.1f} {bow * 0.22:.1f} {rb:.1f} {hh:.1f} "
        f"Q0 {hh + bow:.1f} {-rb:.1f} {hh:.1f} "
        f"Q{-rx - lip:.1f} {bow * 0.22:.1f} {-rx:.1f} {-hh:.1f} Z"
    )


def _shade_wedge_path(rx: float, hh: float, bow: float, shade_dir: int, taper: float = 0.94) -> str:
    """Clean 2-tone cel-shading shadow wedge on one side of the cylindrical band."""
    rb = rx * taper
    s = 1.0 if shade_dir >= 0 else -1.0
    x_mid = s * rx * 0.14
    x_mid_b = s * rb * 0.14
    x_edge = s * rx
    x_edge_b = s * rb
    y_top_mid = -hh + bow * 0.72
    y_bot_mid = hh + bow * 0.72
    if s > 0:
        return (
            f"M{x_mid:.1f} {y_top_mid:.1f} "
            f"Q{(x_mid + x_edge) * 0.55:.1f} {-hh + bow * 0.32:.1f} {x_edge:.1f} {-hh:.1f} "
            f"L{x_edge_b:.1f} {hh:.1f} "
            f"Q{(x_mid_b + x_edge_b) * 0.55:.1f} {hh + bow * 0.32:.1f} {x_mid_b:.1f} {y_bot_mid:.1f} Z"
        )
    return (
        f"M{x_edge:.1f} {-hh:.1f} "
        f"Q{(x_mid + x_edge) * 0.55:.1f} {-hh + bow * 0.32:.1f} {x_mid:.1f} {y_top_mid:.1f} "
        f"L{x_mid_b:.1f} {y_bot_mid:.1f} "
        f"Q{(x_mid_b + x_edge_b) * 0.55:.1f} {hh + bow * 0.32:.1f} {x_edge_b:.1f} {hh:.1f} Z"
    )


def _contact_shadow(rx: float, hh: float, bow: float, taper: float = 0.94, opacity: float = 0.28) -> str:
    """Warm-sepia contact shadow cast onto skin immediately below & behind the cuff."""
    rb = rx * taper * 0.96
    drop = max(3.5, hh * 0.42)
    return (
        f'<path d="M{-rb:.1f} {hh - 1.0:.1f} '
        f'Q0 {hh + bow + drop:.1f} {rb:.1f} {hh - 1.0:.1f} '
        f'L{rb * 0.92:.1f} {hh + drop * 0.85:.1f} '
        f'Q0 {hh + bow + drop * 1.35:.1f} {-rb * 0.92:.1f} {hh + drop * 0.85:.1f} Z" '
        f'fill="{SEPIA_SHADOW}" opacity="{opacity:.2f}" stroke="none"/>'
    )


def _spec_arc(rx: float, y: float, bow: float, lit_dir: int, color: str = WARM_SPEC, sw: float = 2.6, opacity: float = 0.78) -> str:
    """Crisp warm specular rim highlight hugging the lit half of the cylindrical curve."""
    x0 = -rx * 0.76 if lit_dir < 0 else -rx * 0.32
    x1 = rx * 0.32 if lit_dir < 0 else rx * 0.76
    xm = (x0 + x1) * 0.5
    return (
        f'<path d="M{x0:.1f} {y:.1f} Q{xm:.1f} {y + bow * 0.72:.1f} {x1:.1f} {y + bow * 0.14:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{sw:.1f}" '
        f'stroke-linecap="round" opacity="{opacity:.2f}"/>'
    )


def _gem_cabochon(cx: float, cy: float, rx: float, ry: float, main: str, hi: str, shade: str, ink: str, sw: float) -> str:
    """Single crisp cabochon gem with 2-tone cel fill and warm crescent highlight."""
    return (
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="{main}" stroke="{ink}" stroke-width="{sw:.1f}"/>'
        f'<path d="M{cx - rx * 0.65:.1f} {cy + ry * 0.25:.1f} '
        f'A{rx * 0.75:.1f} {ry * 0.75:.1f} 0 0 0 {cx + rx * 0.65:.1f} {cy + ry * 0.20:.1f} '
        f'A{rx * 0.85:.1f} {ry * 0.65:.1f} 0 0 1 {cx - rx * 0.65:.1f} {cy + ry * 0.25:.1f} Z" '
        f'fill="{shade}" opacity="0.55" stroke="none"/>'
        f'<ellipse cx="{cx - rx * 0.28:.1f}" cy="{cy - ry * 0.28:.1f}" '
        f'rx="{max(1.4, rx * 0.34):.1f}" ry="{max(1.1, ry * 0.28):.1f}" '
        f'fill="{hi}" opacity="0.88" stroke="none"/>'
    )


# ---------------------------------------------------------------------------
# Bicep Cuff (Keyura / Angada) Renderers for All 8 Varieties
# ---------------------------------------------------------------------------
def _bicep_lotus_keyura_royal(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx, hh, bow, taper=0.93, lip=2.4)
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.93)
    cy_mid = bow * 0.50

    # Sculpted 3-petal pointed lotus crest rising proximally (-y)
    cw = rx * 0.42
    ch = hh * 1.45
    y_base = -hh + bow * 0.52
    crest = (
        f"M{cx_c - cw:.1f} {y_base + 3.0:.1f} "
        f"Q{cx_c - cw * 0.72:.1f} {y_base - ch * 0.62:.1f} {cx_c - cw * 0.36:.1f} {y_base - ch * 0.48:.1f} "
        f"Q{cx_c - cw * 0.16:.1f} {y_base - ch * 0.98:.1f} {cx_c:.1f} {y_base - ch * 1.15:.1f} "
        f"Q{cx_c + cw * 0.16:.1f} {y_base - ch * 0.98:.1f} {cx_c + cw * 0.36:.1f} {y_base - ch * 0.48:.1f} "
        f"Q{cx_c + cw * 0.72:.1f} {y_base - ch * 0.62:.1f} {cx_c + cw:.1f} {y_base + 3.0:.1f} "
        f"Q{cx_c:.1f} {y_base + 6.5:.1f} {cx_c - cw:.1f} {y_base + 3.0:.1f} Z"
    )
    crest_shade = (
        f"M{cx_c:.1f} {y_base - ch * 1.10:.1f} "
        f"Q{cx_c + cw * 0.16:.1f} {y_base - ch * 0.92:.1f} {cx_c + cw * 0.34:.1f} {y_base - ch * 0.44:.1f} "
        f"Q{cx_c + cw * 0.68:.1f} {y_base - ch * 0.56:.1f} {cx_c + cw * 0.92:.1f} {y_base + 2.5:.1f} "
        f"L{cx_c:.1f} {y_base + 5.0:.1f} Z"
    )

    parts = [
        _contact_shadow(rx, hh, bow, taper=0.93, opacity=0.30),
        # Main curved cylindrical band
        f'<path d="{band}" fill="{GOLD_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{GOLD_SHADE}" opacity="0.62" stroke="none"/>',
        # Clean inner rim groove
        f'<path d="M{-rx * 0.84:.1f} {hh * 0.42:.1f} Q0 {hh * 0.42 + bow:.1f} {rx * 0.84:.1f} {hh * 0.42:.1f}" '
        f'fill="none" stroke="{GOLD_DEEP}" stroke-width="{max(1.8, sw * 0.42):.1f}" opacity="0.55" stroke-linecap="round"/>',
        _spec_arc(rx, -hh * 0.46, bow * 0.85, -shade_dir, GOLD_LIGHT, sw * 0.56, 0.85),
        # Pointed lotus crest
        f'<path d="{crest}" fill="{GOLD_MAIN}" stroke="{ink}" stroke-width="{sw * 0.92:.1f}" stroke-linejoin="round"/>',
        f'<path d="{crest_shade}" fill="{GOLD_SHADE}" opacity="0.48" stroke="none"/>',
        f'<path d="M{cx_c - cw * 0.45:.1f} {y_base - ch * 0.18:.1f} Q{cx_c - cw * 0.12:.1f} {y_base - ch * 0.72:.1f} {cx_c:.1f} {y_base - ch * 0.92:.1f}" '
        f'fill="none" stroke="{WARM_SPEC}" stroke-width="{max(1.6, sw * 0.40):.1f}" stroke-linecap="round" opacity="0.82"/>',
        # Single crisp focal ruby cabochon
        _gem_cabochon(cx_c, cy_mid - hh * 0.08, max(4.5, rx * 0.16), max(4.8, hh * 0.44), RUBY_MAIN, RUBY_HI, RUBY_SHADE, ink, sw * 0.65),
    ]
    return "".join(parts)


def _bicep_devi_filigree_angada(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Graceful arched scalloped band (higher arch at center, tapering sleekly at sides)
    arch = hh * 0.78
    rb = rx * 0.93
    band = (
        f"M{-rx:.1f} {-hh * 0.72:.1f} "
        f"Q{cx_c:.1f} {-hh - arch + bow * 0.45:.1f} {rx:.1f} {-hh * 0.72:.1f} "
        f"Q{rx + 2.0:.1f} {bow * 0.20:.1f} {rb:.1f} {hh * 0.82:.1f} "
        f"Q0 {hh + bow * 1.05:.1f} {-rb:.1f} {hh * 0.82:.1f} "
        f"Q{-rx - 2.0:.1f} {bow * 0.20:.1f} {-rx:.1f} {-hh * 0.72:.1f} Z"
    )
    wedge = _shade_wedge_path(rx, hh * 0.78, bow, shade_dir, taper=0.93)

    # Subtle pearl bead trim (5 clean pearls hugging the lower curve — zero spiky triangles!)
    pearls = []
    pr = max(2.2, rx * 0.068)
    for frac in (-0.56, -0.28, 0.0, 0.28, 0.56):
        px = frac * rb
        # Quadratic curve height along bottom rim
        t_arc = 1.0 - frac * frac
        py = hh * 0.88 + bow * 0.96 * t_arc + pr * 0.45
        pearls.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" '
            f'fill="{PEARL_CREAM}" stroke="{ink}" stroke-width="{max(1.5, sw * 0.45):.1f}"/>'
        )

    # Single sculpted lotus-teardrop ruby centerpiece
    cy_gem = bow * 0.30 - hh * 0.12
    parts = [
        _contact_shadow(rx, hh * 0.88, bow, taper=0.93, opacity=0.26),
        f'<path d="{band}" fill="{GOLD_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{GOLD_SHADE}" opacity="0.54" stroke="none"/>',
        # Delicate filigree inner arch line
        f'<path d="M{-rx * 0.76:.1f} {-hh * 0.28:.1f} Q{cx_c:.1f} {-hh * 0.96 + bow * 0.35:.1f} {rx * 0.76:.1f} {-hh * 0.28:.1f}" '
        f'fill="none" stroke="{WARM_SPEC}" stroke-width="{max(1.8, sw * 0.48):.1f}" stroke-linecap="round" opacity="0.86"/>',
        "".join(pearls),
        _gem_cabochon(cx_c, cy_gem, max(4.4, rx * 0.16), max(5.2, hh * 0.50), RUBY_MAIN, RUBY_HI, RUBY_SHADE, ink, sw * 0.62),
    ]
    return "".join(parts)


def _bicep_rudraksha_naga_band(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Subtle coiled olive-jade serpent band underneath + organic warm-terracotta rudraksha bead coil
    band = _band_path(rx * 1.02, hh * 0.62, bow * 0.92, taper=0.95, lip=1.8)
    wedge = _shade_wedge_path(rx * 1.02, hh * 0.62, bow * 0.92, shade_dir, taper=0.95)

    # Coiled serpent head nestled cleanly on the upper rim
    hx = cx_c + (rx * 0.14 if shade_dir < 0 else -rx * 0.14)
    hy = -hh * 0.78 + bow * 0.35
    hrx = max(5.2, rx * 0.20)
    hry = max(3.8, hh * 0.42)

    # 7 sculpted rudraksha beads hugging the lower curved coil
    beads = []
    br = max(3.6, rx * 0.145)
    n_beads = 7
    for i in range(n_beads):
        u = -0.82 + 1.64 * (i / (n_beads - 1))
        bx = u * rx
        t_arc = max(0.0, 1.0 - u * u)
        by = hh * 0.38 + bow * 0.95 * t_arc
        b_col = RUDRA_SHADE if (u * shade_dir > 0.35) else RUDRA_MAIN
        beads.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" '
            f'fill="{b_col}" stroke="{ink}" stroke-width="{max(1.8, sw * 0.56):.1f}"/>'
            f'<circle cx="{bx - br * 0.26:.1f}" cy="{by - br * 0.26:.1f}" r="{br * 0.32:.1f}" '
            f'fill="{RUDRA_LIGHT}" opacity="0.72" stroke="none"/>'
        )

    parts = [
        _contact_shadow(rx, hh * 0.92, bow, taper=0.94, opacity=0.28),
        # Coiled naga upper band
        f'<path d="{band}" fill="{NAGA_JADE}" stroke="{ink}" stroke-width="{sw * 0.92:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{NAGA_SHADE}" opacity="0.58" stroke="none"/>',
        _spec_arc(rx * 0.96, -hh * 0.24, bow * 0.82, -shade_dir, NAGA_LIGHT, sw * 0.48, 0.78),
        # Subtle sculpted serpent hood crest
        f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{hrx:.1f}" ry="{hry:.1f}" '
        f'fill="{NAGA_JADE}" stroke="{ink}" stroke-width="{sw * 0.72:.1f}"/>',
        f'<ellipse cx="{hx - hrx * 0.20:.1f}" cy="{hy - hry * 0.22:.1f}" rx="{hrx * 0.38:.1f}" ry="{hry * 0.28:.1f}" '
        f'fill="{NAGA_LIGHT}" opacity="0.75" stroke="none"/>',
        f'<circle cx="{hx + hrx * 0.28:.1f}" cy="{hy:.1f}" r="{max(1.2, br * 0.24):.1f}" fill="{GOLD_LIGHT}" stroke="none"/>',
        # Organic rudraksha bead coil
        "".join(beads),
    ]
    return "".join(parts)


def _bicep_kshatriya_war_vambrace(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Beveled bronze-gold warrior bicep guard with stepped upper chevron ridge
    rb = rx * 0.91
    peak = hh * 0.65
    band = (
        f"M{-rx:.1f} {-hh * 0.78:.1f} "
        f"L{cx_c:.1f} {-hh - peak + bow * 0.35:.1f} "
        f"L{rx:.1f} {-hh * 0.78:.1f} "
        f"Q{rx + 2.2:.1f} {bow * 0.18:.1f} {rb:.1f} {hh:.1f} "
        f"Q0 {hh + bow * 1.05:.1f} {-rb:.1f} {hh:.1f} "
        f"Q{-rx - 2.2:.1f} {bow * 0.18:.1f} {-rx:.1f} {-hh * 0.78:.1f} Z"
    )
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.91)
    strap = _band_path(rx * 0.96, hh * 1.14, bow * 0.96, taper=0.90, lip=1.2)

    parts = [
        _contact_shadow(rx, hh * 1.12, bow, taper=0.91, opacity=0.30),
        # Leather-sepia under-strap peeking subtly above/below
        f'<path d="{strap}" fill="{LEATHER_STRAP}" stroke="{ink}" stroke-width="{sw * 0.78:.1f}" stroke-linejoin="round"/>',
        # Beveled bronze-gold plate
        f'<path d="{band}" fill="{BRONZE_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{BRONZE_SHADE}" opacity="0.62" stroke="none"/>',
        # Crisp gold bevel border along lower rim
        f'<path d="M{-rb * 0.88:.1f} {hh * 0.62:.1f} Q0 {hh * 0.62 + bow:.1f} {rb * 0.88:.1f} {hh * 0.62:.1f}" '
        f'fill="none" stroke="{GOLD_MAIN}" stroke-width="{max(2.4, sw * 0.65):.1f}" stroke-linecap="round"/>',
        # Central vertical warrior ridge
        f'<path d="M{cx_c:.1f} {-hh - peak * 0.82 + bow * 0.35:.1f} L{cx_c:.1f} {hh + bow * 0.88:.1f}" '
        f'fill="none" stroke="{BRONZE_LIGHT}" stroke-width="{max(2.0, sw * 0.52):.1f}" stroke-linecap="round" opacity="0.88"/>',
        _spec_arc(rx * 0.86, -hh * 0.42, bow * 0.72, -shade_dir, BRONZE_LIGHT, sw * 0.50, 0.80),
    ]
    return "".join(parts)


def _bicep_asura_spiked_cuff(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Sweeping curved-wing obsidian-bronze armlet with burnished brass bevels & crimson gem
    rb = rx * 0.92
    wing_y = -hh * 1.95
    wing_x = rx * 1.24
    body = (
        f"M{-wing_x:.1f} {wing_y:.1f} "
        f"Q{-rx * 0.52:.1f} {-hh * 0.95:.1f} {cx_c:.1f} {-hh * 1.28 + bow * 0.35:.1f} "
        f"Q{rx * 0.52:.1f} {-hh * 0.95:.1f} {wing_x:.1f} {wing_y:.1f} "
        f"Q{rx * 1.12:.1f} {-hh * 0.15:.1f} {rb:.1f} {hh:.1f} "
        f"Q0 {hh + bow * 1.08:.1f} {-rb:.1f} {hh:.1f} "
        f"Q{-rx * 1.12:.1f} {-hh * 0.15:.1f} {-wing_x:.1f} {wing_y:.1f} Z"
    )
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.92)
    cy_gem = bow * 0.44 - hh * 0.05

    parts = [
        _contact_shadow(rx, hh, bow, taper=0.92, opacity=0.34),
        # Obsidian-bronze winged cuff
        f'<path d="{body}" fill="{ASURA_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{ASURA_SHADE}" opacity="0.65" stroke="none"/>',
        # Burnished brass lower bevel & upper wing-rim trim
        f'<path d="M{-rb * 0.90:.1f} {hh * 0.68:.1f} Q0 {hh * 0.68 + bow:.1f} {rb * 0.90:.1f} {hh * 0.68:.1f}" '
        f'fill="none" stroke="{ASURA_BRASS}" stroke-width="{max(2.6, sw * 0.68):.1f}" stroke-linecap="round"/>',
        f'<path d="M{-wing_x * 0.84:.1f} {wing_y * 0.72:.1f} Q{-rx * 0.45:.1f} {-hh * 0.72:.1f} {cx_c:.1f} {-hh * 0.92 + bow * 0.30:.1f} '
        f'Q{rx * 0.45:.1f} {-hh * 0.72:.1f} {wing_x * 0.84:.1f} {wing_y * 0.72:.1f}" '
        f'fill="none" stroke="{ASURA_BRASS_HI}" stroke-width="{max(1.8, sw * 0.45):.1f}" stroke-linecap="round" opacity="0.82"/>',
        _spec_arc(rx * 0.82, -hh * 0.22, bow * 0.75, -shade_dir, ASURA_LIGHT, sw * 0.48, 0.75),
        # Crisp crimson focal gem in diamond brass bezel
        f'<polygon points="{cx_c:.1f},{cy_gem - hh * 0.56:.1f} {cx_c + rx * 0.20:.1f},{cy_gem:.1f} '
        f'{cx_c:.1f},{cy_gem + hh * 0.56:.1f} {cx_c - rx * 0.20:.1f},{cy_gem:.1f}" '
        f'fill="{ASURA_BRASS}" stroke="{ink}" stroke-width="{sw * 0.58:.1f}" stroke-linejoin="round"/>',
        _gem_cabochon(cx_c, cy_gem, max(3.6, rx * 0.12), max(4.2, hh * 0.36), ASURA_CRIMSON, RUBY_HI, RUBY_SHADE, ink, sw * 0.48),
    ]
    return "".join(parts)


def _bicep_surya_ray_armlet(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx, hh, bow, taper=0.94, lip=2.2)
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.94)
    y_top = -hh + bow * 0.48
    ray_h = hh * 1.25
    rw = rx * 0.46

    # Clean 3-ray solar crest rising from upper curve
    rays = (
        f"M{cx_c - rw:.1f} {y_top + 2.5:.1f} "
        f"L{cx_c - rw * 0.78:.1f} {y_top - ray_h * 0.68:.1f} "
        f"L{cx_c - rw * 0.30:.1f} {y_top - ray_h * 0.25:.1f} "
        f"L{cx_c:.1f} {y_top - ray_h * 1.15:.1f} "
        f"L{cx_c + rw * 0.30:.1f} {y_top - ray_h * 0.25:.1f} "
        f"L{cx_c + rw * 0.78:.1f} {y_top - ray_h * 0.68:.1f} "
        f"L{cx_c + rw:.1f} {y_top + 2.5:.1f} Z"
    )
    cy_disc = bow * 0.48
    r_disc = max(5.2, hh * 0.50)

    parts = [
        _contact_shadow(rx, hh, bow, taper=0.94, opacity=0.28),
        f'<path d="{rays}" fill="{SUN_GOLD}" stroke="{ink}" stroke-width="{sw * 0.85:.1f}" stroke-linejoin="round"/>',
        f'<path d="{band}" fill="{SUN_GOLD}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{SUN_SHADE}" opacity="0.58" stroke="none"/>',
        _spec_arc(rx, -hh * 0.44, bow * 0.85, -shade_dir, SUN_LIGHT, sw * 0.58, 0.88),
        # Sculpted solar disc & warm crescent focal emblem
        f'<circle cx="{cx_c:.1f}" cy="{cy_disc:.1f}" r="{r_disc:.1f}" fill="{SUN_LIGHT}" stroke="{ink}" stroke-width="{sw * 0.68:.1f}"/>',
        f'<path d="M{cx_c - r_disc * 0.58:.1f} {cy_disc + r_disc * 0.15:.1f} '
        f'A{r_disc * 0.62:.1f} {r_disc * 0.62:.1f} 0 0 0 {cx_c + r_disc * 0.58:.1f} {cy_disc + r_disc * 0.15:.1f}" '
        f'fill="none" stroke="{SUN_SHADE}" stroke-width="{max(1.8, sw * 0.46):.1f}" stroke-linecap="round"/>',
    ]
    return "".join(parts)


def _bicep_vanara_temple_band(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Thick hammered antique-gold bicep band with rounded heavy torus rims
    band = _band_path(rx * 1.04, hh * 1.06, bow * 1.02, taper=0.95, lip=3.0)
    wedge = _shade_wedge_path(rx * 1.04, hh * 1.06, bow * 1.02, shade_dir, taper=0.95)

    parts = [
        _contact_shadow(rx * 1.02, hh * 1.06, bow, taper=0.95, opacity=0.32),
        f'<path d="{band}" fill="{ANTIQUE_GOLD}" stroke="{ink}" stroke-width="{sw * 1.05:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{ANTIQUE_SHADE}" opacity="0.62" stroke="none"/>',
        # Recessed hammered center channel
        f'<path d="M{-rx * 0.88:.1f} {0.0:.1f} Q0 {bow * 0.96:.1f} {rx * 0.88:.1f} {0.0:.1f}" '
        f'fill="none" stroke="{ANTIQUE_COPPER}" stroke-width="{max(3.2, hh * 0.42):.1f}" opacity="0.58" stroke-linecap="round"/>',
        # Bold upper & lower hammered rim highlights
        _spec_arc(rx * 0.94, -hh * 0.56, bow * 0.90, -shade_dir, ANTIQUE_LIGHT, sw * 0.62, 0.86),
        _spec_arc(rx * 0.86, hh * 0.52, bow * 0.92, -shade_dir, WARM_SPEC, sw * 0.42, 0.65),
        # Central temple boss
        f'<ellipse cx="{cx_c:.1f}" cy="{bow * 0.48:.1f}" rx="{max(4.5, rx * 0.16):.1f}" ry="{max(4.5, hh * 0.46):.1f}" '
        f'fill="{ANTIQUE_LIGHT}" stroke="{ink}" stroke-width="{sw * 0.66:.1f}"/>',
    ]
    return "".join(parts)


def _bicep_sage_kusha_cord(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Natural 3-strand woven kusha-grass & warm terracotta sacred cord with neat knot + short tail
    band = _band_path(rx * 0.98, hh * 0.88, bow * 0.95, taper=0.96, lip=1.6)
    wedge = _shade_wedge_path(rx * 0.98, hh * 0.88, bow * 0.95, shade_dir, taper=0.96)
    knot_y = bow * 0.48
    kr = max(3.6, hh * 0.52)

    parts = [
        _contact_shadow(rx * 0.96, hh * 0.88, bow, taper=0.96, opacity=0.22),
        f'<path d="{band}" fill="{KUSHA_MAIN}" stroke="{ink}" stroke-width="{sw * 0.88:.1f}" stroke-linejoin="round"/>',
        f'<path d="{wedge}" fill="{KUSHA_SHADE}" opacity="0.52" stroke="none"/>',
        # Woven terracotta sacred thread strand across center
        f'<path d="M{-rx * 0.92:.1f} {0.0:.1f} Q0 {bow * 0.95:.1f} {rx * 0.92:.1f} {0.0:.1f}" '
        f'fill="none" stroke="{OCHRE_CORD}" stroke-width="{max(2.6, hh * 0.56):.1f}" stroke-linecap="round"/>',
        _spec_arc(rx * 0.86, -hh * 0.42, bow * 0.86, -shade_dir, KUSHA_LIGHT, sw * 0.42, 0.78),
        # Short soft cord tails draping downward from the knot
        f'<path d="M{cx_c - 1.5:.1f} {knot_y + kr * 0.6:.1f} Q{cx_c - rx * 0.14:.1f} {knot_y + hh * 1.8:.1f} {cx_c - rx * 0.08:.1f} {knot_y + hh * 2.4:.1f}" '
        f'fill="none" stroke="{OCHRE_CORD}" stroke-width="{max(2.2, sw * 0.56):.1f}" stroke-linecap="round"/>',
        f'<path d="M{cx_c + 1.5:.1f} {knot_y + kr * 0.6:.1f} Q{cx_c + rx * 0.16:.1f} {knot_y + hh * 1.5:.1f} {cx_c + rx * 0.12:.1f} {knot_y + hh * 2.0:.1f}" '
        f'fill="none" stroke="{KUSHA_SHADE}" stroke-width="{max(2.0, sw * 0.48):.1f}" stroke-linecap="round"/>',
        # Sacred knot
        f'<ellipse cx="{cx_c:.1f}" cy="{knot_y:.1f}" rx="{kr * 1.15:.1f}" ry="{kr * 0.88:.1f}" '
        f'fill="{OCHRE_CORD}" stroke="{ink}" stroke-width="{sw * 0.65:.1f}"/>',
    ]
    return "".join(parts)


# ---------------------------------------------------------------------------
# Wrist Cuff (Kankana) Renderers for All 8 Varieties
# ---------------------------------------------------------------------------
def _wrist_lotus_keyura_royal(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx, hh, bow, taper=0.94, lip=1.8)
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.94)
    return (
        _contact_shadow(rx, hh, bow, taper=0.94, opacity=0.26)
        + f'<path d="{band}" fill="{GOLD_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        + f'<path d="{wedge}" fill="{GOLD_SHADE}" opacity="0.60" stroke="none"/>'
        + _spec_arc(rx * 0.88, -hh * 0.44, bow * 0.85, -shade_dir, GOLD_LIGHT, sw * 0.55, 0.84)
        + _gem_cabochon(cx_c, bow * 0.48, max(3.4, rx * 0.16), max(3.4, hh * 0.44), RUBY_MAIN, RUBY_HI, RUBY_SHADE, ink, sw * 0.58)
    )


def _wrist_devi_filigree_angada(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # 3 crisp thin stacked bangles (gold, vermilion-lac, gold) + tapered pearl-gold wrist cuff
    out = [_contact_shadow(rx, hh * 1.15, bow, taper=0.94, opacity=0.24)]
    ring_h = max(2.6, hh * 0.32)
    stack = [
        (-hh * 1.35, rx * 1.04, GOLD_MAIN, GOLD_SHADE),
        (-hh * 0.72, rx * 1.02, LAC_VERMILION, LAC_SHADE),
        (-hh * 0.12, rx * 1.00, GOLD_MAIN, GOLD_SHADE),
    ]
    for y_off, r_i, col_m, col_s in stack:
        d_r = (
            f"M{-r_i:.1f} {y_off - ring_h:.1f} "
            f"Q0 {y_off - ring_h + bow * 0.90:.1f} {r_i:.1f} {y_off - ring_h:.1f} "
            f"L{r_i * 0.98:.1f} {y_off + ring_h:.1f} "
            f"Q0 {y_off + ring_h + bow * 0.90:.1f} {-r_i * 0.98:.1f} {y_off + ring_h:.1f} Z"
        )
        out.append(f'<path d="{d_r}" fill="{col_m}" stroke="{ink}" stroke-width="{max(1.8, sw * 0.68):.1f}" stroke-linejoin="round"/>')
        out.append(_spec_arc(r_i * 0.82, y_off - ring_h * 0.2, bow * 0.75, -shade_dir, WARM_SPEC, sw * 0.34, 0.72))

    # Tapered jewelled wrist cuff below the stacked bangles
    cuff_y = hh * 0.66
    ch = max(4.5, hh * 0.58)
    d_c = (
        f"M{-rx:.1f} {cuff_y - ch:.1f} "
        f"Q0 {cuff_y - ch + bow:.1f} {rx:.1f} {cuff_y - ch:.1f} "
        f"L{rx * 0.92:.1f} {cuff_y + ch:.1f} "
        f"Q0 {cuff_y + ch + bow:.1f} {-rx * 0.92:.1f} {cuff_y + ch:.1f} Z"
    )
    out.append(f'<path d="{d_c}" fill="{GOLD_MAIN}" stroke="{ink}" stroke-width="{sw * 0.88:.1f}" stroke-linejoin="round"/>')
    out.append(_gem_cabochon(cx_c, cuff_y + bow * 0.45, max(3.2, rx * 0.15), max(3.2, ch * 0.56), JADE_MAIN, JADE_LIGHT, JADE_SHADE, ink, sw * 0.52))
    return "".join(out)


def _wrist_rudraksha_naga_band(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Organic curved rudraksha wrist bead band + thin jade-bronze coil
    out = [_contact_shadow(rx, hh * 0.85, bow, taper=0.95, opacity=0.24)]
    band = _band_path(rx * 0.96, hh * 0.48, bow * 0.88, taper=0.95, lip=1.2)
    out.append(f'<path d="{band}" fill="{NAGA_JADE}" stroke="{ink}" stroke-width="{sw * 0.76:.1f}" stroke-linejoin="round"/>')
    br = max(3.2, rx * 0.165)
    n_beads = 6
    for i in range(n_beads):
        u = -0.80 + 1.60 * (i / (n_beads - 1))
        bx = u * rx
        t_arc = max(0.0, 1.0 - u * u)
        by = hh * 0.25 + bow * 0.90 * t_arc
        b_col = RUDRA_SHADE if (u * shade_dir > 0.35) else RUDRA_MAIN
        out.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" '
            f'fill="{b_col}" stroke="{ink}" stroke-width="{max(1.6, sw * 0.56):.1f}"/>'
            f'<circle cx="{bx - br * 0.25:.1f}" cy="{by - br * 0.25:.1f}" r="{br * 0.30:.1f}" '
            f'fill="{RUDRA_LIGHT}" opacity="0.72" stroke="none"/>'
        )
    return "".join(out)


def _wrist_kshatriya_war_vambrace(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Tapered warrior forearm-wrist vambrace (wider proximally at -y, sleek at wrist +y)
    rt = rx * 1.12
    rb = rx * 0.92
    d = (
        f"M{-rt:.1f} {-hh * 1.25:.1f} "
        f"Q0 {-hh * 1.25 + bow * 0.85:.1f} {rt:.1f} {-hh * 1.25:.1f} "
        f"L{rb:.1f} {hh * 0.95:.1f} "
        f"Q0 {hh * 0.95 + bow:.1f} {-rb:.1f} {hh * 0.95:.1f} Z"
    )
    wedge = _shade_wedge_path(rt * 0.95, hh * 1.05, bow, shade_dir, taper=0.86)
    return (
        _contact_shadow(rb, hh * 0.95, bow, taper=0.96, opacity=0.28)
        + f'<path d="{d}" fill="{BRONZE_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        + f'<path d="{wedge}" fill="{BRONZE_SHADE}" opacity="0.60" stroke="none"/>'
        + f'<path d="M{-rb * 0.88:.1f} {hh * 0.62:.1f} Q0 {hh * 0.62 + bow:.1f} {rb * 0.88:.1f} {hh * 0.62:.1f}" '
        + f'fill="none" stroke="{GOLD_MAIN}" stroke-width="{max(2.2, sw * 0.62):.1f}" stroke-linecap="round"/>'
        + f'<path d="M{cx_c:.1f} {-hh * 0.98 + bow * 0.55:.1f} L{cx_c:.1f} {hh * 0.82 + bow * 0.85:.1f}" '
        + f'fill="none" stroke="{BRONZE_LIGHT}" stroke-width="{max(1.8, sw * 0.48):.1f}" stroke-linecap="round" opacity="0.86"/>'
    )


def _wrist_asura_spiked_cuff(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    # Clawed obsidian-bronze wrist guard with subtle sweeping outer barbs
    rt = rx * 1.18
    rb = rx * 0.94
    d = (
        f"M{-rt:.1f} {-hh * 1.35:.1f} "
        f"Q{-rx * 0.42:.1f} {-hh * 0.72:.1f} {cx_c:.1f} {-hh * 1.05 + bow * 0.40:.1f} "
        f"Q{rx * 0.42:.1f} {-hh * 0.72:.1f} {rt:.1f} {-hh * 1.35:.1f} "
        f"L{rb:.1f} {hh * 0.92:.1f} "
        f"Q0 {hh * 0.92 + bow:.1f} {-rb:.1f} {hh * 0.92:.1f} Z"
    )
    wedge = _shade_wedge_path(rx, hh * 0.95, bow, shade_dir, taper=0.92)
    return (
        _contact_shadow(rb, hh * 0.92, bow, taper=0.96, opacity=0.30)
        + f'<path d="{d}" fill="{ASURA_MAIN}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        + f'<path d="{wedge}" fill="{ASURA_SHADE}" opacity="0.62" stroke="none"/>'
        + f'<path d="M{-rb * 0.88:.1f} {hh * 0.60:.1f} Q0 {hh * 0.60 + bow:.1f} {rb * 0.88:.1f} {hh * 0.60:.1f}" '
        + f'fill="none" stroke="{ASURA_BRASS}" stroke-width="{max(2.2, sw * 0.62):.1f}" stroke-linecap="round"/>'
        + _gem_cabochon(cx_c, bow * 0.42, max(3.0, rx * 0.14), max(3.2, hh * 0.42), ASURA_CRIMSON, RUBY_HI, RUBY_SHADE, ink, sw * 0.50)
    )


def _wrist_surya_ray_armlet(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx, hh, bow, taper=0.94, lip=1.8)
    wedge = _shade_wedge_path(rx, hh, bow, shade_dir, taper=0.94)
    r_d = max(3.6, hh * 0.48)
    return (
        _contact_shadow(rx, hh, bow, taper=0.94, opacity=0.26)
        + f'<path d="{band}" fill="{SUN_GOLD}" stroke="{ink}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        + f'<path d="{wedge}" fill="{SUN_SHADE}" opacity="0.56" stroke="none"/>'
        + _spec_arc(rx * 0.86, -hh * 0.44, bow * 0.85, -shade_dir, SUN_LIGHT, sw * 0.56, 0.88)
        + f'<circle cx="{cx_c:.1f}" cy="{bow * 0.48:.1f}" r="{r_d:.1f}" fill="{SUN_LIGHT}" stroke="{ink}" stroke-width="{sw * 0.58:.1f}"/>'
    )


def _wrist_vanara_temple_band(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx * 1.04, hh * 1.08, bow * 1.02, taper=0.95, lip=2.4)
    wedge = _shade_wedge_path(rx * 1.04, hh * 1.08, bow * 1.02, shade_dir, taper=0.95)
    return (
        _contact_shadow(rx * 1.02, hh * 1.08, bow, taper=0.95, opacity=0.30)
        + f'<path d="{band}" fill="{ANTIQUE_GOLD}" stroke="{ink}" stroke-width="{sw * 1.02:.1f}" stroke-linejoin="round"/>'
        + f'<path d="{wedge}" fill="{ANTIQUE_SHADE}" opacity="0.60" stroke="none"/>'
        + f'<path d="M{-rx * 0.84:.1f} {0.0:.1f} Q0 {bow * 0.94:.1f} {rx * 0.84:.1f} {0.0:.1f}" '
        + f'fill="none" stroke="{ANTIQUE_COPPER}" stroke-width="{max(2.6, hh * 0.42):.1f}" opacity="0.56" stroke-linecap="round"/>'
        + _spec_arc(rx * 0.90, -hh * 0.52, bow * 0.88, -shade_dir, ANTIQUE_LIGHT, sw * 0.56, 0.84)
    )


def _wrist_sage_kusha_cord(rx: float, hh: float, bow: float, cx_c: float, shade_dir: int, ink: str, sw: float) -> str:
    band = _band_path(rx * 0.96, hh * 0.78, bow * 0.92, taper=0.96, lip=1.2)
    kr = max(2.8, hh * 0.52)
    return (
        _contact_shadow(rx * 0.94, hh * 0.78, bow, taper=0.96, opacity=0.20)
        + f'<path d="{band}" fill="{KUSHA_MAIN}" stroke="{ink}" stroke-width="{sw * 0.82:.1f}" stroke-linejoin="round"/>'
        + f'<path d="M{-rx * 0.88:.1f} {0.0:.1f} Q0 {bow * 0.90:.1f} {rx * 0.88:.1f} {0.0:.1f}" '
        + f'fill="none" stroke="{OCHRE_CORD}" stroke-width="{max(2.2, hh * 0.55):.1f}" stroke-linecap="round"/>'
        + f'<ellipse cx="{cx_c:.1f}" cy="{bow * 0.44:.1f}" rx="{kr * 1.1:.1f}" ry="{kr * 0.85:.1f}" '
        + f'fill="{OCHRE_CORD}" stroke="{ink}" stroke-width="{sw * 0.58:.1f}"/>'
    )


_BICEP_DISPATCH = {
    "lotus_keyura_royal": _bicep_lotus_keyura_royal,
    "devi_filigree_angada": _bicep_devi_filigree_angada,
    "rudraksha_naga_band": _bicep_rudraksha_naga_band,
    "kshatriya_war_vambrace": _bicep_kshatriya_war_vambrace,
    "asura_spiked_cuff": _bicep_asura_spiked_cuff,
    "surya_ray_armlet": _bicep_surya_ray_armlet,
    "vanara_temple_band": _bicep_vanara_temple_band,
    "sage_kusha_cord": _bicep_sage_kusha_cord,
}

_WRIST_DISPATCH = {
    "lotus_keyura_royal": _wrist_lotus_keyura_royal,
    "devi_filigree_angada": _wrist_devi_filigree_angada,
    "rudraksha_naga_band": _wrist_rudraksha_naga_band,
    "kshatriya_war_vambrace": _wrist_kshatriya_war_vambrace,
    "asura_spiked_cuff": _wrist_asura_spiked_cuff,
    "surya_ray_armlet": _wrist_surya_ray_armlet,
    "vanara_temple_band": _wrist_vanara_temple_band,
    "sage_kusha_cord": _wrist_sage_kusha_cord,
}


# ---------------------------------------------------------------------------
# Public Rendering API
# ---------------------------------------------------------------------------
def render_bicep_cuff(
    cx: float,
    cy: float,
    radius_x: float = 38.0,
    angle_deg: float = 0.0,
    variety: str = "lotus_keyura_royal",
    view: str = "front",
    facing: int = 1,
    side: int = 1,
    is_far: bool = False,
    scale: float = 1.0,
    stroke_color: str = INK_OUT,
    stroke_width: float = 4.6,
    trim_color: Optional[str] = None,
    uid_prefix: str = "",
) -> str:
    """Render a sculpted cylindrical 3D bicep cuff (keyura/angada) SVG group."""
    x = _fin(cx, 0.0)
    y = _fin(cy, 0.0)
    sc = _clamp(_fin(scale, 1.0), 0.15, 6.0)
    rx = _clamp(_fin(radius_x, 38.0) * sc, 6.0, 260.0)
    ang = _fin(angle_deg, 0.0)
    sw = _clamp(_fin(stroke_width, 4.6) * (0.85 + 0.15 * sc), 1.0, 14.0)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sd = -1 if _fin(side, 1.0) < 0 else 1

    key = variety if variety in _BICEP_DISPATCH else resolve_arm_cuff_variety(armlet=variety)
    meta = ARM_CUFF_VARIETIES[key]
    hh = max(5.5, rx * float(meta["bicep_height_ratio"]) * 0.56)
    bow = _view_bow(v, rx)
    cx_c = _view_shift(v, fd, rx)
    shade_dir = -fd if v != "front" else sd
    ink = stroke_color or INK_OUT

    inner = _BICEP_DISPATCH[key](rx, hh, bow, cx_c, shade_dir, ink, sw)
    far_attr = ' opacity="0.90"' if is_far else ""
    return (
        f'<g class="arm-bicep-cuff arm-cuff-{html.escape(key)}"{far_attr} '
        f'transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">{inner}</g>'
    )


def render_wrist_cuff(
    cx: float,
    cy: float,
    radius_x: float = 25.0,
    angle_deg: float = 0.0,
    variety: str = "lotus_keyura_royal",
    view: str = "front",
    facing: int = 1,
    side: int = 1,
    is_far: bool = False,
    scale: float = 1.0,
    stroke_color: str = INK_OUT,
    stroke_width: float = 4.2,
    trim_color: Optional[str] = None,
    uid_prefix: str = "",
) -> str:
    """Render a sculpted cylindrical 3D wrist cuff (kankana) SVG group."""
    x = _fin(cx, 0.0)
    y = _fin(cy, 0.0)
    sc = _clamp(_fin(scale, 1.0), 0.15, 6.0)
    rx = _clamp(_fin(radius_x, 25.0) * sc, 5.0, 200.0)
    ang = _fin(angle_deg, 0.0)
    sw = _clamp(_fin(stroke_width, 4.2) * (0.85 + 0.15 * sc), 1.0, 12.0)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sd = -1 if _fin(side, 1.0) < 0 else 1

    key = variety if variety in _WRIST_DISPATCH else resolve_arm_cuff_variety(armlet=variety)
    meta = ARM_CUFF_VARIETIES[key]
    hh = max(4.2, rx * float(meta["wrist_height_ratio"]) * 0.56)
    bow = _view_bow(v, rx)
    cx_c = _view_shift(v, fd, rx)
    shade_dir = -fd if v != "front" else sd
    ink = stroke_color or INK_OUT

    inner = _WRIST_DISPATCH[key](rx, hh, bow, cx_c, shade_dir, ink, sw)
    far_attr = ' opacity="0.90"' if is_far else ""
    return (
        f'<g class="arm-wrist-cuff arm-cuff-{html.escape(key)}"{far_attr} '
        f'transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">{inner}</g>'
    )


# ---------------------------------------------------------------------------
# Standalone 8-Variety Catalog Sheet SVG Renderer
# ---------------------------------------------------------------------------
def render_arm_cuffs_catalog_sheet(
    width: int = 1280,
    height: int = 720,
    view: str = "front",
) -> str:
    """Render a clean 4x2 catalog SVG displaying all 8 arm/bicep & wrist cuff varieties."""
    w = int(_clamp(_fin(width, 1280), 640, 2560))
    h = int(_clamp(_fin(height, 720), 400, 1600))
    v = _norm_view(view)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{BG_PARCHMENT}"/>',
        f'<rect x="0" y="0" width="{w}" height="46" fill="{INK_OUT}"/>',
        f'<text x="22" y="30" font-family="DejaVu Sans, sans-serif" font-size="19" font-weight="bold" fill="{WARM_SPEC}">'
        f'Arm/Bicep Cuffs (Keyura) &amp; Wrist Cuffs (Kankana) — 8 Sculpted Varieties ({html.escape(v)})</text>',
    ]

    keys = list(ARM_CUFF_VARIETIES.keys())
    cols, rows = 4, 2
    pad = 14
    card_w = (w - pad * (cols + 1)) / cols
    card_h = (h - 46 - pad * (rows + 1)) / rows

    for idx, key in enumerate(keys):
        meta = ARM_CUFF_VARIETIES[key]
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * (card_w + pad)
        cy0 = 46 + pad + row * (card_h + pad)
        arm_x = cx0 + card_w * 0.50
        arm_top = cy0 + 54
        arm_bot = cy0 + card_h - 32
        bicep_y = arm_top + (arm_bot - arm_top) * 0.34
        wrist_y = arm_top + (arm_bot - arm_top) * 0.80

        parts.append(
            f'<rect x="{cx0:.1f}" y="{cy0:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="10" '
            f'fill="{BG_CARD}" stroke="{BRONZE_SHADE}" stroke-width="2"/>'
            f'<rect x="{cx0:.1f}" y="{cy0:.1f}" width="{card_w:.1f}" height="32" rx="10" fill="{BG_HEADER}"/>'
            f'<text x="{cx0 + 12:.1f}" y="{cy0 + 21:.1f}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="13.5" font-weight="bold" fill="{INK_OUT}">{idx + 1}. {html.escape(meta["label"])}</text>'
        )

        # Tapered sculpted mannequin arm for clean visual preview
        arm_d = (
            f"M{arm_x - 38:.1f} {arm_top:.1f} "
            f"Q{arm_x - 42:.1f} {bicep_y:.1f} {arm_x - 32:.1f} {(bicep_y + wrist_y) * 0.5:.1f} "
            f"Q{arm_x - 27:.1f} {wrist_y - 12:.1f} {arm_x - 24:.1f} {arm_bot:.1f} "
            f"Q{arm_x:.1f} {arm_bot + 10:.1f} {arm_x + 24:.1f} {arm_bot:.1f} "
            f"Q{arm_x + 27:.1f} {wrist_y - 12:.1f} {arm_x + 32:.1f} {(bicep_y + wrist_y) * 0.5:.1f} "
            f"Q{arm_x + 42:.1f} {bicep_y:.1f} {arm_x + 38:.1f} {arm_top:.1f} Z"
        )
        parts.append(
            f'<path d="{arm_d}" fill="{SKIN_DEMO}" stroke="{INK_OUT}" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<path d="M{arm_x - 26:.1f} {arm_top + 14:.1f} Q{arm_x - 28:.1f} {bicep_y:.1f} {arm_x - 16:.1f} {arm_bot - 14:.1f}" '
            f'fill="none" stroke="{SKIN_DEMO_LIGHT}" stroke-width="6" opacity="0.55" stroke-linecap="round"/>'
            f'<path d="M{arm_x + 25:.1f} {arm_top + 14:.1f} Q{arm_x + 27:.1f} {bicep_y:.1f} {arm_x + 15:.1f} {arm_bot - 14:.1f}" '
            f'fill="none" stroke="{SKIN_DEMO_SHADE}" stroke-width="7" opacity="0.48" stroke-linecap="round"/>'
        )

        # Render bicep cuff & wrist cuff
        parts.append(render_bicep_cuff(arm_x, bicep_y, radius_x=40.0, angle_deg=0.0, variety=key, view=v, facing=1, side=1, stroke_width=3.6))
        parts.append(render_wrist_cuff(arm_x, wrist_y, radius_x=27.0, angle_deg=0.0, variety=key, view=v, facing=1, side=1, stroke_width=3.2))

        parts.append(
            f'<text x="{arm_x:.1f}" y="{cy0 + card_h - 10:.1f}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="11.5" fill="{SEPIA_SOFT}">{html.escape(key)}</text>'
        )

    parts.append("</svg>")
    return "".join(parts)
