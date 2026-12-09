#!/usr/bin/env python3
"""trident_360_combat.py — Trident 360-Degree Rotation, Hip-Leads-Shoulder Bilateral Kinematics, 12 Hz On-Twos Smears & Face-Safe Restraint (Kit v67.0.0).

Implements cinema-grade 360-degree and 720-degree Trishula rotation kinematics with
telegraphed ease-in anticipation, blazing mid-spin whip angular velocity, and crisp
directional strike snap + damped overshoot settle; grip-centered 2.5D warm-crayon
Trishula rendering (with tied hourglass Damaru drum, dynamic orbiting crimson-and-gold
silk ribbon trail physics, and sculpted golden/steel prongs with peak-spin metallic
glint sweeps); warm-crayon concentric golden smear rings; sharp bilateral directional
thrust shockwave cones; and full 3-View Parity (`"side"`, `"3/4"`, `"front"`) from
either the left side (`attack_from="left"`, rightward) or the right side
(`attack_from="right"`, leftward).

Canonical 4-Move Trident Repertoire (`TRIDENT_360_MOVES`):
  1. `trishula_spin_360`       — Chakra-Trishula: telegraphed coil into blazing 360 deg
                                 whip windmill spin with crisp overshoot settle & orbiting
                                 damaru ribbon trail.
  2. `trishula_spin_to_thrust` — Bhairava-Vega: coiled 360 deg whip whirl snapping into
                                 a razor-sharp horizontal/diagonal/frontal thrust with
                                 bilateral Mach shockwave cones and recoil settle.
  3. `trishula_side_sweep`     — Shakti-Paridhi: coiled hip-draw into blazing 360 deg
                                 lateral whip arc with crescent cleave waves and snap settle.
  4. `trishula_overhead_whirl` — Tandava-Chakra: lifted telegraph into blazing 720 deg
                                 overhead vortex whip culminating in a sharp downward cleave.

Supported Views (`TRIDENT_360_VIEWS`):
  - `"side"`:  Classic bilateral profile spin & horizontal thrust.
  - `"3/4"`:   Angled 2.5D elliptical spin halo & diagonal depth thrust (aliases: `"3-4"`, `"three_quarter"`).
  - `"front"`: Dramatic front-facing 360-degree circular propeller halo right in front of
               the deity, plus foreshortened forward thrust with glowing golden prongs and
               concentric shockwave rings.

Public API:
  - `TRIDENT_360_MOVES`
  - `TRIDENT_STYLES`
  - `TRIDENT_360_VIEWS`
  - `trident_360_state(move="trishula_spin_360", phase=0.5, attack_from="left", view="side") -> dict`
  - `render_trident_360_fx(move="trishula_spin_360", phase=0.5, cx=640.0, cy=360.0,
                           attack_from="left", scale=1.0, style="divine_gold", uid=None, view="side") -> str`
  - `trident_360_frame(attacker="shiva", defender="mahisha", move="trishula_spin_to_thrust",
                       phase=0.5, attack_from="left", width=1280, height=720, ..., view="side") -> str`
  - `render_trident_360_catalog_sheet(width=1920, height=1080, view="side") -> str`

Palette policy: 100% warm-crayon grainy parchment palette
(zero harsh dark ink, zero harsh bright highlights, zero neon RGBs, zero cold tint).
"""

from __future__ import annotations

import colorsys
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Canonical Registries
# ---------------------------------------------------------------------------

TRIDENT_360_MOVES: Tuple[str, ...] = (
    "trishula_spin_360",
    "trishula_spin_to_thrust",
    "trishula_side_sweep",
    "trishula_overhead_whirl",
)

TRIDENT_STYLES: Tuple[str, ...] = (
    "divine_gold",
    "rudra_ember",
    "shakti_crimson",
    "celestial_steel",
)

TRIDENT_360_VIEWS: Tuple[str, ...] = (
    "side",
    "3/4",
    "front",
)

MAX_DUST_SCALE: float = 0.65
ON_TWOS_HZ: float = 12.0
FACE_CLEAR_CROWN_RATIO: float = 1.62

_MOVE_LABELS: Dict[str, Tuple[str, str]] = {
    "trishula_spin_360": ("Trishula 360° Whip Spin", "Chakra-Trishula · Telegraph -> Whip -> Crisp Settle"),
    "trishula_spin_to_thrust": ("Spin-to-Thrust Strike", "Bhairava-Vega · 360° Whip into Mach Spear Snap"),
    "trishula_side_sweep": ("Bilateral Side Sweep", "Shakti-Paridhi · Coiled Whip Crescent Cleave"),
    "trishula_overhead_whirl": ("Overhead 720° Whirl", "Tandava-Chakra · Double-Revolution Vortex Cleave"),
}

_VIEW_LABELS: Dict[str, str] = {
    "side": "Side Profile View · Bilateral Whip Spin & Mach Thrust",
    "3/4": "3/4 Perspective View · Angled 2.5D Elliptical Spin & Diagonal Thrust",
    "front": "Front Heroic View · Circular Propeller Halo & Foreshortened Forward Thrust",
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for iconic Shiva, Durga, Kali, or Kartikeya Trishula combat beats requiring "
        "continuous 360-degree or 720-degree palm-locked spins, spin-to-thrust Mach lunges, "
        "lateral whirlwind guards/sweeps, or overhead cleave finishers across side, 3/4, and front views."
    ),
    "avoid_when": (
        "Avoid for static dialogue poses, calm darshan/blessing shots, or projectile-only bow/chakra "
        "sequences where the deity should keep the Trishula planted upright on the ground."
    ),
    "narration_beats": [
        "Beat 1 (0.00-0.22): Telegraphed weight-shift coil — deity plants back foot and winds the Trishula.",
        "Beat 2 (0.22-0.68): Blazing 360/720 whip spin — layered warm-gold & vermilion smear crescents, "
        "orbiting Damaru silk ribbons, and trailing ember sparks off all three prongs.",
        "Beat 3 (0.68-1.00): Crisp directional thrust/cleave snap with grounded forward lunge, Mach shockwave "
        "cones, and damped overshoot settle.",
    ],
    "recommended_views": {
        "side": "Best for bilateral 1v1 clashes (Shiva vs Mahisha, Durga vs Raktabija) with full horizontal thrust reach.",
        "3/4": "Best for heroic diagonal depth thrusts and angled 2.5D elliptical spin halos.",
        "front": "Best for dramatic circular propeller-halo reveals and foreshortened forward-thrust impact shots.",
    },
    "multi_arm_retraction": {
        "parameters": "retract_extra_arms: bool = False, retract_t: float = 1.0",
        "when_to_enable": (
            "Set retract_extra_arms=True on 4-arm Shiva or 8-arm Durga during focused 2-hand "
            "360-degree Trishula spins and bilateral Mach thrusts across front, 3/4, and side views. "
            "Non-Trishula auxiliary arms smoothly tuck and dissolve into warm-gold shoulder shimmer "
            "motes as retract_t animates from 0.0 to 1.0, keeping the combat silhouette crisp and readable."
        ),
        "when_to_keep_false": (
            "Keep retract_extra_arms=False (default, 100% backward compatible) when showcasing "
            "full iconic multi-arm regalia or all divine attributes simultaneously."
        ),
    },
    "v60_refinements": (
        "Dynamic multi-arm retraction with warm-gold shoulder shimmer motes (retract_extra_arms, retract_t), "
        "wrist-centered tapered warm-gold/vermilion prong smear arcs kept clear of the deity's face, "
        "hand-locked Trishula shaft alignment through all 360 degrees, stepped martial stance torque "
        "with weighted footplant dust, and full NaN/Inf safety across front, 3/4, and side views."
    ),
    "v67_refinements": (
        "Track A cinema-grade 360-degree bilateral kinematics: hip-leads-shoulder sequential strike torque "
        "(hip_torque_deg, shoulder_torque_deg, torso_twist_deg), wrist-centered 360-degree revolution arcs "
        "with zero floating shafts, 12 Hz on-twos warm-crayon prong motion-blur smear crescents (ON_TWOS_HZ=12.0), "
        "crisp multi-arm silhouette separation for 4-arm Shiva and 8-arm Durga, face+crown capsule smear clearance "
        "with zero radial washout over eyes/tilak/crown, grounded foot-dust strictly capped at MAX_DUST_SCALE=0.65, "
        "strict caller bg sanitization against pure black/white/cyan/neon and XML injection, and full NaN/Inf safety."
    ),
    "dust_restraint": (
        "All grounded foot-dust emitters are hard-capped at scale <= 0.65 (MAX_DUST_SCALE = 0.65) and kept low "
        "along the footplant line so deity legs, ankles, and feet remain crisp and readable."
    ),
    "on_twos_cadence": (
        "Prong smear crescents, dry-brush crayon tooth streaks, and rim spark twinkle step cleanly on 12 Hz "
        "on-twos (ON_TWOS_HZ = 12.0) over smooth 24 fps shaft and IK arm motion."
    ),
    "face_crown_clearance": (
        "Smear crescents, segmented speed rings, sparks, and annular halo glow all route cleanly around a "
        "face-plus-crown capsule (FACE_CLEAR_CROWN_RATIO = 1.62) so facial expressions and crowns stay unobstructed."
    ),
    "bg_sanitization": (
        "Caller-supplied bg strings are strictly validated as XML-safe #RRGGBB hex and rejected back to warm "
        "parchment (#f4ead6) if pure black, pure white, neon RGB, cold cyan (175-205 deg S>0.55), or malformed."
    ),
    "recommended_sfx": [
        "trishula_whirl_whoosh (rising metallic wind-whip synced to phase 0.22-0.65)",
        "damaru_rapid_rattle (staccato hourglass drum pulse during overhead/360 spin)",
        "divine_spear_mach_snap (crisp bronze-thunder crack at strike snap phase 0.72-0.82)",
        "sandstone_footplant_thud (grounded stance lunge & dust kick at weight-shift peak)",
        "weapon_dismiss_vanish (warm-gold shoulder shimmer when retract_extra_arms=True)",
    ],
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
GOLD_DEEP = "#9c6b1c"
SAFFRON = "#e8a13a"
MARIGOLD = "#e8a21e"
AMBER_DEEP = "#c97422"
OCHRE_WARM = "#c8962c"
FLAME_WARM = "#e87a24"
EMBER_VERMILION = "#d95c26"
VERMILION = "#c94236"
CRIMSON_DEEP = "#8e2a22"

WOOD_DARK = "#6b3e22"
WOOD_HIGHLIGHT = "#c98a4a"
DAMARU_TAN = "#d99a4e"
DAMARU_HEAD = "#f6ead0"

STEEL_LIGHT = "#d6dce6"
STEEL_MID = "#aeb8cc"
STEEL_SHADE = "#7b88a0"
INDIGO_AURA = "#5268a4"
INDIGO_SOFT = "#8fa6d6"

SANDSTONE = "#dfd0b4"
CLAY_GROUND = "#c8a97e"
CLAY_SHADE = "#a48258"

_STYLE_PALETTES: Dict[str, Dict[str, str]] = {
    "divine_gold": {
        "prong_fill": "#e8c05c",
        "prong_shade": "#c8962c",
        "prong_edge": "#fff4ca",
        "smear_outer": "#e8a13a",
        "smear_mid": "#ffe27a",
        "smear_core": "#fffaf0",
        "spark_a": "#ffe27a",
        "spark_b": "#e87a24",
        "shock_a": "#e8a13a",
        "shock_b": "#fff4ca",
        "ribbon_a": "#c94236",
        "ribbon_b": "#e8b838",
    },
    "rudra_ember": {
        "prong_fill": "#d99a4e",
        "prong_shade": "#9c6b1c",
        "prong_edge": "#ffe27a",
        "smear_outer": "#c94236",
        "smear_mid": "#e87a24",
        "smear_core": "#fff4ca",
        "spark_a": "#e87a24",
        "spark_b": "#ffe27a",
        "shock_a": "#d95c26",
        "shock_b": "#ffe27a",
        "ribbon_a": "#8e2a22",
        "ribbon_b": "#e87a24",
    },
    "shakti_crimson": {
        "prong_fill": "#e0b44a",
        "prong_shade": "#9c6b1c",
        "prong_edge": "#fff4ca",
        "smear_outer": "#c94236",
        "smear_mid": "#e8a13a",
        "smear_core": "#fffaf0",
        "spark_a": "#c94236",
        "spark_b": "#ffe27a",
        "shock_a": "#c94236",
        "shock_b": "#ffe27a",
        "ribbon_a": "#c94236",
        "ribbon_b": "#ffe27a",
    },
    "celestial_steel": {
        "prong_fill": "#d6dce6",
        "prong_shade": "#8f9ab0",
        "prong_edge": "#fffaf0",
        "smear_outer": "#5268a4",
        "smear_mid": "#e8c05c",
        "smear_core": "#fffaf0",
        "spark_a": "#8fa6d6",
        "spark_b": "#ffe27a",
        "shock_a": "#5268a4",
        "shock_b": "#fff4ca",
        "ribbon_a": "#c94236",
        "ribbon_b": "#e0b44a",
    },
}

_CHAR_DRAPE_PALETTE: Dict[str, Tuple[str, str, str]] = {
    "shiva": ("#c98a4a", "#e0b44a", "#8a5a2c"),
    "durga": ("#c94236", "#e8c05c", "#8e2a22"),
    "chandika": ("#c94236", "#e0b44a", "#8e2a22"),
    "kali": ("#2e3a6a", "#e0b44a", "#2a1f45"),
    "parvati": ("#c94236", "#e8c05c", "#8e2a22"),
    "kartikeya": ("#e87a24", "#ffe27a", "#c94236"),
    "hanuman": ("#e87a24", "#e0b44a", "#c94236"),
    "rama": ("#e8a13a", "#e8c05c", "#c97422"),
    "krishna": ("#e8b838", "#fff4ca", "#c8962c"),
    "vishnu": ("#e8a21e", "#ffe27a", "#c8962c"),
    "mahisha": ("#5c3d28", "#c8962c", "#2c1d12"),
    "ravana": ("#8e2a22", "#e0b44a", "#2c1d12"),
    "raktabija": ("#8e2a22", "#c97422", "#2c1d12"),
    "shumbha": ("#2e3a6a", "#c8962c", "#1f1840"),
}

_CHAR_SKIN_TONE: Dict[str, str] = {
    "shiva": "#c7d4e6",
    "durga": "#f0c49a",
    "chandika": "#f0c49a",
    "kali": "#687aa8",
    "vishnu": "#a9c4f0",
    "krishna": "#a9c4f0",
    "rama": "#a9c4f0",
    "hanuman": "#e0a878",
    "mahisha": "#8c5a3c",
    "ravana": "#b97a4e",
    "raktabija": "#9e5a44",
    "shumbha": "#8c6252",
}


# ---------------------------------------------------------------------------
# Numeric, ID, Kinematic & Geometry Helpers
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "t360") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "t360") -> str:
    if not uid:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", str(uid)).strip("_")
    return cleaned or _next_uid(prefix)


def _sanitize_float(val: Any, default: float = 0.0) -> float:
    try:
        v = float(val)
        if math.isnan(v) or math.isinf(v):
            return default
        return v
    except (TypeError, ValueError):
        return default


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _clamp01(u: float) -> float:
    return _clamp(u, 0.0, 1.0)


def _sanitize_phase(phase: Any, default: float = 0.5) -> float:
    return _clamp01(_sanitize_float(phase, default))


def _norm_move(move: Any) -> str:
    key = str(move or "trishula_spin_360").strip().lower().replace("-", "_").replace(" ", "_")
    if key in TRIDENT_360_MOVES:
        return key
    aliases = {
        "spin": "trishula_spin_360",
        "spin_360": "trishula_spin_360",
        "360": "trishula_spin_360",
        "thrust": "trishula_spin_to_thrust",
        "spin_to_thrust": "trishula_spin_to_thrust",
        "lunge": "trishula_spin_to_thrust",
        "sweep": "trishula_side_sweep",
        "side_sweep": "trishula_side_sweep",
        "overhead": "trishula_overhead_whirl",
        "whirl": "trishula_overhead_whirl",
        "overhead_whirl": "trishula_overhead_whirl",
        "trident_360_spin": "trishula_spin_360",
        "trident_lunge_thrust": "trishula_spin_to_thrust",
        "trident_overhead_cleave": "trishula_overhead_whirl",
        "trident_whirlwind_guard": "trishula_side_sweep",
    }
    return aliases.get(key, "trishula_spin_360")


def _norm_attack_from(attack_from: Any) -> Tuple[str, int]:
    """Normalize attack direction: 'left' -> ('left', +1), 'right' -> ('right', -1)."""
    if isinstance(attack_from, (int, float)):
        return ("right", -1) if attack_from < 0 else ("left", 1)
    s = str(attack_from or "left").strip().lower()
    if s in ("right", "r", "rtl", "from_right", "-1", "leftward"):
        return ("right", -1)
    return ("left", 1)


def _norm_view(view: Any) -> str:
    """Normalize camera view to canonical `'side'`, `'3/4'`, or `'front'`."""
    s = str(view or "side").strip().lower().replace(" ", "_")
    if s in ("front", "frontal", "head_on", "head-on", "forward", "camera"):
        return "front"
    if s in ("3/4", "3-4", "3_4", "three_quarter", "three-quarter", "threequarter", "tq", "quarter"):
        return "3/4"
    return "side"


def _norm_style(style: Any) -> str:
    key = str(style or "divine_gold").strip().lower().replace("-", "_").replace(" ", "_")
    return key if key in _STYLE_PALETTES else "divine_gold"


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _smootherstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * u * (u * (6.0 * u - 15.0) + 10.0)


def _ease_in_out_cubic(u: float) -> float:
    u = _clamp01(u)
    if u < 0.5:
        return 4.0 * u * u * u
    t = -2.0 * u + 2.0
    return 1.0 - (t * t * t) * 0.5


def _ease_out_back(u: float, overshoot: float = 1.45) -> float:
    """Crisp strike-snap curve with controlled directional overshoot and settle."""
    u = _clamp01(u)
    t = u - 1.0
    c3 = overshoot + 1.0
    return 1.0 + c3 * t * t * t + overshoot * t * t


def _bell(p: float, peak: float = 0.5, width: float = 0.28) -> float:
    if width <= 1e-6:
        return 0.0
    z = (p - peak) / width
    return math.exp(-0.5 * z * z)


def _peak_spin_window(p: float, lo: float = 0.25, hi: float = 0.65) -> float:
    """Smooth `[0.0, 1.0]` envelope peaking across the blazing mid-spin band `0.25..0.65`."""
    p = _clamp01(p)
    ramp_in = _smoothstep((p - (lo - 0.10)) / 0.14)
    ramp_out = 1.0 - _smoothstep((p - (hi - 0.02)) / 0.14)
    return _clamp01(ramp_in * ramp_out)


def _whip_spin_progress(
    u: float,
    telegraph: float = 0.032,
    overshoot: float = 0.030,
) -> Tuple[float, float, float]:
    """Cinema-grade 3-beat angular velocity curve:
      1. Telegraphed ease-in coil (`0.00..0.22`): subtle reverse wind-up & slow build
      2. Blazing mid-spin whip (`0.22..0.72`): steep quintic acceleration peaking in `0.25..0.65`
      3. Crisp directional strike snap + damped overshoot settle (`0.72..1.00`): snaps past
         `1.0` by `overshoot` near `u ~ 0.82` and settles cleanly to exact `1.0` at `u = 1.0`.

    Returns `(progress, norm_omega, snap_pulse)`.
    """
    u = _clamp01(u)
    if u <= 0.0:
        return (0.0, 0.0, 0.0)
    if u >= 1.0:
        return (1.0, 0.0, 0.0)

    # 1. Telegraphed counter-coil (C1 smooth on 0..0.24)
    if u < 0.24:
        s_c = math.sin(math.pi * (u / 0.24))
        coil = -telegraph * s_c * s_c
    else:
        coil = 0.0

    # 2. Blazing quintic whip sweep compressed into 0.08..0.82 (2.53x peak angular velocity!)
    w = _clamp01((u - 0.08) / 0.74)
    base = _smootherstep(w)
    # Exact normalized derivative of smootherstep: 30*w^2*(1-w)^2 / 1.875
    norm_omega = _clamp01((30.0 * w * w * (1.0 - w) * (1.0 - w)) / 1.875)

    # 3. Crisp overshoot + damped settle (C1 smooth on 0.70..1.00, exact 0 at u=1.0)
    if u > 0.70:
        ts = (u - 0.70) / 0.30
        settle = overshoot * 2.35 * math.sin(math.pi * ts) * math.exp(-1.55 * ts) * (1.0 - ts)
    else:
        settle = 0.0

    snap_pulse = _clamp01(_bell(u, peak=0.80, width=0.085))
    return (base + coil + settle, norm_omega, snap_pulse)


def _hash01(idx: int, seed: int = 17) -> float:
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{v:.1f}"


