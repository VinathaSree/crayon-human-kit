"""
kit_registry.py — Unified Extensibility & Plugin Registry (v71.0.0)
===================================================================
Zero-dependency central discovery and plugin extension hub for the
Indian Mythology 2D/2.5D Crayon Animation Kit.

Features
--------
1. Live Auto-Discovery (`list_all_components()`):
   Introspects every reusable subsystem across the animation kit in real time:
   - ``characters``      : canon gods, devis, shaktis/matrikas, devas, asuras,
                           epic cast, divine beings, court cast, and plugins
   - ``front_poses``     : ``front_pose_engine.FRONT_POSES``
   - ``human_actions``   : ``human_actions.ACTIONS``
   - ``multi_arm_combos``: ``multi_arm_combat.MULTI_ARM_COMBOS``
   - ``vahanas``         : ``myth_vahana.MOUNTS``, ``vahana_motion.MOUNT_SCALE_RULES``,
                           and custom registered vahanas
   - ``vahana_attacks``  : ``vahana_combat.VAHANA_ATTACKS``
   - ``weapons``         : all 6 ``weapon_*`` modules + ``projectile_engine.WEAPONS``
                           + custom registered weapons
   - ``anime_fx``        : ``anime_fx_engine`` (``list_anime_fx()`` & ``ANIME_FX_REGISTRY``),
                           ``combat_front_fx.FRONT_FX``, and custom FX plugins
   - ``fx_themes``       : ``universal_fx_binder.ENTITY_FX_THEMES`` (Universal FX Themes)
   - ``transitions``     : ``page_transitions`` (8 built-in storybook & mythology
                           page/scene transitions) + custom transition plugins
   - ``arch_components`` : ``myth_arch_kit.ARCH_KIT`` + custom arch components
   - ``backdrops``       : ``myth_backdrops.ALL``
   - ``sets``            : ``sets.SETS``
   - ``scene_presets``   : ``scene_composer.SCENE_PRESETS`` + custom presets
   - ``moods``           : ``scene_composer.MOODS``
   - ``sfx``             : ``sfx_mixer`` (20 procedural mythological audio SFX presets)
                           + custom SFX plugins
   - ``war_crowd``       : ``war_crowd_engine`` (4 chariot factions ``ratha_*`` +
                           4 army factions ``army_*``)
   - ``weapon_summon_styles`` : ``weapon_summon_fx.SUMMON_STYLES`` (5 summon/dismiss styles)
   - ``fist_moves``      : ``fist_fight_combat.FIST_MOVES`` (5 Malla-Yuddha fist-fight moves)
   - ``selective_arm_moves`` : ``SELECTIVE_ARM_MOVES`` (7 selective multi-arm modes)
   - ``emotions``        : ``emotion_morph.EMOTIONS`` (10 smooth emotion morph presets)
   - ``kick_moves``      : ``leg_combat_kicks.KICK_MOVES`` (5 celestial leg kick moves)
   - ``hit_and_defeat_animations`` : ``HIT_REACTIONS`` (4) + ``DEFEAT_ANIMATIONS`` (3) = 7
   - ``falling_props_and_weapon_breaks`` : ``HEADWEAR_PROPS`` (5) + ``BREAKABLE_WEAPONS`` (7) = 12
   - ``arrow_multiply_styles`` : ``arrow_multiply_fx.ARROW_MULTIPLY_STYLES`` (5 volley styles)
   - ``celestial_flight_modes`` : ``celestial_flight.FLIGHT_MODES`` (5 3-view flight modes)
   - ``trident_360_moves`` : ``trident_360_combat.TRIDENT_360_MOVES`` (4 3-view 360-degree moves)
   - ``supported_views`` : ``SUPPORTED_VIEWS`` (``("front", "3/4", "side")`` full 3-view parity)
   - ``kinematic_motion_core`` : ``KINEMATIC_MOTION_PRIMITIVES`` (6 cinema-grade kinematic primitives)
   - ``pose_blender``          : ``pose_blender.BLEND_EASINGS`` (5 fluid pose-blend easing curves)
   - ``living_idle_modes``     : ``living_idle_engine.LIVING_IDLE_MODES`` (5 living idle animation modes)
   - ``sacred_mudras``         : ``living_idle_engine.SACRED_MUDRAS`` (6 sacred iconographic hand mudras)
   - ``sakuga_anime_fx``       : ``anime_fx_sakuga`` / ``anime_fx_engine`` (5 sakuga anime FX presets)
   - ``front_weapon_fx``       : ``front_weapon_fx`` (4 v37.0.0 front-view weapon combat FX presets)
   - ``weapon_choreographies`` : ``weapon_choreography_v37`` (5 v37.0.0 two-handed & showpiece weapon moves)

2. Clean 5-Line Plugin Registration API (no core file edits required):
   - ``register_character(name, builder_fn)`` + ``get_character(name)``
   - ``register_arch_component(name, draw_fn, category="custom")`` + ``get_arch_component(name)``
   - ``register_scene_preset(name, preset_dict)`` + ``get_scene_preset(name)``
   - ``register_vahana(name, draw_fn, mount_scale=1.22)`` + ``get_vahana(name)``
   - ``register_weapon(name, draw_fn, category="blade")`` + ``get_weapon(name)``
   - ``register_fx(name, fn, category="anime_fx")`` + ``get_fx(name)`` + ``unregister_fx(name)``
   - ``register_transition(name, svg_fn, composite_fn=None)`` + ``get_transition(name)`` + ``unregister_transition(name)``
   - ``register_sfx(name, fn, category="sfx")`` + ``get_sfx(name)`` + ``list_sfx()`` + ``unregister_sfx(name)``
   - ``register_backdrop(name, draw_fn, category="backdrop")`` + ``get_backdrop(name)`` + ``unregister_backdrop(name)``
   - ``list_fx_themes()`` + ``attach_fx(...)`` / ``attach_fx_stack(...)`` re-exports
   - ``summary_report() -> str``

Design Guarantees
-----------------
- Pure Python 3 standard library only (zero third-party dependencies).
- Safe lazy imports: works even if only a subset of kit modules is present
  (including graceful ``importlib.util.find_spec(...)`` probing for
  ``anime_fx_engine``, ``universal_fx_binder``, and ``page_transitions``).
- Live synchronization: plugin registrations automatically sync into
  ``myth_arch_kit.ARCH_KIT``, ``scene_composer.SCENE_PRESETS``,
  ``myth_vahana.MOUNTS``, ``MOUNT_SCALE_RULES``,
  ``anime_fx_engine.register_anime_fx``, and
  ``page_transitions.register_transition`` when those modules are available.
- 100% warm crayon palette hygiene (no pure-black, neon, cyan, or pure-white
  literals) and zero hardcoded workspace paths.
"""

from __future__ import annotations

import functools
import importlib
import importlib.util
import inspect
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from kit_version import KIT_VERSION as _IMPORTED_KIT_VERSION  # type: ignore[import-not-found]
    KIT_VERSION: str = str(_IMPORTED_KIT_VERSION)
except Exception:
    KIT_VERSION = "100.0.0"

__version__: str = KIT_VERSION

# Canonical warm crayon reference swatch used only for default metadata tags
DEFAULT_CARD_TONE = "parchment"
DEFAULT_WARM_INK = "#2a1f45"

# ---------------------------------------------------------------------------
# Internal Plugin Stores (kept cleanly separated from built-in modules)
# ---------------------------------------------------------------------------
_CUSTOM_CHARACTERS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_ARCH_COMPONENTS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_SCENE_PRESETS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_VAHANAS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_WEAPONS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_FX: Dict[str, Dict[str, Any]] = {}
_CUSTOM_TRANSITIONS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_SFX: Dict[str, Dict[str, Any]] = {}
_CUSTOM_BACKDROPS: Dict[str, Dict[str, Any]] = {}
_CUSTOM_FIGHT_RECIPES: Dict[str, Dict[str, Any]] = {}

# Track keys injected into live kit modules (keyed by dict id to handle aliases cleanly)
_SYNCED_SNAPSHOTS: Dict[Tuple[str, str], Dict[int, Tuple[Dict[str, Any], bool, Any]]] = {}

# Explicit built-in character builders per module (module_name, category, fn_names)
_DIRECT_CHARACTER_BUILDERS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    (
        "myth_gods",
        "god",
        ("brahma", "vishnu", "shiva", "krishna", "rama", "hanuman", "ganesha", "narada", "kartikeya", "virabhadra"),
    ),
    (
        "myth_devi",
        "devi",
        ("chandika", "chandi", "durga", "parvati", "lakshmi", "saraswati", "kali", "mahakali", "raktabija", "sita", "radha", "ganga", "sati"),
    ),
    (
        "myth_asura",
        "asura",
        ("ravana", "indrajit", "asura_warrior", "mahishasura"),
    ),
    (
        "myth_cast",
        "epic_cast",
        (
            "arjuna", "bhima", "karna", "yudhishthira", "draupadi",
            "valmiki", "vyasa", "vishwamitra", "daksha", "daksha_goat",
            "vamana", "bali",
        ),
    ),
    (
        "myth_beings",
        "divine_being",
        ("varaha", "narasimha", "shesha", "naga", "makara", "hamsa", "garuda", "yaksha"),
    ),
    (
        "myth_indra",
        "deva",
        ("indra",),
    ),
    (
        "myth_kubera",
        "deva",
        ("kubera",),
    ),
    (
        "myth_court_extra",
        "court",
        ("rishi", "marut", "gandharva", "apsara", "chauri"),
    ),
    (
        "myth_ep2",
        "epic_cast",
        ("pandava", "dushana"),
    ),
)

# Spec-driven character factories (module_name, specs_attr, factory_fn_name, category)
_FACTORY_CHARACTER_REGISTRIES: Tuple[Tuple[str, str, str, str], ...] = (
    ("myth_shakti", "SPECS", "shakti", "shakti"),
    ("myth_deva", "SPECS", "deva", "deva"),
    ("myth_asura", "SPECS", "asura", "asura"),
)

# Weapon modules and the attribute holding their move/technique registry
_WEAPON_MODULES: Tuple[Tuple[str, str, str], ...] = (
    ("weapon_archery", "MOVES", "archery"),
    ("weapon_blunt_vajra", "MOVES", "blunt_vajra"),
    ("weapon_chakra", "TECHNIQUES", "chakra"),
    ("weapon_polearms", "MOVES", "polearm"),
    ("weapon_sacred", "MOVES", "sacred"),
    ("projectile_engine", "WEAPONS", "projectile"),
)

# Canonical vahana name aliases so Sanskrit/English mount names resolve cleanly in get_vahana()
_VAHANA_MOUNT_ALIASES: Dict[str, str] = {
    "simha": "lion",
    "durga_lion": "lion",
    "mayura": "peacock",
    "mesha": "ram",
    "varaha": "varaha",
    "boar": "varaha",
    "varahi_boar": "varaha",
    "bull": "nandi",
    "elephant": "airavata",
    "eagle": "garuda",
    "buffalo": "mahisha",
    "horse": "ashva",
    "stallion": "ashva",
    "swan": "hamsa",
    "crocodile": "makara",
    "sea_monster": "makara",
    "mouse": "mushika",
    "rat": "mushika",
    "mooshika": "mushika",
    "chariot": "ratha",
    "war_steed": "ashva",
    "shesha": "shesha",
    "vimana": "pushpaka",
}

# Reverse aliases for scale lookups when vahana_motion is absent
_VAHANA_SCALE_ALIASES: Dict[str, str] = {
    "lion": "simha",
    "durga_lion": "simha",
    "narasimhi": "simha",
    "peacock": "mayura",
    "ram": "mesha",
    "boar": "varaha",
    "varahi_boar": "varaha",
    "bull": "nandi",
    "elephant": "airavata",
    "eagle": "garuda",
    "buffalo": "mahisha",
    "horse": "ashva",
    "stallion": "ashva",
    "ratha": "ashva",
    "chariot": "ashva",
    "swan": "hamsa",
    "pushpaka": "hamsa",
    "crocodile": "makara",
    "mouse": "mushika",
    "rat": "mushika",
}

_FALLBACK_MOUNT_SCALE_RULES: Dict[str, float] = {
    "simha": 1.22,
    "airavata": 1.58,
    "nandi": 1.28,
    "garuda": 1.34,
    "varaha": 1.26,
    "mahisha": 1.30,
    "ashva": 1.24,
    "mayura": 1.12,
    "hamsa": 1.08,
    "makara": 1.32,
    "mesha": 1.10,
    "mushika": 0.95,
}

# ---------------------------------------------------------------------------
# v24.0.0 Canonical Subsystem Constants (graceful fallbacks when standalone)
# ---------------------------------------------------------------------------
SELECTIVE_ARM_MOVES: Tuple[str, ...] = (
    "thrust",
    "slash",
    "overhead_strike",
    "parry",
    "unarmed_punch",
    "grasp_choke",
    "two_hand_bow",
)

EMOTIONS: Tuple[str, ...] = (
    "serene",
    "joyful",
    "compassionate",
    "determined",
    "fierce",
    "wrathful",
    "shocked",
    "pain",
    "sorrowful",
    "defeated",
)

KICK_MOVES: Tuple[str, ...] = (
    "front_snap_kick",
    "roundhouse_kick",
    "flying_jump_kick",
    "low_sweep_kick",
    "stomp_earthshaker",
)

HIT_REACTIONS: Tuple[str, ...] = (
    "stagger_back",
    "knockback_launch",
    "flinch_recoil",
    "kneel_clutch",
)

DEFEAT_ANIMATIONS: Tuple[str, ...] = (
    "fall_to_knees",
    "collapse_prone",
    "vanish_dissolve",
)

HEADWEAR_PROPS: Tuple[str, ...] = (
    "mukuta_crown",
    "kirita_diadem",
    "pagdi_turban",
    "asura_horned_helm",
    "jatamukuta_crest",
)

BREAKABLE_WEAPONS: Tuple[str, ...] = (
    "sword_khadga",
    "bow_dhanush",
    "trishula_trident",
    "gada_mace",
    "spear_shakti",
    "axe_parashu",
    "shield_khetaka",
)

ARROW_MULTIPLY_STYLES: Tuple[str, ...] = (
    "divine_gold",
    "agni_fire",
    "vayu_wind",
    "indra_thunder",
    "maya_shadow",
)

# ---------------------------------------------------------------------------
# v25.0.0 Full Multi-View Parity & Celestial Flight / Trident 360 Constants
# ---------------------------------------------------------------------------
SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side", "back")
supported_views: Tuple[str, ...] = SUPPORTED_VIEWS

CELESTIAL_FLIGHT_MODES: Tuple[str, ...] = (
    "hover_levitate",
    "soar_glide",
    "divine_ascent",
    "rapid_swoop_dive",
    "aerial_bank_turn",
)

TRIDENT_360_MOVES: Tuple[str, ...] = (
    "trishula_spin_360",
    "trishula_spin_to_thrust",
    "trishula_side_sweep",
    "trishula_overhead_whirl",
)

# ---------------------------------------------------------------------------
# v26.0.0 Cinema-Grade Limb Kinematics & Secondary Motion Core
# ---------------------------------------------------------------------------
KINEMATIC_MOTION_PRIMITIVES: Tuple[str, ...] = (
    "anticipation_snap_follow",
    "damped_bounce_height",
    "squash_stretch_transform",
    "solve_2bone_ik",
    "secondary_cloth_ribbon",
    "motion_smear_arc",
)

# ---------------------------------------------------------------------------
# v27.0.0 Fluid Pose Blending & Easing Curves (`pose_blender`)
# ---------------------------------------------------------------------------
BLEND_EASINGS: Tuple[str, ...] = (
    "linear",
    "smoothstep",
    "anticipation_snap",
    "overshoot",
    "ease_out_cubic",
)

# ---------------------------------------------------------------------------
# v28.0.0 Living Idle Modes & Sacred Mudras (`living_idle_engine`)
# ---------------------------------------------------------------------------
LIVING_IDLE_MODES: Tuple[str, ...] = (
    "divine_breath",
    "meditative_float",
    "regal_stance",
    "warrior_ready",
    "devotional_sway",
)

SACRED_MUDRAS: Tuple[str, ...] = (
    "abhaya",
    "varada",
    "anjali",
    "dhyana",
    "jnana",
    "tarjani",
)

# ---------------------------------------------------------------------------
# v30.0.0 Sakuga Anime FX Studio (`sakuga_anime_fx`)
# ---------------------------------------------------------------------------
SAKUGA_ANIME_FX: Tuple[str, ...] = (
    "yutapon_debris_cubes",
    "ukiyoe_brushwork_slash",
    "sakuga_polarity_impact_frame",
    "kaneda_light_trails",
    "domain_mandala_expansion",
)

# ---------------------------------------------------------------------------
# v37.0.0 Cinematic Combat, Front Weapon FX & Showpiece Choreographies
# ---------------------------------------------------------------------------
FRONT_WEAPON_FX: Tuple[str, ...] = (
    "front_sword_slash",
    "front_spear_throw",
    "front_gada_smash",
    "front_chakra_spin_throw",
)

WEAPON_CHOREOGRAPHIES: Tuple[str, ...] = (
    "trishula_overhead_earth_slam",
    "spear_overhead_earth_slam",
    "khadga_figure8_crescent",
    "gada_whirl_meteor_slam",
    "chakra_orbit_launch",
)

# ---------------------------------------------------------------------------
# v71.0.0 Clean Architecture, Unified Weapon Mapping & CANONICAL_MAP
# ---------------------------------------------------------------------------
MARTIAL_MOVESETS: Tuple[str, ...] = (
    "kalari_simha_pounce",
    "kalari_urumi_whirlwind",
    "kalari_pata_lunge",
    "malla_shoulder_throw",
    "silambam_staff_vortex",
    "kalari_marichil_aerial_slash",
)

EYE_ACTING_PRESETS: Tuple[str, ...] = (
    "devotional_tear_shimmer",
    "raudra_third_eye_ignite",
    "shock_pupil_snap",
    "divine_darshan_awe",
    "calm_blink_resolve",
)

HAND_ACTING_PRESETS: Tuple[str, ...] = (
    "bow_grip_tension",
    "diya_cupped_warmth",
    "lotus_offering_unfold",
    "anjali_namaste_part",
    "wrath_fist_clench",
)

FOREGROUND_FRAMING_PRESETS: Tuple[str, ...] = (
    "ashoka_grove_leaves",
    "temple_pillar_and_bell",
    "battlefield_spear_silhouette",
    "aarti_bokeh_embers",
    "palace_arch_jharokha",
)

WATER_SURFACE_PRESETS: Tuple[str, ...] = (
    "ganga_ghat_dusk",
    "monsoon_rain_river",
    "pushkara_lotus_pond",
    "sarayu_golden_dawn",
    "yamuna_moonlit_vrindavan",
)

_WEAPON_CATEGORY_TO_FAMILY: Dict[str, str] = {
    "archery": "bow_arrow",
    "bow": "bow_arrow",
    "bow_arrow": "bow_arrow",
    "arrow": "bow_arrow",
    "projectile": "bow_arrow",
    "blade": "sword_blade",
    "sword": "sword_blade",
    "sword_blade": "sword_blade",
    "khadga": "sword_blade",
    "blunt_vajra": "mace_club",
    "mace": "mace_club",
    "club": "mace_club",
    "mace_club": "mace_club",
    "gada": "mace_club",
    "vajra": "mace_club",
    "polearm": "polearm_trident_spear",
    "trident": "polearm_trident_spear",
    "spear": "polearm_trident_spear",
    "polearm_trident_spear": "polearm_trident_spear",
    "trishula": "polearm_trident_spear",
    "chakra": "chakra_discus",
    "discus": "chakra_discus",
    "chakra_discus": "chakra_discus",
    "sacred": "sacred_binding",
    "binding": "sacred_binding",
    "noose": "sacred_binding",
    "pasha": "sacred_binding",
    "sacred_binding": "sacred_binding",
}

_WEAPON_FAMILY_TO_CATEGORY: Dict[str, str] = {
    "bow_arrow": "archery",
    "mace_club": "blunt_vajra",
    "sword_blade": "blade",
    "polearm_trident_spear": "polearm",
    "chakra_discus": "chakra",
    "sacred_binding": "sacred",
}

# Canonical vs. specialized vs. legacy module routing across all overlapping clusters.
CANONICAL_MAP: Dict[str, Dict[str, Any]] = {
    "episode_pipeline": {
        "canonical": "episode_studio",
        "specialized": [
            "episode_director",
            "dialogue_blocking",
            "indic_caption_renderer",
            "virtual_camera",
            "audio_master",
        ],
        "legacy": ["myth_motion", "myth_motion_episodes", "myth_fx_motion", "shots"],
        "when_to_use": "Use episode_compiler to compile full multi-shot anime episodes with camera, blocking, captions, and audio.",
        "avoid_when": "Avoid legacy myth_motion or shots helpers for new full-episode pipelines.",
    },
    "core_utilities": {
        "canonical": "kit_core",
        "specialized": ["kit_registry", "palette_audit", "preview_room_builder"],
        "legacy": [],
        "when_to_use": "Use kit_core for shared math, palette, and SVG primitives, and kit_registry.search()/describe() for discovery.",
        "avoid_when": "Avoid dumping the full 231 KB get_usage_guide() when search() or describe() suffices.",
    },
    "audio_and_sfx": {
        "canonical": "audio_master",
        "specialized": ["sfx_mixer"],
        "legacy": [],
        "when_to_use": "Use audio_master for episode-level dialogue, ambience, and LUFS mastering, backed by sfx_mixer presets.",
        "avoid_when": "Avoid hand-mixing raw WAV tracks outside audio_master or sfx_mixer.",
    },
    "camera_and_optics": {
        "canonical": "multiplane_camera_compositor",
        "specialized": [
            "anime_camera_optics",
            "aerial_camera_engine",
            "anime_parallax_and_cadence",
            "birdseye_battle_cinema",
            "birdseye_temples_cities",
        ],
        "legacy": [],
        "when_to_use": "Use virtual_camera for pan/zoom/shake keyframing and anime_camera_optics or aerial_camera_engine for lens or bird's-eye shots.",
        "avoid_when": "Avoid hardcoding manual SVG viewport transforms when virtual_camera can drive the shot.",
    },
    "staging_and_composition": {
        "canonical": "anime_cinematic_staging",
        "specialized": [
            "anime_cinema_composition",
            "anime_foreground_depth_framing",
            "dialogue_blocking",
            "anime_fx_framing",
            "daksha_yagna_scenes",
            "inserts",
        ],
        "legacy": ["shots"],
        "when_to_use": "Use anime_cinematic_staging for shot-reverse-shot and spatial depth, paired with anime_foreground_depth_framing for silhouette framing.",
        "avoid_when": "Avoid legacy shots.py room layouts for cinematic multi-plane anime staging.",
    },
    "anime_fx": {
        "canonical": "anime_fx_engine",
        "specialized": [
            "combat_fx_composer",
            "universal_fx_binder",
            "anime_fx_sakuga",
            "anime_fx_cosmic",
            "anime_fx_divine",
            "anime_fx_impact",
            "anime_fx_brushwork_domains",
            "anime_fx_kaneda_smears",
            "anime_fx_crayon_grain",
            "anime_fx_ghibli_atmos",
            "anime_fx_ghibli_clouds_emotes",
        "anime_fx_divine_storms_and_barriers",
        "shinchan_style_guardian",
            "vajra_sky_storm_fx",
            "mythic_env_impact_fx",
            "mace_seismic_fx",
            "nagapasha_fx",
            "arrow_multiply_fx",
            "chakra_front_fx",
            "combat_front_fx",
            "front_weapon_fx",
            "hoof_dust_fx",
            "horde_and_goddess_arms_fx",
            "pushpaka_vimana_fx",
        ],
        "legacy": ["myth_ds_elements", "myth_ds_props"],
        "when_to_use": "Use anime_fx_engine or combat_fx_composer to dispatch warm-crayon FX, and specialized modules like vajra_sky_storm_fx for signature set-pieces.",
        "avoid_when": "Avoid legacy episode-bound myth_ds_elements/myth_ds_props for reusable FX.",
    },
    "weapon_fx_and_registration": {
        "canonical": "weapon_families",
        "specialized": [
            "weapon_archery",
            "weapon_blades",
            "weapon_blunt_vajra",
            "weapon_chakra",
            "weapon_polearms",
            "weapon_sacred",
            "weapon_choreography_v37",
            "weapon_elemental_aura",
        "profile_cloth",
        "myth_regalia",
        "garment_engine",
        "birdseye_combat_fx_40_60",
        "birdseye_vahana_flight_40_60",
        "birdseye_characters_40_60",
        "birdseye_battle_cinema",
        "birdseye_temples_cities",
        "aerial_camera_engine",
            "weapon_hand_sync",
            "weapon_summon_fx",
            "weapon_break_and_drops",
            "projectile_engine",
        ],
        "legacy": ["myth_ds_thrones"],
        "when_to_use": "Use weapon_families (or kit_registry.register_weapon/register_custom_weapon) so custom weapons inherit all family FX automatically.",
        "avoid_when": "Avoid duplicating weapon FX per-episode when weapon_families already provides family dispatch.",
    },
    "combat_choreography": {
        "canonical": "combat_fx_composer",
        "specialized": [
            "combat_motion",
            "shastra_vidya_martial_arts",
            "multi_arm_combat",
            "selective_arm_control",
            "fist_fight_combat",
            "leg_combat_kicks",
            "trident_360_combat",
            "hit_reaction_and_defeat",
            "saree_kick_drape_fx",
            "celestial_flight",
            "war_crowd_engine",
        ],
        "legacy": ["myth_ds_fight", "myth_ds_v25", "myth_battle"],
        "when_to_use": "Use combat_fx_composer for 4-tier fight recipes and shastra_vidya_martial_arts for authentic Indian martial movesets.",
        "avoid_when": "Avoid legacy episode-specific fight scripts like myth_ds_fight for new battles.",
    },
    "face_and_eye_acting": {
        "canonical": "human_face_control",
        "specialized": [
            "anime_eye_acting_cinema",
            "emotion_morph",
            "anime_micro_acting",
            "living_idle_engine",
        ],
        "legacy": ["face_motion", "side_eye_mouth"],
        "when_to_use": "Use human_face_control for full facial acting and anime_eye_acting_cinema for emotional macro eye close-ups.",
        "avoid_when": "Avoid calling legacy face_motion or low-level side_eye_mouth directly for new character acting.",
    },
    "hand_and_limb_acting": {
        "canonical": "human_limb_control",
        "specialized": [
            "anime_hand_acting_cinema",
            "selective_arm_control",
            "pose_blender",
            "front_pose_engine",
            "canon_pose_hook",
            "human_actions",
        ],
        "legacy": ["side_limbs_hands"],
        "when_to_use": "Use human_limb_control for 2-bone IK/mudras and anime_hand_acting_cinema for expressive finger close-ups.",
        "avoid_when": "Avoid calling low-level side_limbs_hands directly when human_limb_control handles all views.",
    },
    "character_rig_and_garments": {
        "canonical": "crayon_human",
        "specialized": [
            "garment_engine",
            "profile_rig",
            "hairlib",
            "profile_hair",
            "profile_cloth",
            "myth_regalia",
            "propslib",
        ],
        "legacy": ["side_body_anatomy", "side_face_anatomy"],
        "when_to_use": "Use crayon_human and garment_engine as the single-source-of-truth character and multi-view clothing base.",
        "avoid_when": "Avoid bypassing crayon_human/profile_rig to call internal side_body_anatomy or side_face_anatomy directly.",
    },
    "character_roster": {
        "canonical": "myth_gods",
        "specialized": [
            "myth_devi",
            "myth_shakti",
            "myth_deva",
            "myth_asura",
            "myth_cast",
            "myth_beings",
            "myth_indra",
            "myth_kubera",
            "myth_court_extra",
            "myth_ep2",
        ],
        "legacy": ["myth_raktabija", "raktabija_scenes"],
        "when_to_use": "Use kit_registry.get_character(name) or the canon roster modules (myth_gods, myth_devi, myth_asura, myth_cast) for characters.",
        "avoid_when": "Avoid legacy myth_raktabija facades when myth_devi or kit_registry.get_character() provides the builder.",
    },
    "motion_and_physics": {
        "canonical": "kinematic_motion_core",
        "specialized": [
            "anime_motion_realism",
            "anime_weight_and_footwork",
            "anime_cloth_hair_physics",
            "anim",
            "myth_motion_core",
        ],
        "legacy": ["myth_motion"],
        "when_to_use": "Use kinematic_motion_core for anticipation, 2-bone IK, and spring physics, paired with anime_motion_realism for sakuga timing.",
        "avoid_when": "Avoid legacy myth_motion facades for new kinematic motion rigs.",
    },
    "lighting_and_color": {
        "canonical": "anime_lighting_cinema",
        "specialized": [
            "anime_color_script_engine",
            "anime_grounded_shadows_flicker",
            "anime_line_craft",
        ],
        "legacy": [],
        "when_to_use": "Use anime_lighting_cinema for directional shadows/rim light and anime_color_script_engine for scene emotional palettes.",
        "avoid_when": "Avoid manual non-palette hex overrides that bypass warm crayon lighting presets.",
    },
    "post_render_crayon_finish": {
        "canonical": "crayon_finish",
        "specialized": ["anime_fx_crayon_grain", "palette_audit"],
        "legacy": ["crayon_grade"],
        "when_to_use": "Use crayon_finish.finish_image() once at post-render for paper grain, wobble, and warm grading.",
        "avoid_when": "Never double-grade with crayon_grade.grade_image() after crayon_finish.finish_image().",
    },
    "water_weather_and_ambience": {
        "canonical": "anime_weather_water_physics",
        "specialized": [
            "anime_water_reflection_physics",
            "anime_nature_wind_physics",
            "anime_living_ambience_fx",
            "anime_material_and_ambience",
        ],
        "legacy": [],
        "when_to_use": "Use anime_weather_water_physics for rain/weather and anime_water_reflection_physics for sacred rivers, ripples, and floating diyas.",
        "avoid_when": "Avoid static flat rectangles for water or weather when procedural physics overlays exist.",
    },
    "scenes_and_backdrops": {
        "canonical": "high_detail_backdrop_router",
        "specialized": [
            "myth_backdrops",
            "myth_arch_kit",
            "sets",
            "scenery",
            "components",
            "myth_thrones",
            "myth_cards",
        ],
        "legacy": ["myth_ds_scenes", "myth_rk_scenes"],
        "when_to_use": "Use scene_composer with myth_backdrops and myth_arch_kit for reusable parallax mythological environments.",
        "avoid_when": "Avoid episode-locked myth_ds_scenes/myth_rk_scenes unless reproducing those specific legacy episodes.",
    },
    "vahanas_and_mounts": {
        "canonical": "vahana_motion",
        "specialized": ["myth_vahana", "vahana_combat", "animal_motion"],
        "legacy": [],
        "when_to_use": "Use vahana_motion for articulated mount locomotion/rider sync and myth_vahana/vahana_combat for mount art and attacks.",
        "avoid_when": "Avoid scaling mounts manually without MOUNT_SCALE_RULES.",
    },
    "page_transitions": {
        "canonical": "page_transitions",
        "specialized": ["page_transitions_mythology", "page_transitions_storybook"],
        "legacy": [],
        "when_to_use": "Use page_transitions facade for all storybook, mythology, and sakuga scene transitions.",
        "avoid_when": "Avoid importing internal transition sub-modules directly when page_transitions dispatches them.",
    },
    "captions_and_subtitles": {
        "canonical": "indic_caption_renderer",
        "specialized": ["myth_cards"],
        "legacy": [],
        "when_to_use": "Use indic_caption_renderer for word-timed multi-script Indian language and English captions.",
        "avoid_when": "Avoid hardcoding unshaped SVG <text> overlays for Devanagari or regional Indic scripts.",
    },
    "narration_and_planning": {
        "canonical": "narration_to_anime_planner",
        "specialized": ["episode_director", "kit_registry", "puppet_quick_api"],
        "legacy": [],
        "when_to_use": "Always run narration_to_anime_planner BEFORE rendering any narrated episode or Short to map beats to kit capabilities (USE_EXISTING vs EXTEND_KIT_FIRST) and audit anti-slideshow motion.",
        "avoid_when": "Never skip planning or jump straight to static PNG frames with FFmpeg zoompan.",
    },
    "agent_quick_api": {
        "canonical": "puppet_quick_api",
        "specialized": ["pose_blender", "episode_director", "kit_registry"],
        "legacy": [],
        "when_to_use": "Use puppet_quick_api (quick_character, quick_fight_beat, quick_discover) for zero-boilerplate 1-line character renders, 8 combat styles + 40/60-deg aerial duels with CombatFXComposer restraint, and rapid canon discovery.",
        "avoid_when": "Avoid hand-writing boilerplate SVG defs, lower-layer cleanup, or manual figure/FX wiring when puppet_quick_api handles it out of the box.",
    },
    "full_body_puppet_animation": {
        "canonical": "full_body_rig_animator",
        "specialized": [
            "shiva_jata_hair_studio",
            "reclining_sati_and_lying_bodies",
            "animal_head_human_studio",
            "leg_cuff_studio",
        ],
        "legacy": [],
        "when_to_use": "Use full_body_rig_animator for 24fps per-body-part puppet keyframes, shiva_jata_hair_studio for multi-state dreadlocks, reclining_sati_and_lying_bodies for reclining/carried poses, animal_head_human_studio for animal-headed deities, and leg_cuff_studio for cylindrical 3D ankle cuffs.",
        "avoid_when": "Avoid rigid static SVG figures when full-body articulated puppet animation is needed.",
    },
    "elemental_sacred_fx": {
        "canonical": "fire_fx_studio",
        "specialized": [
            "ganga_stream_fx",
            "daksha_yagna_scenes",
            "birdseye_projection_core",
        ],
        "legacy": [],
        "when_to_use": "Use fire_fx_studio for 6 warm-crayon fire styles (yagna, yogagni, diya, embers, cosmic aura), ganga_stream_fx for Shiva's flowing Ganga stream, daksha_yagna_scenes for Daksha Yagna court/Kailash/yagna environments, and birdseye_projection_core for 40/60-degree aerial shots.",
        "avoid_when": "Avoid flat polygonal fire cones or unprojected 2D backdrops for aerial/sacred fire sequences.",
    },
}


