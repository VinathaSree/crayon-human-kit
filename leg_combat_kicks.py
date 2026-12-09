#!/usr/bin/env python3
"""leg_combat_kicks.py — Celestial Leg Movements & Kicking Combat Engine (Kit v26.0.0).

Implements cinema-grade 2.5D warm-crayon celestial leg movements, martial kicks,
3-stage kinematic curves (chambered knee anticipation -> explosive shin whip &
tapered foot smear -> landing cushion & damped settle), supporting-leg pivot &
heel lift, counter-swinging balance arms, phase-lagged dhoti/sari cloth-tail
dynamics, and ground-shaking impact FX across full 3-View Parity (`front`, `3/4`, `side`).

Canonical 5-Move Celestial Kick Repertoire (`KICK_MOVES`):
  1. `front_snap_kick`   — Pada-Kshepa: chambered knee anticipation into crisp forward
                           shin whip with tapered warm-gold foot smear & burst star.
  2. `roundhouse_kick`   — Chakra-Pada: pivoting hip coil & heel-lifted plant leg
                           delivering a high crescent whip arc with radial wind streaks.
  3. `flying_jump_kick`  — Akasha-Pada: coiled takeoff chamber into airborne vaulting
                           extension, tucked trail knee, trailing dust plumes & landing cushion.
  4. `low_sweep_kick`    — Bhumi-Sarpana: low crouched chamber into rotational floor
                           sweep with grazing ground smear, dust curl & damped recovery.
  5. `stomp_earthshaker` — Tandava-Stomp: towering chambered knee lift slammed downward
                           into concentric earth-crack rings, flying clay slabs & shock absorb.

Supported Camera Views (`view` parameter):
  - `"side"` (default): Classic profile kicking duel with supporting-leg pivot,
    heel lift, counter-swinging balance arms, and sweeping tapered smear arcs.
  - `"3/4"` / `"3-4"` / `"three_quarter"`: 2.5D angled hip twist, diagonal
    sweeping kick leg, depth-staggered fighters, and elliptical crayon motion arcs.
  - `"front"`: Dramatic foreshortened forward-extending kick with anatomically
    contoured foreground foot/sole/shin, dynamic radial wind-burst rings, and
    speed streaks bursting toward the camera and opponent.

Public API:
  - `KICK_MOVES`
  - `CATALOG_MATCHUPS`
  - `kick_pose_dict(move, phase=0.5, role="attacker", flip=False, view="side", unarmed=True)`
  - `kick_fx_svg(move, phase=0.5, cx=640.0, cy=420.0, scale=1.0, flip=False, uid=None, view="side")`
  - `kick_combat_frame(attacker="hanuman", defender="ravana", move="flying_jump_kick", ..., view="side", ...)`
  - `render_kick_catalog_sheet(width=1920, height=1080, view="side")`

Palette policy: 100% warm-crayon grainy parchment palette
(zero harsh dark ink, zero harsh bright highlights, zero neon RGBs, zero cold cyan).
"""

from __future__ import annotations

import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Canonical Kick Registry & Iconic Showcase Matchups
# ---------------------------------------------------------------------------

KICK_MOVES: Tuple[str, ...] = (
    "front_snap_kick",
    "roundhouse_kick",
    "flying_jump_kick",
    "low_sweep_kick",
    "stomp_earthshaker",
)

CATALOG_MATCHUPS: Tuple[Tuple[str, str, str, str, str, float], ...] = (
    (
        "front_snap_kick",
        "hanuman",
        "ravana",
        "Front Snap Kick",
        "Hanuman vs Ravana",
        0.52,
    ),
    (
        "roundhouse_kick",
        "durga",
        "mahisha",
        "Roundhouse Kick",
        "Durga vs Mahisha",
        0.54,
    ),
    (
        "flying_jump_kick",
        "rama",
        "raktabija",
        "Flying Jump Kick",
        "Rama vs Raktabija",
        0.53,
    ),
    (
        "low_sweep_kick",
        "krishna",
        "bali",
        "Low Sweep Kick",
        "Krishna vs Bali",
        0.54,
    ),
    (
        "stomp_earthshaker",
        "shiva",
        "shumbha",
        "Stomp Earthshaker",
        "Shiva vs Shumbha",
        0.55,
    ),
)

_MOVE_SUBTITLES: Dict[str, str] = {
    "front_snap_kick": "Pada-Kshepa · Chambered Snap Thrust",
    "front_push_kick": "Pada-Dhakka · Hip-Driven Push Thrust",
    "roundhouse_kick": "Chakra-Pada · Pivoting Crescent Whip",
    "spinning_back_kick": "Chakra-Prishtha · Reverse Pivot Heel Thrust",
    "flying_jump_kick": "Akasha-Pada · Airborne Leap Strike",
    "low_sweep_kick": "Bhumi-Sarpana · Low Ground Sweep",
    "stomp_earthshaker": "Tandava-Stomp · Seismic Earth-Crack",
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Close-quarters martial duels, unarmed celestial combat, and acrobatic kick finishers (Hanuman vs Ravana, Durga vs Mahisha, Kali vs Raktabija, Parvati/Satyabhama/Draupadi vs Shumbha, Rama vs Raktabija, Krishna vs Bali, Shiva vs Shumbha).",
        "Female saree-aware martial kicks (`durga`, `kali`, `chamunda`, `parvati`, `lakshmi`, `satyabhama`, `draupadi`, `sita`, `kaikeyi`, or any custom female/saree Figure) needing dignified dynamic silk pleat fanning, sweeping golden zari hem borders, counter-motion trailing shoulder pallu, `saree_style='nivi'` vs `'veeragachche'`, and payal/ghungroo anklet impact glints.",
        "High-energy action beats needing clear 3-stage crouch-and-chamber anticipation (0.00-0.26) -> explosive whip extension (0.26-0.60) -> controlled landing settle (0.60-1.00) across side, 3/4, and front views.",
        "Unarmed melee clashes where leg-routed kick smears (never crossing faces), compact grounded warm-ochre pivot dust (scale <= 0.65), 12 Hz on-twos trailing pallu silk boil, and defender recoil sell kinetic weight with clean silhouette clarity.",
    ],
    "avoid_when": [
        "Long-range archery, chakra throws, or divine astra beam clashes (prefer `projectile_engine`, `chakra_front_fx`, or `front_weapon_fx`).",
        "Chariot-mounted or aerial vahana battles where mount kinematics dominate (prefer `chariot_combat` or `celestial_flight`).",
        "Calm devotional dialogue, seated darbar scenes, graceful temple dance, or subtle mudra storytelling where martial saree kicks would break serenity (prefer `human_limb_control` or `living_idle_engine`).",
    ],
    "narration_beats": {
        "front_snap_kick": "Sudden decisive counter-strike to break an asura's guard and drive them backward.",
        "front_push_kick": "Heavy hip-driven teep thrust that sends a charging foe skidding back across the akhada.",
        "roundhouse_kick": "Sweeping heroic turning point — high crescent arc that shatters an opponent's stance.",
        "spinning_back_kick": "Explosive reverse-pivot heel counter when surrounded or recovering from a lunge.",
        "flying_jump_kick": "Climactic airborne vaulting strike leaping across the battlefield into a decisive blow.",
        "low_sweep_kick": "Agile tactical takedown grazing the clay floor to upend a towering adversary.",
        "stomp_earthshaker": "Wrathful Tandava-scale seismic stomp that cracks the earth and halts an army.",
    },
    "recommended_views": {
        "side": "Best default for silhouette clarity — showcases full hip/knee/shin alignment, flowing `nivi` saree pleat fanning, sweeping zari hem, counter-motion trailing pallu, grounded pivot foot scuff, and defender knockback.",
        "3/4": "Best for heroic 2.5D depth and airborne/rotational saree kicks (`flying_jump_kick`, `spinning_back_kick`, `roundhouse_kick`) — auto-selects tucked `veeragachche` warrior drape on high leaps/spins for crisp silhouette clarity.",
        "front": "Best for dramatic sakuga impact cut-ins (`low_sweep_kick`, `front_push_kick`) where the pleated silk saree fan sweeps around the foreshortened knee and golden payal/ghungroo glints flash beside the striking sole.",
    },
    "recommended_sfx": {
        "front_snap_kick": ["cloth_whoosh_sharp", "body_impact_thud", "sand_scuff_pivot", "payal_ghungroo_chime"],
        "front_push_kick": ["cloth_whoosh_heavy", "chest_thud_deep", "gravel_skid_slide", "silk_saree_flutter"],
        "roundhouse_kick": ["wind_whip_crescent", "martial_impact_crack", "ochre_dust_pivot", "payal_ghungroo_chime"],
        "spinning_back_kick": ["spin_air_whip", "heel_strike_boom", "pivot_gravel_burst", "silk_saree_flutter"],
        "flying_jump_kick": ["leap_wind_rush", "aerial_impact_shockwave", "landing_cushion_thud", "payal_ghungroo_chime"],
        "low_sweep_kick": ["ground_sweep_whoosh", "clay_dust_billow", "ankle_trip_crack", "silk_saree_flutter"],
        "stomp_earthshaker": ["seismic_stomp_boom", "earth_fissure_crack", "debris_scatter_rumble", "payal_ghungroo_chime"],
    },
    "saree_kicks": {
        "styles": {
            "nivi": "Flowing 7-pleat layered silk accordion fan with sculpted S-curved billow, double-bordered golden zari hem, and dynamic kick-weight sag/flare across side, 3/4, and front views (default for grounded kicks).",
            "veeragachche": "Tucked warrior saree drape hugging the kicking thigh with 6 hip-pivot tension pleats, diagonal golden zari cuff, and sculpted center-tuck kachcha fan (auto-selected for `flying_jump_kick` and `spinning_back_kick` when `saree_style=None`).",
        },
        "multi_arm_retraction": {
            "kwargs": "retract_extra_arms: bool = False, retract_t: float = 0.85",
            "behavior": (
                "When `retract_extra_arms=True`, multi-armed goddesses (`durga` 8-arm, `kali` 4-arm, "
                "`chamunda` 4-arm, or any >2-arm deity) smoothly retract non-essential extra arms into "
                "warm-gold divine shoulder shimmer motes across `front`, `3/4`, and `side` views while "
                "keeping the 2 primary balance/guard arms crisp. Preserves 100% backward compatibility "
                "when `retract_extra_arms=False`."
            ),
        },
        "kick_weight_stages": {
            "anticipation_coil": "0.00-0.26: sharper crouch-and-chamber anticipation, weighted plant-leg hip load, and taut gathered saree pleats.",
            "explosive_extension": "0.26-0.60: explosive hip-pivot whip extension, heel lift, S-curved silk pleat billow, and crisp payal strike glints.",
            "cushioned_settle": "0.60-1.00: controlled landing knee cushion, critically-damped recovery, and 12 Hz on-twos trailing pallu silk boil.",
        },
        "restraint_and_clarity": {
            "ground_dust_cap": "All ground kick-dust and pivot scuffs are strictly clamped to scale <= 0.65 so silhouettes stay clean.",
            "smear_routing": "Kick motion smears and radial front-view burst arcs route strictly along the striking leg/foot path and never cross character faces.",
            "border_safety": "Trailing pallu curves, fighters, and FX anchors clamp inside safe canvas margins for zero border clipping and NaN/Inf safety.",
        },
        "features": [
            "Auto-detection of female/saree figures (`sari`, `royal_sari`, `lehenga`, `ghagra`, `skirt`, `gender='female'`, or named devis/heroines).",
            "Optional multi-arm retraction (`retract_extra_arms=True`, `retract_t=0.85`) dissolving extra arms into warm-gold shoulder shimmer motes.",
            "Counter-motion shoulder-anchored silk pallu trail with 12 Hz on-twos cloth boil, phase lag opposite kick momentum, zero-clip frame clamping, and woven zari tassels.",
            "Distinct `nivi` flowing 7-pleat accordion fan vs `veeragachche` tucked warrior drape with woven golden zari diamond buti hem sweeps.",
            "Golden payal/ghungroo anklet bells and crisp 4/8-point warm-gold strike glints at peak extension (0.26-0.60).",
        ],
    },
}


_VIEW_DISPLAY_LABELS: Dict[str, str] = {
    "side": "Side Profile",
    "three_quarter": "3/4 Perspective",
    "front": "Front Foreshortened",
}

# Warm garment drape tones per canon character for flowing dhoti/sari trails
_CHAR_DRAPE_PALETTE: Dict[str, Tuple[str, str, str]] = {
    "hanuman": ("#e87a24", "#e0b44a", "#c94236"),
    "rama": ("#e8a13a", "#e8c05c", "#c97422"),
    "shiva": ("#c98a4a", "#e0b44a", "#8a5a2c"),
    "durga": ("#c94236", "#e8c05c", "#8e2a22"),
    "chandika": ("#c94236", "#e0b44a", "#8e2a22"),
    "kali": ("#2e3a6a", "#e0b44a", "#2a1f45"),
    "krishna": ("#e8b838", "#fff4ca", "#c8962c"),
    "vishnu": ("#e8a21e", "#ffe27a", "#c8962c"),
    "indra": ("#d95c26", "#e8c05c", "#8e2a22"),
    "ravana": ("#8e2a22", "#e0b44a", "#2c1d12"),
    "mahisha": ("#5c3d28", "#c8962c", "#2c1d12"),
    "raktabija": ("#8e2a22", "#c97422", "#2c1d12"),
    "shumbha": ("#2e3a6a", "#c8962c", "#1f1840"),
    "bali": ("#c8962c", "#e8c05c", "#8a5a2c"),
    "parvati": ("#2e7a56", "#e8c05c", "#1e523a"),
    "lakshmi": ("#c4364a", "#e8c05c", "#82202e"),
    "saraswati": ("#f2e8d2", "#e0b44a", "#c9b492"),
    "chamunda": ("#7a1c28", "#e0b44a", "#4a121c"),
    "satyabhama": ("#d95c26", "#e8c05c", "#8e2a22"),
    "draupadi": ("#a62b38", "#e8c05c", "#6c1c28"),
    "sita": ("#e8a13a", "#ffe27a", "#b86b24"),
    "kaikeyi": ("#7d2e4c", "#e8c05c", "#4d1d32"),
    "radha": ("#d96b43", "#ffe27a", "#9c3e26"),
    "apsara": ("#d96b43", "#e8c05c", "#8e2a22"),
    "indrani": ("#c94236", "#ffe27a", "#8e2a22"),
    "aindri": ("#c94236", "#ffe27a", "#8e2a22"),
    "vaishnavi": ("#e8a21e", "#ffe27a", "#9c5e18"),
    "kaumari": ("#c94236", "#e8c05c", "#8e2a22"),
    "maheshwari": ("#c98a4a", "#e8c05c", "#8a5a2c"),
    "maheshvari": ("#c98a4a", "#e8c05c", "#8a5a2c"),
    "varahi": ("#7a2e40", "#e0b44a", "#4a1828"),
    "brahmani": ("#e8a13a", "#ffe27a", "#a66420"),
    "narasimhi": ("#d95c26", "#ffe27a", "#8e2a22"),
}

_FEMALE_SAREE_CHARS = frozenset({
    "durga", "kali", "chamunda", "chandika", "satyabhama", "draupadi",
    "sita", "lakshmi", "parvati", "kaikeyi", "saraswati", "radha",
    "apsara", "aindri", "indrani", "brahmani", "kaumari", "maheshvari",
    "maheshwari", "narasimhi", "vaishnavi", "varahi", "subhadra",
    "kunti", "gandhari", "savitri", "damayanti", "mandodari", "tara",
    "shakuntala", "ambika", "bhavani", "shakti", "devi",
})

_SAREE_LOWER_GARMENTS = frozenset({"sari", "royal_sari", "lehenga", "ghagra", "skirt"})

_FEMALE_CHAR_ALIASES: Dict[str, Tuple[str, str]] = {
    "satyabhama": ("lakshmi", "#d95c26"),
    "draupadi": ("parvati", "#a62b38"),
    "sita": ("lakshmi", "#e8a13a"),
    "kaikeyi": ("parvati", "#7d2e4c"),
    "radha": ("lakshmi", "#d96b43"),
    "subhadra": ("lakshmi", "#c95a38"),
    "kunti": ("parvati", "#c98a4a"),
    "gandhari": ("parvati", "#8a5a42"),
    "savitri": ("lakshmi", "#d97a36"),
    "damayanti": ("lakshmi", "#c4364a"),
    "mandodari": ("parvati", "#7a2e40"),
    "tara": ("lakshmi", "#b86b3a"),
    "shakuntala": ("parvati", "#d9884a"),
    "ambika": ("durga", "#c94236"),
    "bhavani": ("durga", "#c94236"),
    "shakti": ("durga", "#c94236"),
    "devi": ("durga", "#c94236"),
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
CRACK_UMBER = "#3d2618"

SKIN_DEFAULT_BASE = "#e0a878"
SKIN_DEFAULT_LIGHT = "#f6d3b4"
SKIN_DEFAULT_SHADE = "#b3744a"


# ---------------------------------------------------------------------------
# Sanitizers & Kinematic Math Helpers
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "lk") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "lk") -> str:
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


_EXTENDED_KICK_MOVES: Tuple[str, ...] = KICK_MOVES + (
    "front_push_kick",
    "spinning_back_kick",
)


def _norm_move(move: Any) -> str:
    if not isinstance(move, str):
        return KICK_MOVES[0]
    key = move.strip().lower().replace("-", "_").replace(" ", "_")
    if key in _EXTENDED_KICK_MOVES:
        return key
    aliases = {
        "front_kick": "front_snap_kick",
        "snap_kick": "front_snap_kick",
        "pada_kshepa": "front_snap_kick",
        "push_kick": "front_push_kick",
        "teep": "front_push_kick",
        "teep_kick": "front_push_kick",
        "pada_dhakka": "front_push_kick",
        "roundhouse": "roundhouse_kick",
        "high_kick": "roundhouse_kick",
        "chakra_pada": "roundhouse_kick",
        "spin_kick": "spinning_back_kick",
        "back_kick": "spinning_back_kick",
        "spinning_kick": "spinning_back_kick",
        "reverse_kick": "spinning_back_kick",
        "chakra_prishtha": "spinning_back_kick",
        "flying_kick": "flying_jump_kick",
        "jump_kick": "flying_jump_kick",
        "leap_kick": "flying_jump_kick",
        "akasha_pada": "flying_jump_kick",
        "sweep": "low_sweep_kick",
        "sweep_kick": "low_sweep_kick",
        "low_sweep": "low_sweep_kick",
        "leg_sweep": "low_sweep_kick",
        "stomp": "stomp_earthshaker",
        "earthshaker": "stomp_earthshaker",
        "ground_stomp": "stomp_earthshaker",
        "tandava_stomp": "stomp_earthshaker",
    }
    return aliases.get(key, KICK_MOVES[0])


def _norm_view(view: Any) -> str:
    if view is None:
        return "side"
    v = str(view).strip().lower().replace("_", "-").replace(" ", "-")
    if not v or v in ("side", "profile", "left", "right"):
        return "side"
    if v in ("three-quarter", "3q", "tq", "3/4", "3-4", "threequarter"):
        return "three_quarter"
    if v in ("front", "frontal", "center", "forward"):
        return "front"
    return "side"


def _clamp01(u: float) -> float:
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else u)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) * 0.5


def _bell(p: float, peak: float = 0.5, width: float = 0.28) -> float:
    if width <= 1e-6:
        return 0.0
    z = (p - peak) / width
    return math.exp(-0.5 * z * z)


def _hash01(idx: int, seed: int = 13) -> float:
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{v:.1f}"


def _cloth_boil_12hz(p: float, cycle_s: float = 1.0) -> Tuple[int, float, float]:
    """Quantized 12 Hz on-twos cloth boil harmonic (2-frame holds at 24 fps).

    Returns `(boil_step, boil_sin, boil_cos)` for crisp hand-drawn silk flutter
    with zero high-frequency jitter and guaranteed NaN/Inf safety.
    """
    pu = _clamp01(_sanitize_float(p, 0.5))
    dur = max(0.25, min(10.0, _sanitize_float(cycle_s, 1.0)))
    step = int(math.floor(pu * dur * 12.0 + 1e-6))
    ang = step * 1.48
    return step, math.sin(ang), math.cos(ang + 0.72)


def _kick_phase_envelopes(p: float) -> Dict[str, Any]:
    """Decompose normalized phase `p` in [0, 1] into cinema-grade 3-stage kick kinematics:

    1. Sharper crouch-and-chamber anticipation (`t = 0.00 .. 0.26`):
       Plant leg loads a crisp weighted crouch dip while the kicking knee chambers tightly
       high, shin folds cleanly back, and saree pleats gather with taut tension.
    2. Explosive whip extension (`t = 0.26 .. 0.60`, peak impact `0.38 .. 0.60`):
       Ballistic hip-pivot snap & shin whip extension with crisp impact burst + defender
       recoil, grounded pivot & heel lift, counter-leaning balance, sweeping S-curved
       saree pleat billow, and crisp payal strike glints.
    3. Controlled settle (`t = 0.60 .. 1.00`):
       Smooth leg retraction, weighted landing knee cushion (`cushion`), critically-damped
       recovery (`damped_wave`), and 12 Hz on-twos phase-lagged pallu cloth boil (`cloth_lag`).
    """
    p = _clamp01(_sanitize_float(p, 0.5))

    # Stage label
    if p < 0.26:
        stage = "chamber"
    elif p <= 0.60:
        stage = "whip"
    else:
        stage = "settle"

    # 1. Sharper crouch-and-chamber knee lift: snaps up in 0.00..0.26, holds through 0.60, retracts 0.60..0.92
    if p <= 0.26:
        chamber_knee = _ease_out_cubic(p / 0.26)
    elif p <= 0.60:
        chamber_knee = 1.0
    else:
        chamber_knee = 1.0 - _smoothstep((p - 0.60) / 0.32)

    # Pure chamber-fold weight (peaks sharply during 0.08..0.26 before shin whips open)
    chamber_fold = _smoothstep(p / 0.13) * (1.0 - _smoothstep((p - 0.22) / 0.10))

    # 2. Explosive whip extension: stays coiled in 0.00..0.26, snaps open 0.26..0.38,
    #    holds crisp peak extension 0.38..0.60 with subtle ballistic follow-through, retracts 0.60..0.88
    if p <= 0.26:
        shin_whip = 0.02 * _smoothstep(p / 0.26)
    elif p <= 0.38:
        shin_whip = 0.02 + 0.98 * _ease_out_cubic((p - 0.26) / 0.12)
    elif p <= 0.60:
        u_hold = (p - 0.38) / 0.22
        shin_whip = 1.0 + 0.04 * math.sin(u_hold * math.pi)
    else:
        shin_whip = max(0.0, 1.0 - _ease_in_out_cubic((p - 0.60) / 0.28))

    # Crisp impact burst & defender recoil envelope (peaks cleanly at 0.38..0.60)
    if p < 0.32:
        impact_burst = 0.0
    elif p <= 0.38:
        impact_burst = _ease_out_cubic((p - 0.32) / 0.06)
    elif p <= 0.60:
        u_imp = (p - 0.38) / 0.22
        impact_burst = 1.0 - 0.06 * (u_imp ** 2)
    else:
        impact_burst = max(0.0, 0.94 * (1.0 - _smoothstep((p - 0.60) / 0.24)))

    # Defender recoil envelope (snaps back at 0.38..0.64, recovers cleanly 0.64..1.0)
    if p < 0.34:
        recoil_env = 0.0
    elif p <= 0.42:
        recoil_env = _ease_out_cubic((p - 0.34) / 0.08)
    elif p <= 0.64:
        recoil_env = 1.0
    else:
        recoil_env = max(0.0, 1.0 - 0.66 * _smoothstep((p - 0.64) / 0.36))

    # 3. Controlled settle (0.60..1.00) & sharper crouch anticipation dip (0.00..0.26)
    settle_u = _clamp01((p - 0.60) / 0.40)
    cushion = math.sin(settle_u * math.pi) ** 1.30 if p > 0.60 else 0.0
    antic_dip = (math.sin(_clamp01(p / 0.26) * math.pi) ** 1.15) if p < 0.26 else 0.0
    damped_wave = (
        math.exp(-3.8 * settle_u) * math.sin(settle_u * math.pi * 2.2)
        if p > 0.60
        else 0.0
    )

    # Signed hip-pivot weight curve: sharper negative crouch coil -> explosive whip -> controlled settle
    hip_pivot_env = -0.42 * antic_dip + min(1.0, shin_whip) + 0.14 * damped_wave

    # Phase-lagged secondary motion for dhoti/sari cloth tail (lags ~0.09 behind kick whip)
    p_lag = _clamp01(p - 0.09)
    if p_lag <= 0.26:
        cloth_lag = 0.22 * _smoothstep(p_lag / 0.26)
    elif p_lag <= 0.60:
        cloth_lag = 0.22 + 0.78 * _ease_out_cubic((p_lag - 0.26) / 0.34)
    else:
        u_cl = _clamp01((p_lag - 0.60) / 0.40)
        cloth_lag = max(
            0.0,
            (1.0 - _smoothstep(u_cl)) * 0.96
            + 0.15 * math.exp(-3.0 * u_cl) * math.sin(u_cl * math.pi * 2.4),
        )

    # Grounded supporting-leg pivot & heel-lift envelope
    if p <= 0.26:
        heel_lift_env = 0.32 * _smoothstep(p / 0.26)
    elif p <= 0.60:
        heel_lift_env = 0.32 + 0.68 * _ease_out_cubic((p - 0.26) / 0.14)
    else:
        heel_lift_env = max(0.0, 1.0 - _smoothstep((p - 0.60) / 0.26))

    boil_step, boil_sin, boil_cos = _cloth_boil_12hz(p, cycle_s=1.0)

    return {
        "stage": stage,
        "chamber_knee": chamber_knee,
        "chamber_fold": chamber_fold,
        "shin_whip": min(1.04, shin_whip),
        "impact_burst": impact_burst,
        "recoil_env": recoil_env,
        "settle_u": settle_u,
        "cushion": cushion,
        "antic_dip": antic_dip,
        "damped_wave": damped_wave,
        "hip_pivot_env": hip_pivot_env,
        "cloth_lag": cloth_lag,
        "heel_lift_env": heel_lift_env,
        "boil_step_12hz": boil_step,
        "boil_sin": boil_sin,
        "boil_cos": boil_cos,
    }


def _starburst_path(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 9,
    rot_deg: float = 0.0,
    seed: int = 7,
) -> str:
    """Hand-wobbled warm-crayon impact burst star path."""
    pts: List[str] = []
    step = math.pi / points
    rot = math.radians(rot_deg)
    for i in range(points * 2):
        ang = rot + i * step
        jitter = 0.86 + 0.26 * _hash01(i, seed)
        rad = (r_outer if i % 2 == 0 else r_inner) * jitter
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad
        pts.append(f"{'M' if i == 0 else 'L'}{_fmt(px)},{_fmt(py)}")
    pts.append("Z")
    return " ".join(pts)


