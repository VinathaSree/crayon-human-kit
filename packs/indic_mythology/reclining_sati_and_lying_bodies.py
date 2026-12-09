"""Lying / Lifeless Sati & Carried-Body Studio Module (Warm Crayon Anime Studio v90.0.0).

Dedicated, deeply respectful, anatomically grounded 2D/2.5D SVG studio module for
rendering:
  1. Gravity-settled horizontal lying / lifeless / resting bodies
     (`render_lying_body_svg`, `dead_sati_scene_frame`) — constructed from true
     ground-contact horizontal silhouettes rather than rotated standing rigs.
  2. Iconic *Sati-Viyoga* compositions (`shiva_carrying_sati_frame`) — grief-stricken
     Lord Shiva striding forward cradling lifeless Devi Sati across his forearms with
     true gravitational sag, cascading vertical hair, drooping limp arm, and
     phase-lagged hanging Banarasi sari drape.

Strictly obeys the warm grainy Shin-chan crayon palette:
  - Zero pure black, zero pure white
  - Zero neon RGB (HSV S > 0.92 and V > 0.95)
  - Zero cold cyan (HSV H in [175, 205] deg with S > 0.55)
  - Hand-drawn round-cap sepia/plum ink strokes (1.8px - 3.6px)
  - Built-in SVG wax-crayon turbulence wobble & warm paper grain finish
  - 100% NaN/Inf safe, zero duplicate SVG IDs, safe framing margins (zero clipping)
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Tuple

__all__ = [
    "PALETTE",
    "SUPPORTED_CHARACTERS",
    "SUPPORTED_POSES",
    "SUPPORTED_LYING_VIEWS",
    "SUPPORTED_CARRY_VIEWS",
    "SUPPORTED_MOODS",
    "USAGE_NOTES",
    "render_lying_body_svg",
    "dead_sati_scene_frame",
    "shiva_carrying_sati_frame",
]

# ---------------------------------------------------------------------------
# Warm Grainy Shin-chan Crayon Palette (100% palette_audit --strict --strict-fx clean)
# ---------------------------------------------------------------------------
INK_SEPIA = "#2a1d14"
INK_UMBER = "#3a2418"
INK_PLUM = "#2a1d3a"
INK_SOFT = "#4a3222"

PARCHMENT_BG = "#f4ead6"
PARCHMENT_MID = "#e8dac0"
PARCHMENT_DEEP = "#d6c29f"
WARM_IVORY = "#faf2dc"
BUTTER_CREAM = "#fff8dc"
ASH_CREAM = "#efe6d2"

# Sati / Parvati / Sita warm tones
SKIN_SATI = "#ebb98e"
SKIN_SATI_SHAD = "#d29a6e"
SKIN_SATI_RIM = "#f6d4b2"
SKIN_PARVATI = "#ecc096"
SKIN_PARVATI_SHAD = "#d4a074"
SKIN_SITA = "#e6b488"
SKIN_SITA_SHAD = "#cc966a"
SKIN_WARRIOR = "#d69c6e"
SKIN_WARRIOR_SHAD = "#b57c50"
SKIN_ASURA = "#8d7c86"
SKIN_ASURA_SHAD = "#6c5c68"

HAIR_DARK = "#2d201c"
HAIR_MID = "#48332c"
HAIR_SHEEN = "#6b4d42"

SARI_CRIMSON = "#b83228"
SARI_CRIMSON_DARK = "#88201a"
SARI_CRIMSON_HI = "#d24c3c"
ZARI_GOLD = "#d89c36"
ZARI_LIGHT = "#ecc264"
ZARI_DARK = "#a87420"
BINDI_RED = "#c43428"
LIP_ROSE = "#c27060"

# Shiva warm ash-slate & ascetic tones (low-S slate-indigo, zero cold cyan)
SHIVA_SKIN = "#9eb2c4"
SHIVA_SKIN_SHAD = "#788ea2"
SHIVA_SKIN_HI = "#bcccd8"
SHIVA_JATA = "#342218"
SHIVA_JATA_HI = "#583c2a"
SHIVA_GANGA_MIST = "#86a69a"
TIGER_OCHRE = "#d49236"
TIGER_SHAD = "#aa6c1e"
TIGER_STRIPE = "#3a2418"
RUDRAKSHA = "#8a4c28"
RUDRAKSHA_DARK = "#5c2e16"
SERPENT_SAGE = "#637c6e"
SERPENT_MARK = "#d4a650"

# Sandstone altar, petals, embers & mood skies
ALTAR_TOP = "#dcc4a4"
ALTAR_FACE = "#be9e7c"
ALTAR_SHAD = "#967658"
ALTAR_CLOTH = "#d49642"
SHADOW_SEPIA = "#462e20"
SHADOW_PLUM = "#3b283a"
MARIGOLD = "#e28c2c"
MARIGOLD_DEEP = "#c4681c"
JASMINE = "#f6eed8"
EMBER_CORE = "#f4c868"
EMBER_WARM = "#e27428"
EMBER_RED = "#c84624"

PALETTE: Dict[str, str] = {
    "ink_sepia": INK_SEPIA,
    "ink_umber": INK_UMBER,
    "ink_plum": INK_PLUM,
    "parchment_bg": PARCHMENT_BG,
    "warm_ivory": WARM_IVORY,
    "butter_cream": BUTTER_CREAM,
    "skin_sati": SKIN_SATI,
    "skin_sati_shad": SKIN_SATI_SHAD,
    "hair_dark": HAIR_DARK,
    "sari_crimson": SARI_CRIMSON,
    "sari_crimson_dark": SARI_CRIMSON_DARK,
    "zari_gold": ZARI_GOLD,
    "zari_light": ZARI_LIGHT,
    "shiva_skin": SHIVA_SKIN,
    "shiva_skin_shad": SHIVA_SKIN_SHAD,
    "shiva_jata": SHIVA_JATA,
    "tiger_ochre": TIGER_OCHRE,
    "rudraksha": RUDRAKSHA,
    "altar_top": ALTAR_TOP,
    "shadow_sepia": SHADOW_SEPIA,
    "marigold": MARIGOLD,
    "ember_core": EMBER_CORE,
    "ember_warm": EMBER_WARM,
}

SUPPORTED_CHARACTERS: Tuple[str, ...] = ("sati", "parvati", "sita", "warrior", "asura")
SUPPORTED_POSES: Tuple[str, ...] = ("peaceful_supine", "yagna_altar", "fallen_side", "resting_sleep")
SUPPORTED_LYING_VIEWS: Tuple[str, ...] = ("side", "3/4", "high_angle_40")
SUPPORTED_CARRY_VIEWS: Tuple[str, ...] = ("3/4", "side", "front")
SUPPORTED_MOODS: Tuple[str, ...] = ("yagna_embers", "twilight_grief", "cosmic_storm")

USAGE_NOTES: Dict[str, Any] = {
    "module": "reclining_sati_and_lying_bodies",
    "version": "90.0.0",
    "when_to_use": [
        "Daksha Yagna aftermath and *Sati-Viyoga* emotional climaxes where Devi Sati lies peacefully at the Yagna altar or is carried by grief-stricken Lord Shiva.",
        "Any Indian mythology beat requiring a genuinely gravity-settled lying, sleeping, fainted, or fallen body (`sati`, `parvati`, `sita`, `warrior`, `asura`) instead of a stiff standing figure rotated 90 degrees.",
        "Dignified, PG-safe sacred repose shots with soft golden radiance, fallen jasmine/marigold petals, and gentle warm-crayon embers.",
    ],
    "avoid_when": [
        "Standing, seated meditation (`padmasana`), or active combat stances — use `myth_gods`, `myth_devi`, or `full_body_rig_animator` instead.",
        "Graphic injury or gore — this module is strictly dignified, sacred, and YouTube PG-safe.",
        "Extreme wide establishing maps where characters occupy less than 6% of frame height.",
    ],
    "narration_beats": [
        "Beat 1 — Sacred Stillness: Slow push-in on `dead_sati_scene_frame(pose='yagna_altar', view='side', mood='yagna_embers')` as warm embers and jasmine petals drift over the silent Yagna altar.",
        "Beat 2 — Intimate Reverence: Cut to `dead_sati_scene_frame(pose='peaceful_supine', view='3/4', mood='twilight_grief')` highlighting Sati's serene closed eyelashes, fanned hair, and Banarasi sari folds.",
        "Beat 3 — Sati-Viyoga Lament: Transition to `shiva_carrying_sati_frame(view='3/4', mood='yagna_embers', walking=True)` as Rudra lifts and strides forward cradling Sati.",
        "Beat 4 — Cosmic Wandering: Cut to `shiva_carrying_sati_frame(view='side', mood='cosmic_storm', walking=True)` showcasing the iconic silhouette of Shiva walking through grief with Sati's cascading hair and hanging crimson-gold *pallu*.",
    ],
    "recommended_views": {
        "side": "Strongest silhouette clarity for both `yagna_altar` repose and Shiva's walking cradle stride with vertical cascading hair and hanging *pallu*.",
        "3/4": "Best emotional storytelling angle for facial serenity, collarbone/jewelry detail, and Shiva's tender bowed gaze over Sati.",
        "high_angle_40": "Ideal overhead reverence angle for `render_lying_body_svg` / `dead_sati_scene_frame`, revealing fanned hair waves and pooled Banarasi sari folds on the flower-strewn floor.",
        "front": "Iconic symmetrical *Sati-Viyoga* frontal march for `shiva_carrying_sati_frame`, emphasizing Rudra's quiet devastation and broad cradling embrace.",
    },
    "recommended_sfx": {
        "yagna_embers": ["temple_bell_ghanta", "petal_wind_chime"],
        "twilight_grief": ["temple_bell_ghanta", "petal_wind_chime"],
        "cosmic_storm": ["temple_bell_ghanta", "impact_thunder_thump", "shankha_conch_blow"],
        "shiva_stride": ["temple_bell_ghanta", "petal_wind_chime", "impact_thunder_thump"],
    },
}

_UID_COUNTER = 0
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------------------------------------------------------------------------
# Numeric & Color Safety Helpers (NaN / Inf Safe, Palette-Safe)
# ---------------------------------------------------------------------------
def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    return f


def _safe_int(val: Any, default: int, lo: int = 16, hi: int = 8192) -> int:
    f = _safe_float(val, float(default))
    iv = int(round(f))
    return max(lo, min(hi, iv))


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _safe_float(val, lo)
    return lo if v < lo else (hi if v > hi else v)


def _fmt(val: float) -> str:
    v = _safe_float(val, 0.0)
    if abs(v) < 1e-6:
        v = 0.0
    return f"{v:.1f}"


def _next_uid(uid: Optional[str], prefix: str = "rsb") -> str:
    global _UID_COUNTER
    if uid and isinstance(uid, str):
        cleaned = re.sub(r"[^a-zA-Z0-9_-]", "", uid.strip())
        if cleaned:
            return cleaned
    _UID_COUNTER += 1
    return f"{prefix}_{_UID_COUNTER}"


def _sanitize_hex(color: Any, fallback: str) -> str:
    if not isinstance(color, str):
        return fallback
    c = color.strip().lower()
    if not _HEX_RE.match(c):
        return fallback
    r = int(c[1:3], 16)
    g = int(c[3:5], 16)
    b = int(c[5:7], 16)
    if r == 0 and g == 0 and b == 0:
        return INK_SEPIA
    if r == 255 and g == 255 and b == 255:
        return WARM_IVORY
    return c


def _shade_hex(hex_col: str, factor: float) -> str:
    c = _sanitize_hex(hex_col, SARI_CRIMSON)
    f = _clamp(factor, 0.25, 1.55)
    r = int(round(_clamp(int(c[1:3], 16) * f, 18.0, 248.0)))
    g = int(round(_clamp(int(c[3:5], 16) * f, 16.0, 244.0)))
    b = int(round(_clamp(int(c[5:7], 16) * f, 14.0, 232.0)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _norm_view(view: Any, allowed: Tuple[str, ...], default: str) -> str:
    v = str(view or default).strip().lower().replace("three_quarter", "3/4").replace("three-quarter", "3/4")
    if v in ("34", "3_4", "threequarter"):
        v = "3/4"
    elif v in ("high_angle", "high", "top_40", "crane"):
        v = "high_angle_40"
    elif v in ("profile", "left", "right"):
        v = "side"
    return v if v in allowed else default


def _norm_choice(val: Any, allowed: Tuple[str, ...], default: str) -> str:
    s = str(val or default).strip().lower()
    return s if s in allowed else default


def _char_palette(character: str, sari_color: str, zari_color: str) -> Dict[str, str]:
    ch = _norm_choice(character, SUPPORTED_CHARACTERS, "sati")
    sari = _sanitize_hex(sari_color, SARI_CRIMSON)
    zari = _sanitize_hex(zari_color, ZARI_GOLD)
    if ch == "parvati":
        return {
            "skin": SKIN_PARVATI, "skin_shad": SKIN_PARVATI_SHAD, "skin_rim": SKIN_SATI_RIM,
            "hair": HAIR_DARK, "hair_hi": HAIR_MID,
            "cloth": sari, "cloth_dark": _shade_hex(sari, 0.74), "cloth_hi": _shade_hex(sari, 1.15),
            "zari": zari, "zari_hi": _shade_hex(zari, 1.15), "zari_dark": _shade_hex(zari, 0.76),
            "bindi": BINDI_RED, "lip": LIP_ROSE, "female": "1",
        }
    if ch == "sita":
        return {
            "skin": SKIN_SITA, "skin_shad": SKIN_SITA_SHAD, "skin_rim": SKIN_SATI_RIM,
            "hair": HAIR_DARK, "hair_hi": HAIR_MID,
            "cloth": sari, "cloth_dark": _shade_hex(sari, 0.74), "cloth_hi": _shade_hex(sari, 1.15),
            "zari": zari, "zari_hi": _shade_hex(zari, 1.15), "zari_dark": _shade_hex(zari, 0.76),
            "bindi": BINDI_RED, "lip": LIP_ROSE, "female": "1",
        }
    if ch == "warrior":
        base_c = sari if sari != SARI_CRIMSON else "#a84428"
        return {
            "skin": SKIN_WARRIOR, "skin_shad": SKIN_WARRIOR_SHAD, "skin_rim": "#e8ba92",
            "hair": HAIR_DARK, "hair_hi": HAIR_MID,
            "cloth": base_c, "cloth_dark": _shade_hex(base_c, 0.74), "cloth_hi": _shade_hex(base_c, 1.15),
            "zari": zari, "zari_hi": _shade_hex(zari, 1.15), "zari_dark": _shade_hex(zari, 0.76),
            "bindi": "#d88a2c", "lip": "#a86854", "female": "0",
        }
    if ch == "asura":
        return {
            "skin": SKIN_ASURA, "skin_shad": SKIN_ASURA_SHAD, "skin_rim": "#a898a2",
            "hair": "#281d22", "hair_hi": "#44323a",
            "cloth": "#7e2d28", "cloth_dark": "#5c1f1c", "cloth_hi": "#9c3e36",
            "zari": "#b88234", "zari_hi": "#d4a04a", "zari_dark": "#845820",
            "bindi": "#c4422a", "lip": "#6d5058", "female": "0",
        }
    return {
        "skin": SKIN_SATI, "skin_shad": SKIN_SATI_SHAD, "skin_rim": SKIN_SATI_RIM,
        "hair": HAIR_DARK, "hair_hi": HAIR_MID,
        "cloth": sari, "cloth_dark": _shade_hex(sari, 0.74), "cloth_hi": _shade_hex(sari, 1.14),
        "zari": zari, "zari_hi": _shade_hex(zari, 1.14), "zari_dark": _shade_hex(zari, 0.76),
        "bindi": BINDI_RED, "lip": LIP_ROSE, "female": "1",
    }


# ---------------------------------------------------------------------------
# Shared SVG Filters & Crayon Grain Helpers (Zero Duplicate IDs)
# ---------------------------------------------------------------------------
def _crayon_defs(uid: str, phase: float, width: int, height: int) -> str:
    boil_seed = 1 + (int(round(_safe_float(phase, 0.5) * 10.0)) % 12)
    return (
        f'<defs>'
        f'<filter id="{uid}_wobble" x="-6%" y="-6%" width="112%" height="112%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.020" numOctaves="2" '
        f'seed="{boil_seed}" result="noise"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="noise" scale="2.0" '
        f'xChannelSelector="R" yChannelSelector="G"/>'
        f'</filter>'
        f'<filter id="{uid}_grain" x="0%" y="0%" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.68" numOctaves="3" '
        f'seed="{boil_seed + 17}" result="gnoise"/>'
        f'<feColorMatrix type="matrix" values='
        f'"0 0 0 0 0.42  0 0 0 0 0.30  0 0 0 0 0.18  0 0 0 0.09 0" '
        f'in="gnoise" result="tinted"/>'
        f'</filter>'
        f'<radialGradient id="{uid}_divine_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{BUTTER_CREAM}" stop-opacity="0.62"/>'
        f'<stop offset="45%" stop-color="{ZARI_LIGHT}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{ZARI_GOLD}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_vignette" cx="50%" cy="48%" r="64%">'
        f'<stop offset="60%" stop-color="{SHADOW_SEPIA}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{SHADOW_SEPIA}" stop-opacity="0.32"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_ember_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{EMBER_CORE}" stop-opacity="0.90"/>'
        f'<stop offset="52%" stop-color="{EMBER_WARM}" stop-opacity="0.42"/>'
        f'<stop offset="100%" stop-color="{EMBER_RED}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )


def _paper_finish_overlay(uid: str, width: int, height: int) -> str:
    return (
        f'<g id="{uid}_finish" pointer-events="none">'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PARCHMENT_MID}" '
        f'opacity="0.06" filter="url(#{uid}_grain)"/>'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_vignette)"/>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Soft Organic Petals & Glowing Embers (Sacred, PG-Safe Atmosphere)
# ---------------------------------------------------------------------------
def _render_petals_and_embers(
    cx: float,
    cy: float,
    span_x: float,
    span_y: float,
    phase: float,
    uid: str,
    include_embers: bool = True,
    count_petals: int = 18,
    count_embers: int = 20,
) -> str:
    p = _safe_float(phase, 0.5)
    parts: List[str] = [f'<g id="{uid}_sacred_atmos">']
    for i in range(count_petals):
        t = (i * 0.6180339) % 1.0
        px = cx + (t - 0.5) * span_x * 1.15
        py_base = cy + math.sin(i * 2.13) * span_y * 0.28
        drift_x = math.sin(p * math.tau + i * 1.1) * (9.0 if i % 3 == 0 else 2.0)
        drift_y = math.cos(p * math.tau + i * 0.9) * 4.5 if i % 3 == 0 else 0.0
        rot = (i * 47 + p * 24.0) % 360.0
        x = px + drift_x
        y = py_base + drift_y
        if i % 3 == 0:
            parts.append(
                f'<g transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(rot)})" opacity="0.88">'
                f'<ellipse cx="-3.2" cy="0" rx="3.4" ry="1.8" fill="{JASMINE}"/>'
                f'<ellipse cx="3.2" cy="0" rx="3.4" ry="1.8" fill="{JASMINE}"/>'
                f'<ellipse cx="0" cy="-3.2" rx="1.8" ry="3.4" fill="{JASMINE}"/>'
                f'<ellipse cx="0" cy="3.2" rx="1.8" ry="3.4" fill="{JASMINE}"/>'
                f'<circle cx="0" cy="0" r="1.4" fill="{ZARI_GOLD}"/>'
                f'</g>'
            )
        else:
            fill = MARIGOLD if i % 2 == 0 else MARIGOLD_DEEP
            parts.append(
                f'<path d="M-5.5,0 Q0,-4.2 5.5,0 Q0,3.0 -5.5,0 Z" '
                f'transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(rot)})" '
                f'fill="{fill}" opacity="0.84"/>'
            )

    if include_embers:
        for j in range(count_embers):
            u = (j * 0.754877) % 1.0
            rise = ((p + j * 0.17) % 1.0)
            ex = cx + (u - 0.5) * span_x * 1.28 + math.sin(rise * math.tau + j) * 16.0
            ey = cy + span_y * 0.35 - rise * span_y * 1.55
            er = 1.9 + (j % 3) * 1.15
            op = math.sin(rise * math.pi) * 0.88
            if op > 0.08:
                parts.append(
                    f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(er * 2.8)}" '
                    f'fill="{EMBER_WARM}" opacity="{op * 0.26:.2f}"/>'
                    f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(er)}" '
                    f'fill="{EMBER_CORE if j % 2 == 0 else EMBER_WARM}" opacity="{op:.2f}"/>'
                )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 1. TRUE GRAVITY-SETTLED HORIZONTAL LYING BODY RENDERER
#    (Dedicated horizontal silhouettes — NEVER a rotated standing rig!)
# ---------------------------------------------------------------------------
def _organic_floor_hair_side(pal: Dict[str, str], hair_sway: float, is_fem: bool, uid: str) -> str:
    s = hair_sway
    out = (
        f'<g id="{uid}_hair_fan">'
        f'<path d="M-166,-46 C-194,-48 -216,-30 -238,-18 C-254,-10 -272,-6 -280,2 '
        f'C-266,11 -242,8 -218,10 C-192,12 -168,8 -150,2 C-148,-16 -152,-34 -166,-46 Z" '
        f'fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M-174,-42 C-204,-38 -226,-20 -252,-12 C-266,-8 -278,-12 -286,-4 '
        f'C-274,4 -252,2 -228,-4 C-206,-10 -186,-16 -168,-26" '
        f'fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-168,-16 C-198,-8 -224,2 -254,{_fmt(6 + s * 0.4)} '
        f'C-268,{_fmt(8 + s * 0.5)} -274,{_fmt(13 + s * 0.5)} -258,{_fmt(14 + s * 0.4)} '
        f'C-234,15 -202,10 -164,2" fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.0"/>'
        f'<path d="M-182,-34 C-206,-26 -228,-14 -252,-6" fill="none" stroke="{pal["hair_hi"]}" stroke-width="2.1" opacity="0.72"/>'
        f'<path d="M-178,-18 C-204,-10 -226,0 -248,6" fill="none" stroke="{pal["hair_hi"]}" stroke-width="1.8" opacity="0.65"/>'
    )
    if is_fem:
        out += (
            f'<path d="M-176,-42 C-184,-31 -185,-17 -178,-6" fill="none" '
            f'stroke="{JASMINE}" stroke-width="5.2" stroke-dasharray="2.5 5.5"/>'
        )
    out += "</g>"
    return out


def _lying_side_svg(pal: Dict[str, str], pose: str, phase: float, uid: str, character: str) -> str:
    p = _safe_float(phase, 0.5)
    breath = math.sin(p * math.tau) * (2.6 if pose == "resting_sleep" else 0.7)
    hair_sway = math.sin(p * math.tau) * 3.0
    is_fem = pal["female"] == "1"
    is_side_curl = (pose == "fallen_side")
    is_sleep = (pose == "resting_sleep")

    parts: List[str] = [f'<g id="{uid}_lying_side" stroke-linecap="round" stroke-linejoin="round">']

    if pose == "yagna_altar":
        parts.append(
            f'<g id="{uid}_altar_ledge">'
            f'<ellipse cx="4" cy="36" rx="296" ry="20" fill="{SHADOW_SEPIA}" opacity="0.24"/>'
            f'<path d="M-282,22 L282,22 L292,38 L-292,38 Z" '
            f'fill="{ALTAR_SHAD}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
            f'<path d="M-270,-2 L270,-2 L278,24 L-278,24 Z" '
            f'fill="{ALTAR_FACE}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
            f'<path d="M-274,-5 L274,-5 L270,4 L-270,4 Z" '
            f'fill="{ALTAR_TOP}" stroke="{INK_SEPIA}" stroke-width="2.0"/>'
            f'<path d="M-246,13 L246,13" stroke="{ALTAR_SHAD}" stroke-width="2.0" stroke-dasharray="18 10"/>'
            f'<path d="M-112,2 L138,2 L126,28 Q14,34 -98,26 Z" '
            f'fill="{ALTAR_CLOTH}" stroke="{INK_SEPIA}" stroke-width="2.0" opacity="0.88"/>'
            f'<path d="M-96,21 Q14,27 124,22" fill="none" stroke="{ZARI_LIGHT}" stroke-width="2.2"/>'
            f'</g>'
        )

    parts.append(
        f'<path d="M-266,4 C-216,-4 -140,-4 -55,-3 C30,-2 138,-4 248,4 '
        f'C214,15 110,16 -5,15 C-120,16 -226,14 -266,4 Z" '
        f'fill="{SHADOW_SEPIA}" opacity="0.34"/>'
        f'<ellipse cx="-164" cy="3" rx="70" ry="8.5" fill="{SHADOW_SEPIA}" opacity="0.36"/>'
        f'<ellipse cx="-8" cy="4" rx="116" ry="9.5" fill="{SHADOW_SEPIA}" opacity="0.34"/>'
        f'<ellipse cx="168" cy="4" rx="76" ry="8.0" fill="{SHADOW_SEPIA}" opacity="0.32"/>'
    )

    if is_fem and pose in ("yagna_altar", "peaceful_supine"):
        parts.append(
            f'<ellipse cx="-122" cy="-34" rx="112" ry="64" fill="{BUTTER_CREAM}" opacity="0.24"/>'
            f'<ellipse cx="-154" cy="-36" rx="58" ry="44" fill="{ZARI_LIGHT}" opacity="0.18"/>'
        )

    parts.append(_organic_floor_hair_side(pal, hair_sway, is_fem, uid))

    knee_x = 114.0 if not is_side_curl else 92.0
    knee_y = -40.0 if not is_side_curl else -54.0
    foot_x = 216.0 if not is_side_curl else 192.0
    parts.append(
        f'<g id="{uid}_far_foot">'
        f'<path d="M{_fmt(foot_x - 24)},-16 C{_fmt(foot_x - 6)},-18 {_fmt(foot_x + 14)},-22 '
        f'{_fmt(foot_x + 26)},-10 C{_fmt(foot_x + 28)},-2 {_fmt(foot_x + 14)},2 '
        f'{_fmt(foot_x - 16)},-2 Z" fill="{pal["skin_shad"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M{_fmt(foot_x - 18)},-17 C{_fmt(foot_x - 14)},-10 {_fmt(foot_x - 15)},-4 {_fmt(foot_x - 18)},-1" '
        f'fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
        f'</g>'
    )

    chest_y = -60.0 - breath
    waist_y = -42.0 - breath * 0.5
    hip_y = -62.0 if not is_side_curl else -68.0

    if is_fem:
        parts.append(
            f'<g id="{uid}_sari_body">'
            f'<path d="M-112,-14 C-92,-50 -58,{_fmt(chest_y)} -24,{_fmt(waist_y)} '
            f'C16,{_fmt(hip_y)} 74,{_fmt(hip_y + 6)} {_fmt(knee_x)},{_fmt(knee_y)} '
            f'C{_fmt(knee_x + 36)},-36 {_fmt(foot_x - 26)},-26 {_fmt(foot_x - 12)},-14 '
            f'C{_fmt(foot_x - 6)},-3 {_fmt(foot_x - 28)},4 {_fmt(knee_x + 10)},5 '
            f'C44,8 -38,9 -108,3 C-122,1 -120,-6 -112,-14 Z" '
            f'fill="{pal["cloth"]}" stroke="{INK_SEPIA}" stroke-width="2.6"/>'
            f'<path d="M-108,2 C-42,6 42,6 {_fmt(knee_x + 14)},3 '
            f'C{_fmt(foot_x - 22)},2 {_fmt(foot_x - 16)},-8 {_fmt(foot_x - 28)},-12 '
            f'C{_fmt(knee_x + 10)},-8 38,-12 -28,-10 C-68,-9 -96,-10 -110,-6 Z" '
            f'fill="{pal["cloth_dark"]}" opacity="0.72"/>'
            f'<path d="M-32,-40 C-10,-26 20,-18 54,-12" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
            f'<path d="M18,-56 C46,-38 78,-26 {_fmt(knee_x + 8)},-14" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
            f'<path d="M62,-54 C92,-40 122,-28 158,-18" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="1.8"/>'
            f'<path d="M-104,2 C-38,7 48,7 {_fmt(knee_x + 12)},4 '
            f'C{_fmt(foot_x - 36)},3 {_fmt(foot_x - 16)},-2 {_fmt(foot_x - 12)},-12" '
            f'fill="none" stroke="{pal["zari"]}" stroke-width="5.6"/>'
            f'<path d="M-104,2 C-38,7 48,7 {_fmt(knee_x + 12)},4 '
            f'C{_fmt(foot_x - 36)},3 {_fmt(foot_x - 16)},-2 {_fmt(foot_x - 12)},-12" '
            f'fill="none" stroke="{pal["zari_hi"]}" stroke-width="1.8" stroke-dasharray="7 5"/>'
            f'<path d="M-104,-38 C-84,-56 -52,{_fmt(chest_y - 2)} -18,-36 '
            f'C-6,-20 -12,2 -28,12 C-54,16 -86,10 -108,2 Z" '
            f'fill="{pal["cloth_hi"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
            f'<path d="M-102,-36 C-76,-48 -46,{_fmt(chest_y + 2)} -18,-34" '
            f'fill="none" stroke="{pal["zari"]}" stroke-width="4.4"/>'
            f'<path d="M-98,-26 C-72,-34 -44,-28 -22,-18" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="1.6"/>'
            f'<path d="M-112,-36 C-102,-48 -84,-48 -76,-34 C-78,-22 -96,-18 -110,-24 Z" '
            f'fill="{pal["cloth_dark"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
            f'<path d="M-78,-35 C-77,-26 -86,-20 -96,-20" fill="none" stroke="{pal["zari"]}" stroke-width="3.0"/>'
            f'</g>'
        )
    else:
        parts.append(
            f'<g id="{uid}_warrior_body">'
            f'<path d="M-112,-10 C-102,-52 -56,{_fmt(chest_y - 4)} -16,{_fmt(waist_y)} '
            f'C20,-52 72,-54 {_fmt(knee_x)},{_fmt(knee_y)} '
            f'C{_fmt(foot_x - 28)},-28 {_fmt(foot_x - 14)},-14 {_fmt(foot_x - 16)},-2 '
            f'C120,4 20,6 -108,2 Z" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.5"/>'
            f'<path d="M-104,-42 C-76,-58 -38,{_fmt(chest_y - 2)} -16,-38 '
            f'L-18,-8 C-48,-6 -82,-6 -106,-10 Z" '
            f'fill="{pal["zari_dark"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
            f'<path d="M-18,-44 C26,-56 76,-54 {_fmt(knee_x + 12)},{_fmt(knee_y + 2)} '
            f'C{_fmt(knee_x + 28)},-24 {_fmt(knee_x + 18)},-2 {_fmt(knee_x - 8)},4 '
            f'C44,6 -2,6 -22,2 Z" fill="{pal["cloth"]}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
            f'<path d="M-18,0 C36,4 88,4 {_fmt(knee_x + 6)},0" fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
            f'</g>'
        )

    parts.append(
        f'<g id="{uid}_near_foot">'
        f'<path d="M{_fmt(foot_x - 22)},-14 C{_fmt(foot_x - 4)},-16 {_fmt(foot_x + 16)},-24 '
        f'{_fmt(foot_x + 28)},-12 C{_fmt(foot_x + 32)},-3 {_fmt(foot_x + 16)},4 '
        f'{_fmt(foot_x - 18)},2 Z" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M{_fmt(foot_x - 18)},-15 C{_fmt(foot_x - 13)},-8 {_fmt(foot_x - 13)},-2 {_fmt(foot_x - 17)},3" '
        f'fill="none" stroke="{pal["zari"]}" stroke-width="5.2"/>'
        f'<path d="M{_fmt(foot_x - 18)},-15 C{_fmt(foot_x - 13)},-8 {_fmt(foot_x - 13)},-2 {_fmt(foot_x - 17)},3" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="1.6"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_head_group">'
        f'<path d="M-126,-26 C-118,-32 -106,-34 -96,-28 C-98,-14 -112,-10 -126,-12 Z" '
        f'fill="{pal["skin_shad"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-112,-32 C-104,-24 -102,-14 -108,-8" fill="none" stroke="{pal["zari"]}" stroke-width="3.6"/>'
        f'<path d="M-174,-22 C-176,-42 -162,-56 -142,-54 C-132,-53 -124,-46 -120,-38 '
        f'C-116,-34 -111,-34 -113,-30 C-116,-27 -115,-22 -119,-19 '
        f'C-123,-14 -129,-10 -138,-8 C-156,-5 -172,-10 -174,-22 Z" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
        f'<path d="M-162,-12 C-146,-10 -132,-14 -124,-20 C-134,-18 -148,-18 -162,-16 Z" '
        f'fill="{pal["skin_shad"]}" opacity="0.52"/>'
        f'<path d="M-174,-20 C-178,-42 -164,-58 -142,-56 C-152,-46 -156,-34 -154,-18 '
        f'C-162,-12 -170,-14 -174,-20 Z" fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<path d="M-142,-39 C-137,-35 -131,-35 -127,-39" fill="none" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<path d="M-140,-44 C-135,-46 -129,-45 -125,-42" fill="none" stroke="{INK_UMBER}" stroke-width="1.6"/>'
        f'<path d="M-121,-24 C-119,-22 -119,-20 -122,-19" fill="none" stroke="{pal["lip"]}" stroke-width="2.0"/>'
        f'<circle cx="-143" cy="-47" r="2.5" fill="{pal["bindi"]}" stroke="{INK_SEPIA}" stroke-width="0.8"/>'
    )
    if is_fem:
        parts.append(
            f'<circle cx="-150" cy="-22" r="3.4" fill="{pal["zari"]}" stroke="{INK_SEPIA}" stroke-width="1.4"/>'
            f'<path d="M-153,-18 L-147,-18 L-144,-9 C-148,-6 -152,-6 -156,-9 Z" '
            f'fill="{pal["zari"]}" stroke="{INK_SEPIA}" stroke-width="1.5"/>'
            f'<circle cx="-150" cy="-6" r="1.8" fill="{pal["zari_hi"]}"/>'
        )
    parts.append("</g>")

    if is_sleep:
        parts.append(
            f'<g id="{uid}_arms_sleep">'
            f'<path d="M-92,-28 C-76,-16 -54,-14 -38,-22 C-28,-26 -24,-20 -30,-12 '
            f'C-46,-2 -76,-4 -98,-18 Z" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
            f'<path d="M-42,-20 C-38,-14 -38,-10 -42,-8" fill="none" stroke="{pal["zari"]}" stroke-width="3.6"/>'
            f'</g>'
        )
    else:
        parts.append(
            f'<g id="{uid}_arms_limp">'
            f'<path d="M-82,-36 C-52,-42 -22,-38 2,-26 C12,-22 10,-14 0,-16 '
            f'C-24,-24 -52,-28 -82,-24 Z" fill="{pal["skin_shad"]}" stroke="{INK_SEPIA}" stroke-width="2.0" opacity="0.92"/>'
            f'<path d="M-96,-26 C-76,-14 -52,-4 -24,2 C-8,6 8,7 22,5 '
            f'C28,4 28,11 20,12 C4,15 -20,14 -44,8 C-68,2 -88,-6 -104,-16 Z" '
            f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
            f'<path d="M18,6 C26,6 31,9 29,12 M16,9 C23,10 27,13 24,15 M12,11 C18,13 21,15 18,16" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="1.6"/>'
            f'<path d="M4,3 C6,8 5,12 2,14" fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
            f'<path d="M-2,2 C0,7 -1,11 -4,13" fill="none" stroke="{pal["zari_hi"]}" stroke-width="2.2"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def _lying_three_quarter_svg(pal: Dict[str, str], pose: str, phase: float, uid: str, character: str) -> str:
    p = _safe_float(phase, 0.5)
    breath = math.sin(p * math.tau) * (2.4 if pose == "resting_sleep" else 0.7)
    hair_sway = math.sin(p * math.tau) * 3.0
    is_fem = pal["female"] == "1"

    parts: List[str] = [f'<g id="{uid}_lying_34" stroke-linecap="round" stroke-linejoin="round">']

    if pose == "yagna_altar":
        parts.append(
            f'<g id="{uid}_altar_34">'
            f'<path d="M-265,6 L-210,-46 L232,-46 L278,12 L262,34 L-275,34 Z" '
            f'fill="{ALTAR_FACE}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
            f'<path d="M-262,4 L-208,-44 L230,-44 L274,10 Z" '
            f'fill="{ALTAR_TOP}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
            f'<path d="M-256,22 L252,22" stroke="{ALTAR_SHAD}" stroke-width="2.0" stroke-dasharray="14 10"/>'
            f'</g>'
        )

    parts.append(
        f'<ellipse cx="-8" cy="4" rx="242" ry="26" fill="{SHADOW_SEPIA}" opacity="0.28"/>'
        f'<ellipse cx="-148" cy="-4" rx="82" ry="18" fill="{SHADOW_SEPIA}" opacity="0.34"/>'
        f'<ellipse cx="42" cy="8" rx="134" ry="18" fill="{SHADOW_SEPIA}" opacity="0.30"/>'
    )

    if is_fem and pose in ("yagna_altar", "peaceful_supine"):
        parts.append(
            f'<ellipse cx="-126" cy="-30" rx="96" ry="54" fill="{BUTTER_CREAM}" opacity="0.24"/>'
        )

    parts.append(
        f'<g id="{uid}_hair_34">'
        f'<path d="M-142,-58 C-182,-64 -222,-46 -252,-26 C-268,-16 -276,-4 -264,6 '
        f'C-244,16 -210,12 -184,16 C-158,20 -138,12 -124,2 C-120,-20 -126,-44 -142,-58 Z" '
        f'fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
        f'<path d="M-164,-44 C-198,-40 -230,-24 -266,{_fmt(-6 + hair_sway * 0.4)} '
        f'C-244,6 -202,4 -162,-6" fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.0"/>'
        f'<path d="M-178,-34 C-204,-26 -226,-14 -248,-4" fill="none" stroke="{pal["hair_hi"]}" stroke-width="2.2" opacity="0.72"/>'
        f'<path d="M-170,-12 C-196,-4 -218,4 -238,10" fill="none" stroke="{pal["hair_hi"]}" stroke-width="1.9" opacity="0.65"/>'
        f'</g>'
    )

    parts.append(
        f'<path d="M-98,-46 C-74,-58 -44,-58 -16,-48 C-4,-44 -6,-34 -18,-36 '
        f'C-44,-44 -72,-44 -94,-34 Z" fill="{pal["skin_shad"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
    )

    chest_y = -62.0 - breath
    if is_fem:
        parts.append(
            f'<g id="{uid}_sari_34">'
            f'<path d="M-108,-34 C-86,-62 -44,{_fmt(chest_y)} -4,-52 '
            f'C44,-66 96,-58 134,-34 C168,-26 196,-14 214,0 '
            f'C202,16 146,24 68,22 C-12,24 -76,18 -116,4 C-122,-8 -118,-22 -108,-34 Z" '
            f'fill="{pal["cloth"]}" stroke="{INK_SEPIA}" stroke-width="2.6"/>'
            f'<path d="M-112,4 C-46,18 52,20 142,16 C176,14 202,8 210,0 '
            f'C186,2 142,6 68,6 C-12,6 -72,4 -110,-6 Z" fill="{pal["cloth_dark"]}" opacity="0.68"/>'
            f'<path d="M8,-52 C42,-36 74,-18 118,-6" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
            f'<path d="M46,-56 C82,-38 116,-22 162,-8" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
            f'<path d="M-24,-34 C12,-14 58,-2 108,8" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="1.8"/>'
            f'<path d="M-110,4 C-44,18 56,22 148,17 C180,15 204,8 212,0" '
            f'fill="none" stroke="{pal["zari"]}" stroke-width="5.8"/>'
            f'<path d="M-110,4 C-44,18 56,22 148,17 C180,15 204,8 212,0" '
            f'fill="none" stroke="{pal["zari_hi"]}" stroke-width="1.8" stroke-dasharray="8 5"/>'
            f'<path d="M-104,-42 C-76,-58 -36,{_fmt(chest_y + 2)} -2,-40 '
            f'C8,-22 -6,4 -34,14 C-68,16 -96,10 -114,-2 Z" '
            f'fill="{pal["cloth_hi"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
            f'<path d="M-100,-40 C-70,-52 -36,{_fmt(chest_y + 6)} -4,-38" '
            f'fill="none" stroke="{pal["zari"]}" stroke-width="4.4"/>'
            f'</g>'
        )
    else:
        parts.append(
            f'<g id="{uid}_warrior_34">'
            f'<path d="M-108,-30 C-82,-62 -36,{_fmt(chest_y)} 4,-50 '
            f'C48,-58 98,-52 134,-30 C168,-20 198,-8 212,2 '
            f'C196,16 128,20 44,18 C-34,18 -88,12 -114,-2 Z" '
            f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.5"/>'
            f'<path d="M-100,-44 C-68,-58 -32,-54 -6,-40 L-14,-4 C-48,-2 -82,-4 -106,-14 Z" '
            f'fill="{pal["zari_dark"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
            f'<path d="M-10,-48 C42,-58 94,-52 136,-28 C144,-8 128,12 96,16 '
            f'C44,18 -4,14 -20,4 Z" fill="{pal["cloth"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
            f'</g>'
        )

    parts.append(
        f'<g id="{uid}_feet_34">'
        f'<path d="M196,-14 C214,-18 232,-16 240,-6 C242,2 226,6 202,2 Z" '
        f'fill="{pal["skin_shad"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M202,-14 C206,-7 206,-2 203,2" fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
        f'<path d="M188,2 C208,-2 228,0 238,10 C240,18 222,22 194,16 Z" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M196,1 C200,8 200,14 197,17" fill="none" stroke="{pal["zari"]}" stroke-width="4.8"/>'
        f'<path d="M196,1 C200,8 200,14 197,17" fill="none" stroke="{INK_SEPIA}" stroke-width="1.5"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_head_34">'
        f'<path d="M-126,-28 C-112,-38 -96,-38 -88,-26 C-92,-12 -108,-6 -124,-12 Z" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-108,-32 C-102,-22 -96,-12 -106,-6" fill="none" stroke="{pal["zari"]}" stroke-width="3.8"/>'
        f'<ellipse cx="-146" cy="-32" rx="28" ry="23" transform="rotate(-14 -146 -32)" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
        f'<path d="M-174,-28 C-178,-50 -158,-62 -134,-54 C-146,-48 -158,-38 -164,-22 '
        f'C-168,-14 -172,-18 -174,-28 Z" fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<path d="M-150,-36 C-145,-32 -139,-32 -135,-36" fill="none" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-134,-42 C-130,-39 -125,-39 -122,-42" fill="none" stroke="{INK_SEPIA}" stroke-width="1.9"/>'
        f'<path d="M-152,-41 C-146,-44 -140,-44 -136,-41" fill="none" stroke="{INK_UMBER}" stroke-width="1.5"/>'
        f'<path d="M-135,-46 C-130,-48 -126,-48 -123,-45" fill="none" stroke="{INK_UMBER}" stroke-width="1.4"/>'
        f'<path d="M-133,-34 C-129,-30 -128,-28 -131,-26" fill="none" stroke="{INK_SOFT}" stroke-width="1.5"/>'
        f'<path d="M-135,-22 C-131,-20 -126,-21 -124,-23" fill="none" stroke="{pal["lip"]}" stroke-width="2.1"/>'
        f'<circle cx="-142" cy="-46" r="2.6" fill="{pal["bindi"]}" stroke="{INK_SEPIA}" stroke-width="0.8"/>'
    )
    if is_fem:
        parts.append(
            f'<path d="M-154,-50 L-144,-47" stroke="{pal["zari"]}" stroke-width="1.8"/>'
            f'<circle cx="-158" cy="-20" r="3.4" fill="{pal["zari"]}" stroke="{INK_SEPIA}" stroke-width="1.4"/>'
            f'<path d="M-161,-16 L-155,-16 L-152,-7 C-156,-4 -160,-4 -164,-7 Z" '
            f'fill="{pal["zari"]}" stroke="{INK_SEPIA}" stroke-width="1.5"/>'
        )
    parts.append("</g>")

    parts.append(
        f'<g id="{uid}_near_arm_34">'
        f'<path d="M-98,-20 C-78,-4 -54,10 -24,18 C-8,22 8,24 22,21 '
        f'C28,20 28,27 18,29 C0,32 -26,28 -52,18 C-76,10 -94,-2 -108,-12 Z" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M18,22 C26,22 30,25 28,28 M15,25 C22,26 25,29 22,31" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="1.6"/>'
        f'<path d="M4,18 C6,23 5,28 2,30" fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
        f'</g>'
    )

    parts.append("</g>")
    return "".join(parts)


def _lying_high_angle_svg(pal: Dict[str, str], pose: str, phase: float, uid: str, character: str) -> str:
    p = _safe_float(phase, 0.5)
    hair_sway = math.sin(p * math.tau) * 3.0
    is_fem = pal["female"] == "1"

    parts: List[str] = [f'<g id="{uid}_lying_ha40" stroke-linecap="round" stroke-linejoin="round">']

    if pose == "yagna_altar":
        parts.append(
            f'<rect x="-272" y="-76" width="544" height="148" rx="14" '
            f'fill="{ALTAR_TOP}" stroke="{INK_SEPIA}" stroke-width="2.6"/>'
            f'<rect x="-258" y="-64" width="516" height="124" rx="10" '
            f'fill="none" stroke="{ALTAR_SHAD}" stroke-width="2.0" stroke-dasharray="14 8"/>'
        )

    parts.append(
        f'<ellipse cx="0" cy="4" rx="236" ry="56" fill="{SHADOW_SEPIA}" opacity="0.24"/>'
        f'<ellipse cx="-142" cy="-2" rx="74" ry="44" fill="{SHADOW_SEPIA}" opacity="0.28"/>'
    )

    if is_fem:
        parts.append(
            f'<ellipse cx="-134" cy="-6" rx="88" ry="64" fill="{BUTTER_CREAM}" opacity="0.24"/>'
        )

    parts.append(
        f'<g id="{uid}_hair_ha">'
        f'<path d="M-136,-34 C-178,-58 -232,-48 -256,-18 C-266,-2 -254,28 -226,42 '
        f'C-194,54 -152,44 -128,22 Z" fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.5"/>'
        f'<path d="M-166,-26 C-198,-36 -228,-24 -250,{_fmt(-6 + hair_sway * 0.4)}" '
        f'fill="none" stroke="{pal["hair_hi"]}" stroke-width="2.4" opacity="0.7"/>'
        f'<path d="M-164,18 C-194,30 -224,26 -244,10" '
        f'fill="none" stroke="{pal["hair_hi"]}" stroke-width="2.2" opacity="0.68"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_arms_ha">'
        f'<path d="M-92,-30 C-64,-52 -24,-56 14,-44 C26,-40 24,-28 12,-30 '
        f'C-22,-40 -56,-36 -82,-18 Z" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M-92,22 C-66,44 -28,50 14,42 C26,40 26,50 14,54 '
        f'C-30,62 -72,54 -102,30 Z" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.3"/>'
        f'<path d="M0,42 C2,48 2,52 -1,55" fill="none" stroke="{pal["zari"]}" stroke-width="4.2"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_body_ha">'
        f'<path d="M-104,-28 C-62,-44 12,-46 78,-36 C138,-28 184,-16 212,-4 '
        f'C218,10 198,26 156,34 C86,48 -14,48 -84,34 C-108,28 -114,4 -104,-28 Z" '
        f'fill="{pal["cloth"]}" stroke="{INK_SEPIA}" stroke-width="2.6"/>'
        f'<path d="M-96,28 C-22,42 82,42 156,28 C186,22 206,10 210,-2" '
        f'fill="none" stroke="{pal["zari"]}" stroke-width="5.8"/>'
        f'<path d="M-96,28 C-22,42 82,42 156,28 C186,22 206,10 210,-2" '
        f'fill="none" stroke="{pal["zari_hi"]}" stroke-width="1.8" stroke-dasharray="8 5"/>'
        f'<path d="M-102,-24 C-62,-36 -24,-28 4,-8 C12,12 -14,32 -54,34 C-84,32 -104,18 -106,-4 Z" '
        f'fill="{pal["cloth_hi"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<path d="M-96,-22 C-58,-30 -24,-22 2,-6" fill="none" stroke="{pal["zari"]}" stroke-width="4.4"/>'
        f'<path d="M22,-32 C64,-22 110,-12 162,-4" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
        f'<path d="M12,18 C64,22 114,18 164,10" fill="none" stroke="{pal["cloth_dark"]}" stroke-width="2.0"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_feet_ha">'
        f'<ellipse cx="222" cy="-10" rx="18" ry="8" transform="rotate(-10 222 -10)" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<ellipse cx="220" cy="14" rx="18" ry="8" transform="rotate(10 220 14)" '
        f'fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        f'<path d="M206,-16 L206,-4 M204,8 L204,20" stroke="{pal["zari"]}" stroke-width="4.4"/>'
        f'</g>'
    )

    parts.append(
        f'<g id="{uid}_head_ha">'
        f'<ellipse cx="-140" cy="-2" rx="28" ry="25" fill="{pal["skin"]}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
        f'<path d="M-168,-4 C-168,-26 -146,-32 -128,-22 C-144,-22 -156,-14 -160,-2 '
        f'C-156,12 -144,20 -128,20 C-146,28 -168,20 -168,-4 Z" '
        f'fill="{pal["hair"]}" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-144,-14 C-139,-11 -134,-11 -130,-14" fill="none" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<path d="M-144,10 C-139,13 -134,13 -130,10" fill="none" stroke="{INK_SEPIA}" stroke-width="2.1"/>'
        f'<circle cx="-148" cy="-2" r="2.7" fill="{pal["bindi"]}" stroke="{INK_SEPIA}" stroke-width="0.8"/>'
        f'<path d="M-123,-6 C-120,-2 -120,2 -123,6" fill="none" stroke="{pal["lip"]}" stroke-width="2.0"/>'
        f'</g>'
    )

    parts.append("</g>")
    return "".join(parts)


def render_lying_body_svg(
    character: str = "sati",
    pose: str = "yagna_altar",
    view: str = "side",
    facing: int = 1,
    phase: float = 0.5,
    sari_color: str = "#b83228",
    zari_color: str = "#d89c36",
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render a gravity-settled horizontal lying body SVG group anchored on ground y=0."""
    u = _next_uid(uid, "lying")
    ch = _norm_choice(character, SUPPORTED_CHARACTERS, "sati")
    ps = _norm_choice(pose, SUPPORTED_POSES, "yagna_altar")
    vw = _norm_view(view, SUPPORTED_LYING_VIEWS, "side")
    fc = -1 if _safe_float(facing, 1.0) < 0 else 1
    ph = _safe_float(phase, 0.5)
    sc = _clamp(_safe_float(scale, 1.0), 0.1, 4.0)
    pal = _char_palette(ch, sari_color, zari_color)

    if vw == "3/4":
        body = _lying_three_quarter_svg(pal, ps, ph, u, ch)
    elif vw == "high_angle_40":
        body = _lying_high_angle_svg(pal, ps, ph, u, ch)
    else:
        body = _lying_side_svg(pal, ps, ph, u, ch)

    sx = sc * fc
    return f'<g id="{u}" transform="scale({_fmt(sx)},{_fmt(sc)})">{body}</g>'


