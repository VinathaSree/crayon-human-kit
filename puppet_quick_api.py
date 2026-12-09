"""Zero-Boilerplate Agent Usability Facade & Full-HD Anime Puppet Engine (v96.0.0).

Provides forgiving, unified entry points so downstream AI agents and episode pipelines
can render palette-pure, XML-valid, zero-duplicate-ID characters, custom episode casts,
and Mahabharata battle scenes in Full-HD 1920x1080 anime cinema quality:

- `register_custom_puppet_actor(...)` / `register_custom_puppet_cast(...)` -> Register
  external episode cast modules (e.g., `mahabharata_day1_cast`: Bhishma, Abhimanyu,
  Drona, Duryodhana, Shalya, Uttara Kumara, Shweta) or pass a `figure_builder` / custom
  `Figure` directly into `quick_character(...)` for full puppet-rig articulation,
  eye/mouth acting, breathing, and cloth/hair sway.
- `quick_character(..., preset=..., hd_anime=True, width=1920, height=1080)` -> Crisp
  standalone `<svg>` across `front`, `3/4`, `side`, `high_angle_40`, and `birdseye_60`,
  with 5 ready-to-use Mahabharata war presets (`kurukshetra_bow_draw`,
  `chariot_archer_ready`, `conch_war_call`, `mace_duel_charge`, `heroic_counsel_talk`)
  and optional Full-HD 1920x1080 Anime Cinema Finishing Mode (`anime_lighting_cinema`,
  `anime_camera_optics`, `anime_cloth_hair_physics`, and crisp 1080p line-craft scaling).
- `quick_fight_beat(...)` -> Unified combat dispatcher across `"melee"`, `"saree_kick"`,
  `"multiarm"`, `"astra_volley"`, `"beam_clash"`, `"trident_360"`, `"mace_smash"`, and
  `"vahana_combat"`, enforcing `COMBAT_FX_PLAYBOOK.md` Section 23 Z-order & restraint.
- `quick_discover(...)` -> Fast typo-tolerant discovery helper across canons, custom
  actors, war presets, garments, armours, fight styles, views, emotions, and body types.

Strictly obeys the warm grainy Crayon Shin-chan storybook palette: zero pure black,
zero pure white, zero neon RGB, and zero cold cyan.
"""

from __future__ import annotations

import contextlib
import difflib
import functools
import inspect
import itertools
import math
import re
import unicodedata
import threading
import warnings
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

import crayon_human
import garment_engine
import kit_registry
import combat_fx_composer as cfc
import combat_motion

__version__ = "96.0.0"
KIT_VERSION = "96.0.0"

# Warm Shin-chan Crayon Palette Tokens (strictly palette-audited)
WARM_PARCHMENT_BG = "#f4ead6"
WARM_CREAM_BG = "#faf2dc"
WARM_INK = "#2a1d14"
WARM_SEPIA = "#4a3222"
WARM_GOLD = "#d9a441"
WARM_SHADOW = "#6b503b"

# Kurukshetra Golden-Hour HD Anime Cinema Tokens (strictly palette-audited)
KURUKSHETRA_SKY_TOP = "#d8b482"
KURUKSHETRA_SKY_MID = "#ebd5ad"
KURUKSHETRA_HORIZON = "#f2dfba"
KURUKSHETRA_GROUND = "#c9a679"
KURUKSHETRA_RIM_GOLD = "#e8bc66"
KURUKSHETRA_VIGNETTE = "#3a2518"
KURUKSHETRA_DUST = "#dfc292"

SUPPORTED_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

FIGHT_STYLES: Tuple[str, ...] = (
    "melee",
    "saree_kick",
    "multiarm",
    "astra_volley",
    "beam_clash",
    "trident_360",
    "mace_smash",
    "vahana_combat",
)

FX_PRESETS: Tuple[str, ...] = (
    "none",
    "domain",
    "focus_lines",
    "slash",
    "cinema",
)

MAHABHARATA_WAR_PRESETS: Tuple[str, ...] = (
    "kurukshetra_bow_draw",
    "chariot_archer_ready",
    "conch_war_call",
    "mace_duel_charge",
    "heroic_counsel_talk",
)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Custom External Cast Registry
# ---------------------------------------------------------------------------

_CUSTOM_ACTORS: Dict[str, Callable[..., Any]] = {}
_CUSTOM_ACTOR_ALIASES: Dict[str, str] = {}

# ---------------------------------------------------------------------------
# Alias Normalization Tables
# ---------------------------------------------------------------------------

_VIEW_ALIASES: Dict[str, str] = {
    "front": "front",
    "front_view": "front",
    "frontal": "front",
    "face_on": "front",
    "0": "front",
    "3/4": "3/4",
    "3_4": "3/4",
    "three_quarter": "3/4",
    "three-quarter": "3/4",
    "threequarter": "3/4",
    "tq": "3/4",
    "hero": "3/4",
    "angled": "3/4",
    "side": "side",
    "side_view": "side",
    "side_profile": "side",
    "profile": "side",
    "90": "side",
    "side_left": "side",
    "profile_left": "side",
    "side_right": "side",
    "profile_right": "side",
    "3/4_left": "3/4",
    "3_4_left": "3/4",
    "three_quarter_left": "3/4",
    "3/4_right": "3/4",
    "3_4_right": "3/4",
    "three_quarter_right": "3/4",
    "high_angle_40": "high_angle_40",
    "high_angle": "high_angle_40",
    "high40": "high_angle_40",
    "high": "high_angle_40",
    "40": "high_angle_40",
    "40deg": "high_angle_40",
    "birdseye_40": "high_angle_40",
    "birdseye_60": "birdseye_60",
    "birdseye": "birdseye_60",
    "birds_eye": "birdseye_60",
    "bird_eye": "birdseye_60",
    "top_down": "birdseye_60",
    "overhead": "birdseye_60",
    "60": "birdseye_60",
    "60deg": "birdseye_60",
}

_VIEW_FACING_ALIASES: Dict[str, Tuple[str, int]] = {
    "side_left": ("side", -1),
    "side-left": ("side", -1),
    "profile_left": ("side", -1),
    "profile-left": ("side", -1),
    "side_right": ("side", 1),
    "side-right": ("side", 1),
    "profile_right": ("side", 1),
    "profile-right": ("side", 1),
    "3/4_left": ("3/4", -1),
    "3/4-left": ("3/4", -1),
    "3_4_left": ("3/4", -1),
    "three_quarter_left": ("3/4", -1),
    "three-quarter-left": ("3/4", -1),
    "threequarter_left": ("3/4", -1),
    "3/4_right": ("3/4", 1),
    "3/4-right": ("3/4", 1),
    "3_4_right": ("3/4", 1),
    "three_quarter_right": ("3/4", 1),
    "three-quarter-right": ("3/4", 1),
    "threequarter_right": ("3/4", 1),
}

_EMOTION_ALIASES: Dict[str, str] = {
    "serene": "serene",
    "calm": "calm",
    "shanta": "serene",
    "peaceful": "serene",
    "meditative": "meditative",
    "dhyana": "meditative",
    "joy": "joy",
    "joyful": "joy",
    "happy": "joy",
    "smile": "smile",
    "hasya": "laugh",
    "laugh": "laugh",
    "compassionate": "devotional",
    "compassion": "devotional",
    "devotional": "devotional",
    "bhakti": "devotional",
    "determined": "stern",
    "vira": "stern",
    "stern": "stern",
    "focused": "stern",
    "fierce": "fierce",
    "raudra": "fierce_raudra",
    "fierce_raudra": "fierce_raudra",
    "wrathful": "fierce_raudra",
    "wrath": "fierce_raudra",
    "angry": "angry",
    "rage": "angry",
    "furious": "fierce_raudra",
    "shocked": "shocked",
    "shock": "shocked",
    "surprised": "surprised",
    "awe": "awe_wonder",
    "awe_wonder": "awe_wonder",
    "adbhuta": "awe_wonder",
    "wonder": "awe_wonder",
    "pain": "sad",
    "sorrowful": "sad",
    "sad": "sad",
    "karuna": "sad",
    "grief": "weeping",
    "weeping": "weeping",
    "cry": "cry",
    "defeated": "worried",
    "scared": "scared",
    "bhayanaka": "scared",
    "fear": "scared",
    "smug": "smug",
    "smirk": "smirk_mischief",
    "triumphant": "triumphant",
    "shy": "shy",
    "blushing": "blushing_shy",
    "thinking": "thinking",
}

_CANON_ALIASES: Dict[str, str] = {
    "mahishasura": "mahisha",
    "mahisasura": "mahisha",
    "asura": "mahisha",
    "rakshasa": "mahisha",
    "ram": "rama",
    "shri_rama": "rama",
    "sri_rama": "rama",
    "raghava": "rama",
    "shiv": "shiva",
    "mahadev": "shiva",
    "mahadeva": "shiva",
    "rudra": "shiva",
    "shankar": "shiva",
    "bholenath": "shiva",
    "devi": "durga",
    "maa_durga": "durga",
    "shakti": "durga",
    "bhavani": "durga",
    "ambika": "durga",
    "bheem": "bhima",
    "bheema": "bhima",
    "arjun": "arjuna",
    "partha": "arjuna",
    "dhananjaya": "arjuna",
    "karn": "karna",
    "radheya": "karna",
    "krishn": "krishna",
    "kanha": "krishna",
    "vasudeva": "krishna",
    "govinda": "krishna",
    "narayan": "vishnu",
    "narayana": "vishnu",
    "hari": "vishnu",
    "ganesh": "ganesha",
    "ganapati": "ganesha",
    "vinayaka": "ganesha",
    "kartik": "kartikeya",
    "murugan": "kartikeya",
    "skanda": "kartikeya",
    "subrahmanya": "kartikeya",
    "laxmi": "lakshmi",
    "mahalakshmi": "lakshmi",
    "sarasvati": "saraswati",
    "parvathi": "parvati",
    "uma": "parvati",
    "gauri": "parvati",
    "hanumaan": "hanuman",
    "bajrangbali": "hanuman",
    "maruti": "hanuman",
    "anjaney": "hanuman",
    "raavan": "ravana",
    "dashanan": "ravana",
    "lankesh": "ravana",
    "maheshvari": "maheshwari",
    "aindri": "indrani",
    "indrajit": "indrajit",
    "indrajita": "indrajit",
    "meghnad": "indrajit",
    "meghnada": "indrajit",
    "meghanada": "indrajit",
    "panchali": "draupadi",
    "yajnaseni": "draupadi",
    "janaki": "sita",
    "vaidehi": "sita",
    "yudhishthir": "yudhishthira",
    "dharmaraja": "yudhishthira",
    "kalika": "kali",
    "mahakali": "kali",
    "chandi": "chandika",
    "devraj": "indra",
    "shakra": "indra",
    "brahmadev": "brahma",
    "suryadev": "surya",
    "yamraj": "yama",
    "pavan": "vayu",
    "pitamaha": "bhishma",
    "gangaputra": "bhishma",
    "devavrata": "bhishma",
    "saubhadra": "abhimanyu",
    "acharya_drona": "drona",
    "dronacharya": "drona",
    "suyodhana": "duryodhana",
    "uttara": "uttara_kumara",
    "prince_uttara": "uttara_kumara",
    "sweta": "shweta",
    "prince_shweta": "shweta",
    "veerabhadra": "virabhadra",
    "bhadrakali": "kali",
    "kamadeva": "kama",
}

_WAR_PRESET_ALIASES: Dict[str, str] = {
    "kurukshetra_bow_draw": "kurukshetra_bow_draw",
    "bow_draw": "kurukshetra_bow_draw",
    "archery_draw": "kurukshetra_bow_draw",
    "full_draw": "kurukshetra_bow_draw",
    "chariot_archer_ready": "chariot_archer_ready",
    "chariot_archer": "chariot_archer_ready",
    "chariot_ready": "chariot_archer_ready",
    "ratha_archer": "chariot_archer_ready",
    "conch_war_call": "conch_war_call",
    "conch_call": "conch_war_call",
    "shankha_call": "conch_war_call",
    "shankha_blow": "conch_war_call",
    "war_conch": "conch_war_call",
    "mace_duel_charge": "mace_duel_charge",
    "mace_charge": "mace_duel_charge",
    "gada_charge": "mace_duel_charge",
    "gada_duel": "mace_duel_charge",
    "heroic_counsel_talk": "heroic_counsel_talk",
    "counsel_talk": "heroic_counsel_talk",
    "heroic_talk": "heroic_counsel_talk",
    "war_counsel": "heroic_counsel_talk",
    "sabha_talk": "heroic_counsel_talk",
}

_GARMENT_ALIASES: Dict[str, str] = {
    "saree": "sari",
    "silk_sari": "royal_sari",
    "silk_saree": "royal_sari",
    "banarasi": "banarasi_brocade_sari",
    "banarasi_sari": "banarasi_brocade_sari",
    "banarasi_saree": "banarasi_brocade_sari",
    "kanchipuram": "kanchipuram_temple_sari",
    "kanchipuram_sari": "kanchipuram_temple_sari",
    "kanchipuram_saree": "kanchipuram_temple_sari",
    "nauvari": "nauvari_veeragachche",
    "veeragachche": "nauvari_veeragachche",
    "warrior_sari": "nauvari_veeragachche",
    "warrior_saree": "nauvari_veeragachche",
    "panchakacham": "panchakacham_dhoti",
    "royal_dhoti": "panchakacham_dhoti",
    "angarkha": "royal_angarkha",
    "kshatriya": "kshatriya_angarkha",
    "choga": "royal_choga_overcoat",
    "overcoat": "royal_choga_overcoat",
    "valkala": "rishi_valkala_bark",
    "bark": "rishi_valkala_bark",
    "gerua": "tapasvi_gerua_robe",
    "saffron_robe": "tapasvi_gerua_robe",
    "ghagra": "apsara_ghagra_choli",
    "ghagra_choli": "apsara_ghagra_choli",
    "choli": "blouse",
    "tiger_skin": "tiger",
    "vyaghra": "tiger",
    "kavacha": "deva_kavacha",
    "armor": "armour",
}

_ARMOUR_TO_GARMENT: Dict[str, str] = {
    "classic": "armour",
    "armour": "armour",
    "armor": "armour",
    "asura": "asura_armour",
    "asura_armour": "asura_armour",
    "asura_spiked": "asura_spiked_kavacha",
    "asura_spiked_kavacha": "asura_spiked_kavacha",
    "deva": "deva_kavacha",
    "deva_kavacha": "deva_kavacha",
    "surya_divya": "surya_divya_kavacha",
    "surya_divya_kavacha": "surya_divya_kavacha",
    "varman_lamellar": "varman_lamellar",
    "lamellar": "varman_lamellar",
    "charma_cuirass": "charma_cuirass",
    "cuirass": "charma_cuirass",
    "devi_shakti": "devi_shakti_corselet",
    "devi_shakti_corselet": "devi_shakti_corselet",
    "shakti_corselet": "devi_shakti_corselet",
    "sainik_scale": "sainik_scale_mail",
    "sainik_scale_mail": "sainik_scale_mail",
    "scale_mail": "sainik_scale_mail",
    "warrior_kavacha_dhoti": "warrior_kavacha_dhoti",
}