def _tapered_arc_path(pts: List[Tuple[float, float]], max_hw: float = 24.0) -> str:
    """Convert an ordered polyline (tail -> leading foot tip) into a tapered crescent smear."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        profile = (u ** 1.25) * (1.0 - 0.56 * max(0.0, (u - 0.76) / 0.24) ** 1.35)
        hw = max_hw * profile
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))

    def _seg(pl: List[Tuple[float, float]]) -> str:
        out: List[str] = []
        for idx in range(1, len(pl) - 1):
            mx = 0.5 * (pl[idx][0] + pl[idx + 1][0])
            my = 0.5 * (pl[idx][1] + pl[idx + 1][1])
            out.append(f"Q{_fmt(pl[idx][0])},{_fmt(pl[idx][1])} {_fmt(mx)},{_fmt(my)}")
        return " ".join(out)

    rp = list(reversed(right_pts))
    return (
        f"M{_fmt(pts[0][0])},{_fmt(pts[0][1])} "
        f"{_seg(left_pts)} "
        f"L{_fmt(pts[-1][0])},{_fmt(pts[-1][1])} "
        f"{_seg(rp)} "
        f"L{_fmt(pts[0][0])},{_fmt(pts[0][1])} Z"
    )


# ---------------------------------------------------------------------------
# 1. POSE ENGINE: kick_pose_dict (Cinema-Grade 3-Stage Kinematics)
# ---------------------------------------------------------------------------


def kick_pose_dict(
    move: str,
    phase: float = 0.5,
    role: str = "attacker",
    flip: bool = False,
    view: str = "side",
    unarmed: bool = True,
) -> Dict[str, Any]:
    """Compute cinema-grade celestial kick kinematics & `canon_pose_hook`-compatible pose dict.

    Implements 3-stage martial motion across all kicks (`front_snap_kick`, `front_push_kick`,
    `roundhouse_kick`, `spinning_back_kick`, `flying_jump_kick`, `low_sweep_kick`,
    `stomp_earthshaker`):
      - Stage 1 (`t=0.00..0.28`): Chambering anticipation (knee snaps high while shin folds
        tightly back, plant knee loads weight over the ball of the foot).
      - Stage 2 (`t=0.28..0.65`, peak `0.42..0.65`): Clean hip/knee/shin alignment,
        counter-leaning torso balance, grounded pivot foot with heel lift, and crisp
        defender knockback + recoil tilt.
      - Stage 3 (`t=0.65..1.00`): Retraction, landing cushion & damped settle with cloth lag.
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    is_def = str(role or "attacker").strip().lower() == "defender"
    is_flip = bool(flip)
    fc = -1 if is_flip else 1

    env = _kick_phase_envelopes(p)
    ch_knee = env["chamber_knee"]
    ch_fold = env["chamber_fold"]
    whip = env["shin_whip"]
    imp = env["impact_burst"]
    rec = env["recoil_env"]
    cushion = env["cushion"]
    antic_dip = env["antic_dip"]
    damped = env["damped_wave"]
    cloth_lag = env["cloth_lag"]
    heel_env = env["heel_lift_env"]

    kick_side = "R" if is_flip else "L"
    plant_side = "L" if is_flip else "R"

    # Defaults (athletic martial guard)
    k_thigh, k_shin, k_lift, k_foot = 18.0, -10.0, 0.0, 0.0
    p_thigh, p_shin, p_lift, p_foot = 8.0, -12.0, 0.0, 0.0
    plant_heel_lift_deg = 0.0
    plant_pivot_deg = 0.0
    body_tilt_deg = 0.0
    recoil_dx_px = 0.0

    u_l, f_l = 32.0, -84.0
    u_r, f_r = -38.0, -70.0
    hand_l, hand_r = "fist", "fist"

    torso_lean = -4.0 * fc
    jump_y = 0.0
    bob_dy = 0.0
    head_tilt = -3.0 * fc
    head_nod_dy = 0.0
    expr = "fierce"
    brow_dy = 5.5
    mouth = "shout"
    mouth_open = 0.52
    eye_pop = 1.10
    cloth_sway = 20.0 * fc
    hair_sway = -16.0 * fc
    pallu_sway = 22.0 * fc
    impact_env = whip

    if mv in ("front_snap_kick", "front_push_kick"):
        is_push = (mv == "front_push_kick")
        if not is_def:
            # Stage 1 (0.00-0.28): Crisp knee chamber (+80 deg thigh, -50 deg tucked shin)
            # Stage 2 (0.42-0.65): Straight anatomical hip->knee->shin alignment (~90/92 deg)
            # Grounded plant leg: slight forward thigh (+10) & rear shin (-14), lift=0 so foot stays grounded
            k_thigh = 16.0 + (66.0 if not is_push else 62.0) * ch_knee + (10.0 if not is_push else 12.0) * whip + 4.0 * cushion + 2.0 * damped
            k_shin = -14.0 - 40.0 * ch_fold + (106.0 if not is_push else 104.0) * whip - 14.0 * cushion
            k_lift = 0.08 * ch_fold + 0.04 * whip
            k_foot = -24.0 * ch_fold + (26.0 if not is_push else 34.0) * whip - 4.0 * cushion

            p_thigh = 8.0 + 15.0 * antic_dip + 5.0 * whip + 12.0 * cushion
            p_shin = -12.0 - 20.0 * antic_dip - 7.0 * whip - 18.0 * cushion
            p_lift = 0.0
            plant_heel_lift_deg = (15.0 if not is_push else 18.0) * heel_env
            plant_pivot_deg = (24.0 if not is_push else 28.0) * heel_env
            p_foot = plant_heel_lift_deg - 3.0 * cushion

            u_l = 34.0 - 18.0 * ch_fold + 42.0 * whip - 8.0 * cushion + 3.0 * damped
            f_l = -88.0 - 18.0 * ch_fold - 16.0 * whip + 8.0 * cushion
            u_r = -28.0 + 14.0 * ch_fold - 46.0 * whip + 6.0 * cushion - 3.0 * damped
            f_r = -78.0 - 14.0 * ch_fold - 12.0 * whip + 10.0 * cushion
            hand_l, hand_r = "fist", "open" if whip > 0.45 else "fist"

            body_tilt_deg = (5.0 * ch_fold - (15.0 if not is_push else 18.0) * whip + 4.0 * cushion + 1.5 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = 8.0 * antic_dip - 6.0 * whip + 10.0 * cushion + 2.0 * damped
            bob_dy = jump_y
            head_tilt = (-3.0 * ch_fold + 10.0 * whip - 2.0 * cushion) * fc
            expr = "fierce"
            mouth = "shout" if whip > 0.35 else "tense"
            mouth_open = _lerp(0.24, 0.74, max(whip, 0.35 * ch_fold))
            cloth_sway = (12.0 + 34.0 * cloth_lag + 6.0 * damped) * fc
            hair_sway = (-12.0 - 24.0 * cloth_lag - 4.0 * damped) * fc
            pallu_sway = (14.0 + 38.0 * cloth_lag + 7.0 * damped) * fc
        else:
            impact_env = rec
            k_thigh = _lerp(14.0, 28.0, rec)
            k_shin = _lerp(-14.0, 8.0, rec)
            k_lift = 0.08 * rec
            k_foot = -10.0 * rec
            p_thigh = _lerp(-10.0, -24.0, rec)
            p_shin = _lerp(-14.0, -24.0, rec)
            p_lift = 0.0
            p_foot = 10.0 * rec
            u_l = _lerp(28.0, -68.0, rec)
            f_l = _lerp(-86.0, -108.0, rec)
            u_r = _lerp(-24.0, 58.0, rec)
            f_r = _lerp(-82.0, -96.0, rec)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = (-16.0 if not is_push else -20.0) * rec * fc
            recoil_dx_px = (-36.0 if not is_push else -48.0) * rec * fc
            torso_lean = body_tilt_deg
            jump_y = -12.0 * rec + 6.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 18.0, rec) * fc
            expr = "shocked" if rec > 0.40 else "angry"
            mouth = "shout"
            mouth_open = _lerp(0.26, 0.78, rec)
            eye_pop = 1.18
            cloth_sway = (-30.0 * rec - 8.0 * cloth_lag) * fc
            hair_sway = (26.0 * rec + 6.0 * cloth_lag) * fc

    elif mv == "roundhouse_kick":
        if not is_def:
            # Stage 1: High open-hip chamber (+88 thigh, -54 folded shin)
            # Stage 2: High crescent whip (+108 thigh, +110 straight shin), strong counter-lean (-19 deg),
            #          grounded pivot foot on ball of foot
            k_thigh = 18.0 + 70.0 * ch_knee + 20.0 * whip + 6.0 * cushion + 2.5 * damped
            k_shin = -16.0 - 40.0 * ch_fold + 126.0 * whip - 16.0 * cushion
            k_lift = 0.10 * ch_fold + 0.06 * whip
            k_foot = -18.0 * ch_fold + 28.0 * whip - 4.0 * cushion

            p_thigh = 10.0 + 15.0 * antic_dip + 5.0 * whip + 12.0 * cushion
            p_shin = -14.0 - 20.0 * antic_dip - 7.0 * whip - 18.0 * cushion
            p_lift = 0.0
            plant_heel_lift_deg = 22.0 * heel_env
            plant_pivot_deg = 48.0 * heel_env
            p_foot = plant_heel_lift_deg - 4.0 * cushion

            u_l = 38.0 - 20.0 * ch_fold + 50.0 * whip - 10.0 * cushion + 3.5 * damped
            f_l = -90.0 - 18.0 * ch_fold - 20.0 * whip + 12.0 * cushion
            u_r = -32.0 + 18.0 * ch_fold - 56.0 * whip + 10.0 * cushion - 3.5 * damped
            f_r = -76.0 - 12.0 * ch_fold + 26.0 * whip - 8.0 * cushion
            hand_l, hand_r = "open", "fist"

            body_tilt_deg = (5.0 * ch_fold - 19.0 * whip + 5.0 * cushion + 2.0 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = 8.0 * antic_dip - 10.0 * whip + 11.0 * cushion + 2.2 * damped
            bob_dy = jump_y
            head_tilt = (-4.0 * ch_fold + 14.0 * whip - 3.0 * cushion) * fc
            expr = "fierce"
            brow_dy = 6.5
            mouth = "shout" if whip > 0.30 else "tense"
            mouth_open = _lerp(0.28, 0.80, max(whip, 0.35 * ch_fold))
            eye_pop = 1.15
            cloth_sway = (18.0 + 42.0 * cloth_lag + 8.0 * damped) * fc
            hair_sway = (-16.0 - 32.0 * cloth_lag - 6.0 * damped) * fc
            pallu_sway = (22.0 + 44.0 * cloth_lag + 8.0 * damped) * fc
        else:
            impact_env = rec
            k_thigh = _lerp(16.0, 34.0, rec)
            k_shin = _lerp(-14.0, 12.0, rec)
            k_lift = 0.12 * rec
            k_foot = -12.0 * rec
            p_thigh = _lerp(-12.0, -26.0, rec)
            p_shin = _lerp(-14.0, -24.0, rec)
            p_lift = 0.0
            p_foot = 8.0 * rec
            u_l = _lerp(-38.0, -104.0, rec)
            f_l = _lerp(-112.0, -62.0, rec)
            u_r = _lerp(32.0, -84.0, rec)
            f_r = _lerp(-96.0, -50.0, rec)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = -21.0 * rec * fc
            recoil_dx_px = -44.0 * rec * fc
            torso_lean = body_tilt_deg
            jump_y = -18.0 * rec + 8.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 22.0, rec) * fc
            expr = "shocked" if rec > 0.38 else "angry"
            mouth_open = _lerp(0.30, 0.82, rec)
            eye_pop = 1.20
            cloth_sway = (-36.0 * rec - 10.0 * cloth_lag) * fc
            hair_sway = (32.0 * rec + 8.0 * cloth_lag) * fc

    elif mv == "spinning_back_kick":
        if not is_def:
            # Stage 1: Tight rotational coil chamber (+78 thigh, -56 folded shin, forward dip)
            # Stage 2: Explosive reverse-pivot heel thrust (+86 thigh, +90 straight shin),
            #          deep counter-lean (-21 deg) over grounded pivot foot
            k_thigh = 14.0 + 64.0 * ch_knee + 10.0 * whip + 5.0 * cushion + 2.5 * damped
            k_shin = -16.0 - 44.0 * ch_fold + 106.0 * whip - 16.0 * cushion
            k_lift = 0.08 * ch_fold + 0.04 * whip
            k_foot = -20.0 * ch_fold + 36.0 * whip - 4.0 * cushion

            p_thigh = 12.0 + 17.0 * antic_dip + 7.0 * whip + 12.0 * cushion
            p_shin = -16.0 - 22.0 * antic_dip - 9.0 * whip - 18.0 * cushion
            p_lift = 0.0
            plant_heel_lift_deg = 24.0 * heel_env
            plant_pivot_deg = 60.0 * heel_env
            p_foot = plant_heel_lift_deg - 4.0 * cushion

            u_l = 44.0 - 26.0 * ch_fold + 54.0 * whip - 12.0 * cushion
            f_l = -94.0 - 14.0 * ch_fold - 18.0 * whip + 10.0 * cushion
            u_r = -42.0 + 22.0 * ch_fold - 58.0 * whip + 12.0 * cushion
            f_r = -82.0 - 10.0 * ch_fold + 24.0 * whip - 8.0 * cushion
            hand_l, hand_r = "fist", "open"

            body_tilt_deg = (8.0 * ch_fold - 21.0 * whip + 6.0 * cushion + 2.2 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = 10.0 * antic_dip - 8.0 * whip + 12.0 * cushion + 2.4 * damped
            bob_dy = jump_y
            head_tilt = (-6.0 * ch_fold + 16.0 * whip - 4.0 * cushion) * fc
            expr = "fierce"
            brow_dy = 7.0
            mouth = "shout" if whip > 0.28 else "tense"
            mouth_open = _lerp(0.28, 0.82, max(whip, 0.35 * ch_fold))
            eye_pop = 1.16
            cloth_sway = (22.0 + 48.0 * cloth_lag + 8.0 * damped) * fc
            hair_sway = (-20.0 - 38.0 * cloth_lag - 6.0 * damped) * fc
            pallu_sway = (26.0 + 50.0 * cloth_lag + 8.0 * damped) * fc
        else:
            impact_env = rec
            k_thigh = _lerp(16.0, 38.0, rec)
            k_shin = _lerp(-12.0, 18.0, rec)
            k_lift = 0.16 * rec
            k_foot = -14.0 * rec
            p_thigh = _lerp(-14.0, -30.0, rec)
            p_shin = _lerp(-14.0, -30.0, rec)
            p_lift = 0.08 * rec
            p_foot = 12.0 * rec
            u_l = _lerp(30.0, -110.0, rec)
            f_l = _lerp(-84.0, -48.0, rec)
            u_r = _lerp(-28.0, -96.0, rec)
            f_r = _lerp(-86.0, -52.0, rec)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = -23.0 * rec * fc
            recoil_dx_px = -52.0 * rec * fc
            torso_lean = body_tilt_deg
            jump_y = -26.0 * rec + 8.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 24.0, rec) * fc
            expr = "shocked" if rec > 0.35 else "angry"
            mouth_open = _lerp(0.32, 0.84, rec)
            eye_pop = 1.20
            cloth_sway = (-40.0 * rec - 10.0 * cloth_lag) * fc
            hair_sway = (34.0 * rec + 8.0 * cloth_lag) * fc

    elif mv == "flying_jump_kick":
        air = math.sin(_clamp01((p - 0.08) / 0.66) * math.pi) if 0.08 <= p <= 0.74 else 0.0
        impact_env = max(whip, 0.55 * air)
        if not is_def:
            # Stage 1 (0.00-0.28): Coiled takeoff crouch -> explosive knee chamber
            # Stage 2 (0.42-0.65): Straight laser-aligned lead leg (+94/+94) +
            #                      athletically TUCKED trail knee (+34 thigh, -108 shin) under torso!
            # Stage 3 (0.65-1.00): Deep landing cushion crouch + damped spring recovery
            k_thigh = 20.0 + 64.0 * ch_knee + 10.0 * whip + 14.0 * cushion + 2.5 * damped
            k_shin = -16.0 - 44.0 * ch_fold + 110.0 * whip - 24.0 * cushion
            k_lift = 0.12 * air + 0.06 * ch_fold
            k_foot = -18.0 * ch_fold + 28.0 * whip - 6.0 * cushion

            # Athletically tucked trail knee under body (NOT flung backward like a broken wing!)
            p_thigh = 10.0 + 18.0 * antic_dip + 24.0 * whip + 18.0 * cushion
            p_shin = -16.0 - 24.0 * antic_dip - 92.0 * whip - 30.0 * cushion
            p_lift = 0.16 * air + 0.06 * ch_fold
            plant_heel_lift_deg = 22.0 * ch_fold + 10.0 * air
            plant_pivot_deg = 26.0 * heel_env
            p_foot = 18.0 * ch_fold - 22.0 * air + 8.0 * cushion

            u_l = 40.0 - 24.0 * ch_fold + 52.0 * whip - 18.0 * cushion + 3.5 * damped
            f_l = -82.0 - 14.0 * ch_fold + 42.0 * whip - 12.0 * cushion
            u_r = -38.0 + 18.0 * ch_fold - 56.0 * whip + 16.0 * cushion - 3.5 * damped
            f_r = -68.0 - 14.0 * ch_fold + 36.0 * whip - 14.0 * cushion
            hand_l, hand_r = "fist", "open"

            body_tilt_deg = (10.0 * antic_dip + 6.0 * ch_fold - 18.0 * whip + 10.0 * cushion + 2.2 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = 22.0 * antic_dip - 108.0 * (0.42 * air + 0.58 * whip) + 20.0 * cushion + 2.6 * damped
            bob_dy = jump_y
            head_tilt = (-5.0 * ch_fold + 14.0 * whip - 5.0 * cushion) * fc
            expr = "fierce"
            brow_dy = 7.0
            mouth = "shout"
            mouth_open = _lerp(0.34, 0.86, max(whip, 0.45 * air))
            eye_pop = 1.16
            cloth_sway = (24.0 + 50.0 * cloth_lag + 9.0 * damped) * fc
            hair_sway = (-22.0 - 42.0 * cloth_lag - 7.0 * damped) * fc
            pallu_sway = (28.0 + 52.0 * cloth_lag + 9.0 * damped) * fc
        else:
            impact_env = rec
            k_thigh = _lerp(16.0, 44.0, rec)
            k_shin = _lerp(-12.0, 26.0, rec)
            k_lift = 0.22 * rec
            k_foot = -18.0 * rec
            p_thigh = _lerp(-14.0, -34.0, rec)
            p_shin = _lerp(-14.0, -44.0, rec)
            p_lift = 0.18 * rec
            p_foot = 14.0 * rec
            u_l = _lerp(32.0, -118.0, rec)
            f_l = _lerp(-84.0, -40.0, rec)
            u_r = _lerp(-28.0, -106.0, rec)
            f_r = _lerp(-88.0, -46.0, rec)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = -24.0 * rec * fc
            recoil_dx_px = -54.0 * rec * fc
            torso_lean = body_tilt_deg
            jump_y = -38.0 * rec + 10.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 24.0, rec) * fc
            expr = "shocked" if rec > 0.35 else "angry"
            mouth_open = _lerp(0.32, 0.84, rec)
            eye_pop = 1.20
            cloth_sway = (-42.0 * rec - 10.0 * cloth_lag) * fc
            hair_sway = (36.0 * rec + 8.0 * cloth_lag) * fc

    elif mv == "low_sweep_kick":
        if not is_def:
            # Stage 1: Drop into deep athletic crouch on ball of plant foot (p_thigh > 0, p_shin < 0!)
            # Stage 2: Straight ground-skimming sweep leg (+68 thigh, +72 shin) with counter-leaning torso
            crouch_env = max(0.75 * ch_knee, whip, 0.45 * cushion)
            k_thigh = 18.0 + 36.0 * ch_knee + 14.0 * whip + 8.0 * cushion
            k_shin = -16.0 - 44.0 * ch_fold + 88.0 * whip - 22.0 * cushion
            k_lift = 0.04 * ch_fold
            k_foot = -12.0 * ch_fold + 24.0 * whip - 4.0 * cushion

            # Grounded deep martial crouch: thigh forward (+52), shin folded back (-74), lift=0
            p_thigh = 10.0 + 44.0 * crouch_env
            p_shin = -14.0 - 62.0 * crouch_env
            p_lift = 0.0
            plant_heel_lift_deg = 20.0 * heel_env
            plant_pivot_deg = 52.0 * heel_env
            p_foot = plant_heel_lift_deg + 4.0 * cushion

            u_l = 34.0 + 10.0 * ch_fold - 24.0 * whip + 8.0 * cushion
            f_l = -64.0 - 16.0 * ch_fold + 48.0 * whip - 10.0 * cushion
            u_r = -38.0 + 14.0 * ch_fold - 68.0 * whip + 14.0 * cushion - 3.5 * damped
            f_r = -78.0 - 12.0 * ch_fold + 34.0 * whip - 8.0 * cushion
            hand_l, hand_r = "open", "fist"

            body_tilt_deg = (10.0 * ch_fold - 18.0 * whip + 8.0 * cushion + 2.0 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = 42.0 * ch_fold + 58.0 * whip + 24.0 * cushion + 2.8 * damped
            bob_dy = jump_y
            head_tilt = (-4.0 * ch_fold + 14.0 * whip - 3.0 * cushion) * fc
            expr = "fierce"
            brow_dy = 6.0
            mouth = "shout" if whip > 0.30 else "tense"
            mouth_open = _lerp(0.24, 0.66, max(whip, 0.30 * ch_fold))
            cloth_sway = (18.0 + 40.0 * cloth_lag + 7.0 * damped) * fc
            hair_sway = (-16.0 - 28.0 * cloth_lag - 5.0 * damped) * fc
            pallu_sway = (22.0 + 42.0 * cloth_lag + 7.0 * damped) * fc
        else:
            impact_env = rec
            k_thigh = _lerp(16.0, 56.0, rec)
            k_shin = _lerp(-10.0, 42.0, rec)
            k_lift = 0.28 * rec
            k_foot = -20.0 * rec
            p_thigh = _lerp(-12.0, 20.0, rec)
            p_shin = _lerp(-14.0, -34.0, rec)
            p_lift = 0.20 * rec
            p_foot = -14.0 * rec
            u_l = _lerp(34.0, -124.0, rec)
            f_l = _lerp(-82.0, -34.0, rec)
            u_r = _lerp(-30.0, -110.0, rec)
            f_r = _lerp(-86.0, -38.0, rec)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = -22.0 * rec * fc
            recoil_dx_px = -38.0 * rec * fc
            torso_lean = body_tilt_deg
            jump_y = -42.0 * rec + 8.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 20.0, rec) * fc
            expr = "shocked" if rec > 0.35 else "angry"
            mouth_open = _lerp(0.28, 0.80, rec)
            eye_pop = 1.20
            cloth_sway = (-34.0 * rec - 8.0 * cloth_lag) * fc
            hair_sway = (28.0 * rec + 6.0 * cloth_lag) * fc

    else:  # "stomp_earthshaker"
        stomp_lift = _ease_out_cubic(p / 0.28) if p <= 0.28 else (1.0 - _ease_out_cubic((p - 0.28) / 0.16))
        stomp_slam = 0.0 if p <= 0.28 else (_ease_out_cubic((p - 0.28) / 0.16) if p <= 0.65 else (1.0 - 0.35 * _smoothstep((p - 0.65) / 0.35)))
        impact_env = max(0.50 * stomp_lift, stomp_slam)
        if not is_def:
            k_thigh = 20.0 + 76.0 * stomp_lift + 22.0 * stomp_slam + 10.0 * cushion
            k_shin = -14.0 - 30.0 * stomp_lift + 22.0 * stomp_slam - 18.0 * cushion
            k_lift = 0.42 * stomp_lift
            k_foot = -18.0 * stomp_lift + 6.0 * stomp_slam

            p_thigh = 6.0 + 6.0 * stomp_lift - 14.0 * stomp_slam + 10.0 * cushion
            p_shin = -12.0 - 10.0 * stomp_lift - 18.0 * stomp_slam - 16.0 * cushion
            p_lift = 0.0
            plant_heel_lift_deg = 14.0 * stomp_lift
            plant_pivot_deg = 18.0 * stomp_lift
            p_foot = plant_heel_lift_deg + 6.0 * stomp_slam

            u_l = -18.0 - 104.0 * stomp_lift + 68.0 * stomp_slam - 14.0 * cushion + 3.5 * damped
            f_l = -72.0 + 32.0 * stomp_lift - 22.0 * stomp_slam + 10.0 * cushion
            u_r = -26.0 - 102.0 * stomp_lift - 36.0 * stomp_slam + 12.0 * cushion - 3.5 * damped
            f_r = -70.0 + 34.0 * stomp_lift - 18.0 * stomp_slam + 10.0 * cushion
            hand_l, hand_r = "fist", "fist"

            body_tilt_deg = (-12.0 * stomp_lift + 12.0 * stomp_slam - 4.0 * cushion + 1.8 * damped) * fc
            torso_lean = body_tilt_deg
            jump_y = -42.0 * stomp_lift + 16.0 * stomp_slam + 12.0 * cushion + 2.5 * damped
            bob_dy = jump_y
            head_tilt = (-8.0 * stomp_lift + 8.0 * stomp_slam - 3.0 * cushion) * fc
            expr = "fierce"
            brow_dy = 7.5
            mouth = "shout"
            mouth_open = _lerp(0.36, 0.88, max(stomp_slam, 0.55 * stomp_lift))
            eye_pop = 1.16
            cloth_sway = (18.0 + 38.0 * cloth_lag + 8.0 * damped) * fc
            hair_sway = (-20.0 - 34.0 * cloth_lag - 6.0 * damped) * fc
            pallu_sway = (24.0 + 42.0 * cloth_lag + 8.0 * damped) * fc
        else:
            jolt = rec
            impact_env = jolt
            k_thigh = _lerp(16.0, 42.0, jolt)
            k_shin = _lerp(-12.0, -26.0, jolt)
            k_lift = 0.28 * jolt
            k_foot = -18.0 * jolt
            p_thigh = _lerp(-14.0, -32.0, jolt)
            p_shin = _lerp(-14.0, -44.0, jolt)
            p_lift = 0.22 * jolt
            p_foot = 14.0 * jolt
            u_l = _lerp(30.0, -114.0, jolt)
            f_l = _lerp(-86.0, -44.0, jolt)
            u_r = _lerp(-28.0, -100.0, jolt)
            f_r = _lerp(-88.0, -50.0, jolt)
            hand_l, hand_r = "open", "open"
            body_tilt_deg = -18.0 * jolt * fc
            recoil_dx_px = -34.0 * jolt * fc
            torso_lean = body_tilt_deg
            jump_y = -48.0 * jolt + 8.0 * cushion
            bob_dy = jump_y
            head_tilt = _lerp(0.0, 18.0, jolt) * fc
            expr = "shocked" if jolt > 0.36 else "angry"
            mouth_open = _lerp(0.30, 0.80, jolt)
            eye_pop = 1.20
            cloth_sway = (-34.0 * jolt - 8.0 * cloth_lag) * fc
            hair_sway = (30.0 * jolt + 6.0 * cloth_lag) * fc

    # View-specific 2.5D perspective & foreshortening modulation
    hip_twist_deg = 0.0
    foreshorten_scale = 1.0
    gaze_vec: Tuple[float, float] = (0.38 * fc, -0.06)

    if vw == "three_quarter":
        torso_lean *= 0.84
        body_tilt_deg *= 0.82
        base_twist = 38.0 if mv in ("roundhouse_kick", "spinning_back_kick", "low_sweep_kick") else 26.0
        hip_twist_deg = (-base_twist if is_def else base_twist) * (0.45 + 0.55 * impact_env) * fc
        foreshorten_scale = 1.06 + 0.16 * impact_env
        gaze_vec = (0.28 * fc, -0.04)
        if mv == "stomp_earthshaker" and not is_def:
            k_lift = max(k_lift, 0.24 * (1.0 - 0.45 * cushion) + 0.12 * impact_env)
            k_thigh = max(k_thigh, 68.0)
    elif vw == "front":
        torso_lean *= 0.56
        body_tilt_deg *= 0.55
        recoil_dx_px *= 0.65
        u_l *= 0.86
        u_r *= 0.86
        hip_twist_deg = (18.0 if mv in ("roundhouse_kick", "spinning_back_kick", "low_sweep_kick") else 8.0) * (0.4 + 0.6 * impact_env) * fc
        foreshorten_scale = (1.12 + 0.54 * impact_env) if not is_def else (0.92 - 0.08 * impact_env)
        gaze_vec = (0.04 * fc, -0.02)

    kick_leg_spec = {
        "thigh": round(k_thigh, 2),
        "shin": round(k_shin, 2),
        "lift": round(max(0.0, min(1.0, k_lift)), 3),
        "foot": round(k_foot, 2),
    }
    plant_leg_spec = {
        "thigh": round(p_thigh, 2),
        "shin": round(p_shin, 2),
        "lift": round(max(0.0, min(1.0, p_lift)), 3),
        "foot": round(p_foot, 2),
    }
    legs_dict: Dict[str, Dict[str, float]] = {
        kick_side: kick_leg_spec,
        plant_side: plant_leg_spec,
    }

    l_leg = legs_dict["L"]
    r_leg = legs_dict["R"]
    l_knee = round(l_leg["thigh"] - l_leg["shin"], 2)
    r_knee = round(r_leg["thigh"] - r_leg["shin"], 2)
    kick_knee = round(k_thigh - k_shin, 2)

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

    boil_sin = float(env.get("boil_sin", 0.0))
    boil_cos = float(env.get("boil_cos", 0.0))
    drape_flow = {
        "sway_deg": round(cloth_sway * 0.85, 2),
        "lift_dy": round(min(0.0, jump_y * 0.35) - k_lift * 26.0 - cloth_lag * 14.0, 2),
        "trail_len": round(64.0 + abs(k_thigh) * 0.72 + cloth_lag * 44.0 + abs(jump_y) * 0.38, 2),
        "flutter": round(boil_sin * (6.5 + 5.5 * cloth_lag) + 4.0 * damped, 2),
        "lag_env": round(cloth_lag, 3),
        "wave_phase": round(p * math.pi * 2.4, 3),
        "boil_step_12hz": int(env.get("boil_step_12hz", 0)),
        "boil_sin": round(boil_sin, 4),
        "boil_cos": round(boil_cos, 4),
    }

    kinematics_meta = {
        "stage": env["stage"],
        "chamber_env": round(ch_knee, 3),
        "chamber_fold": round(ch_fold, 3),
        "whip_env": round(whip, 3),
        "impact_burst": round(imp, 3),
        "recoil_env": round(rec, 3),
        "cushion_env": round(cushion, 3),
        "damped_wave": round(damped, 3),
        "cloth_lag_env": round(cloth_lag, 3),
        "plant_heel_lift_deg": round(plant_heel_lift_deg, 2),
        "plant_pivot_deg": round(plant_pivot_deg, 2),
        "body_tilt_deg": round(body_tilt_deg, 2),
        "recoil_dx_px": round(recoil_dx_px, 2),
    }

    return {
        "move": mv,
        "phase": round(p, 4),
        "role": "defender" if is_def else "attacker",
        "flip": is_flip,
        "facing": fc,
        "view": vw,
        "view_label": _VIEW_DISPLAY_LABELS.get(vw, "Side Profile"),
        "hip_twist_deg": round(hip_twist_deg, 2),
        "foreshorten_scale": round(foreshorten_scale, 3),
        "hide_hand_weapon": bool(unarmed),
        "unarmed": bool(unarmed),
        "keep_weapons": not bool(unarmed),
        "arms": arms_spec,
        "arm_angles": {
            "L": (round(u_l, 2), round(f_l, 2)),
            "R": (round(u_r, 2), round(f_r, 2)),
        },
        "shoulder_l": round(u_l, 2),
        "elbow_l": round(f_l, 2),
        "shoulder_r": round(u_r, 2),
        "elbow_r": round(f_r, 2),
        "legs": legs_dict,
        "kicking_leg": kick_side,
        "plant_leg": plant_side,
        "hip_angle": round(k_thigh, 2),
        "knee_angle": kick_knee,
        "ankle_angle": round(k_foot, 2),
        "l_hip": round(l_leg["thigh"], 2),
        "r_hip": round(r_leg["thigh"], 2),
        "l_knee": l_knee,
        "r_knee": r_knee,
        "l_ankle": round(l_leg["foot"], 2),
        "r_ankle": round(r_leg["foot"], 2),
        "torso_lean": round(torso_lean, 2),
        "lean": round(torso_lean, 2),
        "tilt": round(torso_lean, 2),
        "jump_y": round(jump_y, 2),
        "bob_dy": round(bob_dy, 2),
        "head_tilt": round(head_tilt, 2),
        "head_nod_dy": round(head_nod_dy, 2),
        "expression": expr,
        "brow_dy": round(brow_dy, 2),
        "mouth": mouth,
        "mouth_open": round(mouth_open, 3),
        "eye_pop": round(eye_pop, 3),
        "gaze": gaze_vec,
        "cloth_sway": round(cloth_sway, 2),
        "hair_sway": round(hair_sway, 2),
        "pallu_sway": round(pallu_sway, 2),
        "drape_flow": drape_flow,
        "kinematics": kinematics_meta,
    }


# ---------------------------------------------------------------------------
# 2. HAND-DRAWN 2.5D WARM-CRAYON KICK FX: kick_fx_svg (SIDE / 3/4 / FRONT)
# ---------------------------------------------------------------------------


def _fx_phase_weights(p: float) -> Tuple[float, float, float]:
    """Return `(antic_w, whip_w, settle_w)` weights for phase-responsive kick FX.
    Chambering anticipation (`0.00-0.28`) stays crisp & clean; crescent smear + impact burst
    explode across peak extension (`0.42-0.65`).
    """
    env = _kick_phase_envelopes(p)
    antic_w = 0.22 + 0.78 * env["chamber_fold"]
    whip_w = max(0.06, min(1.0, 0.72 * env["shin_whip"] + 0.34 * env["impact_burst"]))
    settle_w = env["cushion"]
    return antic_w, whip_w, settle_w