# ---------------------------------------------------------------------------
# Mood Backdrops (Warm Grainy Crayon Atmosphere)
# ---------------------------------------------------------------------------
def _render_mood_backdrop(
    mood: str,
    width: int,
    height: int,
    bg: str,
    phase: float,
    uid: str,
    ground_y: float,
) -> str:
    m = _norm_choice(mood, SUPPORTED_MOODS, "yagna_embers")
    p = _safe_float(phase, 0.5)
    base_bg = _sanitize_hex(bg, PARCHMENT_BG)
    parts: List[str] = [f'<g id="{uid}_bg">']

    if m == "twilight_grief":
        parts.append(
            f'<defs><linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#3c2a44"/>'
            f'<stop offset="38%" stop-color="#7c4c56"/>'
            f'<stop offset="72%" stop-color="#d2966e"/>'
            f'<stop offset="100%" stop-color="{PARCHMENT_MID}"/>'
            f'</linearGradient></defs>'
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_sky)"/>'
            f'<ellipse cx="{_fmt(width * 0.22)}" cy="{_fmt(height * 0.22)}" rx="{_fmt(width * 0.18)}" ry="{_fmt(height * 0.055)}" fill="#9c6264" opacity="0.34"/>'
            f'<ellipse cx="{_fmt(width * 0.78)}" cy="{_fmt(height * 0.26)}" rx="{_fmt(width * 0.20)}" ry="{_fmt(height * 0.06)}" fill="#b67668" opacity="0.30"/>'
            f'<path d="M0,{_fmt(ground_y)} L{_fmt(width * 0.16)},{_fmt(ground_y - height * 0.16)} '
            f'L{_fmt(width * 0.34)},{_fmt(ground_y - height * 0.08)} '
            f'L{_fmt(width * 0.56)},{_fmt(ground_y - height * 0.20)} '
            f'L{_fmt(width * 0.80)},{_fmt(ground_y - height * 0.10)} '
            f'L{width},{_fmt(ground_y - height * 0.15)} L{width},{_fmt(ground_y)} Z" '
            f'fill="#5c3e4c" opacity="0.50"/>'
            f'<rect x="0" y="{_fmt(ground_y - 12)}" width="{width}" height="{_fmt(height - ground_y + 12)}" fill="#c4a686"/>'
            f'<path d="M0,{_fmt(ground_y - 12)} Q{_fmt(width * 0.5)},{_fmt(ground_y - 24)} {width},{_fmt(ground_y - 10)}" '
            f'fill="none" stroke="{INK_SOFT}" stroke-width="2.2" opacity="0.52"/>'
        )
    elif m == "cosmic_storm":
        parts.append(
            f'<defs><linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#28203c"/>'
            f'<stop offset="46%" stop-color="#48345a"/>'
            f'<stop offset="82%" stop-color="#7c5262"/>'
            f'<stop offset="100%" stop-color="#a87664"/>'
            f'</linearGradient></defs>'
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_sky)"/>'
        )
        for i in range(30):
            sx = ((i * 197 + 43) % 1000) / 1000.0 * width
            sy = ((i * 131 + 29) % 1000) / 1000.0 * (ground_y * 0.82)
            sr = 1.4 + (i % 3) * 0.8
            tw = 0.45 + 0.45 * math.sin(p * math.tau + i * 1.3)
            parts.append(f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" fill="{BUTTER_CREAM}" opacity="{tw:.2f}"/>')
        drift = math.sin(p * math.tau) * 18.0
        parts.append(
            f'<g opacity="0.54">'
            f'<path d="M{_fmt(width * 0.02 + drift)},{_fmt(height * 0.24)} '
            f'Q{_fmt(width * 0.16 + drift)},{_fmt(height * 0.14)} {_fmt(width * 0.34 + drift)},{_fmt(height * 0.22)} '
            f'Q{_fmt(width * 0.44 + drift)},{_fmt(height * 0.28)} {_fmt(width * 0.22 + drift)},{_fmt(height * 0.31)} Z" fill="#3b2848"/>'
            f'<path d="M{_fmt(width * 0.56 - drift)},{_fmt(height * 0.20)} '
            f'Q{_fmt(width * 0.76 - drift)},{_fmt(height * 0.10)} {_fmt(width * 0.96 - drift)},{_fmt(height * 0.22)} '
            f'Q{_fmt(width * 0.84 - drift)},{_fmt(height * 0.32)} {_fmt(width * 0.62 - drift)},{_fmt(height * 0.28)} Z" fill="#4c3456"/>'
            f'</g>'
            f'<rect x="0" y="{_fmt(ground_y - 12)}" width="{width}" height="{_fmt(height - ground_y + 12)}" fill="#523b44"/>'
            f'<path d="M0,{_fmt(ground_y - 10)} Q{_fmt(width * 0.5)},{_fmt(ground_y - 22)} {width},{_fmt(ground_y - 8)}" '
            f'fill="none" stroke="{ZARI_GOLD}" stroke-width="2.0" opacity="0.35"/>'
        )
    else:
        parts.append(
            f'<defs><linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#c48e66"/>'
            f'<stop offset="35%" stop-color="#dfb88c"/>'
            f'<stop offset="72%" stop-color="{base_bg}"/>'
            f'<stop offset="100%" stop-color="{PARCHMENT_MID}"/>'
            f'</linearGradient></defs>'
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_sky)"/>'
            f'<ellipse cx="{_fmt(width * 0.50)}" cy="{_fmt(ground_y - height * 0.14)}" '
            f'rx="{_fmt(width * 0.40)}" ry="{_fmt(height * 0.25)}" fill="{ZARI_LIGHT}" opacity="0.28"/>'
            f'<g fill="#b89674" stroke="{INK_SOFT}" stroke-width="1.8" opacity="0.48">'
            f'<rect x="{_fmt(width * 0.08)}" y="{_fmt(height * 0.14)}" width="{_fmt(width * 0.042)}" height="{_fmt(ground_y - height * 0.14)}"/>'
            f'<rect x="{_fmt(width * 0.068)}" y="{_fmt(height * 0.12)}" width="{_fmt(width * 0.066)}" height="{_fmt(height * 0.032)}" rx="4"/>'
            f'<rect x="{_fmt(width * 0.878)}" y="{_fmt(height * 0.14)}" width="{_fmt(width * 0.042)}" height="{_fmt(ground_y - height * 0.14)}"/>'
            f'<rect x="{_fmt(width * 0.866)}" y="{_fmt(height * 0.12)}" width="{_fmt(width * 0.066)}" height="{_fmt(height * 0.032)}" rx="4"/>'
            f'</g>'
            f'<rect x="0" y="{_fmt(ground_y - 12)}" width="{width}" height="{_fmt(height - ground_y + 12)}" fill="#d8c3a2"/>'
            f'<path d="M0,{_fmt(ground_y - 12)} Q{_fmt(width * 0.5)},{_fmt(ground_y - 20)} {width},{_fmt(ground_y - 12)}" '
            f'fill="none" stroke="{ALTAR_SHAD}" stroke-width="2.2" opacity="0.70"/>'
        )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. FULL SCENE FRAME: DEAD SATI REPOSE (`dead_sati_scene_frame`)
