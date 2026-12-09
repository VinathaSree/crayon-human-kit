#!/usr/bin/env python3
"""mace_seismic_fx.py — Cinema-Grade Mace/Club Ground-Shatter & Seismic Combat Module.

Hand-synced, warm-crayon Indian mythology mace (Gada) combat & seismic impact effects
for `kit_v44.0.0_multiarm_duels_grapples_and_motion_studio`.

Supports five canonical mace warriors across `side`, `front`, and `3/4` (`three_quarter`)
views with the Gada handle locked directly to the character's gripping hand(s) at every
animation phase (`0.0..1.0`):
  - `hanuman`    (Bajrangbali Hanuman — `hanuman_gada`)
  - `bhima`      (Vrikodara Bhima — `bhima_gada`)
  - `vishnu`     (Chaturbhuja Vishnu — `kaumodaki`)
  - `duryodhana` (Kaurava Prince Duryodhana — `duryodhana_gada`)
  - `balarama`   (Haladhara Balarama — `balarama_gada`)

Primary Animations (v44.0.0 Heavy Weight, Full-Body Torque & Terraced Seismic Impact):
  1. `mace_ground_shatter_frame(...)`:
     - `0.00-0.30`: Deep Anticipation Wind-Up Crouch & Torso Counter-Torque (sunken
       planted crouch, leaned-back coiled torso, gathering warm-gold momentum rings,
       rising dust wisps, heavy mace inertia lag).
     - `0.30-0.48`: Explosive Centrifugal Down-Swing (full torso uncoil & forward lunge,
       sweeping multi-layered warm-gold/terracotta centrifugal smear arc locked directly
       to the mace head with concentric wind streaks and tangential sparks).
     - `0.48-0.56`: Crisp Hit-Stop Compression (ground-planted squash compression,
       incandescent impact starburst, crater shock-flash, and micro-tremor).
     - `0.56-1.00`: Bouncing Follow-Through Recoil & Terraced Seismic Eruption (damped
       elastic recoil bounce of torso and Gada, stepped terraced crater with uplifted
       sandstone lip plates, forked glowing fault-lines, flying 3-facet sandstone slabs
       on parabolic arcs, billowing concentric warm-ochre dust rings, and expanding
       elliptical seismic shockwaves).
  2. `mace_heavy_swing_frame(...)`:
     - Deep coiled wind-up crouch (`0.00-0.30`), full-body horizontal counter-torque
       sweep (`0.30-0.48`) with sweeping centrifugal warm-gold/terracotta smear locked
       to the mace head, crisp apex hit-stop compression (`0.48-0.56`), and bouncing
       follow-through recoil & heavy boot gravel-skid (`0.56-1.00`).
  3. `mace_whirl_crater_frame(...)`:
     - Coiled pre-leap crouch (`0.00-0.12`), leaping overhead centrifugal whirl
       (`0.12-0.36`), accelerating meteor dive (`0.36-0.48`), crisp hit-stop landing
       compression (`0.48-0.56`), and bouncing recoil into a radiant 8-petal golden
       lotus-crater slam (`0.56-1.00`) with terraced fault-lines, faceted sandstone
       slabs, and billowing warm-ochre dust rings.

Palette Policy:
  100% warm grainy Shin-chan crayon / Indian folk-art palette:
  warm ink (#2a1d14 / #2a1f45), parchment (#f4ead6), ivory (#faf2dc), antique gold
  (#d49a38), saffron (#e89c30), terracotta (#b85630), burnt umber (#6b4428), and
  stone ochre (#9a7d56). Zero pure black, zero pure white, zero neon RGB, zero cold cyan.
"""

from __future__ import annotations

import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

__version__ = "70.0.0"
KIT_VERSION = "70.0.0"
MAX_DUST_SCALE = 0.65

__all__ = [
    "__version__",
    "KIT_VERSION",
    "MAX_DUST_SCALE",
    "MACE_CANONS",
    "MACE_WEAPONS",
    "GADA_WEAPON_VARIANTS",
    "MACE_FX_NAMES",
    "USAGE_NOTES",
    "mace_ground_shatter_frame",
    "mace_heavy_swing_frame",
    "mace_whirl_crater_frame",
    "gada_overhead_clash_lock_frame",
    "gada_whirlwind_uppercut_frame",
    "gada_deflect_and_counter_frame",
    "mace_seismic_frame",
]

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE TOKENS (100% palette_audit --strict-fx safe)
# ---------------------------------------------------------------------------

INK_WARM = "#2a1d14"        # Primary warm woodcut/crayon ink
INK_INDIGO = "#2a1f45"      # Secondary warm indigo crayon ink
INK_UMBER = "#442c1c"       # Deep warm umber linework
SHADOW_UMBER = "#523828"    # Soft warm contact shadow

PARCHMENT_BG = "#f4ead6"    # Primary warm storybook parchment
PARCHMENT_AGED = "#eadbc0"  # Aged parchment vignette tone
PARCHMENT_EDGE = "#d2b682"  # Warm vellum rim tone
IVORY = "#faf2dc"           # Warm ivory highlight
CREAM_GLOW = "#fff4ca"      # Warm incandescent core highlight
SOLAR_CREAM = "#fff8dc"     # Soft sunlit core glint

GOLD_BRIGHT = "#f6d47a"     # Bright sunlit gold highlight
SAFFRON = "#e89c30"         # Blazing warm saffron
ANTIQUE_GOLD = "#d49a38"    # Antique temple gold
GOLD_DEEP = "#9c6b1c"       # Burnished deep gold shadow
BRONZE_WARM = "#b07838"     # Heavy war-bronze

TERRACOTTA = "#b85630"      # Warm terracotta fissure glow & clay
VERMILION = "#c84628"       # Sacred sindoor vermilion accent
EMBER_ORANGE = "#e07428"    # Glowing seismic ember orange
KUMKUM_DEEP = "#842e24"     # Deep kumkum / Kaurava crimson accent

BURNT_UMBER = "#6b4428"     # Deep earth & teak shaft umber
STONE_OCHRE = "#9a7d56"     # Warm battlefield sandstone ochre
STONE_LIGHT = "#c7b08c"     # Sunlit rock slab facet
STONE_DARK = "#5c432e"      # Shaded rock slab underside
DUST_PEACH = "#f0d4a8"      # Sunlit dust plume rim
DUST_TAN = "#d9bc8e"        # Midtone billowing dust plume
DUST_SHADOW = "#b6966b"     # Lower dust plume shadow

INDIGO_CLOTH = "#354a78"    # Balarama's signature nilambara dhoti
CRIMSON_ROYAL = "#9e3028"   # Duryodhana's regal crimson dhoti

# v70.0.0 Distinct Gada Variant Warm-Crayon Metal Tokens (0 pure black/white/neon/cold-cyan)
IRON_BRONZE_DARK = "#4a382c"  # Heavy dark iron-bronze shadow (bhima_lohagada)
IRON_BRONZE_MID = "#6e523a"   # Heavy hammered iron-bronze body
IRON_BRONZE_HI = "#b58d52"    # Warm burnished iron-bronze rim highlight
STEEL_WARM_DARK = "#59524c"   # Forged warm steel shadow (duryodhana_vajragada)
STEEL_WARM_MID = "#867e74"    # Octagonal faceted warm steel body
STEEL_WARM_HI = "#cfc5b4"     # Sunlit warm steel facet glint
ASURA_IRON_DARK = "#3e2d2a"   # Dark forged asura iron (asura_kantaka_gada)
ASURA_IRON_MID = "#624640"    # Forged iron-crimson midtone
ASURA_IRON_HI = "#a6755e"     # Forged warm-iron spike highlight

# Embedded crayon texture filter (deduplicated once per outer <svg>)
_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.0" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" '
    'values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.4 0 0 0 -0.15" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)

_CRAYON_FILTER_RE = re.compile(
    r'<filter\b[^>]*\bid\s*=\s*["\']crayon["\'][^>]*>.*?</filter>',
    re.DOTALL | re.IGNORECASE,
)
_EMPTY_DEFS_RE = re.compile(r'<defs>\s*</defs>', re.DOTALL | re.IGNORECASE)

# ---------------------------------------------------------------------------
# 2. REGISTRIES & STRUCTURED USAGE_NOTES
# ---------------------------------------------------------------------------

MACE_CANONS: Tuple[str, ...] = (
    "hanuman",
    "bhima",
    "vishnu",
    "duryodhana",
    "balarama",
    "asura",
)

MACE_FX_NAMES: Tuple[str, ...] = (
    "mace_ground_shatter",
    "mace_heavy_swing",
    "mace_whirl_crater",
    "gada_overhead_clash_lock",
    "gada_whirlwind_uppercut",
    "gada_deflect_and_counter",
)

MACE_WEAPONS: Dict[str, Dict[str, Any]] = {
    "hanuman_gada": {
        "display_name": "Hanuman Gada",
        "default_canon": "hanuman",
        "shaft_col": ANTIQUE_GOLD,
        "shaft_shade": GOLD_DEEP,
        "wrap_col": VERMILION,
        "head_main": SAFFRON,
        "head_hi": GOLD_BRIGHT,
        "head_shade": TERRACOTTA,
        "band_col": VERMILION,
        "gem_col": IVORY,
        "smear_outer": VERMILION,
        "smear_mid": SAFFRON,
        "smear_core": CREAM_GLOW,
        "fissure_glow": EMBER_ORANGE,
        "head_scale": 1.08,
        "style": "lotus_sun",
    },
    "bhima_gada": {
        "display_name": "Bhima Gada",
        "default_canon": "bhima",
        "shaft_col": BURNT_UMBER,
        "shaft_shade": STONE_DARK,
        "wrap_col": TERRACOTTA,
        "head_main": BRONZE_WARM,
        "head_hi": ANTIQUE_GOLD,
        "head_shade": BURNT_UMBER,
        "band_col": ANTIQUE_GOLD,
        "gem_col": SAFFRON,
        "smear_outer": TERRACOTTA,
        "smear_mid": ANTIQUE_GOLD,
        "smear_core": IVORY,
        "fissure_glow": TERRACOTTA,
        "head_scale": 1.16,
        "style": "studded_war",
    },
    "kaumodaki": {
        "display_name": "Kaumodaki",
        "default_canon": "vishnu",
        "shaft_col": ANTIQUE_GOLD,
        "shaft_shade": GOLD_DEEP,
        "wrap_col": SAFFRON,
        "head_main": ANTIQUE_GOLD,
        "head_hi": SOLAR_CREAM,
        "head_shade": GOLD_DEEP,
        "band_col": TERRACOTTA,
        "gem_col": CREAM_GLOW,
        "smear_outer": ANTIQUE_GOLD,
        "smear_mid": GOLD_BRIGHT,
        "smear_core": SOLAR_CREAM,
        "fissure_glow": SAFFRON,
        "head_scale": 1.06,
        "style": "divine_lotus",
    },
    "duryodhana_gada": {
        "display_name": "Duryodhana Gada",
        "default_canon": "duryodhana",
        "shaft_col": STONE_DARK,
        "shaft_shade": INK_UMBER,
        "wrap_col": KUMKUM_DEEP,
        "head_main": KUMKUM_DEEP,
        "head_hi": ANTIQUE_GOLD,
        "head_shade": INK_UMBER,
        "band_col": ANTIQUE_GOLD,
        "gem_col": EMBER_ORANGE,
        "smear_outer": KUMKUM_DEEP,
        "smear_mid": TERRACOTTA,
        "smear_core": GOLD_BRIGHT,
        "fissure_glow": VERMILION,
        "head_scale": 1.10,
        "style": "spiked_royal",
    },
    "balarama_gada": {
        "display_name": "Balarama Gada",
        "default_canon": "balarama",
        "shaft_col": BRONZE_WARM,
        "shaft_shade": BURNT_UMBER,
        "wrap_col": INDIGO_CLOTH,
        "head_main": ANTIQUE_GOLD,
        "head_hi": GOLD_BRIGHT,
        "head_shade": BRONZE_WARM,
        "band_col": INDIGO_CLOTH,
        "gem_col": IVORY,
        "smear_outer": BRONZE_WARM,
        "smear_mid": SAFFRON,
        "smear_core": IVORY,
        "fissure_glow": ANTIQUE_GOLD,
        "head_scale": 1.12,
        "style": "iron_banded",
    },
    "bhima_lohagada": {
        "display_name": "Bhima Lohagada (Heavy Iron-Bronze)",
        "default_canon": "bhima",
        "shaft_col": IRON_BRONZE_MID,
        "shaft_shade": IRON_BRONZE_DARK,
        "wrap_col": TERRACOTTA,
        "head_main": IRON_BRONZE_MID,
        "head_hi": IRON_BRONZE_HI,
        "head_shade": IRON_BRONZE_DARK,
        "band_col": ANTIQUE_GOLD,
        "gem_col": SAFFRON,
        "smear_outer": TERRACOTTA,
        "smear_mid": ANTIQUE_GOLD,
        "smear_core": CREAM_GLOW,
        "fissure_glow": EMBER_ORANGE,
        "head_scale": 1.20,
        "style": "lohagada_iron",
    },
    "duryodhana_vajragada": {
        "display_name": "Duryodhana Vajragada (Octagonal Steel-Gold)",
        "default_canon": "duryodhana",
        "shaft_col": STEEL_WARM_MID,
        "shaft_shade": STEEL_WARM_DARK,
        "wrap_col": KUMKUM_DEEP,
        "head_main": STEEL_WARM_MID,
        "head_hi": STEEL_WARM_HI,
        "head_shade": STEEL_WARM_DARK,
        "band_col": ANTIQUE_GOLD,
        "gem_col": VERMILION,
        "smear_outer": VERMILION,
        "smear_mid": GOLD_BRIGHT,
        "smear_core": SOLAR_CREAM,
        "fissure_glow": VERMILION,
        "head_scale": 1.13,
        "style": "octagonal_steel_gold",
    },
    "asura_kantaka_gada": {
        "display_name": "Asura Kantaka-Gada (Spiked Iron-Crimson)",
        "default_canon": "asura",
        "shaft_col": ASURA_IRON_MID,
        "shaft_shade": ASURA_IRON_DARK,
        "wrap_col": KUMKUM_DEEP,
        "head_main": ASURA_IRON_MID,
        "head_hi": ASURA_IRON_HI,
        "head_shade": ASURA_IRON_DARK,
        "band_col": KUMKUM_DEEP,
        "gem_col": EMBER_ORANGE,
        "smear_outer": KUMKUM_DEEP,
        "smear_mid": VERMILION,
        "smear_core": GOLD_BRIGHT,
        "fissure_glow": VERMILION,
        "head_scale": 1.16,
        "style": "spiked_kantaka",
    },
}

GADA_WEAPON_VARIANTS: Tuple[str, ...] = tuple(MACE_WEAPONS.keys())

_WEAPON_ALIASES: Dict[str, str] = {
    "hanuman_gada": "hanuman_gada",
    "hanuman": "hanuman_gada",
    "gada": "hanuman_gada",
    "bhima_gada": "bhima_gada",
    "bhima": "bhima_gada",
    "kaumodaki": "kaumodaki",
    "gada_kaumodaki": "kaumodaki",
    "vishnu_gada": "kaumodaki",
    "duryodhana_gada": "duryodhana_gada",
    "duryodhana": "duryodhana_gada",
    "balarama_gada": "balarama_gada",
    "balarama": "balarama_gada",
    "maudgala": "bhima_gada",
    "bhima_lohagada": "bhima_lohagada",
    "lohagada": "bhima_lohagada",
    "iron_gada": "bhima_lohagada",
    "duryodhana_vajragada": "duryodhana_vajragada",
    "vajragada": "duryodhana_vajragada",
    "steel_gada": "duryodhana_vajragada",
    "octagonal_gada": "duryodhana_vajragada",
    "asura_kantaka_gada": "asura_kantaka_gada",
    "kantaka_gada": "asura_kantaka_gada",
    "asura_gada": "asura_kantaka_gada",
    "spiked_gada": "asura_kantaka_gada",
    "gada_spiked": "asura_kantaka_gada",
    "gada_hero": "hanuman_gada",
    "hanuman_suvarnagada": "hanuman_gada",
    "suvarnagada": "hanuman_gada",
    "mudgara": "bhima_lohagada",
    "asura": "asura_kantaka_gada",
}

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "mace_ground_shatter": {
        "title": "Mace Overhead Ground-Shatter Slam (v44 Heavy Momentum & Terraced Crater)",
        "when_to_use": (
            "Use for seismic climax beats where raw physical or divine strength splits the "
            "earth—Hanuman shattering Lanka's ramparts or halting demon legions, Bhima "
            "cracking Kurukshetra's ground during Gada-Yuddha, or Duryodhana/Balarama "
            "delivering an intimidating tremor slam."
        ),
        "avoid_when": (
            "Avoid during quiet palace counsel, subtle dialogue exchanges, aerial dogfights "
            "with no ground plane, or rapid fencing/archery exchanges where a heavy planted "
            "earth-shatter breaks spatial continuity."
        ),
        "narration_beats": [
            "0.00-0.30 (Deep Wind-Up Crouch & Counter-Torque): Narrator builds tension ('Coiling low, raising his mighty gada skyward...').",
            "0.30-0.48 (Centrifugal Meteor Down-Swing): Explosive action verb ('...he brought it crashing down!') synced to the mace-locked gold/terracotta smear arc.",
            "0.48-0.56 (Hit-Stop Compression): 2-frame crisp impact freeze & starburst compression right as the Gada head slams the sandstone ground.",
            "0.56-1.00 (Bouncing Recoil & Terraced Seismic Eruption): Pause 0.4-0.8s for seismic rumble as terraced crater lips uplift, forked fault-lines race, 3-facet sandstone slabs launch on parabolic arcs, and warm-ochre dust rings billow.",
        ],
        "recommended_views": {
            "side": "Best for showing full-body deep crouch, counter-torque overhead arc, forward lunge, terraced uplifted lip plates, and racing horizontal fault-lines.",
            "front": "Best for visceral YouTube Shorts hooks—camera-facing foreshortened Gada with asymmetric shoulder torque splitting radial V-cracks and faceted sandstone slabs straight toward the viewer.",
            "three_quarter": "Best for heroic diagonal composition bridging two-shot confrontations with diagonal terraced fault-lines.",
        },
        "recommended_sfx": [
            "whoosh_heavy_overhead_0.32s",
            "seismic_earth_crack_sub_boom_0.48s",
            "rock_slabs_tumble_debris_0.54s",
            "warm_dust_settle_rumble_0.74s",
        ],
    },
    "mace_heavy_swing": {
        "title": "Torso-Driven Horizontal Mace Sweep (v44 Centrifugal Torque & Recoil)",
        "when_to_use": (
            "Use for sweeping crowd-clearers, chariot-smashing side cleaves, or Gada-Yuddha "
            "duel exchanges (Bhima vs. Duryodhana, Balarama's training demonstrations) where "
            "heavy centrifugal momentum drives horizontally across the frame with skidding boots."
        ),
        "avoid_when": (
            "Avoid when the script specifically calls for a downward crater impact, a divine "
            "aerial descent, or tight vertical framing where a wide horizontal arc would feel cramped."
        ),
        "narration_beats": [
            "0.00-0.30 (Deep Coiled Wind-Up): Warrior sinks into a low crouch and coils torso back before unleashing.",
            "0.30-0.48 (Centrifugal Horizontal Sweep): Sync the mace-locked warm-gold/terracotta smear apex to 'swept', 'smashed', or 'hurled aside'.",
            "0.48-0.56 (Apex Hit-Stop Compression): Crisp kinetic freeze-compression & air-burst shock at maximum horizontal extension.",
            "0.56-1.00 (Bouncing Recoil & Skid Brake): Elastic follow-through recoil as the boot gravel-skid and ochre dust rings settle.",
        ],
        "recommended_views": {
            "side": "Best for lateral battlefield clearing and clear silhouette of the centrifugal arc and dust-skid trail.",
            "front": "Best for wide foreshortened club sweep slicing right across the viewer's lens.",
            "three_quarter": "Best for dynamic duel counter-swings with full diagonal torso counter-torque.",
        },
        "recommended_sfx": [
            "cloth_coil_tension_0.12s",
            "heavy_iron_club_whistle_0.34s",
            "impact_air_boom_0.48s",
            "boot_gravel_skid_0.54s",
        ],
    },
    "mace_whirl_crater": {
        "title": "Leaping Overhead Whirl into Terraced Golden Lotus-Crater Slam (v44)",
        "when_to_use": (
            "Use for mythic finishers and divine interventions—Lord Vishnu descending with "
            "Kaumodaki to vanquish an asura, or Hanuman's soaring leap-slam where sacred "
            "geometry (golden lotus crater) elevates the strike from brute force to cosmic dharma."
        ),
        "avoid_when": (
            "Avoid for grounded, gritty mortal sparring or interior temple rooms with low ceilings "
            "where an airborne overhead whirl and blooming lotus crater feel out of place."
        ),
        "narration_beats": [
            "0.00-0.12 (Coiled Pre-Leap Crouch): Deep grounded anticipation crouch loading the vault.",
            "0.12-0.36 (Airborne Centrifugal Whirl): Spinning golden/terracotta whirl rings locked to the mace head.",
            "0.36-0.48 (Meteor Dive): Brief breathless accelerating drop with golden dive ribbons.",
            "0.48-0.56 (Hit-Stop Lotus-Crater Compression): Sacred resonant gong + crisp ground squash compression.",
            "0.56-1.00 (Bouncing Recoil & Lotus-Crater Eruption): 8-petal golden lotus crater blooms over terraced fault-lines, flying faceted sandstone slabs, and billowing ochre dust rings.",
        ],
        "recommended_views": {
            "side": "Best for showcasing the coiled leap height, spinning overhead rings, and terraced lotus spread.",
            "front": "Best for iconic deity-reveal finishers with symmetrical lotus-crater geometry.",
            "three_quarter": "Best for epic establishing climax shots.",
        },
        "recommended_sfx": [
            "golden_mace_whirl_hum_0.12s",
            "divine_dive_rush_0.36s",
            "temple_gong_seismic_slam_0.48s",
            "crystalline_stone_shimmer_0.66s",
        ],
    },
    "gada_overhead_clash_lock": {
        "title": "Gada-Yuddha Overhead Clash Lock & 2-Frame Warm-Ink Impact Cut (v70)",
        "when_to_use": (
            "Use for iconic Mahabharata or Puranic mace-duel climaxes (Bhima vs. Duryodhana "
            "at Samantapanchaka, or Hanuman vs. a mace-wielding Asura) where two titans collide "
            "distinct Gadas overhead in a thunderous test of raw strength."
        ),
        "avoid_when": (
            "Avoid for solo training montages, stealth ambushes, or ground-crater finishers "
            "where no opposing mace-wielder is present in frame."
        ),
        "narration_beats": [
            "0.00-0.36 (Twin Overhead Charge): Both warriors surge inward, raising distinct Gadas high ('Iron met steel above Kurukshetra...').",
            "0.36-0.46 (2-Frame Warm-Ink Impact Cut): High-contrast warm-ink & solar-cream sakuga flash right as the mace heads collide.",
            "0.46-0.78 (Overhead Clash Lock): Concentric golden-vermilion shockwave rings pulse outward with flying metallic sparks and braced micro-tremor.",
            "0.78-1.00 (Braced Stance Recoil): Elastic push-back recoil with bounded foot-skid dust (capped at MAX_DUST_SCALE=0.65).",
        ],
        "recommended_views": {
            "side": "Best for classic two-warrior silhouette symmetry showing distinct mace heads locked in an overhead X-clash.",
            "three_quarter": "Best for cinematic diagonal depth staging between foreground attacker and background rival.",
            "front": "Best for high-impact YouTube Shorts duel thumbnails with radial golden-vermilion shockwaves framing both fighters.",
        },
        "recommended_sfx": [
            "blade_slash_whoosh_0.18s",
            "impact_thunder_thump_0.40s",
            "weapon_shatter_crack_0.42s",
            "chariot_hooves_rumble_0.78s",
        ],
        "supported_variants": [
            "bhima_lohagada",
            "duryodhana_vajragada",
            "asura_kantaka_gada",
            "hanuman_gada",
            "kaumodaki",
            "balarama_gada",
        ],
    },
    "gada_whirlwind_uppercut": {
        "title": "Gada-Yuddha Low-Coil Whirlwind Uppercut (v70)",
        "when_to_use": (
            "Use for explosive counter-launches, breaking an opponent's guard from a low grounded "
            "Gada-Yuddha crouch, or showcasing Bhima/Hanuman's upward centrifugal power without "
            "overwhelming dust clouds."
        ),
        "avoid_when": (
            "Avoid when a downward earth-splitting slam or two-warrior clash lock is specifically "
            "scripted."
        ),
        "narration_beats": [
            "0.00-0.32 (Low Coiled Gada-Yuddha Stance): Deep planted crouch coiling the mace head low beside the trailing knee.",
            "0.32-0.56 (Rising Whirlwind Uppercut): Explosive upward uncoil with tapered golden-terracotta arc smear and bounded foot dust (MAX_DUST_SCALE=0.65).",
            "0.56-0.66 (High Apex Hit-Stop): Crisp overhead air-cleave starburst and rising warm-gold sparks.",
            "0.66-1.00 (Heroic Follow-Through): Elastic recoil settle holding the victorious high guard.",
        ],
        "recommended_views": {
            "side": "Best for reading the full low-to-high parabolic uppercut crescent.",
            "three_quarter": "Best for dynamic rising torso torque and foreground-to-sky mace sweep.",
            "front": "Best for dramatic camera-crossing upward uppercut hooks.",
        },
        "recommended_sfx": [
            "blade_slash_whoosh_0.34s",
            "impact_thunder_thump_0.56s",
            "fire_whoosh_ignite_0.40s",
        ],
    },
    "gada_deflect_and_counter": {
        "title": "Gada-Yuddha Diagonal Shaft Parry into Explosive Rib-Strike Counter (v70)",
        "when_to_use": (
            "Use for tactical martial-arts mastery beats in Gada-Yuddha (turning defense into "
            "offense)—deflecting a heavy overhead/diagonal Asura or Kaurava blow off the mace "
            "shaft and immediately ripping an explosive horizontal counter into the rival's ribs."
        ),
        "avoid_when": (
            "Avoid for long-range Astra duels or non-contact standoff scenes."
        ),
        "narration_beats": [
            "0.00-0.28 (Incoming Strike & Diagonal Guard): Opponent drives a heavy strike while hero braces into a diagonal shaft parry.",
            "0.28-0.46 (Shaft Parry & Spark Fan): Metallic deflection burst knocks the rival's mace high and opens their flank.",
            "0.46-0.72 (Explosive Horizontal Rib-Strike Counter): Blistering horizontal smear + 2-frame warm-ink impact cut straight into the rival's ribs.",
            "0.72-1.00 (Staggered Recoil): Rival reels backward with bounded foot-skid dust while hero holds a commanding follow-through.",
        ],
        "recommended_views": {
            "side": "Best for crisp martial readability of the diagonal shaft parry and horizontal rib-strike trajectory.",
            "three_quarter": "Best for cinematic duel pacing with clear weapon-variant contrast.",
            "front": "Best for intense close-quarters counter-punch framing.",
        },
        "recommended_sfx": [
            "weapon_shatter_crack_0.30s",
            "blade_slash_whoosh_0.48s",
            "impact_thunder_thump_0.58s",
            "hurt_grunt_recoil_0.66s",
        ],
    },
}

# ---------------------------------------------------------------------------
# 3. DETERMINISTIC MATH, EASING & SVG GEOMETRY HELPERS (NaN/Inf SAFE)
# ---------------------------------------------------------------------------

def _next_uid(prefix: str = "msfx") -> str:
    return f"{prefix}{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "msfx") -> str:
    if not uid:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid))
    return cleaned or _next_uid(prefix)


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return default
    return x if math.isfinite(x) else default


def _safe_dim(v: Any, default: int) -> int:
    x = _safe_float(v, float(default))
    return max(64, int(round(x)))


