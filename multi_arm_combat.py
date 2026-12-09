"""multi_arm_combat.py — Cinema-Grade Multi-Arm Combat Physics & Staggered Weapon Choreography Engine.

Enables any 4-, 6-, 8-, or 10/20-arm deity (Durga, Chandika, Shiva, Vishnu, Kali, Indra,
Ravana, or any custom callable builder) to fight with organic staggered martial physics
across `front`, `3/4`, and `side` views (Kit v41.0.0).

Core capabilities:
  1. Organic Staggered Multi-Arm Combat Physics (`weapon_arm_kinematics`, `_strike_envelope`):
     - Non-linear 4-stage martial whip envelope per arm: deep anticipation coil -> explosive
       quintic whip-extension (with instantaneous angular velocity peak & slight overshoot) ->
       elastic impact recoil -> smooth follow-through settle.
     - Overlapping action / follow-through lag: forearm lags shoulder by 0.045 cycles and
       wrist/weapon pitch lags by 0.085 cycles for genuine hand-animated whip drag.
     - Role-based parry-while-countering choreography: upper/guarding tiers adopt angled
       defensive parries counter-phased against lower/mid explosive thrust & slash counters.
     - Torso counter-torque recoil (`compute_torso_recoil`): net angular momentum of active
       arms drives realistic torso tilt, head counter-tilt, hair/cloth/pallu whip, and stance shift.

  2. Shoulder-Stack Z-Order Depth, Foreshortening & Hand-Locked Weapon Grips:
     - Back-to-front shoulder-stack layering (`back=True` for far-side & upper auxiliary tiers)
       with progressive vertical shoulder `dy` offsets and crisp `3/4` / `side` foreshortening.
     - Exact Forward-Kinematics Weapon-Tip Anchoring (`compute_weapon_tip_world`, `design_to_canvas`)
       matching `crayon_human.Figure._arms`, `_arms_tq`, `_arms_side`, and `_wrap_hand` 1-to-1.
     - Hand-locked grips (`hold_dx=0`, `hold_dy=0`, wrist-aligned angles) with zero floating
       weapons and generous aspect-aware framing with zero border clipping.
     - Instantaneous-velocity-tied warm-gold / vermilion weapon smear arcs (`_velocity_smear_arc`)
       strictly inside the warm grainy Shin-chan crayon palette.

  3. Clean Unified API with Per-Arm Modulation:
     - `apply_all_weapon_combat(..., arm_overrides=None, active_arms=None)`
     - `apply_side_combat_fan(..., arm_overrides=None, active_arms=None)`
     - `multi_arm_combat_frame(..., arm_overrides=None, active_arms=None)`
     - `multi_arm_duel_frame(..., parry_counter=True, attacker_arm_overrides=None, defender_arm_overrides=None)`
     - `USAGE_NOTES` (`when_to_use`, `avoid_when`, `recommended_views`, `recommended_sfx`)
"""

from __future__ import annotations

import colorsys
import inspect
import itertools
import math
import os
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import crayon_human as ch
from crayon_human import Arm, Figure, scene
import combat_front_fx as cfx
import front_pose_engine as fpe

# Ensure extended divine & asura weapons from myth_regalia, myth_devi, myth_shakti, and myth_asura are registered
for _mod_name in ("myth_regalia", "myth_devi", "myth_shakti", "myth_asura"):
    try:
        __import__(_mod_name)
    except Exception:
        pass

_UID = itertools.count(1)

__version__ = "64.0.0"
KIT_VERSION = "64.0.0"

# ---------------------------------------------------------------------------
# Warm Crayon Palette Constants (100% palette_audit compliant: zero pure black/white/cyan/neon)
# ---------------------------------------------------------------------------
INK = "#2a1f45"
INK_DEEP = "#1f1840"
SEPIA = "#2c1d12"
PARCHMENT = "#f4ead6"
PARCHMENT_EDGE = "#d2b682"
CREAM_CORE = "#fffaf0"
BUTTER_CREAM = "#fff4ca"
GOLD_LIGHT = "#fff2c2"
GOLD_BRIGHT = "#e8c05c"
SAFFRON = "#e8a838"
AMBER_DEEP = "#c97422"
FLAME_WARM = "#e07030"
EMBER_RED = "#d45324"
VERMILION = "#c94236"
CRIMSON_DEEP = "#8e2a22"
STEEL_LIGHT = "#d2d8e4"
STEEL_MID = "#9aa6bc"
LOTUS_PINK = "#de7fa0"
LOTUS_LIGHT = "#f7cedc"
NILA_LILAC = "#9b88c9"
NILA_LIGHT = "#d8cef0"
OCHRE_ROPE = "#b87334"
UMBER_GROUND = "#6d4c3d"

# Design-space constants matching crayon_human.Figure
DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 745.0
DESIGN_SHOULDER_Y = 985.0
DESIGN_TILT_PIVOT = (540.0, 1230.0)


# ---------------------------------------------------------------------------
# Structured Production Usage Notes (Directorial, View & SFX Guide)
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "all_weapons_barrage": {
        "title": "Sarva-Ayudha-Varsha — Staggered All-Weapons Barrage",
        "when_to_use": (
            "Use for high-energy multi-arm deity clashes (Durga 8-arm, Chandika 8-arm, "
            "Ravana 10/20-arm, Shiva/Vishnu/Kali 4-arm) where upper arms actively parry "
            "and guard while lower and mid tiers unleash staggered whip-slashes and thrusts."
        ),
        "avoid_when": (
            "Avoid for calm devotional darshan, dialogue beats, or single-weapon focus shots "
            "(use `selective_arm_control` or `active_arms` to isolate 1-2 weapons instead)."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.28: Staggered weapon steel-draw shimmer + breath coil (`weapon_summon_shimmer`)",
            "0.28-0.55: Cascading blade whip-whooshes + spear thrust air-cracks (`blade_slash_whoosh`)",
            "0.55-0.78: Resonance impact thump + temple bell / conch accent (`impact_thunder_thump`, `temple_bell_ghanta`)",
            "0.78-1.00: Cloth/pallu settle rustle + low divine hum",
        ],
        "narration_beats": [
            "0.00-0.28 (Coil): 'Eight divine arms coiled out of phase, upper blades raised in a shimmering guard.'",
            "0.28-0.58 (Whip Cascade): 'Trident, sword, and discus erupted in a relentless staggered storm.'",
            "0.58-1.00 (Recoil & Reset): 'Her shoulders snapped into counter-torque as golden smears faded in the dust.'",
        ],
    },
    "divine_whirlwind_slash": {
        "title": "Chakra-Vayu-Samhara — Cyclonic Whirlwind Slash",
        "when_to_use": (
            "Use for dynamic 3/4 or front rotational flurries (Shiva 4-arm Tandava combat, "
            "Durga surrounded by asuras) where wide opposing arm arcs and strong torso "
            "counter-torque convey spinning battlefield dominance."
        ),
        "avoid_when": (
            "Avoid in tight interior corridors or quiet narrative close-ups where wide sweeping "
            "smear crescents would obscure dialogue acting."
        ),
        "recommended_views": ["3/4", "front", "side"],
        "recommended_sfx": [
            "0.00-0.25: Rising wind-vortex whoosh + damaru beat (`fire_whoosh_ignite`)",
            "0.25-0.60: Rapid dual-channel blade/trishula whip-slashes (`blade_slash_whoosh`)",
            "0.60-1.00: Thunderous shockwave tail + chakra metallic shimmer (`impact_thunder_thump`)",
        ],
        "narration_beats": [
            "0.00-0.25 (Wind-Up): 'Twisting on his heel, Mahadeva drew the Trishula back across the wind.'",
            "0.25-0.60 (Vortex Whip): 'Arms whipped in opposing arcs, carving rings of saffron fire.'",
            "0.60-1.00 (Follow-Through): 'The whirlwind settled with a resonant beat of the damaru.'",
        ],
    },
    "astra_full_unleash": {
        "title": "Divyastra-Prakasha — Celestial Astra Unleash",
        "when_to_use": (
            "Use for iconic front or 3/4 divine power reveals (Vishnu with Sudarshana Chakra, "
            "Shankha, Gada, and Padma; Durga invoking celestial astras) where staggered radiant "
            "weapon elevation builds to an unmistakable climactic burst."
        ),
        "avoid_when": (
            "Avoid for gritty low-magic melee brawls or stealth/ambush scenes where blazing "
            "golden-vermilion weapon halos would feel too cosmic."
        ),
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": [
            "0.00-0.30: Rising celestial astra hum + shankha conch call (`astra_charge_hum`, `shankha_conch_blow`)",
            "0.30-0.65: Sudarshana fire-whirl + vajra lightning crack (`vajra_lightning_crack`)",
            "0.65-1.00: Radiant chime decay (`petal_wind_chime`)",
        ],
        "narration_beats": [
            "0.00-0.30 (Invocation): 'Conch and mace braced low while the Sudarshana Chakra ignited overhead.'",
            "0.30-0.65 (Unleash): 'Every sacred emblem blazed in staggered cadence across the sky.'",
            "0.65-1.00 (Afterglow): 'Warm golden embers drifted down around the unshaken guardian.'",
        ],
    },
    "shield_and_counter": {
        "title": "Kavacha-Pratighata — Parry Guard & Counter-Thrust",
        "when_to_use": (
            "Use for tactical martial exchanges where upper arms visibly lock into a high "
            "defensive parry/shield deflection while lower and mid arms snap forward into "
            "explosive counter-thrusts and slashes."
        ),
        "avoid_when": (
            "Avoid for unopposed finishing blows or full-offense wrath climaxes (use "
            "`raudra_final_strike` instead)."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.28: Heavy metallic parry clang + stance brace (`temple_bell_ghanta`)",
            "0.28-0.55: Explosive counter-slash whip + piercing thrust (`blade_slash_whoosh`)",
            "0.55-1.00: Grounded impact thump + gravel slide (`impact_thunder_thump`)",
        ],
        "narration_beats": [
            "0.00-0.28 (Parry): 'Her upper arms crossed to turn aside the incoming strike.'",
            "0.28-0.58 (Counter): 'In the same heartbeat, her lower blades surged forward in a blinding counter.'",
            "0.58-1.00 (Recovery): 'Balanced and poised, she snapped back into an impenetrable guard.'",
        ],
    },
    "raudra_final_strike": {
        "title": "Maharaudra-Antima — Maximum-Wrath Finishing Strike",
        "when_to_use": (
            "Use for fierce climactic finishers (Kali side Raudra strike, Durga slaying Mahisha, "
            "Ravana full-wrath 10-arm surge) with deep grounded lunge, maximum torso recoil, "
            "and blazing vermilion-gold velocity smears."
        ),
        "avoid_when": (
            "Avoid for playful, serene, or early-battle probing beats where maximum-wrath "
            "ground shatter and fierce facial acting would peak too early."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.26: Deep seismic rumble + fierce inhale (`impact_thunder_thump`)",
            "0.26-0.52: Twin vermilion blade whip-crack + thunder strike (`blade_slash_whoosh`, `vajra_lightning_crack`)",
            "0.52-1.00: Ground shatter crack + fiery resonance (`fire_whoosh_ignite`)",
        ],
        "narration_beats": [
            "0.00-0.26 (Wrath Coil): 'Earth cracked beneath her feet as Kali drew the khadga back to strike.'",
            "0.26-0.56 (Cataclysm): 'With a blazing vermilion arc, every weapon drove forward in unstoppable fury.'",
            "0.56-1.00 (Aftershock): 'Shockwaves rolled outward as the battlefield fell silent.'",
        ],
    },
    "multi_arm_duel_exchange": {
        "title": "Dvandva-Bahubahu-Yuddha — Head-to-Head Multi-Arm Duel Exchange",
        "when_to_use": (
            "Use for head-to-head multi-arm clashes between two fighters (Durga 8-arm vs Mahisha/Ravana, "
            "Shiva 4-arm vs Asura, Vishnu 4-arm vs Madhu/Kaitabha) across side, 3/4, and front views, "
            "with independent per-arm overrides (`attacker_arm_overrides`, `defender_arm_overrides`) so "
            "upper arms parry while lower arms thrust/counter, plus exact weapon-intersection clash sparks "
            "and radial shockwave rings."
        ),
        "avoid_when": (
            "Avoid for solo deity power reveals or calm dialogue beats (use `multi_arm_combat_frame` "
            "or `selective_arm_control` for single-actor choreography)."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.25: Stance slide + breath coil + steel draw (`weapon_summon_shimmer`)",
            "0.25-0.48: High-speed blade clash whoosh + upper parry ring (`blade_slash_whoosh`, `temple_bell_ghanta`)",
            "0.48-0.75: Exact weapon-intersection shockwave crack + counter-thrust thump (`vajra_lightning_crack`, `impact_thunder_thump`)",
            "0.75-1.00: Grounded dust settle + ember decay",
        ],
        "narration_beats": [
            "0.00-0.25 (Square-Off): 'Steel met steel across the dust as both warriors braced in low combat stances.'",
            "0.25-0.55 (Parry & Counter): 'Upper blades locked in a shower of golden sparks while lower arms drove a blinding counter-thrust.'",
            "0.55-1.00 (Shockwave): 'A vermilion ring of force burst between the crossed weapons, kicking up clouds of battlefield dust.'",
        ],
    },
    "mid_duel_arm_manifestation": {
        "title": "Bahu-Prakatana — Mid-Clash Dynamic Arm Manifestation & Retraction (v64)",
        "when_to_use": (
            "Use inside `multi_arm_combat_frame` (`arm_count`, `manifest_t`, `retract_t`) and "
            "`multi_arm_duel_frame` / `multi_arm_duel_exchange_frame` (`attacker_arm_count`, "
            "`defender_arm_count`, `manifest_t`, `retract_t`) across `front`, `3/4`, and `side` views "
            "when a deity or asura dynamically manifests or retracts extra arms (`2 <-> 4 <-> 6 <-> 8 <-> 10`) "
            "mid-clash with smooth wrist-anchored weapon-scale/alpha fade continuity and warm-gold shoulder shimmer motes."
        ),
        "avoid_when": (
            "Avoid constantly toggling arm count every few frames; hold manifested arms through at least "
            "one full exchange beat so viewers read the silhouette shift cleanly."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.35: Rising golden shoulder shimmer + divine chord (`weapon_summon_shimmer`, `astra_charge_hum`)",
            "0.35-0.70: Multi-arm weapon fan-out whoosh + clash spark burst (`blade_slash_whoosh`, `vajra_lightning_crack`)",
            "0.70-1.00: Retraction chime dissolve (`weapon_dismiss_vanish`, `petal_wind_chime`)",
        ],
        "narration_beats": [
            "0.00-0.35 (Manifest): 'Golden motes flared from her shoulders as four more radiant arms unfurled mid-stride.'",
            "0.35-0.75 (Clash): 'Eight divine weapons met the asura onslaught in a blazing storm of sparks.'",
            "0.75-1.00 (Retract): 'With the strike turned aside, the extra arms dissolved back into warm golden light.'",
        ],
    },
    "multi_arm_duel_frame": {
        "title": "Dvandva-Pratighata-Yuddha — Cinema-Grade Multi-Arm Clash & Counter-Parry Duels (v46)",
        "when_to_use": (
            "Use for high-intensity two-combatant multi-arm duels across side, 3/4, and front views "
            "(e.g., 8-arm Durga vs. Mahisha/Shumbha, 4-arm Shiva vs. 10-arm Ravana, 4-arm Vishnu vs. "
            "Madhu-Kaitabha) featuring simultaneous parry-while-countering choreography (upper arms "
            "lock weapons with crisp warm-gold/vermilion starburst sparks at the exact blade intersection "
            "while lower arms launch an independent counter-thrust or slash), dynamic per-arm "
            "`attacker_arm_overrides` / `defender_arm_overrides`, micro hit-stop shockwaves, torso "
            "counter-torque recoil, and billowing dust plumes under braced feet."
        ),
        "avoid_when": (
            "Avoid for calm devotional dialogue, solo power reveals (use `multi_arm_combat_frame`), "
            "or distant army wide-shots where individual weapon-tip parry locks would be too small."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.26: Braced-foot dust slide + steel weapon coil (`weapon_summon_shimmer`)",
            "0.26-0.44: Dual-tier blade whip-whoosh + upper parry lock clang (`blade_slash_whoosh`, `temple_bell_ghanta`)",
            "0.44-0.62: Micro hit-stop starburst crack + simultaneous lower counter-thrust (`vajra_lightning_crack`, `impact_thunder_thump`)",
            "0.62-1.00: Torso recoil breath + battlefield dust & ember settle",
        ],
        "narration_beats": [
            "0.00-0.28 (Brace & Coil): 'Dust billowed under braced feet as both warriors coiled every arm for the clash.'",
            "0.28-0.56 (Parry-While-Countering): 'Upper blades locked in a starburst of gold and vermilion while lower arms drove a lightning counter-thrust.'",
            "0.56-1.00 (Hit-Stop & Recoil): 'A razor shockwave rippled outward as shoulders snapped back in counter-torque recoil.'",
        ],
    },
    "per_arm_dynamic_retraction": {
        "title": "Pratyeka-Bahu-Niyantrana — Per-Arm Dynamic Control, Retraction & Spawn (v64)",
        "when_to_use": (
            "Use `arm_overrides` (solo `multi_arm_combat_frame`) or `attacker_arm_overrides` / "
            "`defender_arm_overrides` (`multi_arm_duel_frame`) across `front`, `3/4`, and `side` views "
            "to drive individual arms with per-arm `retract_t` / `manifest_t`, `speed`, `phase_offset`, "
            "and canonical `role` (`strike`, `parry`, `guard`, `idle`). Retracting or spawning arms "
            "smoothly scale held weapons around the wrist joint with continuous alpha fade and warm-gold "
            "shimmer motes while keeping faces and crowns 100% unobstructed."
        ),
        "avoid_when": (
            "Avoid retracting all arms simultaneously below 2 primary arms, or rapidly oscillating "
            "per-arm `retract_t` every frame (sustain each manifest/retract transition across >= 8 frames)."
        ),
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": [
            "0.00-0.30: Warm golden shoulder bloom chime (`weapon_summon_shimmer`, `astra_charge_hum`)",
            "0.30-0.65: Staggered whip-slash & parry-lock resonance (`blade_slash_whoosh`, `temple_bell_ghanta`)",
            "0.65-1.00: Smooth arm retraction dissolve chime (`weapon_dismiss_vanish`, `petal_wind_chime`)",
        ],
        "narration_beats": [
            "0.00-0.30 (Spawn): 'Extra divine arms bloomed from golden shoulder light as her upper guard locked.'",
            "0.30-0.65 (Per-Arm Control): 'One blade struck like lightning while another held guard and the outer tier dissolved.'",
            "0.65-1.00 (Retract): 'With the clash decided, the outer weapons scaled smoothly into warm saffron motes.'",
        ],
    },
    "v77_staggered_clash_and_z_order": {
        "title": "Bahu-Vega-Samanvaya — Smooth Per-Arm Role Blending, Z-Order & Velocity Smears (v77)",
        "when_to_use": (
            "Use across `front`, `3/4`, and `side` views for 4/6/8/10-arm deities (Durga, Shiva, "
            "Vishnu, Kali, Ravana) whenever mid-duel arms transition smoothly between `strike`, "
            "`parry`, `guard`, `idle`, and `retract` (`prev_role`, `role_blend`/`transition_t`, "
            "`manifest_t`/`retract_t`) with true back-to-front shoulder-stack Z-order FX layering, "
            "crisp dual-tapered crayon velocity smear arcs, and responsive torso counter-torque recoil."
        ),
        "avoid_when": (
            "Avoid setting contradictory `retract_t=1.0` on all primary arms simultaneously or "
            "overriding `hold_dx`/`hold_dy` away from 0.0 (weapon grips stay strictly hand-locked)."
        ),
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": [
            "0.00-0.25: Golden shoulder-stack bloom + stance brace (`weapon_summon_shimmer`)",
            "0.25-0.55: Velocity-driven multi-tier blade smears + upper parry clang (`blade_slash_whoosh`, `temple_bell_ghanta`)",
            "0.55-0.80: Staggered clash starburst + torso counter-torque shockwave (`vajra_lightning_crack`, `impact_thunder_thump`)",
            "0.80-1.00: Smooth outer-arm retraction shimmer dissolve (`weapon_dismiss_vanish`, `petal_wind_chime`)",
        ],
        "narration_beats": [
            "0.00-0.28 (Staggered Guard): 'Back-tier shoulders fanned cleanly behind the torso as upper blades locked into parry.'",
            "0.28-0.60 (Whip & Recoil): 'Tapered vermilion-gold smears tore through the air as torso counter-torque drove the counter-thrust.'",
            "0.60-1.00 (Smooth Retract): 'Outer arms blended effortlessly from strike to guard and dissolved into warm golden motes.'",
        ],
    },
}


def _uid(prefix: str = "mac") -> str:
    return f"{prefix}_{next(_UID)}"


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _clamp01(u: float) -> float:
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else float(u))


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _smootherstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def _hash01(idx: int, seed: int = 1) -> float:
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    c = (hex_col or SAFFRON).strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch_ * 2 for ch_ in c)
    if len(c) != 6:
        return (232, 168, 56)
    try:
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    except ValueError:
        return (232, 168, 56)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _crayon_safe(hex_col: str) -> str:
    """Keep every FX color strictly inside the warm crayon gamut (zero pure white/black/cyan/neon)."""
    r, g, b = _hex_to_rgb(hex_col)
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if v < 0.14:
        return INK_DEEP
    if s < 0.04 and v > 0.96:
        return CREAM_CORE
    if s > 0.86 and v > 0.90:
        s = min(s, 0.82)
        v = min(v, 0.92)
    h_deg = h * 360.0
    # Guard against cold cyan / electric neon hues
    if 155.0 <= h_deg <= 215.0:
        h = 38.0 / 360.0
        s = min(s, 0.72)
        v = min(v, 0.90)
    elif ((75.0 <= h_deg <= 225.0) or (275.0 <= h_deg <= 335.0)) and s > 0.70 and v > 0.82:
        s = min(s, 0.66)
        v = min(v, 0.85)
    nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
    return _rgb_to_hex(nr * 255.0, ng * 255.0, nb * 255.0)


def _norm_view(view: Optional[str]) -> str:
    vn = str(view or "front").strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    if vn in ("3_4", "34", "3q", "tq", "three_quarter", "three_quarters", "threequarter"):
        return "3/4"
    if vn in ("side", "profile"):
        return "side"
    return "front"


def _clone_arm(arm: Arm, **updates: Any) -> Arm:
    side = updates.pop("side", "L" if arm.sd < 0 else "R")
    mac_alpha = updates.pop("_mac_alpha", getattr(arm, "_mac_alpha", None))
    mac_wscale = updates.pop("_mac_weapon_scale", getattr(arm, "_mac_weapon_scale", None))
    mac_emerge = updates.pop("_mac_emerge_u", getattr(arm, "_mac_emerge_u", None))
    mac_retract = updates.pop("_mac_retract_t", getattr(arm, "_mac_retract_t", None))
    mac_pretucked = updates.pop("_mac_pre_tucked", getattr(arm, "_mac_pre_tucked", None))
    kw = dict(
        upper=float(arm.upper),
        fore=float(arm.fore),
        ul=float(arm.ul),
        fl=float(arm.fl),
        hand=arm.hand,
        hold=arm.hold,
        hold_angle=float(arm.hold_angle),
        dy=float(arm.dy),
        hold_dy=float(arm.hold_dy),
        hold_dx=float(arm.hold_dx),
        back=bool(getattr(arm, "back", False)),
    )
    kw.update(updates)
    out = Arm(side, **kw)
    if mac_alpha is not None:
        out._mac_alpha = float(mac_alpha)
    if mac_wscale is not None:
        out._mac_weapon_scale = float(mac_wscale)
    if mac_emerge is not None:
        out._mac_emerge_u = float(mac_emerge)
    if mac_retract is not None:
        out._mac_retract_t = float(mac_retract)
    if mac_pretucked is not None:
        out._mac_pre_tucked = bool(mac_pretucked)
    return out


def _attach_arm_alpha_scale_hook(fig: Any) -> None:
    """Wrap Figure._arms on a single instance for smooth per-arm alpha fade and wrist-anchored weapon scaling.

    Operates strictly per-instance (zero global mutation, zero changes to crayon_human.py),
    guaranteeing zero-float hand-locked weapon scaling across `front`, `3/4`, and `side` views.
    """
    main = getattr(fig, "main", fig)
    arms = list(getattr(main, "arms", []) or [])
    if not arms or not hasattr(main, "_arms") or not hasattr(main, "add"):
        return
    needs_hook = any(
        _safe_float(getattr(a, "_mac_alpha", 1.0), 1.0) < 0.995
        or abs(_safe_float(getattr(a, "_mac_weapon_scale", 1.0), 1.0) - 1.0) > 0.005
        for a in arms
    )
    if not needs_hook:
        return
    orig_arms_fn = main._arms
    orig_add_fn = main.add

    def _wrapped_arms() -> None:
        all_arms = list(main.arms)
        for arm_i in all_arms:
            alpha = _clamp01(_safe_float(getattr(arm_i, "_mac_alpha", 1.0), 1.0))
            w_scale = _clamp(_safe_float(getattr(arm_i, "_mac_weapon_scale", 1.0), 1.0), 0.15, 1.20)
            if alpha <= 0.02:
                continue
            main.arms = [arm_i]
            if alpha >= 0.995 and abs(w_scale - 1.0) <= 0.005:
                orig_arms_fn()
                continue
            captured: List[Tuple[str, str]] = []

            def _cap_add(layer: str, svg: str) -> None:
                captured.append((layer, svg))

            main.add = _cap_add
            try:
                orig_arms_fn()
            finally:
                main.add = orig_add_fn
            _, _, W = _arm_joints_for_view(arm_i, fig=main)
            wx, wy = float(W[0]), float(W[1])
            for idx_c, (lay, svg_chunk) in enumerate(captured):
                if idx_c > 0 and abs(w_scale - 1.0) > 0.005:
                    wrapped = (
                        f'<g opacity="{alpha:.3f}" '
                        f'transform="translate({wx:.1f} {wy:.1f}) scale({w_scale:.3f}) '
                        f'translate({-wx:.1f} {-wy:.1f})">{svg_chunk}</g>'
                    )
                else:
                    wrapped = f'<g opacity="{alpha:.3f}">{svg_chunk}</g>'
                orig_add_fn(lay, wrapped)
        main.arms = all_arms

    main._arms = _wrapped_arms


def _coerce_arms(base_arms: Optional[Sequence[Any]]) -> List[Arm]:
    """Normalize list[Arm] or myth_shakti tuple specs into independent Arm objects."""
    if not base_arms:
        return []
    out: List[Arm] = []
    for idx, item in enumerate(base_arms):
        if isinstance(item, Arm):
            out.append(_clone_arm(item))
        elif isinstance(item, (tuple, list)) and len(item) >= 4:
            h, u, fo, dy = item[:4]
            hand = item[4] if len(item) > 4 else ("fist" if h else "open")
            extra = dict(item[5]) if len(item) > 5 and isinstance(item[5], dict) else {}
            side = extra.pop("side", "L" if idx % 2 == 0 else "R")
            out.append(Arm(side, u, fo, hand=hand, hold=h, dy=dy, **extra))
        else:
            raise TypeError(f"Unsupported arm entry at index {idx}: {type(item).__name__}")
    return out


# ---------------------------------------------------------------------------
# Weapon Classification & Exact Prop Local Tip Coordinates (measured from SVG paths)
# ---------------------------------------------------------------------------

_BLADE_KEYS = ("khadga", "sword", "parashu", "khatvanga", "pattisha", "scimitar", "talwar", "dagger", "churi")
_POLEARM_KEYS = ("trishula", "vel", "bhala", "spear", "shula", "danda", "hala", "musala", "lance", "dhvaja", "tomara")
_DISCUS_KEYS = ("chakra", "sudarshana", "discus")
_BLUNT_KEYS = ("gada", "mudgara", "vajra", "mace", "hammer")
_ARCHERY_BOW_KEYS = ("dhanush", "bow", "pinaka", "sharanga", "gandiva", "kodanda")
_ARCHERY_ARROW_KEYS = ("bana", "arrow", "shara", "astra_arrow")
_SACRED_SOUND_KEYS = ("shankha", "ghanta", "damaru", "conch", "bell")
_SACRED_LASSO_KEYS = ("pasha", "nagapasha", "ankusha", "noose", "goad")
_SACRED_RADIANT_KEYS = ("padma", "lotus", "kapala", "rakshasa_head", "agni_jvala", "kalasha", "kamandalu", "akshamala", "japa_mala", "japamala", "ketaki")


def classify_weapon(hold: Optional[str]) -> str:
    """Map any prop/weapon name to its combat kinematic category."""
    if not hold:
        return "unarmed"
    k = str(hold).strip().lower()
    if any(tok in k for tok in _BLADE_KEYS):
        return "blade"
    if any(tok in k for tok in _POLEARM_KEYS):
        return "polearm"
    if any(tok in k for tok in _DISCUS_KEYS):
        return "discus"
    if any(tok in k for tok in _BLUNT_KEYS):
        return "blunt_thunder"
    if any(tok in k for tok in _ARCHERY_BOW_KEYS):
        return "archery_bow"
    if any(tok in k for tok in _ARCHERY_ARROW_KEYS):
        return "archery_arrow"
    if any(tok in k for tok in _SACRED_SOUND_KEYS):
        return "sacred_sound"
    if any(tok in k for tok in _SACRED_LASSO_KEYS):
        return "sacred_lasso"
    if any(tok in k for tok in _SACRED_RADIANT_KEYS):
        return "sacred_radiant"
    return "sacred_radiant"


