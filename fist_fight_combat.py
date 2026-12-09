#!/usr/bin/env python3
"""fist_fight_combat.py — Celestial Bare-Hand Fist-Fighting (Malla-Yuddha) Studio.

Enables any Indian mythology deity, hero, or asura who dismisses their weapon
to engage in dynamic bare-hand martial combat in warm-crayon 2.5D storybook style.

v89.0.0 Track A — Bare-Hand Malla-Yuddha Choreography, Bhima/Virabhadra Support & Armour/Aerial Parity:
  - Fixed silent `"bhima"` fallback (which fell back to `"hanuman"` with a monkey tail or legacy
    bare-chested `pandava(i=1)`) and added native `myth_cast.bhima`, `myth_gods.virabhadra`, and
    `myth_asura.asura_warrior` resolution cleanly alongside Hanuman, Shiva, Rama, Ravana, Mahisha,
    Durga, and Kali, plus optional `attacker`/`defender` and `armored` kwargs.
  - Full 5-view parity across `"front"`, `"3/4"`, `"side"`, `"high_angle_40"`, and `"birdseye_60"`
    with elevated akhada ring perspective, pitch-matched knuckle shockwave ellipses, and graceful
    aerial foreshortening for all rigs.
  - Sharpened punch wind-up coil, torso shoulder-twist torque, exact knuckle-aligned shockwave
    rings, crisp defender head-snap recoil, sleek knuckle-width bare-hand ribbons (zero weapon-smear
    clutter), strictly capped ground dust (`scale <= 0.60`), and clean v80 armour compatibility.

v66.0.0 Track A — Cinema-Grade Malla-Yuddha Kinematics, 12 Hz On-Twos Smears & Face-Safe Impact:
  - Elevated punch anticipation coil & hip/shoulder counter-torque (`hip_snap` leading
    `shoulder_snap`, explicit `counter_torque_deg` & `shoulder_twist` in `pose_dict`)
    across `"front"`, `"3/4"`, and `"side"` views.
  - Explosive fist extension paired with 12 Hz on-twos warm-crayon motion-smear arcs
    (`step_12hz` quantized dry-brush smear ribbons & stepped afterimage contours).
  - Crisp forearm/elbow block parry sparks (`_forearm_parry_sparks_svg`) with directional
    warm-gold/vermilion spark chevrons and deflection arc across all 3 views.
  - Grounded footwork dust strictly capped at `scale <= 0.65` (`_FOOT_DUST_MAX_SCALE = 0.65`)
    so fighter feet, toes, and anklets stay razor-crisp, plus removal of mid-air grapple dust.
  - Face-safe impact stars (`_enforce_face_safe_contact`) computing rotated attacker/defender
    head exclusion zones so impact bursts NEVER obscure either fighter's face, with strict
    zero-border-clipping clamps and `NaN`/`Inf` phase safety.

v59.0.0 Track A — Bare-Hand Malla-Yuddha Kinematics & Multi-Arm Retraction:
  - Smooth Multi-Arm Retraction (`retract_extra_arms: bool = False`, `retract_t: float = 1.0`
    on `fist_fight_frame`): multi-armed deities (Shiva 4-arm, Durga 8-arm, Chandika, Kali,
    Ravana) smoothly fold and dissolve non-essential extra arms into warm-gold shoulder
    shimmer motes (`SOLAR_HALO`/`GOLD_LIGHT`/`TEMPLE_GOLD`/`SAFFRON`) for uncluttered
    bare-hand Malla-Yuddha duels.
  - Cinema-Grade Weight Transfer & Impact Follow-Through (`front`, `3/4`, `side`):
    two-beat hip-pivot torso torque leading explosive shoulder snap, deeper anticipation
    coil, volume-preserving squash-and-stretch impact frames for both attacker and
    defender, grounded dual-fighter akhada foot dust (attacker push-off + defender slide),
    zero-overlap grapple clash separation, and full alias support (`power_uppercut`,
    `block_and_counter`, `grapple_throw`) with 100% backward compatibility.

v52.0.0 Track A — Fluid Malla-Yuddha Kinematics, Multi-Arm Strikes & Contact Precision:
  - Elevated 3-stage anticipation coil, hip-shoulder torque drive, crisp elbow
    lock-out, weighted defensive block/parry stance, and damped recoil across
    all 5 canonical moves (plus aliases `heavy_haymaker`, `uppercut_launch`,
    `chest_block_parry`, `grapple_lock`) in `"front"`, `"3/4"`, and `"side"`.
  - Dedicated canon bare-hand warrior resolution (`bhima`, `hanuman`, `shiva`,
    `rama`, `ravana`, `mahisha`, `bali`, `durga` — including `pandava(i=1)` for
    Bhima, forced `pose="stand"` for Bali, and coordinated multi-arm martial
    stances for Durga/Shiva/Chandika/Kali with zero awkward fallback mismatches).
  - Exact view-matched knuckle-to-target FK (`_arms_side`, `_arms_tq`, `Arm.joints`)
    and calibrated fighter spacing so warm-crayon impact bursts anchor cleanly on
    the true knuckle contact point with zero floating bursts or face clipping.

v39.0.0 Root-Cause Kinematic & Contact Refinement:
  - True 3-stage anticipation / explosive snap / damped follow-through timing:
      1. Anticipation wind-up (`t = 0.00..0.24`): fist cocks deep behind ribs,
         torso coils backward with hip/shoulder twist, front knee loads, subtle
         volume-preserving squash around the foot plant.
      2. Explosive snap + weight-transfer lunge (`t = 0.24..0.54`): rapid
         hip-shoulder-elbow-wrist uncoil, forward torso lunge pivot, tapered
         warm-crayon fist smear arc trailing along the true punch vector, and a
         crisp 1–2 frame warm-gold/vermilion impact flash + expanding shockwave
         rings anchored mathematically at real fist-to-target contact.
      3. Damped follow-through recoil (`t = 0.54..1.00`): elastic damped settle
         back to high martial guard while the defender snaps backward in
         synchronized recoil with ground slide-dust puffs.
  - Exact rig-geometry spacing, framing, and facing parity across `"side"`,
    `"3/4"`, and `"front"` views with zero floating disembodied fists, zero
    foot-edge clipping, and zero overlapping limb clipping.
  - Structured `USAGE_NOTES` production guide (`when_to_use`, `avoid_when`,
    `narration_beats`, `recommended_views`, `recommended_sfx`).

Canonical 5-Move Malla-Yuddha Repertoire (`FIST_MOVES`):
  1. `jab_cross_combo`        — Snappy alternating bare-fist straight punches
                                (aliases: `straight_punch`, `haymaker`, `combo_flurry`).
  2. `divine_palm_strike`     — Open-palm shockwave thrust sending concentric
                                parchment-gold air-pressure rings outward
                                (alias: `mace_palm_strike`).
  3. `rising_uppercut_launch` — Explosive upward fist launch with curling
                                saffron-ochre smear arc & skyward defender lift
                                (alias: `uppercut`).
  4. `forearm_block_counter`  — Tight crossed-forearm guard absorbing a strike
                                into a sharp counter-punch (alias: `block_counter`).
  5. `malla_grapple_clash`    — Classic Indian Malla-Yuddha power grapple /
                                shoulder clash with ground shockwave dust &
                                trembling hand-boil lines.

Public API:
  - `FIST_MOVES`
  - `CATALOG_MATCHUPS`
  - `USAGE_NOTES`
  - `fist_fight_pose_dict(move, phase, view, facing, role)`
  - `fist_fight_fx_svg(move, phase, cx, cy, facing, scale, uid, view)`
  - `fist_fight_frame(move, phase, canon_a, canon_b, view, w, h, bg, include_fx, crayon_grain, uid, retract_extra_arms, retract_t)`
  - `render_fist_fight_catalog_sheet(w, h)`

Palette policy: 100% Shin-chan warm-crayon grainy parchment palette
(zero pure-black ink, zero pure-white highlights, zero neon RGBs, zero cold cyan).
"""

from __future__ import annotations

import inspect
import itertools
import colorsys
import math
import os
import re
import sys
from xml.sax.saxutils import escape as _xml_escape
from typing import Any, Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Canonical Move Registry & Showcase Matchups
# ---------------------------------------------------------------------------

FIST_MOVES: Tuple[str, ...] = (
    "jab_cross_combo",
    "divine_palm_strike",
    "rising_uppercut_launch",
    "forearm_block_counter",
    "malla_grapple_clash",
)

CATALOG_MATCHUPS: Tuple[Tuple[str, str, str, str, str, float], ...] = (
    (
        "jab_cross_combo",
        "hanuman",
        "ravana",
        "Jab-Cross Combo",
        "Hanuman vs Ravana",
        0.50,
    ),
    (
        "divine_palm_strike",
        "shiva",
        "mahisha",
        "Divine Palm Strike",
        "Shiva vs Mahisha",
        0.51,
    ),
    (
        "rising_uppercut_launch",
        "rama",
        "raktabija",
        "Rising Uppercut Launch",
        "Rama vs Raktabija",
        0.51,
    ),
    (
        "forearm_block_counter",
        "chandika",
        "shumbha",
        "Forearm Block & Counter",
        "Chandika vs Shumbha",
        0.50,
    ),
    (
        "malla_grapple_clash",
        "indra",
        "bali",
        "Malla-Yuddha Grapple Clash",
        "Indra vs Bali",
        0.50,
    ),
)

_MOVE_SUBTITLES: Dict[str, str] = {
    "jab_cross_combo": "Mushti-Prahara · Rapid Straight Fists",
    "divine_palm_strike": "Tala-Ghat · Concussive Palm Wave",
    "rising_uppercut_launch": "Urdhva-Mushti · Skyward Launch",
    "forearm_block_counter": "Bahu-Raksha · Guard & Counter",
    "malla_grapple_clash": "Malla-Yuddha · Shoulder Power Clash",
}

# ---------------------------------------------------------------------------
# Production Usage Notes (Directorial, Narration, View & SFX Guide)
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "jab_cross_combo": {
        "title": "Mushti-Prahara — Jab-Cross / Straight Punch / Haymaker / Combo Flurry",
        "aliases": ["straight_punch", "haymaker", "heavy_haymaker", "combo_flurry", "jab_cross", "punch"],
        "default_matchup": ("hanuman", "ravana"),
        "when_to_use": (
            "Use for fast, visceral bare-hand exchanges when a hero like Hanuman or Bhima "
            "closes distance and lands crisp straight punches or a rapid jab-cross flurry "
            "after dismissing weapons."
        ),
        "avoid_when": (
            "Avoid for slow ceremonial confrontations, ranged divine-astra duels, or beats "
            "that require a single seismic shockwave pushback rather than crisp knuckle strikes."
        ),
        "narration_beats": [
            "0.00-0.24 (Anticipation Wind-Up): 'He coiled his shoulders like a drawn bow, fists clenched tight.'",
            "0.24-0.54 (Snap & Contact Flash): 'Two thunderous strikes cracked across the battlefield in a heartbeat.'",
            "0.54-1.00 (Recoil & Guard Settle): 'The demon staggered back in swirling dust as the warrior reset his stance.'",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.24: Sharp cloth-snap + deep inhale exhale-load",
            "0.24-0.54: Twin whip-whoosh + crisp bone-thunder knuckle impact crack (fist_punch_impact)",
            "0.54-1.00: Gritty earth-slide scuff + settling wind",
        ],
    },
    "divine_palm_strike": {
        "title": "Tala-Ghat — Divine Open-Palm / Mace-Palm Shockwave Strike",
        "aliases": ["mace_palm_strike", "palm_strike", "palm"],
        "default_matchup": ("shiva", "mahisha"),
        "when_to_use": (
            "Use for awe-inspiring divine or warrior open-palm thrusts that send visible "
            "parchment-gold air-pressure shockwaves across the arena, knocking heavy foes backward."
        ),
        "avoid_when": (
            "Avoid for sneaky close-quarters grappling or low-energy sparring where an "
            "expansive golden pressure wave would feel overly cosmic."
        ),
        "narration_beats": [
            "0.00-0.24 (Deep Horse-Stance Load): 'Drawing both palms to his ribs, he gathered the weight of the mountains.'",
            "0.24-0.54 (Concussive Palm Release): 'One open-palm thrust unleashed a roaring ring of golden wind.'",
            "0.54-1.00 (Shockwave Expansion): 'The shockwave hurled his adversary skidding across the akhada earth.'",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.24: Low resonant pranayama hum + stance stomp",
            "0.24-0.54: Deep taiko-boom palm clap + concussive air-cannon whoosh (fist_punch_impact)",
            "0.54-1.00: Echoing pressure-ring shimmer + sliding sand",
        ],
    },
    "rising_uppercut_launch": {
        "title": "Urdhva-Mushti — Rising Uppercut Skyward Launch",
        "aliases": ["uppercut", "power_uppercut", "uppercut_launch", "rising_uppercut"],
        "default_matchup": ("rama", "raktabija"),
        "when_to_use": (
            "Use for dramatic turning-point punches that break an enemy's momentum and "
            "launch them upward off their feet with a sweeping saffron-ochre C-arc smear."
        ),
        "avoid_when": (
            "Avoid in tight low-ceiling interior frames where upward launch headroom is "
            "restricted or when the defender must stay rooted in place."
        ),
        "narration_beats": [
            "0.00-0.24 (Low Crouch Coil): 'Dropping beneath the demon's guard, he planted his rear heel.'",
            "0.24-0.54 (Skyward Launch Snap): 'A rising thunder-fist tore upward like a flame.'",
            "0.54-1.00 (Airborne Recoil): 'Lifted clear off the ground, the foe reeled against the sky.'",
        ],
        "recommended_views": ["3/4", "side", "front"],
        "recommended_sfx": [
            "0.00-0.24: Heavy heel-pivot crunch in clay",
            "0.24-0.54: Rising whistling swipe + heavy jaw-crack thunderclap (fist_punch_impact)",
            "0.54-1.00: Swirling upward wind rush + cloth snap",
        ],
    },
    "forearm_block_counter": {
        "title": "Bahu-Raksha — Crossed-Forearm Block & Counter-Punch",
        "aliases": ["block_counter", "block_and_counter", "chest_block_parry", "block_parry", "parry", "forearm_block", "guard_counter"],
        "default_matchup": ("durga", "bali"),
        "when_to_use": (
            "Use for disciplined martial-mastery beats where a hero or multi-arm warrior "
            "(such as Durga, Chandika, Bhima, or Rama) absorbs a heavy incoming blow on a "
            "weighted crossed-forearm chest block/parry with warm clash sparks, then immediately "
            "uncoils a hip-driven counter-punch."
        ),
        "avoid_when": (
            "Avoid when the attacker is initiating an uncontested ambush or when neither "
            "fighter is within arm's reach."
        ),
        "narration_beats": [
            "0.00-0.24 (Guard Clash): 'Sparks burst as crossed forearms caught the incoming blow dead.'",
            "0.24-0.54 (Uncoil Counter): 'In the same breath, the counter-fist snapped straight through the opening.'",
            "0.54-1.00 (Clean Separation): 'Stunned by the reversal, the attacker staggered back.'",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.24: Sharp forearm-guard thud + warm ember spark crackle",
            "0.24-0.54: Crisp pivot snap + clean counter-punch impact (fist_punch_impact)",
            "0.54-1.00: Retreating footsteps + garment settle",
        ],
    },
    "malla_grapple_clash": {
        "title": "Malla-Yuddha — Akhada Shoulder & Grapple Power Clash",
        "aliases": ["grapple", "grapple_throw", "grapple_lock", "wrestling_lock", "malla_yuddha", "malla_clash", "clash"],
        "default_matchup": ("indra", "bali"),
        "when_to_use": (
            "Use for iconic epic wrestling deadlocks (Hanuman vs Ravana, Bhima vs Duryodhana, "
            "Indra vs Bali) where two titans lock shoulders/wrists in a trembling isometric "
            "test of raw strength kicking up billowing akhada earth dust."
        ),
        "avoid_when": (
            "Avoid for agile hit-and-run skirmishes or moments requiring wide camera separation."
        ),
        "narration_beats": [
            "0.00-0.24 (Akhada Crouch): 'Both warriors sank low into the sacred wrestling clay.'",
            "0.24-0.54 (Titan Collision): 'Shoulders met like colliding mountains, shaking the earth beneath.'",
            "0.54-1.00 (Trembling Deadlock): 'Neither yielded an inch as dust billowed around their feet.'",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.24: Heavy twin footsteps + deep martial grunt",
            "0.24-0.54: Seismic shoulder-collision thud + ground crack rumble (fist_punch_impact)",
            "0.54-1.00: Strained isometric creak + billowing dust hiss",
        ],
        "multi_arm_retraction": (
            "Pass `retract_extra_arms=True, retract_t=0.0..1.0` to `fist_fight_frame(...)` "
            "so Shiva (4-arm), Durga (8-arm), or Ravana smoothly retract extra arms into "
            "warm-gold shoulder shimmer motes during bare-hand Malla-Yuddha."
        ),
    },
    "multi_arm_retraction": {
        "title": "Bahu-Samhara — Multi-Arm Retraction into Warm-Gold Shoulder Shimmer Motes",
        "aliases": ["retract_extra_arms", "bahu_samhara", "shoulder_shimmer"],
        "default_matchup": ("shiva", "ravana"),
        "when_to_use": (
            "Enable `retract_extra_arms=True` with `retract_t` animating `0.0 -> 1.0` in "
            "`fist_fight_frame(...)` whenever a multi-armed deity (Shiva 4-arm, Durga 8-arm, "
            "Chandika, Kali, or Ravana) enters a disciplined two-fisted Malla-Yuddha duel."
        ),
        "avoid_when": (
            "Keep `retract_extra_arms=False` (default) when showcasing multi-arm divine weapon "
            "or multi-arm martial fan choreography."
        ),
        "narration_beats": [
            "retract_t 0.00-0.35 (Golden Gather): 'Golden light coiled around the extra arms as weapons were laid aside.'",
            "retract_t 0.35-0.88 (Dissolve & Fold): 'The additional limbs folded inward, dissolving into warm saffron-gold shimmer motes.'",
            "retract_t 0.88-1.00 (Pure Malla-Yuddha): 'Now two bare fists alone faced the challenger in honorable akhada combat.'",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "retract_t 0.00-0.60: Soft warm temple-bell shimmer (weapon_dismiss_vanish)",
            "impact phase 0.45-0.55: Crisp bare-knuckle thunder crack (fist_punch_impact)",
        ],
    },
    "cinema_kinematics_v66": {
        "title": "v66.0.0 Track A — Cinema-Grade Malla-Yuddha Kinematics & Face-Safe Impact",
        "aliases": ["malla_yuddha_v66", "on_twos_smear", "face_safe_impact", "parry_sparks"],
        "default_matchup": ("hanuman", "ravana"),
        "when_to_use": (
            "Active automatically across all 5 canonical FIST_MOVES in front, 3/4, and side "
            "views: deeper anticipation coil, hip-leads-shoulder counter-torque whip, 12 Hz "
            "on-twos warm-crayon motion-smear arcs, crisp forearm/elbow block parry sparks, "
            "grounded footwork dust capped at scale <= 0.65, and face-safe impact stars."
        ),
        "avoid_when": (
            "Set `include_fx=False` only when compositing custom external VFX overlays."
        ),
        "narration_beats": [
            "0.00-0.24 (Deep Anticipation Coil): Rear hip loads and shoulders counter-torque tightly.",
            "0.24-0.54 (12 Hz On-Twos Whip & Face-Safe Impact): Hips fire first, fists snap with stepped warm-crayon smears, and chest/corridor impact stars keep both faces 100% readable.",
            "0.54-1.00 (Damped Recoil & Crisp Footwork): Grounded clay dust (scale <= 0.65) stays low around the heels so feet remain sharp.",
        ],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.24: Forearm guard parry spark / stance load (fist_parry_clash)",
            "0.24-0.54: Whip-smear whoosh + crisp knuckle impact (fist_punch_impact)",
            "0.54-1.00: Grounded clay skid + damped cloth settle",
        ],
    },
    "v89_malla_yuddha_refined": {
        "title": "v89.0.0 Track A — Bhima/Virabhadra Native Resolution, Aerial Parity & Armour-Safe Restraint",
        "aliases": ["malla_yuddha_v89", "bhima_fist", "virabhadra_fist", "aerial_fist_fight"],
        "default_matchup": ("bhima", "ravana"),
        "when_to_use": (
            "Use for bare-hand Malla-Yuddha bouts featuring Bhima (`myth_cast.bhima` with v80 charma "
            "armour), Virabhadra (`myth_gods.virabhadra` with gilded varman/kavacha armour), Hanuman, "
            "Shiva, Rama, Ravana, Mahisha, Durga, Kali, or Asura warriors across `front`, `3/4`, `side`, "
            "`high_angle_40`, and `birdseye_60` camera views."
        ),
        "avoid_when": (
            "Do not use for armed weapon-clash sequences (use `shastra_vidya_combat` or `weapon_clash_fx`)."
        ),
        "narration_beats": [
            "0.00-0.24 (Deep Wind-Up Coil): Torso shoulder-twist loads tightly with rear-heel clay push-off (dust <= 0.60).",
            "0.24-0.54 (Knuckle-Anchored Impact): Sleek bare-hand kinetic ribbon snaps into exact knuckle shockwave rings with crisp defender head-snap recoil.",
            "0.54-1.00 (Armour-Clean Recovery): Damped guard settle with v80 kavacha/charma armour fully readable and zero weapon-smear clutter.",
        ],
        "recommended_views": ["side", "3/4", "front", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.24: Heavy stance coil + cloth/armour creak",
            "0.24-0.54: Crisp bare-knuckle whip + thunderous fist impact (fist_punch_impact)",
            "0.54-1.00: Defender skid-back + grounded akhada clay settle",
        ],
    },
}