def _fx_front_snap_kick(
    p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """Chambered-knee anticipation ticks -> explosive tapered snap-kick smear -> damped shockwave."""
    antic_w, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.56 + 0.44 * whip_w
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_arc" x1="0%" y1="80%" x2="100%" y2="20%">'
        f'<stop offset="0%" stop-color="{SAFFRON}" stop-opacity="0.10"/>'
        f'<stop offset="45%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.80"/>'
        f'<stop offset="85%" stop-color="{BUTTER_CREAM}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_burst" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>'
        f'<stop offset="52%" stop-color="{GOLD_LIGHT}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    # Chambered knee-lift anticipation arc (strongest during t=0.0..0.24)
    if p < 0.36:
        ch_op = max(0.25, antic_w * 0.86)
        parts.append(
            f'<path d="M{_fmt(-128*sc)},{_fmt(92*sc)} Q{_fmt(-112*sc)},{_fmt(36*sc)} {_fmt(-62*sc)},{_fmt(8*sc)}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(4.2*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(18*sc)} {_fmt(8*sc)}" opacity="{ch_op:.2f}"/>'
            f'<path d="M{_fmt(-112*sc)},{_fmt(96*sc)} Q{_fmt(-96*sc)},{_fmt(46*sc)} {_fmt(-52*sc)},{_fmt(22*sc)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(2.4*sc)}" '
            f'stroke-linecap="round" opacity="{ch_op*0.85:.2f}"/>'
        )

    # Tapered explosive shin-whip foot smear ribbon (scales reach with whip_w)
    reach = 0.42 + 0.58 * whip_w
    arc_pts = [
        (-154.0 * sc, 80.0 * sc),
        ((-96.0 * reach - 38.0 * (1.0 - reach)) * sc, (48.0 * reach + 58.0 * (1.0 - reach)) * sc),
        ((-34.0 * reach - 18.0 * (1.0 - reach)) * sc, (14.0 * reach + 36.0 * (1.0 - reach)) * sc),
        ((28.0 * reach) * sc, (-12.0 * reach + 16.0 * (1.0 - reach)) * sc),
        ((86.0 * reach) * sc, (-24.0 * reach + 6.0 * (1.0 - reach)) * sc),
    ]
    arc_d = _tapered_arc_path(arc_pts, max_hw=21.0 * sc * pulse)
    smear_op = min(0.64, (0.32 + 0.34 * whip_w) * (1.0 - 0.28 * settle_w))
    parts.append(
        f'<path d="{arc_d}" fill="url(#{uid}_arc)" stroke="{EMBER_VERMILION}" '
        f'stroke-width="{_fmt(2.1*sc)}" stroke-linejoin="round" opacity="{smear_op:.2f}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(arc_pts[0][0])},{_fmt(arc_pts[0][1])} '
        f'Q{_fmt(arc_pts[2][0])},{_fmt(arc_pts[2][1])} {_fmt(arc_pts[-1][0])},{_fmt(arc_pts[-1][1])}" '
        f'fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(3.4*sc*whip_w)}" '
        f'stroke-linecap="round" opacity="{0.66*whip_w:.2f}"/>'
    )

    ix, iy = arc_pts[-1][0] - 6.0 * sc, arc_pts[-1][1] + 2.0 * sc
    parts.append(
        f'<circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(58*sc*pulse)}" '
        f'fill="url(#{uid}_burst)" opacity="{0.66*whip_w:.2f}"/>'
    )
    expand = 1.0 + 0.24 * settle_w
    for r_idx, (rx, ry, col, sw, op, dash) in enumerate((
        (26.0, 52.0, GOLD_LIGHT, 4.0, 0.90, ""),
        (42.0, 78.0, AMBER_DEEP, 2.6, 0.76, f' stroke-dasharray="{_fmt(18*sc)} {_fmt(9*sc)}"'),
        (58.0, 100.0, INK, 2.0, 0.56, f' stroke-dasharray="{_fmt(14*sc)} {_fmt(12*sc)}"'),
    )):
        parts.append(
            f'<ellipse cx="{_fmt(ix + r_idx*12*sc)}" cy="{_fmt(iy)}" '
            f'rx="{_fmt(rx*sc*pulse*expand)}" ry="{_fmt(ry*sc*pulse*expand)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw*sc)}"{dash} '
            f'opacity="{op*(0.45 + 0.55*whip_w)*(1.0 - 0.25*settle_w):.2f}"/>'
        )
    star_out = _starburst_path(ix, iy, 50.0 * sc * pulse, 18.0 * sc * pulse, points=9, rot_deg=12.0 + p * 22.0, seed=5)
    star_in = _starburst_path(ix, iy, 25.0 * sc * pulse, 10.0 * sc * pulse, points=7, rot_deg=28.0 - p * 16.0, seed=11)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{EMBER_VERMILION}" '
        f'stroke-width="{_fmt(2.5*sc)}" stroke-linejoin="round" opacity="{0.94*whip_w:.2f}"/>'
        f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
        f'stroke-width="{_fmt(1.7*sc)}" stroke-linejoin="round" opacity="{0.96*whip_w:.2f}"/>'
    )

    for i, (sy, x0, x1) in enumerate(((-56, -135, 42), (-28, -168, 54), (16, -152, 34), (54, -128, 12))):
        col = EMBER_VERMILION if i % 2 == 0 else UMBER_INK
        parts.append(
            f'<line x1="{_fmt(x0*sc)}" y1="{_fmt(sy*sc)}" x2="{_fmt(x1*sc*reach)}" y2="{_fmt((sy-8)*sc)}" '
            f'stroke="{col}" stroke-width="{_fmt(2.3*sc)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(20*sc)} {_fmt(10*sc)}" opacity="{0.78*(0.45+0.55*whip_w):.2f}"/>'
        )
    dust_sc = sc * 0.62
    for i in range(5):
        dx = (-110.0 + 150.0 * _hash01(i, 19)) * dust_sc
        dy = (44.0 + 52.0 * _hash01(i, 23) + 10.0 * settle_w) * dust_sc
        dr = (3.4 + 4.4 * _hash01(i, 29)) * dust_sc * (1.0 + 0.20 * settle_w)
        parts.append(
            f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(dr)}" '
            f'fill="{DUST_LIGHT}" stroke="{UMBER_INK}" stroke-width="{_fmt(1.1*dust_sc)}" opacity="0.68"/>'
        )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_roundhouse_kick(
    p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """High sweeping 2.5D crescent roundhouse whip arc + pivot scuff + radial wind blades."""
    antic_w, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.58 + 0.42 * whip_w
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_whip" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{EMBER_VERMILION}" stop-opacity="0.12"/>'
        f'<stop offset="42%" stop-color="{SAFFRON}" stop-opacity="0.80"/>'
        f'<stop offset="78%" stop-color="{GOLD_LIGHT}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_rstar" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>'
        f'<stop offset="50%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.80"/>'
        f'<stop offset="100%" stop-color="{VERMILION}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    reach = 0.45 + 0.55 * whip_w
    arc_pts = [
        (-168.0 * sc, 96.0 * sc),
        (-120.0 * sc, (18.0 * reach + 52.0 * (1.0 - reach)) * sc),
        ((-46.0 * reach - 70.0 * (1.0 - reach)) * sc, (-58.0 * reach + 8.0 * (1.0 - reach)) * sc),
        ((38.0 * reach - 20.0 * (1.0 - reach)) * sc, (-88.0 * reach - 18.0 * (1.0 - reach)) * sc),
        ((108.0 * reach) * sc, (-64.0 * reach - 12.0 * (1.0 - reach)) * sc),
    ]
    arc_d = _tapered_arc_path(arc_pts, max_hw=23.0 * sc * pulse)
    smear_op = min(0.64, (0.34 + 0.32 * whip_w) * (1.0 - 0.28 * settle_w))
    parts.append(
        f'<path d="{arc_d}" fill="url(#{uid}_whip)" stroke="{EMBER_VERMILION}" '
        f'stroke-width="{_fmt(2.2*sc)}" stroke-linejoin="round" opacity="{smear_op:.2f}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(arc_pts[0][0])},{_fmt(arc_pts[0][1]-14*sc)} '
        f'Q{_fmt(arc_pts[2][0]+10*sc)},{_fmt(arc_pts[2][1]-22*sc)} {_fmt(arc_pts[-1][0])},{_fmt(arc_pts[-1][1]-4*sc)}" '
        f'fill="none" stroke="{VERMILION}" stroke-width="{_fmt(3.0*sc)}" '
        f'stroke-linecap="round" stroke-dasharray="{_fmt(26*sc)} {_fmt(12*sc)}" opacity="{0.64*whip_w:.2f}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(arc_pts[0][0]+20*sc)},{_fmt(arc_pts[0][1]-34*sc)} '
        f'Q{_fmt(arc_pts[2][0]+18*sc)},{_fmt(arc_pts[2][1]-4*sc)} {_fmt(arc_pts[-1][0]-12*sc)},{_fmt(arc_pts[-1][1]+4*sc)}" '
        f'fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(3.4*sc*whip_w)}" '
        f'stroke-linecap="round" opacity="{0.66*whip_w:.2f}"/>'
    )

    ix, iy = arc_pts[-1][0] - 12.0 * sc, arc_pts[-1][1] + 4.0 * sc
    parts.append(
        f'<circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(58*sc*pulse)}" '
        f'fill="url(#{uid}_rstar)" opacity="{0.68*whip_w:.2f}"/>'
    )
    expand = 1.0 + 0.22 * settle_w
    parts.append(
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(32*sc*pulse*expand)}" ry="{_fmt(66*sc*pulse*expand)}" '
        f'transform="rotate(24 {_fmt(ix)} {_fmt(iy)})" fill="none" stroke="{GOLD_LIGHT}" '
        f'stroke-width="{_fmt(4.0*sc)}" opacity="{0.88*whip_w:.2f}"/>'
        f'<ellipse cx="{_fmt(ix + 10*sc)}" cy="{_fmt(iy)}" rx="{_fmt(44*sc*pulse*expand)}" ry="{_fmt(84*sc*pulse*expand)}" '
        f'transform="rotate(24 {_fmt(ix)} {_fmt(iy)})" fill="none" stroke="{INK}" '
        f'stroke-width="{_fmt(2.1*sc)}" stroke-dasharray="{_fmt(18*sc)} {_fmt(10*sc)}" opacity="{0.68*whip_w:.2f}"/>'
    )
    star_out = _starburst_path(ix, iy, 54.0 * sc * pulse, 20.0 * sc * pulse, points=10, rot_deg=18.0 + p * 32.0, seed=17)
    star_in = _starburst_path(ix, iy, 26.0 * sc * pulse, 9.5 * sc * pulse, points=7, rot_deg=35.0, seed=21)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
        f'stroke-width="{_fmt(2.6*sc)}" stroke-linejoin="round" opacity="{0.95*whip_w:.2f}"/>'
        f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
        f'stroke-width="{_fmt(1.7*sc)}" stroke-linejoin="round" opacity="{0.96*whip_w:.2f}"/>'
    )

    # Supporting-foot rotational pivot swirl on ground plane
    gy = 136.0 * sc
    parts.append(
        f'<path d="M{_fmt(-152*sc)},{_fmt(gy)} Q{_fmt(-104*sc)},{_fmt(gy-26*sc)} {_fmt(-58*sc)},{_fmt(gy-4*sc)} '
        f'Q{_fmt(-16*sc)},{_fmt(gy-22*sc)} {_fmt(22*sc)},{_fmt(gy+4*sc)}" '
        f'fill="none" stroke="{UMBER_INK}" stroke-width="{_fmt(2.8*sc)}" stroke-linecap="round" '
        f'opacity="{0.68*(0.55+0.45*antic_w):.2f}"/>'
    )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_flying_jump_kick(
    p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """Airborne soaring leap streaks + trailing dust plumes + foreshortened foot-impact shockwave."""
    antic_w, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.58 + 0.42 * whip_w
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_fly" x1="0%" y1="65%" x2="100%" y2="35%">'
        f'<stop offset="0%" stop-color="{SAFFRON}" stop-opacity="0.08"/>'
        f'<stop offset="48%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.80"/>'
        f'<stop offset="86%" stop-color="{BUTTER_CREAM}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_dust" cx="50%" cy="55%" r="55%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.88"/>'
        f'<stop offset="65%" stop-color="{DUST_WARM}" stop-opacity="0.66"/>'
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    dust_sc = sc * 0.60
    trail_puffs = (
        (-186.0, 74.0 + 14.0 * settle_w, 36.0 * (1.0 + 0.18 * settle_w), 18.0),
        (-136.0, 52.0 + 10.0 * settle_w, 30.0 * (1.0 + 0.16 * settle_w), 15.0),
        (-88.0, 34.0 + 8.0 * settle_w, 24.0, 13.0),
    )
    for tx, ty, rx, ry in trail_puffs:
        parts.append(
            f'<ellipse cx="{_fmt(tx*sc)}" cy="{_fmt(ty*sc)}" rx="{_fmt(rx*dust_sc)}" ry="{_fmt(ry*dust_sc)}" '
            f'fill="url(#{uid}_dust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.3*dust_sc)}" '
            f'stroke-dasharray="{_fmt(12*dust_sc)} {_fmt(7*dust_sc)}" opacity="{0.68*(0.65+0.35*antic_w):.2f}"/>'
        )

    reach = 0.46 + 0.54 * whip_w
    arc_pts = [
        (-196.0 * sc, 52.0 * sc),
        (-122.0 * sc, 22.0 * sc),
        ((-42.0 * reach - 64.0 * (1.0 - reach)) * sc, (-4.0 * reach + 12.0 * (1.0 - reach)) * sc),
        ((34.0 * reach) * sc, (-22.0 * reach) * sc),
        ((100.0 * reach) * sc, (-26.0 * reach) * sc),
    ]
    arc_d = _tapered_arc_path(arc_pts, max_hw=27.0 * sc * pulse)
    parts.append(
        f'<path d="{arc_d}" fill="url(#{uid}_fly)" stroke="{INK}" '
        f'stroke-width="{_fmt(2.6*sc)}" stroke-linejoin="round" opacity="{0.92*pulse*(1.0-0.25*settle_w):.2f}"/>'
    )

    for i, (y0, y1, x0, x1) in enumerate((
        (-16, -64, -195, 58),
        (16, -30, -212, 72),
        (48, 4, -184, 50),
        (78, 34, -160, 22),
    )):
        col = EMBER_VERMILION if i % 2 == 0 else INK
        parts.append(
            f'<line x1="{_fmt(x0*sc)}" y1="{_fmt(y0*sc)}" x2="{_fmt(x1*sc*reach)}" y2="{_fmt(y1*sc)}" '
            f'stroke="{col}" stroke-width="{_fmt((2.6 if i == 1 else 2.0)*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(24*sc)} {_fmt(10*sc)}" opacity="{0.80*(0.5+0.5*whip_w):.2f}"/>'
        )

    ix, iy = arc_pts[-1][0] - 8.0 * sc, arc_pts[-1][1] + 2.0 * sc
    expand = 1.0 + 0.22 * settle_w
    for idx, (ox, rx, ry, col, sw, op) in enumerate((
        (0.0, 24.0, 56.0, GOLD_LIGHT, 4.2, 0.92),
        (24.0, 34.0, 84.0, SAFFRON, 3.2, 0.82),
        (50.0, 44.0, 106.0, INK, 2.1, 0.62),
    )):
        dash = f' stroke-dasharray="{_fmt(18*sc)} {_fmt(10*sc)}"' if idx >= 1 else ""
        parts.append(
            f'<ellipse cx="{_fmt(ix + ox*sc)}" cy="{_fmt(iy)}" '
            f'rx="{_fmt(rx*sc*pulse*expand)}" ry="{_fmt(ry*sc*pulse*expand)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw*sc)}"{dash} opacity="{op*whip_w:.2f}"/>'
        )
    star_out = _starburst_path(ix, iy, 52.0 * sc * pulse, 18.0 * sc * pulse, points=9, rot_deg=15.0 + p * 26.0, seed=31)
    star_in = _starburst_path(ix, iy, 24.0 * sc * pulse, 9.5 * sc * pulse, points=6, rot_deg=32.0, seed=37)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
        f'stroke-width="{_fmt(2.6*sc)}" stroke-linejoin="round" opacity="{0.94*whip_w:.2f}"/>'
        f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
        f'stroke-width="{_fmt(1.7*sc)}" stroke-linejoin="round" opacity="{0.96*whip_w:.2f}"/>'
    )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_low_sweep_kick(
    p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """Low ground-grazing rotational sweep arc + billowing dust wave + ankle-trip spark burst."""
    antic_w, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.58 + 0.42 * whip_w
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_swp" x1="0%" y1="50%" x2="100%" y2="50%">'
        f'<stop offset="0%" stop-color="{AMBER_DEEP}" stop-opacity="0.14"/>'
        f'<stop offset="48%" stop-color="{TEMPLE_GOLD}" stop-opacity="0.82"/>'
        f'<stop offset="88%" stop-color="{BUTTER_CREAM}" stop-opacity="0.95"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_sdust" cx="50%" cy="62%" r="55%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.90"/>'
        f'<stop offset="68%" stop-color="{DUST_WARM}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    reach = 0.48 + 0.52 * whip_w
    arc_pts = [
        (-182.0 * sc, 48.0 * sc),
        (-102.0 * sc, 70.0 * sc),
        ((-10.0 * reach - 42.0 * (1.0 - reach)) * sc, 76.0 * sc),
        ((76.0 * reach) * sc, 64.0 * sc),
        ((136.0 * reach) * sc, 36.0 * sc),
    ]
    arc_d = _tapered_arc_path(arc_pts, max_hw=23.0 * sc * pulse)
    parts.append(
        f'<path d="{arc_d}" fill="url(#{uid}_swp)" stroke="{INK}" '
        f'stroke-width="{_fmt(2.6*sc)}" stroke-linejoin="round" opacity="{0.92*pulse*(1.0-0.25*settle_w):.2f}"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(-14*sc)}" cy="{_fmt(66*sc)}" rx="{_fmt(162*sc*pulse)}" ry="{_fmt(26*sc*pulse)}" '
        f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(3.2*sc)}" '
        f'stroke-dasharray="{_fmt(26*sc)} {_fmt(12*sc)}" opacity="{0.82*(0.5+0.5*whip_w):.2f}"/>'
    )

    dust_sc = sc * 0.60
    for dx, dy, rx, ry in (
        (-126.0, 78.0, 44.0 * (1.0 + 0.14 * settle_w), 19.0),
        (-52.0, 86.0, 50.0 * (1.0 + 0.16 * settle_w), 21.0),
        (24.0, 82.0, 46.0 * (1.0 + 0.15 * settle_w), 20.0),
        (92.0, 72.0, 38.0 * (1.0 + 0.14 * settle_w), 18.0),
    ):
        parts.append(
            f'<ellipse cx="{_fmt(dx*sc)}" cy="{_fmt(dy*sc)}" rx="{_fmt(rx*dust_sc)}" ry="{_fmt(ry*dust_sc)}" '
            f'fill="url(#{uid}_sdust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.3*dust_sc)}" '
            f'stroke-dasharray="{_fmt(12*dust_sc)} {_fmt(7*dust_sc)}" opacity="{0.74*(0.65+0.35*antic_w):.2f}"/>'
        )

    ix, iy = arc_pts[-1][0] - 14.0 * sc, arc_pts[-1][1] + 4.0 * sc
    star_out = _starburst_path(ix, iy, 44.0 * sc * pulse, 17.0 * sc * pulse, points=8, rot_deg=14.0 + p * 28.0, seed=41)
    star_in = _starburst_path(ix, iy, 21.0 * sc * pulse, 8.5 * sc * pulse, points=6, rot_deg=34.0, seed=47)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{EMBER_VERMILION}" '
        f'stroke-width="{_fmt(2.4*sc)}" stroke-linejoin="round" opacity="{0.94*whip_w:.2f}"/>'
        f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
        f'stroke-width="{_fmt(1.5*sc)}" stroke-linejoin="round" opacity="{0.96*whip_w:.2f}"/>'
    )
    for i in range(9):
        px = (-120.0 + 260.0 * _hash01(i, 61)) * sc
        py = (40.0 - 44.0 * _hash01(i, 67)) * sc
        pr = (2.8 + 3.8 * _hash01(i, 71)) * sc
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr)}" '
            f'fill="{CLAY_SHADE}" stroke="{SEPIA}" stroke-width="{_fmt(1.2*sc)}" opacity="0.84"/>'
        )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_stomp_earthshaker(
    p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """Earth-crack rings, radial seismic fissures, vertical stomp slam streak, & upheaved clay slabs."""
    exp = 0.48 + 0.52 * _smoothstep((p - 0.14) / 0.56)
    slam_op = 0.55 + 0.45 * _smoothstep((p - 0.22) / 0.24)
    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{uid}_quake" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.92"/>'
        f'<stop offset="48%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{EMBER_VERMILION}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_qdust" cx="50%" cy="62%" r="55%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.90"/>'
        f'<stop offset="65%" stop-color="{DUST_WARM}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    gy = 74.0 * sc
    for i, (sx_off, y0, y1) in enumerate((
        (-46, -138, gy - 8 * sc),
        (-16, -158, gy),
        (16, -152, gy - 2 * sc),
        (48, -128, gy - 12 * sc),
    )):
        col = EMBER_VERMILION if i % 2 == 0 else GOLD_BRIGHT
        parts.append(
            f'<line x1="{_fmt(sx_off*sc)}" y1="{_fmt(y0*sc)}" x2="{_fmt(sx_off*sc)}" y2="{_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt((3.4 if i in (1, 2) else 2.2)*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(24*sc)} {_fmt(10*sc)}" opacity="{0.82*slam_op:.2f}"/>'
        )

    parts.append(
        f'<ellipse cx="0" cy="{_fmt(gy)}" rx="{_fmt(124*sc*exp)}" ry="{_fmt(30*sc*exp)}" '
        f'fill="url(#{uid}_quake)" opacity="{0.86*slam_op:.2f}"/>'
    )
    for rx, ry, col, sw, op, dash in (
        (92.0, 24.0, GOLD_LIGHT, 4.8, 0.92, ""),
        (158.0, 38.0, EMBER_VERMILION, 3.8, 0.86, f' stroke-dasharray="{_fmt(26*sc)} {_fmt(10*sc)}"'),
        (224.0, 52.0, EARTH_UMBER, 3.0, 0.78, f' stroke-dasharray="{_fmt(20*sc)} {_fmt(12*sc)}"'),
        (280.0, 62.0, INK, 2.0, 0.58, f' stroke-dasharray="{_fmt(16*sc)} {_fmt(14*sc)}"'),
    ):
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(gy)}" rx="{_fmt(rx*sc*exp)}" ry="{_fmt(ry*sc*exp)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw*sc)}"{dash} opacity="{op*slam_op:.2f}"/>'
        )

    crack_angles = (-168, -146, -120, -76, -42, -16, 14, 38, 134, 162)
    for idx, deg in enumerate(crack_angles):
        rad = math.radians(deg)
        reach = (82.0 + (idx % 3) * 48.0) * sc * exp
        xm = math.cos(rad + 0.14) * reach * 0.52
        ym = gy + math.sin(rad + 0.14) * reach * 0.18
        x1 = math.cos(rad) * reach
        y1 = gy + math.sin(rad) * reach * 0.24
        parts.append(
            f'<path d="M0,{_fmt(gy)} L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
            f'fill="none" stroke="{SANDSTONE}" stroke-width="{_fmt(5.6*sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.65*slam_op:.2f}"/>'
            f'<path d="M0,{_fmt(gy)} L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
            f'fill="none" stroke="{CRACK_UMBER}" stroke-width="{_fmt(3.0*sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.90*slam_op:.2f}"/>'
        )

    dust_sc = sc * 0.62
    for dx, dy, rx, ry in (
        (-152.0, gy - 4.0 * sc, 48.0, 22.0),
        (-82.0, gy - 10.0 * sc, 56.0, 26.0),
        (82.0, gy - 10.0 * sc, 56.0, 26.0),
        (152.0, gy - 4.0 * sc, 46.0, 22.0),
    ):
        parts.append(
            f'<ellipse cx="{_fmt(dx*sc*exp)}" cy="{_fmt(dy)}" rx="{_fmt(rx*dust_sc)}" ry="{_fmt(ry*dust_sc)}" '
            f'fill="url(#{uid}_qdust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.4*dust_sc)}" '
            f'stroke-dasharray="{_fmt(13*dust_sc)} {_fmt(7*dust_sc)}" opacity="{0.76*slam_op:.2f}"/>'
        )
    for i in range(10):
        side = -1.0 if i % 2 == 0 else 1.0
        k = (i // 2 + 1) / 5.0
        rx_p = side * (40.0 + 166.0 * k * exp) * sc
        ry_p = gy - (22.0 + 82.0 * (1.0 - 0.35 * k) * math.sin(math.pi * max(0.2, p))) * sc
        sz = (8.0 + (i % 3) * 3.8) * sc
        rot = side * (22.0 + i * 31.0)
        parts.append(
            f'<polygon points="0,{_fmt(-sz)} {_fmt(sz*0.92)},{_fmt(sz*0.35)} {_fmt(-sz*0.82)},{_fmt(sz*0.72)}" '
            f'transform="translate({_fmt(rx_p)},{_fmt(ry_p)}) rotate({_fmt(rot)})" '
            f'fill="{CLAY_SHADE}" stroke="{INK}" stroke-width="{_fmt(1.9*sc)}" opacity="{0.92*slam_op:.2f}"/>'
        )

    star_out = _starburst_path(0.0, gy - 4.0 * sc, 48.0 * sc * exp, 17.0 * sc * exp, points=10, rot_deg=12.0, seed=53)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
        f'stroke-width="{_fmt(2.5*sc)}" stroke-linejoin="round" opacity="{0.94*slam_op:.2f}"/>'
    )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_three_quarter_kick(
    mv: str, p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """2.5D angled 3/4 kick FX: elliptical crayon motion arcs, diagonal smear ribbons & tilted shockwaves."""
    _, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.58 + 0.42 * whip_w
    exp = 0.52 + 0.48 * _smoothstep((p - 0.12) / 0.58)
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_tqarc" x1="0%" y1="90%" x2="100%" y2="10%">'
        f'<stop offset="0%" stop-color="{EMBER_VERMILION}" stop-opacity="0.12"/>'
        f'<stop offset="46%" stop-color="{SAFFRON}" stop-opacity="0.82"/>'
        f'<stop offset="84%" stop-color="{BUTTER_CREAM}" stop-opacity="0.95"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_tqburst" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>'
        f'<stop offset="52%" stop-color="{GOLD_LIGHT}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{FLAME_WARM}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_tqdust" cx="50%" cy="60%" r="55%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.88"/>'
        f'<stop offset="68%" stop-color="{DUST_WARM}" stop-opacity="0.68"/>'
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    if mv == "stomp_earthshaker":
        gy = 72.0 * sc
        for i, (x_top, x_bot) in enumerate(((-58, -36), (-18, -8), (18, 12), (56, 42))):
            col = EMBER_VERMILION if i % 2 == 0 else GOLD_BRIGHT
            parts.append(
                f'<line x1="{_fmt(x_top*sc)}" y1="{_fmt(-148*sc)}" x2="{_fmt(x_bot*sc)}" y2="{_fmt(gy)}" '
                f'stroke="{col}" stroke-width="{_fmt((3.5 if i in (1, 2) else 2.2)*sc)}" '
                f'stroke-linecap="round" stroke-dasharray="{_fmt(22*sc)} {_fmt(10*sc)}" opacity="0.84"/>'
            )
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(gy)}" rx="{_fmt(136*sc*exp)}" ry="{_fmt(42*sc*exp)}" '
            f'transform="rotate(-9 0 {_fmt(gy)})" fill="url(#{uid}_tqburst)" opacity="0.84"/>'
        )
        for rx, ry, col, sw, op, dash in (
            (98.0, 32.0, GOLD_LIGHT, 4.6, 0.92, ""),
            (168.0, 52.0, EMBER_VERMILION, 3.6, 0.86, f' stroke-dasharray="{_fmt(24*sc)} {_fmt(10*sc)}"'),
            (238.0, 72.0, EARTH_UMBER, 2.8, 0.78, f' stroke-dasharray="{_fmt(18*sc)} {_fmt(12*sc)}"'),
            (292.0, 86.0, INK, 2.0, 0.58, f' stroke-dasharray="{_fmt(14*sc)} {_fmt(14*sc)}"'),
        ):
            parts.append(
                f'<ellipse cx="0" cy="{_fmt(gy)}" rx="{_fmt(rx*sc*exp)}" ry="{_fmt(ry*sc*exp)}" '
                f'transform="rotate(-9 0 {_fmt(gy)})" fill="none" stroke="{col}" '
                f'stroke-width="{_fmt(sw*sc)}"{dash} opacity="{op:.2f}"/>'
            )
        for idx, deg in enumerate((-164, -138, -104, -64, -26, 10, 44, 148)):
            rad = math.radians(deg)
            reach = (88.0 + (idx % 3) * 46.0) * sc * exp
            xm = math.cos(rad + 0.14) * reach * 0.54
            ym = gy + math.sin(rad + 0.14) * reach * 0.28
            x1 = math.cos(rad) * reach
            y1 = gy + math.sin(rad) * reach * 0.34
            parts.append(
                f'<path d="M0,{_fmt(gy)} L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
                f'fill="none" stroke="{SANDSTONE}" stroke-width="{_fmt(5.2*sc)}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.65"/>'
                f'<path d="M0,{_fmt(gy)} L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
                f'fill="none" stroke="{CRACK_UMBER}" stroke-width="{_fmt(2.8*sc)}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.90"/>'
            )
        for i in range(9):
            ang = math.radians(-165 + i * 40)
            rad = (64.0 + (i % 3) * 52.0) * sc * exp
            rx_p = math.cos(ang) * rad
            ry_p = gy - (24.0 + 76.0 * _hash01(i, 73)) * sc + math.sin(ang) * 18.0 * sc
            sz = (8.5 + (i % 3) * 3.6) * sc
            parts.append(
                f'<polygon points="0,{_fmt(-sz)} {_fmt(sz*0.92)},{_fmt(sz*0.35)} {_fmt(-sz*0.82)},{_fmt(sz*0.72)}" '
                f'transform="translate({_fmt(rx_p)},{_fmt(ry_p)}) rotate({_fmt(i*37)})" '
                f'fill="{CLAY_SHADE}" stroke="{INK}" stroke-width="{_fmt(1.8*sc)}" opacity="0.92"/>'
            )
        star_out = _starburst_path(0.0, gy - 4.0 * sc, 52.0 * sc * exp, 19.0 * sc * exp, points=10, rot_deg=14.0, seed=59)
        parts.append(
            f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
            f'stroke-width="{_fmt(2.5*sc)}" stroke-linejoin="round" opacity="0.94"/>'
        )
    else:
        if mv == "roundhouse_kick":
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -18.0 * sc, -14.0 * sc, 178.0 * sc, 72.0 * sc, -22.0
            arc_pts = [
                (-164.0 * sc, 86.0 * sc),
                (-112.0 * sc, 10.0 * sc),
                (-36.0 * sc, -54.0 * sc),
                (44.0 * sc, -74.0 * sc),
                (108.0 * sc, -42.0 * sc),
            ]
            ix, iy = 96.0 * sc, -46.0 * sc
            max_hw = 30.0 * sc * pulse
        elif mv == "low_sweep_kick":
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -12.0 * sc, 64.0 * sc, 186.0 * sc, 48.0 * sc, -10.0
            arc_pts = [
                (-178.0 * sc, 44.0 * sc),
                (-102.0 * sc, 80.0 * sc),
                (-6.0 * sc, 88.0 * sc),
                (82.0 * sc, 68.0 * sc),
                (136.0 * sc, 30.0 * sc),
            ]
            ix, iy = 122.0 * sc, 36.0 * sc
            max_hw = 23.0 * sc * pulse
        elif mv == "spinning_back_kick":
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -12.0 * sc, 24.0 * sc, 148.0 * sc, 42.0 * sc, -12.0
            arc_pts = [
                (-124.0 * sc, 56.0 * sc),
                (-66.0 * sc, 28.0 * sc),
                (-8.0 * sc, 8.0 * sc),
                (52.0 * sc, -4.0 * sc),
                (108.0 * sc, -8.0 * sc),
            ]
            ix, iy = 98.0 * sc, -8.0 * sc
            max_hw = 24.0 * sc * pulse
        elif mv == "flying_jump_kick":
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -18.0 * sc, 26.0 * sc, 152.0 * sc, 40.0 * sc, -14.0
            arc_pts = [
                (-148.0 * sc, 56.0 * sc),
                (-84.0 * sc, 28.0 * sc),
                (-18.0 * sc, 4.0 * sc),
                (44.0 * sc, -14.0 * sc),
                (102.0 * sc, -16.0 * sc),
            ]
            ix, iy = 92.0 * sc, -16.0 * sc
            max_hw = 23.0 * sc * pulse
        elif mv == "front_push_kick":
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -10.0 * sc, 24.0 * sc, 134.0 * sc, 38.0 * sc, -12.0
            arc_pts = [
                (-118.0 * sc, 62.0 * sc),
                (-66.0 * sc, 36.0 * sc),
                (-14.0 * sc, 12.0 * sc),
                (40.0 * sc, -6.0 * sc),
                (94.0 * sc, -12.0 * sc),
            ]
            ix, iy = 86.0 * sc, -12.0 * sc
            max_hw = 22.0 * sc * pulse
        else:  # front_snap_kick
            orbit_cx, orbit_cy, orbit_rx, orbit_ry, orbit_rot = -14.0 * sc, 24.0 * sc, 136.0 * sc, 42.0 * sc, -14.0
            arc_pts = [
                (-124.0 * sc, 68.0 * sc),
                (-72.0 * sc, 38.0 * sc),
                (-18.0 * sc, 10.0 * sc),
                (36.0 * sc, -10.0 * sc),
                (90.0 * sc, -16.0 * sc),
            ]
            ix, iy = 84.0 * sc, -16.0 * sc
            max_hw = 22.0 * sc * pulse

        parts.append(
            f'<ellipse cx="{_fmt(orbit_cx)}" cy="{_fmt(orbit_cy)}" '
            f'rx="{_fmt(orbit_rx*pulse)}" ry="{_fmt(orbit_ry*pulse)}" '
            f'transform="rotate({_fmt(orbit_rot)} {_fmt(orbit_cx)} {_fmt(orbit_cy)})" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(2.8*sc)}" '
            f'stroke-dasharray="{_fmt(24*sc)} {_fmt(12*sc)}" opacity="{0.68*(0.50+0.50*whip_w):.2f}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(orbit_cx + 6*sc)}" cy="{_fmt(orbit_cy + 4*sc)}" '
            f'rx="{_fmt(orbit_rx*0.84*pulse)}" ry="{_fmt(orbit_ry*0.78*pulse)}" '
            f'transform="rotate({_fmt(orbit_rot)} {_fmt(orbit_cx)} {_fmt(orbit_cy)})" '
            f'fill="none" stroke="{EMBER_VERMILION}" stroke-width="{_fmt(1.9*sc)}" '
            f'stroke-dasharray="{_fmt(16*sc)} {_fmt(14*sc)}" opacity="{0.58*(0.50+0.50*whip_w):.2f}"/>'
        )

        if mv in ("flying_jump_kick", "low_sweep_kick"):
            dust_sc = sc * 0.58
            puff_y = 78.0 if mv == "low_sweep_kick" else 56.0
            for dx, dy_off, rx, ry in ((-134, 14, 38, 17), (-72, 20, 44, 20), (-8, 16, 36, 16)):
                parts.append(
                    f'<ellipse cx="{_fmt(dx*sc)}" cy="{_fmt((puff_y+dy_off)*sc)}" '
                    f'rx="{_fmt(rx*dust_sc*(1.0+0.14*settle_w))}" ry="{_fmt(ry*dust_sc)}" '
                    f'fill="url(#{uid}_tqdust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.2*dust_sc)}" '
                    f'stroke-dasharray="{_fmt(12*dust_sc)} {_fmt(7*dust_sc)}" opacity="0.68"/>'
                )

        arc_d = _tapered_arc_path(arc_pts, max_hw=max_hw * 0.78)
        tq_smear_op = min(0.64, 0.66 * pulse * (1.0 - 0.24 * settle_w))
        parts.append(
            f'<path d="{arc_d}" fill="url(#{uid}_tqarc)" stroke="{EMBER_VERMILION}" '
            f'stroke-width="{_fmt(2.2*sc)}" stroke-linejoin="round" opacity="{tq_smear_op:.2f}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(arc_pts[0][0])},{_fmt(arc_pts[0][1])} '
            f'Q{_fmt(arc_pts[2][0])},{_fmt(arc_pts[2][1])} {_fmt(arc_pts[-1][0])},{_fmt(arc_pts[-1][1])}" '
            f'fill="none" stroke="{WARM_CREAM}" stroke-width="{_fmt(3.3*sc*whip_w)}" '
            f'stroke-linecap="round" opacity="{0.66*whip_w:.2f}"/>'
        )

        parts.append(
            f'<circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(58*sc*pulse)}" '
            f'fill="url(#{uid}_tqburst)" opacity="{0.68*whip_w:.2f}"/>'
        )
        expand = 1.0 + 0.22 * settle_w
        for r_idx, (rx, ry, col, sw, op, dash) in enumerate((
            (30.0, 56.0, GOLD_LIGHT, 4.0, 0.90, ""),
            (48.0, 82.0, AMBER_DEEP, 2.8, 0.78, f' stroke-dasharray="{_fmt(18*sc)} {_fmt(9*sc)}"'),
            (64.0, 106.0, INK, 2.0, 0.58, f' stroke-dasharray="{_fmt(14*sc)} {_fmt(12*sc)}"'),
        )):
            parts.append(
                f'<ellipse cx="{_fmt(ix + r_idx*10*sc)}" cy="{_fmt(iy - r_idx*4*sc)}" '
                f'rx="{_fmt(rx*sc*pulse*expand)}" ry="{_fmt(ry*sc*pulse*expand)}" '
                f'transform="rotate(18 {_fmt(ix)} {_fmt(iy)})" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt(sw*sc)}"{dash} opacity="{op*whip_w:.2f}"/>'
            )
        star_out = _starburst_path(ix, iy, 52.0 * sc * pulse, 19.0 * sc * pulse, points=9, rot_deg=16.0 + p * 26.0, seed=43)
        star_in = _starburst_path(ix, iy, 25.0 * sc * pulse, 9.5 * sc * pulse, points=7, rot_deg=34.0, seed=47)
        parts.append(
            f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
            f'stroke-width="{_fmt(2.5*sc)}" stroke-linejoin="round" opacity="{0.95*whip_w:.2f}"/>'
            f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
            f'stroke-width="{_fmt(1.7*sc)}" stroke-linejoin="round" opacity="{0.96*whip_w:.2f}"/>'
        )
        for i in range(4):
            sy = (-10.0 + i * 22.0) * sc
            x0 = (-118.0 + i * 12.0) * sc
            x1 = (46.0 + (i % 2) * 24.0) * sc
            col = EMBER_VERMILION if i % 2 == 0 else UMBER_INK
            parts.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(sy + 14*sc)}" x2="{_fmt(x1)}" y2="{_fmt(sy - 10*sc)}" '
                f'stroke="{col}" stroke-width="{_fmt(2.0*sc)}" stroke-linecap="round" '
                f'stroke-dasharray="{_fmt(20*sc)} {_fmt(10*sc)}" opacity="{0.70*(0.45+0.55*whip_w):.2f}"/>'
            )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def _fx_front_radial_kick(
    mv: str, p: float, cx: float, cy: float, sx_dir: int, sc: float, uid: str
) -> str:
    """Front-view dramatic foreshortened kick FX: dynamic radial wind-burst rings,
    segmented pressure-vortex arcs, and speed streaks bursting toward the camera."""
    _, whip_w, settle_w = _fx_phase_weights(p)
    pulse = 0.62 + 0.38 * whip_w
    exp = 0.56 + 0.44 * _smoothstep((p - 0.10) / 0.58)
    expand_ring = 1.0 + 0.24 * settle_w
    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{uid}_frad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.96"/>'
        f'<stop offset="38%" stop-color="{GOLD_LIGHT}" stop-opacity="0.82"/>'
        f'<stop offset="72%" stop-color="{SAFFRON}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{EMBER_VERMILION}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_fswp" x1="0%" y1="50%" x2="100%" y2="50%">'
        f'<stop offset="0%" stop-color="{EMBER_VERMILION}" stop-opacity="0.12"/>'
        f'<stop offset="48%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.84"/>'
        f'<stop offset="92%" stop-color="{BUTTER_CREAM}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_fdust" cx="50%" cy="55%" r="55%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.88"/>'
        f'<stop offset="68%" stop-color="{DUST_WARM}" stop-opacity="0.68"/>'
        f'<stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    core_r = (86.0 if mv in ("flying_jump_kick", "stomp_earthshaker") else 74.0) * sc * pulse
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(core_r)}" fill="url(#{uid}_frad)" opacity="{0.84*(0.50+0.50*whip_w):.2f}"/>'
    )

    # Face-safe clip region: keep front-view kick rings & speed streaks strictly along the
    # striking leg/foot cone (never crossing upward/inward over the attacker's face/head).
    face_clip_top = -94.0 * sc if mv not in ("low_sweep_kick", "stomp_earthshaker") else -120.0 * sc
    face_clip_left = -74.0 * sc if mv not in ("low_sweep_kick", "stomp_earthshaker") else -240.0 * sc
    parts.append(
        f'<clipPath id="{uid}_legcone">'
        f'<rect x="{_fmt(face_clip_left)}" y="{_fmt(face_clip_top)}" '
        f'width="{_fmt(360.0*sc)}" height="{_fmt(340.0*sc)}" rx="{_fmt(28.0*sc)}"/>'
        f'</clipPath>'
        f'<g clip-path="url(#{uid}_legcone)">'
    )

    # Compact foot-centered radial wind-burst rings expanding cleanly along the strike cone
    ring_specs = (
        (42.0, WARM_CREAM, 4.6, 0.92, ""),
        (68.0, GOLD_LIGHT, 3.8, 0.88, f' stroke-dasharray="{_fmt(26*sc)} {_fmt(9*sc)}"'),
        (96.0, SAFFRON, 3.0, 0.80, f' stroke-dasharray="{_fmt(22*sc)} {_fmt(10*sc)}"'),
        (124.0, EMBER_VERMILION, 2.3, 0.70, f' stroke-dasharray="{_fmt(16*sc)} {_fmt(12*sc)}"'),
    )
    ry_squash = 0.36 if mv == "stomp_earthshaker" else (0.56 if mv == "low_sweep_kick" else 0.86)
    for r_idx, (r_base, col, sw, op, dash) in enumerate(ring_specs):
        rx = r_base * sc * pulse * expand_ring
        ry = r_base * ry_squash * sc * pulse * expand_ring
        rot = (r_idx * 9.0 + p * 22.0) if mv != "stomp_earthshaker" else 0.0
        rot_attr = f' transform="rotate({_fmt(rot)})"' if rot else ""
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{_fmt(rx)}" ry="{_fmt(ry)}"{rot_attr} '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw*sc)}"{dash} '
            f'opacity="{op*(0.48+0.52*whip_w)*(1.0-0.22*settle_w):.2f}"/>'
        )

    # Segmented wind-burst crescent petals framing the foreshortened strike cone
    for w_idx in range(5):
        a_deg = -48.0 + w_idx * 54.0 + p * 22.0
        a0 = math.radians(a_deg - 16.0)
        a1 = math.radians(a_deg + 16.0)
        r_arc = (76.0 + (w_idx % 2) * 24.0) * sc * pulse * expand_ring
        x0, y0 = math.cos(a0) * r_arc, math.sin(a0) * r_arc * ry_squash
        x1, y1 = math.cos(a1) * r_arc, math.sin(a1) * r_arc * ry_squash
        am = 0.5 * (a0 + a1)
        xm, ym = math.cos(am) * (r_arc * 1.12), math.sin(am) * (r_arc * 1.12) * ry_squash
        col = BUTTER_CREAM if w_idx % 2 == 0 else GOLD_BRIGHT
        parts.append(
            f'<path d="M{_fmt(x0)},{_fmt(y0)} Q{_fmt(xm)},{_fmt(ym)} {_fmt(x1)},{_fmt(y1)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt((3.6 if w_idx % 2 == 0 else 2.6)*sc)}" '
            f'stroke-linecap="round" opacity="{0.80*whip_w:.2f}"/>'
        )

    # Directional speed streaks routed outward/downward along the striking foot path (never over face)
    streak_angles = (-42.0, -20.0, 2.0, 24.0, 48.0, 74.0, 102.0, 132.0, 158.0)
    for i, deg in enumerate(streak_angles):
        ang = math.radians(deg + p * 10.0)
        r0 = (44.0 + 12.0 * _hash01(i, 91)) * sc * pulse
        r1 = (118.0 + 44.0 * _hash01(i, 97)) * sc * pulse * expand_ring
        x0, y0 = math.cos(ang) * r0, math.sin(ang) * r0 * (0.55 if mv == "stomp_earthshaker" else 0.86)
        x1, y1 = math.cos(ang) * r1, math.sin(ang) * r1 * (0.55 if mv == "stomp_earthshaker" else 0.86)
        col = EMBER_VERMILION if i % 3 == 0 else (GOLD_BRIGHT if i % 3 == 1 else INK)
        sw = (2.8 if i % 2 == 0 else 1.9) * sc
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(22*sc)} {_fmt(9*sc)}" opacity="{0.76*(0.48+0.52*whip_w):.2f}"/>'
        )
    parts.append('</g>')

    # Move-specific frontal accent
    if mv == "roundhouse_kick":
        arc_pts = [
            (-76.0 * sc, -36.0 * sc),
            (-16.0 * sc, -58.0 * sc),
            (46.0 * sc, -44.0 * sc),
            (104.0 * sc, -4.0 * sc),
            (142.0 * sc, 48.0 * sc),
        ]
        arc_d = _tapered_arc_path(arc_pts, max_hw=21.0 * sc * pulse)
        parts.append(
            f'<path d="{arc_d}" fill="url(#{uid}_fswp)" stroke="{EMBER_VERMILION}" '
            f'stroke-width="{_fmt(2.1*sc)}" stroke-linejoin="round" opacity="{0.64*whip_w:.2f}"/>'
        )
    elif mv == "low_sweep_kick":
        arc_pts = [
            (-186.0 * sc, 24.0 * sc),
            (-96.0 * sc, 64.0 * sc),
            (4.0 * sc, 72.0 * sc),
            (104.0 * sc, 56.0 * sc),
            (178.0 * sc, 16.0 * sc),
        ]
        arc_d = _tapered_arc_path(arc_pts, max_hw=22.0 * sc * pulse)
        parts.append(
            f'<path d="{arc_d}" fill="url(#{uid}_fswp)" stroke="{INK}" '
            f'stroke-width="{_fmt(2.5*sc)}" stroke-linejoin="round" opacity="{0.90*whip_w:.2f}"/>'
        )
        dust_sc = sc * 0.60
        for dx, dy, rx, ry in ((-116, 52, 44, 19), (0, 62, 54, 22), (116, 50, 42, 19)):
            parts.append(
                f'<ellipse cx="{_fmt(dx*sc)}" cy="{_fmt(dy*sc)}" rx="{_fmt(rx*dust_sc)}" ry="{_fmt(ry*dust_sc)}" '
                f'fill="url(#{uid}_fdust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.3*dust_sc)}" '
                f'stroke-dasharray="{_fmt(12*dust_sc)} {_fmt(7*dust_sc)}" opacity="0.72"/>'
            )
    elif mv == "stomp_earthshaker":
        for idx, deg in enumerate((-165, -135, -95, -55, -20, 18, 52, 128, 160)):
            rad = math.radians(deg)
            reach = (96.0 + (idx % 3) * 52.0) * sc * exp
            xm = math.cos(rad + 0.12) * reach * 0.52
            ym = math.sin(rad + 0.12) * reach * 0.24
            x1 = math.cos(rad) * reach
            y1 = math.sin(rad) * reach * 0.30
            parts.append(
                f'<path d="M0,0 L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
                f'fill="none" stroke="{SANDSTONE}" stroke-width="{_fmt(5.4*sc)}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.68"/>'
                f'<path d="M0,0 L{_fmt(xm)},{_fmt(ym)} L{_fmt(x1)},{_fmt(y1)}" '
                f'fill="none" stroke="{CRACK_UMBER}" stroke-width="{_fmt(3.0*sc)}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
            )
        for i in range(10):
            ang = math.radians(i * 36.0 + 14.0)
            rad = (88.0 + (i % 3) * 44.0) * sc * exp
            rx_p = math.cos(ang) * rad
            ry_p = math.sin(ang) * rad * 0.48 - 28.0 * sc
            sz = (9.0 + (i % 3) * 4.0) * sc
            parts.append(
                f'<polygon points="0,{_fmt(-sz)} {_fmt(sz*0.92)},{_fmt(sz*0.35)} {_fmt(-sz*0.82)},{_fmt(sz*0.72)}" '
                f'transform="translate({_fmt(rx_p)},{_fmt(ry_p)}) rotate({_fmt(i*33)})" '
                f'fill="{CLAY_SHADE}" stroke="{INK}" stroke-width="{_fmt(1.9*sc)}" opacity="0.92"/>'
            )
    elif mv == "flying_jump_kick":
        dust_sc = sc * 0.58
        for dx, dy, rx, ry in ((-108, 66, 38, 18), (108, 64, 38, 18)):
            parts.append(
                f'<ellipse cx="{_fmt(dx*sc)}" cy="{_fmt(dy*sc)}" rx="{_fmt(rx*dust_sc)}" ry="{_fmt(ry*dust_sc)}" '
                f'fill="url(#{uid}_fdust)" stroke="{UMBER_INK}" stroke-width="{_fmt(1.2*dust_sc)}" '
                f'stroke-dasharray="{_fmt(12*dust_sc)} {_fmt(7*dust_sc)}" opacity="0.66"/>'
            )
    elif mv in ("front_push_kick", "front_snap_kick", "spinning_back_kick"):
        # Tight leg-aligned thrust/snap crescent strictly along the sole & lower shin path (face-safe)
        arc_pts = (
            [(-62.0 * sc, 56.0 * sc), (-12.0 * sc, 36.0 * sc), (42.0 * sc, 12.0 * sc), (84.0 * sc, -14.0 * sc)]
            if mv == "spinning_back_kick"
            else [(-44.0 * sc, 66.0 * sc), (-4.0 * sc, 36.0 * sc), (30.0 * sc, 8.0 * sc), (60.0 * sc, -12.0 * sc)]
        )
        arc_d = _tapered_arc_path(arc_pts, max_hw=16.5 * sc * pulse)
        parts.append(
            f'<path d="{arc_d}" fill="url(#{uid}_fswp)" stroke="{EMBER_VERMILION}" '
            f'stroke-width="{_fmt(2.0*sc)}" stroke-linejoin="round" opacity="{0.62*whip_w:.2f}"/>'
        )

    star_out = _starburst_path(0.0, 0.0, 62.0 * sc * pulse, 24.0 * sc * pulse, points=10, rot_deg=12.0 + p * 28.0, seed=83)
    star_in = _starburst_path(0.0, 0.0, 30.0 * sc * pulse, 12.0 * sc * pulse, points=7, rot_deg=30.0, seed=89)
    parts.append(
        f'<path d="{star_out}" fill="{GOLD_LIGHT}" stroke="{VERMILION}" '
        f'stroke-width="{_fmt(2.6*sc)}" stroke-linejoin="round" opacity="{0.92*whip_w:.2f}"/>'
        f'<path d="{star_in}" fill="{WARM_CREAM}" stroke="{INK}" '
        f'stroke-width="{_fmt(1.8*sc)}" stroke-linejoin="round" opacity="{0.95*whip_w:.2f}"/>'
    )

    inner = "\n".join(parts)
    return f'<g id="{uid}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({sx_dir},1)">\n{inner}\n</g>'