# Exact prop-space (lx, ly) tip/focal coordinates measured directly from each prop's SVG geometry.
_PROP_LOCAL_TIP: Dict[str, Tuple[float, float]] = {
    "trishula_d": (0.0, -475.0),
    "trishula": (0.0, -430.0),
    "vel": (0.0, -340.0),
    "bhala": (0.0, -340.0),
    "khadga": (22.0, -270.0),
    "khatvanga": (0.0, -335.0),
    "chakra_d": (0.0, -92.0),
    "chakra": (0.0, -78.0),
    "gada": (0.0, -226.0),
    "gada_kaumodaki": (0.0, -255.0),
    "mudgara": (0.0, -272.0),
    "vajra": (0.0, -145.0),
    "dhanush_bare": (24.0, -80.0),
    "dhanush_d": (-135.0, -80.0),
    "dhanush": (-115.0, -75.0),
    "bana": (0.0, -335.0),
    "shankha_d": (20.0, -108.0),
    "shankha": (6.0, -104.0),
    "ghanta_d": (0.0, 30.0),
    "ghanta": (0.0, 26.0),
    "damaru": (0.0, -40.0),
    "damaru_prop": (0.0, -40.0),
    "ankusha": (0.0, -165.0),
    "pasha": (0.0, -110.0),
    "nagapasha": (0.0, -115.0),
    "padma_d": (0.0, -92.0),
    "padma": (0.0, -82.0),
    "nila_padma": (0.0, -88.0),
    "kapala": (0.0, -72.0),
    "rakshasa_head": (0.0, 32.0),
    "khadga_broad": (0.0, -340.0),
    "maha_khadga": (32.0, -640.0),
    "parashu": (-52.0, -268.0),
    "gada_spiked": (0.0, -245.0),
    "naga_gada": (0.0, -235.0),
    "shula": (0.0, -370.0),
    "tomara": (0.0, -280.0),
    "pattisha": (10.0, -680.0),
    "dhal": (0.0, -78.0),
    "maha_dhal": (0.0, -110.0),
}

_CAT_DEFAULT_TIP: Dict[str, Tuple[float, float]] = {
    "blade": (12.0, -245.0),
    "polearm": (0.0, -360.0),
    "discus": (0.0, -90.0),
    "blunt_thunder": (0.0, -195.0),
    "archery_bow": (16.0, -78.0),
    "archery_arrow": (0.0, -260.0),
    "sacred_sound": (0.0, -70.0),
    "sacred_lasso": (0.0, -135.0),
    "sacred_radiant": (0.0, -88.0),
    "unarmed": (0.0, -32.0),
}


def _arm_joints_for_view(
    arm: Arm,
    sw: float = 140.0,
    view: str = "front",
    facing: int = 1,
    fig: Optional[Figure] = None,
) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]]:
    """Compute exact (shoulder, elbow, wrist) in Figure design space matching crayon_human.py 1-to-1."""
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    if fig is not None:
        sw = float(getattr(fig, "sw", sw))
        v = _norm_view(getattr(fig, "view", v))
        fd = 1 if getattr(fig, "facing", fd) >= 0 else -1

    if v == "3/4":
        is_far = (arm.sd == fd) or bool(getattr(arm, "back", False))
        sw_a = sw * (0.72 if is_far else 0.94) - 6.0
        return arm.joints(sw_a)

    if v == "side":
        is_far = (arm.sd == fd) or bool(getattr(arm, "back", False))
        if fig is not None and hasattr(fig, "_body_metrics_side"):
            bm = fig._body_metrics_side()
            db = float(bm.get("db", 0.35))
        else:
            db = _clamp((sw - 110.0) / 70.0, 0.0, 1.0)
        sx = DESIGN_HEAD_X + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
        sy = 982.0 + float(arm.dy)
        prof = (getattr(fig, "legs", None) or {}).get("profile", 0) if fig is not None else 0
        u_ang = (arm.sd * float(arm.upper)) * fd
        if prof:
            bend = 22.0 if u_ang > 4.0 else 12.0
            f_ang = u_ang + bend
        else:
            raw_f = (arm.sd * float(arm.fore)) * fd
            # Exact match to crayon_human._arms_side elbow hinge constraint
            if (arm.sd * fd) < 0 and float(arm.fore) > float(arm.upper):
                f_ang = min(u_ang - 6.0, raw_f)
            else:
                f_ang = max(u_ang + 6.0, raw_f)
        ex = sx + fd * float(arm.ul) * math.sin(math.radians(u_ang))
        ey = sy + float(arm.ul) * math.cos(math.radians(u_ang))
        wx = ex + fd * float(arm.fl) * math.sin(math.radians(f_ang))
        wy = ey + float(arm.fl) * math.cos(math.radians(f_ang))
        return (sx, sy), (ex, ey), (wx, wy)

    # Exact front-view shoulder formula from crayon_human.py:
    sw_eff = (sw - 8.0) if abs(sw - 148.0) > 1e-3 else 140.0
    return arm.joints(sw_eff)


def _weapon_tip_point(
    arm: Arm,
    E: Tuple[float, float],
    W: Tuple[float, float],
    category: str,
    view: str = "front",
) -> Tuple[float, float, float]:
    """Compute exact rendered weapon head/tip (tx, ty) and orientation angle (deg) in Figure design space."""
    if category == "unarmed" or not arm.hold:
        dx, dy = W[0] - E[0], W[1] - E[1]
        ln = math.hypot(dx, dy) or 1.0
        tx = W[0] + (dx / ln) * 42.0
        ty = W[1] + (dy / ln) * 42.0
        return tx, ty, math.degrees(math.atan2(dy, dx))

    hold_name = str(arm.hold)
    lx, ly = _PROP_LOCAL_TIP.get(hold_name, _CAT_DEFAULT_TIP.get(category, (0.0, -100.0)))

    wrap_skip = getattr(
        Figure,
        "WRAP_SKIP",
        {"chakra", "kapala", "kamandalu", "kalasha", "soma_kalasha", "agni_jvala", "padma", "shankha"},
    )
    uses_wrap = (arm.hand in ("fist", "grip")) and (hold_name not in wrap_skip)

    if uses_wrap:
        gp = ch.GRIP.get(hold_name, {})
        m = -1.0 if (gp.get("mirror") and arm.sd < 0) else 1.0
        sc = float(gp.get("scale", 1.0))
        gp_dx = float(gp.get("dx", 0.0))
        gp_dy = float(gp.get("dy", 0.0))
        sx_p = sc * (m * lx - gp_dx)
        sy_p = sc * (ly - gp_dy)
    else:
        sx_p = lx
        sy_p = ly

    rad = math.radians(float(arm.hold_angle))
    ca, sa = math.cos(rad), math.sin(rad)
    ox = sx_p * ca - sy_p * sa
    oy = sx_p * sa + sy_p * ca
    tx = W[0] + float(arm.hold_dx) + ox
    ty = W[1] + float(arm.hold_dy) + oy
    ang_deg = math.degrees(math.atan2(oy, ox)) if (abs(ox) + abs(oy) > 1e-4) else -90.0
    return tx, ty, ang_deg


def design_to_canvas(
    x: float,
    y: float,
    px: float,
    py: float,
    ps: float = 1.0,
    pf: bool = False,
    tilt: float = 0.0,
    pose: str = "stand",
) -> Tuple[float, float]:
    """Transform a Figure design-space point (x, y) into exact placed canvas coordinates."""
    rx, ry = float(x), float(y)
    if abs(tilt) > 1e-4:
        piv_x, piv_y = (540.0, 1230.0) if pose == "stand" else (540.0, 1300.0)
        rad = math.radians(float(tilt))
        dx, dy = rx - piv_x, ry - piv_y
        rx = piv_x + dx * math.cos(rad) - dy * math.sin(rad)
        ry = piv_y + dx * math.sin(rad) + dy * math.cos(rad)
    sx = -ps if pf else ps
    cx = px + (rx - DESIGN_HEAD_X) * sx
    cy = py + (ry - DESIGN_HEAD_Y) * ps
    return cx, cy


def compute_weapon_tip_world(
    arm: Arm,
    sw: float = 140.0,
    view: str = "front",
    facing: int = 1,
    fig: Optional[Figure] = None,
    in_canvas: bool = False,
) -> Dict[str, Any]:
    """Compute exact forward-kinematics shoulder, elbow, wrist, and weapon tip for `arm`."""
    S, E, W = _arm_joints_for_view(arm, sw=sw, view=view, facing=facing, fig=fig)
    cat = classify_weapon(arm.hold)
    tx, ty, tip_ang = _weapon_tip_point(arm, E, W, cat, view=view)
    res: Dict[str, Any] = {
        "shoulder": S,
        "elbow": E,
        "wrist": W,
        "tip": (tx, ty),
        "tip_angle": tip_ang,
        "category": cat,
        "hold": arm.hold,
    }
    if in_canvas and fig is not None and hasattr(fig, "px"):
        px, py, ps = float(fig.px), float(fig.py), float(fig.ps)
        pf = bool(getattr(fig, "pf", False))
        tilt = float(getattr(fig, "tilt", 0.0))
        pose = str(getattr(fig, "pose", "stand"))
        res["canvas_wrist"] = design_to_canvas(W[0], W[1], px, py, ps, pf=pf, tilt=tilt, pose=pose)
        res["canvas_tip"] = design_to_canvas(tx, ty, px, py, ps, pf=pf, tilt=tilt, pose=pose)
    return res


# ---------------------------------------------------------------------------
# 5 Signature Multi-Arm Combat Combos Registry (`MULTI_ARM_COMBOS`)
# ---------------------------------------------------------------------------

MULTI_ARM_COMBOS: Dict[str, Dict[str, Any]] = {
    "all_weapons_barrage": {
        "label": "All-Weapons Barrage",
        "sanskrit": "Sarva-Ayudha-Varsha",
        "description": "Cinema-grade staggered full-arsenal wave: upper tiers parry/guard while lower & mid blades, polearms, chakras, and maces snap through whip-extensions.",
        "stagger": 0.19,
        "energy": 1.08,
        "fan_boost": 1.02,
        "whirl_bias": 0.15,
        "guard_bias": 0.45,
        "raudra_boost": 0.38,
        "legs": (28.0, 30.0, 3.0),
        "tilt_amp": 6.2,
        "head_tilt_amp": -3.2,
        "expression": "angry",
        "mouth": "grit",
        "aura_color": "#e07030",
        "aura_style": "divine",
    },
    "divine_whirlwind_slash": {
        "label": "Divine Whirlwind Slash",
        "sanskrit": "Chakra-Vayu-Samhara",
        "description": "Cyclonic rotational flurry with strong torso counter-torque recoil, opposing staggered sweeps, and blazing golden-vermilion crescent smears.",
        "stagger": 0.21,
        "energy": 1.18,
        "fan_boost": 1.14,
        "whirl_bias": 1.0,
        "guard_bias": 0.25,
        "raudra_boost": 0.48,
        "legs": (30.0, 32.0, 2.0),
        "tilt_amp": 7.8,
        "head_tilt_amp": -4.0,
        "expression": "angry",
        "mouth": "ah",
        "aura_color": "#e8a838",
        "aura_style": "divine",
    },
    "astra_full_unleash": {
        "label": "Astra Full Unleash",
        "sanskrit": "Divyastra-Prakasha",
        "description": "Staggered celestial mandorla elevation where lower sacred emblems brace and upper divine weapons whip into solar bursts, lightning, and sound waves.",
        "stagger": 0.18,
        "energy": 1.14,
        "fan_boost": 1.12,
        "whirl_bias": 0.25,
        "guard_bias": 0.30,
        "raudra_boost": 0.28,
        "legs": (26.0, 28.0, 4.0),
        "tilt_amp": 4.4,
        "head_tilt_amp": -2.4,
        "expression": "stern",
        "mouth": "grit",
        "aura_color": "#e8a838",
        "aura_style": "divine",
    },
    "shield_and_counter": {
        "label": "Shield and Counter",
        "sanskrit": "Kavacha-Pratighata",
        "description": "Parry-while-countering choreography: upper tiers lock into high defensive deflections while lower combat arms coil and explode into forward counter-thrusts.",
        "stagger": 0.22,
        "energy": 1.06,
        "fan_boost": 0.96,
        "whirl_bias": 0.0,
        "guard_bias": 1.0,
        "raudra_boost": 0.32,
        "legs": (30.0, 28.0, 2.5),
        "tilt_amp": -5.6,
        "head_tilt_amp": 3.0,
        "expression": "stern",
        "mouth": "grit",
        "aura_color": "#d97724",
        "aura_style": "divine",
    },
    "raudra_final_strike": {
        "label": "Raudra Final Strike",
        "sanskrit": "Maharaudra-Antima",
        "description": "Maximum-wrath finishing climax: deep grounded lunge, violent whip-extension smears, counter-torque recoil, and cataclysmic forward drive.",
        "stagger": 0.16,
        "energy": 1.24,
        "fan_boost": 1.10,
        "whirl_bias": 0.25,
        "guard_bias": 0.15,
        "raudra_boost": 1.00,
        "legs": (31.0, 33.0, 3.0),
        "tilt_amp": 7.4,
        "head_tilt_amp": -4.4,
        "expression": "fierce_raudra",
        "mouth": "ah",
        "aura_color": "#c94236",
        "aura_style": "raudra",
    },
}


def _resolve_combo(combo: str) -> Tuple[str, Dict[str, Any]]:
    key = str(combo or "all_weapons_barrage").strip().lower().replace("-", "_").replace(" ", "_")
    if key not in MULTI_ARM_COMBOS:
        valid = ", ".join(MULTI_ARM_COMBOS.keys())
        raise ValueError(f"Unknown multi-arm combo {combo!r}. Valid combos: {valid}")
    return key, MULTI_ARM_COMBOS[key]


# ---------------------------------------------------------------------------
# Cinema-Grade Non-Linear Martial Whip Envelope (Anticipation -> Whip -> Recoil -> Settle)
# ---------------------------------------------------------------------------

def _strike_envelope(u: float) -> Dict[str, Any]:
    """Decompose local arm phase `u` in [0, 1] into a 4-stage martial whip combat curve.

    Stages:
      1. Anticipation coil (0.00..0.28): slow-out pullback (-0.24 -> -1.00), negative ang_vel.
      2. Explosive whip-extension (0.28..0.48): rapid quintic snap (-1.00 -> +1.08 overshoot),
         generating a crisp instantaneous angular velocity spike (`ang_vel` -> +1.00).
      3. Impact recoil & elastic follow-through (0.48..0.68): damped settle (+1.08 -> +0.52)
         with subtle micro-rebound.
      4. Organic recovery settle (0.68..1.00): smooth return (+0.52 -> -0.24).
    """
    u = float(u) % 1.0
    if u < 0.24:
        t = u / 0.24
        s = _smoothstep(t)
        swing = _lerp(-0.24, -1.00, s)
        ang_vel = -0.42 * (4.0 * t * (1.0 - t))
        vel = abs(ang_vel)
        flash = 0.12 * (1.0 - s)
        recoil = -0.48 * s
        whip_snap = 0.0
        stage = "anticipation"
    elif u < 0.52:
        t = (u - 0.24) / 0.28
        s = _smootherstep(t)
        swing = _lerp(-1.00, 1.08, s)
        # Sharp quintic derivative peak during explosive whip-extension
        deriv = 30.0 * (t * t) * ((1.0 - t) ** 2) / 1.875
        ang_vel = _clamp(0.26 + 0.74 * deriv, 0.0, 1.0)
        vel = ang_vel
        flash = _smoothstep(_clamp01((t - 0.14) / 0.86))
        recoil = _lerp(-0.48, 1.00, s)
        whip_snap = deriv
        stage = "whip"
    elif u < 0.72:
        t = (u - 0.52) / 0.20
        s = _smoothstep(t)
        bounce = 0.09 * math.sin(math.pi * 2.0 * t) * (1.0 - t)
        swing = _lerp(1.08, 0.50, s) + bounce
        ang_vel = _lerp(0.68, -0.16, s)
        vel = _clamp01(_lerp(0.88, 0.34, s))
        flash = _lerp(1.00, 0.50, s)
        recoil = _lerp(1.00, 0.26, s)
        whip_snap = max(0.0, 0.55 * (1.0 - t))
        stage = "impact_hold"
    else:
        t = (u - 0.72) / 0.28
        s = _smoothstep(t)
        swing = _lerp(0.50, -0.24, s)
        ang_vel = -0.28 * math.sin(math.pi * t)
        vel = _lerp(0.32, 0.12, s)
        flash = _lerp(0.50, 0.12, s)
        recoil = _lerp(0.26, -0.10, s)
        whip_snap = 0.0
        stage = "settle"

    pulse = 0.5 - 0.5 * math.cos(2.0 * math.pi * u)
    return {
        "u": u,
        "swing": swing,
        "vel": _clamp01(vel),
        "ang_vel": _clamp(ang_vel, -1.0, 1.0),
        "flash": _clamp01(flash),
        "pulse": pulse,
        "recoil": recoil,
        "whip_snap": _clamp01(whip_snap),
        "stage": stage,
    }


def _assign_arm_role(
    arm: Arm,
    tier: int,
    total_tiers: int,
    combo_key: str,
    cat: str,
    is_far: bool = False,
) -> str:
    """Assign an organic tactical martial role so upper/lower arms parry-while-countering."""
    hold_l = str(arm.hold or "").lower()
    if "dhal" in hold_l or "shield" in hold_l:
        return "parry_guard"
    if "rakshasa_head" in hold_l:
        return "rear_counterbalance"
    if combo_key == "shield_and_counter":
        # Upper arms lock into high defensive parry while lower/mid arms explode into counters!
        if tier >= max(1, total_tiers - 1):
            return "parry_guard"
        return "thrust_counter" if cat in ("polearm", "unarmed", "archery_arrow") else "whip_slash"
    if combo_key == "all_weapons_barrage":
        # Classic parry-while-countering on multi-arm deities: top/guarding tier parries while lower/mid thrust/slash
        if total_tiers >= 3 and tier == total_tiers - 1 and is_far:
            return "parry_guard"
        if total_tiers >= 4 and tier == 0 and is_far:
            return "rear_counterbalance"
        if cat == "polearm":
            return "thrust_counter"
        if cat == "discus":
            return "orbital_launch"
        if cat == "blunt_thunder":
            return "overhead_cleave"
        return "whip_slash"
    if combo_key == "divine_whirlwind_slash":
        if cat == "discus":
            return "orbital_launch"
        if tier == total_tiers - 1 and cat in ("sacred_sound", "sacred_radiant"):
            return "parry_guard"
        return "whip_slash"
    if combo_key == "astra_full_unleash":
        if tier == 0 and cat in ("sacred_sound", "sacred_radiant", "blunt_thunder"):
            return "parry_guard"
        return "orbital_launch" if cat == "discus" else "thrust_counter"
    # raudra_final_strike
    if cat in ("blunt_thunder", "blade"):
        return "overhead_cleave"
    return "thrust_counter"


def compute_torso_recoil(
    arm_metas: Sequence[Dict[str, Any]],
    spec: Dict[str, Any],
    u_master: float,
    fd: int = 1,
) -> Dict[str, float]:
    """Compute realistic torso counter-torque recoil & secondary sway from active arm momentum."""
    u_master = _clamp01(_safe_float(u_master, 0.5))
    fd = -1 if int(fd) < 0 else 1
    net_torque = 0.0
    net_forward_drive = 0.0
    peak_whip = 0.0
    weight_sum = 0.0
    for m in arm_metas:
        if not isinstance(m, dict):
            continue
        alpha_m = _clamp01(_safe_float(m.get("alpha", 1.0), 1.0))
        if alpha_m <= 0.05:
            continue
        av = _safe_float(m.get("ang_vel", 0.0), 0.0)
        rec_m = _safe_float(m.get("recoil", 0.0), 0.0)
        sd = -1.0 if m.get("side") == "L" else 1.0
        cat = str(m.get("category", "unarmed"))
        role_m = str(m.get("role", "whip_slash"))
        role_w = 0.15 if role_m == "idle_rest" else (0.45 if role_m == "guard_stance" else (0.68 if role_m in ("parry_guard", "parry_lock") else 1.05))
        weight = (1.28 if cat in ("blade", "polearm", "blunt_thunder") else 0.88) * alpha_m * role_w
        # Counter-torque opposes arm acceleration around the spine
        net_torque += -sd * av * weight
        net_forward_drive += rec_m * weight
        peak_whip = max(peak_whip, abs(av) * alpha_m)
        weight_sum += alpha_m

    n_eff = max(1.0, weight_sum if weight_sum > 0.25 else float(len(arm_metas) or 1))
    # Tighter angular-momentum coupling with smooth non-linear saturation for visible counter-torque
    raw_torque = net_torque / (n_eff * 0.46)
    raw_drive = net_forward_drive / (n_eff * 0.56)
    norm_torque = _clamp(math.tanh(raw_torque * 1.15), -1.0, 1.0)
    norm_drive = _clamp(math.tanh(raw_drive * 1.10), -1.0, 1.0)
    breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * u_master)

    tilt_base = float(spec.get("tilt_amp", 5.4))
    # Dynamic forward strike lean + opposing shoulder counter-torque whip
    whip_pulse = 0.45 + 0.55 * peak_whip
    tilt = _clamp(
        (tilt_base * 0.72 * norm_drive + tilt_base * 0.92 * norm_torque + 1.8 * whip_pulse * math.sin(2.0 * math.pi * u_master)) * fd,
        -12.5,
        12.5,
    )
    # Crisp head counter-stabilization keeps eyes locked on target during torso whip
    head_tilt = _clamp(-tilt * 0.54 + float(spec.get("head_tilt_amp", -2.5)) * 0.38 * fd, -8.2, 8.2)
    head_nod_dy = _clamp(2.8 + 5.2 * max(0.0, norm_drive) + 2.4 * breath + 1.4 * peak_whip, 0.0, 11.5)
    whip_lag = math.sin(2.0 * math.pi * (u_master - 0.11))
    hair_sway = round((-tilt * 1.68) + (8.5 + 5.5 * peak_whip) * whip_lag + 3.4 * fd, 2)
    cloth_sway = round((-tilt * 1.32) + (7.2 + 4.2 * peak_whip) * whip_lag + 2.6 * fd, 2)
    pallu_sway = round((-tilt * 1.92) + (10.8 + 6.0 * peak_whip) * whip_lag + 4.4 * fd, 2)
    jewel_sway = round((-tilt * 0.98) + 5.4 * math.sin(2.0 * math.pi * (u_master - 0.06)), 2)

    return {
        "tilt": round(tilt, 2),
        "head_tilt": round(head_tilt, 2),
        "head_nod_dy": round(head_nod_dy, 2),
        "hair_sway": hair_sway,
        "cloth_sway": cloth_sway,
        "pallu_sway": pallu_sway,
        "jewel_sway": jewel_sway,
        "stance_shift": round(norm_drive * 4.6 + norm_torque * 1.8, 2),
        "peak_whip": round(peak_whip, 3),
    }


# ---------------------------------------------------------------------------
# Face & Crown Clearance Guard (Zero Face Occlusion without Damping Wide Sweeps)
# ---------------------------------------------------------------------------

def _wrap_angle_deg(a: float) -> float:
    return (float(a) + 180.0) % 360.0 - 180.0


def _weapon_hits_face_box(
    W: Tuple[float, float],
    T: Tuple[float, float],
    view: str,
    facing: int,
    total_tiers: int,
) -> bool:
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    wx, wy = float(W[0]), float(W[1])
    tx, ty = float(T[0]), float(T[1])
    if v == "side":
        x_lo = -96.0 if total_tiers >= 5 else -58.0
        x_hi = 226.0 if total_tiers >= 5 else 168.0
        y_lo = 400.0 if total_tiers >= 5 else 445.0
        y_hi = 870.0
        for k in range(1, 9):
            u = k / 8.0
            px = wx + (tx - wx) * u
            py = wy + (ty - wy) * u
            fwd_x = (px - DESIGN_HEAD_X) * fd
            if x_lo <= fwd_x <= x_hi and y_lo <= py <= y_hi:
                return True
        return False
    crown_half_w = 264.0 if total_tiers >= 5 else (196.0 if v == "3/4" else 184.0)
    y_lo = 365.0
    y_hi = 865.0
    for k in range(1, 9):
        u = k / 8.0
        px = wx + (tx - wx) * u
        py = wy + (ty - wy) * u
        if abs(px - DESIGN_HEAD_X) < crown_half_w and y_lo <= py <= y_hi:
            return True
    return False


def _enforce_face_clearance(
    arm: Arm,
    sw: float,
    tier: int,
    view: str = "front",
    facing: int = 1,
    total_tiers: int = 2,
) -> Arm:
    """Ensure wrist AND full weapon shaft/tip stay cleanly outside the deity's face & crown zone across all 3 views."""
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    sd = arm.sd
    upper = _safe_float(arm.upper, 45.0)
    fore = _safe_float(arm.fore, 60.0)
    hold_ang = _safe_float(arm.hold_angle, 0.0)

    cand = _clone_arm(arm, upper=round(upper, 2), fore=round(fore, 2), hold_angle=round(hold_ang, 2))
    _, E, (wx, wy) = _arm_joints_for_view(cand, sw=sw, view=v, facing=fd)

    if v == "side":
        # Protect side-profile face, nose, eye, and multi-head mukuta crowns from upper-arm & weapon intrusion
        fwd_x = (wx - DESIGN_HEAD_X) * fd
        x_lo = -96.0 if total_tiers >= 5 else -58.0
        x_hi = 226.0 if total_tiers >= 5 else 168.0
        y_lo = 400.0 if total_tiers >= 5 else 445.0
        if x_lo <= fwd_x <= x_hi and y_lo <= wy <= 870.0:
            s_fwd = float(sd * fd)
            u_des = upper * s_fwd
            f_des = fore * s_fwd
            if u_des >= 0.0:
                u_des = _clamp(u_des - (24.0 if total_tiers >= 5 else 20.0), 24.0, 122.0)
                f_des = _clamp(f_des - (18.0 if total_tiers >= 5 else 14.0), max(u_des + 14.0, 52.0), 134.0)
                upper = s_fwd * u_des
                fore = s_fwd * f_des
            else:
                u_des = _clamp(u_des - 16.0, -88.0, -38.0)
                f_des = _clamp(f_des - 12.0, u_des + 16.0, -10.0)
                upper = s_fwd * u_des
                fore = s_fwd * f_des
            cand = _clone_arm(cand, upper=round(upper, 2), fore=round(fore, 2))

        # Check full weapon segment W -> T in side view and angle outward/forward if shaft crosses face/crowns
        if cand.hold:
            cat = classify_weapon(cand.hold)
            _, E2, W2 = _arm_joints_for_view(cand, sw=sw, view=v, facing=fd)
            tx, ty, _ = _weapon_tip_point(cand, E2, W2, cat, view=v)
            if _weapon_hits_face_box(W2, (tx, ty), v, fd, total_tiers):
                s_fwd = float(sd * fd)
                u_des = float(cand.upper) * s_fwd
                f_des = float(cand.fore) * s_fwd
                if u_des >= 0.0:
                    u_des = _clamp(u_des - 18.0, 26.0, 114.0)
                    f_des = _clamp(f_des - 16.0, max(u_des + 12.0, 54.0), 126.0)
                    cand = _clone_arm(cand, upper=round(s_fwd * u_des, 2), fore=round(s_fwd * f_des, 2))
                for step in range(1, 6):
                    test_ha = _clamp(float(cand.hold_angle) + fd * (14.0 * step), -86.0, 86.0)
                    test_c = _clone_arm(cand, hold_angle=round(test_ha, 1))
                    _, Et, Wt = _arm_joints_for_view(test_c, sw=sw, view=v, facing=fd)
                    ttx, tty, _ = _weapon_tip_point(test_c, Et, Wt, cat, view=v)
                    if not _weapon_hits_face_box(Wt, (ttx, tty), v, fd, total_tiers):
                        cand = test_c
                        break
        return cand

    # Front & 3/4 views: wider crown & cheek clearance corridor for multi-head deities (Ravana 10-arm) & high bent arms (Shiva trishula)
    crown_half_w = 264.0 if (total_tiers >= 5 and wy < 800.0) else (206.0 if v == "3/4" else 196.0)
    if abs(wx - DESIGN_HEAD_X) < crown_half_w and 365.0 <= wy <= 895.0:
        deficit = crown_half_w - abs(wx - DESIGN_HEAD_X)
        if wy < 780.0:
            # Push steep upward-folded forearms (e.g. fore > 135) cleanly outward away from ear/crown
            upper = _clamp(upper + (14.0 + deficit * 0.16) if upper < 110.0 else upper - (12.0 + deficit * 0.16), 44.0, 142.0)
            fore = _clamp(fore - (18.0 + deficit * 0.24) if fore > 128.0 else fore + (10.0 + deficit * 0.14), 56.0, 136.0)
        else:
            upper = _clamp(upper + 14.0 + deficit * 0.16, 40.0, 144.0)
            fore = _clamp(fore + 16.0 + deficit * 0.18, 46.0, 144.0)
        cand = _clone_arm(cand, upper=round(upper, 2), fore=round(fore, 2))

    # Keep high-raised polearms (e.g. Shiva's Trishula) fanned cleanly away from the ear/hair in front & 3/4 views
    cat = classify_weapon(cand.hold)
    if cat == "polearm" and float(cand.fore) > 140.0 and abs(wx - DESIGN_HEAD_X) < 245.0:
        cand = _clone_arm(
            cand,
            upper=round(_clamp(float(cand.upper) + 12.0, 56.0, 138.0), 2),
            fore=round(_clamp(float(cand.fore) - 24.0, 108.0, 136.0), 2),
            hold_angle=round(float(cand.hold_angle) + sd * 14.0, 1),
        )
        hold_ang = float(cand.hold_angle)

    # Keep long blades/polearms/maces angled outward rather than cutting across the face or crowns
    if cat in ("blade", "polearm", "blunt_thunder", "archery_arrow", "sacred_lasso"):
        max_inward = -8.0 if total_tiers >= 5 else 8.0
        if sd < 0 and hold_ang > max_inward:
            hold_ang = min(hold_ang, max_inward)
        elif sd > 0 and hold_ang < -max_inward:
            hold_ang = max(hold_ang, -max_inward)
        cand = _clone_arm(cand, hold_angle=round(hold_ang, 2))

        # Verify full weapon segment W -> T clears the face/crown corridor
        _, E2, W2 = _arm_joints_for_view(cand, sw=sw, view=v, facing=fd)
        tx, ty, _ = _weapon_tip_point(cand, E2, W2, cat, view=v)
        if _weapon_hits_face_box(W2, (tx, ty), v, fd, total_tiers):
            for step in range(1, 6):
                test_ha = _clamp(float(cand.hold_angle) + sd * (14.0 * step), -135.0, 135.0)
                test_c = _clone_arm(cand, hold_angle=round(test_ha, 1))
                _, Et, Wt = _arm_joints_for_view(test_c, sw=sw, view=v, facing=fd)
                ttx, tty, _ = _weapon_tip_point(test_c, Et, Wt, cat, view=v)
                if not _weapon_hits_face_box(Wt, (ttx, tty), v, fd, total_tiers):
                    cand = test_c
                    break

    return cand


