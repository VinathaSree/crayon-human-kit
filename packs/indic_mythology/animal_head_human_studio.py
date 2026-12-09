"""
animal_head_human_studio.py — All-Angles Animal-Head-on-Human-Body Component Engine
===================================================================================
Reusable, anatomically grounded warm-crayon component engine for mythological
deities and beings with animal heads fused seamlessly onto human bodies across
ALL 5 canonical camera angles:
    front, 3/4, side, high_angle_40, birdseye_60

8 Mythological Species (ANIMAL_HEAD_SPECIES):
  1. goat_daksha      — Daksha Prajapati (sculpted ram/goat head, ribbed horns, beard)
  2. elephant_ganesha — Lord Ganesha (articulated S-curved trunk, fan ears, intact+broken tusks)
  3. lion_narasimha   — Lord Narasimha (fierce lion head, layered golden mane onto shoulders)
  4. boar_varaha      — Lord Varaha (sculpted boar snout, sweeping warm-ivory tusks, bristles)
  5. horse_hayagriva  — Lord Hayagriva (noble ivory stallion, flowing mane, urdhva-pundra)
  6. monkey_vanara    — Hanuman / Vanara (natural prognathous muzzle, cheek fur ruff)
  7. eagle_garuda     — Garuda (hooked golden aquiline beak, feathered neck hackles)
  8. buffalo_mahisha  — Mahishasura (broad muscular buffalo, sweeping ribbed horns, nose ring)

Strict Warm Grainy Shin-chan Crayon Palette:
  - Warm plum-indigo ink (#2a1f45 / #3a2944) — zero pure black, zero pure white
  - Warm parchment/ivory highlights (#f6efe0 / #f4ead6) — zero neon RGB, zero cold cyan
"""

from __future__ import annotations

import math
import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

import crayon_human
import birdseye_projection_core as bpc

# =============================================================================
# CONSTANTS, REGISTRY & USAGE NOTES
# =============================================================================

INK = "#2a1f45"
INK_SOFT = "#3e2d4d"
INK_FINE = "#523d59"
IVORY_HI = "#f7f0e0"
IVORY_MID = "#efe2c8"
IVORY_SHADE = "#d8c39e"
GOLD_HI = "#f2cf6c"
GOLD_MID = "#e0ab3c"
GOLD_SHADE = "#b87f24"
GOLD_DEEP = "#875818"
RUBY = "#b83b32"
RUBY_HI = "#da6254"
VERMILION = "#c8422d"
SANDAL = "#e8c882"
PUPIL_DARK = "#30233a"

ANIMAL_HEAD_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

ANIMAL_HEAD_EMOTIONS: Tuple[str, ...] = (
    "serene",
    "fierce",
    "wrathful",
    "compassionate",
    "speaking",
)

ANIMAL_HEAD_SPECIES: Dict[str, Dict[str, Any]] = {
    "goat_daksha": {
        "display_name": "Daksha Prajapati (Goat / Ram)",
        "deity": "Daksha Prajapati",
        "coat_hi": "#f2e8d4",
        "coat_mid": "#e2d2b5",
        "coat_shade": "#c4ae8a",
        "muzzle": "#d8a08a",
        "ear_inner": "#dca290",
        "horn_hi": "#c69254",
        "horn_mid": "#9a6a3b",
        "horn_shade": "#6c4727",
        "eye_iris": "#d69432",
        "beard": "#e8dec8",
        "tilak_style": "tripundra",
        "default_attire": "royal_king",
        "default_skin": "wheat",
        "neck_ruff": "fleece_collar",
        "description": "Sculpted ram/goat head with ribbed sweeping horns, contoured muzzle, amber eyes, chin beard, and royal crown.",
    },
    "elephant_ganesha": {
        "display_name": "Lord Ganesha (Elephant)",
        "deity": "Ganesha",
        "coat_hi": "#e4b99e",
        "coat_mid": "#d49c7e",
        "coat_shade": "#b0795e",
        "muzzle": "#c88d72",
        "ear_inner": "#e5a395",
        "horn_hi": IVORY_HI,
        "horn_mid": IVORY_MID,
        "horn_shade": IVORY_SHADE,
        "eye_iris": "#5e3b2e",
        "beard": "#d49c7e",
        "tilak_style": "tripundra",
        "default_attire": "ganesha_royal",
        "default_skin": "warm_peach",
        "neck_ruff": "smooth_folds",
        "description": "Sculpted elephant head with articulated S-curved trunk, rose-lined fan ears, intact right and broken left ivory tusks, sacred tilak, and mukuta crown.",
    },
    "lion_narasimha": {
        "display_name": "Lord Narasimha (Lion)",
        "deity": "Narasimha",
        "coat_hi": "#ecc06e",
        "coat_mid": "#dba046",
        "coat_shade": "#b47828",
        "muzzle": "#f0d49c",
        "nose_pad": "#b45946",
        "ear_inner": "#d89a78",
        "mane_hi": "#e29e38",
        "mane_mid": "#bf6e22",
        "mane_shade": "#8c4518",
        "eye_iris": "#e8a42c",
        "tilak_style": "urdhva_pundra",
        "default_attire": "vishnu_divine",
        "default_skin": "golden",
        "neck_ruff": "lion_mane",
        "description": "Fierce lion head with layered golden-amber mane blending seamlessly onto human shoulders, projecting feline snout, ivory fangs, and glowing eyes.",
    },
    "boar_varaha": {
        "display_name": "Lord Varaha (Boar)",
        "deity": "Varaha",
        "coat_hi": "#a67554",
        "coat_mid": "#87593e",
        "coat_shade": "#623d29",
        "muzzle": "#b8826a",
        "ear_inner": "#b47c68",
        "bristle": "#523526",
        "eye_iris": "#d48d2e",
        "tilak_style": "urdhva_pundra",
        "default_attire": "vishnu_divine",
        "default_skin": "dusky",
        "neck_ruff": "bristle_ridge",
        "description": "Sculpted boar head with contoured upturned snout, sweeping warm-ivory tusks, bristled brow ridge, and flush crown seating.",
    },
    "horse_hayagriva": {
        "display_name": "Lord Hayagriva (Ivory Stallion)",
        "deity": "Hayagriva",
        "coat_hi": "#f5ede0",
        "coat_mid": "#e8dbc4",
        "coat_shade": "#cbb898",
        "muzzle": "#d8b49e",
        "ear_inner": "#dfa996",
        "mane_hi": "#f2dfb0",
        "mane_mid": "#d4b472",
        "mane_shade": "#a88648",
        "eye_iris": "#6a4228",
        "tilak_style": "urdhva_pundra",
        "default_attire": "vishnu_divine",
        "default_skin": "fair",
        "neck_ruff": "horse_mane",
        "description": "Noble ivory stallion head with sculpted equine bridge, flared nostrils, flowing mane blending into human collar, urdhva-pundra tilak, and golden crown.",
    },
    "monkey_vanara": {
        "display_name": "Hanuman / Vanara (Monkey)",
        "deity": "Hanuman",
        "coat_hi": "#b4784a",
        "coat_mid": "#945e36",
        "coat_shade": "#6e4224",
        "face_hi": "#ecc098",
        "face_mid": "#dca478",
        "face_shade": "#bd8258",
        "muzzle": "#e4b288",
        "ear_inner": "#dca282",
        "eye_iris": "#6e3f24",
        "tilak_style": "sindoor",
        "default_attire": "vanara_hero",
        "default_skin": "tan",
        "neck_ruff": "fur_ruff",
        "description": "Expressive Hanuman/Vanara face with natural prognathous muzzle, sculpted brow, cheek fur ruff, and warm-ivory fangs on fierce/wrathful.",
    },
    "eagle_garuda": {
        "display_name": "Garuda (Golden Aquiline Eagle)",
        "deity": "Garuda",
        "coat_hi": "#f4ead4",
        "coat_mid": "#e5d3b2",
        "coat_shade": "#c8ad82",
        "hackle_hi": "#e8bc5c",
        "hackle_mid": "#cb9334",
        "hackle_shade": "#9e6a20",
        "beak_hi": "#f0ba48",
        "beak_mid": "#d69426",
        "beak_shade": "#9c6418",
        "eye_iris": "#e29e28",
        "tilak_style": "urdhva_pundra",
        "default_attire": "garuda_winged",
        "default_skin": "golden",
        "neck_ruff": "feather_hackles",
        "description": "Golden aquiline eagle head with curved hooked beak, fierce brow, and radiating feathered neck hackles blending into human shoulders.",
    },
    "buffalo_mahisha": {
        "display_name": "Mahishasura (Buffalo / Bull)",
        "deity": "Mahishasura",
        "coat_hi": "#756066",
        "coat_mid": "#5c4950",
        "coat_shade": "#42333a",
        "muzzle": "#806460",
        "ear_inner": "#8e6a68",
        "horn_hi": "#9c806a",
        "horn_mid": "#725a4a",
        "horn_shade": "#4c3a32",
        "eye_iris": "#dc6232",
        "tilak_style": "war_mark",
        "default_attire": "asura_warrior",
        "default_skin": "asura_umber",
        "neck_ruff": "bull_folds",
        "description": "Broad muscular buffalo/bull head with sweeping ribbed horns, contoured muzzle, gold nose ring, and fierce blazing eyes.",
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use whenever depicting Indian mythological deities, avatars, or asuras with animal heads "
        "on human bodies (Daksha Prajapati, Ganesha, Narasimha, Varaha, Hayagriva, Hanuman/Vanaras, "
        "Garuda, Mahishasura) across front, 3/4, side, high_angle_40, and birdseye_60 shots. "
        "Snaps cleanly onto any crayon_human.Figure via attach_animal_head_to_figure() or renders "
        "standalone via render_animal_head_svg() / animal_headed_human_frame()."
    ),
    "avoid_when": (
        "Do not use for full quadruped animal mounts/vahanas (use myth_vahana.py / animal_motion.py) "
        "or standard human-faced deities (use crayon_human.py / myth_gods.py directly)."
    ),
    "recommended_views": {
        "goat_daksha": ["3/4", "side", "front"],
        "elephant_ganesha": ["3/4", "front", "high_angle_40"],
        "lion_narasimha": ["3/4", "front", "side"],
        "boar_varaha": ["side", "3/4", "high_angle_40"],
        "horse_hayagriva": ["3/4", "side", "front"],
        "monkey_vanara": ["3/4", "front", "side"],
        "eagle_garuda": ["side", "3/4", "birdseye_60"],
        "buffalo_mahisha": ["3/4", "front", "side"],
    },
    "recommended_sfx": {
        "goat_daksha": ["temple_bell_ghanta", "shankha_conch_blow"],
        "elephant_ganesha": ["temple_bell_ghanta", "shankha_conch_blow", "petal_wind_chime"],
        "lion_narasimha": ["impact_thunder_thump", "fire_whoosh_ignite", "astra_charge_hum"],
        "boar_varaha": ["impact_thunder_thump", "shankha_conch_blow"],
        "horse_hayagriva": ["shankha_conch_blow", "petal_wind_chime", "temple_bell_ghanta"],
        "monkey_vanara": ["impact_thunder_thump", "shankha_conch_blow"],
        "eagle_garuda": ["blade_slash_whoosh", "petal_wind_chime", "vajra_lightning_crack"],
        "buffalo_mahisha": ["impact_thunder_thump", "chariot_hooves_rumble"],
    },
}


def list_animal_head_species() -> List[str]:
    """Return the ordered list of all 8 registered mythological animal-head species keys."""
    return list(ANIMAL_HEAD_SPECIES.keys())


# =============================================================================
# INTERNAL HELPERS (SAFE MATH, VIEW/EMOTION NORMALIZATION, MICRO-MOTION)
# =============================================================================