# ---------------------------------------------------------------------------
# Warm-Crayon Palette Constants (100% palette_audit --strict --strict-fx safe)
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

GOLD_LIGHT = "#ffe27a"
GOLD_BRIGHT = "#e8c05c"
TEMPLE_GOLD = "#e0b44a"
SAFFRON = "#e8a13a"
MARIGOLD = "#e8a21e"
AMBER_DEEP = "#c97422"
OCHRE_WARM = "#c8962c"
FLAME_WARM = "#e87a24"
EMBER_VERMILION = "#d95c26"
VERMILION = "#c94236"
CRIMSON_DEEP = "#8e2a22"

SANDSTONE = "#c9b492"
DUST_WARM = "#d8c19a"
DUST_LIGHT = "#ebe0c6"
EARTH_UMBER = "#8a5a2c"
CLAY_GROUND = "#b89568"
CLAY_SHADE = "#967249"

# ---------------------------------------------------------------------------
# 3-Stage Kinematic Timing Constants
# ---------------------------------------------------------------------------

_STAGE1_END = 0.24  # Anticipation wind-up: t in [0.00, 0.24]
_STAGE2_END = 0.54  # Explosive snap + contact flash: t in (0.24, 0.54]
# Stage 3: Damped follow-through recoil: t in (0.54, 1.00]
_FOOT_DUST_MAX_SCALE = 0.60  # Hard cap (scale <= 0.60) so grounded footwork dust never muddies feet


# ---------------------------------------------------------------------------
# Numeric & Input Sanitizers
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "ff") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "ff") -> str:
    if uid is None:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _sanitize_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return float(default)
    if math.isnan(f) or math.isinf(f):
        return float(default)
    return f


def _sanitize_phase(phase: Any, default: float = 0.5) -> float:
    p = _sanitize_float(phase, default=default)
    if p < 0.0:
        return 0.0
    if p > 1.0:
        return 1.0
    return p


def _norm_move(move: Any) -> str:
    if not isinstance(move, str):
        return FIST_MOVES[0]
    key = move.strip().lower().replace("-", "_").replace(" ", "_")
    if key in FIST_MOVES:
        return key
    aliases = {
        "jab_cross": "jab_cross_combo",
        "jab": "jab_cross_combo",
        "punch": "jab_cross_combo",
        "straight_punch": "jab_cross_combo",
        "haymaker": "jab_cross_combo",
        "heavy_haymaker": "jab_cross_combo",
        "combo_flurry": "jab_cross_combo",
        "palm_strike": "divine_palm_strike",
        "mace_palm_strike": "divine_palm_strike",
        "palm": "divine_palm_strike",
        "uppercut": "rising_uppercut_launch",
        "power_uppercut": "rising_uppercut_launch",
        "uppercut_launch": "rising_uppercut_launch",
        "rising_uppercut": "rising_uppercut_launch",
        "block_counter": "forearm_block_counter",
        "block_and_counter": "forearm_block_counter",
        "chest_block_parry": "forearm_block_counter",
        "block_parry": "forearm_block_counter",
        "parry": "forearm_block_counter",
        "forearm_block": "forearm_block_counter",
        "guard_counter": "forearm_block_counter",
        "grapple": "malla_grapple_clash",
        "grapple_throw": "malla_grapple_clash",
        "grapple_lock": "malla_grapple_clash",
        "wrestling_lock": "malla_grapple_clash",
        "malla_yuddha": "malla_grapple_clash",
        "malla_clash": "malla_grapple_clash",
        "clash": "malla_grapple_clash",
    }
    return aliases.get(key, FIST_MOVES[0])


def _norm_view(view: Any) -> str:
    """Normalize camera view to `"front"`, `"3/4"`, `"side"`, `"high_angle_40"`, or `"birdseye_60"`."""
    if view is None:
        return "side"
    v = str(view).strip().lower().replace("_", "-").replace(" ", "-")
    if v in ("side", "profile", "left", "right"):
        return "side"
    if v in ("3/4", "3-4", "three-quarter", "threequarter", "3q", "tq"):
        return "3/4"
    if v in ("front", "frontal", "center", "forward"):
        return "front"
    if v in ("high-angle-40", "high-angle", "high40", "40", "40deg", "aerial-40", "birdseye-40"):
        return "high_angle_40"
    if v in ("birdseye-60", "birdseye", "60", "60deg", "overhead", "top-down", "topdown", "aerial-60"):
        return "birdseye_60"
    return "side"


def _is_aerial_view(norm_view: str) -> bool:
    return norm_view in ("high_angle_40", "birdseye_60")


def _rig_view(norm_view: str) -> str:
    """Map normalized `"3/4"` view to `"three_quarter"`, preserving `"high_angle_40"` / `"birdseye_60"`."""
    if norm_view == "3/4":
        return "three_quarter"
    return norm_view


def _norm_facing(facing: Any) -> int:
    f = _sanitize_float(facing, default=1.0)
    return 1 if f >= 0.0 else -1


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _clamp01(u: float) -> float:
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return u


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    inv = 1.0 - u
    return 1.0 - inv * inv * inv


def _ease_out_quint(u: float) -> float:
    u = _clamp01(u)
    inv = 1.0 - u
    return 1.0 - inv * inv * inv * inv * inv


def _ease_in_out_quad(u: float) -> float:
    u = _clamp01(u)
    return 2.0 * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 2) * 0.5


def _bell(p: float, peak: float = 0.5, width: float = 0.35) -> float:
    if width <= 1e-6:
        return 0.0
    z = (p - peak) / width
    return math.exp(-0.5 * z * z)


def _hash01(idx: int, seed: int = 11) -> float:
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{v:.1f}"


def _kinematic_3stage(p: float) -> Dict[str, Any]:
    """Evaluate cinema-grade 3-stage martial timing curve at normalized phase `p`.

    Stages:
      - `t in [0.00, 0.24]` : `"anticipation"` — deep fist wind-up, hip/shoulder counter-torque
                              coil, knee load, volume-preserving squash.
      - `t in (0.24, 0.54]` : `"snap"` — two-beat hip-leads-shoulder whip extension, 12 Hz
                              on-twos warm-crayon smear arc, and crisp 1-2 frame face-safe
                              contact flash.
      - `t in (0.54, 1.00]` : `"follow_through"` — damped elastic recoil back to guard while
                              expanding shockwave rings and defender slide-back settle.
    """
    t = _sanitize_phase(p, default=0.5)
    # 12 Hz on-twos quantization (24fps / 2 = 12 distinct smear silhouettes per second)
    step_12hz = int(math.floor(t * 12.0 + 1e-9))
    t_12hz = min(1.0, step_12hz / 12.0)
    smear_12hz_jitter = math.sin(step_12hz * 2.399963)
    # Crisp 1-2 frame impact flash centered at real fist-to-target contact (t ≈ 0.50)
    impact_flash = _bell(t, peak=0.50, width=0.044)
    # Shockwave ring expansion starts right at contact (t = 0.43) and radiates outward through t = 0.88
    shockwave_prog = _clamp01((t - 0.43) / 0.45)

    if t <= _STAGE1_END:
        u = _clamp01(t / _STAGE1_END)
        coil = _ease_out_cubic(u)
        # Hips coil back while shoulders counter-rotate deeper -> crisp martial spring torque
        hip_load = -0.28 * coil
        sh_load = -0.48 * coil
        counter_torque = (sh_load - hip_load)  # coiled spring tension
        return {
            "stage": "anticipation",
            "stage_u": u,
            "coil": coil,
            "strike": 0.0,
            "hip_snap": 0.0,
            "shoulder_snap": 0.0,
            "counter_torque": counter_torque,
            "step_12hz": step_12hz,
            "t_12hz": t_12hz,
            "smear_12hz_jitter": smear_12hz_jitter,
            "weight_transfer": -1.14 * coil,
            "follow": 0.0,
            "damp_osc": 0.0,
            "smear_strength": 0.12 * coil,
            "impact_pulse": 0.0,
            "impact_flash": 0.0,
            "shockwave_prog": 0.0,
            "recoil_factor": 0.0,
            "head_snap": 0.0,
            "squash_x": 1.0 + 0.068 * coil,
            "stretch_y": 1.0 - 0.062 * coil,
            "def_squash_x": 1.0 + 0.018 * coil,
            "def_stretch_y": 1.0 - 0.016 * coil,
        }
    if t <= _STAGE2_END:
        u = _clamp01((t - _STAGE1_END) / (_STAGE2_END - _STAGE1_END))
        # Two-beat martial kinetic chain: hips fire FIRST, creating torsional shoulder whip lag
        # before shoulder & fist explode into crisp lock-out extension
        hip_snap = _ease_out_cubic(min(1.0, u * 1.56))
        shoulder_snap = _ease_out_quint(max(0.0, (u - 0.12) / 0.88))
        counter_torque = hip_snap - shoulder_snap  # peaks mid-whip, snaps to 0 at impact
        snap = _ease_out_quint(u)
        coil_rem = max(0.0, 1.0 - _smoothstep(min(1.0, u * 2.15)))
        weight_transfer = -coil_rem + 1.22 * hip_snap
        # On-twos 12 Hz smear energy peaks across mid-swing and stays restrained at lock-out
        u_12 = _clamp01((t_12hz - _STAGE1_END) / (_STAGE2_END - _STAGE1_END))
        smear = max(math.sin(_clamp01(u) * math.pi) ** 0.52, math.sin(u_12 * math.pi) ** 0.58)
        smear = max(smear, 0.72 * shoulder_snap)
        # Impact bursts strongly as fist hits target (u=0.46..1.0 -> t ≈ 0.38..0.54)
        impact = _smoothstep(max(0.0, (u - 0.46) / 0.54))
        recoil = _smoothstep(max(0.0, (u - 0.48) / 0.52))
        head_snap = _ease_out_cubic(max(0.0, (u - 0.46) / 0.54))
        # Subtle volume-preserving stretch on drive + crisp impact compression on contact frame
        sq_x = 1.0 - 0.048 * shoulder_snap + 0.058 * impact_flash
        st_y = 1.0 + 0.046 * shoulder_snap - 0.050 * impact_flash
        def_sq_x = 1.0 - 0.058 * impact_flash + 0.026 * recoil
        def_st_y = 1.0 + 0.054 * impact_flash - 0.024 * recoil
        return {
            "stage": "snap",
            "stage_u": u,
            "coil": coil_rem,
            "strike": snap,
            "hip_snap": hip_snap,
            "shoulder_snap": shoulder_snap,
            "counter_torque": counter_torque,
            "step_12hz": step_12hz,
            "t_12hz": t_12hz,
            "smear_12hz_jitter": smear_12hz_jitter,
            "weight_transfer": weight_transfer,
            "follow": 0.0,
            "damp_osc": 0.0,
            "smear_strength": smear,
            "impact_pulse": impact,
            "impact_flash": impact_flash,
            "shockwave_prog": shockwave_prog,
            "recoil_factor": recoil,
            "head_snap": head_snap,
            "squash_x": sq_x,
            "stretch_y": st_y,
            "def_squash_x": def_sq_x,
            "def_stretch_y": def_st_y,
        }
    u = _clamp01((t - _STAGE2_END) / (1.0 - _STAGE2_END))
    # Damped spring recoil oscillation
    damp_osc = math.exp(-3.5 * u) * math.cos(u * math.pi * 1.65)
    retract = _ease_in_out_quad(u)
    strike_rem = _clamp01(1.0 - 0.80 * retract + 0.08 * damp_osc)
    hip_rem = _clamp01(1.0 - 0.72 * retract + 0.06 * damp_osc)
    sh_rem = _clamp01(1.0 - 0.84 * retract + 0.08 * damp_osc)
    counter_torque = hip_rem - sh_rem
    smear_rem = max(0.0, 0.54 * math.exp(-4.4 * u))
    impact_rem = max(0.0, math.exp(-4.2 * u))
    # Defender recoil surges slightly past contact then settles back smoothly
    recoil_rem = _clamp01(1.0 + 0.14 * math.sin(min(1.0, u * 3.0) * math.pi) - 0.54 * _smoothstep(max(0.0, (u - 0.20) / 0.80)) + 0.05 * damp_osc)
    return {
        "stage": "follow_through",
        "stage_u": u,
        "coil": 0.0,
        "strike": strike_rem,
        "hip_snap": hip_rem,
        "shoulder_snap": sh_rem,
        "counter_torque": counter_torque,
        "step_12hz": step_12hz,
        "t_12hz": t_12hz,
        "smear_12hz_jitter": smear_12hz_jitter,
        "weight_transfer": 0.95 * hip_rem,
        "follow": retract,
        "damp_osc": damp_osc,
        "smear_strength": smear_rem,
        "impact_pulse": impact_rem,
        "impact_flash": impact_flash,
        "shockwave_prog": shockwave_prog,
        "recoil_factor": recoil_rem,
        "head_snap": _clamp01(recoil_rem * 1.06 + 0.08 * damp_osc),
        "squash_x": 1.0 + 0.024 * damp_osc,
        "stretch_y": 1.0 - 0.022 * damp_osc,
        "def_squash_x": 1.0 + 0.028 * damp_osc,
        "def_stretch_y": 1.0 - 0.026 * damp_osc,
    }


# ---------------------------------------------------------------------------
# 1. POSE GENERATOR: fist_fight_pose_dict
# ---------------------------------------------------------------------------