def _clamp(v: float, lo: float, hi: float) -> float:
    x = _safe_float(v, lo)
    if lo > hi:
        lo, hi = hi, lo
    return lo if x < lo else (hi if x > hi else x)


def _clamp01(u: float) -> float:
    return _clamp(_safe_float(u, 0.0), 0.0, 1.0)


def _lerp(a: float, b: float, u: float) -> float:
    af = _safe_float(a, 0.0)
    bf = _safe_float(b, 0.0)
    uf = _safe_float(u, 0.0)
    return af + (bf - af) * uf


def _smoothstep(u: float) -> float:
    t = _clamp01(u)
    return t * t * (3.0 - 2.0 * t)


def _ease_out_cubic(u: float) -> float:
    t = 1.0 - _clamp01(u)
    return 1.0 - t * t * t


def _ease_in_cubic(u: float) -> float:
    t = _clamp01(u)
    return t * t * t


def _ease_in_quad(u: float) -> float:
    t = _clamp01(u)
    return t * t


def _hash01(idx: int, seed: int = 37) -> float:
    n = (int(idx) * 73856093) ^ (int(seed) * 19349663)
    n = ((n >> 13) ^ n) * 1274126177
    n = (n >> 16) ^ n
    return (n & 0x7FFFFFFF) / float(0x7FFFFFFF)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.1f}"


def _norm_view(view: Any) -> str:
    v = str(view or "side").strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("3/4", "3_4", "three_quarter", "threequarter", "tq"):
        return "three_quarter"
    if v in ("front", "frontal", "camera"):
        return "front"
    return "side"


def _resolve_weapon_spec(
    weapon: Optional[str],
    canon: str,
    weapon_variant: Optional[str] = None,
) -> Dict[str, Any]:
    """Resolve distinct Gada variant spec, prioritizing explicit `weapon_variant` over `weapon`.

    Gracefully recognizes `weapon_blunt_vajra` variant names (`gada_hero`, `gada_spiked`,
    `gada_kaumodaki`, `mudgara`) as well as canonical v70 Gada-Yuddha variants
    (`bhima_lohagada`, `duryodhana_vajragada`, `asura_kantaka_gada`).
    """
    for raw in (weapon_variant, weapon):
        key = str(raw or "").strip().lower().replace("-", "_").replace(" ", "_")
        if not key:
            continue
        if key in MACE_WEAPONS:
            return MACE_WEAPONS[key]
        if key in _WEAPON_ALIASES:
            return MACE_WEAPONS[_WEAPON_ALIASES[key]]
        # Graceful substring matching for weapon_blunt_vajra or descriptive names
        if "loha" in key or "iron" in key or "bronze" in key:
            return MACE_WEAPONS["bhima_lohagada"]
        if "vajra" in key or "octag" in key or "steel" in key:
            return MACE_WEAPONS["duryodhana_vajragada"]
        if "kantaka" in key or "spike" in key or "asura" in key:
            return MACE_WEAPONS["asura_kantaka_gada"]
        if "kaumodaki" in key or "vishnu" in key:
            return MACE_WEAPONS["kaumodaki"]
        if "balarama" in key:
            return MACE_WEAPONS["balarama_gada"]
    c = str(canon or "hanuman").strip().lower()
    if c in _WEAPON_ALIASES:
        return MACE_WEAPONS[_WEAPON_ALIASES[c]]
    return MACE_WEAPONS["hanuman_gada"]


def _strip_crayon_defs(svg_text: str) -> str:
    s = _CRAYON_FILTER_RE.sub("", svg_text)
    s = _EMPTY_DEFS_RE.sub("", s)
    return s


def _rot_pt(pt: Tuple[float, float], piv: Tuple[float, float], deg: float) -> Tuple[float, float]:
    if not deg or not math.isfinite(deg):
        return pt
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - piv[0], pt[1] - piv[1]
    return (piv[0] + dx * c - dy * s, piv[1] + dx * s + dy * c)


def _apply_scale_about(
    pt_x: float,
    pt_y: float,
    ox: float,
    oy: float,
    sx: float,
    sy: float,
) -> Tuple[float, float]:
    """Apply ground-planted squash/stretch scale about (ox, oy) so grip stays 100% hand-locked."""
    return (ox + (pt_x - ox) * sx, oy + (pt_y - oy) * sy)


def _body_squash_transform(ox: float, oy: float, sx: float, sy: float) -> str:
    sx_c = _clamp(sx, 0.80, 1.25)
    sy_c = _clamp(sy, 0.80, 1.25)
    return (
        f"translate({_fmt(ox)} {_fmt(oy)}) "
        f"scale({sx_c:.3f} {sy_c:.3f}) "
        f"translate({_fmt(-ox)} {_fmt(-oy)})"
    )


def _compute_impact_dynamics(
    p: float,
    hit_start: float = 0.48,
    hit_end: float = 0.56,
) -> Dict[str, Any]:
    """Compute crisp hit-stop compression (`0.48-0.56`) & damped bouncing recoil (`0.56-1.00`)."""
    p_c = _clamp01(p)
    if p_c < hit_start:
        return {
            "in_hitstop": False,
            "is_impact": False,
            "hit_u": 0.0,
            "recoil_u": 0.0,
            "imp_u": 0.0,
            "bounce": 0.0,
            "squash_x": 1.0,
            "squash_y": 1.0,
            "rebound_px": 0.0,
        }
    if p_c <= hit_end:
        hu = _clamp01((p_c - hit_start) / max(1e-5, hit_end - hit_start))
        comp = math.sin(hu * math.pi * 0.88)
        return {
            "in_hitstop": True,
            "is_impact": True,
            "hit_u": hu,
            "recoil_u": 0.0,
            "imp_u": 0.14 + 0.16 * hu,
            "bounce": 0.0,
            "squash_x": 1.0 + 0.075 * comp,
            "squash_y": 1.0 - 0.095 * comp,
            "rebound_px": -4.5 * comp,
        }
    ru = _clamp01((p_c - hit_end) / max(1e-5, 1.0 - hit_end))
    # Damped elastic bounce: rises sharply out of hit-stop compression, dips, settles
    bounce = math.exp(-4.0 * ru) * math.sin(ru * math.pi * 2.45)
    return {
        "in_hitstop": False,
        "is_impact": True,
        "hit_u": 1.0,
        "recoil_u": ru,
        "imp_u": 0.30 + 0.70 * ru,
        "bounce": bounce,
        "squash_x": 1.0 - 0.048 * bounce,
        "squash_y": 1.0 + 0.058 * bounce,
        "rebound_px": max(-3.0, bounce * 18.0),
    }


def _tapered_ribbon_path(
    pts: List[Tuple[float, float]],
    widths: List[float],
    w: Optional[int] = None,
    h: Optional[int] = None,
    margin: float = 10.0,
) -> str:
    """Build a smooth closed tapered ribbon polygon along a polyline with optional border clamp."""
    if len(pts) < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy)
        if not math.isfinite(L) or L < 1e-4:
            L = 1.0
            nx, ny = 0.0, -1.0
        else:
            nx, ny = -dy / L, dx / L
        hw = max(0.2, _safe_float(widths[i], 1.0)) * 0.5
        lx, ly = x + nx * hw, y + ny * hw
        rx, ry = x - nx * hw, y - ny * hw
        if w is not None and h is not None:
            lx = _clamp(lx, margin, w - margin)
            ly = _clamp(ly, margin, h - margin)
            rx = _clamp(rx, margin, w - margin)
            ry = _clamp(ry, margin, h - margin)
        left_pts.append((lx, ly))
        right_pts.append((rx, ry))
    poly = left_pts + list(reversed(right_pts))
    parts = [f"M{_fmt(poly[0][0])} {_fmt(poly[0][1])}"]
    for px, py in poly[1:]:
        parts.append(f"L{_fmt(px)} {_fmt(py)}")
    parts.append("Z")
    return " ".join(parts)


