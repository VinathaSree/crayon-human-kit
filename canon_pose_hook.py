"""Universal Canon Pose Hook (canon_pose_hook.py) — kit_v97.0.0 Track 4 Multi-View Pose Ergonomics & Proportion Harmony.

Provides ONE shared, rock-solid hook so EVERY canon character builder
(chandika, raktabija, indra, shiva, vishnu, durga, kali, mahisha, rama,
hanuman, brahma, ravana, kubera, asura, deva, etc.) AND plain `Figure`
accepts ANY pose dictionary from:
  - `front_pose_engine` (`front_pose_params`, `canon_pose_overrides`)
  - `human_actions` (`wave_greet`, `namaste_deep`, `aarti_circle`, etc.)
  - `projectile_engine` (`_attacker_pose`, `_front_attacker_pose`, throw/return dicts)
  - `multi_arm_combat` (`arm_swings`, `arm_angles`, multi-arm barrage dicts)
  - `face_motion` (`speech_state`, `figure_kwargs_from_morph`)
  - manual dicts (`arms`, `arm_angles`, `legs`, `pose`, `stance`, `tilt`,
    `head_tilt`, `head_nod_dy`, `expression`, `mouth`, `viseme`, `blink`,
    `lid`, `brow_dy`, `gaze`, `hair_sway`, `cloth_sway`, `pallu_sway`, ...)

Key guarantees:
  1. Retargets 2, 4, 8, or 10+ canon `Arm` objects while preserving held props/weapons.
  2. `hide_hand_weapon` and its first-class alias `unarmed=True` cleanly remove
     held hand weapons (`strip_hand_weapons_from_figure`) without touching
     crowns, halos, jewelry, or garments — supporting full unarmed fist-fighting
     and selective single-hand magical summon/dismiss (`hands=("right",)`).
  3. Zero mutation of caller dicts or `Arm` objects.
  4. Zero cold/neon/pure-black palette leaks (module is pure kinematics/routing).
"""

from __future__ import annotations

import difflib
import inspect
import math
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union


# ---------------------------------------------------------------------------
# Viseme, Face Profile, and Body Type lookup tables
# ---------------------------------------------------------------------------

VISEME_MAP: Dict[str, Dict[str, Any]] = {
    "mm":     {"mouth": "smile",     "mouth_open": 0.00, "mouth_width": 0.92},
    "closed": {"mouth": "soft",      "mouth_open": 0.00, "mouth_width": 0.92},
    "soft":   {"mouth": "soft",      "mouth_open": 0.00, "mouth_width": 0.94},
    "smile":  {"mouth": "smile",     "mouth_open": 0.00, "mouth_width": 1.04},
    "ah":     {"mouth": "ah",        "mouth_open": 0.74, "mouth_width": 1.02},
    "open":   {"mouth": "ah",        "mouth_open": 0.68, "mouth_width": 1.00},
    "oh":     {"mouth": "oh",        "mouth_open": 0.58, "mouth_width": 0.78},
    "oo":     {"mouth": "oh",        "mouth_open": 0.46, "mouth_width": 0.70},
    "pout":   {"mouth": "oh",        "mouth_open": 0.12, "mouth_width": 0.76},
    "ee":     {"mouth": "ee",        "mouth_open": 0.42, "mouth_width": 1.16},
    "grit":   {"mouth": "grit",      "mouth_open": 0.34, "mouth_width": 1.10},
    "fv":     {"mouth": "ee",        "mouth_open": 0.16, "mouth_width": 0.98},
    "th":     {"mouth": "ah",        "mouth_open": 0.24, "mouth_width": 1.00},
    "roar":   {"mouth": "angry",     "mouth_open": 0.92, "mouth_width": 1.14},
    "gasp":   {"mouth": "surprised", "mouth_open": 0.66, "mouth_width": 0.92},
    "frown":  {"mouth": "sad",       "mouth_open": 0.08, "mouth_width": 0.98},
    "laugh":  {"mouth": "laugh",     "mouth_open": 0.84, "mouth_width": 1.12},
}

FACE_PROFILE_MAP: Dict[str, Dict[str, Any]] = {
    # Direct crayon_human.FACES keys
    "oval":       {"face": "oval"},
    "round":      {"face": "round"},
    "long":       {"face": "long"},
    "square":     {"face": "square"},
    "child":      {"face": "child"},
    "heart":      {"face": "heart"},
    "pear":       {"face": "pear"},
    "moon":       {"face": "moon"},
    "narrow":     {"face": "narrow"},
    "diamond":    {"face": "diamond"},
    "chiseled":   {"face": "chiseled",   "nose_style": "aquiline"},
    "chubby":     {"face": "chubby",     "nose_style": "button"},
    "angular":    {"face": "angular",    "nose_style": "aquiline"},
    "regal":      {"face": "regal",      "nose_style": "classic", "eye_style": "almond"},
    "wise_elder": {"face": "wise_elder", "nose_style": "aquiline"},
    # Friendly aliases
    "heroic":     {"face": "chiseled",   "nose_style": "aquiline", "eye_style": "almond"},
    "divine":     {"face": "regal",      "nose_style": "classic",  "eye_style": "almond"},
    "gentle":     {"face": "oval",       "nose_style": "classic",  "eye_style": "almond"},
    "youthful":   {"face": "heart",      "nose_style": "button",   "eye_style": "round"},
    "elder":      {"face": "wise_elder", "nose_style": "aquiline"},
    "fierce":     {"face": "angular",    "nose_style": "broad",    "eye_style": "hooded"},
    "asura":      {"face": "square",     "nose_style": "broad",    "eye_style": "hooded"},
    "sage":       {"face": "long",       "nose_style": "aquiline", "eye_style": "hooded"},
}

BODY_TYPE_MAP: Dict[str, Dict[str, float]] = {
    "slim":      {"build_mult": 0.88, "muscle": -0.30},
    "slender":   {"build_mult": 0.88, "muscle": -0.25},
    "lean":      {"build_mult": 0.94, "muscle": 0.25},
    "agile":     {"build_mult": 0.94, "muscle": 0.30},
    "average":   {"build_mult": 1.00, "muscle": 0.00},
    "standard":  {"build_mult": 1.00, "muscle": 0.00},
    "graceful":  {"build_mult": 0.96, "muscle": 0.08},
    "divine":    {"build_mult": 1.02, "muscle": 0.35},
    "athletic":  {"build_mult": 1.06, "muscle": 0.55},
    "heroic":    {"build_mult": 1.08, "muscle": 0.65},
    "muscular":  {"build_mult": 1.12, "muscle": 0.85},
    "warrior":   {"build_mult": 1.12, "muscle": 0.80},
    "brawny":    {"build_mult": 1.16, "muscle": 0.92},
    "heavy":     {"build_mult": 1.20, "muscle": 0.90},
    "burly":     {"build_mult": 1.20, "muscle": 0.88},
    "giant":     {"build_mult": 1.26, "muscle": 0.95},
    "asura":     {"build_mult": 1.22, "muscle": 0.95},
    "stout":     {"build_mult": 1.18, "muscle": -0.15},
    "plump":     {"build_mult": 1.16, "muscle": -0.20},
    "rotund":    {"build_mult": 1.22, "muscle": -0.25},
}

# Weapon alias families for hide_hand_weapon name matching
_WEAPON_ALIASES: Dict[str, Tuple[str, ...]] = {
    "chakra":   ("chakra", "sudarshana", "discus"),
    "trishula": ("trishula", "trishul", "trident"),
    "sword":    ("khadga", "sword", "talwar", "asi", "pattisha", "scimitar"),
    "khadga":   ("khadga", "sword", "maha_khadga"),
    "mace":     ("gada", "mace", "mudgara", "parigha"),
    "gada":     ("gada", "mace", "naga_gada", "kgada"),
    "bow":      ("dhanush", "bow", "kodanda", "sharanga", "pinaka"),
    "dhanush":  ("dhanush", "bow"),
    "arrow":    ("bana", "arrow", "shara", "astra"),
    "bana":     ("bana", "arrow"),
    "spear":    ("bhala", "shakti", "spear", "vel", "kunta"),
    "axe":      ("parashu", "axe", "dhuma_parashu"),
    "parashu":  ("parashu", "axe"),
    "vajra":    ("vajra", "thunderbolt"),
    "shield":   ("dhal", "shield", "maha_dhal", "khetaka"),
    "conch":    ("shankha", "conch", "panchajanya"),
    "shankha":  ("shankha", "conch"),
    "lotus":    ("padma", "lotus", "kamala"),
    "bell":     ("ghanta", "bell"),
    "drum":     ("damaru", "drum"),
    "noose":    ("pasha", "noose"),
    "goad":     ("ankusha", "goad"),
}

# Valid Figure.__init__ parameter names (for safe stripping of non-Figure metadata)
_FIGURE_VALID_KWARGS = frozenset({
    "uid", "gender", "pose", "skin", "hair", "hair_color", "beard", "eyes",
    "mouth", "lower", "lower_color", "upper", "upper_color", "headwear",
    "jewelry", "armlet", "arms", "build", "trim", "stance", "face",
    "expression", "legs", "tilt", "head_tilt", "blink", "brow_dy", "drape",
    "age", "head_scale", "eye_pop", "fx", "gaze", "lid", "glasses", "shoes",
    "tie", "headwear_color", "hair_sway", "cloth_sway", "jewel_sway",
    "pallu_sway", "neck_sway", "nose_style", "eye_style", "braid_sway",
    "pattern", "pose_preset", "head_nod_dy", "muscle", "sleeve", "sleeve_col",
    "view", "facing", "mouth_open", "mouth_width", "front_pose",
    "front_pose_phase", "arm_overrides", "leg_overrides", "armour",
    "chest_armour", "war_helmet", "overlay_torso",
    "pose_dict", "hide_hand_weapon", "viseme", "face_profile", "body_type",
    "arm_swings",
    "camera_pitch_deg", "shoulder_scale", "waist_scale", "limb_thickness",
    "belly_roundness", "muscle_bulk", "body_fat", "halo", "aura",
    "seat_style", "side_combat_fan",
    "hip_dx", "hip_dy", "squash_y", "leg_L_foot", "leg_R_foot",
    "bow_draw_pull", "hold",
})