def _module_is_available(mod_name: str) -> bool:
    try:
        return importlib.util.find_spec(mod_name) is not None
    except Exception:
        return False


def _build_module_canonical_index() -> Dict[str, Dict[str, str]]:
    idx: Dict[str, Dict[str, str]] = {}
    for cluster, info in CANONICAL_MAP.items():
        canon = str(info["canonical"])
        wtu = str(info.get("when_to_use") or "")
        aw = str(info.get("avoid_when") or "")
        if canon not in idx and _module_is_available(canon):
            idx[canon] = {
                "cluster": cluster,
                "status": "canonical",
                "canonical_module": canon,
                "when_to_use": wtu,
                "avoid_when": aw,
            }
        for spec_mod in info.get("specialized", ()):
            if spec_mod not in idx and _module_is_available(spec_mod):
                idx[spec_mod] = {
                    "cluster": cluster,
                    "status": "specialized",
                    "canonical_module": canon,
                    "when_to_use": wtu,
                    "avoid_when": aw,
                }
        for leg_mod in info.get("legacy", ()):
            if leg_mod not in idx and _module_is_available(leg_mod):
                idx[leg_mod] = {
                    "cluster": cluster,
                    "status": "legacy",
                    "canonical_module": canon,
                    "when_to_use": wtu,
                    "avoid_when": aw,
                }
    return idx


_MODULE_CANONICAL_INDEX: Dict[str, Dict[str, str]] = _build_module_canonical_index()

# 20 canonical procedural audio SFX presets (15 v23 + 5 v24 additions)
_FALLBACK_V24_SFX_PRESETS: Tuple[str, ...] = (
    "astra_charge_hum",
    "blade_slash_whoosh",
    "chariot_hooves_rumble",
    "comic_emote_pop",
    "fire_whoosh_ignite",
    "fist_punch_impact",
    "impact_thunder_thump",
    "page_turn_rustle",
    "petal_wind_chime",
    "scroll_unroll",
    "shankha_conch_blow",
    "temple_bell_ghanta",
    "vajra_lightning_crack",
    "weapon_dismiss_vanish",
    "weapon_summon_shimmer",
    # v24.0.0 additions
    "kick_whoosh_impact",
    "weapon_shatter_crack",
    "prop_clatter_drop",
    "arrow_multiply_swarm",
    "hurt_grunt_recoil",
)