def _poly_path(pts: List[Tuple[float, float]], closed: bool = True) -> str:
    if not pts:
        return ""
    out = [f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
    for x, y in pts[1:]:
        out.append(f"L{_fmt(x)} {_fmt(y)}")
    if closed:
        out.append("Z")
    return " ".join(out)


# ---------------------------------------------------------------------------
# 4. CANON CHARACTER BUILDERS & EXACT WORLD-SPACE HAND ANCHOR EXTRACTION
# ---------------------------------------------------------------------------

def _build_mace_character(
    canon: str,
    uid: str,
    view: str,
    facing: int,
    arms: List[Any],
    legs: Optional[Dict[str, Any]],
    tilt: float,
    head_tilt: float,
    expression: str,
    halo: bool,
) -> Any:
    """Build any of the 5 mace canons (hanuman, bhima, vishnu, duryodhana, balarama)."""
    import crayon_human as ch
    import myth_gods as mg

    c = str(canon or "hanuman").strip().lower()
    vw = _norm_view(view)
    fc = 1 if facing >= 0 else -1

    if c == "hanuman":
        return mg.hanuman(
            uid=uid,
            em=expression,
            arms=arms,
            view=vw,
            facing=fc,
            halo=halo,
            hide_hand_weapon=True,
            tilt=tilt,
            head_tilt=head_tilt,
            legs=legs,
        )

    if c == "vishnu":
        # Chaturbhuja Vishnu: preserve upper rear arms (shankha & chakra) while
        # driving primary front/lower arms for hand-synced Kaumodaki swings.
        if vw == "side":
            near_side = "L" if fc > 0 else "R"
            far_side = "R" if fc > 0 else "L"
            upper_arms = [
                ch.Arm(near_side, -66, -34, hand="fist", hold="shankha", hold_angle=-18 * fc, dy=-14, back=True),
                ch.Arm(far_side, 78, 122, hand="open", hold="chakra", dy=-14, back=True),
            ]
        else:
            upper_arms = [
                ch.Arm("L", 68, 158, hand="fist", hold="shankha", dy=-14, back=True),
                ch.Arm("R", 68, 158, hand="open", hold="chakra", dy=-14, back=True),
            ]
        v_arms = list(arms) + upper_arms
        return mg.vishnu(
            uid=uid,
            em=expression,
            arms=v_arms,
            view=vw,
            facing=fc,
            halo=halo,
            hide_hand_weapon=False,
            tilt=tilt,
            head_tilt=head_tilt,
            legs=legs,
        )

    if c == "bhima":
        F = ch.Figure(
            uid,
            gender="male",
            pose="stand",
            skin="brown",
            hair="curly",
            hair_color=INK_WARM,
            beard="handlebar",
            build=1.26,
            upper="thread",
            lower="dhoti",
            lower_color=ANTIQUE_GOLD,
            trim=TERRACOTTA,
            jewelry=("tilak", "armlets", "bangles", "necklace"),
            expression=expression,
            view=vw,
            facing=fc,
            arms=arms,
            legs=legs,
            tilt=tilt,
            head_tilt=head_tilt,
        )
        # Warrior forehead band + Pandava gold emblem
        if vw == "side":
            band = (
                f'<path d="M446 664 Q534 636 624 662" fill="none" stroke="{TERRACOTTA}" stroke-width="18"/>'
                f'<path d="M452 664 l-30 18 l10 -28 Z" fill="{TERRACOTTA}" stroke="{INK_INDIGO}" stroke-width="4"/>'
                f'<circle cx="614" cy="656" r="9" fill="{GOLD_BRIGHT}" stroke="{INK_INDIGO}" stroke-width="3"/>'
            )
            if fc < 0:
                band = f'<g transform="translate(1080 0) scale(-1 1)">{band}</g>'
        else:
            band = (
                f'<path d="M462 668 Q540 636 618 668" fill="none" stroke="{TERRACOTTA}" stroke-width="19"/>'
                f'<circle cx="540" cy="648" r="11" fill="{GOLD_BRIGHT}" stroke="{INK_INDIGO}" stroke-width="3.5"/>'
            )
        F.add("headwear", band)
        return F

    if c == "duryodhana":
        F = ch.Figure(
            uid,
            gender="male",
            pose="stand",
            skin="tan",
            hair="short",
            hair_color=INK_WARM,
            beard="handlebar",
            build=1.22,
            upper="bare",
            lower="dhoti",
            lower_color=CRIMSON_ROYAL,
            trim=ANTIQUE_GOLD,
            jewelry=("tilak", "armlets", "bangles", "necklace"),
            expression=expression,
            view=vw,
            facing=fc,
            arms=arms,
            legs=legs,
            tilt=tilt,
            head_tilt=head_tilt,
        )
        # Regal Kaurava spiked gold crown
        crown = (
            f'<path d="M468 656 L484 568 L512 612 L540 546 L568 612 L596 568 L612 656 Q540 634 468 656 Z" '
            f'fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M474 652 Q540 632 606 652" fill="none" stroke="{KUMKUM_DEEP}" stroke-width="10"/>'
            f'<circle cx="540" cy="612" r="10" fill="{VERMILION}" stroke="{INK_INDIGO}" stroke-width="3"/>'
        )
        if vw == "side":
            crown = f'<g transform="translate(540 640) scale(0.86 0.96) translate(-540 -640)">{crown}</g>'
        F.add("headwear", crown)
        return F

    if c == "balarama":
        F = ch.Figure(
            uid,
            gender="male",
            pose="stand",
            skin="fair",
            hair="short",
            hair_color=INK_WARM,
            build=1.24,
            upper="thread",
            lower="dhoti",
            lower_color=INDIGO_CLOTH,
            trim=ANTIQUE_GOLD,
            jewelry=("tilak", "armlets", "bangles", "necklace"),
            expression=expression,
            view=vw,
            facing=fc,
            arms=arms,
            legs=legs,
            tilt=tilt,
            head_tilt=head_tilt,
        )
        # Royal Vrishni crown & indigo-gold band
        crown = (
            f'<path d="M472 656 Q486 576 540 554 Q594 576 608 656 Q540 636 472 656 Z" '
            f'fill="{ANTIQUE_GOLD}" stroke="{INK_INDIGO}" stroke-width="6.5"/>'
            f'<path d="M476 650 Q540 632 604 650" fill="none" stroke="{INDIGO_CLOTH}" stroke-width="11"/>'
            f'<circle cx="540" cy="602" r="10" fill="{IVORY}" stroke="{INK_INDIGO}" stroke-width="3"/>'
        )
        if vw == "side":
            crown = f'<g transform="translate(540 640) scale(0.86 0.96) translate(-540 -640)">{crown}</g>'
        F.add("headwear", crown)
        return F

    if c == "asura":
        F = ch.Figure(
            uid,
            gender="male",
            pose="stand",
            skin="dark",
            hair="curly",
            hair_color=INK_WARM,
            beard="handlebar",
            build=1.28,
            upper="bare",
            lower="dhoti",
            lower_color=KUMKUM_DEEP,
            trim=BRONZE_WARM,
            jewelry=("tilak", "armlets", "bangles", "necklace"),
            expression=expression,
            view=vw,
            facing=fc,
            arms=arms,
            legs=legs,
            tilt=tilt,
            head_tilt=head_tilt,
        )
        # Horned forged iron-bronze Asura war-crown
        crown = (
            f'<path d="M462 658 L446 574 L492 612 L540 554 L588 612 L634 574 L618 658 Q540 634 462 658 Z" '
            f'fill="{ASURA_IRON_MID}" stroke="{INK_WARM}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M468 652 Q540 632 612 652" fill="none" stroke="{KUMKUM_DEEP}" stroke-width="11"/>'
            f'<polygon points="540,584 554,616 540,630 526,616" fill="{EMBER_ORANGE}" stroke="{INK_WARM}" stroke-width="3"/>'
        )
        if vw == "side":
            crown = f'<g transform="translate(540 640) scale(0.86 0.96) translate(-540 -640)">{crown}</g>'
        F.add("headwear", crown)
        return F

    # Fallback: hanuman
    return mg.hanuman(
        uid=uid,
        em=expression,
        arms=arms,
        view=vw,
        facing=fc,
        halo=halo,
        hide_hand_weapon=True,
        tilt=tilt,
        head_tilt=head_tilt,
        legs=legs,
    )


def _compute_hand_world_anchor(fig: Any, arm_index: int = 0) -> Tuple[float, float, float]:
    """Compute exact world-space (gx, gy, forearm_angle_deg) of a Figure's gripping hand.

    Mirrors `Figure._arms`, `Figure._arms_side`, `Figure._arms_tq`, and `Figure.svg`
    transforms so the Gada handle locks directly into the character's gripping fist
    with zero floating gap across every canon, view, and torso tilt.
    """
    a = fig.arms[arm_index]
    vw = getattr(fig, "view", "front")
    fd = getattr(fig, "facing", 1)
    is_kid = getattr(fig, "age", "adult") in ("child", "infant")

    if vw == "side":
        bm = fig._body_metrics_side()
        is_far = (a.sd == fd) or a.back
        prof = (fig.legs or {}).get("profile", 0)
        ul = a.ul * ((0.78 if fig.age == "infant" else 0.84) if is_kid else 1.0)
        fl = a.fl * ((0.78 if fig.age == "infant" else 0.84) if is_kid else 1.0)
        sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
        sy = 982.0 + a.dy
        if is_kid:
            sy = 905.0 + (sy - 905.0) * 0.88
        if prof:
            u_ang = (a.sd * a.upper) * fd
            bend = 22.0 if u_ang > 4.0 else 12.0
            f_ang = u_ang + bend
        else:
            u_ang = (a.sd * a.upper) * fd
            raw_f = (a.sd * a.fore) * fd
            if (a.sd * fd) < 0 and a.fore > a.upper:
                f_ang = min(u_ang - 6.0, raw_f)
            else:
                f_ang = max(u_ang + 6.0, raw_f)
        ex = sx + fd * ul * math.sin(math.radians(u_ang))
        ey = sy + ul * math.cos(math.radians(u_ang))
        wx = ex + fd * fl * math.sin(math.radians(f_ang))
        wy = ey + fl * math.cos(math.radians(f_ang))
        E, W = (ex, ey), (wx, wy)
    elif vw == "three_quarter":
        is_far = (a.sd == fd) or a.back
        sw_a = (fig.sw * (0.72 if is_far else 0.94)) - (10.0 if is_kid else 6.0)
        _, E, W = a.joints(sw_a)
    else:
        sw_use = fig.sw - 8 if fig.sw != 148 else 140
        _, E, W = a.joints(sw_use)

    # Palm/fist grip center sits 26 local units past wrist along the forearm axis
    fore_rad = math.atan2(W[1] - E[1], W[0] - E[0])
    gx_loc = W[0] + 26.0 * math.cos(fore_rad)
    gy_loc = W[1] + 26.0 * math.sin(fore_rad)

    # Apply Figure upper-body tilt around hip pivot (540, 1230)
    tlt = _safe_float(getattr(fig, "tilt", 0.0), 0.0)
    piv = (540.0, 1230.0) if getattr(fig, "pose", "stand") == "stand" else (540.0, 1300.0)
    gx_rot, gy_rot = _rot_pt((gx_loc, gy_loc), piv, tlt)
    ex_rot, ey_rot = _rot_pt(E, piv, tlt)

    # Apply Figure.place(px, py, ps, pf) + translate(-540, -745)
    px = _safe_float(getattr(fig, "px", 0.0), 0.0)
    py = _safe_float(getattr(fig, "py", 0.0), 0.0)
    ps = _safe_float(getattr(fig, "ps", 1.0), 1.0)
    pf = bool(getattr(fig, "pf", False))
    sx_world = -ps if pf else ps

    wx_world = px + sx_world * (gx_rot - 540.0)
    wy_world = py + ps * (gy_rot - 745.0)
    ex_world = px + sx_world * (ex_rot - 540.0)
    ey_world = py + ps * (ey_rot - 745.0)
    ang_deg = math.degrees(math.atan2(wy_world - ey_world, wx_world - ex_world))
    return wx_world, wy_world, ang_deg


def _canon_side_db(canon: str) -> float:
    """Return canonical side-view depth-build delta `db` matching Figure._body_metrics_side()."""
    c = str(canon or "hanuman").strip().lower()
    return {
        "hanuman": 0.18,
        "bhima": 0.26,
        "vishnu": 0.00,
        "duryodhana": 0.22,
        "balarama": 0.24,
        "asura": 0.28,
    }.get(c, 0.18)


def _get_canon_skin_colors(fig: Any, canon: str) -> Tuple[str, str]:
    """Extract warm-crayon (base, shade) skin hex tokens directly from the built Figure."""
    sk = getattr(fig, "sk", None)
    if isinstance(sk, dict) and sk.get("base"):
        return str(sk["base"]), str(sk.get("shade", INK_UMBER))
    c = str(canon or "hanuman").strip().lower()
    fallback = {
        "hanuman": ("#e2985c", "#b86c36"),
        "bhima": ("#b97a4e", "#8a5232"),
        "vishnu": ("#6f9be0", "#4a6fb5"),
        "duryodhana": ("#e0a878", "#b3744a"),
        "balarama": ("#f6d3b4", "#d49a74"),
        "asura": ("#8c5a3c", "#5c3722"),
    }
    return fallback.get(c, (DUST_PEACH, BURNT_UMBER))


def _solve_side_arm_ik(
    side: str,
    facing: int,
    db: float,
    target_x: float,
    target_y: float,
    ul: float = 200.0,
    fl: float = 198.0,
    dy: float = 0.0,
) -> Tuple[float, float]:
    """Analytical 2-bone IK for `side` view matching `Figure._arms_side` with 0.0px error."""
    sd = -1.0 if str(side).upper() == "L" else 1.0
    fd = 1.0 if facing >= 0 else -1.0
    is_far = (sd == fd)
    sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
    sy = 982.0 + dy

    L1 = max(20.0, _safe_float(ul, 200.0))
    L2 = max(20.0, _safe_float(fl, 198.0) + 26.0)
    ux = fd * (_safe_float(target_x, sx) - sx)
    uy = _safe_float(target_y, sy) - sy
    d_raw = math.hypot(ux, uy)
    d_min = abs(L1 - L2) + 8.0
    d_max = L1 + L2 - 2.0
    d = _clamp(d_raw, d_min, d_max)

    theta = 0.0 if d_raw < 1e-4 else math.atan2(ux, uy)
    cos_a = _clamp((L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d), -1.0, 1.0)
    a = math.acos(cos_a)
    # Natural forward-flexing elbow (elbow behind, forearm angles forward toward target)
    u_rad = theta - a
    ex = sx + fd * L1 * math.sin(u_rad)
    ey = sy + L1 * math.cos(u_rad)
    f_rad = math.atan2(fd * (_safe_float(target_x, ex) - ex), _safe_float(target_y, ey) - ey)

    u_ang = math.degrees(u_rad)
    f_ang = math.degrees(f_rad)
    # Unwrap f_ang into [u_ang, u_ang + 360) so Figure._arms_side elbow clamp preserves exact target
    while f_ang < u_ang:
        f_ang += 360.0
    while f_ang >= u_ang + 360.0:
        f_ang -= 360.0
    if f_ang < u_ang + 6.5:
        f_ang = u_ang + 6.5

    upper_deg = u_ang / (sd * fd)
    fore_deg = f_ang / (sd * fd)
    return upper_deg, fore_deg


def _solve_two_hand_gada_arms(
    vw: str,
    canon: str,
    facing: int,
    grip_tx: float,
    grip_ty: float,
    shaft_ang_world_deg: float,
    tilt: float,
    hand_sep: float = 34.0,
    elbow_out: Optional[float] = None,
    elbow_y: Optional[float] = None,
) -> List[Any]:
    """Solve both arms collinearly onto the Gada shaft axis across side, 3/4, and front views.

    Guarantees both gripping fists sit squarely on the Gada handle (`grip_t ± half_sep * dir`)
    with zero floating gap, zero cross-body mismatch, and full `facing` (+1/-1) parity.
    """
    import crayon_human as ch

    fc = 1 if facing >= 0 else -1
    sw_canon = _canon_shoulder_width(canon)
    ang_loc = math.radians(_safe_float(shaft_ang_world_deg, 0.0) - _safe_float(tilt, 0.0))
    half_sep = max(10.0, _safe_float(hand_sep, 34.0) * 0.5)
    dx_h = half_sep * math.cos(ang_loc)
    dy_h = half_sep * math.sin(ang_loc)

    # Rear/pommel hand = grip - d, Lead/head-side hand = grip + d
    p0x, p0y = grip_tx - dx_h, grip_ty - dy_h
    p1x, p1y = grip_tx + dx_h, grip_ty + dy_h

    if vw == "front":
        sw_front = sw_canon - 8.0 if sw_canon != 148.0 else 140.0
        # Assign left-most target to "L" and right-most target to "R" when nearly horizontal
        # so forearms never cross awkwardly over each other in frontal view.
        if abs(dx_h) >= abs(dy_h) * 0.75:
            if p0x <= p1x:
                lx, ly, rx, ry = p0x, p0y, p1x, p1y
            else:
                lx, ly, rx, ry = p1x, p1y, p0x, p0y
        else:
            lx, ly, rx, ry = p0x, p0y, p1x, p1y

        if elbow_out is not None and elbow_y is not None:
            u_l, f_l, ul_l, fl_l = _solve_front_elbow_guided_arm("L", sw_front, lx, ly, elbow_out, elbow_y)
            u_r, f_r, ul_r, fl_r = _solve_front_elbow_guided_arm("R", sw_front, rx, ry, elbow_out, elbow_y)
            return [
                ch.Arm("L", u_l, f_l, ul=ul_l, fl=fl_l, hand="fist"),
                ch.Arm("R", u_r, f_r, ul=ul_r, fl=fl_r, hand="fist"),
            ]
        u_l, f_l = _solve_two_bone_arm_ik("L", sw_front, lx, ly, elbow_sign=1.0)
        u_r, f_r = _solve_two_bone_arm_ik("R", sw_front, rx, ry, elbow_sign=1.0)
        return [ch.Arm("L", u_l, f_l, hand="fist"), ch.Arm("R", u_r, f_r, hand="fist")]

    if vw == "three_quarter":
        is_far_l = (-1 == fc)
        is_far_r = (1 == fc)
        sw_l = sw_canon * (0.72 if is_far_l else 0.94) - 6.0
        sw_r = sw_canon * (0.72 if is_far_r else 0.94) - 6.0
        # Near hand grips rear/pommel side, far hand grips lead/head side
        if fc > 0:
            lx, ly, rx, ry = p0x, p0y, p1x, p1y
            es_l, es_r = 1.0, -1.0
        else:
            rx, ry, lx, ly = p0x, p0y, p1x, p1y
            es_l, es_r = -1.0, 1.0
        u_l, f_l = _solve_two_bone_arm_ik("L", sw_l, lx, ly, elbow_sign=es_l)
        u_r, f_r = _solve_two_bone_arm_ik("R", sw_r, rx, ry, elbow_sign=es_r)
        return [ch.Arm("L", u_l, f_l, hand="fist"), ch.Arm("R", u_r, f_r, hand="fist")]

    # Side view: exact 0.0px-error analytical 2-bone IK matching Figure._arms_side
    db = _canon_side_db(canon)
    if fc > 0:
        lx, ly, rx, ry = p0x, p0y, p1x, p1y
    else:
        rx, ry, lx, ly = p0x, p0y, p1x, p1y
    u_l, f_l = _solve_side_arm_ik("L", fc, db, lx, ly)
    u_r, f_r = _solve_side_arm_ik("R", fc, db, rx, ry)
    return [ch.Arm("L", u_l, f_l, hand="fist"), ch.Arm("R", u_r, f_r, hand="fist")]


def _enforce_gada_bounds_and_shaft(
    grip_x: float,
    grip_y: float,
    head_x: float,
    head_y: float,
    w: int,
    h: int,
    sc: float,
    min_shaft: float = 112.0,
    top_margin: float = 76.0,
    side_margin: float = 56.0,
) -> Tuple[float, float]:
    """Keep Gada head + finial cleanly inside frame bounds while guaranteeing min shaft length.

    Prevents both top-border clipping and shortened shafts where hands would touch the mace head.
    """
    gx = _safe_float(grip_x, w * 0.5)
    gy = _safe_float(grip_y, h * 0.5)
    hx = _clamp(_safe_float(head_x, gx + 120.0 * sc), side_margin * sc, w - side_margin * sc)
    hy = _clamp(_safe_float(head_y, gy), top_margin * sc, h - 32.0 * sc)
    dx, dy = hx - gx, hy - gy
    dist = math.hypot(dx, dy)
    min_L = max(48.0 * sc, min_shaft * sc)
    if dist < min_L:
        if dist < 1e-4:
            dx, dy = 1.0, 0.0
            dist = 1.0
        ux, uy = dx / dist, dy / dist
        cand_x = gx + ux * min_L
        cand_y = gy + uy * min_L
        if cand_y < top_margin * sc:
            # Slide horizontally along top_margin so shaft stays full length without clipping top
            cand_y = top_margin * sc
            rem_sq = max(0.0, min_L * min_L - (cand_y - gy) ** 2)
            sign_x = -1.0 if ux < 0 else 1.0
            cand_x = gx + sign_x * math.sqrt(rem_sq)
        hx = _clamp(cand_x, side_margin * sc, w - side_margin * sc)
        hy = _clamp(cand_y, top_margin * sc, h - 32.0 * sc)
    return hx, hy


def _canon_shoulder_width(canon: str) -> float:
    """Return canonical Figure.sw shoulder half-width for exact two-bone arm IK."""
    c = str(canon or "hanuman").strip().lower()
    return {
        "hanuman": 191.7,
        "bhima": 186.5,
        "vishnu": 148.0,
        "duryodhana": 180.6,
        "balarama": 183.5,
        "asura": 189.0,
    }.get(c, 191.7)


def _solve_two_bone_arm_ik(
    side: str,
    sw_use: float,
    target_x: float,
    target_y: float,
    ul: float = 200.0,
    fl: float = 198.0,
    dy: float = 0.0,
    elbow_sign: float = 1.0,
) -> Tuple[float, float]:
    """Analytical 2-bone IK returning (upper_deg, fore_deg) for `ch.Arm(side, ...)`.

    Solves directly for the palm/fist grip center (26 local units past wrist along the
    forearm axis) in Figure local coordinates so both hands lock onto the Gada shaft
    with sub-pixel accuracy across `front` and `three_quarter` views.
    """
    sd = -1.0 if str(side).upper() == "L" else 1.0
    sx = 540.0 + sd * sw_use
    sy = 985.0 + dy

    L1 = max(20.0, float(ul))
    L2 = max(20.0, float(fl) + 26.0)

    ux = sd * (target_x - sx)
    uy = target_y - sy
    d_raw = math.hypot(ux, uy)
    d_min = abs(L1 - L2) + 8.0
    d_max = L1 + L2 - 2.0
    d = _clamp(d_raw, d_min, d_max)

    if d_raw < 1e-4:
        theta = 0.0
    else:
        theta = math.atan2(ux, uy)

    cos_a = _clamp((L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d), -1.0, 1.0)
    a = math.acos(cos_a)
    upper_rad = theta + (1.0 if elbow_sign >= 0 else -1.0) * a

    ex = sx + sd * L1 * math.sin(upper_rad)
    ey = sy + L1 * math.cos(upper_rad)
    fore_rad = math.atan2(sd * (target_x - ex), target_y - ey)

    return math.degrees(upper_rad), math.degrees(fore_rad)


def _solve_front_elbow_guided_arm(
    side: str,
    sw_use: float,
    target_x: float,
    target_y: float,
    elbow_out: float,
    elbow_y: float,
    dy: float = 0.0,
) -> Tuple[float, float, float, float]:
    """2.5D foreshortened elbow-guided arm solver for `front` view.

    Keeps both elbows visibly outside the torso silhouette while converging both
    forearms directly onto the centered Gada shaft `(target_x, target_y)` with
    natural foreshortening (`ul_eff`, `fl_eff`) during overhead-to-ground down-swing.
    Returns `(upper_deg, fore_deg, ul_eff, fl_eff)`.
    """
    sd = -1.0 if str(side).upper() == "L" else 1.0
    sx = 540.0 + sd * sw_use
    sy = 985.0 + dy

    ex = sx + sd * elbow_out
    ey = elbow_y

    ux, uy = sd * (ex - sx), ey - sy
    ul_eff = _clamp(math.hypot(ux, uy), 85.0, 212.0)
    upper_rad = math.atan2(ux, uy)
    # Recompute exact E from clamped ul_eff so hand hits (target_x, target_y) exactly
    ex = sx + sd * ul_eff * math.sin(upper_rad)
    ey = sy + ul_eff * math.cos(upper_rad)

    fx, fy = sd * (target_x - ex), target_y - ey
    dist_et = math.hypot(fx, fy)
    fl_eff = _clamp(dist_et - 26.0, 80.0, 232.0)
    fore_rad = math.atan2(fx, fy)
    return math.degrees(upper_rad), math.degrees(fore_rad), ul_eff, fl_eff


# ---------------------------------------------------------------------------
# 5. ORNATE HAND-SYNCED GADA RENDERER (2D PROFILE & FORESHORTENED FRONT)
# ---------------------------------------------------------------------------

def _render_gada_svg(
    grip_x: float,
    grip_y: float,
    head_x: float,
    head_y: float,
    wspec: Dict[str, Any],
    uid: str,
    scale: float = 1.0,
    foreshorten: float = 1.0,
    glow_intensity: float = 0.0,
    head_squash: Tuple[float, float] = (1.0, 1.0),
) -> str:
    """Render an ornate warm-crayon Gada whose handle passes directly through (grip_x, grip_y)
    and whose heavy fluted melon head centers at (head_x, head_y).

    Guarantees 100% hand-locked grip with zero floating offset.
    """
    gx = _safe_float(grip_x, 0.0)
    gy = _safe_float(grip_y, 0.0)
    hx = _safe_float(head_x, gx + 100.0)
    hy = _safe_float(head_y, gy)
    dx = hx - gx
    dy = hy - gy
    sc = max(0.15, _safe_float(scale, 1.0))
    shaft_len = max(36.0 * sc, math.hypot(dx, dy))
    angle_deg = math.degrees(math.atan2(dy, dx))

    fs = _clamp(foreshorten, 0.70, 1.75)
    hs = wspec.get("head_scale", 1.08) * sc * fs
    sw_grip = 8.4 * sc
    sw_neck = 12.2 * sc
    pommel_back = 36.0 * sc

    # Head dimensions with optional hit-stop impact compression
    hsx = _clamp(head_squash[0], 0.82, 1.24)
    hsy = _clamp(head_squash[1], 0.82, 1.24)
    hr_x = 30.5 * hs * hsx
    hr_y = 27.0 * hs * hsy
    finial_len = 22.0 * hs

    gid_head = f"{uid}_gada_hg"
    gid_shaft = f"{uid}_gada_sg"

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{gid_head}" cx="36%" cy="30%" r="68%">'
        f'<stop offset="0%" stop-color="{wspec["head_hi"]}"/>'
        f'<stop offset="48%" stop-color="{wspec["head_main"]}"/>'
        f'<stop offset="100%" stop-color="{wspec["head_shade"]}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_shaft}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{wspec["head_hi"]}"/>'
        f'<stop offset="45%" stop-color="{wspec["shaft_col"]}"/>'
        f'<stop offset="100%" stop-color="{wspec["shaft_shade"]}"/>'
        f'</linearGradient>'
        f'</defs>',
        f'<g id="{uid}_gada" transform="translate({_fmt(gx)} {_fmt(gy)}) rotate({angle_deg:.2f})">',
    ]

    # Optional warm impact aura around the Gada head
    if glow_intensity > 0.05:
        op = _clamp(glow_intensity * 0.56, 0.0, 0.62)
        parts.append(
            f'<ellipse cx="{_fmt(shaft_len)}" cy="0" '
            f'rx="{_fmt(hr_x * 1.62)}" ry="{_fmt(hr_y * 1.62)}" '
            f'fill="{wspec["smear_mid"]}" opacity="{op:.2f}" stroke="none"/>'
            f'<ellipse cx="{_fmt(shaft_len)}" cy="0" '
            f'rx="{_fmt(hr_x * 1.22)}" ry="{_fmt(hr_y * 1.22)}" '
            f'fill="{wspec["smear_core"]}" opacity="{op * 0.72:.2f}" stroke="none"/>'
        )

    # Tapered shaft from pommel behind grip (-pommel_back .. neck)
    parts.append(
        f'<path d="M{_fmt(-pommel_back)} {_fmt(-sw_grip * 0.55)} '
        f'L{_fmt(shaft_len - hr_x * 0.72)} {_fmt(-sw_neck * 0.52)} '
        f'L{_fmt(shaft_len - hr_x * 0.72)} {_fmt(sw_neck * 0.52)} '
        f'L{_fmt(-pommel_back)} {_fmt(sw_grip * 0.55)} Z" '
        f'fill="url(#{gid_shaft})" stroke="{INK_WARM}" stroke-width="{_fmt(2.8 * sc)}" '
        f'stroke-linejoin="round"/>'
    )

    # Pommel lotus bulb
    parts.append(
        f'<ellipse cx="{_fmt(-pommel_back - 5.5 * sc)}" cy="0" '
        f'rx="{_fmt(8.5 * sc)}" ry="{_fmt(9.5 * sc)}" '
        f'fill="{wspec["head_main"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.6 * sc)}"/>'
        f'<circle cx="{_fmt(-pommel_back - 13.5 * sc)}" cy="0" r="{_fmt(4.0 * sc)}" '
        f'fill="{wspec["head_hi"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )

    # Grip wrap leather/silk ridges right around x=0 (where the hand grips!)
    for idx in range(-3, 4):
        rx = idx * 6.5 * sc
        parts.append(
            f'<path d="M{_fmt(rx)} {_fmt(-sw_grip * 0.62)} L{_fmt(rx + 2.5 * sc)} {_fmt(sw_grip * 0.62)}" '
            f'stroke="{wspec["wrap_col"]}" stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round"/>'
        )

    # Decorative collar rings near the Gada neck
    neck_x = shaft_len - hr_x * 0.85
    for off, rw, rh in ((-12.0, 4.5, 13.5), (-3.0, 6.0, 17.5)):
        parts.append(
            f'<ellipse cx="{_fmt(neck_x + off * sc)}" cy="0" '
            f'rx="{_fmt(rw * sc)}" ry="{_fmt(rh * sc)}" '
            f'fill="{wspec["band_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.4 * sc)}"/>'
        )

    style = str(wspec.get("style", "lotus_sun")).strip().lower()
    tip_base = shaft_len + hr_x * 0.92

    if style == "octagonal_steel_gold":
        # Distinct Duryodhana Vajragada: crisp 8-sided chamfered steel-gold faceted head
        oct_pts = [
            (shaft_len - hr_x * 0.96, -hr_y * 0.38),
            (shaft_len - hr_x * 0.44, -hr_y * 0.98),
            (shaft_len + hr_x * 0.44, -hr_y * 0.98),
            (shaft_len + hr_x * 0.96, -hr_y * 0.38),
            (shaft_len + hr_x * 0.96, hr_y * 0.38),
            (shaft_len + hr_x * 0.44, hr_y * 0.98),
            (shaft_len - hr_x * 0.44, hr_y * 0.98),
            (shaft_len - hr_x * 0.96, hr_y * 0.38),
        ]
        top_bevel = [
            (shaft_len - hr_x * 0.96, -hr_y * 0.38),
            (shaft_len - hr_x * 0.44, -hr_y * 0.98),
            (shaft_len + hr_x * 0.44, -hr_y * 0.98),
            (shaft_len + hr_x * 0.96, -hr_y * 0.38),
            (shaft_len + hr_x * 0.48, -hr_y * 0.24),
            (shaft_len - hr_x * 0.48, -hr_y * 0.24),
        ]
        parts.append(
            f'<path d="{_poly_path(oct_pts)}" fill="url(#{gid_head})" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(3.4 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{_poly_path(top_bevel)}" fill="{wspec["head_hi"]}" opacity="0.58" stroke="none"/>'
            f'<path d="M{_fmt(shaft_len - hr_x * 0.92)} 0 L{_fmt(shaft_len + hr_x * 0.92)} 0 '
            f'M{_fmt(shaft_len - hr_x * 0.44)} {_fmt(-hr_y * 0.96)} L{_fmt(shaft_len - hr_x * 0.44)} {_fmt(hr_y * 0.96)} '
            f'M{_fmt(shaft_len + hr_x * 0.44)} {_fmt(-hr_y * 0.96)} L{_fmt(shaft_len + hr_x * 0.44)} {_fmt(hr_y * 0.96)}" '
            f'fill="none" stroke="{wspec["band_col"]}" stroke-width="{_fmt(3.2 * sc)}" stroke-linejoin="round"/>'
            f'<polygon points="{_fmt(shaft_len)},{_fmt(-hr_y * 0.44)} {_fmt(shaft_len + hr_x * 0.32)},0 '
            f'{_fmt(shaft_len)},{_fmt(hr_y * 0.44)} {_fmt(shaft_len - hr_x * 0.32)},0" '
            f'fill="{wspec["band_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
            f'<circle cx="{_fmt(shaft_len)}" cy="0" r="{_fmt(4.4 * hs)}" '
            f'fill="{wspec["gem_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(1.6 * sc)}"/>'
            f'<polygon points="{_fmt(tip_base - 2 * sc)},{_fmt(-8.5 * hs)} {_fmt(tip_base + finial_len * 1.18)},0 '
            f'{_fmt(tip_base - 2 * sc)},{_fmt(8.5 * hs)}" '
            f'fill="{ANTIQUE_GOLD}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}" stroke-linejoin="round"/>'
        )
    elif style == "spiked_kantaka":
        # Distinct Asura Kantaka-Gada: menacing spiked dark iron-crimson war mace
        spike_angles = (-142, -108, -72, -38, 38, 72, 108, 142)
        for sang_deg in spike_angles:
            srad = math.radians(sang_deg)
            bx0 = shaft_len + hr_x * 0.84 * math.cos(srad - 0.16)
            by0 = hr_y * 0.84 * math.sin(srad - 0.16)
            bx1 = shaft_len + hr_x * 0.84 * math.cos(srad + 0.16)
            by1 = hr_y * 0.84 * math.sin(srad + 0.16)
            tx = shaft_len + (hr_x * 1.38) * math.cos(srad)
            ty = (hr_y * 1.44) * math.sin(srad)
            parts.append(
                f'<polygon points="{_fmt(bx0)},{_fmt(by0)} {_fmt(tx)},{_fmt(ty)} {_fmt(bx1)},{_fmt(by1)}" '
                f'fill="{wspec["head_hi"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="round"/>'
            )
        parts.append(
            f'<ellipse cx="{_fmt(shaft_len)}" cy="0" rx="{_fmt(hr_x * 0.96)}" ry="{_fmt(hr_y * 0.96)}" '
            f'fill="url(#{gid_head})" stroke="{INK_WARM}" stroke-width="{_fmt(3.5 * sc)}"/>'
            f'<path d="M{_fmt(shaft_len - hr_x * 0.16)} {_fmt(-hr_y * 0.92)} '
            f'Q{_fmt(shaft_len + hr_x * 0.12)} 0 {_fmt(shaft_len - hr_x * 0.16)} {_fmt(hr_y * 0.92)}" '
            f'fill="none" stroke="{wspec["band_col"]}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round"/>'
        )
        for gf in (-0.48, 0.0, 0.48):
            parts.append(
                f'<polygon points="{_fmt(shaft_len - 4 * hs)},{_fmt(hr_y * gf)} '
                f'{_fmt(shaft_len + 5 * hs)},{_fmt(hr_y * gf - 4 * hs)} '
                f'{_fmt(shaft_len + 5 * hs)},{_fmt(hr_y * gf + 4 * hs)}" '
                f'fill="{wspec["gem_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(1.6 * sc)}"/>'
            )
        # Forked iron-spike finial
        parts.append(
            f'<path d="M{_fmt(tip_base - 3 * sc)} {_fmt(-10 * hs)} '
            f'L{_fmt(tip_base + finial_len * 1.15)} {_fmt(-6 * hs)} '
            f'L{_fmt(tip_base + finial_len * 0.55)} 0 '
            f'L{_fmt(tip_base + finial_len * 1.15)} {_fmt(6 * hs)} '
            f'L{_fmt(tip_base - 3 * sc)} {_fmt(10 * hs)} Z" '
            f'fill="{wspec["head_hi"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round"/>'
        )
    elif style == "lohagada_iron":
        # Distinct Bhima Lohagada: heavy squat dark iron-bronze war-mace with riveted iron bands & bosses
        parts.append(
            f'<ellipse cx="{_fmt(shaft_len)}" cy="0" rx="{_fmt(hr_x * 1.06)}" ry="{_fmt(hr_y * 1.05)}" '
            f'fill="url(#{gid_head})" stroke="{INK_WARM}" stroke-width="{_fmt(3.8 * sc)}"/>'
        )
        # Heavy vertical riveted bronze-gold war straps
        for xf in (-0.36, 0.08, 0.46):
            bx = shaft_len + hr_x * xf
            bh = hr_y * math.sqrt(max(0.18, 1.0 - xf * xf)) * 0.98
            parts.append(
                f'<path d="M{_fmt(bx - 3 * sc)} {_fmt(-bh)} Q{_fmt(bx + 6 * sc)} 0 {_fmt(bx - 3 * sc)} {_fmt(bh)}" '
                f'fill="none" stroke="{wspec["band_col"]}" stroke-width="{_fmt(5.0 * sc)}" stroke-linecap="round"/>'
            )
            for rf in (-0.52, 0.0, 0.52):
                parts.append(
                    f'<circle cx="{_fmt(bx + 1.5 * sc)}" cy="{_fmt(bh * rf)}" r="{_fmt(3.5 * hs)}" '
                    f'fill="{wspec["head_hi"]}" stroke="{INK_WARM}" stroke-width="{_fmt(1.7 * sc)}"/>'
                )
        # Specular hammered bronze sheen
        parts.append(
            f'<path d="M{_fmt(shaft_len - hr_x * 0.55)} {_fmt(-hr_y * 0.62)} '
            f'Q{_fmt(shaft_len)} {_fmt(-hr_y * 0.84)} {_fmt(shaft_len + hr_x * 0.50)} {_fmt(-hr_y * 0.48)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round" opacity="0.72"/>'
        )
        # Heavy blunt dome-boss war finial
        parts.append(
            f'<ellipse cx="{_fmt(tip_base + 5.5 * hs)}" cy="0" rx="{_fmt(9.5 * hs)}" ry="{_fmt(11.0 * hs)}" '
            f'fill="{wspec["band_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.8 * sc)}"/>'
            f'<circle cx="{_fmt(tip_base + 14.0 * hs)}" cy="0" r="{_fmt(4.6 * hs)}" '
            f'fill="{wspec["gem_col"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
    else:
        # Classic fluted melon Gada head (hanuman_gada, kaumodaki, bhima_gada, duryodhana_gada, balarama_gada)
        parts.append(
            f'<ellipse cx="{_fmt(shaft_len)}" cy="0" '
            f'rx="{_fmt(hr_x)}" ry="{_fmt(hr_y)}" '
            f'fill="url(#{gid_head})" stroke="{INK_WARM}" stroke-width="{_fmt(3.4 * sc)}"/>'
        )

        # Fluted melon ribs (traditional Indian Gada lobes)
        for rib_f in (-0.58, -0.26, 0.0, 0.26, 0.58):
            ry_rib = hr_y * rib_f
            ctrl_y = ry_rib * 1.18
            parts.append(
                f'<path d="M{_fmt(shaft_len - hr_x * 0.86)} {_fmt(ry_rib * 0.42)} '
                f'Q{_fmt(shaft_len)} {_fmt(ctrl_y)} '
                f'{_fmt(shaft_len + hr_x * 0.88)} {_fmt(ry_rib * 0.42)}" '
                f'fill="none" stroke="{INK_UMBER}" stroke-width="{_fmt(1.9 * sc)}" opacity="0.72"/>'
            )

        # Equatorial decorative band + gems/studs
        parts.append(
            f'<path d="M{_fmt(shaft_len - hr_x * 0.14)} {_fmt(-hr_y * 0.96)} '
            f'Q{_fmt(shaft_len + hr_x * 0.10)} 0 '
            f'{_fmt(shaft_len - hr_x * 0.14)} {_fmt(hr_y * 0.96)}" '
            f'fill="none" stroke="{wspec["band_col"]}" stroke-width="{_fmt(5.5 * sc)}" stroke-linecap="round"/>'
        )
        for gf in (-0.52, 0.0, 0.52):
            parts.append(
                f'<circle cx="{_fmt(shaft_len - hr_x * 0.02)}" cy="{_fmt(hr_y * gf)}" '
                f'r="{_fmt(3.6 * hs)}" fill="{wspec["gem_col"]}" '
                f'stroke="{INK_WARM}" stroke-width="{_fmt(1.6 * sc)}"/>'
            )

        # Specular crayon highlight arc on upper lobe
        parts.append(
            f'<path d="M{_fmt(shaft_len - hr_x * 0.52)} {_fmt(-hr_y * 0.58)} '
            f'Q{_fmt(shaft_len - hr_x * 0.06)} {_fmt(-hr_y * 0.78)} '
            f'{_fmt(shaft_len + hr_x * 0.42)} {_fmt(-hr_y * 0.46)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(3.4 * sc)}" '
            f'stroke-linecap="round" opacity="0.78"/>'
        )

        # Sacred spire finial tip
        parts.append(
            f'<path d="M{_fmt(tip_base)} {_fmt(-9.5 * hs)} '
            f'Q{_fmt(tip_base + finial_len * 0.55)} {_fmt(-4.0 * hs)} '
            f'{_fmt(tip_base + finial_len)} 0 '
            f'Q{_fmt(tip_base + finial_len * 0.55)} {_fmt(4.0 * hs)} '
            f'{_fmt(tip_base)} {_fmt(9.5 * hs)} Z" '
            f'fill="{wspec["head_hi"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}" '
            f'stroke-linejoin="round"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _render_hand_cap_overlay(
    gx: float,
    gy: float,
    scale: float,
    uid: str,
    skin_fill: str = DUST_PEACH,
    shaft_angle_deg: float = 0.0,
    skin_shade: Optional[str] = None,
) -> str:
    """Shaft-aligned, skin-matched wrapped-finger knuckle overlay so the Gada handle sits squarely inside the fist."""
    r = 10.8 * scale
    sh_col = skin_shade or INK_UMBER
    ang = _safe_float(shaft_angle_deg, 0.0)
    # Local +x = along Gada shaft toward head, local ±y = across shaft width
    # Draw 4 curved finger segments wrapping cleanly across the shaft + tucked thumb lock
    return (
        f'<g id="{uid}_grip_cap" transform="translate({_fmt(gx)} {_fmt(gy)}) rotate({ang:.1f})">'
        # Base wrapped palm-knuckle band across the shaft
        f'<rect x="{_fmt(-r * 0.88)}" y="{_fmt(-r * 0.68)}" width="{_fmt(r * 1.76)}" height="{_fmt(r * 1.36)}" '
        f'rx="{_fmt(r * 0.48)}" fill="{skin_fill}" stroke="{INK_WARM}" stroke-width="{_fmt(2.1 * scale)}"/>'
        # Individual finger crease divisions perpendicular to the Gada shaft
        f'<path d="M{_fmt(-r * 0.44)} {_fmt(-r * 0.60)} L{_fmt(-r * 0.44)} {_fmt(r * 0.58)} '
        f'M0 {_fmt(-r * 0.64)} L0 {_fmt(r * 0.62)} '
        f'M{_fmt(r * 0.44)} {_fmt(-r * 0.60)} L{_fmt(r * 0.44)} {_fmt(r * 0.58)}" '
        f'fill="none" stroke="{sh_col}" stroke-width="{_fmt(1.45 * scale)}" stroke-linecap="round" opacity="0.82"/>'
        # Tucked thumb wrapping across the lower edge of the fingers
        f'<path d="M{_fmt(-r * 0.66)} {_fmt(r * 0.48)} Q{_fmt(0.0)} {_fmt(r * 0.86)} '
        f'{_fmt(r * 0.54)} {_fmt(r * 0.42)}" '
        f'fill="{skin_fill}" stroke="{INK_WARM}" stroke-width="{_fmt(1.85 * scale)}" stroke-linecap="round"/>'
        f'</g>'
    )


def _render_dual_hand_wraps(
    gx0_s: float,
    gy0_s: float,
    gx1_s: float,
    gy1_s: float,
    head_x: float,
    head_y: float,
    scale: float,
    uid: str,
    fig: Any,
    canon: str,
) -> str:
    """Render skin-matched, shaft-aligned wrapped-finger overlays at both gripping hands."""
    skin_fill, skin_shade = _get_canon_skin_colors(fig, canon)
    mx = (gx0_s + gx1_s) * 0.5
    my = (gy0_s + gy1_s) * 0.5
    shaft_ang = math.degrees(math.atan2(head_y - my, head_x - mx))
    parts = [
        _render_hand_cap_overlay(gx0_s, gy0_s, scale, f"{uid}_l", skin_fill=skin_fill, shaft_angle_deg=shaft_ang, skin_shade=skin_shade),
        _render_hand_cap_overlay(gx1_s, gy1_s, scale, f"{uid}_r", skin_fill=skin_fill, shaft_angle_deg=shaft_ang, skin_shade=skin_shade),
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 6. WARM-CRAYON BACKDROP, CENTRIFUGAL SMEARS & TERRACED SEISMIC FX LAYERS
# ---------------------------------------------------------------------------

def _arena_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    ground_y: float,
    focus_x: float,
    focus_y: float,
    uid: str,
    drama: float = 0.0,
) -> str:
    """Warm parchment storybook battlefield with sandstone ground plane & distant hills."""
    bg_col = bg if (bg and str(bg).startswith("#")) else PARCHMENT_BG
    gid_sky = f"{uid}_sky_rad"
    gid_grd = f"{uid}_grd_lin"
    gid_vig = f"{uid}_vig_rad"
    sc = min(w / 1280.0, h / 720.0)
    dr = _clamp01(drama)

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{gid_sky}" cx="{_clamp(focus_x / max(1, w) * 100.0, 15.0, 85.0):.1f}%" '
        f'cy="{_clamp(focus_y / max(1, h) * 100.0, 15.0, 80.0):.1f}%" r="76%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="50%" stop-color="{bg_col}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_grd}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{STONE_LIGHT}"/>'
        f'<stop offset="42%" stop-color="{STONE_OCHRE}"/>'
        f'<stop offset="100%" stop-color="{BURNT_UMBER}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_vig}" cx="50%" cy="50%" r="72%">'
        f'<stop offset="68%" stop-color="{PARCHMENT_AGED}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{BURNT_UMBER}" stop-opacity="{0.14 + 0.12 * dr:.2f}"/>'
        f'</radialGradient>'
        f'</defs>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_sky})"/>',
    ]

    # Distant mythic sandstone ridge silhouette
    hy = ground_y - 26.0 * sc
    parts.append(
        f'<path d="M0 {_fmt(ground_y)} L0 {_fmt(hy + 12 * sc)} '
        f'Q{_fmt(w * 0.14)} {_fmt(hy - 28 * sc)} {_fmt(w * 0.28)} {_fmt(hy + 4 * sc)} '
        f'Q{_fmt(w * 0.45)} {_fmt(hy - 36 * sc)} {_fmt(w * 0.62)} {_fmt(hy + 2 * sc)} '
        f'Q{_fmt(w * 0.80)} {_fmt(hy - 26 * sc)} {_fmt(w)} {_fmt(hy + 10 * sc)} '
        f'L{_fmt(w)} {_fmt(ground_y)} Z" '
        f'fill="{PARCHMENT_EDGE}" opacity="0.48" stroke="none"/>'
    )

    # Textured warm sandstone-ochre ground plane
    parts.append(
        f'<rect x="0" y="{_fmt(ground_y)}" width="{w}" height="{_fmt(h - ground_y + 10)}" '
        f'fill="url(#{gid_grd})"/>'
        f'<path d="M0 {_fmt(ground_y)} Q{_fmt(w * 0.25)} {_fmt(ground_y - 3 * sc)} '
        f'{_fmt(w * 0.50)} {_fmt(ground_y + 1 * sc)} T{_fmt(w)} {_fmt(ground_y)}" '
        f'fill="none" stroke="{INK_UMBER}" stroke-width="{_fmt(3.0 * sc)}" opacity="0.72"/>'
    )

    # Subtle ground contour strokes (crayon earth grain)
    for i in range(6):
        gy_line = ground_y + (22.0 + i * 20.0) * sc
        if gy_line < h - 8:
            x0 = (0.04 + 0.10 * _hash01(i, 11)) * w
            x1 = (0.52 + 0.40 * _hash01(i, 23)) * w
            parts.append(
                f'<path d="M{_fmt(x0)} {_fmt(gy_line)} Q{_fmt((x0 + x1) * 0.5)} '
                f'{_fmt(gy_line - 3 * sc)} {_fmt(x1)} {_fmt(gy_line)}" '
                f'fill="none" stroke="{STONE_DARK}" stroke-width="{_fmt(1.6 * sc)}" '
                f'opacity="0.28" stroke-linecap="round"/>'
            )

    # Subtle warm vignette
    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_vig})"/>')
    return "\n".join(parts)