def _fin(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Safely coerce any input to a finite float, clamped to [lo, hi] if provided."""
    try:
        v = float(val)
        if not math.isfinite(v):
            v = float(default)
    except (TypeError, ValueError):
        v = float(default)
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _norm_species(species: str) -> str:
    key = str(species or "goat_daksha").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "daksha": "goat_daksha",
        "goat": "goat_daksha",
        "ram": "goat_daksha",
        "ganesha": "elephant_ganesha",
        "elephant": "elephant_ganesha",
        "narasimha": "lion_narasimha",
        "lion": "lion_narasimha",
        "varaha": "boar_varaha",
        "boar": "boar_varaha",
        "hayagriva": "horse_hayagriva",
        "horse": "horse_hayagriva",
        "stallion": "horse_hayagriva",
        "hanuman": "monkey_vanara",
        "vanara": "monkey_vanara",
        "monkey": "monkey_vanara",
        "garuda": "eagle_garuda",
        "eagle": "eagle_garuda",
        "mahisha": "buffalo_mahisha",
        "mahishasura": "buffalo_mahisha",
        "buffalo": "buffalo_mahisha",
        "bull": "buffalo_mahisha",
    }
    key = aliases.get(key, key)
    return key if key in ANIMAL_HEAD_SPECIES else "goat_daksha"


def _norm_view(view: str) -> str:
    v = str(view or "3/4").strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("front", "frontal", "f"):
        return "front"
    if v in ("3/4", "3_4", "three_quarter", "threequarter", "tq",
             "3/4_left", "3/4_right", "3_4_left", "3_4_right",
             "three_quarter_left", "three_quarter_right", "tq_left", "tq_right"):
        return "3/4"
    if v in ("side", "profile", "lateral", "s",
             "side_left", "side_right", "profile_left", "profile_right"):
        return "side"
    if v in ("high_angle_40", "high40", "40", "high_angle", "elevated_40"):
        return "high_angle_40"
    if v in ("birdseye_60", "birdseye", "birds_eye", "60", "overhead", "top_60"):
        return "birdseye_60"
    return "3/4"


def _norm_emotion(emotion: str) -> str:
    e = str(emotion or "serene").strip().lower()
    aliases = {
        "calm": "serene",
        "peaceful": "serene",
        "neutral": "serene",
        "angry": "wrathful",
        "rage": "wrathful",
        "fury": "wrathful",
        "roar": "fierce",
        "determined": "fierce",
        "kind": "compassionate",
        "blessing": "compassionate",
        "gentle": "compassionate",
        "talk": "speaking",
        "chant": "speaking",
        "chanting": "speaking",
    }
    e = aliases.get(e, e)
    return e if e in ANIMAL_HEAD_EMOTIONS else "serene"


def _motion_state(
    emotion: str,
    phase: float,
    species: str = "",
    blink: Optional[float] = None,
    gaze: Optional[Tuple[float, float]] = None,
    brow_dy: Optional[float] = None,
    lid: Optional[float] = None,
    mouth_open: Optional[float] = None,
    viseme: Optional[str] = None,
) -> Dict[str, Any]:
    """Compute smooth harmonic micro-motion + facial_acting_director channels."""
    p = _fin(phase, 0.5, 0.0, 1.0)
    tau = 2.0 * math.pi
    breath = math.sin(tau * p)
    sway = math.sin(tau * p + 0.65)
    ear_twitch = math.sin(tau * p * 2.0) * 3.5 + math.sin(tau * p) * 2.0

    # Blink: explicit facial_acting_director blink ALWAYS honored (even for fierce/wrathful!)
    if blink is not None:
        blink_val = _fin(blink, 0.0, 0.0, 1.0)
    else:
        blink_val = 0.0
        if emotion in ("serene", "compassionate", "speaking"):
            d = abs(p - 0.50)
            if d < 0.06:
                blink_val = math.cos((d / 0.06) * (math.pi * 0.5)) ** 2
        elif emotion == "fierce":
            d = abs(p - 0.82)
            if d < 0.04:
                blink_val = math.cos((d / 0.04) * (math.pi * 0.5)) ** 2

    # Base upper eyelid droop/squint + effective lid (descending upper eyelid mask)
    if lid is not None:
        base_lid = _fin(lid, 0.0, 0.0, 1.0)
    else:
        base_lid = 0.16 if emotion in ("fierce", "wrathful") else 0.0
    eff_lid = max(base_lid, blink_val)

    # Gaze target (human design-space px, scaled 0.65x inside _render_eye)
    if isinstance(gaze, (tuple, list)) and len(gaze) >= 2:
        gaze_xy = (_fin(gaze[0], 0.0, -24.0, 24.0), _fin(gaze[1], 0.0, -24.0, 24.0))
    else:
        gaze_xy = (0.0, 0.0)

    # Dynamic brow vertical displacement (-14 raised .. +12 furrowed)
    brow_dy_val = _fin(brow_dy, 0.0, -30.0, 30.0) if brow_dy is not None else 0.0

    # Jaw / beak / mouth opening (honors explicit mouth_open / viseme first!)
    viseme_key = str(viseme).strip().lower() if viseme else None
    mouth_open_explicit = (mouth_open is not None) or (viseme_key is not None)
    if mouth_open is not None:
        jaw_open = _fin(mouth_open, 0.0, 0.0, 1.0)
    elif viseme_key is not None:
        _viseme_map = {
            "mm": 0.0,
            "mbp": 0.0,
            "fv": 0.18,
            "th": 0.25,
            "ee": 0.36,
            "oo": 0.55,
            "oh": 0.62,
            "ah": 0.88,
        }
        jaw_open = _viseme_map.get(viseme_key, 0.45)
    elif species == "lion_narasimha" and emotion in ("fierce", "wrathful"):
        # Rhythmic roar/snarl swell (0.35 -> 0.95) synced to phase
        jaw_open = 0.35 + 0.60 * (0.5 + 0.5 * math.sin(tau * p))
    elif emotion == "speaking":
        jaw_open = 0.35 + 0.55 * abs(math.sin(tau * p * 2.0))
    elif emotion == "wrathful":
        jaw_open = 0.85 + 0.12 * math.sin(tau * p)
    elif emotion == "fierce":
        jaw_open = 0.55 + 0.15 * math.sin(tau * p)
    else:
        jaw_open = 0.0

    # Brow tilt (positive = furrowed inward/angry, negative = compassionate/raised)
    brow_map = {
        "serene": 0.0,
        "compassionate": -0.55,
        "speaking": -0.20 + 0.25 * math.sin(tau * p * 2.0),
        "fierce": 0.75,
        "wrathful": 1.0,
    }
    brow = brow_map.get(emotion, 0.0)

    # Nostril flare
    nostril = 1.0 + (0.28 if emotion in ("fierce", "wrathful") else 0.08) * (0.5 + 0.5 * breath) + 0.12 * jaw_open

    # Trunk/mane sway, Ganesha ear-flap & trunk-tip micro-curl, Narasimha mane bristle pulse
    trunk_sway = math.sin(tau * p) * (10.0 if emotion in ("fierce", "wrathful") else 6.0)
    ear_flap = math.sin(tau * p) * 7.5 + math.sin(tau * p * 2.0) * 2.5
    trunk_curl = max(-12.0, min(12.0, math.sin(tau * p + 0.4) * 7.5 + (jaw_open * 9.0 - 2.5)))
    mane_pulse = max(0.96, min(1.04, 1.0 + 0.04 * (math.sin(tau * p) * 0.55 + (jaw_open - 0.5) * 0.9)))
    fang_show = 1.0 if emotion in ("fierce", "wrathful") else (0.25 if emotion == "speaking" else 0.0)

    return {
        "phase": p,
        "breath": breath,
        "sway": sway,
        "ear_twitch": ear_twitch,
        "ear_flap": ear_flap,
        "blink": blink_val,
        "lid": base_lid,
        "eff_lid": eff_lid,
        "gaze": gaze_xy,
        "brow_dy": brow_dy_val,
        "jaw_open": jaw_open,
        "mouth_open_explicit": mouth_open_explicit,
        "viseme": viseme_key,
        "brow": brow,
        "nostril": nostril,
        "trunk_sway": trunk_sway,
        "trunk_curl": trunk_curl,
        "mane_pulse": mane_pulse,
        "fang_show": fang_show,
    }


def _defs_for_species(u: str, sp: Dict[str, Any]) -> str:
    """Scoped linear/radial gradients for warm crayon tonal depth."""
    c_hi = sp["coat_hi"]
    c_mid = sp["coat_mid"]
    c_sh = sp["coat_shade"]
    m_hi = sp.get("mane_hi", sp.get("hackle_hi", c_hi))
    m_mid = sp.get("mane_mid", sp.get("hackle_mid", c_mid))
    m_sh = sp.get("mane_shade", sp.get("hackle_shade", c_sh))
    h_hi = sp.get("horn_hi", sp.get("beak_hi", GOLD_HI))
    h_mid = sp.get("horn_mid", sp.get("beak_mid", GOLD_MID))
    h_sh = sp.get("horn_shade", sp.get("beak_shade", GOLD_SHADE))
    return (
        f'<defs>'
        f'<linearGradient id="{u}_coat" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{c_hi}"/>'
        f'<stop offset="52%" stop-color="{c_mid}"/>'
        f'<stop offset="100%" stop-color="{c_sh}"/></linearGradient>'
        f'<linearGradient id="{u}_neck" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{c_sh}"/>'
        f'<stop offset="45%" stop-color="{c_mid}"/>'
        f'<stop offset="100%" stop-color="{c_hi}"/></linearGradient>'
        f'<linearGradient id="{u}_mane" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{m_hi}"/>'
        f'<stop offset="55%" stop-color="{m_mid}"/>'
        f'<stop offset="100%" stop-color="{m_sh}"/></linearGradient>'
        f'<linearGradient id="{u}_horn" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{h_hi}"/>'
        f'<stop offset="55%" stop-color="{h_mid}"/>'
        f'<stop offset="100%" stop-color="{h_sh}"/></linearGradient>'
        f'<linearGradient id="{u}_gold" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{GOLD_HI}"/>'
        f'<stop offset="50%" stop-color="{GOLD_MID}"/>'
        f'<stop offset="100%" stop-color="{GOLD_SHADE}"/></linearGradient>'
        f'<linearGradient id="{u}_ivory" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{IVORY_HI}"/>'
        f'<stop offset="65%" stop-color="{IVORY_MID}"/>'
        f'<stop offset="100%" stop-color="{IVORY_SHADE}"/></linearGradient>'
        f'</defs>'
    )


# =============================================================================
# SHARED SUB-COMPONENTS: NECK-COLLAR FUSION, EYES, TILAK, CROWN
# =============================================================================

def _render_neck_collar_fusion(
    species: str, view: str, sp: Dict[str, Any], u: str, mot: Dict[str, float]
) -> str:
    """Anatomical neck-to-trapezius transition anchored at (0, 0) = neck base.
    Ensures the animal head NEVER floats like a pasted mask on the human body.
    """
    sw = mot["sway"] * 2.5
    ruff = sp["neck_ruff"]
    parts: List[str] = []

    if view in ("high_angle_40", "birdseye_60"):
        ry_k = 0.72 if view == "high_angle_40" else 0.52
        parts.append(
            f'<ellipse cx="0" cy="{8 * ry_k:.1f}" rx="56" ry="{32 * ry_k:.1f}" '
            f'fill="url(#{u}_neck)" stroke="{INK}" stroke-width="5.5"/>'
        )
        if ruff == "lion_mane":
            # Radial shoulder-hugging mane tufts
            tufts = []
            for a_deg in range(-150, 155, 25):
                rad = math.radians(a_deg)
                r0 = 46.0
                r1 = 84.0 + (10.0 if abs(a_deg) > 60 else 0.0)
                x0, y0 = math.cos(rad) * r0, math.sin(rad) * r0 * ry_k + 4
                x1, y1 = math.cos(rad) * r1 + sw * 0.4, math.sin(rad) * r1 * ry_k + 8
                rad_l = math.radians(a_deg - 11)
                rad_r = math.radians(a_deg + 11)
                xl, yl = math.cos(rad_l) * (r0 + 8), math.sin(rad_l) * (r0 + 8) * ry_k + 4
                xr, yr = math.cos(rad_r) * (r0 + 8), math.sin(rad_r) * (r0 + 8) * ry_k + 4
                tufts.append(
                    f'<path d="M{xl:.1f} {yl:.1f} Q{x1:.1f} {y1:.1f} {xr:.1f} {yr:.1f} Z" '
                    f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4.5"/>'
                )
            parts.append("".join(tufts))
        elif ruff == "feather_hackles":
            for a_deg in range(-140, 145, 28):
                rad = math.radians(a_deg)
                x1, y1 = math.cos(rad) * 78, math.sin(rad) * 72 * ry_k + 10
                parts.append(
                    f'<ellipse cx="{x1 * 0.68:.1f}" cy="{y1 * 0.68:.1f}" rx="18" ry="{11 * ry_k + 4:.1f}" '
                    f'transform="rotate({a_deg:.0f} {x1 * 0.68:.1f} {y1 * 0.68:.1f})" '
                    f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4"/>'
                )
        elif ruff in ("fleece_collar", "fur_ruff", "horse_mane"):
            parts.append(
                f'<path d="M-64 {6 * ry_k:.1f} Q-44 {38 * ry_k:.1f} 0 {42 * ry_k:.1f} '
                f'Q44 {38 * ry_k:.1f} 64 {6 * ry_k:.1f} Q34 {18 * ry_k:.1f} 0 {16 * ry_k:.1f} '
                f'Q-34 {18 * ry_k:.1f} -64 {6 * ry_k:.1f} Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4.5"/>'
            )
        return "".join(parts)

    # Standard views: front, 3/4, side
    if view == "side":
        # Anatomical lateral neck column curving smoothly from nape & throat into trapezius
        parts.append(
            f'<path d="M-44 -92 C-46 -46 -54 -14 -72 22 '
            f'Q-20 44 48 24 C36 -8 32 -42 36 -86 Z" '
            f'fill="url(#{u}_neck)" stroke="{INK}" stroke-width="6"/>'
        )
        # Jaw-cast shadow under throat
        parts.append(
            f'<path d="M-36 -76 Q2 -58 34 -74 L32 -44 Q0 -34 -38 -52 Z" '
            f'fill="{sp["coat_shade"]}" fill-opacity="0.52" stroke="none"/>'
        )
    elif view == "3/4":
        parts.append(
            f'<path d="M-46 -88 C-48 -42 -56 -8 -74 24 '
            f'Q-8 48 64 22 C48 -8 42 -42 40 -86 Z" '
            f'fill="url(#{u}_neck)" stroke="{INK}" stroke-width="6"/>'
        )
        parts.append(
            f'<path d="M-40 -74 Q4 -54 38 -72 L38 -42 Q4 -26 -42 -48 Z" '
            f'fill="{sp["coat_shade"]}" fill-opacity="0.45" stroke="none"/>'
        )
    else:  # front
        parts.append(
            f'<path d="M-46 -88 C-48 -42 -58 -6 -78 24 '
            f'Q0 48 78 24 C58 -6 48 -42 46 -88 Z" '
            f'fill="url(#{u}_neck)" stroke="{INK}" stroke-width="6"/>'
        )
        parts.append(
            f'<path d="M-42 -74 Q0 -52 42 -74 L42 -42 Q0 -24 -42 -42 Z" '
            f'fill="{sp["coat_shade"]}" fill-opacity="0.44" stroke="none"/>'
        )

    # Species-specific anatomical shoulder/collar transition ruff
    if ruff == "lion_mane":
        if view == "side":
            parts.append(
                f'<path d="M-54 -148 C-112 -118 -134 -56 -116 14 '
                f'Q-92 52 -42 56 Q-6 64 38 42 Q64 26 58 -10 '
                f'C52 -56 20 -116 -54 -148 Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="6"/>'
            )
            # Layered mane lock ridges sweeping over the near shoulder
            parts.append(
                f'<path d="M-92 -42 Q-76 12 -32 42 M-64 -16 Q-44 26 6 44 M-30 -6 Q-6 26 32 34" '
                f'fill="none" stroke="{sp["mane_shade"]}" stroke-width="5" stroke-linecap="round"/>'
            )
        else:
            x_sh = 128 if view == "front" else 122
            parts.append(
                f'<path d="M-{x_sh} -24 C-{x_sh + 14} 22 -86 58 -42 54 '
                f'Q0 74 42 54 C86 58 {x_sh + 14} 22 {x_sh} -24 '
                f'C{x_sh - 16} -76 62 -112 0 -112 C-62 -112 -{x_sh - 16} -76 -{x_sh} -24 Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="6"/>'
            )
            # Sculpted mane locks draping onto clavicles
            for lx in (-74, -38, 0, 38, 74):
                parts.append(
                    f'<path d="M{lx} -8 Q{lx + sw * 0.4:.1f} 26 {lx * 0.85:.1f} 52" '
                    f'fill="none" stroke="{sp["mane_shade"]}" stroke-width="4.5" stroke-linecap="round"/>'
                )
    elif ruff == "feather_hackles":
        # Scalloped golden eagle feather hackles fanning seamlessly across the human shoulders
        if view == "side":
            xs = (-76, -54, -30, -4, 22, 44)
        else:
            xs = (-82, -56, -28, 0, 28, 56, 82)
        for i, fx in enumerate(xs):
            fy = 16 + (14 if abs(fx) < 40 else 4)
            ang = (fx * 0.25) + sw * 0.3
            parts.append(
                f'<path d="M{fx - 18:.1f} -18 Q{fx + ang * 0.4:.1f} {fy + 32:.1f} {fx + 18:.1f} -18 Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4.5"/>'
                f'<path d="M{fx:.1f} -10 L{fx + ang * 0.2:.1f} {fy + 16:.1f}" '
                f'fill="none" stroke="{sp["hackle_shade"]}" stroke-width="2.8" stroke-linecap="round"/>'
            )
    elif ruff == "horse_mane":
        # Flowing cream-gold stallion mane cascading along the nape & collar
        if view == "side":
            parts.append(
                f'<path d="M-36 -224 C-86 -188 -106 -108 -96 -22 '
                f'Q-88 26 -58 46 Q-44 20 -46 -20 C-42 -84 -32 -156 -16 -206 Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="5.5"/>'
            )
            parts.append(
                f'<path d="M-76 -124 Q-84 -62 -72 12 M-58 -86 Q-62 -30 -54 26" '
                f'fill="none" stroke="{sp["mane_shade"]}" stroke-width="4" stroke-linecap="round"/>'
            )
        elif view == "3/4":
            parts.append(
                f'<path d="M-42 -214 C-88 -172 -102 -96 -90 -8 '
                f'Q-78 36 -48 42 Q-38 8 -40 -42 Z" '
                f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="5.5"/>'
            )
        else:
            for sd in (-1, 1):
                parts.append(
                    f'<path d="M{sd * 44} -156 C{sd * 86} -112 {sd * 96} -36 {sd * 82} 28 '
                    f'Q{sd * 56} 44 {sd * 44} 18 Z" '
                    f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="5"/>'
                )
    elif ruff == "fleece_collar":
        # Soft cream goat fleece transition + royal golden collar trim
        w_c = 78 if view == "front" else (70 if view == "3/4" else 64)
        parts.append(
            f'<path d="M-{w_c} 12 Q-{w_c * 0.6:.1f} 44 -22 38 Q0 52 22 38 '
            f'Q{w_c * 0.6:.1f} 44 {w_c} 12 Q{w_c * 0.4:.1f} 24 0 22 Q-{w_c * 0.4:.1f} 24 -{w_c} 12 Z" '
            f'fill="{sp["coat_hi"]}" stroke="{INK}" stroke-width="4.5"/>'
        )
    elif ruff == "fur_ruff":
        # Vanara warm chestnut fur collar ruff
        w_c = 76 if view == "front" else 66
        parts.append(
            f'<path d="M-{w_c} 6 Q-{w_c * 0.55:.1f} 38 -24 34 Q0 48 24 34 '
            f'Q{w_c * 0.55:.1f} 38 {w_c} 6 L{w_c - 18} -8 Q0 14 -{w_c - 18} -8 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="4.5"/>'
        )
    elif ruff == "bristle_ridge":
        # Boar bristled nape ridge & muscular collar transition
        if view in ("side", "3/4"):
            parts.append(
                f'<path d="M-46 -170 L-76 -144 L-60 -126 L-86 -94 L-66 -74 L-88 -36 '
                f'L-68 -12 L-82 22 L-44 18 Z" '
                f'fill="{sp["bristle"]}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
            )
    elif ruff == "bull_folds":
        # Muscular buffalo neck folds & bronze-gold war-collar
        parts.append(
            f'<path d="M-56 -24 Q0 -4 56 -24 M-66 4 Q0 24 66 4" '
            f'fill="none" stroke="{sp["coat_shade"]}" stroke-width="5.5" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M-74 18 Q0 48 74 18 L66 32 Q0 60 -66 32 Z" '
            f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.5"/>'
        )
    elif ruff == "smooth_folds":
        # Ganesha smooth warm neck creases + auspicious gold bead collar
        parts.append(
            f'<path d="M-52 -16 Q0 0 52 -16" fill="none" stroke="{sp["coat_shade"]}" stroke-width="4" stroke-linecap="round"/>'
        )
        for bx in range(-48, 52, 16):
            by = 22 + (1.0 - (bx / 52.0) ** 2) * 14
            parts.append(
                f'<circle cx="{bx}" cy="{by:.1f}" r="6.5" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="3.2"/>'
            )

    return "".join(parts)


def _render_eye(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    iris_col: str,
    emotion: str,
    mot: Dict[str, Any],
    pupil_shape: str = "round",
    side_sign: int = 1,
    is_profile: bool = False,
    u: str = "",
    lid_col: str = "#d8a86a",
    eye_id: str = "",
) -> str:
    """Expressive warm-crayon animal eye with descending-lid clipPath, gaze, brow_dy, and V-scowl."""
    blink = _fin(mot.get("blink", 0.0), 0.0, 0.0, 1.0)
    base_lid = _fin(mot.get("lid", 0.0), 0.0, 0.0, 1.0)
    eff_lid = max(base_lid, blink)
    brow_dy = _fin(mot.get("brow_dy", 0.0), 0.0, -30.0, 30.0)

    # Level 5 FIX: flipped brow angle so fierce/wrathful produces a ferocious V-scowl
    # (left eye side_sign=-1 -> +CW inner down; right eye side_sign=+1 -> -CCW inner down)
    if is_profile:
        brow_ang = mot["brow"] * 18.0 + brow_dy * 0.9
    else:
        brow_ang = -mot["brow"] * 18.0 * side_sign + brow_dy * 0.9 * (-side_sign)

    parts: List[str] = []
    if eff_lid >= 0.85:
        # Clean curved closed eyelid arc (honored for ALL emotions including fierce/wrathful)
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{lid_col}" fill-opacity="0.88" stroke="none"/>'
            f'<path d="M{cx - rx:.1f} {cy + ry * 0.05:.1f} Q{cx:.1f} {cy + ry * 0.65:.1f} {cx + rx:.1f} {cy + ry * 0.05:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
        )
    else:
        sclera = "#f6ead4" if emotion not in ("wrathful",) else "#f5d49a"
        tag = eye_id or ("P" if is_profile else ("L" if side_sign < 0 else "R"))
        clip_id = f"{u or 'ah'}_eclip_{tag}_{abs(int(round(cx)))}_{abs(int(round(cy)))}"
        parts.append(
            f'<clipPath id="{clip_id}"><ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}"/></clipPath>'
        )
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{sclera}" stroke="none"/>'
        )
        # Gaze displacement (scaled 0.65x from human design px, clamped to ±0.38*rx, ±0.32*ry)
        gx_raw, gy_raw = mot.get("gaze", (0.0, 0.0))
        gaze_dx = max(-0.38 * rx, min(0.38 * rx, _fin(gx_raw, 0.0) * 0.65))
        gaze_dy = max(-0.32 * ry, min(0.32 * ry, _fin(gy_raw, 0.0) * 0.65))

        ir_r = min(rx * 0.62, ry * 0.88)
        ix = cx + (rx * 0.16 if is_profile else 0.0) + gaze_dx
        iy = cy + gaze_dy

        clipped: List[str] = []
        clipped.append(
            f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{ir_r:.1f}" fill="{iris_col}" stroke="{INK_SOFT}" stroke-width="2"/>'
        )
        # Pupil
        if pupil_shape == "horizontal_goat":
            pw, ph = ir_r * 1.15, max(2.2, ir_r * 0.44)
            clipped.append(
                f'<rect x="{ix - pw * 0.5:.1f}" y="{iy - ph * 0.5:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
                f'rx="{ph * 0.4:.1f}" fill="{PUPIL_DARK}"/>'
            )
        elif pupil_shape == "slit_feline":
            pw, ph = max(2.4, ir_r * 0.42), ir_r * 1.15
            clipped.append(
                f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{pw * 0.6:.1f}" ry="{ph * 0.65:.1f}" fill="{PUPIL_DARK}"/>'
            )
        else:
            clipped.append(
                f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{ir_r * 0.52:.1f}" fill="{PUPIL_DARK}"/>'
            )
        # Warm catchlight
        clipped.append(
            f'<circle cx="{ix - ir_r * 0.32:.1f}" cy="{iy - ry * 0.28:.1f}" r="{max(2.0, ir_r * 0.26):.1f}" '
            f'fill="{IVORY_HI}"/>'
        )
        # True descending upper eyelid mask inside sclera clipPath
        if eff_lid > 0.01:
            lid_y = (cy - ry) + (2.0 * ry) * eff_lid
            lid_rot = (
                f' transform="rotate({brow_ang * 0.45:.1f} {cx:.1f} {lid_y:.1f})"'
                if emotion in ("fierce", "wrathful")
                else ""
            )
            clipped.append(
                f'<path d="M{cx - rx - 8:.1f} {cy - ry - 12:.1f} L{cx + rx + 8:.1f} {cy - ry - 12:.1f} '
                f'L{cx + rx + 8:.1f} {lid_y:.1f} Q{cx:.1f} {lid_y + ry * 0.14:.1f} {cx - rx - 8:.1f} {lid_y:.1f} Z" '
                f'fill="{lid_col}" stroke="{INK}" stroke-width="3.6"{lid_rot}/>'
            )
        parts.append(f'<g clip-path="url(#{clip_id})">{"".join(clipped)}</g>')
        # Crisp outer sclera contour
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="4.5"/>'
        )
        # Fierce upper-lid crease accent
        if emotion in ("fierce", "wrathful"):
            lid_bar_y = cy - ry * 0.58 + eff_lid * ry * 0.45
            parts.append(
                f'<path d="M{cx - rx - 2:.1f} {lid_bar_y:.1f} '
                f'L{cx + rx + 2:.1f} {lid_bar_y:.1f}" '
                f'stroke="{INK}" stroke-width="5.2" stroke-linecap="round" '
                f'transform="rotate({brow_ang:.1f} {cx:.1f} {cy:.1f})"/>'
            )

    # Expressive brow ridge above eye with brow_dy * 0.65 vertical travel
    by = cy - ry - 7.5 + (3.0 if emotion in ("fierce", "wrathful") else -1.5) + brow_dy * 0.65
    parts.append(
        f'<path d="M{cx - rx * 1.18:.1f} {by:.1f} Q{cx:.1f} {by - 5.5:.1f} {cx + rx * 1.18:.1f} {by + 1.0:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round" '
        f'transform="rotate({brow_ang:.1f} {cx:.1f} {by:.1f})"/>'
    )
    # Glabella furrow lines when fierce / wrathful
    if emotion in ("fierce", "wrathful") and not is_profile:
        gx_in = cx - side_sign * (rx * 1.02)
        fy0 = by - 5.5
        fy1 = by + 9.5
        parts.append(
            f'<path d="M{gx_in:.1f} {fy0:.1f} Q{gx_in + side_sign * 2.2:.1f} {(fy0 + fy1) * 0.5:.1f} '
            f'{gx_in - side_sign * 1.5:.1f} {fy1:.1f}" '
            f'fill="none" stroke="{INK_SOFT}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    return "".join(parts)


def _render_tilak(style: str, cx: float, cy: float, scale: float = 1.0, view: str = "front") -> str:
    """Sacred forehead tilak (tripundra, urdhva_pundra, sindoor, or war_mark)."""
    s = scale
    sx = 0.72 if view == "side" else (0.86 if view == "3/4" else 1.0)
    g_open = f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s * sx:.2f} {s:.2f})">'
    if style == "tripundra":
        body = (
            f'<path d="M-22 -8 Q0 -12 22 -8 M-20 0 Q0 -4 20 0 M-18 8 Q0 4 18 8" '
            f'fill="none" stroke="{IVORY_HI}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="0" cy="0" r="5.5" fill="{VERMILION}" stroke="{INK_SOFT}" stroke-width="1.8"/>'
        )
    elif style == "urdhva_pundra":
        body = (
            f'<path d="M-11 -22 L-11 4 Q0 14 11 4 L11 -22" '
            f'fill="none" stroke="{IVORY_HI}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M0 -18 L0 8" fill="none" stroke="{VERMILION}" stroke-width="4.2" stroke-linecap="round"/>'
        )
    elif style == "sindoor":
        body = (
            f'<path d="M0 -16 C5 -6 6 4 0 12 C-6 4 -5 -6 0 -16 Z" '
            f'fill="{VERMILION}" stroke="{INK_SOFT}" stroke-width="2"/>'
        )
    else:  # war_mark
        body = (
            f'<path d="M-14 -10 L0 10 L14 -10" fill="none" stroke="{VERMILION}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-6" r="4.5" fill="{GOLD_HI}"/>'
        )
    return g_open + body + "</g>"


def _render_crown(
    species: str, view: str, u: str, cy_base: float, width_scale: float = 1.0, cx: float = 0.0
) -> str:
    """Ornate golden Indian mythological crown (kirita mukuta / diadem) seated flush on the skull."""
    ws = width_scale
    if view in ("high_angle_40", "birdseye_60"):
        ry_k = 0.72 if view == "high_angle_40" else 0.58
        return (
            f'<g transform="translate({cx:.1f} {cy_base:.1f}) scale({ws:.2f})">'
            f'<ellipse cx="0" cy="0" rx="54" ry="{36 * ry_k:.1f}" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="{-14 * ry_k:.1f}" rx="38" ry="{24 * ry_k:.1f}" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.5"/>'
            f'<ellipse cx="0" cy="{-26 * ry_k:.1f}" rx="22" ry="{14 * ry_k:.1f}" fill="{GOLD_HI}" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="0" cy="{-32 * ry_k:.1f}" r="8" fill="{RUBY}" stroke="{INK}" stroke-width="3.2"/>'
            f'</g>'
        )

    is_asura = species == "buffalo_mahisha"
    is_vanara = species == "monkey_vanara"

    if is_vanara:
        # Golden warrior headband / diadem for Hanuman
        w = 68 * ws if view != "side" else 56 * ws
        return (
            f'<g transform="translate({cx:.1f} {cy_base:.1f})">'
            f'<path d="M-{w:.1f} 6 Q0 -10 {w:.1f} 6 L{w - 4:.1f} -12 Q0 -26 -{w - 4:.1f} -12 Z" '
            f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="{0 if view == "front" else 14:.1f}" cy="-10" r="9.5" fill="{RUBY}" stroke="{INK}" stroke-width="3.5"/>'
            f'<circle cx="{0 if view == "front" else 14:.1f}" cy="-12" r="3.2" fill="{IVORY_HI}"/>'
            f'</g>'
        )

    # Tall sculpted kirita mukuta (or spiked asura crown for Mahisha)
    w = (64 if view == "front" else (58 if view == "3/4" else 50)) * ws
    h = (108 if species in ("elephant_ganesha", "horse_hayagriva", "lion_narasimha") else 92) * ws
    gem_x = 0.0 if view == "front" else (14.0 * ws if view == "3/4" else 22.0 * ws)
    if is_asura:
        return (
            f'<g transform="translate({cx:.1f} {cy_base:.1f})">'
            f'<path d="M-{w:.1f} 8 L-{w * 0.85:.1f} -{h * 0.62:.1f} L-{w * 0.42:.1f} -{h * 0.34:.1f} '
            f'L0 -{h * 0.92:.1f} L{w * 0.42:.1f} -{h * 0.34:.1f} L{w * 0.85:.1f} -{h * 0.62:.1f} '
            f'L{w:.1f} 8 Q0 -6 -{w:.1f} 8 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>'
            f'<circle cx="{gem_x:.1f}" cy="-16" r="10" fill="{RUBY}" stroke="{INK}" stroke-width="3.5"/>'
            f'</g>'
        )

    return (
        f'<g transform="translate({cx:.1f} {cy_base:.1f})">'
        # Base diadem band
        f'<path d="M-{w:.1f} 8 Q0 -6 {w:.1f} 8 L{w * 0.86:.1f} -22 Q0 -34 -{w * 0.86:.1f} -22 Z" '
        f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5.2"/>'
        # Tier 2
        f'<path d="M-{w * 0.74:.1f} -22 Q0 -32 {w * 0.74:.1f} -22 L{w * 0.54:.1f} -{h * 0.60:.1f} '
        f'Q0 -{h * 0.68:.1f} -{w * 0.54:.1f} -{h * 0.60:.1f} Z" '
        f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5"/>'
        # Tier 3 spire & finial
        f'<path d="M-{w * 0.44:.1f} -{h * 0.58:.1f} Q0 -{h * 0.98:.1f} {w * 0.44:.1f} -{h * 0.58:.1f} Z" '
        f'fill="{GOLD_HI}" stroke="{INK}" stroke-width="4.8"/>'
        f'<circle cx="0" cy="-{h * 0.92:.1f}" r="9" fill="{GOLD_HI}" stroke="{INK}" stroke-width="4"/>'
        # Central ruby gem
        f'<ellipse cx="{gem_x:.1f}" cy="-12" rx="9" ry="11" fill="{RUBY}" stroke="{INK}" stroke-width="3.5"/>'
        f'<circle cx="{gem_x - 2.5:.1f}" cy="-15.5" r="3" fill="{IVORY_HI}"/>'
        f'</g>'
    )


# =============================================================================
# 8 SPECIES SCULPTED ANATOMICAL HEAD RENDERERS (ALL 5 ANGLES)
# =============================================================================

def _head_goat_daksha(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, float]) -> str:
    """Daksha Prajapati: sculpted ram/goat head with ribbed sweeping horns, amber eyes, beard."""
    p: List[str] = []
    et = mot["ear_twitch"]
    jaw = mot["jaw_open"] * 12.0
    sw = mot["sway"] * 3.0

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.75 if view == "high_angle_40" else 0.55
        # Sweeping ribbed horns from overhead
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 26} {-128 * rk:.1f} C{sd * 96} {-164 * rk:.1f} {sd * 138} {-84 * rk:.1f} '
                f'{sd * 102} {-28 * rk:.1f} C{sd * 86} {-64 * rk:.1f} {sd * 64} {-102 * rk:.1f} {sd * 24} {-100 * rk:.1f} Z" '
                f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.5"/>'
            )
            # Ears
            p.append(
                f'<ellipse cx="{sd * 74}" cy="{-62 * rk + et * 0.3:.1f}" rx="34" ry="{14 * rk + 4:.1f}" '
                f'transform="rotate({sd * 22} {sd * 74} {-62 * rk:.1f})" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="4.5"/>'
            )
        # Elongated goat skull + forward muzzle
        p.append(
            f'<path d="M-56 {-110 * rk:.1f} C-64 {-40 * rk:.1f} -44 {36 * rk:.1f} -26 {68 * rk:.1f} '
            f'Q0 {84 * rk:.1f} 26 {68 * rk:.1f} C44 {36 * rk:.1f} 64 {-40 * rk:.1f} 56 {-110 * rk:.1f} '
            f'Q0 {-148 * rk:.1f} -56 {-110 * rk:.1f} Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.5"/>'
        )
        # Muzzle tip & nostrils
        p.append(
            f'<ellipse cx="0" cy="{54 * rk:.1f}" rx="22" ry="{14 * rk + 4:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-32, -32, 13, 9, sp["eye_iris"], emotion, mot, "horizontal_goat", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(32, -32, 13, 9, sp["eye_iris"], emotion, mot, "horizontal_goat", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -68 * rk, 0.8, view))
        if crown:
            p.append(_render_crown("goat_daksha", view, u, -108 * rk, 0.88))
        return "".join(p)

    if view == "side":
        # Far horn (tucked behind)
        p.append(
            f'<path d="M-16 -246 C-56 -324 -128 -308 -134 -240 C-102 -268 -66 -266 -32 -224 Z" '
            f'fill="{sp["horn_shade"]}" stroke="{INK}" stroke-width="5.5"/>'
        )
        # Sculpted goat cranium + long projecting muzzle in profile (facing +X)
        p.append(
            f'<path d="M-66 -196 C-72 -246 -28 -266 22 -244 C56 -228 84 -188 118 -132 '
            f'C134 -106 134 -78 116 -64 C94 -50 62 -52 38 -56 '
            f'C18 -58 -16 -62 -46 -84 C-72 -106 -76 -152 -66 -196 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Lower jaw + royal chin beard
        p.append(
            f'<path d="M36 -66 Q80 -64 108 {-54 + jaw:.1f} Q92 {-38 + jaw:.1f} 44 -48 Z" '
            f'fill="{sp["coat_mid"]}" stroke="{INK}" stroke-width="5"/>'
        )
        p.append(
            f'<path d="M56 {-48 + jaw:.1f} Q72 {-4 + jaw:.1f} 96 {18 + jaw + sw:.1f} '
            f'Q66 {14 + jaw:.1f} 48 {-10 + jaw:.1f} Q34 {-30 + jaw:.1f} 34 -52 Z" '
            f'fill="{sp["beard"]}" stroke="{INK}" stroke-width="4.8"/>'
        )
        # Warm rose muzzle & flared nostril
        p.append(
            f'<path d="M98 -124 C128 -110 134 -80 112 -66 C94 -70 86 -94 98 -124 Z" '
            f'fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="110" cy="-94" rx="{7.5 * mot["nostril"]:.1f}" ry="4.5" '
            f'transform="rotate(-24 110 -94)" fill="{INK_SOFT}"/>'
        )
        # Profile eye
        p.append(_render_eye(34, -166, 17, 13, sp["eye_iris"], emotion, mot, "horizontal_goat", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Near sweeping ribbed horn
        p.append(
            f'<path d="M-12 -244 C-48 -338 -136 -324 -152 -238 C-158 -204 -138 -174 -112 -184 '
            f'C-124 -216 -108 -258 -72 -264 C-44 -268 -24 -244 -14 -216 Z" '
            f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.8"/>'
        )
        # Horn ribs
        for rx0, ry0, rx1, ry1 in [(-38, -264, -22, -238), (-66, -284, -52, -254), (-98, -284, -84, -256), (-126, -262, -108, -240)]:
            p.append(f'<path d="M{rx0} {ry0} L{rx1} {ry1}" stroke="{sp["horn_shade"]}" stroke-width="4" stroke-linecap="round"/>')
        # Near ear
        p.append(
            f'<path d="M-34 -188 C-78 -196 -112 -176 -118 -154 C-88 -144 -54 -154 -32 -168 Z" '
            f'transform="rotate({et:.1f} -34 -188)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-46 -180 Q-80 -178 -102 -160 Q-76 -156 -44 -168 Z" '
            f'transform="rotate({et:.1f} -34 -188)" fill="{sp["ear_inner"]}" stroke="none"/>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 52, -204, 0.85, view))
        if crown:
            p.append(_render_crown("goat_daksha", view, u, -244, 0.88, cx=6))
        return "".join(p)

    # front and 3/4 views
    off = 16.0 if view == "3/4" else 0.0
    # Sweeping ribbed horns (left & right)
    for sd in (-1, 1):
        sc = 0.82 if (view == "3/4" and sd == 1) else 1.0
        hx0 = sd * 30 * sc + off * 0.3
        p.append(
            f'<path d="M{hx0:.1f} -242 C{hx0 + sd * 62 * sc:.1f} -332 {hx0 + sd * 144 * sc:.1f} -294 '
            f'{hx0 + sd * 136 * sc:.1f} -218 C{hx0 + sd * 128 * sc:.1f} -186 {hx0 + sd * 102 * sc:.1f} -176 '
            f'{hx0 + sd * 92 * sc:.1f} -196 C{hx0 + sd * 104 * sc:.1f} -224 {hx0 + sd * 94 * sc:.1f} -266 '
            f'{hx0 + sd * 56 * sc:.1f} -262 C{hx0 + sd * 32 * sc:.1f} -260 {hx0 + sd * 14 * sc:.1f} -232 {hx0 - sd * 4:.1f} -218 Z" '
            f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.5"/>'
        )
        # Rib rings
        for k in (0.35, 0.55, 0.75):
            rx = hx0 + sd * (42 + 78 * k) * sc
            ry = -278 + 38 * (k ** 2)
            p.append(f'<path d="M{rx:.1f} {ry - 14:.1f} L{rx - sd * 10:.1f} {ry + 12:.1f}" stroke="{sp["horn_shade"]}" stroke-width="3.8" stroke-linecap="round"/>')
        # Goat ears
        ex = sd * (68 if view == "front" else (72 if sd == -1 else 54)) + off * 0.3
        p.append(
            f'<path d="M{ex:.1f} -194 C{ex + sd * 56 * sc:.1f} -208 {ex + sd * 84 * sc:.1f} -178 {ex + sd * 78 * sc:.1f} -156 '
            f'C{ex + sd * 46 * sc:.1f} -150 {ex + sd * 18 * sc:.1f} -162 {ex:.1f} -174 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -184)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{ex + sd * 10:.1f} -186 Q{ex + sd * 48 * sc:.1f} -188 {ex + sd * 66 * sc:.1f} -164 Q{ex + sd * 38 * sc:.1f} -162 {ex + sd * 8:.1f} -176 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -184)" fill="{sp["ear_inner"]}" stroke="none"/>'
        )

    # Sculpted triangular/tapered goat head & muzzle
    p.append(
        f'<path d="M{-74 + off * 0.3:.1f} -196 C{-78 + off * 0.3:.1f} -252 -36 -268 {off * 0.3:.1f} -266 '
        f'C{42 + off * 0.3:.1f} -268 {78 + off * 0.2:.1f} -250 {74 + off * 0.2:.1f} -196 '
        f'C{72 + off * 0.5:.1f} -136 {54 + off * 0.9:.1f} -88 {34 + off * 1.1:.1f} -58 '
        f'Q{off * 1.15:.1f} {-40 + jaw * 0.5:.1f} {-34 + off * 0.9:.1f} -58 '
        f'C{-54 + off * 0.6:.1f} -88 {-72 + off * 0.4:.1f} -136 {-74 + off * 0.3:.1f} -196 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Contoured nasal bridge highlight
    p.append(
        f'<path d="M{off * 0.6 - 14:.1f} -192 L{off * 1.0 - 10:.1f} -96 Q{off * 1.1:.1f} -84 {off * 1.0 + 10:.1f} -96 L{off * 0.6 + 14:.1f} -192 Z" '
        f'fill="{sp["coat_hi"]}" fill-opacity="0.55" stroke="none"/>'
    )
    # Chin beard
    p.append(
        f'<path d="M{-22 + off * 1.0:.1f} {-54 + jaw * 0.4:.1f} Q{-14 + off * 1.0:.1f} {-8 + jaw:.1f} {off * 1.1 + sw:.1f} {18 + jaw:.1f} '
        f'Q{18 + off * 1.0:.1f} {-8 + jaw:.1f} {22 + off * 1.0:.1f} {-54 + jaw * 0.4:.1f} Z" '
        f'fill="{sp["beard"]}" stroke="{INK}" stroke-width="4.5"/>'
    )
    # Warm rose muzzle & Y-cleft mouth + nostrils
    mx = off * 1.15
    p.append(
        f'<ellipse cx="{mx:.1f}" cy="-74" rx="28" ry="18" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.2"/>'
        f'<ellipse cx="{mx - 12:.1f}" cy="-78" rx="{5.5 * mot["nostril"]:.1f}" ry="3.8" transform="rotate(24 {mx - 12:.1f} -78)" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 12:.1f}" cy="-78" rx="{5.5 * mot["nostril"]:.1f}" ry="3.8" transform="rotate(-24 {mx + 12:.1f} -78)" fill="{INK_SOFT}"/>'
    )
    if jaw > 2.5:
        p.append(
            f'<ellipse cx="{mx:.1f}" cy="{-58 + jaw * 0.35:.1f}" rx="14" ry="{min(12.0, jaw * 0.7):.1f}" '
            f'fill="{RUBY}" stroke="{INK}" stroke-width="3.5"/>'
        )
    else:
        p.append(
            f'<path d="M{mx:.1f} -68 L{mx:.1f} -58 M{mx - 14:.1f} -60 Q{mx:.1f} -52 {mx + 14:.1f} -60" '
            f'fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
        )
    # Eyes
    if view == "front":
        p.append(_render_eye(-40, -168, 16, 12, sp["eye_iris"], emotion, mot, "horizontal_goat", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(40, -168, 16, 12, sp["eye_iris"], emotion, mot, "horizontal_goat", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-24, -168, 16, 12, sp["eye_iris"], emotion, mot, "horizontal_goat", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(48, -168, 13, 11.5, sp["eye_iris"], emotion, mot, "horizontal_goat", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.6, -214, 0.9, view))
    if crown:
        p.append(_render_crown("goat_daksha", view, u, -252, 0.92, cx=off * 0.3))
    return "".join(p)


def _head_elephant_ganesha(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, Any]) -> str:
    """Lord Ganesha: articulated S-curved trunk with micro-curl, gentle ear-flap cadence, intact + broken tusks."""
    p: List[str] = []
    et = mot.get("ear_flap", mot["ear_twitch"] * 1.2)
    ts = mot["trunk_sway"]
    tc = mot.get("trunk_curl", 0.0)

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Broad fan ears splayed from overhead
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 48} {-88 * rk:.1f} C{sd * 134} {-124 * rk:.1f} {sd * 158} {-18 * rk:.1f} '
                f'{sd * 124} {24 * rk:.1f} C{sd * 88} {34 * rk:.1f} {sd * 56} {-6 * rk:.1f} {sd * 46} {-32 * rk:.1f} Z" '
                f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.5"/>'
                f'<ellipse cx="{sd * 96}" cy="{-34 * rk:.1f}" rx="34" ry="{36 * rk:.1f}" '
                f'fill="{sp["ear_inner"]}" fill-opacity="0.72" stroke="none"/>'
            )
        # Dome skull
        p.append(
            f'<ellipse cx="0" cy="{-62 * rk:.1f}" rx="68" ry="{64 * rk:.1f}" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Tusks (right intact, left broken)
        p.append(
            f'<path d="M-36 {-14 * rk:.1f} Q-44 {22 * rk:.1f} -22 {46 * rk:.1f} Q-14 {22 * rk:.1f} -18 {-8 * rk:.1f} Z" '
            f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M36 {-14 * rk:.1f} Q42 {8 * rk:.1f} 32 {20 * rk:.1f} L20 {12 * rk:.1f} Q24 {-2 * rk:.1f} 18 {-8 * rk:.1f} Z" '
            f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.2"/>'
        )
        # Foreshortened S-curved trunk jutting forward
        p.append(
            f'<path d="M-24 {-18 * rk:.1f} C-26 {34 * rk:.1f} {-14 + ts * 0.5:.1f} {78 * rk:.1f} '
            f'{22 + ts:.1f} {94 * rk:.1f} C{42 + ts:.1f} {96 * rk:.1f} {44 + ts:.1f} {74 * rk:.1f} '
            f'{26 + ts * 0.8:.1f} {66 * rk:.1f} C12 {54 * rk:.1f} 20 {16 * rk:.1f} 24 {-18 * rk:.1f} Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.5"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-32, -46, 13, 9, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(32, -46, 13, 9, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -76 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("elephant_ganesha", view, u, -104 * rk, 0.96))
        return "".join(p)

    if view == "side":
        # Rounded elephant cranium dome (with classic dual parietal bump)
        p.append(
            f'<path d="M-64 -176 C-74 -244 -20 -276 34 -254 C74 -238 96 -194 94 -138 '
            f'C92 -94 64 -62 22 -58 C-26 -54 -56 -96 -64 -176 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Intact ivory tusk curving forward & up
        p.append(
            f'<path d="M62 -106 C102 -84 134 -88 148 -116 C126 -72 86 -56 46 -78 Z" '
            f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="5"/>'
        )
        # Articulated S-curved trunk in profile with ±12° tip micro-curl
        p.append(
            f'<g transform="rotate({tc * 0.45:.1f} 84 -88)">'
            f'<path d="M74 -152 C114 -128 124 -68 112 -14 C102 28 {128 + ts + tc * 0.65:.1f} {42 + ts * 0.3 - tc * 0.55:.1f} '
            f'{142 + ts + tc * 0.85:.1f} {18 + ts * 0.2 - tc * 0.85:.1f} C{148 + ts + tc * 0.75:.1f} {48 + ts * 0.3 - tc * 0.45:.1f} '
            f'{106 + ts * 0.7 + tc * 0.4:.1f} {72 + ts * 0.3 - tc * 0.25:.1f} '
            f'{84 + ts * 0.4:.1f} {36 + ts * 0.2:.1f} C68 6 76 -46 58 -84 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
            f'</g>'
        )
        # Trunk tactile wrinkle lines
        for wy in (-108, -82, -56, -30, -4):
            p.append(f'<path d="M76 {wy} Q94 {wy - 5} 106 {wy + 2}" fill="none" stroke="{sp["coat_shade"]}" stroke-width="3.5" stroke-linecap="round"/>')
        # Profile eye
        p.append(_render_eye(44, -172, 16, 12, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Large rose-lined fan ear overlapping back of skull
        p.append(
            f'<g transform="rotate({et * 0.8:.1f} -22 -176)">'
            f'<path d="M-12 -218 C-74 -244 -138 -196 -136 -116 C-134 -56 -88 -26 -42 -48 '
            f'C-14 -62 -2 -108 -12 -218 Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
            f'<path d="M-24 -198 C-70 -212 -112 -174 -110 -116 C-108 -72 -76 -54 -44 -68 Z" '
            f'fill="{sp["ear_inner"]}" fill-opacity="0.72" stroke="none"/>'
            f'</g>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 66, -206, 0.85, view))
        if crown:
            p.append(_render_crown("elephant_ganesha", view, u, -252, 0.96, cx=4))
        return "".join(p)

    # front and 3/4 views
    off = 14.0 if view == "3/4" else 0.0
    # Broad rose-lined fan ears
    for sd in (-1, 1):
        sc = 0.78 if (view == "3/4" and sd == 1) else 1.0
        ex = sd * 62 * sc + off * 0.25
        p.append(
            f'<g transform="rotate({sd * et:.1f} {ex:.1f} -168)">'
            f'<path d="M{ex:.1f} -224 C{ex + sd * 78 * sc:.1f} -254 {ex + sd * 124 * sc:.1f} -186 {ex + sd * 116 * sc:.1f} -106 '
            f'C{ex + sd * 108 * sc:.1f} -44 {ex + sd * 56 * sc:.1f} -26 {ex + sd * 18 * sc:.1f} -60 '
            f'C{ex + sd * 6 * sc:.1f} -88 {ex:.1f} -156 {ex:.1f} -224 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
            f'<path d="M{ex + sd * 12 * sc:.1f} -204 C{ex + sd * 66 * sc:.1f} -220 {ex + sd * 96 * sc:.1f} -170 {ex + sd * 90 * sc:.1f} -112 '
            f'C{ex + sd * 84 * sc:.1f} -68 {ex + sd * 46 * sc:.1f} -54 {ex + sd * 18 * sc:.1f} -80 Z" '
            f'fill="{sp["ear_inner"]}" fill-opacity="0.72" stroke="none"/>'
            f'</g>'
        )
    # Sculpted elephant head dome (with warm temples)
    p.append(
        f'<path d="M{-76 + off * 0.2:.1f} -184 C{-78 + off * 0.2:.1f} -254 -36 -276 {off * 0.2:.1f} -268 '
        f'C{36 + off * 0.2:.1f} -276 {78 + off * 0.2:.1f} -254 {76 + off * 0.2:.1f} -184 '
        f'C{78 + off * 0.4:.1f} -114 {56 + off * 0.6:.1f} -68 {off * 0.7:.1f} -64 '
        f'C{-56 + off * 0.5:.1f} -68 {-78 + off * 0.3:.1f} -114 {-76 + off * 0.2:.1f} -184 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Right tusk intact (viewer's left), Left tusk cleanly broken (viewer's right)
    tx_l = -46 + off * 0.75
    tx_r = 46 + off * 0.75
    p.append(
        f'<path d="M{tx_l:.1f} -112 C{tx_l - 22:.1f} -68 {tx_l - 12:.1f} -28 {tx_l + 14:.1f} -16 '
        f'C{tx_l + 10:.1f} -42 {tx_l + 16:.1f} -76 {tx_l + 22:.1f} -104 Z" '
        f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.8"/>'
    )
    # Broken tusk (Ekadanta!)
    p.append(
        f'<path d="M{tx_r:.1f} -112 C{tx_r + 14:.1f} -86 {tx_r + 12:.1f} -68 {tx_r + 2:.1f} -60 '
        f'L{tx_r - 12:.1f} -68 C{tx_r - 12:.1f} -84 {tx_r - 16:.1f} -98 {tx_r - 20:.1f} -104 Z" '
        f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
    )
    # Articulated S-curved trunk with ±12° tip micro-curl coupled to phase/mouth_open
    cx_t = off * 0.9
    p.append(
        f'<g transform="rotate({tc * 0.35:.1f} {cx_t:.1f} -112)">'
        f'<path d="M{cx_t - 30:.1f} -144 C{cx_t - 34:.1f} -78 {cx_t - 24 + ts * 0.4:.1f} -14 '
        f'{cx_t + 16 + ts + tc * 0.55:.1f} {24 - tc * 0.45:.1f} '
        f'C{cx_t + 44 + ts + tc * 0.75:.1f} {44 - tc * 0.55:.1f} {cx_t + 64 + ts + tc * 0.9:.1f} {20 - tc * 0.85:.1f} '
        f'{cx_t + 54 + ts + tc * 0.85:.1f} {-2 - tc * 0.95:.1f} '
        f'C{cx_t + 42 + ts + tc * 0.65:.1f} {14 - tc * 0.65:.1f} {cx_t + 26 + ts * 0.8 + tc * 0.4:.1f} {10 - tc * 0.35:.1f} '
        f'{cx_t + 18 + ts * 0.5:.1f} -12 '
        f'C{cx_t + 14:.1f} -44 {cx_t + 32:.1f} -88 {cx_t + 30:.1f} -144 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
        f'</g>'
    )
    # Tactile trunk rings
    for ry in (-118, -92, -66, -40, -14):
        rx_o = cx_t + (ry + 118) * 0.14 + ts * max(0.0, (ry + 90) / 110.0) * 0.5
        p.append(
            f'<path d="M{rx_o - 18:.1f} {ry} Q{rx_o:.1f} {ry + 6} {rx_o + 18:.1f} {ry}" '
            f'fill="none" stroke="{sp["coat_shade"]}" stroke-width="3.6" stroke-linecap="round"/>'
        )
    # Eyes
    if view == "front":
        p.append(_render_eye(-40, -170, 15, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(40, -170, 15, 11.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-24, -170, 15, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(48, -170, 12.5, 11, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -214, 0.95, view))
    if crown:
        p.append(_render_crown("elephant_ganesha", view, u, -258, 0.98, cx=off * 0.25))
    return "".join(p)


def _head_lion_narasimha(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, Any]) -> str:
    """Lord Narasimha: layered golden-amber mane with bristle pulse, roaring jaw, palate/tongue, upper+lower fangs, whisker flare."""
    p: List[str] = []
    jaw_norm = _fin(mot.get("jaw_open", 0.0), 0.0, 0.0, 1.0)
    jaw = jaw_norm * 22.0
    fang = mot["fang_show"]
    sw = mot["sway"] * 3.0
    mp = _fin(mot.get("mane_pulse", 1.0), 1.0, 0.96, 1.04)
    wf = 1.0 + 0.24 * jaw_norm
    explicit_mouth = bool(mot.get("mouth_open_explicit", False))
    open_mouth = (jaw > 2.0) or ((not explicit_mouth) and fang > 0.3)

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Full radial roaring mane halo with ±4% bristle pulse
        pts = []
        for i in range(24):
            a = (i / 24.0) * 2.0 * math.pi
            r = ((118.0 if i % 2 == 0 else 86.0) + (6.0 if math.sin(a) > 0 else 0.0)) * mp
            pts.append(f"{math.cos(a) * r:.1f},{math.sin(a) * r * rk - 54 * rk:.1f}")
        p.append(f'<polygon points="{" ".join(pts)}" fill="url(#{u}_mane)" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>')
        # Lion skull + projecting muzzle
        p.append(
            f'<ellipse cx="0" cy="{-58 * rk:.1f}" rx="64" ry="{58 * rk:.1f}" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.5"/>'
            f'<ellipse cx="0" cy="{18 * rk:.1f}" rx="34" ry="{26 * rk:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
            f'<polygon points="-14,{22 * rk:.1f} 14,{22 * rk:.1f} 0,{38 * rk:.1f}" fill="{sp["nose_pad"]}" stroke="{INK}" stroke-width="3.5"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-28, -42, 13, 9.5, sp["eye_iris"], emotion, mot, "slit_feline", -1, u=u, lid_col=sp["coat_mid"], eye_id="L"))
            p.append(_render_eye(28, -42, 13, 9.5, sp["eye_iris"], emotion, mot, "slit_feline", 1, u=u, lid_col=sp["coat_mid"], eye_id="R"))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -76 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("lion_narasimha", view, u, -104 * rk, 0.90))
        return "".join(p)

    if view == "side":
        # Massive sweeping lion mane with subtle ±4% bristle pulse
        p.append(
            f'<g transform="translate(-40 -120) scale({mp:.4f}) translate(40 120)">'
            f'<path d="M-24 -276 C-92 -272 -142 -218 -134 -142 C-150 -106 -134 -56 -104 -26 '
            f'C-98 22 -52 46 -8 34 C24 24 44 -4 42 -42 C58 -76 54 -138 38 -204 '
            f'C30 -248 8 -278 -24 -276 Z" fill="url(#{u}_mane)" stroke="{INK}" stroke-width="6"/>'
            f'</g>'
        )
        # Round lion ear peeking from mane
        p.append(
            f'<circle cx="-30" cy="-232" r="24" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="-28" cy="-230" r="12" fill="{sp["ear_inner"]}"/>'
        )
        # Sculpted feline cranium & projecting snout
        p.append(
            f'<path d="M-46 -208 C-28 -250 32 -254 68 -220 C88 -200 98 -164 126 -144 '
            f'C138 -132 134 -102 114 -94 C86 -86 58 -86 38 -88 '
            f'C10 -90 -30 -104 -46 -136 C-56 -160 -56 -188 -46 -208 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
        )
        # Articulated lower jaw drop
        p.append(
            f'<path d="M36 -96 L112 {-90 + jaw:.1f} C110 {-64 + jaw:.1f} 84 {-54 + jaw:.1f} 44 {-60 + jaw * 0.45:.1f} Z" '
            f'fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="5"/>'
        )
        if open_mouth:
            eff_j = max(8.0, jaw)
            # Deep palate + warm crimson tongue + upper & lower ivory fangs
            p.append(
                f'<path d="M50 -96 L110 {-92 + eff_j * 0.2:.1f} L98 {-70 + eff_j:.1f} L48 {-74 + eff_j * 0.5:.1f} Z" '
                f'fill="#6e181a" stroke="{INK}" stroke-width="3.5"/>'
                f'<path d="M56 {-82 + eff_j * 0.45:.1f} Q80 {-86 + eff_j * 0.65:.1f} 98 {-73 + eff_j * 0.92:.1f} '
                f'Q78 {-70 + eff_j * 0.95:.1f} 54 {-76 + eff_j * 0.55:.1f} Z" fill="{RUBY_HI}" stroke="none"/>'
                f'<polygon points="94,-96 105,-96 99,{-73 + eff_j * 0.18:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="3"/>'
                f'<polygon points="84,{-70 + eff_j:.1f} 95,{-70 + eff_j:.1f} 91,{-90 + eff_j:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="3"/>'
            )
        # Feline nose pad & flaring whiskers
        p.append(
            f'<path d="M114 -146 C132 -144 136 -126 122 -120 L108 -130 Z" fill="{sp["nose_pad"]}" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M98 -114 L{98 + 34 * wf:.1f} {-118 - 4 * jaw_norm:.1f} '
            f'M96 -106 L{96 + 32 * wf:.1f} {-102 + 2 * jaw_norm:.1f}" stroke="{INK_SOFT}" stroke-width="3" stroke-linecap="round"/>'
        )
        p.append(_render_eye(44, -182, 17, 13, sp["eye_iris"], emotion, mot, "slit_feline", 1, True, u=u, lid_col=sp["coat_mid"], eye_id="P"))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 66, -214, 0.85, view))
        if crown:
            p.append(_render_crown("lion_narasimha", view, u, -248, 0.88, cx=8))
        return "".join(p)

    # front and 3/4 views
    off = 14.0 if view == "3/4" else 0.0
    # Outer dramatic jagged golden-amber mane with subtle ±4% bristle pulse
    pts = []
    for i in range(26):
        a = (i / 26.0) * 2.0 * math.pi
        rx_m = (132.0 if i % 2 == 0 else 104.0) * mp
        ry_m = (138.0 if i % 2 == 0 else 108.0) * mp
        if math.sin(a) > 0.2:
            ry_m += 14.0 * mp  # drapes down toward shoulders
        px = math.cos(a) * rx_m + off * 0.15 + sw * 0.35 * math.sin(a)
        py = math.sin(a) * ry_m - 156.0
        pts.append(f"{px:.1f},{py:.1f}")
    p.append(f'<polygon points="{" ".join(pts)}" fill="url(#{u}_mane)" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    # Inner lighter mane ruff
    p.append(
        f'<ellipse cx="{off * 0.25:.1f}" cy="-158" rx="{94 * (0.98 + 0.02 * mp):.1f}" ry="{96 * (0.98 + 0.02 * mp):.1f}" '
        f'fill="{sp["mane_hi"]}" fill-opacity="0.52" stroke="none"/>'
    )
    # Round lion ears nestled in upper mane
    for sd in (-1, 1):
        ex = sd * 66 + off * 0.3
        p.append(
            f'<circle cx="{ex:.1f}" cy="-236" r="22" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="{ex:.1f}" cy="-234" r="11" fill="{sp["ear_inner"]}"/>'
        )
    # Sculpted leonine face mask with articulated lower-jaw drop
    p.append(
        f'<path d="M{-74 + off * 0.3:.1f} -184 C{-76 + off * 0.3:.1f} -244 -34 -262 {off * 0.3:.1f} -260 '
        f'C{34 + off * 0.3:.1f} -262 {76 + off * 0.2:.1f} -244 {74 + off * 0.2:.1f} -184 '
        f'C{78 + off * 0.4:.1f} -124 {54 + off * 0.7:.1f} {-82 + jaw * 0.45:.1f} {off * 0.85:.1f} {-74 + jaw * 0.95:.1f} '
        f'C{-54 + off * 0.6:.1f} {-82 + jaw * 0.45:.1f} {-78 + off * 0.3:.1f} -124 {-74 + off * 0.3:.1f} -184 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Projecting muzzle pads (slight upward snarl tension when roaring)
    mx = off * 1.05
    snarl_dy = -3.0 * jaw_norm if emotion in ("fierce", "wrathful") else 0.0
    p.append(
        f'<ellipse cx="{mx - 18:.1f}" cy="{-116 + snarl_dy:.1f}" rx="24" ry="18" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
        f'<ellipse cx="{mx + 18:.1f}" cy="{-116 + snarl_dy:.1f}" rx="24" ry="18" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
    )
    # Mouth / roaring jaw with deep palate, tongue, and upper + lower warm-ivory fangs
    if open_mouth:
        mh = max(10.0, jaw * 1.65)
        jaw_bot = -102.0 + mh * 1.25
        # Dropped lower chin pad
        p.append(
            f'<ellipse cx="{mx:.1f}" cy="{jaw_bot + 5.0:.1f}" rx="22" ry="10" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.2"/>'
        )
        # Deep dark-ruby palate cavity
        p.append(
            f'<path d="M{mx - 29:.1f} -106 Q{mx:.1f} {jaw_bot + 6.0:.1f} {mx + 29:.1f} -106 '
            f'Q{mx:.1f} -97 {mx - 29:.1f} -106 Z" fill="#6e181a" stroke="{INK}" stroke-width="4.5"/>'
        )
        # Warm crimson tongue resting in lower jaw
        if mh >= 12.0:
            p.append(
                f'<path d="M{mx - 16:.1f} {jaw_bot - 2.0:.1f} Q{mx:.1f} {jaw_bot - mh * 0.42:.1f} {mx + 16:.1f} {jaw_bot - 2.0:.1f} '
                f'Q{mx:.1f} {jaw_bot + 3.5:.1f} {mx - 16:.1f} {jaw_bot - 2.0:.1f} Z" fill="{RUBY_HI}" stroke="{INK_SOFT}" stroke-width="2"/>'
            )
        # Upper fangs descending from maxilla
        p.append(
            f'<polygon points="{mx - 23:.1f},-104 {mx - 12:.1f},-104 {mx - 17:.1f},{-84:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="3"/>'
            f'<polygon points="{mx + 23:.1f},-104 {mx + 12:.1f},-104 {mx + 17:.1f},{-84:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="3"/>'
        )
        # Lower fangs rising from dropped mandible
        if mh >= 14.0:
            lf_tip = jaw_bot - min(15.0, mh * 0.48)
            p.append(
                f'<polygon points="{mx - 18:.1f},{jaw_bot - 1.0:.1f} {mx - 9:.1f},{jaw_bot - 1.0:.1f} {mx - 13:.1f},{lf_tip:.1f}" '
                f'fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.6"/>'
                f'<polygon points="{mx + 18:.1f},{jaw_bot - 1.0:.1f} {mx + 9:.1f},{jaw_bot - 1.0:.1f} {mx + 13:.1f},{lf_tip:.1f}" '
                f'fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.6"/>'
            )
    else:
        # Closed mouth / tight snarl
        p.append(
            f'<path d="M{mx - 20:.1f} -99 Q{mx:.1f} -93 {mx + 20:.1f} -99" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
        )
        if emotion in ("fierce", "wrathful"):
            # Subtle closed-lip fang tips peeking over tight lower jaw
            p.append(
                f'<polygon points="{mx - 18:.1f},-99 {mx - 12:.1f},-99 {mx - 15:.1f},-91" fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.2"/>'
                f'<polygon points="{mx + 18:.1f},-99 {mx + 12:.1f},-99 {mx + 15:.1f},-91" fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.2"/>'
            )
    # Nose pad + roaring whisker flare
    w_len = 32.0 * wf
    w_lift = 4.5 * jaw_norm
    p.append(
        f'<path d="M{mx - 18:.1f} {-136 + snarl_dy:.1f} Q{mx:.1f} {-144 + snarl_dy:.1f} {mx + 18:.1f} {-136 + snarl_dy:.1f} '
        f'L{mx:.1f} {-118 + snarl_dy:.1f} Z" fill="{sp["nose_pad"]}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        f'<path d="M{mx - 32:.1f} {-118 + snarl_dy:.1f} L{mx - 32 - w_len:.1f} {-122 - w_lift:.1f} '
        f'M{mx - 30:.1f} {-110 + snarl_dy:.1f} L{mx - 30 - w_len * 0.92:.1f} {-106 + w_lift * 0.4:.1f} '
        f'M{mx + 32:.1f} {-118 + snarl_dy:.1f} L{mx + 32 + w_len:.1f} {-122 - w_lift:.1f} '
        f'M{mx + 30:.1f} {-110 + snarl_dy:.1f} L{mx + 30 + w_len * 0.92:.1f} {-106 + w_lift * 0.4:.1f}" '
        f'stroke="{INK_SOFT}" stroke-width="3" stroke-linecap="round"/>'
    )
    # Fierce glowing eyes
    if view == "front":
        p.append(_render_eye(-38, -178, 17, 13, sp["eye_iris"], emotion, mot, "slit_feline", -1, u=u, lid_col=sp["coat_mid"], eye_id="L"))
        p.append(_render_eye(38, -178, 17, 13, sp["eye_iris"], emotion, mot, "slit_feline", 1, u=u, lid_col=sp["coat_mid"], eye_id="R"))
    else:
        p.append(_render_eye(-22, -178, 17, 13, sp["eye_iris"], emotion, mot, "slit_feline", -1, u=u, lid_col=sp["coat_mid"], eye_id="L"))
        p.append(_render_eye(48, -178, 14, 12, sp["eye_iris"], emotion, mot, "slit_feline", 1, u=u, lid_col=sp["coat_mid"], eye_id="R"))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -218, 0.9, view))
    if crown:
        p.append(_render_crown("lion_narasimha", view, u, -254, 0.92, cx=off * 0.25))
    return "".join(p)


def _head_boar_varaha(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, float]) -> str:
    """Lord Varaha: sculpted boar snout & nostrils, sweeping warm-ivory tusks, bristled brow."""
    p: List[str] = []
    et = mot["ear_twitch"]
    jaw = mot["jaw_open"] * 12.0

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Pointed boar ears
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 44} {-92 * rk:.1f} L{sd * 88} {-134 * rk:.1f} L{sd * 74} {-64 * rk:.1f} Z" '
                f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            )
        # Elongated wedge boar skull + snout
        p.append(
            f'<path d="M-64 {-96 * rk:.1f} C-68 {-34 * rk:.1f} -44 {44 * rk:.1f} -28 {84 * rk:.1f} '
            f'Q0 {98 * rk:.1f} 28 {84 * rk:.1f} C44 {44 * rk:.1f} 68 {-34 * rk:.1f} 64 {-96 * rk:.1f} '
            f'Q0 {-140 * rk:.1f} -64 {-96 * rk:.1f} Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
        )
        # Sweeping ivory tusks from overhead
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 28} {36 * rk:.1f} C{sd * 68} {58 * rk:.1f} {sd * 76} {22 * rk:.1f} {sd * 56} {6 * rk:.1f} '
                f'C{sd * 54} {26 * rk:.1f} {sd * 42} {34 * rk:.1f} {sd * 24} {20 * rk:.1f} Z" '
                f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.5"/>'
            )
        # Flat boar snout disc
        p.append(
            f'<ellipse cx="0" cy="{82 * rk:.1f}" rx="24" ry="{14 * rk + 4:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-32, -26, 12, 8.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(32, -26, 12, 8.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -68 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("boar_varaha", view, u, -108 * rk, 0.90))
        return "".join(p)

    if view == "side":
        # Sculpted powerful boar head with elongated sloping snout (facing +X)
        p.append(
            f'<path d="M-68 -188 C-64 -248 -14 -264 38 -238 C76 -218 106 -178 148 -144 '
            f'C160 -132 158 -102 142 -94 C112 -86 78 -86 52 -84 '
            f'C16 -80 -32 -84 -58 -114 C-74 -136 -74 -166 -68 -188 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Flat upturned boar nose disc & nostril
        p.append(
            f'<ellipse cx="148" cy="-120" rx="14" ry="24" transform="rotate(-12 148 -120)" '
            f'fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.8"/>'
            f'<ellipse cx="150" cy="-124" rx="{5.5 * mot["nostril"]:.1f}" ry="7.5" fill="{INK_SOFT}"/>'
        )
        # Lower jaw
        p.append(
            f'<path d="M44 -90 L122 {-86 + jaw:.1f} C118 {-66 + jaw:.1f} 84 {-60 + jaw:.1f} 38 -66 Z" '
            f'fill="{sp["coat_shade"]}" stroke="{INK}" stroke-width="5"/>'
        )
        # Sweeping upward-curved warm-ivory tusk (signature Varaha silhouette!)
        p.append(
            f'<path d="M84 {-86 + jaw * 0.4:.1f} C122 {-84 + jaw * 0.3:.1f} 152 -118 148 -164 '
            f'C138 -126 116 -104 80 {-104 + jaw * 0.3:.1f} Z" '
            f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        )
        # Bristled brow ridge & cheek bristles
        p.append(
            f'<path d="M26 -208 L46 -222 L54 -206 L74 -214 L78 -196" '
            f'fill="none" stroke="{sp["bristle"]}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        p.append(_render_eye(44, -172, 15, 11, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Erect pointed boar ear
        p.append(
            f'<path d="M-24 -216 L-56 -272 L-8 -244 Z" transform="rotate({et:.1f} -24 -216)" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M-24 -222 L-44 -258 L-14 -240 Z" transform="rotate({et:.1f} -24 -216)" fill="{sp["ear_inner"]}"/>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 66, -202, 0.82, view))
        if crown:
            p.append(_render_crown("boar_varaha", view, u, -246, 0.88, cx=6))
        return "".join(p)

    # front and 3/4 views
    off = 18.0 if view == "3/4" else 0.0
    # Erect pointed ears
    for sd in (-1, 1):
        sc = 0.82 if (view == "3/4" and sd == 1) else 1.0
        ex = sd * 56 * sc + off * 0.25
        p.append(
            f'<path d="M{ex:.1f} -216 L{ex + sd * 38 * sc:.1f} -274 L{ex + sd * 24 * sc:.1f} -192 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -216)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        )
    # Broad muscular boar head
    p.append(
        f'<path d="M{-78 + off * 0.2:.1f} -186 C{-78 + off * 0.2:.1f} -248 -38 -264 {off * 0.2:.1f} -262 '
        f'C{38 + off * 0.2:.1f} -264 {78 + off * 0.2:.1f} -248 {78 + off * 0.2:.1f} -186 '
        f'C{84 + off * 0.4:.1f} -122 {62 + off * 0.7:.1f} -76 {off * 0.9:.1f} {-66 + jaw * 0.4:.1f} '
        f'C{-62 + off * 0.6:.1f} -76 {-84 + off * 0.3:.1f} -122 {-78 + off * 0.2:.1f} -186 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Sweeping upward tusks on both sides of the snout
    mx = off * 1.15
    for sd in (-1, 1):
        p.append(
            f'<path d="M{mx + sd * 24:.1f} {-92 + jaw * 0.3:.1f} C{mx + sd * 64:.1f} {-94 + jaw * 0.2:.1f} '
            f'{mx + sd * 82:.1f} -136 {mx + sd * 68:.1f} -176 C{mx + sd * 62:.1f} -140 {mx + sd * 48:.1f} -114 '
            f'{mx + sd * 22:.1f} {-112 + jaw * 0.2:.1f} Z" '
            f'fill="url(#{u}_ivory)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        )
    # Flat oval boar snout & nostrils
    p.append(
        f'<ellipse cx="{mx:.1f}" cy="-108" rx="34" ry="23" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="{mx - 12:.1f}" cy="-108" rx="{6 * mot["nostril"]:.1f}" ry="8.5" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 12:.1f}" cy="-108" rx="{6 * mot["nostril"]:.1f}" ry="8.5" fill="{INK_SOFT}"/>'
    )
    if jaw > 2.5:
        p.append(
            f'<ellipse cx="{mx:.1f}" cy="{-74 + jaw * 0.3:.1f}" rx="18" ry="{min(12.0, jaw * 0.65):.1f}" '
            f'fill="{RUBY}" stroke="{INK}" stroke-width="3.8"/>'
        )
    # Eyes
    if view == "front":
        p.append(_render_eye(-40, -172, 14, 10.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(40, -172, 14, 10.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-22, -172, 14, 10.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(50, -172, 12, 10, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -214, 0.9, view))
    if crown:
        p.append(_render_crown("boar_varaha", view, u, -252, 0.92, cx=off * 0.25))
    return "".join(p)


def _head_horse_hayagriva(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, float]) -> str:
    """Lord Hayagriva: noble ivory stallion head, sculpted equine bridge, flared nostrils, flowing mane."""
    p: List[str] = []
    et = mot["ear_twitch"]
    jaw = mot["jaw_open"] * 12.0

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Alert equine ears
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 34} {-104 * rk:.1f} L{sd * 64} {-158 * rk:.1f} L{sd * 56} {-82 * rk:.1f} Z" '
                f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            )
        # Elongated noble equine skull & nasal bridge
        p.append(
            f'<path d="M-54 {-104 * rk:.1f} C-58 {-34 * rk:.1f} -40 {46 * rk:.1f} -26 {92 * rk:.1f} '
            f'Q0 {110 * rk:.1f} 26 {92 * rk:.1f} C40 {46 * rk:.1f} 58 {-34 * rk:.1f} 54 {-104 * rk:.1f} '
            f'Q0 {-144 * rk:.1f} -54 {-104 * rk:.1f} Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.5"/>'
        )
        p.append(
            f'<ellipse cx="0" cy="{84 * rk:.1f}" rx="22" ry="{14 * rk + 4:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-32, -32, 13, 9, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(32, -32, 13, 9, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -68 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("horse_hayagriva", view, u, -108 * rk, 0.88))
        return "".join(p)

    if view == "side":
        # Classic sculpted equine lateral silhouette (arching crest, straight noble bridge, sculpted jowl)
        p.append(
            f'<path d="M-54 -206 C-46 -254 4 -268 44 -238 C76 -214 108 -164 146 -114 '
            f'C160 -94 156 -64 134 -56 C110 -48 82 -56 58 -68 '
            f'C32 -78 14 -68 -16 -76 C-56 -88 -68 -134 -54 -206 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Sculpted rounded equine jowl/cheek highlight
        p.append(
            f'<path d="M-24 -128 C-16 -96 14 -82 38 -94" fill="none" stroke="{sp["coat_shade"]}" stroke-width="4.5" stroke-linecap="round"/>'
        )
        # Warm velvety muzzle & flared nostril
        p.append(
            f'<path d="M116 -128 C154 -108 158 -68 130 -56 C108 -58 102 -88 116 -128 Z" '
            f'fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.2"/>'
            f'<ellipse cx="132" cy="-94" rx="{8.5 * mot["nostril"]:.1f}" ry="5.5" transform="rotate(-28 132 -94)" fill="{INK_SOFT}"/>'
        )
        # Mouth line / speaking jaw
        if jaw > 2.5:
            p.append(
                f'<path d="M106 -68 L138 {-64 + jaw:.1f} Q124 {-50 + jaw:.1f} 96 -58 Z" '
                f'fill="{RUBY}" stroke="{INK}" stroke-width="3.8"/>'
            )
        else:
            p.append(f'<path d="M106 -66 Q124 -62 138 -70" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        # Noble eye
        p.append(_render_eye(40, -182, 16, 12.5, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Alert tall equine ear
        p.append(
            f'<path d="M-12 -238 C-28 -282 -14 -314 6 -306 C18 -284 16 -254 8 -232 Z" '
            f'transform="rotate({et:.1f} -4 -238)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-6 -244 Q-12 -276 2 -294 Q10 -274 4 -240 Z" '
            f'transform="rotate({et:.1f} -4 -238)" fill="{sp["ear_inner"]}"/>'
        )
        # Forelock tuft
        p.append(
            f'<path d="M8 -244 Q38 -236 52 -204 Q28 -216 8 -224 Z" fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4"/>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 66, -206, 0.85, view))
        if crown:
            p.append(_render_crown("horse_hayagriva", view, u, -252, 0.86, cx=4))
        return "".join(p)

    # front and 3/4 views
    off = 18.0 if view == "3/4" else 0.0
    # Tall alert equine ears
    for sd in (-1, 1):
        sc = 0.84 if (view == "3/4" and sd == 1) else 1.0
        ex = sd * 46 * sc + off * 0.25
        p.append(
            f'<path d="M{ex:.1f} -236 C{ex + sd * 14 * sc:.1f} -288 {ex + sd * 36 * sc:.1f} -306 {ex + sd * 44 * sc:.1f} -282 '
            f'C{ex + sd * 38 * sc:.1f} -252 {ex + sd * 24 * sc:.1f} -228 {ex + sd * 10 * sc:.1f} -218 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -236)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{ex + sd * 8 * sc:.1f} -238 Q{ex + sd * 26 * sc:.1f} -278 {ex + sd * 34 * sc:.1f} -274 Q{ex + sd * 24 * sc:.1f} -244 {ex + sd * 10 * sc:.1f} -228 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -236)" fill="{sp["ear_inner"]}"/>'
        )
    # Elongated sculpted equine head
    p.append(
        f'<path d="M{-68 + off * 0.2:.1f} -196 C{-68 + off * 0.2:.1f} -252 -32 -268 {off * 0.2:.1f} -266 '
        f'C{32 + off * 0.2:.1f} -268 {68 + off * 0.2:.1f} -252 {68 + off * 0.2:.1f} -196 '
        f'C{64 + off * 0.5:.1f} -132 {48 + off * 0.9:.1f} -78 {32 + off * 1.15:.1f} -48 '
        f'Q{off * 1.2:.1f} {-28 + jaw * 0.5:.1f} {-32 + off * 0.95:.1f} -48 '
        f'C{-48 + off * 0.6:.1f} -78 {-64 + off * 0.4:.1f} -132 {-68 + off * 0.2:.1f} -196 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Sculpted white nasal blaze
    p.append(
        f'<path d="M{off * 0.55 - 12:.1f} -210 L{off * 1.1 - 10:.1f} -86 Q{off * 1.15:.1f} -74 {off * 1.1 + 10:.1f} -86 L{off * 0.55 + 12:.1f} -210 Z" '
        f'fill="{IVORY_HI}" fill-opacity="0.72" stroke="none"/>'
    )
    # Velvety muzzle & flared nostrils
    mx = off * 1.2
    p.append(
        f'<ellipse cx="{mx:.1f}" cy="-66" rx="30" ry="20" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
        f'<ellipse cx="{mx - 14:.1f}" cy="-70" rx="{6 * mot["nostril"]:.1f}" ry="4.5" transform="rotate(20 {mx - 14:.1f} -70)" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 14:.1f}" cy="-70" rx="{6 * mot["nostril"]:.1f}" ry="4.5" transform="rotate(-20 {mx + 14:.1f} -70)" fill="{INK_SOFT}"/>'
    )
    if jaw > 2.5:
        p.append(f'<ellipse cx="{mx:.1f}" cy="{-48 + jaw * 0.35:.1f}" rx="15" ry="{min(12.0, jaw * 0.65):.1f}" fill="{RUBY}" stroke="{INK}" stroke-width="3.5"/>')
    else:
        p.append(f'<path d="M{mx - 14:.1f} -52 Q{mx:.1f} -44 {mx + 14:.1f} -52" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    # Eyes
    if view == "front":
        p.append(_render_eye(-40, -176, 15, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(40, -176, 15, 11.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-22, -176, 15, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(48, -176, 12.5, 11, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -216, 0.92, view))
    if crown:
        p.append(_render_crown("horse_hayagriva", view, u, -254, 0.92, cx=off * 0.25))
    return "".join(p)


def _head_monkey_vanara(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, Any]) -> str:
    """Hanuman / Vanara: natural prognathous muzzle, fierce snout lift, jaw drop, cheek fur ruff, fangs."""
    p: List[str] = []
    jaw_norm = _fin(mot.get("jaw_open", 0.0), 0.0, 0.0, 1.0)
    jaw = jaw_norm * 18.0
    fang = mot["fang_show"]
    explicit_mouth = bool(mot.get("mouth_open_explicit", False))
    open_mouth = (jaw > 2.0) or ((not explicit_mouth) and fang > 0.3)
    snout_lift = (-4.5 - 2.5 * jaw_norm) if emotion in ("fierce", "wrathful") else (-1.5 * jaw_norm)

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        for sd in (-1, 1):
            p.append(
                f'<ellipse cx="{sd * 74}" cy="{-58 * rk:.1f}" rx="18" ry="{22 * rk:.1f}" '
                f'fill="{sp["face_mid"]}" stroke="{INK}" stroke-width="5"/>'
            )
        p.append(
            f'<ellipse cx="0" cy="{-62 * rk:.1f}" rx="68" ry="{62 * rk:.1f}" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
            f'<ellipse cx="0" cy="{10 * rk:.1f}" rx="38" ry="{28 * rk:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.8"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-28, -42, 13, 9.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(28, -42, 13, 9.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -76 * rk, 0.9, view))
        if crown:
            p.append(_render_crown("monkey_vanara", view, u, -104 * rk, 0.92))
        return "".join(p)

    if view == "side":
        # Rounded fur cranium + cheek ruff + projecting prognathous Vanara muzzle
        p.append(
            f'<path d="M-66 -184 C-72 -246 -22 -270 30 -252 C68 -238 86 -202 88 -164 '
            f'C116 -144 128 -114 114 -88 C96 -62 56 -56 18 -64 '
            f'C-34 -74 -62 -118 -66 -184 Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Bare apricot-sandstone face & rounded prognathous jaw
        p.append(
            f'<path d="M36 -218 C66 -214 84 -184 86 -156 C116 -142 128 -112 112 -86 '
            f'C96 -62 58 -58 34 -74 C22 -98 22 -148 36 -218 Z" '
            f'fill="{sp["face_mid"]}" stroke="{INK}" stroke-width="4.8"/>'
        )
        # Mouth / fierce roar with jaw drop & warm-ivory fangs
        if open_mouth:
            eff_j = max(7.0, jaw)
            p.append(
                f'<path d="M72 -96 L114 {-92 + eff_j * 0.18:.1f} Q106 {-68 + eff_j:.1f} 68 {-74 + eff_j * 0.55:.1f} Z" '
                f'fill="{RUBY}" stroke="{INK}" stroke-width="4"/>'
                f'<polygon points="94,-94 104,-94 98,-76" fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.8"/>'
            )
        else:
            p.append(f'<path d="M76 -84 Q96 -80 112 -88" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>')
        p.append(f'<circle cx="106" cy="{-124 + snout_lift:.1f}" r="{4.5 * mot["nostril"]:.1f}" fill="{INK_SOFT}"/>')
        p.append(_render_eye(52, -176, 16, 12.5, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Rounded Vanara ear
        p.append(
            f'<ellipse cx="-8" cy="-174" rx="20" ry="24" fill="{sp["face_mid"]}" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="-6" cy="-174" rx="10" ry="13" fill="{sp["ear_inner"]}"/>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 68, -206, 0.9, view))
        if crown:
            p.append(_render_crown("monkey_vanara", view, u, -234, 0.92, cx=8))
        return "".join(p)

    # front and 3/4 views
    off = 12.0 if view == "3/4" else 0.0
    # Rounded Vanara ears
    for sd in (-1, 1):
        sc = 0.80 if (view == "3/4" and sd == 1) else 1.0
        ex = sd * 78 * sc + off * 0.25
        p.append(
            f'<ellipse cx="{ex:.1f}" cy="-174" rx="{20 * sc:.1f}" ry="24" fill="{sp["face_mid"]}" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="{ex:.1f}" cy="-174" rx="{10 * sc:.1f}" ry="13" fill="{sp["ear_inner"]}"/>'
        )
    # Fur head silhouette with flared cheek fur ruff
    p.append(
        f'<path d="M{-74 + off * 0.2:.1f} -186 C{-76 + off * 0.2:.1f} -248 -36 -268 {off * 0.2:.1f} -266 '
        f'C{36 + off * 0.2:.1f} -268 {76 + off * 0.2:.1f} -248 {74 + off * 0.2:.1f} -186 '
        f'L{92 + off * 0.2:.1f} -146 L{78 + off * 0.3:.1f} -122 L{86 + off * 0.3:.1f} -98 '
        f'Q{off * 0.7:.1f} -58 {-86 + off * 0.3:.1f} -98 L{-78 + off * 0.3:.1f} -122 L{-92 + off * 0.2:.1f} -146 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    )
    # Heart-shaped bare face mask (classic Hanuman / Vanara anatomy)
    mx = off * 0.85
    p.append(
        f'<path d="M{mx - 54:.1f} -176 C{mx - 54:.1f} -218 {mx - 12:.1f} -224 {mx:.1f} -204 '
        f'C{mx + 12:.1f} -224 {mx + 54:.1f} -218 {mx + 54:.1f} -176 '
        f'C{mx + 58:.1f} -124 {mx + 44:.1f} -78 {mx:.1f} {-70 + jaw * 0.3:.1f} '
        f'C{mx - 44:.1f} -78 {mx - 58:.1f} -124 {mx - 54:.1f} -176 Z" '
        f'fill="{sp["face_mid"]}" stroke="{INK}" stroke-width="4.5"/>'
    )
    # Rounded prognathous muzzle & nostrils with fierce snout lift
    p.append(
        f'<ellipse cx="{mx:.1f}" cy="{-106 + snout_lift * 0.65:.1f}" rx="42" ry="{30 + jaw * 0.25:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
        f'<ellipse cx="{mx - 10:.1f}" cy="{-124 + snout_lift:.1f}" rx="{4.8 * mot["nostril"]:.1f}" ry="3.5" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 10:.1f}" cy="{-124 + snout_lift:.1f}" rx="{4.8 * mot["nostril"]:.1f}" ry="3.5" fill="{INK_SOFT}"/>'
    )
    if emotion in ("fierce", "wrathful"):
        p.append(
            f'<path d="M{mx - 14:.1f} {-134 + snout_lift:.1f} Q{mx:.1f} {-138 + snout_lift:.1f} {mx + 14:.1f} {-134 + snout_lift:.1f}" '
            f'fill="none" stroke="{INK_SOFT}" stroke-width="2.8" stroke-linecap="round"/>'
        )
    # Mouth + jaw drop + fangs on fierce/wrathful
    if open_mouth:
        mh = max(10.0, jaw * 1.45)
        p.append(
            f'<path d="M{mx - 26:.1f} {-100 + snout_lift * 0.3:.1f} Q{mx:.1f} {-96 + mh * 1.35:.1f} {mx + 26:.1f} {-100 + snout_lift * 0.3:.1f} '
            f'Q{mx:.1f} {-92 + snout_lift * 0.3:.1f} {mx - 26:.1f} {-100 + snout_lift * 0.3:.1f} Z" '
            f'fill="{RUBY}" stroke="{INK}" stroke-width="4"/>'
            f'<polygon points="{mx - 20:.1f},{-98 + snout_lift * 0.3:.1f} {mx - 11:.1f},{-98 + snout_lift * 0.3:.1f} {mx - 15:.1f},{-82 + snout_lift * 0.3:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.8"/>'
            f'<polygon points="{mx + 20:.1f},{-98 + snout_lift * 0.3:.1f} {mx + 11:.1f},{-98 + snout_lift * 0.3:.1f} {mx + 15:.1f},{-82 + snout_lift * 0.3:.1f}" fill="{IVORY_HI}" stroke="{INK}" stroke-width="2.8"/>'
        )
    else:
        p.append(f'<path d="M{mx - 22:.1f} {-96 + snout_lift * 0.3:.1f} Q{mx:.1f} {-86 + snout_lift * 0.3:.1f} {mx + 22:.1f} {-96 + snout_lift * 0.3:.1f}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>')
    # Eyes
    if view == "front":
        p.append(_render_eye(-32, -172, 16, 12.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(32, -172, 16, 12.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-18, -172, 16, 12.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(42, -172, 13.5, 12, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -214, 0.95, view))
    if crown:
        p.append(_render_crown("monkey_vanara", view, u, -234, 0.96, cx=off * 0.2))
    return "".join(p)


def _head_eagle_garuda(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, float]) -> str:
    """Garuda: golden aquiline eagle head, hooked golden beak, fierce brow, feathered neck hackles."""
    p: List[str] = []
    jaw = mot["jaw_open"] * 15.0

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Feathered head dome
        p.append(
            f'<ellipse cx="0" cy="{-58 * rk:.1f}" rx="64" ry="{62 * rk:.1f}" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5.8"/>'
        )
        # Projecting hooked golden beak
        p.append(
            f'<path d="M-24 {-4 * rk:.1f} C-22 {44 * rk:.1f} -10 {78 * rk:.1f} 0 {96 * rk:.1f} '
            f'C10 {78 * rk:.1f} 22 {44 * rk:.1f} 24 {-4 * rk:.1f} Q0 {-16 * rk:.1f} -24 {-4 * rk:.1f} Z" '
            f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-32, -36, 13, 9, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(32, -36, 13, 9, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -76 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("eagle_garuda", view, u, -104 * rk, 0.88))
        return "".join(p)

    if view == "side":
        # Sleek aerodynamic raptor head + swept-back crest feathers
        p.append(
            f'<path d="M-56 -196 C-52 -248 -4 -264 44 -244 C78 -230 98 -196 102 -156 '
            f'C96 -112 68 -74 16 -68 C-28 -64 -58 -102 -56 -196 Z" '
            f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Swept crest feathers at occiput
        p.append(
            f'<path d="M-36 -234 L-96 -254 L-62 -214 L-108 -222 L-64 -184 L-96 -184 L-50 -152 Z" '
            f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        )
        # Lower mandible (opens on fierce/speaking)
        p.append(
            f'<path d="M72 -128 L134 {-126 + jaw:.1f} C116 {-106 + jaw:.1f} 84 {-102 + jaw * 0.5:.1f} 64 -108 Z" '
            f'fill="{sp["beak_shade"]}" stroke="{INK}" stroke-width="4.8"/>'
        )
        if jaw > 3.0:
            p.append(f'<path d="M74 -130 L124 {-126 + jaw * 0.3:.1f} L112 {-114 + jaw * 0.8:.1f} L72 -116 Z" fill="{RUBY}" stroke="none"/>')
        # Iconic curved hooked golden aquiline beak!
        p.append(
            f'<path d="M76 -178 C128 -180 166 -152 162 -104 C150 -122 134 -128 112 -126 '
            f'L72 -126 C70 -144 72 -162 76 -178 Z" '
            f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>'
            # Cere & nostril slit
            f'<path d="M76 -176 Q96 -174 96 -144 L74 -144 Z" fill="{sp["beak_hi"]}" stroke="{INK}" stroke-width="3.5"/>'
            f'<ellipse cx="106" cy="-154" rx="7" ry="3.8" transform="rotate(14 106 -154)" fill="{INK_SOFT}"/>'
        )
        # Fierce supraorbital raptor eye
        p.append(_render_eye(44, -182, 17, 12.5, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 66, -214, 0.85, view))
        if crown:
            p.append(_render_crown("eagle_garuda", view, u, -248, 0.88, cx=4))
        return "".join(p)

    # front and 3/4 views
    off = 16.0 if view == "3/4" else 0.0
    # Swept temple crest plumes
    for sd in (-1, 1):
        sc = 0.80 if (view == "3/4" and sd == 1) else 1.0
        px = sd * 62 * sc + off * 0.2
        p.append(
            f'<path d="M{px:.1f} -206 L{px + sd * 44 * sc:.1f} -232 L{px + sd * 24 * sc:.1f} -186 '
            f'L{px + sd * 48 * sc:.1f} -184 L{px + sd * 14 * sc:.1f} -152 Z" '
            f'fill="url(#{u}_mane)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        )
    # Feathered aquiline head
    p.append(
        f'<path d="M{-70 + off * 0.2:.1f} -186 C{-70 + off * 0.2:.1f} -248 -32 -266 {off * 0.2:.1f} -264 '
        f'C{32 + off * 0.2:.1f} -266 {70 + off * 0.2:.1f} -248 {70 + off * 0.2:.1f} -186 '
        f'C{72 + off * 0.4:.1f} -124 {52 + off * 0.6:.1f} -76 {off * 0.8:.1f} -72 '
        f'C{-52 + off * 0.5:.1f} -76 {-72 + off * 0.3:.1f} -124 {-70 + off * 0.2:.1f} -186 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Hooked golden beak (foreshortened in front, projecting in 3/4)
    mx = off * 1.15
    if jaw > 2.5:
        p.append(
            f'<path d="M{mx - 20:.1f} -112 L{mx:.1f} {-82 + jaw:.1f} L{mx + 20:.1f} -112 Z" '
            f'fill="{sp["beak_shade"]}" stroke="{INK}" stroke-width="4.2"/>'
        )
    p.append(
        f'<path d="M{mx - 26:.1f} -152 Q{mx:.1f} -170 {mx + 26:.1f} -152 '
        f'C{mx + 30:.1f} -122 {mx + 14:.1f} -94 {mx + off * 0.35:.1f} -74 '
        f'C{mx - 14:.1f} -94 {mx - 30:.1f} -122 {mx - 26:.1f} -152 Z" '
        f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<ellipse cx="{mx - 10:.1f}" cy="-142" rx="4.5" ry="3" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 10:.1f}" cy="-142" rx="4.5" ry="3" fill="{INK_SOFT}"/>'
    )
    # Fierce raptor eyes
    if view == "front":
        p.append(_render_eye(-38, -178, 16, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(38, -178, 16, 11.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-22, -178, 16, 11.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(48, -178, 13.5, 11, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -214, 0.9, view))
    if crown:
        p.append(_render_crown("eagle_garuda", view, u, -252, 0.90, cx=off * 0.25))
    return "".join(p)


def _head_buffalo_mahisha(view: str, emotion: str, crown: bool, tilak: bool, sp: Dict[str, Any], u: str, mot: Dict[str, float]) -> str:
    """Mahishasura: broad muscular buffalo/bull head, sweeping ribbed horns, gold nose ring."""
    p: List[str] = []
    et = mot["ear_twitch"]
    jaw = mot["jaw_open"] * 13.0

    if view in ("high_angle_40", "birdseye_60"):
        rk = 0.76 if view == "high_angle_40" else 0.56
        # Massive sweeping curved buffalo horns
        for sd in (-1, 1):
            p.append(
                f'<path d="M{sd * 36} {-106 * rk:.1f} C{sd * 116} {-128 * rk:.1f} {sd * 164} {-54 * rk:.1f} '
                f'{sd * 132} {18 * rk:.1f} C{sd * 124} {-26 * rk:.1f} {sd * 92} {-74 * rk:.1f} {sd * 36} {-72 * rk:.1f} Z" '
                f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.8"/>'
            )
        p.append(
            f'<path d="M-66 {-96 * rk:.1f} C-72 {-32 * rk:.1f} -50 {40 * rk:.1f} -36 {76 * rk:.1f} '
            f'Q0 {92 * rk:.1f} 36 {76 * rk:.1f} C50 {40 * rk:.1f} 72 {-32 * rk:.1f} 66 {-96 * rk:.1f} '
            f'Q0 {-136 * rk:.1f} -66 {-96 * rk:.1f} Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="0" cy="{68 * rk:.1f}" rx="34" ry="{18 * rk + 4:.1f}" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
            f'<circle cx="0" cy="{84 * rk:.1f}" r="14" fill="none" stroke="url(#{u}_gold)" stroke-width="6"/>'
        )
        if view == "high_angle_40":
            p.append(_render_eye(-34, -26, 13, 9.5, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
            p.append(_render_eye(34, -26, 13, 9.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 0, -68 * rk, 0.85, view))
        if crown:
            p.append(_render_crown("buffalo_mahisha", view, u, -106 * rk, 0.92))
        return "".join(p)

    if view == "side":
        # Far horn
        p.append(
            f'<path d="M-4 -244 C-46 -294 -106 -312 -134 -264 C-92 -276 -52 -258 -18 -220 Z" '
            f'fill="{sp["horn_shade"]}" stroke="{INK}" stroke-width="5.5"/>'
        )
        # Broad heavy buffalo head in profile
        p.append(
            f'<path d="M-68 -188 C-64 -250 -10 -266 44 -238 C82 -218 112 -172 138 -126 '
            f'C152 -102 146 -64 118 -56 C86 -48 48 -56 16 -64 '
            f'C-34 -76 -70 -116 -68 -188 Z" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
        )
        # Broad flat muzzle + nostril + gleaming gold nose ring
        p.append(
            f'<path d="M108 -124 C146 -112 152 -70 124 -58 C100 -60 94 -90 108 -124 Z" '
            f'fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="4.5"/>'
            f'<ellipse cx="126" cy="-94" rx="{8.5 * mot["nostril"]:.1f}" ry="5.5" transform="rotate(-18 126 -94)" fill="{INK_SOFT}"/>'
            f'<circle cx="136" cy="-64" r="16" fill="none" stroke="url(#{u}_gold)" stroke-width="6.5"/>'
            f'<circle cx="136" cy="-64" r="16" fill="none" stroke="{INK}" stroke-width="2"/>'
        )
        if jaw > 2.5:
            p.append(f'<path d="M88 -66 L124 {-62 + jaw:.1f} Q112 {-48 + jaw:.1f} 82 -56 Z" fill="{RUBY}" stroke="{INK}" stroke-width="3.8"/>')
        p.append(_render_eye(44, -174, 17, 12.5, sp["eye_iris"], emotion, mot, "round", 1, True, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        # Near sweeping ribbed buffalo horn
        p.append(
            f'<path d="M-12 -242 C-58 -314 -138 -318 -164 -248 C-170 -226 -152 -208 -134 -222 '
            f'C-118 -260 -78 -270 -36 -238 C-22 -226 -14 -216 -10 -212 Z" '
            f'fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.8"/>'
        )
        # Rib markings
        for rx0, ry0, rx1, ry1 in [(-46, -264, -32, -238), (-78, -284, -66, -254), (-112, -284, -100, -254)]:
            p.append(f'<path d="M{rx0} {ry0} L{rx1} {ry1}" stroke="{sp["horn_shade"]}" stroke-width="4.2" stroke-linecap="round"/>')
        # Broad bovine ear
        p.append(
            f'<path d="M-28 -184 C-74 -192 -106 -170 -108 -148 C-78 -140 -46 -150 -26 -166 Z" '
            f'transform="rotate({et:.1f} -28 -184)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
        )
        if tilak:
            p.append(_render_tilak(sp["tilak_style"], 64, -206, 0.85, view))
        if crown:
            p.append(_render_crown("buffalo_mahisha", view, u, -248, 0.90, cx=8))
        return "".join(p)

    # front and 3/4 views
    off = 14.0 if view == "3/4" else 0.0
    # Massive outward-sweeping curved ribbed buffalo horns
    for sd in (-1, 1):
        sc = 0.84 if (view == "3/4" and sd == 1) else 1.0
        hx0 = sd * 44 * sc + off * 0.25
        p.append(
            f'<path d="M{hx0:.1f} -232 C{hx0 + sd * 78 * sc:.1f} -252 {hx0 + sd * 138 * sc:.1f} -294 '
            f'{hx0 + sd * 124 * sc:.1f} -348 C{hx0 + sd * 102 * sc:.1f} -306 {hx0 + sd * 62 * sc:.1f} -278 '
            f'{hx0:.1f} -264 Z" fill="url(#{u}_horn)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        )
        for k in (0.3, 0.55, 0.78):
            rx = hx0 + sd * (34 + 78 * k) * sc
            ry = -254 - 44 * (k ** 1.4)
            p.append(f'<path d="M{rx:.1f} {ry - 12:.1f} L{rx - sd * 8:.1f} {ry + 12:.1f}" stroke="{sp["horn_shade"]}" stroke-width="4" stroke-linecap="round"/>')
        # Broad bovine ears below horns
        ex = sd * 74 * sc + off * 0.25
        p.append(
            f'<path d="M{ex:.1f} -192 C{ex + sd * 52 * sc:.1f} -198 {ex + sd * 74 * sc:.1f} -170 {ex + sd * 64 * sc:.1f} -150 '
            f'C{ex + sd * 36 * sc:.1f} -146 {ex + sd * 12 * sc:.1f} -160 {ex:.1f} -174 Z" '
            f'transform="rotate({sd * et:.1f} {ex:.1f} -182)" fill="url(#{u}_coat)" stroke="{INK}" stroke-width="5"/>'
        )
    # Broad muscular buffalo head
    p.append(
        f'<path d="M{-82 + off * 0.2:.1f} -190 C{-84 + off * 0.2:.1f} -252 -42 -268 {off * 0.2:.1f} -266 '
        f'C{42 + off * 0.2:.1f} -268 {84 + off * 0.2:.1f} -252 {82 + off * 0.2:.1f} -190 '
        f'C{84 + off * 0.4:.1f} -122 {62 + off * 0.7:.1f} -74 {42 + off * 0.95:.1f} -56 '
        f'Q{off * 1.05:.1f} {-40 + jaw * 0.4:.1f} {-42 + off * 0.85:.1f} -56 '
        f'C{-62 + off * 0.6:.1f} -74 {-84 + off * 0.3:.1f} -122 {-82 + off * 0.2:.1f} -190 Z" '
        f'fill="url(#{u}_coat)" stroke="{INK}" stroke-width="6"/>'
    )
    # Contoured broad bull muzzle + nostrils + gleaming gold nose ring
    mx = off * 1.05
    p.append(
        f'<ellipse cx="{mx:.1f}" cy="-82" rx="44" ry="26" fill="{sp["muzzle"]}" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="{mx - 18:.1f}" cy="-86" rx="{7.5 * mot["nostril"]:.1f}" ry="5.5" transform="rotate(18 {mx - 18:.1f} -86)" fill="{INK_SOFT}"/>'
        f'<ellipse cx="{mx + 18:.1f}" cy="-86" rx="{7.5 * mot["nostril"]:.1f}" ry="5.5" transform="rotate(-18 {mx + 18:.1f} -86)" fill="{INK_SOFT}"/>'
    )
    if jaw > 2.5:
        p.append(f'<ellipse cx="{mx:.1f}" cy="{-58 + jaw * 0.35:.1f}" rx="20" ry="{min(12.0, jaw * 0.65):.1f}" fill="{RUBY}" stroke="{INK}" stroke-width="3.8"/>')
    # Gold nose ring
    p.append(
        f'<circle cx="{mx:.1f}" cy="-54" r="18" fill="none" stroke="url(#{u}_gold)" stroke-width="7"/>'
        f'<circle cx="{mx:.1f}" cy="-54" r="18" fill="none" stroke="{INK}" stroke-width="2.2"/>'
    )
    # Fierce eyes
    if view == "front":
        p.append(_render_eye(-42, -172, 16, 12, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(42, -172, 16, 12, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
    else:
        p.append(_render_eye(-24, -172, 16, 12, sp["eye_iris"], emotion, mot, "round", -1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))
        p.append(_render_eye(50, -172, 13.5, 11.5, sp["eye_iris"], emotion, mot, "round", 1, u=u, lid_col=sp.get("face_mid", sp["coat_mid"])))

    if tilak:
        p.append(_render_tilak(sp["tilak_style"], off * 0.55, -214, 0.9, view))
    if crown:
        p.append(_render_crown("buffalo_mahisha", view, u, -252, 0.94, cx=off * 0.25))
    return "".join(p)


_SPECIES_RENDERERS = {
    "goat_daksha": _head_goat_daksha,
    "elephant_ganesha": _head_elephant_ganesha,
    "lion_narasimha": _head_lion_narasimha,
    "boar_varaha": _head_boar_varaha,
    "horse_hayagriva": _head_horse_hayagriva,
    "monkey_vanara": _head_monkey_vanara,
    "eagle_garuda": _head_eagle_garuda,
    "buffalo_mahisha": _head_buffalo_mahisha,
}


# =============================================================================
# PUBLIC API 1: render_animal_head_svg
# =============================================================================

def render_animal_head_svg(
    species: str = "goat_daksha",
    view: str = "3/4",
    facing: int = 1,
    emotion: str = "serene",
    crown: bool = True,
    tilak: bool = True,
    phase: float = 0.5,
    scale: float = 1.0,
    uid: Optional[str] = None,
    blink: Optional[float] = None,
    gaze: Optional[Tuple[float, float]] = None,
    brow_dy: Optional[float] = None,
    lid: Optional[float] = None,
    mouth_open: Optional[float] = None,
    viseme: Optional[str] = None,
) -> str:
    """Render a sculpted mythological animal head <g> anchored at neck-base origin (0, 0).

    Parameters
    ----------
    species : str
        One of the 8 keys in ANIMAL_HEAD_SPECIES.
    view : str
        One of 'front', '3/4', 'side', 'high_angle_40', 'birdseye_60'.
    facing : int
        +1 faces right (default), -1 mirrors horizontally to face left.
    emotion : str
        One of 'serene', 'fierce', 'wrathful', 'compassionate', 'speaking'.
    crown : bool
        Render flush-seated royal/divine crown or diadem.
    tilak : bool
        Render sacred forehead mark (tripundra, urdhva-pundra, sindoor, or war mark).
    phase : float
        Animation cycle 0.0..1.0 driving blink, ear twitch, nostril/jaw/trunk/mane micro-motion.
    scale : float
        Uniform scale multiplier around the (0, 0) neck-base origin.
    uid : Optional[str]
        Unique SVG gradient ID prefix (auto-generated if omitted).

    Returns
    -------
    str
        Self-contained SVG <g> fragment anchored cleanly at (0, 0).
    """
    sp_key = _norm_species(species)
    vw = _norm_view(view)
    emo = _norm_emotion(emotion)
    sc = _fin(scale, 1.0, 0.1, 10.0)
    fac = -1 if _fin(facing, 1.0) < 0 else 1
    ph = _fin(phase, 0.5, 0.0, 1.0)
    u = re.sub(r"[^a-zA-Z0-9_]", "_", str(uid)) if uid else f"ah_{uuid.uuid4().hex[:8]}"

    sp = ANIMAL_HEAD_SPECIES[sp_key]
    mot = _motion_state(
        emo,
        ph,
        species=sp_key,
        blink=blink,
        gaze=gaze,
        brow_dy=brow_dy,
        lid=lid,
        mouth_open=mouth_open,
        viseme=viseme,
    )
    defs = _defs_for_species(u, sp)
    collar = _render_neck_collar_fusion(sp_key, vw, sp, u, mot)
    head_fn = _SPECIES_RENDERERS[sp_key]
    head_body = head_fn(vw, emo, bool(crown), bool(tilak), sp, u, mot)

    sx = sc * (fac if vw != "front" else 1)
    sy = sc
    return (
        f'<g id="{u}_animal_head" class="animal-head-{sp_key}" '
        f'transform="scale({sx:.4f} {sy:.4f})" stroke-linecap="round" stroke-linejoin="round">'
        f'{defs}{collar}{head_body}</g>'
    )


# =============================================================================
# PUBLIC API 2: attach_animal_head_to_figure
# =============================================================================

_HUMAN_HEAD_LAYERS = ("backhair", "locks", "ears", "head", "head_fx", "hair", "face", "headwear")


def attach_animal_head_to_figure(
    fig: Any,
    species: str = "goat_daksha",
    emotion: str = "serene",
    crown: bool = True,
    tilak: bool = True,
    phase: float = 0.5,
    uid: Optional[str] = None,
    blink: Optional[float] = None,
    gaze: Optional[Tuple[float, float]] = None,
    brow_dy: Optional[float] = None,
    lid: Optional[float] = None,
    mouth_open: Optional[float] = None,
    viseme: Optional[str] = None,
) -> Any:
    """Attach a realistic, anatomically fused animal head onto ANY crayon_human.Figure.

    Replaces the figure's human head/hair/ears/headwear cleanly and anchors the
    animal head at the exact neck-base origin across ALL 5 views:
    front, 3/4, side, high_angle_40, and birdseye_60.

    Returns the mutated/wrapped `fig` for convenient chaining.
    """
    sp_key = _norm_species(species)
    emo = _norm_emotion(emotion)
    ph = _fin(phase, 0.5, 0.0, 1.0)
    base_uid = uid or f"{getattr(fig, 'uid', 'fig')}_{sp_key}"

    # Determine figure view & facing
    raw_view = getattr(fig, "_raw_view", None) or getattr(fig, "view", "front")
    vw = _norm_view(raw_view)
    fac = -1 if _fin(getattr(fig, "facing", 1), 1.0) < 0 else 1
    hs = _fin(getattr(fig, "hs", 1.0), 1.0, 0.4, 2.5)
    head_tilt = _fin(getattr(fig, "head_tilt", 0.0), 0.0, -45.0, 45.0)
    head_nod = _fin(getattr(fig, "head_nod_dy", 0.0), 0.0, -40.0, 40.0)

    # Pull facial_acting_director channels from fig whenever not explicitly passed
    eff_blink = blink if blink is not None else getattr(fig, "blink", None)
    eff_gaze = gaze if gaze is not None else getattr(fig, "gaze", None)
    eff_brow_dy = brow_dy if brow_dy is not None else getattr(fig, "brow_dy", None)
    eff_lid = lid if lid is not None else getattr(fig, "lid", None)
    eff_mouth_open = mouth_open if mouth_open is not None else getattr(fig, "mouth_open", None)
    eff_viseme = viseme if viseme is not None else getattr(fig, "viseme", None)

    # Clear human head layers so zero human hair/ears/face bleed through
    layers = getattr(fig, "layers", None)
    if isinstance(layers, dict):
        for lk in _HUMAN_HEAD_LAYERS:
            if lk in layers:
                layers[lk] = []

        # Exact neck-base anchor in crayon_human canonical coordinates (540-centered)
        # Tuned so animal cranium & collar ruff fuse seamlessly onto human trapezius
        if vw == "side":
            nx, ny = (520.0 if fac > 0 else 560.0), 918.0 + head_nod
            head_sc = 1.14 * hs
        elif vw == "3/4":
            nx, ny = (538.0 if fac > 0 else 542.0), 918.0 + head_nod
            head_sc = 1.16 * hs
        else:
            nx, ny = 540.0, 918.0 + head_nod
            head_sc = 1.16 * hs

        # Store standard head fragment in fig.layers["head"]
        head_view = vw if vw in ("front", "3/4", "side") else "front"
        frag = render_animal_head_svg(
            species=sp_key,
            view=head_view,
            facing=fac,
            emotion=emo,
            crown=crown,
            tilak=tilak,
            phase=ph,
            scale=head_sc,
            uid=f"{base_uid}_{head_view.replace('/', '_')}",
            blink=eff_blink,
            gaze=eff_gaze,
            brow_dy=eff_brow_dy,
            lid=eff_lid,
            mouth_open=eff_mouth_open,
            viseme=eff_viseme,
        )
        rot_str = f" rotate({head_tilt:.2f})" if abs(head_tilt) > 0.05 else ""
        layers["head"] = [f'<g transform="translate({nx:.1f} {ny:.1f}){rot_str}">{frag}</g>']

    # Also store attachment metadata and wrap fig.svg() so high_angle_40 / birdseye_60
    # render the birdseye human torso with the foreshortened animal head fused cleanly!
    fig._animal_head_cfg = {
        "species": sp_key,
        "emotion": emo,
        "crown": bool(crown),
        "tilak": bool(tilak),
        "phase": ph,
        "uid": base_uid,
        "blink": eff_blink,
        "gaze": eff_gaze,
        "brow_dy": eff_brow_dy,
        "lid": eff_lid,
        "mouth_open": eff_mouth_open,
        "viseme": eff_viseme,
    }

    orig_svg = getattr(fig, "_orig_svg_before_animal_head", None) or fig.svg
    fig._orig_svg_before_animal_head = orig_svg

    def _wrapped_svg(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None) -> str:
        eff_view = view if view is not None else getattr(fig, "_raw_view", getattr(fig, "view", "front"))
        eff_pitch = camera_pitch_deg if camera_pitch_deg is not None else getattr(fig, "camera_pitch_deg", None)
        if bpc.is_birdseye_view(eff_view, eff_pitch):
            pitch = bpc.pitch_for_view(view=eff_view, camera_pitch_deg=eff_pitch, default=60.0)
            be_vw = "high_angle_40" if pitch < 50.0 else "birdseye_60"
            body_svg = orig_svg(view=eff_view, camera_pitch_deg=eff_pitch)

            # Compute exact projected neck-base coordinates using bpc.PitchCamera matching crayon_human
            seated = getattr(fig, "pose", "stand") in ("dhyana", "sit", "kneel", "padmasana")
            ground_cy = 1480.0 if seated else 1850.0
            cam = bpc.PitchCamera(pitch_deg=pitch, facing=fac, cx=540.0, cy=ground_cy, scale=6.0)
            neck_z = 128.0 if seated else 162.0
            head_z = 152.0 if seated else 188.0
            nk_x, nk_y = cam.project(0.0, 2.0, neck_z)
            be_sc = 1.08 * hs * cam.persp(head_z)

            be_head = render_animal_head_svg(
                species=sp_key,
                view=be_vw,
                facing=fac,
                emotion=emo,
                crown=crown,
                tilak=tilak,
                phase=ph,
                scale=be_sc,
                uid=f"{base_uid}_{be_vw}",
                blink=eff_blink,
                gaze=eff_gaze,
                brow_dy=eff_brow_dy,
                lid=eff_lid,
                mouth_open=eff_mouth_open,
                viseme=eff_viseme,
            )
            # Inject the birdseye animal head inside the figure's outer transform <g> before closing </g>
            overlay = f'<g transform="translate({nk_x:.1f} {nk_y:.1f})">{be_head}</g>'
            idx = body_svg.rfind("</g>")
            if idx != -1:
                return body_svg[:idx] + overlay + body_svg[idx:]
            return body_svg + overlay

        return orig_svg(view=view, camera_pitch_deg=camera_pitch_deg)

    fig.svg = _wrapped_svg
    return fig


# =============================================================================
# PUBLIC API 3: animal_headed_human_frame
# =============================================================================

_ATTIRE_PRESETS: Dict[str, Dict[str, Any]] = {
    "royal_king": {
        "skin": "wheat",
        "lower": "dhoti",
        "lower_color": "#c84632",
        "upper": "angavastra",
        "upper_color": "#e5b44c",
        "trim": "#e2b244",
        "jewelry": ("necklace", "earrings", "armlets", "bangles"),
        "build": 1.08,
        "muscle": 0.25,
    },
    "vishnu_divine": {
        "skin": "golden",
        "lower": "dhoti",
        "lower_color": "#e8b43c",
        "upper": "angavastra",
        "upper_color": "#d65a38",
        "trim": "#f0c85c",
        "jewelry": ("necklace", "armlets", "bangles"),
        "build": 1.12,
        "muscle": 0.45,
    },
    "ganesha_royal": {
        "skin": "warm_peach",
        "lower": "dhoti",
        "lower_color": "#e6a832",
        "upper": "angavastra",
        "upper_color": "#c84434",
        "trim": "#f0c658",
        "jewelry": ("necklace", "armlets", "bangles"),
        "build": 1.18,
        "belly_roundness": 0.62,
        "muscle": 0.1,
    },
    "vanara_hero": {
        "skin": "tan",
        "lower": "dhoti",
        "lower_color": "#d85a2a",
        "upper": None,
        "upper_color": None,
        "trim": "#e4b248",
        "jewelry": ("necklace", "armlets", "bangles"),
        "build": 1.16,
        "muscle": 0.72,
    },
    "garuda_winged": {
        "skin": "golden",
        "lower": "dhoti",
        "lower_color": "#c84430",
        "upper": "angavastra",
        "upper_color": "#f0c858",
        "trim": "#e6b446",
        "jewelry": ("necklace", "armlets", "bangles"),
        "build": 1.06,
        "muscle": 0.45,
    },
    "asura_warrior": {
        "skin": "dusky",
        "lower": "dhoti",
        "lower_color": "#4c3242",
        "upper": None,
        "upper_color": None,
        "armour": "bronze_kavacha",
        "trim": "#d89c3c",
        "jewelry": ("necklace", "armlets", "bangles"),
        "build": 1.24,
        "muscle": 0.80,
    },
    "shiva_devotee": {
        "skin": "fair",
        "lower": "dhoti",
        "lower_color": "#d67a32",
        "upper": "angavastra",
        "upper_color": "#f2e6cf",
        "trim": "#d8a846",
        "jewelry": ("necklace", "armlets"),
        "build": 1.05,
        "muscle": 0.25,
    },
    "forest_sage": {
        "skin": "wheat",
        "lower": "dhoti",
        "lower_color": "#c97438",
        "upper": "angavastra",
        "upper_color": "#dfb06a",
        "trim": "#c69244",
        "jewelry": ("necklace",),
        "build": 0.96,
        "muscle": 0.1,
    },
}


def _garuda_wings_backdrop(cx: float, cy: float, sc: float, view: str, phase: float, u: str) -> str:
    """Warm golden-saffron divine wings behind Garuda's human shoulders."""
    flap = math.sin(2.0 * math.pi * _fin(phase, 0.5, 0.0, 1.0)) * 7.0
    if view == "side":
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f}) rotate({flap:.1f})">'
            f'<path d="M-24 -28 C-164 -156 -272 -136 -312 -32 C-246 -22 -218 6 -258 34 '
            f'C-194 46 -156 70 -184 96 C-118 86 -66 56 -16 14 Z" '
            f'fill="#d69434" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M-28 -14 C-138 -114 -218 -96 -248 -24 C-194 -12 -152 24 -24 6 Z" '
            f'fill="#ecc062" stroke="{INK}" stroke-width="4.5"/>'
            f'</g>'
        )
    parts = []
    for sd in (-1, 1):
        parts.append(
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sd * sc:.3f} {sc:.3f}) rotate({flap:.1f})">'
            f'<path d="M32 -24 C154 -148 264 -128 302 -26 C238 -18 212 10 248 38 '
            f'C188 48 148 72 174 96 C112 86 64 54 24 12 Z" '
            f'fill="#d69434" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M36 -10 C132 -106 208 -88 238 -20 C186 -10 144 22 32 6 Z" '
            f'fill="#ecc062" stroke="{INK}" stroke-width="4.5"/>'
            f'</g>'
        )
    return "".join(parts)