def fist_fight_pose_dict(
    move: str = "jab_cross_combo",
    phase: float = 0.5,
    view: str = "side",
    facing: int = 1,
    role: str = "attacker",
) -> Dict[str, Any]:
    """Compute a `canon_pose_hook`-compatible bare-hand combat `pose_dict`.

    Implements true 3-stage cinema kinematics (anticipation wind-up `0..0.24`,
    explosive snap & lunge `0.24..0.54`, damped follow-through `0.54..1.0`) with
    full `"front"`, `"3/4"`, and `"side"` view parity.

    Note on `recoil_dx` sign convention:
      - Always in WORLD X coordinates (`> 0` rightward, `< 0` leftward).
      - Attacker (`fc = +1`): negative during coil (pulls back left), positive
        during lunge (drives right toward defender).
      - Defender (`fc = -1`): positive on impact (snaps backward right, AWAY
        from the attacker's fist).
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    fc = _norm_facing(facing)
    is_def = str(role or "attacker").strip().lower() == "defender"

    kin = _kinematic_3stage(p)
    stage = kin["stage"]
    coil = kin["coil"]
    strike = kin["strike"]
    follow = kin["follow"]
    damp_osc = kin["damp_osc"]
    smear_strength = kin["smear_strength"]
    impact_pulse = kin["impact_pulse"]
    impact_flash = kin["impact_flash"]
    recoil_factor = kin["recoil_factor"]
    hip_snap = kin["hip_snap"]
    shoulder_snap = kin["shoulder_snap"]
    weight_transfer = kin["weight_transfer"]
    counter_torque = kin["counter_torque"]
    head_snap = _sanitize_float(kin.get("head_snap", recoil_factor), recoil_factor)

    # Martial baseline defaults
    u_l, f_l = 32.0, -82.0
    u_r, f_r = 42.0, -92.0
    wrist_l, wrist_r = 0.0, 0.0
    hand_l, hand_r = "fist", "fist"
    lean = 8.0 * fc
    torso_lunge_deg = 0.0
    bob_dy = 0.0
    head_tilt = -3.0 * fc
    head_nod_dy = 0.0
    l_hip, r_hip = -18.0, 22.0
    front_knee_bend = 16.0
    rear_heel_pivot = 0.0
    hip_twist = 0.0
    recoil_dx = 0.0
    expr = "fierce"
    brow_dy = 5.5
    mouth = "shout"
    mouth_open = 0.45
    eye_pop = 1.08
    cloth_sway = 14.0 * fc
    hair_sway = -12.0 * fc

    if mv == "jab_cross_combo":
        if not is_def:
            jab_snap = _bell(p, 0.31, 0.075) if p <= 0.45 else 0.0
            cross_u = _clamp01((p - 0.31) / 0.23) if p <= _STAGE2_END else 1.0
            cross_snap = _ease_out_quint(cross_u) if p <= _STAGE2_END else strike

            # Front-view angles (R drives cleanly across toward defender on right; L tucks in high guard)
            u_l = _lerp(28.0, 44.0, coil) - 72.0 * jab_snap + 24.0 * cross_snap
            f_l = _lerp(-88.0, -112.0, coil) + 52.0 * jab_snap - 18.0 * cross_snap
            u_r = _lerp(42.0, 74.0, coil) * (1.0 - cross_snap) + (-104.0 + 22.0 * follow) * cross_snap
            f_r = _lerp(-92.0, -122.0, coil) * (1.0 - cross_snap) + (-8.0 - 46.0 * follow) * cross_snap
            wrist_l = -14.0 * jab_snap + 8.0 * coil
            wrist_r = -22.0 * coil + 16.0 * cross_snap - 6.0 * follow

            hip_twist = (-32.0 * coil + 44.0 * cross_snap - 14.0 * follow + 5.0 * damp_osc) * fc
            front_knee_bend = 16.0 + 30.0 * coil + 22.0 * cross_snap - 12.0 * follow
            rear_heel_pivot = 38.0 * cross_snap * (1.0 - 0.55 * follow)
            lean = (-14.0 * coil + 24.0 * cross_snap + 6.0 * jab_snap - 9.0 * follow) * fc
            torso_lunge_deg = (-8.5 * coil + 12.5 * cross_snap + 3.0 * jab_snap - 5.0 * follow + 1.5 * damp_osc) * fc
            bob_dy = 22.0 * coil - 14.0 * cross_snap + 6.0 * follow + 3.0 * damp_osc
            head_tilt = (7.0 * coil - 10.0 * cross_snap + 4.0 * follow) * fc
            l_hip = -20.0 - 18.0 * coil - 16.0 * cross_snap + 12.0 * follow
            r_hip = 22.0 + 12.0 * coil + 26.0 * cross_snap - 14.0 * follow
            recoil_dx = (-46.0 * coil + 78.0 * cross_snap + 18.0 * jab_snap - 28.0 * follow) * fc

            hand_l, hand_r = "fist", "fist"
            expr = "determined" if stage == "anticipation" else "fierce"
            mouth = "determined" if stage == "anticipation" else "shout"
            mouth_open = _lerp(0.24, 0.78, max(jab_snap, cross_snap))
            eye_pop = _lerp(1.05, 1.16, cross_snap)
            cloth_sway = (-18.0 * coil + 36.0 * cross_snap - 12.0 * follow) * fc
            hair_sway = (14.0 * coil - 28.0 * cross_snap + 10.0 * follow) * fc
        else:
            hit = recoil_factor
            u_l = _lerp(36.0, -54.0, hit)
            f_l = _lerp(-102.0, -118.0, hit)
            u_r = _lerp(30.0, 52.0, hit)
            f_r = _lerp(-94.0, -108.0, hit)
            wrist_l, wrist_r = -12.0 * hit, 10.0 * hit
            hip_twist = -28.0 * hit * fc
            front_knee_bend = 18.0 + 20.0 * hit
            rear_heel_pivot = 18.0 * hit
            lean = _lerp(4.0, -22.0, hit) * fc
            torso_lunge_deg = (_lerp(1.5, -13.5, hit) + 2.0 * damp_osc) * fc
            bob_dy = _lerp(4.0, 18.0, hit) + 3.0 * damp_osc
            head_tilt = _lerp(-2.0, 26.0, head_snap) * fc
            head_nod_dy = -8.5 * head_snap
            l_hip, r_hip = -22.0 - 12.0 * hit, 24.0 + 14.0 * hit
            # Defender recoils AWAY from attacker (since fc=-1, -fc = +1 -> rightward!)
            recoil_dx = (-92.0 * hit + 10.0 * damp_osc) * fc
            expr = "shocked" if impact_pulse > 0.45 else "angry"
            mouth_open = _lerp(0.28, 0.74, hit)
            cloth_sway = -32.0 * fc * (0.25 + 0.75 * hit)
            hair_sway = 26.0 * fc * hit

    elif mv == "divine_palm_strike":
        if not is_def:
            u_l = _lerp(38.0, 68.0, coil) * (1.0 - strike) + (-88.0 + 18.0 * follow) * strike
            f_l = _lerp(-96.0, -124.0, coil) * (1.0 - strike) + (-12.0 - 36.0 * follow) * strike
            u_r = _lerp(46.0, 78.0, coil) * (1.0 - strike) + (-102.0 + 20.0 * follow) * strike
            f_r = _lerp(-98.0, -128.0, coil) * (1.0 - strike) + (-6.0 - 40.0 * follow) * strike
            wrist_l = -28.0 * coil + 52.0 * strike - 18.0 * follow
            wrist_r = -32.0 * coil + 56.0 * strike - 20.0 * follow
            hand_l, hand_r = "open", "open"

            hip_twist = (-28.0 * coil + 40.0 * strike - 12.0 * follow + 4.0 * damp_osc) * fc
            front_knee_bend = 24.0 + 32.0 * coil + 20.0 * strike - 14.0 * follow
            rear_heel_pivot = 34.0 * strike * (1.0 - 0.5 * follow)
            lean = (-15.0 * coil + 23.0 * strike - 8.0 * follow) * fc
            torso_lunge_deg = (-9.0 * coil + 13.0 * strike - 4.5 * follow + 1.5 * damp_osc) * fc
            bob_dy = 26.0 * coil - 12.0 * strike + 6.0 * follow + 2.5 * damp_osc
            head_tilt = (7.0 * coil - 8.0 * strike + 3.0 * follow) * fc
            l_hip = -28.0 - 16.0 * coil - 14.0 * strike + 10.0 * follow
            r_hip = 28.0 + 14.0 * coil + 18.0 * strike - 10.0 * follow
            recoil_dx = (-50.0 * coil + 72.0 * strike - 24.0 * follow) * fc

            expr = "determined" if stage == "anticipation" else "fierce"
            brow_dy = 6.4
            mouth = "determined" if stage == "anticipation" else "shout"
            mouth_open = _lerp(0.18, 0.72, strike)
            eye_pop = _lerp(1.05, 1.17, strike)
            cloth_sway = (-18.0 * coil + 38.0 * strike - 12.0 * follow) * fc
            hair_sway = (16.0 * coil - 30.0 * strike + 10.0 * follow) * fc
        else:
            wave = recoil_factor
            u_l = _lerp(28.0, -72.0, wave)
            f_l = _lerp(-92.0, -114.0, wave)
            u_r = _lerp(34.0, -60.0, wave)
            f_r = _lerp(-94.0, -118.0, wave)
            hand_l, hand_r = "open", "open"
            hip_twist = -30.0 * wave * fc
            front_knee_bend = 22.0 + 22.0 * wave
            rear_heel_pivot = 20.0 * wave
            lean = _lerp(4.0, -24.0, wave) * fc
            torso_lunge_deg = (_lerp(1.5, -16.0, wave) + 2.0 * damp_osc) * fc
            bob_dy = _lerp(2.0, 20.0, wave) + 2.5 * damp_osc
            head_tilt = _lerp(0.0, 25.0, head_snap) * fc
            head_nod_dy = -7.5 * head_snap
            l_hip, r_hip = -32.0 - 10.0 * wave, 28.0 + 12.0 * wave
            recoil_dx = (-112.0 * wave + 10.0 * damp_osc) * fc
            expr = "shocked" if impact_pulse > 0.45 else "angry"
            mouth_open = _lerp(0.24, 0.68, wave)
            cloth_sway = -36.0 * fc * wave
            hair_sway = 28.0 * fc * wave

    elif mv == "rising_uppercut_launch":
        if not is_def:
            u_l = _lerp(42.0, 58.0, coil) * (1.0 - strike) + (38.0 + 10.0 * follow) * strike
            f_l = _lerp(-96.0, -114.0, coil) * (1.0 - strike) + (-112.0 + 12.0 * follow) * strike
            u_r = _lerp(56.0, 86.0, coil) * (1.0 - strike) + (-148.0 + 34.0 * follow) * strike
            f_r = _lerp(-106.0, -126.0, coil) * (1.0 - strike) + (-16.0 - 44.0 * follow) * strike
            wrist_r = -24.0 * coil + 20.0 * strike - 8.0 * follow
            hand_l, hand_r = "fist", "fist"

            hip_twist = (-34.0 * coil + 48.0 * strike - 16.0 * follow + 4.0 * damp_osc) * fc
            front_knee_bend = 22.0 + 42.0 * coil - 20.0 * strike + 14.0 * follow
            rear_heel_pivot = 44.0 * strike * (1.0 - 0.55 * follow)
            lean = (16.0 * coil - 12.0 * strike + 6.0 * follow) * fc
            torso_lunge_deg = (10.0 * coil - 6.0 * strike + 4.0 * follow + 1.5 * damp_osc) * fc
            bob_dy = 42.0 * coil - 44.0 * strike + 20.0 * follow + 3.5 * damp_osc
            head_tilt = (12.0 * coil - 18.0 * strike + 6.0 * follow) * fc
            head_nod_dy = 5.0 * coil - 10.0 * strike + 4.0 * follow
            l_hip = -26.0 - 18.0 * coil + 14.0 * strike - 6.0 * follow
            r_hip = 28.0 + 14.0 * coil + 10.0 * strike - 8.0 * follow
            recoil_dx = (-38.0 * coil + 64.0 * strike - 22.0 * follow) * fc

            expr = "determined" if stage == "anticipation" else "fierce"
            brow_dy = 6.8
            mouth = "shout"
            mouth_open = _lerp(0.28, 0.84, strike)
            eye_pop = _lerp(1.06, 1.18, strike)
            cloth_sway = (-14.0 * coil + 34.0 * strike - 10.0 * follow) * fc
            hair_sway = (12.0 * coil - 28.0 * strike + 8.0 * follow) * fc
        else:
            launch = recoil_factor
            u_l = _lerp(32.0, -132.0, launch)
            f_l = _lerp(-88.0, -34.0, launch)
            u_r = _lerp(38.0, -116.0, launch)
            f_r = _lerp(-90.0, -42.0, launch)
            hand_l, hand_r = "open", "open"
            hip_twist = -32.0 * launch * fc
            front_knee_bend = 14.0 + 16.0 * launch
            rear_heel_pivot = 28.0 * launch
            lean = _lerp(4.0, -26.0, launch) * fc
            torso_lunge_deg = (_lerp(1.5, -18.0, launch) + 2.5 * damp_osc) * fc
            # Genuine skyward launch lift on uppercut contact!
            bob_dy = -78.0 * launch + 6.0 * damp_osc
            head_tilt = _lerp(-2.0, 32.0, head_snap) * fc
            head_nod_dy = -14.0 * head_snap
            l_hip, r_hip = -10.0, 34.0
            recoil_dx = (-96.0 * launch + 8.0 * damp_osc) * fc
            expr = "shocked" if launch > 0.32 else "angry"
            mouth_open = _lerp(0.28, 0.84, launch)
            eye_pop = 1.20
            cloth_sway = -34.0 * fc * launch
            hair_sway = 28.0 * fc * launch

    elif mv == "forearm_block_counter":
        if not is_def:
            u_l = _lerp(-44.0, -56.0, coil) * (1.0 - strike) + (44.0 - 14.0 * follow) * strike
            f_l = _lerp(-122.0, -134.0, coil) * (1.0 - strike) + (-102.0 - 8.0 * follow) * strike
            u_r = _lerp(-32.0, -46.0, coil) * (1.0 - strike) + (-102.0 + 24.0 * follow) * strike
            f_r = _lerp(-118.0, -128.0, coil) * (1.0 - strike) + (-8.0 - 48.0 * follow) * strike
            wrist_r = -16.0 * coil + 16.0 * strike - 6.0 * follow
            hand_l, hand_r = "fist", "fist"

            hip_twist = (-28.0 * coil + 42.0 * strike - 14.0 * follow + 4.0 * damp_osc) * fc
            front_knee_bend = 22.0 + 26.0 * coil + 18.0 * strike - 12.0 * follow
            rear_heel_pivot = 36.0 * strike * (1.0 - 0.5 * follow)
            lean = (-14.0 * coil + 22.0 * strike - 9.0 * follow) * fc
            torso_lunge_deg = (-7.5 * coil + 12.0 * strike - 4.5 * follow + 1.5 * damp_osc) * fc
            bob_dy = 20.0 * coil - 12.0 * strike + 6.0 * follow + 2.0 * damp_osc
            head_tilt = (7.0 * coil - 9.0 * strike + 3.0 * follow) * fc
            l_hip = -22.0 - 14.0 * coil - 12.0 * strike + 8.0 * follow
            r_hip = 22.0 + 12.0 * coil + 18.0 * strike - 10.0 * follow
            recoil_dx = (-38.0 * coil + 72.0 * strike - 24.0 * follow) * fc

            expr = "determined" if stage == "anticipation" else "fierce"
            brow_dy = 6.0
            mouth = "determined" if stage == "anticipation" else "shout"
            mouth_open = _lerp(0.18, 0.72, strike)
            eye_pop = _lerp(1.05, 1.15, strike)
            cloth_sway = (-18.0 * coil + 32.0 * strike - 10.0 * follow) * fc
            hair_sway = (14.0 * coil - 24.0 * strike + 8.0 * follow) * fc
        else:
            ctr = recoil_factor
            u_l = _lerp(-92.0, 48.0, ctr)
            f_l = _lerp(-10.0, -98.0, ctr)
            u_r = _lerp(42.0, -54.0, ctr)
            f_r = _lerp(-96.0, -116.0, ctr)
            hand_l, hand_r = "fist", "fist"
            hip_twist = _lerp(24.0, -28.0, ctr) * fc
            front_knee_bend = 18.0 + 18.0 * ctr
            rear_heel_pivot = _lerp(22.0, 14.0, ctr)
            lean = _lerp(16.0, -22.0, ctr) * fc
            torso_lunge_deg = (_lerp(8.0, -14.5, ctr) + 2.0 * damp_osc) * fc
            bob_dy = _lerp(-6.0, 18.0, ctr) + 2.5 * damp_osc
            head_tilt = _lerp(-6.0, 24.0, head_snap) * fc
            head_nod_dy = -8.0 * head_snap
            l_hip, r_hip = -26.0, 28.0
            recoil_dx = _lerp(18.0, -98.0, ctr) * fc
            expr = "shocked" if impact_pulse > 0.45 else "angry"
            mouth_open = _lerp(0.58, 0.54, ctr)
            cloth_sway = _lerp(24.0, -28.0, ctr) * fc

    else:  # "malla_grapple_clash"
        tremble = math.sin(p * 32.0) * (4.2 * strike + 1.6 * follow)
        if not is_def:
            u_l = _lerp(26.0, 46.0, coil) * (1.0 - strike) + (-72.0 + tremble + 8.0 * follow) * strike
            f_l = _lerp(-80.0, -108.0, coil) * (1.0 - strike) + (-42.0 - tremble * 0.6) * strike
            u_r = _lerp(34.0, 54.0, coil) * (1.0 - strike) + (-84.0 - tremble + 8.0 * follow) * strike
            f_r = _lerp(-84.0, -112.0, coil) * (1.0 - strike) + (-34.0 + tremble * 0.6) * strike
            hand_l, hand_r = "grip", "grip"
            hip_twist = (-24.0 * coil + 34.0 * hip_snap + 6.0 * damp_osc) * fc
            front_knee_bend = 26.0 + 30.0 * coil + 18.0 * strike - 8.0 * follow
            rear_heel_pivot = 28.0 * strike * (1.0 - 0.35 * follow)
            lean = (8.0 * coil + 26.0 * strike - 4.0 * follow) * fc
            torso_lunge_deg = (-5.5 * coil + 7.2 * strike + tremble * 0.30 - 2.5 * follow) * fc
            bob_dy = 28.0 * coil + 20.0 * strike + 2.5 * damp_osc
            head_tilt = (-4.0 * coil - 12.0 * strike) * fc
            l_hip, r_hip = -34.0 - 8.0 * strike, 36.0 + 8.0 * strike
            recoil_dx = (-34.0 * coil + 44.0 * hip_snap - 14.0 * follow) * fc
            expr = "fierce"
            brow_dy = 7.2
            mouth = "shout"
            mouth_open = _lerp(0.32, 0.74, strike)
            eye_pop = 1.14
            cloth_sway = (12.0 * coil + 26.0 * strike) * fc
            hair_sway = (-10.0 * coil - 20.0 * strike) * fc
        else:
            u_l = _lerp(28.0, 44.0, coil) * (1.0 - strike) + (-82.0 - tremble + 8.0 * follow) * strike
            f_l = _lerp(-82.0, -106.0, coil) * (1.0 - strike) + (-36.0 + tremble * 0.6) * strike
            u_r = _lerp(26.0, 42.0, coil) * (1.0 - strike) + (-70.0 + tremble + 8.0 * follow) * strike
            f_r = _lerp(-86.0, -110.0, coil) * (1.0 - strike) + (-44.0 - tremble * 0.6) * strike
            hand_l, hand_r = "grip", "grip"
            hip_twist = (-16.0 * coil + 18.0 * strike - 4.0 * damp_osc) * fc
            front_knee_bend = 26.0 + 28.0 * coil + 18.0 * strike - 8.0 * follow
            rear_heel_pivot = 26.0 * strike * (1.0 - 0.35 * follow)
            lean = (8.0 * coil + 22.0 * strike - 6.0 * follow) * fc
            torso_lunge_deg = (-4.5 * coil + 6.2 * strike - tremble * 0.30 - 3.0 * follow) * fc
            bob_dy = 26.0 * coil + 20.0 * strike + 2.5 * damp_osc
            head_tilt = (-3.0 * coil - 10.0 * strike) * fc
            l_hip, r_hip = -34.0 - 8.0 * strike, 36.0 + 8.0 * strike
            recoil_dx = (-24.0 * coil - 34.0 * strike - 48.0 * recoil_factor + 8.0 * damp_osc) * fc
            expr = "angry"
            brow_dy = 7.2
            mouth = "shout"
            mouth_open = _lerp(0.30, 0.72, strike)
            eye_pop = 1.14
            cloth_sway = (12.0 * coil + 24.0 * strike) * fc
            hair_sway = (-10.0 * coil - 20.0 * strike) * fc

    # View-specific kinematic shaping (`"side"`, `"front"`, `"3/4"`)
    foreshorten_scale = 1.0
    diagonal_depth = 0.0
    if vw == "front":
        # In front view (`Arm.joints`), sd=-1 (L) reaches LEFT when upper>0, and sd=+1 (R) reaches RIGHT when upper>0.
        # Attacker stands on left (fc=+1), so R drives RIGHTWARD (+upper/+fore) toward defender;
        # Defender stands on right (fc=-1), so L faces attacker (+upper/+fore reaches LEFTWARD toward attacker).
        lean *= 0.58
        hip_twist *= 0.78
        torso_lunge_deg *= 0.58
        if mv == "jab_cross_combo":
            if not is_def:
                jab_snap = _bell(p, 0.31, 0.08) if p <= 0.45 else 0.0
                cross_u = _clamp01((p - 0.31) / 0.23) if p <= _STAGE2_END else 1.0
                cross_snap = _ease_out_quint(cross_u) if p <= _STAGE2_END else strike
                u_l = _lerp(24.0, 34.0, coil) - 18.0 * jab_snap + 12.0 * cross_snap
                f_l = _lerp(-110.0, -124.0, coil) + 36.0 * jab_snap - 10.0 * cross_snap
                u_r = _lerp(18.0, -26.0, coil) * (1.0 - cross_snap) + (102.0 - 18.0 * follow) * cross_snap
                f_r = _lerp(-92.0, -114.0, coil) * (1.0 - cross_snap) + (106.0 - 22.0 * follow) * cross_snap
            else:
                hit = recoil_factor
                u_l = _lerp(36.0, 18.0, hit)
                f_l = _lerp(-112.0, -76.0, hit)
                u_r = _lerp(24.0, 46.0, hit)
                f_r = _lerp(-104.0, -64.0, hit)
        elif mv == "divine_palm_strike":
            if not is_def:
                u_l = _lerp(26.0, 38.0, coil) * (1.0 - strike) + (-36.0 + 14.0 * follow) * strike
                f_l = _lerp(-104.0, -122.0, coil) * (1.0 - strike) + (-78.0 + 18.0 * follow) * strike
                u_r = _lerp(22.0, -28.0, coil) * (1.0 - strike) + (92.0 - 16.0 * follow) * strike
                f_r = _lerp(-98.0, -118.0, coil) * (1.0 - strike) + (98.0 - 18.0 * follow) * strike
            else:
                wave = recoil_factor
                u_l, f_l = _lerp(34.0, 52.0, wave), _lerp(-102.0, -54.0, wave)
                u_r, f_r = _lerp(26.0, 62.0, wave), _lerp(-96.0, -48.0, wave)
        elif mv == "rising_uppercut_launch":
            if not is_def:
                u_l = _lerp(28.0, 36.0, coil) * (1.0 - strike) + (28.0 + 6.0 * follow) * strike
                f_l = _lerp(-114.0, -126.0, coil) * (1.0 - strike) + (-118.0 + 8.0 * follow) * strike
                u_r = _lerp(18.0, -22.0, coil) * (1.0 - strike) + (126.0 - 22.0 * follow) * strike
                f_r = _lerp(-78.0, -96.0, coil) * (1.0 - strike) + (146.0 - 24.0 * follow) * strike
            else:
                launch = recoil_factor
                u_l, f_l = _lerp(28.0, 118.0, launch), _lerp(-96.0, 134.0, launch)
                u_r, f_r = _lerp(28.0, 128.0, launch), _lerp(-96.0, 142.0, launch)
        elif mv == "forearm_block_counter":
            if not is_def:
                u_l = _lerp(30.0, 40.0, coil) * (1.0 - strike) + (34.0 - 8.0 * follow) * strike
                f_l = _lerp(-124.0, -138.0, coil) * (1.0 - strike) + (-128.0 + 10.0 * follow) * strike
                u_r = _lerp(-22.0, -36.0, coil) * (1.0 - shoulder_snap) + (104.0 - 20.0 * follow) * shoulder_snap
                f_r = _lerp(-118.0, -132.0, coil) * (1.0 - shoulder_snap) + (108.0 - 22.0 * follow) * shoulder_snap
            else:
                ctr = recoil_factor
                u_l, f_l = _lerp(82.0, 22.0, ctr), _lerp(88.0, -72.0, ctr)
                u_r, f_r = _lerp(28.0, 48.0, ctr), _lerp(-98.0, -62.0, ctr)
        else:  # malla_grapple_clash
            tremble = math.sin(p * 32.0) * (3.6 * strike + 1.4 * follow)
            if not is_def:
                # Attacker (left) reaches rightward into center grapple lock
                u_l = _lerp(22.0, 32.0, coil) * (1.0 - strike) + (-44.0 + tremble) * strike
                f_l = _lerp(-96.0, -112.0, coil) * (1.0 - strike) + (-84.0 - tremble * 0.5) * strike
                u_r = _lerp(24.0, 10.0, coil) * (1.0 - strike) + (82.0 - tremble - 6.0 * follow) * strike
                f_r = _lerp(-92.0, -106.0, coil) * (1.0 - strike) + (102.0 + tremble * 0.5) * strike
            else:
                # Defender (right) reaches leftward into center grapple lock
                u_l = _lerp(24.0, 10.0, coil) * (1.0 - strike) + (82.0 + tremble - 6.0 * follow) * strike
                f_l = _lerp(-92.0, -106.0, coil) * (1.0 - strike) + (102.0 - tremble * 0.5) * strike
                u_r = _lerp(22.0, 32.0, coil) * (1.0 - strike) + (-44.0 - tremble) * strike
                f_r = _lerp(-96.0, -112.0, coil) * (1.0 - strike) + (-84.0 + tremble * 0.5) * strike
        foreshorten_scale = round(
            1.0 + 0.42 * strike * (1.0 - 0.35 * follow) if not is_def else 1.0 - 0.10 * recoil_factor,
            3,
        )
    elif vw in ("3/4", "high_angle_40", "birdseye_60"):
        hip_twist *= 1.28 if vw == "3/4" else 1.22
        lean *= 0.94 if vw == "3/4" else 0.84
        torso_lunge_deg *= 0.94 if vw == "3/4" else 0.78
        diagonal_depth = round(0.45 + 0.55 * strike, 3)

    # Exact forward-kinematic arm angles for side, 3/4, high_angle_40, and birdseye_60 rigs:
    # Compensated slightly upward (+104°..+114°) so forward torso lunge keeps fists/palms
    # punching straight across at chest/chin level rather than dipping downward!
    if vw in ("side", "3/4", "high_angle_40", "birdseye_60"):
        s_l = -1.0 * fc
        s_r = 1.0 * fc
        depth_l = 0.96 if vw in ("3/4", "high_angle_40", "birdseye_60") else 1.0
        if mv == "jab_cross_combo":
            if not is_def:
                jab_s = _bell(p, peak=0.31, width=0.11)
                cross_u = _clamp01((p - 0.31) / 0.23) if p <= _STAGE2_END else 1.0
                cross_s = _ease_out_quint(cross_u) if p <= _STAGE2_END else strike
                # Lead arm (L, near): fast high jab (+98°/+104°) -> tucks into tight cheek guard (+38°/+138°)
                ul_fwd = _lerp(32.0, 16.0, coil) * (1.0 - max(jab_s, cross_s)) + 98.0 * jab_s + 38.0 * cross_s * (1.0 - jab_s)
                fl_fwd = _lerp(126.0, 140.0, coil) * (1.0 - max(jab_s, cross_s)) + 104.0 * jab_s + 138.0 * cross_s * (1.0 - jab_s)
                # Rear arm (R, driving cross): deep rib coil (-74°) -> crisp lunge-compensated cross (+106°/+112°)
                ur_fwd = _lerp(24.0, -74.0, coil) * (1.0 - cross_s) + (106.0 - 18.0 * follow) * cross_s
                fr_fwd = _lerp(118.0, 18.0, coil) * (1.0 - cross_s) + (112.0 + 18.0 * follow) * cross_s
            else:
                hit = recoil_factor
                # Defender holds tight guard, snaps backward cleanly on contact
                ul_fwd = _lerp(46.0, 14.0, hit)
                fl_fwd = _lerp(134.0, 86.0, hit)
                ur_fwd = _lerp(36.0, -6.0, hit)
                fr_fwd = _lerp(128.0, 78.0, hit)
        elif mv == "divine_palm_strike":
            if not is_def:
                # Deep twin rib gather (-54°/-62°) -> lunge-compensated horizontal double-palm thrust (+104°/+110°)
                ul_fwd = _lerp(24.0, -54.0, coil) * (1.0 - strike) + (102.0 - 16.0 * follow) * strike
                fl_fwd = _lerp(116.0, 34.0, coil) * (1.0 - strike) + (108.0 + 16.0 * follow) * strike
                ur_fwd = _lerp(20.0, -62.0, coil) * (1.0 - strike) + (106.0 - 18.0 * follow) * strike
                fr_fwd = _lerp(112.0, 28.0, coil) * (1.0 - strike) + (112.0 + 16.0 * follow) * strike
            else:
                wave = recoil_factor
                ul_fwd, fl_fwd = _lerp(40.0, 8.0, wave), _lerp(128.0, 80.0, wave)
                ur_fwd, fr_fwd = _lerp(32.0, -8.0, wave), _lerp(120.0, 72.0, wave)
        elif mv == "rising_uppercut_launch":
            if not is_def:
                # Guard arm (L) tucked tight by jaw; Rear arm (R) drops deep (-64°) then drives skyward (+146°/+160°)
                ul_fwd = _lerp(38.0, 30.0, coil) * (1.0 - strike) + (40.0 - 6.0 * follow) * strike
                fl_fwd = _lerp(130.0, 140.0, coil) * (1.0 - strike) + (138.0 - 8.0 * follow) * strike
                ur_fwd = _lerp(16.0, -64.0, coil) * (1.0 - shoulder_snap) + (146.0 - 22.0 * follow) * shoulder_snap
                fr_fwd = _lerp(80.0, 10.0, coil) * (1.0 - shoulder_snap) + (160.0 - 18.0 * follow) * shoulder_snap
            else:
                launch = recoil_factor
                ul_fwd, fl_fwd = _lerp(38.0, 118.0, launch), _lerp(124.0, 148.0, launch)
                ur_fwd, fr_fwd = _lerp(30.0, 96.0, launch), _lerp(118.0, 134.0, launch)
        elif mv == "forearm_block_counter":
            if not is_def:
                # Stage 1: weighted high crossed-forearm parry (+62°/+148°); Stage 2: L holds parry while R snaps crisp counter (+94°/+100°)
                ul_fwd = _lerp(58.0, 68.0, coil) * (1.0 - strike) + (48.0 + 6.0 * follow) * strike
                fl_fwd = _lerp(140.0, 152.0, coil) * (1.0 - strike) + (140.0 + 4.0 * follow) * strike
                ur_fwd = _lerp(50.0, 62.0, coil) * (1.0 - shoulder_snap) + (106.0 - 20.0 * follow) * shoulder_snap
                fr_fwd = _lerp(136.0, 148.0, coil) * (1.0 - shoulder_snap) + (112.0 + 18.0 * follow) * shoulder_snap
            else:
                ctr = recoil_factor
                ul_fwd, fl_fwd = _lerp(90.0, 16.0, ctr), _lerp(98.0, 86.0, ctr)
                ur_fwd, fr_fwd = _lerp(36.0, -4.0, ctr), _lerp(122.0, 76.0, ctr)
        else:  # malla_grapple_clash
            tremble = math.sin(p * 32.0) * (3.8 * strike + 1.4 * follow)
            ul_fwd = _lerp(30.0, 14.0, coil) * (1.0 - strike) + (84.0 + tremble - 6.0 * follow) * strike
            fl_fwd = _lerp(110.0, 98.0, coil) * (1.0 - strike) + (106.0 - tremble * 0.5) * strike
            ur_fwd = _lerp(26.0, 10.0, coil) * (1.0 - strike) + (88.0 - tremble - 6.0 * follow) * strike
            fr_fwd = _lerp(108.0, 96.0, coil) * (1.0 - strike) + (110.0 + tremble * 0.5) * strike
        u_l = s_l * ul_fwd * depth_l
        f_l = s_l * max(ul_fwd + 6.0, fl_fwd) * depth_l
        u_r = s_r * ur_fwd
        f_r = s_r * max(ur_fwd + 6.0, fr_fwd)

    shin_l = round(-0.42 * l_hip + 0.35 * front_knee_bend, 2)
    shin_r = round(-0.35 * r_hip - 0.25 * rear_heel_pivot, 2)

    try:
        from crayon_human import Arm as _Arm

        arms_spec: List[Any] = [
            _Arm("L", upper=round(u_l, 2), fore=round(f_l, 2), hand=hand_l, hold=None),
            _Arm("R", upper=round(u_r, 2), fore=round(f_r, 2), hand=hand_r, hold=None),
        ]
    except Exception:
        arms_spec = [
            {"side": "L", "upper": round(u_l, 2), "fore": round(f_l, 2), "hand": hand_l, "hold": None},
            {"side": "R", "upper": round(u_r, 2), "fore": round(f_r, 2), "hand": hand_r, "hold": None},
        ]

    return {
        "move": mv,
        "phase": round(p, 4),
        "view": vw,
        "facing": fc,
        "role": "defender" if is_def else "attacker",
        "timing_stage": stage,
        "hide_hand_weapon": True,
        "unarmed": True,
        "keep_weapons": False,
        "arms": arms_spec,
        "arm_angles": {
            "L": (round(u_l, 2), round(f_l, 2)),
            "R": (round(u_r, 2), round(f_r, 2)),
        },
        "shoulder_l": round(u_l, 2),
        "elbow_l": round(f_l, 2),
        "shoulder_r": round(u_r, 2),
        "elbow_r": round(f_r, 2),
        "wrist_l": round(wrist_l, 2),
        "wrist_r": round(wrist_r, 2),
        "lean": round(lean, 2),
        "tilt": round(lean, 2),
        "torso_lunge_deg": round(torso_lunge_deg, 2),
        "hip_twist": round(hip_twist, 2),
        "shoulder_twist": round(hip_twist - counter_torque * 28.0 * fc, 2),
        "counter_torque_deg": round(counter_torque * 28.0 * fc, 2),
        "bob_dy": round(bob_dy, 2),
        "head_tilt": round(head_tilt, 2),
        "head_snap_deg": round(head_tilt if is_def else 0.0, 2),
        "head_nod_dy": round(head_nod_dy, 2),
        "camera_pitch_deg": 40.0 if vw == "high_angle_40" else (60.0 if vw == "birdseye_60" else 0.0),
        "l_hip": round(l_hip, 2),
        "r_hip": round(r_hip, 2),
        "front_knee_bend": round(front_knee_bend, 2),
        "rear_heel_pivot": round(rear_heel_pivot, 2),
        "recoil_dx": round(recoil_dx, 2),
        "squash_x": round(kin["def_squash_x"] if is_def else kin["squash_x"], 4),
        "stretch_y": round(kin["def_stretch_y"] if is_def else kin["stretch_y"], 4),
        "legs": {
            "L": {
                "thigh": round(l_hip, 2),
                "shin": shin_l,
                "knee_bend": round(front_knee_bend, 2),
            },
            "R": {
                "thigh": round(r_hip, 2),
                "shin": shin_r,
                "heel_pivot": round(rear_heel_pivot, 2),
            },
        },
        "kinematics": {
            "stage": stage,
            "coil": round(coil, 4),
            "strike": round(strike, 4),
            "hip_snap": round(hip_snap, 4),
            "shoulder_snap": round(shoulder_snap, 4),
            "weight_transfer": round(weight_transfer, 4),
            "follow": round(follow, 4),
            "smear_strength": round(smear_strength, 4),
            "impact_pulse": round(impact_pulse, 4),
            "impact_flash": round(impact_flash, 4),
            "shockwave_prog": round(kin["shockwave_prog"], 4),
            "recoil_factor": round(recoil_factor, 4),
            "hip_twist_deg": round(hip_twist, 2),
            "shoulder_twist_deg": round(hip_twist - counter_torque * 28.0 * fc, 2),
            "counter_torque_deg": round(counter_torque * 28.0 * fc, 2),
            "head_snap_deg": round(head_tilt if is_def else 0.0, 2),
            "camera_pitch_deg": 40.0 if vw == "high_angle_40" else (60.0 if vw == "birdseye_60" else 0.0),
            "step_12hz": kin["step_12hz"],
            "torso_lunge_deg": round(torso_lunge_deg, 2),
            "front_knee_bend_deg": round(front_knee_bend, 2),
            "rear_heel_pivot_deg": round(rear_heel_pivot, 2),
            "wrist_angle_l": round(wrist_l, 2),
            "wrist_angle_r": round(wrist_r, 2),
            "recoil_dx": round(recoil_dx, 2),
            "foreshorten_scale": foreshorten_scale,
            "diagonal_depth": diagonal_depth,
        },
        "expression": expr,
        "brow_dy": round(brow_dy, 2),
        "mouth": mouth,
        "mouth_open": round(mouth_open, 3),
        "eye_pop": round(eye_pop, 3),
        "gaze": (0.35 * fc if vw != "front" else 0.0, -0.05),
        "cloth_sway": round(cloth_sway, 2),
        "hair_sway": round(hair_sway, 2),
    }


# ---------------------------------------------------------------------------
# 2. HAND-DRAWN 2.5D WARM-CRAYON FX: fist_fight_fx_svg
# ---------------------------------------------------------------------------


def _starburst_path(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 8,
    rot_deg: float = 0.0,
    seed: int = 3,
) -> str:
    """Generate a hand-wobbled warm-crayon impact burst star path."""
    pts: List[str] = []
    step = math.pi / points
    rot = math.radians(rot_deg)
    for i in range(points * 2):
        ang = rot + i * step
        jitter = 0.86 + 0.28 * _hash01(i, seed)
        rad = (r_outer if i % 2 == 0 else r_inner) * jitter
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad
        pts.append(f"{'M' if i == 0 else 'L'}{_fmt(px)},{_fmt(py)}")
    pts.append("Z")
    return " ".join(pts)


def _anticipation_coil_fx(coil: float, sc: float, uid: str) -> str:
    """Subtle warm-crayon kinetic gather arcs during anticipation wind-up (`t = 0..0.24`)."""
    if coil <= 0.04:
        return ""
    parts: List[str] = []
    op = min(0.84, 0.28 + 0.56 * coil)
    for i, (r, a0, a1) in enumerate(((42.0, 126, 228), (64.0, 136, 220), (86.0, 146, 214))):
        rad = r * sc * (1.14 - 0.24 * coil)
        x0 = -48.0 * sc + math.cos(math.radians(a0)) * rad
        y0 = math.sin(math.radians(a0)) * rad
        x1 = -48.0 * sc + math.cos(math.radians(a1)) * rad
        y1 = math.sin(math.radians(a1)) * rad
        mx = -48.0 * sc - rad * 1.15
        col = AMBER_DEEP if i % 2 == 0 else INK
        parts.append(
            f'<path d="M{_fmt(x0)},{_fmt(y0)} Q{_fmt(mx)},0 {_fmt(x1)},{_fmt(y1)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt((2.5 - i*0.4)*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(13*sc)} {_fmt(7*sc)}" '
            f'opacity="{op*(1.0 - i*0.18):.2f}"/>'
        )
    parts.append(
        f'<circle cx="{_fmt(-52*sc)}" cy="{_fmt(4*sc)}" r="{_fmt((9 + 10*coil)*sc)}" '
        f'fill="{GOLD_LIGHT}" stroke="{SAFFRON}" stroke-width="{_fmt(1.8*sc)}" opacity="{0.50*coil:.2f}"/>'
    )
    return f'<g id="{uid}_coil">\n' + "\n".join(parts) + "\n</g>"


def _smear_arc_12hz_svg(
    kin: Dict[str, Any],
    sc: float,
    uid: str,
    grad_id: str,
    mode: str = "horizontal",
) -> str:
    """12 Hz on-twos warm-crayon motion-smear arc with dry-brush afterimage ribs.

    Quantizes arc curvature and dry-brush rib jitter to 12 Hz (`step_12hz`) so at 24fps
    every 2 frames hold a bold, hand-drawn anime smear silhouette.
    """
    smear = _sanitize_float(kin.get("smear_strength", 0.0))
    strike = _sanitize_float(kin.get("strike", 0.0))
    step_12 = int(_sanitize_float(kin.get("step_12hz", 6), 6.0))
    jit = _sanitize_float(kin.get("smear_12hz_jitter", 0.0))
    if smear <= 0.05 and strike <= 0.08:
        return ""

    reach = 0.30 + 0.70 * max(strike, smear * 0.85)
    op = max(0.14, min(0.96, 0.18 + 0.80 * max(smear, strike * 0.82)))
    wob_y = jit * 7.5 * sc
    parts: List[str] = []

    if mode == "uppercut":
        # Sleek knuckle-width upward bare-hand wind ribbon rising from crouch into fist apex (0, 0)
        # (Tight & restrained — zero heavy weapon-slash crescent clutter!)
        x_start = (-56.0 + jit * 4.0) * sc
        y_start = (138.0 * reach) * sc
        parts.append(
            f'<path d="M{_fmt(x_start)},{_fmt(y_start)} '
            f'C{_fmt((30.0 + jit*3.0)*sc)},{_fmt(98.0*sc*reach)} '
            f'{_fmt((44.0 - jit*2.5)*sc)},{_fmt(30.0*sc*reach)} {_fmt(2.0*sc)},{_fmt(-4.0*sc)} '
            f'C{_fmt(20.0*sc)},{_fmt(42.0*sc*reach)} {_fmt(6.0*sc)},{_fmt(92.0*sc*reach)} '
            f'{_fmt(x_start - 12.0*sc)},{_fmt(y_start - 12.0*sc)} Z" '
            f'fill="url(#{grad_id})" stroke="{AMBER_DEEP}" stroke-width="{_fmt(1.9*sc)}" '
            f'stroke-linejoin="round" opacity="{0.82*op:.2f}"/>'
        )
        # Inner warm-cream core highlight ribbon
        parts.append(
            f'<path d="M{_fmt(x_start + 18.0*sc)},{_fmt(y_start - 24.0*sc)} '
            f'Q{_fmt((40.0 + jit*3.5)*sc)},{_fmt(72.0*sc*reach)} {_fmt(0.0)},{_fmt(4.0*sc)}" '
            f'fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(4.6*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(24*sc)} {_fmt(7*sc)}" opacity="{0.88*op:.2f}"/>'
        )
        # 12 Hz stepped dry-brush afterimage ribs
        for rib_i in range(3):
            frac = 0.28 + rib_i * 0.24
            rx0 = (-62.0 + rib_i * 22.0 + jit * 3.0) * sc
            ry0 = (152.0 - rib_i * 42.0) * sc * reach
            rx1 = (26.0 + rib_i * 8.0) * sc
            ry1 = (118.0 - rib_i * 46.0) * sc * reach
            col = EMBER_VERMILION if (step_12 + rib_i) % 2 == 0 else AMBER_DEEP
            parts.append(
                f'<path d="M{_fmt(rx0)},{_fmt(ry0)} Q{_fmt((rx0+rx1)*0.55 + 12*sc)},{_fmt((ry0+ry1)*0.48)} '
                f'{_fmt(rx1)},{_fmt(ry1)}" fill="none" stroke="{col}" '
                f'stroke-width="{_fmt((2.4 - rib_i*0.35)*sc)}" stroke-linecap="round" '
                f'stroke-dasharray="{_fmt(15*sc)} {_fmt(6*sc)}" opacity="{(0.76 - frac*0.2)*op:.2f}"/>'
            )
    else:
        # Sleek knuckle-width bare-fist kinetic ribbon streaming directly into fist-impact (0, 0)
        # (Tight & restrained — zero wide blade/weapon-smear clutter!)
        tail_x = -(124.0 * reach) * sc
        arch_top = -(18.0 + 3.5 * jit) * sc * reach
        arch_bot = (16.0 - 3.0 * jit) * sc * reach
        parts.append(
            f'<path d="M{_fmt(tail_x)},{_fmt(5.0*sc + wob_y*0.25)} '
            f'Q{_fmt(tail_x * 0.42)},{_fmt(arch_top)} {_fmt(2.0*sc)},{_fmt(-1.5*sc)} '
            f'Q{_fmt(tail_x * 0.36)},{_fmt(arch_bot)} {_fmt(tail_x)},{_fmt(12.0*sc + wob_y*0.25)} Z" '
            f'fill="url(#{grad_id})" stroke="{AMBER_DEEP}" stroke-width="{_fmt(1.8*sc)}" '
            f'stroke-linejoin="round" opacity="{0.80*op:.2f}"/>'
        )
        # Inner bright butter-cream core whip line
        parts.append(
            f'<path d="M{_fmt(tail_x * 0.88)},{_fmt(12.0*sc + wob_y*0.3)} '
            f'Q{_fmt(tail_x * 0.38)},{_fmt(-12.0*sc*reach + wob_y*0.3)} {_fmt(2.0*sc)},{_fmt(-1.0*sc)}" '
            f'fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(4.2*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(26*sc)} {_fmt(8*sc)}" opacity="{0.86*op:.2f}"/>'
        )
        # 12 Hz on-twos stepped afterimage knuckle-arc contours trailing behind fist
        for rib_i in range(3):
            rx = tail_x * (0.24 + rib_i * 0.24) + jit * 4.5 * sc
            ry_span = (28.0 - rib_i * 5.0) * sc * reach
            col = EMBER_VERMILION if (step_12 + rib_i) % 2 == 0 else AMBER_DEEP
            parts.append(
                f'<path d="M{_fmt(rx - 10.0*sc)},{_fmt(-ry_span)} '
                f'Q{_fmt(rx + 14.0*sc)},{_fmt(wob_y*0.25)} {_fmt(rx - 8.0*sc)},{_fmt(ry_span)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((2.5 - rib_i*0.4)*sc)}" '
                f'stroke-linecap="round" stroke-dasharray="{_fmt(14*sc)} {_fmt(6*sc)}" '
                f'opacity="{(0.80 - rib_i*0.18)*op:.2f}"/>'
            )

    return f'<g id="{uid}_smear12">\n' + "\n".join(parts) + "\n</g>"


def _forearm_parry_sparks_svg(
    gx: float,
    gy: float,
    kin: Dict[str, Any],
    sc: float,
    uid: str,
    vw: str = "side",
) -> str:
    """Crisp forearm/elbow block parry sparks & deflection arc for `forearm_block_counter`."""
    coil = _sanitize_float(kin.get("coil", 0.0))
    strike = _sanitize_float(kin.get("strike", 0.0))
    step_12 = int(_sanitize_float(kin.get("step_12hz", 4), 4.0))
    jit = _sanitize_float(kin.get("smear_12hz_jitter", 0.0))

    # Visible through guard clash & early counter transition, crisp and directional
    parry_op = max(0.24, min(0.96, 0.94 - 0.42 * strike + 0.24 * coil))
    parts: List[str] = []

    # 1. Curved defensive forearm deflection shield arc
    if vw == "front":
        d_arc = f"M{_fmt(gx - 44*sc)},{_fmt(gy - 30*sc)} Q{_fmt(gx)},{_fmt(gy + 8*sc)} {_fmt(gx + 44*sc)},{_fmt(gy - 30*sc)}"
    else:
        d_arc = f"M{_fmt(gx - 16*sc)},{_fmt(gy - 58*sc)} Q{_fmt(gx + 26*sc)},{_fmt(gy)} {_fmt(gx - 12*sc)},{_fmt(gy + 58*sc)}"

    parts.append(
        f'<path d="{d_arc}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(8.2*sc)}" '
        f'stroke-linecap="round" opacity="{0.62*parry_op:.2f}"/>'
    )
    parts.append(
        f'<path d="{d_arc}" fill="none" stroke="{INK}" stroke-width="{_fmt(2.6*sc)}" '
        f'stroke-linecap="round" opacity="{0.86*parry_op:.2f}"/>'
    )
    parts.append(
        f'<path d="{d_arc}" fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(2.2*sc)}" '
        f'stroke-linecap="round" stroke-dasharray="{_fmt(18*sc)} {_fmt(8*sc)}" opacity="{0.90*parry_op:.2f}"/>'
    )

    # 2. Compact warm parry clash starburst at elbow/forearm contact
    px_c = gx + (0.0 if vw == "front" else 12.0 * sc)
    py_c = gy
    st_parry = _starburst_path(
        px_c, py_c, 26.0 * sc, 9.0 * sc, points=8, rot_deg=18.0 + step_12 * 14.0, seed=31
    )
    parts.append(
        f'<path d="{st_parry}" fill="{GOLD_LIGHT}" stroke="{EMBER_VERMILION}" '
        f'stroke-width="{_fmt(2.0*sc)}" stroke-linejoin="round" opacity="{0.92*parry_op:.2f}"/>'
    )
    st_inner = _starburst_path(
        px_c, py_c, 13.0 * sc, 4.8 * sc, points=6, rot_deg=6.0 - step_12 * 9.0, seed=35
    )
    parts.append(
        f'<path d="{st_inner}" fill="{WARM_CREAM}" stroke="{GOLD_BRIGHT}" '
        f'stroke-width="{_fmt(1.3*sc)}" stroke-linejoin="round" opacity="{0.95*parry_op:.2f}"/>'
    )

    # 3. Crisp directional parry spark shards & ember diamonds snapping off the forearm guard
    for i in range(8):
        ang = math.radians(-145.0 + i * 41.0 + jit * 8.0 + 10.0 * _hash01(i, 53))
        r0 = (16.0 + 5.0 * _hash01(i, 59)) * sc
        r1 = (44.0 + 26.0 * _hash01(i, 61)) * sc * (0.85 + 0.25 * (1.0 - strike * 0.5))
        x0, y0 = px_c + math.cos(ang) * r0, py_c + math.sin(ang) * r0
        x1, y1 = px_c + math.cos(ang) * r1, py_c + math.sin(ang) * r1
        # Mid-elbow chevron kink for lively hand-drawn spark energy
        xm = (x0 + x1) * 0.5 - math.sin(ang) * (5.5 if i % 2 == 0 else -5.5) * sc
        ym = (y0 + y1) * 0.5 + math.cos(ang) * (5.5 if i % 2 == 0 else -5.5) * sc
        col = VERMILION if i % 3 == 0 else (GOLD_LIGHT if i % 3 == 1 else EMBER_VERMILION)
        parts.append(
            f'<path d="M{_fmt(x0)},{_fmt(y0)} L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt((2.5 if i % 2 == 0 else 1.8)*sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.92*parry_op:.2f}"/>'
        )
        # Tiny diamond spark tip on alternating rays
        if i % 2 == 0:
            dr = 3.8 * sc
            parts.append(
                f'<polygon points="{_fmt(x1)},{_fmt(y1-dr)} {_fmt(x1+dr*0.7)},{_fmt(y1)} '
                f'{_fmt(x1)},{_fmt(y1+dr)} {_fmt(x1-dr*0.7)},{_fmt(y1)}" '
                f'fill="{WARM_CREAM}" stroke="{INK}" stroke-width="{_fmt(0.9*sc)}" '
                f'opacity="{0.90*parry_op:.2f}"/>'
            )

    return f'<g id="{uid}_parry">\n' + "\n".join(parts) + "\n</g>"


def _contact_flash_and_shockwave_svg(
    ix: float,
    iy: float,
    kin: Dict[str, Any],
    sc: float,
    uid: str,
    vw: str,
    seed: int = 7,
) -> str:
    """Crisp 1-2 frame warm-gold/vermilion impact flash + expanding shockwave rings at contact."""
    impact = kin["impact_pulse"]
    flash = kin["impact_flash"]
    sw_prog = kin["shockwave_prog"]
    if impact <= 0.03 and flash <= 0.03 and sw_prog <= 0.02:
        return ""

    parts: List[str] = []
    if vw == "birdseye_60":
        rx_m, ry_m = 1.36, 0.68
    elif vw == "high_angle_40":
        rx_m, ry_m = 1.22, 0.82
    elif vw == "front":
        rx_m, ry_m = 1.16, 1.00
    elif vw == "3/4":
        rx_m, ry_m = 1.04, 1.00
    else:
        rx_m, ry_m = 0.72, 1.00

    # 1. Expanding concentric knuckle-anchored shockwave rings (visible from contact through settle)
    if sw_prog > 0.01:
        ring_op = max(0.0, (1.0 - sw_prog * 0.82) * 0.94)
        for r_idx, (r_base, col_halo, col_ink, sw_w) in enumerate(
            (
                (34.0, GOLD_LIGHT, EMBER_VERMILION, 3.4),
                (58.0, BUTTER_CREAM, AMBER_DEEP, 2.6),
                (84.0, PARCHMENT, INK, 1.9),
            )
        ):
            r_cur = (r_base * (0.34 + 1.18 * _ease_out_cubic(sw_prog))) * sc
            dash = f' stroke-dasharray="{_fmt(18*sc)} {_fmt(8*sc)}"' if r_idx >= 1 else ""
            parts.append(
                f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(r_cur * rx_m)}" ry="{_fmt(r_cur * ry_m)}" '
                f'fill="none" stroke="{col_halo}" stroke-width="{_fmt((sw_w + 3.4)*sc)}" '
                f'opacity="{ring_op * (0.58 - r_idx*0.12):.2f}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(r_cur * rx_m)}" ry="{_fmt(r_cur * ry_m)}" '
                f'fill="none" stroke="{col_ink}" stroke-width="{_fmt(sw_w*sc)}"{dash} '
                f'stroke-linecap="round" opacity="{ring_op * (0.94 - r_idx*0.18):.2f}"/>'
            )

    # 2. Crisp 1-2 frame warm-gold / vermilion impact flash core + jagged contact starburst
    peak_s = max(flash, impact * 0.62)
    if peak_s > 0.05:
        r_glow = (36.0 + 24.0 * flash) * sc * peak_s
        parts.append(
            f'<circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(r_glow)}" '
            f'fill="url(#{uid}_flash_glow)" opacity="{min(0.96, 0.35 + 0.65*peak_s):.2f}"/>'
        )
        # Outer vermilion-edged impact star (sharp spike on 1-2 flash frames)
        st_out = _starburst_path(
            ix, iy, (40.0 + 20.0 * flash) * sc * peak_s, (13.0 + 6.0 * flash) * sc * peak_s,
            points=10, rot_deg=12.0 + sw_prog * 28.0, seed=seed,
        )
        st_mid = _starburst_path(
            ix, iy, (27.0 + 13.0 * flash) * sc * peak_s, (9.0 + 4.0 * flash) * sc * peak_s,
            points=8, rot_deg=29.0 - sw_prog * 18.0, seed=seed + 6,
        )
        parts.append(
            f'<path d="{st_out}" fill="{VERMILION}" stroke="{INK}" '
            f'stroke-width="{_fmt(2.2*sc)}" stroke-linejoin="round" opacity="{min(0.95, 0.25 + 0.72*flash + 0.30*impact):.2f}"/>'
        )
        parts.append(
            f'<path d="{st_mid}" fill="{GOLD_LIGHT}" stroke="{EMBER_VERMILION}" '
            f'stroke-width="{_fmt(2.0*sc)}" stroke-linejoin="round" opacity="{min(0.98, 0.38 + 0.62*peak_s):.2f}"/>'
        )
        # Warm-cream core flash diamond (strictly #fffaf0, never pure white)
        if flash > 0.12:
            st_core = _starburst_path(
                ix, iy, 17.0 * sc * flash, 6.0 * sc * flash, points=6, rot_deg=5.0, seed=seed + 11,
            )
            parts.append(
                f'<path d="{st_core}" fill="{WARM_CREAM}" stroke="{GOLD_BRIGHT}" '
                f'stroke-width="{_fmt(1.4*sc)}" stroke-linejoin="round" opacity="{min(0.98, flash):.2f}"/>'
            )

        # Flying warm spark shards radiating away from contact point
        for i in range(8):
            ang = math.radians(-155.0 + i * 44.0 + 12.0 * _hash01(i, seed + 19))
            r0 = (22.0 + 14.0 * sw_prog) * sc
            r1 = (54.0 + 52.0 * sw_prog + 18.0 * flash) * sc
            x0, y0 = ix + math.cos(ang) * r0, iy + math.sin(ang) * r0
            x1, y1 = ix + math.cos(ang) * r1, iy + math.sin(ang) * r1
            col = VERMILION if i % 3 == 0 else (GOLD_BRIGHT if i % 3 == 1 else INK)
            parts.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{col}" stroke-width="{_fmt((2.6 if i % 2 == 0 else 1.8)*sc)}" '
                f'stroke-linecap="round" opacity="{max(0.0, (0.92 - sw_prog*0.65)*peak_s):.2f}"/>'
            )

    return "\n".join(parts)


def _foreshortened_front_fist_fx(
    mv: str, p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str
) -> str:
    """Clean front-view kinetic shockwave, fist smear arc & 1-2 frame contact flash.

    Anchors directly at the striking hand's true contact point — ZERO disembodied
    floating hands pasted over the character's face.
    """
    coil = kin["coil"]
    strike = kin["strike"]
    smear = kin["smear_strength"]
    is_palm = mv == "divine_palm_strike"
    is_upper = mv == "rising_uppercut_launch"
    is_block = mv == "forearm_block_counter"
    is_grapple = mv == "malla_grapple_clash"

    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="55%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="42%" stop-color="{GOLD_LIGHT}" stop-opacity="0.82"/>',
        f'<stop offset="76%" stop-color="{EMBER_VERMILION}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_fsmear" x1="0%" y1="50%" x2="100%" y2="50%">',
        f'<stop offset="0%" stop-color="{SAFFRON}" stop-opacity="0.08"/>',
        f'<stop offset="45%" stop-color="{GOLD_LIGHT}" stop-opacity="0.78"/>',
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.94"/>',
        f'</linearGradient>',
        f'</defs>',
    ]

    if coil > 0.05:
        parts.append(_anticipation_coil_fx(coil, sc * 0.82, uid))

    # 1. 12 Hz on-twos warm-crayon foreshortened motion-smear arc trailing into contact (0, 0)
    if smear > 0.05 or strike > 0.08:
        parts.append(
            _smear_arc_12hz_svg(
                kin, sc * 0.92, uid, f"{uid}_fsmear", mode="uppercut" if is_upper else "horizontal"
            )
        )

    # 2. Converging warm-crayon perspective speed lines around contact point (never opaque over face)
    speed_op = max(0.12, min(0.80, 0.14 + 0.68 * smear))
    for i in range(12):
        ang = math.radians(i * (360.0 / 12.0) + 14.0 * _hash01(i, 7))
        r_in = (34.0 + 14.0 * _hash01(i, 13)) * sc
        r_out = (108.0 + 38.0 * _hash01(i, 19)) * sc * (0.68 + 0.36 * strike)
        x0, y0 = math.cos(ang) * r_in, math.sin(ang) * r_in
        x1, y1 = math.cos(ang) * r_out, math.sin(ang) * r_out
        col = EMBER_VERMILION if i % 3 == 0 else (OCHRE_WARM if i % 3 == 1 else INK)
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt((2.4 if i % 2 == 0 else 1.7)*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(18*sc)} {_fmt(9*sc)}" '
            f'opacity="{speed_op:.2f}"/>'
        )

    # 3. Extra palm-wave rings, forearm guard arc, or grapple boil lines
    if is_palm and strike > 0.12:
        for idx, (rr, col) in enumerate(((42.0, GOLD_LIGHT), (74.0, SAFFRON), (104.0, TEMPLE_GOLD))):
            rad = rr * sc * (0.62 + 0.55 * strike)
            parts.append(
                f'<ellipse cx="0" cy="0" rx="{_fmt(rad*1.12)}" ry="{_fmt(rad)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((3.6 - idx*0.7)*sc)}" '
                f'stroke-dasharray="{_fmt(20*sc)} {_fmt(8*sc)}" opacity="{0.78 - idx*0.14:.2f}"/>'
            )
    if is_block:
        parts.append(_forearm_parry_sparks_svg(0.0, -18.0 * sc, kin, sc * 0.95, uid, vw="front"))
    if is_grapple:
        for side in (-1, 1):
            jit = math.sin(p * 32.0 + side) * 4.0 * sc
            parts.append(
                f'<path d="M{_fmt(side*62*sc + jit)},{_fmt(-48*sc)} '
                f'Q{_fmt(side*84*sc - jit)},0 {_fmt(side*58*sc + jit)},{_fmt(48*sc)}" '
                f'fill="none" stroke="{EMBER_VERMILION}" stroke-width="{_fmt(2.8*sc)}" '
                f'stroke-linecap="round" opacity="0.82"/>'
            )

    # 4. Crisp 1-2 frame contact flash + shockwave rings right at (0, 0)
    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc, uid, "front", seed=17))

    inner = "\n".join(parts)
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1)">\n'
        f'{inner}\n'
        f'</g>'
    )


def _fx_jab_cross_combo(
    p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str, vw: str
) -> str:
    """Alternating bare-fist tapered punch smear arcs + directional streaks + 1-2 frame contact flash.

    Local origin `(0, 0)` is anchored directly at the real fist-to-target contact point!
    """
    if vw == "front":
        return _foreshortened_front_fist_fx("jab_cross_combo", p, kin, cx, cy, fc, sc, uid)

    coil = kin["coil"]
    strike = kin["strike"]
    smear = kin["smear_strength"]
    diag_rot = -10.0 if vw == "3/4" else 0.0

    parts: List[str] = [
        f'<defs>',
        f'<linearGradient id="{uid}_smear" x1="0%" y1="50%" x2="100%" y2="50%">',
        f'<stop offset="0%" stop-color="{SAFFRON}" stop-opacity="0.05"/>',
        f'<stop offset="40%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.72"/>',
        f'<stop offset="82%" stop-color="{BUTTER_CREAM}" stop-opacity="0.92"/>',
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'</linearGradient>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.86"/>',
        f'<stop offset="82%" stop-color="{EMBER_VERMILION}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    if coil > 0.05:
        parts.append(_anticipation_coil_fx(coil, sc, uid))

    # Tapered warm-crayon punch smear ribbons trailing behind the fist into contact origin (0, 0)
    reach = 0.25 + 0.75 * strike
    smear_op = max(0.08, min(0.95, 0.10 + 0.88 * smear))
    tail_x = -(152.0 * reach) * sc

    # Upper lead jab smear trail
    parts.append(
        f'<path d="M{_fmt(tail_x * 0.85)},{_fmt(-28*sc)} '
        f'Q{_fmt(tail_x * 0.35)},{_fmt(-48*sc*reach)} {_fmt(-6*sc)},{_fmt(-16*sc)} '
        f'Q{_fmt(tail_x * 0.32)},{_fmt(-8*sc*reach)} {_fmt(tail_x * 0.85)},{_fmt(-20*sc)} Z" '
        f'fill="url(#{uid}_smear)" stroke="{AMBER_DEEP}" stroke-width="{_fmt(2.1*sc)}" '
        f'stroke-linejoin="round" opacity="{0.76*smear_op:.2f}"/>'
    )

    # Primary driving cross 12 Hz on-twos warm-crayon smear arc into contact (0, 0)
    parts.append(_smear_arc_12hz_svg(kin, sc, uid, f"{uid}_smear", mode="horizontal"))

    # Crayon directional speed streaks trailing behind the fist
    for i, (sy, sx0, sx1) in enumerate(
        ((-42, -162, -12), (-10, -176, -4), (24, -152, -8), (48, -124, -18))
    ):
        col = EMBER_VERMILION if i % 2 == 0 else INK
        sw = (2.4 if i % 2 == 0 else 1.8) * sc
        parts.append(
            f'<line x1="{_fmt(sx0*sc*reach)}" y1="{_fmt(sy*sc)}" '
            f'x2="{_fmt(sx1*sc)}" y2="{_fmt((sy-3)*sc)}" '
            f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(20*sc)} {_fmt(9*sc)}" opacity="{0.76*smear_op:.2f}"/>'
        )

    # Crisp 1-2 frame warm-gold/vermilion impact flash + expanding shockwave rings at real contact (0, 0)
    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc, uid, vw, seed=7))

    inner = "\n".join(parts)
    rot_str = f" rotate({_fmt(diag_rot)})" if abs(diag_rot) > 0.1 else ""
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1){rot_str}">\n'
        f'{inner}\n'
        f'</g>'
    )


def _fx_divine_palm_strike(
    p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str, vw: str
) -> str:
    """Open-palm shockwave thrust with concentric parchment-gold air-pressure rings & contact flash."""
    if vw == "front":
        return _foreshortened_front_fist_fx("divine_palm_strike", p, kin, cx, cy, fc, sc, uid)

    coil = kin["coil"]
    strike = kin["strike"]
    follow = kin["follow"]
    smear = kin["smear_strength"]
    diag_rot = -9.0 if vw == "3/4" else 0.0

    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_palm" cx="35%" cy="50%" r="65%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.95"/>',
        f'<stop offset="45%" stop-color="{GOLD_LIGHT}" stop-opacity="0.78"/>',
        f'<stop offset="80%" stop-color="{SAFFRON}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{AMBER_DEEP}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.86"/>',
        f'<stop offset="82%" stop-color="{EMBER_VERMILION}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    if coil > 0.05:
        parts.append(_anticipation_coil_fx(coil, sc, uid))

    expand = 0.25 + 0.75 * strike + 0.18 * follow
    op_wave = max(0.18, min(0.95, 0.22 + 0.76 * max(strike, smear)))

    parts.append(
        f'<ellipse cx="{_fmt(-18*sc)}" cy="0" rx="{_fmt(76*sc*expand)}" ry="{_fmt(84*sc*expand)}" '
        f'fill="url(#{uid}_palm)" opacity="{0.86*op_wave:.2f}"/>'
    )

    rx_mult = 1.22 if vw == "3/4" else 1.0
    ring_specs = (
        (-16.0, 22.0, 54.0, GOLD_LIGHT, AMBER_DEEP, 3.4, 0.92),
        (20.0, 32.0, 82.0, BUTTER_CREAM, SAFFRON, 3.8, 0.86),
        (64.0, 42.0, 108.0, PARCHMENT, TEMPLE_GOLD, 3.1, 0.74),
        (106.0, 48.0, 128.0, WARM_CREAM, INK, 2.2, 0.56),
    )
    for idx, (ox, rx, ry, fill_col, stroke_col, sw, op) in enumerate(ring_specs):
        x_pos = ox * sc * expand
        r_x = rx * rx_mult * sc * (0.60 + 0.42 * expand)
        r_y = ry * sc * (0.60 + 0.42 * expand)
        parts.append(
            f'<ellipse cx="{_fmt(x_pos)}" cy="0" rx="{_fmt(r_x)}" ry="{_fmt(r_y)}" '
            f'fill="none" stroke="{fill_col}" stroke-width="{_fmt((sw+3.8)*sc)}" '
            f'opacity="{op*op_wave*0.62:.2f}"/>'
        )
        dash = f' stroke-dasharray="{_fmt(22*sc)} {_fmt(9*sc)}"' if idx >= 2 else ""
        parts.append(
            f'<ellipse cx="{_fmt(x_pos)}" cy="0" rx="{_fmt(r_x)}" ry="{_fmt(r_y)}" '
            f'fill="none" stroke="{stroke_col}" stroke-width="{_fmt(sw*sc)}"{dash} '
            f'stroke-linecap="round" opacity="{op*op_wave:.2f}"/>'
        )

    for i, ang_deg in enumerate((-30, -16, -5, 5, 16, 30)):
        ang = math.radians(ang_deg)
        r0 = (14.0 + 8.0 * _hash01(i, 5)) * sc
        r1 = (116.0 + 32.0 * _hash01(i, 9)) * sc * expand
        x0, y0 = -14.0 * sc + math.cos(ang) * r0, math.sin(ang) * r0
        x1, y1 = -14.0 * sc + math.cos(ang) * r1, math.sin(ang) * r1
        col = TEMPLE_GOLD if i % 2 == 0 else INK
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt(2.3*sc)}" stroke-linecap="round" opacity="{0.74*op_wave:.2f}"/>'
        )

    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc * 0.92, uid, vw, seed=21))

    inner = "\n".join(parts)
    rot_str = f" rotate({_fmt(diag_rot)})" if abs(diag_rot) > 0.1 else ""
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1){rot_str}">\n'
        f'{inner}\n'
        f'</g>'
    )


def _fx_rising_uppercut_launch(
    p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str, vw: str
) -> str:
    """Explosive upward fist launch with curling saffron-ochre smear arc & contact flash at fist apex."""
    if vw == "front":
        return _foreshortened_front_fist_fx("rising_uppercut_launch", p, kin, cx, cy, fc, sc, uid)

    coil = kin["coil"]
    strike = kin["strike"]
    smear = kin["smear_strength"]
    diag_rot = -8.0 if vw == "3/4" else 0.0

    parts: List[str] = [
        f'<defs>',
        f'<linearGradient id="{uid}_up" x1="20%" y1="100%" x2="80%" y2="0%">',
        f'<stop offset="0%" stop-color="{EMBER_VERMILION}" stop-opacity="0.14"/>',
        f'<stop offset="40%" stop-color="{SAFFRON}" stop-opacity="0.82"/>',
        f'<stop offset="78%" stop-color="{GOLD_LIGHT}" stop-opacity="0.94"/>',
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>',
        f'</linearGradient>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.86"/>',
        f'<stop offset="82%" stop-color="{EMBER_VERMILION}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    if coil > 0.05:
        parts.append(_anticipation_coil_fx(coil, sc, uid))

    lift = 0.25 + 0.75 * strike
    op_arc = max(0.14, min(0.95, 0.14 + 0.84 * max(strike, smear)))

    # 12 Hz on-twos sweeping saffron-ochre C-arc rising from low crouch into fist apex (0, 0)
    parts.append(_smear_arc_12hz_svg(kin, sc, uid, f"{uid}_up", mode="uppercut"))

    # Vertical rising speed streaks flanking the uppercut arc
    for i, (sx, y0, y1) in enumerate(
        ((-48, 152, -16), (-16, 164, -36), (22, 138, -42), (52, 108, -24))
    ):
        col = VERMILION if i % 2 == 0 else OCHRE_WARM
        parts.append(
            f'<line x1="{_fmt(sx*sc)}" y1="{_fmt(y0*sc*lift)}" '
            f'x2="{_fmt((sx+10)*sc)}" y2="{_fmt(y1*sc*lift)}" '
            f'stroke="{col}" stroke-width="{_fmt((2.5 if i == 2 else 1.9)*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(22*sc)} {_fmt(10*sc)}" opacity="{0.80*op_arc:.2f}"/>'
        )

    # Crisp 1-2 frame impact flash + shockwave right at uppercut contact apex (0, 0)
    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc, uid, vw, seed=19))

    inner = "\n".join(parts)
    rot_str = f" rotate({_fmt(diag_rot)})" if abs(diag_rot) > 0.1 else ""
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1){rot_str}">\n'
        f'{inner}\n'
        f'</g>'
    )


def _fx_forearm_block_counter(
    p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str, vw: str
) -> str:
    """Crossed-forearm defensive clash sparks transitioning into a sharp counter-punch smear & flash."""
    if vw == "front":
        return _foreshortened_front_fist_fx("forearm_block_counter", p, kin, cx, cy, fc, sc, uid)

    coil = kin["coil"]
    strike = kin["strike"]
    smear = kin["smear_strength"]
    diag_rot = -9.0 if vw == "3/4" else 0.0

    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_blk" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.82"/>',
        f'<stop offset="100%" stop-color="{EMBER_VERMILION}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.86"/>',
        f'<stop offset="82%" stop-color="{EMBER_VERMILION}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_ctr" x1="0%" y1="50%" x2="100%" y2="50%">',
        f'<stop offset="0%" stop-color="{SAFFRON}" stop-opacity="0.06"/>',
        f'<stop offset="50%" stop-color="{GOLD_LIGHT}" stop-opacity="0.84"/>',
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'</linearGradient>',
        f'</defs>',
    ]

    # Crisp forearm/elbow block parry sparks & deflection arc
    gx, gy = -44.0 * sc, -4.0 * sc
    parts.append(_forearm_parry_sparks_svg(gx, gy, kin, sc, uid, vw=vw))

    # 12 Hz on-twos counter-punch thrust smear driving into contact origin (0, 0)
    if strike > 0.05 or smear > 0.06:
        parts.append(_smear_arc_12hz_svg(kin, sc * 0.92, uid, f"{uid}_ctr", mode="horizontal"))

    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc, uid, vw, seed=37))

    inner = "\n".join(parts)
    rot_str = f" rotate({_fmt(diag_rot)})" if abs(diag_rot) > 0.1 else ""
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1){rot_str}">\n'
        f'{inner}\n'
        f'</g>'
    )


def _fx_malla_grapple_clash(
    p: float, kin: Dict[str, Any], cx: float, cy: float, fc: int, sc: float, uid: str, vw: str
) -> str:
    """Classic Indian Malla-Yuddha grapple/shoulder clash with trembling boil lines & contact flash."""
    if vw == "front":
        return _foreshortened_front_fist_fx("malla_grapple_clash", p, kin, cx, cy, fc, sc, uid)

    coil = kin["coil"]
    strike = kin["strike"]
    diag_rot = -7.0 if vw == "3/4" else 0.0

    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_flash_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>',
        f'<stop offset="48%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.80"/>',
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'<radialGradient id="{uid}_dust" cx="50%" cy="65%" r="55%">',
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.86"/>',
        f'<stop offset="65%" stop-color="{DUST_WARM}" stop-opacity="0.66"/>',
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    if coil > 0.05:
        parts.append(_anticipation_coil_fx(coil, sc, uid))

    # 1. Central collision flash + shockwave rings
    parts.append(_contact_flash_and_shockwave_svg(0.0, 0.0, kin, sc, uid, vw, seed=43))

    # 2. Trembling hand-boil kinetic jitter arcs framing both sides of the locked grapple
    for side in (-1, 1):
        for ring in range(3):
            ox = side * (48.0 + ring * 18.0) * sc
            jit = (math.sin(p * 32.0 + ring * 1.9 + side) * 4.2) * sc
            ry = (46.0 + ring * 15.0) * sc
            col = INK if ring % 2 == 0 else EMBER_VERMILION
            parts.append(
                f'<path d="M{_fmt(ox + jit)},{_fmt(-ry)} '
                f'Q{_fmt(ox + side*18*sc - jit)},{_fmt(-6*sc)} '
                f'{_fmt(ox + jit*0.8)},{_fmt(ry*0.72)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((2.5 - ring*0.4)*sc)}" '
                f'stroke-linecap="round" opacity="{(0.82 - ring*0.14)*(0.4 + 0.6*strike):.2f}"/>'
            )

    # 3. Isometric radial grapple-pressure ticks (grounded akhada dust is rendered at foot_y with scale <= 0.65)
    for t_idx in range(6):
        ang = math.radians(-150.0 + t_idx * 60.0 + 10.0 * _sanitize_float(kin.get("smear_12hz_jitter", 0.0)))
        r0, r1 = 36.0 * sc, 62.0 * sc
        parts.append(
            f'<line x1="{_fmt(math.cos(ang)*r0)}" y1="{_fmt(math.sin(ang)*r0)}" '
            f'x2="{_fmt(math.cos(ang)*r1)}" y2="{_fmt(math.sin(ang)*r1)}" '
            f'stroke="{AMBER_DEEP if t_idx % 2 == 0 else INK}" stroke-width="{_fmt(2.2*sc)}" '
            f'stroke-linecap="round" opacity="{0.68*(0.4 + 0.6*strike):.2f}"/>'
        )

    inner = "\n".join(parts)
    rot_str = f" rotate({_fmt(diag_rot)})" if abs(diag_rot) > 0.1 else ""
    return (
        f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({fc},1){rot_str}">\n'
        f'{inner}\n'
        f'</g>'
    )


def _attacker_foot_dust_svg(
    ax: float,
    foot_y: float,
    kin: Dict[str, Any],
    sc: float,
    uid: str,
    w: int = 1080,
    h: int = 1400,
) -> str:
    """Grounded warm akhada clay push-off dust puffs & pebbles under the attacker's pivoting feet."""
    coil = _sanitize_float(kin.get("coil", 0.0))
    snap = _sanitize_float(kin.get("hip_snap", kin.get("strike", 0.0)))
    sc = min(_FOOT_DUST_MAX_SCALE, max(0.10, _sanitize_float(sc, 0.45)))
    drive = max(coil * 0.72, snap)
    if drive <= 0.08:
        return ""
    op = min(0.76, 0.18 + 0.56 * drive)
    margin = max(18.0, 22.0 * sc)
    parts: List[str] = []
    # Rear-heel push-off dust wisps kicking backward (-X) from the planted foot
    for idx, (dx, dy, rx, ry, col) in enumerate(
        (
            (-42.0, -4.0, 22.0, 10.0, DUST_WARM),
            (-20.0, -8.0, 28.0, 13.0, DUST_LIGHT),
            (6.0, -2.0, 20.0, 9.0, DUST_WARM),
        )
    ):
        px = max(margin, min(w - margin, ax + dx * sc * (0.55 + 0.52 * drive)))
        py = max(margin, min(h - 10.0, foot_y + dy * sc))
        erx = rx * sc * (0.55 + 0.50 * drive)
        ery = ry * sc * (0.55 + 0.42 * drive)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
            f'fill="{col}" stroke="{UMBER_INK}" stroke-width="{_fmt(1.3*sc)}" '
            f'stroke-dasharray="{_fmt(9*sc)} {_fmt(5*sc)}" opacity="{op*(1.0 - idx*0.14):.2f}"/>'
        )
    # Crisp directional pivot-skid streaks & tiny earth pebbles behind rear heel
    for p_idx, (pdx, pdy, pr) in enumerate(((-58.0, -14.0, 3.2), (-46.0, -20.0, 2.5), (-32.0, -16.0, 2.8))):
        px = max(margin, min(w - margin, ax + pdx * sc * (0.60 + 0.48 * drive)))
        py = max(margin, min(h - 10.0, foot_y + pdy * sc * (0.50 + 0.55 * drive)))
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr * sc)}" '
            f'fill="{CLAY_SHADE}" stroke="{UMBER_INK}" stroke-width="{_fmt(0.9*sc)}" '
            f'opacity="{op*(0.85 - p_idx*0.14):.2f}"/>'
        )
    skid_x0 = max(margin, min(w - margin, ax - 54.0 * sc * drive))
    skid_x1 = max(margin, min(w - margin, ax - 6.0 * sc))
    skid_y = max(margin, min(h - 8.0, foot_y + 2.0 * sc))
    parts.append(
        f'<line x1="{_fmt(skid_x0)}" y1="{_fmt(skid_y)}" x2="{_fmt(skid_x1)}" y2="{_fmt(skid_y)}" '
        f'stroke="{EARTH_UMBER}" stroke-width="{_fmt(2.0*sc)}" stroke-linecap="round" '
        f'stroke-dasharray="{_fmt(11*sc)} {_fmt(6*sc)}" opacity="{op*0.75:.2f}"/>'
    )
    return f'<g id="{uid}_adust">\n' + "\n".join(parts) + "\n</g>"