def _gathering_momentum_rings_svg(
    cx: float,
    cy: float,
    u: float,
    wspec: Dict[str, Any],
    sc: float,
    uid: str,
    w: int = 1280,
    h: int = 720,
) -> str:
    """Warm-gold overhead momentum rings & rising dust wisps during deep wind-up crouch."""
    if u <= 0.01:
        return ""
    fade = math.sin(_clamp01(u) * math.pi)
    parts: List[str] = [f'<g id="{uid}_gather" opacity="{0.86 * fade:.2f}">']
    cx_c = _clamp(cx, 64.0 * sc, w - 64.0 * sc)
    cy_c = _clamp(cy, 54.0 * sc, h - 64.0 * sc)
    for k in range(3):
        r = (58.0 + k * 28.0 - u * 20.0) * sc
        dash = f"{_fmt(28 * sc)} {_fmt(15 * sc)}"
        rot = k * 38.0 + u * 115.0 * (1 if k % 2 == 0 else -1)
        col = wspec["head_hi"] if k == 0 else (SAFFRON if k == 1 else TERRACOTTA)
        parts.append(
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(r)}" ry="{_fmt(r * 0.42)}" '
            f'transform="rotate({rot:.1f} {_fmt(cx_c)} {_fmt(cy_c)})" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt((4.4 - k * 0.8) * sc)}" '
            f'stroke-dasharray="{dash}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _centrifugal_mace_smear_svg(
    piv_x: float,
    piv_y: float,
    head_x: float,
    head_y: float,
    rx: float,
    ry: float,
    ang_start_deg: float,
    ang_end_deg: float,
    intensity: float,
    wspec: Dict[str, Any],
    sc: float,
    w: int,
    h: int,
    uid: str,
) -> str:
    """Sweeping multi-layered warm-gold/terracotta centrifugal smear arc locked to (head_x, head_y).

    Guarantees the leading edge of the smear anchors directly onto the mace head with
    concentric centrifugal wind-streaks and tangential ember sparks, clamped safely inside canvas.
    """
    alpha = _clamp01(intensity)
    if alpha <= 0.03:
        return ""

    steps = 20
    pts: List[Tuple[float, float]] = []
    widths_outer: List[float] = []
    widths_mid: List[float] = []
    widths_core: List[float] = []

    # Compute raw arc and shift subtly at the tip so index -1 locks cleanly onto (head_x, head_y)
    raw_end_rad = math.radians(ang_end_deg)
    raw_end_x = piv_x + rx * math.cos(raw_end_rad)
    raw_end_y = piv_y + ry * math.sin(raw_end_rad)
    err_x = head_x - raw_end_x
    err_y = head_y - raw_end_y

    for i in range(steps):
        t = i / float(steps - 1)
        ang = math.radians(_lerp(ang_start_deg, ang_end_deg, t))
        # Slight centrifugal outward bloom toward the leading mace head
        r_boost = 0.90 + 0.10 * t
        px = piv_x + rx * r_boost * math.cos(ang) + err_x * (t ** 1.4)
        py = piv_y + ry * r_boost * math.sin(ang) + err_y * (t ** 1.4)
        px = _clamp(px, 18.0, w - 18.0)
        py = _clamp(py, 18.0, h - 18.0)
        pts.append((px, py))

        # Thick crescent body wrapping right up to the mace head
        taper = (t ** 1.25) * (1.0 - 0.10 * (t ** 5))
        widths_outer.append(88.0 * sc * taper)
        widths_mid.append(56.0 * sc * taper)
        widths_core.append(24.0 * sc * taper)

    p_out = _tapered_ribbon_path(pts, widths_outer, w=w, h=h, margin=12.0)
    p_mid = _tapered_ribbon_path(pts, widths_mid, w=w, h=h, margin=12.0)
    p_core = _tapered_ribbon_path(pts, widths_core, w=w, h=h, margin=12.0)

    parts: List[str] = [
        f'<g id="{uid}_csmear" opacity="{0.93 * alpha:.2f}">',
        f'<path d="{p_out}" fill="{wspec["smear_outer"]}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round" opacity="0.86"/>',
        f'<path d="{p_mid}" fill="{wspec["smear_mid"]}" stroke="none" opacity="0.92"/>',
        f'<path d="{p_core}" fill="{wspec["smear_core"]}" stroke="none" opacity="0.96"/>',
    ]

    # Concentric centrifugal wind-streak arcs orbiting the mace path
    for k, (r_mul, col, sw_k, op_k) in enumerate([
        (1.16, TERRACOTTA, 4.2, 0.78),
        (1.06, GOLD_BRIGHT, 3.6, 0.88),
        (0.84, IVORY, 2.8, 0.72),
    ]):
        streak_pts: List[Tuple[float, float]] = []
        s_start = _lerp(ang_start_deg, ang_end_deg, 0.14 + k * 0.08)
        s_end = _lerp(ang_start_deg, ang_end_deg, 0.96 - k * 0.04)
        for j in range(12):
            tj = j / 11.0
            aj = math.radians(_lerp(s_start, s_end, tj))
            sx = _clamp(piv_x + rx * r_mul * math.cos(aj) + err_x * (tj ** 1.4), 16.0, w - 16.0)
            sy = _clamp(piv_y + ry * r_mul * math.sin(aj) + err_y * (tj ** 1.4), 16.0, h - 16.0)
            streak_pts.append((sx, sy))
        parts.append(
            f'<path d="{_poly_path(streak_pts, closed=False)}" fill="none" stroke="{col}" '
            f'stroke-width="{_fmt(sw_k * sc)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt((34 - k * 6) * sc)} {_fmt((14 + k * 4) * sc)}" '
            f'opacity="{op_k:.2f}"/>'
        )

    # Tangential warm-gold/terracotta momentum sparks spun off the mace head
    for sp_i in range(6):
        tf = 0.45 + 0.48 * _hash01(sp_i, 311)
        idx = min(steps - 1, max(1, int(tf * (steps - 1))))
        bx, by = pts[idx]
        tx, ty = bx - pts[idx - 1][0], by - pts[idx - 1][1]
        tlen = max(1.0, math.hypot(tx, ty))
        tx, ty = tx / tlen, ty / tlen
        nx, ny = -ty, tx
        off_n = (_hash01(sp_i, 317) - 0.5) * 58.0 * sc
        sx0 = _clamp(bx + nx * off_n, 16.0, w - 16.0)
        sy0 = _clamp(by + ny * off_n, 16.0, h - 16.0)
        slen = (16.0 + 18.0 * _hash01(sp_i, 331)) * sc
        sx1 = _clamp(sx0 - tx * slen, 16.0, w - 16.0)
        sy1 = _clamp(sy0 - ty * slen, 16.0, h - 16.0)
        scol = CREAM_GLOW if sp_i % 3 == 0 else (GOLD_BRIGHT if sp_i % 3 == 1 else EMBER_ORANGE)
        parts.append(
            f'<path d="M{_fmt(sx0)} {_fmt(sy0)} L{_fmt(sx1)} {_fmt(sy1)}" '
            f'stroke="{scol}" stroke-width="{_fmt((3.2 - (sp_i % 2) * 0.9) * sc)}" '
            f'stroke-linecap="round" opacity="0.88"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _meteor_downswing_smear_svg(
    piv_x: float,
    piv_y: float,
    radius: float,
    ang_start_deg: float,
    ang_end_deg: float,
    u: float,
    wspec: Dict[str, Any],
    sc: float,
    uid: str,
    head_x: Optional[float] = None,
    head_y: Optional[float] = None,
    w: int = 1280,
    h: int = 720,
) -> str:
    """Backward-compatible wrapper delegating to the centrifugal mace-locked smear engine."""
    if u <= 0.01 or u >= 0.99:
        return ""
    alpha = math.sin(_clamp01(u) * math.pi) ** 0.65
    end_rad = math.radians(ang_end_deg)
    hx = head_x if head_x is not None else (piv_x + radius * math.cos(end_rad))
    hy = head_y if head_y is not None else (piv_y + radius * math.sin(end_rad))
    return _centrifugal_mace_smear_svg(
        piv_x=piv_x,
        piv_y=piv_y,
        head_x=hx,
        head_y=hy,
        rx=radius,
        ry=radius,
        ang_start_deg=ang_start_deg,
        ang_end_deg=ang_end_deg,
        intensity=alpha,
        wspec=wspec,
        sc=sc,
        w=w,
        h=h,
        uid=uid,
    )


def _hitstop_impact_flash_svg(
    ix: float,
    iy: float,
    hit_u: float,
    wspec: Dict[str, Any],
    sc: float,
    w: int,
    h: int,
    uid: str,
    view: str = "side",
) -> str:
    """Crisp high-contrast warm starburst & kinetic compression rings during hit-stop (0.48-0.56)."""
    hu = _clamp01(hit_u)
    pulse = math.sin(hu * math.pi * 0.90)
    if pulse <= 0.04:
        return ""
    ry_m = 0.68 if view == "front" else 0.54
    parts: List[str] = [f'<g id="{uid}_hitstop" opacity="{0.94 * pulse:.2f}">']

    # Outer terracotta/saffron spiked impact star
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    spikes = 16
    for i in range(spikes * 2):
        ang = (i / float(spikes * 2)) * math.tau + 0.06 * _hash01(i, 401)
        r_out = (152.0 if i % 2 == 0 else 56.0) * sc * (0.78 + 0.36 * pulse)
        r_in = (96.0 if i % 2 == 0 else 34.0) * sc * (0.78 + 0.36 * pulse)
        ox = _clamp(ix + r_out * math.cos(ang), 14.0, w - 14.0)
        oy = _clamp(iy + r_out * ry_m * math.sin(ang), 14.0, h - 14.0)
        inx = _clamp(ix + r_in * math.cos(ang), 14.0, w - 14.0)
        iny = _clamp(iy + r_in * ry_m * math.sin(ang), 14.0, h - 14.0)
        outer_pts.append((ox, oy))
        inner_pts.append((inx, iny))

    parts.append(
        f'<path d="{_poly_path(outer_pts)}" fill="{wspec["smear_mid"]}" '
        f'stroke="{INK_WARM}" stroke-width="{_fmt(2.8 * sc)}" stroke-linejoin="round"/>'
        f'<path d="{_poly_path(inner_pts)}" fill="{CREAM_GLOW}" '
        f'stroke="{SAFFRON}" stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="round"/>'
    )
    # Tight crisp compression ellipse right at impact point
    parts.append(
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(86.0 * sc * (0.85 + 0.3 * hu))}" '
        f'ry="{_fmt(24.0 * sc * (0.85 + 0.3 * hu))}" fill="none" '
        f'stroke="{SOLAR_CREAM}" stroke-width="{_fmt(5.5 * sc)}"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _seismic_shockwave_rings_svg(
    ix: float,
    iy: float,
    u: float,
    wspec: Dict[str, Any],
    sc: float,
    uid: str,
    view: str = "side",
    w: int = 1280,
    h: int = 720,
) -> str:
    """Expanding elliptical ground shockwave rings radiating from crater (ix, iy)."""
    if u <= 0.0:
        return ""
    e = _ease_out_cubic(u)
    fade = _clamp01(1.0 - u * 0.80)
    parts: List[str] = [f'<g id="{uid}_shockrings">']

    # Impact flash starburst right at early contact (u < 0.42)
    if u < 0.42:
        fu = 1.0 - u / 0.42
        star_pts: List[Tuple[float, float]] = []
        spikes = 14
        for i in range(spikes * 2):
            ang = (i / float(spikes * 2)) * math.tau
            r_sp = (128.0 if i % 2 == 0 else 48.0) * sc * (0.55 + 0.65 * fu)
            sx = _clamp(ix + r_sp * math.cos(ang), 14.0, w - 14.0)
            sy = _clamp(iy + r_sp * 0.56 * math.sin(ang), 14.0, h - 14.0)
            star_pts.append((sx, sy))
        parts.append(
            f'<path d="{_poly_path(star_pts)}" fill="{CREAM_GLOW}" '
            f'stroke="{SAFFRON}" stroke-width="{_fmt(3.2 * sc)}" opacity="{0.90 * fu:.2f}"/>'
        )

    # 4 concentric expanding elliptical seismic rings (clamped to never exceed canvas)
    rx_mult = 1.38 if view == "front" else (1.46 if view == "three_quarter" else 1.62)
    ry_mult = 0.44 if view == "front" else (0.34 if view == "three_quarter" else 0.28)
    max_rx = max(40.0 * sc, min(ix - 14.0, w - 14.0 - ix))
    max_ry = max(18.0 * sc, min(iy - 14.0, h - 12.0 - iy))

    for k in range(4):
        ku = _clamp01(e - k * 0.10)
        if ku <= 0.02:
            continue
        rx = min(max_rx, (44.0 + ku * 265.0 * rx_mult) * sc)
        ry = min(max_ry, (15.0 + ku * 138.0 * ry_mult) * sc)
        op = fade * (0.90 - k * 0.16)
        col = wspec["smear_core"] if k == 0 else (SAFFRON if k == 1 else (TERRACOTTA if k == 2 else ANTIQUE_GOLD))
        sw = (6.0 - k * 1.1) * sc
        dash = f' stroke-dasharray="{_fmt(24 * sc)} {_fmt(12 * sc)}"' if k == 3 else ""
        parts.append(
            f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}"{dash} opacity="{op:.2f}"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _ground_fissures_svg(
    ix: float,
    iy: float,
    u: float,
    wspec: Dict[str, Any],
    sc: float,
    w: int,
    h: int,
    uid: str,
    view: str = "side",
) -> str:
    """Terraced seismic crater with uplifted sandstone rim plates & forked glowing fault-lines.

    - In `side` view: stepped profile crater lips & racing horizontal forked fault-lines.
    - In `three_quarter` view: heroic diagonal terraced shelf & forked radial cracks.
    - In `front` view: perspective-widening terraced V-cracks splitting toward the viewer.
    """
    if u <= 0.0:
        return ""
    grow = _ease_out_cubic(_clamp01(u * 1.55))
    glow_op = _clamp01(0.95 - u * 0.30)
    parts: List[str] = [f'<g id="{uid}_fissures">']

    # 1. Outer stepped terraced sandstone fracture shelf
    y_squash = 0.44 if view == "front" else (0.34 if view == "three_quarter" else 0.28)
    shelf_rx = (92.0 + 72.0 * grow) * sc
    shelf_ry = shelf_rx * y_squash
    shelf_pts: List[Tuple[float, float]] = []
    shelf_drop: List[Tuple[float, float]] = []
    n_shelf = 14
    for i in range(n_shelf):
        ang = (i / float(n_shelf)) * math.tau
        jag = 0.86 + 0.28 * _hash01(i, 503)
        sx = _clamp(ix + shelf_rx * jag * math.cos(ang), 14.0, w - 14.0)
        sy = _clamp(iy + shelf_ry * jag * math.sin(ang), iy - 34.0 * sc, h - 10.0)
        shelf_pts.append((sx, sy))
        shelf_drop.append((sx, _clamp(sy + 7.5 * sc, iy - 28.0 * sc, h - 8.0)))

    parts.append(
        f'<path d="{_poly_path(shelf_drop)}" fill="{STONE_DARK}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.0 * sc)}" stroke-linejoin="round" opacity="0.88"/>'
        f'<path d="{_poly_path(shelf_pts)}" fill="{STONE_OCHRE}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round" opacity="0.92"/>'
    )

    # 2. Inner stepped crater pit (dark chasm -> glowing terracotta -> incandescent cream core)
    cr_rx = (60.0 + 44.0 * grow) * sc
    cr_ry = cr_rx * (y_squash * 0.96)
    parts.append(
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(cr_rx)}" ry="{_fmt(cr_ry)}" '
        f'fill="{INK_WARM}" stroke="{BURNT_UMBER}" stroke-width="{_fmt(3.2 * sc)}" opacity="0.94"/>'
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(cr_rx * 0.72)}" ry="{_fmt(cr_ry * 0.64)}" '
        f'fill="{wspec["fissure_glow"]}" opacity="{glow_op * 0.84:.2f}"/>'
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(cr_rx * 0.38)}" ry="{_fmt(cr_ry * 0.34)}" '
        f'fill="{CREAM_GLOW}" opacity="{glow_op * 0.92:.2f}"/>'
    )

    # 3. Primary jagged fault-lines + secondary forked branch fissures
    if view == "front":
        ray_specs = [
            # (angle_deg, length_px, width_px, seed)
            (16.0, 320.0, 16.0, 1),
            (44.0, 265.0, 21.0, 2),
            (72.0, 205.0, 25.0, 3),
            (108.0, 205.0, 25.0, 4),
            (136.0, 265.0, 21.0, 5),
            (164.0, 320.0, 16.0, 6),
            (-6.0, 245.0, 12.0, 7),
            (186.0, 245.0, 12.0, 8),
        ]
    elif view == "three_quarter":
        ray_specs = [
            (6.0, 460.0, 20.0, 21),
            (22.0, 360.0, 17.0, 22),
            (46.0, 240.0, 15.0, 23),
            (156.0, 270.0, 15.0, 24),
            (176.0, 310.0, 14.0, 25),
            (-8.0, 300.0, 12.0, 26),
        ]
    else:
        ray_specs = [
            (2.0, 510.0, 20.0, 11),
            (13.0, 410.0, 17.0, 12),
            (28.0, 265.0, 15.0, 13),
            (170.0, 315.0, 15.0, 14),
            (154.0, 225.0, 13.0, 15),
            (-5.0, 330.0, 12.0, 16),
        ]

    for ang_deg, max_len, base_w, sd in ray_specs:
        rad = math.radians(ang_deg)
        segs = 7
        pts: List[Tuple[float, float]] = [(ix, iy)]
        widths_dark: List[float] = [base_w * sc * 0.98]
        widths_glow: List[float] = [base_w * sc * 0.48]

        cur_len = max_len * sc * grow
        fy_sq = 0.64 if view == "front" else (0.42 if view == "three_quarter" else 0.34)
        for s_i in range(1, segs + 1):
            t = s_i / float(segs)
            jitter = (_hash01(s_i * 7 + sd, 41) - 0.5) * 28.0 * sc * t
            px = ix + cur_len * t * math.cos(rad) - jitter * math.sin(rad)
            py = iy + cur_len * t * math.sin(rad) * fy_sq + jitter * math.cos(rad) * 0.44
            px = _clamp(px, 14.0, w - 14.0)
            py = _clamp(py, iy - 16.0 * sc, h - 10.0)
            pts.append((px, py))
            taper = (1.0 - t * 0.84)
            widths_dark.append(max(2.4 * sc, base_w * sc * taper))
            widths_glow.append(max(1.1 * sc, base_w * sc * 0.46 * taper))

        d_dark = _tapered_ribbon_path(pts, widths_dark, w=w, h=h, margin=10.0)
        d_glow = _tapered_ribbon_path(pts, widths_glow, w=w, h=h, margin=10.0)
        parts.append(
            f'<path d="{d_dark}" fill="{INK_WARM}" stroke="{BURNT_UMBER}" '
            f'stroke-width="{_fmt(1.6 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{d_glow}" fill="{wspec["fissure_glow"]}" opacity="{glow_op:.2f}"/>'
        )
        if len(pts) >= 4:
            d_core = _tapered_ribbon_path(pts[:4], [w_v * 0.52 for w_v in widths_glow[:4]], w=w, h=h, margin=10.0)
            parts.append(f'<path d="{d_core}" fill="{GOLD_BRIGHT}" opacity="{glow_op * 0.88:.2f}"/>')

        # Secondary forked branch crack splitting off at segment 3
        if len(pts) >= 5 and grow > 0.25:
            bx, by = pts[3]
            fork_dir = 1.0 if (sd % 2 == 0) else -1.0
            f_rad = math.radians(ang_deg + fork_dir * (26.0 + 14.0 * _hash01(sd, 521)))
            f_len = cur_len * 0.42
            f_pts: List[Tuple[float, float]] = [(bx, by)]
            fw_d: List[float] = [base_w * sc * 0.48]
            fw_g: List[float] = [base_w * sc * 0.22]
            for fj in range(1, 4):
                ft = fj / 3.0
                fx = _clamp(bx + f_len * ft * math.cos(f_rad), 14.0, w - 14.0)
                fy = _clamp(by + f_len * ft * math.sin(f_rad) * fy_sq, iy - 16.0 * sc, h - 10.0)
                f_pts.append((fx, fy))
                fw_d.append(max(1.6 * sc, base_w * sc * 0.48 * (1.0 - ft * 0.82)))
                fw_g.append(max(0.8 * sc, base_w * sc * 0.22 * (1.0 - ft * 0.82)))
            parts.append(
                f'<path d="{_tapered_ribbon_path(f_pts, fw_d, w=w, h=h, margin=10.0)}" fill="{INK_WARM}"/>'
                f'<path d="{_tapered_ribbon_path(f_pts, fw_g, w=w, h=h, margin=10.0)}" '
                f'fill="{wspec["fissure_glow"]}" opacity="{glow_op * 0.85:.2f}"/>'
            )

    # 4. Uplifted terraced sandstone crater-lip plates (tilted slabs around rim)
    n_plates = 8
    for p_i in range(n_plates):
        ang = (p_i / float(n_plates)) * math.tau + 0.22
        rim_x = ix + cr_rx * 1.04 * math.cos(ang)
        rim_y = iy + cr_ry * 1.04 * math.sin(ang)
        pw = (24.0 + 14.0 * _hash01(p_i, 541)) * sc * (0.65 + 0.45 * grow)
        ph = (13.0 + 9.0 * _hash01(p_i, 547)) * sc * (0.65 + 0.45 * grow)
        # Tilt outward away from crater center
        dir_x = math.cos(ang)
        lift = (8.0 + 10.0 * _hash01(p_i, 557)) * sc * grow
        p0 = (_clamp(rim_x - pw * 0.52, 14.0, w - 14.0), _clamp(rim_y + ph * 0.30, 16.0, h - 10.0))
        p1 = (_clamp(rim_x - pw * 0.26 + dir_x * 6.0 * sc, 14.0, w - 14.0), _clamp(rim_y - lift, 16.0, h - 10.0))
        p2 = (_clamp(rim_x + pw * 0.48 + dir_x * 8.0 * sc, 14.0, w - 14.0), _clamp(rim_y - lift * 0.72, 16.0, h - 10.0))
        p3 = (_clamp(rim_x + pw * 0.56, 14.0, w - 14.0), _clamp(rim_y + ph * 0.42, 16.0, h - 10.0))
        # Shaded cliff face beneath the uplifted sandstone plate
        cliff = [p0, p3, (p3[0], _clamp(p3[1] + 7.0 * sc, 16.0, h - 8.0)), (p0[0], _clamp(p0[1] + 7.0 * sc, 16.0, h - 8.0))]
        parts.append(
            f'<path d="{_poly_path(cliff)}" fill="{STONE_DARK}" stroke="{INK_WARM}" '
            f'stroke-width="{_fmt(1.8 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{_poly_path([p0, p1, p2, p3])}" fill="{STONE_LIGHT if p_i % 2 == 0 else STONE_OCHRE}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(2.1 * sc)}" stroke-linejoin="round"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _flying_rock_slabs_svg(
    ix: float,
    iy: float,
    u: float,
    sc: float,
    w: int,
    h: int,
    uid: str,
    view: str = "side",
    count: int = 14,
) -> str:
    """Flying 3-facet sandstone slabs & stone shards launched on crisp parabolic arcs."""
    if u <= 0.0:
        return ""
    t = _clamp01(u)
    fade = _clamp01(1.0 - max(0.0, t - 0.74) / 0.26)
    parts: List[str] = [f'<g id="{uid}_rocks" opacity="{fade:.2f}">']

    # 1. Primary 3-facet sandstone slabs with parabolic motion trails
    for i in range(count):
        h1 = _hash01(i, 71)
        h2 = _hash01(i, 89)
        h3 = _hash01(i, 103)
        h4 = _hash01(i, 131)

        if view == "front":
            side = -1.0 if i % 2 == 0 else 1.0
            vx = side * (115.0 + h1 * 320.0) * sc
            vy = -(225.0 + h2 * 265.0) * sc
        elif view == "three_quarter":
            dir_x = 1.0 if i < int(count * 0.68) else -1.0
            vx = dir_x * (95.0 + h1 * 340.0) * sc
            vy = -(215.0 + h2 * 260.0) * sc
        else:
            dir_x = 1.0 if i < int(count * 0.78) else -1.0
            vx = dir_x * (85.0 + h1 * 395.0) * sc
            vy = -(215.0 + h2 * 260.0) * sc

        gravity = 485.0 * sc
        raw_x = ix + vx * t
        raw_y = iy + vy * t + 0.5 * gravity * (t * t)

        size = (12.0 + h3 * 22.0) * sc * (1.0 + 0.22 * (1.0 - abs(t - 0.42)))
        pad = size * 1.15 + 10.0
        rx = _clamp(raw_x, pad, w - pad)
        ry = _clamp(raw_y, pad, h - pad)
        rot = (h4 * 360.0) + (260.0 + h1 * 280.0) * t * (1.0 if i % 2 == 0 else -1.0)

        # Subtle parabolic dust motion-streak behind fast airborne slabs
        cur_vy = vy + gravity * t
        v_mag = max(1.0, math.hypot(vx, cur_vy))
        if t < 0.72:
            tr_len = min(46.0 * sc, v_mag * 0.095)
            tx = _clamp(rx - (vx / v_mag) * tr_len, 14.0, w - 14.0)
            ty = _clamp(ry - (cur_vy / v_mag) * tr_len, 14.0, h - 14.0)
            parts.append(
                f'<path d="M{_fmt(rx)} {_fmt(ry)} L{_fmt(tx)} {_fmt(ty)}" '
                f'stroke="{DUST_TAN}" stroke-width="{_fmt(size * 0.32)}" '
                f'stroke-linecap="round" opacity="0.46"/>'
            )

        # 3-facet sandstone block: main body + sunlit top bevel + deep shaded underside
        poly_pts = [
            (-size * 0.96, -size * 0.34),
            (-size * 0.24, -size * 0.88),
            (size * 0.88, -size * 0.40),
            (size * 0.76, size * 0.62),
            (-size * 0.68, size * 0.60),
        ]
        top_facet = [
            (-size * 0.96, -size * 0.34),
            (-size * 0.24, -size * 0.88),
            (size * 0.88, -size * 0.40),
            (size * 0.14, -size * 0.06),
        ]
        shade_facet = [
            (size * 0.14, -size * 0.06),
            (size * 0.88, -size * 0.40),
            (size * 0.76, size * 0.62),
            (-size * 0.68, size * 0.60),
            (-size * 0.18, size * 0.14),
        ]
        body_col = STONE_OCHRE if i % 3 != 0 else BURNT_UMBER
        top_col = STONE_LIGHT if i % 2 == 0 else DUST_PEACH
        shade_col = STONE_DARK if i % 2 == 0 else INK_UMBER
        parts.append(
            f'<g transform="translate({_fmt(rx)} {_fmt(ry)}) rotate({rot:.1f})">'
            f'<path d="{_poly_path(poly_pts)}" fill="{body_col}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{_poly_path(top_facet)}" fill="{top_col}" stroke="none" opacity="0.82"/>'
            f'<path d="{_poly_path(shade_facet)}" fill="{shade_col}" stroke="none" opacity="0.58"/>'
            f'<path d="M{_fmt(-size * 0.42)} {_fmt(-size * 0.22)} L{_fmt(size * 0.14)} {_fmt(-size * 0.06)} '
            f'L{_fmt(size * 0.46)} {_fmt(size * 0.28)}" fill="none" stroke="{INK_UMBER}" '
            f'stroke-width="{_fmt(1.3 * sc)}" stroke-linecap="round" opacity="0.72"/>'
            f'</g>'
        )

    # 2. Secondary smaller sandstone pebbles & grit chips on higher parabolic arcs
    for j in range(10):
        hj1 = _hash01(j, 601)
        hj2 = _hash01(j, 613)
        side = -1.0 if (view == "front" and j % 2 == 0) else (1.0 if j < 7 else -1.0)
        pvx = side * (135.0 + hj1 * 340.0) * sc
        pvy = -(260.0 + hj2 * 240.0) * sc
        prx = _clamp(ix + pvx * t, 18.0, w - 18.0)
        pry = _clamp(iy + pvy * t + 0.5 * 510.0 * sc * (t * t), 18.0, h - 18.0)
        pr = (3.8 + 4.5 * _hash01(j, 619)) * sc
        pcol = STONE_LIGHT if j % 2 == 0 else (TERRACOTTA if j % 3 == 0 else STONE_OCHRE)
        parts.append(
            f'<polygon points="{_fmt(prx - pr)},{_fmt(pry)} {_fmt(prx)},{_fmt(pry - pr * 0.85)} '
            f'{_fmt(prx + pr)},{_fmt(pry + pr * 0.2)} {_fmt(prx - pr * 0.2)},{_fmt(pry + pr * 0.8)}" '
            f'fill="{pcol}" stroke="{INK_WARM}" stroke-width="{_fmt(1.4 * sc)}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _dust_plumes_svg(
    ix: float,
    iy: float,
    u: float,
    sc: float,
    w: int,
    h: int,
    uid: str,
    view: str = "side",
) -> str:
    """Billowing concentric warm-ochre dust rings hugging the ground + rising dust plumes."""
    if u <= 0.0:
        return ""
    e = _ease_out_cubic(u)
    fade = _clamp01(1.0 - max(0.0, u - 0.60) / 0.40)
    parts: List[str] = [f'<g id="{uid}_dust" opacity="{0.88 * fade:.2f}">']

    # 1. Expanding ground-hugging billowing warm-ochre dust ring
    ring_rx = (72.0 + 185.0 * e) * sc
    ring_ry = ring_rx * (0.34 if view == "front" else (0.28 if view == "three_quarter" else 0.22))
    ring_clouds = 12
    for k in range(ring_clouds):
        ang = (k / float(ring_clouds)) * math.tau + 0.14 * _hash01(k, 701)
        hk = _hash01(k, 709)
        rad = (17.0 + hk * 18.0) * sc * (0.62 + 0.65 * e)
        px = _clamp(ix + ring_rx * math.cos(ang), rad * 1.25 + 8.0, w - rad * 1.25 - 8.0)
        py = _clamp(iy + ring_ry * math.sin(ang) - rad * 0.35, rad + 16.0, h - rad * 0.9 - 6.0)
        fill = DUST_PEACH if k % 3 == 0 else (DUST_TAN if k % 3 == 1 else DUST_SHADOW)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rad * 1.22)}" ry="{_fmt(rad * 0.82)}" '
            f'fill="{fill}" stroke="{BURNT_UMBER}" stroke-width="{_fmt(1.5 * sc)}" opacity="0.74"/>'
            f'<path d="M{_fmt(px - rad * 0.56)} {_fmt(py - rad * 0.20)} '
            f'Q{_fmt(px)} {_fmt(py - rad * 0.62)} {_fmt(px + rad * 0.52)} {_fmt(py - rad * 0.18)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(2.2 * sc)}" '
            f'stroke-linecap="round" opacity="0.64"/>'
        )

    # 2. Rising billowing warm-ochre dust plumes lifting above the crater
    puffs = 8
    for i in range(puffs):
        h1 = _hash01(i, 151)
        h2 = _hash01(i, 173)
        side = -1.0 if (view == "front" and i % 2 == 0) else (1.0 if i < 6 else -1.0)
        spread = (42.0 + h1 * 175.0) * sc * e
        rise = (24.0 + h2 * 82.0) * sc * e
        rad = (18.0 + h2 * 24.0) * sc * (0.55 + 0.72 * e)
        px = _clamp(ix + side * spread, rad * 1.25 + 10.0, w - rad * 1.25 - 10.0)
        py = _clamp(iy - rise, rad + 18.0, h - rad - 10.0)
        fill = DUST_PEACH if i % 3 == 0 else (DUST_TAN if i % 3 == 1 else DUST_SHADOW)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rad * 1.16)}" ry="{_fmt(rad * 0.88)}" '
            f'fill="{fill}" stroke="{BURNT_UMBER}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.68"/>'
            f'<path d="M{_fmt(px - rad * 0.54)} {_fmt(py - rad * 0.24)} '
            f'Q{_fmt(px)} {_fmt(py - rad * 0.66)} {_fmt(px + rad * 0.50)} {_fmt(py - rad * 0.22)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(2.4 * sc)}" '
            f'stroke-linecap="round" opacity="0.60"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _front_impact_speed_needles_svg(
    ix: float,
    iy: float,
    u: float,
    w: int,
    h: int,
    sc: float,
    uid: str,
) -> str:
    """Dramatic radial impact speed needles around frame edges for front-view smash."""
    if u <= 0.0:
        return ""
    fade = _clamp01(1.0 - u * 0.76)
    parts: List[str] = [f'<g id="{uid}_speed_needles" opacity="{0.76 * fade:.2f}">']
    n_rays = 24
    for i in range(n_rays):
        ang = (i / float(n_rays)) * math.tau + 0.08 * _hash01(i, 211)
        r_in = (235.0 + 95.0 * _hash01(i, 223)) * sc
        r_out = max(w, h) * 0.74
        x0 = _clamp(ix + r_in * math.cos(ang), 8.0, w - 8.0)
        y0 = _clamp(iy + r_in * math.sin(ang), 8.0, h - 8.0)
        x1 = _clamp(ix + r_out * math.cos(ang), 4.0, w - 4.0)
        y1 = _clamp(iy + r_out * math.sin(ang), 4.0, h - 4.0)
        nx, ny = -math.sin(ang), math.cos(ang)
        hw = (3.6 + 4.0 * _hash01(i, 229)) * sc
        col = INK_WARM if i % 3 == 0 else (TERRACOTTA if i % 3 == 1 else ANTIQUE_GOLD)
        d = (
            f"M{_fmt(x0)} {_fmt(y0)} "
            f"L{_fmt(_clamp(x1 + nx * hw, 2.0, w - 2.0))} {_fmt(_clamp(y1 + ny * hw, 2.0, h - 2.0))} "
            f"L{_fmt(_clamp(x1 - nx * hw, 2.0, w - 2.0))} {_fmt(_clamp(y1 - ny * hw, 2.0, h - 2.0))} Z"
        )
        parts.append(f'<path d="{d}" fill="{col}" stroke="none"/>')
    parts.append("</g>")
    return "\n".join(parts)