_FIGHT_STYLE_ALIASES: Dict[str, str] = {
    "melee": "melee",
    "sword": "melee",
    "sword_clash": "melee",
    "fist": "melee",
    "fist_fight": "melee",
    "hand_to_hand": "melee",
    "duel": "melee",
    "clash": "melee",
    "saree_kick": "saree_kick",
    "sari_kick": "saree_kick",
    "kick": "saree_kick",
    "martial_kick": "saree_kick",
    "roundhouse_kick": "saree_kick",
    "multiarm": "multiarm",
    "multi_arm": "multiarm",
    "multi-arm": "multiarm",
    "boss_duel": "multiarm",
    "ten_arms": "multiarm",
    "astra_volley": "astra_volley",
    "arrow_volley": "astra_volley",
    "arrows": "astra_volley",
    "archery": "astra_volley",
    "sharajala": "astra_volley",
    "arrow_clash": "astra_volley",
    "beam_clash": "beam_clash",
    "beam": "beam_clash",
    "brahmastra": "beam_clash",
    "astra_beam": "beam_clash",
    "energy_clash": "beam_clash",
    "trident_360": "trident_360",
    "trident": "trident_360",
    "trishula": "trident_360",
    "trishul": "trident_360",
    "trishula_360": "trident_360",
    "mace_smash": "mace_smash",
    "mace": "mace_smash",
    "gada": "mace_smash",
    "gada_smash": "mace_smash",
    "seismic_mace": "mace_smash",
    "vahana_combat": "vahana_combat",
    "vahana": "vahana_combat",
    "mount": "vahana_combat",
    "mount_combat": "vahana_combat",
    "simha": "vahana_combat",
    "garuda": "vahana_combat",
}

_CANON_TO_VAHANA: Dict[str, Tuple[str, str]] = {
    "durga": ("simha", "pounce_maul"),
    "chandika": ("simha", "roar_shockwave"),
    "parvati": ("simha", "pounce_maul"),
    "shiva": ("nandi", "horn_charge_ram"),
    "vishnu": ("garuda", "dive_talon_strike"),
    "krishna": ("garuda", "dive_talon_strike"),
    "indra": ("airavata", "tusk_gore_charge"),
    "kartikeya": ("mayura", "talon_flutter_kick"),
    "ganesha": ("mushika", "dart_bite"),
    "mahisha": ("mahisha", "buffalo_gore_charge"),
    "lakshmi": ("uluka", "talon_swoop_dive"),
    "varuna": ("makara", "jaw_chomp_breach"),
    "agni": ("mesha", "flame_horn_charge"),
    "surya": ("ashva", "solar_charge_lunge"),
    "arjuna": ("ashva", "solar_charge_lunge"),
    "karna": ("ashva", "solar_charge_lunge"),
    "rama": ("ashva", "solar_charge_lunge"),
}

_HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})$")
_STROKE_W_RE = re.compile(r'stroke-width="([0-9]+(?:\.[0-9]+)?)"')


# ---------------------------------------------------------------------------
# Core Sanitizers & Resolvers
# ---------------------------------------------------------------------------

def _next_uid(prefix: str = "qapi") -> str:
    clean = re.sub(r"[^a-zA-Z0-9_]+", "_", str(prefix or "qapi")).strip("_") or "qapi"
    return f"{clean}_{next(_UID_COUNTER)}"


