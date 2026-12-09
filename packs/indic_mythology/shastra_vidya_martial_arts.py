#!/usr/bin/env python3
"""shastra_vidya_martial_arts.py — Authentic Indian Martial Arts Movesets Module.

Culturally grounded 2.5D warm-crayon animation module for classical Indian martial
arts traditions (*Shastra-Vidya*, *Kalaripayattu*, *Malla-Yuddha*, and *Silambam*)
across full 3-View Parity (`side`, `3/4`, `front`).

6 Authentic Movesets (`MARTIAL_MOVESETS`):
  1. `kalari_simha_pounce`       — Kalaripayattu *Simha-Vadivu* (low coiled lion stance)
                                   exploding into an agile forward palm/blade leap-strike
                                   with crouched weight transfer & bounded foot dust.
  2. `kalari_urumi_whirlwind`    — Iconic Kerala *Urumi* flexible whip-sword coiled in a
                                   blazing 360-degree golden-steel ribbon tornado around
                                   the warrior with a strict face-clear corridor.
  3. `kalari_pata_lunge`         — Maratha *Pata* gauntlet-sword linear piercing lunge
                                   with deep forward lunging stance and Mach-cone trails.
  4. `malla_shoulder_throw`      — Classic *Malla-Yuddha* close-quarters grapple and
                                   hip-leverage shoulder throw launching the opponent
                                   airborne over the shoulder.
  5. `silambam_staff_vortex`     — Tamil *Silambam* high-speed figure-8 bamboo/celestial
                                   staff defensive whirlwind creating a golden-amber
                                   circular deflection barrier with spark deflections.
  6. `kalari_marichil_aerial_slash` — Kalaripayattu *Marichil* acrobatic mid-air
                                   somersault slash with saree-aware flowing
                                   *veeragachche* / *nivi* drape for female warriors.

Public API:
  - `MARTIAL_MOVESETS`
  - `USAGE_NOTES`
  - `MAX_DUST_SCALE` (`0.65`)
  - `ON_TWOS_HZ` (`12.0`)
  - `list_martial_movesets() -> list[str]`
  - `martial_move_pose_dict(...) -> Dict[str, Any]`
  - `martial_move_fx_svg(...) -> str`
  - `martial_arts_move_frame(attacker="durga", defender="mahisha",
        move="kalari_urumi_whirlwind", phase=0.5, view="side",
        width=1280, height=720, bg="#f4ead6", uid=None) -> str`

Palette policy: 100% warm grainy Shin-chan crayon parchment palette
(0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan 175-205 deg S>0.55).
"""

from __future__ import annotations

import colorsys
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Constants, Palette & Moveset Registry
# ---------------------------------------------------------------------------

MAX_DUST_SCALE: float = 0.65
ON_TWOS_HZ: float = 12.0
FACE_CLEAR_CROWN_RATIO: float = 1.62
SUPPORTED_VIEWS: Tuple[str, ...] = ("side", "3/4", "front")

# Warm-crayon palette (100% palette_audit --strict --strict-fx compliant)
INK = "#2a1f45"
INK_DEEP = "#1f1840"
SEPIA = "#2c1d12"
UMBER_INK = "#5c3d28"
PLUM_SHADOW = "#5d4466"

PARCHMENT = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_EDGE = "#d2b682"
IVORY = "#faf2dc"
WARM_CREAM = "#f8f0dc"
BUTTER_CREAM = "#f6e7be"

GOLD_LIGHT = "#f5d77a"
GOLD_BRIGHT = "#e8c05c"
TEMPLE_GOLD = "#e0b44a"
ZARI_GOLD = "#d89c36"
BRASS_DEEP = "#a87428"
AMBER_DEEP = "#c97422"
OCHRE_WARM = "#c8962c"

WOOTZ_LIGHT = "#dfd7c8"
WOOTZ_MID = "#a89f92"
WOOTZ_DARK = "#625a52"

BAMBOO_LIGHT = "#dec488"
BAMBOO_MID = "#b8904c"
BAMBOO_NODE = "#7a582b"

FLAME_WARM = "#e27a2c"
EMBER_VERMILION = "#d45c2a"
VERMILION = "#c94236"
CRIMSON = "#b83228"
CRIMSON_DEEP = "#8e2a22"

DUST_TAN = "#cbb48c"
DUST_OCHRE = "#b39464"
DUST_SHADOW = "#8c7250"

FEMALE_WARRIORS: Tuple[str, ...] = (
    "durga",
    "chandika",
    "kali",
    "sita",
    "draupadi",
    "parvati",
    "lakshmi",
    "saraswati",
    "devi",
)

MARTIAL_MOVESETS: Dict[str, Dict[str, Any]] = {
    "kalari_simha_pounce": {
        "title": "Simha-Vadivu Pounce",
        "tradition": "Kalaripayattu (Kerala)",
        "weapon": "Open Palm & Churika Dagger",
        "subtitle": "Low Coiled Lion Stance -> Explosive Forward Leap-Strike",
        "default_saree_style": "veeragachche",
        "peak_phase": 0.56,
        "recommended_sfx": ["kick_whoosh_impact", "blade_slash_whoosh", "impact_thunder_thump"],
    },
    "kalari_urumi_whirlwind": {
        "title": "Urumi 360° Whip-Sword Whirlwind",
        "tradition": "Kalaripayattu (Kerala)",
        "weapon": "Flexible Urumi Steel Ribbon",
        "subtitle": "Blazing 360° Golden-Steel Ribbon Tornado (Face-Clear Corridor)",
        "default_saree_style": "veeragachche",
        "peak_phase": 0.52,
        "recommended_sfx": ["blade_slash_whoosh", "weapon_summon_shimmer", "petal_wind_chime"],
    },
    "kalari_pata_lunge": {
        "title": "Pata Gauntlet-Sword Lunge",
        "tradition": "Maratha Shastra-Vidya",
        "weapon": "Pata (Gauntlet-Hilt Straight Sword)",
        "subtitle": "Deep Forward Piercing Lunge with Mach-Cone Trails",
        "default_saree_style": "veeragachche",
        "peak_phase": 0.55,
        "recommended_sfx": ["blade_slash_whoosh", "impact_thunder_thump", "fist_punch_impact"],
    },
    "malla_shoulder_throw": {
        "title": "Malla-Yuddha Shoulder Throw",
        "tradition": "Malla-Yuddha (Classical Indian Wrestling)",
        "weapon": "Unarmed Clinch & Hip Leverage",
        "subtitle": "Close-Quarters Grapple -> Airborne Over-the-Shoulder Throw",
        "default_saree_style": "veeragachche",
        "peak_phase": 0.58,
        "recommended_sfx": ["fist_punch_impact", "kick_whoosh_impact", "impact_thunder_thump"],
    },
    "silambam_staff_vortex": {
        "title": "Silambam Figure-8 Staff Vortex",
        "tradition": "Silambam (Tamil Nadu)",
        "weapon": "Bamboo / Celestial Staff (Silambu)",
        "subtitle": "High-Speed Figure-8 Whirlwind & Golden-Amber Deflection Barrier",
        "default_saree_style": "nivi",
        "peak_phase": 0.50,
        "recommended_sfx": ["blade_slash_whoosh", "temple_bell_ghanta", "weapon_summon_shimmer"],
    },
    "kalari_marichil_aerial_slash": {
        "title": "Marichil Aerial Somersault Slash",
        "tradition": "Kalaripayattu (Kerala)",
        "weapon": "Curved Khadga / Talwar & Acrobatic Flip",
        "subtitle": "Mid-Air Somersault Slash with Saree-Aware Veeragachche/Nivi Drape",
        "default_saree_style": "veeragachche",
        "peak_phase": 0.54,
        "recommended_sfx": ["kick_whoosh_impact", "blade_slash_whoosh", "petal_wind_chime"],
    },
}

