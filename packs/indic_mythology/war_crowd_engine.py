"""
war_crowd_engine.py — 2.5D Shin-chan Warm-Crayon Animated War Chariots (Ratha)
& Layered Indian Mythology Army Crowds (Kit v20.0.0 Epic War Studio).

All colors are strictly locked to the warm grainy crayon palette (warm indigo-plum
inks, aged parchment highlights, temple gold, saffron, vermilion, terracotta,
antique bronze, and atmospheric sepia-indigo depth haze). Every SVG <defs> ID
is strictly prefixed with `uid`.
"""

from __future__ import annotations

import itertools
import math
import re
import zlib
from typing import Any, Dict, List, Optional, Tuple

import birdseye_projection_core as bpc

CHARIOT_FACTIONS: Tuple[str, ...] = (
    "pandava_gold",
    "kaurava_crimson",
    "rama_saffron",
    "asura_bronze",
)

ARMY_FACTIONS: Tuple[str, ...] = (
    "deva",
    "asura",
    "vanara",
    "pandava",
    "kshatriya",
)

# Strict dust scale ceiling so galloping horse legs, fetlocks, hooves, and gilded wheels stay 100% crisp
MAX_DUST_SCALE: float = 0.65

# ---------------------------------------------------------------------------
# Directorial & Production Usage Notes
# ---------------------------------------------------------------------------
USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Kurukshetra, Lanka, and Devasura epic chariot duels where opposing 4-horse war rathas charge across a dusty battlefield.",
        "Multi-view 4-horse war chariot hero shots via draw_war_chariot_ratha(..., view='side'|'3/4'|'front') with MAX_DUST_SCALE=0.65 restrained hoof/wheel dust keeping legs and gilded wheels 100% crisp, 4-quadrant staggered gallop suspension, shoulder/knee/hock/fetlock joint articulation, flared nostrils with warm breath wisps, layered jeweled kalgi crests, billowing mane/tail secondary lag, hand-locked split golden reins, rotational wheel spoke-blur streaks, carved 8-petal lotus hubs, and fluttering multi-wave sacred dhwaja war banners.",
        "Wide establishing shots requiring layered 2.5D background army silhouettes, atmospherically separated mid-ground marching/leaping ranks with exclude_center_ratio corridor overhang clearance (preventing mid-rank spears/pennants from tangling behind horse heads or hero charioteers), and foreground hero chariots.",
        "Mid-air divine arrow-clash beats where archers fire from bow-anchored positions inside moving chariots.",
        "Showcasing faction-specific ratha heraldry (Hanuman Kapi-dhwaja, Garuda Garuda-dhwaja, Kaurava Naga-dhwaja, Asura Serpent-dhwaja, or custom banner_emblem override).",
        "Elevated Pushpaka-style aerial-3/4 and true bird's-eye Kurukshetra/Devasura epic battlefield overviews via aerial_battlefield_frame() showing opposing formations, 4-horse war chariots, sweeping wheel-tracks, ochre dust clouds, banners, and arcing golden arrow volleys.",
        "True bird's-eye / top-down 4-horse war chariot convoys and marching infantry/elephant columns via draw_war_chariot_ratha(..., view='birdseye'|'top_down'), draw_army_crowd_layer(..., view='birdseye'|'top_down'), and birdseye_chariot_convoy_frame() with fluttering dorsal manes, golden lotus chariot roofs, trailing swallowtail dhvaja flags, curving twin wheel-rut dust tracks, and soft directional cast shadows.",
        "Unified pitch-continuous overhead 4-horse war chariots and depth-sorted army formations via draw_war_chariot_ratha(..., view='high_angle_40'|'birdseye_60', camera_pitch_deg=...) and draw_army_crowd_layer(..., view='high_angle_40'|'birdseye_60', camera_pitch_deg=...) powered by birdseye_projection_core (PitchCamera + project_altitude_shadow) with foreshortened temple-carved canopies, fluttering dhvaja banners, 4 staggered galloping dorsal warhorses with taut golden reins, oval wheel-track dust ribbons, and altitude/ground shadows.",
        "Deeply customisable Chaturanga Indian epic war crowds via CrowdConfig, CROWD_PRESETS (kurukshetra_pandava, kurukshetra_kaurava, lanka_vanara, lanka_rakshasa, deva_celestial, asura_horde, matsya_jade, kalinga_elephants), list_crowd_presets(), and build_custom_war_crowd(...) with full unit-ratio control (infantry/archer/cavalry/elephant/chariot), 6 tactical Vyuha formations (charge, phalanx, wedge, crescent, chakravyuha, skirmish), 7 heraldic banner emblems (sun, hanuman, palm, serpent, trishula, lotus, bull), 4 armor tiers (light, royal, celestial, asura), 5 weapon mixes, deterministic seed, and layered atmospheric depth across side, 3/4, high_angle_40, and birdseye_60.",
    ],
    "avoid_when": [
        "Intimate close-up dialogue or subtle facial emotion beats (use emotion_morph.py or human_face_control.py instead).",
        "Aerial celestial chariot flight above clouds without ground contact (use pushpaka_vimana_fx.py or celestial_flight.py).",
        "Hand-to-hand melee or close-quarters mace/trident exchanges on foot (use fist_fight_combat.py, mace_seismic_fx.py, or trident_360_combat.py).",
    ],
    "narration_beats": [
        "Beat 1 (t=0.00-0.20, Charge Launch): Conch shells sound; the 4 staggered warhorses surge forward with rhythmic head-toss, pinned battle ears, flaring nostrils, glinting bit-rings, and crisp ground-hugging ochre hoof puffs below the fetlocks as archers draw their bows.",
        "Beat 2 (t=0.20-0.50, Arrow Release): Twin celestial arrows streak from each warrior's bow hand along converging golden-vermilion arcs while golden reins flex tautly.",
        "Beat 3 (t=0.50-0.78, Mid-Air Clash): Arrows collide mid-air with a blazing solar-amber shockwave while chariot wheels spin, manes/tails billow, and banners whip.",
        "Beat 4 (t=0.78-1.00, Follow-Through): Embers scatter across the battlefield as the rathas press forward and archers nock the next volley.",
    ],
    "recommended_views": [
        "view='side': Wide 16:9 side-profile battlefield tableau (1280x720 or 1920x1080) for opposing chariot charges and army horizons.",
        "view='3/4': Heroic 3/4 diagonal perspective showcasing all 4 staggered horses fanning across depth planes with curved lotus prow and foreshortened wheels.",
        "view='front': Dramatic head-on charging 4-horse abreast formation with symmetrical mandapa canopy and flanking wheels for high-impact entrances.",
        "view='aerial_34': Elevated Pushpaka-style high-angle 3/4 epic battlefield overview via aerial_battlefield_frame() or draw_war_chariot_ratha(..., view='aerial_34') with opposing Vyuha formations, 4-horse chariots, sweeping wheel-tracks, warm-ochre dust clouds, fluttering banners, and arcing golden arrow volleys.",
        "view='birdseye' / 'bird_eye' / 'top_down': True overhead top-down 4-horse war chariots, curving twin wheel-rut dust tracks, fluttering dorsal manes, golden Mandapa roofs, trailing swallowtail dhvaja flags, and marching infantry/elephant columns with soft directional cast shadows via draw_war_chariot_ratha(..., view='birdseye'), draw_army_crowd_layer(..., view='birdseye'), aerial_battlefield_frame(..., view='bird_eye'), and birdseye_chariot_convoy_frame().",
        "view='high_angle_40' / 'birdseye_60' (with optional continuous camera_pitch_deg=25..85): Unified birdseye_projection_core 3D-foreshortened overhead 4-horse war chariots and depth-sorted army formations (spears, shields, banners, flanking elephants) sharing ONE authoritative engine across side, 3/4, front, high_angle_40, and birdseye_60.",
        "Vertical 9:16 YouTube Shorts framing (1080x1920) with tight duel framing or stacked army-to-chariot depth layers.",
    ],
    "recommended_sfx": [
        "chariot_wheels_rumble (continuous wooden spoke creak + bronze rim roll synced to wheel rotation)",
        "horse_gallop_hooves (4-beat hoof thunder synced to staggered 4-horse stride phases and ground-contact hoof dust puffs)",
        "bowstring_twang_and_release (taut draw + crisp arrow launch at t=0.16)",
        "divine_arrow_clash_spark (golden-vermilion mid-air impact burst at t=0.50)",
        "battle_conch_shankha_and_war_drums (ambient dundubhi drums + distant army roar)",
    ],
}

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Swatches
# ---------------------------------------------------------------------------
_INK = "#2a1f45"
_INK_DEEP = "#221638"
_INK_SEPIA = "#2c1d12"
_INK_SCENERY = "#7a4e2c"
_SHADOW_AMBIENT = "#2b1e36"
_PLUM_SHADOW = "#5d4466"

_PARCHMENT = "#f4ead6"
_AGED_PARCHMENT = "#efe2c6"
_REGALIA_PAPER = "#ead9b8"
_IVORY_HI = "#faf2dc"
_WARM_CREAM = "#fff8dc"
_MORNING_HAZE = "#f6e2c0"
_VELLUM_EDGE = "#c8a666"
_FIBER_OCHRE = "#b49054"

_GOLD_BRIGHT = "#e8c05c"
_GOLD_TEMPLE = "#e0b44a"
_GOLD_RICH = "#e8b838"
_GOLD_ANTIQUE = "#c8a04a"
_GOLD_DEEP = "#9c6b1c"
_GOLD_BURNISHED = "#8c5c16"
_GOLD_GLINT = "#fff3c0"
_BRONZE = "#b9823c"
_IRON_DUSK = "#8f9ab0"
_STEEL_SLATE = "#aeb8cc"

_SAFFRON = "#e8a13a"
_MARIGOLD = "#e8a21e"
_FOLK_OCHRE = "#c8962c"
_BURNT_SIENNA = "#c98a4a"
_EMBER_ORANGE = "#e87a24"
_EMBER_VERM = "#d95c26"
_VERMILION = "#e8372f"
_CRIMSON = "#c0392b"
_KUMKUM = "#8e2a22"
_TERRACOTTA = "#c94236"
_ROYAL_INDIGO = "#2e3a6a"
_SUTALA_INDIGO = "#242454"
_SUTALA_PLUM = "#644474"
_SUTALA_EMBER = "#e59f58"

_BARK_UMBER = "#8a5a2c"
_SANDSTONE = "#c9b492"
_DARK_WOOD = "#5c3722"
_BROWN_BASE = "#b97a4e"
_BROWN_SHADE = "#8a5232"
_TAN_BASE = "#e0a878"
_TAN_SHADE = "#b3744a"
_FAIR_BASE = "#f6d3b4"
_FAIR_SHADE = "#d49a74"
_DUSK_CORAL = "#ed8b5a"
_MORNING_PEACH = "#f9d6a0"
_SOLAR_HALO = "#fffbe0"
_DIVINE_AMBER = "#ffe27a"
_FOREST_LEAF = "#4a6a4a"
_MEADOW_MOSS = "#a9c1a0"

# ---------------------------------------------------------------------------
# Faction Palettes
# ---------------------------------------------------------------------------
_CHARIOT_THEMES: Dict[str, Dict[str, str]] = {
    "pandava_gold": {
        "wood_hi": _BRONZE,
        "wood_mid": _BARK_UMBER,
        "wood_lo": _DARK_WOOD,
        "metal_hi": _GOLD_BRIGHT,
        "metal_mid": _GOLD_TEMPLE,
        "metal_lo": _GOLD_DEEP,
        "cloth_main": _SAFFRON,
        "cloth_acc": _CRIMSON,
        "flag_main": _GOLD_RICH,
        "flag_border": _CRIMSON,
        "emblem_col": _KUMKUM,
        "horse_hi": _IVORY_HI,
        "horse_mid": _AGED_PARCHMENT,
        "horse_sh": _VELLUM_EDGE,
        "mane_col": _GOLD_ANTIQUE,
        "plume_col": _CRIMSON,
        "harness_col": _GOLD_TEMPLE,
        "trapping_col": _SAFFRON,
        "emblem": "hanuman",
    },
    "kaurava_crimson": {
        "wood_hi": _BROWN_SHADE,
        "wood_mid": _DARK_WOOD,
        "wood_lo": _INK_SEPIA,
        "metal_hi": _GOLD_TEMPLE,
        "metal_mid": _GOLD_ANTIQUE,
        "metal_lo": _GOLD_BURNISHED,
        "cloth_main": _CRIMSON,
        "cloth_acc": _KUMKUM,
        "flag_main": _CRIMSON,
        "flag_border": _GOLD_TEMPLE,
        "emblem_col": _GOLD_BRIGHT,
        "horse_hi": _BROWN_BASE,
        "horse_mid": _BROWN_SHADE,
        "horse_sh": _DARK_WOOD,
        "mane_col": _INK_SEPIA,
        "plume_col": _VERMILION,
        "harness_col": _GOLD_ANTIQUE,
        "trapping_col": _KUMKUM,
        "emblem": "serpent",
    },
    "rama_saffron": {
        "wood_hi": _BURNT_SIENNA,
        "wood_mid": _BARK_UMBER,
        "wood_lo": _DARK_WOOD,
        "metal_hi": _GOLD_BRIGHT,
        "metal_mid": _GOLD_RICH,
        "metal_lo": _GOLD_DEEP,
        "cloth_main": _MARIGOLD,
        "cloth_acc": _EMBER_VERM,
        "flag_main": _EMBER_ORANGE,
        "flag_border": _GOLD_BRIGHT,
        "emblem_col": _SOLAR_HALO,
        "horse_hi": _MORNING_HAZE,
        "horse_mid": _TAN_BASE,
        "horse_sh": _TAN_SHADE,
        "mane_col": _IVORY_HI,
        "plume_col": _EMBER_ORANGE,
        "harness_col": _GOLD_BRIGHT,
        "trapping_col": _MARIGOLD,
        "emblem": "garuda",
    },
    "asura_bronze": {
        "wood_hi": _PLUM_SHADOW,
        "wood_mid": _SUTALA_PLUM,
        "wood_lo": _INK_DEEP,
        "metal_hi": _BRONZE,
        "metal_mid": _GOLD_DEEP,
        "metal_lo": _DARK_WOOD,
        "cloth_main": _SUTALA_PLUM,
        "cloth_acc": _KUMKUM,
        "flag_main": _SUTALA_PLUM,
        "flag_border": _BRONZE,
        "emblem_col": _SUTALA_EMBER,
        "horse_hi": _PLUM_SHADOW,
        "horse_mid": _INK_SEPIA,
        "horse_sh": _INK_DEEP,
        "mane_col": _KUMKUM,
        "plume_col": _TERRACOTTA,
        "harness_col": _BRONZE,
        "trapping_col": _KUMKUM,
        "emblem": "spiked",
    },
}

_CHARIOT_FACTION_ALIASES: Dict[str, str] = {
    "deva_saffron": "rama_saffron",
    "asura_obsidian": "asura_bronze",
}
_CHARIOT_THEMES["deva_saffron"] = _CHARIOT_THEMES["rama_saffron"]
_CHARIOT_THEMES["asura_obsidian"] = _CHARIOT_THEMES["asura_bronze"]

_FACTION_TO_ARMY: Dict[str, str] = {
    "pandava_gold": "pandava",
    "kaurava_crimson": "kshatriya",
    "rama_saffron": "vanara",
    "asura_bronze": "asura",
    "deva_saffron": "deva",
    "asura_obsidian": "asura",
}


# ---------------------------------------------------------------------------
# Customisable War Crowd Configuration & Presets Registry (Kit v97.0.0)
# ---------------------------------------------------------------------------
from dataclasses import dataclass, asdict

CROWD_FORMATIONS: Tuple[str, ...] = (
    "charge",
    "phalanx",
    "wedge",
    "crescent",
    "chakravyuha",
    "skirmish",
)

BANNER_EMBLEMS: Tuple[str, ...] = (
    "sun",
    "hanuman",
    "palm",
    "serpent",
    "trishula",
    "lotus",
    "bull",
)

ARMOR_TIERS: Tuple[str, ...] = (
    "light",
    "royal",
    "celestial",
    "asura",
)

WEAPON_MIXES: Tuple[str, ...] = (
    "spears",
    "bows",
    "swords",
    "maces",
    "mixed",
)


@dataclass
class CrowdConfig:
    """
    Deeply customisable Chaturanga Indian epic war-crowd configuration.
    Forgiving of None / NaN / Inf / out-of-range inputs; all custom colors
    are automatically sanitized into the warm grainy Shin-chan crayon palette.
    """
    faction: str = "pandava"
    preset: Optional[str] = None
    # Chaturanga unit composition ratios (auto-normalized safely)
    infantry_ratio: float = 0.46
    archer_ratio: float = 0.22
    cavalry_ratio: float = 0.18
    elephant_ratio: float = 0.08
    chariot_ratio: float = 0.06
    # Tactical formation style
    formation: str = "charge"
    # Visual styling & atmosphere
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    banner_color: Optional[str] = None
    banner_emblem: str = "sun"
    armor_tier: str = "royal"
    weapon_mix: str = "mixed"
    density: int = 18
    dust_level: float = 0.65
    banner_wind: float = 1.0
    arrow_volley: bool = False
    seed: int = 108

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


CROWD_PRESETS: Dict[str, Dict[str, Any]] = {
    "kurukshetra_pandava": {
        "faction": "pandava",
        "preset": "kurukshetra_pandava",
        "infantry_ratio": 0.40,
        "archer_ratio": 0.24,
        "cavalry_ratio": 0.18,
        "elephant_ratio": 0.10,
        "chariot_ratio": 0.08,
        "formation": "crescent",
        "primary_color": _SAFFRON,
        "secondary_color": _GOLD_TEMPLE,
        "banner_color": _GOLD_RICH,
        "banner_emblem": "hanuman",
        "armor_tier": "royal",
        "weapon_mix": "mixed",
        "density": 22,
        "dust_level": 0.68,
        "banner_wind": 1.15,
        "arrow_volley": True,
        "seed": 108,
    },
    "kurukshetra_kaurava": {
        "faction": "kshatriya",
        "preset": "kurukshetra_kaurava",
        "infantry_ratio": 0.42,
        "archer_ratio": 0.16,
        "cavalry_ratio": 0.18,
        "elephant_ratio": 0.16,
        "chariot_ratio": 0.08,
        "formation": "wedge",
        "primary_color": _CRIMSON,
        "secondary_color": _GOLD_ANTIQUE,
        "banner_color": _KUMKUM,
        "banner_emblem": "serpent",
        "armor_tier": "royal",
        "weapon_mix": "spears",
        "density": 24,
        "dust_level": 0.74,
        "banner_wind": 1.10,
        "arrow_volley": True,
        "seed": 209,
    },
    "lanka_vanara": {
        "faction": "vanara",
        "preset": "lanka_vanara",
        "infantry_ratio": 0.68,
        "archer_ratio": 0.18,
        "cavalry_ratio": 0.06,
        "elephant_ratio": 0.04,
        "chariot_ratio": 0.04,
        "formation": "charge",
        "primary_color": _EMBER_ORANGE,
        "secondary_color": _MARIGOLD,
        "banner_color": _SAFFRON,
        "banner_emblem": "hanuman",
        "armor_tier": "light",
        "weapon_mix": "maces",
        "density": 26,
        "dust_level": 0.78,
        "banner_wind": 1.35,
        "arrow_volley": False,
        "seed": 311,
    },
    "lanka_rakshasa": {
        "faction": "asura",
        "preset": "lanka_rakshasa",
        "infantry_ratio": 0.44,
        "archer_ratio": 0.16,
        "cavalry_ratio": 0.16,
        "elephant_ratio": 0.16,
        "chariot_ratio": 0.08,
        "formation": "wedge",
        "primary_color": _SUTALA_PLUM,
        "secondary_color": _BRONZE,
        "banner_color": _KUMKUM,
        "banner_emblem": "trishula",
        "armor_tier": "asura",
        "weapon_mix": "swords",
        "density": 24,
        "dust_level": 0.80,
        "banner_wind": 1.25,
        "arrow_volley": True,
        "seed": 419,
    },
    "deva_celestial": {
        "faction": "deva",
        "preset": "deva_celestial",
        "infantry_ratio": 0.36,
        "archer_ratio": 0.30,
        "cavalry_ratio": 0.18,
        "elephant_ratio": 0.08,
        "chariot_ratio": 0.08,
        "formation": "crescent",
        "primary_color": _GOLD_TEMPLE,
        "secondary_color": _ROYAL_INDIGO,
        "banner_color": _SAFFRON,
        "banner_emblem": "lotus",
        "armor_tier": "celestial",
        "weapon_mix": "bows",
        "density": 22,
        "dust_level": 0.48,
        "banner_wind": 1.05,
        "arrow_volley": True,
        "seed": 521,
    },
    "asura_horde": {
        "faction": "asura",
        "preset": "asura_horde",
        "infantry_ratio": 0.48,
        "archer_ratio": 0.14,
        "cavalry_ratio": 0.18,
        "elephant_ratio": 0.14,
        "chariot_ratio": 0.06,
        "formation": "chakravyuha",
        "primary_color": _KUMKUM,
        "secondary_color": _BRONZE,
        "banner_color": _SUTALA_PLUM,
        "banner_emblem": "bull",
        "armor_tier": "asura",
        "weapon_mix": "maces",
        "density": 26,
        "dust_level": 0.85,
        "banner_wind": 1.30,
        "arrow_volley": False,
        "seed": 631,
    },
    "matsya_jade": {
        "faction": "pandava",
        "preset": "matsya_jade",
        "infantry_ratio": 0.38,
        "archer_ratio": 0.28,
        "cavalry_ratio": 0.22,
        "elephant_ratio": 0.06,
        "chariot_ratio": 0.06,
        "formation": "phalanx",
        "primary_color": _FOREST_LEAF,
        "secondary_color": _GOLD_ANTIQUE,
        "banner_color": _MEADOW_MOSS,
        "banner_emblem": "lotus",
        "armor_tier": "royal",
        "weapon_mix": "spears",
        "density": 22,
        "dust_level": 0.55,
        "banner_wind": 0.95,
        "arrow_volley": True,
        "seed": 739,
    },
    "kalinga_elephants": {
        "faction": "kshatriya",
        "preset": "kalinga_elephants",
        "infantry_ratio": 0.34,
        "archer_ratio": 0.14,
        "cavalry_ratio": 0.12,
        "elephant_ratio": 0.34,
        "chariot_ratio": 0.06,
        "formation": "phalanx",
        "primary_color": _TERRACOTTA,
        "secondary_color": _GOLD_RICH,
        "banner_color": _MARIGOLD,
        "banner_emblem": "palm",
        "armor_tier": "royal",
        "weapon_mix": "spears",
        "density": 20,
        "dust_level": 0.88,
        "banner_wind": 1.10,
        "arrow_volley": False,
        "seed": 853,
    },
}


def list_crowd_presets() -> List[str]:
    """Return the ordered list of all built-in customisable war crowd preset names."""
    return list(CROWD_PRESETS.keys())


def _faction_default_colors(fac: str) -> Tuple[str, str, str, str, str]:
    """Return (primary, secondary, banner, emblem, armor_tier) defaults for a canonical army faction."""
    if fac == "asura":
        return (_SUTALA_PLUM, _BRONZE, _KUMKUM, "trishula", "asura")
    if fac == "vanara":
        return (_EMBER_ORANGE, _GOLD_TEMPLE, _SAFFRON, "hanuman", "light")
    if fac == "pandava":
        return (_SAFFRON, _GOLD_TEMPLE, _GOLD_RICH, "hanuman", "royal")
    if fac == "kshatriya":
        return (_CRIMSON, _GOLD_ANTIQUE, _CRIMSON, "serpent", "royal")
    return (_GOLD_TEMPLE, _ROYAL_INDIGO, _SAFFRON, "sun", "celestial")


def _resolve_crowd_config(
    crowd_config: Optional[Any] = None,
    faction: Optional[str] = None,
    preset: Optional[str] = None,
    **overrides: Any,
) -> CrowdConfig:
    """
    Forgiving resolver turning None / preset str / dict / CrowdConfig + explicit kwargs
    into a strictly sanitized, NaN/Inf-safe, warm-crayon-locked CrowdConfig.
    """
    merged: Dict[str, Any] = {}

    # 1. Start from explicit preset arg or string crowd_config
    preset_key: Optional[str] = None
    if isinstance(crowd_config, str) and crowd_config.strip().lower() in CROWD_PRESETS:
        preset_key = crowd_config.strip().lower()
    elif isinstance(preset, str) and preset.strip().lower() in CROWD_PRESETS:
        preset_key = preset.strip().lower()
    elif isinstance(crowd_config, dict) and isinstance(crowd_config.get("preset"), str):
        pk = crowd_config["preset"].strip().lower()
        if pk in CROWD_PRESETS:
            preset_key = pk
    elif isinstance(crowd_config, CrowdConfig) and isinstance(crowd_config.preset, str):
        pk = crowd_config.preset.strip().lower()
        if pk in CROWD_PRESETS:
            preset_key = pk

    if preset_key:
        merged.update(CROWD_PRESETS[preset_key])

    # 2. Merge crowd_config dict or CrowdConfig
    if isinstance(crowd_config, CrowdConfig):
        for k, v in asdict(crowd_config).items():
            if v is not None:
                merged[k] = v
    elif isinstance(crowd_config, dict):
        for k, v in crowd_config.items():
            if v is not None:
                merged[k] = v

    # 3. Apply explicit faction fallback if not set by preset/config
    if faction is not None and "faction" not in merged:
        merged["faction"] = faction
    elif faction is not None and not preset_key and not isinstance(crowd_config, (CrowdConfig, dict)):
        merged["faction"] = faction

    # 4. Apply explicit keyword overrides (ignore None so defaults stay intact)
    for k, v in overrides.items():
        if v is not None:
            merged[k] = v

    # Resolve canonical faction
    raw_fac = str(merged.get("faction", faction or "pandava") or "pandava").strip().lower()
    if raw_fac in CROWD_PRESETS and not preset_key:
        for pk, pv in CROWD_PRESETS[raw_fac].items():
            merged.setdefault(pk, pv)
        raw_fac = str(merged.get("faction", "pandava"))
    res_fac = _FACTION_TO_ARMY.get(raw_fac, raw_fac)
    fac = res_fac if res_fac in ARMY_FACTIONS else "pandava"

    def_pri, def_sec, def_ban, def_emb, def_arm = _faction_default_colors(fac)

    # Sanitize ratios safely (non-negative finite floats)
    r_inf = max(0.0, _finite_float(merged.get("infantry_ratio"), 0.46))
    r_arc = max(0.0, _finite_float(merged.get("archer_ratio"), 0.22))
    r_cav = max(0.0, _finite_float(merged.get("cavalry_ratio"), 0.18))
    r_ele = max(0.0, _finite_float(merged.get("elephant_ratio"), 0.08))
    r_cha = max(0.0, _finite_float(merged.get("chariot_ratio"), 0.06))
    r_sum = r_inf + r_arc + r_cav + r_ele + r_cha
    if r_sum <= 1e-6:
        r_inf, r_arc, r_cav, r_ele, r_cha = 0.60, 0.25, 0.15, 0.0, 0.0
    else:
        r_inf /= r_sum
        r_arc /= r_sum
        r_cav /= r_sum
        r_ele /= r_sum
        r_cha /= r_sum

    form = str(merged.get("formation", "charge") or "charge").strip().lower()
    if form not in CROWD_FORMATIONS:
        form = "charge"

    emblem = str(merged.get("banner_emblem", def_emb) or def_emb).strip().lower()
    if emblem not in BANNER_EMBLEMS:
        emblem = def_emb

    armor = str(merged.get("armor_tier", def_arm) or def_arm).strip().lower()
    if armor not in ARMOR_TIERS:
        armor = def_arm

    wmix = str(merged.get("weapon_mix", "mixed") or "mixed").strip().lower()
    if wmix not in WEAPON_MIXES:
        wmix = "mixed"

    pri = _sanitize_warm_hex(merged.get("primary_color"), def_pri)
    sec = _sanitize_warm_hex(merged.get("secondary_color"), def_sec)
    ban = _sanitize_warm_hex(merged.get("banner_color"), def_ban)

    dens = _safe_density(merged.get("density"), 18)
    dust = max(0.0, min(1.0, _finite_float(merged.get("dust_level"), 0.65)))
    wind = max(0.0, min(2.5, _finite_float(merged.get("banner_wind"), 1.0)))
    volley = bool(merged.get("arrow_volley", False))
    seed_val = int(round(_finite_float(merged.get("seed"), 108.0)))

    return CrowdConfig(
        faction=fac,
        preset=preset_key,
        infantry_ratio=r_inf,
        archer_ratio=r_arc,
        cavalry_ratio=r_cav,
        elephant_ratio=r_ele,
        chariot_ratio=r_cha,
        formation=form,
        primary_color=pri,
        secondary_color=sec,
        banner_color=ban,
        banner_emblem=emblem,
        armor_tier=armor,
        weapon_mix=wmix,
        density=dens,
        dust_level=dust,
        banner_wind=wind,
        arrow_volley=volley,
        seed=seed_val,
    )

_UID_COUNTER = itertools.count(1)


def _finite_float(val: Any, default: float) -> float:
    """Return finite float or safe default (guards None, bool, NaN, Inf)."""
    if val is None or isinstance(val, bool):
        return default
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    return f if math.isfinite(f) else default


def _safe_horses(val: Any, default: int = 4) -> int:
    """Clamp horse count to [0, 8] with safe None/NaN/Inf fallback."""
    if val is None or isinstance(val, bool):
        return default
    try:
        f = float(val)
        if not math.isfinite(f):
            return default
        return max(0, min(8, int(round(f))))
    except (TypeError, ValueError):
        return default


def _safe_density(val: Any, default: int = 14) -> int:
    """Guard army density: <=0 -> 0 warriors, >200 -> 200, None/NaN/Inf -> default."""
    if val is None or isinstance(val, bool):
        return default
    try:
        f = float(val)
        if not math.isfinite(f):
            return default
        if f <= 0.0:
            return 0
        return min(200, max(0, int(f)))
    except (TypeError, ValueError):
        return default


def _safe_uid(uid: Optional[str], fallback: str = "rth") -> str:
    if uid is None:
        return f"{fallback}_{next(_UID_COUNTER)}"
    raw = str(uid)
    if not raw.strip():
        return f"{fallback}_{next(_UID_COUNTER)}"
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", raw)
    if cleaned != raw:
        h = zlib.crc32(raw.encode("utf-8")) & 0xFFFF
        cleaned = f"{cleaned}_{h:04x}"
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"{fallback}_{cleaned}"
    return cleaned


def _hash01(seed: int) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0) without global RNG state."""
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


def _fmt(val: float) -> str:
    if abs(val) < 0.005:
        return "0"
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ---------------------------------------------------------------------------
# Sub-builders for Chariot Components
# ---------------------------------------------------------------------------

def _compute_chassis_bob(t: float) -> float:
    """Dual-harmonic chariot suspension bounce over uneven battlefield earth."""
    t_f = _finite_float(t, 0.0)
    return (
        math.sin(t_f * 4.0 * math.pi) * 6.4
        + math.sin(t_f * 8.0 * math.pi + 0.65) * 2.1
    )


def _compute_chassis_pitch(t: float) -> float:
    """Subtle forward-back chariot hull pitch (degrees) synced to gallop surge."""
    t_f = _finite_float(t, 0.0)
    return math.cos(t_f * 4.0 * math.pi) * 1.85


def _gallop_suspension_bob(phase: float, amp: float) -> float:
    """Organic 4-beat rotary gallop suspension curve: crisp airborne loft + cushioned ground strike."""
    ph = _finite_float(phase, 0.0)
    a = _finite_float(amp, 9.0)
    return a * (0.76 * math.sin(ph) + 0.24 * math.sin(2.0 * ph - 0.42))


def compute_chariot_bow_anchor(
    cx: float,
    cy: float,
    t: float,
    scale: float = 1.0,
    facing: int = 1,
) -> Tuple[float, float]:
    """
    Return exact world-space (x, y) coordinates of the archer's drawn bow hand
    inside draw_war_chariot_ratha(), accounting for chassis bounce, pitch tilt,
    scale, and horizontal facing flip.
    """
    cx = _finite_float(cx, 540.0)
    cy = _finite_float(cy, 900.0)
    t = _finite_float(t, 0.0)
    scale = _finite_float(scale, 1.0)
    if scale <= 0.0:
        scale = 1.0
    flip_x = -1.0 if _finite_float(facing, 1.0) < 0 else 1.0

    chassis_bob = _compute_chassis_bob(t)
    chassis_pitch = _compute_chassis_pitch(t)

    # Local bow hand / arrow launch rest inside the open chariot compartment
    # (well below roof canopy y=-246 and above front parapet y=-150)
    lx, ly = -34.0, -184.0
    # Apply exact hull pitch rotation around axle pivot (-114, -68)
    piv_x, piv_y = -114.0, -68.0
    rad = math.radians(chassis_pitch)
    dx, dy = lx - piv_x, ly - piv_y
    rx = piv_x + dx * math.cos(rad) - dy * math.sin(rad)
    ry = piv_y + dx * math.sin(rad) + dy * math.cos(rad) + chassis_bob

    return (cx + rx * scale * flip_x, cy + ry * scale)


def _build_wheel_svg(
    cx: float,
    cy: float,
    radius: float,
    rot_deg: float,
    theme: Dict[str, str],
    uid: str,
    is_far: bool = False,
) -> str:
    """12-spoke carved wooden & brass-rimmed Indian war chariot wheel with
    rotational spoke-blur streaks and sculpted 8-petal carved lotus hub."""
    cx = _finite_float(cx, 0.0)
    cy = _finite_float(cy, 0.0)
    radius = max(12.0, _finite_float(radius, 68.0))
    rot_deg = _finite_float(rot_deg, 0.0)
    rim_outer = radius
    rim_inner = radius * 0.78
    hub_r = radius * 0.24
    ink = _PLUM_SHADOW if is_far else _INK
    wood_col = theme["wood_lo"] if is_far else theme["wood_mid"]
    metal_col = theme["metal_lo"] if is_far else theme["metal_mid"]
    metal_hi = theme["metal_mid"] if is_far else theme["metal_hi"]
    sw = 2.4 if is_far else 3.3

    # Rotational spoke-blur motion streaks trailing opposite clockwise spin
    spoke_blur: List[str] = []
    if not is_far:
        for i in range(6):
            base_deg = i * 60.0
            a_end = math.radians(base_deg - 4.0)
            a_start = math.radians(base_deg - 28.0)
            r_mid1 = radius * 0.56
            r_mid2 = radius * 0.68
            r_in = radius * 0.40
            # Outer golden-parchment spoke-blur arc
            spoke_blur.append(
                f'<path d="M {_fmt(r_mid2 * math.cos(a_start))} {_fmt(r_mid2 * math.sin(a_start))} '
                f'A {_fmt(r_mid2)} {_fmt(r_mid2)} 0 0 1 {_fmt(r_mid2 * math.cos(a_end))} {_fmt(r_mid2 * math.sin(a_end))}" '
                f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="{_fmt(radius * 0.062)}" '
                f'stroke-linecap="round" opacity="0.34"/>'
            )
            # Mid warm-parchment spoke-smear streak
            a_start2 = math.radians(base_deg - 22.0)
            spoke_blur.append(
                f'<path d="M {_fmt(r_mid1 * math.cos(a_start2))} {_fmt(r_mid1 * math.sin(a_start2))} '
                f'A {_fmt(r_mid1)} {_fmt(r_mid1)} 0 0 1 {_fmt(r_mid1 * math.cos(a_end))} {_fmt(r_mid1 * math.sin(a_end))}" '
                f'fill="none" stroke="{_AGED_PARCHMENT}" stroke-width="{_fmt(radius * 0.048)}" '
                f'stroke-linecap="round" opacity="0.38"/>'
            )
            # Inner hub-sweep warm bronze blur arc
            if i % 2 == 0:
                spoke_blur.append(
                    f'<path d="M {_fmt(r_in * math.cos(a_start))} {_fmt(r_in * math.sin(a_start))} '
                    f'A {_fmt(r_in)} {_fmt(r_in)} 0 0 1 {_fmt(r_in * math.cos(a_end))} {_fmt(r_in * math.sin(a_end))}" '
                    f'fill="none" stroke="{metal_hi}" stroke-width="{_fmt(radius * 0.036)}" '
                    f'stroke-linecap="round" opacity="0.30"/>'
                )

    spokes: List[str] = []
    rivets: List[str] = []
    for i in range(12):
        ang = math.radians(i * 30.0)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca
        # Sculpted tapered spoke
        x0 = hub_r * 0.86 * ca
        y0 = hub_r * 0.86 * sa
        x1 = rim_inner * 1.02 * ca
        y1 = rim_inner * 1.02 * sa
        w0 = radius * 0.066
        w1 = radius * 0.035
        spokes.append(
            f'<polygon points="{_fmt(x0 + px * w0)},{_fmt(y0 + py * w0)} '
            f'{_fmt(x1 + px * w1)},{_fmt(y1 + py * w1)} '
            f'{_fmt(x1 - px * w1)},{_fmt(y1 - py * w1)} '
            f'{_fmt(x0 - px * w0)},{_fmt(y0 - py * w0)}" '
            f'fill="{wood_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}" stroke-linejoin="round"/>'
        )
        # Cardinal gilded spokes (every 3rd spoke) make rotation unmistakably readable
        is_cardinal = (i % 3 == 0)
        xm = (x0 + x1) * 0.54
        ym = (y0 + y1) * 0.54
        band_r = radius * (0.064 if is_cardinal and not is_far else 0.040)
        band_col = _GOLD_GLINT if (is_cardinal and not is_far) else metal_hi
        spokes.append(
            f'<circle cx="{_fmt(xm)}" cy="{_fmt(ym)}" r="{_fmt(band_r)}" '
            f'fill="{band_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.48)}"/>'
        )
        if is_cardinal and not is_far:
            spokes.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{_GOLD_GLINT}" stroke-width="{_fmt(radius * 0.032)}" '
                f'stroke-linecap="round" opacity="0.76"/>'
            )
        # Rim rivets between spokes
        rang = math.radians(i * 30.0 + 15.0)
        rx = radius * 0.89 * math.cos(rang)
        ry = radius * 0.89 * math.sin(rang)
        rivets.append(
            f'<circle cx="{_fmt(rx)}" cy="{_fmt(ry)}" r="{_fmt(radius * 0.032)}" '
            f'fill="{metal_hi}" stroke="{ink}" stroke-width="{_fmt(sw * 0.4)}"/>'
        )

    # Carved 8-petal lotus hub (outer gilded lotus petals + inner alternating crimson-saffron crown)
    petals: List[str] = []
    if not is_far:
        for i in range(8):
            ang = math.radians(i * 45.0)
            ca, sa = math.cos(ang), math.sin(ang)
            px, py = -sa, ca
            bx, by = hub_r * 0.34 * ca, hub_r * 0.34 * sa
            tx, ty = hub_r * 0.96 * ca, hub_r * 0.96 * sa
            mx, my = hub_r * 0.66 * ca, hub_r * 0.66 * sa
            pw = hub_r * 0.27
            petals.append(
                f'<path d="M {_fmt(bx)} {_fmt(by)} '
                f'Q {_fmt(mx + px * pw)} {_fmt(my + py * pw)} {_fmt(tx)} {_fmt(ty)} '
                f'Q {_fmt(mx - px * pw)} {_fmt(my - py * pw)} {_fmt(bx)} {_fmt(by)} Z" '
                f'fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="{_fmt(sw * 0.36)}" stroke-linejoin="round"/>'
            )
        for i in range(8):
            ang = math.radians(i * 45.0 + 22.5)
            ca, sa = math.cos(ang), math.sin(ang)
            px, py = -sa, ca
            bx, by = hub_r * 0.24 * ca, hub_r * 0.24 * sa
            tx, ty = hub_r * 0.68 * ca, hub_r * 0.68 * sa
            mx, my = hub_r * 0.48 * ca, hub_r * 0.48 * sa
            pw = hub_r * 0.17
            petals.append(
                f'<path d="M {_fmt(bx)} {_fmt(by)} '
                f'Q {_fmt(mx + px * pw)} {_fmt(my + py * pw)} {_fmt(tx)} {_fmt(ty)} '
                f'Q {_fmt(mx - px * pw)} {_fmt(my - py * pw)} {_fmt(bx)} {_fmt(by)} Z" '
                f'fill="{theme["cloth_acc"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.30)}" opacity="0.90"/>'
            )

    # Animated spin-smear arcs tight around outer wheel & rotating brass rim glint
    motion_arcs = ""
    rim_glint_arc = ""
    if not is_far:
        r_arc = radius * 1.09
        arc_spin = (rot_deg * 0.55) % 360.0
        motion_arcs = (
            f'<g transform="rotate({_fmt(arc_spin)})">'
            f'<path d="M {_fmt(-r_arc * 0.78)} {_fmt(-r_arc * 0.62)} '
            f'A {_fmt(r_arc)} {_fmt(r_arc)} 0 0 1 {_fmt(r_arc * 0.46)} {_fmt(-r_arc * 0.89)}" '
            f'fill="none" stroke="{_IVORY_HI}" stroke-width="2.8" stroke-linecap="round" opacity="0.64"/>'
            f'<path d="M {_fmt(r_arc * 0.84)} {_fmt(r_arc * 0.54)} '
            f'A {_fmt(r_arc)} {_fmt(r_arc)} 0 0 1 {_fmt(-r_arc * 0.24)} {_fmt(r_arc * 0.97)}" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.2" stroke-linecap="round" opacity="0.54"/>'
            f'</g>'
        )
        r_gl = radius * 0.96
        rim_glint_arc = (
            f'<path d="M {_fmt(-r_gl * 0.35)} {_fmt(-r_gl * 0.93)} '
            f'A {_fmt(r_gl)} {_fmt(r_gl)} 0 0 1 {_fmt(r_gl * 0.68)} {_fmt(-r_gl * 0.73)}" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="{_fmt(radius * 0.062)}" '
            f'stroke-linecap="round" opacity="0.80"/>'
        )

    wheel_g = (
        f'<g id="{uid}_wheel_{"far" if is_far else "near"}" '
        f'transform="translate({_fmt(cx)} {_fmt(cy)})" '
        f'opacity="{"0.76" if is_far else "1"}">'
        f'{motion_arcs}'
        f'<g transform="rotate({_fmt(rot_deg)})">'
        f'{"".join(spoke_blur)}'
        # Outer hammered brass tire
        f'<circle cx="0" cy="0" r="{_fmt(rim_outer)}" fill="none" '
        f'stroke="{metal_col}" stroke-width="{_fmt(radius * 0.14)}"/>'
        # Inner carved wooden felloe ring
        f'<circle cx="0" cy="0" r="{_fmt(radius * 0.86)}" fill="none" '
        f'stroke="{wood_col}" stroke-width="{_fmt(radius * 0.14)}"/>'
        # Crisp warm ink rim outlines
        f'<circle cx="0" cy="0" r="{_fmt(rim_outer + radius * 0.05)}" fill="none" '
        f'stroke="{ink}" stroke-width="{_fmt(sw)}"/>'
        f'<circle cx="0" cy="0" r="{_fmt(rim_inner)}" fill="none" '
        f'stroke="{ink}" stroke-width="{_fmt(sw * 0.85)}"/>'
        f'{rim_glint_arc}'
        f'{"".join(spokes)}'
        f'{"".join(rivets)}'
        # Carved lotus central hub boss (nabhi)
        f'<circle cx="0" cy="0" r="{_fmt(hub_r)}" fill="{metal_col}" '
        f'stroke="{ink}" stroke-width="{_fmt(sw)}"/>'
        f'{"".join(petals)}'
        f'<circle cx="0" cy="0" r="{_fmt(hub_r * 0.36)}" fill="{metal_hi}" '
        f'stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}"/>'
        f'<circle cx="{_fmt(-hub_r * 0.10)}" cy="{_fmt(-hub_r * 0.10)}" '
        f'r="{_fmt(hub_r * 0.14)}" fill="{_SOLAR_HALO}" opacity="0.88"/>'
        f'</g></g>'
    )
    return wheel_g


def _normalize_chariot_view(
    view: Optional[str],
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Normalize chariot camera view to one of
    ('side', '3/4', 'front', 'aerial_34', 'bird_eye', 'high_angle_40', 'birdseye_60').
    Explicit finite ``camera_pitch_deg >= 25.0`` routes into the unified overhead views.
    """
    if camera_pitch_deg is not None:
        resolved = bpc.pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0)
        if bpc.is_birdseye_view(view=view, camera_pitch_deg=camera_pitch_deg):
            return "birdseye_60" if resolved >= 50.0 else "high_angle_40"
    if not view:
        return "side"
    v = str(view).strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("high_angle_40", "birdseye_40", "high_angle"):
        return "high_angle_40"
    if v in ("birdseye_60", "elevated_50", "overhead_90"):
        return "birdseye_60"
    if v in ("aerial_34", "aerial34", "aerial_3/4", "aerial_3_4", "aerial", "elevated", "pushpaka"):
        return "aerial_34"
    if v in ("bird_eye", "birds_eye", "birdseye", "bird", "top_down", "topdown", "top", "overhead"):
        return "bird_eye"
    if v in ("3/4", "three_quarter", "3q", "quarter", "three_quarters", "3_4"):
        return "3/4"
    if v in ("front", "head_on", "frontal", "straight"):
        return "front"
    return "side"


def _build_bit_ring_glint_svg(
    cx: float,
    cy: float,
    r: float,
    phase: float,
    idx: int,
    ink: str,
    gold_hi: str,
    gold_glint: str,
    is_far: bool = False,
) -> str:
    """Glinting golden snaffle bit-ring with subtle stride-synced specular star."""
    glint_pulse = max(0.0, math.sin(phase * 1.5 + idx * 1.1))
    glint_r = (2.2 + 2.4 * glint_pulse) * (0.72 if is_far else 1.0)
    glint_op = (0.45 + 0.45 * glint_pulse) * (0.65 if is_far else 1.0)
    gx = cx + r * 0.52
    gy = cy - r * 0.52
    return (
        # Snaffle cheek-bar pin
        f'<line x1="{_fmt(cx)}" y1="{_fmt(cy - r * 1.35)}" x2="{_fmt(cx)}" y2="{_fmt(cy + r * 1.25)}" '
        f'stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<line x1="{_fmt(cx)}" y1="{_fmt(cy - r * 1.35)}" x2="{_fmt(cx)}" y2="{_fmt(cy + r * 1.25)}" '
        f'stroke="{gold_hi}" stroke-width="1.2" stroke-linecap="round"/>'
        # Double-bezel golden bit-ring
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r)}" fill="none" stroke="{ink}" stroke-width="2.9"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r)}" fill="none" stroke="{gold_hi}" stroke-width="1.8"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r * 0.88)}" fill="none" stroke="{gold_glint}" '
        f'stroke-width="0.95" stroke-dasharray="3.5 3.5" opacity="0.88"/>'
        # Animated 4-point warm gold-cream specular glint
        f'<path d="M {_fmt(gx)} {_fmt(gy - glint_r)} '
        f'Q {_fmt(gx)} {_fmt(gy)} {_fmt(gx + glint_r)} {_fmt(gy)} '
        f'Q {_fmt(gx)} {_fmt(gy)} {_fmt(gx)} {_fmt(gy + glint_r)} '
        f'Q {_fmt(gx)} {_fmt(gy)} {_fmt(gx - glint_r)} {_fmt(gy)} '
        f'Q {_fmt(gx)} {_fmt(gy)} {_fmt(gx)} {_fmt(gy - glint_r)} Z" '
        f'fill="{_SOLAR_HALO}" opacity="{_fmt(glint_op)}"/>'
    )


def _build_taut_rein_svg(
    ox: float,
    oy: float,
    bx: float,
    by: float,
    t: float,
    idx: int,
    theme: Dict[str, str],
    nom_span: float = 210.0,
    is_far: bool = False,
) -> str:
    """
    Taut braided golden rein with realistic cubic-Bezier catenary sag
    synchronized to charioteer hands and stallion head-toss tension:
    when the stallion extends its head (span > nom_span), the rein pulls tauter;
    when it tucks/recoils, the catenary sag gently deepens with a gallop whip ripple.
    """
    ox = _finite_float(ox, 0.0)
    oy = _finite_float(oy, -150.0)
    bx = _finite_float(bx, 180.0)
    by = _finite_float(by, -120.0)
    t = _finite_float(t, 0.0)
    span = math.hypot(bx - ox, by - oy)
    # Tension ratio: larger span => tauter rein (less sag), with subtle double-harmonic gallop whip
    slack_factor = max(0.36, min(1.28, 1.0 - (span - nom_span) / max(75.0, nom_span * 0.50)))
    whip = math.sin(t * 6.0 * math.pi + idx * 1.57) * 1.65 + math.sin(t * 12.0 * math.pi + idx * 0.9) * 0.55
    sag = max(3.6, (10.2 * slack_factor) + whip)
    # Asymmetric catenary control points (slightly deeper dip closer to horse bit-ring)
    c1x = ox + (bx - ox) * 0.36
    c1y = oy + (by - oy) * 0.36 + sag * 0.88
    c2x = ox + (bx - ox) * 0.70
    c2y = oy + (by - oy) * 0.70 + sag * 1.14
    op = "0.74" if is_far else "0.88"
    sw_ink = "2.9" if is_far else "3.4"
    sw_gold = "1.5" if is_far else "1.9"
    d = f"M {_fmt(ox)} {_fmt(oy)} C {_fmt(c1x)} {_fmt(c1y)} {_fmt(c2x)} {_fmt(c2y)} {_fmt(bx)} {_fmt(by)}"
    return (
        f'<path d="{d}" fill="none" stroke="{_INK}" stroke-width="{sw_ink}" stroke-linecap="round" opacity="{op}"/>'
        f'<path d="{d}" fill="none" stroke="{theme["harness_col"]}" stroke-width="{sw_gold}" stroke-linecap="round"/>'
        f'<path d="{d}" fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.0" stroke-dasharray="5 5" '
        f'stroke-linecap="round" opacity="{"0.58" if is_far else "0.78"}"/>'
    )


def _build_hoof_contact_dust_svg(
    hx: float,
    hy: float,
    impact: float,
    scale: float,
    uid: str,
    seed: int,
    is_far: bool = False,
    drift_dir: float = -1.0,
) -> str:
    """
    Restrained, crisp warm-ochre ground-contact hoof dust puff + tiny kicked
    earth clods anchored strictly below horse knees/fetlocks (never burying
    legs or caparisons) across side, 3/4, and front views.
    """
    hx = _finite_float(hx, 0.0)
    hy = _finite_float(hy, 0.0)
    imp = max(0.0, min(1.0, _finite_float(impact, 0.0)))
    if imp <= 0.12:
        return ""
    sc = max(0.28, min(MAX_DUST_SCALE, _finite_float(scale, MAX_DUST_SCALE))) * (0.76 if is_far else 1.0)
    base_op = (0.40 if is_far else 0.68) * imp
    c_main = _FIBER_OCHRE if is_far else _SANDSTONE
    c_hi = _AGED_PARCHMENT if is_far else _MORNING_HAZE
    c_clod = _BARK_UMBER if is_far else _DARK_WOOD
    sw = max(0.80, 1.28 * sc)
    d = -1.0 if _finite_float(drift_dir, -1.0) < 0 else 1.0

    # Restrained low-profile scalloped ground-hugging hoof puff (strictly below fetlocks, capped at MAX_DUST_SCALE)
    w1 = (8.2 + imp * 8.4) * sc
    h1 = (3.0 + imp * 3.3) * sc
    r3 = (2.9 + imp * 3.0) * sc
    j1 = (_hash01(seed * 17 + 3) - 0.5) * 3.8 * sc
    j2 = (_hash01(seed * 31 + 7) - 0.5) * 3.0 * sc

    # Anchor cleanly at ground contact line (strictly below fetlocks/knees)
    ox = hx + d * (6.2 * imp * sc) + j1
    oy = max(-0.5, min(5.5, hy)) + 1.6 * sc
    return (
        f'<g id="{uid}_hdust_{seed}" opacity="{_fmt(base_op * 0.90)}">'
        # Crisp low-profile scalloped warm-ochre hoof puff hugging the ground plane
        f'<path d="M {_fmt(ox - w1)} {_fmt(oy + 1.4 * sc)} '
        f'C {_fmt(ox - w1 * 1.06)} {_fmt(oy - h1 * 0.65)} {_fmt(ox - w1 * 0.52)} {_fmt(oy - h1 * 1.0)} {_fmt(ox - w1 * 0.14)} {_fmt(oy - h1 * 0.80)} '
        f'C {_fmt(ox + w1 * 0.16)} {_fmt(oy - h1 * 1.28)} {_fmt(ox + w1 * 0.72)} {_fmt(oy - h1 * 1.02)} {_fmt(ox + w1 * 0.82)} {_fmt(oy - h1 * 0.45)} '
        f'C {_fmt(ox + w1 * 1.14)} {_fmt(oy - h1 * 0.35)} {_fmt(ox + w1 * 1.08)} {_fmt(oy + 1.8 * sc)} {_fmt(ox + w1 * 0.68)} {_fmt(oy + 2.0 * sc)} '
        f'Z" fill="{c_main}" stroke="{_INK_SCENERY}" stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
        # Inner warm parchment highlight lobe
        f'<path d="M {_fmt(ox - w1 * 0.48 + j2)} {_fmt(oy + 0.4 * sc)} '
        f'C {_fmt(ox - w1 * 0.44 + j2)} {_fmt(oy - h1 * 0.72)} {_fmt(ox + w1 * 0.24 + j2)} {_fmt(oy - h1 * 0.84)} {_fmt(ox + w1 * 0.50 + j2)} {_fmt(oy - h1 * 0.18)} '
        f'Q {_fmt(ox + j2)} {_fmt(oy + 1.2 * sc)} {_fmt(ox - w1 * 0.48 + j2)} {_fmt(oy + 0.4 * sc)} Z" '
        f'fill="{c_hi}" opacity="0.80"/>'
        # Ground-skimming trailing wisp & crisp speed streak
        f'<ellipse cx="{_fmt(ox + d * (w1 * 1.02))}" cy="{_fmt(oy - h1 * 0.42)}" '
        f'rx="{_fmt(r3 * 1.0)}" ry="{_fmt(r3 * 0.46)}" fill="{c_hi}" opacity="0.58"/>'
        f'<line x1="{_fmt(ox + d * (w1 * 0.55))}" y1="{_fmt(oy - h1 * 0.24)}" '
        f'x2="{_fmt(ox + d * (w1 * 1.55))}" y2="{_fmt(oy - h1 * 0.30)}" '
        f'stroke="{_INK_SCENERY}" stroke-width="{_fmt(sw * 0.62)}" stroke-linecap="round" opacity="0.46"/>'
        # Tiny crisp kicked soil flecks staying well below knee height
        f'<polygon points="{_fmt(ox + d * 13.5 * sc)},{_fmt(oy - 6.8 * imp * sc)} '
        f'{_fmt(ox + d * 16.0 * sc)},{_fmt(oy - 8.0 * imp * sc)} '
        f'{_fmt(ox + d * 15.2 * sc)},{_fmt(oy - 5.4 * imp * sc)}" fill="{c_clod}" opacity="0.78"/>'
        f'<polygon points="{_fmt(ox + d * 20.5 * sc)},{_fmt(oy - 4.2 * imp * sc)} '
        f'{_fmt(ox + d * 22.8 * sc)},{_fmt(oy - 5.2 * imp * sc)} '
        f'{_fmt(ox + d * 21.8 * sc)},{_fmt(oy - 3.2 * imp * sc)}" fill="{c_clod}" opacity="0.66"/>'
        f'</g>'
    )


def _build_galloping_horse_svg(
    hx: float,
    hy: float,
    t: float,
    phase_offset: float,
    h_scale: float,
    theme: Dict[str, str],
    uid: str,
    horse_idx: int,
    is_far: bool = False,
) -> Tuple[str, Tuple[float, float], List[Tuple[float, float, float]]]:
    """
    Upgraded lifelike 2.5D Shin-chan warm-crayon galloping warhorse (side view):
    sculpted muscular chest & hindquarters, arched stallion neck, expressive head
    with flared nostrils, braided golden bridle, regal plumed kalgi headcrest,
    ornate crimson-gold caparison blanket, feathered fetlocks, billowing layered
    mane/tail with phase lag, and organic rotary gallop joint bending.

    Returns (svg_group, (bridle_x, bridle_y), striking_hooves) in chariot local coords.
    """
    # Organic rotary 4-beat warhorse gallop (3 strides per cycle, 4-quadrant staggered suspension)
    phase = t * 2.0 * math.pi * 3.0 + phase_offset
    bob = _gallop_suspension_bob(phase, 9.8 * h_scale)
    pitch = math.cos(phase) * 7.8 + math.sin(2.0 * phase) * 1.4
    neck_nod = math.sin(phase + 0.58) * 10.6
    head_tuck = math.cos(phase + 0.36) * 7.2
    ear_pin = -16.0 - 11.5 * max(0.0, math.sin(phase + 0.25))
    nostril_flare = 1.0 + 0.38 * max(0.0, math.sin(phase + 0.30))

    # Coordinated rotary gallop leg kinematics (hip/shoulder + knee/hock fold + fetlock flex)
    # Front-Left (near) and Front-Right (far, lead offset +0.76 rad)
    fl_ph = phase
    fl_hip = -26.0 + math.sin(fl_ph) * 44.0
    fl_knee = 10.0 + (max(0.0, math.sin(fl_ph + 0.55)) ** 1.0) * 66.0
    fl_fet = -10.0 + math.sin(fl_ph - 0.5) * 16.0

    fr_ph = phase + 0.78
    fr_hip = -22.0 + math.sin(fr_ph) * 42.0
    fr_knee = 10.0 + (max(0.0, math.sin(fr_ph + 0.55)) ** 1.0) * 62.0
    fr_fet = -10.0 + math.sin(fr_ph - 0.5) * 15.0

    # Hind-Left (near, opposing phase +pi) and Hind-Right (far, +pi+0.78)
    bl_ph = phase + math.pi
    bl_hip = 18.0 + math.sin(bl_ph) * 42.0
    bl_hock = -12.0 - (max(0.0, -math.sin(bl_ph - 0.35)) ** 1.1) * 38.0
    bl_fet = 12.0 + math.sin(bl_ph + 0.6) * 16.0

    br_ph = phase + math.pi + 0.78
    br_hip = 14.0 + math.sin(br_ph) * 40.0
    br_hock = -12.0 - (max(0.0, -math.sin(br_ph - 0.35)) ** 1.1) * 36.0
    br_fet = 12.0 + math.sin(br_ph + 0.6) * 15.0

    # Billowing mane, tail & kalgi plume traveling-wave lag
    tail_w1 = math.sin(phase - 0.45) * 14.0
    tail_w2 = math.sin(phase - 1.25) * 23.0
    mane_w1 = math.sin(phase - 0.30) * 6.5
    mane_w2 = math.sin(phase - 1.05) * 10.5
    plume_w1 = math.sin(phase - 0.40) * 8.5
    plume_w2 = math.sin(phase - 1.15) * 13.5

    ink = _PLUM_SHADOW if is_far else _INK
    body_fill = f"url(#{uid}_hbody_{'far' if is_far else 'near'})"
    leg_far_col = theme["horse_sh"]
    leg_near_col = theme["horse_mid"] if not is_far else theme["horse_sh"]
    feather_col = theme["horse_hi"] if not is_far else theme["horse_mid"]
    hoof_col = _INK_SEPIA
    cap_main = _KUMKUM if is_far else _CRIMSON
    cap_acc = theme["trapping_col"]
    gold_hi = theme["metal_mid"] if is_far else theme["metal_hi"]
    gold_glint = theme["metal_hi"] if is_far else _GOLD_GLINT
    sw = 2.4 if is_far else 3.1

    rad_p = math.radians(pitch)
    cp, sp = math.cos(rad_p), math.sin(rad_p)
    striking_hooves: List[Tuple[float, float, float]] = []

    def _local_to_chariot(lx: float, ly: float) -> Tuple[float, float]:
        wx = hx + (lx * cp - ly * sp) * h_scale
        wy = (hy + bob) + (lx * sp + ly * cp) * h_scale
        return (wx, wy)

    def _leg(
        ox: float,
        oy: float,
        hip_deg: float,
        knee_deg: float,
        fet_deg: float,
        col: str,
        is_hind: bool,
    ) -> str:
        upper_len = 33.0 if is_hind else 30.0
        lower_len = 30.0 if is_hind else 28.0
        pastern_len = 9.5
        w_top = 13.5 if is_hind else 11.2
        w_mid = 6.6 if is_hind else 6.0
        w_bot = 4.6

        # Compute exact hoof tip position for ground-contact dust detection
        a1 = math.radians(hip_deg)
        a2 = math.radians(hip_deg + knee_deg)
        a3 = math.radians(hip_deg + knee_deg + fet_deg)
        # In SVG local leg coords, (0, L) rotated by +a goes to (-L*sin(a), L*cos(a))
        kx = ox - upper_len * math.sin(a1)
        ky = oy + upper_len * math.cos(a1)
        fx = kx - lower_len * math.sin(a2)
        fy = ky + lower_len * math.cos(a2)
        hfx = fx - (pastern_len + 5.0) * math.sin(a3)
        hfy = fy + (pastern_len + 5.0) * math.cos(a3)
        wx, wy = _local_to_chariot(hfx, hfy)
        if wy >= -6.0:
            imp = max(0.0, min(1.0, (wy + 6.0) / 10.0))
            striking_hooves.append((wx, max(-1.0, min(4.5, wy + 1.5)), imp))

        # Sculpted muscular upper leg (femur/gaskin or humerus/forearm)
        if is_hind:
            upper_d = (
                f"M {_fmt(-w_top * 0.56)} -2 "
                f"C {_fmt(-w_top * 0.72)} {_fmt(upper_len * 0.42)} {_fmt(-w_mid * 0.65)} {_fmt(upper_len * 0.85)} {_fmt(-w_mid * 0.52)} {_fmt(upper_len)} "
                f"L {_fmt(w_mid * 0.52)} {_fmt(upper_len)} "
                f"C {_fmt(w_top * 0.48)} {_fmt(upper_len * 0.58)} {_fmt(w_top * 0.68)} {_fmt(upper_len * 0.22)} {_fmt(w_top * 0.58)} -2 Z"
            )
        else:
            upper_d = (
                f"M {_fmt(-w_top * 0.52)} -2 "
                f"C {_fmt(-w_top * 0.60)} {_fmt(upper_len * 0.40)} {_fmt(-w_mid * 0.58)} {_fmt(upper_len * 0.82)} {_fmt(-w_mid * 0.48)} {_fmt(upper_len)} "
                f"L {_fmt(w_mid * 0.52)} {_fmt(upper_len)} "
                f"C {_fmt(w_mid * 0.68)} {_fmt(upper_len * 0.60)} {_fmt(w_top * 0.64)} {_fmt(upper_len * 0.24)} {_fmt(w_top * 0.56)} -2 Z"
            )

        # Tapered cannon bone + feathered fetlock tuft + angled pastern & sculpted hoof
        feathers_svg = (
            f'<path d="M {_fmt(-w_bot * 0.55)} {_fmt(lower_len - 5.0)} '
            f'Q {_fmt(-w_bot * 2.1)} {_fmt(lower_len - 1.5)} {_fmt(-w_bot * 2.4)} {_fmt(lower_len + 4.5)} '
            f'Q {_fmt(-w_bot * 2.0)} {_fmt(lower_len + 3.5)} {_fmt(-w_bot * 1.9)} {_fmt(lower_len + 7.5)} '
            f'Q {_fmt(-w_bot * 0.6)} {_fmt(lower_len + 5.5)} {_fmt(w_bot * 0.25)} {_fmt(lower_len + 2.0)} Z" '
            f'fill="{feather_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}" stroke-linejoin="round"/>'
        )
        joint_hi = theme["horse_hi"] if not is_far else theme["horse_mid"]
        return (
            f'<g transform="translate({_fmt(ox)} {_fmt(oy)}) rotate({_fmt(hip_deg)})">'
            # Sculpted shoulder / stifle muscle cap
            f'<ellipse cx="0" cy="1" rx="{_fmt(w_top * 0.56)}" ry="{_fmt(w_top * 0.42)}" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}" opacity="0.92"/>'
            f'<path d="{upper_d}" fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.78)}" stroke-linejoin="round"/>'
            f'<path d="M {_fmt(w_top * 0.14)} 4 Q {_fmt(w_mid * 0.28)} {_fmt(upper_len * 0.52)} {_fmt(w_mid * 0.12)} {_fmt(upper_len - 4)}" '
            f'fill="none" stroke="{joint_hi}" stroke-width="1.4" stroke-linecap="round" opacity="{"0.24" if is_far else "0.52"}"/>'
            # Sculpted carpal knee / tarsal hock joint cap with crease accent
            f'<ellipse cx="0" cy="{_fmt(upper_len)}" rx="{_fmt(w_mid * 0.66)}" ry="{_fmt(w_mid * 0.58)}" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.64)}"/>'
            f'<path d="M {_fmt(-w_mid * 0.34)} {_fmt(upper_len - 0.8)} Q 0 {_fmt(upper_len + 1.8)} {_fmt(w_mid * 0.34)} {_fmt(upper_len - 0.8)}" '
            f'fill="none" stroke="{theme["horse_sh"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.65"/>'
            f'<g transform="translate(0 {_fmt(upper_len)}) rotate({_fmt(knee_deg)})">'
            # Sleek tapered cannon bone + flexor tendon line
            f'<path d="M {_fmt(-w_mid * 0.48)} -1 L {_fmt(w_mid * 0.48)} -1 '
            f'L {_fmt(w_bot * 0.52)} {_fmt(lower_len)} L {_fmt(-w_bot * 0.52)} {_fmt(lower_len)} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
            f'<line x1="{_fmt(-w_mid * 0.18)}" y1="4" x2="{_fmt(-w_bot * 0.18)}" y2="{_fmt(lower_len - 5)}" '
            f'stroke="{theme["horse_sh"]}" stroke-width="1.15" stroke-linecap="round" opacity="0.58"/>'
            # Feathered fetlock tuft
            f'{feathers_svg}'
            # Angled pastern & sculpted warhorse hoof
            f'<g transform="translate(0 {_fmt(lower_len)}) rotate({_fmt(fet_deg)})">'
            f'<path d="M {_fmt(-w_bot * 0.48)} -1 L {_fmt(w_bot * 0.50)} -1 '
            f'L {_fmt(w_bot * 0.68)} {_fmt(pastern_len)} L {_fmt(-w_bot * 0.52)} {_fmt(pastern_len)} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}"/>'
            f'<path d="M {_fmt(-w_bot * 0.72)} {_fmt(pastern_len - 1.5)} '
            f'L {_fmt(w_bot * 1.08)} {_fmt(pastern_len - 1.5)} '
            f'L {_fmt(w_bot * 1.48)} {_fmt(pastern_len + 7.2)} '
            f'Q {_fmt(w_bot * 0.35)} {_fmt(pastern_len + 8.4)} {_fmt(-w_bot * 0.85)} {_fmt(pastern_len + 7.0)} Z" '
            f'fill="{hoof_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
            f'<line x1="{_fmt(-w_bot * 0.55)}" y1="{_fmt(pastern_len + 6.4)}" '
            f'x2="{_fmt(w_bot * 1.25)}" y2="{_fmt(pastern_len + 6.4)}" '
            f'stroke="{gold_hi}" stroke-width="1.3" stroke-linecap="round"/>'
            f'</g></g></g>'
        )

    # Exact bridle bit-ring attachment point in chariot local coords
    # Head group pivots around poll (68, -74) by head_tuck; neck group pivots around (34, -18) by neck_nod * 0.62
    h_rad = math.radians(head_tuck)
    ch, sh = math.cos(h_rad), math.sin(h_rad)
    # Bit ring (92, -48) relative to poll (68, -74) -> (24, 26)
    hx_n = 68.0 + 24.0 * ch - 26.0 * sh
    hy_n = -74.0 + 24.0 * sh + 26.0 * ch
    n_rad = math.radians(neck_nod * 0.62)
    cn, sn = math.cos(n_rad), math.sin(n_rad)
    bdx, bdy = hx_n - 34.0, hy_n - (-18.0)
    bx_loc = 34.0 + bdx * cn - bdy * sn
    by_loc = -18.0 + bdx * sn + bdy * cn
    bridle_x, bridle_y = _local_to_chariot(bx_loc, by_loc)

    # Regal layered plumed kalgi headcrest (lush soft arching royal feathers + jeweled rosette)
    plume_svg = (
        f'<g id="{uid}_h{horse_idx}_kalgi">'
        # Back crimson arching feather plume
        f'<path d="M 70 -76 C 64 -96 {_fmt(48 - plume_w1 * 0.6)} -104 {_fmt(36 - plume_w2 * 0.7)} -94 '
        f'C {_fmt(44 - plume_w1 * 0.5)} -88 {_fmt(58 - plume_w1 * 0.3)} -84 68 -74 Z" '
        f'fill="{_KUMKUM}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}" stroke-linejoin="round"/>'
        # Main lush arching plume with soft rounded feather silhouette
        f'<path d="M 72 -77 C 70 -100 {_fmt(56 - plume_w1 * 0.5)} -110 {_fmt(44 - plume_w2 * 0.65)} -100 '
        f'C {_fmt(52 - plume_w1 * 0.4)} -92 {_fmt(64 - plume_w1 * 0.25)} -88 74 -75 Z" '
        f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.56)}" stroke-linejoin="round"/>'
        # Golden accent plume feather
        f'<path d="M 73 -77 C 74 -93 {_fmt(64 - plume_w1 * 0.35)} -100 {_fmt(55 - plume_w2 * 0.45)} -94 '
        f'C {_fmt(62 - plume_w1 * 0.2)} -88 {_fmt(68 - plume_w1 * 0.15)} -84 75 -75 Z" '
        f'fill="{gold_glint}" stroke="{ink}" stroke-width="{_fmt(sw * 0.42)}" opacity="0.90"/>'
        # Jeweled gold kalgi rosette
        f'<circle cx="73" cy="-76" r="5.2" fill="{gold_hi}" stroke="{ink}" stroke-width="1.7"/>'
        f'<circle cx="73" cy="-76" r="2.3" fill="{_CRIMSON}"/>'
        f'</g>'
    )

    # Billowing multi-layered stallion mane with traveling-wave phase lag
    mane_svg = (
        f'<g id="{uid}_h{horse_idx}_mane">'
        # Back shadow mane lock
        f'<path d="M 65 -73 Q {_fmt(44 - mane_w1)} -72 {_fmt(28 - mane_w2)} -60 '
        f'Q {_fmt(42 - mane_w1 * 0.7)} -55 {_fmt(22 - mane_w2 * 0.9)} -43 '
        f'Q {_fmt(38 - mane_w1 * 0.5)} -38 {_fmt(18 - mane_w2 * 0.7)} -26 '
        f'L 42 -24 L 66 -62 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        # Mid flowing wind locks
        f'<path d="M 62 -69 Q {_fmt(46 - mane_w1 * 0.8)} -65 {_fmt(33 - mane_w2 * 0.85)} -52 '
        f'Q {_fmt(46 - mane_w1 * 0.5)} -48 {_fmt(29 - mane_w2 * 0.75)} -34 '
        f'L 45 -30 L 63 -58 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.55)}" stroke-linejoin="round"/>'
        # Warm golden-ivory mane crest highlight strokes
        f'<path d="M 59 -66 Q {_fmt(47 - mane_w1 * 0.7)} -62 {_fmt(36 - mane_w2 * 0.7)} -52" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.6" stroke-linecap="round" opacity="0.48"/>'
        f'<path d="M 52 -52 Q {_fmt(41 - mane_w1 * 0.5)} -46 {_fmt(31 - mane_w2 * 0.6)} -36" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.4" stroke-linecap="round" opacity="0.42"/>'
        f'</g>'
    )

    # Billowing multi-layered horse tail with trailing gallop lag
    tail_svg = (
        f'<g id="{uid}_h{horse_idx}_tail">'
        # Outer sweeping lock
        f'<path d="M -52 -18 C -72 {_fmt(-24 + tail_w1 * 0.45)} -92 {_fmt(-14 + tail_w1 * 0.8)} '
        f'-108 {_fmt(4 + tail_w2)} C -92 {_fmt(16 + tail_w2 * 0.78)} -72 {_fmt(4 + tail_w1 * 0.5)} -54 -8 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.70)}" stroke-linejoin="round"/>'
        # Secondary trailing lock
        f'<path d="M -54 -14 C -70 {_fmt(-12 + tail_w1 * 0.4)} -84 {_fmt(2 + tail_w1 * 0.7)} '
        f'-96 {_fmt(18 + tail_w2 * 0.92)} C -82 {_fmt(18 + tail_w2 * 0.68)} -68 {_fmt(4 + tail_w1 * 0.35)} -54 -6 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.58)}" stroke-linejoin="round"/>'
        # Flowing tail highlight stroke
        f'<path d="M -58 -15 Q {_fmt(-80)} {_fmt(-12 + tail_w1 * 0.6)} {_fmt(-98)} {_fmt(4 + tail_w2 * 0.85)}" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.8" stroke-linecap="round" opacity="0.45"/>'
        f'</g>'
    )

    # Ornate crimson-gold caparison blanket + sculpted chest martingale with hanging bells
    bell_sway = math.sin(phase + 0.4) * 2.2
    trapping_svg = (
        f'<g id="{uid}_h{horse_idx}_trappings">'
        # Ornate crimson-gold caparison draped over back & hindquarters
        f'<path d="M -42 -26 Q -6 -22 28 -25 L 26 9 '
        f'Q 14 16 2 10 Q -10 16 -22 10 Q -32 16 -44 7 Z" '
        f'fill="{cap_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.70)}" stroke-linejoin="round"/>'
        # Inner faction cloth panel
        f'<path d="M -36 -21 Q -6 -18 22 -21 L 20 2 Q -6 9 -36 2 Z" '
        f'fill="{cap_acc}" stroke="{gold_hi}" stroke-width="2.0" stroke-linejoin="round"/>'
        # Embroidered central golden diamond-lotus motif
        f'<polygon points="-7,-15 4,-7 -7,1 -18,-7" fill="{gold_hi}" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="-7" cy="-7" r="2.6" fill="{cap_main}"/>'
        # Scalloped golden fringe border along bottom hem
        f'<path d="M -41 5 Q -32 13 -22 7 Q -10 14 2 7 Q 14 14 24 6" '
        f'fill="none" stroke="{gold_glint}" stroke-width="2.6" stroke-linecap="round"/>'
        # Girth strap under belly
        f'<path d="M 10 8 Q 12 18 8 22" fill="none" stroke="{gold_hi}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M 10 8 Q 12 18 8 22" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>'
        # Sculpted golden chest breastplate martingale wrapping the muscular chest
        f'<path d="M 24 -22 Q 49 -10 54 6 Q 46 14 34 15" '
        f'fill="none" stroke="{ink}" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M 24 -22 Q 49 -10 54 6 Q 46 14 34 15" '
        f'fill="none" stroke="{cap_main}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M 24 -22 Q 49 -10 54 6 Q 46 14 34 15" '
        f'fill="none" stroke="{gold_hi}" stroke-width="2.4" stroke-dasharray="4 3" stroke-linecap="round"/>'
        # Dangling golden warhorse chest bells & crimson tassels
        f'<circle cx="{_fmt(48 + bell_sway * 0.4)}" cy="-3" r="3.4" fill="{gold_glint}" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="{_fmt(52 + bell_sway * 0.7)}" cy="7" r="3.6" fill="{gold_glint}" stroke="{ink}" stroke-width="1.3"/>'
        f'<path d="M {_fmt(52 + bell_sway * 0.7)} 10 L {_fmt(50 + bell_sway)} 18 L {_fmt(55 + bell_sway)} 17 Z" '
        f'fill="{cap_main}" stroke="{ink}" stroke-width="1.0"/>'
        f'<circle cx="{_fmt(42 + bell_sway * 0.5)}" cy="14" r="3.1" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>'
        f'</g>'
    )

    # Asura horned chamfron accent for asura_bronze
    horn_accent = ""
    if theme["emblem"] == "spiked":
        horn_accent = (
            f'<path d="M 75 -72 L 96 -88 L 80 -62 Z" '
            f'fill="{gold_hi}" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round"/>'
        )

    # Braided golden bridle (browband, chamfron, cheekpiece, noseband, bit ring)
    bridle_svg = (
        f'<g id="{uid}_h{horse_idx}_bridle">'
        # Golden chamfron plate along nasal bridge
        f'<path d="M 73 -72 L 94 -54 L 90 -50 L 70 -67 Z" '
        f'fill="{gold_hi}" stroke="{ink}" stroke-width="1.4" stroke-linejoin="round"/>'
        # Braided browband & cheekpiece
        f'<path d="M 66 -70 Q 75 -68 82 -64" fill="none" stroke="{ink}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<path d="M 66 -70 Q 75 -68 82 -64" fill="none" stroke="{gold_glint}" stroke-width="2.2" stroke-dasharray="3 2" stroke-linecap="round"/>'
        f'<path d="M 71 -68 L 91 -49" fill="none" stroke="{ink}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="M 71 -68 L 91 -49" fill="none" stroke="{gold_hi}" stroke-width="2.1" stroke-dasharray="3.5 2" stroke-linecap="round"/>'
        # Noseband & throatlatch
        f'<path d="M 96 -52 L 87 -43" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M 96 -52 L 87 -43" fill="none" stroke="{gold_glint}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<path d="M 67 -67 Q 65 -54 74 -46" fill="none" stroke="{gold_hi}" stroke-width="2.0" stroke-linecap="round"/>'
        # Glinting golden snaffle bit-ring (exact rein anchor)
        f'{_build_bit_ring_glint_svg(92.0, -48.0, 4.3, phase, horse_idx, ink, gold_hi, gold_glint, is_far=is_far)}'
        f'<circle cx="72" cy="-67" r="2.6" fill="{cap_main}" stroke="{ink}" stroke-width="1.0"/>'
        f'</g>'
    )

    # Warm golden-parchment rim-light on near horses to pop cleanly in front of far horses
    near_rim_svg = ""
    if not is_far:
        near_rim_svg = (
            f'<path d="M -48 -20 C -26 -31 4 -27 38 -21 C 50 -16 56 -6 54 6" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.4" stroke-linecap="round" opacity="0.64"/>'
        )
    far_veil_svg = ""
    if is_far:
        far_veil_svg = (
            f'<path d="M -56 -8 C -58 -28 -36 -34 -12 -28 C 8 -24 24 -28 42 -22 '
            f'C 56 -16 62 -2 56 12 C 50 22 34 22 18 19 C -2 17 -20 21 -40 16 '
            f'C -54 12 -58 4 -56 -8 Z" fill="{_PLUM_SHADOW}" opacity="0.22"/>'
        )

    horse_svg = (
        f'<g id="{uid}_horse_{horse_idx}" '
        f'transform="translate({_fmt(hx)} {_fmt(hy + bob)}) scale({_fmt(h_scale)}) rotate({_fmt(pitch)})" '
        f'opacity="{"0.80" if is_far else "1"}">'
        # Far legs behind torso
        f'{_leg(-37, 4, br_hip, br_hock, br_fet, leg_far_col, True)}'
        f'{_leg(34, 4, fr_hip, fr_knee, fr_fet, leg_far_col, False)}'
        f'{tail_svg}'
        # Sculpted muscular warhorse barrel, powerful croup & deep muscular chest
        f'<path d="M -56 -8 C -58 -28 -36 -34 -12 -28 C 8 -24 24 -28 42 -22 '
        f'C 56 -16 62 -2 56 12 C 50 22 34 22 18 19 C -2 17 -20 21 -40 16 '
        f'C -54 12 -58 4 -56 -8 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Sculpted warm-crayon shoulder deltoid, pectoral, belly & haunch musculature
        f'<path d="M -52 2 C -38 14 -12 16 14 14 C 34 14 48 12 54 4 C 48 18 32 20 14 18 C -10 17 -34 19 -48 11 Z" '
        f'fill="{theme["horse_sh"]}" opacity="0.34"/>'
        f'<path d="M 32 -16 C 48 -8 54 6 42 17" fill="none" stroke="{theme["horse_sh"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.68"/>'
        f'<path d="M 24 -8 C 34 -2 38 8 32 15" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.1" stroke-linecap="round" opacity="0.52"/>'
        f'<path d="M -34 -22 C -49 -10 -51 6 -38 15" fill="none" stroke="{theme["horse_sh"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.62"/>'
        f'<path d="M -26 -14 C -36 -4 -36 8 -28 14" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.0" stroke-linecap="round" opacity="0.46"/>'
        # Warm crayon rim highlights along shoulder deltoid & croup haunch + 2.5D separation
        f'<ellipse cx="36" cy="-11" rx="14" ry="7.5" fill="{theme["horse_hi"]}" opacity="{"0.24" if is_far else "0.56"}"/>'
        f'<ellipse cx="-37" cy="-19" rx="13.5" ry="6.8" fill="{theme["horse_hi"]}" opacity="{"0.20" if is_far else "0.48"}"/>'
        f'{far_veil_svg}'
        f'{near_rim_svg}'
        f'{trapping_svg}'
        # Proud arched stallion neck + independent rhythmic gallop head-toss
        f'<g transform="rotate({_fmt(neck_nod * 0.62)} 34 -18)">'
        f'{mane_svg}'
        # Powerfully arched muscular stallion neck column
        f'<path d="M 24 -22 C 33 -48 48 -70 67 -78 C 74 -80 78 -72 74 -58 '
        f'C 66 -38 58 -16 46 2 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Neck crest rim-light & jugular/trachea crayon shadow groove
        f'<path d="M 33 -28 C 43 -50 53 -66 67 -74" fill="none" stroke="{theme["horse_hi"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.54"/>'
        f'<path d="M 46 -12 C 54 -28 60 -44 65 -58" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.4" stroke-linecap="round" opacity="0.56"/>'
        # Independent expressive stallion head group pivoted at poll (68, -74)
        f'<g transform="rotate({_fmt(head_tuck)} 68 -74)">'
        # Far pinned battle ear (swept back in charge focus)
        f'<g transform="rotate({_fmt(ear_pin * 0.85)} 74 -75)">'
        f'<path d="M 73 -75 L 79 -90 L 81 -72 Z" fill="{theme["horse_sh"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}" stroke-linejoin="round"/>'
        f'</g>'
        # Sculpted stallion head, strong masseter cheek/jaw & flared muzzle (seamless neck-throat blend)
        f'<path d="M 60 -74 C 72 -81 84 -77 91 -68 L 104 -54 C 107 -49 103 -42 96 -41 '
        f'C 90 -40 85 -43 81 -45 C 76 -39 69 -37 64 -42 C 57 -48 54 -63 60 -74 Z" '
        f'fill="{body_fill}" stroke="none"/>'
        f'<path d="M 64 -76 C 74 -81 84 -77 91 -68 L 104 -54 C 107 -49 103 -42 96 -41 '
        f'C 90 -40 85 -43 81 -45 C 76 -39 69 -37 64 -42" '
        f'fill="none" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linecap="round" stroke-linejoin="round"/>'
        # Sculpted masseter cheek shadow, zygomatic ridge & muzzle highlight
        f'<path d="M 65 -44 C 66 -54 71 -60 79 -60" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.4" stroke-linecap="round" opacity="0.62"/>'
        f'<path d="M 84 -67 L 99 -53" fill="none" stroke="{theme["horse_hi"]}" stroke-width="2.1" stroke-linecap="round" opacity="0.52"/>'
        # Near pinned battle ear (dynamically pinning back with stride effort)
        f'<g transform="rotate({_fmt(ear_pin)} 68 -75)">'
        f'<path d="M 64 -75 L 69 -93 L 76 -73 Z" fill="{theme["horse_mid"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.70)}" stroke-linejoin="round"/>'
        f'<path d="M 67 -76 L 70 -88 L 73 -75 Z" fill="{_KUMKUM if theme["emblem"] == "spiked" else theme["horse_hi"]}" opacity="0.62"/>'
        f'</g>'
        # Deeply flared stallion nostril (warm inner flush + outer wing flare + stride exhale wisp)
        f'<ellipse cx="99" cy="-49" rx="{_fmt(3.1 * nostril_flare)}" ry="{_fmt(2.1 * nostril_flare)}" '
        f'transform="rotate(-24 99 -49)" fill="{_KUMKUM}" stroke="{ink}" stroke-width="1.0"/>'
        f'<ellipse cx="99.4" cy="-48.7" rx="{_fmt(1.9 * nostril_flare)}" ry="{_fmt(1.2 * nostril_flare)}" '
        f'transform="rotate(-24 99.4 -48.7)" fill="{_INK_SEPIA}"/>'
        f'<path d="M 95 -51.5 Q 99 -54 103 -50.5" fill="none" stroke="{theme["horse_hi"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.78"/>'
        + (f'<path d="M 103 -48 Q 112 -49 116 -43 Q 110 -42 104 -45 Z" fill="{_WARM_CREAM}" opacity="{_fmt((nostril_flare - 1.15) * 2.0)}"/>' if (not is_far and nostril_flare > 1.16) else "")
        +
        # Taut bit-tension mouth & lower lip crease
        f'<path d="M 97 -43 Q 92 -42.5 87 -46" fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<path d="M 94 -41.5 Q 91 -40.8 89 -42.5" fill="none" stroke="{theme["horse_sh"]}" stroke-width="1.2" stroke-linecap="round" opacity="0.7"/>'
        # Fierce warrior stallion eye with angled battle brow & dual warm cream glint
        f'<ellipse cx="81" cy="-62" rx="4.0" ry="2.7" fill="{_IVORY_HI}" stroke="{ink}" stroke-width="1.45"/>'
        f'<circle cx="82.4" cy="-62" r="1.9" fill="{_TERRACOTTA if theme["emblem"] == "spiked" else _INK}"/>'
        f'<circle cx="81.6" cy="-62.8" r="0.8" fill="{_WARM_CREAM}"/>'
        f'<circle cx="83.2" cy="-61.4" r="0.45" fill="{_WARM_CREAM}" opacity="0.8"/>'
        f'<path d="M 75 -65.5 L 82 -67.5 L 87 -63.5" fill="none" stroke="{ink}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M 76 -64.2 Q 81 -65.8 85 -63.2" fill="none" stroke="{theme["horse_sh"]}" stroke-width="1.4" opacity="0.65"/>'
        f'{bridle_svg}'
        f'{horn_accent}'
        f'{plume_svg}'
        f'</g>'
        f'</g>'
        # Near legs in foreground
        f'{_leg(-41, 6, bl_hip, bl_hock, bl_fet, leg_near_col, True)}'
        f'{_leg(37, 6, fl_hip, fl_knee, fl_fet, leg_near_col, False)}'
        f'</g>'
    )
    return horse_svg, (bridle_x, bridle_y), striking_hooves


def _build_horse_34_svg(
    hx: float,
    hy: float,
    t: float,
    phase_offset: float,
    h_scale: float,
    theme: Dict[str, str],
    uid: str,
    horse_idx: int,
    is_far: bool = False,
) -> Tuple[str, Tuple[float, float], List[Tuple[float, float, float]]]:
    """
    Lifelike 2.5D 3/4-view warhorse showing broad sculpted muscular chest
    (both pectorals visible), foreshortened barrel with ornate crimson-gold
    caparison, proud arched neck, 3/4 expressive head with flared nostrils,
    braided golden bridle, regal plumed kalgi, feathered fetlocks, and staggered
    rotary gallop kinematics.
    """
    phase = t * 2.0 * math.pi * 3.0 + phase_offset
    bob = _gallop_suspension_bob(phase, 9.2 * h_scale)
    pitch = math.cos(phase) * 6.2 + math.sin(2.0 * phase) * 1.2
    neck_nod = math.sin(phase + 0.58) * 9.5
    head_toss = math.cos(phase + 0.38) * 6.6
    ear_pin = -14.0 - 11.0 * max(0.0, math.sin(phase + 0.25))
    nostril_flare = 1.0 + 0.38 * max(0.0, math.sin(phase + 0.30))

    fl_hip = -24.0 + math.sin(phase) * 42.0
    fl_knee = 12.0 + (max(0.0, math.sin(phase + 0.55)) ** 1.0) * 64.0
    fl_fet = -10.0 + math.sin(phase - 0.5) * 15.0
    fr_hip = -18.0 + math.sin(phase + 0.80) * 39.0
    fr_knee = 12.0 + (max(0.0, math.sin(phase + 1.35)) ** 1.0) * 60.0
    fr_fet = -10.0 + math.sin(phase + 0.3) * 14.0
    bl_hip = 16.0 + math.sin(phase + math.pi) * 38.0
    bl_hock = -12.0 - (max(0.0, -math.sin(phase + math.pi - 0.35)) ** 1.1) * 36.0
    bl_fet = 12.0 + math.sin(phase + math.pi + 0.6) * 15.0
    br_hip = 12.0 + math.sin(phase + math.pi + 0.80) * 36.0
    br_hock = -12.0 - (max(0.0, -math.sin(phase + math.pi + 0.45)) ** 1.1) * 34.0
    br_fet = 12.0 + math.sin(phase + math.pi + 1.4) * 14.0

    # Two-stage secondary lag for billowing mane, tail, and kalgi plume
    tail_w1 = math.sin(phase - 0.45) * 13.0
    tail_w2 = math.sin(phase - 1.25) * 21.0
    mane_w1 = math.sin(phase - 0.32) * 6.5
    mane_w2 = math.sin(phase - 1.08) * 10.5
    plume_w1 = math.sin(phase - 0.40) * 8.2
    plume_w2 = math.sin(phase - 1.15) * 13.0
    bell_sway = math.sin(phase + 0.4) * 2.2

    ink = _PLUM_SHADOW if is_far else _INK
    body_fill = f"url(#{uid}_hbody_{'far' if is_far else 'near'})"
    leg_far_col = theme["horse_sh"]
    leg_near_col = theme["horse_mid"] if not is_far else theme["horse_sh"]
    feather_col = theme["horse_hi"] if not is_far else theme["horse_mid"]
    cap_main = _KUMKUM if is_far else _CRIMSON
    cap_acc = theme["trapping_col"]
    gold_hi = theme["metal_mid"] if is_far else theme["metal_hi"]
    gold_glint = theme["metal_hi"] if is_far else _GOLD_GLINT
    sw = 2.3 if is_far else 3.0

    rad_p = math.radians(pitch)
    cp, sp = math.cos(rad_p), math.sin(rad_p)
    striking_hooves: List[Tuple[float, float, float]] = []

    def _to_world(lx: float, ly: float) -> Tuple[float, float]:
        return (
            hx + (lx * cp - ly * sp) * h_scale,
            (hy + bob) + (lx * sp + ly * cp) * h_scale,
        )

    def _leg34(ox: float, oy: float, hip_deg: float, knee_deg: float, fet_deg: float, col: str, is_hind: bool) -> str:
        u_len = 30.0 if is_hind else 28.0
        l_len = 25.5 if is_hind else 24.0
        p_len = 7.5
        wt = 12.2 if is_hind else 10.6
        wm = 6.0
        wb = 4.5
        a1 = math.radians(hip_deg)
        a2 = math.radians(hip_deg + knee_deg)
        a3 = math.radians(hip_deg + knee_deg + fet_deg)
        kx = ox - u_len * math.sin(a1)
        ky = oy + u_len * math.cos(a1)
        fx = kx - l_len * math.sin(a2)
        fy = ky + l_len * math.cos(a2)
        hfx = fx - (p_len + 5.0) * math.sin(a3)
        hfy = fy + (p_len + 5.0) * math.cos(a3)
        wx, wy = _to_world(hfx, hfy)
        if wy >= -6.0:
            imp = max(0.0, min(1.0, (wy + 6.0) / 10.0))
            striking_hooves.append((wx, max(-1.0, min(4.5, wy + 1.5)), imp))
        joint_hi = theme["horse_hi"] if not is_far else theme["horse_mid"]
        return (
            f'<g transform="translate({_fmt(ox)} {_fmt(oy)}) rotate({_fmt(hip_deg)})">'
            f'<ellipse cx="0" cy="1" rx="{_fmt(wt * 0.54)}" ry="{_fmt(wt * 0.40)}" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.50)}" opacity="0.92"/>'
            f'<path d="M {_fmt(-wt * 0.52)} -2 C {_fmt(-wt * 0.62)} {_fmt(u_len * 0.45)} {_fmt(-wm * 0.55)} {_fmt(u_len * 0.85)} {_fmt(-wm * 0.48)} {_fmt(u_len)} '
            f'L {_fmt(wm * 0.50)} {_fmt(u_len)} C {_fmt(wt * 0.55)} {_fmt(u_len * 0.48)} {_fmt(wt * 0.60)} {_fmt(u_len * 0.2)} {_fmt(wt * 0.54)} -2 Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.76)}" stroke-linejoin="round"/>'
            f'<path d="M {_fmt(wt * 0.14)} 4 Q {_fmt(wm * 0.26)} {_fmt(u_len * 0.52)} {_fmt(wm * 0.10)} {_fmt(u_len - 4)}" '
            f'fill="none" stroke="{joint_hi}" stroke-width="1.3" stroke-linecap="round" opacity="{"0.22" if is_far else "0.50"}"/>'
            f'<ellipse cx="0" cy="{_fmt(u_len)}" rx="{_fmt(wm * 0.64)}" ry="{_fmt(wm * 0.56)}" fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.60)}"/>'
            f'<g transform="translate(0 {_fmt(u_len)}) rotate({_fmt(knee_deg)})">'
            f'<path d="M {_fmt(-wm * 0.48)} -1 L {_fmt(wm * 0.48)} -1 L {_fmt(wb * 0.52)} {_fmt(l_len)} L {_fmt(-wb * 0.52)} {_fmt(l_len)} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
            f'<line x1="{_fmt(-wm * 0.16)}" y1="4" x2="{_fmt(-wb * 0.16)}" y2="{_fmt(l_len - 4)}" '
            f'stroke="{theme["horse_sh"]}" stroke-width="1.1" stroke-linecap="round" opacity="0.56"/>'
            # Feathered fetlock
            f'<path d="M {_fmt(-wb * 0.5)} {_fmt(l_len - 5)} Q {_fmt(-wb * 2.0)} {_fmt(l_len - 1)} {_fmt(-wb * 2.2)} {_fmt(l_len + 5)} '
            f'Q {_fmt(-wb * 0.7)} {_fmt(l_len + 5)} {_fmt(wb * 0.3)} {_fmt(l_len + 1)} Z" '
            f'fill="{feather_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.50)}"/>'
            # Articulated pastern & sculpted hoof
            f'<g transform="translate(0 {_fmt(l_len)}) rotate({_fmt(fet_deg)})">'
            f'<path d="M {_fmt(-wb * 0.46)} -1 L {_fmt(wb * 0.48)} -1 L {_fmt(wb * 0.64)} {_fmt(p_len)} L {_fmt(-wb * 0.50)} {_fmt(p_len)} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.62)}"/>'
            f'<path d="M {_fmt(-wb * 0.72)} {_fmt(p_len - 1)} L {_fmt(wb * 1.12)} {_fmt(p_len - 1)} '
            f'L {_fmt(wb * 1.42)} {_fmt(p_len + 7.2)} Q 0 {_fmt(p_len + 8.6)} {_fmt(-wb * 0.85)} {_fmt(p_len + 7.0)} Z" '
            f'fill="{_INK_SEPIA}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
            f'<line x1="{_fmt(-wb * 0.55)}" y1="{_fmt(p_len + 6.4)}" x2="{_fmt(wb * 1.18)}" y2="{_fmt(p_len + 6.4)}" '
            f'stroke="{gold_hi}" stroke-width="1.2" stroke-linecap="round"/>'
            f'</g></g></g>'
        )

    # Exact 3/4 bridle bit-ring anchor through neck pivot (24, -18) + poll head-toss pivot (58, -74)
    h_rad = math.radians(head_toss)
    hx_n = 58.0 + (72.0 - 58.0) * math.cos(h_rad) - (-50.0 - (-74.0)) * math.sin(h_rad)
    hy_n = -74.0 + (72.0 - 58.0) * math.sin(h_rad) + (-50.0 - (-74.0)) * math.cos(h_rad)
    n_rad = math.radians(neck_nod * 0.55)
    bdx, bdy = hx_n - 24.0, hy_n - (-18.0)
    bx_loc = 24.0 + bdx * math.cos(n_rad) - bdy * math.sin(n_rad)
    by_loc = -18.0 + bdx * math.sin(n_rad) + bdy * math.cos(n_rad)
    bridle_x, bridle_y = _to_world(bx_loc, by_loc)

    near_rim_34 = ""
    if not is_far:
        near_rim_34 = (
            f'<path d="M -42 -18 C -22 -30 8 -26 42 -19 C 54 -12 58 2 52 14" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.4" stroke-linecap="round" opacity="0.64"/>'
        )
    far_veil_34 = ""
    if is_far:
        far_veil_34 = (
            f'<path d="M -46 -8 C -48 -28 -28 -33 -6 -28 C 12 -24 28 -28 44 -20 '
            f'C 58 -12 62 4 54 16 C 44 25 22 24 8 20 C -12 18 -34 20 -44 12 C -48 6 -48 0 -46 -8 Z" '
            f'fill="{_PLUM_SHADOW}" opacity="0.22"/>'
        )

    horse_svg = (
        f'<g id="{uid}_horse34_{horse_idx}" '
        f'transform="translate({_fmt(hx)} {_fmt(hy + bob)}) scale({_fmt(h_scale)}) rotate({_fmt(pitch)})" '
        f'opacity="{"0.78" if is_far else "1"}">'
        # Far legs
        f'{_leg34(-28, 3, br_hip, br_hock, br_fet, leg_far_col, True)}'
        f'{_leg34(40, 4, fr_hip, fr_knee, fr_fet, leg_far_col, False)}'
        # Layered billowing tail with two-stage secondary lag
        f'<path d="M -44 -16 C -64 {_fmt(-20 + tail_w1 * 0.5)} -80 {_fmt(-6 + tail_w1 * 0.85)} -92 {_fmt(10 + tail_w2)} '
        f'C -76 {_fmt(16 + tail_w2 * 0.72)} -58 {_fmt(2 + tail_w1 * 0.45)} -44 -6 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        f'<path d="M -45 -12 C -60 {_fmt(-8 + tail_w1 * 0.4)} -72 {_fmt(4 + tail_w1 * 0.7)} -82 {_fmt(20 + tail_w2 * 0.92)} '
        f'C -68 {_fmt(18 + tail_w2 * 0.65)} -56 {_fmt(4 + tail_w1 * 0.35)} -44 -5 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.54)}" stroke-linejoin="round"/>'
        f'<path d="M -49 -13 Q -68 {_fmt(-8 + tail_w1 * 0.6)} -84 {_fmt(9 + tail_w2 * 0.85)}" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.6" stroke-linecap="round" opacity="0.45"/>'
        # Foreshortened 3/4 muscular barrel & broad dual-pectoral chest
        f'<path d="M -46 -8 C -48 -28 -28 -33 -6 -28 C 12 -24 28 -28 44 -20 '
        f'C 58 -12 62 4 54 16 C 44 25 22 24 8 20 C -12 18 -34 20 -44 12 C -48 6 -48 0 -46 -8 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Sculpted 3/4 dual-pectoral, shoulder deltoid, belly & haunch crayon musculature
        f'<path d="M -42 2 C -26 16 2 18 28 19 C 42 20 52 14 54 6 C 48 21 30 24 8 20 C -14 18 -34 19 -44 12 Z" '
        f'fill="{theme["horse_sh"]}" opacity="0.34"/>'
        f'<path d="M 42 -12 C 48 -2 46 12 36 20" fill="none" stroke="{theme["horse_sh"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.70"/>'
        f'<path d="M 24 -12 C 34 -4 36 8 28 16" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.2" stroke-linecap="round" opacity="0.54"/>'
        f'<path d="M -30 -20 C -42 -10 -42 6 -32 14" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.8" stroke-linecap="round" opacity="0.58"/>'
        f'<ellipse cx="30" cy="-7" rx="12.5" ry="8.5" fill="{theme["horse_hi"]}" opacity="{"0.22" if is_far else "0.56"}"/>'
        f'<ellipse cx="48" cy="-2" rx="7.2" ry="9.2" fill="{theme["horse_hi"]}" opacity="{"0.18" if is_far else "0.46"}"/>'
        f'<ellipse cx="-30" cy="-16" rx="11" ry="6.5" fill="{theme["horse_hi"]}" opacity="{"0.16" if is_far else "0.42"}"/>'
        f'{far_veil_34}'
        f'{near_rim_34}'
        # Ornate crimson-gold caparison blanket draped over foreshortened barrel
        f'<path d="M -36 -25 Q -4 -21 24 -24 L 22 9 Q 8 16 -6 10 Q -20 16 -36 7 Z" '
        f'fill="{cap_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        f'<path d="M -30 -20 Q -4 -17 18 -20 L 16 2 Q -4 9 -30 2 Z" '
        f'fill="{cap_acc}" stroke="{gold_hi}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'<polygon points="-6,-14 3,-7 -6,0 -15,-7" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>'
        f'<path d="M -34 5 Q -20 13 -6 7 Q 8 14 20 6" fill="none" stroke="{gold_glint}" stroke-width="2.4" stroke-linecap="round"/>'
        # 3/4 broad golden-crimson breastplate wrapping both pectorals + bells
        f'<path d="M 18 -20 Q 44 -6 56 6 Q 48 16 30 16" fill="none" stroke="{ink}" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M 18 -20 Q 44 -6 56 6 Q 48 16 30 16" fill="none" stroke="{cap_main}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<path d="M 18 -20 Q 44 -6 56 6 Q 48 16 30 16" fill="none" stroke="{gold_hi}" stroke-width="2.2" stroke-dasharray="4 3" stroke-linecap="round"/>'
        f'<circle cx="{_fmt(46 + bell_sway * 0.5)}" cy="4" r="3.8" fill="{gold_glint}" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="{_fmt(35 + bell_sway * 0.4)}" cy="14" r="3.2" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="{_fmt(54 + bell_sway * 0.6)}" cy="10" r="3.0" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>'
        # Proud arched 3/4 neck & expressive 3/4 head
        f'<g transform="rotate({_fmt(neck_nod * 0.55)} 24 -18)">'
        # Layered wind-whipped mane with two-stage secondary lag
        f'<path d="M 54 -74 Q {_fmt(34 - mane_w1)} -70 {_fmt(20 - mane_w2)} -56 '
        f'Q {_fmt(32 - mane_w1 * 0.6)} -48 {_fmt(14 - mane_w2 * 0.9)} -32 L 34 -26 L 56 -60 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.66)}" stroke-linejoin="round"/>'
        f'<path d="M 51 -68 Q {_fmt(36 - mane_w1 * 0.8)} -63 {_fmt(24 - mane_w2 * 0.85)} -49 '
        f'Q {_fmt(36 - mane_w1 * 0.5)} -44 {_fmt(20 - mane_w2 * 0.72)} -32 L 36 -29 L 53 -57 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}" stroke-linejoin="round"/>'
        f'<path d="M 49 -65 Q {_fmt(37 - mane_w1 * 0.7)} -60 {_fmt(26 - mane_w2 * 0.7)} -49" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.4" stroke-linecap="round" opacity="0.46"/>'
        # Arched muscular 3/4 stallion neck column
        f'<path d="M 20 -20 C 30 -46 42 -68 58 -78 C 66 -81 70 -72 66 -56 C 58 -36 50 -14 42 4 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        f'<path d="M 28 -26 C 37 -48 47 -64 59 -74" fill="none" stroke="{theme["horse_hi"]}" stroke-width="2.8" stroke-linecap="round" opacity="0.50"/>'
        f'<path d="M 41 -10 C 48 -26 53 -42 58 -56" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.2" stroke-linecap="round" opacity="0.54"/>'
        # Independent 3/4 stallion head group pivoted at poll (58, -74)
        f'<g transform="rotate({_fmt(head_toss)} 58 -74)">'
        # Far pinned battle ear
        f'<g transform="rotate({_fmt(ear_pin * 0.8)} 68 -75)">'
        f'<path d="M 65 -76 L 74 -91 L 75 -73 Z" fill="{theme["horse_sh"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}" stroke-linejoin="round"/>'
        f'</g>'
        # Sculpted 3/4 stallion head & strong cheek/muzzle (seamless neck-throat blend)
        f'<path d="M 52 -74 C 64 -82 77 -77 83 -67 L 92 -50 C 93 -44 87 -39 80 -40 '
        f'C 74 -41 68 -44 62 -43 C 54 -47 49 -63 52 -74 Z" '
        f'fill="{body_fill}" stroke="none"/>'
        f'<path d="M 55 -76 C 65 -82 77 -77 83 -67 L 92 -50 C 93 -44 87 -39 80 -40 '
        f'C 74 -41 68 -44 62 -43" '
        f'fill="none" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M 60 -46 C 60 -55 64 -61 70 -61" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.2" stroke-linecap="round" opacity="0.60"/>'
        # Near pinned battle ear
        f'<g transform="rotate({_fmt(ear_pin)} 59 -75)">'
        f'<path d="M 55 -76 L 59 -93 L 67 -75 Z" fill="{theme["horse_mid"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        f'<path d="M 58 -77 L 60 -88 L 64 -76 Z" fill="{_KUMKUM if theme["emblem"] == "spiked" else theme["horse_hi"]}" opacity="0.60"/>'
        f'</g>'
        # 3/4 Chamfron & braided golden bridle + glinting snaffle bit-ring
        f'<path d="M 66 -74 L 85 -52 L 80 -49 L 61 -70 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.3" stroke-linejoin="round"/>'
        f'<path d="M 57 -70 Q 67 -68 76 -63" fill="none" stroke="{gold_glint}" stroke-width="2.4" stroke-dasharray="3 2" stroke-linecap="round"/>'
        f'<path d="M 62 -68 L 74 -46" fill="none" stroke="{gold_hi}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M 88 -50 Q 80 -44 72 -46" fill="none" stroke="{gold_glint}" stroke-width="2.2" stroke-linecap="round"/>'
        f'{_build_bit_ring_glint_svg(72.0, -50.0, 4.1, phase, horse_idx, ink, gold_hi, gold_glint, is_far=is_far)}'
        # Flared 3/4 nostrils with warm terracotta inner flush, wing highlight & stride breath wisp
        f'<ellipse cx="83" cy="-46" rx="{_fmt(2.8 * nostril_flare)}" ry="{_fmt(1.9 * nostril_flare)}" fill="{_KUMKUM}" stroke="{ink}" stroke-width="0.9"/>'
        f'<ellipse cx="83.3" cy="-45.8" rx="{_fmt(1.6 * nostril_flare)}" ry="{_fmt(1.1 * nostril_flare)}" fill="{_INK_SEPIA}"/>'
        f'<path d="M 80 -48 Q 83 -50 86 -47.5" fill="none" stroke="{theme["horse_hi"]}" stroke-width="1.2" opacity="0.75"/>'
        f'<ellipse cx="89" cy="-47" rx="{_fmt(2.0 * nostril_flare)}" ry="{_fmt(1.5 * nostril_flare)}" fill="{_INK_SEPIA}"/>'
        + (f'<path d="M 87 -45 Q 95 -46 99 -40 Q 93 -39 88 -42 Z" fill="{_WARM_CREAM}" opacity="{_fmt((nostril_flare - 1.15) * 1.35)}"/>' if (not is_far and nostril_flare > 1.16) else "")
        +
        # Taut mouth crease
        f'<path d="M 86 -41.5 Q 80 -41 75 -44" fill="none" stroke="{ink}" stroke-width="1.4" stroke-linecap="round"/>'
        # Fierce 3/4 warrior eye with angled battle brow & dual warm cream glint
        f'<ellipse cx="70" cy="-63" rx="4.0" ry="2.7" fill="{_IVORY_HI}" stroke="{ink}" stroke-width="1.45"/>'
        f'<circle cx="71.4" cy="-63" r="1.9" fill="{_TERRACOTTA if theme["emblem"] == "spiked" else _INK}"/>'
        f'<circle cx="70.6" cy="-63.8" r="0.8" fill="{_WARM_CREAM}"/>'
        f'<path d="M 65 -66.5 L 71 -68.2 L 76 -64.2" fill="none" stroke="{ink}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        # Regal 3-layer plumed kalgi crest with two-stage secondary lag
        f'<path d="M 61 -76 C 55 -96 {_fmt(40 - plume_w1 * 0.6)} -103 {_fmt(28 - plume_w2 * 0.72)} -93 '
        f'C {_fmt(37 - plume_w1 * 0.45)} -88 {_fmt(50 - plume_w1 * 0.28)} -84 61 -74 Z" '
        f'fill="{_KUMKUM}" stroke="{ink}" stroke-width="{_fmt(sw * 0.50)}" stroke-linejoin="round"/>'
        f'<path d="M 63 -77 C 60 -99 {_fmt(46 - plume_w1 * 0.55)} -108 {_fmt(35 - plume_w2 * 0.68)} -97 '
        f'C {_fmt(45 - plume_w1 * 0.35)} -91 {_fmt(56 - plume_w1 * 0.22)} -86 66 -75 Z" '
        f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.56)}" stroke-linejoin="round"/>'
        f'<path d="M 65 -77 C 66 -93 {_fmt(56 - plume_w1 * 0.35)} -100 {_fmt(47 - plume_w2 * 0.48)} -93 '
        f'C {_fmt(55 - plume_w1 * 0.2)} -87 {_fmt(61 - plume_w1 * 0.15)} -83 67 -75 Z" '
        f'fill="{gold_glint}" stroke="{ink}" stroke-width="{_fmt(sw * 0.42)}" opacity="0.90"/>'
        f'<circle cx="64" cy="-76" r="4.9" fill="{gold_hi}" stroke="{ink}" stroke-width="1.6"/>'
        f'<circle cx="64" cy="-76" r="2.1" fill="{cap_main}"/>'
        f'</g>'
        f'</g>'
        # Near legs
        f'{_leg34(-33, 6, bl_hip, bl_hock, bl_fet, leg_near_col, True)}'
        f'{_leg34(26, 7, fl_hip, fl_knee, fl_fet, leg_near_col, False)}'
        f'</g>'
    )
    return horse_svg, (bridle_x, bridle_y), striking_hooves


def _build_horse_front_svg(
    hx: float,
    hy: float,
    t: float,
    phase_offset: float,
    h_scale: float,
    theme: Dict[str, str],
    uid: str,
    horse_idx: int,
    is_far: bool = False,
    tilt_deg: float = 0.0,
) -> Tuple[str, Tuple[float, float], Tuple[float, float], List[Tuple[float, float, float]]]:
    """
    Lifelike 2.5D head-on charging front-view warhorse:
    sculpted broad muscular twin-pectoral chest, golden breastplate martingale
    with central medallion & hanging bells, crimson-gold caparison shoulders,
    proud arched neck with billowing mane on both flanks, expressive front head
    with golden chamfron, flared nostrils, braided golden bridle & bit rings,
    regal plumed kalgi crest, and staggered lifting/striking galloping legs
    with feathered fetlocks.

    Returns (svg_group, left_bridle_pt, right_bridle_pt, striking_hooves).
    """
    phase = t * 2.0 * math.pi * 3.0 + phase_offset
    bob = _gallop_suspension_bob(phase, 9.6 * h_scale)
    sway_roll = tilt_deg + math.cos(phase) * 3.4
    head_bob = math.sin(phase + 0.55) * 6.6
    head_toss_roll = math.sin(phase + 0.35) * 4.6
    ear_pin_out = 16.0 + 11.5 * max(0.0, math.sin(phase + 0.25))
    nostril_flare = 1.0 + 0.40 * max(0.0, math.sin(phase + 0.30))
    plume_sway = math.sin(phase - 0.45) * 8.5
    plume_tip = math.sin(phase - 1.15) * 13.0
    mane_flut = math.sin(phase - 0.35) * 6.2
    mane_lag = math.sin(phase - 1.05) * 9.6

    # Staggered left & right foreleg lift (foreshortened front-view gallop!)
    l_lift = max(0.0, math.sin(phase)) ** 0.85       # 0 = ground strike, 1 = high folded knee lift
    r_lift = max(0.0, math.sin(phase + 1.15)) ** 0.85
    hl_lift = max(0.0, math.sin(phase + math.pi))
    hr_lift = max(0.0, math.sin(phase + math.pi + 0.95))

    ink = _PLUM_SHADOW if is_far else _INK
    body_fill = f"url(#{uid}_hbody_{'far' if is_far else 'near'})"
    leg_col = theme["horse_mid"] if not is_far else theme["horse_sh"]
    hind_col = theme["horse_sh"]
    feather_col = theme["horse_hi"] if not is_far else theme["horse_mid"]
    cap_main = _KUMKUM if is_far else _CRIMSON
    cap_acc = theme["trapping_col"]
    gold_hi = theme["metal_mid"] if is_far else theme["metal_hi"]
    gold_glint = theme["metal_hi"] if is_far else _GOLD_GLINT
    sw = 2.3 if is_far else 3.0

    striking_hooves: List[Tuple[float, float, float]] = []

    def _front_foreleg(side_x: float, lift: float) -> str:
        # When lift is high, knee rises & hoof tucks underneath; when lift ~ 0, hoof strikes ground at y ≈ 56
        knee_y = 28.0 - lift * 18.0
        knee_x = side_x * (1.0 + lift * 0.14)
        hoof_y = 56.0 - lift * 24.0
        hoof_x = side_x * (0.94 + lift * 0.18)
        wx = hx + hoof_x * h_scale
        wy = (hy + bob) + hoof_y * h_scale
        if wy >= -6.0:
            imp = max(0.0, min(1.0, (wy + 6.0) / 10.0))
            striking_hooves.append((wx, max(-1.0, min(4.5, wy + 1.5)), imp))

        sole_svg = ""
        if lift > 0.30:
            # Show curled hoof underside with curved golden horseshoe U-rim on high charge lift
            sole_svg = (
                f'<ellipse cx="{_fmt(hoof_x)}" cy="{_fmt(hoof_y + 1.8)}" rx="5.8" ry="{_fmt(2.2 + lift * 2.2)}" '
                f'fill="{_DARK_WOOD}" stroke="{ink}" stroke-width="1.2"/>'
                f'<path d="M {_fmt(hoof_x - 4.4)} {_fmt(hoof_y + 0.6)} Q {_fmt(hoof_x)} {_fmt(hoof_y + 3.6 + lift * 2.0)} {_fmt(hoof_x + 4.4)} {_fmt(hoof_y + 0.6)}" '
                f'fill="none" stroke="{gold_glint}" stroke-width="1.6" stroke-linecap="round"/>'
            )
        return (
            f'<g>'
            # Muscular upper forearm + shoulder deltoid cap
            f'<ellipse cx="{_fmt(side_x)}" cy="3" rx="8.6" ry="6.2" fill="{leg_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.55)}"/>'
            f'<path d="M {_fmt(side_x - 8.0)} 2 L {_fmt(side_x + 8.0)} 2 '
            f'L {_fmt(knee_x + 5.6)} {_fmt(knee_y)} L {_fmt(knee_x - 5.6)} {_fmt(knee_y)} Z" '
            f'fill="{leg_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.78)}" stroke-linejoin="round"/>'
            # Sculpted front carpal knee cap with dynamic fold highlight
            f'<ellipse cx="{_fmt(knee_x)}" cy="{_fmt(knee_y)}" rx="{_fmt(6.2 + lift * 1.0)}" ry="{_fmt(5.0 + lift * 0.8)}" '
            f'fill="{leg_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}"/>'
            f'<path d="M {_fmt(knee_x - 3.2)} {_fmt(knee_y - 1.2)} Q {_fmt(knee_x)} {_fmt(knee_y + 1.4)} {_fmt(knee_x + 3.2)} {_fmt(knee_y - 1.2)}" '
            f'fill="none" stroke="{theme["horse_sh"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.62"/>'
            # Cannon bone
            f'<path d="M {_fmt(knee_x - 4.4)} {_fmt(knee_y + 1)} L {_fmt(knee_x + 4.4)} {_fmt(knee_y + 1)} '
            f'L {_fmt(hoof_x + 4.2)} {_fmt(hoof_y - 7)} L {_fmt(hoof_x - 4.2)} {_fmt(hoof_y - 7)} Z" '
            f'fill="{leg_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
            # Feathered fetlock flaring both sides
            f'<path d="M {_fmt(hoof_x - 4.5)} {_fmt(hoof_y - 11)} L {_fmt(hoof_x - 10.5)} {_fmt(hoof_y - 2)} '
            f'L {_fmt(hoof_x - 4.0)} {_fmt(hoof_y - 4)} L {_fmt(hoof_x + 4.0)} {_fmt(hoof_y - 4)} '
            f'L {_fmt(hoof_x + 10.5)} {_fmt(hoof_y - 2)} L {_fmt(hoof_x + 4.5)} {_fmt(hoof_y - 11)} Z" '
            f'fill="{feather_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.48)}" stroke-linejoin="round"/>'
            # Sculpted front warhorse hoof
            f'<path d="M {_fmt(hoof_x - 5.8)} {_fmt(hoof_y - 6)} L {_fmt(hoof_x + 5.8)} {_fmt(hoof_y - 6)} '
            f'L {_fmt(hoof_x + 7.2)} {_fmt(hoof_y + 3)} Q {_fmt(hoof_x)} {_fmt(hoof_y + 5.2)} {_fmt(hoof_x - 7.2)} {_fmt(hoof_y + 3)} Z" '
            f'fill="{_INK_SEPIA}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
            f'<path d="M {_fmt(hoof_x - 5.2)} {_fmt(hoof_y + 2.4)} Q {_fmt(hoof_x)} {_fmt(hoof_y + 4.0)} {_fmt(hoof_x + 5.2)} {_fmt(hoof_y + 2.4)}" '
            f'fill="none" stroke="{gold_hi}" stroke-width="1.3" stroke-linecap="round"/>'
            f'{sole_svg}'
            f'</g>'
        )

    def _hind_peek(side_x: float, lift: float) -> str:
        hock_y = 26.0 - lift * 9.0
        hy_end = 50.0 - lift * 16.0
        hx_out = side_x * (1.02 + lift * 0.08)
        return (
            f'<path d="M {_fmt(side_x - 6.2)} 2 L {_fmt(side_x + 6.2)} 2 '
            f'L {_fmt(hx_out + 4.6)} {_fmt(hock_y)} L {_fmt(hx_out - 4.6)} {_fmt(hock_y)} Z" '
            f'fill="{hind_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.62)}" stroke-linejoin="round"/>'
            f'<ellipse cx="{_fmt(hx_out)}" cy="{_fmt(hock_y)}" rx="4.8" ry="3.8" fill="{hind_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}"/>'
            f'<path d="M {_fmt(hx_out - 4.0)} {_fmt(hock_y)} L {_fmt(hx_out + 4.0)} {_fmt(hock_y)} '
            f'L {_fmt(hx_out + 3.8)} {_fmt(hy_end - 4)} L {_fmt(hx_out - 3.8)} {_fmt(hy_end - 4)} Z" '
            f'fill="{hind_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.60)}"/>'
            f'<path d="M {_fmt(hx_out - 4.8)} {_fmt(hy_end - 5)} L {_fmt(hx_out + 4.8)} {_fmt(hy_end - 5)} '
            f'L {_fmt(hx_out + 5.6)} {_fmt(hy_end + 3)} Q {_fmt(hx_out)} {_fmt(hy_end + 4.6)} {_fmt(hx_out - 5.6)} {_fmt(hy_end + 3)} Z" '
            f'fill="{_INK_SEPIA}" stroke="{ink}" stroke-width="{_fmt(sw * 0.55)}" stroke-linejoin="round"/>'
        )

    # Exact left & right bit ring coords accounting for head_toss_roll + sway_roll
    ht_rad = math.radians(head_toss_roll)
    sr_rad = math.radians(sway_roll)
    def _fr_bit_world(bx_l: float, by_l: float) -> Tuple[float, float]:
        # Rotate around head center (0, -54) then translate by (0, head_bob), then roll around (0, 0)
        rx = bx_l * math.cos(ht_rad) - (by_l + 54.0) * math.sin(ht_rad)
        ry = -54.0 + bx_l * math.sin(ht_rad) + (by_l + 54.0) * math.cos(ht_rad) + head_bob
        wx = hx + (rx * math.cos(sr_rad) - ry * math.sin(sr_rad)) * h_scale
        wy = (hy + bob) + (rx * math.sin(sr_rad) + ry * math.cos(sr_rad)) * h_scale
        return (wx, wy)
    lb_x, lb_y = _fr_bit_world(-12.5, -34.0)
    rb_x, rb_y = _fr_bit_world(12.5, -34.0)

    near_rim_fr = ""
    if not is_far:
        near_rim_fr = (
            f'<path d="M -28 -16 C -18 -26 18 -26 28 -16" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.4" stroke-linecap="round" opacity="0.62"/>'
        )
    far_veil_fr = ""
    if is_far:
        far_veil_fr = (
            f'<path d="M -30 -16 C -32 4 -22 18 -4 19 L 0 14 L 4 19 C 22 18 32 4 30 -16 '
            f'C 22 -28 -22 -28 -30 -16 Z" fill="{_PLUM_SHADOW}" opacity="0.22"/>'
        )

    horse_svg = (
        f'<g id="{uid}_hfront_{horse_idx}" '
        f'transform="translate({_fmt(hx)} {_fmt(hy + bob)}) scale({_fmt(h_scale)}) rotate({_fmt(sway_roll)})" '
        f'opacity="{"0.80" if is_far else "1"}">'
        # Hind legs peeking behind flanks
        f'{_hind_peek(-24.0, hl_lift)}'
        f'{_hind_peek(24.0, hr_lift)}'
        # Caparison & barrel flanks behind muscular chest
        f'<ellipse cx="0" cy="-10" rx="34" ry="26" fill="{cap_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.85)}"/>'
        f'<ellipse cx="0" cy="-12" rx="30" ry="21" fill="{cap_acc}" stroke="{gold_hi}" stroke-width="2.0"/>'
        # Layered billowing mane flaring on both sides with secondary phase-lag curl
        f'<path d="M -18 -56 Q {_fmt(-36 - mane_flut)} -48 {_fmt(-34 - mane_lag * 0.8)} -30 '
        f'Q {_fmt(-40 - mane_lag * 0.6)} -19 -26 -13 L -14 -24 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.62)}" stroke-linejoin="round"/>'
        f'<path d="M -17 -50 Q {_fmt(-31 - mane_flut * 0.7)} -42 {_fmt(-29 - mane_lag * 0.6)} -26" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.3" stroke-linecap="round" opacity="0.46"/>'
        f'<path d="M 18 -56 Q {_fmt(36 + mane_flut)} -48 {_fmt(34 + mane_lag * 0.8)} -30 '
        f'Q {_fmt(40 + mane_lag * 0.6)} -19 26 -13 L 14 -24 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.62)}" stroke-linejoin="round"/>'
        f'<path d="M 17 -50 Q {_fmt(31 + mane_flut * 0.7)} -42 {_fmt(29 + mane_lag * 0.6)} -26" '
        f'fill="none" stroke="{gold_glint}" stroke-width="1.3" stroke-linecap="round" opacity="0.46"/>'
        # Proud arched neck rising behind head
        f'<path d="M -22 -24 C -24 -52 -16 -72 0 -76 C 16 -72 24 -52 22 -24 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw * 0.90)}" stroke-linejoin="round"/>'
        # Forelegs in foreground
        f'{_front_foreleg(-15.5, l_lift)}'
        f'{_front_foreleg(15.5, r_lift)}'
        # Broad sculpted muscular twin-pectoral warhorse chest
        f'<path d="M -30 -16 C -32 4 -22 18 -4 19 L 0 14 L 4 19 C 22 18 32 4 30 -16 '
        f'C 22 -28 -22 -28 -30 -16 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Sculpted twin-pectoral & shoulder-deltoid warm-crayon musculature
        f'<path d="M -26 4 Q -14 17 -2 15 Q -12 12 -22 1 Z" fill="{theme["horse_sh"]}" opacity="0.44"/>'
        f'<path d="M 26 4 Q 14 17 2 15 Q 12 12 22 1 Z" fill="{theme["horse_sh"]}" opacity="0.44"/>'
        f'<ellipse cx="-13" cy="-5" rx="9.5" ry="10.5" fill="{theme["horse_hi"]}" opacity="{"0.22" if is_far else "0.54"}"/>'
        f'<ellipse cx="13" cy="-5" rx="9.5" ry="10.5" fill="{theme["horse_hi"]}" opacity="{"0.22" if is_far else "0.54"}"/>'
        f'{far_veil_fr}'
        f'{near_rim_fr}'
        f'<path d="M 0 -12 L 0 15" stroke="{theme["horse_sh"]}" stroke-width="3.0" stroke-linecap="round" opacity="0.72"/>'
        # Ornate V-shaped golden & crimson breastplate martingale + central medallion & bells
        f'<path d="M -27 -15 Q -14 2 0 11 Q 14 2 27 -15" fill="none" stroke="{ink}" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M -27 -15 Q -14 2 0 11 Q 14 2 27 -15" fill="none" stroke="{cap_main}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M -27 -15 Q -14 2 0 11 Q 14 2 27 -15" fill="none" stroke="{gold_hi}" stroke-width="2.2" stroke-dasharray="4 3" stroke-linecap="round"/>'
        f'<circle cx="0" cy="11" r="6.2" fill="{gold_glint}" stroke="{ink}" stroke-width="1.6"/>'
        f'<circle cx="0" cy="11" r="2.8" fill="{cap_main}"/>'
        f'<path d="M -4 17 L 0 26 L 4 17 Z" fill="{cap_main}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="-16" cy="1" r="3.2" fill="{gold_glint}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="16" cy="1" r="3.2" fill="{gold_glint}" stroke="{ink}" stroke-width="1.2"/>'
        # Expressive front-facing stallion head with rhythmic gallop surge & head-toss roll
        f'<g transform="translate(0 {_fmt(head_bob)}) rotate({_fmt(head_toss_roll)} 0 -54)">'
        # Lush 3-layer feather-fan kalgi crest with secondary tip-lag curl
        f'<path d="M -3 -82 C -15 -98 {_fmt(-16 + plume_sway * 0.5)} -112 {_fmt(-7 + plume_tip * 0.75)} -117 '
        f'C {_fmt(2 + plume_sway * 0.5)} -108 0 -94 1 -82 Z" '
        f'fill="{_KUMKUM}" stroke="{ink}" stroke-width="{_fmt(sw * 0.52)}" stroke-linejoin="round"/>'
        f'<path d="M 3 -82 C 15 -98 {_fmt(16 + plume_sway * 0.5)} -112 {_fmt(7 + plume_tip * 0.75)} -117 '
        f'C {_fmt(-2 + plume_sway * 0.5)} -108 0 -94 -1 -82 Z" '
        f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.56)}" stroke-linejoin="round"/>'
        f'<path d="M -2 -82 C -4 -100 {_fmt(plume_sway * 0.55)} -113 {_fmt(2 + plume_tip * 0.65)} -112 '
        f'C {_fmt(6 + plume_sway * 0.4)} -100 3 -90 2 -82 Z" '
        f'fill="{gold_glint}" stroke="{ink}" stroke-width="{_fmt(sw * 0.42)}" opacity="0.92"/>'
        # Twin pinned battle ears (swept fiercely outward-back with stride effort)
        f'<g transform="rotate({_fmt(-ear_pin_out)} -14 -77)">'
        f'<path d="M -16 -76 L -26 -93 L -8 -79 Z" fill="{theme["horse_mid"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        f'<path d="M -15 -78 L -22 -88 L -11 -79 Z" fill="{_KUMKUM if theme["emblem"] == "spiked" else theme["horse_hi"]}" opacity="0.60"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(ear_pin_out)} 14 -77)">'
        f'<path d="M 16 -76 L 26 -93 L 8 -79 Z" fill="{theme["horse_mid"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.68)}" stroke-linejoin="round"/>'
        f'<path d="M 15 -78 L 22 -88 L 11 -79 Z" fill="{_KUMKUM if theme["emblem"] == "spiked" else theme["horse_hi"]}" opacity="0.60"/>'
        f'</g>'
        # Sculpted front equine head (broad brow tapering to expressive muzzle)
        f'<path d="M -16 -78 C -10 -84 10 -84 16 -78 C 20 -70 18 -58 14 -48 '
        f'L 12 -32 C 11 -24 5 -21 0 -21 C -5 -21 -11 -24 -12 -32 L -14 -48 '
        f'C -18 -58 -20 -70 -16 -78 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw * 0.92)}" stroke-linejoin="round"/>'
        # Sculpted facial-crest & cheekbone crayon contour shading
        f'<path d="M -14 -52 L -11 -36" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.0" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M 14 -52 L 11 -36" fill="none" stroke="{theme["horse_sh"]}" stroke-width="2.0" stroke-linecap="round" opacity="0.55"/>'
        # Golden royal chamfron plate down forehead & nose bridge
        f'<path d="M -6 -76 L 6 -76 L 4 -40 L 0 -35 L -4 -40 Z" '
        f'fill="{gold_hi}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-76" r="5.0" fill="{gold_glint}" stroke="{ink}" stroke-width="1.6"/>'
        f'<circle cx="0" cy="-76" r="2.2" fill="{cap_main}"/>'
        # Braided golden bridle straps & glinting snaffle bit-rings
        f'<path d="M -16 -68 Q 0 -72 16 -68" fill="none" stroke="{gold_glint}" stroke-width="2.4" stroke-dasharray="3 2"/>'
        f'<path d="M -11 -38 Q 0 -34 11 -38" fill="none" stroke="{gold_glint}" stroke-width="2.4"/>'
        f'<line x1="-15" y1="-64" x2="-12" y2="-36" stroke="{gold_hi}" stroke-width="2.2"/>'
        f'<line x1="15" y1="-64" x2="12" y2="-36" stroke="{gold_hi}" stroke-width="2.2"/>'
        f'{_build_bit_ring_glint_svg(-12.5, -34.0, 3.8, phase, horse_idx, ink, gold_hi, gold_glint, is_far=is_far)}'
        f'{_build_bit_ring_glint_svg(12.5, -34.0, 3.8, phase + 0.8, horse_idx + 1, ink, gold_hi, gold_glint, is_far=is_far)}'
        # Fierce forward-gazing stallion eyes with V-angled battle brows & warm cream glints
        f'<ellipse cx="-12.5" cy="-60" rx="3.6" ry="2.6" fill="{_IVORY_HI}" stroke="{ink}" stroke-width="1.35"/>'
        f'<circle cx="-12.1" cy="-60" r="1.7" fill="{_TERRACOTTA if theme["emblem"] == "spiked" else _INK}"/>'
        f'<circle cx="-12.6" cy="-60.7" r="0.7" fill="{_WARM_CREAM}"/>'
        f'<path d="M -16.5 -64.5 L -8.5 -61.8" fill="none" stroke="{ink}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<ellipse cx="12.5" cy="-60" rx="3.6" ry="2.6" fill="{_IVORY_HI}" stroke="{ink}" stroke-width="1.35"/>'
        f'<circle cx="12.1" cy="-60" r="1.7" fill="{_TERRACOTTA if theme["emblem"] == "spiked" else _INK}"/>'
        f'<circle cx="12.6" cy="-60.7" r="0.7" fill="{_WARM_CREAM}"/>'
        f'<path d="M 16.5 -64.5 L 8.5 -61.8" fill="none" stroke="{ink}" stroke-width="2.0" stroke-linecap="round"/>'
        # Wide flared nostrils with warm inner terracotta flush & outer wing highlights
        f'<ellipse cx="-5.5" cy="-30" rx="{_fmt(2.7 * nostril_flare)}" ry="{_fmt(3.3 * nostril_flare)}" '
        f'transform="rotate(16 -5.5 -30)" fill="{_KUMKUM}" stroke="{ink}" stroke-width="0.9"/>'
        f'<ellipse cx="-5.3" cy="-29.8" rx="{_fmt(1.6 * nostril_flare)}" ry="{_fmt(2.1 * nostril_flare)}" '
        f'transform="rotate(16 -5.3 -29.8)" fill="{_INK_SEPIA}"/>'
        f'<ellipse cx="5.5" cy="-30" rx="{_fmt(2.7 * nostril_flare)}" ry="{_fmt(3.3 * nostril_flare)}" '
        f'transform="rotate(-16 5.5 -30)" fill="{_KUMKUM}" stroke="{ink}" stroke-width="0.9"/>'
        f'<ellipse cx="5.3" cy="-29.8" rx="{_fmt(1.6 * nostril_flare)}" ry="{_fmt(2.1 * nostril_flare)}" '
        f'transform="rotate(-16 5.3 -29.8)" fill="{_INK_SEPIA}"/>'
        + (f'<ellipse cx="-10.5" cy="-26" rx="4.2" ry="2.1" fill="{_WARM_CREAM}" opacity="{_fmt((nostril_flare - 1.15) * 1.2)}"/><ellipse cx="10.5" cy="-26" rx="4.2" ry="2.1" fill="{_WARM_CREAM}" opacity="{_fmt((nostril_flare - 1.15) * 1.2)}"/>' if (not is_far and nostril_flare > 1.18) else "")
        + f'<path d="M -4 -24 Q 0 -22.5 4 -24" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>'
        f'</g>'
        f'</g>'
    )
    return horse_svg, (lb_x, lb_y), (rb_x, rb_y), striking_hooves


def _build_flag_dhwaja_svg(
    pole_x: float,
    pole_bot_y: float,
    pole_top_y: float,
    t: float,
    theme: Dict[str, str],
    uid: str,
    banner_emblem: Optional[str] = None,
) -> str:
    """
    Tall golden-tipped sacred war-dhwaja staff with multi-wave fluttering cloth
    (Hanuman Kapi-dhwaja, Garuda Garuda-dhwaja, Kaurava Naga-dhwaja, Asura
    Serpent-dhwaja) and braided golden tassels streaming opposite chariot motion.
    """
    pole_x = _finite_float(pole_x, -198.0)
    pole_bot_y = _finite_float(pole_bot_y, -96.0)
    pole_top_y = _finite_float(pole_top_y, -338.0)
    t = _finite_float(t, 0.0)

    # Multi-wave traveling wind harmonics streaming opposite forward motion (-x)
    w_base = t * 2.0 * math.pi * 3.0

    def _wave(u: float, phase_shift: float = 0.0) -> float:
        amp = (u ** 1.0)
        return (
            amp * 17.5 * math.sin(w_base - u * 4.4 + phase_shift)
            + amp * 5.8 * math.sin(w_base * 2.0 - u * 7.8 + phase_shift * 1.0)
        )

    y_top = pole_top_y + 14.0
    y_bot = pole_top_y + 94.0
    flag_len = 166.0

    def _top_pt(u: float) -> Tuple[float, float]:
        x = pole_x - flag_len * u
        taper = (y_bot - y_top) * 0.34 * (u ** 1.25)
        return (x, y_top + taper + _wave(u, 0.0))

    def _bot_pt(u: float) -> Tuple[float, float]:
        x = pole_x - flag_len * u
        taper = (y_bot - y_top) * 0.32 * (u ** 1.25)
        return (x, y_bot - taper + _wave(u, -0.35))

    emb_raw = (banner_emblem or theme.get("emblem", "hanuman")).strip().lower()
    emb_kind = emb_raw if emb_raw in ("hanuman", "garuda", "serpent", "asura_serpent", "spiked", "solar") else theme.get("emblem", "hanuman")
    is_forked = emb_kind in ("spiked", "asura_serpent")

    # Sample smooth multi-wave S-curve points along top & bottom edges
    t0 = _top_pt(0.0)
    t1 = _top_pt(0.22)
    t2 = _top_pt(0.45)
    t3 = _top_pt(0.68)
    t4 = _top_pt(0.86)
    tip_u = (pole_x - flag_len, (y_top + y_bot) * 0.48 + _wave(1.0, -0.15))

    b0 = _bot_pt(0.0)
    b1 = _bot_pt(0.22)
    b2 = _bot_pt(0.45)
    b3 = _bot_pt(0.68)
    b4 = _bot_pt(0.86)

    if is_forked:
        # Twin-forked Asura swallowtail war banner streaming opposite motion
        top_tip = (pole_x - flag_len * 1.02, _top_pt(1.0)[1] - 6.0)
        bot_tip = (pole_x - flag_len * 0.98, _bot_pt(1.0)[1] + 8.0)
        fork_v = (pole_x - flag_len * 0.78, (top_tip[1] + bot_tip[1]) * 0.50)
        flag_d = (
            f"M {_fmt(t0[0])} {_fmt(t0[1])} "
            f"C {_fmt(t1[0])} {_fmt(t1[1])} {_fmt(t2[0])} {_fmt(t2[1])} {_fmt(t3[0])} {_fmt(t3[1])} "
            f"Q {_fmt(t4[0])} {_fmt(t4[1])} {_fmt(top_tip[0])} {_fmt(top_tip[1])} "
            f"L {_fmt(fork_v[0])} {_fmt(fork_v[1])} "
            f"L {_fmt(bot_tip[0])} {_fmt(bot_tip[1])} "
            f"Q {_fmt(b4[0])} {_fmt(b4[1])} {_fmt(b3[0])} {_fmt(b3[1])} "
            f"C {_fmt(b2[0])} {_fmt(b2[1])} {_fmt(b1[0])} {_fmt(b1[1])} {_fmt(b0[0])} {_fmt(b0[1])} Z"
        )
        tassel_anchors = [top_tip, bot_tip]
    else:
        flag_d = (
            f"M {_fmt(t0[0])} {_fmt(t0[1])} "
            f"C {_fmt(t1[0])} {_fmt(t1[1])} {_fmt(t2[0])} {_fmt(t2[1])} {_fmt(t3[0])} {_fmt(t3[1])} "
            f"Q {_fmt(t4[0])} {_fmt(t4[1])} {_fmt(tip_u[0])} {_fmt(tip_u[1])} "
            f"Q {_fmt(b4[0])} {_fmt(b4[1])} {_fmt(b3[0])} {_fmt(b3[1])} "
            f"C {_fmt(b2[0])} {_fmt(b2[1])} {_fmt(b1[0])} {_fmt(b1[1])} {_fmt(b0[0])} {_fmt(b0[1])} Z"
        )
        tassel_anchors = [tip_u, (b3[0], b3[1])]

    # Inner golden brocade trim & traveling-wave cloth fold shading
    trim_top = (
        f"M {_fmt(t0[0] - 5)} {_fmt(t0[1] + 6)} "
        f"C {_fmt(t1[0])} {_fmt(t1[1] + 5)} {_fmt(t2[0])} {_fmt(t2[1] + 5)} {_fmt(t3[0])} {_fmt(t3[1] + 4)}"
    )
    trim_bot = (
        f"M {_fmt(b0[0] - 5)} {_fmt(b0[1] - 6)} "
        f"C {_fmt(b1[0])} {_fmt(b1[1] - 5)} {_fmt(b2[0])} {_fmt(b2[1] - 5)} {_fmt(b3[0])} {_fmt(b3[1] - 4)}"
    )
    fold1_t, fold1_b = _top_pt(0.46), _bot_pt(0.44)
    fold2_t, fold2_b = _top_pt(0.72), _bot_pt(0.70)
    cloth_accents = (
        # Traveling-wave shadow trough & sunlit crest folds
        f'<path d="M {_fmt(fold1_t[0])} {_fmt(fold1_t[1] + 5)} '
        f'Q {_fmt(fold1_t[0] - 11.0)} {_fmt((fold1_t[1] + fold1_b[1]) * 0.5)} {_fmt(fold1_b[0] + 4.0)} {_fmt(fold1_b[1] - 5)}" '
        f'fill="none" stroke="{_SHADOW_AMBIENT}" stroke-width="5.0" stroke-linecap="round" opacity="0.22"/>'
        f'<path d="M {_fmt(fold2_t[0])} {_fmt(fold2_t[1] + 4)} '
        f'Q {_fmt(fold2_t[0] - 9.0)} {_fmt((fold2_t[1] + fold2_b[1]) * 0.5)} {_fmt(fold2_b[0] + 3.0)} {_fmt(fold2_b[1] - 4)}" '
        f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="3.4" stroke-linecap="round" opacity="0.34"/>'
        # Inner gilded brocade border stitching
        f'<path d="{trim_top}" fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.8" stroke-dasharray="5 3" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="{trim_bot}" fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.8" stroke-dasharray="5 3" stroke-linecap="round" opacity="0.78"/>'
    )

    # Streaming golden tassels opposite motion (-x) with phase-lagged wave flutter
    def _golden_tassel(ax: float, ay: float, length: float, lag: float, fringe_col: str) -> str:
        c1x = ax - length * 0.48
        c1y = ay + math.sin(w_base - 3.6 - lag) * 7.5
        ex = ax - length
        ey = ay + math.sin(w_base - 4.7 - lag) * 12.5
        return (
            f'<path d="M {_fmt(ax)} {_fmt(ay)} Q {_fmt(c1x)} {_fmt(c1y)} {_fmt(ex)} {_fmt(ey)}" '
            f'fill="none" stroke="{_INK}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M {_fmt(ax)} {_fmt(ay)} Q {_fmt(c1x)} {_fmt(c1y)} {_fmt(ex)} {_fmt(ey)}" '
            f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.0" stroke-linecap="round"/>'
            # Carved golden tassel bead + flaring silk fringe
            f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="3.4" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.2"/>'
            f'<path d="M {_fmt(ex - 2.0)} {_fmt(ey - 2.2)} L {_fmt(ex - 13.0)} {_fmt(ey - 5.2)} '
            f'L {_fmt(ex - 10.5)} {_fmt(ey)} L {_fmt(ex - 13.5)} {_fmt(ey + 5.2)} L {_fmt(ex - 2.0)} {_fmt(ey + 2.2)} Z" '
            f'fill="{fringe_col}" stroke="{_INK}" stroke-width="1.1" stroke-linejoin="round"/>'
        )

    tassels_parts: List[str] = []
    # Main fly-edge streaming golden tassels
    ax0, ay0 = tassel_anchors[0]
    tassels_parts.append(_golden_tassel(ax0, ay0 - 2.0, 26.0, 0.0, theme["metal_hi"]))
    tassels_parts.append(_golden_tassel(ax0, ay0 + 3.0, 21.0, 0.55, theme["flag_border"]))
    ax1, ay1 = tassel_anchors[1]
    tassels_parts.append(_golden_tassel(ax1, ay1, 22.0, 0.95, theme["metal_hi"]))
    # Hoist collar fluttering golden ribbon streaming just below finial
    hx_c, hy_c = pole_x - 2.0, pole_top_y + 16.0
    tassels_parts.append(_golden_tassel(hx_c, hy_c, 28.0, -1.2, _GOLD_BRIGHT))
    tassels_svg = "".join(tassels_parts)

    # Sacred faction emblem centered cleanly in the hoist-mid cloth panel
    ex = pole_x - flag_len * 0.34
    ey = (_top_pt(0.34)[1] + _bot_pt(0.34)[1]) * 0.50
    emblem_tilt = (_top_pt(0.42)[1] - _top_pt(0.26)[1]) * 0.85
    ecol = theme["emblem_col"]

    if emb_kind == "hanuman":
        # Hanuman Kapi-dhwaja: heroic leaping Hanuman with raised golden gada & arched tail
        emblem_svg = (
            f'<g transform="translate({_fmt(ex)} {_fmt(ey)}) rotate({_fmt(emblem_tilt)})">'
            f'<circle cx="0" cy="-2" r="21" fill="{_GOLD_GLINT}" opacity="0.28"/>'
            # Sweeping curved monkey tail arching overhead
            f'<path d="M -8 7 C -22 2 -23 -14 -12 -21 C -4 -25 4 -22 6 -16" '
            f'fill="none" stroke="{ecol}" stroke-width="3.6" stroke-linecap="round"/>'
            # Heroic leaping torso & lunging legs
            f'<path d="M -4 -6 Q 6 -5 10 5 L 17 13 L 10 15 L 4 8 L -3 14 L -10 11 L -5 3 Z" '
            f'fill="{ecol}" stroke="{_INK}" stroke-width="1.3" stroke-linejoin="round"/>'
            # Crowned Hanuman head
            f'<circle cx="2" cy="-11" r="6.2" fill="{ecol}" stroke="{_INK}" stroke-width="1.3"/>'
            f'<path d="M -2 -16 L 2 -22 L 6 -16 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.1"/>'
            # Raised heroic arm holding golden gada (mace)
            f'<path d="M 6 -4 L 16 -13" stroke="{ecol}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<line x1="12" y1="-8" x2="22" y2="-19" stroke="{_INK}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="23" cy="-20" r="4.6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.3"/>'
            f'</g>'
        )
    elif emb_kind == "garuda":
        # Garuda-dhwaja: sweeping divine eagle wings, proud beaked crest & soaring talons
        emblem_svg = (
            f'<g transform="translate({_fmt(ex)} {_fmt(ey)}) rotate({_fmt(emblem_tilt)})">'
            f'<circle cx="0" cy="-1" r="20" fill="{_SOLAR_HALO}" opacity="0.26"/>'
            # Sweeping outspread left & right Garuda wings with sculpted feather tips
            f'<path d="M -2 -2 C -10 -16 -22 -18 -27 -8 C -20 -6 -16 -2 -22 3 '
            f'C -14 4 -10 4 -4 6 Z" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<path d="M 2 -2 C 10 -16 22 -18 27 -8 C 20 -6 16 -2 22 3 '
            f'C 14 4 10 4 4 6 Z" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="1.4" stroke-linejoin="round"/>'
            # Sculpted central Garuda torso & tail fan
            f'<path d="M -5 -4 L 0 -14 L 5 -4 L 6 10 L 0 17 L -6 10 Z" '
            f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.4" stroke-linejoin="round"/>'
            # Proud eagle head, crown & hooked golden beak
            f'<circle cx="0" cy="-12" r="5.0" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="1.3"/>'
            f'<path d="M 4 -13 L 11 -11 L 5 -8 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.1"/>'
            f'<path d="M -3 -16 L 0 -22 L 3 -16 Z" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="1.0"/>'
            f'<circle cx="1.5" cy="-12.5" r="1.2" fill="{_INK}"/>'
            f'</g>'
        )
    elif emb_kind in ("spiked", "asura_serpent"):
        # Asura Serpent-dhwaja: coiled multi-hooded bronze-ember Naga serpent with forked tongue
        emblem_svg = (
            f'<g transform="translate({_fmt(ex)} {_fmt(ey)}) rotate({_fmt(emblem_tilt)})">'
            # Coiled serpentine body
            f'<path d="M -18 11 C -10 18 12 16 12 6 C 12 -4 -12 -2 -10 -11 C -8 -18 6 -19 10 -11" '
            f'fill="none" stroke="{_INK}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="M -18 11 C -10 18 12 16 12 6 C 12 -4 -12 -2 -10 -11 C -8 -18 6 -19 10 -11" '
            f'fill="none" stroke="{ecol}" stroke-width="4.2" stroke-linecap="round"/>'
            # Flared Asura cobra hood
            f'<path d="M 2 -14 C 5 -23 17 -23 20 -14 C 21 -8 15 -4 11 -6 C 7 -4 1 -8 2 -14 Z" '
            f'fill="{ecol}" stroke="{_INK}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<path d="M 7 -15 Q 11 -19 15 -15" fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.4"/>'
            f'<circle cx="8.5" cy="-12" r="1.4" fill="{_SOLAR_HALO}"/>'
            f'<circle cx="13.5" cy="-12" r="1.4" fill="{_SOLAR_HALO}"/>'
            # Forked crimson-gold tongue
            f'<path d="M 19 -11 L 25 -13 M 22 -12 L 26 -9" stroke="{_VERMILION}" stroke-width="1.5" stroke-linecap="round"/>'
            f'</g>'
        )
    elif emb_kind == "serpent":
        # Royal Kaurava Naga-dhwaja: coiled golden hooded cobra
        emblem_svg = (
            f'<g transform="translate({_fmt(ex)} {_fmt(ey)}) rotate({_fmt(emblem_tilt)})">'
            f'<path d="M -16 11 C -9 17 11 15 11 5 C 11 -5 -11 -3 -9 -11 C -7 -18 7 -18 11 -10" '
            f'fill="none" stroke="{_INK}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M -16 11 C -9 17 11 15 11 5 C 11 -5 -11 -3 -9 -11 C -7 -18 7 -18 11 -10" '
            f'fill="none" stroke="{ecol}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<path d="M 4 -14 C 7 -22 17 -22 19 -14 C 19 -8 14 -5 11 -7 C 8 -5 3 -8 4 -14 Z" '
            f'fill="{ecol}" stroke="{_INK}" stroke-width="1.4"/>'
            f'<circle cx="11.5" cy="-13" r="1.6" fill="{_KUMKUM}"/>'
            f'<path d="M 18 -12 L 24 -14 M 21 -13 L 25 -10" stroke="{_GOLD_GLINT}" stroke-width="1.4" stroke-linecap="round"/>'
            f'</g>'
        )
    else:
        # Radiant 12-rayed Suryavansha solar disk (kept for explicit banner_emblem='solar')
        rays = []
        for i in range(12):
            a = math.radians(i * 30.0)
            r1, r2 = 10.5, 17.5
            rays.append(
                f'<line x1="{_fmt(r1 * math.cos(a))}" y1="{_fmt(r1 * math.sin(a))}" '
                f'x2="{_fmt(r2 * math.cos(a))}" y2="{_fmt(r2 * math.sin(a))}" '
                f'stroke="{ecol}" stroke-width="2.2" stroke-linecap="round"/>'
            )
        emblem_svg = (
            f'<g transform="translate({_fmt(ex)} {_fmt(ey)})">'
            f'{"".join(rays)}'
            f'<circle cx="0" cy="0" r="8.8" fill="{ecol}" stroke="{_EMBER_VERM}" stroke-width="1.6"/>'
            f'</g>'
        )

    # Golden kalasha finial spearhead at top of flagstaff
    finial_svg = (
        f'<circle cx="{_fmt(pole_x)}" cy="{_fmt(pole_top_y + 10)}" r="6.8" '
        f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2"/>'
        f'<circle cx="{_fmt(pole_x - 1.5)}" cy="{_fmt(pole_top_y + 8.5)}" r="2.2" fill="{_SOLAR_HALO}" opacity="0.85"/>'
        f'<path d="M {_fmt(pole_x - 6)} {_fmt(pole_top_y + 4)} '
        f'L {_fmt(pole_x)} {_fmt(pole_top_y - 20)} '
        f'L {_fmt(pole_x + 6)} {_fmt(pole_top_y + 4)} Z" '
        f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )

    return (
        f'<g id="{uid}_dhwaja">'
        f'{tassels_svg}'
        # Multi-wave pennant cloth
        f'<path d="{flag_d}" fill="{theme["flag_main"]}" stroke="{theme["flag_border"]}" '
        f'stroke-width="4.2" stroke-linejoin="round"/>'
        f'{cloth_accents}'
        f'<path d="{flag_d}" fill="none" stroke="{_INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'{emblem_svg}'
        # Flagstaff pole
        f'<line x1="{_fmt(pole_x)}" y1="{_fmt(pole_bot_y)}" x2="{_fmt(pole_x)}" y2="{_fmt(pole_top_y + 10)}" '
        f'stroke="{_INK}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<line x1="{_fmt(pole_x)}" y1="{_fmt(pole_bot_y)}" x2="{_fmt(pole_x)}" y2="{_fmt(pole_top_y + 10)}" '
        f'stroke="{theme["metal_mid"]}" stroke-width="4.5" stroke-linecap="round"/>'
        f'{finial_svg}'
        f'</g>'
    )


def _build_crayon_dust_cloud_svg(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    uid: str,
    seed: int = 1,
    is_far: bool = False,
    preset: str = "hoof_gallop_billow",
) -> str:
    """
    Restrained low-profile Shin-chan warm-crayon scalloped wheel & ground dust
    ribbon trailing strictly behind the wheel contact patch so gilded chariot
    wheels, spokes, horse legs, and feathered fetlocks remain crisp and unobstructed.
    """
    cx = _finite_float(cx, -120.0)
    cy = _finite_float(cy, 2.0)
    t = _finite_float(t, 0.0)
    sc = max(0.28, min(MAX_DUST_SCALE, _finite_float(scale, MAX_DUST_SCALE))) * (0.76 if is_far else 0.92)
    c_main = _FIBER_OCHRE if is_far else _SANDSTONE
    c_hi = _AGED_PARCHMENT if is_far else _MORNING_HAZE
    c_clod = _BARK_UMBER if is_far else _DARK_WOOD
    base_op = 0.42 if is_far else 0.64
    sw = max(0.88, 1.28 * sc)

    parts: List[str] = []
    # 3 staggered low-profile scalloped ground puffs drifting behind (-x) the wheel (MAX_DUST_SCALE capped)
    for i in range(3):
        frac = (t * 2.2 + i * 0.33 + _hash01(seed * 19 + i) * 0.14) % 1.0
        ox = cx - (18.0 + frac * 82.0 + i * 9.5) * sc
        oy = cy + 3.0 * sc - math.sin(frac * math.pi) * 3.2 * sc
        w = (15.0 + frac * 13.0) * sc
        h = (4.8 + math.sin(frac * math.pi) * 5.6) * sc  # strictly low-profile (<= ~10.4*sc)
        op = math.sin(frac * math.pi) * base_op
        if op <= 0.06:
            continue
        parts.append(
            f'<g opacity="{_fmt(op)}">'
            f'<path d="M {_fmt(ox - w)} {_fmt(oy + 1.5 * sc)} '
            f'C {_fmt(ox - w * 1.04)} {_fmt(oy - h * 0.72)} {_fmt(ox - w * 0.46)} {_fmt(oy - h * 1.12)} {_fmt(ox - w * 0.10)} {_fmt(oy - h * 0.76)} '
            f'C {_fmt(ox + w * 0.18)} {_fmt(oy - h * 1.18)} {_fmt(ox + w * 0.74)} {_fmt(oy - h * 0.92)} {_fmt(ox + w * 0.86)} {_fmt(oy - h * 0.38)} '
            f'C {_fmt(ox + w * 1.08)} {_fmt(oy - h * 0.20)} {_fmt(ox + w * 1.02)} {_fmt(oy + 1.8 * sc)} {_fmt(ox + w * 0.66)} {_fmt(oy + 2.0 * sc)} Z" '
            f'fill="{c_main}" stroke="{_INK_SCENERY}" stroke-width="{_fmt(sw * 0.75)}" stroke-linejoin="round"/>'
            f'<path d="M {_fmt(ox - w * 0.48)} {_fmt(oy + 0.4 * sc)} '
            f'C {_fmt(ox - w * 0.40)} {_fmt(oy - h * 0.68)} {_fmt(ox + w * 0.24)} {_fmt(oy - h * 0.78)} {_fmt(ox + w * 0.48)} {_fmt(oy - h * 0.18)} '
            f'Q {_fmt(ox)} {_fmt(oy + 1.0 * sc)} {_fmt(ox - w * 0.48)} {_fmt(oy + 0.4 * sc)} Z" '
            f'fill="{c_hi}" opacity="0.78"/>'
            f'<line x1="{_fmt(ox - w * 0.65)}" y1="{_fmt(oy - h * 0.35)}" '
            f'x2="{_fmt(ox - w * 1.48)}" y2="{_fmt(oy - h * 0.42)}" '
            f'stroke="{_INK_SCENERY}" stroke-width="{_fmt(sw * 0.58)}" stroke-linecap="round" opacity="0.48"/>'
            f'<polygon points="{_fmt(ox - w * 0.75)},{_fmt(oy - h * 0.92)} '
            f'{_fmt(ox - w * 0.62)},{_fmt(oy - h * 1.12)} {_fmt(ox - w * 0.56)},{_fmt(oy - h * 0.78)}" '
            f'fill="{c_clod}" opacity="0.72"/>'
            f'</g>'
        )
    return f'<g id="{uid}_dust_{seed}">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# Public API 1: draw_war_chariot_ratha
# ---------------------------------------------------------------------------


def _sanitize_warm_hex(val: object, default: str) -> str:
    """Validate #RRGGBB and enforce warm-crayon gamut (no pure black/white, neon, or cold cyan)."""
    import colorsys as _cs, re as _re
    s = str(val or "").strip().lower()
    if not _re.fullmatch(r"#[0-9a-f]{6}", s):
        return default
    r, g, b = int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)
    if (r == 0 and g == 0 and b == 0) or (r == 255 and g == 255 and b == 255):
        return default
    h, sat, v = _cs.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    if 175.0 <= h_deg <= 205.0 and sat > 0.55:
        return default
    if sat > 0.92 and v > 0.92 and (g > 240 or b > 240):
        return default
    return s

def _build_archer_drawn_bow_svg(
    t: float,
    theme: Dict[str, str],
    uid: str,
    arrow_color: str = _DIVINE_AMBER,
    bow_draw: float = 0.5,
) -> str:
    """
    Render the warrior's extended bow hand, curved war-bow (dhanush), taut string,
    and nocked glowing arrow anchored cleanly at local (-34, -184) inside the
    chariot compartment (below canopy eaves, above front parapet).
    """
    pull = max(0.0, min(1.0, bow_draw))
    string_x = -62.0 - pull * 16.0
    bow_hand_x = -34.0
    bow_hand_y = -184.0
    tip_glow_r = 4.5 + pull * 5.5
    arrow_color = _sanitize_warm_hex(arrow_color, _DIVINE_AMBER)
    return (
        f'<g id="{uid}_archer_bow">'
        # Forearm reaching forward from rider chest toward bow grip
        f'<path d="M -92 -178 Q -64 -184 {_fmt(bow_hand_x - 4)} {_fmt(bow_hand_y)}" '
        f'fill="none" stroke="{_INK}" stroke-width="11.5" stroke-linecap="round"/>'
        f'<path d="M -92 -178 Q -64 -184 {_fmt(bow_hand_x - 4)} {_fmt(bow_hand_y)}" '
        f'fill="none" stroke="{theme["cloth_main"]}" stroke-width="6.8" stroke-linecap="round"/>'
        # Taut bowstring pulled back to draw hand
        f'<polyline points="-58,-228 {_fmt(string_x)},{_fmt(bow_hand_y)} -58,-140" '
        f'fill="none" stroke="{_IVORY_HI}" stroke-width="2.2" stroke-linejoin="round"/>'
        # Curved ornate Indian war bow (kodanda / sharanga)
        f'<path d="M -58 -228 C -30 -216 -24 -198 -34 -184 C -24 -170 -30 -152 -58 -140" '
        f'fill="none" stroke="{_INK}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="M -58 -228 C -30 -216 -24 -198 -34 -184 C -24 -170 -30 -152 -58 -140" '
        f'fill="none" stroke="{theme["metal_hi"]}" stroke-width="5.2" stroke-linecap="round"/>'
        # Bow grip hand & golden bracer
        f'<circle cx="{_fmt(bow_hand_x)}" cy="{_fmt(bow_hand_y)}" r="6.8" '
        f'fill="{_TAN_BASE}" stroke="{_INK}" stroke-width="2.2"/>'
        # Nocked arrow shaft & glowing tip when drawing/firing
        f'<line x1="{_fmt(string_x)}" y1="{_fmt(bow_hand_y)}" x2="{_fmt(bow_hand_x + 26.0)}" y2="{_fmt(bow_hand_y - 4.0)}" '
        f'stroke="{_INK}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<line x1="{_fmt(string_x)}" y1="{_fmt(bow_hand_y)}" x2="{_fmt(bow_hand_x + 26.0)}" y2="{_fmt(bow_hand_y - 4.0)}" '
        f'stroke="{arrow_color}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<polygon points="{_fmt(bow_hand_x + 24.0)},{_fmt(bow_hand_y - 9.0)} '
        f'{_fmt(bow_hand_x + 38.0)},{_fmt(bow_hand_y - 5.0)} '
        f'{_fmt(bow_hand_x + 24.0)},{_fmt(bow_hand_y + 1.0)}" '
        f'fill="{arrow_color}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<circle cx="{_fmt(bow_hand_x + 30.0)}" cy="{_fmt(bow_hand_y - 4.5)}" r="{_fmt(tip_glow_r)}" '
        f'fill="{_SOLAR_HALO}" opacity="{_fmt(0.35 + pull * 0.50)}"/>'
        f'</g>'
    )


def _build_chariot_34_view(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    fac: str,
    theme: Dict[str, str],
    num_horses: int,
    flip_x: float,
    rider_svg: str,
    charioteer_svg: str,
    dust: bool,
    u: str,
    defs_svg: str,
    show_archer_bow: bool,
    bow_draw: float,
    arrow_color: str,
    banner_emblem: Optional[str] = None,
) -> str:
    """Heroic 2.5D 3/4-perspective Indian war chariot with fanned 4-horse team."""
    chassis_bob = _compute_chassis_bob(t)
    chassis_pitch = _compute_chassis_pitch(t) * 0.85
    wheel_rot = (t * 1080.0) % 360.0

    # Ground shadow spanning chariot & fanned 3/4 horse team
    shadow_svg = (
        f'<ellipse cx="26" cy="6" rx="250" ry="24" fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'<ellipse cx="-95" cy="7" rx="95" ry="15" fill="{_SHADOW_AMBIENT}" opacity="0.26"/>'
    )

    far_dust_svg = ""
    if dust:
        far_dust_svg = _build_crayon_dust_cloud_svg(
            -98, -6, t + 0.08, min(MAX_DUST_SCALE, 0.56), u, seed=11, is_far=True, preset="hoof_trot_puff"
        )

    # Foreshortened far wheel tucked behind hull
    far_wheel_svg = (
        f'<g transform="translate(-76 -76) scale(0.76 0.92)">'
        f'{_build_wheel_svg(0, 0, 62.0, wheel_rot + 18.0, theme, u + "_34f", is_far=True)}'
        f'</g>'
    )

    # Staggered 3/4 horse fan (back-to-front depth sorting: far-outer -> near-outer)
    if num_horses == 0:
        horse_specs: List[Tuple[float, float, float, float, int, bool]] = []
    elif num_horses == 1:
        horse_specs = [(158.0, -56.0, 0.00, 1.00, 0, False)]
    elif num_horses == 2:
        horse_specs = [
            (136.0, -78.0, 2.35, 0.84, 1, True),
            (176.0, -56.0, 0.00, 1.00, 0, False),
        ]
    elif num_horses == 3:
        horse_specs = [
            (126.0, -82.0, 4.10, 0.80, 2, True),
            (162.0, -68.0, 1.95, 0.91, 1, False),
            (196.0, -52.0, 0.00, 1.02, 0, False),
        ]
    elif num_horses == 4:
        # Exact 4-quadrant staggered gallop phases (0, pi/2, pi, 3pi/2)
        horse_specs = [
            (114.0, -92.0, 1.5 * math.pi, 0.75, 3, True),
            (148.0, -79.0, 0.5 * math.pi, 0.83, 2, True),
            (180.0, -62.0, math.pi, 0.96, 1, False),
            (216.0, -48.0, 0.0, 1.05, 0, False),
        ]
    else:
        horse_specs = []
        for k in range(num_horses):
            frac = k / max(1, num_horses - 1)
            horse_specs.append((
                112.0 + frac * 102.0,
                -88.0 + frac * 38.0,
                ((num_horses - 1 - k) * 1.57) % (2.0 * math.pi),
                0.76 + frac * 0.27,
                num_horses - 1 - k,
                frac < 0.48,
            ))

    far_horses_svg: List[str] = []
    near_horses_svg: List[str] = []
    bridle_pts: List[Tuple[float, float]] = []
    hoof_dust_parts: List[str] = []

    for hx, hy, ph, hsc, idx, is_f in horse_specs:
        h_svg, bp, strikes = _build_horse_34_svg(hx, hy, t, ph, hsc, theme, u, idx, is_far=is_f)
        if is_f:
            far_horses_svg.append(h_svg)
        else:
            near_horses_svg.append(h_svg)
        bridle_pts.append(bp)
        if dust:
            for si, (shx, shy, simp) in enumerate(strikes):
                hoof_dust_parts.append(
                    _build_hoof_contact_dust_svg(shx, shy, simp, min(MAX_DUST_SCALE, hsc * 0.62), u, seed=idx * 10 + si + 30, is_far=is_f)
                )

    # Angled 3/4 chariot rear pillars, occupants & flagstaff
    rear_pillars_svg = (
        f'<g id="{u}_34_back">'
        f'<polygon points="-182,-86 -26,-86 4,-104 -158,-104" fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.5"/>'
        f'<rect x="-164" y="-238" width="11" height="142" rx="3" fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.3"/>'
        f'<rect x="-32" y="-236" width="11" height="140" rx="3" fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.3"/>'
        f'<path d="M -164 -234 Q -98 -216 -32 -232 L -32 -208 Q -98 -196 -164 -210 Z" '
        f'fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="2.1" opacity="0.88"/>'
        f'</g>'
    )
    occupants_parts: List[str] = []
    if rider_svg:
        occupants_parts.append(f'<g id="{u}_rider_slot" clip-path="url(#{u}_rider_clip)">{rider_svg}</g>')
    if charioteer_svg:
        occupants_parts.append(f'<g id="{u}_charioteer_slot" clip-path="url(#{u}_rider_clip)">{charioteer_svg}</g>')
    dhwaja_svg = _build_flag_dhwaja_svg(-178.0, -96.0, -336.0, t, theme, u, banner_emblem=banner_emblem)

    # 3/4 Chariot hull showing both recessed side wall + curved lotus-embossed front prow
    chariot_hull_svg = (
        f'<g id="{u}_34_hull">'
        # Angled front-right prow face
        f'<path d="M -24 -148 C 12 -148 34 -130 32 -98 C 30 -78 12 -70 -20 -70 L -24 -148 Z" '
        f'fill="{theme["wood_hi"]}" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Main carved side wall
        f'<path d="M -186 -82 L -182 -148 L -22 -148 L -18 -72 L -180 -72 Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="3.4" stroke-linejoin="round"/>'
        # Draped faction cloth valance
        f'<path d="M -182 -82 Q -148 -66 -116 -80 Q -84 -66 -52 -80 Q -20 -66 16 -80 L 22 -96 L -182 -96 Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.3" stroke-linejoin="round"/>'
        # Embossed golden lotus petals on 3/4 front prow
        f'<path d="M -10 -94 Q 4 -120 18 -94 Q 4 -106 -10 -94 Z" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<path d="M -14 -126 Q 4 -144 20 -126 Q 4 -135 -14 -126 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
        # Antique-gold parapet railing
        f'<path d="M -190 -148 L -20 -148 C 14 -148 34 -136 34 -122 C 18 -132 0 -137 -20 -137 L -190 -137 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        # Side carved medallions
        f'<rect x="-162" y="-134" width="28" height="38" rx="5" fill="{theme["wood_lo"]}" stroke="{theme["metal_mid"]}" stroke-width="2.0"/>'
        f'<circle cx="-148" cy="-115" r="6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.4"/>'
        f'<rect x="-122" y="-134" width="28" height="38" rx="5" fill="{theme["wood_lo"]}" stroke="{theme["metal_mid"]}" stroke-width="2.0"/>'
        f'<circle cx="-108" cy="-115" r="6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.4"/>'
        f'<rect x="-82" y="-134" width="28" height="38" rx="5" fill="{theme["wood_lo"]}" stroke="{theme["metal_mid"]}" stroke-width="2.0"/>'
        f'<circle cx="-68" cy="-115" r="6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.4"/>'
        # Near-side ornate fluted pillars
        f'<rect x="-180" y="-246" width="13" height="104" rx="4" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6"/>'
        f'<rect x="-24" y="-244" width="13" height="102" rx="4" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6"/>'
        # Tiered mandapa temple canopy
        f'<path d="M -198 -244 Q -94 -282 14 -242 L 2 -228 Q -94 -252 -186 -230 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="M -166 -258 Q -94 -304 -20 -256 Z" fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.8"/>'
        f'<path d="M -138 -274 Q -94 -314 -48 -272 Z" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.5"/>'
        f'<circle cx="-94" cy="-304" r="9.0" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2"/>'
        f'<path d="M -99 -312 L -94 -330 L -89 -312 Z" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<path d="M -178 -232 Q -136 -214 -94 -232 Q -52 -214 -10 -230" fill="none" stroke="{theme["metal_hi"]}" stroke-width="2.8" stroke-linecap="round"/>'
        f'</g>'
    )

    # Diagonal yoke pole & cross-bar connecting prow to fanned team
    yoke_pole_svg = ""
    if num_horses > 0:
        yoke_pole_svg = (
            f'<path d="M 24 -94 Q 90 -86 156 -72" fill="none" stroke="{_INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M 24 -94 Q 90 -86 156 -72" fill="none" stroke="{theme["wood_hi"]}" stroke-width="6.0" stroke-linecap="round"/>'
            f'<line x1="124" y1="-86" x2="198" y2="-56" stroke="{_INK}" stroke-width="7.0" stroke-linecap="round"/>'
            f'<line x1="124" y1="-86" x2="198" y2="-56" stroke="{theme["metal_hi"]}" stroke-width="3.6" stroke-linecap="round"/>'
        )

    # Taut braided golden reins anchored cleanly to charioteer hands
    rad_c = math.radians(chassis_pitch)
    rx0, ry0 = -8.0, -152.0
    dx_r, dy_r = rx0 - (-102.0), ry0 - (-68.0)
    rein_ox = -102.0 + dx_r * math.cos(rad_c) - dy_r * math.sin(rad_c)
    rein_oy = -68.0 + dx_r * math.sin(rad_c) + dy_r * math.cos(rad_c) + chassis_bob

    reins_lines: List[str] = []
    n_far_34 = max(1, len(bridle_pts) // 2)
    for idx, (bx, by) in enumerate(bridle_pts):
        is_f_r = idx < n_far_34
        # Split left/right charioteer hand-grip lock for clean 4-rein separation
        h_ox = rein_ox + (5.5 if is_f_r else -3.5)
        h_oy = rein_oy + (-4.5 if is_f_r else 2.5)
        reins_lines.append(
            _build_taut_rein_svg(
                h_ox, h_oy, bx, by, t, idx, theme,
                nom_span=215.0, is_far=is_f_r,
            )
        )
    if num_horses > 0:
        for gx, gy in ((rein_ox + 5.5, rein_oy - 4.5), (rein_ox - 3.5, rein_oy + 2.5)):
            reins_lines.append(
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="4.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="1.9" fill="{_GOLD_GLINT}"/>'
            )
    reins_svg = f'<g id="{u}_34_reins">{"".join(reins_lines)}</g>'

    # Foreshortened near hero 12-spoke wheel
    near_wheel_svg = (
        f'<g transform="translate(-102 -68) scale(0.84 1.0)">'
        f'{_build_wheel_svg(0, 0, 68.0, wheel_rot, theme, u + "_34n", is_far=False)}'
        f'</g>'
    )

    archer_bow_svg = ""
    if show_archer_bow:
        archer_bow_svg = _build_archer_drawn_bow_svg(t=t, theme=theme, uid=u, arrow_color=arrow_color, bow_draw=bow_draw)

    near_dust_svg = ""
    if dust:
        near_dust_svg = _build_crayon_dust_cloud_svg(
            -138, 4, t + 0.14, min(MAX_DUST_SCALE, 0.62), u, seed=13, is_far=False, preset="hoof_gallop_billow"
        )

    return (
        f'<g id="{u}_ratha_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{shadow_svg}'
        f'{far_dust_svg}'
        f'{far_wheel_svg}'
        f'{yoke_pole_svg}'
        f'<g transform="translate(0 {_fmt(chassis_bob)}) rotate({_fmt(chassis_pitch)} -102 -68)">'
        f'{rear_pillars_svg}'
        f'{dhwaja_svg}'
        f'{"".join(occupants_parts)}'
        f'{chariot_hull_svg}'
        f'{archer_bow_svg}'
        f'</g>'
        f'{"".join(far_horses_svg)}'
        f'{"".join(near_horses_svg)}'
        f'{"".join(hoof_dust_parts)}'
        f'{reins_svg}'
        f'{near_wheel_svg}'
        f'{near_dust_svg}'
        f'</g>'
    )


def _build_chariot_front_view(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    fac: str,
    theme: Dict[str, str],
    num_horses: int,
    flip_x: float,
    rider_svg: str,
    charioteer_svg: str,
    dust: bool,
    u: str,
    defs_svg: str,
    banner_emblem: Optional[str] = None,
) -> str:
    """Dramatic head-on charging front-view war chariot behind 4 abreast warhorses."""
    chassis_bob = _compute_chassis_bob(t)
    chassis_roll = math.sin(t * 4.0 * math.pi + 0.4) * 1.4
    wheel_rot = (t * 1080.0) % 360.0

    # Ground shadow beneath charging team & chariot
    shadow_svg = (
        f'<ellipse cx="0" cy="6" rx="205" ry="22" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>'
        f'<ellipse cx="0" cy="-14" rx="150" ry="14" fill="{_SHADOW_AMBIENT}" opacity="0.18"/>'
    )

    # Restrained rear wheel dust clouds billowing outward from left & right wheels (MAX_DUST_SCALE capped)
    wheel_dust_svg = ""
    if dust:
        wheel_dust_svg = (
            _build_crayon_dust_cloud_svg(-135, -10, t + 0.12, min(MAX_DUST_SCALE, 0.56), u, seed=21, is_far=True, preset="hoof_trot_puff")
            + f'<g transform="scale(-1 1)">'
            + _build_crayon_dust_cloud_svg(-135, -10, t + 0.34, min(MAX_DUST_SCALE, 0.56), u, seed=22, is_far=True, preset="hoof_trot_puff")
            + f'</g>'
        )

    # Symmetrical head-on chariot wheels (narrow foreshortened ellipses flanking hull)
    left_wheel = (
        f'<g transform="translate(-112 -82) scale(0.34 1.0)">'
        f'{_build_wheel_svg(0, 0, 68.0, wheel_rot, theme, u + "_flw", is_far=False)}'
        f'</g>'
    )
    right_wheel = (
        f'<g transform="translate(112 -82) scale(0.34 1.0)">'
        f'{_build_wheel_svg(0, 0, 68.0, wheel_rot + 20.0, theme, u + "_frw", is_far=False)}'
        f'</g>'
    )

    # Fluttering multi-wave sacred war-dhwaja rising proudly above canopy roof
    dhwaja_svg = _build_flag_dhwaja_svg(86.0, -110.0, -396.0, t, theme, u + "_fdhw", banner_emblem=banner_emblem)

    # Symmetrical front chariot hull, lotus-embossed prow & mandapa temple canopy
    occupants_parts: List[str] = []
    if rider_svg:
        occupants_parts.append(f'<g id="{u}_rider_slot" transform="translate(116 0)">{rider_svg}</g>')
    if charioteer_svg:
        occupants_parts.append(f'<g id="{u}_charioteer_slot" transform="translate(116 0)">{charioteer_svg}</g>')

    chariot_front_svg = (
        f'<g id="{u}_front_chariot" transform="translate(0 {_fmt(chassis_bob)}) rotate({_fmt(chassis_roll)} 0 -100)">'
        f'{dhwaja_svg}'
        # Back shadow curtain & rear pillars
        f'<rect x="-86" y="-248" width="172" height="128" fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.4" opacity="0.88"/>'
        f'<path d="M -86 -244 Q 0 -224 86 -244 L 86 -214 Q 0 -200 -86 -214 Z" fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="2.2"/>'
        f'{"".join(occupants_parts)}'
        # Carved wooden & gilded front prow apron (symmetrical)
        f'<path d="M -98 -154 L 98 -154 C 104 -126 94 -92 78 -84 L -78 -84 C -94 -92 -104 -126 -98 -154 Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="3.4" stroke-linejoin="round"/>'
        # Draped faction cloth valance
        f'<path d="M -86 -94 Q -56 -78 -28 -92 Q 0 -78 28 -92 Q 56 -78 86 -94 L 90 -108 L -90 -108 Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.3"/>'
        # Top antique-gold parapet railing
        f'<rect x="-104" y="-158" width="208" height="14" rx="5" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6"/>'
        # Central golden lotus medallion on prow
        f'<circle cx="0" cy="-124" r="18" fill="{theme["metal_mid"]}" stroke="{_INK}" stroke-width="2.2"/>'
        f'<path d="M -14 -120 Q 0 -144 14 -120 Q 0 -132 -14 -120 Z" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.4"/>'
        f'<circle cx="0" cy="-122" r="5" fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="1.3"/>'
        # Flanking ornate fluted canopy pillars
        f'<rect x="-92" y="-254" width="14" height="102" rx="4" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6"/>'
        f'<rect x="78" y="-254" width="14" height="102" rx="4" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6"/>'
        # Symmetrical tiered mandapa temple roof canopy
        f'<path d="M -116 -248 Q 0 -290 116 -248 L 102 -234 Q 0 -258 -102 -234 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M -82 -264 Q 0 -314 82 -264 Z" fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.8"/>'
        f'<path d="M -52 -282 Q 0 -322 52 -282 Z" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.5"/>'
        f'<circle cx="0" cy="-312" r="9.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.3"/>'
        f'<path d="M -5 -320 L 0 -338 L 5 -320 Z" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<path d="M -88 -236 Q -44 -218 0 -236 Q 44 -218 88 -236" fill="none" stroke="{theme["metal_hi"]}" stroke-width="2.8" stroke-linecap="round"/>'
        f'</g>'
    )

    # 4-horse charging abreast wedge formation (outer pair deeper/slightly smaller, inner pair surging forward/larger)
    if num_horses == 0:
        front_specs: List[Tuple[float, float, float, float, int, bool, float]] = []
    elif num_horses == 1:
        front_specs = [(0.0, -56.0, 0.00, 1.02, 0, False, 0.0)]
    elif num_horses == 2:
        front_specs = [
            (-54.0, -56.0, 3.15, 1.00, 1, False, -2.0),
            (54.0, -56.0, 0.00, 1.00, 0, False, 2.0),
        ]
    elif num_horses == 3:
        front_specs = [
            (-104.0, -68.0, 4.20, 0.88, 2, True, -4.0),
            (104.0, -68.0, 2.10, 0.88, 1, True, 4.0),
            (0.0, -54.0, 0.00, 1.04, 0, False, 0.0),
        ]
    elif num_horses == 4:
        # Exact 4-quadrant staggered gallop phases (0, pi/2, pi, 3pi/2) with grounded wedge spacing
        front_specs = [
            (-144.0, -72.0, 1.5 * math.pi, 0.82, 3, True, -4.8),
            (144.0, -72.0, 0.5 * math.pi, 0.82, 2, True, 4.8),
            (-54.0, -54.0, math.pi, 1.03, 1, False, -1.8),
            (54.0, -54.0, 0.0, 1.03, 0, False, 1.8),
        ]
    else:
        front_specs = []
        for k in range(num_horses):
            frac = (k / max(1, num_horses - 1)) * 2.0 - 1.0  # -1..+1
            is_outer = abs(frac) > 0.45
            front_specs.append((
                frac * 158.0,
                -72.0 + (1.0 - abs(frac)) * 18.0,
                (k * 1.57) % (2.0 * math.pi),
                0.82 + (1.0 - abs(frac)) * 0.20,
                k,
                is_outer,
                frac * 5.0,
            ))
        # Sort so outer (far) horses draw before inner (near) horses
        front_specs.sort(key=lambda s: (0 if s[5] else 1, -abs(s[0])))

    outer_horses_svg: List[str] = []
    inner_horses_svg: List[str] = []
    reins_lines: List[str] = []
    hoof_dust_parts: List[str] = []

    rein_ox = 0.0
    rein_oy = -150.0 + chassis_bob

    for hx, hy, ph, hsc, idx, is_f, tilt in front_specs:
        h_svg, lbp, rbp, strikes = _build_horse_front_svg(hx, hy, t, ph, hsc, theme, u, idx, is_far=is_f, tilt_deg=tilt)
        if is_f:
            outer_horses_svg.append(h_svg)
        else:
            inner_horses_svg.append(h_svg)
        # Connect inner & outer bit rings with taut hand-locked golden reins (split left/right charioteer grips)
        hand_x = rein_ox + (-11.0 if hx < 0 else (11.0 if hx > 0 else 0.0))
        hand_y = rein_oy + (-3.0 if is_f else 1.5)
        target_bp = rbp if hx < 0 else lbp
        outer_bp = lbp if hx < 0 else rbp
        reins_lines.append(
            _build_taut_rein_svg(hand_x, hand_y, target_bp[0], target_bp[1], t, idx, theme, nom_span=108.0, is_far=is_f)
        )
        reins_lines.append(
            _build_taut_rein_svg(hand_x, hand_y, outer_bp[0], outer_bp[1], t, idx + 4, theme, nom_span=122.0, is_far=True)
        )
        if dust:
            ddir = -1.0 if hx < 0 else 1.0
            for si, (shx, shy, simp) in enumerate(strikes):
                hoof_dust_parts.append(
                    _build_hoof_contact_dust_svg(shx, shy, simp, min(MAX_DUST_SCALE, hsc * 0.60), u, seed=idx * 10 + si + 60, is_far=is_f, drift_dir=ddir)
                )

    if num_horses > 0:
        for gx in (-11.0, 11.0):
            reins_lines.append(
                f'<circle cx="{_fmt(rein_ox + gx)}" cy="{_fmt(rein_oy)}" r="4.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
                f'<circle cx="{_fmt(rein_ox + gx)}" cy="{_fmt(rein_oy)}" r="1.8" fill="{_GOLD_GLINT}"/>'
            )
    reins_svg = f'<g id="{u}_front_reins">{"".join(reins_lines)}</g>'

    return (
        f'<g id="{u}_ratha_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{shadow_svg}'
        f'{wheel_dust_svg}'
        f'{left_wheel}'
        f'{right_wheel}'
        f'{chariot_front_svg}'
        f'{reins_svg}'
        f'{"".join(outer_horses_svg)}'
        f'{"".join(inner_horses_svg)}'
        f'{"".join(hoof_dust_parts)}'
        f'</g>'
    )



def _build_aerial_horse_svg(
    hx: float,
    hy: float,
    t: float,
    phase_offset: float,
    h_scale: float,
    theme: Dict[str, str],
    uid: str,
    horse_idx: int,
    is_bird_eye: bool = False,
) -> Tuple[str, Tuple[float, float]]:
    """
    Elevated aerial-3/4 or true top-down bird's-eye galloping warhorse in warm
    Shin-chan crayon style: sculpted muscular croup/back, ornate crimson-gold
    caparison saddle cloth, plumed kalgi crest, billowing mane & tail, and
    alternating stride fore/hind hoof reach.
    Returns (svg_group, (bridle_x, bridle_y)) in chariot local coords.
    """
    phase = t * 2.0 * math.pi * 3.0 + phase_offset
    stride_f = math.sin(phase) * 14.0
    stride_h = math.sin(phase + math.pi) * 12.0
    sway_y = math.cos(phase) * (2.2 if is_bird_eye else 3.8)
    tail_wave1 = math.sin(phase - 0.55) * 9.0
    tail_wave2 = math.sin(phase - 1.35) * 15.0
    mane_wave = math.sin(phase - 0.4) * 4.0

    ink = _INK
    body_fill = theme["horse_mid"]
    body_hi = theme["horse_hi"]
    body_sh = theme["horse_sh"]
    cap_main = _CRIMSON if theme["cloth_main"] != _SUTALA_PLUM else _KUMKUM
    cap_acc = theme["trapping_col"]
    gold_hi = theme["metal_hi"]
    sw = 2.1

    if is_bird_eye:
        # True overhead top-down warhorse (heading +X) with fluttering layered
        # dorsal mane, sculpted croup/shoulders, alternating striding hooves with
        # ground-contact ochre dust wisps, and soft directional cast shadow.
        mane_w1 = math.sin(phase - 0.25) * 4.6
        mane_w2 = math.sin(phase - 0.95) * 6.8
        mane_w3 = math.sin(phase - 1.65) * 8.2
        ear_pin = math.sin(phase + 0.3) * 1.4
        cap_trim = _GOLD_GLINT if theme["metal_hi"] == _GOLD_BRIGHT else gold_hi
        hoof_dust_fl = ""
        if stride_f > 6.5:
            hd_op = min(0.58, (stride_f - 6.5) / 14.0)
            hoof_dust_fl = (
                f'<ellipse cx="{_fmt(36 + stride_f)}" cy="-11" rx="7.5" ry="3.8" '
                f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
                f'<ellipse cx="{_fmt(34 + stride_f)}" cy="-11" rx="4.2" ry="2.2" '
                f'fill="{_MORNING_HAZE}" opacity="{_fmt(hd_op * 0.85)}"/>'
            )
        hoof_dust_fr = ""
        if -stride_f > 6.5:
            hd_op = min(0.58, (-stride_f - 6.5) / 14.0)
            hoof_dust_fr = (
                f'<ellipse cx="{_fmt(36 - stride_f * 0.85)}" cy="11" rx="7.5" ry="3.8" '
                f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
                f'<ellipse cx="{_fmt(34 - stride_f * 0.85)}" cy="11" rx="4.2" ry="2.2" '
                f'fill="{_MORNING_HAZE}" opacity="{_fmt(hd_op * 0.85)}"/>'
            )
        hoof_dust_h = ""
        if abs(stride_h) > 6.0:
            hd_op = min(0.52, (abs(stride_h) - 6.0) / 12.0)
            hy_d = -10.5 if stride_h > 0 else 10.5
            hx_d = -38.0 - abs(stride_h) * 0.75
            hoof_dust_h = (
                f'<ellipse cx="{_fmt(hx_d)}" cy="{_fmt(hy_d)}" rx="8.0" ry="4.2" '
                f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
            )

        parts: List[str] = [
            f'<g id="{uid}_bh_{horse_idx}" transform="translate({_fmt(hx)} {_fmt(hy + sway_y)}) scale({_fmt(h_scale)})">',
            # Soft directional cast shadow (sun upper-left -> shadow down-right)
            f'<path d="M -36 12 C -34 -1 -12 -3 12 -1 C 32 0 58 3 72 10 '
            f'C 58 20 34 25 8 24 C -16 26 -36 22 -36 12 Z" '
            f'fill="{_SHADOW_AMBIENT}" opacity="0.16"/>',
            f'<ellipse cx="10" cy="11" rx="44" ry="14" fill="{_SHADOW_AMBIENT}" opacity="0.20"/>',
            # Subtle ground-contact hoof dust puffs
            f'{hoof_dust_fl}{hoof_dust_fr}{hoof_dust_h}',
            # Striding forelegs & hindlegs with feathered fetlocks & dark hooves
            f'<path d="M 24 -8 L {_fmt(42 + stride_f)} -10.5 L {_fmt(45 + stride_f)} -6.0 L 24 -4 Z" '
            f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<circle cx="{_fmt(43.5 + stride_f)}" cy="-8.2" r="2.6" fill="{_INK_SEPIA}"/>',
            f'<path d="M 24 8 L {_fmt(42 - stride_f * 0.85)} 10.5 L {_fmt(45 - stride_f * 0.85)} 6.0 L 24 4 Z" '
            f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<circle cx="{_fmt(43.5 - stride_f * 0.85)}" cy="8.2" r="2.6" fill="{_INK_SEPIA}"/>',
            f'<path d="M -26 -8 L {_fmt(-42 + stride_h)} -10.5 L {_fmt(-45 + stride_h)} -6.0 L -26 -4 Z" '
            f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<circle cx="{_fmt(-43.5 + stride_h)}" cy="-8.2" r="2.5" fill="{_INK_SEPIA}"/>',
            f'<path d="M -26 8 L {_fmt(-42 - stride_h * 0.85)} 10.5 L {_fmt(-45 - stride_h * 0.85)} 6.0 L -26 4 Z" '
            f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<circle cx="{_fmt(-43.5 - stride_h * 0.85)}" cy="8.2" r="2.5" fill="{_INK_SEPIA}"/>',
            # Billowing multi-strand streaming tail with warm sunlit streak
            f'<path d="M -35 -2 Q {_fmt(-52)} {_fmt(tail_wave1 - 4.5)} {_fmt(-72)} {_fmt(tail_wave2 * 0.65 - 2.0)} '
            f'Q {_fmt(-58)} {_fmt(tail_wave1 + 3.5)} {_fmt(-66)} {_fmt(tail_wave2 * 0.55 + 5.5)} '
            f'Q {_fmt(-50)} {_fmt(tail_wave1 + 7.5)} -34 4 Z" '
            f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="1.7" stroke-linejoin="round"/>',
            f'<path d="M -38 0 Q {_fmt(-53)} {_fmt(tail_wave1 - 1.5)} {_fmt(-67)} {_fmt(tail_wave2 * 0.60)}" '
            f'fill="none" stroke="{body_hi}" stroke-width="1.3" stroke-linecap="round" opacity="0.62"/>',
            # Sculpted anatomical top-down torso (muscular croup, waist, broad shoulders)
            f'<path d="M -38 0 C -38 -14 -20 -17 -2 -14 C 14 -16 32 -13 37 0 '
            f'C 32 13 14 16 -2 14 C -20 17 -38 14 -38 0 Z" '
            f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>',
            # Sunlit upper-left croup & shoulder musculature highlights
            f'<ellipse cx="-16" cy="-4.5" rx="14" ry="6.2" fill="{body_hi}" opacity="0.68"/>',
            f'<ellipse cx="16" cy="-4.0" rx="12" ry="5.8" fill="{body_hi}" opacity="0.65"/>',
            f'<path d="M -32 6 C -16 12 14 12 30 6" fill="none" stroke="{body_sh}" stroke-width="2.4" stroke-linecap="round" opacity="0.55"/>',
            # Ornate royal caparison saddle blanket with gold brocade & lotus diamond
            f'<path d="M -21 -13.5 L 15 -12.5 L 17 12.5 L -21 13.5 C -24 6 -24 -6 -21 -13.5 Z" '
            f'fill="{cap_main}" stroke="{gold_hi}" stroke-width="2.0" stroke-linejoin="round"/>',
            f'<path d="M -17 -9.5 L 11 -9.0 L 13 9.0 L -17 9.5 Z" '
            f'fill="none" stroke="{cap_trim}" stroke-width="1.1" stroke-dasharray="4 3" opacity="0.88"/>',
            f'<polygon points="-12,0 -2,-7 8,0 -2,7" fill="{cap_acc}" stroke="{gold_hi}" stroke-width="1.3"/>',
            f'<circle cx="-2" cy="0" r="2.6" fill="{_GOLD_GLINT}"/>',
            # Golden shoulder harness collar & breastplate ring (sits cleanly at withers)
            f'<path d="M 24 -12 Q 30 0 24 12" fill="none" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>',
            f'<path d="M 24 -12 Q 30 0 24 12" fill="none" stroke="{gold_hi}" stroke-width="2.4" stroke-linecap="round"/>',
            # Arched muscular neck & sculpted head stretching forward
            f'<path d="M 27 -8.5 C 40 -8.5 52 -6.2 64 -3.6 L 68 0 L 64 3.6 C 52 6.2 40 8.5 27 8.5 Z" '
            f'fill="{body_hi}" stroke="{ink}" stroke-width="{_fmt(sw * 0.92)}" stroke-linejoin="round"/>',
            # Subtle cheek/muzzle shading & nostril dots
            f'<ellipse cx="63.5" cy="-1.6" rx="1.5" ry="0.9" fill="{_INK_SEPIA}" opacity="0.72"/>',
            f'<ellipse cx="63.5" cy="1.6" rx="1.5" ry="0.9" fill="{_INK_SEPIA}" opacity="0.72"/>',
            # Pinned battle ears
            f'<polygon points="49,-6 54,{_fmt(-11.5 - ear_pin)} 56,-4" fill="{body_fill}" stroke="{ink}" stroke-width="1.3" stroke-linejoin="round"/>',
            f'<polygon points="49,6 54,{_fmt(11.5 + ear_pin)} 56,4" fill="{body_fill}" stroke="{ink}" stroke-width="1.3" stroke-linejoin="round"/>',
            # Fluttering layered dorsal mane (3 overlapping wave-lagged crayon ribbons!)
            f'<path d="M 52 -1.8 Q 41 {_fmt(-7.0 + mane_w1 * 0.65)} 30 {_fmt(-4.5 + mane_w2 * 0.72)} '
            f'Q 18 {_fmt(-2.0 + mane_w3 * 0.62)} 10 {_fmt(mane_w3 * 0.45)} '
            f'Q 22 {_fmt(3.8 + mane_w2 * 0.55)} 35 {_fmt(4.2 + mane_w1 * 0.55)} '
            f'Q 45 {_fmt(2.5 + mane_w1 * 0.35)} 52 1.8 Z" '
            f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="1.45" stroke-linejoin="round"/>',
            f'<path d="M 48 -0.8 Q 37 {_fmt(-4.8 + mane_w1 * 0.8)} 26 {_fmt(-2.2 + mane_w2 * 0.85)} '
            f'Q 18 {_fmt(1.0 + mane_w3 * 0.75)} 13 {_fmt(2.0 + mane_w3 * 0.55)}" '
            f'fill="none" stroke="{body_hi}" stroke-width="1.5" stroke-linecap="round" opacity="0.74"/>',
            f'<path d="M 44 1.0 Q 33 {_fmt(4.8 + mane_w1 * 0.7)} 21 {_fmt(3.2 + mane_w2 * 0.80)}" '
            f'fill="none" stroke="{gold_hi}" stroke-width="1.1" stroke-linecap="round" opacity="0.65"/>',
            # Royal plumed kalgi headcrest streaming back from poll
            f'<path d="M 53 0 Q 43 {_fmt(-6.0 + mane_w1 * 0.55)} 33 {_fmt(-2.5 + mane_w2 * 0.68)} '
            f'Q 42 {_fmt(4.8 + mane_w1 * 0.45)} 53 1.4 Z" '
            f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="1.25" stroke-linejoin="round"/>',
            f'<circle cx="53.5" cy="0" r="3.4" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>',
            f'<circle cx="53.0" cy="-0.6" r="1.3" fill="{_GOLD_GLINT}"/>',
            # Golden bridle straps & glinting bit-rings
            f'<line x1="58.5" y1="-4.8" x2="58.5" y2="4.8" stroke="{gold_hi}" stroke-width="2.0" stroke-linecap="round"/>',
            f'<circle cx="58.5" cy="-5.0" r="1.9" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="0.9"/>',
            f'<circle cx="58.5" cy="5.0" r="1.9" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="0.9"/>',
            f'</g>',
        ]
        bx = hx + 58.0 * h_scale
        by = hy + sway_y
        return ("".join(parts), (bx, by))

    # Elevated Aerial-3/4 warhorse (looking down ~40 deg from above-side)
    bob = math.sin(phase) * 4.8 * h_scale
    parts = [
        f'<g id="{uid}_ah_{horse_idx}" transform="translate({_fmt(hx)} {_fmt(hy + bob)}) scale({_fmt(h_scale)})">',
        # Oblique aerial ground shadow
        f'<ellipse cx="4" cy="22" rx="44" ry="11" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>',
        # Far-side legs (subtle stride)
        f'<path d="M 22 4 L {_fmt(30 + stride_f * 0.7)} 22 L {_fmt(34 + stride_f * 0.7)} 22 L 28 4 Z" '
        f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
        f'<path d="M -24 4 L {_fmt(-32 + stride_h * 0.7)} 22 L {_fmt(-28 + stride_h * 0.7)} 22 L -18 4 Z" '
        f'fill="{body_sh}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
        # Streaming elevated tail
        f'<path d="M -36 -5 Q {_fmt(-54)} {_fmt(-10 + tail_wave1 * 0.6)} {_fmt(-68)} {_fmt(2 + tail_wave2 * 0.55)} '
        f'Q {_fmt(-52)} {_fmt(8 + tail_wave1 * 0.5)} -34 2 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="1.7" stroke-linejoin="round"/>',
        # Sculpted aerial-3/4 muscular barrel & visible upper back
        f'<path d="M -36 -2 C -38 -17 -18 -20 2 -18 C 20 -17 34 -12 36 0 '
        f'C 34 11 18 14 0 13 C -18 14 -36 10 -36 -2 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>',
        # Top-back sunlit highlight band (strong aerial read)
        f'<ellipse cx="-2" cy="-10" rx="25" ry="6.5" fill="{body_hi}" opacity="0.72"/>',
        # Draped royal crimson-gold caparison cloth (visible over back & side flank)
        f'<path d="M -18 -16 L 15 -15 L 18 10 L -16 11 Z" '
        f'fill="{cap_main}" stroke="{gold_hi}" stroke-width="1.8" stroke-linejoin="round"/>',
        f'<polygon points="-8,-2 0,-8 8,-2 0,4" fill="{cap_acc}" stroke="{gold_hi}" stroke-width="1.1"/>',
        # Near-side striding legs with hooves
        f'<path d="M 24 6 L {_fmt(34 - stride_f * 0.8)} 24 L {_fmt(39 - stride_f * 0.8)} 24 L 30 6 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="1.7" stroke-linejoin="round"/>',
        f'<path d="M -22 6 L {_fmt(-30 - stride_h * 0.8)} 24 L {_fmt(-25 - stride_h * 0.8)} 24 L -16 6 Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="1.7" stroke-linejoin="round"/>',
        # Arched neck & angled head seen from elevated 3/4
        f'<path d="M 26 -10 C 36 -24 48 -32 58 -28 L 68 -14 L 62 -7 L 50 -14 C 42 -6 34 2 24 4 Z" '
        f'fill="{body_hi}" stroke="{ink}" stroke-width="{_fmt(sw * 0.95)}" stroke-linejoin="round"/>',
        # Billowing mane along neck crest
        f'<path d="M 46 -30 Q {_fmt(34 - mane_wave)} -26 {_fmt(24 - mane_wave)} -14 L 34 -12 L 49 -25 Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
        # Royal plumed kalgi crest & bridle
        f'<path d="M 54 -30 Q {_fmt(44 - mane_wave)} -42 {_fmt(34 - mane_wave)} -36 Q 44 -30 52 -27 Z" '
        f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="1.4" stroke-linejoin="round"/>',
        f'<circle cx="54" cy="-29" r="3.2" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>',
        f'<path d="M 25 -12 Q 30 0 28 10" fill="none" stroke="{gold_hi}" stroke-width="2.4" stroke-linecap="round"/>',
        f'<line x1="56" y1="-22" x2="62" y2="-10" stroke="{gold_hi}" stroke-width="1.8" stroke-linecap="round"/>',
        f'</g>',
    ]
    bx = hx + 61.0 * h_scale
    by = hy + bob - 11.0 * h_scale
    return ("".join(parts), (bx, by))


def _build_chariot_aerial_34_view(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    fac: str,
    theme: Dict[str, str],
    num_horses: int,
    flip_x: float,
    rider_svg: str,
    charioteer_svg: str,
    dust: bool,
    u: str,
    defs_svg: str,
    show_archer_bow: bool = False,
    bow_draw: float = 0.5,
    arrow_color: str = _DIVINE_AMBER,
) -> str:
    """
    Elevated Pushpaka-style high-angle 3/4 view of a 4-horse Indian epic war
    chariot: oblique ground shadow, sweeping wheel-tracks, 4 fanned horses with
    visible backs & caparisons, foreshortened twin wheels, carved chariot deck,
    elevated tiered lotus mandapa canopy seen from above-3/4, and streaming war
    dhwaja banner.
    """
    t_w = t % 1.0
    bob = _compute_chassis_bob(t) * 0.48
    wheel_rot = (t * 1080.0) % 360.0
    flag_wave1 = math.sin(t * 2.0 * math.pi * 2.4) * 10.0
    flag_wave2 = math.sin(t * 2.0 * math.pi * 2.4 - 1.1) * 16.0
    scroll_dash = (t_w * 120.0) % 28.0

    # 1. Sweeping wheel-tracks & ground shadow
    tracks_svg = (
        f'<g id="{u}_a34_tracks" opacity="0.48">'
        f'<path d="M -112 -28 Q -175 -36 -248 -24" fill="none" stroke="{_DARK_WOOD}" '
        f'stroke-width="7.5" stroke-linecap="round" stroke-dasharray="16 12" stroke-dashoffset="{_fmt(-scroll_dash)}"/>'
        f'<path d="M -86 30 Q -156 44 -238 48" fill="none" stroke="{_DARK_WOOD}" '
        f'stroke-width="8.5" stroke-linecap="round" stroke-dasharray="16 12" stroke-dashoffset="{_fmt(-scroll_dash)}"/>'
        f'<path d="M -86 30 Q -156 44 -238 48" fill="none" stroke="{_AGED_PARCHMENT}" '
        f'stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>'
        f'</g>'
    )
    shadow_svg = (
        f'<ellipse cx="14" cy="24" rx="195" ry="44" fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'<ellipse cx="-92" cy="18" rx="88" ry="34" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>'
    )

    # 2. Trailing warm-ochre wheel dust clouds
    dust_back_svg = ""
    dust_front_svg = ""
    if dust:
        dust_back_svg = _build_crayon_dust_cloud_svg(-142, -16, t + 0.08, min(MAX_DUST_SCALE, 0.56), u, seed=31, is_far=True)
        dust_front_svg = _build_crayon_dust_cloud_svg(-118, 44, t + 0.16, min(MAX_DUST_SCALE, 0.64), u, seed=32, is_far=False)

    # 3. Far-side foreshortened chariot wheel peeking above rear hull
    far_wheel_svg = (
        f'<g transform="translate(-108 -34) scale(0.92 0.46)">'
        f'{_build_wheel_svg(0, 0, 44.0, wheel_rot + 20.0, theme, f"{u}_a34f", is_far=True)}'
        f'</g>'
    )

    # 4. Staggered 4-horse (or 0..8) team fanned across elevated 3/4 depth lanes
    horses_svg: List[str] = []
    bridle_pts: List[Tuple[float, float]] = []
    if num_horses > 0:
        for idx in range(num_horses):
            frac = (idx / max(1, num_horses - 1)) - 0.5 if num_horses > 1 else 0.0
            hx = 132.0 + frac * 18.0
            hy = -12.0 + frac * 74.0
            hsc = 0.84 + (frac + 0.5) * 0.14
            ph = idx * 1.57
            h_svg, bp = _build_aerial_horse_svg(hx, hy, t, ph, hsc, theme, u, idx, is_bird_eye=False)
            horses_svg.append(h_svg)
            bridle_pts.append(bp)

    # 5. Yoke pole (isha) & wooden crossbar (yuga)
    yoke_svg = ""
    if num_horses > 0:
        yoke_svg = (
            f'<g id="{u}_a34_yoke">'
            f'<line x1="-14" y1="-10" x2="146" y2="-10" stroke="{_INK}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<line x1="-14" y1="-10" x2="146" y2="-10" stroke="{theme["wood_hi"]}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<line x1="144" y1="-46" x2="160" y2="26" stroke="{_INK}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<line x1="144" y1="-46" x2="160" y2="26" stroke="{theme["metal_hi"]}" stroke-width="3.4" stroke-linecap="round"/>'
            f'</g>'
        )

    # 6. Chariot elevated 3/4 hull, interior floor, canopy & streaming banner
    asura_spikes = ""
    if fac == "asura_bronze":
        asura_spikes = (
            f'<polygon points="-6,-28 18,-36 0,-12" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<polygon points="0,4 22,8 -2,18" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        )

    # Fluttering aerial war-dhwaja flag streaming diagonally back
    emblem = theme.get("emblem", "solar")
    if emblem == "hanuman":
        emb_svg = f'<circle cx="-186" cy="-70" r="8.5" fill="{theme["emblem_col"]}" stroke="{_INK}" stroke-width="1.4"/>'
    elif emblem == "serpent":
        emb_svg = (
            f'<path d="M -176 -75 Q -188 -76 -184 -68 Q -180 -62 -192 -63" '
            f'fill="none" stroke="{theme["emblem_col"]}" stroke-width="2.6" stroke-linecap="round"/>'
        )
    elif emblem == "spiked":
        emb_svg = f'<polygon points="-184,-78 -176,-68 -184,-60 -192,-68" fill="{theme["emblem_col"]}" stroke="{_INK}" stroke-width="1.2"/>'
    else:
        emb_svg = f'<circle cx="-184" cy="-69" r="7.5" fill="{theme["emblem_col"]}" stroke="{_INK}" stroke-width="1.3"/>'

    banner_svg = (
        f'<g id="{u}_a34_banner">'
        f'<line x1="-148" y1="-22" x2="-152" y2="-92" stroke="{_INK}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<line x1="-148" y1="-22" x2="-152" y2="-92" stroke="{theme["metal_hi"]}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="-152" cy="-94" r="4.5" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<path d="M -152 -88 Q -182 {_fmt(-86 + flag_wave1)} -226 {_fmt(-72 + flag_wave2)} '
        f'Q -184 {_fmt(-58 + flag_wave1 * 0.7)} -152 -52 Z" '
        f'fill="{theme["flag_main"]}" stroke="{theme["flag_border"]}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<path d="M -152 -88 Q -182 {_fmt(-86 + flag_wave1)} -226 {_fmt(-72 + flag_wave2)} '
        f'Q -184 {_fmt(-58 + flag_wave1 * 0.7)} -152 -52 Z" '
        f'fill="none" stroke="{_INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'{emb_svg}'
        f'</g>'
    )

    # Occupants (charioteer + archer visible inside open elevated deck)
    occupants_svg = (
        f'<g id="{u}_a34_crew">'
        # Charioteer near front
        f'<ellipse cx="-42" cy="-22" rx="11" ry="8" fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<circle cx="-40" cy="-30" r="6.5" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.6"/>'
        # Hero warrior archer
        f'<ellipse cx="-84" cy="-24" rx="13" ry="9.5" fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<circle cx="-82" cy="-34" r="7.5" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.7"/>'
        f'</g>'
    )
    if show_archer_bow:
        bow_pull = max(0.0, min(1.0, _finite_float(bow_draw, 0.5)))
        occupants_svg += (
            f'<path d="M -68 -42 Q -52 -28 -68 -14" fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<line x1="-68" y1="-42" x2="{_fmt(-74 - bow_pull * 8.0)}" y2="-28" stroke="{_IVORY_HI}" stroke-width="1.4"/>'
            f'<line x1="-68" y1="-14" x2="{_fmt(-74 - bow_pull * 8.0)}" y2="-28" stroke="{_IVORY_HI}" stroke-width="1.4"/>'
            f'<line x1="{_fmt(-74 - bow_pull * 8.0)}" y1="-28" x2="-46" y2="-28" stroke="{arrow_color}" stroke-width="2.6" stroke-linecap="round"/>'
        )

    # Elevated 3/4 Chariot Box + Ornate Lotus Mandapa Roof seen from high angle
    hull_and_canopy_svg = (
        f'<g id="{u}_a34_hull" transform="translate(0 {_fmt(bob)})">'
        # Chariot floor & carved wooden box in oblique 3/4
        f'<path d="M -154 -28 L -32 -34 C -6 -34 10 -20 8 0 C 6 18 -10 26 -36 26 L -150 22 Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Inner floor recess
        f'<path d="M -144 -20 L -36 -25 C -16 -25 -6 -15 -8 -2 C -10 10 -20 15 -40 15 L -142 12 Z" '
        f'fill="{theme["wood_lo"]}" stroke="{theme["metal_mid"]}" stroke-width="2.0"/>'
        # Decorative saffron/crimson skirt apron along near flank
        f'<path d="M -148 16 Q -120 28 -92 18 Q -64 28 -36 18 Q -14 26 2 10 L 6 -2 L -148 6 Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        # Curved lotus prow trim
        f'<path d="M -24 -28 C 0 -28 14 -16 12 0 C 10 14 -2 22 -24 22" '
        f'fill="none" stroke="url(#{u}_metal_grad)" stroke-width="4.5" stroke-linecap="round"/>'
        f'{asura_spikes}'
        f'{occupants_svg}'
        # 4 slender gilded pillars supporting elevated canopy
        f'<rect x="-142" y="-76" width="8" height="58" rx="3" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-46" y="-78" width="8" height="54" rx="3" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-136" y="-56" width="8" height="62" rx="3" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.0"/>'
        f'<rect x="-38" y="-58" width="8" height="60" rx="3" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.0"/>'
        # Elevated 3/4 Mandapa Roof Canopy (broad dome seen from above-3/4)
        f'<path d="M -162 -74 L -142 -96 L -34 -96 L -14 -72 L -28 -50 L -148 -50 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<ellipse cx="-88" cy="-74" rx="54" ry="20" fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<ellipse cx="-88" cy="-76" rx="36" ry="13" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.0"/>'
        f'<ellipse cx="-88" cy="-78" rx="18" ry="7.5" fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="1.6"/>'
        # Central golden Kalasha spire
        f'<circle cx="-88" cy="-84" r="7.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<path d="M -92 -90 L -88 -104 L -84 -90 Z" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.6"/>'
        f'{banner_svg}'
        f'</g>'
    )

    # 7. Taut golden reins from charioteer to each horse bridle
    reins_lines: List[str] = []
    for idx, (bx, by) in enumerate(bridle_pts):
        mx = (-38.0 + bx) * 0.50
        my = (-24.0 + bob + by) * 0.50 + 6.0 + math.sin(t * 4.0 * math.pi + idx) * 2.0
        reins_lines.append(
            f'<path d="M -38 {_fmt(-24 + bob)} Q {_fmt(mx)} {_fmt(my)} {_fmt(bx)} {_fmt(by)}" '
            f'fill="none" stroke="{_INK}" stroke-width="2.4" opacity="0.72"/>'
            f'<path d="M -38 {_fmt(-24 + bob)} Q {_fmt(mx)} {_fmt(my)} {_fmt(bx)} {_fmt(by)}" '
            f'fill="none" stroke="{theme["harness_col"]}" stroke-width="1.3"/>'
        )
    reins_svg = f'<g id="{u}_a34_reins">{"".join(reins_lines)}</g>'

    # 8. Near-side foreshortened 12-spoke chariot wheel
    near_wheel_svg = (
        f'<g transform="translate(-88 26) scale(0.95 0.54)">'
        f'{_build_wheel_svg(0, 0, 48.0, wheel_rot, theme, f"{u}_a34n", is_far=False)}'
        f'</g>'
    )

    return (
        f'<g id="{u}_ratha_aerial34_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{tracks_svg}'
        f'{shadow_svg}'
        f'{dust_back_svg}'
        f'{far_wheel_svg}'
        f'{yoke_svg}'
        f'{"".join(horses_svg)}'
        f'{hull_and_canopy_svg}'
        f'{reins_svg}'
        f'{near_wheel_svg}'
        f'{dust_front_svg}'
        f'</g>'
    )


def _build_chariot_bird_eye_view(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    fac: str,
    theme: Dict[str, str],
    num_horses: int,
    flip_x: float,
    rider_svg: str,
    charioteer_svg: str,
    dust: bool,
    u: str,
    defs_svg: str,
    heading_deg: float = 0.0,
    track_curve: float = 0.0,
    show_archer_bow: bool = False,
    bow_draw: float = 0.5,
    arrow_color: str = _DIVINE_AMBER,
) -> str:
    """
    True overhead Bird's-Eye (top-down) view of a 4-horse Indian epic war
    chariot: curving twin wheel-rut dust tracks, soft directional cast shadows,
    4 horses abreast with fluttering dorsal manes and embroidered caparisons,
    shoulder-aligned gilded yoke bar, edge-on spinning brass-rimmed wheels,
    ornate stepped golden Mandapa lotus roof dome, and trailing swallowtail
    war-dhvaja flag with ground shadow.
    """
    t_w = t % 1.0
    sway = math.sin(t * 4.0 * math.pi) * 2.2
    scroll_dash = (t_w * 140.0) % 28.0
    flag_wave1 = math.sin(t * 2.0 * math.pi * 2.6) * 12.5
    flag_wave2 = math.sin(t * 2.0 * math.pi * 2.6 - 1.15) * 19.5
    flag_wave3 = math.sin(t * 2.0 * math.pi * 2.6 - 2.10) * 23.0
    curve = max(-1.0, min(1.0, _finite_float(track_curve, 0.0)))
    hdg = _finite_float(heading_deg, 0.0)

    # 1. Curving twin parallel top-down wheel-rut dust tracks
    c_mid = curve * 18.0
    c_end = curve * 52.0
    rut_top_d = f"M -92 -50 Q -182 {_fmt(-52 + c_mid)} -285 {_fmt(-46 + c_end)}"
    rut_bot_d = f"M -92 50 Q -182 {_fmt(52 + c_mid)} -285 {_fmt(46 + c_end)}"
    tracks_svg = (
        f'<g id="{u}_be_tracks">'
        # Wide soft disturbed-earth dust wake along the curving wheel tracks
        f'<path d="{rut_top_d}" fill="none" stroke="{_FIBER_OCHRE}" stroke-width="18.0" stroke-linecap="round" opacity="0.26"/>'
        f'<path d="{rut_bot_d}" fill="none" stroke="{_FIBER_OCHRE}" stroke-width="18.0" stroke-linecap="round" opacity="0.26"/>'
        # Deep compacted wheel-rut grooves
        f'<path d="{rut_top_d}" fill="none" stroke="{_DARK_WOOD}" stroke-width="8.5" stroke-linecap="round" opacity="0.42"/>'
        f'<path d="{rut_bot_d}" fill="none" stroke="{_DARK_WOOD}" stroke-width="8.5" stroke-linecap="round" opacity="0.42"/>'
        # Animated scrolling wheel-rim tread ticks
        f'<path d="{rut_top_d}" fill="none" stroke="{_BARK_UMBER}" stroke-width="5.2" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-scroll_dash)}" opacity="0.62"/>'
        f'<path d="{rut_bot_d}" fill="none" stroke="{_BARK_UMBER}" stroke-width="5.2" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-scroll_dash)}" opacity="0.62"/>'
        # Sunlit warm parchment ridge highlights on upper rim of each rut
        f'<path d="M -92 -54 Q -182 {_fmt(-56 + c_mid)} -285 {_fmt(-50 + c_end)}" '
        f'fill="none" stroke="{_MORNING_HAZE}" stroke-width="2.4" stroke-linecap="round" opacity="0.58"/>'
        f'<path d="M -92 46 Q -182 {_fmt(48 + c_mid)} -285 {_fmt(42 + c_end)}" '
        f'fill="none" stroke="{_MORNING_HAZE}" stroke-width="2.4" stroke-linecap="round" opacity="0.58"/>'
        f'</g>'
    )

    # 2. Soft directional cast shadow (sun upper-left -> cast down-right +12, +18)
    shadow_flag = (
        f'<path d="M -134 16 Q -180 {_fmt(18 + flag_wave1 * 0.9)} -252 {_fmt(20 + flag_wave2 * 0.9)} '
        f'L -238 {_fmt(29 + flag_wave2 * 0.85)} L -254 {_fmt(36 + flag_wave3 * 0.85)} '
        f'Q -182 {_fmt(34 + flag_wave1 * 0.8)} -134 26 Z" '
        f'fill="{_SHADOW_AMBIENT}" opacity="0.16"/>'
    )
    shadow_svg = (
        f'<g id="{u}_be_shadow">'
        # Soft outer ambient penumbra
        f'<ellipse cx="-78" cy="18" rx="94" ry="64" fill="{_SHADOW_AMBIENT}" opacity="0.14"/>'
        # Shaped hull + canopy + wheels directional cast shadow
        f'<path d="M -136 -24 L -16 -24 C 12 -22 28 -4 28 14 C 28 32 12 52 -16 54 L -136 54 Z" '
        f'fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'<rect x="-124" y="-42" width="84" height="14" rx="5" fill="{_SHADOW_AMBIENT}" opacity="0.18"/>'
        f'<rect x="-124" y="54" width="84" height="14" rx="5" fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        # Yoke pole shadow
        f'<line x1="-10" y1="13" x2="152" y2="13" stroke="{_SHADOW_AMBIENT}" stroke-width="7.0" stroke-linecap="round" opacity="0.18"/>'
        f'{shadow_flag}'
        f'</g>'
    )

    # 3. Billowing trailing ochre wheel dust plumes along the curving track
    dust_svg = ""
    if dust:
        d_shift = c_mid * 0.65
        dust_svg = (
            _build_crayon_dust_cloud_svg(-148, -50 + d_shift, t + 0.05, min(MAX_DUST_SCALE, 0.58), u, seed=41, is_far=True)
            + _build_crayon_dust_cloud_svg(-148, 52 + d_shift, t + 0.22, min(MAX_DUST_SCALE, 0.64), u, seed=42, is_far=False)
            + _build_crayon_dust_cloud_svg(-212, -49 + c_mid * 1.1, t + 0.42, min(MAX_DUST_SCALE, 0.52), u, seed=43, is_far=True)
            + _build_crayon_dust_cloud_svg(-212, 49 + c_mid * 1.1, t + 0.60, min(MAX_DUST_SCALE, 0.56), u, seed=44, is_far=True)
        )

    # 4. Top-down horses abreast (0..8) with fluttering dorsal manes
    horses_svg: List[str] = []
    bridle_pts: List[Tuple[float, float]] = []
    if num_horses > 0:
        span_y = min(132.0, max(36.0, (num_horses - 1) * 38.0))
        for idx in range(num_horses):
            frac = (idx / max(1, num_horses - 1)) - 0.5 if num_horses > 1 else 0.0
            hy = frac * span_y
            hx = 122.0 + (10.0 if abs(frac) < 0.25 else -2.0)
            ph = idx * 1.57
            h_svg, bp = _build_aerial_horse_svg(hx, hy, t, ph, 0.88, theme, u, idx, is_bird_eye=True)
            horses_svg.append(h_svg)
            bridle_pts.append(bp)

    # 5. Yoke pole & shoulder-aligned crossbar seen from above
    yoke_svg = ""
    if num_horses > 0:
        yoke_x = 144.0
        yoke_half_y = min(74.0, max(24.0, (num_horses - 1) * 21.0 + 10.0))
        yoke_svg = (
            f'<g id="{u}_be_yoke">'
            # Central carved draught pole (Isha)
            f'<line x1="-18" y1="0" x2="{_fmt(yoke_x + 4)}" y2="0" stroke="{_INK}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<line x1="-18" y1="0" x2="{_fmt(yoke_x + 4)}" y2="0" stroke="{theme["wood_hi"]}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<line x1="-10" y1="-1.2" x2="{_fmt(yoke_x)}" y2="-1.2" stroke="{_GOLD_GLINT}" stroke-width="1.3" opacity="0.65"/>'
            # Shoulder-aligned gilded yoke crossbar (Yuga)
            f'<line x1="{_fmt(yoke_x)}" y1="{_fmt(-yoke_half_y)}" x2="{_fmt(yoke_x)}" y2="{_fmt(yoke_half_y)}" '
            f'stroke="{_INK}" stroke-width="7.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(yoke_x)}" y1="{_fmt(-yoke_half_y)}" x2="{_fmt(yoke_x)}" y2="{_fmt(yoke_half_y)}" '
            f'stroke="{theme["metal_hi"]}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(yoke_x)}" cy="{_fmt(-yoke_half_y)}" r="4.2" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5"/>'
            f'<circle cx="{_fmt(yoke_x)}" cy="{_fmt(yoke_half_y)}" r="4.2" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5"/>'
            f'</g>'
        )

    # 6. Top-down edge-on left & right wheels with spinning rim ticks & gilded axle bosses
    tick_off = (t_w * 54.0) % 12.0
    wheels_svg = (
        f'<g id="{u}_be_wheels">'
        # Axle beam
        f'<line x1="-92" y1="-60" x2="-92" y2="60" stroke="{_INK}" stroke-width="8.5"/>'
        f'<line x1="-92" y1="-60" x2="-92" y2="60" stroke="{theme["metal_mid"]}" stroke-width="4.5"/>'
        # Top (left) wheel seen edge-on
        f'<rect x="-134" y="-58" width="84" height="15" rx="5.5" fill="{theme["wood_mid"]}" stroke="{_INK}" stroke-width="2.5"/>'
        f'<line x1="-130" y1="-50.5" x2="-54" y2="-50.5" stroke="{theme["metal_hi"]}" stroke-width="4.4" '
        f'stroke-dasharray="6 6" stroke-dashoffset="{_fmt(-tick_off)}"/>'
        f'<line x1="-128" y1="-53.5" x2="-56" y2="-53.5" stroke="{_GOLD_GLINT}" stroke-width="1.4" opacity="0.72"/>'
        f'<rect x="-98" y="-65" width="12" height="8" rx="2.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        # Bottom (right) wheel seen edge-on
        f'<rect x="-134" y="43" width="84" height="15" rx="5.5" fill="{theme["wood_mid"]}" stroke="{_INK}" stroke-width="2.5"/>'
        f'<line x1="-130" y1="50.5" x2="-54" y2="50.5" stroke="{theme["metal_hi"]}" stroke-width="4.4" '
        f'stroke-dasharray="6 6" stroke-dashoffset="{_fmt(-tick_off)}"/>'
        f'<line x1="-128" y1="47.5" x2="-56" y2="47.5" stroke="{_GOLD_GLINT}" stroke-width="1.4" opacity="0.72"/>'
        f'<rect x="-98" y="57" width="12" height="8" rx="2.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'</g>'
    )

    # 7. Top-down Chariot Hull, Stepped Golden Mandapa Lotus Roof & Swallowtail Dhvaja
    asura_spikes = ""
    if fac == "asura_bronze":
        asura_spikes = (
            f'<polygon points="-6,-27 19,-39 3,-12" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<polygon points="-6,27 19,39 3,12" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        )

    # Sculpted 8-petal pointed radial lotus dome seen straight from above
    petals: List[str] = []
    for k in range(8):
        ang = math.radians(k * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pa, pb = -sa, ca
        bx0, by0 = -90.0 + ca * 14.0, sa * 13.0
        tip_x, tip_y = -90.0 + ca * 33.5, sa * 30.5
        c1x, c1y = -90.0 + ca * 24.0 + pa * 8.5, sa * 22.0 + pb * 8.0
        c2x, c2y = -90.0 + ca * 24.0 - pa * 8.5, sa * 22.0 - pb * 8.0
        p_col = theme["metal_hi"] if k % 2 == 0 else theme["cloth_acc"]
        petals.append(
            f'<path d="M {_fmt(bx0)} {_fmt(by0)} Q {_fmt(c1x)} {_fmt(c1y)} {_fmt(tip_x)} {_fmt(tip_y)} '
            f'Q {_fmt(c2x)} {_fmt(c2y)} {_fmt(bx0)} {_fmt(by0)} Z" '
            f'fill="{p_col}" stroke="{_INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        )

    # Optional archer bow peeking past the golden roof prow
    archer_bow_svg = ""
    if show_archer_bow:
        bd = max(0.0, min(1.0, bow_draw))
        archer_bow_svg = (
            f'<g id="{u}_be_archer_bow">'
            f'<path d="M -36 -26 Q -10 -12 -10 0 Q -10 12 -36 26" fill="none" stroke="{_INK}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M -36 -26 Q -10 -12 -10 0 Q -10 12 -36 26" fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="-36" y1="-26" x2="{_fmt(-38 - bd * 10)}" y2="0" stroke="{_IVORY_HI}" stroke-width="1.2"/>'
            f'<line x1="-36" y1="26" x2="{_fmt(-38 - bd * 10)}" y2="0" stroke="{_IVORY_HI}" stroke-width="1.2"/>'
            f'<line x1="{_fmt(-38 - bd * 10)}" y1="0" x2="{_fmt(18 - bd * 4)}" y2="0" stroke="{arrow_color}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<polygon points="{_fmt(24 - bd * 4)},0 {_fmt(15 - bd * 4)},-4 {_fmt(15 - bd * 4)},4" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="0.9"/>'
            f'</g>'
        )

    # Heroic trailing swallowtail war-dhvaja banner with multi-wave ripple & emblem
    flag_top_d = (
        f"M -142 -6 Q -188 {_fmt(-8 + flag_wave1)} -264 {_fmt(-4 + flag_wave2)} "
        f"L -246 {_fmt(6 + flag_wave2 * 0.92)} "
        f"L -266 {_fmt(16 + flag_wave3 * 0.88)} "
        f"Q -190 {_fmt(14 + flag_wave1 * 0.85)} -142 9 Z"
    )
    flag_emblem_x = -188.0
    flag_emblem_y = 3.5 + flag_wave1 * 0.72
    banner_svg = (
        f'<g id="{u}_be_banner">'
        f'<path d="{flag_top_d}" fill="{theme["flag_main"]}" stroke="{theme["flag_border"]}" '
        f'stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="{flag_top_d}" fill="none" stroke="{_INK}" stroke-width="1.7" stroke-linejoin="round"/>'
        # Sunlit top fold crest highlight along streaming banner
        f'<path d="M -148 -2 Q -190 {_fmt(-3 + flag_wave1 * 0.92)} -248 {_fmt(1 + flag_wave2 * 0.90)}" '
        f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.0" stroke-linecap="round" opacity="0.72"/>'
        # Faction emblem medallion on banner
        f'<circle cx="{_fmt(flag_emblem_x)}" cy="{_fmt(flag_emblem_y)}" r="6.2" '
        f'fill="{theme["emblem_col"]}" stroke="{theme["flag_border"]}" stroke-width="1.4"/>'
        f'<circle cx="{_fmt(flag_emblem_x)}" cy="{_fmt(flag_emblem_y)}" r="2.4" fill="{_GOLD_GLINT}"/>'
        # Gilded banner mast finial boss
        f'<circle cx="-142" cy="1.5" r="5.6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<circle cx="-143.2" cy="0.3" r="2.1" fill="{_GOLD_GLINT}"/>'
        f'</g>'
    )

    hull_svg = (
        f'<g id="{u}_be_hull" transform="translate(0 {_fmt(sway)})">'
        # Chariot hull & sculpted curved lotus prow
        f'<path d="M -150 -40 L -26 -40 C 4 -38 18 -19 18 0 C 18 19 4 38 -26 40 L -150 40 Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M -142 -32 L -30 -32 C -6 -30 7 -15 7 0 C 7 15 -6 30 -30 32 L -142 32 Z" '
        f'fill="{theme["wood_lo"]}" stroke="{theme["metal_hi"]}" stroke-width="2.4"/>'
        # Prow golden lotus crest
        f'<path d="M 4 -10 Q 15 0 4 10 Q 10 0 4 -10 Z" fill="{_GOLD_GLINT}" opacity="0.82"/>'
        f'{asura_spikes}'
        # Charioteer (Sarathi) shoulders, draped angavastra & crown/turban near prow
        f'<ellipse cx="-24" cy="0" rx="11.5" ry="15.5" fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="1.7"/>'
        f'<path d="M -28 -11 Q -18 0 -28 11" fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="-21" cy="0" r="6.8" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-22.2" cy="-1.5" r="2.4" fill="{_GOLD_GLINT}"/>'
        f'{archer_bow_svg}'
        # Stepped Golden Mandapa Canopy Roof (outer gilded eave + brocade slope + lotus dome)
        f'<rect x="-144" y="-40" width="106" height="80" rx="15" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="3.1"/>'
        f'<rect x="-137" y="-33" width="92" height="66" rx="11" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.2"/>'
        f'<rect x="-131" y="-27" width="80" height="54" rx="8" '
        f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="2.0" stroke-dasharray="6 4" opacity="0.88"/>'
        # Sunlit top-left eave bevel highlight
        f'<path d="M -134 -37 L -48 -37" stroke="{_GOLD_GLINT}" stroke-width="2.4" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M -141 -28 L -141 26" stroke="{_GOLD_GLINT}" stroke-width="2.0" stroke-linecap="round" opacity="0.68"/>'
        # 4 Gilded corner Kalasha spire finials
        f'<circle cx="-137" cy="-34" r="5.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-138" cy="-35" r="1.8" fill="{_GOLD_GLINT}"/>'
        f'<circle cx="-44" cy="-34" r="5.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-45" cy="-35" r="1.8" fill="{_GOLD_GLINT}"/>'
        f'<circle cx="-137" cy="34" r="5.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-138" cy="33" r="1.8" fill="{_GOLD_GLINT}"/>'
        f'<circle cx="-44" cy="34" r="5.2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-45" cy="33" r="1.8" fill="{_GOLD_GLINT}"/>'
        # Radial pointed lotus petals
        f'{"".join(petals)}'
        # Central stepped golden Kalasha dome boss seen from directly above
        f'<circle cx="-90" cy="0" r="17.5" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.3"/>'
        f'<circle cx="-90" cy="0" r="11.0" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-91.5" cy="-1.5" r="5.5" fill="{_GOLD_GLINT}" opacity="0.92"/>'
        f'<circle cx="-90" cy="0" r="3.0" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="0.9"/>'
        f'{banner_svg}'
        f'</g>'
    )

    # 8. Taut braided golden reins fanning from charioteer hands to all 4 horse bridles
    reins_lines: List[str] = []
    for idx, (bx, by) in enumerate(bridle_pts):
        mx = (-16.0 + bx) * 0.50
        my = (sway + by) * 0.52 + math.sin(t * 4.0 * math.pi + idx * 1.1) * 2.2
        reins_lines.append(
            f'<path d="M -16 {_fmt(sway)} Q {_fmt(mx)} {_fmt(my)} {_fmt(bx)} {_fmt(by)}" '
            f'fill="none" stroke="{_INK}" stroke-width="2.3" opacity="0.72"/>'
            f'<path d="M -16 {_fmt(sway)} Q {_fmt(mx)} {_fmt(my)} {_fmt(bx)} {_fmt(by)}" '
            f'fill="none" stroke="{theme["harness_col"]}" stroke-width="1.35"/>'
        )
    reins_svg = f'<g id="{u}_be_reins">{"".join(reins_lines)}</g>'

    rot_attr = f' rotate({_fmt(hdg)})' if abs(hdg) > 0.01 else ''
    return (
        f'<g id="{u}_ratha_birdeye_root" transform="translate({_fmt(cx)} {_fmt(cy)}){rot_attr} '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{tracks_svg}'
        f'{shadow_svg}'
        f'{dust_svg}'
        f'{wheels_svg}'
        f'{yoke_svg}'
        f'{"".join(horses_svg)}'
        f'{reins_svg}'
        f'{hull_svg}'
        f'</g>'
    )



def _build_overhead_dorsal_horse_svg(
    hx3: float,
    hy3: float,
    t: float,
    phase_offset: float,
    h_scale: float,
    theme: Dict[str, str],
    uid: str,
    horse_idx: int,
    cam: bpc.PitchCamera,
    pitch_deg: float,
) -> Tuple[str, Tuple[float, float]]:
    """
    Unified pitch-continuous (40-60 deg) galloping dorsal warhorse projected
    through ``birdseye_projection_core.PitchCamera`` with grounded altitude
    shadow via ``bpc.project_altitude_shadow``, 4 alternating striding legs,
    restrained hoof-contact dust, crimson-gold brocade caparison, 3-ribbon
    fluttering dorsal mane, plumed kalgi crest, and glinting bit-rings.

    Returns ``(svg_group, (bridle_sx, bridle_sy))`` in chariot local coords.
    """
    hx3 = _finite_float(hx3, 120.0)
    hy3 = _finite_float(hy3, 0.0)
    t = _finite_float(t, 0.0)
    h_scale = max(0.35, min(1.8, _finite_float(h_scale, 0.90)))
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    st = bpc.steepness_t(pitch_deg)

    phase = t * 2.0 * math.pi * 3.0 + phase_offset
    stride_f = math.sin(phase) * 16.0
    stride_h = math.sin(phase + math.pi) * 14.0
    loft = max(0.0, math.sin(phase) * 7.5 + 3.0)
    sway_y = math.cos(phase) * (2.4 + 1.4 * (1.0 - st))
    tail_w1 = math.sin(phase - 0.50) * 10.5
    tail_w2 = math.sin(phase - 1.30) * 16.5
    mane_w1 = math.sin(phase - 0.25) * 4.8
    mane_w2 = math.sin(phase - 0.95) * 7.2
    mane_w3 = math.sin(phase - 1.65) * 8.6
    ear_pin = math.sin(phase + 0.30) * 1.6

    def pt(lx: float, ly: float, lz: float) -> Tuple[float, float]:
        return cam.project(
            hx3 + lx * h_scale,
            hy3 + sway_y + ly * h_scale,
            (lz + loft) * h_scale,
        )

    def pt_g(lx: float, ly: float) -> Tuple[float, float]:
        return cam.project(hx3 + lx * h_scale, hy3 + sway_y + ly * h_scale, 0.0)

    ink = _INK
    body_fill = theme["horse_mid"]
    body_hi = theme["horse_hi"]
    body_sh = theme["horse_sh"]
    cap_main = _CRIMSON if theme["cloth_main"] != _SUTALA_PLUM else _KUMKUM
    cap_acc = theme["trapping_col"]
    gold_hi = theme["metal_hi"]
    cap_trim = _GOLD_GLINT if gold_hi == _GOLD_BRIGHT else gold_hi
    sw = 2.05 * h_scale

    # 1. Grounded altitude shadow via bpc.project_altitude_shadow
    g_cx, g_cy = pt_g(4.0, 0.0)
    sh = bpc.project_altitude_shadow(
        cx=g_cx,
        cy=g_cy,
        altitude_px=(14.0 + loft) * h_scale,
        pitch_deg=pitch_deg,
        radius_x=44.0 * h_scale,
        sun_az=35.0,
        sun_el=48.0,
    )
    shadow_svg = (
        f'<ellipse cx="{_fmt(sh["sx"])}" cy="{_fmt(sh["sy"])}" '
        f'rx="{_fmt(sh["rx"])}" ry="{_fmt(sh["ry"] * 0.48)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.62)}"/>'
        f'<ellipse cx="{_fmt(g_cx + sh["offset_x"] * 0.45)}" cy="{_fmt(g_cy + sh["offset_y"] * 0.45)}" '
        f'rx="{_fmt(sh["rx"] * 0.72)}" ry="{_fmt(sh["ry"] * 0.34)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.72)}"/>'
    )

    # 2. Restrained hoof-contact ochre dust puffs on ground plane
    hoof_dust_parts: List[str] = []
    if stride_f > 6.5:
        hx_d, hy_d = pt_g(36.0 + stride_f * 0.85, -10.5)
        hd_op = min(0.54, (stride_f - 6.5) / 15.0)
        rx_d, ry_d = cam.ellipse_radii(8.2 * h_scale, 4.6 * h_scale, 0.0)
        hoof_dust_parts.append(
            f'<ellipse cx="{_fmt(hx_d)}" cy="{_fmt(hy_d)}" rx="{_fmt(rx_d)}" ry="{_fmt(max(2.0, ry_d))}" '
            f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
            f'<ellipse cx="{_fmt(hx_d - 2.0)}" cy="{_fmt(hy_d)}" rx="{_fmt(rx_d * 0.56)}" ry="{_fmt(max(1.4, ry_d * 0.58))}" '
            f'fill="{_MORNING_HAZE}" opacity="{_fmt(hd_op * 0.85)}"/>'
        )
    if -stride_f > 6.5:
        hx_d, hy_d = pt_g(36.0 - stride_f * 0.80, 10.5)
        hd_op = min(0.54, (-stride_f - 6.5) / 15.0)
        rx_d, ry_d = cam.ellipse_radii(8.2 * h_scale, 4.6 * h_scale, 0.0)
        hoof_dust_parts.append(
            f'<ellipse cx="{_fmt(hx_d)}" cy="{_fmt(hy_d)}" rx="{_fmt(rx_d)}" ry="{_fmt(max(2.0, ry_d))}" '
            f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
        )
    if abs(stride_h) > 6.5:
        hy_side = -10.0 if stride_h > 0 else 10.0
        hx_d, hy_d = pt_g(-36.0 - abs(stride_h) * 0.72, hy_side)
        hd_op = min(0.48, (abs(stride_h) - 6.5) / 14.0)
        rx_d, ry_d = cam.ellipse_radii(8.6 * h_scale, 4.8 * h_scale, 0.0)
        hoof_dust_parts.append(
            f'<ellipse cx="{_fmt(hx_d)}" cy="{_fmt(hy_d)}" rx="{_fmt(rx_d)}" ry="{_fmt(max(2.0, ry_d))}" '
            f'fill="{_SANDSTONE}" opacity="{_fmt(hd_op)}"/>'
        )

    # Helper to draw a 3D projected striding leg from shoulder/hip to hoof
    def _leg(sx0: float, sy0: float, ex0: float, ey0: float, ez0: float, col: str) -> str:
        p0 = pt(sx0 - 3.0, sy0, 22.0)
        p1 = pt(sx0 + 3.5, sy0, 22.0)
        p2 = pt(ex0 + 2.4, ey0, ez0)
        p3 = pt(ex0 - 2.4, ey0, ez0)
        hf = pt(ex0, ey0, max(0.0, ez0 - 1.2))
        return (
            f'<polygon points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])}" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(1.45 * h_scale)}" stroke-linejoin="round"/>'
            f'<circle cx="{_fmt(hf[0])}" cy="{_fmt(hf[1])}" r="{_fmt(2.5 * h_scale)}" fill="{_INK_SEPIA}"/>'
        )

    # Far-side legs (y3 < 0) behind torso
    fl_z = max(0.0, 5.5 - max(0.0, stride_f) * 0.35)
    bl_z = max(0.0, 5.5 - max(0.0, stride_h) * 0.35)
    far_legs_svg = (
        _leg(23.0, -9.5, 36.0 + stride_f, -11.0, fl_z, body_sh)
        + _leg(-24.0, -9.5, -36.0 + stride_h, -11.0, bl_z, body_sh)
    )

    # Near-side legs (y3 > 0)
    fr_z = max(0.0, 5.5 - max(0.0, -stride_f) * 0.35)
    br_z = max(0.0, 5.5 - max(0.0, -stride_h) * 0.35)
    near_legs_svg = (
        _leg(23.0, 9.5, 36.0 - stride_f * 0.85, 11.0, fr_z, body_fill)
        + _leg(-24.0, 9.5, -36.0 - stride_h * 0.85, 11.0, br_z, body_fill)
    )

    # 3. Streaming multi-strand tail projected at croup elevation z=28
    t0 = pt(-34.0, -2.5, 29.0)
    t1 = pt(-52.0, tail_w1 - 4.5, 25.0)
    t2 = pt(-72.0, tail_w2 * 0.65 - 2.0, 21.0)
    t3 = pt(-58.0, tail_w1 + 3.5, 23.0)
    t4 = pt(-66.0, tail_w2 * 0.55 + 5.5, 19.0)
    t5 = pt(-50.0, tail_w1 + 7.5, 22.0)
    t6 = pt(-33.0, 4.0, 27.0)
    tail_svg = (
        f'<path d="M {_fmt(t0[0])} {_fmt(t0[1])} Q {_fmt(t1[0])} {_fmt(t1[1])} {_fmt(t2[0])} {_fmt(t2[1])} '
        f'Q {_fmt(t3[0])} {_fmt(t3[1])} {_fmt(t4[0])} {_fmt(t4[1])} '
        f'Q {_fmt(t5[0])} {_fmt(t5[1])} {_fmt(t6[0])} {_fmt(t6[1])} Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(1.6 * h_scale)}" stroke-linejoin="round"/>'
        f'<path d="M {_fmt(t0[0])} {_fmt(t0[1] + 1.2)} Q {_fmt(t1[0])} {_fmt(t1[1] + 2.0)} {_fmt(t2[0])} {_fmt(t2[1] + 1.5)}" '
        f'fill="none" stroke="{body_hi}" stroke-width="{_fmt(1.2 * h_scale)}" stroke-linecap="round" opacity="0.62"/>'
    )

    # 4. Sculpted torso: side-flank barrel depth (stronger at 40 deg) + broad dorsal back (stronger at 60 deg)
    flank_drop = 11.5 * cos_p * h_scale
    b_tail = pt(-38.0, 0.0, 27.0)
    b_croup_t = pt(-20.0, -15.5, 31.0)
    b_waist_t = pt(-2.0, -13.5, 30.0)
    b_shldr_t = pt(22.0, -15.0, 32.0)
    b_chest = pt(37.0, 0.0, 30.0)
    b_shldr_b = pt(22.0, 15.0, 30.0)
    b_waist_b = pt(-2.0, 13.5, 28.0)
    b_croup_b = pt(-20.0, 15.5, 29.0)

    # Shaded lower flank belly visible at 40-deg high angle
    flank_svg = (
        f'<path d="M {_fmt(b_tail[0])} {_fmt(b_tail[1] + flank_drop * 0.6)} '
        f'C {_fmt(b_croup_b[0])} {_fmt(b_croup_b[1] + flank_drop)} {_fmt(b_shldr_b[0])} {_fmt(b_shldr_b[1] + flank_drop)} '
        f'{_fmt(b_chest[0])} {_fmt(b_chest[1] + flank_drop * 0.65)} '
        f'L {_fmt(b_chest[0])} {_fmt(b_chest[1])} '
        f'C {_fmt(b_shldr_b[0])} {_fmt(b_shldr_b[1])} {_fmt(b_croup_b[0])} {_fmt(b_croup_b[1])} {_fmt(b_tail[0])} {_fmt(b_tail[1])} Z" '
        f'fill="{body_sh}" stroke="{ink}" stroke-width="{_fmt(sw * 0.88)}" stroke-linejoin="round"/>'
    )
    torso_svg = (
        f'<path d="M {_fmt(b_tail[0])} {_fmt(b_tail[1])} '
        f'C {_fmt(b_tail[0])} {_fmt(b_croup_t[1])} {_fmt(b_croup_t[0])} {_fmt(b_croup_t[1])} {_fmt(b_waist_t[0])} {_fmt(b_waist_t[1])} '
        f'C {_fmt(b_shldr_t[0])} {_fmt(b_shldr_t[1])} {_fmt(b_chest[0])} {_fmt(b_shldr_t[1])} {_fmt(b_chest[0])} {_fmt(b_chest[1])} '
        f'C {_fmt(b_chest[0])} {_fmt(b_shldr_b[1])} {_fmt(b_shldr_b[0])} {_fmt(b_shldr_b[1])} {_fmt(b_waist_b[0])} {_fmt(b_waist_b[1])} '
        f'C {_fmt(b_croup_b[0])} {_fmt(b_croup_b[1])} {_fmt(b_tail[0])} {_fmt(b_croup_b[1])} {_fmt(b_tail[0])} {_fmt(b_tail[1])} Z" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
    )
    hi_c = pt(-14.0, -5.0, 32.0)
    hi_s = pt(16.0, -4.5, 33.0)
    rx_hi1, ry_hi1 = cam.ellipse_radii(13.5 * h_scale, 6.0 * h_scale, 32.0)
    rx_hi2, ry_hi2 = cam.ellipse_radii(11.5 * h_scale, 5.5 * h_scale, 33.0)
    torso_hi_svg = (
        f'<ellipse cx="{_fmt(hi_c[0])}" cy="{_fmt(hi_c[1])}" rx="{_fmt(rx_hi1)}" ry="{_fmt(max(2.2, ry_hi1))}" fill="{body_hi}" opacity="0.68"/>'
        f'<ellipse cx="{_fmt(hi_s[0])}" cy="{_fmt(hi_s[1])}" rx="{_fmt(rx_hi2)}" ry="{_fmt(max(2.2, ry_hi2))}" fill="{body_hi}" opacity="0.66"/>'
    )

    # 5. Ornate royal caparison saddle blanket with gold brocade & lotus diamond
    cp1 = pt(-21.0, -13.2, 32.0)
    cp2 = pt(15.0, -12.4, 33.0)
    cp3 = pt(17.0, 12.6, 31.0)
    cp4 = pt(-21.0, 13.4, 30.0)
    dm1 = pt(-11.0, 0.0, 33.0)
    dm2 = pt(-2.0, -7.2, 33.5)
    dm3 = pt(7.5, 0.0, 33.5)
    dm4 = pt(-2.0, 7.2, 32.5)
    dmc = pt(-2.0, 0.0, 33.5)
    caparison_svg = (
        f'<polygon points="{_fmt(cp1[0])},{_fmt(cp1[1])} {_fmt(cp2[0])},{_fmt(cp2[1])} '
        f'{_fmt(cp3[0])},{_fmt(cp3[1])} {_fmt(cp4[0])},{_fmt(cp4[1])}" '
        f'fill="{cap_main}" stroke="{gold_hi}" stroke-width="{_fmt(1.9 * h_scale)}" stroke-linejoin="round"/>'
        f'<polygon points="{_fmt(dm1[0])},{_fmt(dm1[1])} {_fmt(dm2[0])},{_fmt(dm2[1])} '
        f'{_fmt(dm3[0])},{_fmt(dm3[1])} {_fmt(dm4[0])},{_fmt(dm4[1])}" '
        f'fill="{cap_acc}" stroke="{cap_trim}" stroke-width="{_fmt(1.25 * h_scale)}"/>'
        f'<circle cx="{_fmt(dmc[0])}" cy="{_fmt(dmc[1])}" r="{_fmt(2.4 * h_scale)}" fill="{_GOLD_GLINT}"/>'
    )

    # 6. Golden shoulder harness collar
    hc1 = pt(24.0, -12.5, 32.0)
    hcm = pt(31.0, 0.0, 33.0)
    hc2 = pt(24.0, 12.5, 31.0)
    collar_svg = (
        f'<path d="M {_fmt(hc1[0])} {_fmt(hc1[1])} Q {_fmt(hcm[0])} {_fmt(hcm[1])} {_fmt(hc2[0])} {_fmt(hc2[1])}" '
        f'fill="none" stroke="{ink}" stroke-width="{_fmt(4.0 * h_scale)}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(hc1[0])} {_fmt(hc1[1])} Q {_fmt(hcm[0])} {_fmt(hcm[1])} {_fmt(hc2[0])} {_fmt(hc2[1])}" '
        f'fill="none" stroke="{gold_hi}" stroke-width="{_fmt(2.2 * h_scale)}" stroke-linecap="round"/>'
    )

    # 7. Arched stallion neck & sculpted head stretching forward (rises to z=50 at poll!)
    nk_lt = pt(26.0, -8.8, 33.0)
    nk_rt = pt(26.0, 8.8, 32.0)
    hd_lt = pt(54.0, -5.8, 49.0)
    hd_rt = pt(54.0, 5.8, 48.0)
    mz_t = pt(67.0, -3.2, 42.0)
    mz_tip = pt(71.0, 0.0, 39.5)
    mz_b = pt(67.0, 3.2, 41.0)
    neck_head_svg = (
        f'<path d="M {_fmt(nk_lt[0])} {_fmt(nk_lt[1])} '
        f'Q {_fmt(hd_lt[0])} {_fmt(hd_lt[1])} {_fmt(mz_t[0])} {_fmt(mz_t[1])} '
        f'L {_fmt(mz_tip[0])} {_fmt(mz_tip[1])} L {_fmt(mz_b[0])} {_fmt(mz_b[1])} '
        f'Q {_fmt(hd_rt[0])} {_fmt(hd_rt[1])} {_fmt(nk_rt[0])} {_fmt(nk_rt[1])} Z" '
        f'fill="{body_hi}" stroke="{ink}" stroke-width="{_fmt(sw * 0.92)}" stroke-linejoin="round"/>'
    )
    # Pinned battle ears
    e_l0 = pt(48.0, -5.5, 49.0)
    e_l1 = pt(53.0, -11.5 - ear_pin, 55.0)
    e_l2 = pt(55.5, -4.0, 49.0)
    e_r0 = pt(48.0, 5.5, 48.0)
    e_r1 = pt(53.0, 11.5 + ear_pin, 54.0)
    e_r2 = pt(55.5, 4.0, 48.0)
    ears_svg = (
        f'<polygon points="{_fmt(e_l0[0])},{_fmt(e_l0[1])} {_fmt(e_l1[0])},{_fmt(e_l1[1])} {_fmt(e_l2[0])},{_fmt(e_l2[1])}" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(1.25 * h_scale)}" stroke-linejoin="round"/>'
        f'<polygon points="{_fmt(e_r0[0])},{_fmt(e_r0[1])} {_fmt(e_r1[0])},{_fmt(e_r1[1])} {_fmt(e_r2[0])},{_fmt(e_r2[1])}" '
        f'fill="{body_fill}" stroke="{ink}" stroke-width="{_fmt(1.25 * h_scale)}" stroke-linejoin="round"/>'
    )

    # 8. Fluttering 3-ribbon dorsal mane + royal plumed kalgi crest
    m0 = pt(52.0, -1.6, 50.0)
    m1 = pt(40.0, -7.2 + mane_w1 * 0.65, 46.0)
    m2 = pt(28.0, -4.8 + mane_w2 * 0.72, 41.0)
    m3 = pt(12.0, mane_w3 * 0.48, 35.0)
    m4 = pt(28.0, 4.5 + mane_w2 * 0.55, 39.0)
    m5 = pt(42.0, 3.6 + mane_w1 * 0.50, 45.0)
    m6 = pt(52.0, 1.8, 49.0)
    mane_svg = (
        f'<path d="M {_fmt(m0[0])} {_fmt(m0[1])} Q {_fmt(m1[0])} {_fmt(m1[1])} {_fmt(m2[0])} {_fmt(m2[1])} '
        f'Q {_fmt(m3[0] + 6.0)} {_fmt(m3[1])} {_fmt(m3[0])} {_fmt(m3[1])} '
        f'Q {_fmt(m4[0])} {_fmt(m4[1])} {_fmt(m5[0])} {_fmt(m5[1])} L {_fmt(m6[0])} {_fmt(m6[1])} Z" '
        f'fill="{theme["mane_col"]}" stroke="{ink}" stroke-width="{_fmt(1.4 * h_scale)}" stroke-linejoin="round"/>'
        f'<path d="M {_fmt(m0[0] - 2.0)} {_fmt(m0[1])} Q {_fmt(m1[0])} {_fmt(m1[1] + 2.0)} {_fmt(m3[0] + 2.0)} {_fmt(m3[1])}" '
        f'fill="none" stroke="{body_hi}" stroke-width="{_fmt(1.35 * h_scale)}" stroke-linecap="round" opacity="0.72"/>'
    )
    pl0 = pt(53.0, 0.0, 52.0)
    pl1 = pt(42.0, -6.5 + mane_w1 * 0.55, 62.0)
    pl2 = pt(32.0, -2.5 + mane_w2 * 0.68, 56.0)
    pl3 = pt(42.0, 4.8 + mane_w1 * 0.45, 58.0)
    plume_svg = (
        f'<path d="M {_fmt(pl0[0])} {_fmt(pl0[1])} Q {_fmt(pl1[0])} {_fmt(pl1[1])} {_fmt(pl2[0])} {_fmt(pl2[1])} '
        f'Q {_fmt(pl3[0])} {_fmt(pl3[1])} {_fmt(pl0[0])} {_fmt(pl0[1] + 1.2)} Z" '
        f'fill="{theme["plume_col"]}" stroke="{ink}" stroke-width="{_fmt(1.25 * h_scale)}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(pl0[0])}" cy="{_fmt(pl0[1])}" r="{_fmt(3.2 * h_scale)}" fill="{gold_hi}" stroke="{ink}" stroke-width="{_fmt(1.15 * h_scale)}"/>'
        f'<circle cx="{_fmt(pl0[0] - 0.6)}" cy="{_fmt(pl0[1] - 0.6)}" r="{_fmt(1.2 * h_scale)}" fill="{_GOLD_GLINT}"/>'
    )

    # 9. Golden bridle straps & glinting bit-rings
    br_l = pt(60.5, -4.8, 43.0)
    br_r = pt(60.5, 4.8, 42.5)
    br_mid = pt(60.5, 0.0, 42.8)
    bridle_svg = (
        f'<line x1="{_fmt(br_l[0])}" y1="{_fmt(br_l[1])}" x2="{_fmt(br_r[0])}" y2="{_fmt(br_r[1])}" '
        f'stroke="{gold_hi}" stroke-width="{_fmt(1.9 * h_scale)}" stroke-linecap="round"/>'
        f'<circle cx="{_fmt(br_l[0])}" cy="{_fmt(br_l[1])}" r="{_fmt(1.9 * h_scale)}" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="0.9"/>'
        f'<circle cx="{_fmt(br_r[0])}" cy="{_fmt(br_r[1])}" r="{_fmt(1.9 * h_scale)}" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="0.9"/>'
    )

    svg = (
        f'<g id="{uid}_ovh_{horse_idx}">'
        f'{shadow_svg}'
        f'{"".join(hoof_dust_parts)}'
        f'{far_legs_svg}'
        f'{tail_svg}'
        f'{flank_svg}'
        f'{torso_svg}'
        f'{torso_hi_svg}'
        f'{caparison_svg}'
        f'{collar_svg}'
        f'{near_legs_svg}'
        f'{neck_head_svg}'
        f'{ears_svg}'
        f'{mane_svg}'
        f'{plume_svg}'
        f'{bridle_svg}'
        f'</g>'
    )
    return (svg, br_mid)


def _build_chariot_unified_overhead_view(
    cx: float,
    cy: float,
    t: float,
    scale: float,
    fac: str,
    theme: Dict[str, str],
    num_horses: int,
    flip_x: float,
    rider_svg: str,
    charioteer_svg: str,
    dust: bool,
    u: str,
    defs_svg: str,
    pitch_deg: float = 50.0,
    heading_deg: float = 0.0,
    track_curve: float = 0.0,
    show_archer_bow: bool = False,
    bow_draw: float = 0.5,
    arrow_color: str = _DIVINE_AMBER,
    banner_emblem: Optional[str] = None,
) -> str:
    """
    Unified 3D-projected overhead 4-horse Indian epic war chariot powered by
    ``birdseye_projection_core.PitchCamera`` and ``bpc.project_altitude_shadow``
    spanning ``high_angle_40`` (40 deg) through ``birdseye_60`` (60 deg) and
    continuous ``camera_pitch_deg`` transitions:
      - Oval wheel-track dust ribbons trailing both wheels
      - Physically grounded altitude/ground shadows (canopy, hull, horses, banner)
      - Foreshortened 12-spoke brass-rimmed chariot wheels
      - 4 staggered galloping dorsal warhorses with taut golden reins
      - Foreshortened temple-carved tiered lotus Mandapa canopy & pillars
      - Fluttering multi-wave dhvaja war banner with faction heraldry
    """
    pitch_deg = bpc.pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    st = bpc.steepness_t(pitch_deg)
    cam = bpc.PitchCamera(pitch_deg=pitch_deg, facing=1, cx=0.0, cy=0.0, scale=1.0)

    t_w = t % 1.0
    bob_z = _compute_chassis_bob(t) * 0.55
    wheel_rot = (t * 1080.0) % 360.0
    scroll_dash = (t_w * 140.0) % 28.0
    flag_w1 = math.sin(t * 2.0 * math.pi * 2.5) * 12.0
    flag_w2 = math.sin(t * 2.0 * math.pi * 2.5 - 1.10) * 19.0
    flag_w3 = math.sin(t * 2.0 * math.pi * 2.5 - 2.05) * 23.0
    curve = max(-1.0, min(1.0, _finite_float(track_curve, 0.0)))
    hdg = _finite_float(heading_deg, 0.0)

    def pt(x3: float, y3: float, z3: float) -> Tuple[float, float]:
        return cam.project(x3, y3, z3)

    # 1. Oval wheel-track dust ribbons trailing both chariot wheels (y3 = -52, +52)
    c_mid = curve * 20.0
    c_end = curve * 54.0
    lt0 = pt(-92.0, -52.0, 0.0)
    lt1 = pt(-186.0, -52.0 + c_mid, 0.0)
    lt2 = pt(-292.0, -48.0 + c_end, 0.0)
    rt0 = pt(-92.0, 52.0, 0.0)
    rt1 = pt(-186.0, 52.0 + c_mid, 0.0)
    rt2 = pt(-292.0, 48.0 + c_end, 0.0)
    rut_l = f"M {_fmt(lt0[0])} {_fmt(lt0[1])} Q {_fmt(lt1[0])} {_fmt(lt1[1])} {_fmt(lt2[0])} {_fmt(lt2[1])}"
    rut_r = f"M {_fmt(rt0[0])} {_fmt(rt0[1])} Q {_fmt(rt1[0])} {_fmt(rt1[1])} {_fmt(rt2[0])} {_fmt(rt2[1])}"

    ribbon_ovals: List[str] = []
    for side_y in (-52.0, 52.0):
        for k in range(5):
            frac = (k + (t_w * 2.5) % 1.0) / 5.0
            rx3 = -112.0 - frac * 165.0
            ry3 = side_y + curve * (frac * frac) * 44.0
            ox, oy = pt(rx3, ry3, 0.0)
            erx, ery = cam.ellipse_radii(18.0 + frac * 14.0, 7.5 + frac * 5.0, 0.0)
            op = max(0.14, (0.48 - frac * 0.28) * (0.95 if dust else 0.45))
            ribbon_ovals.append(
                f'<ellipse cx="{_fmt(ox)}" cy="{_fmt(oy)}" rx="{_fmt(erx)}" ry="{_fmt(max(2.6, ery))}" '
                f'fill="{_SANDSTONE}" opacity="{_fmt(op)}"/>'
                f'<ellipse cx="{_fmt(ox - 2.0)}" cy="{_fmt(oy - 1.2)}" rx="{_fmt(erx * 0.62)}" ry="{_fmt(max(1.6, ery * 0.56))}" '
                f'fill="{_MORNING_HAZE}" opacity="{_fmt(op * 0.82)}"/>'
            )

    tracks_svg = (
        f'<g id="{u}_ov_tracks">'
        f'<path d="{rut_l}" fill="none" stroke="{_FIBER_OCHRE}" stroke-width="17.0" stroke-linecap="round" opacity="0.28"/>'
        f'<path d="{rut_r}" fill="none" stroke="{_FIBER_OCHRE}" stroke-width="17.0" stroke-linecap="round" opacity="0.28"/>'
        f'<path d="{rut_l}" fill="none" stroke="{_DARK_WOOD}" stroke-width="7.8" stroke-linecap="round" opacity="0.44"/>'
        f'<path d="{rut_r}" fill="none" stroke="{_DARK_WOOD}" stroke-width="7.8" stroke-linecap="round" opacity="0.44"/>'
        f'<path d="{rut_l}" fill="none" stroke="{_BARK_UMBER}" stroke-width="4.8" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-scroll_dash)}" opacity="0.62"/>'
        f'<path d="{rut_r}" fill="none" stroke="{_BARK_UMBER}" stroke-width="4.8" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-scroll_dash)}" opacity="0.62"/>'
        f'<path d="{rut_l}" fill="none" stroke="{_MORNING_HAZE}" stroke-width="2.1" stroke-linecap="round" opacity="0.54"/>'
        f'<path d="{rut_r}" fill="none" stroke="{_MORNING_HAZE}" stroke-width="2.1" stroke-linecap="round" opacity="0.54"/>'
        f'{"".join(ribbon_ovals)}'
        f'</g>'
    )

    # 2. Grounded altitude shadows via bpc.project_altitude_shadow
    hull_g = pt(-76.0, 0.0, 0.0)
    sh_hull = bpc.project_altitude_shadow(
        cx=hull_g[0], cy=hull_g[1], altitude_px=12.0, pitch_deg=pitch_deg, radius_x=92.0, sun_az=35.0, sun_el=48.0
    )
    sh_canopy = bpc.project_altitude_shadow(
        cx=hull_g[0] - 10.0, cy=hull_g[1], altitude_px=72.0, pitch_deg=pitch_deg, radius_x=72.0, sun_az=35.0, sun_el=48.0
    )
    sh_flag = bpc.project_altitude_shadow(
        cx=pt(-176.0, 0.0, 0.0)[0], cy=pt(-176.0, 0.0, 0.0)[1], altitude_px=116.0, pitch_deg=pitch_deg, radius_x=52.0, sun_az=35.0, sun_el=48.0
    )
    hc_rx, hc_ry = cam.ellipse_radii(84.0, 48.0, 0.0)
    shadow_svg = (
        f'<g id="{u}_ov_shadows">'
        f'<ellipse cx="{_fmt(hull_g[0])}" cy="{_fmt(hull_g[1] + 4.0)}" '
        f'rx="{_fmt(hc_rx)}" ry="{_fmt(max(12.0, hc_ry))}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'<ellipse cx="{_fmt(sh_hull["sx"])}" cy="{_fmt(sh_hull["sy"])}" '
        f'rx="{_fmt(sh_hull["rx"])}" ry="{_fmt(sh_hull["ry"] * 0.62)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh_hull["opacity"] * 0.72)}"/>'
        f'<ellipse cx="{_fmt(sh_canopy["sx"])}" cy="{_fmt(sh_canopy["sy"])}" '
        f'rx="{_fmt(sh_canopy["rx"])}" ry="{_fmt(sh_canopy["ry"] * 0.56)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh_canopy["opacity"] * 0.60)}"/>'
        f'<ellipse cx="{_fmt(sh_flag["sx"])}" cy="{_fmt(sh_flag["sy"])}" '
        f'rx="{_fmt(sh_flag["rx"])}" ry="{_fmt(sh_flag["ry"] * 0.28)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh_flag["opacity"] * 0.50)}"/>'
        f'</g>'
    )

    # 3. Trailing restrained wheel dust clouds (capped at MAX_DUST_SCALE)
    dust_far_svg = ""
    dust_near_svg = ""
    if dust:
        dfx, dfy = pt(-136.0, -52.0 + c_mid * 0.35, 4.0)
        dnx, dny = pt(-136.0, 52.0 + c_mid * 0.35, 4.0)
        dust_far_svg = _build_crayon_dust_cloud_svg(dfx, dfy, t + 0.06, min(MAX_DUST_SCALE, 0.54), u, seed=51, is_far=True)
        dust_near_svg = _build_crayon_dust_cloud_svg(dnx, dny, t + 0.22, min(MAX_DUST_SCALE, 0.60), u, seed=52, is_far=False)

    # 4. Far-side foreshortened 12-spoke wheel
    fw_x, fw_y = pt(-92.0, -52.0, 32.0 + bob_z * 0.25)
    wheel_sy = max(0.24, 0.22 + 0.44 * (1.0 - st))
    far_wheel_svg = (
        f'<g transform="translate({_fmt(fw_x)} {_fmt(fw_y)}) scale(0.92 {_fmt(wheel_sy)})">'
        f'{_build_wheel_svg(0.0, 0.0, 44.0, wheel_rot + 18.0, theme, f"{u}_ovwf", is_far=True)}'
        f'</g>'
    )

    # 5. Staggered 4-horse (0..8) galloping dorsal warhorse team, depth-sorted by y3
    horses_svg: List[str] = []
    bridle_pts: List[Tuple[float, float]] = []
    if num_horses > 0:
        span_y = min(132.0, max(38.0, (num_horses - 1) * 38.0))
        horse_specs: List[Tuple[float, float, float, int]] = []
        for idx in range(num_horses):
            frac = (idx / max(1, num_horses - 1)) - 0.5 if num_horses > 1 else 0.0
            hy3 = frac * span_y
            # Staggered heroic V-wedge gallop lead
            hx3 = 122.0 + (12.0 if abs(frac) < 0.25 else -4.0) + (4.0 if idx % 2 == 0 else -4.0)
            hsc = 0.85 + (frac + 0.5) * 0.09
            horse_specs.append((hy3, hx3, hsc, idx))
        horse_specs.sort(key=lambda item: item[0])
        for hy3, hx3, hsc, idx in horse_specs:
            ph = idx * 1.57
            h_svg, bp = _build_overhead_dorsal_horse_svg(
                hx3=hx3, hy3=hy3, t=t, phase_offset=ph, h_scale=hsc,
                theme=theme, uid=u, horse_idx=idx, cam=cam, pitch_deg=pitch_deg,
            )
            horses_svg.append(h_svg)
            bridle_pts.append(bp)

    # 6. Yoke pole (Isha) & shoulder-aligned gilded crossbar (Yuga)
    yoke_svg = ""
    if num_horses > 0:
        yoke_x = 144.0
        yoke_half = min(74.0, max(24.0, (num_horses - 1) * 21.0 + 10.0))
        yp0 = pt(-16.0, 0.0, 28.0 + bob_z * 0.35)
        yp1 = pt(yoke_x + 4.0, 0.0, 29.0)
        yc0 = pt(yoke_x, -yoke_half, 29.0)
        yc1 = pt(yoke_x, yoke_half, 29.0)
        yoke_svg = (
            f'<g id="{u}_ov_yoke">'
            f'<line x1="{_fmt(yp0[0])}" y1="{_fmt(yp0[1])}" x2="{_fmt(yp1[0])}" y2="{_fmt(yp1[1])}" '
            f'stroke="{_INK}" stroke-width="8.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(yp0[0])}" y1="{_fmt(yp0[1])}" x2="{_fmt(yp1[0])}" y2="{_fmt(yp1[1])}" '
            f'stroke="{theme["wood_hi"]}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(yc0[0])}" y1="{_fmt(yc0[1])}" x2="{_fmt(yc1[0])}" y2="{_fmt(yc1[1])}" '
            f'stroke="{_INK}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<line x1="{_fmt(yc0[0])}" y1="{_fmt(yc0[1])}" x2="{_fmt(yc1[0])}" y2="{_fmt(yc1[1])}" '
            f'stroke="{theme["metal_hi"]}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(yc0[0])}" cy="{_fmt(yc0[1])}" r="4.0" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.4"/>'
            f'<circle cx="{_fmt(yc1[0])}" cy="{_fmt(yc1[1])}" r="4.0" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.4"/>'
            f'</g>'
        )

    # 7. Chariot carved wooden hull, side parapet relief, crew & temple-carved Mandapa canopy
    z_bot = 16.0 + bob_z
    z_top = 56.0 + bob_z
    z_eave = 118.0 + bob_z
    z_t1 = 132.0 + bob_z
    z_t2 = 145.0 + bob_z
    z_spire = 162.0 + bob_z

    # Hull lower rim & upper parapet
    hl_bl = pt(-148.0, 38.0, z_bot)
    hl_br = pt(-24.0, 38.0, z_bot)
    hl_prow_b = pt(16.0, 0.0, z_bot + 4.0)
    hl_tl = pt(-148.0, 38.0, z_top)
    hl_tr = pt(-24.0, 38.0, z_top)
    hl_prow_t = pt(16.0, 0.0, z_top + 2.0)
    hl_fl = pt(-148.0, -38.0, z_top)
    hl_fr = pt(-24.0, -38.0, z_top)

    # Carved near-side hull facade (height scales naturally with cos_p)
    near_facade_svg = (
        f'<path d="M {_fmt(hl_tl[0])} {_fmt(hl_tl[1])} L {_fmt(hl_tr[0])} {_fmt(hl_tr[1])} '
        f'Q {_fmt(hl_prow_t[0])} {_fmt(hl_tr[1] - 4.0)} {_fmt(hl_prow_t[0])} {_fmt(hl_prow_t[1])} '
        f'L {_fmt(hl_prow_b[0])} {_fmt(hl_prow_b[1])} '
        f'Q {_fmt(hl_prow_b[0])} {_fmt(hl_br[1] - 4.0)} {_fmt(hl_br[0])} {_fmt(hl_br[1])} '
        f'L {_fmt(hl_bl[0])} {_fmt(hl_bl[1])} Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="2.9" stroke-linejoin="round"/>'
        # Scalloped saffron/crimson royal battle skirt along flank
        f'<path d="M {_fmt(hl_tl[0] + 6.0)} {_fmt((hl_tl[1] + hl_bl[1]) * 0.50)} '
        f'Q {_fmt((hl_tl[0] + hl_tr[0]) * 0.68)} {_fmt(hl_bl[1] + 5.0)} {_fmt((hl_tl[0] + hl_tr[0]) * 0.50)} {_fmt((hl_tl[1] + hl_bl[1]) * 0.54)} '
        f'Q {_fmt((hl_tl[0] + hl_tr[0]) * 0.30)} {_fmt(hl_bl[1] + 5.0)} {_fmt(hl_tr[0] - 4.0)} {_fmt((hl_tr[1] + hl_br[1]) * 0.50)} '
        f'L {_fmt(hl_tr[0] - 4.0)} {_fmt(hl_tr[1] + 3.0)} L {_fmt(hl_tl[0] + 6.0)} {_fmt(hl_tl[1] + 3.0)} Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="1.9" stroke-linejoin="round"/>'
    )

    # Top open deck & recessed floor
    deck_svg = (
        f'<path d="M {_fmt(hl_fl[0])} {_fmt(hl_fl[1])} L {_fmt(hl_fr[0])} {_fmt(hl_fr[1])} '
        f'C {_fmt(hl_prow_t[0] - 4.0)} {_fmt(hl_fr[1] + 2.0)} {_fmt(hl_prow_t[0] + 4.0)} {_fmt(hl_prow_t[1] - 12.0)} {_fmt(hl_prow_t[0])} {_fmt(hl_prow_t[1])} '
        f'C {_fmt(hl_prow_t[0] + 4.0)} {_fmt(hl_prow_t[1] + 12.0)} {_fmt(hl_prow_t[0] - 4.0)} {_fmt(hl_tr[1] - 2.0)} {_fmt(hl_tr[0])} {_fmt(hl_tr[1])} '
        f'L {_fmt(hl_tl[0])} {_fmt(hl_tl[1])} Z" '
        f'fill="{theme["wood_lo"]}" stroke="{theme["metal_hi"]}" stroke-width="2.8" stroke-linejoin="round"/>'
    )

    asura_spikes = ""
    if fac == "asura_bronze":
        sp1 = pt(-4.0, -28.0, z_top)
        sp2 = pt(22.0, -38.0, z_top + 4.0)
        sp3 = pt(4.0, -12.0, z_top)
        sp4 = pt(-4.0, 28.0, z_top)
        sp5 = pt(22.0, 38.0, z_top + 4.0)
        sp6 = pt(4.0, 12.0, z_top)
        asura_spikes = (
            f'<polygon points="{_fmt(sp1[0])},{_fmt(sp1[1])} {_fmt(sp2[0])},{_fmt(sp2[1])} {_fmt(sp3[0])},{_fmt(sp3[1])}" '
            f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.7"/>'
            f'<polygon points="{_fmt(sp4[0])},{_fmt(sp4[1])} {_fmt(sp5[0])},{_fmt(sp5[1])} {_fmt(sp6[0])},{_fmt(sp6[1])}" '
            f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.7"/>'
        )

    # Charioteer (Sarathi) & Hero Archer inside open compartment
    sar_sh = pt(-26.0, 0.0, z_top + 14.0)
    sar_hd = pt(-22.0, 0.0, z_top + 28.0)
    sar_hand = pt(-12.0, 0.0, z_top + 16.0)
    arc_sh = pt(-72.0, 0.0, z_top + 16.0)
    arc_hd = pt(-68.0, 0.0, z_top + 32.0)
    crew_svg = (
        f'<g id="{u}_ov_crew">'
        f'<ellipse cx="{_fmt(arc_sh[0])}" cy="{_fmt(arc_sh[1])}" rx="12.5" ry="{_fmt(11.5 * sin_p + 4.0)}" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="1.7"/>'
        f'<circle cx="{_fmt(arc_hd[0])}" cy="{_fmt(arc_hd[1])}" r="7.4" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<ellipse cx="{_fmt(sar_sh[0])}" cy="{_fmt(sar_sh[1])}" rx="11.0" ry="{_fmt(10.5 * sin_p + 3.5)}" '
        f'fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="{_fmt(sar_hd[0])}" cy="{_fmt(sar_hd[1])}" r="6.6" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.5"/>'
        f'</g>'
    )
    if show_archer_bow:
        bd = max(0.0, min(1.0, _finite_float(bow_draw, 0.5)))
        b_top = pt(-42.0, -24.0, z_top + 34.0)
        b_mid = pt(-16.0, 0.0, z_top + 26.0)
        b_bot = pt(-42.0, 24.0, z_top + 18.0)
        b_nock = pt(-48.0 - bd * 12.0, 0.0, z_top + 26.0)
        b_tip = pt(12.0 - bd * 4.0, 0.0, z_top + 26.0)
        crew_svg += (
            f'<g id="{u}_ov_bow">'
            f'<path d="M {_fmt(b_top[0])} {_fmt(b_top[1])} Q {_fmt(b_mid[0])} {_fmt(b_mid[1])} {_fmt(b_bot[0])} {_fmt(b_bot[1])}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<path d="M {_fmt(b_top[0])} {_fmt(b_top[1])} Q {_fmt(b_mid[0])} {_fmt(b_mid[1])} {_fmt(b_bot[0])} {_fmt(b_bot[1])}" '
            f'fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="2.1" stroke-linecap="round"/>'
            f'<line x1="{_fmt(b_top[0])}" y1="{_fmt(b_top[1])}" x2="{_fmt(b_nock[0])}" y2="{_fmt(b_nock[1])}" stroke="{_IVORY_HI}" stroke-width="1.25"/>'
            f'<line x1="{_fmt(b_bot[0])}" y1="{_fmt(b_bot[1])}" x2="{_fmt(b_nock[0])}" y2="{_fmt(b_nock[1])}" stroke="{_IVORY_HI}" stroke-width="1.25"/>'
            f'<line x1="{_fmt(b_nock[0])}" y1="{_fmt(b_nock[1])}" x2="{_fmt(b_tip[0])}" y2="{_fmt(b_tip[1])}" '
            f'stroke="{arrow_color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(b_tip[0])}" cy="{_fmt(b_tip[1])}" r="3.2" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="0.9"/>'
            f'</g>'
        )

    # 8. Taut golden reins from charioteer hands to all 4 projected horse bridles
    reins_lines: List[str] = []
    for idx, (bx, by) in enumerate(bridle_pts):
        reins_lines.append(
            _build_taut_rein_svg(
                sar_hand[0], sar_hand[1], bx, by, t, idx, theme,
                nom_span=195.0, is_far=(idx == 0 and num_horses >= 3),
            )
        )
    reins_svg = f'<g id="{u}_ov_reins">{"".join(reins_lines)}</g>'

    # 9. 4 Temple-Carved Gilded Pillars supporting the Mandapa canopy
    pillar_corners = [(-138.0, -34.0), (-42.0, -34.0), (-138.0, 34.0), (-42.0, 34.0)]
    pillars_svg: List[str] = []
    for px3, py3 in pillar_corners:
        pb = pt(px3, py3, z_top)
        pe = pt(px3, py3, z_eave)
        pillars_svg.append(
            f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pe[0])}" y2="{_fmt(pe[1])}" '
            f'stroke="{_INK}" stroke-width="7.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pe[0])}" y2="{_fmt(pe[1])}" '
            f'stroke="{theme["metal_hi"]}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(pe[0])}" cy="{_fmt(pe[1])}" r="4.0" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.3"/>'
        )

    # 10. Foreshortened Temple-Carved Stepped Lotus Mandapa Canopy
    def _rect_poly(x0: float, x1: float, y0: float, y1: float, z: float) -> str:
        c0 = pt(x0, y0, z)
        c1 = pt(x1, y0, z)
        c2 = pt(x1, y1, z)
        c3 = pt(x0, y1, z)
        return f"{_fmt(c0[0])},{_fmt(c0[1])} {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])} {_fmt(c3[0])},{_fmt(c3[1])}"

    # Temple-carved eave fascia + hanging golden torana tassel fringe along near & front eaves
    ev_bl = pt(-148.0, 42.0, z_eave - 9.0)
    ev_br = pt(-34.0, 42.0, z_eave - 9.0)
    ev_tl = pt(-148.0, 42.0, z_eave)
    ev_tr = pt(-34.0, 42.0, z_eave)
    eave_fascia = (
        f'<polygon points="{_fmt(ev_tl[0])},{_fmt(ev_tl[1])} {_fmt(ev_tr[0])},{_fmt(ev_tr[1])} '
        f'{_fmt(ev_br[0])},{_fmt(ev_br[1])} {_fmt(ev_bl[0])},{_fmt(ev_bl[1])}" '
        f'fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="2.0" stroke-linejoin="round"/>'
    )
    torana_beads: List[str] = []
    for k in range(7):
        tx3 = -140.0 + k * 16.5
        tb = pt(tx3, 42.5, z_eave - 10.0)
        torana_beads.append(
            f'<circle cx="{_fmt(tb[0])}" cy="{_fmt(tb[1])}" r="2.6" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="0.9"/>'
        )

    # Stepped temple roof tiers
    tier0_poly = _rect_poly(-148.0, -34.0, -42.0, 42.0, z_eave)
    tier1_poly = _rect_poly(-138.0, -44.0, -34.0, 34.0, z_t1)
    tier2_poly = _rect_poly(-124.0, -58.0, -24.0, 24.0, z_t2)

    # 4 gilded corner kalasha mini-spires on the Mandapa canopy
    corner_spires: List[str] = []
    for cx3, cy3 in [(-142.0, -36.0), (-40.0, -36.0), (-142.0, 36.0), (-40.0, 36.0)]:
        cs_b = pt(cx3, cy3, z_eave + 2.0)
        cs_t = pt(cx3, cy3, z_eave + 14.0)
        corner_spires.append(
            f'<line x1="{_fmt(cs_b[0])}" y1="{_fmt(cs_b[1])}" x2="{_fmt(cs_t[0])}" y2="{_fmt(cs_t[1])}" '
            f'stroke="{_INK}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(cs_b[0])}" cy="{_fmt(cs_b[1])}" r="4.6" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.4"/>'
            f'<circle cx="{_fmt(cs_t[0])}" cy="{_fmt(cs_t[1])}" r="2.2" fill="{_GOLD_GLINT}"/>'
        )

    # Sculpted 8-petal radial lotus dome projected at z_t2
    lotus_petals: List[str] = []
    for k in range(8):
        ang = math.radians(k * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pa, pb = -sa, ca
        p_in = pt(-91.0 + ca * 11.0, sa * 10.0, z_t2 + 3.0)
        p_tip = pt(-91.0 + ca * 31.0, sa * 27.0, z_t1 + 4.0)
        p_c1 = pt(-91.0 + ca * 21.0 + pa * 8.0, sa * 19.0 + pb * 7.5, z_t2 + 1.0)
        p_c2 = pt(-91.0 + ca * 21.0 - pa * 8.0, sa * 19.0 - pb * 7.5, z_t2 + 1.0)
        p_col = theme["metal_hi"] if k % 2 == 0 else theme["cloth_acc"]
        lotus_petals.append(
            f'<path d="M {_fmt(p_in[0])} {_fmt(p_in[1])} Q {_fmt(p_c1[0])} {_fmt(p_c1[1])} {_fmt(p_tip[0])} {_fmt(p_tip[1])} '
            f'Q {_fmt(p_c2[0])} {_fmt(p_c2[1])} {_fmt(p_in[0])} {_fmt(p_in[1])} Z" '
            f'fill="{p_col}" stroke="{_INK}" stroke-width="1.45" stroke-linejoin="round"/>'
        )

    dome_c = pt(-91.0, 0.0, z_t2 + 6.0)
    dome_rx, dome_ry = cam.ellipse_radii(16.0, 15.0, z_t2 + 6.0)
    spire_tip = pt(-91.0, 0.0, z_spire + 14.0)
    spire_l = pt(-95.0, 0.0, z_t2 + 10.0)
    spire_r = pt(-87.0, 0.0, z_t2 + 10.0)

    canopy_svg = (
        f'<g id="{u}_ov_canopy">'
        f'{eave_fascia}'
        f'{"".join(torana_beads)}'
        f'<polygon points="{tier0_poly}" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<polygon points="{tier1_poly}" fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<polygon points="{tier2_poly}" fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'{"".join(corner_spires)}'
        f'{"".join(lotus_petals)}'
        f'<ellipse cx="{_fmt(dome_c[0])}" cy="{_fmt(dome_c[1])}" rx="{_fmt(dome_rx)}" ry="{_fmt(max(5.5, dome_ry))}" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.1"/>'
        f'<ellipse cx="{_fmt(dome_c[0])}" cy="{_fmt(dome_c[1])}" rx="{_fmt(dome_rx * 0.62)}" ry="{_fmt(max(3.6, dome_ry * 0.62))}" '
        f'fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.4"/>'
        f'<polygon points="{_fmt(spire_l[0])},{_fmt(spire_l[1])} {_fmt(spire_tip[0])},{_fmt(spire_tip[1])} {_fmt(spire_r[0])},{_fmt(spire_r[1])}" '
        f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(spire_tip[0])}" cy="{_fmt(spire_tip[1])}" r="3.2" fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="1.1"/>'
        f'</g>'
    )

    # 11. Fluttering multi-wave dhvaja war banner rising from rear mast
    mast_b = pt(-145.0, 0.0, z_top + 4.0)
    mast_t = pt(-145.0, 0.0, z_spire + 32.0)
    f_top_0 = pt(-145.0, -3.5, z_spire + 26.0)
    f_top_1 = pt(-192.0, -6.0 + flag_w1, z_spire + 22.0)
    f_top_2 = pt(-268.0, -4.0 + flag_w2, z_spire + 14.0)
    f_notch = pt(-248.0, 5.0 + flag_w2 * 0.90, z_spire + 4.0)
    f_bot_2 = pt(-270.0, 14.0 + flag_w3 * 0.88, z_spire - 4.0)
    f_bot_1 = pt(-194.0, 12.0 + flag_w1 * 0.84, z_spire - 2.0)
    f_bot_0 = pt(-145.0, 5.5, z_spire - 6.0)
    flag_d = (
        f"M {_fmt(f_top_0[0])} {_fmt(f_top_0[1])} "
        f"Q {_fmt(f_top_1[0])} {_fmt(f_top_1[1])} {_fmt(f_top_2[0])} {_fmt(f_top_2[1])} "
        f"L {_fmt(f_notch[0])} {_fmt(f_notch[1])} L {_fmt(f_bot_2[0])} {_fmt(f_bot_2[1])} "
        f"Q {_fmt(f_bot_1[0])} {_fmt(f_bot_1[1])} {_fmt(f_bot_0[0])} {_fmt(f_bot_0[1])} Z"
    )
    emb_key = str(banner_emblem).strip().lower() if banner_emblem else theme.get("emblem", "solar")
    emb_pt = pt(-192.0, 3.0 + flag_w1 * 0.72, z_spire + 9.0)
    if emb_key == "serpent":
        emb_svg = (
            f'<path d="M {_fmt(emb_pt[0] + 8.0)} {_fmt(emb_pt[1] - 4.0)} '
            f'Q {_fmt(emb_pt[0] - 2.0)} {_fmt(emb_pt[1] - 6.0)} {_fmt(emb_pt[0])} {_fmt(emb_pt[1] + 1.0)} '
            f'Q {_fmt(emb_pt[0] + 2.0)} {_fmt(emb_pt[1] + 6.0)} {_fmt(emb_pt[0] - 8.0)} {_fmt(emb_pt[1] + 5.0)}" '
            f'fill="none" stroke="{theme["emblem_col"]}" stroke-width="2.6" stroke-linecap="round"/>'
        )
    elif emb_key == "spiked":
        emb_svg = (
            f'<polygon points="{_fmt(emb_pt[0])},{_fmt(emb_pt[1] - 7.5)} {_fmt(emb_pt[0] + 7.5)},{_fmt(emb_pt[1])} '
            f'{_fmt(emb_pt[0])},{_fmt(emb_pt[1] + 7.5)} {_fmt(emb_pt[0] - 7.5)},{_fmt(emb_pt[1])}" '
            f'fill="{theme["emblem_col"]}" stroke="{_INK}" stroke-width="1.2"/>'
        )
    else:
        emb_svg = (
            f'<circle cx="{_fmt(emb_pt[0])}" cy="{_fmt(emb_pt[1])}" r="6.8" '
            f'fill="{theme["emblem_col"]}" stroke="{theme["flag_border"]}" stroke-width="1.4"/>'
            f'<circle cx="{_fmt(emb_pt[0])}" cy="{_fmt(emb_pt[1])}" r="2.6" fill="{_GOLD_GLINT}"/>'
        )

    banner_svg = (
        f'<g id="{u}_ov_banner">'
        f'<line x1="{_fmt(mast_b[0])}" y1="{_fmt(mast_b[1])}" x2="{_fmt(mast_t[0])}" y2="{_fmt(mast_t[1])}" '
        f'stroke="{_INK}" stroke-width="5.6" stroke-linecap="round"/>'
        f'<line x1="{_fmt(mast_b[0])}" y1="{_fmt(mast_b[1])}" x2="{_fmt(mast_t[0])}" y2="{_fmt(mast_t[1])}" '
        f'stroke="{theme["metal_hi"]}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="{flag_d}" fill="{theme["flag_main"]}" stroke="{theme["flag_border"]}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<path d="{flag_d}" fill="none" stroke="{_INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M {_fmt(f_top_0[0] - 4.0)} {_fmt(f_top_0[1] + 3.0)} '
        f'Q {_fmt(f_top_1[0])} {_fmt(f_top_1[1] + 3.5)} {_fmt(f_top_2[0] + 10.0)} {_fmt(f_top_2[1] + 3.5)}" '
        f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.9" stroke-linecap="round" opacity="0.76"/>'
        f'{emb_svg}'
        f'<circle cx="{_fmt(mast_t[0])}" cy="{_fmt(mast_t[1])}" r="5.0" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="{_fmt(mast_t[0] - 1.0)}" cy="{_fmt(mast_t[1] - 1.0)}" r="1.9" fill="{_GOLD_GLINT}"/>'
        f'</g>'
    )

    # 12. Near-side foreshortened 12-spoke chariot wheel
    nw_x, nw_y = pt(-92.0, 52.0, 32.0 + bob_z * 0.25)
    near_wheel_svg = (
        f'<g transform="translate({_fmt(nw_x)} {_fmt(nw_y)}) scale(0.95 {_fmt(max(0.26, wheel_sy + 0.05))})">'
        f'{_build_wheel_svg(0.0, 0.0, 48.0, wheel_rot, theme, f"{u}_ovwn", is_far=False)}'
        f'</g>'
    )

    rot_attr = f' rotate({_fmt(hdg)})' if abs(hdg) > 0.01 else ''
    return (
        f'<g id="{u}_ratha_overhead_root" transform="translate({_fmt(cx)} {_fmt(cy)}){rot_attr} '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{tracks_svg}'
        f'{shadow_svg}'
        f'{dust_far_svg}'
        f'{far_wheel_svg}'
        f'{yoke_svg}'
        f'{"".join(horses_svg)}'
        f'<g id="{u}_ov_hull">'
        f'{deck_svg}'
        f'{near_facade_svg}'
        f'{asura_spikes}'
        f'{crew_svg}'
        f'{reins_svg}'
        f'{"".join(pillars_svg)}'
        f'{canopy_svg}'
        f'{banner_svg}'
        f'</g>'
        f'{near_wheel_svg}'
        f'{dust_near_svg}'
        f'</g>'
    )


def draw_war_chariot_ratha(
    cx: float = 540.0,
    cy: float = 900.0,
    t: float = 0.5,
    scale: float = 1.0,
    faction: str = "pandava_gold",
    horses: int = 4,
    facing: int = 1,
    rider_svg: str = "",
    charioteer_svg: str = "",
    dust: bool = True,
    uid: Optional[str] = None,
    show_archer_bow: bool = False,
    bow_draw: float = 0.5,
    arrow_color: str = _DIVINE_AMBER,
    view: str = "side",
    heading_deg: float = 0.0,
    track_curve: float = 0.0,
    banner_emblem: Optional[str] = None,
    camera_pitch_deg: Optional[float] = None,
    layer: str = "full",
    wheel_rot_deg: Optional[float] = None,
) -> str:
    """
    Draw a 2.5D Shin-chan warm-crayon animated Indian epic war chariot (ratha)
    with spinning 12-spoke wheels, 0..8 lifelike galloping warhorses in staggered
    depth planes across `side`, `3/4`, and `front` views, fluttering war-dhwaja
    flag, optional hero/charioteer slots, taut golden reins, and animated
    ground-contact hoof & wheel dust clouds.
    """
    cx = _finite_float(cx, 540.0)
    cy = _finite_float(cy, 900.0)
    t = _finite_float(t, 0.0)
    scale = _finite_float(scale, 1.0)
    if scale <= 0.0:
        scale = 1.0
    u = _safe_uid(uid, "rth")
    fac_canon = _CHARIOT_FACTION_ALIASES.get(faction, faction)
    fac = fac_canon if fac_canon in _CHARIOT_THEMES else "pandava_gold"
    theme = _CHARIOT_THEMES[fac]
    num_horses = _safe_horses(horses, 4)
    flip_x = -1.0 if _finite_float(facing, 1.0) < 0 else 1.0
    bow_draw = _finite_float(bow_draw, 0.5)
    canon_view = _normalize_chariot_view(view, camera_pitch_deg=camera_pitch_deg)

    # Local <defs> strictly prefixed with uid
    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{u}_wood_grad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{theme["wood_hi"]}"/>'
        f'<stop offset="55%" stop-color="{theme["wood_mid"]}"/>'
        f'<stop offset="100%" stop-color="{theme["wood_lo"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_metal_grad" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{theme["metal_hi"]}"/>'
        f'<stop offset="55%" stop-color="{theme["metal_mid"]}"/>'
        f'<stop offset="100%" stop-color="{theme["metal_lo"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_hbody_near" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{theme["horse_hi"]}"/>'
        f'<stop offset="58%" stop-color="{theme["horse_mid"]}"/>'
        f'<stop offset="100%" stop-color="{theme["horse_sh"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_hbody_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{theme["horse_sh"]}"/>'
        f'<stop offset="100%" stop-color="{_PLUM_SHADOW}"/>'
        f'</linearGradient>'
        f'<clipPath id="{u}_rider_clip">'
        f'<rect x="-220" y="-360" width="245" height="278"/>'
        f'</clipPath>'
        f'</defs>'
    )

    if canon_view == "3/4":
        return _build_chariot_34_view(
            cx=cx, cy=cy, t=t, scale=scale, fac=fac, theme=theme,
            num_horses=num_horses, flip_x=flip_x, rider_svg=rider_svg,
            charioteer_svg=charioteer_svg, dust=dust, u=u, defs_svg=defs_svg,
            show_archer_bow=show_archer_bow, bow_draw=bow_draw, arrow_color=arrow_color,
            banner_emblem=banner_emblem,
        )
    if canon_view == "front":
        return _build_chariot_front_view(
            cx=cx, cy=cy, t=t, scale=scale, fac=fac, theme=theme,
            num_horses=num_horses, flip_x=flip_x, rider_svg=rider_svg,
            charioteer_svg=charioteer_svg, dust=dust, u=u, defs_svg=defs_svg,
            banner_emblem=banner_emblem,
        )
    if canon_view == "aerial_34":
        return _build_chariot_aerial_34_view(
            cx=cx, cy=cy, t=t, scale=scale, fac=fac, theme=theme,
            num_horses=num_horses, flip_x=flip_x, rider_svg=rider_svg,
            charioteer_svg=charioteer_svg, dust=dust, u=u, defs_svg=defs_svg,
            show_archer_bow=show_archer_bow, bow_draw=bow_draw, arrow_color=arrow_color,
        )
    if canon_view in ("high_angle_40", "birdseye_60"):
        resolved_pitch = bpc.pitch_for_view(
            view=view,
            camera_pitch_deg=camera_pitch_deg,
            default=(60.0 if canon_view == "birdseye_60" else 40.0),
        )
        return _build_chariot_unified_overhead_view(
            cx=cx, cy=cy, t=t, scale=scale, fac=fac, theme=theme,
            num_horses=num_horses, flip_x=flip_x, rider_svg=rider_svg,
            charioteer_svg=charioteer_svg, dust=dust, u=u, defs_svg=defs_svg,
            pitch_deg=resolved_pitch, heading_deg=heading_deg, track_curve=track_curve,
            show_archer_bow=show_archer_bow, bow_draw=bow_draw, arrow_color=arrow_color,
            banner_emblem=banner_emblem,
        )
    if canon_view == "bird_eye":
        return _build_chariot_bird_eye_view(
            cx=cx, cy=cy, t=t, scale=scale, fac=fac, theme=theme,
            num_horses=num_horses, flip_x=flip_x, rider_svg=rider_svg,
            charioteer_svg=charioteer_svg, dust=dust, u=u, defs_svg=defs_svg,
            heading_deg=heading_deg, track_curve=track_curve,
            show_archer_bow=show_archer_bow, bow_draw=bow_draw, arrow_color=arrow_color,
        )

    # Default: crisp 2.5D side-profile view
    layer_norm = (layer or "full").strip().lower()
    if layer_norm not in ("full", "back", "front"):
        layer_norm = "full"
    chassis_bob = _compute_chassis_bob(t)
    chassis_pitch = _compute_chassis_pitch(t)
    wheel_rot = (_finite_float(wheel_rot_deg, 0.0) % 360.0) if wheel_rot_deg is not None else ((t * 1080.0) % 360.0)

    # 1. Ground shadow under chariot and horse team
    if num_horses == 0:
        shadow_svg = (
            f'<ellipse cx="-85" cy="4" rx="105" ry="18" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>'
            f'<ellipse cx="-115" cy="6" rx="95" ry="13" fill="{_SHADOW_AMBIENT}" opacity="0.28"/>'
        )
    else:
        shadow_svg = (
            f'<ellipse cx="22" cy="4" rx="262" ry="20" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>'
            f'<ellipse cx="-115" cy="6" rx="95" ry="13" fill="{_SHADOW_AMBIENT}" opacity="0.28"/>'
        )

    # 2. Restrained far-side ground-contact wheel dust plume (MAX_DUST_SCALE capped)
    far_dust_svg = ""
    if dust:
        far_dust_svg = _build_crayon_dust_cloud_svg(
            -118, -4, t + 0.08, min(MAX_DUST_SCALE, 0.58), u, seed=1, is_far=True, preset="hoof_trot_puff"
        )

    # 3. Far-side chariot wheel (offset for 2.5D depth)
    far_wheel_svg = _build_wheel_svg(-88, -76, 62.0, wheel_rot + 14.0, theme, u, is_far=True)

    # 4. Staggered 2.5D galloping horses (0..8) with organic 4-quadrant phase offsets
    if num_horses == 0:
        far_specs: List[Tuple[float, float, float, float, int, bool]] = []
        near_specs: List[Tuple[float, float, float, float, int, bool]] = []
    elif num_horses == 1:
        far_specs = []
        near_specs = [(152.0, -60.0, 0.00, 1.02, 0, False)]
    elif num_horses == 2:
        far_specs = [(170.0, -76.0, 2.35, 0.88, 1, True)]
        near_specs = [(148.0, -60.0, 0.00, 1.02, 0, False)]
    elif num_horses == 3:
        far_specs = [(170.0, -78.0, 4.18, 0.86, 2, True)]
        near_specs = [
            (190.0, -65.0, 2.09, 0.95, 1, False),
            (140.0, -58.0, 0.00, 1.03, 0, False),
        ]
    elif num_horses == 4:
        # Exact 4-quadrant staggered rotary gallop phases (0, pi/2, pi, 3pi/2) + deepened 2.5D depth separation
        far_specs = [
            (182.0, -88.0, 1.5 * math.pi, 0.80, 3, True),
            (122.0, -80.0, 0.5 * math.pi, 0.85, 2, True),
        ]
        near_specs = [
            (204.0, -64.0, math.pi, 0.97, 1, False),
            (144.0, -56.0, 0.0, 1.04, 0, False),
        ]
    else:
        n_far = num_horses // 2
        n_near = num_horses - n_far
        far_specs = []
        for k in range(n_far):
            frac = k / max(1, n_far - 1)
            far_specs.append((
                206.0 - frac * 80.0,
                -82.0 + frac * 12.0,
                (k * 1.57 + 1.55) % (2.0 * math.pi),
                0.80 + frac * 0.09,
                num_horses - 1 - k,
                True,
            ))
        near_specs = []
        for k in range(n_near):
            frac = k / max(1, n_near - 1)
            near_specs.append((
                214.0 - frac * 82.0,
                -68.0 + frac * 12.0,
                (k * 1.57) % (2.0 * math.pi),
                0.92 + frac * 0.11,
                n_near - 1 - k,
                False,
            ))

    far_horses_svg: List[str] = []
    near_horses_svg: List[str] = []
    bridle_pts: List[Tuple[float, float]] = []
    far_hoof_dust: List[str] = []
    near_hoof_dust: List[str] = []

    for hx, hy, ph, hsc, idx, is_f in far_specs:
        h_svg, bp, strikes = _build_galloping_horse_svg(hx, hy, t, ph, hsc, theme, u, idx, is_far=is_f)
        far_horses_svg.append(h_svg)
        bridle_pts.append(bp)
        if dust:
            for si, (shx, shy, simp) in enumerate(strikes):
                far_hoof_dust.append(
                    _build_hoof_contact_dust_svg(shx, shy, simp, min(MAX_DUST_SCALE, hsc * 0.60), u, seed=idx * 10 + si + 100, is_far=True)
                )

    for hx, hy, ph, hsc, idx, is_f in near_specs:
        h_svg, bp, strikes = _build_galloping_horse_svg(hx, hy, t, ph, hsc, theme, u, idx, is_far=is_f)
        near_horses_svg.append(h_svg)
        bridle_pts.append(bp)
        if dust:
            for si, (shx, shy, simp) in enumerate(strikes):
                near_hoof_dust.append(
                    _build_hoof_contact_dust_svg(shx, shy, simp, min(MAX_DUST_SCALE, hsc * 0.64), u, seed=idx * 10 + si + 200, is_far=False)
                )

    # 5. Chariot rear wall, interior floor & back canopy pillars (animated with chassis_bob)
    rear_pillars_svg = (
        f'<g id="{u}_chariot_back">'
        f'<polygon points="-202,-88 -26,-88 -12,-104 -188,-104" '
        f'fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.6"/>'
        f'<rect x="-184" y="-242" width="11" height="145" rx="3" '
        f'fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<rect x="-46" y="-238" width="11" height="142" rx="3" '
        f'fill="{theme["wood_lo"]}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<path d="M -184 -238 Q -115 -220 -46 -236 L -46 -212 Q -115 -200 -184 -214 Z" '
        f'fill="{theme["cloth_acc"]}" stroke="{_INK}" stroke-width="2.2" opacity="0.88"/>'
        f'</g>'
    )

    # 6. Rider & charioteer slots neatly behind front parapet
    occupants_parts: List[str] = []
    if rider_svg:
        occupants_parts.append(
            f'<g id="{u}_rider_slot" clip-path="url(#{u}_rider_clip)">'
            f'{rider_svg}'
            f'</g>'
        )
    if charioteer_svg:
        occupants_parts.append(
            f'<g id="{u}_charioteer_slot" clip-path="url(#{u}_rider_clip)">'
            f'{charioteer_svg}'
            f'</g>'
        )
    occupants_svg = "".join(occupants_parts)

    # 7. War-dhwaja fluttering multi-wave flagstaff (rising from rear corner)
    dhwaja_svg = _build_flag_dhwaja_svg(-198.0, -96.0, -342.0, t, theme, u, banner_emblem=banner_emblem)

    # 8. Carved Chariot Box, Curved Lotus-Embossed Front Apron & Ornate Roof Canopy
    lotus_apron = (
        f'<path d="M -16 -92 Q -4 -112 8 -92 Q -4 -102 -16 -92 Z" '
        f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<path d="M -8 -92 Q 4 -118 16 -92 Q 4 -104 -8 -92 Z" '
        f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="1.5" opacity="0.9"/>'
        f'<path d="M -22 -128 Q -6 -146 10 -128 Q -6 -136 -22 -128 Z" '
        f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
    )

    asura_spikes = ""
    if fac == "asura_bronze":
        asura_spikes = (
            f'<path d="M 16 -144 L 38 -154 L 20 -126 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<path d="M 22 -106 L 44 -108 L 20 -92 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2"/>'
        )

    side_motifs: List[str] = []
    for px in (-180, -142, -104, -66):
        side_motifs.append(
            f'<rect x="{px}" y="-138" width="28" height="42" rx="5" '
            f'fill="{theme["wood_lo"]}" stroke="{theme["metal_mid"]}" stroke-width="2.2"/>'
            f'<circle cx="{px + 14}" cy="-117" r="6.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
        )

    chariot_parapet_inner = (
        f'<path d="M -204 -82 L -200 -150 L -24 -150 '
        f'C 4 -150 24 -136 22 -102 C 20 -82 4 -72 -24 -72 L -196 -72 Z" '
        f'fill="url(#{u}_wood_grad)" stroke="{_INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M -198 -82 Q -170 -66 -142 -80 Q -114 -66 -86 -80 Q -58 -66 -30 -80 '
        f'Q -6 -68 12 -82 L 16 -96 L -198 -96 Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M -208 -150 L -22 -150 C 4 -150 26 -140 26 -124 C 14 -132 0 -138 -22 -138 L -208 -138 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'{"".join(side_motifs)}'
        f'{lotus_apron}'
        f'{asura_spikes}'
    )
    chariot_canopy_inner = (
        f'<rect x="-198" y="-250" width="13" height="106" rx="4" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.8"/>'
        f'<rect x="-34" y="-248" width="13" height="104" rx="4" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.8"/>'
        f'<rect x="-201" y="-212" width="19" height="8" rx="2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-37" y="-210" width="19" height="8" rx="2" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<path d="M -216 -246 Q -112 -284 -6 -246 L -18 -232 Q -112 -254 -204 -232 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M -182 -260 Q -112 -308 -40 -260 Z" '
        f'fill="{theme["cloth_main"]}" stroke="{_INK}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="M -154 -276 Q -112 -316 -70 -276 Z" '
        f'fill="url(#{u}_metal_grad)" stroke="{_INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<circle cx="-112" cy="-306" r="9.5" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<path d="M -117 -314 L -112 -334 L -107 -314 Z" '
        f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M -196 -234 Q -154 -216 -112 -234 Q -70 -216 -28 -234" '
        f'fill="none" stroke="{theme["metal_hi"]}" stroke-width="3.0" stroke-linecap="round"/>'
    )
    chariot_hull_svg = f'<g id="{u}_chariot_hull">{chariot_parapet_inner}{chariot_canopy_inner}</g>'
    chariot_canopy_svg = f'<g id="{u}_chariot_canopy">{chariot_canopy_inner}</g>'
    chariot_parapet_svg = f'<g id="{u}_chariot_parapet">{chariot_parapet_inner}</g>'

    # 9. Wooden Yoke Pole (isha) & Taut Braided Golden Reins anchored to charioteer hands
    if num_horses > 0:
        yoke_pole_svg = (
            f'<path d="M 14 -92 Q 82 -88 158 -76" fill="none" stroke="{_INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M 14 -92 Q 82 -88 158 -76" fill="none" stroke="{theme["wood_hi"]}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<circle cx="158" cy="-76" r="7" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="2.2"/>'
        )
    else:
        yoke_pole_svg = ""

    # Transform charioteer hand anchor (-24, -152) with exact chassis pitch + bob
    rad_c = math.radians(chassis_pitch)
    dx_r, dy_r = (-24.0) - (-114.0), (-152.0) - (-68.0)
    rein_origin_x = -114.0 + dx_r * math.cos(rad_c) - dy_r * math.sin(rad_c)
    rein_origin_y = -68.0 + dx_r * math.sin(rad_c) + dy_r * math.cos(rad_c) + chassis_bob

    reins_lines: List[str] = []
    n_far_reins = len(far_specs)
    for idx, (bx, by) in enumerate(bridle_pts):
        is_f_r = idx < n_far_reins
        # Split charioteer far/near hand-grip lock for clean 4-rein readability
        h_ox = rein_origin_x + (6.0 if is_f_r else -3.0)
        h_oy = rein_origin_y + (-5.0 if is_f_r else 2.0)
        reins_lines.append(
            _build_taut_rein_svg(
                h_ox, h_oy, bx, by, t, idx, theme,
                nom_span=252.0, is_far=is_f_r,
            )
        )
    if num_horses > 0:
        # Charioteer split golden rein-grip rings locked to hull suspension
        for gx, gy in ((rein_origin_x + 6.0, rein_origin_y - 5.0), (rein_origin_x - 3.0, rein_origin_y + 2.0)):
            reins_lines.append(
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="4.3" '
                f'fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.5"/>'
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="1.9" fill="{_GOLD_GLINT}"/>'
            )
    reins_svg = f'<g id="{u}_reins">{"".join(reins_lines)}</g>'

    # 10. Near hero 12-spoke chariot wheel (grounded at y = 0 -> cy = -68, r = 68)
    near_wheel_svg = _build_wheel_svg(-114, -68, 68.0, wheel_rot, theme, u, is_far=False)

    # 10b. Optional archer drawn-bow overlay anchored at (-34, -184) inside chassis
    archer_bow_svg = ""
    if show_archer_bow:
        archer_bow_svg = _build_archer_drawn_bow_svg(
            t=t, theme=theme, uid=u, arrow_color=arrow_color, bow_draw=bow_draw
        )

    # 11. Restrained low-profile scalloped wheel dust trailing behind wheel contact (MAX_DUST_SCALE capped)
    near_dust_svg = ""
    if dust:
        near_dust_svg = _build_crayon_dust_cloud_svg(
            -152, 4, t + 0.14, min(MAX_DUST_SCALE, 0.64), u, seed=3, is_far=False, preset="hoof_gallop_billow"
        )

    if layer_norm == "back":
        return (
            f'<g id="{u}_ratha_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
            f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
            f'{defs_svg}'
            f'{shadow_svg}'
            f'{far_dust_svg}'
            f'{far_wheel_svg}'
            f'{"".join(far_horses_svg)}'
            f'{"".join(far_hoof_dust)}'
            f'{yoke_pole_svg}'
            f'<g transform="translate(0 {_fmt(chassis_bob)}) rotate({_fmt(chassis_pitch)} -114 -68)">'
            f'{rear_pillars_svg}'
            f'{dhwaja_svg}'
            f'{chariot_canopy_svg}'
            f'{occupants_svg}'
            f'</g>'
            f'{"".join(near_horses_svg)}'
            f'{"".join(near_hoof_dust)}'
            f'</g>'
        )
    if layer_norm == "front":
        return (
            f'<g id="{u}_ratha_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
            f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
            f'{defs_svg}'
            f'<g transform="translate(0 {_fmt(chassis_bob)}) rotate({_fmt(chassis_pitch)} -114 -68)">'
            f'{chariot_parapet_svg}'
            f'{archer_bow_svg}'
            f'</g>'
            f'{reins_svg}'
            f'{near_wheel_svg}'
            f'{near_dust_svg}'
            f'</g>'
        )

    return (
        f'<g id="{u}_ratha_root" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'scale({_fmt(scale * flip_x)} {_fmt(scale)})">'
        f'{defs_svg}'
        f'{shadow_svg}'
        f'{far_dust_svg}'
        f'{far_wheel_svg}'
        f'{"".join(far_horses_svg)}'
        f'{"".join(far_hoof_dust)}'
        f'{yoke_pole_svg}'
        f'<g transform="translate(0 {_fmt(chassis_bob)}) rotate({_fmt(chassis_pitch)} -114 -68)">'
        f'{rear_pillars_svg}'
        f'{dhwaja_svg}'
        f'{occupants_svg}'
        f'{chariot_hull_svg}'
        f'{archer_bow_svg}'
        f'</g>'
        f'{"".join(near_horses_svg)}'
        f'{"".join(near_hoof_dust)}'
        f'{reins_svg}'
        f'{near_wheel_svg}'
        f'{near_dust_svg}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Sub-builders for Cinema-Grade Chaturanga Army Crowd Units (Kit v97.0.0)
# ---------------------------------------------------------------------------

def _pick_unit_role(idx: int, total: int, cfg: CrowdConfig) -> str:
    """Deterministic Chaturanga unit-role assignment matching CrowdConfig ratios."""
    if total <= 0:
        return "infantry"
    # Stratified deterministic hash so roles are well-distributed across ranks
    h = _hash01(cfg.seed * 73 + idx * 41 + 19)
    c1 = cfg.infantry_ratio
    c2 = c1 + cfg.archer_ratio
    c3 = c2 + cfg.cavalry_ratio
    c4 = c3 + cfg.elephant_ratio
    if h < c1:
        return "infantry"
    if h < c2:
        return "archer"
    if h < c3:
        return "cavalry"
    if h < c4:
        return "elephant"
    return "chariot"


def _draw_banner_emblem_svg(
    cx: float,
    cy: float,
    r: float,
    emblem: str,
    col: str,
    ink: str,
) -> str:
    """Crisp hand-drawn warm-crayon Indian epic heraldic emblem for war-dhwaja banners."""
    r = max(2.2, _finite_float(r, 8.0))
    sw = max(0.6, r * 0.14)
    emb = str(emblem or "sun").strip().lower()
    if emb == "hanuman":
        # Heroic Kapi-dhwaja leaping silhouette with raised gada & tail arc
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<path d="M -5 5 C -9 2 -9 -5 -4 -7" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="1" cy="-5.5" r="2.6" fill="{col}" stroke="{ink}" stroke-width="0.9"/>'
            f'<path d="M -2 -3 L 4 -3 L 5 4 L -1 5 Z" fill="{col}" stroke="{ink}" stroke-width="0.9"/>'
            f'<line x1="4" y1="-2" x2="8" y2="-7" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="8.5" cy="-7.5" r="2.0" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="0.8"/>'
            f'</g>'
        )
    if emb == "serpent":
        # Kaurava Naga-dhwaja raised hooded cobra
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<path d="M -4 6 C -6 1 5 2 3 -2 C 1 -5 -3 -4 -1 -8" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M -4 6 C -6 1 5 2 3 -2 C 1 -5 -3 -4 -1 -8" fill="none" stroke="{col}" stroke-width="1.9" stroke-linecap="round"/>'
            f'<ellipse cx="-1" cy="-7.5" rx="3.4" ry="2.2" fill="{col}" stroke="{ink}" stroke-width="0.9"/>'
            f'</g>'
        )
    if emb == "palm":
        # Bhishma's Tala-dhwaja sacred palm
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<line x1="0" y1="7" x2="0" y2="-3" stroke="{col}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<path d="M 0 -3 Q -6 -7 -8 -2 M 0 -3 Q -4 -9 -1 -9 M 0 -3 Q 4 -9 7 -6 M 0 -3 Q 7 -4 8 1 M 0 -3 Q -5 -2 -6 2" '
            f'fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>'
            f'</g>'
        )
    if emb == "trishula":
        # Three-pronged Shiva / Rakshasa trident
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<line x1="0" y1="8" x2="0" y2="-8" stroke="{col}" stroke-width="1.9" stroke-linecap="round"/>'
            f'<path d="M -5 -5 Q -5 1 0 1 Q 5 1 5 -5" fill="none" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/>'
            f'<polygon points="0,-9.5 -1.8,-6 1.8,-6" fill="{col}"/>'
            f'</g>'
        )
    if emb == "lotus":
        # Sacred 5-petal Padma lotus
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<path d="M 0 -8 Q 3 -3 0 4 Q -3 -3 0 -8 Z" fill="{col}" stroke="{ink}" stroke-width="0.8"/>'
            f'<path d="M -1 3 Q -6 -4 -7 -2 Q -5 4 -1 5 Z" fill="{col}" stroke="{ink}" stroke-width="0.8"/>'
            f'<path d="M 1 3 Q 6 -4 7 -2 Q 5 4 1 5 Z" fill="{col}" stroke="{ink}" stroke-width="0.8"/>'
            f'<line x1="-6" y1="5.5" x2="6" y2="5.5" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>'
            f'</g>'
        )
    if emb == "bull":
        # Horned Vrishabha / Nandi bull head
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(r / 10.0)})">'
            f'<path d="M -7 -6 Q -5 -1 0 -2 Q 5 -1 7 -6" fill="none" stroke="{col}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<path d="M -4 -2 L 4 -2 L 2.5 5 L -2.5 5 Z" fill="{col}" stroke="{ink}" stroke-width="0.9"/>'
            f'</g>'
        )
    # Default: Surya solar disc with 8 warm rays
    rays: List[str] = []
    for k in range(8):
        a = math.radians(k * 45.0)
        rays.append(
            f'<line x1="{_fmt(cx + r * 0.56 * math.cos(a))}" y1="{_fmt(cy + r * 0.56 * math.sin(a))}" '
            f'x2="{_fmt(cx + r * 1.04 * math.cos(a))}" y2="{_fmt(cy + r * 1.04 * math.sin(a))}" '
            f'stroke="{col}" stroke-width="{_fmt(max(0.8, sw * 1.1))}" stroke-linecap="round"/>'
        )
    return (
        f'{"".join(rays)}'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r * 0.44)}" '
        f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw)}"/>'
    )


def _draw_side_dhwaja_banner(
    bx: float,
    by: float,
    staff_h: float,
    flag_col: str,
    border_col: str,
    emblem: str,
    emblem_col: str,
    ink_col: str,
    t: float,
    idx: int,
    wind: float = 1.0,
    is_far: bool = False,
) -> str:
    """Multi-wave fluttering swallowtail war-dhwaja banner with kalasha finial & heraldic emblem."""
    w_amp = max(0.15, _finite_float(wind, 1.0))
    ph = t * 2.0 * math.pi * 2.0 + idx * 0.85
    w1 = math.sin(ph) * 7.5 * w_amp
    w2 = math.sin(ph - 1.1) * 12.5 * w_amp
    top_y = by - staff_h
    fw = 64.0 if not is_far else 48.0
    fh = 34.0 if not is_far else 24.0
    sw_pole = 4.2 if not is_far else 2.8
    emb_svg = ""
    if not is_far:
        emb_svg = _draw_banner_emblem_svg(
            bx - fw * 0.34, top_y + fh * 0.52 + w1 * 0.32, fh * 0.27, emblem, emblem_col, ink_col
        )
    return (
        f'<g>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx - 3.0)}" y2="{_fmt(top_y)}" '
        f'stroke="{ink_col}" stroke-width="{_fmt(sw_pole)}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx - 3.0)}" y2="{_fmt(top_y)}" '
        f'stroke="{_GOLD_ANTIQUE}" stroke-width="{_fmt(sw_pole * 0.44)}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(bx - 3.0)} {_fmt(top_y + 2.0)} '
        f'Q {_fmt(bx - fw * 0.48)} {_fmt(top_y + 2.0 + w1)} {_fmt(bx - fw)} {_fmt(top_y + 6.0 + w2)} '
        f'L {_fmt(bx - fw * 0.82)} {_fmt(top_y + fh * 0.52 + w2 * 0.85)} '
        f'L {_fmt(bx - fw)} {_fmt(top_y + fh + w2 * 0.82)} '
        f'Q {_fmt(bx - fw * 0.48)} {_fmt(top_y + fh - 2.0 + w1 * 0.72)} {_fmt(bx - 3.0)} {_fmt(top_y + fh + 2.0)} Z" '
        f'fill="{flag_col}" stroke="{border_col}" stroke-width="{_fmt(2.2 if not is_far else 1.5)}" stroke-linejoin="round"/>'
        f'{emb_svg}'
        f'<circle cx="{_fmt(bx - 3.0)}" cy="{_fmt(top_y - 2.0)}" r="{_fmt(4.0 if not is_far else 2.6)}" '
        f'fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.4"/>'
        f'</g>'
    )


def _draw_warrior_figure(
    x: float,
    y: float,
    sc: float,
    faction: str,
    depth: str,
    facing: int,
    t: float,
    idx: int,
    has_banner: bool,
    suppress_tall_weapons: bool = False,
    cfg: Optional[CrowdConfig] = None,
    unit_role: str = "infantry",
    view_34: bool = False,
) -> str:
    """
    Cinema-grade 2.5D hand-drawn Indian epic warrior (side & 3/4):
    organic athletic torso & pleated dhoti, fluttering battle sash/cape,
    articulated arms gripping spears/bows/talwar swords/gada maces,
    varied armor tiers (light/royal/celestial/asura), and heraldic banners.
    """
    phase = t * 2.0 * math.pi * 2.0 + idx * 0.93
    is_far = depth == "far"
    is_near = depth == "near"
    flip = -1.0 if facing < 0 else 1.0

    # Natural height/build variation so warriors never look like identical clones
    h_var = 0.92 + _hash01(idx * 37 + 13) * 0.17
    w_var = 0.93 + _hash01(idx * 53 + 7) * 0.14
    sc_x = sc * flip * w_var
    sc_y = sc * h_var

    # Resolve palette & armor tier from CrowdConfig or faction defaults
    def_pri, def_sec, def_ban, def_emb, def_arm = _faction_default_colors(faction)
    pri_col = cfg.primary_color if (cfg and cfg.primary_color) else def_pri
    sec_col = cfg.secondary_color if (cfg and cfg.secondary_color) else def_sec
    ban_col = cfg.banner_color if (cfg and cfg.banner_color) else def_ban
    emblem = cfg.banner_emblem if cfg else def_emb
    armor_tier = cfg.armor_tier if cfg else def_arm
    weapon_mix = cfg.weapon_mix if cfg else "mixed"
    wind = cfg.banner_wind if cfg else 1.0

    # Animated march stride, archer brace, or energetic vanara leap
    if faction == "vanara":
        leap = abs(math.sin(phase)) * (17.0 if not is_far else 8.0) * sc
        lean = 12.0 + math.sin(phase) * 6.5
    elif unit_role == "archer":
        leap = abs(math.sin(phase)) * (2.5 if not is_far else 1.2) * sc
        lean = -4.0 + math.sin(phase) * 2.0
    else:
        leap = abs(math.sin(phase)) * (6.5 if not is_far else 3.0) * sc
        lean = (9.0 if (cfg and cfg.formation == "charge") else 4.5) + math.sin(phase) * 3.5

    leg_swing = math.sin(phase) * (10.0 if unit_role == "archer" else 22.0)
    arm_swing = math.sin(phase + 0.65) * 11.0
    cape_wave = math.sin(phase - 0.8) * 9.0 * max(0.4, wind)

    if is_far:
        body_col = _PLUM_SHADOW if faction == "asura" else (_BARK_UMBER if faction == "kshatriya" else _INK_SCENERY)
        acc_col = _VELLUM_EDGE if faction != "asura" else _PLUM_SHADOW
        skin_col = _FIBER_OCHRE if faction == "vanara" else _PLUM_SHADOW
        ink_col = _PLUM_SHADOW
        flag_col = ban_col
        op = 0.56
        sw = 1.7
    else:
        ink_col = _INK if is_near else _INK_SEPIA
        op = 1.0 if is_near else 0.90
        sw = 3.0 if is_near else 2.2
        if faction == "asura":
            skin_col = _PLUM_SHADOW if idx % 2 == 0 else _DARK_WOOD
        elif faction == "vanara":
            skin_col = _BURNT_SIENNA if idx % 2 == 0 else _BROWN_BASE
        else:
            skin_col = _TAN_BASE if idx % 3 == 0 else (_FAIR_BASE if idx % 3 == 1 else _BROWN_BASE)
        body_col = pri_col if idx % 2 == 0 else (sec_col if idx % 4 == 1 else pri_col)
        acc_col = sec_col if body_col == pri_col else pri_col
        flag_col = ban_col

    # 1. Fluttering uttariya battle cape / sash behind torso (adds dynamic epic silhouette!)
    cape_svg = ""
    if not is_far and (armor_tier in ("royal", "celestial") or idx % 2 == 0):
        cape_col = acc_col if idx % 2 == 0 else flag_col
        cape_svg = (
            f'<path d="M -8 -72 Q -26 {_fmt(-58 + cape_wave * 0.5)} -36 {_fmt(-32 + cape_wave)} '
            f'Q -22 {_fmt(-26 + cape_wave * 0.7)} -10 -38 Z" '
            f'fill="{cape_col}" stroke="{ink_col}" stroke-width="{_fmt(sw * 0.68)}" '
            f'stroke-linejoin="round" opacity="0.88"/>'
        )

    # 2. Articulated athletic legs with knee bend & pleated dhoti folds
    back_knee_x = -6.0 - leg_swing * 0.35
    back_foot_x = -12.0 - leg_swing * 0.75
    front_knee_x = 7.0 + leg_swing * 0.38
    front_foot_x = 12.0 + leg_swing * 0.72
    legs_svg = (
        # Rear leg
        f'<path d="M -6 -36 Q {_fmt(back_knee_x - 3)} -19 {_fmt(back_foot_x - 3)} -2 '
        f'L {_fmt(back_foot_x + 5)} -2 Q {_fmt(back_knee_x + 4)} -18 1 -36 Z" '
        f'fill="{skin_col if armor_tier == "light" else body_col}" stroke="{ink_col}" '
        f'stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
        # Front striding leg
        f'<path d="M 1 -36 Q {_fmt(front_knee_x + 3)} -19 {_fmt(front_foot_x + 4)} -2 '
        f'L {_fmt(front_foot_x - 4)} -2 Q {_fmt(front_knee_x - 3)} -18 -4 -36 Z" '
        f'fill="{body_col}" stroke="{ink_col}" stroke-width="{_fmt(sw * 0.76)}" stroke-linejoin="round"/>'
        # Pleated dhoti war-skirt hem
        f'<path d="M -13 -44 L 13 -44 L 16 -26 Q 0 -22 -15 -26 Z" '
        f'fill="{acc_col}" stroke="{ink_col}" stroke-width="{_fmt(sw * 0.72)}" stroke-linejoin="round"/>'
    )

    # 3. Vanara dynamic curved tail
    tail_svg = ""
    if faction == "vanara":
        tw = math.sin(phase) * 9.0
        tail_svg = (
            f'<path d="M -11 -36 C -34 -40 -44 {_fmt(-68 + tw)} -28 {_fmt(-86 + tw)} '
            f'C -18 {_fmt(-96 + tw)} -8 {_fmt(-86 + tw)} -13 {_fmt(-75 + tw)}" '
            f'fill="none" stroke="{ink_col}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M -11 -36 C -34 -40 -44 {_fmt(-68 + tw)} -28 {_fmt(-86 + tw)} '
            f'C -18 {_fmt(-96 + tw)} -8 {_fmt(-86 + tw)} -13 {_fmt(-75 + tw)}" '
            f'fill="none" stroke="{skin_col}" stroke-width="3.4" stroke-linecap="round"/>'
        )

    # 4. Sculpted anatomical torso (broad shoulders tapering to waist) + armor tier detailing
    torso_w = 15.5 if view_34 else 14.0
    armor_fx = ""
    if not is_far:
        if armor_tier == "celestial":
            armor_fx = (
                f'<path d="M {_fmt(-torso_w + 2)} -71 Q 0 -64 {_fmt(torso_w - 2)} -71 L {_fmt(torso_w - 4)} -46 L {_fmt(-torso_w + 4)} -46 Z" '
                f'fill="{_GOLD_BRIGHT}" opacity="0.45"/>'
                f'<path d="M -12 -68 L 10 -46 M -10 -46 L 12 -68" stroke="{_GOLD_GLINT}" stroke-width="2.2" opacity="0.82"/>'
                f'<ellipse cx="{_fmt(-torso_w)}" cy="-69" rx="6.2" ry="4.4" fill="{_GOLD_BRIGHT}" stroke="{ink_col}" stroke-width="1.8"/>'
                f'<ellipse cx="{_fmt(torso_w)}" cy="-69" rx="6.2" ry="4.4" fill="{_GOLD_BRIGHT}" stroke="{ink_col}" stroke-width="1.8"/>'
            )
        elif armor_tier == "asura":
            armor_fx = (
                f'<path d="M {_fmt(-torso_w - 2)} -72 L {_fmt(-torso_w - 9)} -80 L {_fmt(-torso_w + 4)} -66 Z" '
                f'fill="{_BRONZE}" stroke="{ink_col}" stroke-width="1.7"/>'
                f'<path d="M {_fmt(torso_w + 2)} -72 L {_fmt(torso_w + 9)} -80 L {_fmt(torso_w - 4)} -66 Z" '
                f'fill="{_BRONZE}" stroke="{ink_col}" stroke-width="1.7"/>'
                f'<path d="M -10 -66 L 10 -48" stroke="{_SUTALA_EMBER}" stroke-width="2.4" opacity="0.72"/>'
            )
        elif armor_tier == "royal":
            armor_fx = (
                f'<path d="M -11 -70 L 10 -48" stroke="{_GOLD_GLINT}" stroke-width="2.4" stroke-linecap="round" opacity="0.78"/>'
                f'<ellipse cx="{_fmt(-torso_w + 1)}" cy="-69" rx="5.4" ry="3.8" fill="{acc_col}" stroke="{ink_col}" stroke-width="1.6"/>'
                f'<ellipse cx="{_fmt(torso_w - 1)}" cy="-69" rx="5.4" ry="3.8" fill="{acc_col}" stroke="{ink_col}" stroke-width="1.6"/>'
            )
        else:  # light
            armor_fx = (
                f'<path d="M -11 -70 L 11 -46" stroke="{acc_col}" stroke-width="3.6" stroke-linecap="round" opacity="0.85"/>'
            )
        if is_near:
            armor_fx += (
                f'<path d="M {_fmt(-torso_w + 2)} -72 L -3 -72 L -4 -42 L {_fmt(-torso_w + 4)} -42 Z" fill="{_WARM_CREAM}" opacity="0.22"/>'
                f'<path d="M 5 -72 L {_fmt(torso_w - 2)} -72 L {_fmt(torso_w - 4)} -42 L 4 -42 Z" fill="{_SHADOW_AMBIENT}" opacity="0.24"/>'
            )

    # Quiver on back for archers
    quiver_svg = ""
    if unit_role == "archer" and not is_far:
        quiver_svg = (
            f'<g transform="rotate(-24 -12 -64)">'
            f'<rect x="-18" y="-82" width="7.5" height="24" rx="2" fill="{_DARK_WOOD}" stroke="{ink_col}" stroke-width="1.6"/>'
            f'<line x1="-16" y1="-82" x2="-17" y2="-91" stroke="{_GOLD_GLINT}" stroke-width="1.6"/>'
            f'<line x1="-13" y1="-82" x2="-12" y2="-92" stroke="{_EMBER_ORANGE}" stroke-width="1.6"/>'
            f'</g>'
        )

    torso_svg = (
        f'{quiver_svg}'
        f'<path d="M {_fmt(-torso_w)} -72 Q 0 -76 {_fmt(torso_w)} -72 L 10 -42 L -10 -42 Z" '
        f'fill="{body_col}" stroke="{ink_col}" stroke-width="{_fmt(sw * 0.92)}" stroke-linejoin="round"/>'
        f'<rect x="-11" y="-46" width="22" height="5.5" rx="2" fill="{_GOLD_TEMPLE if not is_far else acc_col}" '
        f'stroke="{ink_col}" stroke-width="{_fmt(sw * 0.6)}"/>'
        f'{armor_fx}'
    )

    # 5. Expressive profile head & armor-tier headgear (never a blank circle!)
    halo_svg = ""
    if armor_tier == "celestial" and not is_far:
        halo_svg = f'<circle cx="1" cy="-88" r="17" fill="{_DIVINE_AMBER}" opacity="0.26"/>'

    if faction == "asura" or armor_tier == "asura":
        headgear = (
            f'<path d="M -10 -94 Q -20 -106 -16 -118 Q -9 -108 -4 -97 Z" fill="{_BRONZE}" stroke="{ink_col}" stroke-width="1.9"/>'
            f'<path d="M 10 -94 Q 20 -106 16 -118 Q 9 -108 4 -97 Z" fill="{_BRONZE}" stroke="{ink_col}" stroke-width="1.9"/>'
            f'<path d="M -12 -92 Q 0 -108 12 -92 Z" fill="{acc_col}" stroke="{ink_col}" stroke-width="2.0"/>'
        )
    elif faction == "vanara":
        headgear = (
            f'<circle cx="-11" cy="-86" r="4.2" fill="{skin_col}" stroke="{ink_col}" stroke-width="1.7"/>'
            f'<path d="M 9 -83 Q 16 -80 12 -74 Q 7 -73 5 -77 Z" fill="{skin_col}" stroke="{ink_col}" stroke-width="1.6"/>'
            f'<path d="M -10 -94 Q 0 -104 10 -94 Z" fill="{_GOLD_TEMPLE}" stroke="{ink_col}" stroke-width="1.7"/>'
        )
    elif armor_tier == "light":
        # Draped warrior turban (pagri) with trailing cloth tail
        headgear = (
            f'<path d="M -13 -88 Q -12 -104 1 -104 Q 13 -103 12 -88 Q 0 -92 -13 -88 Z" '
            f'fill="{acc_col}" stroke="{ink_col}" stroke-width="1.9" stroke-linejoin="round"/>'
            f'<path d="M -11 -90 Q -19 -84 -22 -74" fill="none" stroke="{acc_col}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    elif armor_tier == "celestial":
        # Tall triple-tiered Kirita Mukuta
        headgear = (
            f'<path d="M -12 -92 L -9 -108 L -5 -118 L 0 -128 L 5 -118 L 9 -108 L 12 -92 Z" '
            f'fill="{_GOLD_BRIGHT if not is_far else acc_col}" stroke="{ink_col}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-102" r="2.4" fill="{_SOLAR_HALO}"/>'
        )
    else:
        # Royal conical mukuta crown with crimson plume
        headgear = (
            f'<path d="M -12 -92 L -8 -113 L 0 -122 L 8 -113 L 12 -92 Z" '
            f'fill="{_GOLD_BRIGHT if not is_far else acc_col}" stroke="{ink_col}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<path d="M -2 -121 Q -12 -126 -16 -116" fill="none" stroke="{flag_col}" stroke-width="2.4" stroke-linecap="round"/>'
        )

    eye_dot = "" if is_far else f'<circle cx="6.2" cy="-85" r="1.5" fill="{ink_col}"/>'
    head_svg = (
        f'{halo_svg}'
        f'<path d="M -10 -86 C -11 -95 -3 -98 5 -96 C 12 -94 14 -87 12 -81 C 11 -76 6 -73 -1 -74 C -8 -74 -11 -79 -10 -86 Z" '
        f'fill="{skin_col}" stroke="{ink_col}" stroke-width="{_fmt(sw * 0.82)}"/>'
        f'{eye_dot}'
        f'{headgear}'
    )

    # 6. Articulated arms & weapons (driven by unit_role + weapon_mix)
    if unit_role == "archer":
        # Drawn epic curved dhanush bow aimed forward/upward at 22 deg
        bow_tilt = -18.0 + math.sin(phase) * 5.0
        weapon_svg = (
            f'<g transform="rotate({_fmt(bow_tilt)} 6 -66)">'
            # Extended bow arm + drawing rear arm
            f'<line x1="6" y1="-68" x2="26" y2="-68" stroke="{ink_col}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<line x1="6" y1="-68" x2="26" y2="-68" stroke="{skin_col}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M -6 -66 L 4 -60 L 12 -68" fill="none" stroke="{ink_col}" stroke-width="4.4" stroke-linecap="round"/>'
            # Recurve golden bow + pulled bowstring + nocked arrow
            f'<path d="M 18 -106 Q 40 -86 30 -68 Q 40 -50 18 -30" fill="none" stroke="{ink_col}" stroke-width="5.4" stroke-linecap="round"/>'
            f'<path d="M 18 -106 Q 40 -86 30 -68 Q 40 -50 18 -30" fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<polyline points="18,-106 10,-68 18,-30" fill="none" stroke="{_IVORY_HI}" stroke-width="1.5"/>'
            f'<line x1="10" y1="-68" x2="46" y2="-68" stroke="{ink_col}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<polygon points="44,-72 54,-68 44,-64" fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.2"/>'
            f'</g>'
        )
    else:
        # Pick melee weapon from weapon_mix
        if weapon_mix == "spears":
            w_type = "spear"
        elif weapon_mix == "swords":
            w_type = "sword"
        elif weapon_mix == "maces":
            w_type = "mace"
        elif weapon_mix == "bows":
            w_type = "bow_melee"
        else:
            w_type = ("spear", "sword", "mace", "spear")[idx % 4]

        if faction == "vanara" and weapon_mix in ("mixed", "maces") and (idx % 3 == 0):
            # Hoisted sandstone boulder overhead
            weapon_svg = (
                f'<g transform="rotate({_fmt(arm_swing * 0.45)} 0 -70)">'
                f'<path d="M -12 -68 L -18 -98 M 12 -68 L 18 -98" stroke="{ink_col}" stroke-width="6.0" stroke-linecap="round"/>'
                f'<path d="M -22 -106 C -26 -124 -8 -134 10 -128 C 26 -124 28 -106 16 -98 C 4 -94 -16 -96 -22 -106 Z" '
                f'fill="{_SANDSTONE}" stroke="{ink_col}" stroke-width="2.4"/>'
                f'</g>'
            )
        elif faction == "vanara" and weapon_mix == "mixed" and (idx % 3 == 1):
            # Uprooted leafy tree trunk
            weapon_svg = (
                f'<g transform="rotate({_fmt(-16 + arm_swing)} 10 -64)">'
                f'<path d="M 4 -42 L 24 -128 L 34 -124 L 14 -38 Z" fill="{_BARK_UMBER}" stroke="{ink_col}" stroke-width="2.2"/>'
                f'<circle cx="28" cy="-130" r="14" fill="{_FOREST_LEAF}" stroke="{ink_col}" stroke-width="2.0"/>'
                f'<circle cx="38" cy="-120" r="10" fill="{_MEADOW_MOSS}" stroke="{ink_col}" stroke-width="1.8"/>'
                f'</g>'
            )
        elif suppress_tall_weapons:
            # Compact couched spear + embossed dhal shield near chariot corridor
            weapon_svg = (
                f'<g transform="rotate({_fmt(arm_swing * 0.35)} 12 -58)">'
                f'<line x1="6" y1="-64" x2="18" y2="-56" stroke="{ink_col}" stroke-width="4.8" stroke-linecap="round"/>'
                f'<line x1="-2" y1="-48" x2="42" y2="-72" stroke="{ink_col}" stroke-width="3.8" stroke-linecap="round"/>'
                f'<path d="M 38 -75 L 50 -76 L 43 -66 Z" fill="{_GOLD_BRIGHT}" stroke="{ink_col}" stroke-width="1.6"/>'
                f'</g>'
                f'<circle cx="-15" cy="-54" r="13.5" fill="{acc_col}" stroke="{_GOLD_TEMPLE}" stroke-width="2.6"/>'
                f'<circle cx="-15" cy="-54" r="4.0" fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.2"/>'
            )
        elif w_type == "mace":
            # Heavy gilded or spiked Gada mace + round dhal shield
            spike_fx = (
                f'<path d="M 30 -138 L 34 -124 L 44 -122 L 34 -118" fill="{_GOLD_BRIGHT}" stroke="{ink_col}" stroke-width="1.4"/>'
                if armor_tier == "asura" else
                f'<circle cx="30" cy="-124" r="5.0" fill="{_GOLD_GLINT}" opacity="0.72"/>'
            )
            weapon_svg = (
                f'<g transform="rotate({_fmt(10 + arm_swing)} 12 -66)">'
                f'<line x1="8" y1="-66" x2="18" y2="-76" stroke="{ink_col}" stroke-width="5.0" stroke-linecap="round"/>'
                f'<line x1="12" y1="-56" x2="28" y2="-118" stroke="{ink_col}" stroke-width="4.8" stroke-linecap="round"/>'
                f'<circle cx="30" cy="-124" r="12.5" fill="{_GOLD_TEMPLE if armor_tier != "asura" else _BRONZE}" stroke="{ink_col}" stroke-width="2.2"/>'
                f'{spike_fx}'
                f'</g>'
                f'<circle cx="-15" cy="-54" r="13" fill="{acc_col}" stroke="{_GOLD_TEMPLE}" stroke-width="2.6"/>'
            )
        elif w_type == "sword":
            # Curved Indian Talwar / Khanda blade + embossed round dhal shield
            weapon_svg = (
                f'<g transform="rotate({_fmt(-8 + arm_swing * 1.1)} 12 -64)">'
                f'<line x1="8" y1="-64" x2="20" y2="-70" stroke="{ink_col}" stroke-width="4.8" stroke-linecap="round"/>'
                f'<path d="M 18 -68 Q 40 -90 30 -128 Q 48 -98 24 -64 Z" fill="{_STEEL_SLATE}" stroke="{ink_col}" stroke-width="2.2"/>'
                f'<line x1="14" y1="-66" x2="26" y2="-68" stroke="{_GOLD_BRIGHT}" stroke-width="3.0" stroke-linecap="round"/>'
                f'</g>'
                f'<circle cx="-15" cy="-54" r="13.5" fill="{acc_col}" stroke="{_GOLD_TEMPLE}" stroke-width="2.8"/>'
                f'<circle cx="-15" cy="-54" r="4.2" fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.2"/>'
            )
        elif w_type == "bow_melee":
            weapon_svg = (
                f'<g transform="rotate({_fmt(-10 + arm_swing * 0.4)} 12 -64)">'
                f'<path d="M 16 -104 Q 38 -66 16 -28" fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<line x1="16" y1="-104" x2="16" y2="-28" stroke="{_IVORY_HI}" stroke-width="1.5"/>'
                f'<line x1="10" y1="-66" x2="42" y2="-66" stroke="{ink_col}" stroke-width="2.6"/>'
                f'</g>'
            )
        else:
            # Tall Bhala battle spear with red tassel + embossed dhal shield
            tilt_sp = 6.0 + (idx % 3 - 1) * 5.0 + arm_swing * 0.35
            weapon_svg = (
                f'<g transform="rotate({_fmt(tilt_sp)} 12 -62)">'
                f'<line x1="8" y1="-64" x2="18" y2="-60" stroke="{ink_col}" stroke-width="4.8" stroke-linecap="round"/>'
                f'<line x1="12" y1="-20" x2="26" y2="-150" stroke="{ink_col}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<line x1="12" y1="-20" x2="25" y2="-142" stroke="{_BARK_UMBER}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<path d="M 20 -144 L 28 -168 L 33 -143 Z" fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.8"/>'
                f'<path d="M 24 -138 Q 14 -132 10 -124" fill="none" stroke="{flag_col}" stroke-width="2.6" stroke-linecap="round"/>'
                f'</g>'
                f'<circle cx="-15" cy="-54" r="14" fill="{acc_col}" stroke="{_GOLD_TEMPLE}" stroke-width="2.8"/>'
                f'<circle cx="-15" cy="-54" r="4.2" fill="{_GOLD_GLINT}" stroke="{ink_col}" stroke-width="1.2"/>'
            )

    # 7. Optional fluttering heraldic war-dhwaja banner
    banner_svg = ""
    if has_banner:
        banner_svg = _draw_side_dhwaja_banner(
            bx=-16.0, by=-18.0, staff_h=168.0, flag_col=flag_col,
            border_col=_GOLD_TEMPLE if flag_col != _GOLD_RICH else _CRIMSON,
            emblem=emblem, emblem_col=_SOLAR_HALO if flag_col in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM,
            ink_col=ink_col, t=t, idx=idx, wind=wind, is_far=is_far,
        )

    sh_op = "0.32" if is_near else "0.22"
    sh_rx = "22" if is_near else "18"
    sh_ry = "5.5" if is_near else "4.5"
    return (
        f'<g transform="translate({_fmt(x)} {_fmt(y - leap)}) '
        f'scale({_fmt(sc_x)} {_fmt(sc_y)}) rotate({_fmt(lean)})" opacity="{_fmt(op)}">'
        f'<ellipse cx="0" cy="{_fmt(leap / max(sc_y, 0.1) + 2)}" rx="{sh_rx}" ry="{sh_ry}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{sh_op}"/>'
        f'{banner_svg}'
        f'{cape_svg}'
        f'{tail_svg}'
        f'{legs_svg}'
        f'{torso_svg}'
        f'{head_svg}'
        f'{weapon_svg}'
        f'</g>'
    )


def _draw_cavalry_unit_side(
    x: float,
    y: float,
    sc: float,
    cfg: CrowdConfig,
    depth: str,
    facing: int,
    t: float,
    idx: int,
    has_banner: bool = False,
) -> str:
    """
    Cinema-grade hand-drawn Indian epic cavalry unit (Ashva-sena) for side & 3/4 views:
    sculpted galloping warhorse with arched neck, plumed headcrest, flowing mane/tail,
    faction caparison saddlecloth, and forward-leaning armored lancer/archer rider.
    """
    is_far = depth == "far"
    is_near = depth == "near"
    flip = -1.0 if facing < 0 else 1.0
    ph = t * 2.0 * math.pi * 2.6 + idx * 1.17
    bob = abs(math.sin(ph)) * (7.5 if not is_far else 3.5) * sc
    pitch = math.cos(ph) * 4.5
    leg_f = math.sin(ph) * 28.0
    leg_b = math.sin(ph + math.pi) * 26.0
    tail_w = math.sin(ph - 0.7) * 8.0

    ink = _PLUM_SHADOW if is_far else (_INK if is_near else _INK_SEPIA)
    op = 0.56 if is_far else (1.0 if is_near else 0.92)
    sw = 1.8 if is_far else (2.8 if is_near else 2.2)

    horse_cols = (_AGED_PARCHMENT, _BROWN_BASE, _TAN_BASE, _PLUM_SHADOW)
    h_col = _PLUM_SHADOW if is_far else (
        _PLUM_SHADOW if cfg.faction == "asura" else horse_cols[idx % 3]
    )
    mane_col = _INK_SEPIA if h_col != _AGED_PARCHMENT else _GOLD_ANTIQUE
    pri = _INK_SCENERY if is_far else (cfg.primary_color or _SAFFRON)
    sec = _VELLUM_EDGE if is_far else (cfg.secondary_color or _GOLD_TEMPLE)
    ban = cfg.banner_color or _GOLD_RICH

    # Galloping horse legs
    legs = (
        f'<g transform="rotate({_fmt(-leg_b)} -28 -36)">'
        f'<path d="M -32 -36 L -38 -14 L -30 -2 L -24 -2 L -28 -16 L -22 -36 Z" fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(leg_b * 0.8)} -18 -36)">'
        f'<path d="M -22 -36 L -26 -14 L -18 -2 L -12 -2 L -16 -16 L -12 -36 Z" fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(leg_f)} 24 -36)">'
        f'<path d="M 20 -36 L 30 -16 L 38 -2 L 32 -2 L 22 -16 L 14 -36 Z" fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.76)}"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(-leg_f * 0.75)} 16 -36)">'
        f'<path d="M 12 -36 L 20 -16 L 26 -2 L 20 -2 L 14 -16 L 6 -36 Z" fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.76)}"/>'
        f'</g>'
    )

    # Horse barrel, arched stallion neck, sculpted head, mane & flowing tail
    horse_body = (
        f'<path d="M -36 -58 C -56 -56 -64 {_fmt(-38 + tail_w)} -58 {_fmt(-22 + tail_w)}" '
        f'fill="none" stroke="{ink}" stroke-width="6.0" stroke-linecap="round"/>'
        f'<path d="M -36 -58 C -56 -56 -64 {_fmt(-38 + tail_w)} -58 {_fmt(-22 + tail_w)}" '
        f'fill="none" stroke="{mane_col}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M -38 -56 C -38 -74 -14 -76 14 -72 C 28 -70 36 -60 36 -48 '
        f'C 36 -36 18 -32 -10 -34 C -28 -34 -38 -42 -38 -56 Z" '
        f'fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Arched neck & head
        f'<path d="M 18 -68 C 28 -86 38 -98 50 -96 L 62 -86 L 56 -78 L 44 -82 C 38 -70 34 -56 26 -48 Z" '
        f'fill="{h_col}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        # Mane + plumed headcrest
        f'<path d="M 16 -68 Q 26 -90 42 -96" fill="none" stroke="{mane_col}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M 46 -96 Q 52 -110 42 -112" fill="none" stroke="{ban}" stroke-width="3.2" stroke-linecap="round"/>'
        # Caparison saddlecloth
        f'<path d="M -22 -72 L 16 -71 L 14 -44 L -24 -44 Z" fill="{pri}" stroke="{sec}" stroke-width="2.2" stroke-linejoin="round"/>'
    )

    # Mounted warrior leaning forward with lance / sword + shield
    rider_lean = 12.0 + math.sin(ph) * 4.0
    cape_w = math.sin(ph - 0.6) * 8.0 * max(0.4, cfg.banner_wind)
    rider = (
        f'<g transform="translate(-4 -70) rotate({_fmt(rider_lean)})">'
        f'<path d="M -6 -38 Q -28 {_fmt(-30 + cape_w * 0.5)} -42 {_fmt(-14 + cape_w)} L -12 -18 Z" '
        f'fill="{sec}" stroke="{ink}" stroke-width="1.6" opacity="0.88"/>'
        f'<path d="M -10 -40 L 10 -40 L 8 -8 L -8 -8 Z" fill="{pri}" stroke="{ink}" stroke-width="{_fmt(sw * 0.85)}"/>'
        f'<circle cx="2" cy="-50" r="9.5" fill="{_TAN_BASE if not is_far else _PLUM_SHADOW}" stroke="{ink}" stroke-width="{_fmt(sw * 0.78)}"/>'
        f'<path d="M -7 -57 L 0 -74 L 9 -57 Z" fill="{_GOLD_BRIGHT if not is_far else sec}" stroke="{ink}" stroke-width="1.8"/>'
        # Couched cavalry lance with pennant
        f'<line x1="-18" y1="-26" x2="86" y2="-48" stroke="{ink}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<polygon points="82,-52 98,-51 86,-42" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="1.4"/>'
        f'<path d="M 66 -44 L 46 -32 L 54 -42 Z" fill="{ban}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="-8" cy="-24" r="11" fill="{sec}" stroke="{_GOLD_TEMPLE}" stroke-width="2.2"/>'
        f'</g>'
    )

    banner_svg = ""
    if has_banner:
        banner_svg = _draw_side_dhwaja_banner(
            bx=-22.0, by=-54.0, staff_h=136.0, flag_col=ban, border_col=sec,
            emblem=cfg.banner_emblem,
            emblem_col=_SOLAR_HALO if ban in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM,
            ink_col=ink, t=t, idx=idx, wind=cfg.banner_wind, is_far=is_far,
        )

    return (
        f'<g transform="translate({_fmt(x)} {_fmt(y - bob)}) scale({_fmt(sc * flip)} {_fmt(sc)}) rotate({_fmt(pitch)})" '
        f'opacity="{_fmt(op)}">'
        f'<ellipse cx="0" cy="{_fmt(bob / max(sc, 0.1) + 3)}" rx="46" ry="8.5" fill="{_SHADOW_AMBIENT}" opacity="0.26"/>'
        f'{banner_svg}'
        f'{legs}'
        f'{horse_body}'
        f'{rider}'
        f'</g>'
    )


def _draw_war_elephant_side(
    x: float,
    y: float,
    sc: float,
    cfg: CrowdConfig,
    depth: str,
    facing: int,
    t: float,
    idx: int,
) -> str:
    """
    Cinema-grade caparisoned Indian war elephant (Gaja) for side & 3/4 views:
    articulated striding pillar legs, sweeping animated trunk, gleaming brass-banded
    ivory tusks, scalloped ear with painted nettipattam forehead regalia, ornate
    tasseled faction caparison blanket, carved gilded howdah turret with commander
    and heraldic war-dhwaja banner, plus mahout perched behind the ears.
    """
    is_far = depth == "far"
    is_near = depth == "near"
    flip = -1.0 if facing < 0 else 1.0
    ph = t * 2.0 * math.pi * 1.3 + idx * 0.91
    bob = abs(math.sin(ph)) * (3.6 if not is_far else 1.8) * sc
    stride = math.sin(ph) * 9.0
    trunk_w = math.sin(ph * 1.0) * 10.0
    ear_w = math.sin(ph * 2.0) * 3.5

    ink = _PLUM_SHADOW if is_far else (_INK if is_near else _INK_SEPIA)
    op = 0.56 if is_far else (1.0 if is_near else 0.94)
    sw = 2.0 if is_far else (3.0 if is_near else 2.4)
    skin_main = _PLUM_SHADOW if not is_far else _INK_SCENERY
    skin_hi = _IRON_DUSK if not is_far else _FIBER_OCHRE
    pri = _INK_SCENERY if is_far else (cfg.primary_color or _SAFFRON)
    sec = _VELLUM_EDGE if is_far else (cfg.secondary_color or _GOLD_TEMPLE)
    ban = cfg.banner_color or _GOLD_RICH

    # Striding pillar legs (back pair slightly shaded, front pair full)
    legs = (
        f'<g transform="rotate({_fmt(-stride)} -34 -42)">'
        f'<path d="M -44 -42 L -46 -2 L -26 -2 L -24 -42 Z" fill="{_INK_DEEP if not is_far else skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.8)}"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(stride)} 28 -42)">'
        f'<path d="M 18 -42 L 16 -2 L 36 -2 L 38 -42 Z" fill="{_INK_DEEP if not is_far else skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.8)}"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(stride * 0.85)} -22 -42)">'
        f'<path d="M -32 -42 L -34 -2 L -14 -2 L -12 -42 Z" fill="{skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<ellipse cx="-24" cy="-3" rx="9" ry="3.2" fill="{_AGED_PARCHMENT}" opacity="0.65"/>'
        f'</g>'
        f'<g transform="rotate({_fmt(-stride * 0.85)} 18 -42)">'
        f'<path d="M 8 -42 L 6 -2 L 26 -2 L 28 -42 Z" fill="{skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<ellipse cx="16" cy="-3" rx="9" ry="3.2" fill="{_AGED_PARCHMENT}" opacity="0.65"/>'
        f'</g>'
    )

    # Massive domed body, tail, head, sweeping trunk, brass-banded ivory tusks, scalloped ear
    body = (
        # Swishing tail
        f'<path d="M -54 -70 Q -66 -54 -62 {_fmt(-38 + ear_w)}" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        # Massive domed back & rump
        f'<path d="M -54 -66 C -54 -102 -20 -110 18 -102 C 34 -98 48 -98 58 -84 '
        f'C 66 -74 66 -54 54 -44 C 42 -36 -38 -36 -50 -48 C -55 -54 -55 -60 -54 -66 Z" '
        f'fill="{skin_main}" stroke="{ink}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
        f'<ellipse cx="-8" cy="-88" rx="34" ry="12" fill="{skin_hi}" opacity="0.24"/>'
        # Sweeping expressive trunk (raised in battle trumpet!)
        f'<path d="M 54 -76 C 74 -70 84 {_fmt(-52 + trunk_w * 0.5)} 86 {_fmt(-34 + trunk_w)} '
        f'C 88 {_fmt(-20 + trunk_w)} 96 {_fmt(-24 + trunk_w)} 94 {_fmt(-36 + trunk_w)} '
        f'C 96 {_fmt(-22 + trunk_w)} 80 {_fmt(-10 + trunk_w)} 72 {_fmt(-28 + trunk_w * 0.6)} '
        f'C 68 -42 62 -52 48 -56 Z" fill="{skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}" stroke-linejoin="round"/>'
        # Gleaming curved ivory tusks with golden combat bands
        f'<path d="M 50 -58 Q 74 -54 88 -66" fill="none" stroke="{ink}" stroke-width="8.0" stroke-linecap="round"/>'
        f'<path d="M 50 -58 Q 74 -54 88 -66" fill="none" stroke="{_IVORY_HI}" stroke-width="4.6" stroke-linecap="round"/>'
        f'<line x1="68" y1="-61" x2="72" y2="-54" stroke="{_GOLD_BRIGHT}" stroke-width="3.2"/>'
        # Golden forehead regalia (Nettipattam)
        f'<path d="M 48 -96 L 62 -86 L 58 -68 L 46 -78 Z" fill="{_GOLD_BRIGHT if not is_far else sec}" stroke="{ink}" stroke-width="1.6"/>'
        # Scalloped flapping ear
        f'<path d="M 32 -90 C 16 -94 12 -70 20 -56 C 28 -46 42 -54 44 -70 C 44 -80 40 -88 32 -90 Z" '
        f'fill="{skin_main}" stroke="{ink}" stroke-width="{_fmt(sw * 0.85)}"/>'
        f'<ellipse cx="29" cy="-72" rx="7" ry="12" fill="{_DUSK_CORAL}" opacity="0.22"/>'
        f'<circle cx="52" cy="-76" r="2.2" fill="{ink}"/>'
    )

    # Ornate tasseled caparison blanket (Jhul)
    caparison = (
        f'<path d="M -38 -102 L 24 -100 L 22 -44 Q 8 -38 -8 -44 Q -24 -38 -40 -44 Z" '
        f'fill="{pri}" stroke="{sec}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<path d="M -32 -94 L 18 -92 L 16 -52 L -34 -52 Z" fill="none" stroke="{_GOLD_GLINT}" '
        f'stroke-width="1.5" stroke-dasharray="5 4" opacity="0.82"/>'
        # Hanging golden tassels along hem
        f'<circle cx="-30" cy="-42" r="2.8" fill="{_GOLD_BRIGHT}"/>'
        f'<circle cx="-14" cy="-41" r="2.8" fill="{_GOLD_BRIGHT}"/>'
        f'<circle cx="2" cy="-41" r="2.8" fill="{_GOLD_BRIGHT}"/>'
        f'<circle cx="16" cy="-42" r="2.8" fill="{_GOLD_BRIGHT}"/>'
    )

    # Carved wooden & gilded Howdah battle turret + warrior + Mahout driver
    howdah = (
        f'<rect x="-26" y="-128" width="42" height="28" rx="4" fill="{_DARK_WOOD if not is_far else skin_main}" '
        f'stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<rect x="-22" y="-124" width="34" height="20" rx="2" fill="{sec}" stroke="{_GOLD_GLINT}" stroke-width="1.4"/>'
        # Howdah canopy pillars & curved temple roof
        f'<line x1="-22" y1="-128" x2="-22" y2="-152" stroke="{_GOLD_TEMPLE}" stroke-width="3.2"/>'
        f'<line x1="12" y1="-128" x2="12" y2="-152" stroke="{_GOLD_TEMPLE}" stroke-width="3.2"/>'
        f'<path d="M -28 -150 Q -5 -168 18 -150 Z" fill="{pri}" stroke="{ink}" stroke-width="2.2"/>'
        f'<circle cx="-5" cy="-162" r="4.0" fill="{_GOLD_GLINT}" stroke="{ink}" stroke-width="1.4"/>'
        # Commander inside howdah
        f'<circle cx="-5" cy="-136" r="7.0" fill="{_TAN_BASE if not is_far else skin_main}" stroke="{ink}" stroke-width="1.6"/>'
        f'<path d="M -10 -142 L -5 -153 L 0 -142 Z" fill="{_GOLD_BRIGHT}" stroke="{ink}" stroke-width="1.3"/>'
        # Mahout perched behind elephant ears with ankusha goad
        f'<path d="M 28 -114 L 40 -114 L 38 -96 L 26 -96 Z" fill="{sec}" stroke="{ink}" stroke-width="1.6"/>'
        f'<circle cx="34" cy="-120" r="6.2" fill="{_TAN_BASE if not is_far else skin_main}" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="38" y1="-110" x2="54" y2="-126" stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>'
    )

    banner_svg = _draw_side_dhwaja_banner(
        bx=-24.0, by=-120.0, staff_h=112.0, flag_col=ban, border_col=sec,
        emblem=cfg.banner_emblem,
        emblem_col=_SOLAR_HALO if ban in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM,
        ink_col=ink, t=t, idx=idx, wind=cfg.banner_wind, is_far=is_far,
    )

    return (
        f'<g transform="translate({_fmt(x)} {_fmt(y - bob)}) scale({_fmt(sc * flip)} {_fmt(sc)})" opacity="{_fmt(op)}">'
        f'<ellipse cx="4" cy="{_fmt(bob / max(sc, 0.1) + 4)}" rx="64" ry="11" fill="{_SHADOW_AMBIENT}" opacity="0.28"/>'
        f'{banner_svg}'
        f'{legs}'
        f'{body}'
        f'{caparison}'
        f'{howdah}'
        f'</g>'
    )


def _draw_crowd_chariot_side(
    x: float,
    y: float,
    sc: float,
    cfg: CrowdConfig,
    depth: str,
    facing: int,
    t: float,
    idx: int,
) -> str:
    """Compact 2-horse crowd-scale war chariot (Ratha) for side & 3/4 army formations."""
    is_far = depth == "far"
    flip = -1.0 if facing < 0 else 1.0
    ph = t * 2.0 * math.pi * 2.8 + idx * 1.1
    bob = math.sin(ph) * 3.0 * sc
    rot = (t * 360.0 * 3.0 + idx * 45.0) % 360.0
    ink = _PLUM_SHADOW if is_far else _INK
    op = 0.56 if is_far else 0.92
    pri = _INK_SCENERY if is_far else (cfg.primary_color or _SAFFRON)
    sec = _VELLUM_EDGE if is_far else (cfg.secondary_color or _GOLD_TEMPLE)
    ban = cfg.banner_color or _GOLD_RICH

    spokes = "".join(
        f'<line x1="0" y1="0" x2="{_fmt(22 * math.cos(math.radians(k * 45)))}" '
        f'y2="{_fmt(22 * math.sin(math.radians(k * 45)))}" stroke="{ink}" stroke-width="2.0"/>'
        for k in range(8)
    )
    banner_svg = _draw_side_dhwaja_banner(
        bx=-42.0, by=-44.0, staff_h=96.0, flag_col=ban, border_col=sec,
        emblem=cfg.banner_emblem,
        emblem_col=_SOLAR_HALO if ban in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM,
        ink_col=ink, t=t, idx=idx, wind=cfg.banner_wind, is_far=is_far,
    )
    return (
        f'<g transform="translate({_fmt(x)} {_fmt(y - bob)}) scale({_fmt(sc * flip)} {_fmt(sc)})" opacity="{_fmt(op)}">'
        f'<ellipse cx="8" cy="4" rx="68" ry="9" fill="{_SHADOW_AMBIENT}" opacity="0.26"/>'
        f'{banner_svg}'
        # Yoke pole & pair of charging horses
        f'<line x1="-10" y1="-26" x2="62" y2="-38" stroke="{ink}" stroke-width="3.2"/>'
        f'<g transform="translate(54 0) scale(0.76)">'
        f'<path d="M -26 -46 C -26 -62 4 -64 26 -54 L 40 -72 L 50 -64 L 36 -50 C 32 -34 10 -30 -18 -32 Z" '
        f'fill="{_AGED_PARCHMENT if not is_far else _PLUM_SHADOW}" stroke="{ink}" stroke-width="2.4"/>'
        f'<line x1="-16" y1="-34" x2="-24" y2="-2" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<line x1="20" y1="-34" x2="32" y2="-2" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<rect x="-12" y="-56" width="22" height="18" rx="3" fill="{pri}" stroke="{sec}" stroke-width="1.8"/>'
        f'</g>'
        # Chariot hull & curved temple canopy
        f'<path d="M -46 -22 L 8 -22 L 16 -48 L -42 -48 Z" fill="{pri}" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<line x1="-40" y1="-48" x2="-40" y2="-84" stroke="{sec}" stroke-width="3.0"/>'
        f'<line x1="6" y1="-48" x2="6" y2="-84" stroke="{sec}" stroke-width="3.0"/>'
        f'<path d="M -48 -82 Q -17 -104 14 -82 Z" fill="{sec}" stroke="{ink}" stroke-width="2.2"/>'
        # Archer inside
        f'<circle cx="-16" cy="-64" r="7.5" fill="{_TAN_BASE if not is_far else _PLUM_SHADOW}" stroke="{ink}" stroke-width="1.8"/>'
        f'<path d="M -2 -82 Q 16 -64 -2 -46" fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="2.8"/>'
        # Spinning 8-spoke wheel
        f'<g transform="translate(-18 -22) rotate({_fmt(rot)})">'
        f'<circle cx="0" cy="0" r="23" fill="none" stroke="{sec}" stroke-width="5.0"/>'
        f'<circle cx="0" cy="0" r="23" fill="none" stroke="{ink}" stroke-width="2.2"/>'
        f'{spokes}'
        f'<circle cx="0" cy="0" r="6" fill="{_GOLD_BRIGHT}" stroke="{ink}" stroke-width="1.8"/>'
        f'</g>'
        f'</g>'
    )


def _draw_arcing_crowd_arrow_volley(
    w: int,
    h: int,
    t: float,
    facing: int,
    cfg: CrowdConfig,
    y_band_top: float,
    y_band_bot: float,
    is_overhead: bool = False,
) -> str:
    """Arcing warm-crayon arrow volley launched from crowd archers."""
    t_w = t % 1.0
    sc = min(w / 1280.0, h / 720.0)
    f = 1.0 if facing >= 0 else -1.0
    core_col = _DIVINE_AMBER if cfg.faction in ("pandava", "deva", "vanara") else _EMBER_VERM
    glow_col = _GOLD_GLINT if cfg.faction in ("pandava", "deva", "vanara") else _EMBER_ORANGE
    n_arrows = max(6, min(14, int(cfg.density * 0.55)))
    parts: List[str] = []
    for i in range(n_arrows):
        r1 = _hash01(cfg.seed * 19 + i * 29 + 3)
        r2 = _hash01(cfg.seed * 31 + i * 47 + 11)
        x0 = w * (0.14 + r1 * 0.36) if f > 0 else w * (0.86 - r1 * 0.36)
        x2 = x0 + f * w * (0.34 + r2 * 0.18)
        x2 = max(w * 0.04, min(w * 0.96, x2))
        y0 = y_band_top + r2 * max(12.0, y_band_bot - y_band_top)
        y2 = y0 + (r1 - 0.5) * h * 0.08
        lift = h * (0.14 if is_overhead else 0.24) * (0.8 + r1 * 0.4)
        p0 = (x0, y0)
        p1 = ((x0 + x2) * 0.5, min(y0, y2) - lift)
        p2 = (x2, y2)

        s_head = (t_w * 1.3 + i * (1.0 / n_arrows)) % 1.0
        s_head = max(0.06, min(0.96, s_head))
        s_tail = max(0.0, s_head - 0.22)
        pts: List[str] = []
        for k in range(6):
            sk = s_tail + (s_head - s_tail) * (k / 5.0)
            inv = 1.0 - sk
            px = inv * inv * p0[0] + 2.0 * inv * sk * p1[0] + sk * sk * p2[0]
            py = inv * inv * p0[1] + 2.0 * inv * sk * p1[1] + sk * sk * p2[1]
            pts.append(f"{_fmt(px)},{_fmt(py)}")
        inv_h = 1.0 - s_head
        hx = inv_h * inv_h * p0[0] + 2.0 * inv_h * s_head * p1[0] + s_head * s_head * p2[0]
        hy = inv_h * inv_h * p0[1] + 2.0 * inv_h * s_head * p1[1] + s_head * s_head * p2[1]
        dx = 2.0 * inv_h * (p1[0] - p0[0]) + 2.0 * s_head * (p2[0] - p1[0])
        dy = 2.0 * inv_h * (p1[1] - p0[1]) + 2.0 * s_head * (p2[1] - p1[1])
        ang = math.degrees(math.atan2(dy, dx))
        parts.append(
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{glow_col}" '
            f'stroke-width="{_fmt(max(1.2, 4.4 * sc))}" stroke-linecap="round" opacity="0.34"/>'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{core_col}" '
            f'stroke-width="{_fmt(max(0.8, 2.2 * sc))}" stroke-linecap="round" opacity="0.88"/>'
            f'<g transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({_fmt(ang)})">'
            f'<polygon points="0,{_fmt(-2.8 * sc)} {_fmt(7.2 * sc)},0 0,{_fmt(2.8 * sc)}" '
            f'fill="{core_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.5, 0.9 * sc))}"/>'
            f'</g>'
        )
    return f'<g>{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# Formation Slot Generator (2D tactical geometry for Overhead & Side views)
# ---------------------------------------------------------------------------

def _generate_formation_slots(
    count: int,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    facing: int,
    cfg: CrowdConfig,
) -> List[Tuple[float, float]]:
    """
    Generate deterministic (x, y) coordinates within [x_min, x_max] x [y_min, y_max]
    following the requested tactical Indian Vyuha formation:
      charge | phalanx | wedge | crescent | chakravyuha | skirmish
    """
    if count <= 0:
        return []
    cx = (x_min + x_max) * 0.5
    cy = (y_min + y_max) * 0.5
    rx = max(12.0, (x_max - x_min) * 0.5)
    ry = max(12.0, (y_max - y_min) * 0.5)
    f = 1.0 if facing >= 0 else -1.0
    form = cfg.formation
    slots: List[Tuple[float, float]] = []

    if form == "chakravyuha":
        # Concentric spiraling lotus/wheel rings with defensive entry corridor
        n_rings = 3 if count >= 14 else 2
        for i in range(count):
            frac = (i + 0.5) / max(1, count)
            ring_r = 0.24 + 0.72 * math.sqrt(frac)
            ang = frac * n_rings * 2.0 * math.pi * 1.0 + (0.0 if f > 0 else math.pi)
            jitter = (_hash01(cfg.seed + i * 17) - 0.5) * 0.05
            sx = cx + math.cos(ang) * rx * (ring_r + jitter)
            sy = cy + math.sin(ang) * ry * (ring_r + jitter)
            slots.append((max(x_min, min(x_max, sx)), max(y_min, min(y_max, sy))))
        return slots

    if form == "wedge":
        # Shyenavyuha / Hawk-wedge: pointed arrowhead driving toward facing direction
        row = 0
        placed = 0
        while placed < count:
            row += 1
            in_row = min(row, count - placed)
            # Tip sits near front edge, wider ranks trail behind
            for k in range(in_row):
                t_depth = (row - 1) / max(1.0, math.sqrt(2.0 * count))
                t_depth = min(1.0, t_depth)
                # Spread widens with depth
                spread = 0.0 if in_row == 1 else ((k / (in_row - 1)) - 0.5) * 2.0 * (0.18 + 0.80 * t_depth)
                r1 = (_hash01(cfg.seed + placed * 23 + 5) - 0.5) * 0.05
                r2 = (_hash01(cfg.seed + placed * 31 + 9) - 0.5) * 0.05
                sx = cx + f * rx * (0.86 - t_depth * 1.68 + r1)
                sy = cy + ry * (spread + r2)
                slots.append((max(x_min, min(x_max, sx)), max(y_min, min(y_max, sy))))
                placed += 1
        return slots

    if form == "crescent":
        # Ardhachandra Vyuha: sweeping concave horn-arc enveloping the center
        n_arcs = 2 if count < 18 else 3
        for i in range(count):
            arc_i = i % n_arcs
            idx_in_arc = i // n_arcs
            cnt_in_arc = max(1, (count - arc_i + n_arcs - 1) // n_arcs)
            u = (idx_in_arc / max(1, cnt_in_arc - 1)) if cnt_in_arc > 1 else 0.5
            theta = (u - 0.5) * math.pi * 0.92
            r_layer = 0.55 + (arc_i / max(1, n_arcs - 1)) * 0.38 if n_arcs > 1 else 0.78
            # Horns project forward in facing direction, center bows back
            horn_push = (1.0 - math.cos(theta)) * 0.85
            r1 = (_hash01(cfg.seed + i * 19 + 3) - 0.5) * 0.04
            sx = cx + f * rx * (-0.52 + horn_push + (r_layer - 0.72) * 0.55 + r1)
            sy = cy + math.sin(theta) * ry * 0.94
            slots.append((max(x_min, min(x_max, sx)), max(y_min, min(y_max, sy))))
        return slots

    if form == "phalanx":
        # Tight disciplined interlocking shield-wall ranks
        n_rows = max(2, min(6, int(round(math.sqrt(count * 0.75)))))
        n_cols = max(2, int(math.ceil(count / float(n_rows))))
        for i in range(count):
            ri = i // n_cols
            ci = i % n_cols
            fx = (ci + 0.5) / max(1, n_cols)
            fy = (ri + 0.5) / max(1, n_rows)
            jitter_x = (_hash01(cfg.seed + i * 13 + 7) - 0.5) * 0.03 * (x_max - x_min)
            jitter_y = (_hash01(cfg.seed + i * 29 + 3) - 0.5) * 0.02 * (y_max - y_min)
            sx = x_min + fx * (x_max - x_min) + jitter_x
            sy = y_min + fy * (y_max - y_min) + jitter_y
            slots.append((max(x_min, min(x_max, sx)), max(y_min, min(y_max, sy))))
        return slots

    if form == "skirmish":
        # Organic scattered tactical clusters
        n_clusters = max(3, min(5, count // 4))
        for i in range(count):
            cl = i % n_clusters
            c_rx = _hash01(cfg.seed * 7 + cl * 37 + 11)
            c_ry = _hash01(cfg.seed * 11 + cl * 53 + 23)
            ox = (_hash01(cfg.seed + i * 41 + 3) - 0.5) * 0.28
            oy = (_hash01(cfg.seed + i * 67 + 17) - 0.5) * 0.28
            sx = x_min + max(0.04, min(0.96, 0.12 + c_rx * 0.76 + ox)) * (x_max - x_min)
            sy = y_min + max(0.04, min(0.96, 0.12 + c_ry * 0.76 + oy)) * (y_max - y_min)
            slots.append((sx, sy))
        return slots

    # Default: "charge" — dynamic forward-leaning echelon surge
    n_files = 3 if count <= 9 else (4 if count <= 20 else 5)
    n_ranks = max(2, int(math.ceil(count / float(n_files))))
    for i in range(count):
        ri = i // n_files
        fi = i % n_files
        r1 = _hash01(cfg.seed + i * 17 + 3)
        r2 = _hash01(cfg.seed + i * 31 + 7)
        # Forward center surges slightly ahead of flanks
        center_boost = (1.0 - abs(((fi + 0.5) / n_files) - 0.5) * 2.0) * 0.12 * f
        fx = ((ri + 0.5) / max(1, n_ranks)) + (r1 - 0.5) * 0.08 + center_boost
        fy = ((fi + 0.5) / max(1, n_files)) + (r2 - 0.5) * 0.10
        sx = x_min + max(0.02, min(0.98, fx)) * (x_max - x_min)
        sy = y_min + max(0.02, min(0.98, fy)) * (y_max - y_min)
        slots.append((sx, sy))
    return slots


# ---------------------------------------------------------------------------
# Public API 2: draw_army_crowd_layer + Overhead/Birdseye Chaturanga Renderers
# ---------------------------------------------------------------------------

def _draw_birdseye_column_soldier(
    ux: float,
    uy: float,
    sc: float,
    facing: int,
    fac: str,
    t: float,
    seed: int,
    cfg: Optional[CrowdConfig] = None,
    unit_role: str = "infantry",
) -> str:
    """
    True bird's-eye (top-down) marching infantry/archer soldier with soft directional
    cast shadow, faction tunic/shoulders, embossed round shield or drawn war-bow,
    helmet/crown or vanara headband, and forward-angled weapon synced to march stride.
    """
    f = 1.0 if facing >= 0 else -1.0
    ph = t * 2.0 * math.pi * 2.2 + seed * 0.75
    stride = math.sin(ph) * 2.4 * sc
    sway = math.cos(ph) * 1.4 * sc
    arm_swing = math.sin(ph + 0.5) * 2.0 * sc

    def_pri, def_sec, _ban, _emb, def_arm = _faction_default_colors(fac)
    tunic = cfg.primary_color if (cfg and cfg.primary_color) else def_pri
    shield = cfg.secondary_color if (cfg and cfg.secondary_color) else def_sec
    armor_tier = cfg.armor_tier if cfg else def_arm
    helm = _GOLD_GLINT if armor_tier == "celestial" else (_BRONZE if armor_tier == "asura" else _GOLD_BRIGHT)

    sw = max(0.85, 1.35 * sc)
    tail_svg = ""
    if fac == "vanara":
        tw = math.sin(ph - 0.6) * 3.5 * sc
        tail_svg = (
            f'<path d="M {_fmt(-5.0 * sc * f)} 0 Q {_fmt(-12.5 * sc * f)} {_fmt(tw)} {_fmt(-16.5 * sc * f)} {_fmt(tw * 1.3)}" '
            f'fill="none" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 1.8 * sc))}" stroke-linecap="round"/>'
        )

    if unit_role == "archer":
        weapon_part = (
            f'<path d="M {_fmt(7.0 * sc * f)} {_fmt(-7.0 * sc)} Q {_fmt(15.5 * sc * f)} 0 {_fmt(7.0 * sc * f)} {_fmt(7.0 * sc)}" '
            f'fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(7.0 * sc * f)}" y1="{_fmt(-7.0 * sc)}" x2="{_fmt(7.0 * sc * f)}" y2="{_fmt(7.0 * sc)}" '
            f'stroke="{_IVORY_HI}" stroke-width="{_fmt(max(0.6, 0.9 * sc))}"/>'
            f'<line x1="{_fmt(3.0 * sc * f)}" y1="0" x2="{_fmt(18.0 * sc * f)}" y2="0" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.4 * sc))}" stroke-linecap="round"/>'
        )
    else:
        weapon_part = (
            f'<line x1="{_fmt(-5.5 * sc * f)}" y1="{_fmt(4.8 * sc)}" '
            f'x2="{_fmt((17.5 + arm_swing * 0.4) * sc * f)}" y2="{_fmt(3.6 * sc + sway * 0.3)}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(-4.5 * sc * f)}" y1="{_fmt(4.8 * sc)}" '
            f'x2="{_fmt((14.5 + arm_swing * 0.4) * sc * f)}" y2="{_fmt(3.8 * sc + sway * 0.3)}" '
            f'stroke="{_BARK_UMBER}" stroke-width="{_fmt(max(0.6, 1.0 * sc))}" stroke-linecap="round"/>'
            f'<polygon points="{_fmt((20.5 + arm_swing * 0.4) * sc * f)},{_fmt(3.4 * sc + sway * 0.3)} '
            f'{_fmt((14.2 + arm_swing * 0.4) * sc * f)},{_fmt(1.4 * sc + sway * 0.3)} '
            f'{_fmt((14.2 + arm_swing * 0.4) * sc * f)},{_fmt(5.4 * sc + sway * 0.3)}" '
            f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(max(0.5, 0.8 * sc))}"/>'
            f'<circle cx="{_fmt(4.2 * sc * f)}" cy="{_fmt(-5.6 * sc)}" r="{_fmt(5.4 * sc)}" '
            f'fill="{shield}" stroke="{_INK}" stroke-width="{_fmt(sw)}"/>'
            f'<circle cx="{_fmt(4.2 * sc * f)}" cy="{_fmt(-5.6 * sc)}" r="{_fmt(2.0 * sc)}" '
            f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.55)}"/>'
        )

    return (
        f'<g transform="translate({_fmt(ux + stride * f)} {_fmt(uy + sway * 0.35)})">'
        f'<ellipse cx="{_fmt(4.2 * sc)}" cy="{_fmt(5.4 * sc)}" rx="{_fmt(8.6 * sc)}" ry="{_fmt(6.6 * sc)}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'{tail_svg}'
        f'<ellipse cx="{_fmt(stride * 0.9 * f)}" cy="{_fmt(-3.2 * sc)}" rx="{_fmt(3.2 * sc)}" ry="{_fmt(1.8 * sc)}" fill="{_DARK_WOOD}"/>'
        f'<ellipse cx="{_fmt(-stride * 0.9 * f)}" cy="{_fmt(3.2 * sc)}" rx="{_fmt(3.2 * sc)}" ry="{_fmt(1.8 * sc)}" fill="{_DARK_WOOD}"/>'
        f'{weapon_part}'
        f'<ellipse cx="0" cy="0" rx="{_fmt(5.4 * sc)}" ry="{_fmt(7.6 * sc)}" fill="{tunic}" stroke="{_INK}" stroke-width="{_fmt(sw)}"/>'
        f'<ellipse cx="{_fmt(-1.2 * sc)}" cy="{_fmt(-2.4 * sc)}" rx="{_fmt(2.8 * sc)}" ry="{_fmt(3.2 * sc)}" fill="{_MORNING_HAZE}" opacity="0.32"/>'
        f'<circle cx="{_fmt(1.0 * sc * f)}" cy="0" r="{_fmt(3.8 * sc)}" fill="{helm}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<circle cx="{_fmt(0.4 * sc * f)}" cy="{_fmt(-1.0 * sc)}" r="{_fmt(1.4 * sc)}" fill="{_GOLD_GLINT}" opacity="0.85"/>'
        f'</g>'
    )


def _draw_overhead_cavalry_unit(
    ux: float,
    uy: float,
    sc: float,
    facing: int,
    cfg: CrowdConfig,
    t: float,
    seed: int,
    pitch_deg: float = 50.0,
) -> str:
    """Overhead (40-90 deg) galloping Indian warhorse & lancer with grounded altitude shadow."""
    f = 1.0 if facing >= 0 else -1.0
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    ph = t * 2.0 * math.pi * 2.5 + seed * 0.83
    surge = math.sin(ph) * 3.0 * sc
    tail_w = math.sin(ph - 0.6) * 3.5 * sc
    pri = cfg.primary_color or _SAFFRON
    sec = cfg.secondary_color or _GOLD_TEMPLE
    h_col = _PLUM_SHADOW if cfg.faction == "asura" else (_AGED_PARCHMENT if seed % 2 == 0 else _BROWN_BASE)
    sw = max(0.85, 1.45 * sc)
    sh = bpc.project_altitude_shadow(
        cx=0.0, cy=0.0, altitude_px=15.0 * sc, pitch_deg=pitch_deg,
        radius_x=15.5 * sc, sun_az=35.0, sun_el=48.0,
    )
    rider_y = -6.5 * cos_p * sc
    return (
        f'<g transform="translate({_fmt(ux + surge * f)} {_fmt(uy)})">'
        f'<ellipse cx="{_fmt(sh["sx"])}" cy="{_fmt(sh["sy"])}" rx="{_fmt(sh["rx"])}" ry="{_fmt(max(3.0, sh["ry"] * 0.65))}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.72)}"/>'
        # Flowing dorsal tail
        f'<path d="M {_fmt(-14 * sc * f)} 0 Q {_fmt(-21 * sc * f)} {_fmt(tail_w)} {_fmt(-25 * sc * f)} {_fmt(tail_w * 1.2)}" '
        f'fill="none" stroke="{_INK_SEPIA}" stroke-width="{_fmt(max(1.2, 2.2 * sc))}" stroke-linecap="round"/>'
        # Galloping horse body + head
        f'<ellipse cx="0" cy="0" rx="{_fmt(14.5 * sc)}" ry="{_fmt((5.8 + 2.2 * sin_p) * sc)}" '
        f'fill="{h_col}" stroke="{_INK}" stroke-width="{_fmt(sw)}"/>'
        f'<ellipse cx="{_fmt(14.5 * sc * f)}" cy="{_fmt(-2.0 * cos_p * sc)}" rx="{_fmt(5.4 * sc)}" ry="{_fmt(3.2 * sc)}" '
        f'fill="{h_col}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.9)}"/>'
        # Caparison saddle blanket
        f'<rect x="{_fmt(-7.5 * sc)}" y="{_fmt(-5.2 * sc)}" width="{_fmt(14.0 * sc)}" height="{_fmt(10.4 * sc)}" rx="{_fmt(2.5 * sc)}" '
        f'fill="{pri}" stroke="{sec}" stroke-width="{_fmt(sw * 0.9)}"/>'
        # Forward-couched cavalry lance
        f'<line x1="{_fmt(-6.0 * sc * f)}" y1="{_fmt(rider_y + 4.0 * sc)}" '
        f'x2="{_fmt(27.0 * sc * f)}" y2="{_fmt(rider_y - 3.0 * cos_p * sc + 3.0 * sc)}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linecap="round"/>'
        f'<polygon points="{_fmt(30.0 * sc * f)},{_fmt(rider_y - 3.0 * cos_p * sc + 3.0 * sc)} '
        f'{_fmt(23.5 * sc * f)},{_fmt(rider_y - 3.0 * cos_p * sc + 1.0 * sc)} '
        f'{_fmt(23.5 * sc * f)},{_fmt(rider_y - 3.0 * cos_p * sc + 5.0 * sc)}" fill="{_GOLD_GLINT}"/>'
        # Mounted rider shoulders & gilded crown
        f'<ellipse cx="{_fmt(-1.0 * sc * f)}" cy="{_fmt(rider_y)}" rx="{_fmt(4.8 * sc)}" ry="{_fmt(6.2 * sc)}" '
        f'fill="{sec}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<circle cx="{_fmt(0.4 * sc * f)}" cy="{_fmt(rider_y - 1.5 * cos_p * sc)}" r="{_fmt(3.4 * sc)}" '
        f'fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.85)}"/>'
        f'</g>'
    )


def _draw_birdseye_war_elephant_unit(
    ex: float,
    ey: float,
    sc: float,
    facing: int,
    theme: Dict[str, str],
    t: float,
    seed: int = 0,
    cfg: Optional[CrowdConfig] = None,
) -> str:
    """
    Rich top-down bird's-eye war elephant (Gaja) with soft directional cast
    shadow, gently flapping ears, swaying trunk, gleaming ivory tusks,
    gold-embroidered caparison, and gilded royal howdah + mahout.
    """
    f = 1.0 if facing >= 0 else -1.0
    ph = t * 2.0 * math.pi * 1.4 + seed * 0.9
    sway = math.sin(ph) * 2.0 * sc
    ear_flap = math.sin(ph * 1.3) * 2.2
    trunk_w = math.sin(ph * 1.1) * 3.8
    cloth_main = (cfg.primary_color if (cfg and cfg.primary_color) else theme["cloth_main"])
    cloth_acc = (cfg.secondary_color if (cfg and cfg.secondary_color) else theme["cloth_acc"])
    metal_hi = theme["metal_hi"]
    return (
        f'<g transform="translate({_fmt(ex)} {_fmt(ey + sway)}) scale({_fmt(sc * f)} {_fmt(sc)})">'
        f'<ellipse cx="9" cy="12" rx="34" ry="22" fill="{_SHADOW_AMBIENT}" opacity="0.16"/>'
        f'<ellipse cx="7" cy="10" rx="28" ry="18" fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
        f'<circle cx="14" cy="-14" r="5.0" fill="{_INK_DEEP}" opacity="0.72"/>'
        f'<circle cx="-14" cy="14" r="5.0" fill="{_INK_DEEP}" opacity="0.72"/>'
        f'<ellipse cx="15" cy="{_fmt(-18 - ear_flap * 0.4)}" rx="8.5" ry="11.5" fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<ellipse cx="15" cy="{_fmt(18 + ear_flap * 0.4)}" rx="8.5" ry="11.5" fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<path d="M 24 -4.5 Q 37 {_fmt(-3 + trunk_w * 0.6)} 44 {_fmt(trunk_w)} Q 37 {_fmt(5 + trunk_w * 0.5)} 24 4.5 Z" '
        f'fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M 25 -8 Q 34 -12 40 -14" fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<path d="M 25 -8 Q 34 -12 40 -14" fill="none" stroke="{_IVORY_HI}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M 25 8 Q 34 12 40 14" fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<path d="M 25 8 Q 34 12 40 14" fill="none" stroke="{_IVORY_HI}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M -28 0 Q -36 {_fmt(trunk_w * 0.4)} -40 {_fmt(trunk_w * 0.7)}" fill="none" stroke="{_INK}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="0" rx="29" ry="18.5" fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<ellipse cx="-4" cy="-5" rx="18" ry="8" fill="{_SANDSTONE}" opacity="0.24"/>'
        f'<polygon points="22,-7 31,0 22,7 18,0" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.2"/>'
        f'<rect x="-18" y="-14" width="28" height="28" rx="5" fill="{cloth_main}" stroke="{metal_hi}" stroke-width="2.2"/>'
        f'<rect x="-14" y="-10" width="20" height="20" rx="3" fill="none" stroke="{_GOLD_GLINT}" stroke-width="1.1" stroke-dasharray="4 3"/>'
        f'<rect x="-12" y="-9" width="16" height="18" rx="3" fill="{theme["wood_mid"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-9" y="-6.5" width="10" height="13" rx="2" fill="{cloth_acc}" stroke="{metal_hi}" stroke-width="1.3"/>'
        f'<circle cx="-4" cy="0" r="4.2" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.3"/>'
        f'<circle cx="14" cy="0" r="3.6" fill="{cloth_acc}" stroke="{_INK}" stroke-width="1.2"/>'
        f'</g>'
    )


def _draw_army_crowd_birdseye_layer(
    w: int,
    h: int,
    t: float,
    fac: str,
    dep: str,
    count: int,
    facing_val: int,
    horizon_y: float,
    u: str,
    excl: float,
    include_elephants: bool,
    heading_deg: float,
    cfg: Optional[CrowdConfig] = None,
) -> str:
    """
    True bird's-eye (top-down) Chaturanga army formations with infantry, archers,
    cavalry, war elephants, dusty foot-tracks, fluttering emblem pennants,
    and soft directional cast shadows.
    """
    if count <= 0:
        return f'<g id="{u}_army_{fac}_{dep}_be"></g>'

    eff_cfg = cfg or _resolve_crowd_config(faction=fac, density=count)
    _fac_theme_map = {
        "deva": "rama_saffron",
        "asura": "asura_bronze",
        "vanara": "rama_saffron",
        "pandava": "pandava_gold",
        "kshatriya": "kaurava_crimson",
    }
    theme = dict(_CHARIOT_THEMES[_fac_theme_map.get(fac, "pandava_gold")])
    if eff_cfg.primary_color:
        theme["cloth_main"] = eff_cfg.primary_color
    if eff_cfg.secondary_color:
        theme["cloth_acc"] = eff_cfg.secondary_color
    if eff_cfg.banner_color:
        theme["flag_main"] = eff_cfg.banner_color

    norm_sc = max(0.45, min(1.55, min(w / 720.0, h / 405.0)))
    dep_sc = 0.72 if dep == "far" else (1.14 if dep == "near" else 0.94)
    sc = norm_sc * dep_sc
    f = 1.0 if facing_val >= 0 else -1.0

    band_cy = h * max(0.18, min(0.84, horizon_y))
    band_h = h * (0.28 if dep == "far" else (0.48 if dep == "near" else 0.42))
    y_top = max(h * 0.08, band_cy - band_h * 0.5)
    y_bot = min(h * 0.92, band_cy + band_h * 0.5)

    margin_x = w * 0.08
    excl_half = w * excl * 0.5
    corridor_l = w * 0.5 - excl_half
    corridor_r = w * 0.5 + excl_half

    # 1. Dusty marching tracks / Chakravyuha spiral rings
    track_lines: List[str] = []
    t_scroll = (t % 1.0) * 64.0
    if eff_cfg.formation == "chakravyuha":
        for rr in (0.34, 0.62, 0.88):
            track_lines.append(
                f'<ellipse cx="{_fmt(w * 0.5)}" cy="{_fmt(band_cy)}" '
                f'rx="{_fmt((w * 0.5 - margin_x) * rr)}" ry="{_fmt(band_h * 0.48 * rr)}" '
                f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(9.0 * sc)}" opacity="0.24"/>'
            )
    else:
        n_files = 3 if count <= 9 else (4 if count <= 20 else 5)
        for fi in range(n_files):
            fy = y_top + (fi + 0.5) * (y_bot - y_top) / max(1, n_files)
            track_lines.append(
                f'<line x1="{_fmt(margin_x * 0.6)}" y1="{_fmt(fy)}" x2="{_fmt(w - margin_x * 0.6)}" y2="{_fmt(fy)}" '
                f'stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(12.0 * sc)}" stroke-linecap="round" opacity="0.22"/>'
                f'<line x1="{_fmt(margin_x * 0.6)}" y1="{_fmt(fy)}" x2="{_fmt(w - margin_x * 0.6)}" y2="{_fmt(fy)}" '
                f'stroke="{_BARK_UMBER}" stroke-width="{_fmt(3.0 * sc)}" stroke-dasharray="7 11" '
                f'stroke-dashoffset="{_fmt(-t_scroll * f)}" opacity="0.32"/>'
            )

    # 2. Formation-aware unit slots
    slots = _generate_formation_slots(count, margin_x, w - margin_x, y_top, y_bot, facing_val, eff_cfg)
    units: List[str] = []
    banners: List[str] = []
    elephants: List[str] = []
    for idx, (sx, sy) in enumerate(slots):
        if excl > 0.0 and corridor_l < sx < corridor_r:
            sx = corridor_l - 18.0 * sc if sx < w * 0.5 else corridor_r + 18.0 * sc
        role = _pick_unit_role(idx, count, eff_cfg)
        if role == "elephant" and include_elephants:
            elephants.append(_draw_birdseye_war_elephant_unit(sx, sy, sc * 0.78, facing_val, theme, t, seed=idx + 1, cfg=eff_cfg))
        elif role == "cavalry":
            units.append(_draw_overhead_cavalry_unit(sx, sy, sc * 0.92, facing_val, eff_cfg, t, idx, pitch_deg=85.0))
        else:
            units.append(_draw_birdseye_column_soldier(sx, sy, sc, facing_val, fac, t, idx, cfg=eff_cfg, unit_role=("archer" if role == "archer" else "infantry")))
        if idx % max(5, count // 4) == 1:
            banners.append(
                f'<g opacity="0.20" transform="translate({_fmt(6.0 * sc)} {_fmt(8.0 * sc)})">'
                + _draw_aerial_war_banner(sx, sy, sc * 0.92, facing_val, theme, t, idx, is_bird_eye=True, emblem=eff_cfg.banner_emblem, wind=eff_cfg.banner_wind)
                + '</g>'
                + _draw_aerial_war_banner(sx, sy, sc * 0.92, facing_val, theme, t, idx, is_bird_eye=True, emblem=eff_cfg.banner_emblem, wind=eff_cfg.banner_wind)
            )

    # Ensure flanking elephants if requested and none were placed by low ratio
    if include_elephants and eff_cfg.elephant_ratio > 0.01 and not elephants and count >= 6:
        for ei in range(2):
            ex = margin_x + (0.20 if ei == 0 else 0.80) * (w - 2.0 * margin_x)
            ey = max(h * 0.12, min(h * 0.88, y_top if ei == 0 else y_bot))
            elephants.append(_draw_birdseye_war_elephant_unit(ex, ey, sc * 0.78, facing_val, theme, t, seed=ei + 1, cfg=eff_cfg))

    dust_wisps: List[str] = []
    if eff_cfg.dust_level > 0.05:
        for di in range(4):
            dx = margin_x + (0.15 + di * 0.23) * (w - 2.0 * margin_x)
            dy = y_top + (0.2 + (di % 2) * 0.6) * (y_bot - y_top)
            dust_wisps.append(
                f'<ellipse cx="{_fmt(dx)}" cy="{_fmt(dy)}" rx="{_fmt(28.0 * sc)}" ry="{_fmt(12.0 * sc)}" '
                f'fill="{_MORNING_HAZE}" opacity="{_fmt(0.28 * eff_cfg.dust_level)}"/>'
            )

    volley_svg = ""
    if eff_cfg.arrow_volley:
        volley_svg = _draw_arcing_crowd_arrow_volley(w, h, t, facing_val, eff_cfg, y_top, y_bot, is_overhead=True)

    hdg = _finite_float(heading_deg, 0.0)
    rot_wrap = f' transform="rotate({_fmt(hdg)} {_fmt(w * 0.5)} {_fmt(band_cy)})"' if abs(hdg) > 0.01 else ''
    return (
        f'<g id="{u}_army_{fac}_{dep}_be"{rot_wrap}>'
        f'{"".join(track_lines)}'
        f'{"".join(dust_wisps)}'
        f'{"".join(units)}'
        f'{"".join(elephants)}'
        f'{"".join(banners)}'
        f'{volley_svg}'
        f'</g>'
    )


def _draw_overhead_formation_soldier(
    ux: float,
    uy: float,
    sc: float,
    facing: int,
    fac: str,
    t: float,
    seed: int,
    pitch_deg: float,
    cfg: Optional[CrowdConfig] = None,
    unit_role: str = "infantry",
) -> str:
    """
    Pitch-continuous (40-60 deg) overhead formation soldier/archer with grounded
    altitude shadow via ``bpc.project_altitude_shadow``, spears/bows/swords/maces,
    embossed round shields, faction armor/tunic, and stride bobbing.
    """
    f = 1.0 if facing >= 0 else -1.0
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    st = bpc.steepness_t(pitch_deg)
    ph = t * 2.0 * math.pi * 2.3 + seed * 0.77
    stride = math.sin(ph) * 2.5 * sc
    sway = math.cos(ph) * 1.4 * sc
    bob = abs(math.sin(ph)) * 2.0 * sc * cos_p

    def_pri, def_sec, _ban, _emb, def_arm = _faction_default_colors(fac)
    tunic = cfg.primary_color if (cfg and cfg.primary_color) else def_pri
    shield = cfg.secondary_color if (cfg and cfg.secondary_color) else def_sec
    armor_tier = cfg.armor_tier if cfg else def_arm
    helm = _GOLD_GLINT if armor_tier == "celestial" else (_BRONZE if armor_tier == "asura" else _GOLD_BRIGHT)

    sw = max(0.85, 1.35 * sc)
    sh = bpc.project_altitude_shadow(
        cx=0.0, cy=0.0, altitude_px=12.0 * sc, pitch_deg=pitch_deg,
        radius_x=8.4 * sc, sun_az=35.0, sun_el=48.0,
    )

    torso_h = (8.5 * cos_p + 2.0) * sc
    head_y = -torso_h * 0.72 - bob
    spear_base_x = -5.0 * sc * f
    spear_base_y = 3.2 * sc
    spear_tip_x = (22.0 + math.sin(ph + 0.5) * 1.6) * sc * f
    spear_tip_y = (-18.0 * cos_p + 3.0 * sin_p) * sc + sway * 0.25

    tail_svg = ""
    if fac == "vanara":
        tw = math.sin(ph - 0.6) * 3.5 * sc
        tail_svg = (
            f'<path d="M {_fmt(-5.2 * sc * f)} 0 Q {_fmt(-12.5 * sc * f)} {_fmt(tw)} {_fmt(-16.5 * sc * f)} {_fmt(tw * 1.3 - 3.0 * cos_p * sc)}" '
            f'fill="none" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 1.75 * sc))}" stroke-linecap="round"/>'
        )

    torso_body = ""
    if st < 0.85:
        torso_body = (
            f'<path d="M {_fmt(-5.0 * sc)} {_fmt(head_y + 2.5 * sc)} '
            f'L {_fmt(5.0 * sc)} {_fmt(head_y + 2.5 * sc)} '
            f'L {_fmt(4.4 * sc)} {_fmt(2.5 * sc)} '
            f'L {_fmt(-4.4 * sc)} {_fmt(2.5 * sc)} Z" '
            f'fill="{tunic}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.9)}" stroke-linejoin="round"/>'
        )

    if unit_role == "archer":
        weapon_block = (
            f'<path d="M {_fmt(6.0 * sc * f)} {_fmt(head_y - 4.0 * sc)} '
            f'Q {_fmt(16.0 * sc * f)} {_fmt(head_y + 2.0 * sc)} {_fmt(6.0 * sc * f)} {_fmt(head_y + 8.0 * sc)}" '
            f'fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(3.0 * sc * f)}" y1="{_fmt(head_y + 2.0 * sc)}" '
            f'x2="{_fmt(18.0 * sc * f)}" y2="{_fmt(head_y - 2.0 * cos_p * sc)}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.4 * sc))}" stroke-linecap="round"/>'
        )
    else:
        weapon_block = (
            f'<line x1="{_fmt(spear_base_x)}" y1="{_fmt(spear_base_y)}" x2="{_fmt(spear_tip_x)}" y2="{_fmt(spear_tip_y)}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(spear_base_x)}" y1="{_fmt(spear_base_y)}" x2="{_fmt(spear_tip_x * 0.86)}" y2="{_fmt(spear_tip_y * 0.86)}" '
            f'stroke="{_BARK_UMBER}" stroke-width="{_fmt(max(0.6, 1.0 * sc))}" stroke-linecap="round"/>'
            f'<polygon points="{_fmt(spear_tip_x + 3.2 * sc * f)},{_fmt(spear_tip_y - 2.2 * cos_p * sc)} '
            f'{_fmt(spear_tip_x - 2.6 * sc * f)},{_fmt(spear_tip_y - 2.0 * sc)} '
            f'{_fmt(spear_tip_x - 2.2 * sc * f)},{_fmt(spear_tip_y + 2.2 * sc)}" '
            f'fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(max(0.5, 0.8 * sc))}"/>'
            f'<ellipse cx="{_fmt(4.6 * sc * f)}" cy="{_fmt(head_y + 1.5 * sc - 2.4 * sin_p * sc)}" '
            f'rx="{_fmt(5.4 * sc)}" ry="{_fmt(max(3.6 * sc, 5.4 * sc * (0.72 + 0.28 * sin_p)))}" '
            f'fill="{shield}" stroke="{_INK}" stroke-width="{_fmt(sw)}"/>'
            f'<circle cx="{_fmt(4.6 * sc * f)}" cy="{_fmt(head_y + 1.5 * sc - 2.4 * sin_p * sc)}" '
            f'r="{_fmt(2.0 * sc)}" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.55)}"/>'
        )

    return (
        f'<g transform="translate({_fmt(ux + stride * f)} {_fmt(uy + sway * 0.32)})">'
        f'<ellipse cx="{_fmt(sh["sx"])}" cy="{_fmt(sh["sy"])}" rx="{_fmt(sh["rx"])}" ry="{_fmt(max(2.2, sh["ry"] * 0.72))}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.74)}"/>'
        f'{tail_svg}'
        f'<ellipse cx="{_fmt(stride * 0.85 * f)}" cy="{_fmt(2.4 * sc)}" rx="{_fmt(3.0 * sc)}" ry="{_fmt(1.7 * sc)}" fill="{_DARK_WOOD}"/>'
        f'<ellipse cx="{_fmt(-stride * 0.85 * f)}" cy="{_fmt(-2.0 * sc * sin_p)}" rx="{_fmt(3.0 * sc)}" ry="{_fmt(1.7 * sc)}" fill="{_DARK_WOOD}"/>'
        f'{weapon_block}'
        f'{torso_body}'
        f'<ellipse cx="0" cy="{_fmt(head_y + 2.2 * sc)}" rx="{_fmt(5.6 * sc)}" ry="{_fmt((4.2 + 3.4 * sin_p) * sc)}" '
        f'fill="{tunic}" stroke="{_INK}" stroke-width="{_fmt(sw)}"/>'
        f'<circle cx="{_fmt(0.8 * sc * f)}" cy="{_fmt(head_y)}" r="{_fmt(3.9 * sc)}" fill="{helm}" stroke="{_INK}" stroke-width="{_fmt(sw * 0.9)}"/>'
        f'<circle cx="{_fmt(0.3 * sc * f)}" cy="{_fmt(head_y - 1.0 * sc)}" r="{_fmt(1.4 * sc)}" fill="{_GOLD_GLINT}" opacity="0.88"/>'
        f'</g>'
    )


def _draw_overhead_war_banner(
    bx: float,
    by: float,
    sc: float,
    facing: int,
    theme: Dict[str, str],
    t: float,
    seed: int,
    pitch_deg: float,
    emblem: str = "sun",
    wind: float = 1.0,
) -> str:
    """
    Pitch-continuous (40-60 deg) overhead war banner with foreshortened staff,
    multi-wave fluttering pennant, heraldic emblem, and altitude shadow.
    """
    f = 1.0 if facing >= 0 else -1.0
    cos_p, _sin_p = bpc.foreshorten_factors(pitch_deg)
    w_amp = max(0.15, _finite_float(wind, 1.0))
    w1 = math.sin(t * 2.0 * math.pi * 2.5 + seed * 1.1) * 5.2 * sc * w_amp
    w2 = math.sin(t * 2.0 * math.pi * 2.5 + seed * 1.1 - 1.05) * 9.0 * sc * w_amp
    staff_h = (44.0 * cos_p + 6.0) * sc
    top_y = by - staff_h
    mid_x = bx - f * 18.0 * sc
    tail_x = bx - f * 36.0 * sc

    sh = bpc.project_altitude_shadow(
        cx=bx, cy=by, altitude_px=34.0 * sc, pitch_deg=pitch_deg,
        radius_x=18.0 * sc, sun_az=35.0, sun_el=48.0,
    )
    flag_col = theme["flag_main"]
    emb_col = _SOLAR_HALO if flag_col in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM
    emb_svg = _draw_banner_emblem_svg(
        bx - f * 13.0 * sc, top_y + 7.6 * sc + w1 * 0.4, max(2.4, 4.4 * sc), emblem, emb_col, _INK
    )
    return (
        f'<g>'
        f'<ellipse cx="{_fmt(sh["sx"] - f * 10.0 * sc)}" cy="{_fmt(sh["sy"])}" '
        f'rx="{_fmt(sh["rx"])}" ry="{_fmt(max(2.2, sh["ry"] * 0.34))}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.60)}"/>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx)}" y2="{_fmt(top_y)}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(1.2, 2.8 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx)}" y2="{_fmt(top_y)}" '
        f'stroke="{theme["metal_hi"]}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(bx)} {_fmt(top_y + 1.5 * sc)} '
        f'Q {_fmt(mid_x)} {_fmt(top_y + 2.5 * sc + w1)} {_fmt(tail_x)} {_fmt(top_y + 6.0 * sc + w2)} '
        f'L {_fmt(tail_x + f * 6.0 * sc)} {_fmt(top_y + 10.0 * sc + w2 * 0.88)} '
        f'L {_fmt(tail_x)} {_fmt(top_y + 14.0 * sc + w2 * 0.85)} '
        f'Q {_fmt(mid_x)} {_fmt(top_y + 13.5 * sc + w1 * 0.75)} {_fmt(bx)} {_fmt(top_y + 13.0 * sc)} Z" '
        f'fill="{flag_col}" stroke="{theme["flag_border"]}" stroke-width="{_fmt(max(0.85, 1.6 * sc))}" stroke-linejoin="round"/>'
        f'{emb_svg}'
        f'<circle cx="{_fmt(bx)}" cy="{_fmt(top_y)}" r="{_fmt(3.0 * sc)}" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.1 * sc))}"/>'
        f'</g>'
    )


def _draw_overhead_war_elephant(
    ex: float,
    ey: float,
    sc: float,
    facing: int,
    theme: Dict[str, str],
    t: float,
    seed: int,
    pitch_deg: float,
    cfg: Optional[CrowdConfig] = None,
) -> str:
    """
    Pitch-continuous (40-60 deg) overhead war elephant (Gaja) with grounded altitude
    shadow, gilded nettipattam, patterned caparison, foreshortened royal howdah & mahout.
    """
    f = 1.0 if facing >= 0 else -1.0
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    ph = t * 2.0 * math.pi * 1.4 + seed * 0.9
    sway = math.sin(ph) * 2.0 * sc
    ear_flap = math.sin(ph * 1.3) * 2.2
    trunk_w = math.sin(ph * 1.1) * 3.8
    howdah_lift = 10.0 * cos_p
    cloth_main = (cfg.primary_color if (cfg and cfg.primary_color) else theme["cloth_main"])
    cloth_acc = (cfg.secondary_color if (cfg and cfg.secondary_color) else theme["cloth_acc"])

    sh = bpc.project_altitude_shadow(
        cx=0.0, cy=0.0, altitude_px=24.0, pitch_deg=pitch_deg,
        radius_x=32.0, sun_az=35.0, sun_el=48.0,
    )
    return (
        f'<g transform="translate({_fmt(ex)} {_fmt(ey + sway)}) scale({_fmt(sc * f)} {_fmt(sc)})">'
        f'<ellipse cx="{_fmt(sh["sx"] * f)}" cy="{_fmt(sh["sy"])}" rx="{_fmt(sh["rx"])}" ry="{_fmt(max(6.0, sh["ry"] * 0.72))}" '
        f'fill="{_SHADOW_AMBIENT}" opacity="{_fmt(sh["opacity"] * 0.72)}"/>'
        f'<circle cx="14" cy="{_fmt(-12 * sin_p)}" r="4.8" fill="{_INK_DEEP}" opacity="0.72"/>'
        f'<circle cx="-14" cy="{_fmt(12 * sin_p)}" r="4.8" fill="{_INK_DEEP}" opacity="0.72"/>'
        f'<ellipse cx="15" cy="{_fmt((-16 - ear_flap * 0.4) * sin_p)}" rx="8.2" ry="{_fmt(9.5 * sin_p + 2.5)}" '
        f'fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<ellipse cx="15" cy="{_fmt((16 + ear_flap * 0.4) * sin_p)}" rx="8.2" ry="{_fmt(9.5 * sin_p + 2.5)}" '
        f'fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<path d="M 24 -4 Q 37 {_fmt(-3 + trunk_w * 0.6)} 44 {_fmt(trunk_w)} Q 37 {_fmt(5 + trunk_w * 0.5)} 24 4 Z" '
        f'fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M 25 -7 Q 34 -11 40 -12" fill="none" stroke="{_INK}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="M 25 -7 Q 34 -11 40 -12" fill="none" stroke="{_IVORY_HI}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M 25 7 Q 34 11 40 12" fill="none" stroke="{_INK}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="M 25 7 Q 34 11 40 12" fill="none" stroke="{_IVORY_HI}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="0" rx="29" ry="{_fmt(14.0 * sin_p + 6.0)}" fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<ellipse cx="-4" cy="{_fmt(-4.5 * sin_p)}" rx="18" ry="{_fmt(6.5 * sin_p + 2.0)}" fill="{_SANDSTONE}" opacity="0.24"/>'
        f'<polygon points="22,{_fmt(-6 * sin_p)} 31,0 22,{_fmt(6 * sin_p)} 18,0" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.1"/>'
        f'<rect x="-18" y="{_fmt(-12 * sin_p - howdah_lift * 0.4)}" width="28" height="{_fmt(24 * sin_p + 4.0)}" rx="5" '
        f'fill="{cloth_main}" stroke="{theme["metal_hi"]}" stroke-width="2.1"/>'
        f'<rect x="-12" y="{_fmt(-9 * sin_p - howdah_lift)}" width="16" height="{_fmt(16 * sin_p + 4.0)}" rx="3" '
        f'fill="{theme["wood_mid"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-9" y="{_fmt(-6.5 * sin_p - howdah_lift)}" width="10" height="{_fmt(11 * sin_p + 3.0)}" rx="2" '
        f'fill="{cloth_acc}" stroke="{theme["metal_hi"]}" stroke-width="1.3"/>'
        f'<circle cx="-4" cy="{_fmt(-howdah_lift)}" r="4.0" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.3"/>'
        f'<circle cx="14" cy="{_fmt(-howdah_lift * 0.45)}" r="3.5" fill="{cloth_acc}" stroke="{_INK}" stroke-width="1.2"/>'
        f'</g>'
    )


def _draw_army_crowd_unified_overhead_layer(
    w: int,
    h: int,
    t: float,
    fac: str,
    dep: str,
    count: int,
    facing_val: int,
    horizon_y: float,
    u: str,
    excl: float,
    include_elephants: bool,
    heading_deg: float,
    pitch_deg: float,
    cfg: Optional[CrowdConfig] = None,
) -> str:
    """
    Unified pitch-continuous (40-60 deg) dense depth-sorted Chaturanga overhead army
    formation layer supporting all 6 tactical formations, mixed units (infantry, archers,
    cavalry, caparisoned war elephants), heraldic banners, dusty tracks, and arrow volleys.
    """
    if count <= 0:
        return f'<g id="{u}_army_{fac}_{dep}_ov"></g>'

    eff_cfg = cfg or _resolve_crowd_config(faction=fac, density=count)
    pitch_deg = bpc.pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    _cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)

    _fac_theme_map = {
        "deva": "rama_saffron",
        "asura": "asura_bronze",
        "vanara": "rama_saffron",
        "pandava": "pandava_gold",
        "kshatriya": "kaurava_crimson",
    }
    theme = dict(_CHARIOT_THEMES[_fac_theme_map.get(fac, "pandava_gold")])
    if eff_cfg.primary_color:
        theme["cloth_main"] = eff_cfg.primary_color
    if eff_cfg.secondary_color:
        theme["cloth_acc"] = eff_cfg.secondary_color
    if eff_cfg.banner_color:
        theme["flag_main"] = eff_cfg.banner_color

    norm_sc = max(0.45, min(1.55, min(w / 720.0, h / 405.0)))
    dep_sc = 0.72 if dep == "far" else (1.12 if dep == "near" else 0.94)
    base_sc = norm_sc * dep_sc
    f = 1.0 if facing_val >= 0 else -1.0

    band_cy = h * max(0.20, min(0.84, horizon_y))
    band_h = h * (0.28 if dep == "far" else (0.50 if dep == "near" else 0.44)) * (0.80 + 0.24 * sin_p)
    y_top = max(h * 0.08, band_cy - band_h * 0.5)
    y_bot = min(h * 0.92, band_cy + band_h * 0.5)

    margin_x = w * 0.08
    excl_half = w * excl * 0.5
    corridor_l = w * 0.5 - excl_half
    corridor_r = w * 0.5 + excl_half

    # 1. Dusty formation tracks
    track_lines: List[str] = []
    t_scroll = (t % 1.0) * 64.0
    if eff_cfg.formation == "chakravyuha":
        for rr in (0.32, 0.60, 0.88):
            track_lines.append(
                f'<ellipse cx="{_fmt(w * 0.5)}" cy="{_fmt(band_cy)}" '
                f'rx="{_fmt((w * 0.5 - margin_x) * rr)}" ry="{_fmt(band_h * 0.48 * rr)}" '
                f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(9.0 * base_sc)}" opacity="0.24"/>'
                f'<ellipse cx="{_fmt(w * 0.5)}" cy="{_fmt(band_cy)}" '
                f'rx="{_fmt((w * 0.5 - margin_x) * rr)}" ry="{_fmt(band_h * 0.48 * rr)}" '
                f'fill="none" stroke="{_BARK_UMBER}" stroke-width="{_fmt(2.2 * base_sc)}" '
                f'stroke-dasharray="9 11" stroke-dashoffset="{_fmt(-t_scroll * 0.6)}" opacity="0.34"/>'
            )
    else:
        n_files = 3 if count <= 9 else (4 if count <= 20 else 5)
        for fi in range(n_files):
            fy = y_top + (fi + 0.5) * (y_bot - y_top) / max(1, n_files)
            row_t = (fi + 0.5) / max(1, n_files)
            r_sc = base_sc * (0.84 + 0.30 * row_t)
            track_lines.append(
                f'<line x1="{_fmt(margin_x * 0.6)}" y1="{_fmt(fy)}" x2="{_fmt(w - margin_x * 0.6)}" y2="{_fmt(fy)}" '
                f'stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(12.0 * r_sc)}" stroke-linecap="round" opacity="0.22"/>'
                f'<line x1="{_fmt(margin_x * 0.6)}" y1="{_fmt(fy)}" x2="{_fmt(w - margin_x * 0.6)}" y2="{_fmt(fy)}" '
                f'stroke="{_BARK_UMBER}" stroke-width="{_fmt(3.0 * r_sc)}" stroke-dasharray="7 11" '
                f'stroke-dashoffset="{_fmt(-t_scroll * f)}" opacity="0.34"/>'
            )

    # 2. Formation-aware depth-sorted Chaturanga units
    slots = _generate_formation_slots(count, margin_x, w - margin_x, y_top, y_bot, facing_val, eff_cfg)
    depth_items: List[Tuple[float, str]] = []
    has_any_ele = False
    for idx, (sx, sy) in enumerate(slots):
        if excl > 0.0 and corridor_l < sx < corridor_r:
            sx = corridor_l - 18.0 * base_sc if sx < w * 0.5 else corridor_r + 18.0 * base_sc
        row_t = (sy - y_top) / max(1.0, y_bot - y_top)
        r_sc = base_sc * (0.82 + 0.34 * row_t)
        role = _pick_unit_role(idx, count, eff_cfg)
        if role == "elephant" and include_elephants:
            has_any_ele = True
            depth_items.append((
                sy,
                _draw_overhead_war_elephant(sx, sy, r_sc * 0.80, facing_val, theme, t, seed=idx + 1, pitch_deg=pitch_deg, cfg=eff_cfg),
            ))
        elif role == "cavalry":
            depth_items.append((
                sy,
                _draw_overhead_cavalry_unit(sx, sy, r_sc * 0.94, facing_val, eff_cfg, t, idx, pitch_deg=pitch_deg),
            ))
        else:
            depth_items.append((
                sy,
                _draw_overhead_formation_soldier(
                    sx, sy, r_sc, facing_val, fac, t, idx, pitch_deg,
                    cfg=eff_cfg, unit_role=("archer" if role == "archer" else "infantry"),
                ),
            ))
        if idx % max(5, count // 5) == 1:
            depth_items.append((
                sy + 1.5,
                _draw_overhead_war_banner(
                    sx, sy, r_sc * 0.98, facing_val, theme, t, idx, pitch_deg,
                    emblem=eff_cfg.banner_emblem, wind=eff_cfg.banner_wind,
                ),
            ))

    if include_elephants and eff_cfg.elephant_ratio > 0.01 and not has_any_ele and count >= 6:
        for ei in range(2):
            ex = margin_x + (0.20 if ei == 0 else 0.80) * (w - 2.0 * margin_x)
            ey = max(h * 0.12, min(h * 0.88, y_top if ei == 0 else y_bot))
            el_sc = base_sc * (0.76 if ei == 0 else 0.88)
            depth_items.append((
                ey,
                _draw_overhead_war_elephant(ex, ey, el_sc, facing_val, theme, t, seed=ei + 1, pitch_deg=pitch_deg, cfg=eff_cfg),
            ))

    depth_items.sort(key=lambda item: item[0])

    dust_wisps: List[str] = []
    if eff_cfg.dust_level > 0.05:
        for di in range(5):
            dx = margin_x + (0.10 + di * 0.20) * (w - 2.0 * margin_x)
            dy = y_top + (0.22 + (di % 2) * 0.56) * (y_bot - y_top)
            dust_wisps.append(
                f'<ellipse cx="{_fmt(dx)}" cy="{_fmt(dy)}" rx="{_fmt(28.0 * base_sc)}" ry="{_fmt(max(4.0, 12.0 * base_sc * sin_p))}" '
                f'fill="{_MORNING_HAZE}" opacity="{_fmt(0.28 * eff_cfg.dust_level)}"/>'
            )

    volley_svg = ""
    if eff_cfg.arrow_volley:
        volley_svg = _draw_arcing_crowd_arrow_volley(w, h, t, facing_val, eff_cfg, y_top, y_bot, is_overhead=True)

    hdg = _finite_float(heading_deg, 0.0)
    rot_wrap = f' transform="rotate({_fmt(hdg)} {_fmt(w * 0.5)} {_fmt(band_cy)})"' if abs(hdg) > 0.01 else ''
    return (
        f'<g id="{u}_army_{fac}_{dep}_ov"{rot_wrap}>'
        f'{"".join(track_lines)}'
        f'{"".join(dust_wisps)}'
        f'{"".join(svg for _, svg in depth_items)}'
        f'{volley_svg}'
        f'</g>'
    )


def draw_army_crowd_layer(
    w: int = 1080,
    h: int = 1400,
    t: float = 0.5,
    faction: str = "deva",
    depth: str = "mid",
    density: int = 14,
    facing: int = 1,
    horizon_y: float = 0.68,
    uid: Optional[str] = None,
    exclude_center_ratio: float = 0.0,
    view: str = "side",
    include_elephants: bool = True,
    heading_deg: float = 0.0,
    camera_pitch_deg: Optional[float] = None,
    crowd_config: Optional[Any] = None,
    preset: Optional[str] = None,
    formation: Optional[str] = None,
    infantry_ratio: Optional[float] = None,
    archer_ratio: Optional[float] = None,
    cavalry_ratio: Optional[float] = None,
    elephant_ratio: Optional[float] = None,
    chariot_ratio: Optional[float] = None,
    primary_color: Optional[str] = None,
    secondary_color: Optional[str] = None,
    banner_color: Optional[str] = None,
    banner_emblem: Optional[str] = None,
    armor_tier: Optional[str] = None,
    weapon_mix: Optional[str] = None,
    dust_level: Optional[float] = None,
    banner_wind: Optional[float] = None,
    arrow_volley: Optional[bool] = None,
    seed: Optional[int] = None,
) -> str:
    """
    Draw a depth-layered 2.5D Indian epic Chaturanga army rank (infantry, archers,
    cavalry, caparisoned war elephants, optional light chariots, and heraldic banners)
    across side, 3/4, high_angle_40, birdseye_60, aerial_34, and bird_eye views.
    100% backward compatible with all legacy positional/keyword arguments while
    accepting optional ``crowd_config``, ``preset``, and rich customisation kwargs.
    """
    w = max(64, int(round(_finite_float(w, 1080.0))))
    h = max(64, int(round(_finite_float(h, 1400.0))))
    t = _finite_float(t, 0.0)
    horizon_y = _finite_float(horizon_y, 0.68)
    facing_val = -1 if _finite_float(facing, 1.0) < 0 else 1
    excl = max(0.0, min(0.85, _finite_float(exclude_center_ratio, 0.0)))

    u = _safe_uid(uid, "arm")
    cfg = _resolve_crowd_config(
        crowd_config=crowd_config,
        faction=faction,
        preset=preset,
        formation=formation,
        infantry_ratio=infantry_ratio,
        archer_ratio=archer_ratio,
        cavalry_ratio=cavalry_ratio,
        elephant_ratio=elephant_ratio,
        chariot_ratio=chariot_ratio,
        primary_color=primary_color,
        secondary_color=secondary_color,
        banner_color=banner_color,
        banner_emblem=banner_emblem,
        armor_tier=armor_tier,
        weapon_mix=weapon_mix,
        density=density if (crowd_config is None and preset is None) else None,
        dust_level=dust_level,
        banner_wind=banner_wind,
        arrow_volley=arrow_volley,
        seed=seed,
    )
    fac = cfg.faction
    dep = depth if depth in ("far", "mid", "near") else "mid"
    # Honor explicit density argument even when preset is used if caller passed non-default
    count = _safe_density(density, cfg.density) if (crowd_config is None and preset is None) else _safe_density(cfg.density, 18)
    if crowd_config is not None or preset is not None:
        # If caller explicitly passed a custom density != 14 alongside preset, respect it
        if density != 14:
            count = _safe_density(density, cfg.density)

    canon_view = _normalize_chariot_view(view, camera_pitch_deg=camera_pitch_deg)
    if canon_view in ("high_angle_40", "birdseye_60"):
        resolved_pitch = bpc.pitch_for_view(
            view=view,
            camera_pitch_deg=camera_pitch_deg,
            default=(60.0 if canon_view == "birdseye_60" else 40.0),
        )
        return _draw_army_crowd_unified_overhead_layer(
            w=w, h=h, t=t, fac=fac, dep=dep, count=count,
            facing_val=facing_val, horizon_y=horizon_y, u=u,
            excl=excl, include_elephants=bool(include_elephants),
            heading_deg=heading_deg, pitch_deg=resolved_pitch, cfg=cfg,
        )
    if canon_view == "bird_eye":
        return _draw_army_crowd_birdseye_layer(
            w=w, h=h, t=t, fac=fac, dep=dep, count=count,
            facing_val=facing_val, horizon_y=horizon_y, u=u,
            excl=excl, include_elephants=bool(include_elephants),
            heading_deg=heading_deg, cfg=cfg,
        )

    is_34 = (canon_view == "3/4")
    base_y = h * max(0.20, min(0.92, horizon_y))

    depth_seed = 101 if dep == "far" else (307 if dep == "near" else 211)
    seed_base = cfg.seed + sum(ord(c) for c in fac) * 31 + depth_seed + (7 if facing_val >= 0 else 19)

    # Far-ground dense spear & dhwaja forest receding into warm atmospheric haze
    far_forest_parts: List[str] = []
    if dep == "far" and count > 0:
        n_spears = max(14, min(42, count * 2))
        ban_col = cfg.banner_color or _SAFFRON
        f_dir = -1.0 if facing_val >= 0 else 1.0
        for si in range(n_spears):
            frac = (si + 0.5) / n_spears
            sx = w * (0.04 + frac * 0.92)
            if excl > 0.0 and abs(sx - w * 0.5) < w * excl * 0.52:
                continue
            r_s = _hash01(seed_base + si * 23 + 7)
            sh = h * (0.045 + r_s * 0.032)
            sway = math.sin(t * 2.0 * math.pi * 2.0 + si * 0.7) * 2.4 * max(0.3, cfg.banner_wind)
            sy = base_y + (r_s - 0.35) * h * 0.035
            sil_col = _PLUM_SHADOW if fac == "asura" else _INK_SCENERY
            far_forest_parts.append(
                f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy - sh * 0.24)}" rx="{_fmt(w * 0.011)}" ry="{_fmt(sh * 0.34)}" '
                f'fill="{sil_col}" opacity="0.34"/>'
                f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" x2="{_fmt(sx + sway)}" y2="{_fmt(sy - sh * 1.48)}" '
                f'stroke="{sil_col}" stroke-width="{_fmt(max(1.0, w * 0.0020))}" opacity="0.42"/>'
            )
            if si % 5 == 1:
                fy = sy - sh * 1.44
                fw = w * 0.026
                far_forest_parts.append(
                    f'<path d="M {_fmt(sx + sway)} {_fmt(fy)} '
                    f'Q {_fmt(sx + sway + f_dir * fw * 0.5)} {_fmt(fy + 3.0 + sway)} '
                    f'{_fmt(sx + sway + f_dir * fw)} {_fmt(fy + 4.5 - sway * 0.5)} '
                    f'L {_fmt(sx + sway)} {_fmt(fy + 9.5)} Z" fill="{ban_col}" opacity="0.48"/>'
                )

    # Generate deterministic Chaturanga placements sorted strictly back-to-front by Y
    placements: List[Tuple[float, float, float, int, bool, bool, str]] = []
    excl_half = w * excl * 0.5
    corridor_left = w * 0.5 - excl_half
    corridor_right = w * 0.5 + excl_half
    margin = min(w * 0.07, corridor_left * 0.25) if excl > 0.0 else w * 0.07
    span = max(8.0, w - 2.0 * margin)
    left_end = max(margin, corridor_left)
    right_start = min(w - margin, corridor_right)
    left_span = max(0.0, left_end - margin)
    right_span = max(0.0, (w - margin) - right_start)

    for i in range(count):
        r1 = _hash01(seed_base + i * 13)
        r2 = _hash01(seed_base + i * 29 + 5)
        r3 = _hash01(seed_base + i * 43 + 11)
        near_corridor = False
        if excl > 0.0:
            if left_span > 0.5 or right_span > 0.5:
                n_left = count // 2
                n_right = count - n_left
                pad_in_l = min(max(10.0, w * 0.032), left_span * 0.24)
                pad_in_r = min(max(10.0, w * 0.032), right_span * 0.24)
                if i < n_left and left_span > 0.5:
                    eff_l = max(1.0, left_span - pad_in_l)
                    slot_w = eff_l / max(n_left, 1)
                    slot_x = margin + (i + 0.5) * slot_w + (r1 - 0.5) * slot_w * 0.42
                    slot_x = max(margin, min(left_end - pad_in_l, slot_x))
                    near_corridor = (left_end - slot_x) < max(26.0, w * 0.075)
                elif right_span > 0.5:
                    ri = i - n_left if i >= n_left else i
                    eff_r = max(1.0, right_span - pad_in_r)
                    slot_w = eff_r / max(n_right, 1)
                    slot_x = right_start + pad_in_r + (ri + 0.5) * slot_w + (r1 - 0.5) * slot_w * 0.42
                    slot_x = max(right_start + pad_in_r, min(w - margin, slot_x))
                    near_corridor = (slot_x - right_start) < max(26.0, w * 0.075)
                else:
                    continue
            else:
                continue
        else:
            # Formation-shaped horizontal & depth curve for side / 3/4 views
            frac_x = (i + 0.5) / max(1, count)
            if cfg.formation == "phalanx":
                jitter = (r1 - 0.5) * (span / max(count, 2)) * 0.24
            elif cfg.formation == "skirmish":
                jitter = (r1 - 0.5) * (span / max(count, 2)) * 1.0
            else:
                jitter = (r1 - 0.5) * (span / max(count, 2)) * 0.68
            slot_x = max(margin, min(w - margin, margin + frac_x * span + jitter))

        # Formation-modulated Y depth profile (wedge/crescent/chakravyuha curve)
        norm_x = (slot_x - margin) / max(1.0, span)
        form_dy = 0.0
        if cfg.formation == "crescent":
            form_dy = (1.0 - math.sin(norm_x * math.pi)) * h * 0.045
        elif cfg.formation == "wedge":
            tip = 1.0 - norm_x if facing_val >= 0 else norm_x
            form_dy = (tip - 0.5) * h * 0.055
        elif cfg.formation == "chakravyuha":
            form_dy = math.sin(norm_x * math.pi * 2.0) * h * 0.036

        norm_sc = max(0.16, min(1.15, h / 1100.0))
        if dep == "far":
            wy = base_y + (r2 - 0.22) * h * 0.052 + form_dy * 0.4
            sc = (0.42 + r3 * 0.13) * norm_sc
        elif dep == "near":
            wy = base_y + h * 0.135 + r2 * h * 0.095 + form_dy * 0.5
            sc = (1.06 + r3 * 0.22) * norm_sc
        else:
            wy = base_y + h * 0.042 + r2 * h * 0.088 + form_dy
            sc = (0.76 + r3 * 0.20) * norm_sc
        # Clamp Y strictly inside canvas so zero border clipping occurs
        wy = max(h * 0.22, min(h * 0.94, wy))

        role = _pick_unit_role(i, count, cfg)
        if not include_elephants and role == "elephant":
            role = "cavalry"
        # Avoid large elephants/chariots colliding with central chariot exclusion corridor
        if excl > 0.0 and near_corridor and role in ("elephant", "chariot"):
            role = "infantry"
        # Keep near-foreground layer crisp with warriors & cavalry (elephants look best in mid/far)
        if dep == "near" and role in ("elephant", "chariot"):
            role = "infantry"

        has_banner = ((i % 4 == 1) or (count <= 4 and i == 0)) and not near_corridor
        suppress_tall = near_corridor and dep == "mid"
        placements.append((wy, slot_x, sc, i, has_banner, suppress_tall, role))

    placements.sort(key=lambda item: item[0])

    warriors_svg: List[str] = []
    for (wy, sx, sc, idx, has_b, sup_t, role) in placements:
        if role == "elephant":
            warriors_svg.append(_draw_war_elephant_side(sx, wy, sc * 0.92, cfg, dep, facing_val, t, idx))
        elif role == "cavalry":
            warriors_svg.append(_draw_cavalry_unit_side(sx, wy, sc * 0.96, cfg, dep, facing_val, t, idx, has_banner=has_b))
        elif role == "chariot":
            warriors_svg.append(_draw_crowd_chariot_side(sx, wy, sc * 0.94, cfg, dep, facing_val, t, idx))
        else:
            warriors_svg.append(
                _draw_warrior_figure(
                    sx, wy, sc, fac, dep, facing_val, t, idx, has_b,
                    suppress_tall_weapons=sup_t, cfg=cfg,
                    unit_role=("archer" if role == "archer" else "infantry"),
                    view_34=is_34,
                )
            )

    # Atmospheric dust haze band scaled by cfg.dust_level
    haze_col = _MORNING_HAZE if dep == "far" else _AGED_PARCHMENT
    haze_op = (0.44 if dep == "far" else (0.18 if dep == "near" else 0.30)) * max(0.25, cfg.dust_level)
    haze_y = base_y + (h * 0.015 if dep == "far" else (h * 0.19 if dep == "near" else h * 0.095))
    haze_h = h * (0.075 if dep == "far" else (0.090 if dep == "near" else 0.085))
    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{u}_haze_grad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{haze_col}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{haze_col}" stop-opacity="{_fmt(haze_op)}"/>'
        f'<stop offset="100%" stop-color="{haze_col}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    haze_rect = (
        f'<rect x="0" y="{_fmt(haze_y - haze_h * 0.5)}" width="{w}" height="{_fmt(haze_h)}" '
        f'fill="url(#{u}_haze_grad)"/>'
    )

    volley_svg = ""
    if cfg.arrow_volley and dep == "mid":
        volley_svg = _draw_arcing_crowd_arrow_volley(w, h, t, facing_val, cfg, base_y - h * 0.08, base_y + h * 0.06, is_overhead=False)

    return (
        f'<g id="{u}_army_{fac}_{dep}">'
        f'{defs_svg}'
        f'{"".join(far_forest_parts)}'
        f'{"".join(warriors_svg)}'
        f'{haze_rect}'
        f'{volley_svg}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Public API 2b: build_custom_war_crowd (High-Level Customisable Scene Builder)
# ---------------------------------------------------------------------------

def build_custom_war_crowd(
    w: int = 1280,
    h: int = 720,
    t: float = 0.5,
    view: str = "side",
    preset: Optional[str] = None,
    crowd_config: Optional[Any] = None,
    facing: int = 1,
    horizon_y: float = 0.56,
    include_backdrop: bool = True,
    include_foreground_silhouettes: bool = True,
    crayon_grain: float = 0.16,
    standalone: bool = True,
    uid: str = "cwc",
    **crowd_kwargs: Any,
) -> str:
    """
    Build a complete cinema-grade customisable Indian epic war crowd scene
    (standalone <svg> or embeddable <g>) from any preset, CrowdConfig, dict,
    or customisation kwargs across side, 3/4, high_angle_40, birdseye_60,
    aerial_34, and bird_eye views.
    """
    w = max(64, int(round(_finite_float(w, 1280.0))))
    h = max(64, int(round(_finite_float(h, 720.0))))
    t = _finite_float(t, 0.5)
    t_w = t % 1.0
    horizon_y = max(0.25, min(0.82, _finite_float(horizon_y, 0.56)))
    facing_val = -1 if _finite_float(facing, 1.0) < 0 else 1
    crayon_grain = max(0.0, min(1.0, _finite_float(crayon_grain, 0.16)))
    u = _safe_uid(uid, "cwc")

    cfg = _resolve_crowd_config(crowd_config=crowd_config, preset=preset, **crowd_kwargs)
    canon_view = _normalize_chariot_view(view)
    is_overhead = canon_view in ("high_angle_40", "birdseye_60", "aerial_34", "bird_eye")

    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{u}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SUTALA_PLUM}"/>'
        f'<stop offset="35%" stop-color="{_DUSK_CORAL}"/>'
        f'<stop offset="72%" stop-color="{_MORNING_PEACH}"/>'
        f'<stop offset="100%" stop-color="{_WARM_CREAM}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun" cx="50%" cy="42%" r="36%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.92"/>'
        f'<stop offset="42%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.54"/>'
        f'<stop offset="100%" stop-color="{_DUSK_CORAL}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_ground" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="44%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_plain" cx="50%" cy="50%" r="66%">'
        f'<stop offset="0%" stop-color="{_AGED_PARCHMENT}"/>'
        f'<stop offset="42%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="82%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    body_parts: List[str] = []
    if is_overhead:
        if include_backdrop:
            if canon_view in ("bird_eye", "birdseye_60"):
                body_parts.append(
                    f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_plain)"/>'
                    f'<ellipse cx="{_fmt(w * 0.5)}" cy="{_fmt(h * 0.5)}" rx="{_fmt(w * 0.44)}" ry="{_fmt(h * 0.38)}" '
                    f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="2.4" opacity="0.32"/>'
                )
            else:
                hy_ov = h * 0.22
                body_parts.append(
                    f'<rect x="0" y="0" width="{w}" height="{_fmt(hy_ov + 16)}" fill="url(#{u}_sky)"/>'
                    f'<circle cx="{_fmt(w * 0.5)}" cy="{_fmt(h * 0.14)}" r="{_fmt(min(w, h) * 0.24)}" fill="url(#{u}_sun)"/>'
                    f'<path d="M 0 {_fmt(hy_ov + 6)} Q {_fmt(w * 0.25)} {_fmt(hy_ov - h * 0.05)} {_fmt(w * 0.5)} {_fmt(hy_ov - h * 0.01)} '
                    f'Q {_fmt(w * 0.78)} {_fmt(hy_ov - h * 0.06)} {w} {_fmt(hy_ov + 4)} L {w} {_fmt(hy_ov + 18)} L 0 {_fmt(hy_ov + 18)} Z" '
                    f'fill="{_PLUM_SHADOW}" opacity="0.46"/>'
                    f'<rect x="0" y="{_fmt(hy_ov)}" width="{w}" height="{_fmt(h - hy_ov)}" fill="url(#{u}_ground)"/>'
                )
        ov_view = "birdseye_60" if canon_view in ("bird_eye", "birdseye_60") else "high_angle_40"
        body_parts.append(
            draw_army_crowd_layer(
                w=w, h=h, t=t, faction=cfg.faction, depth="mid", density=max(16, cfg.density),
                facing=facing_val, horizon_y=0.56 if ov_view == "high_angle_40" else 0.50,
                uid=f"{u}_ov", view=ov_view, include_elephants=True, crowd_config=cfg,
            )
        )
    else:
        hy = h * horizon_y
        if include_backdrop:
            cloud_drift = math.sin(t_w * 2.0 * math.pi) * 14.0
            body_parts.append(
                f'<rect x="0" y="0" width="{w}" height="{_fmt(hy + 28)}" fill="url(#{u}_sky)"/>'
                f'<circle cx="{_fmt(w * 0.52)}" cy="{_fmt(h * 0.30)}" r="{_fmt(min(w, h) * 0.30)}" fill="url(#{u}_sun)"/>'
                f'<circle cx="{_fmt(w * 0.52)}" cy="{_fmt(h * 0.30)}" r="{_fmt(min(w, h) * 0.075)}" fill="{_SOLAR_HALO}" opacity="0.88"/>'
                f'<g transform="translate({_fmt(cloud_drift)} 0)" opacity="0.54">'
                f'<ellipse cx="{_fmt(w * 0.22)}" cy="{_fmt(h * 0.15)}" rx="{_fmt(w * 0.18)}" ry="{_fmt(h * 0.032)}" fill="{_MORNING_PEACH}"/>'
                f'<ellipse cx="{_fmt(w * 0.78)}" cy="{_fmt(h * 0.19)}" rx="{_fmt(w * 0.20)}" ry="{_fmt(h * 0.034)}" fill="{_SUTALA_EMBER}"/>'
                f'</g>'
                f'<path d="M -20 {_fmt(hy)} Q {_fmt(w * 0.24)} {_fmt(hy - h * 0.08)} {_fmt(w * 0.50)} {_fmt(hy - h * 0.02)} '
                f'Q {_fmt(w * 0.78)} {_fmt(hy - h * 0.09)} {w + 20} {_fmt(hy - h * 0.01)} L {w + 20} {_fmt(hy + 20)} L -20 {_fmt(hy + 20)} Z" '
                f'fill="{_PLUM_SHADOW}" opacity="0.42"/>'
                f'<rect x="0" y="{_fmt(hy)}" width="{w}" height="{_fmt(h - hy)}" fill="url(#{u}_ground)"/>'
            )

        # Far atmospheric rank + spear/dhwaja forest
        far_cfg = _resolve_crowd_config(crowd_config=cfg, arrow_volley=False, density=max(10, int(cfg.density * 0.85)))
        body_parts.append(
            draw_army_crowd_layer(
                w=w, h=h, t=t, faction=cfg.faction, depth="far", density=far_cfg.density,
                facing=facing_val, horizon_y=horizon_y + 0.02, uid=f"{u}_far", view=canon_view,
                crowd_config=far_cfg,
            )
        )
        # Mid-ground active Chaturanga army
        body_parts.append(
            draw_army_crowd_layer(
                w=w, h=h, t=t, faction=cfg.faction, depth="mid", density=cfg.density,
                facing=facing_val, horizon_y=horizon_y + 0.06, uid=f"{u}_mid", view=canon_view,
                crowd_config=cfg,
            )
        )
        # Foreground depth rank (silhouetted framing without edge clipping)
        if include_foreground_silhouettes:
            near_cfg = _resolve_crowd_config(
                crowd_config=cfg,
                arrow_volley=False,
                elephant_ratio=0.0,
                chariot_ratio=0.0,
                density=max(4, min(8, cfg.density // 3)),
            )
            body_parts.append(
                draw_army_crowd_layer(
                    w=w, h=h, t=t + 0.14, faction=cfg.faction, depth="near", density=near_cfg.density,
                    facing=facing_val, horizon_y=horizon_y + 0.10, uid=f"{u}_near", view=canon_view,
                    crowd_config=near_cfg,
                )
            )

    grain_svg = _crayon_grain_overlay_svg(w, h, t, crayon_grain, uid=f"{u}_grn") if standalone else ""
    inner = f'{defs_svg}{"".join(body_parts)}{grain_svg}'
    if standalone:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">{inner}</svg>'
        )
    return f'<g id="{u}_custom_crowd">{inner}</g>'


# ---------------------------------------------------------------------------
# Canon Rider Resolution via kit_registry (with safe graceful fallback)
# ---------------------------------------------------------------------------

def _resolve_canon_rider_svg(
    canon_name: Optional[str],
    uid: str,
    facing: int = 1,
) -> str:
    """
    Resolve an optional canon hero character via kit_registry.get_character()
    and position it cleanly inside the chariot's local rider slot
    (waist/chest up visible behind the carved chariot parapet).
    """
    if not canon_name:
        return ""
    u = _safe_uid(uid, "rdr")
    try:
        import kit_registry  # type: ignore

        char_fn = kit_registry.get_character(canon_name)
        try:
            fig = char_fn(uid=u)
        except TypeError:
            fig = char_fn()
        if isinstance(fig, str):
            raw_svg = (
                f'<g id="{u}_str_rider" transform="translate(-116 -198) scale(0.21) translate(-540 -460)">'
                f'{fig}'
                f'</g>'
            )
        else:
            is_multi = type(fig).__name__ == "MultiHead"
            rider_scale = 0.19 if is_multi else 0.21
            rider_y = -194.0 if is_multi else -198.0
            fig.place(-116.0, rider_y, rider_scale, False)
            raw_svg = fig.svg()
        raw_svg = raw_svg.replace('filter="url(#crayon)"', "")
        return raw_svg
    except Exception:
        return (
            f'<g id="{u}_fallback_rider" transform="translate(-116 -136) scale(1.15)">'
            f'<path d="M -18 -58 L 18 -58 L 16 -6 L -16 -6 Z" fill="{_SAFFRON}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="0" cy="-74" r="15" fill="{_TAN_BASE}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<path d="M -14 -84 L -8 -108 L 0 -118 L 8 -108 L 14 -84 Z" '
            f'fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="2.5"/>'
            f'<path d="M 16 -96 Q 42 -58 16 -20" fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="4.2"/>'
            f'</g>'
        )


def _crayon_grain_overlay_svg(w: int, h: int, t: float, intensity: float, uid: str) -> str:
    """Warm Shin-chan crayon paper grain texture overlay with uid-prefixed defs."""
    t = _finite_float(t, 0.0)
    intensity = _finite_float(intensity, 0.18)
    if intensity <= 0.0:
        return ""
    u = _safe_uid(uid, "grn")
    try:
        import anime_fx_crayon_grain  # type: ignore

        return anime_fx_crayon_grain.crayon_paper_grain_overlay(
            w=w, h=h, t=t, intensity=intensity, tone="parchment", seed=5, uid=u
        )
    except Exception:
        op = min(0.35, max(0.04, intensity * 0.75))
        return (
            f'<g id="{u}_paper_grain" opacity="{_fmt(op)}">'
            f'<defs>'
            f'<filter id="{u}_grain_flt">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="3" seed="5"/>'
            f'<feColorMatrix type="matrix" values='
            f'"0.88 0 0 0 0.08  0 0.80 0 0 0.06  0 0 0.65 0 0.04  0 0 0 0.35 0"/>'
            f'</filter>'
            f'</defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="{_AGED_PARCHMENT}" filter="url(#{u}_grain_flt)"/>'
            f'</g>'
        )


# ---------------------------------------------------------------------------
# Public API 3: render_epic_chariot_battle_scene
# ---------------------------------------------------------------------------

def render_epic_chariot_battle_scene(
    w: int = 1080,
    h: int = 1400,
    t: float = 0.5,
    left_faction: str = "pandava_gold",
    right_faction: str = "kaurava_crimson",
    left_rider_canon: Optional[str] = "rama",
    right_rider_canon: Optional[str] = "ravana",
    include_crowds: bool = True,
    crayon_grain: float = 0.18,
    uid: str = "ecb",
    view: str = "side",
    crowd_config: Optional[Any] = None,
    left_crowd_config: Optional[Any] = None,
    right_crowd_config: Optional[Any] = None,
    **crowd_kwargs: Any,
) -> str:
    """
    Render a full standalone <svg> Kurukshetra / Lanka epic chariot battle scene:
    warm golden-hour war sky, opposing far & mid 2.5D Chaturanga army crowds
    (fully customisable via crowd_config / left_crowd_config / right_crowd_config / kwargs),
    twin charging 4-horse war chariots facing each other with optional canon hero riders,
    kicking dust, clash energy, and crayon paper grain.
    """
    canon_view = _normalize_chariot_view(view)
    if canon_view in ("aerial_34", "bird_eye", "high_angle_40", "birdseye_60"):
        return aerial_battlefield_frame(
            w=w,
            h=h,
            t=t,
            view=canon_view,
            left_faction=left_faction,
            right_faction=right_faction,
            include_crowds=include_crowds,
            arrow_volleys=True,
            dust_intensity=0.85,
            crayon_grain=crayon_grain,
            uid=uid,
            crowd_config=crowd_config,
            left_crowd_config=left_crowd_config,
            right_crowd_config=right_crowd_config,
            **crowd_kwargs,
        )
    w = max(64, int(round(_finite_float(w, 1080.0))))
    h = max(64, int(round(_finite_float(h, 1400.0))))
    t = _finite_float(t, 0.5)
    crayon_grain = max(0.0, min(1.0, _finite_float(crayon_grain, 0.18)))
    u = _safe_uid(uid, "ecb")
    l_fac_canon = _CHARIOT_FACTION_ALIASES.get(left_faction, left_faction)
    r_fac_canon = _CHARIOT_FACTION_ALIASES.get(right_faction, right_faction)
    l_fac = l_fac_canon if l_fac_canon in _CHARIOT_THEMES else "pandava_gold"
    r_fac = r_fac_canon if r_fac_canon in _CHARIOT_THEMES else "kaurava_crimson"
    l_army = _FACTION_TO_ARMY.get(left_faction, _FACTION_TO_ARMY.get(l_fac, "pandava"))
    r_army = _FACTION_TO_ARMY.get(right_faction, _FACTION_TO_ARMY.get(r_fac, "kshatriya"))

    l_cfg = _resolve_crowd_config(
        crowd_config=(left_crowd_config if left_crowd_config is not None else crowd_config),
        faction=l_army,
        **crowd_kwargs,
    )
    r_cfg = _resolve_crowd_config(
        crowd_config=(right_crowd_config if right_crowd_config is not None else crowd_config),
        faction=r_army,
        **crowd_kwargs,
    )

    horizon_y = 0.58
    hy = h * horizon_y

    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{u}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SUTALA_PLUM}"/>'
        f'<stop offset="28%" stop-color="{_DUSK_CORAL}"/>'
        f'<stop offset="68%" stop-color="{_MORNING_PEACH}"/>'
        f'<stop offset="100%" stop-color="{_WARM_CREAM}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun" cx="50%" cy="46%" r="36%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.95"/>'
        f'<stop offset="35%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.65"/>'
        f'<stop offset="100%" stop-color="{_DUSK_CORAL}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_ground" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="38%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</linearGradient>'
        f'<clipPath id="{u}_left_half"><rect x="0" y="0" width="{_fmt(w * 0.48)}" height="{h}"/></clipPath>'
        f'<clipPath id="{u}_right_half"><rect x="{_fmt(w * 0.52)}" y="0" width="{_fmt(w * 0.48)}" height="{h}"/></clipPath>'
        f'</defs>'
    )

    t_w = t % 1.0
    cloud_drift = math.sin(t_w * 2.0 * math.pi) * 18.0
    ridge_shift = math.sin(t_w * 2.0 * math.pi) * 7.0
    sky_layer = (
        f'<rect x="0" y="0" width="{w}" height="{_fmt(hy + 40)}" fill="url(#{u}_sky)"/>'
        f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.34)}" r="{_fmt(min(w, h) * 0.32)}" fill="url(#{u}_sun)"/>'
        f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.34)}" r="{_fmt(min(w, h) * 0.085)}" fill="{_SOLAR_HALO}" opacity="0.88"/>'
        f'<g transform="translate({_fmt(cloud_drift)} 0)" opacity="0.58">'
        f'<ellipse cx="{_fmt(w * 0.18)}" cy="{_fmt(h * 0.16)}" rx="{_fmt(w * 0.18)}" ry="{_fmt(h * 0.032)}" fill="{_MORNING_PEACH}"/>'
        f'<ellipse cx="{_fmt(w * 0.82)}" cy="{_fmt(h * 0.20)}" rx="{_fmt(w * 0.20)}" ry="{_fmt(h * 0.036)}" fill="{_SUTALA_EMBER}"/>'
        f'<ellipse cx="{_fmt(w * 0.52)}" cy="{_fmt(h * 0.12)}" rx="{_fmt(w * 0.24)}" ry="{_fmt(h * 0.025)}" fill="{_AGED_PARCHMENT}"/>'
        f'</g>'
        f'<g transform="translate({_fmt(ridge_shift)} 0)">'
        f'<path d="M -24 {_fmt(hy)} Q {_fmt(w * 0.22)} {_fmt(hy - h * 0.085)} {_fmt(w * 0.46)} {_fmt(hy - h * 0.02)} '
        f'Q {_fmt(w * 0.74)} {_fmt(hy - h * 0.095)} {w + 24} {_fmt(hy - h * 0.01)} L {w + 24} {_fmt(hy + 20)} L -24 {_fmt(hy + 20)} Z" '
        f'fill="{_PLUM_SHADOW}" opacity="0.44"/>'
        f'</g>'
    )

    # Upgraded distant background army horizon (bristling spear forest, dhwaja pennants, caparisoned elephants)
    sil_parts: List[str] = []
    if include_crowds:
        sil_base_y = hy + h * 0.016
        n_spears = 36
        for si in range(n_spears):
            frac = (si + 0.5) / n_spears
            if 0.44 < frac < 0.56:
                continue
            is_left_army = frac < 0.5
            march_shift = (t_w * 14.0) * (1.0 if is_left_army else -1.0)
            sx = frac * w + march_shift * 0.35
            sh = h * (0.044 + _hash01(si * 23 + 7) * 0.030)
            sway = math.sin(t_w * 2.0 * math.pi * 2.0 + si * 0.7) * 2.4
            sil_col = _INK_SCENERY if is_left_army else _PLUM_SHADOW
            sil_parts.append(
                f'<path d="M {_fmt(sx - w * 0.011)} {_fmt(sil_base_y)} '
                f'Q {_fmt(sx)} {_fmt(sil_base_y - sh * 0.52)} {_fmt(sx + w * 0.011)} {_fmt(sil_base_y)} Z" '
                f'fill="{sil_col}" opacity="0.44"/>'
                f'<line x1="{_fmt(sx)}" y1="{_fmt(sil_base_y)}" x2="{_fmt(sx + sway)}" y2="{_fmt(sil_base_y - sh * 1.52)}" '
                f'stroke="{sil_col}" stroke-width="{_fmt(max(1.0, w * 0.0020))}" opacity="0.48"/>'
            )
            if si % 4 == 1:
                fdir = -1.0 if is_left_army else 1.0
                fcol = (l_cfg.banner_color or _SAFFRON) if is_left_army else (r_cfg.banner_color or _KUMKUM)
                fy = sil_base_y - sh * 1.48
                fw = w * 0.026
                sil_parts.append(
                    f'<path d="M {_fmt(sx + sway)} {_fmt(fy)} '
                    f'Q {_fmt(sx + sway + fdir * fw * 0.5)} {_fmt(fy + 3.0 + sway)} '
                    f'{_fmt(sx + sway + fdir * fw)} {_fmt(fy + 4.5 - sway * 0.6)} '
                    f'L {_fmt(sx + sway)} {_fmt(fy + 10.0)} Z" fill="{fcol}" opacity="0.58"/>'
                )
        # Detailed distant war-elephant silhouettes with howdah turrets on both flanks
        for ex_frac, efdir, ecfg in ((0.10, 1, l_cfg), (0.90, -1, r_cfg)):
            ex = ex_frac * w + (t_w * 8.0 * efdir)
            esc = min(w / 1080.0, h / 720.0) * 0.44
            sil_parts.append(_draw_war_elephant_side(ex, sil_base_y + 4.0, esc, ecfg, "far", efdir, t, 7))
    distant_army_silhouettes = f'<g id="{u}_distant_army_silhouettes">{"".join(sil_parts)}</g>'

    # Battlefield ground with actively scrolling crayon wheel-ruts, pebbles & speed streaks
    scroll_px = (t_w * 280.0) % 72.0
    rut_dash_left = scroll_px
    rut_dash_right = (72.0 - scroll_px) % 72.0
    speed_lines: List[str] = []
    for li in range(8):
        lfrac = (li / 8.0 + t_w * 2.2) % 1.0
        ly = hy + (h - hy) * (0.28 + (li % 4) * 0.17)
        llen = w * (0.045 + (li % 3) * 0.022)
        op_l = math.sin(lfrac * math.pi) * 0.36
        lx_left = w * 0.46 - lfrac * (w * 0.44)
        lx_right = w * 0.54 + lfrac * (w * 0.44)
        col_l = _AGED_PARCHMENT if li % 2 == 0 else _DARK_WOOD
        speed_lines.append(
            f'<line x1="{_fmt(lx_left)}" y1="{_fmt(ly)}" x2="{_fmt(lx_left - llen)}" y2="{_fmt(ly)}" '
            f'stroke="{col_l}" stroke-width="{_fmt(max(1.2, h * 0.0045))}" stroke-linecap="round" opacity="{_fmt(op_l)}"/>'
            f'<line x1="{_fmt(lx_right)}" y1="{_fmt(ly + 3)}" x2="{_fmt(lx_right + llen)}" y2="{_fmt(ly + 3)}" '
            f'stroke="{col_l}" stroke-width="{_fmt(max(1.2, h * 0.0045))}" stroke-linecap="round" opacity="{_fmt(op_l)}"/>'
        )
    pebbles: List[str] = []
    for pi in range(10):
        pfrac = (pi / 10.0 + t_w * 1.8) % 1.0
        py = hy + (h - hy) * (0.58 + (pi % 3) * 0.13)
        pr = max(1.6, min(w, h) * (0.0045 + (pi % 2) * 0.0025))
        px_l = w * 0.48 - pfrac * (w * 0.46)
        px_r = w * 0.52 + pfrac * (w * 0.46)
        pcol = _DARK_WOOD if pi % 2 == 0 else _FIBER_OCHRE
        pebbles.append(
            f'<ellipse cx="{_fmt(px_l)}" cy="{_fmt(py)}" rx="{_fmt(pr * 1.6)}" ry="{_fmt(pr * 0.7)}" fill="{pcol}" opacity="0.45"/>'
            f'<ellipse cx="{_fmt(px_r)}" cy="{_fmt(py + 2)}" rx="{_fmt(pr * 1.6)}" ry="{_fmt(pr * 0.7)}" fill="{pcol}" opacity="0.45"/>'
        )

    ground_layer = (
        f'<rect x="0" y="{_fmt(hy)}" width="{w}" height="{_fmt(h - hy)}" fill="url(#{u}_ground)"/>'
        f'{distant_army_silhouettes}'
        f'<line x1="0" y1="{_fmt(h * 0.83)}" x2="{_fmt(w * 0.5)}" y2="{_fmt(h * 0.82)}" '
        f'stroke="{_DARK_WOOD}" stroke-width="4" opacity="0.34" stroke-dasharray="22 14" stroke-dashoffset="{_fmt(-rut_dash_left)}"/>'
        f'<line x1="{_fmt(w * 0.5)}" y1="{_fmt(h * 0.82)}" x2="{w}" y2="{_fmt(h * 0.83)}" '
        f'stroke="{_DARK_WOOD}" stroke-width="4" opacity="0.34" stroke-dasharray="22 14" stroke-dashoffset="{_fmt(rut_dash_right)}"/>'
        f'<line x1="0" y1="{_fmt(h * 0.89)}" x2="{_fmt(w * 0.5)}" y2="{_fmt(h * 0.88)}" '
        f'stroke="{_AGED_PARCHMENT}" stroke-width="3" opacity="0.32" stroke-dasharray="18 12" stroke-dashoffset="{_fmt(-rut_dash_left * 1.0)}"/>'
        f'<line x1="{_fmt(w * 0.5)}" y1="{_fmt(h * 0.88)}" x2="{w}" y2="{_fmt(h * 0.89)}" '
        f'stroke="{_AGED_PARCHMENT}" stroke-width="3" opacity="0.32" stroke-dasharray="18 12" stroke-dashoffset="{_fmt(rut_dash_right * 1.0)}"/>'
        f'{"".join(speed_lines)}'
        f'{"".join(pebbles)}'
    )

    # Opposing layered 2.5D Chaturanga army crowds
    crowds_svg = ""
    if include_crowds:
        half_w = max(1, int(w * 0.44))
        right_off = int(w * 0.56)
        army_w = max(64, half_w)
        far_l_cfg = _resolve_crowd_config(crowd_config=l_cfg, arrow_volley=False, chariot_ratio=0.0)
        far_r_cfg = _resolve_crowd_config(crowd_config=r_cfg, arrow_volley=False, chariot_ratio=0.0)
        mid_l_cfg = _resolve_crowd_config(crowd_config=l_cfg, arrow_volley=False, chariot_ratio=0.0)
        mid_r_cfg = _resolve_crowd_config(crowd_config=r_cfg, arrow_volley=False, chariot_ratio=0.0)
        far_left = draw_army_crowd_layer(
            w=army_w, h=h, t=t, faction=l_army, depth="far", density=8, facing=1,
            horizon_y=horizon_y + 0.03, uid=f"{u}_fl", crowd_config=far_l_cfg,
        )
        far_right = draw_army_crowd_layer(
            w=army_w, h=h, t=t + 0.25, faction=r_army, depth="far", density=8, facing=-1,
            horizon_y=horizon_y + 0.03, uid=f"{u}_fr", crowd_config=far_r_cfg,
        )
        mid_left = draw_army_crowd_layer(
            w=army_w, h=h, t=t, faction=l_army, depth="mid", density=6, facing=1,
            horizon_y=horizon_y + 0.035, uid=f"{u}_ml", exclude_center_ratio=0.44, crowd_config=mid_l_cfg,
        )
        mid_right = draw_army_crowd_layer(
            w=army_w, h=h, t=t + 0.18, faction=r_army, depth="mid", density=6, facing=-1,
            horizon_y=horizon_y + 0.035, uid=f"{u}_mr", exclude_center_ratio=0.44, crowd_config=mid_r_cfg,
        )
        if w < 146:
            sx = half_w / float(army_w)
            left_xform = f' transform="scale({_fmt(sx)} 1)"'
            right_xform = f' transform="translate({right_off} 0) scale({_fmt(sx)} 1)"'
        else:
            left_xform = ""
            right_xform = f' transform="translate({right_off} 0)"'
        crowds_svg = (
            f'<g clip-path="url(#{u}_left_half)"><g{left_xform}>{far_left}</g></g>'
            f'<g clip-path="url(#{u}_right_half)"><g{right_xform}>{far_right}</g></g>'
            f'<g clip-path="url(#{u}_left_half)"><g{left_xform}>{mid_left}</g></g>'
            f'<g clip-path="url(#{u}_right_half)"><g{right_xform}>{mid_right}</g></g>'
        )

    left_rider_svg = _resolve_canon_rider_svg(left_rider_canon, uid=f"{u}_lrdr", facing=1)
    right_rider_svg = _resolve_canon_rider_svg(right_rider_canon, uid=f"{u}_rrdr", facing=-1)

    edge_margin = max(6.0, w * 0.015)
    left_cx_start = w * 0.215
    left_cx_peak = w * 0.305
    charge_ease = 1.0 - (1.0 - min(1.0, t_w * 1.0)) ** 2.2
    charge_surge = math.sin(t_w * 2.0 * math.pi * 2.0) * (w * 0.006)
    left_cx = left_cx_start + (left_cx_peak - left_cx_start) * charge_ease + charge_surge
    right_cx = w - left_cx

    max_flag_scale = max(0.05, (left_cx_start - edge_margin) / 356.0)
    chariot_scale = min(min(w / 1080.0, h / 760.0) * 0.72, max_flag_scale)
    chariot_y = h * 0.885

    if t_w < 0.16:
        bow_draw_val = 0.35 + (t_w / 0.16) * 0.65
    elif t_w < 0.32:
        bow_draw_val = max(0.15, 1.0 - (t_w - 0.16) / 0.16 * 0.85)
    elif t_w > 0.80:
        bow_draw_val = 0.15 + ((t_w - 0.80) / 0.20) * 0.65
    else:
        bow_draw_val = 0.20

    left_t = t
    right_t = (t + 0.35) % 1.0

    left_chariot = draw_war_chariot_ratha(
        cx=left_cx, cy=chariot_y, t=left_t, scale=chariot_scale, faction=l_fac,
        horses=4, facing=1, rider_svg=left_rider_svg, dust=True, uid=f"{u}_lch",
        show_archer_bow=True, bow_draw=bow_draw_val, arrow_color=_DIVINE_AMBER,
    )
    right_chariot = draw_war_chariot_ratha(
        cx=right_cx, cy=chariot_y, t=right_t, scale=chariot_scale, faction=r_fac,
        horses=4, facing=-1, rider_svg=right_rider_svg, dust=True, uid=f"{u}_rch",
        show_archer_bow=True, bow_draw=bow_draw_val, arrow_color=_EMBER_VERM,
    )

    lx0, ly0 = compute_chariot_bow_anchor(left_cx, chariot_y, left_t, chariot_scale, facing=1)
    rx0, ry0 = compute_chariot_bow_anchor(right_cx, chariot_y, right_t, chariot_scale, facing=-1)
    clash_x = w * 0.50
    clash_y = min(ly0, ry0) - h * 0.105
    clash_sc = min(w, h) / 720.0
    l_ctrl_x = (lx0 + clash_x) * 0.50
    l_ctrl_y = min(ly0, clash_y) - h * 0.075
    r_ctrl_x = (rx0 + clash_x) * 0.50
    r_ctrl_y = min(ry0, clash_y) - h * 0.075

    def _qbez(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], s: float) -> Tuple[float, float]:
        inv = 1.0 - s
        return (
            inv * inv * p0[0] + 2.0 * inv * s * p1[0] + s * s * p2[0],
            inv * inv * p0[1] + 2.0 * inv * s * p1[1] + s * s * p2[1],
        )

    def _qbez_tan(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], s: float) -> float:
        dx = 2.0 * (1.0 - s) * (p1[0] - p0[0]) + 2.0 * s * (p2[0] - p1[0])
        dy = 2.0 * (1.0 - s) * (p1[1] - p0[1]) + 2.0 * s * (p2[1] - p1[1])
        return math.degrees(math.atan2(dy, dx))

    def _arrow_flight_svg(
        p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float],
        s_head: float, trail_len: float, core_col: str, glow_col: str,
    ) -> str:
        s_head = max(0.02, min(1.0, s_head))
        s_tail = max(0.0, s_head - trail_len)
        pts: List[str] = []
        steps = 10
        for k in range(steps + 1):
            sk = s_tail + (s_head - s_tail) * (k / steps)
            px, py = _qbez(p0, p1, p2, sk)
            pts.append(f"{_fmt(px)},{_fmt(py)}")
        hx, hy_p = _qbez(p0, p1, p2, s_head)
        ang = _qbez_tan(p0, p1, p2, s_head)
        shaft_len = 26.0 * clash_sc
        return (
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{glow_col}" '
            f'stroke-width="{_fmt(max(1.4, 7.5 * clash_sc))}" stroke-linecap="round" opacity="0.34"/>'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{core_col}" '
            f'stroke-width="{_fmt(max(0.9, 3.6 * clash_sc))}" stroke-linecap="round" opacity="0.90"/>'
            f'<g transform="translate({_fmt(hx)} {_fmt(hy_p)}) rotate({_fmt(ang)})">'
            f'<line x1="{_fmt(-shaft_len)}" y1="0" x2="2" y2="0" stroke="{_INK}" '
            f'stroke-width="{_fmt(max(1.0, 4.2 * clash_sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(-shaft_len)}" y1="0" x2="2" y2="0" stroke="{_SOLAR_HALO}" '
            f'stroke-width="{_fmt(max(0.7, 2.2 * clash_sc))}" stroke-linecap="round"/>'
            f'<polygon points="0,{_fmt(-5.2 * clash_sc)} {_fmt(12.0 * clash_sc)},0 0,{_fmt(5.2 * clash_sc)}" '
            f'fill="{core_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.5 * clash_sc))}"/>'
            f'<path d="M {_fmt(-shaft_len)} 0 L {_fmt(-shaft_len - 8.0 * clash_sc)} {_fmt(-5.5 * clash_sc)} '
            f'M {_fmt(-shaft_len)} 0 L {_fmt(-shaft_len - 8.0 * clash_sc)} {_fmt(5.5 * clash_sc)}" '
            f'stroke="{glow_col}" stroke-width="{_fmt(max(0.7, 2.2 * clash_sc))}" stroke-linecap="round"/>'
            f'</g>'
        )

    clash_parts: List[str] = []
    if t_w < 0.16:
        ch_prog = t_w / 0.16
        r_ch = (6.0 + ch_prog * 12.0) * clash_sc
        for bx_c, by_c, c_col in ((lx0, ly0, _DIVINE_AMBER), (rx0, ry0, _EMBER_VERM)):
            clash_parts.append(
                f'<circle cx="{_fmt(bx_c)}" cy="{_fmt(by_c)}" r="{_fmt(r_ch * 2.0)}" fill="{c_col}" opacity="{_fmt(0.22 + ch_prog * 0.28)}"/>'
                f'<circle cx="{_fmt(bx_c)}" cy="{_fmt(by_c)}" r="{_fmt(r_ch * 0.65)}" fill="{_SOLAR_HALO}" opacity="{_fmt(0.55 + ch_prog * 0.35)}"/>'
            )
    elif t_w < 0.50:
        flight_p = (t_w - 0.14) / 0.36
        s_pos = 1.0 - (1.0 - min(1.0, flight_p)) ** 1.45
        clash_parts.append(_arrow_flight_svg((lx0, ly0), (l_ctrl_x, l_ctrl_y), (clash_x, clash_y), s_pos, 0.55, _DIVINE_AMBER, _EMBER_ORANGE))
        clash_parts.append(_arrow_flight_svg((rx0, ry0), (r_ctrl_x, r_ctrl_y), (clash_x, clash_y), s_pos, 0.55, _EMBER_VERM, _VERMILION))
    elif t_w < 0.82:
        imp_p = (t_w - 0.50) / 0.32
        fade_trail = max(0.25, 1.0 - imp_p * 0.65)
        clash_parts.append(
            f'<g opacity="{_fmt(fade_trail)}">'
            f'{_arrow_flight_svg((lx0, ly0), (l_ctrl_x, l_ctrl_y), (clash_x, clash_y), 0.98, 0.98, _DIVINE_AMBER, _EMBER_ORANGE)}'
            f'{_arrow_flight_svg((rx0, ry0), (r_ctrl_x, r_ctrl_y), (clash_x, clash_y), 0.98, 0.98, _EMBER_VERM, _VERMILION)}'
            f'</g>'
        )
        burst_scale = math.sin(min(1.0, imp_p * 1.0) * math.pi * 0.72 + 0.25)
        ring_r = (16.0 + imp_p * 54.0) * clash_sc
        ring_op = max(0.0, (1.0 - imp_p) * 0.78)
        clash_parts.append(
            f'<circle cx="{_fmt(clash_x)}" cy="{_fmt(clash_y)}" r="{_fmt(ring_r)}" '
            f'fill="none" stroke="{_EMBER_ORANGE}" stroke-width="{_fmt(max(1.0, 4.2 * clash_sc * (1.0 - imp_p * 0.5)))}" '
            f'stroke-dasharray="14 8" opacity="{_fmt(ring_op)}"/>'
        )
        for i in range(12):
            ang = math.radians(i * 30.0 + imp_p * 42.0)
            r_in = (10.0 + imp_p * 10.0) * clash_sc
            r_out = (28.0 + (i % 2) * 20.0 + imp_p * 28.0) * clash_sc * burst_scale
            ray_col = _DIVINE_AMBER if i % 2 == 0 else _EMBER_VERM
            clash_parts.append(
                f'<line x1="{_fmt(clash_x + r_in * math.cos(ang))}" y1="{_fmt(clash_y + r_in * math.sin(ang))}" '
                f'x2="{_fmt(clash_x + r_out * math.cos(ang))}" y2="{_fmt(clash_y + r_out * math.sin(ang))}" '
                f'stroke="{ray_col}" stroke-width="{_fmt(max(0.8, 3.6 * clash_sc))}" stroke-linecap="round" '
                f'opacity="{_fmt(max(0.25, 0.92 - imp_p * 0.45))}"/>'
            )
            er = (22.0 + imp_p * 62.0 + (i % 3) * 10.0) * clash_sc
            ex_s = clash_x + er * math.cos(ang + 0.18)
            ey_s = clash_y + er * math.sin(ang + 0.18) + (imp_p * imp_p) * 22.0 * clash_sc
            clash_parts.append(
                f'<circle cx="{_fmt(ex_s)}" cy="{_fmt(ey_s)}" r="{_fmt(max(1.2, (3.8 - imp_p * 1.8) * clash_sc))}" '
                f'fill="{_SOLAR_HALO if i % 2 == 0 else _EMBER_ORANGE}" opacity="{_fmt(max(0.15, 0.90 - imp_p * 0.65))}"/>'
            )
        core_r = (20.0 * burst_scale) * clash_sc
        clash_parts.append(
            f'<circle cx="{_fmt(clash_x)}" cy="{_fmt(clash_y)}" r="{_fmt(core_r * 1.45)}" fill="{_DIVINE_AMBER}" opacity="0.48"/>'
            f'<circle cx="{_fmt(clash_x)}" cy="{_fmt(clash_y)}" r="{_fmt(core_r)}" '
            f'fill="{_SOLAR_HALO}" stroke="{_EMBER_ORANGE}" stroke-width="{_fmt(max(0.8, 3.0 * clash_sc))}" opacity="0.94"/>'
        )
    else:
        sc_p = (t_w - 0.82) / 0.18
        for i in range(10):
            ang = math.radians(i * 36.0 + 18.0)
            er = (56.0 + sc_p * 44.0 + (i % 3) * 12.0) * clash_sc
            ex_s = clash_x + er * math.cos(ang)
            ey_s = clash_y + er * math.sin(ang) + (0.4 + sc_p) * 28.0 * clash_sc
            clash_parts.append(
                f'<circle cx="{_fmt(ex_s)}" cy="{_fmt(ey_s)}" r="{_fmt(max(1.0, (3.2 - sc_p * 1.8) * clash_sc))}" '
                f'fill="{_DIVINE_AMBER if i % 2 == 0 else _EMBER_VERM}" opacity="{_fmt(max(0.08, (1.0 - sc_p) * 0.72))}"/>'
            )
        r_re = (4.0 + sc_p * 8.0) * clash_sc
        for bx_c, by_c, c_col in ((lx0, ly0, _DIVINE_AMBER), (rx0, ry0, _EMBER_VERM)):
            clash_parts.append(
                f'<circle cx="{_fmt(bx_c)}" cy="{_fmt(by_c)}" r="{_fmt(r_re)}" fill="{c_col}" opacity="{_fmt(0.28 + sc_p * 0.35)}"/>'
            )

    clash_fx = f'<g id="{u}_clash_fx">{"".join(clash_parts)}</g>'
    grain_svg = _crayon_grain_overlay_svg(w, h, t, crayon_grain, uid=f"{u}_grn")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'{defs_svg}'
        f'{sky_layer}'
        f'{ground_layer}'
        f'{crowds_svg}'
        f'{left_chariot}'
        f'{right_chariot}'
        f'{clash_fx}'
        f'{grain_svg}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# Public API 3b: aerial_battlefield_frame (Aerial-3/4 & Bird's-Eye Overviews)
# ---------------------------------------------------------------------------

def _draw_aerial_formation_unit(
    ux: float,
    uy: float,
    sc: float,
    facing: int,
    cloth_col: str,
    accent_col: str,
    t: float,
    seed: int,
    is_bird_eye: bool,
    unit_role: str = "infantry",
) -> str:
    """Stylized warm-crayon aerial warrior/archer unit (shield/bow, helm/shoulders, spear)."""
    march = math.sin(t * 2.0 * math.pi * 2.0 + seed * 0.65) * 1.8 * sc
    sway = math.cos(t * 2.0 * math.pi * 2.0 + seed * 0.9) * 1.4 * sc
    f = 1.0 if facing >= 0 else -1.0
    if is_bird_eye:
        weap = (
            f'<path d="M {_fmt(6.0 * sc * f)} {_fmt(-5.8 * sc)} Q {_fmt(13.5 * sc * f)} 0 {_fmt(6.0 * sc * f)} {_fmt(5.8 * sc)}" '
            f'fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="{_fmt(max(0.9, 1.8 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(2.5 * sc * f)}" y1="0" x2="{_fmt(15.5 * sc * f)}" y2="0" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}"/>'
            if unit_role == "archer" else
            f'<line x1="{_fmt(-4.0 * sc * f)}" y1="{_fmt(2.5 * sc)}" '
            f'x2="{_fmt(15.5 * sc * f)}" y2="{_fmt(2.5 * sc + sway * 0.4)}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(0.9, 1.8 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(-3.0 * sc * f)}" y1="{_fmt(2.5 * sc)}" '
            f'x2="{_fmt(13.5 * sc * f)}" y2="{_fmt(2.5 * sc + sway * 0.4)}" '
            f'stroke="{_GOLD_GLINT}" stroke-width="{_fmt(max(0.6, 0.9 * sc))}" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(3.8 * sc * f)}" cy="{_fmt(-3.8 * sc)}" r="{_fmt(4.6 * sc)}" '
            f'fill="{accent_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.2 * sc))}"/>'
        )
        return (
            f'<g transform="translate({_fmt(ux + march * f)} {_fmt(uy)})">'
            f'<ellipse cx="{_fmt(1.8 * sc)}" cy="{_fmt(2.4 * sc)}" rx="{_fmt(5.5 * sc)}" ry="{_fmt(4.4 * sc)}" fill="{_SHADOW_AMBIENT}" opacity="0.22"/>'
            f'{weap}'
            f'<ellipse cx="0" cy="0" rx="{_fmt(4.6 * sc)}" ry="{_fmt(6.0 * sc)}" fill="{cloth_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}"/>'
            f'<circle cx="{_fmt(0.8 * sc * f)}" cy="0" r="{_fmt(3.2 * sc)}" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.1 * sc))}"/>'
            f'</g>'
        )
    weap_34 = (
        f'<path d="M {_fmt(4.5 * sc * f)} {_fmt(-13.0 * sc)} Q {_fmt(12.0 * sc * f)} {_fmt(-6.0 * sc)} {_fmt(4.5 * sc * f)} {_fmt(1.0 * sc)}" '
        f'fill="none" stroke="{_GOLD_TEMPLE}" stroke-width="{_fmt(max(0.9, 1.8 * sc))}"/>'
        f'<line x1="{_fmt(3.0 * sc * f)}" y1="{_fmt(-6.0 * sc)}" x2="{_fmt(15.0 * sc * f)}" y2="{_fmt(-11.0 * sc)}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}"/>'
        if unit_role == "archer" else
        f'<line x1="{_fmt(3.5 * sc * f)}" y1="{_fmt(1.0 * sc)}" x2="{_fmt((8.5 + sway) * sc * f)}" y2="{_fmt(-20.0 * sc)}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.7 * sc))}" stroke-linecap="round"/>'
        f'<polygon points="{_fmt((8.5 + sway) * sc * f)},{_fmt(-23.0 * sc)} '
        f'{_fmt((6.6 + sway) * sc * f)},{_fmt(-18.0 * sc)} {_fmt((10.4 + sway) * sc * f)},{_fmt(-18.0 * sc)}" fill="{_GOLD_GLINT}"/>'
        f'<ellipse cx="{_fmt(3.8 * sc * f)}" cy="{_fmt(-3.2 * sc)}" rx="{_fmt(3.4 * sc)}" ry="{_fmt(4.6 * sc)}" '
        f'fill="{accent_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.1 * sc))}"/>'
    )
    return (
        f'<g transform="translate({_fmt(ux + march * f)} {_fmt(uy)})">'
        f'<ellipse cx="0" cy="{_fmt(3.0 * sc)}" rx="{_fmt(5.8 * sc)}" ry="{_fmt(2.5 * sc)}" fill="{_SHADOW_AMBIENT}" opacity="0.26"/>'
        f'{weap_34}'
        f'<path d="M {_fmt(-4.4 * sc)} {_fmt(2.0 * sc)} L {_fmt(-3.5 * sc)} {_fmt(-8.8 * sc)} '
        f'L {_fmt(3.5 * sc)} {_fmt(-8.8 * sc)} L {_fmt(4.4 * sc)} {_fmt(2.0 * sc)} Z" '
        f'fill="{cloth_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="{_fmt(-11.4 * sc)}" r="{_fmt(3.3 * sc)}" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.1 * sc))}"/>'
        f'</g>'
    )


def _draw_aerial_war_elephant(
    ex: float,
    ey: float,
    sc: float,
    facing: int,
    theme: Dict[str, str],
    t: float,
    is_bird_eye: bool,
    cfg: Optional[CrowdConfig] = None,
) -> str:
    """Upgraded warm-crayon aerial war elephant (Gaja) with caparison, nettipattam, royal howdah & mahout."""
    f = 1.0 if facing >= 0 else -1.0
    sway = math.sin(t * 2.0 * math.pi * 1.5) * 1.8 * sc
    cloth_main = (cfg.primary_color if (cfg and cfg.primary_color) else theme["cloth_main"])
    cloth_acc = (cfg.secondary_color if (cfg and cfg.secondary_color) else theme["cloth_acc"])
    if is_bird_eye:
        return _draw_birdseye_war_elephant_unit(ex, ey, sc * 1.05, facing, theme, t, seed=3, cfg=cfg)
    return (
        f'<g transform="translate({_fmt(ex)} {_fmt(ey + sway)}) scale({_fmt(sc * f)} {_fmt(sc)})">'
        f'<ellipse cx="2" cy="14" rx="30" ry="9.5" fill="{_SHADOW_AMBIENT}" opacity="0.26"/>'
        f'<path d="M -22 10 L -22 -8 C -20 -25 4 -27 18 -19 C 26 -14 31 -6 33 4 '
        f'C 36 12 40 10 42 3 L 39 14 C 33 18 25 12 22 4 L 18 14 L 8 14 L 8 4 L -10 4 L -10 14 Z" '
        f'fill="{_PLUM_SHADOW}" stroke="{_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M 24 -4 Q 32 -2 38 -6" fill="none" stroke="{_IVORY_HI}" stroke-width="2.8" stroke-linecap="round"/>'
        f'<polygon points="22,-18 29,-12 25,-6 19,-12" fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="1.0"/>'
        f'<path d="M -15 -21 L 11 -21 L 13 2 L -15 2 Z" fill="{cloth_main}" stroke="{theme["metal_hi"]}" stroke-width="1.9"/>'
        f'<rect x="-12" y="-33" width="21" height="14" rx="3" fill="{theme["wood_mid"]}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<rect x="-9" y="-30" width="15" height="9" rx="2" fill="{cloth_acc}" stroke="{theme["metal_hi"]}" stroke-width="1.1"/>'
        f'<path d="M -15 -33 Q -2 -43 12 -33 Z" fill="{theme["metal_hi"]}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="15" cy="-24" r="3.4" fill="{_TAN_BASE}" stroke="{_INK}" stroke-width="1.2"/>'
        f'</g>'
    )


def _draw_aerial_war_banner(
    bx: float,
    by: float,
    sc: float,
    facing: int,
    theme: Dict[str, str],
    t: float,
    seed: int,
    is_bird_eye: bool,
    emblem: str = "sun",
    wind: float = 1.0,
) -> str:
    """Fluttering faction war-dhwaja banner with heraldic emblem rising above aerial formations."""
    f = 1.0 if facing >= 0 else -1.0
    w_amp = max(0.15, _finite_float(wind, 1.0))
    w1 = math.sin(t * 2.0 * math.pi * 2.5 + seed * 1.1) * 5.0 * sc * w_amp
    w2 = math.sin(t * 2.0 * math.pi * 2.5 + seed * 1.1 - 1.0) * 8.5 * sc * w_amp
    flag_col = theme["flag_main"]
    emb_col = _SOLAR_HALO if flag_col in (_CRIMSON, _KUMKUM, _SUTALA_PLUM, _FOREST_LEAF) else _KUMKUM
    if is_bird_eye:
        tail_x = bx - f * 34.0 * sc
        mid_x = bx - f * 17.0 * sc
        emb_svg = _draw_banner_emblem_svg(bx - f * 12.0 * sc, by + w1 * 0.35, max(2.2, 3.6 * sc), emblem, emb_col, _INK)
        return (
            f'<g>'
            f'<path d="M {_fmt(bx)} {_fmt(by - 5.2 * sc)} '
            f'Q {_fmt(mid_x)} {_fmt(by - 4.0 * sc + w1)} {_fmt(tail_x)} {_fmt(by + w2)} '
            f'Q {_fmt(mid_x)} {_fmt(by + 6.2 * sc + w1 * 0.7)} {_fmt(bx)} {_fmt(by + 5.2 * sc)} Z" '
            f'fill="{flag_col}" stroke="{theme["flag_border"]}" stroke-width="{_fmt(max(0.9, 1.6 * sc))}" stroke-linejoin="round"/>'
            f'{emb_svg}'
            f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="{_fmt(3.2 * sc)}" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.2 * sc))}"/>'
            f'</g>'
        )
    top_y = by - 42.0 * sc
    mid_x = bx - f * 16.0 * sc
    tail_x = bx - f * 34.0 * sc
    emb_svg = _draw_banner_emblem_svg(bx - f * 12.5 * sc, top_y + 9.0 * sc + w1 * 0.35, max(2.4, 4.4 * sc), emblem, emb_col, _INK)
    return (
        f'<g>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx)}" y2="{_fmt(top_y)}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(1.2, 2.8 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(bx)}" y1="{_fmt(by)}" x2="{_fmt(bx)}" y2="{_fmt(top_y)}" '
        f'stroke="{theme["metal_hi"]}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(bx)} {_fmt(top_y + 2.0 * sc)} '
        f'Q {_fmt(mid_x)} {_fmt(top_y + 3.0 * sc + w1)} {_fmt(tail_x)} {_fmt(top_y + 9.0 * sc + w2)} '
        f'Q {_fmt(mid_x)} {_fmt(top_y + 15.5 * sc + w1 * 0.7)} {_fmt(bx)} {_fmt(top_y + 16.5 * sc)} Z" '
        f'fill="{flag_col}" stroke="{theme["flag_border"]}" stroke-width="{_fmt(max(0.8, 1.6 * sc))}" stroke-linejoin="round"/>'
        f'{emb_svg}'
        f'<circle cx="{_fmt(bx)}" cy="{_fmt(top_y)}" r="{_fmt(2.8 * sc)}" fill="{_GOLD_GLINT}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 1.1 * sc))}"/>'
        f'</g>'
    )


def aerial_battlefield_frame(
    w: int = 1280,
    h: int = 720,
    t: float = 0.5,
    view: str = "aerial_34",
    left_faction: str = "pandava_gold",
    right_faction: str = "kaurava_crimson",
    include_crowds: bool = True,
    arrow_volleys: bool = True,
    dust_intensity: float = 0.85,
    crayon_grain: float = 0.16,
    uid: str = "abf",
    crowd_config: Optional[Any] = None,
    left_crowd_config: Optional[Any] = None,
    right_crowd_config: Optional[Any] = None,
    **crowd_kwargs: Any,
) -> str:
    """
    Render a full standalone <svg> elevated Pushpaka-style Aerial-3/4, High-Angle 40 deg,
    or Bird's-Eye 60 deg epic Indian mythology battlefield overview with deeply
    customisable opposing Vyuha formations (charge, phalanx, wedge, crescent,
    chakravyuha, skirmish), Chaturanga unit mixes (infantry, archers, cavalry,
    caparisoned war elephants, 4-horse chariots), heraldic banners, warm dust clouds,
    and arcing golden & vermilion arrow volleys.
    """
    w = max(64, int(round(_finite_float(w, 1280.0))))
    h = max(64, int(round(_finite_float(h, 720.0))))
    t = _finite_float(t, 0.5)
    t_w = t % 1.0
    dust_intensity = max(0.0, min(1.0, _finite_float(dust_intensity, 0.85)))
    crayon_grain = max(0.0, min(1.0, _finite_float(crayon_grain, 0.16)))
    u = _safe_uid(uid, "abf")

    canon_view = _normalize_chariot_view(view)
    is_bird_eye = canon_view in ("bird_eye", "birdseye_60")
    chariot_view = canon_view if canon_view in ("high_angle_40", "birdseye_60") else ("bird_eye" if is_bird_eye else "aerial_34")
    pitch_deg = 60.0 if is_bird_eye else 40.0

    l_fac_canon = _CHARIOT_FACTION_ALIASES.get(left_faction, left_faction)
    r_fac_canon = _CHARIOT_FACTION_ALIASES.get(right_faction, right_faction)
    l_fac = l_fac_canon if l_fac_canon in _CHARIOT_THEMES else "pandava_gold"
    r_fac = r_fac_canon if r_fac_canon in _CHARIOT_THEMES else "kaurava_crimson"
    l_army = _FACTION_TO_ARMY.get(left_faction, _FACTION_TO_ARMY.get(l_fac, "pandava"))
    r_army = _FACTION_TO_ARMY.get(right_faction, _FACTION_TO_ARMY.get(r_fac, "kshatriya"))

    l_cfg = _resolve_crowd_config(
        crowd_config=(left_crowd_config if left_crowd_config is not None else crowd_config),
        faction=l_army,
        formation=(None if (left_crowd_config or crowd_config or "formation" in crowd_kwargs) else "crescent"),
        **crowd_kwargs,
    )
    r_cfg = _resolve_crowd_config(
        crowd_config=(right_crowd_config if right_crowd_config is not None else crowd_config),
        faction=r_army,
        formation=(None if (right_crowd_config or crowd_config or "formation" in crowd_kwargs) else "wedge"),
        **crowd_kwargs,
    )

    l_theme = dict(_CHARIOT_THEMES[l_fac])
    r_theme = dict(_CHARIOT_THEMES[r_fac])
    if l_cfg.primary_color:
        l_theme["cloth_main"] = l_cfg.primary_color
    if l_cfg.secondary_color:
        l_theme["cloth_acc"] = l_cfg.secondary_color
    if l_cfg.banner_color:
        l_theme["flag_main"] = l_cfg.banner_color
    if r_cfg.primary_color:
        r_theme["cloth_main"] = r_cfg.primary_color
    if r_cfg.secondary_color:
        r_theme["cloth_acc"] = r_cfg.secondary_color
    if r_cfg.banner_color:
        r_theme["flag_main"] = r_cfg.banner_color

    sc_global = min(w / 1280.0, h / 720.0)
    hy = h * (0.0 if is_bird_eye else 0.21)

    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{u}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SUTALA_PLUM}"/>'
        f'<stop offset="38%" stop-color="{_DUSK_CORAL}"/>'
        f'<stop offset="78%" stop-color="{_MORNING_PEACH}"/>'
        f'<stop offset="100%" stop-color="{_WARM_CREAM}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun" cx="50%" cy="16%" r="34%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.92"/>'
        f'<stop offset="42%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.54"/>'
        f'<stop offset="100%" stop-color="{_DUSK_CORAL}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_valley" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_MORNING_HAZE}"/>'
        f'<stop offset="22%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="68%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_be_plain" cx="50%" cy="50%" r="65%">'
        f'<stop offset="0%" stop-color="{_AGED_PARCHMENT}"/>'
        f'<stop offset="38%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="78%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_clash_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.72"/>'
        f'<stop offset="48%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{_EMBER_ORANGE}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    bg_parts: List[str] = []
    if is_bird_eye:
        bg_parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_be_plain)"/>')
        bg_parts.append(
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.50)}" rx="{_fmt(w * 0.42)}" ry="{_fmt(h * 0.36)}" '
            f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(max(1.2, 2.4 * sc_global))}" opacity="0.34"/>'
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.50)}" rx="{_fmt(w * 0.28)}" ry="{_fmt(h * 0.22)}" '
            f'fill="none" stroke="{_VELLUM_EDGE}" stroke-width="{_fmt(max(1.0, 2.0 * sc_global))}" stroke-dasharray="14 10" opacity="0.32"/>'
            f'<path d="M 0 {_fmt(h * 0.08)} Q {_fmt(w * 0.28)} {_fmt(h * 0.14)} {_fmt(w * 0.52)} {_fmt(h * 0.06)} '
            f'T {w} {_fmt(h * 0.11)}" fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(max(2.0, 6.0 * sc_global))}" opacity="0.22"/>'
            f'<path d="M 0 {_fmt(h * 0.92)} Q {_fmt(w * 0.34)} {_fmt(h * 0.85)} {_fmt(w * 0.64)} {_fmt(h * 0.93)} '
            f'T {w} {_fmt(h * 0.88)}" fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(max(2.0, 6.0 * sc_global))}" opacity="0.24"/>'
            f'<ellipse cx="{_fmt(w * 0.14)}" cy="{_fmt(h * 0.05)}" rx="{_fmt(w * 0.11)}" ry="{_fmt(h * 0.038)}" fill="{_BARK_UMBER}" opacity="0.36"/>'
            f'<ellipse cx="{_fmt(w * 0.86)}" cy="{_fmt(h * 0.06)}" rx="{_fmt(w * 0.12)}" ry="{_fmt(h * 0.042)}" fill="{_BARK_UMBER}" opacity="0.36"/>'
            f'<ellipse cx="{_fmt(w * 0.20)}" cy="{_fmt(h * 0.95)}" rx="{_fmt(w * 0.13)}" ry="{_fmt(h * 0.040)}" fill="{_DARK_WOOD}" opacity="0.32"/>'
            f'<ellipse cx="{_fmt(w * 0.82)}" cy="{_fmt(h * 0.94)}" rx="{_fmt(w * 0.12)}" ry="{_fmt(h * 0.042)}" fill="{_DARK_WOOD}" opacity="0.32"/>'
        )
    else:
        cloud_drift = math.sin(t_w * 2.0 * math.pi) * 16.0 * sc_global
        bg_parts.append(
            f'<rect x="0" y="0" width="{w}" height="{_fmt(hy + 18)}" fill="url(#{u}_sky)"/>'
            f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.15)}" r="{_fmt(min(w, h) * 0.26)}" fill="url(#{u}_sun)"/>'
            f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.14)}" r="{_fmt(min(w, h) * 0.055)}" fill="{_SOLAR_HALO}" opacity="0.90"/>'
            f'<path d="M 0 {_fmt(hy + 6)} Q {_fmt(w * 0.14)} {_fmt(hy - h * 0.065)} {_fmt(w * 0.30)} {_fmt(hy - h * 0.015)} '
            f'Q {_fmt(w * 0.50)} {_fmt(hy - h * 0.075)} {_fmt(w * 0.72)} {_fmt(hy - h * 0.018)} '
            f'Q {_fmt(w * 0.88)} {_fmt(hy - h * 0.068)} {w} {_fmt(hy)} L {w} {_fmt(hy + 18)} L 0 {_fmt(hy + 18)} Z" '
            f'fill="{_PLUM_SHADOW}" opacity="0.46"/>'
            f'<path d="M 0 {_fmt(hy + 10)} Q {_fmt(w * 0.22)} {_fmt(hy - h * 0.032)} {_fmt(w * 0.48)} {_fmt(hy + 2)} '
            f'Q {_fmt(w * 0.78)} {_fmt(hy - h * 0.036)} {w} {_fmt(hy + 6)} L {w} {_fmt(hy + 20)} L 0 {_fmt(hy + 20)} Z" '
            f'fill="{_INK_SCENERY}" opacity="0.34"/>'
            f'<rect x="0" y="{_fmt(hy)}" width="{w}" height="{_fmt(h - hy)}" fill="url(#{u}_valley)"/>'
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.56)}" rx="{_fmt(w * 0.46)}" ry="{_fmt(h * 0.22)}" fill="{_MORNING_HAZE}" opacity="0.24"/>'
            f'<path d="M 0 {_fmt(h * 0.36)} Q {_fmt(w * 0.50)} {_fmt(h * 0.29)} {w} {_fmt(h * 0.36)}" '
            f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(max(1.2, 2.5 * sc_global))}" opacity="0.36"/>'
            f'<path d="M 0 {_fmt(h * 0.78)} Q {_fmt(w * 0.50)} {_fmt(h * 0.68)} {w} {_fmt(h * 0.78)}" '
            f'fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(max(1.4, 3.0 * sc_global))}" opacity="0.26"/>'
            f'<g transform="translate({_fmt(cloud_drift)} 0)" opacity="0.55">'
            f'<ellipse cx="{_fmt(w * 0.18)}" cy="{_fmt(h * 0.08)}" rx="{_fmt(w * 0.14)}" ry="{_fmt(h * 0.024)}" fill="{_WARM_CREAM}"/>'
            f'<ellipse cx="{_fmt(w * 0.82)}" cy="{_fmt(h * 0.09)}" rx="{_fmt(w * 0.16)}" ry="{_fmt(h * 0.026)}" fill="{_MORNING_PEACH}"/>'
            f'</g>'
        )
    backdrop_svg = f'<g id="{u}_backdrop">{"".join(bg_parts)}</g>'

    # Sweeping curved wheel-tracks
    track_scroll = (t_w * 140.0 * sc_global) % (34.0 * sc_global)
    track_parts: List[str] = []
    if is_bird_eye:
        lanes_l = [(0.24, 0.26), (0.50, 0.50), (0.76, 0.74)]
        lanes_r = [(0.24, 0.26), (0.50, 0.50), (0.76, 0.74)]
    else:
        lanes_l = [(0.40, 0.44), (0.58, 0.61), (0.79, 0.78)]
        lanes_r = [(0.40, 0.44), (0.58, 0.61), (0.79, 0.78)]

    for li, (y_start_f, y_end_f) in enumerate(lanes_l):
        ys, ye = h * y_start_f, h * y_end_f
        yc = (ys + ye) * 0.5 + (14.0 if li == 0 else (-14.0 if li == 2 else 6.0)) * sc_global
        sep = (11.0 + li * 4.0) * sc_global
        for dy_t in (-sep * 0.5, sep * 0.5):
            track_parts.append(
                f'<path d="M {_fmt(w * 0.02)} {_fmt(ys + dy_t)} Q {_fmt(w * 0.20)} {_fmt(yc + dy_t)} {_fmt(w * 0.37)} {_fmt(ye + dy_t)}" '
                f'fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(max(1.5, (2.6 + li * 0.8) * sc_global))}" '
                f'stroke-dasharray="{_fmt(18 * sc_global)} {_fmt(12 * sc_global)}" stroke-dashoffset="{_fmt(-track_scroll)}" opacity="0.34"/>'
            )
    for ri, (y_start_f, y_end_f) in enumerate(lanes_r):
        ys, ye = h * y_start_f, h * y_end_f
        yc = (ys + ye) * 0.5 + (14.0 if ri == 0 else (-14.0 if ri == 2 else -6.0)) * sc_global
        sep = (11.0 + ri * 4.0) * sc_global
        for dy_t in (-sep * 0.5, sep * 0.5):
            track_parts.append(
                f'<path d="M {_fmt(w * 0.98)} {_fmt(ys + dy_t)} Q {_fmt(w * 0.80)} {_fmt(yc + dy_t)} {_fmt(w * 0.63)} {_fmt(ye + dy_t)}" '
                f'fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(max(1.5, (2.6 + ri * 0.8) * sc_global))}" '
                f'stroke-dasharray="{_fmt(18 * sc_global)} {_fmt(12 * sc_global)}" stroke-dashoffset="{_fmt(-track_scroll)}" opacity="0.34"/>'
            )
    tracks_layer = f'<g id="{u}_valley_tracks">{"".join(track_parts)}</g>'

    # 4. Opposing Chaturanga Vyuha Army Formations (depth-sorted, formation-shaped!)
    crowd_items: List[Tuple[float, str]] = []
    if include_crowds:
        y_lo = h * (0.16 if is_bird_eye else 0.31)
        y_hi = h * (0.84 if is_bird_eye else 0.88)
        for side_idx, (x0_f, x1_f, facing_s, s_cfg, s_theme, t_off) in enumerate((
            (0.06, 0.32, 1, l_cfg, l_theme, 0.0),
            (0.68, 0.94, -1, r_cfg, r_theme, 0.22),
        )):
            n_units = max(22, min(44, int(s_cfg.density * 1.45)))
            slots = _generate_formation_slots(n_units, w * x0_f, w * x1_f, y_lo, y_hi, facing_s, s_cfg)
            for k, (ux, uy) in enumerate(slots):
                row_t = (uy - y_lo) / max(1.0, y_hi - y_lo)
                r_sc = (0.84 + 0.16 * math.sin(row_t * math.pi)) if is_bird_eye else (0.66 + 0.44 * row_t)
                u_sc = r_sc * sc_global * 1.05
                role = _pick_unit_role(k, n_units, s_cfg)
                if role == "elephant":
                    crowd_items.append((
                        uy,
                        _draw_aerial_war_elephant(ux, uy, u_sc * 0.82, facing_s, s_theme, t + t_off, is_bird_eye, cfg=s_cfg),
                    ))
                elif role == "cavalry":
                    crowd_items.append((
                        uy,
                        _draw_overhead_cavalry_unit(ux, uy, u_sc * 0.92, facing_s, s_cfg, t + t_off, k + side_idx * 100, pitch_deg=pitch_deg),
                    ))
                else:
                    crowd_items.append((
                        uy,
                        _draw_aerial_formation_unit(
                            ux, uy, u_sc, facing_s,
                            s_theme["cloth_main"], s_theme["metal_hi"], t + t_off,
                            k + side_idx * 71, is_bird_eye,
                            unit_role=("archer" if role == "archer" else "infantry"),
                        ),
                    ))
                if k % 6 == 2:
                    crowd_items.append((
                        uy + 1.2,
                        _draw_aerial_war_banner(
                            ux, uy, u_sc * 0.95, facing_s, s_theme, t + t_off, k + side_idx * 30,
                            is_bird_eye, emblem=s_cfg.banner_emblem, wind=s_cfg.banner_wind,
                        ),
                    ))

        # Anchor flanking caparisoned War Elephants (Gaja) on outer corners
        if is_bird_eye:
            ele_specs = [
                (w * 0.08, h * 0.16, 0.92 * sc_global, 1, l_theme, l_cfg),
                (w * 0.08, h * 0.84, 0.92 * sc_global, 1, l_theme, l_cfg),
                (w * 0.92, h * 0.16, 0.92 * sc_global, -1, r_theme, r_cfg),
                (w * 0.92, h * 0.84, 0.92 * sc_global, -1, r_theme, r_cfg),
            ]
        else:
            ele_specs = [
                (w * 0.08, h * 0.34, 0.68 * sc_global, 1, l_theme, l_cfg),
                (w * 0.08, h * 0.86, 1.02 * sc_global, 1, l_theme, l_cfg),
                (w * 0.92, h * 0.34, 0.68 * sc_global, -1, r_theme, r_cfg),
                (w * 0.92, h * 0.86, 1.02 * sc_global, -1, r_theme, r_cfg),
            ]
        for ex, ey, esc, efac, eth, ecfg in ele_specs:
            crowd_items.append((ey, _draw_aerial_war_elephant(ex, ey, esc, efac, eth, t, is_bird_eye, cfg=ecfg)))

    crowd_items.sort(key=lambda item: item[0])
    crowds_layer = f'<g id="{u}_vyuha_crowds">{"".join(svg for _, svg in crowd_items)}</g>'

    # 5. Sweeping Warm-Ochre Battlefield Dust Clouds
    eff_dust = max(dust_intensity, (l_cfg.dust_level + r_cfg.dust_level) * 0.5) if (crowd_config or left_crowd_config or right_crowd_config) else dust_intensity
    dust_back_parts: List[str] = []
    if eff_dust > 0.01:
        drift = math.sin(t_w * 2.0 * math.pi) * 14.0 * sc_global
        dust_spots = (
            [(0.28, 0.28, 1.05), (0.34, 0.52, 1.25), (0.28, 0.76, 1.05),
             (0.72, 0.28, 1.05), (0.66, 0.52, 1.25), (0.72, 0.76, 1.05), (0.50, 0.50, 1.45)]
            if is_bird_eye
            else [(0.26, 0.45, 0.85), (0.34, 0.63, 1.15), (0.25, 0.82, 1.20),
                  (0.74, 0.45, 0.85), (0.66, 0.63, 1.15), (0.75, 0.82, 1.20), (0.50, 0.58, 1.35)]
        )
        for di, (dx_f, dy_f, dsc) in enumerate(dust_spots):
            d_x = w * dx_f + drift * (1.0 if di % 2 == 0 else -1.0)
            d_y = h * dy_f
            dust_back_parts.append(
                f'<g opacity="{_fmt(0.42 * eff_dust)}">'
                f'{_build_crayon_dust_cloud_svg(d_x, d_y, t + di * 0.11, dsc * 0.76 * sc_global, u, seed=70 + di, is_far=(di == 6))}'
                f'</g>'
            )
    dust_back_layer = f'<g id="{u}_battle_dust_back">{"".join(dust_back_parts)}</g>'

    # 6. Opposing 3v3 Staggered 4-Horse War Chariots charging across the valley
    charge_dx = (0.045 * (1.0 - (1.0 - min(1.0, t_w * 1.0)) ** 2.0)) * w
    chariots_parts: List[str] = []
    if is_bird_eye:
        chariot_specs = [
            (0.28, 0.25, 0.42, 1, l_fac, 0.12, False),
            (0.72, 0.25, 0.42, -1, r_fac, 0.34, False),
            (0.35, 0.50, 0.50, 1, l_fac, 0.00, True),
            (0.65, 0.50, 0.50, -1, r_fac, 0.26, True),
            (0.28, 0.75, 0.42, 1, l_fac, 0.48, False),
            (0.72, 0.75, 0.42, -1, r_fac, 0.62, False),
        ]
    else:
        chariot_specs = [
            (0.30, 0.43, 0.34, 1, l_fac, 0.14, False),
            (0.70, 0.43, 0.34, -1, r_fac, 0.38, False),
            (0.35, 0.60, 0.44, 1, l_fac, 0.00, True),
            (0.65, 0.60, 0.44, -1, r_fac, 0.28, True),
            (0.27, 0.80, 0.50, 1, l_fac, 0.52, False),
            (0.73, 0.80, 0.50, -1, r_fac, 0.68, False),
        ]

    for ci, (cx_f, cy_f, c_rel_sc, c_fac_dir, c_fac, t_off, is_lead) in enumerate(chariot_specs):
        cx_pos = w * cx_f + charge_dx * c_fac_dir * (1.0 if is_lead else 0.72)
        cy_pos = h * cy_f
        ch_sc = c_rel_sc * sc_global
        chariots_parts.append(
            draw_war_chariot_ratha(
                cx=cx_pos, cy=cy_pos, t=(t + t_off) % 1.0, scale=ch_sc, faction=c_fac,
                horses=4, facing=c_fac_dir, dust=(eff_dust > 0.1), uid=f"{u}_ch{ci}",
                show_archer_bow=(is_lead and not is_bird_eye), bow_draw=0.65,
                arrow_color=_DIVINE_AMBER if c_fac_dir > 0 else _EMBER_VERM,
                view=chariot_view,
            )
        )
    chariots_layer = f'<g id="{u}_aerial_chariots">{"".join(chariots_parts)}</g>'

    # 7. Arcing Golden & Vermilion Arrow Volleys across the valley
    show_volleys = bool(arrow_volleys) or l_cfg.arrow_volley or r_cfg.arrow_volley
    volley_parts: List[str] = []
    if show_volleys:
        def _qpt(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], s: float) -> Tuple[float, float]:
            inv = 1.0 - s
            return (
                inv * inv * p0[0] + 2.0 * inv * s * p1[0] + s * s * p2[0],
                inv * inv * p0[1] + 2.0 * inv * s * p1[1] + s * s * p2[1],
            )

        def _qang(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], s: float) -> float:
            dx = 2.0 * (1.0 - s) * (p1[0] - p0[0]) + 2.0 * s * (p2[0] - p1[0])
            dy = 2.0 * (1.0 - s) * (p1[1] - p0[1]) + 2.0 * s * (p2[1] - p1[1])
            return math.degrees(math.atan2(dy, dx))

        for side_i in range(2):
            is_left = (side_i == 0)
            core_col = _DIVINE_AMBER if is_left else _EMBER_VERM
            glow_col = _GOLD_GLINT if is_left else _EMBER_ORANGE
            for ai in range(10):
                y_lane = (0.20 + (ai / 9.0) * 0.62) if is_bird_eye else (0.36 + (ai / 9.0) * 0.44)
                x0 = w * (0.22 + (ai % 3) * 0.045) if is_left else w * (0.78 - (ai % 3) * 0.045)
                x2 = w * (0.76 - (ai % 3) * 0.04) if is_left else w * (0.24 + (ai % 3) * 0.04)
                y0 = h * y_lane
                y2 = h * (y_lane + ((ai % 3) - 1) * 0.03)
                arc_lift = h * ((0.14 if is_bird_eye else 0.22) + (ai % 4) * 0.025)
                p0, p1, p2 = (x0, y0), ((x0 + x2) * 0.5, min(y0, y2) - arc_lift), (x2, y2)

                s_head = max(0.06, min(0.96, (t_w * 1.25 + ai * 0.095 + side_i * 0.04) % 1.0))
                s_tail = max(0.0, s_head - 0.24)
                if is_bird_eye:
                    sh_hx = p0[0] + (p2[0] - p0[0]) * s_head
                    sh_hy = p0[1] + (p2[1] - p0[1]) * s_head + 18.0 * sc_global
                    sh_tx = p0[0] + (p2[0] - p0[0]) * s_tail
                    sh_ty = p0[1] + (p2[1] - p0[1]) * s_tail + 18.0 * sc_global
                    volley_parts.append(
                        f'<line x1="{_fmt(sh_tx)}" y1="{_fmt(sh_ty)}" x2="{_fmt(sh_hx)}" y2="{_fmt(sh_hy)}" '
                        f'stroke="{_SHADOW_AMBIENT}" stroke-width="{_fmt(max(1.0, 2.2 * sc_global))}" stroke-linecap="round" opacity="0.16"/>'
                    )
                pts = [f"{_fmt(px)},{_fmt(py)}" for k in range(7) for (px, py) in [_qpt(p0, p1, p2, s_tail + (s_head - s_tail) * (k / 6.0))]]
                hx, hy_a = _qpt(p0, p1, p2, s_head)
                ang = _qang(p0, p1, p2, s_head)
                alt_boost = 1.0 + math.sin(s_head * math.pi) * (0.35 if is_bird_eye else 0.18)
                a_sc = sc_global * alt_boost
                shaft = 16.0 * a_sc
                volley_parts.append(
                    f'<polyline points="{" ".join(pts)}" fill="none" stroke="{glow_col}" stroke-width="{_fmt(max(1.5, 5.4 * a_sc))}" stroke-linecap="round" opacity="0.36"/>'
                    f'<polyline points="{" ".join(pts)}" fill="none" stroke="{core_col}" stroke-width="{_fmt(max(1.0, 2.6 * a_sc))}" stroke-linecap="round" opacity="0.92"/>'
                    f'<g transform="translate({_fmt(hx)} {_fmt(hy_a)}) rotate({_fmt(ang)})">'
                    f'<line x1="{_fmt(-shaft)}" y1="0" x2="1" y2="0" stroke="{_INK}" stroke-width="{_fmt(max(0.9, 2.6 * a_sc))}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(-shaft)}" y1="0" x2="1" y2="0" stroke="{_SOLAR_HALO}" stroke-width="{_fmt(max(0.6, 1.3 * a_sc))}" stroke-linecap="round"/>'
                    f'<polygon points="0,{_fmt(-3.2 * a_sc)} {_fmt(7.5 * a_sc)},0 0,{_fmt(3.2 * a_sc)}" fill="{core_col}" stroke="{_INK}" stroke-width="{_fmt(max(0.5, 1.0 * a_sc))}"/>'
                    f'</g>'
                )

        clash_centers = (
            [(w * 0.50, h * 0.34, 0.85), (w * 0.50, h * 0.50, 1.15), (w * 0.50, h * 0.66, 0.85)]
            if is_bird_eye
            else [(w * 0.50, h * 0.32, 0.90), (w * 0.50, h * 0.46, 1.20), (w * 0.50, h * 0.60, 0.95)]
        )
        for ci, (clx, cly, cl_sc) in enumerate(clash_centers):
            pulse = 0.62 + 0.38 * math.sin(t_w * 2.0 * math.pi * 2.0 + ci * 1.9)
            r_glow = 34.0 * sc_global * cl_sc * pulse
            volley_parts.append(
                f'<circle cx="{_fmt(clx)}" cy="{_fmt(cly)}" r="{_fmt(r_glow)}" fill="url(#{u}_clash_glow)"/>'
                f'<circle cx="{_fmt(clx)}" cy="{_fmt(cly)}" r="{_fmt(8.0 * sc_global * cl_sc * pulse)}" '
                f'fill="{_SOLAR_HALO}" stroke="{_EMBER_ORANGE}" stroke-width="{_fmt(max(0.8, 1.8 * sc_global))}" opacity="0.90"/>'
            )
            for ri in range(8):
                ang = math.radians(ri * 45.0 + t_w * 90.0 + ci * 22.0)
                r0 = 6.0 * sc_global * cl_sc
                r1 = (16.0 + (ri % 2) * 10.0) * sc_global * cl_sc * pulse
                volley_parts.append(
                    f'<line x1="{_fmt(clx + r0 * math.cos(ang))}" y1="{_fmt(cly + r0 * math.sin(ang))}" '
                    f'x2="{_fmt(clx + r1 * math.cos(ang))}" y2="{_fmt(cly + r1 * math.sin(ang))}" '
                    f'stroke="{_DIVINE_AMBER if ri % 2 == 0 else _EMBER_VERM}" '
                    f'stroke-width="{_fmt(max(0.8, 2.2 * sc_global))}" stroke-linecap="round" opacity="0.86"/>'
                )
    volleys_layer = f'<g id="{u}_arrow_volleys">{"".join(volley_parts)}</g>'

    vantage_wisps = ""
    if not is_bird_eye:
        wisp_shift = math.sin(t_w * 2.0 * math.pi) * 12.0 * sc_global
        vantage_wisps = (
            f'<g id="{u}_pushpaka_wisps" opacity="0.34">'
            f'<ellipse cx="{_fmt(w * 0.06 + wisp_shift)}" cy="{_fmt(h * 0.06)}" rx="{_fmt(w * 0.12)}" ry="{_fmt(h * 0.045)}" fill="{_WARM_CREAM}"/>'
            f'<ellipse cx="{_fmt(w * 0.94 - wisp_shift)}" cy="{_fmt(h * 0.07)}" rx="{_fmt(w * 0.13)}" ry="{_fmt(h * 0.048)}" fill="{_AGED_PARCHMENT}"/>'
            f'</g>'
        )

    grain_svg = _crayon_grain_overlay_svg(w, h, t, crayon_grain, uid=f"{u}_grn")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'{defs_svg}'
        f'{backdrop_svg}'
        f'{tracks_layer}'
        f'{crowds_layer}'
        f'{dust_back_layer}'
        f'{chariots_layer}'
        f'{volleys_layer}'
        f'{vantage_wisps}'
        f'{grain_svg}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# Public API 3c: birdseye_chariot_convoy_frame (Overhead Convoy & Columns)
# ---------------------------------------------------------------------------

def birdseye_chariot_convoy_frame(
    w: int = 1280,
    h: int = 720,
    t: float = 0.5,
    faction: str = "pandava_gold",
    opposing_faction: Optional[str] = None,
    num_chariots: int = 3,
    include_infantry: bool = True,
    include_elephants: bool = True,
    dust_intensity: float = 0.85,
    crayon_grain: float = 0.16,
    uid: str = "bcc",
) -> str:
    """
    Render a standalone <svg> true bird's-eye (top-down) overhead scene of a
    curving 4-horse Indian epic war chariot convoy escorted by marching
    infantry and war elephant columns across a warm-crayon sunlit battlefield:
      - Winding S-curve ochre chariot highway with topographic plain contours
      - Continuous curving twin wheel-rut dust tracks & scrolling tread marks
      - 1..6 staggered 4-horse war chariots aligned tangentially along the
        curve with fluttering dorsal manes, golden lotus Mandapa roofs,
        trailing swallowtail dhvaja flags, and soft directional cast shadows
      - Flanking overhead marching infantry columns & war elephants (Gaja)
        with disciplined ranks, glinting spears, shields, and cast shadows
      - Strictly locked to the warm grainy Shin-chan crayon palette, NaN/Inf
        safe, and zero border clipping.
    """
    w = max(64, int(round(_finite_float(w, 1280.0))))
    h = max(64, int(round(_finite_float(h, 720.0))))
    t = _finite_float(t, 0.5)
    t_w = t % 1.0
    dust_intensity = max(0.0, min(1.0, _finite_float(dust_intensity, 0.85)))
    crayon_grain = max(0.0, min(1.0, _finite_float(crayon_grain, 0.16)))
    u = _safe_uid(uid, "bcc")

    try:
        nc_f = _finite_float(num_chariots, 3.0)
        n_chariots = max(1, min(6, int(round(nc_f))))
    except (TypeError, ValueError):
        n_chariots = 3

    fac_canon = _CHARIOT_FACTION_ALIASES.get(faction, faction)
    fac = fac_canon if fac_canon in _CHARIOT_THEMES else "pandava_gold"
    theme = _CHARIOT_THEMES[fac]
    army_fac = _FACTION_TO_ARMY.get(fac, "pandava")

    opp_fac: Optional[str] = None
    if opposing_faction:
        oc = _CHARIOT_FACTION_ALIASES.get(opposing_faction, opposing_faction)
        if oc in _CHARIOT_THEMES:
            opp_fac = oc

    sc = min(w / 1280.0, h / 720.0)

    # S-curve parametric convoy highway across the frame: s in [0.0, 1.0]
    # Advances smoothly from lower-left (0.06, 0.72) to upper-right (0.94, 0.28)
    def _road_pt(s: float) -> Tuple[float, float, float]:
        x = w * (0.04 + 0.92 * s)
        y = h * (0.64 - 0.28 * s + 0.12 * math.sin(s * math.pi * 1.85 - 0.35))
        dx = w * 0.92
        dy = h * (-0.28 + 0.12 * math.pi * 1.85 * math.cos(s * math.pi * 1.85 - 0.35))
        ang_deg = math.degrees(math.atan2(dy, dx))
        return (x, y, ang_deg)

    # 1. Shared <defs> warm-crayon gradients (strictly uid-prefixed)
    defs_svg = (
        f'<defs>'
        f'<radialGradient id="{u}_plain" cx="46%" cy="44%" r="68%">'
        f'<stop offset="0%" stop-color="{_AGED_PARCHMENT}"/>'
        f'<stop offset="38%" stop-color="{_SANDSTONE}"/>'
        f'<stop offset="76%" stop-color="{_BURNT_SIENNA}"/>'
        f'<stop offset="100%" stop-color="{_BARK_UMBER}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_road_grad" x1="0" y1="1" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{_SANDSTONE}" stop-opacity="0.72"/>'
        f'<stop offset="50%" stop-color="{_MORNING_HAZE}" stop-opacity="0.78"/>'
        f'<stop offset="100%" stop-color="{_AGED_PARCHMENT}" stop-opacity="0.68"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun_wash" cx="22%" cy="18%" r="55%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.28"/>'
        f'<stop offset="55%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.10"/>'
        f'<stop offset="100%" stop-color="{_BURNT_SIENNA}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    # 2. Sunlit Top-Down Plain Backdrop, Contours, Scrub Bushes & Sandstone Rocks
    bg_parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_plain)"/>',
        # Topographic dry-valley contour arcs
        f'<ellipse cx="{_fmt(w * 0.48)}" cy="{_fmt(h * 0.52)}" rx="{_fmt(w * 0.44)}" ry="{_fmt(h * 0.38)}" '
        f'fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(max(1.2, 2.2 * sc))}" opacity="0.34"/>',
        f'<ellipse cx="{_fmt(w * 0.52)}" cy="{_fmt(h * 0.48)}" rx="{_fmt(w * 0.30)}" ry="{_fmt(h * 0.24)}" '
        f'fill="none" stroke="{_VELLUM_EDGE}" stroke-width="{_fmt(max(1.0, 1.8 * sc))}" stroke-dasharray="14 10" opacity="0.32"/>',
    ]

    # Ground-speed parallax scatter (warm crayon boulders & olive-moss scrub bushes)
    parallax = (t_w * 0.08)
    for gi in range(12):
        gs = ((gi / 12.0) - parallax) % 1.0
        gx = w * (0.04 + 0.92 * gs)
        r_side = -1.0 if gi % 2 == 0 else 1.0
        _, ry_road, _ = _road_pt(gs)
        gy = ry_road + r_side * h * (0.29 + _hash01(gi * 19 + 5) * 0.15)
        if gy < h * 0.06 or gy > h * 0.94:
            continue
        r_sz = (8.0 + _hash01(gi * 31 + 11) * 10.0) * sc
        if gi % 3 == 0:
            # Warm sandstone boulder with directional cast shadow
            bg_parts.append(
                f'<ellipse cx="{_fmt(gx + 5.0 * sc)}" cy="{_fmt(gy + 6.5 * sc)}" rx="{_fmt(r_sz * 1.0)}" ry="{_fmt(r_sz * 0.78)}" '
                f'fill="{_SHADOW_AMBIENT}" opacity="0.20"/>'
                f'<ellipse cx="{_fmt(gx)}" cy="{_fmt(gy)}" rx="{_fmt(r_sz)}" ry="{_fmt(r_sz * 0.72)}" '
                f'fill="{_VELLUM_EDGE}" stroke="{_INK_SCENERY}" stroke-width="{_fmt(max(0.9, 1.6 * sc))}"/>'
                f'<ellipse cx="{_fmt(gx - r_sz * 0.22)}" cy="{_fmt(gy - r_sz * 0.18)}" rx="{_fmt(r_sz * 0.46)}" ry="{_fmt(r_sz * 0.30)}" '
                f'fill="{_MORNING_HAZE}" opacity="0.62"/>'
            )
        else:
            # Organic 3-lobe top-down dry-plain scrub tuft with directional cast shadow
            bg_parts.append(
                f'<ellipse cx="{_fmt(gx + 6.0 * sc)}" cy="{_fmt(gy + 7.5 * sc)}" rx="{_fmt(r_sz * 1.35)}" ry="{_fmt(r_sz * 0.95)}" '
                f'fill="{_SHADOW_AMBIENT}" opacity="0.18"/>'
                f'<circle cx="{_fmt(gx - r_sz * 0.45)}" cy="{_fmt(gy + r_sz * 0.15)}" r="{_fmt(r_sz * 0.72)}" '
                f'fill="{_FOREST_LEAF}" stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.3 * sc))}" opacity="0.84"/>'
                f'<circle cx="{_fmt(gx + r_sz * 0.45)}" cy="{_fmt(gy + r_sz * 0.12)}" r="{_fmt(r_sz * 0.68)}" '
                f'fill="{_FOREST_LEAF}" stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.3 * sc))}" opacity="0.84"/>'
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy - r_sz * 0.22)}" r="{_fmt(r_sz * 0.80)}" '
                f'fill="{_FOREST_LEAF}" stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.4 * sc))}" opacity="0.88"/>'
                f'<circle cx="{_fmt(gx - r_sz * 0.18)}" cy="{_fmt(gy - r_sz * 0.34)}" r="{_fmt(r_sz * 0.44)}" '
                f'fill="{_MEADOW_MOSS}" opacity="0.76"/>'
            )

    # 3. Winding Chariot Highway & Continuous Curving Twin Wheel-Rut Dust Tracks
    samples = 24
    center_pts: List[Tuple[float, float]] = []
    rut_l_pts: List[Tuple[float, float]] = []
    rut_r_pts: List[Tuple[float, float]] = []
    half_gauge = 29.0 * sc
    for si in range(samples + 1):
        s = si / float(samples)
        rx, ry, ang = _road_pt(s)
        rad = math.radians(ang)
        nx, ny = -math.sin(rad), math.cos(rad)
        center_pts.append((rx, ry))
        rut_l_pts.append((rx + nx * half_gauge, ry + ny * half_gauge))
        rut_r_pts.append((rx - nx * half_gauge, ry - ny * half_gauge))

    def _poly_d(pts: List[Tuple[float, float]]) -> str:
        return "M " + " L ".join(f"{_fmt(px)} {_fmt(py)}" for px, py in pts)

    road_d = _poly_d(center_pts)
    rut_l_d = _poly_d(rut_l_pts)
    rut_r_d = _poly_d(rut_r_pts)
    tread_scroll = (t_w * 120.0) % 28.0

    road_layer = (
        f'<g id="{u}_convoy_road">'
        # Broad sunlit ochre dusty highway bed
        f'<path d="{road_d}" fill="none" stroke="url(#{u}_road_grad)" stroke-width="{_fmt(132.0 * sc)}" stroke-linecap="round"/>'
        f'<path d="{road_d}" fill="none" stroke="{_FIBER_OCHRE}" stroke-width="{_fmt(136.0 * sc)}" stroke-linecap="round" opacity="0.18"/>'
        # Continuous curving twin wheel-rut grooves + scrolling tread marks
        f'<path d="{rut_l_d}" fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round" opacity="0.34"/>'
        f'<path d="{rut_r_d}" fill="none" stroke="{_DARK_WOOD}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round" opacity="0.34"/>'
        f'<path d="{rut_l_d}" fill="none" stroke="{_BARK_UMBER}" stroke-width="{_fmt(3.8 * sc)}" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-tread_scroll)}" opacity="0.54"/>'
        f'<path d="{rut_r_d}" fill="none" stroke="{_BARK_UMBER}" stroke-width="{_fmt(3.8 * sc)}" stroke-linecap="round" '
        f'stroke-dasharray="14 14" stroke-dashoffset="{_fmt(-tread_scroll)}" opacity="0.54"/>'
        f'<path d="{rut_l_d}" fill="none" stroke="{_MORNING_HAZE}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.48"/>'
        f'<path d="{rut_r_d}" fill="none" stroke="{_MORNING_HAZE}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.48"/>'
        f'</g>'
    )

    # 4. Flanking Overhead Marching Infantry & War Elephant Columns
    columns_parts: List[str] = []
    if include_infantry:
        # Upper & lower disciplined infantry columns flanking the curved road
        for side_idx, side_sign in enumerate((-1.0, 1.0)):
            n_ranks = 9
            n_files = 2
            for ri in range(n_ranks):
                s_col = 0.08 + (ri / float(max(1, n_ranks - 1))) * 0.80 + (t_w * 0.03)
                s_col = max(0.06, min(0.92, s_col))
                rx, ry, ang = _road_pt(s_col)
                rad = math.radians(ang)
                nx, ny = -math.sin(rad), math.cos(rad)
                for fi in range(n_files):
                    lat = side_sign * (86.0 + fi * 24.0) * sc
                    sx = rx + nx * lat
                    sy = ry + ny * lat
                    if sx < w * 0.04 or sx > w * 0.96 or sy < h * 0.06 or sy > h * 0.94:
                        continue
                    seed_id = side_idx * 40 + ri * 4 + fi
                    columns_parts.append(
                        f'<g transform="rotate({_fmt(ang)} {_fmt(sx)} {_fmt(sy)})">'
                        + _draw_birdseye_column_soldier(sx, sy, 1.24 * sc, 1, army_fac, t, seed_id)
                        + '</g>'
                    )
                    if fi == 0 and ri in (2, 6):
                        columns_parts.append(
                            f'<g transform="rotate({_fmt(ang)} {_fmt(sx)} {_fmt(sy)})">'
                            f'<g opacity="0.18" transform="translate({_fmt(5.0 * sc)} {_fmt(7.0 * sc)})">'
                            + _draw_aerial_war_banner(sx, sy, 0.85 * sc, 1, theme, t, seed_id, is_bird_eye=True)
                            + '</g>'
                            + _draw_aerial_war_banner(sx, sy, 0.85 * sc, 1, theme, t, seed_id, is_bird_eye=True)
                            + '</g>'
                        )

    if include_elephants:
        # 4 armored war elephants (Gaja) escorting the convoy flanks
        el_specs = [
            (0.24, -138.0),
            (0.68, -134.0),
            (0.32, 136.0),
            (0.76, 134.0),
        ]
        for ei, (es, lat_base) in enumerate(el_specs):
            rx, ry, ang = _road_pt(es)
            rad = math.radians(ang)
            nx, ny = -math.sin(rad), math.cos(rad)
            ex = rx + nx * lat_base * sc
            ey = ry + ny * lat_base * sc
            if ex < w * 0.06 or ex > w * 0.94 or ey < h * 0.09 or ey > h * 0.91:
                continue
            columns_parts.append(
                f'<g transform="rotate({_fmt(ang)} {_fmt(ex)} {_fmt(ey)})">'
                + _draw_birdseye_war_elephant_unit(ex, ey, 0.92 * sc, 1, theme, t, seed=ei + 3)
                + '</g>'
            )

    # 5. Staggered 4-Horse War Chariot Convoy Riding the S-Curve
    chariots_parts: List[str] = []
    dust_back_parts: List[str] = []
    convoy_surge = math.sin(t_w * 2.0 * math.pi) * 0.018
    for ci in range(n_chariots):
        if n_chariots == 1:
            s_pos = 0.52 + convoy_surge
            lat_off = 0.0
        else:
            # Spread lead + escort echelon along s in [0.22, 0.78]
            s_pos = 0.22 + (ci / float(n_chariots - 1)) * 0.54 + convoy_surge
            lat_off = (0.0 if ci == n_chariots - 1 else (-26.0 if ci % 2 == 0 else 26.0)) * sc
        rx, ry, ang = _road_pt(s_pos)
        # Estimate local curvature for wheel-rut curve bend
        _, _, ang_prev = _road_pt(max(0.0, s_pos - 0.08))
        curve_val = max(-0.85, min(0.85, (ang - ang_prev) / 28.0))
        rad = math.radians(ang)
        nx, ny = -math.sin(rad), math.cos(rad)
        cx_c = rx + nx * lat_off
        cy_c = ry + ny * lat_off
        c_scale = (0.64 if ci == n_chariots - 1 else 0.56) * sc
        c_fac = opp_fac if (opp_fac and ci == 0 and n_chariots >= 3) else fac

        if dust_intensity > 0.05:
            # Soft warm trailing convoy dust wake behind each chariot
            bx_d = cx_c - math.cos(rad) * 105.0 * sc
            by_d = cy_c - math.sin(rad) * 105.0 * sc
            dust_back_parts.append(
                f'<g opacity="{_fmt(0.45 * dust_intensity)}">'
                + _build_crayon_dust_cloud_svg(bx_d, by_d, t + ci * 0.27, 0.62 * sc, u, seed=70 + ci, is_far=True)
                + '</g>'
            )

        chariots_parts.append(
            draw_war_chariot_ratha(
                cx=cx_c,
                cy=cy_c,
                t=t + ci * 0.19,
                scale=c_scale,
                faction=c_fac,
                horses=4,
                facing=1,
                dust=(dust_intensity > 0.15),
                uid=f"{u}_ch_{ci}",
                show_archer_bow=(ci == n_chariots - 1),
                bow_draw=0.45 + 0.35 * math.sin(t * 2.0 * math.pi),
                view="birdseye",
                heading_deg=ang,
                track_curve=curve_val,
            )
        )

    # 6. Warm Solar Atmosphere Wash & Subtle Crayon Paper Grain
    sun_wash = f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_sun_wash)"/>'
    grain_svg = _crayon_grain_overlay_svg(w, h, t, crayon_grain, uid=f"{u}_grn")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'{defs_svg}'
        f'<g id="{u}_bg">{"".join(bg_parts)}</g>'
        f'{road_layer}'
        f'<g id="{u}_columns">{"".join(columns_parts)}</g>'
        f'<g id="{u}_dust_back">{"".join(dust_back_parts)}</g>'
        f'<g id="{u}_chariots">{"".join(chariots_parts)}</g>'
        f'{sun_wash}'
        f'{grain_svg}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# Public API 4: render_war_crowd_catalog_sheet
# ---------------------------------------------------------------------------

def render_war_crowd_catalog_sheet(
    w: int = 1920,
    h: int = 1080,
    uid: Optional[str] = None,
) -> str:
    """
    Render a crisp 4-card warm-parchment showcase sheet (1920x1080 default):
      1. Pandava 4-Horse Golden Ratha
      2. Asura Bronze War Chariot
      3. Vanara Army Charge (Layered 2.5D)
      4. Epic Kurukshetra Chariot Clash (Rama vs Ravana)
    """
    w = max(64, int(round(_finite_float(w, 1920.0))))
    h = max(64, int(round(_finite_float(h, 1080.0))))
    u = _safe_uid(uid, "wcc")
    pad = min(28, max(2, min(w, h) // 32))
    gap = min(22, max(2, min(w, h) // 32))
    header_h = min(84, max(12, int(h * 0.14)))
    cw = max(16, (w - 2 * pad - gap) // 2)
    ch = max(16, (h - header_h - pad - gap) // 2)
    card_hdr_h = min(52, max(6, ch // 4))
    body_h = max(4, ch - card_hdr_h)

    cards = [
        (pad, header_h, "1. Pandava 4-Horse Golden Ratha", "Kapidhwaja · 12-Spoke Wheels · 4 Staggered Steeds"),
        (pad + cw + gap, header_h, "2. Asura Bronze War Chariot", "Spiked Prow · Plum-Bronze Banner · Dark War-Steeds"),
        (pad, header_h + ch + gap, "3. Vanara Army Charge (Layered 2.5D)", "Far Atmospheric Haze + Mid Folk-Art Leaping Ranks"),
        (pad + cw + gap, header_h + ch + gap, "4. Epic Kurukshetra Chariot Clash (Rama vs Ravana)", "Full Battle Scene · Canon Riders · Golden-Hour Crayon Grain"),
    ]

    # Card 1 content: Pandava 4-Horse Golden Ratha
    c1_ratha = draw_war_chariot_ratha(
        cx=cw * 0.45,
        cy=ch * 0.84,
        t=0.35,
        scale=min(cw / 640.0, ch / 430.0) * 0.88,
        faction="pandava_gold",
        horses=4,
        facing=1,
        dust=True,
        uid=f"{u}_c1",
    )

    # Card 2 content: Asura Bronze War Chariot
    c2_ratha = draw_war_chariot_ratha(
        cx=cw * 0.55,
        cy=ch * 0.84,
        t=0.65,
        scale=min(cw / 640.0, ch / 430.0) * 0.88,
        faction="asura_bronze",
        horses=4,
        facing=-1,
        dust=True,
        uid=f"{u}_c2",
    )

    # Card 3 content: Vanara Army Charge (Layered 2.5D)
    c3_far = draw_army_crowd_layer(
        w=cw, h=ch, t=0.40, faction="vanara", depth="far", density=14, facing=1,
        horizon_y=0.66, uid=f"{u}_c3f",
    )
    c3_mid = draw_army_crowd_layer(
        w=cw, h=ch, t=0.40, faction="vanara", depth="mid", density=11, facing=1,
        horizon_y=0.72, uid=f"{u}_c3m",
    )

    # Card 4 content: Epic Kurukshetra Chariot Clash (Rama vs Ravana)
    c4_w = max(64, cw)
    c4_h = max(64, body_h)
    c4_battle = render_epic_chariot_battle_scene(
        w=c4_w,
        h=c4_h,
        t=0.45,
        left_faction="rama_saffron",
        right_faction="asura_bronze",
        left_rider_canon="rama",
        right_rider_canon="ravana",
        include_crowds=True,
        crayon_grain=0.14,
        uid=f"{u}_c4",
    )
    # Scale nested Card 4 scene when cw or body_h is smaller than 64 so it fits cleanly inside body_h
    if c4_w != cw or c4_h != body_h:
        c4_inner = (
            f'<g transform="translate(0 {card_hdr_h}) '
            f'scale({_fmt(cw / float(c4_w))} {_fmt(body_h / float(c4_h))})">{c4_battle}</g>'
        )
    else:
        c4_inner = f'<g transform="translate(0 {card_hdr_h})">{c4_battle}</g>'

    card_svgs: List[str] = []
    for idx, (x, y, title, sub) in enumerate(cards):
        clip_id = f"{u}_clip_{idx}"
        if idx == 0:
            bg = (
                f'<rect x="0" y="{card_hdr_h}" width="{cw}" height="{body_h}" fill="url(#{u}_c1_bg)"/>'
                f'<rect x="0" y="{_fmt(ch * 0.78)}" width="{cw}" height="{_fmt(ch * 0.22)}" fill="{_SANDSTONE}" opacity="0.65"/>'
            )
            body = bg + c1_ratha
        elif idx == 1:
            bg = (
                f'<rect x="0" y="{card_hdr_h}" width="{cw}" height="{body_h}" fill="url(#{u}_c2_bg)"/>'
                f'<rect x="0" y="{_fmt(ch * 0.78)}" width="{cw}" height="{_fmt(ch * 0.22)}" fill="{_DARK_WOOD}" opacity="0.48"/>'
            )
            body = bg + c2_ratha
        elif idx == 2:
            bg = (
                f'<rect x="0" y="{card_hdr_h}" width="{cw}" height="{body_h}" fill="url(#{u}_c3_bg)"/>'
                f'<rect x="0" y="{_fmt(ch * 0.64)}" width="{cw}" height="{_fmt(ch * 0.36)}" fill="{_BURNT_SIENNA}" opacity="0.42"/>'
            )
            body = bg + c3_far + c3_mid
        else:
            body = c4_inner

        ui_sc = min(w / 1920.0, h / 1080.0)
        card_rx = max(2.0, min(14.0, min(cw, ch) * 0.06))
        card_pad_x = max(3.0, min(18.0, cw * 0.03))
        card_title_fs = max(2.5, min(18.0, card_hdr_h * 0.35, cw * 0.028))
        card_sub_fs = max(1.8, min(12.5, card_hdr_h * 0.24, cw * 0.018))
        card_title_y = card_hdr_h * 0.46
        card_sub_y = card_hdr_h * 0.83
        card_sw = max(0.6, min(3.2, 3.2 * ui_sc))
        card_svgs.append(
            f'<g transform="translate({x} {y})">'
            f'<defs><clipPath id="{clip_id}"><rect x="0" y="0" width="{cw}" height="{ch}" rx="{_fmt(card_rx)}"/></clipPath></defs>'
            f'<rect x="0" y="0" width="{cw}" height="{ch}" rx="{_fmt(card_rx)}" fill="{_AGED_PARCHMENT}" '
            f'stroke="{_VELLUM_EDGE}" stroke-width="{_fmt(card_sw)}"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'{body}'
            # Card header bar
            f'<rect x="0" y="0" width="{cw}" height="{card_hdr_h}" fill="{_REGALIA_PAPER}" '
            f'stroke="{_VELLUM_EDGE}" stroke-width="{_fmt(max(0.5, min(2.0, 2.0 * ui_sc)))}"/>'
            f'<text x="{_fmt(card_pad_x)}" y="{_fmt(card_title_y)}" font-family="Georgia, serif" font-size="{_fmt(card_title_fs)}" font-weight="bold" fill="{_INK}">{title}</text>'
            f'<text x="{_fmt(card_pad_x)}" y="{_fmt(card_sub_y)}" font-family="Georgia, serif" font-size="{_fmt(card_sub_fs)}" fill="{_INK_SCENERY}">{sub}</text>'
            f'</g>'
            f'<rect x="0" y="0" width="{cw}" height="{ch}" rx="{_fmt(card_rx)}" fill="none" stroke="{_INK_SCENERY}" stroke-width="{_fmt(max(0.5, min(2.4, 2.4 * ui_sc)))}"/>'
            f'</g>'
        )

    defs_root = (
        f'<defs>'
        f'<linearGradient id="{u}_c1_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_MORNING_PEACH}"/>'
        f'<stop offset="100%" stop-color="{_PARCHMENT}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_c2_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SUTALA_PLUM}"/>'
        f'<stop offset="60%" stop-color="{_DUSK_CORAL}"/>'
        f'<stop offset="100%" stop-color="{_SANDSTONE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_c3_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_DUSK_CORAL}"/>'
        f'<stop offset="55%" stop-color="{_MORNING_PEACH}"/>'
        f'<stop offset="100%" stop-color="{_AGED_PARCHMENT}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    ui_sc = min(w / 1920.0, h / 1080.0)
    hdr_y = min(14, max(2, header_h // 6))
    hdr_box_h = min(56, max(6, header_h - hdr_y - 2))
    hdr_rx = max(2.0, min(12.0, hdr_box_h * 0.22))
    hdr_pad_x = max(4.0, min(22.0, 22.0 * ui_sc))
    hdr_title_fs = max(3.5, min(24.0, hdr_box_h * 0.43, w * 0.018))
    hdr_sub_fs = max(2.2, min(13.5, hdr_box_h * 0.24, w * 0.010))
    hdr_title_y = hdr_y + hdr_box_h * 0.50
    hdr_sub_y = hdr_y + hdr_box_h * 0.84
    hdr_sw = max(0.6, min(2.8, 2.8 * ui_sc))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'{defs_root}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{_PARCHMENT}"/>'
        # Top catalog title bar
        f'<rect x="{pad}" y="{hdr_y}" width="{max(4, w - 2 * pad)}" height="{hdr_box_h}" rx="{_fmt(hdr_rx)}" '
        f'fill="{_REGALIA_PAPER}" stroke="{_VELLUM_EDGE}" stroke-width="{_fmt(hdr_sw)}"/>'
        f'<text x="{_fmt(pad + hdr_pad_x)}" y="{_fmt(hdr_title_y)}" font-family="Georgia, serif" font-size="{_fmt(hdr_title_fs)}" font-weight="bold" fill="{_INK}">'
        f'War Crowd &amp; Ratha Engine — 2.5D Warm-Crayon Showcase</text>'
        f'<text x="{_fmt(pad + hdr_pad_x)}" y="{_fmt(hdr_sub_y)}" font-family="Georgia, serif" font-size="{_fmt(hdr_sub_fs)}" fill="{_INK_SCENERY}">'
        f'4-Horse Animated Chariots · Spinning 12-Spoke Wheels · Layered Mythology Army Crowds · Epic Battle Composer</text>'
        f'{"".join(card_svgs)}'
        f'</svg>'
    )