def _defender_recoil_dust_svg(
    bx: float,
    foot_y: float,
    recoil_factor: float,
    sc: float,
    uid: str,
    w: int = 1080,
    h: int = 1400,
) -> str:
    """Warm akhada earth dust puffs & skid trails kicked up under the defender's sliding feet."""
    sc = min(_FOOT_DUST_MAX_SCALE, max(0.10, _sanitize_float(sc, 0.45)))
    recoil_factor = _clamp01(_sanitize_float(recoil_factor, 0.0))
    if recoil_factor <= 0.06:
        return ""
    op = min(0.78, 0.20 + 0.56 * recoil_factor)
    margin = max(18.0, 24.0 * sc)
    parts: List[str] = []
    for idx, (dx, dy, rx, ry, col) in enumerate(
        (
            (-42.0, -5.0, 28.0, 13.0, DUST_WARM),
            (-14.0, -10.0, 38.0, 17.0, DUST_LIGHT),
            (18.0, -4.0, 28.0, 12.0, DUST_WARM),
            (38.0, -11.0, 22.0, 10.0, DUST_LIGHT),
        )
    ):
        px = max(margin, min(w - margin, bx + dx * sc * (0.62 + 0.48 * recoil_factor)))
        py = max(margin, min(h - 10.0, foot_y + dy * sc))
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" '
            f'rx="{_fmt(rx * sc * (0.58 + 0.56 * recoil_factor))}" '
            f'ry="{_fmt(ry * sc * (0.58 + 0.46 * recoil_factor))}" '
            f'fill="{col}" stroke="{UMBER_INK}" stroke-width="{_fmt(1.4*sc)}" '
            f'stroke-dasharray="{_fmt(10*sc)} {_fmt(6*sc)}" opacity="{op*(1.0 - idx*0.12):.2f}"/>'
        )
    # Grounded slide-skid lines & kicked clay pebbles along the akhada earth
    sk0 = max(margin, min(w - margin, bx - 64.0 * sc * recoil_factor))
    sk1 = max(margin, min(w - margin, bx + 18.0 * sc))
    sky = max(margin, min(h - 8.0, foot_y + 2.5 * sc))
    parts.append(
        f'<line x1="{_fmt(sk0)}" y1="{_fmt(sky)}" x2="{_fmt(sk1)}" y2="{_fmt(sky)}" '
        f'stroke="{EARTH_UMBER}" stroke-width="{_fmt(2.2*sc)}" stroke-linecap="round" '
        f'stroke-dasharray="{_fmt(14*sc)} {_fmt(7*sc)}" opacity="{op*0.78:.2f}"/>'
    )
    for p_idx, (pdx, pdy, pr) in enumerate(((-52.0, -18.0, 3.0), (28.0, -22.0, 2.8), (46.0, -16.0, 2.4))):
        px = max(margin, min(w - margin, bx + pdx * sc * (0.60 + 0.48 * recoil_factor)))
        py = max(margin, min(h - 10.0, foot_y + pdy * sc * (0.55 + 0.50 * recoil_factor)))
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr * sc)}" '
            f'fill="{CLAY_SHADE}" stroke="{UMBER_INK}" stroke-width="{_fmt(0.9*sc)}" '
            f'opacity="{op*(0.84 - p_idx*0.14):.2f}"/>'
        )
    return f'<g id="{uid}_rdust">\n' + "\n".join(parts) + "\n</g>"