_MOVE_ALIASES: Dict[str, str] = {
    "simha_pounce": "kalari_simha_pounce",
    "simha_vadivu": "kalari_simha_pounce",
    "lion_pounce": "kalari_simha_pounce",
    "urumi": "kalari_urumi_whirlwind",
    "urumi_whirlwind": "kalari_urumi_whirlwind",
    "whip_sword": "kalari_urumi_whirlwind",
    "pata": "kalari_pata_lunge",
    "pata_lunge": "kalari_pata_lunge",
    "gauntlet_lunge": "kalari_pata_lunge",
    "malla_throw": "malla_shoulder_throw",
    "shoulder_throw": "malla_shoulder_throw",
    "malla_yuddha": "malla_shoulder_throw",
    "silambam": "silambam_staff_vortex",
    "staff_vortex": "silambam_staff_vortex",
    "silambam_vortex": "silambam_staff_vortex",
    "marichil": "kalari_marichil_aerial_slash",
    "marichil_slash": "kalari_marichil_aerial_slash",
    "aerial_slash": "kalari_marichil_aerial_slash",
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Heroic Indian mythology close- and mid-range martial duels showcasing authentic regional martial arts (*Kalaripayattu*, *Malla-Yuddha*, Maratha *Pata*, Tamil *Silambam*) instead of generic punches or Western sword arcs.",
        "Use `kalari_urumi_whirlwind` when a warrior (Durga, Arjuna, Kali, Parasurama) clears surrounding demons with a 360-degree flexible whip-sword tornado while keeping their face and crown unmistakably clear.",
        "Use `silambam_staff_vortex` for defensive mastery beats where a warrior spins a bamboo or celestial staff in a figure-8 barrier to deflect incoming strikes with amber sparks.",
        "Use `malla_shoulder_throw` for iconic wrestling showdowns (Bhima vs Jarasandha, Hanuman vs Ravana, Krishna vs Chanura, Durga vs Mahisha) requiring visceral hip-leverage and an airborne opponent arc.",
        "Use `kalari_marichil_aerial_slash` for climactic acrobatic finishers, especially with female warriors (Durga, Kali, Draupadi) where saree-aware *veeragachche* or *nivi* pleats and trailing *pallu* sell aerial grace.",
        "Use `kalari_simha_pounce` for sudden coiled-spring ambushes and `kalari_pata_lunge` for decisive straight-line armor-piercing charges.",
    ],
    "avoid_when": [
        "Calm darbar dialogue, devotional meditation, or static standing portraits (use `living_idle_engine` or `emotion_morph`).",
        "Long-range bow duels or sky-chariot volleys (use `weapon_archery` or `celestial_flight`).",
        "Purely comedic slapstick or non-combat travel scenes.",
    ],
    "narration_beats": {
        "kalari_simha_pounce": "Coiling low into the lion's *Simha-Vadivu* stance, the warrior springs forward in a single explosive lunge, dust bursting beneath their heel.",
        "kalari_urumi_whirlwind": "The flexible Kerala *Urumi* uncoils into a blazing 360-degree ribbon of golden steel, sealing an impenetrable cyclone around the warrior.",
        "kalari_pata_lunge": "Locking the Maratha *Pata* gauntlet straight with the forearm, the warrior drives forward in a Mach-cone piercing lunge that shatters the enemy's guard.",
        "malla_shoulder_throw": "Slipping inside the opponent's reach, the *Malla-Yuddha* master drops their hips and hurls the adversary clean over their shoulder into mid-air.",
        "silambam_staff_vortex": "Spinning the *Silambam* staff in a blur of figure-8 motion, a golden-amber deflection vortex erupts with ringing sparks.",
        "kalari_marichil_aerial_slash": "Vaulting skyward in a Kalaripayattu *Marichil* somersault, silk and steel arc overhead in a radiant crescent slash.",
    },
    "recommended_views": {
        "side": "Best default for silhouette readability on `kalari_simha_pounce`, `kalari_pata_lunge`, `malla_shoulder_throw`, and `kalari_urumi_whirlwind`.",
        "3/4": "Best for 2.5D spatial depth on `silambam_staff_vortex`, `kalari_marichil_aerial_slash`, and sweeping `kalari_urumi_whirlwind` ribbon orbits.",
        "front": "Best for dramatic sakuga impact cut-ins, facing the *Pata* Mach-cone thrust or the spinning *Silambam* deflection barrier head-on.",
    },
    "recommended_sfx": {
        "kalari_simha_pounce": ["kick_whoosh_impact", "blade_slash_whoosh", "impact_thunder_thump"],
        "kalari_urumi_whirlwind": ["blade_slash_whoosh", "weapon_summon_shimmer", "petal_wind_chime"],
        "kalari_pata_lunge": ["blade_slash_whoosh", "impact_thunder_thump", "fist_punch_impact"],
        "malla_shoulder_throw": ["fist_punch_impact", "kick_whoosh_impact", "impact_thunder_thump"],
        "silambam_staff_vortex": ["blade_slash_whoosh", "temple_bell_ghanta", "weapon_summon_shimmer"],
        "kalari_marichil_aerial_slash": ["kick_whoosh_impact", "blade_slash_whoosh", "petal_wind_chime"],
    },
}

_HEX_BG_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')
_URL_REF_RE = re.compile(r'url\(#([^)]+)\)')
_HREF_REF_RE = re.compile(r'(xlink:href|href)="#([^"]+)"')


# ---------------------------------------------------------------------------
# Public Registry Helper
# ---------------------------------------------------------------------------


def list_martial_movesets() -> List[str]:
    """Return the canonical ordered list of all 6 supported martial arts movesets."""
    return list(MARTIAL_MOVESETS.keys())


# ---------------------------------------------------------------------------
# Sanitizers, On-Twos Cadence & Face-Clear Geometry Helpers
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "svm") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "svm") -> str:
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
    if not math.isfinite(f):
        return float(default)
    return f


def _sanitize_phase(phase: Any, default: float = 0.5) -> float:
    p = _sanitize_float(phase, default)
    return max(0.0, min(1.0, p))


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _sanitize_float(val, lo)
    return max(lo, min(hi, v))


