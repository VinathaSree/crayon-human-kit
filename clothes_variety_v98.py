"""
clothes_variety_v98.py — De-Cluttered, S-Curve Indian Clothing Variety Library (Kit v98.0.0).

Solves blocky silhouettes and visual pattern clutter at the root cause by applying
classical Indian drapery & Studio Ghibli / Shin-chan cloth-simplification principles:

  1. DE-BLOCKIFY:
     - Replaces stiff straight-sided trapezoid skirts, boxy tunic rectangles, and ruler-flat
       horizontal hems with soft gravity-curved S-line silhouettes, natural waist cinching,
       sculpted hip contours, asymmetrical flowing pallu/uttariya tails, and curved ankle hems
       that follow limb posture and gentle wind phase.
  2. DE-CLUTTER:
     - Eliminates dense repeating wallpaper `<pattern>` tiles, noisy armour slat grids,
       and thick dark-ink interior fold lines.
     - Uses clean broad silk/cotton color fields, 3-4 tapered curved fold lines in a slightly
       darker warm tone (never heavy black ink), one crisp bold zari/contrast border at the
       hem/pallu, and clean 2-tone cel lighting so the character's silhouette and face breathe.
  3. WARM CRAYON PALETTE INTEGRITY:
     - 0 pure black (zero pure black), 0 pure white (zero pure white), 0 neon RGB, 0 cold cyan (175-205 deg S>0.55).
     - Warm sepia-espresso outer ink (#35221a / #2e1d16) and luminous ochre/crimson/ivory/saffron tones.

Public API:
  - `CLOTHES_VARIETIES`: registry of all 12 uncluttered Indian clothing varieties
  - `render_clothes_variety(style, view="front", facing=1, palette=None, phase=0.0, uid=None, ...)`
  - `render_clothes_variety_layers(...)` -> dict of depth-sorted SVG layers (`back`, `lower`, `upper`, `over`)
  - `render_clothes_catalog_sheet(out_path, width=1280, height=720)`
  - `USAGE_NOTES`
"""

from __future__ import annotations

import html
import io
import math
import os
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Warm Crayon Ink & Shared Palette Constants (100% palette_audit strict-clean)
# ---------------------------------------------------------------------------
WARM_INK = "#35221a"
WARM_INK_SOFT = "#4a3226"
GOLD_ZARI = "#e0b44a"
GOLD_ZARI_D = "#a67524"
GOLD_ZARI_L = "#f7e3a4"
WARM_IVORY = "#f5ead4"
WARM_CREAM = "#f7eedd"

_UID_COUNTER = 0

USAGE_NOTES = """
clothes_variety_v98.py — 12 De-Cluttered, S-Curve Indian Clothing Varieties (Kit v98.0.0)
==========================================================================================
Usage:
  import clothes_variety_v98 as cv98

  # Direct (back_svg, front_svg) in 1080x1920 Figure design space:
  back_svg, front_svg = cv98.render_clothes_variety(
      "banarasi_royal_sari_clean", view="three_quarter", facing=1, phase=0.25
  )

  # Via garment_engine (recommended for full Figure compositing):
  import garment_engine as ge, myth_devi
  fig = myth_devi.durga(view="three_quarter", unarmed=True, halo=False)
  ge.dress_figure(fig, "banarasi_royal_sari_clean")

  # Render the 12-variety visual catalog sheet:
  cv98.render_clothes_catalog_sheet("clothes_catalog_v98.png")

12 Built-in Varieties:
  1. banarasi_royal_sari_clean      - Crimson-gold silk sari, clean body, bold korvai border, tapered pleats
  2. nauvari_warrior_sari_clean     - Martial veeragachche tucked drape, sculpted thigh wrap & center fan
  3. kanchipuram_devi_sari_clean    - Luminous saffron/ivory/emerald silk, contrast zari pallu, sweetheart blouse
  4. pitambara_dhoti_clean          - Golden-silk panchakacham dhoti, knee-wrap folds & billowing uttariya
  5. vyaghracharma_shiva_clean      - Organic tiger-skin wrap with bold clean umber stripes
  6. kshatriya_war_angarkha_clean   - Tailored warrior tunic + sleek 2-tone sculpted kavacha breastplate
  7. asura_obsidian_war_drape_clean - High-collar plum-charcoal/crimson-bronze war skirt & sweeping cape
  8. rishi_valkala_drape_clean      - Warm-ochre bark-cloth uttariya & dhoti with braided munja waist cord
  9. royal_lehenga_choli_clean      - Wide-flared silk ghagra with crisp hem border & airy translucent dupatta
 10. court_sherwani_choga_clean     - Sleek royal robe with diagonal overlap & silk kamarbandh sash
 11. forest_vanavasa_drape_clean    - Humble saffron-ochre exile drape for Rama/Sita/Lakshmana/Pandavas
 12. celestial_apsara_silk_clean    - Airy warm-pastel layered silk ribbons & petal-hem ankle skirt
"""


# ---------------------------------------------------------------------------
# Safe Math & Color Helpers (NaN/Inf proof, zero pure black/white)
# ---------------------------------------------------------------------------
def _next_uid(prefix: str = "cv98") -> str:
    global _UID_COUNTER
    _UID_COUNTER += 1
    return f"{prefix}_{_UID_COUNTER}"


def _sf(val: object, default: float = 0.0) -> float:
    try:
        v = float(val)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def _clamp(v: float, lo: float, hi: float) -> float:
    v = _sf(v, lo)
    return lo if v < lo else (hi if v > hi else v)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _safe_facing(facing: object, default: int = 1) -> int:
    if isinstance(facing, str):
        s = facing.strip().lower()
        if s in ("left", "l", "-1", "west"):
            return -1
        if s in ("right", "r", "+1", "1", "east"):
            return 1
    v = _sf(facing, float(default))
    return -1 if v < 0 else 1


def _norm_view(view: Optional[str]) -> str:
    s = (view or "front").strip().lower().replace("-", "_").replace("/", "_")
    if s in ("3_4", "34", "tq", "three_quarter", "threequarter"):
        return "three_quarter"
    if s in ("side", "profile", "side_r", "side_l"):
        return "side"
    return "front"


def _hex_to_rgb(hexc: str) -> Tuple[int, int, int]:
    h = (hexc or "#c46838").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (196, 104, 56)
    try:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return (196, 104, 56)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    # Enforce warm crayon safety floor/ceiling (never pure-black or pure-white)
    r = max(24, min(250, int(round(r))))
    g = max(18, min(246, int(round(g))))
    b = max(16, min(236, int(round(b))))
    return f"#{r:02x}{g:02x}{b:02x}"


def _shade(hexc: str, factor: float = 0.78) -> str:
    """Warm-biased darker shade for clean cel shadow & soft tapered cloth folds."""
    r, g, b = _hex_to_rgb(hexc)
    f = _clamp(factor, 0.35, 1.0)
    # Slight warm shift (preserve a touch more red than blue)
    return _rgb_to_hex(r * (f + 0.02 * (1.0 - f)), g * f, b * (f * 0.94))


def _tint(hexc: str, amount: float = 0.16) -> str:
    """Warm cream-tinted highlight for subtle cel rim light."""
    r, g, b = _hex_to_rgb(hexc)
    a = _clamp(amount, 0.0, 0.65)
    return _rgb_to_hex(r + (248 - r) * a, g + (236 - g) * a, b + (208 - b) * a)


def _mirror_svg(svg: str, cx: float = 540.0) -> str:
    if not svg:
        return ""
    return f'<g transform="translate({2.0 * cx:.1f},0) scale(-1,1)">{svg}</g>'


# ---------------------------------------------------------------------------
# 12 Distinct, Uncluttered Indian Clothing Varieties Registry
# ---------------------------------------------------------------------------
CLOTHES_VARIETIES: Dict[str, dict] = {
    "banarasi_royal_sari_clean": {
        "name": "banarasi_royal_sari_clean",
        "label": "Banarasi Royal Sari",
        "slot": "lower",
        "default_gender": "female",
        "category": "sari",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#a82632",
            "secondary": "#7d1c26",
            "trim": "#e0b44a",
            "accent": "#f6e3a8",
        },
        "description": "Rich crimson-gold silk sari with clean solid body, bold korvai border & 3-4 graceful tapered pleats.",
    },
    "nauvari_warrior_sari_clean": {
        "name": "nauvari_warrior_sari_clean",
        "label": "Nauvari Warrior Sari",
        "slot": "lower",
        "default_gender": "female",
        "category": "sari",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#b8322c",
            "secondary": "#2f5d46",
            "trim": "#e0b44a",
            "accent": "#f5e6be",
        },
        "description": "Sleek martial veeragachche tucked sari with dynamic sculpted thigh wrap & center pleat.",
    },
    "kanchipuram_devi_sari_clean": {
        "name": "kanchipuram_devi_sari_clean",
        "label": "Kanchipuram Devi Sari",
        "slot": "lower",
        "default_gender": "female",
        "category": "sari",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#d98c2e",
            "secondary": "#7d1d30",
            "trim": "#e2b64c",
            "accent": "#f7ebd0",
        },
        "description": "Luminous saffron-gold silk sari with contrasting maroon-zari pallu & tailored sweetheart blouse.",
    },
    "pitambara_dhoti_clean": {
        "name": "pitambara_dhoti_clean",
        "label": "Pitambara Dhoti",
        "slot": "lower",
        "default_gender": "male",
        "category": "dhoti",
        "covers_lower": True,
        "has_upper": False,
        "palette": {
            "primary": "#e5b53e",
            "secondary": "#a42b2b",
            "trim": "#d4982a",
            "accent": "#f7e8b2",
        },
        "description": "Flowing Vishnu/Krishna/Rama golden-silk panchakacham dhoti with knee-wrap folds & billowing uttariya.",
    },
    "vyaghracharma_shiva_clean": {
        "name": "vyaghracharma_shiva_clean",
        "label": "Vyaghracharma Shiva",
        "slot": "lower",
        "default_gender": "male",
        "category": "ascetic",
        "covers_lower": True,
        "has_upper": False,
        "palette": {
            "primary": "#d6802a",
            "secondary": "#42271a",
            "trim": "#b56422",
            "accent": "#ecc078",
        },
        "description": "Organic draped tiger-skin wrap with bold clean warm-ochre & umber stripes.",
    },
    "kshatriya_war_angarkha_clean": {
        "name": "kshatriya_war_angarkha_clean",
        "label": "Kshatriya War Angarkha",
        "slot": "upper",
        "default_gender": "male",
        "category": "warrior",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#b84028",
            "secondary": "#d49d3a",
            "trim": "#e5be5c",
            "accent": "#f3e5c6",
        },
        "description": "Tailored warrior angarkha tunic + sleek 2-tone sculpted kavacha breastplate (zero noisy grid-lines).",
    },
    "asura_obsidian_war_drape_clean": {
        "name": "asura_obsidian_war_drape_clean",
        "label": "Asura Obsidian War Drape",
        "slot": "upper",
        "default_gender": "male",
        "category": "warrior",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#47313d",
            "secondary": "#9e2830",
            "trim": "#c98e3c",
            "accent": "#e3ba6d",
        },
        "description": "Dramatic high-collar crimson-bronze war skirt & sweeping shoulder cape with clean graphic cel shading.",
    },
    "rishi_valkala_drape_clean": {
        "name": "rishi_valkala_drape_clean",
        "label": "Rishi Valkala Drape",
        "slot": "upper",
        "default_gender": "male",
        "category": "ascetic",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#b87e48",
            "secondary": "#8f5b30",
            "trim": "#d6b26a",
            "accent": "#e3c594",
        },
        "description": "Soft warm-ochre/terracotta bark-cloth uttariya & dhoti with organic drape & munja waist cord.",
    },
    "royal_lehenga_choli_clean": {
        "name": "royal_lehenga_choli_clean",
        "label": "Royal Lehenga Choli",
        "slot": "lower",
        "default_gender": "female",
        "category": "royal",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#c22e4e",
            "secondary": "#e69e42",
            "trim": "#e2b44a",
            "accent": "#f7e4b6",
        },
        "description": "Flowing wide-flared silk ghagra with crisp hem border, tailored choli & airy draped dupatta.",
    },
    "court_sherwani_choga_clean": {
        "name": "court_sherwani_choga_clean",
        "label": "Court Sherwani Choga",
        "slot": "upper",
        "default_gender": "male",
        "category": "royal",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#522b49",
            "secondary": "#a82c38",
            "trim": "#e0b44a",
            "accent": "#f3e7ce",
        },
        "description": "Sleek royal court robe with clean diagonal overlap, standing collar & silk kamarbandh sash.",
    },
    "forest_vanavasa_drape_clean": {
        "name": "forest_vanavasa_drape_clean",
        "label": "Forest Vanavasa Drape",
        "slot": "upper",
        "default_gender": "male",
        "category": "ascetic",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#d4722c",
            "secondary": "#9e481d",
            "trim": "#e3a654",
            "accent": "#f2d6a4",
        },
        "description": "Humble saffron-ochre exile drape for Rama/Sita/Lakshmana/Pandavas with gentle organic folds.",
    },
    "celestial_apsara_silk_clean": {
        "name": "celestial_apsara_silk_clean",
        "label": "Celestial Apsara Silk",
        "slot": "lower",
        "default_gender": "female",
        "category": "celestial",
        "covers_lower": True,
        "has_upper": True,
        "palette": {
            "primary": "#e38c7e",
            "secondary": "#f4d8ae",
            "trim": "#e2b44c",
            "accent": "#f8ecd2",
        },
        "description": "Airy layered warm-pastel silk ribbons & flowing petal-hem ankle-length skirt.",
    },
}