def _safe_float(
    val: Any,
    default: float = 0.0,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    try:
        out = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(out) or math.isinf(out):
        return default
    if lo is not None and out < lo:
        out = lo
    if hi is not None and out > hi:
        out = hi
    return out


def _sanitize_dims(
    width: Any = 1280,
    height: Any = 720,
    kwargs: Optional[Dict[str, Any]] = None,
    default_w: float = 1280.0,
    default_h: float = 720.0,
) -> Tuple[int, int]:
    """Forgivingly accept width/height, w/h, OR size=(W,H); always NaN/Inf safe."""
    kw = kwargs or {}
    w_raw = default_w if width is None else width
    h_raw = default_h if height is None else height
    if "size" in kw and kw["size"] is not None:
        sz = kw["size"]
        if isinstance(sz, (tuple, list)) and len(sz) >= 2:
            w_raw, h_raw = sz[0], sz[1]
    if "w" in kw and kw["w"] is not None:
        w_raw = kw["w"]
    if "h" in kw and kw["h"] is not None:
        h_raw = kw["h"]
    w = int(round(_safe_float(w_raw, default_w, 64.0, 4096.0)))
    h = int(round(_safe_float(h_raw, default_h, 64.0, 4096.0)))
    return w, h


def _sanitize_bg(bg: Any) -> str:
    """Enforce warm crayon palette on background hex (reject pure black/white)."""
    if not isinstance(bg, str) or not bg.strip():
        return WARM_PARCHMENT_BG
    s = bg.strip().lower()
    if s in ("none", "transparent"):
        return "none"
    m = _HEX_RE.match(s)
    if not m:
        return WARM_PARCHMENT_BG
    hex_val = m.group(1)
    r = int(hex_val[0:2], 16)
    g = int(hex_val[2:4], 16)
    b = int(hex_val[4:6], 16)
    if r == 0 and g == 0 and b == 0:
        return WARM_INK
    if r == 255 and g == 255 and b == 255:
        return WARM_PARCHMENT_BG
    return f"#{hex_val}"


def _normalize_view(view: Any) -> str:
    if not isinstance(view, str) or not view.strip():
        return "3/4"
    key = view.strip().lower().replace(" ", "_")
    if key in _VIEW_FACING_ALIASES:
        return _VIEW_FACING_ALIASES[key][0]
    if key in _VIEW_ALIASES:
        return _VIEW_ALIASES[key]
    key_u = key.replace("-", "_")
    if key_u in _VIEW_FACING_ALIASES:
        return _VIEW_FACING_ALIASES[key_u][0]
    if key_u in _VIEW_ALIASES:
        return _VIEW_ALIASES[key_u]
    matches = difflib.get_close_matches(key, list(_VIEW_ALIASES.keys()), n=1, cutoff=0.85)
    if matches:
        return _VIEW_ALIASES[matches[0]]
    return "3/4"


def _resolve_view_and_facing(view: Any, explicit_facing: Any = None) -> Tuple[str, int]:
    """Resolve view string and optional explicit facing into canonical (view_norm, eff_facing).

    Aligned with `crayon_human.parse_view_and_facing()` while preserving 100% backward
    compatibility for `3/4`, `front`, `side`, `back`, `high_angle_40`, `birdseye_60`,
    and `_left`/`_right` suffixes.
    """
    explicit_num: Optional[int] = None
    if explicit_facing is not None:
        try:
            explicit_num = -1 if int(explicit_facing) < 0 else 1
        except (TypeError, ValueError):
            explicit_num = None

    if not isinstance(view, str) or not view.strip():
        return _normalize_view(view), (explicit_num if explicit_num is not None else 1)

    raw = view.strip().lower()
    norm_key = re.sub(r"_+", "_", raw.replace("-", "_").replace(" ", "_")).strip("_")

    suffix_facing: Optional[int] = None
    stem = norm_key
    if norm_key.endswith("_left"):
        suffix_facing = -1
        stem = norm_key[:-5].strip("_")
    elif norm_key.endswith("_right"):
        suffix_facing = 1
        stem = norm_key[:-6].strip("_")

    if stem in ("back", "back_view", "rear", "rear_view", "behind", "180"):
        eff_facing = explicit_num if explicit_num is not None else (suffix_facing if suffix_facing is not None else 1)
        return "back", eff_facing

    ch_view, ch_facing = crayon_human.parse_view_and_facing(view, explicit_num)
    if ch_view == "three_quarter":
        v_norm = "3/4"
    elif ch_view in ("front", "side", "high_angle_40", "birdseye_60"):
        if ch_view == "front" and stem not in ("front", "front_view", "frontal", "face_on", "0"):
            v_norm = _normalize_view(stem if suffix_facing is not None else view)
        else:
            v_norm = ch_view
    else:
        v_norm = _normalize_view(stem if suffix_facing is not None else view)

    if explicit_num is not None:
        eff_facing = explicit_num
    elif suffix_facing is not None:
        eff_facing = suffix_facing
    else:
        eff_facing = ch_facing
    return v_norm, eff_facing


def _normalize_emotion(emotion: Any) -> str:
    if not isinstance(emotion, str) or not emotion.strip():
        return "serene"
    key = emotion.strip().lower().replace(" ", "_").replace("-", "_")
    if key in crayon_human.EXPRESSIONS:
        return key
    if key in _EMOTION_ALIASES:
        mapped = _EMOTION_ALIASES[key]
        return mapped if mapped in crayon_human.EXPRESSIONS else "serene"
    all_keys = list(crayon_human.EXPRESSIONS.keys()) + list(_EMOTION_ALIASES.keys())
    matches = difflib.get_close_matches(key, all_keys, n=1, cutoff=0.85)
    if matches:
        m = matches[0]
        return m if m in crayon_human.EXPRESSIONS else _EMOTION_ALIASES.get(m, "serene")
    return "serene"


def _normalize_war_preset(preset: Any) -> Optional[str]:
    if not preset or not isinstance(preset, str):
        return None
    key = preset.strip().lower().replace(" ", "_").replace("-", "_")
    if not key or key in ("none", "off", "default"):
        return None
    if key in _WAR_PRESET_ALIASES:
        return _WAR_PRESET_ALIASES[key]
    matches = difflib.get_close_matches(key, list(_WAR_PRESET_ALIASES.keys()), n=1, cutoff=0.85)
    if matches:
        return _WAR_PRESET_ALIASES[matches[0]]
    return None


# ---------------------------------------------------------------------------
# Custom External Cast Registration API
# ---------------------------------------------------------------------------

_DEVANAGARI_CANON_MAP: Dict[str, str] = {
    "शिव": "shiva", "महादेव": "shiva", "शंकर": "shiva",
    "कृष्ण": "krishna", "कान्हा": "krishna",
    "राम": "rama", "श्रीराम": "rama",
    "दुर्गा": "durga", "देवी": "durga",
    "हनुमान": "hanuman", "अर्जुन": "arjuna",
    "सीता": "sita", "काली": "kali",
    "लक्ष्मी": "lakshmi", "सरस्वती": "saraswati",
    "पार्वती": "parvati", "गणेश": "ganesha",
    "विष्णु": "vishnu", "ब्रह्मा": "brahma",
    "रावण": "ravana", "कर्ण": "karna",
    "भीम": "bhima", "द्रौपदी": "draupadi",
    "राधा": "radha", "लक्ष्मण": "lakshmana",
    "नृसिंह": "narasimha", "इंद्र": "indra",
    "साड़ी": "saree", "धोती": "dhoti", "कवच": "kavacha",
}

_IAST_FOLD_MAP: Dict[str, str] = {
    "siva": "shiva", "krsna": "krishna", "krshna": "krishna",
    "laksmi": "lakshmi", "ganesa": "ganesha", "visnu": "vishnu",
    "draupathi": "draupadi", "parvathi": "parvati", "saraswathi": "saraswati",
    "kavaca": "kavacha", "sari": "saree",
}


def _fold_unicode_token(text: str) -> str:
    s = str(text or "").strip()
    if s in _DEVANAGARI_CANON_MAP:
        return _DEVANAGARI_CANON_MAP[s]
    nfkd = unicodedata.normalize("NFKD", s)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    norm = re.sub(r"[^a-z0-9_]+", "_", stripped.lower()).strip("_")
    return _IAST_FOLD_MAP.get(norm, norm)


def _normalize_actor_key(name: str) -> str:
    return _fold_unicode_token(name)


def register_custom_puppet_actor(
    name: str,
    builder: Callable[..., Any],
    *,
    aliases: Optional[Sequence[str]] = None,
    overwrite: bool = True,
    allow_shadow_canon: bool = False,
) -> str:
    """Register an external episode cast builder (e.g., Bhishma, Abhimanyu, Drona,
    Duryodhana, Shalya, Uttara Kumara, Shweta) into `puppet_quick_api`.

    Once registered, `quick_character("bhishma", ...)` resolves directly to `builder`
    with full puppet-rig articulation, eye/mouth acting, breathing, cloth/hair sway,
    Mahabharata war presets, and Full-HD 1920x1080 anime cinema finishing.
    """
    key = _normalize_actor_key(name)
    if not key:
        raise ValueError("Actor name must be a non-empty string.")
    if not callable(builder):
        raise TypeError(f"Actor builder for '{name}' must be callable.")
    if key in _CUSTOM_ACTORS and not overwrite:
        return key
    if not allow_shadow_canon:
        if hasattr(kit_registry, "_discover_builtin_characters"):
            builtin_canons = set(kit_registry._discover_builtin_characters().keys())
        else:
            builtin_canons = set(kit_registry.list_all_components().get("characters", []))
        if key in builtin_canons:
            raise ValueError(
                f"Refusing to silently shadow built-in flagship canon '{key}'. "
                f"Pass allow_shadow_canon=True only for an approved upgrade."
            )
    _CUSTOM_ACTORS[key] = builder
    if hasattr(kit_registry, "register_character"):
        try:
            kit_registry.register_character(key, builder, overwrite=True)
        except Exception:
            pass
    if aliases:
        for al in aliases:
            al_key = _normalize_actor_key(al)
            if al_key and al_key != key:
                _CUSTOM_ACTOR_ALIASES[al_key] = key
    return key


def register_custom_puppet_cast(
    cast_map: Dict[str, Callable[..., Any]],
    *,
    overwrite: bool = True,
) -> List[str]:
    """Batch-register a dictionary of external episode cast builders (e.g. `DAY1_CAST`)."""
    registered: List[str] = []
    if not isinstance(cast_map, dict):
        return registered
    for name, builder in cast_map.items():
        if callable(builder):
            registered.append(
                register_custom_puppet_actor(name, builder, overwrite=overwrite)
            )
    return registered


def unregister_custom_puppet_actor(name: str) -> bool:
    """Remove a previously registered custom actor and any aliases pointing to it."""
    key = _normalize_actor_key(name)
    removed = _CUSTOM_ACTORS.pop(key, None) is not None
    stale_aliases = [k for k, v in _CUSTOM_ACTOR_ALIASES.items() if v == key]
    for al in stale_aliases:
        _CUSTOM_ACTOR_ALIASES.pop(al, None)
    return removed


def list_custom_puppet_actors() -> List[str]:
    """Return sorted list of currently registered custom external cast actor names."""
    return sorted(_CUSTOM_ACTORS.keys())


def _build_unified_canon_catalog() -> Dict[str, Callable[..., Any]]:
    """Collect every callable canon character across kit_registry and myth_cast."""
    catalog: Dict[str, Callable[..., Any]] = {}
    inv = kit_registry.list_all_components()
    for name in inv.get("characters", []):
        try:
            catalog[name] = kit_registry.get_character(name)
        except Exception:
            pass
    try:
        import myth_asura
        if "ravana" not in catalog:
            fn_rav = getattr(myth_asura, "ravana", None)
            if callable(fn_rav):
                catalog["ravana"] = fn_rav
        fn_asura_warrior = getattr(myth_asura, "asura_warrior", None)
        if callable(fn_asura_warrior):
            catalog.setdefault("asura_warrior", fn_asura_warrior)
        fn_indrajit = getattr(myth_asura, "indrajit", None) or fn_asura_warrior
        if callable(fn_indrajit):
            catalog["indrajit"] = fn_indrajit
    except Exception:
        pass
    try:
        import myth_cast
        for name in (
            "arjuna", "bali", "bhima", "daksha", "daksha_goat", "draupadi",
            "karna", "narada", "sita", "valmiki", "vamana",
            "vishwamitra", "vyasa", "yudhishthira",
        ):
            fn = getattr(myth_cast, name, None)
            if callable(fn) and name not in catalog:
                catalog[name] = fn
    except Exception:
        pass
    try:
        import myth_gods
        from packs.indic_mythology import animal_head_human_studio as _ahhs
        if "hayagriva" not in catalog and callable(getattr(myth_gods, "vishnu", None)):
            def hayagriva(
                uid=None, em="serene", view="front", facing=None,
                blink=None, viseme=None, **o
            ):
                fig = myth_gods.vishnu(
                    uid=uid or "hayagriva", em=em, view=view, facing=facing,
                    blink=blink, viseme=viseme, **o
                )
                return _ahhs.attach_animal_head_to_figure(
                    fig,
                    species="horse_hayagriva",
                    emotion=em,
                    crown=True,
                    tilak=True,
                    uid=uid,
                    blink=blink,
                    viseme=viseme,
                )
            catalog["hayagriva"] = hayagriva
    except Exception:
        pass
    # Deduplicate pure spelling aliases from primary catalog (still resolved via _CANON_ALIASES)
    if "maheshwari" in catalog:
        catalog.pop("maheshvari", None)
    if "indrani" in catalog:
        catalog.pop("aindri", None)
    return catalog


_CANON_CATALOG_CACHE: Optional[Dict[str, Callable[..., Any]]] = None


# Ensure extended Day-1 & Ramayana prince canons (including lakshmana, narasimha, janaka) are registered
_EXTENDED_CANONS_LOADED = False


def _ensure_extended_canons():
    global _EXTENDED_CANONS_LOADED
    if _EXTENDED_CANONS_LOADED:
        return
    _EXTENDED_CANONS_LOADED = True
    try:
        import mahabharata_day1_assets as _mda
        _mda.register_day1_props_and_cast()
    except Exception:
        pass


def _get_canon_catalog() -> Dict[str, Callable[..., Any]]:
    global _CANON_CATALOG_CACHE
    _ensure_extended_canons()
    if _CANON_CATALOG_CACHE is None:
        _CANON_CATALOG_CACHE = _build_unified_canon_catalog()
    merged = dict(_CANON_CATALOG_CACHE)
    merged.update(_CUSTOM_ACTORS)
    return merged


def _resolve_canon(canon: Any) -> Tuple[str, Callable[..., Any]]:
    """Resolve any registered custom actor, canon name, alias, or typo to (name, builder_fn)."""
    if callable(canon):
        return getattr(canon, "__name__", "custom"), canon
    catalog = _get_canon_catalog()
    raw_in = _normalize_actor_key(str(canon or ""))
    if not raw_in:
        warnings.warn(
            f"Empty or missing canon '{canon}'; falling back to 'durga'.",
            UserWarning,
            stacklevel=2,
        )
        raw = "durga"
    else:
        raw = raw_in
    # 1. Exact custom actor or custom alias takes top precedence
    if raw in _CUSTOM_ACTORS:
        return raw, _CUSTOM_ACTORS[raw]
    if raw in _CUSTOM_ACTOR_ALIASES and _CUSTOM_ACTOR_ALIASES[raw] in _CUSTOM_ACTORS:
        target = _CUSTOM_ACTOR_ALIASES[raw]
        return target, _CUSTOM_ACTORS[target]
    # 2. Exact built-in catalog match
    if raw in catalog:
        return raw, catalog[raw]
    # 3. Built-in alias table (also supports custom actors registered under canonical alias)
    if raw in _CANON_ALIASES and _CANON_ALIASES[raw] in catalog:
        target = _CANON_ALIASES[raw]
        return target, catalog[target]
    # 4. Try combat_motion.resolve_canon_actor as secondary resolver
    try:
        cname, fn = combat_motion.resolve_canon_actor(raw)
        if callable(fn):
            return cname, fn
    except Exception:
        pass
    # 5. Strict fuzzy match ONLY against canonical catalog keys (never alias pools)
    #    with high cutoff (>= 0.88) and bidirectional gender blocking.
    _FEMALE_CANONS = frozenset({
        "durga", "kali", "lakshmi", "saraswati", "parvati", "sita", "draupadi",
        "ganga", "apsara", "indrani", "aindri", "chandika", "chamunda", "brahmani",
        "maheshwari", "maheshvari", "kaumari", "vaishnavi", "varahi", "narasimhi",
        "radha", "rukmini", "subhadra", "kunti", "gandhari", "kaushalya", "kaikeyi",
        "sumitra", "shabari", "mandodari", "surpanakha", "ahalyā", "ahalya",
        "damayanti", "sati", "devaki", "yashoda", "shakuntala", "savitri", "savithri",
        "tara", "urvashi", "menaka", "rambha", "tilottama", "madri", "ambika",
        "ambalika", "amba", "satyavati", "satyabhama", "revati", "ulupi",
        "chitrangada", "hidimbi", "hidimba", "lopamudra", "arundhati", "anasuya",
        "gargi", "maitreyi", "meera", "mirabai", "andal", "kannagi",
        "mohini", "yamuna", "urmila", "gopi", "aditi", "diti",
        "sachi", "swaha", "ushas", "rati",
    })
    _FEMALE_SUFFIXES = (
        "devi", "mata", "rani", "kumari", "bai", "vati", "wati",
        "priya", "sundari", "kanya", "nari",
    )
    _SAGE_NAMES = frozenset({
        "rishi", "muni", "vyasa", "valmiki", "vishwamitra", "narada", "brihaspati",
        "vasishta", "vasishtha", "agastya", "bharadwaja", "durvasa", "kashyapa",
        "jamadagni", "parashara", "markandeya", "gautama", "atri", "shukracharya",
        "kripacharya", "kripa", "drona", "vidura", "sanjaya", "kapila", "patanjali",
        "chanakya", "ashtavakra", "yajnavalkya", "shuka", "sukadeva", "shukadeva",
        "lomasha", "maitreya",
    })
    _SAGE_SUFFIXES = ("rishi", "muni", "acharya", "guru", "swami", "sage")
    _KNOWN_MALE_NAMES = frozenset({
        "bharata", "sahadeva", "nakula", "shatrughna", "parashurama", "vibhishana",
        "sugriva", "angada", "jambavan", "jatayu", "dasharatha", "kamsa", "kansa",
        "shishupala", "jarasandha", "ashwatthama", "shakuni", "dushasana", "vikarna",
        "ghatotkacha", "iravan", "barbarika", "dhrishtadyumna", "shikhandi", "satyaki",
        "kritavarma", "jayadratha", "virata", "drupada", "eklavya", "nala",
        "harishchandra", "yayati", "puru", "shantanu", "vichitravirya", "pandu",
        "dhritarashtra", "maricha", "subahu", "khara", "vali", "neela",
        "kalki", "narakasura",
    })
    _DISTINCT_ENTITY_NO_FUZZY = frozenset({"kalki", "narakasura", "kamsa", "kansa"})
    _MASCULINE_SUFFIXES = (
        "jit", "jita", "nad", "nada", "dev", "deva", "raj", "raja", "putra",
        "asura", "sen", "sena", "dhar", "dhara", "rama", "ram", "nath", "natha",
        "chandra", "bhadra", "kumar", "kumara", "singh", "simha", "pati",
        "sharma", "varma", "gupta", "dutt", "datta",
    )

    raw_is_female = (raw in _FEMALE_CANONS) or raw.endswith(_FEMALE_SUFFIXES)
    raw_is_sage = (not raw_is_female) and ((raw in _SAGE_NAMES) or raw.endswith(_SAGE_SUFFIXES))
    raw_is_male = (not raw_is_female) and (
        raw_is_sage or (raw in _KNOWN_MALE_NAMES) or raw.endswith(_MASCULINE_SUFFIXES)
    )

    matches = [] if raw in _DISTINCT_ENTITY_NO_FUZZY else difflib.get_close_matches(raw, list(catalog.keys()), n=3, cutoff=0.88)
    for hit in matches:
        hit_is_female = hit in _FEMALE_CANONS
        if raw_is_female and not hit_is_female:
            continue
        if raw_is_male and hit_is_female:
            continue
        if hit in catalog:
            return hit, catalog[hit]

    # 6. Unknown canon: emit UserWarning and route cleanly by gender/archetype
    if raw_is_female:
        fallback_order = ("sita", "draupadi", "parvati", "durga")
    elif raw_is_sage:
        fallback_order = ("rishi", "vyasa", "valmiki", "pandava", "arjuna")
    else:
        fallback_order = ("pandava", "arjuna", "rama", "villager")
    fallback = next((k for k in fallback_order if k in catalog), next(iter(catalog)))
    warnings.warn(
        f"Unknown canon '{canon}' (normalized '{raw}'); falling back to archetype '{fallback}'.",
        UserWarning,
        stacklevel=2,
    )
    return fallback, catalog[fallback]


def _resolve_garments(garment: Any) -> List[garment_engine.GarmentSpec]:
    """Resolve one or more garment names/aliases/GarmentSpecs via garment_engine.GARMENT_ALIASES."""
    if garment is None:
        return []
    if isinstance(garment, (str, garment_engine.GarmentSpec)):
        items: List[Any] = [garment]
    elif isinstance(garment, Iterable):
        items = list(garment)
    else:
        return []
    engine_aliases = getattr(garment_engine, "GARMENT_ALIASES", {})
    merged_aliases: Dict[str, str] = {**_GARMENT_ALIASES, **engine_aliases}
    valid_names = list(garment_engine.GARMENTS.keys())
    pool = list(dict.fromkeys(valid_names + list(merged_aliases.keys())))
    resolved: List[garment_engine.GarmentSpec] = []
    for item in items:
        if isinstance(item, garment_engine.GarmentSpec):
            resolved.append(item)
            continue
        key = _fold_unicode_token(str(item or ""))
        if not key:
            continue
        try:
            resolved.append(garment_engine.get_garment(key))
            continue
        except KeyError:
            pass
        if key in merged_aliases and merged_aliases[key] in garment_engine.GARMENTS:
            resolved.append(garment_engine.get_garment(merged_aliases[key]))
            continue
        matches = difflib.get_close_matches(key, pool, n=1, cutoff=0.85)
        if matches:
            hit = merged_aliases.get(matches[0], matches[0])
            if hit in garment_engine.GARMENTS:
                resolved.append(garment_engine.get_garment(hit))
    return resolved


def _resolve_armour_spec(armour: Any) -> Optional[garment_engine.GarmentSpec]:
    """Resolve an armour preset name or shorthand to a GarmentSpec."""
    if not armour:
        return None
    if isinstance(armour, garment_engine.GarmentSpec):
        return armour
    key = str(armour).strip().lower().replace(" ", "_").replace("-", "_")
    if key in _ARMOUR_TO_GARMENT and _ARMOUR_TO_GARMENT[key] in garment_engine.GARMENTS:
        return garment_engine.get_garment(_ARMOUR_TO_GARMENT[key])
    if key in garment_engine.GARMENTS:
        return garment_engine.get_garment(key)
    pool = list(_ARMOUR_TO_GARMENT.keys()) + list(garment_engine.GARMENTS.keys())
    matches = difflib.get_close_matches(key, pool, n=1, cutoff=0.85)
    if matches:
        hit = _ARMOUR_TO_GARMENT.get(matches[0], matches[0])
        if hit in garment_engine.GARMENTS:
            return garment_engine.get_garment(hit)
    return None


def _normalize_fight_style(style: Any) -> str:
    if not isinstance(style, str) or not style.strip():
        return "saree_kick"
    key = style.strip().lower().replace(" ", "_").replace("-", "_")
    if key in _FIGHT_STYLE_ALIASES:
        return _FIGHT_STYLE_ALIASES[key]
    matches = difflib.get_close_matches(key, list(_FIGHT_STYLE_ALIASES.keys()), n=1, cutoff=0.85)
    if matches:
        return _FIGHT_STYLE_ALIASES[matches[0]]
    return "saree_kick"


# ---------------------------------------------------------------------------
# Mahabharata War Puppet Presets (front / 3/4 / side)
# ---------------------------------------------------------------------------

def get_war_preset_spec(
    preset: str,
    view: str = "3/4",
    phase: float = 0.5,
) -> Dict[str, Any]:
    """Compute view-calibrated puppet rig articulation parameters for the 5 Mahabharata
    war presets across `front`, `3/4`, and `side` views (NaN/Inf safe).

    Presets:
    - `kurukshetra_bow_draw`: Full-tension heroic archery draw on Kurukshetra.
    - `chariot_archer_ready`: Braced chariot-platform archer stance with wind sway.
    - `conch_war_call`: Raising the sacred war conch (shankha) to sound the battle call.
    - `mace_duel_charge`: Explosive Gada-yuddha forward charge & overhead swing.
    - `heroic_counsel_talk`: Noble sabha / battlefield counsel pose with live viseme & blink.
    """
    p_norm = _normalize_war_preset(preset) or "kurukshetra_bow_draw"
    v_norm = _normalize_view(view)
    if v_norm not in ("front", "3/4", "side"):
        v_norm = "3/4"
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    wave = math.sin(ph * 2.0 * math.pi)
    tension = 0.5 - 0.5 * math.cos(ph * 2.0 * math.pi)  # 0 -> 1 -> 0 smooth beat

    if p_norm == "kurukshetra_bow_draw":
        if v_norm == "front":
            arms = {
                "L": {"upper": round(78.0 + 10.0 * tension, 1), "fore": round(8.0 + 4.0 * tension, 1), "hand": "fist", "hold_angle": round(-8.0 * tension, 1)},
                "R": {"upper": round(52.0 + 14.0 * tension, 1), "fore": round(76.0 + 16.0 * tension, 1), "hand": "fist", "hold_angle": round(-18.0 * tension, 1)},
            }
            tilt = round(2.5 + 2.0 * tension, 1)
            head_tilt = round(-3.0 - 1.5 * tension, 1)
        elif v_norm == "side":
            arms = {
                "L": {"upper": round(84.0 + 6.0 * tension, 1), "fore": round(6.0, 1), "hand": "fist", "hold_angle": round(-4.0 * tension, 1)},
                "R": {"upper": round(28.0 - 10.0 * tension, 1), "fore": round(88.0 + 14.0 * tension, 1), "hand": "fist", "hold_angle": round(-12.0 * tension, 1)},
            }
            tilt = round(4.5 + 2.5 * tension, 1)
            head_tilt = round(-2.0, 1)
        else:  # 3/4
            arms = {
                "L": {"upper": round(82.0 + 8.0 * tension, 1), "fore": round(6.0 + 4.0 * tension, 1), "hand": "fist", "hold_angle": round(-6.0 * tension, 1)},
                "R": {"upper": round(48.0 + 14.0 * tension, 1), "fore": round(82.0 + 16.0 * tension, 1), "hand": "fist", "hold_angle": round(-16.0 * tension, 1)},
            }
            tilt = round(3.5 + 2.2 * tension, 1)
            head_tilt = round(-3.0 - 1.5 * tension, 1)
        return {
            "preset": p_norm,
            "default_emotion": "stern",
            "stance": "wide",
            "tilt": tilt,
            "head_tilt": head_tilt,
            "brow_dy": round(2.5 + 1.5 * tension, 1),
            "cloth_sway": round(0.45 + 0.35 * wave, 3),
            "hair_sway": round(0.38 + 0.30 * wave, 3),
            "pallu_sway": round(0.50 + 0.35 * wave, 3),
            "arm_overrides": arms,
            "wind_xy": (round(1.25 + 0.35 * tension, 2), -0.14),
            "cloth_material": "heavy_zari_drape",
            "bokeh_theme": "ember_sparks",
            "lighting_preset": "golden_hour_rim",
        }

    if p_norm == "chariot_archer_ready":
        bounce = math.sin(ph * 4.0 * math.pi)
        if v_norm == "front":
            arms = {
                "L": {"upper": round(64.0 + 10.0 * tension, 1), "fore": round(16.0 + 5.0 * bounce, 1), "hand": "fist", "hold_angle": round(-10.0, 1)},
                "R": {"upper": round(34.0 + 10.0 * tension, 1), "fore": round(62.0 + 12.0 * tension, 1), "hand": "fist", "hold_angle": round(-14.0, 1)},
            }
            tilt = round(2.0 + 2.0 * wave, 1)
        elif v_norm == "side":
            arms = {
                "L": {"upper": round(76.0 + 10.0 * tension, 1), "fore": round(10.0 + 4.0 * bounce, 1), "hand": "fist", "hold_angle": round(-8.0, 1)},
                "R": {"upper": round(18.0 + 8.0 * tension, 1), "fore": round(72.0 + 12.0 * tension, 1), "hand": "fist", "hold_angle": round(-12.0, 1)},
            }
            tilt = round(4.0 + 2.2 * wave, 1)
        else:  # 3/4
            arms = {
                "L": {"upper": round(70.0 + 10.0 * tension, 1), "fore": round(14.0 + 5.0 * bounce, 1), "hand": "fist", "hold_angle": round(-9.0, 1)},
                "R": {"upper": round(32.0 + 10.0 * tension, 1), "fore": round(68.0 + 12.0 * tension, 1), "hand": "fist", "hold_angle": round(-14.0, 1)},
            }
            tilt = round(3.0 + 2.0 * wave, 1)
        return {
            "preset": p_norm,
            "default_emotion": "fierce",
            "stance": "wide",
            "tilt": tilt,
            "head_tilt": round(-2.0 + 1.5 * bounce, 1),
            "brow_dy": 3.0,
            "cloth_sway": round(0.70 + 0.30 * wave, 3),
            "hair_sway": round(0.62 + 0.28 * wave, 3),
            "pallu_sway": round(0.75 + 0.30 * wave, 3),
            "arm_overrides": arms,
            "wind_xy": (round(1.65 + 0.35 * bounce, 2), -0.22),
            "cloth_material": "cotton_uttariya",
            "bokeh_theme": "ember_sparks",
            "lighting_preset": "golden_hour_rim",
        }

    if p_norm == "conch_war_call":
        swell = tension
        if v_norm == "front":
            arms = {
                "L": {"upper": round(-52.0 - 10.0 * swell, 1), "fore": round(-92.0 - 10.0 * swell, 1), "hand": "fist", "hold": "shankha", "hold_angle": round(-18.0 - 8.0 * swell, 1)},
                "R": {"upper": round(28.0 - 8.0 * swell, 1), "fore": round(-24.0 - 12.0 * swell, 1), "hand": "open", "hold": None},
            }
            head_tilt = round(-5.0 - 4.0 * swell, 1)
        elif v_norm == "side":
            arms = {
                "L": {"upper": round(-64.0 - 10.0 * swell, 1), "fore": round(-78.0 - 10.0 * swell, 1), "hand": "fist", "hold": "shankha", "hold_angle": round(-22.0 - 6.0 * swell, 1)},
                "R": {"upper": round(22.0 - 6.0 * swell, 1), "fore": round(-18.0 - 10.0 * swell, 1), "hand": "open", "hold": None},
            }
            head_tilt = round(-6.0 - 5.0 * swell, 1)
        else:  # 3/4
            arms = {
                "L": {"upper": round(-58.0 - 10.0 * swell, 1), "fore": round(-86.0 - 10.0 * swell, 1), "hand": "fist", "hold": "shankha", "hold_angle": round(-20.0 - 8.0 * swell, 1)},
                "R": {"upper": round(25.0 - 8.0 * swell, 1), "fore": round(-22.0 - 10.0 * swell, 1), "hand": "open", "hold": None},
            }
            head_tilt = round(-5.5 - 4.5 * swell, 1)
        return {
            "preset": p_norm,
            "default_emotion": "stern",
            "stance": "wide",
            "tilt": round(-2.5 - 2.0 * swell, 1),
            "head_tilt": head_tilt,
            "brow_dy": 2.0,
            "viseme": "O" if swell >= 0.35 else "M",
            "cloth_sway": round(0.55 + 0.35 * swell, 3),
            "hair_sway": round(0.45 + 0.30 * swell, 3),
            "pallu_sway": round(0.60 + 0.35 * swell, 3),
            "arm_overrides": arms,
            "wind_xy": (round(1.35 + 0.45 * swell, 2), -0.25),
            "cloth_material": "heavy_zari_drape",
            "bokeh_theme": "marigold_diya",
            "lighting_preset": "golden_hour_rim",
        }

    if p_norm == "mace_duel_charge":
        # Swing arc: wind-up -> high heroic overhead mace charge -> forward slam
        swing = math.sin(ph * 2.0 * math.pi)
        if v_norm == "front":
            arms = {
                "L": {"upper": round(46.0 + 14.0 * swing, 1), "fore": round(44.0 + 12.0 * swing, 1), "hand": "fist"},
                "R": {"upper": round(112.0 + 24.0 * tension, 1), "fore": round(36.0 - 16.0 * tension, 1), "hand": "fist", "hold_angle": round(-24.0 + 32.0 * tension, 1)},
            }
            tilt = round(4.0 + 3.0 * tension, 1)
        elif v_norm == "side":
            arms = {
                "L": {"upper": round(38.0 + 14.0 * swing, 1), "fore": round(48.0 + 10.0 * swing, 1), "hand": "fist"},
                "R": {"upper": round(120.0 + 26.0 * tension, 1), "fore": round(28.0 - 14.0 * tension, 1), "hand": "fist", "hold_angle": round(-28.0 + 36.0 * tension, 1)},
            }
            tilt = round(6.5 + 3.5 * tension, 1)
        else:  # 3/4
            arms = {
                "L": {"upper": round(44.0 + 14.0 * swing, 1), "fore": round(46.0 + 12.0 * swing, 1), "hand": "fist"},
                "R": {"upper": round(116.0 + 24.0 * tension, 1), "fore": round(32.0 - 16.0 * tension, 1), "hand": "fist", "hold_angle": round(-26.0 + 34.0 * tension, 1)},
            }
            tilt = round(5.5 + 3.2 * tension, 1)
        return {
            "preset": p_norm,
            "default_emotion": "angry",
            "stance": "wide",
            "tilt": tilt,
            "head_tilt": round(2.5 + 2.0 * tension, 1),
            "brow_dy": 4.0,
            "cloth_sway": round(0.75 + 0.35 * swing, 3),
            "hair_sway": round(0.65 + 0.30 * swing, 3),
            "pallu_sway": round(0.80 + 0.35 * swing, 3),
            "arm_overrides": arms,
            "ensure_mace_if_unarmed": True,
            "wind_xy": (round(1.80 + 0.40 * tension, 2), -0.18),
            "cloth_material": "heavy_zari_drape",
            "bokeh_theme": "ember_sparks",
            "lighting_preset": "yajna_fire_flicker",
        }

    # heroic_counsel_talk
    viseme_cycle = ("M", "A", "E", "O", "A", "E", "M", "O")
    vis_idx = int(ph * len(viseme_cycle)) % len(viseme_cycle)
    blink_val = 0.85 if (0.76 <= ph <= 0.84) else 0.0
    gesture = math.sin(ph * 2.0 * math.pi)
    if v_norm == "front":
        arms = {
            "L": {"upper": round(20.0 + 8.0 * gesture, 1), "fore": round(42.0 + 12.0 * gesture, 1), "hand": "open", "hold": None},
            "R": {"upper": round(34.0 + 14.0 * gesture, 1), "fore": round(68.0 + 14.0 * gesture, 1), "hand": "open", "hold": None},
        }
    elif v_norm == "side":
        arms = {
            "L": {"upper": round(18.0 + 6.0 * gesture, 1), "fore": round(38.0 + 10.0 * gesture, 1), "hand": "open", "hold": None},
            "R": {"upper": round(38.0 + 14.0 * gesture, 1), "fore": round(62.0 + 14.0 * gesture, 1), "hand": "open", "hold": None},
        }
    else:  # 3/4
        arms = {
            "L": {"upper": round(18.0 + 8.0 * gesture, 1), "fore": round(40.0 + 12.0 * gesture, 1), "hand": "open", "hold": None},
            "R": {"upper": round(36.0 + 14.0 * gesture, 1), "fore": round(66.0 + 14.0 * gesture, 1), "hand": "open", "hold": None},
        }
    return {
        "preset": "heroic_counsel_talk",
        "default_emotion": "serene",
        "stance": "straight",
        "tilt": round(1.0 + 1.2 * gesture, 1),
        "head_tilt": round(2.5 * gesture, 1),
        "head_nod_dy": round(2.2 * math.sin(ph * 4.0 * math.pi), 2),
        "brow_dy": round(-1.0 + 1.0 * abs(gesture), 1),
        "viseme": viseme_cycle[vis_idx],
        "blink": blink_val if blink_val > 0 else None,
        "cloth_sway": round(0.25 + 0.18 * gesture, 3),
        "hair_sway": round(0.20 + 0.15 * gesture, 3),
        "pallu_sway": round(0.28 + 0.18 * gesture, 3),
        "arm_overrides": arms,
        "wind_xy": (0.85, -0.08),
        "cloth_material": "cotton_uttariya",
        "bokeh_theme": "marigold_diya",
        "lighting_preset": "golden_hour_rim",
    }


# ---------------------------------------------------------------------------
# Full-HD 1920x1080 Anime Cinema Finishing Pipeline
# ---------------------------------------------------------------------------

def _build_kurukshetra_cinema_backdrop_svg(
    width: int,
    height: int,
    cx: float,
    feet_y: float,
    phase: float,
    uid_prefix: str,
) -> str:
    """Warm golden-hour Kurukshetra atmospheric backdrop delegated to high_detail_backdrop_router."""
    try:
        import high_detail_backdrop_router as _hdbr
        _bg_svg = _hdbr.build_high_detail_backdrop_svg(
            "kurukshetra_dusk",
            width=int(width),
            height=int(height),
            t=float(phase),
            uid=f"{uid_prefix}_kuru_hdbg",
        )
        if _bg_svg:
            _inner = re.sub(r"^\s*<svg\b[^>]*>", "", _bg_svg, count=1)
            _inner = re.sub(r"</svg>\s*$", "", _inner, count=1)
            return f'<g id="{uid_prefix}_kuru_bg">{_inner}</g>'
    except Exception:
        pass

    sun_x = round(cx + width * 0.18, 1)
    sun_y = round(height * 0.24, 1)
    horizon_y = round(feet_y - height * 0.18, 1)
    dust_drift = round(math.sin(phase * 2.0 * math.pi) * (width * 0.012), 1)
    sky_id = f"{uid_prefix}_kuru_sky"
    sun_id = f"{uid_prefix}_kuru_sun"
    ground_id = f"{uid_prefix}_kuru_gnd"

    return (
        f'<defs>'
        f'<linearGradient id="{sky_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{KURUKSHETRA_SKY_TOP}"/>'
        f'<stop offset="52%" stop-color="{KURUKSHETRA_SKY_MID}"/>'
        f'<stop offset="78%" stop-color="{KURUKSHETRA_HORIZON}"/>'
        f'<stop offset="100%" stop-color="{KURUKSHETRA_GROUND}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{sun_id}" cx="{sun_x}" cy="{sun_y}" r="{round(max(width, height) * 0.48, 1)}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{WARM_CREAM_BG}" stop-opacity="0.72"/>'
        f'<stop offset="38%" stop-color="{KURUKSHETRA_RIM_GOLD}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{KURUKSHETRA_SKY_MID}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{ground_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{KURUKSHETRA_DUST}" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="{WARM_SHADOW}" stop-opacity="0.30"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g id="{uid_prefix}_kuru_bg">'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{sky_id})"/>'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{sun_id})"/>'
        # Distant warm battlefield mist bands (depth parallax cues)
        f'<ellipse cx="{round(width * 0.28 + dust_drift, 1)}" cy="{round(horizon_y + 18, 1)}" '
        f'rx="{round(width * 0.42, 1)}" ry="{round(height * 0.09, 1)}" '
        f'fill="{KURUKSHETRA_HORIZON}" opacity="0.34"/>'
        f'<ellipse cx="{round(width * 0.74 - dust_drift, 1)}" cy="{round(horizon_y + 32, 1)}" '
        f'rx="{round(width * 14.0, 1)}" ry="{round(height * 0.11, 1)}" '
        f'fill="{KURUKSHETRA_DUST}" opacity="0.38"/>'
        # Ground plane wash below horizon
        f'<rect x="0" y="{horizon_y}" width="{width}" height="{round(height - horizon_y, 1)}" '
        f'fill="url(#{ground_id})"/>'
        f'</g>'
    )