def _lock_weapon_grip(
    arm: Arm,
    cat: str,
    view: str = "front",
    sw: float = 140.0,
    facing: int = 1,
) -> Arm:
    """Enforce zero-float hand-locked grips, visible finger-wrap clasps, and natural wrist-to-forearm alignment."""
    if not arm.hold:
        return _clone_arm(arm, hold_dx=0.0, hold_dy=0.0)
    v = _norm_view(view)
    fd = 1 if int(facing) >= 0 else -1
    hold_name = str(arm.hold)
    hold_l = hold_name.lower()
    wrap_skip = getattr(
        Figure,
        "WRAP_SKIP",
        {"chakra", "kapala", "kamandalu", "kalasha", "soma_kalasha", "agni_jvala", "padma", "shankha"},
    )

    hand_use = arm.hand
    ha = _safe_float(arm.hold_angle, 0.0)

    # 1. Enforce finger-wrap clasp (`hand="fist"`) on ALL wrappable weapons & sacred props (including chakra_d point-spin, padma_d stem, shankha_d, ghanta_d, damaru)
    if hold_name not in wrap_skip:
        hand_use = "fist"
    elif "kapala" in hold_l:
        hand_use = "open"
        ha = _clamp(ha, -14.0, 14.0)
    elif "padma" in hold_l or "lotus" in hold_l:
        ha = _clamp(ha, -22.0, 22.0)
    elif "shankha" in hold_l:
        ha = _clamp(ha, -28.0, 28.0)

    # Keep delicate sacred objects cleanly upright within natural wrist tilt
    if "padma" in hold_l or "lotus" in hold_l:
        ha = _clamp(ha, -24.0, 24.0)
    elif "shankha" in hold_l:
        ha = _clamp(ha, -32.0, 32.0)
    elif "kapala" in hold_l:
        ha = _clamp(ha, -14.0, 14.0)

    cand = _clone_arm(arm, hand=hand_use, hold_dx=0.0, hold_dy=0.0, hold_angle=round(ha, 1))

    # 2. Biomechanical wrist-to-forearm alignment for shafted combat weapons (zero backward-through-forearm folding!)
    if cat in ("blade", "polearm", "blunt_thunder", "archery_arrow"):
        _, E, W = _arm_joints_for_view(cand, sw=sw, view=v, facing=fd)
        dx_f, dy_f = W[0] - E[0], W[1] - E[1]
        if math.hypot(dx_f, dy_f) > 1e-3:
            fa_ang = math.degrees(math.atan2(dy_f, dx_f))
            tx, ty, wp_ang = _weapon_tip_point(cand, E, W, cat, view=v)
            diff = _wrap_angle_deg(wp_ang - fa_ang)
            max_bend = 100.0 if v == "side" else 104.0
            if abs(diff) > max_bend:
                # Choose the outward candidate at fa_ang +/- max_bend that keeps the weapon pointing away from the torso/face
                best_ha = ha
                best_score = -1e18
                for sign_b in (-1.0, 1.0):
                    tgt_wp = fa_ang + sign_b * max_bend
                    delta = _wrap_angle_deg(tgt_wp - wp_ang)
                    cand_ha = _wrap_angle_deg(ha + delta)
                    c_try = _clone_arm(cand, hold_angle=round(cand_ha, 1))
                    t_x, t_y, _ = _weapon_tip_point(c_try, E, W, cat, view=v)
                    if v == "side":
                        # Strongly prefer forward-pointing weapon tips in side view, and avoid stabbing downward into own legs
                        fwd_reach = (t_x - W[0]) * fd
                        score = fwd_reach * 1.6 - max(0.0, t_y - 1420.0) * 1.2 - abs(delta) * 0.25
                    else:
                        # Strongly prefer outward reach away from torso centerline on the arm's own side
                        outward = (t_x - W[0]) * float(cand.sd)
                        dist_body = abs(t_x - DESIGN_HEAD_X)
                        score = outward * 1.5 + dist_body * 0.6 - abs(delta) * 0.20
                    if score > best_score:
                        best_score = score
                        best_ha = cand_ha
                cand = _clone_arm(cand, hold_angle=round(best_ha, 1))

    return cand


# ---------------------------------------------------------------------------
# Ravana 10-Arm / 20-Arm War Arsenal Builder (`ravana_war_arms`)
# ---------------------------------------------------------------------------

def ravana_war_arms(n_arms: int = 10) -> List[Arm]:
    """Build Dashagriva Ravana's iconic 10-arm (default) or 20-arm depth-layered war arsenal."""
    ring1: List[Arm] = [
        Arm("L", 34.0, 18.0, ul=184.0, fl=174.0, hand="fist", hold="khadga_broad", hold_angle=-28.0, dy=20.0, back=False),
        Arm("R", 34.0, 18.0, ul=184.0, fl=174.0, hand="fist", hold="khadga", hold_angle=28.0, dy=20.0, back=False),
        Arm("L", 62.0, 70.0, ul=194.0, fl=184.0, hand="fist", hold="parashu", hold_angle=-34.0, dy=8.0, back=False),
        Arm("R", 62.0, 70.0, ul=194.0, fl=184.0, hand="fist", hold="gada_spiked", hold_angle=34.0, dy=8.0, back=False),
        Arm("L", 88.0, 96.0, ul=204.0, fl=194.0, hand="fist", hold="dhanush_d", hold_angle=-14.0, dy=-4.0, back=True),
        Arm("R", 88.0, 96.0, ul=204.0, fl=194.0, hand="fist", hold="trishula_d", hold_angle=36.0, dy=-4.0, back=True),
        Arm("L", 110.0, 118.0, ul=212.0, fl=200.0, hand="fist", hold="pasha", hold_angle=-32.0, dy=-16.0, back=True),
        Arm("R", 110.0, 118.0, ul=212.0, fl=200.0, hand="fist", hold="shula", hold_angle=42.0, dy=-16.0, back=True),
        Arm("L", 128.0, 136.0, ul=216.0, fl=204.0, hand="fist", hold="tomara", hold_angle=-44.0, dy=-26.0, back=True),
        Arm("R", 128.0, 136.0, ul=216.0, fl=204.0, hand="fist", hold="vajra", hold_angle=44.0, dy=-26.0, back=True),
    ]
    if int(n_arms) < 16:
        return ring1

    ring2: List[Arm] = [
        Arm("L", 56.0, 44.0, ul=176.0, fl=166.0, hand="fist", hold="dhal", hold_angle=-14.0, dy=10.0, back=True),
        Arm("R", 56.0, 44.0, ul=176.0, fl=166.0, hand="fist", hold="mudgara", hold_angle=26.0, dy=10.0, back=True),
        Arm("L", 84.0, 98.0, ul=194.0, fl=182.0, hand="fist", hold="bhala", hold_angle=-30.0, dy=-2.0, back=True),
        Arm("R", 84.0, 98.0, ul=194.0, fl=182.0, hand="fist", hold="bana", hold_angle=32.0, dy=-2.0, back=True),
        Arm("L", 105.0, 116.0, ul=196.0, fl=184.0, hand="fist", hold="khadga", hold_angle=-34.0, dy=-13.0, back=True),
        Arm("R", 105.0, 116.0, ul=196.0, fl=184.0, hand="fist", hold="parashu", hold_angle=34.0, dy=-13.0, back=True),
        Arm("L", 121.0, 129.0, ul=188.0, fl=176.0, hand="fist", hold="gada", hold_angle=-34.0, dy=-22.0, back=True),
        Arm("R", 121.0, 129.0, ul=188.0, fl=176.0, hand="fist", hold="khadga_broad", hold_angle=34.0, dy=-22.0, back=True),
        Arm("L", 132.0, 138.0, ul=178.0, fl=166.0, hand="fist", hold="nagapasha", hold_angle=-38.0, dy=-28.0, back=True),
        Arm("R", 132.0, 138.0, ul=178.0, fl=166.0, hand="fist", hold="trishula", hold_angle=38.0, dy=-28.0, back=True),
    ]
    return ring1 + ring2


# ---------------------------------------------------------------------------
# 1. Organic Staggered Per-Weapon Kinematic Strike Engine (`weapon_arm_kinematics`)
# ---------------------------------------------------------------------------

def weapon_arm_kinematics(
    arm: Arm,
    tier: int = 0,
    total_tiers: int = 2,
    combo: str = "all_weapons_barrage",
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    sw: float = 140.0,
    side_combat_fan: bool = False,
    arm_override: Optional[Dict[str, Any]] = None,
) -> Tuple[Arm, Dict[str, Any]]:
    """Compute cinema-grade staggered martial kinematics for a single Arm.

    Features:
      - 4-stage whip envelope (anticipation coil -> explosive whip -> impact recoil -> settle).
      - Overlapping action lag (forearm trails shoulder by 0.045, wrist trails by 0.085).
      - Role-based parry-while-countering stances & crisp 3/4 + side foreshortening.
      - Optional `arm_override` dict (`speed`, `phase_offset`, `role`, `energy`/`amplitude`,
        `upper_offset`, `fore_offset`, `hold_angle_offset`, `upper`, `fore`, `hold_angle`, `back`).
    """
    combo_key, spec = _resolve_combo(combo)
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    sd = arm.sd
    side = "L" if sd < 0 else "R"
    cat = classify_weapon(arm.hold)
    ovr = dict(arm_override or {})

    # Optional per-arm speed & phase modulation (NaN/Inf safe)
    spd = _clamp(_safe_float(ovr.get("speed", 1.0), 1.0), 0.10, 4.0)
    ph_off = _safe_float(ovr.get("phase_offset", 0.0), 0.0)
    base_phase = _safe_float(phase, 0.5)
    u_arm = (base_phase * spd + ph_off) % 1.0

    is_far_view = (sd == fd) if v in ("3/4", "side") else bool(getattr(arm, "back", False))
    raw_role = str(ovr.get("role") or "").strip().lower()
    if raw_role in ("strike", "attack"):
        role = "thrust_counter" if cat in ("polearm", "unarmed", "archery_arrow") else "whip_slash"
    elif raw_role in ("parry", "block"):
        role = "parry_guard"
    elif raw_role in ("guard", "defend", "brace"):
        role = "guard_stance"
    elif raw_role in ("idle", "rest", "calm"):
        role = "idle_rest"
    elif raw_role:
        role = raw_role
    else:
        role = _assign_arm_role(arm, tier, total_tiers, combo_key, cat, is_far=is_far_view)

    # Parry-guard arms counter-phase against striking arms so defense & counter-attack interlock!
    if role == "parry_guard":
        u_arm = (u_arm + 0.42) % 1.0

    # Overlapping action: shoulder leads, forearm lags by 0.045, wrist/weapon lags by 0.085!
    env = _strike_envelope(u_arm)
    env_fore = _strike_envelope((u_arm - 0.045) % 1.0)
    env_wrist = _strike_envelope((u_arm - 0.085) % 1.0)

    sw_u = env["swing"]
    sw_f = env_fore["swing"]
    sw_w = env_wrist["swing"]
    vel = env["vel"]
    ang_vel = env["ang_vel"]
    flash = env["flash"]
    pulse = env["pulse"]
    whip_snap = env["whip_snap"]

    amp_mul = float(ovr.get("amplitude", ovr.get("energy", 1.0)))
    energy = float(spec["energy"]) * amp_mul
    fan = float(spec["fan_boost"])
    whirl = float(spec["whirl_bias"])
    guard = float(spec["guard_bias"])
    raudra = float(spec["raudra_boost"])

    u0 = float(arm.upper)
    f0 = float(arm.fore)
    ul0 = float(arm.ul)
    fl0 = float(arm.fl)
    dy0 = float(arm.dy)
    ha0 = float(arm.hold_angle)

    ext_u = _clamp01(0.5 + 0.5 * sw_u)
    ext_f = _clamp01(0.5 + 0.5 * sw_f)

    du = 0.0
    df = 0.0
    ul_mul = 1.0
    fl_mul = 1.0
    ddy = 0.0
    dha = 0.0
    new_hand = arm.hand

    if cat == "blade":
        # Wide whip cleave: high coil -> explosive diagonal slash with wrist whip drag
        du = (4.0 * fan - 30.0 * sw_u) * energy
        df = (6.0 * fan - 26.0 * sw_f) * energy
        dha = sd * (8.0 + 32.0 * sw_w) * energy
        ddy = -8.0 + 10.0 * sw_u
        ul_mul = _lerp(0.86, 1.13, ext_u) + 0.04 * whip_snap
        fl_mul = _lerp(0.84, 1.15, ext_f) + 0.05 * whip_snap
        new_hand = "fist"

    elif cat == "polearm":
        # Coiled pullback -> explosive forward/outward trident thrust with big radial extension
        du = (6.0 * fan + 29.0 * sw_u) * energy
        df = (4.0 * fan + 25.0 * sw_f) * energy
        ul_mul = _lerp(0.76, 1.15, ext_u) + 0.05 * whip_snap
        fl_mul = _lerp(0.75, 1.16, ext_f) + 0.06 * whip_snap
        dha = sd * (6.0 + 24.0 * sw_w) * energy
        ddy = -4.0 - 12.0 * sw_u
        new_hand = "fist"

    elif cat == "discus":
        # Wide orbital launch swing + rapid spinning chakra whirl
        du = (4.0 * fan + 25.0 * sw_u) * energy
        df = (4.0 * fan + 23.0 * sw_f) * energy
        dha = sd * (28.0 * math.sin(2.0 * math.pi * env_wrist["u"]) + 18.0 * sw_w)
        ul_mul = _lerp(0.86, 1.13, ext_u)
        fl_mul = _lerp(0.85, 1.14, ext_f)
        ddy = -8.0 - 10.0 * sw_u
        new_hand = "open" if arm.hand == "open" else arm.hand

    elif cat == "blunt_thunder":
        # Heavy overhead raise -> crushing downward thunder smash
        du = (8.0 * fan - 32.0 * sw_u) * energy
        df = (8.0 * fan - 25.0 * sw_f) * energy
        dha = sd * (10.0 + 30.0 * sw_w) * energy
        ul_mul = _lerp(0.84, 1.14, ext_u) + 0.04 * whip_snap
        fl_mul = _lerp(0.83, 1.15, ext_f) + 0.04 * whip_snap
        ddy = -10.0 + 12.0 * sw_u
        new_hand = "fist"

    elif cat == "archery_bow":
        du = (2.0 * fan + 22.0 * sw_u) * energy
        df = (2.0 * fan + 20.0 * sw_f) * energy
        dha = sd * (-6.0 + 18.0 * sw_w) * energy
        ul_mul = _lerp(0.88, 1.12, ext_u)
        fl_mul = _lerp(0.88, 1.13, ext_f)
        ddy = -8.0 - 8.0 * sw_u
        new_hand = "fist"

    elif cat == "archery_arrow":
        du = (-4.0 * fan - 24.0 * sw_u) * energy
        df = (-6.0 * fan - 22.0 * sw_f) * energy
        dha = sd * (8.0 + 24.0 * sw_w) * energy
        ul_mul = _lerp(0.85, 1.13, ext_u)
        fl_mul = _lerp(0.84, 1.14, ext_f)
        ddy = -10.0 + 8.0 * sw_u
        new_hand = "fist"

    elif cat == "sacred_sound":
        shake = math.sin(4.0 * math.pi * env_wrist["u"]) * 7.5
        du = (-4.0 + 24.0 * sw_u + shake * 0.45) * energy
        df = (12.0 + 22.0 * sw_f + shake * 0.65) * energy
        dha = sd * (6.0 + 20.0 * sw_w + shake * 0.85) * energy
        ul_mul = _lerp(0.88, 1.11, ext_u)
        fl_mul = _lerp(0.87, 1.12, ext_f)
        ddy = -4.0 - 10.0 * sw_u
        new_hand = "fist"

    elif cat == "sacred_lasso":
        du = (4.0 * fan + 28.0 * sw_u) * energy
        df = (6.0 * fan + 24.0 * sw_f) * energy
        dha = sd * (30.0 * sw_w + 15.0 * math.sin(2.0 * math.pi * env_wrist["u"]))
        ul_mul = _lerp(0.85, 1.14, ext_u)
        fl_mul = _lerp(0.84, 1.15, ext_f)
        ddy = -6.0 - 8.0 * sw_u
        new_hand = "fist"

    elif cat == "sacred_radiant":
        du = (-4.0 * fan - 22.0 * sw_u) * energy
        df = (-6.0 * fan - 20.0 * sw_f) * energy
        dha = sd * (6.0 + 16.0 * sw_w) * energy
        ul_mul = _lerp(0.89, 1.10, ext_u)
        fl_mul = _lerp(0.88, 1.11, ext_f)
        ddy = -8.0 + 8.0 * sw_u

    else:
        # Unarmed martial guard -> explosive palm-strike / whip-punch thrust
        du = (10.0 * fan + 28.0 * sw_u) * energy
        df = (12.0 * fan + 25.0 * sw_f) * energy
        ul_mul = _lerp(0.82, 1.15, ext_u) + 0.04 * whip_snap
        fl_mul = _lerp(0.80, 1.16, ext_f) + 0.05 * whip_snap
        ddy = -4.0 - 10.0 * sw_u
        new_hand = "fist" if (tier == 0 and (raudra > 0.45 or whip_snap > 0.4)) else "open"

    def _canon_role_name(rn: str) -> str:
        rl = str(rn or "").strip().lower()
        if rl in ("strike", "attack"):
            return "thrust_counter" if cat in ("polearm", "unarmed", "archery_arrow") else "whip_slash"
        if rl in ("parry", "block"):
            return "parry_guard"
        if rl in ("guard", "defend", "brace"):
            return "guard_stance"
        if rl in ("idle", "rest", "calm"):
            return "idle_rest"
        return rl or role

    def _eval_role_mod(r_name: str, du_in: float, df_in: float, dha_in: float, ul_in: float, fl_in: float, av_in: float, v_in: float, ws_in: float) -> Tuple[float, float, float, float, float, float, float, float]:
        if r_name == "parry_guard":
            # High angled protective deflection: crisp diagonal forearm brace & outward wrist guard
            return (du_in * 0.50 + 18.0, df_in * 0.46 - 20.0, dha_in * 0.52 - sd * 16.0, ul_in * 0.93, fl_in * 0.92, av_in * 0.58, v_in * 0.65, ws_in * 0.35)
        if r_name == "guard_stance":
            # Disciplined compact ready-guard poised cleanly away from strikes
            return (du_in * 0.30 - 10.0, df_in * 0.26 + 16.0, dha_in * 0.32 - sd * 12.0, _lerp(0.92, 0.96, ext_u), _lerp(0.90, 0.95, ext_f), av_in * 0.24, v_in * 0.32, 0.0)
        if r_name == "idle_rest":
            idle_sway = math.sin(2.0 * math.pi * u_arm)
            return (4.0 * idle_sway, 5.0 * math.sin(2.0 * math.pi * (u_arm - 0.08)), sd * 4.0 * idle_sway, 0.98, 0.98, av_in * 0.10, v_in * 0.14, 0.0)
        if r_name == "thrust_counter":
            return (du_in * 1.18, df_in * 1.20, dha_in * 1.08, ul_in * 1.06, fl_in * 1.07, _clamp(av_in * 1.12, -1.0, 1.0), _clamp01(v_in * 1.10), ws_in)
        if r_name == "overhead_cleave":
            return (du_in - 12.0 * sw_u, df_in - 14.0 * sw_f, dha_in * 1.06, ul_in * 1.03, fl_in * 1.04, _clamp(av_in * 1.08, -1.0, 1.0), _clamp01(v_in * 1.06), ws_in)
        return (du_in, df_in, dha_in, ul_in, fl_in, av_in, v_in, ws_in)

    # Smooth C2 quintic transition blending when switching roles mid-duel (`prev_role` + `role_blend`/`transition_t`)
    prev_role_raw = ovr.get("prev_role")
    role_blend_raw = ovr.get("role_blend", ovr.get("transition_t"))
    if prev_role_raw and role_blend_raw is not None:
        rb = _smootherstep(_clamp01(_safe_float(role_blend_raw, 1.0)))
        pr_name = _canon_role_name(str(prev_role_raw))
        m0 = _eval_role_mod(pr_name, du, df, dha, ul_mul, fl_mul, ang_vel, vel, whip_snap)
        m1 = _eval_role_mod(role, du, df, dha, ul_mul, fl_mul, ang_vel, vel, whip_snap)
        du = _lerp(m0[0], m1[0], rb)
        df = _lerp(m0[1], m1[1], rb)
        dha = _lerp(m0[2], m1[2], rb)
        ul_mul = _lerp(m0[3], m1[3], rb)
        fl_mul = _lerp(m0[4], m1[4], rb)
        ang_vel = _lerp(m0[5], m1[5], rb)
        vel = _lerp(m0[6], m1[6], rb)
        whip_snap = _lerp(m0[7], m1[7], rb)
    else:
        du, df, dha, ul_mul, fl_mul, ang_vel, vel, whip_snap = _eval_role_mod(
            role, du, df, dha, ul_mul, fl_mul, ang_vel, vel, whip_snap
        )

    if whirl > 0.0:
        rot_dir = 1.0 if (side == "L") else -1.0
        du += rot_dir * 20.0 * whirl * math.cos(2.0 * math.pi * u_arm)
        df += rot_dir * 22.0 * whirl * math.sin(2.0 * math.pi * env_fore["u"])
        dha += sd * 20.0 * whirl * (0.4 + 0.6 * sw_w)

    if guard > 0.0 and role != "parry_guard":
        if tier == 0:
            du += 10.0 * guard * sw_u
            df += 12.0 * guard * sw_f
        else:
            du -= 8.0 * guard
            df -= 10.0 * guard

    if raudra > 0.0:
        tremor = math.sin(6.0 * math.pi * u_arm + tier * 1.1) * 3.2 * raudra
        du += (5.5 * raudra + tremor)
        df += (7.5 * raudra - tremor * 0.6)

    fx_side = side

    # Progressive shoulder-stack vertical offset so multi-arm shoulders fan cleanly back-to-front
    stack_dy = (18.0 - tier * 11.8) if total_tiers >= 4 else ((14.0 - tier * 12.5) if total_tiers == 3 else (9.0 - tier * 14.5))

    if v == "side" and side_combat_fan:
        # True staggered parry-while-countering in side profile with wide vertical & angular silhouette clarity
        is_far = (sd == fd) or bool(getattr(arm, "back", False))
        sign_fwd = float(sd * fd)
        hold_l = str(arm.hold or "").lower()

        if total_tiers >= 5:
            frac = tier / max(1.0, float(total_tiers - 1))
            if is_far and tier == 0:
                u_base, f_base = -54.0, -18.0
            elif is_far and tier == 1:
                u_base, f_base = -24.0, 14.0
            elif role == "parry_guard":
                u_base, f_base = 108.0, 140.0
            else:
                u_base = _lerp(24.0, 130.0, frac) + (14.0 if is_far else -8.0)
                f_base = u_base + _lerp(34.0, 18.0, frac)
        elif total_tiers == 4:
            # 8-arm Durga / Chandika: crisp wide fan separating upper parry, mid slash, lower thrust & rear balance
            near_u = (24.0, 64.0, 102.0, 134.0)
            near_f = (66.0, 100.0, 130.0, 154.0)
            far_u = (-64.0, 42.0, 86.0, 142.0)
            far_f = (-30.0, 82.0, 118.0, 162.0)
            idx_t = min(tier, 3)
            u_base = far_u[idx_t] if is_far else near_u[idx_t]
            f_base = far_f[idx_t] if is_far else near_f[idx_t]
            if role == "parry_guard":
                u_base = 114.0 if not is_far else 128.0
                f_base = 146.0 if not is_far else 156.0
        elif total_tiers == 3:
            near_u = (36.0, 86.0, 128.0)
            near_f = (72.0, 116.0, 148.0)
            far_u = (-54.0, 64.0, 138.0)
            far_f = (-22.0, 102.0, 158.0)
            idx_t = min(tier, 2)
            u_base = far_u[idx_t] if is_far else near_u[idx_t]
            f_base = far_f[idx_t] if is_far else near_f[idx_t]
        elif total_tiers == 2:
            # 4-arm Kali / Vishnu / Shiva: distinct staggered guard/counter geometry
            if "rakshasa_head" in hold_l:
                u_base, f_base = -56.0, -24.0
            elif "kapala" in hold_l:
                u_base, f_base = 34.0, 74.0
            elif "khadga" in hold_l:
                u_base, f_base = 76.0, 112.0
            elif "khatvanga" in hold_l:
                u_base, f_base = 132.0, 154.0
            else:
                near_u = (64.0, 132.0)
                near_f = (102.0, 152.0)
                far_u = (-44.0 if role == "rear_counterbalance" else 36.0, 104.0)
                far_f = (-12.0 if role == "rear_counterbalance" else 76.0, 136.0)
                idx_t = min(tier, 1)
                u_base = far_u[idx_t] if is_far else near_u[idx_t]
                f_base = far_f[idx_t] if is_far else near_f[idx_t]
        else:
            u_base = 82.0 if not is_far else 50.0
            f_base = 114.0 if not is_far else 84.0

        # Non-linear staggered whip amplitude along the attack arc (overlapping shoulder/forearm lag!)
        if role == "idle_rest":
            amp_u, amp_f = 3.5, 4.5
        elif role == "guard_stance":
            amp_u, amp_f = 7.5, 9.0
        elif role == "parry_guard":
            amp_u, amp_f = 11.0, 13.0
        else:
            amp_u, amp_f = 22.0, 25.0
        if u_base >= 0.0:
            u_des = _clamp(u_base + (amp_u * sw_u + 5.0 * whirl) * energy, 16.0, 154.0)
            f_des = _clamp(f_base + (amp_f * sw_f + 6.0 * whirl) * energy, u_des + 12.0, 170.0)
        else:
            u_des = _clamp(u_base + (12.0 * sw_u) * energy, -84.0, -34.0)
            f_des = _clamp(f_base + (14.0 * sw_f) * energy, u_des + 14.0, -4.0)

        new_upper = sign_fwd * u_des
        new_fore = sign_fwd * f_des

        # Crisp side-view depth foreshortening & whip extension reach
        # Far arms stay slightly shorter in depth unless actively thrusting; near arms pop forward crisply
        foreshort = (0.94 + 0.08 * ext_u) if is_far else (1.00 + 0.06 * ext_u)
        new_ul = round(_clamp(ul0 * ul_mul * foreshort, 146.0, 232.0), 1)
        new_fl = round(_clamp(fl0 * fl_mul * foreshort, 142.0, 228.0), 1)
        new_dy = round(_clamp(stack_dy + ddy * 0.45, -36.0, 22.0), 1)

        # Forward-pointing hand-locked weapon pitch with wrist whip lag (`sw_w`)
        if "kapala" in hold_l:
            new_ha = round(fd * _clamp(4.0 + 6.0 * sw_w, -14.0, 16.0), 1)
        elif "ghanta" in hold_l:
            new_ha = round(fd * _clamp(-22.0 - 18.0 * sw_w, -46.0, 8.0), 1)
        elif "rakshasa_head" in hold_l:
            new_ha = round(fd * _clamp(-14.0 + 10.0 * sw_w, -28.0, 12.0), 1)
        elif "padma" in hold_l or "lotus" in hold_l:
            new_ha = round(fd * _clamp(10.0 + 12.0 * sw_w, -18.0, 24.0), 1)
        elif cat == "polearm":
            new_ha = round(fd * _clamp(62.0 + 20.0 * sw_w, 32.0, 86.0), 1)
        elif cat == "blade":
            base_ha = 38.0 if role == "parry_guard" else 56.0
            new_ha = round(fd * _clamp(base_ha + 26.0 * sw_w, 16.0, 84.0), 1)
        elif cat == "blunt_thunder":
            new_ha = round(fd * _clamp(48.0 + 24.0 * sw_w, 16.0, 80.0), 1)
        elif cat == "archery_arrow":
            new_ha = round(fd * _clamp(70.0 + 16.0 * sw_w, 40.0, 86.0), 1)
        elif cat == "archery_bow":
            new_ha = round(fd * _clamp(14.0 + 10.0 * sw_w, -18.0, 32.0), 1)
        elif cat == "discus":
            new_ha = round(fd * (28.0 * math.sin(2.0 * math.pi * env_wrist["u"]) + 14.0 * sw_w), 1)
        else:
            new_ha = round(fd * _clamp(24.0 + 16.0 * sw_w, -18.0, 52.0), 1)

        fx_side = ("R" if fd > 0 else "L") if u_des >= 0.0 else ("L" if fd > 0 else "R")
    else:
        if v == "3/4":
            is_far = (sd == fd) or bool(getattr(arm, "back", False))
            # Crisp 3/4 cosine foreshortening + clear cheek clearance + dramatic asymmetric combat stagger!
            if is_far:
                du += 18.0 + 15.0 * sw_u + (8.0 if tier >= 1 else 0.0)
                df += 20.0 + 16.0 * sw_f + (10.0 if tier >= 1 else 0.0)
                ul_mul *= (0.90 + 0.06 * ext_u)
                fl_mul *= (0.89 + 0.07 * ext_f)
                dha += fd * (16.0 + 20.0 * sw_w)
            else:
                du += 18.0 * sw_u - 4.0
                df += 20.0 * sw_f + 14.0
                ul_mul *= (1.04 + 0.06 * ext_u)
                fl_mul *= (1.05 + 0.07 * ext_f)
                dha += fd * (18.0 + 24.0 * sw_w)
        elif v == "front" and total_tiers <= 2:
            # Break front-view left/right symmetry on 4-arm deities (Vishnu/Shiva/Kali)
            if tier == 0:
                du += 18.0 + 14.0 * sw_u
                df += 14.0 + 16.0 * sw_f
            else:
                du += 10.0 * sw_u
                df += 12.0 * sw_f
        elif v == "side":
            tier_spread = (tier - (total_tiers - 1) * 0.5) * 20.0
            du += tier_spread
            df += tier_spread * 1.15

        # Crisp non-overlapping tier envelopes across 10-arm (Ravana) and 8-arm (Durga) arsenals
        if total_tiers >= 5:
            frac = tier / max(1.0, float(total_tiers - 1))
            # Guarantee distinct angular corridors per tier so 5 left/right arms fan like a peacock halo
            tier_center_u = _lerp(30.0, 128.0, frac)
            tier_center_f = _lerp(18.0, 138.0, frac)
            u_lo = tier_center_u - 15.0
            u_hi = tier_center_u + 15.0
            f_lo = tier_center_f - 18.0
            f_hi = tier_center_f + 18.0
            new_upper = _clamp(tier_center_u + du * 0.58, u_lo, u_hi)
            new_fore = _clamp(tier_center_f + df * 0.58, f_lo, f_hi)
        elif total_tiers == 4:
            u_lo = (14.0, 28.0, 68.0, 116.0)[min(tier, 3)]
            u_hi = (88.0, 120.0, 128.0, 168.0)[min(tier, 3)]
            f_lo = (-24.0, 42.0, 78.0, 134.0)[min(tier, 3)]
            f_hi = (82.0, 144.0, 144.0, 180.0)[min(tier, 3)]
            new_upper = _clamp(u0 + du, u_lo, u_hi)
            new_fore = _clamp(f0 + df, f_lo, f_hi)
        else:
            new_upper = _clamp(u0 + du, 10.0, 166.0)
            new_fore = _clamp(f0 + df, -24.0, 178.0)

        new_ul = round(_clamp(ul0 * ul_mul, 142.0, 232.0), 1)
        new_fl = round(_clamp(fl0 * fl_mul, 138.0, 228.0), 1)
        # Preserve progressive shoulder-stack vertical offset
        base_dy = dy0 if abs(dy0) > 1.0 else stack_dy
        new_dy = round(_clamp(base_dy + ddy * 0.55, -38.0, 22.0), 1)
        max_ha = 72.0 if cat == "polearm" else 84.0
        new_ha = round(_clamp(ha0 + dha, -max_ha, max_ha), 1)

    # Apply optional per-arm angle/depth overrides cleanly
    if "upper_offset" in ovr:
        new_upper += float(ovr["upper_offset"])
    if "fore_offset" in ovr:
        new_fore += float(ovr["fore_offset"])
    if "hold_angle_offset" in ovr:
        new_ha += float(ovr["hold_angle_offset"])
    if "upper" in ovr:
        new_upper = float(ovr["upper"])
    if "fore" in ovr:
        new_fore = float(ovr["fore"])
    if "hold_angle" in ovr:
        new_ha = float(ovr["hold_angle"])

    # Back-to-front shoulder-stack Z-order tagging
    if "back" in ovr:
        new_back = bool(ovr["back"])
    elif v in ("3/4", "side"):
        new_back = (sd == fd) or bool(getattr(arm, "back", False))
    else:
        # Front view: primary lower tier stays foreground; upper/auxiliary tiers stack behind torso
        if total_tiers >= 4:
            new_back = (tier >= 2) or bool(getattr(arm, "back", False))
        elif total_tiers >= 2:
            new_back = (tier >= 1) or bool(getattr(arm, "back", False))
        else:
            new_back = bool(getattr(arm, "back", False))

    # Per-arm dynamic manifestation / retraction continuity (single-pass C2 quintic bloom, zero double-tucking!)
    base_emerge = _clamp01(_safe_float(getattr(arm, "_mac_emerge_u", 1.0), 1.0))
    was_pretucked = bool(getattr(arm, "_mac_pre_tucked", False))
    ovr_m = _safe_opt_float(ovr.get("manifest_t"))
    ovr_r = _safe_opt_float(ovr.get("retract_t"))
    if ovr_m is not None and ovr_r is not None:
        ovr_emerge = _clamp01(ovr_m) * (1.0 - _clamp01(ovr_r))
    elif ovr_m is not None:
        ovr_emerge = _clamp01(ovr_m)
    elif ovr_r is not None:
        ovr_emerge = 1.0 - _clamp01(ovr_r)
    else:
        ovr_emerge = 1.0
    eff_emerge = _clamp01(base_emerge * ovr_emerge)
    # Apply geometric tuck only for the un-applied portion (if apply_dynamic_arm_manifestation already tucked ul/fl, only apply ovr_emerge!)
    tuck_u = ovr_emerge if was_pretucked else eff_emerge
    if tuck_u < 0.999:
        bloom_t = _smootherstep(tuck_u)
        overshoot_t = 1.0 + 0.055 * math.sin(math.pi * bloom_t) * (1.0 - 0.35 * bloom_t)
        # Curved spiral-tuck into shoulder stack while preserving natural elbow bend
        if v == "side":
            s_sign = 1.0 if new_upper >= 0.0 else -1.0
            new_upper = _lerp(s_sign * 26.0, new_upper, bloom_t)
            new_fore = _lerp(s_sign * 48.0, new_fore, bloom_t)
        else:
            new_upper = _lerp(28.0 if new_upper >= 0.0 else -22.0, new_upper, bloom_t)
            new_fore = _lerp(48.0 if new_fore >= 0.0 else -16.0, new_fore, bloom_t)
        len_scale = _lerp(0.50, 1.0, bloom_t) * overshoot_t
        new_ul = round(max(78.0, new_ul * len_scale), 1)
        new_fl = round(max(72.0, new_fl * len_scale), 1)
    if eff_emerge < 0.999:
        bloom_eff = _smootherstep(eff_emerge)
        arm_alpha = _clamp01(bloom_eff ** 0.72)
        weapon_scale = _clamp(_lerp(0.32, 1.0, bloom_eff ** 0.84), 0.24, 1.04)
    else:
        arm_alpha = _clamp01(_safe_float(ovr.get("alpha", getattr(arm, "_mac_alpha", 1.0)), 1.0))
        weapon_scale = _clamp(_safe_float(ovr.get("weapon_scale", getattr(arm, "_mac_weapon_scale", 1.0)), 1.0), 0.20, 1.20)
    if "alpha" in ovr and ovr["alpha"] is not None:
        arm_alpha = _clamp01(_safe_float(ovr["alpha"], arm_alpha))
    if "weapon_scale" in ovr and ovr["weapon_scale"] is not None:
        weapon_scale = _clamp(_safe_float(ovr["weapon_scale"], weapon_scale), 0.20, 1.20)

    posed = _clone_arm(
        arm,
        upper=round(new_upper, 2),
        fore=round(new_fore, 2),
        ul=new_ul,
        fl=new_fl,
        dy=new_dy,
        hand=new_hand,
        hold_angle=round(new_ha, 1),
        back=new_back,
        _mac_alpha=arm_alpha,
        _mac_weapon_scale=weapon_scale,
        _mac_emerge_u=eff_emerge,
        _mac_retract_t=round(1.0 - eff_emerge, 4),
    )
    posed = _enforce_face_clearance(posed, sw=sw, tier=tier, view=v, facing=facing, total_tiers=total_tiers)
    posed = _lock_weapon_grip(posed, cat=cat, view=v, sw=sw, facing=facing)

    S, E, W = _arm_joints_for_view(posed, sw=sw, view=v, facing=facing)
    tx, ty, tip_ang = _weapon_tip_point(posed, E, W, cat, view=v)
    # Reflect wrist-anchored weapon scaling in tip world coordinates so FX & clash points stay 100% locked!
    if abs(weapon_scale - 1.0) > 0.005:
        tx = W[0] + (tx - W[0]) * weapon_scale
        ty = W[1] + (ty - W[1]) * weapon_scale

    meta = {
        "side": side,
        "fx_side": fx_side,
        "tier": tier,
        "total_tiers": total_tiers,
        "role": role,
        "hold": posed.hold,
        "category": cat,
        "combo": combo_key,
        "phase": env["u"],
        "stage": env["stage"],
        "swing": sw_u,
        "vel": vel,
        "ang_vel": ang_vel,
        "recoil": env["recoil"],
        "whip_snap": whip_snap,
        "flash": flash,
        "pulse": pulse,
        "shoulder": S,
        "elbow": E,
        "wrist": W,
        "tip": (tx, ty),
        "tip_angle": tip_ang,
        "back": bool(posed.back),
        "alpha": round(arm_alpha, 4),
        "weapon_scale": round(weapon_scale, 4),
        "emerge_u": round(eff_emerge, 4),
        "retract_t": round(1.0 - eff_emerge, 4),
        "fx_enabled": bool(ovr.get("fx", True)),
    }
    return posed, meta