# Scalar pose keys forwarded from pose_dict into Figure kwargs
_POSE_SCALAR_KEYS = (
    "pose", "stance", "tilt", "head_tilt", "head_nod_dy",
    "expression", "mouth", "mouth_open", "mouth_width", "viseme",
    "blink", "lid", "brow_dy", "gaze", "eye_pop",
    "hair_sway", "cloth_sway", "pallu_sway", "neck_sway", "jewel_sway",
    "braid_sway", "face_profile", "body_type", "eyes",
    "camera_pitch_deg", "shoulder_scale", "waist_scale", "limb_thickness",
    "hip_dx", "hip_dy", "squash_y", "leg_L_foot", "leg_R_foot",
    "bow_draw_pull", "hold",
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_arm_class():
    import crayon_human as _ch
    return _ch.Arm


def _clone_arm(a: Any) -> Any:
    Arm = _get_arm_class()
    return Arm(
        side="L" if a.sd < 0 else "R",
        upper=a.upper,
        fore=a.fore,
        ul=a.ul,
        fl=a.fl,
        hand=a.hand,
        hold=a.hold,
        hold_angle=a.hold_angle,
        dy=a.dy,
        hold_dy=a.hold_dy,
        hold_dx=a.hold_dx,
        back=a.back,
    )



# ---------------------------------------------------------------------------
# Track 4 (v97.0.0): NaN/Inf Safety, Multi-View & Alias Normalization,
# Typo Hints (difflib), and Smooth Torso/Shoulder/Hip Proportion Harmony
# ---------------------------------------------------------------------------

def _safe_float(
    val: Any,
    default: float = 0.0,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    """Convert to finite float safely (guards against None, NaN, Inf, and bad strings)."""
    if val is None or isinstance(val, bool):
        fv = float(default)
    else:
        try:
            fv = float(val)
        except (TypeError, ValueError):
            fv = float(default)
    if not math.isfinite(fv):
        fv = float(default)
    if lo is not None and fv < lo:
        fv = float(lo)
    if hi is not None and fv > hi:
        fv = float(hi)
    return fv


def _safe_phase(phase: Any, default: float = 0.5) -> float:
    """Clamp animation/pose phase safely to finite [0.0, 1.0]."""
    return _safe_float(phase, default=default, lo=0.0, hi=1.0)


def _safe_scale(scale: Any, default: float = 1.0, lo: float = 0.65, hi: float = 1.55) -> float:
    """Clamp anatomical scale multipliers safely to finite [lo, hi]."""
    return _safe_float(scale, default=default, lo=lo, hi=hi)


SUPPORTED_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

VIEW_PITCH_DEGREES: Dict[str, float] = {
    "high_angle_40": 40.0,
    "birdseye_60": 60.0,
}

VIEW_ALIASES: Dict[str, str] = {
    # Front
    "front": "front",
    "frontal": "front",
    "face_on": "front",
    "straight": "front",
    "eye_level": "front",
    "0": "front",
    "0deg": "front",
    # 3/4
    "3/4": "three_quarter",
    "3_4": "three_quarter",
    "34": "three_quarter",
    "three_quarter": "three_quarter",
    "threequarter": "three_quarter",
    "three_quarters": "three_quarter",
    "tq": "three_quarter",
    "quarter": "three_quarter",
    "hero_34": "three_quarter",
    # Side
    "side": "side",
    "profile": "side",
    "side_view": "side",
    "lateral": "side",
    "90": "side",
    "90deg": "side",
    # High Angle 40 deg
    "high_angle_40": "high_angle_40",
    "high_40": "high_angle_40",
    "high40": "high_angle_40",
    "high_angle": "high_angle_40",
    "crane_40": "high_angle_40",
    "aerial_40": "high_angle_40",
    "aerial_34": "high_angle_40",
    "elevated_40": "high_angle_40",
    "40": "high_angle_40",
    "40deg": "high_angle_40",
    "40_deg": "high_angle_40",
    # Birdseye 60 deg
    "birdseye_60": "birdseye_60",
    "birdseye": "birdseye_60",
    "bird_eye": "birdseye_60",
    "birds_eye": "birdseye_60",
    "aerial_60": "birdseye_60",
    "elevated_60": "birdseye_60",
    "overhead": "birdseye_60",
    "top_down": "birdseye_60",
    "topdown": "birdseye_60",
    "60": "birdseye_60",
    "60deg": "birdseye_60",
    "60_deg": "birdseye_60",
}

_FRONT_ENGINE_POSES: Tuple[str, ...] = (
    "heroic_guard",
    "forward_lunge_strike",
    "overhead_cleave_ready",
    "cross_arm_block",
    "low_sweep_crouch",
    "divine_wrath_roar",
    "archer_front_aim",
    "victory_salute",
)

_BUILTIN_ERGONOMIC_POSES: Tuple[str, ...] = (
    "stand",
    "namaste",
    "blessing",
    "meditate",
    "seated_throne",
    "aerial_hover",
)

CANON_POSE_CATEGORIES: Dict[str, Tuple[str, ...]] = {
    "combat": (
        "heroic_guard",
        "forward_lunge_strike",
        "overhead_cleave_ready",
        "cross_arm_block",
        "low_sweep_crouch",
        "divine_wrath_roar",
        "archer_front_aim",
    ),
    "standing": (
        "stand",
        "victory_salute",
    ),
    "devotional": (
        "namaste",
        "blessing",
    ),
    "seated": (
        "meditate",
        "seated_throne",
    ),
    "aerial": (
        "aerial_hover",
    ),
}

POSE_ALIASES: Dict[str, str] = {
    # Combat / front_pose_engine canonical & shorthand aliases
    "heroic_guard": "heroic_guard",
    "heroic": "heroic_guard",
    "guard": "heroic_guard",
    "ready": "heroic_guard",
    "combat_ready": "heroic_guard",
    "battle_ready": "heroic_guard",
    "combat": "heroic_guard",
    "forward_lunge_strike": "forward_lunge_strike",
    "lunge": "forward_lunge_strike",
    "strike": "forward_lunge_strike",
    "attack": "forward_lunge_strike",
    "forward_lunge": "forward_lunge_strike",
    "slash": "forward_lunge_strike",
    "thrust": "forward_lunge_strike",
    "overhead_cleave_ready": "overhead_cleave_ready",
    "cleave": "overhead_cleave_ready",
    "overhead": "overhead_cleave_ready",
    "overhead_cleave": "overhead_cleave_ready",
    "heavy_strike": "overhead_cleave_ready",
    "smash": "overhead_cleave_ready",
    "cross_arm_block": "cross_arm_block",
    "block": "cross_arm_block",
    "defend": "cross_arm_block",
    "shield_block": "cross_arm_block",
    "cross_block": "cross_arm_block",
    "parry": "cross_arm_block",
    "low_sweep_crouch": "low_sweep_crouch",
    "crouch": "low_sweep_crouch",
    "low_sweep": "low_sweep_crouch",
    "sweep": "low_sweep_crouch",
    "duck": "low_sweep_crouch",
    "dodge": "low_sweep_crouch",
    "divine_wrath_roar": "divine_wrath_roar",
    "wrath": "divine_wrath_roar",
    "roar": "divine_wrath_roar",
    "divine_wrath": "divine_wrath_roar",
    "raudra": "divine_wrath_roar",
    "fury": "divine_wrath_roar",
    "archer_front_aim": "archer_front_aim",
    "archer": "archer_front_aim",
    "archer_aim": "archer_front_aim",
    "bow": "archer_front_aim",
    "aim": "archer_front_aim",
    "shoot": "archer_front_aim",
    "victory_salute": "victory_salute",
    "victory": "victory_salute",
    "salute": "victory_salute",
    "triumph": "victory_salute",
    "celebrate": "victory_salute",
    # Standing / Devotional / Seated / Aerial ergonomic poses
    "stand": "stand",
    "standing": "stand",
    "idle": "stand",
    "neutral": "stand",
    "rest": "stand",
    "namaste": "namaste",
    "pranam": "namaste",
    "greet": "namaste",
    "greeting": "namaste",
    "pray": "namaste",
    "devotional": "namaste",
    "blessing": "blessing",
    "bless": "blessing",
    "abhaya": "blessing",
    "varada": "blessing",
    "meditate": "meditate",
    "meditation": "meditate",
    "dhyana": "meditate",
    "lotus": "meditate",
    "padmasana": "meditate",
    "seat": "meditate",
    "seated": "meditate",
    "sit": "meditate",
    "sitting": "meditate",
    "seated_throne": "seated_throne",
    "throne": "seated_throne",
    "royal_seat": "seated_throne",
    "aerial_hover": "aerial_hover",
    "aerial": "aerial_hover",
    "hover": "aerial_hover",
    "flight": "aerial_hover",
    "flying": "aerial_hover",
    "levitate": "aerial_hover",
    "soar": "aerial_hover",
}

CANON_EMOTIONS: Tuple[str, ...] = (
    "calm", "smile", "joy", "stern", "surprised", "sad", "angry", "scared",
    "worried", "shy", "confused", "smug", "laugh", "cry", "disgust", "sleepy",
    "bored", "excited", "thinking", "devotional", "fierce_raudra",
    "smirk_mischief", "weeping", "awe_wonder", "meditative", "shocked",
    "scheming", "blushing_shy", "triumphant", "fierce",
)

EMOTION_ALIASES: Dict[str, str] = {
    "calm": "calm",
    "serene": "calm",
    "peaceful": "calm",
    "neutral": "calm",
    "smile": "smile",
    "warm": "smile",
    "happy": "joy",
    "joy": "joy",
    "joyful": "joy",
    "delighted": "joy",
    "stern": "stern",
    "focused": "stern",
    "serious": "stern",
    "determined": "stern",
    "surprised": "surprised",
    "amazed": "awe_wonder",
    "awe": "awe_wonder",
    "wonder": "awe_wonder",
    "awe_wonder": "awe_wonder",
    "sad": "sad",
    "sorrow": "sad",
    "grief": "weeping",
    "weeping": "weeping",
    "cry": "cry",
    "crying": "weeping",
    "angry": "angry",
    "mad": "angry",
    "rage": "fierce_raudra",
    "wrath": "fierce_raudra",
    "wrathful": "fierce_raudra",
    "furious": "fierce_raudra",
    "raudra": "fierce_raudra",
    "fierce_raudra": "fierce_raudra",
    "fierce": "fierce",
    "scared": "scared",
    "fear": "scared",
    "afraid": "scared",
    "worried": "worried",
    "anxious": "worried",
    "shy": "shy",
    "blushing": "blushing_shy",
    "blushing_shy": "blushing_shy",
    "confused": "confused",
    "smug": "smug",
    "mischief": "smirk_mischief",
    "smirk": "smirk_mischief",
    "smirk_mischief": "smirk_mischief",
    "laugh": "laugh",
    "laughing": "laugh",
    "disgust": "disgust",
    "sleepy": "sleepy",
    "bored": "bored",
    "excited": "excited",
    "thinking": "thinking",
    "thoughtful": "thinking",
    "devotional": "devotional",
    "devoted": "devotional",
    "reverent": "devotional",
    "meditative": "meditative",
    "bliss": "meditative",
    "trance": "meditative",
    "shocked": "shocked",
    "shock": "shocked",
    "scheming": "scheming",
    "triumphant": "triumphant",
    "victorious": "triumphant",
}

BODY_TYPE_ALIASES: Dict[str, str] = {
    "thin": "slim",
    "lithe": "slender",
    "ascetic": "lean",
    "sage": "lean",
    "nimble": "agile",
    "normal": "average",
    "medium": "average",
    "default": "standard",
    "goddess": "graceful",
    "devi": "graceful",
    "deity": "divine",
    "god": "divine",
    "fit": "athletic",
    "hero": "heroic",
    "strong": "muscular",
    "mighty": "muscular",
    "fighter": "warrior",
    "warrior_build": "warrior",
    "buff": "brawny",
    "massive": "heavy",
    "colossal": "giant",
    "demon": "asura",
    "rakshasa": "asura",
    "chubby": "plump",
    "round": "rotund",
}


def suggest_typo_hint(
    raw: Any,
    valid_keys: Iterable[str],
    label: str = "value",
    cutoff: float = 0.60,
) -> Optional[str]:
    """Return a concise difflib typo suggestion string if `raw` resembles a known key."""
    if raw is None:
        return None
    cleaned = str(raw).strip().lower().replace("-", "_").replace(" ", "_")
    if not cleaned:
        return None
    keys_list = sorted({str(k).strip().lower() for k in valid_keys if k})
    if cleaned in keys_list:
        return None
    matches = difflib.get_close_matches(cleaned, keys_list, n=3, cutoff=cutoff)
    if matches:
        if len(matches) == 1:
            return f"Unknown {label} {raw!r}; resolved closest match {matches[0]!r}."
        joined = ", ".join(repr(m) for m in matches)
        return f"Unknown {label} {raw!r}; did you mean {joined}?"
    return f"Unknown {label} {raw!r}; using safe default."


def normalize_view(
    view: Optional[str],
    *,
    return_hint: bool = False,
) -> Union[str, Tuple[str, Optional[str]]]:
    """Normalize any view alias into canonical ('front', 'three_quarter', 'side', 'high_angle_40', 'birdseye_60')."""
    if not view:
        return ("front", None) if return_hint else "front"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    if vn in VIEW_ALIASES:
        res = VIEW_ALIASES[vn]
        return (res, None) if return_hint else res
    # Forgiving difflib typo recovery
    matches = difflib.get_close_matches(vn, list(VIEW_ALIASES.keys()), n=1, cutoff=0.62)
    if matches:
        res = VIEW_ALIASES[matches[0]]
        hint = f"View typo {view!r} normalized to {res!r} (matched alias {matches[0]!r})."
        return (res, hint) if return_hint else res
    hint = suggest_typo_hint(view, VIEW_ALIASES.keys(), label="view")
    return ("front", hint) if return_hint else "front"


def normalize_pose(
    pose: Optional[str],
    *,
    return_hint: bool = False,
) -> Union[str, Tuple[str, Optional[str]]]:
    """Normalize any pose name or shorthand alias with difflib typo recovery."""
    if not pose:
        return ("heroic_guard", None) if return_hint else "heroic_guard"
    key = str(pose).strip().lower().replace("-", "_").replace(" ", "_")
    if key in POSE_ALIASES:
        res = POSE_ALIASES[key]
        return (res, None) if return_hint else res
    matches = difflib.get_close_matches(key, list(POSE_ALIASES.keys()), n=1, cutoff=0.60)
    if matches:
        res = POSE_ALIASES[matches[0]]
        hint = f"Pose typo {pose!r} normalized to {res!r} (matched alias {matches[0]!r})."
        return (res, hint) if return_hint else res
    hint = suggest_typo_hint(pose, POSE_ALIASES.keys(), label="pose")
    return ("heroic_guard", hint) if return_hint else "heroic_guard"


def normalize_emotion(
    emotion: Optional[str],
    *,
    return_hint: bool = False,
) -> Union[str, Tuple[str, Optional[str]]]:
    """Normalize any emotion/expression name or alias with difflib typo recovery."""
    if not emotion:
        return ("calm", None) if return_hint else "calm"
    key = str(emotion).strip().lower().replace("-", "_").replace(" ", "_")
    if key in EMOTION_ALIASES:
        res = EMOTION_ALIASES[key]
        return (res, None) if return_hint else res
    if key in CANON_EMOTIONS:
        return (key, None) if return_hint else key
    pool = list(EMOTION_ALIASES.keys()) + list(CANON_EMOTIONS)
    matches = difflib.get_close_matches(key, pool, n=1, cutoff=0.60)
    if matches:
        res = EMOTION_ALIASES.get(matches[0], matches[0])
        hint = f"Emotion typo {emotion!r} normalized to {res!r} (matched {matches[0]!r})."
        return (res, hint) if return_hint else res
    hint = suggest_typo_hint(emotion, CANON_EMOTIONS, label="emotion")
    return ("calm", hint) if return_hint else "calm"


def normalize_body_type(
    body_type: Optional[str],
    *,
    return_hint: bool = False,
) -> Union[str, Tuple[str, Optional[str]]]:
    """Normalize any body_type name or alias with difflib typo recovery."""
    if not body_type:
        return ("standard", None) if return_hint else "standard"
    key = str(body_type).strip().lower().replace("-", "_").replace(" ", "_")
    if key in BODY_TYPE_MAP:
        return (key, None) if return_hint else key
    if key in BODY_TYPE_ALIASES:
        res = BODY_TYPE_ALIASES[key]
        return (res, None) if return_hint else res
    pool = list(BODY_TYPE_MAP.keys()) + list(BODY_TYPE_ALIASES.keys())
    matches = difflib.get_close_matches(key, pool, n=1, cutoff=0.60)
    if matches:
        res = BODY_TYPE_ALIASES.get(matches[0], matches[0])
        hint = f"Body type typo {body_type!r} normalized to {res!r} (matched {matches[0]!r})."
        return (res, hint) if return_hint else res
    hint = suggest_typo_hint(body_type, BODY_TYPE_MAP.keys(), label="body_type")
    return ("standard", hint) if return_hint else "standard"


def _synthesize_builtin_pose(canon_pose: str, phase: float) -> Dict[str, Any]:
    """Synthesize a clean pose dict for built-in standing/devotional/seated/aerial poses."""
    p = _safe_phase(phase, 0.5)
    sway = math.sin(p * math.pi * 2.0)
    breath = math.sin(p * math.pi)
    if canon_pose == "stand":
        return {
            "pose": "stand",
            "stance": "straight",
            "tilt": round(1.2 * sway, 2),
            "head_tilt": round(1.5 * sway, 2),
            "head_nod_dy": round(1.5 * breath, 2),
            "hair_sway": round(2.5 * sway, 2),
            "cloth_sway": round(2.0 * sway, 2),
            "arm_angles": {
                "L": (round(10.0 + 2.0 * sway, 2), round(6.0 + 1.5 * breath, 2)),
                "R": (round(10.0 - 2.0 * sway, 2), round(6.0 + 1.5 * breath, 2)),
            },
        }
    if canon_pose == "namaste":
        return {
            "pose": "stand",
            "stance": "straight",
            "expression": "devotional",
            "tilt": round(2.0 * breath, 2),
            "head_tilt": round(3.0 * breath, 2),
            "head_nod_dy": round(4.0 * breath, 2),
            "arm_angles": {
                "L": {"upper": 22.0, "fore": -118.0, "hand": "open"},
                "R": {"upper": 22.0, "fore": -118.0, "hand": "open"},
            },
            "hair_sway": round(1.8 * sway, 2),
            "cloth_sway": round(1.5 * sway, 2),
        }
    if canon_pose == "blessing":
        return {
            "pose": "stand",
            "stance": "straight",
            "expression": "smile",
            "tilt": round(-1.5 * breath, 2),
            "head_tilt": round(2.0 * sway, 2),
            "arm_angles": {
                "L": {"upper": 14.0, "fore": 10.0, "hand": "open"},
                "R": {"upper": 42.0, "fore": -125.0, "hand": "open"},
            },
            "hair_sway": round(2.0 * sway, 2),
            "cloth_sway": round(2.2 * sway, 2),
        }
    if canon_pose == "meditate":
        return {
            "pose": "seat",
            "stance": "straight",
            "expression": "meditative",
            "tilt": 0.0,
            "head_tilt": round(1.0 * sway, 2),
            "head_nod_dy": round(2.0 * breath, 2),
            "blink": 0.88,
            "arm_angles": {
                "L": {"upper": 18.0, "fore": -58.0, "hand": "open"},
                "R": {"upper": 18.0, "fore": -58.0, "hand": "open"},
            },
            "hair_sway": round(1.2 * sway, 2),
            "cloth_sway": round(1.0 * sway, 2),
        }
    if canon_pose == "seated_throne":
        return {
            "pose": "seat",
            "stance": "straight",
            "expression": "calm",
            "tilt": round(1.0 * sway, 2),
            "head_tilt": round(1.5 * sway, 2),
            "arm_angles": {
                "L": {"upper": 24.0, "fore": -36.0},
                "R": {"upper": 28.0, "fore": -42.0},
            },
            "hair_sway": round(1.5 * sway, 2),
            "cloth_sway": round(1.5 * sway, 2),
        }
    if canon_pose == "aerial_hover":
        return {
            "pose": "stand",
            "stance": "hero",
            "tilt": round(4.5 * sway, 2),
            "head_tilt": round(-2.5 * sway, 2),
            "head_nod_dy": round(-3.0 * breath, 2),
            "hair_sway": round(9.0 * sway, 2),
            "cloth_sway": round(10.0 * sway, 2),
            "pallu_sway": round(11.0 * sway, 2),
            "arm_angles": {
                "L": (round(32.0 + 6.0 * breath, 2), round(18.0 + 4.0 * sway, 2)),
                "R": (round(38.0 + 6.0 * breath, 2), round(22.0 - 4.0 * sway, 2)),
            },
            "legs": {
                "L": {"thigh": round(-10.0 + 4.0 * sway, 2), "shin": round(18.0 + 3.0 * breath, 2)},
                "R": {"thigh": round(12.0 - 4.0 * sway, 2), "shin": round(14.0 - 3.0 * breath, 2)},
            },
        }
    return {"pose": "stand", "stance": "straight"}


def compute_proportion_harmony(
    view: str = "front",
    pose_mode: str = "standing",
    base_build: float = 1.0,
    shoulder_scale: float = 1.0,
    waist_scale: float = 1.0,
    limb_thickness: float = 1.0,
    tilt: float = 0.0,
) -> Dict[str, float]:
    """Compute smooth, bounded torso/shoulder/hip proportion harmony across standing, combat, seated, and aerial views.

    Eliminates sudden scale or offset jumps when switching a canon between standing,
    combat, seated, and aerial (`high_angle_40` / `birdseye_60`) views while guarding
    against NaN/Inf values.
    """
    v = normalize_view(view)
    pm = str(pose_mode or "standing").strip().lower()
    b = _safe_scale(base_build, default=1.0, lo=0.65, hi=1.55)
    sh = _safe_scale(shoulder_scale, default=1.0, lo=0.78, hi=1.32)
    wa = _safe_scale(waist_scale, default=1.0, lo=0.78, hi=1.32)
    lt = _safe_scale(limb_thickness, default=1.0, lo=0.80, hi=1.28)
    tl = _safe_float(tilt, default=0.0, lo=-22.0, hi=22.0)

    # Mode-specific gentle anatomical continuity targets (no sudden jumps)
    if pm == "seated":
        sh_target = max(0.86, min(1.22, sh * 1.00))
        wa_target = max(0.88, min(1.24, wa * 1.02))
        lt_target = max(0.86, min(1.20, lt * 1.00))
        tl_clamped = max(-10.0, min(10.0, tl))
    elif pm == "combat":
        sh_target = max(0.88, min(1.24, sh * 1.03))
        wa_target = max(0.84, min(1.20, wa * 0.98))
        lt_target = max(0.88, min(1.22, lt * 1.02))
        tl_clamped = max(-18.0, min(18.0, tl))
    elif pm == "aerial":
        sh_target = max(0.88, min(1.20, sh * 1.00))
        wa_target = max(0.88, min(1.20, wa * 1.00))
        lt_target = max(0.88, min(1.20, lt * 1.00))
        tl_clamped = max(-12.0, min(12.0, tl))
    else:  # standing
        sh_target = max(0.86, min(1.24, sh))
        wa_target = max(0.86, min(1.24, wa))
        lt_target = max(0.86, min(1.22, lt))
        tl_clamped = max(-14.0, min(14.0, tl))

    # Aerial camera views (high_angle_40, birdseye_60) harmonize shoulder/waist ratio
    # so overhead foreshortening never exaggerates torso width or causes sudden scale jumps
    if v in ("high_angle_40", "birdseye_60"):
        blend = 0.85 if v == "birdseye_60" else 0.92
        sh_target = round(1.0 + (sh_target - 1.0) * blend, 4)
        wa_target = round(1.0 + (wa_target - 1.0) * blend, 4)
        tl_clamped = max(-10.0, min(10.0, tl_clamped))
    elif v in ("side", "three_quarter"):
        tl_clamped = max(-16.0, min(16.0, tl_clamped))

    # Keep shoulder-to-waist ratio within natural proportion envelope [0.85, 1.38]
    if wa_target > 1e-4:
        ratio = sh_target / wa_target
        if ratio > 1.38:
            wa_target = round(sh_target / 1.38, 4)
        elif ratio < 0.85:
            wa_target = round(sh_target / 0.85, 4)

    out: Dict[str, float] = {
        "build": round(b, 4),
        "shoulder_scale": round(sh_target, 4),
        "waist_scale": round(wa_target, 4),
        "limb_thickness": round(lt_target, 4),
        "tilt": round(tl_clamped, 2),
    }
    if v in VIEW_PITCH_DEGREES:
        out["camera_pitch_deg"] = VIEW_PITCH_DEGREES[v]
    return out


def _infer_pose_mode(pose_name: Optional[str], pose_val: Optional[str], view: str) -> str:
    """Infer posture category ('standing', 'combat', 'seated', 'aerial') for proportion harmony."""
    if str(pose_val or "").strip().lower() == "seat":
        return "seated"
    if pose_name:
        pn = str(pose_name).strip().lower()
        if pn in CANON_POSE_CATEGORIES["seated"]:
            return "seated"
        if pn in CANON_POSE_CATEGORIES["aerial"]:
            return "aerial"
        if pn in CANON_POSE_CATEGORIES["combat"]:
            return "combat"
    if view in ("high_angle_40", "birdseye_60"):
        return "aerial"
    return "standing"


def list_supported_poses() -> Dict[str, Any]:
    """Discovery helper returning all supported canonical poses, views, emotions, body types, and aliases."""
    return {
        "poses": list(_FRONT_ENGINE_POSES) + list(_BUILTIN_ERGONOMIC_POSES),
        "pose_aliases": dict(POSE_ALIASES),
        "views": list(SUPPORTED_VIEWS),
        "view_aliases": dict(VIEW_ALIASES),
        "emotions": list(CANON_EMOTIONS),
        "emotion_aliases": dict(EMOTION_ALIASES),
        "body_types": sorted(BODY_TYPE_MAP.keys()),
        "body_type_aliases": dict(BODY_TYPE_ALIASES),
        "categories": {k: list(v) for k, v in CANON_POSE_CATEGORIES.items()},
    }


def _norm_view(view: Optional[str]) -> str:
    return str(normalize_view(view))


def _merge_legs(base_legs: Optional[Dict[str, Any]], override_legs: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not base_legs and not override_legs:
        return None
    out: Dict[str, Any] = {}
    if isinstance(base_legs, dict):
        for k, v in base_legs.items():
            out[k] = dict(v) if isinstance(v, dict) else v
    if isinstance(override_legs, dict):
        for k, v in override_legs.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                merged = dict(out[k])
                merged.update(v)
                out[k] = merged
            elif isinstance(v, dict):
                out[k] = dict(v)
            else:
                out[k] = v
    return out


def _hold_name(hold: Any) -> str:
    if hold is None:
        return ""
    if isinstance(hold, str):
        return hold.strip().lower()
    if callable(hold):
        return getattr(hold, "__name__", "").strip().lower()
    return str(hold).strip().lower()


def _solve_2bone_ik(
    sd: int,
    target_dx: float,
    target_dy: float,
    ul: float,
    fl: float,
    bend_sign: int = 1,
) -> Tuple[float, float]:
    """Solve 2-bone arm IK in Arm's coordinate convention (0 deg = straight down, outward positive)."""
    # Arm.joints: ex = sx + sd*ul*sin(u), ey = sy + ul*cos(u)
    ox = sd * _safe_float(target_dx, 0.0)
    oy = _safe_float(target_dy, 0.0)
    ul = max(1.0, _safe_float(ul, 200.0, lo=1.0, hi=1000.0))
    fl = max(1.0, _safe_float(fl, 198.0, lo=1.0, hi=1000.0))
    dist = math.hypot(ox, oy)
    max_r = max(1.0, ul + fl - 1.0)
    min_r = abs(ul - fl) + 1.0
    if dist < 1e-3:
        return 10.0, 6.0
    d = max(min_r, min(max_r, dist))
    base_ang = math.atan2(ox, oy)
    cos_a = max(-1.0, min(1.0, (ul * ul + d * d - fl * fl) / (2.0 * ul * d)))
    a = math.acos(cos_a)
    u_rad = base_ang + bend_sign * a
    ex = ul * math.sin(u_rad)
    ey = ul * math.cos(u_rad)
    tx = ox * (d / dist)
    ty = oy * (d / dist)
    f_rad = math.atan2(tx - ex, ty - ey)
    return round(math.degrees(u_rad), 2), round(math.degrees(f_rad), 2)


def resolve_viseme(viseme: Optional[str]) -> Dict[str, Any]:
    """Map a viseme name ('mm', 'ah', 'oh', 'ee', 'smile', etc.) to Figure mouth kwargs.
    Returns {} for neutral/silent tokens ('rest', 'none', '') so native expression mouths stay intact."""
    if not viseme:
        return {}
    key = str(viseme).strip().lower()
    if key in ("", "rest", "none", "null", "silent"):
        return {}
    if key in VISEME_MAP:
        return dict(VISEME_MAP[key])
    # Prefix/alias fallback
    if key.startswith("u") or key.startswith("w"):
        return dict(VISEME_MAP["oo"])
    if key.startswith("o"):
        return dict(VISEME_MAP["oh"])
    if key.startswith("a"):
        return dict(VISEME_MAP["ah"])
    if key.startswith("i"):
        return {"mouth": "ee", "mouth_open": 0.34, "mouth_width": 1.18}
    if key.startswith("e"):
        return {"mouth": "ee", "mouth_open": 0.52, "mouth_width": 1.06}
    if key.startswith("m") or key.startswith("b") or key.startswith("p"):
        return dict(VISEME_MAP["mm"])
    if key.startswith("f") or key.startswith("v"):
        return dict(VISEME_MAP["fv"])
    return dict(VISEME_MAP["smile"])


def resolve_face_profile(face_profile: Any) -> Dict[str, Any]:
    """Resolve face_profile string or dict into Figure face/nose/eye kwargs."""
    if not face_profile:
        return {}
    if isinstance(face_profile, dict):
        out: Dict[str, Any] = {}
        for k in ("face", "nose_style", "eye_style"):
            if k in face_profile and face_profile[k] is not None:
                out[k] = face_profile[k]
        return out
    key = str(face_profile).strip().lower().replace("-", "_").replace(" ", "_")
    return dict(FACE_PROFILE_MAP.get(key, {}))


def resolve_body_type(body_type: Any) -> Dict[str, float]:
    """Resolve body_type string or dict into finite build multiplier / muscle settings (with alias & typo recovery)."""
    if not body_type:
        return {}
    if isinstance(body_type, dict):
        out: Dict[str, float] = {}
        if "build" in body_type and body_type["build"] is not None:
            out["build"] = _safe_scale(body_type["build"], default=1.0)
        if "build_mult" in body_type and body_type["build_mult"] is not None:
            out["build_mult"] = _safe_scale(body_type["build_mult"], default=1.0)
        if "muscle" in body_type and body_type["muscle"] is not None:
            out["muscle"] = _safe_float(body_type["muscle"], default=0.0, lo=-1.0, hi=1.5)
        return out
    canon_bt = str(normalize_body_type(str(body_type)))
    return dict(BODY_TYPE_MAP.get(canon_bt, {}))


# ---------------------------------------------------------------------------
# Multi-arm retargeting & weapon hiding
# ---------------------------------------------------------------------------

def _parse_arm_key(k: Any) -> Optional[Tuple[int, Optional[bool]]]:
    """Parse an arm key like 'L', 'R', 'left', 'right', 'L_back', 'R_front' -> (sd, back_or_None)."""
    if isinstance(k, int):
        return None
    sk = str(k).strip().lower()
    is_back: Optional[bool] = None
    if "back" in sk or sk.endswith("_b") or sk.startswith("b_"):
        is_back = True
    elif "front" in sk or sk.endswith("_f") or sk.startswith("f_") or "primary" in sk:
        is_back = False
    if sk in ("l", "left") or sk.startswith("l_") or sk.startswith("left"):
        return (-1, is_back)
    if sk in ("r", "right") or sk.startswith("r_") or sk.startswith("right"):
        return (1, is_back)
    return None


def _weapon_matches(hold_val: Any, query: str) -> bool:
    hn = _hold_name(hold_val)
    if not hn:
        return False
    q = str(query).strip().lower()
    if not q:
        return False
    if q in hn or hn in q:
        return True
    for fam, aliases in _WEAPON_ALIASES.items():
        if q == fam or q in aliases:
            if any(al in hn for al in aliases):
                return True
    return False


def _find_primary_indices(arms: Sequence[Any]) -> Tuple[Optional[int], Optional[int]]:
    """Identify primary (L, R) front arm indices for 2, 4, 8, or 10+ arm figures."""
    def _is_back(arm: Any) -> bool:
        return bool(arm.get("back", False)) if isinstance(arm, dict) else bool(getattr(arm, "back", False))

    front_l = [i for i, a in enumerate(arms) if _arm_side_sign(a) < 0 and not _is_back(a)]
    front_r = [i for i, a in enumerate(arms) if _arm_side_sign(a) > 0 and not _is_back(a)]
    # For 8-arm deities (like Chandika/Durga: indices 0,1 = upper front; 2,3 = primary mid combat),
    # prefer index 2/3 if present with weapons; otherwise first front arm on each side.
    if len(arms) >= 8 and len(front_l) >= 2 and len(front_r) >= 2:
        p_l = front_l[1]
        p_r = front_r[1]
    else:
        p_l = front_l[0] if front_l else next((i for i, a in enumerate(arms) if _arm_side_sign(a) < 0), None)
        p_r = front_r[0] if front_r else next((i for i, a in enumerate(arms) if _arm_side_sign(a) > 0), None)
    return p_l, p_r


def _apply_arm_spec(arm: Any, spec: Any, preserve_weapons: bool = True, sw: float = 140.0) -> None:
    """Apply an Arm, tuple/list of angles, scalar delta, or dict spec onto a cloned Arm."""
    Arm = _get_arm_class()
    if isinstance(spec, Arm):
        arm.upper = spec.upper
        arm.fore = spec.fore
        arm.ul = spec.ul
        arm.fl = spec.fl
        arm.dy = spec.dy
        if arm.hold is None or not preserve_weapons:
            if spec.hand:
                arm.hand = spec.hand
        elif spec.hand and spec.hand != "rest" and arm.hand == "rest":
            arm.hand = spec.hand
        if not preserve_weapons:
            arm.hold = spec.hold
            arm.hold_angle = spec.hold_angle
            arm.hold_dx = spec.hold_dx
            arm.hold_dy = spec.hold_dy
        elif spec.hold is not None and arm.hold is None:
            arm.hold = spec.hold
            arm.hold_angle = spec.hold_angle
            arm.hold_dx = spec.hold_dx
            arm.hold_dy = spec.hold_dy
        return

    if isinstance(spec, (int, float)):
        # Scalar swing delta
        arm.upper = arm.upper + float(spec)
        arm.fore = arm.fore + float(spec) * 0.6
        return

    if isinstance(spec, (tuple, list)):
        if len(spec) >= 1 and spec[0] is not None:
            arm.upper = float(spec[0])
        if len(spec) >= 2 and spec[1] is not None:
            arm.fore = float(spec[1])
        if len(spec) >= 3 and spec[2] is not None:
            arm.hold_angle = float(spec[2])
        return

    if isinstance(spec, dict):
        # Target-based 2-bone IK if target / wrist_target / target_offset is given
        if "target_offset" in spec and spec["target_offset"] is not None:
            tdx, tdy = spec["target_offset"]
            u_ik, f_ik = _solve_2bone_ik(arm.sd, tdx, tdy, arm.ul, arm.fl)
            arm.upper, arm.fore = u_ik, f_ik
        elif ("target" in spec and spec["target"] is not None) or (
            "wrist_target" in spec and spec["wrist_target"] is not None
        ):
            tx, ty = spec.get("wrist_target") or spec.get("target")
            sx = 540.0 + arm.sd * sw
            sy = 985.0 + arm.dy
            u_ik, f_ik = _solve_2bone_ik(arm.sd, tx - sx, ty - sy, arm.ul, arm.fl)
            arm.upper, arm.fore = u_ik, f_ik

        # Explicit absolute angles override IK
        if "upper" in spec and spec["upper"] is not None:
            arm.upper = float(spec["upper"])
        if "fore" in spec and spec["fore"] is not None:
            arm.fore = float(spec["fore"])
        if "d_upper" in spec and spec["d_upper"] is not None:
            arm.upper = arm.upper + float(spec["d_upper"])
        if "d_fore" in spec and spec["d_fore"] is not None:
            arm.fore = arm.fore + float(spec["d_fore"])
        if "delta_upper" in spec and spec["delta_upper"] is not None:
            arm.upper = arm.upper + float(spec["delta_upper"])
        if "delta_fore" in spec and spec["delta_fore"] is not None:
            arm.fore = arm.fore + float(spec["delta_fore"])
        if "ul" in spec and spec["ul"] is not None:
            arm.ul = float(spec["ul"])
        if "fl" in spec and spec["fl"] is not None:
            arm.fl = float(spec["fl"])
        if "dy" in spec and spec["dy"] is not None:
            arm.dy = float(spec["dy"])
        if "wrist_angle" in spec and spec["wrist_angle"] is not None and "hold_angle" not in spec:
            # Map wrist angle gently into hold_angle only if not explicitly set
            if spec.get("apply_wrist_to_hold", False):
                arm.hold_angle = float(spec["wrist_angle"])
        if "hold_angle" in spec and spec["hold_angle"] is not None:
            arm.hold_angle = float(spec["hold_angle"])
        if "d_hold_angle" in spec and spec["d_hold_angle"] is not None:
            arm.hold_angle = arm.hold_angle + float(spec["d_hold_angle"])
        if "hold_dx" in spec and spec["hold_dx"] is not None:
            arm.hold_dx = float(spec["hold_dx"])
        if "hold_dy" in spec and spec["hold_dy"] is not None:
            arm.hold_dy = float(spec["hold_dy"])
        if "hand" in spec and spec["hand"] is not None:
            if not preserve_weapons or arm.hold is None or spec["hand"] != "rest":
                arm.hand = spec["hand"]
        if "hold" in spec:
            if spec["hold"] is None:
                if not preserve_weapons or spec.get("clear_hold", False):
                    arm.hold = None
            elif not preserve_weapons or arm.hold is None or spec.get("replace_hold", False):
                arm.hold = spec["hold"]
        if "back" in spec and spec["back"] is not None:
            arm.back = bool(spec["back"])


def retarget_arms(
    base_arms: Optional[Sequence[Any]],
    pose_arms: Optional[Sequence[Any]] = None,
    arm_angles: Any = None,
    arm_pose: Optional[Dict[str, Any]] = None,
    arm_overrides: Any = None,
    arm_swings: Any = None,
    sw: float = 140.0,
    preserve_weapons: bool = True,
    secondary_scale: float = 0.35,
) -> Optional[List[Any]]:
    """Retarget 2, 4, 8, or 10+ canon Arms with pose/angle/swing overrides while preserving held weapons."""
    Arm = _get_arm_class()
    if base_arms is None:
        if pose_arms is not None:
            cloned = [
                _clone_arm(a) if isinstance(a, Arm) else _dict_to_arm(a)
                for a in pose_arms
            ]
        else:
            cloned = [Arm("L", 9, 5), Arm("R", 9, 5)]
    else:
        cloned = [_clone_arm(a) for a in base_arms]

    if not cloned:
        return cloned

    p_l, p_r = _find_primary_indices(cloned)

    # 1. Apply pose_arms (from front_pose_engine, human_actions, projectile_engine, or manual list)
    if pose_arms is not None and len(pose_arms) > 0:
        if base_arms is not None:
            if len(pose_arms) == len(cloned):
                for i, pa in enumerate(pose_arms):
                    _apply_arm_spec(cloned[i], pa, preserve_weapons=preserve_weapons, sw=sw)
            else:
                # Retarget primary L & R arms, and apply subtle sympathetic delta to secondary arms
                deltas_by_sd: Dict[int, Tuple[float, float]] = {}
                used = set()
                for pa in pose_arms:
                    if isinstance(pa, Arm):
                        pa_sd, pa_back = pa.sd, bool(pa.back)
                    elif isinstance(pa, dict):
                        pa_sd = -1 if str(pa.get("side", "L")).upper().startswith("L") else 1
                        pa_back = bool(pa.get("back", False))
                    else:
                        continue
                    target_idx = None
                    if not pa_back:
                        cand = p_l if pa_sd < 0 else p_r
                        if cand is not None and cand not in used:
                            target_idx = cand
                    if target_idx is None:
                        for i, a in enumerate(cloned):
                            if i not in used and a.sd == pa_sd and bool(a.back) == pa_back:
                                target_idx = i
                                break
                    if target_idx is None:
                        for i, a in enumerate(cloned):
                            if i not in used and a.sd == pa_sd:
                                target_idx = i
                                break
                    if target_idx is not None:
                        used.add(target_idx)
                        old_u, old_f = cloned[target_idx].upper, cloned[target_idx].fore
                        _apply_arm_spec(cloned[target_idx], pa, preserve_weapons=preserve_weapons, sw=sw)
                        if pa_sd not in deltas_by_sd:
                            deltas_by_sd[pa_sd] = (
                                cloned[target_idx].upper - old_u,
                                cloned[target_idx].fore - old_f,
                            )
                # Sympathetic follow-through on remaining multi-arms so 4/8/10-arm deities stay alive
                if secondary_scale and len(cloned) > len(used):
                    for i, a in enumerate(cloned):
                        if i in used:
                            continue
                        if a.sd in deltas_by_sd:
                            du, df = deltas_by_sd[a.sd]
                            sc = secondary_scale * (0.65 if a.back else 1.0)
                            a.upper = round(a.upper + max(-28.0, min(28.0, du * sc)), 2)
                            a.fore = round(a.fore + max(-28.0, min(28.0, df * sc)), 2)

    # 2. Apply arm_pose (e.g. front_pose_engine.canon_pose_overrides()["arm_pose"])
    if isinstance(arm_pose, dict):
        _apply_mapping_to_arms(cloned, arm_pose, p_l, p_r, preserve_weapons=preserve_weapons, sw=sw)

    # 3. Apply arm_angles (dict by side/index/weapon OR list of angle tuples/dicts)
    if arm_angles is not None:
        if isinstance(arm_angles, dict):
            _apply_mapping_to_arms(cloned, arm_angles, p_l, p_r, preserve_weapons=preserve_weapons, sw=sw)
        elif isinstance(arm_angles, (list, tuple)):
            for idx, spec in enumerate(arm_angles):
                if 0 <= idx < len(cloned) and spec is not None:
                    _apply_arm_spec(cloned[idx], spec, preserve_weapons=preserve_weapons, sw=sw)

    # 4. Apply arm_overrides (dict or list)
    if arm_overrides is not None:
        if isinstance(arm_overrides, dict):
            _apply_mapping_to_arms(cloned, arm_overrides, p_l, p_r, preserve_weapons=preserve_weapons, sw=sw)
        elif isinstance(arm_overrides, (list, tuple)):
            used_ov = set()
            for idx, spec in enumerate(arm_overrides):
                if isinstance(spec, Arm):
                    t_idx = None
                    for i, a in enumerate(cloned):
                        if i not in used_ov and a.sd == spec.sd and bool(a.back) == bool(spec.back):
                            t_idx = i
                            break
                    if t_idx is None:
                        for i, a in enumerate(cloned):
                            if i not in used_ov and a.sd == spec.sd:
                                t_idx = i
                                break
                    if t_idx is not None:
                        used_ov.add(t_idx)
                        _apply_arm_spec(cloned[t_idx], spec, preserve_weapons=preserve_weapons, sw=sw)
                elif isinstance(spec, dict) and "side" in spec:
                    sd_t = -1 if str(spec["side"]).upper().startswith("L") else 1
                    bk_t = bool(spec.get("back", False))
                    for i, a in enumerate(cloned):
                        if i not in used_ov and a.sd == sd_t and bool(a.back) == bk_t:
                            used_ov.add(i)
                            _apply_arm_spec(a, spec, preserve_weapons=preserve_weapons, sw=sw)
                            break
                elif 0 <= idx < len(cloned) and spec is not None:
                    used_ov.add(idx)
                    _apply_arm_spec(cloned[idx], spec, preserve_weapons=preserve_weapons, sw=sw)

    # 5. Apply arm_swings (per-arm index, side, or weapon name deltas/overrides)
    if arm_swings is not None:
        if isinstance(arm_swings, dict):
            _apply_mapping_to_arms(cloned, arm_swings, p_l, p_r, preserve_weapons=preserve_weapons, sw=sw)
        elif isinstance(arm_swings, (list, tuple)):
            for idx, spec in enumerate(arm_swings):
                if 0 <= idx < len(cloned) and spec is not None:
                    _apply_arm_spec(cloned[idx], spec, preserve_weapons=preserve_weapons, sw=sw)

    return cloned


def _dict_to_arm(d: Dict[str, Any]) -> Any:
    Arm = _get_arm_class()
    return Arm(
        side=d.get("side", "L"),
        upper=d.get("upper", 10),
        fore=d.get("fore", 6),
        ul=d.get("ul", 200),
        fl=d.get("fl", 198),
        hand=d.get("hand", "rest"),
        hold=d.get("hold"),
        hold_angle=d.get("hold_angle", 0),
        dy=d.get("dy", 0),
        hold_dy=d.get("hold_dy", 0),
        hold_dx=d.get("hold_dx", 0),
        back=bool(d.get("back", False)),
    )


def _apply_mapping_to_arms(
    cloned: List[Any],
    mapping: Dict[Any, Any],
    p_l: Optional[int],
    p_r: Optional[int],
    preserve_weapons: bool = True,
    sw: float = 140.0,
) -> None:
    for k, spec in mapping.items():
        if spec is None:
            continue
        if isinstance(k, int):
            idx = k if k >= 0 else len(cloned) + k
            if 0 <= idx < len(cloned):
                _apply_arm_spec(cloned[idx], spec, preserve_weapons=preserve_weapons, sw=sw)
            continue
        # Numeric string index
        ks = str(k).strip()
        if ks.lstrip("-").isdigit():
            idx = int(ks)
            if idx < 0:
                idx = len(cloned) + idx
            if 0 <= idx < len(cloned):
                _apply_arm_spec(cloned[idx], spec, preserve_weapons=preserve_weapons, sw=sw)
            continue
        # Side key ('L', 'R', 'left', 'right', 'L_back', 'R_front', ...)
        parsed = _parse_arm_key(k)
        if parsed is not None:
            sd_t, back_t = parsed
            target_idx = None
            if back_t is None or back_t is False:
                cand = p_l if sd_t < 0 else p_r
                if cand is not None and (back_t is None or not cloned[cand].back):
                    target_idx = cand
            if target_idx is None:
                for i, a in enumerate(cloned):
                    if a.sd == sd_t and (back_t is None or bool(a.back) == back_t):
                        target_idx = i
                        break
            if target_idx is None:
                for i, a in enumerate(cloned):
                    if a.sd == sd_t:
                        target_idx = i
                        break
            if target_idx is not None:
                _apply_arm_spec(cloned[target_idx], spec, preserve_weapons=preserve_weapons, sw=sw)
            continue
        # Weapon name match (e.g. 'trishula', 'chakra', 'khadga')
        for a in cloned:
            if _weapon_matches(a.hold, ks):
                _apply_arm_spec(a, spec, preserve_weapons=preserve_weapons, sw=sw)


_WEAPON_GRIP_HANDS = frozenset({"fist", "grip", "hold", "rest", ""})


def _arm_side_sign(arm: Any) -> int:
    """Return -1 for left arm, +1 for right arm across Arm objects and dicts."""
    if isinstance(arm, dict):
        if "sd" in arm and arm["sd"] is not None:
            return -1 if float(arm["sd"]) < 0 else 1
        side = str(arm.get("side", "L")).strip().upper()
        return -1 if side.startswith("L") else 1
    sd = getattr(arm, "sd", None)
    if sd is not None:
        return -1 if float(sd) < 0 else 1
    side = str(getattr(arm, "side", "L")).strip().upper()
    return -1 if side.startswith("L") else 1


def _arm_hold_value(arm: Any) -> Any:
    """Return held weapon/prop value from an Arm object or dict, if any."""
    if isinstance(arm, dict):
        for k in ("hold", "weapon", "prop"):
            if arm.get(k) is not None:
                return arm.get(k)
        return None
    for attr in ("hold", "weapon", "prop"):
        val = getattr(arm, attr, None)
        if val is not None:
            return val
    return None


def _clear_one_arm_weapon(arm: Any, force_open: bool = False) -> bool:
    """Clear held weapon/prop from a single Arm or arm-dict without touching jewelry/garments.

    Returns True if a held prop was present and cleared (or force_open changed hand).
    """
    if arm is None:
        return False
    if isinstance(arm, dict):
        had_prop = any(arm.get(k) is not None for k in ("hold", "weapon", "prop"))
        if "hold" in arm:
            arm["hold"] = None
        if "weapon" in arm:
            arm["weapon"] = None
        if "prop" in arm:
            arm["prop"] = None
        if "hold_angle" in arm:
            arm["hold_angle"] = 0
        if "hold_dx" in arm:
            arm["hold_dx"] = 0
        if "hold_dy" in arm:
            arm["hold_dy"] = 0
        if had_prop or force_open:
            cur_hand = str(arm.get("hand") or "").strip().lower()
            if cur_hand in _WEAPON_GRIP_HANDS or force_open:
                arm["hand"] = "open"
        return had_prop

    had_prop = any(getattr(arm, a, None) is not None for a in ("hold", "weapon", "prop"))
    if hasattr(arm, "hold"):
        arm.hold = None
    if hasattr(arm, "weapon"):
        arm.weapon = None
    if hasattr(arm, "prop"):
        arm.prop = None
    if hasattr(arm, "hold_angle"):
        arm.hold_angle = 0
    if hasattr(arm, "hold_dx"):
        arm.hold_dx = 0
    if hasattr(arm, "hold_dy"):
        arm.hold_dy = 0
    if had_prop or force_open:
        if hasattr(arm, "hand"):
            cur_hand = str(getattr(arm, "hand", None) or "").strip().lower()
            if cur_hand in _WEAPON_GRIP_HANDS or force_open:
                arm.hand = "open"
    return had_prop


def hide_weapon_on_arms(arms: Optional[Sequence[Any]], hide_hand_weapon: Any) -> Optional[List[Any]]:
    """Cleanly remove/hide the weapon from the specified throwing hand(s) and switch to open follow-through.

    Supports:
      - 'right' / 'R' / 'r'
      - 'left' / 'L' / 'l'
      - 'primary' (prefers right weapon-bearing front arm, else left weapon-bearing front arm)
      - 'both' / 'all'
      - int arm index (e.g. 0, 1, 3, -1)
      - weapon name string (e.g. 'chakra', 'trishula', 'khadga', 'gada', 'vajra', 'sword')
      - list / tuple / set of any combination of the above
    """
    if arms is None:
        return None
    cloned = [_clone_arm(a) for a in arms]
    if not hide_hand_weapon or not cloned:
        return cloned

    specs = (
        list(hide_hand_weapon)
        if isinstance(hide_hand_weapon, (list, tuple, set))
        else [hide_hand_weapon]
    )
    p_l, p_r = _find_primary_indices(cloned)

    for sp in specs:
        if sp is None or sp is False:
            continue
        if isinstance(sp, bool) and sp is True:
            sp = "all"
        if isinstance(sp, int):
            idx = sp if sp >= 0 else len(cloned) + sp
            if 0 <= idx < len(cloned):
                _clear_one_arm_weapon(cloned[idx])
            continue
        s_val = str(sp).strip().lower()
        if not s_val:
            continue
        if s_val in ("all", "both"):
            for a in cloned:
                if a.hold is not None:
                    _clear_one_arm_weapon(a)
            continue
        if s_val in ("right", "r", "r_front", "right_front"):
            # Prefer front R arm holding a weapon; fallback to any R arm holding a weapon; else primary R
            target = next((a for a in cloned if a.sd > 0 and not a.back and a.hold is not None), None)
            if target is None:
                target = next((a for a in cloned if a.sd > 0 and a.hold is not None), None)
            if target is None and p_r is not None:
                target = cloned[p_r]
            if target is not None:
                _clear_one_arm_weapon(target)
            continue
        if s_val in ("left", "l", "l_front", "left_front"):
            target = next((a for a in cloned if a.sd < 0 and not a.back and a.hold is not None), None)
            if target is None:
                target = next((a for a in cloned if a.sd < 0 and a.hold is not None), None)
            if target is None and p_l is not None:
                target = cloned[p_l]
            if target is not None:
                _clear_one_arm_weapon(target)
            continue
        if s_val == "primary":
            target = next((a for a in cloned if a.sd > 0 and not a.back and a.hold is not None), None)
            if target is None:
                target = next((a for a in cloned if a.sd < 0 and not a.back and a.hold is not None), None)
            if target is None:
                target = next((a for a in cloned if a.hold is not None), None)
            if target is None and p_r is not None:
                target = cloned[p_r]
            if target is not None:
                _clear_one_arm_weapon(target)
            continue
        if s_val in ("all_right", "right_all"):
            for a in cloned:
                if a.sd > 0 and a.hold is not None:
                    _clear_one_arm_weapon(a)
            continue
        if s_val in ("all_left", "left_all"):
            for a in cloned:
                if a.sd < 0 and a.hold is not None:
                    _clear_one_arm_weapon(a)
            continue
        # Weapon name match (e.g. 'chakra', 'trishula', 'khadga', 'vajra')
        matched = False
        for a in cloned:
            if _weapon_matches(a.hold, s_val):
                _clear_one_arm_weapon(a)
                matched = True
        if not matched and s_val.lstrip("-").isdigit():
            idx = int(s_val)
            if idx < 0:
                idx = len(cloned) + idx
            if 0 <= idx < len(cloned):
                _clear_one_arm_weapon(cloned[idx])

    return cloned


def _normalize_hand_specs(hands: Any) -> Optional[List[Any]]:
    """Normalize `hands` argument into a list of specs, or None to mean all hands, or [] for no-op."""
    if hands is None:
        return None
    if isinstance(hands, bool):
        return None if hands else []
    if isinstance(hands, (str, int)):
        specs = [hands]
    elif isinstance(hands, (list, tuple, set)):
        specs = list(hands)
    else:
        try:
            specs = list(hands)
        except TypeError:
            specs = [hands]
    if not specs:
        return []
    for sp in specs:
        if isinstance(sp, bool) and sp is True:
            return None
        if isinstance(sp, str) and sp.strip().lower() in ("all", "both", "*"):
            return None
    return specs


def _arm_matches_hand_specs(arm: Any, specs: Optional[List[Any]], side_hint: Optional[int] = None) -> bool:
    """Return True if an individual arm (e.g. arm_l, arm_r, extra_arms item) matches `specs`."""
    if specs is None:
        return True
    sd = side_hint if side_hint is not None else _arm_side_sign(arm)
    is_back = bool(arm.get("back", False)) if isinstance(arm, dict) else bool(getattr(arm, "back", False))
    hold_val = _arm_hold_value(arm)
    for sp in specs:
        if sp is None or sp is False:
            continue
        if isinstance(sp, bool) and sp is True:
            return True
        if isinstance(sp, int):
            continue
        s_val = str(sp).strip().lower()
        if not s_val:
            continue
        if s_val in ("all", "both", "*"):
            return True
        if s_val in ("right", "r", "all_right", "right_all"):
            if sd > 0:
                return True
        elif s_val in ("left", "l", "all_left", "left_all"):
            if sd < 0:
                return True
        elif s_val in ("right_front", "r_front"):
            if sd > 0 and not is_back:
                return True
        elif s_val in ("left_front", "l_front"):
            if sd < 0 and not is_back:
                return True
        elif s_val in ("right_back", "r_back"):
            if sd > 0 and is_back:
                return True
        elif s_val in ("left_back", "l_back"):
            if sd < 0 and is_back:
                return True
        elif hold_val is not None and _weapon_matches(hold_val, s_val):
            return True
    return False


def _rebuild_figure_arm_layers_only(fig: Any) -> None:
    """Re-render ONLY arm/hand SVG layers on a built Figure, preserving crowns, halos, jewelry, garments, and pauldrons."""
    # Side/3/4 profile delegate rebuild
    if getattr(fig, "_profile_delegate", None) is not None and callable(getattr(fig, "_build_profile_delegate", None)):
        fig._build_profile_delegate()
        return

    layers = getattr(fig, "layers", None)
    render_arms = getattr(fig, "_arms", None)
    if not isinstance(layers, dict) or not callable(render_arms):
        return

    prev_arms_layer = list(layers.get("arms", []))
    layers["arms_back"] = []
    layers["arms"] = []
    layers["hands"] = []
    render_arms()
    # Preserve any post-build overlays appended to `arms` after Figure._build() (e.g. pauldrons, sleeves, front_fx)
    new_arms_count = len(layers.get("arms", []))
    if len(prev_arms_layer) > new_arms_count:
        layers["arms"].extend(prev_arms_layer[new_arms_count:])


def strip_hand_weapons_from_figure(
    fig: Any,
    hands: Optional[Sequence[str]] = None,
) -> Any:
    """Safely clear held weapon props from a Figure (or MultiHead/HaloMulti wrapper) without
    removing crowns, halos, jewelry, or garments.

    Clears held props from `arm_l`, `arm_r`, `extra_arms`, and `arms` (and unwraps `fig.main`
    when `fig` is a `MultiHead` / `HaloMulti` wrapper).

    Args:
        fig: A `Figure`, `MultiHead`, `HaloMulti`, or duck-typed figure instance.
        hands: Optional selector of which hand(s) to strip:
            - `None` (default) or `"all"` / `"both"`: strips all held hand weapons.
            - `("right",)` / `"right"` / `"R"`: strips only right-hand weapon(s), keeping left-hand props intact.
            - `("left",)` / `"left"` / `"L"`: strips only left-hand weapon(s), keeping right-hand props intact.
            - `("right_front",)` / `("left_front",)` / `("primary",)`: strips the targeted front hand.
            - weapon names (e.g. `("trishula",)` or `("khadga", "chakra")`) or integer arm indices.

    Returns:
        The modified `fig` instance for convenient chaining.
    """
    if fig is None:
        return None

    specs = _normalize_hand_specs(hands)
    if specs == []:
        return fig

    # Unwrap MultiHead / HaloMulti wrappers cleanly while returning the outer wrapper
    main_fig = getattr(fig, "main", None)
    if main_fig is not None and main_fig is not fig:
        strip_hand_weapons_from_figure(main_fig, hands=hands)

    # 1. Clear fig.arm_l (left arm attribute if present)
    arm_l = getattr(fig, "arm_l", None)
    if arm_l is not None and _arm_matches_hand_specs(arm_l, specs, side_hint=-1):
        _clear_one_arm_weapon(arm_l)

    # 2. Clear fig.arm_r (right arm attribute if present)
    arm_r = getattr(fig, "arm_r", None)
    if arm_r is not None and _arm_matches_hand_specs(arm_r, specs, side_hint=1):
        _clear_one_arm_weapon(arm_r)

    # 3. Clear fig.extra_arms (list/tuple/dict of extra arms if present)
    extra_arms = getattr(fig, "extra_arms", None)
    if isinstance(extra_arms, dict):
        for k, a in extra_arms.items():
            if a is None:
                continue
            parsed = _parse_arm_key(k)
            sh = parsed[0] if parsed is not None else None
            if _arm_matches_hand_specs(a, specs, side_hint=sh):
                _clear_one_arm_weapon(a)
    elif isinstance(extra_arms, (list, tuple)):
        for idx, a in enumerate(extra_arms):
            if a is None:
                continue
            if specs is None or _arm_matches_hand_specs(a, specs):
                _clear_one_arm_weapon(a)
            elif any(
                (isinstance(sp, int) and (sp == idx or sp + len(extra_arms) == idx))
                for sp in specs
            ):
                _clear_one_arm_weapon(a)

    # 4. Clear fig.arms (standard crayon_human.Figure arm list: 2, 4, 8, 10+ arms)
    arms_list = getattr(fig, "arms", None)
    if isinstance(arms_list, (list, tuple)) and len(arms_list) > 0:
        if specs is None:
            for a in arms_list:
                _clear_one_arm_weapon(a)
        else:
            p_l, p_r = _find_primary_indices(arms_list)
            for sp in specs:
                if sp is None or sp is False:
                    continue
                if isinstance(sp, bool) and sp is True:
                    for a in arms_list:
                        _clear_one_arm_weapon(a)
                    continue
                if isinstance(sp, int):
                    idx = sp if sp >= 0 else len(arms_list) + sp
                    if 0 <= idx < len(arms_list):
                        _clear_one_arm_weapon(arms_list[idx])
                    continue
                s_val = str(sp).strip().lower()
                if not s_val:
                    continue
                if s_val in ("all", "both", "*"):
                    for a in arms_list:
                        _clear_one_arm_weapon(a)
                elif s_val in ("right", "r", "all_right", "right_all"):
                    for a in arms_list:
                        if _arm_side_sign(a) > 0:
                            _clear_one_arm_weapon(a)
                elif s_val in ("left", "l", "all_left", "left_all"):
                    for a in arms_list:
                        if _arm_side_sign(a) < 0:
                            _clear_one_arm_weapon(a)
                elif s_val in ("right_front", "r_front"):
                    target = next(
                        (a for a in arms_list if _arm_side_sign(a) > 0 and not getattr(a, "back", False) and _arm_hold_value(a) is not None),
                        None,
                    )
                    if target is None and p_r is not None:
                        target = arms_list[p_r]
                    if target is not None:
                        _clear_one_arm_weapon(target)
                elif s_val in ("left_front", "l_front"):
                    target = next(
                        (a for a in arms_list if _arm_side_sign(a) < 0 and not getattr(a, "back", False) and _arm_hold_value(a) is not None),
                        None,
                    )
                    if target is None and p_l is not None:
                        target = arms_list[p_l]
                    if target is not None:
                        _clear_one_arm_weapon(target)
                elif s_val == "primary":
                    target = next(
                        (a for a in arms_list if _arm_side_sign(a) > 0 and not getattr(a, "back", False) and _arm_hold_value(a) is not None),
                        None,
                    )
                    if target is None:
                        target = next(
                            (a for a in arms_list if _arm_side_sign(a) < 0 and not getattr(a, "back", False) and _arm_hold_value(a) is not None),
                            None,
                        )
                    if target is None:
                        target = next((a for a in arms_list if _arm_hold_value(a) is not None), None)
                    if target is None and p_r is not None:
                        target = arms_list[p_r]
                    if target is not None:
                        _clear_one_arm_weapon(target)
                else:
                    matched = False
                    for a in arms_list:
                        if _weapon_matches(_arm_hold_value(a), s_val):
                            _clear_one_arm_weapon(a)
                            matched = True
                    if not matched and s_val.lstrip("-").isdigit():
                        idx = int(s_val)
                        if idx < 0:
                            idx = len(arms_list) + idx
                        if 0 <= idx < len(arms_list):
                            _clear_one_arm_weapon(arms_list[idx])

        # Re-render ONLY arm/hand layers on already-built Figure so crowns/halos/jewelry/garments remain untouched
        _rebuild_figure_arm_layers_only(fig)

    if hasattr(fig, "hide_hand_weapon"):
        fig.hide_hand_weapon = True if specs is None else hands

    return fig


# ---------------------------------------------------------------------------
# Main universal hook: apply_pose_dict_to_figure_kwargs
# ---------------------------------------------------------------------------

def apply_pose_dict_to_figure_kwargs(
    fig_kwargs: Dict[str, Any],
    pose_dict: Optional[Dict[str, Any]] = None,
    front_pose: Optional[str] = None,
    front_pose_phase: float = 0.5,
    arm_swings: Any = None,
    hide_hand_weapon: Any = None,
    blink: Optional[float] = None,
    viseme: Optional[str] = None,
    view: str = "front",
    facing: int = 1,
    unarmed: bool = False,
) -> Dict[str, Any]:
    """Merge ANY pose dictionary into Figure kwargs cleanly without losing canon props/weapons.

    Accepts pose dicts from `front_pose_engine`, `human_actions`, `projectile_engine`,
    `multi_arm_combat`, `face_motion`, or manual dicts, retargets 2/4/8/10+ arms while
    preserving held weapons, hides thrown weapons cleanly when `hide_hand_weapon` is set,
    and resolves `blink`, `viseme`, `face_profile`, and `body_type`.
    """
    out: Dict[str, Any] = dict(fig_kwargs) if isinstance(fig_kwargs, dict) else {}
    pd: Dict[str, Any] = pose_dict if isinstance(pose_dict, dict) else {}

    # Normalize view / facing (preserving all 5 views: front, three_quarter, side, high_angle_40, birdseye_60)
    raw_view_choice = pd.get("view") if pd.get("view") is not None else (out.get("view") or view)
    eff_view = _norm_view(raw_view_choice)
    eff_facing = out.get("facing", pd.get("facing", facing))
    eff_facing = 1 if (eff_facing is None or _safe_float(eff_facing, 1.0) >= 0) else -1
    out["view"] = eff_view
    out["facing"] = eff_facing
    if eff_view in VIEW_PITCH_DEGREES and out.get("camera_pitch_deg") is None and pd.get("camera_pitch_deg") is None:
        out["camera_pitch_deg"] = VIEW_PITCH_DEGREES[eff_view]

    # Build combined pose layer: front_pose (lower priority) <- pose_dict (higher priority)
    combined_pose: Dict[str, Any] = {}
    eff_front_pose = front_pose if front_pose is not None else pd.get("front_pose")
    eff_front_phase = (
        front_pose_phase
        if front_pose is not None
        else pd.get("front_pose_phase", front_pose_phase)
    )
    eff_front_phase = _safe_phase(eff_front_phase, 0.5)
    if eff_front_pose is not None:
        canon_fp = str(normalize_pose(str(eff_front_pose)))
        if canon_fp in _BUILTIN_ERGONOMIC_POSES:
            combined_pose.update(_synthesize_builtin_pose(canon_fp, eff_front_phase))
        else:
            try:
                import front_pose_engine as _fpe
                combined_pose.update(_fpe.front_pose_params(canon_fp, eff_front_phase))
            except Exception:
                combined_pose.update(_synthesize_builtin_pose("stand", eff_front_phase))
    if isinstance(pose_dict, dict):
        combined_pose.update(pose_dict)
    if any(k in combined_pose for k in ("l_leg", "r_leg", "l_hip", "r_hip")):
        lg = dict(combined_pose.get("legs") or {})
        l_hp = combined_pose.get("l_hip", combined_pose.get("l_leg"))
        r_hp = combined_pose.get("r_hip", combined_pose.get("r_leg"))
        if l_hp is not None:
            _l_val = _safe_float(l_hp, 0.0, lo=-110.0, hi=110.0)
            lg["L"] = dict(lg.get("L") or {}, thigh=_l_val, shin=-0.35 * _l_val)
        if r_hp is not None:
            _r_val = _safe_float(r_hp, 0.0, lo=-110.0, hi=110.0)
            lg["R"] = dict(lg.get("R") or {}, thigh=_r_val, shin=-0.35 * _r_val)
        combined_pose["legs"] = lg

    # Alias normalization from human_actions / projectile_engine / face_motion
    if "tilt" not in combined_pose and "lean" in combined_pose and combined_pose["lean"] is not None:
        combined_pose["tilt"] = combined_pose["lean"]
    if "mouth_open" not in combined_pose and "openness" in combined_pose and combined_pose["openness"] is not None:
        combined_pose["mouth_open"] = combined_pose["openness"]
    if "mouth_width" not in combined_pose and "width" in combined_pose and combined_pose["width"] is not None:
        combined_pose["mouth_width"] = combined_pose["width"]
    if "mouth" not in combined_pose and "shape" in combined_pose and combined_pose["shape"] is not None:
        combined_pose["mouth"] = combined_pose["shape"]

    # Normalize eye_pop delta (e.g. projectile_engine passes 0.25 meaning +25% pop -> 1.25)
    if "eye_pop" in combined_pose and combined_pose["eye_pop"] is not None:
        ep = _safe_float(combined_pose["eye_pop"], 1.0, lo=0.0, hi=2.0)
        if 0.0 < ep < 0.5:
            combined_pose["eye_pop"] = round(1.0 + ep, 3)
        else:
            combined_pose["eye_pop"] = ep

    # 1. Merge legs
    pose_legs = combined_pose.get("legs")
    pose_leg_ov = combined_pose.get("leg_overrides")
    if pose_legs is not None or pose_leg_ov is not None:
        merged_legs = _merge_legs(out.get("legs"), pose_legs)
        if pose_leg_ov is not None:
            merged_legs = _merge_legs(merged_legs, pose_leg_ov)
        out["legs"] = merged_legs

    # 2. Merge scalar pose keys from combined_pose
    for k in _POSE_SCALAR_KEYS:
        if k in combined_pose and combined_pose[k] is not None:
            out[k] = combined_pose[k]

    # 2b. Normalize emotion/expression alias if present
    if "emotion" in combined_pose and combined_pose["emotion"] is not None and not out.get("expression"):
        out["expression"] = str(normalize_emotion(combined_pose["emotion"]))
    elif out.get("expression") is not None:
        out["expression"] = str(normalize_emotion(out["expression"]))

    # 2c. Sanitize numeric scalars against NaN/Inf
    for _sk, _lo, _hi in (
        ("tilt", -30.0, 30.0),
        ("head_tilt", -35.0, 35.0),
        ("head_nod_dy", -40.0, 40.0),
        ("brow_dy", -25.0, 25.0),
        ("mouth_open", 0.0, 1.0),
        ("mouth_width", 0.5, 1.6),
        ("lid", 0.0, 1.0),
        ("hair_sway", -40.0, 40.0),
        ("cloth_sway", -40.0, 40.0),
        ("pallu_sway", -40.0, 40.0),
        ("neck_sway", -30.0, 30.0),
        ("jewel_sway", -30.0, 30.0),
        ("braid_sway", -40.0, 40.0),
        ("build", 0.65, 1.55),
        ("shoulder_scale", 0.72, 1.38),
        ("waist_scale", 0.72, 1.38),
        ("limb_thickness", 0.75, 1.35),
        ("camera_pitch_deg", 0.0, 88.0),
    ):
        if out.get(_sk) is not None:
            _def = 1.0 if _sk in ("mouth_width", "build", "shoulder_scale", "waist_scale", "limb_thickness") else 0.0
            out[_sk] = _safe_float(out[_sk], default=_def, lo=_lo, hi=_hi)

    # 3. Apply explicit blink / viseme overrides (highest priority)
    if blink is not None:
        out["blink"] = _safe_float(blink, 0.0, lo=0.0, hi=1.0)
    elif out.get("blink") is not None:
        out["blink"] = _safe_float(out["blink"], 0.0, lo=0.0, hi=1.0)

    eff_viseme = viseme if viseme is not None else out.get("viseme")
    if eff_viseme is not None:
        v_key = str(eff_viseme).strip().lower()
        if v_key in ("", "rest", "none", "null", "silent"):
            # Preserve native expression mouth & mouth_open untouched (snarl, fierce, serene, grief, etc.)
            out.pop("viseme", None)
        else:
            v_map = resolve_viseme(eff_viseme)
            if v_map:
                out["viseme"] = v_key
                # Preserve continuous lip-sync mouth_open > 0.0 when already provided
                existing_open = out.get("mouth_open")
                has_continuous_open = False
                if existing_open is not None:
                    try:
                        has_continuous_open = float(existing_open) > 0.0
                    except (TypeError, ValueError):
                        has_continuous_open = False
                if not has_continuous_open and (viseme is not None or existing_open is None):
                    out["mouth_open"] = v_map["mouth_open"]
                if viseme is not None or out.get("mouth") in (None, "smile"):
                    out["mouth"] = v_map["mouth"]
                if viseme is not None or out.get("mouth_width") in (None, 1.0):
                    out["mouth_width"] = v_map["mouth_width"]

    # 4. Apply face_profile and body_type if present
    if out.get("face_profile") is not None:
        fp_map = resolve_face_profile(out["face_profile"])
        if "face" in fp_map and out.get("face", "oval") == "oval":
            out["face"] = fp_map["face"]
        if "nose_style" in fp_map and out.get("nose_style", "classic") == "classic":
            out["nose_style"] = fp_map["nose_style"]
        if "eye_style" in fp_map and out.get("eye_style", "almond") == "almond":
            out["eye_style"] = fp_map["eye_style"]

    if out.get("body_type") is not None:
        bt_map = resolve_body_type(out["body_type"])
        if "build" in bt_map:
            out["build"] = bt_map["build"]
        elif "build_mult" in bt_map:
            out["build"] = float(out.get("build", 1.0)) * bt_map["build_mult"]
        if "muscle" in bt_map and float(out.get("muscle", 0.0) or 0.0) == 0.0:
            out["muscle"] = bt_map["muscle"]

    # 5. Retarget arms (preserving held props/weapons on 2, 4, 8, or 10+ arms)
    pose_arms = combined_pose.get("arms")
    pose_arm_angles = combined_pose.get("arm_angles")
    pose_arm_pose = combined_pose.get("arm_pose")
    pose_arm_ov = combined_pose.get("arm_overrides")
    eff_arm_swings = arm_swings if arm_swings is not None else combined_pose.get("arm_swings")
    preserve_weapons = bool(combined_pose.get("keep_weapons", True))

    need_arms = any(
        x is not None
        for x in (pose_arms, pose_arm_angles, pose_arm_pose, pose_arm_ov, eff_arm_swings)
    )
    if need_arms:
        build_val = float(out.get("build", 1.0) or 1.0)
        sw_est = (126.0 if out.get("gender") == "female" else 148.0) * build_val
        out["arms"] = retarget_arms(
            base_arms=out.get("arms"),
            pose_arms=pose_arms,
            arm_angles=pose_arm_angles,
            arm_pose=pose_arm_pose,
            arm_overrides=pose_arm_ov,
            arm_swings=eff_arm_swings,
            sw=sw_est,
            preserve_weapons=preserve_weapons,
        )

    # 6. Hide weapon on hand(s) if requested (explicit arg, unarmed alias, OR pose_dict flag)
    eff_unarmed = bool(unarmed) or bool(out.pop("unarmed", False)) or bool(combined_pose.get("unarmed"))
    eff_hide = hide_hand_weapon
    if eff_hide is None:
        eff_hide = combined_pose.get("hide_hand_weapon")
    if eff_unarmed and (eff_hide is None or eff_hide is False):
        eff_hide = True
    if eff_hide is None and combined_pose.get("weapon_in_hand") is False:
        eff_hide = combined_pose.get("throw_side", "primary")
    if eff_hide is not None and eff_hide is not False:
        out["hide_hand_weapon"] = eff_hide
        if out.get("arms") is not None:
            out["arms"] = hide_weapon_on_arms(out["arms"], eff_hide)

    # 7. Strip non-Figure metadata keys so Figure(**out) never raises TypeError
    cleaned = {k: v for k, v in out.items() if k in _FIGURE_VALID_KWARGS}
    # Avoid double-applying front_pose inside Figure.__init__ if we already resolved it
    if eff_front_pose is not None:
        cleaned.pop("front_pose", None)
    if isinstance(combined_pose, dict) and isinstance(cleaned.get("arms"), list) and cleaned["arms"]:
        l_sh = combined_pose.get("l_shoulder", combined_pose.get("l_arm"))
        l_el = combined_pose.get("l_elbow")
        r_sh = combined_pose.get("r_shoulder", combined_pose.get("r_arm"))
        r_el = combined_pose.get("r_elbow")
        if any(v is not None for v in (l_sh, l_el, r_sh, r_el)):
            import copy as _cp
            new_arms, l_done, r_done = [], False, False
            for a in cleaned["arms"]:
                if hasattr(a, "sd") and hasattr(a, "upper"):
                    a2 = _cp.copy(a)
                    if a2.sd < 0 and not l_done and not getattr(a2, "back", False):
                        if l_sh is not None: a2.upper = float(l_sh)
                        if l_el is not None: a2.fore = float(l_el)
                        l_done = True
                    elif a2.sd > 0 and not r_done and not getattr(a2, "back", False):
                        if r_sh is not None: a2.upper = float(r_sh)
                        if r_el is not None: a2.fore = float(r_el)
                        r_done = True
                    new_arms.append(a2)
                else:
                    new_arms.append(a)
            cleaned["arms"] = new_arms
    return cleaned


# ---------------------------------------------------------------------------
# Universal Canon Builder Wrapper: build_canon_with_pose
# ---------------------------------------------------------------------------

def _resolve_builder_by_name(name: str) -> Callable[..., Any]:
    """Optional convenience: resolve string canon builder name like 'chandika', 'shiva', 'Figure'."""
    key = name.strip().lower()
    if key in ("figure", "human", "crayon_human"):
        import crayon_human as _ch
        return _ch.Figure
    lookup = [
        ("myth_devi",    ("chandika", "durga", "kali", "lakshmi", "saraswati", "parvati")),
        ("myth_gods",    ("shiva", "vishnu", "brahma", "rama", "hanuman", "krishna", "ganesha", "narada", "kartikeya")),
        ("myth_indra",   ("indra",)),
        ("myth_asura",   ("mahisha", "shumbha", "nishumbha", "asura", "asura_warrior")),
        ("myth_cast",    ("ravana", "bali", "vamana")),
        ("myth_kubera",  ("kubera",)),
        ("myth_shakti",  ("durga", "kali", "chandika", "brahmani", "maheshwari", "kaumari", "vaishnavi", "varahi", "indrani", "chamunda")),
        ("myth_deva",    ("deva",)),
    ]
    for modname, names in lookup:
        if key in names:
            mod = __import__(modname)
            if hasattr(mod, key):
                return getattr(mod, key)
    raise ValueError(f"Unknown canon builder name {name!r}")


def build_canon_with_pose(
    builder_fn: Union[Callable[..., Any], str],
    pose_dict: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Any:
    """Build ANY canon character (chandika, shiva, vishnu, indra, durga, kali, mahisha,
    rama, hanuman, brahma, ravana, kubera, etc.) OR plain `Figure` with a unified pose_dict.

    Automatically handles:
      - `em` vs `expression` parameter conventions across canon builders
      - `hide_hand_weapon`, `blink`, `viseme`, `arm_swings`, `front_pose`, `front_pose_phase`
      - Multi-arm (2, 4, 8, 10+) weapon-preserving retargeting
      - MultiHead / HaloMulti wrappers (brahma, ravana)
      - Plain `Figure` (supplying default `uid='fig'` if omitted)
    """
    if isinstance(builder_fn, str):
        builder_fn = _resolve_builder_by_name(builder_fn)

    import crayon_human as _ch

    call_kw = dict(kwargs)
    eff_unarmed = bool(call_kw.pop("unarmed", False)) or bool(
        isinstance(pose_dict, dict) and pose_dict.get("unarmed")
    )
    if eff_unarmed and not call_kw.get("hide_hand_weapon"):
        call_kw["hide_hand_weapon"] = True
    if pose_dict is not None:
        call_kw["pose_dict"] = pose_dict

    # Plain Figure convenience: supply uid if omitted
    if builder_fn is _ch.Figure:
        if "uid" not in call_kw:
            call_kw["uid"] = "fig"
        res = _ch.Figure(**call_kw)
        if eff_unarmed or call_kw.get("hide_hand_weapon"):
            eff_h = call_kw.get("hide_hand_weapon")
            strip_hand_weapons_from_figure(res, hands=None if eff_h is True else eff_h)
        return res

    sig = inspect.signature(builder_fn)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    # If builder uses `em` (most myth_* builders) and pose_dict has `expression`, align `em`
    # when caller didn't explicitly pass `em` so there is no conflict with Figure(expression=...)
    if "em" in params and "em" not in call_kw and isinstance(pose_dict, dict):
        if pose_dict.get("expression"):
            call_kw["em"] = pose_dict["expression"]

    # Avoid passing `expression` inside **o if builder explicitly passes `expression=...` to Figure
    if "em" in params and "expression" in call_kw:
        expr_val = call_kw.pop("expression")
        if "em" not in call_kw:
            call_kw["em"] = expr_val

    if has_varkw:
        res = builder_fn(**call_kw)
    else:
        accepted = {k: v for k, v in call_kw.items() if k in params}
        res = builder_fn(**accepted)
        # Fallback post-application if rigid builder could not accept pose_dict
        if pose_dict is not None or any(
            k in call_kw for k in ("hide_hand_weapon", "blink", "viseme", "arm_swings")
        ):
            target = getattr(res, "main", res)
            if isinstance(target, _ch.Figure):
                _repose_figure_inplace(
                    target,
                    pose_dict=pose_dict,
                    hide_hand_weapon=call_kw.get("hide_hand_weapon"),
                    unarmed=eff_unarmed,
                    blink=call_kw.get("blink"),
                    viseme=call_kw.get("viseme"),
                    arm_swings=call_kw.get("arm_swings"),
                )
    eff_hide_post = call_kw.get("hide_hand_weapon")
    if eff_hide_post is None and isinstance(pose_dict, dict):
        eff_hide_post = pose_dict.get("hide_hand_weapon")
    if eff_unarmed and not eff_hide_post:
        eff_hide_post = True
    if eff_hide_post:
        strip_hand_weapons_from_figure(res, hands=None if eff_hide_post is True else eff_hide_post)
    return res


def _repose_figure_inplace(
    fig: Any,
    pose_dict: Optional[Dict[str, Any]] = None,
    hide_hand_weapon: Any = None,
    blink: Optional[float] = None,
    viseme: Optional[str] = None,
    arm_swings: Any = None,
    unarmed: bool = False,
    front_pose: Optional[str] = None,
    front_pose_phase: float = 0.5,
    view: Optional[str] = None,
    facing: Optional[int] = None,
    proportion_harmony: bool = False,
    pose_mode: Optional[str] = None,
) -> Any:
    """Re-pose a built Figure cleanly across all 5 views with NaN/Inf safety & proportion harmony."""
    eff_view_in = view if view is not None else getattr(fig, "_raw_view", getattr(fig, "view", "front"))
    eff_facing_in = getattr(fig, "facing", 1) if facing is None else facing
    base_kw = {
        "arms": fig.arms,
        "legs": fig.legs,
        "pose": fig.pose,
        "stance": fig.stance,
        "tilt": fig.tilt,
        "head_tilt": fig.head_tilt,
        "head_nod_dy": fig.head_nod_dy,
        "expression": fig.expression,
        "mouth": fig.mouth,
        "mouth_open": fig.mouth_open,
        "mouth_width": fig.mouth_width,
        "blink": fig.blink,
        "lid": fig.lid,
        "brow_dy": fig.brow_dy,
        "gaze": fig.gaze,
        "hair_sway": fig.hair_sway,
        "cloth_sway": fig.cloth_sway,
        "pallu_sway": fig.pallu_sway,
        "neck_sway": fig.neck_sway,
        "jewel_sway": fig.jewel_sway,
        "view": eff_view_in,
        "facing": eff_facing_in,
        "gender": fig.gender,
        "build": _safe_scale(getattr(fig, "_init_build", 1.0), 1.0),
        "muscle": _safe_float(getattr(fig, "mu", 0.0), 0.0, lo=-1.0, hi=1.5),
        "shoulder_scale": _safe_scale(getattr(fig, "shoulder_scale", 1.0), 1.0),
        "waist_scale": _safe_scale(getattr(fig, "waist_scale", 1.0), 1.0),
        "limb_thickness": _safe_scale(getattr(fig, "limb_thickness", 1.0), 1.0),
    }
    merged = apply_pose_dict_to_figure_kwargs(
        base_kw,
        pose_dict=pose_dict,
        front_pose=front_pose,
        front_pose_phase=_safe_phase(front_pose_phase, 0.5),
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        unarmed=unarmed,
        blink=blink,
        viseme=viseme,
        view=eff_view_in,
        facing=eff_facing_in,
    )
    new_view = normalize_view(merged.get("view", eff_view_in))
    fig.pose = merged.get("pose", fig.pose)
    fig.stance = merged.get("stance", fig.stance)
    fig.view = new_view
    if hasattr(fig, "_raw_view"):
        fig._raw_view = new_view
    if new_view in VIEW_PITCH_DEGREES:
        fig.camera_pitch_deg = _safe_float(
            merged.get("camera_pitch_deg"), VIEW_PITCH_DEGREES[new_view], lo=25.0, hi=85.0
        )
        if hasattr(fig, "_profile_delegate"):
            fig._profile_delegate = None
    else:
        if hasattr(fig, "camera_pitch_deg"):
            fig.camera_pitch_deg = None
        if new_view == "front" and hasattr(fig, "_profile_delegate"):
            fig._profile_delegate = None
    fig.facing = 1 if _safe_float(merged.get("facing", eff_facing_in), 1.0) >= 0 else -1

    # Smooth Torso/Shoulder/Hip Proportion Harmony
    if proportion_harmony:
        eff_mode = pose_mode or _infer_pose_mode(front_pose, fig.pose, new_view)
        harm = compute_proportion_harmony(
            view=new_view,
            pose_mode=eff_mode,
            base_build=merged.get("build", getattr(fig, "_init_build", 1.0)),
            shoulder_scale=merged.get("shoulder_scale", getattr(fig, "shoulder_scale", 1.0)),
            waist_scale=merged.get("waist_scale", getattr(fig, "waist_scale", 1.0)),
            limb_thickness=merged.get("limb_thickness", getattr(fig, "limb_thickness", 1.0)),
            tilt=merged.get("tilt", fig.tilt),
        )
        merged["build"] = harm["build"]
        merged["shoulder_scale"] = harm["shoulder_scale"]
        merged["waist_scale"] = harm["waist_scale"]
        merged["limb_thickness"] = harm["limb_thickness"]
        merged["tilt"] = harm["tilt"]

    if "build" in merged and merged["build"] is not None:
        b_val = _safe_scale(merged["build"], 1.0)
        fig._init_build = b_val
        base_sw = 126.0 if getattr(fig, "gender", "male") == "female" else 148.0
        base_ww = 104.0 if getattr(fig, "gender", "male") == "female" else 120.0
        sh_sc = _safe_scale(merged.get("shoulder_scale", getattr(fig, "shoulder_scale", 1.0)), 1.0)
        wa_sc = _safe_scale(merged.get("waist_scale", getattr(fig, "waist_scale", 1.0)), 1.0)
        if hasattr(fig, "shoulder_scale"):
            fig.shoulder_scale = sh_sc
        if hasattr(fig, "waist_scale"):
            fig.waist_scale = wa_sc
        if hasattr(fig, "limb_thickness"):
            fig.limb_thickness = _safe_scale(merged.get("limb_thickness", getattr(fig, "limb_thickness", 1.0)), 1.0)
        if hasattr(fig, "sw"):
            fig.sw = round(base_sw * b_val * sh_sc, 2)
        if hasattr(fig, "ww"):
            fig.ww = round(base_ww * b_val * wa_sc, 2)
    if "muscle" in merged and merged["muscle"] is not None and hasattr(fig, "mu"):
        fig.mu = _safe_float(merged["muscle"], 0.0, lo=-1.0, hi=1.5)

    fig.arms = merged.get("arms", fig.arms)
    fig.legs = merged.get("legs", fig.legs)
    fig.tilt = _safe_float(merged.get("tilt", fig.tilt), 0.0, lo=-30.0, hi=30.0)
    fig.head_tilt = _safe_float(merged.get("head_tilt", fig.head_tilt), 0.0, lo=-35.0, hi=35.0)
    fig.head_nod_dy = _safe_float(merged.get("head_nod_dy", fig.head_nod_dy), 0.0, lo=-40.0, hi=40.0)
    fig.expression = merged.get("expression", fig.expression)
    fig.mouth = merged.get("mouth", fig.mouth)
    fig.mouth_open = merged.get("mouth_open", fig.mouth_open)
    fig.mouth_width = _safe_float(merged.get("mouth_width", fig.mouth_width), 1.0, lo=0.5, hi=1.6)
    fig.blink = _safe_float(merged.get("blink", fig.blink), 0.0, lo=0.0, hi=1.0)
    fig.lid = _safe_float(merged.get("lid", fig.lid), 0.0, lo=0.0, hi=1.0)
    fig.brow_dy = _safe_float(merged.get("brow_dy", fig.brow_dy), 0.0, lo=-25.0, hi=25.0)
    if merged.get("gaze", fig.gaze) is not None:
        fig.gaze = tuple(merged.get("gaze", fig.gaze))
    fig.hair_sway = _safe_float(merged.get("hair_sway", fig.hair_sway), 0.0, lo=-40.0, hi=40.0)
    fig.cloth_sway = _safe_float(merged.get("cloth_sway", fig.cloth_sway), 0.0, lo=-40.0, hi=40.0)
    fig.pallu_sway = _safe_float(merged.get("pallu_sway", fig.pallu_sway), 0.0, lo=-40.0, hi=40.0)
    fig.neck_sway = _safe_float(merged.get("neck_sway", fig.neck_sway), 0.0, lo=-30.0, hi=30.0)
    fig.jewel_sway = _safe_float(merged.get("jewel_sway", fig.jewel_sway), 0.0, lo=-30.0, hi=30.0)
    fig.layers = {k: [] for k in fig.layers}
    fig.defs = []
    fig._build()
    return fig


def apply_canon_pose_hook(
    fig: Any,
    pose_dict: Optional[Dict[str, Any]] = None,
    front_pose: Optional[str] = None,
    front_pose_phase: float = 0.5,
    arm_swings: Any = None,
    hide_hand_weapon: Any = None,
    unarmed: bool = False,
    blink: Optional[float] = None,
    viseme: Optional[str] = None,
    view: Optional[str] = None,
    facing: Optional[int] = None,
    **kwargs: Any,
) -> Any:
    """Universal canon pose hook supporting Figure instances, MultiHead/HaloMulti wrappers,
    kwargs dicts, and canon builder functions/names.

    - Supports `unarmed=True` as a first-class alias for `hide_hand_weapon=True`
      (both as an explicit keyword argument and inside `pose_dict`).
    - Automatically calls `strip_hand_weapons_from_figure(fig)` whenever
      `hide_hand_weapon=True` (or any weapon/hand selector) or `unarmed=True` is requested,
      without stripping crowns, halos, jewelry, or garments.
    """
    eff_unarmed = bool(unarmed) or bool(isinstance(pose_dict, dict) and pose_dict.get("unarmed"))
    eff_hide = hide_hand_weapon
    if eff_hide is None and isinstance(pose_dict, dict):
        eff_hide = pose_dict.get("hide_hand_weapon")
    if eff_unarmed and (eff_hide is None or eff_hide is False):
        eff_hide = True

    # Case 1: fig is a Figure kwargs dict
    if isinstance(fig, dict):
        return apply_pose_dict_to_figure_kwargs(
            fig,
            pose_dict=pose_dict,
            front_pose=front_pose,
            front_pose_phase=front_pose_phase,
            arm_swings=arm_swings,
            hide_hand_weapon=eff_hide,
            unarmed=eff_unarmed,
            blink=blink,
            viseme=viseme,
            view=view or "front",
            facing=1 if facing is None else facing,
        )

    # Case 2: fig is a canon builder function or canon character name string
    if callable(fig) or isinstance(fig, str):
        build_kw = dict(kwargs)
        if front_pose is not None:
            build_kw["front_pose"] = front_pose
            build_kw["front_pose_phase"] = front_pose_phase
        if arm_swings is not None:
            build_kw["arm_swings"] = arm_swings
        if eff_hide is not None:
            build_kw["hide_hand_weapon"] = eff_hide
        if eff_unarmed:
            build_kw["unarmed"] = True
        if blink is not None:
            build_kw["blink"] = blink
        if viseme is not None:
            build_kw["viseme"] = viseme
        if view is not None:
            build_kw["view"] = view
        if facing is not None:
            build_kw["facing"] = facing
        res = build_canon_with_pose(fig, pose_dict=pose_dict, **build_kw)
        if eff_hide:
            strip_hand_weapons_from_figure(res, hands=None if eff_hide is True else eff_hide)
        return res

    # Case 3: fig is a Figure, MultiHead, HaloMulti, or duck-typed figure instance
    target = getattr(fig, "main", fig)
    _non_weapon_pose_keys = (
        {k: v for k, v in pose_dict.items() if k not in ("unarmed", "hide_hand_weapon")}
        if isinstance(pose_dict, dict)
        else {}
    )
    has_pose_changes = bool(
        _non_weapon_pose_keys
        or front_pose is not None
        or arm_swings is not None
        or blink is not None
        or viseme is not None
        or view is not None
        or facing is not None
    )

    if has_pose_changes and hasattr(target, "arms") and hasattr(target, "_build"):
        # Check if only arm angles/swings changed vs full body/face repose
        _arm_only_keys = {"arms", "arm_angles", "arm_pose", "arm_overrides", "arm_swings",
                          "l_shoulder", "l_arm", "l_elbow", "r_shoulder", "r_arm", "r_elbow"}
        only_arms_changed = (
            front_pose is None
            and blink is None
            and viseme is None
            and view is None
            and facing is None
            and set(_non_weapon_pose_keys.keys()).issubset(_arm_only_keys)
        )
        if only_arms_changed:
            merged_kw = apply_pose_dict_to_figure_kwargs(
                {
                    "arms": target.arms,
                    "gender": getattr(target, "gender", "male"),
                    "view": view or getattr(target, "view", "front"),
                    "facing": getattr(target, "facing", 1) if facing is None else facing,
                },
                pose_dict=_non_weapon_pose_keys or None,
                arm_swings=arm_swings,
                hide_hand_weapon=eff_hide,
                unarmed=eff_unarmed,
                view=view or getattr(target, "view", "front"),
                facing=getattr(target, "facing", 1) if facing is None else facing,
            )
            if "arms" in merged_kw and merged_kw["arms"] is not None:
                target.arms = merged_kw["arms"]
            _rebuild_figure_arm_layers_only(target)
        else:
            # Preserve post-build decorative layers (e.g. halos in back, crowns in headwear, front garlands)
            prev_layers = {k: list(v) for k, v in getattr(target, "layers", {}).items()}
            _repose_figure_inplace(
                target,
                pose_dict=_non_weapon_pose_keys or None,
                hide_hand_weapon=eff_hide,
                unarmed=eff_unarmed,
                blink=blink,
                viseme=viseme,
                arm_swings=arm_swings,
                front_pose=front_pose,
                front_pose_phase=_safe_phase(front_pose_phase, 0.5),
                view=view,
                facing=facing,
                proportion_harmony=bool(kwargs.get("proportion_harmony", False)),
                pose_mode=kwargs.get("pose_mode"),
            )
            # Re-attach any extra decorative items added after Figure.__init__ (halos/crowns/garlands)
            cur_layers = getattr(target, "layers", {})
            for lk in ("back", "headwear", "front", "torso_fx", "head_fx"):
                if lk in prev_layers and lk in cur_layers and len(prev_layers[lk]) > len(cur_layers[lk]):
                    cur_layers[lk].extend(prev_layers[lk][len(cur_layers[lk]):])

    if eff_hide:
        strip_hand_weapons_from_figure(fig, hands=None if eff_hide is True else eff_hide)

    return fig




# ---------------------------------------------------------------------------
# Track 4 (v97.0.0): One-Line Ergonomic Facade & Structured USAGE_NOTES
# ---------------------------------------------------------------------------

def apply_canon_pose(
    fig: Any,
    pose: Union[str, Dict[str, Any]] = "heroic",
    phase: float = 0.5,
    view: Optional[str] = None,
    *,
    emotion: Optional[str] = None,
    body_type: Optional[str] = None,
    facing: Optional[int] = None,
    unarmed: bool = False,
    hide_hand_weapon: Any = None,
    blink: Optional[float] = None,
    viseme: Optional[str] = None,
    arm_swings: Any = None,
    proportion_harmony: bool = True,
    **kwargs: Any,
) -> Any:
    """Clean one-line ergonomic facade to pose ANY canon deity/hero across all 5 views.

    Supports:
      - Built Figure / MultiHead / HaloMulti instances (re-posed in-place while preserving halos/crowns/garlands)
      - Canon builder functions (`mg.shiva`, `md.durga`, ...) or character name strings (`"shiva"`, `"chandika"`, ...)
      - Figure kwargs dictionaries
      - Forgiving pose, view (`front`, `3/4`, `side`, `high_angle_40`, `birdseye_60`), emotion, and body_type aliases
        with `difflib` typo recovery
      - Smooth torso/shoulder/hip proportion harmony across standing, combat, seated, and aerial views
      - Full `NaN`/`Inf` phase and scale safety
    """
    safe_ph = _safe_phase(phase, 0.5)
    eff_view = normalize_view(view) if view is not None else None

    pose_dict: Dict[str, Any] = {}
    eff_front_pose: Optional[str] = None
    inferred_mode: Optional[str] = None

    if isinstance(pose, dict):
        pose_dict.update(pose)
        if "pose_name" in pose_dict and eff_front_pose is None:
            eff_front_pose = str(normalize_pose(pose_dict.pop("pose_name")))
    else:
        canon_pose = str(normalize_pose(str(pose)))
        eff_front_pose = canon_pose
        inferred_mode = _infer_pose_mode(canon_pose, None, eff_view or "front")

    if emotion is not None:
        pose_dict["expression"] = str(normalize_emotion(emotion))
    if body_type is not None:
        pose_dict["body_type"] = str(normalize_body_type(body_type))
    if eff_view is not None:
        pose_dict["view"] = eff_view
        if eff_view in VIEW_PITCH_DEGREES:
            pose_dict.setdefault("camera_pitch_deg", VIEW_PITCH_DEGREES[eff_view])

    if proportion_harmony:
        mode = inferred_mode or _infer_pose_mode(
            eff_front_pose,
            pose_dict.get("pose"),
            eff_view or "front",
        )
        harm = compute_proportion_harmony(
            view=eff_view or (
                getattr(fig, "_raw_view", getattr(fig, "view", "front"))
                if not isinstance(fig, (dict, str)) and not callable(fig)
                else "front"
            ),
            pose_mode=mode,
            base_build=pose_dict.get("build", 1.0),
            shoulder_scale=pose_dict.get("shoulder_scale", 1.0),
            waist_scale=pose_dict.get("waist_scale", 1.0),
            limb_thickness=pose_dict.get("limb_thickness", 1.0),
            tilt=pose_dict.get("tilt", 0.0),
        )
        pose_dict.setdefault("shoulder_scale", harm["shoulder_scale"])
        pose_dict.setdefault("waist_scale", harm["waist_scale"])
        pose_dict.setdefault("limb_thickness", harm["limb_thickness"])
        if "camera_pitch_deg" in harm:
            pose_dict.setdefault("camera_pitch_deg", harm["camera_pitch_deg"])

    return apply_canon_pose_hook(
        fig,
        pose_dict=pose_dict or None,
        front_pose=eff_front_pose,
        front_pose_phase=safe_ph,
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        unarmed=unarmed,
        blink=blink,
        viseme=viseme,
        view=eff_view,
        facing=facing,
        proportion_harmony=proportion_harmony,
        pose_mode=inferred_mode,
        **kwargs,
    )


USAGE_NOTES: Dict[str, Any] = {
    "module": "canon_pose_hook.py",
    "version": "97.0.0",
    "track": "Track 4: Unified Multi-View Canon Pose Ergonomics & Proportion Harmony",
    "summary": (
        "Universal, zero-friction canon character posing hook supporting all 5 views "
        "(front, 3/4, side, high_angle_40, birdseye_60), forgiving alias & difflib typo "
        "normalization for poses/views/emotions/body_types, one-line apply_canon_pose() facade, "
        "list_supported_poses() discovery, smooth torso/shoulder/hip proportion harmony, "
        "and full NaN/Inf safety."
    ),
    "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
    "quick_start": [
        "cph.apply_canon_pose(fig, pose='heroic', phase=0.5, view='3/4')",
        "cph.apply_canon_pose('shiva', pose='wrath', phase=0.7, view='high_angle_40', emotion='fierce')",
        "cph.apply_canon_pose(durga_fig, pose='victory', phase=0.5, view='birdseye_60')",
        "cph.apply_canon_pose(vishnu_fig, pose='meditate', phase=0.5, view='front')",
        "catalog = cph.list_supported_poses()",
    ],
    "when_to_use": (
        "Use apply_canon_pose() or apply_canon_pose_hook() whenever posing any 2/4/8/10-arm "
        "canon deity, hero, or plain Figure across front, 3/4, side, high_angle_40, or "
        "birdseye_60 views, switching between standing/combat/seated/aerial postures, or "
        "stripping hand weapons cleanly via unarmed=True / hide_hand_weapon."
    ),
    "proportion_harmony_guarantees": (
        "compute_proportion_harmony() bounds build [0.65..1.55], shoulder_scale/waist_scale "
        "ratio [0.85..1.38], tilt per posture mode, and aerial pitch_deg (40/60) so canons "
        "never suffer sudden scale or offset jumps across standing, combat, seated, and aerial views."
    ),
    "palette_compliance": (
        "Pure kinematics & routing module — zero hex colors, zero pure black/white, zero neon, "
        "zero cold cyan (10.00/10.0 --strict --strict-fx)."
    ),
}


__all__ = [
    "VISEME_MAP",
    "FACE_PROFILE_MAP",
    "BODY_TYPE_MAP",
    "SUPPORTED_VIEWS",
    "VIEW_PITCH_DEGREES",
    "VIEW_ALIASES",
    "POSE_ALIASES",
    "CANON_POSE_CATEGORIES",
    "CANON_EMOTIONS",
    "EMOTION_ALIASES",
    "BODY_TYPE_ALIASES",
    "USAGE_NOTES",
    "suggest_typo_hint",
    "normalize_view",
    "normalize_pose",
    "normalize_emotion",
    "normalize_body_type",
    "compute_proportion_harmony",
    "list_supported_poses",
    "resolve_viseme",
    "resolve_face_profile",
    "resolve_body_type",
    "retarget_arms",
    "hide_weapon_on_arms",
    "strip_hand_weapons_from_figure",
    "apply_pose_dict_to_figure_kwargs",
    "apply_canon_pose_hook",
    "apply_canon_pose",
    "build_canon_with_pose",
]