def _build_hd_cinema_vignette_svg(width: int, height: int, uid_prefix: str) -> str:
    """Subtle warm-umber theatrical lens vignette preserving razor-sharp center clarity."""
    vig_id = f"{uid_prefix}_hd_vig"
    r = round(math.hypot(width, height) * 0.56, 1)
    return (
        f'<defs>'
        f'<radialGradient id="{vig_id}" cx="{width * 0.5:.1f}" cy="{height * 0.47:.1f}" '
        f'r="{r}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="56%" stop-color="{KURUKSHETRA_VIGNETTE}" stop-opacity="0.0"/>'
        f'<stop offset="84%" stop-color="{KURUKSHETRA_VIGNETTE}" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="{KURUKSHETRA_VIGNETTE}" stop-opacity="0.30"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{vig_id})" pointer-events="none"/>'
    )


def _apply_hd_line_craft_scaling(char_svg: str, width: int, height: int) -> str:
    """Crisp 1080p line-craft scaling: keep faces, eyes, and royal armours razor-sharp
    with geometricPrecision and calibrated hairline-to-contour stroke hierarchy."""
    if not char_svg:
        return char_svg
    # Scale strokes gently when rendering at >=1600w so contours read like theatrical cel ink
    scale_factor = _safe_float(min(width / 1280.0, height / 720.0), 1.0, 0.75, 1.8)
    if scale_factor > 1.05:
        # Subtle tightening (0.90x relative to raw upscale) keeps facial & armour details crisp
        mult = round(0.92, 3)

        def _adj(m: re.Match) -> str:
            val = _safe_float(m.group(1), 2.0, 0.4, 24.0)
            # Keep fine eye/filigree strokes delicate; tighten heavy strokes slightly
            new_val = max(0.7, round(val * mult, 2))
            return f'stroke-width="{new_val}"'

        char_svg = _STROKE_W_RE.sub(_adj, char_svg)
    return f'<g shape-rendering="geometricPrecision">{char_svg}</g>'