# ---------------------------------------------------------------------------
# Per-Weapon Crayon Combat VFX Primitives (Velocity-Tied Warm-Gold / Vermilion Smears)
# ---------------------------------------------------------------------------

def _rad_glow(cx: float, cy: float, rx: float, ry: float, stops: List[Tuple[float, str, float]], prefix: str = "macg") -> str:
    gid = _uid(prefix)
    st = "".join(
        f'<stop offset="{o * 100.0:.1f}%" stop-color="{_crayon_safe(c)}" stop-opacity="{_clamp01(op):.3f}"/>'
        for o, c, op in stops
    )
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{max(1.0, rx):.1f}" ry="{max(1.0, ry):.1f}" '
        f'fill="url(#{gid})" stroke="none"/>'
    )


def _diamond_glint(cx: float, cy: float, r: float, fill: str, opacity: float = 0.94, rot: float = 0.0) -> str:
    rx = r
    ry = r * 0.25
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})" opacity="{_clamp01(opacity):.3f}">'
        f'<path d="M0 {-rx:.1f} Q{ry * 0.6:.1f} {-ry * 0.6:.1f} {rx:.1f} 0 '
        f'Q{ry * 0.6:.1f} {ry * 0.6:.1f} 0 {rx:.1f} '
        f'Q{-ry * 0.6:.1f} {ry * 0.6:.1f} {-rx:.1f} 0 '
        f'Q{-ry * 0.6:.1f} {-ry * 0.6:.1f} 0 {-rx:.1f} Z" fill="{_crayon_safe(fill)}" stroke="none"/>'
        f"</g>"
    )


def _velocity_smear_arc(
    sx: float,
    sy: float,
    tx: float,
    ty: float,
    ang_vel: float,
    side: str = "R",
    scale: float = 1.0,
    outer_col: str = VERMILION,
    mid_col: str = SAFFRON,
    core_col: str = GOLD_LIGHT,
    seed: int = 1,
    opacity_mul: float = 1.0,
) -> str:
    """Cinema-grade warm-gold / vermilion tapered weapon smear crescent tied to instantaneous angular velocity."""
    speed = abs(_safe_float(ang_vel, 0.0))
    op_mul = _clamp01(_safe_float(opacity_mul, 1.0))
    if speed < 0.16 or op_mul <= 0.05:
        return ""
    sc = max(0.25, float(scale))
    dx, dy = tx - sx, ty - sy
    r_arm = math.hypot(dx, dy)
    r = _clamp(r_arm * 0.68, 78.0 * sc, 210.0 * sc)
    tip_ang = math.degrees(math.atan2(dy, dx))
    sd = -1.0 if side == "L" else 1.0
    dir_sign = sd * (1.0 if ang_vel >= 0.0 else -1.0)

    # Arc span, thickness, and contrast scale directly with instantaneous angular speed
    vel_norm = _clamp01((speed - 0.14) / 0.86)
    sweep_deg = dir_sign * _lerp(44.0, 128.0, vel_norm)
    a_end = math.radians(tip_ang)
    a_start = math.radians(tip_ang - sweep_deg)
    a_mid = (a_start + a_end) * 0.5

    cx = tx - math.cos(a_end) * r
    cy = ty - math.sin(a_end) * r
    x0, y0 = cx + math.cos(a_start) * r, cy + math.sin(a_start) * r
    xm, ym = cx + math.cos(a_mid) * (r * 1.16), cy + math.sin(a_mid) * (r * 1.16)
    x1, y1 = tx, ty

    # Inner trailing edge for a razor-crisp tapered crescent (needle tail -> hot leading blade edge)
    r_in = r * _lerp(0.84, 0.66, vel_norm)
    xm_in = cx + math.cos(a_mid) * (r_in * 1.03)
    ym_in = cy + math.sin(a_mid) * (r_in * 1.03)
    a_lead_in = a_end - math.radians(dir_sign * 8.5)
    x1_in, y1_in = cx + math.cos(a_lead_in) * r_in, cy + math.sin(a_lead_in) * r_in

    c_out = _crayon_safe(outer_col)
    c_mid = _crayon_safe(mid_col)
    c_core = _crayon_safe(core_col)
    op = _lerp(0.56, 0.97, vel_norm) * op_mul
    w_outer = _lerp(16.0, 32.0, vel_norm) * sc
    w_mid = _lerp(8.5, 17.5, vel_norm) * sc
    w_core = _lerp(3.6, 7.2, vel_norm) * sc

    # Tapered inner saffron ribbon + dry-brush crayon wake rib
    r_mid_in = r * _lerp(0.91, 0.80, vel_norm)
    xm_m_in = cx + math.cos(a_mid) * (r_mid_in * 1.07)
    ym_m_in = cy + math.sin(a_mid) * (r_mid_in * 1.07)
    a_lead_m = a_end - math.radians(dir_sign * 4.5)
    x1_m_in, y1_m_in = cx + math.cos(a_lead_m) * r_mid_in, cy + math.sin(a_lead_m) * r_mid_in

    r_rib = r * _lerp(0.90, 0.82, vel_norm)
    a_rib0 = _lerp(a_start, a_end, 0.18)
    a_rib1 = _lerp(a_start, a_end, 0.90)
    a_ribm = (a_rib0 + a_rib1) * 0.5
    rib_d = (
        f"M{cx + math.cos(a_rib0) * r_rib:.1f} {cy + math.sin(a_rib0) * r_rib:.1f} "
        f"Q{cx + math.cos(a_ribm) * (r_rib * 1.08):.1f} {cy + math.sin(a_ribm) * (r_rib * 1.08):.1f} "
        f"{cx + math.cos(a_rib1) * r_rib:.1f} {cy + math.sin(a_rib1) * r_rib:.1f}"
    )

    crescent_d = (
        f"M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f} "
        f"L{x1_in:.1f} {y1_in:.1f} Q{xm_in:.1f} {ym_in:.1f} {x0:.1f} {y0:.1f} Z"
    )
    inner_crescent_d = (
        f"M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f} "
        f"L{x1_m_in:.1f} {y1_m_in:.1f} Q{xm_m_in:.1f} {ym_m_in:.1f} {x0:.1f} {y0:.1f} Z"
    )
    arc_d = f"M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}"

    parts: List[str] = [
        f'<g data-fx="velocity_smear_arc" data-ang-vel="{ang_vel:.3f}" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
        f'<path d="{crescent_d}" fill="{c_out}" opacity="{op * 0.58:.3f}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-opacity="{op * 0.30:.3f}"/>',
        f'<path d="{inner_crescent_d}" fill="{c_mid}" opacity="{op * 0.74:.3f}" stroke="none"/>',
        f'<path d="{arc_d}" fill="none" stroke="{INK}" stroke-width="{w_outer + 3.2 * sc:.1f}" stroke-linecap="round" opacity="{op * 0.24:.3f}"/>',
        f'<path d="{arc_d}" fill="none" stroke="{c_out}" stroke-width="{w_outer * 0.86:.1f}" stroke-linecap="round" stroke-dasharray="{38.0 * sc:.1f} {9.0 * sc:.1f}" opacity="{op * 0.88:.3f}"/>',
        f'<path d="{arc_d}" fill="none" stroke="{c_mid}" stroke-width="{w_mid:.1f}" stroke-linecap="round" opacity="{op * 0.96:.3f}"/>',
        f'<path d="{arc_d}" fill="none" stroke="{c_core}" stroke-width="{w_core:.1f}" stroke-linecap="round" opacity="{min(0.98, op):.3f}"/>',
        f'<path d="{rib_d}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.8 * sc:.1f}" stroke-linecap="round" stroke-dasharray="{18.0 * sc:.1f} {10.0 * sc:.1f}" opacity="{op * 0.82:.3f}"/>',
    ]
    # Crayon-textured wake sparks & leading tip star glint
    for k in range(4):
        frac = 0.22 + k * 0.22
        ak = _lerp(a_start, a_end, frac)
        rk = r * (0.92 + 0.18 * _hash01(k + 3, seed))
        px_k, py_k = cx + math.cos(ak) * rk, cy + math.sin(ak) * rk
        parts.append(
            f'<circle cx="{px_k:.1f}" cy="{py_k:.1f}" r="{(2.8 + 2.4 * vel_norm) * sc:.1f}" '
            f'fill="{CREAM_CORE if k >= 2 else GOLD_LIGHT}" stroke="{c_out}" stroke-width="{1.2 * sc:.1f}" opacity="{op * 0.92:.3f}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _blade_slash_smear(
    wx: float,
    wy: float,
    tx: float,
    ty: float,
    phase: float,
    swing: float,
    side: str = "R",
    scale: float = 1.0,
    color: str = EMBER_RED,
    accent: str = GOLD_LIGHT,
    seed: int = 1,
    ang_vel: float = 0.75,
) -> str:
    """Crisp velocity-driven warm-crayon slash smear crescent anchored directly onto the blade tip (tx, ty)."""
    sc = max(0.25, float(scale))
    dx, dy = tx - wx, ty - wy
    blade_ang = math.degrees(math.atan2(dy, dx))
    c_main = _crayon_safe(color)
    c_acc = _crayon_safe(accent)
    smear = _velocity_smear_arc(
        wx, wy, tx, ty,
        ang_vel=ang_vel if abs(ang_vel) >= 0.20 else (0.28 if swing >= 0 else -0.28),
        side=side, scale=sc, outer_col=VERMILION, mid_col=SAFFRON, core_col=CREAM_CORE, seed=seed,
    )
    glint_r = (20.0 + 18.0 * min(1.0, abs(ang_vel))) * sc
    return (
        f'<g data-fx="blade_slash_smear" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">'
        + _rad_glow(tx, ty, 58.0 * sc, 58.0 * sc,
                    [(0.0, CREAM_CORE, 0.70), (0.45, c_acc, 0.36), (1.0, c_main, 0.0)], prefix="bld")
        + smear
        + _diamond_glint(tx, ty, glint_r, CREAM_CORE, opacity=0.95, rot=blade_ang)
        + "</g>"
    )


def _trishula_thrust_rings(
    tx: float,
    ty: float,
    tip_ang: float,
    phase: float,
    scale: float = 1.0,
    color: str = EMBER_RED,
    accent: str = GOLD_LIGHT,
    seed: int = 1,
) -> str:
    """Concentric warm-crayon shock rings & spear-tip burst anchored directly onto the Trishula prongs (tx, ty)."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    c_main = _crayon_safe(color)
    c_acc = _crayon_safe(accent)
    rad = math.radians(tip_ang)
    ux, uy = math.cos(rad), math.sin(rad)

    parts: List[str] = [
        f'<g data-fx="trishula_thrust_rings" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
        _rad_glow(tx, ty, 78.0 * sc, 78.0 * sc,
                  [(0.0, CREAM_CORE, 0.78), (0.42, SAFFRON, 0.44), (1.0, c_main, 0.0)], prefix="tri"),
    ]
    for k in range(3):
        ru = (u + k * 0.28) % 1.0
        dist = (-18.0 + k * 24.0 + ru * 18.0) * sc
        rx = (22.0 + k * 14.0 + ru * 18.0) * sc
        ry = rx * 0.48
        cx = tx + ux * dist
        cy = ty + uy * dist
        op = (1.0 - ru * 0.55) * 0.90
        sw = (7.2 - k * 1.4) * sc
        parts.append(
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tip_ang + 90.0:.1f})">'
            f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{VERMILION}" stroke-width="{sw + 5.0 * sc:.1f}" opacity="{min(0.95, op * 0.88):.3f}"/>'
            f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{c_acc}" stroke-width="{sw:.1f}" opacity="{op:.3f}"/>'
            f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{CREAM_CORE}" stroke-width="{max(1.8, sw * 0.34):.1f}" opacity="{op * 0.92:.3f}"/>'
            f"</g>"
        )
    parts.append(
        f'<line x1="{tx - ux * 20.0 * sc:.1f}" y1="{ty - uy * 20.0 * sc:.1f}" '
        f'x2="{tx + ux * 68.0 * sc:.1f}" y2="{ty + uy * 68.0 * sc:.1f}" '
        f'stroke="{c_main}" stroke-width="{10.0 * sc:.1f}" stroke-linecap="round" opacity="0.65"/>'
        f'<line x1="{tx - ux * 16.0 * sc:.1f}" y1="{ty - uy * 16.0 * sc:.1f}" '
        f'x2="{tx + ux * 62.0 * sc:.1f}" y2="{ty + uy * 62.0 * sc:.1f}" '
        f'stroke="{CREAM_CORE}" stroke-width="{4.5 * sc:.1f}" stroke-linecap="round" opacity="0.94"/>'
        + _diamond_glint(tx, ty, 34.0 * sc, CREAM_CORE, opacity=0.96, rot=tip_ang)
        + "</g>"
    )
    return "".join(parts)


def _chakra_fire_halo(cx: float, cy: float, phase: float, scale: float = 1.0, seed: int = 1) -> str:
    """Blazing spinning golden-ember fire-halo whirl centered directly on the Chakra wheel."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    rot_base = u * 240.0 + seed * 17.0
    parts: List[str] = [
        f'<g data-fx="chakra_fire_halo" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 118.0 * sc, 118.0 * sc,
                  [(0.0, CREAM_CORE, 0.68), (0.38, SAFFRON, 0.48), (0.72, FLAME_WARM, 0.24), (1.0, VERMILION, 0.0)],
                  prefix="chk"),
    ]
    for k in range(3):
        r = (76.0 + k * 18.0) * sc
        a0 = rot_base + k * 120.0
        span = 128.0 - k * 14.0
        rad0 = math.radians(a0)
        rad1 = math.radians(a0 + span)
        x0, y0 = math.cos(rad0) * r, math.sin(rad0) * r
        x1, y1 = math.cos(rad1) * r, math.sin(rad1) * r
        sw = (11.0 - k * 2.2) * sc
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="{sw + 5.5 * sc:.1f}" stroke-linecap="round" opacity="{0.86 - k * 0.10:.2f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{SAFFRON if k > 0 else GOLD_LIGHT}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{0.92 - k * 0.10:.2f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{CREAM_CORE}" stroke-width="{max(2.0, sw * 0.35):.1f}" stroke-linecap="round" opacity="0.88"/>'
        )
    for i in range(10):
        ang = math.radians(rot_base * 0.6 + i * 36.0)
        r0 = (74.0 + 10.0 * _hash01(i, seed)) * sc
        r1 = r0 + (22.0 + 16.0 * _hash01(i + 12, seed)) * sc
        x0, y0 = math.cos(ang) * r0, math.sin(ang) * r0
        x1, y1 = math.cos(ang) * r1, math.sin(ang) * r1
        scol = EMBER_RED if i % 3 == 0 else (SAFFRON if i % 3 == 1 else GOLD_LIGHT)
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{scol}" stroke-width="{3.4 * sc:.1f}" stroke-linecap="round" opacity="0.92"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{3.4 * sc:.1f}" fill="{CREAM_CORE}" stroke="{AMBER_DEEP}" stroke-width="{1.1 * sc:.1f}" opacity="0.95"/>'
        )
    parts.append(_diamond_glint(0.0, 0.0, 30.0 * sc, CREAM_CORE, opacity=0.92, rot=rot_base * 0.3))
    parts.append("</g>")
    return "".join(parts)


def _thunder_smash_arcs(cx: float, cy: float, phase: float, scale: float = 1.0, seed: int = 2) -> str:
    """High-contrast crackling golden-amber lightning bolts & impact corona for Vajra, Gada, and Mudgara."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    parts: List[str] = [
        f'<g data-fx="thunder_smash_arcs" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 118.0 * sc, 118.0 * sc,
                  [(0.0, CREAM_CORE, 0.78), (0.35, SAFFRON, 0.50), (0.68, FLAME_WARM, 0.26), (1.0, VERMILION, 0.0)],
                  prefix="thd"),
    ]
    n_bolts = 7
    for b in range(n_bolts):
        base_ang = math.radians(b * (360.0 / n_bolts) + u * 65.0 + _hash01(b, seed) * 20.0)
        reach = (94.0 + 38.0 * _hash01(b + 10, seed)) * sc
        pts = [(0.0, 0.0)]
        ca, sa = math.cos(base_ang), math.sin(base_ang)
        nx, ny = -sa, ca
        for step in range(1, 5):
            frac = step / 4.0
            zig = ((1.0 if (step + b) % 2 == 0 else -1.0) * (14.0 + 12.0 * _hash01(b * 5 + step, seed))) * sc * (1.0 - 0.32 * frac)
            pts.append((ca * reach * frac + nx * zig, sa * reach * frac + ny * zig))
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        parts.append(
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{10.0 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.26"/>'
            f'<path d="{d}" fill="none" stroke="{EMBER_RED}" stroke-width="{8.2 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
            f'<path d="{d}" fill="none" stroke="{SAFFRON}" stroke-width="{5.0 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>'
            f'<path d="{d}" fill="none" stroke="{CREAM_CORE}" stroke-width="{2.4 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.98"/>'
        )
    parts.append(_diamond_glint(0.0, 0.0, 36.0 * sc, CREAM_CORE, opacity=0.96, rot=22.0))
    parts.append("</g>")
    return "".join(parts)


def _celestial_arrow_fx(cx: float, cy: float, phase: float, scale: float = 1.0, is_bow: bool = False, side: str = "R", seed: int = 3) -> str:
    """Glowing celestial arrow energy beam / taut divine bowstring resonance anchored on the bow/arrowhead."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    sd = -1.0 if side == "L" else 1.0
    parts: List[str] = [
        f'<g data-fx="celestial_arrow_fx" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 88.0 * sc, 88.0 * sc,
                  [(0.0, CREAM_CORE, 0.76), (0.40, SAFFRON, 0.44), (0.76, FLAME_WARM, 0.20), (1.0, EMBER_RED, 0.0)],
                  prefix="arc"),
    ]
    if is_bow:
        for i in range(3):
            r = (36.0 + i * 20.0 + u * 12.0) * sc
            parts.append(
                f'<path d="M{sd * (-r * 0.25):.1f} {-r:.1f} Q{sd * r * 0.80:.1f} 0 {sd * (-r * 0.25):.1f} {r:.1f}" '
                f'fill="none" stroke="{EMBER_RED if i == 2 else AMBER_DEEP}" '
                f'stroke-width="{(6.4 - i * 1.2) * sc:.1f}" stroke-linecap="round" opacity="{0.62 - i * 0.12:.2f}"/>'
                f'<path d="M{sd * (-r * 0.25):.1f} {-r:.1f} Q{sd * r * 0.80:.1f} 0 {sd * (-r * 0.25):.1f} {r:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT if i == 0 else SAFFRON}" '
                f'stroke-width="{(3.4 - i * 0.6) * sc:.1f}" stroke-linecap="round" opacity="{0.92 - i * 0.14:.2f}"/>'
            )
    else:
        for i in range(5):
            dy = (i - 2) * 11.0 * sc
            l0 = (-36.0 - 10.0 * _hash01(i, seed)) * sc
            l1 = (66.0 + 26.0 * _hash01(i + 8, seed)) * sc
            parts.append(
                f'<line x1="{sd * l0:.1f}" y1="{dy:.1f}" x2="{sd * l1:.1f}" y2="{dy * 0.45:.1f}" '
                f'stroke="{EMBER_RED if abs(i - 2) == 2 else SAFFRON}" stroke-width="{(6.2 - abs(i - 2) * 1.2) * sc:.1f}" stroke-linecap="round" opacity="0.72"/>'
                f'<line x1="{sd * l0:.1f}" y1="{dy:.1f}" x2="{sd * l1:.1f}" y2="{dy * 0.45:.1f}" '
                f'stroke="{CREAM_CORE if i == 2 else GOLD_LIGHT}" stroke-width="{(2.8 - abs(i - 2) * 0.5) * sc:.1f}" stroke-linecap="round" opacity="0.94"/>'
            )
    parts.append(_diamond_glint(0.0, 0.0, 28.0 * sc, CREAM_CORE, opacity=0.95, rot=0.0))
    parts.append("</g>")
    return "".join(parts)


def _sacred_sound_waves(cx: float, cy: float, phase: float, scale: float = 1.0, side: str = "L", seed: int = 4) -> str:
    """High-contrast resonant golden-amber acoustic wave rings anchored directly on the Shankha/Ghanta/Damaru."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    sd = -1.0 if side == "L" else 1.0
    parts: List[str] = [
        f'<g data-fx="sacred_sound_waves" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 78.0 * sc, 78.0 * sc,
                  [(0.0, BUTTER_CREAM, 0.62), (0.48, SAFFRON, 0.32), (1.0, AMBER_DEEP, 0.0)],
                  prefix="snd"),
    ]
    for k in range(3):
        ru = (u + k * 0.32) % 1.0
        r = (34.0 + 76.0 * ru) * sc
        op = (1.0 - ru * 0.62) * 0.94
        sw = (7.0 - k * 1.2) * sc
        a0 = math.radians(-62.0 if sd > 0 else 118.0)
        a1 = math.radians(62.0 if sd > 0 else 242.0)
        x0, y0 = math.cos(a0) * r, math.sin(a0) * r
        x1, y1 = math.cos(a1) * r, math.sin(a1) * r
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{AMBER_DEEP}" stroke-width="{sw + 5.5 * sc:.1f}" stroke-linecap="round" opacity="{min(0.95, op * 0.85):.3f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{SAFFRON if k > 0 else GOLD_LIGHT}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.3f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{CREAM_CORE}" stroke-width="{max(1.8, sw * 0.32):.1f}" stroke-dasharray="{16 * sc:.1f} {9 * sc:.1f}" stroke-linecap="round" opacity="{op * 0.90:.3f}"/>'
        )
    parts.append(_diamond_glint(sd * 14.0 * sc, 0.0, 22.0 * sc, CREAM_CORE, opacity=0.90, rot=12.0))
    parts.append("</g>")
    return "".join(parts)


def _whipping_lasso_arc(cx: float, cy: float, phase: float, scale: float = 1.0, side: str = "R", seed: int = 5) -> str:
    """Whipping golden-ochre kinetic arc with snapping spark tip for Pasha & Ankusha."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    sd = -1.0 if side == "L" else 1.0
    ang = (-24.0 if sd > 0 else 24.0) + (u - 0.5) * 32.0
    parts: List[str] = [
        f'<g data-fx="whipping_lasso_arc" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.1f})" pointer-events="none">',
        f'<path d="M{-64 * sc * sd:.1f} {40 * sc:.1f} Q{24 * sc * sd:.1f} {-66 * sc:.1f} {96 * sc * sd:.1f} {-14 * sc:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="{12.0 * sc:.1f}" stroke-linecap="round" opacity="0.26"/>',
        f'<path d="M{-64 * sc * sd:.1f} {40 * sc:.1f} Q{24 * sc * sd:.1f} {-66 * sc:.1f} {96 * sc * sd:.1f} {-14 * sc:.1f}" '
        f'fill="none" stroke="{OCHRE_ROPE}" stroke-width="{9.2 * sc:.1f}" stroke-linecap="round" opacity="0.80"/>',
        f'<path d="M{-58 * sc * sd:.1f} {36 * sc:.1f} Q{24 * sc * sd:.1f} {-58 * sc:.1f} {96 * sc * sd:.1f} {-14 * sc:.1f}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{4.2 * sc:.1f}" stroke-dasharray="{18 * sc:.1f} {8 * sc:.1f}" '
        f'stroke-linecap="round" opacity="0.94"/>',
        _diamond_glint(96.0 * sc * sd, -14.0 * sc, 24.0 * sc, CREAM_CORE, opacity=0.95, rot=20.0),
        "</g>",
    ]
    return "".join(parts)


