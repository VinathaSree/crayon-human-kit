"""vahana_motion.py: Multi-view articulated mount (vahana) locomotion & synchronized rider-vahana
combat staging engine for kit_v27.0.0_fluid_combat_and_pose_dynamics_studio (2.5D cut-paper crayon style).

Provides:
1. Quadruped Locomotion (`animate_quadruped`):
   Articulated walk, trot, march, gallop, and heroic charge cycles for
   `simha` (lion / narasimhi), `nandi` (bull), `airavata` (elephant), and `mahisha` (buffalo)
   with seamless merged cut-paper silhouettes (zero hip/shoulder seams), phase-offset 4-leg
   kinematics, spine pitch/flex, dynamic ground contact shadow scaling, hoof/paw dust puffs on
   impact, tail whip, and phase-lagged tassel/bell physics.
2. Avian Flight & Wingbeat (`animate_bird`):
   Dynamic side-view wingbeat, soar, glide, and dive cycles for
   `garuda`, `hamsa`, and `peacock` (`mayura`) with figure-8 articulated wing elevation/compression
   (forward-swept power downstroke + tucked recovery upstroke, zero tail collision), counter-phase
   body lift/drop, tail-feather spread, and crisp aerodynamic wind streaks.
3. Synced Rider Integration (`mounted_motion_frame`):
   Places a deity or human rider onto the moving saddle anchor with counter-phase saddle bounce,
   heroic forward lean coupled to mount pitch/speed, and synchronized hair/sari/jewel trail.
"""

import inspect
import itertools
import math
import os
import re
import sys

_RIDER_UID_SEQ = itertools.count(1)


def _safe_phase(phase, default=0.0):
    try:
        p = float(phase)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(p):
        return float(default)
    return p % 1.0


def _safe_num(val, default=0.0):
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    return v if math.isfinite(v) else float(default)


def _safe_scale(val, default=1.0, min_scale=0.05):
    try:
        v = float(val)
    except (TypeError, ValueError):
        d = float(default)
        return max(float(min_scale), d if (math.isfinite(d) and d > 0.0) else 1.0)
    if not (math.isfinite(v) and v > 0.0):
        d = float(default)
        return max(float(min_scale), d if (math.isfinite(d) and d > 0.0) else 1.0)
    return max(float(min_scale), v)

_KIT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _KIT_DIR not in sys.path:
    sys.path.insert(0, _KIT_DIR)

import anim
import crayon_human as ch
from crayon_human import GOLD, GOLD_D, RED
from myth_gods import mix
import myth_shakti as sh
import myth_vahana as vh
import birdseye_projection_core as bpc
from myth_vahana import (
    INK,
    U,
    blob,
    cl,
    cloth,
    eye,
    hoofp,
    lpaw,
    part,
    paw,
    toes,
    tube,
    _lsh,
    _nid,
    _sun_rim,
)

# ---------------------------------------------------------------------------
# Species registries & gait presets
# ---------------------------------------------------------------------------
MAX_DUST_SCALE = 0.65  # Hard ceiling so hoof/paw contact dust keeps legs & hooves crisp
QUADRUPED_SPECIES = ("simha", "lion", "narasimhi", "nandi", "airavata", "mahisha", "ashva", "horse", "mesha", "ram", "kurma", "tortoise", "turtle")
BIRD_SPECIES = ("garuda", "hamsa", "peacock", "mayura", "uluka", "owl")
AQUATIC_SPECIES = ("makara", "crocodile", "sea_monster")

# ---------------------------------------------------------------------------
# Canonical Mount-to-Rider Scaling Rules (kit_v14.0.0)
# Exact anatomical scale multipliers relative to a 1.0 rider
# ---------------------------------------------------------------------------
MOUNT_SCALE_RULES = {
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
    "uluka": 1.06,
    "kurma": 1.18,
}

_MOUNT_SCALE_ALIASES = {
    "lion": "simha",
    "durga_lion": "simha",
    "narasimhi": "simha",
    "elephant": "airavata",
    "bull": "nandi",
    "eagle": "garuda",
    "boar": "varaha",
    "varahi_boar": "varaha",
    "buffalo": "mahisha",
    "horse": "ashva",
    "stallion": "ashva",
    "ratha": "ashva",
    "chariot": "ashva",
    "surya_ratha": "ashva",
    "peacock": "mayura",
    "swan": "hamsa",
    "pushpaka": "hamsa",
    "vimana": "hamsa",
    "pushpaka_vimana": "hamsa",
    "crocodile": "makara",
    "sea_monster": "makara",
    "ram": "mesha",
    "mouse": "mushika",
    "rat": "mushika",
    "owl": "uluka",
    "lakshmi_owl": "uluka",
    "tortoise": "kurma",
    "turtle": "kurma",
}

# Native local-coordinate saddle heights (px at scale=1.0) used to keep visual
# mount-to-rider proportions strictly consistent with MOUNT_SCALE_RULES across
# mounts authored at different coordinate heights (e.g., Varaha 338px vs Airavata 512px).
_MOUNT_NATIVE_HEIGHTS = {
    "simha": 383.0,
    "airavata": 512.0,
    "nandi": 406.0,
    "garuda": 383.0,
    "varaha": 338.0,
    "mahisha": 394.0,
    "ashva": 380.0,
    "mayura": 371.0,
    "hamsa": 368.0,
    "makara": 300.0,
    "mesha": 397.0,
    "mushika": 340.0,
    "uluka": 360.0,
    "kurma": 390.0,
}

_FIGURE_TO_MOUNT_COORD_BASE = 1.72


def compute_mount_scale(species, rider_scale=1.0):
    """Return canonical anatomical mount scale relative to `rider_scale` using MOUNT_SCALE_RULES."""
    sp_raw = str(species).lower().strip()
    canon = _MOUNT_SCALE_ALIASES.get(sp_raw, sp_raw)
    mult = MOUNT_SCALE_RULES.get(canon, 1.20)
    safe_rs = max(0.05, _safe_scale(rider_scale, 1.0))
    return round(safe_rs * mult, 4)


def _mount_coord_norm(species):
    """Coordinate-space normalization factor converting MOUNT_SCALE_RULES into SVG mount_scale/rider_scale."""
    sp_raw = str(species).lower().strip()
    canon = _MOUNT_SCALE_ALIASES.get(sp_raw, sp_raw)
    native_h = _MOUNT_NATIVE_HEIGHTS.get(canon, 380.0)
    return _FIGURE_TO_MOUNT_COORD_BASE * (380.0 / native_h)


def _effective_mount_ratio(species):
    """Effective SVG scale ratio (mount_scale / rider_scale) honoring MOUNT_SCALE_RULES."""
    return compute_mount_scale(species, 1.0) * _mount_coord_norm(species)

GAIT_SPECS = {
    "walk": dict(
        phases=(0.00, 0.50, 0.25, 0.75),
        stance_frac=0.62,
        stride_x=68.0,
        lift_y=46.0,
        bob_amp=9.0,
        pitch_amp=2.6,
        pitch_bias=0.0,
        speed=0.45,
        dust_scale=0.68,
    ),
    "march": dict(
        phases=(0.00, 0.50, 0.25, 0.75),
        stance_frac=0.64,
        stride_x=68.0,
        lift_y=48.0,
        bob_amp=11.0,
        pitch_amp=2.8,
        pitch_bias=-0.6,
        speed=0.48,
        dust_scale=0.92,
    ),
    "trot": dict(
        phases=(0.00, 0.50, 0.50, 0.00),
        stance_frac=0.46,
        stride_x=104.0,
        lift_y=76.0,
        bob_amp=18.0,
        pitch_amp=4.5,
        pitch_bias=-1.5,
        speed=0.80,
        dust_scale=0.95,
    ),
    "gallop": dict(
        phases=(0.00, 0.14, 0.52, 0.66),
        stance_frac=0.34,
        stride_x=148.0,
        lift_y=114.0,
        bob_amp=34.0,
        pitch_amp=10.5,
        pitch_bias=-2.5,
        speed=1.35,
        dust_scale=1.22,
    ),
    "charge": dict(
        phases=(0.00, 0.12, 0.48, 0.60),
        stance_frac=0.30,
        stride_x=166.0,
        lift_y=128.0,
        bob_amp=42.0,
        pitch_amp=12.5,
        pitch_bias=-3.5,
        speed=1.55,
        dust_scale=1.38,
    ),
    "pounce_maul": dict(
        phases=(0.00, 0.10, 0.46, 0.56),
        stance_frac=0.28,
        stride_x=176.0,
        lift_y=142.0,
        bob_amp=48.0,
        pitch_amp=14.0,
        pitch_bias=-10.0,
        speed=1.68,
        dust_scale=1.55,
    ),
    "tusk_charge": dict(
        phases=(0.00, 0.18, 0.50, 0.68),
        stance_frac=0.36,
        stride_x=148.0,
        lift_y=96.0,
        bob_amp=28.0,
        pitch_amp=8.0,
        pitch_bias=-3.2,
        speed=1.46,
        dust_scale=1.58,
    ),
    "horn_charge": dict(
        phases=(0.00, 0.14, 0.48, 0.62),
        stance_frac=0.32,
        stride_x=154.0,
        lift_y=110.0,
        bob_amp=34.0,
        pitch_amp=10.0,
        pitch_bias=-3.0,
        speed=1.50,
        dust_scale=1.48,
    ),
    "parade_gallop": dict(
        phases=(0.00, 0.18, 0.50, 0.68),
        stance_frac=0.38,
        stride_x=136.0,
        lift_y=142.0,
        bob_amp=26.0,
        pitch_amp=8.5,
        pitch_bias=-4.2,
        speed=1.22,
        dust_scale=1.18,
    ),
    "scurry": dict(
        phases=(0.00, 0.25, 0.50, 0.75),
        stance_frac=0.44,
        stride_x=96.0,
        lift_y=52.0,
        bob_amp=10.5,
        pitch_amp=3.8,
        pitch_bias=-2.2,
        speed=1.12,
        dust_scale=0.82,
    ),
    "hop": dict(
        phases=(0.00, 0.06, 0.48, 0.54),
        stance_frac=0.32,
        stride_x=128.0,
        lift_y=118.0,
        bob_amp=36.0,
        pitch_amp=11.0,
        pitch_bias=-3.5,
        speed=1.25,
        dust_scale=0.96,
    ),
    "bounding_leap": dict(
        phases=(0.00, 0.08, 0.48, 0.56),
        stance_frac=0.30,
        stride_x=148.0,
        lift_y=138.0,
        bob_amp=42.0,
        pitch_amp=12.5,
        pitch_bias=-4.2,
        speed=1.38,
        dust_scale=1.18,
    ),
    "fiery_trot": dict(
        phases=(0.00, 0.50, 0.50, 0.00),
        stance_frac=0.44,
        stride_x=114.0,
        lift_y=86.0,
        bob_amp=22.0,
        pitch_amp=5.8,
        pitch_bias=-2.2,
        speed=0.96,
        dust_scale=1.12,
    ),
    "ram_charge": dict(
        phases=(0.00, 0.08, 0.46, 0.54),
        stance_frac=0.28,
        stride_x=160.0,
        lift_y=144.0,
        bob_amp=44.0,
        pitch_amp=13.5,
        pitch_bias=-4.8,
        speed=1.52,
        dust_scale=1.34,
    ),
    "sacred_stride": dict(
        phases=(0.00, 0.50, 0.25, 0.75),
        stance_frac=0.72,
        stride_x=54.0,
        lift_y=28.0,
        bob_amp=7.5,
        pitch_amp=2.2,
        pitch_bias=-0.4,
        speed=0.38,
        dust_scale=0.58,
    ),
}

FLIGHT_SPECS = {
    "wingbeat": dict(
        lift_amp=46.0,
        pitch_amp=7.5,
        pitch_bias=10.0,
        fig8_x=38.0,
        tail_spread_base=1.04,
        tail_spread_amp=0.38,
        wind_intensity=1.08,
        speed=1.30,
        tip_lag_phase=0.15,
        bank_amp=4.4,
        buoyancy_amp=7.5,
    ),
    "flap": dict(
        lift_amp=48.0,
        pitch_amp=7.8,
        pitch_bias=8.5,
        fig8_x=40.0,
        tail_spread_base=1.06,
        tail_spread_amp=0.40,
        wind_intensity=1.12,
        speed=1.34,
        tip_lag_phase=0.15,
        bank_amp=4.6,
        buoyancy_amp=8.0,
    ),
    "soar": dict(
        lift_amp=14.0,
        pitch_amp=2.6,
        pitch_bias=6.5,
        fig8_x=12.0,
        tail_spread_base=1.22,
        tail_spread_amp=0.14,
        wind_intensity=0.90,
        speed=1.12,
        tip_lag_phase=0.13,
        bank_amp=5.8,
        buoyancy_amp=20.0,
    ),
    "glide": dict(
        lift_amp=12.0,
        pitch_amp=2.2,
        pitch_bias=5.5,
        fig8_x=10.0,
        tail_spread_base=1.20,
        tail_spread_amp=0.12,
        wind_intensity=0.86,
        speed=1.08,
        tip_lag_phase=0.14,
        bank_amp=6.2,
        buoyancy_amp=18.5,
    ),
    "swoop": dict(
        lift_amp=26.0,
        pitch_amp=5.8,
        pitch_bias=16.5,
        fig8_x=32.0,
        tail_spread_base=1.24,
        tail_spread_amp=0.34,
        wind_intensity=1.54,
        speed=1.62,
        tip_lag_phase=0.16,
        bank_amp=8.6,
        buoyancy_amp=10.5,
    ),
    "dive": dict(
        lift_amp=16.0,
        pitch_amp=3.8,
        pitch_bias=23.0,
        fig8_x=18.0,
        tail_spread_base=0.82,
        tail_spread_amp=0.16,
        wind_intensity=1.48,
        speed=1.65,
        tip_lag_phase=0.17,
        bank_amp=7.4,
        buoyancy_amp=6.0,
    ),
    "dive_strike": dict(
        lift_amp=22.0,
        pitch_amp=5.2,
        pitch_bias=18.0,
        fig8_x=28.0,
        tail_spread_base=1.14,
        tail_spread_amp=0.28,
        wind_intensity=1.62,
        speed=1.74,
        tip_lag_phase=0.17,
        bank_amp=8.2,
        buoyancy_amp=8.5,
    ),
    "aerial_lance": dict(
        lift_amp=26.0,
        pitch_amp=5.5,
        pitch_bias=14.0,
        fig8_x=26.0,
        tail_spread_base=1.20,
        tail_spread_amp=0.30,
        wind_intensity=1.44,
        speed=1.55,
        tip_lag_phase=0.16,
        bank_amp=7.6,
        buoyancy_amp=9.0,
    ),
    "hover": dict(
        lift_amp=30.0,
        pitch_amp=4.2,
        pitch_bias=3.5,
        fig8_x=28.0,
        tail_spread_base=1.32,
        tail_spread_amp=0.26,
        wind_intensity=0.98,
        speed=0.88,
        tip_lag_phase=0.15,
        bank_amp=3.4,
        buoyancy_amp=12.5,
    ),
    "hover_glide": dict(
        lift_amp=24.0,
        pitch_amp=3.4,
        pitch_bias=3.0,
        fig8_x=22.0,
        tail_spread_base=1.28,
        tail_spread_amp=0.22,
        wind_intensity=0.92,
        speed=0.84,
        tip_lag_phase=0.14,
        bank_amp=4.2,
        buoyancy_amp=15.0,
    ),
    "strut": dict(
        lift_amp=8.0,
        pitch_amp=2.6,
        pitch_bias=-2.0,
        fig8_x=6.0,
        tail_spread_base=1.18,
        tail_spread_amp=0.16,
        wind_intensity=0.15,
        speed=0.52,
        tip_lag_phase=0.12,
        bank_amp=1.5,
        buoyancy_amp=0.0,
    ),
    "tail_fan": dict(
        lift_amp=6.0,
        pitch_amp=2.0,
        pitch_bias=-3.5,
        fig8_x=5.0,
        tail_spread_base=1.62,
        tail_spread_amp=0.22,
        wind_intensity=0.22,
        speed=0.42,
        tip_lag_phase=0.12,
        bank_amp=1.2,
        buoyancy_amp=0.0,
    ),
    "tail_flourish": dict(
        lift_amp=7.0,
        pitch_amp=2.4,
        pitch_bias=-3.5,
        fig8_x=6.0,
        tail_spread_base=1.68,
        tail_spread_amp=0.26,
        wind_intensity=0.25,
        speed=0.45,
        tip_lag_phase=0.12,
        bank_amp=1.4,
        buoyancy_amp=0.0,
    ),
    "low_glide": dict(
        lift_amp=14.0,
        pitch_amp=3.2,
        pitch_bias=4.5,
        fig8_x=14.0,
        tail_spread_base=1.36,
        tail_spread_amp=0.18,
        wind_intensity=1.12,
        speed=1.24,
        tip_lag_phase=0.14,
        bank_amp=7.2,
        buoyancy_amp=16.5,
    ),
    "water_glide": dict(
        lift_amp=7.5,
        pitch_amp=1.8,
        pitch_bias=-1.2,
        fig8_x=6.0,
        tail_spread_base=1.08,
        tail_spread_amp=0.08,
        wind_intensity=0.42,
        speed=0.72,
        tip_lag_phase=0.12,
        bank_amp=2.2,
        buoyancy_amp=5.0,
    ),
    "aerial_takeoff": dict(
        lift_amp=48.0,
        pitch_amp=8.5,
        pitch_bias=-15.5,
        fig8_x=42.0,
        tail_spread_base=1.30,
        tail_spread_amp=0.36,
        wind_intensity=1.38,
        speed=1.42,
        tip_lag_phase=0.16,
        bank_amp=4.2,
        buoyancy_amp=9.0,
    ),
    "nocturnal_glide": dict(
        lift_amp=11.0,
        pitch_amp=2.0,
        pitch_bias=4.2,
        fig8_x=12.0,
        tail_spread_base=1.24,
        tail_spread_amp=0.12,
        wind_intensity=0.82,
        speed=1.02,
        tip_lag_phase=0.16,
        bank_amp=5.4,
        buoyancy_amp=19.0,
    ),
    "brake_flare": dict(
        lift_amp=26.0,
        pitch_amp=6.5,
        pitch_bias=-16.0,
        fig8_x=24.0,
        tail_spread_base=1.54,
        tail_spread_amp=0.28,
        wind_intensity=1.06,
        speed=0.72,
        tip_lag_phase=0.18,
        bank_amp=3.8,
        buoyancy_amp=14.0,
    ),
}

AQUATIC_SPECS = {
    "water_surge": dict(
        wave_amp=18.0,
        tail_amp=34.0,
        pitch_amp=5.2,
        speed=1.18,
        ripple_intensity=1.15,
    ),
    "swim": dict(
        wave_amp=14.0,
        tail_amp=28.0,
        pitch_amp=4.0,
        speed=0.95,
        ripple_intensity=1.00,
    ),
    "breach_surge": dict(
        wave_amp=24.0,
        tail_amp=40.0,
        pitch_amp=8.5,
        speed=1.35,
        ripple_intensity=1.35,
    ),
}

# ---------------------------------------------------------------------------
# Vahana Usage Notes: When to Use & When to Avoid Each Gait / Mounted Move
# ---------------------------------------------------------------------------
VAHANA_USAGE_NOTES = {
    "walk": {
        "when_to_use": "Calm processional entries, temple courtyards, exposition dialogue, and establishing shots of Simha, Nandi, Airavata, or Ashva.",
        "when_to_avoid": "Avoid during combat climaxes or chase cuts; low bob amplitude and 0.62 stance fraction read too relaxed for urgent action.",
    },
    "march": {
        "when_to_use": "Royal processions, ceremonial arrivals of Airavata or Nandi, and dignified heavy-mount advances with rhythmic footfall dust.",
        "when_to_avoid": "Avoid for agile feline/equine sprints or close-up combat impacts where high suspension and pitch flex are expected.",
    },
    "trot": {
        "when_to_use": "Purposeful mid-speed travel, patrol sequences, and transitional tracking shots bridging calm dialogue into battle.",
        "when_to_avoid": "Avoid when the rider is holding a long-draw bow or calm mudra; diagonal bounce creates steady vertical oscillation.",
    },
    "gallop": {
        "when_to_use": "High-speed pursuit, open-field travel for Simha or Ashva, and energetic side-view parallax tracking shots.",
        "when_to_avoid": "Avoid for Airavata in tight temple interiors or serene devotional portraits; wide stride_x and suspension lift overpower calm framing.",
    },
    "charge": {
        "when_to_use": "Heroic battle engagements, front/3-4 camera rushes (Nandi, Simha, Ashva, Mahisha), and momentum-building clash leads.",
        "when_to_avoid": "Avoid in static dialogue beats or crowded multi-character frames where heavy ground dust puffs obscure foreground props.",
    },
    "pounce_maul": {
        "when_to_use": "Peak feline strike beats (Durga on Simha / Narasimhi), mid-air claw-slash climaxes, and dramatic side/front attack poses.",
        "when_to_avoid": "Avoid as a looping travel cycle; the coiled hind-leg launch and raised forepaws are tuned for single-beat impact phrasing.",
    },
    "tusk_charge": {
        "when_to_use": "Indra on Airavata breaking enemy formations, seismic ground-shake entrances, and high-energy battle-trumpet peaks.",
        "when_to_avoid": "Avoid during peaceful darshan or slow royal processions; raised trumpet trunk and flared ears signal imminent combat.",
    },
    "horn_charge": {
        "when_to_use": "Nandi or Mahisha head-down battering rushes, duel openings, and heavy-impact 3/4 or front-view clashes.",
        "when_to_avoid": "Avoid when the rider needs an upright, calm silhouette; aggressive forward pitch tilts the saddle line.",
    },
    "parade_gallop": {
        "when_to_use": "Celebratory victory laps, festive chariot/stallion runs (Ashva), and elevated high-knee heroic entrances.",
        "when_to_avoid": "Avoid in gritty desperate combat beats; high lift_y reads ceremonial and buoyant rather than brutal.",
    },
    "wingbeat": {
        "when_to_use": "Active ascending flight, dynamic Garuda/Hamsa/Mayura/Uluka travel shots with multi-joint shoulder->wrist lead, 0.12-0.18 primary feather-tip phase lag, slotted downstroke separation, tucked upstroke folding, and warm-gold/parchment _avian_wind_trails.",
        "when_to_avoid": "Avoid in tight close-up headshots of the rider where sweeping primary feathers can crowd facial framing.",
    },
    "flap": {
        "when_to_use": "Full-power rhythmic wing strokes across Garuda, Hamsa, Mayura, and Uluka (front, 3/4, and side views) showcasing multi-joint wrist articulation, 0.15-cycle primary tip lag, and synced rider saddle pitch/banking.",
        "when_to_avoid": "Avoid during serene stationary meditation holds where glide, soar, or hover_glide reads calmer.",
    },
    "swoop": {
        "when_to_use": "Dynamic curved banking swoops for Garuda, Hamsa, Mayura, or Uluka with responsive tail-feather rudder flaring, high-banking rider roll lock, and layered warm-gold/parchment slipstream trails.",
        "when_to_avoid": "Avoid in slow courtyard walks or calm dialogue holds where banking tilt and swept dive pitch look overly aggressive.",
    },
    "soar": {
        "when_to_use": "Majestic high-altitude glides over clouds or Himalayas, peaceful Vishnu/Garuda or Saraswati/Hamsa vistas, and narration holds.",
        "when_to_avoid": "Avoid during rapid aerial dogfights; shallow dihedral undulation prioritizes grace over kinetic urgency.",
    },
    "glide": {
        "when_to_use": "Gentle descents, nocturnal Uluka approaches, and calm transitional aerial establishing shots.",
        "when_to_avoid": "Avoid for heavy takeoff or upward climb beats where visible power-downstroke lift is physically required.",
    },
    "dive": {
        "when_to_use": "Steep downward swoops from heaven to battlefield, sudden rescue drops, and high-speed vertical camera plunges.",
        "when_to_avoid": "Avoid in horizontal level-flight pans; steep +24 deg nose-down pitch looks unnatural without a descending trajectory.",
    },
    "dive_strike": {
        "when_to_use": "Garuda or Mayura aerial combat climaxes, talon-first swoop attacks, and synchronized rider weapon strikes from above.",
        "when_to_avoid": "Avoid for calm travel or non-combat divine arrivals; aggressive talon extension and high slipstream intensity signal attack.",
    },
    "aerial_lance": {
        "when_to_use": "Kartikeya on Mayura or Vishnu on Garuda lunging horizontally with Vel/Chakra/Gada across mid-air battle lanes.",
        "when_to_avoid": "Avoid for hovering stationary spells; forward-biased slipstream and thrust posture imply rapid horizontal velocity.",
    },
    "hover": {
        "when_to_use": "Divine mid-air appearances, blessing/boon moments, and stationary aerial confrontations with rhythmic golden downdraft rings.",
        "when_to_avoid": "Avoid during fast cross-screen chases; stationary downdraft rings anchor the vahana visually in one spot.",
    },
    "hover_glide": {
        "when_to_use": "Soft floating arrivals (Hamsa, Uluka, Garuda) while delivering dialogue or hovering beside a temple spire or mountain peak.",
        "when_to_avoid": "Avoid in high-intensity action cuts requiring strong directional momentum.",
    },
    "mounted_motion_frame": {
        "when_to_use": "v82 Track D synchronized rider + vahana locomotion across front, 3/4, side, high_angle_40, and birdseye_60 views with v80 Banarasi/Nauvari sari & kavacha armour saddle-lock cushions/howdah bolsters, pitch- and bank-compensated pelvis lock (zero float/clip, NaN/Inf-safe), multi-bell garland pendulum lag, primary feather-tip aero-lag + banking buoyancy, and capped hoof/paw contact dust (scale<=0.65).",
        "when_to_avoid": "Avoid when a full weapon-strike peak with combat action FX is needed; use mounted_combat_frame for strike choreography.",
    },
    "high_angle_40": {
        "when_to_use": "40-degree elevated overhead multi-vahana shots (Simha, Nandi, Airavata, Ashva, Mesha, Garuda, Hamsa, Mayura, Uluka) with foreshortened dorsal saddle lock, warm-ochre stride dust, and layered warm-gold slipstream ribbons.",
        "when_to_avoid": "Avoid for tight eye-level facial acting close-ups where front or 3/4 framing reads clearer.",
    },
    "birdseye_60": {
        "when_to_use": "60-degree high-overhead aerial swoops and battlefield traverses with pitch-damped rider lean lock, curling bilateral wingtip vortices, and projected altitude shadows.",
        "when_to_avoid": "Avoid for grounded side-profile dialogue or intimate shrine portraits.",
    },
    "strut": {
        "when_to_use": "Mayura proud courtyard strutting, Kartikeya ceremonial ground entrances, and royal arrival beats with alternating stepped feet and swaying iridescent train.",
        "when_to_avoid": "Avoid in high-altitude sky scenes or fast aerial chases; strut keeps feet grounded with minimal slipstream.",
    },
    "tail_fan": {
        "when_to_use": "Mayura dramatic shimmering tail-fan flourishes, divine reveal tableaux, and Kartikeya victory displays across front, 3/4, and side views.",
        "when_to_avoid": "Avoid during tight fast-travel tracking pans where a wide radial ocelli fan crowds adjacent characters.",
    },
    "tail_flourish": {
        "when_to_use": "Expressive Mayura iridescent plume shimmer peaks and dramatic pre-battle intimidation flourishes in front or 3/4 view.",
        "when_to_avoid": "Avoid during steep dives or high-speed horizontal sprints where folded aerodynamic tail feathers are expected.",
    },
    "low_glide": {
        "when_to_use": "Mayura low-altitude skimming glides above temple courtyards or forest clearings with wide swept wings, banking tilt, and ground-skimming shadow.",
        "when_to_avoid": "Avoid for stationary dialogue holds or vertical climbs where active power wingbeats are needed.",
    },
    "water_glide": {
        "when_to_use": "Hamsa serene water-glides with warm lotus-pond wake ripples and blooming lotus pads for Saraswati or Brahma devotional scenes across side, 3/4, and front views.",
        "when_to_avoid": "Avoid in cloud-sky aerial scenes or battle sequences; water ripples anchor Hamsa to a tranquil pond or river surface.",
    },
    "aerial_takeoff": {
        "when_to_use": "Hamsa ascending from sacred waters into flight with upward nose pitch, powerful downstrokes, water-mist spray, and golden lift slipstreams.",
        "when_to_avoid": "Avoid for calm floating holds or downward swoops; steep upward climb angle signals active launch.",
    },
    "scurry": {
        "when_to_use": "Mushika nimble rapid scurrying across temple floors or forest paths with agile 4-beat patter, whisker/ear liveliness, and sinuous tail balance wave.",
        "when_to_avoid": "Avoid for slow solemn processions or large heavy mounts; rapid high-frequency footfall is tuned for nimble rodent agility.",
    },
    "hop": {
        "when_to_use": "Mushika playful bounding hops over obstacles with coiled hind launch, mid-air tucked forepaws, sinusoidal tail counterbalance, and landing dust puffs.",
        "when_to_avoid": "Avoid during still devotional portraits where large vertical hop arcs move the rider rapidly up and down.",
    },
    "bounding_leap": {
        "when_to_use": "Mesha (Agni's ram) springy mountain-ram bounding leaps and horn-headbutt arcs across front, 3/4, and side views with coiled leg tuck, warm-gold horn-arc sweep lines, swaying temple bells, and fiery hoof-strike sparks.",
        "when_to_avoid": "Avoid during quiet yajna rituals or static shrine darshan where aerial suspension and hoof embers read too kinetic.",
    },
    "ram_charge": {
        "when_to_use": "Mesha high-energy springy ram charge and horn-headbutt arc across front, 3/4, and side views with coiled spring compression, forward horn-butt sweep arcs, 4-bell ceremonial chime sway, and fiery hoof sparks.",
        "when_to_avoid": "Avoid during calm shrine exposition or serene yajna chants; aggressive headbutt pitch signals battle momentum.",
    },
    "fiery_trot": {
        "when_to_use": "Mesha purposeful fiery hoof-strike trot for Agni travel, desert/mountain marches, and ceremonial fire-god arrivals with rhythmic ember puffs and bell sway.",
        "when_to_avoid": "Avoid for aquatic or serene nocturnal scenes where warm hoof embers conflict with calm ambient mood.",
    },
    "sacred_stride": {
        "when_to_use": "Kurma (cosmic sacred tortoise) steady grounded 4-beat tortoise stride across front, 3/4, and side views with gentle hexagonal-carapace bob, lotus-rimmed padma-pitha stability, and locked dome-apex rider synchronization.",
        "when_to_avoid": "Avoid for frantic chase cuts or high-speed cavalry dashes; deliberate 0.72 stance fraction emphasizes cosmic steadiness.",
    },
    "kurma": {
        "when_to_use": "Sacred Kurma cosmic tortoise multi-view locomotion (front, 3/4, side) for Samudra Manthan, Yamuna/Vishnu journeys, and solemn foundation scenes with warm-amber & warm-sage-jade scutes and gentle carapace bob.",
        "when_to_avoid": "Avoid for rapid airborne swoops or aggressive battle leaps.",
    },
    "water_surge": {
        "when_to_use": "Makara (Varuna/Ganga's aquatic mount) sinuous undulating aquatic surge across front, 3/4, and side views with layered warm-jade & parchment wake ripples (zero cold cyan), curling bow-wave spray, paddling webbed feet, and swishing 3-lobed tail fin.",
        "when_to_avoid": "Avoid on dry desert/mountain terrain where undulating water-surge wake crests break ground grounding.",
    },
    "breach_surge": {
        "when_to_use": "Dramatic cresting Makara surges for Varuna battle entrances or sacred river swells with high wave-pitch undulation and wide 3-lobed tail sweep.",
        "when_to_avoid": "Avoid during calm river-ferry exposition where gentle swim or water_surge keeps rider posture steadier.",
    },
    "nocturnal_glide": {
        "when_to_use": "Uluka (Lakshmi's owl) silent nocturnal wing-glide across front, 3/4, and side views with soft primary feather-tip lag and gyroscopic head stabilization.",
        "when_to_avoid": "Avoid during frantic aerial battles where stealthy silent gliding underplays combat urgency.",
    },
    "brake_flare": {
        "when_to_use": "Uluka silent nocturnal landing brake flare for Lakshmi arrivals with nose-up cupped wings, fanned barred rudder tail, reaching talons, soft tip lag, and stabilized owl head.",
        "when_to_avoid": "Avoid for sustained high-speed cross-screen flight; steep air-brake posture signals imminent touchdown.",
    },
    "mounted_combat_frame": {
        "when_to_use": "Heroic deity-on-vahana attack climaxes (Simha pounce, Garuda dive_strike, Airavata tusk_charge, Mayura aerial_lance, Mahisha thunderous charge) across side, 3/4, front, and aerial views.",
        "when_to_avoid": "Avoid for calm narrative exposition or static devotional tableaux where combat FX arcs and aggressive rider lean break serenity.",
    },
    "aerial_34": {
        "when_to_use": "Pushpaka-style high-altitude 3/4 aerial flight for Garuda, Hamsa, Mayura, Uluka, and cloud-walking Airavata with foreshortened wing-back depth, primary feather-tip aero-flex, sunlit cloud-deck layers, crisp wind contrails, and elevated rider-on-saddle lock.",
        "when_to_avoid": "Avoid in indoor temple interiors or grounded courtyard dialogue scenes where sunlit cloud decks and high-altitude contrails conflict with earthbound staging.",
    },
    "bird_eye": {
        "when_to_use": "True bird's-eye / top-down dorsal soaring vistas (view='birdseye', 'bird_eye', or 'top_down') for Garuda, Hamsa, Mayura, and Uluka: full sculpted bilateral dorsal wingspan with 3-tier layered covert feathers and aero-flexing slotted primary tips, fanned rudder tail-feather spread, dynamic banking roll asymmetry during turns, ground-projected avian soaring shadow below, swirling thermal wind-stream trails, and optional dorsal saddle lock.",
        "when_to_avoid": "Avoid for intimate facial expression close-ups of the rider or ground-level melee clashes where eye-level front/3-4 framing reads clearer.",
    },
    "birdseye": {
        "when_to_use": "Canonical alias for 'bird_eye' / 'top_down' overhead dorsal soaring flight across Garuda, Hamsa, Mayura, and Uluka with sculpted layered covert wings, flexing primary tips, fanned tail spread, banking roll asymmetry, ground-projected soaring shadow, and swirling thermal wind-stream trails.",
        "when_to_avoid": "Avoid when a side-profile silhouette or low-angle heroic upward look is required.",
    },
    "top_down": {
        "when_to_use": "Overhead dorsal camera angle (alias of 'bird_eye' / 'birdseye') for sweeping aerial travel, thermal circling, and battlefield flyovers with ground-projected soaring shadows and thermal wind trails.",
        "when_to_avoid": "Avoid for ground-level dialogue exchanges or indoor temple shrine close-ups.",
    },
    "high_bank_soar": {
        "when_to_use": "Dramatic high-altitude banking turns and sweeping sky-cinema maneuvers with steep wing roll, strong upward primary feather-tip aero-flex, sweeping banked contrails, and bank-locked rider tilt.",
        "when_to_avoid": "Avoid for still devotional blessings or slow horizontal walking cycles where aggressive banking roll disrupts calm symmetry.",
    },
    "airavata_cloud_walk": {
        "when_to_use": "Indra riding Airavata across sunlit golden cumulus cloud-decks in aerial_34, bird_eye, or high_bank_soar views with cloud-puff footstep bursts and warm golden sky contrails.",
        "when_to_avoid": "Avoid on dry battlefield terrain where standard earth-dust march or tusk_charge in side/3-4/front views provides grounded weight.",
    },
    "high_angle_40": {
        "when_to_use": "Unified 40-deg high-angle overhead camera across all 19+ Vahanas (Avian, Quadruped, Aquatic/Serpentine) via birdseye_projection_core, preserving strong dorsal/horn/tusk/wingspan readability with grounded altitude shadows and generic rider-on-saddle lock.",
        "when_to_avoid": "Avoid for eye-level dialogue close-ups where frontal facial expression is the primary focus.",
    },
    "birdseye_60": {
        "when_to_use": "Unified 60-deg steep bird's-eye overhead camera across all 19+ Vahanas (Garuda, Hamsa, Mayura, Uluka, Nandi, Simha, Airavata, Ashva, Mushika, Varaha, Mesha, Mahisha, Makara, Kurma, etc.) with full swept wingspans, zari jhul saddle-cloths, sinusoidal aquatic waves, altitude shadows (bpc.project_altitude_shadow), and generic rider-on-saddle lock.",
        "when_to_avoid": "Avoid when a low-angle heroic silhouette or side-profile parallax pan is required.",
    },
    "overhead_rider_lock": {
        "when_to_use": "Compositing ANY deity or crayon_human.Figure onto ANY overhead Vahana saddle at 40-60 deg via mount_with_rider() or mounted_motion_frame() with view='high_angle_40' | 'birdseye_60' or camera_pitch_deg, including pitch-matched foreshortening, bank sync, and bpc.project_altitude_shadow.",
        "when_to_avoid": "Avoid overriding seat_world manually; let mount_with_rider / mounted_motion_frame lock directly to the 3D-projected dorsal saddle anchor.",
    },
    "track_d_v64_locomotion": {
        "when_to_use": "All multi-view (front, 3/4, side) quadruped (Simha, Nandi, Airavata, Ashva) and avian (Garuda, Hamsa, Mayura, Uluka) travel/swoop shots requiring crisp leg articulation with capped dust (scale<=0.65), shoulder/hip weight-transfer sway, multi-joint wing flaps with feather-tip lag + tail spread + banking buoyancy, and pelvis-locked rider sync.",
        "when_to_avoid": "Avoid overriding MAX_DUST_SCALE above 0.65 or detaching rider_anchor from world_seat(), which degrades leg clarity and saddle lock.",
    },
}
USAGE_NOTES = VAHANA_USAGE_NOTES


# ---------------------------------------------------------------------------
# AnimatedMount container (drop-in compatible with myth_vahana.Mount & scene())
# ---------------------------------------------------------------------------
class AnimatedMount:
    """Scene-compatible animated mount object with dynamic seat anchor & motion metadata."""

    def __init__(
        self,
        name,
        svg_body,
        seat,
        *,
        ground_shadow="",
        fx_back="",
        fx_front="",
        fg_body="",
        phase=0.0,
        mode="gallop",
        pitch=0.0,
        bob=0.0,
        bounce_vel=0.0,
        lift_frac=0.0,
        speed=1.0,
        foot_impacts=None,
        bank_roll=0.0,
    ):
        self.name = name
        self.svg_body = svg_body
        self.seat = (_safe_num(seat[0], 0.0), _safe_num(seat[1], 0.0))
        self.ground_shadow = ground_shadow
        self.fx_back = fx_back
        self.fx_front = fx_front
        self.fg_body = fg_body
        self.phase = _safe_phase(phase, 0.0)
        self.mode = mode
        self.pitch = _safe_num(pitch, 0.0)
        self.bob = _safe_num(bob, 0.0)
        self.bounce_vel = _safe_num(bounce_vel, 0.0)
        self.lift_frac = _safe_num(lift_frac, 0.0)
        self.speed = _safe_num(speed, 1.0)
        self.foot_impacts = list(foot_impacts or [])
        self.bank_roll = _safe_num(bank_roll, 0.0)
        self.px = 0.0
        self.py = 0.0
        self.ps = 1.0
        self.pf = False

    def place(self, x, y, scale=1.0, flip=False):
        self.px = _safe_num(x, 0.0)
        self.py = _safe_num(y, 0.0)
        self.ps = _safe_scale(scale, 1.0)
        self.pf = bool(flip)
        return self

    def world_seat(self):
        sx, sy = self.seat
        dir_sign = -1.0 if self.pf else 1.0
        return (self.px + dir_sign * sx * self.ps, self.py + sy * self.ps)

    @property
    def metadata(self):
        return dict(
            name=self.name,
            phase=self.phase,
            mode=self.mode,
            pitch=self.pitch,
            bank_roll=self.bank_roll,
            bob=self.bob,
            bounce_vel=self.bounce_vel,
            lift_frac=self.lift_frac,
            speed=self.speed,
            seat_local=self.seat,
            seat_world=self.world_seat(),
            foot_impacts=self.foot_impacts,
        )

    def svg_back_layer(self):
        """Render mount background layers (ground shadow, fx_back, main svg_body) behind a rider."""
        px, py, ps = _safe_num(self.px, 0.0), _safe_num(self.py, 0.0), _safe_scale(self.ps, 1.0)
        sx = -ps if self.pf else ps
        return (
            f'<g transform="translate({px:.1f} {py:.1f}) scale({sx:.4f} {ps:.4f})" '
            f'filter="url(#crayon)" stroke="{INK}" stroke-width="7.5" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f"{self.ground_shadow}{self.fx_back}{self.svg_body}</g>"
        )

    def svg_front_layer(self):
        """Render mount foreground layers (fg_body such as chariot rail/wheel + fx_front dust/waves) in front of a rider."""
        if not self.fg_body and not self.fx_front:
            return ""
        px, py, ps = _safe_num(self.px, 0.0), _safe_num(self.py, 0.0), _safe_scale(self.ps, 1.0)
        sx = -ps if self.pf else ps
        return (
            f'<g transform="translate({px:.1f} {py:.1f}) scale({sx:.4f} {ps:.4f})" '
            f'filter="url(#crayon)" stroke="{INK}" stroke-width="7.5" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f"{self.fg_body}{self.fx_front}</g>"
        )

    def svg(self):
        px, py, ps = _safe_num(self.px, 0.0), _safe_num(self.py, 0.0), _safe_scale(self.ps, 1.0)
        sx = -ps if self.pf else ps
        return (
            f'<g transform="translate({px:.1f} {py:.1f}) scale({sx:.4f} {ps:.4f})" '
            f'filter="url(#crayon)" stroke="{INK}" stroke-width="7.5" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f"{self.ground_shadow}{self.fx_back}{self.svg_body}{self.fg_body}{self.fx_front}</g>"
        )



# ---------------------------------------------------------------------------
# Unified 40-60 deg Overhead Vahana Motion Builder (All 19+ Species)
# ---------------------------------------------------------------------------
def _overhead_wind_trails(phase, species="garuda", bank_deg=0.0, intensity=1.0):
    """Layered warm parchment-gold aerodynamic slipstream ribbons & curling wingtip vortices for overhead avian flight."""
    p = _safe_phase(phase, 0.0)
    inten = max(0.0, min(1.8, _safe_num(intensity, 1.0)))
    if inten <= 0.05:
        return ""
    bank = max(-32.0, min(32.0, _safe_num(bank_deg, 0.0)))
    w = 2.0 * math.pi * p
    col_hi = bpc.BIRDSEYE_PALETTE["ivory"]
    col_gd = bpc.BIRDSEYE_PALETTE["gold_bright"]
    col_deep = "#c98a2c"
    op_hi = min(0.86, 0.64 * inten)
    op_gd = min(0.82, 0.58 * inten)
    out = ['<g class="overhead-wind-trails" fill="none" stroke-linecap="round">']
    # Bilateral wingtip slipstream ribbons + dorsal wake currents tilted by banking roll
    ribbons = [
        (-52.0, -355.0, 225.0, 6.2, col_gd, 0.00, 1.0),
        (-48.0, -58.0, 225.0, 6.2, col_gd, 0.24, -1.0),
        (-115.0, -295.0, 195.0, 4.6, col_hi, 0.48, 0.65),
        (-110.0, -118.0, 195.0, 4.6, col_hi, 0.72, -0.65),
        (-148.0, -206.0, 175.0, 4.2, col_deep, 0.36, 0.25),
    ]
    for idx, (x0, y0, L, sw, col_r, off, sg_y) in enumerate(ribbons):
        u = (p + off) % 1.0
        fade = 0.48 + 0.52 * math.sin(math.pi * u)
        dy_w = (16.0 * math.sin(w - idx * 0.95) + bank * 0.65) * (0.85 + 0.15 * abs(sg_y))
        dx_s = 46.0 * u
        sx0 = x0 - dx_s
        sx1 = sx0 - L * (0.88 + 0.22 * inten)
        xm = (sx0 + sx1) * 0.5
        out.append(
            f'<path d="M{sx0:.1f} {y0:.1f} Q{xm:.1f} {y0 + dy_w:.1f} {sx1:.1f} {y0 - dy_w * 0.35 + bank * 0.45:.1f}" '
            f'stroke="{col_r}" stroke-width="{sw:.1f}" opacity="{op_gd * fade:.3f}"/>'
        )
        if idx < 2:
            # Crisp warm-ivory highlight core + curling wingtip vortex tail
            out.append(
                f'<path d="M{sx0 - 12:.1f} {y0 - 2.0 * sg_y:.1f} Q{xm:.1f} {y0 + dy_w - 2.5 * sg_y:.1f} {sx1 + 26:.1f} {y0 - dy_w * 0.30 + bank * 0.40:.1f}" '
                f'stroke="{col_hi}" stroke-width="{sw * 0.45:.1f}" opacity="{op_hi * fade:.3f}"/>'
            )
            rv = 18.0 + 6.0 * abs(math.sin(w))
            cy_end = y0 - dy_w * 0.35 + bank * 0.45
            out.append(
                f'<path d="M{sx1:.1f} {cy_end:.1f} C{sx1 - rv:.1f} {cy_end + sg_y * rv * 0.6:.1f} '
                f'{sx1 - rv * 0.5:.1f} {cy_end - sg_y * rv * 0.9:.1f} {sx1 + rv * 0.25:.1f} {cy_end - sg_y * rv * 0.45:.1f}" '
                f'stroke="{col_gd}" stroke-width="3.6" opacity="{op_gd * fade * 0.85:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _overhead_stride_dust(phase, pitch_deg=50.0, intensity=0.55):
    """Warm ochre-parchment ground-contact stride dust puffs for overhead quadrupeds (strictly <= MAX_DUST_SCALE)."""
    p = _safe_phase(phase, 0.0)
    inten = min(MAX_DUST_SCALE, max(0.0, _safe_num(intensity, 0.55)))
    if inten <= 0.05:
        return ""
    w = 2.0 * math.pi * p
    pulse = 0.62 + 0.38 * abs(math.sin(w))
    col_d = "#d8b27c"
    col_s = bpc.BIRDSEYE_PALETTE["cream"]
    rim = "#7a5228"
    op = min(0.64, 0.48 * (inten / 0.55) * pulse)
    out = ['<g class="overhead-stride-dust">']
    for idx, (cx, cy, r) in enumerate(((-122.0, -142.0, 22.0), (-146.0, -228.0, 20.0), (-174.0, -184.0, 16.0), (-98.0, -214.0, 15.0))):
        u = (p + idx * 0.26) % 1.0
        rr = r * (0.76 + 0.34 * u) * (inten / 0.55)
        px_d = cx - 26.0 * u
        # Ground-contact hoof/paw impact crescent + warm ochre pebble flecks
        if u < 0.48:
            c_op = (1.0 - u / 0.48) * op * 0.88
            out.append(
                f'<path d="M{cx + rr * 0.4:.1f} {cy - rr * 0.55:.1f} Q{cx - rr * 0.65:.1f} {cy:.1f} {cx + rr * 0.35:.1f} {cy + rr * 0.55:.1f}" '
                f'fill="none" stroke="{rim}" stroke-width="2.4" stroke-linecap="round" opacity="{c_op:.3f}"/>'
            )
        out.append(
            f'<ellipse cx="{px_d:.1f}" cy="{cy:.1f}" rx="{rr * 1.24:.1f}" ry="{rr * 0.74:.1f}" '
            f'fill="{col_d if idx % 2 == 0 else col_s}" stroke="{rim}" stroke-width="2.0" opacity="{op:.3f}"/>'
            f'<ellipse cx="{px_d - rr * 0.22:.1f}" cy="{cy - rr * 0.18:.1f}" rx="{rr * 0.52:.1f}" ry="{rr * 0.34:.1f}" '
            f'fill="#fff4d8" stroke="none" opacity="{op * 0.82:.3f}"/>'
            f'<circle cx="{px_d - rr * 1.12:.1f}" cy="{cy + (4.5 if idx % 2 == 0 else -4.5):.1f}" r="{max(1.8, rr * 0.16):.1f}" '
            f'fill="{rim}" stroke="none" opacity="{op * 0.72:.3f}"/>'
        )
    out.append("</g>")
    return "".join(out)


def _overhead_wingtip_lag_ribbons(phase, species="garuda", bank_deg=0.0, intensity=1.0):
    """v82 Track D overhead 40-60 deg primary feather-tip aero-lag wisps & banking buoyancy arcs."""
    p = _safe_phase(phase, 0.0)
    inten = max(0.0, min(1.6, _safe_num(intensity, 1.0)))
    if inten <= 0.05:
        return ""
    bank = max(-32.0, min(32.0, _safe_num(bank_deg, 0.0)))
    w = 2.0 * math.pi * p
    w_lag = 2.0 * math.pi * ((p - 0.16) % 1.0)
    tip_whip = 24.0 * math.sin(w_lag)
    c_gold = "#e6b03c"
    c_ivory = "#faf0d2"
    c_deep = "#b87424"
    op_m = min(0.84, 0.58 * inten)
    out = ['<g class="overhead-wingtip-lag" fill="none" stroke-linecap="round">']
    for sg in (-1.0, 1.0):
        # Outer primary tip anchor shifted by banking roll and lagged aero-whip
        tx = -26.0 - 16.0 * math.cos(w_lag)
        ty = -205.0 + sg * (152.0 - bank * 1.4) + tip_whip * 0.45 * sg
        L = 165.0 + 36.0 * abs(math.sin(w_lag))
        cx = tx - L * 0.52
        cy = ty + sg * (18.0 * math.sin(w_lag) + bank * 0.55)
        ex = tx - L
        ey = ty + bank * 0.85 - sg * 12.0 * math.cos(w)
        out.append(
            f'<path d="M{tx:.1f} {ty:.1f} Q{cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}" '
            f'stroke="{c_gold}" stroke-width="5.0" opacity="{op_m:.3f}"/>'
            f'<path d="M{tx - 8:.1f} {ty - sg * 2.5:.1f} Q{cx:.1f} {cy - sg * 3.0:.1f} {ex + 18:.1f} {ey:.1f}" '
            f'stroke="{c_ivory}" stroke-width="2.2" opacity="{min(0.90, op_m * 1.15):.3f}"/>'
            f'<path d="M{tx + 12:.1f} {ty - sg * 22:.1f} Q{cx + 14:.1f} {cy - sg * 16:.1f} {ex + 28:.1f} {ey - sg * 10:.1f}" '
            f'stroke="{c_deep}" stroke-width="3.2" opacity="{op_m * 0.72:.3f}"/>'
        )
    out.append("</g>")
    return "".join(out)


def _build_unified_overhead_mount(
    species,
    phase=0.0,
    mode="gallop",
    view="birdseye_60",
    camera_pitch_deg=None,
    altitude_px=None,
    bank_deg=None,
    wind=True,
    dust=True,
    shadow=True,
    saddle=True,
):
    """Build an AnimatedMount using myth_vahana.render_overhead_vahana + birdseye_projection_core
    for ANY of the 19+ Vahanas at 40-60 deg overhead pitch."""
    sp_raw = str(species or "simha").strip().lower()
    sp = _MOUNT_SPECIES_ALIASES.get(sp_raw, sp_raw)
    vh_key = vh._MOUNT_ALIASES.get(sp, sp)
    if vh_key not in vh.OVERHEAD_VAHANA_SPECS:
        vh_key = vh._MOUNT_ALIASES.get(sp_raw, "lion")
    if vh_key not in vh.OVERHEAD_VAHANA_SPECS:
        vh_key = "lion"
    spec_ov = vh.OVERHEAD_VAHANA_SPECS[vh_key]
    arch = spec_ov["archetype"]
    p = _safe_phase(phase, 0.0)
    pitch = bpc.pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=50.0)
    w_rad = 2.0 * math.pi * p

    if bank_deg is None:
        if arch == "avian":
            bank_val = 7.5 * math.sin(w_rad)
        elif arch == "aquatic":
            bank_val = 3.2 * math.sin(w_rad)
        else:
            bank_val = 2.4 * math.sin(w_rad)
    else:
        bank_val = _safe_num(bank_deg, 0.0)
    bank_val = max(-32.0, min(32.0, bank_val))

    if altitude_px is None:
        alt_val = float(spec_ov.get("default_alt", 85.0 if arch == "avian" else 0.0))
    else:
        alt_val = max(0.0, min(600.0, _safe_num(altitude_px, 0.0)))

    svg_body, seat = vh.render_overhead_vahana(
        vh_key,
        view=view,
        camera_pitch_deg=pitch,
        phase=p,
        bank_deg=bank_val,
        pose=str(mode or "idle"),
        altitude_px=alt_val,
        saddle=saddle,
    )

    fx_back = ""
    fx_front = ""
    if arch == "avian" and wind:
        fx_back = _overhead_wind_trails(p, species=vh_key, bank_deg=bank_val, intensity=1.0) + _overhead_wingtip_lag_ribbons(p, species=vh_key, bank_deg=bank_val, intensity=1.0)
    elif arch == "quadruped" and dust and alt_val <= 6.0:
        fx_front = _overhead_stride_dust(p, pitch_deg=pitch, intensity=0.52)

    # Buoyancy-coupled overhead bob & vertical velocity for seamless 40-60 deg rider sync
    buoy_lift = -9.5 * (0.72 * math.sin(w_rad - 0.28) + 0.28 * math.sin(2.0 * w_rad - 0.50)) if arch == "avian" else 5.5 * abs(math.sin(w_rad))
    bob = buoy_lift
    bvel = -9.5 * (0.72 * math.cos(w_rad - 0.28) + 0.56 * math.cos(2.0 * w_rad - 0.50)) if arch == "avian" else 5.5 * math.cos(w_rad)
    speed = 1.25 if arch == "avian" else (1.05 if arch == "aquatic" else 1.0)
    alt_sh = bpc.project_altitude_shadow(0.0, -210.0 if arch == "avian" else -185.0, altitude_px=alt_val, pitch_deg=pitch, radius_x=170.0)

    mt = AnimatedMount(
        vh_key,
        svg_body,
        seat,
        ground_shadow="",
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=str(mode or "idle"),
        pitch=3.5 * math.sin(w_rad),
        bob=bob,
        bounce_vel=bvel,
        lift_frac=0.5 + 0.5 * math.sin(w_rad) if arch == "avian" else 0.25 * abs(math.sin(w_rad)),
        speed=speed,
        bank_roll=bank_val,
    )
    mt.view = _norm_view(view)
    mt.camera_pitch_deg = pitch
    mt.altitude_px = alt_val
    mt.altitude_shadow = alt_sh
    mt.overhead_archetype = arch
    return mt

# ---------------------------------------------------------------------------
# Coordinate & secondary-motion helpers
# ---------------------------------------------------------------------------
def _rot_pt(x, y, cx, cy, deg):
    """Rotate point (x, y) around (cx, cy) by deg degrees (SVG clockwise +)."""
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    dx, dy = x - cx, y - cy
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def _inv_torso_pt(wx, wy, pivot_x, pivot_y, bob, pitch):
    """Transform a mount-world point (wx, wy) into torso-local coordinates (undoing bob + pitch)."""
    rx, ry = _rot_pt(wx, wy, pivot_x, pivot_y, -pitch)
    return (rx, ry - bob)


def _swing_tassel(x, y, col="#c83228", gd=GOLD, L=24, swing_deg=0.0):
    """Ornate gold-capped silk tassel pivoted at (x, y) with inertia/wind swing."""
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({swing_deg:.1f})">'
        f'<path d="M0 0 v{L * .42:.1f}" stroke="{gd}" stroke-width="3.8"/>'
        f'<path d="M-5.5 {L * .52:.1f} Q-7 {L:.1f} 0 {L + 3:.1f} '
        f'Q7 {L:.1f} 5.5 {L * .52:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-1.5 {L * .58:.1f} v{L * .38:.1f} M2 {L * .58:.1f} v{L * .34:.1f}" '
        f'stroke="{mix(col, "#fffaf0", .4)}" stroke-width="1.4" opacity=".75"/>'
        f'<circle cx="0" cy="{L * .45:.1f}" r="5.2" fill="{gd}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="-1.5" cy="{L * .45 - 1.5:.1f}" r="1.6" fill="#fff5c8" stroke="none"/>'
        f"</g>"
    )


def _swing_bell(bx, by, sc=1.0, swing_deg=0.0):
    """Ornate hanging temple bell pivoted at its top suspension ring with accentuated clapper lag."""
    sd = max(-58.0, min(58.0, _safe_num(swing_deg, 0.0)))
    sc_s = max(0.25, min(2.5, _safe_scale(sc, 1.0)))
    clapper_dx = max(-7.5, min(7.5, -sd * 0.19))
    return (
        f'<g transform="translate({_safe_num(bx, 0.0):.1f} {_safe_num(by, 0.0):.1f}) rotate({sd:.1f}) scale({sc_s:.2f})">'
        f'<path d="M0 -4 v10" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<path d="M-11 18 Q0 -2 11 18 L15 30 Q0 36 -15 30 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-6 16 Q-2 6 2 16" fill="none" stroke="#fff6cc" stroke-width="3.0" opacity=".90"/>'
        f'<circle cx="{clapper_dx:.1f}" cy="34.5" r="4.4" fill="#b8801a" stroke="{INK}" stroke-width="2"/>'
        f"</g>"
    )


def _bell_garland_pendulum_svg(anchors, phase, speed=1.0, cord_col=GOLD, sc=0.78, drag_sign=1.0, phase_lag=0.68):
    """v82 Track D ceremonial multi-bell garland with coordinated pendulum phase-lag across quadruped mounts."""
    if not anchors or len(anchors) < 2:
        return ""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    spd = max(0.35, min(1.75, _safe_num(speed, 1.0)))
    sc_b = max(0.35, min(1.6, _safe_scale(sc, 0.78)))
    ds = -1.0 if _safe_num(drag_sign, 1.0) < 0.0 else 1.0
    out = ['<g class="bell-garland-pendulum">']
    for i in range(len(anchors) - 1):
        x0, y0 = anchors[i]
        x1, y1 = anchors[i + 1]
        sag = 18.0 * sc_b + 5.0 * spd * math.sin(w - phase_lag - i * 0.28)
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5 + sag
        out.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{max(2.6, 6.2 * sc_b):.1f}" stroke-linecap="round" opacity="0.82"/>'
            f'<path d="M{x0:.1f} {y0:.1f} Q{mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{cord_col}" stroke-width="{max(1.8, 3.8 * sc_b):.1f}" stroke-linecap="round"/>'
        )
        # Hanging golden temple bell at catenary nadir with progressive pendulum lag
        sw_deg = ds * (14.0 * spd) + (22.0 * spd) * math.sin(w - phase_lag - i * 0.34)
        out.append(_swing_bell(mx, my - 2.0 * sc_b, sc=sc_b * 0.76, swing_deg=sw_deg))
    out.append("</g>")
    return "".join(out)


def _dynamic_shadow(gx, gy, rx, ry, lift_frac=0.0, stride_stretch=0.0):
    """Dynamic ground contact shadow: shrinks & softens when lifted, widens on stance impact."""
    lf = max(0.0, min(1.0, float(lift_frac)))
    rx_eff = rx * (1.0 - 0.26 * lf + 0.14 * stride_stretch)
    ry_eff = ry * (1.0 - 0.30 * lf)
    op1 = max(0.07, 0.24 * (1.0 - 0.50 * lf))
    op2 = max(0.05, 0.16 * (1.0 - 0.55 * lf))
    return (
        f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{rx_eff:.1f}" ry="{ry_eff:.1f}" '
        f'fill="#1a1030" opacity="{op1:.3f}" stroke="none"/>'
        f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{rx_eff * 0.70:.1f}" ry="{ry_eff * 0.56:.1f}" '
        f'fill="#1a1030" opacity="{op2:.3f}" stroke="none"/>'
    )


def _dust_puffs(impacts, speed=1.0, scale=1.0, col="#d8b27c"):
    """Warm grainy crayon dust cloud puffs & ground-contact wisps kicked up by hoof/paw impacts.
    Strictly capped at scale <= MAX_DUST_SCALE (0.65) so legs & hooves remain crisp and unobstructed.
    impacts: list of (foot_x, age_in_0_1, is_far)."""
    if not impacts:
        return ""
    speed = max(0.2, min(2.0, _safe_num(speed, 1.0)))
    scale = min(MAX_DUST_SCALE, max(0.08, _safe_scale(scale, 0.55)))
    dk = mix(col, "#6e4622", 0.54)
    mid = mix(col, "#c48e54", 0.32)
    hi = "#fff4d8"
    rim = "#78502a"
    out = []
    for idx, (fx, age, is_far) in enumerate(impacts):
        fx = _safe_num(fx, 0.0)
        age = _safe_num(age, -1.0)
        if age < 0.0 or age > 0.56:
            continue
        u = age / 0.56
        env = math.sin(math.pi * min(1.0, u * 1.15)) * (1.0 - 0.52 * u)
        if env <= 0.06:
            continue
        op = min(0.88, (0.86 if not is_far else 0.58) * env)
        drift = -u * (76.0 + 52.0 * speed)
        base_r = (21.0 + 25.0 * u) * scale * (0.84 if is_far else 1.0)
        cx = fx + drift - 18.0 * scale
        cy = -7.0 - u * (28.0 + 18.0 * speed) * scale
        puffs = [
            (cx, cy, base_r * 1.14, base_r * 0.74, col),
            (cx - base_r * 0.92, cy + base_r * 0.14, base_r * 0.84, base_r * 0.58, mid),
            (cx + base_r * 0.68, cy + base_r * 0.22, base_r * 0.70, base_r * 0.50, col),
            (cx - base_r * 1.46, cy - base_r * 0.10, base_r * 0.52, base_r * 0.38, mid),
        ]
        g = [f'<g opacity="{op:.3f}">']
        # Ground-contact impact crescent directly under hoof/paw strike
        if u < 0.45:
            cr_op = (1.0 - u / 0.45) * 0.76
            g.append(
                f'<ellipse cx="{fx - 5.0 * scale:.1f}" cy="2.0" rx="{(20.0 + 30.0 * u) * scale:.1f}" '
                f'ry="{(5.0 + 4.2 * u) * scale:.1f}" fill="{dk}" stroke="none" opacity="{cr_op * 0.52:.2f}"/>'
            )
        for px, py, rx, ry, pcol in puffs:
            g.append(
                f'<ellipse cx="{px:.1f}" cy="{py + 3.2:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{dk}" stroke="none" opacity="0.48"/>'
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{pcol}" stroke="{rim}" stroke-width="2.4"/>'
                f'<ellipse cx="{px - rx * 0.20:.1f}" cy="{py - ry * 0.24:.1f}" rx="{rx * 0.56:.1f}" ry="{ry * 0.42:.1f}" fill="{hi}" stroke="none" opacity="0.82"/>'
            )
        if u < 0.65:
            sp_op = (1.0 - u / 0.65) * 0.84
            for k in range(4):
                ang = math.radians(122 + k * 19 + (idx % 3) * 5)
                dist = (20.0 + 44.0 * u) * scale
                sx = fx + math.cos(ang) * dist
                sy = -5.0 - abs(math.sin(ang)) * dist * 0.74
                g.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{max(1.4, (3.8 - 0.4 * k) * scale):.1f}" fill="{dk}" stroke="none" opacity="{sp_op:.2f}"/>')
        if scale >= 0.42 and u < 0.72:
            sw_op = (1.0 - u / 0.72) * 0.76
            r_sw = base_r * 0.76
            g.append(
                f'<path d="M{cx + base_r * 0.40:.1f} {cy + 3:.1f} Q{cx - r_sw * 0.56:.1f} {cy - r_sw * 0.86:.1f} '
                f'{cx - r_sw * 1.16:.1f} {cy - r_sw * 0.20:.1f} Q{cx - r_sw * 1.36:.1f} {cy + r_sw * 0.34:.1f} '
                f'{cx - r_sw * 0.74:.1f} {cy + r_sw * 0.24:.1f}" fill="none" stroke="{hi}" '
                f'stroke-width="{max(2.0, 3.2 * scale):.1f}" stroke-linecap="round" opacity="{sw_op:.2f}"/>'
            )
        g.append("</g>")
        out.append("".join(g))
    return "".join(out)


def _wind_streaks(phase, intensity=1.0, y_center=-300.0, span_x=480.0, col="#fffaf0", accent="#f4dc94"):
    """Crisp aerodynamic wind streaks & curling wingtip airflow ribbons streaming past in flight."""
    if intensity <= 0.02:
        return ""
    out = ['<g stroke-linecap="round" fill="none">']
    specs = [
        (-195, 250, 5.5, 0.72, 0.00, col),
        (-120, 195, 4.4, 0.62, 0.28, accent),
        (-35, 290, 6.0, 0.76, 0.55, col),
        (50, 210, 4.6, 0.62, 0.14, accent),
        (135, 240, 5.2, 0.68, 0.72, col),
        (-155, 165, 3.8, 0.52, 0.42, col),
        (95, 175, 4.0, 0.55, 0.86, accent),
    ]
    for dy, length, sw, base_op, off, c in specs:
        u = (phase + off) % 1.0
        x_head = span_x * (0.98 - 2.08 * u)
        L = length * (0.85 + 0.35 * intensity)
        fade = math.sin(math.pi * u)
        op = min(0.88, base_op * intensity * (0.40 + 0.65 * fade))
        y = y_center + dy
        out.append(
            f'<path d="M{x_head:.1f} {y:.1f} Q{x_head - L * 0.5:.1f} {y - 5:.1f} {x_head - L:.1f} {y + 2:.1f}" '
            f'stroke="{c}" stroke-width="{sw:.1f}" opacity="{op:.3f}"/>'
        )
    for vx, vy, r_curl, off in [(-240, y_center - 95, 30, 0.12), (-270, y_center + 55, 26, 0.62)]:
        u = (phase + off) % 1.0
        shift = -u * 140.0
        fade = math.sin(math.pi * u)
        op = min(0.76, 0.58 * intensity * fade)
        x0 = vx + shift
        out.append(
            f'<path d="M{x0 + 145:.1f} {vy:.1f} Q{x0 + 60:.1f} {vy - r_curl * 0.45:.1f} {x0:.1f} {vy:.1f} '
            f'C{x0 - r_curl:.1f} {vy + r_curl * 0.4:.1f} {x0 - r_curl * 0.7:.1f} {vy - r_curl * 0.9:.1f} '
            f'{x0 - r_curl * 0.1:.1f} {vy - r_curl * 0.55:.1f}" '
            f'stroke="{col}" stroke-width="4.2" opacity="{op:.3f}"/>'
        )
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# Quadruped 4-leg trajectory & joint kinematics
# ---------------------------------------------------------------------------
def _leg_cycle_state(leg_phase, stance_frac, stride_x, lift_y, is_hind=False):
    """Compute organic foot displacement (dx, dy) relative to rest ground contact (0, 0),
    hoof/paw break-over pitch angle, knee/hock flex factor, and impact age (or None)."""
    p = _safe_phase(leg_phase, 0.0)
    sf = max(0.18, min(0.86, _safe_num(stance_frac, 0.50)))
    sx = _safe_num(stride_x, 80.0)
    ly = _safe_num(lift_y, 50.0)
    if p < sf:
        u = p / max(1e-4, sf)
        # Smooth ground-push roll: subtle deceleration at mid-stance, crisp toe-off drive at u -> 1
        u_roll = u + 0.045 * math.sin(math.pi * u) * (1.0 - 2.0 * u)
        dx = sx * (1.0 - 2.0 * u_roll)
        dy = 0.0
        foot_ang = -8.5 * (1.0 - u) + 19.0 * (u ** 1.55)
        flex = (0.18 if is_hind else 0.14) * math.sin(math.pi * u)
        impact_age = p
    else:
        u = (p - sf) / max(1e-4, 1.0 - sf)
        # Blended cubic-quintic swing acceleration for lifelike reach & crisp foot placement
        e_cub = u * u * (3.0 - 2.0 * u)
        e_qui = u * u * u * (10.0 - 15.0 * u + 6.0 * u * u)
        e = 0.55 * e_cub + 0.45 * e_qui
        dx = -sx + 2.0 * sx * e
        lift_exp = 0.88 if is_hind else 0.78
        lift_curve = math.sin(math.pi * (u ** lift_exp))
        dy = -ly * lift_curve
        # Expressive fetlock/paw flick through mid-swing transitioning to crisp level heel-strike
        foot_ang = 27.5 * (1.0 - u) - 21.0 * math.sin(math.pi * u)
        flex = (1.04 if is_hind else 0.96) * math.sin(math.pi * (u ** 0.88))
        impact_age = p if p < 0.58 else None
    if is_hind:
        foot_ang *= 0.90
    return dx, dy, foot_ang, flex, impact_age


def _quadruped_body_kinematics(phase, gait_spec, heavy=False):
    """Compute torso vertical bob, vertical velocity, spine pitch (deg), and suspension lift_frac."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    spd = _safe_num(gait_spec.get("speed", 1.0), 1.0)
    bob_amp = _safe_num(gait_spec.get("bob_amp", 16.0), 16.0)
    pitch_amp = _safe_num(gait_spec.get("pitch_amp", 4.5), 4.5)
    pitch_bias = _safe_num(gait_spec.get("pitch_bias", 0.0), 0.0)
    is_gallop = spd >= 1.15
    if is_gallop:
        bob = -bob_amp * (0.55 + 0.55 * math.sin(w - 0.35) - 0.16 * math.cos(2.0 * w))
        bounce_vel = -bob_amp * (0.55 * math.cos(w - 0.35) * 2.0 * math.pi + 0.32 * math.sin(2.0 * w) * 2.0 * math.pi)
        pitch = pitch_bias - pitch_amp * math.sin(w + 0.25)
        lift_frac = max(0.0, min(1.0, (-bob) / max(1.0, bob_amp * 1.25)))
    else:
        bob = -bob_amp * (0.5 + 0.5 * math.cos(2.0 * w - 0.4))
        bounce_vel = bob_amp * math.sin(2.0 * w - 0.4) * 2.0 * math.pi
        pitch = pitch_bias + pitch_amp * math.sin(w)
        lift_frac = max(0.0, min(1.0, (-bob) / max(1.0, bob_amp * 1.6)))
    if heavy:
        bob *= 0.65
        pitch *= 0.65
    return bob, bounce_vel, pitch, lift_frac


def _quadruped_sway(phase, gait_spec, heavy=False):
    """Compute organic shoulder_sway (anterior vertical/fore-aft weight transfer) and
    hip_sway (posterior drive) for lifelike quadruped articulation across side, 3/4, and front views."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    sp = max(0.25, min(1.75, _safe_num(gait_spec.get("speed", 1.0), 1.0)))
    damp = 0.72 if heavy else 1.0
    # v82 Track D: Shoulder leads hip by ~0.24 cycle in walk/trot, ~0.48 cycle in gallop/charge
    # with smooth 2nd-harmonic weight-transfer coupling for lifelike quadruped drive
    lag = 1.50 if sp < 1.15 else 2.95
    sh_y = -19.0 * sp * damp * (math.sin(w + 0.35) + 0.26 * math.sin(2.0 * w + 0.52))
    sh_x = 14.5 * sp * damp * (math.cos(w + 0.35) + 0.16 * math.cos(2.0 * w + 0.40))
    hip_y = -20.0 * sp * damp * (math.sin(w - lag) + 0.24 * math.sin(2.0 * w - lag))
    hip_x = -13.5 * sp * damp * (math.cos(w - lag) + 0.16 * math.cos(2.0 * w - lag))
    return sh_x, sh_y, hip_x, hip_y



# ---------------------------------------------------------------------------
# Articulated Quadruped Builders (SEAMLESS merged torso + near legs!)
# ---------------------------------------------------------------------------
def _simha_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, col, is_hind=False, is_far=False):
    """Return (list_of_shapes, detail_svg) for an articulated feline leg with sleek sculpted paw."""
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        zig_damp = max(0.38, min(1.0, 1.0 + dx / 180.0)) if dx < 0 else 1.0
        stifle_x = hip_x + dx * 0.32 + (46.0 - 14.0 * flex) * zig_damp
        stifle_y = hip_y + dy * 0.38 - 10.0 * flex
        hock_x = hip_x + dx * 0.72 - (42.0 + 12.0 * flex) * zig_damp
        hock_y = hip_y + dy * 0.68 - 12.0 * flex
        ankle_x = foot_x - 8.0
        ankle_y = foot_y - 24.0
        pts = [(hip_x, hip_y), (stifle_x, stifle_y), (hock_x, hock_y), (ankle_x, ankle_y)]
        ws = [58, 35, 21, 18]
    else:
        elbow_x = hip_x + dx * 0.34 - 20.0 - 18.0 * flex
        elbow_y = hip_y + dy * 0.40 - 12.0 * flex
        wrist_x = hip_x + dx * 0.74 + 14.0 * flex
        wrist_y = hip_y + dy * 0.76 - 10.0 * flex
        ankle_x = foot_x - 4.0
        ankle_y = foot_y - 22.0
        pts = [(hip_x, hip_y), (elbow_x, elbow_y), (wrist_x, wrist_y), (ankle_x, ankle_y)]
        ws = [48, 29, 20, 18]

    limb_d = tube(pts, ws)
    # Sleek, cohesive feline paw (using lpaw rotated smoothly around ankle/heel!)
    ang_clamped = max(-30.0, min(32.0, foot_ang))
    if abs(ang_clamped) < 6.0 and foot_y > -10.0:
        paw_d = lpaw(foot_x - 42, foot_y, col, w=92, h=38)
        shapes = [limb_d, paw_d]
        det = toes(foot_x - 42, foot_y, 92, col, claw=(not is_far))
    else:
        # Compact curved feline paw rotated cleanly (never stiff comb-fingers!)
        r = math.radians(ang_clamped)
        ca, sa = math.cos(r), math.sin(r)
        # Rotate a sculpted side-view paw outline directly into the merged silhouette
        local_paw = [
            (-36, -30), (-38, -4), (-16, 8), (32, 8), (52, 2), (50, -14), (26, -32), (-10, -34)
        ]
        rot_paw = [(foot_x + px * ca - py * sa, foot_y + px * sa + py * ca) for px, py in local_paw]
        paw_d = blob(rot_paw)
        shapes = [limb_d, paw_d]
        det = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({ang_clamped:.1f})">{toes(-42, 0, 90, col, claw=(not is_far))}</g>'

    if not is_far:
        shc = mix(col, "#2a1208", 0.36)
        det += (
            f'<path d="M{pts[0][0]:.0f} {pts[0][1]:.0f} Q{pts[1][0]:.0f} {pts[1][1]:.0f} {pts[2][0]:.0f} {pts[2][1]:.0f}" '
            f'fill="none" stroke="{shc}" stroke-width="4.5" opacity=".46"/>'
        )
    return shapes, det


def _build_simha_frame(phase, gait_name, col="#d9a05a", mane=("#c8742a", "#8e4a1c"), dust=True, shadow=True):
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["gallop"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=False)
    dk = mix(col, "#1a1030", 0.30)
    lt = mix(col, "#fffaf0", 0.50)
    shc = mix(col, "#2a1208", 0.36)
    pivot_x, pivot_y = 0.0, -295.0 + bob
    w = 2.0 * math.pi * phase

    p_nh, p_fh, p_nf, p_ff = gs["phases"]
    st = gs["stance_frac"]
    sx, ly = gs["stride_x"], gs["lift_y"]

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(phase + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(phase + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(phase + p_nf, st, sx * 1.06, ly * 1.04, is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(phase + p_ff, st, sx * 1.06, ly * 1.04, is_hind=False)

    susp_lift = max(0.0, -bob - 14.0) * 0.45 if gs["speed"] >= 1.15 else 0.0

    nh_fx, nh_fy = -175 + nh_dx, min(0.0, nh_dy - susp_lift * (0.25 if nh_dy == 0 else 1.0))
    fh_fx, fh_fy = -110 + fh_dx, min(0.0, fh_dy - susp_lift * (0.25 if fh_dy == 0 else 1.0))
    nf_fx, nf_fy = 152 + nf_dx, min(0.0, nf_dy - susp_lift * (0.25 if nf_dy == 0 else 1.0))
    ff_fx, ff_fy = 92 + ff_dx, min(0.0, ff_dy - susp_lift * (0.25 if ff_dy == 0 else 1.0))

    if gait_name == "pounce_maul":
        pk = max(0.0, math.sin(math.pi * phase))
        bob = -22.0 - 46.0 * pk
        pitch = -4.0 - 15.0 * pk
        lift_frac = min(1.0, 0.35 + 0.55 * pk)
        pivot_y = -295.0 + bob
        # Coiled hindlegs driving off ground, BOTH forelegs slashing forward & upward in ferocious maul!
        nh_fx, nh_fy, nh_ang, nh_fl = -196.0 - 26.0 * pk, -6.0 * pk, 18.0 * pk, 0.18 + 0.14 * pk
        fh_fx, fh_fy, fh_ang, fh_fl = -128.0 - 22.0 * pk, -22.0 * pk, 16.0 * pk, 0.24 + 0.16 * pk
        nf_fx, nf_fy, nf_ang, nf_fl = 252.0 + 116.0 * pk, -124.0 - 138.0 * pk, -26.0 - 14.0 * pk, 0.55 + 0.35 * pk
        ff_fx, ff_fy, ff_ang, ff_fl = 216.0 + 88.0 * pk, -92.0 - 98.0 * pk, -18.0 - 12.0 * pk, 0.48 + 0.30 * pk
        nh_imp = 0.08 + 0.14 * (1.0 - pk)
        fh_imp = 0.14 + 0.16 * (1.0 - pk)
        nf_imp, ff_imp = None, None

    # Transform feet into torso-local coordinates so near legs merge SEAMLESSLY into TORSO via U(...)!
    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    sh_x, sh_y, hip_x, hip_y = _quadruped_sway(phase, gs, heavy=False)
    fh_shapes, fh_det = _simha_leg_geom(-132 + hip_x * 0.6, -295 + hip_y * 0.7, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, dk, is_hind=True, is_far=True)
    ff_shapes, ff_det = _simha_leg_geom(96 + sh_x * 0.6, -290 + sh_y * 0.7, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, dk, is_hind=False, is_far=True)
    nh_shapes, nh_det = _simha_leg_geom(-188 + hip_x, -295 + hip_y, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, col, is_hind=True, is_far=False)
    nf_shapes, nf_det = _simha_leg_geom(142 + sh_x, -290 + sh_y, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, col, is_hind=False, is_far=False)

    far_h_svg, _ = U(fh_shapes, dk, (-420, -400, 120, 120), shade=0.18, light=0.16)
    far_f_svg, _ = U(ff_shapes, dk, (-120, -400, 420, 120), shade=0.18, light=0.16)
    far_legs = far_h_svg + fh_det + far_f_svg + ff_det

    # Dynamic S-whip tail lagging cleanly behind hip drive
    tw1 = 36.0 * math.sin(w - 0.85) * (0.62 + 0.42 * gs["speed"])
    tw2 = 58.0 * math.sin(w - 1.62) * (0.62 + 0.42 * gs["speed"])
    tail_d = f"M-256 -314 C{-338 - 26 * gs['speed']:.0f} {-330 + tw1:.0f} {-392 - 20 * gs['speed']:.0f} {-396 + tw2:.0f} {-346 - 24 * gs['speed']:.0f} {-452 + tw2 * 0.8:.0f}"
    tx_tip, ty_tip = -346 - 24 * gs["speed"], -452 + tw2 * 0.8
    tuft_rot = -18.0 + tw2 * 0.58
    tail_svg = (
        f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
        f'<path d="{tail_d}" fill="none" stroke="{col}" stroke-width="23" stroke-linecap="round"/>'
        f'<g transform="translate({tx_tip:.0f} {ty_tip:.0f}) rotate({tuft_rot:.1f})">'
        + part("M0 6 Q-40 -38 -4 -98 Q36 -48 24 4 Z", mane[1], (-42, -100, 38, 10))
        + f'<path d="M-2 -14 Q-16 -52 2 -82" fill="none" stroke="{mane[0]}" stroke-width="4" opacity=".78"/>'
        + "</g>"
    )

    flex_arch = 12.0 * math.sin(w + 0.4) if gs["speed"] >= 1.15 else 3.0 * math.sin(2.0 * w)
    TORSO = (
        f"M-272 -290 C-276 -350 -230 -392 -150 -394 C-80 {-396 - flex_arch:.0f} -30 {-380 - flex_arch:.0f} 20 {-380 - flex_arch * 0.6:.0f} "
        f"C80 -380 130 -410 190 -404 C240 -398 262 -360 266 -300 "
        f"C270 -230 250 -170 190 -146 C140 -130 100 -160 70 -190 "
        f"C30 {-222 - flex_arch * 0.5:.0f} -30 {-234 - flex_arch * 0.7:.0f} -80 {-226 - flex_arch * 0.5:.0f} "
        f"C-120 -218 -150 -190 -190 -176 C-250 -180 -276 -230 -272 -290 Z"
    )
    # SEAMLESS unified cut-paper sheet: TORSO + near hind leg + near foreleg -> ZERO hip/shoulder seams!
    bodysvg, cid = U([TORSO] + nh_shapes + nf_shapes, col, (-420, -430, 440, 120), shade=0.22, light=0.36)
    torso_det = cl(
        cid,
        f'<path d="M-92 -218 Q10 -194 132 -164 Q195 -148 240 -172 L212 -140 Q90 -132 -28 -174 Q-78 -194 -92 -218 Z" fill="#f7e6be" opacity=".46" stroke="none"/>'
        f'<path d="M-250 -400 H260 V-362 Q0 -352 -250 -372 Z" fill="{mix(col, "#7a3a10", .5)}" opacity=".34" stroke="none"/>'
        f'<path d="M-150 -388 Q0 {-374 - flex_arch:.0f} 150 -398" stroke="{lt}" stroke-width="9" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M-30 -330 q10 40 -2 80 M10 -326 q12 36 2 72 M44 -322 q12 34 4 66" stroke="{shc}" stroke-width="4" opacity=".36"/>'
        + _sun_rim(f"M-240 -358 C-210 -390 -130 {-392 - flex_arch:.0f} 40 -378 C110 -378 160 -404 218 -394", "#fff4d0", 4.5, 0.75),
    ) + nh_det + nf_det

    # Royal crimson-gold saddle pad + phase-lagged swinging silk tassels + collar with swinging bell
    tassel_base_drag = 16.0 * gs["speed"]
    tassels = "".join(
        _swing_tassel(
            -92 + i * 38,
            -262 + 8 * math.sin(i / 4 * math.pi),
            "#b22e2e",
            GOLD,
            22,
            swing_deg=tassel_base_drag + 18.0 * math.sin(w - 0.7 - i * 0.22) * gs["speed"],
        )
        for i in range(5)
    )
    sad = cloth(-105, -384, 72, -264, "#b22e2e") + tassels

    bell_sw = 26.0 * gs["speed"] + 32.0 * math.sin(w - 0.64) * gs["speed"]
    saddle_bells = _bell_garland_pendulum_svg(
        [(-96.0, -270.0), (-36.0, -264.0), (24.0, -266.0), (74.0, -272.0)],
        phase, speed=gs["speed"], cord_col=GOLD, sc=0.72, drag_sign=1.0, phase_lag=0.72,
    )
    collar = (
        f'<path d="M118 -384 Q158 -310 134 -226" fill="none" stroke="{INK}" stroke-width="16" opacity=".82"/>'
        f'<path d="M118 -384 Q158 -310 134 -226" fill="none" stroke="{GOLD}" stroke-width="10"/>'
        f'<path d="M120 -382 Q156 -312 136 -232" fill="none" stroke="#fff3be" stroke-width="3" opacity=".78"/>'
        + _swing_bell(136, -226, sc=0.92, swing_deg=bell_sw)
        + saddle_bells
    )

    head_counter_rot = -pitch * 0.55 + 2.5 * math.sin(w - 0.3)
    mane_sh = '<circle cx="250" cy="-314" r="144" fill="#1a1030" opacity=".24" stroke="none"/>'
    m_dark = mix(mane[1], "#1a0a04", 0.32)
    m_sun = mix(mane[0], "#ffe89a", 0.52)
    mane_lag = 12.0 * min(1.6, gs["speed"])
    outer_ruff = "".join(
        f'<path d="M{262 + 92 * math.cos(math.radians(a)):.0f} {-326 + 96 * math.sin(math.radians(a)):.0f} '
        f'Q{262 + (158 + 7 * math.sin(w - 0.5 + i * 0.45)) * math.cos(math.radians(a - 6)) - mane_lag * 0.45:.0f} {-326 + (162 + 6 * math.cos(w - 0.5 + i * 0.4)) * math.sin(math.radians(a - 6)):.0f} '
        f'{262 + (176 + 11 * math.sin(w - 0.8 + i * 0.55)) * math.cos(math.radians(a)) - mane_lag * 0.85:.0f} {-326 + (180 + 9 * math.cos(w - 0.8 + i * 0.5)) * math.sin(math.radians(a)):.0f} '
        f'Q{262 + 150 * math.cos(math.radians(a + 8)) - mane_lag * 0.4:.0f} {-326 + 154 * math.sin(math.radians(a + 8)):.0f} '
        f'{262 + 92 * math.cos(math.radians(a + 14)):.0f} {-326 + 96 * math.sin(math.radians(a + 14)):.0f} Z" '
        f'fill="{m_dark if i % 2 == 0 else mane[1]}" stroke="{INK}" stroke-width="5"/>'
        for i, a in enumerate(range(8, 368, 22))
    )
    chest_ruff = (
        part("M164 -264 Q196 -172 256 -160 Q312 -176 322 -248 Q260 -216 164 -264 Z", mane[0], (160, -270, 326, -154), shade=0.26, light=0.36)
        + "".join(
            f'<path d="M{196 + i * 26} -244 Q{202 + i * 26} -206 {190 + i * 26} -182" fill="none" stroke="{m_sun}" stroke-width="3.5" opacity=".72" stroke-linecap="round"/>'
            for i in range(4)
        )
    )
    mane_flow = ""
    if gs["speed"] >= 0.42:
        sp_m = min(1.7, gs["speed"])
        mf_wave = (11.0 + 7.0 * sp_m) * math.sin(w - 0.6)
        n_locks = 4 if sp_m >= 1.15 else 3
        mane_flow = "".join(
            f'<path d="M{206 - 24 * i} {-412 + 18 * i} Q{122 - 32 * i - 16 * sp_m:.0f} {-460 + 20 * i + mf_wave * (0.9 + 0.12 * i):.0f} '
            f'{44 - 36 * i - 24 * sp_m:.0f} {-418 + 26 * i + mf_wave * (1.2 + 0.14 * i):.0f} '
            f'Q{118 - 30 * i - 14 * sp_m:.0f} {-408 + 18 * i + mf_wave * 0.6:.0f} '
            f'{194 - 22 * i} {-376 + 16 * i} Z" fill="{mane[i % 2]}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{184 - 24 * i} {-404 + 18 * i} Q{116 - 30 * i - 14 * sp_m:.0f} {-442 + 20 * i + mf_wave * 0.9:.0f} '
            f'{64 - 34 * i - 20 * sp_m:.0f} {-414 + 24 * i + mf_wave * 1.1:.0f}" '
            f'fill="none" stroke="{m_sun}" stroke-width="3.2" opacity=".70" stroke-linecap="round"/>'
            for i in range(n_locks)
        )
    inner_locks = "".join(
        f'<path d="M{262 + 86 * math.cos(math.radians(a)):.0f} {-326 + 88 * math.sin(math.radians(a)):.0f} '
        f'Q{262 + 120 * math.cos(math.radians(a - 5)):.0f} {-326 + 122 * math.sin(math.radians(a - 5)):.0f} '
        f'{262 + 140 * math.cos(math.radians(a)):.0f} {-326 + 142 * math.sin(math.radians(a)):.0f}" '
        f'fill="none" stroke="{m_sun}" stroke-width="3.8" opacity=".76" stroke-linecap="round"/>'
        for a in range(-155, 25, 24)
    )
    hd = (
        f'<g transform="rotate({head_counter_rot:.1f} 240 -326)">'
        f'{mane_sh}{mane_flow}{outer_ruff}{chest_ruff}'
        f'<g transform="translate(262 -326) scale(1.02) translate(-540 -720)">{sh.lion_mane(*mane)}{sh.lion_head(col, "#f2dcae")}</g>'
        f'{inner_locks}</g>'
    )

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -295)">'
        f"{far_legs}{tail_svg}{bodysvg}{torso_det}{sad}{collar}{hd}</g>"
    )
    seat_x, seat_y = _rot_pt(-28.0, -366.0 + bob - flex_arch * 0.5, pivot_x, pivot_y, pitch)

    impacts = []
    for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
        if imp is not None:
            impacts.append((fx, imp, is_f))
    fx_front = _dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"]) if dust else ""

    stride_spread = (abs(nf_fx - nh_fx) - 320.0) / 260.0
    gsh = _dynamic_shadow(0, 10, 265, 22, lift_frac=lift_frac, stride_stretch=max(-0.2, stride_spread)) if shadow else ""

    return AnimatedMount(
        "simha",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=phase,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _bovine_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, hoof_col, is_hind=False, is_far=False, gold_anklet=False):
    """Return (limb_d, hoof_and_anklet_svg) for seamless merging into bovine torso."""
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        stifle_x = hip_x + dx * 0.28 + 26.0 - 12.0 * flex
        stifle_y = hip_y + dy * 0.34 - 8.0 * flex
        hock_x = hip_x + dx * 0.66 - 34.0 - 10.0 * flex
        hock_y = hip_y + dy * 0.64 - 10.0 * flex
        fet_x = foot_x - 4.0
        fet_y = foot_y - 42.0
        pts = [(hip_x, hip_y), (stifle_x, stifle_y), (hock_x, hock_y), (fet_x, fet_y)]
        ws = [56 if not is_far else 48, 34 if not is_far else 29, 19, 15]
    else:
        elbow_x = hip_x + dx * 0.30 + 16.0 - 12.0 * flex
        elbow_y = hip_y + dy * 0.35 - 10.0 * flex
        knee_x = hip_x + dx * 0.66 + 14.0 * flex
        knee_y = hip_y + dy * 0.66 - 10.0 * flex
        fet_x = foot_x
        fet_y = foot_y - 42.0
        pts = [(hip_x, hip_y), (elbow_x, elbow_y), (knee_x, knee_y), (fet_x, fet_y)]
        ws = [46 if not is_far else 38, 27, 17, 15]

    limb_d = tube(pts, ws)
    ank = ""
    if gold_anklet and not is_far:
        ank = f'<path d="M{fet_x - 14:.0f} {fet_y - 12:.0f} Q{fet_x:.0f} {fet_y - 6:.0f} {fet_x + 14:.0f} {fet_y - 12:.0f}" fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
    hv = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({max(-28.0, min(28.0, foot_ang)):.1f})">{hoofp(0, hoof_col, 18, 42)}</g>'
    return limb_d, hv + ank


def _build_bovine_frame(phase, gait_name, is_nandi=True, dust=True, shadow=True):
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["trot"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=True)
    wh = "#aeb4c6" if is_nandi else "#4a5062"
    hoof_col = "#4a3a30" if is_nandi else "#24242e"
    dk = mix(wh, "#1a1030", 0.28)
    far_col = mix(wh, "#1a1030", 0.24)
    lt = mix(wh, "#fffaf0", 0.55)
    pivot_x, pivot_y = 0.0, -305.0 + bob
    w = 2.0 * math.pi * phase

    p_nh, p_fh, p_nf, p_ff = gs["phases"]
    st = gs["stance_frac"]
    sx, ly = gs["stride_x"] * 0.94, gs["lift_y"] * 0.92

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(phase + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(phase + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(phase + p_nf, st, sx, ly, is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(phase + p_ff, st, sx, ly, is_hind=False)

    nh_fx, nh_fy = -196 + nh_dx, nh_dy
    fh_fx, fh_fy = -114 + fh_dx, fh_dy
    nf_fx, nf_fy = 152 + nf_dx, nf_dy
    ff_fx, ff_fy = 76 + ff_dx, ff_dy

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    sh_x, sh_y, hip_x, hip_y = _quadruped_sway(phase, gs, heavy=True)
    fh_d, fh_hv = _bovine_leg_geom(-108 + hip_x * 0.7, -320 + hip_y * 0.7, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, hoof_col, is_hind=True, is_far=True)
    ff_d, ff_hv = _bovine_leg_geom(76 + sh_x * 0.7, -304 + sh_y * 0.7, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, hoof_col, is_hind=False, is_far=True)
    nh_d, nh_hv = _bovine_leg_geom(-184 + hip_x, -326 + hip_y, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, hoof_col, is_hind=True, is_far=False, gold_anklet=True)
    nf_d, nf_hv = _bovine_leg_geom(148 + sh_x, -310 + sh_y, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, hoof_col, is_hind=False, is_far=False, gold_anklet=True)

    far_svg, _ = U([fh_d, ff_d], far_col, (-340, -360, 260, 60), shade=0.14, light=0.12)
    far_legs = far_svg + fh_hv + ff_hv

    _m_sp = min(1.65, gs["speed"]) if not is_nandi else 0.0
    _m_sh_drop = (18.0 * max(0.0, -math.sin(w)) - 6.0 * max(0.0, math.sin(w))) * _m_sp if not is_nandi else 0.0
    _m_chest_comp = 10.0 * max(0.0, -math.sin(w)) * _m_sp if not is_nandi else 0.0
    TORSO = blob([
        (-254, -296), (-244, -372), (-170, -396), (-60, -392),
        (24, -402 + _m_sh_drop * 0.35), (76, -438 + _m_sh_drop * 0.85), (138, -428 + _m_sh_drop),
        (196, -396 + _m_sh_drop * 0.90), (244, -368 + _m_sh_drop * 0.75), (260, -308 + _m_sh_drop * 0.65),
        (248, -228 + _m_chest_comp * 0.8), (206, -172 + _m_chest_comp), (146, -152 + _m_chest_comp * 0.9),
        (86, -172 + _m_chest_comp * 0.45), (36, -198), (-64, -198), (-134, -180), (-202, -194), (-248, -234),
    ])
    HEAD = blob([
        (220, -386 + _m_sh_drop * 0.65), (272, -412 + _m_sh_drop * 0.70), (332, -394 + _m_sh_drop * 0.75),
        (368, -330 + _m_sh_drop * 0.75), (374, -260 + _m_sh_drop * 0.75), (344, -222 + _m_sh_drop * 0.70),
        (294, -226 + _m_sh_drop * 0.65), (248, -252 + _m_sh_drop * 0.60), (224, -302 + _m_sh_drop * 0.60),
    ])
    DEW = blob([(182, -268), (244, -248), (266, -196), (230, -162), (186, -188)]) if is_nandi else blob([(198, -278 + _m_sh_drop * 0.6), (252, -248 + _m_sh_drop * 0.65), (242, -196 + _m_chest_comp * 0.8), (196, -198 + _m_chest_comp * 0.7)])
    HUMP = blob([(-34, -388), (4, -476), (76, -482), (118, -420), (84, -392)]) if is_nandi else blob([(2, -390 + _m_sh_drop * 0.25), (46, -438 + _m_sh_drop * 0.80), (124, -432 + _m_sh_drop * 1.05), (168, -402 + _m_sh_drop * 0.90), (136, -388 + _m_sh_drop * 0.65)])

    # SEAMLESS unified torso + near legs!
    torso_svg, cid = U([TORSO, HEAD, DEW, HUMP, nh_d, nf_d], wh, (-360, -495, 390, 60), shade=0.22, light=0.38)
    det = cl(
        cid,
        f'<path d="M-240 -400 H260 V-360 Q0 -350 -240 -362 Z" fill="{mix(wh, "#2a1d3a", .3)}" opacity=".22" stroke="none"/>'
        f'<path d="M-64 -200 Q36 -190 120 -176" stroke="{dk}" stroke-width="5" opacity=".58"/>'
        f'<path d="M208 -266 Q240 -230 226 -180 M190 -254 Q216 -222 204 -180" stroke="{dk}" stroke-width="4.8" opacity=".58"/>'
        f'<path d="M56 -432 Q98 -454 140 -422" stroke="{lt}" stroke-width="10" opacity=".55" stroke-linecap="round"/>'
        + _sun_rim("M-230 -366 C-160 -396 -50 -392 12 -466 C48 -484 96 -454 134 -424", "#fff8e8" if is_nandi else "#b4bdd4", 4.2, 0.72 if is_nandi else 0.45),
    ) + nh_hv + nf_hv

    tw1 = 22.0 * math.sin(w - 0.75) * (0.6 + 0.4 * gs["speed"])
    tw2 = 38.0 * math.sin(w - 1.35) * (0.65 + 0.45 * gs["speed"]) + 34.0 * gs["speed"]
    tx = -298 - tw2 * 1.15
    ty = -218 - min(88.0, 26.0 * gs["speed"]) + tw1 * 0.7
    tail_d = f"M-246 -330 C{-306 - tw2 * 0.42:.0f} {-312 + tw1 * 0.6:.0f} {-336 - tw2 * 0.78:.0f} {-276 + tw1:.0f} {tx:.0f} {ty:.0f}"
    tail_svg = (
        f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="{tail_d}" fill="none" stroke="{wh}" stroke-width="10" stroke-linecap="round"/>'
        f'<g transform="translate({tx:.0f} {ty:.0f}) rotate({22.0 + tw2 * 0.62:.1f})">'
        + part("M0 -8 Q-22 32 2 64 Q24 32 12 -8 Z", hoof_col, (-24, -10, 26, 66))
        + "</g>"
    )

    tassel_drag = 18.0 * gs["speed"]
    bell_sw = 22.0 * gs["speed"] + 22.0 * math.sin(w - 0.55) * gs["speed"]

    if is_nandi:
        horn_far = f'<path d="M292 -398 Q296 -466 340 -476 Q320 -434 318 -396 Z" fill="#4c403a" stroke="{INK}" stroke-width="6"/>'
        horn = (
            f'<path d="M258 -396 Q240 -474 300 -496 Q280 -444 294 -400 Z" fill="#6e5e54" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M262 -404 Q248 -446 276 -474" fill="none" stroke="#b8a89c" stroke-width="4"/>'
            + "".join(f'<path d="M{256 + i * 3} {-412 - i * 14} l16 2" stroke="#3a2e28" stroke-width="2.5" opacity=".6"/>' for i in range(4))
        )
        snout = f'<ellipse cx="352" cy="-260" rx="25" ry="19" fill="#debcb0" stroke="{INK}" stroke-width="6"/><path d="M336 -268 Q352 -276 366 -268" fill="none" stroke="#f6ded4" stroke-width="3.5" opacity=".8"/><circle cx="344" cy="-260" r="4.2" fill="{INK}" stroke="none"/><circle cx="360" cy="-260" r="4.2" fill="{INK}" stroke="none"/>'
        ear_flap = (12.0 if gait_name in ("charge", "horn_charge") else 6.5) * math.sin(w - 0.35)
        ear_d = "M244 -372 Q212 -398 202 -362 Q224 -352 246 -356 Z"
        ear = (
            f'<g transform="translate(244 -364) rotate({ear_flap:.1f}) translate(-244 364)">'
            + _lsh(ear_d, 5, 7, 0.22)
            + f'<path d="{ear_d}" fill="{wh}" stroke="{INK}" stroke-width="6"/>'
            + '<path d="M238 -368 Q218 -384 212 -364 Q226 -358 238 -360 Z" fill="#e8c0b4" stroke="none"/></g>'
        )
        breastband = f'<path d="M98 -388 Q174 -332 204 -226" fill="none" stroke="{INK}" stroke-width="15" opacity=".82"/><path d="M98 -388 Q174 -332 204 -226" fill="none" stroke="{GOLD}" stroke-width="9"/>'
        garland = f'<path d="M254 -304 Q228 -238 168 -230" fill="none" stroke="#2f7a44" stroke-width="11"/>' + "".join(
            f'<circle cx="{252 - 14 * i}" cy="{-300 + 13 * i + (5 if i % 2 else 0)}" r="8" fill="{["#f2a81d", "#d83c2e", "#fff4dc"][i % 3]}" stroke="{INK}" stroke-width="2.8"/>'
            for i in range(7)
        )
        bells = (
            _swing_bell(240, -284, 0.78, bell_sw)
            + _swing_bell(216, -252, 0.92, bell_sw * 1.05)
            + _swing_bell(192, -230, 1.05, bell_sw * 1.1)
            + _swing_bell(164, -232, 0.88, bell_sw * 0.95)
            + _swing_bell(136, -258, 0.76, bell_sw * 0.9)
        )
        saddle = cloth(-94, -398, 102, -252, "#b82e2e") + "".join(
            _swing_tassel(-82 + i * 26, -248 + 7 * math.sin(i / 7 * math.pi), "#b82e2e", GOLD, 28, swing_deg=tassel_drag + 14.0 * math.sin(w - 0.65 - i * 0.18) * gs["speed"])
            for i in range(8)
        )
        fr_d = "M296 -386 L324 -352 L296 -316 L268 -352 Z"
        frontlet = (
            _lsh(fr_d, 4, 6, 0.24)
            + f'<path d="{fr_d}" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/><path d="M296 -374 L312 -352 L296 -332 L280 -352 Z" fill="#f7de88" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="296" cy="-352" r="6.5" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
        )
        head_extras = horn_far + torso_svg + det + breastband + saddle + horn + ear + snout + garland + bells + frontlet + eye(330, -318, 11, "bull")
        seat_local_0 = (0.0, -400.0)
    else:
        HC, HD = "#eadec4", "#9e8e70"
        sp_m = min(1.6, gs["speed"])
        sh_drop_side = 15.0 * max(0.0, -math.sin(w)) * sp_m
        horn_sway_deg = (7.8 if gait_name in ("charge", "horn_charge", "gallop") else 5.0) * math.sin(w - 0.35) * sp_m
        pts_far = [(296, -378), (242, -424), (192, -432), (146, -404), (132, -366)]
        horn_far = part(tube(pts_far, [26, 22, 18, 12, 4]), "#bfb39a", (110, -450, 310, -350), shade=0.28, light=0.18)
        pts_near = [(268, -374), (198, -406), (144, -396), (102, -352), (96, -298)]
        horn_near = (
            _lsh(tube(pts_near, [32, 28, 22, 14, 5]), 6, 8, 0.26)
            + part(tube(pts_near, [32, 28, 22, 14, 5]), HC, (80, -430, 290, -280), shade=0.24, light=0.36)
            + "".join(f'<path d="M{x} {y - 13} L{x - 5} {y + 13}" stroke="{HD}" stroke-width="3.5" opacity=".82"/>' for x, y in ((236, -388), (206, -400), (174, -398), (144, -384), (118, -356)))
        )
        snout = f'<ellipse cx="352" cy="-248" rx="27" ry="20" fill="#262834" stroke="{INK}" stroke-width="6"/><circle cx="342" cy="-250" r="4.2" fill="#8a8c9e" stroke="none"/><circle cx="360" cy="-250" r="4.2" fill="#8a8c9e" stroke="none"/>'
        # Billowing warm parchment/ochre snorting dust wisps curling from Mahisha's nostrils
        sn_env = 0.45 + 0.55 * max(0.0, math.sin(w + 0.45))
        sn_reach = 56.0 * sn_env * min(1.35, sp_m)
        snort_wisps = (
            f'<g opacity="{0.52 + 0.34 * sn_env:.2f}">'
            f'<path d="M366 -246 Q{388 + sn_reach * 0.45:.1f} {-242 - 14 * sn_env:.1f} {406 + sn_reach:.1f} {-262 - 12 * sn_env:.1f}" '
            f'fill="none" stroke="#ece2cc" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M362 -238 Q{384 + sn_reach * 0.35:.1f} {-224 + 8 * sn_env:.1f} {398 + sn_reach * 0.82:.1f} {-232 - 8 * sn_env:.1f}" '
            f'fill="none" stroke="#d8c6a6" stroke-width="4.8" stroke-linecap="round"/>'
            f'<ellipse cx="{404 + sn_reach * 0.85:.1f}" cy="{-262 - 10 * sn_env:.1f}" rx="{13 + 7 * sn_env:.1f}" ry="{8 + 4 * sn_env:.1f}" fill="#ece2cc" stroke="#b69e7c" stroke-width="2.2" opacity="0.72"/>'
            f'<circle cx="{420 + sn_reach:.1f}" cy="{-270 - 12 * sn_env:.1f}" r="{5.5 + 3.5 * sn_env:.1f}" fill="#d8c6a6" stroke="none" opacity="0.64"/>'
            f'</g>'
        )
        ear_flap_m = 10.5 * math.sin(w - 0.35) * sp_m
        ear_d = "M244 -340 Q212 -368 204 -332 Q226 -318 246 -324 Z"
        ear = (
            f'<g transform="translate(244 -332) rotate({ear_flap_m:.1f}) translate(-244 332)">'
            + _lsh(ear_d, 5, 6, 0.24)
            + f'<path d="{ear_d}" fill="#646a7c" stroke="{INK}" stroke-width="6"/></g>'
        )
        # Sculpted heavy thunderous buffalo shoulder-drop deltoid & neck-fold musculature
        sh_muscle = (
            f'<path d="M74 {-398 + _m_sh_drop * 0.85:.1f} Q142 {-378 + _m_sh_drop * 1.05:.1f} 196 {-294 + _m_sh_drop * 0.70:.1f}" '
            f'fill="none" stroke="#7c8498" stroke-width="10" stroke-linecap="round" opacity="0.56"/>'
            f'<path d="M112 {-364 + _m_sh_drop * 0.90:.1f} Q162 {-336 + _m_sh_drop * 0.85:.1f} 184 {-254 + _m_chest_comp * 0.6:.1f}" '
            f'fill="none" stroke="#303444" stroke-width="6.5" stroke-linecap="round" opacity="0.62"/>'
            f'<path d="M192 {-358 + _m_sh_drop * 0.80:.1f} Q218 {-326 + _m_sh_drop * 0.75:.1f} 222 {-272 + _m_sh_drop * 0.65:.1f}" '
            f'fill="none" stroke="#303444" stroke-width="5.2" stroke-linecap="round" opacity="0.58"/>'
            f'<path d="M46 {-422 + _m_sh_drop * 0.75:.1f} Q98 {-432 + _m_sh_drop * 0.95:.1f} 150 {-404 + _m_sh_drop * 0.85:.1f}" '
            f'fill="none" stroke="#98a0b4" stroke-width="5.5" stroke-linecap="round" opacity="0.52"/>'
        )
        breastband = f'<path d="M98 -384 Q170 -330 198 -226" fill="none" stroke="{INK}" stroke-width="14" opacity=".8"/><path d="M98 -384 Q170 -330 198 -226" fill="none" stroke="{GOLD}" stroke-width="8"/>' + _swing_bell(198, -230, 0.98, bell_sw * 1.12)
        saddle = cloth(-92, -390, 102, -252, "#24543e") + "".join(
            _swing_tassel(-78 + i * 34, -248 + 6 * math.sin(i / 5 * math.pi), "#24543e", GOLD, 24, swing_deg=tassel_drag + 14.0 * math.sin(w - 0.65 - i * 0.2) * gs["speed"])
            for i in range(6)
        )
        horn_far_g = f'<g transform="translate(0 {sh_drop_side * 0.55:.1f}) rotate({horn_sway_deg:.2f} 262 -340)">{horn_far}</g>'
        horn_near_g = f'<g transform="translate(0 {sh_drop_side * 0.55:.1f}) rotate({horn_sway_deg:.2f} 262 -340)">{horn_near}{ear}{snout}{snort_wisps}{eye(308, -308, 12, "buffalo")}</g>'
        head_extras = horn_far_g + torso_svg + det + sh_muscle + breastband + saddle + horn_near_g
        seat_local_0 = (0.0, -388.0)

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -305)">{far_legs}{tail_svg}{head_extras}</g>'
    seat_x, seat_y = _rot_pt(seat_local_0[0], seat_local_0[1] + bob, pivot_x, pivot_y, pitch)

    impacts = []
    for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
        if imp is not None:
            impacts.append((fx, imp, is_f))
    if dust and not is_nandi:
        # Heavy buffalo hoof-strike dust billows + kicked-up warm-ochre earth clods
        _clods = ""
        for _ix, (_fx, _imp, _isf) in enumerate(impacts):
            _a = max(0.0, min(1.0, float(_imp)))
            _op = max(0.0, (1.0 - _a) * (0.52 if _isf else 0.90))
            if _op >= 0.06:
                _r = (24.0 + 48.0 * _a) * min(MAX_DUST_SCALE, float(gs["dust_scale"]))
                _clods += (
                    f'<g opacity="{_op:.2f}">'
                    f'<ellipse cx="{_fx - 18.0 - 26.0 * _a:.1f}" cy="{-8.0 - 16.0 * _a:.1f}" rx="{24.0 + 18.0 * _a:.1f}" ry="{13.0 + 9.0 * _a:.1f}" fill="#c8a06c" stroke="#6c5032" stroke-width="2.4" opacity="0.72"/>'
                    f'<circle cx="{_fx - 34.0 - _r * 0.55:.1f}" cy="{-18.0 - _r * 0.42:.1f}" r="{4.8 - 1.4 * _a:.1f}" fill="#8c6842" stroke="#4c3620" stroke-width="1.6"/>'
                    f'<circle cx="{_fx - 12.0 - _r * 0.35:.1f}" cy="{-26.0 - _r * 0.52:.1f}" r="{3.8 - 1.0 * _a:.1f}" fill="#a88052" stroke="#4c3620" stroke-width="1.4"/>'
                    f'</g>'
                )
        fx_front = _dust_puffs(impacts, speed=gs["speed"] * 1.15, scale=gs["dust_scale"] * 1.24, col="#cfa672") + _clods
    else:
        fx_front = _dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"] * 1.08) if dust else ""
    gsh = _dynamic_shadow(0, 10, 260, 22, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "nandi" if is_nandi else "mahisha",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=phase,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _elephant_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, col, is_hind=False, is_far=False):
    """Return (list_of_shapes, detail_svg) for an articulated Airavata pillar leg with padded sole
    and 3 arched toenails — designed to merge seamlessly into TORSO with ZERO seam lines!"""
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    sd = mix(col, "#1a1030", 0.34)
    if is_hind:
        mid_x = hip_x + dx * 0.44 - 10.0 - 16.0 * flex
        mid_y = hip_y + dy * 0.48 - 10.0 * flex
        ank_x = foot_x - 4.0
        ank_y = foot_y - 54.0
        pts = [(hip_x, hip_y), (mid_x, mid_y), (ank_x, ank_y), (foot_x, foot_y - 12.0)]
        ws = [82 if not is_far else 72, 56 if not is_far else 50, 48 if not is_far else 44, 54 if not is_far else 48]
    else:
        mid_x = hip_x + dx * 0.46 + 10.0 * flex
        mid_y = hip_y + dy * 0.48 - 10.0 * flex
        ank_x = foot_x
        ank_y = foot_y - 54.0
        pts = [(hip_x, hip_y), (mid_x, mid_y), (ank_x, ank_y), (foot_x, foot_y - 12.0)]
        ws = [72 if not is_far else 64, 54 if not is_far else 48, 48 if not is_far else 44, 54 if not is_far else 48]

    limb_d = tube(pts, ws)
    # Sculpted rounded elephant foot pad rotated with foot angle
    ang = max(-18.0, min(18.0, foot_ang * 0.7))
    r = math.radians(ang)
    ca, sa = math.cos(r), math.sin(r)
    fw = 58 if not is_far else 52
    pad_local = [(-fw + 6, -42), (-fw - 2, -6), (-fw + 10, 6), (fw - 8, 6), (fw + 4, -6), (fw - 6, -42)]
    pad_rot = [(foot_x + px * ca - py * sa, foot_y + px * sa + py * ca) for px, py in pad_local]
    foot_d = blob(pad_rot)

    nail_col = "#cfc4b0" if is_far else "#efe4ca"
    toenails = "".join(
        f'<path d="M{tx - 10} 5 Q{tx} -20 {tx + 10} 5 Z" fill="{nail_col}" stroke="{INK}" stroke-width="3.8"/>'
        for tx in (-20, 6, 32)
    )
    det = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({ang:.1f})">{toenails}</g>'
    if not is_far:
        det += (
            f'<path d="M{mid_x - 38:.0f} {mid_y:.0f} Q{mid_x:.0f} {mid_y + 13:.0f} {mid_x + 38:.0f} {mid_y:.0f}" fill="none" stroke="{sd}" stroke-width="4.2" opacity=".52"/>'
            f'<path d="M{ank_x - 36:.0f} {ank_y:.0f} Q{ank_x:.0f} {ank_y + 10:.0f} {ank_x + 36:.0f} {ank_y:.0f}" fill="none" stroke="{sd}" stroke-width="3.6" opacity=".40"/>'
        )
    return [limb_d, foot_d], det


def _build_airavata_frame(phase, gait_name="march", dust=True, shadow=True):
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["march"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=True)
    wh = "#eeeaf2"
    dk = mix(wh, "#2a1d6a", 0.24)
    far_col = mix(wh, "#2a1d6a", 0.30)
    sd = mix(wh, "#1a1030", 0.34)
    lt = "#fffaf0"
    pink = "#e6b8c6"
    pivot_x, pivot_y = 0.0, -355.0 + bob
    w = 2.0 * math.pi * phase

    p_nh, p_fh, p_nf, p_ff = gs["phases"]
    st = gs["stance_frac"]
    sx = min(116.0, max(78.0, gs["stride_x"] * 1.18))
    ly = min(80.0, max(54.0, gs["lift_y"] * 1.12))

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(phase + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(phase + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(phase + p_nf, st, sx, ly, is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(phase + p_ff, st, sx, ly, is_hind=False)

    nh_fx, nh_fy = -206 + nh_dx, nh_dy
    fh_fx, fh_fy = -114 + fh_dx, fh_dy
    nf_fx, nf_fy = 171 + nf_dx, nf_dy
    ff_fx, ff_fy = 84 + ff_dx, ff_dy

    if gait_name == "tusk_charge":
        pk = max(0.0, math.sin(math.pi * phase))
        bob = -14.0 - 22.0 * pk
        pitch = -2.0 - 6.5 * pk
        pivot_y = -355.0 + bob
        lift_frac = min(1.0, 0.25 + 0.38 * pk)
        # Dynamic thundering charge stride: near foreleg lifted high-forward, far hind pushing back!
        nf_fx, nf_fy, nf_ang, nf_fl = 205.0 + 78.0 * pk, -68.0 - 62.0 * pk, -18.0 * pk, 0.58 + 0.28 * pk
        ff_fx, ff_fy, ff_ang, ff_fl = 96.0 - 24.0 * pk, 0.0, 8.0 * pk, 0.15
        nh_fx, nh_fy, nh_ang, nh_fl = -172.0 + 38.0 * pk, -38.0 * pk, -10.0 * pk, 0.38
        fh_fx, fh_fy, fh_ang, fh_fl = -196.0 - 64.0 * pk, -6.0 * pk, 18.0 * pk, 0.25
        ff_imp = 0.09 + 0.14 * (1.0 - pk)
        fh_imp = 0.16 + 0.14 * (1.0 - pk)
        nh_imp = 0.24
        nf_imp = None

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    sh_x, sh_y, hip_x, hip_y = _quadruped_sway(phase, gs, heavy=True)
    fh_shapes, fh_det = _elephant_leg_geom(-114 + hip_x * 0.8, -355 + hip_y * 0.8, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, far_col, is_hind=True, is_far=True)
    ff_shapes, ff_det = _elephant_leg_geom(84 + sh_x * 0.8, -360 + sh_y * 0.8, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, far_col, is_hind=False, is_far=True)
    nh_shapes, nh_det = _elephant_leg_geom(-204 + hip_x * 1.1, -360 + hip_y * 1.1, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, wh, is_hind=True, is_far=False)
    nf_shapes, nf_det = _elephant_leg_geom(166 + sh_x * 1.1, -365 + sh_y * 1.1, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, wh, is_hind=False, is_far=False)

    far_h, _ = U(fh_shapes, far_col, (-340, -420, 80, 50), shade=0.18, light=0.14)
    far_f, _ = U(ff_shapes, far_col, (-80, -420, 320, 50), shade=0.18, light=0.14)
    far_legs = far_h + fh_det + far_f + ff_det

    TORSO = "M-288 -330 C-292 -454 -200 -510 -100 -512 L120 -512 C226 -506 282 -444 288 -340 C284 -244 252 -196 200 -188 L-200 -188 C-262 -198 -286 -260 -288 -330 Z"
    HEAD = "M176 -440 C170 -534 262 -590 344 -554 C402 -528 424 -462 414 -398 C402 -330 336 -300 282 -332 C236 -354 196 -384 176 -440 Z"

    # Expressive rhythmic trunk swing & royal curl (elevates into heroic battle-trumpet on tusk_charge!)
    tr_sw = math.sin(w - 0.45)
    tr_curl = math.cos(w - 0.45)
    if gait_name == "tusk_charge":
        pk = max(0.0, math.sin(math.pi * phase))
        trunk_pts = [
            (366, -404),
            (422 + 16 * pk, -356 - 24 * pk),
            (474 + 34 * pk, -310 - 78 * pk),
            (516 + 42 * pk, -284 - 140 * pk),
            (536 + 34 * pk, -310 - 188 * pk),
            (518 + 20 * pk, -364 - 204 * pk),
            (476 + 14 * pk, -386 - 196 * pk),
        ]
    else:
        tr_mom = 1.0 + 0.45 * min(1.5, gs["speed"])
        trunk_pts = [
            (366, -400),
            (408 + 12 * tr_sw * tr_mom, -316),
            (428 + 30 * tr_sw * tr_mom, -214 - 14 * tr_curl * tr_mom),
            (426 + 52 * tr_sw * tr_mom, -120 - 24 * tr_curl * tr_mom),
            (456 + 70 * tr_sw * tr_mom, -64 - 36 * tr_curl * tr_mom),
            (506 + 78 * tr_sw * tr_mom, -68 - 48 * tr_curl * tr_mom),
            (524 + 72 * tr_sw * tr_mom, -112 - 56 * tr_curl * tr_mom),
        ]
    TRUNK = tube(trunk_pts, [56, 48, 39, 31, 24, 18, 12])
    tip_x, tip_y = trunk_pts[-1]
    trunk_tip = f'<path d="M{tip_x - 6:.0f} {tip_y - 10:.0f} Q{tip_x + 12:.0f} {tip_y - 12:.0f} {tip_x + 6:.0f} {tip_y + 8:.0f} Q{tip_x - 2:.0f} {tip_y + 14:.0f} {tip_x - 10:.0f} {tip_y + 4:.0f}" fill="{wh}" stroke="{INK}" stroke-width="4.5"/>'

    tusk_far = (
        f'<path d="M376 -362 C442 -356 516 -324 536 -250 C496 -294 434 -314 374 -326 Z" fill="#dcd0b2" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M368 -330 C422 -312 472 -266 492 -198 C452 -240 412 -268 366 -302 Z" fill="#d2c4a4" stroke="{INK}" stroke-width="5.5"/>'
    )

    # SEAMLESS unified Airavata body: TORSO + HEAD + TRUNK + near_hind + near_fore -> ZERO seams!
    body, cid = U([TORSO, HEAD, TRUNK] + nh_shapes + nf_shapes, wh, (-380, -595, 620, 40), shade=0.22, light=0.42)
    det = cl(
        cid,
        f'<path d="M-300 -230 Q-120 -156 100 -222 Q200 -156 300 -240 V-150 H-300 Z" fill="{dk}" opacity=".38" stroke="none"/>'
        f'<path d="M-240 -444 Q-160 -498 -60 -498" stroke="{lt}" stroke-width="14" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M190 -482 Q250 -522 330 -522" stroke="{lt}" stroke-width="12" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M-284 -360 C-248 -300 -238 -270 -248 -210 M108 -420 C152 -380 190 -300 180 -210" stroke="{sd}" stroke-width="5.2" opacity=".48"/>'
        + "".join(
            f'<path d="M{trunk_pts[i][0] - 10:.0f} {trunk_pts[i][1] + 10:.0f} q24 10 38 -6" stroke="{sd}" stroke-width="4.0" opacity=".62"/>'
            for i in range(1, 5)
        ),
    ) + nh_det + nf_det

    trunk_band = "".join(
        f'<path d="M{trunk_pts[i][0] - 18:.0f} {trunk_pts[i][1] + 6:.0f} q26 12 40 -6" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
        for i in (1, 2, 3)
    )

    ear_amp = 22.0 if gait_name in ("charge", "tusk_charge") else (15.0 if gs["speed"] >= 0.8 else 11.0)
    ear_flap = ear_amp * math.sin(w - 0.25) + (14.0 if gait_name == "tusk_charge" else 0.0)
    ear_sx = 0.74 * (1.0 - 0.10 * abs(math.sin(w - 0.25)))
    ear_o = "M258 -484 C196 -590 96 -540 86 -430 C84 -340 150 -290 216 -322 C250 -344 262 -400 258 -484 Z"
    ear_sh = _lsh(ear_o, 4, 8, 0.16)
    ear, ecid = U([ear_o], mix(wh, "#7a6aa0", 0.12), (80, -580, 270, -290), shade=0.20, light=0.32)
    ear_in = cl(
        ecid,
        f'<path d="M248 -450 C200 -540 126 -500 118 -430 C116 -366 160 -330 214 -350 C240 -366 248 -400 248 -450 Z" fill="{pink}" opacity=".82" stroke="none"/>'
        + "".join(f'<path d="M252 -470 Q{196 - 8 * i} {-420 + 16 * i} {132 + 6 * i} {-470 + 34 * i}" stroke="#b07a8a" stroke-width="3" opacity=".65"/>' for i in range(5)),
    )
    ear_g = f'<g transform="translate(258 -440) rotate({ear_flap:.1f}) scale({ear_sx:.3f} 0.74) translate(-258 440)">{ear_sh}{ear}{ear_in}</g>'

    tassel_drag = 12.0 * gs["speed"]
    earj = (
        f'<circle cx="248" cy="-410" r="11" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
        + _swing_tassel(248, -398, "#c83228", GOLD, 36, swing_deg=tassel_drag + 18.0 * math.sin(w - 0.7))
    )

    tusk = (
        f'<path d="M350 -354 C420 -346 496 -306 518 -220 C474 -274 408 -298 344 -314 Z" fill="#fff7e2" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M368 -342 C428 -334 478 -308 502 -256" fill="none" stroke="#fffaf0" stroke-width="3.5" opacity=".9"/>'
        f'<path d="M344 -320 C398 -298 448 -248 468 -172 C428 -220 388 -248 340 -288 Z" fill="#f2e6c6" stroke="{INK}" stroke-width="6"/>'
    )
    band = f'<path d="M352 -362 Q342 -334 348 -310" fill="none" stroke="{GOLD}" stroke-width="9"/><path d="M412 -338 Q404 -318 408 -300" fill="none" stroke="{GOLD}" stroke-width="7"/>'

    np_base = "M256 -534 C308 -584 388 -564 414 -482 C424 -434 422 -384 414 -348 C398 -364 386 -394 378 -424 C362 -458 326 -472 288 -484 C264 -494 248 -514 256 -534 Z"
    np_in = "M274 -528 C316 -568 378 -550 398 -482 C406 -444 406 -406 400 -378 C388 -406 374 -442 344 -462 C314 -480 282 -492 274 -528 Z"
    np_tassels = (
        _swing_tassel(264, -504, "#c83228", GOLD, 26, swing_deg=tassel_drag + 16.0 * math.sin(w - 0.6))
        + _swing_tassel(294, -482, "#c83228", GOLD, 24, swing_deg=tassel_drag + 16.0 * math.sin(w - 0.75))
        + _swing_tassel(386, -396, "#c83228", GOLD, 24, swing_deg=tassel_drag + 18.0 * math.sin(w - 0.9))
        + _swing_tassel(412, -348, "#c83228", GOLD, 28, swing_deg=tassel_drag + 20.0 * math.sin(w - 1.0))
    )
    frontlet = (
        _lsh(np_base, 6, 9, 0.26)
        + f'<path d="{np_base}" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>'
        + f'<path d="{np_in}" fill="#e6a828" stroke="{INK}" stroke-width="3"/>'
        + _sun_rim("M268 -534 C314 -576 382 -558 406 -486", "#fff8d4", 4.0, 0.88)
        + f'<circle cx="342" cy="-516" r="16" fill="#f8d45c" stroke="{INK}" stroke-width="3.2"/>'
        + f'<circle cx="342" cy="-516" r="10" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/><circle cx="339" cy="-519" r="3" fill="#fffaf0" stroke="none"/>'
        + f'<circle cx="386" cy="-476" r="11" fill="#f8d45c" stroke="{INK}" stroke-width="2.8"/>'
        + f'<circle cx="386" cy="-476" r="6.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.2"/>'
        + f'<circle cx="300" cy="-514" r="9.5" fill="#f8d45c" stroke="{INK}" stroke-width="2.5"/>'
        + f'<circle cx="300" cy="-514" r="5.5" fill="#3a84e0" stroke="{INK}" stroke-width="2"/>'
        + np_tassels
    )

    clt = (
        cloth(-112, -506, 122, -332, "#b82e2e")
        + f'<path d="M-104 -500 Q-196 -438 -212 -334" fill="none" stroke="{INK}" stroke-width="14" opacity=".78"/>'
        + f'<path d="M-104 -500 Q-196 -438 -212 -334" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    )
    fringe = "".join(
        f'<path d="M{-106 + 14 * i} -330 l{-tassel_drag * 0.35 - 3.5 * math.sin(w - i * 0.15):.1f} 22" stroke="#e8c05c" stroke-width="3.8"/>'
        f'<circle cx="{-106 + 14 * i - tassel_drag * 0.35 - 3.5 * math.sin(w - i * 0.15):.1f}" cy="-304" r="3.8" fill="#f0c858" stroke="{INK}" stroke-width="1.5"/>'
        for i in range(17)
    )
    bell_sw_a = 16.0 * gs["speed"] + 20.0 * math.sin(w - 0.65) * max(0.8, gs["speed"])
    chain = "".join(
        f'<path d="M{-90 + 70 * i} -330 q35 {38 + 6 * math.sin(w - 0.5 - i * 0.3):.1f} 70 0" fill="none" stroke="{GOLD}" stroke-width="5.8"/>'
        + _swing_tassel(-55 + 70 * i, -310, "#b82e2e", GOLD, 30, swing_deg=tassel_drag + 22.0 * math.sin(w - 0.7 - i * 0.28))
        for i in range(4)
    ) + _swing_bell(152, -312, sc=0.86, swing_deg=bell_sw_a) + _swing_bell(-122, -316, sc=0.82, swing_deg=bell_sw_a * 1.12)

    tw = 24.0 * math.sin(w - 0.85) + 12.0 * gs["speed"]
    tx, ty = -322 - tw, -200 - abs(tw) * 0.2
    tail = (
        f'<path d="M-290 -400 C{-330 - tw * 0.4:.0f} -340 {-334 - tw * 0.7:.0f} -280 {tx:.0f} {ty:.0f}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
        f'<path d="M-290 -400 C{-330 - tw * 0.4:.0f} -340 {-334 - tw * 0.7:.0f} -280 {tx:.0f} {ty:.0f}" fill="none" stroke="{wh}" stroke-width="12" stroke-linecap="round"/>'
        f'<g transform="translate({tx:.0f} {ty:.0f}) rotate({tw * 0.7:.1f})">'
        + part("M0 -4 Q-30 24 -18 74 Q0 50 4 84 Q24 44 16 -4 Z", "#4a3a54", (-32, -6, 26, 86))
        + "</g>"
    )
    ae = eye(346, -440, 11.5, "ele") + f'<path d="M320 -462 Q346 -482 374 -458" fill="none" stroke="{sd}" stroke-width="5" opacity=".7"/>'

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -355)">'
        f"{far_legs}{tail}{tusk_far}{body}{det}{trunk_tip}{clt}{fringe}{chain}{ear_g}{earj}{trunk_band}{tusk}{band}{frontlet}{ae}</g>"
    )
    seat_x, seat_y = _rot_pt(-10.0, -505.0 + bob, pivot_x, pivot_y, pitch)

    impacts = []
    for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
        if imp is not None:
            impacts.append((fx, imp, is_f))
    fx_front = _dust_puffs(impacts, speed=max(0.85, gs["speed"]), scale=gs["dust_scale"] * 1.38, col="#d6b88e") if dust else ""
    gsh = _dynamic_shadow(10, 10, 295, 24, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "airavata",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=phase,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )




def _ashva_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, hoof_col, is_hind=False, is_far=False):
    """Return (limb_d, hoof_and_fetlock_svg) for an articulated equine leg."""
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        stifle_x = hip_x + dx * 0.28 + 30.0 - 12.0 * flex
        stifle_y = hip_y + dy * 0.34 - 10.0 * flex
        hock_x = hip_x + dx * 0.66 - 38.0 - 14.0 * flex
        hock_y = hip_y + dy * 0.64 - 14.0 * flex
        fet_x = foot_x - 4.0
        fet_y = foot_y - 36.0
        pts = [(hip_x, hip_y), (stifle_x, stifle_y), (hock_x, hock_y), (fet_x, fet_y)]
        ws = [48 if not is_far else 42, 28 if not is_far else 24, 15, 12]
    else:
        elbow_x = hip_x + dx * 0.30 - 12.0 - 14.0 * flex
        elbow_y = hip_y + dy * 0.36 - 10.0 * flex
        knee_x = hip_x + dx * 0.64 + 18.0 * flex
        knee_y = hip_y + dy * 0.66 - 14.0 * flex
        fet_x = foot_x
        fet_y = foot_y - 36.0
        pts = [(hip_x, hip_y), (elbow_x, elbow_y), (knee_x, knee_y), (fet_x, fet_y)]
        ws = [42 if not is_far else 36, 24, 15, 12]
    limb_d = tube(pts, ws)
    hv = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({max(-32.0, min(32.0, foot_ang)):.1f})">{hoofp(0, hoof_col, 16, 36)}</g>'
    return limb_d, hv


def _build_ashva_frame(phase, gait_name="gallop", col="#b86b3a", mane_col="#4a2816", dust=True, shadow=True):
    """Articulated side-view Ashva (sacred war-stallion / Surya horse) with 4-beat gallop suspension phase,
    hoof-contact dust puffs, and flowing mane/tail/bell-garland lag."""
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["gallop"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=False)
    sh_x, sh_y, hip_x, hip_y = _quadruped_sway(phase, gs, heavy=False)
    far_col = mix(col, "#1a1030", 0.28)
    hoof_col = "#382820"
    lt = mix(col, "#fff4d8", 0.48)
    w = 2.0 * math.pi * phase

    # 4-beat rotary gallop suspension phase (gathered airborne peak where all 4 hooves clear ground)
    is_gallop_gait = gait_name in ("gallop", "charge", "parade_gallop")
    susp_env = (max(0.0, math.sin(w - 0.55)) ** 2.0) if is_gallop_gait else 0.0
    if is_gallop_gait:
        bob -= 16.0 * susp_env
        pitch += -3.2 * math.cos(w - 0.35)
        lift_frac = min(1.0, max(lift_frac, 0.30 + 0.65 * susp_env))
    pivot_x, pivot_y = 0.0, -310.0 + bob

    # Staggered 4-beat hoof sequence: near-hind -> far-hind -> near-fore -> far-fore -> suspension
    p_nh, p_fh, p_nf, p_ff = (0.00, 0.16, 0.46, 0.62) if gait_name == "gallop" else gs["phases"]
    st = 0.28 if gait_name == "gallop" else gs["stance_frac"]
    sx, ly = gs["stride_x"] * 1.10, gs["lift_y"] * 1.08

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(phase + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(phase + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(phase + p_nf, st, sx * 1.06, ly * 1.12, is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(phase + p_ff, st, sx * 1.06, ly * 1.12, is_hind=False)

    susp_lift = 24.0 * susp_env
    nh_fx, nh_fy = -182 + nh_dx, nh_dy - susp_lift * (0.85 if nh_dy < -2.0 else 0.35)
    fh_fx, fh_fy = -112 + fh_dx, fh_dy - susp_lift * (0.85 if fh_dy < -2.0 else 0.35)
    nf_fx, nf_fy = 156 + nf_dx, nf_dy - susp_lift * (0.90 if nf_dy < -2.0 else 0.40)
    ff_fx, ff_fy = 86 + ff_dx, ff_dy - susp_lift * (0.90 if ff_dy < -2.0 else 0.40)

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    fh_d, fh_hv = _ashva_leg_geom(-116 + hip_x * 0.7, -312 + hip_y * 0.7, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, hoof_col, is_hind=True, is_far=True)
    ff_d, ff_hv = _ashva_leg_geom(88 + sh_x * 0.7, -308 + sh_y * 0.7, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, hoof_col, is_hind=False, is_far=True)
    nh_d, nh_hv = _ashva_leg_geom(-184 + hip_x, -314 + hip_y, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, hoof_col, is_hind=True, is_far=False)
    nf_d, nf_hv = _ashva_leg_geom(148 + sh_x, -310 + sh_y, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, hoof_col, is_hind=False, is_far=False)

    far_svg, _ = U([fh_d, ff_d], far_col, (-340, -360, 280, 60), shade=0.16, light=0.12)
    far_legs = far_svg + fh_hv + ff_hv

    # Flowing 3-strand undulating equine tail wave with phase-lagged S-curve ribbons
    sp_m = min(1.75, gs["speed"])
    tw1 = 28.0 * math.sin(w - 0.70) * sp_m
    tw2 = 48.0 * math.sin(w - 1.35) * sp_m
    tw3 = 58.0 * math.sin(w - 1.95) * sp_m
    mane_hi = mix(mane_col, "#f4d08a", 0.38)
    mane_mid = mix(mane_col, "#c87838", 0.34)
    tail_d = (
        f"M-246 -344 C{-326 - 34 * sp_m:.0f} {-374 + tw1:.0f} {-396 - 42 * sp_m:.0f} {-302 + tw2:.0f} "
        f"{-442 - 48 * sp_m:.0f} {-240 + tw3 * 0.85:.0f} C{-392 - 30 * sp_m:.0f} {-218 + tw2 * 0.68:.0f} "
        f"{-322 - 18 * sp_m:.0f} {-284 + tw1 * 0.5:.0f} -244 -314 Z"
    )
    tail_upper_d = (
        f"M-252 -346 C{-336 - 38 * sp_m:.0f} {-394 + tw1 * 0.85:.0f} {-408 - 44 * sp_m:.0f} {-336 + tw2 * 0.95:.0f} "
        f"{-460 - 52 * sp_m:.0f} {-286 + tw3:.0f} C{-416 - 38 * sp_m:.0f} {-292 + tw2 * 0.75:.0f} "
        f"{-340 - 22 * sp_m:.0f} {-344 + tw1 * 0.6:.0f} -250 -330 Z"
    )
    tail_svg = (
        part(tail_upper_d, mane_mid, (-540, -430, -240, -200), shade=0.18, light=0.30)
        + part(tail_d, mane_col, (-520, -410, -236, -155), shade=0.22, light=0.26)
        + f'<path d="M-254 -338 Q{-342 - 32 * sp_m:.0f} {-344 + tw1 * 0.82:.0f} {-418 - 42 * sp_m:.0f} {-266 + tw2 * 0.88:.0f}" '
        f'fill="none" stroke="{mane_hi}" stroke-width="4.4" opacity=".82" stroke-linecap="round"/>'
        + f'<path d="M-252 -326 Q{-330 - 24 * sp_m:.0f} {-312 + tw1 * 0.65:.0f} {-398 - 34 * sp_m:.0f} {-246 + tw3 * 0.75:.0f}" '
        f'fill="none" stroke="{mane_hi}" stroke-width="3.2" opacity=".68" stroke-linecap="round"/>'
    )

    # Dynamic arched neck/head stretch coupled to 4-beat gallop suspension
    nk_stretch = 10.0 * math.sin(w - 0.20) * (1.0 if is_gallop_gait else 0.45)
    TORSO = blob([
        (-252, -310), (-238, -384), (-148, -402), (-32, -386), (86, -396), (176, -406), (232, -354),
        (228, -264), (176, -214), (82, -212), (-34, -222), (-146, -210), (-228, -238),
    ])
    NECK = blob([
        (146, -390), (192 + nk_stretch * 0.4, -476 - nk_stretch * 0.3), (256 + nk_stretch * 0.7, -544 - nk_stretch * 0.4),
        (308 + nk_stretch * 0.7, -526 - nk_stretch * 0.4), (274 + nk_stretch * 0.4, -442 - nk_stretch * 0.2),
        (234, -342), (168, -312),
    ])
    HEAD = blob([
        (258 + nk_stretch * 0.7, -544 - nk_stretch * 0.4), (316 + nk_stretch * 0.8, -552 - nk_stretch * 0.4),
        (378 + nk_stretch, -474 - nk_stretch * 0.3), (394 + nk_stretch, -442 - nk_stretch * 0.3),
        (366 + nk_stretch, -424 - nk_stretch * 0.3), (324 + nk_stretch * 0.8, -446 - nk_stretch * 0.3),
        (282 + nk_stretch * 0.7, -472 - nk_stretch * 0.3), (246 + nk_stretch * 0.6, -504 - nk_stretch * 0.4),
    ])
    torso_svg, cid = U([TORSO, NECK, HEAD, nh_d, nf_d], col, (-360, -580, 420, 60), shade=0.22, light=0.38)
    det = cl(
        cid,
        f'<path d="M-190 -392 Q0 -374 166 -394" stroke="{lt}" stroke-width="9" opacity=".58" stroke-linecap="round"/>'
        f'<path d="M132 -348 Q166 -312 178 -254" fill="none" stroke="{mix(col, "#24140c", 0.38)}" stroke-width="4.5" opacity=".48" stroke-linecap="round"/>'
        + _sun_rim("M-220 -366 C-120 -398 40 -382 178 -400 C216 -466 254 -524 304 -542", "#fff4d4", 4.4, 0.76),
    ) + nh_hv + nf_hv

    # Lush 7-lock wind-whipped mane wave crest + flying forelock
    mane_locks = "".join(
        f'<path d="M{262 - 17 * i + nk_stretch * (0.7 - 0.1 * i):.1f} {-536 + 22 * i - nk_stretch * 0.3:.1f} '
        f'Q{204 - 22 * i - 26 * sp_m:.0f} {-554 + 24 * i + 12 * math.sin(w - 0.45 - i * 0.38):.0f} '
        f'{154 - 23 * i - 36 * sp_m:.0f} {-516 + 28 * i + 16 * math.sin(w - 0.95 - i * 0.38):.0f} '
        f'Q{202 - 20 * i:.0f} {-508 + 25 * i:.0f} {246 - 16 * i + nk_stretch * (0.5 - 0.08 * i):.1f} {-504 + 22 * i - nk_stretch * 0.2:.1f} Z" '
        f'fill="{mane_col if i % 2 == 0 else mane_mid}" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M{248 - 17 * i:.0f} {-524 + 22 * i:.0f} Q{198 - 22 * i - 22 * sp_m:.0f} {-536 + 24 * i + 10 * math.sin(w - 0.5 - i * 0.38):.0f} '
        f'{168 - 22 * i - 30 * sp_m:.0f} {-516 + 27 * i + 13 * math.sin(w - 0.9 - i * 0.38):.0f}" '
        f'fill="none" stroke="{mane_hi}" stroke-width="2.6" opacity=".72" stroke-linecap="round"/>'
        for i in range(7)
    ) + (
        f'<path d="M{296 + nk_stretch * 0.7:.1f} {-546 - nk_stretch * 0.4:.1f} '
        f'Q{330 + nk_stretch * 0.9:.1f} {-556 + 8 * math.sin(w - 0.3):.1f} '
        f'{356 + nk_stretch:.1f} {-524 + 12 * math.sin(w - 0.7):.1f} '
        f'Q{328 + nk_stretch * 0.8:.1f} {-526:.1f} {292 + nk_stretch * 0.7:.1f} {-532:.1f} Z" '
        f'fill="{mane_col}" stroke="{INK}" stroke-width="3.8"/>'
    )
    ears = f'<path d="M276 -544 L290 -584 L306 -544 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
    bridle = (
        f'<path d="M286 -534 L366 -446 M268 -502 L348 -438" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M120 -388 Q178 -334 198 -248" fill="none" stroke="{GOLD}" stroke-width="9"/>'
        + _swing_bell(196, -248, 0.86, 20.0 * sp_m + 20.0 * math.sin(w - 0.55) * sp_m)
    )
    tassel_drag = 18.0 * sp_m
    sad = cloth(-96, -392, 86, -268, "#b82e2e") + "".join(
        _swing_tassel(-84 + i * 32, -264 + 6 * math.sin(i / 5 * math.pi), "#b82e2e", GOLD, 24, swing_deg=tassel_drag + 18.0 * math.sin(w - 0.65 - i * 0.22) * sp_m)
        for i in range(6)
    )
    ey = eye(312, -508, 9.5, "bull")

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -310)">{far_legs}{tail_svg}{mane_locks}{torso_svg}{det}{sad}{ears}{bridle}{ey}</g>'
    seat_x, seat_y = _rot_pt(-12.0, -384.0 + bob, pivot_x, pivot_y, pitch)

    impacts = [(fx, imp, is_f) for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)) if imp is not None]
    fx_front = _dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"] * 1.05) if dust else ""
    gsh = _dynamic_shadow(0, 10, 250, 21, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "ashva",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=phase,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _mesha_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, leg_col, hoof_col, is_hind=False, is_far=False):
    """Return (limb_d, hoof_and_anklet_svg) for Agni's agile mountain-ram Mesha."""
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        stifle_x = hip_x + dx * 0.30 + 22.0 - 12.0 * flex
        stifle_y = hip_y + dy * 0.34 - 10.0 * flex
        hock_x = hip_x + dx * 0.66 - 28.0 - 10.0 * flex
        hock_y = hip_y + dy * 0.64 - 10.0 * flex
        fet_x = foot_x - 3.0
        fet_y = foot_y - 34.0
        pts = [(hip_x, hip_y), (stifle_x, stifle_y), (hock_x, hock_y), (fet_x, fet_y)]
        ws = [38 if not is_far else 32, 24 if not is_far else 20, 14, 12]
    else:
        elbow_x = hip_x + dx * 0.30 + 14.0 - 10.0 * flex
        elbow_y = hip_y + dy * 0.36 - 10.0 * flex
        knee_x = hip_x + dx * 0.66 + 14.0 * flex
        knee_y = hip_y + dy * 0.66 - 12.0 * flex
        fet_x = foot_x
        fet_y = foot_y - 34.0
        pts = [(hip_x, hip_y), (elbow_x, elbow_y), (knee_x, knee_y), (fet_x, fet_y)]
        ws = [34 if not is_far else 28, 21, 13, 12]
    limb_d = tube(pts, ws)
    ank = ""
    if not is_far:
        ank = f'<path d="M{fet_x - 11:.0f} {fet_y - 8:.0f} Q{fet_x:.0f} {fet_y - 3:.0f} {fet_x + 11:.0f} {fet_y - 8:.0f}" fill="none" stroke="{GOLD}" stroke-width="6.2" stroke-linecap="round"/>'
    hv = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({max(-28.0, min(28.0, foot_ang)):.1f})">{hoofp(0, hoof_col, 15, 34)}</g>'
    return limb_d, hv + ank


def _fiery_hoof_embers(impacts, phase=0.0, scale=1.0):
    """Warm saffron/vermilion/gold fiery hoof-strike sparks for Agni's ram Mesha (zero neon)."""
    if not impacts:
        return ""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    sc = _safe_scale(scale, 1.0)
    out = ""
    for idx, (fx, imp_age, is_far) in enumerate(impacts):
        a = max(0.0, min(1.0, float(imp_age)))
        op = max(0.0, (1.0 - a) * (0.58 if is_far else 0.92))
        if op < 0.05:
            continue
        r_burst = (18.0 + 36.0 * a) * sc
        fy = -4.0 - 12.0 * a * sc
        out += f'<g opacity="{op:.2f}">'
        # Warm glowing ember tongue
        out += (
            f'<path d="M{fx - 12 * sc:.1f} {fy + 6:.1f} Q{fx - 18 * sc:.1f} {fy - 18 * sc:.1f} {fx - 6 * sc:.1f} {fy - 34 * sc:.1f} '
            f'Q{fx + 4 * sc:.1f} {fy - 14 * sc:.1f} {fx + 14 * sc:.1f} {fy - 26 * sc:.1f} '
            f'Q{fx + 18 * sc:.1f} {fy - 4 * sc:.1f} {fx + 10 * sc:.1f} {fy + 6:.1f} Z" '
            f'fill="#e88a24" stroke="#b83c1c" stroke-width="2.4"/>'
            f'<path d="M{fx - 5 * sc:.1f} {fy + 3:.1f} Q{fx:.1f} {fy - 20 * sc:.1f} {fx + 6 * sc:.1f} {fy + 3:.1f} Z" '
            f'fill="#f8e4a8" stroke="none"/>'
        )
        # Rising ember sparks
        for j in range(4):
            ang = math.radians(-148.0 + j * 38.0 + 10.0 * math.sin(w + idx + j))
            sx = fx + math.cos(ang) * r_burst * (0.75 + 0.15 * j)
            sy = fy + math.sin(ang) * r_burst * (0.85 + 0.10 * j)
            out += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{(4.2 - 0.6 * j) * sc:.1f}" fill="{"#f4c856" if j % 2 == 0 else "#d84a20"}" stroke="none"/>'
        out += "</g>"
    return out


def _build_mesha_frame(phase, gait_name="bounding_leap", dust=True, shadow=True):
    """Agni's sacred ram Mesha (side view): agile mountain-ram bounding leap & fiery hoof-strike trot
    with horn-tilt anticipation, curly ivory fleece, swaying temple bells, and warm hoof embers."""
    p = _safe_phase(phase, 0.0)
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["bounding_leap"])
    is_leap = gait_name in ("bounding_leap", "ram_charge", "horn_charge", "hop", "gallop", "charge")
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(p, gs, heavy=False)
    w = 2.0 * math.pi * p
    if is_leap:
        susp_env = max(0.0, math.sin(w - 0.50)) ** 1.8
        bob -= 24.0 * susp_env
        pitch += -6.5 * math.cos(w - 0.25)
        lift_frac = min(1.0, max(lift_frac, 0.25 + 0.72 * susp_env))

    fleece = "#efe6d2"
    wool_dk = "#c6b492"
    wool_hi = "#faf2dc"
    leg_col = "#583c2c"
    far_leg = "#422c20"
    hoof_col = "#2e2018"
    head_col = "#4e3628"
    horn_col = "#e2c68c"
    horn_dk = "#b49252"

    pivot_x, pivot_y = 0.0, -280.0 + bob
    p_nh, p_fh, p_nf, p_ff = gs["phases"]
    st = gs["stance_frac"]
    sx, ly = gs["stride_x"] * 0.88, gs["lift_y"] * 0.92

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx, ly, is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx, ly, is_hind=False)

    nh_fx, nh_fy = -158 + nh_dx, nh_dy
    fh_fx, fh_fy = -94 + fh_dx, fh_dy
    nf_fx, nf_fy = 132 + nf_dx, nf_dy
    ff_fx, ff_fy = 66 + ff_dx, ff_dy

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    sh_x, sh_y, hip_x, hip_y = _quadruped_sway(p, gs, heavy=False)
    fh_d, fh_hv = _mesha_leg_geom(-92 + hip_x * 0.7, -264 + hip_y * 0.7, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, far_leg, hoof_col, is_hind=True, is_far=True)
    ff_d, ff_hv = _mesha_leg_geom(68 + sh_x * 0.7, -258 + sh_y * 0.7, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, far_leg, hoof_col, is_hind=False, is_far=True)
    nh_d, nh_hv = _mesha_leg_geom(-148 + hip_x, -268 + hip_y, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, leg_col, hoof_col, is_hind=True, is_far=False)
    nf_d, nf_hv = _mesha_leg_geom(124 + sh_x, -262 + sh_y, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, leg_col, hoof_col, is_hind=False, is_far=False)

    far_svg, _ = U([fh_d, ff_d], far_leg, (-280, -310, 240, 40), shade=0.16, light=0.10)
    near_legs_svg, _ = U([nh_d, nf_d], leg_col, (-290, -310, 260, 40), shade=0.20, light=0.22)
    far_legs = far_svg + fh_hv + ff_hv
    near_legs = near_legs_svg + nh_hv + nf_hv

    # Fluffy scalloped fleece torso
    TORSO = blob([
        (-216, -276), (-206, -342), (-148, -378), (-66, -384), (24, -382), (108, -374),
        (178, -346), (206, -288), (192, -222), (138, -184), (56, -176), (-42, -178),
        (-132, -186), (-196, -218),
    ])
    tail_wag = 18.0 * math.sin(w - 0.65)
    TAIL = f'<g transform="translate(-208 -292) rotate({tail_wag:.1f})"><path d="M0 0 Q-48 8 -42 52 Q-14 48 6 18 Z" fill="{fleece}" stroke="{INK}" stroke-width="6"/></g>'
    torso_svg, cid = U([TORSO], fleece, (-230, -396, 224, -166), shade=0.18, light=0.34)
    # Curly fleece wool texture + sunlit rim
    wool_curls = "".join(
        f'<path d="M{-166 + i * 44 + (14 if r % 2 else 0)} {-346 + r * 36} q16 14 32 0" fill="none" stroke="{wool_dk}" stroke-width="3.6" opacity=".76"/>'
        for r in range(4) for i in range(8)
    )
    det = cl(
        cid,
        wool_curls
        + _sun_rim("M-188 -344 C-122 -384 18 -386 154 -356", wool_hi, 5.0, 0.78),
    )

    # Springy ram-charge & horn-headbutt arc (coiled dip -> explosive forward-upward butt)
    is_ram_chg = gait_name in ("ram_charge", "horn_charge", "charge", "bounding_leap")
    headbutt_env = max(0.0, math.sin(w - 0.35)) ** 1.4 if is_ram_chg else 0.0
    horn_tilt = (
        (-13.5 * math.cos(w - 0.15) - 7.5 * math.sin(w) + 9.0 * headbutt_env)
        if is_ram_chg
        else (-5.5 * math.cos(w) - 2.2 * math.sin(w))
    )
    head_surge_x = (14.0 * headbutt_env - 6.0 * max(0.0, -math.cos(w))) if is_ram_chg else 0.0
    head_surge_y = (10.0 * max(0.0, -math.cos(w)) - 8.0 * headbutt_env) if is_ram_chg else 0.0
    HEAD = blob([(166, -338), (218, -376), (278, -366), (318, -314), (314, -264), (272, -242), (214, -252), (176, -284)])
    head_u, _ = U([HEAD], head_col, (160, -386, 328, -236), shade=0.20, light=0.30)
    # Sculpted spiral ram horn (far + near) with ridges & warm-gold headbutt sweep arc
    horn_far_d = tube([(244, -362), (274, -414), (314, -412), (326, -374)], [20, 16, 12, 6])
    horn_far = part(horn_far_d, "#c4aa74", (220, -430, 340, -350), shade=0.26, light=0.16)
    horn_near_pts = [(210, -354), (232, -418), (288, -432), (328, -394), (318, -342), (282, -328), (264, -354)]
    horn_near_d = tube(horn_near_pts, [28, 24, 20, 16, 12, 9, 5])
    horn_near = (
        _lsh(horn_near_d, 5, 7, 0.24)
        + part(horn_near_d, horn_col, (190, -448, 344, -316), shade=0.22, light=0.36)
        + "".join(
            f'<path d="M{hx - 7} {hy - 9} L{hx + 7} {hy + 9}" stroke="{horn_dk}" stroke-width="3.2" opacity=".82"/>'
            for hx, hy in ((224, -390), (256, -422), (294, -420), (320, -386), (312, -352))
        )
    )
    horn_arc_fx = ""
    if is_ram_chg and (0.35 + headbutt_env) > 0.45:
        _aop = min(0.84, 0.34 + 0.50 * headbutt_env)
        horn_arc_fx = (
            f'<g opacity="{_aop:.2f}">'
            f'<path d="M276 -454 Q346 -444 366 -372" fill="none" stroke="#f2cf78" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M294 -466 Q362 -446 378 -384" fill="none" stroke="#e8a43e" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="22 10"/>'
            f'</g>'
        )
    beard = f'<path d="M270 -244 Q286 -208 262 -192 Q246 -214 252 -246 Z" fill="{fleece}" stroke="{INK}" stroke-width="4.5"/>'
    ear_flick = 12.5 * math.sin(w - 0.40)
    ear = (
        f'<g transform="translate(200 -326) rotate({ear_flick:.1f}) translate(-200 326)">'
        f'<path d="M198 -332 Q166 -350 156 -322 Q178 -310 200 -318 Z" fill="{head_col}" stroke="{INK}" stroke-width="5"/>'
        f'</g>'
    )
    ram_eye = eye(264, -314, 10.0, "bull")
    muzzle = f'<ellipse cx="304" cy="-276" rx="16" ry="12" fill="#3a261c" stroke="{INK}" stroke-width="4"/><circle cx="308" cy="-278" r="3.4" fill="#a88c74" stroke="none"/>'
    head_g = f'<g transform="translate({head_surge_x:.1f} {head_surge_y:.1f}) rotate({horn_tilt:.2f} 198 -314)">{horn_far}{head_u}{beard}{muzzle}{ram_eye}{ear}{horn_near}{horn_arc_fx}</g>'

    # Ornate Agni saffron-crimson saddle + 4 swaying brass temple bells with chime arcs!
    tassel_drag = 18.0 * gs["speed"]
    bell_sw = 26.0 * gs["speed"] + 30.0 * math.sin(w - 0.55) * gs["speed"]
    chime_op = 0.35 + 0.45 * abs(math.sin(w - 0.55))
    collar = (
        f'<path d="M134 -368 Q184 -316 198 -232" fill="none" stroke="{INK}" stroke-width="14" opacity=".84"/>'
        f'<path d="M134 -368 Q184 -316 198 -232" fill="none" stroke="{GOLD}" stroke-width="8.2"/>'
        f'<path d="M144 -356 Q188 -310 198 -242" fill="none" stroke="#c83c24" stroke-width="3.6" stroke-dasharray="10 8"/>'
        + _swing_bell(198, -234, 1.04, bell_sw * 1.16)
        + _swing_bell(178, -262, 0.90, bell_sw * 1.06)
        + _swing_bell(158, -296, 0.80, bell_sw * 0.96)
        + _swing_bell(140, -330, 0.72, bell_sw * 0.86)
        + f'<path d="M216 -222 Q232 -234 226 -250 M184 -206 Q198 -196 212 -208" fill="none" stroke="#f2cf78" stroke-width="3.0" stroke-linecap="round" opacity="{chime_op:.2f}"/>'
    )
    saddle = cloth(-86, -386, 86, -246, "#c83c24") + "".join(
        _swing_tassel(-74 + i * 28, -244 + 6 * math.sin(i / 5 * math.pi), "#c83c24", GOLD, 24, swing_deg=tassel_drag + 16.0 * math.sin(w - 0.65 - i * 0.22) * gs["speed"])
        for i in range(6)
    )

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -280)">{far_legs}{TAIL}{near_legs}{torso_svg}{det}{saddle}{collar}{head_g}</g>'
    seat_x, seat_y = _rot_pt(0.0, -378.0 + bob, pivot_x, pivot_y, pitch)

    impacts = []
    for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
        if imp is not None:
            impacts.append((fx, imp, is_f))
    fx_front = (
        (_dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"] * 0.95) if dust else "")
        + _fiery_hoof_embers(impacts, phase=p, scale=gs["dust_scale"] * 0.92)
    )
    gsh = _dynamic_shadow(0, 10, 214, 20, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "mesha",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=p,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _build_mesha_front_frame(phase, gait_name="bounding_leap", dust=True, shadow=True):
    """True front-view Mesha (Agni's ram) bounding toward camera with horn-tilt anticipation,
    swaying temple bells, and fiery hoof-strike sparks."""
    p = _safe_phase(phase, 0.0)
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["bounding_leap"])
    is_leap = gait_name in ("bounding_leap", "ram_charge", "horn_charge", "hop", "gallop", "charge")
    bob, bounce_vel, _pitch, lift_frac = _quadruped_body_kinematics(p, gs, heavy=False)
    w = 2.0 * math.pi * p
    sp_m = min(1.6, gs["speed"])
    if is_leap:
        susp_env = max(0.0, math.sin(w - 0.50)) ** 1.8
        bob -= 20.0 * susp_env
        lift_frac = min(1.0, max(lift_frac, 0.25 + 0.68 * susp_env))

    fleece = "#efe6d2"
    wool_dk = "#c6b492"
    leg_col = "#583c2c"
    far_leg = "#422c20"
    hoof_col = "#2e2018"
    head_col = "#4e3628"
    horn_col = "#e2c68c"
    horn_dk = "#b49252"

    l_lift = max(0.0, math.sin(w))
    r_lift = max(0.0, math.sin(w + math.pi * (0.28 if is_leap else 1.0)))
    hl_d = tube([(-102, -264 + bob), (-132, -158 - 22 * r_lift), (-124, -44 - 30 * r_lift)], [34, 21, 13])
    hr_d = tube([(102, -264 + bob), (132, -158 - 22 * l_lift), (124, -44 - 30 * l_lift)], [34, 21, 13])
    hind_svg, _ = U([hl_d, hr_d], far_leg, (-180, -320, 180, 10), shade=0.18, light=0.10)

    fl_d = tube([(-68, -242), (-78 - 10 * l_lift, -138 - 40 * l_lift), (-74, -36 - 68 * l_lift)], [34, 21, 13])
    fr_d = tube([(68, -242), (78 + 10 * r_lift, -138 - 40 * r_lift), (74, -36 - 68 * r_lift)], [34, 21, 13])
    legs_u, _ = U([fl_d, fr_d], leg_col, (-150, -280, 150, 10), shade=0.20, light=0.24)
    hooves = (
        f'<g transform="translate(-74 {-68 * l_lift:.1f})">{hoofp(0, hoof_col, 16, 36)}</g>'
        f'<g transform="translate(74 {-68 * r_lift:.1f})">{hoofp(0, hoof_col, 16, 36)}</g>'
    )

    TORSO = blob([
        (-138, -296), (-126, -378), (-66, -412), (0, -422), (66, -412), (126, -378),
        (138, -296), (114, -202), (56, -172), (0, -166), (-56, -172), (-114, -202),
    ])
    body_u, bcid = U([TORSO], fleece, (-156, -432, 156, -158), shade=0.18, light=0.34)
    wool_f = cl(
        bcid,
        "".join(
            f'<path d="M{-98 + i * 44} {-364 + r * 36} q16 14 32 0" fill="none" stroke="{wool_dk}" stroke-width="3.6" opacity=".74"/>'
            for r in range(4) for i in range(5)
        ),
    )
    sad = f'<path d="M-112 -378 Q0 -424 112 -378 L122 -324 Q0 -308 -122 -324 Z" fill="#c83c24" stroke="{INK}" stroke-width="5.5"/><path d="M-104 -374 Q0 -414 104 -374" fill="none" stroke="{GOLD}" stroke-width="8"/>'

    # Horn-tilt & headbutt anticipation front head + curling ram horns + swaying temple bells
    horn_tilt_f = 10.5 * math.sin(w - 0.25) * min(1.45, sp_m)
    head_drop_f = (16.0 * max(0.0, math.cos(w)) - 6.0 * max(0.0, -math.cos(w))) if is_leap else 4.0 * abs(math.sin(w))
    HEAD = blob([(-74, -352), (-64, -416), (0, -430), (64, -416), (74, -352), (48, -264), (0, -244), (-48, -264)])
    head_u, _ = U([HEAD], head_col, (-90, -442, 90, -236), shade=0.20, light=0.32)
    horns_f = "".join(
        f'<path d="M{sg * 42:.0f} -414 C{sg * 114:.0f} -466 {sg * 172:.0f} -412 {sg * 156:.0f} -336 '
        f'C{sg * 144:.0f} -294 {sg * 98:.0f} -298 {sg * 96:.0f} -332 C{sg * 116:.0f} -324 {sg * 124:.0f} -356 {sg * 112:.0f} -378 '
        f'C{sg * 94:.0f} -402 {sg * 62:.0f} -400 {sg * 38:.0f} -386 Z" fill="{horn_col}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M{sg * 92:.0f} -426 L{sg * 88:.0f} -402 M{sg * 126:.0f} -414 L{sg * 114:.0f} -394 M{sg * 146:.0f} -380 L{sg * 126:.0f} -372" stroke="{horn_dk}" stroke-width="3.0" opacity=".82"/>'
        for sg in (-1.0, 1.0)
    )
    ears_f = "".join(
        f'<path d="M{sg * 66:.0f} -382 Q{sg * 114:.0f} -398 {sg * 122:.0f} -364 Q{sg * 96:.0f} -352 {sg * 66:.0f} -364 Z" fill="{head_col}" stroke="{INK}" stroke-width="4.8"/>'
        for sg in (-1.0, 1.0)
    )
    ey = eye(-38, -346, 9.5, "bull") + eye(38, -346, 9.5, "bull")
    snout = f'<ellipse cx="0" cy="-264" rx="28" ry="18" fill="#3a261c" stroke="{INK}" stroke-width="4.5"/><circle cx="-11" cy="-264" r="4" fill="#a88c74" stroke="none"/><circle cx="11" cy="-264" r="4" fill="#a88c74" stroke="none"/>'
    bell_sw_f = 32.0 * math.sin(w - 0.55) * sp_m
    _h_arc_f = (
        "".join(
            f'<path d="M{sg * 126:.0f} -446 Q{sg * 176:.0f} -420 {sg * 178:.0f} -356" fill="none" stroke="#f2cf78" stroke-width="4.4" stroke-linecap="round" opacity="{0.38 + 0.36 * max(0.0, math.cos(w)):.2f}"/>'
            for sg in (-1.0, 1.0)
        )
        if is_leap
        else ""
    )
    bells_f = (
        _h_arc_f
        + f'<path d="M-78 -244 Q0 -192 78 -244" fill="none" stroke="{INK}" stroke-width="12.5" stroke-linecap="round" opacity=".82"/>'
        + f'<path d="M-78 -244 Q0 -192 78 -244" fill="none" stroke="{GOLD}" stroke-width="7.8" stroke-linecap="round"/>'
        + _swing_bell(-52, -228, sc=0.78, swing_deg=bell_sw_f * 1.16 - 7.0)
        + _swing_bell(-24, -208, sc=0.92, swing_deg=bell_sw_f * 1.08 - 3.0)
        + _swing_bell(0, -196, sc=1.08, swing_deg=bell_sw_f)
        + _swing_bell(24, -208, sc=0.92, swing_deg=bell_sw_f * 1.08 + 3.0)
        + _swing_bell(52, -228, sc=0.78, swing_deg=bell_sw_f * 1.16 + 7.0)
    )

    body_roll = 4.6 * math.sin(w) * min(1.3, sp_m)
    svg_body = f'{hind_svg}<g transform="translate(0 {bob:.1f}) rotate({body_roll:.2f} 0 -290)">{legs_u}{hooves}{body_u}{wool_f}{sad}</g>'
    fg_body = (
        f'<g transform="translate(0 {bob + head_drop_f:.1f}) rotate({body_roll + horn_tilt_f * 0.45:.2f} 0 -340)">'
        f'{ears_f}{horns_f}{head_u}{snout}{ey}{bells_f}</g>'
    )
    seat_x, seat_y = _rot_pt(0.0, -408.0 + bob, 0.0, -290.0 + bob, body_roll)
    f_impacts = []
    if l_lift < 0.25:
        f_impacts.append((-74.0, l_lift * 2.5, False))
    if r_lift < 0.25:
        f_impacts.append((74.0, r_lift * 2.5, False))
    fx_front = (
        (_front_dust_clouds(p, speed=sp_m, scale=gs["dust_scale"] * 0.96, spread_x=148.0) if dust else "")
        + _fiery_hoof_embers(f_impacts, phase=p, scale=gs["dust_scale"] * 0.90)
    )
    gsh = _dynamic_shadow(0, 14, 184, 22, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "mesha",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )


# ---------------------------------------------------------------------------
# Articulated Aquatic Vahana Builder: MAKARA (Varuna / Ganga's Sacred Mount)
# Warm-slate & ivory wave ripples (ZERO cold cyan!) + swishing 3-lobed tail fin
# ---------------------------------------------------------------------------
def _makara_wave_ripples(phase, view="side", y_water=-76.0, intensity=1.0, layer="front"):
    """Sinuous warm-jade & warm-parchment wake ripples for Makara (STRICTLY ZERO cold cyan!)."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    it = max(0.4, min(1.6, float(intensity)))
    shift = (p * 180.0) % 180.0
    # Warm-jade & parchment palette (hue ~138-146 deg, S<=0.35 -> zero cold cyan!)
    jade_deep = "#3f624e"
    jade_mid = "#547c64"
    jade_lt = "#769c82"
    parch = "#f4ecd6"
    parch_warm = "#e6d8b8"
    if view == "front":
        if layer == "back":
            return (
                f'<g opacity="{0.70 * min(1.2, it):.2f}">'
                f'<path d="M-330 {y_water - 26:.1f} Q-180 {y_water - 52 + 12 * math.sin(w):.1f} 0 {y_water - 24:.1f} '
                f'Q180 {y_water - 52 - 12 * math.sin(w):.1f} 330 {y_water - 26:.1f} L330 {y_water + 26:.1f} L-330 {y_water + 26:.1f} Z" '
                f'fill="{jade_deep}" stroke="none" opacity="0.62"/>'
                f'<path d="M-304 {y_water - 24:.1f} Q-150 {y_water - 48 + 10 * math.sin(w):.1f} 0 {y_water - 22:.1f} Q150 {y_water - 48 - 10 * math.sin(w):.1f} 304 {y_water - 24:.1f}" '
                f'fill="none" stroke="{parch}" stroke-width="5.8" stroke-linecap="round"/>'
                f'<path d="M-266 {y_water - 14:.1f} Q-130 {y_water - 32 - 8 * math.cos(w):.1f} 0 {y_water - 12:.1f} Q130 {y_water - 32 + 8 * math.cos(w):.1f} 266 {y_water - 14:.1f}" '
                f'fill="none" stroke="{jade_lt}" stroke-width="4.2" stroke-linecap="round"/>'
                f'</g>'
            )
        # Bilateral surging bow-wave curls + warm-parchment spray droplets
        bow = "".join(
            f'<path d="M{sg * 34:.1f} {y_water - 8:.1f} Q{sg * (128 + 26 * math.sin(w)):.1f} {y_water - 58 - 16 * math.cos(w):.1f} '
            f'{sg * (248 + 22 * math.cos(w)):.1f} {y_water - 14 + 10 * math.sin(w):.1f}" '
            f'fill="none" stroke="{parch}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<path d="M{sg * 56:.1f} {y_water + 4:.1f} Q{sg * (152 + 20 * math.cos(w)):.1f} {y_water - 28 + 12 * math.sin(w):.1f} '
            f'{sg * (280 + 18 * math.sin(w)):.1f} {y_water + 8:.1f}" '
            f'fill="none" stroke="{jade_lt}" stroke-width="5.4" stroke-linecap="round"/>'
            f'<circle cx="{sg * (162 + 22 * math.sin(w)):.1f}" cy="{y_water - 56 - 14 * abs(math.cos(w)):.1f}" r="5.2" fill="{parch}" stroke="{jade_deep}" stroke-width="1.8"/>'
            f'<circle cx="{sg * (204 + 18 * math.cos(w)):.1f}" cy="{y_water - 38 - 10 * abs(math.sin(w)):.1f}" r="3.8" fill="{parch_warm}" stroke="none"/>'
            for sg in (-1.0, 1.0)
        )
        return (
            f'<g opacity="{0.90 * min(1.15, it):.2f}">'
            f'<ellipse cx="0" cy="{y_water + 12:.1f}" rx="{258 + 18 * math.sin(w):.1f}" ry="28" fill="{jade_mid}" opacity="0.58" stroke="none"/>'
            f'<ellipse cx="0" cy="{y_water + 6:.1f}" rx="{220 + 16 * math.cos(w):.1f}" ry="18" fill="none" stroke="{parch}" stroke-width="5.0" stroke-dasharray="38 14"/>'
            f'{bow}</g>'
        )

    # Side / 3/4 view sinuous warm-jade & parchment wake ripples
    if layer == "back":
        return (
            f'<g opacity="{0.74 * min(1.15, it):.2f}">'
            f'<path d="M-430 {y_water - 18:.1f} Q-295 {y_water - 48 + 12 * math.sin(w):.1f} -150 {y_water - 18:.1f} '
            f'T130 {y_water - 18:.1f} T420 {y_water - 22:.1f} L430 {y_water + 30:.1f} L-430 {y_water + 30:.1f} Z" '
            f'fill="{jade_deep}" opacity="0.56" stroke="none"/>'
            f'<path d="M{-418 + shift * 0.25:.1f} {y_water - 24:.1f} Q-274 {y_water - 52 + 14 * math.sin(w):.1f} -130 {y_water - 20:.1f} '
            f'T150 {y_water - 24:.1f} T408 {y_water - 26:.1f}" fill="none" stroke="{parch_warm}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M-360 {y_water - 12:.1f} Q-220 {y_water - 32 - 8 * math.cos(w):.1f} -80 {y_water - 12:.1f} T200 {y_water - 14:.1f} T390 {y_water - 16:.1f}" '
            f'fill="none" stroke="{jade_lt}" stroke-width="3.8" stroke-linecap="round"/>'
            f'</g>'
        )
    # Front layer: surging warm-jade troughs, bright parchment foam crests, curling bow wave & trailing wake eddies
    crest1_y = y_water + 2.0 + 8.5 * math.sin(w)
    crest2_y = y_water + 18.0 + 6.5 * math.cos(w - 0.65)
    bow_curl_y = y_water - 10.0 - 12.0 * math.sin(w + 0.35)
    return (
        f'<g opacity="{0.92 * min(1.15, it):.2f}">'
        f'<path d="M-410 {crest1_y:.1f} Q-285 {crest1_y - 30:.1f} -150 {crest1_y:.1f} T125 {crest1_y - 5:.1f} T400 {crest1_y - 14:.1f} '
        f'L400 {y_water + 44:.1f} L-410 {y_water + 44:.1f} Z" fill="{jade_mid}" opacity="0.54" stroke="none"/>'
        f'<path d="M-390 {crest1_y:.1f} Q-265 {crest1_y - 32:.1f} -135 {crest1_y - 2:.1f} T140 {crest1_y - 8:.1f} T395 {crest1_y - 16:.1f}" '
        f'fill="none" stroke="{parch}" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M-355 {crest2_y:.1f} Q-220 {crest2_y - 20:.1f} -85 {crest2_y + 2:.1f} T190 {crest2_y - 4:.1f} T372 {crest2_y - 2:.1f}" '
        f'fill="none" stroke="{jade_lt}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M-320 {crest2_y + 8:.1f} Q-190 {crest2_y - 6:.1f} -60 {crest2_y + 10:.1f} T210 {crest2_y + 6:.1f}" '
        f'fill="none" stroke="{parch_warm}" stroke-width="3.6" stroke-linecap="round" stroke-dasharray="26 14"/>'
        # Curling bow-wave crest + spray droplets ahead of Makara's chest
        f'<path d="M276 {y_water - 4:.1f} Q340 {bow_curl_y - 38:.1f} 404 {bow_curl_y - 8:.1f} Q370 {bow_curl_y + 10:.1f} 328 {y_water - 6:.1f}" '
        f'fill="{parch}" fill-opacity="0.34" stroke="{parch}" stroke-width="5.8" stroke-linecap="round"/>'
        f'<circle cx="{378 + 14 * math.cos(w):.1f}" cy="{bow_curl_y - 36:.1f}" r="5.2" fill="{parch}" stroke="{jade_deep}" stroke-width="1.8"/>'
        f'<circle cx="{408 + 16 * math.sin(w):.1f}" cy="{bow_curl_y - 22:.1f}" r="3.8" fill="{parch_warm}" stroke="none"/>'
        # Trailing spiral wake eddies behind Makara's undulating tail
        f'<ellipse cx="{-248 - 26 * math.sin(w):.1f}" cy="{y_water + 10:.1f}" rx="64" ry="13" fill="none" stroke="{parch}" stroke-width="4.2" stroke-dasharray="24 10"/>'
        f'<ellipse cx="{-140 - 18 * math.cos(w):.1f}" cy="{y_water + 16:.1f}" rx="52" ry="10" fill="none" stroke="{jade_lt}" stroke-width="3.6" stroke-dasharray="20 10"/>'
        f'<ellipse cx="{54 + 20 * math.cos(w):.1f}" cy="{y_water + 14:.1f}" rx="78" ry="13" fill="none" stroke="{parch}" stroke-width="4.0" stroke-dasharray="30 14"/>'
        f'</g>'
    )


def _build_makara_frame(phase, mode="water_surge", ripples=True, shadow=False):
    """Varuna/Ganga's aquatic mount Makara (side view): sinuous undulating water-surge swim,
    warm-slate/ivory wave ripples (ZERO cold cyan), and swishing 3-lobed floriated tail fin."""
    p = _safe_phase(phase, 0.0)
    ms = AQUATIC_SPECS.get(mode, AQUATIC_SPECS["water_surge"])
    w = 2.0 * math.pi * p
    wave_amp = ms["wave_amp"]
    tail_amp = ms["tail_amp"]
    pitch = ms["pitch_amp"] * math.sin(w - 0.35)
    bob = wave_amp * 0.72 * math.sin(w)
    bounce_vel = wave_amp * 0.72 * 2.0 * math.pi * math.cos(w)

    c1, c2, gd = "#347858", "#e8d290", "#e6a628"
    dk = mix(c1, "#1a1030", 0.30)
    lt = mix(c1, "#faf2dc", 0.44)
    jade_hi = "#68a888"

    # Sinuous traveling S-wave vertical offsets along body -> tail -> snout
    dy_rear = wave_amp * 0.85 * math.sin(w - 0.85)
    dy_mid = wave_amp * 0.45 * math.sin(w - 0.25)
    dy_head = wave_amp * 0.70 * math.sin(w + 0.45)
    tail_whip = tail_amp * math.sin(w - 1.25)
    tail_tip_x = -278.0 - 24.0 * math.cos(w - 1.25)
    tail_tip_y = -418.0 + dy_rear * 1.15 + tail_whip * 0.65

    # Paddling webbed legs (alternating phase)
    fl_ang = 24.0 * math.sin(w)
    hl_ang = 24.0 * math.sin(w + math.pi)
    far_fl = tube([(106, -242 + dy_mid), (84 + 14 * math.sin(w + 1.2), -174), (118 + 20 * math.sin(w + 1.2), -114)], [44, 32, 22])
    far_hl = tube([(-118, -242 + dy_rear * 0.6), (-88 + 14 * math.sin(w - 1.8), -174), (-136 + 20 * math.sin(w - 1.8), -114)], [48, 34, 22])
    far_svg, _ = U([far_fl, far_hl], dk, (-220, -260, 180, -90), shade=0.16, light=0.10)

    near_fl = tube([(134, -244 + dy_mid), (112 + 18 * math.sin(w), -172), (154 + 26 * math.sin(w), -106)], [48, 34, 24])
    near_hl = tube([(-88, -244 + dy_rear * 0.6), (-56 + 18 * math.sin(w + math.pi), -172), (-110 + 26 * math.sin(w + math.pi), -106)], [52, 36, 24])

    BODY = blob([
        (-192, -252 + dy_rear * 0.6), (-148, -320 + dy_rear * 0.4), (-76, -348 + dy_mid * 0.5),
        (24, -352 + dy_mid * 0.3), (118, -346 + dy_mid * 0.5), (204, -336 + dy_head * 0.6),
        (232, -284 + dy_head * 0.6), (198, -214 + dy_mid * 0.5), (118, -184 + dy_mid * 0.4),
        (20, -176 + dy_mid * 0.3), (-82, -188 + dy_rear * 0.4), (-162, -212 + dy_rear * 0.6),
    ])
    HEADU = blob([
        (190, -346 + dy_head), (258, -386 + dy_head), (344, -388 + dy_head),
        (414, -358 + dy_head), (432, -318 + dy_head), (424, -286 + dy_head),
        (318, -284 + dy_head), (226, -286 + dy_head), (194, -296 + dy_head),
    ])
    # Curled volute trunk snout swaying gently with water surge
    sn_sw = 14.0 * math.sin(w + 0.75)
    SNOUT = tube([
        (388, -348 + dy_head),
        (446, -374 + dy_head - sn_sw * 0.3),
        (490, -422 + dy_head - sn_sw * 0.7),
        (486, -478 + dy_head - sn_sw),
        (450, -502 + dy_head - sn_sw * 0.8),
        (428, -478 + dy_head - sn_sw * 0.6),
    ], [38, 29, 22, 16, 11, 7])
    TAIL = tube([
        (-154, -252 + dy_rear * 0.6),
        (-232, -264 + dy_rear * 0.9),
        (-298, -304 + dy_rear + tail_whip * 0.25),
        (-332, -366 + dy_rear + tail_whip * 0.48),
        (tail_tip_x, tail_tip_y),
    ], [58, 44, 32, 24, 16])

    # Swept curved golden dorsal crest spines riding the S-wave
    dorsal = "".join(
        part(
            f"M{-138 + i * 48} {-334 + dy_mid * 0.4:.1f} "
            f"Q{-132 + i * 48} {-402 - 12 * math.sin(i * 0.7 + w * 0.5):.1f} "
            f"{-158 + i * 48} {-430 - 12 * math.sin(i * 0.7 + w * 0.5):.1f} "
            f"Q{-104 + i * 48} {-394:.1f} {-90 + i * 48} {-336 + dy_mid * 0.4:.1f} Z",
            gd, (-170 + i * 48, -450, -84 + i * 48, -324), shade=0.22, light=0.36,
        )
        for i in range(6)
    )

    # Swishing 3-lobed floriated golden-jade tail fin (upper gold, center jade-sage, lower amber-gold)
    fin_rot = 22.0 * math.sin(w - 1.35)
    three_lobed_fin = (
        f'<g transform="translate({tail_tip_x:.1f} {tail_tip_y:.1f}) rotate({fin_rot:.1f})">'
        + part("M-12 6 C-82 -30 -106 -104 -62 -136 C-30 -102 -20 -60 4 -24 Z", gd, (-110, -140, 12, 12), shade=0.22, light=0.36)
        + part("M-2 -14 C-46 -84 -16 -150 28 -148 C24 -98 20 -60 12 -22 Z", jade_hi, (-52, -152, 34, -8), shade=0.20, light=0.34)
        + part("M10 -12 C18 -82 76 -116 112 -86 C82 -48 64 -18 28 8 Z", "#f0be4a", (4, -120, 118, 12), shade=0.18, light=0.36)
        + '<path d="M-8 -4 Q-48 -56 -56 -112 M4 -14 Q-4 -74 18 -126 M16 -8 Q52 -52 92 -76" fill="none" stroke="#7e5214" stroke-width="3.6" stroke-linecap="round" opacity=".80"/>'
        + "</g>"
    )

    body_u, cid = U([BODY, near_fl, near_hl, TAIL, SNOUT, HEADU], c1, (-360, -520, 510, -80), shade=0.22, light=0.38)
    det = cl(
        cid,
        f'<path d="M-130 {-222 + dy_mid * 0.3:.1f} Q20 {-190 + dy_mid * 0.3:.1f} 160 {-222 + dy_mid * 0.3:.1f} '
        f'Q144 -186 84 -176 Q20 -170 -58 -178 Q-112 -186 -130 -222 Z" fill="{c2}" opacity=".95" stroke="none"/>'
        + "".join(
            f'<path d="M{-164 + i * 40 + 18 * (r % 2)} {-318 + 30 * r + dy_mid * 0.3:.1f} q20 16 40 0" stroke="{dk}" stroke-width="3.6" opacity=".68"/>'
            f'<path d="M{-158 + i * 40 + 18 * (r % 2)} {-322 + 30 * r + dy_mid * 0.3:.1f} q14 10 28 0" stroke="{gd if (i + r) % 2 == 0 else jade_hi}" stroke-width="2.6" opacity=".76"/>'
            for i in range(9) for r in range(3)
        )
        + f'<path d="M-134 {-328 + dy_mid * 0.3:.1f} Q10 {-356 + dy_mid * 0.3:.1f} 190 {-334 + dy_head * 0.5:.1f}" stroke="{lt}" stroke-width="9" opacity=".60" stroke-linecap="round"/>',
    )

    # Snapping crocodile jaw with ivory fangs
    jaw_open = 10.0 + 10.0 * max(0.0, math.sin(w + 0.3))
    jaw_l = (
        f'<g transform="translate(232 {-286 + dy_head:.1f}) rotate({jaw_open:.1f})">'
        f'<path d="M0 0 L176 4 Q188 24 162 34 L12 36 Q-8 20 0 0 Z" fill="{c1}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M14 4 L164 6 L154 22 L18 22 Z" fill="#a83630" stroke="none"/>'
        + "".join(f'<path d="M{30 + i * 24} 6 L{37 + i * 24} -8 L{44 + i * 24} 6 Z" fill="#f4ebd4" stroke="{INK}" stroke-width="2.2"/>' for i in range(5))
        + "</g>"
    )
    upper_teeth = "".join(
        f'<path d="M{266 + i * 24} {-286 + dy_head:.1f} L{273 + i * 24} {-270 + dy_head:.1f} L{280 + i * 24} {-286 + dy_head:.1f} Z" fill="#f4ebd4" stroke="{INK}" stroke-width="2.2"/>'
        for i in range(5)
    )
    mk_eye = eye(316, -342 + dy_head, 11.5, "dragon")
    # Zari indigo-gold saddle with swaying tassels
    tassel_drag = 16.0 * ms["speed"]
    saddle = cloth(-78, -354 + dy_mid * 0.3, 86, -238 + dy_mid * 0.3, "#384c78") + "".join(
        _swing_tassel(-64 + i * 28, -236 + dy_mid * 0.3 + 5 * math.sin(i / 5 * math.pi), "#384c78", GOLD, 22, swing_deg=tassel_drag + 14.0 * math.sin(w - 0.65 - i * 0.2))
        for i in range(6)
    )

    pivot_x, pivot_y = 0.0, -264.0 + bob
    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -264)">'
        f'{far_svg}{dorsal}{three_lobed_fin}{jaw_l}{body_u}{det}{upper_teeth}{saddle}{mk_eye}</g>'
    )
    seat_x, seat_y = _rot_pt(0.0, -346.0 + dy_mid * 0.3 + bob, pivot_x, pivot_y, pitch)

    fx_back = _makara_wave_ripples(p, view="side", y_water=-96.0, intensity=ms["ripple_intensity"], layer="back") if ripples else ""
    fx_front = _makara_wave_ripples(p, view="side", y_water=-82.0, intensity=ms["ripple_intensity"], layer="front") if ripples else ""
    return AnimatedMount(
        "makara",
        body_svg,
        (seat_x, seat_y),
        ground_shadow="",
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=0.12,
        speed=ms["speed"],
    )


def _build_makara_front_frame(phase, mode="water_surge", ripples=True, shadow=False):
    """True front-view Makara surging forward through warm-slate/ivory waves with curled snout,
    swishing 3-lobed tail fin behind saddle, and locked Varuna/Ganga seat."""
    p = _safe_phase(phase, 0.0)
    ms = AQUATIC_SPECS.get(mode, AQUATIC_SPECS["water_surge"])
    w = 2.0 * math.pi * p
    bob = ms["wave_amp"] * 0.65 * math.sin(w)
    bounce_vel = ms["wave_amp"] * 0.65 * 2.0 * math.pi * math.cos(w)
    bank_roll = 5.2 * math.sin(w - 0.35)

    c1, c2, gd, jade_hi = "#347858", "#e8d290", "#e6a628", "#68a888"
    dk = mix(c1, "#1a1030", 0.30)

    # Swishing 3-lobed tail fin sweeping behind Makara's back
    tail_sway = 52.0 * math.sin(w - 1.15)
    fin_rot = 24.0 * math.sin(w - 1.25)
    tail_back = (
        f'<g transform="translate({tail_sway:.1f} -392) rotate({fin_rot:.1f}) scale(0.86)">'
        + part("M-10 8 C-78 -28 -102 -98 -58 -132 C-28 -98 -16 -56 4 -20 Z", gd, (-106, -136, 12, 12), shade=0.22)
        + part("M-2 -14 C-42 -82 -14 -144 26 -142 C22 -94 18 -58 10 -20 Z", jade_hi, (-48, -148, 32, -8), shade=0.20)
        + part("M8 -10 C16 -78 72 -112 108 -82 C78 -44 60 -16 26 8 Z", "#f0be4a", (4, -116, 114, 12), shade=0.18)
        + "</g>"
    )

    # Paddling front webbed flippers
    l_pad = 16.0 * math.sin(w)
    r_pad = 16.0 * math.sin(w + math.pi)
    flippers = "".join(
        f'<path d="M{sg * 116:.0f} -224 Q{sg * 194:.0f} {-204 + (l_pad if sg < 0 else r_pad):.1f} {sg * 218:.0f} {-138 + (l_pad if sg < 0 else r_pad):.1f} '
        f'Q{sg * 164:.0f} {-126 + (l_pad if sg < 0 else r_pad):.1f} {sg * 108:.0f} -168 Z" fill="{dk}" stroke="{INK}" stroke-width="5.5"/>'
        for sg in (-1.0, 1.0)
    )

    TORSO = blob([(-144, -252), (-128, -342), (0, -372), (128, -342), (144, -252), (116, -148), (0, -124), (-116, -148)])
    body_u, bcid = U([TORSO], c1, (-160, -384, 160, -116), shade=0.22, light=0.38)
    belly = cl(bcid, f'<ellipse cx="0" cy="-194" rx="82" ry="62" fill="{c2}" opacity=".90" stroke="none"/>')
    sad = f'<path d="M-116 -342 Q0 -386 116 -342 L124 -292 Q0 -276 -124 -292 Z" fill="#384c78" stroke="{INK}" stroke-width="5.5"/><path d="M-106 -338 Q0 -376 106 -338" fill="none" stroke="{GOLD}" stroke-width="8"/>'

    # Front crocodile head + curled upright volute trunk snout + tusks/teeth
    sn_x = 18.0 * math.sin(w + 0.45)
    HEAD = blob([(-108, -284), (-96, -348), (0, -366), (96, -348), (108, -284), (82, -206), (0, -190), (-82, -206)])
    head_u, _ = U([HEAD], c1, (-120, -376, 120, -182), shade=0.20, light=0.36)
    snout_f = (
        f'<path d="M-24 -276 Q{sn_x * 0.5:.1f} -356 {sn_x:.1f} -412 Q{sn_x + 36:.1f} -436 {sn_x + 42:.1f} -398 '
        f'Q{sn_x + 18:.1f} -386 {sn_x + 14:.1f} -342 Q26 -302 24 -276 Z" fill="{c1}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M{sn_x - 8:.1f} -382 Q{sn_x + 8:.1f} -392 {sn_x + 22:.1f} -380" fill="none" stroke="{gd}" stroke-width="4.5"/>'
    )
    mouth_f = (
        f'<path d="M-74 -234 Q0 -212 74 -234 Q54 -198 0 -196 Q-54 -198 -74 -234 Z" fill="#a83630" stroke="{INK}" stroke-width="4.5"/>'
        + "".join(f'<path d="M{-54 + i * 24} -232 L{-47 + i * 24} -214 L{-40 + i * 24} -232 Z" fill="#f4ebd4" stroke="{INK}" stroke-width="2"/>' for i in range(5))
    )
    ey = eye(-58, -310, 10.5, "dragon") + eye(58, -310, 10.5, "dragon")

    svg_body = f'<g transform="translate(0 {bob:.1f}) rotate({bank_roll:.2f} 0 -260)">{tail_back}{flippers}{body_u}{belly}{sad}</g>'
    fg_body = f'<g transform="translate(0 {bob:.1f}) rotate({bank_roll:.2f} 0 -260)">{head_u}{mouth_f}{snout_f}{ey}</g>'
    seat_x, seat_y = _rot_pt(0.0, -356.0 + bob, 0.0, -260.0 + bob, bank_roll)
    fx_back = _makara_wave_ripples(p, view="front", y_water=-110.0, intensity=ms["ripple_intensity"], layer="back") if ripples else ""
    fx_front = _makara_wave_ripples(p, view="front", y_water=-96.0, intensity=ms["ripple_intensity"], layer="front") if ripples else ""
    return AnimatedMount(
        "makara",
        svg_body,
        (seat_x, seat_y),
        ground_shadow="",
        fx_back=fx_back,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=mode,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=0.10,
        speed=ms["speed"],
        bank_roll=bank_roll,
    )


def animate_aquatic(
    species="makara",
    phase=0.0,
    mode="water_surge",
    x=0.0,
    y=0.0,
    scale=1.0,
    flip=False,
    ripples=True,
    shadow=False,
    view="side",
    **kwargs,
):
    """Build an articulated, placed AnimatedMount for an aquatic vahana (Makara) in side, 3/4, or front view."""
    sp = str(species).lower().strip()
    p = _safe_phase(phase, 0.0)
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    scale = _safe_scale(scale, 1.0)
    v = _norm_view(view)
    camera_pitch_deg = kwargs.get("camera_pitch_deg", None)
    if _is_unified_overhead(view, camera_pitch_deg):
        mt = _build_unified_overhead_mount(
            sp, phase=p, mode=mode, view=view, camera_pitch_deg=camera_pitch_deg,
            altitude_px=kwargs.get("altitude_px", kwargs.get("altitude", 0.0)),
            bank_deg=kwargs.get("bank_deg", None), shadow=shadow,
        )
        return mt.place(x, y, scale, flip=flip)
    if sp not in AQUATIC_SPECIES:
        raise ValueError(f"Unsupported aquatic species: {species!r}. Expected one of {AQUATIC_SPECIES}")
    if v == "front":
        mt = _build_makara_front_frame(p, mode=mode, ripples=ripples, shadow=shadow)
        return mt.place(x, y, scale, flip=flip)
    mt = _build_makara_frame(p, mode=mode, ripples=ripples, shadow=shadow)
    if v == "three_quarter":
        mt = _apply_three_quarter_quad(mt, "makara", p, mode)
    return mt.place(x, y, scale, flip=flip)


# ---------------------------------------------------------------------------
# Articulated Sacred Tortoise Vahana Builder: KURMA (Cosmic Tortoise)
# Steady sacred tortoise stride with gentle hexagonal-carapace bob & locked seat
# ---------------------------------------------------------------------------
def _kurma_hex_scute(cx, cy, rx, ry, col, rim_col="#fff2be"):
    """Domed hexagonal carapace scute plate with concentric growth-ring bevel and sunlit rim."""
    pts = [(cx + rx * math.cos(math.radians(60 * i)), cy + ry * math.sin(math.radians(60 * i))) for i in range(6)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    ipts = [(cx + rx * 0.64 * math.cos(math.radians(60 * i)), cy + ry * 0.64 * math.sin(math.radians(60 * i))) for i in range(6)]
    id_ = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in ipts) + " Z"
    hi = f"M{pts[3][0]:.1f} {pts[3][1]:.1f} L{pts[4][0]:.1f} {pts[4][1]:.1f} L{pts[5][0]:.1f} {pts[5][1]:.1f}"
    dk = mix(col, "#241812", 0.38)
    lt = mix(col, "#faf2dc", 0.30)
    return (
        f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="{id_}" fill="{lt}" stroke="{dk}" stroke-width="2.4" opacity=".82"/>'
        f'<path d="{hi}" fill="none" stroke="{rim_col}" stroke-width="3.0" opacity=".74" stroke-linecap="round"/>'
    )


def _kurma_lotus_rim_band(x0, x1, y, n=11, h=30, arch=14):
    """Ornate lotus-carved golden carapace rim (padma-pitha border) with sculpted petals & gem studs."""
    mx = (x0 + x1) / 2.0
    w = x1 - x0
    o = (
        f'<path d="M{x0 - 8:.1f} {y - 8:.1f} Q{mx:.1f} {y - 8 + arch:.1f} {x1 + 8:.1f} {y - 8:.1f} '
        f'L{x1 + 12:.1f} {y + h - 6:.1f} Q{mx:.1f} {y + h + arch:.1f} {x0 - 12:.1f} {y + h - 6:.1f} Z" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/>'
    )
    step = w / max(1, n)
    for i in range(n):
        px = x0 + (i + 0.5) * step
        dy = arch * math.sin((i + 0.5) / n * math.pi)
        pw = step * 0.48
        pcol = "#f4c848" if i % 2 == 0 else "#e29e2c"
        o += (
            f'<path d="M{px - pw:.1f} {y + dy - 4:.1f} Q{px:.1f} {y + dy + h + 4:.1f} {px + pw:.1f} {y + dy - 4:.1f} '
            f'Q{px:.1f} {y + dy - 14:.1f} {px - pw:.1f} {y + dy - 4:.1f} Z" fill="{pcol}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M{px - pw * 0.5:.1f} {y + dy - 2:.1f} Q{px:.1f} {y + dy + h * 0.55:.1f} {px + pw * 0.5:.1f} {y + dy - 2:.1f}" '
            f'fill="none" stroke="#fff4c4" stroke-width="2.0" opacity=".82"/>'
        )
        if i % 2 == 0:
            jcol = ["#b82824", "#487c54", "#d86424"][(i // 2) % 3]
            o += f'<circle cx="{px:.1f}" cy="{y + dy + 6:.1f}" r="4.0" fill="{jcol}" stroke="{INK}" stroke-width="1.6"/>'
    o += f'<path d="M{x0 - 6:.1f} {y - 8:.1f} Q{mx:.1f} {y - 8 + arch:.1f} {x1 + 6:.1f} {y - 8:.1f}" fill="none" stroke="#fff4c4" stroke-width="3.6" opacity=".86"/>'
    return o


def _kurma_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, skin_col, skin_dk, is_far=False):
    """Sturdy elephantine tortoise leg with warm ivory claws and golden anklet."""
    mid_x = (hip_x + foot_x) * 0.5 + (8.0 if not is_far else 4.0)
    mid_y = (hip_y + foot_y) * 0.5 - 4.0
    ld = tube([(hip_x, hip_y), (mid_x, mid_y), (foot_x, foot_y - 22.0)], [44 if not is_far else 38, 36 if not is_far else 31, 30 if not is_far else 26])
    leg_svg, lcid = U([ld], skin_dk if is_far else skin_col, (min(hip_x, foot_x) - 56, hip_y - 16, max(hip_x, foot_x) + 64, foot_y + 12), shade=0.22, light=0.28 if not is_far else 0.14)
    sc = ""
    if not is_far:
        sc = cl(
            lcid,
            "".join(
                f'<path d="M{mid_x - 16 + i * 14:.1f} {mid_y - 14 + r * 22:.1f} q7 8 14 0" stroke="{skin_dk}" stroke-width="2.6" opacity=".62"/>'
                for r in range(2) for i in range(3)
            ),
        )
    claws = (
        f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({max(-18.0, min(18.0, foot_ang)):.1f})">'
        + "".join(
            f'<path d="M{6 + i * 11:.1f} {-18 + i * 2:.1f} q15 2 17 13 q-11 2 -18 -4 Z" fill="#efe2c2" stroke="{INK}" stroke-width="3.0"/>'
            for i in range(3)
        )
        + (f'<path d="M-28 -44 Q0 -34 28 -44" fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>' if not is_far else "")
        + "</g>"
    )
    return leg_svg + sc + claws


def _build_kurma_frame(phase, gait_name="sacred_stride", dust=True, shadow=True):
    """Sacred Kurma cosmic tortoise (side view): steady grounded 4-beat tortoise stride with
    gentle hexagonal-carapace bob, ornate lotus-carved golden rim, swaying neck bell, and locked apex seat."""
    p = _safe_phase(phase, 0.0)
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["sacred_stride"])
    w = 2.0 * math.pi * p
    # Gentle, steady cosmic carapace bob (low-frequency, dignified rhythm)
    bob = -gs["bob_amp"] * 0.78 * (0.5 - 0.5 * math.cos(2.0 * w))
    bounce_vel = -gs["bob_amp"] * 0.78 * 2.0 * math.pi * math.sin(2.0 * w)
    pitch = gs["pitch_bias"] + gs["pitch_amp"] * 0.75 * math.sin(w - 0.30)
    lift_frac = 0.06 + 0.06 * abs(math.sin(w))

    skin = "#6e8458"
    skin_dk = mix(skin, "#1a1030", 0.32)
    skin_lt = "#a8bc8e"
    amber = "#d6942e"
    amber_hi = "#e8ae42"
    jade = "#4e7c58"
    jade_hi = "#64946c"

    p_nh, p_fh, p_nf, p_ff = gs["phases"]
    st = max(0.62, gs["stance_frac"])
    sx, ly = min(68.0, gs["stride_x"] * 0.90), min(36.0, gs["lift_y"] * 0.85)
    nh_dx, nh_dy, nh_ang, _, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
    fh_dx, fh_dy, fh_ang, _, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
    nf_dx, nf_dy, nf_ang, _, nf_imp = _leg_cycle_state(p + p_nf, st, sx, ly, is_hind=False)
    ff_dx, ff_dy, ff_ang, _, ff_imp = _leg_cycle_state(p + p_ff, st, sx, ly, is_hind=False)

    nh_fx, nh_fy = -172.0 + nh_dx, nh_dy
    fh_fx, fh_fy = -124.0 + fh_dx, fh_dy
    nf_fx, nf_fy = 152.0 + nf_dx, nf_dy
    ff_fx, ff_fy = 96.0 + ff_dx, ff_dy

    pivot_x, pivot_y = 0.0, -240.0 + bob
    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    far_legs = (
        _kurma_leg_geom(84.0, -142.0, ff_loc[0], ff_loc[1], ff_ang - pitch, skin, skin_dk, is_far=True)
        + _kurma_leg_geom(-134.0, -142.0, fh_loc[0], fh_loc[1], fh_ang - pitch, skin, skin_dk, is_far=True)
    )
    near_legs = (
        _kurma_leg_geom(144.0, -142.0, nf_loc[0], nf_loc[1], nf_ang - pitch, skin, skin_dk, is_far=False)
        + _kurma_leg_geom(-182.0, -142.0, nh_loc[0], nh_loc[1], nh_ang - pitch, skin, skin_dk, is_far=False)
    )

    tail_sw = 6.0 * math.sin(w - 0.5)
    tail = f'<g transform="translate(-228 -126) rotate({tail_sw:.1f}) translate(228 126)">' + part("M-230 -138 Q-274 -128 -296 -104 Q-264 -96 -224 -116 Z", skin, (-302, -144, -220, -92), shade=0.22, light=0.28) + "</g>"

    # Wise arched scaly neck & head with gentle stride nod and swaying temple bell
    head_nod = 4.2 * math.sin(w - 0.25)
    head_ext = 7.0 * math.cos(w)
    neck_d = blob([(164, -172), (222 + head_ext * 0.4, -198), (266 + head_ext, -248), (294 + head_ext, -236), (264 + head_ext * 0.5, -168), (206, -124)])
    head_d = blob([(252 + head_ext, -256), (298 + head_ext, -288), (356 + head_ext, -276), (382 + head_ext, -240), (368 + head_ext, -206), (316 + head_ext, -198), (264 + head_ext, -214)])
    hd_u, hcid = U([neck_d, head_d], skin, (158, -296, 398, -118), shade=0.20, light=0.38)
    hd_det = cl(
        hcid,
        f'<path d="M{312 + head_ext:.1f} -218 Q{346 + head_ext:.1f} -214 {374 + head_ext:.1f} -226" stroke="{skin_dk}" stroke-width="4.2" opacity=".78"/>'
        f'<path d="M{214 + head_ext * 0.4:.1f} -168 Q{236 + head_ext * 0.5:.1f} -156 {248 + head_ext * 0.6:.1f} -176 M{236 + head_ext * 0.5:.1f} -196 Q{256 + head_ext * 0.6:.1f} -184 {268 + head_ext * 0.7:.1f} -204" stroke="{skin_dk}" stroke-width="3.4" opacity=".62"/>'
        + _sun_rim(f"M{264 + head_ext:.1f} -264 Q{314 + head_ext:.1f} -286 {364 + head_ext:.1f} -264", skin_lt, 4.0, 0.74),
    )
    bell_sw = 12.0 * math.sin(w - 0.55)
    collar = (
        f'<path d="M188 -182 Q216 -150 228 -126" fill="none" stroke="{INK}" stroke-width="14"/>'
        f'<path d="M188 -182 Q216 -150 228 -126" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
        + _swing_bell(234, -126, 0.84, bell_sw)
    )
    head_grp = (
        f'<g transform="rotate({head_nod:.2f} 214 -164)">{hd_u}{hd_det}{collar}'
        f'<circle cx="{364 + head_ext:.1f}" cy="-244" r="4" fill="{INK}" stroke="none"/>'
        + eye(324 + head_ext, -252, 9.2, "tortoise")
        + "</g>"
    )

    # Monumental domed sacred carapace with hexagonal warm-amber & warm-sage-jade scutes
    dome_d = "M-246 -136 C-246 -288 -144 -392 0 -398 C144 -392 238 -286 236 -136 Q0 -116 -246 -136 Z"
    dome, dcid = U([dome_d], "#5c7c56", (-254, -406, 244, -112), shade=0.24, light=0.34)
    scutes_inner = (
        _kurma_hex_scute(-72, -350, 56, 36, jade_hi) + _kurma_hex_scute(64, -350, 56, 36, jade_hi)
        + _kurma_hex_scute(-4, -334, 60, 38, amber_hi)
        + _kurma_hex_scute(-144, -284, 58, 36, amber) + _kurma_hex_scute(-4, -264, 66, 40, jade) + _kurma_hex_scute(136, -284, 58, 36, amber)
        + _kurma_hex_scute(-206, -214, 52, 34, jade_hi) + _kurma_hex_scute(-84, -206, 62, 38, amber_hi) + _kurma_hex_scute(76, -206, 62, 38, amber_hi) + _kurma_hex_scute(198, -214, 52, 34, jade_hi)
        + _kurma_hex_scute(-154, -148, 58, 34, jade) + _kurma_hex_scute(-4, -146, 64, 34, jade_hi) + _kurma_hex_scute(144, -148, 58, 34, jade)
        + _sun_rim("M-206 -252 C-156 -354 -64 -392 56 -388", "#fff4c8", 4.8, 0.78)
    )
    scutes = cl(dcid, scutes_inner)
    rim = _kurma_lotus_rim_band(-248, 238, -138, n=12, h=30, arch=14)
    seat_pad = (
        f'<path d="M-86 -386 Q0 -414 86 -386 L74 -364 Q0 -350 -74 -364 Z" fill="#b82c26" stroke="{INK}" stroke-width="5.2"/>'
        f'<path d="M-76 -384 Q0 -404 76 -384" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
    )

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -240)">'
        f'{far_legs}{tail}{head_grp}{near_legs}{dome}{scutes}{rim}{seat_pad}</g>'
    )
    seat_x, seat_y = _rot_pt(0.0, -396.0 + bob, pivot_x, pivot_y, pitch)

    impacts = [(fx, imp, is_f) for fx, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)) if imp is not None]
    fx_front = _dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"] * 0.85, col="#d8bc88") if dust else ""
    gsh = _dynamic_shadow(0, 12, 248, 22, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "kurma",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=p,
        mode=gait_name,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _build_kurma_front_frame(phase, gait_name="sacred_stride", dust=True, shadow=True):
    """True front-view sacred Kurma cosmic tortoise with steady alternating stride,
    gentle hexagonal-carapace bob/roll, Vaishnava tilak head, and locked apex seat."""
    p = _safe_phase(phase, 0.0)
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["sacred_stride"])
    w = 2.0 * math.pi * p
    bob = -gs["bob_amp"] * 0.72 * (0.5 - 0.5 * math.cos(2.0 * w))
    bounce_vel = -gs["bob_amp"] * 0.72 * 2.0 * math.pi * math.sin(2.0 * w)
    body_roll = 2.4 * math.sin(w)
    lift_frac = 0.06 + 0.05 * abs(math.sin(w))

    skin = "#6e8458"
    skin_dk = mix(skin, "#1a1030", 0.32)
    skin_lt = "#a8bc8e"
    amber = "#d6942e"
    amber_hi = "#e8ae42"
    jade = "#4e7c58"
    jade_hi = "#64946c"

    l_lift = max(0.0, math.sin(w))
    r_lift = max(0.0, math.sin(w + math.pi))

    def _kleg_f(x_base, lift, far=False):
        c = skin_dk if far else skin
        dy = -22.0 * lift if not far else -14.0 * lift
        fx = x_base + (12.0 if x_base > 0 else -12.0)
        ld = tube([(x_base, -138.0), (x_base + (8.0 if x_base > 0 else -8.0), -78.0 + dy * 0.6), (fx, -26.0 + dy)], [42, 34, 30])
        s, _ = U([ld], c, (x_base - 56, -150, x_base + 56, 10), shade=0.22, light=0.30 if not far else 0.14)
        claws = "".join(
            f'<path d="M{fx + dx:.1f} {-22 + dy:.1f} Q{fx + dx:.1f} {-2 + dy:.1f} {fx + dx + (3 if dx >= 0 else -3):.1f} {dy:.1f} '
            f'Q{fx + dx + 8:.1f} {-8 + dy:.1f} {fx + dx + 6:.1f} {-22 + dy:.1f} Z" fill="#efe2c2" stroke="{INK}" stroke-width="3"/>'
            for dx in (-20, -4, 12)
        )
        ank = f'<path d="M{fx - 30:.1f} {-44 + dy:.1f} Q{fx:.1f} {-34 + dy:.1f} {fx + 30:.1f} {-44 + dy:.1f}" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/>'
        return s + claws + ank

    legs = _kleg_f(-156.0, r_lift, True) + _kleg_f(156.0, l_lift, True) + _kleg_f(-118.0, l_lift, False) + _kleg_f(118.0, r_lift, False)

    dome_d = "M-208 -134 C-212 -282 -124 -384 0 -388 C124 -384 212 -282 208 -134 Q0 -114 -208 -134 Z"
    dome, dcid = U([dome_d], "#5c7c56", (-216, -396, 216, -110), shade=0.24, light=0.34)
    scutes_inner = (
        _kurma_hex_scute(0, -342, 56, 36, amber_hi)
        + _kurma_hex_scute(-92, -304, 52, 34, jade_hi) + _kurma_hex_scute(92, -304, 52, 34, jade_hi)
        + _kurma_hex_scute(0, -264, 62, 40, jade)
        + _kurma_hex_scute(-108, -226, 56, 36, amber) + _kurma_hex_scute(108, -226, 56, 36, amber)
        + _kurma_hex_scute(-182, -214, 44, 32, jade_hi) + _kurma_hex_scute(182, -214, 44, 32, jade_hi)
        + _kurma_hex_scute(0, -184, 64, 38, amber_hi)
        + _kurma_hex_scute(-110, -156, 56, 32, jade) + _kurma_hex_scute(110, -156, 56, 32, jade)
        + _sun_rim("M-178 -244 C-140 -344 -60 -382 40 -380", "#fff4c8", 4.5, 0.74)
    )
    scutes = cl(dcid, scutes_inner)
    rim = _kurma_lotus_rim_band(-210, 210, -138, n=11, h=30, arch=14)
    seat_pad = (
        f'<ellipse cx="0" cy="-384" rx="74" ry="18" fill="#b82c26" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-64 -384 Q0 -368 64 -384" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
    )

    head_y = 5.0 * math.sin(2.0 * w)
    neck_d = blob([(-44, -154), (44, -154), (50, -210 + head_y), (-50, -210 + head_y)])
    head_d = blob([(-58, -226 + head_y), (0, -258 + head_y), (58, -226 + head_y), (52, -166 + head_y), (0, -144 + head_y), (-52, -166 + head_y)])
    hd, hcid = U([neck_d, head_d], skin, (-66, -264 + head_y, 66, -138), shade=0.20, light=0.38)
    hd_det = cl(
        hcid,
        f'<path d="M-36 {-174 + head_y:.1f} Q0 {-158 + head_y:.1f} 36 {-174 + head_y:.1f}" stroke="{skin_dk}" stroke-width="4.2" opacity=".76"/>'
        f'<path d="M-28 {-240 + head_y:.1f} Q0 {-252 + head_y:.1f} 28 {-240 + head_y:.1f}" stroke="{skin_lt}" stroke-width="5.5" opacity=".72" stroke-linecap="round"/>',
    )
    tilak = (
        f'<path d="M-9 {-242 + head_y:.1f} L0 {-218 + head_y:.1f} L9 {-242 + head_y:.1f}" fill="none" stroke="#fff6d8" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M0 {-240 + head_y:.1f} V{-220 + head_y:.1f}" stroke="#d84228" stroke-width="3.4" stroke-linecap="round"/>'
    )
    bell_sw_f = 12.0 * math.sin(w - 0.5)
    collar = f'<path d="M-48 -154 Q0 -132 48 -154" fill="none" stroke="{GOLD}" stroke-width="9"/>' + _swing_bell(0, -136, sc=0.86, swing_deg=bell_sw_f)
    eyes = eye(-28, -212 + head_y, 8.2, "tortoise") + eye(28, -212 + head_y, 8.2, "tortoise")
    nostrils = f'<circle cx="-9" cy="{-186 + head_y:.1f}" r="3.2" fill="{INK}" stroke="none"/><circle cx="9" cy="{-186 + head_y:.1f}" r="3.2" fill="{INK}" stroke="none"/>'

    svg_body = f'<g transform="translate(0 {bob:.1f}) rotate({body_roll:.2f} 0 -240)">{legs}{seat_pad}{dome}{scutes}{rim}</g>'
    fg_body = f'<g transform="translate(0 {bob:.1f}) rotate({body_roll:.2f} 0 -240)">{collar}{hd}{hd_det}{tilak}{eyes}{nostrils}</g>'
    seat_x, seat_y = _rot_pt(0.0, -388.0 + bob, 0.0, -240.0 + bob, body_roll)
    fx_front = _front_dust_clouds(p, speed=gs["speed"], scale=gs["dust_scale"] * 0.78, spread_x=154.0, col="#d8bc88") if dust else ""
    gsh = _dynamic_shadow(0, 14, 212, 24, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "kurma",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )


def animate_quadruped(
    species="simha",
    phase=0.0,
    gait="gallop",
    x=0.0,
    y=0.0,
    scale=1.0,
    flip=False,
    dust=True,
    shadow=True,
    view="side",
    **kwargs,
):
    """Build an articulated, placed AnimatedMount for a quadruped vahana in side, 3/4, or front view.

    species: 'simha' (or 'lion', 'narasimhi'), 'nandi', 'airavata', 'mahisha'
    phase: cycle phase in [0, 1)
    gait: 'walk' | 'march' | 'trot' | 'gallop' | 'charge' | 'pounce_maul' | 'tusk_charge' | 'horn_charge'
    view: 'side' | 'three_quarter' | 'front'
    """
    sp = str(species).lower().strip()
    p = _safe_phase(phase, 0.0)
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    scale = _safe_scale(scale, 1.0)
    v = _norm_view(view)
    camera_pitch_deg = kwargs.get("camera_pitch_deg", None)
    if _is_unified_overhead(view, camera_pitch_deg):
        mt = _build_unified_overhead_mount(
            sp, phase=p, mode=gait, view=view, camera_pitch_deg=camera_pitch_deg,
            altitude_px=kwargs.get("altitude_px", kwargs.get("altitude", None)),
            bank_deg=kwargs.get("bank_deg", None), dust=dust, shadow=shadow,
        )
        return mt.place(x, y, scale, flip=flip)
    if v == "front":
        if sp in ("simha", "lion"):
            mt = _build_simha_front_frame(p, gait, col=kwargs.get("col", "#d9a05a"), mane=kwargs.get("mane", ("#c8742a", "#8e4a1c")), dust=dust, shadow=shadow)
        elif sp == "narasimhi":
            mt = _build_simha_front_frame(p, gait, col=kwargs.get("col", "#e8c070"), mane=kwargs.get("mane", ("#a8501c", "#6a2a10")), dust=dust, shadow=shadow)
            mt.name = "narasimhi"
        elif sp == "nandi":
            mt = _build_bovine_front_frame(p, gait, is_nandi=True, dust=dust, shadow=shadow)
        elif sp == "mahisha":
            mt = _build_bovine_front_frame(p, gait, is_nandi=False, dust=dust, shadow=shadow)
        elif sp == "airavata":
            mt = _build_airavata_front_frame(p, gait, dust=dust, shadow=shadow)
        elif sp in ("ashva", "horse"):
            mt = _build_ashva_front_frame(p, gait, col=kwargs.get("col", "#b86b3a"), mane_col=kwargs.get("mane_col", "#4a2816"), dust=dust, shadow=shadow)
        elif sp in ("mesha", "ram"):
            mt = _build_mesha_front_frame(p, gait, dust=dust, shadow=shadow)
        elif sp in ("kurma", "tortoise", "turtle"):
            mt = _build_kurma_front_frame(p, gait, dust=dust, shadow=shadow)
        else:
            raise ValueError(f"Unsupported quadruped species: {species!r}. Expected one of {QUADRUPED_SPECIES}")
        return mt.place(x, y, scale, flip=flip)

    if sp in ("simha", "lion"):
        mt = _build_simha_frame(p, gait, col=kwargs.get("col", "#d9a05a"), mane=kwargs.get("mane", ("#c8742a", "#8e4a1c")), dust=dust, shadow=shadow)
    elif sp == "narasimhi":
        mt = _build_simha_frame(p, gait, col=kwargs.get("col", "#e8c070"), mane=kwargs.get("mane", ("#a8501c", "#6a2a10")), dust=dust, shadow=shadow)
        mt.name = "narasimhi"
    elif sp == "nandi":
        mt = _build_bovine_frame(p, gait, is_nandi=True, dust=dust, shadow=shadow)
    elif sp == "mahisha":
        mt = _build_bovine_frame(p, gait, is_nandi=False, dust=dust, shadow=shadow)
    elif sp == "airavata":
        mt = _build_airavata_frame(p, gait, dust=dust, shadow=shadow)
    elif sp in ("ashva", "horse"):
        mt = _build_ashva_frame(p, gait, col=kwargs.get("col", "#b86b3a"), mane_col=kwargs.get("mane_col", "#4a2816"), dust=dust, shadow=shadow)
    elif sp in ("mesha", "ram"):
        mt = _build_mesha_frame(p, gait, dust=dust, shadow=shadow)
    elif sp in ("kurma", "tortoise", "turtle"):
        mt = _build_kurma_frame(p, gait, dust=dust, shadow=shadow)
    else:
        raise ValueError(f"Unsupported quadruped species: {species!r}. Expected one of {QUADRUPED_SPECIES}")
    if v == "three_quarter":
        mt = _apply_three_quarter_quad(mt, sp, p, gait)
    elif v in AERIAL_VIEWS:
        if sp == "airavata":
            mt = _apply_aerial_airavata(mt, p, gait, v)
        else:
            mt = _apply_three_quarter_quad(mt, sp, p, gait)
    return mt.place(x, y, scale, flip=flip)


# ---------------------------------------------------------------------------
# Articulated Avian Flight & Wingbeat Builders: GARUDA, HAMSA, PEACOCK (Mayura)
# ---------------------------------------------------------------------------
def _feather_leaf(x, y, ang, L_len, w, col, bend_bias=0.14):
    """Curved cut-paper raptor/bird feather with rachis shaft, organic tip-lag bend, and sunlit leading rim."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    bend = float(bend_bias) * L_len
    ex, ey = x + L_len * ca - bend * sa, y - L_len * sa - bend * ca
    nx, ny = -sa * w, -ca * w
    mx, my = x + L_len * 0.52 * ca - bend * 0.14 * sa, y - L_len * 0.52 * sa - bend * 0.14 * ca
    tx, ty = x + L_len * 0.80 * ca - bend * 0.48 * sa, y - L_len * 0.80 * sa - bend * 0.48 * ca
    d = (
        f"M{x:.0f} {y:.0f} Q{mx + nx:.0f} {my + ny:.0f} {tx + nx * .45:.0f} {ty + ny * .45:.0f} "
        f"Q{ex + nx * .12:.0f} {ey + ny * .12:.0f} {ex:.0f} {ey:.0f} "
        f"Q{tx - nx * .62:.0f} {ty - ny * .62:.0f} {mx - nx * .85:.0f} {my - ny * .85:.0f} Z"
    )
    rim_c = mix(col, "#fff3b8", 0.58)
    return (
        part(d, col, (min(x, ex) - w, min(y, ey) - w, max(x, ex) + w, max(y, ey) + w), shade=0.22, light=0.34)
        + f'<path d="M{x:.0f} {y:.0f} Q{mx:.0f} {my:.0f} {ex * .92 + x * .08:.0f} {ey * .92 + y * .08:.0f}" fill="none" stroke="{mix(col, "#1a1030", .40)}" stroke-width="2.6" opacity=".72"/>'
        + _sun_rim(f"M{mx + nx * .72:.0f} {my + ny * .72:.0f} Q{tx + nx * .35:.0f} {ty + ny * .35:.0f} {ex:.0f} {ey:.0f}", rim_c, 2.8, 0.80)
    )


def _wingbeat_kinematics(phase, fspec, is_glide=False, mode="wingbeat"):
    """Multi-joint avian flight kinematics: shoulder->elbow->wrist leads while outer primary feathers
    lag cleanly by 0.12-0.18 cycle offset, with slotted aerodynamic downstroke separation,
    tucked upstroke folding, responsive tail-feather rudder flare, banking tilt, and sinusoidal gliding buoyancy."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    tip_lag_phase = max(0.12, min(0.18, _safe_num(fspec.get("tip_lag_phase", 0.15), 0.15)))
    w_mid = 2.0 * math.pi * ((p - tip_lag_phase * 0.48) % 1.0)
    w_outer = 2.0 * math.pi * ((p - tip_lag_phase) % 1.0)
    m_low = str(mode or "wingbeat").lower().strip()
    is_swoop = m_low in ("swoop", "dive", "dive_strike", "aerial_lance")
    is_hover = m_low in ("hover", "hover_glide")

    if is_glide:
        # Majestic dihedral glide with thermal buoyancy undulation & subtle 0.13-0.14 outer-tip flex lag
        elev_inner = 0.46 + 0.15 * math.cos(w)
        elev_elbow = 0.48 + 0.15 * math.cos(w_mid)
        elev_outer = 0.50 + 0.18 * math.cos(w_outer)
        d_elev = -0.15 * math.sin(w)
        tip_lag = max(-0.85, min(0.85, (elev_outer - elev_inner) * 2.1 + 0.16 * math.sin(w_outer)))
        tuck_fold = 0.08 + 0.06 * max(0.0, d_elev)
        slot_sep = 0.56 + 0.22 * max(0.0, -d_elev) + 0.14 * (0.5 + 0.5 * math.cos(w_outer))
    elif is_swoop:
        # Swept-back predator banking swoop with strong outer primary flex lag (0.16-0.17 cycle)
        elev_inner = 0.34 + 0.48 * math.cos(w) + 0.10 * math.sin(2.0 * w)
        elev_elbow = 0.36 + 0.48 * math.cos(w_mid) + 0.10 * math.sin(2.0 * w_mid)
        elev_outer = 0.38 + 0.52 * math.cos(w_outer) + 0.10 * math.sin(2.0 * w_outer)
        d_elev = -0.48 * math.sin(w) + 0.20 * math.cos(2.0 * w)
        tip_lag = max(-1.25, min(1.25, (elev_outer - elev_inner) * 1.62 - 0.38 * d_elev))
        tuck_fold = 0.24 + 0.38 * max(0.0, d_elev)
        slot_sep = 0.76 + 0.36 * max(0.0, -d_elev)
    else:
        # Full dynamic multi-joint wingbeat: inner wing leads, outer primaries lag by 0.15-0.18 cycle
        elev_inner = max(-1.04, min(1.04, math.cos(w) + 0.20 * math.sin(2.0 * w)))
        elev_elbow = max(-1.04, min(1.04, math.cos(w_mid) + 0.20 * math.sin(2.0 * w_mid)))
        elev_outer = max(-1.12, min(1.12, math.cos(w_outer) + 0.22 * math.sin(2.0 * w_outer)))
        d_elev = -math.sin(w) + 0.36 * math.cos(2.0 * w)
        # v82 Track D: enhanced primary feather-tip whip inflection at stroke reversal
        tip_lag = max(-1.35, min(1.35, (elev_outer - elev_inner) * 1.48 - 0.46 * d_elev))
        tuck_fold = max(0.0, min(1.0, 0.84 * max(0.0, d_elev)))
        slot_sep = max(0.0, min(1.22, 0.98 * max(0.0, -d_elev) + 0.24 * max(0.0, tip_lag)))

    elev = elev_inner
    downstroke_power = max(0.0, -d_elev)
    upstroke_recov = max(0.0, d_elev)
    sweep_x = math.sin(w)
    spread = max(0.58, min(1.32, 0.84 + 0.40 * downstroke_power - 0.28 * upstroke_recov))

    # Natural sinusoidal gliding buoyancy lift + counter-phase wingbeat lift
    buoyancy_amp = _safe_num(fspec.get("buoyancy_amp", 12.0 if is_glide else 7.5), 10.0)
    glide_buoyancy_dy = -buoyancy_amp * (0.68 * math.sin(w - 0.32) + 0.22 * math.sin(2.0 * w - 0.55))
    body_dy = -fspec["lift_amp"] * (0.5 + 0.5 * math.sin(w - 0.62)) + glide_buoyancy_dy * (1.0 if is_glide else 0.38)
    body_vel = (
        -fspec["lift_amp"] * 0.5 * math.cos(w - 0.62) * 2.0 * math.pi
        - buoyancy_amp * (0.68 * math.cos(w - 0.32) + 0.44 * math.cos(2.0 * w - 0.55)) * 2.0 * math.pi * (1.0 if is_glide else 0.38)
    )
    body_pitch = fspec["pitch_bias"] - fspec["pitch_amp"] * math.sin(w - 0.25)

    # Responsive banking roll + tail-feather rudder flaring during banking turns and landing/hover flares
    bank_amp = _safe_num(fspec.get("bank_amp", 5.0), 5.0)
    bank_roll = bank_amp * math.sin(w - 0.22) + (1.6 * math.cos(2.0 * w) if is_swoop else 0.0)
    landing_flare = 0.42 if is_hover else (0.34 if m_low in ("aerial_takeoff", "swoop", "dive_strike") else 0.12)
    rudder_flare = min(1.0, landing_flare + 0.42 * min(1.0, abs(bank_roll) / max(3.5, bank_amp)) + 0.28 * downstroke_power)
    rudder_tilt = bank_roll * 1.45
    tail_spread = fspec["tail_spread_base"] + fspec["tail_spread_amp"] * (
        0.52 * downstroke_power + 0.28 * rudder_flare + 0.20 * max(0.0, tip_lag)
    )
    tail_flutter = 0.13 * math.sin(w - 1.15)
    return dict(
        elev=elev,
        elev_inner=elev_inner,
        elev_elbow=elev_elbow,
        elev_outer=elev_outer,
        tip_lag_phase=tip_lag_phase,
        slot_sep=slot_sep,
        tuck_fold=tuck_fold,
        sweep_x=sweep_x,
        spread=spread,
        downstroke=downstroke_power,
        upstroke=upstroke_recov,
        tip_lag=tip_lag,
        glide_buoyancy_dy=glide_buoyancy_dy,
        body_dy=body_dy,
        body_vel=body_vel,
        body_pitch=body_pitch,
        bank_roll=bank_roll,
        rudder_flare=rudder_flare,
        rudder_tilt=rudder_tilt,
        tail_spread=tail_spread,
        tail_flutter=tail_flutter,
    )


def _avian_wind_trails(
    phase,
    kin,
    view="side",
    species="garuda",
    y_base=-295.0,
    intensity=1.0,
    bank_roll=None,
):
    """Warm-gold & parchment aerodynamic wind-stream slipstream trails for Garuda, Hamsa, Mayura, and Uluka
    across front, 3/4, and side views. Strictly obeys warm Shin-chan crayon palette (0 pure white, 0 cold cyan)."""
    inten = _safe_num(intensity, 1.0)
    if inten <= 0.04:
        return ""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    v = _norm_view(view)
    sp = _MOUNT_SPECIES_ALIASES.get(str(species).lower().strip(), str(species).lower().strip())
    elev = _safe_num(kin.get("elev", 0.0), 0.0)
    down = _safe_num(kin.get("downstroke", 0.0), 0.0)
    slot = _safe_num(kin.get("slot_sep", 0.5), 0.5)
    bank = _safe_num(kin.get("bank_roll", 0.0) if bank_roll is None else bank_roll, 0.0)
    yb = _safe_num(y_base, -295.0)

    if sp == "hamsa":
        c_parch, c_gold, c_deep = "#fbf2da", "#d4ae58", "#a8843e"
    elif sp in ("peacock", "mayura"):
        c_parch, c_gold, c_deep = "#faf0d4", "#cfa43c", "#8c9c58"
    elif sp in ("uluka", "owl"):
        c_parch, c_gold, c_deep = "#f8ecd0", "#c99238", "#9c6a2a"
    else:
        c_parch, c_gold, c_deep = "#fbf2d8", "#d89a2c", "#b86d20"

    pulse = 0.90 + 0.36 * max(down, slot * 0.80)
    op_master = min(0.95, (0.68 + 0.26 * pulse) * min(1.50, inten))
    out = [f'<g class="avian-wind-trails" fill="none" stroke-linecap="round" opacity="{op_master:.3f}">']

    if v == "front":
        # Bilateral sweeping golden-parchment slipstream arcs tilting with banking roll
        tilt_rad = math.radians(bank * 0.85)
        for sg in (-1.0, 1.0):
            bank_dy = sg * math.sin(tilt_rad) * 140.0
            for k in range(3):
                u = (p + k * 0.31) % 1.0
                fade = 0.42 + 0.58 * math.sin(math.pi * u)
                r_in = 175.0 + k * 42.0 + u * 38.0
                r_out = r_in + (110.0 + 36.0 * inten - k * 14.0)
                x0 = sg * r_in
                y0 = yb - (110.0 - k * 58.0) * (0.4 + 0.6 * elev) + bank_dy
                x1 = sg * (r_in + (r_out - r_in) * 0.55)
                y1 = y0 - 24.0 + 18.0 * math.sin(w - k * 0.9) + bank_dy * 0.25
                x2 = sg * r_out
                y2 = y0 + (26.0 - 16.0 * down) + bank_dy * 0.35
                col = (c_gold, c_parch, c_deep)[k]
                sw = 5.4 - k * 1.1
                out.append(
                    f'<path d="M{x0:.1f} {y0:.1f} Q{x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f}" '
                    f'stroke="{col}" stroke-width="{sw:.1f}" opacity="{fade:.3f}"/>'
                )
        # Soft buoyant updraft ribbon under tail rudder
        buoy_y = yb + 128.0 + 12.0 * math.sin(w - 0.4)
        out.append(
            f'<path d="M-155 {buoy_y:.1f} Q0 {buoy_y - 26:.1f} 155 {buoy_y:.1f}" '
            f'stroke="{c_parch}" stroke-width="4.4" stroke-dasharray="26 14" opacity="0.68"/>'
        )
    else:
        # Side & 3/4 view layered slipstream currents from upper wingtip, mid-body, and tail rudder
        sx_v = 0.88 if v == "three_quarter" else 1.0
        tilt_slope = bank * 2.4
        ribbons = [
            (-132.0 - 56.0 * elev, 310.0, 6.8, c_gold, 0.06, -22.0),
            (-42.0 - 22.0 * elev, 355.0, 5.6, c_parch, 0.34, 14.0),
            (48.0 + 14.0 * elev, 285.0, 6.0, c_deep, 0.62, -16.0),
            (118.0, 245.0, 4.6, c_gold, 0.84, 16.0),
        ]
        for dy_r, base_len, sw_r, col_r, ph_off, wave_a in ribbons:
            u = (p + ph_off) % 1.0
            fade = 0.40 + 0.60 * math.sin(math.pi * u)
            head_x = (145.0 - u * 235.0) * sx_v
            L = (base_len + 58.0 * inten) * sx_v
            tail_x = head_x - L
            y0 = yb + dy_r + 10.0 * math.sin(w - ph_off * 6.0)
            ym = y0 + wave_a * math.sin(w - ph_off * 4.5) + tilt_slope * 0.45
            y1 = y0 + tilt_slope
            out.append(
                f'<path d="M{head_x:.1f} {y0:.1f} Q{(head_x + tail_x) * 0.5:.1f} {ym:.1f} {tail_x:.1f} {y1:.1f}" '
                f'stroke="{col_r}" stroke-width="{sw_r:.1f}" opacity="{fade:.3f}"/>'
            )
            if sw_r >= 4.8:
                # Subtle warm parchment highlight core along main golden slipstream
                out.append(
                    f'<path d="M{head_x - 14:.1f} {y0 - 2.5:.1f} Q{(head_x + tail_x) * 0.5:.1f} {ym - 3.0:.1f} {tail_x + 36:.1f} {y1 - 2.0:.1f}" '
                    f'stroke="{c_parch}" stroke-width="{sw_r * 0.42:.1f}" opacity="{min(0.92, fade * 1.05):.3f}"/>'
                )

    out.append("</g>")
    return "".join(out)


def _wingtip_slipstream_wisps(tip_pts, kin, sc_w=1.0, far=False):
    """Warm-gold aerodynamic slipstream wisps curling off primary wing-tip feathers on downstroke & upstroke."""
    if not tip_pts:
        return ""
    down = float(kin.get("downstroke", 0.0))
    up = float(kin.get("upstroke", 0.0))
    lag = float(kin.get("tip_lag", 0.0))
    strength = max(down * 1.10, up * 0.72, 0.28)
    op_base = (0.42 if far else 0.84) * min(1.0, strength)
    if op_base < 0.08:
        return ""
    out = ['<g class="wingtip-slipstream-wisps" fill="none" stroke-linecap="round">']
    cols = ("#e8b442", "#faf0d2", "#c98424")
    for idx, (tx, ty) in enumerate(tip_pts[:3]):
        L = (142.0 + 56.0 * strength - idx * 18.0) * sc_w
        arc_y = (-48.0 * lag + (20.0 if up > down else -30.0)) * sc_w
        c1x, c1y = tx - L * 0.42, ty + arc_y * 0.62
        ex, ey = tx - L, ty + arc_y
        curl_x, curl_y = ex - 22.0 * sc_w, ey + (18.0 if down >= up else -16.0) * sc_w
        sw = max(2.2, (5.2 - idx * 0.9) * sc_w)
        c_gold = cols[idx % len(cols)]
        op = op_base * (1.0 - 0.18 * idx)
        out.append(
            f'<path d="M{tx:.1f} {ty:.1f} Q{c1x:.1f} {c1y:.1f} {ex:.1f} {ey:.1f} '
            f'Q{curl_x:.1f} {curl_y:.1f} {ex - 8.0 * sc_w:.1f} {ey - 10.0 * sc_w:.1f}" '
            f'stroke="{c_gold}" stroke-width="{sw:.1f}" opacity="{op:.3f}"/>'
        )
        if not far and idx == 0:
            out.append(
                f'<path d="M{tx - 8:.1f} {ty:.1f} Q{c1x:.1f} {c1y - 4:.1f} {ex + 14:.1f} {ey:.1f}" '
                f'stroke="#fff8e0" stroke-width="{sw * 0.48:.1f}" opacity="{min(0.90, op * 1.1):.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _articulated_wing(ox, oy, kin, fspec, palette, scale_base=1.0, far=False, n_pri=7, n_sec=6):
    """Multi-joint 2.5D avian wing (shoulder -> elbow -> wrist -> outer primaries):
    inner wing leads while outer primaries lag cleanly by 0.12-0.18 cycle with slotted aerodynamic
    separation on downstroke, tucked wrist folding on upstroke, and warm-gold slipstream wisps."""
    c_pri, c_sec, c_cov, c_gdk = palette
    elev = _safe_num(kin.get("elev_inner", kin.get("elev", 0.0)), 0.0)
    elev_elbow = _safe_num(kin.get("elev_elbow", elev), elev)
    elev_outer = _safe_num(kin.get("elev_outer", elev), elev)
    sweep = _safe_num(kin.get("sweep_x", 0.0), 0.0)
    spread = _safe_num(kin.get("spread", 1.0), 1.0)
    upstroke = _safe_num(kin.get("upstroke", 0.0), 0.0)
    downstroke = _safe_num(kin.get("downstroke", 0.0), 0.0)
    tip_lag = _safe_num(kin.get("tip_lag", 0.0), 0.0)
    slot_sep = _safe_num(kin.get("slot_sep", downstroke), downstroke)
    tuck_fold = _safe_num(kin.get("tuck_fold", upstroke * 0.7), upstroke * 0.7)

    # Shoulder parallax for depth separation between far wing and near wing
    if far:
        sh_x = ox + 32.0 + fspec["fig8_x"] * sweep * 0.30
        sh_y = oy - 30.0 - 14.0 * elev
        sc_w = scale_base * 0.90
    else:
        sh_x = ox + fspec["fig8_x"] * sweep * 0.48
        sh_y = oy - 8.0 * elev
        sc_w = scale_base

    # Multi-joint wing skeleton: shoulder (0,0) -> elbow -> wrist
    # v82 Track D: Heroic elevated avian arch so wings sweep grandly clear of the rider's waist with crisp tip-lag!
    elev_eff = max(-0.62, min(1.14, elev * 0.82 + 0.36))
    elev_el_eff = max(-0.58, min(1.16, elev_elbow * 0.82 + 0.40))
    elev_out_eff = max(-0.72, min(1.18, elev_outer * 0.88 + 0.30))
    span_factor = 1.0 - 0.20 * tuck_fold + 0.14 * downstroke
    elbow_x = (-42.0 + 22.0 * downstroke - 16.0 * upstroke) * sc_w
    elbow_y = (-96.0 * elev_el_eff - 18.0 * upstroke) * sc_w
    fwd_bias = 42.0 * downstroke - 44.0 * tuck_fold
    wrist_x = ((-92.0 + fwd_bias - 46.0 * elev_eff) * span_factor) * sc_w
    wrist_y = ((-198.0 * elev_eff - 26.0 * upstroke) * (1.0 - 0.12 * tuck_fold)) * sc_w

    # Outer primaries driven by lagged outer-wing elevation (0.14-0.18 cycle behind inner arm!)
    t_inner = max(0.0, min(1.0, (1.0 - elev_eff) * 0.5))
    t_outer = max(0.0, min(1.0, (1.0 - elev_out_eff) * 0.5))
    inner_ang = 104.0 + 106.0 * (t_inner ** 0.90)
    outer_ang = 100.0 + 112.0 * (t_outer ** 0.90) - 22.0 * tip_lag
    # Slotted aerodynamic separation on downstroke vs sleek tucked folding on upstroke
    fan_step = (10.4 + 4.8 * slot_sep - 2.4 * tuck_fold) * spread
    L_scale = 0.96 + 0.20 * downstroke - 0.14 * tuck_fold

    q = ""
    tip_pts = []
    # Primaries fanning from the wrist with progressive 0.14-0.18 phase lag & slotted wing-tip splay
    for i in range(n_pri):
        frac = i / max(1, n_pri - 1)
        tip_weight = (1.0 - frac) ** 1.20
        px = wrist_x * (0.98 - 0.26 * frac) - (16.0 + 9.0 * slot_sep) * frac * sc_w
        py = wrist_y * (0.98 - 0.22 * frac) + 12.0 * frac * sc_w
        # Outer primaries blend strongly toward outer_ang (lagged phase) & open clear aerodynamic slots on downstroke
        blend_ang = inner_ang * (1.0 - tip_weight) + outer_ang * tip_weight
        slot_splay = (-16.0 * slot_sep * tip_weight) if i < 4 else 0.0
        lag_deg = -28.0 * tip_lag * tip_weight + slot_splay
        ang = blend_ang + i * fan_step + lag_deg
        L_len = (318.0 - i * 16.0) * sc_w * L_scale
        # Slotted outer primaries are slightly trimmer at tips so aerodynamic air slots read clearly
        w_f = (25.0 - i * 0.7 - (3.0 * slot_sep if i < 3 else 0.0)) * sc_w
        bend_b = 0.17 + 0.25 * tip_lag * tip_weight + 0.10 * slot_sep * tip_weight
        q += _feather_leaf(px, py, ang, L_len, max(12.0 * sc_w, w_f), c_pri, bend_bias=bend_b)
        if i < 3:
            ar = math.radians(ang)
            bend_px = bend_b * L_len
            tip_pts.append((px + L_len * math.cos(ar) - bend_px * math.sin(ar), py - L_len * math.sin(ar) - bend_px * math.cos(ar)))

    # Secondaries bridging elbow -> wrist with softer trailing phase lag
    for i in range(n_sec):
        frac = (i + 0.35) / (n_sec + 0.35)
        px = wrist_x * (1.0 - frac) + elbow_x * frac - 14.0 * frac * sc_w
        py = wrist_y * (1.0 - frac) + elbow_y * frac + 16.0 * frac * sc_w
        sec_lag = -9.0 * tip_lag * (1.0 - 0.5 * frac)
        ang = inner_ang + (i + 1.5) * fan_step * 0.88 + sec_lag
        L_len = (200.0 - i * 12.0) * sc_w * (0.94 + 0.12 * downstroke - 0.10 * tuck_fold)
        q += _feather_leaf(px, py, ang, L_len, 21.5 * sc_w, c_sec, bend_bias=0.12 + 0.06 * tip_lag)

    # Warm-gold slipstream wisps streaming off the slotted primary wingtips
    wisp_svg = _wingtip_slipstream_wisps(tip_pts, kin, sc_w=sc_w, far=far)

    # Sculpted 3-joint patagium wing arm (shoulder -> elbow -> wrist) with covert scallops & sunlit rim
    arm_pts = [(10.0 * sc_w, 6.0 * sc_w), (elbow_x, elbow_y), (wrist_x, wrist_y)]
    arm_d = tube(arm_pts, [38.0 * sc_w, 33.0 * sc_w, 20.0 * sc_w])
    xs = [p[0] for p in arm_pts]
    ys = [p[1] for p in arm_pts]
    q += _lsh(arm_d, 6, 8, 0.22) + part(arm_d, c_cov, (min(xs) - 50, min(ys) - 50, max(xs) + 50, max(ys) + 50), shade=0.22, light=0.36)
    for k in range(3):
        t = 0.24 + 0.26 * k
        cx = (1 - t) * (1 - t) * arm_pts[0][0] + 2 * (1 - t) * t * elbow_x + t * t * wrist_x
        cy = (1 - t) * (1 - t) * arm_pts[0][1] + 2 * (1 - t) * t * elbow_y + t * t * wrist_y
        q += f'<path d="M{cx - 12 * sc_w:.0f} {cy:.0f} q{12 * sc_w:.0f} {14 * sc_w:.0f} {24 * sc_w:.0f} 0" fill="none" stroke="{c_gdk}" stroke-width="3.2" opacity=".75"/>'
    q += (
        f'<path d="M{14 * sc_w:.0f} {0:.0f} Q{elbow_x + 12 * sc_w:.0f} {elbow_y - 10 * sc_w:.0f} '
        f'{wrist_x:.0f} {wrist_y:.0f}" fill="none" stroke="#fff4c4" stroke-width="4.8" opacity=".78" stroke-linecap="round"/>'
    )

    return f'<g transform="translate({sh_x:.1f} {sh_y:.1f})">{wisp_svg}{q}</g>'


def _build_garuda_frame(phase, mode="wingbeat", wind=True, shadow=False, altitude=0.0):
    p = _safe_phase(phase, 0.0)
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_glide = mode in ("glide", "soar")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    if mode in ("dive_strike", "aerial_lance", "swoop"):
        # Swept high-dihedral power-stoop wings with slotted primaries framing the rider heroically!
        pk = max(0.0, math.sin(math.pi * p))
        kin["elev"] = 0.42 + 0.36 * pk if mode == "swoop" else 0.56 + 0.34 * pk
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] + 0.16 * math.cos(2.0 * math.pi * (p - 0.16))
        kin["downstroke"] = 0.68 + 0.30 * pk
        kin["slot_sep"] = 0.78 + 0.26 * pk
        kin["upstroke"] = 0.08
        kin["spread"] = 1.08 + 0.14 * pk
    body_dy = kin["body_dy"] - float(altitude)
    pitch = kin["body_pitch"]
    gold, gdk = "#ebb028", "#b87a16"

    pal_far = ("#8a2216", "#b63a20", "#c6881c", "#8e5c10")
    pal_near = ("#b42c1c", "#de4e28", "#f0b428", gdk)

    # Wings anchored cleanly at the FRONT UPPER SHOULDER (+26 far, +14 near) — never near the tail!
    far_wing = _articulated_wing(26, -346, kin, fspec, pal_far, scale_base=0.94, far=True)
    near_wing = _articulated_wing(12, -326, kin, fspec, pal_near, scale_base=0.98, far=False)

    # Dynamic spreading raptor rudder tail fan responsive to banking turns & landing/swoop flares
    ts = kin["tail_spread"]
    tfl = float(kin.get("tail_flutter", 0.0))
    r_tilt = float(kin.get("rudder_tilt", 0.0))
    r_flare = float(kin.get("rudder_flare", 0.25))
    tail = "".join(
        _feather_leaf(
            -178,
            -226,
            184.0 + r_tilt * 0.55 + (i - 2) * (12.8 + 3.2 * r_flare) * ts + tfl * 16.0 * (1.0 + 0.15 * abs(i - 2)),
            256.0 + 14.0 * r_flare - abs(i - 2) * 14.0,
            23.5,
            ["#a6281a", "#d94a28", "#ebb028"][i % 3],
            bend_bias=0.10 + tfl * 0.45 * (1.0 if i >= 2 else -1.0),
        )
        for i in range(5)
    )

    # Aerodynamic tucked talons streaming backward in flight
    def flight_talon(x, y, far_flag):
        c_th = "#c89226" if far_flag else "#ebb028"
        c_tar = "#b87a1c" if far_flag else "#e4a22a"
        tuck_rot = (-24.0 + 10.0 * kin["elev"]) if mode == "dive_strike" else (48.0 + 7.0 * kin["elev"])
        th_d = blob([(-36, -26), (6, -42), (38, -18), (42, 24), (24, 58), (-14, 58), (-38, 20)])
        tars_d = tube([(4, 50), (-10, 86), (10, 118)], [14, 11, 11])
        sv_th, _ = U([th_d], c_th, (-44, -48, 50, 64), shade=0.22, light=0.34)
        sv_t, _ = U([tars_d], c_tar, (-26, 44, 30, 126), shade=0.20, light=0.30)
        ank = f'<path d="M-12 96 Q4 104 20 96" fill="none" stroke="{INK}" stroke-width="10"/><path d="M-12 96 Q4 104 20 96" fill="none" stroke="{GOLD}" stroke-width="6"/>'
        claws = "".join(
            f'<path d="M{10 + dx} {116 + dy} q{15 * d} 4 {17 * d} 16 q{-9 * d} -7 {-17 * d} -9 Z" fill="#2a2232" stroke="{INK}" stroke-width="2.8"/>'
            for dx, dy, d in ((15, -2, 1), (7, 8, 1), (-6, 9, 1), (-15, 2, -1))
        )
        return f'<g transform="translate({x:.0f} {y:.0f}) rotate({tuck_rot:.1f})">{sv_t}{ank}{claws}{sv_th}</g>'

    TORSO = blob([
        (-216, -230), (-166, -304), (-92, -370), (20, -410), (124, -398), (192, -334), (206, -254),
        (174, -192), (120, -158), (66, -148), (-56, -162), (-142, -192),
    ])
    body, bcid = U([TORSO], gold, (-220, -414, 214, -144), shade=0.22, light=0.38)
    chest_feathers = "".join(
        f'<path d="M{x} {y} Q{x + 14} {y + 22} {x + 28} {y} Q{x + 14} {y - 6} {x} {y} Z" fill="#fae496" stroke="#b87e18" stroke-width="2.8" opacity=".92"/>'
        for r_idx, y in enumerate((-352, -320, -288, -256, -224, -194))
        for x in (96 + 10 * (r_idx % 2), 128 + 10 * (r_idx % 2), 158 + 6 * (r_idx % 2))
    )
    keel = cl(
        bcid,
        '<path d="M88 -392 Q196 -336 194 -254 Q170 -182 98 -150 Q48 -236 88 -392 Z" fill="#f7de88" opacity=".94" stroke="none"/>'
        + chest_feathers
        + _sun_rim("M106 -388 C166 -356 196 -296 184 -226", "#fffbe4", 4.5, 0.82),
    )

    neck_sh = _lsh(blob([(76, -376), (140, -394), (204, -368), (196, -322), (140, -296), (92, -316)]), 6, 9, 0.22)
    neck, ncid = U(
        [
            blob([(96, -390), (132, -448), (180, -502), (226, -534), (258, -518), (242, -460), (212, -398), (190, -342), (118, -342)]),
            blob([(76, -378), (140, -396), (204, -370), (196, -324), (140, -298), (92, -318)]),
        ],
        "#fbf8ee",
        (50, -545, 270, -280),
        shade=0.14,
        light=0.34,
    )
    neck = neck_sh + neck + cl(ncid, "".join(f'<path d="M{72 + i * 26 + 12 * (j % 2)} {-298 - 30 * j + 6 * i} q11 15 22 0" stroke="#c8bfa8" stroke-width="3.2"/>' for j in range(4) for i in range(5)))

    collar = (
        f'<path d="M104 -352 Q150 -326 200 -358" fill="none" stroke="{INK}" stroke-width="18"/>'
        f'<path d="M104 -352 Q150 -326 200 -358" fill="none" stroke="{GOLD}" stroke-width="11"/>'
        + "".join(f'<circle cx="{118 + i * 20}" cy="{-344 + 5 * math.sin(i)}" r="4.8" fill="{RED}" stroke="{INK}" stroke-width="2"/>' for i in range(5))
    )

    head_stab = -pitch * 0.60
    fh = part("M140 -392 Q140 -466 206 -478 Q256 -474 268 -434 Q262 -404 232 -394 Q190 -374 140 -392 Z", "#fbf8ee", (130, -480, 270, -372), shade=0.14)
    ubeak = part("M246 -454 Q322 -454 318 -368 Q308 -346 292 -364 Q300 -398 260 -406 Z", "#df4a26", (246, -456, 322, -346), shade=0.18, light=0.35)
    lbeak = part("M254 -408 Q296 -402 298 -372 Q276 -378 254 -394 Z", "#f09e48", (252, -410, 300, -372), shade=0.12)
    nose = '<ellipse cx="270" cy="-432" rx="8.5" ry="5.5" fill="#7a2a14" stroke-width="3"/>'
    brow = f'<path d="M186 -448 Q214 -472 252 -450" fill="none" stroke="{INK}" stroke-width="11"/><path d="M190 -448 Q214 -468 248 -450" fill="none" stroke="#df4a26" stroke-width="5.5"/>'
    geye = eye(222, -434, 11.5, "bird")
    gcrown = (
        f'<path d="M150 -470 Q130 -540 186 -548 Q170 -500 190 -476 Z M170 -476 Q150 -526 196 -548 Q196 -508 206 -480 Z" fill="#d94a2a" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M168 -472 L174 -522 L194 -490 L212 -536 L232 -488 L250 -518 L256 -470 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/>'
        f'<circle cx="212" cy="-504" r="8" fill="#c0392b" stroke="{INK}" stroke-width="3"/>'
    )
    gear = f'<circle cx="176" cy="-418" r="9" fill="{GOLD}" stroke="{INK}" stroke-width="4"/><path d="M176 -408 v20" stroke="{GOLD}" stroke-width="5"/>'
    hd = f'<g transform="translate(14 -42) rotate({head_stab:.1f} 200 -430) translate(-52 92) scale(1.22)">{fh}{ubeak}{lbeak}{nose}{brow}{geye}{gcrown}{gear}</g>'

    pivot_x, pivot_y = -10.0, -280.0 + body_dy
    bird_inner = (
        flight_talon(30, -196, True)
        + far_wing
        + tail
        + body
        + keel
        + flight_talon(-42, -196, False)
        + neck
        + f'<g transform="translate(0 -28)">{collar}</g>'
        + hd
        + near_wing
    )
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({pitch:.2f} -10 -280)">{bird_inner}</g>'
    seat_x, seat_y = _rot_pt(-44.0, -342.0 + body_dy, pivot_x, pivot_y, pitch)

    hover_fx = ""
    if mode in ("hover", "hover_glide"):
        hw = 2.0 * math.pi * (phase % 1.0)
        hover_fx = (
            f'<g fill="none" stroke-linecap="round" opacity="{0.74 + 0.18 * math.sin(hw):.3f}">'
            f'<ellipse cx="0" cy="{-74 + 10 * math.sin(hw):.1f}" rx="{196 + 22 * math.sin(hw):.1f}" ry="26" stroke="#e2a634" stroke-width="6.5" stroke-dasharray="34 16"/>'
            f'<ellipse cx="0" cy="{-34 + 8 * math.cos(hw):.1f}" rx="{142 + 16 * math.cos(hw):.1f}" ry="19" stroke="#f6da82" stroke-width="4.8" stroke-dasharray="24 14"/>'
            f'<ellipse cx="0" cy="{4 + 6 * math.sin(hw):.1f}" rx="{88 + 12 * math.sin(hw):.1f}" ry="12" stroke="#fff4cc" stroke-width="3.6" stroke-dasharray="16 12"/>'
            f'</g>'
        )
    bank_roll = float(kin.get("bank_roll", 0.0))
    fx_back = hover_fx + ((_avian_wind_trails(p, kin, view="side", species="garuda", y_base=-305.0 + body_dy * 0.45, intensity=fspec["wind_intensity"], bank_roll=bank_roll) + _wingtip_vortices(p, kin, y_base=-326.0 + body_dy, intensity=fspec["wind_intensity"] * 0.85, accent="#d99a3c")) if wind else "")
    lift_frac = max(0.0, min(1.0, 0.55 + (-kin["body_dy"]) / 90.0))
    gsh = _dynamic_shadow(0, 12, 210, 18, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "garuda",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )



def _hamsa_lotus_water_ripples(phase, view="side", y_water=-112.0, full=True):
    """Serene warm-crayon lotus-pond water ripples & floating lotus blossoms for Hamsa water-glide.
    Strictly obeys warm Shin-chan crayon palette (muted sage-slate water, warm cream foam, rose-pink lotus; 0 cold cyan)."""
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    v = _norm_view(view)
    c_water = "#769186"
    c_ripple = "#96ada2"
    c_foam = "#f5eedc"
    c_pad = "#527a58"
    c_pad_dk = "#3b5c42"
    c_lotus = "#df7c90"
    c_lotus_hi = "#f5c4ce"
    out = ['<g class="hamsa-water-ripples" stroke-linecap="round">']

    if v == "front":
        # Expanding bilateral V-wake water rings + flanking lotus pads
        for k in range(3):
            u = (p + k * 0.33) % 1.0
            rx = 168.0 + u * 155.0
            ry = 24.0 + u * 22.0
            op = (1.0 - 0.72 * u) * (0.76 if full else 0.56)
            out.append(
                f'<ellipse cx="0" cy="{y_water + 10.0 * u:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{c_ripple if k % 2 else c_foam}" stroke-width="{4.8 - 1.2 * u:.1f}" '
                f'stroke-dasharray="36 16" opacity="{op:.3f}"/>'
            )
        # Bilateral V-wake trails
        for sg in (-1.0, 1.0):
            wk_y = y_water + 6.0 * math.sin(w + sg)
            out.append(
                f'<path d="M{sg * 54:.1f} {y_water - 8:.1f} Q{sg * 155:.1f} {wk_y + 12:.1f} {sg * 265:.1f} {wk_y + 28:.1f}" '
                f'fill="none" stroke="{c_foam}" stroke-width="5.2" opacity="{0.78 if full else 0.58:.2f}"/>'
                f'<path d="M{sg * 82:.1f} {y_water + 2:.1f} Q{sg * 175:.1f} {wk_y + 22:.1f} {sg * 248:.1f} {wk_y + 38:.1f}" '
                f'fill="none" stroke="{c_water}" stroke-width="4.0" opacity="0.62"/>'
            )
        if full:
            for lx, ly, sc_l in ((-224.0, y_water + 18.0, 0.92), (218.0, y_water + 22.0, 0.86)):
                bob_l = 4.0 * math.sin(w + lx * 0.02)
                out.append(
                    f'<g transform="translate({lx:.1f} {ly + bob_l:.1f}) scale({sc_l:.2f})">'
                    f'<ellipse cx="0" cy="4" rx="44" ry="15" fill="{c_pad}" stroke="{INK}" stroke-width="4.2"/>'
                    f'<path d="M0 4 L34 -2" stroke="{c_pad_dk}" stroke-width="3.2"/>'
                    f'<path d="M-20 0 Q-14 -24 0 -16 Q14 -24 20 0 Q0 8 -20 0 Z" fill="{c_lotus}" stroke="{INK}" stroke-width="3.4"/>'
                    f'<path d="M-10 -2 Q0 -26 10 -2 Q0 4 -10 -2 Z" fill="{c_lotus_hi}" stroke="{INK}" stroke-width="2.6"/>'
                    f'<circle cx="0" cy="-6" r="4.5" fill="#f0be4a" stroke="none"/></g>'
                )
    else:
        # Side & 3/4 serene gliding waterline + concentric expanding lotus ripples + trailing wake
        sx_w = 0.88 if v == "three_quarter" else 1.0
        out.append(
            f'<ellipse cx="-24" cy="{y_water + 10:.1f}" rx="{290.0 * sx_w:.1f}" ry="28" '
            f'fill="{c_water}" opacity="{0.26 if full else 0.18:.2f}" stroke="none"/>'
        )
        for k in range(3):
            u = (p + k * 0.33) % 1.0
            rx = (195.0 + u * 165.0) * sx_w
            ry = 18.0 + u * 16.0
            cx = -18.0 - u * 78.0 * sx_w
            op = (1.0 - 0.70 * u) * (0.82 if full else 0.64)
            out.append(
                f'<ellipse cx="{cx:.1f}" cy="{y_water + 8.0 + 4.0 * u:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{c_foam if k % 2 == 0 else c_ripple}" stroke-width="{4.6 - 1.1 * u:.1f}" '
                f'stroke-dasharray="44 18" opacity="{op:.3f}"/>'
            )
        # Trailing sinusoidal wake ribbons behind breast & tail
        w_sh = 8.0 * math.sin(w)
        out.append(
            f'<path d="M136 {y_water + 4:.1f} Q-20 {y_water + 24 + w_sh * 0.4:.1f} -210 {y_water + 14 - w_sh * 0.5:.1f} '
            f'Q-300 {y_water + 8 + w_sh * 0.4:.1f} -368 {y_water + 18:.1f}" '
            f'fill="none" stroke="{c_foam}" stroke-width="5.2" opacity="{0.82 if full else 0.65:.2f}"/>'
            f'<path d="M98 {y_water + 18:.1f} Q-65 {y_water + 34 - w_sh * 0.4:.1f} -245 {y_water + 26 + w_sh * 0.3:.1f}" '
            f'fill="none" stroke="{c_water}" stroke-width="4.2" opacity="0.68"/>'
        )
        lotus_specs = [(-268.0 * sx_w, y_water + 22.0, 0.92), (225.0 * sx_w, y_water + 18.0, 0.78)] if full else [(220.0 * sx_w, y_water + 18.0, 0.76)]
        for lx, ly, sc_l in lotus_specs:
            bob_l = 4.5 * math.sin(w + lx * 0.015)
            out.append(
                f'<g transform="translate({lx:.1f} {ly + bob_l:.1f}) scale({sc_l:.2f})">'
                f'<ellipse cx="0" cy="4" rx="48" ry="14" fill="{c_pad}" stroke="{INK}" stroke-width="4.2"/>'
                f'<path d="M0 4 L36 -2" stroke="{c_pad_dk}" stroke-width="3.0"/>'
                f'<path d="M-22 0 Q-14 -24 0 -16 Q14 -24 22 0 Q0 8 -22 0 Z" fill="{c_lotus}" stroke="{INK}" stroke-width="3.4"/>'
                f'<path d="M-11 -2 Q0 -26 11 -2 Q0 4 -11 -2 Z" fill="{c_lotus_hi}" stroke="{INK}" stroke-width="2.6"/>'
                f'<circle cx="0" cy="-6" r="4.5" fill="#f0be4a" stroke="none"/></g>'
            )
    out.append("</g>")
    return "".join(out)


def _hamsa_takeoff_spray(phase, view="side", y_base=-118.0):
    """Warm-cream water-droplet spray & golden upward lift ribbons for Hamsa aerial takeoff."""
    p = float(phase) % 1.0
    v = _norm_view(view)
    out = ['<g class="hamsa-takeoff-spray" stroke-linecap="round">']
    if v == "front":
        for sg in (-1.0, 1.0):
            for k in range(5):
                u = (p + k * 0.19) % 1.0
                dx = sg * (70.0 + k * 34.0 + u * 62.0)
                dy = y_base + 30.0 - u * 115.0 + 48.0 * (u * u)
                op = math.sin(math.pi * u) * 0.85
                out.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{5.8 - 2.6 * u:.1f}" fill="#f7f1df" stroke="#769186" stroke-width="2.0" opacity="{op:.3f}"/>')
            out.append(
                f'<path d="M{sg * 115:.1f} {y_base + 42:.1f} Q{sg * 165:.1f} {y_base - 35:.1f} {sg * 205:.1f} {y_base - 120:.1f}" '
                f'fill="none" stroke="#f4dc94" stroke-width="4.4" opacity="0.72"/>'
            )
    else:
        for k in range(7):
            u = (p + k * 0.14) % 1.0
            dx = -70.0 - k * 36.0 - u * 95.0
            dy = y_base + 28.0 - u * 90.0 + 52.0 * (u * u)
            op = math.sin(math.pi * u) * 0.86
            out.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{6.2 - 2.8 * u:.1f}" fill="#f7f1df" stroke="#769186" stroke-width="2.0" opacity="{op:.3f}"/>')
        out.append(
            f'<path d="M-40 {y_base + 38:.1f} Q-155 {y_base - 10:.1f} -285 {y_base - 88:.1f}" '
            f'fill="none" stroke="#f4dc94" stroke-width="4.6" opacity="0.74"/>'
        )
    out.append("</g>")
    return "".join(out)


def _build_hamsa_frame(phase, mode="wingbeat", wind=True, shadow=False, altitude=0.0, saddle=True):
    p = _safe_phase(phase, 0.0)
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_water = mode == "water_glide"
    is_takeoff = mode in ("aerial_takeoff", "takeoff")
    is_glide = mode in ("glide", "soar", "water_glide")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    if is_water:
        # Serene arched gliding wings resting gracefully over Hamsa's back
        kin["elev"] = 0.24 + 0.08 * math.sin(2.0 * math.pi * p)
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] + 0.06 * math.sin(2.0 * math.pi * (p - 0.14))
        kin["downstroke"] = 0.26
        kin["spread"] = 0.88 + 0.05 * math.sin(2.0 * math.pi * p)
        kin["body_dy"] = 6.5 * math.sin(2.0 * math.pi * p)
    elif is_glide:
        # Wide graceful swept swan glide wings with natural sinusoidal thermal buoyancy
        kin["elev"] = 0.38 + 0.14 * math.sin(2.0 * math.pi * p)
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = 0.42 + 0.16 * math.sin(2.0 * math.pi * (p - 0.14))
        kin["spread"] = 1.16 + 0.06 * math.sin(2.0 * math.pi * p)
        kin["slot_sep"] = 0.62 + 0.18 * (0.5 + 0.5 * math.cos(2.0 * math.pi * p))
    elif is_takeoff:
        pk_to = max(0.0, math.sin(math.pi * p))
        kin["elev"] = 0.25 + 0.65 * math.cos(2.0 * math.pi * p)
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = 0.25 + 0.65 * math.cos(2.0 * math.pi * (p - 0.16))
        kin["spread"] = 1.18 + 0.12 * pk_to
        kin["body_dy"] -= 26.0 * pk_to
    body_dy = kin["body_dy"] - float(altitude)
    pitch = (-15.5 + kin["body_pitch"] * 0.65) if is_takeoff else (kin["body_pitch"] * (0.45 if is_water else 0.75))

    pal_far = ("#dfd6c0", "#eae3d0", "#f4efe2", "#c8bfa8")
    pal_near = ("#f2ecdc", "#faf6ea", "#fffaf0", "#d4ccb6")

    far_wing = _articulated_wing(22, -310, kin, fspec, pal_far, scale_base=0.84, far=True, n_pri=6, n_sec=5)
    near_wing = _articulated_wing(8, -292, kin, fspec, pal_near, scale_base=0.88, far=False, n_pri=6, n_sec=5)

    ts = kin["tail_spread"]
    r_tilt = float(kin.get("rudder_tilt", 0.0))
    r_flare = float(kin.get("rudder_flare", 0.20))
    tail = (
        f'<g transform="rotate({r_tilt * 0.45:.1f} -220 -226)">'
        + part(f"M-220 -226 Q-324 {-256 - (22 + 12 * r_flare) * ts:.0f} -366 {-322 - (26 + 14 * r_flare) * ts:.0f} Q-294 -304 -240 -290 Z", "#efe8d6", (-370, -370, -218, -220), shade=0.22)
        + part(f"M-218 -204 Q-306 {-218 + (16 + 10 * r_flare) * ts:.0f} -344 {-264 + (20 + 12 * r_flare) * ts:.0f} Q-278 -266 -230 -252 Z", "#fbf8ee", (-348, -295, -216, -200), shade=0.18)
        + "</g>"
    )
    web_feet = (
        f'<g transform="translate(-142 -156) rotate(56)">'
        f'<path d="M0 0 L-10 42 L-32 58 Q-8 54 12 62 Q28 54 44 56 L14 38 Z" fill="#ef8c28" stroke="{INK}" stroke-width="5"/>'
        f"</g>"
    )

    _u, _c = U(
        [
            "M-230 -230 Q-250 -330 -100 -340 Q60 -350 140 -300 Q220 -250 150 -160 Q60 -110 -100 -130 Q-210 -150 -230 -230 Z",
            "M96 -310 Q186 -374 206 -444 Q216 -498 258 -506 Q292 -504 290 -468 Q272 -446 254 -418 Q250 -330 176 -230 Z",
            "M240 -504 Q250 -548 298 -536 L364 -508 Q374 -494 358 -486 L296 -472 Q250 -464 240 -504 Z",
        ],
        "#fbf8ee",
        (-250, -555, 380, -110),
        shade=0.20,
        light=0.42,
    )
    body = _u + cl(_c, '<path d="M-210 -170 Q0 -110 160 -180 V-100 H-250 Z" fill="#e6dec6" opacity=".48" stroke="none"/>')

    beak = (
        f'<path d="M298 -516 L380 -500 Q384 -492 376 -487 L298 -482 Z" fill="#ee8a28" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M304 -499 H370" stroke="#a85a1c" stroke-width="3"/>'
        f'<path d="M294 -518 Q304 -526 312 -514 Q302 -510 294 -514 Z" fill="{INK}" stroke="none"/>'
    )
    crest_d = "M248 -522 L256 -566 L270 -530 L284 -574 L296 -530 L312 -562 L314 -522 Z"
    crest = _lsh(crest_d, 4, 5, 0.20) + f'<path d="{crest_d}" fill="#f0c24e" stroke="{INK}" stroke-width="5.5"/><circle cx="284" cy="-536" r="6" fill="#c0392b" stroke="{INK}" stroke-width="3"/>'
    neckl = "".join(f'<circle cx="{220 + 5 * i}" cy="{-396 + i * 13}" r="{7.5 if i % 2 else 6}" fill="{"#fffaf0" if i % 2 else "#c0392b"}" stroke="{INK}" stroke-width="2.8"/>' for i in range(6))

    sad = ""
    if saddle:
        w = 2.0 * math.pi * phase
        sad = cloth(-112, -334, 72, -230, "#b82e2e") + "".join(
            _swing_tassel(-96 + i * 38, -228 + 6 * math.sin(i / 4 * math.pi), "#b82e2e", GOLD, 22, swing_deg=22.0 + 14.0 * math.sin(w - 0.6 - i * 0.2))
            for i in range(5)
        )

    hgid = _nid("hh")
    halo_ = (
        f'<defs><radialGradient id="{hgid}"><stop offset="0%" stop-color="#fff8d6" stop-opacity=".70"/>'
        f'<stop offset="60%" stop-color="#ffcf54" stop-opacity=".30"/><stop offset="100%" stop-color="#e8942a" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="284" cy="-496" r="98" fill="url(#{hgid})" stroke="none"/>'
        f'<circle cx="284" cy="-496" r="68" fill="none" stroke="#ffcf6b" stroke-width="6.5" opacity=".85"/>'
    )

    pivot_x, pivot_y = -10.0, -260.0 + body_dy
    inner = halo_ + far_wing + web_feet + tail + body + sad + neckl + crest + beak + eye(288, -508, 7.5, "swan") + near_wing
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({pitch:.2f} -10 -260)">{inner}</g>'
    seat_x, seat_y = _rot_pt(-10.0, -332.0 + body_dy, pivot_x, pivot_y, pitch)

    hover_fx = ""
    if mode in ("hover", "hover_glide"):
        hw = 2.0 * math.pi * (phase % 1.0)
        hover_fx = (
            f'<g fill="none" stroke-linecap="round" opacity="{0.60 + 0.22 * math.sin(hw):.3f}">'
            f'<ellipse cx="0" cy="{-52 + 10 * math.sin(hw):.1f}" rx="{150 + 20 * math.sin(hw):.1f}" ry="20" stroke="#e8b848" stroke-width="4.8" stroke-dasharray="24 14"/>'
            f'<ellipse cx="0" cy="{-16 + 8 * math.cos(hw):.1f}" rx="{105 + 14 * math.cos(hw):.1f}" ry="14" stroke="#f8e4a0" stroke-width="3.6" stroke-dasharray="18 12"/>'
            f'</g>'
        )
    water_fx = ""
    if is_water:
        water_fx = _hamsa_lotus_water_ripples(p, view="side", y_water=-112.0, full=True)
    elif is_takeoff:
        water_fx = _hamsa_takeoff_spray(p, view="side", y_base=-118.0)

    bank_roll = float(kin.get("bank_roll", 0.0))
    fx_back = hover_fx + ((_avian_wind_trails(p, kin, view="side", species="hamsa", y_base=-298.0 + body_dy * 0.45, intensity=fspec["wind_intensity"] * 0.92, bank_roll=bank_roll) + _wingtip_vortices(p, kin, y_base=-292.0 + body_dy, intensity=fspec["wind_intensity"] * 0.80, accent="#e0c278")) if wind else "")
    lift_frac = 0.08 if is_water else max(0.0, min(1.0, 0.55 + (-kin["body_dy"]) / 90.0))
    gsh = "" if is_water else (_dynamic_shadow(0, 12, 195, 16, lift_frac=lift_frac) if shadow else "")

    return AnimatedMount(
        "hamsa",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=water_fx,
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )


def _build_peacock_frame(phase, mode="wingbeat", wind=True, shadow=False, altitude=0.0):
    p = _safe_phase(phase, 0.0)
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_strut = mode == "strut"
    is_fan = mode in ("tail_fan", "tail_flourish")
    is_low_glide = mode == "low_glide"
    is_glide = mode in ("glide", "soar", "low_glide", "strut", "tail_fan", "tail_flourish")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    w = 2.0 * math.pi * p
    if mode in ("dive_strike", "aerial_lance", "swoop"):
        pk = max(0.0, math.sin(math.pi * p))
        kin["elev"] = (0.44 + 0.34 * pk) if mode == "swoop" else (0.54 + 0.32 * pk)
        kin["elev_inner"] = kin["elev"]
        kin["elev_elbow"] = kin["elev"] + 0.08 * math.cos(2.0 * math.pi * (p - 0.08))
        kin["elev_outer"] = kin["elev"] + 0.18 * math.cos(2.0 * math.pi * (p - 0.16))
        kin["tip_lag"] = max(-1.1, min(1.1, (kin["elev_outer"] - kin["elev_inner"]) * 1.4 + 0.28 * pk))
        kin["downstroke"] = 0.70 + 0.26 * pk
        kin["slot_sep"] = 0.80 + 0.24 * pk
        kin["upstroke"] = 0.08
        kin["spread"] = 1.10 + 0.14 * pk
    elif is_strut:
        kin["elev"] = -0.18 + 0.06 * math.sin(2.0 * w)
        kin["downstroke"] = 0.15
        kin["spread"] = 0.72
        kin["body_dy"] = -10.0 * abs(math.sin(w))
    elif is_fan:
        kin["elev"] = 0.05 + 0.10 * math.sin(w)
        kin["downstroke"] = 0.25
        kin["spread"] = 0.88 + 0.08 * math.sin(2.0 * w)
        kin["body_dy"] = -6.0 * math.sin(2.0 * w)
    elif is_low_glide:
        kin["elev"] = 0.42 + 0.12 * math.sin(w)
        kin["downstroke"] = 0.46
        kin["spread"] = 1.18 + 0.06 * math.sin(w)
    body_dy = kin["body_dy"] - float(altitude)
    pitch = (-2.0 + 3.2 * math.sin(2.0 * w)) if is_strut else (kin["body_pitch"] * 0.80)

    pal_far = ("#22385a", "#265846", "#2a446c", "#1a2c48")
    pal_near = ("#2a446c", "#2e6e58", "#344f7a", "#22385a")

    wing_sc_far = 0.62 if (is_strut or is_fan) else (0.88 if is_low_glide else 0.84)
    wing_sc_near = 0.66 if (is_strut or is_fan) else (0.94 if is_low_glide else 0.88)
    far_wing = _articulated_wing(18, -310, kin, fspec, pal_far, scale_base=wing_sc_far, far=True, n_pri=6, n_sec=5)
    near_wing = _articulated_wing(6, -292, kin, fspec, pal_near, scale_base=wing_sc_near, far=False, n_pri=6, n_sec=5)

    ts = kin["tail_spread"]
    n_plumes = 11 if is_fan else 9
    train_svg = ""
    for i in range(n_plumes):
        mid_i = (n_plumes - 1) * 0.5
        if is_fan:
            # Radiant raised fan flourish behind Mayura's back
            spread_ang = -52.0 + (i / max(1, n_plumes - 1)) * 116.0
            wave = 9.0 * math.sin(w * 2.0 - i * 0.45)
            L = 335.0 + 42.0 * math.cos((i - mid_i) * 0.48)
            ang_rad = math.radians(170.0 - spread_ang)
            ex = -162.0 + L * math.cos(ang_rad)
            ey = -246.0 - L * math.sin(ang_rad) + wave
            oc_rot = -90.0 + spread_ang
            oc_sc = 0.64
        else:
            spread_ang = (i - mid_i) * (6.8 if is_strut else 7.6) * ts
            wave = (11.0 if is_strut else 16.0) * math.sin(w - 0.7 - i * 0.35)
            L = (315.0 if is_strut else 342.0) + 28.0 * math.cos(i * 0.85)
            ang_rad = math.radians(180.0 + spread_ang)
            ex = -180.0 + L * math.cos(ang_rad)
            ey = -225.0 - L * math.sin(ang_rad) + wave
            oc_rot = -90.0 - spread_ang
            oc_sc = 0.60 if is_low_glide else 0.58
        mx = (-175.0 + ex) * 0.5
        my = (-232.0 + ey) * 0.5 - wave * 0.45
        train_svg += (
            f'<path d="M-175 -232 Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#2e6e58" stroke-width="7.8" stroke-linecap="round"/>'
            f'<path d="M-175 -232 Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#e4bc52" stroke-width="2.8" stroke-dasharray="7 7"/>'
            f'<g transform="translate({ex:.0f} {ey:.0f}) rotate({oc_rot:.0f}) scale({oc_sc:.2f})">'
            f'<ellipse rx="36" ry="48" fill="#2e6e58" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse rx="24" ry="34" fill="#dca434" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cy="2" rx="18" ry="26" fill="#344f7a" stroke="{INK}" stroke-width="2.6"/>'
            f'<ellipse cy="0" rx="10" ry="14" fill="#1c2754" stroke="none"/>'
            f'<circle cx="-4" cy="-6" r="4.2" fill="#98c2b2" stroke="none"/>'
            f"</g>"
        )

    bl = "#344f7a"
    ub, ucid = U(
        [
            blob([(-204, -240), (-172, -312), (-90, -340), (20, -342), (100, -322), (152, -272), (132, -200), (72, -160), (-40, -148), (-140, -170)]),
            blob([(92, -300), (140, -366), (174, -424), (214, -464), (244, -450), (218, -396), (196, -344), (176, -286)]),
            blob([(196, -456), (224, -486), (264, -476), (304, -450), (308, -438), (282, -430), (244, -428), (210, -438)]),
        ],
        bl,
        (-210, -495, 315, -140),
        shade=0.22,
        light=0.42,
    )
    body = ub + cl(ucid, '<path d="M72 -330 Q150 -340 170 -270 Q150 -190 90 -176 Q40 -230 72 -330 Z" fill="#486898" opacity=".92" stroke="none"/>')
    crest = "".join(
        f'<path d="M{224 + 8 * i} -470 Q{218 + 14 * i} {-500 - 4 * i} {210 + 18 * i} {-520 - 6 * i}" fill="none" stroke="{INK}" stroke-width="6"/>'
        f'<ellipse cx="{210 + 18 * i}" cy="{-522 - 6 * i}" rx="8" ry="10.5" fill="#2e6e58" stroke="{INK}" stroke-width="3"/>'
        for i in range(5)
    )
    beak = '<path d="M294 -448 L334 -436 L294 -428 Z" fill="#ecc458" stroke-width="5"/>'
    if is_strut or is_fan:
        # Proud alternating stepped peacock legs with spread toes
        l_step = 42.0 * math.sin(w) if is_strut else 0.0
        l_lift = max(0.0, math.sin(w)) * 34.0 if is_strut else 0.0
        r_step = -42.0 * math.sin(w) if is_strut else 14.0
        r_lift = max(0.0, -math.sin(w)) * 34.0 if is_strut else 0.0
        tucked_legs = (
            f'<path d="M-18 -158 L{-14 + r_step * 0.5:.0f} {-82 - r_lift * 0.5:.0f} L{r_step:.0f} {-8 - r_lift:.0f} '
            f'm-18 4 l18 -4 l22 4 m-22 -4 l12 10" fill="none" stroke="#a68248" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M-46 -158 L{-42 + l_step * 0.5:.0f} {-80 - l_lift * 0.5:.0f} L{-36 + l_step:.0f} {-6 - l_lift:.0f} '
            f'm-18 4 l18 -4 l24 4 m-24 -4 l12 10" fill="none" stroke="#cca668" stroke-width="10" stroke-linecap="round"/>'
        )
    else:
        tucked_legs = '<path d="M-40 -164 L-114 -138 L-134 -128" fill="none" stroke="#cca668" stroke-width="10" stroke-linecap="round"/>'

    pivot_x, pivot_y = -20.0, -260.0 + body_dy
    inner = far_wing + train_svg + tucked_legs + body + crest + beak + eye(254, -454, 6.5, "bird") + near_wing
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({pitch:.2f} -20 -260)">{inner}</g>'
    seat_x, seat_y = _rot_pt(-28.0, -334.0 + body_dy, pivot_x, pivot_y, pitch)

    bank_roll = float(kin.get("bank_roll", 0.0))
    fx_back = (_avian_wind_trails(p, kin, view="side", species="mayura", y_base=-290.0 + body_dy * 0.45, intensity=fspec["wind_intensity"] * 0.95, bank_roll=bank_roll) + _wingtip_vortices(p, kin, y_base=-292.0 + body_dy, intensity=fspec["wind_intensity"] * 0.85, accent="#dfb958")) if wind else ""
    lift_frac = max(0.0, min(1.0, 0.55 + (-kin["body_dy"]) / 90.0))
    gsh = _dynamic_shadow(-20, 12, 200, 16, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "peacock",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )




def _build_uluka_frame(phase, mode="wingbeat", wind=True, shadow=False, altitude=0.0):
    """Articulated side-view Uluka (Lakshmi's sacred owl) with silent nocturnal wing-glide & landing
    brake_flare, soft primary feather-tip lag, gyroscopic head stabilization, and warm-gold trails."""
    p = _safe_phase(phase, 0.0)
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_glide = mode in ("glide", "nocturnal_glide", "soar", "low_glide")
    is_brake = mode == "brake_flare"
    is_swoop = mode in ("swoop", "dive", "dive_strike", "aerial_lance")
    is_hover = mode in ("hover", "hover_glide")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    w_ul = 2.0 * math.pi * p
    if is_brake:
        # Silent nocturnal landing brake flare: wide cupped wings, soft feather-tip lag, air-brake pitch
        fl_env = 0.55 + 0.45 * math.sin(w_ul)
        kin["elev"] = 0.42 + 0.34 * fl_env
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] - 0.22 * math.cos(w_ul - 2.0 * math.pi * 0.18)
        kin["tip_lag"] = 0.48 * math.sin(w_ul - 2.0 * math.pi * 0.18)
        kin["downstroke"] = 0.72 + 0.24 * fl_env
        kin["slot_sep"] = 0.88 + 0.12 * fl_env
        kin["spread"] = 1.20 + 0.12 * fl_env
        kin["rudder_flare"] = 0.88 + 0.12 * fl_env
        kin["rudder_tilt"] = 18.0 + 8.0 * fl_env
    elif is_glide:
        # Soft feather-tip lag ripple during silent nocturnal wing-glide
        kin["tip_lag"] = 0.28 * math.sin(w_ul - 2.0 * math.pi * 0.16)
        kin["elev_outer"] = kin.get("elev_outer", kin["elev"]) + 0.10 * math.sin(w_ul - 2.0 * math.pi * 0.16)
    elif is_swoop:
        pk = max(0.0, math.sin(math.pi * p))
        kin["elev"] = 0.36 + 0.36 * pk
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] + 0.16 * math.cos(2.0 * math.pi * (p - 0.16))
        kin["downstroke"] = 0.66 + 0.28 * pk
        kin["slot_sep"] = 0.76 + 0.24 * pk
        kin["spread"] = 1.08 + 0.12 * pk
    body_dy = kin["body_dy"] - float(altitude)
    pitch = kin["body_pitch"] * (0.94 if is_brake else (0.88 if is_swoop else 0.74))

    pal_far = ("#7a5430", "#9c7044", "#b88a56", "#644222")
    pal_near = ("#9c6c3c", "#c6965c", "#dcb67a", "#7a5430")

    far_wing = _articulated_wing(18, -304, kin, fspec, pal_far, scale_base=0.90, far=True, n_pri=6, n_sec=5)
    near_wing = _articulated_wing(6, -288, kin, fspec, pal_near, scale_base=0.94, far=False, n_pri=6, n_sec=5)

    ts = kin["tail_spread"]
    tfl = float(kin.get("tail_flutter", 0.0))
    r_tilt = float(kin.get("rudder_tilt", 0.0))
    r_flare = float(kin.get("rudder_flare", 0.25))
    tail = "".join(
        _feather_leaf(
            -164,
            -218,
            184.0 + r_tilt * 0.50 + (i - 2) * (11.2 + 3.0 * r_flare) * ts + tfl * 14.0,
            205.0 + 14.0 * r_flare - abs(i - 2) * 12.0,
            23.0,
            ["#8e6238", "#c89b62", "#e8d4ae"][i % 3],
            bend_bias=0.10 + tfl * 0.35,
        )
        for i in range(5)
    )

    TORSO = blob([
        (-182, -234), (-148, -312), (-68, -356), (44, -360), (132, -320), (162, -248),
        (134, -182), (54, -158), (-56, -166), (-144, -196),
    ])
    body_u, bcid = U([TORSO], "#d4ad74", (-194, -370, 174, -150), shade=0.22, light=0.38)
    chest = cl(
        bcid,
        '<ellipse cx="78" cy="-248" rx="68" ry="76" fill="#f2e4c4" opacity=".90" stroke="none"/>'
        + "".join(
            f'<path d="M{42 + 24 * j} {-296 + 22 * r} q10 10 20 0" fill="none" stroke="#8e6238" stroke-width="3.2" opacity=".75"/>'
            for r in range(5)
            for j in range(3)
        ),
    )
    if is_brake or is_swoop or is_hover:
        # Extended reaching owl talons during brake_flare / swoop / hover touchdown
        reach_dx = 34.0 if is_brake else 0.0
        reach_dy = 12.0 if is_brake else 0.0
        talons = (
            f'<path d="M-8 -166 L{24 + reach_dx:.1f} {-114 + reach_dy:.1f} '
            f'M{24 + reach_dx:.1f} {-114 + reach_dy:.1f} l18 14 M{24 + reach_dx:.1f} {-114 + reach_dy:.1f} l6 19 M{24 + reach_dx:.1f} {-114 + reach_dy:.1f} l-14 14 '
            f'M-42 -166 L{-18 + reach_dx * 0.7:.1f} {-118 + reach_dy:.1f} '
            f'M{-18 + reach_dx * 0.7:.1f} {-118 + reach_dy:.1f} l16 14 M{-18 + reach_dx * 0.7:.1f} {-118 + reach_dy:.1f} l2 18 M{-18 + reach_dx * 0.7:.1f} {-118 + reach_dy:.1f} l-14 12" '
            f'fill="none" stroke="#c89238" stroke-width="9" stroke-linecap="round"/>'
        )
    else:
        talons = (
            f'<path d="M-36 -166 L-78 -134 M-78 -134 l-16 14 M-78 -134 l-4 18 M-78 -134 l12 14" '
            f'fill="none" stroke="#c89238" stroke-width="9" stroke-linecap="round"/>'
        )
    # Gyroscopic owl head stabilization (locks gaze level on horizon while body pitches/flares)
    head_stab = -pitch * 0.88
    head_dy_stab = max(-10.0, min(10.0, -kin["body_dy"] * 0.16))
    hx_off = 24.0  # Clear forward placement so Lakshmi's lotus never hides Uluka's golden eyes
    head_u, _ = U([blob([(74 + hx_off, -342), (96 + hx_off, -422), (168 + hx_off, -448), (234 + hx_off, -412), (236 + hx_off, -344), (186 + hx_off, -304), (112 + hx_off, -308)])], "#e6cfa4", (66 + hx_off, -456, 246 + hx_off, -298), shade=0.18, light=0.36)
    ear_tufts = (
        f'<path d="M{118 + hx_off:.0f} -432 L{92 + hx_off:.0f} -478 L{146 + hx_off:.0f} -442 Z" fill="#8e6238" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M{188 + hx_off:.0f} -438 L{206 + hx_off:.0f} -480 L{216 + hx_off:.0f} -428 Z" fill="#8e6238" stroke="{INK}" stroke-width="4.8"/>'
    )
    facial_disc = (
        f'<ellipse cx="{182 + hx_off:.0f}" cy="-374" rx="46" ry="44" fill="#f7eed8" stroke="#9c6e3c" stroke-width="4.2"/>'
        f'<circle cx="{192 + hx_off:.0f}" cy="-376" r="14" fill="#f0b830" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{194 + hx_off:.0f}" cy="-376" r="6.5" fill="{INK}" stroke="none"/>'
        f'<circle cx="{189 + hx_off:.0f}" cy="-381" r="2.6" fill="#fff8e0" stroke="none"/>'
        f'<path d="M{214 + hx_off:.0f} -368 L{244 + hx_off:.0f} -356 L{216 + hx_off:.0f} -344 Z" fill="#d89228" stroke="{INK}" stroke-width="4.5"/>'
    )
    head_g = f'<g transform="translate(0 {head_dy_stab:.1f}) rotate({head_stab:.1f} {165 + hx_off:.0f} -368)">{ear_tufts}{head_u}{facial_disc}</g>'

    pivot_x, pivot_y = -10.0, -264.0 + body_dy
    inner = far_wing + tail + talons + body_u + chest + head_g + near_wing
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({pitch:.2f} -10 -264)">{inner}</g>'
    seat_x, seat_y = _rot_pt(-22.0, -342.0 + body_dy, pivot_x, pivot_y, pitch)

    hover_fx = ""
    if is_hover or is_brake:
        hw = 2.0 * math.pi * p
        hover_fx = (
            f'<g fill="none" stroke-linecap="round" opacity="{0.66 + 0.18 * math.sin(hw):.3f}">'
            f'<ellipse cx="0" cy="{-58 + 8 * math.sin(hw):.1f}" rx="{162 + 18 * math.sin(hw):.1f}" ry="21" stroke="#dca84e" stroke-width="5.2" stroke-dasharray="28 14"/>'
            f'<ellipse cx="0" cy="{-22 + 6 * math.cos(hw):.1f}" rx="{112 + 14 * math.cos(hw):.1f}" ry="14" stroke="#f4e8ca" stroke-width="3.8" stroke-dasharray="18 12"/>'
            f'</g>'
        )
    bank_roll = float(kin.get("bank_roll", 0.0))
    fx_back = hover_fx + ((_avian_wind_trails(p, kin, view="side", species="uluka", y_base=-292.0 + body_dy * 0.45, intensity=fspec["wind_intensity"] * 0.92, bank_roll=bank_roll) + _wingtip_vortices(p, kin, y_base=-288.0 + body_dy, intensity=fspec["wind_intensity"] * 0.80, accent="#d8a248")) if wind else "")
    lift_frac = max(0.0, min(1.0, 0.55 + (-kin["body_dy"]) / 90.0))
    gsh = _dynamic_shadow(0, 12, 185, 16, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "uluka",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )


def animate_bird(
    species="garuda",
    phase=0.0,
    mode="wingbeat",
    x=0.0,
    y=0.0,
    scale=1.0,
    flip=False,
    wind=True,
    shadow=False,
    altitude=0.0,
    view="side",
    **kwargs,
):
    """Build an articulated, placed AnimatedMount for an avian vahana in side, 3/4, or front view.

    species: 'garuda', 'hamsa', 'peacock' (or 'mayura')
    phase: cycle phase in [0, 1)
    mode: 'wingbeat' | 'soar' | 'glide' | 'dive' | 'dive_strike' | 'aerial_lance'
    view: 'side' | 'three_quarter' | 'front'
    """
    sp = str(species).lower().strip()
    p = _safe_phase(phase, 0.0)
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    scale = _safe_scale(scale, 1.0)
    altitude = _safe_num(altitude, 0.0)
    v = _norm_view(view)
    camera_pitch_deg = kwargs.get("camera_pitch_deg", None)
    if _is_unified_overhead(view, camera_pitch_deg):
        alt_ov = kwargs.get("altitude_px", altitude if altitude > 0.0 else None)
        mt = _build_unified_overhead_mount(
            sp, phase=p, mode=mode, view=view, camera_pitch_deg=camera_pitch_deg,
            altitude_px=alt_ov, bank_deg=kwargs.get("bank_deg", None),
            wind=wind, shadow=shadow, saddle=kwargs.get("saddle", True),
        )
        return mt.place(x, y, scale, flip=flip)
    if v == "front":
        mt = _build_bird_front_frame(sp, p, mode, wind=wind, shadow=shadow, altitude=altitude, saddle=kwargs.get("saddle", True))
        return mt.place(x, y, scale, flip=flip)
    if v in AERIAL_VIEWS:
        mt = _build_aerial_bird_frame(sp, p, mode, v, wind=wind, shadow=shadow, altitude=altitude, saddle=kwargs.get("saddle", True))
        return mt.place(x, y, scale, flip=flip)

    if sp == "garuda":
        mt = _build_garuda_frame(p, mode, wind=wind, shadow=shadow, altitude=altitude)
    elif sp == "hamsa":
        mt = _build_hamsa_frame(p, mode, wind=wind, shadow=shadow, altitude=altitude, saddle=kwargs.get("saddle", True))
    elif sp in ("peacock", "mayura"):
        mt = _build_peacock_frame(p, mode, wind=wind, shadow=shadow, altitude=altitude)
    elif sp in ("uluka", "owl"):
        mt = _build_uluka_frame(p, mode, wind=wind, shadow=shadow, altitude=altitude)
    else:
        raise ValueError(f"Unsupported bird species: {species!r}. Expected one of {BIRD_SPECIES}")
    if v == "three_quarter":
        mt = _apply_three_quarter_bird(mt, sp, p, mode)
    return mt.place(x, y, scale, flip=flip)


# ---------------------------------------------------------------------------
# Synced Rider Integration (`mounted_motion_frame`)
# ---------------------------------------------------------------------------
class _MountedRiderWrap:
    """Pivots a placed rider Figure around the moving saddle anchor (px, py) with heroic lean,
    subtle saddle-impact squash-and-stretch, and coupled wind-blown silk/hair trail ribbons."""

    def __init__(self, fig, px, py, lean_deg=0.0, sx=1.0, sy=1.0, trail_svg=""):
        self.fig = fig
        self.px = float(px)
        self.py = float(py)
        self.lean_deg = float(lean_deg)
        self.sx = float(sx)
        self.sy = float(sy)
        self.trail_svg = trail_svg

    def svg(self):
        parts = [f"translate({self.px:.1f} {self.py:.1f})"]
        if abs(self.lean_deg) >= 0.05:
            parts.append(f"rotate({self.lean_deg:.2f})")
        if abs(self.sx - 1.0) >= 1e-3 or abs(self.sy - 1.0) >= 1e-3:
            parts.append(f"scale({self.sx:.4f} {self.sy:.4f})")
        parts.append(f"translate({-self.px:.1f} {-self.py:.1f})")
        return f'<g transform="{" ".join(parts)}">{self.trail_svg}{self.fig.svg()}</g>'


def _rider_trail_ribbons(px, py, rider_scale, phase, speed, dir_sign=1.0, sari_col="#c82e2a", hair_col="#1a1226"):
    """Coupled wind-blown silk pallu & hair ribbons streaming behind the mounted rider."""
    if speed < 0.55:
        return ""
    w = 2.0 * math.pi * phase
    L = (290.0 + 140.0 * min(1.6, speed)) * rider_scale
    w1 = 30.0 * rider_scale * math.sin(w - 0.55)
    w2 = 44.0 * rider_scale * math.sin(w - 1.15)
    ax = px - dir_sign * 42.0 * rider_scale
    ay = py - 168.0 * rider_scale
    hx = px - dir_sign * 26.0 * rider_scale
    hy = py - 350.0 * rider_scale

    p1x, p1y = ax - dir_sign * L * 0.48, ay - 32.0 * rider_scale + w1
    p2x, p2y = ax - dir_sign * L, ay - 12.0 * rider_scale + w2
    rib_w = 42.0 * rider_scale
    sari_d = (
        f"M{ax:.1f} {ay:.1f} Q{p1x:.1f} {p1y - rib_w * 0.45:.1f} {p2x:.1f} {p2y - rib_w * 0.25:.1f} "
        f"L{p2x + dir_sign * 18 * rider_scale:.1f} {p2y + rib_w * 0.58:.1f} "
        f"Q{p1x:.1f} {p1y + rib_w * 0.65:.1f} {ax:.1f} {ay + rib_w * 0.85:.1f} Z"
    )
    trim_d = f"M{ax:.1f} {ay + rib_w * 0.65:.1f} Q{p1x:.1f} {p1y + rib_w * 0.45:.1f} {p2x + dir_sign * 12 * rider_scale:.1f} {p2y + rib_w * 0.35:.1f}"

    hL = L * 0.78
    h1x, h1y = hx - dir_sign * hL * 0.48, hy - 18.0 * rider_scale + w1 * 0.85
    h2x, h2y = hx - dir_sign * hL, hy + 12.0 * rider_scale + w2 * 0.95
    hw = 24.0 * rider_scale
    hair_d = (
        f"M{hx:.1f} {hy:.1f} Q{h1x:.1f} {h1y - hw * 0.4:.1f} {h2x:.1f} {h2y:.1f} "
        f"Q{h1x:.1f} {h1y + hw * 0.6:.1f} {hx:.1f} {hy + hw * 0.85:.1f} Z"
    )
    return (
        f'<g stroke="{INK}" stroke-width="{max(2.0, 6.2 * rider_scale):.1f}" stroke-linejoin="round">'
        f'<path d="{hair_d}" fill="{hair_col}" opacity="0.94"/>'
        f'<path d="{sari_d}" fill="{sari_col}" opacity="0.96"/>'
        f'<path d="{trim_d}" fill="none" stroke="{GOLD}" stroke-width="{max(2.0, 6.0 * rider_scale):.1f}" stroke-linecap="round"/>'
        f"</g>"
    )


def _resolve_registry_rider(rname, uid, em, kw):
    """Fallback to kit_registry.get_character(rname) so all canon riders render as their true deity."""
    try:
        import kit_registry as kr
        builder = kr.get_character(rname)
    except Exception:
        return None
    if not callable(builder):
        return None
    call_kw = dict(kw)
    call_kw.setdefault("uid", uid)
    call_kw.setdefault("em", em)
    try:
        sig = inspect.signature(builder)
        params = sig.parameters
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        if not has_var_kw:
            if "em" not in params and "expression" in params and "em" in call_kw:
                call_kw["expression"] = call_kw.pop("em")
            call_kw = {k: v for k, v in call_kw.items() if k in params}
    except Exception:
        pass
    try:
        fig = builder(**call_kw)
        if hasattr(fig, "place") and hasattr(fig, "svg"):
            return fig
    except TypeError:
        try:
            fig = builder(uid=uid, em=em)
            if hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig
        except Exception:
            pass
    except Exception:
        pass
    return None


def _strip_xlink_prefix(svg_frag):
    """Omit duplicate xlink:href (or replace standalone xlink:href= with href=) for clean SVG fragment parsing."""
    if "xlink:href=" not in svg_frag:
        return svg_frag

    def _clean_tag(m):
        tag = m.group(0)
        if "xlink:href=" not in tag:
            return tag
        if re.search(r'(?<![:\w])href=', tag):
            return re.sub(r'\s+xlink:href=(?:"[^"]*"|\'[^\']*\')', "", tag)
        return tag.replace("xlink:href=", "href=")

    return re.sub(r"<[^>]+>", _clean_tag, svg_frag)


class _MountLayerWrap:
    """Scene-compatible wrapper that renders only the back or front layer of an AnimatedMount."""

    def __init__(self, mount, layer="back"):
        self.mount = mount
        self.layer = layer

    def svg(self):
        return self.mount.svg_front_layer() if self.layer == "front" else self.mount.svg_back_layer()


def _build_rider_figure(rider, uid, em, arms, sec_kwargs, extra_kwargs, view=None, facing=None):
    """Resolve rider name ('chandika', 'indra', etc.), callable builder, or existing Figure."""
    if hasattr(rider, "place") and hasattr(rider, "svg"):
        return rider
    kw = dict(pose="seat", **sec_kwargs)
    if view is not None:
        kw["view"] = _rider_base_view(view)
    if facing is not None:
        kw["facing"] = 1 if int(facing) >= 0 else -1
    kw.update(extra_kwargs)
    if arms is not None:
        kw["arms"] = arms
    if callable(rider):
        try:
            return rider(uid=uid, em=em, **kw)
        except TypeError:
            return rider(**kw)
    rname = str(rider).lower().strip()
    if rname in sh.SPECS:
        if "arms" in kw:
            custom_arms = kw.pop("arms")
            spec = dict(sh.SPECS[rname], aura=sh.AURAS[rname], arms=custom_arms)
            return sh.devi_base(uid or rname[:3], spec, em=em, **kw)
        return sh.shakti(rname, uid=uid, em=em, **kw)
    try:
        import myth_deva as dv
        if rname in getattr(dv, "SPECS", {}) or rname in vh.RIDE_D:
            return dv.deva(rname, uid=uid, em=em, **kw)
    except Exception:
        pass
    fig_kr = _resolve_registry_rider(rname, uid=uid, em=em, kw=kw)
    if fig_kr is not None:
        return fig_kr
    return ch.Figure(uid, expression=em, **kw)



# ---------------------------------------------------------------------------
# v27.0.0 Synchronized Rider Lag Physics, Stride-Contact Dust & Airborne Wind FX
# ---------------------------------------------------------------------------
RIDER_PHASE_LAG = 0.08
STRIDE_CONTACT_PHASES = (0.25, 0.75)
AIRBORNE_MOUNTS = ("garuda", "hamsa", "mayura", "peacock", "uluka", "owl")
_NO_GROUND_DUST_SPECIES = ("garuda", "hamsa", "mayura", "peacock", "uluka", "owl", "makara", "pushpaka")



# ---------------------------------------------------------------------------
# v82 Track D: Seamless Rider-on-Mount Sync for v80 Royal Saris & Kavacha Armours
# ---------------------------------------------------------------------------
_V80_SARI_RIDERS = ("durga", "chandika", "mahishasuramardini", "lakshmi", "parvati", "saraswati", "kali", "sati", "radha", "sita", "draupadi")
_V80_KAVACHA_RIDERS = ("durga", "chandika", "vishnu", "indra", "kartikeya", "skanda", "murugan", "rama", "arjuna", "karna", "surya", "shiva")


def _detect_rider_regalia(rider, rider_fig=None, rider_kwargs=None):
    """Detect v80 Banarasi/Nauvari sari and kavacha armour metadata on a mounted rider."""
    rk = rider_kwargs or {}
    rname = str(rider).lower().strip() if isinstance(rider, str) else ""
    lower_kind = str(getattr(rider_fig, "lower", rk.get("lower", "")) or "").lower().strip()
    armour_val = str(getattr(rider_fig, "armour", rk.get("armour", "")) or "").lower().strip()
    sari_style = str(rk.get("sari_style", rk.get("garment_style", "")) or "").lower().strip()
    has_sari = (
        lower_kind in ("sari", "saree", "banarasi", "nauvari")
        or any(k in sari_style for k in ("banarasi", "nauvari", "kanchipuram", "sari"))
        or any(k in rname for k in _V80_SARI_RIDERS)
    )
    has_kavacha = (
        bool(armour_val and armour_val not in ("none", "false", "0"))
        or "kavacha" in sari_style
        or any(k in rname for k in _V80_KAVACHA_RIDERS)
    )
    cloth_col = getattr(rider_fig, "lc", None) or rk.get("lower_color") or ("#c0392b" if has_sari else "#d89c28")
    if lower_kind == "tiger":
        cloth_col = "#e89a2c"
    trim_col = getattr(rider_fig, "trim", None) or GOLD
    return dict(
        has_sari=has_sari,
        has_kavacha=has_kavacha,
        is_nauvari=("nauvari" in sari_style),
        is_tiger=(lower_kind == "tiger"),
        cloth_col=cloth_col,
        trim_col=trim_col,
    )


def _saddle_lock_cushion_svg(species, px, py, mount_scale, view="side", dir_sign=1.0, bank_roll=0.0, pitch=0.0, regalia=None):
    """Render a mount- and view-matched royal saddle cushion / howdah bolster / feathered back-pad
    strictly locked to (px, py) and rotated with mount pitch & banking roll (zero floating gap or clipping)."""
    sp = _MOUNT_SPECIES_ALIASES.get(str(species or "simha").lower().strip(), str(species or "simha").lower().strip())
    v = _norm_view(view)
    s = max(0.08, _safe_scale(mount_scale, 0.55))
    d = -1.0 if _safe_num(dir_sign, 1.0) < 0.0 else 1.0
    roll = max(-24.0, min(24.0, _safe_num(bank_roll, 0.0)))
    pit = max(-24.0, min(24.0, _safe_num(pitch, 0.0)))
    rot_deg = roll * 0.85 if v in ("front", "high_angle_40", "birdseye_60", "bird_eye", "high_bank_soar") else d * (pit * 0.55 + roll * 0.35)
    sw = max(1.8, 4.4 * s)

    if sp == "airavata":
        # Royal crimson-gold howdah bolster, lotus throne rail & golden corner finials framing Indra's seat cleanly!
        w_h = (198.0 if v == "front" else 136.0) * s
        h_h = (52.0 if v == "front" else 38.0) * s
        rail_y = -66.0 * s if v == "front" else -h_h * 0.45
        inner = (
            f'<ellipse cx="0" cy="{8.0 * s:.1f}" rx="{w_h * 0.62:.1f}" ry="{16.0 * s:.1f}" fill="#1a1030" opacity="0.26" stroke="none"/>'
            f'<path d="M{-w_h * 0.54:.1f} {rail_y:.1f} Q0 {rail_y - 26.0 * s:.1f} {w_h * 0.54:.1f} {rail_y:.1f} '
            f'L{w_h * 0.50:.1f} {h_h * 0.42:.1f} Q0 {h_h * 0.78:.1f} {-w_h * 0.50:.1f} {h_h * 0.42:.1f} Z" fill="#b22e2e" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{-w_h * 0.50:.1f} {rail_y + 10.0 * s:.1f} Q0 {rail_y - 12.0 * s:.1f} {w_h * 0.50:.1f} {rail_y + 10.0 * s:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="{max(2.2, 6.2 * s):.1f}" stroke-linecap="round"/>'
            f'<path d="M{-w_h * 0.44:.1f} {h_h * 0.22:.1f} Q0 {h_h * 0.52:.1f} {w_h * 0.44:.1f} {h_h * 0.22:.1f}" '
            f'fill="none" stroke="#f6d884" stroke-width="{max(1.4, 3.2 * s):.1f}" stroke-linecap="round"/>'
            f'<path d="M{-w_h * 0.54:.1f} {rail_y - 4.0 * s:.1f} V{rail_y - 38.0 * s:.1f} M{w_h * 0.54:.1f} {rail_y - 4.0 * s:.1f} V{rail_y - 38.0 * s:.1f}" '
            f'stroke="{GOLD}" stroke-width="{max(2.4, 7.0 * s):.1f}" stroke-linecap="round"/>'
            f'<circle cx="{-w_h * 0.54:.1f}" cy="{rail_y - 42.0 * s:.1f}" r="{14.0 * s:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{sw * 0.8:.1f}"/>'
            f'<circle cx="{w_h * 0.54:.1f}" cy="{rail_y - 42.0 * s:.1f}" r="{14.0 * s:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{sw * 0.8:.1f}"/>'
            f'<circle cx="{-w_h * 0.54:.1f}" cy="{rail_y - 42.0 * s:.1f}" r="{6.0 * s:.1f}" fill="#c83228" stroke="none"/>'
            f'<circle cx="{w_h * 0.54:.1f}" cy="{rail_y - 42.0 * s:.1f}" r="{6.0 * s:.1f}" fill="#c83228" stroke="none"/>'
        )
    elif sp in ("garuda", "peacock", "mayura", "hamsa", "uluka"):
        # Sculpted crimson-gold aerial dorsal saddle cushion anchored cleanly onto bird's back
        rx = (84.0 if v in ("high_angle_40", "birdseye_60", "bird_eye") else 78.0) * s
        ry = (30.0 if v in ("high_angle_40", "birdseye_60", "bird_eye") else 22.0) * s
        inner = (
            f'<ellipse cx="0" cy="{6.0 * s:.1f}" rx="{rx * 1.02:.1f}" ry="{ry * 0.86:.1f}" fill="#1a1030" opacity="0.26" stroke="none"/>'
            f'<path d="M{-rx:.1f} {2.0 * s:.1f} Q0 {-ry * 1.15:.1f} {rx:.1f} {2.0 * s:.1f} '
            f'Q0 {ry * 1.18:.1f} {-rx:.1f} {2.0 * s:.1f} Z" fill="#b42e2e" stroke="{INK}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{-rx * 0.82:.1f} {2.0 * s:.1f} Q0 {ry * 0.72:.1f} {rx * 0.82:.1f} {2.0 * s:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="{max(1.8, 4.6 * s):.1f}" stroke-linecap="round"/>'
            f'<path d="M{-rx * 0.62:.1f} {-ry * 0.32:.1f} Q0 {-ry * 0.76:.1f} {rx * 0.62:.1f} {-ry * 0.32:.1f}" '
            f'fill="none" stroke="#f7dc8c" stroke-width="{max(1.4, 2.8 * s):.1f}" stroke-linecap="round"/>'
        )
    else:
        # Quadruped royal velvet-gold saddle seat bolster (Simha, Nandi, Ashva, Mahisha)
        rx = (82.0 if v in ("front", "high_angle_40", "birdseye_60") else 74.0) * s
        ry = (24.0 if v in ("high_angle_40", "birdseye_60") else 18.0) * s
        inner = (
            f'<ellipse cx="0" cy="{5.0 * s:.1f}" rx="{rx * 0.96:.1f}" ry="{ry * 0.80:.1f}" fill="#1a1030" opacity="0.24" stroke="none"/>'
            f'<path d="M{-rx:.1f} 0 Q0 {-ry * 0.96:.1f} {rx:.1f} 0 Q0 {ry * 1.08:.1f} {-rx:.1f} 0 Z" '
            f'fill="#a82828" stroke="{INK}" stroke-width="{sw * 0.9:.1f}"/>'
            f'<path d="M{-rx * 0.80:.1f} {2.0 * s:.1f} Q0 {ry * 0.74:.1f} {rx * 0.80:.1f} {2.0 * s:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="{max(1.6, 4.0 * s):.1f}" stroke-linecap="round"/>'
        )
    return f'<g class="v82-saddle-lock-cushion" transform="translate({px:.1f} {py:.1f}) rotate({rot_deg:.2f})">{inner}</g>'


def _v80_rider_sari_saddle_drape_svg(px, py, rider_scale, view="side", dir_sign=1.0, phase_lag=0.0, speed=1.0, regalia=None):
    """v82 Track D: Phase-lagged v80 Banarasi/Nauvari pleated sari hem or kavacha waist-tasset overhang
    draping cleanly over the saddle bolster edge so mounted riders have zero floating gap or saddle clipping."""
    reg = regalia or {}
    if not (reg.get("has_sari") or reg.get("has_kavacha")):
        return ""
    s = max(0.08, _safe_scale(rider_scale, 0.28))
    d = -1.0 if _safe_num(dir_sign, 1.0) < 0.0 else 1.0
    v = _norm_view(view)
    spd = max(0.3, min(1.7, _safe_num(speed, 1.0)))
    lw = 2.0 * math.pi * _safe_phase(phase_lag, 0.0)
    flut = (14.0 * spd + 12.0 * math.sin(lw - 0.45) * spd) * s
    col = reg.get("cloth_col", "#c0392b")
    col_dk = mix(col, "#261410", 0.30)
    trim = reg.get("trim_col", GOLD)
    zari_hi = "#f8e29c"
    sw = max(1.6, 4.2 * s)
    out = ['<g class="v82-sari-kavacha-saddle-drape">']

    if reg.get("has_sari"):
        # Draped Banarasi/Nauvari silk hem cascading softly over saddle cushion with temple zari border & butta dots
        if v == "front":
            w_d = 124.0 * s
            h_d = 42.0 * s
            out.append(
                f'<path d="M{px - w_d * 0.52:.1f} {py - 8.0 * s:.1f} Q{px:.1f} {py + h_d * 0.92:.1f} {px + w_d * 0.52:.1f} {py - 8.0 * s:.1f} '
                f'Q{px + w_d * 0.34:.1f} {py + h_d * 0.25:.1f} {px:.1f} {py + h_d * 0.34:.1f} '
                f'Q{px - w_d * 0.34:.1f} {py + h_d * 0.25:.1f} {px - w_d * 0.52:.1f} {py - 8.0 * s:.1f} Z" '
                f'fill="{col}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
                f'<path d="M{px - w_d * 0.44:.1f} {py + 4.0 * s:.1f} Q{px:.1f} {py + h_d * 0.72:.1f} {px + w_d * 0.44:.1f} {py + 4.0 * s:.1f}" '
                f'fill="none" stroke="{trim}" stroke-width="{max(1.8, 5.2 * s):.1f}" stroke-linecap="round"/>'
            )
        else:
            # Side / 3/4 / Overhead trailing pleated silk sari hem + zari border locked across saddle flank
            p_d = (
                f"M{px - d * 64.0 * s:.1f} {py - 12.0 * s:.1f} "
                f"Q{px - d * 18.0 * s:.1f} {py + 46.0 * s:.1f} {px + d * 56.0 * s:.1f} {py + 20.0 * s:.1f} "
                f"Q{px + d * 24.0 * s:.1f} {py + 62.0 * s:.1f} {px - d * (44.0 * s + flut * 0.55):.1f} {py + 42.0 * s + 6.0 * s * math.sin(lw):.1f} Z"
            )
            hem_d = (
                f"M{px - d * (42.0 * s + flut * 0.50):.1f} {py + 36.0 * s + 5.0 * s * math.sin(lw):.1f} "
                f"Q{px + d * 8.0 * s:.1f} {py + 52.0 * s:.1f} {px + d * 50.0 * s:.1f} {py + 22.0 * s:.1f}"
            )
            out.append(
                f'<path d="{p_d}" fill="{col}" stroke="{INK}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{px - d * 32.0 * s:.1f} {py + 8.0 * s:.1f} Q{px:.1f} {py + 34.0 * s:.1f} {px + d * 28.0 * s:.1f} {py + 18.0 * s:.1f}" '
                f'fill="none" stroke="{col_dk}" stroke-width="{max(1.4, 3.2 * s):.1f}" opacity="0.58"/>'
                f'<path d="{hem_d}" fill="none" stroke="{trim}" stroke-width="{max(2.0, 6.0 * s):.1f}" stroke-linecap="round"/>'
                f'<path d="{hem_d}" fill="none" stroke="{zari_hi}" stroke-width="{max(1.1, 2.2 * s):.1f}" stroke-dasharray="{max(3.0, 7.0 * s):.1f} {max(3.0, 7.0 * s):.1f}" stroke-linecap="round"/>'
            )
    elif reg.get("has_kavacha"):
        # Golden kavacha waist-tasset & silk uttariya hem settling cleanly onto the saddle cushion
        w_k = 72.0 * s
        out.append(
            f'<path d="M{px - w_k * 0.62:.1f} {py - 4.0 * s:.1f} Q{px:.1f} {py + 26.0 * s:.1f} {px + w_k * 0.62:.1f} {py - 4.0 * s:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="{max(2.0, 5.4 * s):.1f}" stroke-linecap="round"/>'
            f'<path d="M{px - w_k * 0.44:.1f} {py + 2.0 * s:.1f} Q{px:.1f} {py + 18.0 * s:.1f} {px + w_k * 0.44:.1f} {py + 2.0 * s:.1f}" '
            f'fill="none" stroke="{zari_hi}" stroke-width="{max(1.2, 2.4 * s):.1f}" stroke-linecap="round" opacity="0.85"/>'
        )
    out.append("</g>")
    return "".join(out)


def _rider_sync_kinematics(
    phase,
    species="simha",
    mode="gallop",
    mount_pitch=0.0,
    mount_speed=1.0,
    mount_bob=0.0,
    bounce_vel=0.0,
    mount_scale=1.0,
    base_lean=5.0,
    pitch_couple=0.30,
    lean_boost=0.0,
    peak=0.0,
    peak_lean=0.0,
    dir_sign=1.0,
    view="side",
    bob_gain=1.0,
    mount_bank=0.0,
):
    """Compute seamless pelvis-locked saddle contact, pitch-coupled lean, banking-tilt alignment,
    and phase-lagged inertia squash-stretch (rider_lag = phase - 0.08).

    Locks rider pelvis cleanly to the mount's saddle cushion across front, 3/4, and side views
    so the deity never floats above or sinks into the saddle during leaps, swoops, or gallops.
    """
    p = _safe_phase(phase, 0.0)
    rider_lag = (p - RIDER_PHASE_LAG) % 1.0
    lag_w = 2.0 * math.pi * rider_lag
    sp = _MOUNT_SPECIES_ALIASES.get(str(species).lower().strip(), str(species).lower().strip())
    act = str(mode or "gallop").lower().strip()
    v = _norm_view(view)
    spd = max(0.25, min(1.75, _safe_num(mount_speed, 1.0)))
    sc = max(0.05, _safe_scale(mount_scale, 1.0))
    bg = max(0.2, min(2.0, _safe_num(bob_gain, 1.0)))
    bank = max(-22.0, min(22.0, _safe_num(mount_bank, 0.0)))
    mount_pitch = max(-35.0, min(35.0, _safe_num(mount_pitch, 0.0)))
    bounce_vel = _safe_num(bounce_vel, 0.0)
    base_lean = _safe_num(base_lean, 5.0)
    pitch_couple = _safe_num(pitch_couple, 0.30)
    lean_boost = _safe_num(lean_boost, 0.0)
    peak = _safe_num(peak, 0.0)
    peak_lean = _safe_num(peak_lean, 0.0)
    dir_sign = -1.0 if _safe_num(dir_sign, 1.0) < 0.0 else 1.0

    is_airborne = sp in AIRBORNE_MOUNTS and act not in ("strut", "tail_fan", "tail_flourish")
    is_leap = act in ("pounce_maul", "lion_leap", "charge", "horn_charge", "ram_charge", "tusk_charge", "hop", "bounding_leap")

    if is_airborne:
        # Wing downstroke compresses cushion slightly at phase - 0.08; pelvis stays locked to saddle
        bounce_amp = 4.2 * min(1.5, spd) * sc * bg
        bounce_dy = bounce_amp * (0.64 * math.sin(lag_w) + 0.16 * math.sin(2.0 * lag_w))
        torso_lean_dyn = 3.2 * math.sin(lag_w) + 0.80 * math.cos(2.0 * lag_w)
        sq_amt = -0.026 * math.sin(lag_w) * min(1.4, spd) * bg
    elif is_leap:
        # Coiled launch -> heroic forward surge -> soft cushion absorption (no float/sink!)
        leap_env = max(0.0, math.sin(math.pi * rider_lag))
        bounce_amp = 5.2 * min(1.55, spd) * sc * bg
        bounce_dy = bounce_amp * (0.55 * math.sin(lag_w) - 0.20 * leap_env)
        torso_lean_dyn = 4.4 * leap_env + 2.2 * math.sin(lag_w)
        sq_amt = -0.032 * math.sin(lag_w) * min(1.45, spd) * bg
    else:
        # Quadruped / ground stride: 1-beat for gallop, 2-beat for walk/trot/march/scurry
        freq = 1.0 if spd >= 1.15 else 2.0
        bounce_amp = 4.6 * min(1.5, spd) * sc * bg
        vel_inert = -max(-4.5, min(4.5, float(bounce_vel) * 0.015)) * sc * bg
        bounce_dy = bounce_amp * (0.60 * math.sin(freq * lag_w) + 0.16 * math.sin(2.0 * lag_w)) + vel_inert * 0.22
        torso_lean_dyn = 2.6 * min(1.5, spd) * math.sin(freq * lag_w)
        sq_amt = -0.028 * math.sin(freq * lag_w) * min(1.4, spd) * bg

    # Rock-solid pelvis-to-saddle cushion lock (zero floating above or sinking into saddle!)
    bounce_dy = max(-3.2 * sc, min(3.6 * sc, bounce_dy))
    contact_dy = max(-2.0 * sc, min(2.4 * sc, bounce_dy * 0.62))
    rsx, rsy = anim.squash_stretch(sq_amt, max_delta=0.046)

    eff_pitch_couple = max(float(pitch_couple), 0.46)
    raw_side_lean = (
        float(base_lean)
        + float(peak_lean) * float(peak)
        + torso_lean_dyn
        + float(mount_pitch) * eff_pitch_couple
        + float(lean_boost)
    )
    if v == "front":
        # v82 Track D: Lock rider roll tightly to mount banking tilt + subtle phase-lagged counter-balance
        rider_lean = float(dir_sign) * (0.92 * bank + (1.4 + 0.8 * min(1.5, spd)) * math.sin(lag_w))
        bounce_dy *= 0.64
        contact_dy *= 0.64
    elif v == "three_quarter":
        rider_lean = float(dir_sign) * (0.84 * raw_side_lean + 0.74 * bank) + 1.05 * math.sin(lag_w)
    elif v == "high_bank_soar":
        # Lock rider torso tilt cleanly into high-altitude banking roll with smooth counter-balance
        rider_lean = float(dir_sign) * (0.48 * raw_side_lean + 0.84 * bank) + 0.90 * math.sin(lag_w)
        bounce_dy *= 0.64
        contact_dy *= 0.64
    elif v == "bird_eye":
        # Dorsal saddle lock: subtle pitch-coupled forward poise so rider stays anchored atop back
        rider_lean = float(dir_sign) * (0.52 * raw_side_lean + 0.74 * bank) + 0.75 * math.sin(lag_w)
        bounce_dy *= 0.58
        contact_dy *= 0.58
    elif v in OVERHEAD_UNIFIED_VIEWS:
        # Tight 40-60 deg overhead dorsal saddle lock: synced banking roll & zero floating gap!
        ov_damp = 0.26 if v in ("birdseye_60", "overhead_90") else 0.36
        rider_lean = float(dir_sign) * (ov_damp * raw_side_lean + 0.78 * bank) + 0.55 * math.sin(lag_w)
        rider_lean = max(-18.0, min(18.0, rider_lean))
        bounce_dy *= 0.48
        contact_dy *= 0.48
    elif v == "aerial_34":
        rider_lean = float(dir_sign) * (0.72 * raw_side_lean + 0.68 * bank) + 0.95 * math.sin(lag_w)
        bounce_dy *= 0.74
        contact_dy *= 0.74
    else:
        rider_lean = float(dir_sign) * raw_side_lean

    return dict(
        rider_lag=rider_lag,
        lag_w=lag_w,
        bounce_dy=bounce_dy,
        contact_dy=contact_dy,
        rider_lean=rider_lean,
        bank_tilt=bank,
        torso_lean_dyn=torso_lean_dyn,
        rsx=rsx,
        rsy=rsy,
    )


def _stride_contact_dust_puffs(
    phase,
    x=0.0,
    y=0.0,
    scale=1.0,
    dir_sign=1.0,
    speed=1.0,
    view="side",
    col="#d8b57c",
):
    """Warm-crayon hoof/paw ground dust puffs synced to stride contact phases (phase ~ 0.25, 0.75)."""
    p = _safe_phase(phase, 0.0)
    v = _norm_view(view)
    s = min(MAX_DUST_SCALE, max(0.10, _safe_scale(scale, 0.52)))
    spd = max(0.35, min(1.7, _safe_num(speed, 1.0)))
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    d = -1.0 if _safe_num(dir_sign, 1.0) < 0.0 else 1.0
    dk = "#b88d52"
    hi = "#f4e5c2"
    rim = "#7d5a34"
    out = []

    for c_idx, c_phase in enumerate(STRIDE_CONTACT_PHASES):
        age = (p - c_phase) % 1.0
        if age > 0.28:
            continue
        u = age / 0.28
        env = math.sin(math.pi * min(1.0, 0.22 + 0.78 * u)) * (1.0 - 0.52 * u)
        if env <= 0.04:
            continue
        op = min(0.74, (0.68 if c_idx == 0 else 0.62) * env)
        base_r = (13.0 + 18.0 * u) * s * (0.80 + 0.18 * spd)
        if v == "front":
            side_sg = -1.0 if c_idx == 0 else 1.0
            cx = x + side_sg * (138.0 + 44.0 * u) * s
            cy = y - (6.0 + 20.0 * u * spd) * s
            drift_sg = side_sg
        else:
            # Fore-hoof contact at 0.25, hind-hoof contact at 0.75
            foot_off = (128.0 if c_idx == 0 else -138.0) * (0.84 if v == "three_quarter" else 1.0)
            cx = x + d * (foot_off - u * (48.0 + 32.0 * spd)) * s
            cy = y - (6.0 + 18.0 * u * spd) * s
            drift_sg = -d

        puffs = [
            (cx, cy, base_r * 1.12, base_r * 0.76),
            (cx + drift_sg * base_r * 0.82, cy + base_r * 0.14, base_r * 0.80, base_r * 0.58),
            (cx - drift_sg * base_r * 0.58, cy + base_r * 0.20, base_r * 0.66, base_r * 0.48),
        ]
        g = [f'<g class="stride-contact-dust" opacity="{op:.3f}">']
        for px_c, py_c, rx, ry in puffs:
            g.append(
                f'<ellipse cx="{px_c:.1f}" cy="{py_c + 2.8 * s:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{dk}" stroke="none" opacity="0.48"/>'
                f'<ellipse cx="{px_c:.1f}" cy="{py_c:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" stroke="{rim}" stroke-width="{max(1.8, 2.4 * s):.1f}"/>'
                f'<ellipse cx="{px_c - rx * 0.20:.1f}" cy="{py_c - ry * 0.24:.1f}" rx="{rx * 0.54:.1f}" ry="{ry * 0.42:.1f}" fill="{hi}" stroke="none" opacity="0.80"/>'
            )
        if u < 0.65:
            peb_op = (1.0 - u / 0.65) * 0.82
            for k in range(3):
                ang = math.radians(118 + k * 24 + c_idx * 10)
                dist = (18.0 + 38.0 * u) * s
                sx_c = cx + drift_sg * abs(math.cos(ang)) * dist
                sy_c = cy - abs(math.sin(ang)) * dist * 0.68
                g.append(f'<circle cx="{sx_c:.1f}" cy="{sy_c:.1f}" r="{max(1.8, 3.4 * s):.1f}" fill="{dk}" stroke="none" opacity="{peb_op:.2f}"/>')
        g.append("</g>")
        out.append("".join(g))
    return "".join(out)


def _airborne_wind_streaks(
    phase,
    x=0.0,
    y=-285.0,
    scale=1.0,
    dir_sign=1.0,
    intensity=1.0,
    view="side",
    species="garuda",
):
    """Warm-crayon aerodynamic wind streaks for airborne mounts (garuda, hamsa, mayura)."""
    if intensity <= 0.02:
        return ""
    p = _safe_phase(phase, 0.0)
    v = _norm_view(view)
    s = max(0.15, float(scale))
    d = float(dir_sign)
    sp = _MOUNT_SPECIES_ALIASES.get(str(species).lower().strip(), str(species).lower().strip())
    downstroke_pulse = 0.78 + 0.32 * max(0.0, math.sin(2.0 * math.pi * p))
    inten = float(intensity) * downstroke_pulse

    if sp == "hamsa":
        c_hi, c_mid, c_acc = "#f7efdc", "#e8cf92", "#d2b67e"
    elif sp in ("peacock", "mayura"):
        c_hi, c_mid, c_acc = "#f5ecd4", "#d6be70", "#a8b26e"
    elif sp in ("uluka", "owl"):
        c_hi, c_mid, c_acc = "#f4e8ca", "#dca84e", "#c28a3e"
    else:
        c_hi, c_mid, c_acc = "#faf1d8", "#ebb852", "#d98c36"

    out = ['<g class="airborne-wind-streaks" stroke-linecap="round" fill="none">']
    if v == "front":
        for i in range(4):
            u = (p + i * 0.25) % 1.0
            fade = math.sin(math.pi * u)
            op = min(0.84, (0.58 + 0.16 * (i % 2)) * inten * (0.35 + 0.65 * fade))
            r0 = (220.0 + 55.0 * u) * s
            r1 = r0 + (115.0 + 35.0 * inten) * s
            ang = math.radians(16.0 + i * 26.0)
            col_use = c_hi if i % 2 == 0 else c_mid
            sw = max(1.8, (4.2 - 0.4 * i) * s)
            for sg in (-1.0, 1.0):
                x0 = float(x) + sg * r0 * math.cos(ang)
                y0 = float(y) - r0 * math.sin(ang) * 0.58
                x1 = float(x) + sg * r1 * math.cos(ang)
                y1 = float(y) - r1 * math.sin(ang) * 0.58
                out.append(
                    f'<path d="M{x0:.1f} {y0:.1f} Q{(x0 + x1) * 0.5:.1f} {(y0 + y1) * 0.5 - 10.0 * s:.1f} {x1:.1f} {y1:.1f}" '
                    f'stroke="{col_use}" stroke-width="{sw:.1f}" opacity="{op:.3f}"/>'
                )
    else:
        span_x = (440.0 if v == "side" else 380.0) * s
        specs = [
            (-155.0, 210.0, 4.6, 0.72, 0.08, c_hi),
            (-70.0, 255.0, 5.2, 0.76, 0.36, c_mid),
            (25.0, 195.0, 4.2, 0.66, 0.64, c_hi),
            (110.0, 220.0, 4.4, 0.68, 0.88, c_acc),
        ]
        for dy_off, length, sw_base, base_op, off, col_use in specs:
            u = (p + off) % 1.0
            x_head = float(x) + d * span_x * (0.85 - 1.85 * u)
            L = length * s * (0.85 + 0.28 * inten)
            fade = math.sin(math.pi * u)
            op = min(0.86, base_op * inten * (0.38 + 0.62 * fade))
            yy = float(y) + dy_off * s
            out.append(
                f'<path d="M{x_head:.1f} {yy:.1f} Q{x_head - d * L * 0.5:.1f} {yy - 6.0 * s:.1f} {x_head - d * L:.1f} {yy + 2.5 * s:.1f}" '
                f'stroke="{col_use}" stroke-width="{max(1.8, sw_base * s):.1f}" opacity="{op:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _mushika_tail_balance_wave(phase, mode="scurry", view="side", bob=0.0):
    """Articulated sinuous tail counterbalance wave for Mushika scurry & hop across side, 3/4, and front."""
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    v = _norm_view(view)
    is_hop = str(mode).lower().strip() == "hop"
    amp = 38.0 if is_hop else 24.0
    freq = 1.0 if is_hop else 2.0
    w1 = amp * math.sin(freq * w - 0.55)
    w2 = amp * 1.35 * math.sin(freq * w - 1.25)
    tail_col = "#c99b8c"
    tail_hi = "#e6bfb2"
    if v == "front":
        # Expressive S-curling tail visible peeking around Mushika's haunch for balance!
        tx1 = 98.0 + w1 * 0.55
        ty1 = -132.0 + bob - abs(w1) * 0.35
        tx2 = 164.0 + w2 * 0.72
        ty2 = -182.0 + bob - (36.0 if is_hop else 12.0) + w2 * 0.30
        d = f"M62 {-108.0 + bob:.1f} Q{tx1:.1f} {ty1:.1f} {tx2:.1f} {ty2:.1f}"
    else:
        sx_t = 0.85 if v == "three_quarter" else 1.0
        tx0, ty0 = -146.0 * sx_t, -124.0 + bob
        tx1, ty1 = -242.0 * sx_t, -154.0 + bob + w1
        tx2, ty2 = -336.0 * sx_t, -138.0 + bob - (42.0 if is_hop else 16.0) + w2
        d = f"M{tx0:.1f} {ty0:.1f} Q{tx1:.1f} {ty1:.1f} {tx2:.1f} {ty2:.1f}"
    return (
        f'<g class="mushika-tail-wave" fill="none" stroke-linecap="round">'
        f'<path d="{d}" stroke="{INK}" stroke-width="15.0"/>'
        f'<path d="{d}" stroke="{tail_col}" stroke-width="8.5"/>'
        f'<path d="{d}" stroke="{tail_hi}" stroke-width="2.8" opacity="0.72"/>'
        f"</g>"
    )


def _build_mushika_animated_mount(
    phase,
    gait_name="scurry",
    x=0.0,
    y=0.0,
    scale=1.0,
    flip=False,
    dust=True,
    shadow=True,
    view="side",
):
    """Wrap Mushika (Ganesha's vahana) into a full AnimatedMount with nimble scurry & springy hop
    kinematics, sinusoidal tail balance wave, banking tilt, and hoof/paw contact dust."""
    import vahana_combat as _vc

    p = float(phase) % 1.0
    v = _norm_view(view)
    g_low = str(gait_name or "scurry").lower().strip()
    is_hop = g_low == "hop"
    is_scurry = g_low in ("scurry", "walk", "trot")
    w = 2.0 * math.pi * p

    if is_hop:
        # Springy parabolic hop arc with coiled hind launch & soft landing compression
        hop_arc = max(0.0, math.sin(math.pi * p)) ** 1.12
        bob = -72.0 * hop_arc
        bounce_vel = -72.0 * math.pi * math.cos(math.pi * p)
        pitch = -11.5 * math.cos(math.pi * p)
        bank_roll = 4.2 * math.sin(w) if v in ("front", "three_quarter") else 0.0
        lift_frac = min(1.0, hop_arc * 0.92)
        speed = 1.24
    elif is_scurry:
        # Rapid agile double-frequency scurry patter with low crouch & darting energy
        bob = -11.0 * (0.5 + 0.5 * math.sin(4.0 * math.pi * p - 0.35))
        bounce_vel = -22.0 * math.pi * math.cos(4.0 * math.pi * p - 0.35)
        pitch = -2.4 + 3.4 * math.sin(2.0 * w)
        bank_roll = 3.6 * math.sin(2.0 * w) if v in ("front", "three_quarter") else 0.0
        lift_frac = max(0.0, min(1.0, (-bob) / 18.0))
        speed = 1.12
    else:
        bob = -14.0 * (0.5 + 0.5 * math.sin(2.0 * w - 0.3))
        bounce_vel = -14.0 * math.cos(2.0 * w - 0.3) * 2.0 * math.pi
        pitch = -3.0 + 4.5 * math.sin(w)
        bank_roll = 2.8 * math.sin(w) if v in ("front", "three_quarter") else 0.0
        lift_frac = max(0.0, min(1.0, (-bob) / 18.0))
        speed = 1.05

    raw_body = _vc.vahana_attack_svg(
        "mushika",
        "dart_bite",
        phase=p,
        x=0.0,
        y=0.0,
        scale=1.0,
        view=v,
        facing=1,
    )
    tail_wave = _mushika_tail_balance_wave(p, mode=g_low, view=v, bob=bob)
    pivot_y = -150.0
    if v == "front":
        body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({bank_roll:.2f} 0 {pivot_y:.1f})">{raw_body}</g>'
        seat_x, seat_y = _rot_pt(0.0, -245.0 + bob, 0.0, pivot_y + bob, bank_roll)
    elif v == "three_quarter":
        skew_y = -2.2 + 1.4 * math.sin(w)
        body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch * 0.65:.2f} -10 {pivot_y:.1f}) skewY({skew_y:.2f})">{raw_body}</g>'
        sx0, sy0 = _rot_pt(-14.0, -245.0 + bob, -10.0, pivot_y + bob, pitch * 0.65)
        seat_x, seat_y = sx0, sy0 + sx0 * math.tan(math.radians(skew_y))
        bank_roll += skew_y * 0.65
    else:
        body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} -10 {pivot_y:.1f})">{raw_body}</g>'
        seat_x, seat_y = _rot_pt(-18.0, -245.0 + bob, -10.0, pivot_y + bob, pitch)

    gsh = _dynamic_shadow(0.0, 12.0, 185.0, 22.0, lift_frac=lift_frac) if shadow else ""
    fx_front = _stride_contact_dust_puffs(p, x=0.0, y=6.0, scale=0.92 if is_hop else 0.82, dir_sign=1.0, speed=speed, view=v) if dust else ""
    mt = AnimatedMount(
        "mushika",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=tail_wave,
        fx_front=fx_front,
        phase=p,
        mode=str(gait_name),
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=speed,
        bank_roll=bank_roll,
    )
    return mt.place(x, y, scale, flip=flip)

def mounted_motion_frame(
    mount_species="simha",
    rider="chandika",
    phase=0.0,
    gait="gallop",
    x=640.0,
    y=560.0,
    mount_scale=0.55,
    rider_scale=None,
    flip=False,
    em="angry",
    arms=None,
    lean_boost=0.0,
    dust=True,
    wind=True,
    shadow=True,
    rider_trail=True,
    rider_uid="rd",
    view="side",
    **rider_kwargs,
):
    """Compose a synced animated mount + mounted deity/human rider frame.

    Returns (scene_objects, info_dict):
      scene_objects: [AnimatedMount, _MountedRiderWrap] ready for crayon_human.scene(objs, ...)
      info_dict: dict with mount, rider, seat_world, rider_lean, rider_bounce_dy, rider_lag, secondary_motion
    """
    sp_raw = str(mount_species).lower().strip()
    sp = _MOUNT_SPECIES_ALIASES.get(sp_raw, sp_raw)
    p = _safe_phase(phase, 0.0)
    x = _safe_num(x, 640.0)
    y = _safe_num(y, 560.0)
    mount_scale = _safe_scale(mount_scale, 0.55)
    lean_boost = _safe_num(lean_boost, 0.0)
    v = _norm_view(view)
    dir_sign = -1.0 if flip else 1.0

    camera_pitch_deg = rider_kwargs.pop("camera_pitch_deg", None)
    altitude_px = rider_kwargs.pop("altitude_px", None)
    bank_deg = rider_kwargs.pop("bank_deg", None)
    is_ov = _is_unified_overhead(view, camera_pitch_deg)
    if is_ov:
        mt = _build_unified_overhead_mount(
            sp, phase=p, mode=gait, view=view, camera_pitch_deg=camera_pitch_deg,
            altitude_px=altitude_px, bank_deg=bank_deg, wind=wind, dust=dust, shadow=shadow,
        ).place(x, y, mount_scale, flip=flip)
    elif sp in BIRD_SPECIES:
        mt = animate_bird(sp, phase=p, mode=gait, x=x, y=y, scale=mount_scale, flip=flip, wind=wind, shadow=shadow, view=v)
    elif sp in QUADRUPED_SPECIES:
        mt = animate_quadruped(sp, phase=p, gait=gait, x=x, y=y, scale=mount_scale, flip=flip, dust=dust, shadow=shadow, view=v)
    elif sp in AQUATIC_SPECIES:
        mt = animate_aquatic(sp, phase=p, mode=gait, x=x, y=y, scale=mount_scale, flip=flip, ripples=True, shadow=False, view=v)
    elif sp == "mushika":
        mt = _build_mushika_animated_mount(p, gait_name=gait, x=x, y=y, scale=mount_scale, flip=flip, dust=dust, shadow=shadow, view=v)
    else:
        import animal_motion as am
        mt = am.animate_animal_obj(sp, action=gait, phase=p, x=x, y=y, scale=mount_scale, flip=flip, dust=dust, wind=wind, shadow=shadow, view=v)

    # Layer stride-contact warm-crayon dust puffs (phase ~ 0.25, 0.75) on ground mounts
    # and warm-crayon aerodynamic wind streaks on airborne mounts (garuda, hamsa, mayura)
    if dust and sp not in _NO_GROUND_DUST_SPECIES and sp != "mushika" and v not in AERIAL_VIEWS:
        mt.fx_front = (mt.fx_front or "") + _stride_contact_dust_puffs(
            p, x=0.0, y=4.0, scale=0.52, dir_sign=1.0, speed=mt.speed, view=v
        )
    if wind and sp in AIRBORNE_MOUNTS and v not in AERIAL_VIEWS:
        mt.fx_back = (mt.fx_back or "") + _airborne_wind_streaks(
            p, x=0.0, y=-295.0 + mt.bob * 0.35, scale=1.0, dir_sign=1.0, intensity=min(1.4, max(0.75, mt.speed)), view=v, species=sp
        )

    if is_ov:
        r_ratio = 0.26 if sp in ("airavata", "mushika") else 0.30
    else:
        r_ratio = 0.40 if sp == "airavata" else 0.485
    if rider_scale is None:
        rider_scale = mount_scale * r_ratio
    else:
        rider_scale = _safe_scale(rider_scale, mount_scale * r_ratio)

    base_lean = 6.0 + 7.2 * min(1.5, mt.speed)
    sync = _rider_sync_kinematics(
        p,
        species=sp,
        mode=gait,
        mount_pitch=mt.pitch,
        mount_speed=mt.speed,
        mount_bob=mt.bob,
        bounce_vel=mt.bounce_vel,
        mount_scale=mount_scale,
        base_lean=base_lean,
        pitch_couple=0.44,
        lean_boost=lean_boost,
        dir_sign=dir_sign,
        view=v,
        mount_bank=getattr(mt, "bank_roll", 0.0),
    )
    rider_lag = sync["rider_lag"]
    lag_w = sync["lag_w"]
    rider_bounce_dy = sync["contact_dy"]
    rider_lean = sync["rider_lean"]
    rsx, rsy = sync["rsx"], sync["rsy"]

    w = 2.0 * math.pi * p
    if v == "front":
        sw_main = 8.5 * math.sin(lag_w - 0.35) * min(1.4, mt.speed)
        sw_lag = 10.5 * math.sin(lag_w - 0.65) * min(1.4, mt.speed)
    else:
        sw_main = -dir_sign * (10.0 * mt.speed + 8.5 * math.sin(lag_w - 0.35) * mt.speed)
        sw_lag = -dir_sign * (12.0 * mt.speed + 10.0 * math.sin(lag_w - 0.65) * mt.speed)
    braid_sw = (
        max(-30.0, min(30.0, sw_main * 0.85)),
        max(-30.0, min(30.0, sw_lag * 1.05)),
        max(-30.0, min(30.0, sw_lag * 1.25)),
    )
    jewel_l = max(-24.0, min(24.0, -dir_sign * (7.0 * mt.speed + 8.0 * math.sin(lag_w - 0.30) * mt.speed)))
    jewel_r = max(-24.0, min(24.0, -dir_sign * (6.0 * mt.speed + 7.2 * math.sin(lag_w - 0.52) * mt.speed)))
    sec_kwargs = dict(
        hair_sway=max(-24.0, min(24.0, sw_main)),
        braid_sway=braid_sw,
        cloth_sway=max(-18.0, min(18.0, sw_main * 0.72)),
        pallu_sway=max(-20.0, min(20.0, sw_lag * 0.92)),
        neck_sway=max(-14.0, min(14.0, sw_main * 0.48)),
        jewel_sway=(jewel_l, jewel_r),
        head_nod_dy=max(-4.0, min(10.0, 3.5 * abs(math.sin(lag_w)) * mt.speed)),
        head_tilt=max(-12.0, min(12.0, -rider_lean * 0.38)),
    )

    seat_wx, seat_wy = mt.world_seat()
    seat_wx = _safe_num(seat_wx, x)
    seat_wy = _safe_num(seat_wy, y - 160.0 * mount_scale)
    rider_bounce_dy = _safe_num(rider_bounce_dy, 0.0)
    rider_lean = _safe_num(rider_lean, 0.0)
    rsx = _safe_scale(rsx, 1.0, min_scale=0.5)
    rsy = _safe_scale(rsy, 1.0, min_scale=0.5)

    pitch_rad = math.radians(max(-28.0, min(28.0, _safe_num(mt.pitch, 0.0))))
    bank_rad = math.radians(max(-24.0, min(24.0, _safe_num(getattr(mt, "bank_roll", 0.0), 0.0))))
    if is_ov:
        ov_pitch = _safe_num(
            getattr(mt, "camera_pitch_deg", bpc.pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=50.0)),
            50.0,
        )
        cos_p, sin_p = bpc.foreshorten_factors(ov_pitch)
        # Lock rider pelvis dead-center onto foreshortened dorsal saddle cushion (zero float/drift)
        px = seat_wx + dir_sign * (1.2 * cos_p) * mount_scale + math.sin(bank_rad) * 4.0 * mount_scale
        py = seat_wy + (3.2 + 3.8 * cos_p) * mount_scale + rider_bounce_dy
    elif v == "front":
        ov_pitch = None
        px = seat_wx + math.sin(bank_rad) * 5.0 * mount_scale
        py = seat_wy + (8.0 if sp == "airavata" else 6.0) * mount_scale + rider_bounce_dy
    elif v in AERIAL_VIEWS:
        ov_pitch = None
        dx_f = 0.72 if v == "bird_eye" else 0.84
        dy_aer = 5.0 if v == "bird_eye" else 9.0
        px = seat_wx + dir_sign * (3.0 * dx_f - 4.0 * math.sin(pitch_rad)) * mount_scale
        py = seat_wy + dy_aer * mount_scale + rider_bounce_dy
    else:
        ov_pitch = None
        dx_f = 0.84 if v == "three_quarter" else 1.0
        # Pitch-compensated pelvis lock: prevents forward/backward drift or floating gap on steep gallop/swoop pitch
        px = seat_wx + dir_sign * (4.0 * dx_f - 6.0 * math.sin(pitch_rad)) * mount_scale
        py = seat_wy + (12.0 + 3.0 * (1.0 - math.cos(pitch_rad))) * mount_scale + rider_bounce_dy

    eff_uid = f"rd{next(_RIDER_UID_SEQ)}_{int(p * 1000)}" if (rider_uid is None or rider_uid == "rd") else f"{rider_uid}_{int(p * 1000)}"
    rider_facing = rider_kwargs.get("facing", 1)
    fig = _build_rider_figure(rider, eff_uid, em, arms, sec_kwargs, rider_kwargs, view=v, facing=rider_facing)
    fig.place(px, py - 530.0 * rider_scale, rider_scale, flip=flip)

    regalia = _detect_rider_regalia(rider, rider_fig=fig, rider_kwargs=rider_kwargs)
    saddle_cushion = _saddle_lock_cushion_svg(
        sp, px, py + 4.0 * mount_scale, mount_scale, view=v, dir_sign=dir_sign,
        bank_roll=getattr(mt, "bank_roll", 0.0), pitch=mt.pitch, regalia=regalia,
    )
    sari_drape = _v80_rider_sari_saddle_drape_svg(
        px, py, rider_scale, view=v, dir_sign=dir_sign, phase_lag=rider_lag, speed=mt.speed, regalia=regalia,
    )
    saddle_contact_sh = (
        f'<ellipse cx="{px:.1f}" cy="{py + 6.0 * mount_scale:.1f}" rx="{56.0 * mount_scale:.1f}" ry="{14.0 * mount_scale:.1f}" '
        f'fill="#1a1030" opacity="0.24" stroke="none"/>'
    )
    ribbons_svg = ""
    if rider_trail and v != "front":
        sari_col = rider_kwargs.get("lower_color", regalia.get("cloth_col", "#c82e2a"))
        hair_col = rider_kwargs.get("hair_color", "#1a1226")
        ribbons_svg = _rider_trail_ribbons(px, py, rider_scale, rider_lag, mt.speed, dir_sign=dir_sign, sari_col=sari_col, hair_col=hair_col)

    if is_ov:
        cos_p, sin_p = bpc.foreshorten_factors(ov_pitch)
        rsy = rsy * max(0.64, 0.46 + 0.54 * cos_p)
        ov_sh = bpc.project_altitude_shadow(px, py, altitude_px=getattr(mt, "altitude_px", 0.0), pitch_deg=ov_pitch, radius_x=58.0 * mount_scale)
        saddle_contact_sh = (
            f'<ellipse cx="{px:.1f}" cy="{py + 3.0 * mount_scale:.1f}" rx="{50.0 * mount_scale:.1f}" ry="{max(8.0, 24.0 * sin_p * mount_scale):.1f}" '
            f'fill="{bpc.BIRDSEYE_PALETTE["shadow_plum"]}" opacity="0.28" stroke="none"/>'
        )
        trail_svg = saddle_contact_sh + saddle_cushion + sari_drape + (f'<g opacity="0.72">{ribbons_svg}</g>' if ribbons_svg else "")
    else:
        ov_sh = None
        trail_svg = saddle_contact_sh + saddle_cushion + sari_drape + ribbons_svg

    wrapped_rider = _MountedRiderWrap(fig, px, py, lean_deg=rider_lean, sx=rsx, sy=rsy, trail_svg=trail_svg)
    info = dict(
        mount=mt,
        rider=fig,
        seat_world=(seat_wx, seat_wy),
        rider_anchor=(px, py),
        rider_lean=rider_lean,
        rider_bounce_dy=rider_bounce_dy,
        rider_lag=rider_lag,
        view=v,
        camera_pitch_deg=ov_pitch,
        altitude_shadow=ov_sh if ov_sh is not None else getattr(mt, "altitude_shadow", None),
        overhead_archetype=getattr(mt, "overhead_archetype", None),
        secondary_motion=sec_kwargs,
    )
    if mt.fg_body:
        return [_MountLayerWrap(mt, "back"), wrapped_rider, _MountLayerWrap(mt, "front")], info
    return [mt, wrapped_rider], info



# ---------------------------------------------------------------------------
# Synchronized Rider-on-Vahana Mounting (`mount_with_rider`)
# ---------------------------------------------------------------------------
MOUNT_ANCHOR_SPECS = {
    "nandi": dict(
        seat_dx=-40.0,
        seat_dy=-4.0,
        rider_ratio=0.49,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.28,
        bob_freq=2.0,
        bob_gain=0.80,
        base_lean=3.0,
        default_action="walk",
        saddle_pad=False,
    ),
    "mahisha": dict(
        seat_dx=-36.0,
        seat_dy=-2.0,
        rider_ratio=0.56,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.28,
        bob_freq=2.0,
        bob_gain=0.80,
        base_lean=3.5,
        default_action="walk",
        saddle_pad=False,
    ),
    "simha": dict(
        seat_dx=-22.0,
        seat_dy=-12.0,
        rider_ratio=0.48,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.34,
        bob_freq=1.0,
        bob_gain=0.95,
        base_lean=5.0,
        default_action="gallop",
        saddle_pad=False,
    ),
    "narasimhi": dict(
        seat_dx=-22.0,
        seat_dy=-12.0,
        rider_ratio=0.48,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.34,
        bob_freq=1.0,
        bob_gain=0.95,
        base_lean=5.0,
        default_action="gallop",
        saddle_pad=False,
    ),
    "airavata": dict(
        seat_dx=-10.0,
        seat_dy=-8.0,
        rider_ratio=0.45,
        hip_y_seat=1390.0,
        hip_y_stand=1350.0,
        layer_mode="howdah",
        pitch_couple=0.22,
        bob_freq=2.0,
        bob_gain=0.70,
        base_lean=2.2,
        default_action="march",
        saddle_pad=False,
    ),
    "garuda": dict(
        seat_dx=-6.0,
        seat_dy=-24.0,
        rider_ratio=0.46,
        hip_y_seat=1385.0,
        hip_y_stand=1345.0,
        layer_mode="saddle",
        pitch_couple=0.30,
        bob_freq=1.0,
        bob_gain=0.92,
        base_lean=5.5,
        default_action="wingbeat",
        saddle_pad=True,
    ),
    "peacock": dict(
        seat_dx=-10.0,
        seat_dy=-12.0,
        rider_ratio=0.44,
        hip_y_seat=1385.0,
        hip_y_stand=1345.0,
        layer_mode="saddle",
        pitch_couple=0.28,
        bob_freq=1.0,
        bob_gain=0.88,
        base_lean=4.5,
        default_action="wingbeat",
        saddle_pad=True,
    ),
    "hamsa": dict(
        seat_dx=-6.0,
        seat_dy=-8.0,
        rider_ratio=0.48,
        hip_y_seat=1385.0,
        hip_y_stand=1345.0,
        layer_mode="saddle",
        pitch_couple=0.26,
        bob_freq=1.0,
        bob_gain=0.84,
        base_lean=3.5,
        default_action="wingbeat",
        saddle_pad=False,
    ),
    "uluka": dict(
        seat_dx=-8.0,
        seat_dy=-10.0,
        rider_ratio=0.46,
        hip_y_seat=1385.0,
        hip_y_stand=1345.0,
        layer_mode="saddle",
        pitch_couple=0.28,
        bob_freq=1.0,
        bob_gain=0.85,
        base_lean=4.0,
        default_action="flap",
        saddle_pad=False,
    ),
    "ratha": dict(
        seat_dx=-36.0,
        seat_dy=156.0,
        rider_ratio=0.47,
        hip_y_seat=1410.0,
        hip_y_stand=1680.0,
        layer_mode="chariot",
        pitch_couple=0.18,
        bob_freq=2.0,
        bob_gain=0.62,
        base_lean=3.0,
        default_action="gallop",
        saddle_pad=False,
    ),
    "pushpaka": dict(
        seat_dx=-150.0,
        seat_dy=0.0,
        rider_ratio=0.42,
        hip_y_seat=1390.0,
        hip_y_stand=1620.0,
        layer_mode="saddle",
        pitch_couple=0.18,
        bob_freq=1.0,
        bob_gain=0.60,
        base_lean=1.5,
        default_action="hover_fly",
        saddle_pad=False,
    ),
    "varaha": dict(
        seat_dx=-14.0,
        seat_dy=-10.0,
        rider_ratio=0.41,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.30,
        bob_freq=2.0,
        bob_gain=0.82,
        base_lean=4.5,
        default_action="charge",
        saddle_pad=False,
    ),
    "ashva": dict(
        seat_dx=-18.0,
        seat_dy=-10.0,
        rider_ratio=0.47,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.32,
        bob_freq=1.0,
        bob_gain=0.90,
        base_lean=5.0,
        default_action="parade_gallop",
        saddle_pad=False,
    ),
    "makara": dict(
        seat_dx=-12.0,
        seat_dy=-6.0,
        rider_ratio=0.41,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.26,
        bob_freq=1.0,
        bob_gain=0.76,
        base_lean=3.5,
        default_action="swim",
        saddle_pad=False,
    ),
    "mesha": dict(
        seat_dx=-16.0,
        seat_dy=-6.0,
        rider_ratio=0.55,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.30,
        bob_freq=2.0,
        bob_gain=0.84,
        base_lean=4.0,
        default_action="trot",
        saddle_pad=False,
    ),
    "mushika": dict(
        seat_dx=-8.0,
        seat_dy=-6.0,
        rider_ratio=0.55,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.25,
        bob_freq=2.0,
        bob_gain=0.75,
        base_lean=3.0,
        default_action="dart_bite",
        saddle_pad=False,
    ),
    "kurma": dict(
        seat_dx=0.0,
        seat_dy=-8.0,
        rider_ratio=0.46,
        hip_y_seat=1385.0,
        hip_y_stand=1350.0,
        layer_mode="saddle",
        pitch_couple=0.22,
        bob_freq=2.0,
        bob_gain=0.62,
        base_lean=2.0,
        default_action="sacred_stride",
        saddle_pad=False,
    ),
}

_MOUNT_SPECIES_ALIASES = {
    "lion": "simha",
    "durga_lion": "simha",
    "bull": "nandi",
    "elephant": "airavata",
    "buffalo": "mahisha",
    "boar": "varaha",
    "varahi_boar": "varaha",
    "horse": "ashva",
    "stallion": "ashva",
    "ram": "mesha",
    "crocodile": "makara",
    "sea_monster": "makara",
    "mouse": "mushika",
    "rat": "mushika",
    "mayura": "peacock",
    "swan": "hamsa",
    "owl": "uluka",
    "lakshmi_owl": "uluka",
    "chariot": "ratha",
    "surya_ratha": "ratha",
    "vimana": "pushpaka",
    "pushpaka_vimana": "pushpaka",
    "tortoise": "kurma",
    "turtle": "kurma",
}


def _spring_damped_saddle_bob(
    phase,
    mount_bob,
    bounce_vel,
    speed,
    freq_mult=2.0,
    stiffness=1.65,
    damping=0.42,
    gain=0.85,
    scale=1.0,
):
    """2nd-order steady-state harmonic spring-damper response for a rider on a moving saddle.

    Computes amplitude magnification H(r, zeta) and phase lag phi(r, zeta) from the mount's
    periodic bob and vertical velocity, returning:
      (saddle_bob_dy, spring_vel, phase_lag_rad, squash_x, squash_y)
    """
    p = float(phase) % 1.0
    wn = max(0.35, float(stiffness))
    zeta = max(0.12, min(1.8, float(damping)))
    r = float(freq_mult) / wn
    denom = math.sqrt((1.0 - r * r) ** 2 + (2.0 * zeta * r) ** 2)
    H = min(1.55, 1.0 / max(0.25, denom))
    phi = math.atan2(2.0 * zeta * r, 1.0 - r * r)

    w = 2.0 * math.pi * float(freq_mult) * p
    # Drive amplitude from both gait speed and instantaneous mount bob/velocity
    base_amp = (6.5 + 9.5 * min(1.6, float(speed))) * float(gain) * float(scale)
    harmonic_dy = base_amp * H * math.sin(w - phi)
    # Inertial lag contribution from mount vertical velocity (clamped for tight saddle contact)
    vel_lag = -max(-12.0, min(12.0, float(bounce_vel) * 0.045)) * float(scale) * float(gain)
    saddle_bob_dy = max(-22.0 * scale, min(22.0 * scale, harmonic_dy * 0.65 + vel_lag * 0.35))
    spring_vel = base_amp * H * 2.0 * math.pi * float(freq_mult) * math.cos(w - phi)

    # Subtle volume-preserving saddle-impact squash-and-stretch
    sq_amt = -0.022 * math.sin(w - phi) * min(1.4, float(speed)) * float(gain)
    rsx, rsy = anim.squash_stretch(sq_amt, max_delta=0.042)
    return saddle_bob_dy, spring_vel, phi, rsx, rsy


def _howdah_bolster_svg(px, py, scale, dir_sign=1.0):
    """Royal golden-crimson howdah bolster cushion & lotus seat rim for Airavata riders."""
    s = float(scale)
    w_pad = 128.0 * s
    h_pad = 34.0 * s
    # Back bolster + lotus seat rail behind/under the seated deity
    bx = px - dir_sign * 42.0 * s
    by = py - 24.0 * s
    return (
        f'<g stroke="{INK}" stroke-width="{max(2.2, 5.2 * s):.1f}" stroke-linejoin="round">'
        f'<ellipse cx="{px:.1f}" cy="{py + 6.0 * s:.1f}" rx="{w_pad * 0.85:.1f}" ry="{16.0 * s:.1f}" fill="#1a1030" opacity="0.22" stroke="none"/>'
        f'<rect x="{px - w_pad * 0.56:.1f}" y="{py - h_pad * 0.65:.1f}" width="{w_pad * 1.12:.1f}" height="{h_pad:.1f}" rx="{14.0 * s:.1f}" fill="#b82e2e"/>'
        f'<path d="M{px - w_pad * 0.50:.1f} {py - h_pad * 0.15:.1f} H{px + w_pad * 0.50:.1f}" stroke="{GOLD}" stroke-width="{max(2.0, 5.0 * s):.1f}"/>'
        f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{24.0 * s:.1f}" ry="{18.0 * s:.1f}" fill="#c83228"/>'
        f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{11.0 * s:.1f}" ry="{11.0 * s:.1f}" fill="{GOLD}"/>'
        f"</g>"
    )


def _garuda_saddle_pad_svg(px, py, scale):
    """Compact royal crimson-gold saddle cushion placed cleanly on Garuda/Mayura's back."""
    s = float(scale)
    rx = 74.0 * s
    ry = 22.0 * s
    return (
        f'<g stroke="{INK}" stroke-width="{max(2.0, 4.8 * s):.1f}" stroke-linejoin="round">'
        f'<ellipse cx="{px:.1f}" cy="{py + 7.0 * s:.1f}" rx="{rx * 0.96:.1f}" ry="{ry * 0.82:.1f}" fill="#1a1030" opacity="0.22" stroke="none"/>'
        f'<path d="M{px - rx:.1f} {py + 4.0 * s:.1f} Q{px:.1f} {py - ry * 1.15:.1f} {px + rx:.1f} {py + 4.0 * s:.1f} '
        f'Q{px:.1f} {py + ry * 1.20:.1f} {px - rx:.1f} {py + 4.0 * s:.1f} Z" fill="#b82e2e"/>'
        f'<path d="M{px - rx * 0.84:.1f} {py + 3.0 * s:.1f} Q{px:.1f} {py + ry * 0.72:.1f} {px + rx * 0.84:.1f} {py + 3.0 * s:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="{max(2.0, 4.4 * s):.1f}" stroke-linecap="round"/>'
        f"</g>"
    )


def _astride_saddle_drape_svg(rider_fig, px, py, rider_scale, dir_sign=1.0):
    """For a pose='stand' Figure mounted on a saddle vahana, render a natural astride/bent riding
    leg & draped lap resting cleanly against the mount's flank using the Figure's own skin & cloth."""
    sk = getattr(rider_fig, "sk", None) or {}
    skin_base = sk.get("base", "#e0a878")
    skin_sh = sk.get("shade", mix(skin_base, "#1a1030", 0.28))
    skin_lt = sk.get("light", mix(skin_base, "#fffaf0", 0.35))
    lower_kind = str(getattr(rider_fig, "lower", "dhoti") or "dhoti").lower()
    cloth_col = getattr(rider_fig, "lc", None) or "#c82e2a"
    trim_col = getattr(rider_fig, "trim", None) or GOLD
    if lower_kind == "tiger":
        cloth_col = "#e89c38"
        trim_col = "#b87a16"
    cloth_dk = mix(cloth_col, "#1a1030", 0.28)
    s = float(rider_scale)
    d = float(dir_sign)
    sw = max(2.2, 6.2 * s)

    # Coordinate frame: (px, py) is the saddle contact center under the rider's pelvis.
    # Thigh sweeps forward (d * +x), knee bends down-back along the flank, bare foot with gold anklet!
    hip_x, hip_y = px - d * 14.0 * s, py - 16.0 * s
    knee_x, knee_y = px + d * 94.0 * s, py + 18.0 * s
    shin_x, shin_y = px + d * 70.0 * s, py + 132.0 * s
    foot_x, foot_y = px + d * 96.0 * s, py + 158.0 * s

    # Draped cloth lap/thigh covering hip -> knee
    lap_d = (
        f"M{hip_x - d * 68.0 * s:.1f} {hip_y - 30.0 * s:.1f} "
        f"Q{px + d * 24.0 * s:.1f} {hip_y - 46.0 * s:.1f} {knee_x + d * 20.0 * s:.1f} {knee_y - 26.0 * s:.1f} "
        f"Q{knee_x + d * 32.0 * s:.1f} {knee_y + 16.0 * s:.1f} {knee_x - d * 6.0 * s:.1f} {knee_y + 34.0 * s:.1f} "
        f"Q{px - d * 4.0 * s:.1f} {py + 44.0 * s:.1f} {hip_x - d * 64.0 * s:.1f} {py + 28.0 * s:.1f} Z"
    )
    hem_d = (
        f"M{knee_x + d * 14.0 * s:.1f} {knee_y - 18.0 * s:.1f} "
        f"Q{knee_x + d * 22.0 * s:.1f} {knee_y + 12.0 * s:.1f} {knee_x - d * 4.0 * s:.1f} {knee_y + 28.0 * s:.1f}"
    )

    # Tiger stripes if Shiva's vyaghracharma
    stripes = ""
    if lower_kind == "tiger":
        for k in range(4):
            tx = hip_x - d * (24.0 - k * 34.0) * s
            ty = hip_y - (10.0 - k * 5.0) * s
            stripes += (
                f'<path d="M{tx:.1f} {ty:.1f} Q{tx + d * 8.0 * s:.1f} {ty + 22.0 * s:.1f} '
                f'{tx - d * 6.0 * s:.1f} {ty + 42.0 * s:.1f}" fill="none" stroke="#3a2214" '
                f'stroke-width="{max(1.8, 5.2 * s):.1f}" stroke-linecap="round" opacity="0.82"/>'
            )

    # Exposed calf + ankle + foot resting gently against the mount's flank
    calf_d = (
        f"M{knee_x - d * 18.0 * s:.1f} {knee_y + 10.0 * s:.1f} "
        f"Q{knee_x + d * 14.0 * s:.1f} {knee_y + 20.0 * s:.1f} {shin_x + d * 14.0 * s:.1f} {shin_y:.1f} "
        f"L{shin_x - d * 14.0 * s:.1f} {shin_y + 6.0 * s:.1f} "
        f"Q{knee_x - d * 36.0 * s:.1f} {knee_y + 72.0 * s:.1f} {knee_x - d * 18.0 * s:.1f} {knee_y + 10.0 * s:.1f} Z"
    )
    foot_d = (
        f"M{shin_x - d * 14.0 * s:.1f} {shin_y - 2.0 * s:.1f} "
        f"Q{shin_x + d * 12.0 * s:.1f} {shin_y + 2.0 * s:.1f} {foot_x + d * 24.0 * s:.1f} {foot_y - 4.0 * s:.1f} "
        f"Q{foot_x + d * 30.0 * s:.1f} {foot_y + 14.0 * s:.1f} {foot_x - d * 4.0 * s:.1f} {foot_y + 14.0 * s:.1f} "
        f"Q{shin_x - d * 18.0 * s:.1f} {foot_y + 10.0 * s:.1f} {shin_x - d * 14.0 * s:.1f} {shin_y - 2.0 * s:.1f} Z"
    )
    anklet_d = (
        f"M{shin_x - d * 15.0 * s:.1f} {shin_y - 8.0 * s:.1f} "
        f"Q{shin_x:.1f} {shin_y + 2.0 * s:.1f} {shin_x + d * 15.0 * s:.1f} {shin_y - 6.0 * s:.1f}"
    )

    return (
        f'<g stroke="{INK}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round">'
        # Soft contact shadow onto saddle flank
        f'<ellipse cx="{px + d * 24.0 * s:.1f}" cy="{py + 26.0 * s:.1f}" rx="{96.0 * s:.1f}" ry="{26.0 * s:.1f}" fill="#1a1030" opacity="0.22" stroke="none"/>'
        # Calf & barefoot
        f'<path d="{calf_d}" fill="{skin_base}"/>'
        f'<path d="M{knee_x - d * 2.0 * s:.1f} {knee_y + 24.0 * s:.1f} Q{shin_x + d * 4.0 * s:.1f} {shin_y - 36.0 * s:.1f} {shin_x + d * 4.0 * s:.1f} {shin_y - 10.0 * s:.1f}" fill="none" stroke="{skin_lt}" stroke-width="{max(1.4, 3.6 * s):.1f}" opacity="0.62"/>'
        f'<path d="{foot_d}" fill="{skin_base}"/>'
        f'<path d="{anklet_d}" fill="none" stroke="{GOLD}" stroke-width="{max(2.0, 6.0 * s):.1f}"/>'
        # Draped lap/thigh over saddle
        f'<path d="{lap_d}" fill="{cloth_col}"/>'
        f'<path d="M{hip_x - d * 42.0 * s:.1f} {py + 12.0 * s:.1f} Q{px + d * 20.0 * s:.1f} {py + 28.0 * s:.1f} {knee_x - d * 8.0 * s:.1f} {knee_y + 24.0 * s:.1f}" fill="none" stroke="{cloth_dk}" stroke-width="{max(1.5, 4.2 * s):.1f}" opacity="0.55"/>'
        f"{stripes}"
        f'<path d="{hem_d}" fill="none" stroke="{trim_col}" stroke-width="{max(2.0, 5.8 * s):.1f}"/>'
        f"</g>"
    )


def _resolve_any_rider(rider_fig, uid="mr"):
    """Accept ANY crayon_human.Figure, callable builder, or deity/character name string
    across myth_gods, myth_devi, myth_shakti, myth_deva, myth_cast, and kit_registry."""
    if hasattr(rider_fig, "place") and hasattr(rider_fig, "svg"):
        return rider_fig

    def _try_build(fn):
        for kw in ({"uid": uid, "pose": "seat"}, {"uid": uid}, {}):
            try:
                res = fn(**kw)
                if hasattr(res, "place") and hasattr(res, "svg"):
                    return res
            except TypeError:
                continue
        return None

    if callable(rider_fig):
        built = _try_build(rider_fig)
        if built is not None:
            return built

    rname = str(rider_fig or "").lower().strip().replace(" ", "_").replace("-", "_")
    _RIDER_ALIASES = {
        "ganesh": "ganesha",
        "ganapati": "ganesha",
        "vinayaka": "ganesha",
        "murugan": "kartikeya",
        "skanda": "kartikeya",
        "subramanya": "kartikeya",
        "shanmukha": "kartikeya",
        "ram": "rama",
        "shri_rama": "rama",
        "sri_rama": "rama",
        "maruti": "hanuman",
        "bajrangbali": "hanuman",
        "anjaney": "hanuman",
        "mahadev": "shiva",
        "shankara": "shiva",
        "narayana": "vishnu",
        "hari": "vishnu",
        "govinda": "krishna",
        "madhava": "krishna",
        "devi": "durga",
        "ambika": "durga",
    }
    rname = _RIDER_ALIASES.get(rname, rname)

    _GOD_NAMES = {"shiva", "vishnu", "brahma", "ganesha", "kartikeya", "hanuman", "rama", "krishna", "narada"}
    if rname in _GOD_NAMES:
        try:
            import myth_gods as mg
            fn = getattr(mg, rname, None)
            if callable(fn):
                built = _try_build(fn)
                if built is not None:
                    return built
        except Exception:
            pass

    if rname in ("durga", "chandika") or rname in getattr(sh, "SPECS", {}):
        key = "chandika" if rname == "durga" else rname
        return sh.shakti(key, uid=uid, pose="seat")

    _DEVI_NAMES = {"durga", "chandika", "parvati", "lakshmi", "saraswati", "kali", "sita", "radha", "ganga"}
    if rname in _DEVI_NAMES:
        try:
            import myth_devi as mdv
            fn = getattr(mdv, rname, None)
            if callable(fn):
                built = _try_build(fn)
                if built is not None:
                    return built
        except Exception:
            pass

    try:
        import myth_deva as dv
        if rname in getattr(dv, "SPECS", {}):
            return dv.deva(rname, uid=uid, pose="seat")
    except Exception:
        pass

    _CAST_NAMES = {
        "arjuna", "bhima", "karna", "draupadi", "ravana", "yudhishthira",
        "bali", "vamana", "vishwamitra", "vyasa", "valmiki", "sita", "narada",
    }
    if rname in _CAST_NAMES:
        try:
            import myth_cast as mc
            fn = getattr(mc, rname, None)
            if callable(fn):
                built = _try_build(fn)
                if built is not None:
                    return built
        except Exception:
            pass

    try:
        import kit_registry as kr
        for reg_attr in ("resolve_character", "get_character", "build_character"):
            reg_fn = getattr(kr, reg_attr, None)
            if callable(reg_fn):
                res = reg_fn(rname, uid=uid)
                if hasattr(res, "place") and hasattr(res, "svg"):
                    return res
    except Exception:
        pass

    return ch.Figure(uid, pose="seat")


class MountedVahana(str):
    """String subclass containing valid SVG for a synchronized mounted vahana + rider.
    Drop-in compatible with crayon_human.scene([mounted]) AND direct SVG string embedding."""

    def __new__(cls, svg_str, mount=None, rider=None, metadata=None):
        obj = super().__new__(cls, svg_str)
        obj.mount = mount
        obj.rider = rider
        obj._metadata = dict(metadata or {})
        return obj

    def svg(self):
        return str(self)

    @property
    def seat(self):
        return self.mount.seat if self.mount is not None else (0.0, 0.0)

    def world_seat(self):
        return self.mount.world_seat() if self.mount is not None else (0.0, 0.0)

    @property
    def rider_anchor(self):
        return self._metadata.get("rider_anchor", self.world_seat())

    @property
    def metadata(self):
        return dict(self._metadata)

    def standalone_svg(self, w=1280, h=720, bg=""):
        return ch.scene([self], bg=bg, w=w, h=h)


def mount_with_rider(
    species,
    rider_fig,
    action="walk",
    phase=0.0,
    x=640.0,
    y=480.0,
    scale=None,
    flip=False,
    *,
    rider_scale=None,
    rider_offset=(0.0, 0.0),
    stiffness=1.65,
    damping=0.42,
    bob_gain=1.0,
    lean_boost=0.0,
    rider_trail=False,
    dust=True,
    wind=True,
    shadow=True,
    standalone=False,
    w=1280,
    h=720,
    bg="",
    view="side",
    **mount_kwargs,
):
    """Seamlessly mount ANY crayon_human.Figure (or deity) onto a moving vahana with
    spring-damped saddle bob, calibrated back/saddle anchor, and clean multi-layer compositing.

    Supports: 'nandi', 'simha', 'airavata', 'garuda', 'mayura' ('peacock'), 'ratha',
    plus 'hamsa', 'mahisha', 'pushpaka', and all other animal_motion species.

    Returns MountedVahana (valid SVG string subclass with .svg(), .mount, .rider, .metadata,
    .world_seat(), .standalone_svg()).
    """
    x = _safe_num(x, 640.0)
    y = _safe_num(y, 480.0)
    bob_gain = _safe_num(bob_gain, 1.0)
    lean_boost = _safe_num(lean_boost, 0.0)
    if isinstance(rider_offset, (tuple, list)) and len(rider_offset) >= 2:
        _off_x = _safe_num(rider_offset[0], 0.0)
        _off_y = _safe_num(rider_offset[1], 0.0)
    else:
        _off_x, _off_y = 0.0, 0.0
    _sp_norm = str(species or "").strip().lower()
    _sp_alias = _MOUNT_SPECIES_ALIASES.get(_sp_norm, _sp_norm)
    _ov_pitch_arg = mount_kwargs.pop("camera_pitch_deg", None)
    _ov_alt_arg = mount_kwargs.pop("altitude_px", None)
    _ov_bank_arg = mount_kwargs.pop("bank_deg", None)
    _is_ov_mwr = _is_unified_overhead(view, _ov_pitch_arg)
    if _sp_norm == "lion_leap":
        species = "simha"
    elif _sp_alias == "mushika" and not _is_ov_mwr:
        import vahana_combat as _vc
        _p = _safe_phase(phase, 0.0)
        _m_spec = MOUNT_ANCHOR_SPECS.get("mushika", {})
        _min_dim_m = min(float(_safe_scale(w, 1280.0)), float(_safe_scale(h, 720.0)))
        _rs_default = 0.34 * (_min_dim_m / 720.0)
        if rider_scale is not None:
            _rs = _safe_scale(rider_scale, _rs_default)
            _ms = _safe_scale(scale, compute_mount_scale("mushika", _rs) * 1.48) if scale is not None else _safe_scale(compute_mount_scale("mushika", _rs) * 1.48, 0.48)
        elif scale is not None:
            _ms = _safe_scale(scale, 0.50)
            _rs = _safe_scale(_ms * 0.66, _rs_default)
        else:
            _rs = _safe_scale(_rs_default, 0.34)
            _ms = _safe_scale(compute_mount_scale("mushika", _rs) * 1.48, 0.48)
        _v_norm = _norm_view(view)
        _fc = -1 if flip else 1
        # Anchor Mushika cleanly so paws/ground shadow sit at ground y (no bottom clipping)
        # and dorsal saddle (-82 in Mushika local coords) sits right beneath the seated rider's feet
        _m_y = y - 180.0 * _ms
        _m_svg = _vc.vahana_attack_svg("mushika", "dart_bite", phase=_p, x=x, y=_m_y, scale=_ms, view=_v_norm, facing=_fc)
        _m_pitch = -2.5 + 4.0 * math.sin(2.0 * math.pi * _p)
        _sync = _rider_sync_kinematics(
            _p,
            species="mushika",
            mode=action,
            mount_pitch=_m_pitch,
            mount_speed=1.05,
            mount_scale=_ms,
            base_lean=float(_m_spec.get("base_lean", 3.0)),
            pitch_couple=float(_m_spec.get("pitch_couple", 0.25)),
            lean_boost=lean_boost,
            dir_sign=float(_fc),
            view=_v_norm,
            bob_gain=float(_m_spec.get("bob_gain", 0.75)) * bob_gain,
        )
        _seat_dx = float(_m_spec.get("seat_dx", -8.0))
        _seat_dy = float(_m_spec.get("seat_dy", -6.0))
        _hip_seat = float(_m_spec.get("hip_y_seat", 1385.0))
        _seat_wx = x if _v_norm == "front" else (x + float(_fc) * (-10.0 * _ms))
        _seat_wy = _m_y - (92.0 if _v_norm == "front" else 82.0) * _ms
        _r_px = _seat_wx + (_off_x if _v_norm == "front" else float(_fc) * (_seat_dx + _off_x)) * _ms
        _r_py = _seat_wy + (_seat_dy + _off_y) * _ms + _sync["bounce_dy"]
        _fig_py = _r_py - (_hip_seat - 745.0) * _rs
        _rider_obj = None
        if isinstance(rider_fig, str):
            if rider_fig.lstrip().startswith("<"):
                _raw_r = rider_fig
                _rider_obj = rider_fig
            else:
                _fig_m = _resolve_any_rider(rider_fig, uid=_nid("mr"))
                _fig_m.place(_r_px, _fig_py, scale=_rs, flip=bool(flip))
                _raw_r = _fig_m.svg()
                _rider_obj = _fig_m
        elif hasattr(rider_fig, "place") and hasattr(rider_fig, "svg"):
            _orig_m = (
                getattr(rider_fig, "px", 0.0),
                getattr(rider_fig, "py", 0.0),
                getattr(rider_fig, "ps", 1.0),
                getattr(rider_fig, "pf", False),
            )
            rider_fig.place(_r_px, _fig_py, scale=_rs, flip=bool(flip))
            _raw_r = rider_fig.svg()
            rider_fig.place(*_orig_m)
            _rider_obj = rider_fig
        else:
            _raw_r = str(rider_fig or "")
            _rider_obj = rider_fig
        _seat_sh = (
            f'<ellipse cx="{_r_px:.1f}" cy="{_r_py + 8.0 * _ms:.1f}" rx="{58.0 * _ms:.1f}" ry="{14.0 * _ms:.1f}" '
            f'fill="#1a1030" opacity="0.22" stroke="none"/>'
        )
        _tp = [f"translate({_r_px:.1f} {_r_py:.1f})"]
        if abs(_sync["rider_lean"]) >= 0.05:
            _tp.append(f'rotate({_sync["rider_lean"]:.2f})')
        if abs(_sync["rsx"] - 1.0) >= 1e-3 or abs(_sync["rsy"] - 1.0) >= 1e-3:
            _tp.append(f'scale({_sync["rsx"]:.4f} {_sync["rsy"]:.4f})')
        _tp.append(f"translate({-_r_px:.1f} {-_r_py:.1f})")
        _r_svg = f'<g transform="{" ".join(_tp)}">{_seat_sh}{_raw_r}</g>'
        _dust_svg = _stride_contact_dust_puffs(_p, x=x, y=y + 4.0 * _ms, scale=_ms * 0.72, dir_sign=float(_fc), speed=1.05, view=_v_norm) if dust else ""
        _mt_m = AnimatedMount(
            "mushika",
            _m_svg,
            (_seat_wx - x, _seat_wy - _m_y),
            fx_front=_dust_svg,
            phase=_p,
            mode=str(action),
            pitch=_m_pitch,
            bob=_sync["bounce_dy"],
            speed=1.05,
        )
        _mt_m.px, _mt_m.py, _mt_m.ps, _mt_m.pf = x, _m_y, 1.0, False
        _mt_m.view = _v_norm
        _composed_m = f'<g class="mounted-vahana" data-species="mushika" data-action="{action}">{_m_svg}{_r_svg}{_dust_svg}</g>'
        _meta_m = dict(
            species="mushika",
            action=str(action),
            phase=_p,
            mount=_mt_m,
            rider=_rider_obj,
            seat_world=(_seat_wx, _seat_wy),
            rider_anchor=(_r_px, _r_py),
            mount_scale=_ms,
            rider_scale=_rs,
            canonical_mount_scale=compute_mount_scale("mushika", _rs),
            saddle_bob_dy=_sync["bounce_dy"],
            rider_bounce_dy=_sync["bounce_dy"],
            rider_lag=_sync["rider_lag"],
            rider_lean=_sync["rider_lean"],
            squash=(_sync["rsx"], _sync["rsy"]),
            view=_v_norm,
            layer_mode="saddle",
            mount_svg=_m_svg,
            rider_svg=_r_svg,
            dust_svg=_dust_svg,
        )
        if standalone:
            _svg_out = ch.scene([MountedVahana(_composed_m, mount=_mt_m, rider=_rider_obj, metadata=_meta_m)], bg=bg, w=w, h=h)
            return MountedVahana(_svg_out, mount=_mt_m, rider=_rider_obj, metadata=_meta_m)
        return MountedVahana(_composed_m, mount=_mt_m, rider=_rider_obj, metadata=_meta_m)
    sp_raw = str(species).lower().strip()
    sp = _MOUNT_SPECIES_ALIASES.get(sp_raw, sp_raw)
    act = str(action).lower().strip()
    p = _safe_phase(phase, 0.0)
    eff_ratio = _effective_mount_ratio(sp)
    if scale is None and rider_scale is not None:
        r_scale_auto = _safe_scale(rider_scale, 0.38)
        sc = _safe_scale(compute_mount_scale(sp, r_scale_auto) * _mount_coord_norm(sp), 0.38)
    elif scale is None:
        r_scale_auto = 0.38
        sc = _safe_scale(compute_mount_scale(sp, r_scale_auto) * _mount_coord_norm(sp), 0.38)
    else:
        sc = _safe_scale(scale, compute_mount_scale(sp, 0.38) * _mount_coord_norm(sp))
        r_scale_auto = _safe_scale(rider_scale, sc / eff_ratio) if rider_scale is not None else _safe_scale(sc / eff_ratio, 0.38)
    dir_sign = -1.0 if flip else 1.0

    spec = MOUNT_ANCHOR_SPECS.get(
        sp,
        dict(
            seat_dx=0.0,
            seat_dy=0.0,
            rider_ratio=0.50,
            hip_y_seat=1385.0,
            hip_y_stand=1345.0,
            layer_mode="saddle",
            pitch_couple=0.28,
            bob_freq=2.0,
            bob_gain=0.80,
            base_lean=3.5,
            default_action="walk",
            saddle_pad=False,
        ),
    )

    # Build the animated mount (dispatching seamlessly to unified overhead, vahana_motion, or animal_motion)
    if _is_ov_mwr:
        _min_ov_dim = min(float(_safe_scale(w, 1280.0)), float(_safe_scale(h, 720.0)))
        if scale is None:
            _wing_cap = 0.76 if sp in BIRD_SPECIES else 0.90
            sc = min(sc, _safe_scale((_min_ov_dim / 1080.0) * _wing_cap, 0.50))
        mt_raw = _build_unified_overhead_mount(
            sp,
            phase=p,
            mode=act,
            view=view,
            camera_pitch_deg=_ov_pitch_arg,
            altitude_px=_ov_alt_arg,
            bank_deg=_ov_bank_arg,
            wind=wind,
            dust=dust,
            shadow=shadow,
            saddle=mount_kwargs.get("saddle", True),
        )
        # Center overhead visual mount/rider around h * 0.52 so upper wing & crown never clip y < 0
        _seat_ly = float(mt_raw.seat[1]) if mt_raw.seat is not None else -220.0
        _y_ov_target = float(_safe_scale(h, 720.0)) * 0.52 - _seat_ly * sc
        _y_ov_use = _y_ov_target if abs(y - 480.0) < 1e-3 else max(y, _y_ov_target)
        mt = mt_raw.place(x, _y_ov_use, sc, flip=flip)
    elif sp in BIRD_SPECIES:
        bird_mode = "wingbeat" if act in ("walk", "fly", "trot", "gallop", "march") else act
        mt = animate_bird(
            sp,
            phase=p,
            mode=bird_mode,
            x=x,
            y=y,
            scale=sc,
            flip=flip,
            wind=wind,
            shadow=shadow,
            view=view,
            **{k: v for k, v in mount_kwargs.items() if k in ("altitude", "saddle")},
        )
    elif sp in QUADRUPED_SPECIES and act in GAIT_SPECS:
        mt = animate_quadruped(
            sp,
            phase=p,
            gait=act,
            x=x,
            y=y,
            scale=sc,
            flip=flip,
            dust=dust,
            shadow=shadow,
            view=view,
            **{k: v for k, v in mount_kwargs.items() if k in ("col", "mane")},
        )
    elif sp in AQUATIC_SPECIES and act in AQUATIC_SPECS:
        mt = animate_aquatic(
            sp,
            phase=p,
            mode=act,
            x=x,
            y=y,
            scale=sc,
            flip=flip,
            ripples=True,
            shadow=False,
            view=view,
        )
    else:
        import animal_motion as am
        mt = am.animate_animal_obj(
            sp,
            action=act,
            phase=p,
            x=x,
            y=y,
            scale=sc,
            flip=flip,
            dust=dust,
            wind=wind,
            shadow=shadow,
            **mount_kwargs,
        )

    # Resolve rider Figure without mutating caller's permanent placement
    fig = _resolve_any_rider(rider_fig, uid=_nid("mr"))
    orig_place = (
        getattr(fig, "px", 0.0),
        getattr(fig, "py", 0.0),
        getattr(fig, "ps", 1.0),
        getattr(fig, "pf", False),
    )

    if _is_ov_mwr and rider_scale is None:
        _ov_ratio = 0.25 if sp in ("airavata", "mushika") else 0.29
        r_scale = _safe_scale(sc * _ov_ratio, 0.16)
    else:
        r_scale = _safe_scale(rider_scale, r_scale_auto) if rider_scale is not None else _safe_scale(r_scale_auto, 0.38)

    v = _norm_view(view)
    # Layer stride-contact warm-crayon dust puffs (phase ~ 0.25, 0.75) on ground mounts
    # and warm-crayon aerodynamic wind streaks on airborne mounts (garuda, hamsa, mayura)
    if dust and sp not in _NO_GROUND_DUST_SPECIES and v not in AERIAL_VIEWS:
        mt.fx_front = (mt.fx_front or "") + _stride_contact_dust_puffs(
            p, x=0.0, y=4.0, scale=0.92, dir_sign=1.0, speed=mt.speed, view=v
        )
    if wind and sp in AIRBORNE_MOUNTS and v not in AERIAL_VIEWS:
        mt.fx_back = (mt.fx_back or "") + _airborne_wind_streaks(
            p, x=0.0, y=-295.0 + mt.bob * 0.35, scale=1.0, dir_sign=1.0, intensity=min(1.4, max(0.75, mt.speed)), view=v, species=sp
        )

    # Spring-damped saddle bob blended with phase-lagged rider kinematics (rider_lag = phase - 0.08)
    freq_mult = 1.0 if (mt.speed >= 1.15 or sp in BIRD_SPECIES) else spec["bob_freq"]
    spring_bob_dy, spring_vel, phase_lag_rad, _s_rsx, _s_rsy = _spring_damped_saddle_bob(
        p,
        mount_bob=mt.bob,
        bounce_vel=mt.bounce_vel,
        speed=mt.speed,
        freq_mult=freq_mult,
        stiffness=stiffness,
        damping=damping,
        gain=spec["bob_gain"] * float(bob_gain),
        scale=sc,
    )
    sync = _rider_sync_kinematics(
        p,
        species=sp,
        mode=act,
        mount_pitch=mt.pitch,
        mount_speed=mt.speed,
        mount_bob=mt.bob,
        bounce_vel=mt.bounce_vel,
        mount_scale=sc,
        base_lean=spec["base_lean"] * min(1.35, 0.55 + 0.55 * mt.speed),
        pitch_couple=max(0.40, spec["pitch_couple"]),
        lean_boost=lean_boost,
        dir_sign=dir_sign,
        view=v,
        bob_gain=spec["bob_gain"] * float(bob_gain),
        mount_bank=getattr(mt, "bank_roll", 0.0),
    )
    rider_lag = sync["rider_lag"]
    saddle_bob_dy = max(-3.2 * sc, min(3.6 * sc, 0.25 * spring_bob_dy + 0.75 * sync["contact_dy"]))
    rsx = 0.5 * (_s_rsx + sync["rsx"])
    rsy = 0.5 * (_s_rsy + sync["rsy"])

    # Calibrated world saddle anchor + spring-damped phase-lagged bob + view dynamics
    seat_wx, seat_wy = mt.world_seat()
    off_x, off_y = _off_x, _off_y
    if v == "front":
        px = seat_wx + off_x * sc
        py = seat_wy + (14.0 + off_y) * sc + saddle_bob_dy * 0.82
    else:
        dx_f = 0.72 if v == "bird_eye" else (0.84 if v in ("three_quarter", "aerial_34", "high_bank_soar") else 1.0)
        px = seat_wx + dir_sign * (spec["seat_dx"] * dx_f + off_x) * sc
        py = seat_wy + (spec["seat_dy"] + off_y) * sc + saddle_bob_dy

    # Reactive phase-lagged torso lean coupled to mount pitch, gait speed, and view
    rider_lean = sync["rider_lean"]

    # Align Figure's local hip/seat/foot anchor precisely to (px, py)
    fig_pose = str(getattr(fig, "pose", "seat") or "seat").lower()
    layer_mode = spec["layer_mode"]
    is_stand_on_saddle = (fig_pose != "seat") and (layer_mode != "chariot")

    if layer_mode == "chariot":
        anchor_local_y = spec["hip_y_seat"] if fig_pose == "seat" else spec["hip_y_stand"]
    else:
        anchor_local_y = spec["hip_y_seat"] if fig_pose == "seat" else spec["hip_y_stand"]

    fig_py = py - (anchor_local_y - 745.0) * r_scale
    fig.place(px, fig_py, r_scale, flip=flip)
    fig_svg = fig.svg()
    # Restore caller's Figure placement non-destructively
    fig.place(*orig_place)

    # For standing Figures mounted on a saddle vahana, cleanly clip awkward dangling standing
    # shins below the saddle contour and render a matched astride riding leg/drape!
    astride_svg = ""
    if is_stand_on_saddle:
        clip_id = _nid("mclip")
        clip_y = py + 24.0 * r_scale
        clip_w = 1400.0 * r_scale
        clip_h = 1400.0 * r_scale
        fig_svg = (
            f'<defs><clipPath id="{clip_id}">'
            f'<rect x="{px - clip_w * 0.5:.1f}" y="{clip_y - clip_h:.1f}" '
            f'width="{clip_w:.1f}" height="{clip_h:.1f}"/>'
            f"</clipPath></defs>"
            f'<g clip-path="url(#{clip_id})">{fig_svg}</g>'
        )
        astride_svg = _astride_saddle_drape_svg(fig, px, py, r_scale, dir_sign=dir_sign)

    # Optional subtle saddle pad (for Garuda/Mayura) or royal howdah bolster (for Airavata)
    seat_under_svg = ""
    if layer_mode == "howdah":
        seat_under_svg = _howdah_bolster_svg(px, py, sc, dir_sign=dir_sign)
    elif spec.get("saddle_pad", False):
        seat_under_svg = _garuda_saddle_pad_svg(px, py, sc)
    elif layer_mode == "saddle" and not is_stand_on_saddle:
        # Subtle grounding contact shadow under seated Figure's lap
        seat_under_svg = (
            f'<ellipse cx="{px:.1f}" cy="{py + 10.0 * sc:.1f}" rx="{68.0 * sc:.1f}" ry="{18.0 * sc:.1f}" '
            f'fill="#1a1030" opacity="0.22" stroke="none"/>'
        )

    # Coupled wind-blown silk & hair trail ribbons when moving briskly
    trail_svg = ""
    if rider_trail and mt.speed >= 0.55:
        sari_col = getattr(fig, "lc", None) or "#c82e2a"
        if str(getattr(fig, "lower", "")).lower() == "tiger":
            sari_col = "#c82e2a"
        hair_col = getattr(fig, "hc", None) or "#2b2220"
        trail_svg = _rider_trail_ribbons(
            px,
            py,
            r_scale,
            p,
            mt.speed,
            dir_sign=dir_sign,
            sari_col=sari_col,
            hair_col=hair_col,
        )

    # Apply overhead pitch foreshortening & altitude-shadow lock when in unified 40-60 deg overhead mode
    _ov_pitch_meta = None
    _ov_shadow_meta = None
    if _is_ov_mwr:
        _ov_pitch_meta = getattr(mt, "camera_pitch_deg", bpc.pitch_for_view(view=view, camera_pitch_deg=_ov_pitch_arg, default=50.0))
        _cos_p, _sin_p = bpc.foreshorten_factors(_ov_pitch_meta)
        rsy = rsy * max(0.62, 0.44 + 0.56 * _cos_p)
        _ov_shadow_meta = bpc.project_altitude_shadow(
            px, py, altitude_px=getattr(mt, "altitude_px", 0.0), pitch_deg=_ov_pitch_meta, radius_x=58.0 * sc
        )
        seat_under_svg = (
            f'<ellipse cx="{px:.1f}" cy="{py + 4.0 * sc:.1f}" rx="{54.0 * sc:.1f}" ry="{max(8.0, 26.0 * _sin_p * sc):.1f}" '
            f'fill="{bpc.BIRDSEYE_PALETTE["shadow_plum"]}" opacity="0.26" stroke="none"/>'
        )

    # Assemble pivot-wrapped rider with heroic lean & spring squash-stretch
    t_parts = [f"translate({px:.1f} {py:.1f})"]
    if abs(rider_lean) >= 0.05:
        t_parts.append(f"rotate({rider_lean:.2f})")
    if abs(rsx - 1.0) >= 1e-3 or abs(rsy - 1.0) >= 1e-3:
        t_parts.append(f"scale({rsx:.4f} {rsy:.4f})")
    t_parts.append(f"translate({-px:.1f} {-py:.1f})")
    rider_layer = f'<g transform="{" ".join(t_parts)}">{seat_under_svg}{trail_svg}{fig_svg}{astride_svg}</g>'

    # Clean 3-layer sandwich: mount_back -> rider -> mount_front (chariot wall/wheel + hoof dust/waves)
    composed = f'<g class="mounted-vahana" data-species="{sp}" data-action="{act}">{mt.svg_back_layer()}{rider_layer}{mt.svg_front_layer()}</g>'

    meta = dict(
        camera_pitch_deg=_ov_pitch_meta,
        altitude_shadow=_ov_shadow_meta if _ov_shadow_meta is not None else getattr(mt, "altitude_shadow", None),
        overhead_archetype=getattr(mt, "overhead_archetype", None),
        species=sp,
        action=act,
        phase=p,
        mount=mt,
        rider=fig,
        seat_world=(seat_wx, seat_wy),
        rider_anchor=(px, py),
        mount_scale=sc,
        rider_scale=r_scale,
        canonical_mount_scale=compute_mount_scale(sp, r_scale),
        saddle_bob_dy=saddle_bob_dy,
        rider_lag=rider_lag,
        view=v,
        spring_vel=spring_vel,
        phase_lag_rad=phase_lag_rad,
        rider_lean=rider_lean,
        squash=(rsx, rsy),
        layer_mode=layer_mode,
        astride_adapted=is_stand_on_saddle,
    )
    if standalone:
        svg_out = ch.scene([MountedVahana(composed, mount=mt, rider=fig, metadata=meta)], bg=bg, w=w, h=h)
        return MountedVahana(svg_out, mount=mt, rider=fig, metadata=meta)
    return MountedVahana(composed, mount=mt, rider=fig, metadata=meta)


mount_rider = mount_with_rider


# ---------------------------------------------------------------------------
# v12 Multi-View Normalization, Secondary FX (Vortices & Front Dust)
# ---------------------------------------------------------------------------
OVERHEAD_UNIFIED_VIEWS = ("high_angle_40", "elevated_50", "birdseye_60", "overhead_90")
AERIAL_VIEWS = ("aerial_34", "bird_eye", "high_bank_soar", "high_angle_40", "elevated_50", "birdseye_60", "overhead_90")
VIEWS = ("side", "three_quarter", "front", "aerial_34", "bird_eye", "high_bank_soar", "high_angle_40", "elevated_50", "birdseye_60", "overhead_90")

COMBAT_ATTACKS = {
    "pounce_maul": dict(
        species="simha",
        rider="chandika",
        mount_mode="pounce_maul",
        base_lean=9.0,
        peak_lean=8.0,
        front_pose="forward_lunge_strike",
        fx_col="#f2c14e",
        fx_accent="#d94a28",
        fx_dx=285.0,
        fx_dy=-155.0,
    ),
    "tusk_charge": dict(
        species="airavata",
        rider="indra",
        mount_mode="tusk_charge",
        base_lean=7.0,
        peak_lean=6.5,
        front_pose="forward_lunge_strike",
        fx_col="#f6d878",
        fx_accent="#e88a30",
        fx_dx=255.0,
        fx_dy=-215.0,
    ),
    "dive_strike": dict(
        species="garuda",
        rider="vishnu",
        mount_mode="dive_strike",
        base_lean=9.5,
        peak_lean=7.5,
        front_pose="overhead_cleave_ready",
        fx_col="#f4c84a",
        fx_accent="#e4682a",
        fx_dx=260.0,
        fx_dy=-235.0,
    ),
    "horn_charge": dict(
        species="nandi",
        rider="shiva",
        mount_mode="horn_charge",
        base_lean=8.0,
        peak_lean=7.5,
        front_pose="forward_lunge_strike",
        fx_col="#f2e6c8",
        fx_accent="#d9a042",
        fx_dx=265.0,
        fx_dy=-190.0,
    ),
    "aerial_lance": dict(
        species="peacock",
        rider="kartikeya",
        mount_mode="aerial_lance",
        base_lean=9.0,
        peak_lean=7.5,
        front_pose="forward_lunge_strike",
        fx_col="#f2c44c",
        fx_accent="#d94a28",
        fx_dx=265.0,
        fx_dy=-195.0,
    ),
    "lion_roar": dict(
        species="simha",
        rider="chandika",
        mount_mode="lion_roar",
        base_lean=6.0,
        peak_lean=5.5,
        front_pose="forward_lunge_strike",
        fx_col="#f4cc54",
        fx_accent="#e07424",
        fx_dx=260.0,
        fx_dy=-180.0,
    ),
    "elephant_trumpet": dict(
        species="airavata",
        rider="indra",
        mount_mode="elephant_trumpet",
        base_lean=4.5,
        peak_lean=4.0,
        front_pose="overhead_cleave_ready",
        fx_col="#f6d878",
        fx_accent="#d87a14",
        fx_dx=245.0,
        fx_dy=-255.0,
    ),
    "parade_gallop": dict(
        species="ashva",
        rider="surya",
        mount_mode="parade_gallop",
        base_lean=6.5,
        peak_lean=4.5,
        front_pose="forward_lunge_strike",
        fx_col="#f4d47c",
        fx_accent="#d88224",
        fx_dx=240.0,
        fx_dy=-180.0,
    ),
    "hover": dict(
        species="garuda",
        rider="vishnu",
        mount_mode="hover",
        base_lean=4.5,
        peak_lean=3.0,
        front_pose="overhead_cleave_ready",
        fx_col="#f6d878",
        fx_accent="#e0942c",
        fx_dx=220.0,
        fx_dy=-210.0,
    ),
    "hover_glide": dict(
        species="garuda",
        rider="vishnu",
        mount_mode="hover_glide",
        base_lean=4.0,
        peak_lean=2.5,
        front_pose="overhead_cleave_ready",
        fx_col="#f6d878",
        fx_accent="#e0942c",
        fx_dx=220.0,
        fx_dy=-210.0,
    ),
}

_ATTACK_ALIASES = {
    "maul": "pounce_maul",
    "pounce": "pounce_maul",
    "leap": "pounce_maul",
    "roar": "lion_roar",
    "roar_shockwave": "lion_roar",
    "trumpet": "elephant_trumpet",
    "trumpet_salute": "elephant_trumpet",
    "trumpet_charge": "tusk_charge",
    "dive": "dive_strike",
    "stoop": "dive_strike",
    "gore": "horn_charge",
    "ram": "horn_charge",
    "swoop": "aerial_lance",
    "lance": "aerial_lance",
    "hover_fly": "hover_glide",
    "glide_hover": "hover_glide",
}


def _norm_view(view):
    if not view:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    if vn in ("front", "head_on", "frontal"):
        return "front"
    if vn in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if vn in ("high_angle_40", "high_angle", "birdseye_40", "bird_eye_40"):
        return "high_angle_40"
    if vn in ("elevated_50", "birdseye_50", "bird_eye_50"):
        return "elevated_50"
    if vn in ("birdseye_60", "bird_eye_60", "birds_eye_60"):
        return "birdseye_60"
    if vn in ("overhead_90", "nadir", "nadir_90"):
        return "overhead_90"
    if vn in ("aerial_34", "aerial_3_4", "aerial_three_quarter", "pushpaka_34", "aerial"):
        return "aerial_34"
    if vn in ("bird_eye", "birdseye", "birds_eye", "bird_s_eye", "birdeye", "top_down", "topdown", "top_down_soar", "birdseye_soar", "dorsal", "overhead"):
        return "bird_eye"
    if vn in ("high_bank_soar", "high_bank", "bank_soar", "banked_soar", "aerial_bank"):
        return "high_bank_soar"
    return "side"


def _is_unified_overhead(view="side", camera_pitch_deg=None):
    """Return True when view or camera_pitch_deg selects the unified 40-60 deg overhead Vahana engine."""
    v = _norm_view(view)
    if v in OVERHEAD_UNIFIED_VIEWS:
        return True
    if camera_pitch_deg is not None and bpc.is_birdseye_view(view=view, camera_pitch_deg=camera_pitch_deg):
        return True
    return False


def _rider_base_view(view):
    """Map aerial perspectives to 'three_quarter' for underlying deity/human figure builders."""
    v = _norm_view(view)
    if v in AERIAL_VIEWS:
        return "three_quarter"
    return v


def _wingtip_vortices(phase, kin, y_base=-300.0, intensity=1.0, accent="#d99a3c", bilateral=False):
    """Feathered aerodynamic wingtip vortices curling behind beating or diving wings."""
    if intensity <= 0.05:
        return ""
    elev = float(kin.get("elev", 0.0))
    down = float(kin.get("downstroke", 0.0))
    w = 2.0 * math.pi * (float(phase) % 1.0)
    col_hi = "#fff9ea"
    op_base = min(0.90, (0.48 + 0.38 * down) * intensity)
    out = ['<g fill="none" stroke-linecap="round">']
    if bilateral:
        tip_x = 345.0 + 42.0 * (1.0 - abs(elev) * 0.35)
        tip_y = y_base - 155.0 * elev
        for sg in (-1.0, 1.0):
            tx = sg * tip_x
            ty = tip_y
            c1x = tx + sg * (52.0 + 18.0 * math.sin(w))
            c1y = ty - 34.0 + 20.0 * math.cos(w)
            c2x = tx + sg * 92.0
            c2y = ty + 24.0 + 18.0 * math.sin(w - 0.8)
            r_v = 26.0 + 10.0 * down
            out.append(
                f'<path d="M{tx:.1f} {ty:.1f} Q{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} '
                f'C{c2x + sg * r_v:.1f} {c2y + r_v * 0.7:.1f} {c2x + sg * r_v * 0.2:.1f} {c2y + r_v * 1.4:.1f} '
                f'{c2x - sg * r_v * 0.4:.1f} {c2y + r_v * 0.8:.1f}" '
                f'stroke="{accent}" stroke-width="6.8" opacity="{op_base * 0.65:.3f}"/>'
                f'<path d="M{tx:.1f} {ty:.1f} Q{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} '
                f'C{c2x + sg * r_v:.1f} {c2y + r_v * 0.7:.1f} {c2x + sg * r_v * 0.2:.1f} {c2y + r_v * 1.4:.1f} '
                f'{c2x - sg * r_v * 0.4:.1f} {c2y + r_v * 0.8:.1f}" '
                f'stroke="{col_hi}" stroke-width="3.6" opacity="{op_base:.3f}"/>'
            )
    else:
        tips = [
            (-168.0 - 42.0 * elev, y_base - 210.0 * elev - 48.0, 32.0, 0.0),
            (-215.0 - 28.0 * elev, y_base - 110.0 * elev + 30.0, 26.0, 0.35),
        ]
        for tx, ty, rv, off in tips:
            u = (phase + off) % 1.0
            drift = -u * 120.0
            fade = 0.55 + 0.45 * math.sin(math.pi * u)
            op = min(0.90, op_base * fade)
            x0 = tx + drift
            y0 = ty + 14.0 * math.sin(w - off * 6.0)
            curl_d = (
                f"M{x0 + 160:.1f} {y0 - 8:.1f} Q{x0 + 62:.1f} {y0 - rv * 0.85:.1f} {x0:.1f} {y0:.1f} "
                f"C{x0 - rv * 1.18:.1f} {y0 + rv * 0.48:.1f} {x0 - rv * 0.78:.1f} {y0 - rv * 1.18:.1f} "
                f"{x0 + rv * 0.14:.1f} {y0 - rv * 0.65:.1f}"
            )
            out.append(
                f'<path d="{curl_d}" stroke="{accent}" stroke-width="7.2" opacity="{op * 0.58:.3f}"/>'
                f'<path d="{curl_d}" stroke="{col_hi}" stroke-width="3.8" opacity="{op:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _front_dust_clouds(phase, speed=1.0, scale=1.0, spread_x=175.0, col="#d6b278"):
    """Warm cut-paper crayon paw/hoof dust clouds billowing cleanly outside the hooves in front view.
    Strictly capped at scale <= MAX_DUST_SCALE (0.65) so front legs & hooves stay crisp."""
    phase = _safe_phase(phase, 0.0)
    speed = max(0.2, min(2.0, _safe_num(speed, 1.0)))
    scale = min(MAX_DUST_SCALE, max(0.08, _safe_scale(scale, 0.55)))
    spread_x = max(60.0, _safe_num(spread_x, 175.0))
    dk = mix(col, "#6b441e", 0.52)
    hi = "#fff6de"
    rim = "#7a5228"
    out = []
    for side_idx, sg in enumerate((-1.0, 1.0)):
        u = (phase + side_idx * 0.5) % 1.0
        env = math.sin(math.pi * min(1.0, u * 1.18)) * (1.0 - 0.38 * u)
        if env <= 0.18:
            env = 0.34
        op = min(0.84, 0.80 * env)
        bx = sg * (spread_x * (0.84 + 0.44 * u))
        by = -8.0 - u * (25.0 + 16.0 * speed) * scale
        r0 = (22.0 + 23.0 * u) * scale
        puffs = [
            (bx, by, r0 * 1.16, r0 * 0.72),
            (bx + sg * r0 * 0.88, by - r0 * 0.14, r0 * 0.86, r0 * 0.58),
            (bx - sg * r0 * 0.52, by + r0 * 0.20, r0 * 0.70, r0 * 0.48),
        ]
        g = [f'<g opacity="{op:.3f}">']
        # v82 Track D: Ground-contact hoof/paw shock crescent directly under active strike
        if u < 0.52:
            cr_op = (1.0 - u / 0.52) * 0.72
            g.append(
                f'<path d="M{bx - sg * r0 * 0.55:.1f} 4.0 Q{bx + sg * r0 * 0.35:.1f} {-6.0 - 8.0 * u * scale:.1f} {bx + sg * r0 * 1.15:.1f} 3.0" '
                f'fill="none" stroke="{rim}" stroke-width="{max(2.0, 3.4 * scale):.1f}" stroke-linecap="round" opacity="{cr_op:.2f}"/>'
            )
        for px, py, rx, ry in puffs:
            g.append(
                f'<ellipse cx="{px:.1f}" cy="{py + 3.0:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{dk}" stroke="none" opacity="0.46"/>'
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" stroke="{rim}" stroke-width="2.4"/>'
                f'<ellipse cx="{px - sg * rx * 0.18:.1f}" cy="{py - ry * 0.24:.1f}" rx="{rx * 0.52:.1f}" ry="{ry * 0.40:.1f}" fill="{hi}" stroke="none" opacity="0.78"/>'
            )
        for k in range(3):
            dist = (22.0 + 38.0 * u + k * 13.0) * scale
            sx = bx + sg * dist * 0.72
            sy = -6.0 - (12.0 + k * 10.0 + 18.0 * u) * scale
            g.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{max(1.5, 3.8 * scale):.1f}" fill="{dk}" stroke="none" opacity="{0.76 * env:.2f}"/>')
        g.append(
            f'<path d="M{bx:.1f} {by + 2:.1f} Q{bx + sg * r0 * 0.88:.1f} {by - r0 * 0.82:.1f} '
            f'{bx + sg * r0 * 1.32:.1f} {by - r0 * 0.22:.1f}" fill="none" stroke="{hi}" '
            f'stroke-width="{max(2.0, 3.2 * scale):.1f}" stroke-linecap="round" opacity="{0.70 * env:.2f}"/>'
        )
        g.append("</g>")
        out.append("".join(g))
    return "".join(out)


# ---------------------------------------------------------------------------
# True Front-View Quadruped Builders (Charging / Galloping Toward Camera!)
# ---------------------------------------------------------------------------
def _front_lion_paw(cx, cy, sc, col, raised=0.0):
    """Sculpted front-view feline paw thrusting toward the camera with 4 toe beans & gleaming ivory claws."""
    dk = mix(col, "#3a1e0e", 0.42)
    hi = mix(col, "#fff5d8", 0.52)
    pad_c = mix(col, "#5c2a1e", 0.48)
    s = float(sc)
    base_d = blob([
        (cx - 50 * s, cy - 26 * s),
        (cx - 56 * s, cy + 8 * s),
        (cx - 32 * s, cy + 28 * s),
        (cx + 32 * s, cy + 28 * s),
        (cx + 56 * s, cy + 8 * s),
        (cx + 50 * s, cy - 26 * s),
        (cx, cy - 34 * s),
    ])
    toes_svg = ""
    for i, tx_off in enumerate((-34, -12, 12, 34)):
        tx = cx + tx_off * s
        ty = cy + (10 + (4 if i in (1, 2) else 0)) * s
        toes_svg += (
            f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{13.5 * s:.1f}" ry="{16.5 * s:.1f}" fill="{col}" stroke="{INK}" stroke-width="{max(3.0, 5.0 * s):.1f}"/>'
            f'<ellipse cx="{tx - 2 * s:.1f}" cy="{ty - 5 * s:.1f}" rx="{6.5 * s:.1f}" ry="{5.0 * s:.1f}" fill="{hi}" stroke="none" opacity=".72"/>'
        )
        cl_len = (16.0 + 11.0 * raised) * s
        toes_svg += (
            f'<path d="M{tx - 4.5 * s:.1f} {ty + 10 * s:.1f} Q{tx:.1f} {ty + 10 * s + cl_len:.1f} '
            f'{tx + 4.5 * s:.1f} {ty + 10 * s:.1f} Z" fill="#fff7e2" stroke="{INK}" stroke-width="{max(2.2, 3.4 * s):.1f}"/>'
        )
    pad_svg = ""
    if raised > 0.25:
        pad_svg = f'<ellipse cx="{cx:.1f}" cy="{cy - 4 * s:.1f}" rx="{24 * s:.1f}" ry="{14 * s:.1f}" fill="{pad_c}" opacity="{min(0.75, raised * 0.72):.2f}" stroke="none"/>'
    return (
        f'<path d="{base_d}" fill="{col}" stroke="{INK}" stroke-width="{max(4.5, 7.0 * s):.1f}"/>'
        f'<path d="M{cx - 38 * s:.1f} {cy - 18 * s:.1f} Q{cx:.1f} {cy - 26 * s:.1f} {cx + 38 * s:.1f} {cy - 18 * s:.1f}" '
        f'fill="none" stroke="{dk}" stroke-width="{max(2.5, 4.0 * s):.1f}" opacity=".45"/>'
        f"{pad_svg}{toes_svg}"
    )


def _build_simha_front_frame(phase, gait_name="charge", col="#d9a05a", mane=("#c8742a", "#8e4a1c"), dust=True, shadow=True):
    """True front-view Simha charging/galloping/pouncing straight toward the camera!"""
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["charge"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=False)
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    dk = mix(col, "#1a1030", 0.30)
    lt = mix(col, "#fffaf0", 0.50)
    shc = mix(col, "#2a1208", 0.38)
    m_dark = mix(mane[1], "#1a0a04", 0.32)
    m_sun = mix(mane[0], "#ffe89a", 0.52)
    sp_m = min(1.7, gs["speed"])

    is_pounce = (gait_name == "pounce_maul")
    pk = max(0.0, math.sin(math.pi * p)) if is_pounce else 0.0
    if is_pounce:
        bob = -26.0 - 38.0 * pk
        lift_frac = min(1.0, 0.40 + 0.50 * pk)

    # Alternating left/right charging foreleg stride (dynamic athletic stance, foreshortened toward camera!)
    l_lift = (0.76 + 0.24 * pk) if is_pounce else max(0.0, math.sin(w))
    r_lift = (0.58 + 0.30 * pk) if is_pounce else max(0.0, math.sin(w + math.pi * 0.92))
    l_paw_x = -86.0 - 32.0 * l_lift - (22.0 * pk if is_pounce else 0.0)
    l_paw_y = -18.0 - (132.0 * l_lift if not is_pounce else 168.0 * l_lift)
    r_paw_x = 86.0 + 32.0 * r_lift + (22.0 * pk if is_pounce else 0.0)
    r_paw_y = -18.0 - (132.0 * r_lift if not is_pounce else 142.0 * r_lift)
    l_sc = 1.04 + 0.24 * l_lift
    r_sc = 1.04 + 0.24 * r_lift

    # Foreshortened hind legs tucked naturally behind haunches (higher ground plane y=-58..-98 for depth!)
    hl_lift = max(0.0, math.sin(w + math.pi * 0.45))
    hr_lift = max(0.0, math.sin(w + math.pi * 1.40))
    hl_py = -84.0 - 46.0 * hl_lift
    hr_py = -84.0 - 46.0 * hr_lift
    hl_d = tube([(-124, -276 + bob), (-166, -182 + bob * 0.5 - 24 * hl_lift), (-154, hl_py)], [44, 28, 20])
    hr_d = tube([(124, -276 + bob), (166, -182 + bob * 0.5 - 24 * hr_lift), (154, hr_py)], [44, 28, 20])
    hind_svg, _ = U([hl_d, hr_d], dk, (-220, -340, 220, 0), shade=0.26, light=0.12)
    hind_paws = (
        _front_lion_paw(-154, hl_py + 10, 0.64, dk, raised=hl_lift * 0.45)
        + _front_lion_paw(154, hr_py + 10, 0.64, dk, raised=hr_lift * 0.45)
    )

    # Arching S-whip tail rising behind haunch
    tw = 42.0 * math.sin(w - 0.8) * sp_m
    tx_tip = -168.0 + tw * 0.65
    ty_tip = -492.0 + bob - 18.0 * math.cos(w)
    tail_d = f"M-96 {-310 + bob:.0f} C-208 {-348 + bob:.0f} {-236 + tw * 0.4:.0f} {-434 + bob:.0f} {tx_tip:.0f} {ty_tip:.0f}"
    tail_svg = (
        f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
        f'<path d="{tail_d}" fill="none" stroke="{col}" stroke-width="20" stroke-linecap="round"/>'
        f'<g transform="translate({tx_tip:.0f} {ty_tip:.0f}) rotate({-12 + tw * 0.45:.1f})">'
        + part("M0 8 Q-36 -32 -4 -86 Q34 -42 20 6 Z", mane[1], (-40, -90, 36, 12))
        + f'<path d="M-2 -12 Q-14 -46 2 -72" fill="none" stroke="{mane[0]}" stroke-width="3.8" opacity=".8"/>'
        + "</g>"
    )

    # Foreshortened muscular barrel hindquarters & athletic chest
    body_roll = 3.2 * math.sin(w)
    TORSO = blob([
        (-156, -284), (-146, -376), (-84, -424), (0, -432), (84, -424), (146, -376), (156, -284),
        (134, -188), (74, -152), (0, -144), (-74, -152), (-134, -188),
    ])
    # Foreleg tubes angled athletically from muscular shoulders toward camera
    fl_pts = [(-92, -242), (-106 - 18 * l_lift, -138 - 54 * l_lift), (l_paw_x, l_paw_y - 16)]
    fr_pts = [(92, -242), (106 + 18 * r_lift, -138 - 54 * r_lift), (r_paw_x, r_paw_y - 16)]
    fl_d = tube(fl_pts, [48, 36 * l_sc, 27 * l_sc])
    fr_d = tube(fr_pts, [48, 36 * r_sc, 27 * r_sc])

    body_u, bcid = U([TORSO, fl_d, fr_d], col, (-240, -450, 240, 20), shade=0.22, light=0.38)
    chest_det = cl(
        bcid,
        f'<path d="M-96 -214 Q0 -148 96 -214 L106 -140 H-106 Z" fill="#f7e6be" opacity=".46" stroke="none"/>'
        f'<path d="M-72 -254 Q0 -206 72 -254" fill="none" stroke="{shc}" stroke-width="5.2" opacity=".48"/>'
        f'<path d="M-118 -354 Q0 -416 118 -354" fill="none" stroke="{lt}" stroke-width="10" opacity=".55" stroke-linecap="round"/>',
    )

    sad_front = (
        f'<path d="M-136 -372 Q0 -422 136 -372 L148 -304 Q0 -282 -148 -304 Z" fill="#b22e2e" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M-124 -368 Q0 -412 124 -368" fill="none" stroke="{GOLD}" stroke-width="11" stroke-linecap="round"/>'
        f'<path d="M-114 -370 Q0 -408 114 -370" fill="none" stroke="#fff2b8" stroke-width="3.5" opacity=".82"/>'
    )

    # Swinging golden temple bell peeking cleanly below the chest mane ruff!
    bell_sw = 24.0 * math.sin(w - 0.5) * sp_m
    collar = (
        f'<path d="M-84 -218 Q0 -164 84 -218" fill="none" stroke="{INK}" stroke-width="14" opacity=".82"/>'
        f'<path d="M-84 -218 Q0 -164 84 -218" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
        + _swing_bell(0, -158, sc=1.08, swing_deg=bell_sw)
    )

    # Wind-whipped radiating mane ruff + sh.lion_mane + sh.lion_head centered head-on!
    mane_wave = 10.0 * math.sin(w - 0.55) * sp_m
    outer_ruff = "".join(
        f'<path d="M{92 * math.cos(math.radians(a)):.0f} {-344 + 94 * math.sin(math.radians(a)):.0f} '
        f'Q{(176 + 12 * math.sin(i + w)) * math.cos(math.radians(a - 7)):.0f} {-344 + (182 + 10 * math.cos(i + w)) * math.sin(math.radians(a - 7)):.0f} '
        f'{(198 + 14 * math.sin(i * 1.3 + w)) * math.cos(math.radians(a)):.0f} {-344 + (202 + 12 * math.cos(i + w)) * math.sin(math.radians(a)):.0f} '
        f'Q{(168 + 10 * math.sin(i + w)) * math.cos(math.radians(a + 8)):.0f} {-344 + 174 * math.sin(math.radians(a + 8)):.0f} '
        f'{92 * math.cos(math.radians(a + 14)):.0f} {-344 + 94 * math.sin(math.radians(a + 14)):.0f} Z" '
        f'fill="{m_dark if i % 2 == 0 else mane[1]}" stroke="{INK}" stroke-width="5.2"/>'
        for i, a in enumerate(range(0, 360, 20))
    )
    chest_ruff = (
        part("M-112 -268 Q-72 -184 0 -170 Q72 -184 112 -268 Q0 -232 -112 -268 Z", mane[0], (-116, -274, 116, -164), shade=0.26, light=0.38)
        + "".join(
            f'<path d="M{-64 + i * 32} -244 Q{-56 + i * 32 + mane_wave * 0.4:.0f} -206 {-60 + i * 32} -184" fill="none" stroke="{m_sun}" stroke-width="3.6" opacity=".76" stroke-linecap="round"/>'
            for i in range(5)
        )
    )
    head_g = (
        f'<g transform="translate(0 {-6 + 5 * math.sin(w - 0.3):.1f}) rotate({-body_roll * 0.5:.1f} 0 -344)">'
        f'<circle cx="0" cy="-334" r="158" fill="#1a1030" opacity=".20" stroke="none"/>'
        f"{outer_ruff}{chest_ruff}"
        f'<g transform="translate(0 -346) scale(1.06) translate(-540 -720)">{sh.lion_mane(*mane)}{sh.lion_head(col, "#f2dcae")}</g>'
        f"</g>"
    )

    # Subtle radial warm crayon speed lines behind charging Simha!
    speed_bg = ""
    if sp_m >= 1.1:
        speed_bg = '<g fill="none" stroke-linecap="round" opacity="0.58">' + "".join(
            f'<path d="M{sg * (205 + k * 22):.0f} {-440 + k * 75:.0f} L{sg * (278 + k * 28):.0f} {-468 + k * 78:.0f}" '
            f'stroke="{"#e6be74" if k % 2 == 0 else "#fff6dc"}" stroke-width="{5.5 - k * 0.6:.1f}"/>'
            for sg in (-1.0, 1.0)
            for k in range(4)
        ) + "</g>"

    paws_svg = _front_lion_paw(l_paw_x, l_paw_y, l_sc, col, raised=l_lift) + _front_lion_paw(r_paw_x, r_paw_y, r_sc, col, raised=r_lift)

    sway_x = -12.0 * math.sin(w) * min(1.35, sp_m)
    svg_body = (
        f"{speed_bg}{hind_svg}{hind_paws}{tail_svg}"
        f'<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -290)">'
        f"{body_u}{chest_det}{sad_front}{paws_svg}</g>"
    )
    fg_body = f'<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -290)">{head_g}{collar}</g>'

    rx_s, seat_y = _rot_pt(0.0, -432.0 + bob, 0.0, -290.0 + bob, body_roll)
    seat_x = rx_s + sway_x
    fx_front = _front_dust_clouds(p, speed=sp_m, scale=gs["dust_scale"], spread_x=156.0) if dust else ""
    gsh = _dynamic_shadow(0, 14, 212, 26, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "simha",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )


def _build_airavata_front_frame(phase, gait_name="charge", dust=True, shadow=True):
    """True front-view Airavata (4-tusked imperial white celestial elephant) charging toward the camera!"""
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["charge"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=True)
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    wh = "#eeeaf2"
    far_col = mix(wh, "#2a1d6a", 0.28)
    pink = "#e6b8c6"
    sp_m = min(1.6, gs["speed"])
    is_tusk = (gait_name == "tusk_charge")
    pk = max(0.0, math.sin(math.pi * p)) if is_tusk else 0.0

    l_lift = max(0.0, math.sin(w))
    r_lift = max(0.0, math.sin(w + math.pi))
    # Heavy weight-transfer shoulder drop onto the planted pillar foreleg
    wt_shift = math.sin(w)
    sh_drop_l = 18.0 * max(0.0, -wt_shift) * sp_m
    sh_drop_r = 18.0 * max(0.0, wt_shift) * sp_m

    hl_d = tube([(-168, -340 + bob), (-190, -184 - 24 * r_lift), (-184, -42 - 28 * r_lift)], [62, 50, 50])
    hr_d = tube([(168, -340 + bob), (190, -184 - 24 * l_lift), (184, -42 - 28 * l_lift)], [62, 50, 50])
    hind_svg, _ = U([hl_d, hr_d], far_col, (-260, -400, 260, 10), shade=0.20, light=0.14)

    TORSO = blob([
        (-218, -340 + sh_drop_l * 0.6), (-204, -468 + sh_drop_l), (-118, -524 + sh_drop_l * 0.5),
        (0, -536), (118, -524 + sh_drop_r * 0.5), (204, -468 + sh_drop_r), (218, -340 + sh_drop_r * 0.6),
        (194, -214 + sh_drop_r * 0.4), (110, -176), (0, -168), (-110, -176), (-194, -214 + sh_drop_l * 0.4),
    ])
    fl_y = -12.0 - 62.0 * l_lift
    fr_y = -12.0 - 62.0 * r_lift
    fl_d = tube([(-116, -296 + sh_drop_l * 0.7), (-124, -158 - 28 * l_lift), (-120, fl_y)], [68, 56, 58])
    fr_d = tube([(116, -296 + sh_drop_r * 0.7), (124, -158 - 28 * r_lift), (120, fr_y)], [68, 56, 58])
    body_u, _ = U([TORSO, fl_d, fr_d], wh, (-260, -560, 260, 25), shade=0.22, light=0.40)

    toenails = ""
    for fx, fy in ((-120, fl_y + 12), (120, fr_y + 12)):
        for ox in (-24, 0, 24):
            toenails += f'<path d="M{fx + ox - 10:.0f} {fy:.0f} Q{fx + ox:.0f} {fy - 22:.0f} {fx + ox + 10:.0f} {fy:.0f} Z" fill="#efe4ca" stroke="{INK}" stroke-width="3.6"/>'

    cap = (
        f'<path d="M-196 -460 Q0 -528 196 -460 L210 -374 Q0 -344 -210 -374 Z" fill="#b82e2e" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M-184 -454 Q0 -518 184 -454" fill="none" stroke="{GOLD}" stroke-width="11" stroke-linecap="round"/>'
    )

    ear_amp = 22.0 if is_tusk else 14.0
    ear_ang = ear_amp * math.sin(w - 0.25) + (12.0 * pk if is_tusk else 0.0)
    ears_svg = ""
    for sg in (-1.0, 1.0):
        e_d = (
            f"M{sg * 116:.0f} -496 C{sg * 238:.0f} -592 {sg * 348:.0f} -512 {sg * 342:.0f} -382 "
            f"C{sg * 336:.0f} -282 {sg * 246:.0f} -236 {sg * 164:.0f} -286 "
            f"C{sg * 124:.0f} -314 {sg * 112:.0f} -406 {sg * 116:.0f} -496 Z"
        )
        e_in = (
            f"M{sg * 134:.0f} -466 C{sg * 226:.0f} -540 {sg * 308:.0f} -478 {sg * 304:.0f} -384 "
            f"C{sg * 298:.0f} -312 {sg * 234:.0f} -278 {sg * 168:.0f} -316 Z"
        )
        eu, _ = U([e_d], mix(wh, "#7a6aa0", 0.12), (-360, -600, 360, -230), shade=0.20, light=0.32)
        ears_svg += (
            f'<g transform="translate({sg * 124:.0f} -418) rotate({sg * ear_ang:.1f}) translate({-sg * 124:.0f} 418)">'
            f'{eu}<path d="{e_in}" fill="{pink}" opacity=".80" stroke="none"/>'
            + _swing_tassel(sg * 196, -278, "#c83228", GOLD, 34, swing_deg=sg * (14.0 + 16.0 * math.sin(w - 0.7)))
            + "</g>"
        )

    HEAD = blob([
        (-138, -456), (-124, -554), (-58, -592), (0, -598), (58, -592), (124, -554), (138, -456),
        (114, -356), (56, -322), (0, -314), (-56, -322), (-114, -356),
    ])
    tr_sw = 46.0 * math.sin(w - 0.45) * sp_m
    if is_tusk:
        t_pts = [
            (0, -372),
            (tr_sw * 0.25, -310 - 38 * pk),
            (tr_sw * 0.55, -242 - 86 * pk),
            (tr_sw * 0.80, -200 - 128 * pk),
            (tr_sw * 0.65, -234 - 148 * pk),
        ]
    else:
        t_pts = [
            (0, -372),
            (tr_sw * 0.20, -286),
            (tr_sw * 0.55, -196),
            (tr_sw * 0.90, -112),
            (tr_sw * 1.10 + 18.0, -76 - 24.0 * abs(math.sin(w))),
        ]
    TRUNK = tube(t_pts, [54, 44, 35, 25, 16])
    head_u, _ = U([HEAD, TRUNK], wh, (-160, -610, 160, -40), shade=0.20, light=0.42)

    tusks = ""
    for sg in (-1.0, 1.0):
        tusks += (
            f'<path d="M{sg * 68:.0f} -344 C{sg * 146:.0f} -294 {sg * 214:.0f} -292 {sg * 244:.0f} -330 '
            f'C{sg * 204:.0f} -316 {sg * 146:.0f} -324 {sg * 72:.0f} -374 Z" fill="#fff7e2" stroke="{INK}" stroke-width="5.8"/>'
            f'<path d="M{sg * 52:.0f} -324 C{sg * 116:.0f} -272 {sg * 170:.0f} -270 {sg * 192:.0f} -312 '
            f'C{sg * 160:.0f} -294 {sg * 114:.0f} -302 {sg * 56:.0f} -350 Z" fill="#f2e6c6" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M{sg * 86:.0f} -372 Q{sg * 78:.0f} -348 {sg * 84:.0f} -328" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
            f'<path d="M{sg * 70:.0f} -346 Q{sg * 64:.0f} -328 {sg * 68:.0f} -314" fill="none" stroke="{GOLD}" stroke-width="6.8"/>'
        )

    netti = (
        f'<path d="M-96 -548 Q0 -608 96 -548 L72 -412 Q0 -382 -72 -412 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.8"/>'
        f'<path d="M-76 -534 Q0 -582 76 -534 L56 -428 Q0 -404 -56 -428 Z" fill="#e6a828" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="0" cy="-506" r="18" fill="#f8d45c" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="0" cy="-506" r="11" fill="#c0392b" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle cx="-4" cy="-510" r="3.5" fill="#fff8dc" stroke="none"/>'
        + "".join(
            f'<circle cx="{sg * 52:.0f}" cy="-488" r="9.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.6"/>'
            for sg in (-1.0, 1.0)
        )
        + _swing_tassel(-78, -424, "#c83228", GOLD, 26, swing_deg=-12 + 12 * math.sin(w))
        + _swing_tassel(78, -424, "#c83228", GOLD, 26, swing_deg=12 + 12 * math.sin(w))
    )
    eyes = eye(-86, -456, 11.5, "ele") + eye(86, -456, 11.5, "ele")
    tr_bands = "".join(
        f'<path d="M{t_pts[i][0] - 28 + i * 4:.0f} {t_pts[i][1]:.0f} Q{t_pts[i][0]:.0f} {t_pts[i][1] + 12:.0f} {t_pts[i][0] + 28 - i * 4:.0f} {t_pts[i][1]:.0f}" fill="none" stroke="{GOLD}" stroke-width="7"/>'
        for i in (1, 2, 3)
    )

    bell_sw_el = 28.0 * math.sin(w - 0.58) * sp_m
    flank_bells = (
        _swing_bell(-184, -366 + sh_drop_l * 0.5, sc=1.10, swing_deg=bell_sw_el - 10.0)
        + _swing_bell(184, -366 + sh_drop_r * 0.5, sc=1.10, swing_deg=bell_sw_el + 10.0)
        + _bell_garland_pendulum_svg(
            [(-178.0, -372.0 + sh_drop_l * 0.4), (-92.0, -356.0), (0.0, -350.0), (92.0, -356.0), (178.0, -372.0 + sh_drop_r * 0.4)],
            p, speed=sp_m, cord_col=GOLD, sc=0.82, drag_sign=0.0, phase_lag=0.66,
        )
    )
    body_roll = 3.8 * math.sin(w) * min(1.35, sp_m)
    sway_x = -14.0 * wt_shift * min(1.30, sp_m)
    svg_body = (
        f"{hind_svg}"
        f'<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -350)">'
        f"{ears_svg}{body_u}{toenails}{cap}{flank_bells}</g>"
    )
    tusk_bells = (
        _swing_bell(-114, -314, sc=0.86, swing_deg=bell_sw_el * 1.15 - 12.0)
        + _swing_bell(114, -314, sc=0.86, swing_deg=bell_sw_el * 1.15 + 12.0)
    )
    fg_body = (
        f'<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -350)">'
        f"{tusks}{tusk_bells}{head_u}{tr_bands}{netti}{eyes}</g>"
    )

    rx_s, seat_y = _rot_pt(0.0, -512.0 + bob, 0.0, -350.0 + bob, body_roll)
    seat_x = rx_s + sway_x
    fx_front = _front_dust_clouds(p, speed=sp_m, scale=gs["dust_scale"] * 1.24, spread_x=208.0, col="#d6b892") if dust else ""
    gsh = _dynamic_shadow(0, 14, 248, 30, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "airavata",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )


def _build_bovine_front_frame(phase, gait_name="charge", is_nandi=True, dust=True, shadow=True):
    """True front-view Nandi (sacred bull) or Mahisha (water buffalo) charging head-on."""
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["charge"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=True)
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    wh = "#aeb4c6" if is_nandi else "#4a5062"
    far_col = mix(wh, "#1a1030", 0.26)
    hoof_col = "#4a3a30" if is_nandi else "#24242e"
    sp_m = min(1.6, gs["speed"])

    l_lift = max(0.0, math.sin(w))
    r_lift = max(0.0, math.sin(w + math.pi))
    # Heavy thunderous charge weight-transfer shoulder drop onto planted foreleg
    wt_shift = math.sin(w)
    sh_drop_l = 20.0 * max(0.0, -wt_shift) * sp_m
    sh_drop_r = 20.0 * max(0.0, wt_shift) * sp_m
    head_drop = (14.0 if gait_name in ("charge", "horn_charge") else 4.0) + 6.0 * abs(wt_shift)

    hl_d = tube([(-124, -290 + bob), (-156, -166 - 24 * r_lift), (-150, -56 - 32 * r_lift)], [44, 28, 17])
    hr_d = tube([(124, -290 + bob), (156, -166 - 24 * l_lift), (150, -56 - 32 * l_lift)], [44, 28, 17])
    hind_svg, _ = U([hl_d, hr_d], far_col, (-210, -350, 210, 10), shade=0.18, light=0.12)

    TORSO = blob([
        (-164, -300 + sh_drop_l * 0.6), (-152, -406 + sh_drop_l), (-86, -456 + sh_drop_l * 0.45),
        (0, -474 if is_nandi else -444), (86, -456 + sh_drop_r * 0.45), (152, -406 + sh_drop_r), (164, -300 + sh_drop_r * 0.6),
        (138, -196 + sh_drop_r * 0.4), (72, -162), (0, -154), (-72, -162), (-138, -196 + sh_drop_l * 0.4),
    ])
    # Organic knee-bend foreshortening & hoof break-over tilt on lifted foreleg
    l_knee_x = -96.0 - 20.0 * l_lift
    r_knee_x = 96.0 + 20.0 * r_lift
    l_hoof_x = -92.0 - 12.0 * l_lift
    r_hoof_x = 92.0 + 12.0 * r_lift
    fl_d = tube([(-84, -264 + sh_drop_l * 0.7), (l_knee_x, -146 - 44 * l_lift), (l_hoof_x, -42 - 72 * l_lift)], [46, 29, 18])
    fr_d = tube([(84, -264 + sh_drop_r * 0.7), (r_knee_x, -146 - 44 * r_lift), (r_hoof_x, -42 - 72 * r_lift)], [46, 29, 18])
    body_u, _ = U([TORSO, fl_d, fr_d], wh, (-220, -500, 220, 20), shade=0.22, light=0.38)
    hooves = (
        f'<g transform="translate({l_hoof_x:.1f} {-72 * l_lift:.1f}) rotate({-12.0 * l_lift:.1f})">{hoofp(0, hoof_col, 20, 42)}</g>'
        f'<g transform="translate({r_hoof_x:.1f} {-72 * r_lift:.1f}) rotate({12.0 * r_lift:.1f})">{hoofp(0, hoof_col, 20, 42)}</g>'
    )

    HEAD = blob([(-98, -366), (-86, -432), (0, -448), (86, -432), (98, -366), (72, -266), (0, -242), (-72, -266)])
    head_u, _ = U([HEAD], wh, (-120, -460, 120, -230), shade=0.20, light=0.36)
    ear_flap = 16.0 * math.sin(w - 0.35) * min(1.4, sp_m)
    ears_front = "".join(
        f'<g transform="translate({sg * 84:.0f} -394) rotate({sg * ear_flap:.1f}) translate({-sg * 84:.0f} 394)">'
        f'<path d="M{sg * 82:.0f} -404 Q{sg * 144:.0f} -426 {sg * 156:.0f} -382 Q{sg * 124:.0f} -364 {sg * 82:.0f} -378 Z" '
        f'fill="{wh}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M{sg * 92:.0f} -398 Q{sg * 134:.0f} -412 {sg * 142:.0f} -386 Q{sg * 118:.0f} -374 {sg * 92:.0f} -384 Z" '
        f'fill="{"#e8c0b4" if is_nandi else "#6e7488"}" stroke="none"/></g>'
        for sg in (-1.0, 1.0)
    )
    bell_sw_b = 34.0 * math.sin(w - 0.62) * sp_m
    if is_nandi:
        horns = "".join(
            f'<path d="M{sg * 66:.0f} -426 Q{sg * 138:.0f} -482 {sg * 116:.0f} -554 Q{sg * 96:.0f} -496 {sg * 42:.0f} -436 Z" fill="#6e5e54" stroke="{INK}" stroke-width="6"/>'
            for sg in (-1.0, 1.0)
        )
        snout = f'<ellipse cx="0" cy="-268" rx="46" ry="26" fill="#debcb0" stroke="{INK}" stroke-width="5.5"/><circle cx="-18" cy="-268" r="5" fill="{INK}" stroke="none"/><circle cx="18" cy="-268" r="5" fill="{INK}" stroke="none"/>'
        snort_fx = ""
        if gait_name in ("charge", "horn_charge"):
            sn_op = 0.45 + 0.35 * max(0.0, math.sin(w + 0.5))
            snort_fx = "".join(
                f'<path d="M{sg * 22:.0f} -266 Q{sg * 64:.0f} -256 {sg * 84:.0f} -278" fill="none" stroke="#f6eedc" stroke-width="4.8" stroke-linecap="round" opacity="{sn_op:.2f}"/>'
                for sg in (-1.0, 1.0)
            )
        neck_garland = (
            f'<path d="M-86 -246 Q0 -192 86 -246" fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
            + _swing_bell(-48, -220, sc=0.92, swing_deg=bell_sw_b * 1.12 - 6.0)
            + _swing_bell(0, -198, sc=1.18, swing_deg=bell_sw_b)
            + _swing_bell(48, -220, sc=0.92, swing_deg=bell_sw_b * 1.12 + 6.0)
        )
        orn = (
            f'<path d="M0 -428 L26 -386 L0 -344 L-26 -386 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="0" cy="-386" r="7" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
            + snort_fx
            + neck_garland
        )
        ey = eye(-54, -356, 10.5, "bull") + eye(54, -356, 10.5, "bull")
    else:
        horn_sway_f = 6.8 * math.sin(w - 0.30) * min(1.45, sp_m)
        horns = (
            f'<g transform="rotate({horn_sway_f:.2f} 0 -392)">'
            + "".join(
                f'<path d="M{sg * 68:.0f} -412 Q{sg * 196:.0f} -468 {sg * 242:.0f} -360 Q{sg * 184:.0f} -406 {sg * 56:.0f} -384 Z" fill="#eadec4" stroke="{INK}" stroke-width="6"/>'
                f'<path d="M{sg * 108:.0f} -418 L{sg * 102:.0f} -392 M{sg * 144:.0f} -426 L{sg * 138:.0f} -402 M{sg * 180:.0f} -422 L{sg * 174:.0f} -398" stroke="#9e8e70" stroke-width="3.2" opacity=".82"/>'
                for sg in (-1.0, 1.0)
            )
            + '</g>'
        )
        snout = f'<ellipse cx="0" cy="-264" rx="48" ry="27" fill="#262834" stroke="{INK}" stroke-width="5.5"/><circle cx="-18" cy="-264" r="5" fill="#8a8c9e" stroke="none"/><circle cx="18" cy="-264" r="5" fill="#8a8c9e" stroke="none"/>'
        # Heavy bilateral warm-parchment/ochre snorting dust wisps on buffalo charge/trot
        sn_m = 0.52 + 0.48 * max(0.0, math.sin(w + 0.45))
        snort_m = "".join(
            f'<g opacity="{0.56 + 0.32 * sn_m:.2f}">'
            f'<path d="M{sg * 24:.0f} -262 Q{sg * (72 + 24 * sn_m):.1f} {-252 - 8 * sn_m:.1f} {sg * (104 + 34 * sn_m):.1f} {-276 - 12 * sn_m:.1f}" '
            f'fill="none" stroke="#ece2cc" stroke-width="6.2" stroke-linecap="round"/>'
            f'<path d="M{sg * 28:.0f} -254 Q{sg * (68 + 18 * sn_m):.1f} {-236 + 6 * sn_m:.1f} {sg * (92 + 26 * sn_m):.1f} {-248 - 4 * sn_m:.1f}" '
            f'fill="none" stroke="#d8c6a6" stroke-width="4.4" stroke-linecap="round"/>'
            f'<ellipse cx="{sg * (102 + 30 * sn_m):.1f}" cy="{-276 - 10 * sn_m:.1f}" rx="{13 + 7 * sn_m:.1f}" ry="{8 + 4 * sn_m:.1f}" fill="#ece2cc" stroke="#b69e7c" stroke-width="2.2" opacity="0.76"/>'
            f'<circle cx="{sg * (120 + 36 * sn_m):.1f}" cy="{-286 - 12 * sn_m:.1f}" r="{5.5 + 3.0 * sn_m:.1f}" fill="#d8c6a6" stroke="none" opacity="0.65"/>'
            f'</g>'
            for sg in (-1.0, 1.0)
        )
        sh_musc_f = (
            f'<path d="M-128 {-368 + sh_drop_l:.1f} Q-92 {-336 + sh_drop_l * 0.8:.1f} -78 {-268 + sh_drop_l * 0.5:.1f}" fill="none" stroke="#7c8498" stroke-width="7.5" stroke-linecap="round" opacity="0.52"/>'
            f'<path d="M128 {-368 + sh_drop_r:.1f} Q92 {-336 + sh_drop_r * 0.8:.1f} 78 {-268 + sh_drop_r * 0.5:.1f}" fill="none" stroke="#7c8498" stroke-width="7.5" stroke-linecap="round" opacity="0.52"/>'
        )
        orn = (
            sh_musc_f
            + snort_m
            + _swing_bell(-42, -214, sc=0.86, swing_deg=bell_sw_b * 1.12)
            + _swing_bell(0, -196, sc=1.08, swing_deg=bell_sw_b * 1.05)
            + _swing_bell(42, -214, sc=0.86, swing_deg=bell_sw_b * 1.12)
        )
        ey = eye(-54, -352, 11.0, "buffalo") + eye(54, -352, 11.0, "buffalo")

    saddle_col = "#b82e2e" if is_nandi else "#24543e"
    sad = f'<path d="M-134 -404 Q0 -454 134 -404 L144 -342 Q0 -322 -144 -342 Z" fill="{saddle_col}" stroke="{INK}" stroke-width="6"/><path d="M-124 -400 Q0 -444 124 -400" fill="none" stroke="{GOLD}" stroke-width="9"/>'

    body_roll = 4.6 * math.sin(w) * min(1.3, sp_m)
    sway_x = -14.0 * wt_shift * min(1.3, sp_m)
    svg_body = f'{hind_svg}<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -300)">{body_u}{hooves}{sad}</g>'
    fg_body = f'<g transform="translate({sway_x:.1f} {bob + head_drop:.1f}) rotate({body_roll:.2f} 0 -300)">{ears_front}{horns}{head_u}{snout}{orn}{ey}</g>'
    # Lock front seat cleanly into saddle cushion & track sway_x + body_roll so rider never floats!
    rx_s, seat_y = _rot_pt(0.0, (-436.0 if is_nandi else -428.0) + bob, 0.0, -300.0 + bob, body_roll)
    seat_x = rx_s + sway_x
    fx_front = _front_dust_clouds(p, speed=sp_m, scale=gs["dust_scale"] * 1.14, spread_x=172.0) if dust else ""
    gsh = _dynamic_shadow(0, 14, 210, 26, lift_frac=lift_frac) if shadow else ""

    return AnimatedMount(
        "nandi" if is_nandi else "mahisha",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )




def _build_ashva_front_frame(phase, gait_name="gallop", col="#b86b3a", mane_col="#4a2816", dust=True, shadow=True):
    """True front-view Ashva (sacred stallion) in 4-beat gallop suspension with sculpted equine head/bridle,
    flowing multi-strand mane & streaming tail wave, and warm hoof dust."""
    gs = GAIT_SPECS.get(gait_name, GAIT_SPECS["gallop"])
    bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(phase, gs, heavy=False)
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    far_col = mix(col, "#1a1030", 0.28)
    hoof_col = "#382820"
    mane_mid = mix(mane_col, "#c87838", 0.34)
    mane_hi = mix(mane_col, "#f4d08a", 0.40)
    sp_m = min(1.75, gs["speed"])

    is_gallop_g = gait_name in ("gallop", "charge", "parade_gallop")
    susp_env = (max(0.0, math.sin(w - 0.55)) ** 2.0) if is_gallop_g else 0.0
    if is_gallop_g:
        bob -= 22.0 * susp_env
        lift_frac = min(1.0, max(lift_frac, 0.32 + 0.65 * susp_env))

    l_lift = max(0.0, math.sin(w)) + 0.42 * susp_env
    r_lift = max(0.0, math.sin(w + math.pi * 0.68)) + 0.42 * susp_env
    sh_drop_l = 13.0 * max(0.0, -math.sin(w)) * min(1.4, sp_m)
    sh_drop_r = 13.0 * max(0.0, math.sin(w)) * min(1.4, sp_m)

    # Streaming equine tail wave sweeping out behind the flanks in counter-phase
    t_sw = 46.0 * math.sin(w - 1.15) * min(1.45, sp_m)
    t_side = 1.0 if t_sw >= 0.0 else -1.0
    tail_f = (
        f'<path d="M{t_side * 76:.1f} -336 Q{t_side * 154 + t_sw * 0.45:.1f} {-366 + 18 * math.cos(w):.1f} '
        f'{t_side * 186 + t_sw * 0.85:.1f} {-242 + 24 * math.sin(w - 1.0):.1f} '
        f'Q{t_side * 144 + t_sw * 0.4:.1f} {-226 + 16 * math.cos(w):.1f} {t_side * 86:.1f} -294 Z" '
        f'fill="{mane_col}" stroke="{INK}" stroke-width="5.0"/>'
        f'<path d="M{t_side * 86:.1f} -324 Q{t_side * 148 + t_sw * 0.4:.1f} {-336 + 14 * math.cos(w):.1f} '
        f'{t_side * 174 + t_sw * 0.72:.1f} {-252 + 20 * math.sin(w - 1.0):.1f}" '
        f'fill="none" stroke="{mane_hi}" stroke-width="3.8" stroke-linecap="round" opacity=".78"/>'
    )

    hl_d = tube([(-108, -286 + bob), (-144, -166 - 28 * r_lift), (-136, -54 - 40 * r_lift)], [38, 22, 14])
    hr_d = tube([(108, -286 + bob), (144, -166 - 28 * l_lift), (136, -54 - 40 * l_lift)], [38, 22, 14])
    hind_svg, _ = U([hl_d, hr_d], far_col, (-190, -340, 190, 10), shade=0.18, light=0.12)

    TORSO = blob([
        (-136, -298 + sh_drop_l * 0.5), (-126, -396 + sh_drop_l), (-66, -442 + sh_drop_l * 0.4),
        (0, -450), (66, -442 + sh_drop_r * 0.4), (126, -396 + sh_drop_r), (136, -298 + sh_drop_r * 0.5),
        (114, -204), (56, -170), (0, -162), (-56, -170), (-114, -204),
    ])
    # Articulated forelegs with expressive knee-tuck during 4-beat gallop suspension
    fl_d = tube([(-72, -256 + sh_drop_l * 0.6), (-86 - 18 * l_lift, -142 - 52 * l_lift), (-78, -32 - 84 * l_lift)], [38, 22, 14])
    fr_d = tube([(72, -256 + sh_drop_r * 0.6), (86 + 18 * r_lift, -142 - 52 * r_lift), (78, -32 - 84 * r_lift)], [38, 22, 14])
    body_u, bcid = U([TORSO, fl_d, fr_d], col, (-190, -470, 190, 20), shade=0.22, light=0.38)
    chest_musc = cl(
        bcid,
        f'<path d="M-56 -252 Q0 -216 56 -252 M0 -238 V-186" fill="none" stroke="{mix(col, "#24140c", 0.36)}" stroke-width="5.2" opacity=".46" stroke-linecap="round"/>',
    )
    hooves = (
        f'<g transform="translate(-78 {-84 * l_lift:.1f}) rotate({-14.0 * l_lift:.1f})">{hoofp(0, hoof_col, 17, 36)}</g>'
        f'<g transform="translate(78 {-84 * r_lift:.1f}) rotate({14.0 * r_lift:.1f})">{hoofp(0, hoof_col, 17, 36)}</g>'
    )
    sad = (
        f'<path d="M-116 -406 Q0 -454 116 -406 L124 -356 Q0 -338 -124 -356 Z" fill="#b82e2e" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M-106 -402 Q0 -444 106 -402" fill="none" stroke="{GOLD}" stroke-width="8.0"/>'
    )

    # Sculpted equine head with tapered muzzle, blaze, nostrils, golden bridle & flowing multi-strand mane wave
    hd_bob = 6.0 * math.sin(w - 0.25)
    HEAD = blob([(-66, -464), (-56, -530), (0, -546), (56, -530), (66, -464), (48, -396), (34, -342), (0, -326), (-34, -342), (-48, -396)])
    head_u, hcid = U([HEAD], col, (-84, -558, 84, -318), shade=0.20, light=0.38)
    blaze = cl(
        hcid,
        f'<path d="M0 -528 L12 -464 L8 -378 L0 -366 L-8 -378 L-12 -464 Z" fill="#f4ead4" opacity=".86" stroke="none"/>'
        f'<ellipse cx="0" cy="-346" rx="30" ry="20" fill="{mix(col, "#2c1a10", 0.34)}" stroke="none" opacity=".78"/>',
    )
    nostrils = (
        f'<ellipse cx="-14" cy="-350" rx="5.2" ry="7.2" fill="{INK}" stroke="none"/>'
        f'<ellipse cx="14" cy="-350" rx="5.2" ry="7.2" fill="{INK}" stroke="none"/>'
        f'<path d="M-18 -334 Q0 -326 18 -334" fill="none" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>'
    )
    bridle_f = (
        f'<path d="M-54 -478 Q0 -462 54 -478 M-44 -472 L-30 -368 M44 -472 L30 -368 M-34 -372 Q0 -358 34 -372" '
        f'fill="none" stroke="{GOLD}" stroke-width="5.8" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-470" r="7.0" fill="#c0392b" stroke="{GOLD}" stroke-width="3.0"/>'
    )
    mane_w1 = 24.0 * math.sin(w - 0.50) * sp_m
    mane_w2 = 34.0 * math.sin(w - 1.05) * sp_m
    mane_f = "".join(
        f'<path d="M{sg * 38:.0f} -526 Q{sg * 96 + mane_w1 * 0.55:.1f} {-488 + 10 * math.cos(w):.1f} {sg * 108 + mane_w2 * 0.85:.1f} {-408 + 12 * math.sin(w):.1f} '
        f'Q{sg * 72 + mane_w1 * 0.4:.1f} -414 {sg * 56:.0f} -468 Z" fill="{mane_col}" stroke="{INK}" stroke-width="4.4"/>'
        f'<path d="M{sg * 46:.0f} -496 Q{sg * 116 + mane_w1 * 0.65:.1f} {-452 + 12 * math.sin(w):.1f} {sg * 124 + mane_w2:.1f} {-368 + 14 * math.cos(w):.1f} '
        f'Q{sg * 88 + mane_w1 * 0.45:.1f} -382 {sg * 62:.0f} -444 Z" fill="{mane_mid}" stroke="{INK}" stroke-width="4.0"/>'
        f'<path d="M{sg * 48:.0f} -514 Q{sg * 94 + mane_w1 * 0.55:.1f} -468 {sg * 104 + mane_w2 * 0.8:.1f} -392" '
        f'fill="none" stroke="{mane_hi}" stroke-width="3.2" stroke-linecap="round" opacity=".78"/>'
        for sg in (-1.0, 1.0)
    )
    forelock = (
        f'<path d="M-12 -544 Q{mane_w1 * 0.45:.1f} -512 {14 + mane_w2 * 0.55:.1f} -482 Q{2 + mane_w1 * 0.25:.1f} -506 14 -542 Z" '
        f'fill="{mane_col}" stroke="{INK}" stroke-width="3.6"/>'
    )
    ears = (
        f'<path d="M-46 -528 L-60 -578 L-22 -538 Z M46 -528 L60 -578 L22 -538 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-44 -534 L-52 -564 L-30 -540 Z M44 -534 L52 -564 L30 -540 Z" fill="#d8a88a" stroke="none"/>'
    )
    ey = eye(-40, -456, 9.2, "bull") + eye(40, -456, 9.2, "bull")
    chest_strap = (
        f'<path d="M-104 -282 Q0 -218 104 -282" fill="none" stroke="{INK}" stroke-width="13.5" stroke-linecap="round" opacity=".80"/>'
        f'<path d="M-104 -282 Q0 -218 104 -282" fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
    )
    bell = _swing_bell(0, -222, sc=1.06, swing_deg=26.0 * math.sin(w - 0.5) * sp_m)

    body_roll = 4.8 * math.sin(w)
    sway_x = -12.0 * math.sin(w) * min(1.35, sp_m)
    svg_body = f'{tail_f}{hind_svg}<g transform="translate({sway_x:.1f} {bob:.1f}) rotate({body_roll:.2f} 0 -300)">{body_u}{chest_musc}{hooves}{sad}{chest_strap}</g>'
    fg_body = f'<g transform="translate({sway_x:.1f} {bob + hd_bob:.1f}) rotate({body_roll:.2f} 0 -300)">{mane_f}{ears}{head_u}{blaze}{nostrils}{bridle_f}{forelock}{ey}{bell}</g>'
    rx_s, seat_y = _rot_pt(0.0, -440.0 + bob, 0.0, -300.0 + bob, body_roll)
    seat_x = rx_s + sway_x
    fx_front = _front_dust_clouds(p, speed=sp_m, scale=gs["dust_scale"] * 1.16, spread_x=166.0) if dust else ""
    gsh = _dynamic_shadow(0, 14, 198, 24, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "ashva",
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        fg_body=fg_body,
        phase=p,
        mode=gait_name,
        pitch=0.0,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        bank_roll=body_roll,
    )


# ---------------------------------------------------------------------------
# True Front-View Avian Builder (Garuda, Hamsa, Peacock / Mayura)
# ---------------------------------------------------------------------------
def _front_bird_wing(sg, ox, oy, kin, palette, sc=1.0):
    """Multi-joint front-view avian wing (shoulder -> elbow -> wrist -> outer primaries):
    inner wing leads while outer primaries lag cleanly by 0.12-0.18 cycle with slotted aerodynamic
    downstroke separation, tucked upstroke folding, and subtle banking dihedral differential."""
    c_pri, c_sec, c_cov, c_gdk = palette
    elev = _safe_num(kin.get("elev_inner", kin.get("elev", 0.0)), 0.0)
    elev_elbow = _safe_num(kin.get("elev_elbow", elev), elev)
    elev_outer = _safe_num(kin.get("elev_outer", elev), elev)
    down = _safe_num(kin.get("downstroke", 0.0), 0.0)
    spread = _safe_num(kin.get("spread", 1.0), 1.0)
    tip_lag = _safe_num(kin.get("tip_lag", 0.0), 0.0)
    slot_sep = _safe_num(kin.get("slot_sep", down), down)
    tuck_fold = _safe_num(kin.get("tuck_fold", 0.0), 0.0)
    bank = _safe_num(kin.get("bank_roll", 0.0), 0.0)

    # Subtle banking dihedral asymmetry (inside wing dips slightly, outside wing lifts)
    bank_bias = -sg * max(-0.18, min(0.18, bank * 0.018))
    e_in = elev + bank_bias
    e_el = elev_elbow + bank_bias * 0.85
    e_out = elev_outer + bank_bias * 1.10

    # Multi-joint skeleton: shoulder -> elbow -> wrist (wrist tucks inward on upstroke)
    span_f = 1.0 - 0.22 * tuck_fold + 0.08 * down
    mx = sg * (108.0 + 18.0 * spread) * span_f * sc
    my = (-86.0 * e_el - 24.0 * sc * (0.5 + 0.5 * tuck_fold)) * sc
    wx = sg * (218.0 + 44.0 * spread) * span_f * sc
    wy = (-158.0 * e_in + 26.0 * down - 14.0 * tuck_fold) * sc

    q = ""
    base_ang = (0.0 if sg > 0 else 180.0) + sg * (34.0 * e_out - 18.0 * down + 20.0 * tip_lag)
    fan_step = (11.0 + 4.2 * slot_sep - 2.4 * tuck_fold) * spread
    L_scale = 1.03 + 0.14 * down - 0.14 * tuck_fold
    for i in range(6):
        frac = i / 5.0
        tip_w = (1.0 - frac) ** 1.20
        px = wx * (0.96 - 0.24 * frac)
        py = wy * (0.96 - 0.24 * frac) + 12.0 * frac * sc
        slot_splay = sg * (11.5 * slot_sep * tip_w) if i < 3 else 0.0
        ang = base_ang - sg * (i * fan_step) + sg * (23.0 * tip_lag * tip_w) + slot_splay
        w_f = (22.5 - i * 0.6 - (2.4 * slot_sep if i < 3 else 0.0)) * sc
        bend_b = (0.15 + 0.20 * tip_lag * tip_w + 0.07 * slot_sep * tip_w) * (1.0 if sg > 0 else -1.0)
        q += _feather_leaf(px, py, ang, (224.0 - i * 16.0) * sc * L_scale, max(12.0 * sc, w_f), c_pri, bend_bias=bend_b)
    for i in range(5):
        frac = (i + 0.45) / 5.45
        px = wx * (1.0 - frac) + mx * frac * 0.35
        py = wy * (1.0 - frac) + my * frac * 0.35 + 16.0 * sc
        ang = base_ang - sg * ((i + 2.0) * fan_step * 0.90) + sg * (7.0 * tip_lag)
        q += _feather_leaf(px, py, ang, (166.0 - i * 10.0) * sc * (1.0 - 0.08 * tuck_fold), 20.0 * sc, c_sec, bend_bias=0.12 * (1.0 if sg > 0 else -1.0))

    arm_d = tube([(0.0, 0.0), (mx, my), (wx, wy)], [36.0 * sc, 30.0 * sc, 18.0 * sc])
    q += _lsh(arm_d, 4 * sg, 7, 0.20) + part(arm_d, c_cov, (-380, -340, 380, 340), shade=0.22, light=0.36)
    q += f'<path d="M0 0 Q{mx:.0f} {my - 8 * sc:.0f} {wx:.0f} {wy:.0f}" fill="none" stroke="#fff4c4" stroke-width="4.5" opacity=".78" stroke-linecap="round"/>'
    return f'<g transform="translate({ox:.1f} {oy:.1f})">{q}</g>'


def _build_bird_front_frame(species, phase, mode="wingbeat", wind=True, shadow=False, altitude=0.0, saddle=True):
    """True front-view soaring/diving avian vahana (Garuda, Hamsa, Peacock/Mayura)."""
    sp = "peacock" if species in ("peacock", "mayura") else ("uluka" if species in ("uluka", "owl") else species)
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_strut = mode == "strut"
    is_fan = mode in ("tail_fan", "tail_flourish")
    is_water = mode == "water_glide"
    is_takeoff = mode in ("aerial_takeoff", "takeoff")
    is_low_glide = mode == "low_glide"
    is_brake = mode == "brake_flare"
    is_glide = mode in ("glide", "nocturnal_glide", "soar", "low_glide", "water_glide", "strut", "tail_fan", "tail_flourish")
    p = _safe_phase(phase, 0.0)
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    w = 2.0 * math.pi * p
    if is_brake:
        fl_env = 0.55 + 0.45 * math.sin(w)
        kin["elev"] = 0.40 + 0.30 * fl_env
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] - 0.20 * math.cos(w - 2.0 * math.pi * 0.18)
        kin["tip_lag"] = 0.46 * math.sin(w - 2.0 * math.pi * 0.18)
        kin["downstroke"] = 0.72 + 0.22 * fl_env
        kin["slot_sep"] = 0.88 + 0.12 * fl_env
        kin["spread"] = 1.22 + 0.10 * fl_env
        kin["rudder_flare"] = 0.90
    elif mode in ("dive_strike", "aerial_lance", "swoop"):
        pk = max(0.0, math.sin(math.pi * p))
        kin["elev"] = 0.38 + 0.30 * pk if mode == "swoop" else 0.44 + 0.30 * pk
        kin["elev_inner"] = kin["elev"]
        kin["elev_outer"] = kin["elev"] + 0.15 * math.cos(2.0 * math.pi * (p - 0.16))
        kin["downstroke"] = 0.70 + 0.26 * pk
        kin["slot_sep"] = 0.78 + 0.22 * pk
        kin["spread"] = 1.08 + 0.12 * pk
    elif is_strut:
        kin["elev"] = -0.22 + 0.05 * math.sin(2.0 * w)
        kin["spread"] = 0.68
        kin["body_dy"] = -9.0 * abs(math.sin(w))
    elif is_fan:
        kin["elev"] = 0.04 + 0.08 * math.sin(w)
        kin["spread"] = 0.85
        kin["body_dy"] = -5.0 * math.sin(2.0 * w)
    elif is_water:
        kin["elev"] = 0.20 + 0.06 * math.sin(w)
        kin["spread"] = 0.86
        kin["body_dy"] = 6.0 * math.sin(w)
    elif is_takeoff:
        pk_to = max(0.0, math.sin(math.pi * p))
        kin["elev"] = 0.35 + 0.55 * math.cos(w)
        kin["spread"] = 1.18 + 0.10 * pk_to
        kin["body_dy"] -= 24.0 * pk_to
    elif is_low_glide:
        kin["elev"] = 0.38 + 0.10 * math.sin(w)
        kin["spread"] = 1.18
    body_dy = kin["body_dy"] - float(altitude)

    if sp == "garuda":
        pal = ("#b42c1c", "#de4e28", "#f0b428", "#b87a16")
        body_col, chest_col, acc = "#ebb028", "#f7de88", "#d99a3c"
        wing_sc = 0.96
    elif sp == "hamsa":
        pal = ("#f2ecdc", "#faf6ea", "#fffaf0", "#d4ccb6")
        body_col, chest_col, acc = "#fbf8ee", "#fffaf0", "#e4cca0"
        wing_sc = 0.88
    elif sp == "uluka":
        pal = ("#9c6c3c", "#c6965c", "#dcb67a", "#7a5430")
        body_col, chest_col, acc = "#d4ad74", "#f2e4c4", "#e6be72"
        wing_sc = 0.86
    else:
        pal = ("#2a446c", "#2e6e58", "#344f7a", "#22385a")
        body_col, chest_col, acc = "#344f7a", "#486898", "#98c2b2"
        wing_sc = 0.86

    wings = _front_bird_wing(-1.0, -76, -304, kin, pal, sc=wing_sc) + _front_bird_wing(1.0, 76, -304, kin, pal, sc=wing_sc)

    back_extra = ""
    r_flare_f = float(kin.get("rudder_flare", 0.25))
    ts_f = float(kin.get("tail_spread", 1.10))
    if sp == "garuda":
        for i in range(5):
            ang_t = -90.0 + (i - 2) * (15.0 + 4.0 * r_flare_f) * min(1.35, ts_f)
            back_extra += _feather_leaf(0.0, -210.0, -ang_t, 155.0 + 18.0 * r_flare_f, 20.0, ["#a6281a", "#d94a28", "#ebb028"][i % 3], bend_bias=0.06)
    elif sp == "hamsa":
        for i in range(5):
            ang_t = -90.0 + (i - 2) * (14.0 + 3.5 * r_flare_f) * min(1.35, ts_f)
            back_extra += _feather_leaf(0.0, -206.0, -ang_t, 138.0 + 14.0 * r_flare_f, 19.0, ["#efe8d6", "#fbf8ee"][i % 2], bend_bias=0.05)
    elif sp == "uluka":
        for i in range(5):
            ang_t = -90.0 + (i - 2) * (14.5 + 3.5 * r_flare_f) * min(1.35, ts_f)
            back_extra += _feather_leaf(0.0, -208.0, -ang_t, 146.0 + 16.0 * r_flare_f, 20.0, ["#8e6238", "#c89b62", "#e8d4ae"][i % 3], bend_bias=0.05)
    elif sp == "peacock":
        n_fan = 13 if is_fan else 11
        fan_span = 164.0 if is_fan else (146.0 if is_low_glide else 136.0)
        fan_r = 330.0 if is_fan else 305.0
        for i in range(n_fan):
            frac = i / max(1, n_fan - 1)
            shimmer = (4.5 if is_fan else 2.8) * math.sin(w * 2.0 - i * 0.55)
            ang = math.radians(-90.0 - fan_span * 0.5 + frac * fan_span + shimmer * 0.35)
            L = fan_r + 22.0 * math.sin(math.pi * frac) + shimmer * 1.4
            ex = L * math.cos(ang)
            ey = -286.0 + L * math.sin(ang)
            oc_rot = math.degrees(ang) + 90.0
            back_extra += (
                f'<path d="M0 -286 L{ex:.0f} {ey:.0f}" stroke="#2e6e58" stroke-width="7.2" stroke-linecap="round"/>'
                f'<path d="M0 -286 L{ex:.0f} {ey:.0f}" stroke="#e4bc52" stroke-width="2.4" stroke-dasharray="6 7"/>'
                f'<g transform="translate({ex:.0f} {ey:.0f}) rotate({oc_rot:.1f}) scale({0.58 if is_fan else 0.53:.2f})">'
                f'<ellipse rx="34" ry="44" fill="#2e6e58" stroke="{INK}" stroke-width="5"/>'
                f'<ellipse rx="22" ry="30" fill="#dca434" stroke="{INK}" stroke-width="3"/>'
                f'<ellipse rx="15" ry="22" fill="#344f7a" stroke="{INK}" stroke-width="2.5"/>'
                f'<ellipse rx="8" ry="11" fill="#1c2754" stroke="none"/>'
                f'<circle cx="-3" cy="-5" r="3.5" fill="#98c2b2" stroke="none"/></g>'
            )

    TORSO = blob([(-112, -292), (-96, -372), (0, -396), (96, -372), (112, -292), (82, -196), (0, -172), (-82, -196)])
    body_u, bcid = U([TORSO], body_col, (-130, -410, 130, -160), shade=0.22, light=0.38)
    chest = cl(bcid, f'<ellipse cx="0" cy="-274" rx="76" ry="82" fill="{chest_col}" opacity=".78" stroke="none"/>')

    talons = ""
    t_reach = 22.0 if mode in ("dive", "dive_strike") else 0.0
    for sg in (-1.0, 1.0):
        tx = sg * 48.0
        ty = -172.0 + t_reach
        talons += (
            f'<path d="M{tx:.0f} {ty - 24:.0f} L{tx:.0f} {ty + 18:.0f}" stroke="#e4a22a" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{tx:.0f} {ty + 18:.0f} l-16 20 M{tx:.0f} {ty + 18:.0f} l0 24 M{tx:.0f} {ty + 18:.0f} l16 20" stroke="{INK}" stroke-width="6.5" stroke-linecap="round"/>'
        )

    if sp == "garuda":
        head = (
            part("M-66 -396 Q-74 -472 0 -482 Q74 -472 66 -396 Q44 -348 0 -344 Q-44 -348 -66 -396 Z", "#fbf8ee", (-76, -486, 76, -340), shade=0.14)
            + f'<path d="M-46 -474 L-38 -528 L-16 -494 L0 -544 L16 -494 L38 -528 L46 -474 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
            + f'<circle cx="0" cy="-504" r="8" fill="#c0392b" stroke="{INK}" stroke-width="2.8"/>'
            + eye(-32, -424, 10.5, "bird") + eye(32, -424, 10.5, "bird")
            + f'<path d="M-24 -404 Q0 -420 24 -404 L8 -350 Q0 -336 -8 -350 Z" fill="#df4a26" stroke="{INK}" stroke-width="5.5"/>'
        )
    elif sp == "hamsa":
        head = (
            part("M-52 -412 Q-56 -478 0 -488 Q56 -478 52 -412 Q32 -372 0 -368 Q-32 -372 -52 -412 Z", "#fbf8ee", (-60, -492, 60, -364), shade=0.14)
            + f'<path d="M-32 -482 L-22 -522 L0 -534 L22 -522 L32 -482 Z" fill="#f0c24e" stroke="{INK}" stroke-width="4.8"/>'
            + eye(-24, -438, 7.5, "swan") + eye(24, -438, 7.5, "swan")
            + f'<path d="M-22 -418 Q0 -428 22 -418 L10 -386 Q0 -378 -10 -386 Z" fill="#ee8a28" stroke="{INK}" stroke-width="4.8"/>'
        )
    elif sp == "uluka":
        head = (
            part("M-62 -404 Q-68 -476 0 -484 Q68 -476 62 -404 Q38 -362 0 -358 Q-38 -362 -62 -404 Z", "#e6cfa4", (-72, -490, 72, -354), shade=0.16)
            + f'<path d="M-46 -468 L-68 -516 L-24 -478 Z M46 -468 L68 -516 L24 -478 Z" fill="#8e6238" stroke="{INK}" stroke-width="4.8"/>'
            + f'<ellipse cx="-26" cy="-424" rx="28" ry="26" fill="#f7eed8" stroke="#9c6e3c" stroke-width="3.6"/>'
            + f'<ellipse cx="26" cy="-424" rx="28" ry="26" fill="#f7eed8" stroke="#9c6e3c" stroke-width="3.6"/>'
            + f'<circle cx="-26" cy="-426" r="14" fill="#f0b830" stroke="{INK}" stroke-width="3.8"/><circle cx="-26" cy="-426" r="6" fill="{INK}" stroke="none"/><circle cx="-29" cy="-430" r="2.5" fill="#fff8e0" stroke="none"/>'
            + f'<circle cx="26" cy="-426" r="14" fill="#f0b830" stroke="{INK}" stroke-width="3.8"/><circle cx="26" cy="-426" r="6" fill="{INK}" stroke="none"/><circle cx="23" cy="-430" r="2.5" fill="#fff8e0" stroke="none"/>'
            + f'<path d="M-12 -406 L0 -378 L12 -406 Z" fill="#d89228" stroke="{INK}" stroke-width="4.5"/>'
        )
    else:
        head = (
            part("M-48 -406 Q-52 -472 0 -480 Q52 -472 48 -406 Q30 -368 0 -364 Q-30 -368 -48 -406 Z", "#344f7a", (-56, -486, 56, -360), shade=0.18)
            + "".join(f'<path d="M{dx} -474 L{dx * 1.35:.0f} -518" stroke="{INK}" stroke-width="5"/><circle cx="{dx * 1.35:.0f}" cy="-522" r="7" fill="#2e6e58" stroke="{INK}" stroke-width="2.8"/>' for dx in (-22, -11, 0, 11, 22))
            + eye(-22, -432, 7.5, "bird") + eye(22, -432, 7.5, "bird")
            + f'<path d="M-16 -414 L0 -376 L16 -414 Z" fill="#ecc458" stroke="{INK}" stroke-width="4.8"/>'
        )

    bank_roll = float(kin.get("bank_roll", (6.5 if is_low_glide else (2.0 if is_water else 4.2)) * math.sin(w)))
    head_roll_f = bank_roll * 0.14 if sp == "uluka" else bank_roll  # Gyroscopic owl head stabilization in front view
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({bank_roll:.2f} 0 -300)">{back_extra}{wings}{talons}{body_u}{chest}</g>'
    fg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({head_roll_f:.2f} 0 -424)">{head}</g>'
    seat_x, seat_y = _rot_pt(0.0, -372.0 + body_dy, 0.0, -300.0 + body_dy, bank_roll)

    fx_front_b = ""
    if sp == "hamsa" and is_water:
        fx_front_b = _hamsa_lotus_water_ripples(p, view="front", y_water=-112.0, full=True)
    elif sp == "hamsa" and is_takeoff:
        fx_front_b = _hamsa_takeoff_spray(p, view="front", y_base=-118.0)

    fx_back = ""
    if wind and not is_strut and not is_fan:
        fx_back = (
            _avian_wind_trails(p, kin, view="front", species=sp, y_base=-304.0 + body_dy, intensity=fspec["wind_intensity"], bank_roll=bank_roll)
            + _wingtip_vortices(p, kin, y_base=-304.0 + body_dy, intensity=fspec["wind_intensity"] * 0.85, accent=acc, bilateral=True)
        )

    lift_frac = 0.08 if (is_water or is_strut or is_fan) else max(0.0, min(1.0, 0.55 + (-kin["body_dy"]) / 90.0))
    gsh = "" if (sp == "hamsa" and is_water) else (_dynamic_shadow(0, 14, 196, 20, lift_frac=lift_frac) if shadow else "")
    return AnimatedMount(
        sp,
        svg_body,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=fx_front_b,
        fg_body=fg_body,
        phase=p,
        mode=mode,
        pitch=0.0,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )


# ---------------------------------------------------------------------------
# True 3/4-View Perspective Adapters (Quadruped & Avian)
# ---------------------------------------------------------------------------
def _apply_three_quarter_quad(mt, sp, phase, gait_name):
    """Turn a side-view quadruped/aquatic mount into a dynamic 3/4 perspective with phase-coupled
    weight-transfer shoulder sway, banking tilt, aligned fx_back/fx_front, and exact skewY-compensated saddle anchor."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    sp_l = str(sp or "").lower().strip()
    is_kurma = sp_l in ("kurma", "tortoise", "turtle")
    is_heavy = sp_l in ("nandi", "airavata", "mahisha", "kurma", "tortoise", "turtle")
    is_charge = str(gait_name or "").lower().strip() in ("charge", "horn_charge", "ram_charge", "tusk_charge", "gallop", "bounding_leap")
    sx_f = (0.85 if is_kurma else (0.82 if is_heavy else 0.84)) + (0.014 if is_kurma else (0.032 if is_charge else 0.022)) * math.sin(w)
    skew_y = (-1.6 if is_kurma else (-3.2 if is_charge else -2.2)) + (0.85 if is_kurma else (1.65 if is_heavy else 1.35)) * math.sin(w + 0.4)
    sway_x = (4.5 if is_kurma else (9.5 if is_heavy else 7.5)) * math.cos(w)
    mt.svg_body = f'<g transform="translate({sway_x:.1f} 0) scale({sx_f:.3f} 1.0) skewY({skew_y:.2f})">{mt.svg_body}</g>'
    if mt.fx_back:
        mt.fx_back = f'<g transform="translate({sway_x * 0.45:.1f} 0) scale({sx_f:.3f} 1.0)">{mt.fx_back}</g>'
    if mt.fx_front:
        mt.fx_front = f'<g transform="translate({sway_x * 0.5:.1f} 0) scale({sx_f:.3f} 1.0)">{mt.fx_front}</g>'
    if mt.ground_shadow:
        mt.ground_shadow = f'<g transform="translate({sway_x * 0.4:.1f} 0) scale({sx_f:.3f} 1.12)">{mt.ground_shadow}</g>'
    # Exact SVG transform of seat under translate(sway_x 0) scale(sx_f 1.0) skewY(skew_y)
    new_sx = mt.seat[0] * sx_f + sway_x
    new_sy = mt.seat[1] + mt.seat[0] * math.tan(math.radians(skew_y))
    mt.seat = (new_sx, new_sy)
    mt.bank_roll = skew_y * 0.85
    return mt


def _apply_three_quarter_bird(mt, sp, phase, mode):
    """Turn a side-view avian vahana into a dynamic 3/4 banking flight perspective with wingbeat roll,
    Mayura 3/4 angled tail-fan flourish, Hamsa 3/4 lotus wake, and exact skewY-compensated saddle anchor."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    m_low = str(mode or "").lower().strip()
    is_low_g = m_low in ("low_glide", "swoop", "dive_strike", "aerial_lance")
    is_fan = m_low in ("tail_fan", "tail_flourish")
    base_bank = _safe_num(getattr(mt, "bank_roll", 0.0), 0.0)
    sx_f = 0.86 + 0.028 * math.cos(w)
    skew_y = (-4.6 if is_low_g else -3.2) + (2.2 if is_low_g else 1.5) * math.sin(w - 0.35) + max(-3.5, min(3.5, base_bank * 0.28))

    extra_3q_back = ""
    if sp in ("peacock", "mayura"):
        # Radiant 3/4 perspective angled upper tail-fan ocelli peeking behind Mayura's far shoulder!
        n_oc = 7 if is_fan else 5
        for i in range(n_oc):
            ang = math.radians(-156.0 + i * (15.5 if is_fan else 13.5) + 2.8 * math.sin(w * 2.0 - i * 0.6))
            L = (290.0 if is_fan else 258.0) + 18.0 * math.cos(i)
            ex = -72.0 + L * math.cos(ang)
            ey = -252.0 + mt.bob + L * math.sin(ang)
            oc_rot = math.degrees(ang) + 90.0
            extra_3q_back += (
                f'<path d="M-72 {-252.0 + mt.bob:.0f} L{ex:.0f} {ey:.0f}" stroke="#265846" stroke-width="6.5" stroke-linecap="round"/>'
                f'<path d="M-72 {-252.0 + mt.bob:.0f} L{ex:.0f} {ey:.0f}" stroke="#d8b246" stroke-width="2.2" stroke-dasharray="6 7"/>'
                f'<g transform="translate({ex:.0f} {ey:.0f}) rotate({oc_rot:.1f}) scale(0.50)">'
                f'<ellipse rx="34" ry="44" fill="#2e6e58" stroke="{INK}" stroke-width="5"/>'
                f'<ellipse rx="22" ry="30" fill="#dca434" stroke="{INK}" stroke-width="3"/>'
                f'<ellipse rx="15" ry="22" fill="#344f7a" stroke="{INK}" stroke-width="2.5"/>'
                f'<ellipse rx="8" ry="11" fill="#1c2754" stroke="none"/>'
                f'<circle cx="-3" cy="-5" r="3.4" fill="#98c2b2" stroke="none"/></g>'
            )

    bank_buoy_dy = (-11.5 if is_low_g else -8.0) * (0.76 * math.sin(w - 0.35) + 0.24 * math.sin(2.0 * w - 0.60))
    mt.svg_body = f'<g transform="translate(0 {bank_buoy_dy:.1f})">{extra_3q_back}<g transform="scale({sx_f:.3f} 1.0) skewY({skew_y:.2f})">{mt.svg_body}</g></g>'
    if mt.fx_back:
        mt.fx_back = f'<g transform="translate(0 {bank_buoy_dy * 0.6:.1f}) scale({sx_f:.3f} 1.0)">{mt.fx_back}</g>'
    if mt.fx_front:
        mt.fx_front = f'<g transform="translate(0 {bank_buoy_dy * 0.6:.1f}) scale({sx_f:.3f} 1.0)">{mt.fx_front}</g>'
    new_sx = mt.seat[0] * sx_f
    new_sy = mt.seat[1] + mt.seat[0] * math.tan(math.radians(skew_y)) + bank_buoy_dy
    mt.seat = (new_sx, new_sy)
    mt.bob = _safe_num(mt.bob, 0.0) + bank_buoy_dy
    mt.bank_roll = skew_y * 0.92
    return mt


# ---------------------------------------------------------------------------
# Pushpaka-Style Aerial Vahana Views (aerial_34, bird_eye, high_bank_soar)
# Garuda, Hamsa, Mayura, Uluka & Cloud-Walking Airavata (Strict Crayon Palette)
# ---------------------------------------------------------------------------
_AERIAL_SPECIES_PALETTES = {
    "garuda": dict(
        pri="#b42c1c",
        sec="#de4e28",
        cov="#ebb028",
        cov_hi="#f6d47a",
        cov_dk="#9c6414",
        far_pri="#882216",
        far_sec="#b23a20",
        far_cov="#c4861c",
        rim="#fdf0be",
        contrail_accent="#eab952",
        saddle="#b82e2e",
        saddle_trim="#f0c24e",
    ),
    "hamsa": dict(
        pri="#ede6d4",
        sec="#f4efe0",
        cov="#faf4e4",
        cov_hi="#fdf6e4",
        cov_dk="#cfc4aa",
        far_pri="#d8ceb8",
        far_sec="#e4dcc8",
        far_cov="#ece5d4",
        rim="#fdf4d6",
        contrail_accent="#e8c474",
        saddle="#b82e2e",
        saddle_trim="#f0c24e",
    ),
    "peacock": dict(
        pri="#2a446c",
        sec="#2e6e58",
        cov="#344f7a",
        cov_hi="#4e749c",
        cov_dk="#22385a",
        far_pri="#203452",
        far_sec="#245646",
        far_cov="#284064",
        rim="#f2d688",
        contrail_accent="#dfb958",
        saddle="#b83428",
        saddle_trim="#f0c24e",
    ),
    "uluka": dict(
        pri="#946438",
        sec="#be8e56",
        cov="#d4ad74",
        cov_hi="#e8cfa0",
        cov_dk="#78502c",
        far_pri="#744e2c",
        far_sec="#986c42",
        far_cov="#b28652",
        rim="#f6e6c4",
        contrail_accent="#dca84e",
        saddle="#a82e34",
        saddle_trim="#f0c24e",
    ),
}


def _cumulus_bank_svg(cx, cy, width=420.0, height=78.0, fill="#f4e8d0", shade="#dcc5a2", rim="#fdf0be", gold_rim="#f6d47a", stroke="#6e4c2e", opacity=0.92):
    """Unified organic billowing Pushpaka-style cumulus cloud bank (zero pancake ellipses!)."""
    hw = width * 0.5
    h = height
    # Smooth 5-lobe billowing cumulus silhouette with soft flat-curved base
    d = (
        f"M{cx - hw:.0f} {cy + h * 0.24:.0f} "
        f"C{cx - hw - 18:.0f} {cy - h * 0.16:.0f} {cx - hw * 0.72:.0f} {cy - h * 0.62:.0f} {cx - hw * 0.44:.0f} {cy - h * 0.42:.0f} "
        f"C{cx - hw * 0.34:.0f} {cy - h * 0.96:.0f} {cx - hw * 0.04:.0f} {cy - h * 1.05:.0f} {cx + hw * 0.08:.0f} {cy - h * 0.56:.0f} "
        f"C{cx + hw * 0.26:.0f} {cy - h * 0.98:.0f} {cx + hw * 0.64:.0f} {cy - h * 0.82:.0f} {cx + hw * 0.68:.0f} {cy - h * 0.32:.0f} "
        f"C{cx + hw * 0.96:.0f} {cy - h * 0.42:.0f} {cx + hw + 18:.0f} {cy + h * 0.06:.0f} {cx + hw * 0.90:.0f} {cy + h * 0.28:.0f} "
        f"Q{cx + hw * 0.35:.0f} {cy + h * 0.48:.0f} {cx:.0f} {cy + h * 0.38:.0f} "
        f"Q{cx - hw * 0.45:.0f} {cy + h * 0.50:.0f} {cx - hw:.0f} {cy + h * 0.24:.0f} Z"
    )
    belly = (
        f"M{cx - hw * 0.88:.0f} {cy + h * 0.16:.0f} "
        f"Q{cx - hw * 0.30:.0f} {cy - h * 0.04:.0f} {cx + hw * 0.22:.0f} {cy + h * 0.08:.0f} "
        f"Q{cx + hw * 0.66:.0f} {cy - h * 0.06:.0f} {cx + hw * 0.84:.0f} {cy + h * 0.20:.0f} "
        f"Q{cx + hw * 0.28:.0f} {cy + h * 0.40:.0f} {cx - hw * 0.88:.0f} {cy + h * 0.16:.0f} Z"
    )
    rim_top = (
        f"M{cx - hw * 0.78:.0f} {cy - h * 0.28:.0f} "
        f"C{cx - hw * 0.58:.0f} {cy - h * 0.56:.0f} {cx - hw * 0.42:.0f} {cy - h * 0.42:.0f} {cx - hw * 0.34:.0f} {cy - h * 0.68:.0f} "
        f"C{cx - hw * 0.20:.0f} {cy - h * 0.94:.0f} {cx + hw * 0.02:.0f} {cy - h * 0.88:.0f} {cx + hw * 0.10:.0f} {cy - h * 0.56:.0f} "
        f"C{cx + hw * 0.28:.0f} {cy - h * 0.88:.0f} {cx + hw * 0.56:.0f} {cy - h * 0.72:.0f} {cx + hw * 0.66:.0f} {cy - h * 0.34:.0f}"
    )
    # Pushpaka decorative golden cloud-scroll curl at trailing edge
    scroll_d = (
        f"M{cx - hw * 0.68:.0f} {cy + h * 0.18:.0f} "
        f"C{cx - hw * 0.92:.0f} {cy + h * 0.10:.0f} {cx - hw * 0.96:.0f} {cy - h * 0.14:.0f} {cx - hw * 0.78:.0f} {cy - h * 0.12:.0f}"
    )
    return (
        f'<g opacity="{opacity:.2f}">'
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="{belly}" fill="{shade}" stroke="none" opacity="0.62"/>'
        f'<path d="{rim_top}" fill="none" stroke="{rim}" stroke-width="5.2" stroke-linecap="round" opacity="0.90"/>'
        f'<path d="{rim_top}" fill="none" stroke="{gold_rim}" stroke-width="2.2" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{scroll_d}" fill="none" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round" opacity="0.52"/>'
        f'</g>'
    )


def _aerial_cloud_deck(
    phase,
    view="aerial_34",
    y_deck=-52.0,
    bank_deg=0.0,
    layer="back",
    lift_frac=0.5,
    species="garuda",
):
    """Multi-tiered Pushpaka-style sunlit golden cumulus cloud-deck beneath an aerial vahana.
    Strictly warm grainy Shin-chan crayon palette (0 pure black/white, 0 neon, 0 cold cyan)."""
    p = _safe_phase(phase, 0.0)
    y_d = _safe_num(y_deck, -52.0)
    b_deg = max(-28.0, min(28.0, _safe_num(bank_deg, 0.0)))
    lf = max(0.0, min(1.0, _safe_num(lift_frac, 0.5)))
    v = _norm_view(view)
    scroll = (p * 190.0) % 190.0
    tilt_k = 0.62 if v == "high_bank_soar" else (0.30 if v == "aerial_34" else 0.18)
    deck_rot = -b_deg * tilt_k

    if layer == "front":
        # Soft sunlit foreground cloud-wisp veil drifting beneath the wingtips
        ox = 70.0 - ((scroll * 1.15) % 190.0)
        return (
            f'<g transform="rotate({deck_rot:.1f} 0 {y_d:.0f})">'
            + _cumulus_bank_svg(
                ox - 110.0, y_d + 54.0, width=270.0, height=44.0,
                fill="#faf2dc", shade="#e8d8bc", rim="#fdf0be", gold_rim="#f6d47a",
                stroke="#7a5838", opacity=0.64,
            )
            + _cumulus_bank_svg(
                ox + 185.0, y_d + 60.0, width=230.0, height=38.0,
                fill="#f6ebd4", shade="#e4d0b0", rim="#fdf0be", gold_rim="#eab952",
                stroke="#7a5838", opacity=0.56,
            )
            + '</g>'
        )

    # Back layer: 2-tier billowing Pushpaka golden cumulus cloud-deck + soft aerial cast shadow
    far_x = -((scroll * 0.55) % 190.0)
    mid_x = -((scroll * 0.95) % 190.0)
    out = [f'<g transform="rotate({deck_rot:.1f} 0 {y_d:.0f})">']
    # Distant warm ochre-cream cloud ridge
    out.append(_cumulus_bank_svg(
        far_x - 165.0, y_d - 16.0, width=360.0, height=62.0,
        fill="#ead8ba", shade="#d4bc98", rim="#f8e8c2", gold_rim="#eab952",
        stroke="#7a5a3a", opacity=0.72,
    ))
    out.append(_cumulus_bank_svg(
        far_x + 210.0, y_d - 22.0, width=340.0, height=58.0,
        fill="#ead8ba", shade="#d4bc98", rim="#f8e8c2", gold_rim="#eab952",
        stroke="#7a5a3a", opacity=0.72,
    ))
    # Main sunlit golden-cream cumulus deck
    out.append(_cumulus_bank_svg(
        mid_x - 115.0, y_d + 22.0, width=385.0, height=74.0,
        fill="#f4e8d0", shade="#dcc5a2", rim="#fdf0be", gold_rim="#f6d47a",
        stroke="#5a3a22", opacity=0.90,
    ))
    out.append(_cumulus_bank_svg(
        mid_x + 225.0, y_d + 18.0, width=365.0, height=70.0,
        fill="#f4e8d0", shade="#dcc5a2", rim="#fdf0be", gold_rim="#f6d47a",
        stroke="#5a3a22", opacity=0.90,
    ))
    # Soft floating aerial shadow projected down onto the sunlit cloud deck
    sh_rx = (160.0 if v == "bird_eye" else 138.0) * (1.0 - 0.16 * lf)
    sh_ry = (38.0 if v == "bird_eye" else 22.0) * (1.0 - 0.14 * lf)
    sh_dx = 14.0 + b_deg * 1.4
    out.append(
        f'<ellipse cx="{sh_dx:.0f}" cy="{y_d + 18:.0f}" rx="{sh_rx:.0f}" ry="{sh_ry:.0f}" '
        f'fill="#7a5e48" opacity="{0.20 - 0.04 * lf:.3f}" stroke="none"/>'
    )
    out.append("</g>")
    return "".join(out)


def _airavata_cloud_walk_deck(phase, view="aerial_34", impacts=None, layer="back"):
    """Luminous billowing golden cumulus cloud-bridge beneath Airavata's feet for aerial cloud-walking,
    plus phase-synced golden cloud-puff footstep bursts around stepping ankles."""
    p = _safe_phase(phase, 0.0)
    v = _norm_view(view)
    scroll = (p * 150.0) % 150.0
    w = 2.0 * math.pi * p

    if layer == "back":
        out = ['<g>']
        # Soft sunlit golden sky rays fanning beneath the cloud-bridge
        for r_idx in range(-2, 3):
            rx = r_idx * 135.0 + 16.0 * math.sin(w + r_idx)
            out.append(
                f'<path d="M{rx - 24:.0f} 6 L{rx + 28:.0f} 6 L{rx + 66:.0f} 96 L{rx - 54:.0f} 96 Z" '
                f'fill="#f6d47a" opacity="0.18" stroke="none"/>'
            )
        # Lush multi-tiered billowing golden cumulus cloud-bridge right beneath Airavata's 4 feet
        out.append(_cumulus_bank_svg(
            -180.0 - scroll * 0.55 + 75.0, 4.0, width=410.0, height=84.0,
            fill="#f4e6ca", shade="#d8be98", rim="#fdf0be", gold_rim="#f6d47a",
            stroke="#5a3a22", opacity=0.94,
        ))
        out.append(_cumulus_bank_svg(
            185.0 - scroll * 0.55 + 75.0, 0.0, width=420.0, height=88.0,
            fill="#f4e6ca", shade="#d8be98", rim="#fdf0be", gold_rim="#f6d47a",
            stroke="#5a3a22", opacity=0.94,
        ))
        # Warm golden contact shadow under Airavata's belly on the clouds
        out.append(
            f'<ellipse cx="6" cy="6" rx="{290 if v == "bird_eye" else 265}" ry="24" '
            f'fill="#9a7248" opacity="0.22" stroke="none"/>'
        )
        out.append("</g>")
        return "".join(out)

    # Front layer: billowing foreground golden cumulus pillows overlapping ankles + footstep cloud-puffs!
    out = ['<g>']
    out.append(_cumulus_bank_svg(
        -125.0 - scroll * 0.85 + 70.0, 32.0, width=330.0, height=56.0,
        fill="#faf2dc", shade="#e4cfa8", rim="#fdf0be", gold_rim="#f6d47a",
        stroke="#6e4b2c", opacity=0.88,
    ))
    out.append(_cumulus_bank_svg(
        175.0 - scroll * 0.85 + 70.0, 28.0, width=320.0, height=54.0,
        fill="#faf2dc", shade="#e4cfa8", rim="#fdf0be", gold_rim="#f6d47a",
        stroke="#6e4b2c", opacity=0.88,
    ))
    # Footstep golden cloud-puff bursts synced to Airavata's leg impacts
    for fx, imp, is_far in (impacts or []):
        t = max(0.0, min(1.0, _safe_num(imp, 0.0)))
        op = max(0.0, (1.0 - t) * (0.58 if is_far else 0.88))
        if op <= 0.04:
            continue
        r_b = 20.0 + 30.0 * t
        out.append(
            f'<g opacity="{op:.3f}">'
            f'<path d="M{fx - 36 - 24 * t:.0f} {2 - 12 * t:.0f} Q{fx - 22 - 18 * t:.0f} {-22 - 20 * t:.0f} '
            f'{fx - 2 - 12 * t:.0f} {-8 - 14 * t:.0f} Q{fx + 14 + 14 * t:.0f} {-24 - 22 * t:.0f} '
            f'{fx + 34 + 22 * t:.0f} {0 - 10 * t:.0f} Z" fill="#faf2dc" stroke="#b88c48" stroke-width="2.4"/>'
            f'<circle cx="{fx - 14 - 28 * t:.0f}" cy="{-24 - 22 * t:.0f}" r="{4.4 * (1.0 - 0.45 * t):.1f}" fill="#fdf0be" stroke="none"/>'
            f'<circle cx="{fx + 20 + 26 * t:.0f}" cy="{-20 - 18 * t:.0f}" r="{3.8 * (1.0 - 0.45 * t):.1f}" fill="#f6d47a" stroke="none"/>'
            f'</g>'
        )
    out.append("</g>")
    return "".join(out)


def _aerial_wind_contrails(
    phase,
    kin,
    view="aerial_34",
    species="garuda",
    tip_pts=None,
    bank_deg=0.0,
    intensity=1.0,
):
    """Crisp Pushpaka-style sweeping curved wingtip contrails & warm golden slipstream ribbons.
    Strictly warm crayon parchment/gold/amber (zero pure white, zero cold cyan)."""
    inten = max(0.0, _safe_num(intensity, 1.0))
    if inten <= 0.05:
        return ""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    v = _norm_view(view)
    b_deg = max(-28.0, min(28.0, _safe_num(bank_deg, 0.0)))
    pal = _AERIAL_SPECIES_PALETTES.get(species, _AERIAL_SPECIES_PALETTES["garuda"])
    accent = pal["contrail_accent"]
    dash_off = -(p * 210.0)
    down = _safe_num((kin or {}).get("downstroke", 0.5), 0.5)
    op_core = min(0.90, (0.64 + 0.22 * down) * inten)
    op_gold = min(0.84, (0.54 + 0.22 * down) * inten)

    if not tip_pts:
        if v == "bird_eye":
            tip_pts = [(-310.0, -355.0), (265.0, -210.0), (-215.0, -235.0)]
        elif v == "high_bank_soar":
            tip_pts = [(-255.0, -455.0), (-150.0, -145.0), (-220.0, -248.0)]
        else:
            tip_pts = [(-265.0, -415.0), (-195.0, -205.0), (-230.0, -280.0)]

    out = ['<g fill="none" stroke-linecap="round">']
    for idx, (tx, ty) in enumerate(tip_pts):
        tx = _safe_num(tx, -240.0)
        ty = _safe_num(ty, -300.0)
        span_len = (285.0 if idx < 2 else 225.0) * (0.92 + 0.14 * inten)
        wave = (22.0 if idx < 2 else 14.0) * math.sin(w * 2.0 - idx * 1.1)
        slope_y = (-b_deg * 2.35) if v == "high_bank_soar" else (-30.0 if v == "bird_eye" else 24.0)
        c1x = tx - span_len * 0.34
        c1y = ty + slope_y * 0.28 + wave + (18.0 if idx == 0 else -14.0)
        c2x = tx - span_len * 0.72
        c2y = ty + slope_y * 0.76 - wave * 0.75 + (-14.0 if idx == 0 else 16.0)
        ex = tx - span_len
        ey = ty + slope_y + wave * 0.35
        d = f"M{tx:.0f} {ty:.0f} C{c1x:.0f} {c1y:.0f} {c2x:.0f} {c2y:.0f} {ex:.0f} {ey:.0f}"
        # Outer warm golden slipstream ribbon
        out.append(
            f'<path d="{d}" stroke="{accent}" stroke-width="{9.5 if idx < 2 else 6.4:.1f}" '
            f'opacity="{op_gold * 0.46:.3f}"/>'
        )
        # Crisp warm parchment contrail core
        out.append(
            f'<path d="{d}" stroke="#faf2dc" stroke-width="{4.6 if idx < 2 else 3.2:.1f}" '
            f'opacity="{op_core:.3f}"/>'
        )
        # Animated speed dashes streaming along contrail
        out.append(
            f'<path d="{d}" stroke="#fdf0be" stroke-width="{2.8 if idx < 2 else 2.2:.1f}" '
            f'stroke-dasharray="42 20 16 24" stroke-dashoffset="{dash_off - idx * 36:.1f}" '
            f'opacity="{min(0.94, op_core + 0.08):.3f}"/>'
        )
        # Sunlit aerial motes trailing along contrail arc
        for m_i in (0.28, 0.68):
            t_m = (p + idx * 0.27 + m_i) % 1.0
            mx = tx - span_len * t_m
            my = ty + slope_y * t_m + wave * 0.4 * math.sin(math.pi * t_m)
            out.append(
                f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{4.0 if idx < 2 else 3.0:.1f}" '
                f'fill="#fdf0be" stroke="none" opacity="{op_gold * (1.0 - 0.5 * t_m):.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _aero_flex_feather(x, y, ang_deg, length, width, fill_col, rim_col, flex_amt=0.18, slot_tip=False):
    """Lush rounded crayon feather with smooth aerodynamic primary-tip aero-flex curvature,
    warm rachis shaft, and sunlit leading-edge rim highlight (zero spiky needle tips!)."""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)
    nx, ny = -sa, -ca
    L = max(24.0, float(length))
    W = max(12.0, float(width))
    # Smooth upward/aft aerodynamic camber flex across outer half
    flex_mid = flex_amt * 0.30 * L
    flex_tip = flex_amt * L
    tip_x = x + L * ca + flex_tip * nx
    tip_y = y - L * sa + flex_tip * ny
    mid_x = x + 0.55 * L * ca + flex_mid * nx
    mid_y = y - 0.55 * L * sa + flex_mid * ny
    w_tip = W * (0.44 if slot_tip else 0.54)
    lead_c1x = x + 0.32 * L * ca + (W * 0.62 + flex_mid * 0.42) * nx
    lead_c1y = y - 0.32 * L * sa + (W * 0.62 + flex_mid * 0.42) * ny
    lead_c2x = x + 0.86 * L * ca + (w_tip + flex_tip * 0.86) * nx
    lead_c2y = y - 0.86 * L * sa + (w_tip + flex_tip * 0.86) * ny
    trail_c1x = x + 0.86 * L * ca + (-w_tip * 0.82 + flex_tip * 0.82) * nx
    trail_c1y = y - 0.86 * L * sa + (-w_tip * 0.82 + flex_tip * 0.82) * ny
    trail_c2x = x + 0.34 * L * ca + (-W * 0.56 + flex_mid * 0.28) * nx
    trail_c2y = y - 0.34 * L * sa + (-W * 0.56 + flex_mid * 0.28) * ny
    d = (
        f"M{x:.1f} {y:.1f} C{lead_c1x:.1f} {lead_c1y:.1f} {lead_c2x:.1f} {lead_c2y:.1f} {tip_x:.1f} {tip_y:.1f} "
        f"C{trail_c1x:.1f} {trail_c1y:.1f} {trail_c2x:.1f} {trail_c2y:.1f} {x:.1f} {y:.1f} Z"
    )
    rachis = f"M{x + 8 * ca:.1f} {y - 8 * sa:.1f} Q{mid_x:.1f} {mid_y:.1f} {tip_x - 10 * ca:.1f} {tip_y + 10 * sa:.1f}"
    rim_d = f"M{x + 14 * ca:.1f} {y - 14 * sa:.1f} C{lead_c1x:.1f} {lead_c1y:.1f} {lead_c2x:.1f} {lead_c2y:.1f} {tip_x:.1f} {tip_y:.1f}"
    return (
        f'<path d="{d}" fill="{fill_col}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="{rim_d}" fill="none" stroke="{rim_col}" stroke-width="3.0" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="{rachis}" fill="none" stroke="{INK}" stroke-width="1.8" opacity="0.32"/>'
    ), (tip_x, tip_y)


def _aerial_dorsal_wing(
    ox,
    oy,
    side_sign,
    kin,
    pal,
    span_x=310.0,
    span_y=120.0,
    sweep_deg=-14.0,
    flex_boost=1.0,
    far=False,
    n_pri=7,
    n_sec=5,
):
    """Pushpaka-style 2.5D foreshortened aerial dorsal wing with lush rounded aero-flexed primaries,
    broad overlapping secondary plume fan, sculpted 3-tier wing-back covert scallops, and sunlit rim.
    Returns (svg_str, outer_tip_world_pt)."""
    sg = 1.0 if side_sign >= 0 else -1.0
    elev = _safe_num(kin.get("elev", 0.25), 0.25)
    elev_outer = _safe_num(kin.get("elev_outer", elev), elev)
    down = _safe_num(kin.get("downstroke", 0.5), 0.5)
    tip_lag = _safe_num(kin.get("tip_lag", 0.0), 0.0)
    slot_sep = _safe_num(kin.get("slot_sep", 0.6), 0.6)

    c_pri = pal["far_pri"] if far else pal["pri"]
    c_sec = pal["far_sec"] if far else pal["sec"]
    c_cov = pal["far_cov"] if far else pal["cov"]
    c_hi = pal["cov_hi"]
    c_dk = pal["cov_dk"]
    c_rim = pal["rim"]
    sc_u = span_x / 300.0

    el_x = sg * span_x * 0.44
    el_y = -span_y * (0.42 + 0.34 * elev)
    wr_x = sg * span_x * (0.86 + 0.06 * down)
    wr_y = -span_y * (0.88 + 0.40 * elev_outer)

    q = []
    outer_tip = (ox + wr_x, oy + wr_y)

    # Lush overlapping secondary plume bed sweeping aft from shoulder -> elbow -> wrist
    for i in range(n_sec):
        frac = (i + 0.25) / (n_sec + 0.25)
        fx = el_x * (1.0 - frac) + wr_x * frac * 0.84
        fy = el_y * (1.0 - frac) + wr_y * frac * 0.84
        ang = (216.0 - i * 8.0 + sweep_deg * 0.45) if sg < 0 else (-36.0 + i * 8.0 - sweep_deg * 0.45)
        f_len = (138.0 + 20.0 * frac) * sc_u
        f_svg, _ = _aero_flex_feather(
            fx, fy, ang, f_len, 32.0 * sc_u, c_sec, c_rim,
            flex_amt=(0.08 + 0.07 * down) * flex_boost * (1.0 if sg > 0 else -1.0),
            slot_tip=False,
        )
        q.append(f_svg)

    # Broad slotted primary feathers fanning from wrist with smooth upward/aft aero-flex
    for i in range(n_pri):
        frac = i / max(1, n_pri - 1)
        tip_w = (1.0 - frac) ** 1.15
        fx = wr_x * (1.0 - 0.26 * frac)
        fy = wr_y * (1.0 - 0.20 * frac) + 8.0 * frac
        fan_spread = 9.0 + 3.4 * slot_sep
        if sg < 0:
            ang = 158.0 + sweep_deg + i * fan_spread - 10.0 * tip_lag * tip_w
        else:
            ang = 22.0 - sweep_deg - i * fan_spread + 10.0 * tip_lag * tip_w
        f_len = (176.0 - i * 11.0) * sc_u * (0.94 + 0.14 * down)
        f_w = (30.0 - i * 1.1) * sc_u
        flex_val = (0.14 + 0.18 * down + 0.12 * tip_lag) * tip_w * flex_boost * (1.0 if sg > 0 else -1.0)
        f_svg, t_pt = _aero_flex_feather(
            fx, fy, ang, f_len, max(16.0 * sc_u, f_w), c_pri, c_rim,
            flex_amt=flex_val,
            slot_tip=(i < 4),
        )
        q.append(f_svg)
        if i == 0:
            outer_tip = (ox + t_pt[0], oy + t_pt[1])

    # Sculpted dorsal wing-back mantle / patagium arm with rich covert scallops & sunlit leading rim
    arm_pts = [(0.0, 0.0), (el_x, el_y), (wr_x, wr_y)]
    arm_d = tube(arm_pts, [42.0 * sc_u, 34.0 * sc_u, 22.0 * sc_u])
    xs = [pt[0] for pt in arm_pts]
    ys = [pt[1] for pt in arm_pts]
    q.append(_lsh(arm_d, 5, 7, 0.20))
    q.append(part(arm_d, c_cov, (min(xs) - 44, min(ys) - 44, max(xs) + 44, max(ys) + 44), shade=0.22, light=0.40))
    for k in range(5):
        t = 0.14 + 0.19 * k
        cx = (1 - t) * (1 - t) * 0.0 + 2 * (1 - t) * t * el_x + t * t * wr_x
        cy = (1 - t) * (1 - t) * 0.0 + 2 * (1 - t) * t * el_y + t * t * wr_y
        sc_k = sc_u * (1.05 - 0.10 * k)
        q.append(
            f'<path d="M{cx - 20 * sc_k:.0f} {cy + 4 * sc_k:.0f} Q{cx:.0f} {cy + 26 * sc_k:.0f} '
            f'{cx + 20 * sc_k:.0f} {cy + 4 * sc_k:.0f}" fill="{c_hi}" stroke="{c_dk}" stroke-width="2.8" opacity="0.86"/>'
        )
    q.append(
        f'<path d="M{sg * 8:.0f} {-10:.0f} Q{el_x:.0f} {el_y - 14:.0f} {wr_x:.0f} {wr_y - 8:.0f}" '
        f'fill="none" stroke="{c_rim}" stroke-width="4.8" stroke-linecap="round" opacity="0.88"/>'
    )
    svg_out = f'<g transform="translate({ox:.1f} {oy:.1f})">{"".join(q)}</g>'
    return svg_out, outer_tip


def _birdseye_soaring_wing(
    ox,
    oy,
    side_sign,
    kin,
    pal,
    species="garuda",
    span_y=206.0,
    chord_x=108.0,
    sweep_back=46.0,
    bank_scale=1.0,
    flex_boost=1.0,
    is_low_wing=False,
):
    """True overhead bird's-eye dorsal avian wing extending perpendicular to the spine (side_sign = -1 top/port, +1 bottom/starboard).
    Features sculpted organic airfoil patagium (zero rigid stick/plank tubes!), 3-tier layered covert feather scallops,
    broad overlapping secondary flight feathers, and flexing slotted primary wingtips with aerodynamic phase lag.
    Strictly warm grainy Shin-chan crayon palette. Returns (svg_str, outer_tip_pt, mid_tip_pt)."""
    sg = -1.0 if side_sign < 0 else 1.0
    elev = _safe_num(kin.get("elev", 0.20), 0.20)
    down = _safe_num(kin.get("downstroke", 0.55), 0.55)
    tip_lag = _safe_num(kin.get("tip_lag", 0.0), 0.0)
    slot_sep = _safe_num(kin.get("slot_sep", 0.72), 0.72)

    b_sc = max(0.68, min(1.24, _safe_num(bank_scale, 1.0)))
    sy = max(110.0, _safe_num(span_y, 206.0)) * b_sc
    cx = max(64.0, _safe_num(chord_x, 108.0))
    sw = _safe_num(sweep_back, 46.0) * (1.14 if is_low_wing else 0.94)

    # Species-specific dorsal wing proportions
    if species == "uluka":
        n_pri, n_sec = 7, 7
        pri_w_base, sec_w_base = 24.5, 27.5
        lead_bow = 26.0
        tip_round = True
    elif species == "hamsa":
        n_pri, n_sec = 6, 6
        pri_w_base, sec_w_base = 22.0, 26.0
        lead_bow = 20.0
        tip_round = False
    elif species == "peacock":
        n_pri, n_sec = 6, 6
        pri_w_base, sec_w_base = 23.0, 26.5
        lead_bow = 24.0
        tip_round = True
    else:  # garuda
        n_pri, n_sec = 7, 6
        pri_w_base, sec_w_base = 24.0, 27.0
        lead_bow = 22.0
        tip_round = False

    c_pri = pal["far_pri"] if is_low_wing else pal["pri"]
    c_sec = pal["far_sec"] if is_low_wing else pal["sec"]
    c_cov = pal["far_cov"] if is_low_wing else pal["cov"]
    c_hi = pal["cov"] if is_low_wing else pal["cov_hi"]
    c_dk = pal["cov_dk"]
    c_rim = pal["rim"]

    # Wing skeleton anchor points in local wing space (root at 0,0; forward is +X, aft is -X, wingtip is sg*Y)
    # Subtle aerodynamic flex curves the carpal/wrist forward then sweeps the primary tips aft
    flex_aft = (12.0 + 16.0 * down + 14.0 * tip_lag) * _safe_num(flex_boost, 1.0)
    el_x = 12.0 - sw * 0.14
    el_y = sg * sy * 0.36
    wr_x = lead_bow - sw * 0.42
    wr_y = sg * sy * 0.72
    tip_anchor_x = -sw * 0.92 - flex_aft * 0.35
    tip_anchor_y = sg * sy * 0.96

    q = []

    # 1. Broad overlapping secondary flight feathers along trailing edge (shoulder -> wrist)
    for i in range(n_sec):
        t = (i + 0.35) / (n_sec + 0.15)
        bx = (1.0 - t) * (-cx * 0.12) + t * (wr_x - cx * 0.24)
        by = sg * sy * (0.12 + 0.56 * t)
        f_len = cx * (0.86 + 0.14 * math.sin(math.pi * t))
        # Sweeping aft (-X) and slightly outward (sg*Y)
        aft_ang = 180.0 + sg * (16.0 + 20.0 * t) - sg * (4.0 * down)
        # Note: _aero_flex_feather uses y - L*sin(ang), so sg=-1 (up, -Y) corresponds to positive sin(ang) (ang in 0..180)
        # Let's map carefully: for sg=-1 (top wing, -Y): angle ~ 155..125 deg (left & up); for sg=+1 (bottom wing, +Y): angle ~ 205..235 deg (left & down)
        if sg < 0:
            ang_deg = 166.0 - 28.0 * t - 4.0 * down
        else:
            ang_deg = 194.0 + 28.0 * t + 4.0 * down
        f_svg, _ = _aero_flex_feather(
            bx, by, ang_deg, f_len, sec_w_base * (0.94 + 0.10 * b_sc),
            c_sec, c_rim,
            flex_amt=(0.06 + 0.05 * down) * (-sg),
            slot_tip=False,
        )
        q.append(f_svg)
        # Uluka tawny-umber owl feather cross-barring on secondaries
        if species == "uluka":
            ar = math.radians(ang_deg)
            ca, sa = math.cos(ar), math.sin(ar)
            nx, ny = -sa, -ca
            for bar_f in (0.42, 0.72):
                px = bx + f_len * bar_f * ca
                py = by - f_len * bar_f * sa
                bw = sec_w_base * 0.42
                q.append(
                    f'<path d="M{px - bw * nx:.1f} {py - bw * ny:.1f} L{px + bw * nx:.1f} {py + bw * ny:.1f}" '
                    f'stroke="#6b4424" stroke-width="3.2" stroke-linecap="round" opacity="0.62"/>'
                )

    # 2. Flexing slotted primary feathers fanning outward from the wrist/carpal joint
    outer_tip = (ox + tip_anchor_x, oy + tip_anchor_y)
    mid_tip = (ox + wr_x - 36.0, oy + wr_y)
    fan_step = 7.4 + 2.8 * slot_sep
    for i in range(n_pri - 1, -1, -1):
        frac = i / max(1, n_pri - 1)  # 0 = leading outermost primary, 1 = innermost primary
        tip_w = (1.0 - frac) ** 1.15
        fx = wr_x * (1.0 - 0.16 * frac) - 6.0 * frac
        fy = wr_y * (1.0 - 0.18 * frac) + sg * (10.0 * (1.0 - frac))
        # Outermost primary points nearly outward-aft; inner primaries fan smoothly toward the secondaries
        lag_shift = (8.5 * tip_lag + 4.5 * elev) * tip_w
        if sg < 0:
            ang_deg = 104.0 + i * fan_step + lag_shift + (6.0 if is_low_wing else 0.0)
        else:
            ang_deg = 256.0 - i * fan_step - lag_shift - (6.0 if is_low_wing else 0.0)
        f_len = (104.0 - i * 6.5) * (0.82 + 0.24 * b_sc) * (0.96 + 0.08 * down)
        f_w = max(14.5, (pri_w_base - i * 0.85) * (1.06 if tip_round else 0.96))
        flex_val = (0.14 + 0.16 * down + 0.14 * tip_lag) * tip_w * _safe_num(flex_boost, 1.0) * (-sg)
        f_col = c_pri if i < 4 else c_sec
        f_svg, t_pt = _aero_flex_feather(
            fx, fy, ang_deg, f_len, f_w, f_col, c_rim,
            flex_amt=flex_val,
            slot_tip=(i < 4 and not tip_round),
        )
        q.append(f_svg)
        # Uluka dark barred wingtip markings
        if species == "uluka" and i < 5:
            ar = math.radians(ang_deg)
            ca, sa = math.cos(ar), math.sin(ar)
            nx, ny = -sa, -ca
            for bar_f in (0.48, 0.76):
                px = fx + f_len * bar_f * ca
                py = fy - f_len * bar_f * sa
                bw = f_w * 0.42
                q.append(
                    f'<path d="M{px - bw * nx:.1f} {py - bw * ny:.1f} L{px + bw * nx:.1f} {py + bw * ny:.1f}" '
                    f'stroke="#5c3a1e" stroke-width="3.0" stroke-linecap="round" opacity="0.68"/>'
                )
        if i == 0:
            outer_tip = (ox + t_pt[0], oy + t_pt[1])
        elif i == 2:
            mid_tip = (ox + t_pt[0], oy + t_pt[1])

    # 3. Sculpted continuous airfoil patagium / dorsal wing mantle (smooth swept leading edge, zero plank edges!)
    root_front_x, root_front_y = cx * 0.44, sg * 6.0
    root_back_x, root_back_y = -cx * 0.56, sg * 10.0
    lead_c1x, lead_c1y = cx * 0.52, sg * sy * 0.24
    lead_c2x, lead_c2y = wr_x + cx * 0.34, sg * sy * 0.56
    wrist_front_x, wrist_front_y = wr_x + 10.0, wr_y + sg * 6.0
    wrist_back_x, wrist_back_y = wr_x - cx * 0.36, wr_y - sg * 8.0
    trail_c1x, trail_c1y = el_x - cx * 0.52, sg * sy * 0.48
    trail_c2x, trail_c2y = -cx * 0.58, sg * sy * 0.24

    mantle_d = (
        f"M{root_front_x:.1f} {root_front_y:.1f} "
        f"C{lead_c1x:.1f} {lead_c1y:.1f} {lead_c2x:.1f} {lead_c2y:.1f} {wrist_front_x:.1f} {wrist_front_y:.1f} "
        f"Q{wr_x - 8.0:.1f} {wr_y + sg * 12.0:.1f} {wrist_back_x:.1f} {wrist_back_y:.1f} "
        f"C{trail_c1x:.1f} {trail_c1y:.1f} {trail_c2x:.1f} {trail_c2y:.1f} {root_back_x:.1f} {root_back_y:.1f} Z"
    )
    bbox_x0 = min(root_back_x, wrist_back_x, trail_c1x) - 16.0
    bbox_x1 = max(root_front_x, lead_c1x, lead_c2x, wrist_front_x) + 16.0
    bbox_y0 = min(0.0, wrist_front_y, wrist_back_y) - 16.0
    bbox_y1 = max(0.0, wrist_front_y, wrist_back_y) + 16.0
    q.append(_lsh(mantle_d, 4, 5, 0.16))
    q.append(part(mantle_d, c_cov, (bbox_x0, bbox_y0, bbox_x1, bbox_y1), shade=0.20, light=0.38))

    # 4. 3-Tier Layered Covert Feathers (Greater, Median, Lesser scalloped rows)
    # Tier A: Greater coverts (outer aft row along trailing edge of mantle)
    for k in range(5):
        t = 0.14 + 0.175 * k
        gx = root_back_x * (1.0 - t) + wrist_back_x * t + 14.0
        gy = sg * sy * (0.10 + 0.54 * t)
        rx = 22.0 - 1.6 * k
        ry = 14.0 * b_sc
        cov_col = "#c89642" if (species == "peacock" and not is_low_wing) else c_hi
        q.append(
            f'<path d="M{gx + rx * 0.45:.1f} {gy - sg * ry * 0.85:.1f} '
            f'Q{gx - rx:.1f} {gy:.1f} {gx + rx * 0.45:.1f} {gy + sg * ry * 0.85:.1f}" '
            f'fill="{cov_col}" stroke="{c_dk}" stroke-width="2.6" stroke-linecap="round" opacity="0.88"/>'
        )
    # Tier B: Median coverts (mid-wing overlapping row)
    for k in range(5):
        t = 0.12 + 0.175 * k
        mx = (root_front_x * 0.15 + root_back_x * 0.35) * (1.0 - t) + (wrist_front_x * 0.25 + wrist_back_x * 0.55) * t + 12.0
        my = sg * sy * (0.11 + 0.52 * t)
        rx = 18.0 - 1.2 * k
        ry = 12.0 * b_sc
        q.append(
            f'<path d="M{mx + rx * 0.40:.1f} {my - sg * ry * 0.82:.1f} '
            f'Q{mx - rx:.1f} {my:.1f} {mx + rx * 0.40:.1f} {my + sg * ry * 0.82:.1f}" '
            f'fill="{c_cov}" stroke="{c_dk}" stroke-width="2.3" stroke-linecap="round" opacity="0.82"/>'
        )
    # Tier C: Lesser / marginal coverts near leading edge
    for k in range(4):
        t = 0.16 + 0.19 * k
        lx = root_front_x * 0.65 * (1.0 - t) + wrist_front_x * 0.72 * t
        ly = sg * sy * (0.12 + 0.48 * t)
        q.append(
            f'<path d="M{lx + 6.0:.1f} {ly - sg * 9.0 * b_sc:.1f} '
            f'Q{lx - 11.0:.1f} {ly:.1f} {lx + 6.0:.1f} {ly + sg * 9.0 * b_sc:.1f}" '
            f'fill="{c_hi}" stroke="{c_dk}" stroke-width="2.0" stroke-linecap="round" opacity="0.76"/>'
        )

    # Sunlit leading-edge crayon rim highlight (stronger on raised/high wing during bank!)
    rim_op = 0.62 if is_low_wing else 0.92
    rim_w = 3.8 if is_low_wing else 5.2
    q.append(
        f'<path d="M{root_front_x - 4.0:.1f} {root_front_y + sg * 4.0:.1f} '
        f'C{lead_c1x - 4.0:.1f} {lead_c1y:.1f} {lead_c2x - 4.0:.1f} {lead_c2y:.1f} {wrist_front_x - 3.0:.1f} {wrist_front_y - sg * 2.0:.1f}" '
        f'fill="none" stroke="{c_rim}" stroke-width="{rim_w:.1f}" stroke-linecap="round" opacity="{rim_op:.2f}"/>'
    )

    svg_out = f'<g transform="translate({ox:.1f} {oy:.1f})">{"".join(q)}</g>'
    return svg_out, outer_tip, mid_tip


def _birdseye_soaring_shadow(
    canon_sp,
    bank_roll,
    ts,
    scale_top,
    scale_bot,
    lift_frac,
    body_dy,
    altitude=0.0,
):
    """Ground-projected avian soaring shadow silhouette cast below the bird's-eye vahana.
    Mirrors banking wing asymmetry, tail spread, and altitude drift in warm earthy-umber tones (0 pure black)."""
    b_deg = max(-24.0, min(24.0, _safe_num(bank_roll, 0.0)))
    lf = max(0.0, min(1.0, _safe_num(lift_frac, 0.5)))
    alt_k = max(0.0, min(1.5, _safe_num(altitude, 0.0) / 140.0))
    st = max(0.70, min(1.22, _safe_num(scale_top, 1.0)))
    sb = max(0.70, min(1.22, _safe_num(scale_bot, 1.0)))
    ts_v = max(0.75, min(1.75, _safe_num(ts, 1.15)))

    # Shadow shifts diagonally down-right with altitude & bank, and shrinks slightly higher up
    sh_sc = max(0.54, 0.70 - 0.08 * lf - 0.08 * alt_k)
    sh_dx = 54.0 + b_deg * 2.1 + alt_k * 18.0
    sh_dy = -132.0 + body_dy * 0.32 + 22.0 * lf + 16.0 * alt_k

    # Species-specific shadow proportions
    top_span = (188.0 if canon_sp == "uluka" else 208.0) * st
    bot_span = (188.0 if canon_sp == "uluka" else 208.0) * sb
    tail_len = 225.0 if canon_sp == "peacock" else (138.0 if canon_sp == "garuda" else 112.0)
    tail_w = (72.0 if canon_sp == "peacock" else 48.0) * ts_v
    neck_x = 152.0 if canon_sp == "hamsa" else (122.0 if canon_sp == "peacock" else (112.0 if canon_sp == "garuda" else 92.0))

    # Continuous sculpted bird-shaped soaring shadow path
    d = (
        f"M{neck_x:.0f} 0 "
        f"Q{neck_x * 0.65:.0f} -22 44 -28 "
        f"C54 {-top_span * 0.36:.0f} 14 {-top_span * 0.78:.0f} -48 {-top_span:.0f} "
        f"C-82 {-top_span * 0.84:.0f} -78 {-top_span * 0.42:.0f} -68 -30 "
        f"L{-tail_len:.0f} {-tail_w:.0f} "
        f"Q{-tail_len * 1.08:.0f} 0 {-tail_len:.0f} {tail_w:.0f} "
        f"L-68 30 "
        f"C-78 {bot_span * 0.42:.0f} -82 {bot_span * 0.84:.0f} -48 {bot_span:.0f} "
        f"C14 {bot_span * 0.78:.0f} 54 {bot_span * 0.36:.0f} 44 28 "
        f"Q{neck_x * 0.65:.0f} 22 {neck_x:.0f} 0 Z"
    )
    col_core = "#221a2c" if canon_sp == "uluka" else "#664a32"
    col_soft = "#32263e" if canon_sp == "uluka" else "#826244"
    op_core = max(0.16, 0.32 - 0.06 * lf)
    op_soft = max(0.08, 0.16 - 0.03 * lf)

    return (
        f'<g transform="translate({sh_dx:.1f} {sh_dy:.1f}) rotate({b_deg * 0.45:.1f}) scale({sh_sc:.3f} {sh_sc * 0.88:.3f})">'
        f'<path d="{d}" fill="{col_soft}" stroke="none" opacity="{op_soft:.3f}" transform="scale(1.09 1.09)"/>'
        f'<path d="{d}" fill="{col_core}" stroke="none" opacity="{op_core:.3f}"/>'
        f'</g>'
    )


def _birdseye_thermal_trails(
    phase,
    kin,
    canon_sp,
    tip_top,
    tip_bot,
    tail_pt,
    bank_roll,
    intensity=1.0,
):
    """Swirling thermal wind-stream trails & curved wingtip vortex ribbons for bird's-eye soaring.
    Strictly warm grainy Shin-chan crayon palette (parchment, sunlit gold, amber; 0 pure white, 0 cold cyan)."""
    inten = max(0.0, _safe_num(intensity, 1.0))
    if inten <= 0.05:
        return ""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    b_deg = max(-24.0, min(24.0, _safe_num(bank_roll, 0.0)))
    down = _safe_num((kin or {}).get("downstroke", 0.55), 0.55)

    pal = _AERIAL_SPECIES_PALETTES.get(canon_sp, _AERIAL_SPECIES_PALETTES["garuda"])
    accent = "#c89642" if canon_sp != "uluka" else "#c8a45c"
    core_col = "#f4ebd2" if canon_sp == "uluka" else "#fdf6e2"
    gold_col = "#e2bc68" if canon_sp == "uluka" else "#dca034"
    dash_off = -(p * 196.0)
    op_core = min(0.92, (0.68 + 0.20 * down) * inten)
    op_gold = min(0.86, (0.56 + 0.20 * down) * inten)

    out = ['<g fill="none" stroke-linecap="round">']

    # 1. Swirling thermal updraft spiral arcs beneath the soaring path
    th_cx = -26.0 + 18.0 * math.cos(w)
    th_cy = -238.0 + 10.0 * math.sin(w)
    for ring_i, (rx, ry, rot0, op_k) in enumerate(((215.0, 142.0, -14.0, 0.42), (168.0, 108.0, 12.0, 0.34))):
        r_ang = rot0 + p * 36.0 * (1.0 if ring_i == 0 else -1.0)
        # Open sweeping spiral arc (230 deg) so it reads as rising thermal airflow, not a static oval
        arc_d = (
            f"M{-rx * 0.85:.0f} {-ry * 0.42:.0f} "
            f"C{-rx * 0.25:.0f} {-ry * 1.08:.0f} {rx * 0.88:.0f} {-ry * 0.84:.0f} {rx * 0.92:.0f} {ry * 0.06:.0f} "
            f"C{rx * 0.96:.0f} {ry * 0.82:.0f} {rx * 0.08:.0f} {ry * 1.06:.0f} {-rx * 0.62:.0f} {ry * 0.66:.0f}"
        )
        out.append(
            f'<g transform="translate({th_cx:.0f} {th_cy:.0f}) rotate({r_ang:.1f})">'
            f'<path d="{arc_d}" stroke="{accent}" stroke-width="6.2" stroke-dasharray="95 36 42 48" '
            f'stroke-dashoffset="{dash_off - ring_i * 58:.1f}" opacity="{op_gold * op_k:.3f}"/>'
            f'<path d="{arc_d}" stroke="{core_col}" stroke-width="2.6" stroke-dasharray="62 42 28 54" '
            f'stroke-dashoffset="{dash_off * 1.15 - ring_i * 42:.1f}" opacity="{op_core * (op_k + 0.14):.3f}"/>'
            f'</g>'
        )

    # 2. Curved wingtip vortex ribbons with swirling spiral curls at trailing ends
    for idx, (pt, sg_y) in enumerate(((tip_top, -1.0), (tip_bot, 1.0), (tail_pt, 0.0))):
        tx = _safe_num(pt[0], -120.0)
        ty = _safe_num(pt[1], -238.0)
        span_len = (172.0 if idx < 2 else 140.0) * (0.90 + 0.14 * inten)
        wave = (16.0 if idx < 2 else 10.0) * math.sin(w * 2.0 - idx * 1.3)
        curve_y = (-b_deg * 1.35) - sg_y * 10.0
        c1x = tx - span_len * 0.34
        c1y = ty + curve_y * 0.30 + wave
        c2x = tx - span_len * 0.72
        c2y = ty + curve_y * 0.72 - wave * 0.75
        ex = tx - span_len
        ey = ty + curve_y + wave * 0.25
        d_rib = f"M{tx:.0f} {ty:.0f} C{c1x:.0f} {c1y:.0f} {c2x:.0f} {c2y:.0f} {ex:.0f} {ey:.0f}"
        # Outer warm golden slipstream ribbon
        out.append(
            f'<path d="{d_rib}" stroke="{accent}" stroke-width="{8.2 if idx < 2 else 5.8:.1f}" '
            f'opacity="{op_gold * 0.44:.3f}"/>'
        )
        # Crisp warm parchment contrail core
        out.append(
            f'<path d="{d_rib}" stroke="{core_col}" stroke-width="{3.8 if idx < 2 else 2.8:.1f}" '
            f'opacity="{op_core:.3f}"/>'
        )
        # Animated speed-dash highlight
        out.append(
            f'<path d="{d_rib}" stroke="{gold_col}" stroke-width="{2.4 if idx < 2 else 1.8:.1f}" '
            f'stroke-dasharray="36 18 14 22" stroke-dashoffset="{dash_off - idx * 34:.1f}" '
            f'opacity="{min(0.92, op_core + 0.06):.3f}"/>'
        )
        # Swirling vortex spiral curl at wingtip trail end (idx 0 and 1)
        if idx < 2:
            curl_dir = sg_y
            curl_d = (
                f"M{ex:.0f} {ey:.0f} "
                f"C{ex - 26:.0f} {ey + curl_dir * 6:.0f} {ex - 30:.0f} {ey - curl_dir * 24:.0f} {ex - 10:.0f} {ey - curl_dir * 24:.0f} "
                f"C{ex + 4:.0f} {ey - curl_dir * 24:.0f} {ex + 4:.0f} {ey - curl_dir * 8:.0f} {ex - 10:.0f} {ey - curl_dir * 10:.0f}"
            )
            out.append(
                f'<path d="{curl_d}" stroke="{core_col}" stroke-width="3.2" opacity="{op_core * 0.80:.3f}"/>'
            )
            out.append(
                f'<path d="{curl_d}" stroke="{gold_col}" stroke-width="1.8" opacity="{op_gold * 0.82:.3f}"/>'
            )
        # Orbiting sunlit thermal dust motes
        for m_i in (0.26, 0.66):
            t_m = (p + idx * 0.29 + m_i) % 1.0
            mx = tx - span_len * t_m
            my = ty + curve_y * t_m + wave * 0.45 * math.sin(math.pi * t_m)
            out.append(
                f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{3.6 if idx < 2 else 2.8:.1f}" '
                f'fill="{gold_col}" stroke="none" opacity="{op_gold * (1.0 - 0.45 * t_m):.3f}"/>'
            )

    out.append("</g>")
    return "".join(out)


def _build_bird_eye_aerial_frame(sp, phase, mode="soar", wind=True, shadow=False, altitude=0.0, saddle=True):
    """True Bird's-Eye / Top-Down Soaring Vahana view (view='birdseye' / 'bird_eye' / 'top_down')
    for Garuda, Hamsa, Mayura, and Uluka:
    - Full sculpted bilateral dorsal wingspan with 3-tier layered covert feathers & flexing slotted primary tips
    - Unobstructed overhead dorsal head, neck, and scalloped torso mantle
    - Fanned rudder tail-feather spread (including lush layered iridescent Mayura train)
    - Dynamic banking roll asymmetry during thermal turns
    - Ground-projected avian soaring shadow below & swirling thermal wind-stream trails
    - Optional dorsal saddle cushion with exact seat anchor lock (100% backward compatible)."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["soar"])
    is_glide = mode in ("glide", "soar", "nocturnal_glide", "low_glide", "water_glide")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    kin = dict(kin)
    if is_glide:
        kin["elev"] = 0.20 + 0.14 * math.sin(w)
        kin["elev_outer"] = 0.28 + 0.16 * math.sin(w - 0.85)
        kin["downstroke"] = 0.58 + 0.20 * math.cos(w)
        kin["slot_sep"] = 0.78 + 0.14 * math.cos(w)
        kin["tip_lag"] = 0.22 * math.sin(w - 0.75)

    canon_sp = "peacock" if sp in ("peacock", "mayura") else ("uluka" if sp in ("uluka", "owl") else sp)
    if canon_sp not in ("garuda", "hamsa", "peacock", "uluka"):
        raise ValueError(f"Unsupported bird species: {sp!r}. Expected one of {BIRD_SPECIES}")
    pal = _AERIAL_SPECIES_PALETTES.get(canon_sp, _AERIAL_SPECIES_PALETTES["garuda"])

    # Smooth thermal soaring banking roll & turn yaw
    bank_scale_amp = max(0.65, min(1.55, _safe_num(fspec.get("bank_amp", 5.8), 5.8) / 5.8))
    bank_roll = (-11.0 * math.sin(w - 0.25) - 2.6 * math.cos(2.0 * w)) * bank_scale_amp
    bank_roll = max(-18.0, min(18.0, bank_roll))
    turn_yaw = max(-10.0, min(10.0, -5.8 * math.cos(w - 0.25)))
    bank_norm = max(-1.0, min(1.0, bank_roll / 15.0))

    # Banking roll asymmetry: outside (high) wing widens & catches sunlit rim; inside (low) wing foreshortens & shades
    scale_top = 1.0 + 0.15 * bank_norm
    scale_bot = 1.0 - 0.15 * bank_norm
    low_is_top = bank_norm < -0.08
    low_is_bot = bank_norm > 0.08

    body_dy = kin["body_dy"] * 0.42 - _safe_num(altitude, 0.0)
    pitch = kin["body_pitch"] * 0.30
    cy0 = -238.0  # Centered vertically to guarantee zero border clipping across all placements

    # Species-specific wingspan & chord
    if canon_sp == "garuda":
        sp_y, ch_x, sw_b = 204.0, 108.0, 44.0
    elif canon_sp == "hamsa":
        sp_y, ch_x, sw_b = 198.0, 96.0, 52.0
    elif canon_sp == "peacock":
        sp_y, ch_x, sw_b = 186.0, 102.0, 40.0
    else:  # uluka
        sp_y, ch_x, sw_b = 196.0, 114.0, 34.0

    # Bilateral overhead dorsal wings (port/top = -1, starboard/bottom = +1)
    top_wing, tip_top, _ = _birdseye_soaring_wing(
        6.0, cy0 - 16.0, -1.0, kin, pal,
        species=canon_sp, span_y=sp_y, chord_x=ch_x, sweep_back=sw_b,
        bank_scale=scale_top, flex_boost=1.12, is_low_wing=low_is_top,
    )
    bot_wing, tip_bot, _ = _birdseye_soaring_wing(
        6.0, cy0 + 16.0, 1.0, kin, pal,
        species=canon_sp, span_y=sp_y, chord_x=ch_x, sweep_back=sw_b,
        bank_scale=scale_bot, flex_boost=1.12, is_low_wing=low_is_bot,
    )

    # Dynamic fanned tail spread + banking rudder deflection
    ts = max(0.85, min(1.70, kin["tail_spread"] + 0.12 * abs(bank_norm)))
    r_tilt = _safe_num(kin.get("rudder_tilt", 0.0), 0.0) + bank_roll * 0.72

    if canon_sp == "peacock":
        # Lush sculpted layered dorsal Mayura peacock train with emerald under-fan, scalloped plumes & shimmering ocelli
        train_parts = [f'<g transform="rotate({r_tilt * 0.35:.1f} -76 {cy0:.0f})">']
        # Soft billowing emerald-teal under-plume fan bed (connects all plumes cohesively!)
        fan_h = 104.0 * ts
        fan_d = (
            f"M-72 {cy0 - 18:.0f} "
            f"C-146 {cy0 - fan_h * 0.74:.0f} -226 {cy0 - fan_h:.0f} -268 {cy0 - fan_h * 0.68:.0f} "
            f"C-294 {cy0 - fan_h * 0.25:.0f} -294 {cy0 + fan_h * 0.25:.0f} -268 {cy0 + fan_h * 0.68:.0f} "
            f"C-226 {cy0 + fan_h:.0f} -146 {cy0 + fan_h * 0.74:.0f} -72 {cy0 + 18:.0f} Z"
        )
        train_parts.append(
            f'<path d="{fan_d}" fill="#2b6652" stroke="{INK}" stroke-width="4.0" opacity="0.88"/>'
            f'<path d="{fan_d}" fill="#3a8066" stroke="none" opacity="0.45" transform="translate(8 0) scale(0.88 0.86)"/>'
        )
        n_pl = 9
        mid = (n_pl - 1) * 0.5
        for i in range(n_pl):
            rel = (i - mid) / max(1.0, mid)  # -1..+1
            wave_pl = 3.2 * math.sin(w * 2.0 - i * 0.55)
            ang = math.radians(180.0 + rel * 28.0 * ts + wave_pl)
            L = 212.0 - 24.0 * (rel * rel) + 8.0 * math.cos(w - i * 0.4)
            ex = -74.0 + L * math.cos(ang)
            ey = cy0 - L * math.sin(ang)
            mx = (-74.0 + ex) * 0.5
            my = (cy0 + ey) * 0.5 + 8.0 * math.sin(w - i * 0.5)
            oc_rot = -math.degrees(ang) + 90.0
            # Layered golden-emerald plume shaft + feather barb glow
            train_parts.append(
                f'<path d="M-74 {cy0:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" '
                f'fill="none" stroke="#1f4e3e" stroke-width="8.5" stroke-linecap="round" opacity="0.72"/>'
                f'<path d="M-74 {cy0:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" '
                f'fill="none" stroke="#e4bc52" stroke-width="2.6" stroke-linecap="round" opacity="0.86"/>'
                f'<g transform="translate({ex:.0f} {ey:.0f}) rotate({oc_rot:.1f}) scale(0.46)">'
                f'<ellipse rx="32" ry="42" fill="#2e6e58" stroke="{INK}" stroke-width="4.8"/>'
                f'<ellipse rx="22" ry="29" fill="#dca434" stroke="{INK}" stroke-width="3.0"/>'
                f'<ellipse rx="14" ry="20" fill="#344f7a" stroke="{INK}" stroke-width="2.4"/>'
                f'<ellipse rx="7.5" ry="11" fill="#1e2d54" stroke="none"/>'
                f'<circle cx="-3" cy="-5" r="3.4" fill="#9cc2a8" stroke="none"/>'
                f'</g>'
            )
        train_parts.append("</g>")
        tail_svg = "".join(train_parts)

        # Fusiform dorsal peacock torso mantle (centered at 0, cy0)
        torso_d = blob([
            (-96, cy0), (-64, cy0 - 44), (8, cy0 - 52), (82, cy0 - 34),
            (108, cy0), (82, cy0 + 34), (8, cy0 + 52), (-64, cy0 + 44),
        ])
        body_u, bcid = U([torso_d], "#344f7a", (-104, cy0 - 58, 114, cy0 + 58), shade=0.22, light=0.38)
        mantle = cl(
            bcid,
            f'<ellipse cx="8" cy="{cy0:.0f}" rx="68" ry="30" fill="#486898" opacity="0.82" stroke="none"/>'
            + "".join(
                f'<path d="M{-42 + 26 * j} {cy0 - 16 + 16 * r:.0f} q10 8 20 0" fill="none" stroke="#22385a" stroke-width="2.6" opacity="0.65"/>'
                for r in range(3) for j in range(4)
            )
            + f'<path d="M-54 {cy0:.0f} Q12 {cy0 - 6:.0f} 78 {cy0:.0f}" fill="none" stroke="#f2d688" stroke-width="3.0" opacity="0.58"/>'
        )
        # Unobstructed overhead Mayura neck, crown & 5-stem fanned kalgi crest extending forward (+X)
        neck_head = (
            f'<g transform="translate(0 {cy0:.0f})">'
            + part("M74 -20 C116 -22 152 -16 178 -14 C194 -12 200 0 194 12 C180 18 148 20 116 20 C94 20 74 18 74 -20 Z",
                   "#344f7a", (70, -28, 206, 28), shade=0.18, light=0.38)
            # Overhead golden beak pointing forward-right
            + f'<path d="M188 -9 L226 0 L188 9 Z" fill="#ecc458" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            # Keen side-set eyes visible from dorsal top-down
            + f'<ellipse cx="176" cy="-12" rx="5.0" ry="3.4" fill="#f7eed8" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="177" cy="-12" r="2.0" fill="{INK}"/>'
            + f'<ellipse cx="176" cy="12" rx="5.0" ry="3.4" fill="#f7eed8" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="177" cy="12" r="2.0" fill="{INK}"/>'
            # Signature 5-plume kalgi crest trailing gently back over crown
            + "".join(
                f'<path d="M162 {(i - 2) * 3.5:.1f} L{136 - abs(i - 2) * 3:.0f} {(i - 2) * 9.5:.1f}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<ellipse cx="{134 - abs(i - 2) * 3:.0f}" cy="{(i - 2) * 9.5:.1f}" rx="5.2" ry="4.0" fill="#2e6e58" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="{134 - abs(i - 2) * 3:.0f}" cy="{(i - 2) * 9.5:.1f}" r="1.8" fill="#e4bc52"/>'
                for i in range(5)
            )
            + "</g>"
        )
        tail_tip_local = (-265.0, cy0)

    elif canon_sp == "hamsa":
        # Clean 5-feather fanned ivory-parchment swan tail
        tail_svg = (
            f'<g transform="rotate({r_tilt * 0.42:.1f} -84 {cy0:.0f})">'
            + "".join(
                _aero_flex_feather(
                    -82.0, cy0 + (i - 2) * 7.0, 180.0 + (i - 2) * 10.5 * ts,
                    118.0 - abs(i - 2) * 11.0, 23.0,
                    ["#e8dfc9", "#f4efe0", "#faf6ea", "#f4efe0", "#e8dfc9"][i],
                    "#fdf6e4", flex_amt=0.04 * (1 if i < 2 else -1),
                )[0]
                for i in range(5)
            )
            + "</g>"
        )
        torso_d = blob([
            (-98, cy0), (-68, cy0 - 46), (6, cy0 - 54), (82, cy0 - 36),
            (108, cy0), (82, cy0 + 36), (6, cy0 + 54), (-68, cy0 + 46),
        ])
        body_u, bcid = U([torso_d], "#f8f2e4", (-106, cy0 - 60, 114, cy0 + 60), shade=0.16, light=0.34)
        mantle = cl(
            bcid,
            f'<ellipse cx="6" cy="{cy0:.0f}" rx="68" ry="30" fill="#fdf7ea" opacity="0.88" stroke="none"/>'
            + "".join(
                f'<path d="M{-44 + 28 * j} {cy0 - 16 + 16 * r:.0f} q11 8 22 0" fill="none" stroke="#c8ba9e" stroke-width="2.4" opacity="0.65"/>'
                for r in range(3) for j in range(4)
            )
        )
        # Graceful elongated S-curved ivory swan neck, golden diadem & saffron bill pointing forward (+X)
        neck_head = (
            f'<g transform="translate(0 {cy0:.0f})">'
            + part("M72 -18 C124 -22 170 -16 206 -14 C222 -12 228 0 222 12 C206 18 164 20 124 18 C96 18 72 18 72 -18 Z",
                   "#faf5e8", (68, -26, 232, 26), shade=0.14, light=0.34)
            + f'<path d="M88 0 Q148 -5 204 0" fill="none" stroke="#fdf8ec" stroke-width="5.0" stroke-linecap="round" opacity="0.82"/>'
            # Warm saffron-orange swan bill with dark umber tip
            + f'<path d="M214 -10 L256 -5 Q262 0 256 5 L214 10 Z" fill="#ea8828" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            + f'<path d="M244 -5 L256 -4 Q261 0 256 4 L244 5 Z" fill="#4a301c" stroke="none"/>'
            # Small golden royal diadem on crown
            + f'<path d="M188 -13 L180 -22 L194 -15 L186 0 L194 15 L180 22 L188 13 Z" fill="#f0c24e" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            + f'<circle cx="192" cy="0" r="3.6" fill="#c83828" stroke="{INK}" stroke-width="1.8"/>'
            # Side-set swan eyes
            + f'<ellipse cx="206" cy="-11" rx="4.6" ry="3.2" fill="#4a301c"/>'
            + f'<circle cx="207" cy="-12" r="1.4" fill="#fdf6e4"/>'
            + f'<ellipse cx="206" cy="11" rx="4.6" ry="3.2" fill="#4a301c"/>'
            + f'<circle cx="207" cy="12" r="1.4" fill="#fdf6e4"/>'
            + "</g>"
        )
        tail_tip_local = (-196.0, cy0)

    elif canon_sp == "uluka":
        # Broad rounded barred owl rudder tail (5 overlapping tawny-umber feathers with dark cross-bars)
        tail_parts = [f'<g transform="rotate({r_tilt * 0.45:.1f} -78 {cy0:.0f})">']
        for i in range(5):
            ang_t = 180.0 + (i - 2) * 12.0 * ts
            f_len = 122.0 - abs(i - 2) * 9.0
            bx, by = -76.0, cy0 + (i - 2) * 7.5
            f_svg, _ = _aero_flex_feather(
                bx, by, ang_t, f_len, 25.0,
                ["#96663a", "#c89b62", "#e2cca2", "#c89b62", "#96663a"][i],
                "#f6e6c4", flex_amt=0.04 * (1 if i < 2 else -1),
            )
            tail_parts.append(f_svg)
            ar = math.radians(ang_t)
            ca, sa = math.cos(ar), math.sin(ar)
            nx, ny = -sa, -ca
            for bf in (0.45, 0.74):
                px = bx + f_len * bf * ca
                py = by - f_len * bf * sa
                tail_parts.append(
                    f'<path d="M{px - 9.5 * nx:.1f} {py - 9.5 * ny:.1f} L{px + 9.5 * nx:.1f} {py + 9.5 * ny:.1f}" '
                    f'stroke="#5c3a1e" stroke-width="3.0" stroke-linecap="round" opacity="0.68"/>'
                )
        tail_parts.append("</g>")
        tail_svg = "".join(tail_parts)

        torso_d = blob([
            (-92, cy0), (-64, cy0 - 48), (6, cy0 - 54), (76, cy0 - 40),
            (100, cy0), (76, cy0 + 40), (6, cy0 + 54), (-64, cy0 + 48),
        ])
        body_u, bcid = U([torso_d], "#d4ad74", (-100, cy0 - 60, 108, cy0 + 60), shade=0.22, light=0.36)
        mantle = cl(
            bcid,
            f'<ellipse cx="4" cy="{cy0:.0f}" rx="64" ry="32" fill="#e6cfa4" opacity="0.86" stroke="none"/>'
            + "".join(
                f'<path d="M{-42 + 25 * j} {cy0 - 18 + 16 * r:.0f} l10 6 l-10 6" fill="none" stroke="#7c522c" stroke-width="2.8" stroke-linecap="round" opacity="0.68"/>'
                for r in range(3) for j in range(4)
            )
        )
        # Compact broad overhead owl crown, swept warm-umber ear-tufts (plumicorns), pale facial-disc brow & amber eyes
        neck_head = (
            f'<g transform="translate(0 {cy0:.0f})">'
            + U([blob([(74, -36), (112, -44), (146, -28), (156, 0), (146, 28), (112, 44), (74, 36)])],
                "#e4cca0", (68, -50, 162, 50), shade=0.18, light=0.36)[0]
            # Pale parchment facial-disc brow halo along leading front edge
            + f'<path d="M124 -34 C146 -26 154 -10 154 0 C154 10 146 26 124 34 C132 18 134 -18 124 -34 Z" fill="#f6ecd6" stroke="#9c6e3c" stroke-width="2.8"/>'
            # Twin swept-back warm-umber ear tufts (plumicorns)
            + f'<path d="M116 -34 L82 -52 L102 -26 Z" fill="#7c522c" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            + f'<path d="M116 34 L82 52 L102 26 Z" fill="#7c522c" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            # Peeking golden-amber owl eyes at leading brow
            + f'<ellipse cx="144" cy="-16" rx="6.2" ry="5.0" fill="#f0b830" stroke="{INK}" stroke-width="2.6"/>'
            + f'<circle cx="146" cy="-16" r="2.4" fill="{INK}"/>'
            + f'<ellipse cx="144" cy="16" rx="6.2" ry="5.0" fill="#f0b830" stroke="{INK}" stroke-width="2.6"/>'
            + f'<circle cx="146" cy="16" r="2.4" fill="{INK}"/>'
            # Short hooked ochre beak
            + f'<path d="M150 -8 L174 0 L150 8 Z" fill="#d89228" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            + "</g>"
        )
        tail_tip_local = (-195.0, cy0)

    else:  # garuda
        # Broad 7-feather fanned solar-eagle rudder tail in crimson, vermilion, and gold
        tail_svg = (
            f'<g transform="rotate({r_tilt * 0.45:.1f} -82 {cy0:.0f})">'
            + "".join(
                _aero_flex_feather(
                    -80.0, cy0 + (i - 3) * 6.0, 180.0 + (i - 3) * 9.8 * ts,
                    154.0 - abs(i - 3) * 10.5, 25.0,
                    ["#9e2618", "#d44624", "#ebb028", "#d44624", "#ebb028", "#d44624", "#9e2618"][i],
                    "#fdf0be", flex_amt=0.05 * (1 if i < 3 else -1),
                )[0]
                for i in range(7)
            )
            + "</g>"
        )
        torso_d = blob([
            (-98, cy0), (-66, cy0 - 48), (10, cy0 - 56), (86, cy0 - 38),
            (114, cy0), (86, cy0 + 38), (10, cy0 + 56), (-66, cy0 + 48),
        ])
        body_u, bcid = U([torso_d], "#ebb028", (-106, cy0 - 62, 122, cy0 + 62), shade=0.22, light=0.38)
        mantle = cl(
            bcid,
            f'<ellipse cx="10" cy="{cy0:.0f}" rx="72" ry="34" fill="#f6d878" opacity="0.88" stroke="none"/>'
            + "".join(
                f'<path d="M{-44 + 28 * j} {cy0 - 18 + 16 * r:.0f} q11 9 22 0" fill="none" stroke="#b87a16" stroke-width="2.8" opacity="0.72"/>'
                for r in range(3) for j in range(4)
            )
            # Crimson-gold divine neck ruff collar
            + f'<path d="M74 {cy0 - 36:.0f} Q92 {cy0:.0f} 74 {cy0 + 36:.0f}" fill="none" stroke="#c83822" stroke-width="6.5" stroke-linecap="round" opacity="0.78"/>'
        )
        # Unobstructed overhead Garuda eagle head, golden kirita crown + ruby gem, hooked vermilion beak
        neck_head = (
            f'<g transform="translate(0 {cy0:.0f})">'
            + U([blob([(84, -26), (122, -32), (160, -22), (176, 0), (160, 22), (122, 32), (84, 26)])],
                "#faf4e6", (78, -38, 184, 38), shade=0.14, light=0.34)[0]
            # Fierce hooked vermilion-gold eagle beak extending forward (+X)
            + f'<path d="M168 -13 C196 -14 218 -6 226 0 C218 6 196 14 168 13 Z" fill="#df4a26" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            + f'<path d="M174 -4 Q202 -4 218 0" fill="none" stroke="#f6d47a" stroke-width="2.6" stroke-linecap="round" opacity="0.84"/>'
            # Ornate golden kirita crown seen from above with ruby gem & swept crown plumes
            + f'<path d="M114 -22 L92 -34 L116 -10 L86 0 L116 10 L92 34 L114 22 L134 14 L140 0 L134 -14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            + f'<circle cx="122" cy="0" r="6.2" fill="#c0392b" stroke="{INK}" stroke-width="2.4"/>'
            + f'<circle cx="124" cy="-2" r="2.0" fill="#fdf0be" stroke="none"/>'
            # Keen eagle eyes on brow sides
            + f'<ellipse cx="156" cy="-16" rx="6.0" ry="4.0" fill="#f0c24e" stroke="{INK}" stroke-width="2.4"/>'
            + f'<circle cx="158" cy="-16" r="2.4" fill="{INK}"/>'
            + f'<ellipse cx="156" cy="16" rx="6.0" ry="4.0" fill="#f0c24e" stroke="{INK}" stroke-width="2.4"/>'
            + f'<circle cx="158" cy="16" r="2.4" fill="{INK}"/>'
            + "</g>"
        )
        tail_tip_local = (-225.0, cy0)

    # Optional ornate dorsal saddle cushion (used when a deity rider is mounted)
    saddle_svg = ""
    if saddle:
        saddle_svg = (
            f'<g>'
            f'<ellipse cx="4" cy="{cy0:.0f}" rx="54" ry="32" fill="{pal["saddle"]}" stroke="{INK}" stroke-width="4.4"/>'
            f'<ellipse cx="4" cy="{cy0:.0f}" rx="42" ry="22" fill="none" stroke="{pal["saddle_trim"]}" stroke-width="3.8" stroke-dasharray="12 7"/>'
            f'<path d="M-32 {cy0:.0f} Q4 {cy0 - 16:.0f} 40 {cy0:.0f}" fill="none" stroke="#fdf0be" stroke-width="2.8" opacity="0.80"/>'
            f'</g>'
        )

    # Layer ordering: fanned tail -> lower/dipping wing -> raised/high wing -> dorsal torso & scapular mantle (zero shoulder seam!) -> saddle -> head
    if low_is_top:
        wing_order = tail_svg + top_wing + bot_wing + body_u + mantle + saddle_svg + neck_head
    else:
        wing_order = tail_svg + bot_wing + top_wing + body_u + mantle + saddle_svg + neck_head

    rot_total = turn_yaw + pitch * 0.55
    pivot_x, pivot_y = 0.0, cy0 + body_dy
    svg_body = f'<g transform="translate(0 {body_dy:.1f}) rotate({rot_total:.2f} 0 {cy0:.0f})">{wing_order}</g>'
    seat_x, seat_y = _rot_pt(4.0, cy0 - 12.0 + body_dy, pivot_x, pivot_y, rot_total)

    tip_top_w = _rot_pt(tip_top[0], tip_top[1] + body_dy, pivot_x, pivot_y, rot_total)
    tip_bot_w = _rot_pt(tip_bot[0], tip_bot[1] + body_dy, pivot_x, pivot_y, rot_total)
    tail_w = _rot_pt(tail_tip_local[0], tail_tip_local[1] + body_dy, pivot_x, pivot_y, rot_total)

    lift_frac = max(0.0, min(1.0, 0.58 + (-kin["body_dy"]) / 95.0))

    # Ground-projected avian soaring shadow (always cast below the soaring bird; emphasized when shadow=True)
    soar_shadow = _birdseye_soaring_shadow(
        canon_sp, bank_roll, ts, scale_top, scale_bot, lift_frac, body_dy, altitude=altitude,
    )

    # Distant soft drifting sunlit cloud puffs far below (warm crayon palette, zero overlap with bird)
    cloud_scroll = (p * 170.0) % 170.0
    if canon_sp == "uluka":
        c_fill, c_sh, c_rim, c_gold, c_st = "#5c4d68", "#483a54", "#8a7894", "#b89c74", "#3a2e46"
    else:
        c_fill, c_sh, c_rim, c_gold, c_st = "#f4e8d0", "#dcc5a2", "#fdf0be", "#f6d47a", "#7a5a3a"
    cloud_back = (
        f'<g opacity="0.52">'
        + _cumulus_bank_svg(-145.0 - cloud_scroll * 0.50 + 85.0, -76.0, width=250.0, height=44.0,
                            fill=c_fill, shade=c_sh, rim=c_rim, gold_rim=c_gold, stroke=c_st, opacity=0.72)
        + _cumulus_bank_svg(185.0 - cloud_scroll * 0.50 + 85.0, -356.0, width=220.0, height=38.0,
                            fill=c_fill, shade=c_sh, rim=c_rim, gold_rim=c_gold, stroke=c_st, opacity=0.58)
        + "</g>"
    )

    # Swirling thermal wind-stream trails & wingtip vortex ribbons
    trails = _birdseye_thermal_trails(
        p, kin, canon_sp, tip_top_w, tip_bot_w, tail_w, bank_roll,
        intensity=max(0.86, fspec["wind_intensity"]),
    ) if wind else ""

    return AnimatedMount(
        canon_sp,
        svg_body,
        (seat_x, seat_y),
        ground_shadow=soar_shadow if shadow else "",
        fx_back=cloud_back + ("" if shadow else soar_shadow) + trails,
        fx_front="",
        phase=p,
        mode=mode,
        pitch=pitch,
        bob=body_dy,
        bounce_vel=kin["body_vel"],
        lift_frac=lift_frac,
        speed=fspec["speed"],
        bank_roll=bank_roll,
    )

def _build_aerial_bird_frame(sp, phase, mode="wingbeat", view="aerial_34", wind=True, shadow=False, altitude=0.0, saddle=True):
    """Pushpaka-style aerial flight perspective builder for Garuda, Hamsa, Mayura, and Uluka
    across 'aerial_34', 'bird_eye', and 'high_bank_soar'."""
    p = _safe_phase(phase, 0.0)
    v = _norm_view(view)
    if v == "bird_eye":
        return _build_bird_eye_aerial_frame(sp, p, mode=mode, wind=wind, shadow=shadow, altitude=altitude, saddle=saddle)

    if sp == "garuda":
        mt = _build_garuda_frame(p, mode, wind=False, shadow=False, altitude=altitude)
        canon_sp = "garuda"
    elif sp == "hamsa":
        mt = _build_hamsa_frame(p, mode, wind=False, shadow=False, altitude=altitude, saddle=saddle)
        canon_sp = "hamsa"
    elif sp in ("peacock", "mayura"):
        mt = _build_peacock_frame(p, mode, wind=False, shadow=False, altitude=altitude)
        canon_sp = "peacock"
    elif sp in ("uluka", "owl"):
        mt = _build_uluka_frame(p, mode, wind=False, shadow=False, altitude=altitude)
        canon_sp = "uluka"
    else:
        raise ValueError(f"Unsupported bird species: {sp!r}. Expected one of {BIRD_SPECIES}")

    w = 2.0 * math.pi * p
    fspec = FLIGHT_SPECS.get(mode, FLIGHT_SPECS["wingbeat"])
    is_glide = mode in ("glide", "soar", "nocturnal_glide", "low_glide", "water_glide")
    kin = _wingbeat_kinematics(p, fspec, is_glide=is_glide, mode=mode)
    pal = _AERIAL_SPECIES_PALETTES.get(canon_sp, _AERIAL_SPECIES_PALETTES["garuda"])

    if v == "high_bank_soar":
        # Dramatic high-altitude banked soar: steep wing roll, lush skyward upper wing crest, dipping near flank
        bank_deg = -17.5 + 4.2 * math.sin(w - 0.35)
        sx_f = 0.88 + 0.024 * math.cos(w)
        sy_f = 0.94
        skew_y = -6.8 + 2.0 * math.sin(w)
        # Single sculpted skyward far dorsal wing extending high above the saddle (no duplicate clutter!)
        upper_wing, tip_u = _aerial_dorsal_wing(
            -12.0, -342.0 + mt.bob * 0.5, -1.0, kin, pal,
            span_x=305.0, span_y=152.0, sweep_deg=-26.0, flex_boost=1.30, far=True, n_pri=6, n_sec=4,
        )
        pv_x, pv_y = 0.0, -275.0
        mt.svg_body = (
            f'<g transform="translate({pv_x:.1f} {pv_y:.1f}) rotate({bank_deg:.2f}) '
            f'scale({sx_f:.3f} {sy_f:.3f}) skewY({skew_y:.2f}) translate({-pv_x:.1f} {-pv_y:.1f})">'
            f'{upper_wing}{mt.svg_body}</g>'
        )
        dx0 = mt.seat[0] - pv_x
        dy0 = mt.seat[1] - pv_y
        dy1 = dy0 + dx0 * math.tan(math.radians(skew_y))
        dx2 = dx0 * sx_f
        dy2 = dy1 * sy_f
        rad = math.radians(bank_deg)
        nsx = pv_x + dx2 * math.cos(rad) - dy2 * math.sin(rad)
        nsy = pv_y + dx2 * math.sin(rad) + dy2 * math.cos(rad)
        mt.seat = (nsx, nsy)
        mt.bank_roll = bank_deg
        tip_pts = [
            _rot_pt(tip_u[0], tip_u[1], pv_x, pv_y, bank_deg),
            _rot_pt(-185.0, -188.0 + mt.bob, pv_x, pv_y, bank_deg),
            _rot_pt(-225.0, -240.0 + mt.bob, pv_x, pv_y, bank_deg),
        ]
        y_deck = -34.0
    else:
        # aerial_34: Elevated Pushpaka-style 3/4 oblique flight perspective with rich skyward wing-back depth
        bank_deg = -7.2 + 2.6 * math.sin(w - 0.30)
        sx_f = 0.87 + 0.025 * math.cos(w)
        sy_f = 0.94
        skew_y = -4.5 + 1.6 * math.sin(w - 0.35)
        far_aero, tip_f = _aerial_dorsal_wing(
            12.0, -342.0 + mt.bob * 0.5, -1.0, kin, pal,
            span_x=295.0, span_y=136.0, sweep_deg=-18.0, flex_boost=1.22, far=True, n_pri=6, n_sec=4,
        )
        pv_x, pv_y = 0.0, -275.0
        mt.svg_body = (
            f'<g transform="translate({pv_x:.1f} {pv_y:.1f}) rotate({bank_deg:.2f}) '
            f'scale({sx_f:.3f} {sy_f:.3f}) skewY({skew_y:.2f}) translate({-pv_x:.1f} {-pv_y:.1f})">'
            f'{far_aero}{mt.svg_body}</g>'
        )
        dx0 = mt.seat[0] - pv_x
        dy0 = mt.seat[1] - pv_y
        dy1 = dy0 + dx0 * math.tan(math.radians(skew_y))
        dx2 = dx0 * sx_f
        dy2 = dy1 * sy_f
        rad = math.radians(bank_deg)
        nsx = pv_x + dx2 * math.cos(rad) - dy2 * math.sin(rad)
        nsy = pv_y + dx2 * math.sin(rad) + dy2 * math.cos(rad)
        mt.seat = (nsx, nsy)
        mt.bank_roll = bank_deg
        tip_pts = [
            _rot_pt(tip_f[0], tip_f[1], pv_x, pv_y, bank_deg),
            _rot_pt(-205.0, -210.0 + mt.bob, pv_x, pv_y, bank_deg),
            _rot_pt(-225.0, -265.0 + mt.bob, pv_x, pv_y, bank_deg),
        ]
        y_deck = -42.0

    cloud_back = _aerial_cloud_deck(p, view=v, y_deck=y_deck, bank_deg=bank_deg, layer="back", lift_frac=mt.lift_frac, species=canon_sp)
    cloud_front = _aerial_cloud_deck(p, view=v, y_deck=y_deck, bank_deg=bank_deg, layer="front", lift_frac=mt.lift_frac, species=canon_sp)
    contrails = _aerial_wind_contrails(
        p, kin, view=v, species=canon_sp, tip_pts=tip_pts, bank_deg=bank_deg,
        intensity=max(0.90, fspec["wind_intensity"]),
    ) if wind else ""
    mt.fx_back = cloud_back + contrails
    mt.fx_front = (mt.fx_front or "") + cloud_front
    mt.ground_shadow = ""
    return mt


def _apply_aerial_airavata(mt, phase, gait_name, view="aerial_34"):
    """Elevate Airavata into Pushpaka-style aerial cloud-walking across golden cumulus clouds
    (aerial_34, bird_eye, high_bank_soar) with cloud-puff footstep bursts, sky contrails,
    and exact matrix-compensated saddle lock for Indra."""
    p = _safe_phase(phase, 0.0)
    w = 2.0 * math.pi * p
    v = _norm_view(view)
    pv_x, pv_y = 0.0, -340.0
    if v == "high_bank_soar":
        bank_deg = -8.5 + 2.2 * math.sin(w)
        sx_f, sy_f, skew_y = 0.86, 0.92, -4.6 + 1.4 * math.sin(w)
    elif v == "bird_eye":
        bank_deg = -3.8 + 1.4 * math.sin(w)
        sx_f, sy_f, skew_y = 0.88, 0.84, -5.2 + 1.2 * math.sin(w)
    else:  # aerial_34
        bank_deg = -3.2 + 1.6 * math.sin(w)
        sx_f, sy_f, skew_y = 0.86, 0.94, -3.4 + 1.4 * math.sin(w)

    cloud_back = _airavata_cloud_walk_deck(p, view=v, impacts=mt.foot_impacts, layer="back")
    cloud_front = _airavata_cloud_walk_deck(p, view=v, impacts=mt.foot_impacts, layer="front")
    contrails = _aerial_wind_contrails(
        p, {"downstroke": 0.65}, view=v, species="garuda",
        tip_pts=[(-270.0, -450.0), (-250.0, -210.0), (-290.0, -320.0)],
        bank_deg=bank_deg, intensity=0.90,
    )
    mt.svg_body = (
        f'<g transform="translate({pv_x:.1f} {pv_y:.1f}) rotate({bank_deg:.2f}) '
        f'scale({sx_f:.3f} {sy_f:.3f}) skewY({skew_y:.2f}) translate({-pv_x:.1f} {-pv_y:.1f})">'
        f'{mt.svg_body}</g>'
    )
    dx0 = mt.seat[0] - pv_x
    dy0 = mt.seat[1] - pv_y
    dy1 = dy0 + dx0 * math.tan(math.radians(skew_y))
    dx2 = dx0 * sx_f
    dy2 = dy1 * sy_f
    rad = math.radians(bank_deg)
    nsx = pv_x + dx2 * math.cos(rad) - dy2 * math.sin(rad)
    nsy = pv_y + dx2 * math.sin(rad) + dy2 * math.cos(rad)
    mt.seat = (nsx, nsy)
    mt.bank_roll = bank_deg
    mt.ground_shadow = ""
    mt.fx_back = cloud_back + contrails
    mt.fx_front = cloud_front
    return mt


# ---------------------------------------------------------------------------
# Canon Kartikeya Builder & Synchronized Rider-Vahana Combat Staging
# ---------------------------------------------------------------------------
def _build_kartikeya_figure(uid="kt", em="angry", view="side", facing=1, front_pose=None, front_pose_phase=0.5, arms=None, **kw):
    """Build canon Lord Kartikeya (Skanda / Murugan) with golden Vel spear, Kukkuta banner,
    golden Kirita crown, emerald/gold ornaments, and crimson-gold battle dhoti."""
    import myth_regalia as mr
    v = _rider_base_view(view)
    fd = 1 if int(facing) >= 0 else -1
    sk = dict(base="#e8b27c", mid="#f0be8a", light="#fce0b8", shade="#c4824a", edge="#cc8e56")
    if arms is None:
        if v == "side":
            near_s = "L" if fd > 0 else "R"
            far_s = "R" if fd > 0 else "L"
            arms = [
                ch.Arm(near_s, -64, -126, ul=202, fl=196, hand="fist", hold="vel", hold_angle=38 * fd, dy=2, back=False),
                ch.Arm(far_s, -48, -152, ul=196, fl=190, hand="fist", hold="kukkuta", hold_angle=-18 * fd, dy=-8, back=True),
            ]
        else:
            arms = [
                ch.Arm("L", 58, 124, ul=202, fl=196, hand="fist", hold="vel", hold_angle=-22, dy=0, back=False),
                ch.Arm("R", 42, 104, ul=196, fl=190, hand="fist", hold="kukkuta", hold_angle=16, dy=0, back=False),
            ]
    pose_val = kw.pop("pose", "seat")
    F = ch.Figure(
        uid,
        gender="male",
        pose=pose_val,
        skin=sk,
        hair="short",
        hair_color="black",
        headwear="kirita" if v == "front" else None,
        lower="dhoti",
        lower_color="#c83228",
        trim=GOLD,
        upper="bare",
        expression=em,
        view=v,
        facing=fd,
        arms=arms,
        **kw,
    )
    if v != "front":
        mr.wear(F, "kirita_makuta")
    mr.wear(F, "tilak")
    return F


def _combat_rider_arms(rider_key, view, facing, peak):
    """Build synchronized combat arm poses matching the Vahana's attack peak (0..1) with crisp silhouette clearance."""
    fd = 1 if int(facing) >= 0 else -1
    near_s = "L" if fd > 0 else "R"
    far_s = "R" if fd > 0 else "L"
    if view != "side":
        return None  # front & 3/4 use front_pose_engine + native multi-arm transfer!

    if rider_key in ("chandika", "durga"):
        # Clear Simha's mane! Thrust Trishula high-forward & raise Khadga sword heroically above!
        return {
            "L": dict(upper=-86.0 - 18.0 * peak, fore=-132.0 - 18.0 * peak, hold_angle=(48.0 + 14.0 * peak) * fd),
            "R": dict(upper=78.0 + 20.0 * peak, fore=142.0 + 16.0 * peak, hold_angle=(12.0 + 12.0 * peak) * fd),
        }
    if rider_key == "indra":
        # Swing Vajra thunderbolt high-forward & command Ankusha forward-upward clear of Airavata's crown!
        return [
            ch.Arm(near_s, -72.0 - 20.0 * peak, -124.0 - 22.0 * peak, ul=204, fl=198, hand="fist", hold="vajra",
                   hold_angle=(40.0 + 16.0 * peak) * fd, dy=2, back=False),
            ch.Arm(far_s, 72.0 + 18.0 * peak, 138.0 + 18.0 * peak, ul=200, fl=196, hand="fist", hold="ankusha",
                   hold_angle=(18.0 + 14.0 * peak) * fd, dy=-6, back=False),
            ch.Arm(near_s, 48.0, 38.0, ul=190, fl=186, hand="fist", hold="nila_padma",
                   hold_angle=-18 * fd, dy=-10, back=True),
            ch.Arm(far_s, 94.0, 160.0, ul=190, fl=184, hand="open", hold=None,
                   hold_angle=0, dy=-16, back=True),
        ]
    if rider_key == "vishnu":
        # Launch spinning Sudarshana Chakra HIGH-FORWARD clear above Garuda's crown & swing Kaumodaki Gada!
        return [
            ch.Arm(near_s, -96.0 - 18.0 * peak, -148.0 - 16.0 * peak, ul=206, fl=200, hand="open", hold="chakra",
                   hold_angle=0, dy=-12, back=False),
            ch.Arm(far_s, 68.0 + 20.0 * peak, 134.0 + 18.0 * peak, ul=202, fl=196, hand="fist", hold="gada",
                   hold_angle=(28.0 + 16.0 * peak) * fd, dy=4, back=False),
            ch.Arm(near_s, 42.0, 24.0, ul=192, fl=186, hand="fist", hold="shankha",
                   hold_angle=-16 * fd, dy=-10, back=True),
            ch.Arm(far_s, 108.0, 162.0, ul=190, fl=184, hand="open", hold="padma",
                   hold_dy=-24, dy=-14, back=True),
        ]
    if rider_key == "shiva":
        # Thrust Trishula high-forward in Tandava battle lunge + raise Damaru!
        return [
            ch.Arm(near_s, -78.0 - 20.0 * peak, -128.0 - 22.0 * peak, ul=204, fl=198, hand="fist", hold="trishula",
                   hold_angle=(44.0 + 16.0 * peak) * fd, dy=-4, back=False),
            ch.Arm(far_s, 72.0 + 18.0 * peak, 144.0 + 16.0 * peak, ul=198, fl=192, hand="fist", hold="damaru",
                   hold_angle=10 * fd, dy=-10, back=False),
            ch.Arm(near_s, 36.0, 26.0, ul=188, fl=184, hand="open", hold=None, dy=4, back=True),
            ch.Arm(far_s, 86.0, 140.0, ul=188, fl=184, hand="open", hold=None, dy=2, back=True),
        ]
    if rider_key in ("kartikeya", "skanda", "murugan", "subrahmanya"):
        return [
            ch.Arm(near_s, -76.0 - 20.0 * peak, -130.0 - 22.0 * peak, ul=204, fl=198, hand="fist", hold="vel",
                   hold_angle=(46.0 + 16.0 * peak) * fd, dy=0, back=False),
            ch.Arm(far_s, 62.0 + 16.0 * peak, 124.0 + 16.0 * peak, ul=196, fl=190, hand="fist", hold="kukkuta",
                   hold_angle=12 * fd, dy=-8, back=False),
        ]
    return None


def _combat_action_fx(cx, cy, scale, peak, dir_sign=1.0, view="side", col="#f2c14e", accent="#d94a28", dx=265.0, dy=-185.0):
    """Warm cut-paper crayon combat motion arcs & golden strike glint positioned cleanly in front of active weapons."""
    if peak < 0.20:
        return ""
    s = float(scale)
    d = float(dir_sign)
    op = min(0.84, 0.28 + 0.60 * peak)
    if view == "front":
        return (
            f'<g fill="none" stroke-linecap="round" opacity="{op:.3f}">'
            f'<path d="M{cx - 210 * s:.1f} {cy - 90 * s:.1f} Q{cx:.1f} {cy - 185 * s:.1f} {cx + 210 * s:.1f} {cy - 90 * s:.1f}" '
            f'stroke="{col}" stroke-width="{max(4.0, 9.5 * s):.1f}"/>'
            f'<path d="M{cx - 175 * s:.1f} {cy - 68 * s:.1f} Q{cx:.1f} {cy - 150 * s:.1f} {cx + 175 * s:.1f} {cy - 68 * s:.1f}" '
            f'stroke="#fff6d6" stroke-width="{max(2.5, 4.8 * s):.1f}"/>'
            f"</g>"
        )
    ax = cx + d * float(dx) * s
    ay = cy + float(dy) * s
    r_arc = 132.0 * s
    glint = ""
    if peak >= 0.45:
        gx, gy = ax + d * 64.0 * s, ay - 22.0 * s
        gr = (24.0 + 16.0 * peak) * s
        glint = (
            f'<path d="M{gx:.1f} {gy - gr:.1f} L{gx + gr * 0.24:.1f} {gy - gr * 0.24:.1f} '
            f'L{gx + gr:.1f} {gy:.1f} L{gx + gr * 0.24:.1f} {gy + gr * 0.24:.1f} '
            f'L{gx:.1f} {gy + gr:.1f} L{gx - gr * 0.24:.1f} {gy + gr * 0.24:.1f} '
            f'L{gx - gr:.1f} {gy:.1f} L{gx - gr * 0.24:.1f} {gy - gr * 0.24:.1f} Z" '
            f'fill="#fff6d6" stroke="{col}" stroke-width="{max(2.0, 3.2 * s):.1f}"/>'
        )
    return (
        f'<g fill="none" stroke-linecap="round" opacity="{op:.3f}">'
        f'<path d="M{ax - d * 36 * s:.1f} {ay - r_arc:.1f} Q{ax + d * r_arc * 0.92:.1f} {ay - 10 * s:.1f} '
        f'{ax + d * 14 * s:.1f} {ay + r_arc * 0.78:.1f}" stroke="{accent}" stroke-width="{max(4.5, 10.5 * s):.1f}" opacity="0.64"/>'
        f'<path d="M{ax - d * 22 * s:.1f} {ay - r_arc * 0.88:.1f} Q{ax + d * r_arc * 0.80:.1f} {ay - 6 * s:.1f} '
        f'{ax + d * 10 * s:.1f} {ay + r_arc * 0.68:.1f}" stroke="{col}" stroke-width="{max(3.5, 7.2 * s):.1f}"/>'
        f'<path d="M{ax - d * 12 * s:.1f} {ay - r_arc * 0.72:.1f} Q{ax + d * r_arc * 0.66:.1f} {ay - 3 * s:.1f} '
        f'{ax + d * 8 * s:.1f} {ay + r_arc * 0.54:.1f}" stroke="#fff6d6" stroke-width="{max(2.2, 3.8 * s):.1f}"/>'
        f"{glint}</g>"
    )


def _build_canon_combat_rider(rider, uid, em, view, facing, phase, peak, front_pose, sec_kwargs, extra_kwargs):
    """Instantiate a canon deity rider with synchronized combat weapon arms & multi-view support."""
    if hasattr(rider, "place") and hasattr(rider, "svg"):
        return rider
    rname = str(rider).lower().strip()
    fd = 1 if int(facing) >= 0 else -1
    v = _rider_base_view(view)
    kw = dict(pose="seat", **sec_kwargs)
    kw.update(extra_kwargs)

    c_arms = _combat_rider_arms(rname, v, fd, peak)
    fp_use = front_pose if v != "side" else None

    if rname in ("chandika", "durga"):
        import myth_devi as md
        if isinstance(c_arms, dict):
            kw.setdefault("arm_overrides", c_arms)
        elif c_arms is not None:
            kw.setdefault("arms", c_arms)
        return md.chandika(uid=uid, em=em, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase, stance="battle", **kw)

    if rname == "indra":
        import myth_indra as mi
        if c_arms is not None:
            kw.setdefault("arms", c_arms)
        return mi.indra(uid=uid, em=em, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase, **kw)

    if rname == "vishnu":
        import myth_gods as mg
        if c_arms is not None:
            kw.setdefault("arms", c_arms)
        return mg.vishnu(uid=uid, em=em, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase, **kw)

    if rname == "shiva":
        import myth_gods as mg
        if c_arms is not None:
            kw.setdefault("arms", c_arms)
        return mg.shiva(uid=uid, em=em, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase, **kw)

    if rname in ("kartikeya", "skanda", "murugan", "subrahmanya"):
        if c_arms is not None:
            kw.setdefault("arms", c_arms)
        return _build_kartikeya_figure(uid=uid, em=em, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase, **kw)

    if rname in ("varahi", "kaumari", "vaishnavi", "maheshwari", "brahmani", "indrani", "narasimhi", "chamunda"):
        sh_kw = dict(pose="seat")
        for k in ("hair_sway", "cloth_sway", "pallu_sway", "neck_sway", "head_tilt"):
            if k in sec_kwargs:
                sh_kw[k] = sec_kwargs[k]
        sh_kw.update(extra_kwargs)
        return sh.shakti(rname, uid=uid, em=em, **sh_kw)

    if rname == "saraswati":
        return sh.saraswati(uid=uid, em=em, pose="seat", **extra_kwargs)

    if rname in ("surya", "agni", "yama", "varuna", "vayu", "kubera"):
        import myth_deva as mdeva
        fn_deva = getattr(mdeva, rname, None)
        if callable(fn_deva):
            return fn_deva(uid=uid, em=em, pose="seat", **extra_kwargs)

    kr_kw = dict(kw, view=v, facing=fd, front_pose=fp_use, front_pose_phase=phase)
    if isinstance(c_arms, dict):
        kr_kw.setdefault("arm_overrides", c_arms)
    elif c_arms is not None:
        kr_kw.setdefault("arms", c_arms)
    fig_kr = _resolve_registry_rider(rname, uid=uid, em=em, kw=kr_kw)
    if fig_kr is not None:
        return fig_kr

    return _build_rider_figure(rider, uid, em, c_arms if isinstance(c_arms, list) else None, sec_kwargs, kw)



def _sanitize_warm_bg(bg, default="#f4ead6"):
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if not raw or raw.lower() == "none" or raw.startswith("<"):
        return raw
    m = re.match(r"^#([0-9a-fA-F]{6})$", raw)
    if not m:
        return raw
    hx = m.group(1).lower()
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    if (r < 12 and g < 12 and b < 12) or (r > 252 and g > 252 and b > 252):
        return default
    if b > 210 and g > 210 and r < 80:
        return default
    return raw

def mounted_combat_frame(
    species="simha",
    rider="chandika",
    attack="pounce_maul",
    phase=0.5,
    view="side",
    facing=1,
    w=1080,
    h=1080,
    bg="#f4ead6",
    *,
    standalone=True,
    em="angry",
    x=None,
    y=None,
    mount_scale=None,
    rider_scale=None,
    dust=True,
    wind=True,
    shadow=True,
    combat_fx=True,
    rider_trail=True,
    **rider_kwargs,
):
    """Compose a synchronized Rider + Vahana combat frame with battle lean, saddle bounce,
    and weapon arm swing peaking with the Vahana's attack!

    Supports all canon pairings:
      - chandika / durga on simha (pounce_maul)
      - indra on airavata (tusk_charge)
      - vishnu on garuda (dive_strike)
      - shiva on nandi (horn_charge)
      - kartikeya on mayura / peacock (aerial_lance)
    and all 3 views: view='side' | 'three_quarter' | 'front'.

    Returns MountedVahana (valid standalone <svg> string subclass when standalone=True, with .metadata).
    """
    bg = _sanitize_warm_bg(bg)
    sp_raw = str(species).lower().strip()
    sp = _MOUNT_SPECIES_ALIASES.get(sp_raw, sp_raw)
    atk_raw = str(attack).lower().strip()
    atk_key = _ATTACK_ALIASES.get(atk_raw, atk_raw)
    atk_spec = COMBAT_ATTACKS.get(atk_key)
    v = _norm_view(view)
    p = _safe_phase(phase, 0.5)
    w = _safe_scale(w, 1080.0)
    h = _safe_scale(h, 1080.0)
    if x is not None and not math.isfinite(_safe_num(x, float("nan"))):
        x = None
    if y is not None and not math.isfinite(_safe_num(y, float("nan"))):
        y = None
    if mount_scale is not None:
        try:
            _ms = float(mount_scale)
            mount_scale = _ms if (math.isfinite(_ms) and _ms > 0.0) else None
        except (TypeError, ValueError):
            mount_scale = None
    if rider_scale is not None:
        try:
            _rs = float(rider_scale)
            rider_scale = _rs if (math.isfinite(_rs) and _rs > 0.0) else None
        except (TypeError, ValueError):
            rider_scale = None
    fd = 1 if int(facing) >= 0 else -1
    flip = (fd < 0)
    dir_sign = float(fd)
    peak = max(0.0, math.sin(math.pi * p))

    if atk_spec is not None:
        mount_mode = atk_spec["mount_mode"]
        base_lean = atk_spec["base_lean"]
        peak_lean = atk_spec["peak_lean"]
        front_pose = atk_spec["front_pose"]
        fx_col = atk_spec["fx_col"]
        fx_accent = atk_spec["fx_accent"]
        fx_dx = atk_spec.get("fx_dx", 265.0)
        fx_dy = atk_spec.get("fx_dy", -185.0)
    else:
        mount_mode = atk_raw if (atk_raw in GAIT_SPECS or atk_raw in FLIGHT_SPECS) else ("dive_strike" if sp in BIRD_SPECIES else "charge")
        base_lean, peak_lean = 9.0, 8.0
        front_pose = "forward_lunge_strike"
        fx_col, fx_accent = "#f2c14e", "#d94a28"
        fx_dx, fx_dy = 265.0, -185.0

    _ov_pitch_mcf = rider_kwargs.pop("camera_pitch_deg", None)
    _ov_alt_mcf = rider_kwargs.pop("altitude_px", None)
    _ov_bank_mcf = rider_kwargs.pop("bank_deg", None)
    _is_ov_mcf = _is_unified_overhead(view, _ov_pitch_mcf)

    min_dim = min(float(w), float(h))
    eff_ratio = _effective_mount_ratio(sp)
    _ov_ratio_mcf = 0.25 if sp in ("airavata", "mushika") else 0.29
    if _is_ov_mcf:
        if mount_scale is not None:
            sc = float(mount_scale)
        else:
            _wing_cap_mcf = 0.76 if sp in BIRD_SPECIES else 0.88
            sc = _safe_scale((min_dim / 1080.0) * _wing_cap_mcf, 0.50)
        if rider_scale is not None:
            r_scale = min(float(rider_scale), sc * (_ov_ratio_mcf * 1.15))
        else:
            r_scale = _safe_scale(sc * _ov_ratio_mcf, 0.16)
    elif rider_scale is not None and mount_scale is None:
        r_scale = float(rider_scale)
        sc = compute_mount_scale(sp, r_scale) * _mount_coord_norm(sp)
    elif mount_scale is not None and rider_scale is None:
        sc = float(mount_scale)
        r_scale = sc / eff_ratio
    elif mount_scale is not None and rider_scale is not None:
        sc = float(mount_scale)
        r_scale = float(rider_scale)
    else:
        # Frame-safe canonical rider scale so mount + rider + FX stay strictly inside frame borders
        # while honoring MOUNT_SCALE_RULES across every species (Varaha, Simha, Airavata, Nandi, Garuda, Ashva...)
        base_r_map = {
            "airavata": 0.41 if v != "front" else 0.36,
            "garuda": 0.40 if v != "front" else 0.34,
            "ratha": 0.28,
            "pushpaka": 0.28,
            "varaha": 0.41 if v != "front" else 0.36,
            "simha": 0.43 if v != "front" else 0.37,
            "narasimhi": 0.43 if v != "front" else 0.37,
            "nandi": 0.43 if v != "front" else 0.37,
            "mahisha": 0.42 if v != "front" else 0.36,
            "ashva": 0.42 if v != "front" else 0.36,
            "peacock": 0.41 if v != "front" else 0.34,
            "hamsa": 0.41 if v != "front" else 0.34,
        }
        # Slight extra breathing room for wide acoustic rings / raised trunk
        extra_margin = 0.94 if mount_mode in ("lion_roar", "elephant_trumpet") else 1.0
        r_scale = base_r_map.get(sp, 0.35) * extra_margin * (min_dim / 1080.0)
        sc = compute_mount_scale(sp, r_scale) * _mount_coord_norm(sp)

    if x is None:
        if _is_ov_mcf or v == "front":
            x_bias = 0.0
        elif mount_mode in ("lion_roar", "elephant_trumpet"):
            x_bias = -72.0 * dir_sign * sc
        elif sp == "airavata":
            x_bias = -52.0 * dir_sign * sc
        elif sp == "varaha":
            x_bias = -34.0 * dir_sign * sc
        else:
            x_bias = -28.0 * dir_sign * sc
        x = float(w) * 0.50 + x_bias
    if y is None:
        if _is_ov_mcf:
            _seat_est = -231.0 if sp in BIRD_SPECIES else -213.0
            y = float(h) * 0.52 - _seat_est * sc
        elif sp in BIRD_SPECIES:
            y = float(h) * (0.85 if v != "front" else 0.82)
        elif sp == "airavata":
            y = float(h) * 0.89
        else:
            y = float(h) * 0.88

    # Dispatch unified overhead, expressive animal behaviors, mushika, & non-core species cleanly
    use_am = (
        mount_mode in ("lion_roar", "roar", "elephant_trumpet", "trumpet_salute")
        or (sp not in BIRD_SPECIES and sp not in QUADRUPED_SPECIES and sp != "mushika")
    )
    if _is_ov_mcf:
        mt = _build_unified_overhead_mount(
            sp,
            phase=p,
            mode=mount_mode,
            view=view,
            camera_pitch_deg=_ov_pitch_mcf,
            altitude_px=_ov_alt_mcf,
            bank_deg=_ov_bank_mcf,
            wind=wind,
            dust=dust,
            shadow=shadow,
            saddle=True,
        ).place(x, y, sc, flip=flip)
    elif sp == "mushika":
        mt = _build_mushika_animated_mount(p, gait_name=mount_mode or "dart_bite", x=x, y=y, scale=sc, flip=flip, dust=dust, shadow=shadow, view=v)
    elif use_am:
        import animal_motion as am
        am_act = mount_mode if mount_mode else atk_raw
        mt = am.animate_animal_obj(
            sp,
            action=am_act,
            phase=p,
            x=x,
            y=y,
            scale=sc,
            flip=flip,
            view=v,
            dust=dust,
            wind=wind,
            shadow=shadow,
        )
    elif sp in BIRD_SPECIES:
        b_mode = mount_mode if mount_mode in FLIGHT_SPECS else "dive_strike"
        mt = animate_bird(sp, phase=p, mode=b_mode, x=x, y=y, scale=sc, flip=flip, wind=wind, shadow=shadow, view=v)
    else:
        q_mode = mount_mode if mount_mode in GAIT_SPECS else "charge"
        mt = animate_quadruped(sp, phase=p, gait=q_mode, x=x, y=y, scale=sc, flip=flip, dust=dust, shadow=shadow, view=v)

    if dust and sp not in _NO_GROUND_DUST_SPECIES and sp != "mushika":
        mt.fx_front = (mt.fx_front or "") + _stride_contact_dust_puffs(
            p, x=0.0, y=4.0, scale=0.95, dir_sign=1.0, speed=mt.speed, view=v
        )
    if wind and sp in AIRBORNE_MOUNTS:
        mt.fx_back = (mt.fx_back or "") + _airborne_wind_streaks(
            p, x=0.0, y=-295.0 + mt.bob * 0.35, scale=1.0, dir_sign=1.0, intensity=min(1.5, max(0.85, mt.speed)), view=v, species=sp
        )

    spec = MOUNT_ANCHOR_SPECS.get(sp, MOUNT_ANCHOR_SPECS["simha"])

    freq_mult = 1.0 if (mt.speed >= 1.15 or sp in BIRD_SPECIES) else spec["bob_freq"]
    spring_bob_dy, spring_vel, phase_lag_rad, _s_rsx, _s_rsy = _spring_damped_saddle_bob(
        p,
        mount_bob=mt.bob,
        bounce_vel=mt.bounce_vel,
        speed=mt.speed,
        freq_mult=freq_mult,
        gain=spec["bob_gain"],
        scale=sc,
    )
    sync = _rider_sync_kinematics(
        p,
        species=sp,
        mode=mount_mode,
        mount_pitch=mt.pitch,
        mount_speed=mt.speed,
        mount_bob=mt.bob,
        bounce_vel=mt.bounce_vel,
        mount_scale=sc,
        base_lean=base_lean,
        pitch_couple=max(0.42, spec["pitch_couple"]),
        peak=peak,
        peak_lean=peak_lean,
        dir_sign=dir_sign,
        view=v,
        bob_gain=spec["bob_gain"],
        mount_bank=getattr(mt, "bank_roll", 0.0),
    )
    rider_lag = sync["rider_lag"]
    saddle_bob_dy = max(-3.2 * sc, min(3.6 * sc, 0.24 * spring_bob_dy + 0.76 * sync["contact_dy"]))
    rsx = 0.5 * (_s_rsx + sync["rsx"])
    rsy = 0.5 * (_s_rsy + sync["rsy"])

    seat_wx, seat_wy = mt.world_seat()
    if v == "front":
        px = seat_wx
        py = seat_wy + 18.0 * sc + saddle_bob_dy * 0.78
        rider_lean = sync["rider_lean"]
    else:
        dx_adj = spec["seat_dx"] * (0.72 if v == "bird_eye" else (0.84 if v in ("three_quarter", "aerial_34", "high_bank_soar") else 1.0))
        px = seat_wx + dir_sign * dx_adj * sc
        py = seat_wy + spec["seat_dy"] * sc + saddle_bob_dy
        rider_lean = sync["rider_lean"]

    w_ang = 2.0 * math.pi * p
    sw_main = -dir_sign * (12.0 * mt.speed + 8.0 * math.sin(w_ang - 0.55) * mt.speed) if v != "front" else 8.0 * math.sin(w_ang - 0.5)
    sw_lag = -dir_sign * (14.0 * mt.speed + 10.0 * math.sin(w_ang - 0.85) * mt.speed) if v != "front" else 10.0 * math.sin(w_ang - 0.8)
    sec_kwargs = dict(
        hair_sway=max(-24.0, min(24.0, sw_main)),
        cloth_sway=max(-18.0, min(18.0, sw_main * 0.72)),
        pallu_sway=max(-20.0, min(20.0, sw_lag * 0.90)),
        neck_sway=max(-14.0, min(14.0, sw_main * 0.45)),
        head_tilt=max(-10.0, min(10.0, -rider_lean * 0.35)),
    )

    fig = _build_canon_combat_rider(
        rider,
        uid=_nid("mc"),
        em=em,
        view=v,
        facing=fd,
        phase=p,
        peak=peak,
        front_pose=front_pose,
        sec_kwargs=sec_kwargs,
        extra_kwargs=rider_kwargs,
    )

    anchor_local_y = spec["hip_y_seat"]
    fig_py = py - (anchor_local_y - 745.0) * r_scale
    fig.place(px, fig_py, r_scale, flip=False)
    fig_svg = fig.svg()

    seat_under_svg = ""
    if v != "front":
        if spec["layer_mode"] == "howdah":
            seat_under_svg = _howdah_bolster_svg(px, py, sc, dir_sign=dir_sign)
        elif spec.get("saddle_pad", False):
            seat_under_svg = _garuda_saddle_pad_svg(px, py, sc)
        else:
            seat_under_svg = (
                f'<ellipse cx="{px:.1f}" cy="{py + 10.0 * sc:.1f}" rx="{68.0 * sc:.1f}" ry="{18.0 * sc:.1f}" '
                f'fill="#1a1030" opacity="0.22" stroke="none"/>'
            )

    trail_svg = ""
    if rider_trail and v != "front" and mt.speed >= 0.55:
        sari_col = getattr(fig, "lc", None) or "#c82e2a"
        hair_col = getattr(fig, "hc", None) or "#2b2220"
        trail_svg = _rider_trail_ribbons(px, py, r_scale, p, mt.speed, dir_sign=dir_sign, sari_col=sari_col, hair_col=hair_col)

    if _is_ov_mcf:
        _ov_p_mcf = getattr(mt, "camera_pitch_deg", bpc.pitch_for_view(view=view, camera_pitch_deg=_ov_pitch_mcf, default=50.0))
        _cos_pm, _sin_pm = bpc.foreshorten_factors(_ov_p_mcf)
        rsy = rsy * max(0.62, 0.44 + 0.56 * _cos_pm)
        seat_under_svg = (
            f'<ellipse cx="{px:.1f}" cy="{py + 4.0 * sc:.1f}" rx="{54.0 * sc:.1f}" ry="{max(8.0, 26.0 * _sin_pm * sc):.1f}" '
            f'fill="{bpc.BIRDSEYE_PALETTE["shadow_plum"]}" opacity="0.26" stroke="none"/>'
        )
    t_parts = [f"translate({px:.1f} {py:.1f})"]
    if abs(rider_lean) >= 0.05:
        t_parts.append(f"rotate({rider_lean:.2f})")
    if abs(rsx - 1.0) >= 1e-3 or abs(rsy - 1.0) >= 1e-3:
        t_parts.append(f"scale({rsx:.4f} {rsy:.4f})")
    t_parts.append(f"translate({-px:.1f} {-py:.1f})")
    rider_layer = f'<g transform="{" ".join(t_parts)}">{seat_under_svg}{trail_svg}{fig_svg}</g>'

    fx_combat = _combat_action_fx(px, py, sc, peak, dir_sign=dir_sign, view=v, col=fx_col, accent=fx_accent, dx=fx_dx, dy=fx_dy) if (combat_fx and mount_mode not in ("lion_roar", "elephant_trumpet", "parade_gallop", "hover", "hover_glide")) else ""

    composed = (
        f'<g class="mounted-combat" data-species="{sp}" data-rider="{rider}" '
        f'data-attack="{atk_key}" data-view="{v}">'
        f"{mt.svg_back_layer()}{rider_layer}{mt.svg_front_layer()}{fx_combat}</g>"
    )

    meta = dict(
        species=sp,
        rider=str(rider),
        attack=atk_key,
        mount_mode=mount_mode,
        view=v,
        facing=fd,
        phase=p,
        attack_peak=peak,
        mount=mt,
        rider_fig=fig,
        seat_world=(seat_wx, seat_wy),
        rider_anchor=(px, py),
        mount_scale=sc,
        rider_scale=r_scale,
        canonical_mount_scale=compute_mount_scale(sp, r_scale),
        rider_lean=rider_lean,
        saddle_bob_dy=saddle_bob_dy,
        rider_lag=rider_lag,
    )
    if standalone:
        svg_out = ch.scene([MountedVahana(composed, mount=mt, rider=fig, metadata=meta)], bg=bg, w=int(w), h=int(h))
        return MountedVahana(svg_out, mount=mt, rider=fig, metadata=meta)
    return MountedVahana(_strip_xlink_prefix(composed), mount=mt, rider=fig, metadata=meta)


__all__ = [
    "AnimatedMount",
    "MountedVahana",
    "MOUNT_SCALE_RULES",
    "compute_mount_scale",
    "MOUNT_ANCHOR_SPECS",
    "mount_rider",
    "QUADRUPED_SPECIES",
    "BIRD_SPECIES",
    "GAIT_SPECS",
    "FLIGHT_SPECS",
    "VAHANA_USAGE_NOTES",
    "USAGE_NOTES",
    "VIEWS",
    "COMBAT_ATTACKS",
    "animate_quadruped",
    "animate_bird",
    "mounted_motion_frame",
    "mount_with_rider",
    "mounted_combat_frame",
    "RIDER_PHASE_LAG",
    "STRIDE_CONTACT_PHASES",
    "AIRBORNE_MOUNTS",
    "_avian_wind_trails",
]