def _fmt(v: float) -> str:
    v = _sanitize_float(v, 0.0)
    if abs(v) < 1e-4:
        return "0"
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def _smoothstep(t: float) -> float:
    x = _clamp(t, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _norm_view(view: Any) -> str:
    v = str(view or "side").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter", "angled"):
        return "three_quarter"
    if v in ("front", "frontal", "camera"):
        return "front"
    return "side"


def _norm_move(move: Any) -> str:
    m = str(move or "kalari_urumi_whirlwind").strip().lower().replace("-", "_").replace(" ", "_")
    m = _MOVE_ALIASES.get(m, m)
    if m not in MARTIAL_MOVESETS:
        return "kalari_urumi_whirlwind"
    return m


def _sanitize_bg(bg: Any, default: str = PARCHMENT) -> str:
    """Validate caller bg against XML injection, pure black/white, neon RGB, and cold cyan."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if any(ch in raw for ch in ("<", ">", '"', "'", "&", ";", "(", ")", "\n", "\r")):
        return default
    m = _HEX_BG_RE.match(raw)
    if not m:
        return default
    hb = m.group(1)
    if len(hb) == 3:
        hb = "".join(c * 2 for c in hb)
    r = int(hb[0:2], 16) / 255.0
    g = int(hb[2:4], 16) / 255.0
    b = int(hb[4:6], 16) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    if v < 0.08:
        return default
    if v > 0.985 and s < 0.03:
        return default
    if 175.0 <= h_deg <= 205.0 and s > 0.55:
        return default
    if s > 0.92 and v > 0.95:
        return default
    return f"#{hb.lower()}"


def _on_twos_boil(phase: float, hz: float = ON_TWOS_HZ) -> Tuple[float, int, float, float]:
    """Quantize phase onto a 12 Hz on-twos anime cadence for crisp hand-drawn smear boil."""
    p = _sanitize_phase(phase, 0.5)
    steps = max(4, int(round(hz)))
    step_idx = int(math.floor(p * steps + 1e-6)) % (steps + 1)
    snapped = min(1.0, step_idx / float(steps))
    boil_sin = math.sin(step_idx * 2.17 + 0.4)
    boil_cos = math.cos(step_idx * 1.73 - 0.3)
    return snapped, step_idx, boil_sin, boil_cos


def _face_clear_weight(
    wx: float,
    wy: float,
    face_center: Optional[Tuple[float, float]] = None,
    face_radius: float = 0.0,
) -> float:
    """Return smooth [0.0, 1.0] clearance keeping smears off both face AND tall crown/jata."""
    if face_center is None:
        return 1.0
    fr = _sanitize_float(face_radius, 0.0)
    if fr <= 1e-3:
        return 1.0
    fcx = _sanitize_float(face_center[0], 0.0)
    fcy = _sanitize_float(face_center[1], 0.0)
    dx_f = (wx - fcx) / (fr * 1.06)
    dy_f = (wy - (fcy + fr * 0.05)) / (fr * 1.08)
    dist_face = math.hypot(dx_f, dy_f)

    crown_cy = fcy - fr * 0.62
    dx_c = (wx - fcx) / (fr * 0.92)
    dy_c = (wy - crown_cy) / (fr * (FACE_CLEAR_CROWN_RATIO * 0.68))
    dist_crown = math.hypot(dx_c, dy_c)

    dist = min(dist_face, dist_crown)
    return _smoothstep((dist - 0.95) / 0.35)


def _is_female_warrior(name: str) -> bool:
    low = str(name or "").strip().lower()
    return any(tok in low for tok in FEMALE_WARRIORS)


# ---------------------------------------------------------------------------
# Lazy Imports of Kit Helpers
# ---------------------------------------------------------------------------


def _import_crayon_human():
    import crayon_human as ch
    return ch


def _try_import_lck():
    try:
        import leg_combat_kicks as lck
        return lck
    except Exception:
        return None


def _try_import_saree():
    try:
        import saree_kick_drape_fx as skd
        return skd
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Pose Builder for All 6 Authentic Indian Martial Arts Movesets
# ---------------------------------------------------------------------------


def martial_move_pose_dict(
    move: str = "kalari_urumi_whirlwind",
    phase: float = 0.5,
    role: str = "attacker",
    view: str = "side",
    facing: int = 1,
) -> Dict[str, Any]:
    """Compute expressive character pose dictionary for attacker or defender."""
    mv = _norm_move(move)
    p = _sanitize_phase(phase, 0.5)
    vw = _norm_view(view)
    f = -1 if _sanitize_float(facing, 1.0) < 0 else 1
    is_att = str(role or "attacker").strip().lower() != "defender"
    _, step_idx, bsin, bcos = _on_twos_boil(p)

    # Defaults
    shoulder_l, elbow_l = -45.0, -55.0
    shoulder_r, elbow_r = 40.0, -45.0
    l_thigh, l_shin, l_lift = 18.0, -16.0, 0.0
    r_thigh, r_shin, r_lift = -16.0, -14.0, 0.0
    torso_lean = 0.0
    jump_y = 0.0
    head_tilt = 0.0
    expression = "fierce" if is_att else "shock"
    mouth = "shout" if is_att else "gasp"
    mouth_open = 0.65
    recoil_dx = 0.0
    body_rot_deg = 0.0
    cloth_sway = 22.0 * math.sin(p * math.pi)
    dust_env = 0.0

    if mv == "kalari_simha_pounce":
        # 0..0.30: low coiled Simha-Vadivu lion crouch; 0.30..0.72: explosive forward leap-strike; 0.72..1.0: agile crouch settle
        if is_att:
            if p < 0.30:
                t = _smoothstep(p / 0.30)
                torso_lean = 22.0 * t
                jump_y = 42.0 * t  # crouch down
                l_thigh, l_shin = 56.0 * t, -68.0 * t
                r_thigh, r_shin = -42.0 * t, -54.0 * t
                shoulder_l, elbow_l = -68.0, -92.0
                shoulder_r, elbow_r = 65.0, -96.0
                dust_env = 0.55 * t
            elif p < 0.74:
                t = (p - 0.30) / 0.44
                arc = math.sin(t * math.pi)
                torso_lean = 26.0 - 8.0 * arc
                jump_y = 42.0 * (1.0 - t) - 108.0 * arc
                l_thigh, l_shin, l_lift = 64.0 * arc + 22.0, -32.0, 0.14 * arc
                r_thigh, r_shin, r_lift = -62.0 * arc - 14.0, -40.0 * arc, 0.10 * arc
                shoulder_l, elbow_l = -105.0, -14.0  # forward palm/blade strike
                shoulder_r, elbow_r = 78.0, -78.0    # rear counter-balance claw
                cloth_sway = 52.0 * arc
                dust_env = 0.65 if t < 0.35 else 0.30 * (1.0 - t)
            else:
                t = _smoothstep((p - 0.74) / 0.26)
                torso_lean = 18.0 * (1.0 - 0.35 * t)
                jump_y = 26.0 * (1.0 - t)
                l_thigh, l_shin = 38.0, -42.0
                r_thigh, r_shin = -28.0, -32.0
                shoulder_l, elbow_l = -82.0, -28.0
                shoulder_r, elbow_r = 55.0, -64.0
                dust_env = 0.52 * (1.0 - t)
        else:
            hit = _smoothstep((p - 0.46) / 0.22) * (1.0 - 0.35 * _smoothstep((p - 0.76) / 0.24))
            torso_lean = -20.0 * hit
            recoil_dx = 58.0 * hit
            shoulder_l, elbow_l = -55.0 - 25.0 * hit, -85.0
            shoulder_r, elbow_r = 48.0 + 28.0 * hit, -70.0
            mouth = "gasp" if hit > 0.25 else "fierce"

    elif mv == "kalari_urumi_whirlwind":
        # Dynamic Kalaripayattu pivot stance whipping flexible Urumi 360 deg
        spin_env = math.sin(_clamp(p, 0.0, 1.0) * math.pi)
        if is_att:
            torso_lean = 10.0 * math.sin(p * math.pi * 2.0)
            jump_y = -18.0 * spin_env
            l_thigh, l_shin = 34.0, -28.0
            r_thigh, r_shin = -30.0, -26.0
            # Lead arm whips across chest/side driving the Urumi hilt
            shoulder_l = -76.0 + 28.0 * math.cos(p * math.pi * 2.0)
            elbow_l = -26.0 - 20.0 * spin_env
            shoulder_r = 68.0 - 18.0 * math.sin(p * math.pi * 2.0)
            elbow_r = -62.0
            cloth_sway = 58.0 * spin_env
            dust_env = 0.48 * spin_env
        else:
            rec = _smoothstep((p - 0.32) / 0.35)
            torso_lean = -16.0 * rec
            recoil_dx = 44.0 * rec
            shoulder_l, elbow_l = -75.0, -108.0  # arms raised in guard
            shoulder_r, elbow_r = -35.0, -102.0
            l_thigh, l_shin = 24.0, -22.0
            r_thigh, r_shin = -28.0, -20.0

    elif mv == "kalari_pata_lunge":
        # Deep Maratha Pata straight-line gauntlet-sword piercing lunge
        lunge = _smoothstep((p - 0.14) / 0.34) * (1.0 - 0.22 * _smoothstep((p - 0.78) / 0.22))
        if is_att:
            torso_lean = 26.0 * lunge
            jump_y = 24.0 * lunge  # drops center of gravity into deep forward lunge
            l_thigh, l_shin = 64.0 * lunge + 12.0, -56.0 * lunge - 8.0
            r_thigh, r_shin = -56.0 * lunge - 10.0, -12.0
            # Gauntlet arm locked horizontal straight into target!
            shoulder_l, elbow_l = -94.0 * lunge - 18.0 * (1.0 - lunge), -6.0 * lunge - 50.0 * (1.0 - lunge)
            shoulder_r, elbow_r = 74.0 * lunge + 22.0, -64.0
            cloth_sway = 62.0 * lunge
            dust_env = 0.62 * lunge
        else:
            hit = _smoothstep((p - 0.42) / 0.24)
            torso_lean = -24.0 * hit
            recoil_dx = 68.0 * hit
            jump_y = -14.0 * math.sin(_clamp((p - 0.42) / 0.36, 0.0, 1.0) * math.pi)
            shoulder_l, elbow_l = -62.0, -96.0
            shoulder_r, elbow_r = 58.0, -82.0

    elif mv == "malla_shoulder_throw":
        # 0..0.32: clinch & hip drop; 0.32..0.75: explosive hip-leverage launch; 0.75..1.0: follow-through
        throw_t = _smoothstep((p - 0.24) / 0.46)
        peak_arc = math.sin(_clamp((p - 0.22) / 0.68, 0.0, 1.0) * math.pi)
        if is_att:
            torso_lean = 34.0 * throw_t - 6.0 * (1.0 - throw_t)
            jump_y = 28.0 * math.sin(min(1.0, p * 1.4) * math.pi)
            l_thigh, l_shin = 48.0, -52.0
            r_thigh, r_shin = -38.0, -40.0
            # Both arms gripping & pulling over the shoulder
            shoulder_l, elbow_l = -112.0 + 34.0 * throw_t, -62.0
            shoulder_r, elbow_r = -88.0 + 42.0 * throw_t, -74.0
            cloth_sway = 44.0 * peak_arc
            dust_env = 0.60 * peak_arc
        else:
            # Defender lifted off ground & flipped airborne over attacker's shoulder!
            body_rot_deg = -132.0 * throw_t
            jump_y = -118.0 * peak_arc
            recoil_dx = -195.0 * throw_t  # clean airborne arc over attacker's shoulder!
            l_thigh, l_shin, l_lift = 42.0 * peak_arc, -58.0 * peak_arc, 0.22 * peak_arc
            r_thigh, r_shin, r_lift = -36.0 * peak_arc, -48.0 * peak_arc, 0.18 * peak_arc
            shoulder_l, elbow_l = -135.0 * peak_arc - 25.0, -42.0
            shoulder_r, elbow_r = 95.0 * peak_arc + 20.0, -38.0
            expression = "shock"
            mouth = "gasp"
            mouth_open = 0.90

    elif mv == "silambam_staff_vortex":
        # Grounded rhythmic Tamil Silambam stance driving high-speed figure-8 staff vortex
        spin = math.sin(p * math.pi * 2.0)
        if is_att:
            torso_lean = 8.0 + 6.0 * spin
            jump_y = 14.0
            l_thigh, l_shin = 42.0, -38.0
            r_thigh, r_shin = -36.0, -34.0
            # Two-handed dynamic staff grip rotating smoothly
            shoulder_l = -72.0 + 22.0 * spin
            elbow_l = -42.0 - 16.0 * math.cos(p * math.pi * 2.0)
            shoulder_r = -32.0 - 22.0 * spin
            elbow_r = -66.0 + 18.0 * math.cos(p * math.pi * 2.0)
            cloth_sway = 38.0 * abs(spin) + 14.0
            dust_env = 0.42
        else:
            push = _smoothstep((p - 0.30) / 0.35)
            torso_lean = -14.0 * push
            recoil_dx = 36.0 * push
            shoulder_l, elbow_l = -80.0, -90.0
            shoulder_r, elbow_r = -40.0, -85.0

    elif mv == "kalari_marichil_aerial_slash":
        # Acrobatic Kalaripayattu Marichil mid-air somersault slash!
        air_t = _clamp((p - 0.10) / 0.78, 0.0, 1.0)
        arc = math.sin(air_t * math.pi)
        if is_att:
            jump_y = -215.0 * arc
            # Smooth controlled aerial somersault tilt (full flip feel, legible silhouette)
            body_rot_deg = 360.0 * _smoothstep(air_t) * f
            torso_lean = 16.0 * arc
            l_thigh, l_shin, l_lift = 78.0 * arc + 14.0, -72.0 * arc, 0.25 * arc
            r_thigh, r_shin, r_lift = -44.0 * arc - 12.0, -56.0 * arc, 0.16 * arc
            shoulder_l, elbow_l = -128.0 + 48.0 * air_t, -22.0
            shoulder_r, elbow_r = 72.0, -54.0
            cloth_sway = 72.0 * arc
            dust_env = 0.56 if (p < 0.22 or p > 0.78) else 0.18
        else:
            hit = _smoothstep((p - 0.45) / 0.25)
            torso_lean = -22.0 * hit
            recoil_dx = 54.0 * hit
            shoulder_l, elbow_l = -72.0, -104.0
            shoulder_r, elbow_r = 46.0, -76.0

    # Build crayon_human Arm list when available
    arms_list: List[Any] = []
    try:
        ch = _import_crayon_human()
        arms_list = [
            ch.Arm(side="L", shoulder=shoulder_l, elbow=elbow_l, hand="fist"),
            ch.Arm(side="R", shoulder=shoulder_r, elbow=elbow_r, hand="fist"),
        ]
    except Exception:
        arms_list = []

    return {
        "move": mv,
        "phase": p,
        "role": "attacker" if is_att else "defender",
        "facing": f,
        "view": vw,
        "hide_hand_weapon": True,
        "unarmed": True,
        "keep_weapons": False,
        "arms": arms_list,
        "arm_angles": {"L": (shoulder_l, elbow_l), "R": (shoulder_r, elbow_r)},
        "shoulder_l": shoulder_l,
        "elbow_l": elbow_l,
        "shoulder_r": shoulder_r,
        "elbow_r": elbow_r,
        "legs": {
            "L": {"thigh": l_thigh, "shin": l_shin, "lift": l_lift, "foot": 16.0},
            "R": {"thigh": r_thigh, "shin": r_shin, "lift": r_lift, "foot": 14.0},
        },
        "l_hip": l_thigh,
        "r_hip": r_thigh,
        "l_knee": l_shin,
        "r_knee": r_shin,
        "torso_lean": torso_lean,
        "lean": torso_lean,
        "tilt": torso_lean,
        "jump_y": jump_y,
        "bob_dy": jump_y,
        "head_tilt": head_tilt,
        "expression": expression,
        "brow_dy": 6.0 if is_att else -3.0,
        "mouth": mouth,
        "mouth_open": mouth_open,
        "eye_pop": 1.12 if is_att else 1.24,
        "gaze": (0.35 * f, -0.04),
        "cloth_sway": cloth_sway,
        "hair_sway": -cloth_sway * 0.72,
        "pallu_sway": cloth_sway * 1.08,
        "kinematics": {
            "body_tilt_deg": torso_lean,
            "body_rot_deg": body_rot_deg,
            "recoil_dx_px": recoil_dx,
            "dust_env": min(MAX_DUST_SCALE, dust_env),
            "boil_step_12hz": step_idx,
            "boil_sin": bsin,
            "boil_cos": bcos,
        },
    }


# ---------------------------------------------------------------------------
# Warm-Crayon Backdrop & Bounded Ground Dust (MAX_DUST_SCALE = 0.65)
# ---------------------------------------------------------------------------


def _arena_backdrop_svg(
    W: int,
    H: int,
    bg_col: str,
    tag: str,
    ax: float,
    bx: float,
    jump_a: float,
    jump_b: float,
    view: str,
) -> str:
    ground_y = H * (0.855 if view == "three_quarter" else (0.865 if view == "front" else 0.850))
    # Subtle warm parchment gradient + sandstone kalari pit floor lines
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{tag}_bggrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{bg_col}"/>'
        f'<stop offset="72%" stop-color="{PARCHMENT_AGED}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_EDGE}" stop-opacity="0.72"/>'
        f'</linearGradient>'
        f'<radialGradient id="{tag}_vig" cx="50%" cy="46%" r="62%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{UMBER_INK}" stop-opacity="0.14"/>'
        f'</radialGradient>'
        f'</defs>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#{tag}_bggrad)"/>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#{tag}_vig)"/>',
        # Soft Kalari mud-pit horizon wash
        f'<path d="M 0 {_fmt(ground_y)} Q {_fmt(W*0.5)} {_fmt(ground_y - H*0.022)} {W} {_fmt(ground_y)} '
        f'L {W} {H} L 0 {H} Z" fill="{DUST_TAN}" fill-opacity="0.34"/>',
        f'<path d="M {_fmt(W*0.04)} {_fmt(ground_y + 4)} Q {_fmt(W*0.5)} {_fmt(ground_y - 6)} '
        f'{_fmt(W*0.96)} {_fmt(ground_y + 4)}" fill="none" stroke="{UMBER_INK}" '
        f'stroke-width="2.2" stroke-opacity="0.32" stroke-linecap="round"/>',
    ]

    # Ground contact shadows shrinking naturally with jump height
    for sx, jy, sid in ((ax, jump_a, "sa"), (bx, jump_b, "sb")):
        lift = max(0.0, -jy)
        shrink = _clamp(1.0 - lift / 260.0, 0.38, 1.0)
        rx = W * 0.068 * shrink
        ry = H * 0.017 * shrink
        op = 0.30 * shrink
        sx_c = _clamp(sx, W * 0.08, W * 0.92)
        parts.append(
            f'<ellipse id="{tag}_{sid}" cx="{_fmt(sx_c)}" cy="{_fmt(ground_y + H*0.042)}" '
            f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="{UMBER_INK}" fill-opacity="{_fmt(op)}"/>'
        )
    return "\n".join(parts)


def _bounded_foot_dust_svg(
    cx: float,
    cy: float,
    intensity: float,
    facing: int,
    scale: float,
    phase: float,
    W: int,
    H: int,
    uid: str,
) -> str:
    """Render warm-crayon foot dust strictly capped by MAX_DUST_SCALE (0.65)."""
    eff = _clamp(intensity, 0.0, MAX_DUST_SCALE)
    if eff <= 0.04:
        return ""
    _, step_idx, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0) * eff
    parts: List[str] = [f'<g id="{uid}" opacity="{_fmt(0.45 + 0.35 * (eff / MAX_DUST_SCALE))}">']
    for i in range(4):
        dx = -facing * (18.0 + i * 24.0) * sc + bsin * 3.5 * (i % 2)
        dy = -(6.0 + i * 9.0) * sc + bcos * 2.5
        px = _clamp(cx + dx, 24.0, W - 24.0)
        py = _clamp(cy + dy, 24.0, H - 16.0)
        rx = (16.0 + i * 7.5) * sc
        ry = (9.0 + i * 4.2) * sc
        col = DUST_TAN if i % 2 == 0 else DUST_OCHRE
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'fill="{col}" fill-opacity="{_fmt(0.62 - i * 0.11)}" '
            f'stroke="{UMBER_INK}" stroke-width="1.3" stroke-opacity="0.32"/>'
        )
    # Crisp 2-line speed scuff streaks
    sx0 = _clamp(cx - facing * 8.0 * sc, 20.0, W - 20.0)
    sx1 = _clamp(cx - facing * 66.0 * sc, 20.0, W - 20.0)
    sy0 = _clamp(cy - 3.0, 20.0, H - 14.0)
    parts.append(
        f'<path d="M {_fmt(sx0)} {_fmt(sy0)} Q {_fmt((sx0+sx1)*0.5)} {_fmt(sy0 - 8*sc)} '
        f'{_fmt(sx1)} {_fmt(sy0 - 4*sc)}" fill="none" stroke="{DUST_SHADOW}" '
        f'stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.52"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Signature FX & Weapon Renderers for Each of the 6 Movesets
# ---------------------------------------------------------------------------


def _render_simha_pounce_fx(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Kalaripayattu Simha-Vadivu Pounce."""
    _, _, bsin, bcos = _on_twos_boil(phase)
    leap_env = math.sin(_clamp((phase - 0.18) / 0.72, 0.0, 1.0) * math.pi)
    sc = _sanitize_float(scale, 1.0)

    # Back FX: golden lion-leap momentum streaks behind attacker
    back: List[str] = [f'<g id="{tag}_simha_back">']
    for i in range(4):
        y_off = (-52.0 + i * 34.0) * sc + bsin * 3.0
        x0 = _clamp(ax - (175.0 - i * 22.0) * sc, 22.0, W - 22.0)
        x1 = _clamp(ax + (35.0 + i * 12.0) * sc, 22.0, W - 22.0)
        yy = _clamp(ay + y_off, 24.0, H - 24.0)
        back.append(
            f'<path d="M {_fmt(x0)} {_fmt(yy + 12*sc)} Q {_fmt((x0+x1)*0.5)} {_fmt(yy - 6*sc)} '
            f'{_fmt(x1)} {_fmt(yy)}" fill="none" stroke="{GOLD_BRIGHT if i%2==0 else FLAME_WARM}" '
            f'stroke-width="{_fmt((4.5 - i*0.6)*sc)}" stroke-opacity="{_fmt(0.28 + 0.45*leap_env)}" '
            f'stroke-linecap="round"/>'
        )
    back.append("</g>")

    # Front FX: Churika dagger + Simha-Vadivu tiger-claw golden slash arcs
    hx = _clamp(ax + (115.0 if view != "front" else 56.0) * sc, 40.0, W - 40.0)
    hy = _clamp(ay - 12.0 * sc, 40.0, H - 40.0)
    tx = _clamp(hx + (86.0 if view != "front" else 42.0) * sc, 30.0, W - 30.0)
    ty = _clamp(hy - 18.0 * sc, 30.0, H - 30.0)

    front: List[str] = [f'<g id="{tag}_simha_front">']
    # Churika dagger blade
    front.append(
        f'<path d="M {_fmt(hx)} {_fmt(hy + 7*sc)} L {_fmt(tx)} {_fmt(ty)} '
        f'L {_fmt(hx + 6*sc)} {_fmt(hy - 8*sc)} Z" fill="{WOOTZ_LIGHT}" '
        f'stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    front.append(
        f'<line x1="{_fmt(hx + 4*sc)}" y1="{_fmt(hy)}" x2="{_fmt(tx - 6*sc)}" y2="{_fmt(ty + 1*sc)}" '
        f'stroke="{WARM_CREAM}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    # Brass pommel & guard
    front.append(
        f'<rect x="{_fmt(hx - 14*sc)}" y="{_fmt(hy - 11*sc)}" width="{_fmt(14*sc)}" height="{_fmt(22*sc)}" '
        f'rx="{_fmt(4*sc)}" fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="2"/>'
    )
    # Triple Simha-claw strike arcs ahead of palm/blade
    if leap_env > 0.12:
        for k in (-1, 0, 1):
            c_y = _clamp(hy + k * 24.0 * sc + bcos * 3.0, 26.0, H - 26.0)
            c_x0 = _clamp(hx + 16.0 * sc, 24.0, W - 24.0)
            c_x1 = _clamp(min(bx - 12.0 * sc, hx + 158.0 * sc), 30.0, W - 24.0)
            front.append(
                f'<path d="M {_fmt(c_x0)} {_fmt(c_y + 10*sc)} '
                f'Q {_fmt((c_x0+c_x1)*0.5)} {_fmt(c_y - 26*sc)} {_fmt(c_x1)} {_fmt(c_y - 4*sc)}" '
                f'fill="none" stroke="{GOLD_LIGHT if k==0 else EMBER_VERMILION}" '
                f'stroke-width="{_fmt((6.0 - abs(k)*1.4)*sc)}" stroke-linecap="round" '
                f'stroke-opacity="{_fmt(0.42 + 0.50*leap_env)}"/>'
            )
    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def _render_urumi_whirlwind_fx(
    ax: float,
    ay: float,
    face_center: Tuple[float, float],
    face_radius: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Kerala Urumi 360-deg whip-sword tornado.

    Enforces a strict face-clear corridor so no ribbon or smear occludes face/crown.
    """
    snapped, step_idx, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0)
    spin_ang = snapped * math.pi * 2.0

    # 3 concentric flexible Urumi whip-sword ribbon orbits (waist, chest/shoulder, high halo)
    orbits = [
        (ay + 58.0 * sc, 224.0 * sc, 48.0 * sc, -8.0, GOLD_BRIGHT, WOOTZ_LIGHT, 6.8),
        (ay + 4.0 * sc, 256.0 * sc, 56.0 * sc, 6.0, TEMPLE_GOLD, WARM_CREAM, 7.6),
        (ay - 62.0 * sc, 204.0 * sc, 44.0 * sc, -11.0, EMBER_VERMILION, GOLD_LIGHT, 5.6),
    ]
    if view == "front":
        orbits = [
            (ay + 52.0 * sc, 224.0 * sc, 58.0 * sc, -6.0, GOLD_BRIGHT, WOOTZ_LIGHT, 5.4),
            (ay + 2.0 * sc, 256.0 * sc, 66.0 * sc, 5.0, TEMPLE_GOLD, WARM_CREAM, 6.2),
            (ay - 68.0 * sc, 206.0 * sc, 48.0 * sc, -9.0, EMBER_VERMILION, GOLD_LIGHT, 4.6),
        ]

    back: List[str] = [f'<g id="{tag}_urumi_back">']
    front: List[str] = [f'<g id="{tag}_urumi_front">']

    for oi, (cy_o, rx, ry, tilt_deg, col_outer, col_core, base_w) in enumerate(orbits):
        tilt = math.radians(tilt_deg)
        ct, st = math.cos(tilt), math.sin(tilt)
        n_seg = 28
        # Build back half (theta in pi..2pi) and front half (theta in 0..pi)
        for is_front in (False, True):
            t_start = 0.0 if is_front else math.pi
            t_end = math.pi if is_front else 2.0 * math.pi
            pts: List[Tuple[float, float, float]] = []
            for s in range(n_seg + 1):
                u = s / float(n_seg)
                th = t_start + (t_end - t_start) * u
                wobble = (1.0 + 0.055 * math.sin(th * 3.0 + spin_ang + oi * 1.4))
                lx = rx * wobble * math.cos(th)
                ly = ry * wobble * math.sin(th)
                px = _clamp(ax + lx * ct - ly * st + bsin * 2.2, 22.0, W - 22.0)
                py = _clamp(cy_o + lx * st + ly * ct + bcos * 1.8, 22.0, H - 22.0)
                fcw = _face_clear_weight(px, py, face_center, face_radius) if is_front else 1.0
                pts.append((px, py, fcw))

            target = front if is_front else back
            # Draw segmented ribbon honoring face-clear corridor opacity
            for s in range(n_seg):
                x0, y0, w0 = pts[s]
                x1, y1, w1 = pts[s + 1]
                clear_w = min(w0, w1)
                if is_front and clear_w < 0.06:
                    continue
                taper = math.sin((s + 0.5) / float(n_seg) * math.pi)
                sw_outer = max(1.6, base_w * sc * (0.45 + 0.65 * taper))
                sw_core = max(1.0, sw_outer * 0.44)
                op = (0.86 if is_front else 0.54) * clear_w
                target.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{col_outer}" stroke-width="{_fmt(sw_outer)}" '
                    f'stroke-opacity="{_fmt(op)}" stroke-linecap="round"/>'
                )
                target.append(
                    f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                    f'stroke="{col_core}" stroke-width="{_fmt(sw_core)}" '
                    f'stroke-opacity="{_fmt(op * 0.92)}" stroke-linecap="round"/>'
                )

    # Urumi brass hilt near attacker's lead hand
    hilt_x = _clamp(ax + 68.0 * sc, 36.0, W - 36.0)
    hilt_y = _clamp(ay + 8.0 * sc, 36.0, H - 36.0)
    front.append(
        f'<g id="{tag}_urumi_hilt">'
        f'<ellipse cx="{_fmt(hilt_x)}" cy="{_fmt(hilt_y)}" rx="{_fmt(13*sc)}" ry="{_fmt(8*sc)}" '
        f'fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{_fmt(hilt_x)}" cy="{_fmt(hilt_y)}" r="{_fmt(4.2*sc)}" fill="{CRIMSON}"/>'
        f'</g>'
    )

    # Crisp golden-steel spark glints orbiting outside the face-clear corridor
    for k in range(8):
        ang = spin_ang + k * (math.pi / 4.0)
        sx = _clamp(ax + math.cos(ang) * 238.0 * sc, 24.0, W - 24.0)
        sy = _clamp(ay + math.sin(ang) * 78.0 * sc, 24.0, H - 24.0)
        fcw = _face_clear_weight(sx, sy, face_center, face_radius)
        if fcw < 0.35:
            continue
        r = (5.5 + (k % 3) * 2.2) * sc
        front.append(
            f'<path d="M {_fmt(sx - r)} {_fmt(sy)} L {_fmt(sx)} {_fmt(sy - r*1.3)} '
            f'L {_fmt(sx + r)} {_fmt(sy)} L {_fmt(sx)} {_fmt(sy + r*1.3)} Z" '
            f'fill="{GOLD_LIGHT}" fill-opacity="{_fmt(0.88 * fcw)}" '
            f'stroke="{BRASS_DEEP}" stroke-width="1.1"/>'
        )

    back.append("</g>")
    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def _render_pata_lunge_fx(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Maratha Pata Gauntlet-Sword Lunge."""
    _, _, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0)
    lunge = _smoothstep((phase - 0.12) / 0.36)

    gx = _clamp(ax + (82.0 if view != "front" else 34.0) * sc, 36.0, W - 120.0)
    gy = _clamp(ay - 6.0 * sc, 36.0, H - 36.0)
    blade_len = (235.0 if view != "front" else 135.0) * sc * (0.72 + 0.32 * lunge)
    tip_x = _clamp(gx + blade_len, 40.0, W - 26.0)
    tip_y = _clamp(gy + bsin * 1.5, 32.0, H - 32.0)

    back: List[str] = [f'<g id="{tag}_pata_back">']
    # Horizontal linear piercing speed lines
    for i in range(5):
        ly = _clamp(gy + (-48.0 + i * 24.0) * sc, 24.0, H - 24.0)
        lx0 = _clamp(ax - (170.0 - i * 18.0) * sc, 20.0, W - 20.0)
        lx1 = _clamp(tip_x - (20.0 + i * 10.0) * sc, 20.0, W - 20.0)
        back.append(
            f'<line x1="{_fmt(lx0)}" y1="{_fmt(ly)}" x2="{_fmt(lx1)}" y2="{_fmt(ly)}" '
            f'stroke="{GOLD_BRIGHT if i%2==0 else EMBER_VERMILION}" '
            f'stroke-width="{_fmt((3.6 - abs(i-2)*0.5)*sc)}" '
            f'stroke-opacity="{_fmt(0.28 + 0.48*lunge)}" stroke-linecap="round"/>'
        )
    back.append("</g>")

    front: List[str] = [f'<g id="{tag}_pata_front">']
    # Authentic Maratha Pata gauntlet-shell covering forearm
    front.append(
        f'<path d="M {_fmt(gx - 42*sc)} {_fmt(gy - 14*sc)} '
        f'L {_fmt(gx + 14*sc)} {_fmt(gy - 18*sc)} '
        f'Q {_fmt(gx + 26*sc)} {_fmt(gy)} {_fmt(gx + 14*sc)} {_fmt(gy + 18*sc)} '
        f'L {_fmt(gx - 42*sc)} {_fmt(gy + 14*sc)} Z" '
        f'fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    # Embossed Maratha brass chevron on gauntlet
    front.append(
        f'<path d="M {_fmt(gx - 28*sc)} {_fmt(gy - 8*sc)} L {_fmt(gx - 6*sc)} {_fmt(gy)} '
        f'L {_fmt(gx - 28*sc)} {_fmt(gy + 8*sc)}" fill="none" stroke="{CRIMSON_DEEP}" '
        f'stroke-width="2.2" stroke-linecap="round"/>'
    )
    # Long double-edged straight Pata steel blade
    front.append(
        f'<path d="M {_fmt(gx + 14*sc)} {_fmt(gy - 9*sc)} '
        f'L {_fmt(tip_x - 18*sc)} {_fmt(tip_y - 6*sc)} '
        f'L {_fmt(tip_x)} {_fmt(tip_y)} '
        f'L {_fmt(tip_x - 18*sc)} {_fmt(tip_y + 6*sc)} '
        f'L {_fmt(gx + 14*sc)} {_fmt(gy + 9*sc)} Z" '
        f'fill="{WOOTZ_LIGHT}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
    )
    front.append(
        f'<line x1="{_fmt(gx + 16*sc)}" y1="{_fmt(gy)}" x2="{_fmt(tip_x - 10*sc)}" y2="{_fmt(tip_y)}" '
        f'stroke="{WARM_CREAM}" stroke-width="2.0" stroke-linecap="round"/>'
    )

    # Nested Mach-cone shockwave rings & conical pierce aura!
    if lunge > 0.15:
        cone_x0 = _clamp(tip_x + 12.0 * sc, 24.0, W - 20.0)
        cone_x1 = _clamp(tip_x - 155.0 * sc, 24.0, W - 20.0)
        cone_h = 74.0 * sc * lunge
        front.append(
            f'<path d="M {_fmt(cone_x1)} {_fmt(tip_y - cone_h)} '
            f'Q {_fmt(tip_x - 45*sc)} {_fmt(tip_y - cone_h*0.32)} {_fmt(cone_x0)} {_fmt(tip_y)} '
            f'Q {_fmt(tip_x - 45*sc)} {_fmt(tip_y + cone_h*0.32)} {_fmt(cone_x1)} {_fmt(tip_y + cone_h)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(5.0*sc)}" '
            f'stroke-opacity="{_fmt(0.82*lunge)}" stroke-linecap="round"/>'
        )
        for ri in range(3):
            rx_ring = (14.0 + ri * 9.0) * sc
            ry_ring = (34.0 + ri * 18.0) * sc * lunge
            cx_ring = _clamp(tip_x - (22.0 + ri * 46.0) * sc + bcos * 2.0, 26.0, W - 26.0)
            front.append(
                f'<ellipse cx="{_fmt(cx_ring)}" cy="{_fmt(tip_y)}" '
                f'rx="{_fmt(rx_ring)}" ry="{_fmt(ry_ring)}" fill="none" '
                f'stroke="{EMBER_VERMILION if ri==1 else GOLD_BRIGHT}" '
                f'stroke-width="{_fmt((3.4 - ri*0.6)*sc)}" '
                f'stroke-opacity="{_fmt((0.76 - ri*0.18)*lunge)}"/>'
            )
    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def _render_malla_throw_fx(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Malla-Yuddha Hip-Leverage Shoulder Throw."""
    _, _, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0)
    arc_env = math.sin(_clamp((phase - 0.18) / 0.72, 0.0, 1.0) * math.pi)

    # Parabolic over-the-shoulder throw trajectory arc behind characters
    p0x = _clamp(ax + 150.0 * sc, 36.0, W - 36.0)
    p0y = _clamp(ay + 40.0 * sc, 36.0, H - 36.0)
    ctrl_x = _clamp(ax + 12.0 * sc, 40.0, W - 40.0)
    ctrl_y = _clamp(ay - 220.0 * sc, 32.0, H - 32.0)
    p1x = _clamp(ax - 175.0 * sc, 36.0, W - 36.0)
    p1y = _clamp(ay + 12.0 * sc, 36.0, H - 36.0)

    back: List[str] = [f'<g id="{tag}_malla_back">']
    for k, (col, w, op) in enumerate(
        ((EMBER_VERMILION, 11.0, 0.34), (GOLD_BRIGHT, 6.2, 0.72), (WARM_CREAM, 2.8, 0.76))
    ):
        dy = (k - 1) * 5.0 * sc + bsin * 2.0
        back.append(
            f'<path d="M {_fmt(p0x)} {_fmt(p0y + dy)} Q {_fmt(ctrl_x)} {_fmt(ctrl_y + dy)} '
            f'{_fmt(p1x)} {_fmt(p1y + dy)}" fill="none" stroke="{col}" '
            f'stroke-width="{_fmt(w*sc)}" stroke-opacity="{_fmt(op * (0.35 + 0.65*arc_env))}" '
            f'stroke-linecap="round"/>'
        )
    back.append("</g>")

    # Front FX: grapple hip-fulcrum burst & airborne speed streaks around thrown opponent
    front: List[str] = [f'<g id="{tag}_malla_front">']
    fulc_x = _clamp(ax + 18.0 * sc, 30.0, W - 30.0)
    fulc_y = _clamp(ay - 12.0 * sc, 30.0, H - 30.0)
    if arc_env > 0.10:
        for i in range(8):
            ang = i * (math.pi / 4.0) + bcos * 0.12
            r0 = 16.0 * sc
            r1 = (44.0 + (i % 2) * 18.0) * sc * arc_env
            x0 = _clamp(fulc_x + math.cos(ang) * r0, 20.0, W - 20.0)
            y0 = _clamp(fulc_y + math.sin(ang) * r0, 20.0, H - 20.0)
            x1 = _clamp(fulc_x + math.cos(ang) * r1, 20.0, W - 20.0)
            y1 = _clamp(fulc_y + math.sin(ang) * r1, 20.0, H - 20.0)
            front.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{GOLD_LIGHT if i%2==0 else FLAME_WARM}" '
                f'stroke-width="{_fmt(3.4*sc)}" stroke-opacity="{_fmt(0.84*arc_env)}" '
                f'stroke-linecap="round"/>'
            )
    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def _render_silambam_vortex_fx(
    ax: float,
    ay: float,
    face_center: Tuple[float, float],
    face_radius: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Tamil Silambam Figure-8 Staff Vortex."""
    snapped, step_idx, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0)
    spin = snapped * math.pi * 2.0

    # Center the circular deflection vortex slightly forward of the warrior's lead hand
    vcx = _clamp(ax + (76.0 if view != "front" else 20.0) * sc, 70.0, W - 70.0)
    vcy = _clamp(ay + 12.0 * sc, 70.0, H - 70.0)
    rx = (138.0 if view == "side" else (154.0 if view == "three_quarter" else 172.0)) * sc
    ry = (152.0 if view == "side" else (158.0 if view == "three_quarter" else 166.0)) * sc

    back: List[str] = [f'<g id="{tag}_silambam_back">']
    # Soft warm golden-amber deflection barrier disc
    back.append(
        f'<ellipse cx="{_fmt(vcx)}" cy="{_fmt(vcy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
        f'fill="{GOLD_LIGHT}" fill-opacity="0.18" stroke="{TEMPLE_GOLD}" '
        f'stroke-width="{_fmt(4.0*sc)}" stroke-opacity="0.62" stroke-dasharray="18 10"/>'
    )
    back.append("</g>")

    front: List[str] = [f'<g id="{tag}_silambam_front">']
    # Figure-8 (lemniscate) high-speed bamboo staff blur path
    lem_pts: List[str] = []
    for s in range(37):
        t = (s / 36.0) * math.pi * 2.0 + spin * 0.5
        denom = 1.0 + math.sin(t) ** 2
        lx = (rx * 0.92 * math.cos(t)) / denom
        ly = (ry * 0.86 * math.sin(t) * math.cos(t)) / denom
        px = _clamp(vcx + lx + bsin * 2.0, 22.0, W - 22.0)
        py = _clamp(vcy + ly + bcos * 2.0, 22.0, H - 22.0)
        lem_pts.append(f"{'M' if s == 0 else 'L'} {_fmt(px)} {_fmt(py)}")
    lem_d = " ".join(lem_pts) + " Z"
    front.append(
        f'<path d="{lem_d}" fill="none" stroke="{AMBER_DEEP}" '
        f'stroke-width="{_fmt(11.0*sc)}" stroke-opacity="0.34" stroke-linejoin="round"/>'
    )
    front.append(
        f'<path d="{lem_d}" fill="none" stroke="{GOLD_BRIGHT}" '
        f'stroke-width="{_fmt(5.4*sc)}" stroke-opacity="0.78" stroke-linejoin="round"/>'
    )

    # Outer swirling circular deflection arcs (on-twos smear blades)
    for k in range(4):
        a0 = spin + k * (math.pi * 0.5)
        a1 = a0 + math.pi * 0.34
        arc_pts = []
        for j in range(9):
            ang = a0 + (a1 - a0) * (j / 8.0)
            px = _clamp(vcx + math.cos(ang) * rx, 20.0, W - 20.0)
            py = _clamp(vcy + math.sin(ang) * ry, 20.0, H - 20.0)
            arc_pts.append(f"{'M' if j == 0 else 'L'} {_fmt(px)} {_fmt(py)}")
        front.append(
            f'<path d="{" ".join(arc_pts)}" fill="none" '
            f'stroke="{WARM_CREAM if k%2==0 else FLAME_WARM}" '
            f'stroke-width="{_fmt(4.6*sc)}" stroke-opacity="0.82" stroke-linecap="round"/>'
        )

    # Solid spinning Tamil Silambam bamboo staff with nodes & brass end-caps
    staff_ang = spin + 0.65
    half_len = 152.0 * sc
    sx0 = _clamp(vcx - math.cos(staff_ang) * half_len, 24.0, W - 24.0)
    sy0 = _clamp(vcy - math.sin(staff_ang) * half_len, 24.0, H - 24.0)
    sx1 = _clamp(vcx + math.cos(staff_ang) * half_len, 24.0, W - 24.0)
    sy1 = _clamp(vcy + math.sin(staff_ang) * half_len, 24.0, H - 24.0)
    front.append(
        f'<line x1="{_fmt(sx0)}" y1="{_fmt(sy0)}" x2="{_fmt(sx1)}" y2="{_fmt(sy1)}" '
        f'stroke="{INK}" stroke-width="{_fmt(11.5*sc)}" stroke-linecap="round"/>'
    )
    front.append(
        f'<line x1="{_fmt(sx0)}" y1="{_fmt(sy0)}" x2="{_fmt(sx1)}" y2="{_fmt(sy1)}" '
        f'stroke="{BAMBOO_MID}" stroke-width="{_fmt(7.6*sc)}" stroke-linecap="round"/>'
    )
    front.append(
        f'<line x1="{_fmt(sx0)}" y1="{_fmt(sy0)}" x2="{_fmt(sx1)}" y2="{_fmt(sy1)}" '
        f'stroke="{BAMBOO_LIGHT}" stroke-width="{_fmt(3.2*sc)}" stroke-linecap="round"/>'
    )
    # Bamboo internode rings + brass caps
    for frac in (0.04, 0.25, 0.50, 0.75, 0.96):
        nx = sx0 + (sx1 - sx0) * frac
        ny = sy0 + (sy1 - sy0) * frac
        col = TEMPLE_GOLD if frac in (0.04, 0.96) else BAMBOO_NODE
        front.append(
            f'<circle cx="{_fmt(nx)}" cy="{_fmt(ny)}" r="{_fmt((5.6 if frac in (0.04, 0.96) else 4.0)*sc)}" '
            f'fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        )

    # Spark deflections bouncing off the outer deflection rim
    for sp in range(6):
        ang = -0.8 + sp * 0.42 + bsin * 0.14
        bx_s = _clamp(vcx + math.cos(ang) * (rx * 1.02), 24.0, W - 24.0)
        by_s = _clamp(vcy + math.sin(ang) * (ry * 1.02), 24.0, H - 24.0)
        ex_s = _clamp(bx_s + math.cos(ang + 0.35) * 34.0 * sc, 20.0, W - 20.0)
        ey_s = _clamp(by_s + math.sin(ang + 0.35) * 34.0 * sc, 20.0, H - 20.0)
        front.append(
            f'<line x1="{_fmt(bx_s)}" y1="{_fmt(by_s)}" x2="{_fmt(ex_s)}" y2="{_fmt(ey_s)}" '
            f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(3.2*sc)}" stroke-linecap="round"/>'
        )
        front.append(
            f'<circle cx="{_fmt(bx_s)}" cy="{_fmt(by_s)}" r="{_fmt(4.4*sc)}" '
            f'fill="{WARM_CREAM}" stroke="{EMBER_VERMILION}" stroke-width="1.5"/>'
        )

    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def _render_marichil_aerial_fx(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    phase: float,
    scale: float,
    view: str,
    W: int,
    H: int,
    tag: str,
) -> Tuple[str, str]:
    """Return (back_fx_svg, front_fx_svg) for Kalaripayattu Marichil Aerial Somersault Slash."""
    _, _, bsin, bcos = _on_twos_boil(phase)
    sc = _sanitize_float(scale, 1.0)
    air_t = _clamp((phase - 0.08) / 0.80, 0.0, 1.0)
    arc = math.sin(air_t * math.pi)

    # Sweeping golden-crimson crescent somersault slash arc!
    cx = _clamp(ax + (58.0 if view != "front" else 16.0) * sc, 60.0, W - 60.0)
    cy = _clamp(ay + 12.0 * sc, 60.0, H - 60.0)
    r_out = 185.0 * sc
    r_in = 132.0 * sc

    back: List[str] = [f'<g id="{tag}_marichil_back">']
    # Somersault motion ribbon ring
    ring_pts = []
    for s in range(21):
        ang = math.radians(-165.0 + s * 13.5)
        px = _clamp(cx + math.cos(ang) * (r_in * 0.92), 22.0, W - 22.0)
        py = _clamp(cy + math.sin(ang) * (r_in * 0.82), 22.0, H - 22.0)
        ring_pts.append(f"{'M' if s == 0 else 'L'} {_fmt(px)} {_fmt(py)}")
    back.append(
        f'<path d="{" ".join(ring_pts)}" fill="none" stroke="{GOLD_BRIGHT}" '
        f'stroke-width="{_fmt(9.0*sc)}" stroke-opacity="{_fmt(0.28 + 0.44*arc)}" '
        f'stroke-linecap="round"/>'
    )
    back.append("</g>")

    front: List[str] = [f'<g id="{tag}_marichil_front">']
    # Tapered blazing crescent blade slash ribbon
    outer_pts: List[str] = []
    inner_pts: List[str] = []
    for s in range(17):
        u = s / 16.0
        ang = math.radians(-130.0 + u * 185.0)
        thick = math.sin(u * math.pi)
        ro = r_in + (r_out - r_in) * (0.25 + 0.75 * thick)
        ri = r_in - 8.0 * sc * thick
        ox = _clamp(cx + math.cos(ang) * ro + bsin * 2.0, 22.0, W - 22.0)
        oy = _clamp(cy + math.sin(ang) * ro * 0.86 + bcos * 2.0, 22.0, H - 22.0)
        ix = _clamp(cx + math.cos(ang) * ri, 22.0, W - 22.0)
        iy = _clamp(cy + math.sin(ang) * ri * 0.86, 22.0, H - 22.0)
        outer_pts.append(f"{'M' if s == 0 else 'L'} {_fmt(ox)} {_fmt(oy)}")
        inner_pts.append(f"L {_fmt(ix)} {_fmt(iy)}")
    inner_pts.reverse()
    crescent_d = " ".join(outer_pts + inner_pts) + " Z"
    front.append(
        f'<path d="{crescent_d}" fill="{GOLD_LIGHT}" fill-opacity="{_fmt(0.42 + 0.46*arc)}" '
        f'stroke="{EMBER_VERMILION}" stroke-width="2.2" stroke-linejoin="round"/>'
    )

    # Curved Khadga / Talwar sword tip at leading edge of slash
    lead_ang = math.radians(-130.0 + min(1.0, air_t + 0.15) * 185.0)
    hx = _clamp(cx + math.cos(lead_ang - 0.32) * (r_in * 0.72), 34.0, W - 34.0)
    hy = _clamp(cy + math.sin(lead_ang - 0.32) * (r_in * 0.64), 34.0, H - 34.0)
    tx = _clamp(cx + math.cos(lead_ang) * (r_out * 1.02), 26.0, W - 26.0)
    ty = _clamp(cy + math.sin(lead_ang) * (r_out * 0.88), 26.0, H - 26.0)
    mx = (hx + tx) * 0.5 + math.cos(lead_ang + 0.8) * 16.0 * sc
    my = (hy + ty) * 0.5 + math.sin(lead_ang + 0.8) * 16.0 * sc
    front.append(
        f'<path d="M {_fmt(hx)} {_fmt(hy)} Q {_fmt(mx)} {_fmt(my)} {_fmt(tx)} {_fmt(ty)} '
        f'Q {_fmt(mx - 8*sc)} {_fmt(my + 8*sc)} {_fmt(hx + 6*sc)} {_fmt(hy + 8*sc)} Z" '
        f'fill="{WOOTZ_LIGHT}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    front.append(
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(7.0*sc)}" '
        f'fill="{TEMPLE_GOLD}" stroke="{INK}" stroke-width="1.8"/>'
    )

    front.append("</g>")
    return "\n".join(back), "\n".join(front)


def martial_move_fx_svg(
    move: str = "kalari_urumi_whirlwind",
    phase: float = 0.5,
    ax: float = 460.0,
    ay: float = 360.0,
    bx: float = 820.0,
    by: float = 360.0,
    scale: float = 1.0,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    face_center: Optional[Tuple[float, float]] = None,
    face_radius: float = 48.0,
    uid: Optional[str] = None,
) -> str:
    """Return combined weapon & kinetic FX SVG fragment for a martial arts moveset."""
    mv = _norm_move(move)
    p = _sanitize_phase(phase, 0.5)
    vw = _norm_view(view)
    tag = _clean_uid(uid, prefix="svmfx")
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(240, int(_sanitize_float(height, 720)))
    fc = face_center if face_center is not None else (ax, ay - 96.0 * scale)

    if mv == "kalari_simha_pounce":
        b, f = _render_simha_pounce_fx(ax, ay, bx, by, p, scale, vw, W, H, tag)
    elif mv == "kalari_urumi_whirlwind":
        b, f = _render_urumi_whirlwind_fx(ax, ay, fc, face_radius, p, scale, vw, W, H, tag)
    elif mv == "kalari_pata_lunge":
        b, f = _render_pata_lunge_fx(ax, ay, bx, by, p, scale, vw, W, H, tag)
    elif mv == "malla_shoulder_throw":
        b, f = _render_malla_throw_fx(ax, ay, bx, by, p, scale, vw, W, H, tag)
    elif mv == "silambam_staff_vortex":
        b, f = _render_silambam_vortex_fx(ax, ay, fc, face_radius, p, scale, vw, W, H, tag)
    else:
        b, f = _render_marichil_aerial_fx(ax, ay, bx, by, p, scale, vw, W, H, tag)
    return f"{b}\n{f}"


# ---------------------------------------------------------------------------
# SVG ID Deduplication & Character Extraction Helpers
# ---------------------------------------------------------------------------


def _extract_char_svg(char_obj: Any) -> str:
    if char_obj is None:
        return ""
    for meth in ("to_svg", "render", "svg"):
        fn = getattr(char_obj, meth, None)
        if callable(fn):
            out = str(fn())
            # Strip nested <svg> wrapper if present
            out = re.sub(r"^\s*<svg[^>]*>", "", out)
            out = re.sub(r"</svg>\s*$", "", out)
            return out
    return str(char_obj)


def _dedupe_svg_ids(svg_body: str, tag: str) -> str:
    """Ensure zero duplicate `id="..."` attributes across the entire SVG document.

    Preserves canonical `crayon_human.DEFS` filter IDs (`crayon`, `bgcrayon`, `paper`)
    in `<defs>` and namespaces any collisions cleanly.
    """
    seen: Dict[str, int] = {"crayon": 1, "bgcrayon": 1, "paper": 1}

    def _repl(match: re.Match) -> str:
        orig = match.group(1)
        if orig not in seen:
            seen[orig] = 1
            return match.group(0)
        seen[orig] += 1
        return f'id="{orig}_{tag}_{seen[orig]}"'

    return _ID_ATTR_RE.sub(_repl, svg_body)


def _safe_place_char(char_obj: Any, x: float, y: float, scale: float, flip: bool = False) -> None:
    if char_obj is None:
        return
    place_fn = getattr(char_obj, "place", None)
    if callable(place_fn):
        try:
            place_fn(x=x, y=y, scale=scale, flip=flip)
            return
        except TypeError:
            try:
                place_fn(x, y, scale=scale)
                return
            except Exception:
                pass


def _build_warrior(
    name: str,
    pose: Dict[str, Any],
    view: str,
    facing: int,
    uid: str,
) -> Any:
    lck = _try_import_lck()
    if lck is not None:
        try:
            return lck._build_kick_character(
                name, pose, view=view, facing=facing, unarmed=True, uid=uid
            )
        except Exception:
            pass
    ch = _import_crayon_human()
    return ch.Figure(
        skin="#d8a272",
        dhoti="#b83228",
        hair="#2a1f45",
        facing=facing,
        view=view,
    )


# ---------------------------------------------------------------------------
# Main Public Frame Renderer
# ---------------------------------------------------------------------------


def martial_arts_move_frame(
    attacker: str = "durga",
    defender: str = "mahisha",
    move: str = "kalari_urumi_whirlwind",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a standalone `<svg>` frame of an authentic Indian martial arts moveset.

    Guarantees:
      - Includes `crayon_human.DEFS` in `<defs>` (zero dangling `#crayon` refs).
      - Zero duplicate SVG IDs.
      - Zero border clipping across all 6 moves x 3 views (`side`, `3/4`, `front`).
      - 100% `NaN`/`Inf` safe.
      - 12 Hz on-twos smear boil and bounded foot dust (`MAX_DUST_SCALE = 0.65`).
      - Saree-aware flowing *veeragachche*/*nivi* drape for female warriors.
    """
    ch = _import_crayon_human()
    skd = _try_import_saree()

    mv = _norm_move(move)
    p = _sanitize_phase(phase, 0.5)
    vw = _norm_view(view)
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(240, int(_sanitize_float(height, 720)))
    tag = _clean_uid(uid, prefix="svm")
    bg_col = _sanitize_bg(bg, PARCHMENT)

    att_facing = 1
    def_facing = -1

    pose_a = martial_move_pose_dict(mv, p, role="attacker", view=vw, facing=att_facing)
    pose_b = martial_move_pose_dict(mv, p, role="defender", view=vw, facing=def_facing)

    char_a = _build_warrior(attacker, pose_a, view=vw, facing=att_facing, uid=f"{tag}_ca")
    char_b = _build_warrior(defender, pose_b, view=vw, facing=def_facing, uid=f"{tag}_cb")

    # Composition-safe scaling & placement across all 3 views
    unit = min(W / 1280.0, H / 720.0)
    base_scale = unit * 0.325
    base_y = H * 0.375

    if vw == "three_quarter":
        scale_a = base_scale * 1.02
        scale_b = base_scale * 0.92
        sep = 0.145 if mv != "malla_shoulder_throw" else 0.088
        ax = W * (0.48 - sep)
        bx = W * (0.50 + sep)
        ay_base = base_y + H * 0.012
        by_base = base_y - H * 0.020
    elif vw == "front":
        scale_a = base_scale * 1.02
        scale_b = base_scale * 0.84
        ax = W * (0.42 if mv != "malla_shoulder_throw" else 0.48)
        bx = W * (0.74 if mv != "malla_shoulder_throw" else 0.62)
        ay_base = base_y + H * 0.012
        by_base = base_y - H * 0.028
    else:  # side
        scale_a = base_scale
        scale_b = base_scale
        sep = 0.155 if mv != "malla_shoulder_throw" else 0.085
        ax = W * (0.48 - sep)
        bx = W * (0.50 + sep)
        ay_base = base_y
        by_base = base_y

    kin_a = pose_a.get("kinematics") or {}
    kin_b = pose_b.get("kinematics") or {}

    jump_a_px = _sanitize_float(pose_a.get("jump_y", 0.0), 0.0) * scale_a
    jump_b_px = _sanitize_float(pose_b.get("jump_y", 0.0), 0.0) * scale_b
    recoil_b = _sanitize_float(kin_b.get("recoil_dx_px", 0.0), 0.0) * unit

    # Forward lunge advance for Simha Pounce & Pata Lunge
    adv_a = 0.0
    if mv == "kalari_simha_pounce":
        adv_a = 72.0 * unit * _smoothstep((p - 0.25) / 0.40)
    elif mv == "kalari_pata_lunge":
        adv_a = 64.0 * unit * _smoothstep((p - 0.14) / 0.34)
    elif mv == "kalari_marichil_aerial_slash":
        adv_a = 54.0 * unit * _smoothstep((p - 0.12) / 0.65)

    ax_eff = _clamp(ax + adv_a, W * 0.16, W * 0.72)
    bx_eff = _clamp(bx + recoil_b, W * 0.18, W * 0.85)
    ay_eff = _clamp(ay_base + jump_a_px, H * 0.21, H * 0.48)
    by_eff = _clamp(by_base + jump_b_px, H * (0.31 if mv == "malla_shoulder_throw" else 0.18), H * 0.48)

    _safe_place_char(char_a, ax_eff, ay_eff, scale=scale_a, flip=False)
    _safe_place_char(char_b, bx_eff, by_eff, scale=scale_b, flip=False)

    # Approximate hip, shoulder, and head-face centers for FX & face-clear corridor
    hip_ay = ay_eff + 560.0 * scale_a
    hip_by = by_eff + 560.0 * scale_b
    torso_ay = ay_eff + 310.0 * scale_a
    torso_by = by_eff + 310.0 * scale_b
    face_center = (ax_eff, ay_eff + 78.0 * scale_a)
    face_radius = 162.0 * scale_a

    # Build move-specific back & front weapon/FX layers
    if mv == "kalari_simha_pounce":
        fx_back, fx_front = _render_simha_pounce_fx(
            ax_eff, torso_ay, bx_eff, torso_by, p, unit, vw, W, H, tag
        )
    elif mv == "kalari_urumi_whirlwind":
        fx_back, fx_front = _render_urumi_whirlwind_fx(
            ax_eff, torso_ay, face_center, face_radius, p, unit, vw, W, H, tag
        )
    elif mv == "kalari_pata_lunge":
        fx_back, fx_front = _render_pata_lunge_fx(
            ax_eff, torso_ay, bx_eff, torso_by, p, unit, vw, W, H, tag
        )
    elif mv == "malla_shoulder_throw":
        fx_back, fx_front = _render_malla_throw_fx(
            ax_eff, torso_ay, bx_eff, torso_by, p, unit, vw, W, H, tag
        )
    elif mv == "silambam_staff_vortex":
        fx_back, fx_front = _render_silambam_vortex_fx(
            ax_eff, torso_ay, face_center, face_radius, p, unit, vw, W, H, tag
        )
    else:
        fx_back, fx_front = _render_marichil_aerial_fx(
            ax_eff, torso_ay, bx_eff, torso_by, p, unit, vw, W, H, tag
        )

    # Saree-aware flowing veeragachche / nivi drape for female warriors
    saree_pallu_svg = ""
    saree_pleats_svg = ""
    payal_svg = ""
    if _is_female_warrior(attacker) and skd is not None:
        saree_style = MARTIAL_MOVESETS[mv]["default_saree_style"]
        sari_col, zari_col, _ = skd.CANON_SAREE_PALETTES.get(
            str(attacker).strip().lower(), (CRIMSON, ZARI_GOLD, CRIMSON_DEEP)
        )
        shoulder_xy = (ax_eff - 22.0 * unit, ay_eff + 185.0 * scale_a)
        hip_xy = (ax_eff, hip_ay)
        stand_ank = (ax_eff - 32.0 * unit, _clamp(hip_ay + 190.0 * scale_a, 40.0, H - 28.0))
        lead_knee = (ax_eff + 48.0 * unit, _clamp(hip_ay + 72.0 * scale_a, 40.0, H - 36.0))
        lead_ank = (ax_eff + 74.0 * unit, _clamp(hip_ay + 165.0 * scale_a, 40.0, H - 28.0))
        avail_left = max(44.0, shoulder_xy[0] - W * 0.04)
        pallu_inten = min(1.0 * unit, avail_left / 220.0)
        try:
            saree_pallu_svg = skd.render_pallu_motion_trail(
                shoulder_xy,
                phase=p,
                facing=att_facing,
                sari_col=sari_col,
                zari_col=zari_col,
                intensity=pallu_inten,
                view=vw,
                uid=f"{tag}_pal",
            )
            saree_pleats_svg = skd.render_saree_kick_pleats(
                hip_xy=hip_xy,
                stand_ankle_xy=stand_ank,
                kick_knee_xy=lead_knee,
                kick_ankle_xy=lead_ank,
                sari_col=sari_col,
                zari_col=zari_col,
                style=saree_style,
                phase=p,
                facing=att_facing,
                view=vw,
                uid=f"{tag}_srp",
            )
            if mv in ("kalari_marichil_aerial_slash", "kalari_simha_pounce"):
                payal_svg = skd.render_payal_strike_glint(
                    lead_ank, phase=p, scale=unit * 0.88, uid=f"{tag}_pyl"
                )
        except Exception:
            pass

    # Rotation transforms for attacker & defender (e.g., Marichil flip / Malla throw)
    att_rot = _sanitize_float(kin_a.get("body_rot_deg", 0.0), 0.0) + _sanitize_float(
        kin_a.get("body_tilt_deg", 0.0), 0.0
    ) * 0.55
    def_rot = _sanitize_float(kin_b.get("body_rot_deg", 0.0), 0.0) + _sanitize_float(
        kin_b.get("body_tilt_deg", 0.0), 0.0
    ) * 0.55

    att_rot_attr = (
        f' transform="rotate({_fmt(att_rot)} {_fmt(ax_eff)} {_fmt(torso_ay)})"'
        if abs(att_rot) > 0.2
        else ""
    )
    def_rot_attr = (
        f' transform="rotate({_fmt(def_rot)} {_fmt(bx_eff)} {_fmt(torso_by)})"'
        if abs(def_rot) > 0.2
        else ""
    )

    # Bounded foot dust (strictly <= MAX_DUST_SCALE = 0.65)
    dust_y = H * 0.885
    dust_a = _bounded_foot_dust_svg(
        ax_eff,
        dust_y,
        intensity=_sanitize_float(kin_a.get("dust_env", 0.0), 0.0),
        facing=att_facing,
        scale=unit,
        phase=p,
        W=W,
        H=H,
        uid=f"{tag}_dusta",
    )

    layers: List[str] = [
        _arena_backdrop_svg(W, H, bg_col, tag, ax_eff, bx_eff, jump_a_px, jump_b_px, vw),
        dust_a,
        fx_back,
        f'<g id="{tag}_defender"{def_rot_attr}>\n{_extract_char_svg(char_b)}\n</g>',
        (
            f'<g id="{tag}_attacker"{att_rot_attr}>\n'
            f'{saree_pallu_svg}\n'
            f'{_extract_char_svg(char_a)}\n'
            f'{saree_pleats_svg}\n'
            f'{payal_svg}\n'
            f'</g>'
        ),
        fx_front,
    ]

    # Subtle warm crayon paper grain overlay
    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=p, intensity=0.14, tone="parchment", seed=29, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    raw_body = "\n".join(l for l in layers if l)
    clean_body = _dedupe_svg_ids(raw_body, tag)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f'<defs>\n{ch.DEFS}\n</defs>\n'
        f'{clean_body}\n'
        f'</svg>'
    )


__all__ = [
    "MARTIAL_MOVESETS",
    "MAX_DUST_SCALE",
    "ON_TWOS_HZ",
    "SUPPORTED_VIEWS",
    "USAGE_NOTES",
    "list_martial_movesets",
    "martial_move_pose_dict",
    "martial_move_fx_svg",
    "martial_arts_move_frame",
]
