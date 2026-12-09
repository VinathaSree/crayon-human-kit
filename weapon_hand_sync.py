#!/usr/bin/env python3
"""weapon_hand_sync.py — Universal Multi-Arm & Two-Hand Weapon Hand-Sync, Palm-Locked 14 v98 Bows/Gadas & Agent Ergonomics Engine (Kit v99.0.0).

Provides canonical Hindu mythology weapon return policies (`auto_return`,
`hand_locked`, `one_way`), exact forward-kinematic (FK) & 2-bone analytic IK
hand-anchor synchronization against `crayon_human.Figure` across all 3 views
(`side`, `3/4`, `front`), and a complete synchronized throw/impact/return-or-dissolve
renderer (`weapon_throw_and_return_frame`).

Return-Policy Taxonomy (`WEAPON_RETURN_POLICY`):
  1. `auto_return` (`return_to_hand=True`):
       sudarshana_chakra, kala_chakra, vajra_chakra, vel, vajra,
       trishula_astra, nagapasha_recall
       -> Launches cleanly from exact FK wrist/palm coordinates, strikes target,
          and boomerangs back into the caster's catching hand with a warm-gold
          catch flash.
  2. `hand_locked` (`return_to_hand="hand_locked"`):
       kaumodaki, hanuman_gada, bhima_gada, duryodhana_gada,
       khadga, nandaka, chandrahasa, asi, talwar, khanda,
       parashu, gandiva, vijaya, sharanga, kodanda, pinaka, trishula
       -> Rigidly synced to the character's FK hand grip (`compute_synced_hand_anchor`)
          so melee weapons and bows never float or detach from the palm.
  3. `one_way` (`return_to_hand=False`):
       arrow, brahmastra_arrow, vasavi_shakti, nagapasha_bind
       -> Launches from hand/bowstring and embeds, binds, or dissolves cleanly
          at impact without returning while the caster lowers an empty hand.

Public API:
  - `WEAPON_RETURN_POLICY`
  - `USAGE_NOTES`
  - `get_weapon_return_policy(weapon: str) -> dict`
  - `compute_synced_hand_anchor(canon: str, view: str = "side", facing: int = 1,
        hand: str = "right", phase: float = 0.5, action: str = "throw", ...) -> dict`
  - `solve_arm_ik_world(...) -> dict`
  - `apply_fk_arm_pose(...) -> dict`
  - `weapon_throw_and_return_frame(weapon="sudarshana_chakra", canon="vishnu",
        target_canon="mahisha", phase=0.5, view="side", width=1280, height=720,
        bg="#f4ead6", halo=False, uid=None) -> str`

Palette Hygiene:
  100% warm grainy Shin-chan crayon palette (`#2a1f45` warm indigo ink,
  `#f4ead6` parchment, `#e0b44a` temple gold, `#e8a13a` saffron, `#c94236`
  vermilion, `#fffaf0` warm cream). Zero pure black, zero pure white,
  zero neon RGB, zero cold cyan (175-205 deg S > 0.55).
"""

from __future__ import annotations

import copy
import difflib
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

__version__ = "99.0.0"
KIT_VERSION = "99.0.0"

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE (palette_audit --strict --strict-fx SAFE)
# ---------------------------------------------------------------------------

INK = "#2a1f45"
INK_DEEP = "#1f1840"
SEPIA = "#2c1d12"
UMBER_INK = "#5c3d28"
PLUM_SHADOW = "#5d4466"

PARCHMENT = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_EDGE = "#d2b682"
CARD_CREAM = "#efdcae"
IVORY = "#faf2dc"
WARM_CREAM = "#fffaf0"
BUTTER_CREAM = "#fff4ca"
SOLAR_HALO = "#fffbe0"
GOLD_GLINT = "#fff3c0"

GOLD_LIGHT = "#ffe27a"
GOLD_BRIGHT = "#e8c05c"
TEMPLE_GOLD = "#e0b44a"
GOLD_DEEP = "#9c6b1c"
BURNISHED_GOLD = "#8c5c16"
BRONZE = "#b9823c"
SAFFRON = "#e8a13a"
MARIGOLD = "#e8a21e"
AMBER_DEEP = "#c97422"
FLAME_WARM = "#e87a24"
EMBER_VERMILION = "#d95c26"
VERMILION = "#c94236"
CRIMSON_DEEP = "#8e2a22"
TERRACOTTA = "#b85a3a"

WOOD_DARK = "#6b3e22"
WOOD_MID = "#8f5830"
WOOD_HIGHLIGHT = "#c98a4a"

STEEL_LIGHT = "#d6dce6"
STEEL_MID = "#aeb8cc"
STEEL_SHADE = "#7b88a0"

JADE_DEEP = "#28543d"
JADE_MID = "#3b7858"
JADE_LIGHT = "#629c76"
SAGE_MIST = "#9cc498"

VAJRA_BLUE = "#6a9ed6"
MOON_BEAM = "#c8dcff"

SANDSTONE = "#dfd0b4"
CLAY_GROUND = "#c8a97e"
CLAY_SHADE = "#a48258"
DUST_LIGHT = "#ece0c6"
DUST_TAN = "#d8c09c"

_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-8%" y="-8%" width="116%" height="116%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.042" numOctaves="2" seed="11" result="n"/>'
    '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.4" xChannelSelector="R" yChannelSelector="G"/>'
    "</filter>"
)

# ---------------------------------------------------------------------------
# 2. CANONICAL WEAPON RETURN-POLICY REGISTRY
# ---------------------------------------------------------------------------


def _policy_entry(
    weapon: str,
    policy: str,
    return_to_hand: Any,
    family: str,
    default_canon: str,
    post_impact: str,
    primary_color: str,
    aura_color: str,
    trail_color: str,
    mythic_note: str,
) -> Dict[str, Any]:
    return {
        "weapon": weapon,
        "policy": policy,
        "return_to_hand": return_to_hand,
        "family": family,
        "default_canon": default_canon,
        "catch_flash": bool(policy == "auto_return"),
        "post_impact_behavior": post_impact,
        "primary_color": primary_color,
        "aura_color": aura_color,
        "trail_color": trail_color,
        "mythic_note": mythic_note,
    }


WEAPON_RETURN_POLICY: Dict[str, Dict[str, Any]] = {
    # --- AUTO-RETURN (return_to_hand=True): Boomerang back into catching hand ---
    "sudarshana_chakra": _policy_entry(
        "sudarshana_chakra", "auto_return", True, "chakra", "vishnu",
        "boomerang_return", GOLD_BRIGHT, FLAME_WARM, GOLD_LIGHT,
        "Vishnu/Krishna's infallible 108-serrated solar discus; always returns to the right index fingertip after destroying its target.",
    ),
    "kala_chakra": _policy_entry(
        "kala_chakra", "auto_return", True, "chakra", "vishnu",
        "boomerang_return", TEMPLE_GOLD, VERMILION, SAFFRON,
        "Wheel of Cosmic Time; orbits and snaps back to the wielder's palm in a golden-vermilion arc.",
    ),
    "vajra_chakra": _policy_entry(
        "vajra_chakra", "auto_return", True, "chakra", "indra",
        "boomerang_return", GOLD_LIGHT, VAJRA_BLUE, MOON_BEAM,
        "Thunder-forged discus combining Indra's lightning and solar spin; recalls to the catching palm.",
    ),
    "vel": _policy_entry(
        "vel", "auto_return", True, "spear", "kartikeya",
        "boomerang_return", GOLD_BRIGHT, MARIGOLD, GOLD_LIGHT,
        "Kartikeya's Shakti Vel gifted by Devi Parvati; pierces asura hosts and returns cleanly to Murugan's hand.",
    ),
    "vajra": _policy_entry(
        "vajra", "auto_return", True, "vajra", "indra",
        "boomerang_return", GOLD_LIGHT, VAJRA_BLUE, GOLD_BRIGHT,
        "Indra's diamond-bone thunderbolt crafted from Sage Dadhichi's spine; strikes with thunder and snaps back to Indra's fist.",
    ),
    "trishula_astra": _policy_entry(
        "trishula_astra", "auto_return", True, "trident", "shiva",
        "boomerang_return", TEMPLE_GOLD, EMBER_VERMILION, GOLD_LIGHT,
        "Thrown divine Trishula Astra; flies blazing across the battlefield and boomerangs into Shiva/Durga's catching grip.",
    ),
    "nagapasha_recall": _policy_entry(
        "nagapasha_recall", "auto_return", True, "nagapasha", "varuna",
        "boomerang_return", JADE_MID, GOLD_BRIGHT, SAGE_MIST,
        "Varuna's recalled Pasha; uncoils after restraint and glides back onto the deity's forearm and palm.",
    ),

    # --- HAND-LOCKED (return_to_hand="hand_locked"): Rigid FK grip, never detaches ---
    "kaumodaki": _policy_entry(
        "kaumodaki", "hand_locked", "hand_locked", "gada", "vishnu",
        "locked_in_palm", GOLD_BRIGHT, SAFFRON, GOLD_LIGHT,
        "Vishnu's ceremonial celestial mace; remains rigidly locked in FK palm grip throughout swings and slams.",
    ),
    "hanuman_gada": _policy_entry(
        "hanuman_gada", "hand_locked", "hand_locked", "gada", "hanuman",
        "locked_in_palm", TEMPLE_GOLD, EMBER_VERMILION, SAFFRON,
        "Hanuman's mighty golden Gada; rigidly hand-locked for seismic ground shatters and overhead meteor slams.",
    ),
    "bhima_gada": _policy_entry(
        "bhima_gada", "hand_locked", "hand_locked", "gada", "hanuman",
        "locked_in_palm", BRONZE, FLAME_WARM, GOLD_BRIGHT,
        "Bhima's heavy war mace; two-hand or single-hand FK-locked with zero shaft float.",
    ),
    "duryodhana_gada": _policy_entry(
        "duryodhana_gada", "hand_locked", "hand_locked", "gada", "ravana",
        "locked_in_palm", BURNISHED_GOLD, VERMILION, SAFFRON,
        "Duryodhana's iron-gold war mace; locked to FK grip during spinning mace duels.",
    ),
    "khadga": _policy_entry(
        "khadga", "hand_locked", "hand_locked", "sword", "durga",
        "locked_in_palm", STEEL_LIGHT, VERMILION, GOLD_LIGHT,
        "Sacred curved Khadga blade; hilt stays rigidly locked to the FK wrist and palm.",
    ),
    "nandaka": _policy_entry(
        "nandaka", "hand_locked", "hand_locked", "sword", "vishnu",
        "locked_in_palm", STEEL_LIGHT, GOLD_LIGHT, SOLAR_HALO,
        "Vishnu's radiant sword of knowledge; rigidly hand-locked through slash arcs.",
    ),
    "chandrahasa": _policy_entry(
        "chandrahasa", "hand_locked", "hand_locked", "sword", "ravana",
        "locked_in_palm", STEEL_MID, MOON_BEAM, GOLD_BRIGHT,
        "Ravana's crescent-bladed sword gifted by Shiva; strictly FK hand-locked.",
    ),
    "asi": _policy_entry(
        "asi", "hand_locked", "hand_locked", "sword", "shiva",
        "locked_in_palm", STEEL_LIGHT, EMBER_VERMILION, SAFFRON,
        "Primordial mythic sword Asi; strictly FK hand-locked.",
    ),
    "talwar": _policy_entry(
        "talwar", "hand_locked", "hand_locked", "sword", "durga",
        "locked_in_palm", STEEL_LIGHT, SAFFRON, GOLD_LIGHT,
        "Curved Indian sabre; rigidly locked to FK palm grip.",
    ),
    "khanda": _policy_entry(
        "khanda", "hand_locked", "hand_locked", "sword", "durga",
        "locked_in_palm", STEEL_MID, VERMILION, GOLD_BRIGHT,
        "Broad double-edged ceremonial Khanda; strictly FK hand-locked.",
    ),
    "parashu": _policy_entry(
        "parashu", "hand_locked", "hand_locked", "axe", "shiva",
        "locked_in_palm", TEMPLE_GOLD, EMBER_VERMILION, SAFFRON,
        "Parashurama's celestial battle-axe; haft rigidly synced to FK palm grip.",
    ),
    "gandiva": _policy_entry(
        "gandiva", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", GOLD_BRIGHT, SAFFRON, GOLD_LIGHT,
        "Arjuna's celestial bow; bow riser stays rigidly locked in the bow hand while arrows fly one-way.",
    ),
    "vijaya": _policy_entry(
        "vijaya", "hand_locked", "hand_locked", "bow", "indra",
        "locked_in_palm", TEMPLE_GOLD, FLAME_WARM, GOLD_LIGHT,
        "Karna's divine bow Vijaya; riser locked to FK bow hand.",
    ),
    "sharnga": _policy_entry(
        "sharnga", "hand_locked", "hand_locked", "bow", "vishnu",
        "locked_in_palm", GOLD_BRIGHT, MARIGOLD, SOLAR_HALO,
        "Vishnu/Krishna's celestial bow Sharnga; riser rigidly locked in FK bow hand.",
    ),
    "sharanga": _policy_entry(
        "sharanga", "hand_locked", "hand_locked", "bow", "vishnu",
        "locked_in_palm", GOLD_BRIGHT, MARIGOLD, SOLAR_HALO,
        "Vishnu's celestial bow Sharanga (spelling alias for Sharnga); riser locked to FK bow hand.",
    ),
    "kodanda": _policy_entry(
        "kodanda", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", GOLD_BRIGHT, SAFFRON, GOLD_LIGHT,
        "Lord Rama's sacred bow Kodanda; riser rigidly locked in FK bow hand.",
    ),
    "pinaka": _policy_entry(
        "pinaka", "hand_locked", "hand_locked", "bow", "shiva",
        "locked_in_palm", BRONZE, EMBER_VERMILION, GOLD_LIGHT,
        "Lord Shiva's mighty bow Pinaka; rigidly locked in FK bow hand.",
    ),
    "gangeya_bow": _policy_entry(
        "gangeya_bow", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", IVORY, STEEL_LIGHT, GOLD_LIGHT,
        "Bhishma Pitamaha's glacial-ivory and silver-gold Gangeya war bow; riser locked in FK bow hand.",
    ),
    "acharya_bow": _policy_entry(
        "acharya_bow", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", WOOD_HIGHLIGHT, JADE_MID, GOLD_LIGHT,
        "Guru Dronacharya's sandalwood-amber and sage-jade Acharya war bow; riser locked in FK bow hand.",
    ),
    "raudra_bow": _policy_entry(
        "raudra_bow", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", VERMILION, FLAME_WARM, GOLD_LIGHT,
        "Abhimanyu's vermilion-gold solar Raudra war bow; riser rigidly locked in FK bow hand.",
    ),
    "shweta_bow": _policy_entry(
        "shweta_bow", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", WARM_CREAM, GOLD_BRIGHT, SOLAR_HALO,
        "Ivory-gold celestial Shweta war bow; riser rigidly locked in FK bow hand.",
    ),
    "uttara_bow": _policy_entry(
        "uttara_bow", "hand_locked", "hand_locked", "bow", "rama",
        "locked_in_palm", SAFFRON, MARIGOLD, GOLD_LIGHT,
        "Prince Uttara's royal saffron-gold courtly war bow; riser rigidly locked in FK bow hand.",
    ),
    "trishula": _policy_entry(
        "trishula", "hand_locked", "hand_locked", "trident", "shiva",
        "locked_in_palm", TEMPLE_GOLD, SAFFRON, GOLD_LIGHT,
        "Melee Trishula; shaft rigidly locked to single-hand or two-hand FK grip during whirls and earth slams.",
    ),

    # --- ONE-WAY (return_to_hand=False): Strikes and embeds/dissolves, never returns ---
    "arrow": _policy_entry(
        "arrow", "one_way", False, "arrow", "rama",
        "embed_at_target", GOLD_BRIGHT, SAFFRON, GOLD_LIGHT,
        "Standard celestial arrow; launches from bowstring/hand and embeds at impact without returning.",
    ),
    "brahmastra_arrow": _policy_entry(
        "brahmastra_arrow", "one_way", False, "arrow", "rama",
        "dissolve_celestial", SOLAR_HALO, FLAME_WARM, GOLD_LIGHT,
        "Supreme Brahmastra missile; strikes with solar finality and dissolves into golden radiance, never boomeranging.",
    ),
    "vasavi_shakti": _policy_entry(
        "vasavi_shakti", "one_way", False, "spear", "indra",
        "dissolve_celestial", GOLD_BRIGHT, EMBER_VERMILION, SOLAR_HALO,
        "Indra's single-use infallible celestial spear; strikes once and dissolves into celestial sparks — NEVER returns to the thrower's hand.",
    ),
    "nagapasha_bind": _policy_entry(
        "nagapasha_bind", "one_way", False, "nagapasha", "varuna",
        "remain_coiled", JADE_MID, GOLD_BRIGHT, SAGE_MIST,
        "Binding Nagapasha Astra; streaks to the target and remains coiled around their limbs until explicitly recalled or freed.",
    ),
}

WEAPON_SYNC_ALIASES: Dict[str, str] = {
    # Chakra / discus
    "chakra": "sudarshana_chakra",
    "sudarshana": "sudarshana_chakra",
    "sudarshan": "sudarshana_chakra",
    "sudarshana_disc": "sudarshana_chakra",
    "discus": "sudarshana_chakra",
    # Spears & thunderbolts
    "shakti_vel": "vel",
    "murugan_vel": "vel",
    "kartikeya_vel": "vel",
    "shakti_spear": "vel",
    "spear": "vel",
    "thunderbolt": "vajra",
    "indra_vajra": "vajra",
    # Tridents
    "thrown_trishula": "trishula_astra",
    "trident_astra": "trishula_astra",
    "trident": "trishula",
    "trishul": "trishula",
    "shiva_trishula": "trishula",
    "shiva_trident": "trishula",
    "trishula_melee": "trishula",
    # 4 Unique v98 Gadas (Maces)
    "gada": "hanuman_gada",
    "mace": "hanuman_gada",
    "hanuman_mace": "hanuman_gada",
    "bajrang_gada": "hanuman_gada",
    "suvarnagada": "hanuman_gada",
    "duryodhana_mace": "duryodhana_gada",
    "kaurava_gada": "duryodhana_gada",
    "duryodhana": "duryodhana_gada",
    "bhima_mace": "bhima_gada",
    "vrikodara_gada": "bhima_gada",
    "lohagada": "bhima_gada",
    "bhima": "bhima_gada",
    "gada_kaumodaki": "kaumodaki",
    "vishnu_gada": "kaumodaki",
    "krishna_gada": "kaumodaki",
    "kaumodaki_gada": "kaumodaki",
    # Swords & axes
    "sword": "khadga",
    "khadga_sword": "khadga",
    "nandaka_sword": "nandaka",
    "chandrahasa_sword": "chandrahasa",
    "axe": "parashu",
    "parashu_axe": "parashu",
    "parashurama_axe": "parashu",
    # 10 Unique v98 Bows (+ hero & spelling aliases)
    "bow": "kodanda",
    "dhanush": "kodanda",
    "rama_bow": "kodanda",
    "ram_bow": "kodanda",
    "kodanda_bow": "kodanda",
    "arjuna_bow": "gandiva",
    "gandiva_bow": "gandiva",
    "karna_bow": "vijaya",
    "vijaya_bow": "vijaya",
    "vishnu_bow": "sharnga",
    "krishna_bow": "sharnga",
    "sharnga_bow": "sharnga",
    "sharanga_bow": "sharnga",
    "shiva_bow": "pinaka",
    "pinaka_bow": "pinaka",
    "bhishma_bow": "gangeya_bow",
    "bhishma": "gangeya_bow",
    "gangeya": "gangeya_bow",
    "drona_bow": "acharya_bow",
    "dronacharya_bow": "acharya_bow",
    "acharya": "acharya_bow",
    "abhimanyu_bow": "raudra_bow",
    "raudra": "raudra_bow",
    "shweta": "shweta_bow",
    "sveta_bow": "shweta_bow",
    "uttara": "uttara_bow",
    # One-way astras & arrows
    "shakti": "vasavi_shakti",
    "vasavi": "vasavi_shakti",
    "brahmastra": "brahmastra_arrow",
    "nagapasha": "nagapasha_bind",
    "pasha": "nagapasha_bind",
}
_WEAPON_ALIASES: Dict[str, str] = WEAPON_SYNC_ALIASES

# ---------------------------------------------------------------------------
# 3. STRUCTURED DIRECTING & USAGE NOTES
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "version": "99.0.0",
    "v99_upgrades": (
        "Track 5 (v99.0.0): Rock-solid palm-locked weapon hand sync across front, 3/4, and side "
        "views with zero floating handles or wrist clipping; calibrated grip-offset & rotation "
        "entries for all 14 v98 unique bows & Gadas (gandiva, vijaya, kodanda, sharnga, pinaka, "
        "gangeya_bow/bhishma_bow, acharya_bow/drona_bow, raudra_bow/abhimanyu_bow, shweta_bow, "
        "uttara_bow, duryodhana_gada, bhima_gada, kaumodaki, hanuman_gada); forgiving "
        "WEAPON_SYNC_ALIASES + normalize_weapon_name() with difflib typo hints; 1-line "
        "sync_weapon_to_hand(fig, weapon_name, hand='right', view=None) facade & "
        "list_synced_weapons() helper; full NaN/Inf safety."
    ),
    "quick_start": (
        "1-line Figure attachment: `sync_weapon_to_hand(fig, 'gandiva', hand='left')` or "
        "`sync_weapon_to_hand(fig, 'duryodhana_gada', hand='right', view='side')`. "
        "Discover weapons via `list_synced_weapons(family='bow')` or resolve user aliases/typos "
        "via `normalize_weapon_name('bhishma bow')` -> `'gangeya_bow'`."
    ),
    "when_to_use": (
        "Use `weapon_hand_sync.py` whenever a single- or multi-armed deity or warrior "
        "(Durga 8-arm, Shiva 4-arm, Vishnu 4-arm, Kali 4-arm, Ravana 10-arm, Rama/Hanuman 2-hand) "
        "wields, strikes with, parries with, draws two-handed bows (`kodanda`, `gandiva`, `pinaka`, "
        "`sharanga`, `vijaya`), sweeps two-handed polearms/maces (`trishula`, `hanuman_gada`, "
        "`kaumodaki`), retracts/manifests arms dynamically, passes/swaps between hands, throws, "
        "or catches celestial weapons across `front`, `3/4`, and `side` views. Guarantees "
        "pixel-exact FK/IK palm & wrist grip locks (zero floating handles, zero inverted grips), "
        "crisp foreground finger-wrap clasp overlays matched to the deity's skin palette, "
        "100% NaN/Inf safety, and strict mythic return lore (`auto_return`, `hand_locked`, `one_way`)."
    ),
    "avoid_when": (
        "Avoid calling `weapon_throw_and_return_frame` or `weapon_hand_swap_frame` for "
        "static devotional darshan portraits where weapons rest motionless in iconographic "
        "mudras, or for multi-character choreographed weapon-clash sequences that belong in "
        "`weapon_choreography_v37.py` or `multi_arm_combat.py`."
    ),
    "recommended_views": {
        "multiarm_hand_locked": ["front", "3/4", "side"],
        "multi_arm_hand_sync": ["front", "3/4", "side"],
        "two_hand_weapon": ["3/4", "side", "front"],
        "weapon_hand_swap": ["front", "3/4", "side"],
        "weapon_throw_and_return": ["side", "3/4", "front"],
        "notes": (
            "`front` showcases full radial multi-arm symmetry (8-arm Durga, 10-arm Ravana) and "
            "frontal two-hand Trishula/Gada stances; `3/4` gives heroic depth separation for "
            "simultaneous multi-arm strikes, arm retraction/manifestation, and Kodanda bow draws; "
            "`side` excels at forward lunge strikes, clean non-overlapping multi-arm fans, "
            "two-hand bow aim, and ranged throws."
        ),
    },
    "narration_beats": [
        {
            "range": "0.00-0.22",
            "beat": "FK/IK-Locked Wind-Up / Nock / Multi-Arm Ready",
            "cue": "Every arm locks cleanly to its canonical weapon palm anchor with foreground finger-wrap clasp; bows nock cleanly between bow hand and draw hand.",
        },
        {
            "range": "0.22-0.55",
            "beat": "Fast-Strike Whip / Full Bow Draw / Outbound Arc / Retract-Manifest",
            "cue": "Striking arms snap through with wrist-twist follow-through and warm-gold smear; two-handed weapons stay locked to both palms across torso lean and combat twist; retracting/manifesting arms shimmer cleanly.",
        },
        {
            "range": "0.55-0.74",
            "beat": "Impact Burst / Arrow Release / Transfer Apex",
            "cue": "Warm-gold/vermilion impact shockwave lands on the action verb, bowstring snaps cleanly on release, or passed weapon flips cleanly along its arc.",
        },
        {
            "range": "0.74-1.00",
            "beat": "Catch Spark & Wrist-Twist Settle / Guard Recovery",
            "cue": "Receiving palm closes with a warm-gold catch spark and wrist-twist settle; `one_way` astras dissolve/embed cleanly while caster lowers an empty hand.",
        },
    ],
    "recommended_sfx": {
        "auto_return": [
            "chakra_hum_harmonic_orbit",
            "chakra_launch_sonic_snap",
            "impact_thunder_thump",
            "boomerang_return_whoosh",
            "divine_catch_chime_glint",
        ],
        "one_way": [
            "astra_charge_hum",
            "spear_javelin_release_whoosh",
            "vajra_lightning_crack",
            "celestial_dissolve_shimmer",
        ],
        "hand_locked": [
            "heavy_mace_whirl_low_whoosh",
            "blade_slash_whoosh",
            "earth_slam_sub_bass_crack",
        ],
        "multiarm_strike": [
            "blade_slash_whoosh",
            "heavy_mace_whirl_low_whoosh",
            "trishula_whirl_whoosh",
            "divine_catch_chime_glint",
        ],
        "two_hand_bow": [
            "bow_string_draw_creak",
            "celestial_arrow_release_twang",
            "astra_charge_hum",
            "divine_catch_chime_glint",
        ],
        "weapon_swap": [
            "spear_javelin_release_whoosh",
            "chakra_launch_sonic_snap",
            "divine_catch_chime_glint",
            "celestial_dissolve_shimmer",
        ],
    },
    "policy_summary": {
        "auto_return": "Sudarshana Chakra, Kala Chakra, Vajra Chakra, Vel, Vajra, Trishula Astra, Nagapasha Recall -> boomerang back into catching hand with warm-gold catch flash.",
        "hand_locked": "Kaumodaki, Hanuman/Bhima/Duryodhana Gada, Khadga/Nandaka/Chandrahasa/Asi/Talwar/Khanda, Parashu, Gandiva/Vijaya/Sharanga/Kodanda/Pinaka, melee Trishula, Nagapasha -> rigidly FK/IK-locked to each arm's palm/wrist anchor across 2/4/6/8/10+ arms with per-arm `grip_angle_deg`, `WEAPON_GRIP_CALIBRATION`, and foreground finger-wrap clasp.",
        "two_hand_grip": "Two-handed Kodanda/Gandiva/Pinaka bow draw (riser + taut bowstring nock), Trishula shaft lock, and Gada haft lock across front/3-4/side views with dual-palm IK precision.",
        "arm_retract_manifest": "Per-arm `retract_t` and `manifest_t` dynamically fold/extend arms with smooth S-curve weapon fade (`weapon_alpha`), cubic-eased scale sync (`weapon_scale_factor`), and warm-gold palm manifestation aura.",
        "one_way": "Arrow, Brahmastra Arrow, Vasavi Shakti (single-use celestial spear), Nagapasha Bind -> stays at impact or dissolves cleanly without returning.",
        "weapon_swap": "Face-safe overhead/foreground hand-to-hand pass (`mode='pass'`) with shortest-path continuous catch angle alignment (`compute_weapon_swap_state`) or per-arm summon swap (`mode='summon_swap'`) with warm-gold palm spark, per-arm `grip_angle_deg`/`arm_states`, NaN/Inf safety, and zero border clipping.",
    },
}

# ---------------------------------------------------------------------------
# 4. NUMERIC, UID & POLICY LOOKUP HELPERS
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "whs") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "whs") -> str:
    if not uid:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", str(uid))
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(v) or math.isinf(v):
        return default
    return v