def _compose_hd_anime_character_svg(
    fig: Any,
    width: int,
    height: int,
    cx: float,
    cy: float,
    sc: float,
    feet_y: float,
    view: str,
    phase: float,
    uid_prefix: str,
    boil: int,
    lighting_preset: str = "golden_hour_rim",
    bokeh_theme: str = "ember_sparks",
    cloth_material: str = "cotton_uttariya",
    wind_xy: Tuple[float, float] = (1.25, -0.15),
    include_cloth_trail: bool = True,
    include_hair_trail: bool = True,
) -> str:
    """Compose Full-HD 1920x1080 Anime Cinema layers around an articulated Figure:
    1. Warm golden-hour Kurukshetra atmospheric backdrop
    2. `anime_lighting_cinema` grounded contact AO & directional cast shadow + back rim halo
    3. `anime_cloth_hair_physics` billowing uttariya & hair trails (anchored cleanly behind hero)
    4. Crisp 1080p line-craft hero layer (faces & royal armours razor-sharp)
    5. `anime_lighting_cinema` subtle front rim accent + `anime_camera_optics` perimeter bokeh & vignette
    """
    fig_height_px = max(180.0, round(1380.0 * sc, 1))
    facing = int(getattr(fig, "facing", 1) or 1)
    if facing not in (-1, 1):
        facing = 1

    # 1. Backdrop
    back_parts: List[str] = [
        _build_kurukshetra_cinema_backdrop_svg(width, height, cx, feet_y, phase, uid_prefix)
    ]

    # 2. Grounded Contact AO + Cast Shadow & Back Rim Light Halo (`anime_lighting_cinema`)
    try:
        import anime_lighting_cinema as alc
        ao_svg = alc.render_contact_ao_and_cast_shadow_svg(
            cx=cx,
            gy=feet_y,
            width=width,
            height=height,
            view=view,
            preset=lighting_preset,
            contact_type="feet",
            figure_height=fig_height_px,
            phase=phase,
            scale=max(0.5, sc * 1.65),
            uid=f"{uid_prefix}_ao",
        )
        back_parts.append(cfc.strip_outer_svg(ao_svg))

        rim_back = alc.render_rim_light_halo_svg(
            cx=cx,
            gy=feet_y,
            width=width,
            height=height,
            view=view,
            preset=lighting_preset,
            figure_height=fig_height_px,
            intensity=0.88,
            phase=phase,
            layer="back",
            uid=f"{uid_prefix}_rimb",
        )
        back_parts.append(cfc.strip_outer_svg(rim_back))
    except Exception:
        shadow_rx = round(155.0 * sc, 1)
        shadow_ry = round(26.0 * sc, 1)
        back_parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{feet_y:.1f}" rx="{shadow_rx}" ry="{shadow_ry}" '
            f'fill="{WARM_SHADOW}" opacity="0.32"/>'
        )

    # 3. Billowing Uttariya & Hair Trails (`anime_cloth_hair_physics`) in Back-Z behind hero
    try:
        import anime_cloth_hair_physics as achp
        # Anchor behind trailing shoulder & nape (Figure pivot cy=745 -> shoulders ~cy+55*sc, nape ~cy-45*sc)
        trail_dir = -1 if facing >= 0 else 1
        trail_wind = (round(trail_dir * abs(_safe_float(wind_xy[0], 1.25)), 2), round(_safe_float(wind_xy[1], -0.12), 2))
        if include_cloth_trail:
            sh_x = round(cx + trail_dir * (68.0 * sc), 1)
            sh_y = round(cy + 65.0 * sc, 1)
            uttariya_svg = achp.render_cloth_ribbon_svg(
                anchor_xy=(sh_x, sh_y),
                material=cloth_material,
                length=round(380.0 * sc, 1),
                width_px=round(58.0 * sc, 1),
                phase=phase,
                velocity_xy=(round(trail_wind[0] * 14.0, 2), round(trail_wind[1] * 0.3, 2)),
                wind_xy=trail_wind,
                facing=trail_dir,
                view=view,
                uid=f"{uid_prefix}_uttariya",
            )
            back_parts.append(f'<g opacity="0.88">{cfc.strip_outer_svg(uttariya_svg)}</g>')

        if include_hair_trail:
            nape_x = round(cx + trail_dir * (38.0 * sc), 1)
            nape_y = round(cy - 45.0 * sc, 1)
            hair_svg = achp.render_hair_inertia_svg(
                anchor_xy=(nape_x, nape_y),
                material="flowing_jata_hair",
                strands=4,
                length=round(220.0 * sc, 1),
                phase=phase,
                velocity_xy=(round(trail_wind[0] * 9.0, 2), 0.0),
                wind_xy=trail_wind,
                facing=trail_dir,
                view=view,
                uid=f"{uid_prefix}_hair",
            )
            back_parts.append(f'<g opacity="0.78">{cfc.strip_outer_svg(hair_svg)}</g>')
    except Exception:
        pass

    # 4. Mid-Z Crisp 1080p Hero Puppet (use fig.svg() directly so Back-Z cinema layers stay 100% visible!)
    hero_inner = fig.svg() if hasattr(fig, "svg") else cfc.strip_outer_svg(crayon_human.scene([fig], bg="", w=width, h=height, boil=boil))
    hero_sharp = _apply_hd_line_craft_scaling(hero_inner, width, height)

    # 5. Front-Z Cinema Finishing: subtle rim accent + perimeter Kurukshetra bokeh + lens vignette
    front_parts: List[str] = []
    try:
        import anime_lighting_cinema as alc
        rim_front = alc.render_rim_light_halo_svg(
            cx=cx,
            gy=feet_y,
            width=width,
            height=height,
            view=view,
            preset=lighting_preset,
            figure_height=fig_height_px,
            intensity=0.42,
            phase=phase,
            layer="front",
            uid=f"{uid_prefix}_rimf",
        )
        front_parts.append(f'<g opacity="0.58">{cfc.strip_outer_svg(rim_front)}</g>')
    except Exception:
        pass

    try:
        import anime_camera_optics as aco
        bokeh_svg = aco.render_foreground_bokeh_svg(
            width=width,
            height=height,
            t=phase,
            theme=bokeh_theme,
            count=14,
            focus_depth=0.5,
            fg_depth=0.0,
            seed=42,
            edge_frame_bias=0.80,
            id_prefix=f"{uid_prefix}_bokeh",
            standalone=False,
        )
        front_parts.append(f'<g opacity="0.72">{cfc.strip_outer_svg(bokeh_svg)}</g>')
    except Exception:
        pass

    front_parts.append(_build_hd_cinema_vignette_svg(width, height, uid_prefix))

    combined = "\n".join(back_parts + [hero_sharp] + front_parts)
    return combined


def apply_hd_anime_cinema_pil(
    pil_image: Any,
    *,
    preset: str = "golden_hour_rim",
    phase: float = 0.5,
    rim_strength: float = 0.45,
    warm_bloom: float = 0.30,
    vignette_strength: float = 0.22,
    grain_strength: float = 0.016,
) -> Any:
    """Optional PIL cinema post-finishing pass combining `anime_lighting_cinema` and
    `anime_camera_optics` warm crayon gamut enforcement while keeping 1080p linework crisp."""
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    img = pil_image
    try:
        import anime_lighting_cinema as alc
        img = alc.apply_cinema_lighting_pil(
            img,
            preset=preset,
            phase=ph,
            rim_strength=_safe_float(rim_strength, 0.45, 0.0, 1.0),
            ao_strength=0.32,
            vignette_strength=_safe_float(vignette_strength, 0.22, 0.0, 0.8),
            warm_bloom=_safe_float(warm_bloom, 0.30, 0.0, 0.8),
            grain_strength=_safe_float(grain_strength, 0.016, 0.0, 0.08),
        )
    except Exception:
        pass
    try:
        import anime_camera_optics as aco
        img = aco.enforce_warm_crayon_gamut_pil(img, preset="storybook_parchment")
    except Exception:
        pass
    return img


def _finalize_svg(
    svg_str: str,
    width: int,
    height: int,
    uid_prefix: str,
    bg: Optional[str] = None,
    add_grain: bool = False,
    grain_intensity: float = 0.14,
) -> str:
    """Guarantee xmlns:xlink, crayon_human.DEFS, unique scoped IDs, and valid XML."""
    body = cfc.strip_outer_svg(svg_str)
    scoped_body = cfc.scope_svg_ids(body, f"{uid_prefix}_sc", strip_global_filters=True)
    if add_grain:
        try:
            import anime_fx_crayon_grain
            grain_svg = anime_fx_crayon_grain.crayon_paper_grain_overlay(
                w=width,
                h=height,
                intensity=_safe_float(grain_intensity, 0.14, 0.02, 0.30),
                tone="parchment",
                seed=5,
                uid=f"{uid_prefix}_grain",
            )
            scoped_body = scoped_body + "\n" + cfc.scope_svg_ids(
                cfc.strip_outer_svg(grain_svg), f"{uid_prefix}_gr", strip_global_filters=True
            )
        except Exception:
            pass
    out = cfc.wrap_canvas(
        scoped_body,
        width=width,
        height=height,
        bg=bg,
        uid=f"{uid_prefix}_wrap",
        clip_border=True,
    )
    out = cfc.ensure_crayon_defs(out)
    return out


_PROPORTION_MODE_TLS = threading.local()
_PROPORTION_MODE_PATCH_LOCK = threading.Lock()


def _normalize_proportion_mode(proportion_mode: Any) -> str:
    pm = str(proportion_mode or "storybook").strip().lower()
    return pm if pm else "storybook"


def _ensure_figure_proportion_mode_hook() -> bool:
    """Idempotently install a thread-local default proportion_mode hook on crayon_human.Figure.__init__."""
    orig_init = crayon_human.Figure.__init__
    if getattr(orig_init, "_pqa_pm_wrapped", False):
        return True
    try:
        sig = inspect.signature(orig_init)
    except Exception:
        return False
    if "proportion_mode" not in sig.parameters:
        return False
    with _PROPORTION_MODE_PATCH_LOCK:
        cur_init = crayon_human.Figure.__init__
        if getattr(cur_init, "_pqa_pm_wrapped", False):
            return True

        @functools.wraps(cur_init)
        def _wrapped_init(self, *args, **kwargs):
            active_pm = getattr(_PROPORTION_MODE_TLS, "mode", None)
            if active_pm and active_pm != "storybook" and "proportion_mode" not in kwargs:
                kwargs["proportion_mode"] = active_pm
            return cur_init(self, *args, **kwargs)

        _wrapped_init._pqa_pm_wrapped = True  # type: ignore[attr-defined]
        crayon_human.Figure.__init__ = _wrapped_init  # type: ignore[method-assign]
        return True


@contextlib.contextmanager
def _proportion_mode_context(proportion_mode: Optional[str]):
    """Thread-safe context manager applying `proportion_mode` to all Figure(...) calls inside builders."""
    pm = _normalize_proportion_mode(proportion_mode)
    if pm == "storybook":
        yield
        return
    _ensure_figure_proportion_mode_hook()
    prev = getattr(_PROPORTION_MODE_TLS, "mode", None)
    _PROPORTION_MODE_TLS.mode = pm
    try:
        yield
    finally:
        _PROPORTION_MODE_TLS.mode = prev