_HEX_BG_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def _sanitize_bg(bg: Any, default: str = PARCHMENT) -> str:
    """Validate caller `bg` against XML injection, pure black/white, neon RGB, and cold cyan."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if any(ch in raw for ch in ('<', '>', '"', "'", '&', ';', '(', ')', '\n', '\r')):
        return default
    m = _HEX_BG_RE.match(raw)
    if not m:
        return default
    hex_body = m.group(1)
    if len(hex_body) == 3:
        hex_body = "".join(c * 2 for c in hex_body)
    r = int(hex_body[0:2], 16) / 255.0
    g = int(hex_body[2:4], 16) / 255.0
    b = int(hex_body[4:6], 16) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    # Reject pure/near-pure black
    if v < 0.08:
        return default
    # Reject pure/near-pure white
    if v > 0.99 and s < 0.02:
        return default
    # Reject cold cyan (175..205 deg, S > 0.55)
    if 175.0 <= h_deg <= 205.0 and s > 0.55:
        return default
    # Reject neon RGB (S > 0.92 & V > 0.95)
    if s > 0.92 and v > 0.95:
        return default
    return f"#{hex_body.lower()}"


def _quantize_on_twos(
    phase: Any,
    cadence_hz: float = ON_TWOS_HZ,
    duration_s: float = 1.0,
) -> Tuple[float, int]:
    """Quantize continuous phase onto a crisp 12 Hz on-twos smear cadence."""
    p = _sanitize_phase(phase, default=0.5)
    steps = max(2, int(round(max(1.0, _sanitize_float(cadence_hz, ON_TWOS_HZ)) * max(0.25, _sanitize_float(duration_s, 1.0)))))
    step_idx = min(steps, int(math.floor(p * steps + 1e-9)))
    snapped = _clamp01(step_idx / float(steps))
    return (snapped, step_idx)


def _face_clear_weight(
    wx: float,
    wy: float,
    face_center: Optional[Tuple[float, float]] = None,
    face_radius: float = 0.0,
) -> float:
    """Return smooth `[0.0, 1.0]` clearance factor keeping spin smears off both face AND tall crown/jata."""
    if face_center is None:
        return 1.0
    fr = _sanitize_float(face_radius, 0.0)
    if fr <= 1e-3:
        return 1.0
    fcx = _sanitize_float(face_center[0], 0.0)
    fcy = _sanitize_float(face_center[1], 0.0)
    # Dual-lobe head + tall crown/jata capsule: lower lobe protects face/eyes/chin,
    # upper lobe protects forehead + Shiva jata-mukuta / Durga kirita-mukuta crown.
    dx_f = (wx - fcx) / (fr * 1.02)
    dy_f = (wy - (fcy + fr * 0.06)) / (fr * 1.04)
    dist_face = math.hypot(dx_f, dy_f)

    crown_cy = fcy - fr * 0.62
    dx_c = (wx - fcx) / (fr * 0.88)
    dy_c = (wy - crown_cy) / (fr * (FACE_CLEAR_CROWN_RATIO * 0.66))
    dist_crown = math.hypot(dx_c, dy_c)

    dist = min(dist_face, dist_crown)
    return _smoothstep((dist - 0.94) / 0.36)


def _tapered_arc_path(
    pts: List[Tuple[float, float]],
    max_hw: float = 18.0,
    tail_pow: float = 1.15,
    point_weights: Optional[List[float]] = None,
) -> str:
    """Build a closed tapered ribbon polygon along a polyline of `(x, y)` points."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        env = math.pow(u, tail_pow) * math.sin(math.pi * _clamp01(u * 0.92 + 0.06))
        wt = _clamp01(point_weights[i]) if (point_weights is not None and i < len(point_weights)) else 1.0
        hw = max(0.0 if wt < 0.05 else 0.7, max_hw * env * wt)
        if i == 0:
            tx, ty = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            tx, ty = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
    ring = left_pts + list(reversed(right_pts))
    return (
        f"M{_fmt(ring[0][0])},{_fmt(ring[0][1])} "
        + " ".join(f"L{_fmt(px)},{_fmt(py)}" for px, py in ring[1:])
        + " Z"
    )


def _starburst_path(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 8,
    rot_deg: float = 0.0,
    seed: int = 7,
) -> str:
    pts: List[str] = []
    total = max(6, points * 2)
    base_rad = math.radians(rot_deg)
    for i in range(total):
        ang = base_rad + (2.0 * math.pi * i) / total
        r = r_outer * (0.86 + 0.24 * _hash01(i, seed)) if i % 2 == 0 else r_inner
        pts.append(f"{_fmt(cx + math.cos(ang) * r)},{_fmt(cy + math.sin(ang) * r)}")
    return "M" + " L".join(pts) + " Z"


# ---------------------------------------------------------------------------
# 1. CONTINUOUS 360-DEGREE KINEMATICS ENGINE: trident_360_state
# ---------------------------------------------------------------------------


def trident_360_state(
    move: str = "trishula_spin_360",
    phase: float = 0.5,
    attack_from: str = "left",
    view: str = "side",
) -> Dict[str, Any]:
    """Compute exact continuous 360-degree Trishula rotation & 3-view combat state.

    Upgraded in Kit v26.0.0 with cinema-grade 3-beat angular velocity:
      - Telegraphed ease-in anticipation coil
      - Blazing mid-spin whip (`0.25..0.65` peak angular velocity & metallic glint window)
      - Crisp directional strike snap + damped overshoot settle

    Parameters
    ----------
    move : str
        One of `TRIDENT_360_MOVES`.
    phase : float
        Normalized animation progress in `[0.0, 1.0]`.
    attack_from : str
        `"left"` (attacker on left attacking rightward, `direction = +1`) or
        `"right"` (attacker on right attacking leftward, `direction = -1`).
    view : str
        Camera perspective: `"side"` (default), `"3/4"` (also `"3-4"`, `"three_quarter"`),
        or `"front"`.

    Returns
    -------
    dict
        Continuous kinematics dictionary with all v25.0.0 fields preserved 100% plus
        v26.0.0 telemetry (`angular_velocity`, `glint_intensity`, `strike_snap`,
        `ribbon_trail_sweep_deg`).
    """
    mv = _norm_move(move)
    p = _sanitize_phase(phase, default=0.5)
    side_name, d = _norm_attack_from(attack_from)
    vw = _norm_view(view)

    peak_win = _peak_spin_window(p, 0.25, 0.65)
    angular_vel = 0.0
    strike_snap = 0.0

    if mv == "trishula_spin_360":
        prog, omega, snap_p = _whip_spin_progress(p, telegraph=0.034, overshoot=0.032)
        angle_deg = 360.0 * prog
        if p <= 0.0:
            angle_deg = 0.0
        elif p >= 1.0:
            angle_deg = 360.0
        angular_vel = omega
        strike_snap = snap_p
        rad = math.radians(angle_deg)
        coil_back = -18.0 * _bell(p, 0.11, 0.08)
        snap_fwd = 26.0 * snap_p
        grip_dx = d * (16.0 + 24.0 * math.sin(rad) + coil_back + snap_fwd)
        grip_dy = -14.0 - 19.0 * math.cos(rad) - 6.0 * omega
        thrust_ext = _clamp01(0.16 * omega + 0.28 * snap_p)
        spin_speed = _clamp01(0.14 + 0.86 * omega)
        spin_blur = _clamp01(0.10 + 0.86 * max(omega, 0.72 * peak_win))
        shock_int = _clamp01(0.28 * omega + 0.56 * snap_p)
        lean = d * (8.0 - 7.0 * _bell(p, 0.11, 0.08) + 12.0 * omega + 9.0 * snap_p)
        lunge_x = d * (-10.0 * _bell(p, 0.11, 0.08) + 26.0 * omega + 18.0 * snap_p)
        jump_y = -20.0 * omega - 6.0 * snap_p
        arm_u = -34.0 - 24.0 * math.sin(rad) - 10.0 * snap_p
        arm_f = -18.0 + 28.0 * math.cos(rad)
        off_u = 36.0
        off_f = 58.0
        def_recoil = d * (16.0 * omega + 24.0 * snap_p)
        def_lean = d * (8.0 * omega + 12.0 * snap_p)

    elif mv == "trishula_spin_to_thrust":
        if p < 0.56:
            # Beat 1 (0.00..0.16): telegraphed wind-up coil -> Beat 2 (0.16..0.56): blazing 360 whip
            # Carries peak rotational momentum straight into the 0.56 thrust snap (zero mid-spin stall!)
            u = p / 0.56
            coil = (-0.042 * (math.sin(math.pi * (u / 0.28)) ** 2)) if u < 0.28 else 0.0
            w = _clamp01((u - 0.10) / 0.90)
            # Ease-in whip that stays blazing fast right through u=1.0 into the thrust snap
            prog = (w * w * (1.65 - 0.65 * w)) + coil
            if p <= 0.0:
                prog = 0.0
            angle_deg = 360.0 * prog
            omega = _clamp01(math.sin(math.pi * _clamp01(w * 0.78)) * 0.85 + 0.25 * w * w)
            angular_vel = omega
            coil_u = _bell(u, 0.14, 0.09)
            thrust_ext = _clamp01(0.10 * (w * w))
            spin_speed = _clamp01(0.18 + 0.82 * omega)
            spin_blur = _clamp01(0.14 + 0.84 * omega)
            shock_int = _clamp01(0.24 * omega + 0.16 * u)
            strike_snap = 0.0
            grip_dx = d * (-26.0 * coil_u + 26.0 * _smootherstep(u))
            grip_dy = -22.0 * math.sin(math.pi * u) + 6.0 * coil_u
        elif p < 0.76:
            # Beat 3a: Crisp directional strike snap (360 -> 450 + snappy micro-overshoot)
            u = (p - 0.56) / 0.20
            e_snap = _ease_out_back(u, overshoot=1.35)
            e_sm = _smootherstep(u)
            angle_deg = 360.0 + 90.0 * _clamp(e_snap, 0.0, 1.07)
            thrust_ext = _clamp01(_lerp(0.10, 1.0, min(1.0, e_snap)))
            angular_vel = _clamp01(_lerp(0.92, 0.22, e_sm))
            spin_speed = _clamp01(_lerp(0.92, 0.26, e_sm))
            spin_blur = _clamp01(_lerp(0.78, 0.30, e_sm))
            strike_snap = _clamp01(math.sin(math.pi * _clamp01(u * 1.05)) * 0.65 + 0.35 * e_sm)
            shock_int = _clamp01(0.32 + 0.68 * min(1.0, e_snap))
            grip_dx = d * _lerp(26.0, 136.0, e_snap)
            grip_dy = _lerp(-6.0, 4.0, e_sm)
        else:
            # Beat 3b: Damped overshoot settle & spear recoil lock
            u = (p - 0.76) / 0.24
            e = _smootherstep(u)
            overshoot_ring = math.sin(math.pi * u) * math.exp(-2.2 * u)
            angle_deg = 450.0 + 5.0 * (1.0 - e) - 2.5 * overshoot_ring
            if p >= 1.0:
                angle_deg = 450.0
            thrust_ext = _clamp01(_lerp(1.0, 0.84, e) + 0.05 * overshoot_ring)
            angular_vel = _lerp(0.22, 0.04, e)
            spin_speed = _lerp(0.26, 0.08, e)
            spin_blur = _lerp(0.30, 0.12, e)
            strike_snap = _lerp(0.88, 0.15, e)
            shock_int = _lerp(1.0, 0.44, e)
            grip_dx = d * (_lerp(136.0, 106.0, e) + 8.0 * overshoot_ring)
            grip_dy = _lerp(4.0, 10.0, e)

        coil_body = _bell(p, 0.08, 0.06)
        lean = d * (8.0 - 10.0 * coil_body + 20.0 * thrust_ext + 4.0 * strike_snap)
        lunge_x = d * (-16.0 * coil_body + 74.0 * thrust_ext + 10.0 * strike_snap)
        jump_y = -14.0 * _bell(p, 0.54, 0.20)
        arm_u = _lerp(-36.0, -76.0, thrust_ext)
        arm_f = _lerp(-22.0, -6.0, thrust_ext)
        off_u = 42.0
        off_f = 64.0
        def_recoil = d * (48.0 * _clamp01(thrust_ext * 1.08) + 8.0 * strike_snap)
        def_lean = d * (22.0 * thrust_ext + 4.0 * strike_snap)

    elif mv == "trishula_side_sweep":
        prog, omega, snap_p = _whip_spin_progress(p, telegraph=0.038, overshoot=0.036)
        angle_deg = 360.0 * prog
        if p <= 0.0:
            angle_deg = 0.0
        elif p >= 1.0:
            angle_deg = 360.0
        angular_vel = omega
        strike_snap = snap_p
        rad = math.radians(angle_deg)
        coil_back = _bell(p, 0.12, 0.08)
        sweep_peak = _clamp01(0.75 * omega + 0.55 * snap_p)
        grip_dx = d * (-34.0 * coil_back - 18.0 * math.cos(math.pi * p) + 92.0 * sweep_peak)
        grip_dy = -34.0 * math.cos(rad) + 18.0 * sweep_peak
        thrust_ext = _clamp01(0.76 * sweep_peak + 0.18 * snap_p)
        spin_speed = _clamp01(0.18 + 0.82 * omega)
        spin_blur = _clamp01(0.14 + 0.84 * max(omega, 0.70 * peak_win))
        shock_int = _clamp01(0.68 * omega + 0.88 * snap_p)
        lean = d * (-10.0 * coil_back + 26.0 * sweep_peak + 6.0 * snap_p)
        lunge_x = d * (-14.0 * coil_back + 62.0 * sweep_peak + 12.0 * snap_p)
        jump_y = -18.0 * sweep_peak
        arm_u = -24.0 - 50.0 * sweep_peak
        arm_f = 12.0 - 30.0 * sweep_peak
        off_u = 46.0
        off_f = 52.0
        def_recoil = d * (38.0 * sweep_peak + 14.0 * snap_p)
        def_lean = d * (18.0 * sweep_peak + 6.0 * snap_p)

    else:  # trishula_overhead_whirl
        prog, omega, snap_p = _whip_spin_progress(p, telegraph=0.024, overshoot=0.022)
        angle_deg = 720.0 * prog
        if p <= 0.0:
            angle_deg = 0.0
        elif p >= 1.0:
            angle_deg = 720.0
        angular_vel = omega
        cleave_raw = _clamp01((p - 0.70) / 0.22)
        cleave = _ease_out_back(cleave_raw, overshoot=1.10) if p > 0.70 else 0.0
        cleave_clamped = _clamp01(cleave)
        strike_snap = _clamp01(max(snap_p, _bell(p, 0.84, 0.09)))
        rad = math.radians(angle_deg)
        whirl_peak = _clamp01(max(omega, _bell(p, 0.48, 0.24)))
        grip_dx = d * (24.0 * math.sin(rad) + 70.0 * cleave_clamped + 10.0 * strike_snap)
        grip_dy = -104.0 * (1.0 - 0.48 * cleave_clamped) - 10.0 * math.cos(rad)
        thrust_ext = _clamp01(0.72 * cleave_clamped + 0.20 * whirl_peak)
        spin_speed = _clamp01(0.24 + 0.76 * whirl_peak)
        spin_blur = _clamp01(0.20 + 0.80 * max(whirl_peak, 0.75 * peak_win))
        shock_int = _clamp01(0.52 * whirl_peak + 0.62 * cleave_clamped + 0.24 * strike_snap)
        lean = d * (6.0 + 20.0 * cleave_clamped + 5.0 * strike_snap)
        lunge_x = d * (48.0 * cleave_clamped + 16.0 * whirl_peak + 10.0 * strike_snap)
        jump_y = -34.0 * whirl_peak
        arm_u = -114.0 + 48.0 * cleave_clamped
        arm_f = -24.0 + 16.0 * cleave_clamped
        off_u = 34.0
        off_f = 62.0
        def_recoil = d * (24.0 * whirl_peak + 34.0 * cleave_clamped)
        def_lean = d * (12.0 * whirl_peak + 14.0 * cleave_clamped)

    # Metallic prong glint intensity peaks sharply during mid-spin whip (0.25..0.65)
    glint_intensity = _clamp01(peak_win * (0.55 + 0.45 * angular_vel) + 0.28 * strike_snap)
    # Dynamic orbiting crimson damaru ribbon sweep arc (52 deg at rest -> 172 deg at peak whip)
    ribbon_trail_sweep_deg = 52.0 + 112.0 * _clamp01(0.65 * spin_speed + 0.35 * angular_vel) + 12.0 * strike_snap

    # View-specific 2.5D / frontal projection parameters
    foreshorten_x = 1.0
    foreshorten_y = 1.0
    plane_tilt_deg = 0.0
    depth_thrust_scale = 1.0
    is_frontal_thrust = False

    if vw == "3/4":
        foreshorten_x = 0.78
        foreshorten_y = 0.96
        plane_tilt_deg = -d * 14.0
        depth_thrust_scale = 1.0 + 0.26 * thrust_ext
        grip_dx = grip_dx * 0.84
        if mv == "trishula_overhead_whirl":
            grip_dy = grip_dy * 0.98 + 6.0 * thrust_ext
        else:
            grip_dy = grip_dy * 0.92 + 14.0 * thrust_ext
        lean = lean * 0.80
        lunge_x = lunge_x * 0.82
        def_recoil = def_recoil * 0.82
        def_lean = def_lean * 0.82
    elif vw == "front":
        rad_f = math.radians(angle_deg)
        foreshorten_x = 1.0
        foreshorten_y = 0.48 if (mv == "trishula_overhead_whirl" and p <= 0.74) else 1.0
        plane_tilt_deg = 0.0
        is_frontal_thrust = (
            (mv == "trishula_spin_to_thrust" and thrust_ext > 0.28)
            or (mv == "trishula_overhead_whirl" and p > 0.76)
        )
        depth_thrust_scale = 1.0 + (0.50 * thrust_ext if is_frontal_thrust else 0.14 * thrust_ext)
        if is_frontal_thrust:
            grip_dx = d * _lerp(24.0, 4.0, thrust_ext)
            grip_dy = _lerp(-18.0, 6.0, thrust_ext)
        elif mv == "trishula_overhead_whirl":
            grip_dx = d * 16.0 * math.sin(rad_f)
            grip_dy = -74.0 - 10.0 * math.cos(rad_f)
        elif mv == "trishula_side_sweep":
            sweep_peak_f = _clamp01(0.75 * angular_vel + 0.55 * strike_snap)
            grip_dx = d * (-36.0 * math.cos(math.pi * p) + 28.0 * sweep_peak_f)
            grip_dy = -12.0 + 18.0 * math.sin(rad_f)
        else:
            grip_dx = d * (10.0 + 14.0 * math.sin(rad_f))
            grip_dy = -16.0 - 14.0 * math.cos(rad_f)
        lean = d * (4.0 + 6.0 * spin_speed)
        lunge_x = d * (12.0 * thrust_ext)
        def_recoil = d * 16.0 * shock_int
        def_lean = d * 8.0 * shock_int

    screen_angle_deg = d * angle_deg

    # Hip-leads-shoulder bilateral strike torque: hips initiate ~8% ahead of shoulders
    # (back foot plants -> pelvis drives forward -> torso whips -> wrist snaps Trishula).
    hip_lead_p = _clamp01(p + 0.08 * _bell(p, 0.48, 0.34))
    hip_coil = _bell(p, 0.10, 0.075)
    shoulder_coil = _bell(p, 0.15, 0.085)
    coil_wt = _bell(p, 0.12, 0.08)

    hip_drive = _clamp01(0.68 * thrust_ext + 0.40 * spin_speed + 0.40 * strike_snap + 0.16 * _bell(hip_lead_p, 0.60, 0.22))
    shoulder_drive = _clamp01(0.62 * thrust_ext + 0.36 * spin_speed + 0.38 * strike_snap)
    drive_wt = _clamp01(0.64 * thrust_ext + 0.38 * spin_speed + 0.36 * strike_snap)

    hip_torque_deg = round(d * (-16.0 * hip_coil + 30.0 * hip_drive + 8.0 * strike_snap), 2)
    shoulder_torque_deg = round(d * (-11.0 * shoulder_coil + 24.0 * shoulder_drive + 6.0 * strike_snap), 2)
    torso_twist_deg = round(hip_torque_deg - shoulder_torque_deg, 2)

    on_twos_phase, on_twos_step = _quantize_on_twos(p, cadence_hz=ON_TWOS_HZ)

    # Apply subtle hip-leads-shoulder kinematic amplification into torso lean & lunge
    lean = lean + (torso_twist_deg * (0.14 if vw == "front" else 0.26))
    lunge_x = lunge_x + d * (6.5 * (hip_drive - hip_coil) * (0.35 if vw == "front" else 1.0))

    stance_shift = round(_clamp(hip_drive - 0.72 * hip_coil, -1.0, 1.0), 4)
    footwork_torque = round(_clamp(d * (0.76 * hip_drive - 0.58 * hip_coil + 0.26 * strike_snap), -1.0, 1.0), 4)
    # Stepped martial lunge stride: wider planted base, deeper lead-knee bend, grounded hip weight
    stride_scale = 0.78 if vw == "front" else (0.96 if vw == "3/4" else 1.08)
    lead_thigh = (35.0 + 30.0 * hip_drive - 15.0 * hip_coil) * stride_scale
    lead_shin = (-27.0 - 23.0 * hip_drive + 11.0 * hip_coil) * stride_scale
    trail_thigh = (-31.0 - 27.0 * hip_drive + 13.0 * hip_coil) * stride_scale
    trail_shin = (23.0 + 21.0 * hip_drive - 10.0 * hip_coil) * stride_scale
    stance_drop_y = round(9.5 * hip_drive + 5.0 * hip_coil, 2)

    attacker_pose: Dict[str, Any] = {
        "lean": round(lean, 2),
        "lunge_x": round(lunge_x, 2),
        "jump_y": round(jump_y * 0.34 + stance_drop_y * 0.48, 2),  # Grounded martial weight-shift & hip drop
        "arms": {
            "L": {"upper": round(off_u, 2), "fore": round(off_f, 2)},
            "R": {"upper": round(arm_u, 2), "fore": round(arm_f, 2)},
        },
        "legs": {
            "L": {"thigh": round(lead_thigh, 2), "shin": round(lead_shin, 2)},
            "R": {"thigh": round(trail_thigh, 2), "shin": round(trail_shin, 2)},
        },
        "cloth_sway": round(-d * (9.5 + 9.2 * spin_speed + 4.5 * strike_snap) - torso_twist_deg * 0.22, 2),
        "pallu_sway": round(-d * (11.5 + 9.6 * spin_speed + 5.0 * strike_snap) - torso_twist_deg * 0.28, 2),
        "expression": "fierce",
    }

    defender_pose: Dict[str, Any] = {
        "lean": round(def_lean, 2),
        "recoil_x": round(def_recoil, 2),
        "jump_y": round(-8.0 * shock_int, 2),
        "arms": {
            "L": {"upper": -48.0, "fore": -56.0},
            "R": {"upper": -34.0, "fore": -42.0},
        },
        "legs": {
            "L": {"thigh": 20.0, "shin": -16.0},
            "R": {"thigh": -26.0, "shin": 22.0},
        },
        "cloth_sway": round(d * (6.0 + 8.0 * shock_int), 2),
        "pallu_sway": round(d * (8.0 + 8.0 * shock_int), 2),
        "expression": "shocked" if shock_int > 0.55 else "fierce",
    }

    return {
        "move": mv,
        "phase": round(p, 4),
        "attack_from": side_name,
        "direction": d,
        "view": vw,
        "angle_deg": round(angle_deg, 3),
        "screen_angle_deg": round(screen_angle_deg, 3),
        "grip_offset": (round(grip_dx, 2), round(grip_dy, 2)),
        "grip_dx": round(grip_dx, 2),
        "grip_dy": round(grip_dy, 2),
        "thrust_extension": round(thrust_ext, 4),
        "spin_blur_opacity": round(spin_blur, 4),
        "spin_speed": round(spin_speed, 4),
        "shockwave_intensity": round(shock_int, 4),
        "angular_velocity": round(angular_vel, 4),
        "glint_intensity": round(glint_intensity, 4),
        "strike_snap": round(strike_snap, 4),
        "ribbon_trail_sweep_deg": round(ribbon_trail_sweep_deg, 2),
        "foreshorten_x": round(foreshorten_x, 4),
        "foreshorten_y": round(foreshorten_y, 4),
        "plane_tilt_deg": round(plane_tilt_deg, 2),
        "depth_thrust_scale": round(depth_thrust_scale, 4),
        "is_frontal_thrust": is_frontal_thrust,
        "stance_shift": stance_shift,
        "footwork_torque": footwork_torque,
        "stance_drop_y": stance_drop_y,
        "hip_torque_deg": hip_torque_deg,
        "shoulder_torque_deg": shoulder_torque_deg,
        "torso_twist_deg": torso_twist_deg,
        "on_twos_phase": round(on_twos_phase, 4),
        "on_twos_step": on_twos_step,
        "attacker_pose": attacker_pose,
        "defender_pose": defender_pose,
    }