def _golden_lotus_crater_svg(
    ix: float,
    iy: float,
    u: float,
    sc: float,
    uid: str,
    view: str = "side",
) -> str:
    """Radiant 8-petal golden lotus crater pattern blooming on the ground plane."""
    if u <= 0.0:
        return ""
    bloom = _ease_out_cubic(_clamp01(u * 1.40))
    fade = _clamp01(1.0 - max(0.0, u - 0.68) / 0.42)
    ry_scale = 0.44 if view == "front" else (0.36 if view == "three_quarter" else 0.30)
    R = (138.0 + 96.0 * bloom) * sc

    parts: List[str] = [f'<g id="{uid}_lotus_crater" opacity="{0.92 * fade:.2f}">']
    # Outer sacred mandala ring
    parts.append(
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(R * 1.12)}" ry="{_fmt(R * 1.12 * ry_scale)}" '
        f'fill="none" stroke="{ANTIQUE_GOLD}" stroke-width="{_fmt(4.0 * sc)}" '
        f'stroke-dasharray="{_fmt(18 * sc)} {_fmt(10 * sc)}"/>'
    )
    # 8 blooming golden lotus petals on ground perspective plane
    for k in range(8):
        ang = (k / 8.0) * math.tau + 0.12
        tip_x = ix + R * math.cos(ang)
        tip_y = iy + R * math.sin(ang) * ry_scale
        ang_l = ang - 0.30
        ang_r = ang + 0.30
        cl_x = ix + R * 0.56 * math.cos(ang_l)
        cl_y = iy + R * 0.56 * math.sin(ang_l) * ry_scale
        cr_x = ix + R * 0.56 * math.cos(ang_r)
        cr_y = iy + R * 0.56 * math.sin(ang_r) * ry_scale
        parts.append(
            f'<path d="M{_fmt(ix)} {_fmt(iy)} Q{_fmt(cl_x)} {_fmt(cl_y)} {_fmt(tip_x)} {_fmt(tip_y)} '
            f'Q{_fmt(cr_x)} {_fmt(cr_y)} {_fmt(ix)} {_fmt(iy)} Z" '
            f'fill="{GOLD_BRIGHT}" fill-opacity="0.48" '
            f'stroke="{ANTIQUE_GOLD}" stroke-width="{_fmt(2.8 * sc)}" stroke-linejoin="round"/>'
        )
    # Glowing central lotus seed-pod core
    parts.append(
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(40.0 * sc * bloom)}" '
        f'ry="{_fmt(40.0 * sc * ry_scale * bloom)}" '
        f'fill="{SOLAR_CREAM}" stroke="{SAFFRON}" stroke-width="{_fmt(3.2 * sc)}"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _wrap_svg_doc(
    w: int,
    h: int,
    body_layers: List[str],
    uid: str,
) -> str:
    """Wrap assembled layers into a self-contained SVG with single deduplicated crayon filter."""
    inner = "\n".join(body_layers)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        f'<defs>\n{_CRAYON_FILTER_DEF}\n</defs>\n'
        f'<g id="{uid}_root">\n{inner}\n</g>\n'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 7. ANIMATION 1: MACE GROUND-SHATTER SLAM (v44 HEAVY WEIGHT & TERRACED CRATER)
# ---------------------------------------------------------------------------

def mace_ground_shatter_frame(
    canon: str = "hanuman",
    weapon: str = "hanuman_gada",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
) -> str:
    """Render a cinema-grade hand-synced Mace/Club Ground-Shatter frame.

    Phases (`0.0..1.0`):
      - `0.00-0.30`: Deep Anticipation Wind-Up Crouch & Torso Counter-Torque (sunken
        braced legs, leaned-back coiled torso, warm-gold momentum rings).
      - `0.30-0.48`: Explosive Centrifugal Down-Swing (full torso uncoil & forward lunge,
        sweeping warm-gold/terracotta centrifugal smear arc locked to the mace head).
      - `0.48-0.56`: Crisp Hit-Stop Compression (ground-planted squash compression,
        incandescent impact starburst, crater shock-flash, and micro-tremor).
      - `0.56-1.00`: Bouncing Follow-Through Recoil & Terraced Seismic Eruption (damped
        recoil bounce, stepped terraced crater with uplifted sandstone lips, forked
        glowing fault-lines, flying 3-facet sandstone slabs, billowing warm-ochre dust
        rings, and expanding elliptical seismic shockwaves).
    """
    import crayon_human as ch

    u_id = _clean_uid(uid, "mgs")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    wspec = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)

    ground_y = h * (0.79 if vw == "front" else 0.805)
    char_scale = (0.285 if vw == "front" else 0.278) * sc

    imp = _compute_impact_dynamics(p, hit_start=0.48, hit_end=0.56)

    # Crisp micro-tremor peaking in hit-stop (0.48-0.56) and decaying through 0.68
    shake_x, shake_y = 0.0, 0.0
    if 0.48 <= p <= 0.68:
        su = (p - 0.48) / 0.20
        amp = 10.5 * sc * (1.0 - su)
        shake_x = amp * math.sin(su * 30.0)
        shake_y = amp * 0.72 * math.cos(su * 38.0)

    # Phase sub-interpolations
    if p < 0.30:
        stage = "raise"
        t_st = _smoothstep(p / 0.30)
        imp_u = 0.0
        body_sx = _lerp(1.00, 1.045, t_st)
        body_sy = _lerp(1.00, 0.945, t_st)
    elif p < 0.48:
        stage = "swing"
        # Heavy acceleration with slight stretch at peak downward whip
        t_st = _ease_in_quad((p - 0.30) / 0.18)
        imp_u = 0.0
        stretch = math.sin(t_st * math.pi)
        body_sx = 1.0 - 0.035 * stretch
        body_sy = 1.0 + 0.045 * stretch
    else:
        stage = "impact"
        t_st = _ease_out_cubic(min(1.0, (p - 0.48) / 0.18))
        imp_u = imp["imp_u"]
        body_sx = imp["squash_x"]
        body_sy = imp["squash_y"]

    recoil_dy = -imp["rebound_px"] * 0.42 * sc if stage == "impact" else 0.0

    # Character placement, deep anticipation crouch, torso counter-torque & arm kinematics
    sw_canon = _canon_shoulder_width(canon)
    if vw == "front":
        cx = w * 0.50 + shake_x
        sw_front = sw_canon - 8.0 if sw_canon != 148.0 else 140.0
        if stage == "raise":
            # Deep anticipation crouch + asymmetric shoulder counter-torque coil
            crouch_dy = _lerp(2.0 * sc, 24.0 * sc, t_st)
            tilt = _lerp(0.0, -9.0, t_st)
            head_tilt = _lerp(0.0, -6.0, t_st)
            # Centered two-handed overhead grip with elbows visibly framing the head
            grip_tx = _lerp(540.0, 534.0, t_st)
            grip_ty = _lerp(690.0, 610.0, t_st)
            el_out = _lerp(26.0, 20.0, t_st)
            el_y = _lerp(810.0, 795.0, t_st)
            u_l, f_l, ul_l, fl_l = _solve_front_elbow_guided_arm("L", sw_front, grip_tx - 6.0, grip_ty - 14.0, el_out, el_y)
            u_r, f_r, ul_r, fl_r = _solve_front_elbow_guided_arm("R", sw_front, grip_tx + 6.0, grip_ty + 14.0, el_out, el_y)
            arm_l = ch.Arm("L", u_l, f_l, ul=ul_l, fl=fl_l, hand="fist")
            arm_r = ch.Arm("R", u_r, f_r, ul=ul_r, fl=fl_r, hand="fist")
            legs = {
                "L": {"thigh": _lerp(16, 30, t_st), "shin": _lerp(-6, -14, t_st)},
                "R": {"thigh": _lerp(16, 28, t_st), "shin": _lerp(-6, -12, t_st)},
            }
            expr = "fierce"
        elif stage == "swing":
            # Explosive overhead-to-ground centered down-swing: elbows stay visibly outside torso
            # while forearms converge cleanly onto the centered Gada shaft!
            crouch_dy = _lerp(24.0 * sc, 42.0 * sc, t_st)
            tilt = _lerp(-9.0, 6.0, t_st)
            head_tilt = _lerp(-6.0, 7.0, t_st)
            grip_tx = _lerp(534.0, 540.0, t_st)
            grip_ty = _lerp(610.0, 1212.0, t_st)
            el_out = _lerp(20.0, 36.0, t_st) + 8.0 * math.sin(t_st * math.pi)
            el_y = _lerp(795.0, 1176.0, t_st)
            u_l, f_l, ul_l, fl_l = _solve_front_elbow_guided_arm("L", sw_front, grip_tx - 6.0, grip_ty - 14.0, el_out, el_y)
            u_r, f_r, ul_r, fl_r = _solve_front_elbow_guided_arm("R", sw_front, grip_tx + 6.0, grip_ty + 14.0, el_out, el_y)
            arm_l = ch.Arm("L", u_l, f_l, ul=ul_l, fl=fl_l, hand="fist")
            arm_r = ch.Arm("R", u_r, f_r, ul=ul_r, fl=fl_r, hand="fist")
            legs = {
                "L": {"thigh": _lerp(30, 38, t_st), "shin": _lerp(-14, -18, t_st)},
                "R": {"thigh": _lerp(28, 38, t_st), "shin": _lerp(-12, -18, t_st)},
            }
            expr = "shout"
        else:
            # Hit-stop deep compression -> bouncing recoil settle (continuous with swing end)
            crouch_dy = _lerp(44.0 * sc, 38.0 * sc, t_st) + recoil_dy
            tilt = _lerp(6.0, 2.0, t_st) - imp["bounce"] * 4.5
            head_tilt = 7.0 - imp["bounce"] * 3.5
            grip_tx = 540.0
            grip_ty = 1212.0 - imp["bounce"] * 36.0
            el_out = 36.0 - imp["bounce"] * 5.0
            el_y = 1176.0 - imp["bounce"] * 22.0
            u_l, f_l, ul_l, fl_l = _solve_front_elbow_guided_arm("L", sw_front, grip_tx - 6.0, grip_ty - 14.0, el_out, el_y)
            u_r, f_r, ul_r, fl_r = _solve_front_elbow_guided_arm("R", sw_front, grip_tx + 6.0, grip_ty + 14.0, el_out, el_y)
            arm_l = ch.Arm("L", u_l, f_l, ul=ul_l, fl=fl_l, hand="fist")
            arm_r = ch.Arm("R", u_r, f_r, ul=ul_r, fl=fl_r, hand="fist")
            legs = {
                "L": {"thigh": 38.0 - imp["bounce"] * 5.0, "shin": -18.0},
                "R": {"thigh": 38.0 - imp["bounce"] * 5.0, "shin": -18.0},
            }
            expr = "shout" if imp_u < 0.50 else "fierce"
        arms = [arm_l, arm_r]
        base_y = ground_y - 1150.0 * char_scale + crouch_dy + shake_y
    else:
        # Side & 3/4 view: deep wind-up recoil back -> explosive forward lunge -> hit-stop -> bounce
        is_tq = (vw == "three_quarter")
        lunge_dx = (
            _lerp(0.0, -34.0 * sc, t_st) if stage == "raise"
            else (_lerp(-34.0 * sc, 56.0 * sc, t_st) if stage == "swing"
                  else 56.0 * sc - imp["bounce"] * 8.0 * sc)
        )
        crouch_dy = (
            _lerp(2.0 * sc, 24.0 * sc, t_st) if stage == "raise"
            else (_lerp(24.0 * sc, 38.0 * sc, t_st) if stage == "swing"
                  else 40.0 * sc + recoil_dy)
        )
        cx = w * (0.36 if is_tq else 0.34) + lunge_dx + shake_x
        base_y = ground_y - 1150.0 * char_scale + crouch_dy + shake_y

        if stage == "raise":
            # Deep torso counter-torque leaning back heavily
            tilt = _lerp(-8.0, -25.0 if not is_tq else -21.0, t_st)
            head_tilt = _lerp(-2.0, -10.0, t_st)
            legs = {
                "L": {"thigh": _lerp(-18, -32, t_st), "shin": _lerp(-8, -20, t_st)},
                "R": {"thigh": _lerp(22, 34, t_st), "shin": _lerp(4, -6, t_st)},
            }
            expr = "fierce"
        elif stage == "swing":
            # Full-body counter-torque whip from -25° to +26°
            tilt = _lerp(-25.0 if not is_tq else -21.0, 26.0 if not is_tq else 22.0, t_st)
            head_tilt = _lerp(-10.0, 8.0, t_st)
            legs = {
                "L": {"thigh": _lerp(-32, -36, t_st), "shin": -20},
                "R": {"thigh": _lerp(34, 42, t_st), "shin": -10},
            }
            expr = "shout"
        else:
            # Hit-stop compression + bouncing follow-through recoil
            tilt = (27.0 if not is_tq else 23.0) - imp["bounce"] * 7.5
            head_tilt = 8.0 - imp["bounce"] * 4.0
            legs = {
                "L": {"thigh": -36.0 + imp["bounce"] * 5.0, "shin": -20.0},
                "R": {"thigh": 42.0 - imp["bounce"] * 6.0, "shin": -12.0},
            }
            expr = "shout" if imp_u < 0.48 else "fierce"

        if is_tq:
            # Exact two-bone IK for 3/4 view so BOTH near ("L") and far ("R") hands stay
            # locked collinearly onto the Gada shaft from wind-up through impact & recoil!
            sw_near = sw_canon * 0.94 - 6.0
            sw_far = sw_canon * 0.72 - 6.0
            if stage == "raise":
                grip_tx = _lerp(580.0, 548.0, t_st)
                grip_ty = _lerp(645.0, 595.0, t_st)
                shaft_ang_loc = math.radians(_lerp(-148.0, -122.0, t_st) - tilt)
            elif stage == "swing":
                # Smooth forward-sweeping quadratic Bezier arc from overhead coil to ground slam
                u_b = t_st
                inv_b = 1.0 - u_b
                grip_tx = (inv_b * inv_b) * 548.0 + 2.0 * inv_b * u_b * 735.0 + (u_b * u_b) * 682.0
                grip_ty = (inv_b * inv_b) * 595.0 + 2.0 * inv_b * u_b * 775.0 + (u_b * u_b) * 1192.0
                shaft_ang_loc = math.radians(_lerp(-122.0, 40.0, t_st) - tilt)
            else:
                grip_tx = 682.0 - imp["bounce"] * 18.0
                grip_ty = 1192.0 - imp["bounce"] * 40.0
                shaft_ang_loc = math.radians(40.0 - tilt)
            # Place near & far fists cleanly stacked along the Gada handle axis (±15 local units)
            dx_h = 15.0 * math.cos(shaft_ang_loc)
            dy_h = 15.0 * math.sin(shaft_ang_loc)
            u_l, f_l = _solve_two_bone_arm_ik("L", sw_near, grip_tx - dx_h, grip_ty - dy_h, elbow_sign=1.0)
            u_r, f_r = _solve_two_bone_arm_ik("R", sw_far, grip_tx + dx_h, grip_ty + dy_h, elbow_sign=-1.0)
            arm_near = ch.Arm("L", u_l, f_l, hand="fist")
            arm_far = ch.Arm("R", u_r, f_r, hand="fist")
        else:
            # Exact analytical 2-bone side-view IK so both fists stack collinearly on the Gada shaft
            if stage == "raise":
                grip_tx = _lerp(712.0, 682.0, t_st)
                grip_ty = _lerp(722.0, 692.0, t_st)
                shaft_w_deg = _lerp(-142.0, -124.0, t_st)
            elif stage == "swing":
                u_b = t_st
                inv_b = 1.0 - u_b
                grip_tx = (inv_b * inv_b) * 636.0 + 2.0 * inv_b * u_b * 790.0 + (u_b * u_b) * 736.0
                grip_ty = (inv_b * inv_b) * 696.0 + 2.0 * inv_b * u_b * 855.0 + (u_b * u_b) * 1188.0
                shaft_w_deg = _lerp(-124.0, 40.0, t_st)
            else:
                grip_tx = 736.0 - imp["bounce"] * 16.0
                grip_ty = 1188.0 - imp["bounce"] * 38.0
                shaft_w_deg = 40.0
            arm_near, arm_far = _solve_two_hand_gada_arms(
                "side", canon, 1, grip_tx, grip_ty, shaft_w_deg, tilt, hand_sep=34.0
            )
        arms = [arm_near, arm_far]

    fig = _build_mace_character(
        canon=canon,
        uid=f"{u_id}_ch",
        view=vw,
        facing=1,
        arms=arms,
        legs=legs,
        tilt=tilt,
        head_tilt=head_tilt,
        expression=expr,
        halo=halo,
    )
    fig.place(cx, base_y, scale=char_scale, flip=False)

    # Extract exact world-space gripping hand anchor(s) and apply identical ground squash transform!
    gx0, gy0, _ = _compute_hand_world_anchor(fig, 0)
    gx1, gy1, _ = _compute_hand_world_anchor(fig, 1)
    grip_x, grip_y = _apply_scale_about(
        (gx0 + gx1) * 0.5, (gy0 + gy1) * 0.5, cx, ground_y, body_sx, body_sy
    )

    # Compute Gada head position locked to (grip_x, grip_y)
    head_squash = (1.13, 0.88) if imp["in_hitstop"] else (1.0, 1.0)
    if vw == "front":
        impact_x = cx
        impact_y = ground_y + 22.0 * sc
        if stage == "raise":
            # Counter-torqued overhead wind-up leaning slightly over left shoulder
            ang = math.radians(_lerp(-84.0, -104.0, t_st))
            shaft_L = 142.0 * sc
            head_x = grip_x + shaft_L * math.cos(ang)
            head_y = max(56.0 * sc, grip_y + shaft_L * math.sin(ang))
            foreshort = _lerp(1.02, 1.14, t_st)
        elif stage == "swing":
            # Smooth continuous centrifugal down-swing from coiled overhead straight down to foreground crater
            start_hx = grip_x + 142.0 * sc * math.cos(math.radians(-104.0))
            start_hy = max(56.0 * sc, grip_y + 142.0 * sc * math.sin(math.radians(-104.0)))
            arc_x = math.sin(t_st * math.pi) * 16.0 * sc
            head_x = _lerp(start_hx, impact_x, t_st) + arc_x
            head_y = _lerp(start_hy, impact_y - 8.0 * sc, t_st)
            foreshort = _lerp(1.14, 1.52, t_st)
        else:
            # Embedded in foreground crater with crisp hit-stop compression & bouncing recoil
            head_x = impact_x
            head_y = impact_y - 8.0 * sc - imp["rebound_px"] * sc
            foreshort = _lerp(1.52, 1.40, t_st)
    else:
        impact_x = cx + (188.0 if vw == "three_quarter" else 198.0) * sc
        impact_y = ground_y + (8.0 if vw == "three_quarter" else 4.0) * sc
        shaft_L = 184.0 * sc
        if stage == "raise":
            # Heavy inertia lag: mace coils cleanly behind head with generous top-border headroom
            ang_deg = _lerp(-142.0, -124.0, t_st)
            ang = math.radians(ang_deg)
            head_x, head_y = _enforce_gada_bounds_and_shaft(
                grip_x, grip_y,
                grip_x + shaft_L * math.cos(ang),
                grip_y + shaft_L * math.sin(ang),
                w, h, sc, min_shaft=138.0, top_margin=82.0,
            )
            foreshort = 1.02
        elif stage == "swing":
            # Sweeping 162° centrifugal overhead down-swing arc (-122° -> +40°)
            ang_deg = _lerp(-122.0, 40.0, t_st)
            ang = math.radians(ang_deg)
            head_x = grip_x + shaft_L * math.cos(ang)
            head_y = _clamp(grip_y + shaft_L * math.sin(ang), 42.0 * sc, impact_y - 8.0 * sc)
            foreshort = 1.08 + 0.08 * math.sin(t_st * math.pi)
        else:
            # Embedded in terraced crater at hit-stop, then bounces slightly on follow-through recoil!
            head_x = impact_x
            head_y = impact_y - 10.0 * sc - imp["rebound_px"] * sc
            foreshort = 1.08

    # Assemble layered composition
    layers: List[str] = []
    layers.append(
        _arena_backdrop_svg(
            w, h, bg, ground_y, impact_x, impact_y - 80 * sc, u_id,
            drama=0.82 if stage == "impact" else (0.45 if stage == "swing" else 0.24),
        )
    )

    # Character contact ground shadow (widens during crouch/hit-stop)
    sh_rx = (88.0 if vw == "front" else 96.0) * sc * body_sx
    layers.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ground_y + 4 * sc)}" '
        f'rx="{_fmt(sh_rx)}" ry="{_fmt(16.0 * sc)}" '
        f'fill="{SHADOW_UMBER}" opacity="0.36"/>'
    )

    # Ground-level terraced seismic layers BEHIND character & Gada
    if stage == "impact":
        layers.append(_ground_fissures_svg(impact_x, impact_y, imp_u, wspec, sc, w, h, u_id, view=vw))
        layers.append(_seismic_shockwave_rings_svg(impact_x, impact_y, imp_u, wspec, sc, u_id, view=vw, w=w, h=h))

    # Gathering momentum rings behind character during deep wind-up crouch
    if stage == "raise":
        layers.append(_gathering_momentum_rings_svg(head_x, head_y, t_st, wspec, sc, u_id, w=w, h=h))

    # Character SVG wrapped in ground-planted squash/stretch transform
    char_svg = _strip_crayon_defs(fig.svg())
    sq_tf = _body_squash_transform(cx, ground_y, body_sx, body_sy)
    layers.append(f'<g id="{u_id}_character" transform="{sq_tf}">\n{char_svg}\n</g>')

    # Sweeping centrifugal smear arc locked to mace head during down-swing (and brief residual flash on hit-stop)
    if stage == "swing" or (stage == "impact" and imp["in_hitstop"]):
        sm_int = (0.35 + 0.65 * math.sin(_clamp01(t_st) * math.pi * 0.85)) if stage == "swing" else (0.68 * (1.0 - imp["hit_u"]))
        if vw == "front":
            # Perspective-sweeping curved centrifugal smear locked directly to (head_x, head_y)
            pts_v = [
                (_clamp(cx - 52 * sc, 20.0, w - 20.0), max(38 * sc, grip_y - 154 * sc)),
                (_clamp(cx - 26 * sc, 20.0, w - 20.0), _lerp(grip_y - 120 * sc, head_y, 0.34)),
                (_clamp(cx + 8 * sc, 20.0, w - 20.0), _lerp(grip_y - 62 * sc, head_y, 0.68)),
                (head_x, head_y),
            ]
            layers.append(
                f'<g id="{u_id}_front_smear" opacity="{0.92 * sm_int:.2f}">'
                f'<path d="{_tapered_ribbon_path(pts_v, [18 * sc, 56 * sc, 92 * sc, 114 * sc], w=w, h=h, margin=12.0)}" '
                f'fill="{wspec["smear_outer"]}" stroke="{INK_WARM}" stroke-width="{_fmt(2.4 * sc)}"/>'
                f'<path d="{_tapered_ribbon_path(pts_v, [10 * sc, 34 * sc, 58 * sc, 72 * sc], w=w, h=h, margin=12.0)}" '
                f'fill="{wspec["smear_mid"]}"/>'
                f'<path d="{_tapered_ribbon_path(pts_v, [4 * sc, 14 * sc, 24 * sc, 32 * sc], w=w, h=h, margin=12.0)}" '
                f'fill="{wspec["smear_core"]}"/>'
                f'</g>'
            )
        else:
            cur_ang = _lerp(-122.0, 40.0, t_st) if stage == "swing" else math.degrees(math.atan2(head_y - grip_y, head_x - grip_x))
            trail_span = _lerp(72.0, 136.0, t_st) if stage == "swing" else 118.0
            layers.append(
                _centrifugal_mace_smear_svg(
                    piv_x=grip_x,
                    piv_y=grip_y,
                    head_x=head_x,
                    head_y=head_y,
                    rx=shaft_L,
                    ry=shaft_L * (0.94 if vw == "three_quarter" else 1.0),
                    ang_start_deg=cur_ang - trail_span,
                    ang_end_deg=cur_ang,
                    intensity=sm_int,
                    wspec=wspec,
                    sc=sc,
                    w=w,
                    h=h,
                    uid=u_id,
                )
            )

    # Hit-stop compression flash right behind/around mace head at 0.48-0.56
    if imp["in_hitstop"]:
        layers.append(_hitstop_impact_flash_svg(impact_x, impact_y - 6 * sc, imp["hit_u"], wspec, sc, w, h, u_id, view=vw))

    # Hand-synced Gada locked directly to (grip_x, grip_y) -> (head_x, head_y)
    layers.append(
        _render_gada_svg(
            grip_x=grip_x,
            grip_y=grip_y,
            head_x=head_x,
            head_y=head_y,
            wspec=wspec,
            uid=u_id,
            scale=sc,
            foreshorten=foreshort,
            glow_intensity=0.95 if imp["in_hitstop"] else (0.78 if stage == "impact" else (0.62 if stage == "swing" else 0.28)),
            head_squash=head_squash,
        )
    )
    gx0_s, gy0_s = _apply_scale_about(gx0, gy0, cx, ground_y, body_sx, body_sy)
    gx1_s, gy1_s = _apply_scale_about(gx1, gy1, cx, ground_y, body_sx, body_sy)
    layers.append(_render_dual_hand_wraps(gx0_s, gy0_s, gx1_s, gy1_s, head_x, head_y, sc, u_id, fig, canon))

    # Foreground impact debris: billowing warm-ochre dust rings, flying 3-facet sandstone slabs & front speed needles
    if stage == "impact":
        layers.append(_dust_plumes_svg(impact_x, impact_y, imp_u, sc, w, h, u_id, view=vw))
        layers.append(_flying_rock_slabs_svg(impact_x, impact_y, imp_u, sc, w, h, u_id, view=vw, count=14))
        if vw == "front":
            layers.append(_front_impact_speed_needles_svg(impact_x, impact_y - 40 * sc, imp_u, w, h, sc, u_id))

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 8. ANIMATION 2: HEAVY HORIZONTAL TORSO-DRIVEN CLUB SWEEP (v44)
# ---------------------------------------------------------------------------