def _lotus_radiant_burst(cx: float, cy: float, phase: float, scale: float = 1.0, variant: str = "pink", seed: int = 6) -> str:
    """Radiant blooming lotus petal energy burst anchored directly on the Lotus/Kapala."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    if variant == "tantric":
        c_main, c_hi, c_core = VERMILION, SAFFRON, GOLD_LIGHT
    elif variant == "nila":
        c_main, c_hi, c_core = NILA_LILAC, NILA_LIGHT, CREAM_CORE
    else:
        c_main, c_hi, c_core = LOTUS_PINK, LOTUS_LIGHT, CREAM_CORE

    pulse = 0.88 + 0.22 * math.sin(math.pi * u)
    parts: List[str] = [
        f'<g data-fx="lotus_radiant_burst" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 90.0 * sc * pulse, 90.0 * sc * pulse,
                  [(0.0, c_core, 0.72), (0.45, c_hi, 0.42), (0.78, c_main, 0.22), (1.0, CRIMSON_DEEP, 0.0)],
                  prefix="lot"),
    ]
    for i in range(8):
        a = i * 45.0 + u * 25.0
        r = (54.0 + 14.0 * (i % 2)) * sc * pulse
        parts.append(
            f'<ellipse cx="0" cy="{-r * 0.55:.1f}" rx="{11.0 * sc:.1f}" ry="{r * 0.42:.1f}" '
            f'transform="rotate({a:.1f})" fill="{c_hi if i % 2 == 0 else c_main}" opacity="0.54" stroke="none"/>'
        )
    parts.append(_diamond_glint(0.0, 0.0, 26.0 * sc * pulse, CREAM_CORE, opacity=0.94, rot=15.0))
    parts.append("</g>")
    return "".join(parts)


def _palm_energy_wave(cx: float, cy: float, phase: float, scale: float = 1.0, side: str = "R", seed: int = 7) -> str:
    """Sleek directional golden-ember palm-strike energy wave for unarmed combat hands."""
    u = _clamp01(phase)
    sc = max(0.25, float(scale))
    sd = -1.0 if side == "L" else 1.0
    parts: List[str] = [
        f'<g data-fx="palm_energy_wave" data-tip-x="{cx:.1f}" data-tip-y="{cy:.1f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, 68.0 * sc, 68.0 * sc,
                  [(0.0, CREAM_CORE, 0.72), (0.45, SAFFRON, 0.40), (1.0, FLAME_WARM, 0.0)],
                  prefix="plm"),
    ]
    for k in range(2):
        r = (36.0 + k * 20.0 + u * 16.0) * sc
        a0 = math.radians(-56.0 if sd > 0 else 124.0)
        a1 = math.radians(56.0 if sd > 0 else 236.0)
        x0, y0 = math.cos(a0) * r, math.sin(a0) * r
        x1, y1 = math.cos(a1) * r, math.sin(a1) * r
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{EMBER_RED if k == 1 else SAFFRON}" stroke-width="{(6.5 - k * 1.8) * sc:.1f}" '
            f'stroke-linecap="round" opacity="{0.86 - k * 0.22:.2f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{CREAM_CORE}" stroke-width="{(2.4 - k * 0.6) * sc:.1f}" '
            f'stroke-linecap="round" opacity="0.90"/>'
        )
    parts.append(_diamond_glint(sd * 10.0 * sc, 0.0, 20.0 * sc, CREAM_CORE, opacity=0.92, rot=24.0))
    parts.append("</g>")
    return "".join(parts)


def _per_arm_transition_motes_fx(
    sx: float,
    sy: float,
    wx: float,
    wy: float,
    emerge_u: float,
    seed: int = 1,
) -> str:
    """Warm-gold dissolve/manifest shimmer motes along a transitioning arm's wrist & shoulder."""
    inten = _clamp01(math.sin(math.pi * _clamp01(emerge_u)))
    if inten <= 0.08:
        return ""
    parts: List[str] = [
        f'<g data-fx="arm_transition_motes" data-emerge="{emerge_u:.3f}" pointer-events="none">',
        _rad_glow(
            wx, wy, 48.0 * (0.7 + 0.4 * inten), 48.0 * (0.7 + 0.4 * inten),
            [(0.0, CREAM_CORE, 0.52 * inten), (0.45, GOLD_LIGHT, 0.34 * inten), (1.0, SAFFRON, 0.0)],
            prefix="armtr",
        ),
        f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="{28.0 + 18.0 * (1.0 - emerge_u):.1f}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.6" stroke-dasharray="10 7" opacity="{0.82 * inten:.3f}"/>',
    ]
    for k in range(5):
        frac = (k + 0.5) / 5.0
        mx = _lerp(sx, wx, frac) + (_hash01(k + 1, seed) - 0.5) * 44.0
        my = _lerp(sy, wy, frac) + (_hash01(k + 9, seed) - 0.5) * 44.0
        mr = 3.2 + 3.4 * _hash01(k + 17, seed)
        col = CREAM_CORE if k % 2 == 0 else GOLD_LIGHT
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{col}" '
            f'stroke="{AMBER_DEEP}" stroke-width="1.1" opacity="{0.88 * inten:.3f}"/>'
        )
    parts.append(_diamond_glint(wx, wy, 20.0 * inten, CREAM_CORE, opacity=0.92 * inten, rot=18.0 + seed * 7.0))
    parts.append("</g>")
    return "".join(parts)


def _build_weapon_fx(meta: Dict[str, Any], seed: int = 1) -> Optional[str]:
    """Generate velocity-tied warm-crayon VFX anchored directly on the exact weapon tip."""
    if not meta.get("fx_enabled", True):
        return None
    arm_alpha = _clamp01(_safe_float(meta.get("alpha", 1.0), 1.0))
    emerge_u = _clamp01(_safe_float(meta.get("emerge_u", 1.0), 1.0))
    if arm_alpha <= 0.04 and emerge_u <= 0.04:
        return None

    cat = meta["category"]
    tx, ty = meta["tip"]
    wx, wy = meta["wrist"]
    sx, sy = meta["shoulder"]
    tip_ang = float(meta["tip_angle"])
    side = meta.get("fx_side", meta["side"])
    u = meta["phase"]
    vel = float(meta["vel"])
    ang_vel = float(meta.get("ang_vel", vel))
    flash = float(meta["flash"])
    role = str(meta.get("role", "whip_slash"))
    hold_l = str(meta.get("hold") or "").lower()

    trans_fx = _per_arm_transition_motes_fx(sx, sy, wx, wy, emerge_u, seed=seed) if (0.04 < emerge_u < 0.96) else ""
    if role == "idle_rest" or arm_alpha < 0.20:
        return trans_fx or None

    # Scale FX smoothly with instantaneous speed; guard/parry arms stay crisp & restrained
    if role == "guard_stance":
        role_mul = 0.52
    elif role == "parry_guard":
        role_mul = 0.72
    else:
        role_mul = 1.00
    act_scale = (0.72 + 0.36 * max(abs(ang_vel), flash)) * role_mul * _lerp(0.55, 1.0, arm_alpha)

    # Attach velocity-tied warm-gold / vermilion smear arc to fast-moving striking weapons,
    # or a crisp defensive golden brace arc for `parry_guard` arms!
    vel_smear = ""
    if role == "parry_guard" and arm_alpha >= 0.35:
        p_rad = 38.0 * act_scale
        p_ang = math.radians(tip_ang)
        pa0 = p_ang - 0.65
        pa1 = p_ang + 0.65
        vel_smear = (
            f'<g data-fx="parry_guard_arc" pointer-events="none">'
            f'<path d="M{tx + math.cos(pa0) * p_rad:.1f} {ty + math.sin(pa0) * p_rad:.1f} '
            f'Q{tx + math.cos(p_ang) * (p_rad * 1.24):.1f} {ty + math.sin(p_ang) * (p_rad * 1.24):.1f} '
            f'{tx + math.cos(pa1) * p_rad:.1f} {ty + math.sin(pa1) * p_rad:.1f}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{5.4 * act_scale:.1f}" stroke-linecap="round" opacity="{0.84 * arm_alpha:.3f}"/>'
            f'<path d="M{tx + math.cos(pa0) * p_rad:.1f} {ty + math.sin(pa0) * p_rad:.1f} '
            f'Q{tx + math.cos(p_ang) * (p_rad * 1.24):.1f} {ty + math.sin(p_ang) * (p_rad * 1.24):.1f} '
            f'{tx + math.cos(pa1) * p_rad:.1f} {ty + math.sin(pa1) * p_rad:.1f}" '
            f'fill="none" stroke="{CREAM_CORE}" stroke-width="{2.2 * act_scale:.1f}" stroke-linecap="round" opacity="{0.92 * arm_alpha:.3f}"/>'
            + _diamond_glint(tx, ty, 14.0 * act_scale, CREAM_CORE, opacity=0.88 * arm_alpha, rot=tip_ang)
            + "</g>"
        )
    elif abs(ang_vel) >= 0.16 and role not in ("parry_guard", "guard_stance", "idle_rest") and arm_alpha >= 0.35:
        smear_outer = VERMILION if cat in ("blade", "polearm", "blunt_thunder") else FLAME_WARM
        smear_mid = GOLD_BRIGHT if cat in ("discus", "sacred_sound", "unarmed") else SAFFRON
        vel_smear = _velocity_smear_arc(
            sx, sy, tx, ty,
            ang_vel=ang_vel,
            side=side,
            scale=1.10 * act_scale,
            outer_col=smear_outer,
            mid_col=smear_mid,
            core_col=CREAM_CORE,
            seed=seed + 3,
            opacity_mul=arm_alpha,
        )

    core_fx = ""
    if cat == "blade":
        col = EMBER_RED if "khadga" in hold_l else SAFFRON
        acc = GOLD_LIGHT if "khadga" in hold_l else CREAM_CORE
        core_fx = _blade_slash_smear(
            wx, wy, tx, ty, phase=u, swing=meta["swing"],
            side=side, scale=0.95 * act_scale, color=col, accent=acc, seed=seed, ang_vel=ang_vel,
        )
    elif cat == "polearm":
        core_fx = vel_smear + _trishula_thrust_rings(
            tx, ty, tip_ang=tip_ang, phase=u,
            scale=0.88 * act_scale, color=EMBER_RED, accent=GOLD_LIGHT, seed=seed,
        )
    elif cat == "discus":
        core_fx = vel_smear + _chakra_fire_halo(tx, ty, phase=u, scale=0.88 * act_scale, seed=seed)
    elif cat == "blunt_thunder":
        parts = [vel_smear, _thunder_smash_arcs(tx, ty, phase=u, scale=0.88 * act_scale, seed=seed)]
        if flash > 0.45:
            parts.append(cfx.front_impact_burst(
                tx, ty, phase=0.45, scale=0.50 * act_scale,
                color=SAFFRON, accent=EMBER_RED, seed=seed + 10,
            ))
        core_fx = "".join(parts)
    elif cat == "archery_bow":
        core_fx = _celestial_arrow_fx(tx, ty, phase=u, scale=0.82 * act_scale, is_bow=True, side=side, seed=seed)
    elif cat == "archery_arrow":
        core_fx = vel_smear + _celestial_arrow_fx(tx, ty, phase=u, scale=0.86 * act_scale, is_bow=False, side=side, seed=seed)
    elif cat == "sacred_sound":
        core_fx = vel_smear + _sacred_sound_waves(tx, ty, phase=u, scale=0.86 * act_scale, side=side, seed=seed)
    elif cat == "sacred_lasso":
        core_fx = vel_smear + _whipping_lasso_arc(tx, ty, phase=u, scale=0.88 * act_scale, side=side, seed=seed)
    elif cat == "sacred_radiant":
        if any(t in hold_l for t in ("kapala", "rakshasa", "agni")):
            var = "tantric"
        elif "nila" in hold_l:
            var = "nila"
        else:
            var = "pink"
        core_fx = _lotus_radiant_burst(tx, ty, phase=u, scale=0.82 * act_scale, variant=var, seed=seed)
    else:
        core_fx = vel_smear + _palm_energy_wave(tx, ty, phase=u, scale=0.84 * act_scale, side=side, seed=seed)

    if arm_alpha < 0.99 and core_fx:
        core_fx = f'<g opacity="{arm_alpha:.3f}">{core_fx}</g>'
    combined_fx = trans_fx + core_fx
    if not combined_fx:
        return None
    z_tag = "back" if bool(meta.get("back", False)) else "front"
    return f'<g data-z="{z_tag}">{combined_fx}</g>' 


# ---------------------------------------------------------------------------
# 2. Staggered Cascade & Z-Order Engine (`apply_all_weapon_combat`)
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


def _match_weapon_token(hold: Optional[str], query: str) -> bool:
    if not hold or not query:
        return False
    h_low = str(hold).strip().lower()
    q_low = str(query).strip().lower().replace("-", "_").replace(" ", "_")
    if q_low == h_low or h_low.startswith(q_low + "_") or h_low.endswith("_" + q_low):
        return True
    alias_groups = (
        ("trishula", "trishula_d", "trishul", "trident"),
        ("khadga", "khadga_broad", "maha_khadga", "sword", "blade"),
        ("chakra", "chakra_d", "sudarshana", "discus"),
        ("gada", "gada_spiked", "naga_gada", "mace", "mudgara"),
        ("dhanush", "dhanush_bare", "dhanush_d", "bow"),
        ("bana", "arrow", "shara"),
        ("shankha", "shankha_d", "conch"),
        ("ghanta", "ghanta_d", "bell"),
        ("padma", "padma_d", "nila_padma", "lotus"),
        ("parashu", "axe"),
        ("damaru", "damaru_prop"),
        ("khatvanga", "skull_staff"),
        ("kapala", "skull_cup"),
    )
    for grp in alias_groups:
        if q_low in grp and any(tok in h_low for tok in grp):
            return True
    return False


def _resolve_arm_override(
    idx: int,
    n: int,
    arm: Arm,
    tier: int,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]],
) -> Dict[str, Any]:
    """Match an arm against optional `arm_overrides` by index, negative index, side+tier (`L0`/`R1`), or weapon token."""
    if not arm_overrides:
        return {}
    merged: Dict[str, Any] = {}
    side_tag = f"{'L' if arm.sd < 0 else 'R'}{tier}"
    for key, val in arm_overrides.items():
        if not isinstance(val, dict):
            continue
        matched = False
        if isinstance(key, int):
            norm_k = key if key >= 0 else n + key
            matched = (norm_k == idx)
        else:
            ks = str(key).strip()
            if ks.upper() == side_tag:
                matched = True
            elif _match_weapon_token(arm.hold, ks):
                matched = True
        if matched:
            merged.update(val)
    # Map friendly `mode` / `role` and `intensity` keys into canonical role/amplitude/energy fields
    _mode_to_role = {
        "strike": "strike",
        "attack": "strike",
        "parry": "parry_guard",
        "block": "parry_guard",
        "guard": "guard_stance",
        "defend": "guard_stance",
        "idle": "idle_rest",
        "rest": "idle_rest",
        "calm": "idle_rest",
        "thrust": "counter_thrust",
        "counter": "counter_thrust",
        "counter_thrust": "counter_thrust",
        "slash": "whip_slash",
        "whip": "whip_slash",
        "whirl": "whip_slash",
        "hold": "brace_anchor",
        "brace": "brace_anchor",
    }
    if "mode" in merged and "role" not in merged:
        _mode_key = str(merged.get("mode") or "").strip().lower()
        if _mode_key in _mode_to_role:
            merged["role"] = _mode_to_role[_mode_key]
    elif "role" in merged and merged["role"] is not None:
        _role_key = str(merged.get("role") or "").strip().lower()
        if _role_key in _mode_to_role:
            merged["role"] = _mode_to_role[_role_key]
    if "prev_role" in merged and merged["prev_role"] is not None:
        _prole_key = str(merged.get("prev_role") or "").strip().lower()
        if _prole_key in _mode_to_role:
            merged["prev_role"] = _mode_to_role[_prole_key]

    if "intensity" in merged and merged["intensity"] is not None:
        try:
            _iv = float(merged["intensity"])
            if math.isfinite(_iv):
                _iv = _clamp(_iv, 0.25, 2.0)
                merged.setdefault("amplitude", _iv)
                merged.setdefault("energy", _iv)
        except (TypeError, ValueError):
            pass

    _num_defaults = {
        "speed": 1.0,
        "amplitude": 1.0,
        "energy": 1.0,
        "intensity": 1.0,
        "phase_offset": 0.0,
        "upper_offset": 0.0,
        "fore_offset": 0.0,
        "hold_angle_offset": 0.0,
        "dx": 0.0,
        "dy": 0.0,
        "retract_t": 0.0,
        "manifest_t": 1.0,
        "alpha": 1.0,
        "weapon_scale": 1.0,
        "role_blend": 1.0,
        "transition_t": 1.0,
    }
    for nk, ndef in _num_defaults.items():
        if nk in merged and merged[nk] is not None:
            try:
                fv = float(merged[nk])
                merged[nk] = fv if math.isfinite(fv) else ndef
            except (TypeError, ValueError):
                merged[nk] = ndef
    return merged


def _sort_arms_z_order(
    posed_items: List[Tuple[Arm, Optional[Dict[str, Any]], Optional[str]]],
) -> Tuple[List[Arm], List[str], List[Dict[str, Any]]]:
    """Preserve index-parity of posed arms (for builder transfer safety) while ordering FX back-to-front.

    Shoulder-stack Z-order is enforced via each Arm's `back` flag (routed by `crayon_human` into
    `arms_back` behind the torso vs `arms` in front of the torso) and progressive `dy` stacking.
    """
    out_arms = [it[0] for it in posed_items]
    fx_pairs = sorted(
        [(it[0], it[1], it[2]) for it in posed_items if it[2]],
        key=lambda item: (0 if bool(getattr(item[0], "back", False)) else 1, -(int(item[1]["tier"]) if item[1] else 0)),
    )
    out_fx = [it[2] for it in fx_pairs]
    out_metas = [it[1] for it in posed_items if it[1] is not None]
    return out_arms, out_fx, out_metas


def _apply_all_weapon_combat_core(
    base_arms: Sequence[Any],
    combo: str = "all_weapons_barrage",
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    sw: float = 140.0,
    stagger: Optional[float] = None,
    side_combat_fan: bool = False,
    active_indices: Optional[Sequence[int]] = None,
    active_weapon: Optional[Union[str, Sequence[str]]] = None,
    locked_indices: Optional[Sequence[int]] = None,
    locked_weapons: Optional[Sequence[Union[str, int]]] = None,
    unarmed: bool = False,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
) -> Tuple[List[Arm], List[str], List[Dict[str, Any]]]:
    """Internal engine returning `(new_arms, fx_svg_list, arm_metas)` for torso recoil & Z-sorting."""
    try:
        phase = float(phase)
        if not math.isfinite(phase):
            phase = 0.5
    except (TypeError, ValueError):
        phase = 0.5
    if stagger is not None:
        try:
            stagger = float(stagger)
            if not math.isfinite(stagger):
                stagger = None
        except (TypeError, ValueError):
            stagger = None
    combo_key, spec = _resolve_combo(combo)
    arms = _coerce_arms(base_arms)
    if not arms:
        return [], [], []
    if unarmed:
        arms = [
            _clone_arm(a, hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0, hand="open")
            for a in arms
        ]

    n = len(arms)
    locked_set = set()
    if locked_indices is not None:
        for li in locked_indices:
            idx_l = int(li) if int(li) >= 0 else n + int(li)
            if 0 <= idx_l < n:
                locked_set.add(idx_l)
    if locked_weapons is not None:
        for lw in locked_weapons:
            if isinstance(lw, int):
                idx_l = lw if lw >= 0 else n + lw
                if 0 <= idx_l < n:
                    locked_set.add(idx_l)
            else:
                for i, a in enumerate(arms):
                    if _match_weapon_token(a.hold, str(lw)):
                        locked_set.add(i)

    active_set: Optional[set] = None
    if active_indices is not None or active_weapon is not None or active_arms is not None:
        active_set = set()
        if active_indices is not None:
            for ai in active_indices:
                idx_a = int(ai) if int(ai) >= 0 else n + int(ai)
                if 0 <= idx_a < n and idx_a not in locked_set:
                    active_set.add(idx_a)
        if active_weapon is not None:
            w_specs = (
                list(active_weapon)
                if isinstance(active_weapon, (list, tuple, set))
                else [active_weapon]
            )
            for ws in w_specs:
                if isinstance(ws, int):
                    idx_a = ws if ws >= 0 else n + ws
                    if 0 <= idx_a < n and idx_a not in locked_set:
                        active_set.add(idx_a)
                else:
                    for i, a in enumerate(arms):
                        if i not in locked_set and _match_weapon_token(a.hold, str(ws)):
                            active_set.add(i)
        if active_arms is not None:
            if isinstance(active_arms, dict):
                # Dict mode: {idx_or_weapon: True/False}
                for ak, enabled in active_arms.items():
                    matched_idxs: List[int] = []
                    if isinstance(ak, int):
                        idx_a = ak if ak >= 0 else n + ak
                        if 0 <= idx_a < n:
                            matched_idxs.append(idx_a)
                    else:
                        for i, a in enumerate(arms):
                            if _match_weapon_token(a.hold, str(ak)):
                                matched_idxs.append(i)
                    for mi in matched_idxs:
                        if enabled and mi not in locked_set:
                            active_set.add(mi)
                        elif not enabled:
                            locked_set.add(mi)
                            active_set.discard(mi)
                # If dict only specified False entries, keep all other non-locked arms active
                if not any(bool(v_) for v_ in active_arms.values()):
                    active_set = {i for i in range(n) if i not in locked_set}
            else:
                for aa in active_arms:
                    if isinstance(aa, int):
                        idx_a = aa if aa >= 0 else n + aa
                        if 0 <= idx_a < n and idx_a not in locked_set:
                            active_set.add(idx_a)
                    else:
                        for i, a in enumerate(arms):
                            if i not in locked_set and _match_weapon_token(a.hold, str(aa)):
                                active_set.add(i)

    stg = float(spec["stagger"]) if stagger is None else float(stagger)
    u_master = _clamp01(phase)

    side_indices: Dict[str, List[int]] = {"L": [], "R": []}
    for idx, a in enumerate(arms):
        side_indices["L" if a.sd < 0 else "R"].append(idx)

    # Order tiers by actual wrist elevation (-wy: lowest wrist = tier 0, highest wrist = top tier)
    tier_map: Dict[int, Tuple[int, int]] = {}
    for s_key, idxs in side_indices.items():
        def _elev_key(i: int) -> Tuple[float, float, float]:
            _, _, (_, wy) = _arm_joints_for_view(arms[i], sw=sw, view=view, facing=facing)
            return (-wy, float(arms[i].fore), -float(arms[i].dy))
        ordered = sorted(idxs, key=_elev_key)
        tot = max(1, len(ordered))
        for t_idx, orig_i in enumerate(ordered):
            tier_map[orig_i] = (t_idx, tot)

    posed_items: List[Tuple[Arm, Optional[Dict[str, Any]], Optional[str]]] = []

    for idx, arm in enumerate(arms):
        tier, total_tiers = tier_map[idx]
        ovr = _resolve_arm_override(idx, n, arm, tier, arm_overrides)
        if ovr.get("visible") is False:
            continue

        is_locked = (idx in locked_set) or (active_set is not None and idx not in active_set)
        if is_locked:
            posed_items.append((_clone_arm(arm), None, None))
            continue

        # Interleaved martial cadence: guarantees simultaneous anticipation, explosive whip, and parry-guard!
        side_shift = 0.0 if arm.sd < 0 else (0.28 + (tier % 2) * 0.11)
        local_phase = (u_master - tier * stg - side_shift) % 1.0

        posed_arm, meta = weapon_arm_kinematics(
            arm,
            tier=tier,
            total_tiers=total_tiers,
            combo=combo_key,
            phase=local_phase,
            view=view,
            facing=facing,
            sw=sw,
            side_combat_fan=side_combat_fan,
            arm_override=ovr,
        )
        fx_frag = _build_weapon_fx(meta, seed=11 + idx * 7)
        posed_items.append((posed_arm, meta, fx_frag))

    return _sort_arms_z_order(posed_items)


def apply_all_weapon_combat(
    base_arms: Sequence[Any],
    combo: str = "all_weapons_barrage",
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    sw: float = 140.0,
    stagger: Optional[float] = None,
    side_combat_fan: bool = False,
    active_indices: Optional[Sequence[int]] = None,
    active_weapon: Optional[Union[str, Sequence[str]]] = None,
    locked_indices: Optional[Sequence[int]] = None,
    locked_weapons: Optional[Sequence[Union[str, int]]] = None,
    unarmed: bool = False,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
) -> Tuple[List[Arm], List[str]]:
    """Apply cinema-grade staggered all-weapon combat choreography to ANY 4-, 6-, 8-, or 10/20-arm rig.

    Supports optional `arm_overrides` (per-arm speed, phase_offset, angle offsets, role, visibility, fx)
    and `active_arms` (sequence of arm indices/weapon names or `{key: bool}` dict) while preserving
    100% backward compatibility with all prior signatures.
    """
    new_arms, fx_svg_list, _ = _apply_all_weapon_combat_core(
        base_arms=base_arms,
        combo=combo,
        phase=phase,
        view=view,
        facing=facing,
        sw=sw,
        stagger=stagger,
        side_combat_fan=side_combat_fan,
        active_indices=active_indices,
        active_weapon=active_weapon,
        locked_indices=locked_indices,
        locked_weapons=locked_weapons,
        unarmed=unarmed,
        arm_overrides=arm_overrides,
        active_arms=active_arms,
    )
    return new_arms, fx_svg_list


def apply_side_combat_fan(
    base_arms: Sequence[Any],
    facing: int = 1,
    phase: float = 0.5,
    sw: float = 140.0,
    combo: str = "all_weapons_barrage",
    stagger: Optional[float] = None,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
) -> List[Arm]:
    """Apply forward-biased side multi-arm battle fanning with staggered martial physics."""
    posed_arms, _ = apply_all_weapon_combat(
        base_arms,
        combo=combo,
        phase=phase,
        view="side",
        facing=facing,
        sw=sw,
        stagger=stagger,
        side_combat_fan=True,
        arm_overrides=arm_overrides,
        active_arms=active_arms,
    )
    return posed_arms


# ---------------------------------------------------------------------------
# 3. Unified Deity Frame Renderer (`multi_arm_combat_frame`)
# ---------------------------------------------------------------------------

def _resolve_deity_builder(deity: Union[str, Callable[..., Figure]]) -> Tuple[str, Callable[..., Figure]]:
    if callable(deity):
        return getattr(deity, "__name__", "custom_deity"), deity
    key = str(deity or "chandika").strip().lower().replace("-", "_").replace(" ", "_")
    import myth_asura
    import myth_cast
    import myth_devi
    import myth_gods
    import myth_indra
    table: Dict[str, Callable[..., Any]] = {
        "chandika": myth_devi.chandika,
        "durga": myth_devi.durga,
        "kali": myth_devi.kali,
        "chamunda": myth_devi.kali,
        "vishnu": myth_gods.vishnu,
        "narayana": myth_gods.vishnu,
        "shiva": myth_gods.shiva,
        "mahadeva": myth_gods.shiva,
        "indra": myth_indra.indra,
        "ravana": myth_cast.ravana,
        "dashagriva": myth_cast.ravana,
        "mahisha": myth_asura.mahisha,
        "mahishasura": myth_asura.mahisha,
        "asura": myth_asura.asura_warrior,
        "asura_warrior": myth_asura.asura_warrior,
        "madhu": myth_asura.shumbha,
        "kaitabha": myth_asura.nishumbha,
        "shumbha": myth_asura.shumbha,
        "nishumbha": myth_asura.nishumbha,
        "chanda": myth_asura.chanda,
        "munda": myth_asura.munda,
    }
    if key not in table:
        try:
            import kit_registry as _kr
            _fn = _kr.get_character(key)
            if callable(_fn):
                return key, _fn
        except Exception:
            pass
        valid = ", ".join(sorted(table.keys()))
        raise ValueError(f"Unknown deity {deity!r}. Supported deities: {valid} (or pass any callable builder).")
    return key, table[key]


def _filter_builder_kwargs(builder: Callable[..., Any], kwargs: Dict[str, Any]) -> Dict[str, Any]:
    sig = inspect.signature(builder)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return dict(kwargs)
    return {k: v for k, v in kwargs.items() if k in sig.parameters}


def _resolve_mandala_style(deity_name: str, mandala_style: Optional[str] = None) -> str:
    if mandala_style is not None and str(mandala_style).strip():
        return str(mandala_style).strip().lower()
    dn = str(deity_name or "").strip().lower()
    if dn in ("chandika", "durga", "kali", "chamunda") or any(
        k in dn for k in ("chandika", "durga", "kali", "chamunda", "shakti", "devi")
    ):
        return "shakti"
    if dn in ("vishnu", "narayana") or any(k in dn for k in ("vishnu", "narayana", "krishna", "rama")):
        return "sudarshana"
    if dn in ("shiva", "mahadeva") or any(k in dn for k in ("shiva", "mahadeva", "rudra", "bhairava")):
        return "pashupata"
    return "brahmastra"


def _resolve_anime_aura_style(deity_name: str, mandala_key: str) -> str:
    dn = str(deity_name or "").strip().lower()
    if dn in ("ravana", "dashagriva"):
        return "asura_ember"
    if mandala_key == "shakti":
        return "raudra_crimson"
    if mandala_key == "sudarshana":
        return "vishwaroopa_gold"
    return "tapas_saffron"


def _resolve_anime_speed_tone(mandala_key: str) -> str:
    if mandala_key == "shakti":
        return "crimson"
    if mandala_key == "sudarshana":
        return "gold"
    return "ink"


def _import_anime_fx_engine() -> Optional[Any]:
    try:
        import anime_fx_engine as _afe
        return _afe
    except Exception:
        return None