def fist_fight_fx_svg(
    move: str,
    phase: float,
    cx: float,
    cy: float,
    facing: int = 1,
    scale: float = 1.0,
    uid: Optional[str] = None,
    view: str = "side",
) -> str:
    """Render hand-drawn 2.5D warm-crayon bare-hand combat FX as an SVG `<g>` fragment.

    Supports full `"front"`, `"3/4"`, and `"side"` view parity (`"3-4"` / `"three_quarter"`
    normalized to `"3/4"`), anchored directly at real fist-to-target contact `(cx, cy)`.
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    x = _sanitize_float(cx, default=540.0)
    y = _sanitize_float(cy, default=700.0)
    fc = _norm_facing(facing)
    sc = max(0.1, min(5.0, _sanitize_float(scale, default=1.0)))
    tag = _clean_uid(uid, prefix="ffx")
    kin = _kinematic_3stage(p)

    if mv == "jab_cross_combo":
        return _fx_jab_cross_combo(p, kin, x, y, fc, sc, tag, vw)
    if mv == "divine_palm_strike":
        return _fx_divine_palm_strike(p, kin, x, y, fc, sc, tag, vw)
    if mv == "rising_uppercut_launch":
        return _fx_rising_uppercut_launch(p, kin, x, y, fc, sc, tag, vw)
    if mv == "forearm_block_counter":
        return _fx_forearm_block_counter(p, kin, x, y, fc, sc, tag, vw)
    return _fx_malla_grapple_clash(p, kin, x, y, fc, sc, tag, vw)


# ---------------------------------------------------------------------------
# 3. CHARACTER RESOLUTION, EXACT FIST FK & SAFE PLACEMENT
# ---------------------------------------------------------------------------


_PANDAVA_INDEX: Dict[str, int] = {
    "nakula": 3,
    "sahadeva": 4,
}

_CANON_WARRIOR_ALIASES: Dict[str, str] = {
    "bheem": "bhima",
    "bhimasena": "bhima",
    "veerabhadra": "virabhadra",
    "veer_bhadra": "virabhadra",
    "vira_bhadra": "virabhadra",
    "asura": "asura_warrior",
    "asura_soldier": "asura_warrior",
    "danava": "asura_warrior",
    "daitya": "asura_warrior",
    "rakshasa": "asura_warrior",
    "yudhishtira": "yudhishthira",
    "arjun": "arjuna",
    "mahishasura": "mahisha",
    "mahish": "mahisha",
    "mahabali": "bali",
    "raavana": "ravana",
    "raavan": "ravana",
    "ram": "rama",
    "shree_rama": "rama",
    "sri_rama": "rama",
    "bajrangbali": "hanuman",
    "maruti": "hanuman",
    "mahadeva": "shiva",
    "shankar": "shiva",
    "maa_durga": "durga",
    "devi_durga": "durga",
    "maa_kali": "kali",
    "devi_kali": "kali",
}


def _ensure_unarmed(
    char_obj: Any,
    pose_dict: Optional[Dict[str, Any]] = None,
    view: str = "side",
    facing: int = 1,
) -> None:
    """Guarantee every arm on a Figure or MultiHead is cleanly bare-handed and martially posed.

    For multi-arm deities (Durga, Shiva, Chandika, Kali), extra arms (`arms[2:]`) are
    choreographed into coordinated forward martial guard / multi-arm strike fans aligned
    with `facing` so zero arms flail awkwardly backward behind the spine.
    """
    vw = _norm_view(view)
    fc = _norm_facing(facing)
    mv = _norm_move((pose_dict or {}).get("move", "jab_cross_combo"))
    kin = (pose_dict or {}).get("kinematics", {})
    strike = _sanitize_float(kin.get("strike", 0.5), 0.5)
    coil = _sanitize_float(kin.get("coil", 0.0), 0.0)
    is_def = str((pose_dict or {}).get("role", "attacker")).strip().lower() == "defender"
    pref_hand = "open" if mv == "divine_palm_strike" else ("grip" if mv == "malla_grapple_clash" else "fist")

    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for t in targets:
        arms = getattr(t, "arms", None)
        if not isinstance(arms, (list, tuple)):
            continue
        for idx, arm in enumerate(arms):
            if hasattr(arm, "hold"):
                arm.hold = None
            if getattr(arm, "hand", None) in (None, "hold", "rest", "namaste", "dhyana"):
                arm.hand = pref_hand
            # Choreograph extra arms (index >= 2) into forward-facing martial multi-arm strikes/guards
            if idx >= 2 and hasattr(arm, "upper") and hasattr(arm, "fore") and hasattr(arm, "sd"):
                tier = (idx - 2) // 2  # 0, 1, 2...
                sd = int(getattr(arm, "sd", 1))
                arm.hand = pref_hand if (idx % 2 == 1) else "open"
                if vw in ("side", "3/4", "high_angle_40", "birdseye_60"):
                    # Keep extra arms fanned cleanly FORWARD (+36°..+126°), never sticking behind the back!
                    base_u = (62.0 + tier * 20.0 + 26.0 * strike - 14.0 * coil) if not is_def else (44.0 + tier * 16.0)
                    base_f = min(158.0, base_u + (32.0 if idx % 2 == 0 else 14.0))
                    s_sgn = float(sd) * float(fc)
                    arm.upper = round(s_sgn * base_u, 2)
                    arm.fore = round(s_sgn * max(base_u + 8.0, base_f), 2)
                else:
                    # Front view: crisp symmetrical martial fan slightly raised, clear of face
                    fan_u = 48.0 + tier * 24.0 + 14.0 * strike
                    fan_f = fan_u + 26.0
                    arm.upper = round(fan_u, 2)
                    arm.fore = round(fan_f, 2)
        if len(arms) > 2:
            layers_dict = getattr(t, "layers", None)
            if isinstance(layers_dict, dict):
                for _lk in ("arms", "arms_back", "hands"):
                    if _lk in layers_dict and isinstance(layers_dict[_lk], list):
                        layers_dict[_lk].clear()
                t_vw = str(getattr(t, "view", vw)).strip().lower()
                if t_vw == "side" and callable(getattr(t, "_arms_side", None)):
                    t._arms_side()
                elif t_vw in ("three_quarter", "3/4", "3-4") and callable(getattr(t, "_arms_tq", None)):
                    t._arms_tq()
                elif callable(getattr(t, "_arms", None)):
                    t._arms()



_MULTI_ARM_DEITIES = frozenset({
    "shiva", "mahadeva", "shankar",
    "virabhadra", "veerabhadra", "veer_bhadra", "vira_bhadra",
    "durga", "maa_durga", "devi_durga",
    "chandika", "kali", "maa_kali", "devi_kali",
    "vishnu", "brahma", "ganesha", "kartikeya",
    "ravana", "raavana", "raavan",
})


def _retract_extra_arms_on_character(
    char_obj: Any,
    retract_t: float = 1.0,
    view: str = "side",
    facing: int = 1,
) -> int:
    """Smoothly retract non-essential extra arms (`arms[2:]`) into the shoulders for Malla-Yuddha.

    - `retract_t = 0.0` : extra arms remain fully extended.
    - `0.0 < retract_t < 0.88` : extra arms smoothly shrink (`ul`/`fl`) and fold inward
      toward the shoulder socket while warm-gold shimmer motes bloom around them.
    - `retract_t >= 0.88` : extra arms finish dissolving and are cleanly removed so only
      the 2 primary bare-hand combat arms remain.

    Returns the total number of extra arms found across the character rig.
    """
    rt_raw = _sanitize_phase(retract_t, default=1.0)
    rt = _smoothstep(rt_raw)
    total_extra = 0

    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for t in targets:
        arms = getattr(t, "arms", None)
        if not isinstance(arms, (list, tuple)) or len(arms) <= 2:
            continue
        extra_cnt = len(arms) - 2
        total_extra += extra_cnt
        if rt <= 0.001:
            continue
        if rt >= 0.88:
            t.arms = list(arms[:2])
        else:
            keep = list(arms[:2])
            retracting = list(arms[2:])
            for arm in retracting:
                if hasattr(arm, "hold"):
                    arm.hold = None
                if hasattr(arm, "ul"):
                    base_ul = _sanitize_float(getattr(arm, "ul", 200.0), 200.0)
                    arm.ul = round(max(10.0, base_ul * (1.0 - 0.88 * rt)), 2)
                if hasattr(arm, "fl"):
                    base_fl = _sanitize_float(getattr(arm, "fl", 198.0), 198.0)
                    arm.fl = round(max(8.0, base_fl * (1.0 - 0.92 * rt)), 2)
                if hasattr(arm, "upper"):
                    arm.upper = round(_sanitize_float(arm.upper, 0.0) * (1.0 - 0.65 * rt), 2)
                if hasattr(arm, "fore"):
                    arm.fore = round(_sanitize_float(arm.fore, 0.0) * (1.0 - 0.72 * rt), 2)
                if hasattr(arm, "dy"):
                    arm.dy = round(_sanitize_float(arm.dy, 0.0) * (1.0 - rt), 2)
            t.arms = keep + retracting

        # Rebuild rendered arm layers on Figure so retracted / trimmed arms take effect immediately
        layers_dict = getattr(t, "layers", None)
        if isinstance(layers_dict, dict):
            if "arms" in layers_dict and isinstance(layers_dict["arms"], list):
                layers_dict["arms"].clear()
            if "arms_back" in layers_dict and isinstance(layers_dict["arms_back"], list):
                layers_dict["arms_back"].clear()
            if "hands" in layers_dict and isinstance(layers_dict["hands"], list):
                layers_dict["hands"].clear()
            t_vw = str(getattr(t, "view", view)).strip().lower()
            if t_vw == "side" and callable(getattr(t, "_arms_side", None)):
                t._arms_side()
            elif t_vw in ("three_quarter", "3/4", "3-4") and callable(getattr(t, "_arms_tq", None)):
                t._arms_tq()
            elif callable(getattr(t, "_arms", None)):
                t._arms()

    return total_extra


def _shoulder_retraction_shimmer_svg(
    cx: float,
    cy: float,
    scale: float,
    vw: str,
    fc: int,
    retract_t: float,
    phase: float,
    extra_count: int,
    uid: str,
) -> str:
    """Warm-gold shoulder shimmer motes & filigree wisps when extra deity arms retract.

    100% Shin-chan warm-crayon parchment palette (`SOLAR_HALO`, `WARM_CREAM`, `GOLD_LIGHT`,
    `GOLD_BRIGHT`, `TEMPLE_GOLD`, `SAFFRON`, `AMBER_DEEP`, `INK`).
    """
    rt = _sanitize_phase(retract_t, default=1.0)
    if rt <= 0.02:
        return ""

    # Peak luminescence during active dissolution (rt ~ 0.35..0.85), serene residual glow at rt = 1.0
    bloom = 0.58 + 0.42 * math.sin(min(1.0, rt) * math.pi)
    shimmer_op = min(0.95, 0.25 + 0.70 * min(1.0, rt * 2.2) * bloom)
    sc = max(0.15, _sanitize_float(scale, 0.4))

    # Shoulder socket offsets relative to character placed origin (cx, cy) matching crayon_human
    if vw == "front":
        sockets = ((-122.0, 232.0, -1), (122.0, 232.0, 1))
    elif vw == "3/4":
        sockets = ((-96.0, 232.0, -1), (104.0, 232.0, 1))
    else:  # "side"
        sockets = ((-26.0 * fc, 230.0, -fc), (24.0 * fc, 230.0, fc))

    mote_n = max(4, min(10, 4 + extra_count))
    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_shglow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.94"/>',
        f'<stop offset="44%" stop-color="{GOLD_LIGHT}" stop-opacity="0.78"/>',
        f'<stop offset="78%" stop-color="{SAFFRON}" stop-opacity="0.30"/>',
        f'<stop offset="100%" stop-color="{AMBER_DEEP}" stop-opacity="0.0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    for s_idx, (ox, oy, s_dir) in enumerate(sockets):
        sx = cx + ox * sc
        sy = cy + oy * sc
        r_halo = (82.0 + 36.0 * bloom) * sc
        parts.append(
            f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(r_halo)}" '
            f'fill="url(#{uid}_shglow)" opacity="{shimmer_op * 0.85:.2f}"/>'
        )
        # Inward-curling warm-gold filigree retraction wisps
        for w_idx in range(2):
            ang0 = math.radians((-55.0 if w_idx == 0 else 25.0) + s_dir * 18.0)
            r_out = (118.0 - 44.0 * rt + w_idx * 22.0) * sc
            x0 = sx + s_dir * math.cos(ang0) * r_out
            y0 = sy + math.sin(ang0) * r_out
            mx = sx + s_dir * r_out * 0.45
            my = sy + (-38.0 if w_idx == 0 else 36.0) * sc
            col = TEMPLE_GOLD if w_idx == 0 else AMBER_DEEP
            parts.append(
                f'<path d="M{_fmt(x0)},{_fmt(y0)} Q{_fmt(mx)},{_fmt(my)} {_fmt(sx)},{_fmt(sy)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt((4.2 - w_idx*1.1)*sc)}" '
                f'stroke-linecap="round" stroke-dasharray="{_fmt(18*sc)} {_fmt(9*sc)}" '
                f'opacity="{shimmer_op * (0.86 - w_idx*0.18):.2f}"/>'
            )
        # Floating 4-point warm-gold diamond shimmer motes & orbs drifting upward from shoulder
        for m_idx in range(mote_n):
            seed_i = s_idx * 31 + m_idx
            h1 = _hash01(seed_i, 41)
            h2 = _hash01(seed_i, 67)
            drift_up = (18.0 + 135.0 * ((h2 + rt * 0.65 + phase * 0.25) % 1.0)) * sc
            spread_x = s_dir * (18.0 + 112.0 * h1) * sc * (1.15 - 0.35 * rt)
            mx = sx + spread_x
            my = sy - drift_up + 34.0 * sc
            mr = (7.5 + 8.5 * _hash01(seed_i, 89)) * sc * (0.72 + 0.38 * bloom)
            if m_idx % 2 == 0:
                # 4-point warm-gold diamond sparkle
                d_path = (
                    f"M{_fmt(mx)},{_fmt(my - mr*1.35)} "
                    f"L{_fmt(mx + mr*0.45)},{_fmt(my - mr*0.45)} "
                    f"L{_fmt(mx + mr*1.25)},{_fmt(my)} "
                    f"L{_fmt(mx + mr*0.45)},{_fmt(my + mr*0.45)} "
                    f"L{_fmt(mx)},{_fmt(my + mr*1.35)} "
                    f"L{_fmt(mx - mr*0.45)},{_fmt(my + mr*0.45)} "
                    f"L{_fmt(mx - mr*1.25)},{_fmt(my)} "
                    f"L{_fmt(mx - mr*0.45)},{_fmt(my - mr*0.45)} Z"
                )
                fill_c = WARM_CREAM if m_idx % 4 == 0 else GOLD_LIGHT
                parts.append(
                    f'<path d="{d_path}" fill="{fill_c}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="{_fmt(1.3*sc)}" stroke-linejoin="round" '
                    f'opacity="{shimmer_op * (0.94 - 0.06*(m_idx % 4)):.2f}"/>'
                )
            else:
                fill_c = GOLD_BRIGHT if m_idx % 3 == 1 else SAFFRON
                parts.append(
                    f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr*0.58)}" '
                    f'fill="{fill_c}" stroke="{INK}" stroke-width="{_fmt(0.9*sc)}" '
                    f'opacity="{shimmer_op * 0.84:.2f}"/>'
                )

    return f'<g id="{uid}_shimmer">\n' + "\n".join(parts) + "\n</g>"

def _resolve_native_builder(key: str, fallback: str) -> Any:
    """Resolve native character builders cleanly before falling back to `kit_registry`.

    Explicitly wires `myth_cast.bhima`, `myth_gods.virabhadra`, `myth_asura.asura_warrior`,
    and `myth_cast.{arjuna,yudhishthira,karna}` so `"bhima"` NEVER silently falls back to
    `"hanuman"` (with a monkey tail) and `"virabhadra"` / `"asura"` resolve natively.
    """
    if key == "bhima":
        import myth_cast
        return myth_cast.bhima
    if key == "virabhadra":
        import myth_gods
        return myth_gods.virabhadra
    if key == "asura_warrior":
        import myth_asura
        return myth_asura.asura_warrior
    if key in ("arjuna", "yudhishthira", "karna"):
        import myth_cast
        fn = getattr(myth_cast, key, None)
        if callable(fn):
            return fn

    import kit_registry
    try:
        return kit_registry.get_character(key or fallback)
    except (KeyError, ValueError, TypeError):
        return kit_registry.get_character(fallback)


def _build_unarmed_character(
    canon_name: str,
    pose_dict: Dict[str, Any],
    view: str,
    facing: int,
    uid: str,
    armored: Optional[bool] = None,
) -> Any:
    """Resolve `canon_name` cleanly (including native `bhima`, `virabhadra`, `asura`, `hanuman`,
    `shiva`, `rama`, `ravana`, `mahisha`, `bali`, `durga`, `kali`) with `hide_hand_weapon=True`,
    v80 armour compatibility, and full `front`/`3/4`/`side`/`high_angle_40`/`birdseye_60` parity.
    """
    fallback = "ravana" if pose_dict.get("role") == "defender" else "hanuman"
    raw_key = str(canon_name).strip().lower().replace("-", "_").replace(" ", "_") if canon_name is not None else ""
    key = _CANON_WARRIOR_ALIASES.get(raw_key, raw_key)
    norm_vw = _norm_view(view)
    rig_vw = _rig_view(norm_vw)

    # Remaining Pandavas without dedicated myth_cast builders (`nakula`, `sahadeva`)
    if key in _PANDAVA_INDEX:
        import kit_registry
        p_idx = _PANDAVA_INDEX[key]
        builder = kit_registry.get_character("pandava")
        eff_vw = "three_quarter" if _is_aerial_view(norm_vw) else rig_vw
        char_obj = builder(
            i=p_idx,
            uid=uid,
            em=pose_dict.get("expression", "fierce"),
            arms=pose_dict.get("arms"),
            pose="stand",
            view=eff_vw,
            facing=facing,
            pose_dict=pose_dict,
            hide_hand_weapon=True,
            head_tilt=pose_dict.get("head_tilt", 0.0),
            cloth_sway=pose_dict.get("cloth_sway", 0.0),
            hair_sway=pose_dict.get("hair_sway", 0.0),
        )
        if _is_aerial_view(norm_vw):
            setattr(char_obj, "_ff_aerial_fallback", norm_vw)
        _ensure_unarmed(char_obj, pose_dict=pose_dict, view=norm_vw, facing=facing)
        return char_obj

    builder = _resolve_native_builder(key, fallback)
    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    def _make_call_kw(target_vw: str) -> Dict[str, Any]:
        call_kw: Dict[str, Any] = {}
        desired: Dict[str, Any] = {
            "uid": uid,
            "view": target_vw,
            "facing": facing,
            "pose": "stand",
            "hide_hand_weapon": True,
            "unarmed": True,
            "pose_dict": pose_dict,
            "head_tilt": pose_dict.get("head_tilt", 0.0),
            "cloth_sway": pose_dict.get("cloth_sway", 0.0),
            "hair_sway": pose_dict.get("hair_sway", 0.0),
        }
        if "em" in params:
            desired["em"] = pose_dict.get("expression", "fierce")
        if armored is not None:
            if "armored" in params:
                desired["armored"] = bool(armored)
            elif "armour" in params or has_varkw:
                if armored:
                    desired["armour"] = True
        _explicit_only = {"unarmed", "hide_hand_weapon", "pose_dict", "armored"}
        for k, v in desired.items():
            if k in params or (has_varkw and k not in _explicit_only):
                call_kw[k] = v
        return call_kw

    aerial_fallback = False
    try:
        char_obj = builder(**_make_call_kw(rig_vw))
        if _is_aerial_view(norm_vw):
            # Probe lazy svg() rendering to catch upstream birdseye-only NameError cleanly
            _extract_character_svg(char_obj)
    except Exception:
        if _is_aerial_view(norm_vw):
            char_obj = builder(**_make_call_kw("three_quarter"))
            aerial_fallback = True
        else:
            raise

    if aerial_fallback:
        setattr(char_obj, "_ff_aerial_fallback", norm_vw)
    _ensure_unarmed(char_obj, pose_dict=pose_dict, view=norm_vw, facing=facing)
    return char_obj


def _safe_place_character(
    char_obj: Any, x: float, y: float, scale: float = 1.0, flip: bool = False
) -> Any:
    """Safely invoke `.place(...)` on both `Figure` (`scale=`) and `MultiHead` (`sc=`/`scale=`)."""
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


def _extract_character_svg(char_obj: Any) -> str:
    svg_fn = getattr(char_obj, "svg", None)
    if callable(svg_fn):
        return str(svg_fn())
    return str(char_obj)


def _compute_fist_contact_point(
    pose_a: Dict[str, Any],
    ax: float,
    ay: float,
    bx: float,
    by: float,
    scale_a: float,
    foot_y_a: float,
    vw: str,
    mv: str,
) -> Tuple[float, float]:
    """Mathematically compute exact screen-space `(fist_x, fist_y)` from rig forward kinematics.

    Matches `crayon_human.Figure` local coordinates (`origin=(540, 745)`):
      - `side`: `_arms_side` (`sx=540+28`, `sy=982`, `ul=200`, `fl=198`, plus `+22` knuckle tip)
      - `3/4`:  `_arms_tq` (`Arm.joints(sw_a=112)`, `sx=540+112`, `sy=985`, `ul=200`, `fl=198`, `+22` knuckle tip)
      - `front`: `Arm.joints(sw=132)` clamped cleanly to the chest/knuckle plane between fighters
                 with strict anti-face-clipping vertical floor!
    """
    u_r = _sanitize_float(pose_a.get("shoulder_r", 92.0))
    f_r = _sanitize_float(pose_a.get("elbow_r", 98.0))
    lunge_deg = _sanitize_float(pose_a.get("torso_lunge_deg", 0.0))
    ul, fl, knuckle_ext = 200.0, 198.0, 22.0

    if vw == "front":
        # Exact front-view R-arm FK (`Arm.joints(sw=132)`), anchored cleanly between fighters
        # and strictly below head/face height so zero face clipping ever occurs!
        local_sx, local_sy = 132.0, 240.0  # 985 - 745
        local_kx = (
            local_sx
            + ul * math.sin(math.radians(u_r))
            + (fl + knuckle_ext) * math.sin(math.radians(f_r))
        )
        local_ky = (
            local_sy
            + ul * math.cos(math.radians(u_r))
            + (fl + knuckle_ext) * math.cos(math.radians(f_r))
        )
        if mv == "malla_grapple_clash":
            fx = (ax + bx) * 0.50
            fy = (ay + by) * 0.50 + 230.0 * scale_a
        else:
            raw_fx = ax + local_kx * scale_a
            # Keep impact burst cleanly in the corridor between the two fighters' torsos
            fx = max(ax + (bx - ax) * 0.36, min(ax + (bx - ax) * 0.68, raw_fx))
            fy = ay + local_ky * scale_a
            # Strict anti-face-clipping guard: stay at or below chin/neck line in front view
            min_y = ay + (140.0 if mv == "rising_uppercut_launch" else 195.0) * scale_a
            fy = max(min_y, fy)
        return (fx, fy)

    # Exact side (`_arms_side`) vs 3/4 / aerial (`_arms_tq` -> `Arm.joints`) forward kinematics
    u_ang = u_r
    f_ang = max(u_ang + 6.0, f_r)
    local_sx = 112.0 if vw in ("3/4", "high_angle_40", "birdseye_60") else 28.0
    local_sy = 240.0 if vw in ("3/4", "high_angle_40", "birdseye_60") else 237.0
    local_kx = (
        local_sx
        + ul * math.sin(math.radians(u_ang))
        + (fl + knuckle_ext) * math.sin(math.radians(f_ang))
    )
    local_ky = (
        local_sy
        + ul * math.cos(math.radians(u_ang))
        + (fl + knuckle_ext) * math.cos(math.radians(f_ang))
    )

    fx = ax + local_kx * scale_a
    fy = ay + local_ky * scale_a

    # Apply the exact same body-pivot lunge rotation around (ax, foot_y_a)
    if abs(lunge_deg) > 0.05:
        rad = math.radians(lunge_deg)
        dx, dy = fx - ax, fy - foot_y_a
        fx = ax + dx * math.cos(rad) - dy * math.sin(rad)
        fy = foot_y_a + dx * math.sin(rad) + dy * math.cos(rad)

    # For grapple clash, anchor cleanly at the locked shoulder/wrist midpoint
    if mv == "malla_grapple_clash":
        fx = (ax + bx) * 0.50
        fy = (ay + by) * 0.50 + 225.0 * scale_a

    return (fx, fy)


def _rotated_face_center(
    px: float, py: float, scale: float, foot_y: float, lunge_deg: float
) -> Tuple[float, float]:
    """Compute world-space center of a fighter's face after foot-planted torso lunge rotation."""
    ux, uy = px, py + 24.0 * scale
    if abs(lunge_deg) <= 0.05:
        return (ux, uy)
    rad = math.radians(lunge_deg)
    dx, dy = ux - px, uy - foot_y
    return (
        px + dx * math.cos(rad) - dy * math.sin(rad),
        foot_y + dx * math.sin(rad) + dy * math.cos(rad),
    )