def mace_heavy_swing_frame(
    canon: str = "bhima",
    weapon: str = "bhima_gada",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
) -> str:
    """Render a heavy torso-driven horizontal club sweep with deep wind-up crouch,
    full counter-torque, mace-locked centrifugal smear, 0.48-0.56 hit-stop & recoil."""
    import crayon_human as ch

    u_id = _clean_uid(uid, "mhs")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    wspec = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)

    ground_y = h * 0.805
    char_scale = 0.282 * sc
    imp = _compute_impact_dynamics(p, hit_start=0.48, hit_end=0.56)

    if p < 0.30:
        stage = "coil"
        t_st = _smoothstep(p / 0.30)
        sweep_u = 0.0
        body_sx = _lerp(1.00, 1.05, t_st)
        body_sy = _lerp(1.00, 0.94, t_st)
    elif p < 0.48:
        stage = "sweep"
        t_st = _ease_in_quad((p - 0.30) / 0.18)
        sweep_u = t_st
        stretch = math.sin(t_st * math.pi)
        body_sx = 1.0 + 0.04 * stretch
        body_sy = 1.0 - 0.03 * stretch
    else:
        stage = "brake"
        t_st = _smoothstep((p - 0.48) / 0.52)
        sweep_u = 1.0
        body_sx = imp["squash_x"]
        body_sy = imp["squash_y"]

    # Slight recoil pull-back after hit-stop compression (0.56-1.00)
    recoil_ang = imp["bounce"] * 14.0 if stage == "brake" else 0.0
    recoil_dx = -imp["bounce"] * 10.0 * sc if stage == "brake" else 0.0

    # Character horizontal drive, deep crouch & full torso counter-torque with 2-hand shaft-locked IK
    if vw == "front":
        cx = w * 0.50 + (_lerp(-24.0, 28.0, sweep_u) * sc) + recoil_dx
        crouch_dy = _lerp(16.0 * sc, 34.0 * sc, t_st if stage == "coil" else 1.0)
        tilt = _lerp(-16.0, 16.0, sweep_u) - imp["bounce"] * 5.0
        head_tilt = _lerp(-8.0, 6.0, sweep_u)
        ang_deg_pre = _lerp(168.0, 10.0, sweep_u) + recoil_ang
        if stage == "coil":
            grip_tx = _lerp(495.0, 456.0, t_st)
            grip_ty = _lerp(1135.0, 1152.0, t_st)
        else:
            grip_tx = _lerp(456.0, 628.0, sweep_u) - imp["bounce"] * 12.0
            grip_ty = _lerp(1152.0, 1110.0, sweep_u)
        arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, ang_deg_pre, tilt, hand_sep=34.0)
        legs = {"L": {"thigh": 32, "shin": -14}, "R": {"thigh": 34, "shin": -14}}
    else:
        is_tq = (vw == "three_quarter")
        skid_dx = _lerp(-34.0 * sc, 72.0 * sc, sweep_u) + recoil_dx
        cx = w * (0.38 if is_tq else 0.36) + skid_dx
        crouch_dy = _lerp(14.0 * sc, 32.0 * sc, t_st if stage == "coil" else 1.0)
        tilt = _lerp(-22.0 if not is_tq else -19.0, 20.0 if not is_tq else 18.0, sweep_u) - imp["bounce"] * 6.0
        head_tilt = _lerp(-8.0, 5.0, sweep_u)
        ang_deg_pre = (_lerp(174.0, -6.0, sweep_u) if is_tq else _lerp(172.0, -4.0, sweep_u)) + recoil_ang
        if stage == "coil":
            grip_tx = _lerp(485.0, 438.0, t_st)
            grip_ty = _lerp(1110.0, 1138.0, t_st)
        else:
            grip_tx = _lerp(438.0, 748.0, sweep_u) - imp["bounce"] * 16.0
            grip_ty = _lerp(1138.0, 1086.0, sweep_u)
        arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, ang_deg_pre, tilt, hand_sep=36.0)
        legs = {
            "L": {"thigh": _lerp(-20, -38, sweep_u), "shin": -18},
            "R": {"thigh": _lerp(22, 42, sweep_u), "shin": -10},
        }

    base_y = ground_y - 1150.0 * char_scale + crouch_dy
    expr = "fierce" if stage == "coil" else "shout"

    fig = _build_mace_character(
        canon=canon,
        uid=f"{u_id}_ch",
        view=vw,
        facing=1,
        arms=arms,
        legs=legs,
        tilt=tilt,
        head_tilt=head_tilt,
        expression=expr,
        halo=halo,
    )
    fig.place(cx, base_y, scale=char_scale, flip=False)

    gx0, gy0, _ = _compute_hand_world_anchor(fig, 0)
    gx1, gy1, _ = _compute_hand_world_anchor(fig, 1)
    grip_x, grip_y = _apply_scale_about(
        (gx0 + gx1) * 0.5, (gy0 + gy1) * 0.5, cx, ground_y, body_sx, body_sy
    )

    # Horizontal centrifugal sweep shaft geometry locked to grip
    shaft_L = 194.0 * sc
    if vw == "front":
        ang_deg = _lerp(168.0, 10.0, sweep_u) + recoil_ang
        ang = math.radians(ang_deg)
        rx_s = shaft_L * 1.18
        ry_s = shaft_L * 0.36
        head_x = _clamp(grip_x + rx_s * math.cos(ang), 42.0 * sc, w - 42.0 * sc)
        head_y = _clamp(grip_y + ry_s * math.sin(ang), 42.0 * sc, h - 42.0 * sc)
        foreshort = 1.02 + 0.44 * math.sin(sweep_u * math.pi)
    elif vw == "three_quarter":
        ang_deg = _lerp(174.0, -6.0, sweep_u) + recoil_ang
        ang = math.radians(ang_deg)
        rx_s = shaft_L * 1.08
        ry_s = shaft_L * 0.34
        head_x = _clamp(grip_x + rx_s * math.cos(ang), 42.0 * sc, w - 42.0 * sc)
        head_y = _clamp(grip_y + ry_s * math.sin(ang), 42.0 * sc, h - 42.0 * sc)
        foreshort = 1.06 + 0.18 * math.sin(sweep_u * math.pi)
    else:
        ang_deg = _lerp(172.0, -4.0, sweep_u) + recoil_ang
        ang = math.radians(ang_deg)
        rx_s = shaft_L * 1.04
        ry_s = shaft_L * 0.28
        head_x = _clamp(grip_x + rx_s * math.cos(ang), 42.0 * sc, w - 42.0 * sc)
        head_y = _clamp(grip_y + ry_s * math.sin(ang), 42.0 * sc, h - 42.0 * sc)
        foreshort = 1.10

    layers: List[str] = []
    layers.append(_arena_backdrop_svg(w, h, bg, ground_y, cx + 120 * sc, ground_y - 180 * sc, u_id, drama=0.58 if stage != "coil" else 0.28))

    # Ground shadow + heavy boot gravel-skid furrow & billowing warm-ochre dust
    layers.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ground_y + 4 * sc)}" '
        f'rx="{_fmt(100.0 * sc * body_sx)}" ry="{_fmt(16.0 * sc)}" fill="{SHADOW_UMBER}" opacity="0.36"/>'
    )
    if p > 0.20:
        sk_u = _clamp01((p - 0.20) / 0.70)
        sk_x0 = _clamp(cx - (155.0 + 95.0 * sk_u) * sc, 24.0, w - 24.0)
        sk_x1 = _clamp(cx + 32.0 * sc, 24.0, w - 24.0)
        skid_pts = [(sk_x0, ground_y + 2 * sc), ((sk_x0 + sk_x1) * 0.5, ground_y + 7 * sc), (sk_x1, ground_y + 2 * sc)]
        layers.append(
            f'<g id="{u_id}_skid" opacity="{0.82 * (1.0 - 0.30 * sk_u):.2f}">'
            f'<path d="{_tapered_ribbon_path(skid_pts, [7 * sc, 26 * sc, 40 * sc], w=w, h=h, margin=10.0)}" '
            f'fill="{DUST_TAN}" stroke="{BURNT_UMBER}" stroke-width="{_fmt(1.8 * sc)}"/>'
            f'</g>'
        )
        layers.append(_dust_plumes_svg(cx - 56.0 * sc, ground_y + 2 * sc, sk_u, sc * 0.76, w, h, f"{u_id}_sk", view="side"))

    # Character with ground-planted squash/stretch
    sq_tf = _body_squash_transform(cx, ground_y, body_sx, body_sy)
    layers.append(f'<g id="{u_id}_character" transform="{sq_tf}">\n{_strip_crayon_defs(fig.svg())}\n</g>')

    # Sweeping centrifugal smear arc locked directly to (head_x, head_y)
    if stage in ("sweep", "brake"):
        sm_alpha = math.sin(_clamp01((p - 0.28) / 0.58) * math.pi)
        if sm_alpha > 0.05:
            trail_span = _lerp(82.0, 148.0, sweep_u)
            layers.append(
                _centrifugal_mace_smear_svg(
                    piv_x=grip_x,
                    piv_y=grip_y,
                    head_x=head_x,
                    head_y=head_y,
                    rx=rx_s,
                    ry=ry_s,
                    ang_start_deg=ang_deg + trail_span,
                    ang_end_deg=ang_deg,
                    intensity=sm_alpha,
                    wspec=wspec,
                    sc=sc,
                    w=w,
                    h=h,
                    uid=f"{u_id}_hs",
                )
            )

    # Hit-stop apex shock-flash & flying sandstone chips (0.48-0.56)
    if imp["in_hitstop"]:
        layers.append(_hitstop_impact_flash_svg(head_x, head_y, imp["hit_u"], wspec, sc * 0.86, w, h, u_id, view=vw))

    # Hand-synced Gada + grip cap
    head_sq = (1.12, 0.89) if imp["in_hitstop"] else (1.0, 1.0)
    layers.append(
        _render_gada_svg(
            grip_x=grip_x,
            grip_y=grip_y,
            head_x=head_x,
            head_y=head_y,
            wspec=wspec,
            uid=u_id,
            scale=sc,
            foreshorten=foreshort,
            glow_intensity=0.88 if imp["in_hitstop"] else (0.68 if stage == "sweep" else 0.28),
            head_squash=head_sq,
        )
    )
    gx0_s, gy0_s = _apply_scale_about(gx0, gy0, cx, ground_y, body_sx, body_sy)
    gx1_s, gy1_s = _apply_scale_about(gx1, gy1, cx, ground_y, body_sx, body_sy)
    layers.append(_render_dual_hand_wraps(gx0_s, gy0_s, gx1_s, gy1_s, head_x, head_y, sc, u_id, fig, canon))

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 9. ANIMATION 3: LEAPING OVERHEAD WHIRL INTO TERRACED LOTUS-CRATER SLAM (v44)
# ---------------------------------------------------------------------------

def mace_whirl_crater_frame(
    canon: str = "vishnu",
    weapon: str = "kaumodaki",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
) -> str:
    """Render a coiled leap + overhead centrifugal whirl into a terraced golden lotus-crater slam."""
    import crayon_human as ch

    u_id = _clean_uid(uid, "mwc")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    wspec = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)

    ground_y = h * 0.805
    char_scale = 0.258 * sc
    imp = _compute_impact_dynamics(p, hit_start=0.48, hit_end=0.56)

    shake_x, shake_y = 0.0, 0.0
    if 0.48 <= p <= 0.66:
        su = (p - 0.48) / 0.18
        amp = 9.5 * sc * (1.0 - su)
        shake_x = amp * math.sin(su * 28.0)
        shake_y = amp * 0.68 * math.cos(su * 36.0)

    if p < 0.12:
        stage = "coil_leap"
        t_st = _smoothstep(p / 0.12)
        leap_h = 0.0
        imp_u = 0.0
        body_sx = _lerp(1.00, 1.06, t_st)
        body_sy = _lerp(1.00, 0.92, t_st)
    elif p < 0.36:
        stage = "whirl"
        t_st = (p - 0.12) / 0.24
        # Bounded airborne leap so overhead whirling Gada has generous headroom above crown & below top border
        leap_h = math.sin(t_st * math.pi * 0.86) * 58.0 * sc
        imp_u = 0.0
        body_sx = 0.97
        body_sy = 1.04
    elif p < 0.48:
        stage = "dive"
        t_st = _ease_in_quad((p - 0.36) / 0.12)
        leap_h = _lerp(58.0 * sc * math.sin(0.86 * math.pi), 0.0, t_st)
        imp_u = 0.0
        body_sx = 0.96
        body_sy = 1.05
    else:
        stage = "lotus_slam"
        t_st = _ease_out_cubic(min(1.0, (p - 0.48) / 0.18))
        leap_h = 0.0
        imp_u = imp["imp_u"]
        body_sx = imp["squash_x"]
        body_sy = imp["squash_y"]

    # Character stance & kinematics with 2-hand shaft-locked IK across all views
    cx = w * (0.50 if vw == "front" else (0.39 + 0.07 * (1.0 if stage == "lotus_slam" else t_st))) + shake_x
    crouch_dy = (
        _lerp(4.0 * sc, 28.0 * sc, t_st) if stage == "coil_leap"
        else (34.0 * sc - imp["rebound_px"] * 0.38 * sc if stage == "lotus_slam" else 0.0)
    )
    base_y = ground_y - 1150.0 * char_scale - leap_h + crouch_dy + shake_y

    spin_ang = (t_st * math.tau * 2.5) if stage == "whirl" else 0.0
    if vw == "front":
        tilt = -8.0 * t_st if stage == "coil_leap" else (-imp["bounce"] * 4.0 if stage == "lotus_slam" else 0.0)
        head_tilt = -5.0 if stage in ("coil_leap", "whirl") else 6.0
        if stage == "coil_leap":
            grip_tx, grip_ty = 540.0, _lerp(665.0, 610.0, t_st)
            arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, -124.0, tilt, hand_sep=30.0, elbow_out=24.0, elbow_y=790.0)
            legs = {"L": {"thigh": 30, "shin": -16}, "R": {"thigh": 30, "shin": -16}}
        elif stage == "whirl":
            # Both hands raised cleanly to upper-right outside the crown so the 2-hand grip is 100% visible!
            grip_tx = 648.0 + 18.0 * math.cos(spin_ang)
            grip_ty = 658.0
            whirl_ang_deg = math.degrees(math.atan2(-76.0 + 22.0 * math.sin(spin_ang), 142.0 * math.cos(spin_ang) - 95.0))
            arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, whirl_ang_deg, tilt, hand_sep=28.0)
            legs = {"L": {"thigh": 22, "shin": -18, "lift": 0.45}, "R": {"thigh": 18, "shin": -12, "lift": 0.30}}
        elif stage == "dive":
            grip_tx, grip_ty = 540.0, _lerp(590.0, 1200.0, t_st)
            arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, 90.0, tilt, hand_sep=30.0, elbow_out=30.0, elbow_y=_lerp(770.0, 1165.0, t_st))
            legs = {"L": {"thigh": 26, "shin": -12, "lift": 0.2}, "R": {"thigh": 26, "shin": -12, "lift": 0.2}}
        else:
            grip_tx, grip_ty = 540.0, 1205.0 - imp["bounce"] * 34.0
            arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, 90.0, tilt, hand_sep=30.0, elbow_out=34.0, elbow_y=1170.0 - imp["bounce"] * 22.0)
            legs = {"L": {"thigh": 38, "shin": -16}, "R": {"thigh": 38, "shin": -16}}
    else:
        if stage == "coil_leap":
            tilt = _lerp(-6.0, -16.0, t_st)
            head_tilt = -6.0
            grip_tx, grip_ty = 612.0, 665.0
            arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, -128.0, tilt, hand_sep=32.0)
            legs = {"L": {"thigh": -30, "shin": -22}, "R": {"thigh": 32, "shin": -12}}
        elif stage == "whirl":
            tilt = -10.0
            head_tilt = -5.0
            # Both hands raised cleanly to upper-forward side of crown (100% unobstructed 2-hand grip!)
            grip_tx = 678.0 + 18.0 * math.cos(spin_ang)
            grip_ty = 656.0
            whirl_ang_deg = math.degrees(math.atan2(-76.0 + 22.0 * math.sin(spin_ang), 142.0 * math.cos(spin_ang) - 95.0))
            arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, whirl_ang_deg, tilt, hand_sep=30.0)
            legs = {"L": {"thigh": -22, "shin": -26, "lift": 0.45}, "R": {"thigh": 28, "shin": -10, "lift": 0.35}}
        elif stage == "dive":
            tilt = _lerp(-10.0, 22.0, t_st)
            head_tilt = 5.0
            grip_tx = _lerp(590.0, 725.0, t_st)
            grip_ty = _lerp(585.0, 1185.0, t_st)
            arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, _lerp(-70.0, 42.0, t_st), tilt, hand_sep=32.0)
            legs = {"L": {"thigh": -26, "shin": -18, "lift": 0.2}, "R": {"thigh": 32, "shin": -8, "lift": 0.15}}
        else:
            tilt = 24.0 - imp["bounce"] * 7.0
            head_tilt = 6.0 - imp["bounce"] * 3.5
            grip_tx = 725.0 - imp["bounce"] * 16.0
            grip_ty = 1185.0 - imp["bounce"] * 36.0
            arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, 42.0, tilt, hand_sep=32.0)
            legs = {"L": {"thigh": -34, "shin": -18}, "R": {"thigh": 40, "shin": -10}}

    fig = _build_mace_character(
        canon=canon,
        uid=f"{u_id}_ch",
        view=vw,
        facing=1,
        arms=arms,
        legs=legs,
        tilt=tilt,
        head_tilt=head_tilt,
        expression="fierce" if stage in ("coil_leap", "whirl") else "shout",
        halo=halo,
    )
    fig.place(cx, base_y, scale=char_scale, flip=False)

    gx0, gy0, _ = _compute_hand_world_anchor(fig, 0)
    gx1, gy1, _ = _compute_hand_world_anchor(fig, 1)
    piv_sq_y = ground_y - leap_h
    grip_x, grip_y = _apply_scale_about(
        (gx0 + gx1) * 0.5, (gy0 + gy1) * 0.5, cx, piv_sq_y, body_sx, body_sy
    )

    impact_x = cx if vw == "front" else (cx + 188.0 * sc)
    impact_y = ground_y + (20.0 if vw == "front" else 4.0) * sc
    shaft_L = 166.0 * sc

    if stage == "coil_leap":
        ang = math.radians(-128.0)
        head_x, head_y = _enforce_gada_bounds_and_shaft(
            grip_x, grip_y, grip_x + shaft_L * math.cos(ang), grip_y + shaft_L * math.sin(ang),
            w, h, sc, min_shaft=128.0, top_margin=78.0,
        )
        foreshort = 1.02
    elif stage == "whirl":
        # Overhead circular whirl cleanly ABOVE the crown & centered over the warrior (never blocking face!)
        raw_hx = cx + shaft_L * 0.92 * math.cos(spin_ang)
        raw_hy = grip_y - 96.0 * sc + 24.0 * sc * math.sin(spin_ang)
        head_x, head_y = _enforce_gada_bounds_and_shaft(
            grip_x, grip_y, raw_hx, raw_hy, w, h, sc, min_shaft=124.0, top_margin=76.0,
        )
        foreshort = 1.0 + 0.18 * math.sin(spin_ang)
    elif stage == "dive":
        head_x = _lerp(grip_x + 42 * sc, impact_x, t_st)
        head_y = _lerp(max(64.0 * sc, grip_y - 122 * sc), impact_y - 12.0 * sc, t_st)
        foreshort = 1.26 if vw == "front" else 1.08
    else:
        head_x = impact_x
        head_y = impact_y - 10.0 * sc - imp["rebound_px"] * sc
        foreshort = 1.38 if vw == "front" else 1.08

    layers: List[str] = []
    layers.append(
        _arena_backdrop_svg(
            w, h, bg, ground_y, impact_x, impact_y - 100 * sc, u_id,
            drama=0.76 if stage == "lotus_slam" else 0.36,
        )
    )

    # Shrinking airborne shadow on ground
    sh_factor = _clamp(1.0 - leap_h / (180.0 * sc), 0.45, 1.0)
    layers.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ground_y + 4 * sc)}" '
        f'rx="{_fmt(90.0 * sc * sh_factor * body_sx)}" ry="{_fmt(15.0 * sc * sh_factor)}" '
        f'fill="{SHADOW_UMBER}" opacity="{0.36 * sh_factor:.2f}"/>'
    )

    # Terraced Fissures + Golden Lotus Crater + Shockwaves on impact
    if stage == "lotus_slam":
        layers.append(_ground_fissures_svg(impact_x, impact_y, imp_u, wspec, sc, w, h, u_id, view=vw))
        layers.append(_golden_lotus_crater_svg(impact_x, impact_y, imp_u, sc, u_id, view=vw))
        layers.append(_seismic_shockwave_rings_svg(impact_x, impact_y, imp_u, wspec, sc, u_id, view=vw, w=w, h=h))

    # Overhead concentric golden/terracotta centrifugal whirl rings during leap
    if stage == "whirl":
        wy = max(72.0 * sc, grip_y - 94.0 * sc)
        whirl_parts: List[str] = [f'<g id="{u_id}_whirl_rings" opacity="0.88">']
        for k, (rx_m, ry_m, col, sw_k) in enumerate([
            (178.0, 46.0, wspec["smear_outer"], 10.0),
            (148.0, 36.0, GOLD_BRIGHT, 7.0),
            (112.0, 26.0, SOLAR_CREAM, 4.4),
        ]):
            dash = f"{_fmt((98 - k * 14) * sc)} {_fmt(34 * sc)}"
            whirl_parts.append(
                f'<ellipse cx="{_fmt(grip_x)}" cy="{_fmt(wy)}" '
                f'rx="{_fmt(rx_m * sc)}" ry="{_fmt(ry_m * sc)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt(sw_k * sc)}" '
                f'stroke-dasharray="{dash}" stroke-linecap="round"/>'
            )
        whirl_parts.append("</g>")
        layers.append("\n".join(whirl_parts))

    # Character with squash/stretch
    sq_tf = _body_squash_transform(cx, piv_sq_y, body_sx, body_sy)
    layers.append(f'<g id="{u_id}_character" transform="{sq_tf}">\n{_strip_crayon_defs(fig.svg())}\n</g>')

    # Diving golden speed ribbons + centrifugal smear during dive
    if stage == "dive":
        div_parts: List[str] = [f'<g id="{u_id}_dive_ribbons" opacity="0.84">']
        for k in (-2, -1, 0, 1, 2):
            rx = _clamp(cx + k * 42.0 * sc, 18.0, w - 18.0)
            y0 = max(28.0 * sc, base_y - 45.0 * sc)
            y1 = min(ground_y - 12.0 * sc, head_y + 16.0 * sc)
            col = SOLAR_CREAM if k == 0 else (GOLD_BRIGHT if abs(k) == 1 else SAFFRON)
            div_parts.append(
                f'<path d="M{_fmt(rx)} {_fmt(y0)} L{_fmt(rx)} {_fmt(y1)}" '
                f'stroke="{col}" stroke-width="{_fmt((6.8 - abs(k) * 1.3) * sc)}" '
                f'stroke-linecap="round"/>'
            )
        div_parts.append("</g>")
        layers.append("\n".join(div_parts))

    if imp["in_hitstop"]:
        layers.append(_hitstop_impact_flash_svg(impact_x, impact_y - 6 * sc, imp["hit_u"], wspec, sc, w, h, u_id, view=vw))

    # Hand-synced Kaumodaki / Gada
    head_sq = (1.13, 0.88) if imp["in_hitstop"] else (1.0, 1.0)
    layers.append(
        _render_gada_svg(
            grip_x=grip_x,
            grip_y=grip_y,
            head_x=head_x,
            head_y=head_y,
            wspec=wspec,
            uid=u_id,
            scale=sc,
            foreshorten=foreshort,
            glow_intensity=0.95 if imp["in_hitstop"] else (0.86 if stage == "lotus_slam" else 0.58),
            head_squash=head_sq,
        )
    )
    gx0_s, gy0_s = _apply_scale_about(gx0, gy0, cx, piv_sq_y, body_sx, body_sy)
    gx1_s, gy1_s = _apply_scale_about(gx1, gy1, cx, piv_sq_y, body_sx, body_sy)
    layers.append(_render_dual_hand_wraps(gx0_s, gy0_s, gx1_s, gy1_s, head_x, head_y, sc, u_id, fig, canon))

    if stage == "lotus_slam":
        layers.append(_dust_plumes_svg(impact_x, impact_y, imp_u, sc * 0.94, w, h, u_id, view=vw))
        layers.append(_flying_rock_slabs_svg(impact_x, impact_y, imp_u, sc, w, h, u_id, view=vw, count=14))

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 10. v70.0.0 GADA-YUDDHA DUEL FX HELPERS & 3 NEW DUEL MOVESETS
# ---------------------------------------------------------------------------