def _call_anime_fx(afe: Any, fn_name: str, **kwargs: Any) -> str:
    fn = getattr(afe, fn_name, None)
    if not callable(fn):
        return ""
    try:
        sig = inspect.signature(fn)
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
        call_kw = dict(kwargs) if has_var_kw else {k: v for k, v in kwargs.items() if k in sig.parameters}
        out = fn(**call_kw)
        return out if isinstance(out, str) else ""
    except Exception:
        return ""


def multi_arm_combat_frame(
    deity: Union[str, Callable[..., Any]] = "chandika",
    combo: str = "all_weapons_barrage",
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    w: int = 1080,
    h: int = 1400,
    bg: str = "#f4ead6",
    include_fx: bool = True,
    stagger: Optional[float] = None,
    uid: Optional[str] = None,
    side_combat_fan: bool = True,
    anime_fx: bool = False,
    mandala_style: Optional[str] = None,
    active_weapon: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    active_move: Optional[str] = None,
    locked_weapons: Optional[Sequence[Union[str, int]]] = None,
    unarmed: bool = False,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
    arm_count: Optional[int] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    base_arm_count: int = 2,
    **deity_kwargs: Any,
) -> str:
    """Render a standalone SVG combat frame of any multi-arm deity with staggered martial physics & torso recoil."""
    try:
        w = max(16, int(round(float(w)))) if math.isfinite(float(w)) else 1280
    except (TypeError, ValueError):
        w = 1280
    try:
        h = max(16, int(round(float(h)))) if math.isfinite(float(h)) else 720
    except (TypeError, ValueError):
        h = 720
    try:
        _ph = float(phase)
    except (TypeError, ValueError):
        _ph = 0.5
    phase = _ph if math.isfinite(_ph) else 0.5
    try:
        _fc = float(facing)
        fd = -1 if (math.isfinite(_fc) and _fc < 0) else 1
    except (TypeError, ValueError):
        fd = 1
    if active_weapon is not None or active_move is not None or unarmed:
        try:
            import selective_arm_control as _sac
            mv = active_move or ("unarmed_punch" if unarmed else "thrust")
            return _sac.selective_arm_frame(
                width=w,
                height=h,
                mode=mv,
                canon=deity,
                active_weapon=active_weapon if active_weapon is not None else "trishula",
                phase=phase,
                view=_norm_view(view),
                facing=fd,
                locked_weapons=locked_weapons,
                bg=bg,
                include_fx=include_fx,
                uid=uid,
                **deity_kwargs,
            )
        except Exception:
            pass

    combo_key, spec = _resolve_combo(combo)
    v = _norm_view(view)
    u = _clamp01(phase)
    deity_name, builder = _resolve_deity_builder(deity)
    fig_uid = uid or _uid(f"mac_{deity_name[:3]}")
    is_ravana = deity_name in ("ravana", "dashagriva")
    extra_kw = dict(deity_kwargs)
    ravana_arm_count = int(extra_kw.pop("ravana_arms", extra_kw.pop("num_arms", 10)))

    # 1. Probe base canon figure for exact canon arms & shoulder width
    probe_kw = _filter_builder_kwargs(builder, {"uid": f"{fig_uid}_p", "view": v, "facing": fd})
    probe_fig = builder(**probe_kw)
    probe_main = getattr(probe_fig, "main", probe_fig)
    eff_arm_count = _safe_opt_int(arm_count, lo=2, hi=20)
    if is_ravana and "arms" not in extra_kw:
        base_arms = ravana_war_arms(eff_arm_count or ravana_arm_count)
    else:
        base_arms = list(getattr(probe_main, "arms", []) or [])
    sw = float(getattr(probe_main, "sw", 140.0))

    # 1b. Dynamic mid-clash arm manifestation / retraction (2 <-> 4 <-> 6 <-> 8 <-> 10)
    m_t = _safe_opt_float(manifest_t)
    r_t = _safe_opt_float(retract_t)
    if eff_arm_count is not None or m_t is not None or r_t is not None:
        base_arms, man_meta = apply_dynamic_arm_manifestation(
            base_arms,
            arm_count=eff_arm_count,
            manifest_t=m_t,
            retract_t=r_t,
            fighter_name=deity_name,
            sw=sw,
            view=v,
            facing=fd,
            base_count=max(2, _safe_opt_int(base_arm_count, lo=2, hi=10) or 2),
        )
    else:
        man_meta = {"shimmer_intensity": 0.0, "emerge_u": 1.0, "is_transitioning": False, "is_retracting": False}

    # 2. Compute staggered martial kinematics, Z-order depth & velocity-tied weapon smear FX
    eff_side_fan = bool(side_combat_fan) and (v == "side")
    combat_arms, fx_list, arm_metas = _apply_all_weapon_combat_core(
        base_arms,
        combo=combo_key,
        phase=u,
        view=v,
        facing=fd,
        sw=sw,
        stagger=stagger,
        side_combat_fan=eff_side_fan,
        locked_weapons=locked_weapons,
        arm_overrides=arm_overrides,
        active_arms=active_arms,
    )
    # If any individual arm is transitioning via per-arm retract_t/manifest_t, boost shoulder shimmer!
    per_arm_trans = [m for m in arm_metas if 0.04 < float(m.get("emerge_u", 1.0)) < 0.96]
    if per_arm_trans and float(man_meta.get("shimmer_intensity", 0.0)) < 0.45:
        avg_em = sum(float(m.get("emerge_u", 0.5)) for m in per_arm_trans) / len(per_arm_trans)
        man_meta = {
            **man_meta,
            "emerge_u": round(avg_em, 4),
            "shimmer_intensity": round(_clamp01(0.42 + 0.48 * math.sin(math.pi * avg_em)), 4),
            "is_transitioning": True,
            "is_retracting": any(float(m.get("retract_t", 0.0)) > 0.05 for m in per_arm_trans),
        }

    # 3. Torso counter-torque recoil, athletic warrior stance legs, and fierce Raudra acting
    recoil = compute_torso_recoil(arm_metas, spec, u_master=u, fd=fd)
    th_l, th_r, sh_w = spec["legs"]
    breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * u)
    shift = recoil["stance_shift"]
    is_sari_deity = deity_name in ("chandika", "durga")
    if v == "front":
        if is_sari_deity:
            legs = {
                "L": {"thigh": round(12.5 + 2.0 * breath + shift * 0.3, 2), "shin": 4.0, "lift": 0.0},
                "R": {"thigh": round(13.5 + 2.0 * breath - shift * 0.3, 2), "shin": 4.0, "lift": 0.0},
            }
        else:
            legs = fpe._level_legs(
                th_l + 2.5 * breath + shift * 0.4,
                th_r + 2.5 * breath - shift * 0.4,
                shin_wide=sh_w,
                shin_narrow_sign=1.0,
            )
    elif v == "3/4":
        legs = fpe._level_legs(
            th_l * 0.74 + 2.2 * breath + shift * 0.5,
            th_r * 0.74 + 2.2 * breath - shift * 0.5,
            shin_wide=sh_w * 0.5,
            shin_narrow_sign=1.0,
        )
    else:
        if is_sari_deity:
            legs = {
                "L": {"thigh": round(14.5 + shift * 0.6, 2), "shin": 4.5, "lift": 0.0},
                "R": {"thigh": round(-11.5 - shift * 0.5, 2), "shin": -14.0, "lift": 0.05},
            }
        else:
            legs = {
                "L": {"thigh": round(23.0 + shift * 0.8, 2), "shin": 6.5, "lift": 0.0},
                "R": {"thigh": round(-19.0 - shift * 0.6, 2), "shin": -22.5, "lift": 0.10},
            }

    expr_name = spec["expression"]
    if expr_name == "fierce_raudra" and "fierce_raudra" not in ch.EXPR:
        expr_name = "angry"

    build_kw: Dict[str, Any] = {
        "uid": fig_uid,
        "em": expr_name,
        "view": v,
        "facing": fd,
        "arms": combat_arms,
        "legs": legs,
        "tilt": recoil["tilt"],
        "head_tilt": recoil["head_tilt"],
        "head_nod_dy": recoil["head_nod_dy"],
        "mouth": spec["mouth"],
        "brow_dy": 4.5,
        "hair_sway": recoil["hair_sway"],
        "cloth_sway": recoil["cloth_sway"],
        "pallu_sway": recoil["pallu_sway"],
        "jewel_sway": recoil["jewel_sway"],
    }
    if "replace_arms" in inspect.signature(builder).parameters:
        build_kw["replace_arms"] = True
    build_kw.update(extra_kw)
    fig = builder(**_filter_builder_kwargs(builder, build_kw))

    # 4. Aspect-aware zero-clip framing (crown, raised weapons, smears, AND feet stay comfortably inside canvas!)
    n_arms = len(combat_arms)
    if is_ravana:
        wide_factor = 1.50 if n_arms <= 10 else 1.68
        ps = min(w / (1380.0 * wide_factor), h / 2140.0)
        px = w * (0.41 if (eff_side_fan and fd > 0) else (0.59 if (eff_side_fan and fd < 0) else 0.50))
        py = h * 0.395
    elif eff_side_fan:
        wide_factor = 1.12 if n_arms <= 4 else 1.28
        ps = min(w / (1380.0 * wide_factor), h / 2020.0)
        px = w * (0.38 if fd > 0 else 0.62)
        py = h * (0.355 if n_arms <= 4 else 0.365)
    else:
        wide_factor = 1.10 if n_arms <= 4 else (1.44 if n_arms <= 8 else 1.52)
        ps = min(w / (1380.0 * wide_factor), h / 2020.0)
        px = w * (0.47 if (v == "3/4" and fd > 0) else (0.53 if (v == "3/4" and fd < 0) else 0.50))
        py = h * (0.355 if n_arms <= 4 else 0.375)
    _attach_arm_alpha_scale_hook(fig)
    fig.place(px, py, ps)

    # 5. Seamless warm parchment backdrop, framing divine aura, grounded shadow, figure, and weapon VFX
    bg_col = _crayon_safe(bg)
    bg_parts: List[str] = [
        f'<rect width="{w}" height="{h}" fill="{bg_col}" stroke="none"/>',
        _rad_glow(px, h * 0.46, w * 0.78, h * 0.78,
                  [(0.0, CREAM_CORE, 0.42), (0.55, bg_col, 0.10), (1.0, bg_col, 0.0)],
                  prefix="pbg"),
    ]

    ground_y = min(h - 22.0, py + (1865.0 - DESIGN_HEAD_Y) * ps)
    bg_parts.append(
        f'<ellipse cx="{px:.1f}" cy="{ground_y:.1f}" rx="{245.0 * ps:.1f}" ry="{34.0 * ps:.1f}" '
        f'fill="{INK}" opacity="0.16" stroke="none"/>'
    )

    if include_fx:
        aura_cy = py + (1130.0 - DESIGN_HEAD_Y) * ps
        bg_parts.append(
            cfx.front_aura_flare(
                px,
                aura_cy,
                phase=u,
                scale=ps * (1.34 if n_arms >= 8 else 1.20),
                color=spec["aura_color"],
                style=spec["aura_style"],
                seed=29,
            )
        )
        if spec["raudra_boost"] >= 0.45 or combo_key in ("raudra_final_strike", "shield_and_counter"):
            bg_parts.append(
                cfx.front_ground_shatter(
                    px,
                    ground_y + 4.0,
                    phase=_clamp(0.28 + 0.45 * u, 0.22, 0.78),
                    scale=ps * 0.86,
                    color=UMBER_GROUND,
                    accent=SAFFRON,
                    seed=41,
                )
            )

    fg_parts: List[str] = []

    if anime_fx:
        _afe = _import_anime_fx_engine()
        if _afe is not None:
            resolved_mandala = _resolve_mandala_style(deity_name, mandala_style)
            mandala_cy = py + (1015.0 - DESIGN_HEAD_Y) * ps
            mandala_r = max(140.0, (340.0 if n_arms >= 8 else 285.0) * ps)
            mandala_svg = _call_anime_fx(
                _afe,
                "divine_mandala_seal",
                cx=px,
                cy=mandala_cy,
                t=u,
                radius=mandala_r,
                style=resolved_mandala,
                uid=f"{fig_uid}_mnd",
            )
            if mandala_svg:
                bg_parts.append(f'<g data-layer="anime_fx_mandala">{mandala_svg}</g>')

            aura_h = max(220.0, 560.0 * ps)
            aura_w = max(180.0, (460.0 if n_arms >= 8 else 360.0) * ps)
            aura_base_cy = ground_y - 0.45 * aura_h
            aura_svg = _call_anime_fx(
                _afe,
                "aura_flame_ribbons",
                cx=px,
                cy=aura_base_cy,
                t=u,
                height=aura_h,
                width=aura_w,
                style=_resolve_anime_aura_style(deity_name, resolved_mandala),
                uid=f"{fig_uid}_aur",
            )
            if aura_svg:
                bg_parts.append(f'<g data-layer="anime_fx_aura_ribbons">{aura_svg}</g>')

            if 0.40 <= u <= 0.65:
                climax_env = 1.0 - abs(u - 0.525) / 0.125
                spd_intensity = _clamp(0.58 + 0.37 * climax_env, 0.55, 0.95)
                speed_svg = _call_anime_fx(
                    _afe,
                    "speed_lines_radial",
                    w=w,
                    h=h,
                    cx=px,
                    cy=py + (1080.0 - DESIGN_HEAD_Y) * ps,
                    t=u,
                    intensity=spd_intensity,
                    tone=_resolve_anime_speed_tone(resolved_mandala),
                    uid=f"{fig_uid}_spd",
                )
                if speed_svg:
                    fg_parts.append(f'<g data-layer="anime_fx_speed_lines">{speed_svg}</g>')

    if include_fx and fx_list:
        main_fig = getattr(fig, "main", fig)
        fig_tilt = float(getattr(main_fig, "tilt", 0.0) or 0.0)
        sx_fig = -fig.ps if fig.pf else fig.ps
        tilt_tf = f" rotate({fig_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})" if abs(fig_tilt) > 1e-3 else ""
        fx_tf = (
            f'transform="translate({fig.px:.2f} {fig.py:.2f}) scale({sx_fig:.4f} {fig.ps:.4f}) '
            f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}"'
        )
        back_fx = [f for f in fx_list if 'data-z="back"' in f]
        front_fx = [f for f in fx_list if 'data-z="back"' not in f]
        if back_fx:
            bg_parts.append(f'<g data-layer="multi_arm_weapon_fx_back" {fx_tf}>' + "".join(back_fx) + "</g>")
        if front_fx:
            fg_parts.append(f'<g data-layer="multi_arm_weapon_fx" {fx_tf}>' + "".join(front_fx) + "</g>")

    if include_fx and float(man_meta.get("shimmer_intensity", 0.0)) > 0.05:
        fg_parts.append(_shoulder_manifest_shimmer_fx(fig, man_meta, phase=u, scale=ps * 1.45, seed=89))

    return scene([fig], bg="".join(bg_parts), w=w, h=h, fg="".join(fg_parts))