# ---------------------------------------------------------------------------
# 2. GRIP-CENTERED 2.5D WARM-CRAYON TRISHULA & 360 FX: render_trident_360_fx
# ---------------------------------------------------------------------------


def _damaru_ribbons_svg(
    x0: float,
    y0: float,
    tang_x: float,
    tang_y: float,
    sc: float,
    phase: float,
    speed: float,
    direction: int,
    pal: Dict[str, str],
    gx: Optional[float] = None,
    gy: Optional[float] = None,
    body_deg: float = 0.0,
    orbit_sweep_deg: float = 115.0,
    rx_mult: float = 1.0,
    ry_mult: float = 1.0,
    plane_tilt_deg: float = 0.0,
    is_orbital: bool = False,
) -> str:
    """Dynamic spinning crimson-and-gold Damaru silk ribbon trail.

    When `is_orbital=True` (all rotating Trishula states), the crimson silk ribbons
    orbit smoothly in a centrifugal arc behind the rotating Trishula head, matching
    2.5D `"3/4"` elliptical tilt and `"front"` circular/overhead planes. During
    foreshortened frontal thrusts (`is_orbital=False`), the ribbons whip outward in a
    curved wake trailing the collar.
    """
    spd = _clamp01(speed)
    parts = ['<g class="t360-damaru-ribbons" pointer-events="none">']

    if is_orbital and gx is not None and gy is not None:
        # Exact local Damaru collar offset (13.5, -118.0) -> polar radius & angular offset
        r_dam = math.hypot(13.5, 118.0) * sc
        dam_ang_off = math.degrees(math.atan2(13.5, 118.0))
        head_ang_deg = body_deg + dam_ang_off
        tilt_rad = math.radians(plane_tilt_deg)
        ct, st_t = math.cos(tilt_rad), math.sin(tilt_rad)

        def _orbit_pt(ang_deg: float, radius: float) -> Tuple[float, float]:
            a = math.radians(ang_deg)
            lx = radius * math.sin(a) * rx_mult
            ly = -radius * math.cos(a) * ry_mult
            return (gx + lx * ct - ly * st_t, gy + lx * st_t + ly * ct)

        # Exact anchor-lock to the physical Damaru waist (x0, y0) so 3/4 projection never detaches
        o0_x, o0_y = _orbit_pt(head_ang_deg, r_dam)
        lock_dx, lock_dy = x0 - o0_x, y0 - o0_y
        k_x, k_y = x0, y0

        # Primary rich crimson ribbon + secondary golden-edged crimson companion ribbon
        specs = (
            (VERMILION, GOLD_LIGHT, CRIMSON_DEEP, orbit_sweep_deg, 1.00, 0.16, 8.5, 0.0, 6.8),
            (pal["ribbon_a"], BUTTER_CREAM, CRIMSON_DEEP, orbit_sweep_deg * 0.78, 0.95, 0.09, 6.5, 1.65, 4.9),
        )
        for idx, (col, zari, shade, sweep, r_fac, cent_flare, wave_amp, ph_off, max_hw) in enumerate(specs):
            steps = 22
            pts: List[Tuple[float, float]] = []
            for i in range(steps):
                u = i / float(steps - 1)
                # Trail smoothly backward opposite to spin direction
                ang = head_ang_deg - direction * sweep * u
                flutter = math.sin(u * 6.8 - phase * 12.0 + ph_off) * (wave_amp * (0.12 + 0.92 * u)) * sc * min(1.0, u * 4.0)
                # Centrifugal outward flare grows smoothly with spin speed
                r_cur = r_dam * (_lerp(1.0, r_fac, min(1.0, u * 3.0)) + cent_flare * (u ** 1.25) * (0.35 + 0.65 * spd)) + flutter
                ox, oy = _orbit_pt(ang, r_cur)
                decay = (1.0 - u) * (1.0 - u)
                pts.append((ox + lock_dx * decay, oy + lock_dy * decay))

            # Soft outer silk motion-wake glow behind the crimson ribbon during fast spin
            if idx == 0 and spd > 0.25:
                d_wake = _tapered_arc_path(pts, max_hw=(max_hw * 1.55) * sc, tail_pow=0.55)
                parts.append(
                    f'<path d="{d_wake}" fill="{VERMILION}" fill-opacity="{0.24 * spd:.3f}" stroke="none"/>'
                )

            d_path = _tapered_arc_path(pts, max_hw=max_hw * sc, tail_pow=0.42)
            parts.append(
                f'<path d="{d_path}" fill="{col}" stroke="{INK}" '
                f'stroke-width="{max(1.2, 2.0 * sc):.1f}" stroke-linejoin="round"/>'
            )
            spine = f"M{_fmt(pts[0][0])},{_fmt(pts[0][1])} " + " ".join(
                f"L{_fmt(qx)},{_fmt(qy)}" for qx, qy in pts[1:]
            )
            parts.append(
                f'<path d="{spine}" fill="none" stroke="{zari}" '
                f'stroke-width="{max(0.9, 1.5 * sc):.1f}" stroke-linecap="round" opacity="0.90"/>'
            )
            # Subtle inner shadow fold along the trailing half of the crimson ribbon
            fold_pts = pts[4:]
            fold_d = f"M{_fmt(fold_pts[0][0])},{_fmt(fold_pts[0][1])} " + " ".join(
                f"L{_fmt(qx)},{_fmt(qy)}" for qx, qy in fold_pts[1:]
            )
            parts.append(
                f'<path d="{fold_d}" fill="none" stroke="{shade}" '
                f'stroke-width="{max(0.8, 1.2 * sc):.1f}" stroke-linecap="round" opacity="0.52"/>'
            )
            # Gilded tassel bead at the ribbon tail
            tx, ty = pts[-1]
            parts.append(
                f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty)}" r="{_fmt((3.0 if idx == 0 else 2.4) * sc)}" '
                f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
            )

        # Crimson silk knot tied cleanly around the Damaru waist
        parts.append(
            f'<circle cx="{_fmt(k_x)}" cy="{_fmt(k_y)}" r="{_fmt(3.4 * sc)}" '
            f'fill="{VERMILION}" stroke="{INK}" stroke-width="{max(1.0, 1.5 * sc):.1f}"/>'
        )
        parts.append("</g>")
        return "\n".join(parts)

    # Fallback / frontal-thrust wake mode: twin curved crimson-and-gold ribbons
    ln_n = math.hypot(tang_x, tang_y) or 1.0
    dx, dy = tang_x / ln_n, tang_y / ln_n
    px, py = -dy, dx
    specs_lin = (
        (VERMILION, GOLD_LIGHT, 92.0, 15.0, 0.0, 6.6),
        (pal["ribbon_b"], BUTTER_CREAM, 72.0, 11.5, 1.55, 4.8),
    )
    for idx, (col, edge, base_len, amp, ph_off, max_hw) in enumerate(specs_lin):
        rlen = (base_len + 40.0 * spd) * sc
        pts = []
        for i in range(13):
            u = i / 12.0
            wave = math.sin(u * 5.8 - phase * 10.5 + ph_off) * (amp * (0.22 + 0.95 * u)) * sc
            curl = direction * (u * u) * 30.0 * sc * (1.0 if idx == 0 else -0.58)
            qx = x0 + dx * (rlen * u) + px * (wave + curl + (idx - 0.5) * 6.5 * sc * u)
            qy = y0 + dy * (rlen * u) + py * (wave + curl + (idx - 0.5) * 6.5 * sc * u)
            pts.append((qx, qy))
        d_path = _tapered_arc_path(pts, max_hw=max_hw * sc, tail_pow=0.45)
        parts.append(
            f'<path d="{d_path}" fill="{col}" stroke="{INK}" '
            f'stroke-width="{max(1.2, 2.0 * sc):.1f}" stroke-linejoin="round"/>'
        )
        spine = f"M{_fmt(pts[0][0])},{_fmt(pts[0][1])} " + " ".join(
            f"L{_fmt(qx)},{_fmt(qy)}" for qx, qy in pts[1:]
        )
        parts.append(
            f'<path d="{spine}" fill="none" stroke="{edge}" '
            f'stroke-width="{max(0.9, 1.5 * sc):.1f}" stroke-linecap="round" opacity="0.88"/>'
        )
        tx, ty = pts[-1]
        parts.append(
            f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty)}" r="{_fmt(2.8 * sc)}" '
            f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{max(1.0, 1.4 * sc):.1f}"/>'
        )
    parts.append("</g>")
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

def _spin_blur_arcs_svg(
    cx: float,
    cy: float,
    screen_angle_deg: float,
    direction: int,
    blur_opacity: float,
    sc: float,
    pal: Dict[str, str],
    tag: str,
    rx_mult: float = 1.0,
    ry_mult: float = 1.0,
    plane_tilt_deg: float = 0.0,
    propeller_boost: bool = False,
    glint_intensity: float = 0.0,
    strike_snap: float = 0.0,
    face_clear_center: Optional[Tuple[float, float]] = None,
    face_clear_radius: float = 0.0,
    phase: float = 0.5,
) -> str:
    """Crisp 12 Hz on-twos wrist-centered warm-crayon prong smear crescents, kept clear of face & crown."""
    screen_angle_deg = _sanitize_float(screen_angle_deg, 0.0)
    op = _clamp01(_sanitize_float(blur_opacity, 0.0))
    if op <= 0.03:
        return ""
    gl = _clamp01(_sanitize_float(glint_intensity, 0.0))
    snap = _clamp01(_sanitize_float(strike_snap, 0.0))
    r_tip = (224.0 if propeller_boost else 214.0) * sc
    r_butt = (176.0 if propeller_boost else 168.0) * sc

    use_plane_xform = (
        abs(rx_mult - 1.0) > 1e-3
        or abs(ry_mult - 1.0) > 1e-3
        or abs(plane_tilt_deg) > 1e-3
    )
    tilt_rad = math.radians(plane_tilt_deg)
    ct, st_t = math.cos(tilt_rad), math.sin(tilt_rad)

    def _to_world(lx: float, ly: float) -> Tuple[float, float]:
        if not use_plane_xform:
            return (lx, ly)
        sx_l = lx * rx_mult
        sy_l = ly * ry_mult
        return (cx + sx_l * ct - sy_l * st_t, cy + sx_l * st_t + sy_l * ct)

    if use_plane_xform:
        outer_open = (
            f'<g class="t360-spin-blur" opacity="{op:.3f}" pointer-events="none" '
            f'transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({plane_tilt_deg:.2f}) '
            f'scale({rx_mult:.3f} {ry_mult:.3f})">'
        )
        lcx, lcy = 0.0, 0.0
    else:
        outer_open = f'<g class="t360-spin-blur" opacity="{op:.3f}" pointer-events="none">'
        lcx, lcy = cx, cy

    has_face_clear = face_clear_center is not None and _sanitize_float(face_clear_radius, 0.0) > 1.0
    _twos_p, twos_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    # Subtle 12 Hz on-twos smear cadence modulation (crisp anime smear pulse every 2 frames @ 24fps)
    twos_pulse = 0.94 + 0.12 * _hash01(twos_step, 19)
    twos_deg_jitter = (direction * 3.5) * (_hash01(twos_step, 29) - 0.5)
    halo_boost = 1.0 + 0.24 * gl
    parts = [outer_open]
    if not has_face_clear:
        parts.extend([
            f'<defs>',
            f'<radialGradient id="{tag}_halo" cx="50%" cy="50%" r="50%">',
            f'<stop offset="56%" stop-color="{pal["smear_outer"]}" stop-opacity="0"/>',
            f'<stop offset="78%" stop-color="{pal["smear_outer"]}" stop-opacity="{min(0.28, (0.20 if propeller_boost else 0.16) * halo_boost):.3f}"/>',
            f'<stop offset="90%" stop-color="{pal["smear_mid"]}" stop-opacity="{min(0.46, (0.36 if propeller_boost else 0.28) * halo_boost):.3f}"/>',
            f'<stop offset="96%" stop-color="{pal["smear_core"]}" stop-opacity="{min(0.54, (0.44 if propeller_boost else 0.36) * halo_boost):.3f}"/>',
            f'<stop offset="100%" stop-color="{pal["smear_outer"]}" stop-opacity="0"/>',
            f'</radialGradient>',
            f'</defs>',
            f'<circle cx="{_fmt(lcx)}" cy="{_fmt(lcy)}" r="{_fmt(r_tip * 1.07)}" fill="url(#{tag}_halo)"/>',
        ])

    def _smear_crescent(
        radius: float, head_deg: float, sweep_deg: float, max_hw: float, col: str, a_op: float, tail_pow: float = 1.22
    ) -> str:
        steps = 28
        pts: List[Tuple[float, float]] = []
        wts: List[float] = []
        for i in range(steps):
            u = i / float(steps - 1)
            ang_deg = head_deg - direction * sweep_deg * (1.0 - u)
            a = math.radians(ang_deg)
            px = lcx + radius * math.sin(a)
            py = lcy - radius * math.cos(a)
            pts.append((px, py))
            if has_face_clear:
                wx, wy = _to_world(px, py)
                wts.append(_face_clear_weight(wx, wy, face_clear_center, face_clear_radius))
            else:
                wts.append(1.0)
        # Split cleanly into visible sub-arcs wherever face clearance notches to 0
        if has_face_clear and min(wts) < 0.08:
            segs: List[str] = []
            cur_pts: List[Tuple[float, float]] = []
            cur_wts: List[float] = []
            for p_xy, wt in zip(pts, wts):
                if wt >= 0.06:
                    cur_pts.append(p_xy)
                    cur_wts.append(wt)
                else:
                    if len(cur_pts) >= 3:
                        d_seg = _tapered_arc_path(cur_pts, max_hw=max_hw, tail_pow=tail_pow, point_weights=cur_wts)
                        segs.append(f'<path d="{d_seg}" fill="{col}" fill-opacity="{a_op:.3f}" stroke="none"/>')
                    cur_pts, cur_wts = [], []
            if len(cur_pts) >= 3:
                d_seg = _tapered_arc_path(cur_pts, max_hw=max_hw, tail_pow=tail_pow, point_weights=cur_wts)
                segs.append(f'<path d="{d_seg}" fill="{col}" fill-opacity="{a_op:.3f}" stroke="none"/>')
            return "\n".join(segs)
        d_path = _tapered_arc_path(pts, max_hw=max_hw, tail_pow=tail_pow, point_weights=wts if has_face_clear else None)
        return f'<path d="{d_path}" fill="{col}" fill-opacity="{a_op:.3f}" stroke="none"/>'

    def _clear_ring_arcs(radius: float, col_r: str, sw: float, r_op: float, rot_deg: float) -> str:
        """Render a crisp wrist-centered segmented ring arc that stays clear of the deity's face."""
        if not has_face_clear:
            return (
                f'<circle cx="{_fmt(lcx)}" cy="{_fmt(lcy)}" r="{_fmt(radius)}" fill="none" '
                f'stroke="{col_r}" stroke-width="{_fmt(sw)}" stroke-opacity="{min(0.92, r_op):.3f}" '
                f'stroke-dasharray="{_fmt(54.0 * sc)} {_fmt(20.0 * sc)} {_fmt(26.0 * sc)} {_fmt(18.0 * sc)}" '
                f'stroke-linecap="round" transform="rotate({_fmt(rot_deg)} {_fmt(lcx)} {_fmt(lcy)})"/>'
            )
        steps = 48
        segs_out: List[str] = []
        cur: List[Tuple[float, float]] = []
        for i in range(steps + 1):
            ang_deg = rot_deg + (360.0 * i) / steps
            a = math.radians(ang_deg)
            px = lcx + radius * math.sin(a)
            py = lcy - radius * math.cos(a)
            wx, wy = _to_world(px, py)
            if _face_clear_weight(wx, wy, face_clear_center, face_clear_radius) >= 0.45:
                cur.append((px, py))
            else:
                if len(cur) >= 3:
                    d_s = f"M{_fmt(cur[0][0])},{_fmt(cur[0][1])} " + " ".join(f"L{_fmt(qx)},{_fmt(qy)}" for qx, qy in cur[1:])
                    segs_out.append(
                        f'<path d="{d_s}" fill="none" stroke="{col_r}" stroke-width="{_fmt(sw)}" '
                        f'stroke-opacity="{min(0.90, r_op):.3f}" stroke-dasharray="{_fmt(48.0 * sc)} {_fmt(18.0 * sc)}" '
                        f'stroke-linecap="round"/>'
                    )
                cur = []
        if len(cur) >= 3:
            d_s = f"M{_fmt(cur[0][0])},{_fmt(cur[0][1])} " + " ".join(f"L{_fmt(qx)},{_fmt(qy)}" for qx, qy in cur[1:])
            segs_out.append(
                f'<path d="{d_s}" fill="none" stroke="{col_r}" stroke-width="{_fmt(sw)}" '
                f'stroke-opacity="{min(0.90, r_op):.3f}" stroke-dasharray="{_fmt(48.0 * sc)} {_fmt(18.0 * sc)}" '
                f'stroke-linecap="round"/>'
            )
        return "\n".join(segs_out)

    sweep_boost = (22.0 if propeller_boost else 0.0) + 26.0 * gl
    hw_boost = (1.12 if propeller_boost else 1.0) * (1.0 + 0.16 * gl) * twos_pulse
    smear_head = screen_angle_deg + twos_deg_jitter

    # When face clearance is active, emit a soft face-cleared warm-gold annular rim aura instead of a full circle
    if has_face_clear:
        parts.append(_smear_crescent(r_tip * 0.99, smear_head + direction * 18.0, 290.0, 26.0 * sc * hw_boost, pal["smear_outer"], 0.16 * halo_boost, tail_pow=0.65))
        parts.append(_smear_crescent(r_tip * 0.95, smear_head + direction * 10.0, 240.0, 18.0 * sc * hw_boost, pal["smear_mid"], 0.22 * halo_boost, tail_pow=0.75))

    # Crisper 12 Hz on-twos tapered warm-gold & vermilion prong-tip smear crescents (razor leading edge, feathered tail)
    parts.append(_smear_crescent(r_tip * 1.03, smear_head + direction * 2.5, 152.0 + sweep_boost, 15.0 * sc * hw_boost, VERMILION, 0.60, tail_pow=1.28))
    parts.append(_smear_crescent(r_tip * 0.98, smear_head, 142.0 + sweep_boost, 18.8 * sc * hw_boost, EMBER_VERMILION if pal["smear_outer"] == SAFFRON else pal["smear_outer"], 0.74, tail_pow=1.24))
    parts.append(_smear_crescent(r_tip * 0.93, smear_head, 118.0 + sweep_boost, 13.0 * sc * hw_boost, GOLD_BRIGHT, 0.88, tail_pow=1.20))
    parts.append(_smear_crescent(r_tip * 0.88, smear_head, 82.0 + sweep_boost * 0.65, 6.6 * sc * hw_boost, pal["smear_core"], 0.94, tail_pow=1.18))
    # Warm-crayon dry-brush tooth micro-crescent stepped on 12 Hz twos
    parts.append(_smear_crescent(r_tip * 1.05, smear_head - direction * (6.0 + 5.0 * (twos_step % 3)), 96.0 + sweep_boost * 0.55, 3.6 * sc * hw_boost, UMBER_INK, 0.34, tail_pow=1.35))

    # Secondary concentric inner vermilion & warm-gold prong-shoulder smear bands during blazing peak spin
    if gl > 0.10:
        parts.append(_smear_crescent(r_tip * 0.79, screen_angle_deg - direction * 5.0, 114.0 + 32.0 * gl, 8.8 * sc * gl, VERMILION, 0.46 * gl, tail_pow=1.25))
        parts.append(_smear_crescent(r_tip * 0.73, screen_angle_deg - direction * 9.0, 102.0 + 30.0 * gl, 7.6 * sc * gl, GOLD_LIGHT, 0.64 * gl, tail_pow=1.22))

    # Opposite butt-spike counter-smear (180 deg opposite) in layered vermilion & warm gold
    butt_deg = screen_angle_deg + 180.0
    parts.append(_smear_crescent(r_butt * 0.99, butt_deg, 128.0 + sweep_boost * 0.80, 11.2 * sc * hw_boost, VERMILION, 0.48, tail_pow=1.25))
    parts.append(_smear_crescent(r_butt * 0.93, butt_deg, 112.0 + sweep_boost * 0.75, 12.6 * sc * hw_boost, pal["smear_outer"], 0.64, tail_pow=1.22))
    parts.append(_smear_crescent(r_butt * 0.88, butt_deg, 84.0 + sweep_boost * 0.60, 7.0 * sc * hw_boost, pal["smear_mid"], 0.76, tail_pow=1.18))

    # Crisp wrist-centered concentric gold & vermilion speed rings (face-clear segmented)
    ring_specs = (
        (1.06, VERMILION, 2.5, 0.48 + 0.26 * gl, 0.78),
        (1.00, GOLD_LIGHT, 2.8, 0.60 + 0.24 * gl, 0.92),
        (0.91, TEMPLE_GOLD, 2.0, 0.46 + 0.26 * gl, 1.08),
        (0.78, EMBER_VERMILION if gl > 0.22 else pal["smear_mid"], 2.1, 0.38 + 0.26 * gl, 1.18),
    )
    for r_fac, col_r, sw, r_op, rot_mult in ring_specs:
        parts.append(_clear_ring_arcs(r_tip * r_fac, col_r, sw * sc, r_op, screen_angle_deg * rot_mult))

    # Crisp warm-crayon outer ink-accent arc during peak whip or directional strike snap
    if gl > 0.25 or snap > 0.25:
        accent_op = min(0.55, 0.28 * gl + 0.35 * snap)
        parts.append(_clear_ring_arcs(r_tip * 1.01, UMBER_INK, 1.5 * sc, accent_op, screen_angle_deg * 0.92))

    # Orbiting golden/ember sparks along the 360 rim (skipping face-clear zone)
    spark_count = 16 if (propeller_boost or gl > 0.4) else 12
    for i in range(spark_count):
        ang = math.radians(screen_angle_deg - direction * (i * (360.0 / spark_count) + 8.0))
        rr = r_tip * (0.84 + 0.24 * _hash01(i, 41))
        sx = lcx + rr * math.sin(ang)
        sy = lcy - rr * math.cos(ang)
        if has_face_clear:
            wx, wy = _to_world(sx, sy)
            if _face_clear_weight(wx, wy, face_clear_center, face_clear_radius) < 0.45:
                continue
        col = pal["spark_a"] if i % 2 == 0 else pal["spark_b"]
        sz = (3.4 + 3.0 * _hash01(i, 53)) * sc * (1.0 + 0.22 * gl)
        if i % 3 == 0:
            parts.append(
                f'<path d="{_starburst_path(sx, sy, sz * 2.2, sz * 0.72, points=4, rot_deg=i * 22.0, seed=i + 3)}" '
                f'fill="{col}" stroke="{INK}" stroke-width="{max(0.7, 1.0 * sc):.1f}" opacity="0.92"/>'
            )
        else:
            parts.append(
                f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sz)}" '
                f'fill="{col}" opacity="0.88"/>'
            )

    parts.append("</g>")
    return "\n".join(parts)