def animal_headed_human_frame(
    species: str = "goat_daksha",
    view: str = "3/4",
    emotion: str = "serene",
    phase: float = 0.5,
    body_attire: str = "royal_king",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone SVG frame of an animal-headed deity/human figure.

    Supports all 8 species, all 5 angles, all 5 emotions, and warm Shin-chan crayon finish.
    """
    sp_key = _norm_species(species)
    vw = _norm_view(view)
    emo = _norm_emotion(emotion)
    ph = _fin(phase, 0.5, 0.0, 1.0)
    w = int(_fin(width, 1280, 160, 4096))
    h = int(_fin(height, 720, 120, 4096))
    u = re.sub(r"[^a-zA-Z0-9_]", "_", str(uid)) if uid else f"ahf_{uuid.uuid4().hex[:8]}"

    att = _ATTIRE_PRESETS.get(body_attire, _ATTIRE_PRESETS["royal_king"])
    skin_map = {
        "wheat": "fair",
        "warm_peach": "fair",
        "golden": "tan",
        "dusky": "brown",
        "asura_umber": "dark",
    }
    raw_skin = att.get("skin", "tan")
    skin_key = skin_map.get(raw_skin, raw_skin)
    if skin_key not in crayon_human.SKINS:
        skin_key = "tan"

    # Build crayon_human.Figure with clean body attire (no human hair/headwear)
    fig_kwargs: Dict[str, Any] = {
        "uid": f"{u}_fig",
        "gender": "male",
        "pose": "stand",
        "skin": skin_key,
        "hair": "baldhead",
        "lower": att.get("lower", "dhoti"),
        "lower_color": att.get("lower_color", "#c84632"),
        "upper": att.get("upper"),
        "upper_color": att.get("upper_color"),
        "trim": att.get("trim", "#e2b244"),
        "jewelry": att.get("jewelry", ("necklace", "armlets", "bangles")),
        "build": att.get("build", 1.08),
        "muscle": att.get("muscle", 0.3),
        "belly_roundness": att.get("belly_roundness", 0.0),
        "view": vw,
        "facing": 1,
        "halo": False,
        "cloth_sway": math.sin(2.0 * math.pi * ph) * 6.0,
        "jewel_sway": math.sin(2.0 * math.pi * ph + 0.5) * 4.0,
    }
    fig = crayon_human.Figure(**fig_kwargs)

    # Scale & place figure heroically inside the frame with clean crown headroom & clear upper-body detail
    fig_scale = min(w / 1280.0, h / 720.0) * (0.64 if vw not in ("high_angle_40", "birdseye_60") else 0.54)
    cx = w * 0.50
    cy = h * (0.37 if vw not in ("high_angle_40", "birdseye_60") else 0.44)
    fig.place(cx, cy, scale=fig_scale)

    attach_animal_head_to_figure(
        fig,
        species=sp_key,
        emotion=emo,
        crown=True,
        tilak=True,
        phase=ph,
        uid=f"{u}_ah",
    )

    wings = ""
    if sp_key == "eagle_garuda" and vw in ("front", "3/4", "side"):
        # Anchor wings cleanly behind the human scapulae / upper back
        wings = _garuda_wings_backdrop(cx, cy + 255 * fig_scale, fig_scale * 1.48, vw, ph, u)

    # Warm parchment radial glow + grounded floor shadow
    bg_layer = (
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f'<radialGradient id="{u}_bg_glow" cx="50%" cy="42%" r="62%">'
        f'<stop offset="0%" stop-color="#fbf3e2" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="#dfcca8" stop-opacity="0.48"/></radialGradient>'
        f'<rect width="{w}" height="{h}" fill="url(#{u}_bg_glow)"/>'
        f'<ellipse cx="{cx:.1f}" cy="{h * 0.89:.1f}" rx="{165 * fig_scale / 0.44:.1f}" '
        f'ry="{24 * fig_scale / 0.44:.1f}" fill="#9e8264" fill-opacity="0.28"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>{crayon_human.DEFS}</defs>'
        f'{bg_layer}{wings}{fig.svg()}</svg>'
    )