def _enforce_face_safe_contact(
    fx: float,
    fy: float,
    pose_a: Dict[str, Any],
    ax: float,
    ay: float,
    scale_a: float,
    foot_y_a: float,
    pose_b: Dict[str, Any],
    bx: float,
    by: float,
    scale_b: float,
    foot_y_b: float,
    vw: str,
    mv: str,
    w: int,
    h: int,
) -> Tuple[float, float]:
    """Guarantee impact stars NEVER obscure attacker or defender faces and NEVER clip canvas borders."""
    lunge_a = _sanitize_float(pose_a.get("torso_lunge_deg", 0.0))
    lunge_b = _sanitize_float(pose_b.get("torso_lunge_deg", 0.0))
    fa_x, fa_y = _rotated_face_center(ax, ay, scale_a, foot_y_a, lunge_a)
    fb_x, fb_y = _rotated_face_center(bx, by, scale_b, foot_y_b, lunge_b)

    # Keep X anchored to the true knuckle-impact point within the strike corridor (never pulled back onto forearm)
    corridor_lo = ax + (bx - ax) * (0.46 if mv == "malla_grapple_clash" else 0.44)
    corridor_hi = ax + (bx - ax) * (0.56 if mv == "malla_grapple_clash" else 0.78)
    fx = max(corridor_lo, min(corridor_hi, fx))

    # For grapple clash, lock directly at midpoint chest; for punches/uppercuts, preserve exact knuckle Y
    if mv == "malla_grapple_clash":
        fx = 0.50 * (ax + bx)
        fy = max(
            fa_y + 225.0 * scale_a,
            fb_y + 225.0 * scale_b,
            0.50 * (ay + by) + 275.0 * max(scale_a, scale_b),
        )

    # Keep horizontal/palm impacts centered on chest/sternum plane (below both chins, never over face!)
    if mv not in ("rising_uppercut_launch", "malla_grapple_clash"):
        chest_min = min(fa_y + 215.0 * scale_a, fb_y + 215.0 * scale_b)
        fy = max(fy, chest_min)

    # Radial face-exclusion check against BOTH attacker & defender heads (zero face overlap!)
    for fcx, fcy, fsc in ((fa_x, fa_y, scale_a), (fb_x, fb_y, scale_b)):
        excl_rx = 180.0 * fsc
        excl_ry = 195.0 * fsc
        dx = (fx - fcx) / max(1.0, excl_rx)
        dy = (fy - fcy) / max(1.0, excl_ry)
        dist = math.hypot(dx, dy)
        if dist < 1.0:
            fy = max(fy, fcy + excl_ry * 1.04)

    # Strict canvas border-clipping safety clamp
    margin_x = max(56.0, w * 0.08)
    margin_y = max(56.0, h * 0.08)
    fx = max(margin_x, min(w - margin_x, fx))
    fy = max(margin_y, min(h - margin_y, fy))
    return (fx, fy)