def kick_fx_svg(
    move: str,
    phase: float = 0.5,
    cx: float = 640.0,
    cy: float = 420.0,
    scale: float = 1.0,
    flip: bool = False,
    uid: Optional[str] = None,
    view: str = "side",
) -> str:
    """Return a warm-crayon SVG `<g>` with sweeping leg motion arcs, impact shockwaves,
    airborne dust trails, radial wind-burst rings, and earth-crack rings across
    `"side"`, `"3/4"`, and `"front"` views.

    Parameters
    ----------
    move : str
        One of `KICK_MOVES`.
    phase : float
        Normalized animation phase in `[0.0, 1.0]` (`NaN`/`Inf` sanitized to `0.5`).
    cx, cy : float
        Canvas coordinates of the kick strike/impact center.
    scale : float
        Uniform FX scale factor (clamped to `[0.1, 5.0]`).
    flip : bool
        When `True`, mirrors horizontal strike direction (`scale(-1, 1)`).
    uid : Optional[str]
        Optional unique ID prefix for SVG `<defs>` gradients.
    view : str
        Camera angle (`"side"`, `"3/4"` / `"3-4"` / `"three_quarter"`, or `"front"`).
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    x = _sanitize_float(cx, default=640.0)
    y = _sanitize_float(cy, default=420.0)
    sc = max(0.1, min(5.0, _sanitize_float(scale, default=1.0)))
    sx_dir = -1 if bool(flip) else 1
    tag = _clean_uid(uid, prefix="kfx")

    if vw == "three_quarter":
        return _fx_three_quarter_kick(mv, p, x, y, sx_dir, sc, tag)
    if vw == "front":
        return _fx_front_radial_kick(mv, p, x, y, sx_dir, sc, tag)

    if mv in ("front_snap_kick", "front_push_kick"):
        return _fx_front_snap_kick(p, x, y, sx_dir, sc, tag)
    if mv in ("roundhouse_kick", "spinning_back_kick"):
        return _fx_roundhouse_kick(p, x, y, sx_dir, sc, tag)
    if mv == "flying_jump_kick":
        return _fx_flying_jump_kick(p, x, y, sx_dir, sc, tag)
    if mv == "low_sweep_kick":
        return _fx_low_sweep_kick(p, x, y, sx_dir, sc, tag)
    return _fx_stomp_earthshaker(p, x, y, sx_dir, sc, tag)


# ---------------------------------------------------------------------------
# 3. CHARACTER RESOLUTION, 3/4 & FRONT LEG ARTICULATION, DRAPE FLOW & ARENA
# ---------------------------------------------------------------------------


def _iter_figures(char_obj: Any) -> List[Any]:
    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)
    return targets


def _extract_skin_palette(char_obj: Any) -> Dict[str, str]:
    for fig in _iter_figures(char_obj):
        sk = getattr(fig, "sk", None)
        if isinstance(sk, dict) and "base" in sk:
            return {
                "base": str(sk.get("base", SKIN_DEFAULT_BASE)),
                "light": str(sk.get("light", SKIN_DEFAULT_LIGHT)),
                "shade": str(sk.get("shade", SKIN_DEFAULT_SHADE)),
            }
    return {
        "base": SKIN_DEFAULT_BASE,
        "light": SKIN_DEFAULT_LIGHT,
        "shade": SKIN_DEFAULT_SHADE,
    }


def _ensure_unarmed(char_obj: Any) -> None:
    """Guarantee every arm on a Figure or MultiHead is bare-handed when unarmed=True."""
    for t in _iter_figures(char_obj):
        arms = getattr(t, "arms", None)
        if isinstance(arms, (list, tuple)):
            for arm in arms:
                if hasattr(arm, "hold"):
                    arm.hold = None
                if getattr(arm, "hand", None) in (None, "hold", "rest"):
                    arm.hand = "fist"


def _is_female_saree_character(canon_name: str, char_obj: Any) -> bool:
    """Detect whether a fighter is female or wearing a saree/lehenga/ghagra/skirt."""
    key = str(canon_name or "").strip().lower()
    if key in _FEMALE_SAREE_CHARS:
        return True
    for fig in _iter_figures(char_obj):
        if str(getattr(fig, "lower", "none") or "").strip().lower() in _SAREE_LOWER_GARMENTS:
            return True
        if str(getattr(fig, "gender", "") or "").strip().lower() == "female":
            return True
    return False


def _resolve_saree_style(saree_style: Optional[str], move: str) -> str:
    """Resolve saree drape mode: 'nivi' (flowing pleats) vs 'veeragachche' (tucked warrior drape)."""
    mv = _norm_move(move)
    if saree_style is not None:
        st = str(saree_style).strip().lower().replace("-", "_").replace(" ", "_")
        if st in ("veeragachche", "warrior", "kashta", "tucked", "kachcha"):
            return "veeragachche"
        if st in ("nivi", "flowing", "pleated", "classic"):
            return "nivi"
    if mv in ("flying_jump_kick", "spinning_back_kick"):
        return "veeragachche"
    return "nivi"


def _mix_warm_hex(hex_col: str, factor: float) -> str:
    """Safely lighten/darken a hex color while staying inside warm-crayon bounds."""
    s = str(hex_col or VERMILION).strip()
    if not (s.startswith("#") and len(s) == 7):
        return VERMILION
    try:
        r = int(s[1:3], 16)
        g = int(s[3:5], 16)
        b = int(s[5:7], 16)
    except ValueError:
        return VERMILION
    if factor < 1.0:
        r = max(24, min(246, int(round(r * factor))))
        g = max(18, min(242, int(round(g * factor))))
        b = max(22, min(236, int(round(b * factor))))
    else:
        u = min(0.55, (factor - 1.0) * 0.72)
        r = max(24, min(248, int(round(r + (248 - r) * u))))
        g = max(18, min(240, int(round(g + (240 - g) * u))))
        b = max(22, min(216, int(round(b + (216 - b) * u))))
    return f"#{r:02x}{g:02x}{b:02x}"


def _extract_saree_palette(canon_name: str, char_obj: Any) -> Tuple[str, str, str, str]:
    """Return warm-crayon (base_col, zari_col, shade_col, light_col) for a female saree character."""
    key = str(canon_name or "").strip().lower()
    if key == "kali":
        return ("#2e3a6a", GOLD_BRIGHT, "#1f1840", "#526296")
    for fig in _iter_figures(char_obj):
        lower = str(getattr(fig, "lower", "none") or "").strip().lower()
        lc = getattr(fig, "lc", None)
        if lower in _SAREE_LOWER_GARMENTS and isinstance(lc, str) and lc.startswith("#") and len(lc) == 7:
            if lc.lower() != "#f2f0e6" and lc.lower() not in (chr(35) + "ffffff", chr(35) + "000000"):
                base_col = lc
                zari_col = GOLD_BRIGHT
                shade_col = _mix_warm_hex(base_col, 0.70)
                light_col = _mix_warm_hex(base_col, 1.32)
                return (base_col, zari_col, shade_col, light_col)
    base_col, zari_col, shade_col = _CHAR_DRAPE_PALETTE.get(
        key, (VERMILION, GOLD_BRIGHT, CRIMSON_DEEP)
    )
    light_col = _mix_warm_hex(base_col, 1.32)
    return (base_col, zari_col, shade_col, light_col)


def _payal_glints_svg(
    ax: float,
    ay: float,
    phase: float,
    scale: float,
    uid: str,
    is_front: bool = False,
) -> str:
    """Render golden payal/ghungroo ankle bells and crisp impact-peak (0.42-0.65) sparkles."""
    p = _sanitize_phase(phase, default=0.5)
    env = _kick_phase_envelopes(p)
    imp = env["impact_burst"]
    sc = max(0.15, float(scale))
    parts: List[str] = []

    if not is_front:
        # Delicate curved golden payal chain & 4 ghungroo beads on the kicking ankle
        r_band = 26.0 * sc
        parts.append(
            f'<path d="M{_fmt(ax - r_band)},{_fmt(ay - 12*sc)} '
            f'Q{_fmt(ax)},{_fmt(ay + 4*sc)} {_fmt(ax + r_band)},{_fmt(ay - 10*sc)}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(13.0*sc)}" stroke-linecap="round"/>'
            f'<path d="M{_fmt(ax - r_band)},{_fmt(ay - 12*sc)} '
            f'Q{_fmt(ax)},{_fmt(ay + 4*sc)} {_fmt(ax + r_band)},{_fmt(ay - 10*sc)}" '
            f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(7.2*sc)}" stroke-linecap="round"/>'
            f'<path d="M{_fmt(ax - r_band*0.85)},{_fmt(ay - 12*sc)} '
            f'Q{_fmt(ax)},{_fmt(ay + 1*sc)} {_fmt(ax + r_band*0.85)},{_fmt(ay - 10*sc)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(2.6*sc)}" stroke-linecap="round" opacity="0.90"/>'
        )
        for bi, bx_off in enumerate((-22.0, -11.0, 0.0, 11.0, 22.0)):
            by_off = 6.5 if abs(bx_off) < 12.0 else 1.0
            parts.append(
                f'<circle cx="{_fmt(ax + bx_off*sc)}" cy="{_fmt(ay + by_off*sc)}" '
                f'r="{_fmt(5.6*sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(2.2*sc)}"/>'
                f'<circle cx="{_fmt(ax + (bx_off - 1.5)*sc)}" cy="{_fmt(ay + (by_off - 1.7)*sc)}" '
                f'r="{_fmt(2.2*sc)}" fill="{BUTTER_CREAM}" stroke="none"/>'
            )
    else:
        # Front-view ghungroo beads hanging around the foreground anklet cuff
        for bx_off, by_off in ((-26.0, 9.0), (-13.0, 14.5), (0.0, 16.5), (13.0, 14.5), (26.0, 9.0)):
            parts.append(
                f'<circle cx="{_fmt(ax + bx_off*sc)}" cy="{_fmt(ay + by_off*sc)}" '
                f'r="{_fmt(4.8*sc)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.8*sc)}"/>'
                f'<circle cx="{_fmt(ax + (bx_off - 1.3)*sc)}" cy="{_fmt(ay + (by_off - 1.3)*sc)}" '
                f'r="{_fmt(1.8*sc)}" fill="{BUTTER_CREAM}" stroke="none"/>'
            )

    # Crisp golden payal strike glints across explosive extension (0.26-0.60)
    whip_g = max(imp, 0.62 * min(1.0, env.get("shin_whip", 0.0)))
    if whip_g > 0.14:
        g_op = min(0.98, 0.30 + 0.68 * whip_g)
        glint_specs = (
            (-44.0, -34.0, 36.0, 1.0),
            (46.0, -26.0, 30.0, 0.96),
            (24.0, 38.0, 24.0, 0.90),
            (-32.0, 34.0, 20.0, 0.86),
        ) if not is_front else (
            (-42.0, -8.0, 24.0, 1.0),
            (44.0, -6.0, 21.0, 0.96),
            (28.0, 28.0, 18.0, 0.90),
            (-30.0, 26.0, 16.0, 0.86),
        )
        for idx_g, (gx_o, gy_o, gr, go_m) in enumerate(glint_specs):
            gx = ax + gx_o * sc * (0.85 + 0.25 * imp)
            gy = ay + gy_o * sc * (0.85 + 0.25 * imp)
            r_out = gr * sc * (0.72 + 0.38 * imp)
            r_in = r_out * 0.24
            # Crisp 4-point warm-gold sparkle star
            star_d = (
                f"M{_fmt(gx)},{_fmt(gy - r_out)} "
                f"L{_fmt(gx + r_in)},{_fmt(gy - r_in)} "
                f"L{_fmt(gx + r_out)},{_fmt(gy)} "
                f"L{_fmt(gx + r_in)},{_fmt(gy + r_in)} "
                f"L{_fmt(gx)},{_fmt(gy + r_out)} "
                f"L{_fmt(gx - r_in)},{_fmt(gy + r_in)} "
                f"L{_fmt(gx - r_out)},{_fmt(gy)} "
                f"L{_fmt(gx - r_in)},{_fmt(gy - r_in)} Z"
            )
            parts.append(
                f'<path d="{star_d}" fill="{BUTTER_CREAM}" stroke="{TEMPLE_GOLD}" '
                f'stroke-width="{_fmt(2.0*sc)}" stroke-linejoin="round" opacity="{g_op * go_m:.2f}"/>'
                f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="{_fmt(r_in*0.95)}" '
                f'fill="{GOLD_LIGHT}" stroke="none" opacity="{g_op:.2f}"/>'
            )
        # Subtle golden chime-ring arcs radiating off the payal
        ch_r = (36.0 + 18.0 * imp) * sc
        parts.append(
            f'<path d="M{_fmt(ax - ch_r)},{_fmt(ay - ch_r*0.45)} '
            f'A{_fmt(ch_r)},{_fmt(ch_r)} 0 0,1 {_fmt(ax + ch_r)},{_fmt(ay - ch_r*0.35)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(3.2*sc)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(12*sc)} {_fmt(8*sc)}" opacity="{0.76*imp:.2f}"/>'
        )

    return f'<g id="{uid}_payal">' + "".join(parts) + "</g>"



def _shoulder_retraction_shimmer_svg(
    fig: Any,
    retract_t: float,
    view: str,
    facing: int,
    retracted_count: int,
    uid: str,
) -> Tuple[str, str]:
    """Render warm-gold divine shoulder shimmer motes in Figure design space for
    retracted non-essential extra arms across `front`, `3/4`, and `side` views.

    Returns `(back_glow_svg, front_motes_svg)` using 100% warm-crayon golds/creams
    (`#ffe27a`, `#e8c05c`, `#e8a13a`, `#fff4ca`, `#faf2dc`, `#2a1f45`).
    """
    rt = _clamp01(_sanitize_float(retract_t, 0.85))
    rc = max(0, int(_sanitize_float(retracted_count, 0)))
    if rt <= 0.04 or rt >= 0.99 or rc <= 0:
        return "", ""

    vw = _norm_view(view)
    fd = 1 if int(_sanitize_float(facing, 1)) >= 0 else -1
    tag = _clean_uid(uid, prefix="marm")

    # Generous warm-gold bell curve so rt=0.85 stays luminous (~0.66) without clutter
    u_env = _clamp01((rt - 0.03) / 0.96)
    env = math.sin(math.pi * u_env) ** 0.55
    density = min(1.35, 0.82 + 0.09 * rc)
    sw = _sanitize_float(getattr(fig, "sw", 132.0), 132.0)
    sw = max(84.0, min(200.0, sw))

    # Shoulder socket anchors in crayon_human Figure design space (head center x=540)
    if vw == "front":
        sx_off = max(92.0, sw - 6.0)
        sockets = [(540.0 - sx_off, 986.0, -1), (540.0 + sx_off, 986.0, 1)]
    elif vw == "three_quarter":
        sockets = [
            (540.0 - fd * (30.0 + sw * 0.50), 986.0, -fd),
            (540.0 + fd * (24.0 + sw * 0.40), 984.0, fd),
        ]
    else:  # side
        sockets = [
            (540.0 - fd * 30.0, 986.0, -fd),
            (540.0 + fd * 22.0, 984.0, fd),
        ]

    # Contracting radius as extra arms dissolve inward toward the shoulder socket
    ring_scale = _lerp(1.18, 0.62, _smoothstep(rt)) * density
    mote_cols = (GOLD_LIGHT, GOLD_BRIGHT, SAFFRON, BUTTER_CREAM, IVORY)

    back_parts: List[str] = [
        f'<g id="{tag}_shmr_bg" data-fx="multi_arm_retract_shimmer" opacity="{min(0.92, 0.34 + 0.58 * env):.2f}">',
        f'<defs>'
        f'<radialGradient id="{tag}_sg" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{BUTTER_CREAM}" stop-opacity="0.86"/>'
        f'<stop offset="46%" stop-color="{GOLD_LIGHT}" stop-opacity="0.54"/>'
        f'<stop offset="82%" stop-color="{SAFFRON}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>',
    ]
    front_parts: List[str] = [
        f'<g id="{tag}_shmr_fg" data-fx="multi_arm_retract_motes" opacity="{min(0.95, 0.40 + 0.55 * env):.2f}">',
    ]

    motes_per_socket = min(9, 4 + (rc + 1) // 2)
    for s_idx, (sx, sy, out_sd) in enumerate(sockets):
        rx_glow = (86.0 + 18.0 * env) * ring_scale
        ry_glow = (98.0 + 22.0 * env) * ring_scale
        back_parts.append(
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(rx_glow)}" ry="{_fmt(ry_glow)}" '
            f'fill="url(#{tag}_sg)"/>'
        )
        # Contracting dashed warm-gold dissolve rings
        r_ring1 = 62.0 * ring_scale
        r_ring2 = 90.0 * ring_scale
        back_parts.append(
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(r_ring1)}" ry="{_fmt(r_ring1 * 1.12)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.2" '
            f'stroke-dasharray="22 14" stroke-linecap="round" opacity="{0.76 * env:.2f}"/>'
            f'<ellipse cx="{_fmt(sx + out_sd * 10.0)}" cy="{_fmt(sy - 4.0)}" '
            f'rx="{_fmt(r_ring2)}" ry="{_fmt(r_ring2 * 1.08)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="3.6" '
            f'stroke-dasharray="12 18" stroke-linecap="round" opacity="{0.58 * env:.2f}"/>'
        )

        # Warm-gold floating dissolve motes & 4-point celestial sparkles
        for mi in range(motes_per_socket):
            seed_i = s_idx * 31 + mi * 7
            h1 = _hash01(seed_i, 19)
            h2 = _hash01(seed_i, 43)
            # Fan outward on the shoulder side so face remains 100% unobstructed
            base_ang = (-0.78 + 1.56 * (mi / float(max(1, motes_per_socket - 1))))
            rad = (48.0 + 82.0 * h1) * ring_scale * _lerp(1.12, 0.72, rt)
            mx = sx + out_sd * abs(math.cos(base_ang)) * rad + (h2 - 0.5) * 28.0
            my = sy + math.sin(base_ang) * rad * 1.18 - 18.0 * rt
            col = mote_cols[(mi + s_idx) % len(mote_cols)]
            if mi % 3 == 0:
                sr = (11.0 + 7.0 * h2) * (0.72 + 0.32 * env)
                ri = sr * 0.28
                star_d = (
                    f"M{_fmt(mx)},{_fmt(my - sr)} L{_fmt(mx + ri)},{_fmt(my - ri)} "
                    f"L{_fmt(mx + sr)},{_fmt(my)} L{_fmt(mx + ri)},{_fmt(my + ri)} "
                    f"L{_fmt(mx)},{_fmt(my + sr)} L{_fmt(mx - ri)},{_fmt(my + ri)} "
                    f"L{_fmt(mx - sr)},{_fmt(my)} L{_fmt(mx - ri)},{_fmt(my - ri)} Z"
                )
                front_parts.append(
                    f'<path d="{star_d}" fill="{BUTTER_CREAM}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="2.4" stroke-linejoin="round" opacity="{min(0.96, 0.55 + 0.41 * env):.2f}"/>'
                )
            else:
                mr = (5.0 + 5.5 * h2) * (0.75 + 0.30 * env)
                front_parts.append(
                    f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                    f'fill="{col}" stroke="{INK}" stroke-width="1.8" opacity="{min(0.92, 0.48 + 0.44 * env):.2f}"/>'
                )
                # Subtle warm dissolve comet tail drifting inward toward socket
                tx = _lerp(mx, sx, 0.26)
                ty = _lerp(my, sy, 0.26)
                front_parts.append(
                    f'<line x1="{_fmt(mx)}" y1="{_fmt(my)}" x2="{_fmt(tx)}" y2="{_fmt(ty)}" '
                    f'stroke="{GOLD_LIGHT}" stroke-width="2.8" stroke-linecap="round" opacity="{0.52 * env:.2f}"/>'
                )

    back_parts.append("</g>")
    front_parts.append("</g>")
    return "\n".join(back_parts), "\n".join(front_parts)


def _apply_multi_arm_retraction(
    char_obj: Any,
    view: str,
    facing: int,
    retract_t: float = 0.85,
    uid: str = "marm",
) -> None:
    """Smoothly retract non-essential extra arms on multi-arm deities (Durga 8-arm,
    Kali 4-arm, Chamunda 4-arm, etc.) into warm-gold divine shoulder shimmer motes
    during dynamic kicks while keeping the 2 primary balance/guard arms crisp."""
    rt = _clamp01(_sanitize_float(retract_t, 0.85))
    if rt <= 0.02:
        return
    vw = _norm_view(view)
    fd = 1 if int(_sanitize_float(facing, 1)) >= 0 else -1

    for f_idx, fig in enumerate(_iter_figures(char_obj)):
        arms = getattr(fig, "arms", None)
        layers = getattr(fig, "layers", None)
        if not isinstance(arms, (list, tuple)) or len(arms) <= 2 or not isinstance(layers, dict):
            continue

        # Identify the 2 primary balance/guard arms (1 front-L, 1 front-R)
        front_l = [i for i, a in enumerate(arms) if getattr(a, "sd", -1) < 0 and not getattr(a, "back", False)]
        front_r = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0 and not getattr(a, "back", False)]
        all_l = [i for i, a in enumerate(arms) if getattr(a, "sd", -1) < 0]
        all_r = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0]

        keep_indices: List[int] = []
        if front_l or all_l:
            keep_indices.append((front_l or all_l)[0])
        if front_r or all_r:
            cand_r = (front_r or all_r)[0]
            if cand_r not in keep_indices:
                keep_indices.append(cand_r)
        if len(keep_indices) < 2:
            for i in range(len(arms)):
                if i not in keep_indices:
                    keep_indices.append(i)
                if len(keep_indices) >= 2:
                    break

        keep_set = set(keep_indices)
        primary_arms = [arms[i] for i in range(len(arms)) if i in keep_set]
        extra_arms = [arms[i] for i in range(len(arms)) if i not in keep_set]
        retracted_count = len(extra_arms)
        if retracted_count <= 0:
            continue

        arm_render_fn = (
            getattr(fig, "_arms_side", None)
            if vw == "side"
            else (getattr(fig, "_arms_tq", None) if vw == "three_quarter" else getattr(fig, "_arms", None))
        )
        if not callable(arm_render_fn):
            continue

        # Build warm-gold shoulder shimmer motes
        back_shimmer, front_shimmer = _shoulder_retraction_shimmer_svg(
            fig, rt, vw, fd, retracted_count=retracted_count, uid=f"{uid}_{f_idx}"
        )

        # Mid-retraction (0.02 < rt < 0.72): smoothly tuck & fade extra arms behind shoulders
        faded_extra_chunks: List[str] = []
        if rt < 0.72:
            e = _smoothstep(rt / 0.72)
            fade_op = max(0.08, 1.0 - e)
            tucked_extras = []
            for idx_ex, a in enumerate(extra_arms):
                try:
                    import copy as _copy
                    c = _copy.copy(a)
                except Exception:
                    continue
                base_ul = _sanitize_float(getattr(c, "ul", 190.0), 190.0)
                base_fl = _sanitize_float(getattr(c, "fl", 185.0), 185.0)
                base_u = _sanitize_float(getattr(c, "upper", 30.0), 30.0)
                base_f = _sanitize_float(getattr(c, "fore", 45.0), 45.0)
                u_sign = -1.0 if base_u < -1.0 else 1.0
                spread = float(idx_ex) - 0.5 * float(max(1, len(extra_arms) - 1))
                c.ul = max(36.0, base_ul * (1.0 - 0.68 * e))
                c.fl = max(28.0, base_fl * (1.0 - 0.74 * e))
                c.upper = _lerp(base_u, u_sign * max(18.0, min(68.0, 34.0 + spread * 9.0)), e)
                c.fore = _lerp(base_f, u_sign * max(26.0, min(92.0, 52.0 + spread * 6.0)), e)
                c.hold = None
                c.back = True
                tucked_extras.append(c)

            if tucked_extras:
                layers["arms_back"] = []
                layers["arms"] = []
                layers["hands"] = []
                fig.arms = tucked_extras
                try:
                    arm_render_fn()
                except Exception:
                    pass
                raw_ex = list(layers.get("arms_back") or []) + list(layers.get("arms") or []) + list(layers.get("hands") or [])
                if raw_ex:
                    faded_extra_chunks.append(
                        f'<g opacity="{fade_op:.2f}">' + "".join(raw_ex) + "</g>"
                    )

        # Render ONLY the 2 primary balance/guard arms crisply at full opacity
        layers["arms_back"] = []
        layers["arms"] = []
        layers["hands"] = []
        fig.arms = primary_arms
        try:
            arm_render_fn()
        except Exception:
            pass

        # Sandwich: warm-gold shoulder aura behind -> fading tucked extras -> crisp primary arms -> warm-gold sparkle motes in front
        if back_shimmer:
            layers["arms_back"] = [back_shimmer] + faded_extra_chunks + list(layers.get("arms_back") or [])
        elif faded_extra_chunks:
            layers["arms_back"] = faded_extra_chunks + list(layers.get("arms_back") or [])

        if front_shimmer:
            layers.setdefault("fx", [])
            layers["fx"].append(front_shimmer)


def _apply_saree_kick_drape(
    char_obj: Any,
    canon_name: str,
    pose_dict: Dict[str, Any],
    move: str,
    phase: float,
    view: str = "side",
    saree_style: Optional[str] = None,
) -> None:
    """Replace stiff tube-skirt poke-through on female characters with dignified dynamic
    saree drape physics (pleat fanning, sweeping zari border, veeragachche warrior tuck,
    and payal/ghungroo ankle glints) in both 'side' and 'three_quarter' views."""
    vw = _norm_view(view)
    if vw not in ("side", "three_quarter"):
        return
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    style = _resolve_saree_style(saree_style, mv)
    base_col, zari_col, shade_col, light_col = _extract_saree_palette(canon_name, char_obj)
    deep_col = _mix_warm_hex(base_col, 0.52)

    env = _kick_phase_envelopes(p)
    whip = min(1.0, env["shin_whip"])
    ch_knee = env["chamber_knee"]
    antic_dip = env["antic_dip"]
    cushion = env["cushion"]
    hip_piv = env["hip_pivot_env"]
    cloth_lag = env["cloth_lag"]
    damped = env["damped_wave"]
    imp = env["impact_burst"]
    key_name = str(canon_name or "").strip().lower()

    for fig in _iter_figures(char_obj):
        layers = getattr(fig, "layers", None)
        if not isinstance(layers, dict) or "legs" not in layers or "lower2" not in layers:
            continue
        legs_spec = pose_dict.get("legs") or getattr(fig, "legs", None) or {}
        if not isinstance(legs_spec, dict):
            continue

        fd = int(getattr(fig, "facing", 1))
        u = getattr(fig, "uid", "sr")
        bm_fn = getattr(fig, "_body_metrics_side", None)
        bm = bm_fn() if callable(bm_fn) else {"is_kid": False, "b_eff": 1.0, "bx_lum": 484.0, "bx_hip": 468.0, "hip_x": 598.0, "waist_x": 584.0}
        is_kid = bool(bm.get("is_kid", False))
        b_eff = float(bm.get("b_eff", 1.0))

        tl_, sl_ = (242.0, 208.0) if is_kid else (290.0, 250.0)
        hy0_ = 1396.0 if is_kid else 1310.0
        horiz_scale = 0.86 if vw == "three_quarter" else 1.0
        twist_shift = _sanitize_float(pose_dict.get("hip_twist_deg", 0.0)) * 0.45 if vw == "three_quarter" else 0.0

        # Far = standing/plant leg, Near = kicking leg
        far_sd, near_sd = fd, -fd
        plant_key = "L" if far_sd == -1 else "R"
        kick_key = "L" if near_sd == -1 else "R"

        sp_p = legs_spec.get(plant_key) or {}
        sp_k = legs_spec.get(kick_key) or {}

        th_p = math.radians(_sanitize_float(sp_p.get("thigh", 8.0)))
        sh_p = math.radians(_sanitize_float(sp_p.get("shin", -12.0)))
        lift_p = max(0.0, min(1.0, _sanitize_float(sp_p.get("lift", 0.0))))

        th_k = math.radians(_sanitize_float(sp_k.get("thigh", 60.0)))
        sh_k = math.radians(_sanitize_float(sp_k.get("shin", 50.0)))
        lift_k = max(0.0, min(1.0, _sanitize_float(sp_k.get("lift", 0.0))))

        if vw == "three_quarter":
            hx_p = 540.0 + far_sd * 38.0 * (0.55 + 0.45 * b_eff)
            hx_k = 540.0 + near_sd * 48.0 * (0.55 + 0.45 * b_eff) + twist_shift
        else:
            hx_p = 540.0 + fd * 10.0
            hx_k = 540.0 - fd * 6.0

        kx_p = hx_p + fd * tl_ * math.sin(th_p) * horiz_scale
        ky_p = hy0_ + tl_ * math.cos(th_p) - lift_p * (66.0 if vw == "three_quarter" else 65.0)
        ax_p = kx_p + fd * sl_ * math.sin(sh_p) * horiz_scale
        ay_p = ky_p + sl_ * math.cos(sh_p) - lift_p * (42.0 if vw == "three_quarter" else 40.0)

        kx_k = hx_k + fd * tl_ * math.sin(th_k) * horiz_scale
        ky_k = hy0_ + tl_ * math.cos(th_k) - lift_k * (66.0 if vw == "three_quarter" else 65.0)
        ax_k = kx_k + fd * sl_ * math.sin(sh_k) * horiz_scale
        ay_k = ky_k + sl_ * math.cos(sh_k) - lift_k * (42.0 if vw == "three_quarter" else 40.0)

        # Waist coordinates in Figure space (accounting for facing fd)
        w_back_off = 58.0 if vw == "side" else 88.0
        w_front_off = 56.0 if vw == "side" else 86.0
        wx_back = 540.0 - fd * w_back_off
        wx_front = 540.0 + fd * w_front_off
        y_waist = 1226.0
        hip_back_x = 540.0 - fd * (76.0 if vw == "side" else 104.0)
        hip_front_x = 540.0 + fd * (64.0 if vw == "side" else 96.0)

        # Preserve standing leg in layers["legs"] and lift kicking leg into lower2 sandwich
        # so kicking leg renders cleanly ABOVE standing saree column and BELOW front silk pleats!
        raw_legs = list(layers.get("legs") or [])
        orig_lower2 = list(layers.get("lower2") or [])
        saved_far = getattr(fig, "_lck_far_leg_chunks", None)
        saved_near = getattr(fig, "_lck_near_leg_chunks", None)
        if isinstance(saved_far, list) and isinstance(saved_near, list) and saved_far and saved_near:
            stand_leg_chunks = list(saved_far)
            kick_leg_chunks = list(saved_near)
        elif len(raw_legs) >= 4:
            split_i = len(raw_legs) // 2
            stand_leg_chunks = raw_legs[:split_i]
            kick_leg_chunks = raw_legs[split_i:]
        else:
            stand_leg_chunks = raw_legs
            kick_leg_chunks = []
        setattr(fig, "_lck_far_leg_chunks", list(stand_leg_chunks))
        setattr(fig, "_lck_near_leg_chunks", list(kick_leg_chunks))

        is_kali_minimal = (key_name == "kali" and str(getattr(fig, "lower", "none")) == "none")

        # Unit direction along kicking thigh & shin for exact silk cuff placement
        kt_dx, kt_dy = kx_k - hx_k, ky_k - hy0_
        kt_len = math.hypot(kt_dx, kt_dy) or 1.0
        kt_nx, kt_ny = -kt_dy / kt_len, kt_dx / kt_len
        # Ensure normal points upward/outward on top of thigh
        if kt_ny > 0:
            kt_nx, kt_ny = -kt_nx, -kt_ny

        ks_dx, ks_dy = ax_k - kx_k, ay_k - ky_k
        ks_len = math.hypot(ks_dx, ks_dy) or 1.0
        ks_nx, ks_ny = -ks_dy / ks_len, ks_dx / ks_len
        if ks_ny > 0:
            ks_nx, ks_ny = -ks_nx, -ks_ny

        # Secondary cloth wave lag + 12 Hz on-twos silk boil + crouch coil tension + controlled settle drop
        boil_s = float(env.get("boil_sin", 0.0))
        boil_c = float(env.get("boil_cos", 0.0))
        coil_pull = antic_dip * 30.0
        settle_drop = cushion * 22.0
        wave_dy = (20.0 * cloth_lag + 12.0 * damped + settle_drop - 12.0 * antic_dip + 7.5 * boil_s * (0.35 + 0.65 * cloth_lag)) * (1.0 if mv != "low_sweep_kick" else 0.52)
        wave_dx = -fd * (24.0 * cloth_lag + 9.0 * damped + coil_pull * 0.68 + 6.0 * boil_c * cloth_lag)

        back_drape_parts: List[str] = []
        front_drape_parts: List[str] = []

        if is_kali_minimal:
            # Respectful fierce Kali martial warrior drape: keep her iconic waist garland & kicking leg
            # silhouette crisp while trailing a dynamic dark-indigo/crimson silk thigh-sash with korvai zari
            cuff_t = 0.56
            cx_k = _lerp(hx_k, kx_k, cuff_t)
            cy_k = _lerp(hy0_, ky_k, cuff_t)
            is_air_k = mv in ("flying_jump_kick", "spinning_back_kick")
            hem_p_x = (hip_back_x - fd * (175.0 + 65.0 * cloth_lag)) if is_air_k else (ax_p - fd * 38.0 + wave_dx * 0.6)
            hem_p_y = (hy0_ + 130.0 - 45.0 * whip + wave_dy * 0.4) if is_air_k else min(1760.0, ky_p + 125.0)
            sash_d = (
                f"M{_fmt(wx_back)},{_fmt(y_waist + 14)} "
                f"L{_fmt(wx_front)},{_fmt(y_waist + 14)} "
                f"Q{_fmt(_lerp(wx_front, cx_k, 0.55) + kt_nx*34)},{_fmt(_lerp(y_waist + 14, cy_k, 0.55) + kt_ny*34)} "
                f"{_fmt(cx_k + kt_nx*34)},{_fmt(cy_k + kt_ny*34)} "
                f"L{_fmt(cx_k - kt_nx*38)},{_fmt(cy_k - kt_ny*38)} "
                f"Q{_fmt(_lerp(cx_k, hem_p_x, 0.48) + wave_dx*0.45)},{_fmt(_lerp(cy_k, hem_p_y, 0.48) + 38 + wave_dy*0.5)} "
                f"{_fmt(hem_p_x)},{_fmt(hem_p_y)} "
                f"Q{_fmt(hip_back_x - fd*88 + wave_dx)},{_fmt(_lerp(y_waist + 28, hem_p_y, 0.45))} "
                f"{_fmt(wx_back)},{_fmt(y_waist + 14)} Z"
            )
            zari_hem_d = (
                f"M{_fmt(cx_k + kt_nx*32)},{_fmt(cy_k + kt_ny*32)} "
                f"L{_fmt(cx_k - kt_nx*36)},{_fmt(cy_k - kt_ny*36)} "
                f"Q{_fmt(_lerp(cx_k, hem_p_x, 0.48) + wave_dx*0.45)},{_fmt(_lerp(cy_k, hem_p_y, 0.48) + 34 + wave_dy*0.5)} "
                f"{_fmt(hem_p_x)},{_fmt(hem_p_y)}"
            )
            front_drape_parts.append(
                f'<path d="{sash_d}" fill="{base_col}" stroke="{INK}" stroke-width="7.5" stroke-linejoin="round" opacity="0.94"/>'
                f'<path d="M{_fmt(wx_back + fd*18)},{_fmt(y_waist + 28)} Q{_fmt(_lerp(wx_back, hem_p_x, 0.52))},{_fmt(_lerp(y_waist + 30, hem_p_y, 0.55))} {_fmt(hem_p_x + fd*18)},{_fmt(hem_p_y - 16)}" fill="none" stroke="{light_col}" stroke-width="5.0" opacity="0.58"/>'
                f'<path d="M{_fmt(540.0)},{_fmt(y_waist + 30)} Q{_fmt(_lerp(540.0, cx_k, 0.55))},{_fmt(_lerp(y_waist + 35, cy_k, 0.55) + 18)} {_fmt(cx_k - kt_nx*14)},{_fmt(cy_k - kt_ny*14)}" fill="none" stroke="{shade_col}" stroke-width="6.0" opacity="0.65"/>'
                f'<path d="{zari_hem_d}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{zari_hem_d}" fill="none" stroke="{zari_col}" stroke-width="10.5" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{zari_hem_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="2.8" stroke-linecap="round" opacity="0.82"/>'
            )
            # Keep Kali's existing waist adornment (non-leg chunks) on top of waist
            kali_waist = [c for c in orig_lower2 if c not in kick_leg_chunks]
            front_drape_parts.extend(kali_waist)

        elif style == "veeragachche":
            # --- VEERAGACHCHE: Tucked Warrior Saree Drape ---
            # 1. Back standing-leg tucked silk wrap (drapes cleanly down standing leg to above ankle)
            p_hem_y = min(1815.0, ay_p - 24.0)
            p_back_x = ax_p - fd * 56.0 + wave_dx * 0.45
            p_front_x = ax_p + fd * 46.0
            back_col_d = (
                f"M{_fmt(wx_back)},{_fmt(y_waist)} L{_fmt(wx_front)},{_fmt(y_waist)} "
                f"Q{_fmt(kx_p + fd*58)},{_fmt(ky_p)} {_fmt(p_front_x)},{_fmt(p_hem_y)} "
                f"Q{_fmt(ax_p)},{_fmt(p_hem_y + 18)} {_fmt(p_back_x)},{_fmt(p_hem_y)} "
                f"Q{_fmt(hip_back_x - fd*24)},{_fmt(_lerp(y_waist, p_hem_y, 0.48))} {_fmt(wx_back)},{_fmt(y_waist)} Z"
            )
            back_hem_d = f"M{_fmt(p_back_x + fd*6)},{_fmt(p_hem_y - 10)} Q{_fmt(ax_p)},{_fmt(p_hem_y + 8)} {_fmt(p_front_x - fd*6)},{_fmt(p_hem_y - 10)}"
            back_drape_parts.append(
                f'<path d="{back_col_d}" transform="translate(4 7)" fill="{INK_DEEP}" opacity="0.16" stroke="none"/>'
                f'<path d="{back_col_d}" fill="{shade_col}" stroke="{INK}" stroke-width="7.5" stroke-linejoin="round"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{zari_col}" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.78"/>'
            )

            # 1b. Trailing warrior-tuck kachcha rear pleat-tail with korvai zari border
            ktail_len = (165.0 + 95.0 * cloth_lag) * horiz_scale
            ktail_root_x = hip_back_x - fd * 6.0
            ktail_root_y = hy0_ + 8.0
            ktail_tip_x = ktail_root_x - fd * ktail_len + wave_dx * 0.45
            ktail_tip_y = ktail_root_y + 42.0 - 52.0 * whip + wave_dy * 0.65
            ktail_c1x = ktail_root_x - fd * ktail_len * 0.45
            ktail_c1y = ktail_root_y - 18.0 + wave_dy * 0.35
            ktail_c2x = ktail_root_x - fd * ktail_len * 0.52
            ktail_c2y = ktail_root_y + 108.0 + wave_dy * 0.50
            ktail_d = (
                f"M{_fmt(ktail_root_x)},{_fmt(ktail_root_y - 14)} "
                f"Q{_fmt(ktail_c1x)},{_fmt(ktail_c1y)} {_fmt(ktail_tip_x)},{_fmt(ktail_tip_y)} "
                f"Q{_fmt(ktail_tip_x - fd*18)},{_fmt(ktail_tip_y + 46)} {_fmt(ktail_tip_x + fd*14)},{_fmt(ktail_tip_y + 92)} "
                f"Q{_fmt(ktail_c2x)},{_fmt(ktail_c2y)} {_fmt(ktail_root_x)},{_fmt(ktail_root_y + 56)} Z"
            )
            ktail_zari_d = (
                f"M{_fmt(ktail_tip_x + fd*12)},{_fmt(ktail_tip_y + 4)} "
                f"Q{_fmt(ktail_tip_x - fd*4)},{_fmt(ktail_tip_y + 46)} {_fmt(ktail_tip_x + fd*24)},{_fmt(ktail_tip_y + 88)}"
            )
            back_drape_parts.append(
                f'<path d="{ktail_d}" fill="{base_col}" stroke="{INK}" stroke-width="7.2" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(ktail_root_x)},{_fmt(ktail_root_y + 18)} Q{_fmt((ktail_c1x+ktail_c2x)*0.5)},{_fmt((ktail_c1y+ktail_c2y)*0.5)} {_fmt(ktail_tip_x + fd*6)},{_fmt(ktail_tip_y + 44)}" '
                f'fill="none" stroke="{deep_col}" stroke-width="4.6" opacity="0.62" stroke-linecap="round"/>'
                f'<path d="{ktail_zari_d}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
                f'<path d="{ktail_zari_d}" fill="none" stroke="{zari_col}" stroke-width="10.5" stroke-linecap="round"/>'
                f'<path d="{ktail_zari_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.86"/>'
            )

            # 2. Front kicking-thigh fitted silk wrap + diagonal korvai golden zari cuff + center-tuck pleated fan
            cuff_x = _lerp(kx_k, ax_k, 0.16)
            cuff_y = _lerp(ky_k, ay_k, 0.16)
            cuff_top_x, cuff_top_y = cuff_x + ks_nx * 44.0, cuff_y + ks_ny * 44.0
            cuff_bot_x, cuff_bot_y = cuff_x - ks_nx * 44.0, cuff_y - ks_ny * 44.0

            # Center-tuck pleated fan between the thighs (kachcha warrior pleats)
            # Tightens on anticipation coil (0.00-0.25), flares on extension (0.25-0.60), drops on settle (0.60-1.00)
            mid_fan_x = _lerp(kx_p, kx_k, 0.46 + 0.08 * whip) + wave_dx * 0.58
            mid_fan_y = max(ky_p + 86.0, _lerp(ky_p, ky_k, 0.44) + 118.0 + 18.0 * whip) + wave_dy * 0.55
            mid_fan_y = min(1765.0, mid_fan_y)

            c_billow_x = _lerp(cuff_bot_x, mid_fan_x, 0.52) + fd * (16.0 * whip - 10.0 * antic_dip)
            c_billow_y = min(1780.0, _lerp(cuff_bot_y, mid_fan_y, 0.54) + 30.0 + 14.0 * cushion)
            b_curve_x = _lerp(mid_fan_x, hip_back_x, 0.50) - fd * (26.0 + 14.0 * cloth_lag)
            b_curve_y = min(1775.0, _lerp(mid_fan_y, hy0_ + 82.0, 0.50) + 12.0 * damped)

            wrap_d = (
                f"M{_fmt(wx_back)},{_fmt(y_waist)} L{_fmt(wx_front)},{_fmt(y_waist)} "
                f"Q{_fmt(_lerp(wx_front, cuff_top_x, 0.52) + kt_nx*24)},{_fmt(_lerp(y_waist, cuff_top_y, 0.52) + kt_ny*24)} "
                f"{_fmt(cuff_top_x)},{_fmt(cuff_top_y)} "
                f"Q{_fmt(cuff_x + fd*12)},{_fmt(cuff_y)} {_fmt(cuff_bot_x)},{_fmt(cuff_bot_y)} "
                f"Q{_fmt(c_billow_x)},{_fmt(c_billow_y)} {_fmt(mid_fan_x)},{_fmt(mid_fan_y)} "
                f"Q{_fmt(b_curve_x)},{_fmt(b_curve_y)} {_fmt(hip_back_x - fd*8)},{_fmt(hy0_ + 46)} "
                f"Q{_fmt(hip_back_x - fd*10)},{_fmt(1285.0)} {_fmt(wx_back)},{_fmt(y_waist)} Z"
            )
            # Crisp zari diagonal thigh cuff + sculpted center fan hem
            cuff_zari_d = (
                f"M{_fmt(cuff_top_x)},{_fmt(cuff_top_y)} "
                f"Q{_fmt(cuff_x + fd*12)},{_fmt(cuff_y)} {_fmt(cuff_bot_x)},{_fmt(cuff_bot_y)}"
            )
            fan_zari_d = (
                f"M{_fmt(cuff_bot_x)},{_fmt(cuff_bot_y)} "
                f"Q{_fmt(c_billow_x)},{_fmt(c_billow_y - 4.0)} {_fmt(mid_fan_x)},{_fmt(mid_fan_y)} "
                f"Q{_fmt(b_curve_x + fd*4.0)},{_fmt(b_curve_y)} {_fmt(hip_back_x - fd*6)},{_fmt(hy0_ + 44)}"
            )

            # 6 radiating hip-pivot tension pleats clipped cleanly inside wrap_d
            pleats_svg: List[str] = []
            for pi in range(6):
                u_p = (pi + 0.65) / 6.3
                px0 = _lerp(wx_back + fd * 12, wx_front - fd * 12, u_p)
                if pi < 3:
                    t_seg = pi / 2.5
                    px1 = _lerp(hip_back_x + fd * 10, mid_fan_x, t_seg)
                    py1 = _lerp(hy0_ + 52.0, mid_fan_y - 10.0, t_seg)
                else:
                    t_seg = (pi - 2.5) / 3.5
                    px1 = _lerp(mid_fan_x, cuff_x, t_seg)
                    py1 = _lerp(mid_fan_y - 10.0, cuff_bot_y - 4.0, t_seg)
                pmx = _lerp(px0, px1, 0.48) + fd * (10.0 * hip_piv if pi >= 3 else -9.0)
                pmy = _lerp(y_waist + 26, py1, 0.52) + 8.0 * damped
                pleats_svg.append(
                    f'<path d="M{_fmt(px0 - fd*4)},{_fmt(y_waist + 24)} Q{_fmt(pmx - fd*6)},{_fmt(pmy)} {_fmt(px1 - fd*7)},{_fmt(py1)} '
                    f'L{_fmt(px1 + fd*3)},{_fmt(py1)} Q{_fmt(pmx + fd*3)},{_fmt(pmy)} {_fmt(px0 + fd*2)},{_fmt(y_waist + 24)} Z" '
                    f'fill="{shade_col}" opacity="0.30" stroke="none"/>'
                    f'<path d="M{_fmt(px0)},{_fmt(y_waist + 24)} Q{_fmt(pmx)},{_fmt(pmy)} {_fmt(px1)},{_fmt(py1)}" '
                    f'fill="none" stroke="{deep_col}" stroke-width="5.2" opacity="0.64" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(px0 + fd*5.5)},{_fmt(y_waist + 24)} Q{_fmt(pmx + fd*5.5)},{_fmt(pmy)} {_fmt(px1 + fd*5.5)},{_fmt(py1)}" '
                    f'fill="none" stroke="{light_col}" stroke-width="4.2" opacity="0.70" stroke-linecap="round"/>'
                )

            cuff_ticks: List[str] = []
            for ti in range(1, 6):
                tb = ti / 6.0
                tx = (1 - tb) ** 2 * cuff_top_x + 2 * (1 - tb) * tb * (cuff_x + fd * 12) + tb ** 2 * cuff_bot_x
                ty = (1 - tb) ** 2 * cuff_top_y + 2 * (1 - tb) * tb * cuff_y + tb ** 2 * cuff_bot_y
                cuff_ticks.append(
                    f'<polygon points="{_fmt(tx)},{_fmt(ty-5.2)} {_fmt(tx+4.2)},{_fmt(ty)} {_fmt(tx)},{_fmt(ty+5.2)} {_fmt(tx-4.2)},{_fmt(ty)}" '
                    f'fill="{BUTTER_CREAM}" stroke="{AMBER_DEEP}" stroke-width="1.4" opacity="0.92"/>'
                )

            front_drape_parts.append(
                f'<path d="{wrap_d}" fill="{base_col}" stroke="{INK}" stroke-width="7.8" stroke-linejoin="round"/>'
                + f'<clipPath id="{u}_veera_cl"><path d="{wrap_d}"/></clipPath>'
                + f'<g clip-path="url(#{u}_veera_cl)">'
                + "".join(pleats_svg)
                + "</g>"
                + f'<path d="{fan_zari_d}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
                + f'<path d="{fan_zari_d}" fill="none" stroke="{zari_col}" stroke-width="10.5" stroke-linecap="round"/>'
                + f'<path d="{fan_zari_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="2.8" stroke-linecap="round" opacity="0.82"/>'
                + f'<path d="{cuff_zari_d}" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
                + f'<path d="{cuff_zari_d}" fill="none" stroke="{zari_col}" stroke-width="12" stroke-linecap="round"/>'
                + f'<path d="{cuff_zari_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="3.2" stroke-linecap="round" opacity="0.86"/>'
                + "".join(cuff_ticks)
            )

        else:
            # --- NIVI: Graceful Flowing Layered Silk Pleat Fan & Sweeping Zari Hem ---
            # 1. Back modest standing-leg saree column (drapes softly down behind the kicking leg)
            p_hem_y = min(1828.0, ay_p - 16.0)
            p_back_x = ax_p - fd * 76.0 + wave_dx * 0.55
            p_front_x = ax_p + fd * 58.0
            back_col_d = (
                f"M{_fmt(wx_back)},{_fmt(y_waist)} L{_fmt(wx_front)},{_fmt(y_waist)} "
                f"C{_fmt(hip_front_x + fd*18)},{_fmt(1430.0)} {_fmt(p_front_x + fd*12)},{_fmt(p_hem_y - 180)} {_fmt(p_front_x)},{_fmt(p_hem_y)} "
                f"Q{_fmt(ax_p - fd*8)},{_fmt(p_hem_y + 24)} {_fmt(p_back_x)},{_fmt(p_hem_y - 4)} "
                f"C{_fmt(p_back_x - fd*10)},{_fmt(p_hem_y - 190)} {_fmt(hip_back_x - fd*26)},{_fmt(1420.0)} {_fmt(wx_back)},{_fmt(y_waist)} Z"
            )
            back_hem_d = f"M{_fmt(p_back_x + fd*6)},{_fmt(p_hem_y - 14)} Q{_fmt(ax_p - fd*8)},{_fmt(p_hem_y + 12)} {_fmt(p_front_x - fd*6)},{_fmt(p_hem_y - 12)}"
            back_drape_parts.append(
                f'<path d="{back_col_d}" transform="translate(5 8)" fill="{INK_DEEP}" opacity="0.17" stroke="none"/>'
                f'<path d="{back_col_d}" fill="{shade_col}" stroke="{INK}" stroke-width="7.5" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(wx_back + fd*24)},{_fmt(y_waist + 30)} Q{_fmt(_lerp(wx_back, p_back_x, 0.55) + fd*22)},{_fmt(_lerp(y_waist, p_hem_y, 0.52))} {_fmt(p_back_x + fd*36)},{_fmt(p_hem_y - 18)}" fill="none" stroke="{deep_col}" stroke-width="5.2" opacity="0.58"/>'
                f'<path d="M{_fmt(wx_back + fd*58)},{_fmt(y_waist + 30)} Q{_fmt(_lerp(wx_back, ax_p, 0.52))},{_fmt(_lerp(y_waist, p_hem_y, 0.52))} {_fmt(ax_p - fd*4)},{_fmt(p_hem_y - 16)}" fill="none" stroke="{deep_col}" stroke-width="5.0" opacity="0.54"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{INK}" stroke-width="19" stroke-linecap="round"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{zari_col}" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="{back_hem_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="2.8" stroke-linecap="round" opacity="0.78"/>'
            )

            # 2. Front dynamic fanning silk pleats bridging cleanly from waist -> kicking thigh/upper-shin -> standing ankle
            # Drape extends dynamically along the kicking thigh/upper-calf so the hip/thigh are
            # modestly, naturally draped while the striking lower shin & payal foot extend cleanly out!
            shin_cov = 0.14 + 0.09 * whip if mv != "low_sweep_kick" else 0.26
            cuff_x = _lerp(kx_k, ax_k, shin_cov)
            cuff_y = _lerp(ky_k, ay_k, shin_cov)
            # Upper silk edge rides smoothly over the kicking thigh/knee leaving lower shin & payal crisp
            cuff_top_x = cuff_x + ks_nx * 42.0
            cuff_top_y = cuff_y + ks_ny * 42.0
            cuff_bot_x = cuff_x - ks_nx * 34.0
            cuff_bot_y = cuff_y - ks_ny * 34.0

            # Sculpted S-curved cubic Bezier silk billow hem between kicking knee/calf & trailing standing hem
            # Breaks rigid triangular cone into fluid S-curve silk inertia with korvai zari sweep
            fan_anchor_x = p_back_x - fd * (18.0 + 28.0 * cloth_lag)
            fan_anchor_y = min(1822.0, p_hem_y - 12.0 - 16.0 * whip)
            billow_out = fd * (36.0 + 48.0 * whip - 18.0 * antic_dip) + wave_dx * 0.45
            fc1_x = _lerp(cuff_bot_x, fan_anchor_x, 0.30) + billow_out * 0.78
            fc1_y = min(1820.0, _lerp(cuff_bot_y, fan_anchor_y, 0.24) + (68.0 + 32.0 * ch_knee) + wave_dy * 0.55)
            fc2_x = _lerp(cuff_bot_x, fan_anchor_x, 0.72) - fd * (42.0 + 30.0 * cloth_lag)
            fc2_y = min(1826.0, _lerp(cuff_bot_y, fan_anchor_y, 0.78) + (18.0 + 22.0 * cushion) + wave_dy * 0.75)

            top_ctrl_x = _lerp(wx_front, cuff_top_x, 0.50) + kt_nx * 26.0
            top_ctrl_y = _lerp(y_waist + 10, cuff_top_y, 0.50) + kt_ny * 26.0

            fan_body_d = (
                f"M{_fmt(wx_back)},{_fmt(y_waist)} L{_fmt(wx_front)},{_fmt(y_waist)} "
                f"Q{_fmt(top_ctrl_x)},{_fmt(top_ctrl_y)} {_fmt(cuff_top_x)},{_fmt(cuff_top_y)} "
                f"Q{_fmt(cuff_x + fd*12)},{_fmt(cuff_y + 4)} {_fmt(cuff_bot_x)},{_fmt(cuff_bot_y)} "
                f"C{_fmt(fc1_x)},{_fmt(fc1_y)} {_fmt(fc2_x)},{_fmt(fc2_y)} {_fmt(fan_anchor_x)},{_fmt(fan_anchor_y)} "
                f"C{_fmt(fan_anchor_x - fd*20)},{_fmt(_lerp(y_waist, fan_anchor_y, 0.68))} "
                f"{_fmt(hip_back_x - fd*18)},{_fmt(1400.0)} {_fmt(wx_back)},{_fmt(y_waist)} Z"
            )
            fan_hem_d = (
                f"M{_fmt(cuff_top_x)},{_fmt(cuff_top_y)} "
                f"Q{_fmt(cuff_x + fd*12)},{_fmt(cuff_y + 4)} {_fmt(cuff_bot_x)},{_fmt(cuff_bot_y)} "
                f"C{_fmt(fc1_x)},{_fmt(fc1_y)} {_fmt(fc2_x)},{_fmt(fc2_y)} {_fmt(fan_anchor_x)},{_fmt(fan_anchor_y)}"
            )
            # Subtle inner woven zari stripe parallel to the main sweeping hem
            in_c1x, in_c1y = _lerp(540.0, fc1_x, 0.90), _lerp(y_waist + 40, fc1_y, 0.90)
            in_c2x, in_c2y = _lerp(540.0, fc2_x, 0.90), _lerp(y_waist + 40, fc2_y, 0.90)
            in_ex, in_ey = _lerp(540.0, fan_anchor_x, 0.92), _lerp(y_waist + 40, fan_anchor_y, 0.92)
            in_sx, in_sy = _lerp(540.0, cuff_bot_x, 0.90), _lerp(y_waist + 40, cuff_bot_y, 0.90)
            inner_zari_d = f"M{_fmt(in_sx)},{_fmt(in_sy)} C{_fmt(in_c1x)},{_fmt(in_c1y)} {_fmt(in_c2x)},{_fmt(in_c2y)} {_fmt(in_ex)},{_fmt(in_ey)}"

            def _cubic_pt(t_b: float) -> Tuple[float, float]:
                mt = 1.0 - t_b
                bx = (mt**3) * cuff_bot_x + 3 * (mt**2) * t_b * fc1_x + 3 * mt * (t_b**2) * fc2_x + (t_b**3) * fan_anchor_x
                by = (mt**3) * cuff_bot_y + 3 * (mt**2) * t_b * fc1_y + 3 * mt * (t_b**2) * fc2_y + (t_b**3) * fan_anchor_y
                return bx, by

            # 7 radiating layered silk accordion pleats fanning cleanly along the cubic billow hem
            pleat_parts: List[str] = []
            for pi in range(7):
                u_p = (pi + 0.65) / 7.3
                t_b = 1.0 - u_p  # 0 near cuff_bot, 1 near fan_anchor
                hx_end, hy_end = _cubic_pt(t_b)
                px0 = _lerp(wx_back + fd * 10, wx_front - fd * 10, u_p)
                py0 = y_waist + 20.0
                px1 = _lerp(px0, hx_end, 0.94)
                py1 = _lerp(py0, hy_end, 0.94)
                cx_m = _lerp(px0, px1, 0.46) + fd * ((12.0 + 8.0 * hip_piv) if pi >= 3 else -11.0)
                cy_m = _lerp(py0, py1, 0.50) + 16.0 * (1.0 - u_p) + 8.0 * damped
                pleat_parts.append(
                    f'<path d="M{_fmt(px0 - fd*5)},{_fmt(py0)} Q{_fmt(cx_m - fd*8)},{_fmt(cy_m)} {_fmt(px1 - fd*11)},{_fmt(py1)} '
                    f'L{_fmt(px1 + fd*4)},{_fmt(py1)} Q{_fmt(cx_m + fd*4)},{_fmt(cy_m)} {_fmt(px0 + fd*3)},{_fmt(py0)} Z" '
                    f'fill="{shade_col}" opacity="0.38" stroke="none"/>'
                    f'<path d="M{_fmt(px0)},{_fmt(py0)} Q{_fmt(cx_m)},{_fmt(cy_m)} {_fmt(px1)},{_fmt(py1)}" '
                    f'fill="none" stroke="{deep_col}" stroke-width="5.2" opacity="0.66" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(px0 + fd*6)},{_fmt(py0)} Q{_fmt(cx_m + fd*6)},{_fmt(cy_m)} {_fmt(px1 + fd*6)},{_fmt(py1)}" '
                    f'fill="none" stroke="{light_col}" stroke-width="4.4" opacity="0.72" stroke-linecap="round"/>'
                )

            # Repeating golden zari diamond buti motifs along the sweeping S-curved hem
            zari_ticks: List[str] = []
            for ti in range(1, 9):
                tx, ty = _cubic_pt(ti / 9.0)
                zari_ticks.append(
                    f'<polygon points="{_fmt(tx)},{_fmt(ty-5.8)} {_fmt(tx+4.8)},{_fmt(ty)} {_fmt(tx)},{_fmt(ty+5.8)} {_fmt(tx-4.8)},{_fmt(ty)}" '
                    f'fill="{BUTTER_CREAM}" stroke="{AMBER_DEEP}" stroke-width="1.5" opacity="0.92"/>'
                )

            front_drape_parts.append(
                f'<path d="{fan_body_d}" fill="{base_col}" stroke="{INK}" stroke-width="7.8" stroke-linejoin="round"/>'
                + f'<clipPath id="{u}_saree_fan_cl"><path d="{fan_body_d}"/></clipPath>'
                + f'<g clip-path="url(#{u}_saree_fan_cl)">'
                + f'<path d="M{_fmt(wx_back - fd*10)},{_fmt(y_waist)} H{_fmt(wx_front + fd*10)} V{_fmt(y_waist + 68)} Q{_fmt(540.0)},{_fmt(y_waist + 96)} {_fmt(wx_back - fd*10)},{_fmt(y_waist + 68)} Z" fill="{shade_col}" opacity="0.34" stroke="none"/>'
                + "".join(pleat_parts)
                + f'<path d="{inner_zari_d}" fill="none" stroke="{zari_col}" stroke-width="4.8" stroke-dasharray="14 9" stroke-linecap="round" opacity="0.72"/>'
                + "</g>"
                + f'<path d="{fan_hem_d}" fill="none" stroke="{INK}" stroke-width="21" stroke-linecap="round" stroke-linejoin="round"/>'
                + f'<path d="{fan_hem_d}" fill="none" stroke="{zari_col}" stroke-width="12.5" stroke-linecap="round" stroke-linejoin="round"/>'
                + f'<path d="{fan_hem_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="3.2" stroke-linecap="round" opacity="0.86"/>'
                + "".join(zari_ticks)
            )

        # Ornate golden kamarbandh waistband (for full saree figures)
        if not is_kali_minimal:
            front_drape_parts.append(
                f'<path d="M{_fmt(wx_back - fd*8)},{_fmt(y_waist + 6)} H{_fmt(wx_front + fd*8)}" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
                f'<path d="M{_fmt(wx_back - fd*8)},{_fmt(y_waist + 6)} H{_fmt(wx_front + fd*8)}" stroke="{zari_col}" stroke-width="15" stroke-linecap="round"/>'
                f'<path d="M{_fmt(wx_back - fd*2)},{_fmt(y_waist + 1)} H{_fmt(wx_front + fd*2)}" stroke="{BUTTER_CREAM}" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
                f'<ellipse cx="{_fmt(wx_front - fd*14)}" cy="{_fmt(y_waist + 6)}" rx="8.5" ry="11.5" fill="{VERMILION}" stroke="{INK}" stroke-width="4"/>'
            )

        # Crisp payal / ghungroo bells + impact-peak golden sparkle glints on the kicking ankle!
        front_drape_parts.append(
            _payal_glints_svg(ax_k, ay_k, p, scale=1.0, uid=f"{u}_sk", is_front=False)
        )

        # Assemble 3-layer Z-sandwich:
        #   layers["legs"]   -> standing leg ONLY
        #   layers["lower2"] -> back standing saree column -> kicking leg -> front silk pleat fan + zari hem + kamarbandh + payal glints
        layers["legs"] = stand_leg_chunks
        layers["lower2"] = back_drape_parts + kick_leg_chunks + front_drape_parts


def _saree_pallu_trail_svg(
    canon_name: str,
    char_obj: Any,
    hip_x: float,
    hip_y: float,
    pose_dict: Dict[str, Any],
    scale: float,
    facing: int,
    uid: str,
    view: str = "side",
    canvas_w: Optional[float] = None,
    canvas_h: Optional[float] = None,
) -> str:
    """Render a counter-motion flowing silk pallu (shoulder drape with golden zari borders,
    12 Hz on-twos cloth boil, zero border clipping, and trailing jhalar tassels) streaming
    behind the torso with phase lag opposite kick momentum."""
    base_col, zari_col, shade_col, light_col = _extract_saree_palette(canon_name, char_obj)
    deep_col = _mix_warm_hex(base_col, 0.56)
    drape = pose_dict.get("drape_flow") or {}
    lag_env = _sanitize_float(drape.get("lag_env", 0.65), 0.65)
    wave_ph = _sanitize_float(drape.get("wave_phase", 1.2), 1.2)
    flutter = _sanitize_float(drape.get("flutter", 0.0), 0.0) * scale
    boil_sin = _sanitize_float(drape.get("boil_sin", math.sin(wave_ph)), 0.0)
    boil_cos = _sanitize_float(drape.get("boil_cos", math.cos(wave_ph + 0.72)), 0.0)
    fd = 1 if facing >= 0 else -1
    vw = _norm_view(view)

    # Shoulder anchor connects seamlessly onto the blouse/shoulder line (~255 figure units above hip)
    sx = hip_x - fd * (18.0 if vw != "front" else 52.0) * scale
    sy = hip_y - (255.0 if vw != "front" else 270.0) * scale

    # Counter-motion length streams opposite kick momentum (-fd) with natural parabolic gravity droop + whip curl
    pallu_len = (420.0 + 175.0 * lag_env) * scale * (0.76 if vw == "front" else 1.0)
    if canvas_w is not None and canvas_w > 64.0:
        margin_x = max(18.0, 28.0 * scale)
        avail_x = (sx - margin_x) if fd > 0 else ((canvas_w - margin_x) - sx)
        pallu_len = min(pallu_len, max(48.0 * scale, avail_x - 38.0 * scale))

    # Realistic silk inertia: gravity droops smoothly down-back, while kick whip lifts a graceful S-curl at the tail
    droop_y = (118.0 - 46.0 * lag_env) * scale
    s_w1 = (0.54 * math.sin(wave_ph) + 0.46 * boil_sin) * (42.0 + 34.0 * lag_env) * scale
    s_w2 = (0.52 * math.cos(wave_ph + 0.95) + 0.48 * boil_cos) * (48.0 + 36.0 * lag_env) * scale

    c1x = sx - fd * pallu_len * 0.32
    c1y = sy + droop_y * 0.78 + 38.0 * scale + s_w1 * 0.72
    c2x = sx - fd * pallu_len * 0.70
    c2y = sy + droop_y * 0.34 - 52.0 * lag_env * scale - s_w2 * 0.70
    ex = sx - fd * pallu_len
    ey = sy + droop_y * 0.86 - 24.0 * lag_env * scale - flutter * 0.85 + boil_sin * 14.0 * scale

    if canvas_h is not None and canvas_h > 64.0:
        margin_y = max(22.0, 32.0 * scale)
        c1y = max(margin_y, min(canvas_h - margin_y, c1y))
        c2y = max(margin_y, min(canvas_h - margin_y, c2y))
        ey = max(margin_y, min(canvas_h - margin_y, ey))

    w0 = 44.0 * scale
    w_mid = (74.0 + 5.0 * boil_cos) * scale
    w_end = (60.0 + 4.5 * boil_sin) * scale

    # Flowing wide silk pallu cloth banner
    body_d = (
        f"M{_fmt(sx)},{_fmt(sy - w0*0.42)} "
        f"C{_fmt(c1x)},{_fmt(c1y - w_mid*0.58)} {_fmt(c2x)},{_fmt(c2y - w_mid*0.52)} {_fmt(ex)},{_fmt(ey - w_end*0.48)} "
        f"L{_fmt(ex - fd*16*scale)},{_fmt(ey + w_end*0.56)} "
        f"C{_fmt(c2x)},{_fmt(c2y + w_mid*0.60)} {_fmt(c1x)},{_fmt(c1y + w_mid*0.66)} {_fmt(sx + fd*10*scale)},{_fmt(sy + w0*0.68)} Z"
    )
    # Upper and lower golden zari border ribbons along the pallu edges
    zari_top = (
        f"M{_fmt(sx - fd*4*scale)},{_fmt(sy - w0*0.30)} "
        f"C{_fmt(c1x)},{_fmt(c1y - w_mid*0.44)} {_fmt(c2x)},{_fmt(c2y - w_mid*0.38)} {_fmt(ex - fd*2*scale)},{_fmt(ey - w_end*0.34)}"
    )
    zari_bot = (
        f"M{_fmt(sx + fd*4*scale)},{_fmt(sy + w0*0.52)} "
        f"C{_fmt(c1x)},{_fmt(c1y + w_mid*0.46)} {_fmt(c2x)},{_fmt(c2y + w_mid*0.42)} {_fmt(ex - fd*12*scale)},{_fmt(ey + w_end*0.40)}"
    )
    # Inner woven silk fold creases
    fold1 = (
        f"M{_fmt(sx)},{_fmt(sy + w0*0.05)} "
        f"C{_fmt(c1x)},{_fmt(c1y + w_mid*0.02)} {_fmt(c2x)},{_fmt(c2y - w_mid*0.04)} {_fmt(ex - fd*8*scale)},{_fmt(ey + w_end*0.02)}"
    )
    fold2 = (
        f"M{_fmt(sx + fd*2*scale)},{_fmt(sy + w0*0.24)} "
        f"C{_fmt(c1x)},{_fmt(c1y + w_mid*0.22)} {_fmt(c2x)},{_fmt(c2y + w_mid*0.18)} {_fmt(ex - fd*10*scale)},{_fmt(ey + w_end*0.20)}"
    )

    # Broad ornate golden zari end-piece & trailing silk tassels (jhalar)
    band1_x0, band1_y0 = _lerp(c2x, ex, 0.72), _lerp(c2y - w_mid*0.44, ey - w_end*0.40, 0.72)
    band1_x1, band1_y1 = _lerp(c2x, ex - fd*14*scale, 0.72), _lerp(c2y + w_mid*0.48, ey + w_end*0.46, 0.72)
    band2_x0, band2_y0 = _lerp(c2x, ex, 0.88), _lerp(c2y - w_mid*0.44, ey - w_end*0.42, 0.88)
    band2_x1, band2_y1 = _lerp(c2x, ex - fd*15*scale, 0.88), _lerp(c2y + w_mid*0.48, ey + w_end*0.48, 0.88)

    tassels: List[str] = []
    for ti in range(4):
        tu = (ti + 0.5) / 4.0
        tx0 = _lerp(ex, ex - fd * 16.0 * scale, tu)
        ty0 = _lerp(ey - w_end * 0.42, ey + w_end * 0.48, tu)
        tx1 = tx0 - fd * (22.0 + 9.0 * lag_env) * scale
        ty1 = ty0 + (7.5 * (boil_sin if ti % 2 == 0 else boil_cos)) * scale
        if canvas_w is not None and canvas_w > 64.0:
            tx1 = max(12.0, min(canvas_w - 12.0, tx1))
        if canvas_h is not None and canvas_h > 64.0:
            ty1 = max(12.0, min(canvas_h - 12.0, ty1))
        tassels.append(
            f'<path d="M{_fmt(tx0)},{_fmt(ty0)} Q{_fmt((tx0+tx1)*0.5)},{_fmt((ty0+ty1)*0.5 - 4*scale)} {_fmt(tx1)},{_fmt(ty1)}" '
            f'fill="none" stroke="{zari_col}" stroke-width="{_fmt(3.2*scale)}" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(tx1)}" cy="{_fmt(ty1)}" r="{_fmt(3.0*scale)}" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="{_fmt(1.0*scale)}"/>'
        )

    return (
        f'<g id="{uid}_pallu" opacity="0.95">'
        f'<path d="{body_d}" transform="translate({_fmt(2*scale)},{_fmt(5*scale)})" fill="{INK_DEEP}" opacity="0.16" stroke="none"/>'
        f'<path d="{body_d}" fill="{base_col}" stroke="{INK}" stroke-width="{_fmt(4.2*scale)}" stroke-linejoin="round"/>'
        f'<path d="{fold1}" fill="none" stroke="{deep_col}" stroke-width="{_fmt(3.4*scale)}" opacity="0.54" stroke-linecap="round"/>'
        f'<path d="{fold2}" fill="none" stroke="{light_col}" stroke-width="{_fmt(3.2*scale)}" opacity="0.62" stroke-linecap="round"/>'
        f'<path d="{zari_top}" fill="none" stroke="{zari_col}" stroke-width="{_fmt(6.5*scale)}" stroke-linecap="round"/>'
        f'<path d="{zari_top}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="{_fmt(1.8*scale)}" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="{zari_bot}" fill="none" stroke="{zari_col}" stroke-width="{_fmt(7.2*scale)}" stroke-linecap="round"/>'
        f'<path d="{zari_bot}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="{_fmt(2.0*scale)}" stroke-linecap="round" opacity="0.82"/>'
        f'<line x1="{_fmt(band1_x0)}" y1="{_fmt(band1_y0)}" x2="{_fmt(band1_x1)}" y2="{_fmt(band1_y1)}" stroke="{zari_col}" stroke-width="{_fmt(6.0*scale)}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(band2_x0)}" y1="{_fmt(band2_y0)}" x2="{_fmt(band2_x1)}" y2="{_fmt(band2_y1)}" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(4.4*scale)}" stroke-linecap="round"/>'
        + "".join(tassels)
        + '</g>'
    )


def _stabilize_kick_lower_drape(char_obj: Any) -> None:
    """Keep dhoti/sari lower garment compact & pleated during high kicks so it never stretches
    into an exaggerated wedge while the extended leg projects cleanly out from the garment."""
    for fig in _iter_figures(char_obj):
        legs = getattr(fig, "legs", None)
        layers = getattr(fig, "layers", None)
        lower_fn = getattr(fig, "_lower_side", None)
        if not (isinstance(legs, dict) and isinstance(layers, dict) and callable(lower_fn)):
            continue
        if getattr(fig, "view", "front") != "side":
            continue
        if getattr(fig, "lower", "none") not in ("dhoti", "sari", "skirt", "tiger"):
            continue
        orig_legs = {k: (dict(v) if isinstance(v, dict) else v) for k, v in legs.items()}
        clamped_legs = {}
        needs_clamp = False
        for k, v in orig_legs.items():
            if isinstance(v, dict) and "thigh" in v:
                th = float(v["thigh"])
                if abs(th) > 30.0:
                    needs_clamp = True
                nv = dict(v)
                nv["thigh"] = max(-26.0, min(30.0, th))
                clamped_legs[k] = nv
            else:
                clamped_legs[k] = v
        if not needs_clamp:
            continue
        try:
            fig.legs = clamped_legs
            layers["lower2"] = []
            lower_fn()
        finally:
            fig.legs = orig_legs
        # For long sari/skirt in side view, ensure raised near kicking leg renders cleanly over skirt hem
        if getattr(fig, "lower", "none") in ("sari", "skirt") and "legs" in layers and "lower2" in layers:
            k_th_max = max((float(v.get("thigh", 0.0)) for v in orig_legs.values() if isinstance(v, dict)), default=0.0)
            if k_th_max > 50.0 and len(layers["legs"]) >= 4:
                split_i = len(layers["legs"]) // 2
                layers["lower2"].extend(layers["legs"][split_i:])
                layers["legs"] = layers["legs"][:split_i]


def _articulate_tq_kick_legs(char_obj: Any, pose_dict: Dict[str, Any]) -> None:
    """Articulate 2.5D angled 3/4 kicking & plant legs directly on Figure.layers['legs'].

    `crayon_human.Figure._legs_tq()` renders static standing legs; this helper replaces
    the `'legs'` layer with depth-sorted 2.5D angled hip-twisted legs matching `pose_dict`
    so both attacker and defender exhibit dynamic 3/4 kicks with zero phantom extra legs.
    """
    try:
        import crayon_human as _ch
    except Exception:
        return

    legs_spec = pose_dict.get("legs")
    if not isinstance(legs_spec, dict):
        return

    for fig in _iter_figures(char_obj):
        if getattr(fig, "view", None) != "three_quarter":
            continue
        layers = getattr(fig, "layers", None)
        if not isinstance(layers, dict) or "legs" not in layers:
            continue
        if getattr(fig, "kneel", False) or getattr(fig, "pose", "stand") == "seat":
            continue

        sk = getattr(fig, "sk", None) or _extract_skin_palette(fig)
        u = getattr(fig, "uid", "tq")
        fd = int(getattr(fig, "facing", 1))
        bm_fn = getattr(fig, "_body_metrics_side", None)
        bm = bm_fn() if callable(bm_fn) else {"f": False, "is_kid": False, "b_eff": 1.0}
        f = bool(bm.get("f", False))
        is_kid = bool(bm.get("is_kid", False))
        b_eff = float(bm.get("b_eff", 1.0))

        far_sd, near_sd = fd, -fd
        far_chunks: List[str] = []
        near_chunks: List[str] = []
        tl_, sl_ = (242.0, 208.0) if is_kid else (290.0, 250.0)
        hy0_ = 1396.0 if is_kid else 1310.0

        horiz_scale = 0.86
        twist_shift = _sanitize_float(pose_dict.get("hip_twist_deg", 0.0)) * 0.45

        for sd in (far_sd, near_sd):
            is_far = (sd == far_sd)
            bucket = far_chunks if is_far else near_chunks
            side_key = "L" if sd == -1 else "R"
            sp = legs_spec.get(side_key) or {}
            th = math.radians(_sanitize_float(sp.get("thigh", -10.0 if is_far else 28.0)))
            sh = math.radians(_sanitize_float(sp.get("shin", -10.0 if is_far else 12.0)))
            lift = max(0.0, min(1.0, _sanitize_float(sp.get("lift", 0.0))))
            fa = fd * _sanitize_float(sp.get("foot", 0.0))

            sid_use = f"url(#{u}_skin_far)" if is_far else f"url(#{fig.sid})"
            hx = 540.0 + sd * (38.0 if is_far else 48.0) * (0.55 + 0.45 * b_eff) + (0.0 if is_far else twist_shift)
            kx = hx + fd * tl_ * math.sin(th) * horiz_scale
            ky = hy0_ + tl_ * math.cos(th) - lift * 66.0
            ax = kx + fd * sl_ * math.sin(sh) * horiz_scale
            ay = ky + sl_ * math.cos(sh) - lift * 42.0

            Sj = (hx, hy0_)
            cT = ((hx + kx) * 0.5 + fd * 3.0, (hy0_ + ky) * 0.5 + 2.5)
            K = (kx, ky)
            cS = ((kx + ax) * 0.5 - fd * 2.5, (ky + ay) * 0.5 + 3.5)
            A = (ax, ay)
            pts = _ch._sample_chain(Sj, cT, K, cS, A, 12)
            N = len(pts)
            w_mul = (1.02 if is_kid else (0.93 if f else 0.98)) * (0.38 + 0.62 * b_eff)
            leg_mult = getattr(fig, "_leg_mult", None)
            has_g = bool(getattr(fig, "g", 0))
            ws = [
                _ch._interp(_ch.LEG_W, i / (N - 1))
                * w_mul
                * (leg_mult(i / (N - 1)) if (has_g and callable(leg_mult)) else 1.0)
                for i in range(N)
            ]
            d, Lp, Rp = _ch.limb_poly(pts, ws)

            bucket.append(_ch.union([("p", d)], sid_use))

            lower_kind = getattr(fig, "lower", "none")
            if lower_kind in ("trousers", "pyjama"):
                k_idx = int(N * 0.92)
                wm = 1.18 if lower_kind == "trousers" else 1.38
                d2, L2, R2 = _ch.limb_poly(pts[:k_idx], [w * wm + 4 for w in ws[:k_idx]])
                lc_u = _ch._mix(fig.lc, 0.90) if is_far else fig.lc
                cd = _ch._mix(lc_u, 0.72)
                bucket.append(
                    _ch.union([("p", d2)], fig._pattern_fill(lc_u))
                    + f'<path d="{_ch._poly_d(pts[4:k_idx-1])}" fill="none" stroke="{cd}" stroke-width="4" opacity=".38"/>'
                    + f'<path d="M{L2[-1][0]:.0f} {L2[-1][1]:.0f} L{R2[-1][0]:.0f} {R2[-1][1]:.0f}" stroke="{cd}" stroke-width="10"/>'
                )
            else:
                back_e = Lp if sum(-fd * pt[0] for pt in Lp) > sum(-fd * pt[0] for pt in Rp) else Rp
                front_e = Rp if back_e is Lp else Lp

                def _ins(edge: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
                    return [(e[0] + (c[0] - e[0]) * 0.3, e[1] + (c[1] - e[1]) * 0.3) for e, c in zip(edge, pts)]

                bucket.append(
                    f'<path d="{_ch._poly_d(_ins(back_e)[2:-3])}" fill="none" stroke="{sk["shade"]}" '
                    f'stroke-width="10" opacity=".48" stroke-linecap="round"/>'
                    f'<path d="{_ch._poly_d(_ins(front_e)[2:-3])}" fill="none" stroke="{sk["light"]}" '
                    f'stroke-width="7" opacity="{0.44 if is_far else 0.64:.2f}" stroke-linecap="round"/>'
                    f'<ellipse cx="{kx:.0f}" cy="{ky:.0f}" rx="24" ry="18" '
                    f'fill="url(#{u}_warm)" opacity=".62" stroke="none"/>'
                )

            foot_fn = getattr(fig, "_foot_side", None)
            if callable(foot_fn):
                bucket.append(foot_fn(ax, ay + 20.0, fd, fa, lift, sid_use, sk, is_far=is_far))

            if "anklets" in (getattr(fig, "jewelry", None) or ()):
                bucket.append(
                    f'<path d="M{ax-26:.0f} {ay-18:.0f} L{ax+26:.0f} {ay-14:.0f}" stroke="{_ch.OUT}" stroke-width="18"/>'
                    f'<path d="M{ax-26:.0f} {ay-18:.0f} L{ax+26:.0f} {ay-14:.0f}" stroke="{_ch.GOLD}" stroke-width="9"/>'
                )

        # Save exact far (plant) and near (kick) leg buckets on figure for deterministic Z-ordering
        setattr(fig, "_lck_far_leg_chunks", list(far_chunks))
        setattr(fig, "_lck_near_leg_chunks", list(near_chunks))

        # Place plant leg behind garment and raised kicking leg in front of lower2 (sari/dhoti)
        # so high 3/4 kicks project cleanly out of the draped garment with ZERO detached feet.
        if "lower2" in layers and isinstance(layers["lower2"], list):
            kick_side_k = str(pose_dict.get("kicking_leg", "L"))
            k_sp = legs_spec.get(kick_side_k) or {}
            if _sanitize_float(k_sp.get("thigh", 0.0)) > 40.0 and near_chunks:
                layers["legs"] = list(far_chunks)
                layers["lower2"].extend(near_chunks)
            else:
                layers["legs"] = list(far_chunks) + list(near_chunks)
        else:
            layers["legs"] = list(far_chunks) + list(near_chunks)


def _front_foreshortened_kick_leg_svg(
    canon_name: str,
    char_obj: Any,
    move: str,
    phase: float,
    hip_x: float,
    hip_y: float,
    scale: float,
    facing: int,
    uid: str,
    is_saree: bool = False,
    saree_style: str = "nivi",
    saree_palette: Optional[Tuple[str, str, str, str]] = None,
) -> str:
    """Render an anatomically contoured warm-crayon foreshortened kick leg & enlarged
    foreground foot/sole/shin bursting toward the camera/opponent in `"front"` view.

    Responds to the 3-stage kinematic envelope:
      - `t=0.0..0.24` (chamber): knee leads high while foot tucks tighter & slightly smaller
      - `t=0.24..0.58` (whip): sole surges huge toward camera with sculpted calf/ankle contour
      - `t=0.58..1.0` (settle): foot recedes smoothly with damped recovery
    """
    sk = _extract_skin_palette(char_obj)
    drape_main, drape_zari, drape_shade = _CHAR_DRAPE_PALETTE.get(
        str(canon_name or "").strip().lower(), (SAFFRON, TEMPLE_GOLD, AMBER_DEEP)
    )
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    fd = 1 if facing >= 0 else -1

    env = _kick_phase_envelopes(p)
    whip_w = min(1.0, env["shin_whip"])
    ch_fold = env["chamber_fold"]
    cushion = env["cushion"]

    # Foreshortened depth scale: smaller during chamber, bursts forward on whip, recedes on settle
    depth_zoom = 0.84 + 0.34 * whip_w - 0.12 * ch_fold - 0.10 * cushion
    sc = scale * depth_zoom

    # Move-specific foreground foot target & knee anchor relative to hip
    if mv == "roundhouse_kick":
        fx = hip_x + fd * _lerp(72.0, 126.0, whip_w) * sc
        fy = hip_y + _lerp(-36.0, -98.0, whip_w) * sc
        foot_rot = fd * _lerp(-18.0, -40.0, whip_w)
        knee_x = hip_x + fd * (48.0 + 10.0 * whip_w) * sc
        knee_y = hip_y - (46.0 + 10.0 * whip_w) * sc
    elif mv == "flying_jump_kick":
        fx = hip_x + fd * _lerp(48.0, 90.0, whip_w) * sc
        fy = hip_y + _lerp(-14.0, -46.0, whip_w) * sc
        foot_rot = fd * _lerp(-6.0, -16.0, whip_w)
        knee_x = hip_x + fd * (34.0 + 6.0 * whip_w) * sc
        knee_y = hip_y - (26.0 + 4.0 * whip_w) * sc
    elif mv == "low_sweep_kick":
        fx = hip_x + fd * _lerp(66.0, 118.0, whip_w) * sc
        fy = hip_y + _lerp(48.0, 80.0, whip_w) * sc
        foot_rot = fd * _lerp(16.0, 36.0, whip_w)
        knee_x = hip_x + fd * 52.0 * sc
        knee_y = hip_y + 42.0 * sc
    elif mv == "stomp_earthshaker":
        slam = _smoothstep(max(0.0, (p - 0.24) / 0.26))
        fx = hip_x + fd * 46.0 * sc
        fy = hip_y + _lerp(-44.0, 86.0, slam) * sc
        foot_rot = fd * _lerp(-8.0, 8.0, slam)
        knee_x = hip_x + fd * 28.0 * sc
        knee_y = hip_y + _lerp(-68.0, 28.0, slam) * sc
    else:  # front_snap_kick
        fx = hip_x + fd * _lerp(36.0, 66.0, whip_w) * sc
        fy = hip_y + _lerp(8.0, -34.0, whip_w) * sc
        foot_rot = fd * _lerp(-4.0, -10.0, whip_w)
        knee_x = hip_x + fd * 28.0 * sc
        knee_y = hip_y - (18.0 + 8.0 * ch_fold) * sc

    # Anatomical proportions for foreshortened knee, sculpted calf/shin, and sole
    kw = 33.0 * sc
    aw = 24.0 * sc
    sole_rx = (44.0 + 8.0 * whip_w) * sc
    sole_ry = (70.0 + 12.0 * whip_w) * sc

    # Compute perpendicular normal along knee -> ankle axis for curved calf silhouette
    dx_s = fx - knee_x
    dy_s = (fy + 14.0 * sc) - knee_y
    len_s = math.hypot(dx_s, dy_s) or 1.0
    nx_s, ny_s = -dy_s / len_s, dx_s / len_s
    mid_sx = 0.5 * (knee_x + fx)
    mid_sy = 0.5 * (knee_y + fy + 14.0 * sc)

    # Outer (gastrocnemius swell) & inner (tibia contour) control points
    calf_l_x = mid_sx + nx_s * (kw * 1.04)
    calf_l_y = mid_sy + ny_s * (kw * 1.04)
    calf_r_x = mid_sx - nx_s * (kw * 0.96)
    calf_r_y = mid_sy - ny_s * (kw * 0.96)

    k_lx, k_ly = knee_x + nx_s * (kw * 0.80), knee_y + ny_s * (kw * 0.80)
    k_rx, k_ry = knee_x - nx_s * (kw * 0.80), knee_y - ny_s * (kw * 0.80)
    a_lx, a_ly = fx + nx_s * (aw * 0.88), fy + 14.0 * sc + ny_s * (aw * 0.88)
    a_rx, a_ry = fx - nx_s * (aw * 0.88), fy + 14.0 * sc - ny_s * (aw * 0.88)

    shin_d = (
        f"M{_fmt(k_lx)},{_fmt(k_ly)} "
        f"Q{_fmt(calf_l_x)},{_fmt(calf_l_y)} {_fmt(a_lx)},{_fmt(a_ly)} "
        f"L{_fmt(a_rx)},{_fmt(a_ry)} "
        f"Q{_fmt(calf_r_x)},{_fmt(calf_r_y)} {_fmt(k_rx)},{_fmt(k_ry)} Z"
    )

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{uid}_skin" cx="42%" cy="38%" r="65%">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="56%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_sole" cx="46%" cy="40%" r="64%">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="54%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}"/>'
        f'</radialGradient>'
        f'</defs>'
    ]

    # Tapered pleated dhoti cuff (male) OR sweeping pleated silk saree fan + zari hem (female)
    cuff_cx = _lerp(hip_x, knee_x, 0.34)
    cuff_cy = _lerp(hip_y, knee_y, 0.34)
    if is_saree:
        s_base, s_zari, s_shade, s_lite = saree_palette or _extract_saree_palette(canon_name, char_obj)
        s_deep = _mix_warm_hex(s_base, 0.52)
        antic_f = env["antic_dip"]
        damped_f = env["damped_wave"]
        is_veera_f = (_resolve_saree_style(saree_style, mv) == "veeragachche")
        if is_veera_f:
            # Front-view VEERAGACHCHE: fitted warrior thigh wrap + crisp diagonal zari cuff + center-tuck kachcha pleats
            fan_drop = (54.0 + 10.0 * cushion) * sc
            saree_fan_d = (
                f"M{_fmt(hip_x - fd*32*sc)},{_fmt(hip_y - 22*sc)} "
                f"Q{_fmt(cuff_cx + fd*22*sc)},{_fmt(cuff_cy - 26*sc)} {_fmt(knee_x + fd*16*sc)},{_fmt(knee_y - 16*sc)} "
                f"Q{_fmt(knee_x + fd*10*sc)},{_fmt(knee_y + 12*sc)} {_fmt(knee_x - fd*16*sc)},{_fmt(knee_y + 20*sc)} "
                f"Q{_fmt(hip_x - fd*14*sc)},{_fmt(hip_y + fan_drop)} {_fmt(hip_x - fd*44*sc)},{_fmt(hip_y + fan_drop*0.82)} "
                f"Q{_fmt(hip_x - fd*44*sc)},{_fmt(hip_y + 14*sc)} {_fmt(hip_x - fd*32*sc)},{_fmt(hip_y - 22*sc)} Z"
            )
            zari_sweep_d = (
                f"M{_fmt(knee_x + fd*15*sc)},{_fmt(knee_y - 14*sc)} "
                f"Q{_fmt(knee_x + fd*9*sc)},{_fmt(knee_y + 11*sc)} {_fmt(knee_x - fd*15*sc)},{_fmt(knee_y + 19*sc)}"
            )
            zari_fan_d = (
                f"M{_fmt(knee_x - fd*15*sc)},{_fmt(knee_y + 19*sc)} "
                f"Q{_fmt(hip_x - fd*14*sc)},{_fmt(hip_y + fan_drop - 3*sc)} {_fmt(hip_x - fd*42*sc)},{_fmt(hip_y + fan_drop*0.80)}"
            )
            front_pleats = []
            for pi in range(5):
                u_p = (pi + 0.6) / 5.4
                px0 = hip_x - fd * (24.0 - 18.0 * u_p) * sc
                py0 = hip_y - (12.0 - 8.0 * u_p) * sc
                px1 = _lerp(hip_x - fd * 38.0 * sc, knee_x - fd * 10.0 * sc, u_p)
                py1 = _lerp(hip_y + fan_drop * 0.72, knee_y + 14.0 * sc, u_p)
                front_pleats.append(
                    f'<path d="M{_fmt(px0)},{_fmt(py0)} Q{_fmt(_lerp(px0, px1, 0.5) + fd*4*sc)},{_fmt(_lerp(py0, py1, 0.5) + 5*sc)} {_fmt(px1)},{_fmt(py1)}" '
                    f'fill="none" stroke="{s_deep}" stroke-width="{_fmt(2.8*sc)}" opacity="0.64" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(px0 + fd*2.8*sc)},{_fmt(py0)} Q{_fmt(_lerp(px0, px1, 0.5) + fd*6.8*sc)},{_fmt(_lerp(py0, py1, 0.5) + 5*sc)} {_fmt(px1 + fd*2.8*sc)},{_fmt(py1)}" '
                    f'fill="none" stroke="{s_lite}" stroke-width="{_fmt(2.1*sc)}" opacity="0.70" stroke-linecap="round"/>'
                )
            parts.append(
                f'<path d="{saree_fan_d}" fill="{s_base}" stroke="{INK}" stroke-width="{_fmt(3.2*sc)}" stroke-linejoin="round" opacity="0.97"/>'
                + f'<clipPath id="{uid}_fvf_cl"><path d="{saree_fan_d}"/></clipPath>'
                + f'<g clip-path="url(#{uid}_fvf_cl)">'
                + "".join(front_pleats)
                + "</g>"
                + f'<path d="{zari_fan_d}" fill="none" stroke="{INK}" stroke-width="{_fmt(8.0*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_fan_d}" fill="none" stroke="{s_zari}" stroke-width="{_fmt(4.8*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{INK}" stroke-width="{_fmt(9.6*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{s_zari}" stroke-width="{_fmt(5.8*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="{_fmt(1.8*sc)}" stroke-linecap="round" opacity="0.86"/>'
            )
        else:
            # Front-view NIVI: wide sweeping 6-pleat silk fan with S-curved billow zari hem & kick-weight response
            fan_drop = ((76.0 if mv == "low_sweep_kick" else 62.0) + 12.0 * cushion - 8.0 * antic_f) * sc
            fan_out = fd * (42.0 + 26.0 * whip_w - 10.0 * antic_f) * sc
            f_c1x = _lerp(knee_x - fd * 18 * sc, hip_x - fd * 58 * sc, 0.34) + fan_out * 0.32
            f_c1y = _lerp(knee_y + 26 * sc, hip_y + fan_drop, 0.45) + (8.0 + 6.0 * damped_f) * sc
            f_c2x = _lerp(knee_x - fd * 18 * sc, hip_x - fd * 58 * sc, 0.72) + fan_out * 0.10
            f_c2y = hip_y + fan_drop + (4.0 * cushion - 4.0 * damped_f) * sc
            saree_fan_d = (
                f"M{_fmt(hip_x - fd*36*sc)},{_fmt(hip_y - 24*sc)} "
                f"Q{_fmt(cuff_cx + fd*26*sc)},{_fmt(cuff_cy - 32*sc)} {_fmt(knee_x + fd*18*sc)},{_fmt(knee_y - 16*sc)} "
                f"Q{_fmt(knee_x + fd*12*sc)},{_fmt(knee_y + 16*sc)} {_fmt(knee_x - fd*18*sc)},{_fmt(knee_y + 26*sc)} "
                f"C{_fmt(f_c1x)},{_fmt(f_c1y)} {_fmt(f_c2x)},{_fmt(f_c2y)} {_fmt(hip_x - fd*58*sc)},{_fmt(hip_y + fan_drop*0.86)} "
                f"Q{_fmt(hip_x - fd*54*sc)},{_fmt(hip_y + 16*sc)} {_fmt(hip_x - fd*36*sc)},{_fmt(hip_y - 24*sc)} Z"
            )
            zari_sweep_d = (
                f"M{_fmt(knee_x + fd*16*sc)},{_fmt(knee_y - 14*sc)} "
                f"Q{_fmt(knee_x + fd*10*sc)},{_fmt(knee_y + 14*sc)} {_fmt(knee_x - fd*16*sc)},{_fmt(knee_y + 24*sc)} "
                f"C{_fmt(f_c1x)},{_fmt(f_c1y - 3*sc)} {_fmt(f_c2x)},{_fmt(f_c2y - 3*sc)} {_fmt(hip_x - fd*56*sc)},{_fmt(hip_y + fan_drop*0.84)}"
            )
            front_pleats = []
            for pi in range(6):
                u_p = (pi + 0.6) / 6.3
                px0 = hip_x - fd * (28.0 - 20.0 * u_p) * sc
                py0 = hip_y - (12.0 - 8.0 * u_p) * sc
                px1 = _lerp(hip_x - fd * 50.0 * sc, knee_x - fd * 12.0 * sc, u_p)
                py1 = _lerp(hip_y + fan_drop * 0.78, knee_y + 18.0 * sc, u_p)
                pmx = _lerp(px0, px1, 0.5) + fd * (6.0 * (1.0 if pi >= 3 else -0.6)) * sc
                pmy = _lerp(py0, py1, 0.5) + (7.0 + 3.0 * damped_f) * sc
                front_pleats.append(
                    f'<path d="M{_fmt(px0 - fd*2*sc)},{_fmt(py0)} Q{_fmt(pmx - fd*3*sc)},{_fmt(pmy)} {_fmt(px1 - fd*4*sc)},{_fmt(py1)} '
                    f'L{_fmt(px1 + fd*2*sc)},{_fmt(py1)} Q{_fmt(pmx + fd*2*sc)},{_fmt(pmy)} {_fmt(px0 + fd*1.5*sc)},{_fmt(py0)} Z" '
                    f'fill="{s_shade}" opacity="0.34" stroke="none"/>'
                    f'<path d="M{_fmt(px0)},{_fmt(py0)} Q{_fmt(pmx)},{_fmt(pmy)} {_fmt(px1)},{_fmt(py1)}" '
                    f'fill="none" stroke="{s_deep}" stroke-width="{_fmt(2.8*sc)}" opacity="0.65" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(px0 + fd*3*sc)},{_fmt(py0)} Q{_fmt(pmx + fd*3*sc)},{_fmt(pmy)} {_fmt(px1 + fd*3*sc)},{_fmt(py1)}" '
                    f'fill="none" stroke="{s_lite}" stroke-width="{_fmt(2.2*sc)}" opacity="0.72" stroke-linecap="round"/>'
                )
            parts.append(
                f'<path d="{saree_fan_d}" fill="{s_base}" stroke="{INK}" stroke-width="{_fmt(3.2*sc)}" stroke-linejoin="round" opacity="0.97"/>'
                + f'<clipPath id="{uid}_fnf_cl"><path d="{saree_fan_d}"/></clipPath>'
                + f'<g clip-path="url(#{uid}_fnf_cl)">'
                + "".join(front_pleats)
                + "</g>"
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{INK}" stroke-width="{_fmt(9.4*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{s_zari}" stroke-width="{_fmt(5.6*sc)}" stroke-linecap="round"/>'
                + f'<path d="{zari_sweep_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="{_fmt(1.7*sc)}" stroke-linecap="round" opacity="0.86"/>'
            )
    else:
        parts.append(
            f'<path d="M{_fmt(hip_x - fd*18*sc)},{_fmt(hip_y - 12*sc)} '
            f'Q{_fmt(cuff_cx + fd*16*sc)},{_fmt(cuff_cy - 18*sc)} {_fmt(knee_x + fd*10*sc)},{_fmt(knee_y - 8*sc)} '
            f'L{_fmt(knee_x - fd*12*sc)},{_fmt(knee_y + 16*sc)} '
            f'Q{_fmt(cuff_cx - fd*10*sc)},{_fmt(cuff_cy + 24*sc)} {_fmt(hip_x - fd*20*sc)},{_fmt(hip_y + 20*sc)} Z" '
            f'fill="{drape_main}" stroke="{INK}" stroke-width="{_fmt(2.8*sc)}" stroke-linejoin="round" opacity="0.94"/>'
            f'<path d="M{_fmt(hip_x - fd*12*sc)},{_fmt(hip_y + 8*sc)} '
            f'Q{_fmt(cuff_cx)},{_fmt(cuff_cy + 14*sc)} {_fmt(knee_x - fd*4*sc)},{_fmt(knee_y + 12*sc)}" '
            f'fill="none" stroke="{drape_zari}" stroke-width="{_fmt(3.8*sc)}" stroke-linecap="round"/>'
        )

    # Sculpted foreshortened knee/patella + anatomically contoured calf/shin bridge
    parts.append(
        f'<ellipse cx="{_fmt(knee_x)}" cy="{_fmt(knee_y)}" rx="{_fmt(kw)}" ry="{_fmt(kw*0.90)}" '
        f'fill="url(#{uid}_skin)" stroke="{INK}" stroke-width="{_fmt(3.6*sc)}"/>'
        f'<path d="M{_fmt(knee_x - kw*0.46)},{_fmt(knee_y - kw*0.18)} '
        f'Q{_fmt(knee_x)},{_fmt(knee_y - kw*0.42)} {_fmt(knee_x + kw*0.46)},{_fmt(knee_y - kw*0.16)}" '
        f'fill="none" stroke="{sk["light"]}" stroke-width="{_fmt(3.0*sc)}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{shin_d}" fill="url(#{uid}_skin)" stroke="{INK}" '
        f'stroke-width="{_fmt(3.4*sc)}" stroke-linejoin="round"/>'
        # Tibia ridge highlight & calf shadow contour along shin
        f'<path d="M{_fmt(knee_x)},{_fmt(knee_y + 4*sc)} Q{_fmt(mid_sx + nx_s*4*sc)},{_fmt(mid_sy + ny_s*4*sc)} {_fmt(fx)},{_fmt(fy + 10*sc)}" '
        f'fill="none" stroke="{sk["light"]}" stroke-width="{_fmt(4.0*sc)}" stroke-linecap="round" opacity="0.54"/>'
        f'<path d="M{_fmt(k_rx)},{_fmt(k_ry)} Q{_fmt(calf_r_x*0.92 + mid_sx*0.08)},{_fmt(calf_r_y*0.92 + mid_sy*0.08)} {_fmt(a_rx)},{_fmt(a_ry)}" '
        f'fill="none" stroke="{sk["shade"]}" stroke-width="{_fmt(4.2*sc)}" stroke-linecap="round" opacity="0.46"/>'
    )

    # Golden anklet / nupura cuff around foreground ankle
    ax_band = _lerp(knee_x, fx, 0.72)
    ay_band = _lerp(knee_y, fy, 0.72) + 8.0 * sc
    parts.append(
        f'<ellipse cx="{_fmt(ax_band)}" cy="{_fmt(ay_band)}" '
        f'rx="{_fmt(aw*1.12)}" ry="{_fmt(aw*0.58)}" '
        f'fill="none" stroke="{INK}" stroke-width="{_fmt(9.2*sc)}"/>'
        f'<ellipse cx="{_fmt(ax_band)}" cy="{_fmt(ay_band)}" '
        f'rx="{_fmt(aw*1.12)}" ry="{_fmt(aw*0.58)}" '
        f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(5.0*sc)}"/>'
        f'<ellipse cx="{_fmt(ax_band)}" cy="{_fmt(ay_band - 2*sc)}" '
        f'rx="{_fmt(aw*0.98)}" ry="{_fmt(aw*0.44)}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(2.0*sc)}" opacity="0.85"/>'
    )
    if is_saree:
        parts.append(_payal_glints_svg(ax_band, ay_band, p, scale=sc, uid=f"{uid}_fk", is_front=True))

    # Anatomically contoured foreground foot sole (asymmetric medial arch & lateral border)
    # Medial (big-toe) side is on -fd side; lateral (little-toe) side is on +fd side.
    m = -fd  # medial sign
    sole_contour = (
        f"M{_fmt(m * sole_rx * 0.56)},{_fmt(sole_ry * 0.78)} "
        f"C{_fmt(m * sole_rx * 0.68)},{_fmt(sole_ry * 0.44)} "
        f"{_fmt(m * sole_rx * 0.52)},{_fmt(sole_ry * 0.08)} "
        f"{_fmt(m * sole_rx * 0.86)},{_fmt(-sole_ry * 0.36)} "
        f"C{_fmt(m * sole_rx * 0.98)},{_fmt(-sole_ry * 0.68)} "
        f"{_fmt(m * sole_rx * 0.42)},{_fmt(-sole_ry * 0.92)} "
        f"{_fmt(-m * sole_rx * 0.24)},{_fmt(-sole_ry * 0.88)} "
        f"C{_fmt(-m * sole_rx * 0.78)},{_fmt(-sole_ry * 0.82)} "
        f"{_fmt(-m * sole_rx * 1.00)},{_fmt(-sole_ry * 0.32)} "
        f"{_fmt(-m * sole_rx * 0.84)},{_fmt(sole_ry * 0.28)} "
        f"C{_fmt(-m * sole_rx * 0.74)},{_fmt(sole_ry * 0.64)} "
        f"{_fmt(-m * sole_rx * 0.56)},{_fmt(sole_ry * 0.88)} "
        f"{_fmt(0.0)},{_fmt(sole_ry * 0.96)} "
        f"C{_fmt(m * sole_rx * 0.32)},{_fmt(sole_ry * 0.96)} "
        f"{_fmt(m * sole_rx * 0.50)},{_fmt(sole_ry * 0.88)} "
        f"{_fmt(m * sole_rx * 0.56)},{_fmt(sole_ry * 0.78)} Z"
    )

    sole_parts: List[str] = [
        # Soft depth separation halo behind sole
        f'<ellipse cx="0" cy="{_fmt(7*sc)}" rx="{_fmt(sole_rx*1.10)}" ry="{_fmt(sole_ry*1.05)}" '
        f'fill="{PLUM_SHADOW}" opacity="0.22"/>',
        # Main contoured anatomical sole
        f'<path d="{sole_contour}" fill="url(#{uid}_sole)" stroke="{INK}" '
        f'stroke-width="{_fmt(4.2*sc)}" stroke-linejoin="round"/>',
        # Medial plantar arch hollow shading
        f'<path d="M{_fmt(m * sole_rx * 0.48)},{_fmt(sole_ry * 0.40)} '
        f'Q{_fmt(m * sole_rx * 0.14)},{_fmt(sole_ry * 0.14)} {_fmt(m * sole_rx * 0.52)},{_fmt(-sole_ry * 0.12)}" '
        f'fill="none" stroke="{sk["shade"]}" stroke-width="{_fmt(6.4*sc)}" stroke-linecap="round" opacity="0.34"/>',
        # Forefoot ball pad & calcaneus heel pad warm highlights
        f'<ellipse cx="{_fmt(m * sole_rx * 0.06)}" cy="{_fmt(-sole_ry * 0.44)}" '
        f'rx="{_fmt(sole_rx * 0.58)}" ry="{_fmt(sole_ry * 0.24)}" fill="{sk["light"]}" opacity="0.58"/>',
        f'<ellipse cx="{_fmt(-m * sole_rx * 0.04)}" cy="{_fmt(sole_ry * 0.62)}" '
        f'rx="{_fmt(sole_rx * 0.40)}" ry="{_fmt(sole_ry * 0.22)}" fill="{sk["light"]}" opacity="0.54"/>',
        # Subtle metatarsal flexion crease
        f'<path d="M{_fmt(-sole_rx * 0.44)},{_fmt(-sole_ry * 0.20)} '
        f'Q0,{_fmt(-sole_ry * 0.08)} {_fmt(sole_rx * 0.46)},{_fmt(-sole_ry * 0.22)}" '
        f'fill="none" stroke="{sk["shade"]}" stroke-width="{_fmt(3.0*sc)}" stroke-linecap="round" opacity="0.58"/>',
    ]

    # 5 articulated warm-crayon foreground toes (hallux/big toe on medial side)
    toe_specs = (
        (-0.56 * fd, -0.94, 0.27, 0.22),
        (-0.20 * fd, -0.99, 0.20, 0.18),
        (0.10 * fd, -0.95, 0.18, 0.17),
        (0.38 * fd, -0.87, 0.16, 0.15),
        (0.62 * fd, -0.74, 0.14, 0.13),
    )
    for tx_f, ty_f, trx_f, try_f in toe_specs:
        tx = tx_f * sole_rx
        ty = ty_f * sole_ry
        trx = trx_f * sole_rx
        try_ = try_f * sole_ry
        sole_parts.append(
            f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(trx)}" ry="{_fmt(try_)}" '
            f'fill="url(#{uid}_sole)" stroke="{INK}" stroke-width="{_fmt(3.4*sc)}"/>'
            f'<ellipse cx="{_fmt(tx - trx*0.12)}" cy="{_fmt(ty - try_*0.18)}" '
            f'rx="{_fmt(trx*0.42)}" ry="{_fmt(try_*0.34)}" fill="{WARM_CREAM}" opacity="0.48"/>'
        )

    sole_inner = "\n  ".join(sole_parts)
    parts.append(
        f'<g transform="translate({_fmt(fx)},{_fmt(fy)}) rotate({_fmt(foot_rot)})">\n  {sole_inner}\n</g>'
    )

    inner = "\n".join(parts)
    return f'<g id="{uid}_front_kick">\n{inner}\n</g>'


def _build_kick_character(
    canon_name: str,
    pose_dict: Dict[str, Any],
    view: str,
    facing: int,
    unarmed: bool,
    uid: str,
    move: str = "front_snap_kick",
    phase: float = 0.5,
    saree_style: Optional[str] = None,
    retract_extra_arms: bool = False,
    retract_t: float = 0.85,
) -> Any:
    """Resolve `canon_name` via `kit_registry.get_character(...)` with full 3-view kick kinematics
    and female saree-aware dynamic drape."""
    import kit_registry

    fallback = "ravana" if pose_dict.get("role") == "defender" else "hanuman"
    key = str(canon_name).strip() if canon_name is not None else ""
    key_lo = key.lower()
    alias_saree_color: Optional[str] = None
    try:
        builder = kit_registry.get_character(key or fallback)
    except (KeyError, ValueError, TypeError):
        if key_lo in _FEMALE_CHAR_ALIASES:
            base_fem, alias_saree_color = _FEMALE_CHAR_ALIASES[key_lo]
            builder = kit_registry.get_character(base_fem)
        else:
            builder = kit_registry.get_character(fallback)
    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    # Strip l_hip / r_hip when passing to canon_pose_hook so our exact legs["L"/"R"]["shin"]
    # is preserved verbatim instead of being overwritten by the default -0.35*hip rule.
    hook_pose = {
        k: v for k, v in pose_dict.items()
        if k not in ("l_hip", "r_hip", "kinematics")
    }
    # In front view for the attacker, tuck the underlying kicking leg cleanly behind the
    # foreshortened foreground kick overlay so there is no awkward duplicate extended leg.
    if view == "front" and pose_dict.get("role") == "attacker":
        kick_sd = str(pose_dict.get("kicking_leg", "L"))
        plant_sd = str(pose_dict.get("plant_leg", "R"))
        hook_pose["legs"] = {
            kick_sd: {"thigh": 10.0, "shin": -14.0, "lift": 0.58, "foot": 0.0},
            plant_sd: {"thigh": 14.0, "shin": 6.0, "lift": 0.0, "foot": 0.0},
        }

    # Clamp cloth_sway / pallu_sway to natural shear bounds so dhoti/sari billows cleanly
    if "cloth_sway" in hook_pose:
        hook_pose["cloth_sway"] = max(-14.0, min(14.0, _sanitize_float(hook_pose["cloth_sway"], 0.0)))
    if "pallu_sway" in hook_pose:
        hook_pose["pallu_sway"] = max(-16.0, min(16.0, _sanitize_float(hook_pose["pallu_sway"], 0.0)))

    call_kw: Dict[str, Any] = {}
    desired = {
        "uid": uid,
        "view": view,
        "facing": facing,
        "pose": "stand",
        "hide_hand_weapon": bool(unarmed),
        "pose_dict": hook_pose,
    }
    if "em" in params:
        desired["em"] = pose_dict.get("expression", "fierce")

    for k, v in desired.items():
        if k in params or has_varkw:
            call_kw[k] = v

    char_obj = builder(**call_kw)
    if alias_saree_color:
        for _fg in _iter_figures(char_obj):
            if hasattr(_fg, "lc"):
                _fg.lc = alias_saree_color
    if unarmed:
        _ensure_unarmed(char_obj)
    if retract_extra_arms:
        _apply_multi_arm_retraction(
            char_obj, view=view, facing=facing, retract_t=retract_t, uid=f"{uid}_mr"
        )
    is_saree = _is_female_saree_character(canon_name, char_obj)
    if view == "side":
        if is_saree:
            _apply_saree_kick_drape(
                char_obj, canon_name, pose_dict, move=move, phase=phase, view="side", saree_style=saree_style
            )
        else:
            _stabilize_kick_lower_drape(char_obj)
    elif view == "three_quarter":
        _articulate_tq_kick_legs(char_obj, pose_dict)
        if is_saree:
            _apply_saree_kick_drape(
                char_obj, canon_name, pose_dict, move=move, phase=phase, view="three_quarter", saree_style=saree_style
            )
    return char_obj


def _safe_place_character(
    char_obj: Any, x: float, y: float, scale: float = 1.0, flip: bool = False
) -> Any:
    """Safely invoke `.place(...)` on both `Figure` (`scale=`) and `MultiHead`."""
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


def _drape_flow_ribbon_svg(
    canon_name: str,
    hip_x: float,
    hip_y: float,
    pose_dict: Dict[str, Any],
    scale: float,
    facing: int,
    uid: str,
) -> str:
    """Render phase-lagged flowing warm-crayon dhoti/sari sash trails with S-wave inertia."""
    key = str(canon_name or "").strip().lower()
    col_main, col_zari, col_shade = _CHAR_DRAPE_PALETTE.get(
        key, (SAFFRON, TEMPLE_GOLD, AMBER_DEEP)
    )
    drape = pose_dict.get("drape_flow") or {}
    trail_len = _sanitize_float(drape.get("trail_len", 105.0), 105.0) * scale
    lift_dy = _sanitize_float(drape.get("lift_dy", -12.0), -12.0) * scale
    flutter = _sanitize_float(drape.get("flutter", 0.0), 0.0) * scale
    lag_env = _sanitize_float(drape.get("lag_env", 0.65), 0.65)
    wave_ph = _sanitize_float(drape.get("wave_phase", 1.2), 1.2)
    fd = 1 if facing >= 0 else -1

    # Dual-control S-curve cloth ribbon so the tail whips with subtle secondary inertia lag
    s_wave1 = math.sin(wave_ph) * (10.0 + 8.0 * lag_env) * scale
    s_wave2 = math.cos(wave_ph + 0.9) * (12.0 + 10.0 * lag_env) * scale

    x0, y0 = hip_x - fd * 12.0 * scale, hip_y
    c1x = x0 - fd * trail_len * 0.36
    c1y = y0 + lift_dy * 0.35 + 12.0 * scale + s_wave1 * 0.6
    c2x = x0 - fd * trail_len * 0.78
    c2y = y0 + lift_dy * 0.78 - 6.0 * scale - s_wave2 * 0.5
    x2 = x0 - fd * trail_len * 1.16
    y2 = y0 + lift_dy - 14.0 * scale - flutter

    w0 = 20.0 * scale
    w2 = 8.5 * scale
    body_d = (
        f"M{_fmt(x0)},{_fmt(y0 - w0*0.5)} "
        f"C{_fmt(c1x)},{_fmt(c1y - w0*0.65)} {_fmt(c2x)},{_fmt(c2y - w0*0.52)} {_fmt(x2)},{_fmt(y2 - w2*0.5)} "
        f"L{_fmt(x2 + fd*8*scale)},{_fmt(y2 + w2)} "
        f"C{_fmt(c2x)},{_fmt(c2y + w0*0.62)} {_fmt(c1x)},{_fmt(c1y + w0*0.76)} {_fmt(x0)},{_fmt(y0 + w0*0.7)} Z"
    )
    zari_d = (
        f"M{_fmt(x0 - fd*4*scale)},{_fmt(y0 + w0*0.26)} "
        f"C{_fmt(c1x)},{_fmt(c1y + w0*0.30)} {_fmt(c2x)},{_fmt(c2y + w0*0.28)} {_fmt(x2 + fd*4*scale)},{_fmt(y2 + w2*0.40)}"
    )

    # Secondary lower pleat tail lagging behind the primary sash
    x3 = x0 - fd * trail_len * 0.82
    y3 = y0 + 34.0 * scale + lift_dy * 0.25 + flutter * 0.75
    tail2_d = (
        f"M{_fmt(x0 + fd*4*scale)},{_fmt(y0 + 6*scale)} "
        f"Q{_fmt(x0 - fd*trail_len*0.42)},{_fmt(y0 + 36*scale + s_wave1*0.4)} {_fmt(x3)},{_fmt(y3)} "
        f"L{_fmt(x3 + fd*10*scale)},{_fmt(y3 + 11*scale)} "
        f"Q{_fmt(x0 - fd*trail_len*0.35)},{_fmt(y0 + 48*scale + s_wave1*0.4)} {_fmt(x0 + fd*8*scale)},{_fmt(y0 + 16*scale)} Z"
    )

    return (
        f'<g id="{uid}_drape" opacity="0.92">\n'
        f'  <path d="{tail2_d}" fill="{col_shade}" stroke="{INK}" stroke-width="{_fmt(2.4*scale)}" stroke-linejoin="round"/>\n'
        f'  <path d="{body_d}" fill="{col_main}" stroke="{INK}" stroke-width="{_fmt(2.8*scale)}" stroke-linejoin="round"/>\n'
        f'  <path d="{zari_d}" fill="none" stroke="{col_zari}" stroke-width="{_fmt(4.2*scale)}" stroke-linecap="round"/>\n'
        f'  <path d="{zari_d}" fill="none" stroke="{BUTTER_CREAM}" stroke-width="{_fmt(1.5*scale)}" stroke-linecap="round" opacity="0.80"/>\n'
        f'</g>'
    )


def _plant_pivot_scuff_svg(
    ax: float,
    ground_y: float,
    pose_dict: Dict[str, Any],
    scale: float,
    facing: int,
    uid: str,
) -> str:
    """Warm-ochre pivot scuff arcs, layered ground dust puffs, and kicked-up clay chips
    beneath the grounded supporting foot during chamber, pivot, and cushion settle."""
    kin = pose_dict.get("kinematics") or {}
    heel_deg = _sanitize_float(kin.get("plant_heel_lift_deg", 0.0), 0.0)
    pivot_deg = _sanitize_float(kin.get("plant_pivot_deg", 0.0), 0.0)
    cushion = _sanitize_float(kin.get("cushion_env", 0.0), 0.0)
    whip = _sanitize_float(kin.get("whip_env", 0.0), 0.0)
    if heel_deg < 2.0 and cushion < 0.15 and whip < 0.15:
        return ""
    fd = 1 if facing >= 0 else -1
    strength = max(min(1.0, max(heel_deg / 18.0, pivot_deg / 40.0)), cushion * 0.90, whip * 0.85)
    # Strictly compact ground kick-dust (scale <= 0.62, capped opacity <= 0.66) for crisp silhouette clarity
    sc_base = min(0.62, max(0.15, _sanitize_float(scale, 0.56)))
    sc = min(0.62, sc_base * (0.80 + 0.20 * strength))
    px = ax - fd * 8.0 * sc
    py = ground_y
    return (
        f'<g id="{uid}_pivot" opacity="{min(0.66, 0.30 + 0.36 * strength):.2f}">\n'
        f'  <defs>\n'
        f'    <radialGradient id="{uid}_ochre_dust" cx="50%" cy="60%" r="55%">\n'
        f'      <stop offset="0%" stop-color="{BUTTER_CREAM}" stop-opacity="0.82"/>\n'
        f'      <stop offset="48%" stop-color="{OCHRE_WARM}" stop-opacity="0.58"/>\n'
        f'      <stop offset="100%" stop-color="{CLAY_GROUND}" stop-opacity="0.0"/>\n'
        f'    </radialGradient>\n'
        f'  </defs>\n'
        f'  <ellipse cx="{_fmt(px - fd*12*sc)}" cy="{_fmt(py - 4*sc)}" rx="{_fmt(48*sc)}" ry="{_fmt(15*sc)}" '
        f'fill="url(#{uid}_ochre_dust)"/>\n'
        f'  <ellipse cx="{_fmt(px - fd*36*sc)}" cy="{_fmt(py - 10*sc)}" rx="{_fmt(28*sc)}" ry="{_fmt(13*sc)}" '
        f'fill="{DUST_WARM}" stroke="{OCHRE_WARM}" stroke-width="{_fmt(1.6*sc)}" '
        f'stroke-dasharray="{_fmt(12*sc)} {_fmt(6*sc)}" opacity="0.78"/>\n'
        f'  <ellipse cx="{_fmt(px + fd*24*sc)}" cy="{_fmt(py - 5*sc)}" rx="{_fmt(20*sc)}" ry="{_fmt(9*sc)}" '
        f'fill="{DUST_LIGHT}" stroke="{EARTH_UMBER}" stroke-width="{_fmt(1.4*sc)}" opacity="0.72"/>\n'
        f'  <path d="M{_fmt(px - fd*54*sc)},{_fmt(py + 6*sc)} '
        f'Q{_fmt(px - fd*4*sc)},{_fmt(py - 14*sc)} {_fmt(px + fd*52*sc)},{_fmt(py + 3*sc)}" '
        f'fill="none" stroke="{EARTH_UMBER}" stroke-width="{_fmt(3.0*sc)}" '
        f'stroke-linecap="round" stroke-dasharray="{_fmt(20*sc)} {_fmt(8*sc)}"/>\n'
        f'  <path d="M{_fmt(px - fd*40*sc)},{_fmt(py + 12*sc)} '
        f'Q{_fmt(px + fd*4*sc)},{_fmt(py - 2*sc)} {_fmt(px + fd*42*sc)},{_fmt(py + 9*sc)}" '
        f'fill="none" stroke="{OCHRE_WARM}" stroke-width="{_fmt(2.2*sc)}" '
        f'stroke-linecap="round" opacity="0.82"/>\n'
        f'  <circle cx="{_fmt(px - fd*48*sc)}" cy="{_fmt(py - 16*sc)}" r="{_fmt(3.4*sc)}" fill="{CLAY_SHADE}" stroke="{SEPIA}" stroke-width="{_fmt(1.1*sc)}"/>\n'
        f'  <circle cx="{_fmt(px - fd*30*sc)}" cy="{_fmt(py - 24*sc)}" r="{_fmt(2.6*sc)}" fill="{OCHRE_WARM}" stroke="{SEPIA}" stroke-width="{_fmt(1.0*sc)}"/>\n'
        f'  <circle cx="{_fmt(px + fd*36*sc)}" cy="{_fmt(py - 12*sc)}" r="{_fmt(2.8*sc)}" fill="{CLAY_SHADE}" stroke="{SEPIA}" stroke-width="{_fmt(1.0*sc)}"/>\n'
        f'</g>'
    )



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

def _compute_planted_foot_ground_xy(
    ax: float,
    ay: float,
    scale: float,
    pose_dict: Dict[str, Any],
    facing: int,
    view: str,
    tilt_deg: float,
    piv_x: float,
    piv_y: float,
) -> Tuple[float, float]:
    """Compute exact post-rotation canvas (x, y) of the weight-bearing planted foot sole."""
    fd = 1 if facing >= 0 else -1
    vw = _norm_view(view)
    legs = pose_dict.get("legs") or {}
    plant_sd = str(pose_dict.get("plant_leg", "R" if fd > 0 else "L"))
    p_leg = legs.get(plant_sd) or {"thigh": 10.0, "shin": -14.0}
    th = math.radians(_sanitize_float(p_leg.get("thigh", 10.0), 10.0))
    sh = math.radians(_sanitize_float(p_leg.get("shin", -14.0), -14.0))
    tl_, sl_ = 290.0, 250.0
    hy0_ = 1310.0
    if vw == "three_quarter":
        hx = 540.0 + fd * 38.0
        horiz = 0.86
    elif vw == "front":
        hx = 540.0 + fd * 34.0
        horiz = 0.55
    else:
        hx = 540.0 + fd * 10.0
        horiz = 1.0
    kx = hx + fd * tl_ * math.sin(th) * horiz
    ky = hy0_ + tl_ * math.cos(th)
    fx_l = kx + fd * sl_ * math.sin(sh) * horiz
    fy_l = ky + sl_ * math.cos(sh) + 46.0  # sole bottom

    # Project local figure space (540, 745) -> canvas space
    cx = ax + (fx_l - 540.0) * scale
    cy = ay + (fy_l - 745.0) * scale

    # Apply the exact same hip-pivot rotation used by att_rot_attr / def_rot_attr
    if abs(tilt_deg) > 0.05:
        rad = math.radians(tilt_deg)
        c_r, s_r = math.cos(rad), math.sin(rad)
        dx, dy = cx - piv_x, cy - piv_y
        cx = piv_x + dx * c_r - dy * s_r
        cy = piv_y + dx * s_r + dy * c_r
    return (cx, cy)


def _arena_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    ax: float,
    bx: float,
    jump_a: float,
    jump_b: float,
    view: str = "side",
    shadow_a_xy: Optional[Tuple[float, float]] = None,
    shadow_b_xy: Optional[Tuple[float, float]] = None,
    lean_a: float = 0.0,
    lean_b: float = 0.0,
) -> str:
    """Warm parchment celestial akhada arena with radial crayon lines & jump-aware cast shadows."""
    bg = _sanitize_warm_hex(bg, PARCHMENT)
    ground_y = h * (0.76 if view == "front" else 0.79)
    parts: List[str] = [
        f'<defs>',
        f'<radialGradient id="{uid}_bg" cx="50%" cy="40%" r="70%">',
        f'<stop offset="0%" stop-color="{IVORY}"/>',
        f'<stop offset="60%" stop-color="{bg}"/>',
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.60"/>',
        f'<stop offset="48%" stop-color="{CLAY_GROUND}" stop-opacity="0.48"/>',
        f'<stop offset="100%" stop-color="{CLAY_SHADE}" stop-opacity="0.36"/>',
        f'</linearGradient>',
        f'</defs>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_bg)"/>',
    ]

    cx, cy = w * 0.5, h * 0.45
    ray_count = 24 if view == "front" else 18
    for i in range(ray_count):
        ang = math.radians(i * (360.0 / ray_count) + 5.0)
        r0 = min(w, h) * (0.24 if view == "front" else 0.30) + min(w, h) * 0.08 * _hash01(i, 79)
        r1 = max(w, h) * 0.78
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(2.0 + 1.3*_hash01(i, 83))}" '
            f'stroke-linecap="round" opacity="{0.34 if view == "front" else 0.28:.2f}"/>'
        )

    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w*0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)} '
        f'L{w},{h} L0,{h} Z" fill="url(#{uid}_gnd)"/>'
    )
    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w*0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)}" '
        f'fill="none" stroke="{UMBER_INK}" stroke-width="2.4" '
        f'stroke-dasharray="22 10" opacity="0.44"/>'
    )

    sh_y_a = h * (0.915 if view == "three_quarter" else (0.920 if view == "front" else 0.905))
    sh_y_b = h * (0.880 if view == "three_quarter" else (0.865 if view == "front" else 0.905))
    sa_x, sa_y = shadow_a_xy if shadow_a_xy is not None else (ax, sh_y_a)
    sb_x, sb_y = shadow_b_xy if shadow_b_xy is not None else (bx, sh_y_b)
    for sx, sh_y, jy, sc_sh, lean_dir in (
        (sa_x, sa_y, jump_a, 1.0, lean_a),
        (sb_x, sb_y, jump_b, 0.88 if view != "side" else 1.0, lean_b),
    ):
        air_lift = max(0.0, -jy)
        shrink = max(0.48, 1.0 - air_lift / 280.0) * sc_sh
        op_outer = max(0.12, 0.24 * shrink)
        op_core = max(0.18, 0.42 * shrink)
        # Directional warm-sepia penumbra stretched subtly in lean direction + crisp sole contact core
        dir_shift = max(-24.0, min(24.0, lean_dir * 0.9)) * shrink
        parts.append(
            f'<ellipse cx="{_fmt(sx + dir_shift)}" cy="{_fmt(sh_y + 2.0)}" '
            f'rx="{_fmt(w*0.092*shrink)}" ry="{_fmt(h*0.021*shrink)}" '
            f'fill="{UMBER_INK}" opacity="{op_outer:.2f}"/>'
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sh_y)}" '
            f'rx="{_fmt(w*0.044*shrink)}" ry="{_fmt(h*0.011*shrink)}" '
            f'fill="{SEPIA}" opacity="{op_core:.2f}"/>'
        )

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 4. STANDALONE COMBAT FRAME: kick_combat_frame (3-VIEW PARITY)
# ---------------------------------------------------------------------------



_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)

def kick_combat_frame(
    attacker: str = "hanuman",
    defender: str = "ravana",
    move: str = "flying_jump_kick",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    unarmed: bool = True,
    view: str = "side",
    bg: str = "#f4ead6",
    include_fx: bool = True,
    crayon_grain: bool = True,
    flip: bool = False,
    uid: Optional[str] = None,
    saree_style: Optional[str] = None,
    retract_extra_arms: bool = False,
    retract_t: float = 0.85,
) -> str:
    """Render a complete standalone `<svg>` frame of a celestial kicking duel across all 3 views.

    Supports:
      - `"side"`: Classic profile martial kicking duel with supporting-leg pivot & heel lift.
      - `"3/4"` / `"3-4"` / `"three_quarter"`: Depth-staggered 2.5D angled hip twist,
        diagonal sweeping kick leg, and elliptical crayon motion arcs.
      - `"front"`: Dramatic foreshortened forward-extending kick with anatomically contoured
        foreground foot/sole/shin, dynamic radial wind-burst rings, and speed streaks.
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(240, int(_sanitize_float(height, 720)))
    is_flip = bool(flip)
    tag = _clean_uid(uid, prefix="kcf")

    att_flip = is_flip
    def_flip = not is_flip
    att_facing = -1 if att_flip else 1
    def_facing = -1 if def_flip else 1

    pose_a = kick_pose_dict(mv, p, role="attacker", flip=att_flip, view=vw, unarmed=unarmed)
    pose_b = kick_pose_dict(mv, p, role="defender", flip=def_flip, view=vw, unarmed=unarmed)

    retract_on = bool(retract_extra_arms)
    rt_clean = _clamp01(_sanitize_float(retract_t, 0.85))
    char_a = _build_kick_character(
        attacker, pose_a, view=vw, facing=att_facing, unarmed=unarmed,
        uid=f"{tag}_a", move=mv, phase=p, saree_style=saree_style,
        retract_extra_arms=retract_on, retract_t=rt_clean,
    )
    char_b = _build_kick_character(
        defender, pose_b, view=vw, facing=def_facing, unarmed=unarmed,
        uid=f"{tag}_b", move=mv, phase=p, saree_style=saree_style,
    )
    is_saree_a = _is_female_saree_character(attacker, char_a)
    is_saree_b = _is_female_saree_character(defender, char_b)

    base_scale = min(W / 1280.0, H / 720.0) * 0.34
    base_y = H * 0.365

    if vw == "three_quarter":
        scale_a = base_scale * 1.03
        scale_b = base_scale * 0.94
        sep_frac = 0.146 if mv in ("flying_jump_kick", "roundhouse_kick", "spinning_back_kick") else 0.136
        if is_flip:
            ax, bx = W * (0.5 + sep_frac), W * (0.5 - sep_frac)
        else:
            ax, bx = W * (0.5 - sep_frac), W * (0.5 + sep_frac)
        ay_base = base_y + H * 0.014
        by_base = base_y - H * 0.022
    elif vw == "front":
        scale_a = base_scale * 1.05
        scale_b = base_scale * 0.84
        ax = W * (0.5 - 0.10 * att_facing)
        bx = W * (0.5 + 0.24 * att_facing)
        ay_base = base_y + H * 0.012
        by_base = base_y - H * 0.032
    else:  # "side"
        scale_a = base_scale
        scale_b = base_scale
        sep_frac = 0.148 if mv in ("flying_jump_kick", "roundhouse_kick", "spinning_back_kick") else 0.138
        if is_flip:
            ax, bx = W * (0.5 + sep_frac), W * (0.5 - sep_frac)
        else:
            ax, bx = W * (0.5 - sep_frac), W * (0.5 + sep_frac)
        ay_base = base_y
        by_base = base_y

    kin_a = pose_a.get("kinematics") or {}
    kin_b = pose_b.get("kinematics") or {}
    att_tilt = _sanitize_float(kin_a.get("body_tilt_deg", 0.0), 0.0)
    def_tilt = _sanitize_float(kin_b.get("body_tilt_deg", 0.0), 0.0)
    recoil_dx = _sanitize_float(kin_b.get("recoil_dx_px", 0.0), 0.0) * (W / 1280.0)
    bx_eff = max(W * 0.14, min(W * 0.86, bx + recoil_dx))

    jump_a_px = _sanitize_float(pose_a.get("jump_y", 0.0)) * scale_a
    jump_b_px = _sanitize_float(pose_b.get("jump_y", 0.0)) * scale_b

    hip_dy_a = (1310.0 - 745.0) * scale_a
    hip_dy_b = (1310.0 - 745.0) * scale_b

    # Grounded planted-foot lock: compensate vertical lift caused by hip-pivot lean on grounded kicks
    ground_plane_a = H * (0.915 if vw == "three_quarter" else (0.920 if vw == "front" else 0.905))
    ground_plane_b = H * (0.880 if vw == "three_quarter" else (0.865 if vw == "front" else 0.905))

    ay_eff = ay_base + jump_a_px
    by_eff = by_base + jump_b_px
    piv_ax, piv_ay = ax, ay_eff + hip_dy_a
    piv_bx, piv_by = bx_eff, by_eff + hip_dy_b

    foot_ax, foot_ay = _compute_planted_foot_ground_xy(
        ax, ay_eff, scale_a, pose_a, att_facing, vw, att_tilt, piv_ax, piv_ay
    )
    if mv != "flying_jump_kick":
        # Lock grounded planted sole cleanly onto the akhada ground plane
        dy_lock_a = ground_plane_a - foot_ay
        ay_eff += dy_lock_a
        piv_ay += dy_lock_a
        foot_ay = ground_plane_a

    foot_bx, foot_by = _compute_planted_foot_ground_xy(
        bx_eff, by_eff, scale_b, pose_b, def_facing, vw, def_tilt, piv_bx, piv_by
    )
    if jump_b_px >= -2.0:
        dy_lock_b = ground_plane_b - foot_by
        by_eff += dy_lock_b
        piv_by += dy_lock_b
        foot_by = ground_plane_b

    _safe_place_character(char_a, ax, ay_eff, scale=scale_a, flip=False)
    _safe_place_character(char_b, bx_eff, by_eff, scale=scale_b, flip=False)

    if is_saree_a:
        drape_a = _saree_pallu_trail_svg(
            attacker, char_a, piv_ax, piv_ay, pose_a, scale=scale_a, facing=att_facing,
            uid=f"{tag}_da", view=vw, canvas_w=float(W), canvas_h=float(H)
        )
    else:
        drape_a = _drape_flow_ribbon_svg(
            attacker, piv_ax, piv_ay, pose_a, scale=scale_a * 1.45, facing=att_facing, uid=f"{tag}_da"
        )
    if is_saree_b:
        drape_b = _saree_pallu_trail_svg(
            defender, char_b, piv_bx, piv_by, pose_b, scale=scale_b, facing=def_facing,
            uid=f"{tag}_db", view=vw, canvas_w=float(W), canvas_h=float(H)
        )
    else:
        drape_b = _drape_flow_ribbon_svg(
            defender, piv_bx, piv_by, pose_b, scale=scale_b * 1.35, facing=def_facing, uid=f"{tag}_db"
        )

    layers: List[str] = [
        _arena_backdrop_svg(
            W, H, bg, uid=tag, ax=ax, bx=bx_eff, jump_a=jump_a_px, jump_b=jump_b_px, view=vw,
            shadow_a_xy=(foot_ax, ground_plane_a),
            shadow_b_xy=(foot_bx, ground_plane_b),
            lean_a=att_tilt,
            lean_b=def_tilt,
        ),
    ]

    # Grounded supporting-foot warm-ochre pivot dust scuff anchored directly under true planted foot
    dust_cap = min(0.58, min(W / 1280.0, H / 720.0) * 0.56)
    if include_fx and (mv != "flying_jump_kick" or p < 0.26 or p > 0.60):
        scuff = _plant_pivot_scuff_svg(
            foot_ax,
            ground_plane_a,
            pose_a,
            scale=dust_cap,
            facing=att_facing,
            uid=f"{tag}_pv",
        )
        if scuff:
            layers.append(scuff)

    # Defender recoil scuff dust on ground during peak impact (0.38-0.64, compact scale <= 0.58)
    def_rec = _sanitize_float(kin_b.get("recoil_env", 0.0), 0.0)
    if include_fx and def_rec > 0.25:
        rec_scuff = _plant_pivot_scuff_svg(
            foot_bx,
            ground_plane_b,
            {"kinematics": {"plant_heel_lift_deg": 18.0 * def_rec, "plant_pivot_deg": 30.0 * def_rec, "whip_env": def_rec, "cushion_env": 0.0}},
            scale=min(0.55, dust_cap * 0.84),
            facing=def_facing,
            uid=f"{tag}_rpv",
        )
        if rec_scuff:
            layers.append(rec_scuff)

    att_rot_attr = f' transform="rotate({_fmt(att_tilt)} {_fmt(piv_ax)} {_fmt(piv_ay)})"' if abs(att_tilt) > 0.2 else ""
    def_rot_attr = f' transform="rotate({_fmt(def_tilt)} {_fmt(piv_bx)} {_fmt(piv_by)})"' if abs(def_tilt) > 0.2 else ""

    layers.extend([
        f'<g id="{tag}_defender"{def_rot_attr}>\n{drape_b}\n{_extract_character_svg(char_b)}\n</g>',
        f'<g id="{tag}_attacker"{att_rot_attr}>\n{drape_a}\n{_extract_character_svg(char_a)}\n</g>',
    ])

    # Front-view dramatic foreshortened foreground kick leg + dynamic radial wind-burst FX
    if vw == "front":
        hip_x_a = ax
        hip_y_a = piv_ay
        front_leg_sc = min(W / 1280.0, H / 720.0) * 1.06

        if mv == "roundhouse_kick":
            fx_cx = hip_x_a + att_facing * 138.0 * front_leg_sc
            fx_cy = hip_y_a - 102.0 * front_leg_sc
        elif mv == "flying_jump_kick":
            fx_cx = hip_x_a + att_facing * 98.0 * front_leg_sc
            fx_cy = hip_y_a - 48.0 * front_leg_sc
        elif mv == "low_sweep_kick":
            fx_cx = hip_x_a + att_facing * 118.0 * front_leg_sc
            fx_cy = hip_y_a + 82.0 * front_leg_sc
        elif mv == "stomp_earthshaker":
            fx_cx = hip_x_a + att_facing * 48.0 * front_leg_sc
            fx_cy = H * 0.77
        else:  # front_snap_kick
            fx_cx = hip_x_a + att_facing * 68.0 * front_leg_sc
            fx_cy = hip_y_a - 34.0 * front_leg_sc

        if include_fx:
            fx_scale = min(W / 1280.0, H / 720.0) * 0.94
            layers.append(
                kick_fx_svg(
                    mv,
                    phase=p,
                    cx=fx_cx,
                    cy=fx_cy,
                    scale=fx_scale,
                    flip=att_flip,
                    uid=f"{tag}_fx",
                    view="front",
                )
            )

        layers.append(
            _front_foreshortened_kick_leg_svg(
                attacker,
                char_a,
                mv,
                p,
                hip_x=hip_x_a,
                hip_y=hip_y_a,
                scale=front_leg_sc,
                facing=att_facing,
                uid=f"{tag}_fk",
                is_saree=is_saree_a,
                saree_style=_resolve_saree_style(saree_style, mv),
                saree_palette=_extract_saree_palette(attacker, char_a) if is_saree_a else None,
            )
        )
    elif include_fx:
        if mv == "stomp_earthshaker":
            fx_cx = ax + att_facing * W * 0.06
            fx_cy = H * 0.78
        elif mv == "low_sweep_kick":
            fx_cx = W * 0.50
            fx_cy = H * 0.74
        elif mv == "flying_jump_kick":
            fx_cx = W * 0.50
            fx_cy = H * 0.53
        elif mv == "roundhouse_kick":
            fx_cx = W * 0.50
            fx_cy = H * 0.52
        else:  # front_snap_kick
            fx_cx = W * 0.50
            fx_cy = H * 0.60

        fx_scale = min(W / 1280.0, H / 720.0) * 0.96
        layers.append(
            kick_fx_svg(
                mv,
                phase=p,
                cx=fx_cx,
                cy=fx_cy,
                scale=fx_scale,
                flip=att_flip,
                uid=f"{tag}_fx",
                view=vw,
            )
        )

    if crayon_grain:
        try:
            import anime_fx_crayon_grain as _grain

            layers.append(
                _grain.crayon_paper_grain_overlay(
                    w=W, h=H, t=p, intensity=0.18, tone="parchment", seed=11, uid=f"{tag}_grn"
                )
            )
        except Exception:
            pass

    body = "\n".join(layers)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f'<defs>{_CRAYON_FILTER_DEF}</defs>\n'
        f'{body}\n'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 5. 5-CARD EDITORIAL SHOWCASE: render_kick_catalog_sheet (3-VIEW PARITY)