def _bounded_foot_dust_svg(
    fx: float,
    fy: float,
    u: float,
    sc: float,
    w: int,
    h: int,
    uid: str,
    direction: float = -1.0,
    dust_scale: float = MAX_DUST_SCALE,
) -> str:
    """Bounded warm-ochre foot-brace / uppercut dust puffs strictly capped by MAX_DUST_SCALE (0.65)."""
    t = _clamp01(u)
    if t <= 0.02 or t >= 0.99:
        return ""
    eff_scale = min(max(0.15, _safe_float(dust_scale, MAX_DUST_SCALE)), MAX_DUST_SCALE) * sc
    e = _ease_out_cubic(t)
    fade = _clamp01(1.0 - max(0.0, t - 0.58) / 0.42)
    dir_s = -1.0 if direction < 0 else 1.0
    parts: List[str] = [f'<g id="{uid}_fdust" opacity="{0.82 * fade:.2f}">']
    for i in range(6):
        h1 = _hash01(i, 811)
        h2 = _hash01(i, 823)
        spread = (18.0 + 78.0 * h1) * eff_scale * e
        rise = (6.0 + 36.0 * h2) * eff_scale * e
        rad = (12.0 + 13.0 * h2) * eff_scale * (0.60 + 0.55 * e)
        px = _clamp(fx + dir_s * spread, rad + 10.0, w - rad - 10.0)
        py = _clamp(fy - rise, rad + 12.0, h - rad - 6.0)
        fill = DUST_PEACH if i % 3 == 0 else (DUST_TAN if i % 3 == 1 else DUST_SHADOW)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rad * 1.24)}" ry="{_fmt(rad * 0.78)}" '
            f'fill="{fill}" stroke="{BURNT_UMBER}" stroke-width="{_fmt(1.5 * sc)}" opacity="0.76"/>'
            f'<path d="M{_fmt(px - rad * 0.52)} {_fmt(py - rad * 0.16)} '
            f'Q{_fmt(px)} {_fmt(py - rad * 0.52)} {_fmt(px + rad * 0.48)} {_fmt(py - rad * 0.14)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.8 * sc)}" stroke-linecap="round" opacity="0.62"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _clash_shockwave_and_sparks_svg(
    cx: float,
    cy: float,
    u: float,
    sc: float,
    w: int,
    h: int,
    uid: str,
    intensity: float = 1.0,
) -> str:
    """Concentric golden-vermilion shockwave rings, incandescent starburst & flying metallic sparks."""
    t = _clamp01(u)
    if t <= 0.01:
        return ""
    e = _ease_out_cubic(t)
    fade = _clamp01(1.0 - max(0.0, t - 0.62) / 0.38) * _clamp01(intensity)
    if fade <= 0.03:
        return ""

    parts: List[str] = [f'<g id="{uid}_clash_fx" opacity="{fade:.2f}">']

    # 1. Concentric golden-vermilion shockwave rings pulsing from clash center
    ring_specs = [
        (36.0 + 188.0 * e, VERMILION, 7.2, 0.88, ""),
        (24.0 + 148.0 * e, SAFFRON, 5.4, 0.92, f' stroke-dasharray="{_fmt(26 * sc)} {_fmt(12 * sc)}"'),
        (16.0 + 106.0 * e, GOLD_BRIGHT, 4.2, 0.95, ""),
        (10.0 + 66.0 * e, SOLAR_CREAM, 3.0, 0.96, ""),
    ]
    for r_raw, col, sw_k, op_k, dash in ring_specs:
        r = min(r_raw * sc, max(28.0 * sc, min(cx - 12.0, w - 12.0 - cx, cy - 12.0, h - 12.0 - cy)))
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw_k * sc)}"{dash} opacity="{op_k:.2f}"/>'
        )

    # 2. Central golden-vermilion collision starburst
    pulse = 0.72 + 0.32 * math.sin(t * math.pi * 3.0)
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    spikes = 14
    for i in range(spikes * 2):
        ang = (i / float(spikes * 2)) * math.tau + 0.09 * _hash01(i, 907)
        ro = (74.0 if i % 2 == 0 else 26.0) * sc * pulse
        ri = (46.0 if i % 2 == 0 else 16.0) * sc * pulse
        outer_pts.append((_clamp(cx + ro * math.cos(ang), 12.0, w - 12.0), _clamp(cy + ro * math.sin(ang), 12.0, h - 12.0)))
        inner_pts.append((_clamp(cx + ri * math.cos(ang), 12.0, w - 12.0), _clamp(cy + ri * math.sin(ang), 12.0, h - 12.0)))
    parts.append(
        f'<path d="{_poly_path(outer_pts)}" fill="{VERMILION}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round" opacity="0.88"/>'
        f'<path d="{_poly_path(inner_pts)}" fill="{SOLAR_CREAM}" stroke="{SAFFRON}" '
        f'stroke-width="{_fmt(1.8 * sc)}" stroke-linejoin="round"/>'
    )

    # 3. Flying metallic sparks (tapered warm-gold / vermilion / cream streaks)
    for k in range(18):
        hk1 = _hash01(k, 919)
        hk2 = _hash01(k, 929)
        ang = (k / 18.0) * math.tau + (hk1 - 0.5) * 0.28
        dist0 = (26.0 + (115.0 + 135.0 * hk2) * e) * sc
        slen = (20.0 + 34.0 * hk1) * sc * (1.0 - 0.35 * t)
        x0 = _clamp(cx + dist0 * math.cos(ang), 14.0, w - 14.0)
        y0 = _clamp(cy + dist0 * math.sin(ang) + 28.0 * sc * (t * t), 14.0, h - 14.0)
        x1 = _clamp(x0 - slen * math.cos(ang), 14.0, w - 14.0)
        y1 = _clamp(y0 - slen * math.sin(ang), 14.0, h - 14.0)
        scol = SOLAR_CREAM if k % 3 == 0 else (GOLD_BRIGHT if k % 3 == 1 else VERMILION)
        parts.append(
            f'<path d="M{_fmt(x0)} {_fmt(y0)} L{_fmt(x1)} {_fmt(y1)}" '
            f'stroke="{scol}" stroke-width="{_fmt((3.6 - (k % 3) * 0.7) * sc)}" stroke-linecap="round"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _warm_ink_impact_cut_svg(
    cx: float,
    cy: float,
    w: int,
    h: int,
    sc: float,
    uid: str,
    frame_idx: int = 0,
) -> str:
    """2-frame warm-ink sakuga impact cut (0 pure black, 0 pure white, 100% warm-crayon safe).

    Frame 0: Deep warm-ink (#2a1d14) dramatic flash backdrop with incandescent solar-cream
    (#fff8dc) radial lightning wedges & vermilion (#c84628) clash shock-ring.
    Frame 1: Inverted sunlit parchment-cream (#fff4ca) impact flash with bold warm-ink
    (#2a1d14) speed-needles converging on the collision point.
    """
    is_dark = (int(frame_idx) % 2 == 0)
    bg_fill = INK_WARM if is_dark else CREAM_GLOW
    ray_main = SOLAR_CREAM if is_dark else INK_WARM
    ray_acc = VERMILION if is_dark else TERRACOTTA
    parts: List[str] = [
        f'<g id="{uid}_ink_cut">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg_fill}" opacity="0.86"/>',
    ]
    n_rays = 28
    max_r = math.hypot(w, h) * 0.75
    for i in range(n_rays):
        ang = (i / float(n_rays)) * math.tau + 0.05 * _hash01(i, 953 + frame_idx)
        r_in = (48.0 + 62.0 * _hash01(i, 967)) * sc
        hw = (7.0 + 11.0 * _hash01(i, 971)) * sc
        x0 = _clamp(cx + r_in * math.cos(ang), 4.0, w - 4.0)
        y0 = _clamp(cy + r_in * math.sin(ang), 4.0, h - 4.0)
        x1 = _clamp(cx + max_r * math.cos(ang), 2.0, w - 2.0)
        y1 = _clamp(cy + max_r * math.sin(ang), 2.0, h - 2.0)
        nx, ny = -math.sin(ang), math.cos(ang)
        col = ray_main if i % 3 != 0 else ray_acc
        d = (
            f"M{_fmt(x0)} {_fmt(y0)} "
            f"L{_fmt(_clamp(x1 + nx * hw, 2.0, w - 2.0))} {_fmt(_clamp(y1 + ny * hw, 2.0, h - 2.0))} "
            f"L{_fmt(_clamp(x1 - nx * hw, 2.0, w - 2.0))} {_fmt(_clamp(y1 - ny * hw, 2.0, h - 2.0))} Z"
        )
        parts.append(f'<path d="{d}" fill="{col}" opacity="0.90"/>')

    # Crisp clash flash ring & star core
    parts.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(118.0 * sc)}" '
        f'fill="none" stroke="{VERMILION}" stroke-width="{_fmt(9.0 * sc)}" opacity="0.92"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(54.0 * sc)}" '
        f'fill="{SOLAR_CREAM}" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(5.0 * sc)}"/>'
        f'</g>'
    )
    return "\n".join(parts)


def _parry_deflection_burst_svg(
    px: float,
    py: float,
    u: float,
    sc: float,
    w: int,
    h: int,
    uid: str,
) -> str:
    """Crisp metallic diagonal shaft-parry spark fan & golden-vermilion deflection arc."""
    t = _clamp01(u)
    if t <= 0.02 or t >= 0.99:
        return ""
    fade = math.sin(t * math.pi)
    e = _ease_out_cubic(t)
    parts: List[str] = [f'<g id="{uid}_parry_fx" opacity="{0.94 * fade:.2f}">']
    # Tilted elliptical parry shield-ring aligned to diagonal shaft
    parts.append(
        f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt((34.0 + 76.0 * e) * sc)}" '
        f'ry="{_fmt((16.0 + 30.0 * e) * sc)}" transform="rotate(-38 {_fmt(px)} {_fmt(py)})" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(5.5 * sc)}"/>'
        f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt((22.0 + 52.0 * e) * sc)}" '
        f'ry="{_fmt((10.0 + 20.0 * e) * sc)}" transform="rotate(-38 {_fmt(px)} {_fmt(py)})" '
        f'fill="none" stroke="{VERMILION}" stroke-width="{_fmt(3.4 * sc)}"/>'
        f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(18.0 * sc * (1.1 - 0.4 * t))}" '
        f'fill="{SOLAR_CREAM}" stroke="{SAFFRON}" stroke-width="{_fmt(2.5 * sc)}"/>'
    )
    # Upward-deflecting spark fan
    for k in range(12):
        ang = math.radians(-145.0 + k * 22.0 + 6.0 * _hash01(k, 877))
        d0 = (16.0 + (75.0 + 65.0 * _hash01(k, 881)) * e) * sc
        slen = (18.0 + 24.0 * _hash01(k, 883)) * sc
        x0 = _clamp(px + d0 * math.cos(ang), 14.0, w - 14.0)
        y0 = _clamp(py + d0 * math.sin(ang), 14.0, h - 14.0)
        x1 = _clamp(x0 - slen * math.cos(ang), 14.0, w - 14.0)
        y1 = _clamp(y0 - slen * math.sin(ang), 14.0, h - 14.0)
        col = SOLAR_CREAM if k % 3 == 0 else (GOLD_BRIGHT if k % 3 == 1 else EMBER_ORANGE)
        parts.append(
            f'<path d="M{_fmt(x0)} {_fmt(y0)} L{_fmt(x1)} {_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 11. NEW MOVESET 1: GADA OVERHEAD CLASH LOCK (TWO-WARRIOR DUEL)
# ---------------------------------------------------------------------------

def gada_overhead_clash_lock_frame(
    canon: str = "bhima",
    defender_canon: str = "duryodhana",
    weapon: str = "bhima_lohagada",
    phase: float = 0.52,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
    defender_weapon_variant: Optional[str] = "duryodhana_vajragada",
) -> str:
    """Render a two-warrior Gada-Yuddha overhead clash lock across side, 3/4, and front views.

    Phases (`0.0..1.0`):
      - `0.00-0.36`: Twin overhead charge with distinct Gadas raised high.
      - `0.36-0.46`: 2-frame warm-ink sakuga impact cut at overhead mace collision.
      - `0.46-0.78`: Overhead clash lock with concentric golden-vermilion shockwave rings,
        flying metallic sparks, and straining braced stances.
      - `0.78-1.00`: Braced stance recoil with bounded foot-skid dust (<= MAX_DUST_SCALE).
    """
    import crayon_human as ch

    u_id = _clean_uid(uid, "gocl")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)

    wspec_l = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)
    wspec_r = _resolve_weapon_spec(defender_weapon_variant, defender_canon, weapon_variant=defender_weapon_variant)

    ground_y = h * (0.80 if vw == "front" else 0.81)
    char_scale = (0.262 if vw == "front" else 0.256) * sc

    # Stage decomposition
    if p < 0.36:
        stage = "approach"
        t_st = _ease_in_quad(p / 0.36)
        in_ink_cut = False
        clash_u = 0.0
        recoil_u = 0.0
    elif p < 0.46:
        stage = "impact_cut"
        t_st = _clamp01((p - 0.36) / 0.10)
        in_ink_cut = True
        clash_u = 0.18 * t_st
        recoil_u = 0.0
    elif p < 0.78:
        stage = "clash_lock"
        t_st = _clamp01((p - 0.46) / 0.32)
        in_ink_cut = False
        clash_u = 0.18 + 0.62 * t_st
        recoil_u = 0.0
    else:
        stage = "recoil"
        t_st = _ease_out_cubic((p - 0.78) / 0.22)
        in_ink_cut = False
        clash_u = 0.80 + 0.20 * t_st
        recoil_u = t_st

    # Micro-tremor vibration during clash lock
    tremor_x = 0.0
    tremor_y = 0.0
    if stage in ("impact_cut", "clash_lock"):
        amp = (7.5 if in_ink_cut else 4.2) * sc
        tremor_x = amp * math.sin(p * 115.0)
        tremor_y = amp * 0.55 * math.cos(p * 140.0)

    # Fighter horizontal positions & clash point (generous cinematic duel spacing)
    sep_base = (348.0 if vw == "front" else (336.0 if vw == "three_quarter" else 340.0)) * sc
    if stage == "approach":
        sep = _lerp(sep_base * 1.42, sep_base, t_st)
        crouch_dy = _lerp(6.0 * sc, 24.0 * sc, t_st)
        body_sx, body_sy = _lerp(1.0, 1.05, t_st), _lerp(1.0, 0.95, t_st)
    elif stage in ("impact_cut", "clash_lock"):
        sep = sep_base - 8.0 * sc * math.sin(clash_u * math.pi)
        crouch_dy = 28.0 * sc
        body_sx, body_sy = 1.06, 0.93
    else:
        # Braced stance recoil separation
        sep = sep_base + 56.0 * sc * recoil_u
        crouch_dy = _lerp(28.0 * sc, 18.0 * sc, recoil_u)
        bounce = math.exp(-3.5 * recoil_u) * math.sin(recoil_u * math.pi * 2.0)
        body_sx, body_sy = 1.0 - 0.04 * bounce, 1.0 + 0.05 * bounce

    cx_l = w * 0.50 - sep * 0.5 + tremor_x
    cx_r = w * 0.50 + sep * 0.5 - tremor_x
    tq_depth_l = 10.0 * sc if vw == "three_quarter" else 0.0
    tq_depth_r = -10.0 * sc if vw == "three_quarter" else 0.0
    base_y_l = ground_y - 1150.0 * char_scale + crouch_dy + tq_depth_l + tremor_y
    base_y_r = ground_y - 1150.0 * char_scale + crouch_dy + tq_depth_r - tremor_y

    clash_x = w * 0.50 + tremor_x * 0.5
    clash_y = ground_y - (358.0 if vw == "front" else 348.0) * sc + tremor_y * 0.5

    # Build both fighters with braced Gada-Yuddha overhead clash stances & exact 2-hand shaft IK
    def _build_duelist(is_left: bool) -> Tuple[Any, float, float, float, float, float, float]:
        can = canon if is_left else defender_canon
        fc = 1 if is_left else -1
        f_vw = vw
        if stage == "approach":
            tilt = fc * _lerp(-14.0, 16.0, t_st)
            htilt = fc * _lerp(-6.0, 6.0, t_st)
            expr = "fierce"
        elif stage in ("impact_cut", "clash_lock"):
            tilt = fc * 18.0
            htilt = fc * 7.0
            expr = "shout"
        else:
            tilt = fc * _lerp(18.0, -8.0, recoil_u)
            htilt = fc * _lerp(7.0, -5.0, recoil_u)
            expr = "fierce"

        if f_vw == "front":
            # Both hands grip cleanly to the warrior's inner-upper side angled toward center clash
            tx_in = 540.0 + fc * (128.0 if stage != "recoil" else 112.0)
            ty_in = 765.0 if stage != "approach" else _lerp(790.0, 765.0, t_st)
            shaft_deg = (-54.0 if fc > 0 else -126.0) if stage != "approach" else (-115.0 if fc > 0 else -65.0)
            arms = _solve_two_hand_gada_arms("front", can, fc, tx_in, ty_in, shaft_deg, tilt, hand_sep=30.0)
            legs = {"L": {"thigh": 34, "shin": -16}, "R": {"thigh": 34, "shin": -16}}
        else:
            # Unified side & 3/4 2-bone IK so both hands lock collinearly onto each warrior's Gada handle
            if stage == "approach":
                tx_in = 540.0 + fc * _lerp(88.0, 168.0, t_st)
                ty_in = _lerp(735.0, 775.0, t_st)
                shaft_deg = (-118.0 if fc > 0 else -62.0)
            elif stage in ("impact_cut", "clash_lock"):
                tx_in = 540.0 + fc * 168.0
                ty_in = 775.0
                shaft_deg = -62.0 if fc > 0 else -118.0
            else:
                tx_in = 540.0 + fc * _lerp(168.0, 128.0, recoil_u)
                ty_in = _lerp(775.0, 745.0, recoil_u)
                shaft_deg = (-66.0 if fc > 0 else -114.0)
            arms = _solve_two_hand_gada_arms(f_vw, can, fc, tx_in, ty_in, shaft_deg, tilt, hand_sep=32.0)
            legs = {
                "L": {"thigh": -34 if fc > 0 else 36, "shin": -18},
                "R": {"thigh": 38 if fc > 0 else -34, "shin": -12},
            }

        fig = _build_mace_character(
            canon=can,
            uid=f"{u_id}_{'L' if is_left else 'R'}",
            view=f_vw,
            facing=fc,
            arms=arms,
            legs=legs,
            tilt=tilt,
            head_tilt=htilt,
            expression=expr,
            halo=(halo and is_left),
        )
        cx_u = cx_l if is_left else cx_r
        by_u = base_y_l if is_left else base_y_r
        fig.place(cx_u, by_u, scale=char_scale, flip=False)
        g0x, g0y, _ = _compute_hand_world_anchor(fig, 0)
        g1x, g1y, _ = _compute_hand_world_anchor(fig, 1)
        g0x_s, g0y_s = _apply_scale_about(g0x, g0y, cx_u, ground_y, body_sx, body_sy)
        g1x_s, g1y_s = _apply_scale_about(g1x, g1y, cx_u, ground_y, body_sx, body_sy)
        gx, gy = (g0x_s + g1x_s) * 0.5, (g0y_s + g1y_s) * 0.5
        return fig, gx, gy, g0x_s, g0y_s, g1x_s, g1y_s

    fig_l, grip_lx, grip_ly, gl0x, gl0y, gl1x, gl1y = _build_duelist(True)
    fig_r, grip_rx, grip_ry, gr0x, gr0y, gr1x, gr1y = _build_duelist(False)

    # Compute exact mace head endpoints so the two distinct Gadas collide cleanly overhead!
    if stage == "approach":
        head_lx = _lerp(grip_lx - 96.0 * sc, clash_x - 24.0 * sc, t_st)
        head_ly = _lerp(max(52.0 * sc, grip_ly - 132.0 * sc), clash_y, t_st)
        head_rx = _lerp(grip_rx + 96.0 * sc, clash_x + 24.0 * sc, t_st)
        head_ry = _lerp(max(52.0 * sc, grip_ry - 132.0 * sc), clash_y, t_st)
    elif stage in ("impact_cut", "clash_lock"):
        # Distinct mace heads visibly locked on either side of the incandescent overhead clash point
        head_lx = clash_x - 30.0 * sc
        head_ly = clash_y + 3.0 * sc
        head_rx = clash_x + 30.0 * sc
        head_ry = clash_y - 3.0 * sc
    else:
        # Recoil push-back separation
        head_lx = _lerp(clash_x - 22.0 * sc, clash_x - 84.0 * sc, recoil_u)
        head_ly = _lerp(clash_y + 4.0 * sc, clash_y - 24.0 * sc, recoil_u)
        head_rx = _lerp(clash_x + 22.0 * sc, clash_x + 84.0 * sc, recoil_u)
        head_ry = _lerp(clash_y - 4.0 * sc, clash_y - 24.0 * sc, recoil_u)

    layers: List[str] = []
    layers.append(_arena_backdrop_svg(w, h, bg, ground_y, clash_x, clash_y, u_id, drama=0.82 if stage != "approach" else 0.42))

    # Optional 2-frame warm-ink impact cut backdrop right behind the colliding warriors!
    if in_ink_cut:
        frame_idx = 0 if (p < 0.41) else 1
        layers.append(_warm_ink_impact_cut_svg(clash_x, clash_y, w, h, sc, u_id, frame_idx=frame_idx))

    # Ground contact shadows
    for cx_u in (cx_l, cx_r):
        layers.append(
            f'<ellipse cx="{_fmt(cx_u)}" cy="{_fmt(ground_y + 4 * sc)}" '
            f'rx="{_fmt(84.0 * sc * body_sx)}" ry="{_fmt(14.0 * sc)}" fill="{SHADOW_UMBER}" opacity="0.34"/>'
        )

    # Bounded braced-stance foot dust during clash lock & recoil (<= MAX_DUST_SCALE)
    if stage in ("clash_lock", "recoil"):
        du = _clamp01((p - 0.46) / 0.54)
        layers.append(_bounded_foot_dust_svg(cx_l - 42.0 * sc, ground_y + 2.0 * sc, du, sc, w, h, f"{u_id}_dl", direction=-1.0, dust_scale=0.58))
        layers.append(_bounded_foot_dust_svg(cx_r + 42.0 * sc, ground_y + 2.0 * sc, du, sc, w, h, f"{u_id}_dr", direction=1.0, dust_scale=0.58))

    # Render both warriors (in 3/4, right/background warrior slightly behind left/foreground)
    tf_l = _body_squash_transform(cx_l, ground_y, body_sx, body_sy)
    tf_r = _body_squash_transform(cx_r, ground_y, body_sx, body_sy)
    layers.append(f'<g id="{u_id}_defender" transform="{tf_r}">\n{_strip_crayon_defs(fig_r.svg())}\n</g>')
    layers.append(f'<g id="{u_id}_attacker" transform="{tf_l}">\n{_strip_crayon_defs(fig_l.svg())}\n</g>')

    # Approach centrifugal smears leading into the overhead collision
    if stage == "approach" and t_st > 0.22:
        sm_a = math.sin(t_st * math.pi)
        layers.append(
            _centrifugal_mace_smear_svg(
                grip_lx, grip_ly, head_lx, head_ly, 165.0 * sc, 155.0 * sc,
                -152.0, -52.0, sm_a * 0.85, wspec_l, sc, w, h, f"{u_id}_sml",
            )
        )
        layers.append(
            _centrifugal_mace_smear_svg(
                grip_rx, grip_ry, head_rx, head_ry, 165.0 * sc, 155.0 * sc,
                -28.0, -128.0, sm_a * 0.85, wspec_r, sc, w, h, f"{u_id}_smr",
            )
        )

    # Distinct hand-locked Gadas for left & right warriors
    head_sq = (1.12, 0.88) if in_ink_cut else (1.0, 1.0)
    layers.append(
        _render_gada_svg(
            grip_lx, grip_ly, head_lx, head_ly, wspec_l, f"{u_id}_gl",
            scale=sc * 0.96, foreshorten=1.08 if vw == "front" else 1.04,
            glow_intensity=0.88 if stage != "approach" else 0.42, head_squash=head_sq,
        )
    )
    layers.append(
        _render_gada_svg(
            grip_rx, grip_ry, head_rx, head_ry, wspec_r, f"{u_id}_gr",
            scale=sc * 0.96, foreshorten=1.08 if vw == "front" else 1.04,
            glow_intensity=0.88 if stage != "approach" else 0.42, head_squash=head_sq,
        )
    )
    layers.append(_render_dual_hand_wraps(gl0x, gl0y, gl1x, gl1y, head_lx, head_ly, sc * 0.94, f"{u_id}_cl", fig_l, canon))
    layers.append(_render_dual_hand_wraps(gr0x, gr0y, gr1x, gr1y, head_rx, head_ry, sc * 0.94, f"{u_id}_cr", fig_r, defender_canon))

    # Concentric golden-vermilion shockwave rings & flying sparks right on top of the clash lock!
    if stage in ("impact_cut", "clash_lock", "recoil"):
        layers.append(
            _clash_shockwave_and_sparks_svg(
                clash_x, clash_y, clash_u, sc, w, h, u_id,
                intensity=1.0 if stage != "recoil" else (1.0 - 0.55 * recoil_u),
            )
        )

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 12. NEW MOVESET 2: GADA WHIRLWIND UPPERCUT (LOW COIL -> RISING ARC SMEAR)
# ---------------------------------------------------------------------------