# ---------------------------------------------------------------------------
# Internal Helpers
# ---------------------------------------------------------------------------
def _norm_key(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Component name must be a non-empty string.")
    cleaned = re.sub(r"[\s\-]+", "_", name.strip().lower())
    if not cleaned.strip("_") or not any(ch.isalnum() for ch in cleaned):
        raise ValueError(f"Component name must contain alphanumeric characters, got {name!r}.")
    return cleaned


def _safe_import(module_name: str, *, loaded_only: bool = False) -> Any:
    """Safely fetch a kit module from sys.modules or import it lazily."""
    if module_name in sys.modules:
        return sys.modules[module_name]
    if loaded_only:
        return None
    try:
        return importlib.import_module(module_name)
    except Exception:
        return None


def _safe_import_anime_fx_engine() -> Any:
    """
    Safely import ``anime_fx_engine`` if present, checking
    ``importlib.util.find_spec("anime_fx_engine")`` first so missing modules
    fail gracefully without noisy import errors.
    """
    if "anime_fx_engine" in sys.modules:
        return sys.modules["anime_fx_engine"]
    try:
        if importlib.util.find_spec("anime_fx_engine") is None:
            return None
        return importlib.import_module("anime_fx_engine")
    except Exception:
        return None


def _safe_import_universal_fx_binder() -> Any:
    """
    Safely import ``universal_fx_binder`` if present, checking
    ``importlib.util.find_spec("universal_fx_binder")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "universal_fx_binder" in sys.modules:
        return sys.modules["universal_fx_binder"]
    try:
        if importlib.util.find_spec("universal_fx_binder") is None:
            return None
        return importlib.import_module("universal_fx_binder")
    except Exception:
        return None


def _safe_import_page_transitions() -> Any:
    """
    Safely import ``page_transitions`` if present, checking
    ``importlib.util.find_spec("page_transitions")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "page_transitions" in sys.modules:
        return sys.modules["page_transitions"]
    try:
        if importlib.util.find_spec("page_transitions") is None:
            return None
        return importlib.import_module("page_transitions")
    except Exception:
        return None


def _safe_import_sfx_mixer() -> Any:
    """
    Safely import ``sfx_mixer`` if present, checking
    ``importlib.util.find_spec("sfx_mixer")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "sfx_mixer" in sys.modules:
        return sys.modules["sfx_mixer"]
    try:
        if importlib.util.find_spec("sfx_mixer") is None:
            return None
        return importlib.import_module("sfx_mixer")
    except Exception:
        return None


def _safe_import_war_crowd_engine() -> Any:
    """
    Safely import ``war_crowd_engine`` if present, checking
    ``importlib.util.find_spec("war_crowd_engine")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "war_crowd_engine" in sys.modules:
        return sys.modules["war_crowd_engine"]
    try:
        if importlib.util.find_spec("war_crowd_engine") is None:
            return None
        return importlib.import_module("war_crowd_engine")
    except Exception:
        return None


def _safe_import_weapon_summon_fx() -> Any:
    """
    Safely import ``weapon_summon_fx`` if present, checking
    ``importlib.util.find_spec("weapon_summon_fx")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "weapon_summon_fx" in sys.modules:
        return sys.modules["weapon_summon_fx"]
    try:
        if importlib.util.find_spec("weapon_summon_fx") is None:
            return None
        return importlib.import_module("weapon_summon_fx")
    except Exception:
        return None


def _safe_import_fist_fight_combat() -> Any:
    """
    Safely import ``fist_fight_combat`` if present, checking
    ``importlib.util.find_spec("fist_fight_combat")`` first so missing
    modules fail gracefully if not yet merged.
    """
    if "fist_fight_combat" in sys.modules:
        return sys.modules["fist_fight_combat"]
    try:
        if importlib.util.find_spec("fist_fight_combat") is None:
            return None
        return importlib.import_module("fist_fight_combat")
    except Exception:
        return None

def _safe_import_optional(module_name: str) -> Any:
    """
    Safely import an optional kit module using ``importlib.util.find_spec``
    so standalone or partially merged environments degrade gracefully.
    """
    if module_name in sys.modules:
        return sys.modules[module_name]
    try:
        if importlib.util.find_spec(module_name) is None:
            return None
        return importlib.import_module(module_name)
    except Exception:
        return None



def _get_live_mount_scale_rules() -> Dict[str, float]:
    """Return live ``vahana_motion.MOUNT_SCALE_RULES`` when available, else fallback."""
    vm = _safe_import("vahana_motion")
    rules = getattr(vm, "MOUNT_SCALE_RULES", None) if vm is not None else None
    if isinstance(rules, dict):
        return rules
    return _FALLBACK_MOUNT_SCALE_RULES


# Exposed live reference synced directly with vahana_motion.MOUNT_SCALE_RULES
MOUNT_SCALE_RULES: Dict[str, float] = _get_live_mount_scale_rules()


def _record_sync(
    subsystem: str,
    key: str,
    target_dict: Dict[str, Any],
    had_prior: bool,
    prior_value: Any,
) -> None:
    snap_key = (subsystem, key)
    bucket = _SYNCED_SNAPSHOTS.setdefault(snap_key, {})
    dict_id = id(target_dict)
    if dict_id not in bucket:
        bucket[dict_id] = (target_dict, had_prior, prior_value)


def _rollback_sync(subsystem: str, key: str) -> None:
    snap = _SYNCED_SNAPSHOTS.pop((subsystem, key), None)
    had_any_prior = bool(snap and any(had_prior for _, had_prior, _ in snap.values()))
    if snap:
        for target_dict, had_prior, prior_value in snap.values():
            if had_prior:
                target_dict[key] = prior_value
            else:
                target_dict.pop(key, None)
    if subsystem == "anime_fx" and not had_any_prior:
        afe = _safe_import_anime_fx_engine()
        if afe is not None:
            unreg_fn = getattr(afe, "unregister_anime_fx", None)
            if callable(unreg_fn):
                try:
                    unreg_fn(key)
                except Exception:
                    pass
    elif subsystem == "transitions" and not had_any_prior:
        pt = _safe_import_page_transitions()
        if pt is not None:
            unreg_fn = getattr(pt, "unregister_transition", None)
            if callable(unreg_fn):
                try:
                    unreg_fn(key)
                except Exception:
                    pass
            reg = getattr(pt, "TRANSITION_REGISTRY", None)
            if isinstance(reg, dict):
                reg.pop(key, None)
    elif subsystem == "sfx" and not had_any_prior:
        sm = _safe_import_sfx_mixer()
        if sm is not None:
            unreg_fn = getattr(sm, "unregister_sfx", None)
            if callable(unreg_fn):
                try:
                    unreg_fn(key)
                except Exception:
                    pass
            for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS", "PRESETS", "REGISTRY"):
                reg = getattr(sm, attr_name, None)
                if isinstance(reg, dict):
                    reg.pop(key, None)


_DAY1_CAST_SYNCED: bool = False


def _ensure_day1_cast_synced() -> None:
    global _DAY1_CAST_SYNCED
    if _DAY1_CAST_SYNCED:
        return
    _DAY1_CAST_SYNCED = True
    try:
        from packs.indic_mythology import mahabharata_day1_assets as _day1_mod
        if hasattr(_day1_mod, "register_day1_props_and_cast"):
            _day1_mod.register_day1_props_and_cast()
    except Exception:
        pass


def _discover_builtin_characters() -> Dict[str, Dict[str, Any]]:
    """Introspect all canon character builders across mythology character modules."""
    _ensure_day1_cast_synced()
    found: Dict[str, Dict[str, Any]] = {}

    # 1. Direct named builder functions (highest specificity for canon gods/devis)
    _direct_aliases = {
        "chandi": ("myth_devi", "chandika"),
        "mahakali": ("myth_devi", "kali"),
        "mahishasura": ("myth_asura", "mahisha"),
    }
    for mod_name, category, fn_names in _DIRECT_CHARACTER_BUILDERS:
        mod = _safe_import(mod_name)
        if mod is None:
            continue
        for fn_name in fn_names:
            fn = getattr(mod, fn_name, None)
            if not callable(fn) and fn_name in _direct_aliases:
                alias_mod_name, alias_target = _direct_aliases[fn_name]
                alias_mod = _safe_import(alias_mod_name)
                if alias_mod is not None:
                    fn = getattr(alias_mod, alias_target, None)
                    if not callable(fn):
                        factory = getattr(alias_mod, "asura", None) if alias_mod_name == "myth_asura" else None
                        specs = getattr(alias_mod, "SPECS", None)
                        if callable(factory) and isinstance(specs, dict) and alias_target in specs:
                            fn = functools.partial(factory, alias_target)
            if callable(fn) and fn_name not in found:
                found[fn_name] = {
                    "builder": fn,
                    "source": mod_name,
                    "category": category,
                    "is_plugin": False,
                }

    # 2. Spec-driven factories (myth_shakti, myth_deva, myth_asura)
    for mod_name, specs_attr, factory_name, category in _FACTORY_CHARACTER_REGISTRIES:
        mod = _safe_import(mod_name)
        if mod is None:
            continue
        specs = getattr(mod, specs_attr, None)
        factory = getattr(mod, factory_name, None)
        if isinstance(specs, dict) and callable(factory):
            for spec_key in specs.keys():
                key = str(spec_key).strip().lower()
                if key not in found:
                    found[key] = {
                        "builder": functools.partial(factory, key),
                        "source": f"{mod_name}.{factory_name}",
                        "category": category,
                        "is_plugin": False,
                    }

    if "hayagriva" not in found:
        _gods_mod = _safe_import("myth_gods")
        _ah_mod = _safe_import("animal_head_human_studio")
        _vishnu_fn = getattr(_gods_mod, "vishnu", None) if _gods_mod is not None else None
        _attach_fn = getattr(_ah_mod, "attach_animal_head_to_figure", None) if _ah_mod is not None else None
        if callable(_vishnu_fn) and callable(_attach_fn):
            def _hayagriva_builder(
                uid: str = "",
                em: str = "serene",
                view: str = "front",
                facing: Any = None,
                blink: Any = None,
                viseme: Any = None,
                **kw: Any,
            ) -> Any:
                fig = _vishnu_fn(
                    uid=uid or "hayagriva", em=em, view=view, facing=facing,
                    blink=blink, viseme=viseme, **kw,
                )
                return _attach_fn(
                    fig,
                    species="horse_hayagriva",
                    emotion=em,
                    crown=True,
                    tilak=True,
                    uid=uid or None,
                    blink=blink,
                    viseme=viseme,
                )

            found["hayagriva"] = {
                "builder": _hayagriva_builder,
                "source": "animal_head_human_studio.attach_animal_head_to_figure",
                "category": "gods",
                "is_plugin": False,
            }

    return found


def _discover_builtin_weapons() -> Dict[str, Dict[str, Any]]:
    """Introspect all 6 weapon_* modules plus projectile_engine."""
    found: Dict[str, Dict[str, Any]] = {}
    for mod_name, attr_name, category in _WEAPON_MODULES:
        mod = _safe_import(mod_name)
        if mod is None:
            continue
        container = getattr(mod, attr_name, None)
        if isinstance(container, dict):
            for w_key, w_val in container.items():
                key = str(w_key)
                if key not in found:
                    found[key] = {
                        "entry": w_val,
                        "source": f"{mod_name}.{attr_name}",
                        "category": category,
                        "is_plugin": False,
                    }
        elif isinstance(container, (list, tuple, set)):
            for w_key in container:
                key = str(w_key)
                if key not in found:
                    found[key] = {
                        "entry": getattr(mod, key, None),
                        "source": f"{mod_name}.{attr_name}",
                        "category": category,
                        "is_plugin": False,
                    }
    wf = _safe_import_weapon_families()
    if wf is not None:
        families = getattr(wf, "WEAPON_FAMILIES", None)
        if isinstance(families, dict):
            for fam_key, fam_spec in families.items():
                if not isinstance(fam_spec, dict):
                    continue
                weapons_map = fam_spec.get("weapons")
                if not isinstance(weapons_map, dict):
                    continue
                cat = _WEAPON_FAMILY_TO_CATEGORY.get(str(fam_key), str(fam_key))
                for w_key, w_spec in weapons_map.items():
                    key = str(w_key)
                    if key in _CUSTOM_WEAPONS:
                        continue
                    if key not in found:
                        found[key] = {
                            "entry": w_spec,
                            "source": f"weapon_families.WEAPON_FAMILIES[{fam_key!r}]",
                            "category": cat,
                            "is_plugin": False,
                        }
    return found


def _resolve_builtin_vahana_builder(
    key: str,
    mv: Any = None,
) -> Optional[Callable[..., Any]]:
    """
    Resolve a built-in vahana draw callable by canonical name or alias
    (e.g. ``simha`` -> ``lion``, ``mayura`` -> ``peacock``, ``mesha`` -> ``ram``,
    ``varaha`` -> ``myth_beings.varaha``).
    """
    if mv is None:
        mv = _safe_import("myth_vahana")
    mounts = getattr(mv, "MOUNTS", None) if mv is not None else None
    if isinstance(mounts, dict):
        if key in mounts and callable(mounts[key]):
            return mounts[key]
        aliased = _VAHANA_MOUNT_ALIASES.get(key)
        if aliased and aliased in mounts and callable(mounts[aliased]):
            return mounts[aliased]

    target = _VAHANA_MOUNT_ALIASES.get(key, key)
    if target in ("varaha", "shesha"):
        mb = _safe_import("myth_beings")
        being_fn = getattr(mb, target, None) if mb is not None else None
        if callable(being_fn):
            return being_fn
    return None


def _discover_builtin_vahanas() -> Dict[str, Dict[str, Any]]:
    """Introspect myth_vahana.MOUNTS and vahana_motion.MOUNT_SCALE_RULES."""
    found: Dict[str, Dict[str, Any]] = {}
    mv = _safe_import("myth_vahana")
    vm = _safe_import("vahana_motion")
    scale_rules = getattr(vm, "MOUNT_SCALE_RULES", None) if vm is not None else None
    if not isinstance(scale_rules, dict):
        scale_rules = MOUNT_SCALE_RULES

    if mv is not None and isinstance(getattr(mv, "MOUNTS", None), dict):
        for v_name, v_fn in mv.MOUNTS.items():
            key = str(v_name)
            scale_key = _VAHANA_SCALE_ALIASES.get(key, key)
            found[key] = {
                "builder": v_fn,
                "mount_scale": float(scale_rules.get(key, scale_rules.get(scale_key, 1.22))),
                "source": "myth_vahana.MOUNTS",
                "category": "vahana",
                "is_plugin": False,
            }

    if isinstance(scale_rules, dict):
        for v_name, m_scale in scale_rules.items():
            key = str(v_name)
            if key not in found:
                resolved = _resolve_builtin_vahana_builder(key, mv)
                found[key] = {
                    "builder": resolved,
                    "mount_scale": float(m_scale),
                    "source": "vahana_motion.MOUNT_SCALE_RULES",
                    "category": "vahana" if callable(resolved) else "vahana_scale_rule",
                    "is_plugin": False,
                }
            else:
                found[key]["mount_scale"] = float(m_scale)

    return found


def _resolve_anime_fx_callable(afe: Any, key: str) -> Optional[Callable[..., str]]:
    """Resolve an effect callable from ``anime_fx_engine`` by name."""
    get_fn = getattr(afe, "get_anime_fx", None)
    if callable(get_fn):
        try:
            candidate = get_fn(key)
            if callable(candidate):
                return candidate
        except Exception:
            pass
    for attr_name in ("ANIME_FX_REGISTRY", "ANIME_FX", "FX_REGISTRY", "REGISTRY"):
        reg = getattr(afe, attr_name, None)
        if isinstance(reg, dict) and key in reg:
            val = reg[key]
            if callable(val):
                return val
            if isinstance(val, dict) and callable(val.get("fn")):
                return val["fn"]
    attr = getattr(afe, key, None)
    return attr if callable(attr) else None


def _discover_builtin_anime_fx() -> Dict[str, Dict[str, Any]]:
    """
    Introspect all built-in anime and combat FX from ``anime_fx_engine``
    (via ``list_anime_fx()``) and ``combat_front_fx`` (``FRONT_FX``).
    Gracefully handles missing ``anime_fx_engine``.
    """
    found: Dict[str, Dict[str, Any]] = {}

    # 1. anime_fx_engine (v17.0.0 Universal Crayon & Shin-chan Grain FX Studio core)
    afe = _safe_import_anime_fx_engine()
    if afe is not None:
        list_fn = getattr(afe, "list_anime_fx", None)
        fx_items: Any = None
        if callable(list_fn):
            try:
                fx_items = list_fn()
            except Exception:
                fx_items = None

        def _ingest_anime_fx_source(items: Any, source_label: str) -> None:
            if isinstance(items, dict):
                for fx_name, fx_val in items.items():
                    key = str(fx_name).strip().lower().replace(" ", "_")
                    if not key:
                        continue
                    if callable(fx_val):
                        fn: Optional[Callable[..., str]] = fx_val
                        cat = "anime_fx"
                    elif isinstance(fx_val, dict):
                        fn = (
                            fx_val.get("fn")
                            if callable(fx_val.get("fn"))
                            else _resolve_anime_fx_callable(afe, key)
                        )
                        cat = str(fx_val.get("category") or "anime_fx")
                    else:
                        fn = _resolve_anime_fx_callable(afe, key)
                        cat = "anime_fx"
                    if key not in found:
                        found[key] = {
                            "fn": fn,
                            "source": source_label,
                            "category": cat,
                            "is_plugin": False,
                        }
            elif isinstance(items, (list, tuple, set)):
                for fx_name in items:
                    key = str(fx_name).strip().lower().replace(" ", "_")
                    if not key or key in found:
                        continue
                    found[key] = {
                        "fn": _resolve_anime_fx_callable(afe, key),
                        "source": source_label,
                        "category": "anime_fx",
                        "is_plugin": False,
                    }

        if fx_items is not None:
            _ingest_anime_fx_source(fx_items, "anime_fx_engine.list_anime_fx")

        # Also sweep dict-backed registries so all 26+ v17 effects are guaranteed discovered
        for attr_name in ("ANIME_FX_REGISTRY", "ANIME_FX", "FX_REGISTRY", "REGISTRY"):
            reg = getattr(afe, attr_name, None)
            if isinstance(reg, dict):
                _ingest_anime_fx_source(reg, f"anime_fx_engine.{attr_name}")

    # 2. combat_front_fx (front-view combat bursts, slashes, rings, aura flares)
    cff = _safe_import("combat_front_fx")
    if cff is not None:
        front_fx = getattr(cff, "FRONT_FX", None)
        if isinstance(front_fx, dict):
            for fx_name, fx_fn in front_fx.items():
                key = str(fx_name).strip().lower().replace(" ", "_")
                if key and key not in found:
                    found[key] = {
                        "fn": fx_fn if callable(fx_fn) else None,
                        "source": "combat_front_fx.FRONT_FX",
                        "category": "combat_front_fx",
                        "is_plugin": False,
                    }

    # 3. weapon_elemental_aura (v19.0.0 Weapon-Attached Elemental Aura Studio fallback)
    if "weapon_elemental_aura" not in found:
        try:
            if importlib.util.find_spec("weapon_elemental_aura") is not None:
                wea_mod = importlib.import_module("weapon_elemental_aura")
                wea_fn = getattr(wea_mod, "weapon_elemental_aura", None)
                if callable(wea_fn):
                    found["weapon_elemental_aura"] = {
                        "fn": wea_fn,
                        "source": "weapon_elemental_aura.weapon_elemental_aura",
                        "category": "weapon_aura",
                        "is_plugin": False,
                    }
        except Exception:
            pass

    # 4. weapon_summon_effect (v23.0.0 Magical Weapon Summon/Dismiss Studio fallback)
    if "weapon_summon_effect" not in found:
        wse_fn = getattr(afe, "weapon_summon_effect", None) if afe is not None else None
        if callable(wse_fn):
            found["weapon_summon_effect"] = {
                "fn": wse_fn,
                "source": "anime_fx_engine.weapon_summon_effect",
                "category": "weapon_summon",
                "is_plugin": False,
            }
        else:
            wsf = _safe_import_weapon_summon_fx()
            wse_fn = getattr(wsf, "weapon_summon_effect", None) if wsf is not None else None
            if callable(wse_fn):
                found["weapon_summon_effect"] = {
                    "fn": wse_fn,
                    "source": "weapon_summon_fx.weapon_summon_effect",
                    "category": "weapon_summon",
                    "is_plugin": False,
                }

    # 5. sakuga_anime_fx (v30.0.0 Sakuga Anime FX Studio fallback)
    for mod_name in ("anime_fx_sakuga", "sakuga_anime_fx"):
        saf = _safe_import_optional(mod_name)
        if saf is None:
            continue
        for fx_name in SAKUGA_ANIME_FX:
            if fx_name in found:
                continue
            fx_fn = getattr(saf, fx_name, None)
            if not callable(fx_fn):
                for reg_attr in ("SAKUGA_FX_REGISTRY", "SAKUGA_ANIME_FX", "SAKUGA_FX", "FX_REGISTRY", "REGISTRY"):
                    reg = getattr(saf, reg_attr, None)
                    if isinstance(reg, dict) and fx_name in reg:
                        val = reg[fx_name]
                        if callable(val):
                            fx_fn = val
                            break
                        if isinstance(val, dict) and callable(val.get("fn")):
                            fx_fn = val["fn"]
                            break
            if callable(fx_fn):
                found[fx_name] = {
                    "fn": fx_fn,
                    "source": f"{mod_name}.{fx_name}",
                    "category": "sakuga_anime_fx",
                    "is_plugin": False,
                }

    # 6. vajra_sky_storm_fx (v70.0.0 Indra Sky-Throw Vajra Lightning Storm FX)
    vsf = _safe_import_optional("vajra_sky_storm_fx")
    if vsf is not None:
        for fn_name in ("render_sky_lightning_deluge_svg", "vajra_sky_storm_frame"):
            if fn_name not in found:
                v_fn = getattr(vsf, fn_name, None)
                if callable(v_fn):
                    found[fn_name] = {
                        "fn": v_fn,
                        "source": f"vajra_sky_storm_fx.{fn_name}",
                        "category": "sky_storm_fx",
                        "is_plugin": False,
                    }

    # 3. svg_vfx_overlay_bridge (82 bridged production VFX tokens)
    bridge = _safe_import("svg_vfx_overlay_bridge")
    if bridge is not None:
        handlers = getattr(bridge, "_BRIDGE_HANDLERS", None)
        if isinstance(handlers, dict):
            for fx_name, fn in handlers.items():
                key = str(fx_name).strip().lower().replace(" ", "_")
                if key and key not in found:
                    found[key] = {
                        "fn": fn if callable(fn) else None,
                        "source": "svg_vfx_overlay_bridge._BRIDGE_HANDLERS",
                        "category": "bridged_vfx",
                        "is_plugin": False,
                    }

    return found


def _normalize_transition_entry(
    key: str,
    raw_val: Any,
    source_label: str,
    pt: Any = None,
) -> Dict[str, Any]:
    """Normalize a built-in transition record from ``page_transitions`` into a uniform dict."""
    svg_fn: Optional[Callable[..., str]] = None
    composite_fn: Optional[Callable[..., Any]] = None
    category = "transition"
    description = ""
    extras: Dict[str, Any] = {}

    if isinstance(raw_val, dict):
        for fn_key in ("svg_fn", "fn", "render_svg", "svg"):
            cand = raw_val.get(fn_key)
            if callable(cand):
                svg_fn = cand
                break
        for comp_key in ("composite_fn", "composite", "pil_fn", "blend_fn"):
            cand = raw_val.get(comp_key)
            if callable(cand):
                composite_fn = cand
                break
        category = str(raw_val.get("category") or "transition")
        description = str(raw_val.get("description") or "")
        for ek, ev in raw_val.items():
            if ek not in ("name", "svg_fn", "composite_fn", "category", "description", "source", "is_plugin"):
                extras[ek] = ev
    elif callable(raw_val):
        svg_fn = raw_val
    elif raw_val is not None:
        cand_svg = getattr(raw_val, "svg_fn", None) or getattr(raw_val, "fn", None)
        cand_comp = getattr(raw_val, "composite_fn", None)
        if callable(cand_svg):
            svg_fn = cand_svg
        if callable(cand_comp):
            composite_fn = cand_comp
        category = str(getattr(raw_val, "category", None) or "transition")
        description = str(getattr(raw_val, "description", None) or "")

    if svg_fn is None and pt is not None:
        cand_attr = getattr(pt, key, None)
        if callable(cand_attr):
            svg_fn = cand_attr

    entry: Dict[str, Any] = {
        **extras,
        "name": key,
        "svg_fn": svg_fn,
        "composite_fn": composite_fn,
        "category": category,
        "description": description,
        "source": source_label,
        "is_plugin": False,
    }
    return entry


def _discover_builtin_transitions() -> Dict[str, Dict[str, Any]]:
    """
    Introspect all built-in page & scene transitions from ``page_transitions``
    (``TRANSITION_REGISTRY`` and ``list_transitions()``).
    Gracefully returns ``{}`` if ``page_transitions`` is not yet merged.
    """
    found: Dict[str, Dict[str, Any]] = {}
    pt = _safe_import_page_transitions()
    if pt is None:
        return found

    def _ingest_transition_source(items: Any, source_label: str) -> None:
        if isinstance(items, dict):
            for t_name, t_val in items.items():
                key = str(t_name).strip().lower().replace(" ", "_")
                if not key or key in found:
                    continue
                found[key] = _normalize_transition_entry(key, t_val, source_label, pt)
        elif isinstance(items, (list, tuple, set)):
            get_fn = getattr(pt, "get_transition", None)
            reg = getattr(pt, "TRANSITION_REGISTRY", None)
            for t_name in items:
                key = str(t_name).strip().lower().replace(" ", "_")
                if not key or key in found:
                    continue
                raw_val: Any = None
                if isinstance(reg, dict) and key in reg:
                    raw_val = reg[key]
                elif callable(get_fn):
                    try:
                        raw_val = get_fn(key)
                    except Exception:
                        raw_val = None
                found[key] = _normalize_transition_entry(key, raw_val, source_label, pt)

    # 1. Primary dict-backed registries (TRANSITION_REGISTRY first for richest metadata)
    for attr_name in ("TRANSITION_REGISTRY", "TRANSITIONS", "PAGE_TRANSITIONS", "REGISTRY"):
        reg = getattr(pt, attr_name, None)
        if isinstance(reg, dict):
            _ingest_transition_source(reg, f"page_transitions.{attr_name}")

    # 2. Functional list helper if exposed
    list_fn = getattr(pt, "list_transitions", None)
    if callable(list_fn):
        try:
            t_items = list_fn()
            if t_items is not None:
                _ingest_transition_source(t_items, "page_transitions.list_transitions")
        except Exception:
            pass

    return found


def _resolve_sfx_callable(sm: Any, key: str) -> Optional[Callable[..., Any]]:
    """Resolve an SFX generator callable from ``sfx_mixer`` by preset name."""
    get_fn = getattr(sm, "get_sfx", None)
    if callable(get_fn):
        try:
            cand = get_fn(key)
            if callable(cand):
                return cand
            if isinstance(cand, dict) and callable(cand.get("fn")):
                return cand["fn"]
        except Exception:
            pass
    for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS", "PRESETS", "REGISTRY"):
        reg = getattr(sm, attr_name, None)
        if isinstance(reg, dict) and key in reg:
            val = reg[key]
            if callable(val):
                return val
            if isinstance(val, dict):
                for fn_k in ("fn", "generator", "synth", "builder"):
                    if callable(val.get(fn_k)):
                        return val[fn_k]
    attr = getattr(sm, key, None)
    return attr if callable(attr) else None


def _discover_builtin_sfx() -> Dict[str, Dict[str, Any]]:
    """
    Introspect all built-in procedural audio SFX presets from ``sfx_mixer``
    (via ``list_sfx()`` and dict registries). Gracefully returns ``{}``
    if ``sfx_mixer`` is not yet merged.
    """
    found: Dict[str, Dict[str, Any]] = {}
    sm = _safe_import_sfx_mixer()
    if sm is None:
        for preset_name in _FALLBACK_V24_SFX_PRESETS:
            found[preset_name] = {
                "fn": None,
                "source": "kit_registry.v24_sfx_fallback",
                "category": "sfx",
                "description": "",
                "is_plugin": False,
            }
        return found

    def _ingest_sfx_source(items: Any, source_label: str) -> None:
        if isinstance(items, dict):
            for s_name, s_val in items.items():
                key = str(s_name).strip().lower().replace(" ", "_")
                if not key or key in found:
                    continue
                fn: Optional[Callable[..., Any]] = None
                cat = "sfx"
                desc = ""
                if callable(s_val):
                    fn = s_val
                elif isinstance(s_val, dict):
                    for fn_k in ("fn", "generator", "synth", "builder"):
                        if callable(s_val.get(fn_k)):
                            fn = s_val[fn_k]
                            break
                    cat = str(s_val.get("category") or "sfx")
                    desc = str(s_val.get("description") or "")
                if fn is None:
                    fn = _resolve_sfx_callable(sm, key)
                found[key] = {
                    "fn": fn,
                    "source": source_label,
                    "category": cat,
                    "description": desc,
                    "is_plugin": False,
                }
        elif isinstance(items, (list, tuple, set)):
            for s_name in items:
                key = str(s_name).strip().lower().replace(" ", "_")
                if not key or key in found:
                    continue
                found[key] = {
                    "fn": _resolve_sfx_callable(sm, key),
                    "source": source_label,
                    "category": "sfx",
                    "description": "",
                    "is_plugin": False,
                }

    # 1. Primary list_sfx() API
    list_fn = getattr(sm, "list_sfx", None)
    if callable(list_fn):
        try:
            s_items = list_fn()
            if s_items is not None:
                _ingest_sfx_source(s_items, "sfx_mixer.list_sfx")
        except Exception:
            pass

    # 2. Dict-backed registries fallback/enrichment
    for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS", "PRESETS", "REGISTRY"):
        reg = getattr(sm, attr_name, None)
        if isinstance(reg, dict):
            _ingest_sfx_source(reg, f"sfx_mixer.{attr_name}")

    # 3. Graceful v24.0.0 fallback so standalone or pre-merge runs still list all 20 presets
    for preset_name in _FALLBACK_V24_SFX_PRESETS:
        if preset_name not in found:
            found[preset_name] = {
                "fn": _resolve_sfx_callable(sm, preset_name) if sm is not None else None,
                "source": "kit_registry.v24_sfx_fallback",
                "category": "sfx",
                "description": "",
                "is_plugin": False,
            }

    return found


def _discover_builtin_war_crowd() -> Dict[str, Dict[str, Any]]:
    """
    Introspect war chariot factions (``ratha_*``) and war army factions
    (``army_*``) from ``war_crowd_engine``. Gracefully returns ``{}``
    if ``war_crowd_engine`` is not yet merged.
    """
    found: Dict[str, Dict[str, Any]] = {}
    wce = _safe_import_war_crowd_engine()
    if wce is None:
        return found

    def _add_entry(raw_key: str, *, prefix: str = "", fn: Any = None, source: str = "war_crowd_engine") -> None:
        clean = str(raw_key).strip().lower().replace("-", "_").replace(" ", "_")
        if not clean:
            return
        if prefix and not clean.startswith(prefix):
            key = f"{prefix}{clean}"
        else:
            key = clean
        if key in found:
            return
        if key.startswith("ratha_"):
            cat = "war_chariot"
        elif key.startswith("army_"):
            cat = "war_army"
        else:
            cat = "war_crowd"
        resolved_fn = fn if callable(fn) else getattr(wce, key, None)
        if not callable(resolved_fn):
            resolved_fn = None
        found[key] = {
            "builder": resolved_fn,
            "source": source,
            "category": cat,
            "is_plugin": False,
        }

    # 1. Explicit combined registries or listers
    for attr_name in ("WAR_CROWD_REGISTRY", "WAR_CROWD", "WAR_ASSETS", "REGISTRY"):
        reg = getattr(wce, attr_name, None)
        if isinstance(reg, dict):
            for k, v in reg.items():
                _add_entry(k, fn=v if callable(v) else None, source=f"war_crowd_engine.{attr_name}")
    for fn_name in ("list_crowd_presets", "list_war_crowd", "list_war_assets"):
        list_fn = getattr(wce, fn_name, None)
        if callable(list_fn):
            try:
                items = list_fn()
                if isinstance(items, dict):
                    for k, v in items.items():
                        _add_entry(k, fn=v if callable(v) else None, source=f"war_crowd_engine.{fn_name}")
                elif isinstance(items, (list, tuple, set)):
                    for k in items:
                        _add_entry(str(k), source=f"war_crowd_engine.{fn_name}")
            except Exception:
                pass

    # 2. Dedicated chariot / ratha registries
    for attr_name in ("RATHA_FACTIONS", "CHARIOT_FACTIONS", "RATHA_REGISTRY", "RATHAS"):
        reg = getattr(wce, attr_name, None)
        if isinstance(reg, dict):
            for k, v in reg.items():
                _add_entry(k, prefix="ratha_", fn=v if callable(v) else None, source=f"war_crowd_engine.{attr_name}")
        elif isinstance(reg, (list, tuple, set)):
            for k in reg:
                _add_entry(str(k), prefix="ratha_", source=f"war_crowd_engine.{attr_name}")
    for fn_name in ("list_rathas", "list_chariots", "list_ratha_factions"):
        list_fn = getattr(wce, fn_name, None)
        if callable(list_fn):
            try:
                for k in (list_fn() or ()):
                    _add_entry(str(k), prefix="ratha_", source=f"war_crowd_engine.{fn_name}")
            except Exception:
                pass

    # 3. Dedicated army registries
    for attr_name in ("ARMY_FACTIONS", "ARMY_REGISTRY", "ARMIES"):
        reg = getattr(wce, attr_name, None)
        if isinstance(reg, dict):
            for k, v in reg.items():
                _add_entry(k, prefix="army_", fn=v if callable(v) else None, source=f"war_crowd_engine.{attr_name}")
        elif isinstance(reg, (list, tuple, set)):
            for k in reg:
                _add_entry(str(k), prefix="army_", source=f"war_crowd_engine.{attr_name}")
    for fn_name in ("list_armies", "list_army_factions"):
        list_fn = getattr(wce, fn_name, None)
        if callable(list_fn):
            try:
                for k in (list_fn() or ()):
                    _add_entry(str(k), prefix="army_", source=f"war_crowd_engine.{fn_name}")
            except Exception:
                pass

    # 4. Shared faction registry (expands each faction into ratha_<f> and army_<f>)
    for attr_name in ("FACTIONS", "WAR_FACTIONS", "FACTION_STYLES", "FACTION_PALETTES", "FACTION_SPECS"):
        factions = getattr(wce, attr_name, None)
        if isinstance(factions, dict):
            keys = list(factions.keys())
        elif isinstance(factions, (list, tuple, set)):
            keys = list(factions)
        else:
            keys = []
        if keys:
            ratha_fn = getattr(wce, "draw_ratha", None) or getattr(wce, "ratha_svg", None) or getattr(wce, "build_ratha", None)
            army_fn = getattr(wce, "draw_army", None) or getattr(wce, "army_svg", None) or getattr(wce, "build_army", None)
            for f_key in keys:
                fk = str(f_key).strip().lower().replace("-", "_").replace(" ", "_")
                if not fk:
                    continue
                if fk.startswith("ratha_") or fk.startswith("army_"):
                    _add_entry(fk, source=f"war_crowd_engine.{attr_name}")
                else:
                    _add_entry(fk, prefix="ratha_", fn=ratha_fn, source=f"war_crowd_engine.{attr_name}")
                    _add_entry(fk, prefix="army_", fn=army_fn, source=f"war_crowd_engine.{attr_name}")
    list_fac = getattr(wce, "list_factions", None)
    if callable(list_fac):
        try:
            for f_key in (list_fac() or ()):
                fk = str(f_key).strip().lower().replace("-", "_").replace(" ", "_")
                if not fk:
                    continue
                if fk.startswith("ratha_") or fk.startswith("army_"):
                    _add_entry(fk, source="war_crowd_engine.list_factions")
                else:
                    _add_entry(fk, prefix="ratha_", source="war_crowd_engine.list_factions")
                    _add_entry(fk, prefix="army_", source="war_crowd_engine.list_factions")
        except Exception:
            pass

    # 5. Direct module-level ratha_* / army_* callables fallback
    if not found:
        for attr_name, attr_val in inspect.getmembers(wce, callable):
            if attr_name.startswith("_"):
                continue
            if attr_name.startswith("ratha_") or attr_name.startswith("army_"):
                _add_entry(attr_name, fn=attr_val, source="war_crowd_engine")

    return found


def _discover_builtin_weapon_summon_styles() -> Dict[str, Dict[str, Any]]:
    """
    Introspect all built-in weapon summon/dismiss styles from
    ``weapon_summon_fx.SUMMON_STYLES``. Gracefully returns ``{}`` if
    ``weapon_summon_fx`` is not yet merged.
    """
    found: Dict[str, Dict[str, Any]] = {}
    wsf = _safe_import_weapon_summon_fx()
    if wsf is None:
        return found

    styles = getattr(wsf, "SUMMON_STYLES", None)
    if isinstance(styles, dict):
        for s_name, s_val in styles.items():
            key = str(s_name).strip().lower().replace(" ", "_")
            if not key or key in found:
                continue
            desc = str(s_val.get("description", "")) if isinstance(s_val, dict) else ""
            found[key] = {
                "spec": s_val,
                "source": "weapon_summon_fx.SUMMON_STYLES",
                "category": "weapon_summon_style",
                "description": desc,
                "is_plugin": False,
            }
    elif isinstance(styles, (list, tuple, set)):
        for s_name in styles:
            key = str(s_name).strip().lower().replace(" ", "_")
            if not key or key in found:
                continue
            found[key] = {
                "spec": key,
                "source": "weapon_summon_fx.SUMMON_STYLES",
                "category": "weapon_summon_style",
                "description": "",
                "is_plugin": False,
            }

    list_fn = getattr(wsf, "list_summon_styles", None)
    if callable(list_fn):
        try:
            for s_name in (list_fn() or ()):
                key = str(s_name).strip().lower().replace(" ", "_")
                if key and key not in found:
                    found[key] = {
                        "spec": key,
                        "source": "weapon_summon_fx.list_summon_styles",
                        "category": "weapon_summon_style",
                        "description": "",
                        "is_plugin": False,
                    }
        except Exception:
            pass

    return found


def _discover_builtin_fist_moves() -> Dict[str, Dict[str, Any]]:
    """
    Introspect all built-in Malla-Yuddha fist-fight moves from
    ``fist_fight_combat.FIST_MOVES``. Gracefully returns ``{}`` if
    ``fist_fight_combat`` is not yet merged.
    """
    found: Dict[str, Dict[str, Any]] = {}
    ffc = _safe_import_fist_fight_combat()
    if ffc is None:
        return found

    moves = getattr(ffc, "FIST_MOVES", None)
    if isinstance(moves, dict):
        for m_name, m_val in moves.items():
            key = str(m_name).strip().lower().replace(" ", "_")
            if not key or key in found:
                continue
            desc = str(m_val.get("description", "")) if isinstance(m_val, dict) else ""
            found[key] = {
                "spec": m_val,
                "source": "fist_fight_combat.FIST_MOVES",
                "category": "fist_move",
                "description": desc,
                "is_plugin": False,
            }
    elif isinstance(moves, (list, tuple, set)):
        for m_name in moves:
            key = str(m_name).strip().lower().replace(" ", "_")
            if not key or key in found:
                continue
            found[key] = {
                "spec": key,
                "source": "fist_fight_combat.FIST_MOVES",
                "category": "fist_move",
                "description": "",
                "is_plugin": False,
            }

    list_fn = getattr(ffc, "list_fist_moves", None)
    if callable(list_fn):
        try:
            for m_name in (list_fn() or ()):
                key = str(m_name).strip().lower().replace(" ", "_")
                if key and key not in found:
                    found[key] = {
                        "spec": key,
                        "source": "fist_fight_combat.list_fist_moves",
                        "category": "fist_move",
                        "description": "",
                        "is_plugin": False,
                    }
        except Exception:
            pass

    return found




def _discover_named_entries(
    module_candidates: Tuple[str, ...],
    attr_candidates: Tuple[str, ...],
    list_fn_candidates: Tuple[str, ...],
    fallback_items: Tuple[str, ...],
    category: str,
    fallback_source: str,
) -> Dict[str, Dict[str, Any]]:
    """
    Generic live-introspection helper for v24.0.0 subsystems.
    Probes candidate modules and registry attributes/list helpers first, then
    fills in any missing canonical entries from ``fallback_items`` so
    ``kit_registry.py`` works both standalone and fully merged.
    """
    found: Dict[str, Dict[str, Any]] = {}

    for mod_name in module_candidates:
        mod = _safe_import_optional(mod_name)
        if mod is None:
            continue
        for attr_name in attr_candidates:
            container = getattr(mod, attr_name, None)
            if isinstance(container, dict):
                for raw_k, raw_v in container.items():
                    key = str(raw_k).strip().lower().replace(" ", "_")
                    if not key or key in found:
                        continue
                    desc = str(raw_v.get("description", "")) if isinstance(raw_v, dict) else ""
                    found[key] = {
                        "spec": raw_v,
                        "source": f"{mod_name}.{attr_name}",
                        "category": category,
                        "description": desc,
                        "is_plugin": False,
                    }
            elif isinstance(container, (list, tuple, set)):
                for raw_k in container:
                    key = str(raw_k).strip().lower().replace(" ", "_")
                    if not key or key in found:
                        continue
                    found[key] = {
                        "spec": key,
                        "source": f"{mod_name}.{attr_name}",
                        "category": category,
                        "description": "",
                        "is_plugin": False,
                    }
        for fn_name in list_fn_candidates:
            list_fn = getattr(mod, fn_name, None)
            if callable(list_fn):
                try:
                    for raw_k in (list_fn() or ()):
                        key = str(raw_k).strip().lower().replace(" ", "_")
                        if key and key not in found:
                            found[key] = {
                                "spec": key,
                                "source": f"{mod_name}.{fn_name}",
                                "category": category,
                                "description": "",
                                "is_plugin": False,
                            }
                except Exception:
                    pass

    for item in fallback_items:
        key = str(item).strip().lower().replace(" ", "_")
        if key and key not in found:
            found[key] = {
                "spec": key,
                "source": fallback_source,
                "category": category,
                "description": "",
                "is_plugin": False,
            }

    return found


def _discover_builtin_selective_arm_moves() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 selective multi-arm combat & interaction modes (7 modes)."""
    return _discover_named_entries(
        module_candidates=("multi_arm_combat", "selective_multi_arm"),
        attr_candidates=("SELECTIVE_ARM_MOVES", "SELECTIVE_ARM_MODES"),
        list_fn_candidates=("list_selective_arm_moves",),
        fallback_items=SELECTIVE_ARM_MOVES,
        category="selective_arm_move",
        fallback_source="kit_registry.SELECTIVE_ARM_MOVES",
    )


def _discover_builtin_emotions() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 smooth emotion-to-emotion morph presets (10 emotions)."""
    return _discover_named_entries(
        module_candidates=("emotion_morph",),
        attr_candidates=("EMOTIONS", "EMOTION_PRESETS"),
        list_fn_candidates=("list_emotions",),
        fallback_items=EMOTIONS,
        category="emotion_morph",
        fallback_source="kit_registry.EMOTIONS",
    )


def _discover_builtin_kick_moves() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 celestial leg kick combat moves (5 moves)."""
    return _discover_named_entries(
        module_candidates=("leg_combat_kicks",),
        attr_candidates=("KICK_MOVES",),
        list_fn_candidates=("list_kick_moves",),
        fallback_items=KICK_MOVES,
        category="kick_move",
        fallback_source="kit_registry.KICK_MOVES",
    )


def _discover_builtin_hit_reactions() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 hit-reaction animations (4 reactions)."""
    return _discover_named_entries(
        module_candidates=("hit_reaction_defeat", "hit_reaction_combat", "combat_motion"),
        attr_candidates=("HIT_REACTIONS",),
        list_fn_candidates=("list_hit_reactions",),
        fallback_items=HIT_REACTIONS,
        category="hit_reaction",
        fallback_source="kit_registry.HIT_REACTIONS",
    )


def _discover_builtin_defeat_animations() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 defeat animations (3 animations)."""
    return _discover_named_entries(
        module_candidates=("hit_reaction_defeat", "defeat_animations", "combat_motion"),
        attr_candidates=("DEFEAT_ANIMATIONS",),
        list_fn_candidates=("list_defeat_animations",),
        fallback_items=DEFEAT_ANIMATIONS,
        category="defeat_animation",
        fallback_source="kit_registry.DEFEAT_ANIMATIONS",
    )


def _discover_builtin_hit_and_defeat() -> Dict[str, Dict[str, Any]]:
    """Combine v24.0.0 HIT_REACTIONS (4) + DEFEAT_ANIMATIONS (3) = 7 entries."""
    combined = _discover_builtin_hit_reactions()
    for k, v in _discover_builtin_defeat_animations().items():
        if k not in combined:
            combined[k] = v
    return combined


def _discover_builtin_headwear_props() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 falling headwear / crown props (5 props)."""
    return _discover_named_entries(
        module_candidates=("weapon_break_fx", "falling_props_fx", "weapon_break_and_drops"),
        attr_candidates=("HEADWEAR_PROPS", "FALLING_HEADWEAR"),
        list_fn_candidates=("list_headwear_props",),
        fallback_items=HEADWEAR_PROPS,
        category="headwear_prop",
        fallback_source="kit_registry.HEADWEAR_PROPS",
    )


def _discover_builtin_breakable_weapons() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 shatterable / breakable weapon presets (7 weapons)."""
    return _discover_named_entries(
        module_candidates=("weapon_break_fx", "weapon_break_and_drops"),
        attr_candidates=("BREAKABLE_WEAPONS",),
        list_fn_candidates=("list_breakable_weapons",),
        fallback_items=BREAKABLE_WEAPONS,
        category="breakable_weapon",
        fallback_source="kit_registry.BREAKABLE_WEAPONS",
    )


def _discover_builtin_falling_props_and_weapon_breaks() -> Dict[str, Dict[str, Any]]:
    """Combine v24.0.0 HEADWEAR_PROPS (5) + BREAKABLE_WEAPONS (7) = 12 entries."""
    combined = _discover_builtin_headwear_props()
    for k, v in _discover_builtin_breakable_weapons().items():
        if k not in combined:
            combined[k] = v
    return combined


def _discover_builtin_arrow_multiply_styles() -> Dict[str, Dict[str, Any]]:
    """Introspect v24.0.0 multiplying arrow volley styles (5 styles)."""
    return _discover_named_entries(
        module_candidates=("arrow_multiply_fx",),
        attr_candidates=("ARROW_MULTIPLY_STYLES", "MULTIPLY_STYLES", "STYLES"),
        list_fn_candidates=("list_arrow_multiply_styles",),
        fallback_items=ARROW_MULTIPLY_STYLES,
        category="arrow_multiply_style",
        fallback_source="kit_registry.ARROW_MULTIPLY_STYLES",
    )


def _discover_builtin_celestial_flight_modes() -> Dict[str, Dict[str, Any]]:
    """Introspect v25.0.0 3-view celestial flight modes (5 modes)."""
    return _discover_named_entries(
        module_candidates=("celestial_flight",),
        attr_candidates=("FLIGHT_MODES", "CELESTIAL_FLIGHT_MODES"),
        list_fn_candidates=("list_flight_modes", "list_celestial_flight_modes"),
        fallback_items=CELESTIAL_FLIGHT_MODES,
        category="celestial_flight_mode",
        fallback_source="kit_registry.CELESTIAL_FLIGHT_MODES",
    )


def _discover_builtin_trident_360_moves() -> Dict[str, Dict[str, Any]]:
    """Introspect v25.0.0 3-view 360-degree trident combat moves (4 moves)."""
    return _discover_named_entries(
        module_candidates=("trident_360_combat",),
        attr_candidates=("TRIDENT_360_MOVES", "MOVES"),
        list_fn_candidates=("list_trident_360_moves",),
        fallback_items=TRIDENT_360_MOVES,
        category="trident_360_move",
        fallback_source="kit_registry.TRIDENT_360_MOVES",
    )


def _discover_supported_views() -> Dict[str, Dict[str, Any]]:
    """Return canonical v25.0.0 3-view parity camera views (front, 3/4, side)."""
    return {
        v: {
            "source": "kit_registry.SUPPORTED_VIEWS",
            "category": "camera_view",
            "description": f"Canonical {v} camera angle with full v25.0.0 multi-view parity.",
            "is_plugin": False,
        }
        for v in SUPPORTED_VIEWS
    }


def _discover_builtin_kinematic_motion_core() -> Dict[str, Dict[str, Any]]:
    """Introspect v26.0.0 `kinematic_motion_core` primitives (6 cinema-grade primitives)."""
    found: Dict[str, Dict[str, Any]] = {}
    kmc = _safe_import_optional("kinematic_motion_core")
    if kmc is not None:
        # Check exported primitive list/dict if provided, plus canonical 6 functions
        candidate_names: List[str] = list(KINEMATIC_MOTION_PRIMITIVES)
        for attr in ("KINEMATIC_MOTION_PRIMITIVES", "KINEMATIC_PRIMITIVES", "PRIMITIVES", "__all__"):
            val = getattr(kmc, attr, None)
            if isinstance(val, (list, tuple, set, dict)):
                for item in (val.keys() if isinstance(val, dict) else val):
                    s = str(item).strip()
                    if s in KINEMATIC_MOTION_PRIMITIVES and s not in candidate_names:
                        candidate_names.append(s)
        for name in candidate_names:
            fn = getattr(kmc, name, None)
            if callable(fn):
                found[name] = {
                    "callable": fn,
                    "source": f"kinematic_motion_core.{name}",
                    "category": "kinematic_motion_primitive",
                    "description": (inspect.getdoc(fn) or "").splitlines()[0] if inspect.getdoc(fn) else "",
                    "is_plugin": False,
                }
    # Graceful fallback so all 6 canonical primitives are always discoverable
    for name in KINEMATIC_MOTION_PRIMITIVES:
        if name not in found:
            found[name] = {
                "source": "kit_registry.KINEMATIC_MOTION_PRIMITIVES",
                "category": "kinematic_motion_primitive",
                "description": f"v26.0.0 cinema-grade kinematic primitive `{name}`.",
                "is_plugin": False,
            }
    return found


def _discover_builtin_pose_blender() -> Dict[str, Dict[str, Any]]:
    """Introspect v27.0.0 `pose_blender.BLEND_EASINGS` (5 fluid pose-blend easing curves)."""
    found: Dict[str, Dict[str, Any]] = {}
    pb = _safe_import_optional("pose_blender")
    if pb is not None:
        easings_attr = getattr(pb, "BLEND_EASINGS", None)
        if isinstance(easings_attr, dict):
            for k, fn in easings_attr.items():
                name = str(k).strip()
                if not name:
                    continue
                doc_line = (inspect.getdoc(fn) or "").splitlines()[0] if callable(fn) and inspect.getdoc(fn) else ""
                found[name] = {
                    "callable": fn if callable(fn) else None,
                    "source": f"pose_blender.BLEND_EASINGS[{name!r}]",
                    "category": "pose_blend_easing",
                    "description": doc_line or f"v27.0.0 fluid pose-blend easing curve `{name}`.",
                    "is_plugin": False,
                }
        elif isinstance(easings_attr, (list, tuple, set)):
            for item in easings_attr:
                name = str(item).strip()
                if not name:
                    continue
                found[name] = {
                    "source": "pose_blender.BLEND_EASINGS",
                    "category": "pose_blend_easing",
                    "description": f"v27.0.0 fluid pose-blend easing curve `{name}`.",
                    "is_plugin": False,
                }
    # Graceful fallback so all 5 canonical BLEND_EASINGS are always discoverable
    for name in BLEND_EASINGS:
        if name not in found:
            found[name] = {
                "source": "kit_registry.BLEND_EASINGS",
                "category": "pose_blend_easing",
                "description": f"v27.0.0 fluid pose-blend easing curve `{name}`.",
                "is_plugin": False,
            }
    return found


def _discover_builtin_living_idle_modes() -> Dict[str, Dict[str, Any]]:
    """Introspect v28.0.0 `living_idle_engine` idle modes (5 canonical living idle modes)."""
    found: Dict[str, Dict[str, Any]] = {}
    lie = _safe_import_optional("living_idle_engine")
    if lie is not None:
        for attr_name in ("LIVING_IDLE_MODES", "IDLE_MODES"):
            modes_attr = getattr(lie, attr_name, None)
            if isinstance(modes_attr, dict) and modes_attr:
                for k, v in modes_attr.items():
                    name = str(k).strip()
                    if not name:
                        continue
                    doc_line = (
                        (inspect.getdoc(v) or "").splitlines()[0]
                        if callable(v) and inspect.getdoc(v)
                        else (str(v.get("description", "")) if isinstance(v, dict) else "")
                    )
                    found[name] = {
                        "source": f"living_idle_engine.{attr_name}[{name!r}]",
                        "category": "living_idle_mode",
                        "description": doc_line or f"v28.0.0 living idle animation mode `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    return found
            elif isinstance(modes_attr, (list, tuple, set)) and modes_attr:
                for item in modes_attr:
                    name = str(item).strip()
                    if not name:
                        continue
                    found[name] = {
                        "source": f"living_idle_engine.{attr_name}",
                        "category": "living_idle_mode",
                        "description": f"v28.0.0 living idle animation mode `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    return found
    # Graceful fallback when living_idle_engine is absent
    for name in LIVING_IDLE_MODES:
        found[name] = {
            "source": "kit_registry.LIVING_IDLE_MODES",
            "category": "living_idle_mode",
            "description": f"v28.0.0 living idle animation mode `{name}`.",
            "is_plugin": False,
        }
    return found


def _discover_builtin_sacred_mudras() -> Dict[str, Dict[str, Any]]:
    """Introspect v28.0.0 `living_idle_engine` sacred mudras (6 canonical hand mudras)."""
    found: Dict[str, Dict[str, Any]] = {}
    lie = _safe_import_optional("living_idle_engine")
    if lie is not None:
        for attr_name in ("SACRED_MUDRAS", "MUDRAS"):
            mudras_attr = getattr(lie, attr_name, None)
            if isinstance(mudras_attr, dict) and mudras_attr:
                for k, v in mudras_attr.items():
                    name = str(k).strip()
                    if not name:
                        continue
                    doc_line = (
                        (inspect.getdoc(v) or "").splitlines()[0]
                        if callable(v) and inspect.getdoc(v)
                        else (str(v.get("description", "")) if isinstance(v, dict) else "")
                    )
                    found[name] = {
                        "source": f"living_idle_engine.{attr_name}[{name!r}]",
                        "category": "sacred_mudra",
                        "description": doc_line or f"v28.0.0 sacred iconographic hand mudra `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    return found
            elif isinstance(mudras_attr, (list, tuple, set)) and mudras_attr:
                for item in mudras_attr:
                    name = str(item).strip()
                    if not name:
                        continue
                    found[name] = {
                        "source": f"living_idle_engine.{attr_name}",
                        "category": "sacred_mudra",
                        "description": f"v28.0.0 sacred iconographic hand mudra `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    return found
    # Graceful fallback when living_idle_engine is absent
    for name in SACRED_MUDRAS:
        found[name] = {
            "source": "kit_registry.SACRED_MUDRAS",
            "category": "sacred_mudra",
            "description": f"v28.0.0 sacred iconographic hand mudra `{name}`.",
            "is_plugin": False,
        }
    return found


def _discover_builtin_sakuga_anime_fx() -> Dict[str, Dict[str, Any]]:
    """Introspect v30.0.0 `anime_fx_sakuga` / `sakuga_anime_fx` presets (5 canonical sakuga anime FX)."""
    found: Dict[str, Dict[str, Any]] = {}
    for mod_name in ("anime_fx_sakuga", "sakuga_anime_fx", "anime_fx_engine"):
        saf = _safe_import_optional(mod_name)
        if saf is None:
            continue
        if mod_name != "anime_fx_engine":
            for attr_name in ("SAKUGA_FX_REGISTRY", "SAKUGA_ANIME_FX", "SAKUGA_FX", "FX_REGISTRY", "REGISTRY"):
                fx_attr = getattr(saf, attr_name, None)
                if isinstance(fx_attr, dict) and fx_attr:
                    for k, v in fx_attr.items():
                        name = str(k).strip()
                        if not name or name in found:
                            continue
                        fn = v if callable(v) else (v.get("fn") if isinstance(v, dict) and callable(v.get("fn")) else getattr(saf, name, None))
                        doc_line = (
                            (inspect.getdoc(fn) or "").splitlines()[0]
                            if callable(fn) and inspect.getdoc(fn)
                            else (str(v.get("description", "")) if isinstance(v, dict) else "")
                        )
                        found[name] = {
                            "source": f"{mod_name}.{attr_name}[{name!r}]",
                            "category": "sakuga_anime_fx",
                            "description": doc_line or f"v30.0.0 sakuga anime FX preset `{name}`.",
                            "is_plugin": False,
                        }
                    if found:
                        break
                elif isinstance(fx_attr, (list, tuple, set)) and fx_attr:
                    for item in fx_attr:
                        name = str(item).strip()
                        if not name or name in found:
                            continue
                        fn = getattr(saf, name, None)
                        doc_line = (
                            (inspect.getdoc(fn) or "").splitlines()[0]
                            if callable(fn) and inspect.getdoc(fn)
                            else ""
                        )
                        found[name] = {
                            "source": f"{mod_name}.{attr_name}",
                            "category": "sakuga_anime_fx",
                            "description": doc_line or f"v30.0.0 sakuga anime FX preset `{name}`.",
                            "is_plugin": False,
                        }
                    if found:
                        break
        # Resolve direct callables for canonical v30.0.0 presets
        for name in SAKUGA_ANIME_FX:
            if name not in found:
                fn = getattr(saf, name, None)
                if callable(fn):
                    doc_line = (inspect.getdoc(fn) or "").splitlines()[0] if inspect.getdoc(fn) else ""
                    found[name] = {
                        "source": f"{mod_name}.{name}",
                        "category": "sakuga_anime_fx",
                        "description": doc_line or f"v30.0.0 sakuga anime FX preset `{name}`.",
                        "is_plugin": False,
                    }
        if all(name in found for name in SAKUGA_ANIME_FX):
            break
    # Graceful fallback ensuring all 5 canonical v30.0.0 Sakuga Anime FX presets are always registered
    for name in SAKUGA_ANIME_FX:
        if name not in found:
            found[name] = {
                "source": "kit_registry.SAKUGA_ANIME_FX",
                "category": "sakuga_anime_fx",
                "description": f"v30.0.0 sakuga anime FX preset `{name}`.",
                "is_plugin": False,
            }
    return found


def _discover_builtin_front_weapon_fx() -> Dict[str, Dict[str, Any]]:
    """Lazily introspect v37.0.0 ``front_weapon_fx`` presets (4 canonical front-view weapon FX)."""
    found: Dict[str, Dict[str, Any]] = {}
    fw = _safe_import_optional("front_weapon_fx")
    if fw is not None:
        for attr_name in ("FRONT_WEAPON_FX", "FRONT_FX", "FX_REGISTRY", "REGISTRY"):
            fx_attr = getattr(fw, attr_name, None)
            if isinstance(fx_attr, dict) and fx_attr:
                for k, v in fx_attr.items():
                    name = str(k).strip()
                    if not name or name in found:
                        continue
                    fn = (
                        v
                        if callable(v)
                        else (v.get("fn") if isinstance(v, dict) and callable(v.get("fn")) else getattr(fw, name, None))
                    )
                    doc_line = (
                        (inspect.getdoc(fn) or "").splitlines()[0]
                        if callable(fn) and inspect.getdoc(fn)
                        else (str(v.get("description", "")) if isinstance(v, dict) else "")
                    )
                    found[name] = {
                        "source": f"front_weapon_fx.{attr_name}[{name!r}]",
                        "category": "front_weapon_fx",
                        "description": doc_line or f"v37.0.0 front-view weapon FX preset `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    break
            elif isinstance(fx_attr, (list, tuple, set)) and fx_attr:
                for item in fx_attr:
                    name = str(item).strip()
                    if not name or name in found:
                        continue
                    fn = getattr(fw, name, None)
                    doc_line = (
                        (inspect.getdoc(fn) or "").splitlines()[0]
                        if callable(fn) and inspect.getdoc(fn)
                        else ""
                    )
                    found[name] = {
                        "source": f"front_weapon_fx.{attr_name}",
                        "category": "front_weapon_fx",
                        "description": doc_line or f"v37.0.0 front-view weapon FX preset `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    break
        for name in FRONT_WEAPON_FX:
            if name not in found:
                fn = getattr(fw, name, None)
                if callable(fn):
                    doc_line = (inspect.getdoc(fn) or "").splitlines()[0] if inspect.getdoc(fn) else ""
                    found[name] = {
                        "source": f"front_weapon_fx.{name}",
                        "category": "front_weapon_fx",
                        "description": doc_line or f"v37.0.0 front-view weapon FX preset `{name}`.",
                        "is_plugin": False,
                    }
    # Graceful fallback ensuring all 4 canonical v37.0.0 front weapon FX are always registered
    for name in FRONT_WEAPON_FX:
        if name not in found:
            found[name] = {
                "source": "kit_registry.FRONT_WEAPON_FX",
                "category": "front_weapon_fx",
                "description": f"v37.0.0 front-view weapon FX preset `{name}`.",
                "is_plugin": False,
            }
    return found


def _discover_builtin_weapon_choreographies() -> Dict[str, Dict[str, Any]]:
    """Lazily introspect v37.0.0 ``weapon_choreography_v37`` moves (5 canonical showpiece choreographies)."""
    found: Dict[str, Dict[str, Any]] = {}
    wc = _safe_import_optional("weapon_choreography_v37")
    if wc is not None:
        for attr_name in ("WEAPON_CHOREOGRAPHIES", "CHOREOGRAPHIES", "MOVES", "REGISTRY"):
            mv_attr = getattr(wc, attr_name, None)
            if isinstance(mv_attr, dict) and mv_attr:
                for k, v in mv_attr.items():
                    name = str(k).strip()
                    if not name or name in found:
                        continue
                    fn = (
                        v
                        if callable(v)
                        else (v.get("fn") if isinstance(v, dict) and callable(v.get("fn")) else getattr(wc, name, None))
                    )
                    doc_line = (
                        (inspect.getdoc(fn) or "").splitlines()[0]
                        if callable(fn) and inspect.getdoc(fn)
                        else (str(v.get("description", "")) if isinstance(v, dict) else "")
                    )
                    found[name] = {
                        "source": f"weapon_choreography_v37.{attr_name}[{name!r}]",
                        "category": "weapon_choreography",
                        "description": doc_line or f"v37.0.0 two-handed weapon choreography `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    break
            elif isinstance(mv_attr, (list, tuple, set)) and mv_attr:
                for item in mv_attr:
                    name = str(item).strip()
                    if not name or name in found:
                        continue
                    fn = getattr(wc, name, None)
                    doc_line = (
                        (inspect.getdoc(fn) or "").splitlines()[0]
                        if callable(fn) and inspect.getdoc(fn)
                        else ""
                    )
                    found[name] = {
                        "source": f"weapon_choreography_v37.{attr_name}",
                        "category": "weapon_choreography",
                        "description": doc_line or f"v37.0.0 two-handed weapon choreography `{name}`.",
                        "is_plugin": False,
                    }
                if found:
                    break
        for name in WEAPON_CHOREOGRAPHIES:
            if name not in found:
                fn = getattr(wc, name, None)
                if callable(fn):
                    doc_line = (inspect.getdoc(fn) or "").splitlines()[0] if inspect.getdoc(fn) else ""
                    found[name] = {
                        "source": f"weapon_choreography_v37.{name}",
                        "category": "weapon_choreography",
                        "description": doc_line or f"v37.0.0 two-handed weapon choreography `{name}`.",
                        "is_plugin": False,
                    }
    # Graceful fallback ensuring all 5 canonical v37.0.0 weapon choreographies are always registered
    for name in WEAPON_CHOREOGRAPHIES:
        if name not in found:
            found[name] = {
                "source": "kit_registry.WEAPON_CHOREOGRAPHIES",
                "category": "weapon_choreography",
                "description": f"v37.0.0 two-handed weapon choreography `{name}`.",
                "is_plugin": False,
            }
    return found


def _discover_builtin_martial_movesets() -> Dict[str, Dict[str, Any]]:
    """Introspect authentic Indian martial arts movesets from ``shastra_vidya_martial_arts``."""
    return _discover_named_entries(
        module_candidates=("shastra_vidya_martial_arts",),
        attr_candidates=("MARTIAL_MOVESETS", "MOVESETS"),
        list_fn_candidates=("list_martial_movesets",),
        fallback_items=MARTIAL_MOVESETS,
        category="martial_moveset",
        fallback_source="kit_registry.MARTIAL_MOVESETS",
    )


def _discover_builtin_eye_acting_presets() -> Dict[str, Dict[str, Any]]:
    """Introspect cinematic eye-acting presets from ``anime_eye_acting_cinema``."""
    return _discover_named_entries(
        module_candidates=("anime_eye_acting_cinema",),
        attr_candidates=("EYE_ACTING_PRESETS",),
        list_fn_candidates=("list_eye_acting_presets",),
        fallback_items=EYE_ACTING_PRESETS,
        category="eye_acting_preset",
        fallback_source="kit_registry.EYE_ACTING_PRESETS",
    )


def _discover_builtin_hand_acting_presets() -> Dict[str, Dict[str, Any]]:
    """Introspect expressive hand-acting presets from ``anime_hand_acting_cinema``."""
    return _discover_named_entries(
        module_candidates=("anime_hand_acting_cinema",),
        attr_candidates=("HAND_ACTING_PRESETS",),
        list_fn_candidates=("list_hand_acting_presets",),
        fallback_items=HAND_ACTING_PRESETS,
        category="hand_acting_preset",
        fallback_source="kit_registry.HAND_ACTING_PRESETS",
    )


def _discover_builtin_foreground_framing_presets() -> Dict[str, Dict[str, Any]]:
    """Introspect foreground silhouette framing presets from ``anime_foreground_depth_framing``."""
    return _discover_named_entries(
        module_candidates=("anime_foreground_depth_framing",),
        attr_candidates=("FOREGROUND_FRAMING_PRESETS",),
        list_fn_candidates=("list_foreground_framing_presets",),
        fallback_items=FOREGROUND_FRAMING_PRESETS,
        category="foreground_framing_preset",
        fallback_source="kit_registry.FOREGROUND_FRAMING_PRESETS",
    )


def _discover_builtin_water_surface_presets() -> Dict[str, Dict[str, Any]]:
    """Introspect sacred river & reflection presets from ``anime_water_reflection_physics``."""
    return _discover_named_entries(
        module_candidates=("anime_water_reflection_physics",),
        attr_candidates=("WATER_SURFACE_PRESETS",),
        list_fn_candidates=("list_water_surface_presets",),
        fallback_items=WATER_SURFACE_PRESETS,
        category="water_surface_preset",
        fallback_source="kit_registry.WATER_SURFACE_PRESETS",
    )


def _discover_indexed_core_modules() -> Dict[str, Dict[str, Any]]:
    """Return metadata for all core kit modules indexed in ``CANONICAL_MAP``."""
    found: Dict[str, Dict[str, Any]] = {}
    for mod_name, meta in _MODULE_CANONICAL_INDEX.items():
        found[mod_name] = {
            "source": f"CANONICAL_MAP[{meta['cluster']!r}]",
            "category": meta["cluster"],
            "canonical_status": meta["status"],
            "canonical_module": meta["canonical_module"],
            "description": meta["when_to_use"],
            "is_plugin": False,
        }
    return found


def _dict_keys_from_module(mod_name: str, attr_name: str) -> List[str]:
    mod = _safe_import(mod_name)
    if mod is None:
        return []
    val = getattr(mod, attr_name, None)
    if isinstance(val, dict):
        return [str(k) for k in val.keys()]
    if isinstance(val, (list, tuple, set)):
        return [str(k) for k in val]
    return []


# ---------------------------------------------------------------------------
# 1. Live Auto-Discovery API
# ---------------------------------------------------------------------------
def discover_kit_modules(kit_dir: Optional[str] = None) -> List[str]:
    """Return a sorted list of all Python module names in the animation kit directory."""
    dirs_to_scan: List[Path] = []
    if kit_dir:
        dirs_to_scan.append(Path(kit_dir))
    else:
        own_dir = Path(__file__).resolve().parent
        dirs_to_scan.append(own_dir)
        # If loaded from a sidecar/patch directory, also inspect the imported kit root
        for anchor_name in ("scene_composer", "myth_gods", "myth_arch_kit"):
            anchor = _safe_import(anchor_name)
            anchor_file = getattr(anchor, "__file__", None) if anchor is not None else None
            if anchor_file:
                anchor_dir = Path(anchor_file).resolve().parent
                if anchor_dir not in dirs_to_scan:
                    dirs_to_scan.append(anchor_dir)
                break

    mods = set()
    for base in dirs_to_scan:
        if not base.is_dir():
            continue
        for entry in base.iterdir():
            if entry.is_file() and entry.suffix == ".py" and not entry.name.startswith("_"):
                mods.add(entry.stem)
    return sorted(mods)


def list_fx_themes() -> List[str]:
    """
    Return a sorted list of Universal FX Theme identifiers from
    ``universal_fx_binder.ENTITY_FX_THEMES`` (gracefully returns ``[]``
    if ``universal_fx_binder`` is not yet merged).
    """
    ufb = _safe_import_universal_fx_binder()
    if ufb is None:
        return []
    themes = getattr(ufb, "ENTITY_FX_THEMES", None)
    if isinstance(themes, dict):
        return sorted(str(k) for k in themes.keys())
    if isinstance(themes, (list, tuple, set)):
        return sorted(str(k) for k in themes)
    return []


def attach_fx(*args: Any, **kwargs: Any) -> Any:
    """
    Convenience re-export of ``universal_fx_binder.attach_fx``.
    Attaches a crayon/anime FX layer or Universal FX Theme to any SVG entity.
    """
    ufb = _safe_import_universal_fx_binder()
    fn = getattr(ufb, "attach_fx", None) if ufb is not None else None
    if callable(fn):
        return fn(*args, **kwargs)
    raise ImportError(
        "universal_fx_binder.attach_fx is unavailable "
        "(module 'universal_fx_binder' is not yet merged or not on sys.path)."
    )


def attach_fx_stack(*args: Any, **kwargs: Any) -> Any:
    """
    Convenience re-export of ``universal_fx_binder.attach_fx_stack``.
    Attaches a stacked sequence of crayon/anime FX layers to any SVG entity.
    """
    ufb = _safe_import_universal_fx_binder()
    fn = getattr(ufb, "attach_fx_stack", None) if ufb is not None else None
    if callable(fn):
        return fn(*args, **kwargs)
    raise ImportError(
        "universal_fx_binder.attach_fx_stack is unavailable "
        "(module 'universal_fx_binder' is not yet merged or not on sys.path)."
    )


def list_weapon_summon_styles() -> List[str]:
    """
    Return a sorted list of Weapon Summon/Dismiss Style identifiers from
    ``weapon_summon_fx.SUMMON_STYLES`` (gracefully returns ``[]`` if unavailable).
    """
    return sorted(_discover_builtin_weapon_summon_styles().keys())


def list_fist_moves() -> List[str]:
    """
    Return a sorted list of Malla-Yuddha Fist-Fight Move identifiers from
    ``fist_fight_combat.FIST_MOVES`` (gracefully returns ``[]`` if unavailable).
    """
    return sorted(_discover_builtin_fist_moves().keys())

def list_selective_arm_moves() -> List[str]:
    """Return a sorted list of v24.0.0 Selective Multi-Arm Mode identifiers (7 modes)."""
    return sorted(_discover_builtin_selective_arm_moves().keys())


def list_emotions() -> List[str]:
    """Return a sorted list of v24.0.0 Emotion Morph Preset identifiers (10 emotions)."""
    return sorted(_discover_builtin_emotions().keys())


def list_kick_moves() -> List[str]:
    """Return a sorted list of v24.0.0 Celestial Leg Kick Move identifiers (5 moves)."""
    return sorted(_discover_builtin_kick_moves().keys())


def list_hit_reactions() -> List[str]:
    """Return a sorted list of v24.0.0 Hit-Reaction Animation identifiers (4 reactions)."""
    return sorted(_discover_builtin_hit_reactions().keys())


def list_defeat_animations() -> List[str]:
    """Return a sorted list of v24.0.0 Defeat Animation identifiers (3 animations)."""
    return sorted(_discover_builtin_defeat_animations().keys())


def list_hit_and_defeat_animations() -> List[str]:
    """Return a sorted list of combined v24.0.0 Hit-Reaction + Defeat identifiers (7 total)."""
    return sorted(_discover_builtin_hit_and_defeat().keys())


def list_headwear_props() -> List[str]:
    """Return a sorted list of v24.0.0 Falling Headwear Prop identifiers (5 props)."""
    return sorted(_discover_builtin_headwear_props().keys())


def list_breakable_weapons() -> List[str]:
    """Return a sorted list of v24.0.0 Breakable/Shatterable Weapon identifiers (7 weapons)."""
    return sorted(_discover_builtin_breakable_weapons().keys())


def list_falling_props_and_weapon_breaks() -> List[str]:
    """Return a sorted list of combined v24.0.0 Falling Props + Breakable Weapons (12 total)."""
    return sorted(_discover_builtin_falling_props_and_weapon_breaks().keys())


def list_arrow_multiply_styles() -> List[str]:
    """Return a sorted list of v24.0.0 Multiplying Arrow Volley Style identifiers (5 styles)."""
    return sorted(_discover_builtin_arrow_multiply_styles().keys())


def list_celestial_flight_modes() -> List[str]:
    """Return a sorted list of v25.0.0 Celestial Flight Mode identifiers (5 modes)."""
    return sorted(_discover_builtin_celestial_flight_modes().keys())


def list_trident_360_moves() -> List[str]:
    """Return a sorted list of v25.0.0 360-degree Trident Combat Move identifiers (4 moves)."""
    return sorted(_discover_builtin_trident_360_moves().keys())


def list_supported_views() -> List[str]:
    """Return the canonical v25.0.0 multi-view camera angles (front, 3/4, side)."""
    return list(SUPPORTED_VIEWS)


def list_kinematic_motion_core() -> List[str]:
    """Return a sorted list of v26.0.0 Kinematic Motion Core primitive identifiers (6 primitives)."""
    return sorted(_discover_builtin_kinematic_motion_core().keys())


list_kinematic_primitives = list_kinematic_motion_core


def list_pose_blender() -> List[str]:
    """Return a sorted list of v27.0.0 Pose Blender easing curves (`BLEND_EASINGS`)."""
    return sorted(_discover_builtin_pose_blender().keys())


list_blend_easings = list_pose_blender


def list_living_idle_modes() -> List[str]:
    """Return a sorted list of v28.0.0 Living Idle animation modes (5 modes)."""
    return sorted(_discover_builtin_living_idle_modes().keys())


def list_sacred_mudras() -> List[str]:
    """Return a sorted list of v28.0.0 Sacred Hand Mudras (6 mudras)."""
    return sorted(_discover_builtin_sacred_mudras().keys())


def list_sakuga_anime_fx() -> List[str]:
    """Return a sorted list of v30.0.0 Sakuga Anime FX presets (5 presets)."""
    return sorted(_discover_builtin_sakuga_anime_fx().keys())

def list_front_weapon_fx() -> List[str]:
    """Return a sorted list of v37.0.0 Front-View Weapon FX presets (4 presets)."""
    return sorted(_discover_builtin_front_weapon_fx().keys())


def list_weapon_choreographies() -> List[str]:
    """Return a sorted list of v37.0.0 Two-Handed & Showpiece Weapon Choreographies (5 moves)."""
    return sorted(_discover_builtin_weapon_choreographies().keys())


def _safe_import_weapon_families() -> Any:
    """Lazily import ``weapon_families`` only when weapon-family APIs are accessed."""
    return _safe_import_optional("weapon_families")


def list_weapon_families() -> Dict[str, Dict[str, Any]]:
    """Lazy re-export of ``weapon_families.list_weapon_families()``."""
    wf = _safe_import_weapon_families()
    fn = getattr(wf, "list_weapon_families", None) if wf is not None else None
    if callable(fn):
        return fn()
    raise ImportError("weapon_families.list_weapon_families is unavailable.")


def render_weapon_family_fx(*args: Any, **kwargs: Any) -> str:
    """Lazy re-export of ``weapon_families.render_weapon_family_fx(...)``."""
    wf = _safe_import_weapon_families()
    fn = getattr(wf, "render_weapon_family_fx", None) if wf is not None else None
    if callable(fn):
        return fn(*args, **kwargs)
    raise ImportError("weapon_families.render_weapon_family_fx is unavailable.")


def list_martial_movesets() -> List[str]:
    """Return sorted authentic Indian martial arts movesets from ``shastra_vidya_martial_arts``."""
    return sorted(_discover_builtin_martial_movesets().keys())


def list_eye_acting_presets() -> List[str]:
    """Return sorted cinematic eye-acting presets from ``anime_eye_acting_cinema``."""
    return sorted(_discover_builtin_eye_acting_presets().keys())


def list_hand_acting_presets() -> List[str]:
    """Return sorted expressive hand-acting presets from ``anime_hand_acting_cinema``."""
    return sorted(_discover_builtin_hand_acting_presets().keys())


def list_foreground_framing_presets() -> List[str]:
    """Return sorted foreground depth framing presets from ``anime_foreground_depth_framing``."""
    return sorted(_discover_builtin_foreground_framing_presets().keys())


def list_water_surface_presets() -> List[str]:
    """Return sorted sacred river & reflection presets from ``anime_water_reflection_physics``."""
    return sorted(_discover_builtin_water_surface_presets().keys())


def list_core_modules() -> List[str]:
    """Return sorted core kit module names indexed in ``CANONICAL_MAP``."""
    return sorted(_MODULE_CANONICAL_INDEX.keys())


def _resolve_weapon_family_key(family_or_category: str) -> str:
    norm = _norm_key(family_or_category)
    wf = _safe_import_weapon_families()
    valid_fams = getattr(wf, "WEAPON_FAMILIES", None) if wf is not None else None
    if isinstance(valid_fams, dict) and norm in valid_fams:
        return norm
    mapped = _WEAPON_CATEGORY_TO_FAMILY.get(norm)
    if mapped:
        return mapped
    return "sword_blade"


def _sync_weapon_into_families(
    key: str,
    fam_key: str,
    profile: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Sync a custom weapon cleanly into ``weapon_families`` with rollback snapshots."""
    wf = _safe_import_weapon_families()
    if wf is None:
        return None
    wf_map = getattr(wf, "WEAPON_FAMILIES", None)
    if not isinstance(wf_map, dict) or fam_key not in wf_map:
        return None
    weapons_dict = wf_map[fam_key].get("weapons")
    if isinstance(weapons_dict, dict):
        _record_sync("weapons", key, weapons_dict, key in weapons_dict, weapons_dict.get(key))
    custom_idx = getattr(wf, "_CUSTOM_WEAPONS_INDEX", None)
    if isinstance(custom_idx, dict):
        _record_sync("weapons", key, custom_idx, key in custom_idx, custom_idx.get(key))
    reg_fn = getattr(wf, "register_custom_weapon", None)
    if callable(reg_fn):
        return reg_fn(key, fam_key, dict(profile))
    if isinstance(weapons_dict, dict):
        weapons_dict[key] = dict(profile)
    if isinstance(custom_idx, dict):
        custom_idx[key] = fam_key
    return dict(profile)


def register_custom_weapon(
    name: str,
    family: str,
    profile: Optional[Dict[str, Any]] = None,
    *,
    draw_fn: Optional[Callable[..., Any]] = None,
    overwrite: bool = True,
) -> Dict[str, Any]:
    """Register a custom weapon in ``weapon_families`` AND ``kit_registry._CUSTOM_WEAPONS``.

    Unifies weapon registration so weapons registered here are immediately visible to
    ``get_weapon()``, ``list_all_components()['weapons']``, ``list_custom_plugins()['weapons']``,
    ``unregister_plugin('weapons', name)``, and ``weapon_families.render_weapon_family_fx()``.
    """
    key = _norm_key(name)
    wf = _safe_import_weapon_families()
    if wf is None or not callable(getattr(wf, "register_custom_weapon", None)):
        raise ImportError("weapon_families.register_custom_weapon is unavailable.")
    fam_key = _norm_key(family)
    wf_map = getattr(wf, "WEAPON_FAMILIES", {})
    if fam_key not in wf_map:
        mapped = _WEAPON_CATEGORY_TO_FAMILY.get(fam_key)
        if mapped and mapped in wf_map:
            fam_key = mapped
        else:
            raise ValueError(
                f"Unknown weapon family {family!r}. Valid families: {', '.join(wf_map.keys())}."
            )
    if not overwrite and key in _CUSTOM_WEAPONS:
        raise ValueError(f"Custom weapon '{key}' is already registered.")
    if draw_fn is not None and not callable(draw_fn):
        raise TypeError(f"draw_fn for weapon '{key}' must be callable or None.")

    prof_in = dict(profile or {})
    synced_profile = _sync_weapon_into_families(key, fam_key, prof_in)
    if synced_profile is None:
        raise ImportError("weapon_families.register_custom_weapon failed to sync.")

    def _default_family_weapon_renderer(*args: Any, **kwargs: Any) -> str:
        return render_weapon_family_fx(key, *args, **kwargs)

    resolved_draw_fn = draw_fn if callable(draw_fn) else _default_family_weapon_renderer
    category = _WEAPON_FAMILY_TO_CATEGORY.get(fam_key, fam_key)
    desc = str(prof_in.get("lore") or prof_in.get("narration_notes") or synced_profile.get("lore") or "")

    _CUSTOM_WEAPONS[key] = {
        "draw_fn": resolved_draw_fn,
        "category": category,
        "family": fam_key,
        "description": desc,
        "profile": dict(synced_profile),
    }
    return synced_profile


def get_usage_guide(name: Optional[str] = None) -> Dict[str, Any]:
    """Return aggregated story-direction usage notes across all FX, weapons, choreographies & controls.

    Aggregates ``anime_fx_engine.FX_USAGE_NOTES`` plus any optional usage notes
    exposed by ``front_weapon_fx`` or ``weapon_choreography_v37`` via lazy imports.
    When ``name`` is omitted (``None``), returns the complete mapping of all
    documented entries. When ``name`` is provided, returns the entry dict for
    that effect/move (or ``{}`` if unknown).
    """
    aggregated: Dict[str, Dict[str, Any]] = {}
    afe = _safe_import_anime_fx_engine()
    if afe is not None:
        base_notes = getattr(afe, "FX_USAGE_NOTES", None)
        if isinstance(base_notes, dict):
            for k, v in base_notes.items():
                if isinstance(v, dict):
                    entry = dict(v)
                    entry.setdefault("name", str(k))
                    aggregated[str(k)] = entry

    for mod_name in (
        "front_weapon_fx",
        "weapon_choreography_v37",
        "nagapasha_fx",
        "weapon_families",
        "mace_seismic_fx",
        "mythic_env_impact_fx",
        "weapon_hand_sync",
        "chakra_front_fx",
        "human_limb_control",
        "human_face_control",
        "vahana_motion",
        "pushpaka_vimana_fx",
        "hoof_dust_fx",
        "human_actions",
        "preview_room_builder",
        "selective_arm_control",
        "anime_fx_sakuga",
        "anime_fx_cosmic",
        "weapon_elemental_aura",
        "page_transitions",
        "myth_vahana",
        "vahana_combat",
        "animal_motion",
        "crayon_human",
        "birdseye_projection_core",
        "arrow_multiply_fx",
        "saree_kick_drape_fx",
        "leg_combat_kicks",
        "animal_behavior",
        "multi_arm_combat",
        "war_crowd_engine",
        "crayon_finish",
        "crayon_grade",
        "myth_ds_elements",
        "myth_ds_props",
        "myth_ds_thrones",
        "myth_ds_scenes",
        "myth_ds_fight",
        "myth_ds_v25",
        "myth_rk_scenes",
        "daksha_yagna_scenes",
        "horde_and_goddess_arms_fx",
        "combat_fx_composer",
        "anime_lighting_cinema",
        "anime_camera_optics",
        "anime_motion_realism",
        "anime_material_and_ambience",
        "aerial_camera_engine",
        "birdseye_battle_cinema",
        "birdseye_temples_cities",
        "anime_fx_ghibli_clouds_emotes",
        "anime_cinematic_staging",
        "anime_living_ambience_fx",
        "anime_weight_and_footwork",
        "anime_color_script_engine",
        "anime_fx_brushwork_domains",
        "anime_fx_kaneda_smears",
        "anime_nature_wind_physics",
        "anime_grounded_shadows_flicker",
        "anime_parallax_and_cadence",
        "anime_cloth_hair_physics",
        "anime_line_craft",
        "anime_weather_water_physics",
        "anime_cinema_composition",
        "anime_micro_acting",
        "anime_fx_ghibli_atmos",
        "shastra_vidya_martial_arts",
        "vajra_sky_storm_fx",
        "anime_eye_acting_cinema",
        "anime_hand_acting_cinema",
        "anime_foreground_depth_framing",
        "anime_water_reflection_physics",
        "episode_compiler",
        "audio_master",
        "virtual_camera",
        "dialogue_blocking",
        "indic_caption_renderer",
        "kit_core",
    ):
        mod = _safe_import_optional(mod_name)
        if mod is None:
            continue
        for attr_name in (
            "FX_USAGE_NOTES",
            "USAGE_NOTES",
            "BODY_TYPE_USAGE_NOTES",
            "SEATED_LEG_USAGE_NOTES",
            "VAHANA_USAGE_NOTES",
            "NAGAPASHA_USAGE_NOTES",
            "PREVIEW_ROOM_USAGE_NOTES",
        ):
            extra = getattr(mod, attr_name, None)
            if isinstance(extra, dict):
                is_module_doc = any(
                    meta_k in extra and not isinstance(extra[meta_k], dict)
                    for meta_k in ("module", "when_to_use", "avoid_when", "purpose", "palette_contract")
                )
                if is_module_doc:
                    entry = dict(extra)
                    entry.setdefault("name", mod_name)
                    entry.setdefault("module", mod_name)
                    aggregated.setdefault(mod_name, entry)
                else:
                    for k, v in extra.items():
                        if isinstance(v, dict):
                            entry = dict(v)
                            entry.setdefault("name", str(k))
                            aggregated.setdefault(str(k), entry)
            elif isinstance(extra, str) and extra.strip():
                aggregated.setdefault(
                    mod_name,
                    {
                        "name": mod_name,
                        "module": mod_name,
                        "notes": extra.strip(),
                    },
                )

    if name is None:
        return dict(sorted(aggregated.items()))

    if not isinstance(name, str) or not name.strip():
        return {}
    if afe is not None:
        getter = getattr(afe, "get_fx_usage_notes", None)
        if callable(getter):
            res = getter(name)
            if isinstance(res, dict) and res:
                return res
    norm = name.strip().lower().replace("-", "_").replace(" ", "_")
    entry = aggregated.get(norm)
    return dict(entry) if isinstance(entry, dict) else {}




def _safe_import_combat_fx_composer() -> Any:
    """Safely import ``combat_fx_composer`` when present in the kit."""
    return _safe_import_optional("combat_fx_composer")


def list_fight_recipes() -> List[str]:
    """Return sorted names of available Fight-Scene FX Composer recipes.

    Safely delegates to ``combat_fx_composer.list_fight_recipes()`` if the
    module is present, merged with any local plugin registrations; returns
    ``[]`` gracefully when ``combat_fx_composer`` is absent and no custom
    recipes have been registered.
    """
    names = set(_CUSTOM_FIGHT_RECIPES.keys())
    cfc = _safe_import_combat_fx_composer()
    if cfc is not None:
        list_fn = getattr(cfc, "list_fight_recipes", None)
        if callable(list_fn):
            try:
                res = list_fn()
                if isinstance(res, (list, tuple, set)):
                    names.update(str(item) for item in res)
            except Exception:
                pass
    return sorted(names)


def register_fight_recipe(
    name: str,
    builder_fn: Callable[..., Any],
    **kwargs: Any,
) -> Any:
    """Register a custom Fight-Scene FX recipe plugin.

    Delegates cleanly to ``combat_fx_composer.register_fight_recipe`` when
    ``combat_fx_composer`` is installed, and also tracks the plugin in the
    registry's fallback store so discovery stays consistent in partial setups.
    """
    key = _norm_key(name)
    if not callable(builder_fn):
        raise TypeError(f"builder_fn for fight recipe '{key}' must be callable.")
    cfc = _safe_import_combat_fx_composer()
    if cfc is not None:
        reg_fn = getattr(cfc, "register_fight_recipe", None)
        if callable(reg_fn):
            result = reg_fn(key, builder_fn, **kwargs)
            _CUSTOM_FIGHT_RECIPES[key] = {
                "builder": builder_fn,
                "kwargs": dict(kwargs),
            }
            return builder_fn if result is None else result
    _CUSTOM_FIGHT_RECIPES[key] = {
        "builder": builder_fn,
        "kwargs": dict(kwargs),
    }
    return builder_fn


def unregister_fight_recipe(name: str) -> bool:
    """Remove a registered Fight-Scene FX recipe plugin.

    Delegates cleanly to ``combat_fx_composer.unregister_fight_recipe`` when
    available and removes any local fallback registration. Returns ``True`` if
    a recipe was removed, else ``False``.
    """
    key = _norm_key(name)
    removed = _CUSTOM_FIGHT_RECIPES.pop(key, None) is not None
    cfc = _safe_import_combat_fx_composer()
    if cfc is not None:
        unreg_fn = getattr(cfc, "unregister_fight_recipe", None)
        if callable(unreg_fn):
            try:
                if bool(unreg_fn(key)):
                    removed = True
            except Exception:
                pass
    return removed


def get_agent_quickstart() -> str:
    """Return a compact (<3 KB) Markdown quickstart for AI agents."""
    recipes = list_fight_recipes()
    recipe_summary = (
        f"{len(recipes)} recipes ({', '.join(recipes[:4])}"
        + (f", +{len(recipes) - 4} more)" if len(recipes) > 4 else ")")
        if recipes
        else "loaded dynamically via combat_fx_composer"
    )
    return "\n".join([
                        f"# Indian Mythology 2D/2.5D Animation Kit — Agent Quickstart (v{KIT_VERSION})",
        "",
        "### v99.0.0 Puppet Joint Articulation, Palm-Locked Weapon Sync & Agent Ergonomics",
        "- `side_body_anatomy`: S-curved trapezius-to-deltoid slopes, clavicular/sternal cel planes, hip-to-thigh root blends, `render_side_torso_preset(...)`, `normalize_body_type(...)`, `list_body_types()`.",
        "- `side_eye_mouth`: Tapered lash ribbons, multi-plane iris catchlights, 8 canonical emotions, 10 lip-sync visemes (`rest, A, E, I, O, U, M, F, L, TH`), `render_side_expression(...)`.",
        "- `human_limb_control`: C1-continuous 0-155 deg kink-free elbow/knee/wrist/ankle volume preservation, 14 presets, `apply_limb_preset(...)`, `normalize_limb_pose(...)`.",
        "- `pose_blender`: Side-matched shortest-arc arm blending, ground-locked foot contact (`compute_ground_contact_y`), `blend_character_poses(...)`, 54 canonical poses.",
        "- `weapon_hand_sync`: Palm-locked grip calibration for all 14 v98 unique bows & Gadas, 4-finger bow riser clasp, `sync_weapon_to_hand(...)`, `list_synced_weapons()`.",
        "- `birdseye_characters_40_60`: Sculpted 40/60 deg heads, waisted Kirita-Mukuta/Krishna Mor-Pankh/Shiva Jata, organic deltoid/limb contours, `render_aerial_hero(...)`.",
        "",
        "### v98.0.0 Headwear, Clothes, Sculpted Arm Cuffs, Divine Krishna & Customisable War Crowds",
        "- `headwear_library_v98`: 12 organic, uncluttered Indian headwear varieties (`kirita_mukuta_royal`, `karanda_mukuta_devi`, `jatamukuta_ascetic`, `kshatriya_diadem`, `asura_horned_mukuta`, `morpankh_bansuri_crest`, `royal_pagri_turban`, `rishimuni_topknot`, `devi_floral_venis`, `solar_halo_diadem`, `vanara_circlet`, `chandra_crescent_tiara`) wired automatically into `myth_regalia.py`.",
        "- `clothes_variety_v98`: 12 gravity-curved, de-cluttered Indian garment varieties (`banarasi_royal_sari_clean`, `nauvari_warrior_sari_clean`, `kanchipuram_devi_sari_clean`, `pitambara_dhoti_clean`, `vyaghracharma_shiva_clean`, `kshatriya_war_angarkha_clean`, `asura_obsidian_war_drape_clean`, `rishi_valkala_drape_clean`, `royal_lehenga_choli_clean`, `court_sherwani_choga_clean`, `forest_vanavasa_drape_clean`, `celestial_apsara_silk_clean`) wired into `garment_engine.py`.",
        "- `arm_cuffs_v98` + `side_limbs_hands`: 8 sculpted 3D-wrapped bicep/wrist cuff varieties (`lotus_keyura_royal`, `devi_filigree_angada`, `rudraksha_naga_band`, `kshatriya_war_vambrace`, `asura_spiked_cuff`, `surya_ray_armlet`, `vanara_temple_band`, `sage_kusha_cord`) wired into `crayon_human.py` and `side_limbs_hands.py`.",
        "- `crayon_human`: Seamless temple-to-sideburn-to-cheek-to-jaw full-beard connectivity (`_FULL_BEARD_SPECS`) across `front`, `3/4`, and `side` views.",
        "- `myth_gods.krishna`: Dedicated divine face (`_krishna_divine_face_sculpt`, Kamala-Nayana eyes, Manda-Hasya smile, Urdhva-Pundra tilak, Makara-Kundala) and uncluttered Shyama-Megha body (`_krishna_divine_body_sculpt`).",
        "- `propslib` + `weapon_archery`: 10 distinct epic bows (`gandiva`, `vijaya`, `kodanda`, `sharnga`, `pinaka`, `gangeya_bow`, `acharya_bow`, `raudra_bow`, `shweta_bow`, `uttara_bow`) and 4 unique Gadas (`duryodhana_gada`, `bhima_gada`, `kaumodaki`, `hanuman_gada`).",
        "- `war_crowd_engine`: Deeply customisable Chaturanga army API (`CrowdConfig`, 8 `CROWD_PRESETS`, 6 tactical formations, 7 heraldic banner emblems, `build_custom_war_crowd(...)`).",
        "",
        "## 1. Fast Discovery (Do NOT Dump `get_usage_guide()`)",
        "- Start with `README.md` for architecture, directory layout, and entrypoints.",
        "- Find APIs cleanly with `kit_registry.search(query, category=None, limit=10)` (returns compact <1 KB records).",
        "- Inspect any symbol or module with `kit_registry.describe(symbol)` (exact `inspect.signature`, return kind `<svg>`/`<g>`/`spec`/`callable`, canonical status, and 1-sentence `when_to_use`/`avoid_when`).",
        "- Check `kit_registry.CANONICAL_MAP` to choose canonical modules over legacy/specialized overlaps.",
        "",
        "## 2. 4-Tier Z-Order Compositing Rule",
        "1. **Tier 1 (Back):** Sky, backdrops, mythic domains, god-rays, Ghibli clouds, behind-actor auras.",
        "2. **Tier 2 (Mid):** Fighters, multi-arm rigs, vahanas, chariots, saree drapes, `universal_fx_binder`, ground dust (`scale=0.52-0.68`).",
        "3. **Tier 3 (Front):** Brushwork slashes, Kaneda trails, smears, speedlines (`safe_radius_ratio>=0.34`), debris, emotes, foreground silhouettes, one topmost `crayon_paper_grain_overlay`.",
        "4. **Tier 4 (Post-Render):** `cairosvg.svg2png` -> `crayon_finish.finish_image` (never double-grade with `crayon_grade`) -> `page_transitions` -> `audio_master`/`sfx_mixer`.",
        "",
        "## 3. Unified Composition & Plugin Extensibility",
        f"- **Fight Recipes:** `combat_fx_composer.render_fight_recipe(name, phase=0.5, view='side')` ({recipe_summary}).",
        "- **Unified Weapons:** `kit_registry.register_weapon(...)` and `kit_registry.register_custom_weapon(...)` both sync `_CUSTOM_WEAPONS` and `weapon_families`.",
        "- **Cleanup:** `kit_registry.unregister_plugin(subsystem, name)` cleanly rolls back synced core dicts.",
        "",
        "## 4. Warm Grainy Shin-chan Crayon Palette Contract",
        "- Zero pure-black (use `#2a1f45`/`#3b2d4a`), zero pure-white (use `#f4ead6`/`#fff8e7`), zero neon RGB, zero cold cyan.",
        "- Gate every change with `python3 palette_audit.py --strict --strict-fx` (10.00/10.0, 0 violations).",
    ])


# ---------------------------------------------------------------------------
# 1b. Compact Agent Discovery API: search() & describe() (<1 KB records)
# ---------------------------------------------------------------------------
def _first_sentence(text: str, max_len: int = 160) -> str:
    clean = " ".join(str(text or "").strip().split())
    if not clean:
        return ""
    m = re.search(r"(?<=[.!?])\s+", clean)
    sent = clean[:m.start() + 1] if m else clean
    if len(sent) > max_len:
        sent = sent[: max_len - 3].rstrip(" ,;:-") + "..."
    return sent


def _infer_return_kind(
    obj: Any,
    symbol_name: str,
    doc: str = "",
    category: str = "",
) -> str:
    if obj is None or not callable(obj):
        return "spec"
    name_l = symbol_name.lower()
    doc_l = (doc or "").lower()
    try:
        sig = inspect.signature(obj)
        ret_ann = str(sig.return_annotation) if sig.return_annotation is not inspect.Signature.empty else ""
    except Exception:
        ret_ann = ""
    ret_l = ret_ann.lower()

    if any(k in doc_l for k in ("full <svg", "complete <svg", "standalone <svg", "svg document", "<svg ")):
        return "<svg>"
    if any(k in doc_l for k in ("<g ", "<g>", "svg group", "svg fragment", "svg layer", "svg overlay")):
        return "<g>"
    if any(
        tok in name_l
        for tok in (
            "_frame",
            "showcase",
            "cutin_frame",
            "closeup_frame",
            "render_fight_recipe",
            "compose_scene",
            "scene_svg",
            "card_svg",
            "backdrop",
        )
    ):
        return "<svg>"
    if (
        name_l.endswith("_svg")
        or any(tok in name_l for tok in ("draw_", "render_", "_fx", "overlay", "aura", "slash", "ripple", "diya", "framing"))
        or category in ("character", "characters", "vahana", "vahanas", "arch_components", "anime_fx", "front_weapon_fx", "sakuga_anime_fx")
    ):
        return "<g>"
    if "dict" in ret_l or "spec" in ret_l or name_l.startswith(("get_", "list_", "compute_", "build_spec")):
        return "spec" if ("spec" in name_l or "preset" in name_l or "profile" in name_l) else "callable"
    if "str" in ret_l and any(tok in doc_l for tok in ("svg", "group", "layer", "path", "polygon")):
        return "<g>"
    return "callable"


def _compact_record(
    *,
    symbol: str,
    module: str,
    category: str,
    signature: str,
    return_kind: str,
    canonical_status: str,
    when_to_use: str,
    avoid_when: str,
    canonical_module: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a strictly <1 KB structured discovery record."""
    if return_kind not in ("<svg>", "<g>", "spec", "callable"):
        return_kind = "callable"
    rec: Dict[str, Any] = {
        "symbol": str(symbol),
        "module": str(module),
        "category": str(category),
        "signature": str(signature)[:220],
        "return_kind": return_kind,
        "canonical_status": str(canonical_status),
        "when_to_use": _first_sentence(when_to_use, 160),
        "avoid_when": _first_sentence(avoid_when, 150),
    }
    if canonical_module and canonical_status != "canonical":
        rec["canonical_module"] = str(canonical_module)

    # Hard <1 KB UTF-8 JSON guarantee
    while len(json.dumps(rec, ensure_ascii=False).encode("utf-8")) >= 1000:
        if len(rec["when_to_use"]) > 60:
            rec["when_to_use"] = rec["when_to_use"][:-20].rstrip() + "..."
        elif len(rec["avoid_when"]) > 50:
            rec["avoid_when"] = rec["avoid_when"][:-20].rstrip() + "..."
        elif len(rec["signature"]) > 80:
            rec["signature"] = rec["signature"][:77] + "..."
        else:
            break
    return rec


def _canonical_info_for_module(mod_name: str) -> Tuple[str, Optional[str], str, str, str]:
    """Return (status, canonical_module, cluster, when_to_use, avoid_when) for a module."""
    base = str(mod_name or "").split(".")[0]
    meta = _MODULE_CANONICAL_INDEX.get(base)
    if meta:
        return (
            meta["status"],
            meta["canonical_module"],
            meta["cluster"],
            meta["when_to_use"],
            meta["avoid_when"],
        )
    if base == "kit_registry":
        return (
            "specialized",
            "kit_core",
            "core_utilities",
            "Use kit_registry for component discovery, search(), describe(), and plugin registration.",
            "Avoid dumping get_usage_guide() when search() or describe() returns the needed symbol.",
        )
    return (
        "specialized",
        None,
        "kit_module",
        f"Use {base} for its specialized Indian mythology crayon animation routines.",
        "Avoid mixing non-palette hex colors or bypassing 4-tier Z-order compositing.",
    )


def _safe_signature_str(obj: Any, fallback: str = "N/A (spec)") -> str:
    if obj is None or not callable(obj):
        return fallback
    try:
        return str(inspect.signature(obj))
    except Exception:
        return "(...)"


def _extract_module_usage_pair(mod: Any, fallback_wtu: str, fallback_aw: str) -> Tuple[str, str]:
    if mod is None:
        return fallback_wtu, fallback_aw
    for attr in ("USAGE_NOTES", "FX_USAGE_NOTES"):
        notes = getattr(mod, attr, None)
        if isinstance(notes, dict):
            wtu = notes.get("when_to_use")
            aw = notes.get("avoid_when")
            if isinstance(wtu, str) and wtu.strip():
                fallback_wtu = wtu.strip()
            if isinstance(aw, str) and aw.strip():
                fallback_aw = aw.strip()
            if isinstance(wtu, str) or isinstance(aw, str):
                break
    return fallback_wtu, fallback_aw


_SEARCH_INDEX_CACHE: Optional[List[Dict[str, Any]]] = None


def _build_search_index() -> List[Dict[str, Any]]:
    """Build a lightweight cached search index across CANONICAL_MAP modules and key components."""
    global _SEARCH_INDEX_CACHE
    if _SEARCH_INDEX_CACHE is not None:
        return _SEARCH_INDEX_CACHE

    entries: List[Dict[str, Any]] = []
    seen_keys: set = set()

    def _add(entry: Dict[str, Any]) -> None:
        uid = (entry["module"], entry["symbol"])
        if uid not in seen_keys:
            seen_keys.add(uid)
            entries.append(entry)

    # 1. All modules in CANONICAL_MAP (including v71.0.0 planned/new core modules)
    for mod_name, meta in _MODULE_CANONICAL_INDEX.items():
        mod = _safe_import_optional(mod_name)
        _mod_doc_lines = (inspect.getdoc(mod) or "").splitlines() if mod is not None else []
        mod_doc = _mod_doc_lines[0] if _mod_doc_lines else ""
        wtu, aw = _extract_module_usage_pair(mod, meta["when_to_use"], meta["avoid_when"])
        if mod_doc and not wtu:
            wtu = mod_doc
        _add({
            "symbol": mod_name,
            "module": mod_name,
            "category": meta["cluster"],
            "signature": "N/A (module)",
            "return_kind": "spec",
            "canonical_status": meta["status"],
            "canonical_module": meta["canonical_module"],
            "when_to_use": wtu,
            "avoid_when": aw,
            "tags": f"{mod_name} {meta['cluster']} {mod_doc}".lower(),
        })

        # Index public functions of newly indexed & high-value canonical/specialized modules
        if mod is not None and mod_name in (
            "kit_registry",
            "kit_core",
            "episode_compiler",
            "audio_master",
            "virtual_camera",
            "dialogue_blocking",
            "indic_caption_renderer",
            "shastra_vidya_martial_arts",
            "vajra_sky_storm_fx",
            "anime_eye_acting_cinema",
            "anime_hand_acting_cinema",
            "anime_foreground_depth_framing",
            "anime_water_reflection_physics",
            "combat_fx_composer",
            "weapon_families",
            "anime_fx_engine",
            "universal_fx_binder",
            "scene_composer",
            "crayon_finish",
            "page_transitions",
            "sfx_mixer",
            "human_face_control",
            "human_limb_control",
            "kinematic_motion_core",
            "anime_lighting_cinema",
            "anime_camera_optics",
            "anime_cinematic_staging",
        ):
            for fn_name, fn_obj in inspect.getmembers(mod, inspect.isfunction):
                if fn_name.startswith("_"):
                    continue
                if getattr(fn_obj, "__module__", mod_name) != mod_name:
                    continue
                fdoc = inspect.getdoc(fn_obj) or ""
                f_first = _first_sentence(fdoc, 160) if fdoc else wtu
                _add({
                    "symbol": fn_name,
                    "module": mod_name,
                    "category": meta["cluster"],
                    "signature": _safe_signature_str(fn_obj),
                    "return_kind": _infer_return_kind(fn_obj, fn_name, fdoc, meta["cluster"]),
                    "canonical_status": meta["status"],
                    "canonical_module": meta["canonical_module"],
                    "when_to_use": f_first or wtu,
                    "avoid_when": aw,
                    "tags": f"{fn_name} {mod_name} {meta['cluster']} {f_first}".lower(),
                })

    # 2. Live components from list_all_components_detailed()
    detailed = list_all_components_detailed()
    for subsys, items in detailed.items():
        if subsys == "core_modules":
            continue
        for comp_name, info in items.items():
            if info.get("is_plugin"):
                continue
            source = str(info.get("source") or subsys)
            mod_name = source.split(".")[0]
            status, canon_mod, _, m_wtu, m_aw = _canonical_info_for_module(mod_name)
            desc = str(info.get("description") or "").strip()
            wtu = desc or f"Use `{comp_name}` ({subsys}) from `{mod_name}`."
            _add({
                "symbol": comp_name,
                "module": mod_name,
                "category": subsys,
                "signature": "N/A (spec)",
                "return_kind": "<g>" if subsys in ("characters", "vahanas", "arch_components", "anime_fx", "sakuga_anime_fx", "front_weapon_fx") else "spec",
                "canonical_status": status,
                "canonical_module": canon_mod,
                "when_to_use": wtu,
                "avoid_when": m_aw,
                "tags": f"{comp_name} {subsys} {mod_name} {info.get('category', '')} {desc}".lower(),
            })

    _SEARCH_INDEX_CACHE = entries
    return entries


def _live_plugin_search_entries() -> List[Dict[str, Any]]:
    """Return live search entries for currently registered custom plugins."""
    rows: List[Dict[str, Any]] = []
    plugin_stores = (
        ("characters", _CUSTOM_CHARACTERS, "builder", "<g>"),
        ("arch_components", _CUSTOM_ARCH_COMPONENTS, "draw_fn", "<g>"),
        ("scene_presets", _CUSTOM_SCENE_PRESETS, None, "spec"),
        ("vahanas", _CUSTOM_VAHANAS, "draw_fn", "<g>"),
        ("weapons", _CUSTOM_WEAPONS, "draw_fn", "<g>"),
        ("anime_fx", _CUSTOM_FX, "fn", "<g>"),
        ("transitions", _CUSTOM_TRANSITIONS, "svg_fn", "<svg>"),
        ("sfx", _CUSTOM_SFX, "fn", "callable"),
        ("backdrops", _CUSTOM_BACKDROPS, "draw_fn", "<svg>"),
        ("fight_recipes", _CUSTOM_FIGHT_RECIPES, "builder", "<svg>"),
    )
    for subsys, store, fn_key, default_rk in plugin_stores:
        for key, info in store.items():
            fn = info.get(fn_key) if fn_key else None
            desc = str(info.get("description") or f"Custom {subsys} plugin `{key}` registered via kit_registry.")
            rows.append({
                "symbol": key,
                "module": "kit_registry.plugin",
                "category": subsys,
                "signature": _safe_signature_str(fn, "N/A (spec)"),
                "return_kind": _infer_return_kind(fn, key, desc, subsys) if callable(fn) else default_rk,
                "canonical_status": "plugin",
                "canonical_module": None,
                "when_to_use": desc,
                "avoid_when": "Unregister with kit_registry.unregister_plugin() when no longer needed.",
                "tags": f"{key} {subsys} plugin {info.get('category', '')} {desc}".lower(),
            })
    return rows


def describe(symbol: str) -> Dict[str, Any]:
    """Return a compact (<1 KB) structured specification for any kit symbol, module, or component.

    Accepts ``"module.symbol"``, ``"module"``, or bare ``"symbol"`` (function, character,
    weapon, FX, preset, or custom plugin). Returns exact ``inspect.signature``,
    ``return_kind`` (``"<svg>"`` / ``"<g>"`` / ``"spec"`` / ``"callable"``),
    ``canonical_status``, and 1-sentence ``when_to_use`` / ``avoid_when``.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        return _compact_record(
            symbol=str(symbol or ""),
            module="",
            category="unknown",
            signature="N/A",
            return_kind="spec",
            canonical_status="unknown",
            when_to_use="Pass a non-empty module name, 'module.symbol', or component identifier.",
            avoid_when="Avoid empty symbol queries.",
        )

    raw = symbol.strip()
    norm = raw.lower().replace("-", "_").replace(" ", "_")

    # 1. Explicit "module.attr" lookup
    if "." in raw:
        mod_part, attr_part = raw.split(".", 1)
        mod = _safe_import_optional(mod_part)
        status, canon_mod, cluster, m_wtu, m_aw = _canonical_info_for_module(mod_part)
        m_wtu, m_aw = _extract_module_usage_pair(mod, m_wtu, m_aw)
        if mod is not None and hasattr(mod, attr_part):
            obj = getattr(mod, attr_part)
            doc = inspect.getdoc(obj) or ""
            wtu = _first_sentence(doc, 160) if doc else m_wtu
            return _compact_record(
                symbol=attr_part,
                module=mod_part,
                category=cluster,
                signature=_safe_signature_str(obj, "N/A (spec)"),
                return_kind=_infer_return_kind(obj, attr_part, doc, cluster),
                canonical_status=status,
                canonical_module=canon_mod,
                when_to_use=wtu,
                avoid_when=m_aw,
            )

    # 2. Custom plugin lookup (live)
    for row in _live_plugin_search_entries():
        if row["symbol"] == norm or row["symbol"] == raw:
            return _compact_record(
                symbol=row["symbol"],
                module=row["module"],
                category=row["category"],
                signature=row["signature"],
                return_kind=row["return_kind"],
                canonical_status="plugin",
                when_to_use=row["when_to_use"],
                avoid_when=row["avoid_when"],
            )

    # 3. Direct module name lookup (indexed or importable)
    if raw in _MODULE_CANONICAL_INDEX or norm in _MODULE_CANONICAL_INDEX:
        mkey = raw if raw in _MODULE_CANONICAL_INDEX else norm
        meta = _MODULE_CANONICAL_INDEX[mkey]
        mod = _safe_import_optional(mkey)
        wtu, aw = _extract_module_usage_pair(mod, meta["when_to_use"], meta["avoid_when"])
        return _compact_record(
            symbol=mkey,
            module=mkey,
            category=meta["cluster"],
            signature="N/A (module)",
            return_kind="spec",
            canonical_status=meta["status"],
            canonical_module=meta["canonical_module"],
            when_to_use=wtu,
            avoid_when=aw,
        )

    # 4. Live symbol lookup in this module (kit_registry)
    if hasattr(sys.modules[__name__], raw):
        obj = getattr(sys.modules[__name__], raw)
        doc = inspect.getdoc(obj) or ""
        return _compact_record(
            symbol=raw,
            module="kit_registry",
            category="core_utilities",
            signature=_safe_signature_str(obj, "N/A (spec)"),
            return_kind=_infer_return_kind(obj, raw, doc, "core_utilities"),
            canonical_status="specialized",
            canonical_module="kit_core",
            when_to_use=_first_sentence(doc, 160) or "Kit registry discovery and plugin API.",
            avoid_when="Avoid dumping get_usage_guide() when search() or describe() suffices.",
        )

    # 5. Live callable resolution for characters, weapons, FX, vahanas, transitions, sfx
    for resolver_cat, resolver_fn in (
        ("characters", get_character),
        ("vahanas", get_vahana),
        ("weapons", get_weapon),
        ("arch_components", get_arch_component),
        ("backdrops", get_backdrop),
    ):
        try:
            obj = resolver_fn(raw)
            if obj is not None:
                mod_name = getattr(obj, "__module__", None) or (
                    getattr(getattr(obj, "func", None), "__module__", None)
                ) or resolver_cat
                status, canon_mod, _, m_wtu, m_aw = _canonical_info_for_module(mod_name)
                doc = inspect.getdoc(obj) or ""
                wtu = _first_sentence(doc, 160) if doc and not isinstance(obj, dict) else f"Use `{norm}` ({resolver_cat}) from `{mod_name}`."
                return _compact_record(
                    symbol=norm,
                    module=str(mod_name),
                    category=resolver_cat,
                    signature=_safe_signature_str(obj, "N/A (spec)"),
                    return_kind=_infer_return_kind(obj, norm, doc, resolver_cat),
                    canonical_status=status,
                    canonical_module=canon_mod,
                    when_to_use=wtu,
                    avoid_when=m_aw,
                )
        except Exception:
            pass

    fx_fn = get_fx(raw)
    if callable(fx_fn):
        mod_name = getattr(fx_fn, "__module__", "anime_fx_engine")
        status, canon_mod, _, m_wtu, m_aw = _canonical_info_for_module(mod_name)
        doc = inspect.getdoc(fx_fn) or ""
        return _compact_record(
            symbol=norm,
            module=str(mod_name),
            category="anime_fx",
            signature=_safe_signature_str(fx_fn),
            return_kind=_infer_return_kind(fx_fn, norm, doc, "anime_fx"),
            canonical_status=status,
            canonical_module=canon_mod,
            when_to_use=_first_sentence(doc, 160) or m_wtu,
            avoid_when=m_aw,
        )

    sfx_fn = get_sfx(raw)
    if callable(sfx_fn):
        mod_name = getattr(sfx_fn, "__module__", "sfx_mixer")
        status, canon_mod, _, m_wtu, m_aw = _canonical_info_for_module(mod_name)
        doc = inspect.getdoc(sfx_fn) or ""
        return _compact_record(
            symbol=norm,
            module=str(mod_name),
            category="sfx",
            signature=_safe_signature_str(sfx_fn),
            return_kind="callable",
            canonical_status=status,
            canonical_module=canon_mod,
            when_to_use=_first_sentence(doc, 160) or m_wtu,
            avoid_when=m_aw,
        )

    # 6. Search index exact symbol match (functions, presets, movesets, recipes)
    for row in _build_search_index():
        if row["symbol"] == raw or row["symbol"] == norm:
            # Upgrade signature live if callable on module
            sig = row["signature"]
            rk = row["return_kind"]
            mod = _safe_import_optional(row["module"])
            if mod is not None and hasattr(mod, row["symbol"]):
                obj = getattr(mod, row["symbol"])
                if callable(obj):
                    sig = _safe_signature_str(obj)
                    rk = _infer_return_kind(obj, row["symbol"], inspect.getdoc(obj) or "", row["category"])
            return _compact_record(
                symbol=row["symbol"],
                module=row["module"],
                category=row["category"],
                signature=sig,
                return_kind=rk,
                canonical_status=row["canonical_status"],
                canonical_module=row.get("canonical_module"),
                when_to_use=row["when_to_use"],
                avoid_when=row["avoid_when"],
            )

    # 7. Graceful fallback for unknown symbol with top suggestions
    close = [r["symbol"] for r in search(raw, limit=3)]
    hint = f"Try kit_registry.search({raw!r}); closest: {', '.join(close)}." if close else f"Try kit_registry.search({raw!r})."
    return _compact_record(
        symbol=raw,
        module="unknown",
        category="unknown",
        signature="N/A",
        return_kind="spec",
        canonical_status="unknown",
        when_to_use=f"Symbol '{raw}' was not found. {hint}",
        avoid_when="Avoid guessing symbol names without checking search() first.",
    )


def search(
    query: str,
    category: Optional[str] = None,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """Search kit modules, functions, presets, and plugins, returning compact (<1 KB) records.

    Parameters
    ----------
    query : str
        Free-text keywords, symbol name, or module name (e.g. ``"eye acting"``,
        ``"vajra storm"``, ``"kalari"``, ``"register_weapon"``).
    category : str, optional
        Optional subsystem or cluster filter (case-insensitive substring match,
        e.g. ``"weapon"``, ``"anime_fx"``, ``"episode_pipeline"``, ``"characters"``).
    limit : int
        Maximum number of compact records to return (default 10).
    """
    max_n = int(limit)
    if max_n <= 0:
        return []

    q_raw = str(query or "").strip().lower()
    _raw_tokens = [t for t in re.split(r"[\s_\-\./]+", q_raw) if t]
    _STOPWORDS = frozenset({
        "the", "a", "an", "of", "in", "to", "his", "her", "its", "and", "or",
        "with", "for", "on", "at", "from", "into", "is", "are", "was", "were",
        "by", "as", "that", "this", "their", "them", "they", "he", "she",
    })
    tokens = [t for t in _raw_tokens if t not in _STOPWORDS and len(t) >= 2] or _raw_tokens
    cat_filter = str(category).strip().lower() if category else None

    pool = _live_plugin_search_entries() + _build_search_index()
    scored: List[Tuple[float, Dict[str, Any]]] = []

    for row in pool:
        if cat_filter:
            cat_hay = f"{row['category']} {row['module']}".lower()
            if cat_filter not in cat_hay:
                continue

        sym_l = row["symbol"].lower()
        mod_l = row["module"].lower()
        tags = row.get("tags", "")

        if not tokens:
            score = 1.0
        else:
            score = 0.0
            if q_raw == sym_l or q_raw == mod_l or q_raw == f"{mod_l}.{sym_l}":
                score += 100.0
            elif q_raw and q_raw in sym_l:
                score += 45.0
            elif q_raw and q_raw in mod_l:
                score += 35.0

            matched_tokens = 0
            for tok in tokens:
                if tok == sym_l or tok == mod_l:
                    score += 30.0
                    matched_tokens += 1
                elif tok in sym_l:
                    score += 16.0
                    matched_tokens += 1
                elif tok in mod_l:
                    score += 12.0
                    matched_tokens += 1
                elif tok in tags:
                    score += 6.0
                    matched_tokens += 1

            if matched_tokens == 0:
                continue
            if matched_tokens == len(tokens):
                score += 15.0

        # Canonical tie-breaker boost so canonical APIs rank above legacy modules
        status = row["canonical_status"]
        if status == "canonical":
            score += 4.0
        elif status == "plugin":
            score += 3.0
        elif status == "specialized":
            score += 1.5
        elif status == "legacy":
            score -= 3.0

        scored.append((score, row))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["symbol"], pair[1]["module"]))

    results: List[Dict[str, Any]] = []
    for _, row in scored[:max_n]:
        sig = row["signature"]
        rk = row["return_kind"]
        if sig == "N/A (spec)" and row["module"] != "kit_registry.plugin":
            mod = _safe_import_optional(row["module"])
            if mod is not None and hasattr(mod, row["symbol"]):
                obj = getattr(mod, row["symbol"])
                if callable(obj):
                    sig = _safe_signature_str(obj)
                    rk = _infer_return_kind(obj, row["symbol"], inspect.getdoc(obj) or "", row["category"])
        results.append(
            _compact_record(
                symbol=row["symbol"],
                module=row["module"],
                category=row["category"],
                signature=sig,
                return_kind=rk,
                canonical_status=row["canonical_status"],
                canonical_module=row.get("canonical_module"),
                when_to_use=row["when_to_use"],
                avoid_when=row["avoid_when"],
            )
        )
    return results


def list_all_components() -> Dict[str, List[str]]:
    """
    Live-introspect and inventory every built-in and custom-registered reusable
    component across the entire animation kit.

    Returns a dictionary mapping each subsystem name to a sorted list of
    unique component identifiers:
      - ``characters``
      - ``front_poses``
      - ``human_actions``
      - ``multi_arm_combos``
      - ``vahanas``
      - ``vahana_attacks``
      - ``weapons``
      - ``anime_fx``
      - ``fx_themes``
      - ``transitions``
      - ``arch_components``
      - ``backdrops``
      - ``sets``
      - ``scene_presets``
      - ``moods``
      - ``sfx``
      - ``war_crowd``
      - ``weapon_summon_styles``
      - ``fist_moves``
      - ``selective_arm_moves``
      - ``emotions``
      - ``kick_moves``
      - ``hit_and_defeat_animations``
      - ``falling_props_and_weapon_breaks``
      - ``arrow_multiply_styles``
      - ``celestial_flight_modes``
      - ``trident_360_moves``
      - ``supported_views``
      - ``kinematic_motion_core``
      - ``pose_blender``
      - ``living_idle_modes``
      - ``sacred_mudras``
      - ``sakuga_anime_fx``
      - ``front_weapon_fx``
      - ``weapon_choreographies``
    """
    chars = set(_discover_builtin_characters().keys()) | set(_CUSTOM_CHARACTERS.keys())
    front_poses = set(_dict_keys_from_module("front_pose_engine", "FRONT_POSES"))
    human_actions = set(_dict_keys_from_module("human_actions", "ACTIONS"))
    multi_arm_combos = set(_dict_keys_from_module("multi_arm_combat", "MULTI_ARM_COMBOS"))
    vahanas = set(_discover_builtin_vahanas().keys()) | set(_CUSTOM_VAHANAS.keys())
    vahana_attacks = set(_dict_keys_from_module("vahana_combat", "VAHANA_ATTACKS"))
    weapons = set(_discover_builtin_weapons().keys()) | set(_CUSTOM_WEAPONS.keys())
    anime_fx = set(_discover_builtin_anime_fx().keys()) | set(_CUSTOM_FX.keys())
    fx_themes = list_fx_themes()
    transitions = set(_discover_builtin_transitions().keys()) | set(_CUSTOM_TRANSITIONS.keys())
    arch_components = (
        set(_dict_keys_from_module("myth_arch_kit", "ARCH_KIT"))
        | set(_CUSTOM_ARCH_COMPONENTS.keys())
    )
    backdrops = (
        set(_dict_keys_from_module("myth_backdrops", "ALL"))
        | set(_CUSTOM_BACKDROPS.keys())
    )
    hdbr = _safe_import("high_detail_backdrop_router")
    if hdbr is not None and callable(getattr(hdbr, "list_all_backdrop_presets", None)):
        try:
            backdrops |= set(str(k) for k in (hdbr.list_all_backdrop_presets() or ()))
        except Exception:
            pass
    sets_list = set(_dict_keys_from_module("sets", "SETS"))
    scene_presets = (
        set(_dict_keys_from_module("scene_composer", "SCENE_PRESETS"))
        | set(_CUSTOM_SCENE_PRESETS.keys())
    )
    moods = set(_dict_keys_from_module("myth_backdrops", "MOODS"))
    acs = _safe_import("anime_color_script_engine")
    if acs is not None and callable(getattr(acs, "list_color_scripts", None)):
        try:
            moods |= set(str(k) for k in (acs.list_color_scripts() or ()))
        except Exception:
            pass
    garments = set(_dict_keys_from_module("garment_engine", "GARMENTS"))
    props = set(_dict_keys_from_module("propslib", "PROPS"))
    sfx_presets = list_sfx()
    war_crowd = set(_discover_builtin_war_crowd().keys())
    weapon_summon_styles = list_weapon_summon_styles()
    fist_moves = list_fist_moves()
    selective_arm_moves = list_selective_arm_moves()
    emotions = list_emotions()
    kick_moves = list_kick_moves()
    hit_and_defeat_animations = list_hit_and_defeat_animations()
    falling_props_and_weapon_breaks = list_falling_props_and_weapon_breaks()
    arrow_multiply_styles = list_arrow_multiply_styles()
    celestial_flight_modes = list_celestial_flight_modes()
    trident_360_moves = list_trident_360_moves()
    views_list = list_supported_views()
    kinematic_primitives = list_kinematic_motion_core()
    pose_blend_easings = list_pose_blender()
    living_idle_modes = list_living_idle_modes()
    sacred_mudras = list_sacred_mudras()
    sakuga_anime_fx = list_sakuga_anime_fx()
    front_weapon_fx = list_front_weapon_fx()
    weapon_choreographies = list_weapon_choreographies()
    fight_recipes = list_fight_recipes()
    martial_movesets = list_martial_movesets()
    eye_acting_presets = list_eye_acting_presets()
    hand_acting_presets = list_hand_acting_presets()
    foreground_framing_presets = list_foreground_framing_presets()
    water_surface_presets = list_water_surface_presets()
    core_modules = list_core_modules()

    return {
        "characters": sorted(chars),
        "front_poses": sorted(front_poses),
        "human_actions": sorted(human_actions),
        "multi_arm_combos": sorted(multi_arm_combos),
        "vahanas": sorted(vahanas),
        "vahana_attacks": sorted(vahana_attacks),
        "weapons": sorted(weapons),
        "anime_fx": sorted(anime_fx),
        "fx_themes": fx_themes,
        "transitions": sorted(transitions),
        "arch_components": sorted(arch_components),
        "backdrops": sorted(backdrops),
        "sets": sorted(sets_list),
        "scene_presets": sorted(scene_presets),
        "moods": sorted(moods),
        "garments": sorted(garments),
        "props": sorted(props),
        "sfx": sfx_presets,
        "war_crowd": sorted(war_crowd),
        "weapon_summon_styles": weapon_summon_styles,
        "fist_moves": fist_moves,
        "selective_arm_moves": selective_arm_moves,
        "emotions": emotions,
        "kick_moves": kick_moves,
        "hit_and_defeat_animations": hit_and_defeat_animations,
        "falling_props_and_weapon_breaks": falling_props_and_weapon_breaks,
        "arrow_multiply_styles": arrow_multiply_styles,
        "celestial_flight_modes": celestial_flight_modes,
        "trident_360_moves": trident_360_moves,
        "supported_views": views_list,
        "kinematic_motion_core": kinematic_primitives,
        "pose_blender": pose_blend_easings,
        "living_idle_modes": living_idle_modes,
        "sacred_mudras": sacred_mudras,
        "sakuga_anime_fx": sakuga_anime_fx,
        "front_weapon_fx": front_weapon_fx,
        "weapon_choreographies": weapon_choreographies,
        "fight_recipes": fight_recipes,
        "martial_movesets": martial_movesets,
        "eye_acting_presets": eye_acting_presets,
        "hand_acting_presets": hand_acting_presets,
        "foreground_framing_presets": foreground_framing_presets,
        "water_surface_presets": water_surface_presets,
        "core_modules": core_modules,
    }


def list_all_components_detailed() -> Dict[str, Dict[str, Dict[str, Any]]]:
    """
    Return rich metadata (source module, category, plugin flag, scale/details)
    for every component discovered across all subsystems.
    """
    detailed: Dict[str, Dict[str, Dict[str, Any]]] = {}

    # Characters
    chars = _discover_builtin_characters()
    char_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in chars.items():
        char_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "is_plugin": False,
        }
    for k, info in _CUSTOM_CHARACTERS.items():
        char_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["characters"] = dict(sorted(char_meta.items()))

    # Simple dict-backed built-in subsystems
    simple_sources = (
        ("front_poses", "front_pose_engine", "FRONT_POSES", "pose"),
        ("human_actions", "human_actions", "ACTIONS", "action"),
        ("multi_arm_combos", "multi_arm_combat", "MULTI_ARM_COMBOS", "combat_combo"),
        ("vahana_attacks", "vahana_combat", "VAHANA_ATTACKS", "vahana_attack"),
        ("sets", "sets", "SETS", "set"),
        ("moods", "myth_backdrops", "MOODS", "mood"),
    )
    for subsys, mod_name, attr_name, cat in simple_sources:
        entries: Dict[str, Dict[str, Any]] = {}
        for k in _dict_keys_from_module(mod_name, attr_name):
            entries[k] = {
                "source": f"{mod_name}.{attr_name}",
                "category": cat,
                "is_plugin": False,
            }
        detailed[subsys] = dict(sorted(entries.items()))

    # Vahanas
    vah_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_vahanas().items():
        vah_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "mount_scale": info["mount_scale"],
            "is_plugin": False,
        }
    for k, info in _CUSTOM_VAHANAS.items():
        vah_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["species_type"],
            "mount_scale": info["mount_scale"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["vahanas"] = dict(sorted(vah_meta.items()))

    # Weapons
    wpn_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_weapons().items():
        wpn_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "is_plugin": False,
        }
    for k, info in _CUSTOM_WEAPONS.items():
        wpn_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["weapons"] = dict(sorted(wpn_meta.items()))

    # Anime & Combat FX
    fx_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_anime_fx().items():
        if k in _CUSTOM_FX:
            continue
        fx_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "is_plugin": False,
        }
    for k, info in _CUSTOM_FX.items():
        fx_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["anime_fx"] = dict(sorted(fx_meta.items()))

    # Universal FX Themes (Beings & Props)
    theme_meta: Dict[str, Dict[str, Any]] = {}
    ufb = _safe_import_universal_fx_binder()
    raw_themes = getattr(ufb, "ENTITY_FX_THEMES", None) if ufb is not None else None
    for k in list_fx_themes():
        entry_val = raw_themes.get(k) if isinstance(raw_themes, dict) else None
        meta_entry: Dict[str, Any] = {
            "source": "universal_fx_binder.ENTITY_FX_THEMES",
            "category": "fx_theme",
            "is_plugin": False,
        }
        if isinstance(entry_val, dict):
            if "description" in entry_val:
                meta_entry["description"] = str(entry_val["description"])
            if "fx" in entry_val:
                meta_entry["fx"] = entry_val["fx"]
        theme_meta[k] = meta_entry
    detailed["fx_themes"] = dict(sorted(theme_meta.items()))

    # Page & Scene Transitions
    tr_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_transitions().items():
        if k in _CUSTOM_TRANSITIONS:
            continue
        tr_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "description": info.get("description", ""),
            "has_composite": callable(info.get("composite_fn")),
            "is_plugin": False,
        }
    for k, info in _CUSTOM_TRANSITIONS.items():
        tr_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "has_composite": callable(info.get("composite_fn")),
            "is_plugin": True,
        }
    detailed["transitions"] = dict(sorted(tr_meta.items()))

    # Architecture components
    arch_meta: Dict[str, Dict[str, Any]] = {}
    mak = _safe_import("myth_arch_kit")
    comp_meta = getattr(mak, "COMPONENT_META", {}) if mak is not None else {}
    for k in _dict_keys_from_module("myth_arch_kit", "ARCH_KIT"):
        if k in _CUSTOM_ARCH_COMPONENTS:
            continue
        cm = comp_meta.get(k, {}) if isinstance(comp_meta, dict) else {}
        arch_meta[k] = {
            "source": "myth_arch_kit.ARCH_KIT",
            "category": cm.get("category", "Architecture"),
            "label": cm.get("label", k.replace("_", " ").title()),
            "is_plugin": False,
        }
    for k, info in _CUSTOM_ARCH_COMPONENTS.items():
        arch_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "label": info["label"],
            "is_plugin": True,
        }
    detailed["arch_components"] = dict(sorted(arch_meta.items()))

    # Backdrops
    bd_meta: Dict[str, Dict[str, Any]] = {}
    for k in _dict_keys_from_module("myth_backdrops", "ALL"):
        if k in _CUSTOM_BACKDROPS:
            continue
        bd_meta[k] = {
            "source": "myth_backdrops.ALL",
            "category": "backdrop",
            "is_plugin": False,
        }
    hdbr = _safe_import("high_detail_backdrop_router")
    if hdbr is not None and callable(getattr(hdbr, "list_all_backdrop_presets", None)):
        try:
            for k in (hdbr.list_all_backdrop_presets() or ()):
                kn = str(k).strip()
                if kn and kn not in bd_meta and kn not in _CUSTOM_BACKDROPS:
                    bd_meta[kn] = {
                        "source": "high_detail_backdrop_router",
                        "category": "high_detail_backdrop",
                        "is_plugin": False,
                    }
        except Exception:
            pass
    for k, info in _CUSTOM_BACKDROPS.items():
        bd_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["backdrops"] = dict(sorted(bd_meta.items()))

    # Color scripts merged into moods
    acs = _safe_import("anime_color_script_engine")
    if acs is not None and callable(getattr(acs, "list_color_scripts", None)):
        try:
            for k in (acs.list_color_scripts() or ()):
                kn = str(k).strip()
                if kn and kn not in detailed.get("moods", {}):
                    detailed.setdefault("moods", {})[kn] = {
                        "source": "anime_color_script_engine",
                        "category": "color_script",
                        "is_plugin": False,
                    }
            detailed["moods"] = dict(sorted(detailed.get("moods", {}).items()))
        except Exception:
            pass

    # Garments & Props
    ge = _safe_import("garment_engine")
    if ge is not None and isinstance(getattr(ge, "GARMENTS", None), dict):
        detailed["garments"] = {
            str(k): {"source": "garment_engine.GARMENTS", "category": "garment", "is_plugin": False}
            for k in sorted(ge.GARMENTS.keys())
        }
    pl = _safe_import("propslib")
    if pl is not None and isinstance(getattr(pl, "PROPS", None), dict):
        detailed["props"] = {
            str(k): {"source": "propslib.PROPS", "category": "prop", "is_plugin": False}
            for k in sorted(pl.PROPS.keys())
        }

    # Scene presets
    sp_meta: Dict[str, Dict[str, Any]] = {}
    sc = _safe_import("scene_composer")
    sc_presets = getattr(sc, "SCENE_PRESETS", {}) if sc is not None else {}
    if isinstance(sc_presets, dict):
        for k, v in sc_presets.items():
            if k in _CUSTOM_SCENE_PRESETS:
                continue
            sp_meta[str(k)] = {
                "source": "scene_composer.SCENE_PRESETS",
                "category": "scene_preset",
                "title": v.get("title", k) if isinstance(v, dict) else str(k),
                "default_mood": v.get("default_mood", "") if isinstance(v, dict) else "",
                "is_plugin": False,
            }
    for k, info in _CUSTOM_SCENE_PRESETS.items():
        pdict = info["preset"]
        sp_meta[k] = {
            "source": "kit_registry.plugin",
            "category": "scene_preset",
            "title": pdict.get("title", k),
            "default_mood": pdict.get("default_mood", ""),
            "is_plugin": True,
        }
    detailed["scene_presets"] = dict(sorted(sp_meta.items()))

    # Audio SFX Presets
    sfx_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_sfx().items():
        if k in _CUSTOM_SFX:
            continue
        sfx_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "description": info.get("description", ""),
            "is_plugin": False,
        }
    for k, info in _CUSTOM_SFX.items():
        sfx_meta[k] = {
            "source": "kit_registry.plugin",
            "category": info["category"],
            "description": info["description"],
            "is_plugin": True,
        }
    detailed["sfx"] = dict(sorted(sfx_meta.items()))

    # War Chariots & Armies
    wc_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_war_crowd().items():
        wc_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "is_plugin": False,
        }
    detailed["war_crowd"] = dict(sorted(wc_meta.items()))

    # Weapon Summon Styles (v23.0.0)
    wss_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_weapon_summon_styles().items():
        wss_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "description": info.get("description", ""),
            "is_plugin": False,
        }
    detailed["weapon_summon_styles"] = dict(sorted(wss_meta.items()))

    # Fist-Fight Moves (v23.0.0)
    fm_meta: Dict[str, Dict[str, Any]] = {}
    for k, info in _discover_builtin_fist_moves().items():
        fm_meta[k] = {
            "source": info["source"],
            "category": info["category"],
            "description": info.get("description", ""),
            "is_plugin": False,
        }
    detailed["fist_moves"] = dict(sorted(fm_meta.items()))
    # v24.0.0 Subsystems
    for subsys_key, discover_fn in (
        ("selective_arm_moves", _discover_builtin_selective_arm_moves),
        ("emotions", _discover_builtin_emotions),
        ("kick_moves", _discover_builtin_kick_moves),
        ("hit_and_defeat_animations", _discover_builtin_hit_and_defeat),
        ("falling_props_and_weapon_breaks", _discover_builtin_falling_props_and_weapon_breaks),
        ("arrow_multiply_styles", _discover_builtin_arrow_multiply_styles),
        ("celestial_flight_modes", _discover_builtin_celestial_flight_modes),
        ("trident_360_moves", _discover_builtin_trident_360_moves),
        ("supported_views", _discover_supported_views),
        ("kinematic_motion_core", _discover_builtin_kinematic_motion_core),
        ("pose_blender", _discover_builtin_pose_blender),
        ("living_idle_modes", _discover_builtin_living_idle_modes),
        ("sacred_mudras", _discover_builtin_sacred_mudras),
        ("sakuga_anime_fx", _discover_builtin_sakuga_anime_fx),
        ("front_weapon_fx", _discover_builtin_front_weapon_fx),
        ("weapon_choreographies", _discover_builtin_weapon_choreographies),
    ):
        sub_meta: Dict[str, Dict[str, Any]] = {}
        for k, info in discover_fn().items():
            sub_meta[k] = {
                "source": info["source"],
                "category": info["category"],
                "description": info.get("description", ""),
                "is_plugin": False,
            }
        detailed[subsys_key] = dict(sorted(sub_meta.items()))

    # Fight-Scene FX Recipes (v56.0.0)
    fr_meta: Dict[str, Dict[str, Any]] = {}
    for k in list_fight_recipes():
        is_plug = k in _CUSTOM_FIGHT_RECIPES
        fr_meta[k] = {
            "source": "kit_registry.plugin" if is_plug else "combat_fx_composer",
            "category": "fight_recipe",
            "is_plugin": is_plug,
        }
    detailed["fight_recipes"] = dict(sorted(fr_meta.items()))

    # v71.0.0 Newly Indexed Subsystems & Core Modules
    for subsys_key, discover_fn in (
        ("martial_movesets", _discover_builtin_martial_movesets),
        ("eye_acting_presets", _discover_builtin_eye_acting_presets),
        ("hand_acting_presets", _discover_builtin_hand_acting_presets),
        ("foreground_framing_presets", _discover_builtin_foreground_framing_presets),
        ("water_surface_presets", _discover_builtin_water_surface_presets),
        ("core_modules", _discover_indexed_core_modules),
    ):
        sub_meta: Dict[str, Dict[str, Any]] = {}
        for k, info in discover_fn().items():
            entry: Dict[str, Any] = {
                "source": info["source"],
                "category": info["category"],
                "description": info.get("description", ""),
                "is_plugin": False,
            }
            if "canonical_status" in info:
                entry["canonical_status"] = info["canonical_status"]
            if "canonical_module" in info:
                entry["canonical_module"] = info["canonical_module"]
            sub_meta[k] = entry
        detailed[subsys_key] = dict(sorted(sub_meta.items()))

    return detailed


# ---------------------------------------------------------------------------
# 2. Clean Plugin Registration & Retrieval API
# ---------------------------------------------------------------------------
def register_character(
    name: str,
    builder_fn: Callable[..., Any],
    *,
    category: str = "custom",
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom character builder function without editing core kit files.

    Example (5 lines)::

        import kit_registry as kr
        def my_sage(uid="sg", em="calm", view="front", facing=1, **kw):
            ...
        kr.register_character("agastya_muni", my_sage)
        builder = kr.get_character("agastya_muni")
    """
    key = _norm_key(name)
    if not callable(builder_fn):
        raise TypeError(f"builder_fn for character '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_CHARACTERS:
            raise ValueError(f"Custom character '{key}' is already registered.")
        if key in {_norm_key(k) for k in _discover_builtin_characters().keys()}:
            raise ValueError(
                f"Built-in character '{key}' already exists; pass overwrite=True to override."
            )
    _CUSTOM_CHARACTERS[key] = {
        "builder": builder_fn,
        "category": str(category or "custom"),
        "description": str(description or ""),
    }
    return builder_fn


def get_character(name: str) -> Callable[..., Any]:
    """
    Retrieve a character builder callable by name.
    Checks custom-registered characters first, then all built-in canon modules
    (myth_gods, myth_devi, myth_shakti, myth_deva, myth_asura, myth_cast,
    myth_beings, myth_indra, myth_kubera, myth_court_extra, myth_ep2).
    """
    key = _norm_key(name)
    if key in _CUSTOM_CHARACTERS:
        return _CUSTOM_CHARACTERS[key]["builder"]
    builtins = _discover_builtin_characters()
    if key in builtins:
        return builtins[key]["builder"]
    raise KeyError(
        f"Character '{name}' not found. "
        f"Available count: {len(builtins) + len(_CUSTOM_CHARACTERS)}. "
        "Use list_all_components()['characters'] to inspect available names."
    )


def register_arch_component(
    name: str,
    draw_fn: Callable[..., Any],
    category: str = "custom",
    *,
    label: Optional[str] = None,
    bbox: Optional[Tuple[int, int, int, int]] = None,
    card_tone: str = DEFAULT_CARD_TONE,
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom architectural or environment prop component.
    Automatically syncs into ``myth_arch_kit.ARCH_KIT`` (and ``COMPONENT_META``)
    whenever ``myth_arch_kit`` is loaded or importable.
    """
    key = _norm_key(name)
    if not callable(draw_fn):
        raise TypeError(f"draw_fn for arch component '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_ARCH_COMPONENTS:
            raise ValueError(f"Custom arch component '{key}' is already registered.")
        if key in {_norm_key(k) for k in _dict_keys_from_module("myth_arch_kit", "ARCH_KIT")}:
            raise ValueError(
                f"Built-in arch component '{key}' already exists; pass overwrite=True to override."
            )

    clean_label = label or key.replace("_", " ").title()
    clean_bbox = bbox if bbox is not None else (-120, -240, 240, 250)

    _CUSTOM_ARCH_COMPONENTS[key] = {
        "draw_fn": draw_fn,
        "category": str(category or "custom"),
        "label": clean_label,
        "bbox": clean_bbox,
        "card_tone": str(card_tone or DEFAULT_CARD_TONE),
    }

    mak = _safe_import("myth_arch_kit")
    if mak is not None:
        arch_kit = getattr(mak, "ARCH_KIT", None)
        if isinstance(arch_kit, dict):
            _record_sync("arch_components", key, arch_kit, key in arch_kit, arch_kit.get(key))
            arch_kit[key] = draw_fn
        comp_meta = getattr(mak, "COMPONENT_META", None)
        if isinstance(comp_meta, dict):
            _record_sync("arch_components", key, comp_meta, key in comp_meta, comp_meta.get(key))
            comp_meta[key] = {
                "category": str(category or "custom"),
                "label": clean_label,
                "bbox": clean_bbox,
                "card_tone": str(card_tone or DEFAULT_CARD_TONE),
            }

    return draw_fn


def get_arch_component(name: str) -> Callable[..., Any]:
    """Retrieve a custom or built-in architecture/prop draw function."""
    key = _norm_key(name)
    if key in _CUSTOM_ARCH_COMPONENTS:
        return _CUSTOM_ARCH_COMPONENTS[key]["draw_fn"]
    mak = _safe_import("myth_arch_kit")
    if mak is not None and isinstance(getattr(mak, "ARCH_KIT", None), dict):
        if key in mak.ARCH_KIT:
            return mak.ARCH_KIT[key]
    raise KeyError(
        f"Arch component '{name}' not found. "
        "Use list_all_components()['arch_components'] to inspect available names."
    )


def register_scene_preset(
    name: str,
    preset_dict: Dict[str, Any],
    *,
    overwrite: bool = True,
) -> Dict[str, Any]:
    """
    Register a custom scene preset dictionary.
    Automatically syncs into ``scene_composer.SCENE_PRESETS`` whenever
    ``scene_composer`` is loaded or importable.
    """
    key = _norm_key(name)
    if not isinstance(preset_dict, dict):
        raise TypeError(f"preset_dict for scene preset '{key}' must be a dict.")
    if not overwrite:
        if key in _CUSTOM_SCENE_PRESETS:
            raise ValueError(f"Custom scene preset '{key}' is already registered.")
        if key in {_norm_key(k) for k in _dict_keys_from_module("scene_composer", "SCENE_PRESETS")}:
            raise ValueError(
                f"Built-in scene preset '{key}' already exists; pass overwrite=True to override."
            )

    raw_ground_y = preset_dict.get("ground_y_ratio", 0.75)
    if isinstance(raw_ground_y, bool):
        raise ValueError(
            f"ground_y_ratio for scene preset '{key}' must be finite and in (0, 1), got {raw_ground_y}."
        )
    try:
        ground_y_val = float(raw_ground_y)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"ground_y_ratio for scene preset '{key}' must be finite and in (0, 1), got {raw_ground_y}."
        ) from exc
    if not math.isfinite(ground_y_val) or not (0.0 < ground_y_val < 1.0):
        raise ValueError(
            f"ground_y_ratio for scene preset '{key}' must be finite and in (0, 1), got {raw_ground_y}."
        )

    normalized_preset = {
        "title": preset_dict.get("title", key.replace("_", " ").title()),
        "default_mood": preset_dict.get("default_mood", "golden_hour"),
        "ground_style": preset_dict.get("ground_style", "stone"),
        "default_weather": preset_dict.get("default_weather", "none"),
        "description": preset_dict.get("description", f"Custom scene preset '{key}'."),
        **preset_dict,
        "ground_y_ratio": ground_y_val,
    }

    _CUSTOM_SCENE_PRESETS[key] = {"preset": normalized_preset}

    sc = _safe_import("scene_composer")
    if sc is not None and isinstance(getattr(sc, "SCENE_PRESETS", None), dict):
        presets = sc.SCENE_PRESETS
        _record_sync("scene_presets", key, presets, key in presets, presets.get(key))
        presets[key] = dict(normalized_preset)

    return dict(normalized_preset)


def get_scene_preset(name: str) -> Dict[str, Any]:
    """Retrieve a custom or built-in scene preset dictionary."""
    key = _norm_key(name)
    if key in _CUSTOM_SCENE_PRESETS:
        return dict(_CUSTOM_SCENE_PRESETS[key]["preset"])
    sc = _safe_import("scene_composer")
    if sc is not None and isinstance(getattr(sc, "SCENE_PRESETS", None), dict):
        if key in sc.SCENE_PRESETS:
            return dict(sc.SCENE_PRESETS[key])
    raise KeyError(
        f"Scene preset '{name}' not found. "
        "Use list_all_components()['scene_presets'] to inspect available names."
    )


def register_vahana(
    name: str,
    draw_fn: Callable[..., Any],
    mount_scale: float = 1.22,
    *,
    species_type: str = "quadruped",
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom vahana (divine mount) draw function and mount scale rule.
    Automatically syncs into ``myth_vahana.MOUNTS`` and ``MOUNT_SCALE_RULES``
    in ``vahana_motion``, ``vahana_combat``, and ``animal_motion`` when available.
    """
    key = _norm_key(name)
    if not callable(draw_fn):
        raise TypeError(f"draw_fn for vahana '{key}' must be callable.")
    if isinstance(mount_scale, bool):
        raise ValueError(f"mount_scale for vahana '{key}' must be positive and finite, got {mount_scale}.")
    try:
        scale_val = float(mount_scale)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"mount_scale for vahana '{key}' must be positive and finite, got {mount_scale!r}.") from exc
    if not math.isfinite(scale_val) or scale_val <= 0:
        raise ValueError(f"mount_scale for vahana '{key}' must be positive and finite, got {mount_scale}.")
    if not overwrite:
        if key in _CUSTOM_VAHANAS:
            raise ValueError(f"Custom vahana '{key}' is already registered.")
        builtin_vahanas = {_norm_key(k) for k in _discover_builtin_vahanas().keys()}
        if key in builtin_vahanas or key in _VAHANA_MOUNT_ALIASES or key in _VAHANA_SCALE_ALIASES:
            raise ValueError(
                f"Built-in vahana '{key}' already exists; pass overwrite=True to override."
            )

    _CUSTOM_VAHANAS[key] = {
        "draw_fn": draw_fn,
        "mount_scale": scale_val,
        "species_type": str(species_type or "quadruped"),
        "description": str(description or ""),
    }

    mv = _safe_import("myth_vahana")
    if mv is not None and isinstance(getattr(mv, "MOUNTS", None), dict):
        mounts = mv.MOUNTS
        _record_sync("vahanas", key, mounts, key in mounts, mounts.get(key))
        mounts[key] = draw_fn

    for mod_name in ("vahana_motion", "vahana_combat", "animal_motion"):
        mod = _safe_import(mod_name)
        rules = getattr(mod, "MOUNT_SCALE_RULES", None) if mod is not None else None
        if isinstance(rules, dict):
            _record_sync("vahanas", key, rules, key in rules, rules.get(key))
            rules[key] = scale_val

    if isinstance(MOUNT_SCALE_RULES, dict):
        _record_sync("vahanas", key, MOUNT_SCALE_RULES, key in MOUNT_SCALE_RULES, MOUNT_SCALE_RULES.get(key))
        MOUNT_SCALE_RULES[key] = scale_val

    return draw_fn


def get_vahana(name: str) -> Callable[..., Any]:
    """
    Retrieve a custom or built-in vahana draw callable.
    Supports canonical Sanskrit & English aliases including ``simha`` (lion),
    ``mayura`` (peacock), ``mesha`` (ram), and ``varaha`` (myth_beings.varaha).
    """
    key = _norm_key(name)
    if key in _CUSTOM_VAHANAS:
        return _CUSTOM_VAHANAS[key]["draw_fn"]
    resolved = _resolve_builtin_vahana_builder(key)
    if callable(resolved):
        return resolved
    raise KeyError(
        f"Vahana '{name}' not found. "
        "Use list_all_components()['vahanas'] to inspect available names."
    )


def get_vahana_mount_scale(name: str, default: float = 1.22) -> float:
    """
    Return the calibrated rider-to-mount scale factor for a vahana,
    delegating directly to ``vahana_motion.MOUNT_SCALE_RULES`` (with alias resolution).
    """
    key = _norm_key(name)
    if key in _CUSTOM_VAHANAS:
        return float(_CUSTOM_VAHANAS[key]["mount_scale"])
    vm = _safe_import("vahana_motion")
    rules = getattr(vm, "MOUNT_SCALE_RULES", None) if vm is not None else None
    if not isinstance(rules, dict):
        rules = MOUNT_SCALE_RULES
    if key in rules:
        return float(rules[key])
    vm_aliases = getattr(vm, "_MOUNT_SCALE_ALIASES", None) if vm is not None else None
    if isinstance(vm_aliases, dict) and key in vm_aliases:
        canonical = vm_aliases[key]
        if canonical in rules:
            return float(rules[canonical])
    canonical = _VAHANA_SCALE_ALIASES.get(key)
    if canonical and canonical in rules:
        return float(rules[canonical])
    if isinstance(default, bool):
        return 0.62
    try:
        d_val = float(default)
        return d_val if (math.isfinite(d_val) and d_val > 0.0) else 0.62
    except (TypeError, ValueError):
        return 0.62


def register_weapon(
    name: str,
    draw_fn: Callable[..., Any],
    category: str = "blade",
    *,
    family: Optional[str] = None,
    profile: Optional[Dict[str, Any]] = None,
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom weapon draw/animation function under a weapon category
    (e.g. ``"blade"``, ``"polearm"``, ``"archery"``, ``"chakra"``, ``"blunt_vajra"``,
    ``"sacred"``, or ``"projectile"``).

    Populates BOTH ``_CUSTOM_WEAPONS`` AND syncs cleanly into ``weapon_families``
    so ``get_weapon()``, ``weapon_families.get_weapon_profile()``, and
    ``render_weapon_family_fx()`` stay 100% unified.
    """
    key = _norm_key(name)
    if not callable(draw_fn):
        raise TypeError(f"draw_fn for weapon '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_WEAPONS:
            raise ValueError(f"Custom weapon '{key}' is already registered.")
        if key in {_norm_key(k) for k in _discover_builtin_weapons().keys()}:
            raise ValueError(
                f"Built-in weapon '{key}' already exists; pass overwrite=True to override."
            )

    clean_category = str(category or "blade")
    fam_key = _resolve_weapon_family_key(family or clean_category)
    wf_profile: Dict[str, Any] = dict(profile or {})
    if description and "lore" not in wf_profile:
        wf_profile["lore"] = str(description)
    synced_profile = _sync_weapon_into_families(key, fam_key, wf_profile)

    _CUSTOM_WEAPONS[key] = {
        "draw_fn": draw_fn,
        "category": clean_category,
        "family": fam_key,
        "description": str(description or ""),
        "profile": dict(synced_profile) if isinstance(synced_profile, dict) else wf_profile,
    }
    return draw_fn


def unregister_weapon(name: str) -> bool:
    """Remove a custom-registered weapon and roll back its ``weapon_families`` sync."""
    return unregister_plugin("weapons", name)


def get_weapon(name: str) -> Any:
    """
    Retrieve a custom weapon draw function or a built-in weapon move/spec
    across all 6 ``weapon_*`` modules and ``projectile_engine``.
    """
    key = _norm_key(name)
    if key in _CUSTOM_WEAPONS:
        return _CUSTOM_WEAPONS[key]["draw_fn"]
    builtins = _discover_builtin_weapons()
    if key in builtins:
        return builtins[key]["entry"]
    raise KeyError(
        f"Weapon '{name}' not found. "
        "Use list_all_components()['weapons'] to inspect available names."
    )


def register_fx(
    name: str,
    fn: Callable[..., str],
    category: str = "anime_fx",
    *,
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., str]:
    """
    Register a custom anime or combat visual effect callable at runtime.
    Automatically forwards registration to ``anime_fx_engine.register_anime_fx``
    whenever ``anime_fx_engine`` is available.
    """
    key = _norm_key(name)
    if not callable(fn):
        raise TypeError(f"fn for fx '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_FX:
            raise ValueError(f"Custom fx '{key}' is already registered.")
        if key in {_norm_key(k) for k in _discover_builtin_anime_fx().keys()}:
            raise ValueError(
                f"Built-in fx '{key}' already exists; pass overwrite=True to override."
            )

    clean_category = str(category or "anime_fx")
    clean_description = str(description or "")

    _CUSTOM_FX[key] = {
        "fn": fn,
        "category": clean_category,
        "description": clean_description,
    }

    afe = _safe_import_anime_fx_engine()
    if afe is not None:
        # Snapshot any dict-backed registry on anime_fx_engine for clean rollback
        for attr_name in ("ANIME_FX_REGISTRY", "ANIME_FX", "FX_REGISTRY", "REGISTRY"):
            reg = getattr(afe, attr_name, None)
            if isinstance(reg, dict):
                _record_sync("anime_fx", key, reg, key in reg, reg.get(key))

        reg_fn = getattr(afe, "register_anime_fx", None)
        if callable(reg_fn):
            try:
                sig = inspect.signature(reg_fn)
                params = sig.parameters
                accepts_var_kw = any(
                    p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
                )
                extra_kw: Dict[str, Any] = {}
                if accepts_var_kw or "category" in params:
                    extra_kw["category"] = clean_category
                if accepts_var_kw or "description" in params:
                    extra_kw["description"] = clean_description
                if accepts_var_kw or "overwrite" in params:
                    extra_kw["overwrite"] = overwrite
                reg_fn(key, fn, **extra_kw)
            except Exception:
                # Fallback: minimal positional call if signature inspection didn't match
                try:
                    reg_fn(key, fn)
                except Exception:
                    pass

    return fn


def unregister_fx(name: str) -> bool:
    """
    Remove a custom-registered FX plugin and roll back any live sync into
    ``anime_fx_engine``. Returns True if a plugin was removed, False otherwise.
    """
    key = _norm_key(name)
    snap = _SYNCED_SNAPSHOTS.get(("anime_fx", key))
    had_any_prior = bool(snap and any(had_prior for _, had_prior, _ in snap.values()))
    removed = unregister_plugin("anime_fx", name)
    if removed and not had_any_prior:
        try:
            afe = _safe_import_anime_fx_engine()
            if afe is not None:
                reg = getattr(afe, "ANIME_FX_REGISTRY", None)
                if isinstance(reg, dict):
                    reg.pop(key, None)
        except Exception:
            pass
    return removed


def get_fx(name: str) -> Optional[Callable[..., str]]:
    """
    Retrieve a custom or built-in anime/combat FX callable by name.
    Checks custom-registered FX plugins first, then ``anime_fx_engine`` and
    ``combat_front_fx``. Returns ``None`` if not found.
    """
    if not isinstance(name, str) or not name.strip():
        return None
    try:
        key = _norm_key(name)
    except ValueError:
        return None
    if key in _CUSTOM_FX:
        return _CUSTOM_FX[key]["fn"]
    builtins = _discover_builtin_anime_fx()
    entry = builtins.get(key)
    if entry is not None and callable(entry.get("fn")):
        return entry["fn"]
    fw = _safe_import_optional("front_weapon_fx")
    if fw is not None:
        fw_fn = getattr(fw, key, None)
        if callable(fw_fn):
            return fw_fn
        for attr_name in ("FRONT_WEAPON_FX", "FRONT_FX", "FX_REGISTRY", "REGISTRY"):
            reg = getattr(fw, attr_name, None)
            if isinstance(reg, dict) and key in reg:
                val = reg[key]
                if callable(val):
                    return val
                if isinstance(val, dict) and callable(val.get("fn")):
                    return val["fn"]
    return None


def register_transition(
    name: str,
    svg_fn: Callable[..., str],
    composite_fn: Optional[Callable[..., Any]] = None,
    *,
    category: str = "custom",
    description: str = "",
    overwrite: bool = True,
) -> Dict[str, Any]:
    """
    Register a custom page or scene transition at runtime without editing core files.
    Automatically forwards registration to ``page_transitions.register_transition``
    (and syncs ``page_transitions.TRANSITION_REGISTRY``) whenever ``page_transitions``
    is available.
    """
    key = _norm_key(name)
    if not callable(svg_fn):
        raise TypeError(f"svg_fn for transition '{key}' must be callable.")
    if composite_fn is not None and not callable(composite_fn):
        raise TypeError(f"composite_fn for transition '{key}' must be callable or None.")
    if not overwrite:
        if key in _CUSTOM_TRANSITIONS:
            raise ValueError(f"Custom transition '{key}' is already registered.")
        if key in {_norm_key(k) for k in _discover_builtin_transitions().keys()}:
            raise ValueError(
                f"Built-in transition '{key}' already exists; pass overwrite=True to override."
            )

    clean_category = str(category or "custom")
    clean_description = str(description or "")

    entry: Dict[str, Any] = {
        "name": key,
        "svg_fn": svg_fn,
        "composite_fn": composite_fn,
        "category": clean_category,
        "description": clean_description,
        "source": "kit_registry.plugin",
        "is_plugin": True,
    }
    _CUSTOM_TRANSITIONS[key] = entry

    pt = _safe_import_page_transitions()
    if pt is not None:
        # Snapshot any dict-backed registry on page_transitions for clean rollback
        for attr_name in ("TRANSITION_REGISTRY", "TRANSITIONS", "PAGE_TRANSITIONS", "REGISTRY"):
            reg = getattr(pt, attr_name, None)
            if isinstance(reg, dict):
                _record_sync("transitions", key, reg, key in reg, reg.get(key))

        reg_fn = getattr(pt, "register_transition", None)
        synced_via_fn = False
        if callable(reg_fn):
            try:
                sig = inspect.signature(reg_fn)
                params = sig.parameters
                accepts_var_kw = any(
                    p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
                )
                extra_kw: Dict[str, Any] = {}
                if accepts_var_kw or "composite_fn" in params:
                    extra_kw["composite_fn"] = composite_fn
                if accepts_var_kw or "category" in params:
                    extra_kw["category"] = clean_category
                if accepts_var_kw or "description" in params:
                    extra_kw["description"] = clean_description
                if accepts_var_kw or "overwrite" in params:
                    extra_kw["overwrite"] = overwrite
                reg_fn(key, svg_fn, **extra_kw)
                synced_via_fn = True
            except Exception:
                # Fallback: minimal positional call if signature inspection didn't match
                try:
                    reg_fn(key, svg_fn, composite_fn)
                    synced_via_fn = True
                except Exception:
                    try:
                        reg_fn(key, svg_fn)
                        synced_via_fn = True
                    except Exception:
                        pass

        if not synced_via_fn:
            reg = getattr(pt, "TRANSITION_REGISTRY", None)
            if isinstance(reg, dict):
                reg[key] = dict(entry)

    return dict(entry)


def unregister_transition(name: str) -> bool:
    """
    Remove a custom-registered transition plugin and roll back any live sync into
    ``page_transitions.TRANSITION_REGISTRY``. Returns True if a plugin was removed,
    False otherwise.
    """
    key = _norm_key(name)
    snap = _SYNCED_SNAPSHOTS.get(("transitions", key))
    had_any_prior = bool(snap and any(had_prior for _, had_prior, _ in snap.values()))
    removed = unregister_plugin("transitions", name)
    if removed and not had_any_prior:
        try:
            pt = _safe_import_page_transitions()
            if pt is not None:
                reg = getattr(pt, "TRANSITION_REGISTRY", None)
                if isinstance(reg, dict):
                    reg.pop(key, None)
        except Exception:
            pass
    return removed


def get_transition(name: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a custom or built-in page/scene transition entry dictionary by name.
    Checks custom-registered transition plugins first, then ``page_transitions``.
    Returns ``None`` if not found.
    """
    if not isinstance(name, str) or not name.strip():
        return None
    try:
        key = _norm_key(name)
    except ValueError:
        return None
    if key in _CUSTOM_TRANSITIONS:
        return dict(_CUSTOM_TRANSITIONS[key])
    builtins = _discover_builtin_transitions()
    entry = builtins.get(key)
    if entry is not None:
        return dict(entry)
    return None


def list_sfx() -> List[str]:
    """
    Return a sorted list of all discovered built-in ``sfx_mixer`` presets
    and custom-registered SFX plugin names.
    """
    return sorted(set(_discover_builtin_sfx().keys()) | set(_CUSTOM_SFX.keys()))


def register_sfx(
    name: str,
    fn: Callable[..., Any],
    category: str = "sfx",
    *,
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom procedural audio SFX generator callable at runtime.
    Automatically forwards registration to ``sfx_mixer.register_sfx`` (or
    ``sfx_mixer.SFX_REGISTRY`` / ``SFX_PRESETS``) whenever ``sfx_mixer`` is available.
    """
    key = _norm_key(name)
    if not callable(fn):
        raise TypeError(f"fn for sfx '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_SFX:
            raise ValueError(f"Custom sfx '{key}' is already registered.")
        if key in {_norm_key(k) for k in _discover_builtin_sfx().keys()}:
            raise ValueError(
                f"Built-in sfx '{key}' already exists; pass overwrite=True to override."
            )

    clean_category = str(category or "sfx")
    clean_description = str(description or "")

    _CUSTOM_SFX[key] = {
        "fn": fn,
        "category": clean_category,
        "description": clean_description,
    }

    sm = _safe_import_sfx_mixer()
    if sm is not None:
        for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS", "PRESETS", "REGISTRY"):
            reg = getattr(sm, attr_name, None)
            if isinstance(reg, dict):
                _record_sync("sfx", key, reg, key in reg, reg.get(key))

        reg_fn = getattr(sm, "register_sfx", None)
        synced_via_fn = False
        if callable(reg_fn):
            try:
                sig = inspect.signature(reg_fn)
                params = sig.parameters
                accepts_var_kw = any(
                    p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
                )
                extra_kw: Dict[str, Any] = {}
                if accepts_var_kw or "category" in params:
                    extra_kw["category"] = clean_category
                if accepts_var_kw or "description" in params:
                    extra_kw["description"] = clean_description
                if accepts_var_kw or "overwrite" in params:
                    extra_kw["overwrite"] = overwrite
                reg_fn(key, fn, **extra_kw)
                synced_via_fn = True
            except Exception:
                try:
                    reg_fn(key, fn)
                    synced_via_fn = True
                except Exception:
                    pass

        if not synced_via_fn:
            for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS"):
                reg = getattr(sm, attr_name, None)
                if isinstance(reg, dict):
                    reg[key] = fn
                    break

    return fn


def unregister_sfx(name: str) -> bool:
    """
    Remove a custom-registered SFX plugin and roll back any live sync into
    ``sfx_mixer``. Returns True if a plugin was removed, False otherwise.
    """
    key = _norm_key(name)
    snap = _SYNCED_SNAPSHOTS.get(("sfx", key))
    had_any_prior = bool(snap and any(had_prior for _, had_prior, _ in snap.values()))
    removed = unregister_plugin("sfx", name)
    if removed and not had_any_prior:
        try:
            sm = _safe_import_sfx_mixer()
            if sm is not None:
                for attr_name in ("SFX_LIBRARY", "SFX_REGISTRY", "SFX_PRESETS", "PRESETS", "REGISTRY"):
                    reg = getattr(sm, attr_name, None)
                    if isinstance(reg, dict):
                        reg.pop(key, None)
        except Exception:
            pass
    return removed


def get_sfx(name: str) -> Optional[Callable[..., Any]]:
    """
    Retrieve a custom or built-in procedural audio SFX callable by name.
    Checks custom-registered SFX plugins first, then ``sfx_mixer``.
    Returns ``None`` if not found.
    """
    if not isinstance(name, str) or not name.strip():
        return None
    try:
        key = _norm_key(name)
    except ValueError:
        return None
    if key in _CUSTOM_SFX:
        return _CUSTOM_SFX[key]["fn"]
    builtins = _discover_builtin_sfx()
    entry = builtins.get(key)
    if entry is not None and callable(entry.get("fn")):
        return entry["fn"]
    return None


def register_backdrop(
    name: str,
    draw_fn: Callable[..., Any],
    category: str = "backdrop",
    *,
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., Any]:
    """
    Register a custom mythological backdrop generator callable at runtime.
    Automatically syncs into ``myth_backdrops.ALL`` whenever ``myth_backdrops``
    is loaded or importable.
    """
    key = _norm_key(name)
    if not callable(draw_fn):
        raise TypeError(f"draw_fn for backdrop '{key}' must be callable.")
    if not overwrite:
        if key in _CUSTOM_BACKDROPS:
            raise ValueError(f"Custom backdrop '{key}' is already registered.")
        if key in {_norm_key(k) for k in _dict_keys_from_module("myth_backdrops", "ALL")}:
            raise ValueError(
                f"Built-in backdrop '{key}' already exists; pass overwrite=True to override."
            )

    _CUSTOM_BACKDROPS[key] = {
        "draw_fn": draw_fn,
        "category": str(category or "backdrop"),
        "description": str(description or ""),
    }

    mb = _safe_import("myth_backdrops")
    if mb is not None:
        mb_all = getattr(mb, "ALL", None)
        if isinstance(mb_all, dict):
            _record_sync("backdrops", key, mb_all, key in mb_all, mb_all.get(key))
            mb_all[key] = draw_fn

    return draw_fn


def get_backdrop(name: str) -> Callable[..., Any]:
    """Retrieve a custom or built-in mythological backdrop draw function."""
    key = _norm_key(name)
    if key in _CUSTOM_BACKDROPS:
        return _CUSTOM_BACKDROPS[key]["draw_fn"]
    hdbr = _safe_import("high_detail_backdrop_router")
    if hdbr is not None and callable(getattr(hdbr, "list_all_backdrop_presets", None)):
        if key in set(hdbr.list_all_backdrop_presets() or ()):
            def _hdbr_backdrop_fn(width: int = 1280, height: int = 720, _k: str = key, **kw: Any) -> str:
                w_val = kw.pop("w", width)
                h_val = kw.pop("h", height)
                kw.pop("mood", None)
                return hdbr.build_high_detail_backdrop_svg(_k, width=w_val, height=h_val, **kw)
            return _hdbr_backdrop_fn
    mb = _safe_import("myth_backdrops")
    if mb is not None and isinstance(getattr(mb, "ALL", None), dict):
        if key in mb.ALL:
            return mb.ALL[key]
    raise KeyError(
        f"Backdrop '{name}' not found. "
        "Use list_all_components()['backdrops'] to inspect available names."
    )


def unregister_backdrop(name: str) -> bool:
    """
    Remove a custom-registered backdrop plugin and roll back any live sync into
    ``myth_backdrops.ALL``. Returns True if a plugin was removed, False otherwise.
    """
    return unregister_plugin("backdrops", name)


# ---------------------------------------------------------------------------
# 3. Plugin Lifecycle & Inspection Utilities
# ---------------------------------------------------------------------------
def list_custom_plugins() -> Dict[str, List[str]]:
    """Return a mapping of extensible subsystems to currently registered custom plugin names."""
    return {
        "characters": sorted(_CUSTOM_CHARACTERS.keys()),
        "arch_components": sorted(_CUSTOM_ARCH_COMPONENTS.keys()),
        "scene_presets": sorted(_CUSTOM_SCENE_PRESETS.keys()),
        "vahanas": sorted(_CUSTOM_VAHANAS.keys()),
        "weapons": sorted(_CUSTOM_WEAPONS.keys()),
        "anime_fx": sorted(_CUSTOM_FX.keys()),
        "transitions": sorted(_CUSTOM_TRANSITIONS.keys()),
        "sfx": sorted(_CUSTOM_SFX.keys()),
        "backdrops": sorted(_CUSTOM_BACKDROPS.keys()),
    }


def unregister_plugin(subsystem: str, name: str) -> bool:
    """
    Remove a custom-registered plugin and roll back any live sync into core kit dicts.
    Returns True if a plugin was removed, False otherwise.
    """
    key = _norm_key(name)
    stores = {
        "characters": _CUSTOM_CHARACTERS,
        "arch_components": _CUSTOM_ARCH_COMPONENTS,
        "scene_presets": _CUSTOM_SCENE_PRESETS,
        "vahanas": _CUSTOM_VAHANAS,
        "weapons": _CUSTOM_WEAPONS,
        "anime_fx": _CUSTOM_FX,
        "transitions": _CUSTOM_TRANSITIONS,
        "sfx": _CUSTOM_SFX,
        "backdrops": _CUSTOM_BACKDROPS,
    }
    store = stores.get(subsystem)
    if store is None:
        raise ValueError(f"Unknown extensible subsystem '{subsystem}'. Choose from {sorted(stores.keys())}.")
    removed = store.pop(key, None) is not None
    if removed:
        _rollback_sync(subsystem, key)
    return removed


def clear_custom_plugins() -> None:
    """Remove all custom plugins and restore any synced core kit registries."""
    for subsys, store in (
        ("characters", _CUSTOM_CHARACTERS),
        ("arch_components", _CUSTOM_ARCH_COMPONENTS),
        ("scene_presets", _CUSTOM_SCENE_PRESETS),
        ("vahanas", _CUSTOM_VAHANAS),
        ("weapons", _CUSTOM_WEAPONS),
        ("anime_fx", _CUSTOM_FX),
        ("transitions", _CUSTOM_TRANSITIONS),
        ("sfx", _CUSTOM_SFX),
        ("backdrops", _CUSTOM_BACKDROPS),
    ):
        for key in list(store.keys()):
            store.pop(key, None)
            _rollback_sync(subsys, key)


def summary_report(include_samples: bool = True) -> str:
    """
    Generate a clean human-readable count summary of every extensible subsystem
    discovered across the animation kit.
    """
    inventory = list_all_components()
    plugins = list_custom_plugins()
    total_components = sum(len(items) for items in inventory.values())
    total_plugins = sum(len(items) for items in plugins.values())
    kit_modules = discover_kit_modules()

    labels = (
        ("characters", "Characters (Gods/Devis/Devas/Asuras/Cast)"),
        ("front_poses", "Front Combat Poses"),
        ("human_actions", "Human & Devotional Actions"),
        ("multi_arm_combos", "Multi-Arm Combat Combos"),
        ("vahanas", "Vahanas (Divine Mounts & Scales)"),
        ("vahana_attacks", "Vahana Combat Attacks"),
        ("weapons", "Weapons & Projectiles (6 Modules + PE)"),
        ("anime_fx", "Anime & Combat FX"),
        ("fx_themes", "Universal FX Themes (Beings & Props)"),
        ("transitions", "Page & Scene Transitions"),
        ("arch_components", "Architecture & Environment Components"),
        ("backdrops", "Mythological Backdrops"),
        ("sets", "Reusable Scene Sets"),
        ("scene_presets", "Scene Composer Presets"),
        ("moods", "Lighting & Atmosphere Moods"),
        ("sfx", "Audio SFX Presets"),
        ("war_crowd", "War Chariots & Armies"),
        ("weapon_summon_styles", "Weapon Summon Styles"),
        ("fist_moves", "Fist-Fight Moves (Malla-Yuddha)"),
        ("selective_arm_moves", "Selective Multi-Arm Modes"),
        ("emotions", "Emotion Morph Presets"),
        ("kick_moves", "Leg Kick Combat Moves"),
        ("hit_and_defeat_animations", "Hit-Reaction & Defeat Animations"),
        ("falling_props_and_weapon_breaks", "Falling Props & Weapon Breaks"),
        ("arrow_multiply_styles", "Multiplying Arrow Styles"),
        ("celestial_flight_modes", "Celestial Flight Modes (3-View)"),
        ("trident_360_moves", "Trident 360° Combat Moves (3-View)"),
        ("supported_views", "Supported Camera Views (3-View Parity)"),
        ("kinematic_motion_core", "Kinematic Motion Core Primitives"),
        ("pose_blender", "Pose Blender Easings (Fluid Pose Blend)"),
        ("living_idle_modes", "Living Idle Animation Modes"),
        ("sacred_mudras", "Sacred Hand Mudras (Iconographic)"),
        ("sakuga_anime_fx", "Sakuga Anime FX (v30.0.0 Studio)"),
        ("front_weapon_fx", "Front-View Weapon FX (v37.0.0)"),
        ("weapon_choreographies", "Weapon Choreographies (v37.0.0)"),
        ("fight_recipes", "Fight-Scene FX Recipes (v56.0.0)"),
        ("martial_movesets", "Shastra Vidya Martial Movesets"),
        ("eye_acting_presets", "Anime Eye-Acting Cinema Presets"),
        ("hand_acting_presets", "Anime Hand-Acting Cinema Presets"),
        ("foreground_framing_presets", "Foreground Depth Framing Presets"),
        ("water_surface_presets", "Water Reflection Physics Presets"),
        ("core_modules", "Indexed Core Modules (CANONICAL_MAP)"),
    )

    lines: List[str] = [
        f"Indian Mythology Animation Kit — Extensibility Registry (v{KIT_VERSION})",
        "=" * 72,
        f"Kit Directory Modules : {len(kit_modules)} Python modules",
        f"Total Components      : {total_components} ({total_components - total_plugins} built-in, {total_plugins} custom plugins)",
        f"Supported Views       : {', '.join(SUPPORTED_VIEWS)} (full 3-view parity)",
        "-" * 72,
        f"{'Subsystem':<44} {'Built-in':>8} {'Plugins':>8} {'Total':>7}",
        "-" * 72,
    ]

    for key, title in labels:
        all_items = inventory.get(key, [])
        plug_items = plugins.get(key, [])
        total_n = len(all_items)
        plug_n = len(plug_items)
        builtin_n = max(0, total_n - plug_n)
        lines.append(f"{title:<44} {builtin_n:>8} {plug_n:>8} {total_n:>7}")
        if include_samples and all_items:
            sample = ", ".join(all_items[:5])
            suffix = f", ... (+{total_n - 5} more)" if total_n > 5 else ""
            lines.append(f"    -> {sample}{suffix}")

    lines.append("-" * 72)
    lines.append(
        "Plugin APIs Ready     : register_character, register_arch_component, "
        "register_scene_preset, register_vahana, register_weapon, register_fx, "
        "attach_fx, register_transition, register_sfx, register_backdrop, register_fight_recipe"
    )
    return "\n".join(lines)



def __getattr__(name: str) -> Any:
    """Module-level lazy exports (e.g., ``WEAPON_FAMILIES`` from ``weapon_families``)."""
    if name == "WEAPON_FAMILIES":
        wf = _safe_import_weapon_families()
        if wf is not None and hasattr(wf, "WEAPON_FAMILIES"):
            return wf.WEAPON_FAMILIES
        raise AttributeError(f"module {__name__!r} cannot lazily load {name!r}")
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "__version__",
    "KIT_VERSION",
    "DEFAULT_CARD_TONE",
    "DEFAULT_WARM_INK",
    "MOUNT_SCALE_RULES",
    "discover_kit_modules",
    "list_fx_themes",
    "SELECTIVE_ARM_MOVES",
    "EMOTIONS",
    "KICK_MOVES",
    "HIT_REACTIONS",
    "DEFEAT_ANIMATIONS",
    "HEADWEAR_PROPS",
    "BREAKABLE_WEAPONS",
    "ARROW_MULTIPLY_STYLES",
    "SUPPORTED_VIEWS",
    "supported_views",
    "CELESTIAL_FLIGHT_MODES",
    "TRIDENT_360_MOVES",
    "KINEMATIC_MOTION_PRIMITIVES",
    "BLEND_EASINGS",
    "LIVING_IDLE_MODES",
    "SACRED_MUDRAS",
    "SAKUGA_ANIME_FX",
    "FRONT_WEAPON_FX",
    "WEAPON_CHOREOGRAPHIES",
    "list_weapon_summon_styles",
    "list_fist_moves",
    "list_selective_arm_moves",
    "list_emotions",
    "list_kick_moves",
    "list_hit_reactions",
    "list_defeat_animations",
    "list_hit_and_defeat_animations",
    "list_headwear_props",
    "list_breakable_weapons",
    "list_falling_props_and_weapon_breaks",
    "list_arrow_multiply_styles",
    "list_celestial_flight_modes",
    "list_trident_360_moves",
    "list_supported_views",
    "list_kinematic_motion_core",
    "list_kinematic_primitives",
    "list_pose_blender",
    "list_blend_easings",
    "list_living_idle_modes",
    "list_sacred_mudras",
    "list_sakuga_anime_fx",
    "list_front_weapon_fx",
    "list_weapon_choreographies",
    "WEAPON_FAMILIES",
    "list_weapon_families",
    "render_weapon_family_fx",
    "register_custom_weapon",
    "get_usage_guide",
    "list_fight_recipes",
    "register_fight_recipe",
    "unregister_fight_recipe",
    "CANONICAL_MAP",
    "MARTIAL_MOVESETS",
    "EYE_ACTING_PRESETS",
    "HAND_ACTING_PRESETS",
    "FOREGROUND_FRAMING_PRESETS",
    "WATER_SURFACE_PRESETS",
    "list_martial_movesets",
    "list_eye_acting_presets",
    "list_hand_acting_presets",
    "list_foreground_framing_presets",
    "list_water_surface_presets",
    "list_core_modules",
    "search",
    "describe",
    "unregister_weapon",
    "get_agent_quickstart",
    "attach_fx",
    "attach_fx_stack",
    "list_all_components",
    "list_all_components_detailed",
    "register_character",
    "get_character",
    "register_arch_component",
    "get_arch_component",
    "register_scene_preset",
    "get_scene_preset",
    "register_vahana",
    "get_vahana",
    "get_vahana_mount_scale",
    "register_weapon",
    "get_weapon",
    "register_fx",
    "unregister_fx",
    "get_fx",
    "register_transition",
    "unregister_transition",
    "get_transition",
    "list_sfx",
    "register_sfx",
    "unregister_sfx",
    "get_sfx",
    "register_backdrop",
    "unregister_backdrop",
    "get_backdrop",
    "list_custom_plugins",
    "unregister_plugin",
    "clear_custom_plugins",
    "summary_report",
]


if __name__ == "__main__":
    print(summary_report())