# ---------------------------------------------------------------------------
# Anatomical Anchor Geometry (matches crayon_human.Figure 1080x1920 space)
# ---------------------------------------------------------------------------
def _anchors(view: str, gender: str, build: float) -> dict:
    """Compute canonical facing=+1 anatomical anchors matching crayon_human.Figure."""
    f = (gender == "female")
    b = _clamp(_sf(build, 1.0), 0.72, 1.35)
    sw = (126.0 if f else 148.0) * b
    ww = (100.0 if f else 120.0) * b
    bw = (142.0 if f else 128.0) * b

    if view == "front":
        return {
            "cx": 540.0,
            "cx_f": 540.0,
            "neck_l": 540.0 - 38.0 * b,
            "neck_r": 540.0 + 38.0 * b,
            "sh_l": 540.0 - sw,
            "sh_r": 540.0 + sw,
            "ch_l": 540.0 - sw * (0.94 if f else 0.98),
            "ch_r": 540.0 + sw * (0.94 if f else 0.98),
            "w_l": 540.0 - ww,
            "w_r": 540.0 + ww,
            "h_l": 540.0 - bw,
            "h_r": 540.0 + bw,
            "y_neck": 914.0,
            "y_sh": 968.0,
            "y_ch": 1054.0,
            "y_w": 1212.0,
            "y_h": 1320.0,
            "y_k": 1598.0,
            "y_a": 1838.0,
            "b": b,
            "f": f,
        }
    if view == "three_quarter":
        swL, swR = sw * 0.94, sw * 0.72
        wwL, wwR = ww * 0.94, ww * 0.72
        bwL, bwR = bw * 0.94, bw * 0.74
        return {
            "cx": 540.0,
            "cx_f": 540.0 + 28.0 * b,
            "neck_l": 540.0 - 38.0 * b,
            "neck_r": 540.0 + 34.0 * b,
            "sh_l": 540.0 - swL,
            "sh_r": 540.0 + swR,
            "ch_l": 540.0 - swL * 0.96,
            "ch_r": 540.0 + swR * (1.14 if f else 1.06),
            "w_l": 540.0 - wwL,
            "w_r": 540.0 + wwR,
            "h_l": 540.0 - bwL,
            "h_r": 540.0 + bwR,
            "y_neck": 914.0,
            "y_sh": 968.0,
            "y_ch": 1054.0,
            "y_w": 1212.0,
            "y_h": 1320.0,
            "y_k": 1598.0,
            "y_a": 1842.0,
            "b": b,
            "f": f,
        }
    # side (facing +1 right)
    db = b - 1.0
    if f:
        return {
            "cx": 540.0,
            "cx_f": 540.0 + 92.0 + 26.0 * db,
            "neck_l": 482.0 - 12.0 * db,
            "neck_r": 572.0 + 10.0 * db,
            "sh_l": 466.0 - 22.0 * db,
            "sh_r": 602.0 + 16.0 * db,
            "ch_l": 456.0 - 22.0 * db,
            "ch_r": 540.0 + 102.0 + 28.0 * db,
            "w_l": 482.0 - 18.0 * db,
            "w_r": 540.0 + 52.0 + 24.0 * db,
            "h_l": 444.0 - 22.0 * db,
            "h_r": 540.0 + 74.0 + 26.0 * db,
            "y_neck": 914.0,
            "y_sh": 968.0,
            "y_ch": 1054.0,
            "y_w": 1212.0,
            "y_h": 1320.0,
            "y_k": 1598.0,
            "y_a": 1842.0,
            "b": b,
            "f": True,
        }
    return {
        "cx": 540.0,
        "cx_f": 540.0 + 88.0 + 28.0 * db,
        "neck_l": 480.0 - 12.0 * db,
        "neck_r": 574.0 + 10.0 * db,
        "sh_l": 464.0 - 22.0 * db,
        "sh_r": 606.0 + 18.0 * db,
        "ch_l": 454.0 - 24.0 * db,
        "ch_r": 540.0 + 96.0 + 30.0 * db,
        "w_l": 478.0 - 20.0 * db,
        "w_r": 540.0 + 62.0 + 28.0 * db,
        "h_l": 450.0 - 22.0 * db,
        "h_r": 540.0 + 68.0 + 26.0 * db,
        "y_neck": 914.0,
        "y_sh": 968.0,
        "y_ch": 1054.0,
        "y_w": 1212.0,
        "y_h": 1320.0,
        "y_k": 1598.0,
        "y_a": 1842.0,
        "b": b,
        "f": False,
    }


# ---------------------------------------------------------------------------
# Reusable Clean Studio-Ghibli / Shin-Chan Drapery Primitives
# ---------------------------------------------------------------------------
def _cel_fold_stroke(d: str, color: str, width: float = 4.2, opacity: float = 0.62) -> str:
    """Single soft tapered cloth fold in a slightly darker warm tone (never black ink)."""
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:.2f}"/>'
    )