# ---------------------------------------------------------------------------
def dead_sati_scene_frame(
    pose: str = "yagna_altar",
    view: str = "side",
    mood: str = "yagna_embers",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a full 16:9 / 9:16 warm-crayon cinematic frame of Devi Sati in sacred repose."""
    u = _next_uid(uid, "sati_scene")
    w = _safe_int(width, 1280)
    h = _safe_int(height, 720)
    p = _safe_float(phase, 0.5)
    ps = _norm_choice(pose, SUPPORTED_POSES, "yagna_altar")
    vw = _norm_view(view, SUPPORTED_LYING_VIEWS, "side")
    m = _norm_choice(mood, SUPPORTED_MOODS, "yagna_embers")

    ground_y = h * (0.72 if vw != "high_angle_40" else 0.58)
    sc = min(w / 700.0, h / 450.0) * (1.06 if w >= h else 0.88)
    cx = w * 0.50
    cy = ground_y

    defs = _crayon_defs(u, p, w, h)
    backdrop = _render_mood_backdrop(m, w, h, bg, p, u, ground_y)

    halo = (
        f'<ellipse cx="{_fmt(cx - 110 * sc)}" cy="{_fmt(cy - 44 * sc)}" '
        f'rx="{_fmt(176 * sc)}" ry="{_fmt(112 * sc)}" fill="url(#{u}_divine_halo)"/>'
    )

    body_svg = render_lying_body_svg(
        character="sati",
        pose=ps,
        view=vw,
        facing=1,
        phase=p,
        sari_color=SARI_CRIMSON,
        zari_color=ZARI_GOLD,
        scale=sc,
        uid=f"{u}_body",
    )

    atmos = _render_petals_and_embers(
        cx=cx,
        cy=cy - 18 * sc,
        span_x=w * 0.72,
        span_y=h * 0.44,
        phase=p,
        uid=f"{u}_atmos",
        include_embers=(m != "twilight_grief" or ps == "yagna_altar"),
        count_petals=20,
        count_embers=18,
    )

    finish = _paper_finish_overlay(u, w, h)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">'
        f'{defs}'
        f'{backdrop}'
        f'{halo}'
        f'<g filter="url(#{u}_wobble)" transform="translate({_fmt(cx)},{_fmt(cy)})">{body_svg}</g>'
        f'{atmos}'
        f'{finish}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 3. ICONIC SATI-VIYOGA — LORD SHIVA CARRYING LIFELESS SATI
# ---------------------------------------------------------------------------
def _cradled_sati_layers(
    sx: float,
    sy: float,
    scale: float,
    phase: float,
    view: str,
    uid: str,
) -> Tuple[str, str]:
    p = _safe_float(phase, 0.5)
    sc = scale * 1.18
    sw1 = math.sin(p * math.tau - 0.5) * 10.0 * sc
    sw2 = math.sin(p * math.tau - 1.2) * 16.0 * sc
    sw3 = math.sin(p * math.tau - 1.7) * 19.0 * sc
    arm_sw = math.sin(p * math.tau - 0.8) * 7.0 * sc

    if view == "side":
        hx, hy = sx - 74 * sc, sy - 8 * sc
        tx, ty = sx + 6 * sc, sy + 20 * sc
        kx, ky = sx + 82 * sc, sy + 2 * sc
        fx, fy = sx + 124 * sc, sy + 44 * sc
    elif view == "front":
        hx, hy = sx - 96 * sc, sy - 10 * sc
        tx, ty = sx - 4 * sc, sy + 20 * sc
        kx, ky = sx + 80 * sc, sy + 2 * sc
        fx, fy = sx + 124 * sc, sy + 40 * sc
    else:
        hx, hy = sx - 90 * sc, sy - 10 * sc
        tx, ty = sx + 2 * sc, sy + 20 * sc
        kx, ky = sx + 82 * sc, sy + 2 * sc
        fx, fy = sx + 124 * sc, sy + 42 * sc

    back_hang = (
        f'<g id="{uid}_sati_hang" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M{_fmt(hx - 18 * sc)},{_fmt(hy - 4 * sc)} '
        f'C{_fmt(hx - 40 * sc)},{_fmt(hy + 28 * sc)} {_fmt(hx - 42 * sc + sw1)},{_fmt(hy + 82 * sc)} '
        f'{_fmt(hx - 32 * sc + sw2)},{_fmt(hy + 136 * sc)} '
        f'C{_fmt(hx - 20 * sc + sw3)},{_fmt(hy + 158 * sc)} {_fmt(hx - 14 * sc + sw2)},{_fmt(hy + 114 * sc)} '
        f'{_fmt(hx - 10 * sc + sw1)},{_fmt(hy + 74 * sc)} '
        f'C{_fmt(hx - 6 * sc)},{_fmt(hy + 38 * sc)} {_fmt(hx + 2 * sc)},{_fmt(hy + 14 * sc)} '
        f'{_fmt(hx - 18 * sc)},{_fmt(hy - 4 * sc)} Z" '
        f'fill="{HAIR_DARK}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(hx - 10 * sc)},{_fmt(hy + 6 * sc)} '
        f'C{_fmt(hx - 24 * sc + sw1 * 0.7)},{_fmt(hy + 52 * sc)} {_fmt(hx - 18 * sc + sw2 * 0.9)},{_fmt(hy + 108 * sc)} '
        f'{_fmt(hx - 8 * sc + sw3)},{_fmt(hy + 162 * sc)} '
        f'C{_fmt(hx + 6 * sc + sw2)},{_fmt(hy + 124 * sc)} {_fmt(hx + 10 * sc + sw1)},{_fmt(hy + 68 * sc)} '
        f'{_fmt(hx + 14 * sc)},{_fmt(hy + 12 * sc)} Z" '
        f'fill="{HAIR_DARK}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.0 * sc)}"/>'
        f'<path d="M{_fmt(hx + 2 * sc)},{_fmt(hy + 14 * sc)} '
        f'C{_fmt(hx - 4 * sc + sw1)},{_fmt(hy + 58 * sc)} {_fmt(hx + 6 * sc + sw2)},{_fmt(hy + 98 * sc)} '
        f'{_fmt(hx + 4 * sc + sw3)},{_fmt(hy + 138 * sc)}" '
        f'fill="none" stroke="{HAIR_DARK}" stroke-width="{_fmt(5.5 * sc)}"/>'
        f'<path d="M{_fmt(hx - 20 * sc)},{_fmt(hy + 22 * sc)} '
        f'Q{_fmt(hx - 24 * sc + sw1)},{_fmt(hy + 74 * sc)} {_fmt(hx - 16 * sc + sw2)},{_fmt(hy + 122 * sc)}" '
        f'fill="none" stroke="{HAIR_MID}" stroke-width="{_fmt(2.0 * sc)}" opacity="0.75"/>'
        f'<path d="M{_fmt(hx - 6 * sc)},{_fmt(hy + 28 * sc)} '
        f'Q{_fmt(hx - 8 * sc + sw1)},{_fmt(hy + 82 * sc)} {_fmt(hx - 4 * sc + sw2)},{_fmt(hy + 136 * sc)}" '
        f'fill="none" stroke="{HAIR_SHEEN}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.60"/>'
        f'<path d="M{_fmt(tx - 16 * sc)},{_fmt(ty + 10 * sc)} '
        f'C{_fmt(tx - 22 * sc + sw1 * 0.7)},{_fmt(ty + 62 * sc)} {_fmt(tx - 16 * sc + sw2)},{_fmt(ty + 114 * sc)} '
        f'{_fmt(tx - 6 * sc + sw3)},{_fmt(ty + 160 * sc)} '
        f'C{_fmt(tx + 12 * sc + sw3)},{_fmt(ty + 168 * sc)} {_fmt(tx + 38 * sc + sw2)},{_fmt(ty + 156 * sc)} '
        f'{_fmt(tx + 56 * sc + sw2 * 0.9)},{_fmt(ty + 144 * sc)} '
        f'C{_fmt(tx + 46 * sc + sw1 * 0.8)},{_fmt(ty + 96 * sc)} {_fmt(tx + 48 * sc)},{_fmt(ty + 48 * sc)} '
        f'{_fmt(tx + 50 * sc)},{_fmt(ty + 4 * sc)} Z" '
        f'fill="{SARI_CRIMSON_DARK}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
        f'<path d="M{_fmt(tx - 2 * sc)},{_fmt(ty + 12 * sc)} '
        f'C{_fmt(tx - 4 * sc + sw1 * 0.7)},{_fmt(ty + 62 * sc)} {_fmt(tx + 4 * sc + sw2 * 0.9)},{_fmt(ty + 110 * sc)} '
        f'{_fmt(tx + 12 * sc + sw3)},{_fmt(ty + 156 * sc)} '
        f'C{_fmt(tx + 28 * sc + sw2)},{_fmt(ty + 158 * sc)} {_fmt(tx + 42 * sc + sw2)},{_fmt(ty + 148 * sc)} '
        f'{_fmt(tx + 50 * sc + sw2 * 0.9)},{_fmt(ty + 138 * sc)} '
        f'C{_fmt(tx + 40 * sc + sw1 * 0.7)},{_fmt(ty + 92 * sc)} {_fmt(tx + 40 * sc)},{_fmt(ty + 44 * sc)} '
        f'{_fmt(tx + 40 * sc)},{_fmt(ty + 6 * sc)} Z" '
        f'fill="{SARI_CRIMSON}" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.8 * sc)}"/>'
        f'<path d="M{_fmt(tx + 16 * sc)},{_fmt(ty + 16 * sc)} '
        f'Q{_fmt(tx + 18 * sc + sw1 * 0.8)},{_fmt(ty + 80 * sc)} {_fmt(tx + 26 * sc + sw2)},{_fmt(ty + 146 * sc)}" '
        f'fill="none" stroke="{SARI_CRIMSON_DARK}" stroke-width="{_fmt(1.8 * sc)}"/>'
        f'<path d="M{_fmt(tx - 4 * sc + sw3)},{_fmt(ty + 156 * sc)} '
        f'C{_fmt(tx + 14 * sc + sw3)},{_fmt(ty + 164 * sc)} {_fmt(tx + 38 * sc + sw2)},{_fmt(ty + 152 * sc)} '
        f'{_fmt(tx + 54 * sc + sw2 * 0.9)},{_fmt(ty + 140 * sc)}" '
        f'fill="none" stroke="{ZARI_GOLD}" stroke-width="{_fmt(6.2 * sc)}"/>'
        f'<path d="M{_fmt(tx - 4 * sc + sw3)},{_fmt(ty + 156 * sc)} '
        f'C{_fmt(tx + 14 * sc + sw3)},{_fmt(ty + 164 * sc)} {_fmt(tx + 38 * sc + sw2)},{_fmt(ty + 152 * sc)} '
        f'{_fmt(tx + 54 * sc + sw2 * 0.9)},{_fmt(ty + 140 * sc)}" '
        f'fill="none" stroke="{ZARI_LIGHT}" stroke-width="{_fmt(1.8 * sc)}" stroke-dasharray="{_fmt(6 * sc)} {_fmt(4 * sc)}"/>'
        f'<path d="M{_fmt(tx + 49 * sc)},{_fmt(ty + 10 * sc)} '
        f'C{_fmt(tx + 46 * sc + sw1 * 0.7)},{_fmt(ty + 58 * sc)} {_fmt(tx + 50 * sc + sw2 * 0.85)},{_fmt(ty + 102 * sc)} '
        f'{_fmt(tx + 54 * sc + sw2 * 0.9)},{_fmt(ty + 140 * sc)}" '
        f'fill="none" stroke="{ZARI_GOLD}" stroke-width="{_fmt(4.2 * sc)}"/>'
        f'</g>'
    )

    body_fg = (
        f'<g id="{uid}_sati_body" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M{_fmt(kx - 4 * sc)},{_fmt(ky + 2 * sc)} '
        f'C{_fmt(kx + 26 * sc)},{_fmt(ky + 8 * sc)} {_fmt(fx - 2 * sc)},{_fmt(fy - 10 * sc)} '
        f'{_fmt(fx + 12 * sc)},{_fmt(fy + 8 * sc)} '
        f'C{_fmt(fx + 16 * sc)},{_fmt(fy + 16 * sc)} {_fmt(fx + 2 * sc)},{_fmt(fy + 22 * sc)} '
        f'{_fmt(fx - 12 * sc)},{_fmt(fy + 14 * sc)} '
        f'C{_fmt(fx - 20 * sc)},{_fmt(fy - 2 * sc)} {_fmt(kx + 6 * sc)},{_fmt(ky + 24 * sc)} '
        f'{_fmt(kx - 14 * sc)},{_fmt(ky + 20 * sc)} Z" '
        f'fill="{SKIN_SATI}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(fx - 10 * sc)},{_fmt(fy - 2 * sc)} L{_fmt(fx + 4 * sc)},{_fmt(fy - 7 * sc)}" '
        f'stroke="{ZARI_GOLD}" stroke-width="{_fmt(4.8 * sc)}"/>'
        f'<path d="M{_fmt(fx - 10 * sc)},{_fmt(fy - 2 * sc)} L{_fmt(fx + 4 * sc)},{_fmt(fy - 7 * sc)}" '
        f'stroke="{INK_SEPIA}" stroke-width="{_fmt(1.3 * sc)}"/>'
        f'<path d="M{_fmt(hx + 22 * sc)},{_fmt(hy - 8 * sc)} '
        f'C{_fmt(hx + 48 * sc)},{_fmt(hy - 20 * sc)} {_fmt(tx - 16 * sc)},{_fmt(ty - 14 * sc)} '
        f'{_fmt(tx + 24 * sc)},{_fmt(ty - 10 * sc)} '
        f'C{_fmt(kx - 16 * sc)},{_fmt(ky - 18 * sc)} {_fmt(kx + 18 * sc)},{_fmt(ky - 8 * sc)} '
        f'{_fmt(kx + 24 * sc)},{_fmt(ky + 12 * sc)} '
        f'C{_fmt(kx + 8 * sc)},{_fmt(ky + 30 * sc)} {_fmt(tx + 36 * sc)},{_fmt(ty + 30 * sc)} '
        f'{_fmt(tx - 6 * sc)},{_fmt(ty + 28 * sc)} '
        f'C{_fmt(hx + 46 * sc)},{_fmt(ty + 22 * sc)} {_fmt(hx + 18 * sc)},{_fmt(hy + 22 * sc)} '
        f'{_fmt(hx + 22 * sc)},{_fmt(hy - 8 * sc)} Z" '
        f'fill="{SARI_CRIMSON}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
        f'<path d="M{_fmt(hx + 24 * sc)},{_fmt(hy + 16 * sc)} '
        f'C{_fmt(tx - 10 * sc)},{_fmt(ty + 24 * sc)} {_fmt(tx + 36 * sc)},{_fmt(ty + 24 * sc)} '
        f'{_fmt(kx + 18 * sc)},{_fmt(ky + 18 * sc)} '
        f'C{_fmt(tx + 34 * sc)},{_fmt(ty + 14 * sc)} {_fmt(tx - 8 * sc)},{_fmt(ty + 14 * sc)} '
        f'{_fmt(hx + 28 * sc)},{_fmt(hy + 8 * sc)} Z" '
        f'fill="{SARI_CRIMSON_DARK}" opacity="0.65"/>'
        f'<path d="M{_fmt(hx + 34 * sc)},{_fmt(hy - 12 * sc)} '
        f'C{_fmt(tx - 10 * sc)},{_fmt(ty + 2 * sc)} {_fmt(tx + 28 * sc)},{_fmt(ty + 10 * sc)} '
        f'{_fmt(kx + 12 * sc)},{_fmt(ky + 4 * sc)}" '
        f'fill="none" stroke="{ZARI_GOLD}" stroke-width="{_fmt(4.6 * sc)}"/>'
        f'<path d="M{_fmt(kx + 6 * sc)},{_fmt(ky - 8 * sc)} '
        f'C{_fmt(kx + 18 * sc)},{_fmt(ky + 2 * sc)} {_fmt(kx + 16 * sc)},{_fmt(ky + 16 * sc)} '
        f'{_fmt(kx + 4 * sc)},{_fmt(ky + 24 * sc)}" '
        f'fill="none" stroke="{ZARI_GOLD}" stroke-width="{_fmt(4.4 * sc)}"/>'
        f'<path d="M{_fmt(hx + 10 * sc)},{_fmt(hy + 4 * sc)} '
        f'L{_fmt(hx + 28 * sc)},{_fmt(hy - 2 * sc)} L{_fmt(hx + 26 * sc)},{_fmt(hy + 16 * sc)} '
        f'L{_fmt(hx + 8 * sc)},{_fmt(hy + 16 * sc)} Z" '
        f'fill="{SKIN_SATI_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.9 * sc)}"/>'
        f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" rx="{_fmt(23 * sc)}" ry="{_fmt(19 * sc)}" '
        f'transform="rotate(-26 {_fmt(hx)} {_fmt(hy)})" '
        f'fill="{SKIN_SATI}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(hx - 22 * sc)},{_fmt(hy + 8 * sc)} '
        f'C{_fmt(hx - 26 * sc)},{_fmt(hy - 12 * sc)} {_fmt(hx - 8 * sc)},{_fmt(hy - 24 * sc)} '
        f'{_fmt(hx + 10 * sc)},{_fmt(hy - 16 * sc)} '
        f'C{_fmt(hx - 4 * sc)},{_fmt(hy - 12 * sc)} {_fmt(hx - 14 * sc)},{_fmt(hy - 2 * sc)} '
        f'{_fmt(hx - 16 * sc)},{_fmt(hy + 12 * sc)} Z" '
        f'fill="{HAIR_DARK}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.0 * sc)}"/>'
        f'<path d="M{_fmt(hx - 4 * sc)},{_fmt(hy - 5 * sc)} Q{_fmt(hx + 2 * sc)},{_fmt(hy - 1 * sc)} {_fmt(hx + 8 * sc)},{_fmt(hy - 6 * sc)}" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.9 * sc)}"/>'
        f'<circle cx="{_fmt(hx - 4 * sc)}" cy="{_fmt(hy - 12 * sc)}" r="{_fmt(2.2 * sc)}" fill="{BINDI_RED}"/>'
        f'<path d="M{_fmt(hx + 6 * sc)},{_fmt(hy + 5 * sc)} Q{_fmt(hx + 10 * sc)},{_fmt(hy + 6 * sc)} {_fmt(hx + 12 * sc)},{_fmt(hy + 4 * sc)}" '
        f'fill="none" stroke="{LIP_ROSE}" stroke-width="{_fmt(1.8 * sc)}"/>'
        f'<circle cx="{_fmt(hx - 10 * sc)}" cy="{_fmt(hy + 12 * sc)}" r="{_fmt(2.6 * sc)}" fill="{ZARI_GOLD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.2 * sc)}"/>'
        f'<path d="M{_fmt(hx - 13 * sc)},{_fmt(hy + 15 * sc)} L{_fmt(hx - 7 * sc)},{_fmt(hy + 15 * sc)} '
        f'L{_fmt(hx - 5 * sc)},{_fmt(hy + 22 * sc)} Q{_fmt(hx - 10 * sc)},{_fmt(hy + 25 * sc)} {_fmt(hx - 15 * sc)},{_fmt(hy + 22 * sc)} Z" '
        f'fill="{ZARI_GOLD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.2 * sc)}"/>'
        f'<path d="M{_fmt(hx + 34 * sc)},{_fmt(hy + 10 * sc)} '
        f'C{_fmt(hx + 28 * sc + arm_sw * 0.4)},{_fmt(hy + 42 * sc)} {_fmt(hx + 14 * sc + arm_sw * 0.8)},{_fmt(hy + 70 * sc)} '
        f'{_fmt(hx + 16 * sc + arm_sw)},{_fmt(hy + 94 * sc)} '
        f'C{_fmt(hx + 18 * sc + arm_sw)},{_fmt(hy + 106 * sc)} {_fmt(hx + 27 * sc + arm_sw)},{_fmt(hy + 106 * sc)} '
        f'{_fmt(hx + 29 * sc + arm_sw)},{_fmt(hy + 92 * sc)} '
        f'C{_fmt(hx + 30 * sc + arm_sw * 0.7)},{_fmt(hy + 68 * sc)} {_fmt(hx + 44 * sc)},{_fmt(hy + 40 * sc)} '
        f'{_fmt(hx + 48 * sc)},{_fmt(hy + 14 * sc)} Z" '
        f'fill="{SKIN_SATI}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.1 * sc)}"/>'
        f'<path d="M{_fmt(hx + 15 * sc + arm_sw)},{_fmt(hy + 86 * sc)} L{_fmt(hx + 29 * sc + arm_sw)},{_fmt(hy + 85 * sc)}" '
        f'stroke="{ZARI_GOLD}" stroke-width="{_fmt(4.2 * sc)}"/>'
        f'<path d="M{_fmt(hx + 18 * sc + arm_sw)},{_fmt(hy + 103 * sc)} Q{_fmt(hx + 21 * sc + arm_sw)},{_fmt(hy + 111 * sc)} {_fmt(hx + 25 * sc + arm_sw)},{_fmt(hy + 107 * sc)}" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.5 * sc)}"/>'
        f'</g>'
    )
    return back_hang, body_fg


def _render_shiva_carrying_sati_figure(
    cx: float,
    ground_y: float,
    scale: float,
    view: str,
    phase: float,
    walking: bool,
    uid: str,
) -> str:
    p = _safe_float(phase, 0.5)
    sc = scale
    stride = math.sin(p * math.tau) if walking else 0.38
    bob = abs(math.cos(p * math.tau)) * 7.5 * sc if walking else 0.0
    cloth_sw = math.sin(p * math.tau - 0.6) * 14.0 * sc
    jata_sw = math.sin(p * math.tau - 0.9) * 11.0 * sc

    hip_y = ground_y - 196 * sc - bob
    chest_y = hip_y - 112 * sc
    head_y = chest_y - 80 * sc
    cradle_y = chest_y + 42 * sc

    is_side = (view == "side")
    is_front = (view == "front")
    lean_x = (16.0 if is_side else (10.0 if view == "3/4" else 0.0)) * sc

    parts: List[str] = [f'<g id="{uid}_shiva_sati" stroke-linecap="round" stroke-linejoin="round">']

    parts.append(
        f'<ellipse cx="{_fmt(cx + lean_x * 0.6)}" cy="{_fmt(ground_y + 4 * sc)}" '
        f'rx="{_fmt(124 * sc)}" ry="{_fmt(19 * sc)}" fill="{SHADOW_SEPIA}" opacity="0.36"/>'
    )

    parts.append(
        f'<g id="{uid}_jata_back">'
        f'<path d="M{_fmt(cx + lean_x - 22 * sc)},{_fmt(head_y + 6 * sc)} '
        f'C{_fmt(cx - 64 * sc)},{_fmt(head_y + 42 * sc)} {_fmt(cx - 82 * sc + jata_sw)},{_fmt(chest_y + 34 * sc)} '
        f'{_fmt(cx - 66 * sc + jata_sw * 1.3)},{_fmt(chest_y + 78 * sc)} '
        f'C{_fmt(cx - 42 * sc + jata_sw * 0.7)},{_fmt(chest_y + 48 * sc)} {_fmt(cx - 24 * sc)},{_fmt(head_y + 42 * sc)} '
        f'{_fmt(cx + lean_x - 4 * sc)},{_fmt(head_y + 20 * sc)} Z" '
        f'fill="{SHIVA_JATA}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
        f'<path d="M{_fmt(cx + lean_x - 16 * sc)},{_fmt(head_y + 18 * sc)} '
        f'Q{_fmt(cx - 50 * sc + jata_sw)},{_fmt(chest_y + 18 * sc)} {_fmt(cx - 50 * sc + jata_sw * 1.2)},{_fmt(chest_y + 62 * sc)}" '
        f'fill="none" stroke="{SHIVA_JATA_HI}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'</g>'
    )

    if is_front:
        l_fx = cx - 36 * sc
        r_fx = cx + 36 * sc
        l_lift = max(0.0, stride) * 14.0 * sc
        r_lift = max(0.0, -stride) * 14.0 * sc
        parts.append(
            f'<g id="{uid}_legs_front">'
            f'<path d="M{_fmt(cx - 40 * sc)},{_fmt(hip_y + 22 * sc)} '
            f'L{_fmt(l_fx - 15 * sc)},{_fmt(ground_y - l_lift - 10 * sc)} '
            f'L{_fmt(l_fx + 15 * sc)},{_fmt(ground_y - l_lift - 10 * sc)} '
            f'L{_fmt(cx - 6 * sc)},{_fmt(hip_y + 26 * sc)} Z" '
            f'fill="{SHIVA_SKIN_SHAD if l_lift > 1 else SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<ellipse cx="{_fmt(l_fx - 4 * sc)}" cy="{_fmt(ground_y - l_lift - 4 * sc)}" rx="{_fmt(21 * sc)}" ry="{_fmt(9 * sc)}" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'<path d="M{_fmt(cx + 6 * sc)},{_fmt(hip_y + 26 * sc)} '
            f'L{_fmt(r_fx - 15 * sc)},{_fmt(ground_y - r_lift - 10 * sc)} '
            f'L{_fmt(r_fx + 15 * sc)},{_fmt(ground_y - r_lift - 10 * sc)} '
            f'L{_fmt(cx + 40 * sc)},{_fmt(hip_y + 22 * sc)} Z" '
            f'fill="{SHIVA_SKIN_SHAD if r_lift > 1 else SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<ellipse cx="{_fmt(r_fx + 4 * sc)}" cy="{_fmt(ground_y - r_lift - 4 * sc)}" rx="{_fmt(21 * sc)}" ry="{_fmt(9 * sc)}" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'</g>'
        )
    else:
        stride_dx = stride * (58.0 if is_side else 42.0) * sc
        b_fx = cx - stride_dx
        f_fx = cx + stride_dx
        b_lift = max(0.0, -stride) * 14.0 * sc
        f_lift = max(0.0, stride) * 14.0 * sc
        parts.append(
            f'<g id="{uid}_legs_stride">'
            f'<path d="M{_fmt(cx - 12 * sc)},{_fmt(hip_y + 18 * sc)} '
            f'Q{_fmt((cx + b_fx) * 0.5 - 8 * sc)},{_fmt(hip_y + 108 * sc)} {_fmt(b_fx - 13 * sc)},{_fmt(ground_y - b_lift - 8 * sc)} '
            f'L{_fmt(b_fx + 15 * sc)},{_fmt(ground_y - b_lift - 8 * sc)} '
            f'Q{_fmt((cx + b_fx) * 0.5 + 16 * sc)},{_fmt(hip_y + 104 * sc)} {_fmt(cx + 18 * sc)},{_fmt(hip_y + 22 * sc)} Z" '
            f'fill="{SHIVA_SKIN_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<ellipse cx="{_fmt(b_fx + 11 * sc)}" cy="{_fmt(ground_y - b_lift - 4 * sc)}" rx="{_fmt(25 * sc)}" ry="{_fmt(9 * sc)}" '
            f'fill="{SHIVA_SKIN_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
            f'<path d="M{_fmt(cx - 8 * sc)},{_fmt(hip_y + 20 * sc)} '
            f'Q{_fmt((cx + f_fx) * 0.5 + 16 * sc)},{_fmt(hip_y + 104 * sc)} {_fmt(f_fx - 13 * sc)},{_fmt(ground_y - f_lift - 8 * sc)} '
            f'L{_fmt(f_fx + 16 * sc)},{_fmt(ground_y - f_lift - 8 * sc)} '
            f'Q{_fmt((cx + f_fx) * 0.5 + 34 * sc)},{_fmt(hip_y + 98 * sc)} {_fmt(cx + 24 * sc)},{_fmt(hip_y + 18 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<ellipse cx="{_fmt(f_fx + 13 * sc)}" cy="{_fmt(ground_y - f_lift - 4 * sc)}" rx="{_fmt(26 * sc)}" ry="{_fmt(9 * sc)}" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'</g>'
        )

    dhoti_w = (56.0 if is_front else (50.0 if view == "3/4" else 44.0)) * sc
    parts.append(
        f'<g id="{uid}_vyaghracharma">'
        f'<path d="M{_fmt(cx - dhoti_w * 0.7)},{_fmt(hip_y + 8 * sc)} '
        f'C{_fmt(cx - dhoti_w * 1.45)},{_fmt(hip_y + 44 * sc)} {_fmt(cx - dhoti_w * 1.65 + cloth_sw)},{_fmt(hip_y + 94 * sc)} '
        f'{_fmt(cx - dhoti_w * 1.2 + cloth_sw)},{_fmt(hip_y + 122 * sc)} '
        f'C{_fmt(cx - dhoti_w * 0.6 + cloth_sw * 0.6)},{_fmt(hip_y + 90 * sc)} {_fmt(cx - dhoti_w * 0.3)},{_fmt(hip_y + 48 * sc)} '
        f'{_fmt(cx - dhoti_w * 0.2)},{_fmt(hip_y + 16 * sc)} Z" '
        f'fill="{TIGER_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(cx - dhoti_w)},{_fmt(hip_y - 10 * sc)} '
        f'L{_fmt(cx + dhoti_w)},{_fmt(hip_y - 10 * sc)} '
        f'C{_fmt(cx + dhoti_w * 1.12)},{_fmt(hip_y + 28 * sc)} {_fmt(cx + dhoti_w * 0.96)},{_fmt(hip_y + 68 * sc)} '
        f'{_fmt(cx + dhoti_w * 0.76)},{_fmt(hip_y + 80 * sc)} '
        f'Q{_fmt(cx)},{_fmt(hip_y + 94 * sc)} {_fmt(cx - dhoti_w * 0.78)},{_fmt(hip_y + 78 * sc)} '
        f'C{_fmt(cx - dhoti_w * 1.05)},{_fmt(hip_y + 54 * sc)} {_fmt(cx - dhoti_w * 1.08)},{_fmt(hip_y + 20 * sc)} '
        f'{_fmt(cx - dhoti_w)},{_fmt(hip_y - 10 * sc)} Z" '
        f'fill="{TIGER_OCHRE}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.6 * sc)}"/>'
        f'<path d="M{_fmt(cx - dhoti_w * 0.72)},{_fmt(hip_y + 12 * sc)} Q{_fmt(cx - dhoti_w * 0.28)},{_fmt(hip_y + 18 * sc)} {_fmt(cx - dhoti_w * 0.14)},{_fmt(hip_y + 10 * sc)}" '
        f'fill="none" stroke="{TIGER_STRIPE}" stroke-width="{_fmt(3.4 * sc)}"/>'
        f'<path d="M{_fmt(cx + dhoti_w * 0.12)},{_fmt(hip_y + 24 * sc)} Q{_fmt(cx + dhoti_w * 0.48)},{_fmt(hip_y + 32 * sc)} {_fmt(cx + dhoti_w * 0.74)},{_fmt(hip_y + 20 * sc)}" '
        f'fill="none" stroke="{TIGER_STRIPE}" stroke-width="{_fmt(3.4 * sc)}"/>'
        f'<path d="M{_fmt(cx - dhoti_w * 0.56)},{_fmt(hip_y + 48 * sc)} Q{_fmt(cx - dhoti_w * 0.12)},{_fmt(hip_y + 56 * sc)} {_fmt(cx + dhoti_w * 0.16)},{_fmt(hip_y + 46 * sc)}" '
        f'fill="none" stroke="{TIGER_STRIPE}" stroke-width="{_fmt(3.2 * sc)}"/>'
        f'<rect x="{_fmt(cx - dhoti_w * 1.02)}" y="{_fmt(hip_y - 16 * sc)}" width="{_fmt(dhoti_w * 2.04)}" height="{_fmt(13 * sc)}" rx="{_fmt(5 * sc)}" '
        f'fill="{RUDRAKSHA}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'</g>'
    )

    sh_w = (72.0 if is_front else (62.0 if view == "3/4" else 44.0)) * sc
    parts.append(
        f'<g id="{uid}_shiva_torso">'
        f'<path d="M{_fmt(cx + lean_x - sh_w)},{_fmt(chest_y - 16 * sc)} '
        f'Q{_fmt(cx + lean_x)},{_fmt(chest_y - 34 * sc)} {_fmt(cx + lean_x + sh_w)},{_fmt(chest_y - 16 * sc)} '
        f'C{_fmt(cx + lean_x + sh_w * 0.90)},{_fmt(chest_y + 38 * sc)} {_fmt(cx + dhoti_w * 0.92)},{_fmt(hip_y - 10 * sc)} '
        f'{_fmt(cx + dhoti_w * 0.88)},{_fmt(hip_y - 12 * sc)} '
        f'L{_fmt(cx - dhoti_w * 0.88)},{_fmt(hip_y - 12 * sc)} '
        f'C{_fmt(cx - dhoti_w * 0.92)},{_fmt(hip_y - 10 * sc)} {_fmt(cx + lean_x - sh_w * 0.90)},{_fmt(chest_y + 38 * sc)} '
        f'{_fmt(cx + lean_x - sh_w)},{_fmt(chest_y - 16 * sc)} Z" '
        f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.7 * sc)}"/>'
        f'<path d="M{_fmt(cx + lean_x - sh_w * 0.82)},{_fmt(chest_y - 6 * sc)} '
        f'C{_fmt(cx + lean_x - sh_w * 0.72)},{_fmt(chest_y + 42 * sc)} {_fmt(cx - dhoti_w * 0.72)},{_fmt(hip_y - 14 * sc)} '
        f'{_fmt(cx - dhoti_w * 0.42)},{_fmt(hip_y - 14 * sc)} '
        f'C{_fmt(cx - dhoti_w * 0.46)},{_fmt(chest_y + 34 * sc)} {_fmt(cx + lean_x - sh_w * 0.46)},{_fmt(chest_y - 4 * sc)} '
        f'{_fmt(cx + lean_x - sh_w * 0.82)},{_fmt(chest_y - 6 * sc)} Z" '
        f'fill="{SHIVA_SKIN_SHAD}" opacity="0.52"/>'
        f'<path d="M{_fmt(cx + lean_x - 22 * sc)},{_fmt(chest_y + 2 * sc)} L{_fmt(cx + lean_x + 22 * sc)},{_fmt(chest_y + 2 * sc)} '
        f'M{_fmt(cx + lean_x - 20 * sc)},{_fmt(chest_y + 10 * sc)} L{_fmt(cx + lean_x + 20 * sc)},{_fmt(chest_y + 10 * sc)}" '
        f'stroke="{ASH_CREAM}" stroke-width="{_fmt(3.2 * sc)}" opacity="0.78"/>'
        f'<path d="M{_fmt(cx + lean_x - 30 * sc)},{_fmt(chest_y - 26 * sc)} '
        f'Q{_fmt(cx + lean_x)},{_fmt(chest_y - 6 * sc)} {_fmt(cx + lean_x + 32 * sc)},{_fmt(chest_y - 24 * sc)}" '
        f'fill="none" stroke="{SERPENT_SAGE}" stroke-width="{_fmt(11 * sc)}"/>'
        f'<path d="M{_fmt(cx + lean_x - 30 * sc)},{_fmt(chest_y - 26 * sc)} '
        f'Q{_fmt(cx + lean_x)},{_fmt(chest_y - 6 * sc)} {_fmt(cx + lean_x + 32 * sc)},{_fmt(chest_y - 24 * sc)}" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(cx + lean_x - 36 * sc)},{_fmt(chest_y - 24 * sc)} '
        f'C{_fmt(cx + lean_x - 46 * sc)},{_fmt(chest_y - 36 * sc)} {_fmt(cx + lean_x - 38 * sc)},{_fmt(chest_y - 48 * sc)} '
        f'{_fmt(cx + lean_x - 28 * sc)},{_fmt(chest_y - 42 * sc)} '
        f'C{_fmt(cx + lean_x - 24 * sc)},{_fmt(chest_y - 34 * sc)} {_fmt(cx + lean_x - 28 * sc)},{_fmt(chest_y - 24 * sc)} '
        f'{_fmt(cx + lean_x - 36 * sc)},{_fmt(chest_y - 24 * sc)} Z" '
        f'fill="{SERPENT_SAGE}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.0 * sc)}"/>'
        f'<path d="M{_fmt(cx + lean_x - 26 * sc)},{_fmt(chest_y - 20 * sc)} '
        f'Q{_fmt(cx + lean_x)},{_fmt(chest_y + 16 * sc)} {_fmt(cx + lean_x + 26 * sc)},{_fmt(chest_y - 20 * sc)}" '
        f'fill="none" stroke="{RUDRAKSHA}" stroke-width="{_fmt(7.6 * sc)}" stroke-dasharray="{_fmt(2 * sc)} {_fmt(8.6 * sc)}"/>'
        f'</g>'
    )

    hx = cx + lean_x + (16.0 if is_side else (5.0 if view == "3/4" else 0.0)) * sc
    hy = head_y + (4.0 * sc if is_side else 0.0)
    parts.append(
        f'<g id="{uid}_shiva_head">'
        f'<rect x="{_fmt(hx - 15 * sc)}" y="{_fmt(hy + 22 * sc)}" width="{_fmt(30 * sc)}" height="{_fmt(28 * sc)}" rx="{_fmt(8 * sc)}" '
        f'fill="{SHIVA_SKIN_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
        f'<path d="M{_fmt(hx - 35 * sc)},{_fmt(hy - 12 * sc)} '
        f'C{_fmt(hx - 42 * sc)},{_fmt(hy - 48 * sc)} {_fmt(hx - 26 * sc)},{_fmt(hy - 84 * sc)} '
        f'{_fmt(hx - 2 * sc)},{_fmt(hy - 94 * sc)} '
        f'C{_fmt(hx + 22 * sc)},{_fmt(hy - 84 * sc)} {_fmt(hx + 36 * sc)},{_fmt(hy - 50 * sc)} '
        f'{_fmt(hx + 31 * sc)},{_fmt(hy - 12 * sc)} Z" '
        f'fill="{SHIVA_JATA}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.6 * sc)}"/>'
        f'<ellipse cx="{_fmt(hx - 2 * sc)}" cy="{_fmt(hy - 84 * sc)}" rx="{_fmt(21 * sc)}" ry="{_fmt(14 * sc)}" '
        f'fill="{SHIVA_JATA}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
        f'<path d="M{_fmt(hx - 25 * sc)},{_fmt(hy - 46 * sc)} Q{_fmt(hx)},{_fmt(hy - 58 * sc)} {_fmt(hx + 24 * sc)},{_fmt(hy - 44 * sc)}" '
        f'fill="none" stroke="{SHIVA_JATA_HI}" stroke-width="{_fmt(2.4 * sc)}"/>'
        f'<path d="M{_fmt(hx - 20 * sc)},{_fmt(hy - 68 * sc)} Q{_fmt(hx)},{_fmt(hy - 78 * sc)} {_fmt(hx + 18 * sc)},{_fmt(hy - 66 * sc)}" '
        f'fill="none" stroke="{SHIVA_JATA_HI}" stroke-width="{_fmt(2.2 * sc)}"/>'
        f'<path d="M{_fmt(hx - 8 * sc)},{_fmt(hy - 94 * sc)} '
        f'C{_fmt(hx - 30 * sc)},{_fmt(hy - 104 * sc)} {_fmt(hx - 48 * sc)},{_fmt(hy - 82 * sc)} '
        f'{_fmt(hx - 58 * sc + jata_sw * 0.5)},{_fmt(hy - 52 * sc)}" '
        f'fill="none" stroke="{SHIVA_GANGA_MIST}" stroke-width="{_fmt(4.8 * sc)}" opacity="0.78"/>'
        f'<path d="M{_fmt(hx - 24 * sc)},{_fmt(hy - 52 * sc)} '
        f'A{_fmt(14 * sc)},{_fmt(14 * sc)} 0 1,0 {_fmt(hx - 6 * sc)},{_fmt(hy - 66 * sc)} '
        f'A{_fmt(11 * sc)},{_fmt(11 * sc)} 0 1,1 {_fmt(hx - 24 * sc)},{_fmt(hy - 52 * sc)} Z" '
        f'fill="{WARM_IVORY}" stroke="{INK_SEPIA}" stroke-width="{_fmt(1.8 * sc)}"/>'
        f'<path d="M{_fmt(hx - 28 * sc)},{_fmt(hy - 16 * sc)} '
        f'C{_fmt(hx - 30 * sc)},{_fmt(hy + 12 * sc)} {_fmt(hx - 16 * sc)},{_fmt(hy + 32 * sc)} '
        f'{_fmt(hx + (8 if is_side else 0) * sc)},{_fmt(hy + 35 * sc)} '
        f'C{_fmt(hx + 22 * sc)},{_fmt(hy + 32 * sc)} {_fmt(hx + 30 * sc)},{_fmt(hy + 12 * sc)} '
        f'{_fmt(hx + 28 * sc)},{_fmt(hy - 16 * sc)} '
        f'Q{_fmt(hx)},{_fmt(hy - 26 * sc)} {_fmt(hx - 28 * sc)},{_fmt(hy - 16 * sc)} Z" '
        f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
    )

    if is_side:
        parts.append(
            f'<path d="M{_fmt(hx + 27 * sc)},{_fmt(hy - 2 * sc)} L{_fmt(hx + 36 * sc)},{_fmt(hy + 9 * sc)} L{_fmt(hx + 26 * sc)},{_fmt(hy + 13 * sc)}" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
            f'<path d="M{_fmt(hx + 8 * sc)},{_fmt(hy - 14 * sc)} L{_fmt(hx + 24 * sc)},{_fmt(hy - 14 * sc)} '
            f'M{_fmt(hx + 10 * sc)},{_fmt(hy - 9 * sc)} L{_fmt(hx + 25 * sc)},{_fmt(hy - 9 * sc)}" '
            f'stroke="{ASH_CREAM}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<path d="M{_fmt(hx + 8 * sc)},{_fmt(hy - 3 * sc)} L{_fmt(hx + 22 * sc)},{_fmt(hy - 6 * sc)}" '
            f'stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'<path d="M{_fmt(hx + 10 * sc)},{_fmt(hy + 3 * sc)} Q{_fmt(hx + 16 * sc)},{_fmt(hy + 7 * sc)} {_fmt(hx + 22 * sc)},{_fmt(hy + 3 * sc)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.2 * sc)}"/>'
            f'<path d="M{_fmt(hx + 16 * sc)},{_fmt(hy + 21 * sc)} Q{_fmt(hx + 22 * sc)},{_fmt(hy + 18 * sc)} {_fmt(hx + 26 * sc)},{_fmt(hy + 22 * sc)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.0 * sc)}"/>'
            f'<circle cx="{_fmt(hx + 18 * sc)}" cy="{_fmt(hy + 11 * sc)}" r="{_fmt(2.4 * sc)}" fill="{WARM_IVORY}"/>'
        )
    else:
        eye_off = (6.0 if view == "3/4" else 0.0) * sc
        parts.append(
            f'<path d="M{_fmt(hx - 14 * sc + eye_off)},{_fmt(hy - 14 * sc)} L{_fmt(hx + 14 * sc + eye_off)},{_fmt(hy - 14 * sc)} '
            f'M{_fmt(hx - 12 * sc + eye_off)},{_fmt(hy - 9 * sc)} L{_fmt(hx + 12 * sc + eye_off)},{_fmt(hy - 9 * sc)}" '
            f'stroke="{ASH_CREAM}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<ellipse cx="{_fmt(hx + eye_off)}" cy="{_fmt(hy - 11 * sc)}" rx="{_fmt(2.2 * sc)}" ry="{_fmt(4.0 * sc)}" fill="{BINDI_RED}"/>'
            f'<path d="M{_fmt(hx - 18 * sc + eye_off)},{_fmt(hy - 1 * sc)} L{_fmt(hx - 5 * sc + eye_off)},{_fmt(hy - 5 * sc)}" '
            f'stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'<path d="M{_fmt(hx + 5 * sc + eye_off)},{_fmt(hy - 5 * sc)} L{_fmt(hx + 18 * sc + eye_off)},{_fmt(hy - 1 * sc)}" '
            f'stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'<path d="M{_fmt(hx - 17 * sc + eye_off)},{_fmt(hy + 4 * sc)} Q{_fmt(hx - 11 * sc + eye_off)},{_fmt(hy + 8 * sc)} {_fmt(hx - 5 * sc + eye_off)},{_fmt(hy + 4 * sc)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
            f'<path d="M{_fmt(hx + 5 * sc + eye_off)},{_fmt(hy + 4 * sc)} Q{_fmt(hx + 11 * sc + eye_off)},{_fmt(hy + 8 * sc)} {_fmt(hx + 17 * sc + eye_off)},{_fmt(hy + 4 * sc)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
            f'<path d="M{_fmt(hx + eye_off)},{_fmt(hy + 4 * sc)} L{_fmt(hx + eye_off + 2 * sc)},{_fmt(hy + 13 * sc)}" '
            f'stroke="{INK_SOFT}" stroke-width="{_fmt(1.7 * sc)}"/>'
            f'<path d="M{_fmt(hx - 7 * sc + eye_off)},{_fmt(hy + 22 * sc)} Q{_fmt(hx + eye_off)},{_fmt(hy + 18 * sc)} {_fmt(hx + 7 * sc + eye_off)},{_fmt(hy + 22 * sc)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.1 * sc)}"/>'
            f'<circle cx="{_fmt(hx - 12 * sc + eye_off)}" cy="{_fmt(hy + 12 * sc)}" r="{_fmt(2.3 * sc)}" fill="{WARM_IVORY}"/>'
            f'<circle cx="{_fmt(hx + 12 * sc + eye_off)}" cy="{_fmt(hy + 12 * sc)}" r="{_fmt(2.3 * sc)}" fill="{WARM_IVORY}"/>'
        )
    parts.append("</g>")

    if is_side:
        arm_cx = cx + lean_x + 48 * sc
        parts.append(
            f'<g id="{uid}_shiva_upper_arms_side">'
            f'<path d="M{_fmt(cx + lean_x + 12 * sc)},{_fmt(chest_y - 12 * sc)} '
            f'C{_fmt(cx + lean_x + 54 * sc)},{_fmt(chest_y + 10 * sc)} {_fmt(arm_cx + 66 * sc)},{_fmt(cradle_y - 10 * sc)} '
            f'{_fmt(arm_cx + 76 * sc)},{_fmt(cradle_y + 18 * sc)} '
            f'L{_fmt(arm_cx + 48 * sc)},{_fmt(cradle_y + 18 * sc)} '
            f'C{_fmt(cx + lean_x + 36 * sc)},{_fmt(chest_y + 24 * sc)} {_fmt(cx + lean_x + 10 * sc)},{_fmt(chest_y + 12 * sc)} '
            f'{_fmt(cx + lean_x + 12 * sc)},{_fmt(chest_y - 12 * sc)} Z" '
            f'fill="{SHIVA_SKIN_SHAD}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'</g>'
        )
    else:
        arm_cx = cx + lean_x + (14.0 if view == "3/4" else 0.0) * sc
        parts.append(
            f'<g id="{uid}_shiva_upper_arms">'
            f'<path d="M{_fmt(cx + lean_x - sh_w + 4 * sc)},{_fmt(chest_y - 12 * sc)} '
            f'C{_fmt(cx + lean_x - sh_w - 18 * sc)},{_fmt(chest_y + 24 * sc)} {_fmt(arm_cx - 86 * sc)},{_fmt(cradle_y - 10 * sc)} '
            f'{_fmt(arm_cx - 66 * sc)},{_fmt(cradle_y + 22 * sc)} '
            f'L{_fmt(arm_cx - 40 * sc)},{_fmt(cradle_y + 14 * sc)} '
            f'C{_fmt(cx + lean_x - sh_w + 14 * sc)},{_fmt(chest_y + 22 * sc)} {_fmt(cx + lean_x - sh_w + 22 * sc)},{_fmt(chest_y + 2 * sc)} '
            f'{_fmt(cx + lean_x - sh_w + 4 * sc)},{_fmt(chest_y - 12 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<path d="M{_fmt(cx + lean_x + sh_w - 4 * sc)},{_fmt(chest_y - 12 * sc)} '
            f'C{_fmt(cx + lean_x + sh_w + 18 * sc)},{_fmt(chest_y + 22 * sc)} {_fmt(arm_cx + 94 * sc)},{_fmt(cradle_y - 12 * sc)} '
            f'{_fmt(arm_cx + 76 * sc)},{_fmt(cradle_y + 20 * sc)} '
            f'L{_fmt(arm_cx + 50 * sc)},{_fmt(cradle_y + 14 * sc)} '
            f'C{_fmt(cx + lean_x + sh_w - 8 * sc)},{_fmt(chest_y + 22 * sc)} {_fmt(cx + lean_x + sh_w - 18 * sc)},{_fmt(chest_y + 2 * sc)} '
            f'{_fmt(cx + lean_x + sh_w - 4 * sc)},{_fmt(chest_y - 12 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'</g>'
        )

    sati_hang, sati_body = _cradled_sati_layers(arm_cx, cradle_y, sc, p, view, uid)
    parts.append(sati_hang)
    parts.append(sati_body)

    if is_side:
        parts.append(
            f'<g id="{uid}_shiva_cradle_side_fg">'
            f'<path d="M{_fmt(cx + lean_x - 10 * sc)},{_fmt(chest_y - 8 * sc)} '
            f'C{_fmt(cx + lean_x - 16 * sc)},{_fmt(chest_y + 30 * sc)} {_fmt(arm_cx - 56 * sc)},{_fmt(cradle_y + 38 * sc)} '
            f'{_fmt(arm_cx - 8 * sc)},{_fmt(cradle_y + 32 * sc)} '
            f'C{_fmt(arm_cx + 2 * sc)},{_fmt(cradle_y + 24 * sc)} {_fmt(arm_cx - 8 * sc)},{_fmt(cradle_y + 12 * sc)} '
            f'{_fmt(arm_cx - 22 * sc)},{_fmt(cradle_y + 16 * sc)} '
            f'C{_fmt(arm_cx - 44 * sc)},{_fmt(cradle_y + 16 * sc)} {_fmt(cx + lean_x + 12 * sc)},{_fmt(chest_y + 22 * sc)} '
            f'{_fmt(cx + lean_x + 16 * sc)},{_fmt(chest_y - 4 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx - 24 * sc)},{_fmt(cradle_y + 18 * sc)} L{_fmt(arm_cx - 18 * sc)},{_fmt(cradle_y + 34 * sc)}" '
            f'stroke="{RUDRAKSHA}" stroke-width="{_fmt(5.8 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx + 76 * sc)},{_fmt(cradle_y + 12 * sc)} '
            f'C{_fmt(arm_cx + 72 * sc)},{_fmt(cradle_y + 32 * sc)} {_fmt(arm_cx + 50 * sc)},{_fmt(cradle_y + 36 * sc)} '
            f'{_fmt(arm_cx + 36 * sc)},{_fmt(cradle_y + 24 * sc)} '
            f'C{_fmt(arm_cx + 32 * sc)},{_fmt(cradle_y + 16 * sc)} {_fmt(arm_cx + 42 * sc)},{_fmt(cradle_y + 10 * sc)} '
            f'{_fmt(arm_cx + 52 * sc)},{_fmt(cradle_y + 16 * sc)} '
            f'C{_fmt(arm_cx + 60 * sc)},{_fmt(cradle_y + 18 * sc)} {_fmt(arm_cx + 68 * sc)},{_fmt(cradle_y + 10 * sc)} '
            f'{_fmt(arm_cx + 76 * sc)},{_fmt(cradle_y + 12 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.3 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx + 50 * sc)},{_fmt(cradle_y + 16 * sc)} L{_fmt(arm_cx + 44 * sc)},{_fmt(cradle_y + 30 * sc)}" '
            f'stroke="{RUDRAKSHA}" stroke-width="{_fmt(5.4 * sc)}"/>'
            f'</g>'
        )
    else:
        parts.append(
            f'<g id="{uid}_shiva_cradle_forearms">'
            f'<path d="M{_fmt(arm_cx - 76 * sc)},{_fmt(cradle_y + 14 * sc)} '
            f'C{_fmt(arm_cx - 58 * sc)},{_fmt(cradle_y + 38 * sc)} {_fmt(arm_cx - 28 * sc)},{_fmt(cradle_y + 42 * sc)} '
            f'{_fmt(arm_cx - 10 * sc)},{_fmt(cradle_y + 28 * sc)} '
            f'C{_fmt(arm_cx - 4 * sc)},{_fmt(cradle_y + 18 * sc)} {_fmt(arm_cx - 14 * sc)},{_fmt(cradle_y + 8 * sc)} '
            f'{_fmt(arm_cx - 26 * sc)},{_fmt(cradle_y + 16 * sc)} '
            f'C{_fmt(arm_cx - 44 * sc)},{_fmt(cradle_y + 22 * sc)} {_fmt(arm_cx - 58 * sc)},{_fmt(cradle_y + 14 * sc)} '
            f'{_fmt(arm_cx - 64 * sc)},{_fmt(cradle_y + 6 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx - 28 * sc)},{_fmt(cradle_y + 18 * sc)} L{_fmt(arm_cx - 22 * sc)},{_fmt(cradle_y + 34 * sc)}" '
            f'stroke="{RUDRAKSHA}" stroke-width="{_fmt(5.8 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx + 88 * sc)},{_fmt(cradle_y + 12 * sc)} '
            f'C{_fmt(arm_cx + 76 * sc)},{_fmt(cradle_y + 36 * sc)} {_fmt(arm_cx + 46 * sc)},{_fmt(cradle_y + 38 * sc)} '
            f'{_fmt(arm_cx + 28 * sc)},{_fmt(cradle_y + 24 * sc)} '
            f'C{_fmt(arm_cx + 22 * sc)},{_fmt(cradle_y + 16 * sc)} {_fmt(arm_cx + 32 * sc)},{_fmt(cradle_y + 8 * sc)} '
            f'{_fmt(arm_cx + 44 * sc)},{_fmt(cradle_y + 14 * sc)} '
            f'C{_fmt(arm_cx + 58 * sc)},{_fmt(cradle_y + 20 * sc)} {_fmt(arm_cx + 68 * sc)},{_fmt(cradle_y + 12 * sc)} '
            f'{_fmt(arm_cx + 74 * sc)},{_fmt(cradle_y + 4 * sc)} Z" '
            f'fill="{SHIVA_SKIN}" stroke="{INK_SEPIA}" stroke-width="{_fmt(2.5 * sc)}"/>'
            f'<path d="M{_fmt(arm_cx + 44 * sc)},{_fmt(cradle_y + 16 * sc)} L{_fmt(arm_cx + 38 * sc)},{_fmt(cradle_y + 32 * sc)}" '
            f'stroke="{RUDRAKSHA}" stroke-width="{_fmt(5.8 * sc)}"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def shiva_carrying_sati_frame(
    view: str = "3/4",
    mood: str = "yagna_embers",
    phase: float = 0.5,
    walking: bool = True,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a full cinematic warm-crayon frame of Lord Shiva carrying lifeless Sati."""
    u = _next_uid(uid, "shiva_sati")
    w = _safe_int(width, 1280)
    h = _safe_int(height, 720)
    p = _safe_float(phase, 0.5)
    vw = _norm_view(view, SUPPORTED_CARRY_VIEWS, "3/4")
    m = _norm_choice(mood, SUPPORTED_MOODS, "yagna_embers")
    is_walk = bool(walking)

    ground_y = h * 0.91
    sc = min(h / 620.0, w / 680.0) * (1.0 if w >= h else 0.92)
    cx = w * (0.46 if vw == "side" else 0.50)

    defs = _crayon_defs(u, p, w, h)
    backdrop = _render_mood_backdrop(m, w, h, bg, p, u, ground_y)

    aura = (
        f'<ellipse cx="{_fmt(cx + (28 * sc if vw == "side" else 0.0))}" cy="{_fmt(ground_y - 260 * sc)}" '
        f'rx="{_fmt(196 * sc)}" ry="{_fmt(132 * sc)}" fill="url(#{u}_divine_halo)" opacity="0.74"/>'
    )

    figure = _render_shiva_carrying_sati_figure(cx, ground_y, sc, vw, p, is_walk, f"{u}_fig")

    atmos = _render_petals_and_embers(
        cx=cx,
        cy=ground_y - 125 * sc,
        span_x=w * 0.88,
        span_y=h * 0.64,
        phase=p,
        uid=f"{u}_atmos",
        include_embers=True,
        count_petals=12,
        count_embers=24,
    )

    finish = _paper_finish_overlay(u, w, h)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">'
        f'{defs}'
        f'{backdrop}'
        f'{aura}'
        f'<g filter="url(#{u}_wobble)">{figure}</g>'
        f'{atmos}'
        f'{finish}'
        f'</svg>'
    )
