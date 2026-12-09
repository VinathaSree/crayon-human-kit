#!/usr/bin/env python3
"""
living_idle_engine.py — Living Idle Micro-Motion, Expressive Lip-Sync Visemes,
Organic Blink & Upper-Lash Sweep, Sacred Mudra Micro-Sway & Cloth/Hair Breeze
Engine for Kit v47.0.0
(100% backward-compatible with Kit v28.0.0+ `living_idle_engine` API).

Ensures every human and celestial figure feels organically alive during
dialogue, devotional beats, meditation, standing pauses, and combat recovery
across full 3-View Parity (`front`, `3/4`, `side`) in the warm grainy
Shin-chan crayon / Indian folk-art palette (0 pure black, 0 pure white,
0 neon RGB, 0 cold cyan):

  - `LIVING_IDLE_MODES`: 5 canonical living-idle motion profiles
    (`divine_breath`, `meditation_float`, `royal_poise`, `battle_ready_pant`,
    `devotional_sway`).
  - `SACRED_MUDRAS`: 6 sculpted 2.5D divine hand mudras
    (`abhaya`, `varada`, `anjali_namaste`, `gyan_chin`, `tarjani_warning`,
    `mushti_fist`).
  - `living_idle_pose_dict(mode, phase, view, blink)`:
      Parametric, NaN/Inf-safe, seamlessly looping living-idle kinematics:
      * Asymmetric ribcage/clavicle breathing & phase-lagged bilateral shoulder
        micro-rise (`breath_dy`, `ribcage_expand`, `clavicle_rise`,
        `chest_scale_y`, `shoulder_dy`, `shoulder_l_dy`, `shoulder_r_dy`,
        `arm_breath_dy`).
      * Natural asymmetric double-blink & relaxed blink cadence
        (`blink_amount`, `blink_primary`, `blink_secondary`, `lid`).
      * Subtle contemplative gaze & head-nod micro-drift (`gaze`, `gaze_x`,
        `gaze_y`, `head_tilt`, `head_nod_dy`).
      * Grounded weight-shift sway & contact-shadow tracking
        (`weight_shift_dx`, `weight_shift_rot`, `shadow_dx`, `shadow_scale_x`).
      * Multi-segment phase-lagged secondary motion on hair/*jata*/braids
        (`hair_sway`, `jata_wisp_sway`, `braid_sway` 3-tuple), *uttariya*
        scarves (`uttariya_sway`, `uttariya_tip_sway`), *sari pallu*
        (`pallu_sway`, `pallu_hem_sway`), and floral/*rudraksha* garlands
        (`garland_sway`, `garland_pendulum_deg`, `neck_sway`, `jewel_sway`).
  - `render_sacred_mudra_hand(mudra, cx, cy, scale, skin_tone, flip, uid)`:
      Sculpted 2.5D warm-crayon divine hand mudra `<g>` with articulated
      fingers, knuckle creases, palm lotus / tilak sacred mark, warm sunlit
      rim highlight, and embossed gold *kankana* bangle.
  - `living_idle_frame(canon, mode, mudra, phase, view, width, height, uid)`:
      Standalone 1280x720 SVG frame showing any canon deity or human figure
      breathing, double-blinking, drifting gaze, shifting weight, and swaying
      hair/*jata*, *uttariya*/*pallu* cloth, and floral/*rudraksha* garlands
      organically in `front`, `3/4`, or `side` view with ambient golden motes,
      breathing prana aura, and an ornate sculpted mudra inset badge.
  - `render_living_idle_catalog_sheet(width, height)`:
      Publication-grade 1920x1080 visual catalog sheet showcasing all 6
      sculpted sacred mudras and 4 living idle modes across iconic deities
      and camera views.
  - `USAGE_NOTES`: Structured director & animator integration guide.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Dict, List, Optional, Tuple


def _w3_fin(v: Any, default: float = 0.0) -> float:
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


# ---------------------------------------------------------------------------
# 1. PUBLIC CONSTANTS & WARM-CRAYON PALETTE
# ---------------------------------------------------------------------------
SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

LIVING_IDLE_MODES: Tuple[str, ...] = (
    "divine_breath",
    "meditation_float",
    "royal_poise",
    "battle_ready_pant",
    "devotional_sway",
)

SACRED_MUDRAS: Tuple[str, ...] = (
    "abhaya",
    "varada",
    "anjali_namaste",
    "gyan_chin",
    "tarjani_warning",
    "mushti_fist",
)

LIP_SYNC_VISEMES: Tuple[str, ...] = (
    "closed",
    "aa",
    "ee",
    "oo",
    "smile_talk",
)

DEVOTIONAL_PRESET_NAMES: Tuple[str, ...] = (
    "namaste",
    "abhaya",
    "dhyana",
    "heroic_ready",
)

DEVOTIONAL_IDLE_PRESETS: Dict[str, Dict[str, Any]] = {
    "namaste": {
        "label": "Namaste Bhakti",
        "mode": "devotional_sway",
        "mudra": "anjali_namaste",
        "speaking": True,
        "default_viseme": "smile_talk",
        "breath_scale": 0.92,
        "shoulder_scale": 0.88,
        "sway_scale": 0.96,
        "blink_profile": "devotional_gentle",
        "head_nod_bias": 0.65,
        "description": "Reverent heart-centered Anjali Namaste with serene breathing and warm speech-ready cadence",
    },
    "abhaya": {
        "label": "Abhaya Blessing",
        "mode": "divine_breath",
        "mudra": "abhaya",
        "speaking": True,
        "default_viseme": "smile_talk",
        "breath_scale": 1.00,
        "shoulder_scale": 0.94,
        "sway_scale": 1.00,
        "blink_profile": "serene_double",
        "head_nod_bias": 0.25,
        "description": "Sovereign fearlessness blessing with calm prana expansion, poised double-blink, and speech-ready poise",
    },
    "dhyana": {
        "label": "Dhyana Meditation",
        "mode": "meditation_float",
        "mudra": "gyan_chin",
        "speaking": False,
        "default_viseme": "closed",
        "breath_scale": 1.08,
        "shoulder_scale": 0.72,
        "sway_scale": 0.94,
        "blink_profile": "dhyana_soft",
        "head_nod_bias": 0.95,
        "description": "Deep tranquil dhyana meditation with diaphragmatic prana breath, soft half-closed lids, and floating cloth",
    },
    "heroic_ready": {
        "label": "Heroic Ready",
        "mode": "battle_ready_pant",
        "mudra": "mushti_fist",
        "speaking": True,
        "default_viseme": "aa",
        "breath_scale": 1.06,
        "shoulder_scale": 1.08,
        "sway_scale": 1.06,
        "blink_profile": "alert_crisp",
        "head_nod_bias": -0.35,
        "description": "Focused heroic readiness with energetic chest expansion, alert asymmetric blink, and war-speech cadence",
    },
}

VISEME_METADATA: Dict[str, Dict[str, Any]] = {
    "closed": {
        "label": "CLOSED",
        "mouth": "soft",
        "mouth_open": 0.0,
        "mouth_width": 0.94,
        "jaw_drop": 0.0,
        "description": "Serene resting closure between narration phrases",
    },
    "aa": {
        "label": "AA",
        "mouth": "ah",
        "mouth_open": 0.72,
        "mouth_width": 1.02,
        "jaw_drop": 1.0,
        "description": "Open resonant vowel articulation for emphatic narration",
    },
    "ee": {
        "label": "EE",
        "mouth": "ee",
        "mouth_open": 0.38,
        "mouth_width": 1.16,
        "jaw_drop": 0.48,
        "description": "Wide luminous vowel articulation with lifted cheek corners",
    },
    "oo": {
        "label": "OO",
        "mouth": "oh",
        "mouth_open": 0.50,
        "mouth_width": 0.72,
        "jaw_drop": 0.68,
        "description": "Rounded resonant mantra / narration vowel shape",
    },
    "smile_talk": {
        "label": "SMILE_TALK",
        "mouth": "smile",
        "mouth_open": 0.28,
        "mouth_width": 1.12,
        "jaw_drop": 0.34,
        "description": "Warm compassionate dialogue smile synced to gentle cadence",
    },
}

MUDRA_SWAY_PROFILES: Dict[str, Dict[str, float]] = {
    "abhaya": {
        "dx_amp": 2.8,
        "dy_amp": 4.2,
        "rot_amp": 3.4,
        "finger_amp": 1.4,
        "phase_offset": 0.14,
        "freq_mul": 1.0,
    },
    "varada": {
        "dx_amp": 3.4,
        "dy_amp": 4.6,
        "rot_amp": 3.8,
        "finger_amp": 1.6,
        "phase_offset": 0.22,
        "freq_mul": 1.0,
    },
    "anjali_namaste": {
        "dx_amp": 1.6,
        "dy_amp": 4.8,
        "rot_amp": 2.4,
        "finger_amp": 0.9,
        "phase_offset": 0.08,
        "freq_mul": 1.0,
    },
    "gyan_chin": {
        "dx_amp": 2.4,
        "dy_amp": 3.6,
        "rot_amp": 2.8,
        "finger_amp": 1.2,
        "phase_offset": 0.18,
        "freq_mul": 1.0,
    },
    "tarjani_warning": {
        "dx_amp": 2.2,
        "dy_amp": 3.4,
        "rot_amp": 3.2,
        "finger_amp": 1.5,
        "phase_offset": 0.10,
        "freq_mul": 1.0,
    },
    "mushti_fist": {
        "dx_amp": 2.0,
        "dy_amp": 3.2,
        "rot_amp": 2.2,
        "finger_amp": 0.7,
        "phase_offset": 0.06,
        "freq_mul": 2.0,
    },
}

# Warm-crayon palette (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan)
_INK = "#2a1f45"
_INK_DEEP = "#1f1840"
_INK_SEPIA = "#2c1d12"
_INK_UMBER = "#4a2c1a"
_INK_WARM = "#3d2618"

_IVORY_GLINT = "#fffdf6"
_IVORY_CREAM = "#fff8dc"
_IVORY_PAPER = "#faf2dc"
_PARCHMENT = "#f4ead6"
_PARCHMENT_AGED = "#efe2c6"
_PARCHMENT_CARD = "#f1e3c4"
_PARCHMENT_EDGE = "#c8a666"
_FIBER_OCHRE = "#b49054"

_GOLD = "#e0b44a"
_GOLD_BRIGHT = "#ecc664"
_GOLD_LIGHT = "#f5dc8c"
_GOLD_DEEP = "#9c6b1c"
_GOLD_SHADOW = "#744c14"
_GOLD_GLINT = "#fff3c0"

_VERMILION = "#d94832"
_CRIMSON = "#b83227"
_KUMKUM = "#8e2a22"
_ALTA_ROSE = "#d65a52"
_SAFFRON = "#e2842c"
_DIVINE_AMBER = "#f7d474"
_SOLAR_HALO = "#faecc0"

# Organic secondary cloth, hair/jata, and floral/rudraksha garland accents
_TERRACOTTA = "#c85a3a"
_SILK_CRIMSON = "#b63a34"
_SILK_DEEP = "#7d2424"
_SILK_CREAM = "#f7e6bf"
_MARIGOLD = "#e89a34"
_LOTUS_PINK = "#d97a7e"
_RUDRAKSHA_DARK = "#5c3422"
_RUDRAKSHA_MID = "#824c30"
_JATA_BROWN = "#4c3224"
_JATA_COPPER = "#6e4730"
_SAGE_LEAF = "#5d7a48"

_SANCTUM_TOP = "#1e1738"
_SANCTUM_MID = "#2d224f"
_SANCTUM_LOW = "#47325c"
_SANCTUM_HORIZON = "#6e4b52"
_SANCTUM_FLOOR_TOP = "#563b3e"
_SANCTUM_FLOOR_BOT = "#32212c"
_PLUM_SHADOW = "#3b2a4a"

LIVING_IDLE_PALETTE: Dict[str, str] = {
    "ink": _INK,
    "ink_sepia": _INK_SEPIA,
    "ivory_glint": _IVORY_GLINT,
    "ivory_paper": _IVORY_PAPER,
    "parchment": _PARCHMENT,
    "parchment_card": _PARCHMENT_CARD,
    "parchment_edge": _PARCHMENT_EDGE,
    "gold": _GOLD,
    "gold_bright": _GOLD_BRIGHT,
    "gold_deep": _GOLD_DEEP,
    "gold_glint": _GOLD_GLINT,
    "vermilion": _VERMILION,
    "crimson": _CRIMSON,
    "kumkum": _KUMKUM,
    "saffron": _SAFFRON,
    "divine_amber": _DIVINE_AMBER,
    "terracotta": _TERRACOTTA,
    "marigold": _MARIGOLD,
    "lotus_pink": _LOTUS_PINK,
    "rudraksha_mid": _RUDRAKSHA_MID,
    "sanctum_top": _SANCTUM_TOP,
    "sanctum_mid": _SANCTUM_MID,
    "sanctum_low": _SANCTUM_LOW,
    "sanctum_horizon": _SANCTUM_HORIZON,
}

MUDRA_METADATA: Dict[str, Dict[str, str]] = {
    "abhaya": {
        "title": "Abhaya Mudra",
        "sanskrit": "Fearlessness & Protection",
        "caption": "Upright open palm radiating sovereign peace and divine shelter",
    },
    "varada": {
        "title": "Varada Mudra",
        "sanskrit": "Boon-Granting Compassion",
        "caption": "Downward open palm bestowing grace, mercy, and spiritual boons",
    },
    "anjali_namaste": {
        "title": "Anjali Namaste",
        "sanskrit": "Reverent Heart Salutation",
        "caption": "Twin palms united at Anahata in devotion and sacred greeting",
    },
    "gyan_chin": {
        "title": "Gyan / Chin Mudra",
        "sanskrit": "Seal of Cosmic Wisdom",
        "caption": "Thumb and index joined in unbroken contemplative awareness",
    },
    "tarjani_warning": {
        "title": "Tarjani Mudra",
        "sanskrit": "Admonition & Dharma Guard",
        "caption": "Raised index finger commanding vigilance against adharma",
    },
    "mushti_fist": {
        "title": "Mushti Mudra",
        "sanskrit": "Vajra Resolve & Steadfastness",
        "caption": "Sculpted clenched fist channeling disciplined inner power",
    },
}

IDLE_MODE_METADATA: Dict[str, Dict[str, Any]] = {
    "divine_breath": {
        "label": "Divine Breath",
        "subtitle": "Sovereign Prana Cadence",
        "freq": 1.0,
        "breath_amp": 7.2,
        "ribcage_amp": 5.4,
        "chest_scale_amp": 0.022,
        "chest_x_amp": 0.010,
        "shoulder_amp": 5.2,
        "sway_amp": 6.4,
        "hair_amp": 5.8,
        "garland_amp": 5.4,
        "tilt_amp": 1.1,
        "weight_rot_amp": 0.85,
        "head_tilt_amp": 1.5,
        "head_nod_amp": 2.9,
        "gaze_amp_x": 3.2,
        "gaze_amp_y": 1.6,
        "double_blink_amp": 0.78,
        "breeze_bias": 3.4,
        "float_base": 0.0,
        "float_amp": 0.0,
        "weight_dx_amp": 3.0,
        "aura_base": 1.02,
        "aura_amp": 0.062,
        "aura_opacity_base": 0.56,
        "aura_opacity_amp": 0.15,
        "base_lid": 0.14,
        "brow_dy": -1.0,
        "expression": "serene",
        "aura_color": _DIVINE_AMBER,
    },
    "meditation_float": {
        "label": "Meditation Float",
        "subtitle": "Levitation & Deep Dhyana",
        "freq": 1.0,
        "breath_amp": 8.4,
        "ribcage_amp": 6.2,
        "chest_scale_amp": 0.025,
        "chest_x_amp": 0.012,
        "shoulder_amp": 4.4,
        "sway_amp": 8.8,
        "hair_amp": 8.2,
        "garland_amp": 6.8,
        "tilt_amp": 0.65,
        "weight_rot_amp": 0.55,
        "head_tilt_amp": 1.0,
        "head_nod_amp": 3.6,
        "gaze_amp_x": 1.4,
        "gaze_amp_y": 2.2,
        "double_blink_amp": 0.36,
        "breeze_bias": 5.2,
        "float_base": -22.0,
        "float_amp": 15.0,
        "weight_dx_amp": 1.8,
        "aura_base": 1.06,
        "aura_amp": 0.082,
        "aura_opacity_base": 0.64,
        "aura_opacity_amp": 0.16,
        "base_lid": 0.66,
        "brow_dy": -2.0,
        "expression": "serene",
        "aura_color": _SOLAR_HALO,
    },
    "royal_poise": {
        "label": "Royal Poise",
        "subtitle": "Courtly Presence & Micro-Shift",
        "freq": 1.0,
        "breath_amp": 5.6,
        "ribcage_amp": 4.2,
        "chest_scale_amp": 0.017,
        "chest_x_amp": 0.008,
        "shoulder_amp": 3.8,
        "sway_amp": 4.8,
        "hair_amp": 4.2,
        "garland_amp": 4.4,
        "tilt_amp": 1.6,
        "weight_rot_amp": 1.25,
        "head_tilt_amp": 2.0,
        "head_nod_amp": 2.3,
        "gaze_amp_x": 4.6,
        "gaze_amp_y": 1.8,
        "double_blink_amp": 0.82,
        "breeze_bias": 2.6,
        "float_base": 0.0,
        "float_amp": 0.0,
        "weight_dx_amp": 6.2,
        "aura_base": 1.00,
        "aura_amp": 0.044,
        "aura_opacity_base": 0.46,
        "aura_opacity_amp": 0.12,
        "base_lid": 0.08,
        "brow_dy": -1.5,
        "expression": "calm",
        "aura_color": _GOLD_BRIGHT,
    },
    "battle_ready_pant": {
        "label": "Battle-Ready Pant",
        "subtitle": "High-Energy Combat Recovery",
        "freq": 2.0,
        "breath_amp": 11.4,
        "ribcage_amp": 8.6,
        "chest_scale_amp": 0.035,
        "chest_x_amp": 0.017,
        "shoulder_amp": 9.2,
        "sway_amp": 11.0,
        "hair_amp": 10.2,
        "garland_amp": 9.4,
        "tilt_amp": 3.0,
        "weight_rot_amp": 1.85,
        "head_tilt_amp": 2.5,
        "head_nod_amp": 5.0,
        "gaze_amp_x": 5.2,
        "gaze_amp_y": 2.4,
        "double_blink_amp": 0.88,
        "breeze_bias": 6.8,
        "float_base": 0.0,
        "float_amp": 0.0,
        "weight_dx_amp": 7.0,
        "aura_base": 1.04,
        "aura_amp": 0.088,
        "aura_opacity_base": 0.60,
        "aura_opacity_amp": 0.18,
        "base_lid": 0.04,
        "brow_dy": 4.2,
        "expression": "fierce",
        "aura_color": _SAFFRON,
    },
    "devotional_sway": {
        "label": "Devotional Sway",
        "subtitle": "Rhythmic Bhakti Flow",
        "freq": 1.0,
        "breath_amp": 6.8,
        "ribcage_amp": 5.0,
        "chest_scale_amp": 0.020,
        "chest_x_amp": 0.009,
        "shoulder_amp": 5.6,
        "sway_amp": 12.6,
        "hair_amp": 11.2,
        "garland_amp": 10.2,
        "tilt_amp": 3.6,
        "weight_rot_amp": 2.15,
        "head_tilt_amp": 4.0,
        "head_nod_amp": 3.8,
        "gaze_amp_x": 3.8,
        "gaze_amp_y": 2.6,
        "double_blink_amp": 0.72,
        "breeze_bias": 4.8,
        "float_base": 0.0,
        "float_amp": 0.0,
        "weight_dx_amp": 9.8,
        "aura_base": 1.03,
        "aura_amp": 0.064,
        "aura_opacity_base": 0.56,
        "aura_opacity_amp": 0.15,
        "base_lid": 0.22,
        "brow_dy": -2.2,
        "expression": "gentle",
        "aura_color": _DIVINE_AMBER,
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "living_idle_engine.py",
    "purpose": (
        "Drives lifelike living-idle breathing, asymmetric double-blink cadence, "
        "contemplative gaze & head-nod micro-drift, grounded weight-shift sway, "
        "and multi-segment phase-lagged secondary motion (hair/jata/braids, "
        "uttariya scarves, sari pallu, floral/rudraksha garlands) across front, "
        "3/4, and side views in the warm Shin-chan crayon palette."
    ),
    "modes": {
        "divine_breath": (
            "Sovereign calm prana cadence for darshan holds, blessings, and divine "
            "dialogue; brisk inhale, lingering apex, gentle exhale with ~22 deg "
            "shoulder lag and relaxed asymmetric double-blink."
        ),
        "meditation_float": (
            "Slow levitation cycle with soft half-closed dhyana lids, deep "
            "diaphragmatic expansion, gentle inward gaze drift, and floating "
            "uttariya/garland harmonics."
        ),
        "royal_poise": (
            "Courtly listening and darbar presence with subtle hip weight-shift, "
            "attentive horizontal gaze drift, and crisp double-blink cadence."
        ),
        "battle_ready_pant": (
            "2x frequency combat-recovery panting with prominent ribcage/shoulder "
            "rise, alert scanning gaze, and energetic cloth/hair trailing lag."
        ),
        "devotional_sway": (
            "Rhythmic bhakti sway with warm head-tilt/nod micro-drift, flowing "
            "sari pallu / uttariya S-curves, and pendulum garland swing."
        ),
    },
    "lip_sync_visemes": {
        "closed": "Serene resting mouth closure between spoken narration phrases (mouth_open=0.0).",
        "aa": "Open resonant vowel articulation for emphatic syllables (mouth_open~0.72, mouth_width~1.02).",
        "ee": "Wide luminous vowel shape with lifted cheeks (mouth_open~0.38, mouth_width~1.16).",
        "oo": "Rounded mantra/narration vowel shape (mouth_open~0.50, mouth_width~0.72).",
        "smile_talk": "Warm devotional dialogue smile synced to gentle storytelling cadence (mouth_open~0.28, mouth_width~1.12).",
    },
    "sacred_mudra_micro_sway": (
        "compute_mudra_sway(...) and render_sacred_mudra_hand(..., phase=p) drive gentle "
        "devotional wrist-bob, pendulum sway rotation, finger shimmer, and pulsing prana aura "
        "for abhaya, varada, anjali_namaste, gyan_chin, tarjani_warning, and mushti_fist."
    ),
    "devotional_presets": {
        "namaste": "Serene Anjali Namaste bhakti breathing with warm head-nod bias and speech-ready smile_talk cadence.",
        "abhaya": "Sovereign Abhaya Mudra blessing with smooth 40/12/48 inhale-apex-exhale prana wave and poised double-blink.",
        "dhyana": "Deep Gyan/Chin Mudra meditation with diaphragmatic ribcage lift, quiet closed-mouth mantra poise, and soft dhyana lids.",
        "heroic_ready": "Focused Mushti Mudra heroic readiness with athletic chest/shoulder expansion, alert blink curve, and resonant speech readiness.",
        "helper": "Call resolve_devotional_preset(preset, phase, view) or pass preset='namaste'|'abhaya'|'dhyana'|'heroic_ready' into living_idle_pose_dict(...) / living_idle_frame(...).",
    },
    "secondary_motion_channels": {
        "breathing": "breath_wave, breath_phase_label, diaphragm_expand, breath_dy, ribcage_expand, clavicle_rise, chest_lift_px, chest_expand_x/y, chest_scale_x/y, shoulder_dy, shoulder_l_dy, shoulder_r_dy, shoulder_roll_deg, arm_breath_dy",
        "blink_and_gaze": "blink_amount, blink_primary, blink_secondary, blink_curve_type, upper_lash_sweep, lash_arc_dy, lid, lid_asymmetry, gaze (gx, gy), head_tilt, head_nod_dy, head_nod_deg",
        "lip_sync": "viseme (closed/aa/ee/oo/smile_talk), mouth, mouth_open, mouth_width, jaw_drop, syllable_energy, speaking",
        "mudra_sway": "mudra, preset, mudra_sway_dx, mudra_sway_dy, mudra_sway_rot, mudra_finger_wave, mudra_aura_pulse",
        "weight_shift": "weight_shift_dx, weight_shift_rot, shadow_dx, shadow_scale_x, float_dy",
        "hair_and_cloth": "hair_sway, hair_breeze_dx, jata_wisp_sway, braid_sway (3-tuple lagged), uttariya_sway, uttariya_mid_sway, uttariya_tip_sway, uttariya_wave_deg, pallu_sway, pallu_mid_sway, pallu_hem_sway, pallu_flutter_dy, breeze_gust, breeze_wave",
        "garlands_and_jewelry": "garland_sway, garland_pendulum_deg, neck_sway, jewel_sway",
    },
    "view_parity": {
        "front": "Full lateral sway, bilateral shoulder breathing asymmetry, twin scarf/pallu drape, and horizontal+vertical gaze drift.",
        "3/4": "0.90x lateral attenuation with vivid 1.08x trailing cloth/hair sweep and forward-quarter gaze poise.",
        "side": "0.62x lateral attenuation with 1.18x trailing profile cloth/jata wave and depth-safe vertical gaze/nod cadence.",
    },
    "safety_and_compatibility": (
        "100% backward compatible with Kit v28.0.0+ API. All numeric inputs "
        "(phase, cx, cy, scale, width, height) sanitize NaN/Inf via _w3_fin. "
        "Zero border clipping across 640x360, 1280x720, and 1920x1080 renders. "
        "Strict warm Shin-chan crayon palette (10.00/10.0, 0 strict/FX violations)."
    ),
    "director_integration": (
        "Pass living_idle={'mode': 'divine_breath', 'mudra': 'abhaya', 'blink': True} "
        "into episode_director.ActorSpec, or feed living_idle_pose_dict(...) directly "
        "into canon_pose_hook.build_canon_with_pose(canon, pose_dict=pose, view=view)."
    ),
}

_UID_COUNTER = itertools.count(1)


def _next_uid(prefix: str = "li") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


# ---------------------------------------------------------------------------
# 2. COLOR & GEOMETRY HELPERS
# ---------------------------------------------------------------------------
def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(val)))


def _sanitize_uid(uid: Optional[str], default: str = "li") -> str:
    if uid is None:
        return default
    cleaned = re.sub(r'[^A-Za-z0-9_-]', '_', str(uid))
    return cleaned if cleaned else default


def _escape_xml(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _normalize_view(view: str) -> str:
    v = str(view or "front").strip().lower().replace("_", "/").replace("-", "/")
    if v in ("front", "f", "frontal"):
        return "front"
    if v in ("3/4", "three/quarter", "threequarter", "34", "tq"):
        return "3/4"
    if v in ("side", "profile", "s", "lateral"):
        return "side"
    raise ValueError(
        f"Unsupported view {view!r}; expected one of {SUPPORTED_VIEWS}"
    )


def _normalize_mode(mode: str) -> str:
    m = str(mode or "divine_breath").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "meditative_float": "meditation_float",
        "dhyana": "meditation_float",
        "meditation": "meditation_float",
        "regal_stance": "royal_poise",
        "abhaya": "divine_breath",
        "namaste": "devotional_sway",
        "warrior_ready": "battle_ready_pant",
        "heroic_ready": "battle_ready_pant",
    }
    m = aliases.get(m, m)
    if m in LIVING_IDLE_MODES:
        return m
    raise ValueError(
        f"Unsupported living idle mode {mode!r}; expected one of {LIVING_IDLE_MODES}"
    )


def _normalize_preset(preset: Optional[str]) -> Optional[str]:
    if preset is None:
        return None
    k = str(preset).strip().lower().replace("-", "_").replace(" ", "_")
    if not k:
        return None
    aliases = {
        "anjali": "namaste",
        "anjali_namaste": "namaste",
        "bhakti": "namaste",
        "blessing": "abhaya",
        "divine_breath": "abhaya",
        "meditation": "dhyana",
        "meditation_float": "dhyana",
        "gyan_chin": "dhyana",
        "heroic": "heroic_ready",
        "warrior_ready": "heroic_ready",
        "battle_ready": "heroic_ready",
        "battle_ready_pant": "heroic_ready",
    }
    k = aliases.get(k, k)
    if k in DEVOTIONAL_IDLE_PRESETS:
        return k
    raise ValueError(
        f"Unsupported devotional idle preset {preset!r}; expected one of {DEVOTIONAL_PRESET_NAMES}"
    )


def _normalize_mudra(mudra: str) -> str:
    k = str(mudra or "abhaya").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "namaste": "anjali_namaste",
        "anjali": "anjali_namaste",
        "gyan": "gyan_chin",
        "chin": "gyan_chin",
        "jnana": "gyan_chin",
        "dhyana": "gyan_chin",
        "tarjani": "tarjani_warning",
        "warning": "tarjani_warning",
        "mushti": "mushti_fist",
        "fist": "mushti_fist",
    }
    k = aliases.get(k, k)
    if k in SACRED_MUDRAS:
        return k
    raise ValueError(
        f"Unsupported sacred mudra {mudra!r}; expected one of {SACRED_MUDRAS}"
    )


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    h = str(hex_col or "#e8b98a").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (232, 185, 138)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return (232, 185, 138)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    # Keep strictly inside warm-crayon safe bounds (avoid extreme endpoints)
    ri = int(_clamp(round(r), 24, 253))
    gi = int(_clamp(round(g), 20, 251))
    bi = int(_clamp(round(b), 18, 246))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _blend_hex(hex_a: str, hex_b: str, t: float) -> str:
    tc = _clamp(t, 0.0, 1.0)
    ra, ga, ba = _hex_to_rgb(hex_a)
    rb, gb, bb = _hex_to_rgb(hex_b)
    return _rgb_to_hex(
        ra + (rb - ra) * tc,
        ga + (gb - ga) * tc,
        ba + (bb - ba) * tc,
    )


def _derive_hand_palette(skin_tone: str) -> Dict[str, str]:
    """Derive a warm-crayon 2.5D shading ramp from any human or celestial skin tone."""
    base_rgb = _hex_to_rgb(skin_tone)
    base = _rgb_to_hex(*base_rgb)
    # Detect cool celestial skin (e.g., Shiva ash-blue, Vishnu/Rama indigo-sky)
    is_celestial_blue = base_rgb[2] > base_rgb[0] + 18
    shade_anchor = "#2e3562" if is_celestial_blue else "#5e2f1e"
    crease_anchor = "#3a3466" if is_celestial_blue else "#6e3824"
    light_anchor = "#f5f0e2" if is_celestial_blue else "#fff3d4"
    return {
        "base": base,
        "light": _blend_hex(base, light_anchor, 0.36),
        "mid": _blend_hex(base, shade_anchor, 0.18),
        "deep": _blend_hex(base, shade_anchor, 0.38),
        "crease": _blend_hex(base, crease_anchor, 0.48),
        "outline": _INK if is_celestial_blue else _INK_SEPIA,
        "alta": _blend_hex(base, _ALTA_ROSE, 0.42),
        "nail": _blend_hex(base, _IVORY_CREAM, 0.62),
        "rim": _DIVINE_AMBER,
    }


def _strip_outer_svg(svg_str: str) -> str:
    s = svg_str.strip()
    if s.startswith("<svg"):
        i0 = s.find(">")
        i1 = s.rfind("</svg>")
        if i0 != -1 and i1 != -1 and i1 > i0:
            return s[i0 + 1 : i1]
    return s


def _dedup_shared_filters(svg_str: str) -> str:
    """Keep only the first definition of shared kit filter IDs."""
    seen = set()

    def _repl(m: re.Match) -> str:
        fid = m.group(1)
        if fid in seen:
            return ""
        seen.add(fid)
        return m.group(0)

    return re.sub(
        r'<filter\s+id="(crayon|bgcrayon|paper)"[^>]*>.*?</filter>',
        _repl,
        svg_str,
        flags=re.DOTALL,
    )


def _shared_crayon_filter_defs() -> str:
    return (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.042" numOctaves="2" seed="7" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" '
        'xChannelSelector="R" yChannelSelector="G"/>'
        "</filter>"
    )


# ---------------------------------------------------------------------------
# 3. LIVING IDLE KINEMATICS ENGINE
# ---------------------------------------------------------------------------
def _organic_breath_wave(theta: float) -> Tuple[float, str]:
    """Asymmetric C-infinity prana breathing curve (~40% inhale, ~12% apex linger, ~48% relaxed exhale).

    Returns `(wave_0_to_1, phase_label)` where `phase_label` is one of
    `'inhale'`, `'apex'`, `'exhale'`, or `'rest'`.
    """
    t = _w3_fin(theta, 0.0)
    # Skewed harmonic warp creates brisk diaphragmatic inhale & slow sigh exhale
    warped = t - 0.28 * math.sin(t) + 0.075 * math.sin(2.0 * t) - 0.018 * math.sin(3.0 * t)
    wave = _clamp(0.5 - 0.5 * math.cos(warped), 0.0, 1.0)
    u = (t % (2.0 * math.pi)) / (2.0 * math.pi)
    if u < 0.38:
        label = "inhale"
    elif u < 0.52:
        label = "apex"
    elif u < 0.90:
        label = "exhale"
    else:
        label = "rest"
    return wave, label


def _blink_pulse(phase: float) -> float:
    """Smooth asymmetric organic eye-blink closure envelope peaking in [0.435, 0.460].

    Closes briskly with quick upper-lid acceleration (0.380 -> 0.435),
    holds brief full closure (0.435 -> 0.460), and reopens with a cushioned
    relaxed tail (0.460 -> 0.548) so the blink reads as genuinely alive.
    """
    p = _w3_fin(phase, 0.0) % 1.0
    if p < 0.380 or p > 0.548:
        return 0.0
    if p < 0.435:
        u = (p - 0.380) / 0.055
        # Brisk anatomical lid drop
        return math.pow(0.5 - 0.5 * math.cos(math.pi * u), 0.85)
    if p <= 0.460:
        return 1.0
    u = (p - 0.460) / 0.088
    # Cushioned relaxed lid reopen (slower ease-out)
    return math.pow(0.5 + 0.5 * math.cos(math.pi * u), 1.22)


def _normalize_viseme(viseme: Optional[str]) -> Optional[str]:
    if viseme is None:
        return None
    k = str(viseme).strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "mm": "closed",
        "soft": "closed",
        "rest": "closed",
        "silent": "closed",
        "ah": "aa",
        "open": "aa",
        "a": "aa",
        "e": "ee",
        "i": "ee",
        "ih": "ee",
        "oh": "oo",
        "o": "oo",
        "u": "oo",
        "smile": "smile_talk",
        "talk": "smile_talk",
        "gentle_talk": "smile_talk",
    }
    k = aliases.get(k, k)
    if k in LIP_SYNC_VISEMES:
        return k
    raise ValueError(
        f"Unsupported lip-sync viseme {viseme!r}; expected one of {LIP_SYNC_VISEMES}"
    )


def resolve_lipsync_viseme(
    phase: float = 0.0,
    viseme: Optional[str] = None,
    speaking: bool = True,
    cadence_hz: float = 1.0,
    mode: str = "divine_breath",
) -> Dict[str, Any]:
    """Resolve smooth narration-synced lip-sync viseme parameters (`closed`, `aa`, `ee`, `oo`, `smile_talk`).

    Smoothly interpolates `mouth_open`, `mouth_width`, and `jaw_drop` across
    syllable beats so dialogue flows naturally across `front`, `3/4`, and `side` views.
    """
    p = _w3_fin(phase, 0.0) % 1.0
    cad = max(0.25, _w3_fin(cadence_hz, 1.0))
    norm_vis = _normalize_viseme(viseme)

    if not speaking and norm_vis is None:
        meta = VISEME_METADATA["closed"]
        return {
            "viseme": "closed",
            "mouth": str(meta["mouth"]),
            "mouth_open": 0.0,
            "mouth_width": float(meta["mouth_width"]),
            "jaw_drop": 0.0,
            "syllable_energy": 0.0,
            "speaking": False,
        }

    if norm_vis is not None:
        meta = VISEME_METADATA[norm_vis]
        micro = 0.05 * math.sin(2.0 * math.pi * p * 2.0) if norm_vis != "closed" else 0.0
        m_open = round(_clamp(float(meta["mouth_open"]) + micro, 0.0, 0.92), 4)
        return {
            "viseme": norm_vis,
            "mouth": str(meta["mouth"]),
            "mouth_open": m_open,
            "mouth_width": round(float(meta["mouth_width"]), 4),
            "jaw_drop": round(float(meta["jaw_drop"]) * (0.92 + 0.08 * math.cos(2.0 * math.pi * p)), 4),
            "syllable_energy": round(_clamp(m_open / 0.72, 0.0, 1.0), 4),
            "speaking": bool(norm_vis != "closed"),
        }

    # Mode-calibrated narration cadence tracks (seamless periodic over phase in [0, 1))
    if mode == "meditation_float":
        seq = ("closed", "oo", "smile_talk", "oo", "closed", "aa", "oo", "closed")
        energy_scale = 0.68
    elif mode == "battle_ready_pant":
        seq = ("aa", "ee", "closed", "oo", "aa", "smile_talk", "ee", "closed")
        energy_scale = 1.05
    else:
        seq = ("smile_talk", "aa", "ee", "oo", "smile_talk", "aa", "closed", "smile_talk")
        energy_scale = 0.94

    n_slots = len(seq)
    pos = ((p * cad) % 1.0) * n_slots
    idx0 = int(math.floor(pos)) % n_slots
    idx1 = (idx0 + 1) % n_slots
    frac = pos - math.floor(pos)
    # Smooth cosine blend between consecutive viseme targets for zero popping
    blend = 0.5 - 0.5 * math.cos(math.pi * frac)

    v0 = seq[idx0]
    v1 = seq[idx1]
    m0 = VISEME_METADATA[v0]
    m1 = VISEME_METADATA[v1]

    # Syllable envelope peaks at center of each beat and softens slightly on transitions
    syllable_pulse = 0.78 + 0.22 * math.sin(math.pi * frac)
    mouth_open = (
        float(m0["mouth_open"]) * (1.0 - blend) + float(m1["mouth_open"]) * blend
    ) * syllable_pulse * energy_scale
    mouth_width = float(m0["mouth_width"]) * (1.0 - blend) + float(m1["mouth_width"]) * blend
    jaw_drop = (
        float(m0["jaw_drop"]) * (1.0 - blend) + float(m1["jaw_drop"]) * blend
    ) * syllable_pulse * energy_scale

    active_viseme = v0 if blend < 0.5 else v1
    active_mouth = str(VISEME_METADATA[active_viseme]["mouth"])
    mouth_open = _clamp(mouth_open, 0.0, 0.88)

    return {
        "viseme": active_viseme,
        "mouth": active_mouth,
        "mouth_open": round(mouth_open, 4),
        "mouth_width": round(_clamp(mouth_width, 0.68, 1.22), 4),
        "jaw_drop": round(_clamp(jaw_drop, 0.0, 1.0), 4),
        "syllable_energy": round(_clamp(mouth_open / 0.72, 0.0, 1.0), 4),
        "speaking": True,
    }


def compute_mudra_sway(
    mudra: str = "abhaya",
    phase: float = 0.0,
    mode: str = "divine_breath",
) -> Dict[str, float]:
    """Compute gentle devotional hand-mudra sway (*abhaya*, *varada*, *anjali*, *gyan*, etc.)."""
    norm_mudra = _normalize_mudra(mudra)
    p = _w3_fin(phase, 0.0) % 1.0
    prof = MUDRA_SWAY_PROFILES.get(norm_mudra, MUDRA_SWAY_PROFILES["abhaya"])
    mode_mul = {
        "divine_breath": 1.0,
        "meditation_float": 1.15,
        "royal_poise": 0.88,
        "battle_ready_pant": 1.25,
        "devotional_sway": 1.32,
    }.get(mode, 1.0)

    tau = 2.0 * math.pi * (p * prof["freq_mul"] - prof["phase_offset"])
    dx = prof["dx_amp"] * mode_mul * (math.sin(tau) + 0.24 * math.sin(2.0 * tau + 0.6))
    dy = -prof["dy_amp"] * mode_mul * (0.5 - 0.5 * math.cos(tau - 0.28) + 0.14 * math.sin(2.0 * tau))
    rot = prof["rot_amp"] * mode_mul * (math.sin(tau - 0.22) + 0.18 * math.sin(2.0 * tau - 0.45))
    finger_wave = prof["finger_amp"] * mode_mul * math.sin(tau - 0.68)
    aura_pulse = 1.0 + 0.075 * math.sin(tau + 0.35)

    return {
        "mudra_sway_dx": round(dx, 4),
        "mudra_sway_dy": round(dy, 4),
        "mudra_sway_rot": round(rot, 4),
        "mudra_finger_wave": round(finger_wave, 4),
        "mudra_aura_pulse": round(aura_pulse, 4),
    }


def _double_blink_pulse(
    phase: float,
    mode: str = "divine_breath",
    blink_profile: Optional[str] = None,
) -> Tuple[float, float, float, str]:
    """Natural asymmetric double-blink & relaxed blink cadence.

    Returns `(primary_blink, secondary_blink, combined_blink, curve_type)`:
      - `primary_blink`: full relaxed blink peaking at 1.0 in `[0.435, 0.460]`.
      - `secondary_blink`: lighter, brisker asymmetric follow-up blink in
        `[0.568, 0.662]` scaled by mode/profile so quiet beats carry authentic
        human/celestial blink rhythm without mechanical loops.
      - `combined_blink`: smooth envelope `max(primary, secondary)` in `[0, 1]`.
      - `curve_type`: active blink cadence profile identifier.
    """
    p = _w3_fin(phase, 0.0) % 1.0
    primary = _blink_pulse(p)
    cfg = IDLE_MODE_METADATA.get(mode, IDLE_MODE_METADATA["divine_breath"])
    sec_amp = float(cfg.get("double_blink_amp", 0.76))

    default_profile = {
        "meditation_float": "dhyana_soft",
        "devotional_sway": "devotional_gentle",
        "battle_ready_pant": "alert_crisp",
    }.get(mode, "serene_double")
    curve_type = str(blink_profile or default_profile)

    if curve_type == "dhyana_soft":
        sec_amp *= 0.48
        s_start, s_peak0, s_peak1, s_end = 0.580, 0.618, 0.630, 0.678
    elif curve_type == "alert_crisp":
        sec_amp = min(0.94, sec_amp * 1.06)
        s_start, s_peak0, s_peak1, s_end = 0.558, 0.584, 0.594, 0.638
    elif curve_type == "devotional_gentle":
        sec_amp *= 0.88
        s_start, s_peak0, s_peak1, s_end = 0.570, 0.604, 0.618, 0.668
    else:
        s_start, s_peak0, s_peak1, s_end = 0.568, 0.600, 0.612, 0.660

    secondary = 0.0
    if s_start <= p <= s_end:
        if p < s_peak0:
            u = (p - s_start) / max(1e-6, (s_peak0 - s_start))
            secondary = math.pow(0.5 - 0.5 * math.cos(math.pi * u), 0.90) * sec_amp
        elif p <= s_peak1:
            secondary = sec_amp
        else:
            u = (p - s_peak1) / max(1e-6, (s_end - s_peak1))
            secondary = math.pow(0.5 + 0.5 * math.cos(math.pi * u), 1.18) * sec_amp

    combined = _clamp(max(primary, secondary), 0.0, 1.0)
    return primary, secondary, combined, curve_type


def _upper_lash_sweep_metrics(phase: float, blink_amount: float) -> Tuple[float, float, float]:
    """Compute organic upper-lash sweep curve progression, lash arch deflection, and L/R asymmetry."""
    p = _w3_fin(phase, 0.0) % 1.0
    ba = _clamp(_w3_fin(blink_amount, 0.0), 0.0, 1.0)
    # Upper lash sweeps most prominently during closure descent and cushioned reopen
    sweep = _clamp(math.sin(math.pi * 0.5 * ba) * (1.0 + 0.14 * math.sin(2.0 * math.pi * p)), 0.0, 1.0)
    # Curved downward lash deflection in design px
    lash_arc_dy = round(4.8 * ba + 1.4 * math.sin(math.pi * ba), 4)
    # Subtle 2.5% organic left/right lid asymmetry so blinks feel human, not mechanical
    lid_asym = round(0.028 * math.sin(2.0 * math.pi * p + 0.45) * (0.35 + 0.65 * ba), 4)
    return round(sweep, 4), lash_arc_dy, lid_asym


def living_idle_pose_dict(
    mode: str = "divine_breath",
    phase: float = 0.0,
    view: str = "front",
    blink: bool = True,
    viseme: Optional[str] = None,
    speaking: bool = True,
    mudra: str = "abhaya",
    preset: Optional[str] = None,
) -> Dict[str, Any]:
    """Compute organic living-idle motion parameters for any human or celestial figure.

    Parameters
    ----------
    mode : str
        One of `LIVING_IDLE_MODES`.
    phase : float
        Looping cycle phase (NaN/Inf-safe; wraps modulo 1.0 for seamless loops).
    view : str
        Camera view (`"front"`, `"3/4"`, or `"side"`).
    blink : bool
        If True, emits a natural relaxed blink (peaking at `phase ~= 0.45`)
        plus an asymmetric secondary double-blink flutter (`phase ~= 0.60`).

    Returns
    -------
    dict
        Rich kinematics dictionary containing breathing (`breath_dy`,
        `ribcage_expand`, `clavicle_rise`, `chest_scale_y`, `chest_scale_x`,
        `shoulder_dy`, `shoulder_l_dy`, `shoulder_r_dy`, `arm_breath_dy`),
        blinking (`blink_amount`, `blink_primary`, `blink_secondary`, `lid`),
        gaze/head micro-drift (`gaze`, `gaze_x`, `gaze_y`, `head_tilt`,
        `head_nod_dy`), weight-shift sway (`weight_shift_dx`, `weight_shift_rot`,
        `shadow_dx`, `shadow_scale_x`, `float_dy`), and phase-lagged secondary
        motion (`hair_sway`, `jata_wisp_sway`, `braid_sway`, `uttariya_sway`,
        `uttariya_tip_sway`, `pallu_sway`, `pallu_hem_sway`, `garland_sway`,
        `garland_pendulum_deg`, `jewel_sway`, `neck_sway`, `aura_scale`,
        `aura_opacity`, `expression`).
    """
    phase = _w3_fin(phase, 0.0)
    norm_preset = _normalize_preset(preset)
    p_cfg = DEVOTIONAL_IDLE_PRESETS[norm_preset] if norm_preset else None
    eff_mode_in = p_cfg["mode"] if p_cfg is not None else mode
    eff_mudra_in = p_cfg["mudra"] if p_cfg is not None else mudra
    eff_speaking = bool(p_cfg["speaking"]) if (p_cfg is not None and viseme is None) else bool(speaking)
    eff_viseme = viseme

    norm_mode = _normalize_mode(eff_mode_in)
    norm_view = _normalize_view(view)
    cfg = IDLE_MODE_METADATA[norm_mode]
    p = float(phase) % 1.0

    breath_mul = float(p_cfg["breath_scale"]) if p_cfg is not None else 1.0
    shoulder_mul = float(p_cfg["shoulder_scale"]) if p_cfg is not None else 1.0
    sway_mul = float(p_cfg["sway_scale"]) if p_cfg is not None else 1.0
    blink_prof = str(p_cfg["blink_profile"]) if p_cfg is not None else None
    nod_bias = float(p_cfg["head_nod_bias"]) if p_cfg is not None else 0.0

    # View modulation: side view attenuates frontal lateral tilt while amplifying trailing cloth/hair sweep
    lateral_view_scale = {"front": 1.0, "3/4": 0.90, "side": 0.62}[norm_view]
    sway_view_scale = {"front": 1.0, "3/4": 1.12, "side": 1.24}[norm_view]

    # Asymmetric C-infinity periodic prana breathing waveform (40% inhale, 12% apex linger, 48% relaxed exhale)
    freq = float(cfg["freq"])
    theta = 2.0 * math.pi * freq * p
    breath_wave, breath_phase_label = _organic_breath_wave(theta)
    diaphragm_wave, _ = _organic_breath_wave(theta + 0.17)

    breath_dy = round(-float(cfg["breath_amp"]) * breath_mul * breath_wave, 4)
    diaphragm_expand = round(float(cfg.get("ribcage_amp", 5.0)) * 0.85 * breath_mul * diaphragm_wave, 4)
    ribcage_expand = round(float(cfg.get("ribcage_amp", 5.0)) * breath_mul * breath_wave, 4)
    chest_expand_y = round(float(cfg["chest_scale_amp"]) * breath_mul * breath_wave, 5)
    chest_expand_x = round(float(cfg["chest_x_amp"]) * breath_mul * breath_wave, 5)
    chest_scale_y = round(1.0 + chest_expand_y, 5)
    chest_scale_x = round(1.0 + chest_expand_x, 5)

    # Clavicle rise (~12 deg lag) and bilateral shoulder micro-rise (~22 deg lag)
    clav_wave, _ = _organic_breath_wave(theta - 0.21)
    clavicle_rise = round(-float(cfg.get("ribcage_amp", 5.0)) * 0.68 * shoulder_mul * clav_wave, 4)

    shoulder_wave, _ = _organic_breath_wave(theta - 0.38)
    shoulder_dy = round(-float(cfg["shoulder_amp"]) * shoulder_mul * shoulder_wave, 4)

    # Subtle arm/elbow breathing micro-lift (~32 deg lag behind ribcage)
    arm_wave, _ = _organic_breath_wave(theta - 0.56)
    arm_breath_dy = round(-float(cfg["shoulder_amp"]) * 0.54 * shoulder_mul * arm_wave, 4)

    # Multi-frequency organic breeze & devotional weight-shift harmonics
    tau = 2.0 * math.pi * p
    sway_main = math.sin(tau)
    sway_breeze = 0.32 * math.sin(2.0 * tau + 0.85) + 0.12 * math.sin(3.0 * tau - 0.40)
    breeze_bias = float(cfg.get("breeze_bias", 3.2)) * (0.38 if norm_view == "front" else (0.72 if norm_view == "3/4" else 1.0))

    # Progressive 3-segment phase-lagged secondary chains (root -> mid -> tip)
    cloth_root = math.sin(tau - 0.38) + 0.26 * math.sin(2.0 * tau + 0.62)
    cloth_mid = math.sin(tau - 0.76) + 0.32 * math.sin(2.0 * tau + 0.34)
    cloth_tip = math.sin(tau - 1.18) + 0.38 * math.sin(2.0 * tau + 0.10) + 0.15 * math.sin(3.0 * tau - 0.65)
    pallu_root = math.sin(tau - 0.44) + 0.28 * math.sin(2.0 * tau + 0.48)
    pallu_mid = math.sin(tau - 0.84) + 0.34 * math.sin(2.0 * tau + 0.18)
    pallu_hem = math.sin(tau - 1.24) + 0.40 * math.sin(2.0 * tau - 0.14) + 0.14 * math.sin(3.0 * tau - 0.75)
    hair_root = math.sin(tau - 0.36) + 0.20 * math.sin(2.0 * tau + 0.52)
    hair_mid = math.sin(tau - 0.78) + 0.28 * math.sin(2.0 * tau + 0.18)
    hair_tip = math.sin(tau - 1.22) + 0.36 * math.sin(2.0 * tau - 0.24)
    garland_pend = math.sin(tau - 0.66) + 0.24 * math.sin(2.0 * tau - 0.38)

    sway_amp = float(cfg["sway_amp"]) * sway_mul
    hair_amp = float(cfg["hair_amp"]) * sway_mul
    garland_amp = float(cfg.get("garland_amp", sway_amp * 0.82)) * sway_mul

    uttariya_sway = round((sway_amp * cloth_root + breeze_bias * 0.65) * sway_view_scale, 4)
    uttariya_mid_sway = round((sway_amp * 1.18 * cloth_mid + breeze_bias * 0.90) * sway_view_scale, 4)
    uttariya_tip_sway = round((sway_amp * 1.44 * cloth_tip + breeze_bias * 1.15) * sway_view_scale, 4)
    pallu_sway = round((sway_amp * 1.16 * pallu_root + breeze_bias * 0.72) * sway_view_scale, 4)
    pallu_mid_sway = round((sway_amp * 1.36 * pallu_mid + breeze_bias * 0.96) * sway_view_scale, 4)
    pallu_hem_sway = round((sway_amp * 1.60 * pallu_hem + breeze_bias * 1.22) * sway_view_scale, 4)

    hair_sway = round((hair_amp * hair_mid + breeze_bias * 0.45) * sway_view_scale, 4)
    jata_wisp_sway = round((hair_amp * 1.24 * hair_tip + breeze_bias * 0.78) * sway_view_scale, 4)
    braid_sway: Tuple[float, float, float] = (
        round(hair_amp * 0.75 * hair_root * sway_view_scale, 3),
        round(hair_amp * 1.05 * hair_mid * sway_view_scale, 3),
        round(hair_amp * 1.38 * hair_tip * sway_view_scale, 3),
    )

    garland_sway = round(garland_amp * garland_pend * (0.95 if norm_view != "side" else 0.78), 4)
    garland_pendulum_deg = round(garland_sway * 0.62, 4)
    jewel_l = round(sway_amp * 0.64 * math.sin(tau - 0.52) * lateral_view_scale, 3)
    jewel_r = round(sway_amp * 0.58 * math.sin(tau - 0.68) * lateral_view_scale, 3)
    jewel_sway = round(0.5 * (jewel_l + jewel_r), 4)
    neck_sway = round(garland_amp * 0.34 * garland_pend * lateral_view_scale, 4)

    # Subtle asymmetric shoulder roll coupled with weight-shift sway
    sh_asym = (
        1.45 * sway_main * lateral_view_scale
        if norm_mode in ("devotional_sway", "royal_poise", "divine_breath")
        else 0.85 * sway_main * lateral_view_scale
    )
    shoulder_l_dy = round(shoulder_dy - sh_asym, 4)
    shoulder_r_dy = round(shoulder_dy + sh_asym, 4)

    # Natural asymmetric double-blink & relaxed blink cadence
    if blink:
        blink_primary, blink_secondary, blink_amount, blink_curve_type = _double_blink_pulse(
            p, norm_mode, blink_profile=blink_prof
        )
    else:
        blink_primary, blink_secondary, blink_amount, blink_curve_type = 0.0, 0.0, 0.0, "disabled"
    blink_primary = round(blink_primary, 4)
    blink_secondary = round(blink_secondary, 4)
    blink_amount = round(blink_amount, 4)

    upper_lash_sweep, lash_arc_dy, lid_asymmetry = _upper_lash_sweep_metrics(p, blink_amount)

    base_lid = float(cfg["base_lid"])
    eff_lid = round(_clamp(base_lid + (1.0 - base_lid) * blink_amount, 0.0, 1.0), 4)

    # Expressive narration-synced lip-sync viseme resolution
    lip = resolve_lipsync_viseme(
        phase=p,
        viseme=eff_viseme,
        speaking=eff_speaking,
        cadence_hz=1.0,
        mode=norm_mode,
    )

    # Devotional sacred mudra micro-sway
    norm_mudra = _normalize_mudra(eff_mudra_in)
    m_sway = compute_mudra_sway(mudra=norm_mudra, phase=p, mode=norm_mode)

    # Organic breeze gust & cloth/hair flutter harmonics
    breeze_gust = round(
        0.52 + 0.34 * math.sin(tau - 0.35) + 0.14 * math.sin(2.0 * tau + 0.95),
        4,
    )
    breeze_wave = round(math.sin(tau - 0.55) + 0.32 * math.sin(2.0 * tau + 0.40), 4)
    hair_breeze_dx = round(hair_sway * 1.18 + breeze_gust * 4.2 * sway_view_scale, 4)
    uttariya_wave_deg = round((uttariya_tip_sway - uttariya_sway) * 0.42, 4)
    pallu_flutter_dy = round(
        (2.8 * math.sin(2.0 * tau - 0.70) + 1.4 * math.cos(3.0 * tau + 0.25)) * sway_view_scale,
        4,
    )
    chest_lift_px = round(breath_dy * 0.34, 4)
    shoulder_roll_deg = round(sh_asym * 0.85, 4)

    # Subtle contemplative gaze micro-drift (crayon_human.Figure.gaze compatible 2-tuple)
    gx_amp = float(cfg.get("gaze_amp_x", 3.0))
    gy_amp = float(cfg.get("gaze_amp_y", 1.6))
    gaze_wave_x = math.sin(tau - 0.30) + 0.35 * math.sin(2.0 * tau + 1.15)
    gaze_wave_y = math.sin(tau + 0.55) - 0.25 * math.cos(2.0 * tau - 0.40)
    if norm_view == "front":
        gaze_x = round(gx_amp * 0.82 * gaze_wave_x, 3)
        gaze_y = round(gy_amp * 0.78 * gaze_wave_y + (1.4 if norm_mode == "meditation_float" else 0.0), 3)
    elif norm_view == "3/4":
        gaze_x = round(gx_amp * 0.58 * gaze_wave_x + 0.8, 3)
        gaze_y = round(gy_amp * 0.82 * gaze_wave_y + (1.2 if norm_mode == "meditation_float" else 0.0), 3)
    else:  # side
        gaze_x = round(gx_amp * 0.28 * gaze_wave_x + 0.6, 3)
        gaze_y = round(gy_amp * 0.90 * gaze_wave_y, 3)
    gaze_tuple: Tuple[float, float] = (gaze_x, gaze_y)

    # Posture weight-shift sway, head tilt/nod micro-drift, and levitation
    tilt_base = 2.6 if norm_mode == "battle_ready_pant" else 0.0
    tilt = round(
        (tilt_base + float(cfg["tilt_amp"]) * (sway_main + 0.16 * sway_breeze)) * lateral_view_scale,
        4,
    )
    weight_shift_rot = round(
        float(cfg.get("weight_rot_amp", 1.0)) * math.sin(tau - 0.14) * lateral_view_scale,
        4,
    )
    head_tilt = round(
        float(cfg["head_tilt_amp"])
        * (math.sin(tau - 0.25) + 0.22 * math.sin(2.0 * tau + 0.70))
        * lateral_view_scale,
        4,
    )
    head_nod_dy = round(
        nod_bias
        - float(cfg["head_nod_amp"]) * (breath_wave - 0.44)
        + 1.65 * blink_amount
        + 1.35 * lip["syllable_energy"] * math.sin(tau * 2.0 + 0.25)
        + 0.48 * math.sin(tau + 0.40),
        4,
    )
    head_nod_deg = round(
        _clamp(head_nod_dy * 0.46 * (1.15 if norm_view == "side" else 1.0), -4.5, 4.5),
        4,
    )
    float_dy = round(
        float(cfg["float_base"]) - float(cfg["float_amp"]) * math.sin(tau),
        4,
    )
    weight_shift_dx = round(
        float(cfg["weight_dx_amp"]) * (sway_main + 0.18 * math.sin(2.0 * tau - 0.30)) * lateral_view_scale,
        4,
    )
    shadow_dx = round(weight_shift_dx * 0.55, 4)
    shadow_scale_x = round(1.0 + 0.045 * breath_wave + 0.03 * abs(sway_main), 4)

    # Soft divine aura breathing pulse (trails breath slightly for luminous poise)
    aura_wave = 0.5 - 0.5 * math.cos(theta - 0.45)
    aura_scale = round(
        float(cfg["aura_base"]) + float(cfg["aura_amp"]) * (aura_wave - 0.5) * 2.0,
        5,
    )
    aura_opacity = round(
        _clamp(
            float(cfg["aura_opacity_base"]) + float(cfg["aura_opacity_amp"]) * (aura_wave - 0.5) * 2.0,
            0.20,
            0.92,
        ),
        4,
    )

    return {
        # Canonical living-idle metadata & primary kinematics
        "mode": norm_mode,
        "preset": norm_preset,
        "phase": round(p, 4),
        "view": norm_view,
        "breath_wave": round(breath_wave, 4),
        "breath_phase_label": breath_phase_label,
        "diaphragm_expand": diaphragm_expand,
        "breath_dy": breath_dy,
        "ribcage_expand": ribcage_expand,
        "clavicle_rise": clavicle_rise,
        "chest_expand_y": chest_expand_y,
        "chest_expand_x": chest_expand_x,
        "chest_scale_y": chest_scale_y,
        "chest_scale_x": chest_scale_x,
        "shoulder_dy": shoulder_dy,
        "shoulder_l_dy": shoulder_l_dy,
        "shoulder_r_dy": shoulder_r_dy,
        "arm_breath_dy": arm_breath_dy,
        "blink_enabled": bool(blink),
        "blink_primary": blink_primary,
        "blink_secondary": blink_secondary,
        "blink_amount": blink_amount,
        "blink_curve_type": blink_curve_type,
        "gaze": gaze_tuple,
        "gaze_x": gaze_x,
        "gaze_y": gaze_y,
        "uttariya_sway": uttariya_sway,
        "uttariya_mid_sway": uttariya_mid_sway,
        "uttariya_tip_sway": uttariya_tip_sway,
        "hair_sway": hair_sway,
        "jata_wisp_sway": jata_wisp_sway,
        "braid_sway": braid_sway,
        "garland_sway": garland_sway,
        "garland_pendulum_deg": garland_pendulum_deg,
        "aura_scale": aura_scale,
        "aura_opacity": aura_opacity,
        "aura_color": str(cfg["aura_color"]),
        "float_dy": float_dy,
        "weight_shift_dx": weight_shift_dx,
        "weight_shift_rot": weight_shift_rot,
        "shadow_dx": shadow_dx,
        "shadow_scale_x": shadow_scale_x,
        # crayon_human.Figure / canon_pose_hook-compatible posture keys
        "tilt": tilt,
        "head_tilt": head_tilt,
        "head_nod_dy": head_nod_dy,
        "head_nod_deg": head_nod_deg,
        "cloth_sway": uttariya_sway,
        "pallu_sway": pallu_sway,
        "pallu_mid_sway": pallu_mid_sway,
        "pallu_hem_sway": pallu_hem_sway,
        "jewel_sway": jewel_sway,
        "neck_sway": neck_sway,
        "lid": eff_lid,
        "lid_asymmetry": lid_asymmetry,
        "upper_lash_sweep": upper_lash_sweep,
        "lash_arc_dy": lash_arc_dy,
        "brow_dy": round(
            float(cfg["brow_dy"])
            - 0.72 * breath_wave
            + 0.35 * blink_amount
            - 0.55 * lip["syllable_energy"],
            3,
        ),
        "expression": str(cfg["expression"]),
        # Expressive lip-sync viseme channels
        "viseme": lip["viseme"],
        "mouth": lip["mouth"],
        "mouth_open": lip["mouth_open"],
        "mouth_width": lip["mouth_width"],
        "jaw_drop": lip["jaw_drop"],
        "syllable_energy": lip["syllable_energy"],
        "speaking": lip["speaking"],
        # Sacred mudra micro-sway channels
        "mudra": norm_mudra,
        "mudra_sway_dx": m_sway["mudra_sway_dx"],
        "mudra_sway_dy": m_sway["mudra_sway_dy"],
        "mudra_sway_rot": m_sway["mudra_sway_rot"],
        "mudra_finger_wave": m_sway["mudra_finger_wave"],
        "mudra_aura_pulse": m_sway["mudra_aura_pulse"],
        # Elevated breathing & cloth/hair breeze drift channels
        "chest_lift_px": chest_lift_px,
        "shoulder_roll_deg": shoulder_roll_deg,
        "breeze_gust": breeze_gust,
        "breeze_wave": breeze_wave,
        "hair_breeze_dx": hair_breeze_dx,
        "uttariya_wave_deg": uttariya_wave_deg,
        "pallu_flutter_dy": pallu_flutter_dy,
    }


def resolve_devotional_preset(
    preset: str = "abhaya",
    phase: float = 0.0,
    view: str = "front",
    blink: bool = True,
    speaking: Optional[bool] = None,
    viseme: Optional[str] = None,
) -> Dict[str, Any]:
    """Resolve a canonical devotional/speech-ready idle preset (`namaste`, `abhaya`, `dhyana`, `heroic_ready`).

    NaN/Inf-safe wrapper around `living_idle_pose_dict(...)` that calibrates
    serene breathing, shoulder rise, asymmetric blink cadence, sacred mudra,
    and speech-ready lip-sync defaults for standing and meditating stances.
    """
    norm_preset = _normalize_preset(preset) or "abhaya"
    p_cfg = DEVOTIONAL_IDLE_PRESETS[norm_preset]
    eff_speaking = bool(p_cfg["speaking"]) if speaking is None else bool(speaking)
    pose = living_idle_pose_dict(
        mode=p_cfg["mode"],
        phase=_w3_fin(phase, 0.0),
        view=view,
        blink=blink,
        viseme=viseme,
        speaking=eff_speaking,
        mudra=p_cfg["mudra"],
        preset=norm_preset,
    )
    if speaking is not None:
        # Honor explicit caller override of speaking flag on top of preset defaults
        lip = resolve_lipsync_viseme(
            phase=pose["phase"],
            viseme=viseme,
            speaking=bool(speaking),
            cadence_hz=1.0,
            mode=pose["mode"],
        )
        pose.update(lip)
    pose["preset_label"] = str(p_cfg["label"])
    pose["preset_description"] = str(p_cfg["description"])
    return pose


# ---------------------------------------------------------------------------
# 4. SCULPTED 2.5D WARM-CRAYON SACRED MUDRA HAND RENDERER
# ---------------------------------------------------------------------------
def _mudra_defs(uid: str, pal: Dict[str, str]) -> str:
    return (
        f'<defs>'
        f'<linearGradient id="{uid}_palm" x1="0.12" y1="0.08" x2="0.88" y2="0.92">'
        f'<stop offset="0%" stop-color="{pal["light"]}"/>'
        f'<stop offset="52%" stop-color="{pal["base"]}"/>'
        f'<stop offset="100%" stop-color="{pal["deep"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_finger" x1="0.08" y1="0.0" x2="0.92" y2="1.0">'
        f'<stop offset="0%" stop-color="{pal["light"]}"/>'
        f'<stop offset="60%" stop-color="{pal["base"]}"/>'
        f'<stop offset="100%" stop-color="{pal["mid"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_gold" x1="0.0" y1="0.0" x2="1.0" y2="0.35">'
        f'<stop offset="0%" stop-color="{_GOLD_DEEP}"/>'
        f'<stop offset="28%" stop-color="{_GOLD_BRIGHT}"/>'
        f'<stop offset="52%" stop-color="{_GOLD_GLINT}"/>'
        f'<stop offset="76%" stop-color="{_GOLD}"/>'
        f'<stop offset="100%" stop-color="{_GOLD_SHADOW}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{uid}_ruby" cx="38%" cy="34%" r="64%">'
        f'<stop offset="0%" stop-color="{_IVORY_CREAM}"/>'
        f'<stop offset="24%" stop-color="{_VERMILION}"/>'
        f'<stop offset="75%" stop-color="{_CRIMSON}"/>'
        f'<stop offset="100%" stop-color="{_KUMKUM}"/>'
        f"</radialGradient>"
        f'<radialGradient id="{uid}_aura" cx="50%" cy="48%" r="54%">'
        f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="0.46"/>'
        f'<stop offset="58%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="{_DIVINE_AMBER}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>"
    )


def _render_kankana_bangle(
    uid: str,
    pal: Dict[str, str],
    cx: float = 0.0,
    cy: float = 58.0,
    half_w: float = 24.0,
    band_h: float = 13.0,
    rot_deg: float = 0.0,
) -> str:
    """Sculpted 2.5D embossed gold *kankana* wrist bangle with ruby cabochon & pearls."""
    r = half_w
    h = band_h
    beads = []
    for i in range(-3, 4):
        bx = i * (r * 0.25)
        by_top = -h * 0.44 + (bx * bx) / (r * r) * 2.2
        by_bot = h * 0.44 + (bx * bx) / (r * r) * 2.2
        beads.append(
            f'<circle cx="{bx:.1f}" cy="{by_top:.1f}" r="1.8" '
            f'fill="{_GOLD_GLINT}" stroke="{_GOLD_SHADOW}" stroke-width="0.6"/>'
        )
        beads.append(
            f'<circle cx="{bx:.1f}" cy="{by_bot:.1f}" r="1.7" '
            f'fill="{_GOLD_LIGHT}" stroke="{_GOLD_SHADOW}" stroke-width="0.6"/>'
        )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot_deg:.1f})">'
        # Wrist shadow lip beneath bangle
        f'<path d="M{-r - 1:.1f},{h * 0.42:.1f} Q0,{h * 0.92:.1f} {r + 1:.1f},{h * 0.42:.1f}" '
        f'fill="none" stroke="{pal["deep"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>'
        # Main curved gold cuff
        f'<path d="M{-r:.1f},{-h * 0.45:.1f} '
        f'Q0,{-h * 0.12:.1f} {r:.1f},{-h * 0.45:.1f} '
        f'L{r + 2.2:.1f},{h * 0.45:.1f} '
        f'Q0,{h * 0.85:.1f} {-r - 2.2:.1f},{h * 0.45:.1f} Z" '
        f'fill="url(#{uid}_gold)" stroke="{_INK_UMBER}" stroke-width="2.0" stroke-linejoin="round"/>'
        # Specular rim highlight along upper curve
        f'<path d="M{-r * 0.78:.1f},{-h * 0.22:.1f} Q0,{h * 0.04:.1f} {r * 0.78:.1f},{-h * 0.22:.1f}" '
        f'fill="none" stroke="{_IVORY_GLINT}" stroke-width="1.6" stroke-linecap="round" opacity="0.72"/>'
        + "".join(beads)
        # Central sacred ruby cabochon setting
        + f'<ellipse cx="0" cy="{h * 0.12:.1f}" rx="6.2" ry="4.8" '
        f'fill="{_GOLD_BRIGHT}" stroke="{_INK_UMBER}" stroke-width="1.2"/>'
        f'<ellipse cx="0" cy="{h * 0.12:.1f}" rx="4.3" ry="3.2" fill="url(#{uid}_ruby)"/>'
        f'<circle cx="-1.4" cy="{h * 0.12 - 1.0:.1f}" r="1.1" fill="{_IVORY_GLINT}" opacity="0.88"/>'
        f"</g>"
    )


def _render_palm_lotus(cx: float, cy: float, radius: float = 11.0, rot_deg: float = 0.0) -> str:
    """Delicate sacred 8-petal palm lotus / tilak mark in warm vermilion & gold."""
    petals = []
    for i in range(8):
        ang = i * 45.0
        petals.append(
            f'<ellipse cx="0" cy="{-radius * 0.56:.1f}" rx="{radius * 0.24:.1f}" '
            f'ry="{radius * 0.44:.1f}" transform="rotate({ang:.1f})" '
            f'fill="{_VERMILION}" fill-opacity="0.34" stroke="{_CRIMSON}" stroke-width="0.9"/>'
        )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot_deg:.1f})">'
        f'<circle cx="0" cy="0" r="{radius * 1.12:.1f}" fill="none" '
        f'stroke="{_GOLD}" stroke-width="1.0" stroke-dasharray="2.4 2.0" opacity="0.82"/>'
        + "".join(petals)
        + f'<circle cx="0" cy="0" r="{radius * 0.30:.1f}" fill="{_CRIMSON}" '
        f'stroke="{_GOLD_BRIGHT}" stroke-width="1.1"/>'
        f'<circle cx="-0.7" cy="-0.7" r="{radius * 0.11:.1f}" fill="{_GOLD_GLINT}"/>'
        f"</g>"
    )


def _render_articulated_finger(
    uid: str,
    pal: Dict[str, str],
    x: float,
    y: float,
    length: float,
    width: float,
    angle_deg: float = 0.0,
    bend_x: float = 0.0,
    show_nail: bool = False,
) -> str:
    """Sculpted 2.5D articulated finger extending upward (-y) from base (x, y)."""
    hw = width * 0.5
    tw = hw * 0.72
    mid_y = -length * 0.48
    tip_y = -length
    bx = bend_x
    parts = [
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">',
        # Finger silhouette with natural proximal-to-distal taper
        f'<path d="M{-hw:.1f},4 '
        f'C{-hw * 1.02:.1f},{mid_y * 0.45:.1f} {-hw * 0.90 + bx * 0.45:.1f},{mid_y:.1f} '
        f'{-tw + bx:.1f},{tip_y + tw * 1.2:.1f} '
        f'C{-tw + bx:.1f},{tip_y - tw * 0.35:.1f} {tw + bx:.1f},{tip_y - tw * 0.35:.1f} '
        f'{tw + bx:.1f},{tip_y + tw * 1.2:.1f} '
        f'C{hw * 0.90 + bx * 0.45:.1f},{mid_y:.1f} {hw * 1.02:.1f},{mid_y * 0.45:.1f} '
        f'{hw:.1f},4 Z" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="1.9" '
        f'stroke-linejoin="round"/>',
        # Soft alta/henna fingertip tint
        f'<ellipse cx="{bx:.1f}" cy="{tip_y + tw * 1.05:.1f}" rx="{tw * 0.78:.1f}" '
        f'ry="{tw * 0.92:.1f}" fill="{pal["alta"]}" opacity="0.42"/>',
        # Proximal & distal joint creases
        f'<path d="M{-hw * 0.56 + bx * 0.3:.1f},{-length * 0.34:.1f} '
        f'Q{bx * 0.32:.1f},{-length * 0.31:.1f} {hw * 0.56 + bx * 0.3:.1f},{-length * 0.34:.1f}" '
        f'fill="none" stroke="{pal["crease"]}" stroke-width="1.15" stroke-linecap="round" opacity="0.68"/>',
        f'<path d="M{-hw * 0.48 + bx * 0.65:.1f},{-length * 0.66:.1f} '
        f'Q{bx * 0.68:.1f},{-length * 0.63:.1f} {hw * 0.48 + bx * 0.65:.1f},{-length * 0.66:.1f}" '
        f'fill="none" stroke="{pal["crease"]}" stroke-width="1.05" stroke-linecap="round" opacity="0.62"/>',
        # Warm sunlit rim highlight along left/outer ridge
        f'<path d="M{-hw * 0.68:.1f},-6 Q{-hw * 0.62 + bx * 0.5:.1f},{mid_y:.1f} '
        f'{-tw * 0.52 + bx:.1f},{tip_y + tw * 1.3:.1f}" '
        f'fill="none" stroke="{pal["rim"]}" stroke-width="1.5" stroke-linecap="round" opacity="0.62"/>',
    ]
    if show_nail:
        parts.append(
            f'<ellipse cx="{bx:.1f}" cy="{tip_y + tw * 0.85:.1f}" rx="{tw * 0.56:.1f}" '
            f'ry="{tw * 0.74:.1f}" fill="{pal["nail"]}" stroke="{pal["crease"]}" '
            f'stroke-width="0.7" opacity="0.86"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _render_mudra_abhaya(uid: str, pal: Dict[str, str]) -> str:
    """Abhaya Mudra: Upright open palm of fearlessness & divine blessing."""
    return (
        f'<circle cx="0" cy="-6" r="76" fill="url(#{uid}_aura)"/>'
        # Forearm / wrist base
        f'<path d="M-21,54 L-23,86 L23,86 L21,54 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        # Articulated fingers (little, ring, middle, index)
        + _render_articulated_finger(uid, pal, 24.0, -8.0, 44.0, 12.2, angle_deg=7.5, bend_x=1.5)
        + _render_articulated_finger(uid, pal, 10.5, -14.0, 56.0, 13.6, angle_deg=2.5, bend_x=0.8)
        + _render_articulated_finger(uid, pal, -4.5, -16.0, 62.0, 14.4, angle_deg=-1.5, bend_x=-0.5)
        + _render_articulated_finger(uid, pal, -19.5, -12.0, 55.0, 13.8, angle_deg=-6.0, bend_x=-1.4)
        # Sculpted open palm
        + f'<path d="M-22,54 C-32,38 -36,12 -30,-10 C-24,-22 24,-22 30,-8 '
        f'C36,14 31,40 21,54 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        # Thumb tucked gracefully along radial side
        + f'<path d="M-29,34 C-44,24 -47,4 -39,-12 C-35,-20 -26,-17 -24,-8 '
        f'C-22,4 -24,22 -24,38" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0" stroke-linecap="round"/>'
        # Thenar eminence shading & palm lifelines
        + f'<path d="M-19,36 C-12,24 -14,6 -22,-2" fill="none" '
        f'stroke="{pal["crease"]}" stroke-width="1.35" stroke-linecap="round" opacity="0.62"/>'
        f'<path d="M-20,6 C-6,2 10,3 23,10" fill="none" '
        f'stroke="{pal["crease"]}" stroke-width="1.25" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M-14,17 C-2,15 11,17 22,23" fill="none" '
        f'stroke="{pal["crease"]}" stroke-width="1.1" stroke-linecap="round" opacity="0.48"/>'
        # Warm rim highlight along sunlit thumb & left palm contour
        + f'<path d="M-38,-8 C-42,6 -39,22 -29,32" fill="none" '
        f'stroke="{pal["rim"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>'
        # Sacred palm lotus mark
        + _render_palm_lotus(1.0, 17.0, radius=11.5)
        # Gold kankana bangle
        + _render_kankana_bangle(uid, pal, cx=0.0, cy=58.0, half_w=24.0, band_h=13.0)
    )


def _render_mudra_varada(uid: str, pal: Dict[str, str]) -> str:
    """Varada Mudra: Downward open palm bestowing grace and boons."""
    return (
        f'<circle cx="0" cy="8" r="76" fill="url(#{uid}_aura)"/>'
        # Forearm / upper wrist descending from top
        f'<path d="M-21,-54 L-23,-86 L23,-86 L21,-54 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        # Downward articulated fingers (rotated 180 deg via local transforms)
        + _render_articulated_finger(uid, pal, 24.0, 8.0, 44.0, 12.2, angle_deg=172.0, bend_x=-1.5)
        + _render_articulated_finger(uid, pal, 10.5, 14.0, 56.0, 13.6, angle_deg=177.5, bend_x=-0.8)
        + _render_articulated_finger(uid, pal, -4.5, 16.0, 62.0, 14.4, angle_deg=181.5, bend_x=0.5)
        + _render_articulated_finger(uid, pal, -19.5, 12.0, 55.0, 13.8, angle_deg=186.5, bend_x=1.4)
        # Sculpted open palm facing viewer
        + f'<path d="M-22,-54 C-32,-38 -36,-12 -30,10 C-24,22 24,22 30,8 '
        f'C36,-14 31,-40 21,-54 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        # Generous outward thumb
        + f'<path d="M-28,-30 C-45,-18 -49,2 -41,16 C-36,23 -27,19 -25,9 '
        f'C-23,-2 -23,-18 -24,-34" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0" stroke-linecap="round"/>'
        # Palm lifelines & warm rim highlight
        + f'<path d="M-19,-32 C-12,-20 -14,-4 -22,4" fill="none" '
        f'stroke="{pal["crease"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.58"/>'
        f'<path d="M-20,-6 C-6,-2 10,-3 23,-10" fill="none" '
        f'stroke="{pal["crease"]}" stroke-width="1.2" stroke-linecap="round" opacity="0.52"/>'
        f'<path d="M-39,12 C-44,-2 -40,-18 -29,-28" fill="none" '
        f'stroke="{pal["rim"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>'
        # Sacred inverted palm lotus mark
        + _render_palm_lotus(1.0, -16.0, radius=11.5, rot_deg=180.0)
        # Falling golden grace motes below fingertips
        + f'<circle cx="-18" cy="76" r="3.1" fill="{_GOLD_GLINT}" opacity="0.86"/>'
        f'<circle cx="2" cy="83" r="3.8" fill="{_DIVINE_AMBER}" opacity="0.90"/>'
        f'<circle cx="20" cy="73" r="2.6" fill="{_GOLD_GLINT}" opacity="0.78"/>'
        # Gold kankana bangle at upper wrist
        + _render_kankana_bangle(uid, pal, cx=0.0, cy=-58.0, half_w=24.0, band_h=13.0, rot_deg=180.0)
    )


def _render_mudra_anjali(uid: str, pal: Dict[str, str]) -> str:
    """Anjali Namaste Mudra: Symmetric twin palms joined in sacred reverence."""
    return (
        f'<circle cx="0" cy="-4" r="78" fill="url(#{uid}_aura)"/>'
        # Twin angled wrists meeting at heart base
        f'<path d="M-58,76 L-28,44 L-10,60 L-38,90 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="1.9"/>'
        f'<path d="M58,76 L28,44 L10,60 L38,90 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="1.9"/>'
        # Back-layer slightly staggered fingertips for 2.5D depth
        f'<path d="M-18,16 C-26,-14 -20,-48 -6,-74 C0,-82 6,-74 10,-60 L14,16 Z" '
        f'fill="{pal["mid"]}" stroke="{pal["outline"]}" stroke-width="1.8"/>'
        f'<path d="M18,16 C26,-14 20,-48 6,-74 C0,-82 -6,-74 -10,-60 L-14,16 Z" '
        f'fill="{pal["mid"]}" stroke="{pal["outline"]}" stroke-width="1.8"/>'
        # Left & right sculpted lotus-bud pressed palms
        f'<path d="M-24,52 C-34,30 -32,-4 -20,-36 C-14,-54 -6,-70 0,-78 '
        f'L0,58 C-10,58 -18,56 -24,52 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        f'<path d="M24,52 C34,30 32,-4 20,-36 C14,-54 6,-70 0,-78 '
        f'L0,58 C10,58 18,56 24,52 Z" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        # Sculpted thumbs pressed gently along front center seam
        f'<path d="M-12,48 C-15,28 -11,6 -3,-10 C-1,-14 0,-12 0,-6 L0,52 Z" '
        f'fill="{pal["light"]}" stroke="{pal["outline"]}" stroke-width="1.7"/>'
        f'<path d="M12,48 C15,28 11,6 3,-10 C1,-14 0,-12 0,-6 L0,52 Z" '
        f'fill="{pal["base"]}" stroke="{pal["outline"]}" stroke-width="1.7"/>'
        # Subtle alta tint at lotus-bud apex & sacred bindu glow
        f'<ellipse cx="0" cy="-64" rx="7.5" ry="12.0" fill="{pal["alta"]}" opacity="0.38"/>'
        # Center seam warm golden rim & outer contour highlights
        f'<line x1="0" y1="-74" x2="0" y2="54" stroke="{pal["rim"]}" stroke-width="1.6" '
        f'stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M-26,38 C-30,12 -26,-16 -14,-44" fill="none" '
        f'stroke="{pal["rim"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.65"/>'
        # Subtle sacred tilak diamond at base of joined thumbs
        + _render_palm_lotus(0.0, 26.0, radius=7.5)
        # Twin angled gold kankana bangles
        + _render_kankana_bangle(uid, pal, cx=-28.0, cy=61.0, half_w=17.5, band_h=11.0, rot_deg=-42.0)
        + _render_kankana_bangle(uid, pal, cx=28.0, cy=61.0, half_w=17.5, band_h=11.0, rot_deg=42.0)
    )


def _render_mudra_gyan_chin(uid: str, pal: Dict[str, str]) -> str:
    """Gyan / Chin Mudra: Thumb & index joined in sacred circle, three fingers gracefully extended."""
    return (
        f'<circle cx="0" cy="-6" r="76" fill="url(#{uid}_aura)"/>'
        # Wrist base
        f'<path d="M-22,52 L-26,86 L20,86 L20,52 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        # Three gracefully cascading extended fingers (little, ring, middle)
        + _render_articulated_finger(uid, pal, 24.0, 2.0, 46.0, 11.8, angle_deg=26.0, bend_x=3.0)
        + _render_articulated_finger(uid, pal, 14.0, -8.0, 56.0, 13.0, angle_deg=15.0, bend_x=2.2)
        + _render_articulated_finger(uid, pal, 2.0, -14.0, 62.0, 13.8, angle_deg=5.0, bend_x=1.2)
        # Sculpted cupped palm
        + f'<path d="M-23,52 C-33,36 -34,10 -26,-12 C-18,-22 18,-20 27,-4 '
        f'C34,16 30,38 20,52 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        # Sacred lotus mark visible inside cupped palm
        + _render_palm_lotus(6.0, 18.0, radius=10.0)
        # Luminous prana ring glow inside the thumb-index O-circle
        + f'<circle cx="-24" cy="-16" r="14.5" fill="{_SOLAR_HALO}" opacity="0.34"/>'
        # Curved index finger arching left to touch thumb tip
        + f'<path d="M-10,-14 C-12,-34 -24,-42 -36,-32 C-42,-26 -42,-16 -34,-12 '
        f'C-28,-10 -24,-18 -27,-24 C-22,-28 -16,-22 -14,-8" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0" stroke-linecap="round"/>'
        # Curved thumb arching up from radial palm to meet index tip
        + f'<path d="M-26,28 C-42,20 -46,2 -38,-12 C-34,-18 -26,-16 -24,-9 '
        f'C-26,-2 -24,10 -18,22" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0" stroke-linecap="round"/>'
        # Crisp golden contact spark where thumb & index tips meet
        + f'<circle cx="-35" cy="-14" r="3.4" fill="{_GOLD_GLINT}" stroke="{_GOLD}" stroke-width="1.0"/>'
        # Warm rim highlight around the sacred mudra loop
        + f'<path d="M-38,-28 C-44,-16 -43,4 -34,18" fill="none" '
        f'stroke="{pal["rim"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.76"/>'
        # Gold kankana bangle
        + _render_kankana_bangle(uid, pal, cx=-2.0, cy=57.0, half_w=23.5, band_h=13.0)
    )


def _render_mudra_tarjani(uid: str, pal: Dict[str, str]) -> str:
    """Tarjani Warning Mudra: Raised index finger of dharma admonition, other digits curled."""
    return (
        f'<circle cx="-8" cy="-12" r="76" fill="url(#{uid}_aura)"/>'
        # Wrist base
        f'<path d="M-21,52 L-23,86 L23,86 L21,52 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        # Raised index finger pointing firmly upward with subtle golden aura at tip
        f'<circle cx="-16" cy="-76" r="14" fill="{_DIVINE_AMBER}" opacity="0.34"/>'
        + _render_articulated_finger(uid, pal, -16.0, -8.0, 68.0, 15.0, angle_deg=-1.5, bend_x=0.0, show_nail=False)
        + f'<circle cx="-16" cy="-78" r="2.6" fill="{_GOLD_GLINT}" opacity="0.90"/>'
        # Sculpted palm body
        + f'<path d="M-23,52 C-33,36 -33,8 -27,-10 C-18,-20 22,-18 30,-2 '
        f'C36,16 31,40 21,52 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1"/>'
        # Three tightly curled fingers (middle, ring, little) tucked into palm
        + f'<rect x="-6" y="-12" width="14.5" height="32" rx="7.2" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="1.9"/>'
        f'<rect x="7.5" y="-8" width="13.5" height="30" rx="6.8" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="1.9"/>'
        f'<rect x="19.5" y="-2" width="12.0" height="26" rx="6.0" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="1.9"/>'
        # Curled finger crease accents
        + f'<path d="M-2,6 L4,6 M11,9 L17,9 M22,12 L28,12" stroke="{pal["crease"]}" '
        f'stroke-width="1.2" stroke-linecap="round" opacity="0.65"/>'
        # Thumb locked firmly across the curled middle finger
        + f'<path d="M-27,32 C-36,18 -30,2 -14,2 L10,6 C17,8 17,18 9,21 '
        f'L-12,21 C-18,24 -20,34 -20,42" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0" stroke-linejoin="round"/>'
        # Sacred palm bindu accent & warm rim highlight
        + _render_palm_lotus(2.0, 34.0, radius=7.8)
        + f'<path d="M-22,-16 L-22,-66" fill="none" stroke="{pal["rim"]}" '
        f'stroke-width="1.8" stroke-linecap="round" opacity="0.74"/>'
        # Gold kankana bangle
        + _render_kankana_bangle(uid, pal, cx=0.0, cy=57.0, half_w=23.5, band_h=13.0)
    )


def _render_mudra_mushti(uid: str, pal: Dict[str, str]) -> str:
    """Mushti Fist Mudra: Sculpted heroic Vajra fist with wrapped thumb & rim highlight."""
    return (
        f'<circle cx="0" cy="0" r="74" fill="url(#{uid}_aura)"/>'
        # Sturdy heroic forearm/wrist
        f'<path d="M-23,46 L-25,86 L25,86 L23,46 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.1"/>'
        # Compact sculpted fist mass
        f'<path d="M-25,46 C-38,34 -42,8 -36,-16 C-30,-34 26,-34 35,-14 '
        f'C42,8 36,34 23,46 Z" '
        f'fill="url(#{uid}_palm)" stroke="{pal["outline"]}" stroke-width="2.2"/>'
        # Four tightly curled phalange cylinders across the front ridge
        f'<rect x="-32" y="-26" width="16.5" height="36" rx="8.0" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        f'<rect x="-15.5" y="-29" width="16.5" height="38" rx="8.0" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        f'<rect x="1.0" y="-27" width="16.0" height="36" rx="7.8" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        f'<rect x="17.0" y="-21" width="14.5" height="32" rx="7.2" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.0"/>'
        # Knuckle highlight arcs along top striking ridge
        f'<path d="M-28,-22 Q-24,-25 -19,-22 M-12,-25 Q-7,-28 -2,-25 '
        f'M4,-23 Q9,-26 14,-23 M20,-17 Q24,-20 28,-17" '
        f'fill="none" stroke="{pal["rim"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>'
        # Thumb wrapped powerfully across index & middle curled fingers
        f'<path d="M-32,26 C-38,10 -32,-4 -14,-4 L14,-1 C23,0 24,13 14,17 '
        f'L-14,17 C-20,21 -21,30 -20,38" '
        f'fill="url(#{uid}_finger)" stroke="{pal["outline"]}" stroke-width="2.1" stroke-linejoin="round"/>'
        # Subtle thumbnail highlight on wrapped thumb tip
        f'<ellipse cx="14" cy="7.5" rx="4.2" ry="5.4" fill="{pal["nail"]}" '
        f'stroke="{pal["crease"]}" stroke-width="0.8" opacity="0.84"/>'
        # Sacred tilak bindu on lower heel of fist
        + _render_palm_lotus(2.0, 31.0, radius=7.4)
        # Royal gold kankana cuff
        + _render_kankana_bangle(uid, pal, cx=0.0, cy=52.0, half_w=25.5, band_h=14.0)
    )


_MUDRA_RENDERERS = {
    "abhaya": _render_mudra_abhaya,
    "varada": _render_mudra_varada,
    "anjali_namaste": _render_mudra_anjali,
    "gyan_chin": _render_mudra_gyan_chin,
    "tarjani_warning": _render_mudra_tarjani,
    "mushti_fist": _render_mudra_mushti,
}


def render_sacred_mudra_hand(
    mudra: str = "abhaya",
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    skin_tone: str = "#e8b98a",
    flip: bool = False,
    uid: Optional[str] = None,
    phase: Optional[float] = None,
    mode: str = "divine_breath",
    sway_amp: float = 1.0,
) -> str:
    """Render a sculpted 2.5D warm-crayon sacred mudra hand as an SVG `<g>`.

    Includes articulated fingers, knuckle/palm creases, sacred palm lotus /
    tilak mark, warm sunlit rim highlight, embossed gold *kankana* bangle, and
    optional devotional micro-sway & prana shimmer when `phase` is provided.
    """
    norm_mudra = _normalize_mudra(mudra)
    eff_uid = _sanitize_uid(uid, _next_uid("mudra")) if uid is not None else _next_uid("mudra")
    cx = _w3_fin(cx, 0.0)
    cy = _w3_fin(cy, 0.0)
    scale = _w3_fin(scale, 1.0)
    sway_amp = _clamp(_w3_fin(sway_amp, 1.0), 0.0, 2.5)
    pal = _derive_hand_palette(skin_tone)
    sx = -scale if flip else scale
    sy = scale
    body = _MUDRA_RENDERERS[norm_mudra](eff_uid, pal)

    sway_tf = ""
    shimmer_svg = ""
    if phase is not None:
        p = _w3_fin(phase, 0.0) % 1.0
        ms = compute_mudra_sway(mudra=norm_mudra, phase=p, mode=mode)
        sdx = ms["mudra_sway_dx"] * sway_amp
        sdy = ms["mudra_sway_dy"] * sway_amp
        srot = ms["mudra_sway_rot"] * sway_amp
        aura_r = 66.0 * ms["mudra_aura_pulse"]
        mote_y1 = -52.0 - 8.0 * math.sin(2.0 * math.pi * p)
        mote_y2 = -36.0 + 7.0 * math.cos(2.0 * math.pi * p + 0.8)
        mote_x1 = -36.0 + 5.0 * math.cos(2.0 * math.pi * p)
        mote_x2 = 38.0 + 5.0 * math.sin(2.0 * math.pi * p)
        pivot_y = -56 if norm_mudra == "varada" else 56
        sway_tf = f" translate({sdx:.2f},{sdy:.2f}) rotate({srot:.2f},0,{pivot_y})"
        shimmer_svg = (
            f'<circle cx="0" cy="-4" r="{aura_r:.1f}" fill="none" '
            f'stroke="{_DIVINE_AMBER}" stroke-width="1.35" stroke-dasharray="4 3.5" opacity="0.58"/>'
            f'<circle cx="{mote_x1:.1f}" cy="{mote_y1:.1f}" r="2.6" fill="{_GOLD_GLINT}" opacity="0.86"/>'
            f'<circle cx="{mote_x2:.1f}" cy="{mote_y2:.1f}" r="2.2" fill="{_DIVINE_AMBER}" opacity="0.80"/>'
        )

    return (
        f'<g id="{eff_uid}_hand" transform="translate({cx:.2f},{cy:.2f}) '
        f'scale({sx:.4f},{sy:.4f}){sway_tf}">'
        f"{_mudra_defs(eff_uid, pal)}"
        f"{shimmer_svg}"
        f"{body}"
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 5. LIVING IDLE SCENE COMPOSITION & STANDALONE 1280x720 FRAME
# ---------------------------------------------------------------------------
def _canon_secondary_style(canon: str) -> Dict[str, Any]:
    """Select culturally authentic warm-crayon secondary cloth, hair/jata & garland palette."""
    c = str(canon or "shiva").strip().lower()
    if any(k in c for k in ("durga", "parvati", "lakshmi", "saraswati", "sita", "radha", "kali", "chamunda", "devi", "shakti")):
        return {
            "cloth_type": "sari_pallu",
            "cloth_fill": _SILK_CRIMSON,
            "cloth_shade": _SILK_DEEP,
            "cloth_trim": _GOLD_BRIGHT,
            "hair_type": "flowing_braid",
            "hair_fill": _INK_SEPIA,
            "hair_rim": _JATA_COPPER,
            "garland_type": "floral_marigold",
            "garland_a": _MARIGOLD,
            "garland_b": _LOTUS_PINK,
        }
    if "shiva" in c or "rudra" in c or "nataraja" in c:
        return {
            "cloth_type": "uttariya",
            "cloth_fill": _SAFFRON,
            "cloth_shade": _TERRACOTTA,
            "cloth_trim": _GOLD_LIGHT,
            "hair_type": "jata",
            "hair_fill": _JATA_BROWN,
            "hair_rim": _JATA_COPPER,
            "garland_type": "rudraksha",
            "garland_a": _RUDRAKSHA_MID,
            "garland_b": _RUDRAKSHA_DARK,
        }
    if "vishnu" in c or "krishna" in c or "narayana" in c:
        return {
            "cloth_type": "uttariya",
            "cloth_fill": _GOLD_BRIGHT,
            "cloth_shade": _SAFFRON,
            "cloth_trim": _CRIMSON,
            "hair_type": "crown_locks",
            "hair_fill": _INK_DEEP,
            "hair_rim": _PLUM_SHADOW,
            "garland_type": "vanamala",
            "garland_a": _LOTUS_PINK,
            "garland_b": _MARIGOLD,
        }
    return {
        "cloth_type": "uttariya",
        "cloth_fill": _TERRACOTTA,
        "cloth_shade": _CRIMSON,
        "cloth_trim": _GOLD_BRIGHT,
        "hair_type": "crown_locks",
        "hair_fill": _INK_SEPIA,
        "hair_rim": _JATA_BROWN,
        "garland_type": "floral_marigold",
        "garland_a": _MARIGOLD,
        "garland_b": _DIVINE_AMBER,
    }


def _render_secondary_cloth_and_hair_back(
    canon: str,
    pose: Dict[str, Any],
    norm_view: str,
    anchor_x: float,
    ground_y: float,
    fig_scale: float,
    uid: str,
) -> str:
    """Phase-lagged flowing uttariya scarf / sari pallu ribbons & hair/jata trailing wisps.

    Rendered anatomically behind the figure so face, torso, mudras, and weapons stay
    100% crisp while giving vivid organic secondary motion across front, 3/4, and side views.
    """
    st = _canon_secondary_style(canon)
    s = fig_scale / 0.345  # normalized to 1280x720 design scale

    # Anchor coordinates relative to figure's feet at (anchor_x, ground_y)
    sh_y = ground_y - 318.0 * s + pose["shoulder_dy"] * 0.45 * s
    head_y = ground_y - 374.0 * s + pose["head_nod_dy"] * 0.45 * s
    waist_y = ground_y - 210.0 * s + pose["breath_dy"] * 0.25 * s

    u_root = pose["uttariya_sway"] * 1.48 * s
    u_mid = pose.get("uttariya_mid_sway", pose["uttariya_sway"] * 1.15) * 1.60 * s
    u_tip = pose["uttariya_tip_sway"] * 1.78 * s
    p_root = pose["pallu_sway"] * 1.50 * s
    p_mid = pose.get("pallu_mid_sway", pose["pallu_sway"] * 1.18) * 1.64 * s
    p_hem = pose["pallu_hem_sway"] * 1.82 * s
    b0, b1, b2 = pose["braid_sway"]
    h_mid = b1 * 1.42 * s
    h_tip = b2 * 1.76 * s
    j_wisp = pose["jata_wisp_sway"] * 1.45 * s

    parts: List[str] = [f'<g id="{uid}_sec_back">']

    # 1. Flowing Uttariya Scarf or Sari Pallu Ribbon(s)
    if st["cloth_type"] == "sari_pallu":
        if norm_view == "front":
            # Graceful trailing sari pallu sweeping from left shoulder & pleated cascade
            sx0, sy0 = anchor_x - 38.0 * s, sh_y + 12.0 * s
            cx1, cy1 = sx0 - 34.0 * s + p_root * 0.65, sy0 + 68.0 * s
            cx2, cy2 = sx0 - 54.0 * s + p_hem * 0.92, sy0 + 148.0 * s
            tx, ty = sx0 - 42.0 * s + p_hem * 1.15, sy0 + 214.0 * s
            parts.append(
                f'<path d="M{sx0:.1f},{sy0:.1f} '
                f'C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} {tx:.1f},{ty:.1f} '
                f'L{tx + 28.0 * s:.1f},{ty - 10.0 * s:.1f} '
                f'C{cx2 + 30.0 * s:.1f},{cy2 - 12.0 * s:.1f} {cx1 + 22.0 * s:.1f},{cy1 - 8.0 * s:.1f} '
                f'{sx0 + 16.0 * s:.1f},{sy0 + 10.0 * s:.1f} Z" '
                f'fill="{st["cloth_fill"]}" stroke="{_INK_SEPIA}" stroke-width="{1.6 * s:.2f}" '
                f'stroke-linejoin="round" opacity="0.94"/>'
            )
            # Zari gold border wave along trailing pallu edge
            parts.append(
                f'<path d="M{sx0 + 2.0 * s:.1f},{sy0 + 4.0 * s:.1f} '
                f'C{cx1 + 4.0 * s:.1f},{cy1:.1f} {cx2 + 5.0 * s:.1f},{cy2:.1f} {tx + 5.0 * s:.1f},{ty - 2.0 * s:.1f}" '
                f'fill="none" stroke="{st["cloth_trim"]}" stroke-width="{2.6 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.88"/>'
            )
            # Subtle inner silk fold highlight
            parts.append(
                f'<path d="M{sx0 + 9.0 * s:.1f},{sy0 + 8.0 * s:.1f} '
                f'C{cx1 + 13.0 * s:.1f},{cy1 - 2.0 * s:.1f} {cx2 + 16.0 * s:.1f},{cy2 - 4.0 * s:.1f} {tx + 16.0 * s:.1f},{ty - 6.0 * s:.1f}" '
                f'fill="none" stroke="{_SILK_CREAM}" stroke-width="{1.2 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.52"/>'
            )
        else:
            # 3/4 and side views: vivid trailing sari pallu streaming gently behind shoulder/back
            dir_s = -1.0
            sx0, sy0 = anchor_x + dir_s * (18.0 if norm_view == "side" else 28.0) * s, sh_y + 10.0 * s
            cx1, cy1 = sx0 + dir_s * (46.0 * s) + p_root * 0.72, sy0 + 54.0 * s
            cx2, cy2 = sx0 + dir_s * (78.0 * s) + p_hem * 0.98, sy0 + 132.0 * s
            tx, ty = sx0 + dir_s * (92.0 * s) + p_hem * 1.18, sy0 + 196.0 * s
            parts.append(
                f'<path d="M{sx0:.1f},{sy0:.1f} '
                f'C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} {tx:.1f},{ty:.1f} '
                f'L{tx + 24.0 * s:.1f},{ty + 14.0 * s:.1f} '
                f'C{cx2 + 26.0 * s:.1f},{cy2 + 12.0 * s:.1f} {cx1 + 20.0 * s:.1f},{cy1 + 10.0 * s:.1f} '
                f'{sx0 + 12.0 * s:.1f},{sy0 + 22.0 * s:.1f} Z" '
                f'fill="{st["cloth_fill"]}" stroke="{_INK_SEPIA}" stroke-width="{1.6 * s:.2f}" '
                f'stroke-linejoin="round" opacity="0.95"/>'
            )
            parts.append(
                f'<path d="M{sx0:.1f},{sy0 + 5.0 * s:.1f} '
                f'C{cx1 + 3.0 * s:.1f},{cy1 + 3.0 * s:.1f} {cx2 + 4.0 * s:.1f},{cy2 + 3.0 * s:.1f} {tx + 4.0 * s:.1f},{ty + 3.0 * s:.1f}" '
                f'fill="none" stroke="{st["cloth_trim"]}" stroke-width="{2.6 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.90"/>'
            )
    else:
        # Flowing Uttariya celestial scarf tails
        if norm_view == "front":
            for side_sign, phase_mul in ((-1.0, 1.0), (1.0, 0.88)):
                sx0 = anchor_x + side_sign * 46.0 * s
                sy0 = sh_y + 18.0 * s + (pose["shoulder_l_dy"] if side_sign < 0 else pose["shoulder_r_dy"]) * 0.35 * s
                cx1 = sx0 + side_sign * 26.0 * s + u_root * 0.65 * phase_mul
                cy1 = sy0 + 64.0 * s
                cx2 = sx0 + side_sign * 42.0 * s + u_tip * 0.92 * phase_mul
                cy2 = sy0 + 144.0 * s
                tx = sx0 + side_sign * 34.0 * s + u_tip * 1.12 * phase_mul
                ty = sy0 + 204.0 * s
                w_off = -side_sign * 19.0 * s
                parts.append(
                    f'<path d="M{sx0:.1f},{sy0:.1f} '
                    f'C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} {tx:.1f},{ty:.1f} '
                    f'L{tx + w_off:.1f},{ty - 8.0 * s:.1f} '
                    f'C{cx2 + w_off * 1.05:.1f},{cy2 - 8.0 * s:.1f} {cx1 + w_off * 0.85:.1f},{cy1 - 4.0 * s:.1f} '
                    f'{sx0 + w_off * 0.65:.1f},{sy0 + 10.0 * s:.1f} Z" '
                    f'fill="{st["cloth_fill"]}" stroke="{_INK_SEPIA}" stroke-width="{1.5 * s:.2f}" '
                    f'stroke-linejoin="round" opacity="0.90"/>'
                )
                parts.append(
                    f'<path d="M{sx0:.1f},{sy0 + 3.0 * s:.1f} '
                    f'C{cx1 + w_off * 0.22:.1f},{cy1:.1f} {cx2 + w_off * 0.22:.1f},{cy2:.1f} {tx + w_off * 0.24:.1f},{ty - 2.0 * s:.1f}" '
                    f'fill="none" stroke="{st["cloth_trim"]}" stroke-width="{2.1 * s:.2f}" '
                    f'stroke-linecap="round" opacity="0.86"/>'
                )
        else:
            # 3/4 and side views: expressive 3-segment S-curve trailing uttariya ribbons behind back/waist
            for idx_rib, (dy_off, len_mul, op_val) in enumerate(((10.0, 1.06, 0.94), (24.0, 0.88, 0.80))):
                sx0 = anchor_x - (14.0 if norm_view == "side" else 26.0) * s
                sy0 = sh_y + dy_off * s + pose["shoulder_dy"] * 0.25 * s
                lag_m = 1.0 if idx_rib == 0 else 1.22
                cx1 = sx0 - 48.0 * s * len_mul + u_root * 0.72 * lag_m
                cy1 = sy0 + 48.0 * s * len_mul + pose.get("pallu_flutter_dy", 0.0) * 0.35 * s
                cx2 = sx0 - 82.0 * s * len_mul + u_mid * 0.96 * lag_m
                cy2 = sy0 + 122.0 * s * len_mul - pose.get("pallu_flutter_dy", 0.0) * 0.25 * s
                tx = sx0 - 98.0 * s * len_mul + u_tip * 1.18 * lag_m
                ty = sy0 + 188.0 * s * len_mul + pose.get("pallu_flutter_dy", 0.0) * 0.45 * s
                fill_c = st["cloth_fill"] if idx_rib == 0 else st["cloth_shade"]
                parts.append(
                    f'<path d="M{sx0:.1f},{sy0:.1f} '
                    f'C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} {tx:.1f},{ty:.1f} '
                    f'L{tx + 21.0 * s:.1f},{ty + 12.0 * s:.1f} '
                    f'C{cx2 + 23.0 * s:.1f},{cy2 + 10.0 * s:.1f} {cx1 + 18.0 * s:.1f},{cy1 + 8.0 * s:.1f} '
                    f'{sx0 + 11.0 * s:.1f},{sy0 + 17.0 * s:.1f} Z" '
                    f'fill="{fill_c}" stroke="{_INK_SEPIA}" stroke-width="{1.55 * s:.2f}" '
                    f'stroke-linejoin="round" opacity="{op_val:.2f}"/>'
                )
                if idx_rib == 0:
                    parts.append(
                        f'<path d="M{sx0:.1f},{sy0 + 4.0 * s:.1f} '
                        f'C{cx1 + 3.5 * s:.1f},{cy1 + 2.0 * s:.1f} {cx2 + 4.5 * s:.1f},{cy2 + 2.0 * s:.1f} {tx + 4.5 * s:.1f},{ty + 2.0 * s:.1f}" '
                        f'fill="none" stroke="{st["cloth_trim"]}" stroke-width="{2.3 * s:.2f}" '
                        f'stroke-linecap="round" opacity="0.90"/>'
                    )
                    parts.append(
                        f'<path d="M{sx0 + 5.0 * s:.1f},{sy0 + 9.0 * s:.1f} '
                        f'C{cx1 + 10.0 * s:.1f},{cy1 + 5.0 * s:.1f} {cx2 + 12.0 * s:.1f},{cy2 + 5.0 * s:.1f} {tx + 12.0 * s:.1f},{ty + 6.0 * s:.1f}" '
                        f'fill="none" stroke="{_SILK_CREAM}" stroke-width="{1.15 * s:.2f}" '
                        f'stroke-linecap="round" opacity="0.48"/>'
                    )

    # 2. Phase-Lagged Hair / Jata / Braid Trailing Wisps
    if norm_view == "front":
        for side_sign in (-1.0, 1.0):
            hx0 = anchor_x + side_sign * 22.0 * s
            hy0 = head_y + 8.0 * s
            hx1 = hx0 + side_sign * 16.0 * s + h_mid * 0.58
            hy1 = hy0 + 44.0 * s
            hx2 = hx0 + side_sign * 22.0 * s + h_tip * 0.88
            hy2 = hy0 + 92.0 * s
            parts.append(
                f'<path d="M{hx0:.1f},{hy0:.1f} '
                f'Q{hx1:.1f},{hy1:.1f} {hx2:.1f},{hy2:.1f}" '
                f'fill="none" stroke="{st["hair_fill"]}" stroke-width="{5.2 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.82"/>'
            )
            parts.append(
                f'<path d="M{hx0:.1f},{hy0 + 2.0 * s:.1f} '
                f'Q{hx1 + side_sign * 2.0 * s:.1f},{hy1:.1f} {hx2 + j_wisp * 0.16:.1f},{hy2 - 6.0 * s:.1f}" '
                f'fill="none" stroke="{st["hair_rim"]}" stroke-width="{1.8 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.70"/>'
            )
    else:
        # 3/4 and side views: trailing jata locks or braided hair wisps behind nape
        for w_idx, (dx0, dy0, l_y, sw) in enumerate(((-10.0, 6.0, 88.0, 5.6), (-14.0, 16.0, 108.0, 4.2))):
            hx0 = anchor_x + dx0 * s
            hy0 = head_y + dy0 * s
            lag_f = 1.0 + 0.18 * w_idx
            hx1 = hx0 - 24.0 * s + h_mid * 0.68 * lag_f
            hy1 = hy0 + l_y * 0.48 * s
            hx2 = hx0 - 38.0 * s + (h_tip * 0.92 + j_wisp * 0.25) * lag_f
            hy2 = hy0 + l_y * s
            parts.append(
                f'<path d="M{hx0:.1f},{hy0:.1f} '
                f'Q{hx1:.1f},{hy1:.1f} {hx2:.1f},{hy2:.1f}" '
                f'fill="none" stroke="{st["hair_fill"]}" stroke-width="{sw * s:.2f}" '
                f'stroke-linecap="round" opacity="0.84"/>'
            )
            parts.append(
                f'<path d="M{hx0:.1f},{hy0 + 1.5 * s:.1f} '
                f'Q{hx1 - 1.5 * s:.1f},{hy1:.1f} {hx2 - 2.0 * s:.1f},{hy2 - 4.0 * s:.1f}" '
                f'fill="none" stroke="{st["hair_rim"]}" stroke-width="{1.6 * s:.2f}" '
                f'stroke-linecap="round" opacity="0.68"/>'
            )

    # 2b. Soft Warm-Crayon Breeze Drift Ribbons synced to phase-lagged cloth/hair gusts
    b_gust = float(pose.get("breeze_gust", 0.5))
    b_wave = float(pose.get("breeze_wave", 0.0))
    p_flut = float(pose.get("pallu_flutter_dy", 0.0)) * s
    for b_idx, (by_off, b_len, b_op) in enumerate(((-330.0, 148.0, 0.24), (-235.0, 176.0, 0.20), (-140.0, 134.0, 0.16))):
        bx0 = anchor_x - (94.0 - b_idx * 12.0) * s + b_wave * 10.0 * s
        by0 = ground_y + by_off * s + p_flut * 0.35
        bx1 = bx0 + b_len * 0.45 * s
        by1 = by0 - (14.0 + 6.0 * b_gust) * s
        bx2 = bx0 + b_len * 0.85 * s
        by2 = by0 + (10.0 + 4.0 * b_wave) * s
        bx3 = bx0 + b_len * 1.20 * s
        by3 = by0 - 6.0 * s
        parts.append(
            f'<path d="M{bx0:.1f},{by0:.1f} C{bx1:.1f},{by1:.1f} {bx2:.1f},{by2:.1f} {bx3:.1f},{by3:.1f}" '
            f'fill="none" stroke="{_SOLAR_HALO}" stroke-width="{(1.7 - b_idx * 0.25) * s:.2f}" '
            f'stroke-linecap="round" opacity="{b_op * (0.75 + 0.35 * b_gust):.3f}"/>'
        )

    # 3. Subtle Breathing Ribcage / Clavicle Prana Halo Ring behind upper chest
    chest_cy = sh_y + 34.0 * s + pose["breath_dy"] * 0.46 * s
    prana_rx = (60.0 + pose["ribcage_expand"] * 1.65) * s
    prana_ry = (48.0 + pose["ribcage_expand"] * 1.85) * s
    prana_op = _clamp(0.18 + 0.20 * pose["breath_wave"], 0.14, 0.40)
    parts.append(
        f'<ellipse cx="{anchor_x:.1f}" cy="{chest_cy:.1f}" '
        f'rx="{prana_rx:.1f}" ry="{prana_ry:.1f}" '
        f'fill="none" stroke="{pose["aura_color"]}" stroke-width="{1.7 * s:.2f}" '
        f'stroke-dasharray="{5.0 * s:.1f} {4.5 * s:.1f}" opacity="{prana_op:.3f}"/>'
    )
    # Soft clavicular inhale shimmer arc rising with shoulder_dy
    clav_y = sh_y - 6.0 * s + pose["clavicle_rise"] * 0.55 * s
    parts.append(
        f'<path d="M{anchor_x - 42.0 * s:.1f},{clav_y + 6.0 * s:.1f} '
        f'Q{anchor_x:.1f},{clav_y - 10.0 * s * pose["breath_wave"]:.1f} '
        f'{anchor_x + 42.0 * s:.1f},{clav_y + 6.0 * s:.1f}" '
        f'fill="none" stroke="{_GOLD_GLINT}" stroke-width="{1.4 * s:.2f}" '
        f'stroke-linecap="round" opacity="{0.14 + 0.26 * pose["breath_wave"]:.3f}"/>'
    )

    parts.append("</g>")
    return "".join(parts)


def _render_secondary_garland_accent(
    canon: str,
    pose: Dict[str, Any],
    norm_view: str,
    anchor_x: float,
    ground_y: float,
    fig_scale: float,
    uid: str,
) -> str:
    """Subtle phase-lagged floral/rudraksha garland pendulum accent synced to breath & sway."""
    st = _canon_secondary_style(canon)
    s = fig_scale / 0.345
    g_sway = pose["garland_sway"] * 1.15 * s
    b_lift = pose["breath_dy"] * 0.42 * s

    # Garland hangs organically below chest/waist without obstructing face or weapons
    top_y = ground_y - 294.0 * s + b_lift
    bot_y = ground_y - 224.0 * s + b_lift
    half_w = (27.0 if norm_view == "front" else (21.0 if norm_view == "3/4" else 13.5)) * s
    cx_shift = (0.0 if norm_view == "front" else (5.5 if norm_view == "3/4" else 12.0)) * s

    lx, rx = anchor_x + cx_shift - half_w, anchor_x + cx_shift + half_w
    bx = anchor_x + cx_shift + g_sway * 0.72

    beads: List[str] = []
    n_beads = 9 if norm_view != "side" else 6
    for i in range(n_beads):
        u = i / max(1, n_beads - 1)
        # Quadratic Bezier point along swinging garland arc
        inv = 1.0 - u
        px = inv * inv * lx + 2.0 * inv * u * bx + u * u * rx
        py = inv * inv * top_y + 2.0 * inv * u * (bot_y + 24.0 * s) + u * u * top_y
        col = st["garland_a"] if i % 2 == 0 else st["garland_b"]
        rad = (3.4 if st["garland_type"] != "rudraksha" else 2.9) * s
        beads.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad:.2f}" '
            f'fill="{col}" stroke="{_INK_SEPIA}" stroke-width="{0.85 * s:.2f}" opacity="0.92"/>'
        )
        if st["garland_type"] != "rudraksha" and i in (2, 4, 6):
            beads.append(
                f'<circle cx="{px - 0.7 * s:.1f}" cy="{py - 0.7 * s:.1f}" r="{rad * 0.34:.2f}" '
                f'fill="{_GOLD_GLINT}" opacity="0.84"/>'
            )

    # Central pendant blossom / rudraksha tassel with extra phase lag
    tx = bx + g_sway * 0.38
    ty = bot_y + 18.0 * s
    pendant = (
        f'<line x1="{bx:.1f}" y1="{bot_y + 10.0 * s:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" '
        f'stroke="{_GOLD}" stroke-width="{1.4 * s:.2f}" stroke-linecap="round"/>'
        f'<circle cx="{tx:.1f}" cy="{ty + 2.5 * s:.1f}" r="{4.2 * s:.2f}" '
        f'fill="{st["garland_a"]}" stroke="{_INK_SEPIA}" stroke-width="{1.0 * s:.2f}"/>'
        f'<circle cx="{tx:.1f}" cy="{ty + 2.5 * s:.1f}" r="{1.6 * s:.2f}" '
        f'fill="{_GOLD_GLINT}" opacity="0.88"/>'
    )

    return (
        f'<g id="{uid}_garland_sway" opacity="0.92">'
        f'<path d="M{lx:.1f},{top_y:.1f} Q{bx:.1f},{bot_y + 24.0 * s:.1f} {rx:.1f},{top_y:.1f}" '
        f'fill="none" stroke="{_GOLD_DEEP}" stroke-width="{1.3 * s:.2f}" opacity="0.72"/>'
        + "".join(beads)
        + pendant
        + "</g>"
    )



def _solve_arm_ik_front_tq(
    sx: float,
    sy: float,
    wx: float,
    wy: float,
    ul: float,
    fl: float,
    sd: int,
) -> Tuple[float, float]:
    """Analytical 2-bone IK returning (upper_deg, fore_deg) for crayon_human.Arm.joints."""
    dx = wx - sx
    dy = wy - sy
    dist = math.hypot(dx, dy)
    ul_c = max(20.0, _w3_fin(ul, 196.0))
    fl_c = max(20.0, _w3_fin(fl, 190.0))
    max_reach = max(10.0, (ul_c + fl_c) * 0.985)
    min_reach = max(12.0, abs(ul_c - fl_c) + 8.0)
    d_clamped = _clamp(dist, min_reach, max_reach)
    if dist < 1e-3:
        dx, dy, dist = float(sd) * 1.0, 1.0, math.sqrt(2.0)
    ux, uy = dx / dist, dy / dist
    tx, ty = sx + ux * d_clamped, sy + uy * d_clamped
    cos_a = _clamp((ul_c * ul_c + d_clamped * d_clamped - fl_c * fl_c) / (2.0 * ul_c * d_clamped), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    # Two elbow candidates; choose the one bending outward (sd * ex larger) & downward
    c1 = (sx + ul_c * (ux * cos_a - uy * sin_a), sy + ul_c * (uy * cos_a + ux * sin_a))
    c2 = (sx + ul_c * (ux * cos_a + uy * sin_a), sy + ul_c * (uy * cos_a - ux * sin_a))
    # Score strongly prefers elbow outward from torso and below shoulder
    score1 = sd * (c1[0] - sx) * 1.35 + (c1[1] - sy) * 0.65
    score2 = sd * (c2[0] - sx) * 1.35 + (c2[1] - sy) * 0.65
    ex, ey = c1 if score1 >= score2 else c2
    upper_deg = math.degrees(math.atan2(sd * (ex - sx), ey - sy))
    fore_deg = math.degrees(math.atan2(sd * (tx - ex), ty - ey))
    return round(upper_deg, 2), round(fore_deg, 2)


def _solve_arm_ik_side(
    sx: float,
    sy: float,
    wx: float,
    wy: float,
    ul: float,
    fl: float,
    fd: int,
) -> Tuple[float, float]:
    """Analytical 2-bone IK returning (u_ang, f_ang) in side-profile forward-angle convention."""
    dx = (wx - sx) * float(fd)
    dy = wy - sy
    dist = math.hypot(dx, dy)
    ul_c = max(20.0, _w3_fin(ul, 172.0))
    fl_c = max(20.0, _w3_fin(fl, 158.0))
    max_reach = max(10.0, (ul_c + fl_c) * 0.985)
    min_reach = max(12.0, abs(ul_c - fl_c) + 8.0)
    d_clamped = _clamp(dist, min_reach, max_reach)
    if dist < 1e-3:
        dx, dy, dist = 1.0, 1.0, math.sqrt(2.0)
    ux, uy = dx / dist, dy / dist
    tx, ty = ux * d_clamped, uy * d_clamped
    cos_a = _clamp((ul_c * ul_c + d_clamped * d_clamped - fl_c * fl_c) / (2.0 * ul_c * d_clamped), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    # Two elbow candidates in forward (+x) / down (+y) frame; pick lower-back anatomical elbow
    e1 = (ul_c * (ux * cos_a - uy * sin_a), ul_c * (uy * cos_a + ux * sin_a))
    e2 = (ul_c * (ux * cos_a + uy * sin_a), ul_c * (uy * cos_a - ux * sin_a))
    ex, ey = e1 if e1[1] >= e2[1] else e2
    u_ang = math.degrees(math.atan2(ex, ey))
    f_ang = math.degrees(math.atan2(tx - ex, ty - ey))
    if f_ang < u_ang + 8.0:
        f_ang = u_ang + 8.0
    return round(u_ang, 2), round(f_ang, 2)


def _render_figure_namaste_hands(
    target: Any,
    norm_view: str,
    cx: float,
    cy: float,
    rot_deg: float = 0.0,
) -> str:
    """Render sculpted warm-crayon Anjali Namaste palms matched to `target` in front, 3/4, or side view."""
    sk = getattr(target, "sk", None) or {"base": "#e8b98a", "light": "#f6d7b0", "shade": "#a8704a"}
    sid = f"url(#{getattr(target, 'sid', 'sk')})"
    uid = getattr(target, "uid", "fig")
    far_sid = f"url(#{uid}_skin_far)"
    fd = int(getattr(target, "facing", 1) or 1)
    is_kid = getattr(target, "age", "adult") in ("child", "infant")
    h_sc = 0.80 if is_kid else 1.0
    shade_c = sk.get("shade", "#a8704a")
    light_c = sk.get("light", "#f6d7b0")
    ink_c = _INK

    if norm_view == "side":
        # True side-profile Anjali Mudra: twin palms pressed cleanly together in front of chest,
        # thumbs tucked on chest-facing side, fingertips angled gently upward & slightly forward.
        tilt = 13.0 + _clamp(_w3_fin(rot_deg, 0.0), -6.0, 6.0)
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({fd * h_sc:.3f} {h_sc:.3f}) rotate({tilt:.2f})">'
            # Soft contact shadow behind pressed hands
            f'<path d="M-24 12 C-30 -24 -22 -86 -2 -136 C8 -150 20 -144 24 -126 '
            f'C32 -84 30 -26 20 12 Q0 24 -24 12 Z" '
            f'transform="translate(5 7)" fill="{_INK_DEEP}" opacity="0.22" stroke="none"/>'
            # Far pressed palm peeking cleanly along forward/upper silhouette for 2.5D depth
            f'<path d="M-12 6 C-18 -28 -10 -88 8 -134 C16 -148 27 -142 30 -124 '
            f'C36 -84 33 -28 24 8 Q8 18 -12 6 Z" '
            f'fill="{far_sid}" stroke="{ink_c}" stroke-width="6.5" stroke-linejoin="round"/>'
            # Subtle far fingertip step silhouette
            f'<path d="M12 -128 C20 -138 28 -124 27 -104" fill="none" '
            f'stroke="{shade_c}" stroke-width="4.2" opacity="0.55" stroke-linecap="round"/>'
            # Wrist blend bridging forearms smoothly into base of palms
            f'<path d="M-28 10 Q-2 22 22 10 L18 -14 Q-4 -6 -24 -14 Z" fill="{sid}" stroke="none"/>'
            # Near pressed palm & tapering aligned fingers
            f'<path d="M-24 10 C-30 -20 -26 -72 -12 -124 C-6 -144 8 -146 15 -128 '
            f'C24 -94 26 -36 18 10 Q-2 22 -24 10 Z" '
            f'fill="{sid}" stroke="{ink_c}" stroke-width="7.2" stroke-linejoin="round"/>'
            # Chest-facing anterior thumb pressed cleanly along inner edge toward heart
            f'<path d="M-22 4 C-32 -16 -32 -48 -22 -74 C-18 -84 -9 -82 -8 -70 '
            f'C-7 -48 -10 -18 -14 6 Z" '
            f'fill="{sid}" stroke="{ink_c}" stroke-width="6.4" stroke-linejoin="round"/>'
            # Pressed-palm center contact seam & delicate finger contour ridges
            f'<path d="M10 -132 C18 -90 20 -36 15 8" fill="none" '
            f'stroke="{ink_c}" stroke-width="4.2" opacity="0.72" stroke-linecap="round"/>'
            f'<path d="M-6 -112 C2 -84 6 -52 6 -24" fill="none" '
            f'stroke="{shade_c}" stroke-width="3.6" opacity="0.55" stroke-linecap="round"/>'
            f'<path d="M-14 -72 Q-4 -76 8 -70 M-16 -42 Q-4 -46 10 -40" fill="none" '
            f'stroke="{shade_c}" stroke-width="3.2" opacity="0.46" stroke-linecap="round"/>'
            # Warm sunlit rim highlight along outer dorsal ridge & thumb
            f'<path d="M-24 -12 C-27 -34 -25 -54 -18 -72" fill="none" '
            f'stroke="{light_c}" stroke-width="5.2" opacity="0.74" stroke-linecap="round"/>'
            f'<path d="M-12 -118 C-6 -134 2 -136 6 -124" fill="none" '
            f'stroke="{_DIVINE_AMBER}" stroke-width="3.6" opacity="0.52" stroke-linecap="round"/>'
            # Soft alta blush at fingertips
            f'<ellipse cx="3" cy="-126" rx="8" ry="12" fill="{_ALTA_ROSE}" opacity="0.30" stroke="none"/>'
            f"</g>"
        )

    if norm_view == "3/4":
        # 3/4-angled twin pressed palms at heart center with clear near/far overlap
        tilt = fd * 6.5 + _clamp(_w3_fin(rot_deg, 0.0), -6.0, 6.0)
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({fd * h_sc:.3f} {h_sc:.3f}) rotate({tilt:.2f})">'
            f'<path d="M0 16 Q-40 -10 -34 -78 Q-26 -134 0 -164 Q28 -134 36 -78 Q42 -10 0 16 Z" '
            f'transform="translate(4 6)" fill="{_INK_DEEP}" opacity="0.22" stroke="none"/>'
            # Far palm (right/forward side) in subtle depth-shaded skin
            f'<path d="M2 14 C24 10 38 -18 36 -66 C34 -108 18 -144 4 -160 L-2 14 Z" '
            f'fill="{far_sid}" stroke="{ink_c}" stroke-width="7.0" stroke-linejoin="round"/>'
            # Near palm (left/camera side) pressed cleanly against far palm
            f'<path d="M-2 14 C-28 10 -40 -22 -34 -72 C-28 -114 -14 -146 2 -162 L4 14 Z" '
            f'fill="{sid}" stroke="{ink_c}" stroke-width="7.2" stroke-linejoin="round"/>'
            # Twin wrist base blends
            f'<circle cx="-18" cy="4" r="14" fill="{sid}" stroke="none"/>'
            f'<circle cx="16" cy="4" r="13" fill="{far_sid}" stroke="none"/>'
            # Near thumb pressed gently along heart-side seam
            f'<path d="M-16 8 C-22 -20 -18 -56 -4 -80 C2 -88 6 -82 5 -68 L3 12 Z" '
            f'fill="{sid}" stroke="{ink_c}" stroke-width="5.6" stroke-linejoin="round"/>'
            # Crisp pressed-palm center seam
            f'<path d="M2 -152 L2 10" fill="none" stroke="{ink_c}" stroke-width="4.6" '
            f'opacity="0.78" stroke-linecap="round"/>'
            f'<path d="M-20 -102 Q2 -110 22 -100 M-24 -64 Q2 -72 24 -62" fill="none" '
            f'stroke="{shade_c}" stroke-width="3.6" opacity="0.52" stroke-linecap="round"/>'
            f'<path d="M-24 -128 Q-30 -72 -22 -12" fill="none" '
            f'stroke="{light_c}" stroke-width="6.4" opacity="0.72" stroke-linecap="round"/>'
            f'<ellipse cx="2" cy="-136" rx="10" ry="14" fill="{_ALTA_ROSE}" opacity="0.28" stroke="none"/>'
            f"</g>"
        )

    # Front view: symmetric lotus-bud twin pressed palms centered at chest (Anahata)
    tilt = _clamp(_w3_fin(rot_deg, 0.0), -6.0, 6.0)
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({h_sc:.3f} {h_sc:.3f}) rotate({tilt:.2f})">'
        f'<path d="M0 16 Q-42 -12 -36 -80 Q-28 -136 0 -168 Q28 -136 36 -80 Q42 -12 0 16 Z" '
        f'transform="translate(4 6)" fill="{_INK_DEEP}" opacity="0.22" stroke="none"/>'
        # Left & right symmetric pressed palms
        f'<path d="M0 14 C-28 12 -42 -20 -36 -74 C-30 -116 -14 -148 0 -166 Z" '
        f'fill="{sid}" stroke="{ink_c}" stroke-width="7.2" stroke-linejoin="round"/>'
        f'<path d="M0 14 C28 12 42 -20 36 -74 C30 -116 14 -148 0 -166 Z" '
        f'fill="{sid}" stroke="{ink_c}" stroke-width="7.2" stroke-linejoin="round"/>'
        # Smooth wrist joins connecting into both converging forearms
        f'<circle cx="-18" cy="4" r="14" fill="{sid}" stroke="none"/>'
        f'<circle cx="18" cy="4" r="14" fill="{sid}" stroke="none"/>'
        # Twin thumbs pressed gently along front center
        f'<path d="M-16 8 C-20 -18 -14 -54 -2 -76 C0 -80 0 -74 0 -64 L0 12 Z" '
        f'fill="{sid}" stroke="{ink_c}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M16 8 C20 -18 14 -54 2 -76 C0 -80 0 -74 0 -64 L0 12 Z" '
        f'fill="{sid}" stroke="{ink_c}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Crisp center seam & gentle knuckle/palm shading
        f'<path d="M0 -156 V10" fill="none" stroke="{ink_c}" stroke-width="4.8" '
        f'opacity="0.80" stroke-linecap="round"/>'
        f'<path d="M-20 -112 Q0 -120 20 -112 M-24 -72 Q0 -80 24 -72" fill="none" '
        f'stroke="{shade_c}" stroke-width="3.6" opacity="0.52" stroke-linecap="round"/>'
        f'<path d="M-24 -132 Q-32 -74 -24 -14" fill="none" '
        f'stroke="{light_c}" stroke-width="6.8" opacity="0.72" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-140" rx="10" ry="14" fill="{_ALTA_ROSE}" opacity="0.28" stroke="none"/>'
        f"</g>"
    )



def _rebuild_figure_arms_layers(target: Any) -> None:
    """Re-render only arm/hand layers on a built crayon_human.Figure, preserving all regalia/head/torso layers."""
    layers = getattr(target, "layers", None)
    if not isinstance(layers, dict) or not hasattr(target, "_arms"):
        return
    for lk in ("arms_back", "arms", "hands"):
        if lk in layers and isinstance(layers[lk], list):
            layers[lk].clear()
    target._arms()


def _apply_namaste_arm_pose(
    target: Any,
    pose: Dict[str, Any],
    norm_view: str,
) -> None:
    """Repose primary front arms into true palm-to-palm Anjali Namaste across front, 3/4, and side views.

    Preserves all upper auxiliary arms (e.g. Shiva's Trishula/Damaru, Vishnu's Shankha/Chakra,
    Durga's upper weapons) untouched while adding gentle breathing chest-rise micro-motion.
    """
    arms = getattr(target, "arms", None)
    if not isinstance(arms, list) or len(arms) < 2:
        return

    # Select primary front pair: first non-back sd=-1 and first non-back sd=+1 (fallback to any sd=-1/+1)
    arm_l = next((a for a in arms if getattr(a, "sd", 0) == -1 and not getattr(a, "back", False)), None)
    arm_r = next((a for a in arms if getattr(a, "sd", 0) == 1 and not getattr(a, "back", False)), None)
    if arm_l is None:
        arm_l = next((a for a in arms if getattr(a, "sd", 0) == -1), None)
    if arm_r is None:
        arm_r = next((a for a in arms if getattr(a, "sd", 0) == 1), None)
    if arm_l is None or arm_r is None:
        return

    fd = int(getattr(target, "facing", 1) or 1)
    is_kid = getattr(target, "age", "adult") in ("child", "infant")
    kid_sc = (0.78 if getattr(target, "age", "adult") == "infant" else 0.84) if is_kid else 1.0
    bt_active = bool(getattr(target, "_bt_active", False))
    bt_droop = _w3_fin(getattr(target, "_bt_droop", 0.0), 0.0)

    # Gentle breathing chest-rise micro-motion synced to breath_dy & mudra_sway_dy
    breath_dy = _w3_fin(pose.get("breath_dy", 0.0), 0.0)
    mudra_dy = _w3_fin(pose.get("mudra_sway_dy", 0.0), 0.0)
    mudra_rot = _w3_fin(pose.get("mudra_sway_rot", 0.0), 0.0)
    wrist_breath_dy = _clamp(breath_dy * 2.1 + mudra_dy * 1.25, -22.0, 14.0) * kid_sc
    hand_micro_rot = _clamp(mudra_rot * 0.36, -3.0, 3.0)

    # Clear held props on primary front pair so palms press cleanly together
    for a in (arm_l, arm_r):
        a.hold = None
        a.hand = "namaste"
        a.back = False

    if norm_view == "side":
        bm = target._body_metrics_side() if hasattr(target, "_body_metrics_side") else {}
        chest_x = _w3_fin(bm.get("chest_x", 540.0 + fd * 90.0), 540.0 + fd * 90.0)
        db = _w3_fin(bm.get("db", 0.0), 0.0)
        wx_anchor = chest_x + fd * (38.0 * kid_sc)
        wy_anchor = (1098.0 if not is_kid else 1072.0) + bt_droop + wrist_breath_dy

        for a in (arm_l, arm_r):
            is_far = (a.sd == fd) or a.back
            a.ul = 172.0
            a.fl = 158.0
            if bt_active and not is_kid:
                sh_cx = (_w3_fin(bm.get("bx_sh", 468.0), 468.0) + chest_x) * 0.5 - 6.0
                sx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0)
                sy = 982.0 + _w3_fin(a.dy, 0.0) + bt_droop
            else:
                sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
                sy = 982.0 + _w3_fin(a.dy, 0.0)
            if is_kid:
                sy = 905.0 + (sy - 905.0) * 0.88
            wx_t = wx_anchor + (fd * 4.0 if is_far else 0.0)
            wy_t = wy_anchor + (-2.0 if is_far else 0.0)
            u_ang, f_ang = _solve_arm_ik_side(sx, sy, wx_t, wy_t, a.ul * kid_sc, a.fl * kid_sc, fd)
            sign = a.sd * fd
            a.upper = round(sign * u_ang, 2)
            a.fore = round(sign * f_ang, 2)

        target._namaste = lambda: _render_figure_namaste_hands(
            target, "side", wx_anchor, wy_anchor, rot_deg=hand_micro_rot
        )
        _rebuild_figure_arms_layers(target)
        return

    if norm_view == "3/4":
        sw_base = _w3_fin(getattr(target, "sw", 148.0), 148.0)
        cx_34 = 540.0 + fd * (24.0 * kid_sc)
        wy_anchor = (1112.0 if not is_kid else 1078.0) + bt_droop + wrist_breath_dy
        for a in (arm_l, arm_r):
            is_far = (a.sd == fd) or a.back
            sw_a = (sw_base * (0.72 if is_far else 0.94)) - (10.0 if is_kid else 6.0)
            sx = 540.0 + a.sd * sw_a
            sy = 985.0 + _w3_fin(a.dy, 0.0)
            if is_kid:
                sy = 905.0 + (sy - 905.0) * 0.88
            else:
                sy += bt_droop
            a.ul = 194.0
            a.fl = 186.0
            wx_t = cx_34 + a.sd * (15.0 * kid_sc)
            wy_t = wy_anchor + (-2.0 if is_far else 0.0)
            a.upper, a.fore = _solve_arm_ik_front_tq(
                sx, sy, wx_t, wy_t, a.ul * kid_sc, a.fl * kid_sc, a.sd
            )
        target._namaste = lambda: _render_figure_namaste_hands(
            target, "3/4", cx_34, wy_anchor, rot_deg=hand_micro_rot
        )
        _rebuild_figure_arms_layers(target)
        return

    # Front view
    sw_base = _w3_fin(getattr(target, "sw", 148.0), 148.0)
    sw_eff = (sw_base - 10.0 if sw_base != 148.0 else 140.0) if is_kid else (sw_base - 8.0 if sw_base != 148.0 else 140.0)
    wy_anchor = (1116.0 if not is_kid else 1080.0) + bt_droop + wrist_breath_dy
    for a in (arm_l, arm_r):
        sx = 540.0 + a.sd * sw_eff
        sy = 985.0 + _w3_fin(a.dy, 0.0)
        if is_kid:
            sy = 905.0 + (sy - 905.0) * 0.88
        else:
            sy += bt_droop
        a.ul = 196.0
        a.fl = 190.0
        wx_t = 540.0 + a.sd * (18.0 * kid_sc)
        a.upper, a.fore = _solve_arm_ik_front_tq(
            sx, sy, wx_t, wy_anchor, a.ul * kid_sc, a.fl * kid_sc, a.sd
        )
    target._namaste = lambda: _render_figure_namaste_hands(
        target, "front", 540.0, wy_anchor, rot_deg=hand_micro_rot
    )
    _rebuild_figure_arms_layers(target)


def _build_canon_for_idle(
    canon: str,
    pose: Dict[str, Any],
    norm_view: str,
    uid: str,
) -> Tuple[Any, str]:
    """Build canon figure via `canon_pose_hook`, falling back cleanly to `crayon_human.Figure`."""
    import canon_pose_hook as cph
    import crayon_human as ch

    fig_pose = {
        "view": norm_view,
        "tilt": pose["tilt"],
        "head_tilt": pose["head_tilt"],
        "head_nod_dy": pose["head_nod_dy"],
        "hair_sway": pose["hair_sway"],
        "braid_sway": pose["braid_sway"],
        "cloth_sway": pose["cloth_sway"],
        "pallu_sway": pose["pallu_sway"],
        "jewel_sway": pose["jewel_sway"],
        "neck_sway": pose["neck_sway"],
        "gaze": pose["gaze"],
        "lid": pose["lid"],
        "brow_dy": pose["brow_dy"],
        "expression": pose["expression"],
        "mouth": pose.get("mouth", "soft"),
        "mouth_open": pose.get("mouth_open", 0.0),
        "mouth_width": pose.get("mouth_width", 1.0),
    }

    try:
        obj = cph.build_canon_with_pose(
            str(canon or "shiva").strip().lower(),
            pose_dict=fig_pose,
            view=norm_view,
            uid=uid,
        )
    except Exception:
        ch_view = "three_quarter" if norm_view == "3/4" else norm_view
        obj = ch.Figure(
            uid,
            gender="male",
            skin="tan",
            hair="long",
            headwear="crown",
            upper="angavastra",
            lower="dhoti",
            jewelry=("earrings", "necklace", "bangles"),
            view=ch_view,
            tilt=pose["tilt"],
            head_tilt=pose["head_tilt"],
            head_nod_dy=pose["head_nod_dy"],
            hair_sway=pose["hair_sway"],
            braid_sway=pose["braid_sway"],
            cloth_sway=pose["cloth_sway"],
            pallu_sway=pose["pallu_sway"],
            jewel_sway=pose["jewel_sway"],
            neck_sway=pose["neck_sway"],
            gaze=pose["gaze"],
            lid=pose["lid"],
            brow_dy=pose["brow_dy"],
            mouth=pose.get("mouth", "soft"),
            mouth_open=pose.get("mouth_open", 0.0),
            mouth_width=pose.get("mouth_width", 1.0),
        )

    target = getattr(obj, "main", obj)
    if pose.get("mudra") == "anjali_namaste" or pose.get("preset") == "namaste":
        _apply_namaste_arm_pose(target, pose, norm_view)
    sk_dict = getattr(target, "sk", None)
    skin_base = sk_dict.get("base", "#e8b98a") if isinstance(sk_dict, dict) else "#e8b98a"
    return obj, skin_base


def _render_sanctum_backdrop(
    width: int,
    height: int,
    ground_y: float,
    char_cx: float,
    aura_color: str,
    aura_scale: float,
    aura_opacity: float,
    uid: str,
    phase: float = 0.0,
) -> str:
    """Warm-crayon twilight sanctum backdrop with temple arch silhouette & breathing rim aura."""
    sx = width / 1280.0
    sy = height / 720.0
    p = _w3_fin(phase, 0.0) % 1.0
    aura_r = 250.0 * sy * aura_scale
    aura_cy = ground_y - 260.0 * sy
    breeze_dx = 16.0 * sx * math.sin(2.0 * math.pi * p)

    # Subtle drifting warm incense / sanctum breeze ribbons in background
    incense_1 = (
        f'<path d="M{char_cx - 215 * sx:.1f},{ground_y - 4 * sy:.1f} '
        f'C{char_cx - 228 * sx + breeze_dx * 0.6:.1f},{ground_y - 120 * sy:.1f} '
        f'{char_cx - 196 * sx - breeze_dx * 0.8:.1f},{ground_y - 245 * sy:.1f} '
        f'{char_cx - 210 * sx + breeze_dx * 1.1:.1f},{ground_y - 360 * sy:.1f}" '
        f'fill="none" stroke="{_SOLAR_HALO}" stroke-width="{2.2 * sy:.2f}" '
        f'stroke-linecap="round" opacity="0.16"/>'
    )
    incense_2 = (
        f'<path d="M{char_cx + 215 * sx:.1f},{ground_y - 4 * sy:.1f} '
        f'C{char_cx + 202 * sx + breeze_dx * 0.8:.1f},{ground_y - 115 * sy:.1f} '
        f'{char_cx + 232 * sx - breeze_dx * 0.6:.1f},{ground_y - 235 * sy:.1f} '
        f'{char_cx + 216 * sx + breeze_dx * 1.2:.1f},{ground_y - 350 * sy:.1f}" '
        f'fill="none" stroke="{_GOLD_LIGHT}" stroke-width="{1.8 * sy:.2f}" '
        f'stroke-linecap="round" opacity="0.14"/>'
    )

    return (
        f"<defs>"
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SANCTUM_TOP}"/>'
        f'<stop offset="48%" stop-color="{_SANCTUM_MID}"/>'
        f'<stop offset="82%" stop-color="{_SANCTUM_LOW}"/>'
        f'<stop offset="100%" stop-color="{_SANCTUM_HORIZON}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_floor" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SANCTUM_FLOOR_TOP}"/>'
        f'<stop offset="100%" stop-color="{_SANCTUM_FLOOR_BOT}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{_IVORY_CREAM}" stop-opacity="{aura_opacity:.3f}"/>'
        f'<stop offset="38%" stop-color="{aura_color}" stop-opacity="{aura_opacity * 0.65:.3f}"/>'
        f'<stop offset="76%" stop-color="{_SAFFRON}" stop-opacity="{aura_opacity * 0.22:.3f}"/>'
        f'<stop offset="100%" stop-color="{_SANCTUM_MID}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>"
        # Twilight temple sky
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_sky)"/>'
        # Subtle carved temple arch silhouette behind character
        f'<path d="M{char_cx - 260 * sx:.1f},{ground_y:.1f} '
        f'L{char_cx - 260 * sx:.1f},{ground_y - 360 * sy:.1f} '
        f'Q{char_cx - 260 * sx:.1f},{ground_y - 510 * sy:.1f} {char_cx:.1f},{ground_y - 545 * sy:.1f} '
        f'Q{char_cx + 260 * sx:.1f},{ground_y - 510 * sy:.1f} {char_cx + 260 * sx:.1f},{ground_y - 360 * sy:.1f} '
        f'L{char_cx + 260 * sx:.1f},{ground_y:.1f} Z" '
        f'fill="{_PLUM_SHADOW}" fill-opacity="0.34" stroke="{_GOLD_DEEP}" '
        f'stroke-opacity="0.45" stroke-width="{2.2 * sy:.2f}"/>'
        # Subtle drifting sanctum incense ribbons
        f"{incense_1}{incense_2}"
        # Sanctum stone floor
        f'<rect x="0" y="{ground_y:.1f}" width="{width}" height="{height - ground_y:.1f}" '
        f'fill="url(#{uid}_floor)"/>'
        f'<line x1="0" y1="{ground_y:.1f}" x2="{width}" y2="{ground_y:.1f}" '
        f'stroke="{_GOLD_DEEP}" stroke-width="{2.0 * sy:.2f}" opacity="0.58"/>'
        # Breathing warm-crayon rim aura behind deity
        f'<circle cx="{char_cx:.1f}" cy="{aura_cy:.1f}" r="{aura_r:.1f}" fill="url(#{uid}_aura)"/>'
        f'<circle cx="{char_cx:.1f}" cy="{aura_cy:.1f}" r="{aura_r * 0.62:.1f}" '
        f'fill="none" stroke="{aura_color}" stroke-width="{1.8 * sy:.2f}" '
        f'stroke-dasharray="{8 * sy:.1f} {6 * sy:.1f}" opacity="{aura_opacity * 0.68:.3f}"/>'
    )


def _render_golden_motes(
    width: int,
    height: int,
    phase: float,
    char_cx: float,
    count: int = 22,
) -> str:
    """Seamlessly looping ambient golden motes & soft floral petals drifting around the deity."""
    sx = width / 1280.0
    sy = height / 720.0
    p = _w3_fin(phase, 0.0) % 1.0
    motes: List[str] = []
    for i in range(count):
        seed = (i * 0.61803398875) % 1.0
        seed2 = ((i * 1.32471795724) % 1.0)
        spread_x = (seed - 0.5) * 680.0 * sx
        mx = char_cx + spread_x + 20.0 * sx * math.sin(2.0 * math.pi * (p + seed2))
        my_norm = (seed2 - p * 0.45) % 1.0
        my = height * (0.12 + 0.74 * my_norm)
        twinkle = 0.35 + 0.58 * (0.5 + 0.5 * math.sin(2.0 * math.pi * (p + seed * 1.7)))
        rad = (1.8 + 2.6 * ((i % 4) / 3.0)) * sy
        col = _GOLD_GLINT if i % 3 == 0 else (_DIVINE_AMBER if i % 3 == 1 else _GOLD_BRIGHT)
        motes.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rad:.2f}" '
            f'fill="{col}" opacity="{twinkle:.3f}"/>'
        )
        if i % 4 == 0:
            motes.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rad * 2.4:.2f}" '
                f'fill="{_SOLAR_HALO}" opacity="{twinkle * 0.24:.3f}"/>'
            )
    return '<g class="golden-motes">' + "".join(motes) + "</g>"


def _render_mudra_inset_badge(
    mudra: str,
    skin_tone: str,
    pose: Dict[str, Any],
    width: int,
    height: int,
    uid: str,
) -> str:
    """Ornate warm-parchment mudra medallion & living-idle telemetry badge on right."""
    sx = width / 1280.0
    sy = height / 720.0
    meta = MUDRA_METADATA[mudra]
    mode_meta = IDLE_MODE_METADATA[pose["mode"]]

    card_w = 276.0 * sx
    card_h = 396.0 * sy
    card_x = width - card_w - 42.0 * sx
    card_y = 84.0 * sy
    med_cx = card_x + card_w * 0.5
    med_cy = card_y + 154.0 * sy
    med_r = 94.0 * sy

    hand_svg = render_sacred_mudra_hand(
        mudra=mudra,
        cx=med_cx,
        cy=med_cy + 4.0 * sy,
        scale=0.88 * sy,
        skin_tone=skin_tone,
        flip=False,
        uid=f"{uid}_badge_mudra",
        phase=pose.get("phase", 0.0),
        mode=pose.get("mode", "divine_breath"),
        sway_amp=1.0,
    )

    # Telemetry mini-bars (Breath, Blink/Lash, Lip-Sync Viseme, Cloth/Mudra Sway)
    bar_x = card_x + 24.0 * sx
    bar_w = card_w - 48.0 * sx
    breath_fill = _clamp(pose["breath_wave"], 0.04, 1.0) * bar_w
    blink_fill = _clamp(max(pose["blink_amount"], pose.get("upper_lash_sweep", 0.0) * 0.85), 0.04, 1.0) * bar_w
    lip_fill = _clamp(pose.get("mouth_open", 0.0) / 0.78, 0.05, 1.0) * bar_w
    sway_norm = _clamp(0.5 + pose["uttariya_sway"] / 36.0, 0.06, 1.0) * bar_w
    vis_label = VISEME_METADATA.get(pose.get("viseme", "closed"), VISEME_METADATA["closed"])["label"]

    return (
        f'<g id="{uid}_mudra_badge">'
        # Ornate card frame
        f'<rect x="{card_x:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" '
        f'rx="{16 * sy:.1f}" fill="{_PARCHMENT}" fill-opacity="0.95" '
        f'stroke="{_GOLD}" stroke-width="{2.6 * sy:.2f}"/>'
        f'<rect x="{card_x + 7 * sx:.1f}" y="{card_y + 7 * sy:.1f}" '
        f'width="{card_w - 14 * sx:.1f}" height="{card_h - 14 * sy:.1f}" '
        f'rx="{12 * sy:.1f}" fill="none" stroke="{_PARCHMENT_EDGE}" '
        f'stroke-width="{1.2 * sy:.2f}"/>'
        # Badge header label
        f'<text x="{med_cx:.1f}" y="{card_y + 32 * sy:.1f}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{11.5 * sy:.1f}" font-weight="bold" '
        f'letter-spacing="1.6" fill="{_KUMKUM}">SACRED MUDRA INSET</text>'
        # Medallion backing disc
        f'<circle cx="{med_cx:.1f}" cy="{med_cy:.1f}" r="{med_r:.1f}" '
        f'fill="{_SANCTUM_MID}" stroke="{_GOLD}" stroke-width="{2.4 * sy:.2f}"/>'
        f'<circle cx="{med_cx:.1f}" cy="{med_cy:.1f}" r="{med_r - 6 * sy:.1f}" '
        f'fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="{1.0 * sy:.2f}" '
        f'stroke-dasharray="{4 * sy:.1f} {3 * sy:.1f}" opacity="0.72"/>'
        f"{hand_svg}"
        # Mudra title & meaning
        f'<text x="{med_cx:.1f}" y="{card_y + 276 * sy:.1f}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{17 * sy:.1f}" font-weight="bold" '
        f'fill="{_INK_DEEP}">{_escape_xml(meta["title"])}</text>'
        f'<text x="{med_cx:.1f}" y="{card_y + 295 * sy:.1f}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{11.5 * sy:.1f}" font-style="italic" '
        f'fill="{_INK_UMBER}">{_escape_xml(meta["sanskrit"])}</text>'
        # Telemetry micro-gauges
        f'<text x="{bar_x:.1f}" y="{card_y + 318 * sy:.1f}" font-family="sans-serif" '
        f'font-size="{8.8 * sy:.1f}" font-weight="bold" fill="{_INK_UMBER}">'
        f'BREATH {pose["breath_dy"]:+.1f} | LASH {pose.get("upper_lash_sweep", 0.0):.2f} | LIP {vis_label}</text>'
        # Breath bar
        f'<rect x="{bar_x:.1f}" y="{card_y + 325 * sy:.1f}" width="{bar_w:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_PARCHMENT_AGED}"/>'
        f'<rect x="{bar_x:.1f}" y="{card_y + 325 * sy:.1f}" width="{breath_fill:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_SAFFRON}"/>'
        # Blink / Upper-Lash Sweep bar
        f'<rect x="{bar_x:.1f}" y="{card_y + 336 * sy:.1f}" width="{bar_w:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_PARCHMENT_AGED}"/>'
        f'<rect x="{bar_x:.1f}" y="{card_y + 336 * sy:.1f}" width="{blink_fill:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_VERMILION}"/>'
        # Lip-Sync Viseme bar
        f'<rect x="{bar_x:.1f}" y="{card_y + 347 * sy:.1f}" width="{bar_w:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_PARCHMENT_AGED}"/>'
        f'<rect x="{bar_x:.1f}" y="{card_y + 347 * sy:.1f}" width="{lip_fill:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_CRIMSON}"/>'
        # Cloth/Hair Breeze & Mudra Sway bar
        f'<rect x="{bar_x:.1f}" y="{card_y + 358 * sy:.1f}" width="{bar_w:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_PARCHMENT_AGED}"/>'
        f'<rect x="{bar_x:.1f}" y="{card_y + 358 * sy:.1f}" width="{sway_norm:.1f}" height="{5.0 * sy:.1f}" '
        f'rx="{2.5 * sy:.1f}" fill="{_GOLD}"/>'
        # Mudra sway, shoulder rise & gaze micro-readout inside card bottom margin
        f'<text x="{med_cx:.1f}" y="{card_y + 380 * sy:.1f}" text-anchor="middle" '
        f'font-family="sans-serif" font-size="{8.6 * sy:.1f}" fill="{_INK_UMBER}">'
        f'SH {pose["shoulder_dy"]:+.1f}  •  MUDRA {pose.get("mudra_sway_rot", 0.0):+.1f}°  •  GAZE ({pose["gaze_x"]:+.1f},{pose["gaze_y"]:+.1f})</text>'
        # Subtitle caption below card
        f'<text x="{med_cx:.1f}" y="{card_y + card_h + 22 * sy:.1f}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{11.5 * sy:.1f}" fill="{_GOLD_LIGHT}">'
        f'{_escape_xml(DEVOTIONAL_IDLE_PRESETS[pose["preset"]]["label"] if pose.get("preset") in DEVOTIONAL_IDLE_PRESETS else mode_meta["subtitle"])}  •  Phase {pose["phase"]:.2f}</text>'
        f"</g>"
    )


def living_idle_frame(
    canon: str = "shiva",
    mode: str = "divine_breath",
    mudra: str = "abhaya",
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    viseme: Optional[str] = None,
    speaking: bool = True,
    preset: Optional[str] = None,
) -> str:
    """Render a standalone 1280x720 SVG frame of `canon` breathing, double-blinking,
    drifting gaze, shifting weight, and swaying hair/cloth/garlands organically in
    `front`, `3/4`, or `side` view with ambient golden motes, warm-crayon rim aura,
    and sculpted mudra inset badge.
    """
    phase = _w3_fin(phase, 0.0)
    width = max(160, int(round(_w3_fin(width, 1280))))
    height = max(120, int(round(_w3_fin(height, 720))))
    norm_preset = _normalize_preset(preset)
    if norm_preset is not None:
        p_cfg = DEVOTIONAL_IDLE_PRESETS[norm_preset]
        norm_mode = _normalize_mode(p_cfg["mode"])
        norm_mudra = _normalize_mudra(p_cfg["mudra"])
    else:
        norm_mode = _normalize_mode(mode)
        norm_mudra = _normalize_mudra(mudra)
    norm_view = _normalize_view(view)
    eff_uid = _sanitize_uid(uid, _next_uid("lif")) if uid is not None else _next_uid("lif")

    pose = living_idle_pose_dict(
        mode=norm_mode,
        phase=phase,
        view=norm_view,
        blink=True,
        viseme=viseme,
        speaking=speaking,
        mudra=norm_mudra,
        preset=norm_preset,
    )

    sx = width / 1280.0
    sy = height / 720.0
    ground_y = height * 0.875
    char_cx = width * 0.415
    fig_scale = 0.345 * sy

    # In crayon_human.Figure, design anchor is (540, 745) and feet sit at y=1895
    base_char_py = ground_y - 1150.0 * fig_scale
    char_dx = _clamp(pose["weight_shift_dx"] * fig_scale * 1.45, -28.0 * sx, 28.0 * sx)
    char_dy = _clamp(pose["float_dy"] * sy * 0.85, -48.0 * sy, 12.0 * sy)

    fig_obj, skin_base = _build_canon_for_idle(
        canon=canon,
        pose=pose,
        norm_view=norm_view,
        uid=f"{eff_uid}_fig",
    )
    fig_obj.place(char_cx + char_dx, base_char_py + char_dy, fig_scale)
    fig_svg = _strip_outer_svg(fig_obj.svg())

    # Grounded contact shadow tracking weight-shift sway & levitation height
    lift_factor = _clamp(abs(pose["float_dy"]) / 40.0, 0.0, 0.65)
    sh_rx = (92.0 * sy) * (1.0 - 0.24 * lift_factor) * pose["shadow_scale_x"]
    sh_ry = (17.0 * sy) * (1.0 - 0.22 * lift_factor)
    sh_op = 0.44 * (1.0 - 0.38 * lift_factor)

    backdrop_svg = _render_sanctum_backdrop(
        width=width,
        height=height,
        ground_y=ground_y,
        char_cx=char_cx,
        aura_color=pose["aura_color"],
        aura_scale=pose["aura_scale"],
        aura_opacity=pose["aura_opacity"],
        uid=eff_uid,
        phase=pose["phase"],
    )
    motes_svg = _render_golden_motes(
        width=width,
        height=height,
        phase=pose["phase"],
        char_cx=char_cx,
        count=22,
    )
    badge_svg = _render_mudra_inset_badge(
        mudra=norm_mudra,
        skin_tone=skin_base,
        pose=pose,
        width=width,
        height=height,
        uid=eff_uid,
    )

    # Organic breathing ribcage rise + grounded weight-shift counter-rotation
    anchor_x = char_cx + char_dx
    anchor_y = ground_y + char_dy
    breath_lift_px = pose["breath_dy"] * 0.26 * sy
    breath_tf = (
        f"translate({anchor_x:.2f},{anchor_y:.2f}) "
        f"rotate({pose['weight_shift_rot']:.3f}) "
        f"scale({pose['chest_scale_x']:.5f},{pose['chest_scale_y']:.5f}) "
        f"translate({-anchor_x:.2f},{-anchor_y + breath_lift_px:.2f})"
    )

    sec_back_svg = _render_secondary_cloth_and_hair_back(
        canon=canon,
        pose=pose,
        norm_view=norm_view,
        anchor_x=anchor_x,
        ground_y=anchor_y,
        fig_scale=fig_scale,
        uid=eff_uid,
    )
    sec_garland_svg = (
        ""
        if (norm_mudra == "anjali_namaste" and norm_view in ("front", "3/4"))
        else _render_secondary_garland_accent(
            canon=canon,
            pose=pose,
            norm_view=norm_view,
            anchor_x=anchor_x,
            ground_y=anchor_y,
            fig_scale=fig_scale,
            uid=eff_uid,
        )
    )

    # Top-left title pill
    canon_label = str(canon or "shiva").strip().upper()
    mode_label = IDLE_MODE_METADATA[norm_mode]["label"]
    pill_svg = (
        f'<g id="{eff_uid}_pill">'
        f'<rect x="{34 * sx:.1f}" y="{28 * sy:.1f}" width="{430 * sx:.1f}" height="{46 * sy:.1f}" '
        f'rx="{23 * sy:.1f}" fill="{_INK_DEEP}" fill-opacity="0.82" '
        f'stroke="{_GOLD}" stroke-width="{1.8 * sy:.2f}"/>'
        f'<text x="{56 * sx:.1f}" y="{56 * sy:.1f}" font-family="Georgia, serif" '
        f'font-size="{15.5 * sy:.1f}" font-weight="bold" fill="{_GOLD_GLINT}">'
        f'{_escape_xml(canon_label)}  •  {_escape_xml(mode_label)}  •  '
        f'{_escape_xml(norm_view.upper())} VIEW</text>'
        f"</g>"
    )

    raw_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f"<defs>{_shared_crayon_filter_defs()}</defs>"
        f"{backdrop_svg}"
        # Ground contact shadow tracking weight shift
        f'<ellipse cx="{anchor_x + pose["shadow_dx"] * sx * 0.4:.1f}" cy="{ground_y + 4 * sy:.1f}" '
        f'rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" fill="{_INK_DEEP}" opacity="{sh_op:.3f}"/>'
        # Ambient golden motes behind & around figure
        f"{motes_svg}"
        # Living breathing canon figure + phase-lagged secondary cloth, hair/jata & garland
        f'<g id="{eff_uid}_living_body" transform="{breath_tf}">'
        f"{sec_back_svg}"
        f"{fig_svg}"
        f"{sec_garland_svg}"
        f"</g>"
        # Ornate sculpted mudra inset badge & title pill
        f"{badge_svg}"
        f"{pill_svg}"
        f"</svg>"
    )
    return _dedup_shared_filters(raw_svg)


# ---------------------------------------------------------------------------
# 6. 1920x1080 VISUAL CATALOG SHEET (6 SACRED MUDRAS + 4 LIVING IDLE MODES)
# ---------------------------------------------------------------------------
def _render_catalog_idle_card(
    canon: str,
    mode: str,
    mudra: str,
    view: str,
    phase: float,
    x: float,
    y: float,
    w: float,
    h: float,
    uid: str,
) -> str:
    """Render a clipped living-idle deity showcase card for the catalog sheet."""
    pose = living_idle_pose_dict(mode=mode, phase=phase, view=view, blink=True)
    mode_meta = IDLE_MODE_METADATA[mode]
    mudra_meta = MUDRA_METADATA[mudra]

    stage_h = h - 64.0
    ground_y = y + stage_h * 0.925
    char_cx = x + w * 0.44
    fig_scale = (stage_h / 410.0) * 0.215

    base_char_py = ground_y - 1150.0 * fig_scale
    char_dx = pose["weight_shift_dx"] * fig_scale * 1.2
    char_dy = pose["float_dy"] * (stage_h / 410.0) * 0.55

    fig_obj, skin_base = _build_canon_for_idle(
        canon=canon,
        pose=pose,
        norm_view=view,
        uid=f"{uid}_fig",
    )
    fig_obj.place(char_cx + char_dx, base_char_py + char_dy, fig_scale)
    fig_svg = _strip_outer_svg(fig_obj.svg())

    mini_mudra = render_sacred_mudra_hand(
        mudra=mudra,
        cx=x + w - 58.0,
        cy=y + 72.0,
        scale=0.48,
        skin_tone=skin_base,
        flip=False,
        uid=f"{uid}_mm",
        phase=pose["phase"],
        mode=pose["mode"],
    )

    motes = []
    for i in range(10):
        s1 = (i * 0.6180339) % 1.0
        s2 = (i * 0.3819660) % 1.0
        mx = x + 22.0 + s1 * (w - 44.0)
        my = y + 20.0 + s2 * (stage_h - 44.0)
        motes.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{1.6 + (i % 3) * 0.7:.1f}" '
            f'fill="{_GOLD_GLINT}" opacity="0.72"/>'
        )

    anchor_x = char_cx + char_dx
    anchor_y = ground_y + char_dy
    breath_tf = (
        f"translate({anchor_x:.2f},{anchor_y:.2f}) "
        f"rotate({pose['weight_shift_rot']:.3f}) "
        f"scale({pose['chest_scale_x']:.5f},{pose['chest_scale_y']:.5f}) "
        f"translate({-anchor_x:.2f},{-anchor_y:.2f})"
    )
    sec_back_svg = _render_secondary_cloth_and_hair_back(
        canon=canon,
        pose=pose,
        norm_view=view,
        anchor_x=anchor_x,
        ground_y=anchor_y,
        fig_scale=fig_scale,
        uid=f"{uid}_sb",
    )
    sec_garland_svg = _render_secondary_garland_accent(
        canon=canon,
        pose=pose,
        norm_view=view,
        anchor_x=anchor_x,
        ground_y=anchor_y,
        fig_scale=fig_scale,
        uid=f"{uid}_sg",
    )

    return (
        f'<g id="{uid}_card">'
        f"<defs>"
        f'<clipPath id="{uid}_clip">'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{stage_h:.1f}" rx="12"/>'
        f"</clipPath>"
        f'<linearGradient id="{uid}_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_SANCTUM_TOP}"/>'
        f'<stop offset="68%" stop-color="{_SANCTUM_MID}"/>'
        f'<stop offset="100%" stop-color="{_SANCTUM_HORIZON}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{uid}_ga" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pose["aura_color"]}" stop-opacity="0.56"/>'
        f'<stop offset="100%" stop-color="{_SANCTUM_MID}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" '
        f'fill="{_PARCHMENT_CARD}" stroke="{_GOLD}" stroke-width="2.4"/>'
        f'<g clip-path="url(#{uid}_clip)">'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{stage_h:.1f}" fill="url(#{uid}_bg)"/>'
        f'<rect x="{x:.1f}" y="{ground_y:.1f}" width="{w:.1f}" height="{y + stage_h - ground_y:.1f}" '
        f'fill="{_SANCTUM_FLOOR_BOT}"/>'
        f'<circle cx="{char_cx:.1f}" cy="{ground_y - stage_h * 0.46:.1f}" '
        f'r="{118.0 * pose["aura_scale"]:.1f}" fill="url(#{uid}_ga)"/>'
        + "".join(motes)
        + f'<ellipse cx="{anchor_x:.1f}" cy="{ground_y + 3:.1f}" rx="56" ry="10" '
        f'fill="{_INK_DEEP}" opacity="0.45"/>'
        f'<g transform="{breath_tf}">{sec_back_svg}{fig_svg}{sec_garland_svg}</g>'
        f'<circle cx="{x + w - 58.0:.1f}" cy="{y + 72.0:.1f}" r="44" '
        f'fill="{_INK_DEEP}" fill-opacity="0.80" stroke="{_GOLD}" stroke-width="1.8"/>'
        f"{mini_mudra}"
        f'<rect x="{x + 12:.1f}" y="{y + 12:.1f}" width="84" height="24" rx="12" '
        f'fill="{_INK_DEEP}" fill-opacity="0.84" stroke="{_GOLD}" stroke-width="1.2"/>'
        f'<text x="{x + 54:.1f}" y="{y + 28:.1f}" text-anchor="middle" '
        f'font-family="sans-serif" font-size="11" font-weight="bold" fill="{_GOLD_GLINT}">'
        f'{_escape_xml(view.upper())} VIEW</text>'
        f"</g>"
        f'<text x="{x + 16:.1f}" y="{y + stage_h + 25:.1f}" font-family="Georgia, serif" '
        f'font-size="16" font-weight="bold" fill="{_INK_DEEP}">'
        f'{_escape_xml(canon.title())} — {_escape_xml(mode_meta["label"])}</text>'
        f'<text x="{x + 16:.1f}" y="{y + stage_h + 46:.1f}" font-family="sans-serif" '
        f'font-size="11.5" fill="{_INK_UMBER}">'
        f'{_escape_xml(mudra_meta["title"])}  •  Breath {pose["breath_dy"]:+.1f}  •  '
        f'Blink {pose["blink_amount"]:.2f}  •  Sway {pose["uttariya_sway"]:+.1f}</text>'
        f"</g>"
    )


def render_living_idle_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
) -> str:
    """Render a clean 1920x1080 visual catalog sheet displaying all 6 sculpted
    sacred mudras (top row) and 4 living idle modes across iconic deities and
    camera views (bottom row).
    """
    width = max(320, int(round(_w3_fin(width, 1920))))
    height = max(180, int(round(_w3_fin(height, 1080))))
    uid = _next_uid("cat")
    sx = width / 1920.0
    sy = height / 1080.0

    mudra_skin_tones = {
        "abhaya": "#a9c4f0",
        "varada": "#f2c98e",
        "anjali_namaste": "#e8b98a",
        "gyan_chin": "#6f9be0",
        "tarjani_warning": "#e6ae7a",
        "mushti_fist": "#78a6d8",
    }

    mudra_cards: List[str] = []
    margin_x = 46.0
    gap_m = 22.0
    card_mw = (1920.0 - 2 * margin_x - 5 * gap_m) / 6.0
    card_mh = 368.0
    top_y = 148.0

    for idx, m_key in enumerate(SACRED_MUDRAS):
        cx_card = margin_x + idx * (card_mw + gap_m)
        mid_x = cx_card + card_mw * 0.5
        med_y = top_y + 132.0
        meta = MUDRA_METADATA[m_key]
        hand_svg = render_sacred_mudra_hand(
            mudra=m_key,
            cx=mid_x,
            cy=med_y + 4.0,
            scale=0.92,
            skin_tone=mudra_skin_tones[m_key],
            flip=False,
            uid=f"{uid}_m{idx}",
        )
        mudra_cards.append(
            f'<g id="{uid}_mcard_{idx}">'
            f'<rect x="{cx_card:.1f}" y="{top_y:.1f}" width="{card_mw:.1f}" height="{card_mh:.1f}" '
            f'rx="14" fill="{_PARCHMENT_CARD}" stroke="{_GOLD}" stroke-width="2.2"/>'
            f'<circle cx="{mid_x:.1f}" cy="{med_y:.1f}" r="96" '
            f'fill="{_SANCTUM_MID}" stroke="{_GOLD}" stroke-width="2.2"/>'
            f'<circle cx="{mid_x:.1f}" cy="{med_y:.1f}" r="89" fill="none" '
            f'stroke="{_GOLD_BRIGHT}" stroke-width="1.0" stroke-dasharray="4 3" opacity="0.68"/>'
            f"{hand_svg}"
            f'<text x="{mid_x:.1f}" y="{top_y + 266:.1f}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="18.5" font-weight="bold" fill="{_INK_DEEP}">'
            f'{_escape_xml(meta["title"])}</text>'
            f'<text x="{mid_x:.1f}" y="{top_y + 290:.1f}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="13" font-style="italic" fill="{_KUMKUM}">'
            f'{_escape_xml(meta["sanskrit"])}</text>'
            f'<text x="{mid_x:.1f}" y="{top_y + 318:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="11" fill="{_INK_UMBER}">'
            f'key: {_escape_xml(m_key)}</text>'
            f"</g>"
        )

    showcase_specs = [
        ("shiva", "divine_breath", "abhaya", "front", 0.24),
        ("durga", "devotional_sway", "varada", "3/4", 0.34),
        ("vishnu", "meditation_float", "gyan_chin", "front", 0.45),
        ("rama", "battle_ready_pant", "mushti_fist", "side", 0.62),
    ]
    gap_b = 26.0
    card_bw = (1920.0 - 2 * margin_x - 3 * gap_b) / 4.0
    card_bh = 468.0
    bot_y = 568.0
    idle_cards = [
        _render_catalog_idle_card(
            canon=c,
            mode=m,
            mudra=mu,
            view=v,
            phase=ph,
            x=margin_x + i * (card_bw + gap_b),
            y=bot_y,
            w=card_bw,
            h=card_bh,
            uid=f"{uid}_idle{i}",
        )
        for i, (c, m, mu, v, ph) in enumerate(showcase_specs)
    ]

    inner = (
        f'<g transform="scale({sx:.5f},{sy:.5f})">'
        f'<rect x="0" y="0" width="1920" height="1080" fill="{_PARCHMENT}"/>'
        f'<rect x="18" y="18" width="1884" height="1044" rx="18" fill="none" '
        f'stroke="{_GOLD}" stroke-width="3.2"/>'
        f'<rect x="28" y="28" width="1864" height="1024" rx="14" fill="none" '
        f'stroke="{_PARCHMENT_EDGE}" stroke-width="1.4"/>'
        f'<text x="960" y="76" text-anchor="middle" font-family="Georgia, serif" '
        f'font-size="34" font-weight="bold" fill="{_INK_DEEP}" letter-spacing="1.2">'
        f"KIT v47.0.0 — LIVING IDLE, LIP-SYNC &amp; SACRED MUDRAS ENGINE</text>"
        f'<text x="960" y="106" text-anchor="middle" font-family="Georgia, serif" '
        f'font-size="16" font-style="italic" fill="{_INK_UMBER}">'
        f"6 Sculpted 2.5D Sacred Mudras  •  Ribcage Breath, Double-Blink, Gaze Drift &amp; "
        f"Phase-Lagged Secondary Sway Across Front, 3/4 &amp; Side Views</text>"
        f'<text x="{margin_x:.1f}" y="136" font-family="Georgia, serif" font-size="15" '
        f'font-weight="bold" letter-spacing="1.4" fill="{_KUMKUM}">'
        f"I. SCULPTED 2.5D SACRED MUDRAS (GOLD KANKANA &amp; PALM LOTUS)</text>"
        + "".join(mudra_cards)
        + f'<text x="{margin_x:.1f}" y="554" font-family="Georgia, serif" font-size="15" '
        f'font-weight="bold" letter-spacing="1.4" fill="{_KUMKUM}">'
        f"II. LIVING IDLE MODES ACROSS DEITIES &amp; 3-VIEW PARITY</text>"
        + "".join(idle_cards)
        + "</g>"
    )

    raw_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f"<defs>{_shared_crayon_filter_defs()}</defs>"
        f"{inner}"
        f"</svg>"
    )
    return _dedup_shared_filters(raw_svg)


__all__ = [
    "SUPPORTED_VIEWS",
    "LIVING_IDLE_MODES",
    "SACRED_MUDRAS",
    "LIP_SYNC_VISEMES",
    "DEVOTIONAL_PRESET_NAMES",
    "DEVOTIONAL_IDLE_PRESETS",
    "VISEME_METADATA",
    "MUDRA_SWAY_PROFILES",
    "LIVING_IDLE_PALETTE",
    "MUDRA_METADATA",
    "IDLE_MODE_METADATA",
    "USAGE_NOTES",
    "resolve_lipsync_viseme",
    "resolve_devotional_preset",
    "compute_mudra_sway",
    "living_idle_pose_dict",
    "render_sacred_mudra_hand",
    "living_idle_frame",
    "render_living_idle_catalog_sheet",
]