def _choli_blouse(
    a: dict,
    view: str,
    col: str,
    trim: str,
    sweetheart: bool = True,
) -> str:
    """Clean, tailored Indian choli blouse with soft curved neckline & cap sleeves (zero boxiness)."""
    sh_col = _shade(col, 0.78)
    hi_col = _tint(col, 0.14)
    y_sh = a["y_sh"]
    y_ch = a["y_ch"]
    y_bot = a["y_w"] - 22.0
    nl, nr = a["neck_l"], a["neck_r"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    cx_f = a["cx_f"]

    if view == "front":
        dip = 62.0 if sweetheart else 46.0
        neck_path = (
            f"Q {_lerp(nl, cx_f, 0.5):.1f} {y_sh + dip * 0.72:.1f} {cx_f:.1f} {y_sh + dip:.1f} "
            f"Q {_lerp(cx_f, nr, 0.5):.1f} {y_sh + dip * 0.72:.1f} {nr:.1f} {y_sh - 6.0:.1f}"
        )
        body_d = (
            f"M {nl:.1f} {y_sh - 6.0:.1f} {neck_path} "
            f"Q {_lerp(nr, sr, 0.55):.1f} {y_sh - 10.0:.1f} {sr + 8.0:.1f} {y_sh + 14.0:.1f} "
            f"C {sr + 18.0:.1f} {y_ch - 10.0:.1f} {wr + 14.0:.1f} {y_bot - 50.0:.1f} {wr:.1f} {y_bot:.1f} "
            f"Q {cx_f:.1f} {y_bot + 14.0:.1f} {wl:.1f} {y_bot:.1f} "
            f"C {wl - 14.0:.1f} {y_bot - 50.0:.1f} {sl - 18.0:.1f} {y_ch - 10.0:.1f} {sl - 8.0:.1f} {y_sh + 14.0:.1f} "
            f"Q {_lerp(sl, nl, 0.55):.1f} {y_sh - 10.0:.1f} {nl:.1f} {y_sh - 6.0:.1f} Z"
        )
        # Soft 2-tone cel shadow along right/lower contour
        sh_d = (
            f"M {sr - 18.0:.1f} {y_sh + 18.0:.1f} "
            f"C {sr + 4.0:.1f} {y_ch:.1f} {wr + 6.0:.1f} {y_bot - 36.0:.1f} {wr:.1f} {y_bot:.1f} "
            f"Q {cx_f + 36.0:.1f} {y_bot + 10.0:.1f} {cx_f + 16.0:.1f} {y_bot + 4.0:.1f} "
            f"C {cx_f + 58.0:.1f} {y_bot - 42.0:.1f} {sr - 28.0:.1f} {y_ch + 10.0:.1f} {sr - 18.0:.1f} {y_sh + 18.0:.1f} Z"
        )
        # Crisp gold zari hem & neck accent
        hem_d = f"M {wl + 2.0:.1f} {y_bot - 6.0:.1f} Q {cx_f:.1f} {y_bot + 8.0:.1f} {wr - 2.0:.1f} {y_bot - 6.0:.1f}"
        neck_trim = f"M {nl + 2.0:.1f} {y_sh - 2.0:.1f} {neck_path}"
        hi_d = f"M {sl + 12.0:.1f} {y_sh + 32.0:.1f} Q {sl + 24.0:.1f} {y_ch + 20.0:.1f} {wl + 20.0:.1f} {y_bot - 22.0:.1f}"
        return (
            f'<g class="cv98-choli">'
            f'<path d="{body_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
            f'<path d="{sh_d}" fill="{sh_col}" opacity="0.52"/>'
            f'<path d="{hi_d}" fill="none" stroke="{hi_col}" stroke-width="7.0" stroke-linecap="round" opacity="0.38"/>'
            f'<path d="{hem_d}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="{neck_trim}" fill="none" stroke="{trim}" stroke-width="6.0" stroke-linecap="round"/>'
            f'</g>'
        )

    # 3/4 and side views: clean contoured bodice following chest & back curve
    ch_r = a["ch_r"]
    body_d = (
        f"M {nl:.1f} {y_sh - 6.0:.1f} "
        f"Q {cx_f:.1f} {y_sh + 42.0:.1f} {nr + 6.0:.1f} {y_sh + 2.0:.1f} "
        f"C {ch_r + 12.0:.1f} {y_ch - 12.0:.1f} {ch_r + 6.0:.1f} {y_ch + 44.0:.1f} {wr + 4.0:.1f} {y_bot:.1f} "
        f"Q {a['cx']:.1f} {y_bot + 14.0:.1f} {wl:.1f} {y_bot - 4.0:.1f} "
        f"C {a['ch_l'] - 8.0:.1f} {y_ch + 16.0:.1f} {sl - 8.0:.1f} {y_sh + 20.0:.1f} {nl:.1f} {y_sh - 6.0:.1f} Z"
    )
    sh_d = (
        f"M {nl + 6.0:.1f} {y_sh + 12.0:.1f} "
        f"C {sl + 12.0:.1f} {y_ch:.1f} {wl + 28.0:.1f} {y_bot - 36.0:.1f} {wl + 36.0:.1f} {y_bot + 2.0:.1f} "
        f"L {wl:.1f} {y_bot - 4.0:.1f} "
        f"C {a['ch_l'] - 8.0:.1f} {y_ch + 16.0:.1f} {sl - 8.0:.1f} {y_sh + 20.0:.1f} {nl + 6.0:.1f} {y_sh + 12.0:.1f} Z"
    )
    hem_d = f"M {wl + 2.0:.1f} {y_bot - 8.0:.1f} Q {a['cx']:.1f} {y_bot + 8.0:.1f} {wr + 2.0:.1f} {y_bot - 6.0:.1f}"
    return (
        f'<g class="cv98-choli">'
        f'<path d="{body_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<path d="{sh_d}" fill="{sh_col}" opacity="0.50"/>'
        f'<path d="{hem_d}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
        f'</g>'
    )


def _s_curve_skirt(
    a: dict,
    view: str,
    col: str,
    trim: str,
    contrast: Optional[str],
    flare: float,
    y_end: float,
    sway: float,
    pleats: int = 3,
    border_w: float = 34.0,
    scallop_hem: bool = False,
) -> str:
    """De-blockified S-curve draped skirt/sari lower with clean cel shade, 3-4 soft folds & 1 bold zari border."""
    sh_col = _shade(col, 0.78)
    fold_col = _shade(col, 0.66)
    hi_col = _tint(col, 0.14)

    y_w = a["y_w"]
    y_h = a["y_h"]
    y_k = a["y_k"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    hl, hr = a["h_l"] - 10.0, a["h_r"] + 10.0
    cx = a["cx"]
    cx_f = a["cx_f"]

    # Flare outward gracefully from hip to hem (never a rigid vertical cylinder!)
    f_l = (42.0 + 135.0 * flare) * (0.76 if view == "side" else (0.90 if view == "three_quarter" else 1.0))
    f_r = (42.0 + 135.0 * flare) * (0.82 if view == "side" else (0.88 if view == "three_quarter" else 1.0))
    hem_l = hl - f_l * 0.62 + sway * 0.85
    hem_r = hr + f_r * 0.62 + sway * 0.85

    # Soft gravity-curved undulating hem (never a ruler-straight horizontal bar!)
    y_hl = y_end - 8.0 + sway * 0.08
    y_hm = y_end + (18.0 if scallop_hem else 11.0)
    y_hr = y_end - 6.0 - sway * 0.08

    if scallop_hem:
        m1x = _lerp(hem_l, hem_r, 0.25)
        m2x = _lerp(hem_l, hem_r, 0.50)
        m3x = _lerp(hem_l, hem_r, 0.75)
        hem_path = (
            f"Q {_lerp(hem_l, m1x, 0.5):.1f} {y_end + 20.0:.1f} {m1x:.1f} {y_end + 4.0:.1f} "
            f"Q {_lerp(m1x, m2x, 0.5):.1f} {y_end + 24.0:.1f} {m2x:.1f} {y_end + 6.0:.1f} "
            f"Q {_lerp(m2x, m3x, 0.5):.1f} {y_end + 24.0:.1f} {m3x:.1f} {y_end + 4.0:.1f} "
            f"Q {_lerp(m3x, hem_r, 0.5):.1f} {y_end + 20.0:.1f} {hem_r:.1f} {y_hr:.1f}"
        )
    else:
        hem_path = (
            f"C {_lerp(hem_l, hem_r, 0.30):.1f} {y_end + 18.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.70):.1f} {y_end + 16.0:.1f} "
            f"{hem_r:.1f} {y_hr:.1f}"
        )

    # S-curve outer silhouette: cinched waist -> soft hip bloom -> slight thigh taper -> graceful hem flare
    left_edge = (
        f"C {wl - 18.0:.1f} {_lerp(y_w, y_h, 0.55):.1f} {hl - 10.0:.1f} {y_h + 26.0:.1f} {hl - 6.0:.1f} {y_h + 70.0:.1f} "
        f"C {hl - 2.0:.1f} {y_k - 40.0:.1f} {hem_l + 18.0:.1f} {y_k + 80.0:.1f} {hem_l:.1f} {y_hl:.1f}"
    )
    right_edge_up = (
        f"C {hem_r - 18.0:.1f} {y_k + 80.0:.1f} {hr + 2.0:.1f} {y_k - 40.0:.1f} {hr + 6.0:.1f} {y_h + 70.0:.1f} "
        f"C {hr + 10.0:.1f} {y_h + 26.0:.1f} {wr + 18.0:.1f} {_lerp(y_w, y_h, 0.55):.1f} {wr:.1f} {y_w:.1f}"
    )
    waist_top = f"Q {cx_f:.1f} {y_w + 18.0:.1f} {wl:.1f} {y_w:.1f}"
    silhouette_d = f"M {wl:.1f} {y_w:.1f} {left_edge} {hem_path} {right_edge_up} {waist_top} Z"

    # Clean 2-tone cel shadow along trailing side (no noisy shading!)
    sh_in_w = _lerp(wl, wr, 0.28)
    sh_in_h = _lerp(hem_l, hem_r, 0.30)
    shadow_d = (
        f"M {wl:.1f} {y_w:.1f} {left_edge} "
        f"Q {_lerp(hem_l, sh_in_h, 0.5):.1f} {y_end + 10.0:.1f} {sh_in_h:.1f} {y_end + 8.0:.1f} "
        f"C {sh_in_h + 6.0:.1f} {y_k:.1f} {sh_in_w - 8.0:.1f} {y_h + 30.0:.1f} {sh_in_w:.1f} {y_w + 8.0:.1f} Z"
    )

    # Subtle warm highlight crescent on leading hip/thigh
    hi_x1 = _lerp(wl, wr, 0.78)
    hi_x2 = _lerp(hem_l, hem_r, 0.76)
    hi_d = f"M {hi_x1:.1f} {y_h + 10.0:.1f} Q {_lerp(hi_x1, hi_x2, 0.5) + 8.0:.1f} {y_k:.1f} {hi_x2:.1f} {y_end - border_w - 30.0:.1f}"

    # One crisp bold zari border (optional contrast korvai band right above it)
    border_parts: List[str] = []
    if contrast and border_w > 0:
        bw_c = border_w + 22.0
        c_d = (
            f"M {hem_l + 6.0:.1f} {y_hl - bw_c:.1f} "
            f"C {_lerp(hem_l, hem_r, 0.30):.1f} {y_end - bw_c + 16.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.70):.1f} {y_end - bw_c + 14.0:.1f} "
            f"{hem_r - 6.0:.1f} {y_hr - bw_c:.1f} "
            f"L {hem_r:.1f} {y_hr:.1f} "
            f"C {_lerp(hem_l, hem_r, 0.70):.1f} {y_end + 16.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.30):.1f} {y_end + 18.0:.1f} "
            f"{hem_l:.1f} {y_hl:.1f} Z"
        )
        border_parts.append(f'<path d="{c_d}" fill="{contrast}" opacity="0.95"/>')

    if border_w > 0:
        z_d = (
            f"M {hem_l + 3.0:.1f} {y_hl - border_w:.1f} "
            f"C {_lerp(hem_l, hem_r, 0.30):.1f} {y_end - border_w + 16.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.70):.1f} {y_end - border_w + 14.0:.1f} "
            f"{hem_r - 3.0:.1f} {y_hr - border_w:.1f} "
            f"L {hem_r:.1f} {y_hr:.1f} "
            f"C {_lerp(hem_l, hem_r, 0.70):.1f} {y_end + 16.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.30):.1f} {y_end + 18.0:.1f} "
            f"{hem_l:.1f} {y_hl:.1f} Z"
        )
        # Single clean inner gold accent line
        acc_d = (
            f"M {hem_l + 6.0:.1f} {y_hl - border_w - 8.0:.1f} "
            f"C {_lerp(hem_l, hem_r, 0.30):.1f} {y_end - border_w + 8.0:.1f} "
            f"{_lerp(hem_l, hem_r, 0.70):.1f} {y_end - border_w + 6.0:.1f} "
            f"{hem_r - 6.0:.1f} {y_hr - border_w - 8.0:.1f}"
        )
        border_parts.append(f'<path d="{z_d}" fill="{trim}" opacity="0.96"/>')
        border_parts.append(
            f'<path d="{acc_d}" fill="none" stroke="{_shade(trim, 0.76)}" stroke-width="3.5" stroke-linecap="round" opacity="0.85"/>'
        )

    # 3-4 graceful tapered curved fold lines in darker warm tone (never heavy black ink!)
    folds: List[str] = []
    n_folds = max(2, min(4, pleats))
    for i in range(n_folds):
        frac = (i + 1) / (n_folds + 1)
        x_top = _lerp(wl + 26.0, wr - 26.0, frac)
        x_mid = _lerp(hl + 14.0, hr - 14.0, frac) + sway * 0.30 + (6.0 if i % 2 == 0 else -5.0)
        x_bot = _lerp(hem_l + 28.0, hem_r - 28.0, frac) + sway * 0.55
        y_top_f = y_w + 26.0 + abs(frac - 0.5) * 32.0
        y_bot_f = y_end - border_w - 14.0 - (18.0 if i in (0, n_folds - 1) else 0.0)
        fd = f"M {x_top:.1f} {y_top_f:.1f} Q {x_mid:.1f} {_lerp(y_top_f, y_bot_f, 0.52):.1f} {x_bot:.1f} {y_bot_f:.1f}"
        folds.append(_cel_fold_stroke(fd, fold_col, width=4.4 - 0.4 * (i % 2), opacity=0.58))

    # Clean waist band / kamarbandh accent
    waist_band = (
        f'<path d="M {wl + 2.0:.1f} {y_w + 8.0:.1f} Q {cx_f:.1f} {y_w + 26.0:.1f} {wr - 2.0:.1f} {y_w + 8.0:.1f}" '
        f'fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
    )

    # Crisp outer crayon contour drawn last so border stays cleanly inside outline
    outline = f'<path d="{silhouette_d}" fill="none" stroke="{WARM_INK}" stroke-width="6.0" stroke-linejoin="round"/>'

    return (
        f'<g class="cv98-skirt">'
        f'<path d="{silhouette_d}" fill="{col}"/>'
        f'<path d="{shadow_d}" fill="{sh_col}" opacity="0.45"/>'
        f'<path d="{hi_d}" fill="none" stroke="{hi_col}" stroke-width="10.0" stroke-linecap="round" opacity="0.32"/>'
        f'{"".join(border_parts)}'
        f'{"".join(folds)}'
        f'{waist_band}'
        f'{outline}'
        f'</g>'
    )


def _flowing_pallu(
    a: dict,
    view: str,
    col: str,
    trim: str,
    sway: float,
    phase: float,
    contrast: Optional[str] = None,
    translucent: bool = False,
) -> Tuple[str, str]:
    """Asymmetrical S-wave flowing pallu/dupatta (returns back_tail_svg, front_drape_svg)."""
    sh_col = _shade(col, 0.78)
    fold_col = _shade(col, 0.65)
    wave = math.sin(phase * 2.0 * math.pi) * 26.0 + sway
    op = ' opacity="0.86"' if translucent else ""

    y_sh = a["y_sh"]
    y_w = a["y_w"]
    y_k = a["y_k"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"], a["w_r"]
    hl = a["h_l"]

    # Back billowing tail trailing gracefully behind the left shoulder in an organic S-curve
    p_x0 = sl - 6.0 if view != "side" else a["sh_l"] - 4.0
    p_y0 = y_sh + 14.0
    tail_end_x = p_x0 - (128.0 if view == "front" else 142.0) + wave * 1.25
    tail_end_y = y_k + 48.0 + abs(wave) * 0.25
    tail_w = 68.0 if view == "front" else 74.0

    back_d = (
        f"M {p_x0:.1f} {p_y0:.1f} "
        f"C {p_x0 - 52.0 + wave * 0.4:.1f} {y_w - 20.0:.1f} "
        f"{tail_end_x + 28.0:.1f} {y_w + 180.0:.1f} "
        f"{tail_end_x:.1f} {tail_end_y:.1f} "
        f"Q {tail_end_x + tail_w * 0.5:.1f} {tail_end_y + 18.0:.1f} "
        f"{tail_end_x + tail_w:.1f} {tail_end_y - 6.0:.1f} "
        f"C {tail_end_x + tail_w + 26.0:.1f} {y_w + 160.0:.1f} "
        f"{p_x0 + 14.0 + wave * 0.25:.1f} {y_w + 10.0:.1f} "
        f"{p_x0 + 36.0:.1f} {p_y0 + 28.0:.1f} Z"
    )
    # Bold zari border at end of trailing pallu
    end_zari = (
        f"M {tail_end_x + 2.0:.1f} {tail_end_y - 26.0:.1f} "
        f"Q {tail_end_x + tail_w * 0.5:.1f} {tail_end_y - 8.0:.1f} "
        f"{tail_end_x + tail_w - 2.0:.1f} {tail_end_y - 30.0:.1f} "
        f"L {tail_end_x + tail_w:.1f} {tail_end_y - 6.0:.1f} "
        f"Q {tail_end_x + tail_w * 0.5:.1f} {tail_end_y + 18.0:.1f} "
        f"{tail_end_x:.1f} {tail_end_y:.1f} Z"
    )
    back_fold = (
        f"M {p_x0 + 10.0:.1f} {p_y0 + 34.0:.1f} "
        f"C {p_x0 - 24.0 + wave * 0.35:.1f} {y_w + 30.0:.1f} "
        f"{tail_end_x + tail_w * 0.58:.1f} {y_w + 180.0:.1f} "
        f"{tail_end_x + tail_w * 0.45:.1f} {tail_end_y - 34.0:.1f}"
    )
    back_svg = (
        f'<g class="cv98-pallu-back"{op}>'
        f'<path d="{back_d}" fill="{sh_col}" stroke="{WARM_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<path d="{end_zari}" fill="{contrast or trim}" opacity="0.95"/>'
        f'{_cel_fold_stroke(back_fold, fold_col, width=4.0, opacity=0.60)}'
        f'<path d="{back_d}" fill="none" stroke="{WARM_INK}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'</g>'
    )

    # Front diagonal curved pallu sweeping gently from right hip across chest over left shoulder
    f_x0 = wr - 6.0 if view != "side" else a["h_r"] - 10.0
    f_y0 = y_w + 16.0
    f_x1 = sl + 16.0 if view != "side" else a["sh_l"] + 24.0
    f_y1 = y_sh - 4.0
    band = 72.0 if view == "front" else (64.0 if view == "three_quarter" else 56.0)

    front_d = (
        f"M {f_x0:.1f} {f_y0:.1f} "
        f"C {_lerp(f_x0, f_x1, 0.35):.1f} {_lerp(f_y0, f_y1, 0.32) + 26.0:.1f} "
        f"{_lerp(f_x0, f_x1, 0.72):.1f} {_lerp(f_y0, f_y1, 0.70) + 12.0:.1f} "
        f"{f_x1:.1f} {f_y1:.1f} "
        f"Q {f_x1 + band * 0.55:.1f} {f_y1 - 8.0:.1f} {f_x1 + band:.1f} {f_y1 + 14.0:.1f} "
        f"C {_lerp(f_x0, f_x1, 0.65) + band * 0.75:.1f} {_lerp(f_y0, f_y1, 0.65) + 24.0:.1f} "
        f"{_lerp(f_x0, f_x1, 0.30) + band * 0.65:.1f} {_lerp(f_y0, f_y1, 0.25) + 40.0:.1f} "
        f"{f_x0 - 8.0:.1f} {f_y0 + 54.0:.1f} Z"
    )
    edge_zari = (
        f"M {f_x0:.1f} {f_y0 + 6.0:.1f} "
        f"C {_lerp(f_x0, f_x1, 0.35):.1f} {_lerp(f_y0, f_y1, 0.32) + 32.0:.1f} "
        f"{_lerp(f_x0, f_x1, 0.72):.1f} {_lerp(f_y0, f_y1, 0.70) + 18.0:.1f} "
        f"{f_x1 + 4.0:.1f} {f_y1 + 4.0:.1f}"
    )
    mid_fold = (
        f"M {f_x0 - 4.0:.1f} {f_y0 + 28.0:.1f} "
        f"C {_lerp(f_x0, f_x1, 0.35) + 18.0:.1f} {_lerp(f_y0, f_y1, 0.30) + 34.0:.1f} "
        f"{_lerp(f_x0, f_x1, 0.70) + 22.0:.1f} {_lerp(f_y0, f_y1, 0.68) + 18.0:.1f} "
        f"{f_x1 + band * 0.55:.1f} {f_y1 + 10.0:.1f}"
    )
    front_svg = (
        f'<g class="cv98-pallu-front"{op}>'
        f'<path d="{front_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="{edge_zari}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
        f'{_cel_fold_stroke(mid_fold, fold_col, width=3.8, opacity=0.60)}'
        f'<path d="{front_d}" fill="none" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'</g>'
    )
    return back_svg, front_svg


def _billowing_uttariya(
    a: dict,
    view: str,
    col: str,
    trim: str,
    sway: float,
    phase: float,
) -> Tuple[str, str]:
    """Flowing sacred uttariya shawl draping behind shoulders & curving forward over arms."""
    sh_col = _shade(col, 0.80)
    fold_col = _shade(col, 0.66)
    wave = math.sin(phase * 2.0 * math.pi) * 28.0 + sway
    y_sh = a["y_sh"]
    y_w = a["y_w"]
    y_h = a["y_h"]
    sl, sr = a["sh_l"], a["sh_r"]

    if view == "front":
        # Graceful U-curve behind back + two organic S-tails drifting outside elbows
        l_tail = (
            f"M {sl + 8.0:.1f} {y_sh + 12.0:.1f} "
            f"C {sl - 98.0 + wave * 0.5:.1f} {y_sh + 95.0:.1f} "
            f"{sl - 128.0 + wave:.1f} {y_w + 120.0:.1f} "
            f"{sl - 96.0 + wave * 1.15:.1f} {y_h + 158.0:.1f} "
            f"Q {sl - 30.0 + wave:.1f} {y_h + 168.0:.1f} {sl - 14.0 + wave * 0.9:.1f} {y_h + 142.0:.1f} "
            f"C {sl - 28.0 + wave * 0.5:.1f} {y_w + 110.0:.1f} "
            f"{sl - 12.0:.1f} {y_sh + 90.0:.1f} {sl + 34.0:.1f} {y_sh + 36.0:.1f} Z"
        )
        r_tail = (
            f"M {sr - 8.0:.1f} {y_sh + 12.0:.1f} "
            f"C {sr + 98.0 + wave * 0.5:.1f} {y_sh + 95.0:.1f} "
            f"{sr + 128.0 + wave:.1f} {y_w + 120.0:.1f} "
            f"{sr + 96.0 + wave * 1.15:.1f} {y_h + 158.0:.1f} "
            f"Q {sr + 30.0 + wave:.1f} {y_h + 168.0:.1f} {sr + 14.0 + wave * 0.9:.1f} {y_h + 142.0:.1f} "
            f"C {sr + 28.0 + wave * 0.5:.1f} {y_w + 110.0:.1f} "
            f"{sr + 12.0:.1f} {y_sh + 90.0:.1f} {sr - 34.0:.1f} {y_sh + 36.0:.1f} Z"
        )
        back_svg = (
            f'<g class="cv98-uttariya-back">'
            f'<path d="{l_tail}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="{r_tail}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M {sl - 56.0 + wave * 1.1:.1f} {y_h + 136.0:.1f} Q {sl - 32.0 + wave:.1f} {y_h + 154.0:.1f} {sl - 16.0 + wave * 0.9:.1f} {y_h + 130.0:.1f}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="M {sr + 56.0 + wave * 1.1:.1f} {y_h + 136.0:.1f} Q {sr + 32.0 + wave:.1f} {y_h + 154.0:.1f} {sr + 16.0 + wave * 0.9:.1f} {y_h + 130.0:.1f}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
            f'</g>'
        )
        return back_svg, ""

    # 3/4 and side: sweeping back ribbon behind shoulders
    tail_x = sl - 148.0 + wave * 1.25
    tail_d = (
        f"M {sl + 12.0:.1f} {y_sh + 10.0:.1f} "
        f"C {sl - 58.0 + wave * 0.5:.1f} {y_sh + 130.0:.1f} "
        f"{tail_x + 20.0:.1f} {y_w + 140.0:.1f} "
        f"{tail_x:.1f} {y_h + 170.0:.1f} "
        f"Q {tail_x + 28.0:.1f} {y_h + 188.0:.1f} {tail_x + 54.0:.1f} {y_h + 158.0:.1f} "
        f"C {tail_x + 68.0:.1f} {y_w + 120.0:.1f} "
        f"{sl + 6.0:.1f} {y_sh + 120.0:.1f} {sl + 40.0:.1f} {y_sh + 34.0:.1f} Z"
    )
    fold_d = (
        f"M {sl + 18.0:.1f} {y_sh + 40.0:.1f} "
        f"Q {sl - 28.0 + wave * 0.5:.1f} {y_w + 50.0:.1f} {tail_x + 26.0:.1f} {y_h + 140.0:.1f}"
    )
    back_svg = (
        f'<g class="cv98-uttariya-back">'
        f'<path d="{tail_d}" fill="{sh_col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'{_cel_fold_stroke(fold_d, fold_col, width=3.8, opacity=0.58)}'
        f'<path d="M {tail_x + 2.0:.1f} {y_h + 156.0:.1f} Q {tail_x + 28.0:.1f} {y_h + 172.0:.1f} {tail_x + 50.0:.1f} {y_h + 146.0:.1f}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
        f'</g>'
    )
    return back_svg, ""


# ---------------------------------------------------------------------------
# Individual Variety Synthesizers (all 12 distinct, uncluttered styles)
# ---------------------------------------------------------------------------
def _render_banarasi_royal_sari(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    col, sec, trim = pal["primary"], pal["secondary"], pal["trim"]
    choli = _choli_blouse(a, view, col, trim, sweetheart=True)
    skirt = _s_curve_skirt(a, view, col, trim, contrast=sec, flare=0.46, y_end=a["y_a"] + 6.0, sway=sway, pleats=4, border_w=34.0)
    pb, pf = _flowing_pallu(a, view, col, trim, sway=sway, phase=phase, contrast=trim)
    return {"back": pb, "lower": skirt, "upper": choli, "over": pf}


def _render_nauvari_warrior_sari(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Sleek martial veeragachche tucked drape: sculpted bifurcated thigh wrap + crisp center pleat fan."""
    col, sec, trim = pal["primary"], pal["secondary"], pal["trim"]
    sh_col = _shade(col, 0.78)
    fold_col = _shade(col, 0.65)
    choli = _choli_blouse(a, view, sec, trim, sweetheart=False)

    y_w, y_h, y_k, y_a = a["y_w"], a["y_h"], a["y_k"], a["y_a"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    hl, hr = a["h_l"] - 10.0, a["h_r"] + 10.0
    cx = a["cx"]
    cx_f = a["cx_f"]

    if view == "front":
        # Sculpted bifurcated leg drapes (tapered at ankle like martial trousers-sari) + center pleat fan
        left_leg = (
            f"M {wl:.1f} {y_w:.1f} "
            f"C {hl - 16.0:.1f} {y_h + 24.0:.1f} {hl - 20.0:.1f} {y_k - 40.0:.1f} {cx - 104.0 + sway * 0.4:.1f} {y_k + 40.0:.1f} "
            f"C {cx - 98.0 + sway * 0.5:.1f} {y_a - 70.0:.1f} {cx - 88.0 + sway * 0.5:.1f} {y_a - 16.0:.1f} {cx - 82.0 + sway * 0.5:.1f} {y_a:.1f} "
            f"Q {cx - 48.0 + sway * 0.5:.1f} {y_a + 12.0:.1f} {cx - 18.0 + sway * 0.4:.1f} {y_a - 6.0:.1f} "
            f"C {cx - 16.0:.1f} {y_k + 40.0:.1f} {cx - 6.0:.1f} {y_h + 90.0:.1f} {cx:.1f} {y_h + 75.0:.1f} "
            f"L {cx:.1f} {y_w + 10.0:.1f} Z"
        )
        right_leg = (
            f"M {cx:.1f} {y_w + 10.0:.1f} "
            f"L {cx:.1f} {y_h + 75.0:.1f} "
            f"C {cx + 6.0:.1f} {y_h + 90.0:.1f} {cx + 16.0:.1f} {y_k + 40.0:.1f} {cx + 18.0 + sway * 0.4:.1f} {y_a - 6.0:.1f} "
            f"Q {cx + 48.0 + sway * 0.5:.1f} {y_a + 12.0:.1f} {cx + 82.0 + sway * 0.5:.1f} {y_a:.1f} "
            f"C {cx + 88.0 + sway * 0.5:.1f} {y_a - 16.0:.1f} {cx + 98.0 + sway * 0.5:.1f} {y_a - 70.0:.1f} {cx + 104.0 + sway * 0.4:.1f} {y_k + 40.0:.1f} "
            f"C {hr + 20.0:.1f} {y_k - 40.0:.1f} {hr + 16.0:.1f} {y_h + 24.0:.1f} {wr:.1f} {y_w:.1f} Z"
        )
        # Dynamic center tucked pleat cascade (veeragachche fan)
        fan_d = (
            f"M {cx - 34.0:.1f} {y_w + 14.0:.1f} "
            f"C {cx - 42.0:.1f} {y_h + 80.0:.1f} {cx - 46.0 + sway * 0.6:.1f} {y_k + 30.0:.1f} {cx - 36.0 + sway * 0.7:.1f} {y_k + 128.0:.1f} "
            f"Q {cx + sway * 0.7:.1f} {y_k + 150.0:.1f} {cx + 36.0 + sway * 0.7:.1f} {y_k + 128.0:.1f} "
            f"C {cx + 46.0 + sway * 0.6:.1f} {y_k + 30.0:.1f} {cx + 42.0:.1f} {y_h + 80.0:.1f} {cx + 34.0:.1f} {y_w + 14.0:.1f} Z"
        )
        lower_svg = (
            f'<g class="cv98-nauvari">'
            f'<path d="{left_leg}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="{right_leg}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="{left_leg}" fill="{sh_col}" opacity="0.28"/>'
            # Emerald + gold ankle cuffs
            f'<path d="M {cx - 82.0 + sway * 0.5:.1f} {y_a - 14.0:.1f} Q {cx - 48.0 + sway * 0.5:.1f} {y_a - 2.0:.1f} {cx - 18.0 + sway * 0.4:.1f} {y_a - 18.0:.1f}" fill="none" stroke="{sec}" stroke-width="18.0" stroke-linecap="round"/>'
            f'<path d="M {cx - 80.0 + sway * 0.5:.1f} {y_a - 24.0:.1f} Q {cx - 48.0 + sway * 0.5:.1f} {y_a - 12.0:.1f} {cx - 20.0 + sway * 0.4:.1f} {y_a - 28.0:.1f}" fill="none" stroke="{trim}" stroke-width="8.0" stroke-linecap="round"/>'
            f'<path d="M {cx + 18.0 + sway * 0.4:.1f} {y_a - 18.0:.1f} Q {cx + 48.0 + sway * 0.5:.1f} {y_a - 2.0:.1f} {cx + 82.0 + sway * 0.5:.1f} {y_a - 14.0:.1f}" fill="none" stroke="{sec}" stroke-width="18.0" stroke-linecap="round"/>'
            f'<path d="M {cx + 20.0 + sway * 0.4:.1f} {y_a - 28.0:.1f} Q {cx + 48.0 + sway * 0.5:.1f} {y_a - 12.0:.1f} {cx + 80.0 + sway * 0.5:.1f} {y_a - 24.0:.1f}" fill="none" stroke="{trim}" stroke-width="8.0" stroke-linecap="round"/>'
            # Center martial pleat fan
            f'<path d="{fan_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M {cx - 32.0 + sway * 0.7:.1f} {y_k + 116.0:.1f} Q {cx + sway * 0.7:.1f} {y_k + 136.0:.1f} {cx + 32.0 + sway * 0.7:.1f} {y_k + 116.0:.1f}" fill="none" stroke="{trim}" stroke-width="14.0" stroke-linecap="round"/>'
            f'{_cel_fold_stroke(f"M {cx - 12.0:.1f} {y_w + 30.0:.1f} Q {cx - 16.0 + sway * 0.4:.1f} {y_k:.1f} {cx - 12.0 + sway * 0.65:.1f} {y_k + 106.0:.1f}", fold_col, 4.0)}'
            f'{_cel_fold_stroke(f"M {cx + 12.0:.1f} {y_w + 30.0:.1f} Q {cx + 16.0 + sway * 0.4:.1f} {y_k:.1f} {cx + 12.0 + sway * 0.65:.1f} {y_k + 106.0:.1f}", fold_col, 4.0)}'
            f'<path d="M {wl + 2.0:.1f} {y_w + 8.0:.1f} Q {cx:.1f} {y_w + 26.0:.1f} {wr - 2.0:.1f} {y_w + 8.0:.1f}" fill="none" stroke="{trim}" stroke-width="12.0" stroke-linecap="round"/>'
            f'</g>'
        )
    else:
        # 3/4 and side: sleek tapered martial thigh wrap with dynamic forward hem & knee-tuck curve
        lower_svg = _s_curve_skirt(a, view, col, trim, contrast=sec, flare=0.22, y_end=y_a - 6.0, sway=sway, pleats=3, border_w=26.0)
        # Add sculpted thigh-tuck diagonal wrap overlay
        tuck_d = (
            f"M {wl + 10.0:.1f} {y_w + 18.0:.1f} "
            f"C {cx_f - 10.0:.1f} {y_h + 70.0:.1f} {hr + 12.0:.1f} {y_k - 50.0:.1f} {hr - 18.0 + sway * 0.5:.1f} {y_k + 55.0:.1f} "
            f"Q {cx:.1f} {y_k + 82.0:.1f} {hl + 22.0 + sway * 0.5:.1f} {y_k + 25.0:.1f} "
            f"C {hl + 14.0:.1f} {y_h + 80.0:.1f} {wl + 6.0:.1f} {y_h:.1f} {wl + 10.0:.1f} {y_w + 18.0:.1f} Z"
        )
        lower_svg += (
            f'<g class="cv98-nauvari-tuck">'
            f'<path d="{tuck_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M {hl + 24.0 + sway * 0.5:.1f} {y_k + 22.0:.1f} Q {cx:.1f} {y_k + 74.0:.1f} {hr - 20.0 + sway * 0.5:.1f} {y_k + 48.0:.1f}" fill="none" stroke="{trim}" stroke-width="11.0" stroke-linecap="round"/>'
            f'{_cel_fold_stroke(f"M {cx:.1f} {y_w + 46.0:.1f} Q {cx + 12.0:.1f} {y_h + 90.0:.1f} {cx + 4.0 + sway * 0.4:.1f} {y_k + 30.0:.1f}", fold_col, 4.0)}'
            f'</g>'
        )

    pb, pf = _flowing_pallu(a, view, col, trim, sway=sway * 0.8, phase=phase, contrast=sec)
    return {"back": pb, "lower": lower_svg, "upper": choli, "over": pf}


def _render_kanchipuram_devi_sari(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    col, sec, trim = pal["primary"], pal["secondary"], pal["trim"]
    choli = _choli_blouse(a, view, sec, trim, sweetheart=True)
    skirt = _s_curve_skirt(a, view, col, trim, contrast=sec, flare=0.52, y_end=a["y_a"] + 8.0, sway=sway, pleats=4, border_w=38.0)
    pb, pf = _flowing_pallu(a, view, sec, trim, sway=sway, phase=phase, contrast=trim)
    return {"back": pb, "lower": skirt, "upper": choli, "over": pf}


def _render_pitambara_dhoti(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Flowing golden-silk panchakacham dhoti with natural knee-wrap curves & billowing uttariya."""
    col, sec, trim = pal["primary"], pal["secondary"], pal["trim"]
    sh_col = _shade(col, 0.80)
    fold_col = _shade(col, 0.66)
    hi_col = _tint(col, 0.16)

    y_w, y_h, y_k, y_a = a["y_w"], a["y_h"], a["y_k"], a["y_a"]
    wl, wr = a["w_l"] - 8.0, a["w_r"] + 8.0
    hl, hr = a["h_l"] - 14.0, a["h_r"] + 14.0
    cx = a["cx"]
    cx_f = a["cx_f"]

    # Base flowing dhoti body with graceful S-curve (not a straight yellow box!)
    skirt = _s_curve_skirt(a, view, col, sec, contrast=None, flare=0.34, y_end=y_a + 4.0, sway=sway, pleats=3, border_w=24.0)

    # Signature overlapping curved knee-wrap drape + central cascading visiri pleat
    wrap_y = y_k + 22.0
    wrap_d = (
        f"M {wl + 4.0:.1f} {y_w + 16.0:.1f} "
        f"C {hl - 16.0:.1f} {y_h + 60.0:.1f} {hl - 12.0 + sway * 0.4:.1f} {y_k - 30.0:.1f} {hl + 22.0 + sway * 0.5:.1f} {wrap_y:.1f} "
        f"Q {cx_f:.1f} {wrap_y + 42.0:.1f} {hr - 10.0 + sway * 0.5:.1f} {wrap_y - 26.0:.1f} "
        f"C {hr + 10.0:.1f} {y_h + 60.0:.1f} {wr:.1f} {y_w + 48.0:.1f} {wr - 4.0:.1f} {y_w + 14.0:.1f} "
        f"Q {cx_f:.1f} {y_w + 32.0:.1f} {wl + 4.0:.1f} {y_w + 16.0:.1f} Z"
    )
    # Central tapered pleat cascade hanging naturally between knees
    pl_w = 34.0 if view == "front" else (28.0 if view == "three_quarter" else 22.0)
    pleat_d = (
        f"M {cx_f - pl_w * 0.7:.1f} {y_w + 18.0:.1f} "
        f"C {cx_f - pl_w:.1f} {y_h + 90.0:.1f} {cx_f - pl_w * 1.15 + sway * 0.7:.1f} {y_k + 40.0:.1f} {cx_f - pl_w * 0.9 + sway * 0.85:.1f} {y_a - 24.0:.1f} "
        f"Q {cx_f + sway * 0.85:.1f} {y_a + 4.0:.1f} {cx_f + pl_w * 0.9 + sway * 0.85:.1f} {y_a - 24.0:.1f} "
        f"C {cx_f + pl_w * 1.15 + sway * 0.7:.1f} {y_k + 40.0:.1f} {cx_f + pl_w:.1f} {y_h + 90.0:.1f} {cx_f + pl_w * 0.7:.1f} {y_w + 18.0:.1f} Z"
    )
    overlay = (
        f'<g class="cv98-pitambara-wrap">'
        f'<path d="{wrap_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M {hl + 22.0 + sway * 0.5:.1f} {wrap_y - 4.0:.1f} Q {cx_f:.1f} {wrap_y + 34.0:.1f} {hr - 12.0 + sway * 0.5:.1f} {wrap_y - 30.0:.1f}" fill="none" stroke="{sec}" stroke-width="11.0" stroke-linecap="round"/>'
        f'<path d="{pleat_d}" fill="{hi_col}" stroke="{WARM_INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M {cx_f - pl_w * 0.8 + sway * 0.85:.1f} {y_a - 36.0:.1f} Q {cx_f + sway * 0.85:.1f} {y_a - 14.0:.1f} {cx_f + pl_w * 0.8 + sway * 0.85:.1f} {y_a - 36.0:.1f}" fill="none" stroke="{sec}" stroke-width="10.0" stroke-linecap="round"/>'
        f'{_cel_fold_stroke(f"M {cx_f:.1f} {y_w + 36.0:.1f} Q {cx_f + 4.0 + sway * 0.4:.1f} {y_k:.1f} {cx_f + sway * 0.75:.1f} {y_a - 46.0:.1f}", fold_col, 3.8)}'
        f'<path d="M {wl + 4.0:.1f} {y_w + 10.0:.1f} Q {cx_f:.1f} {y_w + 30.0:.1f} {wr - 4.0:.1f} {y_w + 10.0:.1f}" fill="none" stroke="{sec}" stroke-width="13.0" stroke-linecap="round"/>'
        f'</g>'
    )
    ub, uf = _billowing_uttariya(a, view, col, sec, sway=sway, phase=phase)
    return {"back": ub, "lower": skirt + overlay, "upper": "", "over": uf}


def _render_vyaghracharma_shiva(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Organic draped tiger-skin wrap with bold clean warm-ochre & umber stripes (zero grid noise)."""
    col, stripe_col, trim = pal["primary"], pal["secondary"], pal["trim"]
    sh_col = _shade(col, 0.78)
    y_w, y_h, y_k = a["y_w"], a["y_h"], a["y_k"]
    wl, wr = a["w_l"] - 10.0, a["w_r"] + 10.0
    hl, hr = a["h_l"] - 16.0, a["h_r"] + 16.0
    cx = a["cx"]
    cx_f = a["cx_f"]
    y_end = y_k + 36.0

    # Organic scalloped animal-hide silhouette
    hem_l = hl - 18.0 + sway * 0.6
    hem_r = hr + 18.0 + sway * 0.6
    body_d = (
        f"M {wl:.1f} {y_w:.1f} "
        f"C {hl - 16.0:.1f} {y_h + 24.0:.1f} {hem_l - 8.0:.1f} {y_k - 36.0:.1f} {hem_l:.1f} {y_end - 22.0:.1f} "
        f"Q {_lerp(hem_l, cx_f, 0.5):.1f} {y_end + 14.0:.1f} {cx_f - 10.0 + sway * 0.5:.1f} {y_end + 22.0:.1f} "
        f"Q {_lerp(cx_f, hem_r, 0.5):.1f} {y_end + 16.0:.1f} {hem_r:.1f} {y_end - 18.0:.1f} "
        f"C {hem_r + 8.0:.1f} {y_k - 36.0:.1f} {hr + 16.0:.1f} {y_h + 24.0:.1f} {wr:.1f} {y_w:.1f} "
        f"Q {cx_f:.1f} {y_w + 22.0:.1f} {wl:.1f} {y_w:.1f} Z"
    )
    sh_d = (
        f"M {wl:.1f} {y_w:.1f} "
        f"C {hl - 16.0:.1f} {y_h + 24.0:.1f} {hem_l - 8.0:.1f} {y_k - 36.0:.1f} {hem_l:.1f} {y_end - 22.0:.1f} "
        f"L {_lerp(hem_l, hem_r, 0.30):.1f} {y_end + 6.0:.1f} "
        f"C {_lerp(hl, hr, 0.30):.1f} {y_h + 60.0:.1f} {_lerp(wl, wr, 0.28):.1f} {y_w + 16.0:.1f} {_lerp(wl, wr, 0.28):.1f} {y_w + 8.0:.1f} Z"
    )
    # 5 bold, clean, organic tapered tiger stripes (hand-drawn brush feel, zero wallpaper tile!)
    stripes: List[str] = []
    stripe_ys = [y_h - 14.0, y_h + 56.0, y_h + 132.0, y_k - 44.0, y_k + 4.0]
    for idx, sy in enumerate(stripe_ys):
        from_left = (idx % 2 == 0)
        if from_left:
            x0 = _lerp(wl, hem_l, (sy - y_w) / max(1.0, y_end - y_w)) + 6.0
            x1 = x0 + (hem_r - hem_l) * (0.42 if idx != 2 else 0.52)
            sd = f"M {x0:.1f} {sy - 11.0:.1f} Q {_lerp(x0, x1, 0.55):.1f} {sy + 2.0:.1f} {x1:.1f} {sy + 14.0:.1f} Q {_lerp(x0, x1, 0.45):.1f} {sy + 16.0:.1f} {x0 - 2.0:.1f} {sy + 10.0:.1f} Z"
        else:
            x0 = _lerp(wr, hem_r, (sy - y_w) / max(1.0, y_end - y_w)) - 6.0
            x1 = x0 - (hem_r - hem_l) * (0.40 if idx != 3 else 0.48)
            sd = f"M {x0:.1f} {sy - 10.0:.1f} Q {_lerp(x0, x1, 0.55):.1f} {sy + 4.0:.1f} {x1:.1f} {sy + 14.0:.1f} Q {_lerp(x0, x1, 0.45):.1f} {sy + 16.0:.1f} {x0 + 2.0:.1f} {sy + 10.0:.1f} Z"
        stripes.append(f'<path d="{sd}" fill="{stripe_col}" opacity="0.88"/>')

    waist_knot = (
        f'<path d="M {wl + 2.0:.1f} {y_w + 10.0:.1f} Q {cx_f:.1f} {y_w + 30.0:.1f} {wr - 2.0:.1f} {y_w + 10.0:.1f}" '
        f'fill="none" stroke="{trim}" stroke-width="16.0" stroke-linecap="round"/>'
        f'<circle cx="{cx_f:.1f}" cy="{y_w + 22.0:.1f}" r="14.0" fill="{trim}" stroke="{WARM_INK}" stroke-width="4.5"/>'
    )
    lower_svg = (
        f'<g class="cv98-vyaghracharma">'
        f'<path d="{body_d}" fill="{col}"/>'
        f'<path d="{sh_d}" fill="{sh_col}" opacity="0.40"/>'
        f'{"".join(stripes)}'
        f'<path d="{body_d}" fill="none" stroke="{WARM_INK}" stroke-width="6.0" stroke-linejoin="round"/>'
        f'{waist_knot}'
        f'</g>'
    )
    return {"back": "", "lower": lower_svg, "upper": "", "over": ""}


def _render_kshatriya_war_angarkha(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Tailored warrior angarkha tunic + sleek 2-tone sculpted kavacha breastplate (zero noisy grid lines)."""
    col, armor_col, trim, cream = pal["primary"], pal["secondary"], pal["trim"], pal["accent"]
    sh_col = _shade(col, 0.78)
    arm_sh = _shade(armor_col, 0.76)
    arm_hi = _tint(armor_col, 0.24)
    fold_col = _shade(col, 0.65)

    y_neck, y_sh, y_ch, y_w, y_h, y_k, y_a = a["y_neck"], a["y_sh"], a["y_ch"], a["y_w"], a["y_h"], a["y_k"], a["y_a"]
    nl, nr = a["neck_l"], a["neck_r"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    hl, hr = a["h_l"] - 10.0, a["h_r"] + 10.0
    cx = a["cx"]
    cx_f = a["cx_f"]

    # Clean cream under-dhoti below tunic hem
    under_dhoti = _s_curve_skirt(a, view, cream, trim, contrast=None, flare=0.22, y_end=y_a, sway=sway * 0.7, pleats=2, border_w=20.0)

    # Flowing A-line flared warrior tunic skirt (knee-length, curved hem, clean diagonal overlap)
    tunic_skirt = _s_curve_skirt(a, view, col, trim, contrast=None, flare=0.46, y_end=y_k + 34.0, sway=sway, pleats=3, border_w=24.0)

    # Sleek 2-tone sculpted kavacha breastplate (clean graphic pectoral contour, ZERO grid slats!)
    k_bot = y_w + 14.0
    plate_d = (
        f"M {nl:.1f} {y_sh - 8.0:.1f} "
        f"Q {cx_f:.1f} {y_sh + 24.0:.1f} {nr:.1f} {y_sh - 8.0:.1f} "
        f"Q {_lerp(nr, sr, 0.5):.1f} {y_sh - 10.0:.1f} {sr + 8.0:.1f} {y_sh + 16.0:.1f} "
        f"C {sr + 12.0:.1f} {y_ch + 20.0:.1f} {wr + 8.0:.1f} {y_w - 40.0:.1f} {wr:.1f} {k_bot:.1f} "
        f"Q {cx_f:.1f} {k_bot + 24.0:.1f} {wl:.1f} {k_bot:.1f} "
        f"C {wl - 8.0:.1f} {y_w - 40.0:.1f} {sl - 12.0:.1f} {y_ch + 20.0:.1f} {sl - 8.0:.1f} {y_sh + 16.0:.1f} "
        f"Q {_lerp(sl, nl, 0.5):.1f} {y_sh - 10.0:.1f} {nl:.1f} {y_sh - 8.0:.1f} Z"
    )
    # Clean 2-tone cel shadow on left/under-chest
    plate_sh = (
        f"M {sl - 6.0:.1f} {y_sh + 18.0:.1f} "
        f"C {sl - 10.0:.1f} {y_ch + 20.0:.1f} {wl - 6.0:.1f} {y_w - 40.0:.1f} {wl:.1f} {k_bot:.1f} "
        f"Q {_lerp(wl, cx_f, 0.65):.1f} {k_bot + 16.0:.1f} {cx_f - 10.0:.1f} {k_bot + 18.0:.1f} "
        f"C {cx_f - 28.0:.1f} {y_ch + 36.0:.1f} {_lerp(sl, cx_f, 0.52):.1f} {y_sh + 42.0:.1f} {sl + 24.0:.1f} {y_sh + 10.0:.1f} Z"
    )
    # Clean central solar crest medallion + subtle pectoral curve (2 lines max!)
    pect_d = f"M {sl + 26.0:.1f} {y_ch + 34.0:.1f} Q {cx_f:.1f} {y_ch + 56.0:.1f} {sr - 26.0:.1f} {y_ch + 34.0:.1f}"
    # Rounded, clean shoulder pauldrons (single smooth curved cap, no spiky clutter)
    pauldron_l = (
        f"M {sl - 26.0:.1f} {y_sh + 46.0:.1f} "
        f"C {sl - 30.0:.1f} {y_sh - 6.0:.1f} {sl + 10.0:.1f} {y_sh - 26.0:.1f} {sl + 46.0:.1f} {y_sh - 4.0:.1f} "
        f"Q {sl + 12.0:.1f} {y_sh + 30.0:.1f} {sl - 26.0:.1f} {y_sh + 46.0:.1f} Z"
    )
    pauldron_r = (
        f"M {sr + 26.0:.1f} {y_sh + 46.0:.1f} "
        f"C {sr + 30.0:.1f} {y_sh - 6.0:.1f} {sr - 10.0:.1f} {y_sh - 26.0:.1f} {sr - 46.0:.1f} {y_sh - 4.0:.1f} "
        f"Q {sr - 12.0:.1f} {y_sh + 30.0:.1f} {sr + 26.0:.1f} {y_sh + 46.0:.1f} Z"
    )
    # Clean diagonal crimson sash across waist
    sash_d = f"M {wl - 4.0:.1f} {y_w + 4.0:.1f} Q {cx_f:.1f} {y_w + 26.0:.1f} {wr + 4.0:.1f} {y_w + 4.0:.1f}"
    upper_svg = (
        f'<g class="cv98-kshatriya-kavacha">'
        f'<path d="{plate_d}" fill="{armor_col}" stroke="{WARM_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<path d="{plate_sh}" fill="{arm_sh}" opacity="0.46"/>'
        f'<path d="M {cx_f + 16.0:.1f} {y_sh + 34.0:.1f} Q {sr - 16.0:.1f} {y_ch + 10.0:.1f} {wr - 24.0:.1f} {k_bot - 22.0:.1f}" fill="none" stroke="{arm_hi}" stroke-width="9.0" stroke-linecap="round" opacity="0.42"/>'
        f'<path d="{pect_d}" fill="none" stroke="{arm_sh}" stroke-width="4.5" stroke-linecap="round" opacity="0.70"/>'
        f'<circle cx="{cx_f:.1f}" cy="{y_ch + 16.0:.1f}" r="24.0" fill="{trim}" stroke="{WARM_INK}" stroke-width="4.5"/>'
        f'<circle cx="{cx_f:.1f}" cy="{y_ch + 16.0:.1f}" r="11.0" fill="{col}"/>'
        f'<path d="{pauldron_l}" fill="{armor_col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="{pauldron_r}" fill="{armor_col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="{sash_d}" fill="none" stroke="{col}" stroke-width="18.0" stroke-linecap="round"/>'
        f'<path d="{sash_d}" fill="none" stroke="{trim}" stroke-width="6.0" stroke-linecap="round"/>'
        f'</g>'
    )
    return {"back": "", "lower": under_dhoti + tunic_skirt, "upper": upper_svg, "over": ""}


def _render_asura_obsidian_war_drape(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Dramatic high-collar plum-charcoal/crimson-bronze war skirt & sweeping shoulder cape (clean graphic cel)."""
    col, crim, bronze, gold = pal["primary"], pal["secondary"], pal["trim"], pal["accent"]
    sh_col = _shade(col, 0.74)
    hi_col = _tint(col, 0.16)
    wave = math.sin(phase * 2.0 * math.pi) * 32.0 + sway

    y_neck, y_sh, y_ch, y_w, y_h, y_k, y_a = a["y_neck"], a["y_sh"], a["y_ch"], a["y_w"], a["y_h"], a["y_k"], a["y_a"]
    nl, nr = a["neck_l"], a["neck_r"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    cx = a["cx"]
    cx_f = a["cx_f"]

    # Sweeping dramatic asymmetric shoulder cape behind character
    cape_l = sl - (92.0 if view == "front" else 128.0) + wave * 1.1
    cape_r = sr + (92.0 if view == "front" else 34.0) + wave * 0.8
    cape_d = (
        f"M {sl - 8.0:.1f} {y_sh + 6.0:.1f} "
        f"C {sl - 62.0 + wave * 0.4:.1f} {y_w + 40.0:.1f} {cape_l + 14.0:.1f} {y_k + 40.0:.1f} {cape_l:.1f} {y_a - 24.0:.1f} "
        f"Q {cx + wave * 0.8:.1f} {y_a + 18.0:.1f} {cape_r:.1f} {y_a - 40.0:.1f} "
        f"C {cape_r - 12.0:.1f} {y_k + 20.0:.1f} {sr + 44.0 + wave * 0.3:.1f} {y_w + 20.0:.1f} {sr + 8.0:.1f} {y_sh + 6.0:.1f} Z"
    )
    back_svg = (
        f'<g class="cv98-asura-cape">'
        f'<path d="{cape_d}" fill="{crim}" stroke="{WARM_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<path d="M {cape_l + 6.0:.1f} {y_a - 36.0:.1f} Q {cx + wave * 0.8:.1f} {y_a + 4.0:.1f} {cape_r - 6.0:.1f} {y_a - 50.0:.1f}" fill="none" stroke="{bronze}" stroke-width="12.0" stroke-linecap="round"/>'
        f'</g>'
    )

    # Clean crimson war-skirt with bold bronze border & S-curve flow
    skirt = _s_curve_skirt(a, view, crim, bronze, contrast=col, flare=0.40, y_end=y_k + 125.0, sway=sway, pleats=3, border_w=26.0)

    # Dramatic high-collar sculpted bronze-obsidian cuirass (zero spiky noise!)
    collar_d = (
        f"M {nl - 18.0:.1f} {y_neck - 10.0:.1f} "
        f"Q {cx:.1f} {y_neck - 38.0:.1f} {nr + 18.0:.1f} {y_neck - 10.0:.1f} "
        f"L {nr + 6.0:.1f} {y_sh + 10.0:.1f} "
        f"Q {cx_f:.1f} {y_sh + 26.0:.1f} {nl - 6.0:.1f} {y_sh + 10.0:.1f} Z"
    )
    cuirass_d = (
        f"M {nl - 4.0:.1f} {y_sh - 4.0:.1f} "
        f"Q {cx_f:.1f} {y_sh + 28.0:.1f} {nr + 4.0:.1f} {y_sh - 4.0:.1f} "
        f"L {sr + 12.0:.1f} {y_sh + 14.0:.1f} "
        f"C {sr + 10.0:.1f} {y_ch + 24.0:.1f} {wr + 8.0:.1f} {y_w - 30.0:.1f} {wr:.1f} {y_w + 18.0:.1f} "
        f"Q {cx_f:.1f} {y_w + 46.0:.1f} {wl:.1f} {y_w + 18.0:.1f} "
        f"C {wl - 8.0:.1f} {y_w - 30.0:.1f} {sl - 10.0:.1f} {y_ch + 24.0:.1f} {sl - 12.0:.1f} {y_sh + 14.0:.1f} Z"
    )
    # Clean bronze V-chevron graphic accent + sweeping bronze shoulder mantle
    chev_d = f"M {sl + 20.0:.1f} {y_ch + 6.0:.1f} L {cx_f:.1f} {y_ch + 56.0:.1f} L {sr - 20.0:.1f} {y_ch + 6.0:.1f}"
    upper_svg = (
        f'<g class="cv98-asura-upper">'
        f'<path d="{collar_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="{cuirass_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<path d="M {sl + 10.0:.1f} {y_sh + 18.0:.1f} Q {cx_f:.1f} {y_sh + 42.0:.1f} {sr - 10.0:.1f} {y_sh + 18.0:.1f}" fill="none" stroke="{bronze}" stroke-width="14.0" stroke-linecap="round"/>'
        f'<path d="{chev_d}" fill="none" stroke="{gold}" stroke-width="9.0" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M {cx_f + 18.0:.1f} {y_ch - 6.0:.1f} Q {sr - 18.0:.1f} {y_ch + 40.0:.1f} {wr - 22.0:.1f} {y_w:.1f}" fill="none" stroke="{hi_col}" stroke-width="8.0" stroke-linecap="round" opacity="0.34"/>'
        f'<path d="M {wl - 4.0:.1f} {y_w + 12.0:.1f} Q {cx_f:.1f} {y_w + 34.0:.1f} {wr + 4.0:.1f} {y_w + 12.0:.1f}" fill="none" stroke="{bronze}" stroke-width="16.0" stroke-linecap="round"/>'
        f'</g>'
    )
    return {"back": back_svg, "lower": skirt, "upper": upper_svg, "over": ""}


def _render_rishi_valkala_drape(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Soft warm-ochre/terracotta bark-cloth uttariya & knee-calf dhoti with organic drape (zero grid)."""
    col, sec, cord = pal["primary"], pal["secondary"], pal["trim"]
    fold_col = _shade(col, 0.66)
    y_sh, y_w, y_k = a["y_sh"], a["y_w"], a["y_k"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    cx_f = a["cx_f"]

    # Organic knee-to-calf bark-cloth dhoti (clean broad warm ochre, 3 soft folds, zero bark grid!)
    skirt = _s_curve_skirt(a, view, col, sec, contrast=None, flare=0.22, y_end=y_k + 68.0, sway=sway, pleats=3, border_w=16.0)

    # Braided munja grass waist cord with gentle dangling ends
    cord_svg = (
        f'<g class="cv98-munja-cord">'
        f'<path d="M {wl + 2.0:.1f} {y_w + 8.0:.1f} Q {cx_f:.1f} {y_w + 26.0:.1f} {wr - 2.0:.1f} {y_w + 8.0:.1f}" fill="none" stroke="{cord}" stroke-width="11.0" stroke-linecap="round"/>'
        f'<path d="M {cx_f + 16.0:.1f} {y_w + 20.0:.1f} Q {cx_f + 26.0 + sway * 0.4:.1f} {y_w + 90.0:.1f} {cx_f + 18.0 + sway * 0.6:.1f} {y_w + 150.0:.1f}" fill="none" stroke="{cord}" stroke-width="7.0" stroke-linecap="round"/>'
        f'</g>'
    )

    # Single-shoulder organic valkala uttariya sash draping from left shoulder across torso to right hip
    sash_d = (
        f"M {sl + 12.0:.1f} {y_sh - 6.0:.1f} "
        f"Q {sl + 48.0:.1f} {y_sh - 10.0:.1f} {sl + 78.0:.1f} {y_sh + 12.0:.1f} "
        f"C {_lerp(sl + 78.0, wr, 0.45):.1f} {_lerp(y_sh, y_w, 0.45):.1f} {wr - 12.0:.1f} {y_w - 42.0:.1f} {wr + 4.0:.1f} {y_w + 4.0:.1f} "
        f"L {wr - 26.0:.1f} {y_w + 34.0:.1f} "
        f"C {_lerp(sl + 12.0, wr - 26.0, 0.55):.1f} {_lerp(y_sh + 30.0, y_w + 20.0, 0.55):.1f} {sl + 24.0:.1f} {y_sh + 64.0:.1f} {sl + 2.0:.1f} {y_sh + 24.0:.1f} Z"
    )
    sash_fold = (
        f"M {sl + 36.0:.1f} {y_sh + 14.0:.1f} "
        f"Q {_lerp(sl + 36.0, wr - 10.0, 0.5):.1f} {_lerp(y_sh + 20.0, y_w + 12.0, 0.5):.1f} {wr - 12.0:.1f} {y_w + 14.0:.1f}"
    )
    upper_svg = (
        f'<g class="cv98-valkala-sash">'
        f'<path d="{sash_d}" fill="{sec}" stroke="{WARM_INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'{_cel_fold_stroke(sash_fold, _shade(sec, 0.68), 3.8, 0.60)}'
        f'</g>'
    )
    return {"back": "", "lower": skirt + cord_svg, "upper": upper_svg, "over": ""}


def _render_royal_lehenga_choli(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Flowing wide-flared silk ghagra with crisp hem border, tailored choli & airy draped dupatta."""
    col, dup, trim = pal["primary"], pal["secondary"], pal["trim"]
    choli = _choli_blouse(a, view, col, trim, sweetheart=True)
    # Wide bell-curve flared ghagra skirt
    skirt = _s_curve_skirt(a, view, col, trim, contrast=None, flare=0.84, y_end=a["y_a"] + 10.0, sway=sway, pleats=4, border_w=36.0)
    # Airy translucent warm-marigold dupatta
    pb, pf = _flowing_pallu(a, view, dup, trim, sway=sway * 1.1, phase=phase, contrast=trim, translucent=True)
    return {"back": pb, "lower": skirt, "upper": choli, "over": pf}


def _render_court_sherwani_choga(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Sleek royal court robe with clean diagonal overlap, standing collar & silk kamarbandh sash."""
    col, sash_col, trim, ivory = pal["primary"], pal["secondary"], pal["trim"], pal["accent"]
    sh_col = _shade(col, 0.76)
    hi_col = _tint(col, 0.14)
    fold_col = _shade(col, 0.64)

    y_neck, y_sh, y_ch, y_w, y_h, y_k, y_a = a["y_neck"], a["y_sh"], a["y_ch"], a["y_w"], a["y_h"], a["y_k"], a["y_a"]
    nl, nr = a["neck_l"], a["neck_r"]
    sl, sr = a["sh_l"], a["sh_r"]
    wl, wr = a["w_l"] - 6.0, a["w_r"] + 6.0
    cx_f = a["cx_f"]

    # Clean ivory churidar / under-dhoti below choga hem
    under = _s_curve_skirt(a, view, ivory, trim, contrast=None, flare=0.14, y_end=y_a, sway=sway * 0.5, pleats=2, border_w=16.0)

    # Flowing flared lower choga coat skirt
    coat_lower = _s_curve_skirt(a, view, col, trim, contrast=None, flare=0.52, y_end=y_k + 88.0, sway=sway, pleats=3, border_w=26.0)

    # Tailored upper sherwani bodice with standing mandarin collar & clean diagonal overlap line
    bodice_d = (
        f"M {nl:.1f} {y_neck + 6.0:.1f} "
        f"Q {cx_f:.1f} {y_neck + 22.0:.1f} {nr:.1f} {y_neck + 6.0:.1f} "
        f"L {nr + 4.0:.1f} {y_sh - 4.0:.1f} "
        f"Q {_lerp(nr, sr, 0.55):.1f} {y_sh - 8.0:.1f} {sr + 8.0:.1f} {y_sh + 16.0:.1f} "
        f"C {sr + 10.0:.1f} {y_ch + 20.0:.1f} {wr + 8.0:.1f} {y_w - 30.0:.1f} {wr:.1f} {y_w + 18.0:.1f} "
        f"Q {cx_f:.1f} {y_w + 32.0:.1f} {wl:.1f} {y_w + 18.0:.1f} "
        f"C {wl - 8.0:.1f} {y_w - 30.0:.1f} {sl - 10.0:.1f} {y_ch + 20.0:.1f} {sl - 8.0:.1f} {y_sh + 16.0:.1f} "
        f"Q {_lerp(sl, nl, 0.55):.1f} {y_sh - 8.0:.1f} {nl - 4.0:.1f} {y_sh - 4.0:.1f} Z"
    )
    diag_d = (
        f"M {nl + 10.0:.1f} {y_sh - 2.0:.1f} "
        f"Q {cx_f + 16.0:.1f} {y_ch + 16.0:.1f} {wr - 26.0:.1f} {y_w + 10.0:.1f}"
    )
    kamar_d = f"M {wl - 4.0:.1f} {y_w + 8.0:.1f} Q {cx_f:.1f} {y_w + 28.0:.1f} {wr + 4.0:.1f} {y_w + 8.0:.1f}"
    kamar_tail = (
        f"M {cx_f + 22.0:.1f} {y_w + 20.0:.1f} "
        f"Q {cx_f + 46.0 + sway * 0.5:.1f} {y_h + 70.0:.1f} {cx_f + 34.0 + sway * 0.7:.1f} {y_k - 10.0:.1f} "
        f"L {cx_f + 6.0 + sway * 0.7:.1f} {y_k - 22.0:.1f} "
        f"Q {cx_f + 14.0 + sway * 0.4:.1f} {y_h + 60.0:.1f} {cx_f - 2.0:.1f} {y_w + 22.0:.1f} Z"
    )
    upper_svg = (
        f'<g class="cv98-sherwani">'
        f'<path d="{bodice_d}" fill="{col}" stroke="{WARM_INK}" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<path d="M {nl + 2.0:.1f} {y_neck + 14.0:.1f} Q {cx_f:.1f} {y_neck + 28.0:.1f} {nr - 2.0:.1f} {y_neck + 14.0:.1f}" fill="none" stroke="{trim}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="{diag_d}" fill="none" stroke="{trim}" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M {cx_f + 22.0:.1f} {y_sh + 30.0:.1f} Q {sr - 18.0:.1f} {y_ch + 20.0:.1f} {wr - 18.0:.1f} {y_w - 14.0:.1f}" fill="none" stroke="{hi_col}" stroke-width="8.0" stroke-linecap="round" opacity="0.30"/>'
        f'<path d="{kamar_tail}" fill="{sash_col}" stroke="{WARM_INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="{kamar_d}" fill="none" stroke="{sash_col}" stroke-width="22.0" stroke-linecap="round"/>'
        f'<path d="{kamar_d}" fill="none" stroke="{trim}" stroke-width="6.0" stroke-linecap="round"/>'
        f'</g>'
    )
    return {"back": "", "lower": under + coat_lower, "upper": upper_svg, "over": ""}


def _render_forest_vanavasa_drape(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Humble saffron-ochre exile drape for Rama/Sita/Lakshmana/Pandavas with gentle organic folds."""
    col, sec, trim = pal["primary"], pal["secondary"], pal["trim"]
    y_sh, y_w, y_a = a["y_sh"], a["y_w"], a["y_a"]
    sl, wr = a["sh_l"], a["w_r"] + 6.0

    # Soft flowing gerua/saffron lower wrap
    skirt = _s_curve_skirt(a, view, col, sec, contrast=None, flare=0.34, y_end=y_a - 12.0, sway=sway, pleats=3, border_w=20.0)

    # For female figures, add modest saffron blouse under the exile drape
    upper_parts: List[str] = []
    if a["f"]:
        upper_parts.append(_choli_blouse(a, view, col, sec, sweetheart=False))

    # Humble diagonal saffron uttariya sash + soft trailing tail
    pb, pf = _flowing_pallu(a, view, col, sec, sway=sway * 0.9, phase=phase, contrast=sec)
    return {"back": pb, "lower": skirt, "upper": "".join(upper_parts), "over": pf}


def _render_celestial_apsara_silk(a: dict, view: str, pal: dict, phase: float, sway: float) -> Dict[str, str]:
    """Airy layered warm-pastel silk ribbons & flowing petal-hem ankle-length skirt."""
    col, pastel, trim = pal["primary"], pal["secondary"], pal["trim"]
    wave = math.sin(phase * 2.0 * math.pi) * 34.0 + sway

    choli = _choli_blouse(a, view, col, trim, sweetheart=True)
    # Flowing scalloped petal-hem ankle skirt in luminous warm coral-rose + gold trim
    skirt = _s_curve_skirt(
        a, view, col, trim, contrast=None, flare=0.72, y_end=a["y_a"] + 10.0,
        sway=sway, pleats=4, border_w=22.0, scallop_hem=True,
    )
    # Floating celestial S-wave silk ribbons framing shoulders & arms
    y_sh, y_w, y_h = a["y_sh"], a["y_w"], a["y_h"]
    sl, sr = a["sh_l"], a["sh_r"]
    rib_l = (
        f"M {sl + 12.0:.1f} {y_sh + 14.0:.1f} "
        f"C {sl - 135.0 + wave * 0.6:.1f} {y_sh - 46.0:.1f} "
        f"{sl - 155.0 + wave:.1f} {y_w + 40.0:.1f} "
        f"{sl - 74.0 + wave * 1.2:.1f} {y_h + 170.0:.1f} "
        f"Q {sl - 48.0 + wave:.1f} {y_h + 186.0:.1f} {sl - 36.0 + wave * 1.0:.1f} {y_h + 154.0:.1f} "
        f"C {sl - 68.0 + wave * 0.7:.1f} {y_w + 50.0:.1f} "
        f"{sl - 58.0 + wave * 0.4:.1f} {y_sh + 24.0:.1f} {sl + 24.0:.1f} {y_sh + 42.0:.1f} Z"
    )
    rib_r = (
        f"M {sr - 12.0:.1f} {y_sh + 14.0:.1f} "
        f"C {sr + 135.0 + wave * 0.6:.1f} {y_sh - 46.0:.1f} "
        f"{sr + 155.0 + wave:.1f} {y_w + 40.0:.1f} "
        f"{sr + 74.0 + wave * 1.2:.1f} {y_h + 170.0:.1f} "
        f"Q {sr + 48.0 + wave:.1f} {y_h + 186.0:.1f} {sr + 36.0 + wave * 1.0:.1f} {y_h + 154.0:.1f} "
        f"C {sr + 68.0 + wave * 0.7:.1f} {y_w + 50.0:.1f} "
        f"{sr + 58.0 + wave * 0.4:.1f} {y_sh + 24.0:.1f} {sr - 24.0:.1f} {y_sh + 42.0:.1f} Z"
    )
    back_svg = (
        f'<g class="cv98-apsara-ribbons" opacity="0.88">'
        f'<path d="{rib_l}" fill="{pastel}" stroke="{WARM_INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        f'{"" if view == "side" else f"""<path d="{rib_r}" fill="{pastel}" stroke="{WARM_INK}" stroke-width="4.6" stroke-linejoin="round"/>"""}'
        f'</g>'
    )
    # Airy translucent diagonal silk veil across bodice
    _, veil_f = _flowing_pallu(a, view, pastel, trim, sway=sway * 1.1, phase=phase, contrast=trim, translucent=True)
    return {"back": back_svg, "lower": skirt, "upper": choli, "over": veil_f}


_RENDERERS = {
    "banarasi_royal_sari_clean": _render_banarasi_royal_sari,
    "nauvari_warrior_sari_clean": _render_nauvari_warrior_sari,
    "kanchipuram_devi_sari_clean": _render_kanchipuram_devi_sari,
    "pitambara_dhoti_clean": _render_pitambara_dhoti,
    "vyaghracharma_shiva_clean": _render_vyaghracharma_shiva,
    "kshatriya_war_angarkha_clean": _render_kshatriya_war_angarkha,
    "asura_obsidian_war_drape_clean": _render_asura_obsidian_war_drape,
    "rishi_valkala_drape_clean": _render_rishi_valkala_drape,
    "royal_lehenga_choli_clean": _render_royal_lehenga_choli,
    "court_sherwani_choga_clean": _render_court_sherwani_choga,
    "forest_vanavasa_drape_clean": _render_forest_vanavasa_drape,
    "celestial_apsara_silk_clean": _render_celestial_apsara_silk,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def render_clothes_variety_layers(
    style: str,
    view: str = "front",
    facing: int = 1,
    palette: Optional[Dict[str, str]] = None,
    phase: float = 0.0,
    uid: Optional[str] = None,
    gender: Optional[str] = None,
    build: float = 1.0,
    cloth_sway: float = 0.0,
    pallu_sway: float = 0.0,
    stride: float = 0.0,
) -> Dict[str, str]:
    """Render a clothing variety into depth-sorted Figure layers (`back`, `lower`, `upper`, `over`)."""
    key = (style or "").strip().lower().replace("-", "_").replace(" ", "_")
    if key not in CLOTHES_VARIETIES:
        raise KeyError(
            f"Unknown clothes variety {style!r}. Available: {sorted(CLOTHES_VARIETIES.keys())}"
        )
    meta = CLOTHES_VARIETIES[key]
    v = _norm_view(view)
    fd = _safe_facing(facing, 1)
    g = gender if gender in ("male", "female") else meta["default_gender"]
    b = _clamp(_sf(build, 1.0), 0.72, 1.35)
    ph = _sf(phase, 0.0) % 1.0
    sway = _clamp(_sf(cloth_sway, 0.0) * 18.0 + _sf(pallu_sway, 0.0) * 10.0 + _sf(stride, 0.0) * 14.0, -55.0, 55.0)
    if v != "front":
        sway *= fd
    sway += math.sin(ph * 2.0 * math.pi) * 14.0

    pal = dict(meta["palette"])
    if isinstance(palette, dict):
        for k in ("primary", "secondary", "trim", "accent"):
            if palette.get(k):
                pal[k] = str(palette[k])
        if palette.get("color"):
            pal["primary"] = str(palette["color"])

    a = _anchors(v, g, b)
    _ = uid or _next_uid(key[:6])
    layers = _RENDERERS[key](a, v, pal, ph, sway)

    if v in ("three_quarter", "side") and fd < 0:
        layers = {k: _mirror_svg(val, cx=540.0) for k, val in layers.items()}
    return layers


def render_clothes_variety(
    style: str,
    view: str = "front",
    facing: int = 1,
    palette: Optional[Dict[str, str]] = None,
    phase: float = 0.0,
    uid: Optional[str] = None,
    gender: Optional[str] = None,
    build: float = 1.0,
    cloth_sway: float = 0.0,
    pallu_sway: float = 0.0,
    stride: float = 0.0,
) -> Tuple[str, str]:
    """Render any of the 12 uncluttered Indian clothing varieties as `(back_svg, front_svg)`."""
    layers = render_clothes_variety_layers(
        style=style,
        view=view,
        facing=facing,
        palette=palette,
        phase=phase,
        uid=uid,
        gender=gender,
        build=build,
        cloth_sway=cloth_sway,
        pallu_sway=pallu_sway,
        stride=stride,
    )
    back_svg = layers.get("back", "")
    front_svg = layers.get("lower", "") + layers.get("upper", "") + layers.get("over", "")
    return back_svg, front_svg


def render_clothes_catalog_sheet(
    out_path: str,
    width: int = 1280,
    height: int = 720,
) -> str:
    """Render a 4x3 showcase sheet displaying all 12 uncluttered clothing varieties on full-body figures."""
    import cairosvg
    from PIL import Image
    import crayon_human as ch

    styles = list(CLOTHES_VARIETIES.keys())
    cols, rows = 4, 3
    header_h = 42
    cw = width // cols
    rh = (height - header_h) // rows

    parts: List[str] = [
        f'<rect width="{width}" height="{height}" fill="{WARM_CREAM}"/>',
        f'<rect x="0" y="0" width="{width}" height="{header_h}" fill="#e6d3b3"/>',
        f'<text x="20" y="28" font-family="DejaVu Sans, sans-serif" font-size="18" font-weight="bold" fill="{WARM_INK}">'
        f'Kit v98.0.0 — 12 De-Cluttered, S-Curve Indian Clothing Varieties (Warm Crayon Palette)</text>',
    ]

    views_cycle = ["front", "three_quarter", "front", "side"]
    for idx, st in enumerate(styles):
        meta = CLOTHES_VARIETIES[st]
        r = idx // cols
        c = idx % cols
        x0 = c * cw
        y0 = header_h + r * rh
        v = views_cycle[c]
        g = meta["default_gender"]
        fig = ch.Figure(
            f"cat_{idx}",
            gender=g,
            view=v,
            facing=1,
            lower="none",
            hair="long" if g == "female" else "long",
        )
        layers = render_clothes_variety_layers(st, view=v, facing=1, gender=g, phase=0.12 * idx)
        if layers.get("back"):
            fig.add("back", layers["back"])
        if layers.get("lower"):
            fig.add("lower2", layers["lower"])
        if layers.get("upper"):
            fig.add("arms" if v == "front" else "upper", layers["upper"])
        if layers.get("over"):
            fig.add("front", layers["over"])

        # Card container
        parts.append(
            f'<rect x="{x0 + 6}" y="{y0 + 5}" width="{cw - 12}" height="{rh - 10}" rx="10" '
            f'fill="#fbf5e8" stroke="#ccb38e" stroke-width="1.8"/>'
        )
        sc = (rh - 38) / 1450.0
        tx = x0 + cw * 0.5 - 540.0 * sc
        ty = y0 + rh - 24.0 - 1895.0 * sc
        parts.append(f'<g transform="translate({tx:.1f},{ty:.1f}) scale({sc:.4f})">{fig.svg()}</g>')
        parts.append(
            f'<text x="{x0 + cw * 0.5:.1f}" y="{y0 + rh - 10}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="11.5" font-weight="bold" fill="{WARM_INK}">'
            f'{idx + 1}. {html.escape(meta["label"])} ({v.replace("_", "/")})</text>'
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">{"".join(parts)}</svg>'
    )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    png_bytes = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=width, output_height=height)
    Image.open(io.BytesIO(png_bytes)).convert("RGB").save(out_path)
    return out_path