def selective_arm_attack(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    """Delegate to `selective_arm_control.selective_arm_attack` for independent per-arm weapon attacks."""
    import selective_arm_control as _sac
    return _sac.selective_arm_attack(*args, **kwargs)


def multi_arm_unarmed_punch(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    """Delegate to `selective_arm_control.multi_arm_unarmed_punch` for bare-hand multi-arm punches."""
    import selective_arm_control as _sac
    return _sac.multi_arm_unarmed_punch(*args, **kwargs)


def multi_arm_grasp_choke(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    """Delegate to `selective_arm_control.multi_arm_grasp_choke` for respectful bare-hand grasp/choke."""
    import selective_arm_control as _sac
    return _sac.multi_arm_grasp_choke(*args, **kwargs)


def multi_arm_two_hand_bow(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    """Delegate to `selective_arm_control.multi_arm_two_hand_bow` for two-hand divine bow archery."""
    import selective_arm_control as _sac
    return _sac.multi_arm_two_hand_bow(*args, **kwargs)


def selective_arm_frame(*args: Any, **kwargs: Any) -> str:
    """Delegate to `selective_arm_control.selective_arm_frame` for standalone selective-arm SVGs."""
    import selective_arm_control as _sac
    return _sac.selective_arm_frame(*args, **kwargs)


def render_selective_arm_catalog_sheet(*args: Any, **kwargs: Any) -> str:
    """Delegate to `selective_arm_control.render_selective_arm_catalog_sheet`."""
    import selective_arm_control as _sac
    return _sac.render_selective_arm_catalog_sheet(*args, **kwargs)


# ---------------------------------------------------------------------------
# 4. v44.0.0 Head-to-Head Multi-Arm Duel Choreography & Mid-Duel Arm Manifestation
# ---------------------------------------------------------------------------

DUEL_MATCHUPS: Dict[str, Dict[str, Any]] = {
    "durga_vs_mahisha": {
        "attacker": "durga",
        "defender": "mahisha",
        "attacker_combo": "shield_and_counter",
        "defender_combo": "raudra_final_strike",
        "attacker_arm_count": 8,
        "defender_arm_count": 4,
    },
    "durga_vs_ravana": {
        "attacker": "durga",
        "defender": "ravana",
        "attacker_combo": "all_weapons_barrage",
        "defender_combo": "all_weapons_barrage",
        "attacker_arm_count": 8,
        "defender_arm_count": 10,
    },
    "shiva_vs_asura": {
        "attacker": "shiva",
        "defender": "asura",
        "attacker_combo": "divine_whirlwind_slash",
        "defender_combo": "shield_and_counter",
        "attacker_arm_count": 4,
        "defender_arm_count": 4,
    },
    "durga_vs_shumbha": {
        "attacker": "durga",
        "defender": "shumbha",
        "attacker_combo": "shield_and_counter",
        "defender_combo": "all_weapons_barrage",
        "attacker_arm_count": 8,
        "defender_arm_count": 4,
    },
    "shiva_vs_ravana": {
        "attacker": "shiva",
        "defender": "ravana",
        "attacker_combo": "divine_whirlwind_slash",
        "defender_combo": "all_weapons_barrage",
        "attacker_arm_count": 4,
        "defender_arm_count": 10,
    },
    "vishnu_vs_madhu": {
        "attacker": "vishnu",
        "defender": "madhu",
        "attacker_combo": "astra_full_unleash",
        "defender_combo": "all_weapons_barrage",
        "attacker_arm_count": 4,
        "defender_arm_count": 4,
    },
    "vishnu_vs_madhu_kaitabha": {
        "attacker": "vishnu",
        "defender": "madhu",
        "attacker_combo": "astra_full_unleash",
        "defender_combo": "raudra_final_strike",
        "attacker_arm_count": 4,
        "defender_arm_count": 4,
    },
}


def _safe_float(val: Any, default: float = 0.0) -> float:
    if val is None:
        return float(default)
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _safe_opt_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else None
    except (TypeError, ValueError):
        return None


def _safe_opt_int(val: Any, lo: int = 2, hi: int = 20) -> Optional[int]:
    if val is None:
        return None
    try:
        fv = float(val)
        if not math.isfinite(fv):
            return None
        iv = int(round(fv))
        return max(lo, min(hi, iv))
    except (TypeError, ValueError):
        return None


def _is_asura_name(name: str) -> bool:
    nl = str(name or "").strip().lower()
    return any(
        tok in nl
        for tok in ("mahisha", "asura", "ravana", "dashagriva", "madhu", "kaitabha", "shumbha", "nishumbha", "chanda", "munda")
    )


def _asura_extra_arms(target_count: int, base_arms: Sequence[Arm]) -> List[Arm]:
    """Synthesize balanced auxiliary asura war arms when an asura manifests extra arms mid-duel."""
    out = [_clone_arm(a) for a in base_arms]
    pool: List[Tuple[str, float, float, str, float, float]] = [
        ("L", 78.0, 96.0, "parashu", -30.0, -8.0),
        ("R", 78.0, 96.0, "gada_spiked", 32.0, -8.0),
        ("L", 108.0, 126.0, "dhal", -16.0, -18.0),
        ("R", 108.0, 126.0, "shula", 36.0, -18.0),
        ("L", 126.0, 140.0, "khadga_broad", -34.0, -26.0),
        ("R", 126.0, 140.0, "tomara", 38.0, -26.0),
        ("L", 136.0, 148.0, "pasha", -32.0, -32.0),
        ("R", 136.0, 148.0, "mudgara", 36.0, -32.0),
    ]
    p_idx = 0
    while len(out) < target_count:
        side, u_a, f_a, hold, ha, dy = pool[p_idx % len(pool)]
        out.append(
            Arm(
                side,
                u_a,
                f_a,
                ul=184.0,
                fl=176.0,
                hand="fist",
                hold=hold,
                hold_angle=ha,
                dy=dy,
                back=True,
            )
        )
        p_idx += 1
    return out


def _deity_extra_arms(target_count: int, base_arms: Sequence[Arm]) -> List[Arm]:
    """Synthesize balanced auxiliary divine arms when a deity manifests extra arms mid-duel."""
    out = [_clone_arm(a) for a in base_arms]
    pool: List[Tuple[str, float, float, str, float, float]] = [
        ("L", 74.0, 92.0, "shankha_d", -22.0, -8.0),
        ("R", 74.0, 92.0, "trishula_d", 30.0, -8.0),
        ("L", 104.0, 122.0, "chakra_d", -24.0, -18.0),
        ("R", 104.0, 122.0, "khadga", 32.0, -18.0),
        ("L", 124.0, 138.0, "dhanush_bare", -16.0, -26.0),
        ("R", 124.0, 138.0, "bana", 36.0, -26.0),
        ("L", 134.0, 146.0, "padma_d", -14.0, -32.0),
        ("R", 134.0, 146.0, "gada", 34.0, -32.0),
    ]
    p_idx = 0
    while len(out) < target_count:
        side, u_a, f_a, hold, ha, dy = pool[p_idx % len(pool)]
        out.append(
            Arm(
                side,
                u_a,
                f_a,
                ul=182.0,
                fl=174.0,
                hand="fist",
                hold=hold,
                hold_angle=ha,
                dy=dy,
                back=True,
            )
        )
        p_idx += 1
    return out


def apply_dynamic_arm_manifestation(
    base_arms: Sequence[Any],
    arm_count: Optional[int] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    fighter_name: str = "deity",
    sw: float = 140.0,
    view: str = "side",
    facing: int = 1,
    base_count: int = 2,
) -> Tuple[List[Arm], Dict[str, Any]]:
    """Dynamically manifest or retract extra arms mid-duel with smooth shoulder bloom.

    Parameters
    ----------
    base_arms : Sequence[Arm]
        The fighter's canonical arm list.
    arm_count : int | None
        Target number of arms (e.g., 2, 4, 6, 8, 10, 20). Defaults to `len(base_arms)`.
    manifest_t : float | None
        Emergence progress in `[0.0, 1.0]` (0.0 = only `base_count` primary arms;
        1.0 = all `arm_count` arms fully manifested).
    retract_t : float | None
        Retraction progress in `[0.0, 1.0]` (0.0 = fully manifested; 1.0 = retracted to `base_count`).
    """
    arms = _coerce_arms(base_arms)
    if not arms:
        arms = _deity_extra_arms(2, [])

    fn_low = str(fighter_name or "deity").strip().lower()
    target_n = _safe_opt_int(arm_count, lo=2, hi=20)
    if target_n is None:
        target_n = len(arms)

    # Build full target arm pool cleanly
    if fn_low in ("ravana", "dashagriva") and target_n > len(arms):
        full_arms = ravana_war_arms(target_n)[:target_n]
    elif target_n > len(arms):
        if _is_asura_name(fn_low):
            full_arms = _asura_extra_arms(target_n, arms)
        else:
            full_arms = _deity_extra_arms(target_n, arms)
    elif target_n < len(arms):
        # Preserve lowest primary tiers balanced L/R
        l_arms = [a for a in arms if a.sd < 0]
        r_arms = [a for a in arms if a.sd >= 0]
        half_l = max(1, target_n // 2)
        half_r = max(1, target_n - half_l)
        picked: List[Arm] = []
        for i in range(max(half_l, half_r)):
            if i < half_l and i < len(l_arms):
                picked.append(l_arms[i])
            if i < half_r and i < len(r_arms):
                picked.append(r_arms[i])
        full_arms = picked[:target_n]
    else:
        full_arms = list(arms)

    m_t = _safe_opt_float(manifest_t)
    r_t = _safe_opt_float(retract_t)
    is_retracting = False
    is_transitioning = (m_t is not None) or (r_t is not None)

    if m_t is None and r_t is None:
        emerge_u = 1.0
    elif m_t is not None and r_t is None:
        emerge_u = _clamp01(m_t)
    elif m_t is None and r_t is not None:
        emerge_u = 1.0 - _clamp01(r_t)
        is_retracting = True
    else:
        emerge_u = _clamp01(m_t) * (1.0 - _clamp01(r_t))
        is_retracting = _clamp01(r_t) > 0.05

    bc = max(2, min(int(base_count), len(full_arms)))
    n_extra = max(0, len(full_arms) - bc)

    out_arms: List[Arm] = []
    manifested_indices: List[int] = []
    for idx, arm in enumerate(full_arms):
        if idx < bc or n_extra == 0 or not is_transitioning:
            out_arms.append(_clone_arm(arm))
            continue
        pair_idx = (idx - bc) // 2
        n_pairs = max(1, (n_extra + 1) // 2)
        # Stagger each auxiliary pair slightly for organic divine fan-out!
        stagger_start = (pair_idx / max(1.0, float(n_pairs))) * 0.34
        span = max(0.28, 1.0 - stagger_start)
        local_u = _clamp01((emerge_u - stagger_start) / span)
        if local_u <= 0.015:
            continue
        bloom = _smootherstep(local_u)
        # Elastic slight overshoot near full bloom
        overshoot = 1.0 + 0.055 * math.sin(math.pi * bloom) * (1.0 - 0.35 * bloom)
        scale_len = _lerp(0.40, 1.0, bloom) * overshoot
        tucked_upper = _lerp(24.0 if arm.upper >= 0 else -20.0, float(arm.upper), bloom)
        tucked_fore = _lerp(46.0 if arm.fore >= 0 else -16.0, float(arm.fore), bloom)
        arm_alpha = _clamp01(bloom ** 0.78)
        weapon_scale = _clamp(_lerp(0.26, 1.0, bloom ** 0.88), 0.22, 1.04)
        out_arms.append(
            _clone_arm(
                arm,
                upper=round(tucked_upper, 2),
                fore=round(tucked_fore, 2),
                ul=round(max(66.0, float(arm.ul) * scale_len), 1),
                fl=round(max(62.0, float(arm.fl) * scale_len), 1),
                back=True if idx >= bc else bool(getattr(arm, "back", False)),
                _mac_alpha=arm_alpha,
                _mac_weapon_scale=weapon_scale,
                _mac_emerge_u=local_u,
                _mac_retract_t=round(1.0 - local_u, 4),
                _mac_pre_tucked=True,
            )
        )
        manifested_indices.append(len(out_arms) - 1)

    # Shoulder shimmer intensity peaks cleanly during active manifestation/retraction
    if is_transitioning and n_extra > 0:
        if 0.02 < emerge_u < 0.98:
            shimmer_intensity = _clamp01(0.45 + 0.55 * math.sin(math.pi * emerge_u))
        elif emerge_u >= 0.98:
            shimmer_intensity = 0.38
        else:
            shimmer_intensity = 0.22
    else:
        shimmer_intensity = 0.0

    meta = {
        "emerge_u": round(emerge_u, 4),
        "shimmer_intensity": round(shimmer_intensity, 4),
        "is_transitioning": is_transitioning,
        "is_retracting": is_retracting,
        "active_arm_count": len(out_arms),
        "target_arm_count": target_n,
        "manifested_indices": manifested_indices,
    }
    return out_arms, meta


def _shoulder_manifest_shimmer_fx(
    fig: Any,
    manifest_meta: Dict[str, Any],
    phase: float = 0.5,
    scale: float = 1.0,
    seed: int = 71,
) -> str:
    """Render warm-gold shoulder shimmer motes as extra arms manifest or retract mid-duel."""
    intensity = float(manifest_meta.get("shimmer_intensity", 0.0))
    if intensity <= 0.05:
        return ""
    main_fig = getattr(fig, "main", fig)
    px = float(getattr(fig, "px", getattr(main_fig, "px", 320.0)))
    py = float(getattr(fig, "py", getattr(main_fig, "py", 220.0)))
    ps = float(getattr(fig, "ps", getattr(main_fig, "ps", 0.35)))
    pf = bool(getattr(fig, "pf", getattr(main_fig, "pf", False)))
    tilt = float(getattr(main_fig, "tilt", 0.0) or 0.0)
    pose = str(getattr(main_fig, "pose", "stand"))
    fd = 1 if int(getattr(main_fig, "facing", 1)) >= 0 else -1
    sh_cx, sh_cy = design_to_canvas(DESIGN_HEAD_X - 8.0 * fd, DESIGN_SHOULDER_Y + 26.0, px, py, ps, pf=pf, tilt=tilt, pose=pose)

    sc = max(0.22, float(scale))
    emerge_u = float(manifest_meta.get("emerge_u", 0.5))
    is_ret = bool(manifest_meta.get("is_retracting", False))
    r_base = (128.0 + 78.0 * emerge_u) * sc
    op = _clamp01(0.45 + 0.55 * intensity)

    parts: List[str] = [
        f'<g data-fx="shoulder_manifest_shimmer" data-emerge="{emerge_u:.3f}" '
        f'data-retracting="{1 if is_ret else 0}" transform="translate({sh_cx:.1f} {sh_cy:.1f})" pointer-events="none">',
        _rad_glow(
            0.0,
            0.0,
            r_base * 1.05,
            r_base * 0.85,
            [
                (0.0, CREAM_CORE, 0.44 * op),
                (0.38, GOLD_LIGHT, 0.34 * op),
                (0.72, SAFFRON, 0.18 * op),
                (1.0, AMBER_DEEP, 0.0),
            ],
            prefix="shmr",
        ),
    ]

    # Twin warm-gold emergence/retraction aura arcs hugging the shoulder stack
    for k in range(2):
        r_arc = (76.0 + k * 42.0 + 26.0 * emerge_u) * sc
        a_dir = -1.0 if is_ret else 1.0
        a0 = math.radians(-125.0 + k * 14.0 + phase * 22.0 * a_dir)
        a1 = math.radians(38.0 - k * 10.0 + phase * 22.0 * a_dir)
        x0, y0 = math.cos(a0) * r_arc * fd, math.sin(a0) * r_arc
        x1, y1 = math.cos(a1) * r_arc * fd, math.sin(a1) * r_arc
        xm, ym = math.cos((a0 + a1) * 0.5) * r_arc * 1.18 * fd, math.sin((a0 + a1) * 0.5) * r_arc * 1.18
        sw_w = (7.2 - k * 2.0) * sc
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{AMBER_DEEP}" stroke-width="{sw_w + 3.2 * sc:.1f}" '
            f'stroke-linecap="round" opacity="{0.42 * op:.3f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{GOLD_BRIGHT if k == 1 else GOLD_LIGHT}" stroke-width="{sw_w:.1f}" '
            f'stroke-linecap="round" stroke-dasharray="{18.0 * sc:.1f} {9.0 * sc:.1f}" opacity="{0.86 * op:.3f}"/>'
        )

    # Warm-gold shimmer motes fanning outward (or spiraling inward on retraction)
    n_motes = 11
    for i in range(n_motes):
        h1 = _hash01(i + 1, seed)
        h2 = _hash01(i + 19, seed)
        ang = math.radians(-145.0 + (i / max(1, n_motes - 1)) * 290.0 + (h1 - 0.5) * 24.0)
        radial_u = (1.0 - emerge_u) if is_ret else emerge_u
        dist = (48.0 + (82.0 + 75.0 * h2) * (0.35 + 0.65 * radial_u)) * sc
        mx = math.cos(ang) * dist * (1.05 if (math.cos(ang) * fd > 0) else 0.78)
        my = math.sin(ang) * dist - (18.0 * h1 * sc)
        mr = (4.2 + 4.8 * h1) * sc
        m_fill = CREAM_CORE if i % 3 == 0 else (GOLD_LIGHT if i % 3 == 1 else SAFFRON)
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
            f'fill="{m_fill}" stroke="{AMBER_DEEP}" stroke-width="{1.2 * sc:.1f}" opacity="{0.92 * op:.3f}"/>'
        )
        if i % 3 == 0:
            parts.append(_diamond_glint(mx, my, mr * 2.8, CREAM_CORE, opacity=0.94 * op, rot=18.0 + i * 11.0))

    parts.append("</g>")
    return "".join(parts)


def _seg_closest_point(
    a0: Tuple[float, float],
    a1: Tuple[float, float],
    b0: Tuple[float, float],
    b1: Tuple[float, float],
) -> Tuple[float, Tuple[float, float]]:
    """Compute exact minimum distance and midpoint between two 2D weapon segments."""
    ax, ay = a1[0] - a0[0], a1[1] - a0[1]
    bx, by = b1[0] - b0[0], b1[1] - b0[1]
    rx, ry = a0[0] - b0[0], a0[1] - b0[1]
    a = ax * ax + ay * ay
    e = bx * bx + by * by
    f = bx * rx + by * ry
    if a <= 1e-6 and e <= 1e-6:
        mx, my = (a0[0] + b0[0]) * 0.5, (a0[1] + b0[1]) * 0.5
        return math.hypot(a0[0] - b0[0], a0[1] - b0[1]), (mx, my)
    if a <= 1e-6:
        s = 0.0
        t = _clamp01(f / e)
    else:
        c = ax * rx + ay * ry
        if e <= 1e-6:
            t = 0.0
            s = _clamp01(-c / a)
        else:
            b_dot = ax * bx + ay * by
            denom = a * e - b_dot * b_dot
            if abs(denom) > 1e-6:
                s = _clamp01((b_dot * f - c * e) / denom)
            else:
                s = 0.5
            t = (b_dot * s + f) / e
            if t < 0.0:
                t = 0.0
                s = _clamp01(-c / a)
            elif t > 1.0:
                t = 1.0
                s = _clamp01((b_dot - c) / a)
    px_a, py_a = a0[0] + ax * s, a0[1] + ay * s
    px_b, py_b = b0[0] + bx * t, b0[1] + by * t
    return math.hypot(px_a - px_b, py_a - py_b), ((px_a + px_b) * 0.5, (py_a + py_b) * 0.5)


def _compute_hit_stop(u: float) -> Dict[str, float]:
    """Compute cinema-grade micro hit-stop time dilation, shockwave pulse, and impact vibration."""
    u_c = _clamp01(_safe_float(u, 0.46))
    # Peak clash window: 0.38 .. 0.60 with brief micro hit-stop compression around 0.44 .. 0.54
    if 0.43 <= u_c <= 0.55:
        local = (u_c - 0.43) / 0.12
        # Hold phase gently near peak lock (0.485) so impact reads with crisp sakuga weight
        u_eff = _lerp(0.455, 0.515, _smoothstep(local))
        hs_inten = math.sin(math.pi * local)
        # Deterministic micro-vibration at clash peak (zero flicker randomness)
        vib_s = math.sin(local * math.pi * 6.0)
        jx = vib_s * 2.6 * hs_inten
        jy = math.cos(local * math.pi * 5.0) * 1.8 * hs_inten
    else:
        u_eff = u_c
        # Smooth ramp into/out of clash window
        d_peak = abs(u_c - 0.49)
        hs_inten = _clamp01(1.0 - d_peak / 0.24) * 0.65
        jx, jy = 0.0, 0.0
    return {
        "u_eff": round(u_eff, 4),
        "hs_inten": round(hs_inten, 4),
        "jx": round(jx, 2),
        "jy": round(jy, 2),
    }


def _apply_duel_parry_counter_choreography(
    posed_arms: List[Arm],
    arm_metas: List[Dict[str, Any]],
    view: str,
    facing: int,
    u_local: float,
    sw: float,
    hs_inten: float,
    arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
) -> Tuple[List[Arm], List[Dict[str, Any]], Dict[str, Any]]:
    """Choreograph simultaneous upper-arm parry-lock + lower-arm independent counter-thrust/slash.

    Respects explicit user `arm_overrides` on any arm while ensuring clear visual separation
    between the upper weapon parry clash and the lower counter-attack across side, 3/4, and front.
    """
    n = len(posed_arms)
    if n < 2:
        return posed_arms, arm_metas, {"parry_idx": 0 if n else None, "counter_idx": None}

    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    out_arms = [_clone_arm(a) for a in posed_arms]
    out_metas = [dict(m) if isinstance(m, dict) else {} for m in arm_metas]
    while len(out_metas) < n:
        out_metas.append({})

    # Identify user-explicitly-overridden indices so we honor their mode/angles
    user_parry_idxs: List[int] = []
    user_counter_idxs: List[int] = []
    for i, a in enumerate(out_arms):
        t_i = int(out_metas[i].get("tier", 0))
        ovr = _resolve_arm_override(i, n, a, t_i, arm_overrides)
        r_ovr = str(ovr.get("role", "")).lower()
        if r_ovr == "parry_guard":
            user_parry_idxs.append(i)
        elif r_ovr in ("counter_thrust", "whip_slash"):
            user_counter_idxs.append(i)

    def _is_offensive_weapon(arm: Arm) -> int:
        cat = classify_weapon(arm.hold)
        if cat in ("blade", "polearm", "blunt_thunder", "discus"):
            return 3
        if cat in ("archery_arrow", "sacred_lasso", "archery_bow"):
            return 2
        if cat in ("sacred_sound", "sacred_radiant") and arm.hold:
            return 1
        return 0

    def _is_arm_available(i: int) -> int:
        a = out_arms[i]
        alpha_a = _safe_float(getattr(a, "_mac_alpha", out_metas[i].get("alpha", 1.0)), 1.0)
        r_a = str(out_metas[i].get("role", ""))
        if alpha_a < 0.55 or r_a in ("idle_rest", "guard_stance"):
            return 0
        return 1

    def _arm_score_parry(i: int) -> Tuple[int, int, int, float, int]:
        a = out_arms[i]
        avail = _is_arm_available(i)
        is_inner = 1 if (v == "side" or (a.sd * fd > 0)) else 0
        w_rank = _is_offensive_weapon(a)
        _, _, (_, wy) = _arm_joints_for_view(a, sw=sw, view=v, facing=fd)
        # Active full-alpha weapon-bearing inner arm with higher wrist wins upper parry lock
        return (avail, is_inner, w_rank, -wy, int(out_metas[i].get("tier", 0)))

    parry_idx = user_parry_idxs[0] if user_parry_idxs else max(range(n), key=_arm_score_parry)

    # Pick an independent lower counter-thrust/slash arm distinct from parry_idx
    candidates = [i for i in range(n) if i != parry_idx]
    if user_counter_idxs:
        counter_idx = next((i for i in user_counter_idxs if i != parry_idx), candidates[0])
    else:
        def _arm_score_counter(i: int) -> Tuple[int, int, int, float]:
            a = out_arms[i]
            avail = _is_arm_available(i)
            is_inner = 1 if (v == "side" or (a.sd * fd > 0)) else 0
            w_rank = _is_offensive_weapon(a)
            _, _, (_, wy) = _arm_joints_for_view(a, sw=sw, view=v, facing=fd)
            # Active full-alpha weapon-bearing inner arm with lower wrist wins lower counter-thrust
            return (avail, is_inner, w_rank, wy)
        counter_idx = max(candidates, key=_arm_score_counter)

    # Clash lock envelope (smoothly converges into upper parry lock during 0.28..0.68)
    lock_u = math.sin(math.pi * _clamp01((u_local - 0.14) / 0.72))
    lock_u = _clamp01(0.45 + 0.55 * lock_u)
    # Counter-thrust surges sharply at a slightly offset phase so upper parry + lower thrust read together
    ctr_env = _strike_envelope((u_local + 0.06) % 1.0)
    ctr_surge = _clamp01(0.50 + 0.50 * ctr_env["swing"])

    # 1. Pose upper parry-lock arm so its weapon crosses cleanly into the central upper clash zone
    pa = out_arms[parry_idx]
    p_cat = classify_weapon(pa.hold)
    p_tip_len = abs(_PROP_LOCAL_TIP.get(str(pa.hold or ""), (0.0, 0.0))[1])
    is_long_parry = p_tip_len >= 450.0
    if v == "side":
        # Forward-upward diagonal parry lock in side profile (keep giant weapons like maha_khadga inside 720p frame!)
        s_sign = 1.0 if (pa.sd * fd >= 0) else -1.0
        if is_long_parry:
            tgt_u = s_sign * _lerp(74.0, 92.0, lock_u)
            tgt_f = s_sign * _lerp(94.0, 112.0, lock_u)
            tgt_ha = fd * _lerp(56.0, 68.0, lock_u)
        else:
            tgt_u = s_sign * _lerp(96.0, 118.0, lock_u)
            tgt_f = s_sign * _lerp(114.0, 134.0, lock_u)
            tgt_ha = fd * _lerp(36.0, 48.0, lock_u)
            if p_cat == "polearm":
                tgt_ha = fd * _lerp(42.0, 56.0, lock_u)
        pa = _clone_arm(
            pa,
            upper=round(_lerp(float(pa.upper), tgt_u, 0.72), 2),
            fore=round(_lerp(float(pa.fore), tgt_f, 0.72), 2),
            hold_angle=round(_lerp(float(pa.hold_angle), tgt_ha, 0.75), 2),
            back=False,
        )
    elif v == "3/4":
        # Reach inner upper arm decisively across center corridor toward opponent
        tgt_u = _lerp(102.0, 122.0, lock_u)
        tgt_f = _lerp(106.0, 128.0, lock_u)
        tgt_ha = fd * _lerp(46.0, 62.0, lock_u)
        pa = _clone_arm(
            pa,
            upper=round(_lerp(float(pa.upper), tgt_u, 0.78), 2),
            fore=round(_lerp(float(pa.fore), tgt_f, 0.78), 2),
            hold_angle=round(_lerp(float(pa.hold_angle), tgt_ha, 0.78), 2),
            back=False,
        )
    else:
        # Front view: extend inner upper arm strongly inward toward central clash plane
        tgt_u = _lerp(104.0, 126.0, lock_u)
        tgt_f = _lerp(108.0, 130.0, lock_u)
        tgt_ha = fd * _lerp(48.0, 64.0, lock_u)
        pa = _clone_arm(
            pa,
            upper=round(_lerp(float(pa.upper), tgt_u, 0.80), 2),
            fore=round(_lerp(float(pa.fore), tgt_f, 0.80), 2),
            hold_angle=round(_lerp(float(pa.hold_angle), tgt_ha, 0.80), 2),
            back=False,
        )

    pa = _enforce_face_clearance(pa, sw=sw, tier=int(out_metas[parry_idx].get('tier', 1)), view=v, facing=fd, total_tiers=max(2, n // 2))
    pa = _lock_weapon_grip(pa, p_cat, view=v, sw=sw, facing=fd)
    out_arms[parry_idx] = pa
    out_metas[parry_idx]["role"] = "parry_lock"
    out_metas[parry_idx]["is_parry_lock"] = True
    out_metas[parry_idx]["vel"] = max(float(out_metas[parry_idx].get("vel", 0.5)), 0.72 + 0.25 * hs_inten)

    # 2. Pose independent lower counter-thrust / low-slash arm BELOW the upper parry lock
    ca = out_arms[counter_idx]
    c_cat = classify_weapon(ca.hold)
    if v == "side":
        s_sign_c = 1.0 if (ca.sd * fd >= 0) else -1.0
        tgt_cu = s_sign_c * _lerp(44.0, 68.0, ctr_surge)
        tgt_cf = s_sign_c * _lerp(72.0, 96.0, ctr_surge)
        tgt_cha = fd * _lerp(74.0, 88.0, ctr_surge)
        ca = _clone_arm(
            ca,
            upper=round(_lerp(float(ca.upper), tgt_cu, 0.76), 2),
            fore=round(_lerp(float(ca.fore), tgt_cf, 0.76), 2),
            hold_angle=round(_lerp(float(ca.hold_angle), tgt_cha, 0.80), 2),
            back=False,
        )
    elif v == "3/4":
        tgt_cu = _lerp(56.0, 78.0, ctr_surge)
        tgt_cf = _lerp(74.0, 98.0, ctr_surge)
        tgt_cha = fd * _lerp(70.0, 86.0, ctr_surge)
        ca = _clone_arm(
            ca,
            upper=round(_lerp(float(ca.upper), tgt_cu, 0.76), 2),
            fore=round(_lerp(float(ca.fore), tgt_cf, 0.76), 2),
            hold_angle=round(_lerp(float(ca.hold_angle), tgt_cha, 0.78), 2),
            back=False,
        )
    else:
        tgt_cu = _lerp(54.0, 76.0, ctr_surge)
        tgt_cf = _lerp(72.0, 96.0, ctr_surge)
        tgt_cha = fd * _lerp(72.0, 86.0, ctr_surge)
        ca = _clone_arm(
            ca,
            upper=round(_lerp(float(ca.upper), tgt_cu, 0.76), 2),
            fore=round(_lerp(float(ca.fore), tgt_cf, 0.76), 2),
            hold_angle=round(_lerp(float(ca.hold_angle), tgt_cha, 0.78), 2),
            back=False,
        )

    ca = _enforce_face_clearance(ca, sw=sw, tier=int(out_metas[counter_idx].get('tier', 0)), view=v, facing=fd, total_tiers=max(2, n // 2))
    ca = _lock_weapon_grip(ca, c_cat, view=v, sw=sw, facing=fd)
    out_arms[counter_idx] = ca
    out_metas[counter_idx]["role"] = "counter_thrust"
    out_metas[counter_idx]["is_counter_strike"] = True
    out_metas[counter_idx]["vel"] = max(float(out_metas[counter_idx].get("vel", 0.5)), 0.78 * ctr_surge + 0.20)
    out_metas[counter_idx]["counter_surge"] = round(ctr_surge, 3)

    return out_arms, out_metas, {
        "parry_idx": parry_idx,
        "counter_idx": counter_idx,
        "counter_surge": round(ctr_surge, 3),
    }


def compute_weapon_clash_point(
    att_fig: Any,
    att_arms: Sequence[Arm],
    att_metas: Sequence[Dict[str, Any]],
    def_fig: Any,
    def_arms: Sequence[Arm],
    def_metas: Sequence[Dict[str, Any]],
    view: str = "side",
    w: int = 1280,
    h: int = 720,
) -> Dict[str, Any]:
    """Compute the exact canvas weapon-tip intersection point between attacker and defender arms.

    Prioritizes upper parry-lock weapon segments (and weapon-bearing arms over empty hands) so
    clash starbursts anchor tightly onto the true blade intersection, plus returns independent
    lower counter-thrust anchor vectors for simultaneous parry-while-countering VFX.
    """
    att_main = getattr(att_fig, "main", att_fig)
    def_main = getattr(def_fig, "main", def_fig)
    att_px = float(getattr(att_fig, "px", getattr(att_main, "px", w * 0.34)))
    def_px = float(getattr(def_fig, "px", getattr(def_main, "px", w * 0.66)))
    mid_x = (att_px + def_px) * 0.5
    mid_y = h * 0.44

    def _collect_segs(fig_obj: Any, main_obj: Any, arms_seq: Sequence[Arm], metas_seq: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        out_s: List[Dict[str, Any]] = []
        sw_f = float(getattr(main_obj, "sw", 140.0))
        fd_f = 1 if int(getattr(main_obj, "facing", 1)) >= 0 else -1
        px_f = float(getattr(fig_obj, "px", getattr(main_obj, "px", mid_x)))
        py_f = float(getattr(fig_obj, "py", getattr(main_obj, "py", mid_y)))
        ps_f = float(getattr(fig_obj, "ps", getattr(main_obj, "ps", 0.35)))
        pf_f = bool(getattr(fig_obj, "pf", getattr(main_obj, "pf", False)))
        tilt_f = float(getattr(main_obj, "tilt", 0.0) or 0.0)
        pose_f = str(getattr(main_obj, "pose", "stand"))
        for idx, arm in enumerate(arms_seq):
            m_chk = metas_seq[idx] if idx < len(metas_seq) and isinstance(metas_seq[idx], dict) else {}
            if _safe_float(getattr(arm, "_mac_alpha", m_chk.get("alpha", 1.0)), 1.0) < 0.35:
                continue
            w_info = compute_weapon_tip_world(arm, sw=sw_f, view=view, facing=fd_f, fig=main_obj, in_canvas=False)
            W_c = design_to_canvas(w_info["wrist"][0], w_info["wrist"][1], px_f, py_f, ps_f, pf=pf_f, tilt=tilt_f, pose=pose_f)
            T_c = design_to_canvas(w_info["tip"][0], w_info["tip"][1], px_f, py_f, ps_f, pf=pf_f, tilt=tilt_f, pose=pose_f)
            m = metas_seq[idx] if idx < len(metas_seq) and isinstance(metas_seq[idx], dict) else {}
            cat = classify_weapon(arm.hold)
            out_s.append({
                "idx": idx,
                "wrist": W_c,
                "tip": T_c,
                "hold": arm.hold or "unarmed",
                "category": cat,
                "has_weapon": bool(arm.hold) and cat != "unarmed",
                "role": str(m.get("role", "whip_slash")),
                "is_parry_lock": bool(m.get("is_parry_lock", False)),
                "is_counter_strike": bool(m.get("is_counter_strike", False)),
                "counter_surge": float(m.get("counter_surge", 0.65)),
                "vel": float(m.get("vel", 0.5)),
                "flash": float(m.get("flash", 0.5)),
                "tier": int(m.get("tier", 0)),
            })
        return out_s

    att_segs = _collect_segs(att_fig, att_main, att_arms, att_metas)
    def_segs = _collect_segs(def_fig, def_main, def_arms, def_metas)

    # Prefer weapon-bearing arms over unarmed hands whenever both fighters hold weapons
    att_pool = [s for s in att_segs if s["has_weapon"]] or att_segs
    def_pool = [s for s in def_segs if s["has_weapon"]] or def_segs

    best_score = 1e18
    best_pt = (mid_x, mid_y)
    best_dist = 9999.0
    best_pair = ("weapon", "weapon")
    best_ang = 0.0
    parry_pt: Optional[Tuple[float, float]] = None
    parry_best_d = 1e18

    for sa in att_pool:
        for sb in def_pool:
            dist, pt = _seg_closest_point(sa["wrist"], sa["tip"], sb["wrist"], sb["tip"])
            corridor_pen = abs(pt[0] - mid_x) * 0.22
            vel_bonus = (sa["vel"] + sb["vel"]) * 14.0
            parry_bonus = 42.0 if (sa["is_parry_lock"] and sb["is_parry_lock"]) else (
                20.0 if (sa["is_parry_lock"] or sb["is_parry_lock"]) else 0.0
            )
            score = dist + corridor_pen - vel_bonus - parry_bonus
            if score < best_score:
                best_score = score
                best_dist = dist
                best_pt = pt
                best_pair = (str(sa["hold"]), str(sb["hold"]))
                dx_w = sa["tip"][0] - sa["wrist"][0]
                dy_w = sa["tip"][1] - sa["wrist"][1]
                best_ang = math.degrees(math.atan2(dy_w, dx_w)) if (abs(dx_w) + abs(dy_w) > 1e-3) else 0.0
            if (sa["role"] in ("parry_guard", "parry_lock") or sb["role"] in ("parry_guard", "parry_lock")) and dist < parry_best_d:
                parry_best_d = dist
                parry_pt = pt

    cx = _clamp(best_pt[0], w * 0.16, w * 0.84)
    cy = _clamp(best_pt[1], h * 0.14, h * 0.80)
    prox = _clamp01(1.0 - best_dist / max(85.0, w * 0.26))
    intensity = _clamp01(0.52 + 0.48 * prox)

    sec_pt = None
    if parry_pt is not None and math.hypot(parry_pt[0] - cx, parry_pt[1] - cy) > max(38.0, w * 0.06):
        sec_pt = (_clamp(parry_pt[0], w * 0.16, w * 0.84), _clamp(parry_pt[1], h * 0.16, h * 0.82))

    # Extract independent lower counter-thrust anchors for simultaneous parry-while-countering VFX
    counter_att = next((s for s in att_segs if s["is_counter_strike"]), None)
    counter_def = next((s for s in def_segs if s["is_counter_strike"]), None)

    return {
        "x": round(cx, 1),
        "y": round(cy, 1),
        "distance": round(best_dist, 1),
        "intensity": round(intensity, 3),
        "weapons": best_pair,
        "clash_angle": round(best_ang, 1),
        "parry_point": (round(sec_pt[0], 1), round(sec_pt[1], 1)) if sec_pt else None,
        "counter_att": counter_att,
        "counter_def": counter_def,
    }


def _weapon_clash_spark_burst(
    cx: float,
    cy: float,
    phase: float = 0.5,
    intensity: float = 0.85,
    scale: float = 1.0,
    seed: int = 101,
    is_parry: bool = False,
    hit_stop: float = 0.5,
    clash_angle: float = 0.0,
) -> str:
    """Render crisp hand-drawn warm-gold/vermilion impact starburst & micro hit-stop shockwave.

    Designed to keep crossed weapon tips 100% crisp and readable (no bulky opaque donut rings),
    combining sharp tapered starburst spikes, flying curved ember arcs, and thin tilted shockwaves.
    """
    inten = _clamp01(_safe_float(intensity, 0.85))
    if inten <= 0.05:
        return ""
    u = _safe_float(phase, 0.5) % 1.0
    hs = _clamp01(_safe_float(hit_stop, 0.5))
    sc = max(0.22, _safe_float(scale, 1.0)) * (0.68 if is_parry else 0.92)
    pulse = 0.86 + 0.24 * math.sin(math.pi * u) + 0.16 * hs

    parts: List[str] = [
        f'<g data-fx="weapon_clash_spark_burst" data-clash-x="{cx:.1f}" data-clash-y="{cy:.1f}" '
        f'data-intensity="{inten:.3f}" data-hit-stop="{hs:.3f}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        # Tight warm luminous core glow (airy, never muddies the crossed weapons)
        _rad_glow(
            0.0,
            0.0,
            68.0 * sc * pulse,
            68.0 * sc * pulse,
            [
                (0.0, CREAM_CORE, 0.92 * inten),
                (0.28, GOLD_LIGHT, 0.58 * inten),
                (0.62, SAFFRON, 0.24 * inten),
                (0.88, VERMILION, 0.09 * inten),
                (1.0, VERMILION, 0.0),
            ],
            prefix="clsh",
        ),
    ]

    # Micro hit-stop shockwave: 1-2 razor-crisp thin tilted elliptical impact ripples
    n_rings = 1 if is_parry else 2
    tilt_deg = clash_angle * 0.35 + (14.0 if not is_parry else -18.0)
    for k in range(n_rings):
        ru = (u * 1.10 + k * 0.42) % 1.0
        rx_r = (26.0 + k * 22.0 + ru * 34.0) * sc * (0.92 + 0.18 * hs)
        ry_r = rx_r * (0.64 if k == 0 else 0.78)
        op_r = _clamp01((1.0 - ru * 0.52) * (0.78 + 0.20 * hs) * inten)
        sw_r = (3.0 - k * 0.7) * sc
        outer_c = VERMILION if k == 0 else FLAME_WARM
        inner_c = GOLD_LIGHT if k == 0 else SAFFRON
        parts.append(
            f'<g transform="rotate({tilt_deg:.1f})">'
            f'<ellipse cx="0" cy="0" rx="{rx_r:.1f}" ry="{ry_r:.1f}" fill="none" stroke="{outer_c}" '
            f'stroke-width="{sw_r + 1.4 * sc:.1f}" stroke-dasharray="{18.0 * sc:.1f} {9.0 * sc:.1f}" opacity="{op_r * 0.78:.3f}"/>'
            f'<ellipse cx="0" cy="0" rx="{rx_r:.1f}" ry="{ry_r:.1f}" fill="none" stroke="{inner_c}" '
            f'stroke-width="{sw_r:.1f}" stroke-dasharray="{14.0 * sc:.1f} {11.0 * sc:.1f}" opacity="{op_r * 0.94:.3f}"/>'
            f'</g>'
        )

    # Asymmetrical sharp hand-drawn starburst spikes (warm cream -> gold -> vermilion)
    n_rays = 8 if is_parry else 12
    for i in range(n_rays):
        h1 = _hash01(i + 7, seed)
        h2 = _hash01(i + 29, seed)
        ang = math.radians(i * (360.0 / n_rays) + (h1 - 0.5) * 16.0 + u * 24.0)
        is_major = (i % 3 == 0)
        r_tip = ((52.0 + 38.0 * h2) if is_major else (28.0 + 26.0 * h2)) * sc * pulse
        r_base = (5.0 + 3.0 * h1) * sc
        half_w = ((5.8 if is_major else 3.4) * sc)
        ca, sa = math.cos(ang), math.sin(ang)
        px_n, py_n = -sa, ca
        bx, by = ca * r_base, sa * r_base
        tx, ty = ca * r_tip, sa * r_tip
        lx, ly = bx + px_n * half_w, by + py_n * half_w
        rx_p, ry_p = bx - px_n * half_w, by - py_n * half_w
        fill_c = VERMILION if (i % 4 == 0) else (SAFFRON if (i % 2 == 0) else GOLD_LIGHT)
        parts.append(
            f'<polygon points="{lx:.1f},{ly:.1f} {tx:.1f},{ty:.1f} {rx_p:.1f},{ry_p:.1f} 0,0" '
            f'fill="{fill_c}" stroke="{CRIMSON_DEEP if is_major else AMBER_DEEP}" '
            f'stroke-width="{0.9 * sc:.1f}" stroke-linejoin="round" opacity="{0.90 * inten:.3f}"/>'
        )
        if is_major:
            tx_in, ty_in = ca * (r_tip * 0.72), sa * (r_tip * 0.72)
            lx_in, ly_in = bx + px_n * (half_w * 0.48), by + py_n * (half_w * 0.48)
            rx_in, ry_in = bx - px_n * (half_w * 0.48), by - py_n * (half_w * 0.48)
            parts.append(
                f'<polygon points="{lx_in:.1f},{ly_in:.1f} {tx_in:.1f},{ty_in:.1f} {rx_in:.1f},{ry_in:.1f} 0,0" '
                f'fill="{CREAM_CORE}" opacity="{0.96 * inten:.3f}"/>'
            )

    # Flying curved spark arcs & glowing ember flecks whipping off the blades
    n_arcs = 4 if is_parry else 8
    for i in range(n_arcs):
        h1 = _hash01(i + 53, seed)
        h2 = _hash01(i + 71, seed)
        ang = math.radians(i * (360.0 / n_arcs) + 18.0 + (h1 - 0.5) * 24.0 + u * 42.0)
        r0 = (20.0 + 14.0 * h1) * sc
        r1 = (58.0 + 48.0 * h2) * sc * pulse
        bend = (0.28 if i % 2 == 0 else -0.28)
        x0, y0 = math.cos(ang) * r0, math.sin(ang) * r0
        x1, y1 = math.cos(ang + bend) * r1, math.sin(ang + bend) * r1
        xm, ym = math.cos(ang + bend * 0.45) * ((r0 + r1) * 0.56), math.sin(ang + bend * 0.45) * ((r0 + r1) * 0.56)
        c_arc = VERMILION if i % 3 == 0 else (GOLD_BRIGHT if i % 3 == 1 else SAFFRON)
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{c_arc}" stroke-width="{(2.6 if i % 2 == 0 else 1.8) * sc:.1f}" '
            f'stroke-linecap="round" opacity="{0.88 * inten:.3f}"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{(2.2 + 1.8 * h1) * sc:.1f}" '
            f'fill="{CREAM_CORE}" stroke="{EMBER_RED}" stroke-width="{0.9 * sc:.1f}" opacity="{0.92 * inten:.3f}"/>'
        )

    # Razor-crisp 8-point warm-cream clash star at the exact blade intersection
    star_r = (34.0 if not is_parry else 22.0) * sc * pulse
    parts.append(_diamond_glint(0.0, 0.0, star_r, GOLD_LIGHT, opacity=0.95 * inten, rot=10.0 + u * 16.0))
    parts.append(_diamond_glint(0.0, 0.0, star_r * 0.78, CREAM_CORE, opacity=0.98 * inten, rot=55.0 + u * 16.0))
    parts.append("</g>")
    return "".join(parts)


def _counter_strike_streak_fx(
    seg: Optional[Dict[str, Any]],
    facing: int = 1,
    phase: float = 0.5,
    scale: float = 1.0,
    seed: int = 149,
) -> str:
    """Render a crisp directional counter-thrust lance streak / low slash arc on the lower counter arm."""
    if not seg:
        return ""
    surge = _clamp01(_safe_float(seg.get("counter_surge", 0.75), 0.75))
    if surge <= 0.15:
        return ""
    tx, ty = seg["tip"]
    wx, wy = seg["wrist"]
    fd = 1 if facing >= 0 else -1
    dx, dy = tx - wx, ty - wy
    ln = math.hypot(dx, dy)
    if ln < 6.0:
        ux, uy = float(fd), 0.10
    else:
        ux, uy = dx / ln, dy / ln
    # Stay tightly locked to the counter-weapon's actual blade axis (zero detached floating streak)
    ux = ux * 0.82 + fd * 0.18
    uy = uy * 0.82 + 0.04
    nrm = math.hypot(ux, uy) or 1.0
    ux, uy = ux / nrm, uy / nrm
    px_n, py_n = -uy, ux

    sc = max(0.22, _safe_float(scale, 1.0))
    reach = (42.0 + 36.0 * surge) * sc
    tail = (20.0 + 14.0 * surge) * sc
    op = _clamp01(0.45 + 0.50 * surge)

    x_start, y_start = tx - ux * tail, ty - uy * tail
    x_end, y_end = tx + ux * reach, ty + uy * reach
    hw = (9.5 + 4.5 * surge) * sc

    parts: List[str] = [
        f'<g data-fx="counter_strike_streak" data-surge="{surge:.3f}" pointer-events="none">',
        # Tapered warm-vermilion / gold thrust lance wedge
        f'<polygon points="{x_start + px_n * hw:.1f},{y_start + py_n * hw:.1f} '
        f'{x_end:.1f},{y_end:.1f} {x_start - px_n * hw:.1f},{y_start - py_n * hw:.1f}" '
        f'fill="{FLAME_WARM}" opacity="{0.42 * op:.3f}"/>',
        f'<polygon points="{x_start + px_n * (hw * 0.52):.1f},{y_start + py_n * (hw * 0.52):.1f} '
        f'{x_end:.1f},{y_end:.1f} {x_start - px_n * (hw * 0.52):.1f},{y_start - py_n * (hw * 0.52):.1f}" '
        f'fill="{GOLD_LIGHT}" opacity="{0.76 * op:.3f}"/>',
        f'<line x1="{x_start:.1f}" y1="{y_start:.1f}" x2="{x_end:.1f}" y2="{y_end:.1f}" '
        f'stroke="{CREAM_CORE}" stroke-width="{2.6 * sc:.1f}" stroke-linecap="round" opacity="{0.92 * op:.3f}"/>',
    ]
    # Twin parallel air-cut speed streaks flanking the counter-thrust
    for k, sign in enumerate((-1.0, 1.0)):
        off = (12.0 + k * 4.0) * sc * sign
        sx0 = x_start + px_n * off + ux * (10.0 * sc)
        sy0 = y_start + py_n * off + uy * (10.0 * sc)
        sx1 = x_end + px_n * (off * 0.55) - ux * (12.0 * sc)
        sy1 = y_end + py_n * (off * 0.55) - uy * (12.0 * sc)
        parts.append(
            f'<line x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" '
            f'stroke="{VERMILION if k == 0 else SAFFRON}" stroke-width="{2.0 * sc:.1f}" '
            f'stroke-linecap="round" stroke-dasharray="{14.0 * sc:.1f} {7.0 * sc:.1f}" opacity="{0.80 * op:.3f}"/>'
        )
    # Crisp glint at the counter-weapon tip
    parts.append(_diamond_glint(tx, ty, 16.0 * sc * (0.7 + 0.4 * surge), CREAM_CORE, opacity=0.92 * op, rot=22.0))
    parts.append("</g>")
    return "".join(parts)


def _stance_dust_puffs(
    foot_x: float,
    foot_y: float,
    facing: int = 1,
    phase: float = 0.5,
    intensity: float = 0.85,
    scale: float = 1.0,
    seed: int = 33,
) -> str:
    """Render billowing warm-crayon dust plumes & skid streaks under a combatant's braced feet."""
    inten = _clamp01(_safe_float(intensity, 0.85))
    if inten <= 0.05:
        return ""
    fd = 1 if facing >= 0 else -1
    u = _safe_float(phase, 0.5) % 1.0
    sc = max(0.22, _safe_float(scale, 1.0))
    parts: List[str] = [
        f'<g data-fx="stance_dust_puffs" transform="translate({foot_x:.1f} {foot_y:.1f})" pointer-events="none">'
    ]
    # Ground skid speed-lines radiating backward under the braced heels
    for s_i in range(3):
        sy = (-3.0 - s_i * 5.5) * sc
        sx0 = fd * (18.0 - s_i * 10.0) * sc
        sx1 = -fd * (64.0 + s_i * 26.0 + 18.0 * u) * sc
        parts.append(
            f'<line x1="{sx0:.1f}" y1="{sy:.1f}" x2="{sx1:.1f}" y2="{sy - 2.0 * sc:.1f}" '
            f'stroke="{UMBER_GROUND if s_i == 0 else OCHRE_ROPE}" stroke-width="{(2.4 - s_i * 0.4) * sc:.1f}" '
            f'stroke-linecap="round" opacity="{(0.55 - s_i * 0.10) * inten:.3f}"/>'
        )
    # 7 multi-tiered billowing warm parchment / sand / ochre dust clouds kicking behind braced feet
    for i in range(7):
        h1 = _hash01(i + 2, seed)
        h2 = _hash01(i + 15, seed)
        drift = (0.18 + 0.82 * ((u + i * 0.15) % 1.0))
        dx = -fd * (18.0 + (24.0 + i * 19.0) * drift) * sc
        dy = -(6.0 + (12.0 + 18.0 * h1) * drift + i * 2.8) * sc
        rx = (24.0 + 20.0 * h2) * sc * (0.78 + 0.38 * drift)
        ry = rx * (0.56 + 0.16 * h1)
        op = _clamp01((1.0 - drift * 0.36) * 0.78 * inten)
        fill_c = PARCHMENT if i % 3 == 0 else (PARCHMENT_EDGE if i % 3 == 1 else BUTTER_CREAM)
        stroke_c = UMBER_GROUND if i % 2 == 0 else OCHRE_ROPE
        parts.append(
            f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{fill_c}" stroke="{stroke_c}" stroke-width="{2.4 * sc:.1f}" opacity="{op:.3f}"/>'
        )
    # Front braced-foot compression puff (smaller warm puff kicking forward-upward at toe brace)
    f_dx = fd * (42.0 + 14.0 * u) * sc
    f_dy = -(8.0 + 7.0 * u) * sc
    parts.append(
        f'<ellipse cx="{f_dx:.1f}" cy="{f_dy:.1f}" rx="{19.0 * sc:.1f}" ry="{11.5 * sc:.1f}" '
        f'fill="{PARCHMENT_EDGE}" stroke="{UMBER_GROUND}" stroke-width="{2.0 * sc:.1f}" opacity="{0.64 * inten:.3f}"/>'
    )
    # Ground-kick pebbles & terracotta grit specks
    for j in range(6):
        hj = _hash01(j + 41, seed)
        hk = _hash01(j + 53, seed)
        px_g = -fd * (28.0 + 68.0 * hj) * sc
        py_g = -(14.0 + 34.0 * hk) * sc
        parts.append(
            f'<circle cx="{px_g:.1f}" cy="{py_g:.1f}" r="{(2.6 + 2.2 * hj) * sc:.1f}" '
            f'fill="{UMBER_GROUND if j % 2 == 0 else OCHRE_ROPE}" stroke="{INK}" '
            f'stroke-width="{0.9 * sc:.1f}" opacity="{0.68 * inten:.3f}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def multi_arm_duel_frame(
    attacker: Union[str, Callable[..., Any]] = "durga",
    defender: Union[str, Callable[..., Any]] = "mahisha",
    *,
    matchup: Optional[str] = None,
    attacker_combo: str = "shield_and_counter",
    defender_combo: str = "all_weapons_barrage",
    phase: float = 0.46,
    view: str = "side",
    w: int = 1280,
    h: int = 720,
    bg: str = "#f4ead6",
    include_fx: bool = True,
    parry_counter: bool = True,
    hit_stop: bool = True,
    dust_plumes: bool = True,
    stagger: Optional[float] = None,
    uid: Optional[str] = None,
    attacker_arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    defender_arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    attacker_active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
    defender_active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
    attacker_arm_count: Optional[int] = None,
    defender_arm_count: Optional[int] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    attacker_manifest_t: Optional[float] = None,
    defender_manifest_t: Optional[float] = None,
    attacker_retract_t: Optional[float] = None,
    defender_retract_t: Optional[float] = None,
    clash_intensity: Optional[float] = None,
    anime_fx: bool = False,
    attacker_kwargs: Optional[Dict[str, Any]] = None,
    defender_kwargs: Optional[Dict[str, Any]] = None,
) -> str:
    """Render a cinema-grade two-combatant multi-arm clash & counter-parry duel SVG frame (v46.0.0).

    Supports `side`, `3/4`, and `front` views for any two multi-arm deities or asuras
    (e.g., 8-arm Durga vs. Mahisha/Shumbha, 4-arm Shiva vs. 10-arm Ravana, 4-arm Vishnu vs.
    Madhu-Kaitabha), or pass a named `matchup` preset from `DUEL_MATCHUPS`.

    Features:
      - Simultaneous parry-while-countering (`parry_counter=True`): upper arms lock weapons with
        crisp warm-gold/vermilion impact starbursts at the exact weapon-tip intersection point,
        while lower arms independently launch a forward counter-thrust or slash!
      - Dynamic per-arm `attacker_arm_overrides` / `defender_arm_overrides` on BOTH combatants.
      - Micro hit-stop shockwaves (`hit_stop=True`), torso counter-torque recoil, billowing
        braced-foot dust plumes (`dust_plumes=True`), NaN/Inf phase safety, and zero border clipping.
    """
    if matchup is not None:
        mk = str(matchup).strip().lower().replace("-", "_").replace(" ", "_")
        if mk in DUEL_MATCHUPS:
            mp = DUEL_MATCHUPS[mk]
            attacker = mp["attacker"]
            defender = mp["defender"]
            attacker_combo = mp.get("attacker_combo", attacker_combo)
            defender_combo = mp.get("defender_combo", defender_combo)
            if attacker_arm_count is None:
                attacker_arm_count = mp.get("attacker_arm_count")
            if defender_arm_count is None:
                defender_arm_count = mp.get("defender_arm_count")

    u_raw = _clamp01(_safe_float(phase, 0.46))
    hs_info = _compute_hit_stop(u_raw) if hit_stop else {"u_eff": u_raw, "hs_inten": 0.45, "jx": 0.0, "jy": 0.0}
    u = hs_info["u_eff"]
    hs_inten = hs_info["hs_inten"]

    w = max(320, int(round(_safe_float(w, 1280.0))))
    h = max(200, int(round(_safe_float(h, 720.0))))
    v = _norm_view(view)
    stg = _safe_opt_float(stagger)

    att_combo_key, att_spec = _resolve_combo(attacker_combo)
    def_combo_key, def_spec = _resolve_combo(defender_combo)
    att_name, att_builder = _resolve_deity_builder(attacker)
    def_name, def_builder = _resolve_deity_builder(defender)
    duel_uid = uid or _uid(f"duel_{att_name[:3]}_{def_name[:3]}")

    att_m_t = _safe_opt_float(attacker_manifest_t)
    def_m_t = _safe_opt_float(defender_manifest_t)
    att_r_t = _safe_opt_float(attacker_retract_t)
    def_r_t = _safe_opt_float(defender_retract_t)
    shared_m_t = _safe_opt_float(manifest_t)
    shared_r_t = _safe_opt_float(retract_t)
    if shared_m_t is not None and att_m_t is None and def_m_t is None:
        att_m_t = shared_m_t
    if shared_r_t is not None and att_r_t is None and def_r_t is None:
        att_r_t = shared_r_t

    def _build_fighter(
        fname: str,
        builder: Callable[..., Any],
        combo_key: str,
        spec: Dict[str, Any],
        fd: int,
        u_local: float,
        arm_count: Optional[int],
        m_t: Optional[float],
        r_t: Optional[float],
        arm_ovrs: Optional[Dict[Union[int, str], Dict[str, Any]]],
        act_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]],
        extra_kw_in: Optional[Dict[str, Any]],
        tag: str,
    ) -> Tuple[Any, List[Arm], List[str], List[Dict[str, Any]], Dict[str, Any], Dict[str, float]]:
        extra_kw = dict(extra_kw_in or {})
        f_uid = f"{duel_uid}_{tag}"
        probe_kw = _filter_builder_kwargs(builder, {"uid": f"{f_uid}_p", "view": v, "facing": fd})
        probe_fig = builder(**probe_kw)
        probe_main = getattr(probe_fig, "main", probe_fig)
        is_rav = fname in ("ravana", "dashagriva")
        if is_rav and "arms" not in extra_kw:
            raw_arms = ravana_war_arms(_safe_opt_int(arm_count, lo=2, hi=20) or 10)
        else:
            raw_arms = list(getattr(probe_main, "arms", []) or [])
        sw_f = float(getattr(probe_main, "sw", 140.0))

        dyn_arms, man_meta = apply_dynamic_arm_manifestation(
            raw_arms,
            arm_count=arm_count,
            manifest_t=m_t,
            retract_t=r_t,
            fighter_name=fname,
            sw=sw_f,
            view=v,
            facing=fd,
            base_count=2,
        )

        eff_side_fan = (v == "side")
        posed_arms, fx_list, arm_metas = _apply_all_weapon_combat_core(
            dyn_arms,
            combo=combo_key,
            phase=u_local,
            view=v,
            facing=fd,
            sw=sw_f,
            stagger=stg,
            side_combat_fan=eff_side_fan,
            arm_overrides=arm_ovrs,
            active_arms=act_arms,
        )

        # Simultaneous upper parry-lock + lower counter-thrust/slash choreography
        if parry_counter:
            posed_arms, arm_metas, _ = _apply_duel_parry_counter_choreography(
                posed_arms,
                arm_metas,
                view=v,
                facing=fd,
                u_local=u_local,
                sw=sw_f,
                hs_inten=hs_inten,
                arm_overrides=arm_ovrs,
            )

        recoil = compute_torso_recoil(arm_metas, spec, u_master=u_local, fd=fd)
        # Amplify torso counter-torque recoil during micro hit-stop impact lock
        hs_recoil_deg = -fd * 3.8 * hs_inten
        eff_tilt = round(_clamp(recoil["tilt"] + hs_recoil_deg, -13.0, 13.0), 2)
        eff_head_tilt = round(_clamp(recoil["head_tilt"] - hs_recoil_deg * 0.45, -7.5, 7.5), 2)
        eff_sway_boost = -fd * 0.28 * hs_inten

        th_l, th_r, sh_w = spec["legs"]
        breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * u_local)
        shift = recoil["stance_shift"] + fd * 2.2 * hs_inten
        is_sari = fname in ("chandika", "durga")
        if v == "front":
            if is_sari:
                legs = {
                    "L": {"thigh": round(13.0 + 2.0 * breath + shift * 0.3, 2), "shin": 4.0, "lift": 0.0},
                    "R": {"thigh": round(14.0 + 2.0 * breath - shift * 0.3, 2), "shin": 4.0, "lift": 0.0},
                }
            else:
                legs = fpe._level_legs(th_l + 2.2 * breath + shift * 0.4, th_r + 2.2 * breath - shift * 0.4, shin_wide=sh_w, shin_narrow_sign=1.0)
        elif v == "3/4":
            legs = fpe._level_legs(th_l * 0.78 + 2.0 * breath + shift * 0.5, th_r * 0.78 + 2.0 * breath - shift * 0.5, shin_wide=sh_w * 0.5, shin_narrow_sign=1.0)
        else:
            if is_sari:
                legs = {
                    "L": {"thigh": round(15.0 + shift * 0.6, 2), "shin": 4.5, "lift": 0.0},
                    "R": {"thigh": round(-12.0 - shift * 0.5, 2), "shin": -14.5, "lift": 0.05},
                }
            else:
                legs = {
                    "L": {"thigh": round(23.0 + shift * 0.8, 2), "shin": 6.5, "lift": 0.0},
                    "R": {"thigh": round(-19.0 - shift * 0.6, 2), "shin": -22.0, "lift": 0.08},
                }

        expr_name = spec["expression"]
        if expr_name == "fierce_raudra" and "fierce_raudra" not in ch.EXPR:
            expr_name = "angry"

        build_kw: Dict[str, Any] = {
            "uid": f_uid,
            "em": expr_name,
            "view": v,
            "facing": fd,
            "arms": posed_arms,
            "legs": legs,
            "tilt": eff_tilt,
            "head_tilt": eff_head_tilt,
            "head_nod_dy": recoil["head_nod_dy"],
            "mouth": spec["mouth"],
            "brow_dy": 4.8,
            "hair_sway": round(recoil["hair_sway"] + eff_sway_boost, 3),
            "cloth_sway": round(recoil["cloth_sway"] + eff_sway_boost * 1.1, 3),
            "pallu_sway": round(recoil["pallu_sway"] + eff_sway_boost * 1.15, 3),
            "jewel_sway": round(recoil["jewel_sway"] + eff_sway_boost * 0.7, 3),
        }
        if "replace_arms" in inspect.signature(builder).parameters:
            build_kw["replace_arms"] = True
        build_kw.update(extra_kw)
        # Boost shoulder shimmer if any individual arm is transitioning via per-arm retract_t/manifest_t
        per_trans = [m for m in arm_metas if 0.04 < float(m.get("emerge_u", 1.0)) < 0.96]
        if per_trans and float(man_meta.get("shimmer_intensity", 0.0)) < 0.45:
            avg_em = sum(float(m.get("emerge_u", 0.5)) for m in per_trans) / len(per_trans)
            man_meta = {
                **man_meta,
                "emerge_u": round(avg_em, 4),
                "shimmer_intensity": round(_clamp01(0.42 + 0.48 * math.sin(math.pi * avg_em)), 4),
                "is_transitioning": True,
                "is_retracting": any(float(m.get("retract_t", 0.0)) > 0.05 for m in per_trans),
            }
        fig_out = builder(**_filter_builder_kwargs(builder, build_kw))
        _attach_arm_alpha_scale_hook(fig_out)
        return fig_out, posed_arms, fx_list, arm_metas, man_meta, recoil

    # Attacker faces right (+1), Defender faces left (-1) with subtle counter-phase stagger
    att_fig, att_arms, att_fx, att_metas, att_man, _ = _build_fighter(
        att_name, att_builder, att_combo_key, att_spec, +1, u,
        attacker_arm_count, att_m_t, att_r_t, attacker_arm_overrides, attacker_active_arms, attacker_kwargs, "att"
    )
    def_fig, def_arms, def_fx, def_metas, def_man, _ = _build_fighter(
        def_name, def_builder, def_combo_key, def_spec, -1, (u + 0.07) % 1.0,
        defender_arm_count, def_m_t, def_r_t, defender_arm_overrides, defender_active_arms, defender_kwargs, "def"
    )

    # Aspect-aware zero-clip duel placement using ps_duel-proportional gap so weapons ALWAYS cross!
    has_ravana = (att_name in ("ravana", "dashagriva")) or (def_name in ("ravana", "dashagriva"))
    has_wide_arms = (len(att_arms) >= 8) or (len(def_arms) >= 8)
    width_div = 2560.0 if has_ravana else (2300.0 if has_wide_arms else 2140.0)
    height_div = 2120.0 if has_ravana else 1900.0
    ps_duel = min(w / width_div, h / height_div)

    ground_y = h * 0.905
    py_base = ground_y - (1865.0 - DESIGN_HEAD_Y) * ps_duel

    # Proportional center-to-center design gap keeps extended weapons locked in ALL 3 views
    lunge_design = math.sin(math.pi * u) * 58.0 + hs_inten * 18.0
    if v == "side":
        gap_design = (875.0 if has_ravana else 830.0) - lunge_design
        dy_def = 0.0
    elif v == "3/4":
        gap_design = (860.0 if has_ravana else 800.0) - lunge_design
        dy_def = -h * 0.010
    else:
        gap_design = (895.0 if has_ravana else 825.0) - lunge_design * 0.85
        dy_def = 0.0

    half_gap = min(w * 0.215, max(w * 0.145, gap_design * ps_duel * 0.5))
    px_att = w * 0.50 - half_gap + hs_info["jx"] * 0.5
    px_def = w * 0.50 + half_gap - hs_info["jx"] * 0.5
    py_att = py_base
    py_def = py_base + dy_def

    att_fig.place(px_att, py_att, ps_duel)
    def_fig.place(px_def, py_def, ps_duel)

    # Compute exact weapon-tip intersection point + lower counter-strike anchor vectors
    clash_info = compute_weapon_clash_point(att_fig, att_arms, att_metas, def_fig, def_arms, def_metas, view=v, w=w, h=h)
    eff_clash_inten = _clamp01(_safe_float(clash_intensity, clash_info["intensity"]))

    bg_col = _crayon_safe(bg)
    bg_parts: List[str] = [
        f'<rect width="{w}" height="{h}" fill="{bg_col}" stroke="none"/>',
        _rad_glow(
            w * 0.50,
            h * 0.45,
            w * 0.62,
            h * 0.62,
            [(0.0, CREAM_CORE, 0.46), (0.52, bg_col, 0.12), (1.0, bg_col, 0.0)],
            prefix="duelbg",
        ),
        f'<ellipse cx="{w * 0.50:.1f}" cy="{ground_y + 4.0:.1f}" rx="{w * 0.45:.1f}" ry="{max(10.0, 28.0 * ps_duel):.1f}" '
        f'fill="{PARCHMENT_EDGE}" opacity="0.38" stroke="none"/>',
        f'<ellipse cx="{px_att:.1f}" cy="{ground_y:.1f}" rx="{240.0 * ps_duel:.1f}" ry="{30.0 * ps_duel:.1f}" '
        f'fill="{INK}" opacity="0.17" stroke="none"/>',
        f'<ellipse cx="{px_def:.1f}" cy="{ground_y + dy_def:.1f}" rx="{240.0 * ps_duel:.1f}" ry="{30.0 * ps_duel:.1f}" '
        f'fill="{INK}" opacity="0.17" stroke="none"/>',
    ]

    if include_fx:
        att_aura_cy = py_att + (1120.0 - DESIGN_HEAD_Y) * ps_duel
        def_aura_cy = py_def + (1120.0 - DESIGN_HEAD_Y) * ps_duel
        bg_parts.append(
            cfx.front_aura_flare(
                px_att, att_aura_cy, phase=u, scale=ps_duel * 1.06,
                color=att_spec["aura_color"], style=att_spec["aura_style"], seed=31,
            )
        )
        bg_parts.append(
            cfx.front_aura_flare(
                px_def, def_aura_cy, phase=(u + 0.14) % 1.0, scale=ps_duel * 1.06,
                color=def_spec["aura_color"], style=def_spec["aura_style"], seed=47,
            )
        )
        if dust_plumes:
            bg_parts.append(
                _stance_dust_puffs(
                    px_att, ground_y, facing=+1, phase=u,
                    intensity=0.82 + 0.18 * hs_inten, scale=ps_duel * 2.45, seed=61,
                )
            )
            bg_parts.append(
                _stance_dust_puffs(
                    px_def, ground_y + dy_def, facing=-1, phase=(u + 0.18) % 1.0,
                    intensity=0.82 + 0.18 * hs_inten, scale=ps_duel * 2.45, seed=79,
                )
            )

    fg_parts: List[str] = []

    if anime_fx:
        _afe = _import_anime_fx_engine()
        if _afe is not None:
            speed_svg = _call_anime_fx(
                _afe,
                "speed_lines_radial",
                w=w,
                h=h,
                cx=clash_info["x"],
                cy=clash_info["y"],
                t=u,
                intensity=_clamp(0.48 + 0.40 * eff_clash_inten, 0.44, 0.88),
                tone="gold",
                uid=f"{duel_uid}_spd",
            )
            if speed_svg:
                fg_parts.append(f'<g data-layer="duel_anime_speed_lines">{speed_svg}</g>')

    if include_fx:
        for f_obj, f_fx, l_tag in ((att_fig, att_fx, "attacker"), (def_fig, def_fx, "defender")):
            if not f_fx:
                continue
            m_obj = getattr(f_obj, "main", f_obj)
            f_tilt = float(getattr(m_obj, "tilt", 0.0) or 0.0)
            sx_f = -f_obj.ps if f_obj.pf else f_obj.ps
            tilt_tf = f" rotate({f_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})" if abs(f_tilt) > 1e-3 else ""
            fx_tf = (
                f'transform="translate({f_obj.px:.2f} {f_obj.py:.2f}) scale({sx_f:.4f} {f_obj.ps:.4f}) '
                f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}"'
            )
            back_fx = [f for f in f_fx if 'data-z="back"' in f]
            front_fx = [f for f in f_fx if 'data-z="back"' not in f]
            if back_fx:
                bg_parts.append(f'<g data-layer="duel_{l_tag}_weapon_fx_back" {fx_tf}>' + "".join(back_fx) + "</g>")
            if front_fx:
                fg_parts.append(f'<g data-layer="duel_{l_tag}_weapon_fx" {fx_tf}>' + "".join(front_fx) + "</g>")

        if att_man.get("shimmer_intensity", 0.0) > 0.05:
            fg_parts.append(_shoulder_manifest_shimmer_fx(att_fig, att_man, phase=u, scale=ps_duel * 1.45, seed=83))
        if def_man.get("shimmer_intensity", 0.0) > 0.05:
            fg_parts.append(_shoulder_manifest_shimmer_fx(def_fig, def_man, phase=(u + 0.12) % 1.0, scale=ps_duel * 1.45, seed=97))

        # Simultaneous lower counter-thrust / slash streaks (visually distinct below upper parry lock!)
        if parry_counter:
            fg_parts.append(
                _counter_strike_streak_fx(clash_info.get("counter_att"), facing=+1, phase=u, scale=ps_duel * 2.2, seed=149)
            )
            fg_parts.append(
                _counter_strike_streak_fx(clash_info.get("counter_def"), facing=-1, phase=(u + 0.10) % 1.0, scale=ps_duel * 2.2, seed=163)
            )

        # Crisp warm-gold/vermilion starburst + micro hit-stop shockwave at exact weapon-tip intersection
        fg_parts.append(
            _weapon_clash_spark_burst(
                clash_info["x"] + hs_info["jx"],
                clash_info["y"] + hs_info["jy"],
                phase=u,
                intensity=eff_clash_inten,
                scale=ps_duel * 2.35,
                seed=113,
                is_parry=False,
                hit_stop=hs_inten,
                clash_angle=clash_info.get("clash_angle", 0.0),
            )
        )
        if clash_info.get("parry_point") is not None:
            px_p, py_p = clash_info["parry_point"]
            fg_parts.append(
                _weapon_clash_spark_burst(
                    px_p,
                    py_p,
                    phase=(u + 0.25) % 1.0,
                    intensity=eff_clash_inten * 0.72,
                    scale=ps_duel * 1.85,
                    seed=131,
                    is_parry=True,
                    hit_stop=hs_inten * 0.75,
                    clash_angle=-clash_info.get("clash_angle", 0.0),
                )
            )

    return scene([att_fig, def_fig], bg="".join(bg_parts), w=w, h=h, fg="".join(fg_parts))


def multi_arm_duel_exchange_frame(
    attacker: Union[str, Callable[..., Any]] = "durga",
    defender: Union[str, Callable[..., Any]] = "mahisha",
    *,
    attacker_combo: str = "shield_and_counter",
    defender_combo: str = "all_weapons_barrage",
    phase: float = 0.46,
    view: str = "side",
    w: int = 1280,
    h: int = 720,
    bg: str = "#f4ead6",
    include_fx: bool = True,
    stagger: Optional[float] = None,
    uid: Optional[str] = None,
    attacker_arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    defender_arm_overrides: Optional[Dict[Union[int, str], Dict[str, Any]]] = None,
    attacker_active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
    defender_active_arms: Optional[Union[Sequence[Union[int, str]], Dict[Union[int, str], bool]]] = None,
    attacker_arm_count: Optional[int] = None,
    defender_arm_count: Optional[int] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    attacker_manifest_t: Optional[float] = None,
    defender_manifest_t: Optional[float] = None,
    attacker_retract_t: Optional[float] = None,
    defender_retract_t: Optional[float] = None,
    clash_intensity: Optional[float] = None,
    anime_fx: bool = False,
    attacker_kwargs: Optional[Dict[str, Any]] = None,
    defender_kwargs: Optional[Dict[str, Any]] = None,
) -> str:
    """Backward-compatible wrapper delegating to `multi_arm_duel_frame` (v46.0.0)."""
    return multi_arm_duel_frame(
        attacker=attacker,
        defender=defender,
        attacker_combo=attacker_combo,
        defender_combo=defender_combo,
        phase=phase,
        view=view,
        w=w,
        h=h,
        bg=bg,
        include_fx=include_fx,
        parry_counter=True,
        hit_stop=True,
        dust_plumes=True,
        stagger=stagger,
        uid=uid,
        attacker_arm_overrides=attacker_arm_overrides,
        defender_arm_overrides=defender_arm_overrides,
        attacker_active_arms=attacker_active_arms,
        defender_active_arms=defender_active_arms,
        attacker_arm_count=attacker_arm_count,
        defender_arm_count=defender_arm_count,
        manifest_t=manifest_t,
        retract_t=retract_t,
        attacker_manifest_t=attacker_manifest_t,
        defender_manifest_t=defender_manifest_t,
        attacker_retract_t=attacker_retract_t,
        defender_retract_t=defender_retract_t,
        clash_intensity=clash_intensity,
        anime_fx=anime_fx,
        attacker_kwargs=attacker_kwargs,
        defender_kwargs=defender_kwargs,
    )


__all__ = [
    "MULTI_ARM_COMBOS",
    "DUEL_MATCHUPS",
    "SELECTIVE_ARM_MOVES",
    "USAGE_NOTES",
    "classify_weapon",
    "ravana_war_arms",
    "compute_torso_recoil",
    "weapon_arm_kinematics",
    "compute_weapon_tip_world",
    "design_to_canvas",
    "apply_all_weapon_combat",
    "apply_side_combat_fan",
    "apply_dynamic_arm_manifestation",
    "compute_weapon_clash_point",
    "multi_arm_combat_frame",
    "multi_arm_duel_frame",
    "multi_arm_duel_exchange_frame",
    "selective_arm_attack",
    "multi_arm_unarmed_punch",
    "multi_arm_grasp_choke",
    "multi_arm_two_hand_bow",
    "selective_arm_frame",
    "render_selective_arm_catalog_sheet",
]