def _body_pivot_transform(
    px: float, foot_y: float, lunge_deg: float, squash_x: float, stretch_y: float
) -> str:
    """Build a foot-planted SVG pivot transform for genuine torso lunge, recoil & squash-stretch."""
    if abs(lunge_deg) < 0.05 and abs(squash_x - 1.0) < 0.002 and abs(stretch_y - 1.0) < 0.002:
        return ""
    return (
        f' transform="translate({_fmt(px)},{_fmt(foot_y)}) '
        f'rotate({_fmt(lunge_deg)}) '
        f'scale({squash_x:.3f},{stretch_y:.3f}) '
        f'translate({_fmt(-px)},{_fmt(-foot_y)})"'
    )


# ---------------------------------------------------------------------------
# 4. STANDALONE COMBAT FRAME: fist_fight_frame
# ---------------------------------------------------------------------------



def _sanitize_bg_crayon(bg: Any, default: str = "#f4ead6") -> str:
    """Validate #RRGGBB and block XML injection / pure-black / pure-white / neon / cold-cyan."""
    if not isinstance(bg, str):
        return default
    st = bg.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", st):
        return default
    r, g, b = int(st[1:3], 16), int(st[3:5], 16), int(st[5:7], 16)
    if (r <= 12 and g <= 12 and b <= 12) or (r >= 250 and g >= 250 and b >= 250):
        return default
    h, sat, val = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    if 170.0 <= h_deg <= 210.0 and sat > 0.50:
        return default
    if sat > 0.92 and val > 0.92:
        return default
    return st.lower()

def _arena_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    move: str,
    ax: Optional[float] = None,
    bx: Optional[float] = None,
    vw: str = "side",
    foot_y_a: Optional[float] = None,
    foot_y_b: Optional[float] = None,
) -> str:
    """Warm parchment Malla-Yuddha akhada arena backdrop with soft kinetic lines."""
    bg = _sanitize_bg_crayon(bg)
    is_aerial = _is_aerial_view(vw)
    ground_y = h * (0.28 if vw == "birdseye_60" else (0.44 if vw == "high_angle_40" else 0.78))
    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_bg" cx="50%" cy="42%" r="68%">',
        f'<stop offset="0%" stop-color="{IVORY}"/>',
        f'<stop offset="62%" stop-color="{bg}"/>',
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.58"/>',
        f'<stop offset="45%" stop-color="{CLAY_GROUND}" stop-opacity="0.46"/>',
        f'<stop offset="100%" stop-color="{CLAY_SHADE}" stop-opacity="0.34"/>',
        f'</linearGradient>',
        f'</defs>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_bg)"/>',
    ]

    cx, cy = w * 0.5, h * 0.48
    for i in range(18):
        ang = math.radians(i * 20.0 + 7.0)
        r0 = min(w, h) * (0.28 + 0.08 * _hash01(i, 71))
        r1 = max(w, h) * 0.72
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(2.0 + 1.4*_hash01(i, 73))}" '
            f'stroke-linecap="round" opacity="0.28"/>'
        )

    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w*0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)} '
        f'L{w},{h} L0,{h} Z" fill="url(#{uid}_gnd)"/>'
    )
    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w*0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)}" '
        f'fill="none" stroke="{UMBER_INK}" stroke-width="2.4" '
        f'stroke-dasharray="22 10" opacity="0.42"/>'
    )

    if is_aerial:
        # Perspective akhada wrestling ring circles on the sandy floor for high_angle_40 / birdseye_60
        ring_cy = h * (0.64 if vw == "birdseye_60" else 0.72)
        ring_ry_scale = 0.52 if vw == "birdseye_60" else 0.34
        for r_frac, sw_r, op_r in ((0.42, 3.0, 0.36), (0.26, 2.0, 0.28)):
            rrx = w * r_frac
            rry = w * r_frac * ring_ry_scale
            parts.append(
                f'<ellipse cx="{_fmt(w*0.5)}" cy="{_fmt(ring_cy)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{UMBER_INK}" stroke-width="{_fmt(sw_r)}" '
                f'stroke-dasharray="18 10" opacity="{op_r:.2f}"/>'
            )

    dx_sep = w * (0.14 if move == "malla_grapple_clash" else 0.185)
    sx_a = ax if ax is not None else (w * 0.5 - dx_sep)
    sx_b = bx if bx is not None else (w * 0.5 + dx_sep)
    sh_y_a = foot_y_a if foot_y_a is not None else h * 0.885
    sh_y_b = foot_y_b if foot_y_b is not None else h * (0.855 if vw in ("front", "3/4") else 0.885)
    sh_ry = h * (0.044 if vw == "birdseye_60" else (0.032 if vw == "high_angle_40" else 0.020))
    for sx, sy, rx_m in ((sx_a, sh_y_a, 0.115), (sx_b, sh_y_b, 0.110)):
        parts.append(
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(w*rx_m)}" ry="{_fmt(sh_ry)}" '
            f'fill="{PLUM_SHADOW}" opacity="0.26"/>'
        )

    return "\n".join(parts)