def _prong_tip_sparks_svg(
    gx: float,
    gy: float,
    body_deg: float,
    direction: int,
    spin_speed: float,
    sc: float,
    pal: Dict[str, str],
    rx_mult: float = 1.0,
    ry_mult: float = 1.0,
    plane_tilt_deg: float = 0.0,
    phase: float = 0.5,
    face_clear_center: Optional[Tuple[float, float]] = None,
    face_clear_radius: float = 0.0,
) -> str:
    """Trailing warm-gold & vermilion ember sparks and curved micro-streaks off all three Trishula prongs."""
    spd = _clamp01(spin_speed)
    if spd <= 0.06:
        return ""
    tilt_rad = math.radians(plane_tilt_deg)
    ct, st_t = math.cos(tilt_rad), math.sin(tilt_rad)

    def _orbit_pt(ang_deg: float, radius: float) -> Tuple[float, float]:
        a = math.radians(ang_deg)
        lx = radius * math.sin(a) * rx_mult
        ly = -radius * math.cos(a) * ry_mult
        return (gx + lx * ct - ly * st_t, gy + lx * st_t + ly * ct)

    # Exact local polar coords of the 3 prong tips: center (0,-226), left (-38.5,-208), right (+38.5,-208)
    prong_specs = (
        (0.0, 226.0 * sc, 56.0 + 62.0 * spd, 1.00, 11),
        (-10.49, 211.5 * sc, 42.0 + 48.0 * spd, 0.78, 23),
        (10.49, 211.5 * sc, 42.0 + 48.0 * spd, 0.78, 37),
    )

    parts = [f'<g class="t360-prong-sparks" opacity="{min(0.96, 0.35 + 0.65 * spd):.3f}" pointer-events="none">']
    for ang_off, r_prong, sweep, wt, seed in prong_specs:
        head_ang = body_deg + ang_off
        # Tapered curved spark wake trailing behind each prong tip (face-clear attenuated)
        wake_pts: List[Tuple[float, float]] = []
        wake_wts: List[float] = []
        for k in range(11):
            u = k / 10.0
            a_k = head_ang - direction * sweep * u
            r_k = r_prong * (1.0 + 0.055 * u)
            wx, wy = _orbit_pt(a_k, r_k)
            wake_pts.append((wx, wy))
            wake_wts.append(_face_clear_weight(wx, wy, face_clear_center, face_clear_radius))
        if max(wake_wts) > 0.12:
            d_wake = _tapered_arc_path(
                wake_pts, max_hw=(4.8 * wt * (0.55 + 0.45 * spd)) * sc, tail_pow=0.65, point_weights=wake_wts
            )
            parts.append(
                f'<path d="{d_wake}" fill="{VERMILION if seed != 11 else GOLD_LIGHT}" '
                f'fill-opacity="{0.64 * wt:.3f}" stroke="none"/>'
            )
        # 5 trailing glowing ember sparks peeling off each prong tip
        for j in range(5):
            u = (j + 0.45) / 5.4
            _, _tw_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
            jitter_r = (0.96 + 0.14 * _hash01(j + _tw_step, seed))
            a_s = head_ang - direction * (sweep * u * (0.92 + 0.25 * _hash01(j, seed + 5)))
            sx, sy = _orbit_pt(a_s, r_prong * jitter_r)
            if _face_clear_weight(sx, sy, face_clear_center, face_clear_radius) < 0.45:
                continue
            sz = (3.8 - 0.55 * j) * sc * wt * (0.75 + 0.35 * spd)
            col = WARM_CREAM if j == 0 else (GOLD_LIGHT if j % 2 == 1 else VERMILION)
            if j in (0, 2):
                parts.append(
                    f'<path d="{_starburst_path(sx, sy, sz * 2.1, sz * 0.58, points=4, rot_deg=j * 28.0 + phase * 90.0, seed=seed + j)}" '
                    f'fill="{col}" stroke="{EMBER_VERMILION}" stroke-width="{max(0.6, 0.9 * sc):.1f}" opacity="0.92"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sz)}" fill="{col}" opacity="0.88"/>'
                )
    parts.append("</g>")
    return "\n".join(parts)


def _directional_shockwave_svg(
    cx: float,
    cy: float,
    screen_angle_deg: float,
    direction: int,
    move: str,
    shock_int: float,
    thrust_ext: float,
    sc: float,
    pal: Dict[str, str],
    tag: str,
    view: str = "side",
    strike_snap: float = 0.0,
) -> str:
    """Sharp bilateral directional thrust shockwave cones, 3/4 angled cones, or front concentric rings."""
    screen_angle_deg = _sanitize_float(screen_angle_deg, 0.0)
    inten = _clamp01(shock_int)
    if inten <= 0.08:
        return ""

    vw = _norm_view(view)
    snap = _clamp01(strike_snap)
    parts = [f'<g class="t360-shockwave" opacity="{inten:.3f}" pointer-events="none">']

    # --- FRONT VIEW: Concentric shockwave rings + radial lance lines ---
    if vw == "front":
        if (move == "trishula_spin_to_thrust" and thrust_ext > 0.25) or move == "trishula_overhead_whirl":
            parts.append(
                f'<defs>'
                f'<radialGradient id="{tag}_frad" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.78"/>'
                f'<stop offset="42%" stop-color="{pal["shock_b"]}" stop-opacity="0.38"/>'
                f'<stop offset="80%" stop-color="{pal["shock_a"]}" stop-opacity="0.18"/>'
                f'<stop offset="100%" stop-color="{pal["shock_a"]}" stop-opacity="0"/>'
                f'</radialGradient>'
                f'</defs>'
                f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt((178.0 + 96.0 * thrust_ext) * sc)}" '
                f'fill="url(#{tag}_frad)"/>'
            )
            ring_specs = (
                (58.0 + 26.0 * thrust_ext, WARM_CREAM, 5.0, 0.95, ""),
                (108.0 + 46.0 * thrust_ext, pal["shock_b"], 4.0, 0.84, f"{_fmt(36 * sc)} {_fmt(12 * sc)}"),
                (162.0 + 64.0 * thrust_ext, pal["shock_a"], 3.0, 0.68, f"{_fmt(50 * sc)} {_fmt(16 * sc)}"),
                (218.0 + 82.0 * thrust_ext, pal["shock_a"], 2.2, 0.48, f"{_fmt(28 * sc)} {_fmt(16 * sc)}"),
            )
            for rr, col_r, sw, r_op, dash in ring_specs:
                dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
                parts.append(
                    f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(rr * sc)}" fill="none" '
                    f'stroke="{col_r}" stroke-width="{_fmt(sw * sc)}" opacity="{r_op:.2f}"{dash_attr}/>'
                )
            for j in range(18):
                ang = math.radians(j * 20.0 + 9.0)
                r0 = (52.0 + 22.0 * _hash01(j, 71)) * sc
                r1 = (182.0 + 112.0 * _hash01(j, 79)) * sc * (0.76 + 0.45 * thrust_ext + 0.14 * snap)
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
                x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
                parts.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{pal["shock_b"] if j % 2 == 0 else pal["shock_a"]}" '
                    f'stroke-width="{_fmt((2.8 - 0.3 * (j % 3)) * sc)}" stroke-linecap="round" opacity="0.80"/>'
                )
            parts.append(
                f'<path d="{_starburst_path(cx, cy, (56.0 + 28.0 * thrust_ext + 10.0 * snap) * sc, 16.0 * sc, points=8, rot_deg=18.0, seed=29)}" '
                f'fill="{WARM_CREAM}" stroke="{pal["shock_a"]}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.92"/>'
            )
        else:
            r_wave = 248.0 * sc
            arc_pts: List[Tuple[float, float]] = []
            center_deg = 90.0 * direction
            for i in range(19):
                u = i / 18.0
                a_deg = center_deg + direction * (-84.0 + 168.0 * u)
                a = math.radians(a_deg)
                arc_pts.append((cx + r_wave * math.sin(a), cy - r_wave * 0.72 * math.cos(a)))
            d_outer = _tapered_arc_path(arc_pts, max_hw=28.0 * sc * inten, tail_pow=0.90)
            d_inner = _tapered_arc_path(arc_pts, max_hw=12.5 * sc * inten, tail_pow=0.90)
            parts.append(
                f'<path d="{d_outer}" fill="{pal["shock_a"]}" fill-opacity="0.56" '
                f'stroke="{INK}" stroke-width="{max(1.2, 1.8 * sc):.1f}" stroke-opacity="0.44"/>'
            )
            parts.append(f'<path d="{d_inner}" fill="{pal["shock_b"]}" fill-opacity="0.88" stroke="none"/>')
        parts.append("</g>")
        return "\n".join(parts)

    # --- SIDE & 3/4 VIEWS ---
    rad = math.radians(screen_angle_deg)
    ux, uy = math.sin(rad), -math.cos(rad)
    tip_x = cx + ux * 226.0 * sc
    tip_y = cy + uy * 226.0 * sc

    if move == "trishula_spin_to_thrust" and thrust_ext > 0.22:
        fx = float(direction)
        diag_tilt = (direction * 16.0) if vw == "3/4" else 0.0
        apex_x = tip_x + fx * (42.0 + 14.0 * snap) * sc
        apex_y = tip_y + (10.0 * sc if vw == "3/4" else 0.0)
        cone_len = (182.0 + 88.0 * thrust_ext + 22.0 * snap) * sc
        cone_hw = (64.0 + 28.0 * thrust_ext) * sc

        # Symmetrical linear gradients aligned strictly to attack_from="left" (+1) or "right" (-1)
        x1_g = "0%" if direction > 0 else "100%"
        x2_g = "100%" if direction > 0 else "0%"
        parts.append(
            f'<defs>'
            f'<linearGradient id="{tag}_cone" x1="{x1_g}" y1="50%" x2="{x2_g}" y2="50%">'
            f'<stop offset="0%" stop-color="{pal["shock_a"]}" stop-opacity="0.05"/>'
            f'<stop offset="58%" stop-color="{pal["shock_a"]}" stop-opacity="0.48"/>'
            f'<stop offset="100%" stop-color="{pal["shock_b"]}" stop-opacity="0.88"/>'
            f'</linearGradient>'
            f'<linearGradient id="{tag}_cone_core" x1="{x1_g}" y1="50%" x2="{x2_g}" y2="50%">'
            f'<stop offset="0%" stop-color="{pal["shock_b"]}" stop-opacity="0.0"/>'
            f'<stop offset="55%" stop-color="{GOLD_LIGHT}" stop-opacity="0.58"/>'
            f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.94"/>'
            f'</linearGradient>'
            f'</defs>'
        )
        if abs(diag_tilt) > 1e-3:
            parts.append(f'<g transform="rotate({diag_tilt:.2f} {_fmt(tip_x)} {_fmt(tip_y)})">')

        # 1. Outer sharp Mach shockwave cone
        bx = apex_x - fx * cone_len
        parts.append(
            f'<path d="M{_fmt(apex_x)},{_fmt(apex_y)} '
            f'Q{_fmt(apex_x - fx * cone_len * 0.44)},{_fmt(apex_y - cone_hw * 0.72)} {_fmt(bx)},{_fmt(apex_y - cone_hw)} '
            f'L{_fmt(bx + fx * 38 * sc)},{_fmt(apex_y)} '
            f'L{_fmt(bx)},{_fmt(apex_y + cone_hw)} '
            f'Q{_fmt(apex_x - fx * cone_len * 0.44)},{_fmt(apex_y + cone_hw * 0.72)} {_fmt(apex_x)},{_fmt(apex_y)} Z" '
            f'fill="url(#{tag}_cone)" stroke="{pal["shock_b"]}" stroke-width="{_fmt(2.4 * sc)}" stroke-opacity="0.80"/>'
        )

        # 2. Inner razor-sharp butter-cream core Mach cone
        core_len = cone_len * 0.72
        core_hw = cone_hw * 0.48
        cbx = apex_x - fx * core_len
        parts.append(
            f'<path d="M{_fmt(apex_x)},{_fmt(apex_y)} '
            f'L{_fmt(cbx)},{_fmt(apex_y - core_hw)} '
            f'L{_fmt(cbx + fx * 26 * sc)},{_fmt(apex_y)} '
            f'L{_fmt(cbx)},{_fmt(apex_y + core_hw)} Z" '
            f'fill="url(#{tag}_cone_core)" stroke="{WARM_CREAM}" stroke-width="{_fmt(1.4 * sc)}" stroke-opacity="0.82"/>'
        )

        # 3. Swept-back sharp chevron Mach barbs flanking the leading cone edge
        for barb_off, barb_span, barb_w in ((18.0, 74.0, 2.8), (64.0, 96.0, 2.2)):
            bx_tip = apex_x - fx * barb_off * sc
            bx_tail = bx_tip - fx * (54.0 * sc)
            parts.append(
                f'<path d="M{_fmt(bx_tail)},{_fmt(apex_y - barb_span * sc)} '
                f'L{_fmt(bx_tip)},{_fmt(apex_y)} '
                f'L{_fmt(bx_tail)},{_fmt(apex_y + barb_span * sc)}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(barb_w * sc)}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
            )

        # 4. Crisp spear-tip starburst impact flash
        parts.append(
            f'<path d="{_starburst_path(tip_x + fx * 6.0 * sc, tip_y, (46.0 * thrust_ext + 14.0 * snap) * sc, 15.0 * sc * thrust_ext, points=8, rot_deg=14.0, seed=19)}" '
            f'fill="{WARM_CREAM}" stroke="{pal["shock_a"]}" stroke-width="{_fmt(2.0 * sc)}" opacity="0.94"/>'
        )

        # 5. 3 concentric perspective shock-rings along the thrust axis (wider in 3/4 for 2.5D depth)
        rx_boost = 1.45 if vw == "3/4" else 1.0
        for idx, (dist, ry, rx, sw) in enumerate((
            (22.0, 44.0, 12.5 * rx_boost, 4.4),
            (78.0, 66.0, 18.0 * rx_boost, 3.4),
            (138.0, 86.0, 22.5 * rx_boost, 2.4),
        )):
            rx_c = tip_x - fx * dist * sc
            col_r = pal["shock_b"] if idx == 0 else pal["shock_a"]
            parts.append(
                f'<ellipse cx="{_fmt(rx_c)}" cy="{_fmt(apex_y)}" '
                f'rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" fill="none" '
                f'stroke="{col_r}" stroke-width="{_fmt(sw * sc)}" '
                f'stroke-dasharray="{_fmt(26 * sc)} {_fmt(10 * sc)}" opacity="{0.88 - idx * 0.20:.2f}"/>'
            )

        # 6. Sharp bilateral horizontal speed streaks
        for j in range(8):
            ly = apex_y + (j - 3.5) * 21.0 * sc
            lx0 = apex_x - fx * (32.0 + 28.0 * _hash01(j, 31)) * sc
            lx1 = lx0 - fx * (104.0 + 62.0 * _hash01(j, 37)) * sc
            parts.append(
                f'<line x1="{_fmt(lx0)}" y1="{_fmt(ly)}" x2="{_fmt(lx1)}" y2="{_fmt(ly)}" '
                f'stroke="{WARM_CREAM if j in (3, 4) else (pal["shock_b"] if j % 2 == 0 else pal["shock_a"])}" '
                f'stroke-width="{_fmt((2.8 - 0.3 * (j % 3)) * sc)}" stroke-linecap="round" opacity="0.80"/>'
            )
        if abs(diag_tilt) > 1e-3:
            parts.append("</g>")
    else:
        # Bilateral sweep / overhead cleave shockwave crescent oriented toward `direction`
        r_wave = 252.0 * sc
        arc_pts = []
        center_deg = 90.0 * direction
        x_sq = 0.80 if vw == "3/4" else 1.0
        for i in range(19):
            u = i / 18.0
            a_deg = center_deg + direction * (-72.0 + 144.0 * u)
            a = math.radians(a_deg)
            arc_pts.append((cx + r_wave * x_sq * math.sin(a), cy - r_wave * math.cos(a)))
        d_outer = _tapered_arc_path(arc_pts, max_hw=(26.0 + 6.0 * snap) * sc * inten, tail_pow=0.92)
        d_inner = _tapered_arc_path(arc_pts, max_hw=(12.0 + 3.0 * snap) * sc * inten, tail_pow=0.92)
        parts.append(
            f'<path d="{d_outer}" fill="{pal["shock_a"]}" fill-opacity="0.56" '
            f'stroke="{INK}" stroke-width="{max(1.2, 1.8 * sc):.1f}" stroke-opacity="0.46"/>'
        )
        parts.append(f'<path d="{d_inner}" fill="{pal["shock_b"]}" fill-opacity="0.88" stroke="none"/>')
        # Leading razor-gold edge flash on strike snap
        if snap > 0.15:
            lead_x, lead_y = arc_pts[-3]
            parts.append(
                f'<path d="{_starburst_path(lead_x, lead_y, 26.0 * sc * snap, 8.0 * sc * snap, points=4, rot_deg=22.0, seed=43)}" '
                f'fill="{WARM_CREAM}" stroke="{pal["shock_a"]}" stroke-width="{_fmt(1.6 * sc)}" opacity="{0.90 * snap:.3f}"/>'
            )

    parts.append("</g>")
    return "\n".join(parts)