# ---------------------------------------------------------------------------


def _strip_outer_svg(svg_str: str) -> str:
    """Extract inner content of a standalone `<svg ...>...</svg>` for nested `<svg>` embedding."""
    m_open = re.search(r"<svg\b[^>]*>", svg_str, flags=re.IGNORECASE)
    m_close = svg_str.rfind("</svg>")
    inner = svg_str[m_open.end():m_close] if (m_open and m_close != -1) else svg_str
    inner = re.sub(r'<filter\s+id="crayon"[^>]*>.*?</filter>', '', inner, flags=re.DOTALL)
    return inner


def render_kick_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: str = "side",
) -> str:
    """Render a 5-card warm-parchment editorial catalog showcasing all 5 celestial kicks
    in `"side"`, `"3/4"` (`"three_quarter"`), or `"front"` view.

    Iconic mythological matchups:
      1. Front Snap Kick    — Hanuman vs Ravana
      2. Roundhouse Kick    — Durga vs Mahisha
      3. Flying Jump Kick   — Rama vs Raktabija
      4. Low Sweep Kick     — Krishna vs Bali
      5. Stomp Earthshaker  — Shiva vs Shumbha
    """
    W = max(960, int(_sanitize_float(width, 1920)))
    H = max(540, int(_sanitize_float(height, 1080)))
    vw = _norm_view(view)
    view_label = _VIEW_DISPLAY_LABELS.get(vw, "Side Profile")
    sheet_uid = _next_uid("lkcat")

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
        f'CELESTIAL LEG MOVEMENTS &amp; KICKING COMBAT ENGINE</text>'
    )
    parts.append(
        f'<text x="{_fmt(W*0.5)}" y="{_fmt(83*sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(16*sy)}" fill="{UMBER_INK}">'
        f'5 Martial Kicks · {_xml_escape(view_label)} View · 3-Stage Kinematics &amp; Warm-Crayon 2.5D FX</text>'
    )

    for idx, (mv, att, dfn, title, matchup, ph) in enumerate(CATALOG_MATCHUPS):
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

        frame_svg = kick_combat_frame(
            attacker=att,
            defender=dfn,
            move=mv,
            phase=ph,
            width=1280,
            height=720,
            unarmed=True,
            view=vw,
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
            f'viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">'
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

        pill_w = 192.0 * sx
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
                w=W, h=H, t=0.0, intensity=0.14, tone="parchment", seed=23, uid=f"{sheet_uid}_grn"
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
    "KICK_MOVES",
    "CATALOG_MATCHUPS",
    "USAGE_NOTES",
    "kick_pose_dict",
    "kick_fx_svg",
    "kick_combat_frame",
    "render_kick_catalog_sheet",
]