def _call_builder_safely(
    builder: Callable[..., Any],
    uid: str,
    view: str,
    emotion: str,
    body_type: Optional[str],
    phase: float,
    extra_kwargs: Dict[str, Any],
    proportion_mode: str = "storybook",
) -> Any:
    """Invoke any canon or custom external character builder while gracefully filtering
    unsupported kwargs and bridging `em` vs `expression` signatures."""
    sway = math.sin(phase * 2.0 * math.pi)
    desired: Dict[str, Any] = {
        "uid": uid,
        "view": view,
        "phase": _safe_float(extra_kwargs.get("phase"), phase, 0.0, 1.0),
        "hair_sway": _safe_float(extra_kwargs.get("hair_sway"), round(sway * 9.0, 3), -45.0, 45.0),
        "cloth_sway": _safe_float(extra_kwargs.get("cloth_sway"), round(sway * 12.0, 3), -45.0, 45.0),
        "pallu_sway": _safe_float(extra_kwargs.get("pallu_sway"), round(sway * 14.0, 3), -45.0, 45.0),
        "jewel_sway": _safe_float(extra_kwargs.get("jewel_sway"), round(sway * 0.25, 3), -2.5, 2.5),
    }
    if body_type:
        try:
            desired["body_type"] = crayon_human.resolve_body_type(body_type)
        except Exception:
            desired["body_type"] = body_type
    for k in (
        "facing", "pose", "stance", "tilt", "head_tilt", "head_nod_dy", "neck_sway",
        "eyes", "blink", "brow_dy", "gaze", "eye_pop", "viseme", "mouth_open", "mouth_width", "lid",
        "lid_slope_deg", "lower_lid_push", "glabella_tension",
        "hip_dx", "hip_dy", "squash_y", "leg_L_foot", "leg_R_foot", "bow_draw_pull",
        "hold", "phase", "cloth_sway", "hair_sway", "pallu_sway", "jewel_sway",
        "halo", "aura", "arms", "legs", "arm_overrides", "leg_overrides",
        "pose_dict", "pose_preset", "front_pose", "front_pose_phase",
        "muscle", "build", "age", "side_combat_fan",
        "with_banner", "banner_sway", "unarmed", "hide_hand_weapon",
        "combat_combo", "combat_phase", "arm_swings",
        "light_azimuth_deg", "light_elevation_deg", "n_arms", "pelvis_tilt", "chest_bend",
        "breath", "head_stabilize",
    ):
        if k in extra_kwargs and extra_kwargs[k] is not None:
            desired[k] = extra_kwargs[k]

    pm_norm = _normalize_proportion_mode(
        proportion_mode if proportion_mode != "storybook" else extra_kwargs.get("proportion_mode", "storybook")
    )
    if pm_norm != "storybook":
        try:
            _fig_params = inspect.signature(crayon_human.Figure.__init__).parameters
            if "proportion_mode" in _fig_params:
                desired["proportion_mode"] = pm_norm
        except Exception:
            pass

    try:
        sig = inspect.signature(builder)
        params = sig.parameters
        has_varkw = any(
            p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
        )
        # Bridge external cast modules using `em=` (like mahabharata_day1_cast) vs `expression=`
        _explicit_expr = extra_kwargs.get("expression") or extra_kwargs.get("em")
        _effective_emo = (
            emotion
            if (emotion is not None and str(emotion).strip() and str(emotion).strip().lower() != "serene")
            else (_explicit_expr if (_explicit_expr is not None and str(_explicit_expr).strip()) else emotion)
        )
        if "em" in params and "expression" not in params:
            desired["em"] = _effective_emo
            desired.pop("expression", None)
        else:
            desired["expression"] = _effective_emo
            desired.pop("em", None)

        # Do not pass `phase` to **kwargs builders that forward **o straight into Figure(**o),
        # because Figure.__init__ does not accept `phase` (avoids TypeError fallback stripping!).
        if "phase" not in params:
            desired.pop("phase", None)

        # Kit v111.0.0 FIX: Preserve `arm_overrides` intact for all builders with `arm_overrides` OR `**kwargs`
        # (crayon_human.Figure.__init__ natively applies `arm_overrides` while keeping canonical held weapons!).
        # Only convert `arm_overrides` -> `arms=[...]` for legacy fixed-signature builders lacking both.
        if (
            "arm_overrides" in desired
            and "arm_overrides" not in params
            and not has_varkw
            and "arms" in params
            and "arms" not in desired
        ):
            ao = desired.pop("arm_overrides")
            hold_prop = desired.get("hold")
            if isinstance(ao, dict):
                built_arms = []
                for side in ("L", "R"):
                    sd = ao.get(side) if isinstance(ao.get(side), dict) else {}
                    arm_hold = sd.get("hold") or (hold_prop if side == "R" and hold_prop else None)
                    built_arms.append(crayon_human.Arm(
                        side,
                        upper=float(sd.get("upper", -22.0 if side == "L" else 22.0)),
                        fore=float(sd.get("fore", -28.0 if side == "L" else 28.0)),
                        hand=sd.get("hand", "hold" if arm_hold else "open"),
                        hold=arm_hold,
                        hold_angle=float(sd.get("hold_angle", 0.0)),
                    ))
                desired["arms"] = built_arms

        if has_varkw:
            filtered = desired
        else:
            filtered = {k: v for k, v in desired.items() if k in params}
    except Exception:
        params = {}
        filtered = {"uid": uid, "view": view}

    with _proportion_mode_context(pm_norm):
        try:
            return builder(**filtered)
        except TypeError:
            # If builder forwards **kw directly into crayon_human.Figure, retry with ONLY explicit builder params + Figure params!
            try:
                fig_params = inspect.signature(crayon_human.Figure.__init__).parameters
                fig_safe = {
                    k: v for k, v in filtered.items()
                    if k in fig_params or k in params
                }
                if len(fig_safe) < len(filtered):
                    return builder(**fig_safe)
            except Exception:
                pass
            # Fallback retry with minimal core args
            minimal = {k: v for k, v in filtered.items() if k in ("uid", "view", "em", "expression", "facing")}
            try:
                return builder(**minimal)
            except TypeError:
                return builder(uid=uid, view=view)