def _ornate_trishula_body_svg(
    cx: float,
    cy: float,
    screen_angle_deg: float,
    sc: float,
    pal: Dict[str, str],
    glow: float,
    tag: str,
    glint: float = 0.0,
    phase: float = 0.5,
) -> str:
    """Grip-centered ornate 2.5D warm-crayon Trishula with peak-spin metallic prong glint sweep.

    Local coordinates before `scale(sc)` and `rotate(screen_angle_deg)`:
      - Grip center at `(0, 0)` (exact pivot for smooth 360-degree rotation!)
      - Central prong tip at `(0, -225)`
      - Butt-spike tip at `(0, +178)`
      - Tied Damaru drum at `(+13.5, -118)`
    """
    screen_angle_deg = _sanitize_float(screen_angle_deg, 0.0)
    gl = _clamp01(glint)
    parts = [
        f'<g class="t360-trishula-body" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'rotate({screen_angle_deg:.2f}) scale({sc:.4f})" pointer-events="none">'
    ]

    defs_items: List[str] = []
    if glow > 0.05:
        defs_items.append(
            f'<radialGradient id="{tag}_pglow" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="{0.82 * glow:.3f}"/>'
            f'<stop offset="45%" stop-color="{pal["smear_mid"]}" stop-opacity="{0.42 * glow:.3f}"/>'
            f'<stop offset="100%" stop-color="{pal["smear_outer"]}" stop-opacity="0"/>'
            f'</radialGradient>'
        )

    # Metallic prong glint sweep gradient traveling from collar to tip during peak spin (0.25..0.65)
    sweep_u = _clamp01((phase - 0.22) / 0.46)
    glint_y_pct = _lerp(92.0, 8.0, sweep_u)
    if gl > 0.06:
        defs_items.append(
            f'<linearGradient id="{tag}_glint" x1="0%" y1="100%" x2="18%" y2="0%">'
            f'<stop offset="{max(0.0, glint_y_pct - 24.0):.1f}%" stop-color="{WARM_CREAM}" stop-opacity="0"/>'
            f'<stop offset="{glint_y_pct:.1f}%" stop-color="{SOLAR_HALO}" stop-opacity="{0.92 * gl:.3f}"/>'
            f'<stop offset="{min(100.0, glint_y_pct + 20.0):.1f}%" stop-color="{WARM_CREAM}" stop-opacity="0"/>'
            f'</linearGradient>'
        )

    if defs_items:
        parts.append("<defs>\n" + "\n".join(defs_items) + "\n</defs>")

    if glow > 0.05:
        parts.append(f'<ellipse cx="0" cy="-176" rx="56" ry="66" fill="url(#{tag}_pglow)"/>')

    # 1. Hardwood shaft centered on grip (y = -140 .. +154)
    parts.append(
        f'<rect x="-5.2" y="-140" width="10.4" height="294" rx="4.2" fill="{WOOD_DARK}" '
        f'stroke="{INK}" stroke-width="3.2"/>'
        f'<line x1="-2.0" y1="-134" x2="-2.0" y2="148" stroke="{WOOD_HIGHLIGHT}" '
        f'stroke-width="2.0" opacity="0.72"/>'
    )
    # Chased-gold ferrules & grip wrapping
    for fy in (-98, -46, 0, 48, 102, 142):
        w_f = 14.0 if fy == 0 else 12.6
        h_f = 10.0 if fy == 0 else 7.2
        parts.append(
            f'<rect x="{_fmt(-w_f * 0.5)}" y="{_fmt(fy - h_f * 0.5)}" '
            f'width="{_fmt(w_f)}" height="{_fmt(h_f)}" rx="2.4" fill="{TEMPLE_GOLD}" '
            f'stroke="{INK}" stroke-width="2.1"/>'
            f'<line x1="{_fmt(-w_f * 0.34)}" y1="{_fmt(fy - 1.4)}" '
            f'x2="{_fmt(w_f * 0.34)}" y2="{_fmt(fy - 1.4)}" '
            f'stroke="{GOLD_LIGHT}" stroke-width="1.3" opacity="0.88"/>'
        )

    # 2. Gilded diamond butt-spike (y = +152 .. +178)
    parts.append(
        f'<path d="M-6.5,152 H6.5 L0,178 Z" fill="{TEMPLE_GOLD}" stroke="{INK}" '
        f'stroke-width="2.6" stroke-linejoin="round"/>'
        f'<line x1="-1.2" y1="156" x2="-0.5" y2="171" stroke="{GOLD_LIGHT}" stroke-width="1.3" opacity="0.9"/>'
    )

    # 3. Ornate golden crescent crossbar (-34 .. +34)
    parts.append(
        f'<path d="M-34,-172 Q-35,-138 0,-136 Q35,-138 34,-172" fill="none" stroke="{INK}" '
        f'stroke-width="12.0" stroke-linecap="round"/>'
        f'<path d="M-34,-172 Q-35,-138 0,-136 Q35,-138 34,-172" fill="none" stroke="{TEMPLE_GOLD}" '
        f'stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="M-31,-170 Q-31,-142 0,-140 Q31,-142 31,-170" fill="none" stroke="{GOLD_LIGHT}" '
        f'stroke-width="2.0" stroke-linecap="round" opacity="0.86"/>'
    )

    # 4. Left & right outer curved leaf prongs
    for sg in (-1, 1):
        px0 = sg * 34.0
        prong_d = (
            f'M{_fmt(px0 - 7.5)},-164 Q{_fmt(px0 - 11.0)},-188 {_fmt(px0 + sg * 4.5)},-208 '
            f'Q{_fmt(px0 + 11.0)},-188 {_fmt(px0 + 7.5)},-164 Z'
        )
        parts.append(
            f'<path d="{prong_d}" '
            f'fill="{pal["prong_fill"]}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(px0)},-166 L{_fmt(px0 + sg * 2.5)},-200" '
            f'stroke="{pal["prong_shade"]}" stroke-width="2.0"/>'
            f'<path d="M{_fmt(px0 - 3.6)},-169 Q{_fmt(px0 - 4.5)},-185 {_fmt(px0 + sg * 1.6)},-199" '
            f'fill="none" stroke="{pal["prong_edge"]}" stroke-width="1.6" opacity="0.88"/>'
        )
        if gl > 0.06:
            parts.append(f'<path d="{prong_d}" fill="url(#{tag}_glint)" stroke="none"/>')

    # 5. Tall central leaf prong (y = -140 .. -226)
    center_prong_d = "M-11.0,-140 Q-15.5,-184 0,-226 Q15.5,-184 11.0,-140 Z"
    parts.append(
        f'<path d="{center_prong_d}" '
        f'fill="{pal["prong_fill"]}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M0,-142 V-221 Q11.0,-184 8.0,-142 Z" fill="{pal["prong_shade"]}" opacity="0.40"/>'
        f'<line x1="0" y1="-145" x2="0" y2="-217" stroke="{GOLD_DEEP}" stroke-width="1.9"/>'
        f'<path d="M-6.0,-149 Q-7.8,-182 -1.0,-214" fill="none" stroke="{pal["prong_edge"]}" '
        f'stroke-width="2.0" opacity="0.92"/>'
    )
    if gl > 0.06:
        parts.append(f'<path d="{center_prong_d}" fill="url(#{tag}_glint)" stroke="none"/>')
        # Traveling metallic diamond glint flare riding up the central prong edge during 0.25..0.65
        gy_flare = _lerp(-154.0, -222.0, sweep_u)
        flare_r = 14.0 + 12.0 * gl
        parts.append(
            f'<path d="{_starburst_path(-1.5, gy_flare, flare_r, flare_r * 0.24, points=4, rot_deg=15.0 + 35.0 * sweep_u, seed=11)}" '
            f'fill="{WARM_CREAM}" stroke="{GOLD_LIGHT}" stroke-width="1.2" opacity="{0.94 * gl:.3f}"/>'
        )
        # Secondary outer prong glint spark
        parts.append(
            f'<path d="{_starburst_path(36.5, -203.0, flare_r * 0.58, flare_r * 0.16, points=4, rot_deg=30.0, seed=13)}" '
            f'fill="{SOLAR_HALO}" opacity="{0.82 * gl:.3f}"/>'
        )

    # 6. Chased lotus throat collar + crimson ruby cabochon
    parts.append(
        f'<path d="M-14.5,-144 H14.5 L11.5,-130 H-11.5 Z" fill="{TEMPLE_GOLD}" '
        f'stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-137" r="4.5" fill="{VERMILION}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="-1.3" cy="-138.3" r="1.4" fill="{WARM_CREAM}" opacity="0.92"/>'
    )

    # 7. Tied hourglass Damaru drum lashed just below the collar
    parts.append(
        f'<g transform="translate(13.5 -118) rotate(14)">'
        f'<path d="M-12.5,-11.5 Q-13.5,-4.0 -2.6,-1.1 L-2.6,1.1 Q-13.5,4.0 -12.5,11.5 '
        f'H12.5 Q13.5,4.0 2.6,1.1 L2.6,-1.1 Q13.5,-4.0 12.5,-11.5 Z" '
        f'fill="{DAMARU_TAN}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<ellipse cx="0" cy="-11.5" rx="12.5" ry="3.2" fill="{DAMARU_HEAD}" stroke="{INK}" stroke-width="1.8"/>'
        f'<ellipse cx="0" cy="11.5" rx="12.5" ry="3.2" fill="{DAMARU_HEAD}" stroke="{INK}" stroke-width="1.8"/>'
        f'<rect x="-4.2" y="-3.8" width="8.4" height="7.6" rx="2.0" fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<path d="M-9.0,-9.0 L9.0,9.0 M9.0,-9.0 L-9.0,9.0" stroke="{CRIMSON_DEEP}" stroke-width="1.3" opacity="0.78"/>'
        f'</g>'
    )

    parts.append("</g>")
    return "\n".join(parts)