def gada_whirlwind_uppercut_frame(
    canon: str = "bhima",
    weapon: str = "bhima_lohagada",
    phase: float = 0.48,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
) -> str:
    """Render a low coiled Gada-Yuddha stance sweeping into a rising upward mace uppercut.

    Features a tapered golden-terracotta arc smear locked to the rising mace head and
    bounded foot dust strictly capped by `MAX_DUST_SCALE = 0.65`.
    """
    import crayon_human as ch

    u_id = _clean_uid(uid, "gwu")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)
    wspec = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)

    ground_y = h * 0.805
    char_scale = (0.280 if vw == "front" else 0.274) * sc
    imp = _compute_impact_dynamics(p, hit_start=0.56, hit_end=0.66)

    if p < 0.32:
        stage = "low_coil"
        t_st = _smoothstep(p / 0.32)
        up_u = 0.0
        body_sx = _lerp(1.00, 1.07, t_st)
        body_sy = _lerp(1.00, 0.91, t_st)
        crouch_dy = _lerp(12.0 * sc, 42.0 * sc, t_st)
        lift_y = 0.0
    elif p < 0.56:
        stage = "uppercut_sweep"
        t_st = _smoothstep((p - 0.32) / 0.24)
        up_u = t_st
        stretch = math.sin(t_st * math.pi)
        body_sx = 1.0 - 0.045 * stretch
        body_sy = 1.0 + 0.065 * stretch
        crouch_dy = _lerp(42.0 * sc, 4.0 * sc, t_st)
        lift_y = 22.0 * sc * (t_st ** 1.4)
    else:
        stage = "apex_follow"
        t_st = _smoothstep((p - 0.56) / 0.44)
        up_u = 1.0
        body_sx = imp["squash_x"]
        body_sy = imp["squash_y"]
        crouch_dy = _lerp(4.0 * sc, 14.0 * sc, t_st)
        lift_y = _lerp(22.0 * sc, 0.0, t_st)

    recoil_ang = imp["bounce"] * 10.0 if stage == "apex_follow" else 0.0
    cx = w * (0.50 if vw == "front" else (0.41 if vw == "three_quarter" else 0.39)) + _lerp(-24.0 * sc, 42.0 * sc, up_u)
    base_y = ground_y - 1150.0 * char_scale + crouch_dy - lift_y

    # Unified two-hand shaft-locked IK for low coil -> rising uppercut -> high guard apex
    if vw == "front":
        tilt = _lerp(12.0, -10.0, up_u) + imp["bounce"] * 4.0
        head_tilt = _lerp(8.0, -6.0, up_u)
        ang_pre = _lerp(138.0, -48.0, up_u) + recoil_ang
        if stage == "low_coil":
            grip_tx = _lerp(505.0, 472.0, t_st)
            grip_ty = _lerp(1165.0, 1210.0, t_st)
        else:
            grip_tx = _lerp(472.0, 668.0, up_u)
            grip_ty = _lerp(1210.0, 748.0, up_u)
        arms = _solve_two_hand_gada_arms("front", canon, 1, grip_tx, grip_ty, ang_pre, tilt, hand_sep=32.0)
        legs = {
            "L": {"thigh": _lerp(36, 22, up_u), "shin": _lerp(-18, -8, up_u)},
            "R": {"thigh": _lerp(36, 24, up_u), "shin": _lerp(-18, -8, up_u)},
        }
    else:
        tilt = _lerp(22.0, -14.0, up_u) + imp["bounce"] * 5.0
        head_tilt = _lerp(8.0, -7.0, up_u)
        ang_pre = _lerp(126.0, -46.0, up_u) + recoil_ang
        if stage == "low_coil":
            grip_tx = _lerp(618.0, 586.0, t_st)
            grip_ty = _lerp(1175.0, 1218.0, t_st)
        else:
            grip_tx = _lerp(586.0, 720.0, up_u)
            grip_ty = _lerp(1218.0, 756.0, up_u)
        arms = _solve_two_hand_gada_arms(vw, canon, 1, grip_tx, grip_ty, ang_pre, tilt, hand_sep=34.0)
        legs = {
            "L": {"thigh": _lerp(-36, -24, up_u), "shin": -18},
            "R": {"thigh": _lerp(40, 28, up_u), "shin": -10},
        }

    fig = _build_mace_character(
        canon=canon,
        uid=f"{u_id}_ch",
        view=vw,
        facing=1,
        arms=arms,
        legs=legs,
        tilt=tilt,
        head_tilt=head_tilt,
        expression="fierce" if stage == "low_coil" else "shout",
        halo=halo,
    )
    fig.place(cx, base_y, scale=char_scale, flip=False)

    g0x, g0y, _ = _compute_hand_world_anchor(fig, 0)
    g1x, g1y, _ = _compute_hand_world_anchor(fig, 1)
    piv_y = ground_y - lift_y
    grip_x, grip_y = _apply_scale_about((g0x + g1x) * 0.5, (g0y + g1y) * 0.5, cx, piv_y, body_sx, body_sy)

    # Sweeping low-to-high upward uppercut arc (+126 deg low coil -> -46 deg high guard apex!)
    shaft_L = 186.0 * sc
    if vw == "front":
        ang_deg = _lerp(138.0, -48.0, up_u) + recoil_ang
        rx_s, ry_s = shaft_L * 0.94, shaft_L * 0.98
        foreshort = 1.04 + 0.30 * math.sin(up_u * math.pi)
    else:
        ang_deg = _lerp(126.0, -46.0, up_u) + recoil_ang
        rx_s, ry_s = shaft_L * 1.04, shaft_L * 0.94
        foreshort = 1.08 + 0.10 * math.sin(up_u * math.pi)

    ang_rad = math.radians(ang_deg)
    head_x, head_y = _enforce_gada_bounds_and_shaft(
        grip_x, grip_y,
        grip_x + rx_s * math.cos(ang_rad),
        min(ground_y - 12.0 * sc, grip_y + ry_s * math.sin(ang_rad)),
        w, h, sc, min_shaft=132.0, top_margin=82.0,
    )

    layers: List[str] = []
    layers.append(_arena_backdrop_svg(w, h, bg, ground_y, head_x, head_y, u_id, drama=0.68 if stage != "low_coil" else 0.30))

    # Contact ground shadow
    sh_f = _clamp(1.0 - lift_y / (120.0 * sc), 0.72, 1.0)
    layers.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ground_y + 4 * sc)}" '
        f'rx="{_fmt(92.0 * sc * sh_f * body_sx)}" ry="{_fmt(15.0 * sc * sh_f)}" '
        f'fill="{SHADOW_UMBER}" opacity="0.35"/>'
    )

    # Low-coil gathering wind rings
    if stage == "low_coil":
        layers.append(_gathering_momentum_rings_svg(head_x, head_y, t_st, wspec, sc * 0.84, u_id, w=w, h=h))

    # Bounded foot dust strictly capped by MAX_DUST_SCALE = 0.65
    if p > 0.24:
        du = _clamp01((p - 0.24) / 0.68)
        layers.append(
            _bounded_foot_dust_svg(
                cx - 38.0 * sc, ground_y + 2.0 * sc, du, sc, w, h, f"{u_id}_foot",
                direction=-1.0, dust_scale=MAX_DUST_SCALE,
            )
        )

    # Character layer
    tf_c = _body_squash_transform(cx, piv_y, body_sx, body_sy)
    layers.append(f'<g id="{u_id}_character" transform="{tf_c}">\n{_strip_crayon_defs(fig.svg())}\n</g>')

    # Tapered golden-terracotta upward uppercut arc smear locked directly to rising mace head!
    if stage in ("uppercut_sweep", "apex_follow"):
        sm_a = math.sin(_clamp01((p - 0.30) / 0.56) * math.pi)
        if sm_a > 0.05:
            trail_span = _lerp(68.0, 142.0, up_u)
            up_wspec = dict(wspec)
            up_wspec["smear_outer"] = TERRACOTTA
            up_wspec["smear_mid"] = SAFFRON
            up_wspec["smear_core"] = CREAM_GLOW
            layers.append(
                _centrifugal_mace_smear_svg(
                    piv_x=grip_x, piv_y=grip_y, head_x=head_x, head_y=head_y,
                    rx=rx_s, ry=ry_s,
                    ang_start_deg=ang_deg + trail_span, ang_end_deg=ang_deg,
                    intensity=sm_a, wspec=up_wspec, sc=sc, w=w, h=h, uid=f"{u_id}_up",
                )
            )

    # Apex hit-stop starburst & rising golden sparks
    if imp["in_hitstop"]:
        layers.append(_hitstop_impact_flash_svg(head_x, head_y, imp["hit_u"], wspec, sc * 0.82, w, h, u_id, view=vw))

    # Hand-locked distinct Gada
    head_sq = (1.11, 0.90) if imp["in_hitstop"] else (1.0, 1.0)
    layers.append(
        _render_gada_svg(
            grip_x, grip_y, head_x, head_y, wspec, u_id,
            scale=sc, foreshorten=foreshort,
            glow_intensity=0.88 if imp["in_hitstop"] else (0.70 if stage == "uppercut_sweep" else 0.32),
            head_squash=head_sq,
        )
    )
    g0x_s, g0y_s = _apply_scale_about(g0x, g0y, cx, piv_y, body_sx, body_sy)
    g1x_s, g1y_s = _apply_scale_about(g1x, g1y, cx, piv_y, body_sx, body_sy)
    layers.append(_render_dual_hand_wraps(g0x_s, g0y_s, g1x_s, g1y_s, head_x, head_y, sc, u_id, fig, canon))

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 13. NEW MOVESET 3: GADA DEFLECT AND COUNTER (DIAGONAL PARRY -> RIB STRIKE)
# ---------------------------------------------------------------------------

def gada_deflect_and_counter_frame(
    canon: str = "bhima",
    defender_canon: str = "duryodhana",
    weapon: str = "bhima_lohagada",
    phase: float = 0.62,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
    defender_weapon_variant: Optional[str] = "asura_kantaka_gada",
) -> str:
    """Render a defensive diagonal mace shaft parry bursting into an explosive horizontal rib-strike counter.

    Phases (`0.0..1.0`):
      - `0.00-0.28`: Opponent swings in while hero braces into a diagonal shaft parry guard.
      - `0.28-0.46`: Diagonal shaft parry spark burst deflecting the opponent's mace upward.
      - `0.46-0.72`: Explosive horizontal rib-strike counter with golden-vermilion smear & 2-frame warm-ink flash.
      - `0.72-1.00`: Opponent staggered recoil with bounded foot-skid dust (<= MAX_DUST_SCALE).
    """
    import crayon_human as ch

    u_id = _clean_uid(uid, "gdc")
    p = _clamp01(phase)
    vw = _norm_view(view)
    w = _safe_dim(width, 1280)
    h = _safe_dim(height, 720)
    sc = min(w / 1280.0, h / 720.0)

    wspec_h = _resolve_weapon_spec(weapon, canon, weapon_variant=weapon_variant)
    wspec_e = _resolve_weapon_spec(defender_weapon_variant, defender_canon, weapon_variant=defender_weapon_variant)

    ground_y = h * (0.80 if vw == "front" else 0.81)
    char_scale = (0.262 if vw == "front" else 0.256) * sc

    if p < 0.28:
        stage = "incoming"
        t_st = _smoothstep(p / 0.28)
        in_ink_cut = False
    elif p < 0.46:
        stage = "parry"
        t_st = _clamp01((p - 0.28) / 0.18)
        in_ink_cut = False
    elif p < 0.72:
        stage = "counter"
        t_st = _ease_in_quad((p - 0.46) / 0.26)
        in_ink_cut = (0.57 <= p <= 0.63)
    else:
        stage = "recoil"
        t_st = _ease_out_cubic((p - 0.72) / 0.28)
        in_ink_cut = False

    # Hero (left) & Rival (right) horizontal positions
    base_sep = (318.0 if vw == "front" else 296.0) * sc
    if stage == "incoming":
        cx_h = w * 0.50 - base_sep * 0.52
        cx_e = w * 0.50 + _lerp(base_sep * 0.68, base_sep * 0.48, t_st)
        h_sx, h_sy = 1.04, 0.96
        e_sx, e_sy = 1.02, 0.98
    elif stage == "parry":
        cx_h = w * 0.50 - base_sep * 0.52 - 8.0 * sc * math.sin(t_st * math.pi)
        cx_e = w * 0.50 + base_sep * 0.46
        h_sx, h_sy = 1.06, 0.94
        e_sx, e_sy = 1.04, 0.96
    elif stage == "counter":
        # Hero surges forward into explosive rib-strike counter
        cx_h = w * 0.50 - _lerp(base_sep * 0.52, base_sep * 0.34, t_st)
        cx_e = w * 0.50 + _lerp(base_sep * 0.46, base_sep * 0.56, max(0.0, (t_st - 0.45) / 0.55))
        h_sx, h_sy = 1.05, 0.95
        e_sx, e_sy = (0.92, 1.08) if in_ink_cut else (1.03, 0.97)
    else:
        cx_h = w * 0.50 - base_sep * 0.36
        cx_e = w * 0.50 + _lerp(base_sep * 0.56, base_sep * 0.92, t_st)
        h_sx, h_sy = 1.02, 0.98
        e_sx, e_sy = _lerp(0.94, 1.02, t_st), _lerp(1.06, 0.98, t_st)

    tq_h = 10.0 * sc if vw == "three_quarter" else 0.0
    tq_e = -10.0 * sc if vw == "three_quarter" else 0.0
    by_h = ground_y - 1150.0 * char_scale + 22.0 * sc + tq_h
    by_e = ground_y - 1150.0 * char_scale + (18.0 if stage != "recoil" else 14.0) * sc + tq_e

    # Hero posture (diagonal parry -> explosive horizontal rib-strike counter) with exact 2-hand IK
    if stage in ("incoming", "parry"):
        h_tilt = -12.0 if stage == "incoming" else -15.0
        h_htilt = -4.0
        h_expr = "fierce"
        h_ang_pre = -52.0 if stage == "incoming" else _lerp(-52.0, -38.0, t_st)
        h_tx = 625.0 if vw == "front" else 705.0
        h_ty = 940.0 if vw == "front" else 925.0
        h_arms = _solve_two_hand_gada_arms(vw, canon, 1, h_tx, h_ty, h_ang_pre, h_tilt, hand_sep=32.0)
        h_legs = ({"L": {"thigh": 34, "shin": -16}, "R": {"thigh": 32, "shin": -14}}
                  if vw == "front" else {"L": {"thigh": -34, "shin": -18}, "R": {"thigh": 36, "shin": -10}})
    else:
        c_u = t_st if stage == "counter" else 1.0
        h_tilt = _lerp(-15.0, 22.0, c_u)
        h_htilt = _lerp(-4.0, 6.0, c_u)
        h_expr = "shout" if stage == "counter" else "fierce"
        h_ang_pre = _lerp(-38.0, 4.0, c_u)
        h_tx = _lerp(625.0, 650.0, c_u) if vw == "front" else _lerp(705.0, 742.0, c_u)
        h_ty = _lerp(940.0, 1085.0, c_u) if vw == "front" else _lerp(925.0, 1072.0, c_u)
        h_arms = _solve_two_hand_gada_arms(vw, canon, 1, h_tx, h_ty, h_ang_pre, h_tilt, hand_sep=32.0)
        h_legs = ({"L": {"thigh": 36, "shin": -16}, "R": {"thigh": 36, "shin": -16}}
                  if vw == "front" else {"L": {"thigh": -36, "shin": -18}, "R": {"thigh": 42, "shin": -12}})

    # Opponent posture (incoming overhead blow -> deflected open -> staggered rib-strike recoil) with 2-hand IK
    if stage == "incoming":
        e_tilt = _lerp(10.0, -18.0, t_st)
        e_htilt = -6.0
        e_expr = "shout"
        e_tx = 448.0 if vw == "front" else 390.0
        e_ty = 870.0 if vw == "front" else 885.0
        e_ang_pre = -128.0
    elif stage == "parry":
        e_tilt = _lerp(-18.0, 10.0, t_st)
        e_htilt = 4.0
        e_expr = "shock"
        e_tx = _lerp(448.0, 610.0, t_st) if vw == "front" else _lerp(390.0, 488.0, t_st)
        e_ty = _lerp(870.0, 765.0, t_st) if vw == "front" else _lerp(885.0, 755.0, t_st)
        e_ang_pre = _lerp(-128.0, -68.0, t_st)
    elif stage == "counter":
        hit_react = max(0.0, (t_st - 0.45) / 0.55)
        e_tilt = _lerp(10.0, 22.0, hit_react)
        e_htilt = _lerp(4.0, 12.0, hit_react)
        e_expr = "shock"
        e_tx = 618.0 if vw == "front" else 496.0
        e_ty = 762.0 if vw == "front" else 752.0
        e_ang_pre = -64.0
    else:
        e_tilt = _lerp(22.0, 15.0, t_st)
        e_htilt = _lerp(12.0, 7.0, t_st)
        e_expr = "shock" if t_st < 0.6 else "angry"
        e_tx = 620.0 if vw == "front" else 492.0
        e_ty = 772.0 if vw == "front" else 766.0
        e_ang_pre = -62.0
    e_arms = _solve_two_hand_gada_arms(vw, defender_canon, -1, e_tx, e_ty, e_ang_pre, e_tilt, hand_sep=32.0)

    e_legs = ({"L": {"thigh": 30, "shin": -14}, "R": {"thigh": 30, "shin": -14}}
              if vw == "front" else {"L": {"thigh": 34, "shin": -14}, "R": {"thigh": -32, "shin": -18}})

    fig_h = _build_mace_character(canon, f"{u_id}_H", vw, 1, h_arms, h_legs, h_tilt, h_htilt, h_expr, halo)
    fig_e = _build_mace_character(defender_canon, f"{u_id}_E", vw, -1, e_arms, e_legs, e_tilt, e_htilt, e_expr, False)
    fig_h.place(cx_h, by_h, scale=char_scale, flip=False)
    fig_e.place(cx_e, by_e, scale=char_scale, flip=False)

    gh0x, gh0y, _ = _compute_hand_world_anchor(fig_h, 0)
    gh1x, gh1y, _ = _compute_hand_world_anchor(fig_h, 1)
    grip_hx, grip_hy = _apply_scale_about((gh0x + gh1x) * 0.5, (gh0y + gh1y) * 0.5, cx_h, ground_y, h_sx, h_sy)

    ge0x, ge0y, _ = _compute_hand_world_anchor(fig_e, 0)
    ge1x, ge1y, _ = _compute_hand_world_anchor(fig_e, 1)
    grip_ex, grip_ey = _apply_scale_about((ge0x + ge1x) * 0.5, (ge0y + ge1y) * 0.5, cx_e, ground_y, e_sx, e_sy)

    # Hero mace geometry: diagonal parry guard (-52 deg) -> explosive horizontal rib-strike (0 deg)!
    shaft_L = 178.0 * sc
    if stage in ("incoming", "parry"):
        h_ang = math.radians(-52.0 if stage == "incoming" else _lerp(-52.0, -38.0, t_st))
        head_hx = grip_hx + shaft_L * math.cos(h_ang)
        head_hy = max(56.0 * sc, grip_hy + shaft_L * math.sin(h_ang))
    elif stage == "counter":
        # Explosive horizontal rib-strike sweeping straight into opponent's midsection!
        rib_x = cx_e - 28.0 * sc
        rib_y = ground_y - 164.0 * sc
        head_hx = _lerp(grip_hx + 84.0 * sc, rib_x, t_st)
        head_hy = _lerp(grip_hy - 122.0 * sc, rib_y, t_st)
    else:
        head_hx = grip_hx + shaft_L * 0.96
        head_hy = ground_y - 160.0 * sc

    # Parry contact point along the hero's diagonal shaft
    parry_x = _lerp(grip_hx, head_hx, 0.58)
    parry_y = _lerp(grip_hy, head_hy, 0.58)

    # Opponent mace geometry: strikes hero's diagonal shaft, then gets deflected high and open!
    if stage == "incoming":
        head_ex = _lerp(grip_ex - 40.0 * sc, parry_x + 16.0 * sc, t_st)
        head_ey = _lerp(max(54.0 * sc, grip_ey - 135.0 * sc), parry_y - 10.0 * sc, t_st)
    elif stage == "parry":
        # Deflected sharply upward off the diagonal shaft!
        head_ex = _lerp(parry_x + 16.0 * sc, grip_ex + 54.0 * sc, t_st)
        head_ey = _lerp(parry_y - 10.0 * sc, max(54.0 * sc, grip_ey - 148.0 * sc), t_st)
    else:
        head_ex, head_ey = _enforce_gada_bounds_and_shaft(
            grip_ex, grip_ey, grip_ex + 74.0 * sc, grip_ey - 136.0 * sc,
            w, h, sc, min_shaft=126.0, top_margin=78.0,
        )

    layers: List[str] = []
    focus_x = head_hx if stage in ("counter", "recoil") else parry_x
    focus_y = head_hy if stage in ("counter", "recoil") else parry_y
    layers.append(_arena_backdrop_svg(w, h, bg, ground_y, focus_x, focus_y, u_id, drama=0.78 if stage in ("parry", "counter") else 0.42))

    # 2-frame warm-ink impact cut right on rib-strike contact!
    if in_ink_cut:
        f_idx = 0 if (p < 0.60) else 1
        layers.append(_warm_ink_impact_cut_svg(head_hx, head_hy, w, h, sc, u_id, frame_idx=f_idx))

    # Ground shadows
    for cx_u in (cx_h, cx_e):
        layers.append(
            f'<ellipse cx="{_fmt(cx_u)}" cy="{_fmt(ground_y + 4 * sc)}" '
            f'rx="{_fmt(84.0 * sc)}" ry="{_fmt(14.0 * sc)}" fill="{SHADOW_UMBER}" opacity="0.35"/>'
        )

    # Bounded foot-skid dust during parry brace & opponent recoil (<= MAX_DUST_SCALE)
    if stage == "parry":
        layers.append(_bounded_foot_dust_svg(cx_h - 34.0 * sc, ground_y + 2.0 * sc, t_st, sc, w, h, f"{u_id}_pd", direction=-1.0, dust_scale=0.52))
    elif stage == "recoil":
        layers.append(_bounded_foot_dust_svg(cx_e + 36.0 * sc, ground_y + 2.0 * sc, t_st, sc, w, h, f"{u_id}_rd", direction=1.0, dust_scale=0.62))

    # Characters
    tf_h = _body_squash_transform(cx_h, ground_y, h_sx, h_sy)
    tf_e = _body_squash_transform(cx_e, ground_y, e_sx, e_sy)
    layers.append(f'<g id="{u_id}_rival" transform="{tf_e}">\n{_strip_crayon_defs(fig_e.svg())}\n</g>')
    layers.append(f'<g id="{u_id}_hero" transform="{tf_h}">\n{_strip_crayon_defs(fig_h.svg())}\n</g>')

    # Explosive horizontal rib-strike counter smear!
    if stage == "counter" and t_st > 0.12:
        sm_a = math.sin(t_st * math.pi) ** 0.7
        rib_ang = math.degrees(math.atan2(head_hy - grip_hy, head_hx - grip_hx))
        layers.append(
            _centrifugal_mace_smear_svg(
                grip_hx, grip_hy, head_hx, head_hy, shaft_L * 1.06, shaft_L * 0.42,
                rib_ang - 112.0, rib_ang, max(0.35, sm_a), wspec_h, sc, w, h, f"{u_id}_csm",
            )
        )

    # Distinct Gadas
    layers.append(
        _render_gada_svg(
            grip_ex, grip_ey, head_ex, head_ey, wspec_e, f"{u_id}_ge",
            scale=sc * 0.96, foreshorten=1.06, glow_intensity=0.52 if stage in ("incoming", "parry") else 0.22,
        )
    )
    layers.append(
        _render_gada_svg(
            grip_hx, grip_hy, head_hx, head_hy, wspec_h, f"{u_id}_gh",
            scale=sc * 0.98, foreshorten=1.10 if stage == "counter" else 1.04,
            glow_intensity=0.92 if stage == "counter" else 0.56,
            head_squash=(1.13, 0.88) if in_ink_cut else (1.0, 1.0),
        )
    )
    gh0x_s, gh0y_s = _apply_scale_about(gh0x, gh0y, cx_h, ground_y, h_sx, h_sy)
    gh1x_s, gh1y_s = _apply_scale_about(gh1x, gh1y, cx_h, ground_y, h_sx, h_sy)
    ge0x_s, ge0y_s = _apply_scale_about(ge0x, ge0y, cx_e, ground_y, e_sx, e_sy)
    ge1x_s, ge1y_s = _apply_scale_about(ge1x, ge1y, cx_e, ground_y, e_sx, e_sy)
    layers.append(_render_dual_hand_wraps(gh0x_s, gh0y_s, gh1x_s, gh1y_s, head_hx, head_hy, sc * 0.94, f"{u_id}_ch_cap", fig_h, canon))
    layers.append(_render_dual_hand_wraps(ge0x_s, ge0y_s, ge1x_s, ge1y_s, head_ex, head_ey, sc * 0.94, f"{u_id}_ce_cap", fig_e, defender_canon))

    # Parry deflection spark fan OR rib-strike counter shockwave burst
    if stage == "parry":
        layers.append(_parry_deflection_burst_svg(parry_x, parry_y, t_st, sc, w, h, u_id))
    elif stage == "counter" and t_st > 0.42:
        cu = _clamp01((t_st - 0.42) / 0.58)
        layers.append(_clash_shockwave_and_sparks_svg(head_hx, head_hy, cu, sc * 0.92, w, h, f"{u_id}_rib", intensity=1.0))

    return _wrap_svg_doc(w, h, layers, u_id)


# ---------------------------------------------------------------------------
# 14. UNIFIED DISPATCHER
# ---------------------------------------------------------------------------

def mace_seismic_frame(
    effect: str = "mace_ground_shatter",
    canon: str = "hanuman",
    weapon: Optional[str] = None,
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon_variant: Optional[str] = None,
    defender_canon: str = "duryodhana",
    defender_weapon_variant: Optional[str] = None,
) -> str:
    """Unified dispatcher for all mace seismic & Gada-Yuddha duel combat animations."""
    key = str(effect or "mace_ground_shatter").strip().lower().replace("-", "_").replace(" ", "_")
    wep = weapon_variant or weapon or _WEAPON_ALIASES.get(str(canon or "hanuman").strip().lower(), "hanuman_gada")
    if key in ("gada_overhead_clash_lock", "overhead_clash_lock", "clash_lock", "gada_clash"):
        def_wep = defender_weapon_variant or _WEAPON_ALIASES.get(str(defender_canon or "duryodhana").strip().lower(), "duryodhana_vajragada")
        return gada_overhead_clash_lock_frame(
            canon=canon, defender_canon=defender_canon, weapon=wep, phase=phase, view=view,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
            weapon_variant=weapon_variant, defender_weapon_variant=def_wep,
        )
    if key in ("gada_whirlwind_uppercut", "whirlwind_uppercut", "uppercut"):
        return gada_whirlwind_uppercut_frame(
            canon=canon, weapon=wep, phase=phase, view=view,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
            weapon_variant=weapon_variant,
        )
    if key in ("gada_deflect_and_counter", "deflect_and_counter", "parry_counter", "deflect_counter"):
        def_wep = defender_weapon_variant or _WEAPON_ALIASES.get(str(defender_canon or "duryodhana").strip().lower(), "asura_kantaka_gada")
        return gada_deflect_and_counter_frame(
            canon=canon, defender_canon=defender_canon, weapon=wep, phase=phase, view=view,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
            weapon_variant=weapon_variant, defender_weapon_variant=def_wep,
        )
    if key in ("mace_heavy_swing", "heavy_swing", "swing"):
        return mace_heavy_swing_frame(
            canon=canon, weapon=wep, phase=phase, view=view,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
            weapon_variant=weapon_variant,
        )
    if key in ("mace_whirl_crater", "whirl_crater", "lotus_slam", "whirl"):
        return mace_whirl_crater_frame(
            canon=canon, weapon=wep, phase=phase, view=view,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
            weapon_variant=weapon_variant,
        )
    return mace_ground_shatter_frame(
        canon=canon, weapon=wep, phase=phase, view=view,
        width=width, height=height, bg=bg, halo=halo, uid=uid,
        weapon_variant=weapon_variant,
    )