def _merge_arm_overrides(
    base_overrides: Optional[Dict[str, Any]],
    user_overrides: Optional[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not base_overrides and not user_overrides:
        return None
    if not base_overrides:
        return user_overrides
    if not user_overrides:
        return base_overrides
    if isinstance(base_overrides, dict) and isinstance(user_overrides, dict):
        merged: Dict[str, Any] = {}
        for k, v in base_overrides.items():
            merged[k] = dict(v) if isinstance(v, dict) else v
        for k, v in user_overrides.items():
            if k in merged and isinstance(merged[k], dict) and isinstance(v, dict):
                merged[k].update(v)
            else:
                merged[k] = v
        return merged
    return user_overrides


# ---------------------------------------------------------------------------
# Public API 1: quick_character
# ---------------------------------------------------------------------------

def quick_character(
    canon: Any = "durga",
    view: str = "3/4",
    emotion: Optional[str] = None,
    garment: Any = None,
    armour: Any = None,
    body_type: Optional[str] = None,
    phase: float = 0.0,
    width: Optional[int] = None,
    height: Optional[int] = None,
    bg: str = WARM_PARCHMENT_BG,
    uid: Optional[str] = None,
    *,
    preset: Optional[str] = None,
    clip: Optional[str] = None,
    clip_u: Optional[float] = None,
    pose_state: Optional[Dict[str, Any]] = None,
    proportion_mode: str = "storybook",
    hd_anime: bool = False,
    preserve_handedness: bool = False,
    actor_fx_stack: Optional[Sequence[Any]] = None,
    figure_builder: Optional[Callable[..., Any]] = None,
    figure: Optional[Any] = None,
    **kwargs: Any,
) -> str:
    """Render any canon or registered custom episode actor as a crisp `<svg>`.

    Features (v96.0.0):
    - Supports registered external cast actors (`register_custom_puppet_actor`), direct
      `figure_builder=` callables, or pre-built `crayon_human.Figure` instances (`figure=`).
    - Supports 5 Mahabharata war puppet presets via `preset=`:
      `kurukshetra_bow_draw`, `chariot_archer_ready`, `conch_war_call`,
      `mace_duel_charge`, and `heroic_counsel_talk` across `front`, `3/4`, and `side`.
    - Optional Full-HD 1920x1080 Anime Cinema Finishing Mode (`hd_anime=True`) composing
      `anime_lighting_cinema`, `anime_camera_optics`, `anime_cloth_hair_physics`, and
      crisp 1080p line-craft scaling while keeping faces & royal armours razor-sharp.
    - Accepts `width=/height=`, `w=/h=`, or `size=(W, H)`; `NaN`/`Inf` safe.
    - Automatically clears base lower garment layers before compositing `garment_engine`
      lower garments (eliminating white dhoti bleed!).
    - Always embeds `crayon_human.DEFS` + `xmlns:xlink` with zero duplicate SVG IDs.
    """
    hd_mode = bool(hd_anime or kwargs.get("cinema") or kwargs.get("hd_mode"))
    default_w = 1920.0 if hd_mode else 1280.0
    default_h = 1080.0 if hd_mode else 720.0
    w, h = _sanitize_dims(width, height, kwargs, default_w=default_w, default_h=default_h)
    ph = _safe_float(phase, 0.0, 0.0, 1.0)
    bg_clean = _sanitize_bg(bg)
    v_norm, eff_facing = _resolve_view_and_facing(view, kwargs.get("facing"))

    # Resolve optional Mahabharata war preset
    raw_preset = preset or kwargs.get("war_preset") or kwargs.get("puppet_preset")
    preset_norm = _normalize_war_preset(raw_preset)
    preset_spec: Optional[Dict[str, Any]] = None
    if preset_norm is not None:
        preset_spec = get_war_preset_spec(preset_norm, view=v_norm, phase=ph)

    # Resolve emotion (explicit caller emotion overrides preset default; else "serene")
    if emotion is not None and str(emotion).strip():
        emo_norm = _normalize_emotion(emotion)
    elif preset_spec is not None:
        emo_norm = _normalize_emotion(preset_spec.get("default_emotion", "stern"))
    else:
        emo_norm = "serene"

    label_seed = (
        getattr(canon, "uid", None)
        if isinstance(canon, crayon_human.Figure)
        else (getattr(figure_builder, "__name__", None) if callable(figure_builder) else str(canon))
    )
    uid_prefix = uid or _next_uid(f"qc_{str(label_seed or 'hero')[:8]}")

    # 40-deg high-angle & 60-deg birdseye path
    if v_norm in ("high_angle_40", "birdseye_60") and figure is None and not isinstance(canon, crayon_human.Figure):
        import birdseye_characters_40_60 as bc40

        canon_name, _ = _resolve_canon(canon)
        if canon_name not in bc40.SUPPORTED_CANONS:
            matches = difflib.get_close_matches(canon_name, list(bc40.SUPPORTED_CANONS), n=1, cutoff=0.88)
            if matches:
                canon_use = matches[0]
            elif canon_name in ("sita", "draupadi", "parvati", "lakshmi", "saraswati", "durga", "kali"):
                canon_use = "sita" if "sita" in bc40.SUPPORTED_CANONS else "durga"
            elif canon_name in ("rishi", "vyasa", "valmiki", "vishwamitra", "narada"):
                canon_use = "narada" if "narada" in bc40.SUPPORTED_CANONS else "arjuna"
            else:
                canon_use = "arjuna" if "arjuna" in bc40.SUPPORTED_CANONS else "durga"
        else:
            canon_use = canon_name
        pitch_deg = 40.0 if v_norm == "high_angle_40" else 60.0
        default_action = "idle" if ph <= 0.01 else "multi_arm_fan"
        action = str(kwargs.get("action") or default_action)
        if action not in bc40.SUPPORTED_ACTIONS:
            action = default_action
        raw_svg = bc40.birdseye_character_frame(
            canon=canon_use,
            camera_pitch_deg=pitch_deg,
            action=action,
            phase=ph,
            width=w,
            height=h,
            ground_style=str(kwargs.get("ground_style") or "courtyard"),
            include_crater=bool(kwargs.get("include_crater", False)),
            bg=bg_clean,
            uid=uid_prefix,
            saree_style=kwargs.get("saree_style"),
        )
        return _finalize_svg(raw_svg, w, h, uid_prefix, bg=None, add_grain=False)

    # Evaluate optional skeletal pose clip / pose_state and convert to figure kwargs
    pm_norm = _normalize_proportion_mode(proportion_mode)
    pose_kw: Dict[str, Any] = {}
    if clip is not None:
        import skeletal_pose_engine
        u_eval = clip_u if clip_u is not None else ph
        state = skeletal_pose_engine.evaluate_pose_track(clip, u_eval)
        pose_kw = dict(skeletal_pose_engine.pose_state_to_figure_kwargs(state, proportion_mode=pm_norm, facing=eff_facing, view=v_norm) or {})
    if pose_state is not None:
        ps_kw: Dict[str, Any] = {}
        try:
            import skeletal_pose_engine
            if hasattr(skeletal_pose_engine, "pose_state_to_figure_kwargs"):
                if not isinstance(pose_state, dict):
                    ps_kw = dict(skeletal_pose_engine.pose_state_to_figure_kwargs(pose_state, proportion_mode=pm_norm, facing=eff_facing, view=v_norm) or {})
                else:
                    try:
                        converted = skeletal_pose_engine.pose_state_to_figure_kwargs(pose_state, proportion_mode=pm_norm, facing=eff_facing, view=v_norm)
                        ps_kw = dict(converted) if converted else dict(pose_state)
                    except Exception:
                        ps_kw = dict(pose_state)
            elif isinstance(pose_state, dict):
                ps_kw = dict(pose_state)
        except Exception:
            ps_kw = dict(pose_state) if isinstance(pose_state, dict) else {}
        for pk, pv in ps_kw.items():
            if pk == "arm_overrides":
                pose_kw["arm_overrides"] = _merge_arm_overrides(pose_kw.get("arm_overrides"), pv)
            elif pv is not None:
                pose_kw[pk] = pv

    # Merge skeletal pose & preset rig parameters with explicit kwargs (explicit kwargs > pose_state > clip > preset)
    call_kwargs = dict(kwargs)
    if eff_facing != 1 or "facing" in call_kwargs:
        call_kwargs["facing"] = eff_facing
    if pose_kw:
        for k, v in pose_kw.items():
            if k == "arm_overrides":
                call_kwargs["arm_overrides"] = _merge_arm_overrides(v, call_kwargs.get("arm_overrides"))
            elif k == "blink" and v is not None:
                # Merge pose_blink and explicit_blink via max() so neither overwrites an active blink
                if call_kwargs.get("blink") is not None:
                    call_kwargs["blink"] = max(
                        _safe_float(v, 0.0, 0.0, 1.0),
                        _safe_float(call_kwargs["blink"], 0.0, 0.0, 1.0),
                    )
                else:
                    call_kwargs["blink"] = _safe_float(v, 0.0, 0.0, 1.0)
            elif k not in call_kwargs or call_kwargs[k] is None:
                if v is not None:
                    call_kwargs[k] = v
    if preset_spec is not None:
        for k in ("stance", "tilt", "head_tilt", "head_nod_dy", "brow_dy", "viseme", "blink", "cloth_sway", "hair_sway", "pallu_sway"):
            if k == "blink" and preset_spec.get(k) is not None and call_kwargs.get("blink") is not None:
                call_kwargs["blink"] = max(
                    _safe_float(preset_spec[k], 0.0, 0.0, 1.0),
                    _safe_float(call_kwargs["blink"], 0.0, 0.0, 1.0),
                )
            elif k not in call_kwargs or call_kwargs[k] is None:
                if preset_spec.get(k) is not None:
                    call_kwargs[k] = preset_spec[k]
        call_kwargs["arm_overrides"] = _merge_arm_overrides(
            preset_spec.get("arm_overrides"),
            call_kwargs.get("arm_overrides"),
        )

    # Kit v111.0.0: Pop additive eye-lead head deltas and merge onto head_tilt / head_nod_dy (clamped)
    _ht_delta = call_kwargs.pop("head_tilt_delta", None)
    if _ht_delta is not None:
        _base_ht = _safe_float(call_kwargs.get("head_tilt"), 0.0, -35.0, 35.0)
        call_kwargs["head_tilt"] = round(
            max(-35.0, min(35.0, _base_ht + _safe_float(_ht_delta, 0.0, -35.0, 35.0))),
            3,
        )
    _hn_delta = call_kwargs.pop("head_nod_dy_delta", None)
    if _hn_delta is not None:
        _base_hn = _safe_float(call_kwargs.get("head_nod_dy"), 0.0, -40.0, 40.0)
        call_kwargs["head_nod_dy"] = round(
            max(-40.0, min(40.0, _base_hn + _safe_float(_hn_delta, 0.0, -40.0, 40.0))),
            3,
        )

    # Kit v113.0.0: Forward explicit hold= (from kwargs or pose_state) to primary arm_overrides
    _raw_hold = call_kwargs.get("hold")
    if _raw_hold is not None:
        _hold_str = str(_raw_hold).strip()
        _hold_low = _hold_str.lower()
        _fc = int(call_kwargs.get("facing", eff_facing) or 1)
        if _hold_low in ("", "none", "null", "unarmed"):
            _hold_ao: Dict[str, Any] = {"L": {"hold": None}, "R": {"hold": None}}
        else:
            _is_bow = crayon_human._is_bow_prop(_hold_str)
            if preserve_handedness:
                _prim_side = "L" if _is_bow else "R"
            else:
                _prim_side = ("L" if _fc >= 0 else "R") if _is_bow else ("R" if _fc >= 0 else "L")
            _prim_hand = "bow_grip" if _is_bow else "fist"
            _hold_ao = {_prim_side: {"hold": _hold_str, "hand": _prim_hand}}
        call_kwargs["arm_overrides"] = _merge_arm_overrides(_hold_ao, call_kwargs.get("arm_overrides"))

    # Standard front / 3/4 / side puppet rig path
    direct_fig = figure if figure is not None else (canon if isinstance(canon, crayon_human.Figure) else None)
    if direct_fig is not None:
        fig = direct_fig
    else:
        if callable(figure_builder):
            builder = figure_builder
        else:
            _, builder = _resolve_canon(canon)
        fig = _call_builder_safely(
            builder=builder,
            uid=uid_prefix,
            view=v_norm,
            emotion=emo_norm,
            body_type=body_type,
            phase=ph,
            extra_kwargs=call_kwargs,
            proportion_mode=pm_norm,
        )
        # Smart mace fallback for mace_duel_charge when character holds no mace/gada
        if (
            preset_spec is not None
            and preset_spec.get("ensure_mace_if_unarmed")
            and hasattr(fig, "arms")
            and not any(
                isinstance(getattr(a, "hold", None), str)
                and any(tok in a.hold.lower() for tok in ("gada", "mace", "spear", "sword", "club"))
                for a in (fig.arms or [])
            )
            and "arm_overrides" not in kwargs
        ):
            mace_ov = _merge_arm_overrides(
                preset_spec.get("arm_overrides"),
                {"R": {"hold": "gada"}},
            )
            call_kwargs["arm_overrides"] = mace_ov
            fig = _call_builder_safely(
                builder=builder,
                uid=f"{uid_prefix}_m",
                view=v_norm,
                emotion=emo_norm,
                body_type=body_type,
                phase=ph,
                extra_kwargs=call_kwargs,
                proportion_mode=pm_norm,
            )

    # Resolve garments & armour (also honor costume= kwarg forwarded from ShotBeat/ShotSpec)
    _costume_val = call_kwargs.get("costume")
    _eff_garment = garment if garment is not None else _costume_val
    garment_specs = _resolve_garments(_eff_garment)
    armour_spec = _resolve_armour_spec(armour)
    if armour_spec is None and garment is None and _costume_val is not None:
        _costume_armour = _resolve_armour_spec(_costume_val)
        if _costume_armour is not None and all(sp.name != _costume_armour.name for sp in garment_specs):
            armour_spec = _costume_armour
    if armour_spec is not None:
        garment_specs.append(armour_spec)

    if garment_specs and hasattr(fig, "layers"):
        # CRITICAL: Clear base lower garment layers before compositing any garment_engine
        # lower garment to completely eliminate white dhoti / base skirt bleed!
        has_lower_garment = any(sp.slot == "lower" for sp in garment_specs)
        if has_lower_garment:
            if "lower" in fig.layers:
                fig.layers["lower"].clear()
            if "lower2" in fig.layers:
                fig.layers["lower2"].clear()
        garment_engine.composite_on_figure(
            fig,
            garment_specs,
            cloth_sway=_safe_float(call_kwargs.get("cloth_sway"), math.sin(ph * 2.0 * math.pi) * 12.0),
            pallu_sway=_safe_float(call_kwargs.get("pallu_sway"), math.sin(ph * 2.0 * math.pi) * 14.0),
        )

    # Frame character gracefully inside (w, h) with subtle breathing
    # Figure.svg pivot is (540, 745): crown top ~240 (-505*sc), feet ~1660 (+915*sc) -> total ~1420u
    _skeletal_grounded = (
        clip is not None
        or pose_state is not None
        or call_kwargs.get("hip_dy") is not None
        or call_kwargs.get("leg_L_foot") is not None
        or call_kwargs.get("leg_R_foot") is not None
    )
    breath_dy = 0.0 if _skeletal_grounded else math.sin(ph * 2.0 * math.pi) * (h * 0.0045)
    fill_h = 0.84 if hd_mode else 0.78
    default_sc = min((h * fill_h) / 1600.0, (w * 0.72) / 960.0)
    sc = _safe_float(call_kwargs.get("scale", call_kwargs.get("sc", default_sc)), default_sc, 0.08, 2.50)
    cx = _safe_float(call_kwargs.get("cx", w * 0.50), w * 0.50)
    feet_y = h * (0.94 if hd_mode else 0.93)
    default_cy = feet_y - 1060.0 * sc + breath_dy
    cy = _safe_float(call_kwargs.get("cy", default_cy), default_cy)
    if isinstance(fig, str):
        # Raw SVG <g> myth-being builder (e.g., varaha, naga, shesha, hamsa, makara centered around (540, 460))
        _raw_g = fig
        _mb_sc = min((w * 0.80) / 560.0, (h * 0.72) / 480.0)
        _mb_cx = _safe_float(call_kwargs.get("cx", w * 0.50), w * 0.50)
        _mb_cy = _safe_float(call_kwargs.get("cy", h * 0.54 + breath_dy), h * 0.54 + breath_dy)

        class _RawSvgFigureAdapter:
            def __init__(self, raw_svg_g: str, _uid: str) -> None:
                self._raw = raw_svg_g
                self.uid = _uid
                self.layers: Dict[str, Any] = {}
                self.cx = _mb_cx
                self.cy = _mb_cy
                self.sc = _mb_sc

            def place(self, x: float, y: float, s: float) -> "_RawSvgFigureAdapter":
                self.cx, self.cy, self.sc = float(x), float(y), float(s)
                return self

            def svg(self, boil: int = 0) -> str:
                clean_raw = (
                    self._raw
                    .replace(' filter="url(#pd2)"', '')
                    .replace(' filter="url(#crayon)"', '')
                )
                return (
                    f'<g transform="translate({self.cx:.1f} {self.cy:.1f}) '
                    f'scale({self.sc:.4f}) translate(-540 -460)">{clean_raw}</g>'
                )

        fig = _RawSvgFigureAdapter(_raw_g, uid_prefix)
    else:
        fig.place(cx, cy, sc)

    boil = int(_safe_float(call_kwargs.get("boil", 0), 0.0, 0.0, 9999.0))

    if hd_mode:
        lighting_preset = str(
            call_kwargs.get("lighting_preset")
            or (preset_spec.get("lighting_preset") if preset_spec else None)
            or "golden_hour_rim"
        )
        bokeh_theme = str(
            call_kwargs.get("bokeh_theme")
            or (preset_spec.get("bokeh_theme") if preset_spec else None)
            or "ember_sparks"
        )
        cloth_material = str(
            call_kwargs.get("cloth_material")
            or (preset_spec.get("cloth_material") if preset_spec else None)
            or "cotton_uttariya"
        )
        wind_xy = call_kwargs.get("wind_xy") or (preset_spec.get("wind_xy") if preset_spec else None) or (1.25, -0.15)
        raw_svg = _compose_hd_anime_character_svg(
            fig=fig,
            width=w,
            height=h,
            cx=cx,
            cy=cy,
            sc=sc,
            feet_y=cy + 1060.0 * sc,
            view=v_norm,
            phase=ph,
            uid_prefix=uid_prefix,
            boil=boil,
            lighting_preset=lighting_preset,
            bokeh_theme=bokeh_theme,
            cloth_material=cloth_material,
            wind_xy=wind_xy,
            include_cloth_trail=bool(call_kwargs.get("cloth_trail", True)),
            include_hair_trail=bool(call_kwargs.get("hair_trail", True)),
        )
        return _finalize_svg(
            raw_svg,
            w,
            h,
            uid_prefix,
            bg=None,
            add_grain=bool(call_kwargs.get("crayon_grain", True)),
            grain_intensity=_safe_float(call_kwargs.get("grain_intensity"), 0.09, 0.02, 0.22),
        )

    shadow_y = cy + 1060.0 * sc
    shadow_rx = round(140.0 * sc, 1)
    shadow_ry = round(24.0 * sc, 1)
    _lp_explicit = str(call_kwargs.get("lighting_preset") or "").strip()
    _lp_back_svg = ""
    _lp_front_svg = ""
    if _lp_explicit and _lp_explicit.lower() != "none":
        try:
            import anime_lighting_cinema as _alc
            _fh_px = max(120.0, 1420.0 * sc)
            _rb = _alc.render_rim_light_halo_svg(
                cx=cx, gy=shadow_y, width=w, height=h, view=v_norm,
                preset=_lp_explicit, figure_height=_fh_px, intensity=0.82,
                phase=ph, layer="back", uid=f"{uid_prefix}_lpb",
            )
            _rf = _alc.render_rim_light_halo_svg(
                cx=cx, gy=shadow_y, width=w, height=h, view=v_norm,
                preset=_lp_explicit, figure_height=_fh_px, intensity=0.55,
                phase=ph, layer="front", uid=f"{uid_prefix}_lpf",
            )
            _lp_back_svg = cfc.strip_outer_svg(_rb)
            _lp_front_svg = cfc.strip_outer_svg(_rf)
        except Exception:
            pass
    bg_layer = (
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg_clean}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{shadow_y:.1f}" rx="{shadow_rx}" ry="{shadow_ry}" '
        f'fill="{WARM_SHADOW}" opacity="0.24"/>'
        f'{_lp_back_svg}'
    )
    _fx_items: List[Any] = []
    if actor_fx_stack is not None:
        if isinstance(actor_fx_stack, str):
            if actor_fx_stack.strip():
                _fx_items = [actor_fx_stack.strip()]
        else:
            for _fx_it in actor_fx_stack:
                if _fx_it is not None and (not isinstance(_fx_it, str) or _fx_it.strip()):
                    _fx_items.append(_fx_it)
    if _fx_items:
        _fx_t = float(clip_u) if clip_u is not None else ph
        if hasattr(fig, "svg_with_fx"):
            try:
                _fx_body = fig.svg_with_fx(_fx_items, t=_fx_t, w=w, h=h)
            except TypeError:
                _fx_body = fig.svg_with_fx(_fx_items)
        elif hasattr(fig, "with_fx"):
            _fx_body = fig.with_fx(_fx_items, t=_fx_t, w=w, h=h)
        else:
            import universal_fx_binder
            _fx_body = universal_fx_binder.attach_fx_stack(
                fig.svg(),
                _fx_items,
                t=_fx_t,
                x=float(getattr(fig, "px", cx)),
                y=float(getattr(fig, "py", cy)),
                scale=float(getattr(fig, "ps", sc)),
                view=v_norm,
                facing=eff_facing,
                entity_kind="human",
                w=w,
                h=h,
            )
        raw_svg = crayon_human.scene([], bg=bg_layer, fg=(_fx_body + _lp_front_svg), w=w, h=h, boil=boil)
    else:
        raw_svg = crayon_human.scene([fig], bg=bg_layer, fg=_lp_front_svg, w=w, h=h, boil=boil)
    out_svg = _finalize_svg(
        raw_svg,
        w,
        h,
        uid_prefix,
        bg=None,
        add_grain=bool(call_kwargs.get("crayon_grain", True)),
    )
    if hasattr(fig, "get_world_sockets"):
        import json as _json
        _sock_json = _json.dumps(fig.get_world_sockets())
        out_svg = out_svg.replace("<svg ", f"<svg data-sockets='{_sock_json}' ", 1)
    return out_svg


# ---------------------------------------------------------------------------
# Public API 2: quick_fight_beat
# ---------------------------------------------------------------------------

def _apply_combat_fx_playbook(
    mid_svg: str,
    width: int,
    height: int,
    phase: float,
    view: str,
    fx: Any,
    bg: str,
    uid_prefix: str,
) -> str:
    """Enforce COMBAT_FX_PLAYBOOK.md Section 23 4-Tier Z-Order & restraint rules."""
    if fx is None or fx is False or str(fx).strip().lower() in ("none", "off", "0", "false"):
        return _finalize_svg(mid_svg, width, height, uid_prefix, bg=None, add_grain=False)

    fx_key = str(fx).strip().lower().replace(" ", "_")
    comp = cfc.CombatFXComposer(
        width=width,
        height=height,
        bg=bg,
        uid=uid_prefix,
        grain_intensity=0.15,
        grain_tone="parchment",
        include_grain=True,
        clip_border=True,
    )
    # Tier 1 (Back-Z, max 1, capped at opacity <= 0.50)
    if fx_key in ("domain", "cinema", "full", "true", "auto", "divine"):
        comp.add_registered_layer(
            "mythic_domain",
            phase=phase,
            view=view,
            opacity=0.46,
            domain="devi_shakti_lotus_domain",
        )
    # Tier 2 (Mid-Z: articulated combat actors)
    comp.add_mid(
        mid_svg,
        strip_backdrop=(fx_key in ("domain", "cinema", "full", "true", "auto", "divine")),
        strip_grain=True,
        label="fight_actors",
    )
    # Tier 3 (Foreground-Z, max 1: either perimeter focus_lines OR localized slash)
    if fx_key in ("focus_lines", "speedlines", "rush"):
        comp.add_registered_layer(
            "safe_rush_speedlines",
            phase=phase,
            view=view,
            opacity=0.45,
            safe_radius_ratio=0.46,
            density=20,
        )
    elif fx_key in ("slash", "cinema", "full", "true", "auto"):
        comp.add_registered_layer(
            "ukiyoe_clash_slash",
            phase=phase,
            view=view,
            opacity=0.82,
            scale=0.60,
        )
    return comp.build_svg()


def quick_fight_beat(
    attacker: str = "durga",
    defender: str = "mahisha",
    style: str = "saree_kick",
    phase: float = 0.5,
    view: str = "side",
    fx: Any = None,
    width: int = 1280,
    height: int = 720,
    bg: str = WARM_PARCHMENT_BG,
    uid: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Unified combat beat dispatcher enforcing COMBAT_FX_PLAYBOOK.md Z-order & restraint.

    Supported `style` values:
    - `"melee"`: Synchronized melee duel clash (`combat_motion.duel_frame` / `fist_fight_combat`).
    - `"saree_kick"`: Saree-draped martial kick (`saree_kick_drape_fx.saree_martial_kick_frame`).
    - `"multiarm"`: Multi-arm boss duel (`multi_arm_combat.multi_arm_duel_frame`).
    - `"astra_volley"`: Sharajala opposing arrow storm (`arrow_duel_clash_fx.sharajala_volley_clash_frame`).
    - `"beam_clash"`: Brahmastra beam clash (`combat_fx_composer.render_fight_recipe`).
    - `"trident_360"`: 360-degree Trishula combat (`trident_360_combat.trident_360_frame`).
    - `"mace_smash"`: Seismic Gada ground-shatter / clash (`mace_seismic_fx.mace_seismic_frame`).
    - `"vahana_combat"`: Divine mount attack (`vahana_combat.vahana_attack_frame`).

    Supports `front`, `3/4`, `side`, `high_angle_40`, and `birdseye_60`, `width=/height=`,
    `w=/h=`, or `size=(W,H)`, `NaN`/`Inf` safety, zero duplicate IDs, and `crayon_human.DEFS`.
    """
    w, h = _sanitize_dims(width, height, kwargs)
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    bg_clean = _sanitize_bg(bg)
    v_norm = _normalize_view(view)
    style_norm = _normalize_fight_style(style)
    att_name, _ = _resolve_canon(attacker)
    def_name, _ = _resolve_canon(defender)
    uid_prefix = uid or _next_uid(f"qf_{style_norm[:6]}")

    # 40-deg / 60-deg bird's-eye duel path
    if v_norm in ("high_angle_40", "birdseye_60"):
        import birdseye_characters_40_60 as bc40

        pitch_deg = 40.0 if v_norm == "high_angle_40" else 60.0
        att_b = att_name if att_name in bc40.SUPPORTED_CANONS else "durga"
        def_b = def_name if def_name in bc40.SUPPORTED_CANONS else "mahisha"
        action_map = {
            "saree_kick": "saree_kick",
            "multiarm": "multi_arm_fan",
            "mace_smash": "leap_smash",
            "vahana_combat": "charge",
        }
        raw_svg = bc40.birdseye_duel_40_60_frame(
            attacker=att_b,
            defender=def_b,
            camera_pitch_deg=pitch_deg,
            phase=ph,
            width=w,
            height=h,
            uid=uid_prefix,
            attacker_action=action_map.get(style_norm, "combat_strike"),
            defender_action="combat_strike",
        )
        return _apply_combat_fx_playbook(raw_svg, w, h, ph, "side", fx, bg_clean, uid_prefix)

    # Map normalized view for modules expecting "three_quarter" vs "3/4"
    v_combat = "three_quarter" if v_norm == "3/4" else v_norm
    v_short = v_norm  # "front" | "3/4" | "side"
    include_base_fx = not (fx is False or str(fx).strip().lower() in ("none", "off", "0", "false"))

    if style_norm == "saree_kick":
        import saree_kick_drape_fx as skdf

        raw_svg = skdf.saree_martial_kick_frame(
            canon=att_name,
            defender=def_name,
            kick=str(kwargs.get("kick") or "roundhouse_kick"),
            saree_style=str(kwargs.get("saree_style") or "veeragachche"),
            phase=ph,
            view=v_short,
            width=w,
            height=h,
            bg=bg_clean,
            uid=uid_prefix,
        )

    elif style_norm == "multiarm":
        import multi_arm_combat as mac

        raw_svg = mac.multi_arm_duel_frame(
            attacker=att_name,
            defender=def_name,
            phase=ph,
            view=v_short,
            w=w,
            h=h,
            bg=bg_clean,
            include_fx=include_base_fx,
            uid=uid_prefix,
        )

    elif style_norm == "astra_volley":
        import arrow_duel_clash_fx as adcf

        raw_svg = adcf.sharajala_volley_clash_frame(
            left_archer=att_name,
            right_archer=def_name,
            phase=ph,
            view=v_short,
            left_astra=str(kwargs.get("left_astra") or "varunastra"),
            right_astra=str(kwargs.get("right_astra") or "agneyastra"),
            width=w,
            height=h,
            bg=bg_clean,
            uid=uid_prefix,
        )

    elif style_norm == "beam_clash":
        raw_svg = cfc.render_fight_recipe(
            "brahmastra_beam_wano_clash",
            phase=ph,
            view=v_short,
            width=w,
            height=h,
            uid=uid_prefix,
        )

    elif style_norm == "trident_360":
        import trident_360_combat as t360

        raw_svg = t360.trident_360_frame(
            attacker=att_name,
            defender=def_name,
            move=str(kwargs.get("move") or "trishula_spin_to_thrust"),
            phase=ph,
            width=w,
            height=h,
            style=str(kwargs.get("trident_style") or "divine_gold"),
            bg=bg_clean,
            include_fx=include_base_fx,
            crayon_grain=True,
            uid=uid_prefix,
            view=v_short,
        )

    elif style_norm == "mace_smash":
        import mace_seismic_fx as msfx

        mace_att = att_name if att_name in msfx.MACE_CANONS else "hanuman"
        mace_def = def_name if def_name in msfx.MACE_CANONS else "duryodhana"
        effect = str(kwargs.get("effect") or "mace_ground_shatter")
        raw_svg = msfx.mace_seismic_frame(
            effect=effect,
            canon=mace_att,
            defender_canon=mace_def,
            phase=ph,
            view=v_short,
            width=w,
            height=h,
            bg=bg_clean,
            uid=uid_prefix,
        )

    elif style_norm == "vahana_combat":
        import vahana_combat as vc

        default_sp, default_atk = _CANON_TO_VAHANA.get(att_name, ("simha", "pounce_maul"))
        species = str(kwargs.get("species") or default_sp)
        if species not in vc.VAHANA_ATTACKS:
            species = default_sp
        valid_atks = vc.VAHANA_ATTACKS[species]
        attack = str(kwargs.get("attack") or default_atk)
        if attack not in valid_atks:
            attack = valid_atks[0]
        raw_svg = vc.vahana_attack_frame(
            species=species,
            attack=attack,
            phase=ph,
            view=v_short,
            w=w,
            h=h,
            bg=bg_clean,
            anime_fx=False,
            rider=str(kwargs.get("rider") or "auto"),
        )

    else:  # "melee"
        if bool(kwargs.get("unarmed", False)):
            import fist_fight_combat as ffc

            raw_svg = ffc.fist_fight_frame(
                move=str(kwargs.get("move") or "jab_cross_combo"),
                phase=ph,
                canon_a=att_name,
                canon_b=def_name,
                view=v_short,
                w=w,
                h=h,
                bg=bg_clean,
                include_fx=include_base_fx,
                crayon_grain=True,
                uid=uid_prefix,
            )
        else:
            exchange = str(kwargs.get("exchange") or "sword_clash_parry")
            if exchange not in combat_motion.DUEL_EXCHANGES:
                exchange = "sword_clash_parry"
            raw_svg = combat_motion.duel_frame(
                exchange=exchange,
                t=ph,
                size=(w, h),
                bg=bg_clean,
                view=v_combat,
                canon_a=att_name,
                canon_b=def_name,
                anime_fx=False,
            )

    return _apply_combat_fx_playbook(raw_svg, w, h, ph, v_short, fx, bg_clean, uid_prefix)


# ---------------------------------------------------------------------------
# Public API 3: quick_discover
# ---------------------------------------------------------------------------

def quick_discover(query: str = "", category: str = "all") -> Dict[str, Any]:
    """Fast typo-tolerant discovery helper across canons, custom actors, war presets,
    garments, armours, fight styles, views, emotions, and body types.

    Returns a clean dictionary containing filtered lists, total counts, and `difflib`
    suggestions whenever `query` is non-empty.
    """
    q = str(query or "").strip().lower()
    cat = str(category or "all").strip().lower().replace(" ", "_")

    catalog = _get_canon_catalog()
    all_data: Dict[str, List[str]] = {
        "canons": sorted(catalog.keys()),
        "custom_actors": list_custom_puppet_actors(),
        "war_presets": list(MAHABHARATA_WAR_PRESETS),
        "garments": sorted(garment_engine.list_garments()),
        "armours": sorted(
            [a for a in garment_engine.VALID_ARMOR_STYLES if a]
            + [k for k in _ARMOUR_TO_GARMENT.values()]
        ),
        "fight_styles": list(FIGHT_STYLES),
        "views": list(SUPPORTED_VIEWS),
        "emotions": sorted(crayon_human.EXPRESSIONS.keys()),
        "body_types": sorted(crayon_human.BODY_TYPES.keys()),
        "fx_presets": list(FX_PRESETS),
    }
    all_data["armours"] = sorted(set(all_data["armours"]))

    cat_alias_map = {
        "all": None,
        "canon": "canons",
        "canons": "canons",
        "characters": "canons",
        "character": "canons",
        "custom": "custom_actors",
        "custom_actor": "custom_actors",
        "custom_actors": "custom_actors",
        "cast": "custom_actors",
        "preset": "war_presets",
        "presets": "war_presets",
        "war_preset": "war_presets",
        "war_presets": "war_presets",
        "garment": "garments",
        "garments": "garments",
        "clothes": "garments",
        "armour": "armours",
        "armours": "armours",
        "armor": "armours",
        "armors": "armours",
        "fight": "fight_styles",
        "fight_style": "fight_styles",
        "fight_styles": "fight_styles",
        "combat": "fight_styles",
        "view": "views",
        "views": "views",
        "emotion": "emotions",
        "emotions": "emotions",
        "body_type": "body_types",
        "body_types": "body_types",
        "fx": "fx_presets",
        "fx_presets": "fx_presets",
    }
    selected_cat = cat_alias_map.get(cat, None)

    result: Dict[str, Any] = {
        "query": query,
        "category": selected_cat or "all",
    }

    pool_for_fuzzy: List[str] = []
    for k, items in all_data.items():
        if selected_cat is not None and k != selected_cat:
            continue
        pool_for_fuzzy.extend(items)
        if q:
            matched = [x for x in items if q in x.lower()]
            result[k] = matched
        else:
            result[k] = items

    result["counts"] = {
        k: len(v) for k, v in result.items() if isinstance(v, list)
    }

    suggestions: List[str] = []
    if q:
        alias_hits: List[str] = []
        for alias_tbl in (
            _CUSTOM_ACTOR_ALIASES,
            _CANON_ALIASES,
            _WAR_PRESET_ALIASES,
            _GARMENT_ALIASES,
            _ARMOUR_TO_GARMENT,
            _FIGHT_STYLE_ALIASES,
            _VIEW_ALIASES,
            _EMOTION_ALIASES,
        ):
            if q in alias_tbl:
                alias_hits.append(alias_tbl[q])
        fuzzy_hits = difflib.get_close_matches(q, sorted(set(pool_for_fuzzy)), n=8, cutoff=0.45)
        seen = set()
        for s in alias_hits + fuzzy_hits:
            if s not in seen:
                seen.add(s)
                suggestions.append(s)
    result["suggestions"] = suggestions
    return result


# ---------------------------------------------------------------------------
# Agent Documentation & Exports
# ---------------------------------------------------------------------------

USAGE_NOTES = """\
puppet_quick_api.py (v96.0.0) — Full-HD 1920x1080 Anime Puppet Engine & Agent Facade
====================================================================================
Unified one-liners for Mahabharata Day 1 & Indian Mythology 2D Anime production:

1. Custom Episode Cast Registration:
   - register_custom_puppet_actor(name, builder, aliases=None, overwrite=True) -> str
   - register_custom_puppet_cast(DAY1_CAST, overwrite=True) -> list[str]
   - unregister_custom_puppet_actor(name) -> bool
   - list_custom_puppet_actors() -> list[str]
   Register external episode casts (Bhishma, Abhimanyu, Drona, Duryodhana, Shalya,
   Uttara Kumara, Shweta) or pass `figure_builder=fn` / `figure=fig` directly into
   `quick_character(...)` for full puppet articulation, eye/mouth acting, breathing,
   and billowing cloth/hair sway.

2. quick_character(canon="durga", view="3/4", emotion=None, garment=None,
                   armour=None, body_type=None, phase=0.0, width=None, height=None,
                   bg="#f4ead6", uid=None, *, preset=None, hd_anime=False,
                   figure_builder=None, figure=None, **kwargs) -> str
   - Full-HD Anime Cinema Mode (`hd_anime=True`, defaults to 1920x1080):
     Composes golden-hour Kurukshetra atmospheric backdrop, `anime_lighting_cinema`
     (rim light halo + grounded contact AO & cast shadow), `anime_cloth_hair_physics`
     (billowing uttariya & hair trails), crisp 1080p line-craft scaling (faces &
     royal armours razor-sharp), and `anime_camera_optics` (perimeter ember/marigold
     bokeh & subtle warm-umber lens vignette).
   - 5 Mahabharata War Presets (`preset=` across `front`, `3/4`, `side`):
     * `kurukshetra_bow_draw`  — Full-tension heroic archery draw
     * `chariot_archer_ready`  — Braced chariot-platform archer stance
     * `conch_war_call`        — Raising war conch (shankha) with blowing viseme
     * `mace_duel_charge`      — Explosive Gada-yuddha forward charge & swing
     * `heroic_counsel_talk`   — Noble sabha/battlefield counsel with live viseme & blink
   - 100% backward compatible (hd_anime=False defaults to 1280x720), NaN/Inf safe,
     zero duplicate IDs, and strictly warm Shin-chan crayon palette-audited.

3. quick_fight_beat(attacker="durga", defender="mahisha", style="saree_kick",
                    phase=0.5, view="side", fx=None, width=1280, height=720,
                    bg="#f4ead6", uid=None, **kwargs) -> str
   - Unified dispatcher for: "melee", "saree_kick", "multiarm", "astra_volley",
     "beam_clash", "trident_360", "mace_smash", "vahana_combat".

4. quick_discover(query="", category="all") -> dict
   - Fast typo-tolerant discovery helper across canons, custom_actors, war_presets,
     garments, armours, fight_styles, views, emotions, and body_types.
"""

__all__ = [
    "__version__",
    "KIT_VERSION",
    "WARM_PARCHMENT_BG",
    "WARM_CREAM_BG",
    "WARM_INK",
    "WARM_SEPIA",
    "WARM_GOLD",
    "WARM_SHADOW",
    "KURUKSHETRA_SKY_TOP",
    "KURUKSHETRA_SKY_MID",
    "KURUKSHETRA_HORIZON",
    "KURUKSHETRA_GROUND",
    "KURUKSHETRA_RIM_GOLD",
    "KURUKSHETRA_VIGNETTE",
    "KURUKSHETRA_DUST",
    "SUPPORTED_VIEWS",
    "FIGHT_STYLES",
    "FX_PRESETS",
    "MAHABHARATA_WAR_PRESETS",
    "register_custom_puppet_actor",
    "register_custom_puppet_cast",
    "unregister_custom_puppet_actor",
    "list_custom_puppet_actors",
    "get_war_preset_spec",
    "apply_hd_anime_cinema_pil",
    "quick_character",
    "quick_fight_beat",
    "quick_discover",
    "USAGE_NOTES",
]


def quick_character_rig(
    canon: str,
    *,
    view: str = "3/4",
    emotion: str = "determined",
    hold: str | None = None,
    size: int = 640,
    prebake_rim: bool = True,
    uid: str = "rig",
):
    """DEPRECATED: `parallel_vector_renderer` replaced cutout atlases in Kit v101.0.0+."""
    msg = (
        "quick_character_rig() is deprecated: `parallel_vector_renderer` replaced "
        "sprite cutout atlases. Use `parallel_vector_renderer.render_character_sequence_parallel()` "
        "for multi-core pose-to-pose vector SVG rendering instead."
    )
    warnings.warn(msg, DeprecationWarning, stacklevel=2)
    raise NotImplementedError(msg)