def _frontal_thrust_trishula_svg(
    cx: float,
    cy: float,
    direction: int,
    thrust_ext: float,
    sc: float,
    pal: Dict[str, str],
    glow: float,
    tag: str,
    glint: float = 0.0,
) -> str:
    """Dramatic foreshortened head-on Trishula thrusting straight toward the viewer."""
    te = _clamp01(thrust_ext)
    gl = _clamp01(glint)
    zoom = sc * (0.95 + 0.48 * te)
    tilt = direction * 6.0 * (1.0 - 0.5 * te)
    parts = [
        f'<g class="t360-frontal-thrust" transform="translate({_fmt(cx)} {_fmt(cy)}) '
        f'rotate({tilt:.2f}) scale({zoom:.4f})" pointer-events="none">',
        f'<defs>',
        f'<radialGradient id="{tag}_ftglow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="{0.94 * glow:.3f}"/>',
        f'<stop offset="42%" stop-color="{pal["smear_mid"]}" stop-opacity="{0.54 * glow:.3f}"/>',
        f'<stop offset="80%" stop-color="{pal["smear_outer"]}" stop-opacity="{0.22 * glow:.3f}"/>',
        f'<stop offset="100%" stop-color="{pal["smear_outer"]}" stop-opacity="0"/>',
        f'</radialGradient>',
        f'</defs>',
        f'<circle cx="0" cy="0" r="122" fill="url(#{tag}_ftglow)"/>',
    ]

    # 1. Receding foreshortened shaft extending cleanly through the deity's closed palm grip
    # Exact local palm-grip center on the receding shaft: (-direction * 18.0, 64.0)
    shaft_dx = -direction * 22.0
    parts.append(
        f'<path d="M-11,12 L{_fmt(shaft_dx - 5.4)},82 L{_fmt(shaft_dx + 5.4)},82 L11,12 Z" '
        f'fill="{WOOD_DARK}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<line x1="-2.5" y1="16" x2="{_fmt(shaft_dx - 1.0)}" y2="76" '
        f'stroke="{WOOD_HIGHLIGHT}" stroke-width="2.2" opacity="0.72"/>'
    )

    # 2. Foreshortened Damaru drum tucked just behind the collar
    parts.append(
        f'<g transform="translate({_fmt(direction * 26.0)} 34) rotate({direction * 18}) scale(0.92)">'
        f'<path d="M-13,-12 Q-14,-4 -3,-1 L-3,1 Q-14,4 -13,12 H13 Q14,4 3,1 L3,-1 Q14,-4 13,-12 Z" '
        f'fill="{DAMARU_TAN}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<ellipse cx="0" cy="-12" rx="13" ry="3.6" fill="{DAMARU_HEAD}" stroke="{INK}" stroke-width="1.8"/>'
        f'<ellipse cx="0" cy="12" rx="13" ry="3.6" fill="{DAMARU_HEAD}" stroke="{INK}" stroke-width="1.8"/>'
        f'<rect x="-4.4" y="-4.0" width="8.8" height="8.0" rx="2.0" fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'</g>'
    )

    # 3. Wide foreshortened golden crescent crossbar arching toward the viewer
    parts.append(
        f'<path d="M-84,-6 Q-76,34 0,32 Q76,34 84,-6" fill="none" stroke="{INK}" '
        f'stroke-width="18.0" stroke-linecap="round"/>'
        f'<path d="M-84,-6 Q-76,34 0,32 Q76,34 84,-6" fill="none" stroke="{TEMPLE_GOLD}" '
        f'stroke-width="11.0" stroke-linecap="round"/>'
        f'<path d="M-78,-4 Q-70,28 0,26 Q70,28 78,-4" fill="none" stroke="{GOLD_LIGHT}" '
        f'stroke-width="3.2" stroke-linecap="round" opacity="0.90"/>'
    )

    # 4. Left & right foreshortened glowing outer prongs surging forward
    for sg in (-1, 1):
        ox = sg * 84.0
        parts.append(
            f'<path d="M{_fmt(ox - 14)},8 Q{_fmt(ox + sg * 18)},-26 {_fmt(ox + sg * 24)},-54 '
            f'Q{_fmt(ox - sg * 6)},-32 {_fmt(ox + 14)},8 Z" '
            f'fill="{pal["prong_fill"]}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(ox)},4 L{_fmt(ox + sg * 18)},-44" '
            f'stroke="{pal["prong_edge"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.92"/>'
            f'<circle cx="{_fmt(ox + sg * 21)}" cy="{_fmt(-48)}" r="6.8" '
            f'fill="{WARM_CREAM}" opacity="0.90"/>'
        )

    # 5. Chased lotus collar & ruby cabochon at the throat
    parts.append(
        f'<ellipse cx="0" cy="24" rx="24" ry="15" fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="0" cy="24" r="7.5" fill="{VERMILION}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-2.2" cy="21.8" r="2.2" fill="{WARM_CREAM}" opacity="0.94"/>'
    )

    # 6. Enlarged foreshortened central spear-prong surging straight at the camera!
    parts.append(
        f'<path d="M-24,18 Q-30,-24 0,-74 Q30,-24 24,18 Q0,28 -24,18 Z" '
        f'fill="{pal["prong_fill"]}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
        f'<path d="M0,22 L0,-68 Q22,-22 18,16 Z" fill="{pal["prong_shade"]}" opacity="0.42"/>'
        f'<path d="M-12,12 Q-14,-20 -2,-60" fill="none" stroke="{pal["prong_edge"]}" '
        f'stroke-width="3.6" stroke-linecap="round" opacity="0.94"/>'
        f'<line x1="0" y1="16" x2="0" y2="-66" stroke="{GOLD_DEEP}" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-64" r="11.0" fill="{WARM_CREAM}" opacity="0.95"/>'
        f'<circle cx="0" cy="-64" r="19.0" fill="{pal["smear_mid"]}" opacity="0.44"/>'
    )
    if gl > 0.08 or te > 0.45:
        star_s = 22.0 + 16.0 * max(gl, te)
        parts.append(
            f'<path d="{_starburst_path(0.0, -64.0, star_s, star_s * 0.24, points=4, rot_deg=12.0, seed=17)}" '
            f'fill="{SOLAR_HALO}" stroke="{GOLD_LIGHT}" stroke-width="1.4" opacity="0.92"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def render_trident_360_fx(
    move: str = "trishula_spin_360",
    phase: float = 0.5,
    cx: float = 640.0,
    cy: float = 360.0,
    attack_from: str = "left",
    scale: float = 1.0,
    style: str = "divine_gold",
    uid: Optional[str] = None,
    view: str = "side",
    exact_grip: Optional[Tuple[float, float]] = None,
    face_clear_center: Optional[Tuple[float, float]] = None,
    face_clear_radius: float = 0.0,
) -> str:
    """Render the grip-centered 360-degree rotating Trishula + motion-blur arcs + shockwave FX.

    Parameters
    ----------
    move : str
        One of `TRIDENT_360_MOVES`.
    phase : float
        Animation phase in `[0.0, 1.0]`.
    cx, cy : float
        Base grip anchor coordinates in canvas space.
    attack_from : str
        `"left"` (attacking rightward, `direction=+1`) or `"right"` (attacking leftward, `direction=-1`).
    scale : float
        Uniform scale multiplier (`1.0` = standard 1280x720 combat scale).
    style : str
        One of `TRIDENT_STYLES` (`"divine_gold"`, `"rudra_ember"`, `"shakti_crimson"`, `"celestial_steel"`).
    uid : str, optional
        Unique ID prefix for internal `<defs>` elements.
    view : str
        Camera perspective: `"side"` (default), `"3/4"` (`"3-4"`, `"three_quarter"`), or `"front"`.
    """
    vw = _norm_view(view)
    st = trident_360_state(move=move, phase=phase, attack_from=attack_from, view=vw)
    sc = _clamp(_sanitize_float(scale, 1.0), 0.12, 4.5)
    bx = _sanitize_float(cx, 640.0)
    by = _sanitize_float(cy, 360.0)
    pal = _STYLE_PALETTES[_norm_style(style)]
    tag = _clean_uid(uid, prefix="t360fx")

    d = int(st["direction"])
    screen_deg = float(st["screen_angle_deg"])
    if exact_grip is not None:
        gx = _sanitize_float(exact_grip[0], bx)
        gy = _sanitize_float(exact_grip[1], by)
    else:
        gx = bx + float(st["grip_dx"]) * sc
        gy = by + float(st["grip_dy"]) * sc
    thrust_ext = float(st["thrust_extension"])
    shock_int = float(st["shockwave_intensity"])
    glint_int = float(st["glint_intensity"])
    strike_snap = float(st["strike_snap"])
    ribbon_sweep = float(st["ribbon_trail_sweep_deg"])
    depth_sc = sc * float(st["depth_thrust_scale"])

    # In 3/4 view, add subtle diagonal tilt during thrust and depth modulation during spin
    if vw == "3/4":
        body_deg = screen_deg + (d * 14.0 * thrust_ext if st["move"] == "trishula_spin_to_thrust" else 0.0)
        rad_34 = math.radians(body_deg)
        body_sc = depth_sc * (0.94 + 0.09 * math.sin(rad_34 * d))
    else:
        body_deg = screen_deg
        body_sc = depth_sc

    # World-space Damaru ribbon anchor (local point (13.5, -118) rotated by body_deg)
    rad = math.radians(body_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dam_lx, dam_ly = 13.5 * body_sc, -118.0 * body_sc
    dam_x = gx + dam_lx * ca - dam_ly * sa
    dam_y = gy + dam_lx * sa + dam_ly * ca

    tang_x = -d * ca - 0.25 * math.sin(rad)
    tang_y = -d * sa + 0.25 * math.cos(rad)

    is_frontal_thrust = bool(st["is_frontal_thrust"])
    propeller_boost = vw == "front" and not is_frontal_thrust

    layers: List[str] = [
        f'<g id="{tag}" class="trident-360-fx" data-move="{st["move"]}" '
        f'data-attack-from="{st["attack_from"]}" data-view="{vw}">'
    ]

    # 1. Warm-crayon concentric golden smear rings & propeller halo
    layers.append(
        _spin_blur_arcs_svg(
            gx,
            gy,
            body_deg,
            d,
            float(st["spin_blur_opacity"]),
            sc * (1.06 if propeller_boost else 1.0),
            pal,
            tag=f"{tag}_sb",
            rx_mult=float(st["foreshorten_x"]),
            ry_mult=float(st["foreshorten_y"]),
            plane_tilt_deg=float(st["plane_tilt_deg"]),
            propeller_boost=propeller_boost,
            glint_intensity=glint_int,
            strike_snap=strike_snap,
            face_clear_center=face_clear_center,
            face_clear_radius=face_clear_radius,
            phase=float(st["phase"]),
        )
    )

    # 2. Dynamic spinning crimson Damaru silk ribbon trail + Trishula body
    sw_cx, sw_cy = gx, gy
    if is_frontal_thrust:
        # Exact inverse transform so local receding-shaft grip point (-d*18.0, +64.0)
        # lands at exact 0.0px error on the deity's palm (gx, gy)
        te_cl = _clamp01(thrust_ext)
        ft_zoom = sc * (0.95 + 0.48 * te_cl)
        ft_tilt_rad = math.radians(d * 6.0 * (1.0 - 0.5 * te_cl))
        c_ft, s_ft = math.cos(ft_tilt_rad), math.sin(ft_tilt_rad)
        glx, gly = -d * 18.0 * ft_zoom, 64.0 * ft_zoom
        if exact_grip is not None:
            ft_cx = gx - (glx * c_ft - gly * s_ft)
            ft_cy = gy - (glx * s_ft + gly * c_ft)
        else:
            ft_cx, ft_cy = gx, gy
        # Center frontal thrust shockwave & starburst on the surging collar/prong tip
        # rather than burying the deity's hand gripping the receding shaft
        sw_lx, sw_ly = 0.0, -34.0 * ft_zoom
        sw_cx = ft_cx + (sw_lx * c_ft - sw_ly * s_ft)
        sw_cy = ft_cy + (sw_lx * s_ft + sw_ly * c_ft)
        # Anchor Damaru ribbons directly to the foreshortened Damaru waist
        dam_ft_lx, dam_ft_ly = d * 26.0 * ft_zoom, 34.0 * ft_zoom
        dam_ft_x = ft_cx + (dam_ft_lx * c_ft - dam_ft_ly * s_ft)
        dam_ft_y = ft_cy + (dam_ft_lx * s_ft + dam_ft_ly * c_ft)
        layers.append(
            _damaru_ribbons_svg(
                dam_ft_x,
                dam_ft_y,
                -d * 0.85,
                0.52,
                sc * 1.05,
                float(st["phase"]),
                float(st["spin_speed"]) + 0.35,
                d,
                pal,
                is_orbital=False,
            )
        )
        layers.append(
            _frontal_thrust_trishula_svg(
                ft_cx,
                ft_cy,
                d,
                thrust_ext,
                sc,
                pal,
                glow=0.65 + 0.35 * shock_int,
                tag=f"{tag}_ft",
                glint=glint_int,
            )
        )
    else:
        # Orbital ribbon matches the exact 2.5D/frontal plane of the rotating Trishula head
        rib_rx = float(st["foreshorten_x"]) if vw == "3/4" else 1.0
        rib_ry = 0.62 if (vw == "front" and st["move"] == "trishula_overhead_whirl") else (
            float(st["foreshorten_y"]) if vw == "3/4" else 1.0
        )
        rib_tilt = float(st["plane_tilt_deg"]) if vw == "3/4" else 0.0
        layers.append(
            _damaru_ribbons_svg(
                dam_x,
                dam_y,
                tang_x,
                tang_y,
                body_sc,
                float(st["phase"]),
                float(st["spin_speed"]),
                d,
                pal,
                gx=gx,
                gy=gy,
                body_deg=body_deg,
                orbit_sweep_deg=ribbon_sweep,
                rx_mult=rib_rx,
                ry_mult=rib_ry,
                plane_tilt_deg=rib_tilt,
                is_orbital=True,
            )
        )
        if vw == "front" and st["move"] == "trishula_overhead_whirl":
            layers.append(
                f'<g transform="translate({_fmt(gx)} {_fmt(gy)}) scale(1.0 0.62) translate({_fmt(-gx)} {_fmt(-gy)})">'
            )
            layers.append(
                _ornate_trishula_body_svg(
                    gx,
                    gy,
                    body_deg,
                    body_sc,
                    pal,
                    glow=0.55 + 0.45 * shock_int,
                    tag=f"{tag}_bd",
                    glint=glint_int,
                    phase=float(st["phase"]),
                )
            )
            layers.append("</g>")
        else:
            layers.append(
                _ornate_trishula_body_svg(
                    gx,
                    gy,
                    body_deg,
                    body_sc,
                    pal,
                    glow=0.55 + 0.45 * shock_int,
                    tag=f"{tag}_bd",
                    glint=glint_int,
                    phase=float(st["phase"]),
                )
            )

    # 2b. Trailing warm-gold & vermilion ember sparks off all three Trishula prongs
    if not is_frontal_thrust:
        sp_rx = float(st["foreshorten_x"]) if vw == "3/4" else 1.0
        sp_ry = 0.62 if (vw == "front" and st["move"] == "trishula_overhead_whirl") else (
            float(st["foreshorten_y"]) if vw == "3/4" else 1.0
        )
        sp_tilt = float(st["plane_tilt_deg"]) if vw == "3/4" else 0.0
        layers.append(
            _prong_tip_sparks_svg(
                gx,
                gy,
                body_deg,
                d,
                float(st["spin_speed"]),
                body_sc,
                pal,
                rx_mult=sp_rx,
                ry_mult=sp_ry,
                plane_tilt_deg=sp_tilt,
                phase=float(st["phase"]),
                face_clear_center=face_clear_center,
                face_clear_radius=face_clear_radius,
            )
        )

    # 3. Sharp bilateral directional / diagonal / frontal concentric shockwaves
    layers.append(
        _directional_shockwave_svg(
            sw_cx,
            sw_cy,
            body_deg,
            d,
            st["move"],
            shock_int,
            thrust_ext,
            sc,
            pal,
            tag=f"{tag}_sw",
            view=vw,
            strike_snap=strike_snap,
        )
    )
    layers.append("</g>")
    return "\n".join(layers)


def _hand_grip_cap_svg(
    hx: float,
    hy: float,
    shaft_deg: float,
    skin_col: str,
    sc: float,
    spin_speed: float = 0.0,
    wrist_xy: Optional[Tuple[float, float]] = None,
    direction: int = 1,
) -> str:
    """Anatomical warm-crayon closed-fist finger-wrap & opposing thumb locked onto the Trishula shaft.

    In the shaft's local frame (`rotate(shaft_deg)`), the polearm shaft runs vertically along local Y
    (`x = -5.2..+5.2`), so the 4 curled fingers wrap HORIZONTALLY across local X and stack along
    local Y, while the opposing thumb curls across from the forearm/wrist side.
    """
    hx = _sanitize_float(hx, 640.0)
    hy = _sanitize_float(hy, 360.0)
    shaft_deg = _sanitize_float(shaft_deg, 0.0)
    sc = _clamp(_sanitize_float(sc, 1.0), 0.15, 3.5)
    spd = _clamp01(_sanitize_float(spin_speed, 0.0))
    d = 1 if int(_sanitize_float(direction, 1)) >= 0 else -1

    # Determine which local-X side the wrist approaches from so the thumb & palm heel align naturally
    thumb_side = -d
    wrist_bridge = ""
    if wrist_xy is not None:
        wx = _sanitize_float(wrist_xy[0], hx)
        wy = _sanitize_float(wrist_xy[1], hy)
        dx_w = wx - hx
        dy_w = wy - hy
        dist_w = math.hypot(dx_w, dy_w)
        rad_s = math.radians(-shaft_deg)
        c_s, s_s = math.cos(rad_s), math.sin(rad_s)
        wlx = dx_w * c_s - dy_w * s_s
        wly = dx_w * s_s + dy_w * c_s
        if abs(wlx) > 0.8:
            thumb_side = -1 if wlx < 0.0 else 1
        # Seamless skin-toned palm-heel bridge connecting wrist to the closed fingers (zero gap)
        if 1.5 <= dist_w <= 28.0 * sc:
            bw = 5.4 * sc
            px_n = -wly / max(dist_w, 1e-4)
            py_n = wlx / max(dist_w, 1e-4)
            # Bridge tapers slightly from wrist into palm-heel side of the shaft
            bx0, by0 = wlx * 0.82, wly * 0.82
            bx1, by1 = thumb_side * 4.5 * sc, _clamp(wly * 0.25, -5.0 * sc, 5.0 * sc)
            wrist_bridge = (
                f'<path d="M{_fmt(bx0 + px_n * bw)},{_fmt(by0 + py_n * bw)} '
                f'L{_fmt(bx1 + px_n * bw * 0.92)},{_fmt(by1 + py_n * bw * 0.92)} '
                f'L{_fmt(bx1 - px_n * bw * 0.92)},{_fmt(by1 - py_n * bw * 0.92)} '
                f'L{_fmt(bx0 - px_n * bw)},{_fmt(by0 - py_n * bw)} Z" '
                f'fill="{skin_col}" stroke="{INK}" stroke-width="{max(1.2, 1.9 * sc):.1f}" stroke-linejoin="round"/>'
            )

    sw_ink = max(1.3, 2.1 * sc)
    sw_crease = max(0.85, 1.35 * sc)
    fw = 16.4 * sc      # spans cleanly across the 10.4*sc shaft width with curled knuckle overhang
    fh = 4.7 * sc       # height of each curled finger pad along the shaft
    frx = 2.4 * sc

    pivot_ring = ""
    if spd > 0.45:
        pivot_ring = (
            f'<circle cx="0" cy="0" r="{_fmt(14.5 * sc)}" fill="none" '
            f'stroke="{GOLD_LIGHT}" stroke-width="{max(0.9, 1.5 * sc):.1f}" '
            f'stroke-dasharray="{_fmt(10.0 * sc)} {_fmt(8.0 * sc)}" '
            f'stroke-linecap="round" opacity="{0.38 * spd:.3f}"/>'
        )

    # 4 curled finger segments stacked along the shaft (y = -7.1, -2.4, +2.4, +7.1 * sc)
    finger_parts: List[str] = []
    for idx, (fy, w_fac) in enumerate(((-7.1, 0.94), (-2.4, 1.02), (2.4, 1.00), (7.1, 0.88))):
        f_w = fw * w_fac
        f_x = -f_w * 0.5
        f_y = fy * sc - fh * 0.5
        finger_parts.append(
            f'<rect x="{_fmt(f_x)}" y="{_fmt(f_y)}" width="{_fmt(f_w)}" height="{_fmt(fh)}" '
            f'rx="{_fmt(frx)}" fill="{skin_col}" stroke="{INK}" stroke-width="{sw_ink:.1f}" '
            f'stroke-linejoin="round"/>'
        )
        # Subtle knuckle highlight ridge on top-front of each curled finger
        finger_parts.append(
            f'<ellipse cx="{_fmt(-thumb_side * f_w * 0.16)}" cy="{_fmt(fy * sc - fh * 0.14)}" '
            f'rx="{_fmt(f_w * 0.24)}" ry="{_fmt(fh * 0.20)}" fill="{WARM_CREAM}" opacity="0.34"/>'
        )
        # Soft warm-plum underside fold crease separating each finger
        finger_parts.append(
            f'<line x1="{_fmt(f_x + 2.2 * sc)}" y1="{_fmt(fy * sc + fh * 0.34)}" '
            f'x2="{_fmt(f_x + f_w - 2.2 * sc)}" y2="{_fmt(fy * sc + fh * 0.34)}" '
            f'stroke="{PLUM_SHADOW}" stroke-width="{sw_crease:.1f}" stroke-linecap="round" opacity="0.40"/>'
        )

    # Opposing thumb curling over the upper two fingers from the wrist/palm-heel side
    ts = float(thumb_side)
    thumb_path = (
        f'M{_fmt(ts * 8.4 * sc)},{_fmt(-3.2 * sc)} '
        f'Q{_fmt(ts * 6.8 * sc)},{_fmt(-10.4 * sc)} {_fmt(-ts * 2.2 * sc)},{_fmt(-9.2 * sc)} '
        f'Q{_fmt(-ts * 5.6 * sc)},{_fmt(-8.2 * sc)} {_fmt(-ts * 4.4 * sc)},{_fmt(-4.8 * sc)} '
        f'Q{_fmt(-ts * 1.4 * sc)},{_fmt(-3.4 * sc)} {_fmt(ts * 4.8 * sc)},{_fmt(-4.4 * sc)} '
        f'Q{_fmt(ts * 7.6 * sc)},{_fmt(-1.8 * sc)} {_fmt(ts * 8.4 * sc)},{_fmt(-3.2 * sc)} Z'
    )
    thumb_svg = (
        f'<path d="{thumb_path}" fill="{skin_col}" stroke="{INK}" '
        f'stroke-width="{sw_ink:.1f}" stroke-linejoin="round"/>'
        f'<ellipse cx="{_fmt(-ts * 1.0 * sc)}" cy="{_fmt(-7.0 * sc)}" '
        f'rx="{_fmt(2.4 * sc)}" ry="{_fmt(1.2 * sc)}" fill="{WARM_CREAM}" opacity="0.36"/>'
    )

    return (
        f'<g class="t360-grip-cap" transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({shaft_deg:.1f})">'
        f'{pivot_ring}'
        f'{wrist_bridge}'
        f'{"".join(finger_parts)}'
        f'{thumb_svg}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 3. CHARACTER & ARENA HELPERS FOR STANDALONE 3-VIEW COMBAT FRAME
# ---------------------------------------------------------------------------


def _strip_static_trishula(char_obj: Any, view: str = "side") -> None:
    """Remove any static held trishula on the attacker so the dynamic 360 Trishula is unique."""
    vw = _norm_view(view)
    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    arm_method = "_arms_side" if vw == "side" else ("_arms_tq" if vw == "3/4" else "_arms")

    for fig in targets:
        arms = getattr(fig, "arms", None)
        if not isinstance(arms, (list, tuple)):
            continue
        changed = False
        for arm in arms:
            h = str(getattr(arm, "hold", "") or "").lower()
            if any(tok in h for tok in ("trishula", "trishul", "trisul", "trident")):
                arm.hold = None
                arm.hand = "fist"
                changed = True
        if changed:
            layers = getattr(fig, "layers", None)
            redraw_fn = getattr(fig, arm_method, None) or getattr(fig, "_arms_side", None)
            if isinstance(layers, dict) and callable(redraw_fn):
                for lk in ("arms_back", "arms", "hands"):
                    if lk in layers:
                        layers[lk] = []
                redraw_fn()


def _build_combat_character(
    canon_name: str,
    pose_dict: Dict[str, Any],
    facing: int,
    strip_trishula: bool,
    uid: str,
    view: str = "side",
) -> Any:
    """Instantiate a canon mythology character from `kit_registry` for any view (`side`, `3/4`, `front`)."""
    import kit_registry

    vw = _norm_view(view)
    fallback = "shiva" if strip_trishula else "mahisha"
    key = str(canon_name).strip() if canon_name is not None else ""
    try:
        builder = kit_registry.get_character(key or fallback)
    except (KeyError, ValueError, TypeError):
        builder = kit_registry.get_character(fallback)
    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    hook_pose = {k: v for k, v in pose_dict.items() if k not in ("lunge_x", "recoil_x", "l_hip", "r_hip")}
    call_kw: Dict[str, Any] = {}
    desired: Dict[str, Any] = {
        "uid": uid,
        "view": vw,
        "facing": facing,
        "hide_hand_weapon": "trishula" if strip_trishula else False,
        "pose_dict": hook_pose,
    }
    if "em" in params:
        desired["em"] = pose_dict.get("expression", "fierce")

    for k, v in desired.items():
        if k in params or has_varkw:
            call_kw[k] = v

    char_obj = builder(**call_kw)
    if strip_trishula:
        _strip_static_trishula(char_obj, view=vw)
    return char_obj


def _safe_place_character(
    char_obj: Any, x: float, y: float, scale: float = 1.0, flip: bool = False
) -> Any:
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


def _drape_flow_svg(
    canon_name: str,
    hip_x: float,
    hip_y: float,
    facing: int,
    speed: float,
    scale: float,
) -> str:
    """Subtle flowing warm-crayon dhoti/sari sash ribbon reacting to bilateral lunge."""
    key = str(canon_name or "").strip().lower()
    col_main, col_zari, col_shade = _CHAR_DRAPE_PALETTE.get(
        key, (SAFFRON, TEMPLE_GOLD, AMBER_DEEP)
    )
    fd = 1 if facing >= 0 else -1
    tlen = (78.0 + 42.0 * _clamp01(speed)) * scale
    x0, y0 = hip_x - fd * 10.0 * scale, hip_y
    x1 = x0 - fd * tlen * 0.55
    y1 = y0 + 10.0 * scale
    x2 = x0 - fd * tlen
    y2 = y0 - 12.0 * scale
    w0 = 15.0 * scale
    w2 = 7.0 * scale
    d_body = (
        f"M{_fmt(x0)},{_fmt(y0 - w0 * 0.5)} "
        f"Q{_fmt(x1)},{_fmt(y1 - w0 * 0.65)} {_fmt(x2)},{_fmt(y2 - w2 * 0.5)} "
        f"L{_fmt(x2 + fd * 6 * scale)},{_fmt(y2 + w2)} "
        f"Q{_fmt(x1)},{_fmt(y1 + w0 * 0.72)} {_fmt(x0)},{_fmt(y0 + w0 * 0.65)} Z"
    )
    return (
        f'<g class="t360-drape" pointer-events="none">'
        f'<path d="{d_body}" fill="{col_main}" stroke="{INK}" stroke-width="{max(1.4, 2.2 * scale):.1f}" stroke-linejoin="round"/>'
        f'<path d="M{_fmt(x0)},{_fmt(y0)} Q{_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)}" '
        f'fill="none" stroke="{col_zari}" stroke-width="{max(1.2, 2.0 * scale):.1f}" stroke-linecap="round" opacity="0.86"/>'
        f'<path d="M{_fmt(x0)},{_fmt(y0 + w0 * 0.35)} Q{_fmt(x1)},{_fmt(y1 + w0 * 0.4)} {_fmt(x2)},{_fmt(y2 + w2 * 0.5)}" '
        f'fill="none" stroke="{col_shade}" stroke-width="{max(1.0, 1.4 * scale):.1f}" opacity="0.58"/>'
        f'</g>'
    )


def _arena_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    ax: float,
    bx: Optional[float],
    direction: int,
    jump_a: float,
    jump_b: float,
    view: str = "side",
) -> str:
    """Warm storybook parchment combat backdrop with directional action rays and ground plane."""
    vw = _norm_view(view)
    bg = _sanitize_bg(bg, default=PARCHMENT)
    ground_y = h * (0.76 if vw == "front" else 0.79)
    bg_cx = 50 if vw == "front" else (50 - direction * 8)
    parts = [
        f'<defs>',
        f'<radialGradient id="{uid}_bg" cx="{_fmt(bg_cx)}%" cy="42%" r="74%">',
        f'<stop offset="0%" stop-color="{IVORY}"/>',
        f'<stop offset="58%" stop-color="{bg}"/>',
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>',
        f'</radialGradient>',
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{SANDSTONE}" stop-opacity="0.62"/>',
        f'<stop offset="50%" stop-color="{CLAY_GROUND}" stop-opacity="0.48"/>',
        f'<stop offset="100%" stop-color="{CLAY_SHADE}" stop-opacity="0.38"/>',
        f'</linearGradient>',
        f'</defs>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_bg)"/>',
    ]

    # Subtle radial action focus lines centered near the clash / deity midpoint
    fcx, fcy = w * 0.50, h * (0.46 if vw == "front" else 0.44)
    ray_count = 24 if vw == "front" else 18
    for i in range(ray_count):
        ang = math.radians(i * (360.0 / ray_count) + 7.0)
        r0 = min(w, h) * (0.26 if vw == "front" else 0.30 + 0.08 * _hash01(i, 61))
        r1 = max(w, h) * 0.78
        x0, y0 = fcx + math.cos(ang) * r0, fcy + math.sin(ang) * r0
        x1, y1 = fcx + math.cos(ang) * r1, fcy + math.sin(ang) * r1
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(1.8 + 1.2 * _hash01(i, 67))}" '
            f'stroke-linecap="round" opacity="{"0.34" if vw == "front" else "0.28"}"/>'
        )

    # Ground plane with warm-sepia crayon horizon line
    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)} '
        f'L{w},{h} L0,{h} Z" fill="url(#{uid}_gnd)"/>'
    )
    parts.append(
        f'<path d="M0,{_fmt(ground_y)} Q{_fmt(w * 0.5)},{_fmt(ground_y - 16)} {w},{_fmt(ground_y)}" '
        f'fill="none" stroke="{UMBER_INK}" stroke-width="2.4" stroke-dasharray="22 10" opacity="0.44"/>'
    )

    # Ground cast shadows beneath attacker (and defender when present)
    shadow_list: List[Tuple[float, float, float]] = [
        (ax, jump_a, h * (0.905 if vw == "front" else (0.908 if vw == "3/4" else 0.895)))
    ]
    if bx is not None:
        shadow_list.append((bx, jump_b, h * (0.878 if vw == "3/4" else 0.895)))

    for sx_pos, jy, sh_y in shadow_list:
        lift = max(0.0, -jy)
        shrink = max(0.55, 1.0 - lift / 260.0)
        op = max(0.12, 0.25 * shrink)
        rx_mult = 0.135 if vw == "front" else 0.105
        parts.append(
            f'<ellipse cx="{_fmt(sx_pos)}" cy="{_fmt(sh_y)}" '
            f'rx="{_fmt(w * rx_mult * shrink)}" ry="{_fmt(h * 0.022 * shrink)}" '
            f'fill="{PLUM_SHADOW}" opacity="{op:.2f}"/>'
        )

    return "\n".join(parts)



def _stance_ground_dust_svg(
    ax: float,
    ground_y: float,
    direction: int,
    stance_shift: float,
    spin_speed: float,
    sc: float,
) -> str:
    """Grounded warm-sandstone martial footwork dust puffs hard-capped at `MAX_DUST_SCALE = 0.65`."""
    mag = _clamp01(abs(_sanitize_float(stance_shift, 0.0)) * 0.72 + _sanitize_float(spin_speed, 0.0) * 0.42)
    if mag <= 0.08:
        return ""
    # Strict restraint: cap foot-dust scale <= 0.65 so deity legs, ankles, and feet stay crisp
    dsc = min(MAX_DUST_SCALE, _clamp(_sanitize_float(sc, MAX_DUST_SCALE), 0.12, MAX_DUST_SCALE))
    fd = 1 if direction >= 0 else -1
    parts = [
        f'<g class="t360-stance-dust" data-dust-scale="{dsc:.3f}" '
        f'opacity="{min(0.64, 0.24 + 0.40 * mag):.3f}" pointer-events="none">'
    ]
    # Low-profile grounded plant-foot dust puffs hugging the sandstone floor (below ankle height)
    puffs = (
        (-fd * 56.0, 1.0, 22.0, 7.6, SANDSTONE),
        (-fd * 86.0, -2.0, 16.5, 6.2, PARCHMENT_EDGE),
        (-fd * 28.0, 4.5, 17.5, 5.8, CLAY_GROUND),
        (fd * 46.0, 5.0, 14.0, 5.0, SANDSTONE),
    )
    for dx_p, dy_p, rx_p, ry_p, col_p in puffs:
        parts.append(
            f'<ellipse cx="{_fmt(ax + dx_p * dsc)}" cy="{_fmt(ground_y + dy_p * dsc)}" '
            f'rx="{_fmt(rx_p * dsc * (0.78 + 0.36 * mag))}" ry="{_fmt(ry_p * dsc * (0.78 + 0.28 * mag))}" '
            f'fill="{col_p}" stroke="{UMBER_INK}" stroke-width="{max(0.7, 1.1 * dsc):.1f}" '
            f'stroke-opacity="0.32" opacity="0.68"/>'
        )
    # Crisp directional ground-brace skid lines & weighted lead-foot torque streaks
    for idx, (ox, oy, ln) in enumerate(((-fd * 20.0, 8.0, 46.0), (-fd * 50.0, 13.0, 36.0), (fd * 30.0, 9.5, 30.0))):
        x0 = ax + ox * dsc
        y0 = ground_y + oy * dsc
        x1 = x0 - fd * ln * dsc * (0.70 + 0.45 * mag)
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y0)}" '
            f'stroke="{UMBER_INK}" stroke-width="{max(1.0, 1.8 * dsc):.1f}" '
            f'stroke-linecap="round" opacity="{0.46 - idx * 0.08:.2f}"/>'
        )
    # Small sandstone pebble flecks kicked up behind the planted back foot
    for k, (px_o, py_o, pr) in enumerate(((-fd * 68.0, -5.0, 2.4), (-fd * 94.0, -8.0, 1.9), (fd * 54.0, -2.0, 1.8))):
        parts.append(
            f'<circle cx="{_fmt(ax + px_o * dsc)}" cy="{_fmt(ground_y + py_o * dsc)}" '
            f'r="{_fmt(pr * dsc * (0.82 + 0.32 * mag))}" fill="{CLAY_SHADE}" '
            f'stroke="{UMBER_INK}" stroke-width="{max(0.5, 0.8 * dsc):.1f}" opacity="0.62"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _resolve_char_skin(char_obj: Any, canon_name: str) -> str:
    """Read the character's exact warm-crayon skin tone from `Figure.skin` when available."""
    for obj in (char_obj, getattr(char_obj, "main", None), getattr(char_obj, "body", None), getattr(char_obj, "fig", None)):
        if obj is not None:
            sk = getattr(obj, "skin", None)
            if isinstance(sk, str) and sk.startswith("#"):
                return sk
    return _CHAR_SKIN_TONE.get(str(canon_name or "").strip().lower(), "#e0a878")


def _apply_multi_arm_retraction(
    char_obj: Any,
    view: str = "side",
    facing: int = 1,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> Dict[str, Any]:
    """Smoothly retract non-Trishula auxiliary arms on 4-arm Shiva / 8-arm Durga into 2-hand focus.

    Preserves the primary foreground wielding arm (which locks via IK onto the Trishula)
    plus 1 opposite-side front support arm for a clean, balanced 2-hand combat silhouette.
    """
    rt = _clamp01(_sanitize_float(retract_t, 1.0))
    info: Dict[str, Any] = {
        "active": False,
        "retracted_count": 0,
        "original_arms": 0,
        "retract_t": round(rt, 4),
    }
    if not bool(retract_extra_arms) or rt <= 0.0:
        return info

    vw = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    arm_method = "_arms_side" if vw == "side" else ("_arms_tq" if vw == "3/4" else "_arms")
    fig_view = "three_quarter" if vw == "3/4" else vw

    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for fig in targets:
        arms = getattr(fig, "arms", None)
        if not isinstance(arms, list) or len(arms) <= 2:
            continue
        orig_n = len(arms)
        # Identify primary foreground wielding arm (matches _sync_wielder_arm_to_trishula)
        prim_idx = None
        try:
            import weapon_hand_sync as _whs
            _arm_obj, _idx = _whs._select_primary_arm(fig, hand="right", view=vw, facing=fd)
            if _idx is not None and 0 <= _idx < orig_n:
                prim_idx = int(_idx)
        except Exception:
            prim_idx = None

        if prim_idx is None:
            r_front = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0 and not getattr(a, "back", False)]
            r_any = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0]
            prim_idx = (r_front or r_any or [0])[0]

        prim_sd = getattr(arms[prim_idx], "sd", 1)
        opp_front = [
            i for i, a in enumerate(arms)
            if i != prim_idx and getattr(a, "sd", -1) == -prim_sd and not getattr(a, "back", False)
        ]
        opp_any = [i for i, a in enumerate(arms) if i != prim_idx and getattr(a, "sd", -1) == -prim_sd]
        cand_opp = opp_front or opp_any or [i for i in range(orig_n) if i != prim_idx]
        unarmed_opp = [i for i in cand_opp if not getattr(arms[i], "hold", None)]
        supp_idx = unarmed_opp[0] if unarmed_opp else cand_opp[0]

        keep_ids = [prim_idx, supp_idx] if supp_idx != prim_idx else [prim_idx]

        # Clear any secondary prop on the kept support hand so focus stays 100% on the Trishula
        if rt >= 0.45:
            supp_arm = arms[supp_idx]
            if getattr(supp_arm, "hold", None):
                supp_arm.hold = None
                supp_arm.hand = "fist"

        retracted_arms = None
        try:
            import selective_arm_control as _sac
            retracted_arms = _sac.apply_arm_retraction(
                arms,
                keep_indices=keep_ids,
                retract_t=rt,
                view=fig_view,
                facing=fd,
            )
        except Exception:
            retracted_arms = None

        if retracted_arms:
            fig.arms = list(retracted_arms)
        elif rt >= 0.95:
            fig.arms = [arms[i] for i in keep_ids if i < orig_n]

        layers = getattr(fig, "layers", None)
        redraw_fn = getattr(fig, arm_method, None) or getattr(fig, "_arms_side", None)
        if isinstance(layers, dict) and callable(redraw_fn):
            for lk in ("arms_back", "arms", "hands"):
                if lk in layers:
                    layers[lk] = []
            redraw_fn()

        info["active"] = True
        info["original_arms"] = orig_n
        info["retracted_count"] = max(0, orig_n - len(keep_ids))
        break

    return info