def _clamp01(val: Any, default: float = 0.0) -> float:
    v = _safe_float(val, default)
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _clamp(val: float, lo: float, hi: float) -> float:
    return lo if val < lo else (hi if val > hi else val)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = _clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _ease_out_cubic(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def _ease_in_out(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.1f}"


def _norm_view(view: Optional[str]) -> str:
    v = str(view or "side").strip().lower()
    if v in ("3/4", "3-4", "three_quarter", "three-quarter", "3q", "tq"):
        return "3/4"
    if v in ("front", "frontal", "f"):
        return "front"
    return "side"


def _weapon_typo_hint(raw: str, cutoff: float = 0.48) -> str:
    """Return a concise difflib typo suggestion suffix if `raw` resembles a known weapon."""
    cleaned = re.sub(r"[\s\-\./]+", "_", str(raw or "").strip().lower())
    cleaned = re.sub(r"[^a-z0-9_]", "", cleaned)
    if not cleaned:
        return ""
    pool = sorted(set(WEAPON_RETURN_POLICY.keys()) | set(WEAPON_SYNC_ALIASES.keys()))
    hits = difflib.get_close_matches(cleaned, pool, n=3, cutoff=cutoff)
    canonical_hits: List[str] = []
    for h in hits:
        canon = WEAPON_SYNC_ALIASES.get(h, h)
        if canon not in canonical_hits:
            canonical_hits.append(canon)
    if not canonical_hits:
        return ""
    return f" Did you mean {', '.join(repr(x) for x in canonical_hits)}?"


def normalize_weapon_name(
    weapon: Any,
    *,
    strict: bool = False,
    default: Optional[str] = None,
) -> str:
    """Normalize any weapon name, hero alias, or minor typo to a canonical weapon key.

    Supports all 14 v98 unique bows & Gadas (`gandiva`, `vijaya`, `kodanda`, `sharnga`,
    `pinaka`, `gangeya_bow`/`bhishma_bow`, `acharya_bow`/`drona_bow`,
    `raudra_bow`/`abhimanyu_bow`, `shweta_bow`, `uttara_bow`, `duryodhana_gada`,
    `bhima_gada`, `kaumodaki`, `hanuman_gada`) plus all melee, polearm, chakra, and astra keys.
    Uses `difflib` for forgiving typo recovery (`strict=False`) or actionable typo hints
    when raising `ValueError` (`strict=True` or unrecognizable input).
    """
    raw_str = "" if weapon is None else str(weapon).strip()
    if not raw_str:
        if strict:
            raise ValueError(
                f"Weapon name cannot be empty. Supported weapons: {', '.join(sorted(WEAPON_RETURN_POLICY.keys()))}"
            )
        return default if default is not None else "sudarshana_chakra"

    key = re.sub(r"[\s\-\./]+", "_", raw_str.lower())
    key = re.sub(r"[^a-z0-9_]", "", key).strip("_")

    if key in WEAPON_RETURN_POLICY:
        return key
    if key in WEAPON_SYNC_ALIASES:
        return WEAPON_SYNC_ALIASES[key]

    if not strict:
        pool = sorted(set(WEAPON_RETURN_POLICY.keys()) | set(WEAPON_SYNC_ALIASES.keys()))
        hits = difflib.get_close_matches(key, pool, n=1, cutoff=0.66)
        if hits:
            return WEAPON_SYNC_ALIASES.get(hits[0], hits[0])
        if default is not None:
            return default

    hint = _weapon_typo_hint(raw_str)
    valid = ", ".join(sorted(WEAPON_RETURN_POLICY.keys()))
    raise ValueError(f"Unknown weapon {weapon!r} (normalized={key!r}).{hint} Valid weapons: {valid}")


def list_synced_weapons(
    family: Optional[str] = None,
    policy: Optional[str] = None,
) -> List[str]:
    """Return sorted list of all canonical synced weapon keys (optionally filtered by family/policy)."""
    fam_f = str(family).strip().lower() if family else None
    pol_f = str(policy).strip().lower() if policy else None
    out: List[str] = []
    for k, entry in WEAPON_RETURN_POLICY.items():
        if fam_f and str(entry.get("family", "")).lower() != fam_f:
            continue
        if pol_f and str(entry.get("policy", "")).lower() != pol_f:
            continue
        out.append(k)
    return sorted(out)


def _norm_weapon_key(weapon: str) -> str:
    key = re.sub(r"[\s\-\./]+", "_", str(weapon or "sudarshana_chakra").strip().lower())
    key = re.sub(r"[^a-z0-9_]", "", key).strip("_")
    if key in WEAPON_RETURN_POLICY:
        return key
    return WEAPON_SYNC_ALIASES.get(key, key)


def get_weapon_return_policy(weapon: str) -> Dict[str, Any]:
    """Return a copy of the canonical return-policy dictionary for `weapon`.

    Raises `KeyError` (with `difflib` typo hint) if the weapon is unknown after alias normalization.
    """
    key = _norm_weapon_key(weapon)
    if key not in WEAPON_RETURN_POLICY:
        hint = _weapon_typo_hint(str(weapon or ""))
        valid = ", ".join(sorted(WEAPON_RETURN_POLICY.keys()))
        raise KeyError(f"Unknown weapon {weapon!r} (normalized={key!r}).{hint} Valid weapons: {valid}")
    return copy.deepcopy(WEAPON_RETURN_POLICY[key])


# ---------------------------------------------------------------------------
# 5. EXACT FK & 2-BONE ANALYTIC IK ENGINE FOR `crayon_human.Figure`
# ---------------------------------------------------------------------------


def _extract_primary_figure(char_obj: Any) -> Any:
    """Locate the underlying `crayon_human.Figure` (with `.arms`) from a character object."""
    if char_obj is None:
        return None
    for candidate in (
        char_obj,
        getattr(char_obj, "main", None),
        getattr(char_obj, "body", None),
        getattr(char_obj, "fig", None),
    ):
        if candidate is not None and hasattr(candidate, "arms"):
            return candidate
    return char_obj


def _select_primary_arm(fig: Any, hand: str = "right", view: str = "side", facing: int = 1) -> Tuple[Optional[Any], int]:
    """Select the primary foreground right or left arm from a `Figure` (supports 2/4/8/10-arm rigs).

    In `crayon_human.Figure`:
      - Front arms have `back=False`.
      - In `side` view with `facing=1` (facing right), the near/foreground arm has `sd == -facing` (`sd=-1`),
        while the far arm has `sd == facing` (`sd=+1`).
      - In `front` / `3/4` view, character's anatomical right hand is viewer-left (`sd=-1`) and
        anatomical left hand is viewer-right (`sd=+1`).
    """
    arms = list(getattr(fig, "arms", []) or [])
    if not arms:
        return None, -1

    h = str(hand or "right").strip().lower()
    want_right = h in ("right", "r", "primary", "main", "front")
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1

    # Prefer front (non-back) arms first
    front_arms = [(idx, a) for idx, a in enumerate(arms) if not getattr(a, "back", False)]
    pool = front_arms if front_arms else list(enumerate(arms))

    if vw == "side":
        target_sd = (-fd) if want_right else fd
    else:
        target_sd = -1 if want_right else 1

    # Prefer matching sd with lowest |dy| (primary shoulder pair)
    matching = [(idx, a) for idx, a in pool if int(getattr(a, "sd", -1)) == target_sd]
    if matching:
        matching.sort(key=lambda pair: abs(_safe_float(getattr(pair[1], "dy", 0.0), 0.0)))
        return matching[0][1], matching[0][0]

    # Fallback: first arm in pool
    return pool[0][1], pool[0][0]


def _local_to_world(
    lx: float,
    ly: float,
    px: float,
    py: float,
    scale: float,
    flip: bool = False,
    tilt_deg: float = 0.0,
    tilt_piv: Tuple[float, float] = (540.0, 1230.0),
    dy_child: float = 0.0,
) -> Tuple[float, float]:
    """Apply the EXACT `Figure.svg()` local-to-world transform to `(lx, ly)` with NaN/Inf safety."""
    x = _safe_float(lx, 540.0)
    y = _safe_float(ly, 985.0)
    px_f = _safe_float(px, 0.0)
    py_f = _safe_float(py, 0.0)
    sc_f = _safe_float(scale, 1.0)
    if abs(sc_f) < 1e-6:
        sc_f = 1.0
    t_deg = _safe_float(tilt_deg, 0.0)
    piv_x = _safe_float(tilt_piv[0], 540.0) if tilt_piv else 540.0
    piv_y = _safe_float(tilt_piv[1], 1230.0) if tilt_piv else 1230.0
    dy_c = _safe_float(dy_child, 0.0)

    # 1. Upper-body tilt around piv (applied before child offset in Figure.svg)
    if abs(t_deg) > 1e-4:
        rad = math.radians(t_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx, dy = x - piv_x, y - piv_y
        x = piv_x + dx * c - dy * s
        y = piv_y + dx * s + dy * c
    # 2. Child vertical offset
    if abs(dy_c) > 1e-4:
        y += dy_c
    # 3. Outer place transform: translate(px, py) scale(sx, scale) translate(-540, -745)
    sx = -sc_f if flip else sc_f
    wx = px_f + sx * (x - 540.0)
    wy = py_f + sc_f * (y - 745.0)
    return wx, wy


def _world_to_local(
    wx: float,
    wy: float,
    px: float,
    py: float,
    scale: float,
    flip: bool = False,
    tilt_deg: float = 0.0,
    tilt_piv: Tuple[float, float] = (540.0, 1230.0),
    dy_child: float = 0.0,
) -> Tuple[float, float]:
    """Inverse of `_local_to_world`: map world canvas `(wx, wy)` back to `Figure` local space."""
    wx_f = _safe_float(wx, 0.0)
    wy_f = _safe_float(wy, 0.0)
    px_f = _safe_float(px, 0.0)
    py_f = _safe_float(py, 0.0)
    sc = _safe_float(scale, 1.0)
    if abs(sc) < 1e-6:
        sc = 1.0
    t_deg = _safe_float(tilt_deg, 0.0)
    piv_x = _safe_float(tilt_piv[0], 540.0) if tilt_piv else 540.0
    piv_y = _safe_float(tilt_piv[1], 1230.0) if tilt_piv else 1230.0
    dy_c = _safe_float(dy_child, 0.0)

    sx = -sc if flip else sc
    x = 540.0 + (wx_f - px_f) / sx
    y = 745.0 + (wy_f - py_f) / sc
    if abs(dy_c) > 1e-4:
        y -= dy_c
    if abs(t_deg) > 1e-4:
        rad = math.radians(-t_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx, dy = x - piv_x, y - piv_y
        x = piv_x + dx * c - dy * s
        y = piv_y + dx * s + dy * c
    return x, y


def _compute_figure_arm_fk_local(
    fig: Any,
    arm: Any,
    view: str = "side",
    facing: int = 1,
) -> Dict[str, Any]:
    """Replicate `Figure._arms` / `_arms_tq` / `_arms_side` FK math with exact pixel fidelity.

    Accounts for muscular hand scale `hk = 1 + 0.07 * fig.g`, child scale `af`,
    body-type shoulder droop `_bt_droop`, and side-view elbow-flexion rules.
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    age = getattr(fig, "age", "adult") if fig is not None else "adult"
    is_kid = age in ("child", "infant")
    af = (0.78 if age == "infant" else 0.84) if is_kid else 1.0
    g_val = _safe_float(getattr(fig, "g", 0.0), 0.0) if fig is not None else 0.0
    hk = (1.0 + 0.07 * g_val) if abs(g_val) > 1e-4 else 1.0

    ul = max(12.0, _safe_float(getattr(arm, "ul", 200.0), 200.0)) * af
    fl = max(12.0, _safe_float(getattr(arm, "fl", 198.0), 198.0)) * af
    sd = int(_safe_float(getattr(arm, "sd", -1), -1))
    sd = -1 if sd < 0 else 1
    dy = _safe_float(getattr(arm, "dy", 0.0), 0.0)
    upper = _safe_float(getattr(arm, "upper", 20.0), 20.0)
    fore = _safe_float(getattr(arm, "fore", 35.0), 35.0)
    sw = _safe_float(getattr(fig, "sw", 148.0), 148.0) if fig is not None else 148.0
    back = bool(getattr(arm, "back", False))
    bt_active = bool(getattr(fig, "_bt_active", False)) if fig is not None else False
    bt_droop = _safe_float(getattr(fig, "_bt_droop", 0.0), 0.0) if fig is not None else 0.0

    if vw == "side":
        bm: Dict[str, Any] = {}
        bm_db = 0.0
        if fig is not None and hasattr(fig, "_body_metrics_side"):
            try:
                bm = fig._body_metrics_side() or {}
                bm_db = _safe_float(bm.get("db", 0.0), 0.0)
            except Exception:
                bm = {}
                bm_db = 0.0
        is_far = (sd == fd) or back
        if bt_active and not is_kid and "bx_sh" in bm and "chest_x" in bm:
            sh_cx = (_safe_float(bm["bx_sh"], 540.0) + _safe_float(bm["chest_x"], 540.0)) * 0.5 - 6.0
            sx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0)
            sy = 982.0 + dy + bt_droop
        else:
            sx = 540.0 + (fd * (14.0 + 14.0 * bm_db) if is_far else -fd * (14.0 + 12.0 * bm_db))
            sy = 982.0 + dy
        if is_kid:
            sy = 905.0 + (sy - 905.0) * 0.88
        prof = (getattr(fig, "legs", None) or {}).get("profile", 0) if fig is not None else 0
        arms_all = list(getattr(fig, "arms", []) or []) if fig is not None else []
        is_default_stand = (
            not prof
            and len(arms_all) == 2
            and all(
                _safe_float(getattr(a, "upper", 0.0), 0.0) == 9.0
                and _safe_float(getattr(a, "fore", 0.0), 0.0) == 5.0
                and not getattr(a, "hold", None)
                for a in arms_all
            )
        )
        if is_default_stand:
            u_ang = 12.0 if is_far else -7.0
            f_ang = 26.0 if is_far else 11.0
        elif prof:
            u_ang = (sd * upper) * fd
            bend = 22.0 if u_ang > 4.0 else 12.0
            f_ang = u_ang + bend
        else:
            u_ang = (sd * upper) * fd
            raw_f = (sd * fore) * fd
            if (sd * fd) < 0 and fore > upper:
                f_ang = min(u_ang - 6.0, raw_f)
            else:
                f_ang = max(u_ang + 6.0, raw_f)
        ex = sx + fd * ul * math.sin(math.radians(u_ang))
        ey = sy + ul * math.cos(math.radians(u_ang))
        wx = ex + fd * fl * math.sin(math.radians(f_ang))
        wy = ey + fl * math.cos(math.radians(f_ang))
    elif vw == "3/4":
        is_far = (sd == fd) or back
        sw_a = (sw * (0.72 if is_far else 0.94)) - (10.0 if is_kid else 6.0)
        sx, sy = 540.0 + sd * sw_a, 985.0 + dy
        ex = sx + sd * ul * math.sin(math.radians(upper))
        ey = sy + ul * math.cos(math.radians(upper))
        wx = ex + sd * fl * math.sin(math.radians(fore))
        wy = ey + fl * math.cos(math.radians(fore))
        if is_kid:
            dy_k = (905.0 + (sy - 905.0) * 0.88) - sy
            sy += dy_k
            ey += dy_k
            wy += dy_k
        elif bt_droop:
            sy += bt_droop
            ey += bt_droop
            wy += bt_droop
    else:
        is_far = back
        sw_a = (sw - 10.0 if sw != 148.0 else 140.0) if is_kid else (sw - 8.0 if sw != 148.0 else 140.0)
        sx, sy = 540.0 + sd * sw_a, 985.0 + dy
        ex = sx + sd * ul * math.sin(math.radians(upper))
        ey = sy + ul * math.cos(math.radians(upper))
        wx = ex + sd * fl * math.sin(math.radians(fore))
        wy = ey + fl * math.cos(math.radians(fore))
        if is_kid:
            dy_k = (905.0 + (sy - 905.0) * 0.88) - sy
            sy += dy_k
            ey += dy_k
            wy += dy_k
        elif bt_droop:
            sy += bt_droop
            ey += bt_droop
            wy += bt_droop

    # Forearm unit direction -> palm grip center sits 28*af*hk local px past wrist W (center of clenched fist)
    fdx = _safe_float(wx - ex, 0.0)
    fdy = _safe_float(wy - ey, 1.0)
    flen = math.hypot(fdx, fdy) or 1.0
    ux, uy = fdx / flen, fdy / flen
    palm_offset = 28.0 * af * hk
    palm_x = wx + ux * palm_offset
    palm_y = wy + uy * palm_offset
    hand_angle_deg = math.degrees(math.atan2(fdy, fdx))

    return {
        "shoulder_local": (sx, sy),
        "elbow_local": (ex, ey),
        "wrist_local": (wx, wy),
        "palm_local": (palm_x, palm_y),
        "forearm_dir": (ux, uy),
        "hand_angle_deg": hand_angle_deg,
        "is_far": is_far,
        "back": back,
        "ul": ul,
        "fl": fl,
        "sd": sd,
        "dy": dy,
        "af": af,
        "hk": hk,
        "palm_offset": palm_offset,
    }


def _action_arm_angles(
    action: str,
    phase: float,
    view: str,
    facing: int,
    sd: int,
) -> Tuple[float, float, str]:
    """Compute expressive FK `(upper_deg, fore_deg, hand_pose)` for a given action & phase.

    Angles returned are in `crayon_human.Arm` convention (`arm.upper`, `arm.fore`).
    """
    act = str(action or "throw").strip().lower()
    ph = _clamp01(phase, 0.5)
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1

    # Desired world-space angles for side view:
    # u_ang = 0 (straight down), +90 (forward), +180 (straight up), -90 (back)
    if act in ("throw", "auto_return", "one_way"):
        if ph < 0.14:
            # Coiled wind-up: arm cocked back & raised ready to launch
            t = _ease_in_out(ph / 0.14)
            u_side = _lerp(-25.0, -72.0, t)
            f_side = _lerp(-8.0, -118.0, t)
            hand_pose = "fist"
        elif ph < 0.20:
            # Rapid forward whip into exact release palm point at phase=0.20
            t = _ease_out_cubic((ph - 0.14) / 0.06)
            u_side = _lerp(-72.0, 82.0, t)
            f_side = _lerp(-118.0, 96.0, t)
            hand_pose = "fist"
        elif ph < 0.52:
            # Release & crisp forward follow-through (empty open/pointing hand!)
            t = _ease_out_cubic(min(1.0, (ph - 0.20) / 0.12))
            u_side = _lerp(82.0, 96.0, t)
            f_side = _lerp(96.0, 108.0, t)
            hand_pose = "open"
        elif ph < 0.65:
            # Hold commanding follow-through while impact bursts at target
            t = (ph - 0.52) / 0.13
            u_side = _lerp(96.0, 88.0, t)
            f_side = _lerp(108.0, 98.0, t)
            hand_pose = "open"
        else:
            if act == "one_way":
                # Lower empty hand cleanly with calm authority
                t = _ease_in_out((ph - 0.65) / 0.35)
                u_side = _lerp(88.0, 14.0, t)
                f_side = _lerp(98.0, 32.0, t)
                hand_pose = "open"
            else:
                # Raise catching hand for boomerang catch (0.65-0.88 ready, 0.88-1.00 recoil & clasp)
                if ph < 0.88:
                    t = _ease_in_out((ph - 0.65) / 0.23)
                    u_side = _lerp(88.0, 118.0, t)
                    f_side = _lerp(98.0, 134.0, t)
                    hand_pose = "open"
                else:
                    t = _ease_out_cubic((ph - 0.88) / 0.12)
                    u_side = _lerp(118.0, 104.0, t)
                    f_side = _lerp(134.0, 148.0, t)
                    hand_pose = "fist"
    elif act == "catch":
        t = _ease_out_cubic(ph)
        u_side = _lerp(116.0, 102.0, t)
        f_side = _lerp(132.0, 148.0, t)
        hand_pose = "fist" if ph >= 0.55 else "open"
    elif act in ("lower_empty",):
        t = _ease_in_out(ph)
        u_side = _lerp(62.0, 12.0, t)
        f_side = _lerp(76.0, 28.0, t)
        hand_pose = "open"
    elif act == "idle":
        breathe = 4.0 * math.sin(ph * math.tau)
        u_side = 36.0 + breathe
        f_side = 68.0 + breathe * 1.2
        hand_pose = "fist"
    elif act == "windup":
        t = _ease_in_out(ph)
        u_side = _lerp(42.0, 148.0, t)
        f_side = _lerp(68.0, 168.0, t)
        hand_pose = "fist"
    elif act == "follow_through":
        t = _ease_out_cubic(ph)
        u_side = _lerp(92.0, 46.0, t)
        f_side = _lerp(114.0, 72.0, t)
        hand_pose = "fist"
    elif act in ("hand_locked", "swing", "slam"):
        if ph < 0.25:
            t = _ease_in_out(ph / 0.25)
            u_side = _lerp(30.0, 148.0, t)
            f_side = _lerp(54.0, 166.0, t)
        elif ph < 0.60:
            t = _ease_out_cubic((ph - 0.25) / 0.35)
            u_side = _lerp(148.0, 74.0, t)
            f_side = _lerp(166.0, 92.0, t)
        else:
            t = _ease_in_out((ph - 0.60) / 0.40)
            u_side = _lerp(74.0, 48.0, t)
            f_side = _lerp(92.0, 76.0, t)
        hand_pose = "fist"
    elif act in ("draw_bow", "draw"):
        t = _ease_in_out(ph)
        u_side = _lerp(78.0, 88.0, t)
        f_side = _lerp(92.0, 96.0, t)
        hand_pose = "fist"
    else:  # "hold"
        u_side = 52.0
        f_side = 84.0
        hand_pose = "fist"

    if vw == "side":
        # Convert side-view (u_side, f_side) -> Arm(upper, fore) with sign = sd * fd
        sgn = sd * fd
        if abs(f_side - u_side) < 8.0:
            f_side = u_side + (8.0 if f_side >= u_side else -8.0)
        return u_side * sgn, f_side * sgn, hand_pose

    # Front / 3/4 view: upper=0 down, +90 outward, +150 overhead
    if act in ("throw", "auto_return", "one_way"):
        if ph < 0.20:
            t = _ease_in_out(ph / 0.20)
            return _lerp(55.0, 128.0, t), _lerp(78.0, 152.0, t), "fist"
        if ph < 0.65:
            t = _ease_out_cubic(min(1.0, (ph - 0.20) / 0.16))
            return _lerp(128.0, 68.0, t), _lerp(152.0, 46.0, t), "open"
        if act == "one_way":
            t = _ease_in_out((ph - 0.65) / 0.35)
            return _lerp(68.0, 24.0, t), _lerp(46.0, 18.0, t), "open"
        t = _ease_in_out((ph - 0.65) / 0.35)
        return _lerp(68.0, 108.0, t), _lerp(46.0, 138.0, t), ("fist" if ph >= 0.88 else "open")
    if act == "windup":
        t = _ease_in_out(ph)
        return _lerp(46.0, 146.0, t), _lerp(72.0, 166.0, t), "fist"
    if act == "follow_through":
        t = _ease_out_cubic(ph)
        return _lerp(88.0, 48.0, t), _lerp(106.0, 68.0, t), "fist"
    if act in ("draw", "draw_bow"):
        t = _ease_in_out(ph)
        return _lerp(72.0, 88.0, t), _lerp(92.0, 102.0, t), "fist"
    if act == "idle":
        breathe = 3.5 * math.sin(ph * math.tau)
        return 42.0 + breathe, 68.0 + breathe * 1.1, "fist"
    if act in ("hand_locked", "swing", "slam"):
        if ph < 0.30:
            t = _ease_in_out(ph / 0.30)
            return _lerp(40.0, 142.0, t), _lerp(60.0, 162.0, t), "fist"
        t = _ease_out_cubic((ph - 0.30) / 0.70)
        return _lerp(142.0, 52.0, t), _lerp(162.0, 70.0, t), "fist"
    return 44.0, 68.0, hand_pose


def solve_arm_ik_world(
    fig: Any,
    arm: Any,
    target_world: Tuple[float, float],
    view: str = "side",
    facing: int = 1,
    px: float = 0.0,
    py: float = 0.0,
    scale: float = 1.0,
    flip: bool = False,
    bend_sign: int = 1,
) -> Dict[str, Any]:
    """Solve 2-bone analytic IK in Figure-local space so `arm`'s palm reaches `target_world`.

    Respects `crayon_human.Figure._arms_side` elbow-flexion conventions, muscular hand scale `hk`,
    torso `tilt`, and `NaN`/`Inf` safety. Returns solved `(upper_deg, fore_deg)`, `reached`,
    `clamped_world`, and `solved_palm_world` without mutating `arm`.
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    px_f = _safe_float(px, 0.0)
    py_f = _safe_float(py, 0.0)
    sc_f = _safe_float(scale, 1.0)
    if abs(sc_f) < 1e-6:
        sc_f = 1.0
    twx = _safe_float(target_world[0], px_f) if target_world else px_f
    twy = _safe_float(target_world[1], py_f) if target_world else py_f

    tilt_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0) if fig is not None else 0.0
    pose_str = getattr(fig, "pose", "stand") if fig is not None else "stand"
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(fig, "age", "adult") if fig is not None else "adult"
    is_kid = age in ("child", "infant")
    dy_child = (158.0 if pose_str == "stand" else 110.0) if is_kid else 0.0

    # Get current shoulder anchor and bone lengths
    fk0 = _compute_figure_arm_fk_local(fig, arm, view=vw, facing=fd)
    sx, sy = fk0["shoulder_local"]
    ul = fk0["ul"]
    fl_eff = fk0["fl"] + fk0["palm_offset"]
    sd = fk0["sd"]

    tx, ty = _world_to_local(
        twx, twy,
        px=px_f, py=py_f, scale=sc_f, flip=flip,
        tilt_deg=tilt_deg, tilt_piv=piv, dy_child=dy_child,
    )
    dx = tx - sx
    dy = ty - sy
    dist = math.hypot(dx, dy)
    max_reach = (ul + fl_eff) * 0.985
    min_reach = abs(ul - fl_eff) + 18.0
    reached = (min_reach <= dist <= max_reach)
    if dist < 1e-4:
        dx, dy, dist = 0.0, min_reach, min_reach
    elif dist > max_reach:
        s_cl = max_reach / dist
        dx *= s_cl
        dy *= s_cl
        dist = max_reach
    elif dist < min_reach:
        s_cl = min_reach / dist
        dx *= s_cl
        dy *= s_cl
        dist = min_reach

    # Law of cosines for elbow bend
    cos_a = _clamp((ul * ul + dist * dist - fl_eff * fl_eff) / max(1e-6, 2.0 * ul * dist), -1.0, 1.0)
    alpha = math.acos(cos_a)

    # In Figure FK: angle 0 = +Y (down), +90 = +dir_x
    dir_x = fd if vw == "side" else sd
    base_ang = math.atan2(dir_x * dx, dy)

    # In side view, when sd * fd > 0 (far arm), Figure._arms_side enforces f_ang >= u_ang + 6 deg.
    # Choosing bend_sign = +1 ensures u_rad = base_ang - alpha => f_rad > u_rad (zero clamp drift!).
    eff_bend = 1 if (vw == "side" and (sd * fd) > 0) else (1 if bend_sign >= 0 else -1)
    u_rad = base_ang - eff_bend * alpha
    ex = sx + dir_x * ul * math.sin(u_rad)
    ey = sy + ul * math.cos(u_rad)
    f_rad = math.atan2(dir_x * (sx + dx - ex), (sy + dy - ey))

    u_world_deg = math.degrees(u_rad)
    f_world_deg = math.degrees(f_rad)

    # Unwrap f_world_deg near u_world_deg so angular difference is continuous
    while f_world_deg - u_world_deg > 180.0:
        f_world_deg -= 360.0
    while f_world_deg - u_world_deg < -180.0:
        f_world_deg += 360.0

    if vw == "side":
        if (sd * fd) > 0 and f_world_deg < u_world_deg + 7.0:
            f_world_deg = u_world_deg + 7.0
        elif abs(f_world_deg - u_world_deg) < 7.0:
            f_world_deg = u_world_deg + (7.0 if eff_bend >= 0 else -7.0)
        sgn = sd * fd
        upper_deg = u_world_deg * sgn
        fore_deg = f_world_deg * sgn
    else:
        upper_deg = u_world_deg
        fore_deg = f_world_deg

    clamped_world = _local_to_world(
        sx + dx, sy + dy,
        px=px_f, py=py_f, scale=sc_f, flip=flip,
        tilt_deg=tilt_deg, tilt_piv=piv, dy_child=dy_child,
    )

    # Verify exact FK world palm for the solved angles
    solved_palm_world = clamped_world
    if arm is not None:
        orig_u, orig_f = arm.upper, arm.fore
        arm.upper, arm.fore = upper_deg, fore_deg
        fk_v = _compute_figure_arm_fk_local(fig, arm, view=vw, facing=fd)
        arm.upper, arm.fore = orig_u, orig_f
        solved_palm_world = _local_to_world(
            *fk_v["palm_local"],
            px=px_f, py=py_f, scale=sc_f, flip=flip,
            tilt_deg=tilt_deg, tilt_piv=piv, dy_child=dy_child,
        )

    return {
        "upper_deg": upper_deg,
        "fore_deg": fore_deg,
        "reached": reached,
        "clamped_world": clamped_world,
        "solved_palm_world": solved_palm_world,
    }


def _strip_all_or_hand_weapons(fig: Any, arm_index: Optional[int] = None, strip_all: bool = True) -> None:
    """Clear `.hold` from arms so no duplicate static weapon remains in hand."""
    arms = getattr(fig, "arms", None)
    if not isinstance(arms, (list, tuple)):
        return
    for i, a in enumerate(arms):
        if strip_all or (arm_index is not None and i == arm_index):
            if getattr(a, "hold", None):
                a.hold = None
                if getattr(a, "hand", None) in ("grip", None):
                    a.hand = "fist"


def _redraw_figure_arms(fig: Any, view: str = "side") -> None:
    """Clear arm/hand layers on `Figure` and re-execute the view-appropriate arm renderer."""
    vw = _norm_view(view)
    layers = getattr(fig, "layers", None)
    if not isinstance(layers, dict):
        return
    for lk in ("arms_back", "arms", "hands"):
        if lk in layers:
            layers[lk] = []
    if vw == "side" and callable(getattr(fig, "_arms_side", None)):
        fig._arms_side()
    elif vw == "3/4" and callable(getattr(fig, "_arms_tq", None)):
        fig._arms_tq()
    elif callable(getattr(fig, "_arms", None)):
        fig._arms()


def apply_fk_arm_pose(
    char_obj: Any,
    view: str = "side",
    facing: int = 1,
    hand: str = "right",
    upper_deg: Optional[float] = None,
    fore_deg: Optional[float] = None,
    hand_pose: str = "fist",
    strip_weapons: bool = True,
    retract_back_arms: bool = False,
) -> Dict[str, Any]:
    """Pose a character's actual `Figure` arm in place, redraw arms, and return exact FK world anchor."""
    fig = _extract_primary_figure(char_obj)
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    if fig is None or not getattr(fig, "arms", None):
        return {}

    if strip_weapons:
        _strip_all_or_hand_weapons(fig, strip_all=True)

    if retract_back_arms and len(fig.arms) > 2:
        front_only = [a for a in fig.arms if not getattr(a, "back", False)]
        if len(front_only) >= 2:
            fig.arms = front_only[:2]

    arm, arm_idx = _select_primary_arm(fig, hand=hand, view=vw, facing=fd)
    if arm is not None:
        if upper_deg is not None:
            arm.upper = float(upper_deg)
        if fore_deg is not None:
            arm.fore = float(fore_deg)
        arm.hand = hand_pose
        arm.hold = None

    _redraw_figure_arms(fig, view=vw)

    px = _safe_float(getattr(fig, "px", 0.0), 0.0)
    py = _safe_float(getattr(fig, "py", 0.0), 0.0)
    ps = _safe_float(getattr(fig, "ps", 1.0), 1.0)
    pf = bool(getattr(fig, "pf", False))
    tilt_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0)
    pose_str = getattr(fig, "pose", "stand")
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(fig, "age", "adult")
    dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0

    fk = _compute_figure_arm_fk_local(fig, arm, view=vw, facing=fd)
    s_w = _local_to_world(*fk["shoulder_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    e_w = _local_to_world(*fk["elbow_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    w_w = _local_to_world(*fk["wrist_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    p_w = _local_to_world(*fk["palm_local"], px, py, ps, pf, tilt_deg, piv, dy_child)

    return {
        "arm_index": arm_idx,
        "hand": hand,
        "view": vw,
        "facing": fd,
        "upper_deg": float(arm.upper),
        "fore_deg": float(arm.fore),
        "hand_pose": hand_pose,
        "is_far": fk["is_far"],
        "shoulder": s_w,
        "elbow": e_w,
        "wrist": w_w,
        "palm": p_w,
        "x": p_w[0],
        "y": p_w[1],
        "wrist_x": w_w[0],
        "wrist_y": w_w[1],
        "hand_angle_deg": math.degrees(math.atan2(w_w[1] - e_w[1], w_w[0] - e_w[0])),
        "shoulder_local": fk["shoulder_local"],
        "elbow_local": fk["elbow_local"],
        "wrist_local": fk["wrist_local"],
        "palm_local": fk["palm_local"],
    }


def compute_synced_hand_anchor(
    canon: str,
    view: str = "side",
    facing: int = 1,
    hand: str = "right",
    phase: float = 0.5,
    action: str = "throw",
    *,
    px: float = 340.0,
    py: float = 285.0,
    scale: float = 0.36,
    flip: bool = False,
    figure: Any = None,
    upper_deg: Optional[float] = None,
    fore_deg: Optional[float] = None,
) -> Dict[str, Any]:
    """Compute exact FK hand/wrist/palm anchor coordinates for a canon deity/hero.

    Works either against a live `figure` instance (reading its exact shoulder width,
    arm lengths, `px`/`py`/`ps`/`pf`, and torso `tilt`) or by instantiating the
    canon character from `kit_registry` on demand.

    Returns a dictionary with:
      - `x`, `y`: world-space palm grip coordinates
      - `wrist_x`, `wrist_y`: world-space wrist joint coordinates
      - `shoulder`, `elbow`, `wrist`, `palm`: `(x, y)` world tuples
      - `hand_angle_deg`: forearm/hand direction in degrees
      - `upper_deg`, `fore_deg`, `hand_pose`: FK arm angles & hand state
      - `canon`, `view`, `facing`, `hand`, `phase`, `action`, `is_far`
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ph = _clamp01(phase, 0.5)

    fig = _extract_primary_figure(figure) if figure is not None else None
    if fig is None:
        char_obj = _build_canon_character(canon, view=vw, facing=fd, halo=False, uid=_next_uid("anc"))
        _safe_place_character(char_obj, px, py, scale=scale, flip=flip)
        fig = _extract_primary_figure(char_obj)
    else:
        # Respect live placement if set
        if hasattr(fig, "px") and hasattr(fig, "ps"):
            px = _safe_float(getattr(fig, "px", px), px)
            py = _safe_float(getattr(fig, "py", py), py)
            scale = _safe_float(getattr(fig, "ps", scale), scale)
            flip = bool(getattr(fig, "pf", flip))

    arm, arm_idx = _select_primary_arm(fig, hand=hand, view=vw, facing=fd)
    sd = int(getattr(arm, "sd", -fd if vw == "side" else -1)) if arm is not None else -1
    u_calc, f_calc, h_pose = _action_arm_angles(action, ph, vw, fd, sd)
    u_use = u_calc if upper_deg is None else float(upper_deg)
    f_use = f_calc if fore_deg is None else float(fore_deg)

    if arm is not None:
        # Temporarily evaluate FK without mutating external figure unless requested
        orig_u, orig_f = arm.upper, arm.fore
        arm.upper, arm.fore = u_use, f_use
        fk = _compute_figure_arm_fk_local(fig, arm, view=vw, facing=fd)
        arm.upper, arm.fore = orig_u, orig_f
    else:
        # Pure kinematic fallback
        sx, sy = 540.0, 982.0
        ex = sx + fd * 200.0 * math.sin(math.radians(u_use))
        ey = sy + 200.0 * math.cos(math.radians(u_use))
        wx = ex + fd * 198.0 * math.sin(math.radians(f_use))
        wy = ey + 198.0 * math.cos(math.radians(f_use))
        fk = {
            "shoulder_local": (sx, sy),
            "elbow_local": (ex, ey),
            "wrist_local": (wx, wy),
            "palm_local": (wx + (wx - ex) * 0.15, wy + (wy - ey) * 0.15),
            "is_far": False,
        }

    tilt_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0) if fig is not None else 0.0
    pose_str = getattr(fig, "pose", "stand") if fig is not None else "stand"
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(fig, "age", "adult") if fig is not None else "adult"
    dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0

    s_w = _local_to_world(*fk["shoulder_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
    e_w = _local_to_world(*fk["elbow_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
    w_w = _local_to_world(*fk["wrist_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
    p_w = _local_to_world(*fk["palm_local"], px, py, scale, flip, tilt_deg, piv, dy_child)

    return {
        "canon": str(canon or "vishnu").strip().lower(),
        "view": vw,
        "facing": fd,
        "hand": hand,
        "phase": ph,
        "action": action,
        "arm_index": arm_idx,
        "upper_deg": u_use,
        "fore_deg": f_use,
        "hand_pose": h_pose,
        "is_far": bool(fk.get("is_far", False)),
        "shoulder": s_w,
        "elbow": e_w,
        "wrist": w_w,
        "palm": p_w,
        "x": p_w[0],
        "y": p_w[1],
        "wrist_x": w_w[0],
        "wrist_y": w_w[1],
        "hand_angle_deg": math.degrees(math.atan2(w_w[1] - e_w[1], w_w[0] - e_w[0])),
    }


# ---------------------------------------------------------------------------
# 6. CHARACTER BUILDERS & WARM-CRAYON WEAPON ARTWORK
# ---------------------------------------------------------------------------


def _build_canon_character(
    canon_name: str,
    view: str = "side",
    facing: int = 1,
    halo: bool = False,
    uid: str = "whs_ch",
    expression: str = "fierce",
) -> Any:
    import kit_registry

    vw = _norm_view(view)
    key = str(canon_name or "vishnu").strip().lower()
    try:
        builder = kit_registry.get_character(key)
    except (KeyError, ValueError, TypeError):
        builder = kit_registry.get_character("vishnu")

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    desired: Dict[str, Any] = {
        "uid": uid,
        "view": vw,
        "facing": facing,
        "halo": bool(halo),
        "hide_hand_weapon": True,
    }
    if "em" in params:
        desired["em"] = expression

    call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
    return builder(**call_kw)


def _safe_place_character(char_obj: Any, x: float, y: float, scale: float = 0.36, flip: bool = False) -> Any:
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


def _extract_svg(char_obj: Any) -> str:
    fn = getattr(char_obj, "svg", None)
    return str(fn()) if callable(fn) else str(char_obj)


def _render_weapon_svg(
    policy_info: Dict[str, Any],
    cx: float,
    cy: float,
    deg: float,
    sc: float,
    tag: str,
    spin_deg: float = 0.0,
    glow: float = 0.85,
    alpha: float = 1.0,
) -> str:
    """Render warm-crayon artwork for any weapon family in `WEAPON_RETURN_POLICY`.

    Coordinate convention (strict zero-float / zero-reversed-handle guarantee):
      - Local origin `(0, 0)` is the EXACT palm grip anchor.
      - Striking tip / blade / mace-head / arrowhead / bow-aim points along `+X`.
      - Pommel / butt-cap extends cleanly along `-X`.
    """
    fam = policy_info["family"]
    c1 = policy_info["primary_color"]
    c_aura = policy_info["aura_color"]
    c_trail = policy_info["trail_color"]
    cx = _safe_float(cx, 0.0)
    cy = _safe_float(cy, 0.0)
    deg = _safe_float(deg, 0.0)
    sc = max(0.15, _safe_float(sc, 1.0))
    spin_deg = _safe_float(spin_deg, 0.0)
    glow = _clamp01(glow, 0.85)
    alpha = _clamp01(alpha, 1.0)
    sw = max(1.3, 2.2 * sc)
    op_attr = f' opacity="{alpha:.2f}"' if alpha < 0.99 else ""

    if fam == "chakra":
        r_out = 38.0 * sc
        r_in = 25.5 * sc
        r_hub = 11.5 * sc
        pts = []
        n = 12
        for i in range(n):
            a0 = (i / n) * math.tau
            a1 = ((i + 0.35) / n) * math.tau
            a2 = ((i + 0.72) / n) * math.tau
            pts.append(f"{_fmt(math.cos(a0) * r_in)},{_fmt(math.sin(a0) * r_in)}")
            pts.append(f"{_fmt(math.cos(a1) * r_out)},{_fmt(math.sin(a1) * r_out)}")
            pts.append(f"{_fmt(math.cos(a2) * r_in)},{_fmt(math.sin(a2) * r_in)}")
        spokes = "".join(
            f'<line x1="{_fmt(math.cos(i * math.pi / 4) * r_hub)}" y1="{_fmt(math.sin(i * math.pi / 4) * r_hub)}" '
            f'x2="{_fmt(math.cos(i * math.pi / 4) * r_in * 0.8)}" y2="{_fmt(math.sin(i * math.pi / 4) * r_in * 0.8)}" '
            f'stroke="{GOLD_DEEP}" stroke-width="{max(1.1, 2.0 * sc):.1f}"/>'
            for i in range(8)
        )
        return (
            f'<defs><radialGradient id="{tag}_ck" cx="50%" cy="50%" r="55%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
            f'<stop offset="52%" stop-color="{c1}"/>'
            f'<stop offset="100%" stop-color="{c_aura}"/></radialGradient></defs>'
            f'<g class="whs-chakra" transform="translate({_fmt(cx)} {_fmt(cy)})"{op_attr}>'
            f'<circle cx="0" cy="0" r="{_fmt(r_out * 1.44)}" fill="{c_aura}" opacity="{min(0.36, 0.16 + 0.18 * glow):.2f}"/>'
            f'<circle cx="0" cy="0" r="{_fmt(r_out * 1.16)}" fill="{c_trail}" opacity="{min(0.52, 0.24 + 0.22 * glow):.2f}"/>'
            f'<g transform="rotate({(deg + spin_deg):.1f})">'
            f'<polygon points="{" ".join(pts)}" fill="url(#{tag}_ck)" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{_fmt(r_in * 0.82)}" fill="none" stroke="{VERMILION}" stroke-width="{max(1.2, 2.0 * sc):.1f}" stroke-dasharray="5 3"/>'
            f'{spokes}'
            f'<circle cx="0" cy="0" r="{_fmt(r_hub)}" fill="{WARM_CREAM}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<circle cx="0" cy="0" r="{_fmt(r_hub * 0.48)}" fill="{FLAME_WARM}"/>'
            f'</g></g>'
        )

    if fam == "spear":
        is_vasavi = policy_info["weapon"] == "vasavi_shakti"
        sh_len = 176.0 * sc
        tip_x = sh_len * 0.56
        butt_x = -sh_len * 0.44
        sw_s = 6.2 * sc
        return (
            f'<defs><linearGradient id="{tag}_sp" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{GOLD_DEEP}"/>'
            f'<stop offset="55%" stop-color="{c1}"/>'
            f'<stop offset="100%" stop-color="{SOLAR_HALO}"/></linearGradient></defs>'
            f'<g class="whs-spear" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<ellipse cx="{_fmt(tip_x + 26 * sc)}" cy="0" rx="{_fmt(56 * sc)}" ry="{_fmt(20 * sc)}" fill="{c_aura}" opacity="{min(0.42, 0.18 + 0.20 * glow):.2f}"/>'
            f'<rect x="{_fmt(butt_x)}" y="{_fmt(-sw_s * 0.5)}" width="{_fmt(sh_len)}" height="{_fmt(sw_s)}" rx="{_fmt(sw_s * 0.4)}" '
            f'fill="url(#{tag}_sp)" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<rect x="{_fmt(-16 * sc)}" y="{_fmt(-sw_s * 0.82)}" width="{_fmt(32 * sc)}" height="{_fmt(sw_s * 1.64)}" rx="{_fmt(2.5 * sc)}" '
            f'fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<polygon points="{_fmt(butt_x)},{_fmt(-sw_s * 0.65)} {_fmt(butt_x - 15 * sc)},0 {_fmt(butt_x)},{_fmt(sw_s * 0.65)}" '
            f'fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<ellipse cx="{_fmt(tip_x)}" cy="0" rx="{_fmt(8 * sc)}" ry="{_fmt(12.5 * sc)}" fill="{SAFFRON}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{_fmt(tip_x + 3 * sc)},{_fmt(-6 * sc)} '
            f'C{_fmt(tip_x + 18 * sc)},{_fmt((-22 if is_vasavi else -18) * sc)} {_fmt(tip_x + 46 * sc)},{_fmt(-15 * sc)} {_fmt(tip_x + 76 * sc)},0 '
            f'C{_fmt(tip_x + 46 * sc)},{_fmt(15 * sc)} {_fmt(tip_x + 18 * sc)},{_fmt((22 if is_vasavi else 18) * sc)} {_fmt(tip_x + 3 * sc)},{_fmt(6 * sc)} Z" '
            f'fill="url(#{tag}_sp)" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{_fmt(tip_x + 8 * sc)}" y1="0" x2="{_fmt(tip_x + 64 * sc)}" y2="0" stroke="{SOLAR_HALO}" stroke-width="{max(1.4, 2.2 * sc):.1f}" stroke-linecap="round"/>'
            + (
                f'<path d="M{_fmt(tip_x - 6 * sc)},{_fmt(-11 * sc)} L{_fmt(tip_x - 22 * sc)},{_fmt(-22 * sc)} L{_fmt(tip_x + 6 * sc)},{_fmt(-13 * sc)} Z" '
                f'fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
                f'<path d="M{_fmt(tip_x - 6 * sc)},{_fmt(11 * sc)} L{_fmt(tip_x - 22 * sc)},{_fmt(22 * sc)} L{_fmt(tip_x + 6 * sc)},{_fmt(13 * sc)} Z" '
                f'fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
                if is_vasavi else ""
            )
            + "</g>"
        )

    if fam == "vajra":
        return (
            f'<g class="whs-vajra" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<ellipse cx="0" cy="0" rx="{_fmt(74 * sc)}" ry="{_fmt(28 * sc)}" fill="{c_aura}" opacity="{min(0.40, 0.16 + 0.20 * glow):.2f}"/>'
            f'<rect x="{_fmt(-16 * sc)}" y="{_fmt(-7.5 * sc)}" width="{_fmt(32 * sc)}" height="{_fmt(15 * sc)}" rx="{_fmt(5.5 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            + "".join(
                f'<path d="M{_fmt(sgn * 15 * sc)},{_fmt(-6 * sc)} Q{_fmt(sgn * 42 * sc)},{_fmt(-23 * sc)} {_fmt(sgn * 62 * sc)},0 '
                f'Q{_fmt(sgn * 42 * sc)},{_fmt(23 * sc)} {_fmt(sgn * 15 * sc)},{_fmt(6 * sc)} Z" '
                f'fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
                f'<line x1="{_fmt(sgn * 17 * sc)}" y1="0" x2="{_fmt(sgn * 56 * sc)}" y2="0" stroke="{SOLAR_HALO}" stroke-width="{max(1.3, 2.1 * sc):.1f}"/>'
                for sgn in (-1, 1)
            )
            + "</g>"
        )

    if fam == "trident":
        sh_len = 180.0 * sc
        tip_x = sh_len * 0.56
        butt_x = -sh_len * 0.44
        sw_s = 6.4 * sc
        return (
            f'<g class="whs-trishula" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<rect x="{_fmt(butt_x)}" y="{_fmt(-sw_s * 0.5)}" width="{_fmt(sh_len)}" height="{_fmt(sw_s)}" rx="{_fmt(3 * sc)}" fill="{WOOD_MID}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<rect x="{_fmt(-16 * sc)}" y="{_fmt(-sw_s * 0.80)}" width="{_fmt(32 * sc)}" height="{_fmt(sw_s * 1.60)}" rx="{_fmt(2.6 * sc)}" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
            f'<circle cx="{_fmt(butt_x)}" cy="0" r="{_fmt(5.0 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
            f'<ellipse cx="{_fmt(tip_x - 3 * sc)}" cy="0" rx="{_fmt(6.5 * sc)}" ry="{_fmt(11.0 * sc)}" fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<path d="M{_fmt(tip_x - 3 * sc)},{_fmt(-7 * sc)} Q{_fmt(tip_x + 20 * sc)},{_fmt(-10 * sc)} {_fmt(tip_x + 56 * sc)},0 '
            f'Q{_fmt(tip_x + 20 * sc)},{_fmt(10 * sc)} {_fmt(tip_x - 3 * sc)},{_fmt(7 * sc)} Z" fill="{c1}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            + "".join(
                f'<path d="M{_fmt(tip_x - 2 * sc)},{_fmt(sgn * 4 * sc)} C{_fmt(tip_x + 8 * sc)},{_fmt(sgn * 30 * sc)} {_fmt(tip_x + 34 * sc)},{_fmt(sgn * 30 * sc)} {_fmt(tip_x + 44 * sc)},{_fmt(sgn * 16 * sc)} '
                f'C{_fmt(tip_x + 28 * sc)},{_fmt(sgn * 20 * sc)} {_fmt(tip_x + 14 * sc)},{_fmt(sgn * 16 * sc)} {_fmt(tip_x + 6 * sc)},{_fmt(sgn * 3 * sc)} Z" '
                f'fill="{c1}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
                for sgn in (-1, 1)
            )
            + "</g>"
        )

    if fam == "gada":
        # Delegate to museum-grade v98 unique Gada artwork in propslib.py when available!
        # In propslib.py, origin (0,0) = exact hand grip and mace head points UP (-Y).
        # Rotating +90 deg maps -Y -> +X so (0,0) remains dead-center in palm with +X = mace head.
        w_key = str(policy_info.get("weapon", "hanuman_gada")).strip().lower()
        if w_key in ("duryodhana_gada", "bhima_gada", "kaumodaki", "hanuman_gada"):
            try:
                import propslib as _propslib
                fn_g = _propslib.PROPS.get(w_key)
                if callable(fn_g):
                    g_sc = 0.44 * sc
                    return (
                        f'<g class="whs-gada whs-gada-{_xml_escape(w_key)}" '
                        f'transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f}) rotate(90) scale({g_sc:.3f})"{op_attr}>'
                        f'{fn_g(None)}'
                        f'</g>'
                    )
            except Exception:
                pass
        # Fallback: Grip wrap strictly centered at x=0, pommel along -X, mace head along +X
        return (
            f'<g class="whs-gada" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<path d="M{_fmt(-36 * sc)},{_fmt(-4.8 * sc)} L{_fmt(68 * sc)},{_fmt(-7.8 * sc)} L{_fmt(68 * sc)},{_fmt(7.8 * sc)} L{_fmt(-36 * sc)},{_fmt(4.8 * sc)} Z" '
            f'fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<circle cx="{_fmt(-38 * sc)}" cy="0" r="{_fmt(6.5 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<rect x="{_fmt(-15 * sc)}" y="{_fmt(-6.8 * sc)}" width="{_fmt(30 * sc)}" height="{_fmt(13.6 * sc)}" rx="{_fmt(3 * sc)}" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
            f'<circle cx="{_fmt(88 * sc)}" cy="0" r="{_fmt(26 * sc)}" fill="{c1}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{_fmt(76 * sc)},{_fmt(-18 * sc)} Q{_fmt(88 * sc)},0 {_fmt(76 * sc)},{_fmt(18 * sc)}" fill="none" stroke="{GOLD_DEEP}" stroke-width="{max(1.1, 1.8 * sc):.1f}"/>'
            f'<path d="M{_fmt(96 * sc)},{_fmt(-19 * sc)} Q{_fmt(104 * sc)},0 {_fmt(96 * sc)},{_fmt(19 * sc)}" fill="none" stroke="{GOLD_DEEP}" stroke-width="{max(1.1, 1.8 * sc):.1f}"/>'
            f'<polygon points="{_fmt(112 * sc)},{_fmt(-8.5 * sc)} {_fmt(126 * sc)},0 {_fmt(112 * sc)},{_fmt(8.5 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'</g>'
        )

    if fam == "sword":
        # Hilt grip centered at x=0, pommel at -X, crossguard at +14*sc, curved blade along +X
        return (
            f'<g class="whs-sword" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<circle cx="{_fmt(-18 * sc)}" cy="0" r="{_fmt(6.5 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<rect x="{_fmt(-14 * sc)}" y="{_fmt(-5.2 * sc)}" width="{_fmt(28 * sc)}" height="{_fmt(10.4 * sc)}" rx="{_fmt(3 * sc)}" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<rect x="{_fmt(12 * sc)}" y="{_fmt(-16 * sc)}" width="{_fmt(8 * sc)}" height="{_fmt(32 * sc)}" rx="{_fmt(3 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{_fmt(20 * sc)},{_fmt(-7 * sc)} Q{_fmt(78 * sc)},{_fmt(-10 * sc)} {_fmt(134 * sc)},{_fmt(-14 * sc)} L{_fmt(148 * sc)},{_fmt(-2 * sc)} '
            f'Q{_fmt(82 * sc)},{_fmt(11 * sc)} {_fmt(20 * sc)},{_fmt(8 * sc)} Z" fill="{STEEL_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{_fmt(26 * sc)},{_fmt(-2 * sc)} Q{_fmt(82 * sc)},{_fmt(-4 * sc)} {_fmt(136 * sc)},{_fmt(-7 * sc)}" fill="none" stroke="{WARM_CREAM}" stroke-width="{max(1.0, 1.7 * sc):.1f}" opacity="0.82"/>'
            f'</g>'
        )

    if fam == "axe":
        # Parashu battle-axe: haft grip centered at x=0, crescent axe blade at +X
        return (
            f'<g class="whs-axe" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<rect x="{_fmt(-48 * sc)}" y="{_fmt(-4.8 * sc)}" width="{_fmt(148 * sc)}" height="{_fmt(9.6 * sc)}" rx="{_fmt(3.5 * sc)}" fill="{WOOD_MID}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<rect x="{_fmt(-15 * sc)}" y="{_fmt(-6.6 * sc)}" width="{_fmt(30 * sc)}" height="{_fmt(13.2 * sc)}" rx="{_fmt(3 * sc)}" fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
            f'<circle cx="{_fmt(-50 * sc)}" cy="0" r="{_fmt(6.0 * sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
            f'<path d="M{_fmt(72 * sc)},{_fmt(-5 * sc)} C{_fmt(84 * sc)},{_fmt(-36 * sc)} {_fmt(118 * sc)},{_fmt(-38 * sc)} {_fmt(124 * sc)},{_fmt(-14 * sc)} '
            f'Q{_fmt(112 * sc)},{_fmt(-18 * sc)} {_fmt(98 * sc)},{_fmt(-4 * sc)} Z" fill="{STEEL_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(74 * sc)},{_fmt(5 * sc)} L{_fmt(104 * sc)},{_fmt(16 * sc)} L{_fmt(96 * sc)},{_fmt(5 * sc)} Z" fill="{c1}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<polygon points="{_fmt(98 * sc)},{_fmt(-5 * sc)} {_fmt(116 * sc)},0 {_fmt(98 * sc)},{_fmt(5 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'</g>'
        )

    if fam == "bow":
        # Delegate to museum-grade v98 unique Bow artwork in weapon_archery.py when available!
        w_key = str(policy_info.get("weapon", "kodanda")).strip().lower()
        archery_key = "sharnga" if w_key == "sharanga" else w_key
        if archery_key in (
            "gandiva", "vijaya", "kodanda", "sharnga", "pinaka",
            "gangeya_bow", "acharya_bow", "raudra_bow", "shweta_bow", "uttara_bow",
        ):
            try:
                import weapon_archery as _wa
                bow_svg = _wa.render_celestial_bow(
                    bow_name=archery_key, cx=cx, cy=cy, angle_deg=deg,
                    scale=0.58 * sc, draw_amt=0.0, facing=1, string_locked=False,
                )
                if bow_svg:
                    return f'<g class="whs-bow whs-bow-{_xml_escape(archery_key)}"{op_attr}>{bow_svg}</g>'
            except Exception:
                pass
        # Fallback: Divine recurve bow (Kodanda/Gandiva/Sharnga/Pinaka): riser grip centered at x=0, belly facing +X
        return (
            f'<g class="whs-bow" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<line x1="{_fmt(-30 * sc)}" y1="{_fmt(-88 * sc)}" x2="{_fmt(-30 * sc)}" y2="{_fmt(88 * sc)}" stroke="{WARM_CREAM}" stroke-width="{max(1.3, 2.2 * sc):.1f}"/>'
            f'<path d="M{_fmt(-30 * sc)},{_fmt(-88 * sc)} C{_fmt(14 * sc)},{_fmt(-72 * sc)} {_fmt(22 * sc)},{_fmt(-28 * sc)} {_fmt(4 * sc)},0 '
            f'C{_fmt(22 * sc)},{_fmt(28 * sc)} {_fmt(14 * sc)},{_fmt(72 * sc)} {_fmt(-30 * sc)},{_fmt(88 * sc)}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(11.5 * sc)}" stroke-linecap="round"/>'
            f'<path d="M{_fmt(-30 * sc)},{_fmt(-88 * sc)} C{_fmt(14 * sc)},{_fmt(-72 * sc)} {_fmt(22 * sc)},{_fmt(-28 * sc)} {_fmt(4 * sc)},0 '
            f'C{_fmt(22 * sc)},{_fmt(28 * sc)} {_fmt(14 * sc)},{_fmt(72 * sc)} {_fmt(-30 * sc)},{_fmt(88 * sc)}" '
            f'fill="none" stroke="{c1}" stroke-width="{_fmt(7.2 * sc)}" stroke-linecap="round"/>'
            f'<rect x="{_fmt(-5 * sc)}" y="{_fmt(-14 * sc)}" width="{_fmt(14 * sc)}" height="{_fmt(28 * sc)}" rx="{_fmt(3.5 * sc)}" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
            f'<circle cx="{_fmt(-30 * sc)}" cy="{_fmt(-88 * sc)}" r="{_fmt(4.5 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
            f'<circle cx="{_fmt(-30 * sc)}" cy="{_fmt(88 * sc)}" r="{_fmt(4.5 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
            f'</g>'
        )

    if fam == "nagapasha":
        return (
            f'<g class="whs-nagapasha" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
            f'<path d="M{_fmt(-64 * sc)},{_fmt(4 * sc)} Q{_fmt(-32 * sc)},{_fmt(-26 * sc)} 0,0 Q{_fmt(32 * sc)},{_fmt(26 * sc)} {_fmt(62 * sc)},{_fmt(-2 * sc)}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(14.5 * sc)}" stroke-linecap="round"/>'
            f'<path d="M{_fmt(-64 * sc)},{_fmt(4 * sc)} Q{_fmt(-32 * sc)},{_fmt(-26 * sc)} 0,0 Q{_fmt(32 * sc)},{_fmt(26 * sc)} {_fmt(62 * sc)},{_fmt(-2 * sc)}" '
            f'fill="none" stroke="{JADE_MID}" stroke-width="{_fmt(10.5 * sc)}" stroke-linecap="round"/>'
            f'<path d="M{_fmt(-64 * sc)},{_fmt(4 * sc)} Q{_fmt(-32 * sc)},{_fmt(-26 * sc)} 0,0 Q{_fmt(32 * sc)},{_fmt(26 * sc)} {_fmt(62 * sc)},{_fmt(-2 * sc)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(4.0 * sc)}" stroke-dasharray="10 6" stroke-linecap="round"/>'
            f'<path d="M{_fmt(52 * sc)},{_fmt(-15 * sc)} Q{_fmt(76 * sc)},{_fmt(-18 * sc)} {_fmt(84 * sc)},{_fmt(-2 * sc)} '
            f'Q{_fmt(76 * sc)},{_fmt(16 * sc)} {_fmt(52 * sc)},{_fmt(13 * sc)} Z" fill="{JADE_DEEP}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<ellipse cx="{_fmt(68 * sc)}" cy="{_fmt(-2 * sc)}" rx="{_fmt(14 * sc)}" ry="{_fmt(10 * sc)}" fill="{JADE_MID}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<circle cx="{_fmt(73 * sc)}" cy="{_fmt(-5 * sc)}" r="{_fmt(3.2 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(0.8, 1.0 * sc):.1f}"/>'
            f'<path d="M{_fmt(82 * sc)},{_fmt(-2 * sc)} L{_fmt(94 * sc)},{_fmt(-6 * sc)} M{_fmt(82 * sc)},{_fmt(-2 * sc)} L{_fmt(94 * sc)},{_fmt(3 * sc)}" '
            f'stroke="{VERMILION}" stroke-width="{max(1.2, 1.8 * sc):.1f}" stroke-linecap="round"/>'
            f'</g>'
        )

    # Default: celestial arrow
    return (
        f'<g class="whs-arrow" transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({deg:.1f})"{op_attr}>'
        f'<line x1="{_fmt(-58 * sc)}" y1="0" x2="{_fmt(54 * sc)}" y2="0" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(5.2 * sc)}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(-58 * sc)}" y1="0" x2="{_fmt(54 * sc)}" y2="0" stroke="{INK}" stroke-width="{_fmt(1.6 * sc)}" stroke-linecap="round"/>'
        f'<polygon points="{_fmt(48 * sc)},{_fmt(-9 * sc)} {_fmt(74 * sc)},0 {_fmt(48 * sc)},{_fmt(9 * sc)}" fill="{SOLAR_HALO}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
        f'<polygon points="{_fmt(-58 * sc)},0 {_fmt(-72 * sc)},{_fmt(-11 * sc)} {_fmt(-44 * sc)},{_fmt(-4 * sc)}" fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
        f'<polygon points="{_fmt(-58 * sc)},0 {_fmt(-72 * sc)},{_fmt(11 * sc)} {_fmt(-44 * sc)},{_fmt(4 * sc)}" fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
        f'</g>'
    )

# ---------------------------------------------------------------------------
# 7. FX LAYERS: TRAIL, IMPACT BURST, CATCH FLASH & ONE-WAY CELESTIAL DISSOLVE
# ---------------------------------------------------------------------------


def _trail_arc_svg(
    pts: List[Tuple[float, float]],
    aura_col: str,
    trail_col: str,
    sc: float,
    alpha: float = 0.85,
) -> str:
    if len(pts) < 2 or alpha <= 0.03:
        return ""
    d_path = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)
    return (
        f'<g class="whs-trail" opacity="{_clamp(alpha, 0.0, 1.0):.2f}">'
        f'<path d="{d_path}" fill="none" stroke="{aura_col}" stroke-width="{_fmt(18.0 * sc)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.40"/>'
        f'<path d="{d_path}" fill="none" stroke="{trail_col}" stroke-width="{_fmt(9.5 * sc)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>'
        f'<path d="{d_path}" fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(3.8 * sc)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>'
        f'</g>'
    )


def _impact_burst_svg(cx: float, cy: float, intensity: float, sc: float, aura_col: str, trail_col: str) -> str:
    if intensity <= 0.04:
        return ""
    imp = _clamp01(intensity)
    r_out = (88.0 + 54.0 * imp) * sc
    r_in = (34.0 + 20.0 * imp) * sc
    pts = []
    n_rays = 12
    for i in range(n_rays * 2):
        a = (i / (n_rays * 2)) * math.tau
        r = r_out * (1.0 if i % 4 == 0 else 0.78) if i % 2 == 0 else r_in
        pts.append(f"{_fmt(cx + math.cos(a) * r)},{_fmt(cy + math.sin(a) * r)}")
    return (
        f'<g class="whs-impact" opacity="{min(0.95, 0.35 + 0.65 * imp):.2f}">'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_out * 1.15)}" fill="none" stroke="{aura_col}" stroke-width="{_fmt(7.5 * sc)}" opacity="{0.65 * imp:.2f}"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_out * 0.80)}" fill="none" stroke="{trail_col}" stroke-width="{_fmt(4.2 * sc)}" stroke-dasharray="18 10" opacity="{0.82 * imp:.2f}"/>'
        f'<polygon points="{" ".join(pts)}" fill="{trail_col}" stroke="{INK}" stroke-width="{max(1.2, 2.0 * sc):.1f}" stroke-linejoin="round" opacity="0.90"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_in * 0.65)}" fill="{SOLAR_HALO}" opacity="0.95"/>'
        f'</g>'
    )


def _warm_gold_catch_flash_svg(hx: float, hy: float, intensity: float, sc: float) -> str:
    """Warm-gold 4-point starburst & concentric catch ring when an auto-return weapon snaps into the palm."""
    if intensity <= 0.04:
        return ""
    imp = _clamp01(intensity)
    r_ring = (48.0 + 44.0 * imp) * sc
    r_star = (56.0 + 26.0 * imp) * sc
    r_mid = 14.0 * sc
    star_pts = []
    for i in range(8):
        a = i * math.pi / 4.0
        r = r_star if i % 2 == 0 else r_mid
        star_pts.append(f"{_fmt(hx + math.cos(a) * r)},{_fmt(hy + math.sin(a) * r)}")
    return (
        f'<g class="whs-catch-flash" opacity="{min(0.96, imp):.2f}">'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_ring)}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(6.5 * sc)}" opacity="{0.78 * imp:.2f}"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_ring * 0.68)}" fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(3.5 * sc)}" stroke-dasharray="14 8" opacity="{0.86 * imp:.2f}"/>'
        f'<polygon points="{" ".join(star_pts)}" fill="{SOLAR_HALO}" stroke="{GOLD_DEEP}" stroke-width="{max(1.2, 1.8 * sc):.1f}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(16.0 * sc)}" fill="{WARM_CREAM}" opacity="0.94"/>'
        f'</g>'
    )


def _one_way_dissolve_motes_svg(tx: float, ty: float, progress: float, sc: float, aura_col: str, trail_col: str) -> str:
    """Ascending celestial dissolve motes & warm ember wisps for single-use one-way weapons (e.g. Vasavi Shakti)."""
    p = _clamp01(progress)
    if p <= 0.02:
        return ""
    fade = 1.0 - 0.55 * p
    parts = [f'<g class="whs-oneway-dissolve" opacity="{fade:.2f}">']
    # Rising radiant pillar wisps
    parts.append(
        f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty - 32 * p * sc)}" rx="{_fmt((48 + 38 * p) * sc)}" ry="{_fmt((64 + 48 * p) * sc)}" '
        f'fill="{trail_col}" opacity="{0.26 * (1.0 - 0.4 * p):.2f}"/>'
    )
    for i in range(20):
        ang = (i / 20.0) * math.tau + p * 0.6
        spread = (26.0 + 78.0 * p) * (0.65 + 0.45 * ((i * 37 % 11) / 10.0)) * sc
        mx = tx + math.cos(ang) * spread * 0.95
        my = ty + math.sin(ang) * spread * 0.55 - (35.0 + 85.0 * p) * ((i % 5) / 4.0) * sc
        mr = (3.0 + 4.5 * (1.0 - 0.5 * p)) * sc
        col = SOLAR_HALO if i % 3 == 0 else (GOLD_LIGHT if i % 3 == 1 else aura_col)
        parts.append(f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" fill="{col}" opacity="{0.88 - 0.35 * p:.2f}"/>')
    parts.append("</g>")
    return "\n".join(parts)


def _arena_bg_svg(w: int, h: int, bg: str, uid: str, caster_x: float, target_x: float) -> str:
    ground_y = h * 0.80
    sh_y = h * 0.885
    return (
        f"<defs>"
        f'<radialGradient id="{uid}_bg" cx="50%" cy="40%" r="76%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="58%" stop-color="{bg}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>'
        f"</radialGradient>"
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.65"/>'
        f'<stop offset="55%" stop-color="{CLAY_GROUND}" stop-opacity="0.50"/>'
        f'<stop offset="100%" stop-color="{CLAY_SHADE}" stop-opacity="0.40"/>'
        f"</linearGradient>"
        f"</defs>"
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_bg)"/>'
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)} L{w},{h} L0,{h} Z" fill="url(#{uid}_gnd)"/>'
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)}" '
        f'fill="none" stroke="{UMBER_INK}" stroke-width="2.4" stroke-dasharray="22 10" opacity="0.46"/>'
        f'<ellipse cx="{_fmt(caster_x)}" cy="{_fmt(sh_y)}" rx="{_fmt(w * 0.095)}" ry="{_fmt(h * 0.020)}" fill="{PLUM_SHADOW}" opacity="0.24"/>'
        f'<ellipse cx="{_fmt(target_x)}" cy="{_fmt(sh_y)}" rx="{_fmt(w * 0.105)}" ry="{_fmt(h * 0.021)}" fill="{PLUM_SHADOW}" opacity="0.24"/>'
    )


# ---------------------------------------------------------------------------
# 8. MAIN LIFECYCLE RENDERER: `weapon_throw_and_return_frame`
# ---------------------------------------------------------------------------


def weapon_throw_and_return_frame(
    weapon: str = "sudarshana_chakra",
    canon: str = "vishnu",
    target_canon: str = "mahisha",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Render the full FK hand-synchronized throw / impact / return-or-dissolve lifecycle.

    Lifecycle phases (`0.00 -> 1.00`):
      - `0.00-0.20`: Weapon synced IN caster's exact FK hand during wind-up
                     (no duplicate weapon in caster's other hands!).
      - `0.20-0.52`: Weapon launches from exact FK palm coordinates toward target
                     with smear/aura trail while caster's hand stays EMPTY in follow-through!
      - `0.52-0.65`: Impact burst at target with target recoil!
      - `0.65-1.00`:
          * If `auto_return`: weapon curves back in a glowing boomerang arc and snaps
            cleanly into the caster's raised catching hand with a warm-gold catch flash!
          * If `one_way` (e.g. `vasavi_shakti`, `arrow`, `brahmastra_arrow`, `nagapasha_bind`):
            weapon embeds/dissolves/binds at target without returning while caster lowers
            an empty hand cleanly!
          * If `hand_locked`: weapon stays rigidly locked to caster's FK hand across
            wind-up, lunge strike, impact, and guard recovery!
    """
    pol = get_weapon_return_policy(weapon)
    policy_kind = pol["policy"]
    vw = _norm_view(view)
    ph = _clamp01(phase, 0.5)
    W = max(320, int(_safe_float(width, 1280)))
    H = max(240, int(_safe_float(height, 720)))
    tag = _clean_uid(uid, prefix="whs")
    sc_ref = min(W / 1280.0, H / 720.0)
    char_scale = sc_ref * 0.36

    caster_x = W * (0.24 if vw != "front" else 0.32)
    target_x = W * (0.76 if vw != "front" else 0.72)
    base_y = H * 0.37

    # 1. Build caster & target characters (halo forwarded)
    caster_obj = _build_canon_character(canon, view=vw, facing=1, halo=halo, uid=f"{tag}_cast", expression="fierce")
    target_obj = _build_canon_character(target_canon, view=vw, facing=-1, halo=False, uid=f"{tag}_targ", expression="fierce")

    # Apply subtle torso lean to caster & recoil lean to target on impact
    impact_recoil = _smoothstep(0.50, 0.62, ph) * (1.0 - 0.35 * _smoothstep(0.72, 1.0, ph))
    caster_fig = _extract_primary_figure(caster_obj)
    target_fig = _extract_primary_figure(target_obj)

    if caster_fig is not None:
        if ph < 0.20:
            caster_fig.tilt = -6.5 * _ease_in_out(ph / 0.20)
        elif ph < 0.65:
            caster_fig.tilt = _lerp(-6.5, 9.0, _ease_out_cubic(min(1.0, (ph - 0.20) / 0.16)))
        else:
            caster_fig.tilt = _lerp(9.0, -2.0 if policy_kind == "auto_return" else 1.5, _ease_in_out((ph - 0.65) / 0.35))

    if target_fig is not None:
        target_fig.tilt = 12.0 * impact_recoil

    _safe_place_character(caster_obj, caster_x, base_y, scale=char_scale, flip=False)
    _safe_place_character(target_obj, target_x + 26.0 * sc_ref * impact_recoil, base_y, scale=char_scale, flip=False)

    # 2. Pose caster's throwing/catching arm via exact FK and strip duplicate static weapons!
    action_mode = policy_kind  # "auto_return", "one_way", or "hand_locked"
    arm_sel, _ = _select_primary_arm(caster_fig, hand="right", view=vw, facing=1)
    sd_sel = int(getattr(arm_sel, "sd", -1)) if arm_sel is not None else -1
    u_deg, f_deg, h_pose = _action_arm_angles(action_mode, ph, vw, 1, sd_sel)
    hand_anchor = apply_fk_arm_pose(
        caster_obj,
        view=vw,
        facing=1,
        hand="right",
        upper_deg=u_deg,
        fore_deg=f_deg,
        hand_pose=h_pose,
        strip_weapons=True,
        retract_back_arms=False,
    )
    palm_x, palm_y = hand_anchor["x"], hand_anchor["y"]

    # Compute exact release palm anchor at phase=0.20 for continuous outbound launch trajectory
    u_rel, f_rel, _ = _action_arm_angles(action_mode, 0.20, vw, 1, sd_sel)
    rel_anchor = compute_synced_hand_anchor(
        canon, view=vw, facing=1, hand="right", phase=0.20, action=action_mode,
        px=caster_x, py=base_y, scale=char_scale, figure=caster_fig,
        upper_deg=u_rel, fore_deg=f_rel,
    )
    rel_x, rel_y = rel_anchor["x"], rel_anchor["y"]

    # Compute exact catch palm anchor at phase=0.90 for boomerang return
    u_cat, f_cat, _ = _action_arm_angles("auto_return", 0.90, vw, 1, sd_sel)
    cat_anchor = compute_synced_hand_anchor(
        canon, view=vw, facing=1, hand="right", phase=0.90, action="auto_return",
        px=caster_x, py=base_y, scale=char_scale, figure=caster_fig,
        upper_deg=u_cat, fore_deg=f_cat,
    )
    cat_x, cat_y = cat_anchor["x"], cat_anchor["y"]

    # Target torso impact point
    hit_x = target_x - 18.0 * sc_ref
    hit_y = base_y + 115.0 * sc_ref

    # 3. Compute weapon position, orientation, trail, impact, catch flash, and visibility
    w_sc = sc_ref * 0.96
    weapon_in_hand = False
    show_weapon = True
    weapon_alpha = 1.0
    wx, wy = palm_x, palm_y
    w_deg = hand_anchor.get("hand_angle_deg", 0.0)
    spin_deg = ph * 1440.0 if pol["family"] == "chakra" else 0.0
    trail_pts: List[Tuple[float, float]] = []
    impact_val = 0.0
    catch_flash_val = 0.0
    dissolve_prog = 0.0
    stage = "windup"

    if policy_kind == "hand_locked":
        stage = "hand_locked_strike"
        weapon_in_hand = True
        wx, wy = palm_x, palm_y
        w_deg = hand_anchor.get("hand_angle_deg", 0.0)
        if 0.45 <= ph <= 0.65:
            impact_val = math.sin(((ph - 0.45) / 0.20) * math.pi)
    elif ph < 0.20:
        # Stage 1: Wind-up — weapon rigidly locked in caster's FK palm
        stage = "windup"
        weapon_in_hand = True
        wx, wy = palm_x, palm_y
        w_deg = -18.0 + 18.0 * (ph / 0.20)
    elif ph < 0.52:
        # Stage 2: Outbound flight from exact release palm coordinate to target
        stage = "outbound"
        weapon_in_hand = False
        t = _ease_out_cubic((ph - 0.20) / 0.32)
        ctrl_x = (rel_x + hit_x) * 0.5
        ctrl_y = min(rel_y, hit_y) - 82.0 * sc_ref
        # Quadratic Bezier from release hand to target
        wx = (1 - t) ** 2 * rel_x + 2 * (1 - t) * t * ctrl_x + t ** 2 * hit_x
        wy = (1 - t) ** 2 * rel_y + 2 * (1 - t) * t * ctrl_y + t ** 2 * hit_y
        vx = 2 * (1 - t) * (ctrl_x - rel_x) + 2 * t * (hit_x - ctrl_x)
        vy = 2 * (1 - t) * (ctrl_y - rel_y) + 2 * t * (hit_y - ctrl_y)
        w_deg = math.degrees(math.atan2(vy, vx))
        for k in range(14):
            tk = max(0.0, t - (1.0 - k / 13.0) * 0.48)
            tx_k = (1 - tk) ** 2 * rel_x + 2 * (1 - tk) * tk * ctrl_x + tk ** 2 * hit_x
            ty_k = (1 - tk) ** 2 * rel_y + 2 * (1 - tk) * tk * ctrl_y + tk ** 2 * hit_y
            trail_pts.append((tx_k, ty_k))
    elif ph < 0.65:
        # Stage 3: Impact burst at target!
        stage = "impact"
        weapon_in_hand = False
        t_imp = (ph - 0.52) / 0.13
        wx = hit_x + 10.0 * sc_ref * math.sin(t_imp * math.pi)
        wy = hit_y
        w_deg = 4.0
        impact_val = math.sin(t_imp * math.pi) * 0.95 + 0.25
        # Residual inbound streak
        for k in range(8):
            tk = 0.65 + 0.35 * (k / 7.0)
            ctrl_x = (rel_x + hit_x) * 0.5
            ctrl_y = min(rel_y, hit_y) - 82.0 * sc_ref
            tx_k = (1 - tk) ** 2 * rel_x + 2 * (1 - tk) * tk * ctrl_x + tk ** 2 * hit_x
            ty_k = (1 - tk) ** 2 * rel_y + 2 * (1 - tk) * tk * ctrl_y + tk ** 2 * hit_y
            trail_pts.append((tx_k, ty_k))
    else:
        # Stage 4 (0.65-1.00): Return Policy Resolution!
        if policy_kind == "auto_return":
            if ph < 0.88:
                # Glowing boomerang return arc back toward caster's raised catching palm!
                stage = "boomerang_return"
                weapon_in_hand = False
                t = _ease_in_out((ph - 0.65) / 0.23)
                # Sweeping upper/lower return curve for unmistakable visual readability
                ctrl_x = (hit_x + cat_x) * 0.5
                ctrl_y = min(hit_y, cat_y) - 135.0 * sc_ref
                wx = (1 - t) ** 2 * hit_x + 2 * (1 - t) * t * ctrl_x + t ** 2 * cat_x
                wy = (1 - t) ** 2 * hit_y + 2 * (1 - t) * t * ctrl_y + t ** 2 * cat_y
                vx = 2 * (1 - t) * (ctrl_x - hit_x) + 2 * t * (cat_x - ctrl_x)
                vy = 2 * (1 - t) * (ctrl_y - hit_y) + 2 * t * (cat_y - ctrl_y)
                w_deg = math.degrees(math.atan2(vy, vx))
                for k in range(16):
                    tk = max(0.0, t - (1.0 - k / 15.0) * 0.52)
                    tx_k = (1 - tk) ** 2 * hit_x + 2 * (1 - tk) * tk * ctrl_x + tk ** 2 * cat_x
                    ty_k = (1 - tk) ** 2 * hit_y + 2 * (1 - tk) * tk * ctrl_y + tk ** 2 * cat_y
                    trail_pts.append((tx_k, ty_k))
            else:
                # Snaps cleanly into caster's exact FK catching hand with warm-gold catch flash!
                stage = "caught_in_hand"
                weapon_in_hand = True
                t_c = (ph - 0.88) / 0.12
                wx, wy = palm_x, palm_y
                w_deg = -14.0
                catch_flash_val = 1.0 - 0.35 * t_c
        else:
            # ONE-WAY (vasavi_shakti, arrow, brahmastra_arrow, nagapasha_bind):
            # Does NOT return — embeds/dissolves at target while caster lowers empty hand!
            stage = "one_way_resolved"
            weapon_in_hand = False
            t_d = (ph - 0.65) / 0.35
            wx = hit_x + 14.0 * sc_ref
            wy = hit_y + 4.0 * sc_ref
            w_deg = 6.0
            if pol["post_impact_behavior"] == "dissolve_celestial":
                dissolve_prog = t_d
                weapon_alpha = max(0.0, 1.0 - t_d * 1.35)
                show_weapon = weapon_alpha > 0.04
            elif pol["post_impact_behavior"] == "embed_at_target":
                dissolve_prog = 0.0
                weapon_alpha = 1.0
                show_weapon = True
            else:  # remain_coiled
                dissolve_prog = 0.0
                weapon_alpha = 1.0
                show_weapon = True

    # 4. Assemble SVG layers in clean painter's order
    layers: List[str] = [
        _arena_bg_svg(W, H, bg, uid=tag, caster_x=caster_x, target_x=target_x),
        f'<g id="{tag}_target">\n{_extract_svg(target_obj)}\n</g>',
        f'<g id="{tag}_caster">\n{_extract_svg(caster_obj)}\n</g>',
    ]

    if trail_pts:
        layers.append(_trail_arc_svg(trail_pts, pol["aura_color"], pol["trail_color"], sc_ref, alpha=0.88))

    if impact_val > 0.04:
        layers.append(_impact_burst_svg(hit_x, hit_y, impact_val, sc_ref, pol["aura_color"], pol["trail_color"]))

    if dissolve_prog > 0.02:
        layers.append(_one_way_dissolve_motes_svg(hit_x, hit_y, dissolve_prog, sc_ref, pol["aura_color"], pol["trail_color"]))

    if catch_flash_val > 0.04:
        layers.append(_warm_gold_catch_flash_svg(palm_x, palm_y, catch_flash_val, sc_ref))

    if show_weapon:
        layers.append(
            _render_weapon_svg(
                pol, wx, wy, w_deg, w_sc, tag=f"{tag}_wp",
                spin_deg=spin_deg, glow=0.85, alpha=weapon_alpha,
            )
        )

    # Subtle crayon paper grain overlay
    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=ph, intensity=0.14, tone="parchment", seed=38, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(layers)
    defs_line = f"<defs>{_CRAYON_FILTER_DEF}</defs>\n" if 'id="crayon"' not in body else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'data-weapon="{_xml_escape(pol["weapon"])}" data-policy="{_xml_escape(policy_kind)}" '
        f'data-return-to-hand="{_xml_escape(str(pol["return_to_hand"]))}" '
        f'data-stage="{_xml_escape(stage)}" data-in-hand="{str(weapon_in_hand).lower()}" '
        f'data-phase="{ph:.3f}" data-view="{_xml_escape(vw)}">\n'
        f"{defs_line}"
        f"{body}\n"
        f"</svg>"
    )



# ---------------------------------------------------------------------------
# 9. MULTI-ARM SIMULTANEOUS HAND-LOCKING & DYNAMIC WEAPON SWAP (KIT v43.0.0)
# ---------------------------------------------------------------------------

MULTIARM_CANON_ARSENALS: Dict[str, Dict[str, Any]] = {
    "durga": {
        "default_arms": 8,
        "weapons": [
            "trishula",
            "sudarshana_chakra",
            "khadga",
            "kodanda",
            "kaumodaki",
            "vajra",
            "vel",
            "nagapasha_bind",
            "parashu",
            "arrow",
        ],
    },
    "shiva": {
        "default_arms": 4,
        "weapons": [
            "trishula",
            "parashu",
            "pinaka",
            "asi",
            "vajra",
            "nagapasha_recall",
            "kala_chakra",
            "khanda",
            "vel",
            "kaumodaki",
        ],
    },
    "vishnu": {
        "default_arms": 4,
        "weapons": [
            "sudarshana_chakra",
            "kaumodaki",
            "nandaka",
            "sharanga",
            "kala_chakra",
            "vajra",
            "trishula",
            "khadga",
            "vel",
            "arrow",
        ],
    },
    "kali": {
        "default_arms": 4,
        "weapons": [
            "khadga",
            "trishula",
            "parashu",
            "nagapasha_bind",
            "talwar",
            "khanda",
            "vajra",
            "vel",
            "kala_chakra",
            "kaumodaki",
        ],
    },
    "ravana": {
        "default_arms": 10,
        "weapons": [
            "chandrahasa",
            "duryodhana_gada",
            "vijaya",
            "trishula",
            "parashu",
            "khanda",
            "vel",
            "vajra",
            "talwar",
            "nagapasha_bind",
        ],
    },
}


def _default_multiarm_weapons(canon: str, count: int) -> List[str]:
    key = str(canon or "durga").strip().lower()
    entry = MULTIARM_CANON_ARSENALS.get(key, MULTIARM_CANON_ARSENALS["durga"])
    base = list(entry["weapons"])
    n = max(1, int(_safe_float(count, entry["default_arms"])))
    return [base[i % len(base)] for i in range(n)]


def ensure_multiarm_rig(
    fig: Any,
    arm_count: Optional[int] = None,
    canon: Optional[str] = None,
    view: str = "front",
    facing: int = 1,
) -> List[Any]:
    """Ensure `fig.arms` contains `arm_count` balanced multi-arm `crayon_human.Arm` instances.

    Supports 2, 4, 6, 8, 10, 12+ arms seamlessly across `durga`, `shiva`, `vishnu`,
    `kali`, and `ravana` while preserving existing limb lengths (`ul`, `fl`).
    """
    if fig is None:
        return []
    import crayon_human

    key = str(canon or "").strip().lower()
    existing = list(getattr(fig, "arms", []) or [])
    if arm_count is None:
        if key in MULTIARM_CANON_ARSENALS:
            target_n = max(len(existing), int(MULTIARM_CANON_ARSENALS[key]["default_arms"]))
        else:
            target_n = max(2, len(existing))
    else:
        target_n = max(2, int(_safe_float(arm_count, 4)))

    if len(existing) == target_n:
        return existing

    # Reference limb lengths from existing primary arm
    ul_ref = _safe_float(getattr(existing[0], "ul", 200.0), 200.0) if existing else 200.0
    fl_ref = _safe_float(getattr(existing[0], "fl", 198.0), 198.0) if existing else 198.0

    n_pairs = (target_n + 1) // 2
    built: List[Any] = []
    for i in range(target_n):
        pair_idx = i // 2
        sd = -1 if (i % 2 == 0) else 1
        side_str = "L" if sd < 0 else "R"
        # First 2 pairs (4 arms) are front (`back=False`) for 8+ arms; for 4 arms, pair 0 front & pair 1 back
        is_back = (pair_idx >= 1) if n_pairs <= 2 else (pair_idx >= 2)
        dy_val = -2.0 - pair_idx * (18.0 / max(1, n_pairs - 1)) if n_pairs > 1 else 0.0
        arm_obj = crayon_human.Arm(
            side=side_str,
            upper=48.0 + pair_idx * 18.0,
            fore=62.0 + pair_idx * 18.0,
            ul=ul_ref,
            fl=fl_ref,
            hand="fist",
            hold=None,
            dy=dy_val,
            back=is_back,
        )
        built.append(arm_obj)

    fig.arms = built
    return built


def _compute_wrist_twist_deg(
    phase: float,
    is_striking: bool,
    sd: int,
    view: str,
    facing: int,
    arm_index: int = 0,
) -> float:
    """Compute crisp wrist-twist follow-through angle (degrees) during fast strikes.

    - Anticipation (0.00-0.24): wrist cocks back (-20 deg) to store torque.
    - Fast strike whip (0.24-0.58): explosive snap through (+32 deg follow-through).
    - Recoil settle (0.58-1.00): damped elastic settle back to ready (+4 deg -> 0 deg).
    Non-striking arms exhibit a subtle breathing counter-balance (+/- 4 deg).
    """
    ph = _clamp01(phase, 0.5)
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    # Sign of twist matches outward/forward swing direction
    dir_sgn = fd if vw == "side" else (1 if sd > 0 else -1)

    if not is_striking:
        return 4.5 * math.sin(ph * math.tau + arm_index * 0.85) * dir_sgn

    if ph < 0.24:
        t = _ease_in_out(ph / 0.24)
        mag = _lerp(0.0, -22.0, t)
    elif ph < 0.56:
        t = _ease_out_cubic((ph - 0.24) / 0.32)
        mag = _lerp(-22.0, 34.0, t)
    else:
        t = _ease_in_out((ph - 0.56) / 0.44)
        # Subtle damped follow-through overshoot
        mag = _lerp(34.0, 0.0, t) + 6.0 * math.sin(t * math.pi) * (1.0 - t)
    return mag * dir_sgn


WEAPON_GRIP_CALIBRATION: Dict[str, Dict[str, Any]] = {
    "trident": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -10.0,
        "heroic_bias_3q": -12.0,
        "heroic_bias_side": -14.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "chakra": {
        "palm_offset_along": 9.5,
        "palm_offset_perp": -2.5,
        "heroic_bias_front": 0.0,
        "heroic_bias_3q": 0.0,
        "heroic_bias_side": 0.0,
        "grip_kind": "chakra_tip",
        "scale_mult": 1.0,
    },
    "gada": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -12.0,
        "heroic_bias_3q": -10.0,
        "heroic_bias_side": -10.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "sword": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -14.0,
        "heroic_bias_3q": -14.0,
        "heroic_bias_side": -12.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "bow": {
        "palm_offset_along": 2.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -10.0,
        "heroic_bias_3q": -8.0,
        "heroic_bias_side": -6.0,
        "grip_kind": "shaft",
        "scale_mult": 0.94,
    },
    "vajra": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -10.0,
        "heroic_bias_side": -10.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "spear": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -12.0,
        "heroic_bias_3q": -14.0,
        "heroic_bias_side": -14.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "nagapasha": {
        "palm_offset_along": 2.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -16.0,
        "heroic_bias_3q": -14.0,
        "heroic_bias_side": -10.0,
        "grip_kind": "shaft",
        "scale_mult": 1.02,
    },
    "axe": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -14.0,
        "heroic_bias_3q": -12.0,
        "heroic_bias_side": -12.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    "arrow": {
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -6.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -4.0,
        "grip_kind": "shaft",
        "scale_mult": 1.0,
    },
    # --- v99.0.0: Explicit Calibrated Palm-Lock Entries for ALL 14 v98 Unique Bows & Gadas ---
    "gandiva": {
        "family": "bow",
        "propslib_key": "gandiva",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.02,
    },
    "vijaya": {
        "family": "bow",
        "propslib_key": "vijaya",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -9.0,
        "heroic_bias_3q": -7.0,
        "heroic_bias_side": -6.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -7.0,
        "figure_hold_angle_3q": -6.0,
        "figure_hold_angle_side": -5.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.03,
    },
    "kodanda": {
        "family": "bow",
        "propslib_key": "kodanda",
        "palm_offset_along": 1.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "sharnga": {
        "family": "bow",
        "propslib_key": "sharnga",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -9.0,
        "heroic_bias_3q": -7.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -7.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "sharanga": {
        "family": "bow",
        "propslib_key": "sharnga",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -9.0,
        "heroic_bias_3q": -7.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -7.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "pinaka": {
        "family": "bow",
        "propslib_key": "pinaka",
        "palm_offset_along": 2.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -11.0,
        "heroic_bias_3q": -9.0,
        "heroic_bias_side": -7.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -8.0,
        "figure_hold_angle_3q": -7.0,
        "figure_hold_angle_side": -6.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.05,
    },
    "gangeya_bow": {
        "family": "bow",
        "propslib_key": "gangeya_bow",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.5,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.02,
    },
    "bhishma_bow": {
        "family": "bow",
        "propslib_key": "gangeya_bow",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.5,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.02,
    },
    "acharya_bow": {
        "family": "bow",
        "propslib_key": "acharya_bow",
        "palm_offset_along": 1.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 0.99,
    },
    "drona_bow": {
        "family": "bow",
        "propslib_key": "acharya_bow",
        "palm_offset_along": 1.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 0.99,
    },
    "raudra_bow": {
        "family": "bow",
        "propslib_key": "raudra_bow",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -10.0,
        "heroic_bias_3q": -8.0,
        "heroic_bias_side": -6.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -8.0,
        "figure_hold_angle_3q": -6.0,
        "figure_hold_angle_side": -5.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "abhimanyu_bow": {
        "family": "bow",
        "propslib_key": "raudra_bow",
        "palm_offset_along": 1.5,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -10.0,
        "heroic_bias_3q": -8.0,
        "heroic_bias_side": -6.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -8.0,
        "figure_hold_angle_3q": -6.0,
        "figure_hold_angle_side": -5.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "shweta_bow": {
        "family": "bow",
        "propslib_key": "shweta_bow",
        "palm_offset_along": 1.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -8.0,
        "heroic_bias_3q": -6.0,
        "heroic_bias_side": -5.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -6.0,
        "figure_hold_angle_3q": -5.0,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 1.00,
    },
    "uttara_bow": {
        "family": "bow",
        "propslib_key": "uttara_bow",
        "palm_offset_along": 1.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -7.0,
        "heroic_bias_3q": -5.5,
        "heroic_bias_side": -4.5,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -5.0,
        "figure_hold_angle_3q": -4.5,
        "figure_hold_angle_side": -4.0,
        "two_hand_sep_px": 0.0,
        "grip_kind": "bow_riser",
        "scale_mult": 0.98,
    },
    "duryodhana_gada": {
        "family": "gada",
        "propslib_key": "duryodhana_gada",
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -12.0,
        "heroic_bias_3q": -10.0,
        "heroic_bias_side": -9.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -10.0,
        "figure_hold_angle_3q": -8.0,
        "figure_hold_angle_side": -8.0,
        "two_hand_sep_px": 20.0,
        "grip_kind": "shaft",
        "scale_mult": 1.04,
    },
    "bhima_gada": {
        "family": "gada",
        "propslib_key": "bhima_gada",
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -14.0,
        "heroic_bias_3q": -11.0,
        "heroic_bias_side": -10.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -12.0,
        "figure_hold_angle_3q": -10.0,
        "figure_hold_angle_side": -9.0,
        "two_hand_sep_px": 22.0,
        "grip_kind": "shaft",
        "scale_mult": 1.06,
    },
    "kaumodaki": {
        "family": "gada",
        "propslib_key": "kaumodaki",
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -10.0,
        "heroic_bias_3q": -9.0,
        "heroic_bias_side": -8.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -8.0,
        "figure_hold_angle_3q": -7.0,
        "figure_hold_angle_side": -7.0,
        "two_hand_sep_px": 18.0,
        "grip_kind": "shaft",
        "scale_mult": 1.00,
    },
    "hanuman_gada": {
        "family": "gada",
        "propslib_key": "hanuman_gada",
        "palm_offset_along": 0.0,
        "palm_offset_perp": 0.0,
        "heroic_bias_front": -12.0,
        "heroic_bias_3q": -10.0,
        "heroic_bias_side": -9.0,
        "figure_hold_dx": 0.0,
        "figure_hold_dy": 0.0,
        "figure_hold_angle_front": -10.0,
        "figure_hold_angle_3q": -8.0,
        "figure_hold_angle_side": -8.0,
        "two_hand_sep_px": 20.0,
        "grip_kind": "shaft",
        "scale_mult": 1.02,
    },
}


def get_weapon_grip_calibration(weapon_name: Any) -> Dict[str, Any]:
    """Return calibrated palm-offset & grip-rotation dictionary for a specific weapon or family.

    Checks weapon-specific v99 calibration (including all 14 v98 unique bows & Gadas) first,
    then falls back to the weapon family calibration in `WEAPON_GRIP_CALIBRATION`.
    """
    raw = str(weapon_name or "trishula").strip().lower()
    if raw in WEAPON_GRIP_CALIBRATION:
        return copy.deepcopy(WEAPON_GRIP_CALIBRATION[raw])
    try:
        canon = normalize_weapon_name(weapon_name, strict=False, default="trishula")
    except ValueError:
        canon = "trishula"
    if canon in WEAPON_GRIP_CALIBRATION:
        return copy.deepcopy(WEAPON_GRIP_CALIBRATION[canon])
    pol = WEAPON_RETURN_POLICY.get(canon, WEAPON_RETURN_POLICY["trishula"])
    fam = pol.get("family", "trident")
    base = copy.deepcopy(WEAPON_GRIP_CALIBRATION.get(fam, WEAPON_GRIP_CALIBRATION["trident"]))
    base.setdefault("family", fam)
    base.setdefault("propslib_key", canon)
    return base


def _compute_retract_sync(
    retract_t: Any = 0.0,
    manifest_t: Any = 1.0,
    hidden: bool = False,
) -> Dict[str, float]:
    """Compute smooth, NaN/Inf-safe per-arm `retract_t`/`manifest_t` weapon fade & scale sync."""
    rt = _clamp01(retract_t, 0.0)
    mt = _clamp01(manifest_t, 1.0)
    vis = 0.0 if hidden else _clamp01(mt * (1.0 - rt), 1.0)
    arm_reach = 0.24 + 0.76 * _ease_in_out(vis)
    wp_scale = 0.16 + 0.84 * _ease_out_cubic(vis)
    wp_alpha = _smoothstep(0.05, 0.90, vis)
    shimmer = math.sin(vis * math.pi) if (0.02 < vis < 0.98) else 0.0
    return {
        "retract_t": rt,
        "manifest_t": mt,
        "visibility": vis,
        "arm_reach_scale": arm_reach,
        "weapon_scale_factor": wp_scale,
        "weapon_alpha": wp_alpha,
        "shimmer_intensity": shimmer,
    }


def _compute_weapon_grip_angle(
    fore_ang_deg: float,
    wrist_twist_deg: float,
    weapon_family: str,
    sd: int,
    view: str,
    facing: int,
    is_striking: bool = False,
    flip: bool = False,
    grip_angle_deg: Optional[float] = None,
    weapon_name: Optional[str] = None,
) -> float:
    """Compute canonical world-space weapon orientation with per-arm `grip_angle_deg` & ZERO inverted grips.

    Guarantees:
      - If explicit finite `grip_angle_deg` is provided, honors it cleanly (adding subtle
        strike follow-through when striking while keeping NaN/Inf safety).
      - Striking tip/blade/head ALWAYS aligns outward/upward/forward with the palm
        and forearm direction (`dot(weapon_dir, forearm_dir) >= 0.25`) in auto mode.
      - Bows aim cleanly in the character's facing direction in `side`, outward-angled
        in `3/4` and `front` views so bow limbs never collide with adjacent arms.
    """
    fore_ang = _safe_float(fore_ang_deg, 0.0)
    twist = _safe_float(wrist_twist_deg, 0.0)
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    eff_fd = -fd if flip else fd

    if grip_angle_deg is not None:
        g_raw = _safe_float(grip_angle_deg, float("nan"))
        if not (math.isnan(g_raw) or math.isinf(g_raw)):
            return g_raw + (twist * 0.35 if is_striking else 0.0)

    cal = get_weapon_grip_calibration(weapon_name) if weapon_name else WEAPON_GRIP_CALIBRATION.get(weapon_family, WEAPON_GRIP_CALIBRATION["trident"])

    if weapon_family == "bow":
        eff_sd = -sd if flip else sd
        if vw == "side":
            base = 0.0 if eff_fd >= 0 else 180.0
            pitch = cal["heroic_bias_side"] * eff_fd
            return base + pitch + _clamp(twist * 0.28, -14.0, 14.0)
        # Front & 3/4 view: bow aims cleanly outward on its held side with slight upward cant
        base = 0.0 if eff_sd > 0 else 180.0
        pitch = (cal["heroic_bias_3q"] if vw == "3/4" else cal["heroic_bias_front"]) * (1.0 if eff_sd > 0 else -1.0)
        return base + pitch + _clamp(twist * 0.28, -14.0, 14.0)

    if weapon_family == "chakra":
        return fore_ang + twist

    # Melee/polearm/blade/mace/spear/axe/vajra/nagapasha:
    if vw == "side":
        base_bias = cal["heroic_bias_side"]
        heroic_bias = base_bias * eff_fd if not is_striking else 5.0 * eff_fd
    elif vw == "3/4":
        eff_sd = -sd if flip else sd
        heroic_bias = cal["heroic_bias_3q"] if eff_sd > 0 else -cal["heroic_bias_3q"]
    else:
        eff_sd = -sd if flip else sd
        heroic_bias = cal["heroic_bias_front"] if eff_sd > 0 else -cal["heroic_bias_front"]

    rel_offset = _clamp(heroic_bias + twist, -58.0, 58.0)
    return fore_ang + rel_offset


def _multiarm_pose_angles(
    arm_index: int,
    total_arms: int,
    sd: int,
    view: str,
    facing: int,
    phase: float,
    action: str = "strike",
    is_striking: bool = False,
    combat_twist: float = 0.0,
) -> Tuple[float, float, str, float]:
    """Compute clean, non-overlapping multi-arm FK angles `(upper, fore, hand, wrist_twist)`.

    Upgraded in v47.0.0:
      - Side view staggers ALL tiers (including multiple striking near arms) into distinct
        elevation lanes so weapons never collide or overlap, and keeps far arms strictly
        within `Figure._arms_side`'s natural elbow-flexion band (`f_side >= u_side + 16 deg`).
      - Front & 3/4 views lift lower combat tiers so Trishula/Parashu/Khadga hold heroic
        combat angles rather than drooping downward.
      - Supports `combat_twist` (`-1.0..+1.0`) and `action='parry'` guard choreography.
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ph = _clamp01(phase, 0.5)
    ctw = _clamp(_safe_float(combat_twist, 0.0), -1.0, 1.0)
    act = str(action or "strike").strip().lower()
    n_pairs = max(1, (total_arms + 1) // 2)
    pair_idx = min(n_pairs - 1, arm_index // 2)
    tier_t = pair_idx / max(1, n_pairs - 1) if n_pairs > 1 else 0.5

    twist = _compute_wrist_twist_deg(ph, is_striking, sd, vw, fd, arm_index=arm_index)
    breathe = 3.2 * math.sin(ph * math.tau + pair_idx * 1.1)

    if vw == "side":
        is_near = (sd == -fd)
        # Distinct elevation lane per pair so multiple arms NEVER overlap or droop into the ground
        tier_elev = (pair_idx - 0.5 * (n_pairs - 1)) * (34.0 if n_pairs <= 2 else (24.0 if n_pairs <= 4 else 19.0))
        twist_shift = ctw * 12.0 * (1.0 if is_near else -1.0)

        if is_striking:
            ph_st = _clamp01(ph - pair_idx * 0.06, ph)
            if act == "parry":
                t = _ease_in_out(math.sin(ph_st * math.pi))
                u_side = _lerp(72.0, 122.0, t) + tier_elev + twist_shift
                f_side = u_side + _lerp(24.0, 36.0, t)
            elif ph_st < 0.24:
                t = _ease_in_out(ph_st / 0.24)
                u_side = _lerp(66.0, 134.0, t) + tier_elev * 0.72 + twist_shift
                f_side = _lerp(90.0, 154.0, t) + tier_elev * 0.72 + twist_shift
            elif ph_st < 0.56:
                t = _ease_out_cubic((ph_st - 0.24) / 0.32)
                u_side = _lerp(134.0, 84.0, t) + tier_elev + twist_shift
                f_side = _lerp(154.0, 108.0, t) + tier_elev + twist_shift
            else:
                t = _ease_in_out((ph_st - 0.56) / 0.44)
                u_side = _lerp(84.0, 72.0, t) + tier_elev + twist_shift
                f_side = _lerp(108.0, 96.0, t) + tier_elev + twist_shift
            # Keep lower striking near-arm lifted into heroic forward combat arc (never drooping down)
            if is_near:
                u_side = max(78.0, u_side)
                f_side = max(u_side + 22.0, f_side)
        else:
            if is_near:
                u_side = _lerp(62.0, 132.0, tier_t) + breathe + twist_shift
                f_side = u_side + _lerp(24.0, 18.0, tier_t)
            else:
                # Far arms: fan cleanly behind torso from mid-high rear (-60 deg) to overhead (-128 deg)
                # so lower-far weapons (Chakra/Khadga) stay clear of the hip/thigh silhouette!
                u_side = _lerp(-60.0, -128.0, tier_t) - breathe + twist_shift
                f_side = u_side + _lerp(22.0, 30.0, tier_t)

        # Enforce clean separation & Figure._arms_side elbow-bend safety
        if not is_near and f_side < u_side + 16.0:
            f_side = u_side + 16.0
        elif abs(f_side - u_side) < 10.0:
            f_side = u_side + (10.0 if f_side >= u_side else -10.0)

        sgn = sd * fd
        return u_side * sgn, f_side * sgn, "fist", twist

    # Front & 3/4 view: heroic radial chakra-mandala fan (lifted lower tier, crisp upper fan)
    if n_pairs == 1:
        base_u, base_f = 62.0, 96.0
    elif n_pairs == 2:
        # 4 arms (Shiva, Vishnu, Kali): strong combat guard lower tier + divine raised upper tier
        tiers_u = (58.0, 118.0)
        tiers_f = (92.0, 152.0)
        base_u, base_f = tiers_u[pair_idx], tiers_f[pair_idx]
    elif n_pairs == 3:
        tiers_u = (50.0, 90.0, 130.0)
        tiers_f = (78.0, 116.0, 158.0)
        base_u, base_f = tiers_u[pair_idx], tiers_f[pair_idx]
    elif n_pairs == 4:
        # 8 arms (Durga): crisp 4-tier mandala fan with clean separation between bow, chakra & polearms
        tiers_u = (44.0, 80.0, 114.0, 144.0)
        tiers_f = (70.0, 106.0, 138.0, 166.0)
        base_u, base_f = tiers_u[pair_idx], tiers_f[pair_idx]
    elif n_pairs == 5:
        # 10 arms (Ravana): wide 5-tier heroic spread keeping lower swords/bows & upper crowns clear
        tiers_u = (40.0, 68.0, 96.0, 124.0, 148.0)
        tiers_f = (62.0, 92.0, 120.0, 146.0, 168.0)
        base_u, base_f = tiers_u[pair_idx], tiers_f[pair_idx]
    else:
        base_u = _lerp(40.0, 148.0, tier_t)
        base_f = _lerp(62.0, 168.0, tier_t)

    # In 3/4 view, open far-side arms slightly & apply combat twist offset
    if vw == "3/4" and sd == fd:
        base_u += 10.0
        base_f += 12.0
    base_u += ctw * 10.0 * sd
    base_f += ctw * 12.0 * sd

    if is_striking:
        if act == "parry":
            t = _ease_in_out(math.sin(ph * math.pi))
            u_deg = _lerp(base_u, min(148.0, base_u + 24.0), t)
            f_deg = _lerp(base_f, min(168.0, base_f + 28.0), t)
        elif ph < 0.24:
            t = _ease_in_out(ph / 0.24)
            u_deg = _lerp(base_u, min(154.0, base_u + 28.0), t)
            f_deg = _lerp(base_f, min(170.0, base_f + 32.0), t)
        elif ph < 0.56:
            t = _ease_out_cubic((ph - 0.24) / 0.32)
            u_deg = _lerp(min(154.0, base_u + 28.0), max(42.0, base_u - 12.0), t)
            f_deg = _lerp(min(170.0, base_f + 32.0), max(64.0, base_f - 14.0), t)
        else:
            t = _ease_in_out((ph - 0.56) / 0.44)
            u_deg = _lerp(max(42.0, base_u - 12.0), base_u, t)
            f_deg = _lerp(max(64.0, base_f - 14.0), base_f, t)
    else:
        u_deg = base_u + breathe
        f_deg = base_f + breathe * 1.15

    return u_deg, f_deg, "fist", twist


def compute_multiarm_hand_anchors(
    canon: str = "durga",
    view: str = "front",
    facing: int = 1,
    phase: float = 0.5,
    action: str = "strike",
    *,
    arm_count: Optional[int] = None,
    weapons: Optional[List[str]] = None,
    strike_arm_indices: Optional[List[int]] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    grip_angles: Optional[Dict[int, float]] = None,
    combat_twist: float = 0.0,
    px: float = 640.0,
    py: float = 340.0,
    scale: float = 0.32,
    flip: bool = False,
    figure: Any = None,
    apply_to_figure: bool = False,
) -> List[Dict[str, Any]]:
    """Compute pixel-exact palm/wrist grip anchors & weapon orientations for EVERY arm.

    Supports 2, 4, 6, 8, 10+ arms across `durga`, `shiva`, `vishnu`, `kali`, `ravana`
    in `front`, `3/4`, and `side` views during torso lean (`tilt`), `combat_twist`,
    and per-arm dynamic retraction/manifestation (`arm_states[idx] = {'retract_t': ..., 'manifest_t': ...}`).
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ph = _clamp01(phase, 0.5)
    ctw = _clamp(_safe_float(combat_twist, 0.0), -1.0, 1.0)
    canon_key = str(canon or "durga").strip().lower()

    fig = _extract_primary_figure(figure) if figure is not None else None
    if fig is None:
        char_obj = _build_canon_character(canon_key, view=vw, facing=fd, halo=False, uid=_next_uid("ma"))
        _safe_place_character(char_obj, _safe_float(px, 640.0), _safe_float(py, 340.0), scale=_safe_float(scale, 0.32), flip=flip)
        fig = _extract_primary_figure(char_obj)
    else:
        if hasattr(fig, "px") and hasattr(fig, "ps"):
            px = _safe_float(getattr(fig, "px", px), px)
            py = _safe_float(getattr(fig, "py", py), py)
            scale = _safe_float(getattr(fig, "ps", scale), scale)
            flip = bool(getattr(fig, "pf", flip))

    px = _safe_float(px, 640.0)
    py = _safe_float(py, 340.0)
    scale = max(0.05, _safe_float(scale, 0.32))

    arms = ensure_multiarm_rig(fig, arm_count=arm_count, canon=canon_key, view=vw, facing=fd)
    total = len(arms)
    if total == 0:
        return []

    w_list = list(weapons) if weapons else _default_multiarm_weapons(canon_key, total)
    while len(w_list) < total:
        w_list.append(w_list[len(w_list) % len(w_list)])

    if strike_arm_indices is None:
        strike_set = {0, 1} if (action in ("strike", "swing", "slam", "hand_locked", "parry") and total >= 2) else {0}
    else:
        strike_set = {int(_safe_float(idx, 0)) % total for idx in strike_arm_indices}

    states_map = arm_states if isinstance(arm_states, dict) else {}
    grip_map = grip_angles if isinstance(grip_angles, dict) else {}

    tilt_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0)
    pose_str = getattr(fig, "pose", "stand")
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(fig, "age", "adult")
    dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0

    results: List[Dict[str, Any]] = []
    for idx, arm in enumerate(arms):
        sd = int(_safe_float(getattr(arm, "sd", -1 if idx % 2 == 0 else 1), -1))
        sd = -1 if sd < 0 else 1
        st = states_map.get(idx) if isinstance(states_map.get(idx), dict) else {}
        rsync = _compute_retract_sync(
            retract_t=st.get("retract_t", 0.0),
            manifest_t=st.get("manifest_t", 1.0),
            hidden=bool(st.get("hidden", False)),
        )
        retract_t = rsync["retract_t"]
        manifest_t = rsync["manifest_t"]
        vis = rsync["visibility"]
        reach_scale = rsync["arm_reach_scale"]

        is_striking = (idx in strike_set) and (action != "hold") and (vis > 0.35)
        u_deg, f_deg, h_pose, twist_deg = _multiarm_pose_angles(
            idx, total, sd, vw, fd, ph,
            action=str(st.get("action", action)),
            is_striking=is_striking,
            combat_twist=ctw,
        )
        if "twist_deg" in st:
            twist_deg = _safe_float(st["twist_deg"], twist_deg)

        # When retracting or manifesting, tuck arm smoothly clear of the deity's face/chin
        if vis < 0.999:
            tuck = 1.0 - _ease_in_out(vis)
            if vw == "side":
                sgn = sd * fd
                is_near_s = (sd == -fd)
                target_u = (118.0 if is_near_s else -76.0) * sgn
                target_f = (138.0 if is_near_s else -52.0) * sgn
                u_deg = _lerp(u_deg, target_u, tuck * 0.58)
                f_deg = _lerp(f_deg, target_f, tuck * 0.58)
            else:
                # Keep upper retracting tiers tucked slightly outward/downward clear of crowns
                u_deg = _lerp(u_deg, 34.0 + (idx // 2) * 18.0, tuck * 0.45)
                f_deg = _lerp(f_deg, 56.0 + (idx // 2) * 20.0, tuck * 0.45)

        orig_u, orig_f, orig_h, orig_hold = arm.upper, arm.fore, arm.hand, arm.hold
        orig_ul, orig_fl = arm.ul, arm.fl
        arm.upper, arm.fore, arm.hand, arm.hold = u_deg, f_deg, h_pose, None
        arm.ul = orig_ul * reach_scale
        arm.fl = orig_fl * reach_scale
        fk = _compute_figure_arm_fk_local(fig, arm, view=vw, facing=fd)
        if not apply_to_figure:
            arm.upper, arm.fore, arm.hand, arm.hold = orig_u, orig_f, orig_h, orig_hold
            arm.ul, arm.fl = orig_ul, orig_fl

        s_w = _local_to_world(*fk["shoulder_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
        e_w = _local_to_world(*fk["elbow_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
        w_w = _local_to_world(*fk["wrist_local"], px, py, scale, flip, tilt_deg, piv, dy_child)
        p_w = _local_to_world(*fk["palm_local"], px, py, scale, flip, tilt_deg, piv, dy_child)

        fore_ang_world = math.degrees(math.atan2(w_w[1] - e_w[1], w_w[0] - e_w[0]))
        w_name_raw = st.get("weapon") or w_list[idx]
        w_key = _norm_weapon_key(w_name_raw)
        pol = get_weapon_return_policy(w_key) if w_key in WEAPON_RETURN_POLICY else get_weapon_return_policy("trishula")
        cal = get_weapon_grip_calibration(pol["weapon"])

        # Resolve optional explicit per-arm `grip_angle_deg` (arm_states takes precedence over grip_angles)
        explicit_grip: Optional[float] = None
        if "grip_angle_deg" in st and st["grip_angle_deg"] is not None:
            g_cand = _safe_float(st["grip_angle_deg"], float("nan"))
            if not (math.isnan(g_cand) or math.isinf(g_cand)):
                explicit_grip = g_cand
        elif idx in grip_map and grip_map[idx] is not None:
            g_cand = _safe_float(grip_map[idx], float("nan"))
            if not (math.isnan(g_cand) or math.isinf(g_cand)):
                explicit_grip = g_cand

        wp_ang = _compute_weapon_grip_angle(
            fore_ang_world, twist_deg, pol["family"], sd, vw, fd,
            is_striking=is_striking, flip=flip, grip_angle_deg=explicit_grip,
            weapon_name=pol["weapon"],
        )

        # Strict zero-inverted-grip invariant in auto mode (explicit grip_angle_deg is honored verbatim)
        if explicit_grip is None and pol["family"] != "bow":
            f_rad = math.radians(fore_ang_world)
            w_rad = math.radians(wp_ang)
            dot_fw = math.cos(f_rad) * math.cos(w_rad) + math.sin(f_rad) * math.sin(w_rad)
            if dot_fw < 0.25:
                wp_ang = fore_ang_world + _clamp(twist_deg, -45.0, 45.0)

        # Apply calibrated palm-to-grip micro-offset (e.g. fingertip pivot for Sudarshana Chakra)
        f_rad = math.radians(fore_ang_world)
        off_along = cal["palm_offset_along"] * scale * 2.15 * rsync["weapon_scale_factor"]
        off_perp = cal["palm_offset_perp"] * scale * 2.15 * rsync["weapon_scale_factor"]
        gx = p_w[0] + math.cos(f_rad) * off_along - math.sin(f_rad) * off_perp
        gy = p_w[1] + math.sin(f_rad) * off_along + math.cos(f_rad) * off_perp

        results.append({
            "canon": canon_key,
            "view": vw,
            "facing": fd,
            "phase": ph,
            "action": action,
            "arm_index": idx,
            "tier": idx // 2,
            "sd": sd,
            "is_far": bool(fk["is_far"]),
            "z_layer": "back" if bool(fk["is_far"]) else "front",
            "is_striking": is_striking,
            "weapon": pol["weapon"],
            "weapon_family": pol["family"],
            "upper_deg": u_deg,
            "fore_deg": f_deg,
            "hand_pose": h_pose,
            "wrist_twist_deg": twist_deg,
            "forearm_angle_deg": fore_ang_world,
            "weapon_angle_deg": wp_ang,
            "grip_angle_deg": wp_ang,
            "grip_mode": "explicit" if explicit_grip is not None else "auto",
            "hand_angle_deg": fore_ang_world,
            "retract_t": retract_t,
            "manifest_t": manifest_t,
            "visibility": vis,
            "reach_scale": reach_scale,
            "weapon_scale_factor": rsync["weapon_scale_factor"] * cal["scale_mult"],
            "weapon_alpha": rsync["weapon_alpha"],
            "retract_shimmer": rsync["shimmer_intensity"],
            "hand_scale_world": scale * fk["af"] * fk["hk"],
            "shoulder": s_w,
            "elbow": e_w,
            "wrist": w_w,
            "palm": p_w,
            "palm_anchor": p_w,
            "wrist_anchor": w_w,
            "x": gx,
            "y": gy,
            "wrist_x": w_w[0],
            "wrist_y": w_w[1],
        })

    if apply_to_figure:
        _redraw_figure_arms(fig, view=vw)

    return results


def _get_fig_skin_palette(fig: Any) -> Dict[str, str]:
    """Extract canonical warm-crayon skin tones `(base, shade, light, edge)` from `fig.sk`."""
    sk = getattr(fig, "sk", None)
    if isinstance(sk, dict):
        return {
            "base": str(sk.get("base", "#e8b48a")),
            "shade": str(sk.get("shade", "#c48a5c")),
            "light": str(sk.get("light", "#fae0bc")),
            "edge": str(sk.get("edge", "#cfa074")),
        }
    return {
        "base": "#e8b48a",
        "shade": "#c48a5c",
        "light": "#fae0bc",
        "edge": "#cfa074",
    }


def _get_fig_skin_fill(fig: Any) -> str:
    return _get_fig_skin_palette(fig)["base"]


def _finger_wrap_clasp_svg(
    hx: float,
    hy: float,
    wp_ang_deg: float,
    fore_ang_deg: float,
    sc: float,
    skin_pal: Optional[Dict[str, str]] = None,
    is_far: bool = False,
    alpha: float = 1.0,
    grip_kind: str = "shaft",
) -> str:
    """Crisp foreground finger-wrap clasp overlay wrapping cleanly over weapon shafts/hilts.

    Draws 4 sculpted curled fingers + opposing overlapping thumb + knuckle highlights in the
    deity's exact skin palette (`base`, `shade`, `light`) with warm-indigo ink (`#2a1f45`),
    aligned perpendicular to `wp_ang_deg` so weapon handles sit *inside* the fist with zero float.
    """
    al = _clamp01(alpha, 1.0)
    if al <= 0.04:
        return ""
    hx = _safe_float(hx, 0.0)
    hy = _safe_float(hy, 0.0)
    wp_ang = _safe_float(wp_ang_deg, 0.0)
    sc = max(0.18, _safe_float(sc, 0.8))

    pal = skin_pal or {
        "base": "#e8b48a",
        "shade": "#c48a5c",
        "light": "#fae0bc",
        "edge": "#cfa074",
    }
    fill_main = pal["shade"] if is_far else pal["base"]
    fill_shade = pal["shade"]
    fill_hi = pal["base"] if is_far else pal["light"]
    op_attr = f' opacity="{al:.2f}"' if al < 0.99 else ""

    if grip_kind == "chakra_tip":
        r = max(3.2, 6.2 * sc)
        return (
            f'<g class="whs-chakra-pivot" transform="translate({_fmt(hx)} {_fmt(hy)})"{op_attr}>'
            f'<circle cx="0" cy="0" r="{_fmt(r * 1.45)}" fill="{GOLD_LIGHT}" opacity="0.35"/>'
            f'<circle cx="0" cy="0" r="{_fmt(r * 0.72)}" fill="{SOLAR_HALO}" stroke="{GOLD_DEEP}" stroke-width="{max(0.9, 1.2 * sc):.1f}"/>'
            f'</g>'
        )

    if grip_kind == "bow_riser":
        # Snug 4-finger curled knuckle clasp + opposing thumb wrapped tightly over vertical bow riser
        # Oriented so +X is bow aim direction; fingers wrap cleanly along the vertical riser (Y axis)
        r_span = max(8.0, 14.5 * sc)
        r_thick = max(6.0, 10.6 * sc)
        sw = max(1.0, 1.5 * sc)
        rows = (-0.38, -0.13, 0.13, 0.38)
        fh_each = r_span * 0.28
        parts_r: List[str] = [
            f'<ellipse cx="0" cy="0" rx="{_fmt(r_thick * 0.54)}" ry="{_fmt(r_span * 0.62)}" fill="{INK}" opacity="0.22"/>'
        ]
        for idx_r, cy_frac in enumerate(rows):
            fy = cy_frac * r_span
            fw_mod = 1.05 if idx_r in (1, 2) else 0.94
            fw_r = r_thick * fw_mod
            parts_r.append(
                f'<rect x="{_fmt(-fw_r * 0.48)}" y="{_fmt(fy - fh_each * 0.50)}" '
                f'width="{_fmt(fw_r)}" height="{_fmt(fh_each * 1.02)}" rx="{_fmt(fh_each * 0.46)}" '
                f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            )
            parts_r.append(
                f'<line x1="{_fmt(-fw_r * 0.22)}" y1="{_fmt(fy - fh_each * 0.10)}" '
                f'x2="{_fmt(fw_r * 0.18)}" y2="{_fmt(fy - fh_each * 0.10)}" '
                f'stroke="{fill_hi}" stroke-width="{max(0.75, 1.05 * sc):.1f}" stroke-linecap="round" opacity="0.68"/>'
            )
        # Opposing thumb clasping the top of the riser
        parts_r.append(
            f'<path d="M{_fmt(-r_thick * 0.50)},{_fmt(-r_span * 0.56)} '
            f'Q{_fmt(r_thick * 0.08)},{_fmt(-r_span * 0.68)} {_fmt(r_thick * 0.44)},{_fmt(-r_span * 0.26)} '
            f'Q{_fmt(r_thick * 0.36)},{_fmt(-r_span * 0.04)} {_fmt(-r_thick * 0.06)},{_fmt(-r_span * 0.14)} '
            f'Q{_fmt(-r_thick * 0.46)},{_fmt(-r_span * 0.26)} {_fmt(-r_thick * 0.50)},{_fmt(-r_span * 0.56)} Z" '
            f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        )
        return (
            f'<g class="whs-finger-wrap-riser" transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({wp_ang:.1f})"{op_attr}>'
            + "".join(parts_r)
            + "</g>"
        )

    if grip_kind == "bow_draw":
        # Two-finger archer's draw-pinch clasping the bowstring & arrow nock
        fw = max(4.2, 7.6 * sc)
        fh = max(3.2, 5.2 * sc)
        sw = max(1.0, 1.5 * sc)
        return (
            f'<g class="whs-finger-wrap-draw" transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({wp_ang:.1f})"{op_attr}>'
            f'<rect x="{_fmt(-fw * 0.65)}" y="{_fmt(-fh * 1.25)}" width="{_fmt(fw * 1.35)}" height="{_fmt(fh * 0.95)}" rx="{_fmt(fh * 0.45)}" '
            f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<rect x="{_fmt(-fw * 0.65)}" y="{_fmt(fh * 0.25)}" width="{_fmt(fw * 1.35)}" height="{_fmt(fh * 0.95)}" rx="{_fmt(fh * 0.45)}" '
            f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<line x1="{_fmt(-fw * 0.25)}" y1="{_fmt(-fh * 0.80)}" x2="{_fmt(fw * 0.35)}" y2="{_fmt(-fh * 0.80)}" '
            f'stroke="{fill_hi}" stroke-width="{max(0.8, 1.1 * sc):.1f}" stroke-linecap="round" opacity="0.72"/>'
            f'<line x1="{_fmt(-fw * 0.25)}" y1="{_fmt(fh * 0.72)}" x2="{_fmt(fw * 0.35)}" y2="{_fmt(fh * 0.72)}" '
            f'stroke="{fill_hi}" stroke-width="{max(0.8, 1.1 * sc):.1f}" stroke-linecap="round" opacity="0.72"/>'
            f'</g>'
        )

    # Standard 4-finger curled clasp + overlapping opposing thumb perpendicular to shaft axis (+X)
    f_span = max(8.5, 16.5 * sc)
    f_thick = max(6.0, 11.2 * sc)
    sw = max(1.0, 1.55 * sc)
    # 4 finger columns positioned along X in [-0.46, -0.15, +0.15, +0.46] * f_span
    cols = (-0.42, -0.14, 0.14, 0.42)
    fw_each = f_span * 0.30
    fingers_svg: List[str] = []
    # Subtle contact shadow under fingers onto weapon shaft
    fingers_svg.append(
        f'<ellipse cx="0" cy="{_fmt(f_thick * 0.10)}" rx="{_fmt(f_span * 0.64)}" ry="{_fmt(f_thick * 0.56)}" '
        f'fill="{INK}" opacity="0.24"/>'
    )
    for idx_f, cx_frac in enumerate(cols):
        fx = cx_frac * f_span
        fh_mod = 1.04 if idx_f in (1, 2) else 0.94
        fh = f_thick * fh_mod
        fingers_svg.append(
            f'<rect x="{_fmt(fx - fw_each * 0.52)}" y="{_fmt(-fh * 0.50)}" '
            f'width="{_fmt(fw_each * 1.04)}" height="{_fmt(fh)}" rx="{_fmt(fw_each * 0.46)}" '
            f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
        )
        # Subtle knuckle highlight + crease
        fingers_svg.append(
            f'<line x1="{_fmt(fx - fw_each * 0.12)}" y1="{_fmt(-fh * 0.26)}" '
            f'x2="{_fmt(fx - fw_each * 0.12)}" y2="{_fmt(fh * 0.16)}" '
            f'stroke="{fill_hi}" stroke-width="{max(0.75, 1.05 * sc):.1f}" stroke-linecap="round" opacity="0.68"/>'
        )
    # Opposing overlapping thumb locking diagonally across top of curled fingers
    fingers_svg.append(
        f'<path d="M{_fmt(-f_span * 0.56)},{_fmt(-f_thick * 0.52)} '
        f'Q{_fmt(-f_span * 0.06)},{_fmt(-f_thick * 0.72)} {_fmt(f_span * 0.34)},{_fmt(-f_thick * 0.34)} '
        f'Q{_fmt(f_span * 0.40)},{_fmt(-f_thick * 0.08)} {_fmt(f_span * 0.14)},{_fmt(-f_thick * 0.04)} '
        f'Q{_fmt(-f_span * 0.18)},{_fmt(-f_thick * 0.16)} {_fmt(-f_span * 0.56)},{_fmt(-f_thick * 0.18)} Z" '
        f'fill="{fill_main}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
    )
    fingers_svg.append(
        f'<path d="M{_fmt(-f_span * 0.34)},{_fmt(-f_thick * 0.42)} Q0,{_fmt(-f_thick * 0.52)} {_fmt(f_span * 0.18)},{_fmt(-f_thick * 0.32)}" '
        f'fill="none" stroke="{fill_hi}" stroke-width="{max(0.8, 1.15 * sc):.1f}" stroke-linecap="round" opacity="0.72"/>'
    )
    # Bottom palm shade contour
    fingers_svg.append(
        f'<path d="M{_fmt(-f_span * 0.46)},{_fmt(f_thick * 0.36)} Q0,{_fmt(f_thick * 0.52)} {_fmt(f_span * 0.46)},{_fmt(f_thick * 0.36)}" '
        f'fill="none" stroke="{fill_shade}" stroke-width="{max(0.9, 1.25 * sc):.1f}" stroke-linecap="round" opacity="0.68"/>'
    )
    return (
        f'<g class="whs-finger-wrap" transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({wp_ang:.1f})"{op_attr}>'
        + "".join(fingers_svg)
        + "</g>"
    )


def render_finger_wrap_clasp(
    hx: float,
    hy: float,
    wp_ang_deg: float,
    fore_ang_deg: float = 0.0,
    sc: float = 0.8,
    skin_pal: Optional[Dict[str, str]] = None,
    is_far: bool = False,
    alpha: float = 1.0,
    grip_kind: str = "shaft",
) -> str:
    """Public helper returning a crisp foreground finger-wrap clasp SVG overlay over a weapon shaft."""
    return _finger_wrap_clasp_svg(
        hx, hy, wp_ang_deg, fore_ang_deg, sc,
        skin_pal=skin_pal, is_far=is_far, alpha=alpha, grip_kind=grip_kind,
    )


def _palm_clasp_cap_svg(hx: float, hy: float, ang_deg: float, sc: float, skin_col: str = "#e8b48a") -> str:
    """Backward-compatible wrapper delegating to `_finger_wrap_clasp_svg`."""
    return _finger_wrap_clasp_svg(
        hx, hy, ang_deg, ang_deg, sc,
        skin_pal={"base": skin_col, "shade": "#c48a5c", "light": "#fae0bc", "edge": "#cfa074"},
        is_far=False, alpha=1.0, grip_kind="shaft",
    )


def _arm_manifest_shimmer_svg(
    sx: float,
    sy: float,
    hx: float,
    hy: float,
    vis: float,
    sc: float,
) -> str:
    """Warm-gold manifestation/retraction lotus shimmer along an emerging or retracting deity arm."""
    v = _clamp01(vis, 1.0)
    if v <= 0.02 or v >= 0.98:
        return ""
    imp = math.sin(v * math.pi)
    r_p = (18.0 + 20.0 * imp) * sc
    r_s = (14.0 + 16.0 * imp) * sc
    return (
        f'<g class="whs-arm-manifest-fx" opacity="{min(0.90, 0.28 + 0.62 * imp):.2f}">'
        f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" x2="{_fmt(hx)}" y2="{_fmt(hy)}" '
        f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(8.0 * sc)}" stroke-linecap="round" stroke-dasharray="10 7" opacity="0.52"/>'
        f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(r_s)}" fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(2.8 * sc)}" stroke-dasharray="8 5" opacity="0.72"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_p)}" fill="{GOLD_LIGHT}" opacity="0.28"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_p * 0.72)}" fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(2.6 * sc)}" opacity="0.88"/>'
        f'</g>'
    )


def _retract_weapon_sync_aura_svg(
    hx: float,
    hy: float,
    shimmer: float,
    sc: float,
    aura_col: str,
    trail_col: str,
) -> str:
    """Warm-gold palm-centered aura ring synced to per-arm `retract_t` weapon fade/scale."""
    imp = _clamp01(shimmer, 0.0)
    if imp <= 0.03:
        return ""
    r_out = (22.0 + 18.0 * imp) * sc
    r_in = (10.0 + 8.0 * imp) * sc
    return (
        f'<g class="whs-retract-weapon-sync" opacity="{min(0.92, 0.25 + 0.67 * imp):.2f}">'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_out)}" fill="{trail_col}" opacity="{0.22 * imp:.2f}"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_out * 0.86)}" fill="none" stroke="{aura_col}" '
        f'stroke-width="{_fmt(3.0 * sc)}" stroke-dasharray="8 5" opacity="{0.76 * imp:.2f}"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_in)}" fill="{SOLAR_HALO}" opacity="{0.65 * imp:.2f}"/>'
        f'</g>'
    )


def _strike_whip_smear_svg(
    hx: float,
    hy: float,
    wp_ang_deg: float,
    twist_deg: float,
    sc: float,
    aura_col: str,
    trail_col: str,
) -> str:
    """Warm-crayon crescent smear arc accenting fast-strike wrist-twist follow-through."""
    mag = abs(_safe_float(twist_deg, 0.0))
    if mag < 10.0:
        return ""
    imp = _clamp((mag - 10.0) / 26.0, 0.0, 1.0)
    r = 78.0 * sc
    a0 = math.radians(wp_ang_deg - (34.0 if twist_deg >= 0 else -34.0))
    a1 = math.radians(wp_ang_deg)
    am = (a0 + a1) * 0.5
    p0 = (hx + math.cos(a0) * r, hy + math.sin(a0) * r)
    pm = (hx + math.cos(am) * (r * 1.12), hy + math.sin(am) * (r * 1.12))
    p1 = (hx + math.cos(a1) * r, hy + math.sin(a1) * r)
    return (
        f'<g class="whs-strike-smear" opacity="{0.35 + 0.52 * imp:.2f}">'
        f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
        f'fill="none" stroke="{aura_col}" stroke-width="{_fmt(14.0 * sc)}" stroke-linecap="round" opacity="0.45"/>'
        f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
        f'fill="none" stroke="{trail_col}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
        f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(2.5 * sc)}" stroke-linecap="round" opacity="0.92"/>'
        f'</g>'
    )


def _warm_gold_palm_spark_svg(hx: float, hy: float, intensity: float, sc: float) -> str:
    """Warm-gold palm spark & lotus ring for dynamic weapon passes and per-arm summon swaps."""
    imp = _clamp01(intensity, 0.0)
    if imp <= 0.03:
        return ""
    r_ring = (26.0 + 34.0 * imp) * sc
    r_outer = (38.0 + 24.0 * imp) * sc
    r_inner = 10.5 * sc
    pts = []
    for i in range(12):
        a = (i / 12.0) * math.tau
        r = r_outer if (i % 2 == 0) else r_inner
        pts.append(f"{_fmt(hx + math.cos(a) * r)},{_fmt(hy + math.sin(a) * r)}")
    motes = []
    for k in range(8):
        ang = (k / 8.0) * math.tau + imp * 0.7
        dist = (32.0 + 28.0 * imp) * sc
        mx = hx + math.cos(ang) * dist
        my = hy + math.sin(ang) * dist
        motes.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt((2.4 + 2.4 * (1.0 - 0.4 * imp)) * sc)}" '
            f'fill="{SOLAR_HALO if k % 2 == 0 else GOLD_LIGHT}" opacity="{0.88 * imp:.2f}"/>'
        )
    return (
        f'<g class="whs-palm-spark" opacity="{min(0.96, 0.25 + 0.75 * imp):.2f}">'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_ring * 1.15)}" fill="{GOLD_LIGHT}" opacity="{0.26 * imp:.2f}"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(r_ring)}" fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(4.2 * sc)}" stroke-dasharray="10 6" opacity="{0.82 * imp:.2f}"/>'
        f'<polygon points="{" ".join(pts)}" fill="{SOLAR_HALO}" stroke="{GOLD_DEEP}" stroke-width="{max(1.0, 1.6 * sc):.1f}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(11.0 * sc)}" fill="{WARM_CREAM}" opacity="0.95"/>'
        + "".join(motes)
        + "</g>"
    )


def _fit_multiarm_scale_and_pos(
    W: int,
    H: int,
    arm_count: int,
    view: str,
    canon: str,
) -> Tuple[float, float, float, float]:
    """Return safe `(cx, base_y, char_scale, weapon_scale)` with ZERO border clipping."""
    sc_ref = min(W / 1280.0, H / 720.0)
    vw = _norm_view(view)
    is_ten = arm_count >= 10 or str(canon or "").strip().lower() == "ravana"
    is_eight = arm_count >= 8 and not is_ten
    if vw == "side":
        char_scale = sc_ref * (0.31 if is_ten else (0.34 if is_eight else 0.36))
        cx = W * 0.48
        base_y = H * 0.40
    else:
        char_scale = sc_ref * (0.30 if is_ten else (0.34 if is_eight else 0.36))
        cx = W * 0.50
        base_y = H * (0.42 if is_ten else 0.40)
    weapon_scale = char_scale * 2.15
    return cx, base_y, char_scale, weapon_scale


def multiarm_hand_locked_frame(
    canon: str = "durga",
    view: str = "front",
    phase: float = 0.5,
    action: str = "strike",
    arm_count: Optional[int] = None,
    weapons: Optional[List[str]] = None,
    strike_arm_indices: Optional[List[int]] = None,
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    halo: bool = False,
    uid: Optional[str] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    grip_angles: Optional[Dict[int, float]] = None,
    combat_twist: float = 0.0,
    tilt_deg: Optional[float] = None,
) -> str:
    """Render a multi-armed deity (`2`, `4`, `6`, `8`, `10+` arms) with EVERY arm simultaneously
    hand-locked to its weapon across `front`, `3/4`, and `side` views.

    Upgraded in v47.0.0:
      - Supports per-arm `arm_states` (`retract_t`, `manifest_t`) with synchronized palm lock
        and warm-gold manifestation shimmer.
      - Supports `combat_twist` and explicit `tilt_deg` (torso lean) with pixel-exact FK sync.
      - Crisp foreground finger-wrap clasp overlays matched to the deity's skin palette.
      - Zero overlapping side-view arms, zero inverted grips, zero border clipping, 100% NaN/Inf safe.
    """
    vw = _norm_view(view)
    ph = _clamp01(phase, 0.5)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ctw = _clamp(_safe_float(combat_twist, 0.0), -1.0, 1.0)
    W = max(320, int(_safe_float(width, 1280)))
    H = max(240, int(_safe_float(height, 720)))
    tag = _clean_uid(uid, prefix="mhl")
    canon_key = str(canon or "durga").strip().lower()

    char_obj = _build_canon_character(canon_key, view=vw, facing=fd, halo=halo, uid=f"{tag}_ch", expression="fierce")
    fig = _extract_primary_figure(char_obj)
    arms = ensure_multiarm_rig(fig, arm_count=arm_count, canon=canon_key, view=vw, facing=fd)
    n_arms = len(arms)

    cx, base_y, char_scale, wp_sc = _fit_multiarm_scale_and_pos(W, H, n_arms, vw, canon_key)

    # Dynamic torso lean synced to strike/parry phase or explicit tilt_deg
    if fig is not None:
        if tilt_deg is not None:
            fig.tilt = _clamp(_safe_float(tilt_deg, 0.0), -24.0, 24.0)
        elif action != "hold":
            if ph < 0.24:
                fig.tilt = -5.0 * fd * _ease_in_out(ph / 0.24)
            elif ph < 0.56:
                fig.tilt = _lerp(-5.0, 6.5, _ease_out_cubic((ph - 0.24) / 0.32)) * fd
            else:
                fig.tilt = _lerp(6.5, 0.0, _ease_in_out((ph - 0.56) / 0.44)) * fd

    _safe_place_character(char_obj, cx, base_y, scale=char_scale, flip=False)

    anchors = compute_multiarm_hand_anchors(
        canon_key,
        view=vw,
        facing=fd,
        phase=ph,
        action=action,
        arm_count=n_arms,
        weapons=weapons,
        strike_arm_indices=strike_arm_indices,
        arm_states=arm_states,
        grip_angles=grip_angles,
        combat_twist=ctw,
        px=cx,
        py=base_y,
        scale=char_scale,
        figure=fig,
        apply_to_figure=True,
    )

    skin_pal = _get_fig_skin_palette(fig)
    back_weapons: List[str] = []
    front_weapons: List[str] = []
    smear_fx: List[str] = []
    manifest_fx: List[str] = []

    for anc in anchors:
        vis = _clamp01(anc.get("visibility", 1.0), 1.0)
        if vis <= 0.03:
            continue
        pol = get_weapon_return_policy(anc["weapon"])
        spin = ph * 1080.0 if pol["family"] == "chakra" else 0.0
        w_sc_arm = wp_sc * _safe_float(anc.get("weapon_scale_factor", 0.16 + 0.84 * vis), 1.0)
        w_alpha = _clamp01(anc.get("weapon_alpha", vis), 1.0)
        retract_shimmer = _clamp01(anc.get("retract_shimmer", 0.0), 0.0)

        w_svg = _render_weapon_svg(
            pol,
            anc["x"],
            anc["y"],
            anc["weapon_angle_deg"],
            w_sc_arm,
            tag=f"{tag}_w{anc['arm_index']}",
            spin_deg=spin,
            glow=0.90 if anc["is_striking"] else 0.72,
            alpha=w_alpha,
        )
        grip_kind = "chakra_tip" if pol["family"] == "chakra" else "shaft"
        px_c, py_c = anc.get("palm_anchor", (anc["x"], anc["y"]))
        clasp_svg = _finger_wrap_clasp_svg(
            anc["x"] if grip_kind == "chakra_tip" else px_c,
            anc["y"] if grip_kind == "chakra_tip" else py_c,
            anc["weapon_angle_deg"],
            anc["forearm_angle_deg"],
            max(0.28, w_sc_arm),
            skin_pal=skin_pal,
            is_far=bool(anc.get("is_far", False)),
            alpha=w_alpha,
            grip_kind=grip_kind,
        )
        if anc["z_layer"] == "back":
            back_weapons.append(w_svg)
            back_weapons.append(clasp_svg)
        else:
            front_weapons.append(w_svg)
            front_weapons.append(clasp_svg)

        if 0.03 < vis < 0.98:
            sx_w, sy_w = anc["shoulder"]
            manifest_fx.append(_arm_manifest_shimmer_svg(sx_w, sy_w, anc["x"], anc["y"], vis, wp_sc))
            if retract_shimmer > 0.03:
                manifest_fx.append(
                    _retract_weapon_sync_aura_svg(
                        anc["x"], anc["y"], retract_shimmer, wp_sc, pol["aura_color"], pol["trail_color"]
                    )
                )

        if anc["is_striking"]:
            smear_fx.append(
                _strike_whip_smear_svg(
                    anc["x"], anc["y"], anc["weapon_angle_deg"], anc["wrist_twist_deg"],
                    w_sc_arm, pol["aura_color"], pol["trail_color"]
                )
            )

    layers: List[str] = [
        _arena_bg_svg(W, H, bg, uid=tag, caster_x=cx, target_x=cx),
        f'<g id="{tag}_back_weapons">\n' + "\n".join(back_weapons) + "\n</g>",
        f'<g id="{tag}_deity">\n{_extract_svg(char_obj)}\n</g>',
        f'<g id="{tag}_manifest_fx">\n' + "\n".join(manifest_fx) + "\n</g>",
        f'<g id="{tag}_smears">\n' + "\n".join(smear_fx) + "\n</g>",
        f'<g id="{tag}_front_weapons">\n' + "\n".join(front_weapons) + "\n</g>",
    ]

    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=ph, intensity=0.14, tone="parchment", seed=43, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(layers)
    defs_line = f"<defs>{_CRAYON_FILTER_DEF}</defs>\n" if 'id="crayon"' not in body else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'data-canon="{_xml_escape(canon_key)}" data-arm-count="{n_arms}" '
        f'data-action="{_xml_escape(str(action))}" data-phase="{ph:.3f}" '
        f'data-view="{_xml_escape(vw)}">\n'
        f"{defs_line}"
        f"{body}\n"
        f"</svg>"
    )


def multi_arm_hand_sync_frame(
    canon: str = "durga",
    view: str = "front",
    phase: float = 0.5,
    action: str = "strike",
    arm_count: Optional[int] = None,
    weapons: Optional[List[str]] = None,
    strike_arm_indices: Optional[List[int]] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    grip_angles: Optional[Dict[int, float]] = None,
    combat_twist: float = 0.0,
    tilt_deg: Optional[float] = None,
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """High-precision multi-arm weapon hand-sync frame with per-arm `grip_angle_deg`, `retract_t` fade/scale sync & combat twist."""
    return multiarm_hand_locked_frame(
        canon=canon,
        view=view,
        phase=phase,
        action=action,
        arm_count=arm_count,
        weapons=weapons,
        strike_arm_indices=strike_arm_indices,
        facing=facing,
        width=width,
        height=height,
        bg=bg,
        halo=halo,
        uid=uid,
        arm_states=arm_states,
        grip_angles=grip_angles,
        combat_twist=combat_twist,
        tilt_deg=tilt_deg,
    )


def compute_weapon_swap_state(
    src_palm: Tuple[float, float],
    dst_palm: Tuple[float, float],
    src_angle_deg: float,
    dst_angle_deg: float,
    phase: float,
    width: int = 1280,
    height: int = 720,
    head_clear_y: Optional[float] = None,
    view: str = "3/4",
    facing: int = 1,
) -> Dict[str, Any]:
    """Compute face-safe parabolic arc & continuous shortest-path catch alignment for mid-air weapon swap.

    Guarantees:
      - In `front`/`3/4` views, arcs cleanly ABOVE `head_clear_y` (never cutting across the deity's face/eyes!)
        while clamping strictly inside `[52, W - 52]` x `[48, H - 48]` for zero border clipping.
      - In `side` view, arcs cleanly forward-upward in front of the torso.
      - Uses shortest-path normalized angular delta + single heroic flip (`+/-360 deg`) so the weapon
        leaves `src_palm` at exact `src_angle_deg` and snaps into `dst_palm` at exact `dst_angle_deg`
        with 0.0 deg angular discontinuity at catch (`phase = 0.74`).
    """
    ph = _clamp01(phase, 0.5)
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    W = max(320, int(_safe_float(width, 1280)))
    H = max(240, int(_safe_float(height, 720)))

    sx = _safe_float(src_palm[0], W * 0.4)
    sy = _safe_float(src_palm[1], H * 0.5)
    dx = _safe_float(dst_palm[0], W * 0.6)
    dy = _safe_float(dst_palm[1], H * 0.5)
    a_src = _safe_float(src_angle_deg, 0.0)
    a_dst = _safe_float(dst_angle_deg, 0.0)

    # Shortest-path angular delta in (-180, +180] + single clean heroic 360-deg flourish
    raw_delta = ((a_dst - a_src + 180.0) % 360.0) - 180.0
    spin_dir = 1.0 if (dx - sx) >= 0.0 else -1.0
    total_delta = raw_delta + 360.0 * spin_dir

    # Compute face-safe Bezier control point
    mid_x = (sx + dx) * 0.5
    if vw == "side":
        arc_ctrl_x = _clamp(mid_x + fd * min(120.0, W * 0.14), 56.0, W - 56.0)
        arc_ctrl_y = _clamp(min(sy, dy) - min(150.0, H * 0.24), 50.0, H - 50.0)
    else:
        arc_ctrl_x = _clamp(mid_x, 60.0, W - 60.0)
        # Quadratic Bezier apex at t=0.5 is 0.25*sy + 0.5*ctrl_y + 0.25*dy -> solve for apex <= target_apex_y
        # target_apex_y sits cleanly above head_clear_y (crown top) with safe top margin >= 54px
        default_clear = max(56.0, H * 0.15)
        target_apex_y = _clamp(_safe_float(head_clear_y, default_clear) - max(22.0, H * 0.05), max(46.0, H * 0.13), H * 0.26)
        needed_ctrl_y = 2.0 * target_apex_y - 0.5 * (sy + dy)
        # Allow ctrl_y slightly negative if needed so the *evaluated* curve apex clears the crown cleanly,
        # while strictly clamping evaluated (wx, wy) inside [50, H - 50]!
        arc_ctrl_y = _clamp(needed_ctrl_y, -H * 0.45, min(sy, dy) - 80.0)

    if ph < 0.24:
        t = _ease_in_out(ph / 0.24)
        return {
            "stage": "windup_pass",
            "t": t,
            "x": sx,
            "y": sy,
            "angle_deg": a_src - 14.0 * spin_dir * t,
            "arc_ctrl": (arc_ctrl_x, arc_ctrl_y),
            "trail_pts": [],
            "src_spark": max(0.0, (ph - 0.12) / 0.12) * 0.78 if ph > 0.12 else 0.0,
            "dst_spark": 0.0,
            "in_hand": "src",
        }
    if ph < 0.74:
        t = _ease_in_out((ph - 0.24) / 0.50)
        wx = (1.0 - t) ** 2 * sx + 2.0 * (1.0 - t) * t * arc_ctrl_x + t ** 2 * dx
        wy = (1.0 - t) ** 2 * sy + 2.0 * (1.0 - t) * t * arc_ctrl_y + t ** 2 * dy
        wx = _clamp(wx, 52.0, W - 52.0)
        wy = _clamp(wy, 48.0, H - 48.0)
        w_ang = a_src + total_delta * t
        trail_pts: List[Tuple[float, float]] = []
        for k in range(16):
            tk = max(0.0, t - (1.0 - k / 15.0) * 0.52)
            tx_k = (1.0 - tk) ** 2 * sx + 2.0 * (1.0 - tk) * tk * arc_ctrl_x + tk ** 2 * dx
            ty_k = (1.0 - tk) ** 2 * sy + 2.0 * (1.0 - tk) * tk * arc_ctrl_y + tk ** 2 * dy
            trail_pts.append((_clamp(tx_k, 40.0, W - 40.0), _clamp(ty_k, 40.0, H - 40.0)))
        return {
            "stage": "midair_pass",
            "t": t,
            "x": wx,
            "y": wy,
            "angle_deg": w_ang,
            "arc_ctrl": (arc_ctrl_x, arc_ctrl_y),
            "trail_pts": trail_pts,
            "src_spark": max(0.18, 1.0 - t * 1.25),
            "dst_spark": max(0.20, t * 1.08),
            "in_hand": "air",
        }

    t = _ease_out_cubic((ph - 0.74) / 0.26)
    settle_twist = 20.0 * spin_dir * math.sin(t * math.pi) * (1.0 - 0.65 * t)
    return {
        "stage": "caught_swap",
        "t": t,
        "x": dx,
        "y": dy,
        "angle_deg": a_dst + settle_twist,
        "arc_ctrl": (arc_ctrl_x, arc_ctrl_y),
        "trail_pts": [],
        "src_spark": 0.0,
        "dst_spark": max(0.0, 1.0 - t * 0.85),
        "in_hand": "dst",
    }


def weapon_hand_swap_frame(
    canon: str = "durga",
    weapon: str = "trishula",
    from_arm: int = 0,
    to_arm: int = 1,
    phase: float = 0.5,
    view: str = "3/4",
    mode: str = "pass",
    swap_weapon: Optional[str] = None,
    arm_count: Optional[int] = None,
    arm_weapons: Optional[Dict[int, str]] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    grip_angles: Optional[Dict[int, float]] = None,
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Render a smooth dynamic mid-motion weapon pass or per-arm weapon summon/swap.

    Modes:
      - `mode="pass"` (default): Smoothly transfers `weapon` (e.g. `trishula`, `kaumodaki`,
        `hanuman_gada`, `khadga`) from `from_arm` to `to_arm` along a warm-gold parabolic arc
        with release spark (`0.22-0.36`), mid-air spin (`0.24-0.74`), warm-gold palm catch spark
        (`0.72-0.98`), and wrist-twist settle — while all other arms remain hand-locked!
      - `mode="summon_swap"`: Dissolves `weapon` on `from_arm` into warm-gold motes and
        summons `swap_weapon` directly into `from_arm`'s exact palm with a warm-gold palm spark!

    Guaranteed `NaN`/`Inf` phase safety and zero border clipping across `front`, `3/4`, `side`.
    """
    vw = _norm_view(view)
    ph = _clamp01(phase, 0.5)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    W = max(320, int(_safe_float(width, 1280)))
    H = max(240, int(_safe_float(height, 720)))
    tag = _clean_uid(uid, prefix="whsw")
    canon_key = str(canon or "durga").strip().lower()
    mode_key = str(mode or "pass").strip().lower()
    if mode_key not in ("pass", "summon_swap"):
        mode_key = "pass"

    pol_main = get_weapon_return_policy(weapon)
    pol_swap = get_weapon_return_policy(swap_weapon or "kaumodaki") if mode_key == "summon_swap" else pol_main

    char_obj = _build_canon_character(canon_key, view=vw, facing=fd, halo=halo, uid=f"{tag}_ch", expression="fierce")
    fig = _extract_primary_figure(char_obj)
    arms = ensure_multiarm_rig(fig, arm_count=arm_count, canon=canon_key, view=vw, facing=fd)
    n_arms = len(arms)

    src_idx = int(_safe_float(from_arm, 0)) % max(1, n_arms)
    dst_idx = int(_safe_float(to_arm, 1)) % max(1, n_arms)
    if mode_key == "pass" and dst_idx == src_idx and n_arms > 1:
        dst_idx = (src_idx + 1) % n_arms

    cx, base_y, char_scale, wp_sc = _fit_multiarm_scale_and_pos(W, H, n_arms, vw, canon_key)
    if mode_key == "pass" and vw != "side":
        char_scale *= 0.88
        wp_sc *= 0.88
        base_y = H * 0.46

    # Subtle torso shift during transfer
    if fig is not None:
        fig.tilt = 3.5 * math.sin(ph * math.pi) * fd

    _safe_place_character(char_obj, cx, base_y, scale=char_scale, flip=False)

    # Prepare per-arm weapon roster (other arms keep their weapons locked!)
    roster = _default_multiarm_weapons(canon_key, n_arms)
    if isinstance(arm_weapons, dict):
        for k, v in arm_weapons.items():
            ik = int(_safe_float(k, -1))
            if 0 <= ik < n_arms and v:
                roster[ik] = _norm_weapon_key(v)
    roster[src_idx] = pol_main["weapon"]

    # Base multi-arm anchors (computed first, then we refine src_idx / dst_idx for swap choreography)
    anchors = compute_multiarm_hand_anchors(
        canon_key,
        view=vw,
        facing=fd,
        phase=ph,
        action="hold",
        arm_count=n_arms,
        weapons=roster,
        strike_arm_indices=[],
        arm_states=arm_states,
        grip_angles=grip_angles,
        px=cx,
        py=base_y,
        scale=char_scale,
        figure=fig,
        apply_to_figure=True,
    )

    # Refine src_idx & dst_idx arm hand-poses & slight reach toward transfer arc
    if fig is not None and n_arms > 0:
        if mode_key == "pass":
            arms[src_idx].hand = "fist" if ph < 0.24 else "open"
            arms[dst_idx].hand = "open" if ph < 0.74 else "fist"
            # Subtle inward-upward toss on src_idx and catching lift on dst_idx
            toss_lift = 18.0 * math.sin(_clamp01((ph - 0.10) / 0.35) * math.pi) if 0.10 <= ph <= 0.45 else 0.0
            catch_lift = 16.0 * math.sin(_clamp01((ph - 0.58) / 0.36) * math.pi) if 0.58 <= ph <= 0.94 else 0.0
            arms[src_idx].fore = _safe_float(arms[src_idx].fore, 60.0) + toss_lift
            arms[dst_idx].fore = _safe_float(arms[dst_idx].fore, 60.0) + catch_lift
        else:
            arms[src_idx].hand = "open" if (0.32 <= ph <= 0.68) else "fist"
            arms[src_idx].fore = _safe_float(arms[src_idx].fore, 60.0) + 14.0 * math.sin(ph * math.pi)

        _redraw_figure_arms(fig, view=vw)

        # Re-read exact world palm positions for src_idx and dst_idx after pose refinement
        tilt_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0)
        pose_str = getattr(fig, "pose", "stand")
        piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
        age = getattr(fig, "age", "adult")
        dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0
        for upd_idx in {src_idx, dst_idx}:
            fk_u = _compute_figure_arm_fk_local(fig, arms[upd_idx], view=vw, facing=fd)
            e_w = _local_to_world(*fk_u["elbow_local"], cx, base_y, char_scale, False, tilt_deg, piv, dy_child)
            w_w = _local_to_world(*fk_u["wrist_local"], cx, base_y, char_scale, False, tilt_deg, piv, dy_child)
            p_w = _local_to_world(*fk_u["palm_local"], cx, base_y, char_scale, False, tilt_deg, piv, dy_child)
            fa = math.degrees(math.atan2(w_w[1] - e_w[1], w_w[0] - e_w[0]))
            anchors[upd_idx]["elbow"] = e_w
            anchors[upd_idx]["wrist"] = w_w
            anchors[upd_idx]["palm"] = p_w
            anchors[upd_idx]["x"] = p_w[0]
            anchors[upd_idx]["y"] = p_w[1]
            anchors[upd_idx]["forearm_angle_deg"] = fa
            anchors[upd_idx]["weapon_angle_deg"] = _compute_weapon_grip_angle(
                fa, 0.0, pol_main["family"], anchors[upd_idx]["sd"], vw, fd, is_striking=False
            )

    src_anc = anchors[src_idx]
    dst_anc = anchors[dst_idx]
    skin_pal = _get_fig_skin_palette(fig)
    skin_col = skin_pal['base']

    back_weapons: List[str] = []
    front_weapons: List[str] = []
    fx_layers: List[str] = []

    # Render all NON-swapping arms cleanly hand-locked to their weapons
    skip_indices = {src_idx, dst_idx} if mode_key == "pass" else {src_idx}
    for anc in anchors:
        if anc["arm_index"] in skip_indices:
            continue
        vis_n = _clamp01(anc.get("visibility", 1.0), 1.0)
        if vis_n <= 0.03:
            continue
        pol = get_weapon_return_policy(anc["weapon"])
        spin = ph * 960.0 if pol["family"] == "chakra" else 0.0
        w_sc_n = wp_sc * _safe_float(anc.get("weapon_scale_factor", 1.0), 1.0)
        w_al_n = _clamp01(anc.get("weapon_alpha", 1.0), 1.0)
        w_svg = _render_weapon_svg(
            pol, anc["x"], anc["y"], anc["weapon_angle_deg"], w_sc_n,
            tag=f"{tag}_s{anc['arm_index']}", spin_deg=spin, glow=0.68, alpha=w_al_n,
        )
        gk_n = "chakra_tip" if pol["family"] == "chakra" else "shaft"
        px_n, py_n = anc.get("palm_anchor", (anc["x"], anc["y"]))
        cl_n = _finger_wrap_clasp_svg(
            anc["x"] if gk_n == "chakra_tip" else px_n,
            anc["y"] if gk_n == "chakra_tip" else py_n,
            anc["weapon_angle_deg"], anc["forearm_angle_deg"], max(0.28, w_sc_n),
            skin_pal=skin_pal, is_far=bool(anc.get("is_far", False)), alpha=w_al_n, grip_kind=gk_n,
        )
        if anc["z_layer"] == "back":
            back_weapons.append(w_svg)
            back_weapons.append(cl_n)
        else:
            front_weapons.append(w_svg)
            front_weapons.append(cl_n)

    # Render dynamic transfer / summon swap
    swap_stage = "hold_src"
    if mode_key == "pass":
        sx, sy = src_anc["x"], src_anc["y"]
        dx, dy = dst_anc["x"], dst_anc["y"]
        a_src = src_anc["weapon_angle_deg"]
        a_dst = dst_anc["weapon_angle_deg"]

        # Compute crown-top clearance in world space so mid-air pass NEVER cuts across the deity's face!
        _, crown_world_y = _local_to_world(540.0, 320.0, cx, base_y, char_scale, False, _safe_float(getattr(fig, "tilt", 0.0), 0.0))
        sw_st = compute_weapon_swap_state(
            (sx, sy), (dx, dy), a_src, a_dst, ph,
            width=W, height=H, head_clear_y=crown_world_y, view=vw, facing=fd,
        )
        swap_stage = sw_st["stage"]
        wx, wy, w_ang = sw_st["x"], sw_st["y"], sw_st["angle_deg"]
        if sw_st["trail_pts"]:
            fx_layers.append(_trail_arc_svg(sw_st["trail_pts"], SAFFRON, GOLD_LIGHT, wp_sc * 1.06, alpha=0.90))
        if sw_st["src_spark"] > 0.03:
            fx_layers.append(_warm_gold_palm_spark_svg(sx, sy, sw_st["src_spark"], wp_sc * 0.92))
        if sw_st["dst_spark"] > 0.03:
            fx_layers.append(_warm_gold_palm_spark_svg(dx, dy, sw_st["dst_spark"], wp_sc * (1.15 if swap_stage == "caught_swap" else 0.92)))

        sc_pass = wp_sc * (1.14 if swap_stage == "midair_pass" else 1.05)
        spin_pass = sw_st["t"] * 720.0 if (swap_stage == "midair_pass" and pol_main["family"] == "chakra") else 0.0
        front_weapons.append(_render_weapon_svg(pol_main, wx, wy, w_ang, sc_pass, tag=f"{tag}_pass", spin_deg=spin_pass, glow=0.96 if swap_stage == "midair_pass" else 0.90))
        gk_p = "chakra_tip" if pol_main["family"] == "chakra" else "shaft"
        if sw_st["in_hand"] == "src":
            front_weapons.append(_finger_wrap_clasp_svg(sx, sy, w_ang, src_anc["forearm_angle_deg"], wp_sc, skin_pal=skin_pal, is_far=bool(src_anc.get("is_far", False)), grip_kind=gk_p))
        elif sw_st["in_hand"] == "dst":
            front_weapons.append(_finger_wrap_clasp_svg(dx, dy, w_ang, dst_anc["forearm_angle_deg"], wp_sc, skin_pal=skin_pal, is_far=bool(dst_anc.get("is_far", False)), grip_kind=gk_p))
    else:
        # mode == "summon_swap": dissolve old weapon on src_idx, burst warm-gold palm spark, materialize swap_weapon
        sx, sy = src_anc["x"], src_anc["y"]
        a_src = src_anc["weapon_angle_deg"]
        if ph < 0.45:
            swap_stage = "dissolve_old"
            t = _ease_in_out(ph / 0.45)
            old_alpha = max(0.0, 1.0 - t * 1.15)
            if old_alpha > 0.04:
                front_weapons.append(_render_weapon_svg(pol_main, sx, sy, a_src, wp_sc * (1.05 - 0.35 * t), tag=f"{tag}_old", alpha=old_alpha, glow=0.90))
            fx_layers.append(_warm_gold_palm_spark_svg(sx, sy, t, wp_sc * 1.10))
        elif ph < 0.60:
            swap_stage = "palm_spark_peak"
            t = (ph - 0.45) / 0.15
            fx_layers.append(_warm_gold_palm_spark_svg(sx, sy, 1.0, wp_sc * 1.30))
            front_weapons.append(_render_weapon_svg(pol_swap, sx, sy, a_src, wp_sc * (0.72 + 0.34 * t), tag=f"{tag}_new", alpha=min(1.0, 0.35 + 0.65 * t), glow=1.0))
        else:
            swap_stage = "summon_locked"
            t = _ease_out_cubic((ph - 0.60) / 0.40)
            settle_twist = 20.0 * math.sin(t * math.pi) * (1.0 - 0.5 * t)
            w_ang_sum = a_src + settle_twist
            fx_layers.append(_warm_gold_palm_spark_svg(sx, sy, max(0.0, 1.0 - t * 1.1), wp_sc * 1.15))
            front_weapons.append(_render_weapon_svg(pol_swap, sx, sy, w_ang_sum, wp_sc * 1.06, tag=f"{tag}_new", glow=0.90))
            gk_s = "chakra_tip" if pol_swap["family"] == "chakra" else "shaft"
            front_weapons.append(_finger_wrap_clasp_svg(sx, sy, w_ang_sum, src_anc["forearm_angle_deg"], wp_sc, skin_pal=skin_pal, is_far=bool(src_anc.get("is_far", False)), grip_kind=gk_s))

    layers: List[str] = [
        _arena_bg_svg(W, H, bg, uid=tag, caster_x=cx, target_x=cx),
        f'<g id="{tag}_back_weapons">\n' + "\n".join(back_weapons) + "\n</g>",
        f'<g id="{tag}_deity">\n{_extract_svg(char_obj)}\n</g>',
        f'<g id="{tag}_swap_fx">\n' + "\n".join(fx_layers) + "\n</g>",
        f'<g id="{tag}_front_weapons">\n' + "\n".join(front_weapons) + "\n</g>",
    ]

    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=ph, intensity=0.14, tone="parchment", seed=44, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(layers)
    defs_line = f"<defs>{_CRAYON_FILTER_DEF}</defs>\n" if 'id="crayon"' not in body else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'data-canon="{_xml_escape(canon_key)}" data-arm-count="{n_arms}" '
        f'data-weapon="{_xml_escape(pol_main["weapon"])}" data-swap-mode="{_xml_escape(mode_key)}" '
        f'data-from-arm="{src_idx}" data-to-arm="{dst_idx}" '
        f'data-stage="{_xml_escape(swap_stage)}" data-phase="{ph:.3f}" '
        f'data-view="{_xml_escape(vw)}">\n'
        f"{defs_line}"
        f"{body}\n"
        f"</svg>"
    )



# ---------------------------------------------------------------------------
# 10. TWO-HANDED WEAPON GRIP PRECISION ENGINE (KODANDA BOW, TRISHULA, GADA)
# ---------------------------------------------------------------------------


def _render_two_hand_bow_svg(
    policy_info: Dict[str, Any],
    bow_palm: Tuple[float, float],
    draw_palm: Tuple[float, float],
    aim_deg: float,
    sc: float,
    tag: str,
    released: bool = False,
    release_t: float = 0.0,
    glow: float = 0.90,
) -> str:
    """Render a divine recurve bow (`kodanda`, `gandiva`, `pinaka`, `sharanga`, `vijaya`)
    with its riser strictly locked to `bow_palm`, its taut V-shaped bowstring anchored to
    the EXACT world coordinates of `draw_palm`, and a celestial arrow aligned along the aim axis.
    """
    bx, by = _safe_float(bow_palm[0], 0.0), _safe_float(bow_palm[1], 0.0)
    dx, dy = _safe_float(draw_palm[0], bx - 40.0), _safe_float(draw_palm[1], by)
    sc = max(0.20, _safe_float(sc, 0.85))
    aim_rad = math.radians(_safe_float(aim_deg, 0.0))
    c1 = policy_info["primary_color"]
    c_aura = policy_info["aura_color"]
    c_trail = policy_info["trail_color"]
    sw = max(1.3, 2.2 * sc)

    # Bow limb tips in world space (bow riser is at (bx, by), belly curves toward +aim)
    ca, sa = math.cos(aim_rad), math.sin(aim_rad)
    # Local bow tip offsets: (-30*sc, -92*sc) and (-30*sc, +92*sc)
    lx_tip = -30.0 * sc
    ly_tip = 92.0 * sc
    top_x = bx + lx_tip * ca - (-ly_tip) * sa
    top_y = by + lx_tip * sa + (-ly_tip) * ca
    bot_x = bx + lx_tip * ca - ly_tip * sa
    bot_y = by + lx_tip * sa + ly_tip * ca

    # String midpoint when released vibrates slightly around rest line
    if released:
        vib = 6.0 * sc * math.sin(_clamp01(release_t) * math.tau * 3.0) * (1.0 - _clamp01(release_t))
        str_x = (top_x + bot_x) * 0.5 + vib * ca
        str_y = (top_y + bot_y) * 0.5 + vib * sa
    else:
        str_x, str_y = dx, dy

    # Arrow runs from draw_palm through bow_palm along aim vector
    arrow_svg = ""
    if not released:
        arr_len_front = 64.0 * sc
        tip_ax = bx + arr_len_front * ca
        tip_ay = by + arr_len_front * sa
        # Arrowhead polygon aligned with aim
        nx, ny = -sa, ca
        ah_b_x = tip_ax - 18.0 * sc * ca
        ah_b_y = tip_ay - 18.0 * sc * sa
        ah_pts = (
            f"{_fmt(tip_ax)},{_fmt(tip_ay)} "
            f"{_fmt(ah_b_x + 8.5 * sc * nx)},{_fmt(ah_b_y + 8.5 * sc * ny)} "
            f"{_fmt(ah_b_x - 8.5 * sc * nx)},{_fmt(ah_b_y - 8.5 * sc * ny)}"
        )
        # Fletching near draw palm
        fl_x = dx + 14.0 * sc * ca
        fl_y = dy + 14.0 * sc * sa
        arrow_svg = (
            f'<g class="whs-nocked-arrow">'
            f'<line x1="{_fmt(dx)}" y1="{_fmt(dy)}" x2="{_fmt(tip_ax)}" y2="{_fmt(tip_ay)}" '
            f'stroke="{c_aura}" stroke-width="{_fmt(8.0 * sc)}" stroke-linecap="round" opacity="{0.28 * glow:.2f}"/>'
            f'<line x1="{_fmt(dx)}" y1="{_fmt(dy)}" x2="{_fmt(tip_ax)}" y2="{_fmt(tip_ay)}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(4.2 * sc)}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(dx)}" y1="{_fmt(dy)}" x2="{_fmt(tip_ax)}" y2="{_fmt(tip_ay)}" '
            f'stroke="{INK}" stroke-width="{_fmt(1.3 * sc)}" stroke-linecap="round"/>'
            f'<polygon points="{ah_pts}" fill="{SOLAR_HALO}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}" stroke-linejoin="round"/>'
            f'<polygon points="{_fmt(dx)},{_fmt(dy)} {_fmt(dx - 8 * sc * ca + 9 * sc * nx)},{_fmt(dy - 8 * sc * sa + 9 * sc * ny)} {_fmt(fl_x + 3 * sc * nx)},{_fmt(fl_y + 3 * sc * ny)}" '
            f'fill="{VERMILION}" stroke="{INK}" stroke-width="{max(0.9, 1.2 * sc):.1f}"/>'
            f'<polygon points="{_fmt(dx)},{_fmt(dy)} {_fmt(dx - 8 * sc * ca - 9 * sc * nx)},{_fmt(dy - 8 * sc * sa - 9 * sc * ny)} {_fmt(fl_x - 3 * sc * nx)},{_fmt(fl_y - 3 * sc * ny)}" '
            f'fill="{VERMILION}" stroke="{INK}" stroke-width="{max(0.9, 1.2 * sc):.1f}"/>'
            f'<circle cx="{_fmt(tip_ax)}" cy="{_fmt(tip_ay)}" r="{_fmt(12.0 * sc)}" fill="{c_trail}" opacity="{0.34 * glow:.2f}"/>'
            f'</g>'
        )

    # Prefer museum-grade v98 unique Celestial Bow rendering from weapon_archery.py
    w_key = str(policy_info.get("weapon", "kodanda")).strip().lower()
    archery_key = "sharnga" if w_key == "sharanga" else w_key
    if archery_key in (
        "gandiva", "vijaya", "kodanda", "sharnga", "pinaka",
        "gangeya_bow", "acharya_bow", "raudra_bow", "shweta_bow", "uttara_bow",
    ):
        try:
            import weapon_archery as _wa
            draw_dist = math.hypot(bx - dx, by - dy)
            draw_amt = _clamp01((draw_dist - 14.0 * sc) / max(18.0 * sc, 52.0 * sc), 0.72) if not released else 0.0
            vib_u = _clamp01(release_t, 0.0) if released else 0.0
            bow_svg, _meta = _wa._render_dhanush_bow(
                bow_hand=(bx, by),
                draw_hand=(dx, dy),
                facing=1 if ca >= 0.0 else -1,
                draw_amt=draw_amt,
                string_locked=(not released),
                aim_vec=(ca, sa),
                vib_u=vib_u,
                scale=0.60 * sc,
                bow_name=archery_key,
            )
            if bow_svg:
                return (
                    f'<g class="whs-twohand-bow whs-bow-{_xml_escape(archery_key)}" id="{tag}_bow">'
                    f'{bow_svg}'
                    f'{arrow_svg}'
                    f'</g>'
                )
        except Exception:
            pass

    return (
        f'<g class="whs-twohand-bow" id="{tag}_bow">'
        # Taut V-shaped bowstring anchored to exact draw_palm world coordinates
        f'<path d="M{_fmt(top_x)},{_fmt(top_y)} L{_fmt(str_x)},{_fmt(str_y)} L{_fmt(bot_x)},{_fmt(bot_y)}" '
        f'fill="none" stroke="{INK}" stroke-width="{max(2.0, 3.4 * sc):.1f}" stroke-linejoin="round" opacity="0.55"/>'
        f'<path d="M{_fmt(top_x)},{_fmt(top_y)} L{_fmt(str_x)},{_fmt(str_y)} L{_fmt(bot_x)},{_fmt(bot_y)}" '
        f'fill="none" stroke="{WARM_CREAM}" stroke-width="{max(1.3, 2.2 * sc):.1f}" stroke-linejoin="round"/>'
        # Divine recurve bow limbs centered at exact bow_palm (bx, by)
        f'<g transform="translate({_fmt(bx)} {_fmt(by)}) rotate({aim_deg:.1f})">'
        f'<path d="M{_fmt(-30 * sc)},{_fmt(-92 * sc)} C{_fmt(16 * sc)},{_fmt(-74 * sc)} {_fmt(24 * sc)},{_fmt(-28 * sc)} {_fmt(4 * sc)},0 '
        f'C{_fmt(24 * sc)},{_fmt(28 * sc)} {_fmt(16 * sc)},{_fmt(74 * sc)} {_fmt(-30 * sc)},{_fmt(92 * sc)}" '
        f'fill="none" stroke="{INK}" stroke-width="{_fmt(12.0 * sc)}" stroke-linecap="round"/>'
        f'<path d="M{_fmt(-30 * sc)},{_fmt(-92 * sc)} C{_fmt(16 * sc)},{_fmt(-74 * sc)} {_fmt(24 * sc)},{_fmt(-28 * sc)} {_fmt(4 * sc)},0 '
        f'C{_fmt(24 * sc)},{_fmt(28 * sc)} {_fmt(16 * sc)},{_fmt(74 * sc)} {_fmt(-30 * sc)},{_fmt(92 * sc)}" '
        f'fill="none" stroke="{c1}" stroke-width="{_fmt(7.6 * sc)}" stroke-linecap="round"/>'
        f'<path d="M{_fmt(-24 * sc)},{_fmt(-82 * sc)} C{_fmt(12 * sc)},{_fmt(-66 * sc)} {_fmt(18 * sc)},{_fmt(-24 * sc)} {_fmt(3 * sc)},0 '
        f'C{_fmt(18 * sc)},{_fmt(24 * sc)} {_fmt(12 * sc)},{_fmt(66 * sc)} {_fmt(-24 * sc)},{_fmt(82 * sc)}" '
        f'fill="none" stroke="{SOLAR_HALO}" stroke-width="{_fmt(2.0 * sc)}" stroke-linecap="round" opacity="0.72"/>'
        f'<rect x="{_fmt(-5 * sc)}" y="{_fmt(-15 * sc)}" width="{_fmt(14 * sc)}" height="{_fmt(30 * sc)}" rx="{_fmt(3.5 * sc)}" '
        f'fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="{max(1.1, 1.6 * sc):.1f}"/>'
        f'<circle cx="{_fmt(-30 * sc)}" cy="{_fmt(-92 * sc)}" r="{_fmt(4.8 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
        f'<circle cx="{_fmt(-30 * sc)}" cy="{_fmt(92 * sc)}" r="{_fmt(4.8 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
        f'</g>'
        f'{arrow_svg}'
        f'</g>'
    )


def compute_two_hand_weapon_anchors(
    canon: str = "rama",
    weapon: str = "kodanda",
    view: str = "3/4",
    facing: int = 1,
    phase: float = 0.5,
    action: Optional[str] = None,
    *,
    tilt_deg: Optional[float] = None,
    combat_twist: float = 0.0,
    px: float = 640.0,
    py: float = 340.0,
    scale: float = 0.36,
    flip: bool = False,
    figure: Any = None,
    apply_to_figure: bool = False,
) -> Dict[str, Any]:
    """Solve dual-arm IK & exact FK palm anchors for two-handed weapons across `front`, `3/4`, `side`.

    Supported two-handed weapon families:
      - `bow` (`kodanda`, `gandiva`, `vijaya`, `sharanga`, `pinaka`):
          lead palm locks onto the bow riser; draw palm pulls the bowstring & arrow nock.
      - `trident` (`trishula`, `trishula_astra`):
          upper and lower palms lock onto spaced grip wraps along the Trishula shaft;
          exact shaft angle is derived directly from `upper_palm - lower_palm`.
      - `gada` (`hanuman_gada`, `kaumodaki`, `bhima_gada`, `duryodhana_gada`):
          upper and lower palms clasp stacked grips on the heavy mace haft during swings.
    """
    vw = _norm_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ph = _clamp01(phase, 0.5)
    ctw = _clamp(_safe_float(combat_twist, 0.0), -1.0, 1.0)
    canon_key = str(canon or "rama").strip().lower()
    pol = get_weapon_return_policy(weapon)
    fam = pol["family"]
    act = str(action or ("draw_bow" if fam == "bow" else "two_hand_sweep")).strip().lower()

    fig = _extract_primary_figure(figure) if figure is not None else None
    if fig is None:
        char_obj = _build_canon_character(canon_key, view=vw, facing=fd, halo=False, uid=_next_uid("th"))
        _safe_place_character(char_obj, _safe_float(px, 640.0), _safe_float(py, 340.0), scale=_safe_float(scale, 0.36), flip=flip)
        fig = _extract_primary_figure(char_obj)
    else:
        if hasattr(fig, "px") and hasattr(fig, "ps"):
            px = _safe_float(getattr(fig, "px", px), px)
            py = _safe_float(getattr(fig, "py", py), py)
            scale = _safe_float(getattr(fig, "ps", scale), scale)
            flip = bool(getattr(fig, "pf", flip))

    px = _safe_float(px, 640.0)
    py = _safe_float(py, 340.0)
    scale = max(0.05, _safe_float(scale, 0.36))

    # Apply torso lean if provided
    if fig is not None and tilt_deg is not None:
        fig.tilt = _clamp(_safe_float(tilt_deg, 0.0), -24.0, 24.0)

    # Select primary pair (front-most right & left arms)
    arm_r, idx_r = _select_primary_arm(fig, hand="right", view=vw, facing=fd)
    arm_l, idx_l = _select_primary_arm(fig, hand="left", view=vw, facing=fd)
    if arm_l is None or idx_l == idx_r:
        arms_all = list(getattr(fig, "arms", []) or [])
        for i_a, a_obj in enumerate(arms_all):
            if i_a != idx_r:
                arm_l, idx_l = a_obj, i_a
                break

    if fig is None or arm_r is None or arm_l is None:
        return {}

    t_deg = _safe_float(getattr(fig, "tilt", 0.0), 0.0)
    pose_str = getattr(fig, "pose", "stand")
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(fig, "age", "adult")
    dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0

    # Compute shoulder midpoint in world space to place ergonomic, always-reachable two-hand targets
    fk_r0 = _compute_figure_arm_fk_local(fig, arm_r, view=vw, facing=fd)
    fk_l0 = _compute_figure_arm_fk_local(fig, arm_l, view=vw, facing=fd)
    sh_r = _local_to_world(*fk_r0["shoulder_local"], px, py, scale, flip, t_deg, piv, dy_child)
    sh_l = _local_to_world(*fk_l0["shoulder_local"], px, py, scale, flip, t_deg, piv, dy_child)
    sh_mx = (sh_r[0] + sh_l[0]) * 0.5
    sh_my = (sh_r[1] + sh_l[1]) * 0.5
    arm_span = (fk_r0["ul"] + fk_r0["fl"]) * scale
    eff_fd = -fd if flip else fd

    released = False
    release_t = 0.0

    if fam == "bow":
        # Lead arm = far/forward bow arm (arm_l in side/3-4 when facing right); draw arm = near arm (arm_r)
        bow_arm, bow_idx = (arm_l, idx_l) if vw in ("side", "3/4") else (arm_l, idx_l)
        draw_arm, draw_idx = (arm_r, idx_r)
        if ph < 0.22:
            draw_frac = _lerp(0.28, 0.72, _ease_in_out(ph / 0.22))
        elif ph < 0.68:
            # Taut full draw with micro-tension
            draw_frac = _lerp(0.72, 1.0, _ease_out_cubic((ph - 0.22) / 0.46))
        else:
            released = True
            release_t = _clamp01((ph - 0.68) / 0.32)
            draw_frac = _lerp(1.0, 0.85, release_t)

        aim_elev = -0.10 - 0.06 * math.sin(ph * math.pi) + 0.08 * ctw
        if vw == "side":
            bow_t = (sh_mx + eff_fd * arm_span * 0.86, sh_my + arm_span * (aim_elev + 0.06))
            draw_t = (sh_mx + eff_fd * arm_span * (0.28 - 0.24 * draw_frac), sh_my + arm_span * (aim_elev + 0.08))
        elif vw == "3/4":
            bow_t = (sh_mx + eff_fd * arm_span * 0.82, sh_my + arm_span * (aim_elev + 0.06))
            draw_t = (sh_mx + eff_fd * arm_span * (0.18 - 0.22 * draw_frac), sh_my + arm_span * (aim_elev + 0.10))
        else:
            # Front view: heroic diagonal bow draw across chest
            bow_t = (sh_mx + eff_fd * arm_span * 0.78, sh_my + arm_span * (aim_elev + 0.04))
            draw_t = (sh_mx - eff_fd * arm_span * (0.12 + 0.18 * draw_frac), sh_my + arm_span * (aim_elev + 0.12))

        lead_arm, lead_idx, lead_target = bow_arm, bow_idx, bow_t
        supp_arm, supp_idx, supp_target = draw_arm, draw_idx, draw_t
    elif fam == "gada":
        # Two-handed heavy Gada: windup -> heroic diagonal meteor swing -> follow-through guard
        cal_g = get_weapon_grip_calibration(pol["weapon"])
        sep_px = _safe_float(cal_g.get("two_hand_sep_px", 20.0), 20.0)
        lead_arm, lead_idx = arm_r, idx_r
        supp_arm, supp_idx = arm_l, idx_l
        if ph < 0.30:
            t = _ease_in_out(ph / 0.30)
            deg_g = _lerp(-64.0, -108.0, t)
            cx_g = sh_mx + eff_fd * arm_span * _lerp(0.36, 0.22, t)
            cy_g = sh_my + arm_span * _lerp(0.14, -0.24, t)
        elif ph < 0.65:
            t = _ease_out_cubic((ph - 0.30) / 0.35)
            deg_g = _lerp(-108.0, -18.0, t)
            cx_g = sh_mx + eff_fd * arm_span * _lerp(0.22, 0.60, t)
            cy_g = sh_my + arm_span * _lerp(-0.24, 0.12, t)
        else:
            t = _ease_in_out((ph - 0.65) / 0.35)
            deg_g = _lerp(-18.0, -42.0, t)
            cx_g = sh_mx + eff_fd * arm_span * _lerp(0.60, 0.44, t)
            cy_g = sh_my + arm_span * _lerp(0.12, 0.14, t)

        ang = math.radians(deg_g if eff_fd >= 0 else (180.0 - deg_g))
        dx_h = math.cos(ang) * (sep_px * scale * 2.15)
        dy_h = math.sin(ang) * (sep_px * scale * 2.15)
        lead_target = (cx_g + dx_h, cy_g + dy_h)
        supp_target = (cx_g - dx_h, cy_g - dy_h)
    else:
        # Two-handed Trishula (or polearm) dynamic diagonal combat guard / thrust
        lead_arm, lead_idx = arm_r, idx_r
        supp_arm, supp_idx = arm_l, idx_l
        sweep = math.sin(ph * math.tau) * 0.14 + ctw * 0.12
        if vw == "side":
            cx_t = sh_mx + eff_fd * arm_span * (0.50 + 0.14 * math.sin(ph * math.pi))
            cy_t = sh_my + arm_span * (0.12 - 0.08 * math.sin(ph * math.pi))
            ang = math.radians((-24.0 + 18.0 * math.sin(ph * math.pi)) * eff_fd)
        elif vw == "3/4":
            cx_t = sh_mx + eff_fd * arm_span * (0.36 + 0.12 * math.sin(ph * math.pi))
            cy_t = sh_my + arm_span * (0.14 - 0.08 * math.sin(ph * math.pi))
            ang = math.radians((-28.0 + 16.0 * math.sin(ph * math.pi)) * eff_fd)
        else:
            cx_t = sh_mx + eff_fd * arm_span * (0.04 + sweep * 0.65)
            cy_t = sh_my + arm_span * (0.24 - 0.06 * math.sin(ph * math.pi))
            ang = math.radians(-26.0 * eff_fd + 10.0 * math.sin(ph * math.pi))

        half_sep = 50.0 * scale * 2.15
        dx_s = math.cos(ang) * half_sep
        dy_s = math.sin(ang) * half_sep
        lead_target = (cx_t + dx_s, cy_t + dy_s)
        supp_target = (cx_t - dx_s, cy_t - dy_s)

    # Solve 2-bone analytic IK for BOTH hands with natural elbow posture
    supp_bend = -1 if (fam == "bow" and vw in ("3/4", "front")) else 1
    ik_lead = solve_arm_ik_world(fig, lead_arm, lead_target, view=vw, facing=fd, px=px, py=py, scale=scale, flip=flip, bend_sign=1)
    ik_supp = solve_arm_ik_world(fig, supp_arm, supp_target, view=vw, facing=fd, px=px, py=py, scale=scale, flip=flip, bend_sign=supp_bend)

    orig_lead = (lead_arm.upper, lead_arm.fore, lead_arm.hand, lead_arm.hold)
    orig_supp = (supp_arm.upper, supp_arm.fore, supp_arm.hand, supp_arm.hold)

    lead_arm.upper, lead_arm.fore, lead_arm.hand, lead_arm.hold = ik_lead["upper_deg"], ik_lead["fore_deg"], "fist", None
    supp_arm.upper, supp_arm.fore, supp_arm.hand, supp_arm.hold = ik_supp["upper_deg"], ik_supp["fore_deg"], ("open" if released else "fist"), None

    fk_lead = _compute_figure_arm_fk_local(fig, lead_arm, view=vw, facing=fd)
    fk_supp = _compute_figure_arm_fk_local(fig, supp_arm, view=vw, facing=fd)

    if apply_to_figure:
        _strip_all_or_hand_weapons(fig, strip_all=True)
        _redraw_figure_arms(fig, view=vw)
    else:
        lead_arm.upper, lead_arm.fore, lead_arm.hand, lead_arm.hold = orig_lead
        supp_arm.upper, supp_arm.fore, supp_arm.hand, supp_arm.hold = orig_supp

    p_lead = _local_to_world(*fk_lead["palm_local"], px, py, scale, flip, t_deg, piv, dy_child)
    w_lead = _local_to_world(*fk_lead["wrist_local"], px, py, scale, flip, t_deg, piv, dy_child)
    e_lead = _local_to_world(*fk_lead["elbow_local"], px, py, scale, flip, t_deg, piv, dy_child)

    p_supp = _local_to_world(*fk_supp["palm_local"], px, py, scale, flip, t_deg, piv, dy_child)
    w_supp = _local_to_world(*fk_supp["wrist_local"], px, py, scale, flip, t_deg, piv, dy_child)
    e_supp = _local_to_world(*fk_supp["elbow_local"], px, py, scale, flip, t_deg, piv, dy_child)

    # Exact weapon axis derived directly from the two ACTUAL solved FK palms (0.0 px float!)
    dvx = p_lead[0] - p_supp[0]
    dvy = p_lead[1] - p_supp[1]
    if math.hypot(dvx, dvy) < 1e-3:
        dvx, dvy = float(eff_fd), 0.0
    weapon_axis_deg = math.degrees(math.atan2(dvy, dvx))
    mid_palm = ((p_lead[0] + p_supp[0]) * 0.5, (p_lead[1] + p_supp[1]) * 0.5)

    return {
        "canon": canon_key,
        "weapon": pol["weapon"],
        "weapon_family": fam,
        "view": vw,
        "facing": fd,
        "phase": ph,
        "action": act,
        "released": released,
        "release_t": release_t,
        "lead_arm_index": lead_idx,
        "support_arm_index": supp_idx,
        "lead_palm": p_lead,
        "support_palm": p_supp,
        "lead_wrist": w_lead,
        "support_wrist": w_supp,
        "lead_forearm_angle_deg": math.degrees(math.atan2(w_lead[1] - e_lead[1], w_lead[0] - e_lead[0])),
        "support_forearm_angle_deg": math.degrees(math.atan2(w_supp[1] - e_supp[1], w_supp[0] - e_supp[0])),
        "lead_is_far": bool(fk_lead["is_far"]),
        "support_is_far": bool(fk_supp["is_far"]),
        "weapon_anchor": p_lead if fam == "bow" else mid_palm,
        "weapon_angle_deg": weapon_axis_deg,
        "palm_separation_px": math.hypot(dvx, dvy),
        "ik_lead_reached": bool(ik_lead["reached"]),
        "ik_support_reached": bool(ik_supp["reached"]),
    }


def two_hand_weapon_frame(
    canon: str = "rama",
    weapon: str = "kodanda",
    view: str = "3/4",
    phase: float = 0.5,
    action: Optional[str] = None,
    facing: int = 1,
    tilt_deg: Optional[float] = None,
    combat_twist: float = 0.0,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Render a two-handed weapon (`kodanda` bow, `trishula`, `hanuman_gada`/`kaumodaki`)
    strictly locked to BOTH holding palms across `front`, `3/4`, and `side` views with
    crisp foreground finger-wrap clasps on both hands and zero floating handles.
    """
    vw = _norm_view(view)
    ph = _clamp01(phase, 0.5)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    ctw = _clamp(_safe_float(combat_twist, 0.0), -1.0, 1.0)
    W = max(320, int(_safe_float(width, 1280)))
    H = max(240, int(_safe_float(height, 720)))
    tag = _clean_uid(uid, prefix="thw")
    canon_key = str(canon or "rama").strip().lower()
    pol = get_weapon_return_policy(weapon)
    fam = pol["family"]

    char_obj = _build_canon_character(canon_key, view=vw, facing=fd, halo=halo, uid=f"{tag}_ch", expression="fierce")
    fig = _extract_primary_figure(char_obj)
    cx, base_y, char_scale, wp_sc = _fit_multiarm_scale_and_pos(W, H, 2, vw, canon_key)

    if fig is not None:
        if tilt_deg is not None:
            fig.tilt = _clamp(_safe_float(tilt_deg, 0.0), -24.0, 24.0)
        elif fam == "bow":
            fig.tilt = _lerp(-3.0, 4.5, _ease_in_out(min(1.0, ph / 0.65))) * fd
        else:
            fig.tilt = 6.5 * math.sin(ph * math.pi) * fd

    _safe_place_character(char_obj, cx, base_y, scale=char_scale, flip=False)

    th = compute_two_hand_weapon_anchors(
        canon=canon_key,
        weapon=pol["weapon"],
        view=vw,
        facing=fd,
        phase=ph,
        action=action,
        tilt_deg=None,
        combat_twist=ctw,
        px=cx,
        py=base_y,
        scale=char_scale,
        figure=fig,
        apply_to_figure=True,
    )

    skin_pal = _get_fig_skin_palette(fig)
    wp_layers: List[str] = []
    fx_layers: List[str] = []

    if th:
        p_lead = th["lead_palm"]
        p_supp = th["support_palm"]
        w_ang = th["weapon_angle_deg"]
        if fam == "bow":
            wp_layers.append(
                _render_two_hand_bow_svg(
                    pol, p_lead, p_supp, w_ang, wp_sc * 1.15, tag=f"{tag}_bow",
                    released=th["released"], release_t=th["release_t"], glow=0.92,
                )
            )
            # Foreground finger-wrap clasp on BOTH bow hand (riser) & draw hand (string pinch)
            wp_layers.append(
                _finger_wrap_clasp_svg(
                    p_lead[0], p_lead[1], w_ang, th["lead_forearm_angle_deg"],
                    wp_sc * 0.98, skin_pal=skin_pal, is_far=th["lead_is_far"], grip_kind="bow_riser",
                )
            )
            if not th["released"]:
                wp_layers.append(
                    _finger_wrap_clasp_svg(
                        p_supp[0], p_supp[1], w_ang, th["support_forearm_angle_deg"],
                        wp_sc * 0.96, skin_pal=skin_pal, is_far=th["support_is_far"], grip_kind="bow_draw",
                    )
                )
            else:
                fx_layers.append(_warm_gold_palm_spark_svg(p_lead[0], p_lead[1], max(0.0, 1.0 - th["release_t"] * 1.1), wp_sc * 0.9))
        else:
            ax, ay = th["weapon_anchor"]
            # Render Trishula or Gada aligned strictly along the two-palm vector
            wp_layers.append(
                _render_weapon_svg(
                    pol, ax, ay, w_ang, wp_sc * 1.18, tag=f"{tag}_wp", glow=0.90, alpha=1.0
                )
            )
            # Foreground finger-wrap clasps on BOTH palms over the weapon shaft
            wp_layers.append(
                _finger_wrap_clasp_svg(
                    p_supp[0], p_supp[1], w_ang, th["support_forearm_angle_deg"],
                    wp_sc * 1.02, skin_pal=skin_pal, is_far=th["support_is_far"], grip_kind="shaft",
                )
            )
            wp_layers.append(
                _finger_wrap_clasp_svg(
                    p_lead[0], p_lead[1], w_ang, th["lead_forearm_angle_deg"],
                    wp_sc * 1.02, skin_pal=skin_pal, is_far=th["lead_is_far"], grip_kind="shaft",
                )
            )
            if 0.25 <= ph <= 0.65:
                fx_layers.append(
                    _strike_whip_smear_svg(
                        p_lead[0], p_lead[1], w_ang, 26.0 * fd, wp_sc * 1.15, pol["aura_color"], pol["trail_color"]
                    )
                )

    layers: List[str] = [
        _arena_bg_svg(W, H, bg, uid=tag, caster_x=cx, target_x=cx),
        f'<g id="{tag}_deity">\n{_extract_svg(char_obj)}\n</g>',
        f'<g id="{tag}_fx">\n' + "\n".join(fx_layers) + "\n</g>",
        f'<g id="{tag}_twohand_weapon">\n' + "\n".join(wp_layers) + "\n</g>",
    ]

    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=ph, intensity=0.14, tone="parchment", seed=47, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(layers)
    defs_line = f"<defs>{_CRAYON_FILTER_DEF}</defs>\n" if 'id="crayon"' not in body else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'data-canon="{_xml_escape(canon_key)}" data-weapon="{_xml_escape(pol["weapon"])}" '
        f'data-two-hand="true" data-phase="{ph:.3f}" data-view="{_xml_escape(vw)}">\n'
        f"{defs_line}"
        f"{body}\n"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 11. AGENT ERGONOMICS: 1-LINE PALM-LOCKED WEAPON SYNC FACADE (v99.0.0)
# ---------------------------------------------------------------------------


def sync_weapon_to_hand(
    fig: Any,
    weapon_name: str,
    hand: Any = "right",
    view: Optional[str] = None,
    *,
    action: str = "hold",
    phase: float = 0.5,
    facing: Optional[int] = None,
    grip_angle_deg: Optional[float] = None,
    hold_dx: Optional[float] = None,
    hold_dy: Optional[float] = None,
    apply_pose: bool = False,
    redraw: bool = True,
) -> Dict[str, Any]:
    """One-line palm-locked weapon sync for any `crayon_human.Figure` or deity wrapper.

    Locks the weapon grip/riser directly to the exact FK palm center (`W + 28*af*hk*u`,
    zero floating handles, zero wrist clipping) across `front`, `3/4`, and `side` views,
    applies calibrated per-weapon rotation & offset from `WEAPON_GRIP_CALIBRATION`
    (covering all 14 v98 unique bows & Gadas plus swords, trishulas, spears, chakras,
    and vajra), engages the 4-finger curled wrap + opposing thumb, and redraws arms.

    Args:
        fig: `crayon_human.Figure` or deity character wrapper (e.g., `rama()`, `shiva()`).
        weapon_name: Any canonical weapon key, forgiving alias (e.g., `'bhishma bow'`,
            `'duryodhana mace'`), or minor typo resolved via `normalize_weapon_name()`.
        hand: `'right'`, `'left'`, or integer arm index (`0`, `1`, ...).
        view: `'front'`, `'3/4'`, `'side'`, or `None` to auto-detect from `fig.view`.
        action: Animation phase preset (`'hold'`, `'idle'`, `'draw'`, `'windup'`,
            `'swing'`, `'follow_through'`, `'slam'`).
        phase: Normalized animation phase `0.0..1.0` (NaN/Inf safe).
        facing: `+1` or `-1` (`None` auto-detects from `fig.facing`).
        grip_angle_deg: Optional explicit override for `arm.hold_angle` (degrees).
        hold_dx: Optional explicit override for `arm.hold_dx` (local px).
        hold_dy: Optional explicit override for `arm.hold_dy` (local px).
        apply_pose: When `True` (or when `action != 'hold'`), updates `arm.upper`/`arm.fore`.
        redraw: When `True`, immediately redraws `fig`'s arm/hand layers.

    Returns:
        Dictionary with canonical `weapon`, `propslib_key`, `weapon_family`, `policy`,
        `view`, `facing`, `arm_index`, exact world `palm`/`wrist`/`elbow`/`shoulder`,
        `x`/`y`, `hold_dx`/`hold_dy`/`hold_angle`, `calibration`, and `synced=True`.
    """
    target_fig = _extract_primary_figure(fig)
    if target_fig is None or not getattr(target_fig, "arms", None):
        raise ValueError("sync_weapon_to_hand requires a crayon_human.Figure (or character wrapper) with `.arms`.")

    w_key = normalize_weapon_name(weapon_name, strict=False)
    pol = get_weapon_return_policy(w_key)
    cal = get_weapon_grip_calibration(w_key)
    fam = pol["family"]

    raw_view = view if view is not None else getattr(target_fig, "view", "front")
    vw = _norm_view(raw_view)
    fd_raw = facing if facing is not None else getattr(target_fig, "facing", 1)
    fd = 1 if _safe_float(fd_raw, 1.0) >= 0 else -1
    ph = _clamp01(phase, 0.5)
    act = str(action or "hold").strip().lower()

    # Select target arm (by integer index or hand name)
    arms = list(getattr(target_fig, "arms", []) or [])
    if isinstance(hand, int) and not isinstance(hand, bool):
        arm_idx = hand % len(arms)
        arm = arms[arm_idx]
        hand_label = "right" if int(getattr(arm, "sd", -1)) < 0 else "left"
    else:
        hand_label = str(hand or "right").strip().lower()
        arm, arm_idx = _select_primary_arm(target_fig, hand=hand_label, view=vw, facing=fd)

    if arm is None:
        raise ValueError(f"Could not select arm {hand!r} on figure.")

    sd = int(_safe_float(getattr(arm, "sd", -1), -1))
    sd = -1 if sd < 0 else 1

    # Optionally pose the arm for animated actions (idle, draw, windup, swing, follow_through)
    if apply_pose or act not in ("hold", ""):
        u_deg, f_deg, _hp = _action_arm_angles(act, ph, vw, fd, sd)
        arm.upper = _safe_float(u_deg, arm.upper)
        arm.fore = _safe_float(f_deg, arm.fore)

    # Resolve the exact prop key registered in crayon_human.PROPS
    prop_key = str(cal.get("propslib_key", w_key))
    try:
        import crayon_human as _ch
        if prop_key not in _ch.PROPS:
            if w_key in _ch.PROPS:
                prop_key = w_key
            elif fam == "gada" and "hanuman_gada" in _ch.PROPS:
                prop_key = "hanuman_gada"
            elif fam == "bow" and "kodanda" in _ch.PROPS:
                prop_key = "kodanda"
            elif fam == "trident" and "trishula" in _ch.PROPS:
                prop_key = "trishula"
            elif fam == "chakra" and "chakra" in _ch.PROPS:
                prop_key = "chakra"
            elif "trishula" in _ch.PROPS:
                prop_key = "trishula"
    except Exception:
        pass

    # Compute exact FK palm vector so weapon grip locks to palm center (zero wrist clipping!)
    fk = _compute_figure_arm_fk_local(target_fig, arm, view=vw, facing=fd)
    ux, uy = fk["forearm_dir"]
    palm_offset = _safe_float(fk.get("palm_offset", 28.0), 28.0)
    fore_ang_local = _safe_float(fk.get("hand_angle_deg", 0.0), 0.0)

    cal_along = _safe_float(cal.get("palm_offset_along", 0.0), 0.0)
    cal_perp = _safe_float(cal.get("palm_offset_perp", 0.0), 0.0)
    cal_dx = _safe_float(cal.get("figure_hold_dx", 0.0), 0.0)
    cal_dy = _safe_float(cal.get("figure_hold_dy", 0.0), 0.0)

    eff_along = palm_offset + cal_along
    calc_dx = ux * eff_along - uy * cal_perp + cal_dx
    calc_dy = uy * eff_along + ux * cal_perp + cal_dy

    if hold_dx is not None:
        v_dx = _safe_float(hold_dx, float("nan"))
        if not (math.isnan(v_dx) or math.isinf(v_dx)):
            calc_dx = v_dx
    if hold_dy is not None:
        v_dy = _safe_float(hold_dy, float("nan"))
        if not (math.isnan(v_dy) or math.isinf(v_dy)):
            calc_dy = v_dy

    # Compute calibrated hold_angle for Figure._wrap_hand
    if grip_angle_deg is not None and not (math.isnan(_safe_float(grip_angle_deg, float("nan"))) or math.isinf(_safe_float(grip_angle_deg, float("nan")))):
        calc_angle = _safe_float(grip_angle_deg, 0.0)
    elif fam == "bow":
        if vw == "side":
            bias = _safe_float(cal.get("figure_hold_angle_side", -5.0), -5.0)
            calc_angle = (bias * fd) if fd >= 0 else (180.0 - bias)
        elif vw == "3/4":
            bias = _safe_float(cal.get("figure_hold_angle_3q", -5.0), -5.0)
            calc_angle = bias if sd > 0 else -bias
        else:
            bias = _safe_float(cal.get("figure_hold_angle_front", -6.0), -6.0)
            calc_angle = bias if sd > 0 else -bias
    elif fam == "chakra":
        calc_angle = fore_ang_local + 90.0
    else:
        # Gadas, Trishulas, Swords, Spears, Axes: prop up = -Y, so +90 aligns -Y with forearm
        if vw == "side":
            bias = _safe_float(cal.get("figure_hold_angle_side", -8.0), -8.0) * fd
        elif vw == "3/4":
            b0 = _safe_float(cal.get("figure_hold_angle_3q", -8.0), -8.0)
            bias = b0 if sd > 0 else -b0
        else:
            b0 = _safe_float(cal.get("figure_hold_angle_front", -10.0), -10.0)
            bias = b0 if sd > 0 else -b0
        calc_angle = fore_ang_local + 90.0 + bias

    # Apply palm-locked attachment to the arm
    arm.hold = prop_key
    arm.hand = "open" if fam == "chakra" else "fist"
    arm.hold_dx = _safe_float(calc_dx, 0.0)
    arm.hold_dy = _safe_float(calc_dy, 0.0)
    arm.hold_angle = _safe_float(calc_angle, 0.0)

    if redraw:
        _redraw_figure_arms(target_fig, view=vw)

    # Compute world-space coordinates for telemetry
    px = _safe_float(getattr(target_fig, "px", 0.0), 0.0)
    py = _safe_float(getattr(target_fig, "py", 0.0), 0.0)
    ps = _safe_float(getattr(target_fig, "ps", 1.0), 1.0)
    pf = bool(getattr(target_fig, "pf", False))
    tilt_deg = _safe_float(getattr(target_fig, "tilt", 0.0), 0.0)
    pose_str = getattr(target_fig, "pose", "stand")
    piv = (540.0, 1230.0) if pose_str == "stand" else (540.0, 1300.0)
    age = getattr(target_fig, "age", "adult")
    dy_child = (158.0 if pose_str == "stand" else 110.0) if age in ("child", "infant") else 0.0

    s_w = _local_to_world(*fk["shoulder_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    e_w = _local_to_world(*fk["elbow_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    w_w = _local_to_world(*fk["wrist_local"], px, py, ps, pf, tilt_deg, piv, dy_child)
    grip_local = (fk["wrist_local"][0] + arm.hold_dx, fk["wrist_local"][1] + arm.hold_dy)
    p_w = _local_to_world(*grip_local, px, py, ps, pf, tilt_deg, piv, dy_child)

    return {
        "synced": True,
        "weapon": w_key,
        "propslib_key": prop_key,
        "weapon_family": fam,
        "policy": pol["policy"],
        "hand": hand_label,
        "arm_index": arm_idx,
        "view": vw,
        "facing": fd,
        "action": act,
        "phase": ph,
        "hold_dx": arm.hold_dx,
        "hold_dy": arm.hold_dy,
        "hold_angle": arm.hold_angle,
        "weapon_angle_deg": arm.hold_angle,
        "forearm_angle_deg": math.degrees(math.atan2(w_w[1] - e_w[1], w_w[0] - e_w[0])),
        "shoulder": s_w,
        "elbow": e_w,
        "wrist": w_w,
        "palm": p_w,
        "x": p_w[0],
        "y": p_w[1],
        "calibration": cal,
    }


__all__ = [
    "__version__",
    "KIT_VERSION",
    "WEAPON_RETURN_POLICY",
    "WEAPON_SYNC_ALIASES",
    "WEAPON_GRIP_CALIBRATION",
    "MULTIARM_CANON_ARSENALS",
    "USAGE_NOTES",
    "normalize_weapon_name",
    "list_synced_weapons",
    "get_weapon_return_policy",
    "get_weapon_grip_calibration",
    "sync_weapon_to_hand",
    "ensure_multiarm_rig",
    "compute_synced_hand_anchor",
    "compute_multiarm_hand_anchors",
    "compute_two_hand_weapon_anchors",
    "compute_weapon_swap_state",
    "solve_arm_ik_world",
    "apply_fk_arm_pose",
    "render_finger_wrap_clasp",
    "weapon_throw_and_return_frame",
    "multiarm_hand_locked_frame",
    "multi_arm_hand_sync_frame",
    "two_hand_weapon_frame",
    "weapon_hand_swap_frame",
]