_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)


def fist_fight_frame(
    move: str = "jab_cross_combo",
    phase: float = 0.5,
    canon_a: str = "hanuman",
    canon_b: str = "ravana",
    view: str = "side",
    w: int = 1080,
    h: int = 1400,
    bg: str = "#f4ead6",
    include_fx: bool = True,
    crayon_grain: bool = True,
    uid: Optional[str] = None,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
    attacker: Optional[str] = None,
    defender: Optional[str] = None,
    armored: Optional[bool] = None,
) -> str:
    """Render a complete standalone `<svg>` frame of two canon characters in bare-hand combat.

    Full `"front"`, `"3/4"`, and `"side"` view parity with:
      - Head-to-foot framing (zero foot clipping or crown clipping across 16:9 / 9:16 / 4:3)
      - Synchronized attacker lunge & defender recoil separation (zero overlapping limb clipping)
      - Foot-planted torso lunge/recoil pivot & subtle squash-and-stretch
      - Mathematically anchored fist-to-target smear arcs, 1-2 frame impact flash & shockwaves
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    W = max(240, int(_sanitize_float(w, 1080)))
    H = max(240, int(_sanitize_float(h, 1400)))
    tag = _clean_uid(uid, prefix="ffm")

    pose_a = fist_fight_pose_dict(mv, p, view=vw, facing=1, role="attacker")
    pose_b = fist_fight_pose_dict(mv, p, view=vw, facing=-1, role="defender")

    do_retract = bool(retract_extra_arms)
    rt_val = _sanitize_phase(retract_t, default=1.0)

    eff_a = attacker if attacker is not None else canon_a
    eff_b = defender if defender is not None else canon_b
    canon_a, canon_b = eff_a, eff_b

    char_a = _build_unarmed_character(canon_a, pose_a, view=vw, facing=1, uid=f"{tag}_a", armored=armored)
    char_b = _build_unarmed_character(canon_b, pose_b, view=vw, facing=-1, uid=f"{tag}_b", armored=armored)

    extra_a = 0
    extra_b = 0
    if do_retract:
        extra_a = _retract_extra_arms_on_character(char_a, retract_t=rt_val, view=vw, facing=1)
        extra_b = _retract_extra_arms_on_character(char_b, retract_t=rt_val, view=vw, facing=-1)

    key_a = _CANON_WARRIOR_ALIASES.get(
        str(canon_a or "").strip().lower().replace("-", "_").replace(" ", "_"),
        str(canon_a or "").strip().lower().replace("-", "_").replace(" ", "_"),
    )
    key_b = _CANON_WARRIOR_ALIASES.get(
        str(canon_b or "").strip().lower().replace("-", "_").replace(" ", "_"),
        str(canon_b or "").strip().lower().replace("-", "_").replace(" ", "_"),
    )

    # Fit full-body figures cleanly inside canvas height (~1570 local units crown-to-sole)
    base_scale = min(H * 0.72 / 1570.0, W * 0.36 / 640.0)
    recoil_a = _sanitize_float(pose_a.get("recoil_dx", 0.0)) * base_scale
    recoil_b = _sanitize_float(pose_b.get("recoil_dx", 0.0)) * base_scale
    bob_a = _sanitize_float(pose_a.get("bob_dy", 0.0)) * base_scale
    bob_b = _sanitize_float(pose_b.get("bob_dy", 0.0)) * base_scale

    # Ground foot line so both fighters stand squarely inside the frame with crown headroom
    foot_y_base = H * 0.885
    if vw == "front":
        scale_a = base_scale * 1.00
        scale_b = base_scale * 0.96
        foot_y_a = foot_y_base
        foot_y_b = H * 0.865
        sep_local = 448.0 if mv == "malla_grapple_clash" else 468.0
        half_sep = min(W * 0.30, sep_local * base_scale)
        r_mult_a = 0.24 if mv == "malla_grapple_clash" else 0.44
        r_mult_b = 0.26 if mv == "malla_grapple_clash" else 0.54
        ax = W * 0.50 - half_sep + recoil_a * r_mult_a
        bx = W * 0.50 + half_sep + recoil_b * r_mult_b
        min_sep = 320.0 * base_scale
    elif vw in ("3/4", "high_angle_40", "birdseye_60"):
        is_be60 = vw == "birdseye_60"
        is_ha40 = vw == "high_angle_40"
        scale_a = base_scale * (0.94 if is_be60 else (0.98 if is_ha40 else 1.02))
        scale_b = base_scale * (0.88 if is_be60 else (0.92 if is_ha40 else 0.96))
        foot_y_a = H * (0.82 if is_be60 else (0.855 if is_ha40 else 0.885))
        foot_y_b = H * (0.76 if is_be60 else (0.815 if is_ha40 else 0.868))
        sep_local = (
            455.0 if mv == "malla_grapple_clash"
            else (335.0 if mv == "rising_uppercut_launch" else 372.0)
        )
        half_sep = min(W * 0.30, sep_local * base_scale)
        ax = W * 0.50 - half_sep + recoil_a * (0.36 if mv == "malla_grapple_clash" else 0.74)
        bx = W * 0.50 + half_sep + recoil_b * (0.36 if mv == "malla_grapple_clash" else 0.72)
        min_sep = (425.0 if mv == "malla_grapple_clash" else 310.0) * base_scale
    else:  # "side"
        scale_a = base_scale
        scale_b = base_scale
        foot_y_a = foot_y_base
        foot_y_b = foot_y_base
        sep_local = (
            445.0 if mv == "malla_grapple_clash"
            else (330.0 if mv == "rising_uppercut_launch" else 368.0)
        )
        half_sep = min(W * 0.30, sep_local * base_scale)
        ax = W * 0.50 - half_sep + recoil_a * (0.36 if mv == "malla_grapple_clash" else 0.78)
        bx = W * 0.50 + half_sep + recoil_b * (0.36 if mv == "malla_grapple_clash" else 0.74)
        min_sep = (415.0 if mv == "malla_grapple_clash" else 305.0) * base_scale

    # Zero-overlap separation guard & canvas border-clipping safety clamp
    if (bx - ax) < min_sep:
        mid_x = 0.5 * (ax + bx)
        ax = mid_x - 0.5 * min_sep
        bx = mid_x + 0.5 * min_sep
    ax = max(W * 0.14, min(W * 0.46, ax))
    bx = max(ax + min_sep * 0.85, min(W * 0.86, bx))

    # Local foot offset below origin (745 -> 1850 = +1105 local units)
    ay = foot_y_a - 1105.0 * scale_a + bob_a
    by = foot_y_b - 1105.0 * scale_b + bob_b

    _safe_place_character(char_a, ax, ay, scale=scale_a, flip=False)
    _safe_place_character(char_b, bx, by, scale=scale_b, flip=False)

    # Foot-planted body-pivot transforms (plus smooth aerial pitch foreshortening for fallback rigs)
    ae_sy_a = 0.74 if getattr(char_a, "_ff_aerial_fallback", None) == "birdseye_60" else (0.86 if getattr(char_a, "_ff_aerial_fallback", None) == "high_angle_40" else 1.0)
    ae_sy_b = 0.74 if getattr(char_b, "_ff_aerial_fallback", None) == "birdseye_60" else (0.86 if getattr(char_b, "_ff_aerial_fallback", None) == "high_angle_40" else 1.0)
    tf_a = _body_pivot_transform(
        ax,
        foot_y_a,
        _sanitize_float(pose_a.get("torso_lunge_deg", 0.0)),
        _sanitize_float(pose_a.get("squash_x", 1.0), 1.0),
        _sanitize_float(pose_a.get("stretch_y", 1.0), 1.0) * ae_sy_a,
    )
    tf_b = _body_pivot_transform(
        bx,
        foot_y_b,
        _sanitize_float(pose_b.get("torso_lunge_deg", 0.0)),
        _sanitize_float(pose_b.get("squash_x", 1.0), 1.0),
        _sanitize_float(pose_b.get("stretch_y", 1.0), 1.0) * ae_sy_b,
    )

    shimmer_a = ""
    shimmer_b = ""
    if do_retract and (extra_a > 0 or key_a in _MULTI_ARM_DEITIES):
        shimmer_a = _shoulder_retraction_shimmer_svg(
            ax, ay, scale_a, vw, 1, rt_val, p, max(2, extra_a), uid=f"{tag}_a"
        )
    if do_retract and (extra_b > 0 or key_b in _MULTI_ARM_DEITIES):
        shimmer_b = _shoulder_retraction_shimmer_svg(
            bx, by, scale_b, vw, -1, rt_val, p, max(2, extra_b), uid=f"{tag}_b"
        )

    kin_a = pose_a.get("kinematics", {})
    recoil_factor = _sanitize_float(pose_b.get("kinematics", {}).get("recoil_factor", 0.0))

    layers: List[str] = [
        _arena_backdrop_svg(
            W, H, bg, uid=tag, move=mv, ax=ax, bx=bx, vw=vw, foot_y_a=foot_y_a, foot_y_b=foot_y_b
        ),
        _attacker_foot_dust_svg(ax, foot_y_a, kin_a, min(_FOOT_DUST_MAX_SCALE, base_scale * 1.35), uid=tag, w=W, h=H),
        _defender_recoil_dust_svg(bx, foot_y_b, recoil_factor, min(_FOOT_DUST_MAX_SCALE, base_scale * 1.40), uid=tag, w=W, h=H),
        f'<g id="{tag}_fighter_b"{tf_b}>\n{_extract_character_svg(char_b)}\n{shimmer_b}\n</g>',
        f'<g id="{tag}_fighter_a"{tf_a}>\n{_extract_character_svg(char_a)}\n{shimmer_a}\n</g>',
    ]

    if include_fx:
        raw_fx_cx, raw_fx_cy = _compute_fist_contact_point(
            pose_a, ax, ay, bx, by, scale_a, foot_y_a, vw, mv
        )
        fx_cx, fx_cy = _enforce_face_safe_contact(
            raw_fx_cx, raw_fx_cy,
            pose_a, ax, ay, scale_a, foot_y_a,
            pose_b, bx, by, scale_b, foot_y_b,
            vw, mv, W, H,
        )
        fx_scale = base_scale * 1.85
        layers.append(
            fist_fight_fx_svg(
                mv, p, cx=fx_cx, cy=fx_cy, facing=1, scale=fx_scale, uid=f"{tag}_fx", view=vw
            )
        )

    if crayon_grain:
        try:
            import anime_fx_crayon_grain as _grain

            layers.append(
                _grain.crayon_paper_grain_overlay(
                    w=W, h=H, t=p, intensity=0.20, tone="parchment", seed=7, uid=f"{tag}_grn"
                )
            )
        except Exception:
            pass

    body = "\n".join(l for l in layers if l)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f'<defs>{_CRAYON_FILTER_DEF}</defs>\n'
        f'{body}\n'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 5. 5-CARD EDITORIAL SHOWCASE: render_fist_fight_catalog_sheet
# ---------------------------------------------------------------------------


def _strip_outer_svg(svg_str: str) -> str:
    """Extract inner content of a standalone `<svg ...>...</svg>` for nested `<svg>` embedding."""
    m_open = re.search(r"<svg\b[^>]*>", svg_str, flags=re.IGNORECASE)
    m_close = svg_str.rfind("</svg>")
    inner = svg_str[m_open.end():m_close] if (m_open and m_close != -1) else svg_str
    inner = re.sub(r'<filter\s+id="crayon"[^>]*>.*?</filter>', '', inner, flags=re.DOTALL)
    return inner


def render_fist_fight_catalog_sheet(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 5-card warm-parchment showcase of all 5 bare-hand moves."""
    W = max(960, int(_sanitize_float(w, 1920)))
    H = max(540, int(_sanitize_float(h, 1080)))
    sheet_uid = _next_uid("ffcat")

    sx = W / 1920.0
    sy = H / 1080.0

    header_h = 112.0 * sy
    margin_x = 34.0 * sx
    margin_b = 28.0 * sy
    gap_x = 24.0 * sx
    gap_y = 22.0 * sy

    avail_h = H - header_h - margin_b - gap_y
    row_h = avail_h * 0.5
    card_w_top = (W - 2.0 * margin_x - 2.0 * gap_x) / 3.0
    card_w_bot = card_w_top * 1.12
    bot_total_w = 2.0 * card_w_bot + gap_x
    bot_start_x = (W - bot_total_w) * 0.5

    slots: List[Tuple[float, float, float, float]] = [
        (margin_x + i * (card_w_top + gap_x), header_h, card_w_top, row_h)
        for i in range(3)
    ] + [
        (bot_start_x + i * (card_w_bot + gap_x), header_h + row_h + gap_y, card_w_bot, row_h)
        for i in range(2)
    ]

    parts: List[str] = [
        f'<defs>',
        _CRAYON_FILTER_DEF,
        f'<linearGradient id="{sheet_uid}_bg" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{IVORY}"/>',
        f'<stop offset="50%" stop-color="{PARCHMENT}"/>',
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>',
        f'</linearGradient>',
        f'<linearGradient id="{sheet_uid}_hdr" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'<stop offset="0%" stop-color="{CARD_CREAM}"/>',
        f'<stop offset="50%" stop-color="{BUTTER_CREAM}"/>',
        f'<stop offset="100%" stop-color="{CARD_CREAM}"/>',
        f'</linearGradient>',
    ]

    for idx, (cx, cy, cw, ch) in enumerate(slots):
        pad = 10.0 * sx
        art_h = ch - 78.0 * sy
        parts.append(
            f'<clipPath id="{sheet_uid}_clip_{idx}">'
            f'<rect x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(cw - 2*pad)}" height="{_fmt(art_h)}" rx="{_fmt(10*sx)}"/>'
            f'</clipPath>'
        )
    parts.append("</defs>")

    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{sheet_uid}_bg)"/>')
    parts.append(
        f'<rect x="{_fmt(12*sx)}" y="{_fmt(12*sy)}" '
        f'width="{_fmt(W - 24*sx)}" height="{_fmt(H - 24*sy)}" '
        f'rx="{_fmt(14*sx)}" fill="none" stroke="{OCHRE_WARM}" stroke-width="{_fmt(3.2*sx)}"/>'
    )
    parts.append(
        f'<rect x="{_fmt(18*sx)}" y="{_fmt(18*sy)}" '
        f'width="{_fmt(W - 36*sx)}" height="{_fmt(H - 36*sy)}" '
        f'rx="{_fmt(10*sx)}" fill="none" stroke="{INK}" stroke-width="{_fmt(1.4*sx)}" opacity="0.55"/>'
    )

    parts.append(
        f'<rect x="{_fmt(margin_x)}" y="{_fmt(24*sy)}" '
        f'width="{_fmt(W - 2*margin_x)}" height="{_fmt(72*sy)}" '
        f'rx="{_fmt(12*sx)}" fill="url(#{sheet_uid}_hdr)" '
        f'stroke="{AMBER_DEEP}" stroke-width="{_fmt(2.4*sx)}"/>'
    )
    parts.append(
        f'<text x="{_fmt(W*0.5)}" y="{_fmt(57*sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(30*sy)}" font-weight="bold" '
        f'fill="{INK}" letter-spacing="1.2">'
        f'CELESTIAL BARE-HAND FIST-FIGHTING · MALLA-YUDDHA STUDIO</text>'
    )
    parts.append(
        f'<text x="{_fmt(W*0.5)}" y="{_fmt(83*sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(16*sy)}" fill="{UMBER_INK}">'
        f'5 Canonical Unarmed Moves · 3-Stage Kinematics · Fist-Contact Flash &amp; Shockwave FX</text>'
    )

    for idx, (mv, ca, cb, title, matchup, ph) in enumerate(CATALOG_MATCHUPS):
        cx, cy, cw, ch = slots[idx]
        pad = 10.0 * sx
        art_w = cw - 2.0 * pad
        art_h = ch - 78.0 * sy

        parts.append(
            f'<rect x="{_fmt(cx)}" y="{_fmt(cy)}" width="{_fmt(cw)}" height="{_fmt(ch)}" '
            f'rx="{_fmt(14*sx)}" fill="{WARM_CREAM}" stroke="{INK}" stroke-width="{_fmt(2.4*sx)}"/>'
        )
        parts.append(
            f'<rect x="{_fmt(cx + 4*sx)}" y="{_fmt(cy + 4*sy)}" '
            f'width="{_fmt(cw - 8*sx)}" height="{_fmt(ch - 8*sy)}" '
            f'rx="{_fmt(11*sx)}" fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(1.6*sx)}"/>'
        )

        frame_svg = fist_fight_frame(
            move=mv,
            phase=ph,
            canon_a=ca,
            canon_b=cb,
            view="side",
            w=1080,
            h=820,
            bg=PARCHMENT,
            include_fx=True,
            crayon_grain=False,
            uid=f"{sheet_uid}_c{idx}",
        )
        inner_frame = _strip_outer_svg(frame_svg)

        parts.append(f'<g clip-path="url(#{sheet_uid}_clip_{idx})">')
        parts.append(
            f'<svg x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'viewBox="0 0 1080 820" preserveAspectRatio="xMidYMid slice">'
            f'{inner_frame}'
            f'</svg>'
        )
        parts.append("</g>")

        parts.append(
            f'<rect x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'rx="{_fmt(10*sx)}" fill="none" stroke="{UMBER_INK}" stroke-width="{_fmt(1.8*sx)}"/>'
        )

        bx, by = cx + pad + 20.0 * sx, cy + pad + 20.0 * sy
        parts.append(
            f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="{_fmt(15*sy)}" '
            f'fill="{VERMILION}" stroke="{WARM_CREAM}" stroke-width="{_fmt(2.0*sx)}"/>'
        )
        parts.append(
            f'<text x="{_fmt(bx)}" y="{_fmt(by + 5*sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(15*sy)}" font-weight="bold" '
            f'fill="{WARM_CREAM}">{idx + 1}</text>'
        )

        pill_w = 190.0 * sx
        pill_h = 26.0 * sy
        px = cx + cw - pad - pill_w - 8.0 * sx
        py = cy + pad + 8.0 * sy
        parts.append(
            f'<rect x="{_fmt(px)}" y="{_fmt(py)}" width="{_fmt(pill_w)}" height="{_fmt(pill_h)}" '
            f'rx="{_fmt(13*sy)}" fill="{INK}" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(1.5*sx)}" opacity="0.92"/>'
        )
        parts.append(
            f'<text x="{_fmt(px + pill_w*0.5)}" y="{_fmt(py + 17.5*sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(13.5*sy)}" font-weight="bold" '
            f'fill="{GOLD_LIGHT}">{_xml_escape(matchup)}</text>'
        )

        foot_y = cy + pad + art_h + 24.0 * sy
        parts.append(
            f'<text x="{_fmt(cx + 18*sx)}" y="{_fmt(foot_y)}" '
            f'font-family="Georgia, serif" font-size="{_fmt(19*sy)}" font-weight="bold" '
            f'fill="{INK}">{_xml_escape(title)}</text>'
        )
        parts.append(
            f'<text x="{_fmt(cx + cw - 18*sx)}" y="{_fmt(foot_y)}" text-anchor="end" '
            f'font-family="monospace" font-size="{_fmt(12.5*sy)}" fill="{CRIMSON_DEEP}">'
            f'{mv}</text>'
        )
        parts.append(
            f'<text x="{_fmt(cx + 18*sx)}" y="{_fmt(foot_y + 22*sy)}" '
            f'font-family="Georgia, serif" font-size="{_fmt(13.5*sy)}" fill="{UMBER_INK}">'
            f'{_xml_escape(_MOVE_SUBTITLES.get(mv, ""))}</text>'
        )

    try:
        import anime_fx_crayon_grain as _grain

        parts.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=0.0, intensity=0.14, tone="parchment", seed=19, uid=f"{sheet_uid}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f'{body}\n'
        f'</svg>'
    )


__all__ = [
    "FIST_MOVES",
    "CATALOG_MATCHUPS",
    "USAGE_NOTES",
    "fist_fight_pose_dict",
    "fist_fight_fx_svg",
    "fist_fight_frame",
    "render_fist_fight_catalog_sheet",
]