def _separate_multi_arm_silhouette(
    char_obj: Any,
    view: str = "side",
    facing: int = 1,
    phase: float = 0.5,
    hip_torque_deg: float = 0.0,
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> None:
    """Create crisp, non-overlapping multi-arm silhouettes for 4-arm Shiva and 8-arm Durga.

    When `retract_extra_arms=False` (or partial retraction), non-wielding auxiliary arms fan
    out into distinct martial counter-balance tiers clear of both the deity's face/crown and
    the primary IK-locked Trishula arm.
    """
    if bool(retract_extra_arms) and _clamp01(_sanitize_float(retract_t, 1.0)) >= 0.90:
        return

    vw = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    ph = _sanitize_phase(phase, 0.5)
    sway = math.sin(ph * 2.0 * math.pi) * 5.0 + _clamp(_sanitize_float(hip_torque_deg, 0.0), -25.0, 25.0) * 0.16
    arm_method = "_arms_side" if vw == "side" else ("_arms_tq" if vw == "3/4" else "_arms")

    targets: List[Any] = [char_obj]
    for attr in ("main", "body", "fig"):
        sub = getattr(char_obj, attr, None)
        if sub is not None and sub not in targets:
            targets.append(sub)

    for fig in targets:
        arms = getattr(fig, "arms", None)
        if not isinstance(arms, list) or len(arms) <= 2:
            continue

        orig_n = len(arms)
        prim_idx = None
        try:
            import weapon_hand_sync as _whs
            _arm_obj, _idx = _whs._select_primary_arm(fig, hand="right", view=vw, facing=fd)
            if _idx is not None and 0 <= _idx < orig_n:
                prim_idx = int(_idx)
        except Exception:
            prim_idx = None
        if prim_idx is None:
            r_front = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0 and not getattr(a, "back", False)]
            r_any = [i for i, a in enumerate(arms) if getattr(a, "sd", 1) > 0]
            prim_idx = (r_front or r_any or [0])[0]

        # Group non-primary arms by side (left=-1, right=+1) to fan out cleanly without overlap
        left_aux = [i for i, a in enumerate(arms) if i != prim_idx and getattr(a, "sd", 1) < 0]
        right_aux = [i for i, a in enumerate(arms) if i != prim_idx and getattr(a, "sd", 1) > 0]

        if vw == "front":
            # Front view: heroic radial mandala fan on both sides, clearing central face/crown
            l_slots = ((46.0, 74.0), (88.0, 118.0), (124.0, 152.0), (150.0, 174.0))
            r_slots = ((74.0, 108.0), (118.0, 148.0), (146.0, 172.0))
        elif vw == "3/4":
            # 3/4 view: tiered diagonal fan clearing both the crown and the thrusting front arm
            l_slots = ((38.0, 68.0), (82.0, 112.0), (118.0, 146.0), (146.0, 172.0))
            r_slots = ((64.0, 96.0), (108.0, 136.0), (138.0, 166.0))
        else:
            # Side view: sweeping trailing counter-balance fan behind the torso & clean lower guard
            l_slots = ((42.0, 72.0), (86.0, 116.0), (122.0, 150.0), (148.0, 174.0))
            r_slots = ((62.0, 92.0), (106.0, 134.0), (136.0, 162.0))

        for k, idx in enumerate(left_aux):
            u_ang, f_ang = l_slots[min(k, len(l_slots) - 1)]
            arms[idx].upper = round(u_ang - sway * (0.45 + 0.15 * k), 2)
            arms[idx].fore = round(f_ang - sway * (0.35 + 0.12 * k), 2)

        for k, idx in enumerate(right_aux):
            u_ang, f_ang = r_slots[min(k, len(r_slots) - 1)]
            arms[idx].upper = round(u_ang + sway * (0.40 + 0.15 * k), 2)
            arms[idx].fore = round(f_ang + sway * (0.30 + 0.12 * k), 2)

        layers = getattr(fig, "layers", None)
        redraw_fn = getattr(fig, arm_method, None) or getattr(fig, "_arms_side", None)
        if isinstance(layers, dict) and callable(redraw_fn):
            for lk in ("arms_back", "arms", "hands"):
                if lk in layers:
                    layers[lk] = []
            redraw_fn()
        break


def _shoulder_retraction_shimmer_svg(
    ax: float,
    att_y: float,
    char_scale: float,
    view: str,
    facing: int,
    retract_t: float,
    retracted_count: int,
    phase: float,
    uid: str,
) -> str:
    """Warm-gold shoulder shimmer motes marking retracted auxiliary arms on multi-arm deities."""
    rt = _clamp01(_sanitize_float(retract_t, 0.0))
    if retracted_count <= 0 or rt <= 0.02:
        return ""
    vw = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    sc = _clamp(_sanitize_float(char_scale, 0.35), 0.12, 1.5)
    ph = _sanitize_phase(phase, 0.5)

    # Shoulder vertical offset below head placement anchor (DESIGN_HEAD_Y ~ 745, shoulder ~ 945)
    sh_y = att_y + 200.0 * sc
    if vw == "front":
        sockets = [(ax - 128.0 * sc, sh_y, -1), (ax + 128.0 * sc, sh_y, 1)]
    elif vw == "3/4":
        sockets = [(ax - fd * 96.0 * sc, sh_y - 6.0 * sc, -fd), (ax + fd * 72.0 * sc, sh_y + 4.0 * sc, fd)]
    else:
        sockets = [(ax - fd * 46.0 * sc, sh_y - 4.0 * sc, -fd), (ax + fd * 30.0 * sc, sh_y + 6.0 * sc, fd)]

    # Active dissolve burst peaks mid-retraction (0.25..0.85) and settles into crisp residual gold motes at 1.0
    burst = _bell(rt, peak=0.55, width=0.34)
    intensity = _clamp01(0.68 * _smoothstep(rt / 0.25) + 0.32 * burst)
    mote_count = min(8, 4 + retracted_count // 2)

    parts = [
        f'<g id="{uid}_shimmer" class="t360-arm-retract-shimmer" opacity="{intensity:.3f}" pointer-events="none">',
        f'<defs>',
        f'<radialGradient id="{uid}_shg" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.82"/>',
        f'<stop offset="48%" stop-color="{GOLD_LIGHT}" stop-opacity="0.44"/>',
        f'<stop offset="82%" stop-color="{SAFFRON}" stop-opacity="0.16"/>',
        f'<stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0"/>',
        f'</radialGradient>',
        f'</defs>',
    ]

    for s_idx, (sx, sy, out_dir) in enumerate(sockets):
        # Soft warm-gold shoulder socket bloom
        rx_b = (56.0 + 34.0 * burst) * sc
        ry_b = (72.0 + 36.0 * burst) * sc
        parts.append(
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(rx_b)}" ry="{_fmt(ry_b)}" '
            f'fill="url(#{uid}_shg)"/>'
        )
        # Delicate rising golden dissolve wisp arc curling behind the shoulder
        wisp_pts: List[Tuple[float, float]] = []
        for k in range(9):
            u = k / 8.0
            wx = sx + out_dir * (14.0 + 68.0 * u * (0.65 + 0.45 * burst)) * sc
            wy = sy + (22.0 - 96.0 * u) * sc + math.sin(u * 4.2 + ph * 8.0 + s_idx) * 10.0 * sc
            wisp_pts.append((wx, wy))
        d_wisp = _tapered_arc_path(wisp_pts, max_hw=(8.5 + 4.5 * burst) * sc, tail_pow=0.85)
        parts.append(
            f'<path d="{d_wisp}" fill="{GOLD_LIGHT}" fill-opacity="{0.52 + 0.22 * burst:.3f}" stroke="none"/>'
        )
        # Floating warm-gold shimmer motes & 4-point divine stars
        for m in range(mote_count):
            seed = 101 + s_idx * 31 + m * 7
            u = (m + 0.35) / float(mote_count)
            mx = sx + out_dir * (18.0 + 82.0 * _hash01(m, seed) * (0.6 + 0.5 * rt)) * sc
            my = sy + (38.0 - 126.0 * u - 18.0 * math.sin(ph * 6.28 + m)) * sc
            msz = (5.8 + 5.6 * _hash01(m, seed + 3)) * sc * (0.88 + 0.35 * burst)
            col = SOLAR_HALO if m % 3 == 0 else (GOLD_LIGHT if m % 3 == 1 else GOLD_BRIGHT)
            if m % 2 == 0:
                parts.append(
                    f'<path d="{_starburst_path(mx, my, msz * 2.4, msz * 0.62, points=4, rot_deg=m * 24.0 + ph * 60.0, seed=seed)}" '
                    f'fill="{col}" stroke="{AMBER_DEEP}" stroke-width="{max(0.6, 1.1 * sc):.1f}" opacity="0.92"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(msz)}" '
                    f'fill="{col}" stroke="{TEMPLE_GOLD}" stroke-width="{max(0.5, 0.9 * sc):.1f}" opacity="0.88"/>'
                )

    parts.append("</g>")
    return "\n".join(parts)


def _sync_wielder_arm_to_trishula(
    char_obj: Any,
    view: str,
    facing: int,
    px: float,
    py: float,
    scale: float,
    target_world: Tuple[float, float],
    move: str,
) -> Optional[Dict[str, Any]]:
    """Solve 2-bone IK on the wielder's primary foreground arm and lock palm to the Trishula pivot.

    Uses `weapon_hand_sync` exact FK/IK geometry against `crayon_human.Figure` so the wielder's
    rendered arm & fist physically grip the Trishula shaft at `(palm_x, palm_y)` with 0px detachment.
    """
    try:
        import weapon_hand_sync as _whs
    except Exception:
        return None

    fig = _whs._extract_primary_figure(char_obj)
    if fig is None or not getattr(fig, "arms", None):
        return None

    vw = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    wield_hand = "right"
    arm, _arm_idx = _whs._select_primary_arm(fig, hand=wield_hand, view=vw, facing=fd)
    if arm is None:
        return None

    # Natural elbow bend: downward/back for side & 3/4, outward for front view
    if vw == "side":
        bend_sign = -1 if move == "trishula_overhead_whirl" else 1
    elif vw == "3/4":
        bend_sign = 1
    else:
        bend_sign = 1

    ik = _whs.solve_arm_ik_world(
        fig,
        arm,
        target_world,
        view=vw,
        facing=fd,
        px=px,
        py=py,
        scale=scale,
        flip=False,
        bend_sign=bend_sign,
    )
    anchor = _whs.apply_fk_arm_pose(
        char_obj,
        view=vw,
        facing=fd,
        hand=wield_hand,
        upper_deg=ik["upper_deg"],
        fore_deg=ik["fore_deg"],
        hand_pose="fist",
        strip_weapons=False,
    )
    return anchor if anchor and "palm" in anchor else None


# ---------------------------------------------------------------------------
# 4. COMPLETE STANDALONE 3-VIEW COMBAT FRAME: trident_360_frame
# ---------------------------------------------------------------------------


def trident_360_frame(
    attacker: str = "shiva",
    defender: Optional[str] = "mahisha",
    move: str = "trishula_spin_to_thrust",
    phase: float = 0.5,
    attack_from: str = "left",
    width: int = 1280,
    height: int = 720,
    style: str = "divine_gold",
    bg: str = "#f4ead6",
    include_fx: bool = True,
    crayon_grain: bool = True,
    uid: Optional[str] = None,
    view: str = "side",
    retract_extra_arms: bool = False,
    retract_t: float = 1.0,
) -> str:
    """Render a complete standalone 1280x720 SVG combat frame of a 360-degree Trishula attack.

    Supports full 3-View Parity (`view="side"`, `"3/4"`, `"front"`) and bilateral orientation:
      - `view="side"`:  Classic bilateral profile (`attack_from="left"` or `"right"`).
      - `view="3/4"`:   Attacker & defender in `"3/4"` view with diagonal depth staging,
                        angled elliptical 2.5D spin halo, and diagonal depth thrust.
      - `view="front"`: Heroic `"front"`-view attacker spinning the Trishula in a full 360-degree
                        circular propeller halo right in front of the deity (or thrusting forward
                        with foreshortened glowing golden prongs & concentric shockwave rings).
    Works seamlessly with single-arm and multi-arm deities (Shiva, Durga, Kali, Kartikeya, etc.).
    """
    vw = _norm_view(view)
    st = trident_360_state(move=move, phase=phase, attack_from=attack_from, view=vw)
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(240, int(_sanitize_float(height, 720)))
    tag = _clean_uid(uid, prefix="t360f")
    bg = _sanitize_bg(bg, default=PARCHMENT)

    d = int(st["direction"])
    att_facing = d          # +1 when attacking from left, -1 when attacking from right
    def_facing = -d         # faces toward attacker

    pose_a = st["attacker_pose"]
    pose_b = st["defender_pose"]
    sc_ref = min(W / 1280.0, H / 720.0)

    stance_shift = float(st.get("stance_shift", 0.0))

    rt_clean = _clamp01(_sanitize_float(retract_t, 1.0))

    if vw == "front":
        char_a = _build_combat_character(
            attacker, pose_a, facing=att_facing, strip_trishula=True, uid=f"{tag}_a", view="front"
        )
        retract_info = _apply_multi_arm_retraction(
            char_a, view="front", facing=att_facing, retract_extra_arms=retract_extra_arms, retract_t=rt_clean
        )
        _separate_multi_arm_silhouette(
            char_a, view="front", facing=att_facing, phase=float(st["phase"]),
            hip_torque_deg=float(st.get("hip_torque_deg", 0.0)),
            retract_extra_arms=retract_extra_arms, retract_t=rt_clean,
        )
        char_scale = sc_ref * 0.39
        lunge_px = float(pose_a.get("lunge_x", 0.0)) * sc_ref
        ax = W * 0.50 + d * 12.0 * sc_ref + lunge_px
        base_y = H * 0.355
        jump_a_px = float(pose_a.get("jump_y", 0.0)) * char_scale
        att_y = base_y + jump_a_px

        _safe_place_character(char_a, ax, att_y, scale=char_scale, flip=False)

        # Solve 2-bone IK so the wielder's primary foreground palm locks strictly to the Trishula pivot
        # Keep the gripping hand cleanly outward from the shoulder/face (and raised cleanly above brow on overhead whirls)
        fx_scale = sc_ref * (0.82 if st["move"] == "trishula_overhead_whirl" else 0.92)
        if st["move"] == "trishula_overhead_whirl":
            grip_base_x = ax - 94.0 * sc_ref
            grip_base_y = att_y + 52.0 * char_scale
            desired_gx = _clamp(grip_base_x + float(st["grip_dx"]) * fx_scale * 0.55, W * 0.22, ax - 54.0 * sc_ref)
            desired_gy = _clamp(grip_base_y + float(st["grip_dy"]) * fx_scale * 0.45, H * 0.19, H * 0.36)
        elif bool(st["is_frontal_thrust"]):
            grip_base_x = ax - 108.0 * sc_ref
            grip_base_y = att_y + 246.0 * char_scale
            desired_gx = _clamp(grip_base_x + float(st["grip_dx"]) * fx_scale * 0.40, W * 0.22, ax - 72.0 * sc_ref)
            desired_gy = _clamp(grip_base_y + float(st["grip_dy"]) * fx_scale * 0.55, H * 0.36, H * 0.66)
        else:
            grip_base_x = ax - 118.0 * sc_ref
            grip_base_y = att_y + 224.0 * char_scale
            desired_gx = _clamp(grip_base_x + float(st["grip_dx"]) * fx_scale * 0.52, W * 0.22, ax - 78.0 * sc_ref)
            desired_gy = _clamp(grip_base_y + float(st["grip_dy"]) * fx_scale * 0.65, H * 0.32, H * 0.66)

        anchor = _sync_wielder_arm_to_trishula(
            char_a, view="front", facing=att_facing, px=ax, py=att_y,
            scale=char_scale, target_world=(desired_gx, desired_gy), move=st["move"],
        )
        actual_gx, actual_gy = anchor["palm"] if anchor is not None else (desired_gx, desired_gy)

        # Zero-border-clipping auto-fit for spin halo radius
        min_edge = min(actual_gx - 18.0, (W - 18.0) - actual_gx, actual_gy - 18.0, (H - 22.0) - actual_gy)
        if min_edge > 60.0:
            fx_scale = min(fx_scale, min_edge / 248.0)

        # Face+crown clearance capsule centered on the deity's head/crown so spin smears never obscure expression
        face_clear_center = (ax, att_y - 10.0 * char_scale)
        face_clear_radius = 188.0 * char_scale

        hip_dy = (1310.0 - 745.0) * char_scale
        drape_l = _drape_flow_svg(
            attacker, ax - 24.0 * sc_ref, att_y + hip_dy, 1, float(st["spin_speed"]), char_scale * 1.15
        )
        drape_r = _drape_flow_svg(
            attacker, ax + 24.0 * sc_ref, att_y + hip_dy, -1, float(st["spin_speed"]), char_scale * 1.15
        )
        ground_dust = _stance_ground_dust_svg(ax, H * 0.905, d, stance_shift, float(st["spin_speed"]), min(MAX_DUST_SCALE, sc_ref * MAX_DUST_SCALE))
        shimmer_svg = _shoulder_retraction_shimmer_svg(
            ax, att_y, char_scale, "front", att_facing, rt_clean,
            int(retract_info.get("retracted_count", 0)), float(st["phase"]), f"{tag}_rs"
        )

        layers: List[str] = [
            _arena_backdrop_svg(
                W, H, bg, uid=tag, ax=ax, bx=None, direction=d, jump_a=jump_a_px, jump_b=0.0, view="front"
            ),
            ground_dust,
            drape_l,
            drape_r,
            shimmer_svg,
            f'<g id="{tag}_attacker">\n{_extract_character_svg(char_a)}\n</g>',
        ]

        if include_fx:
            layers.append(
                render_trident_360_fx(
                    move=st["move"],
                    phase=float(st["phase"]),
                    cx=actual_gx,
                    cy=actual_gy,
                    attack_from=st["attack_from"],
                    scale=fx_scale,
                    style=style,
                    uid=f"{tag}_fx",
                    view="front",
                    exact_grip=(actual_gx, actual_gy),
                    face_clear_center=face_clear_center,
                    face_clear_radius=face_clear_radius,
                )
            )
            skin_col = _resolve_char_skin(char_a, attacker)
            # Align grip fingers perpendicularly across the receding shaft during frontal thrust
            if bool(st["is_frontal_thrust"]):
                te_f = _clamp01(float(st["thrust_extension"]))
                ft_tilt = d * 6.0 * (1.0 - 0.5 * te_f)
                front_cap_deg = math.degrees(math.atan2(-d * 22.0, -70.0)) + ft_tilt
            else:
                front_cap_deg = float(st["screen_angle_deg"])
            cap_scale_f = max(fx_scale * 0.90, char_scale * 2.45)
            layers.append(
                _hand_grip_cap_svg(
                    actual_gx, actual_gy, front_cap_deg,
                    skin_col, cap_scale_f, spin_speed=float(st["spin_speed"]),
                    wrist_xy=anchor.get("wrist") if anchor else None,
                    direction=d,
                )
            )

    else:
        has_defender = bool(defender is not None and str(defender).strip())
        char_a = _build_combat_character(
            attacker, pose_a, facing=att_facing, strip_trishula=True, uid=f"{tag}_a", view=vw
        )
        retract_info = _apply_multi_arm_retraction(
            char_a, view=vw, facing=att_facing, retract_extra_arms=retract_extra_arms, retract_t=rt_clean
        )
        _separate_multi_arm_silhouette(
            char_a, view=vw, facing=att_facing, phase=float(st["phase"]),
            hip_torque_deg=float(st.get("hip_torque_deg", 0.0)),
            retract_extra_arms=retract_extra_arms, retract_t=rt_clean,
        )

        char_scale = sc_ref * (0.34 if has_defender else 0.38)
        att_scale = char_scale * (1.04 if vw == "3/4" else 1.0)
        lunge_px = float(pose_a.get("lunge_x", 0.0)) * sc_ref
        base_y = H * 0.372
        att_y_off = (10.0 * sc_ref) if vw == "3/4" else 0.0
        jump_a_px = float(pose_a.get("jump_y", 0.0)) * att_scale
        att_y = base_y + att_y_off + jump_a_px

        if has_defender:
            char_b = _build_combat_character(
                str(defender), pose_b, facing=def_facing, strip_trishula=False, uid=f"{tag}_b", view=vw
            )
            def_scale = char_scale * (0.96 if vw == "3/4" else 1.0)
            sep_frac = 0.215 if vw == "3/4" else 0.205
            recoil_px = float(pose_b.get("recoil_x", 0.0)) * sc_ref

            if d > 0:
                ax = W * (0.5 - sep_frac) + lunge_px
                bx: Optional[float] = W * (0.5 + sep_frac) + recoil_px
            else:
                ax = W * (0.5 + sep_frac) + lunge_px
                bx = W * (0.5 - sep_frac) + recoil_px

            def_y_off = (-10.0 * sc_ref) if vw == "3/4" else 0.0
            jump_b_px = float(pose_b.get("jump_y", 0.0)) * def_scale

            _safe_place_character(char_a, ax, att_y, scale=att_scale, flip=False)
            _safe_place_character(char_b, bx, base_y + def_y_off + jump_b_px, scale=def_scale, flip=False)
        else:
            ax = W * (0.46 if d > 0 else 0.54) + lunge_px
            bx = None
            char_b = None
            def_scale = char_scale
            def_y_off = 0.0
            jump_b_px = 0.0
            _safe_place_character(char_a, ax, att_y, scale=att_scale, flip=False)

        # Solve 2-bone IK so the wielder's primary foreground palm locks strictly to the Trishula pivot
        # Place grip cleanly forward of the torso/face (~82-92% natural arm reach) so the elbow bends
        # athletically and neither shaft nor prongs slice across the deity's face or crown!
        fx_scale = sc_ref * (0.82 if st["move"] == "trishula_overhead_whirl" else (0.90 if vw == "3/4" else 0.89))
        if st["move"] == "trishula_overhead_whirl":
            grip_base_x = ax + d * (104.0 if vw == "3/4" else 114.0) * sc_ref
            grip_base_y = att_y + 118.0 * att_scale
            raw_gx = grip_base_x + float(st["grip_dx"]) * fx_scale * 0.58
            raw_gy = grip_base_y + float(st["grip_dy"]) * fx_scale * 0.56
            min_fwd = (86.0 if vw == "3/4" else 96.0) * sc_ref
            if (raw_gx - ax) * d < min_fwd:
                raw_gx = ax + d * min_fwd
            desired_gx = _clamp(raw_gx, W * 0.15, W * 0.85)
            desired_gy = _clamp(raw_gy, H * 0.21, H * 0.66)
        else:
            grip_base_x = ax + d * (114.0 if vw == "3/4" else 126.0) * sc_ref
            grip_base_y = att_y + 244.0 * att_scale
            raw_gx = grip_base_x + float(st["grip_dx"]) * fx_scale * 0.64
            raw_gy = grip_base_y + float(st["grip_dy"]) * fx_scale * 0.72
            min_fwd = (96.0 if vw == "3/4" else 108.0) * sc_ref
            if (raw_gx - ax) * d < min_fwd:
                raw_gx = ax + d * min_fwd
            desired_gx = _clamp(raw_gx, W * 0.15, W * 0.85)
            desired_gy = _clamp(raw_gy, H * 0.30, H * 0.69)

        anchor = _sync_wielder_arm_to_trishula(
            char_a, view=vw, facing=att_facing, px=ax, py=att_y,
            scale=att_scale, target_world=(desired_gx, desired_gy), move=st["move"],
        )
        actual_gx, actual_gy = anchor["palm"] if anchor is not None else (desired_gx, desired_gy)

        # Zero-border-clipping auto-fit for spin halo radius across side & 3/4 views
        min_edge = min(actual_gx - 18.0, (W - 18.0) - actual_gx, actual_gy - 18.0, (H - 22.0) - actual_gy)
        if min_edge > 60.0:
            fx_scale = min(fx_scale, min_edge / 242.0)

        # Face+crown clearance capsule centered on the attacker's head/crown so prong smears stay clear
        face_clear_center = (ax + d * 10.0 * att_scale, att_y - 14.0 * att_scale)
        face_clear_radius = 182.0 * att_scale

        hip_dy_a = (1310.0 - 745.0) * att_scale
        drape_a = _drape_flow_svg(
            attacker, ax, att_y + hip_dy_a, att_facing, float(st["spin_speed"]), att_scale * 1.35
        )
        sh_y_a = H * (0.908 if vw == "3/4" else 0.895)
        ground_dust = _stance_ground_dust_svg(ax, sh_y_a, d, stance_shift, float(st["spin_speed"]), min(MAX_DUST_SCALE, sc_ref * MAX_DUST_SCALE))
        shimmer_svg = _shoulder_retraction_shimmer_svg(
            ax, att_y, att_scale, vw, att_facing, rt_clean,
            int(retract_info.get("retracted_count", 0)), float(st["phase"]), f"{tag}_rs"
        )

        if has_defender and char_b is not None and bx is not None:
            hip_dy_b = (1310.0 - 745.0) * def_scale
            drape_b = _drape_flow_svg(
                str(defender), bx, base_y + def_y_off + jump_b_px + hip_dy_b, def_facing, float(st["shockwave_intensity"]), def_scale * 1.25
            )
            layers = [
                _arena_backdrop_svg(
                    W, H, bg, uid=tag, ax=ax, bx=bx, direction=d, jump_a=jump_a_px, jump_b=jump_b_px, view=vw
                ),
                ground_dust,
                drape_b,
                f'<g id="{tag}_defender">\n{_extract_character_svg(char_b)}\n</g>',
                drape_a,
                shimmer_svg,
                f'<g id="{tag}_attacker">\n{_extract_character_svg(char_a)}\n</g>',
            ]
        else:
            layers = [
                _arena_backdrop_svg(
                    W, H, bg, uid=tag, ax=ax, bx=None, direction=d, jump_a=jump_a_px, jump_b=0.0, view=vw
                ),
                ground_dust,
                drape_a,
                shimmer_svg,
                f'<g id="{tag}_attacker">\n{_extract_character_svg(char_a)}\n</g>',
            ]

        if include_fx:
            layers.append(
                render_trident_360_fx(
                    move=st["move"],
                    phase=float(st["phase"]),
                    cx=actual_gx,
                    cy=actual_gy,
                    attack_from=st["attack_from"],
                    scale=fx_scale,
                    style=style,
                    uid=f"{tag}_fx",
                    view=vw,
                    exact_grip=(actual_gx, actual_gy),
                    face_clear_center=face_clear_center,
                    face_clear_radius=face_clear_radius,
                )
            )
            body_grip_deg = float(st["screen_angle_deg"]) + (
                d * 14.0 * float(st["thrust_extension"])
                if (vw == "3/4" and st["move"] == "trishula_spin_to_thrust")
                else 0.0
            )
            skin_col = _resolve_char_skin(char_a, attacker)
            cap_scale_s = max(fx_scale * 0.88, att_scale * 2.55)
            layers.append(
                _hand_grip_cap_svg(
                    actual_gx, actual_gy, body_grip_deg,
                    skin_col, cap_scale_s, spin_speed=float(st["spin_speed"]),
                    wrist_xy=anchor.get("wrist") if anchor else None,
                    direction=d,
                )
            )

    if crayon_grain:
        try:
            import anime_fx_crayon_grain as _grain

            layers.append(
                _grain.crayon_paper_grain_overlay(
                    w=W, h=H, t=float(st["phase"]), intensity=0.16, tone="parchment", seed=23, uid=f"{tag}_grn"
                )
            )
        except Exception:
            pass

    body = "\n".join(layers)
    defs_line = f'<defs>{_CRAYON_FILTER_DEF}</defs>\n' if 'id="crayon"' not in body else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" data-view="{vw}" data-retract-extra-arms="{"true" if bool(retract_extra_arms) else "false"}">\n'
        f'{defs_line}'
        f'{body}\n'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 5. EDITORIAL VISUAL CATALOG SHEET: render_trident_360_catalog_sheet
# ---------------------------------------------------------------------------


def _strip_outer_svg(svg_str: str) -> str:
    m_open = re.search(r"<svg\b[^>]*>", svg_str, flags=re.IGNORECASE)
    m_close = svg_str.rfind("</svg>")
    inner = svg_str[m_open.end():m_close] if (m_open and m_close != -1) else svg_str
    inner = re.sub(r'<filter\s+id="crayon"[^>]*>.*?</filter>', '', inner, flags=re.DOTALL)
    return inner


def render_trident_360_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: str = "side",
) -> str:
    """Render a clean editorial warm-parchment catalog sheet for any view (`"side"`, `"3/4"`, `"front"`):
      - Top row: 5 kinematic 360-degree Trishula whip panels (Telegraph -> Whip -> Glint -> Snap -> Settle)
      - Bottom row: side-by-side combat frames in the requested `view`:
          - `"side"` / `"3/4"`: `attack_from="left"` (Shiva vs Mahisha) vs `attack_from="right"` (Durga vs Raktabija)
          - `"front"`: Shiva circular 360° propeller halo (`attack_from="left"`) vs
                       Durga foreshortened forward thrust (`attack_from="right"`)
    """
    vw = _norm_view(view)
    W = max(960, int(_sanitize_float(width, 1920)))
    H = max(540, int(_sanitize_float(height, 1080)))
    sheet_uid = _next_uid("t360cat")

    sx = W / 1920.0
    sy = H / 1080.0

    margin_x = 34.0 * sx
    header_h = 104.0 * sy
    gap_x = 20.0 * sx
    gap_y = 22.0 * sy
    margin_b = 26.0 * sy

    top_row_h = 372.0 * sy
    bot_row_y = header_h + top_row_h + gap_y
    bot_row_h = H - bot_row_y - margin_b

    top_card_w = (W - 2.0 * margin_x - 4.0 * gap_x) / 5.0
    bot_card_w = (W - 2.0 * margin_x - gap_x) * 0.5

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

    # ClipPaths for top 5 rotation cards
    top_slots: List[Tuple[float, float, float, float]] = []
    for i in range(5):
        cx = margin_x + i * (top_card_w + gap_x)
        cy = header_h
        top_slots.append((cx, cy, top_card_w, top_row_h))
        pad = 8.0 * sx
        parts.append(
            f'<clipPath id="{sheet_uid}_tclip_{i}">'
            f'<rect x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(top_card_w - 2 * pad)}" height="{_fmt(top_row_h - 62 * sy)}" rx="{_fmt(8 * sx)}"/>'
            f'</clipPath>'
        )

    # ClipPaths for bottom 2 bilateral/front combat cards
    bot_slots: List[Tuple[float, float, float, float]] = []
    for i in range(2):
        cx = margin_x + i * (bot_card_w + gap_x)
        cy = bot_row_y
        bot_slots.append((cx, cy, bot_card_w, bot_row_h))
        pad = 10.0 * sx
        parts.append(
            f'<clipPath id="{sheet_uid}_bclip_{i}">'
            f'<rect x="{_fmt(cx + pad)}" y="{_fmt(cy + pad)}" '
            f'width="{_fmt(bot_card_w - 2 * pad)}" height="{_fmt(bot_row_h - 70 * sy)}" rx="{_fmt(10 * sx)}"/>'
            f'</clipPath>'
        )

    parts.append("</defs>")

    # Page frame & header banner
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{sheet_uid}_bg)"/>')
    parts.append(
        f'<rect x="{_fmt(12 * sx)}" y="{_fmt(12 * sy)}" width="{_fmt(W - 24 * sx)}" height="{_fmt(H - 24 * sy)}" '
        f'rx="{_fmt(14 * sx)}" fill="none" stroke="{OCHRE_WARM}" stroke-width="{_fmt(3.0 * sx)}"/>'
    )
    parts.append(
        f'<rect x="{_fmt(margin_x)}" y="{_fmt(22 * sy)}" width="{_fmt(W - 2 * margin_x)}" height="{_fmt(68 * sy)}" '
        f'rx="{_fmt(12 * sx)}" fill="url(#{sheet_uid}_hdr)" stroke="{AMBER_DEEP}" stroke-width="{_fmt(2.2 * sx)}"/>'
    )
    parts.append(
        f'<text x="{_fmt(W * 0.5)}" y="{_fmt(54 * sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(28 * sy)}" font-weight="bold" fill="{INK}" letter-spacing="1.0">'
        f'TRIDENT 360° WHIP KINEMATICS &amp; 3-VIEW COMBAT SYSTEM</text>'
    )
    parts.append(
        f'<text x="{_fmt(W * 0.5)}" y="{_fmt(79 * sy)}" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="{_fmt(15 * sy)}" fill="{UMBER_INK}">'
        f'{_xml_escape(_VIEW_LABELS[vw])}  ·  Telegraph · Whip · Glint · Snap · Settle</text>'
    )

    # Top Row: 5 kinematic whip beat panels
    angle_specs = (
        (0.08, "Telegraph Coil", "Phase 0.08 · Ease-In"),
        (0.32, "Whip Acceleration", "Phase 0.32 · Glint Sweep"),
        (0.50, "Peak Mid-Spin Whip", "Phase 0.50 · Ribbon Orbit"),
        (0.80, "Strike Snap Overshoot", "Phase 0.80 · Impact"),
        (1.00, "360° Crisp Settle", "Phase 1.00 · Locked"),
    )
    for idx, (ph, label, sub) in enumerate(angle_specs):
        cx, cy, cw, ch = top_slots[idx]
        pad = 8.0 * sx
        art_x, art_y = cx + pad, cy + pad
        art_w, art_h = cw - 2 * pad, ch - 62 * sy
        mid_x, mid_y = art_x + art_w * 0.5, art_y + art_h * 0.52

        parts.append(
            f'<rect x="{_fmt(cx)}" y="{_fmt(cy)}" width="{_fmt(cw)}" height="{_fmt(ch)}" '
            f'rx="{_fmt(12 * sx)}" fill="{CARD_CREAM}" stroke="{AMBER_DEEP}" stroke-width="{_fmt(2.0 * sx)}"/>'
        )
        parts.append(
            f'<rect x="{_fmt(art_x)}" y="{_fmt(art_y)}" width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'rx="{_fmt(8 * sx)}" fill="{IVORY}" stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(1.4 * sx)}"/>'
        )

        # Clipped compass dial + 360 rotating Trishula
        parts.append(f'<g clip-path="url(#{sheet_uid}_tclip_{idx})">')
        dial_r = min(art_w, art_h) * 0.40
        if vw == "3/4":
            parts.append(
                f'<ellipse cx="{_fmt(mid_x)}" cy="{_fmt(mid_y)}" rx="{_fmt(dial_r * 0.78)}" ry="{_fmt(dial_r * 0.96)}" '
                f'transform="rotate(-14 {_fmt(mid_x)} {_fmt(mid_y)})" fill="none" '
                f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(1.6 * sx)}" stroke-dasharray="6 5" opacity="0.72"/>'
            )
        else:
            parts.append(
                f'<circle cx="{_fmt(mid_x)}" cy="{_fmt(mid_y)}" r="{_fmt(dial_r)}" fill="none" '
                f'stroke="{PARCHMENT_EDGE}" stroke-width="{_fmt(1.6 * sx)}" stroke-dasharray="6 5" opacity="0.72"/>'
            )
        parts.append(
            f'<line x1="{_fmt(mid_x - dial_r * 1.12)}" y1="{_fmt(mid_y)}" '
            f'x2="{_fmt(mid_x + dial_r * 1.12)}" y2="{_fmt(mid_y)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="1.0" opacity="0.45"/>'
        )
        parts.append(
            f'<line x1="{_fmt(mid_x)}" y1="{_fmt(mid_y - dial_r * 1.12)}" '
            f'x2="{_fmt(mid_x)}" y2="{_fmt(mid_y + dial_r * 1.12)}" '
            f'stroke="{PARCHMENT_EDGE}" stroke-width="1.0" opacity="0.45"/>'
        )
        parts.append(
            render_trident_360_fx(
                move="trishula_spin_360",
                phase=ph,
                cx=mid_x,
                cy=mid_y,
                attack_from="left",
                scale=0.52 * min(sx, sy),
                style="divine_gold",
                uid=f"{sheet_uid}_rot_{idx}",
                view=vw,
            )
        )
        parts.append("</g>")

        # Card footer label
        parts.append(
            f'<text x="{_fmt(cx + cw * 0.5)}" y="{_fmt(cy + ch - 31 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(17 * sy)}" font-weight="bold" fill="{INK}">'
            f'{_xml_escape(label)}</text>'
        )
        parts.append(
            f'<text x="{_fmt(cx + cw * 0.5)}" y="{_fmt(cy + ch - 12 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(13 * sy)}" fill="{UMBER_INK}">'
            f'{_xml_escape(sub)} · view="{vw}"</text>'
        )

    # Bottom Row: Side-by-side Combat Frames tailored to `view`
    if vw == "front":
        bilateral_specs = (
            (
                "shiva",
                "mahisha",
                "trishula_spin_360",
                0.45,
                "left",
                "divine_gold",
                'view="front" · Blazing 360° Propeller Halo',
                'Shiva · trishula_spin_360 · attack_from="left" (phase 0.45)',
            ),
            (
                "durga",
                "raktabija",
                "trishula_spin_to_thrust",
                0.74,
                "right",
                "shakti_crimson",
                'view="front" · Foreshortened Forward Thrust',
                'Durga · trishula_spin_to_thrust · attack_from="right" (phase 0.74)',
            ),
        )
    elif vw == "3/4":
        bilateral_specs = (
            (
                "shiva",
                "mahisha",
                "trishula_spin_to_thrust",
                0.74,
                "left",
                "divine_gold",
                'view="3/4" · attack_from="left" (Diagonal Mach Thrust)',
                "Shiva vs Mahisha · trishula_spin_to_thrust (phase 0.74)",
            ),
            (
                "durga",
                "raktabija",
                "trishula_spin_to_thrust",
                0.74,
                "right",
                "shakti_crimson",
                'view="3/4" · attack_from="right" (Diagonal Mach Thrust)',
                "Durga vs Raktabija · trishula_spin_to_thrust (phase 0.74)",
            ),
        )
    else:
        bilateral_specs = (
            (
                "shiva",
                "mahisha",
                "trishula_spin_to_thrust",
                0.74,
                "left",
                "divine_gold",
                'attack_from="left"  (Left-to-Right Mach Thrust)',
                "Shiva vs Mahisha · trishula_spin_to_thrust (phase 0.74)",
            ),
            (
                "durga",
                "raktabija",
                "trishula_spin_to_thrust",
                0.74,
                "right",
                "shakti_crimson",
                'attack_from="right"  (Right-to-Left Mach Thrust)',
                "Durga vs Raktabija · trishula_spin_to_thrust (phase 0.74)",
            ),
        )

    for idx, (att, dfd, mv, ph, af, sty, title, sub) in enumerate(bilateral_specs):
        cx, cy, cw, ch = bot_slots[idx]
        pad = 10.0 * sx
        art_x, art_y = cx + pad, cy + pad
        art_w, art_h = cw - 2 * pad, ch - 70 * sy

        parts.append(
            f'<rect x="{_fmt(cx)}" y="{_fmt(cy)}" width="{_fmt(cw)}" height="{_fmt(ch)}" '
            f'rx="{_fmt(14 * sx)}" fill="{CARD_CREAM}" stroke="{AMBER_DEEP}" stroke-width="{_fmt(2.2 * sx)}"/>'
        )

        frame_svg = trident_360_frame(
            attacker=att,
            defender=dfd,
            move=mv,
            phase=ph,
            attack_from=af,
            width=1280,
            height=720,
            style=sty,
            include_fx=True,
            crayon_grain=False,
            uid=f"{sheet_uid}_bi_{idx}",
            view=vw,
        )
        inner = _strip_outer_svg(frame_svg)
        parts.append(f'<g clip-path="url(#{sheet_uid}_bclip_{idx})">')
        parts.append(
            f'<svg x="{_fmt(art_x)}" y="{_fmt(art_y)}" width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">\n{inner}\n</svg>'
        )
        parts.append("</g>")
        parts.append(
            f'<rect x="{_fmt(art_x)}" y="{_fmt(art_y)}" width="{_fmt(art_w)}" height="{_fmt(art_h)}" '
            f'rx="{_fmt(10 * sx)}" fill="none" stroke="{INK}" stroke-width="{_fmt(1.6 * sx)}" opacity="0.65"/>'
        )

        parts.append(
            f'<text x="{_fmt(cx + cw * 0.5)}" y="{_fmt(cy + ch - 34 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(20 * sy)}" font-weight="bold" fill="{INK}">'
            f'{_xml_escape(title)}</text>'
        )
        parts.append(
            f'<text x="{_fmt(cx + cw * 0.5)}" y="{_fmt(cy + ch - 13 * sy)}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="{_fmt(14 * sy)}" fill="{UMBER_INK}">'
            f'{_xml_escape(sub)}</text>'
        )

    body = "\n".join(parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" data-view="{vw}">\n'
        f'{body}\n'
        f'</svg>'
    )


__all__ = [
    "TRIDENT_360_MOVES",
    "TRIDENT_STYLES",
    "TRIDENT_360_VIEWS",
    "MAX_DUST_SCALE",
    "ON_TWOS_HZ",
    "USAGE_NOTES",
    "trident_360_state",
    "render_trident_360_fx",
    "trident_360_frame",
    "render_trident_360_catalog_sheet",
]
