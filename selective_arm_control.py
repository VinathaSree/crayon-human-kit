"""selective_arm_control.py — Independent Per-Arm Control & Unarmed Modes for Multi-Arm Deities.

Kit v26.0.0 (`kit_v26.0.0_kinematic_motion_refined_studio`) module providing full 3-View
Parity (`front`, `3/4`, `side`), cinema-grade kinematic anticipation/snap/settle
fluidity, tapered warm-crayon smears, neck grasp lift-and-shake struggle, dynamic
bow-limb flex + release vibration wave, and true
independent per-arm locking and selective animation for 4-, 6-, 8-, and 10-arm beings
(Durga, Kali, Chandika, Shiva, Vishnu, Ravana, or any custom callable builder):

  1. Selective Single-Weapon Fighting (`selective_arm_attack`):
     Animates ONLY the arm(s) holding `active_weapon` through `"thrust"`, `"slash"`,
     `"overhead_strike"`, or `"parry"` with warm-crayon motion trails, while ALL other
     weapon arms stay 100% LOCKED and STEADY in their neutral guard hold (zero movement
     and zero FX on non-active arms).

  2. Multi-Arm Unarmed Modes (all weapons vanished via `unarmed=True`):
     - `multi_arm_unarmed_punch`: Bare-hand punch with one selected arm while all other
       empty arms remain locked in a balanced martial guard.
     - `multi_arm_grasp_choke`: Attacker grasps/chokes an opponent's neck/collar with
       one or two bare hands while extra arms stay poised and empty, and the defender
       visibly reacts in a respectful, YouTube-safe warm-crayon storybook style.
     - `multi_arm_two_hand_bow`: All other weapons vanish and exactly TWO front arms
       coordinate to hold, draw, aim, and release a divine bow & arrow while all extra
       arms remain empty and steady at guard.

  3. Standalone Renderers:
     - `selective_arm_frame(width=1280, height=720, ...)`
     - `render_selective_arm_catalog_sheet(width=1920, height=1080)`

Palette guarantee: 100% Shin-chan warm-crayon parchment tones (warm charcoal/indigo ink,
warm parchment highlights, ochre gold, burnt orange, clay vermilion, and plum-mauve).
"""

from __future__ import annotations

import colorsys
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape as _xml_escape

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import crayon_human as ch
from crayon_human import Arm, Figure, scene
import multi_arm_combat as mac
import birdseye_projection_core as bpc

__version__ = "26.0.0"
KIT_VERSION = "26.0.0"
ON_TWOS_HZ: float = 12.0

SELECTIVE_ARM_MOVES: Tuple[str, ...] = (
    "thrust",
    "slash",
    "overhead_strike",
    "parry",
    "unarmed_punch",
    "grasp_choke",
    "two_hand_bow",
)

_WEAPON_MOVES = frozenset({"thrust", "slash", "overhead_strike", "parry"})

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Warm-Crayon Shin-chan Palette (100% strict + strict-fx compliant)
# ---------------------------------------------------------------------------
INK_CHARCOAL = "#2e252c"
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
SEPIA_UMBER = "#2c1d12"
PLUM_MAUVE = "#7c4a58"
SHADOW_PLUM = "#5d4466"

PARCHMENT_WARM = "#f7e9c6"
PARCHMENT_BASE = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_EDGE = "#d2b682"
PARCHMENT_IVORY = "#faf2dc"
CREAM_CORE = "#fffaf0"
BUTTER_CREAM = "#fff4ca"

GOLD_SHIN = "#e8b84b"
GOLD_RETRACT = "#f6d47a"
GOLD_LIGHT = "#fff2c2"
SAFFRON_WARM = "#e8a838"
AMBER_DEEP = "#c97422"
BURNT_ORANGE = "#d96b38"
VERMILION_CLAY = "#c44d3c"
CRIMSON_DEEP = "#8e2a22"

SANDSTONE = "#c9b492"
UMBER_GROUND = "#6d4c3d"
DUST_WARM = "#d8c19a"
WOOD_BOW = "#8a5a2c"
WOOD_BOW_HI = "#b87a42"
STEEL_WARM = "#c4cad8"
STEEL_SHADE = "#8f9ab0"

DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 745.0
DESIGN_TILT_PIVOT = (540.0, 1230.0)

# Weapon alias map for flexible active_weapon / locked_weapons matching
_WEAPON_ALIASES: Dict[str, Tuple[str, ...]] = {
    "trishula": ("trishula", "trishula_d", "trishul", "trident"),
    "khadga": ("khadga", "khadga_broad", "maha_khadga", "sword", "blade", "talwar"),
    "sword": ("khadga", "khadga_broad", "maha_khadga", "sword", "blade", "talwar"),
    "chakra": ("chakra", "chakra_d", "sudarshana", "discus"),
    "gada": ("gada", "gada_spiked", "naga_gada", "mace", "mudgara"),
    "mace": ("gada", "gada_spiked", "naga_gada", "mace", "mudgara"),
    "vajra": ("vajra", "thunderbolt"),
    "parashu": ("parashu", "axe"),
    "axe": ("parashu", "axe"),
    "bow": ("dhanush", "dhanush_bare", "dhanush_d", "bow", "pinaka", "sharanga", "kodanda"),
    "dhanush": ("dhanush", "dhanush_bare", "dhanush_d", "bow"),
    "arrow": ("bana", "arrow", "shara"),
    "bana": ("bana", "arrow", "shara"),
    "shankha": ("shankha", "shankha_d", "conch"),
    "ghanta": ("ghanta", "ghanta_d", "bell"),
    "damaru": ("damaru", "damaru_prop", "drum"),
    "padma": ("padma", "padma_d", "nila_padma", "lotus"),
    "lotus": ("padma", "padma_d", "nila_padma", "lotus"),
    "kapala": ("kapala", "skull_cup"),
    "khatvanga": ("khatvanga",),
    "pasha": ("pasha", "nagapasha", "noose"),
    "shula": ("shula", "bhala", "vel", "spear", "tomara"),
    "spear": ("shula", "bhala", "vel", "spear", "tomara"),
    "rakshasa_head": ("rakshasa_head",),
    "shield": ("dhal", "dhal_kite", "maha_dhal", "khetaka", "shield"),
    "dhal": ("dhal", "dhal_kite", "maha_dhal", "khetaka", "shield"),
}


# ---------------------------------------------------------------------------
# Utilities & Sanitizers
# ---------------------------------------------------------------------------

def _uid(prefix: str = "sac") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "sac") -> str:
    if not uid:
        return _uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


_HEX_BG_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def _sanitize_bg(bg: Any, default: str = PARCHMENT_WARM) -> str:
    """Validate & gamut-clamp caller-supplied bg/color hex against XML injection,
    pure black, pure white, neon RGB, and cold cyan (175-205 deg S>0.55)."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if any(ch in raw for ch in ("<", ">", '"', "'", "&", ";", "(", ")", "\n", "\r")):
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
    if v < 0.08:
        return default
    if v > 0.99 and s < 0.02:
        return default
    if 175.0 <= h_deg <= 205.0 and s > 0.55:
        return default
    if s > 0.92 and v > 0.95:
        return default
    return f"#{hex_body.lower()}"


def _sanitize_color(color: Any, default: str = GOLD_SHIN) -> str:
    """Validate & gamut-clamp any caller-supplied SVG color argument."""
    return _sanitize_bg(color, default=default)


def _clamp(v: float, lo: float, hi: float) -> float:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return lo
    if not math.isfinite(fv):
        return lo
    return lo if fv < lo else (hi if fv > hi else fv)


def _clamp01(v: float) -> float:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return 0.5
    if not math.isfinite(fv):
        return 0.5
    return 0.0 if fv <= 0.0 else (1.0 if fv >= 1.0 else fv)


def _lerp(a: float, b: float, u: float) -> float:
    try:
        fa = float(a)
        if not math.isfinite(fa):
            fa = 0.0
    except (TypeError, ValueError):
        fa = 0.0
    try:
        fb = float(b)
        if not math.isfinite(fb):
            fb = fa
    except (TypeError, ValueError):
        fb = fa
    try:
        fu = float(u)
        if not math.isfinite(fu):
            fu = _clamp01(u)
    except (TypeError, ValueError):
        fu = 0.5
    return fa + (fb - fa) * fu


def _quantize_on_twos(
    phase: Any,
    cadence_hz: float = ON_TWOS_HZ,
    duration_s: float = 1.0,
) -> Tuple[float, int]:
    """Quantize continuous phase onto a crisp 12 Hz on-twos shimmer boil cadence."""
    p = _clamp01(phase)
    hz = _clamp(cadence_hz, 1.0, 24.0)
    dur = _clamp(duration_s, 0.25, 10.0)
    steps = max(2, int(round(hz * dur)))
    step_idx = min(steps, int(math.floor(p * steps + 1e-9)))
    snapped = _clamp01(step_idx / float(steps))
    return (snapped, step_idx)


def _on_twos_boil(step_idx: int, seed: int = 0) -> Tuple[float, float, float]:
    """Deterministic hand-drawn 12 Hz on-twos crayon boil offsets (dx, dy, rot) in [-1, 1]."""
    k = int(step_idx) * 37 + int(seed) * 17
    dx = math.sin(k * 1.73 + 0.41)
    dy = math.cos(k * 2.19 - 0.67)
    rot = math.sin(k * 2.91 + 1.13)
    return (dx, dy, rot)


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _selective_attack_envelope(phase: float) -> Tuple[float, float, float]:
    """Cinema-grade 3-beat attack curve:
      - t=0.00..0.22: True anticipation pullback (coils back from neutral guard)
      - t=0.22..0.55: Blazing snap thrust/slash acceleration with peak smear
      - t=0.55..1.00: Damped spring follow-through & settle
    Returns (ext in [0..1], vel in [0..1], smear_alpha in [0..1]).
    """
    u = _clamp01(phase)
    if u < 0.22:
        t = _smoothstep(u / 0.22)
        ext = _lerp(0.18, 0.0, t)
        return ext, 0.0, 0.0
    if u < 0.55:
        s = (u - 0.22) / 0.33
        snap = 1.0 - (1.0 - s) ** 3
        vel = math.sin(math.pi * s) ** 0.70
        smear = _clamp01(math.sin(math.pi * s) ** 0.62)
        return _clamp01(snap), _clamp01(vel), smear
    r = (u - 0.55) / 0.45
    overshoot = math.exp(-4.2 * r) * math.sin(r * 2.4 * math.pi) * 0.075
    ext = _clamp01(_lerp(1.0, 0.24, _smoothstep(r)) + overshoot)
    vel = max(0.0, ((1.0 - r) ** 2.2) * 0.45)
    smear = max(0.0, ((1.0 - r) ** 2.5) * 0.62)
    return ext, vel, smear


def _unarmed_punch_envelope(phase: float) -> Tuple[float, float, float]:
    """Cinema-grade bare-hand punch curve:
      - t=0.00..0.22: Anticipation shoulder coil & chamber
      - t=0.22..0.55: Explosive forward punch snap with tapered smear
      - t=0.55..1.00: Damped snap-back follow-through into martial guard
    Returns (ext in [0..1], coil in [0..1], smear_alpha in [0..1]).
    """
    u = _clamp01(phase)
    if u < 0.22:
        t = _smoothstep(u / 0.22)
        return _lerp(0.14, 0.0, t), t, 0.0
    if u < 0.55:
        s = (u - 0.22) / 0.33
        ext = 1.0 - (1.0 - s) ** 3
        coil = 1.0 - _smoothstep(min(1.0, s * 2.2))
        smear = _clamp01(math.sin(math.pi * s) ** 0.58)
        return _clamp01(ext), _clamp01(coil), smear
    r = (u - 0.55) / 0.45
    overshoot = math.exp(-4.5 * r) * math.sin(r * 2.2 * math.pi) * 0.06
    ext = _clamp01(_lerp(1.0, 0.22, _smoothstep(r)) + overshoot)
    smear = max(0.0, ((1.0 - r) ** 2.4) * 0.56)
    return ext, 0.0, smear


def _tapered_wedge_path(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w_tip: float,
    half_w_tail: float = 1.0,
) -> str:
    """Build a razor-tapered warm-crayon smear wedge from narrow tail (x0,y0) to broad tip (x1,y1)."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    mx = x0 + dx * 0.72
    my = y0 + dy * 0.72
    nose_x = x1 + ux * max(4.0, half_w_tip * 0.65)
    nose_y = y1 + uy * max(4.0, half_w_tip * 0.65)
    hw_mid = half_w_tip * 0.88
    p_tail_a = (x0 + nx * half_w_tail, y0 + ny * half_w_tail)
    p_mid_a = (mx + nx * hw_mid, my + ny * hw_mid)
    p_tip_a = (x1 + nx * half_w_tip, y1 + ny * half_w_tip)
    p_tip_b = (x1 - nx * half_w_tip, y1 - ny * half_w_tip)
    p_mid_b = (mx - nx * hw_mid, my - ny * hw_mid)
    p_tail_b = (x0 - nx * half_w_tail, y0 - ny * half_w_tail)
    return (
        f"M{p_tail_a[0]:.1f} {p_tail_a[1]:.1f} "
        f"Q{p_mid_a[0]:.1f} {p_mid_a[1]:.1f} {p_tip_a[0]:.1f} {p_tip_a[1]:.1f} "
        f"Q{nose_x:.1f} {nose_y:.1f} {p_tip_b[0]:.1f} {p_tip_b[1]:.1f} "
        f"Q{p_mid_b[0]:.1f} {p_mid_b[1]:.1f} {p_tail_b[0]:.1f} {p_tail_b[1]:.1f} Z"
    )


def _tapered_crescent_path(
    cx: float,
    cy: float,
    r_mid: float,
    max_half_w: float,
    a_start: float,
    a_end: float,
    steps: int = 10,
) -> str:
    """Build a tapered warm-crayon arc crescent from sharp tail (a_start) to broad leading tip (a_end)."""
    outer_pts: List[str] = []
    inner_pts: List[str] = []
    n = max(4, int(steps))
    for i in range(n + 1):
        frac = i / float(n)
        ang = a_start + (a_end - a_start) * frac
        # Taper: razor-thin at tail (frac=0), swells smoothly to peak near leading edge (frac=0.88)
        w = max_half_w * (math.sin(frac * math.pi * 0.62) ** 1.35)
        if i == n:
            w = max_half_w * 0.22
        ro = r_mid + w
        ri = max(4.0, r_mid - w * 0.85)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_pts.append(f"{cx + ca * ro:.1f} {cy + sa * ro:.1f}")
        inner_pts.append(f"{cx + ca * ri:.1f} {cy + sa * ri:.1f}")
    inner_pts.reverse()
    return "M" + " L".join(outer_pts) + " L" + " L".join(inner_pts) + " Z"


def _norm_view(view: Optional[str]) -> str:
    v = str(view or "side").strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    if v in ("side", "profile"):
        return "side"
    if v in ("3_4", "34", "3q", "tq", "three_quarter", "three_quarters", "threequarter"):
        return "3/4"
    return "front"


def _is_aerial_view(view: Optional[str], camera_pitch_deg: Optional[float] = None) -> bool:
    """Return True when `view` or `camera_pitch_deg` requests an aerial 40/60 deg pitch."""
    return bool(bpc.is_birdseye_view(view=view, camera_pitch_deg=camera_pitch_deg))


def _resolve_aerial_view(
    view: Optional[str],
    camera_pitch_deg: Optional[float] = None,
) -> Tuple[str, float]:
    """Resolve aerial view label (`high_angle_40` or `birdseye_60`) and clamped pitch degrees."""
    pitch = bpc.pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=40.0)
    if pitch < 25.0:
        return (_norm_view(view), 0.0)
    raw = str(view or "").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in ("high_angle_40", "birdseye_40", "high_angle", "aerial_34"):
        label = "high_angle_40"
    elif raw in ("birdseye_60", "birdseye", "bird_eye", "top_down", "overhead", "overhead_90"):
        label = "birdseye_60"
    else:
        label = "high_angle_40" if pitch < 50.0 else "birdseye_60"
    return (label, float(pitch))


def _norm_facing(facing: Any) -> int:
    try:
        fv = float(facing)
        if not math.isfinite(fv):
            return 1
        return 1 if fv >= 0.0 else -1
    except (TypeError, ValueError):
        return 1


def _norm_move(move: Optional[str]) -> str:
    k = str(move or "thrust").strip().lower().replace("-", "_").replace(" ", "_")
    if k in SELECTIVE_ARM_MOVES:
        return k
    aliases = {
        "overhead": "overhead_strike",
        "smash": "overhead_strike",
        "cleave": "slash",
        "block": "parry",
        "deflect": "parry",
        "punch": "unarmed_punch",
        "fist": "unarmed_punch",
        "grasp": "grasp_choke",
        "choke": "grasp_choke",
        "grab": "grasp_choke",
        "bow": "two_hand_bow",
        "archery": "two_hand_bow",
        "divine_bow": "two_hand_bow",
    }
    return aliases.get(k, "thrust")


_ARM_META_ATTRS: Tuple[str, ...] = (
    "retract_t",
    "retract_opacity",
    "is_retracting",
    "manifest_t",
    "is_manifesting",
    "is_extra_arm",
    "dissolving_weapon",
    "dissolve_weapon_scale",
    "dissolve_weapon_opacity",
    "dissolve_hold_angle",
    "dissolve_hold_dx",
    "dissolve_hold_dy",
    "retract_weapon_scale",
)


def _clone_arm(arm: Arm, **updates: Any) -> Arm:
    side = updates.pop("side", "L" if arm.sd < 0 else "R")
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
    for attr in _ARM_META_ATTRS:
        if hasattr(arm, attr):
            setattr(out, attr, getattr(arm, attr))
    return out


def _sync_profile_delegate(fig_or_main: Any, new_arms: Optional[Sequence[Arm]] = None) -> None:
    """Keep `Figure._profile_delegate` in `3/4` and `side` views synced whenever `.arms` is updated."""
    if fig_or_main is None:
        return
    main_f = getattr(fig_or_main, "main", fig_or_main)
    if new_arms is not None and hasattr(main_f, "arms"):
        main_f.arms = list(new_arms)
    delegate = getattr(main_f, "_profile_delegate", None)
    if delegate is None:
        return
    arms_list = list(getattr(main_f, "arms", []) or [])
    if hasattr(main_f, "_n_arms_hint"):
        main_f._n_arms_hint = max(2, len(arms_list))
    prev_px = getattr(delegate, "px", getattr(main_f, "px", None))
    prev_py = getattr(delegate, "py", getattr(main_f, "py", None))
    prev_ps = getattr(delegate, "ps", getattr(main_f, "ps", None))
    prev_pf = getattr(delegate, "pf", getattr(main_f, "pf", False))
    build_fn = getattr(main_f, "_build_profile_delegate", None)
    if callable(build_fn):
        try:
            build_fn()
            new_del = getattr(main_f, "_profile_delegate", None)
            if new_del is not None and prev_px is not None and prev_py is not None and prev_ps is not None:
                new_del.place(prev_px, prev_py, prev_ps, bool(prev_pf))
        except Exception:
            pass


def _strip_arm_weapon(arm: Arm, hand: str = "open") -> Arm:
    c = _clone_arm(
        arm,
        hold=None,
        hold_angle=0.0,
        hold_dx=0.0,
        hold_dy=0.0,
        hand=hand,
    )
    c.dissolving_weapon = None  # type: ignore[attr-defined]
    c.dissolve_weapon_scale = 0.0  # type: ignore[attr-defined]
    c.dissolve_weapon_opacity = 0.0  # type: ignore[attr-defined]
    c.retract_weapon_scale = 0.0  # type: ignore[attr-defined]
    return c


def _weapon_matches(hold_val: Optional[str], query: Optional[str]) -> bool:
    if not hold_val or not query:
        return False
    hn = str(hold_val).strip().lower()
    q = str(query).strip().lower().replace("-", "_").replace(" ", "_")
    if q == hn or hn.startswith(q + "_") or hn.endswith("_" + q):
        return True
    for fam, aliases in _WEAPON_ALIASES.items():
        if q == fam or q in aliases:
            if any(al == hn or hn.startswith(al + "_") or hn.endswith("_" + al) for al in aliases):
                return True
    return False


def _filter_builder_kwargs(builder: Callable[..., Any], kwargs: Dict[str, Any]) -> Dict[str, Any]:
    sig = inspect.signature(builder)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return dict(kwargs)
    return {k: v for k, v in kwargs.items() if k in sig.parameters}


def _resolve_canon_builder(canon: Union[str, Callable[..., Any]]) -> Tuple[str, Callable[..., Any]]:
    if callable(canon):
        return getattr(canon, "__name__", "custom_canon"), canon
    key = str(canon or "durga").strip().lower().replace("-", "_").replace(" ", "_")
    try:
        return mac._resolve_deity_builder(key)
    except Exception:
        pass
    try:
        import kit_registry as kr
        fn = kr.get_character(key)
        if callable(fn):
            return key, fn
    except Exception:
        pass
    # Direct module fallback for common opponents (mahisha, raktabija, shumbha, rama, hanuman, etc.)
    for mod_name in ("myth_asura", "myth_cast", "myth_beings", "myth_deva", "myth_devi", "myth_gods"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, key, None)
            if callable(fn):
                return key, fn
        except Exception:
            continue
    raise ValueError(f"Unknown canon character {canon!r}.")


_ARMOUR_UPPER_KEYWORDS: Tuple[Tuple[str, str], ...] = (
    ("asura_spiked", "asura_spiked"),
    ("asura_armour", "asura"),
    ("devi_shakti", "devi_shakti"),
    ("surya_divya", "surya_divya"),
    ("deva_kavacha", "deva"),
    ("warrior_kavacha", "deva"),
    ("varman_lamellar", "classic"),
    ("charma_cuirass", "charma_cuirass"),
    ("sainik_scale", "classic"),
    ("kavacha", "kavacha"),
    ("armour", "classic"),
    ("armor", "classic"),
)

_ARMOUR_PALETTES_WARM: Dict[str, Tuple[str, str, str, str, str]] = {
    "devi_shakti": ("#e0b44a", "#9c6b1c", "#f6df98", "#f0c85c", "#c44d3c"),
    "asura_spiked": ("#5a3948", "#3a2230", "#c99662", "#d89c36", "#c44d3c"),
    "asura": ("#4f5468", "#343746", "#8f9ab0", "#d89c36", "#c44d3c"),
    "surya_divya": ("#e8b84b", "#a66c1a", "#fff2c2", "#f6d47a", "#d96b38"),
    "deva": ("#e0b44a", "#9c6b1c", "#f6df98", "#f0c85c", "#c44d3c"),
    "kavacha": ("#e0b44a", "#9c6b1c", "#f6df98", "#f0c85c", "#c44d3c"),
    "charma_cuirass": ("#8a5a2c", "#593618", "#c99662", "#e0b44a", "#c44d3c"),
    "classic": ("#c49a48", "#7d5a20", "#ebd088", "#e8b84b", "#c44d3c"),
}


def _detect_armour_pauldron_profile(
    fig_or_main: Any = None,
    canon_name: str = "",
    armour: Any = None,
    chest_armour: Any = None,
    upper: Any = None,
    sw: float = 140.0,
) -> Dict[str, Any]:
    """Detect active v80/v81 kavacha armour & pauldron geometry for outer-rim arm emergence."""
    main_f = getattr(fig_or_main, "main", fig_or_main) if fig_or_main is not None else None
    eff_armour = armour if armour is not None else (getattr(main_f, "armour", None) if main_f is not None else None)
    eff_chest = chest_armour if chest_armour is not None else (getattr(main_f, "chest_armour", None) if main_f is not None else None)
    eff_upper = upper if upper is not None else (getattr(main_f, "upper", None) if main_f is not None else None)
    sw_val = _safe_float(
        getattr(main_f, "sw", sw) if main_f is not None else sw,
        140.0, 60.0, 280.0,
    )

    has_armour = False
    has_pauldrons = False
    style = "none"

    if eff_armour:
        has_armour = True
        has_pauldrons = True
        if isinstance(eff_armour, dict):
            style = str(eff_armour.get("style", "kavacha")).strip().lower()
        elif isinstance(eff_armour, str):
            style = eff_armour.strip().lower()
        else:
            style = "kavacha"
    elif eff_chest:
        has_armour = True
        has_pauldrons = False
        if isinstance(eff_chest, dict):
            style = str(eff_chest.get("style", "kavacha")).strip().lower()
        elif isinstance(eff_chest, str):
            style = eff_chest.strip().lower()
        else:
            style = "kavacha"

    if not has_armour and isinstance(eff_upper, str):
        ul = eff_upper.strip().lower()
        for kw, st in _ARMOUR_UPPER_KEYWORDS:
            if kw in ul:
                has_armour = True
                has_pauldrons = True
                style = st
                break

    if style in ("spiked", "asura_spiked_kavacha"):
        style = "asura_spiked"
    elif style in ("asura_armour", "demon", "rakshasa"):
        style = "asura"
    elif style in ("devi_shakti_corselet", "devi", "shakti", "lotus"):
        style = "devi_shakti"
    elif style in ("surya_divya_kavacha", "surya"):
        style = "surya_divya"
    elif style in ("deva_kavacha", "warrior_kavacha_dhoti", "golden", "gold"):
        style = "deva"
    elif style not in _ARMOUR_PALETTES_WARM and style != "none":
        cn = str(canon_name or "").strip().lower()
        if cn in ("ravana", "dashagriva", "mahisha", "mahishasura", "raktabija", "shumbha"):
            style = "asura_spiked"
        elif cn in ("durga", "chandika", "kali"):
            style = "devi_shakti"
        elif cn in ("karna",):
            style = "surya_divya"
        else:
            style = "kavacha"

    if not has_armour:
        return {
            "has_armour": False,
            "has_pauldrons": False,
            "style": "none",
            "pauldron_out_px": 0.0,
            "pauldron_dy": 0.0,
            "chest_clear_x": 0.0,
            "pauldron_3d_out": 0.0,
            "palette": _ARMOUR_PALETTES_WARM["kavacha"],
        }

    if has_pauldrons:
        if style == "asura_spiked":
            out_px, dy_p, out_3d = 64.0, -8.0, 12.5
        elif style == "asura":
            out_px, dy_p, out_3d = 56.0, -6.0, 11.0
        elif style in ("surya_divya", "deva", "kavacha"):
            out_px, dy_p, out_3d = 50.0, -6.0, 10.5
        elif style == "devi_shakti":
            out_px, dy_p, out_3d = 46.0, -6.0, 9.5
        else:
            out_px, dy_p, out_3d = 44.0, -4.0, 9.0
    else:
        out_px, dy_p, out_3d = 22.0, 0.0, 4.5

    chest_clear_x = round(sw_val * 0.86 + out_px * 0.42, 1)
    return {
        "has_armour": True,
        "has_pauldrons": has_pauldrons,
        "style": style,
        "pauldron_out_px": float(out_px),
        "pauldron_dy": float(dy_p),
        "chest_clear_x": float(chest_clear_x),
        "pauldron_3d_out": float(out_3d),
        "palette": _ARMOUR_PALETTES_WARM.get(style, _ARMOUR_PALETTES_WARM["kavacha"]),
    }


def _probe_canon_rig(
    canon: Union[str, Callable[..., Any]],
    view: str = "side",
    facing: int = 1,
    num_arms: Optional[int] = None,
    armour: Any = None,
    chest_armour: Any = None,
) -> Tuple[str, Callable[..., Any], List[Arm], float]:
    canon_name, builder = _resolve_canon_builder(canon)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    raw_probe: Dict[str, Any] = {"uid": _uid("prb"), "view": v, "facing": fd}
    if armour is not None:
        raw_probe["armour"] = armour
    if chest_armour is not None:
        raw_probe["chest_armour"] = chest_armour
    probe_kw = _filter_builder_kwargs(builder, raw_probe)
    probe_fig = builder(**probe_kw)
    probe_main = getattr(probe_fig, "main", probe_fig)
    sw = float(getattr(probe_main, "sw", 140.0))
    if canon_name in ("ravana", "dashagriva"):
        base_arms = [_clone_arm(a) for a in mac.ravana_war_arms(int(num_arms or 10))]
    else:
        raw_arms = list(getattr(probe_main, "arms", []) or [])
        base_arms = [_clone_arm(a) for a in raw_arms]
    return canon_name, builder, base_arms, sw


def _compute_tier_map(arms: Sequence[Arm], sw: float, view: str, facing: int) -> Dict[int, Tuple[int, int]]:
    side_indices: Dict[str, List[int]] = {"L": [], "R": []}
    for i, a in enumerate(arms):
        side_indices["L" if a.sd < 0 else "R"].append(i)
    tier_map: Dict[int, Tuple[int, int]] = {}
    for _, idxs in side_indices.items():
        def _elev_key(i: int) -> Tuple[float, float, float]:
            _, _, (_, wy) = mac._arm_joints_for_view(arms[i], sw=sw, view=view, facing=facing)
            return (-wy, float(arms[i].fore), -float(arms[i].dy))
        ordered = sorted(idxs, key=_elev_key)
        tot = max(1, len(ordered))
        for t_idx, orig_i in enumerate(ordered):
            tier_map[orig_i] = (t_idx, tot)
    return tier_map


def _build_neutral_guard_arms(
    base_arms: Sequence[Arm],
    view: str = "side",
    facing: int = 1,
    sw: float = 140.0,
    unarmed: bool = False,
) -> List[Arm]:
    """Produce a deterministic, phase-independent neutral guard arm rig.

    In side view, fans multi-arms cleanly in poised guard tiers so every locked
    weapon (or empty guard hand) stays clearly visible and 100% steady across phase.
    In front / three_quarter views, preserves canonical balanced fan angles.
    """
    v = _norm_view(view)
    fd = _norm_facing(facing)
    arms = [_strip_arm_weapon(a, hand="open") if unarmed else _clone_arm(a) for a in base_arms]
    if not arms:
        return []
    if v == "3/4":
        tier_map = _compute_tier_map(arms, sw=sw, view=v, facing=fd)
        out_tq: List[Arm] = []
        for idx, a in enumerate(arms):
            tier, tot = tier_map[idx]
            frac = tier / max(1.0, float(tot - 1)) if tot > 1 else 0.0
            is_far = (a.sd == fd) or bool(getattr(a, "back", False))
            depth_sc = 0.93 if is_far else 1.00
            if unarmed:
                u_g = (_lerp(24.0, 114.0, frac) if tot > 2 else _lerp(22.0, 72.0, frac)) + (8.0 if is_far else -4.0)
                f_g = (_lerp(18.0, 132.0, frac) if tot > 2 else _lerp(54.0, 106.0, frac)) + (10.0 if is_far else -2.0)
                out_tq.append(
                    _clone_arm(
                        a,
                        upper=round(_clamp(u_g, 14.0, 146.0), 2),
                        fore=round(_clamp(f_g, 10.0, 156.0), 2),
                        ul=round(_clamp(a.ul * depth_sc, 142.0, 224.0), 1),
                        fl=round(_clamp(a.fl * depth_sc, 138.0, 220.0), 1),
                        dy=round(_clamp(float(a.dy) + (-4.0 if is_far else 2.0), -34.0, 22.0), 1),
                        hand="fist" if (tier == 0 and not is_far) else "open",
                    )
                )
            else:
                # Deterministic 3/4 depth-layered locked weapon guard (zero phase dependence)
                u_g = _clamp(float(a.upper) + (6.0 if is_far else -3.0), 16.0, 152.0)
                f_g = _clamp(float(a.fore) + (8.0 if is_far else -2.0), 8.0, 162.0)
                ha_g = round(_clamp(float(a.hold_angle) + fd * (6.0 if is_far else 4.0), -72.0, 72.0), 1)
                out_tq.append(
                    _clone_arm(
                        a,
                        upper=round(u_g, 2),
                        fore=round(f_g, 2),
                        ul=round(_clamp(a.ul * depth_sc, 142.0, 226.0), 1),
                        fl=round(_clamp(a.fl * depth_sc, 138.0, 222.0), 1),
                        dy=round(_clamp(float(a.dy) + (-4.0 if is_far else 2.0), -34.0, 22.0), 1),
                        hold_angle=ha_g,
                    )
                )
        return out_tq

    if v == "front":
        if unarmed:
            out_front: List[Arm] = []
            tier_map = _compute_tier_map(arms, sw=sw, view=v, facing=fd)
            for idx, a in enumerate(arms):
                tier, tot = tier_map[idx]
                frac = tier / max(1.0, float(tot - 1)) if tot > 1 else 0.0
                u_g = _lerp(28.0, 118.0, frac) if tot > 2 else _lerp(26.0, 74.0, frac)
                f_g = _lerp(14.0, 134.0, frac) if tot > 2 else _lerp(52.0, 108.0, frac)
                out_front.append(_clone_arm(a, upper=round(u_g, 2), fore=round(f_g, 2), hand="open" if tier > 0 else "fist"))
            return out_front
        return arms

    # Side view: deterministic balanced guard tiers (zero phase dependence!)
    tier_map = _compute_tier_map(arms, sw=sw, view=v, facing=fd)
    out: List[Arm] = []
    for idx, a in enumerate(arms):
        tier, tot = tier_map[idx]
        is_far = (a.sd == fd) or bool(getattr(a, "back", False))
        sign_fwd = float(a.sd * fd)
        if tot >= 5:
            frac = tier / max(1.0, float(tot - 1))
            u_des = _lerp(-36.0, 118.0, frac) if is_far else _lerp(-18.0, 106.0, frac)
            f_des = u_des + (24.0 if u_des < 50.0 else 18.0)
        elif tot == 4:
            near_u = (-18.0, 26.0, 68.0, 114.0)
            near_f = (14.0, 58.0, 96.0, 134.0)
            far_u = (-44.0, 14.0, 56.0, 126.0)
            far_f = (-12.0, 48.0, 86.0, 146.0)
            t_i = min(tier, 3)
            u_des = far_u[t_i] if is_far else near_u[t_i]
            f_des = far_f[t_i] if is_far else near_f[t_i]
        elif tot == 3:
            near_u = (-14.0, 48.0, 106.0)
            near_f = (18.0, 78.0, 128.0)
            far_u = (-38.0, 34.0, 118.0)
            far_f = (-6.0, 66.0, 140.0)
            t_i = min(tier, 2)
            u_des = far_u[t_i] if is_far else near_u[t_i]
            f_des = far_f[t_i] if is_far else near_f[t_i]
        elif tot == 2:
            near_u = (16.0, 102.0)
            near_f = (48.0, 126.0)
            far_u = (-26.0, 86.0)
            far_f = (12.0, 114.0)
            t_i = min(tier, 1)
            u_des = far_u[t_i] if is_far else near_u[t_i]
            f_des = far_f[t_i] if is_far else near_f[t_i]
        else:
            u_des = 24.0 if not is_far else -16.0
            f_des = 58.0 if not is_far else 22.0

        # Steady upright weapon hold angle in guard (independent of phase!)
        if unarmed or not a.hold:
            ha_g = 0.0
            hand_g = "fist" if (tier == 0 and not is_far) else "open"
        else:
            cat = mac.classify_weapon(a.hold)
            if cat in ("polearm", "blade", "blunt_thunder"):
                ha_g = round(fd * (18.0 if u_des >= 0 else -16.0), 1)
            elif cat == "discus":
                ha_g = 0.0
            else:
                ha_g = round(fd * 8.0, 1)
            hand_g = a.hand

        tier_dy = (8.0 - tier * 9.0) if tot >= 3 else (4.0 - tier * 12.0)
        out.append(
            _clone_arm(
                a,
                upper=round(sign_fwd * u_des, 2),
                fore=round(sign_fwd * f_des, 2),
                dy=round(_clamp(tier_dy, -32.0, 20.0), 1),
                hand=hand_g,
                hold_angle=ha_g,
            )
        )
    return out


# ---------------------------------------------------------------------------
# Warm-Crayon VFX Primitives for Selective Arm Moves
# ---------------------------------------------------------------------------

def _rad_glow(cx: float, cy: float, rx: float, ry: float, stops: List[Tuple[float, str, float]], prefix: str = "sacg") -> str:
    gid = _uid(prefix)
    st = "".join(
        f'<stop offset="{_clamp01(o) * 100.0:.1f}%" stop-color="{_sanitize_color(c, GOLD_SHIN)}" stop-opacity="{_clamp01(op):.3f}"/>'
        for o, c, op in stops
    )
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{max(1.0, rx):.1f}" ry="{max(1.0, ry):.1f}" '
        f'fill="url(#{gid})" stroke="none"/>'
    )


def _star_burst(cx: float, cy: float, r: float, fill: str = CREAM_CORE, rim: str = GOLD_SHIN, rot: float = 0.0, opacity: float = 0.94) -> str:
    fill_safe = _sanitize_color(fill, CREAM_CORE)
    rim_safe = _sanitize_color(rim, GOLD_SHIN)
    pts: List[str] = []
    for i in range(8):
        ang = math.radians(rot + i * 45.0)
        rad = r if i % 2 == 0 else r * 0.34
        pts.append(f"{cx + math.cos(ang) * rad:.1f},{cy + math.sin(ang) * rad:.1f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{fill_safe}" stroke="{rim_safe}" '
        f'stroke-width="{max(2.0, r * 0.12):.1f}" stroke-linejoin="round" opacity="{_clamp01(opacity):.3f}"/>'
    )


def _selective_motion_trail_svg(
    move: str,
    wrist: Tuple[float, float],
    tip: Tuple[float, float],
    tip_ang: float,
    phase: float,
    facing: int = 1,
    scale: float = 1.0,
    view: str = "side",
) -> str:
    """Render tapered warm-crayon motion smear FX strictly for the active attacking arm
    across front, 3/4, and side views.

    - t=0.00..0.22 (anticipation): crisp readiness glint + tension coil arc at tip
    - t=0.22..0.55 (blazing snap): full tapered warm-crayon smear wedge/crescent + speed streaks
    - t=0.55..1.00 (damped settle): fading afterglow smear + settling spark motes
    """
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, float(scale))
    wx, wy = wrist
    tx, ty = tip
    ext, vel, smear_a = _selective_attack_envelope(u)

    # Anticipation pullback cue (t=0.00..0.22): clean warm-crayon coil glint, zero premature slash
    if u < 0.22:
        coil_t = _smoothstep(u / 0.22)
        rad_a = math.radians(tip_ang)
        ax_b = tx - math.cos(rad_a) * (18.0 * sc * coil_t)
        ay_b = ty - math.sin(rad_a) * (18.0 * sc * coil_t)
        parts_ant = [
            f'<g data-fx="selective_anticipation_cue" data-view="{v}" data-move="{move}" '
            f'data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(
                tx, ty, (34.0 + 18.0 * coil_t) * sc, (34.0 + 18.0 * coil_t) * sc,
                [(0.0, CREAM_CORE, 0.56 * coil_t + 0.14), (0.52, GOLD_SHIN, 0.30 * coil_t + 0.08), (1.0, BURNT_ORANGE, 0.0)],
                prefix="sant",
            ),
            f'<circle cx="{ax_b:.1f}" cy="{ay_b:.1f}" r="{(16.0 + 14.0 * coil_t) * sc:.1f}" '
            f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{3.4 * sc:.1f}" '
            f'stroke-dasharray="{8.0 * sc:.1f} {6.0 * sc:.1f}" opacity="{0.40 + 0.42 * coil_t:.2f}"/>',
            _star_burst(tx, ty, (14.0 + 10.0 * coil_t) * sc, CREAM_CORE, GOLD_SHIN, rot=tip_ang + 24.0 * coil_t, opacity=0.62 + 0.28 * coil_t),
            "</g>",
        ]
        return "".join(parts_ant)

    smear_vis = max(0.32, smear_a)
    fx_sc = sc * (0.86 + 0.24 * smear_vis)

    if v == "front" and move == "thrust":
        # 2.5D foreshortened camera-facing thrust: concentric expanding shock rings + tapered radial spikes
        parts = [
            f'<g data-fx="selective_thrust_front_25d" data-view="front" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(tx, ty, 98.0 * fx_sc, 98.0 * fx_sc,
                      [(0.0, CREAM_CORE, 0.84 * smear_vis), (0.44, GOLD_SHIN, 0.48 * smear_vis), (1.0, VERMILION_CLAY, 0.0)], prefix="sthf"),
        ]
        for k in range(3):
            rx = (28.0 + k * 24.0 + ext * 18.0) * sc
            ry = rx * 0.90
            parts.append(
                f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{VERMILION_CLAY if k == 2 else BURNT_ORANGE}" '
                f'stroke-width="{(7.4 - k * 1.4) * sc:.1f}" opacity="{(0.88 - k * 0.18) * smear_vis:.2f}"/>'
                f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{(2.8 - k * 0.4) * sc:.1f}" opacity="{(0.94 - k * 0.14) * smear_vis:.2f}"/>'
            )
        for i in range(8):
            ang = math.radians(i * 45.0 + 18.0)
            r0 = 24.0 * sc
            r1 = (86.0 + (i % 2) * 30.0) * fx_sc
            x0, y0 = tx + math.cos(ang) * r0, ty + math.sin(ang) * r0
            x1, y1 = tx + math.cos(ang) * r1, ty + math.sin(ang) * r1
            parts.append(
                f'<path d="{_tapered_wedge_path(x1, y1, x0, y0, 4.8 * sc, 0.8 * sc)}" '
                f'fill="{GOLD_SHIN if i % 2 == 0 else VERMILION_CLAY}" stroke="none" opacity="{0.86 * smear_vis:.2f}"/>'
            )
        parts.append(_star_burst(tx, ty, 38.0 * fx_sc, CREAM_CORE, VERMILION_CLAY, rot=12.0, opacity=0.92 * smear_vis))
        parts.append("</g>")
        return "".join(parts)

    if v == "3/4" and move == "thrust":
        # 3/4 depth-angled tapered lance smear wedge + angled shock rings
        rad = math.radians(tip_ang)
        ux, uy = math.cos(rad), math.sin(rad)
        tail_x = tx - ux * (152.0 * fx_sc)
        tail_y = ty - uy * (152.0 * fx_sc)
        tip_fwd_x = tx + ux * (86.0 * fx_sc)
        tip_fwd_y = ty + uy * (86.0 * fx_sc)
        parts = [
            f'<g data-fx="selective_thrust_tq_25d" data-view="3/4" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(tx, ty, 88.0 * fx_sc, 88.0 * fx_sc,
                      [(0.0, CREAM_CORE, 0.82 * smear_vis), (0.45, GOLD_SHIN, 0.48 * smear_vis), (1.0, VERMILION_CLAY, 0.0)], prefix="sthq"),
            f'<path d="{_tapered_wedge_path(tail_x, tail_y, tip_fwd_x, tip_fwd_y, 14.5 * sc, 1.2 * sc)}" '
            f'fill="{VERMILION_CLAY}" stroke="none" opacity="{0.68 * smear_vis:.2f}"/>',
            f'<path d="{_tapered_wedge_path(tail_x + ux * 26 * sc, tail_y + uy * 26 * sc, tip_fwd_x, tip_fwd_y, 8.2 * sc, 0.8 * sc)}" '
            f'fill="{GOLD_SHIN}" stroke="none" opacity="{0.90 * smear_vis:.2f}"/>',
            f'<path d="{_tapered_wedge_path(tail_x + ux * 54 * sc, tail_y + uy * 54 * sc, tip_fwd_x, tip_fwd_y, 3.6 * sc, 0.5 * sc)}" '
            f'fill="{CREAM_CORE}" stroke="none" opacity="{0.96 * smear_vis:.2f}"/>',
        ]
        for k in range(3):
            dist = (-12.0 + k * 28.0) * sc
            rx = (26.0 + k * 16.0) * sc
            ry = rx * 0.66
            cx = tx + ux * dist
            cy = ty + uy * dist
            parts.append(
                f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tip_ang + 82.0:.1f})">'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{BURNT_ORANGE}" stroke-width="{6.8 * sc:.1f}" opacity="{(0.86 - k * 0.16) * smear_vis:.2f}"/>'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" opacity="{(0.92 - k * 0.14) * smear_vis:.2f}"/>'
                f"</g>"
            )
        parts.append(_star_burst(tx, ty, 34.0 * fx_sc, CREAM_CORE, BURNT_ORANGE, rot=tip_ang, opacity=0.94 * smear_vis))
        parts.append("</g>")
        return "".join(parts)

    if move == "thrust":
        rad = math.radians(tip_ang)
        ux, uy = math.cos(rad), math.sin(rad)
        tail_x = tx - ux * (168.0 * fx_sc)
        tail_y = ty - uy * (168.0 * fx_sc)
        tip_fwd_x = tx + ux * (78.0 * fx_sc)
        tip_fwd_y = ty + uy * (78.0 * fx_sc)
        parts = [
            f'<g data-fx="selective_thrust_trail" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(tx, ty, 82.0 * fx_sc, 82.0 * fx_sc,
                      [(0.0, CREAM_CORE, 0.80 * smear_vis), (0.45, GOLD_SHIN, 0.46 * smear_vis), (1.0, VERMILION_CLAY, 0.0)], prefix="sthr"),
            # Tapered warm-crayon lance smear layers
            f'<path d="{_tapered_wedge_path(tail_x, tail_y, tip_fwd_x, tip_fwd_y, 14.0 * sc, 1.2 * sc)}" '
            f'fill="{VERMILION_CLAY}" stroke="none" opacity="{0.66 * smear_vis:.2f}"/>',
            f'<path d="{_tapered_wedge_path(tail_x + ux * 28 * sc, tail_y + uy * 28 * sc, tip_fwd_x, tip_fwd_y, 8.0 * sc, 0.8 * sc)}" '
            f'fill="{GOLD_SHIN}" stroke="none" opacity="{0.90 * smear_vis:.2f}"/>',
            f'<path d="{_tapered_wedge_path(tail_x + ux * 58 * sc, tail_y + uy * 58 * sc, tip_fwd_x, tip_fwd_y, 3.4 * sc, 0.5 * sc)}" '
            f'fill="{CREAM_CORE}" stroke="none" opacity="{0.96 * smear_vis:.2f}"/>',
        ]
        for k in range(3):
            dist = (-14.0 + k * 26.0) * sc
            rx = (24.0 + k * 14.0) * sc
            ry = rx * 0.45
            cx = tx + ux * dist
            cy = ty + uy * dist
            parts.append(
                f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tip_ang + 90.0:.1f})">'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{BURNT_ORANGE}" stroke-width="{6.5 * sc:.1f}" opacity="{(0.84 - k * 0.16) * smear_vis:.2f}"/>'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" opacity="{(0.92 - k * 0.14) * smear_vis:.2f}"/>'
                f"</g>"
            )
        parts.append(_star_burst(tx, ty, 30.0 * fx_sc, CREAM_CORE, BURNT_ORANGE, rot=tip_ang, opacity=0.94 * smear_vis))
        parts.append("</g>")
        return "".join(parts)

    if move == "slash":
        r = (118.0 if v == "front" else 132.0) * sc
        a_end = math.radians(tip_ang)
        sweep = fd * (98.0 + 28.0 * vel)
        a_start = math.radians(tip_ang - sweep)
        cx = tx - math.cos(a_end) * r
        cy = ty - math.sin(a_end) * r
        outer_d = _tapered_crescent_path(cx, cy, r, 16.5 * sc, a_start, a_end, steps=12)
        mid_d = _tapered_crescent_path(cx, cy, r + 2.0 * sc, 9.5 * sc, a_start + (a_end - a_start) * 0.16, a_end, steps=10)
        core_d = _tapered_crescent_path(cx, cy, r + 4.0 * sc, 4.2 * sc, a_start + (a_end - a_start) * 0.34, a_end, steps=8)
        return "".join([
            f'<g data-fx="selective_slash_trail" data-view="{v}" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(tx, ty, 74.0 * fx_sc, 74.0 * fx_sc,
                      [(0.0, CREAM_CORE, 0.74 * smear_vis), (0.48, GOLD_SHIN, 0.40 * smear_vis), (1.0, VERMILION_CLAY, 0.0)], prefix="ssls"),
            f'<path d="{outer_d}" fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{1.6 * sc:.1f}" opacity="{0.82 * smear_vis:.2f}"/>',
            f'<path d="{mid_d}" fill="{GOLD_SHIN}" stroke="none" opacity="{0.92 * smear_vis:.2f}"/>',
            f'<path d="{core_d}" fill="{CREAM_CORE}" stroke="none" opacity="{0.96 * smear_vis:.2f}"/>',
            _star_burst(tx, ty, 28.0 * fx_sc, CREAM_CORE, VERMILION_CLAY, rot=tip_ang + 15.0, opacity=0.94 * smear_vis),
            "</g>",
        ])

    if move == "overhead_strike":
        # Tall tapered downward vertical cleave crescent ending at weapon tip
        r = 165.0 * sc
        cx = tx - fd * 128.0 * sc
        cy = ty - 72.0 * sc
        a_end = math.atan2(ty - cy, tx - cx)
        a_start = a_end - fd * math.radians(102.0 + 18.0 * vel)
        outer_d = _tapered_crescent_path(cx, cy, r, 18.5 * sc, a_start, a_end, steps=12)
        mid_d = _tapered_crescent_path(cx, cy, r + 2.5 * sc, 11.0 * sc, a_start + (a_end - a_start) * 0.14, a_end, steps=10)
        core_d = _tapered_crescent_path(cx, cy, r + 5.0 * sc, 4.8 * sc, a_start + (a_end - a_start) * 0.32, a_end, steps=8)
        return "".join([
            f'<g data-fx="selective_overhead_trail" data-view="{v}" data-tip-x="{tx:.1f}" data-tip-y="{ty:.1f}" pointer-events="none">',
            _rad_glow(tx, ty, 88.0 * fx_sc, 88.0 * fx_sc,
                      [(0.0, CREAM_CORE, 0.80 * smear_vis), (0.45, BURNT_ORANGE, 0.46 * smear_vis), (1.0, CRIMSON_DEEP, 0.0)], prefix="sovh"),
            f'<path d="{outer_d}" fill="{CRIMSON_DEEP}" stroke="{INK_CHARCOAL}" stroke-width="{1.6 * sc:.1f}" opacity="{0.76 * smear_vis:.2f}"/>',
            f'<path d="{mid_d}" fill="{BURNT_ORANGE}" stroke="none" opacity="{0.90 * smear_vis:.2f}"/>',
            f'<path d="{core_d}" fill="{GOLD_LIGHT}" stroke="none" opacity="{0.96 * smear_vis:.2f}"/>',
            _star_burst(tx, ty, 36.0 * fx_sc, CREAM_CORE, VERMILION_CLAY, rot=20.0, opacity=0.95 * smear_vis),
            "</g>",
        ])

    # Parry deflection arc + golden clash sparks
    mx = (wx + tx) * 0.5
    my = (wy + ty) * 0.5
    parts = [
        f'<g data-fx="selective_parry_sparks" data-view="{v}" data-tip-x="{mx:.1f}" data-tip-y="{my:.1f}" pointer-events="none">',
        _rad_glow(mx, my, 84.0 * fx_sc, 84.0 * fx_sc,
                  [(0.0, CREAM_CORE, 0.82 * smear_vis), (0.45, GOLD_SHIN, 0.50 * smear_vis), (1.0, BURNT_ORANGE, 0.0)], prefix="spry"),
        f'<path d="M{mx - fd * 24 * sc:.1f} {my - 78 * sc:.1f} Q{mx + fd * 46 * sc:.1f} {my:.1f} {mx - fd * 24 * sc:.1f} {my + 78 * sc:.1f}" '
        f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{12.5 * sc:.1f}" stroke-linecap="round" opacity="{0.86 * smear_vis:.2f}"/>',
        f'<path d="M{mx - fd * 18 * sc:.1f} {my - 66 * sc:.1f} Q{mx + fd * 38 * sc:.1f} {my:.1f} {mx - fd * 18 * sc:.1f} {my + 66 * sc:.1f}" '
        f'fill="none" stroke="{CREAM_CORE}" stroke-width="{4.8 * sc:.1f}" stroke-linecap="round" opacity="{0.96 * smear_vis:.2f}"/>',
    ]
    for i in range(6):
        ang = math.radians((i - 2.5) * 28.0 + (0.0 if fd > 0 else 180.0))
        r0 = 20.0 * sc
        r1 = (68.0 + (i % 2) * 24.0) * fx_sc
        x0, y0 = mx + math.cos(ang) * r0, my + math.sin(ang) * r0
        x1, y1 = mx + math.cos(ang) * r1, my + math.sin(ang) * r1
        parts.append(
            f'<path d="{_tapered_wedge_path(x1, y1, x0, y0, 3.8 * sc, 0.7 * sc)}" '
            f'fill="{BURNT_ORANGE if i % 2 else GOLD_SHIN}" stroke="none" opacity="{0.92 * smear_vis:.2f}"/>'
        )
    parts.append(_star_burst(mx, my, 30.0 * fx_sc, CREAM_CORE, GOLD_SHIN, rot=10.0, opacity=0.94 * smear_vis))
    parts.append("</g>")
    return "".join(parts)

def _unarmed_punch_fx_svg(
    elbow: Tuple[float, float],
    wrist: Tuple[float, float],
    phase: float,
    facing: int = 1,
    scale: float = 1.0,
    view: str = "side",
) -> str:
    """Render anticipation coil arc (t<0.22) and snappy tapered forward punch smear
    (t=0.22..1.0) across front, 3/4, and side views."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, float(scale))
    ex, ey = elbow
    wx, wy = wrist
    dx, dy = wx - ex, wy - ey
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    ext, coil, smear_a = _unarmed_punch_envelope(u)

    # Anticipation shoulder coil cue (t=0.00..0.22)
    if u < 0.22:
        parts_c = [
            f'<g data-fx="multi_arm_punch_coil" data-view="{v}" data-tip-x="{wx:.1f}" data-tip-y="{wy:.1f}" pointer-events="none">',
            _rad_glow(wx, wy, (32.0 + 18.0 * coil) * sc, (32.0 + 18.0 * coil) * sc,
                      [(0.0, BUTTER_CREAM, 0.50 * coil + 0.12), (0.55, GOLD_SHIN, 0.28 * coil + 0.08), (1.0, BURNT_ORANGE, 0.0)],
                      prefix="mpcl"),
            f'<path d="M{ex - fd * 14 * sc:.1f} {ey - 22 * sc:.1f} Q{ex - fd * 34 * sc:.1f} {ey:.1f} {ex - fd * 12 * sc:.1f} {ey + 24 * sc:.1f}" '
            f'fill="none" stroke="{BURNT_ORANGE}" stroke-width="{4.2 * sc:.1f}" stroke-linecap="round" opacity="{0.42 + 0.44 * coil:.2f}"/>',
            f'<path d="M{ex - fd * 24 * sc:.1f} {ey - 16 * sc:.1f} Q{ex - fd * 42 * sc:.1f} {ey:.1f} {ex - fd * 22 * sc:.1f} {ey + 18 * sc:.1f}" '
            f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{2.6 * sc:.1f}" stroke-linecap="round" opacity="{0.36 + 0.40 * coil:.2f}"/>',
            "</g>",
        ]
        return "".join(parts_c)

    smear_vis = max(0.32, smear_a)
    fx, fy = wx + ux * 34.0 * sc, wy + uy * 34.0 * sc
    tail_x, tail_y = wx - ux * (132.0 * sc * (0.8 + 0.3 * smear_vis)), wy - uy * (132.0 * sc * (0.8 + 0.3 * smear_vis))
    impact = smear_vis

    if v == "front":
        # 2.5D camera-facing foreshortened punch shockwave rings + tapered radial burst
        parts_f = [
            f'<g data-fx="multi_arm_punch_front_25d" data-view="front" data-tip-x="{wx:.1f}" data-tip-y="{wy:.1f}" pointer-events="none">',
            _rad_glow(wx, wy, 94.0 * sc, 94.0 * sc,
                      [(0.0, CREAM_CORE, 0.82 * impact), (0.45, GOLD_SHIN, 0.48 * impact), (1.0, BURNT_ORANGE, 0.0)], prefix="mpcf"),
        ]
        for k in range(3):
            r = (30.0 + k * 22.0 + impact * 18.0) * sc
            parts_f.append(
                f'<ellipse cx="{wx:.1f}" cy="{wy:.1f}" rx="{r:.1f}" ry="{r * 0.92:.1f}" '
                f'fill="none" stroke="{VERMILION_CLAY if k == 2 else (BURNT_ORANGE if k == 1 else GOLD_SHIN)}" '
                f'stroke-width="{(7.2 - k * 1.6) * sc:.1f}" opacity="{(0.88 - k * 0.18) * impact:.2f}"/>'
            )
        for i in range(8):
            ang = math.radians(i * 45.0 + 12.0)
            r0 = 26.0 * sc
            r1 = (80.0 + (i % 2) * 26.0 + impact * 16.0) * sc
            x0, y0 = wx + math.cos(ang) * r0, wy + math.sin(ang) * r0
            x1, y1 = wx + math.cos(ang) * r1, wy + math.sin(ang) * r1
            parts_f.append(
                f'<path d="{_tapered_wedge_path(x1, y1, x0, y0, 4.4 * sc, 0.8 * sc)}" '
                f'fill="{GOLD_LIGHT if i % 2 == 0 else BURNT_ORANGE}" stroke="none" opacity="{0.90 * impact:.2f}"/>'
            )
        parts_f.append(_star_burst(wx, wy, (30.0 + 14.0 * impact) * sc, CREAM_CORE, VERMILION_CLAY, rot=14.0, opacity=0.94 * impact))
        parts_f.append("</g>")
        return "".join(parts_f)

    # 3/4 and side views: snappy tapered forward punch smear wedge + kinetic streaks + shock arcs
    tip_x = fx + ux * 28.0 * sc
    tip_y = fy + uy * 28.0 * sc
    nx, ny = -uy, ux
    parts = [
        f'<g data-fx="multi_arm_punch_fx" data-view="{v}" data-tip-x="{fx:.1f}" data-tip-y="{fy:.1f}" pointer-events="none">',
        _rad_glow(fx, fy, 78.0 * sc, 78.0 * sc,
                  [(0.0, CREAM_CORE, 0.78 * impact), (0.45, GOLD_SHIN, 0.44 * impact), (1.0, BURNT_ORANGE, 0.0)], prefix="mpch"),
        f'<path d="{_tapered_wedge_path(tail_x, tail_y, tip_x, tip_y, 14.0 * sc, 1.2 * sc)}" '
        f'fill="{BURNT_ORANGE}" stroke="none" opacity="{0.68 * impact:.2f}"/>',
        f'<path d="{_tapered_wedge_path(tail_x + ux * 28 * sc, tail_y + uy * 28 * sc, tip_x, tip_y, 7.6 * sc, 0.8 * sc)}" '
        f'fill="{GOLD_LIGHT}" stroke="none" opacity="{0.92 * impact:.2f}"/>',
        f'<path d="{_tapered_wedge_path(tail_x + ux * 58 * sc, tail_y + uy * 58 * sc, tip_x, tip_y, 3.2 * sc, 0.4 * sc)}" '
        f'fill="{CREAM_CORE}" stroke="none" opacity="{0.96 * impact:.2f}"/>',
    ]
    # Flanking warm-crayon speed lines
    for sgn in (-1.0, 1.0):
        ox, oy = nx * 20.0 * sc * sgn, ny * 20.0 * sc * sgn
        parts.append(
            f'<line x1="{tail_x + ux * 18 * sc + ox:.1f}" y1="{tail_y + uy * 18 * sc + oy:.1f}" '
            f'x2="{fx + ox * 0.7:.1f}" y2="{fy + oy * 0.7:.1f}" '
            f'stroke="{VERMILION_CLAY}" stroke-width="{3.2 * sc:.1f}" stroke-linecap="round" opacity="{0.68 * impact:.2f}"/>'
        )
    for k in range(2):
        r = (32.0 + k * 24.0 + impact * 16.0) * sc
        a0 = math.radians(-58.0 if fd > 0 else 122.0)
        a1 = math.radians(58.0 if fd > 0 else 238.0)
        x0, y0 = fx + math.cos(a0) * r, fy + math.sin(a0) * r
        x1, y1 = fx + math.cos(a1) * r, fy + math.sin(a1) * r
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{VERMILION_CLAY if k else GOLD_SHIN}" stroke-width="{(7.2 - k * 2.0) * sc:.1f}" '
            f'stroke-linecap="round" opacity="{(0.88 - k * 0.20) * impact:.2f}"/>'
        )
    parts.append(_star_burst(fx, fy, (24.0 + 14.0 * impact) * sc, CREAM_CORE, BURNT_ORANGE, rot=18.0, opacity=0.94 * impact))
    parts.append("</g>")
    return "".join(parts)

def _grasp_tension_fx_svg(
    cx: float,
    cy: float,
    phase: float,
    scale: float = 1.0,
    view: str = "side",
    facing: int = 1,
    lift: float = 0.0,
) -> str:
    """Respectful, YouTube-safe warm-crayon hand-grasp tension sparks, lift-and-shake
    micro-oscillation vibration arcs, and defender forearm/temple strain lines across
    `front`, `3/4`, and `side` views."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, float(scale))
    tremor = math.sin(u * 10.0 * math.pi) * 2.8 * sc
    pulse = 0.5 + 0.5 * math.sin(u * 6.0 * math.pi)
    lift_f = _clamp01(lift)

    parts = [
        f'<g data-fx="multi_arm_grasp_tension" data-view="{v}" transform="translate({cx:.1f} {cy:.1f})" pointer-events="none">',
        _rad_glow(0.0, 0.0, (70.0 + 12.0 * pulse) * sc, (70.0 + 12.0 * pulse) * sc,
                  [(0.0, BUTTER_CREAM, 0.66), (0.50, GOLD_SHIN, 0.34), (1.0, PLUM_MAUVE, 0.0)], prefix="grsp"),
    ]
    # Crisp hand-grasp tension sparks (alternating tapered spikes + zigzag spark bolts)
    for i in range(8):
        ang = math.radians(i * 45.0 + 18.0 + tremor * 1.2)
        r0 = (22.0 + tremor) * sc
        r1 = (54.0 + (i % 2) * 18.0 + 6.0 * pulse) * sc
        x0, y0 = math.cos(ang) * r0, math.sin(ang) * r0
        x1, y1 = math.cos(ang) * r1, math.sin(ang) * r1
        if i % 2 == 0:
            # Zigzag warm-crayon tension spark bolt
            rm = (r0 + r1) * 0.52
            tang = ang + math.radians(14.0 if (i % 4 == 0) else -14.0)
            xm, ym = math.cos(tang) * rm, math.sin(tang) * rm
            parts.append(
                f'<path d="M{x0:.1f} {y0:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" '
                f'fill="none" stroke="{VERMILION_CLAY}" stroke-width="{4.4 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.86"/>'
                f'<path d="M{x0:.1f} {y0:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.94"/>'
            )
        else:
            parts.append(
                f'<path d="{_tapered_wedge_path(x1, y1, x0, y0, 3.2 * sc, 0.6 * sc)}" '
                f'fill="{BURNT_ORANGE}" stroke="none" opacity="0.82"/>'
            )

    # Defender forearm struggle vibration arcs (( )) flanking collar/wrist zone
    arm_off_x = (fd * 24.0 if v == "side" else (fd * 18.0 if v == "3/4" else 0.0)) * sc
    for sgn in (-1.0, 1.0):
        for k in range(2):
            vx = arm_off_x + sgn * (46.0 + k * 14.0 + tremor * 0.6) * sc
            vy = (28.0 + k * 4.0) * sc
            bend = sgn * (12.0 + k * 4.0) * sc
            parts.append(
                f'<path d="M{vx:.1f} {vy - 20.0 * sc:.1f} Q{vx + bend:.1f} {vy:.1f} {vx:.1f} {vy + 20.0 * sc:.1f}" '
                f'fill="none" stroke="{INK_CHARCOAL if k == 1 else BURNT_ORANGE}" '
                f'stroke-width="{(3.4 - k * 0.9) * sc:.1f}" stroke-linecap="round" opacity="{0.76 - k * 0.20:.2f}"/>'
            )

    # Upward lift micro-motion ticks beneath collar when defender is lifted
    if lift_f > 0.15:
        for lx in (-24.0, 0.0, 24.0):
            parts.append(
                f'<line x1="{(arm_off_x + lx * sc):.1f}" y1="{(68.0 + 16.0 * lift_f) * sc:.1f}" '
                f'x2="{(arm_off_x + lx * sc):.1f}" y2="{(46.0 + 6.0 * lift_f) * sc:.1f}" '
                f'stroke="{GOLD_SHIN}" stroke-width="{2.8 * sc:.1f}" stroke-linecap="round" opacity="{0.64 * lift_f:.2f}"/>'
            )

    # Subtle comic sweat / strain droplets (warm parchment-cream, zero gore)
    drop_side = fd if v != "front" else 1
    for dx_d, dy_d, rot_d in ((44.0 * drop_side, -58.0, -24.0 * drop_side), (62.0 * drop_side, -34.0, -8.0 * drop_side)):
        parts.append(
            f'<g transform="translate({dx_d * sc:.1f} {dy_d * sc:.1f}) rotate({rot_d:.1f})">'
            f'<path d="M0 {-11 * sc:.1f} Q{7 * sc:.1f} {2 * sc:.1f} 0 {11 * sc:.1f} '
            f'Q{-7 * sc:.1f} {2 * sc:.1f} 0 {-11 * sc:.1f} Z" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc:.1f}" opacity="0.90"/>'
            f"</g>"
        )
    parts.append("</g>")
    return "".join(parts)

def _bowstring_wave_path(
    p_top: Tuple[float, float],
    p_mid: Tuple[float, float],
    p_bot: Tuple[float, float],
    amp: float,
    phase_rad: float,
    nx: float,
    ny: float,
    samples: int = 16,
) -> str:
    """Generate a smooth standing-wave vibration path along the released bowstring."""
    pts: List[str] = []
    n = max(8, int(samples))
    for i in range(n + 1):
        s = i / float(n)
        if s <= 0.5:
            q = s * 2.0
            bx = _lerp(p_top[0], p_mid[0], q)
            by = _lerp(p_top[1], p_mid[1], q)
        else:
            q = (s - 0.5) * 2.0
            bx = _lerp(p_mid[0], p_bot[0], q)
            by = _lerp(p_mid[1], p_bot[1], q)
        # Fundamental + 2nd harmonic standing wave pinned at tips (sin(pi*s)=0 at ends)
        env = math.sin(math.pi * s)
        wave = env * math.sin(phase_rad) + 0.32 * math.sin(2.0 * math.pi * s) * math.cos(phase_rad * 1.4)
        px = bx + nx * amp * wave
        py = by + ny * amp * wave
        pts.append(f"{px:.1f} {py:.1f}")
    return "M" + " L".join(pts)


def _divine_two_hand_bow_svg(
    bow_wrist: Tuple[float, float],
    draw_wrist: Tuple[float, float],
    phase: float,
    fire_arrow: bool = True,
    facing: int = 1,
    scale: float = 1.0,
    view: str = "side",
) -> str:
    """Render a custom warm-crayon divine recurve bow with:
      - Dynamic bow-limb flex bend under draw tension (t=0.00..0.55)
      - Glowing warm-crayon arrow nock charge + converging spark motes
      - Crisp multi-harmonic bowstring release vibration wave (t=0.55..1.00)
    anchored directly between the bow-holding wrist and the string-drawing wrist across
    `front` (2.5D camera-facing), `3/4` (angled depth), and `side` (profile) views."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, float(scale))
    bx, by = bow_wrist
    dx_w, dy_w = draw_wrist

    released = bool(fire_arrow) and (u >= 0.55)
    draw_t = _smoothstep(min(1.0, u / 0.55))
    rel_u = _clamp01((u - 0.55) / 0.45) if released else 0.0

    # Dynamic bow-limb flex: bends strongly under draw (0..0.55), then recoils elastically on release (0.55..1.0)
    if released:
        flex_t = math.exp(-5.0 * rel_u) * math.cos(rel_u * 4.5 * math.pi) * 0.42
        vib_decay = math.exp(-3.0 * rel_u)
        vib_phase = rel_u * 8.0 * math.pi
    else:
        flex_t = draw_t
        vib_decay = 0.0
        vib_phase = 0.0

    charge = draw_t if not released else max(0.0, 1.0 - rel_u * 2.2)

    if v == "front":
        # Centered 2.5D foreshortened front-view divine bow aiming straight toward the viewer
        cx_b = (bx + dx_w) * 0.50
        cy_b = (by + dy_w) * 0.50
        bow_half_h = (228.0 - 18.0 * max(0.0, flex_t)) * sc
        bow_x = bx * 0.68 + cx_b * 0.32
        tip_pull_x = 18.0 * sc + 16.0 * sc * flex_t
        tip_top = (bow_x - tip_pull_x, cy_b - bow_half_h)
        tip_bot = (bow_x - tip_pull_x, cy_b + bow_half_h)
        ctrl_top = (bow_x + (28.0 + 18.0 * flex_t) * sc, cy_b - bow_half_h * (0.54 - 0.05 * max(0.0, flex_t)))
        ctrl_bot = (bow_x + (28.0 + 18.0 * flex_t) * sc, cy_b + bow_half_h * (0.54 - 0.05 * max(0.0, flex_t)))
        nock_x = _lerp(dx_w, bow_x - 14.0 * sc, _smoothstep(min(1.0, rel_u * 2.4))) if released else (dx_w * 0.55 + cx_b * 0.45)
        nock_y = cy_b
        arr_sc = sc * (1.0 + 0.55 * rel_u)
        ax_tip = _lerp(bow_x + 6.0 * sc, cx_b, 0.55)
        ay_tip = cy_b - 6.0 * sc * rel_u

        parts_f = [
            f'<g data-fx="multi_arm_two_hand_bow_front" data-view="front" data-released="{str(released).lower()}" pointer-events="none">',
        ]
        # Bowstring: taut V under draw, multi-harmonic vibration wave + echo strings on release
        if released and vib_decay > 0.05:
            amp = 15.0 * sc * vib_decay
            w_main = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, amp, vib_phase, 1.0, 0.0)
            w_echo1 = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, -amp * 0.72, vib_phase + 0.9, 1.0, 0.0)
            w_echo2 = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, amp * 0.45, vib_phase + 1.8, 1.0, 0.0)
            parts_f.extend([
                f'<path d="{w_echo1}" fill="none" stroke="{BURNT_ORANGE}" stroke-width="{3.0 * sc:.1f}" opacity="{0.42 * vib_decay:.2f}"/>',
                f'<path d="{w_echo2}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.2 * sc:.1f}" opacity="{0.56 * vib_decay:.2f}"/>',
                f'<path d="{w_main}" fill="none" stroke="{INK_CHARCOAL}" stroke-width="{5.2 * sc:.1f}" stroke-linejoin="round" opacity="0.72"/>',
                f'<path d="{w_main}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round" opacity="0.96"/>',
            ])
        else:
            parts_f.extend([
                f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} L{nock_x:.1f} {nock_y:.1f} L{tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
                f'fill="none" stroke="{INK_CHARCOAL}" stroke-width="{5.4 * sc:.1f}" stroke-linejoin="round" opacity="0.74"/>',
                f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} L{nock_x:.1f} {nock_y:.1f} L{tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round" opacity="0.96"/>',
            ])

        # Upright foreshortened divine recurve bow stave (flexing under draw tension)
        parts_f.extend([
            f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bow_x:.1f} {cy_b:.1f} '
            f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
            f'fill="none" stroke="{INK_CHARCOAL}" stroke-width="{22.0 * sc:.1f}" stroke-linecap="round"/>',
            f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bow_x:.1f} {cy_b:.1f} '
            f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
            f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{14.0 * sc:.1f}" stroke-linecap="round"/>',
            f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bow_x:.1f} {cy_b:.1f} '
            f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
            f'fill="none" stroke="{CREAM_CORE}" stroke-width="{3.6 * sc:.1f}" stroke-linecap="round" opacity="0.84"/>',
            f'<circle cx="{bow_x:.1f}" cy="{cy_b:.1f}" r="{15.0 * sc:.1f}" fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{3.2 * sc:.1f}"/>',
            f'<circle cx="{tip_top[0]:.1f}" cy="{tip_top[1]:.1f}" r="{8.0 * sc:.1f}" fill="{GOLD_SHIN}" stroke="{INK_CHARCOAL}" stroke-width="{2.6 * sc:.1f}"/>',
            f'<circle cx="{tip_bot[0]:.1f}" cy="{tip_bot[1]:.1f}" r="{8.0 * sc:.1f}" fill="{GOLD_SHIN}" stroke="{INK_CHARCOAL}" stroke-width="{2.6 * sc:.1f}"/>',
        ])

        # Glowing arrow nock charge aura
        if charge > 0.15:
            parts_f.append(
                _rad_glow(nock_x, nock_y, (44.0 * charge + 16.0) * sc, (44.0 * charge + 16.0) * sc,
                          [(0.0, CREAM_CORE, 0.80 * charge), (0.48, GOLD_SHIN, 0.44 * charge), (1.0, BURNT_ORANGE, 0.0)], prefix="nckf")
            )
            parts_f.append(
                f'<circle cx="{nock_x:.1f}" cy="{nock_y:.1f}" r="{(18.0 + 12.0 * charge) * sc:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" '
                f'stroke-dasharray="{6.0 * sc:.1f} {5.0 * sc:.1f}" opacity="{0.82 * charge:.2f}"/>'
            )

        parts_f.append(
            _rad_glow(ax_tip, ay_tip, (78.0 if released else (42.0 + 26.0 * charge)) * arr_sc,
                      (78.0 if released else (42.0 + 26.0 * charge)) * arr_sc,
                      [(0.0, CREAM_CORE, 0.84), (0.45, GOLD_SHIN, 0.48), (1.0, BURNT_ORANGE, 0.0)], prefix="arwf")
        )
        if released:
            for k in range(2):
                rr = (38.0 + k * 28.0 + rel_u * 26.0) * sc
                parts_f.append(
                    f'<circle cx="{ax_tip:.1f}" cy="{ay_tip:.1f}" r="{rr:.1f}" fill="none" '
                    f'stroke="{VERMILION_CLAY if k else GOLD_SHIN}" stroke-width="{(6.2 - k * 1.8) * sc:.1f}" opacity="{0.86 - k * 0.22:.2f}"/>'
                )
        for f_ang in (45.0, 135.0, 225.0, 315.0):
            rad_f = math.radians(f_ang)
            fx1 = ax_tip + math.cos(rad_f) * 32.0 * arr_sc
            fy1 = ay_tip + math.sin(rad_f) * 32.0 * arr_sc
            parts_f.append(
                f'<line x1="{ax_tip:.1f}" y1="{ay_tip:.1f}" x2="{fx1:.1f}" y2="{fy1:.1f}" '
                f'stroke="{VERMILION_CLAY}" stroke-width="{7.5 * arr_sc:.1f}" stroke-linecap="round"/>'
            )
        parts_f.append(
            f'<circle cx="{ax_tip:.1f}" cy="{ay_tip:.1f}" r="{16.0 * arr_sc:.1f}" fill="{GOLD_SHIN}" stroke="{INK_CHARCOAL}" stroke-width="{3.2 * sc:.1f}"/>'
            f'<polygon points="{ax_tip:.1f},{ay_tip - 22.0 * arr_sc:.1f} {ax_tip + 18.0 * arr_sc:.1f},{ay_tip:.1f} '
            f'{ax_tip:.1f},{ay_tip + 22.0 * arr_sc:.1f} {ax_tip - 18.0 * arr_sc:.1f},{ay_tip:.1f}" '
            f'fill="{GOLD_LIGHT}" stroke="{INK_CHARCOAL}" stroke-width="{3.0 * sc:.1f}" stroke-linejoin="round"/>'
            + _star_burst(ax_tip, ay_tip, (30.0 if released else (16.0 + 10.0 * charge)) * arr_sc, CREAM_CORE, BURNT_ORANGE, rot=12.0)
            + "</g>"
        )
        return "".join(parts_f)

    # 3/4 and side views: dynamic flexing bow limbs under draw tension
    bow_half_h = (226.0 - 20.0 * max(0.0, flex_t)) * sc
    tip_pull = (44.0 + 38.0 * flex_t) * sc
    belly_push = (58.0 + 24.0 * flex_t) * sc
    tip_top = (bx - fd * tip_pull, by - bow_half_h)
    tip_bot = (bx - fd * tip_pull, by + bow_half_h)
    ctrl_top = (bx + fd * belly_push, by - bow_half_h * (0.56 - 0.06 * max(0.0, flex_t)))
    ctrl_bot = (bx + fd * belly_push, by + bow_half_h * (0.56 - 0.06 * max(0.0, flex_t)))

    # Bowstring nock point tracks draw wrist during draw, then snaps forward & vibrates on release
    if released:
        snap = _smoothstep(min(1.0, rel_u * 2.8))
        vib = math.sin(vib_phase) * vib_decay * 16.0 * sc
        nock_x = _lerp(dx_w, bx - fd * tip_pull, snap) + fd * vib
        nock_y = _lerp(dy_w, by, snap)
    else:
        nock_x = dx_w
        nock_y = dy_w

    # Arrow aim vector from nock toward bow hand
    ax_dir = bx - nock_x
    ay_dir = by - nock_y
    alen = math.hypot(ax_dir, ay_dir)
    if alen < 25.0 * sc:
        ux, uy = float(fd), 0.0
    else:
        ux, uy = ax_dir / alen, ay_dir / alen
    arrow_ang = math.degrees(math.atan2(uy, ux))

    arrow_len = 340.0 * sc
    flight_dist = (rel_u * 440.0 * sc) if released else 0.0
    arr_tail_x = nock_x + ux * flight_dist
    arr_tail_y = nock_y + uy * flight_dist
    arr_head_x = arr_tail_x + ux * arrow_len
    arr_head_y = arr_tail_y + uy * arrow_len

    parts = [
        f'<g data-fx="multi_arm_two_hand_bow" data-view="{v}" data-released="{str(released).lower()}" pointer-events="none">',
    ]

    # Bowstring: taut V under draw, crisp multi-harmonic vibration wave + echo strings on release
    if released and vib_decay > 0.05:
        amp = 16.0 * sc * vib_decay
        w_main = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, amp, vib_phase, float(fd), 0.0)
        w_echo1 = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, -amp * 0.72, vib_phase + 0.9, float(fd), 0.0)
        w_echo2 = _bowstring_wave_path(tip_top, (nock_x, nock_y), tip_bot, amp * 0.46, vib_phase + 1.8, float(fd), 0.0)
        parts.extend([
            f'<path d="{w_echo1}" fill="none" stroke="{BURNT_ORANGE}" stroke-width="{3.2 * sc:.1f}" opacity="{0.44 * vib_decay:.2f}"/>',
            f'<path d="{w_echo2}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.4 * sc:.1f}" opacity="{0.58 * vib_decay:.2f}"/>',
            f'<path d="{w_main}" fill="none" stroke="{INK_CHARCOAL}" stroke-width="{5.4 * sc:.1f}" stroke-linejoin="round" opacity="0.72"/>',
            f'<path d="{w_main}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round" opacity="0.96"/>',
        ])
        # Crisp acoustic string-snap ripples right after release
        if rel_u < 0.65:
            rip_op = (1.0 - rel_u / 0.65) * 0.72
            for sgn in (-1.0, 1.0):
                rx_p = nock_x + sgn * (22.0 + 36.0 * rel_u) * sc
                parts.append(
                    f'<path d="M{rx_p:.1f} {nock_y - 34.0 * sc:.1f} Q{rx_p + sgn * 16.0 * sc:.1f} {nock_y:.1f} {rx_p:.1f} {nock_y + 34.0 * sc:.1f}" '
                    f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{3.0 * sc:.1f}" stroke-linecap="round" opacity="{rip_op:.2f}"/>'
                )
    else:
        parts.extend([
            f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} L{nock_x:.1f} {nock_y:.1f} L{tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
            f'fill="none" stroke="{INK_CHARCOAL}" stroke-width="{5.6 * sc:.1f}" stroke-linejoin="round" opacity="0.72"/>',
            f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} L{nock_x:.1f} {nock_y:.1f} L{tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round" opacity="0.95"/>',
        ])

    # Divine recurve bow stave (warm wood + temple gold + warm ink outline, dynamically flexing)
    parts.extend([
        f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bx:.1f} {by:.1f} '
        f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
        f'fill="none" stroke="{INK_CHARCOAL}" stroke-width="{22.0 * sc:.1f}" stroke-linecap="round"/>',
        f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bx:.1f} {by:.1f} '
        f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
        f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{14.0 * sc:.1f}" stroke-linecap="round"/>',
        f'<path d="M{tip_top[0]:.1f} {tip_top[1]:.1f} Q{ctrl_top[0]:.1f} {ctrl_top[1]:.1f} {bx:.1f} {by:.1f} '
        f'Q{ctrl_bot[0]:.1f} {ctrl_bot[1]:.1f} {tip_bot[0]:.1f} {tip_bot[1]:.1f}" '
        f'fill="none" stroke="{CREAM_CORE}" stroke-width="{3.6 * sc:.1f}" stroke-linecap="round" opacity="0.82"/>',
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{15.0 * sc:.1f}" fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{3.2 * sc:.1f}"/>',
        f'<circle cx="{tip_top[0]:.1f}" cy="{tip_top[1]:.1f}" r="{8.0 * sc:.1f}" fill="{GOLD_SHIN}" stroke="{INK_CHARCOAL}" stroke-width="{2.6 * sc:.1f}"/>',
        f'<circle cx="{tip_bot[0]:.1f}" cy="{tip_bot[1]:.1f}" r="{8.0 * sc:.1f}" fill="{GOLD_SHIN}" stroke="{INK_CHARCOAL}" stroke-width="{2.6 * sc:.1f}"/>',
    ])

    # Subtle bow-limb tension stress glints when bent under high draw tension
    if flex_t > 0.35:
        st_op = min(0.85, (flex_t - 0.35) * 1.25)
        for tx_l, ty_l in ((ctrl_top[0] - fd * 12.0 * sc, ctrl_top[1]), (ctrl_bot[0] - fd * 12.0 * sc, ctrl_bot[1])):
            parts.append(
                f'<line x1="{tx_l - fd * 10 * sc:.1f}" y1="{ty_l - 8 * sc:.1f}" '
                f'x2="{tx_l + fd * 8 * sc:.1f}" y2="{ty_l + 8 * sc:.1f}" '
                f'stroke="{GOLD_LIGHT}" stroke-width="{2.8 * sc:.1f}" stroke-linecap="round" opacity="{st_op:.2f}"/>'
            )

    # Glowing arrow nock charge aura & converging spark motes during draw
    if charge > 0.12:
        parts.append(
            _rad_glow(
                nock_x, nock_y, (46.0 * charge + 14.0) * sc, (46.0 * charge + 14.0) * sc,
                [(0.0, CREAM_CORE, 0.84 * charge), (0.45, GOLD_SHIN, 0.48 * charge), (1.0, BURNT_ORANGE, 0.0)],
                prefix="nckg",
            )
        )
        parts.append(
            f'<circle cx="{nock_x:.1f}" cy="{nock_y:.1f}" r="{(16.0 + 14.0 * charge) * sc:.1f}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{2.8 * sc:.1f}" '
            f'stroke-dasharray="{6.0 * sc:.1f} {5.0 * sc:.1f}" opacity="{0.86 * charge:.2f}"/>'
        )
        for m_i in range(4):
            m_ang = math.radians(m_i * 90.0 + u * 220.0)
            mr = (28.0 - 12.0 * charge) * sc
            parts.append(
                f'<circle cx="{nock_x + math.cos(m_ang) * mr:.1f}" cy="{nock_y + math.sin(m_ang) * mr:.1f}" '
                f'r="{3.2 * sc:.1f}" fill="{CREAM_CORE}" stroke="{GOLD_SHIN}" stroke-width="{1.2 * sc:.1f}" opacity="{0.88 * charge:.2f}"/>'
            )

    # Arrowhead charge glow or released flight energy trail
    if released or u >= 0.25:
        glow_op = 0.80 if released else (0.35 + 0.45 * charge)
        parts.append(
            _rad_glow(
                arr_head_x, arr_head_y, 66.0 * sc, 66.0 * sc,
                [(0.0, CREAM_CORE, glow_op), (0.45, GOLD_SHIN, glow_op * 0.56), (1.0, BURNT_ORANGE, 0.0)],
                prefix="arwg",
            )
        )
    if released:
        parts.append(
            f'<path d="{_tapered_wedge_path(bx, by, arr_head_x, arr_head_y, 10.5 * sc, 1.4 * sc)}" '
            f'fill="{BURNT_ORANGE}" stroke="none" opacity="0.54"/>'
            f'<path d="{_tapered_wedge_path(bx + ux * 24 * sc, by + uy * 24 * sc, arr_head_x, arr_head_y, 4.4 * sc, 0.8 * sc)}" '
            f'fill="{GOLD_LIGHT}" stroke="none" opacity="0.92"/>'
        )

    # Divine arrow shaft, fletching, and golden-steel arrowhead
    parts.append(
        f'<g transform="translate({arr_tail_x:.1f} {arr_tail_y:.1f}) rotate({arrow_ang:.1f})">'
        f'<path d="M0 0 L{-14 * sc:.1f} {-13 * sc:.1f} L{22 * sc:.1f} {-11 * sc:.1f} L{34 * sc:.1f} 0 Z" '
        f'fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{2.4 * sc:.1f}"/>'
        f'<path d="M0 0 L{-14 * sc:.1f} {13 * sc:.1f} L{22 * sc:.1f} {11 * sc:.1f} L{34 * sc:.1f} 0 Z" '
        f'fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{2.4 * sc:.1f}"/>'
        f'<line x1="0" y1="0" x2="{arrow_len - 24 * sc:.1f}" y2="0" stroke="{INK_CHARCOAL}" stroke-width="{9.5 * sc:.1f}" stroke-linecap="round"/>'
        f'<line x1="0" y1="0" x2="{arrow_len - 24 * sc:.1f}" y2="0" stroke="{GOLD_SHIN}" stroke-width="{5.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="M{arrow_len - 32 * sc:.1f} {-14 * sc:.1f} L{arrow_len + 14 * sc:.1f} 0 L{arrow_len - 32 * sc:.1f} {14 * sc:.1f} '
        f'L{arrow_len - 20 * sc:.1f} 0 Z" fill="{GOLD_LIGHT}" stroke="{INK_CHARCOAL}" stroke-width="{3.0 * sc:.1f}" stroke-linejoin="round"/>'
        f"</g>"
    )
    parts.append(_star_burst(arr_head_x, arr_head_y, (28.0 if released else (14.0 + 10.0 * charge)) * sc, CREAM_CORE, BURNT_ORANGE, rot=arrow_ang))
    parts.append("</g>")
    return "".join(parts)

# ---------------------------------------------------------------------------
# 1. Selective Single-Weapon Fighting (`selective_arm_attack`)
# ---------------------------------------------------------------------------

def _animate_single_weapon_arm(
    arm: Arm,
    move: str,
    phase: float,
    view: str = "side",
    facing: int = 1,
) -> Arm:
    """Compute high-contrast single-arm attack kinematics for ONLY the active weapon arm."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sign_fwd = float(arm.sd * fd)

    # Cinema-grade 3-beat curve: anticipation pullback (0..0.22) -> blazing snap (0.22..0.55) -> damped settle (0.55..1.0)
    ext, _vel, _smear = _selective_attack_envelope(u)

    if v == "side":
        if move == "thrust":
            # Coiled pullback -> straight horizontal lance thrust forward
            u_des = _lerp(-34.0, 88.0, ext)
            f_des = _lerp(4.0, 96.0, ext)
            ul_m = _lerp(0.84, 1.18, ext)
            fl_m = _lerp(0.84, 1.18, ext)
            ha = fd * _lerp(36.0, 86.0, ext)
        elif move == "slash":
            # High raised wind-up -> sweeping forward-downward diagonal slash
            u_des = _lerp(144.0, 42.0, ext)
            f_des = _lerp(158.0, 74.0, ext)
            ul_m = _lerp(0.94, 1.14, ext)
            fl_m = _lerp(0.94, 1.15, ext)
            ha = fd * _lerp(-28.0, 84.0, ext)
        elif move == "overhead_strike":
            # Towering overhead raise -> crushing vertical downward slam
            u_des = _lerp(154.0, 56.0, ext)
            f_des = _lerp(168.0, 86.0, ext)
            ul_m = _lerp(0.96, 1.15, ext)
            fl_m = _lerp(0.96, 1.16, ext)
            ha = fd * _lerp(-42.0, 76.0, ext)
        else:  # parry
            # Crisp upward/forward defensive cross-guard intercept
            u_des = _lerp(38.0, 92.0, ext)
            f_des = _lerp(76.0, 134.0, ext)
            ul_m = _lerp(0.92, 1.04, ext)
            fl_m = _lerp(0.92, 1.04, ext)
            ha = fd * _lerp(12.0, -34.0, ext)

        return _clone_arm(
            arm,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
            ul=round(_clamp(arm.ul * ul_m, 150.0, 236.0), 1),
            fl=round(_clamp(arm.fl * fl_m, 148.0, 234.0), 1),
            hand="fist",
            hold_angle=round(ha, 1),
        )

    sd = arm.sd
    if v == "3/4":
        # 3/4 depth-angled active weapon kinematics: always project forward along gaze via sign_fwd
        sign_fwd = float(arm.sd * fd)
        is_far = (sd == fd) or bool(getattr(arm, "back", False))
        depth_reach = 0.94 if is_far else 1.06
        if move == "thrust":
            u_des = _lerp(-26.0, 84.0, ext)
            f_des = _lerp(8.0, 94.0, ext)
            ul_m = _lerp(0.84, 1.16, ext) * depth_reach
            fl_m = _lerp(0.84, 1.16, ext) * depth_reach
            ha = fd * _lerp(32.0, 82.0, ext)
            dy_adj = _lerp(4.0, -8.0, ext)
        elif move == "slash":
            u_des = _lerp(142.0, 44.0, ext)
            f_des = _lerp(156.0, 76.0, ext)
            ul_m = _lerp(0.92, 1.14, ext) * depth_reach
            fl_m = _lerp(0.92, 1.15, ext) * depth_reach
            ha = fd * _lerp(-24.0, 78.0, ext)
            dy_adj = _lerp(-10.0, 6.0, ext)
        elif move == "overhead_strike":
            u_des = _lerp(152.0, 56.0, ext)
            f_des = _lerp(166.0, 86.0, ext)
            ul_m = _lerp(0.94, 1.15, ext) * depth_reach
            fl_m = _lerp(0.94, 1.16, ext) * depth_reach
            ha = fd * _lerp(-36.0, 74.0, ext)
            dy_adj = _lerp(-12.0, 8.0, ext)
        else:  # parry
            u_des = _lerp(36.0, 88.0, ext)
            f_des = _lerp(74.0, 130.0, ext)
            ul_m = 0.98 * depth_reach
            fl_m = 0.98 * depth_reach
            ha = fd * _lerp(12.0, -32.0, ext)
            dy_adj = -4.0

        return _clone_arm(
            arm,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
            ul=round(_clamp(arm.ul * ul_m, 144.0, 236.0), 1),
            fl=round(_clamp(arm.fl * fl_m, 142.0, 234.0), 1),
            dy=round(_clamp(float(arm.dy) + dy_adj, -34.0, 24.0), 1),
            hand="fist",
            hold_angle=round(_clamp(ha, -88.0, 88.0), 1),
        )

    # Front view: 2.5D foreshortened forward-thrusting / front-plane sweeping kinematics
    if move == "thrust":
        # Foreshorten upper/fore slightly toward camera while driving forward-inward
        new_u = _clamp(arm.upper + _lerp(-18.0, 26.0, ext), 20.0, 146.0)
        new_f = _clamp(arm.fore + _lerp(-22.0, 18.0, ext), 14.0, 156.0)
        ul_m, fl_m = _lerp(0.96, 0.78, ext), _lerp(0.94, 0.82, ext)
        ha = arm.hold_angle + sd * _lerp(-14.0, 22.0, ext)
        dy_adj = _lerp(2.0, -8.0, ext)
    elif move == "slash":
        new_u = _clamp(arm.upper + _lerp(42.0, -34.0, ext), 18.0, 162.0)
        new_f = _clamp(arm.fore + _lerp(46.0, -36.0, ext), 6.0, 174.0)
        ul_m, fl_m = _lerp(0.92, 1.14, ext), _lerp(0.92, 1.14, ext)
        ha = arm.hold_angle + sd * _lerp(-30.0, 48.0, ext)
        dy_adj = _lerp(-8.0, 6.0, ext)
    elif move == "overhead_strike":
        new_u = _clamp(arm.upper + _lerp(52.0, -28.0, ext), 22.0, 166.0)
        new_f = _clamp(arm.fore + _lerp(50.0, -26.0, ext), 16.0, 176.0)
        ul_m, fl_m = _lerp(0.94, 1.15, ext), _lerp(0.94, 1.15, ext)
        ha = arm.hold_angle + sd * _lerp(-34.0, 44.0, ext)
        dy_adj = _lerp(-10.0, 6.0, ext)
    else:  # parry
        new_u = _clamp(arm.upper + _lerp(-14.0, 18.0, ext), 22.0, 142.0)
        new_f = _clamp(arm.fore + _lerp(18.0, 38.0, ext), 24.0, 156.0)
        ul_m, fl_m = 0.94, 0.94
        ha = arm.hold_angle - sd * _lerp(12.0, 40.0, ext)
        dy_adj = -4.0

    return _clone_arm(
        arm,
        upper=round(new_u, 2),
        fore=round(new_f, 2),
        ul=round(_clamp(arm.ul * ul_m, 134.0, 234.0), 1),
        fl=round(_clamp(arm.fl * fl_m, 132.0, 232.0), 1),
        dy=round(_clamp(float(arm.dy) + dy_adj, -34.0, 24.0), 1),
        hand="fist",
        hold_angle=round(_clamp(ha, -88.0, 88.0), 1),
    )


def selective_arm_attack(
    canon: Union[str, Callable[..., Any]] = "durga",
    active_weapon: Union[str, int, Sequence[Union[str, int]]] = "trishula",
    move: str = "thrust",
    phase: float = 0.5,
    view: str = "side",
    locked_weapons: Optional[Sequence[Union[str, int]]] = None,
    facing: int = 1,
    include_fx: bool = True,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    num_arms: Optional[int] = None,
    render_svg: bool = True,
) -> Dict[str, Any]:
    """Animate ONLY the arm(s) holding `active_weapon` while keeping all other arms 100% LOCKED.

    Zero movement and zero FX are applied to any non-active / locked weapon arm across
    the entire `phase` cycle (0.0 -> 1.0).
    """
    mv = _norm_move(move)
    if mv not in _WEAPON_MOVES:
        mv = "thrust"
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)

    canon_name, builder, raw_arms, sw = _probe_canon_rig(canon, view=v, facing=fd, num_arms=num_arms)
    neutral_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=False)

    # Resolve explicitly locked indices
    explicit_locked: set = set()
    if locked_weapons:
        for lw in locked_weapons:
            if isinstance(lw, int):
                idx = lw if lw >= 0 else len(neutral_arms) + lw
                if 0 <= idx < len(neutral_arms):
                    explicit_locked.add(idx)
            else:
                for i, a in enumerate(neutral_arms):
                    if _weapon_matches(a.hold, str(lw)):
                        explicit_locked.add(i)

    # Resolve active arm index(es) matching active_weapon
    active_specs = (
        list(active_weapon)
        if isinstance(active_weapon, (list, tuple, set))
        else [active_weapon]
    )
    active_indices: List[int] = []
    for sp in active_specs:
        if isinstance(sp, int):
            idx = sp if sp >= 0 else len(neutral_arms) + sp
            if 0 <= idx < len(neutral_arms) and idx not in explicit_locked and idx not in active_indices:
                active_indices.append(idx)
        elif isinstance(sp, str) and sp.strip():
            for i, a in enumerate(neutral_arms):
                if i not in explicit_locked and _weapon_matches(a.hold, sp) and i not in active_indices:
                    active_indices.append(i)

    # Fallback: if deity doesn't natively carry active_weapon, pick first unlocked weapon arm
    if not active_indices:
        for i, a in enumerate(neutral_arms):
            if i not in explicit_locked and a.hold:
                active_indices.append(i)
                break
    if not active_indices and neutral_arms:
        active_indices.append(0)

    active_set = set(active_indices)
    locked_indices = tuple(i for i in range(len(neutral_arms)) if i not in active_set)

    posed_arms: List[Arm] = []
    fx_frags: List[str] = []
    for i, base_a in enumerate(neutral_arms):
        if i in active_set:
            act_a = _animate_single_weapon_arm(base_a, move=mv, phase=u, view=v, facing=fd)
            posed_arms.append(act_a)
            if include_fx:
                fk = mac.compute_weapon_tip_world(act_a, sw=sw, view=v, facing=fd)
                fx_frags.append(
                    _selective_motion_trail_svg(
                        move=mv,
                        wrist=fk["wrist"],
                        tip=fk["tip"],
                        tip_ang=fk["tip_angle"],
                        phase=u,
                        facing=fd,
                        scale=1.0,
                        view=v,
                    )
                )
        else:
            # 100% LOCKED: byte-for-byte identical copy of neutral guard arm!
            posed_arms.append(_clone_arm(base_a))

    legs = _combat_legs(canon_name, view=v, stance="guard")
    pose_dict: Dict[str, Any] = {
        "arms": posed_arms,
        "legs": legs,
        "tilt": 0.0,  # Zero torso tilt keeps locked weapon arms 100% rock-steady!
        "head_tilt": round(fd * (-1.5 if mv != "parry" else 1.0), 2),
        "expression": "angry" if mv in ("thrust", "slash", "overhead_strike") else "stern",
        "mouth": "grit",
        "unarmed": False,
    }
    fx_svg = "".join(fx_frags)

    result: Dict[str, Any] = {
        "mode": mv,
        "move": mv,
        "canon": canon_name,
        "active_weapon": active_weapon,
        "phase": u,
        "view": v,
        "facing": fd,
        "unarmed": False,
        "arms": posed_arms,
        "base_arms": neutral_arms,
        "active_indices": tuple(active_indices),
        "locked_indices": locked_indices,
        "fx_svg": fx_svg,
        "pose_dict": pose_dict,
    }
    if render_svg:
        result["svg"] = _render_single_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_dict,
            fx_design_svg=fx_svg,
            view=v,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            uid=uid,
            title_badge=f"{canon_name.upper()} · {str(active_weapon).upper()} {mv.replace('_', ' ').upper()} [{v.upper()}]",
        )
    return result


# ---------------------------------------------------------------------------
# 2A. Multi-Arm Unarmed Punch (`multi_arm_unarmed_punch`)
# ---------------------------------------------------------------------------

def _pick_named_arm_index(arms: Sequence[Arm], arm_spec: Union[str, int], facing: int = 1) -> int:
    if isinstance(arm_spec, int):
        idx = arm_spec if arm_spec >= 0 else len(arms) + arm_spec
        return max(0, min(len(arms) - 1, idx))
    s = str(arm_spec or "front_right").strip().lower().replace("-", "_").replace(" ", "_")
    want_back = "back" in s or "rear" in s
    want_left = "left" in s or s in ("l", "front_l", "back_l")
    want_right = "right" in s or s in ("r", "front_r", "back_r")
    want_sd = -1 if want_left else (1 if want_right else (1 if facing >= 0 else -1))

    # Prefer matching side + front/back tier
    for i, a in enumerate(arms):
        if a.sd == want_sd and bool(a.back) == want_back:
            return i
    for i, a in enumerate(arms):
        if a.sd == want_sd:
            return i
    return 0


def multi_arm_unarmed_punch(
    canon: Union[str, Callable[..., Any]] = "durga",
    phase: float = 0.5,
    punch_arm: Union[str, int] = "front_right",
    view: str = "side",
    facing: int = 1,
    include_fx: bool = True,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    num_arms: Optional[int] = None,
    render_svg: bool = True,
) -> Dict[str, Any]:
    """Bare-hand punch for a multi-armed being (`unarmed=True`), with all other arms
    held empty and steady in balanced martial guard."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)

    canon_name, builder, raw_arms, sw = _probe_canon_rig(canon, view=v, facing=fd, num_arms=num_arms)
    neutral_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=True)
    p_idx = _pick_named_arm_index(neutral_arms, punch_arm, facing=fd)

    # Punch envelope: anticipation shoulder coil (0..0.22) -> blazing snap (0.22..0.55) -> damped settle (0.55..1.0)
    ext, coil, _smear = _unarmed_punch_envelope(u)

    posed_arms: List[Arm] = []
    fx_svg = ""
    for i, base_a in enumerate(neutral_arms):
        if i == p_idx:
            sign_fwd = float(base_a.sd * fd)
            coil_dy = 6.0 * coil - 8.0 * ext
            if v == "side":
                u_des = _lerp(-34.0 - 8.0 * coil, 90.0, ext)
                f_des = _lerp(28.0 - 6.0 * coil, 98.0, ext)
                act_a = _clone_arm(
                    base_a,
                    upper=round(sign_fwd * u_des, 2),
                    fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
                    ul=round(_clamp(base_a.ul * _lerp(0.84, 1.18, ext), 152.0, 236.0), 1),
                    fl=round(_clamp(base_a.fl * _lerp(0.84, 1.18, ext), 150.0, 234.0), 1),
                    dy=round(_clamp(float(base_a.dy) + coil_dy, -32.0, 22.0), 1),
                    hand="fist",
                    hold=None,
                    hold_angle=0.0,
                )
            elif v == "3/4":
                # 3/4 depth-angled bare-hand punch with anticipation shoulder coil -> forward drive
                is_far = (base_a.sd == fd) or bool(getattr(base_a, "back", False))
                d_sc = 0.94 if is_far else 1.06
                act_a = _clone_arm(
                    base_a,
                    upper=round(_lerp(18.0 - 6.0 * coil, 96.0, ext), 2),
                    fore=round(_lerp(12.0 - 4.0 * coil, 102.0, ext), 2),
                    ul=round(_clamp(base_a.ul * _lerp(0.82, 1.16, ext) * d_sc, 146.0, 236.0), 1),
                    fl=round(_clamp(base_a.fl * _lerp(0.82, 1.16, ext) * d_sc, 144.0, 234.0), 1),
                    dy=round(_clamp(float(base_a.dy) + coil_dy, -32.0, 22.0), 1),
                    hand="fist",
                    hold=None,
                    hold_angle=0.0,
                )
            else:
                # Front view: 2.5D foreshortened shoulder coil -> forward-thrusting punch toward camera
                act_a = _clone_arm(
                    base_a,
                    upper=round(_lerp(24.0 - 6.0 * coil, 58.0, ext), 2),
                    fore=round(_lerp(16.0 - 4.0 * coil, 44.0, ext), 2),
                    ul=round(_clamp(base_a.ul * _lerp(0.95, 0.75, ext), 132.0, 220.0), 1),
                    fl=round(_clamp(base_a.fl * _lerp(0.93, 0.77, ext), 130.0, 218.0), 1),
                    dy=round(_clamp(float(base_a.dy) + coil_dy, -32.0, 22.0), 1),
                    hand="fist",
                    hold=None,
                    hold_angle=0.0,
                )
            posed_arms.append(act_a)
            if include_fx:
                _, E, W = mac._arm_joints_for_view(act_a, sw=sw, view=v, facing=fd)
                fx_svg = _unarmed_punch_fx_svg(E, W, phase=u, facing=fd, scale=1.0, view=v)
        else:
            # Balanced martial guard on all remaining empty arms
            posed_arms.append(_clone_arm(base_a, hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0))

    locked_indices = tuple(i for i in range(len(neutral_arms)) if i != p_idx)
    tilt_val = fd * (-1.2 * coil + 1.8 * ext) if v == "front" else fd * (-3.2 * coil + 4.8 * ext)
    pose_dict: Dict[str, Any] = {
        "arms": posed_arms,
        "legs": _combat_legs(canon_name, view=v, stance="lunge"),
        "tilt": round(tilt_val, 2),
        "head_tilt": round(-fd * (2.2 * ext - 1.2 * coil), 2),
        "expression": "angry",
        "mouth": "grit",
        "unarmed": True,
    }

    result: Dict[str, Any] = {
        "mode": "unarmed_punch",
        "move": "unarmed_punch",
        "canon": canon_name,
        "punch_arm": punch_arm,
        "phase": u,
        "view": v,
        "facing": fd,
        "unarmed": True,
        "arms": posed_arms,
        "base_arms": neutral_arms,
        "active_indices": (p_idx,),
        "locked_indices": locked_indices,
        "fx_svg": fx_svg,
        "pose_dict": pose_dict,
    }
    if render_svg:
        result["svg"] = _render_single_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_dict,
            fx_design_svg=fx_svg,
            view=v,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            uid=uid,
            title_badge=f"{canon_name.upper()} · UNARMED PUNCH [{v.upper()}]",
        )
    return result


# ---------------------------------------------------------------------------
# 2B. Multi-Arm Grasp / Choke (`multi_arm_grasp_choke`)
# ---------------------------------------------------------------------------

def multi_arm_grasp_choke(
    attacker_canon: Union[str, Callable[..., Any]] = "durga",
    defender_canon: Union[str, Callable[..., Any]] = "mahisha",
    phase: float = 0.5,
    grasp_hands: int = 1,
    view: str = "side",
    facing: int = 1,
    include_fx: bool = True,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    num_arms: Optional[int] = None,
    render_svg: bool = True,
) -> Dict[str, Any]:
    """Attacker grasps/chokes opponent's neck/collar with 1 or 2 bare hands while
    remaining multi-arms stay poised and empty, and defender visibly strains in a
    respectful, YouTube-safe warm-crayon storybook style."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    try:
        _gh = int(float(grasp_hands)) if grasp_hands is not None else 1
    except (TypeError, ValueError, OverflowError):
        _gh = 1
    n_grasp = 2 if _gh >= 2 else 1

    att_name, att_builder, att_raw, att_sw = _probe_canon_rig(attacker_canon, view=v, facing=fd, num_arms=num_arms)
    def_name, def_builder, def_raw, def_sw = _probe_canon_rig(defender_canon, view=v, facing=-fd)

    att_neutral = _build_neutral_guard_arms(att_raw, view=v, facing=fd, sw=att_sw, unarmed=True)
    def_neutral = _build_neutral_guard_arms(def_raw, view=v, facing=-fd, sw=def_sw, unarmed=True)

    # Pick 1 or 2 front arms on attacker for the neck/collar grasp
    front_indices = [i for i, a in enumerate(att_neutral) if not getattr(a, "back", False)]
    if not front_indices:
        front_indices = list(range(len(att_neutral)))
    grasp_indices = front_indices[:n_grasp]
    grasp_set = set(grasp_indices)
    locked_indices = tuple(i for i in range(len(att_neutral)) if i not in grasp_set)

    reach = _smoothstep(_clamp01(u / 0.28)) if u < 0.28 else 1.0
    hold_u = _clamp01((u - 0.28) / 0.72)
    lift = _smoothstep(min(1.0, hold_u * 2.2))
    squeeze = 0.5 + 0.5 * math.sin(u * 6.0 * math.pi)
    struggle_osc = math.sin(u * 9.0 * math.pi) * lift

    att_arms: List[Arm] = []
    for i, base_a in enumerate(att_neutral):
        if i in grasp_set:
            sign_fwd = float(base_a.sd * fd)
            rank = grasp_indices.index(i)
            lift_dy = -8.0 - rank * 6.0 - 7.0 * lift + math.cos(u * 8.0 * math.pi) * 1.5 * lift
            if v == "side":
                u_des = _lerp(42.0, 96.0 + rank * 8.0 + 4.0 * lift, reach)
                f_des = _lerp(66.0, 106.0 + rank * 6.0 + 3.0 * lift, reach)
                att_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(sign_fwd * u_des, 2),
                        fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
                        ul=round(_clamp(base_a.ul * _lerp(0.95, 1.12, reach), 156.0, 232.0), 1),
                        fl=round(_clamp(base_a.fl * _lerp(0.95, 1.12, reach), 154.0, 230.0), 1),
                        dy=round(lift_dy, 1),
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            elif v == "3/4":
                # 3/4 depth reach across diagonal to defender's collar/neck with lift tracking
                att_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(_lerp(40.0, 96.0 + rank * 6.0 + 4.0 * lift, reach), 2),
                        fore=round(_lerp(56.0, 104.0 + rank * 6.0 + 3.0 * lift, reach), 2),
                        ul=round(_clamp(base_a.ul * _lerp(0.94, 1.12, reach), 152.0, 230.0), 1),
                        fl=round(_clamp(base_a.fl * _lerp(0.94, 1.12, reach), 150.0, 228.0), 1),
                        dy=round(lift_dy, 1),
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            else:
                # Front view: centered forward collar grasp reaching toward defender with lift
                att_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(_lerp(38.0, 86.0 + rank * 6.0 + 4.0 * lift, reach), 2),
                        fore=round(_lerp(46.0, 96.0 + rank * 4.0 + 3.0 * lift, reach), 2),
                        ul=round(_clamp(base_a.ul * _lerp(0.92, 1.06, reach), 146.0, 224.0), 1),
                        fl=round(_clamp(base_a.fl * _lerp(0.92, 1.06, reach), 144.0, 222.0), 1),
                        dy=round(lift_dy + 2.0, 1),
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
        else:
            att_arms.append(_clone_arm(base_a, hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0))

    # Defender arms: struggling forearms raised with alternating micro-oscillation prying at attacker wrist
    def_arms: List[Arm] = []
    for i, base_d in enumerate(def_neutral):
        sign_def = float(base_d.sd * (-fd))
        arm_osc = struggle_osc * (5.5 if i == 0 else -5.5)
        if i < 2 and v == "side":
            u_des = 64.0 + i * 10.0 + squeeze * 3.5 + arm_osc * 0.6
            f_des = 124.0 + i * 8.0 + arm_osc
            def_arms.append(
                _clone_arm(
                    base_d,
                    upper=round(sign_def * u_des, 2),
                    fore=round(sign_def * f_des, 2),
                    hand="open",
                    hold=None,
                    hold_angle=0.0,
                )
            )
        elif i < 2 and v in ("3/4", "front"):
            u_d = (58.0 if v == "3/4" else 50.0) + i * 8.0 + squeeze * 3.5 + arm_osc * 0.6
            f_d = (128.0 if v == "3/4" else 134.0) + i * 6.0 + arm_osc
            def_arms.append(
                _clone_arm(
                    base_d,
                    upper=round(u_d, 2),
                    fore=round(f_d, 2),
                    hand="open",
                    hold=None,
                    hold_angle=0.0,
                )
            )
        else:
            def_arms.append(_clone_arm(base_d, hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0))

    att_pose: Dict[str, Any] = {
        "arms": att_arms,
        "legs": _combat_legs(att_name, view=v, stance="lunge"),
        "tilt": round(fd * 4.5 * reach, 2),
        "head_tilt": round(-fd * 2.0, 2),
        "expression": "angry",
        "mouth": "grit",
        "unarmed": True,
    }
    def_pose: Dict[str, Any] = {
        "arms": def_arms,
        "legs": _combat_legs(def_name, view=v, stance="stagger"),
        "tilt": round(fd * (6.5 + 2.0 * squeeze), 2),
        "head_tilt": round(fd * (8.5 + 2.5 * squeeze), 2),
        "expression": "surprised" if "surprised" in ch.EXPR else "stern",
        "mouth": "grit",
        "unarmed": True,
    }

    svg_str = ""
    fx_svg = ""
    if render_svg or include_fx:
        svg_str, fx_svg = _render_grasp_duel_svg(
            att_name=att_name,
            att_builder=att_builder,
            att_pose=att_pose,
            def_name=def_name,
            def_builder=def_builder,
            def_pose=def_pose,
            phase=u,
            view=v,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            include_fx=include_fx,
            uid=uid,
        )

    result: Dict[str, Any] = {
        "mode": "grasp_choke",
        "move": "grasp_choke",
        "canon": att_name,
        "attacker_canon": att_name,
        "defender_canon": def_name,
        "grasp_hands": n_grasp,
        "phase": u,
        "view": v,
        "facing": fd,
        "unarmed": True,
        "arms": att_arms,
        "base_arms": att_neutral,
        "attacker_arms": att_arms,
        "defender_arms": def_arms,
        "active_indices": tuple(grasp_indices),
        "locked_indices": locked_indices,
        "fx_svg": fx_svg,
        "pose_dict": att_pose,
        "attacker_pose_dict": att_pose,
        "defender_pose_dict": def_pose,
    }
    if render_svg:
        result["svg"] = svg_str
    return result


# ---------------------------------------------------------------------------
# 2C. Multi-Arm Two-Hand Divine Bow (`multi_arm_two_hand_bow`)
# ---------------------------------------------------------------------------

def multi_arm_two_hand_bow(
    canon: Union[str, Callable[..., Any]] = "durga",
    phase: float = 0.5,
    fire_arrow: bool = True,
    view: str = "side",
    facing: int = 1,
    include_fx: bool = True,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    num_arms: Optional[int] = None,
    render_svg: bool = True,
) -> Dict[str, Any]:
    """Multi-armed being dismisses all other weapons and uses EXACTLY TWO hands to draw,
    aim, and release a divine bow & arrow while all remaining extra arms stay empty and
    locked at guard."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)

    canon_name, builder, raw_arms, sw = _probe_canon_rig(canon, view=v, facing=fd, num_arms=num_arms)
    neutral_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=True)

    # Pick exactly 2 front arms: bow_arm (extends forward) and draw_arm (pulls string back)
    front_l = [i for i, a in enumerate(neutral_arms) if a.sd < 0 and not getattr(a, "back", False)]
    front_r = [i for i, a in enumerate(neutral_arms) if a.sd > 0 and not getattr(a, "back", False)]
    bow_idx = front_l[0] if front_l else 0
    draw_idx = front_r[0] if front_r else (1 if len(neutral_arms) > 1 else 0)
    if draw_idx == bow_idx and len(neutral_arms) > 1:
        draw_idx = 1 if bow_idx == 0 else 0

    # Draw curve: dynamic limb-flex draw (0.0..0.55) -> crisp bowstring release & vibration wave (0.55..1.0)
    if u < 0.55 or not fire_arrow:
        draw_t = _smoothstep(min(1.0, u / 0.55))
        rel_t = 0.0
    else:
        draw_t = 1.0
        rel_t = _smoothstep((u - 0.55) / 0.45)

    posed_arms: List[Arm] = []
    for i, base_a in enumerate(neutral_arms):
        sign_fwd = float(base_a.sd * fd)
        if i == bow_idx:
            # Bow hand extends straight forward at chest/eye level
            if v == "side":
                u_des = _lerp(66.0, 92.0, draw_t)
                f_des = _lerp(82.0, 100.0, draw_t)
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(sign_fwd * u_des, 2),
                        fore=round(sign_fwd * f_des, 2),
                        ul=round(_clamp(base_a.ul * 1.08, 160.0, 226.0), 1),
                        fl=round(_clamp(base_a.fl * 1.08, 158.0, 224.0), 1),
                        dy=-6.0,
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            elif v == "3/4":
                # 3/4 depth bow arm extending diagonally forward along gaze via sign_fwd
                u_des = _lerp(66.0, 92.0, draw_t)
                f_des = _lerp(78.0, 98.0, draw_t)
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(sign_fwd * u_des, 2),
                        fore=round(sign_fwd * f_des, 2),
                        ul=round(_clamp(base_a.ul * 1.06, 156.0, 224.0), 1),
                        fl=round(_clamp(base_a.fl * 1.06, 154.0, 222.0), 1),
                        dy=-6.0,
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            else:
                # Front view: 2.5D foreshortened bow hand holding divine bow centered toward viewer
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(_lerp(46.0, 56.0, draw_t), 2),
                        fore=round(_lerp(36.0, 28.0, draw_t), 2),
                        ul=round(_clamp(base_a.ul * 0.86, 138.0, 206.0), 1),
                        fl=round(_clamp(base_a.fl * 0.82, 134.0, 200.0), 1),
                        dy=-8.0,
                        hand="fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
        elif i == draw_idx:
            # Draw hand pulls bowstring back to cheek/shoulder, then opens on release
            if v == "side":
                u_des = _lerp(54.0, -18.0 - 10.0 * rel_t, draw_t)
                f_des = _lerp(92.0, 126.0 - 20.0 * rel_t, draw_t)
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(sign_fwd * u_des, 2),
                        fore=round(sign_fwd * max(u_des + 12.0, f_des), 2),
                        ul=round(_clamp(base_a.ul * 0.96, 154.0, 212.0), 1),
                        fl=round(_clamp(base_a.fl * 0.96, 152.0, 210.0), 1),
                        dy=-8.0,
                        hand="open" if (fire_arrow and rel_t > 0.12) else "fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            elif v == "3/4":
                # 3/4 depth draw hand pulling bowstring back to near cheek/shoulder via sign_fwd
                u_des = _lerp(52.0, -14.0 - 8.0 * rel_t, draw_t)
                f_des = _lerp(88.0, 122.0 - 16.0 * rel_t, draw_t)
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(sign_fwd * u_des, 2),
                        fore=round(sign_fwd * max(u_des + 12.0, f_des), 2),
                        ul=round(_clamp(base_a.ul * 0.94, 148.0, 210.0), 1),
                        fl=round(_clamp(base_a.fl * 0.94, 146.0, 208.0), 1),
                        dy=-8.0,
                        hand="open" if (fire_arrow and rel_t > 0.12) else "fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
            else:
                # Front view: draw hand pulls string near center-cheek with foreshortened elbow
                posed_arms.append(
                    _clone_arm(
                        base_a,
                        upper=round(_lerp(42.0, 30.0, draw_t), 2),
                        fore=round(_lerp(112.0, 142.0 - 12.0 * rel_t, draw_t), 2),
                        ul=round(_clamp(base_a.ul * 0.88, 140.0, 206.0), 1),
                        fl=round(_clamp(base_a.fl * 0.86, 138.0, 202.0), 1),
                        dy=-10.0,
                        hand="open" if (fire_arrow and rel_t > 0.12) else "fist",
                        hold=None,
                        hold_angle=0.0,
                    )
                )
        else:
            # ALL extra arms: 100% empty and locked steady in neutral guard!
            posed_arms.append(_clone_arm(base_a, hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0))

    active_indices = (bow_idx, draw_idx) if bow_idx != draw_idx else (bow_idx,)
    locked_indices = tuple(i for i in range(len(neutral_arms)) if i not in active_indices)

    _, _, bow_w = mac._arm_joints_for_view(posed_arms[bow_idx], sw=sw, view=v, facing=fd)
    _, _, draw_w = mac._arm_joints_for_view(posed_arms[draw_idx], sw=sw, view=v, facing=fd)
    bow_fx_svg = (
        _divine_two_hand_bow_svg(
            bow_wrist=bow_w,
            draw_wrist=draw_w,
            phase=u,
            fire_arrow=fire_arrow,
            facing=fd,
            scale=1.0,
            view=v,
        )
        if include_fx
        else ""
    )

    pose_dict: Dict[str, Any] = {
        "arms": posed_arms,
        "legs": _combat_legs(canon_name, view=v, stance="archer"),
        "tilt": 0.0,  # Zero torso tilt keeps all extra empty guard arms 100% rock-steady!
        "head_tilt": round(fd * 1.5, 2),
        "expression": "stern",
        "mouth": "soft",
        "unarmed": True,
    }

    result: Dict[str, Any] = {
        "mode": "two_hand_bow",
        "move": "two_hand_bow",
        "canon": canon_name,
        "phase": u,
        "view": v,
        "facing": fd,
        "fire_arrow": bool(fire_arrow),
        "arrow_progress": round(rel_t, 4),
        "unarmed": True,
        "arms": posed_arms,
        "base_arms": neutral_arms,
        "bow_arm_index": bow_idx,
        "draw_arm_index": draw_idx,
        "active_indices": active_indices,
        "locked_indices": locked_indices,
        "empty_locked_indices": locked_indices,
        "fx_svg": bow_fx_svg,
        "pose_dict": pose_dict,
    }
    if render_svg:
        result["svg"] = _render_single_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_dict,
            fx_design_svg=bow_fx_svg,
            view=v,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            uid=uid,
            title_badge=f"{canon_name.upper()} · TWO-HAND DIVINE BOW [{v.upper()}] ({len(locked_indices)} EMPTY)",
        )
    return result


# ---------------------------------------------------------------------------
# Internal Scene Composers
# ---------------------------------------------------------------------------

def _combat_legs(canon_name: str, view: str = "side", stance: str = "guard") -> Dict[str, Any]:
    v = _norm_view(view)
    is_sari = canon_name in ("chandika", "durga")
    if v == "side":
        if stance == "lunge":
            return (
                {"L": {"thigh": 16.0, "shin": 5.0, "lift": 0.0}, "R": {"thigh": -14.0, "shin": -16.0, "lift": 0.06}}
                if is_sari
                else {"L": {"thigh": 26.0, "shin": 8.0, "lift": 0.0}, "R": {"thigh": -22.0, "shin": -24.0, "lift": 0.12}}
            )
        if stance == "stagger":
            return {"L": {"thigh": -14.0, "shin": -18.0, "lift": 0.08}, "R": {"thigh": 18.0, "shin": 8.0, "lift": 0.0}}
        if stance == "archer":
            return (
                {"L": {"thigh": 14.0, "shin": 4.0, "lift": 0.0}, "R": {"thigh": -12.0, "shin": -14.0, "lift": 0.03}}
                if is_sari
                else {"L": {"thigh": 22.0, "shin": 6.0, "lift": 0.0}, "R": {"thigh": -18.0, "shin": -20.0, "lift": 0.05}}
            )
        return (
            {"L": {"thigh": 12.0, "shin": 4.0, "lift": 0.0}, "R": {"thigh": -10.0, "shin": -12.0, "lift": 0.03}}
            if is_sari
            else {"L": {"thigh": 18.0, "shin": 6.0, "lift": 0.0}, "R": {"thigh": -15.0, "shin": -18.0, "lift": 0.05}}
        )
    if v == "3/4":
        if stance == "lunge":
            return {"L": {"thigh": 18.0, "shin": 5.0, "lift": 0.0}, "R": {"thigh": 10.0, "shin": 2.0, "lift": 0.02}}
        if stance == "stagger":
            return {"L": {"thigh": 10.0, "shin": 2.0, "lift": 0.03}, "R": {"thigh": 18.0, "shin": 6.0, "lift": 0.0}}
        if stance == "archer":
            return {"L": {"thigh": 16.0, "shin": 4.0, "lift": 0.0}, "R": {"thigh": 11.0, "shin": 3.0, "lift": 0.0}}
        return {"L": {"thigh": 15.0, "shin": 4.0, "lift": 0.0}, "R": {"thigh": 11.0, "shin": 3.0, "lift": 0.0}}
    if stance == "lunge":
        return {"L": {"thigh": 18.0, "shin": 5.0, "lift": 0.0}, "R": {"thigh": 18.0, "shin": 5.0, "lift": 0.0}}
    if stance == "archer":
        return {"L": {"thigh": 16.0, "shin": 4.0, "lift": 0.0}, "R": {"thigh": 16.0, "shin": 4.0, "lift": 0.0}}
    return {
        "L": {"thigh": 14.0, "shin": 4.0, "lift": 0.0},
        "R": {"thigh": 14.0, "shin": 4.0, "lift": 0.0},
    }


def _backdrop_parchment(width: int, height: int, bg: str, ground_y: float) -> str:
    bg_safe = _sanitize_bg(bg, default=PARCHMENT_WARM)
    return "".join([
        f'<rect width="{width}" height="{height}" fill="{bg_safe}" stroke="none"/>',
        _rad_glow(
            width * 0.50, height * 0.44, width * 0.72, height * 0.74,
            [(0.0, CREAM_CORE, 0.46), (0.60, bg_safe, 0.12), (1.0, PARCHMENT_EDGE, 0.18)],
            prefix="sbg",
        ),
        f'<rect x="0" y="{ground_y - 10:.1f}" width="{width}" height="{height - ground_y + 10:.1f}" '
        f'fill="{PARCHMENT_AGED}" opacity="0.65" stroke="none"/>',
        f'<line x1="0" y1="{ground_y - 10:.1f}" x2="{width}" y2="{ground_y - 10:.1f}" '
        f'stroke="{SANDSTONE}" stroke-width="2.5" opacity="0.72"/>',
    ])


def _render_single_fighter_svg(
    canon_name: str,
    builder: Callable[..., Any],
    pose_dict: Dict[str, Any],
    fx_design_svg: str,
    view: str,
    facing: int,
    width: int,
    height: int,
    bg: str,
    uid: Optional[str],
    title_badge: str = "",
    armour: Any = None,
    chest_armour: Any = None,
) -> str:
    width = max(240, _safe_int(width, 1280, 240, 4096))
    height = max(240, _safe_int(height, 720, 240, 4096))
    fig_uid = _clean_uid(uid, prefix=f"sac_{canon_name[:3]}")
    v = _norm_view(view)
    fd = _norm_facing(facing)
    expr = pose_dict.get("expression", "stern")
    if expr not in ch.EXPR:
        expr = "angry"

    is_unarmed = bool(pose_dict.get("unarmed", False))
    build_kw: Dict[str, Any] = {
        "uid": fig_uid,
        "em": expr,
        "view": v,
        "facing": fd,
        "arms": pose_dict["arms"],
        "legs": pose_dict.get("legs"),
        "tilt": pose_dict.get("tilt", 0.0),
        "head_tilt": pose_dict.get("head_tilt", 0.0),
        "mouth": pose_dict.get("mouth", "grit"),
    }
    if armour is not None:
        build_kw["armour"] = armour
    if chest_armour is not None:
        build_kw["chest_armour"] = chest_armour
    if is_unarmed:
        build_kw["hide_hand_weapon"] = "all"
    if "replace_arms" in inspect.signature(builder).parameters:
        build_kw["replace_arms"] = True
    fig = builder(**_filter_builder_kwargs(builder, build_kw))
    main_f = getattr(fig, "main", fig)
    if hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, [_clone_arm(a) for a in pose_dict["arms"]])

    n_arms = len(pose_dict["arms"])
    is_ravana = canon_name in ("ravana", "dashagriva") or ("ravana" in str(canon_name).lower())
    wide_factor = 1.50 if is_ravana else (1.28 if n_arms >= 8 else (1.16 if n_arms >= 6 else 1.06))
    ps = min(width / (1340.0 * wide_factor), height / (1980.0 if is_ravana else 1740.0))
    if v == "side":
        px = width * (0.42 if fd > 0 else 0.58)
    elif v == "3/4":
        px = width * (0.46 if fd > 0 else 0.54)
    else:
        px = width * 0.50
    py = height * (0.465 if is_ravana else 0.38)
    fig.place(px, py, ps)

    ground_y = min(height - 24.0, py + (1865.0 - DESIGN_HEAD_Y) * ps)
    bg_parts = [
        _backdrop_parchment(width, height, bg, ground_y),
        f'<ellipse cx="{px:.1f}" cy="{ground_y:.1f}" rx="{210.0 * ps:.1f}" ry="{28.0 * ps:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.16" stroke="none"/>',
    ]

    main_fig = getattr(fig, "main", fig)
    sw_fig = _safe_float(getattr(main_fig, "sw", 140.0), 140.0, 60.0, 280.0)
    arm_prof = _detect_armour_pauldron_profile(
        main_fig, canon_name=canon_name, armour=armour, chest_armour=chest_armour, sw=sw_fig
    )
    pld_out = float(arm_prof["pauldron_out_px"]) if arm_prof["has_pauldrons"] else 0.0
    dissolve_back_svg = _dissolving_weapons_shimmer_svg(
        pose_dict["arms"], fig_main=main_fig, sw=sw_fig, view=v, facing=fd,
        uid=f"{fig_uid}_dwb", layer_filter="back", pauldron_clearance=pld_out,
    )
    dissolve_front_props_svg = _dissolving_weapons_shimmer_svg(
        pose_dict["arms"], fig_main=main_fig, sw=sw_fig, view=v, facing=fd,
        uid=f"{fig_uid}_dwfp", layer_filter="front", pauldron_clearance=pld_out,
    )
    dissolve_front_motes_svg = _dissolving_weapons_shimmer_svg(
        pose_dict["arms"], fig_main=None, sw=sw_fig, view=v, facing=fd,
        uid=f"{fig_uid}_dwf", layer_filter="back", pauldron_clearance=pld_out,
    )
    dissolve_front_svg = (dissolve_front_props_svg or "") + (dissolve_front_motes_svg or "")
    fig_tilt = float(getattr(main_fig, "tilt", 0.0) or 0.0)
    sx_fig = -fig.ps if fig.pf else fig.ps
    tilt_tf = (
        f" rotate({fig_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})"
        if abs(fig_tilt) > 1e-3
        else ""
    )
    design_tf = (
        f'transform="translate({fig.px:.2f} {fig.py:.2f}) scale({sx_fig:.4f} {fig.ps:.4f}) '
        f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}"'
    )
    if dissolve_back_svg:
        bg_parts.append(f'<g data-layer="selective_arm_dissolve_back" {design_tf}>{dissolve_back_svg}</g>')

    fg_parts: List[str] = []
    combined_fg_fx = (dissolve_front_svg or "") + (fx_design_svg or "")
    if combined_fg_fx:
        fg_parts.append(f'<g data-layer="selective_arm_fx" {design_tf}>{combined_fg_fx}</g>')

    if title_badge and width >= 700:
        fg_parts.append(
            f'<g data-layer="badge">'
            f'<rect x="24" y="18" width="{min(width - 48, max(260, len(title_badge) * 11 + 44))}" height="34" rx="17" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.2" opacity="0.92"/>'
            f'<text x="44" y="40" font-family="Georgia, serif" font-size="14" font-weight="bold" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(title_badge)}</text>'
            f"</g>"
        )

    return scene([fig], bg="".join(bg_parts), w=width, h=height, fg="".join(fg_parts))



# ---------------------------------------------------------------------------
# Native Aerial 40/60 deg Bird's-Eye Renderer (birdseye_projection_core)
# ---------------------------------------------------------------------------

def _scope_prop_svg_ids(raw_svg: str, prefix: str) -> str:
    """Namespace internal SVG gradient/filter IDs inside a PROPS fragment."""
    if not raw_svg:
        return ""
    ids = set(re.findall(r'\bid="([^"]+)"', raw_svg))
    if not ids:
        return raw_svg
    out = raw_svg
    for old_id in sorted(ids, key=len, reverse=True):
        new_id = f"{prefix}_{old_id}"
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f'url(#{old_id})', f'url(#{new_id})')
        out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
    return out


def _backdrop_aerial_parchment(
    width: int,
    height: int,
    bg: str,
    cam: bpc.PitchCamera,
    cx: float,
    ground_cy: float,
    uid: str,
) -> str:
    """Warm grainy Shin-chan crayon aerial backdrop with foreshortened sacred arena rings."""
    bg_safe = _sanitize_bg(bg, default=PARCHMENT_WARM)
    hy = _clamp(cam.horizon_y, height * 0.08, height * 0.56)
    parts: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{PARCHMENT_IVORY}"/>'
        f'<stop offset="100%" stop-color="{bg_safe}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{PARCHMENT_AGED}"/>'
        f'<stop offset="55%" stop-color="{bg_safe}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_EDGE}"/>'
        f'</linearGradient>'
        f'</defs>',
        f'<rect x="0" y="0" width="{width}" height="{hy + 8.0:.1f}" fill="url(#{uid}_sky)" stroke="none"/>',
        f'<rect x="0" y="{hy:.1f}" width="{width}" height="{max(1.0, height - hy):.1f}" fill="url(#{uid}_gnd)" stroke="none"/>',
        _rad_glow(
            cx,
            ground_cy - height * 0.08,
            width * 0.82,
            height * 0.82,
            [(0.0, CREAM_CORE, 0.36), (0.55, bg_safe, 0.10), (1.0, bg_safe, 0.0)],
            prefix=f"{uid}_ag",
        ),
        f'<line x1="0" y1="{hy:.1f}" x2="{width}" y2="{hy:.1f}" '
        f'stroke="{SANDSTONE}" stroke-width="2.2" opacity="0.70"/>',
    ]

    # Concentric foreshortened sacred mandapa arena rings projected on ground plane (z3=0)
    for r_idx, rad_u in enumerate((76.0, 128.0, 182.0)):
        rx, ry = cam.ellipse_radii(rad_u, rad_u, z3=0.0)
        rx = min(rx, width * 0.46)
        ry = max(6.0, min(ry, height * 0.34))
        sw_ring = 2.2 if r_idx == 0 else (1.7 if r_idx == 1 else 1.3)
        dash = "" if r_idx == 0 else ' stroke-dasharray="10 7"'
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{ground_cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{SANDSTONE}" stroke-width="{sw_ring:.1f}"{dash} '
            f'opacity="{0.58 - r_idx * 0.12:.2f}"/>'
        )
    # Subtle cardinal ground ticks to reinforce 40/60 deg ground-plane perspective
    rx_in, ry_in = cam.ellipse_radii(78.0, 78.0, z3=0.0)
    rx_out, ry_out = cam.ellipse_radii(180.0, 180.0, z3=0.0)
    rx_out = min(rx_out, width * 0.45)
    ry_out = min(ry_out, height * 0.33)
    for deg in (0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0):
        a = math.radians(deg)
        x0 = cx + math.cos(a) * min(rx_in, rx_out * 0.55)
        y0 = ground_cy + math.sin(a) * min(ry_in, ry_out * 0.55)
        x1 = cx + math.cos(a) * rx_out
        y1 = ground_cy + math.sin(a) * ry_out
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{SANDSTONE}" stroke-width="1.2" opacity="0.34"/>'
        )
    return "".join(parts)


def _aerial_shoulder_shimmer_svg(
    sh_pts: Sequence[Tuple[float, float]],
    retract_t: float,
    retracted_count: int,
    scale_px: float,
    uid: str,
    mode: str = "retract",
    phase: float = 0.5,
    armour_safe: bool = False,
    pauldron_style: str = "none",
) -> str:
    """Warm-gold 12 Hz on-twos shoulder-socket shimmer motes projected onto 3D aerial sockets."""
    rt = _clamp01(_safe_float(retract_t, 0.5, 0.0, 1.0))
    rc = _safe_int(retracted_count, 0, 0, 24)
    if rt <= 0.04 or rt >= 0.96 or rc <= 0 or not sh_pts:
        return ""
    norm_u = _clamp01((rt - 0.04) / 0.92)
    env = math.sin(math.pi * norm_u) ** 0.70
    sc = _clamp(scale_px, 0.35, 2.2)
    _bp, boil_step = _quantize_on_twos(_safe_float(phase, rt, 0.0, 1.0), cadence_hz=ON_TWOS_HZ, duration_s=1.0)
    mote_cols = (GOLD_RETRACT, SAFFRON_WARM, PARCHMENT_IVORY)
    parts: List[str] = [
        f'<g data-fx="aerial_arm_retraction_shimmer" data-mode="{mode}" '
        f'data-armour-safe="{"true" if armour_safe else "false"}" '
        f'data-pauldron-style="{_xml_escape(str(pauldron_style or "none"))}" '
        f'data-retract-t="{rt:.3f}" data-on-twos-step="{boil_step}" pointer-events="none">'
    ]
    for s_idx, (sx, sy) in enumerate(sh_pts):
        out_dir = -1.0 if s_idx == 0 else 1.0
        bdx, bdy, brot = _on_twos_boil(boil_step, seed=s_idx * 17 + 7)
        sx_b = sx + bdx * 1.5 * sc
        sy_b = sy + bdy * 1.5 * sc
        r_glow = (24.0 + 11.0 * env) * sc
        parts.append(
            _rad_glow(
                sx_b + (out_dir * 4.0 * sc if armour_safe else 0.0), sy_b, r_glow, r_glow * 0.84,
                [(0.0, PARCHMENT_IVORY, 0.76 * env), (0.48, GOLD_RETRACT, 0.50 * env), (1.0, SAFFRON_WARM, 0.0)],
                prefix=f"{uid}_ash{s_idx}",
            )
        )
        ring_r = ((16.0 + 12.0 * norm_u) if mode == "manifest" else (22.0 - 8.5 * norm_u)) * sc
        if armour_safe:
            a_top = math.radians(-115.0 if out_dir < 0 else -65.0)
            a_bot = math.radians(-245.0 if out_dir < 0 else 65.0)
            x_t = sx_b + math.cos(a_top) * ring_r
            y_t = sy_b + math.sin(a_top) * ring_r * 0.82
            x_b = sx_b + math.cos(a_bot) * ring_r
            y_b = sy_b + math.sin(a_bot) * ring_r * 0.82
            ctrl_x = sx_b + out_dir * (ring_r * 1.48)
            parts.append(
                f'<path d="M{x_t:.1f} {y_t:.1f} Q{ctrl_x:.1f} {sy_b:.1f} {x_b:.1f} {y_b:.1f}" '
                f'fill="none" stroke="{AMBER_DEEP}" stroke-width="{2.6 * sc:.1f}" '
                f'stroke-dasharray="{5.0 * sc:.1f} {3.5 * sc:.1f}" stroke-linecap="round" opacity="{0.86 * env:.2f}"/>'
                f'<path d="M{x_t:.1f} {y_t:.1f} Q{ctrl_x - out_dir * 2.0 * sc:.1f} {sy_b:.1f} {x_b:.1f} {y_b:.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{1.4 * sc:.1f}" stroke-linecap="round" opacity="{0.94 * env:.2f}"/>'
            )
        else:
            parts.append(
                f'<ellipse cx="{sx_b:.1f}" cy="{sy_b:.1f}" rx="{max(5.0, ring_r):.1f}" ry="{max(4.0, ring_r * 0.78):.1f}" '
                f'fill="none" stroke="{AMBER_DEEP}" stroke-width="{2.2 * sc:.1f}" '
                f'stroke-dasharray="{5.5 * sc:.1f} {4.0 * sc:.1f}" opacity="{0.82 * env:.2f}"/>'
                f'<ellipse cx="{sx_b:.1f}" cy="{sy_b:.1f}" rx="{max(4.0, ring_r - 1.8):.1f}" ry="{max(3.0, (ring_r - 1.8) * 0.78):.1f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{1.2 * sc:.1f}" opacity="{0.90 * env:.2f}"/>'
            )
        n_motes = max(6, min(12, 4 + rc))
        spin_dir = -1.0 if mode == "manifest" else 1.0
        for m_i in range(n_motes):
            if armour_safe:
                frac_m = (m_i / float(max(1, n_motes - 1))) - 0.5
                base_deg = (180.0 if out_dir < 0 else 0.0) + frac_m * 155.0 + spin_dir * (norm_u - 0.5) * 34.0
                ang = math.radians(base_deg)
            else:
                ang = math.radians(m_i * (360.0 / n_motes) + spin_dir * norm_u * 135.0 + s_idx * 29.0)
            dist = ((14.0 + 22.0 * norm_u) if mode == "manifest" else (30.0 - 14.0 * norm_u)) * sc
            mx = sx_b + math.cos(ang) * dist
            my = sy_b + math.sin(ang) * dist * 0.78 - 5.0 * norm_u * sc
            mr = (2.8 + (m_i % 3) * 1.1) * sc
            col = mote_cols[m_i % len(mote_cols)]
            if m_i % 2 == 0:
                pts = (
                    f"{mx:.1f},{my - mr * 1.5:.1f} {mx + mr * 0.75:.1f},{my:.1f} "
                    f"{mx:.1f},{my + mr * 1.5:.1f} {mx - mr * 0.75:.1f},{my:.1f}"
                )
                parts.append(
                    f'<polygon points="{pts}" fill="{GOLD_LIGHT}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="{1.1 * sc:.1f}" opacity="{0.92 * env:.2f}"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{max(1.2, mr):.1f}" '
                    f'fill="{col}" stroke="{AMBER_DEEP}" stroke-width="{1.0 * sc:.1f}" '
                    f'opacity="{0.86 * env:.2f}"/>'
                )
        parts.append(
            _star_burst(
                sx_b + (out_dir * 3.5 * sc if armour_safe else 0.0), sy_b, (9.0 + 5.0 * env) * sc,
                fill=GOLD_LIGHT, rim=AMBER_DEEP, rot=norm_u * 50.0 + brot * 14.0, opacity=0.92 * env,
            )
        )
    parts.append("</g>")
    return "".join(parts)


def _render_aerial_char_core(
    canon_name: str,
    main_f: Any,
    arms: Sequence[Arm],
    cam: bpc.PitchCamera,
    pitch_deg: float,
    uid: str,
    phase: float = 0.5,
    mode: str = "thrust",
    active_indices: Optional[Sequence[int]] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    include_fx: bool = True,
    include_shimmer: bool = True,
    retract_t: float = 0.0,
    shimmer_mode: str = "retract",
    altitude_px: float = 0.0,
    armour_profile: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str]:
    """Render a foreshortened 40/60 deg character + radial multi-arm weapon fan via `bpc.PitchCamera`."""
    cos_p, sin_p = bpc.foreshorten_factors(pitch_deg)
    t_steep = bpc.steepness_t(pitch_deg)
    u = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    sc_px = _clamp(cam.scale / 2.2, 0.40, 2.0)

    is_female = getattr(main_f, "gender", "male") == "female"
    sk_dict = getattr(main_f, "sk", {}) or {}
    sk_base = _sanitize_color(sk_dict.get("base", "#e6b88a"), "#e6b88a")
    sk_light = _sanitize_color(sk_dict.get("light", "#f4d2a8"), "#f4d2a8")
    sk_shade = _sanitize_color(sk_dict.get("shade", "#b88258"), "#b88258")
    uc_col = _sanitize_color(getattr(main_f, "uc", SAFFRON_WARM), SAFFRON_WARM)
    lc_col = _sanitize_color(getattr(main_f, "lc", VERMILION_CLAY), VERMILION_CLAY)
    hc_col = _sanitize_color(getattr(main_f, "hc", INK_CHARCOAL), INK_CHARCOAL)
    trim_col = _sanitize_color(getattr(main_f, "trim", GOLD_SHIN), GOLD_SHIN)
    lower_kind = str(getattr(main_f, "lower", "dhoti") or "dhoti").lower()
    is_shiva = (canon_name in ("shiva", "mahadeva", "rudra")) or (lower_kind == "tiger")
    is_asura = canon_name in ("ravana", "dashagriva", "mahisha", "mahishasura", "raktabija", "shumbha")
    is_ravana = canon_name in ("ravana", "dashagriva") or ("ravana" in str(canon_name).lower())

    arm_prof = armour_profile if isinstance(armour_profile, dict) else _detect_armour_pauldron_profile(
        main_f, canon_name=canon_name
    )
    has_armour = bool(arm_prof.get("has_armour", False))
    has_pauldrons = bool(arm_prof.get("has_pauldrons", False))
    arm_style = str(arm_prof.get("style", "none"))
    arm_col, arm_dk, arm_lt, arm_tr, arm_acc = arm_prof.get("palette", _ARMOUR_PALETTES_WARM["kavacha"])
    pld_3d_out = float(arm_prof.get("pauldron_3d_out", 0.0)) if has_pauldrons else 0.0

    head_z, neck_z, sh_z, chest_z, waist_z, hip_z, foot_z = (
        166.0, 142.0, 128.0, 110.0, 88.0, 68.0, 0.0
    )
    sw3 = 23.0 if is_female else 28.0
    ww3 = 14.5 if is_female else 19.0
    hem3 = 34.0 if (is_female or lower_kind == "sari") else 25.0

    alt_safe = _safe_float(altitude_px, 0.0, 0.0, 400.0)
    sh_info = bpc.project_altitude_shadow(
        cx=cam.cx,
        cy=cam.cy,
        altitude_px=alt_safe,
        pitch_deg=pitch_deg,
        radius_x=max(32.0, (48.0 + min(30.0, len(arms) * 3.4) + pld_3d_out * 0.6) * cam.scale * 0.68),
        sun_az=38.0,
        sun_el=48.0,
    )
    fan_sh_rx = max(18.0, sh_info["rx"] * (1.28 + 0.04 * min(10, len(arms))))
    fan_sh_ry = max(9.0, sh_info["ry"] * 1.08)
    shadow_svg = "".join([
        f'<g data-layer="aerial_altitude_shadow" data-pitch-deg="{pitch_deg:.1f}" '
        f'data-altitude-px="{alt_safe:.1f}" pointer-events="none">',
        _rad_glow(
            sh_info["sx"], sh_info["sy"],
            fan_sh_rx, fan_sh_ry,
            [(0.0, SHADOW_PLUM, min(0.52, sh_info["opacity"] * 1.10)),
             (0.58, UMBER_GROUND, min(0.34, sh_info["opacity"] * 0.72)),
             (1.0, UMBER_GROUND, 0.0)],
            prefix=f"{uid}_shd",
        ),
        f'<ellipse cx="{sh_info["sx"] - fan_sh_rx * 0.36:.1f}" cy="{sh_info["sy"] - fan_sh_ry * 0.14:.1f}" '
        f'rx="{fan_sh_rx * 0.36:.1f}" ry="{fan_sh_ry * 0.34:.1f}" fill="{UMBER_GROUND}" opacity="0.16" stroke="none"/>',
        f'<ellipse cx="{sh_info["sx"] + fan_sh_rx * 0.36:.1f}" cy="{sh_info["sy"] - fan_sh_ry * 0.14:.1f}" '
        f'rx="{fan_sh_rx * 0.36:.1f}" ry="{fan_sh_ry * 0.34:.1f}" fill="{UMBER_GROUND}" opacity="0.16" stroke="none"/>',
        f'<ellipse cx="{cam.cx:.1f}" cy="{cam.cy:.1f}" '
        f'rx="{max(16.0, 32.0 * cam.scale * 0.68):.1f}" ry="{max(7.0, 32.0 * cam.scale * 0.68 * max(0.38, sin_p)):.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.30" stroke="none"/>',
        "</g>",
    ])

    defs: List[str] = [
        f'<linearGradient id="{uid}_sk" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{sk_light}"/><stop offset="52%" stop-color="{sk_base}"/>'
        f'<stop offset="100%" stop-color="{sk_shade}"/></linearGradient>',
        f'<linearGradient id="{uid}_sk_bk" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{sk_base}"/><stop offset="100%" stop-color="{sk_shade}"/></linearGradient>',
        f'<linearGradient id="{uid}_lc" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{lc_col}"/><stop offset="100%" stop-color="{CRIMSON_DEEP if lc_col == VERMILION_CLAY else SEPIA_UMBER}"/></linearGradient>',
        f'<linearGradient id="{uid}_gd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{GOLD_LIGHT}"/><stop offset="55%" stop-color="{GOLD_SHIN}"/>'
        f'<stop offset="100%" stop-color="{AMBER_DEEP}"/></linearGradient>',
        f'<linearGradient id="{uid}_arm" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{arm_lt}"/><stop offset="45%" stop-color="{arm_col}"/>'
        f'<stop offset="100%" stop-color="{arm_dk}"/></linearGradient>',
    ]

    parts: List[str] = [
        f'<g data-layer="aerial_fighter" data-canon="{_xml_escape(canon_name)}" '
        f'data-pitch-deg="{pitch_deg:.1f}" data-armour-style="{_xml_escape(arm_style)}">'
    ]
    parts.append("<defs>" + "".join(defs) + "</defs>")

    hx, hy, hs = cam.project_3d(0.0, -10.0, head_z + 10.0)
    halo_rx = 34.0 * hs
    halo_ry = max(14.0, 34.0 * hs * (0.58 + 0.42 * cos_p))
    if not is_asura:
        parts.append(
            _rad_glow(
                hx, hy, halo_rx * 1.45, halo_ry * 1.45,
                [(0.0, GOLD_LIGHT, 0.62), (0.52, GOLD_SHIN, 0.34), (1.0, SAFFRON_WARM, 0.0)],
                prefix=f"{uid}_hl",
            )
        )
        parts.append(
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{halo_rx:.1f}" ry="{halo_ry:.1f}" '
            f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{2.6 * sc_px:.1f}" '
            f'stroke-dasharray="{5.0 * sc_px:.1f} {4.0 * sc_px:.1f}" opacity="0.82"/>'
        )

    active_set = set(active_indices or ())
    left_idxs = [i for i, a in enumerate(arms) if a.sd < 0]
    right_idxs = [i for i, a in enumerate(arms) if a.sd >= 0]
    n_total = max(1, len(arms))
    ext_atk, _vel_atk, smear_atk = _selective_attack_envelope(u)

    def _build_aerial_arm_svg(arm_idx: int) -> Tuple[str, bool, float, Optional[Tuple[float, float]]]:
        a = arms[arm_idx]
        sd = -1 if a.sd < 0 else 1
        side_list = left_idxs if sd < 0 else right_idxs
        s_pos = side_list.index(arm_idx) if arm_idx in side_list else 0
        s_cnt = max(1, len(side_list))
        rt_a = _clamp01(_safe_float(getattr(a, "retract_t", 0.0), 0.0, 0.0, 1.0))
        is_ret = rt_a > 0.04
        st_info = (arm_states or {}).get(arm_idx, {})
        st_name = str(st_info.get("state", "strike" if arm_idx in active_set else "guard"))
        is_act = (arm_idx in active_set) or (st_name == "strike")
        is_parry = (st_name == "parry")
        is_back = bool(getattr(a, "back", False)) or is_ret or (s_pos > 0 and not is_act and not is_parry)

        if s_cnt == 1:
            az_deg = 40.0 if is_act else 72.0
            el_z = 8.0 if is_act else -6.0
        else:
            frac = s_pos / float(s_cnt - 1)
            az_deg = 26.0 + frac * 126.0
            el_z = -14.0 + frac * 38.0

        if is_act and not is_ret:
            if mode == "thrust":
                az_deg = _lerp(52.0, 20.0, ext_atk)
                reach_k = _lerp(0.96, 1.32, ext_atk)
            elif mode in ("slash", "overhead_strike"):
                az_deg = _lerp(118.0, 28.0, ext_atk)
                reach_k = _lerp(1.02, 1.24, ext_atk)
            else:
                az_deg = _lerp(64.0, 34.0, ext_atk)
                reach_k = 1.08
        elif st_name == "windup":
            az_deg = min(158.0, az_deg + 24.0)
            reach_k = 1.02
        elif is_parry:
            az_deg = max(24.0, min(58.0, az_deg - 18.0))
            reach_k = 1.06
        else:
            reach_k = 1.0

        tuck_k = (1.0 - (0.58 if has_pauldrons else 0.66) * _smoothstep(rt_a)) if is_ret else 1.0
        if is_ret:
            az_deg = _lerp(az_deg, 118.0 + (s_pos % 3) * 14.0, _smoothstep(rt_a) * 0.52)

        seg_base = (24.0 if n_total >= 8 else (27.0 if n_total >= 6 else 31.0)) * reach_k * tuck_k
        rad = math.radians(az_deg)
        sx3 = sd * (sw3 - 2.0 + pld_3d_out * (0.72 if is_back else 0.60))
        sy3 = 4.0 - s_pos * 5.2
        sz3 = sh_z - 2.0 + s_pos * 2.4

        elbow_bend = (-18.0 if is_act else (24.0 if is_parry else (18.0 if is_ret else 15.0)))
        ex3 = sx3 + sd * seg_base * math.sin(rad)
        ey3 = sy3 + seg_base * 0.78 * math.cos(rad)
        ez3 = sz3 + el_z * 0.44 * tuck_k

        rad_f = math.radians(_clamp(az_deg + elbow_bend, 12.0, 168.0))
        wx3 = ex3 + sd * (seg_base * 0.94) * math.sin(rad_f)
        wy3 = ey3 + (seg_base * 0.94) * 0.84 * math.cos(rad_f)
        wz3 = ez3 + el_z * 0.46 * tuck_k

        ps_x, ps_y, _ = cam.project_3d(sx3, sy3, sz3)
        pe_x, pe_y, _ = cam.project_3d(ex3, ey3, ez3)
        pw_x, pw_y, ws_d = cam.project_3d(wx3, wy3, wz3)

        depth_w = _clamp(0.84 + 0.16 * (ws_d / max(0.01, cam.scale)), 0.74, 1.12)
        arm_w = (11.5 if is_female else 14.0) * sc_px * (0.86 if n_total >= 6 else 1.0) * depth_w
        arm_op = round(max(0.22, 1.0 - 0.70 * _smoothstep(rt_a)), 3) if is_ret else (0.94 if is_back else 1.0)
        sk_ref = f"url(#{uid}_sk_bk)" if is_back else f"url(#{uid}_sk)"
        frag: List[str] = [f'<g data-arm-idx="{arm_idx}" data-arm-depth="{ey3:.1f}" opacity="{arm_op:.3f}">']

        arm_d = f"M{ps_x:.1f} {ps_y:.1f} Q{pe_x:.1f} {pe_y:.1f} {pw_x:.1f} {pw_y:.1f}"
        frag.append(
            f'<path d="{arm_d}" fill="none" stroke="{INK_CHARCOAL}" stroke-width="{arm_w + 4.6 * sc_px:.1f}" stroke-linecap="round"/>'
            f'<path d="{arm_d}" fill="none" stroke="{sk_ref}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>'
        )
        am_x, am_y = ps_x + (pe_x - ps_x) * 0.52, ps_y + (pe_y - ps_y) * 0.52
        frag.append(
            f'<circle cx="{am_x:.1f}" cy="{am_y:.1f}" r="{arm_w * 0.54:.1f}" fill="none" stroke="{arm_tr if has_armour else GOLD_SHIN}" stroke-width="{2.2 * sc_px:.1f}"/>'
            f'<circle cx="{pw_x:.1f}" cy="{pw_y:.1f}" r="{arm_w * 0.44:.1f}" fill="none" stroke="{arm_tr if has_armour else GOLD_SHIN}" stroke-width="{2.0 * sc_px:.1f}"/>'
        )

        hold_wp = getattr(a, "hold", None)
        diss_wp = getattr(a, "dissolving_weapon", None)
        eff_wp = hold_wp if hold_wp else (diss_wp if is_ret else None)
        if eff_wp and eff_wp in ch.PROPS:
            try:
                raw_prop = ch.PROPS[eff_wp](main_f)
            except Exception:
                raw_prop = ""
            if raw_prop:
                scoped_p = _scope_prop_svg_ids(raw_prop, f"{uid}_p{arm_idx}")
                ang_f = math.atan2(pw_y - pe_y, pw_x - pe_x)
                rot_d = math.degrees(ang_f) + 90.0 + _safe_float(getattr(a, "hold_angle", 0.0), 0.0, -90.0, 90.0) * 0.28
                base_ps = (0.19 if n_total >= 8 else (0.22 if n_total >= 6 else 0.26)) * sc_px * depth_w
                if is_ret and not hold_wp:
                    du_r = _smoothstep((rt_a - 0.04) / 0.88)
                    w_sc_r = _safe_float(getattr(a, "dissolve_weapon_scale", _lerp(0.78, 0.08, du_r ** 0.72)), 0.40, 0.08, 0.90)
                    w_op_r = _safe_float(getattr(a, "dissolve_weapon_opacity", _lerp(0.88, 0.04, du_r ** 0.80)), 0.44, 0.05, 0.95)
                    prop_sx = base_ps * w_sc_r
                    prop_sy = prop_sx * (0.72 + 0.28 * cos_p)
                    ux_f, uy_f = math.cos(ang_f), math.sin(ang_f)
                    dx_w = pw_x + ux_f * (14.0 * sc_px * (1.0 - 0.30 * du_r))
                    dy_w = pw_y + uy_f * (14.0 * sc_px * (1.0 - 0.30 * du_r))
                    frag.append(
                        f'<path d="M{dx_w:.1f} {dy_w:.1f} L{ps_x:.1f} {ps_y:.1f}" fill="none" '
                        f'stroke="{GOLD_RETRACT}" stroke-width="{1.8 * sc_px:.1f}" stroke-dasharray="4 3" opacity="{0.66 * w_op_r:.2f}"/>'
                        + _rad_glow(
                            dx_w, dy_w, 16.0 * sc_px, 14.0 * sc_px,
                            [(0.0, GOLD_LIGHT, 0.74 * w_op_r), (0.55, GOLD_SHIN, 0.40 * w_op_r), (1.0, SAFFRON_WARM, 0.0)],
                            prefix=f"{uid}_dw{arm_idx}",
                        )
                        + f'<g data-fx="aerial_mid_retract_weapon" data-weapon-scale="{w_sc_r:.3f}" opacity="{w_op_r:.3f}" '
                        f'transform="translate({dx_w:.1f} {dy_w:.1f}) rotate({rot_d:.1f}) scale({prop_sx:.3f} {prop_sy:.3f})">'
                        f'{scoped_p}</g>'
                        + _star_burst(dx_w, dy_w, 7.5 * sc_px, GOLD_LIGHT, AMBER_DEEP, rot=du_r * 65.0, opacity=0.88 * w_op_r)
                    )
                else:
                    prop_sx = base_ps * (1.14 if is_act else 1.0)
                    prop_sy = prop_sx * (0.72 + 0.28 * cos_p)
                    frag.append(
                        f'<g data-fx="aerial_weapon" transform="translate({pw_x:.1f} {pw_y:.1f}) '
                        f'rotate({rot_d:.1f}) scale({prop_sx:.3f} {prop_sy:.3f})">{scoped_p}</g>'
                    )

        frag.append(
            f'<circle cx="{pw_x:.1f}" cy="{pw_y:.1f}" r="{arm_w * 0.56:.1f}" '
            f'fill="{sk_ref}" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc_px:.1f}"/>'
        )

        if include_fx and not is_ret:
            if is_parry:
                ward_r = 22.0 * sc_px
                frag.append(
                    f'<ellipse cx="{pw_x:.1f}" cy="{pw_y:.1f}" rx="{ward_r:.1f}" ry="{ward_r * (0.68 + 0.32 * cos_p):.1f}" '
                    f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{2.8 * sc_px:.1f}" '
                    f'stroke-dasharray="{6.0 * sc_px:.1f} {4.0 * sc_px:.1f}" opacity="0.82"/>'
                    + _star_burst(pw_x, pw_y, 8.0 * sc_px, CREAM_CORE, GOLD_SHIN, rot=u * 40.0, opacity=0.85)
                )
            elif is_act and smear_atk > 0.12:
                ang_f = math.atan2(pw_y - pe_y, pw_x - pe_x)
                tip_x = pw_x + math.cos(ang_f) * (54.0 * sc_px)
                tip_y = pw_y + math.sin(ang_f) * (54.0 * sc_px)
                tail_x = pw_x - math.cos(ang_f) * (24.0 * sc_px)
                tail_y = pw_y - math.sin(ang_f) * (24.0 * sc_px)
                if mode in ("slash", "overhead_strike"):
                    a0 = ang_f - sd * 0.95
                    a1 = ang_f + sd * 0.25
                    arc_d = _tapered_crescent_path(ps_x, ps_y, math.hypot(tip_x - ps_x, tip_y - ps_y) * 0.92, 10.0 * sc_px, a0, a1, steps=10)
                    frag.append(
                        f'<path d="{arc_d}" fill="{BURNT_ORANGE}" stroke="{VERMILION_CLAY}" '
                        f'stroke-width="{1.6 * sc_px:.1f}" opacity="{0.76 * smear_atk:.2f}"/>'
                    )
                else:
                    wedge_d = _tapered_wedge_path(tail_x, tail_y, tip_x, tip_y, 9.0 * sc_px, 1.4 * sc_px)
                    frag.append(
                        f'<path d="{wedge_d}" fill="{GOLD_SHIN}" stroke="{BURNT_ORANGE}" '
                        f'stroke-width="{1.6 * sc_px:.1f}" opacity="{0.80 * smear_atk:.2f}"/>'
                    )
                frag.append(
                    _star_burst(tip_x, tip_y, 13.0 * sc_px, CREAM_CORE, VERMILION_CLAY, rot=u * 55.0, opacity=0.90 * smear_atk)
                )

        frag.append("</g>")
        return ("".join(frag), is_back, ey3, (ps_x, ps_y))

    back_arm_items: List[Tuple[float, str]] = []
    front_arm_items: List[Tuple[float, str]] = []
    for i in range(len(arms)):
        a_svg, is_b, depth_y, _ = _build_aerial_arm_svg(i)
        if is_b:
            back_arm_items.append((depth_y, a_svg))
        else:
            front_arm_items.append((depth_y, a_svg))
    back_arm_items.sort(key=lambda it: it[0])
    front_arm_items.sort(key=lambda it: it[0])

    rim_x3 = sw3 - 2.0 + pld_3d_out
    sh_l = cam.project(-rim_x3, 0.0, sh_z + (2.0 if has_pauldrons else 0.0))
    sh_r = cam.project(rim_x3, 0.0, sh_z + (2.0 if has_pauldrons else 0.0))

    parts.extend(s for _, s in back_arm_items)

    fl_x, fl_y = cam.project(-11.0, 8.0, foot_z + 2.0)
    fr_x, fr_y = cam.project(11.0, 8.0, foot_z + 2.0)
    parts.append(
        f'<ellipse cx="{fl_x:.1f}" cy="{fl_y:.1f}" rx="{7.5 * sc_px:.1f}" ry="{5.0 * sc_px:.1f}" fill="{sk_shade}" stroke="{INK_CHARCOAL}" stroke-width="{2.0 * sc_px:.1f}"/>'
        f'<ellipse cx="{fr_x:.1f}" cy="{fr_y:.1f}" rx="{7.5 * sc_px:.1f}" ry="{5.0 * sc_px:.1f}" fill="{sk_shade}" stroke="{INK_CHARCOAL}" stroke-width="{2.0 * sc_px:.1f}"/>'
    )
    wl_x, wl_y = cam.project(-ww3, 2.0, waist_z)
    wr_x, wr_y = cam.project(ww3, 2.0, waist_z)
    bl_x, bl_y = cam.project(-hem3, 12.0, foot_z + 10.0)
    br_x, br_y = cam.project(hem3, 12.0, foot_z + 10.0)
    bc_x, bc_y = cam.project(0.0, 18.0, foot_z + 6.0)
    parts.append(
        f'<path d="M{wl_x:.1f} {wl_y:.1f} L{bl_x:.1f} {bl_y:.1f} Q{bc_x:.1f} {bc_y + 8.0 * sc_px:.1f} {br_x:.1f} {br_y:.1f} L{wr_x:.1f} {wr_y:.1f} Z" '
        f'fill="url(#{uid}_lc)" stroke="{INK_CHARCOAL}" stroke-width="{2.8 * sc_px:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{bl_x:.1f} {bl_y:.1f} Q{bc_x:.1f} {bc_y + 8.0 * sc_px:.1f} {br_x:.1f} {br_y:.1f}" '
        f'fill="none" stroke="{trim_col}" stroke-width="{4.0 * sc_px:.1f}" stroke-linecap="round"/>'
    )

    sl_x, sl_y = cam.project(-sw3, 0.0, sh_z)
    sr_x, sr_y = cam.project(sw3, 0.0, sh_z)
    ch_x, ch_y = cam.project(0.0, 10.0, chest_z)
    torso_fill = f"url(#{uid}_arm)" if has_armour else (f"url(#{uid}_sk)" if (is_shiva and not is_female) else uc_col)
    parts.append(
        f'<path d="M{sl_x:.1f} {sl_y:.1f} Q{ch_x:.1f} {sl_y - 6.0 * sc_px:.1f} {sr_x:.1f} {sr_y:.1f} '
        f'L{wr_x:.1f} {wr_y:.1f} L{wl_x:.1f} {wl_y:.1f} Z" '
        f'fill="{torso_fill}" stroke="{INK_CHARCOAL}" stroke-width="{2.8 * sc_px:.1f}" stroke-linejoin="round"/>'
    )
    if has_armour:
        ml_x, ml_y = cam.project(-sw3 * 0.78, 5.0, (sh_z + waist_z) * 0.52)
        mr_x, mr_y = cam.project(sw3 * 0.78, 5.0, (sh_z + waist_z) * 0.52)
        parts.append(
            f'<g data-layer="aerial_kavacha_cuirass" data-armour-style="{_xml_escape(arm_style)}">'
            f'<path d="M{sl_x + 6.0 * sc_px:.1f} {sl_y + 1.0 * sc_px:.1f} Q{ch_x:.1f} {ch_y - 3.0 * sc_px:.1f} {sr_x - 6.0 * sc_px:.1f} {sr_y + 1.0 * sc_px:.1f}" '
            f'fill="none" stroke="{arm_tr}" stroke-width="{3.6 * sc_px:.1f}" stroke-linecap="round"/>'
            f'<path d="M{ml_x:.1f} {ml_y:.1f} Q{ch_x:.1f} {ml_y + 4.0 * sc_px:.1f} {mr_x:.1f} {mr_y:.1f}" '
            f'fill="none" stroke="{arm_dk}" stroke-width="{2.2 * sc_px:.1f}" stroke-linecap="round"/>'
            f'<ellipse cx="{ch_x:.1f}" cy="{ch_y + 2.0 * sc_px:.1f}" rx="{6.2 * sc_px:.1f}" ry="{max(3.6, 6.2 * sc_px * (0.55 + 0.45 * cos_p)):.1f}" '
            f'fill="{arm_tr}" stroke="{INK_CHARCOAL}" stroke-width="{1.8 * sc_px:.1f}"/>'
            f'<circle cx="{ch_x:.1f}" cy="{ch_y + 2.0 * sc_px:.1f}" r="{2.6 * sc_px:.1f}" fill="{arm_acc}" stroke="{INK_CHARCOAL}" stroke-width="{1.0 * sc_px:.1f}"/>'
            f'</g>'
        )
    parts.append(
        f'<path d="M{wl_x:.1f} {wl_y:.1f} Q{ch_x:.1f} {wl_y + 5.0 * sc_px:.1f} {wr_x:.1f} {wr_y:.1f}" '
        f'fill="none" stroke="url(#{uid}_gd)" stroke-width="{4.5 * sc_px:.1f}" stroke-linecap="round"/>'
    )
    if is_female:
        parts.append(
            f'<path d="M{sl_x:.1f} {sl_y:.1f} Q{ch_x:.1f} {ch_y:.1f} {wr_x:.1f} {wr_y:.1f}" '
            f'fill="none" stroke="{lc_col}" stroke-width="{6.0 * sc_px:.1f}" stroke-linecap="round" opacity="0.90"/>'
            f'<path d="M{sl_x:.1f} {sl_y:.1f} Q{ch_x:.1f} {ch_y:.1f} {wr_x:.1f} {wr_y:.1f}" '
            f'fill="none" stroke="{trim_col}" stroke-width="{1.7 * sc_px:.1f}" stroke-dasharray="4 4"/>'
        )

    parts.extend(s for _, s in front_arm_items)

    if has_pauldrons:
        pld_frags: List[str] = [f'<g data-layer="aerial_pauldrons" data-pauldron-style="{_xml_escape(arm_style)}">']
        for side_s, (px_s, py_s) in ((-1.0, (sl_x, sl_y)), (1.0, (sr_x, sr_y))):
            p_rx = 11.5 * sc_px
            p_ry = max(6.0, 9.5 * sc_px * (0.62 + 0.38 * cos_p))
            pcx = px_s + side_s * (4.5 * sc_px)
            pcy = py_s - 1.5 * sc_px
            if arm_style in ("asura_spiked", "asura"):
                sp_tx = pcx + side_s * (16.0 * sc_px)
                sp_ty = pcy - (11.0 * sc_px * (0.65 + 0.35 * cos_p))
                pld_frags.append(
                    f'<polygon points="{pcx - side_s * 3.0 * sc_px:.1f},{pcy - 3.0 * sc_px:.1f} '
                    f'{sp_tx:.1f},{sp_ty:.1f} {pcx + side_s * 5.0 * sc_px:.1f},{pcy + 4.0 * sc_px:.1f}" '
                    f'fill="{arm_dk}" stroke="{INK_CHARCOAL}" stroke-width="{1.8 * sc_px:.1f}" stroke-linejoin="round"/>'
                )
            elif arm_style == "devi_shakti":
                pld_frags.append(
                    f'<path d="M{pcx - side_s * 4.0 * sc_px:.1f} {pcy - 3.0 * sc_px:.1f} '
                    f'Q{pcx + side_s * 12.0 * sc_px:.1f} {pcy - 12.0 * sc_px:.1f} {pcx + side_s * 15.0 * sc_px:.1f} {pcy + 1.0 * sc_px:.1f} '
                    f'Q{pcx + side_s * 4.0 * sc_px:.1f} {pcy + 5.0 * sc_px:.1f} {pcx - side_s * 4.0 * sc_px:.1f} {pcy - 3.0 * sc_px:.1f} Z" '
                    f'fill="{arm_tr}" stroke="{INK_CHARCOAL}" stroke-width="{1.6 * sc_px:.1f}" stroke-linejoin="round"/>'
                )
            elif arm_style == "surya_divya":
                for r_d in (-38.0, 0.0, 32.0):
                    ra = math.radians(r_d if side_s > 0 else (180.0 - r_d))
                    pld_frags.append(
                        f'<line x1="{pcx + math.cos(ra) * 6.0 * sc_px:.1f}" y1="{pcy + math.sin(ra) * 5.0 * sc_px:.1f}" '
                        f'x2="{pcx + math.cos(ra) * 15.0 * sc_px:.1f}" y2="{pcy + math.sin(ra) * 11.0 * sc_px:.1f}" '
                        f'stroke="{GOLD_LIGHT}" stroke-width="{2.2 * sc_px:.1f}" stroke-linecap="round"/>'
                    )
            pld_frags.append(
                f'<ellipse cx="{pcx:.1f}" cy="{pcy + 2.5 * sc_px:.1f}" rx="{p_rx * 1.06:.1f}" ry="{p_ry * 0.92:.1f}" '
                f'fill="{arm_dk}" stroke="{INK_CHARCOAL}" stroke-width="{2.0 * sc_px:.1f}"/>'
                f'<ellipse cx="{pcx:.1f}" cy="{pcy:.1f}" rx="{p_rx:.1f}" ry="{p_ry:.1f}" '
                f'fill="url(#{uid}_arm)" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc_px:.1f}"/>'
                f'<path d="M{pcx - p_rx * 0.70:.1f} {pcy - 1.0 * sc_px:.1f} Q{pcx:.1f} {pcy - p_ry * 0.68:.1f} {pcx + p_rx * 0.70:.1f} {pcy - 1.0 * sc_px:.1f}" '
                f'fill="none" stroke="{arm_lt}" stroke-width="{1.6 * sc_px:.1f}" stroke-linecap="round"/>'
                f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="{2.2 * sc_px:.1f}" fill="{arm_acc}" stroke="{INK_CHARCOAL}" stroke-width="{0.9 * sc_px:.1f}"/>'
            )
        pld_frags.append("</g>")
        parts.append("".join(pld_frags))

    ret_cnt = sum(1 for a in arms if _safe_float(getattr(a, "retract_t", 0.0), 0.0, 0.0, 1.0) > 0.04)
    eff_rt = retract_t if 0.04 < retract_t < 0.96 else (
        max((_safe_float(getattr(a, "retract_t", 0.0), 0.0, 0.0, 1.0) for a in arms), default=0.0)
    )
    if include_shimmer and 0.04 < eff_rt < 0.96 and max(1, ret_cnt) > 0:
        parts.append(
            _aerial_shoulder_shimmer_svg(
                [sh_l, sh_r],
                retract_t=eff_rt,
                retracted_count=max(2, ret_cnt),
                scale_px=sc_px,
                uid=uid,
                mode=shimmer_mode,
                phase=u,
                armour_safe=has_pauldrons,
                pauldron_style=arm_style,
            )
        )

    hd_x, hd_y, hd_s = cam.project_3d(0.0, 2.0, head_z)
    hrx = 18.0 * hd_s
    hry = max(12.0, 19.0 * hd_s * (0.74 + 0.26 * cos_p))
    parts.append(
        f'<ellipse cx="{hd_x:.1f}" cy="{hd_y - 2.0 * sc_px:.1f}" rx="{hrx * 1.14:.1f}" ry="{hry * 1.08:.1f}" '
        f'fill="{hc_col}" stroke="{INK_CHARCOAL}" stroke-width="{2.6 * sc_px:.1f}"/>'
    )
    face_y = hd_y + (3.2 + 2.4 * t_steep) * sc_px
    parts.append(
        f'<ellipse cx="{hd_x:.1f}" cy="{face_y:.1f}" rx="{hrx * 0.92:.1f}" ry="{hry * 0.84:.1f}" '
        f'fill="url(#{uid}_sk)" stroke="{INK_CHARCOAL}" stroke-width="{2.4 * sc_px:.1f}"/>'
    )
    eye_y = face_y + (2.5 - 1.2 * t_steep) * sc_px
    eye_sep = hrx * 0.36
    eye_r = max(1.6, 2.4 * sc_px * (1.0 - 0.25 * t_steep))
    parts.append(
        f'<ellipse cx="{hd_x - eye_sep:.1f}" cy="{eye_y:.1f}" rx="{eye_r * 1.25:.1f}" ry="{eye_r:.1f}" fill="{INK_CHARCOAL}"/>'
        f'<ellipse cx="{hd_x + eye_sep:.1f}" cy="{eye_y:.1f}" rx="{eye_r * 1.25:.1f}" ry="{eye_r:.1f}" fill="{INK_CHARCOAL}"/>'
        f'<line x1="{hd_x - eye_sep - 3.5 * sc_px:.1f}" y1="{eye_y - 3.8 * sc_px:.1f}" '
        f'x2="{hd_x - eye_sep + 3.0 * sc_px:.1f}" y2="{eye_y - 2.4 * sc_px:.1f}" '
        f'stroke="{INK_CHARCOAL}" stroke-width="{1.8 * sc_px:.1f}" stroke-linecap="round"/>'
        f'<line x1="{hd_x + eye_sep - 3.0 * sc_px:.1f}" y1="{eye_y - 2.4 * sc_px:.1f}" '
        f'x2="{hd_x + eye_sep + 3.5 * sc_px:.1f}" y2="{eye_y - 3.8 * sc_px:.1f}" '
        f'stroke="{INK_CHARCOAL}" stroke-width="{1.8 * sc_px:.1f}" stroke-linecap="round"/>'
        f'<circle cx="{hd_x:.1f}" cy="{eye_y - 4.0 * sc_px:.1f}" r="{2.0 * sc_px:.1f}" fill="{VERMILION_CLAY}"/>'
    )
    cr_x, cr_y, cr_s = cam.project_3d(0.0, -3.0, head_z + 18.0)
    if is_shiva:
        parts.append(
            f'<ellipse cx="{cr_x:.1f}" cy="{cr_y:.1f}" rx="{13.0 * cr_s:.1f}" ry="{11.0 * cr_s:.1f}" '
            f'fill="{hc_col}" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc_px:.1f}"/>'
            f'<path d="M{cr_x + 4.0 * sc_px:.1f} {cr_y - 4.0 * sc_px:.1f} '
            f'A{6.0 * sc_px:.1f} {6.0 * sc_px:.1f} 0 1 0 {cr_x + 9.0 * sc_px:.1f} {cr_y + 2.0 * sc_px:.1f}" '
            f'fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{2.4 * sc_px:.1f}" stroke-linecap="round"/>'
        )
    else:
        cr_mid_x, cr_mid_y = cam.project(0.0, -4.0, head_z + 27.0)
        cr_top_x, cr_top_y = cam.project(0.0, -5.0, head_z + 38.0)
        parts.append(
            f'<circle cx="{hd_x - hrx * 0.96:.1f}" cy="{face_y + 2.0 * sc_px:.1f}" r="{3.0 * sc_px:.1f}" fill="url(#{uid}_gd)" stroke="{INK_CHARCOAL}" stroke-width="{1.2 * sc_px:.1f}"/>'
            f'<circle cx="{hd_x + hrx * 0.96:.1f}" cy="{face_y + 2.0 * sc_px:.1f}" r="{3.0 * sc_px:.1f}" fill="url(#{uid}_gd)" stroke="{INK_CHARCOAL}" stroke-width="{1.2 * sc_px:.1f}"/>'
            f'<ellipse cx="{cr_x:.1f}" cy="{cr_y + 4.0 * sc_px:.1f}" rx="{16.8 * cr_s:.1f}" ry="{11.2 * cr_s * max(0.50, sin_p):.1f}" '
            f'fill="url(#{uid}_gd)" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc_px:.1f}"/>'
            f'<polygon points="{cr_x - 13.5 * cr_s:.1f},{cr_y + 3.0 * sc_px:.1f} {cr_top_x:.1f},{cr_top_y:.1f} {cr_x + 13.5 * cr_s:.1f},{cr_y + 3.0 * sc_px:.1f}" '
            f'fill="url(#{uid}_gd)" stroke="{INK_CHARCOAL}" stroke-width="{2.2 * sc_px:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{cr_mid_x - 7.5 * cr_s:.1f}" y1="{cr_mid_y:.1f}" x2="{cr_mid_x + 7.5 * cr_s:.1f}" y2="{cr_mid_y:.1f}" '
            f'stroke="{AMBER_DEEP}" stroke-width="{1.8 * sc_px:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{cr_top_x:.1f}" cy="{cr_top_y:.1f}" r="{3.6 * sc_px:.1f}" fill="{GOLD_LIGHT}" stroke="{AMBER_DEEP}" stroke-width="{1.4 * sc_px:.1f}"/>'
            f'<circle cx="{cr_x:.1f}" cy="{cr_y + 3.0 * sc_px:.1f}" r="{2.8 * sc_px:.1f}" fill="{VERMILION_CLAY}" stroke="{INK_CHARCOAL}" stroke-width="{1.0 * sc_px:.1f}"/>'
        )
        if is_ravana:
            for dx_r in (-22.0, 22.0):
                rx_h, ry_h = cam.project(dx_r, -6.0, head_z + 4.0)
                parts.append(
                    f'<circle cx="{rx_h:.1f}" cy="{ry_h:.1f}" r="{8.5 * sc_px:.1f}" fill="url(#{uid}_gd)" stroke="{INK_CHARCOAL}" stroke-width="{1.8 * sc_px:.1f}"/>'
                )

    parts.append("</g>")
    return (shadow_svg, "".join(parts))

def _render_aerial_fighter_svg(
    canon_name: str,
    builder: Callable[..., Any],
    pose_dict: Dict[str, Any],
    aerial_view: str,
    pitch_deg: float,
    facing: int,
    width: int,
    height: int,
    bg: str,
    uid: Optional[str],
    title_badge: str = "",
    phase: float = 0.5,
    mode: str = "thrust",
    active_indices: Optional[Sequence[int]] = None,
    arm_states: Optional[Dict[int, Dict[str, Any]]] = None,
    include_fx: bool = True,
    include_shimmer: bool = True,
    retract_t: float = 0.0,
    shimmer_mode: str = "retract",
    defender_canon: Optional[Union[str, Callable[..., Any]]] = None,
    armour: Any = None,
    chest_armour: Any = None,
) -> str:
    """Standalone native 40/60 deg aerial SVG frame powered by `birdseye_projection_core`."""
    w = max(240, _safe_int(width, 1280, 240, 4096))
    h = max(240, _safe_int(height, 720, 240, 4096))
    fd = _norm_facing(facing)
    pitch = bpc.pitch_for_view(view=aerial_view, camera_pitch_deg=pitch_deg, default=40.0)
    t_steep = bpc.steepness_t(pitch)
    base_uid = _clean_uid(uid, prefix=f"sac_be_{canon_name[:3]}")

    raw_ref_kw: Dict[str, Any] = {"uid": f"{base_uid}_ref", "view": "front", "facing": fd}
    if armour is not None:
        raw_ref_kw["armour"] = armour
    if chest_armour is not None:
        raw_ref_kw["chest_armour"] = chest_armour
    fig_kw = _filter_builder_kwargs(builder, raw_ref_kw)
    fig_ref = builder(**fig_kw)
    main_f = getattr(fig_ref, "main", fig_ref)
    arm_prof = _detect_armour_pauldron_profile(
        main_f, canon_name=canon_name, armour=armour, chest_armour=chest_armour
    )
    arms = list(pose_dict.get("arms") or getattr(main_f, "arms", []) or [])

    # Border-safe scale: ensures full radial multi-arm weapon fan fits comfortably inside (w, h)
    has_def = defender_canon is not None
    n_arms = len(arms)
    wide_div = 330.0 if has_def else (290.0 if n_arms >= 8 else 255.0)
    unit_scale = min(w / wide_div, h / (285.0 - 25.0 * t_steep))
    unit_scale = _clamp(unit_scale, 0.45, 5.5)

    ground_cy = h * (0.74 if t_steep < 0.5 else 0.66)
    cx_main = w * (0.37 if (has_def and fd > 0) else (0.63 if has_def else 0.50))

    cam_main = bpc.PitchCamera(
        pitch_deg=pitch,
        width=w,
        height=h,
        facing=fd,
        cx=cx_main,
        cy=ground_cy,
        scale=unit_scale,
    )

    bg_svg = _backdrop_aerial_parchment(w, h, bg, cam_main, w * 0.50, ground_cy, base_uid)
    sh_main, char_main = _render_aerial_char_core(
        canon_name=canon_name,
        main_f=main_f,
        arms=arms,
        cam=cam_main,
        pitch_deg=pitch,
        uid=f"{base_uid}_m",
        phase=phase,
        mode=mode,
        active_indices=active_indices,
        arm_states=arm_states,
        include_fx=include_fx,
        include_shimmer=include_shimmer,
        retract_t=retract_t,
        shimmer_mode=shimmer_mode,
        altitude_px=14.0 if mode in ("thrust", "slash", "overhead_strike") else 6.0,
        armour_profile=arm_prof,
    )

    shadows = [sh_main]
    fighters = [char_main]

    if has_def and defender_canon is not None:
        def_name, def_builder, def_raw, _ = _probe_canon_rig(defender_canon, view="front", facing=-fd)
        def_fig = def_builder(**_filter_builder_kwargs(def_builder, {"uid": f"{base_uid}_dref", "view": "front", "facing": -fd}))
        def_main = getattr(def_fig, "main", def_fig)
        cx_def = w * (0.65 if fd > 0 else 0.35)
        cam_def = bpc.PitchCamera(
            pitch_deg=pitch,
            width=w,
            height=h,
            facing=-fd,
            cx=cx_def,
            cy=ground_cy - h * 0.04,
            scale=unit_scale * 0.94,
        )
        sh_d, char_d = _render_aerial_char_core(
            canon_name=def_name,
            main_f=def_main,
            arms=def_raw,
            cam=cam_def,
            pitch_deg=pitch,
            uid=f"{base_uid}_d",
            phase=phase,
            mode="parry",
            include_fx=False,
            include_shimmer=False,
            retract_t=0.0,
            altitude_px=4.0,
        )
        shadows.insert(0, sh_d)
        fighters.insert(0, char_d)

    badge_svg = ""
    if title_badge and w >= 700:
        badge_w = min(w - 48, max(280, len(title_badge) * 10 + 48))
        badge_svg = (
            f'<g data-layer="badge">'
            f'<rect x="24" y="18" width="{badge_w}" height="34" rx="17" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.2" opacity="0.92"/>'
            f'<text x="44" y="40" font-family="Georgia, serif" font-size="14" font-weight="bold" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(title_badge)}</text>'
            f"</g>"
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" data-view="{_xml_escape(aerial_view)}" data-pitch-deg="{pitch:.1f}">'
        + bg_svg
        + "".join(shadows)
        + "".join(fighters)
        + badge_svg
        + "</svg>"
    )


def _render_grasp_duel_svg(
    att_name: str,
    att_builder: Callable[..., Any],
    att_pose: Dict[str, Any],
    def_name: str,
    def_builder: Callable[..., Any],
    def_pose: Dict[str, Any],
    phase: float,
    view: str,
    facing: int,
    width: int,
    height: int,
    bg: str,
    include_fx: bool,
    uid: Optional[str],
) -> Tuple[str, str]:
    width = max(240, int(width))
    height = max(240, int(height))
    base_uid = _clean_uid(uid, prefix="sac_grp")
    v = _norm_view(view)
    fd = _norm_facing(facing)

    att_kw = {
        "uid": f"{base_uid}_a",
        "em": att_pose.get("expression", "angry"),
        "view": v,
        "facing": fd,
        "arms": att_pose["arms"],
        "legs": att_pose.get("legs"),
        "tilt": att_pose.get("tilt", 0.0),
        "head_tilt": att_pose.get("head_tilt", 0.0),
        "mouth": att_pose.get("mouth", "grit"),
        "hide_hand_weapon": "all",
    }
    def_kw = {
        "uid": f"{base_uid}_d",
        "em": def_pose.get("expression", "stern"),
        "view": v,
        "facing": -fd,
        "arms": def_pose["arms"],
        "legs": def_pose.get("legs"),
        "tilt": def_pose.get("tilt", 0.0),
        "head_tilt": def_pose.get("head_tilt", 0.0),
        "mouth": def_pose.get("mouth", "grit"),
        "hide_hand_weapon": "all",
    }
    if "replace_arms" in inspect.signature(att_builder).parameters:

        att_kw["replace_arms"] = True
    fig_a = att_builder(**_filter_builder_kwargs(att_builder, att_kw))
    fig_d = def_builder(**_filter_builder_kwargs(def_builder, def_kw))
    for _f, _p in ((fig_a, att_pose), (fig_d, def_pose)):
        _mf = getattr(_f, "main", _f)
        if hasattr(_mf, "arms"):
            _mf.arms = [_clone_arm(a) for a in _p["arms"]]

    u_g = _clamp01(phase)
    hold_u = _clamp01((u_g - 0.28) / 0.72)
    lift = _smoothstep(min(1.0, hold_u * 2.2))
    ps = min(width / 1760.0, height / 1680.0)
    shake_x = math.sin(u_g * 10.0 * math.pi) * 3.2 * lift * ps
    shake_y = math.cos(u_g * 8.0 * math.pi) * 2.4 * lift * ps
    lift_dy = -22.0 * lift * ps + shake_y

    mid_x = width * 0.50
    py = height * 0.38
    if v == "side":
        sep = 410.0 * ps
        ax = mid_x - fd * sep * 0.50
        dx = mid_x + fd * sep * 0.50
        fig_a.place(ax, py, ps)
        fig_d.place(dx + shake_x, py + lift_dy, ps)
    elif v == "3/4":
        # 2.5D diagonal depth staging in 3/4 view with subtle lift-and-shake
        sep = 355.0 * ps
        ax = mid_x - fd * sep * 0.50
        dx = mid_x + fd * sep * 0.50
        fig_a.place(ax, py + 8.0 * ps, ps * 1.03)
        fig_d.place(dx + shake_x, py - 8.0 * ps + lift_dy, ps * 0.97)
    else:
        # Front view: tight centered confrontation with subtle lift-and-shake
        sep = 295.0 * ps
        ax = mid_x - fd * sep * 0.50
        dx = mid_x + fd * sep * 0.50
        fig_a.place(ax, py - 4.0 * ps, ps * 0.99)
        fig_d.place(dx + shake_x, py + 6.0 * ps + lift_dy, ps * 1.02)

    ground_y = min(height - 28.0, py + (1865.0 - DESIGN_HEAD_Y) * ps)
    def_sh_sc = 1.0 - 0.16 * lift
    bg_parts = [
        _backdrop_parchment(width, height, bg, ground_y),
        f'<ellipse cx="{ax:.1f}" cy="{ground_y:.1f}" rx="{170.0 * ps:.1f}" ry="{24.0 * ps:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.16" stroke="none"/>',
        f'<ellipse cx="{dx + shake_x * 0.5:.1f}" cy="{ground_y:.1f}" rx="{170.0 * ps * def_sh_sc:.1f}" ry="{24.0 * ps * def_sh_sc:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="{0.16 - 0.04 * lift:.2f}" stroke="none"/>',
    ]

    neck_cx = dx + shake_x - fd * 28.0 * ps
    neck_cy = py + lift_dy + (910.0 - DESIGN_HEAD_Y) * ps
    fx_svg = _grasp_tension_fx_svg(neck_cx, neck_cy, phase=phase, scale=ps * 1.15, view=v, facing=fd, lift=lift) if include_fx else ""

    badge = f"{att_name.upper()} VS {def_name.upper()} · BARE-HAND GRASP [{v.upper()}]"
    fg_parts = [fx_svg] if fx_svg else []
    if width >= 700:
        fg_parts.append(
        f'<g data-layer="badge">'
        f'<rect x="24" y="18" width="{min(width - 48, max(280, len(badge) * 11 + 44))}" height="34" rx="17" '
        f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.2" opacity="0.92"/>'
        f'<text x="44" y="40" font-family="Georgia, serif" font-size="14" font-weight="bold" '
        f'fill="{INK_CHARCOAL}">{_xml_escape(badge)}</text>'
        f"</g>"
    )

    svg_str = scene([fig_d, fig_a], bg="".join(bg_parts), w=width, h=height, fg="".join(fg_parts))
    return svg_str, fx_svg


# ---------------------------------------------------------------------------
# 2D. Dynamic Multi-Arm Retraction System (Kit v37.0.0)
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "feature": "Dynamic Multi-Arm Retraction System (Kit v37.0.0)",
    "summary": (
        "Smoothly retracts non-active extra arms on 4-, 6-, 8-, and 10-arm deities "
        "into warm-gold divine shoulder shimmer so the combat silhouette stays clean "
        "and readable during focused 1- or 2-hand weapon duels."
    ),
    "when_to_use": [
        "Narration focuses on a single divine weapon duel (e.g., Durga fighting with her celestial Trishula against Mahishasura) so 8 arms do not clutter the silhouette.",
        "Medium shots, close-ups, and rapid combat cuts where instant readability of the active weapon arc, two-hand grip, and expression is paramount.",
        "Two-handed weapon focus (Trishula lunge/thrust, divine bow draw, heavy gada strike) requiring a crisp 2-arm warrior silhouette.",
        "Animated beat transitions (retract_t: 0.0 -> 1.0 over 0.35s-0.60s) shifting from full multi-arm guard into a focused duel with warm-gold shoulder dissolve shimmer.",
    ],
    "when_to_avoid": [
        "Vishwaroopa or full divine manifestation reveals where displaying all 4, 8, or 10 sacred arms simultaneously is the core narrative beat.",
        "Iconic darshan portraits, devotional wide shots, or title cards where viewers expect every canonical attribute (Shankha, Chakra, Gada, Padma, Trishula, Khadga, etc.) to remain visible.",
        "Simultaneous multi-weapon combo barrages (multi_arm_combat.apply_all_weapon_combat) where multiple weapons strike together in choreography.",
    ],
    "transition_guidelines": {
        "full_arms": "retract_t == 0.0 keeps all canonical arms fully visible at original scale.",
        "dissolve_window": (
            "0.15 < retract_t < 0.85 smoothly scales down held weapons (0.76 -> 0.12) and "
            "dissolves them into warm-gold divine shimmer motes (#f6d47a, #e8a838, #faf2dc, #fff4ca) "
            "with staggered back-layer tuck kinematics so zero full-scale weapons bunch around "
            "the shoulders or neck across front, 3/4, and side views."
        ),
        "focused_combat": (
            "retract_t >= 0.95 cleanly hides/removes all unused extra arms so the deity "
            "fights cleanly with only the 1-2 active focused weapon arms."
        ),
        "recommended_duration_sec": (0.35, 0.60),
    },
    "recommended_canons": ("durga", "chandika", "shiva", "vishnu", "kali", "ravana", "brahma", "rama"),
    "dynamic_manifestation": {
        "api": "manifest_extra_arms(fig, target_arm_count=8, manifest_t=1.0, weapons=None, shimmer=True)",
        "summary": (
            "Smoothly spawns extra celestial arms (2 <-> 4 <-> 6 <-> 8 <-> 10+) or retracts surplus arms "
            "on ANY deity or 2-arm hero with staggered shoulder-socket emergence, smooth mid-transition "
            "weapon scaling & golden shimmer dissolve (0.15 < retract_t < 0.85), zero shoulder/neck tangle, "
            "and full front / 3/4 / side view parity."
        ),
        "states": ("0.0..0.02 base arms only", "0.02..0.98 cascading shoulder-socket wave emergence + scaled weapon shimmer", "0.98..1.0 full target_arm_count"),
        "refinements_v61": (
            "Cascading outer-to-inner retraction and inner-to-outer manifestation wave curves across "
            "2 <-> 4 <-> 6 <-> 8 <-> 10 arms with widened radial tuck lanes, scaled dissolving weapon props "
            "preserved through per_arm_control_frame, crisp warm-gold/amber-rimmed shimmer motes, "
            "and zero shoulder-socket weapon tangling across front, 3/4, and side views."
        ),
        "refinements_v68": (
            "12 Hz on-twos warm-gold shoulder shimmer boil (ON_TWOS_HZ=12.0), strict face-and-mukuta-crown "
            "clearance corridors across front/3/4/side views, smooth weapon-scale and alpha fade lockstep "
            "across retract_t 0.0..1.0, crisp non-overlapping tier separation across 2 <-> 4 <-> 6 <-> 8 <-> 10+ "
            "arms, hardened XML-safe and gamut-clamped _sanitize_bg(), and full NaN/Inf safety."
        ),
    },
    "per_arm_control": {
        "api": "apply_per_arm_directives(arms_or_fig, directives, phase=0.5, view='front', facing=1) / per_arm_control_frame(...)",
        "states": ("strike", "parry", "guard", "windup", "idle", "retracted", "manifesting"),
        "directive_keys": (
            "state", "prev_state", "transition_t", "angle_deg", "shoulder_deg", "elbow_deg",
            "phase_offset", "speed_mult", "weapon", "retract_t", "manifest_t",
        ),
        "refinements_v53": (
            "Crisp staggered per-side silhouette separation, deterministic anti-overlap angular repulsion "
            "for non-overlapping weapon arcs, optional prev_state/transition_t smooth cubic state blending, "
            "scaled mid-retraction/mid-manifestation weapon dissolve motes, multi-arm FX restraint, "
            "and full NaN/Inf safety across front, 3/4, and side views."
        ),
        "refinements_v61": (
            "World-space face & crown exclusion zone clearance, 2D weapon-tip repulsion + angular lane separation "
            "across mixed guard/parry/strike/windup/retracted directives, readable rear-outer side-view windups "
            "and forward-high parries, preservation of mid-manifestation/mid-retraction dissolving weapon metadata, "
            "100% NaN/Inf safety, and zero border clipping across front, 3/4, and side views."
        ),
        "refinements_v68": (
            "12 Hz on-twos warm-gold shoulder shimmer boil (ON_TWOS_HZ=12.0), expanded face & mukuta-crown "
            "exclusion corridors (elbow, wrist, midpoint, and tip) across front/3/4/side views, strengthened "
            "wrist-and-tip 2D silhouette de-overlap for 2..10+ arm fans, smooth weapon-scale/alpha lockstep "
            "during retraction, hardened _sanitize_bg() gamut clamping, and zero duplicate SVG IDs."
        ),
        "example": (
            "Durga holding a guard shield ('dhal') on Arm 0, thrusting Trishula on Arms 1-2, "
            "swinging Khadga on Arm 3, spinning Chakra on Arm 4, while smoothly retracting or "
            "manifesting Arms 5-7 independently across front, 3/4, and side views."
        ),
    },
    "epic_arms_fan": {
        "api": "manifest_epic_arms_fan(fig, target_arm_count=20, manifest_t=1.0, preset=None, view='front', facing=1) / epic_arms_fan_frame(...)",
        "summary": (
            "Layered 2- and 3-ring concentric radial arm fan manifestation supporting 6-to-20 arms "
            "(Ravana 2 -> 10 -> 20, Vishnu Vishwaroopa 4 -> 10, Shiva Tandava 4 -> 8, Kartikeya 2 -> 6) "
            "across front, 3/4, and side views with crisp back-to-front depth layering, concentric "
            "warm-gold lotus-shimmer socket blooms, and zero weapon overlap."
        ),
        "presets": ("ravana_20", "vishnu_vishwaroopa", "shiva_tandava", "kartikeya_6"),
    },
    "wave_ripple_choreography": {
        "api": "wave_ripple_arms_frame(canon='shiva', target_arm_count=8, phase=0.5, wave_direction='bottom_to_top', retract_to_focus=False, retract_t=0.0, ...) / apply_wave_ripple_choreography(...) / retract_to_focus(...)",
        "summary": (
            "Cascading sequential wave-ripple arm choreography with independent per-arm phase lag, "
            "3-beat anticipation/unfurl/settle motion, glowing chakra/trishula/sword/vel tips, "
            "and smooth retract_to_focus returning back to a crisp 2-arm stance."
        ),
        "wave_directions": ("bottom_to_top", "top_to_bottom", "left_to_right", "right_to_left", "inner_to_outer"),
    },
    "keyframed_timeline": {
        "api": "interpolate_arm_timeline(keyframes, t) / per_arm_timeline_frame(canon='durga', keyframes=None, t=0.5, preset='durga_escalate_to_8arm_barrage', view='3/4', ...)",
        "summary": (
            "Multi-beat keyframed per-arm timeline choreography (Kit v46.0.0) with cubic ease-in-out "
            "interpolation of each arm's shoulder_deg, elbow_deg, retract_t, manifest_t, and state, "
            "plus smooth dynamic arm-count transitions (e.g. 2 -> 8 -> 2, 2 -> 4, 2 -> 6 -> 10) "
            "with staggered golden shoulder-socket shimmer waves, zero abrupt pop-in, NaN/Inf phase safety, "
            "and full front / 3/4 / side view parity."
        ),
        "keyframe_format": "(t, arm_count, per_arm_directives) or {'t': float, 'arm_count': int, 'directives': {idx: {...}}}",
        "presets": (
            "durga_escalate_to_8arm_barrage",
            "shiva_tandava_4arm_weapon_cycle",
            "ravana_10arm_manifest_dominance",
        ),
    },
    "aerial_birdseye_support": {
        "api": (
            "selective_arm_frame(..., view='high_angle_40' | 'birdseye_60') / "
            "retract_extra_arms_frame(..., view='high_angle_40' | 'birdseye_60') / "
            "per_arm_control_frame(..., view='high_angle_40' | 'birdseye_60')"
        ),
        "projection_core": "birdseye_projection_core (PitchCamera, foreshorten_factors, steepness_t, project_altitude_shadow)",
        "supported_views": ("front", "3/4", "side", "high_angle_40", "birdseye_60"),
        "summary": (
            "Native 40 deg high-angle hero and 60 deg steep bird's-eye overhead rendering with "
            "foreshortened 3D radial multi-arm weapon fans, grounded directional altitude shadows, "
            "smooth mid-retraction weapon scaling + warm-gold shoulder-socket shimmer motes, "
            "100% backward compatibility for front/3/4/side views, NaN/Inf safety, and zero border clipping."
        ),
        "refinements_v78": (
            "Eliminated mid-retraction (retract_t=0.30..0.75) full-scale weapon stragglers and shoulder-socket "
            "tangle across front, 3/4, and side views via synchronized early weapon detachment (rt>0.04), "
            "tighter cascading stagger with smooth progress floor, decisive rearward side-view tuck lanes, "
            "and radial dissolve energy ribbons; added native high_angle_40 and birdseye_60 aerial support "
            "integrated with birdseye_projection_core."
        ),
        "refinements_v82": (
            "Upgraded high_angle_40 and birdseye_60 aerial multi-arm control with foreshortened 3D kavacha "
            "cuirasses & spiked/lotus/surya/deva pauldrons, outer-pauldron-rim arm emergence & shimmer arcs, "
            "depth-sorted articulated arm fans with per-arm parry/strike FX, and grounded directional altitude "
            "shadows + arm-fan ground shadow lobes via birdseye_projection_core."
        ),
    },
    "armour_pauldron_safety": {
        "feature": "Armour- & Pauldron-Safe Multi-Arm Retraction & Manifestation (Kit v82.0.0)",
        "supported_armours": (
            "devi_shakti_corselet", "asura_spiked_kavacha", "asura_armour",
            "deva_kavacha", "surya_divya_kavacha", "warrior_kavacha_dhoti",
            "varman_lamellar", "charma_cuirass", "sainik_scale", "kavacha",
        ),
        "recommended_armoured_canons": ("durga", "ravana", "mahisha", "indra", "arjuna", "karna"),
        "summary": (
            "Automatically detects v80/v81 kavacha cuirasses & spiked/lotus/surya/deva pauldrons (or accepts "
            "explicit `armour=` / `chest_armour=` kwargs on `per_arm_control_frame` and `retract_extra_arms_frame`) "
            "to shift shoulder-socket shimmer motes, curved golden rim crescents, dissolving weapon ribbons, and "
            "arm emergence offsets cleanly to the outer pauldron rim across front, 3/4, side, high_angle_40, and "
            "birdseye_60 views without clipping across chest filigree, gorgets, or faces."
        ),
    },
}


def _resolve_retraction_keep_indices(
    arms: Sequence[Arm],
    active_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    keep_indices: Optional[Sequence[int]] = None,
) -> Tuple[List[int], set, set]:
    """Determine which arm indices stay active during multi-arm retraction.

    Returns `(kept_indices, primary_indices_set, support_indices_set)`.
    When `active_weapons` matches a single weapon arm on a multi-arm deity (e.g.,
    `"trishula"` on 8-armed Durga or 4-armed Shiva), automatically pairs 1 opposite-side
    front support arm so the deity fights with a balanced 2-hand silhouette.
    """
    n = len(arms)
    if n == 0:
        return [], set(), set()

    if keep_indices is not None:
        kept_explicit: List[int] = []
        for raw_i in keep_indices:
            try:
                idx = int(raw_i)
            except (TypeError, ValueError):
                continue
            if idx < 0:
                idx = n + idx
            if 0 <= idx < n and idx not in kept_explicit:
                kept_explicit.append(idx)
        if kept_explicit:
            return kept_explicit, set(kept_explicit), set()

    primary: List[int] = []
    if active_weapons is not None:
        specs = (
            list(active_weapons)
            if isinstance(active_weapons, (list, tuple, set))
            else [active_weapons]
        )
        for sp in specs:
            if isinstance(sp, int):
                idx = sp if sp >= 0 else n + sp
                if 0 <= idx < n and idx not in primary:
                    primary.append(idx)
            elif isinstance(sp, str) and sp.strip():
                for i, a in enumerate(arms):
                    if _weapon_matches(a.hold, sp) and i not in primary:
                        primary.append(i)

    support: List[int] = []
    if not primary:
        # Default: keep 1 front-L and 1 front-R arm
        front_l = [i for i, a in enumerate(arms) if a.sd < 0 and not getattr(a, "back", False)]
        front_r = [i for i, a in enumerate(arms) if a.sd > 0 and not getattr(a, "back", False)]
        all_l = [i for i, a in enumerate(arms) if a.sd < 0]
        all_r = [i for i, a in enumerate(arms) if a.sd > 0]
        if front_l or all_l:
            primary.append((front_l or all_l)[0])
        if front_r or all_r:
            cand_r = (front_r or all_r)[0]
            if cand_r not in primary:
                primary.append(cand_r)
        if not primary:
            primary = list(range(min(2, n)))
    elif len(primary) == 1 and n >= 2:
        # Pair single matched weapon arm with 1 opposite-side front hand for 2-hand focus
        p0 = primary[0]
        opp_sd = -arms[p0].sd
        opp_front = [
            i for i, a in enumerate(arms)
            if i != p0 and a.sd == opp_sd and not getattr(a, "back", False)
        ]
        opp_any = [i for i, a in enumerate(arms) if i != p0 and a.sd == opp_sd]
        fallback = [i for i in range(n) if i != p0]
        cand = (opp_front or opp_any or fallback)
        if cand:
            # Prefer an unarmed opposite front arm if available, else the first front opposite arm
            unarmed_opp = [i for i in cand if not arms[i].hold]
            support.append(unarmed_opp[0] if unarmed_opp else cand[0])

    kept_set = set(primary) | set(support)
    kept_ordered = [i for i in range(n) if i in kept_set]
    return kept_ordered, set(primary), set(support)


PER_ARM_STATES: Tuple[str, ...] = (
    "strike",
    "parry",
    "guard",
    "windup",
    "idle",
    "retracted",
    "manifesting",
)

_CELESTIAL_EXTRA_WEAPONS: Tuple[str, ...] = (
    "trishula",
    "khadga",
    "chakra",
    "gada",
    "dhanush",
    "bana",
    "vajra",
    "shankha",
    "padma",
    "parashu",
    "dhal",
    "pasha",
)

_WEAPON_PROP_NORMALIZE: Dict[str, str] = {
    "shield": "dhal",
    "khetaka": "dhal",
    "dhal": "dhal",
    "dhal_kite": "dhal_kite",
    "maha_dhal": "maha_dhal",
    "sword": "khadga",
    "blade": "khadga",
    "talwar": "khadga",
    "trident": "trishula",
    "trishul": "trishula",
    "discus": "chakra",
    "sudarshana": "sudarshana",
    "mace": "gada",
    "axe": "parashu",
    "bow": "dhanush",
    "arrow": "bana",
    "conch": "shankha",
    "lotus": "padma",
    "bell": "ghanta",
    "drum": "damaru",
    "spear": "shula",
    "noose": "pasha",
    "thunderbolt": "vajra",
}


def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    if val is None:
        return default
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(fv):
        return default
    if lo is not None and fv < lo:
        fv = lo
    if hi is not None and fv > hi:
        fv = hi
    return fv


def _safe_int(val: Any, default: int, lo: int = 1, hi: int = 20) -> int:
    if val is None:
        return default
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(fv):
        return default
    iv = int(round(fv))
    return lo if iv < lo else (hi if iv > hi else iv)


def _normalize_weapon_prop(weapon: Optional[str]) -> Optional[str]:
    if weapon is None:
        return None
    w = str(weapon).strip().lower().replace("-", "_").replace(" ", "_")
    if not w or w in ("none", "null", "unarmed", "empty"):
        return None
    if w in ch.PROPS:
        return w
    mapped = _WEAPON_PROP_NORMALIZE.get(w)
    if mapped and mapped in ch.PROPS:
        return mapped
    for fam, aliases in _WEAPON_ALIASES.items():
        if w == fam or w in aliases:
            for al in aliases:
                if al in ch.PROPS:
                    return al
    return None


def _is_shield_weapon(weapon: Optional[str]) -> bool:
    if not weapon:
        return False
    w = str(weapon).strip().lower()
    return w in ("dhal", "dhal_kite", "maha_dhal", "shield", "khetaka")


def _select_keep_indices_for_count(
    arms: Sequence[Arm],
    target_count: int,
    active_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    keep_indices: Optional[Sequence[int]] = None,
) -> Tuple[List[int], set, set]:
    """Select exactly `target_count` balanced arm indices to keep during retraction."""
    n = len(arms)
    tgt = max(0, min(n, int(target_count)))
    if tgt >= n:
        all_i = list(range(n))
        return all_i, set(all_i), set()
    if tgt == 0:
        return [], set(), set()

    base_keep, prim_set, supp_set = _resolve_retraction_keep_indices(
        arms, active_weapons=active_weapons, keep_indices=keep_indices
    )
    selected: List[int] = []
    for idx in base_keep:
        if len(selected) < tgt and idx not in selected:
            selected.append(idx)

    if len(selected) < tgt:
        # Fill remaining slots alternating L and R, preferring front (non-back) arms first
        front_l = [i for i, a in enumerate(arms) if i not in selected and a.sd < 0 and not getattr(a, "back", False)]
        front_r = [i for i, a in enumerate(arms) if i not in selected and a.sd > 0 and not getattr(a, "back", False)]
        back_l = [i for i, a in enumerate(arms) if i not in selected and a.sd < 0 and getattr(a, "back", False)]
        back_r = [i for i, a in enumerate(arms) if i not in selected and a.sd > 0 and getattr(a, "back", False)]
        pool_l = front_l + back_l
        pool_r = front_r + back_r
        li = ri = 0
        while len(selected) < tgt and (li < len(pool_l) or ri < len(pool_r)):
            l_cnt = sum(1 for i in selected if arms[i].sd < 0)
            r_cnt = sum(1 for i in selected if arms[i].sd > 0)
            if (l_cnt <= r_cnt and li < len(pool_l)) or ri >= len(pool_r):
                selected.append(pool_l[li])
                li += 1
            elif ri < len(pool_r):
                selected.append(pool_r[ri])
                ri += 1

    sel_set = set(selected)
    ordered = [i for i in range(n) if i in sel_set]
    return ordered, (prim_set & sel_set), (supp_set & sel_set)


def _tuck_arm_by_t(
    arm: Arm,
    rt: float,
    dissolve_threshold: float = 0.45,
    stagger_idx: int = 0,
    total_tucking: int = 1,
    view: str = "front",
    facing: int = 1,
    pauldron_clearance: float = 0.0,
) -> Arm:
    """Smoothly tuck an arm inward toward the shoulder socket by `rt` in [0.0..1.0].

    Track A (v68):
    - Smooth weapon-scale (`0.90 -> 0.10`) & alpha (`0.95 -> 0.04`) fade lockstep across
      `0.08 < rt < 0.92` so mid-retraction / mid-manifestation weapons shrink and dissolve
      cleanly into 12 Hz on-twos warm-gold shimmer motes with zero full-scale shoulder bunching.
    - Face/neck/crown-clear radial tuck lanes (`view`-aware across `front`, `3/4`, and `side`)
      and early back-layer shifting (`rt >= 0.14`) so retracting limbs never cross the chin,
      throat, face, or mukuta crown.
    """
    rt_c = _clamp01(_safe_float(rt, 0.0, 0.0, 1.0))
    v = _norm_view(view)
    fd = _norm_facing(facing)
    e = _smoothstep(rt_c)
    fade_op = round(max(0.0, 1.0 - e), 4)
    base_ul = _safe_float(arm.ul, 190.0, 40.0, 260.0)
    base_fl = _safe_float(arm.fl, 185.0, 40.0, 260.0)
    base_u = _safe_float(arm.upper, 30.0, -175.0, 175.0)
    base_f = _safe_float(arm.fore, 45.0, -175.0, 175.0)
    base_dy = _safe_float(arm.dy, 0.0, -60.0, 60.0)
    ha_orig = _safe_float(arm.hold_angle, 0.0, -180.0, 180.0)
    hdx_orig = _safe_float(arm.hold_dx, 0.0, -120.0, 120.0)
    hdy_orig = _safe_float(arm.hold_dy, 0.0, -120.0, 120.0)

    # Track A (v78): Widened face/crown/weapon-clear radial shoulder-socket tuck lanes
    tot_t = max(1, int(total_tucking))
    fan_spread = float(stagger_idx) - 0.5 * float(tot_t - 1)
    lane_step = 21.0 if tot_t <= 3 else (17.5 if tot_t == 4 else 15.0)
    pld_clr = _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 110.0), 0.0, 110.0)
    pld_ang_pad = pld_clr * 0.16
    if v == "side":
        sign_fwd = float(arm.sd * fd)
        target_u = sign_fwd * _clamp(-52.0 - pld_ang_pad + fan_spread * lane_step, -112.0, -20.0 if pld_clr > 0.0 else -14.0)
        target_f = sign_fwd * _clamp(-26.0 - pld_ang_pad * 0.7 + fan_spread * (lane_step * 0.90), -90.0, 12.0 if pld_clr > 0.0 else 18.0)
        ang_blend = min(1.0, e * 0.86 + 0.14 * rt_c)
        tuck_upper = _lerp(base_u, target_u, ang_blend)
        tuck_fore = _lerp(base_f, target_f, ang_blend)
    elif v == "3/4":
        u_sign = -1.0 if base_u < -1.0 else 1.0
        min_u_34 = 56.0 if pld_clr > 0.0 else 46.0
        target_u_mag = _clamp(80.0 + pld_ang_pad + fan_spread * lane_step, min_u_34, 130.0)
        target_f_mag = _clamp(target_u_mag + 18.0 + fan_spread * 6.0, min_u_34 + 6.0, 142.0)
        tuck_upper = _lerp(base_u, u_sign * target_u_mag, e * 0.68)
        tuck_fore = _lerp(base_f, u_sign * target_f_mag, e * 0.68)
    else:
        u_sign = -1.0 if base_u < -1.0 else 1.0
        min_u_fr = 50.0 if pld_clr > 0.0 else 38.0
        target_u_mag = _clamp(74.0 + pld_ang_pad + fan_spread * lane_step, min_u_fr, 128.0)
        target_f_mag = _clamp(target_u_mag + 16.0 + fan_spread * 5.5, min_u_fr + 6.0, 140.0)
        tuck_upper = _lerp(base_u, u_sign * target_u_mag, e * 0.62)
        tuck_fore = _lerp(base_f, u_sign * target_f_mag, e * 0.62)

    e_len = e ** 0.88
    min_ul = 28.0 + pld_clr * 0.62
    min_fl = 22.0 + pld_clr * 0.34
    tuck_ul = max(min_ul, base_ul * (1.0 - (0.68 if pld_clr > 0.0 else 0.76) * e_len))
    tuck_fl = max(min_fl, base_fl * (1.0 - (0.72 if pld_clr > 0.0 else 0.80) * e_len))
    tuck_dy = _lerp(base_dy, _clamp((4.0 if pld_clr > 0.0 else 2.0) + fan_spread * 8.5, -24.0, 28.0), e)

    orig_hold = arm.hold if arm.hold else getattr(arm, "dissolving_weapon", None)
    if rt_c <= 0.04:
        keep_hold = orig_hold
        dissolving_wp = None
        w_scale = 1.0
        w_opacity = 1.0
        hand_out = arm.hand
    elif rt_c < 0.92:
        du = _smoothstep((rt_c - 0.04) / 0.88)
        # Track A (v78): smooth mid-retraction weapon scale & alpha lockstep (zero full-scale bunching)
        keep_hold = None
        dissolving_wp = orig_hold
        w_scale = round(_lerp(0.78, 0.08, du ** 0.72), 4)
        w_opacity = round(max(0.0, _lerp(0.88, 0.04, du ** 0.80)), 4)
        hand_out = "open" if rt_c >= 0.18 else arm.hand
    else:
        keep_hold = None
        dissolving_wp = None
        w_scale = 0.0
        w_opacity = 0.0
        hand_out = "open"

    # Respect explicit dissolve_threshold for full-scale hold detachment when caller passes tighter threshold
    if keep_hold is not None and rt_c >= _safe_float(dissolve_threshold, 0.45, 0.05, 0.95):
        dissolving_wp = keep_hold
        keep_hold = None

    c = _clone_arm(
        arm,
        upper=round(tuck_upper, 2),
        fore=round(tuck_fore, 2),
        ul=round(tuck_ul, 1),
        fl=round(tuck_fl, 1),
        dy=round(tuck_dy, 1),
        hand=hand_out,
        hold=keep_hold,
        hold_angle=0.0 if keep_hold is None else ha_orig,
        hold_dx=0.0 if keep_hold is None else hdx_orig,
        hold_dy=0.0 if keep_hold is None else hdy_orig,
        back=True if rt_c >= 0.10 else bool(getattr(arm, "back", False)),
    )
    c.retract_t = round(rt_c, 4)  # type: ignore[attr-defined]
    c.retract_opacity = fade_op  # type: ignore[attr-defined]
    c.is_retracting = rt_c > 0.02  # type: ignore[attr-defined]
    c.dissolving_weapon = dissolving_wp  # type: ignore[attr-defined]
    c.dissolve_weapon_scale = w_scale  # type: ignore[attr-defined]
    c.retract_weapon_scale = w_scale  # type: ignore[attr-defined]
    c.dissolve_weapon_opacity = w_opacity  # type: ignore[attr-defined]
    c.dissolve_hold_angle = ha_orig  # type: ignore[attr-defined]
    c.dissolve_hold_dx = hdx_orig  # type: ignore[attr-defined]
    c.dissolve_hold_dy = hdy_orig  # type: ignore[attr-defined]
    return c


def _dissolving_weapons_shimmer_svg(
    arms: Sequence[Arm],
    fig_main: Any = None,
    sw: float = 140.0,
    view: str = "front",
    facing: int = 1,
    uid: Optional[str] = None,
    layer_filter: Optional[str] = None,
    pauldron_clearance: float = 0.0,
) -> str:
    """Render scaled-down dissolving weapons + warm-gold divine shimmer motes at each
    mid-retraction / mid-manifestation arm wrist (`0.15 < retract_t < 0.85`).

    `layer_filter`:
      - `"back"`: only arms with `arm.back == True`
      - `"front"`: only arms with `arm.back == False`
      - `None`: all dissolving arms
    """
    if not arms:
        return ""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sw_val = _safe_float(sw, 140.0, 60.0, 280.0)
    pref = _clean_uid(uid, prefix="dwsh")
    mote_cols = (GOLD_RETRACT, SAFFRON_WARM, PARCHMENT_IVORY, BUTTER_CREAM)

    parts: List[str] = []
    for idx, arm in enumerate(arms):
        rt = _safe_float(getattr(arm, "retract_t", 0.0), 0.0, 0.0, 1.0)
        wp = getattr(arm, "dissolving_weapon", None)
        if not (0.04 < rt < 0.92):
            continue
        is_back = bool(getattr(arm, "back", False))
        if layer_filter == "back" and not is_back:
            continue
        if layer_filter == "front" and is_back:
            continue

        is_manif = bool(getattr(arm, "is_manifesting", False))
        du = _smoothstep((rt - 0.04) / 0.88)
        w_sc = _safe_float(getattr(arm, "dissolve_weapon_scale", _lerp(0.78, 0.08, du ** 0.72)), 0.42, 0.06, 0.92)
        w_op = _safe_float(getattr(arm, "dissolve_weapon_opacity", _lerp(0.88, 0.04, du ** 0.80)), 0.44, 0.0, 0.96)
        _boil_p, boil_step = _quantize_on_twos(rt, cadence_hz=ON_TWOS_HZ, duration_s=1.0)
        bdx, bdy, brot = _on_twos_boil(boil_step, seed=idx + 11)
        ha = _safe_float(getattr(arm, "dissolve_hold_angle", arm.hold_angle), 0.0, -180.0, 180.0)
        hdx = _safe_float(getattr(arm, "dissolve_hold_dx", 0.0), 0.0, -120.0, 120.0)
        hdy = _safe_float(getattr(arm, "dissolve_hold_dy", 0.0), 0.0, -120.0, 120.0)

        pld_clr = _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 110.0), 0.0, 110.0)
        S, E, W = mac._arm_joints_for_view(arm, sw=sw_val, view=v, facing=fd)
        rim_dir = (-1.0 if arm.sd < 0 else 1.0) if v != "side" else (-float(fd) if bool(getattr(arm, "back", False)) else float(fd) * 0.45)
        s_rim_x = S[0] + rim_dir * pld_clr * (0.95 if v == "front" else (0.82 if v == "3/4" else 0.55))
        s_rim_y = S[1] - (4.0 if pld_clr > 0.0 else 0.0)
        fx_v, fy_v = W[0] - E[0], W[1] - E[1]
        f_len = math.hypot(fx_v, fy_v) or 1.0
        out_push = (24.0 + pld_clr * 0.35) * (1.0 - 0.38 * du)
        tx = W[0] + hdx * w_sc + (fx_v / f_len) * out_push
        ty = W[1] + hdy * w_sc + (fy_v / f_len) * out_push

        mote_env = max(0.32, math.sin(math.pi * _clamp01(du)) ** 0.62)
        g_parts: List[str] = [
            f'<g data-fx="mid_retract_weapon_dissolve" data-arm-idx="{idx}" '
            f'data-weapon="{_xml_escape(str(wp or "none"))}" data-retract-t="{rt:.3f}" '
            f'data-weapon-scale="{w_sc:.3f}" data-weapon-opacity="{w_op:.3f}" '
            f'data-on-twos-hz="{ON_TWOS_HZ:.1f}" data-on-twos-step="{boil_step}" '
            f'data-view="{v}" pointer-events="none">'
        ]

        mid_sx = (tx + s_rim_x) * 0.5 + bdx * 3.0
        mid_sy = (ty + s_rim_y) * 0.5 - 10.0 * mote_env + bdy * 2.5
        g_parts.append(
            f'<path d="M{tx:.1f} {ty:.1f} Q{mid_sx:.1f} {mid_sy:.1f} {s_rim_x:.1f} {s_rim_y:.1f}" '
            f'fill="none" stroke="{GOLD_RETRACT}" stroke-width="{2.6 * mote_env + 1.0:.1f}" '
            f'stroke-dasharray="7.0 5.5" stroke-linecap="round" opacity="{0.62 * mote_env:.2f}"/>'
            f'<circle cx="{mid_sx:.1f}" cy="{mid_sy:.1f}" r="{3.2 + 1.8 * mote_env:.1f}" '
            f'fill="{GOLD_LIGHT}" stroke="{AMBER_DEEP}" stroke-width="1.2" opacity="{0.82 * mote_env:.2f}"/>'
        )
        # Warm-gold dissolve halo behind the shrinking weapon (12 Hz on-twos shimmer boil)
        glow_r = (34.0 + 22.0 * mote_env + 2.4 * bdx) * (0.64 + 0.42 * w_sc)
        g_parts.append(
            _rad_glow(
                tx,
                ty,
                glow_r,
                glow_r * 0.90,
                [
                    (0.0, GOLD_LIGHT, 0.78 * mote_env),
                    (0.44, GOLD_SHIN, 0.52 * mote_env),
                    (0.80, AMBER_DEEP, 0.24 * mote_env),
                    (1.0, SAFFRON_WARM, 0.0),
                ],
                prefix=f"{pref}_a{idx}",
            )
        )

        # Crisp warm-gold shimmer ring around the dissolving/materializing wrist (12 Hz boil)
        ring_r = (18.0 + 22.0 * (1.0 - du if is_manif else du)) * (0.72 + 0.32 * mote_env) + 1.8 * bdy
        dash_off = (boil_step * 3.5 + idx * 2.1) % 12.0
        g_parts.append(
            f'<ellipse cx="{tx + bdx * 1.4:.1f}" cy="{ty + bdy * 1.4:.1f}" rx="{max(6.0, ring_r):.1f}" ry="{max(5.0, ring_r * 0.84):.1f}" '
            f'fill="none" stroke="{AMBER_DEEP}" stroke-width="2.6" stroke-dasharray="7.0 5.0" stroke-dashoffset="{dash_off:.1f}" '
            f'opacity="{0.74 * mote_env:.2f}"/>'
            f'<ellipse cx="{tx + bdx * 1.4:.1f}" cy="{ty + bdy * 1.4:.1f}" rx="{max(5.0, ring_r - 2.2):.1f}" ry="{max(4.0, ring_r * 0.84 - 2.0):.1f}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="1.4" opacity="{0.88 * mote_env:.2f}"/>'
        )

        # Render the smoothly scaled-down weapon prop itself when fig_main is available
        if wp and fig_main is not None and wp in ch.PROPS and w_op > 0.05:
            try:
                gp = ch.GRIP.get(wp, {}) if hasattr(ch, "GRIP") else {}
                gp_sc = _safe_float(gp.get("scale", 1.0), 1.0, 0.2, 2.5)
                gp_dx = _safe_float(gp.get("dx", 0.0), 0.0, -240.0, 240.0)
                gp_dy = _safe_float(gp.get("dy", 0.0), 0.0, -240.0, 240.0)
                m = -1 if (gp.get("mirror") and arm.sd < 0) else 1
                sx_w = m * gp_sc * w_sc
                sy_w = gp_sc * w_sc
                prop_svg = ch.PROPS[wp](fig_main)
                g_parts.append(
                    f'<g data-fx="mid_retract_weapon_prop" opacity="{w_op:.3f}" '
                    f'transform="translate({tx:.1f} {ty:.1f}) rotate({ha:.1f}) '
                    f'scale({sx_w:.3f} {sy_w:.3f}) translate({-gp_dx * m:.1f} {-gp_dy:.1f})">'
                    + prop_svg
                    + "</g>"
                )
            except Exception:
                pass

        # Crisp warm-gold amber-rimmed shimmer motes drifting off the shrinking/forming weapon
        n_motes = 6 if wp else 4
        spin_dir = -1.0 if is_manif else 1.0
        for m_i in range(n_motes):
            ang = math.radians(m_i * (360.0 / n_motes) + spin_dir * du * 125.0 + idx * 31.0)
            dist = (16.0 + 36.0 * du + (m_i % 3) * 10.0) * (0.72 + 0.34 * mote_env)
            mx = tx + math.cos(ang) * dist
            my = ty + math.sin(ang) * dist * 0.86 - 14.0 * du
            mr = (4.4 + (m_i % 3) * 1.8) * (0.76 + 0.32 * mote_env)
            col = mote_cols[m_i % len(mote_cols)]
            if m_i % 2 == 0:
                pts = (
                    f"{mx:.1f},{my - mr * 1.55:.1f} {mx + mr * 0.78:.1f},{my:.1f} "
                    f"{mx:.1f},{my + mr * 1.55:.1f} {mx - mr * 0.78:.1f},{my:.1f}"
                )
                g_parts.append(
                    f'<polygon points="{pts}" fill="{GOLD_LIGHT}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="1.6" opacity="{0.94 * mote_env:.2f}"/>'
                )
            else:
                g_parts.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
                    f'fill="{col}" stroke="{AMBER_DEEP}" stroke-width="1.4" '
                    f'opacity="{0.88 * mote_env:.2f}"/>'
                )

        # Crisp warm-gold dissolve core sparkle
        g_parts.append(
            _star_burst(
                tx,
                ty,
                (13.0 + 10.0 * mote_env),
                fill=GOLD_LIGHT,
                rim=AMBER_DEEP,
                rot=du * 64.0 + idx * 17.0 + brot * 14.0,
                opacity=0.92 * mote_env,
            )
        )
        g_parts.append("</g>")
        parts.append("".join(g_parts))

    return "".join(parts)


def apply_arm_retraction(
    arms: Sequence[Arm],
    active_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    keep_indices: Optional[Sequence[int]] = None,
    retract_t: float = 1.0,
    target_arm_count: Optional[int] = None,
    per_arm_retract: Optional[Dict[int, float]] = None,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    view: str = "front",
    facing: int = 1,
    pauldron_clearance: float = 0.0,
) -> List[Arm]:
    """Smoothly retract non-active extra arms (or dynamically expand to `target_arm_count`) on multi-arm deities.

    - `retract_t <= 0.0`: All arms remain fully visible at canonical scale/angles.
    - `0.0 < retract_t < 0.95`: Unused extra arms tuck smoothly inward toward the shoulders
      in staggered back-layer lanes; between `0.15 < retract_t < 0.85` held weapons smoothly
      scale down (`0.76 -> 0.12`) and dissolve into warm-gold divine shimmer motes instead of
      bunching at full scale around the shoulders/neck.
    - `retract_t >= 0.95`: Unused extra arms are cleanly removed so the deity fights with
      ONLY the focused active arms.
    - `target_arm_count`: Optional target count (`2 <-> 4 <-> 6 <-> 8 <-> 10+`). If less than
      `len(arms)`, keeps a balanced `target_arm_count` subset and retracts surplus arms by
      `retract_t`. If greater than `len(arms)`, smoothly spawns extra celestial arms with
      `manifest_t = 1.0 - retract_t`.
    - `per_arm_retract`: Optional `{arm_idx: rt}` map overriding retraction individually per arm.
    """
    if not arms:
        return []

    rt = _clamp01(1.0 if retract_t is None else _safe_float(retract_t, 1.0, 0.0, 1.0))

    # Dynamic expansion support when target_arm_count > len(arms)
    if target_arm_count is not None:
        tgt_n = _safe_int(target_arm_count, len(arms), 1, 20)
        if tgt_n > len(arms):
            return manifest_extra_arms(
                list(arms),
                target_arm_count=tgt_n,
                manifest_t=_clamp01(1.0 - rt),
                weapons=weapons,
                shimmer=False,
                view=view,
                facing=facing,
                pauldron_clearance=pauldron_clearance,
            )

    # Per-arm individual retraction map takes precedence when provided
    if per_arm_retract:
        tuck_l = [i for i, a in enumerate(arms) if a.sd < 0 and 0.0 < _clamp01(_safe_float(per_arm_retract.get(i, 0.0), 0.0, 0.0, 1.0)) < 0.95]
        tuck_r = [i for i, a in enumerate(arms) if a.sd > 0 and 0.0 < _clamp01(_safe_float(per_arm_retract.get(i, 0.0), 0.0, 0.0, 1.0)) < 0.95]
        out_pa: List[Arm] = []
        for i, a in enumerate(arms):
            local_rt = _clamp01(_safe_float(per_arm_retract.get(i, 0.0), 0.0, 0.0, 1.0))
            if local_rt <= 0.0:
                c = _clone_arm(a)
                c.retract_t = 0.0  # type: ignore[attr-defined]
                c.retract_opacity = 1.0  # type: ignore[attr-defined]
                c.is_retracting = False  # type: ignore[attr-defined]
                c.dissolving_weapon = None  # type: ignore[attr-defined]
                out_pa.append(c)
            elif local_rt >= 0.95:
                continue
            else:
                grp = tuck_l if a.sd < 0 else tuck_r
                s_idx = grp.index(i) if i in grp else 0
                out_pa.append(_tuck_arm_by_t(a, local_rt, stagger_idx=s_idx, total_tucking=max(1, len(grp)), view=view, facing=facing, pauldron_clearance=pauldron_clearance))
        return out_pa

    if rt <= 0.0:
        out_full: List[Arm] = []
        for a in arms:
            c = _clone_arm(a)
            c.retract_t = 0.0  # type: ignore[attr-defined]
            c.retract_opacity = 1.0  # type: ignore[attr-defined]
            c.is_retracting = False  # type: ignore[attr-defined]
            c.dissolving_weapon = None  # type: ignore[attr-defined]
            out_full.append(c)
        return out_full

    if target_arm_count is not None:
        tgt_n = _safe_int(target_arm_count, len(arms), 1, 20)
        keep_ordered, primary_set, support_set = _select_keep_indices_for_count(
            arms, tgt_n, active_weapons=active_weapons, keep_indices=keep_indices
        )
    else:
        keep_ordered, primary_set, support_set = _resolve_retraction_keep_indices(
            arms, active_weapons=active_weapons, keep_indices=keep_indices
        )
    keep_set = set(keep_ordered)
    tuck_l = [i for i, a in enumerate(arms) if i not in keep_set and a.sd < 0]
    tuck_r = [i for i, a in enumerate(arms) if i not in keep_set and a.sd > 0]
    # Order tucking arms outermost-first (highest index / back-most first) for cascading retraction waves
    tuck_l_ord = list(reversed(tuck_l))
    tuck_r_ord = list(reversed(tuck_r))

    out: List[Arm] = []
    for i, a in enumerate(arms):
        if i in keep_set:
            upd: Dict[str, Any] = {}
            if i in support_set and rt >= 0.25 and a.hold:
                # Strip stray secondary weapon from paired support hand during single-weapon focus
                upd.update(hold=None, hold_angle=0.0, hold_dx=0.0, hold_dy=0.0, hand="fist")
            if i in primary_set and rt >= 0.50 and bool(getattr(a, "back", False)):
                # Bring focused primary weapon arm forward cleanly (e.g. Shiva's Trishula)
                upd["back"] = False
            c = _clone_arm(a, **upd)
            c.retract_t = 0.0  # type: ignore[attr-defined]
            c.retract_opacity = 1.0  # type: ignore[attr-defined]
            c.is_retracting = False  # type: ignore[attr-defined]
            c.dissolving_weapon = None  # type: ignore[attr-defined]
            out.append(c)
        else:
            if rt >= 0.95:
                # Cleanly hidden / removed at full retraction
                continue
            grp = tuck_l_ord if a.sd < 0 else tuck_r_ord
            s_idx = grp.index(i) if i in grp else 0
            n_grp = max(1, len(grp))
            if n_grp > 1:
                # Track A (v78): Cascading outer-to-inner retraction wave with smooth progress floor
                # so zero retracting arms linger at full weapon scale across rt=0.30..0.75
                stagger_span = 0.20
                start_t = stagger_span * (float(s_idx) / float(n_grp - 1))
                win = max(0.32, 0.94 - stagger_span)
                raw_local = _clamp01((rt - start_t) / win)
                local_rt = _clamp01(max(rt * 0.52, raw_local)) if rt > 0.05 else raw_local
            else:
                local_rt = rt
            if local_rt >= 0.95:
                continue
            if local_rt <= 0.01:
                c = _clone_arm(a)
                c.retract_t = 0.0  # type: ignore[attr-defined]
                c.retract_opacity = 1.0  # type: ignore[attr-defined]
                c.is_retracting = False  # type: ignore[attr-defined]
                c.dissolving_weapon = None  # type: ignore[attr-defined]
                out.append(c)
            else:
                out.append(_tuck_arm_by_t(a, local_rt, stagger_idx=s_idx, total_tucking=n_grp, view=view, facing=facing, pauldron_clearance=pauldron_clearance))
    return out


def arm_retraction_shimmer_svg(
    sw: float = 140.0,
    retract_t: float = 0.5,
    view: str = "side",
    facing: int = 1,
    retracted_count: int = 6,
    scale: float = 1.0,
    uid: Optional[str] = None,
    mode: str = "retract",
    phase: Optional[float] = None,
    pauldron_offset: float = 0.0,
    armour_profile: Optional[Dict[str, Any]] = None,
) -> str:
    """Render warm-gold divine shoulder shimmer motes (`#f6d47a`, `#e8a838`, `#faf2dc`)
    at the shoulder sockets during arm retraction or manifestation transitions (`0.05 < t < 0.95`).

    `mode`:
      - `"retract"` (default): contracting dissolve rings & inward-drifting motes.
      - `"manifest"`: expanding celestial birth rings & outward-radiating motes.
      - `"both"`: dual-phase golden shoulder aura for simultaneous retraction + manifestation.
    """
    rt = _clamp01(_safe_float(retract_t, 0.5, 0.0, 1.0))
    rc = _safe_int(retracted_count, 0, 0, 24)
    if rt <= 0.05 or rt >= 0.95 or rc <= 0:
        return ""

    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, _safe_float(scale, 1.0, 0.35, 3.0))
    sw_safe = _safe_float(sw, 140.0, 60.0, 280.0)
    pref = _clean_uid(uid, prefix="shmr")
    m_mode = str(mode or "retract").strip().lower()
    if m_mode not in ("retract", "manifest", "both"):
        m_mode = "retract"

    # Smooth bell envelope peaking mid-transition
    norm_u = _clamp01((rt - 0.05) / 0.90)
    env = math.sin(math.pi * norm_u) ** 0.72
    density = min(1.38, 0.75 + 0.10 * rc)

    p_prof = armour_profile if isinstance(armour_profile, dict) else {}
    p_out = _clamp(
        _safe_float(pauldron_offset, 0.0, 0.0, 120.0)
        if _safe_float(pauldron_offset, 0.0, 0.0, 120.0) > 0.0
        else _safe_float(p_prof.get("pauldron_out_px", 0.0), 0.0, 0.0, 120.0),
        0.0, 120.0,
    )
    p_dy = _safe_float(p_prof.get("pauldron_dy", 0.0), 0.0, -30.0, 30.0)
    armour_safe = p_out > 4.0
    p_style = str(p_prof.get("style", "kavacha" if armour_safe else "none"))

    if v == "front":
        sx_off = max(92.0, sw_safe - 8.0) + p_out
        sockets: List[Tuple[float, float, float]] = [
            (DESIGN_HEAD_X - sx_off, 985.0 + p_dy, -1.0),
            (DESIGN_HEAD_X + sx_off, 985.0 + p_dy, 1.0),
        ]
    elif v == "3/4":
        sx_near = DESIGN_HEAD_X - fd * (26.0 + sw_safe * 0.62 + p_out * 0.94)
        sx_far = DESIGN_HEAD_X + fd * (24.0 + sw_safe * 0.50 + p_out * 0.80)
        sockets = [
            (sx_near, 984.0 + p_dy, -float(fd)),
            (sx_far, 984.0 + p_dy, float(fd)),
        ]
    else:  # side
        sockets = [
            (DESIGN_HEAD_X - fd * (28.0 + p_out * 0.62), 982.0 + p_dy, -float(fd)),
            (DESIGN_HEAD_X + fd * (26.0 + p_out * 0.36), 984.0 + p_dy * 0.5, float(fd)),
        ]

    boil_src = rt if phase is None else _clamp01(_safe_float(phase, rt, 0.0, 1.0))
    _boil_p, boil_step = _quantize_on_twos(boil_src, cadence_hz=ON_TWOS_HZ, duration_s=1.0)
    mote_colors = (GOLD_RETRACT, SAFFRON_WARM, PARCHMENT_IVORY)
    fx_tag = "arm_manifest_shimmer" if m_mode == "manifest" else "arm_retraction_shimmer"
    parts: List[str] = [
        f'<g data-fx="{fx_tag}" data-mode="{m_mode}" data-view="{v}" data-retract-t="{rt:.3f}" '
        f'data-armour-safe="{"true" if armour_safe else "false"}" '
        f'data-pauldron-style="{_xml_escape(p_style)}" '
        f'data-pauldron-offset="{p_out:.1f}" '
        f'data-retracted-count="{rc}" data-on-twos-hz="{ON_TWOS_HZ:.1f}" '
        f'data-on-twos-step="{boil_step}" pointer-events="none">'
    ]

    for s_idx, (sx, sy, out_dir) in enumerate(sockets):
        bdx, bdy, brot = _on_twos_boil(boil_step, seed=s_idx * 13 + 3)
        sx_b = sx + bdx * 2.0 * sc
        sy_b = sy + bdy * 2.0 * sc
        r_glow = ((52.0 + 20.0 * env) if armour_safe else (66.0 + 26.0 * env)) * sc * density + 2.4 * bdx * sc
        glow_cx = sx_b + (out_dir * 10.0 * sc if armour_safe else 0.0)
        parts.append(
            _rad_glow(
                glow_cx,
                sy_b,
                r_glow,
                r_glow * 0.90,
                [
                    (0.0, PARCHMENT_IVORY, (0.72 if armour_safe else 0.78) * env),
                    (0.45, GOLD_RETRACT, (0.46 if armour_safe else 0.50) * env),
                    (0.78, SAFFRON_WARM, 0.24 * env),
                    (1.0, SAFFRON_WARM, 0.0),
                ],
                prefix=f"{pref}_s{s_idx}",
            )
        )
        for ring_k in range(2):
            rb_x, rb_y, _ = _on_twos_boil(boil_step, seed=s_idx * 19 + ring_k * 7 + 5)
            if m_mode == "manifest":
                ring_r = ((28.0 + 34.0 * norm_u) + ring_k * 20.0 + 2.2 * rb_x) * sc
            elif m_mode == "both":
                ring_r = ((42.0 + (16.0 if ring_k == 0 else -12.0) * norm_u) + ring_k * 18.0 + 2.2 * rb_x) * sc
            else:
                ring_r = ((54.0 - 20.0 * norm_u) + ring_k * 18.0 + 2.2 * rb_x) * sc
            ring_col = AMBER_DEEP if ring_k == 0 else SAFFRON_WARM
            dash_off = ((boil_step * 4.2) + ring_k * 5.0 + s_idx * 3.1) * sc
            rcx = sx_b + rb_x * 1.4 * sc
            rcy = sy_b + rb_y * 1.4 * sc
            if armour_safe:
                a_top = math.radians(-112.0 if out_dir < 0 else -68.0)
                a_bot = math.radians(-248.0 if out_dir < 0 else 68.0)
                x_t = rcx + math.cos(a_top) * ring_r
                y_t = rcy + math.sin(a_top) * ring_r * 0.88
                x_b = rcx + math.cos(a_bot) * ring_r
                y_b = rcy + math.sin(a_bot) * ring_r * 0.88
                ctrl_x = rcx + out_dir * (ring_r * 1.45)
                parts.append(
                    f'<path d="M{x_t:.1f} {y_t:.1f} Q{ctrl_x:.1f} {rcy:.1f} {x_b:.1f} {y_b:.1f}" '
                    f'fill="none" stroke="{ring_col}" stroke-width="{(4.8 - ring_k * 1.1) * sc:.1f}" '
                    f'stroke-dasharray="{10.5 * sc:.1f} {6.0 * sc:.1f}" stroke-dashoffset="{dash_off:.1f}" '
                    f'stroke-linecap="round" opacity="{(0.86 - ring_k * 0.16) * env:.2f}"/>'
                    f'<path d="M{x_t:.1f} {y_t:.1f} Q{ctrl_x - out_dir * 3.5 * sc:.1f} {rcy:.1f} {x_b:.1f} {y_b:.1f}" '
                    f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{(2.0 - ring_k * 0.4) * sc:.1f}" '
                    f'stroke-linecap="round" opacity="{(0.94 - ring_k * 0.16) * env:.2f}"/>'
                )
            else:
                parts.append(
                    f'<ellipse cx="{rcx:.1f}" cy="{rcy:.1f}" rx="{max(8.0, ring_r):.1f}" '
                    f'ry="{max(8.0, ring_r * 0.86):.1f}" fill="none" stroke="{ring_col}" '
                    f'stroke-width="{(4.6 - ring_k * 1.1) * sc:.1f}" '
                    f'stroke-dasharray="{11.0 * sc:.1f} {6.5 * sc:.1f}" stroke-dashoffset="{dash_off:.1f}" '
                    f'opacity="{(0.84 - ring_k * 0.18) * env:.2f}"/>'
                    f'<ellipse cx="{rcx:.1f}" cy="{rcy:.1f}" rx="{max(6.0, ring_r - 2.4):.1f}" '
                    f'ry="{max(6.0, (ring_r - 2.4) * 0.86):.1f}" fill="none" stroke="{GOLD_LIGHT}" '
                    f'stroke-width="{(1.8 - ring_k * 0.4) * sc:.1f}" '
                    f'opacity="{(0.92 - ring_k * 0.16) * env:.2f}"/>'
                )

        n_motes = max(8, min(16, 5 + rc))
        for m_i in range(n_motes):
            mbx, mby, mb_tw = _on_twos_boil(boil_step, seed=s_idx * 31 + m_i * 5 + 2)
            spin_dir = -1.0 if m_mode == "manifest" else 1.0
            if armour_safe:
                frac_m = (m_i / float(max(1, n_motes - 1))) - 0.5
                base_deg = (180.0 if out_dir < 0 else 0.0) + frac_m * 158.0 + spin_dir * (norm_u - 0.5) * 32.0 + mb_tw * 5.0
                ang = math.radians(base_deg)
            else:
                ang = math.radians(m_i * (360.0 / n_motes) + spin_dir * norm_u * 145.0 + s_idx * 37.0 + mb_tw * 6.0)
            if m_mode == "manifest":
                rad_dist = ((28.0 + 56.0 * norm_u) + (m_i % 3) * 16.0) * sc
                dy_drift = -16.0 * norm_u * sc
            else:
                rad_dist = ((76.0 - 34.0 * norm_u) + (m_i % 3) * 16.0) * sc
                dy_drift = -20.0 * norm_u * sc
            mx = sx_b + math.cos(ang) * rad_dist + mbx * 2.4 * sc
            my = sy_b + math.sin(ang) * rad_dist * 0.88 + dy_drift + mby * 2.4 * sc
            m_col = mote_colors[m_i % len(mote_colors)]
            twinkle = 0.86 + 0.18 * mb_tw
            m_r = (6.0 + (m_i % 3) * 2.4) * sc * (0.78 + 0.34 * env) * twinkle
            if m_i % 3 == 0:
                pts = (
                    f"{mx:.1f},{my - m_r * 1.55:.1f} {mx + m_r * 0.78:.1f},{my:.1f} "
                    f"{mx:.1f},{my + m_r * 1.55:.1f} {mx - m_r * 0.78:.1f},{my:.1f}"
                )
                parts.append(
                    f'<polygon points="{pts}" fill="{GOLD_LIGHT}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="{2.0 * sc:.1f}" opacity="{_clamp01(0.95 * env * twinkle):.2f}"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{max(1.5, m_r):.1f}" '
                    f'fill="{m_col}" stroke="{AMBER_DEEP}" stroke-width="{1.6 * sc:.1f}" '
                    f'opacity="{_clamp01((0.90 - (m_i % 2) * 0.12) * env * twinkle):.2f}"/>'
                )

        parts.append(
            _star_burst(
                sx_b + (out_dir * 8.0 * sc if armour_safe else 0.0),
                sy_b,
                ((18.0 + 11.0 * env) if armour_safe else (21.0 + 13.0 * env)) * sc + 1.8 * brot * sc,
                fill=GOLD_LIGHT,
                rim=AMBER_DEEP,
                rot=norm_u * (56.0 if m_mode == "manifest" else 48.0) + s_idx * 22.0 + brot * 12.0,
                opacity=0.94 * env,
            )
        )

    parts.append("</g>")
    return "".join(parts)


def _extra_arm_target_pose(
    side: str,
    tier_idx: int,
    total_side_tiers: int,
    view: str,
    facing: int,
    weapon: Optional[str],
    ref_ul: float,
    ref_fl: float,
) -> Arm:
    """Build a balanced, zero-clipping canonical target Arm for a newly manifested celestial arm."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sd = -1 if side == "L" else 1
    frac = tier_idx / max(1.0, float(total_side_tiers - 1)) if total_side_tiers > 1 else 0.5
    wp = _normalize_weapon_prop(weapon)
    is_back = tier_idx >= 1
    hand_type = "fist" if wp else "open"

    if v == "side":
        is_far = (sd == fd) or is_back
        sign_fwd = float(sd * fd)
        u_des = _lerp(-38.0, 114.0, frac) if is_far else _lerp(-8.0, 108.0, frac)
        f_des = u_des + (22.0 if u_des < 50.0 else 14.0)
        dy_val = round(_clamp(6.0 - tier_idx * 8.5, -28.0, 18.0), 1)
        ha = round(fd * (18.0 if wp else 0.0), 1)
        return Arm(
            side,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * f_des, 2),
            ul=round(_clamp(ref_ul * (0.94 if is_far else 0.98), 140.0, 214.0), 1),
            fl=round(_clamp(ref_fl * (0.92 if is_far else 0.96), 136.0, 208.0), 1),
            hand=hand_type,
            hold=wp,
            hold_angle=ha,
            dy=dy_val,
            back=is_back,
        )

    if v == "3/4":
        is_far = (sd == fd) or is_back
        # Outward-opening celestial fan: keep high tiers angled away from mukuta/jata crown
        u_g = _lerp(32.0, 122.0, frac) + (6.0 if is_far else -4.0)
        f_g = _lerp(30.0, 128.0, frac) + (6.0 if is_far else -4.0)
        dy_val = round(_clamp(6.0 - tier_idx * 7.5, -26.0, 18.0), 1)
        ha = round(sd * (14.0 if wp else 0.0), 1)
        depth_sc = 0.92 if is_far else 0.98
        return Arm(
            side,
            upper=round(_clamp(u_g, 22.0, 134.0), 2),
            fore=round(_clamp(f_g, 18.0, 138.0), 2),
            ul=round(_clamp(ref_ul * depth_sc, 140.0, 212.0), 1),
            fl=round(_clamp(ref_fl * depth_sc, 136.0, 208.0), 1),
            hand=hand_type,
            hold=wp,
            hold_angle=ha,
            dy=dy_val,
            back=is_back,
        )

    # Front view: outward-opening symmetrical celestial fan (zero face/crown overlap or border clipping)
    u_g = _lerp(34.0, 122.0, frac)
    f_g = _lerp(28.0, 130.0, frac)
    dy_val = round(_clamp(6.0 - tier_idx * 7.0, -24.0, 16.0), 1)
    ha = round(sd * (12.0 if wp else 0.0), 1)
    return Arm(
        side,
        upper=round(_clamp(u_g, 22.0, 132.0), 2),
        fore=round(_clamp(f_g, 18.0, 138.0), 2),
        ul=round(_clamp(ref_ul * (0.96 - 0.02 * tier_idx), 140.0, 208.0), 1),
        fl=round(_clamp(ref_fl * (0.95 - 0.02 * tier_idx), 136.0, 204.0), 1),
        hand=hand_type,
        hold=wp,
        hold_angle=ha,
        dy=dy_val,
        back=is_back,
    )


def manifest_extra_arms(
    fig: Any,
    target_arm_count: int = 8,
    manifest_t: float = 1.0,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    shimmer: bool = True,
    view: Optional[str] = None,
    facing: Optional[int] = None,
    sw: Optional[float] = None,
    uid: Optional[str] = None,
    pauldron_clearance: float = 0.0,
) -> Any:
    """Dynamically spawn extra celestial arms (or smoothly retract surplus arms) on ANY character/deity.

    Supports `2 <-> 4 <-> 6 <-> 8 <-> 10+` smooth mid-animation arm count transitions:
    - Accepts either a `crayon_human.Figure` (or composite with `.main.arms`) — mutated in-place
      and returned with `.manifest_shimmer_svg` and `.manifest_info` populated — OR a `Sequence[Arm]`
      (returns the updated `List[Arm]`).
    - `manifest_t` in `0.0..1.0`:
      - `<= 0.02`: zero pop-in; keeps base arms only.
      - `0.02..0.98`: extra arm pairs emerge staggered outward from the shoulder sockets
        (short `ul`/`fl` growing to full length, weapons materializing cleanly at `local_t >= 0.45`,
        warm-gold shoulder shimmer motes radiating outward when `shimmer=True`).
      - `>= 0.98`: all `target_arm_count` arms fully manifested in balanced radial tiers.
    - If `target_arm_count < len(base_arms)`, smoothly retracts the surplus arms by `manifest_t`.
    """
    is_seq = isinstance(fig, (list, tuple))
    if is_seq:
        main_f = None
        base_arms = [_clone_arm(a) for a in fig]
        v = _norm_view(view or "front")
        fd = _norm_facing(1 if facing is None else facing)
        sw_val = _safe_float(sw, 140.0, 60.0, 280.0)
    else:
        main_f = getattr(fig, "main", fig)
        base_arms = [_clone_arm(a) for a in (getattr(main_f, "arms", []) or [])]
        v = _norm_view(view if view is not None else getattr(main_f, "view", "front"))
        fd = _norm_facing(facing if facing is not None else getattr(main_f, "facing", 1))
        sw_val = _safe_float(sw if sw is not None else getattr(main_f, "sw", 140.0), 140.0, 60.0, 280.0)

    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))
    tgt = _safe_int(target_arm_count, max(2, len(base_arms)), 1, 20)
    base_n = len(base_arms)
    arm_prof_m = _detect_armour_pauldron_profile(main_f, sw=sw_val) if main_f is not None else {}
    eff_pld = max(
        _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 120.0), 0.0, 120.0),
        float(arm_prof_m.get("pauldron_out_px", 0.0)) if arm_prof_m.get("has_pauldrons") else 0.0,
    )

    # Bidirectional: if target < base, smoothly retract surplus arms
    if tgt < base_n:
        new_arms = apply_arm_retraction(
            base_arms,
            retract_t=mt,
            target_arm_count=tgt,
            view=v,
            facing=fd,
        )
        shimmer_svg = ""
        if shimmer and 0.05 < mt < 0.95:
            shimmer_svg = arm_retraction_shimmer_svg(
                sw=sw_val,
                retract_t=mt,
                view=v,
                facing=fd,
                retracted_count=max(1, base_n - tgt),
                scale=1.0,
                uid=uid,
                mode="retract",
            )
        if is_seq:
            return new_arms
        if hasattr(main_f, "arms"):
            _sync_profile_delegate(main_f, new_arms)
        info = {
            "base_count": base_n,
            "target_count": tgt,
            "visible_count": len(new_arms),
            "spawned_count": 0,
            "manifest_t": round(mt, 4),
            "shimmer_svg": shimmer_svg,
        }
        for obj in (fig, main_f):
            setattr(obj, "manifest_shimmer_svg", shimmer_svg)
            setattr(obj, "manifest_info", info)
        return fig

    # Reference limb proportions from existing arms (or sensible defaults)
    ref_ul = sum(_safe_float(a.ul, 192.0, 80.0, 250.0) for a in base_arms) / max(1, base_n) if base_n else 192.0
    ref_fl = sum(_safe_float(a.fl, 188.0, 80.0, 250.0) for a in base_arms) / max(1, base_n) if base_n else 188.0

    # Mark base arms cleanly
    out_arms: List[Arm] = []
    for idx_b, a in enumerate(base_arms):
        c = _clone_arm(a)
        if isinstance(weapons, dict) and idx_b in weapons:
            c = _clone_arm(c, hold=_normalize_weapon_prop(weapons[idx_b]))
        c.manifest_t = 1.0  # type: ignore[attr-defined]
        c.retract_t = 0.0  # type: ignore[attr-defined]
        c.retract_opacity = 1.0  # type: ignore[attr-defined]
        c.is_manifesting = False  # type: ignore[attr-defined]
        c.is_extra_arm = False  # type: ignore[attr-defined]
        out_arms.append(c)

    extra_needed = max(0, tgt - base_n)
    spawned_count = 0

    if extra_needed > 0 and mt > 0.02:
        l_count = sum(1 for a in base_arms if a.sd < 0)
        r_count = sum(1 for a in base_arms if a.sd > 0)
        total_l = l_count + (extra_needed + (1 if l_count <= r_count else 0)) // 2
        total_r = r_count + (extra_needed + (1 if r_count < l_count else 0)) // 2
        n_pairs = max(1, (extra_needed + 1) // 2)

        for e_i in range(extra_needed):
            arm_idx = base_n + e_i
            pair_i = e_i // 2
            # Cascading inner-to-outer emergence wave so 2 -> 4 -> 6 -> 8 -> 10 unfurls pair-by-pair
            stagger_span = 0.44 if n_pairs > 1 else 0.0
            start_t = stagger_span * (pair_i / max(1.0, float(n_pairs - 1))) if n_pairs > 1 else 0.0
            win = max(0.32, 0.98 - stagger_span) if n_pairs > 1 else 0.98
            local_t = _clamp01((mt - start_t) / win)
            if local_t <= 0.03:
                continue

            if l_count <= r_count:
                side = "L"
                tier_i = l_count
                tot_side = max(1, total_l)
                l_count += 1
            else:
                side = "R"
                tier_i = r_count
                tot_side = max(1, total_r)
                r_count += 1

            # Resolve weapon for this newly spawned arm
            wp: Optional[str] = None
            if isinstance(weapons, dict):
                if arm_idx in weapons:
                    wp = weapons[arm_idx]
                elif e_i in weapons:
                    wp = weapons[e_i]
                else:
                    wp = _CELESTIAL_EXTRA_WEAPONS[e_i % len(_CELESTIAL_EXTRA_WEAPONS)]
            elif isinstance(weapons, (list, tuple)):
                if arm_idx < len(weapons):
                    wp = weapons[arm_idx]
                elif e_i < len(weapons):
                    wp = weapons[e_i]
                elif len(weapons) > 0:
                    wp = weapons[e_i % len(weapons)]
            else:
                wp = _CELESTIAL_EXTRA_WEAPONS[e_i % len(_CELESTIAL_EXTRA_WEAPONS)]

            target_arm = _extra_arm_target_pose(
                side=side,
                tier_idx=tier_i,
                total_side_tiers=tot_side,
                view=v,
                facing=fd,
                weapon=wp,
                ref_ul=ref_ul,
                ref_fl=ref_fl,
            )

            if local_t >= 0.98:
                target_arm.manifest_t = 1.0  # type: ignore[attr-defined]
                target_arm.retract_t = 0.0  # type: ignore[attr-defined]
                target_arm.retract_opacity = 1.0  # type: ignore[attr-defined]
                target_arm.is_manifesting = False  # type: ignore[attr-defined]
                target_arm.is_extra_arm = True  # type: ignore[attr-defined]
                out_arms.append(target_arm)
            else:
                # Smooth emergence from shoulder socket (reverse of tuck, staggered per side!)
                emerged = _tuck_arm_by_t(
                    target_arm,
                    1.0 - local_t,
                    dissolve_threshold=0.55,
                    stagger_idx=tier_i,
                    total_tucking=max(1, tot_side),
                    view=v,
                    facing=fd,
                    pauldron_clearance=eff_pld,
                )
                emerged.manifest_t = round(local_t, 4)  # type: ignore[attr-defined]
                emerged.is_manifesting = True  # type: ignore[attr-defined]
                emerged.is_retracting = False  # type: ignore[attr-defined]
                emerged.is_extra_arm = True  # type: ignore[attr-defined]
                out_arms.append(emerged)
            spawned_count += 1

    # Face/crown-clear tier separation pass on newly manifested arms across front, 3/4, and side
    if len(out_arms) >= 4:
        lo_u, hi_u = (-156.0, 156.0) if v == "side" else (18.0, 144.0)
        lo_f, hi_f = (-162.0, 162.0) if v == "side" else (14.0, 148.0)
        for idx_m in range(base_n, len(out_arms)):
            out_arms[idx_m] = _clear_head_crown_zone(
                out_arms[idx_m], view=v, facing=fd, sw=sw_val, lo_u=lo_u, hi_u=hi_u, lo_f=lo_f, hi_f=hi_f
            )

    shimmer_svg = ""
    if shimmer and extra_needed > 0 and 0.02 < mt < 0.98:
        shimmer_svg = arm_retraction_shimmer_svg(
            sw=sw_val,
            retract_t=mt,
            view=v,
            facing=fd,
            retracted_count=extra_needed,
            scale=1.0,
            uid=uid,
            mode="manifest",
            phase=mt,
            pauldron_offset=eff_pld,
            armour_profile=arm_prof_m if arm_prof_m else None,
        )

    if is_seq:
        return out_arms

    if hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, out_arms)
    info = {
        "base_count": base_n,
        "target_count": tgt,
        "visible_count": len(out_arms),
        "spawned_count": spawned_count,
        "manifest_t": round(mt, 4),
        "shimmer_svg": shimmer_svg,
    }
    for obj in (fig, main_f):
        setattr(obj, "manifest_shimmer_svg", shimmer_svg)
        setattr(obj, "manifest_info", info)
    return fig


def _chakra_spin_fx_svg(
    tip: Tuple[float, float],
    phase: float,
    scale: float = 1.0,
    view: str = "front",
) -> str:
    """Warm-crayon rotating Sudarshana Chakra aura rings & golden sparks at weapon tip."""
    tx, ty = tip
    u = _clamp01(phase)
    sc = max(0.35, _safe_float(scale, 1.0, 0.35, 2.5))
    rot = u * 360.0
    v = _norm_view(view)
    rx = (44.0 if v != "side" else 34.0) * sc
    ry = 44.0 * sc
    parts = [
        f'<g data-fx="per_arm_chakra_spin" data-view="{v}" pointer-events="none">',
        _rad_glow(
            tx, ty, 58.0 * sc, 58.0 * sc,
            [(0.0, CREAM_CORE, 0.72), (0.48, GOLD_SHIN, 0.42), (1.0, BURNT_ORANGE, 0.0)],
            prefix="chksp",
        ),
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{4.6 * sc:.1f}" '
        f'stroke-dasharray="{14.0 * sc:.1f} {8.0 * sc:.1f}" opacity="0.88"/>',
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx * 0.74:.1f}" ry="{ry * 0.74:.1f}" '
        f'fill="none" stroke="{VERMILION_CLAY}" stroke-width="{2.6 * sc:.1f}" '
        f'stroke-dasharray="{9.0 * sc:.1f} {7.0 * sc:.1f}" opacity="0.78"/>',
        _star_burst(tx, ty, 22.0 * sc, CREAM_CORE, GOLD_SHIN, rot=rot, opacity=0.88),
        "</g>",
    ]
    return "".join(parts)


def _shield_guard_fx_svg(
    tip: Tuple[float, float],
    phase: float,
    scale: float = 1.0,
    view: str = "front",
) -> str:
    """Subtle warm-gold ward arc framing a raised guard shield (`dhal`)."""
    tx, ty = tip
    u = _clamp01(phase)
    sc = max(0.35, _safe_float(scale, 1.0, 0.35, 2.5))
    pulse = 0.65 + 0.25 * math.sin(u * 2.0 * math.pi)
    v = _norm_view(view)
    rx = (48.0 if v != "side" else 28.0) * sc
    ry = 54.0 * sc
    return "".join([
        f'<g data-fx="per_arm_shield_guard" data-view="{v}" pointer-events="none">',
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="none" stroke="{GOLD_RETRACT}" stroke-width="{3.6 * sc:.1f}" '
        f'stroke-dasharray="{12.0 * sc:.1f} {8.0 * sc:.1f}" opacity="{0.66 * pulse:.2f}"/>',
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rx * 0.84:.1f}" ry="{ry * 0.84:.1f}" '
        f'fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{1.8 * sc:.1f}" opacity="{0.58 * pulse:.2f}"/>',
        "</g>",
    ])


def _pose_active_state_arm(
    cur_arm: Arm,
    state: str,
    local_u: float,
    view: str,
    facing: int,
    tier_idx: int = 0,
    side_total: int = 1,
) -> Tuple[Arm, str, str]:
    """Compute a crisp, silhouette-separated Arm pose for an active combat/stance state."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    wp_cat = mac.classify_weapon(cur_arm.hold) if cur_arm.hold else "unarmed"
    sign_fwd = float(cur_arm.sd * fd)
    tot_s = max(1, int(side_total))
    tier_frac = (tier_idx / float(tot_s - 1)) if tot_s > 1 else 0.5
    tier_c = tier_frac - 0.5  # [-0.5 .. +0.5]

    if state == "strike":
        if wp_cat == "discus":
            mv = "parry"
            posed = _animate_single_weapon_arm(cur_arm, move="parry", phase=local_u, view=v, facing=fd)
            # Elevate spinning chakra into a clean upper-outer halo lane
            if v == "side":
                u_s = _clamp(float(posed.upper) + sign_fwd * (18.0 + tier_c * 24.0), -152.0, 152.0)
                f_s = _clamp(float(posed.fore) + sign_fwd * (22.0 + tier_c * 20.0), -158.0, 158.0)
            else:
                u_s = _clamp(118.0 + tier_c * 22.0, 82.0, 148.0)
                f_s = _clamp(144.0 + tier_c * 16.0, 108.0, 166.0)
            posed = _clone_arm(
                posed,
                upper=round(u_s, 2),
                fore=round(f_s, 2),
                hold_angle=round((local_u * 360.0) % 360.0 - 180.0, 1),
            )
        else:
            if wp_cat == "blade":
                mv = "slash"
            elif wp_cat == "blunt_thunder":
                mv = "overhead_strike"
            else:
                mv = "thrust"
            posed = _animate_single_weapon_arm(cur_arm, move=mv, phase=local_u, view=v, facing=fd)
            # Stagger simultaneous strikes cleanly across elevation lanes
            if tot_s > 1:
                if v == "side":
                    u_s = _clamp(float(posed.upper) + sign_fwd * (tier_c * 26.0), -155.0, 155.0)
                    f_s = _clamp(float(posed.fore) + sign_fwd * (tier_c * 22.0), -160.0, 160.0)
                    dy_s = _clamp(float(posed.dy) - tier_c * 14.0, -34.0, 22.0)
                else:
                    u_s = _clamp(float(posed.upper) + tier_c * 30.0, 24.0, 150.0)
                    f_s = _clamp(float(posed.fore) + tier_c * 24.0, 18.0, 164.0)
                    dy_s = _clamp(float(posed.dy) - tier_c * 10.0, -32.0, 20.0)
                posed = _clone_arm(posed, upper=round(u_s, 2), fore=round(f_s, 2), dy=round(dy_s, 1))
    elif state == "parry":
        mv = "parry"
        posed = _animate_single_weapon_arm(cur_arm, move="parry", phase=local_u, view=v, facing=fd)
        # Distinct high-diagonal defensive arc angled cleanly away from face/crown
        if v == "side":
            u_p = _clamp(sign_fwd * (64.0 + tier_c * 16.0), -152.0, 152.0)
            f_p = _clamp(sign_fwd * (114.0 + tier_c * 14.0), -158.0, 158.0)
            ha_p = round(fd * 30.0, 1)
        else:
            u_p = _clamp(88.0 + tier_c * 22.0, 62.0, 136.0)
            f_p = _clamp(112.0 + tier_c * 18.0, 82.0, 148.0)
            ha_p = round(float(cur_arm.sd) * 18.0, 1)
        upd_p: Dict[str, Any] = {"upper": round(u_p, 2), "fore": round(f_p, 2), "hold_angle": ha_p}
        if wp_cat == "discus":
            upd_p["hold_angle"] = round((local_u * 360.0) % 360.0 - 180.0, 1)
        posed = _clone_arm(posed, **upd_p)
    elif state == "windup":
        mv = "slash" if wp_cat == "blade" else "thrust"
        # Coiled outer-rear anticipation hold clearly readable behind shoulder/torso
        coil_u = 0.12 + 0.06 * math.sin(local_u * math.pi)
        posed = _animate_single_weapon_arm(cur_arm, move=mv, phase=coil_u, view=v, facing=fd)
        if v == "side":
            u_w = _clamp(-sign_fwd * (62.0 + tier_frac * 26.0), -148.0, 148.0)
            f_w = _clamp(u_w - sign_fwd * 24.0, -154.0, 154.0)
            ha_w = round(-fd * 24.0, 1)
            posed = _clone_arm(posed, upper=round(u_w, 2), fore=round(f_w, 2), hold_angle=ha_w)
        else:
            u_w = _clamp(68.0 + tier_c * 24.0, 40.0, 126.0)
            f_w = _clamp(34.0 + tier_c * 18.0, 16.0, 82.0)
            posed = _clone_arm(posed, upper=round(u_w, 2), fore=round(f_w, 2))
    elif state == "guard":
        mv = "guard"
        sway = 2.0 * math.sin(local_u * 2.0 * math.pi)
        if _is_shield_weapon(cur_arm.hold):
            if v == "side":
                u_g = 24.0 + sway + tier_c * 8.0
                f_g = 62.0 + sway * 0.6 + tier_c * 8.0
                posed = _clone_arm(
                    cur_arm,
                    upper=round(sign_fwd * u_g, 2),
                    fore=round(sign_fwd * f_g, 2),
                    ul=round(_clamp(cur_arm.ul * 0.96, 144.0, 214.0), 1),
                    fl=round(_clamp(cur_arm.fl * 0.94, 140.0, 210.0), 1),
                    hand="fist",
                    hold_angle=round(fd * 6.0, 1),
                    back=False,
                )
            elif v == "3/4":
                posed = _clone_arm(
                    cur_arm,
                    upper=round(_clamp(42.0 + sway + tier_c * 10.0, 24.0, 118.0), 2),
                    fore=round(_clamp(80.0 + sway * 0.6 + tier_c * 8.0, 22.0, 136.0), 2),
                    hand="fist",
                    hold_angle=round(fd * 8.0, 1),
                    back=False,
                )
            else:
                posed = _clone_arm(
                    cur_arm,
                    upper=round(_clamp(40.0 + sway + tier_c * 10.0, 22.0, 118.0), 2),
                    fore=round(_clamp(74.0 + sway * 0.6 + tier_c * 8.0, 18.0, 132.0), 2),
                    hand="fist",
                    hold_angle=0.0,
                    back=False,
                )
        else:
            if v == "side":
                # Keep non-shield guard props (shankha, padma, etc.) cleanly clear of horizontal thrust lane
                u_g = 114.0 + sway + tier_c * 12.0 if tier_c >= 0.0 else -34.0 + sway + tier_c * 10.0
                f_g = (138.0 if u_g > 0 else -12.0) + sway * 0.6
                posed = _clone_arm(
                    cur_arm,
                    upper=round(_clamp(sign_fwd * u_g, -158.0, 158.0), 2),
                    fore=round(_clamp(sign_fwd * f_g, -162.0, 162.0), 2),
                )
            else:
                posed = _clone_arm(
                    cur_arm,
                    upper=round(_clamp(float(cur_arm.upper) + sway + tier_c * 14.0, 22.0, 152.0), 2),
                    fore=round(_clamp(float(cur_arm.fore) + sway * 0.7 + tier_c * 12.0, 16.0, 162.0), 2),
                )
    else:  # idle
        mv = "idle"
        breath = 1.5 * math.sin(local_u * 2.0 * math.pi)
        posed = _clone_arm(
            cur_arm,
            upper=round(_clamp(float(cur_arm.upper) + breath, -168.0, 168.0), 2),
            fore=round(_clamp(float(cur_arm.fore) + breath * 0.6, -168.0, 168.0), 2),
        )
    return posed, mv, wp_cat


def _build_per_arm_fx_svg(
    posed: Arm,
    state: str,
    mv: str,
    wp_cat: str,
    local_u: float,
    sw: float,
    view: str,
    facing: int,
    fx_scale_mult: float = 1.0,
) -> str:
    """Build restrained, tip-accurate warm-crayon VFX for one active directed arm."""
    rt_cur = _safe_float(getattr(posed, "retract_t", 0.0), 0.0, 0.0, 1.0)
    if rt_cur >= 0.20:
        return ""
    sc_m = _clamp(_safe_float(fx_scale_mult, 1.0, 0.50, 1.15), 0.50, 1.15)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    fk = mac.compute_weapon_tip_world(posed, sw=sw, view=v, facing=fd)
    if wp_cat == "discus" and state in ("strike", "parry"):
        return _chakra_spin_fx_svg(fk["tip"], phase=local_u, scale=0.80 * sc_m, view=v)
    if state == "strike":
        return _selective_motion_trail_svg(
            move=mv,
            wrist=fk["wrist"],
            tip=fk["tip"],
            tip_ang=fk["tip_angle"],
            phase=local_u,
            facing=fd,
            scale=0.80 * sc_m,
            view=v,
        )
    if state == "parry":
        return _selective_motion_trail_svg(
            move="parry",
            wrist=fk["wrist"],
            tip=fk["tip"],
            tip_ang=fk["tip_angle"],
            phase=local_u,
            facing=fd,
            scale=0.72 * sc_m,
            view=v,
        )
    if state == "windup":
        return _selective_motion_trail_svg(
            move="thrust",
            wrist=fk["wrist"],
            tip=fk["tip"],
            tip_ang=fk["tip_angle"],
            phase=0.14,
            facing=fd,
            scale=0.68 * sc_m,
            view=v,
        )
    if state == "guard" and _is_shield_weapon(posed.hold):
        return _shield_guard_fx_svg(fk["tip"], phase=local_u, scale=0.82 * sc_m, view=v)
    return ""


def _pose_arm_for_directive(
    arm: Arm,
    spec: Dict[str, Any],
    global_phase: float,
    view: str,
    facing: int,
    sw: float,
    include_fx: bool,
    tier_idx: int = 0,
    side_total: int = 1,
    stagger_idx: int = 0,
    total_tucking: int = 1,
    fx_scale_mult: float = 1.0,
    pauldron_clearance: float = 0.0,
) -> Tuple[Optional[Arm], str, Dict[str, Any]]:
    """Apply a single declarative directive dict to one Arm.

    Returns `(posed_arm_or_None, fx_svg_fragment, telemetry_dict)`.
    Supports optional `prev_state` + `transition_t` (`0.0..1.0`) for smooth cubic state blending,
    staggered per-side silhouette lanes, scaled mid-retraction weapon dissolve, and NaN/Inf safety.
    """
    v = _norm_view(view)
    fd = _norm_facing(facing)

    raw_state = str(spec.get("state") or "idle").strip().lower().replace("-", "_").replace(" ", "_")
    state = raw_state if raw_state in PER_ARM_STATES else "idle"

    # Weapon override (if key explicitly present in spec)
    cur_arm = _clone_arm(arm)
    if "weapon" in spec:
        wp = _normalize_weapon_prop(spec.get("weapon"))
        cur_arm = _clone_arm(
            cur_arm,
            hold=wp,
            hand=("fist" if wp else "open"),
            hold_angle=(float(cur_arm.hold_angle) if wp else 0.0),
        )
        cur_arm.dissolving_weapon = None  # type: ignore[attr-defined]

    # Local phase with speed_mult and phase_offset (NaN/Inf safe)
    p_off = _safe_float(spec.get("phase_offset"), 0.0)
    spd = _safe_float(spec.get("speed_mult"), 1.0, 0.1, 6.0)
    u_g = _clamp01(_safe_float(global_phase, 0.5, 0.0, 1.0))
    if abs(spd - 1.0) < 1e-6 and abs(p_off) < 1e-6:
        local_u = u_g
    else:
        local_u = (u_g * spd + p_off) % 1.0

    # Explicit angle overrides (angle_deg is alias for shoulder_deg) + wrist/weapon orientation offsets
    has_sh = ("shoulder_deg" in spec and spec["shoulder_deg"] is not None) or (
        "angle_deg" in spec and spec["angle_deg"] is not None
    )
    has_el = "elbow_deg" in spec and spec["elbow_deg"] is not None
    sh_override = _safe_float(
        spec.get("shoulder_deg", spec.get("angle_deg")),
        float(cur_arm.upper),
        -175.0,
        175.0,
    )
    el_override = _safe_float(spec.get("elbow_deg"), float(cur_arm.fore), -175.0, 175.0)
    has_hold_abs = "hold_angle" in spec and spec["hold_angle"] is not None
    hold_abs = _safe_float(spec.get("hold_angle"), float(cur_arm.hold_angle), -180.0, 180.0)
    wrist_off = (
        _safe_float(spec.get("wrist_angle_deg"), 0.0, -180.0, 180.0)
        + _safe_float(spec.get("weapon_angle_offset"), 0.0, -180.0, 180.0)
        + _safe_float(spec.get("hold_angle_offset"), 0.0, -180.0, 180.0)
    )
    has_hold_dx = "hold_dx" in spec and spec["hold_dx"] is not None
    has_hold_dy = "hold_dy" in spec and spec["hold_dy"] is not None
    hold_dx_val = _safe_float(spec.get("hold_dx"), float(cur_arm.hold_dx), -60.0, 60.0)
    hold_dy_val = _safe_float(spec.get("hold_dy"), float(cur_arm.hold_dy), -60.0, 60.0)

    def _apply_wrist_weapon_offsets(arm_in: Arm) -> Arm:
        upd_w: Dict[str, Any] = {}
        if has_hold_abs:
            upd_w["hold_angle"] = round(_clamp(hold_abs + wrist_off, -180.0, 180.0), 1)
        elif abs(wrist_off) > 1e-4:
            upd_w["hold_angle"] = round(_clamp(float(arm_in.hold_angle) + wrist_off, -180.0, 180.0), 1)
        if has_hold_dx:
            upd_w["hold_dx"] = round(hold_dx_val, 1)
        if has_hold_dy:
            upd_w["hold_dy"] = round(hold_dy_val, 1)
        return _clone_arm(arm_in, **upd_w) if upd_w else arm_in

    raw_prev = spec.get("prev_state")
    prev_st = (
        str(raw_prev).strip().lower().replace("-", "_").replace(" ", "_")
        if raw_prev is not None
        else ""
    )
    has_tr = prev_st in PER_ARM_STATES and prev_st != state and "transition_t" in spec and spec["transition_t"] is not None
    tr_u = _smoothstep(_safe_float(spec.get("transition_t"), 1.0, 0.0, 1.0)) if has_tr else 1.0

    # Retraction / manifestation state handling (supports smooth prev_state -> retracted/manifesting blending)
    if state == "retracted":
        if "retract_t" in spec and spec["retract_t"] is not None:
            rt = _clamp01(_safe_float(spec.get("retract_t"), 1.0, 0.0, 1.0))
        elif has_tr and prev_st in ("strike", "parry", "guard", "windup", "idle"):
            rt = _clamp01(tr_u)
            cur_arm, _, _ = _pose_active_state_arm(
                cur_arm, state=prev_st, local_u=local_u, view=v, facing=fd,
                tier_idx=tier_idx, side_total=side_total,
            )
        elif has_tr and prev_st == "manifesting":
            rt = _clamp01(_lerp(0.45, 1.0, tr_u))
        else:
            rt = 1.0
        cur_arm = _apply_wrist_weapon_offsets(cur_arm)
        if rt >= 0.95:
            return None, "", {"state": "retracted", "retract_t": round(rt, 4), "visible": False, "weapon": None}
        if rt <= 0.02:
            cur_arm.retract_t = 0.0  # type: ignore[attr-defined]
            cur_arm.retract_opacity = 1.0  # type: ignore[attr-defined]
            cur_arm.is_retracting = False  # type: ignore[attr-defined]
            cur_arm.dissolving_weapon = None  # type: ignore[attr-defined]
            return cur_arm, "", {
                "state": "retracted",
                "retract_t": round(rt, 4),
                "visible": True,
                "weapon": cur_arm.hold,
                "hold_angle": round(float(cur_arm.hold_angle), 1),
                "has_explicit_angle": has_sh or has_el,
            }
        tucked = _tuck_arm_by_t(cur_arm, rt, stagger_idx=stagger_idx, total_tucking=total_tucking, view=v, facing=fd, pauldron_clearance=pauldron_clearance)
        return tucked, "", {
            "state": "retracted",
            "retract_t": round(rt, 4),
            "visible": True,
            "weapon": tucked.hold,
            "hold_angle": round(float(tucked.hold_angle), 1),
            "dissolving_weapon": getattr(tucked, "dissolving_weapon", None),
            "weapon_scale": getattr(tucked, "dissolve_weapon_scale", 1.0),
            "has_explicit_angle": has_sh or has_el,
        }

    if state == "manifesting":
        if "manifest_t" in spec and spec["manifest_t"] is not None:
            mt = _clamp01(_safe_float(spec.get("manifest_t"), 0.5, 0.0, 1.0))
            rt_eff = 1.0 - mt
        elif "retract_t" in spec and spec["retract_t"] is not None:
            rt_eff = _clamp01(_safe_float(spec.get("retract_t"), 0.45, 0.0, 1.0))
            mt = 1.0 - rt_eff
        elif has_tr and prev_st == "retracted":
            mt = _clamp01(tr_u)
            rt_eff = 1.0 - mt
        elif has_tr and prev_st in ("strike", "parry", "guard", "windup", "idle"):
            mt = _clamp01(_lerp(1.0, 0.55, tr_u))
            rt_eff = 1.0 - mt
            cur_arm, _, _ = _pose_active_state_arm(
                cur_arm, state=prev_st, local_u=local_u, view=v, facing=fd,
                tier_idx=tier_idx, side_total=side_total,
            )
        else:
            rt_eff = 0.45
            mt = 0.55
        if mt <= 0.05:
            return None, "", {"state": "manifesting", "manifest_t": round(mt, 4), "retract_t": round(rt_eff, 4), "visible": False, "weapon": None}
        sign_fwd_m = float(cur_arm.sd * fd)
        if has_sh:
            cur_arm = _clone_arm(cur_arm, upper=round(sign_fwd_m * sh_override if v == "side" else sh_override, 2))
        if has_el:
            cur_arm = _clone_arm(cur_arm, fore=round(sign_fwd_m * el_override if v == "side" else el_override, 2))
        cur_arm = _apply_wrist_weapon_offsets(cur_arm)
        if mt >= 0.95:
            cur_arm.manifest_t = 1.0  # type: ignore[attr-defined]
            cur_arm.retract_t = 0.0  # type: ignore[attr-defined]
            cur_arm.retract_opacity = 1.0  # type: ignore[attr-defined]
            cur_arm.is_manifesting = False  # type: ignore[attr-defined]
            cur_arm.dissolving_weapon = None  # type: ignore[attr-defined]
            return cur_arm, "", {
                "state": "manifesting",
                "manifest_t": 1.0,
                "retract_t": 0.0,
                "visible": True,
                "weapon": cur_arm.hold,
                "hold_angle": round(float(cur_arm.hold_angle), 1),
                "has_explicit_angle": has_sh or has_el,
            }
        emerged = _tuck_arm_by_t(
            cur_arm,
            rt_eff,
            dissolve_threshold=0.55,
            stagger_idx=stagger_idx,
            total_tucking=total_tucking,
            view=v,
            facing=fd,
            pauldron_clearance=pauldron_clearance,
        )
        emerged.manifest_t = round(mt, 4)  # type: ignore[attr-defined]
        emerged.is_manifesting = True  # type: ignore[attr-defined]
        emerged.is_retracting = False  # type: ignore[attr-defined]
        return emerged, "", {
            "state": "manifesting",
            "manifest_t": round(mt, 4),
            "retract_t": round(rt_eff, 4),
            "visible": True,
            "weapon": emerged.hold,
            "hold_angle": round(float(emerged.hold_angle), 1),
            "dissolving_weapon": getattr(emerged, "dissolving_weapon", None),
            "weapon_scale": getattr(emerged, "dissolve_weapon_scale", 1.0),
            "has_explicit_angle": has_sh or has_el,
        }

    # Active combat / stance states: strike, parry, guard, windup, idle
    sign_fwd = float(cur_arm.sd * fd)
    posed, mv, wp_cat = _pose_active_state_arm(
        cur_arm,
        state=state,
        local_u=local_u,
        view=v,
        facing=fd,
        tier_idx=tier_idx,
        side_total=side_total,
    )

    # Optional smooth cubic state blending when prev_state + transition_t are provided
    tr_retract_from_prev: Optional[float] = None
    if has_tr:
        if prev_st in ("strike", "parry", "guard", "windup", "idle") and tr_u < 0.999:
            prev_arm, _, _ = _pose_active_state_arm(
                cur_arm,
                state=prev_st,
                local_u=local_u,
                view=v,
                facing=fd,
                tier_idx=tier_idx,
                side_total=side_total,
            )
            posed = _clone_arm(
                posed,
                upper=round(_lerp(float(prev_arm.upper), float(posed.upper), tr_u), 2),
                fore=round(_lerp(float(prev_arm.fore), float(posed.fore), tr_u), 2),
                ul=round(_lerp(float(prev_arm.ul), float(posed.ul), tr_u), 1),
                fl=round(_lerp(float(prev_arm.fl), float(posed.fl), tr_u), 1),
                dy=round(_lerp(float(prev_arm.dy), float(posed.dy), tr_u), 1),
                hold_angle=round(_lerp(float(prev_arm.hold_angle), float(posed.hold_angle), tr_u), 1),
            )
        elif prev_st == "retracted":
            tr_retract_from_prev = _clamp01(1.0 - tr_u)
        elif prev_st == "manifesting":
            tr_retract_from_prev = _clamp01(0.45 * (1.0 - tr_u))

    # Apply explicit shoulder_deg / angle_deg / elbow_deg overrides + wrist/weapon angle offsets
    if has_sh or has_el:
        upd_ang: Dict[str, Any] = {}
        if has_sh:
            upd_ang["upper"] = round(sign_fwd * sh_override if v == "side" else sh_override, 2)
        if has_el:
            upd_ang["fore"] = round(sign_fwd * el_override if v == "side" else el_override, 2)
        posed = _clone_arm(posed, **upd_ang)
    posed = _apply_wrist_weapon_offsets(posed)

    # Preserve pre-existing mid-manifestation / mid-retraction state (e.g. from manifest_extra_arms)
    # when caller did not explicitly override retract_t or active combat state
    existing_rt = _clamp01(_safe_float(getattr(cur_arm, "retract_t", 0.0), 0.0, 0.0, 1.0))
    has_explicit_rt = "retract_t" in spec and spec["retract_t"] is not None
    if not has_explicit_rt and tr_retract_from_prev is not None:
        rt_opt = tr_retract_from_prev
        if rt_opt >= 0.95:
            return None, "", {"state": state, "prev_state": prev_st, "retract_t": round(rt_opt, 4), "visible": False, "weapon": None}
        if rt_opt > 0.02:
            posed = _tuck_arm_by_t(posed, rt_opt, dissolve_threshold=0.55, stagger_idx=stagger_idx, total_tucking=total_tucking, view=v, facing=fd, pauldron_clearance=pauldron_clearance)
            posed.manifest_t = round(1.0 - rt_opt, 4)  # type: ignore[attr-defined]
            posed.is_manifesting = True  # type: ignore[attr-defined]
            posed.is_retracting = False  # type: ignore[attr-defined]
        else:
            posed.retract_t = 0.0  # type: ignore[attr-defined]
            posed.retract_opacity = 1.0  # type: ignore[attr-defined]
            posed.is_retracting = False  # type: ignore[attr-defined]
            posed.dissolving_weapon = None  # type: ignore[attr-defined]
    elif not has_explicit_rt and state == "idle" and existing_rt > 0.02:
        posed = _clone_arm(cur_arm)
        rt_opt = existing_rt
    else:
        rt_opt = _clamp01(_safe_float(spec.get("retract_t"), 0.0, 0.0, 1.0))
        if rt_opt >= 0.95:
            return None, "", {"state": state, "retract_t": round(rt_opt, 4), "visible": False, "weapon": None}
        if rt_opt > 0.02:
            posed = _tuck_arm_by_t(posed, rt_opt, stagger_idx=stagger_idx, total_tucking=total_tucking, view=v, facing=fd, pauldron_clearance=pauldron_clearance)
        else:
            posed.retract_t = 0.0  # type: ignore[attr-defined]
            posed.retract_opacity = 1.0  # type: ignore[attr-defined]
            posed.is_retracting = False  # type: ignore[attr-defined]
            posed.dissolving_weapon = None  # type: ignore[attr-defined]

    fx_frag = ""
    if include_fx and rt_opt < 0.20:
        fx_frag = _build_per_arm_fx_svg(
            posed=posed,
            state=state,
            mv=mv,
            wp_cat=wp_cat,
            local_u=local_u,
            sw=sw,
            view=v,
            facing=fd,
            fx_scale_mult=fx_scale_mult,
        )

    return posed, fx_frag, {
        "state": state,
        "move": mv,
        "weapon_cat": wp_cat,
        "local_phase": round(local_u, 4),
        "retract_t": round(rt_opt, 4),
        "visible": True,
        "weapon": posed.hold,
        "hold_angle": round(float(posed.hold_angle), 1),
        "has_explicit_angle": has_sh or has_el,
        "dissolving_weapon": getattr(posed, "dissolving_weapon", None),
    }


def _clear_head_crown_zone(
    arm: Arm,
    view: str,
    facing: int,
    sw: float,
    lo_u: float,
    hi_u: float,
    lo_f: float,
    hi_f: float,
    pauldron_clearance: float = 0.0,
) -> Arm:
    """Nudge an arm and its held weapon cleanly outside the deity's face & mukuta/jata crown corridor."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    # Expanded face + mukuta/jata crown exclusion corridor in Figure design space
    # (head center = 540, 745; tall mukuta/jata crown top ~ 355; chin/neck ~ 925)
    if v == "side":
        x_lo_face = DESIGN_HEAD_X - (132.0 if fd > 0 else 172.0)
        x_hi_face = DESIGN_HEAD_X + (172.0 if fd > 0 else 132.0)
        x_lo_crown, x_hi_crown = x_lo_face - 12.0, x_hi_face + 12.0
    else:
        x_lo_face = DESIGN_HEAD_X - 166.0
        x_hi_face = DESIGN_HEAD_X + 166.0
        x_lo_crown = DESIGN_HEAD_X - 196.0
        x_hi_crown = DESIGN_HEAD_X + 196.0
    y_crown_lo, y_crown_hi = 355.0, 765.0
    y_face_lo, y_face_hi = 765.0, 930.0

    cur = arm
    for _ in range(6):
        _, elbow, wrist = mac._arm_joints_for_view(cur, sw=sw, view=v, facing=fd)
        fk = mac.compute_weapon_tip_world(cur, sw=sw, view=v, facing=fd)
        wx, wy = wrist
        tx, ty = fk["tip"]
        mx, my = (wx + tx) * 0.5, (wy + ty) * 0.5
        pts = (elbow, (wx, wy), (mx, my), (tx, ty))
        pld_clr = _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 120.0), 0.0, 120.0)
        chest_half = (sw * 0.78 + pld_clr * 0.25) if (pld_clr > 4.0 and v != "side" and not _is_shield_weapon(cur.hold)) else 0.0
        in_zone = any(
            (x_lo_crown <= px <= x_hi_crown and y_crown_lo <= py <= y_crown_hi)
            or (x_lo_face <= px <= x_hi_face and y_face_lo <= py <= y_face_hi)
            or (chest_half > 0.0 and (DESIGN_HEAD_X - chest_half) <= px <= (DESIGN_HEAD_X + chest_half) and 930.0 <= py <= 1135.0)
            for px, py in pts
        )
        if not in_zone:
            break
        if v == "side":
            sign_fwd = float(cur.sd * fd)
            is_fwd = (tx - DESIGN_HEAD_X) * fd >= -10.0
            dir_s = sign_fwd if is_fwd else -sign_fwd
            new_u = _clamp(float(cur.upper) - dir_s * 11.5, lo_u, hi_u)
            new_f = _clamp(float(cur.fore) - dir_s * 13.5, lo_f, hi_f)
            new_ha = _clamp(float(cur.hold_angle) + (fd * 11.0 if is_fwd else -fd * 11.0), -85.0, 85.0)
        else:
            # Open arm outward away from head/mukuta/jata while preserving radial tier poise
            new_u = _clamp(float(cur.upper) - 12.0, lo_u, hi_u)
            new_f = _clamp(float(cur.fore) - 16.0, lo_f, hi_f)
            new_ha = _clamp(float(cur.hold_angle) + float(cur.sd) * 10.0, -85.0, 85.0)
        cur = _clone_arm(cur, upper=round(new_u, 2), fore=round(new_f, 2), hold_angle=round(new_ha, 1))
    return cur


def _deoverlap_per_arm_silhouettes(
    entries: List[Dict[str, Any]],
    view: str,
    facing: int,
    sw: float = 140.0,
    pauldron_clearance: float = 0.0,
) -> None:
    """Deterministic multi-stage silhouette clearance pass across `front`, `3/4`, and `side` views:
      1. Face & mukuta/jata crown exclusion corridor clearance (including retracting/manifesting arms).
      2. Per-side angular lane repulsion for crisp staggered limb silhouettes across 2..10+ arms.
      3. Global 2D world-space wrist, midpoint, and weapon-tip repulsion so held weapons never stack.
      4. Final face & crown corridor verification.

    Only adjusts visible arms without explicit user angle overrides.
    """
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sw_val = _safe_float(sw, 140.0, 60.0, 280.0)
    min_sep_same = 28.0 if v == "front" else (26.0 if v == "3/4" else 24.0)
    min_sep_cross = 20.0 if v != "side" else 18.0
    lo_u, hi_u = (-156.0, 156.0) if v == "side" else (16.0, 148.0)
    lo_f, hi_f = (-162.0, 162.0) if v == "side" else (12.0, 156.0)

    adjustable = [
        e for e in entries
        if e["arm"] is not None
        and not e["telem"].get("has_explicit_angle", False)
        and _safe_float(getattr(e["arm"], "retract_t", 0.0), 0.0, 0.0, 1.0) < 0.20
    ]
    retracting_visible = [
        e for e in entries
        if e["arm"] is not None
        and not e["telem"].get("has_explicit_angle", False)
        and _safe_float(getattr(e["arm"], "retract_t", 0.0), 0.0, 0.0, 1.0) >= 0.20
    ]

    # Stage 1: Initial face & crown corridor clearance (both active and mid-retraction/manifesting arms)
    for e in adjustable:
        e["arm"] = _clear_head_crown_zone(e["arm"], view=v, facing=fd, sw=sw_val, lo_u=lo_u, hi_u=hi_u, lo_f=lo_f, hi_f=hi_f, pauldron_clearance=pauldron_clearance)
    for e in retracting_visible:
        e["arm"] = _clear_head_crown_zone(e["arm"], view=v, facing=fd, sw=sw_val, lo_u=lo_u, hi_u=hi_u, lo_f=lo_f, hi_f=hi_f, pauldron_clearance=pauldron_clearance)

    # Stage 2: Per-side angular lane repulsion (crisp non-overlapping tiers for 2..10+ arms)
    for side_sign in (-1, 1):
        side_items = [e for e in adjustable if e["arm"].sd == side_sign]
        if len(side_items) < 2:
            continue

        for _ in range(6):
            side_items.sort(key=lambda it: float(it["arm"].upper))
            moved = False
            for j in range(len(side_items) - 1):
                a_lo = side_items[j]["arm"]
                a_hi = side_items[j + 1]["arm"]
                same_layer = bool(getattr(a_lo, "back", False)) == bool(getattr(a_hi, "back", False))
                req_sep = min_sep_same if same_layer else min_sep_cross
                gap = float(a_hi.upper) - float(a_lo.upper)
                if gap < req_sep:
                    push = (req_sep - gap) * 0.56
                    new_u_lo = _clamp(float(a_lo.upper) - push, lo_u, hi_u)
                    new_u_hi = _clamp(float(a_hi.upper) + push, lo_u, hi_u)
                    du_lo = new_u_lo - float(a_lo.upper)
                    du_hi = new_u_hi - float(a_hi.upper)
                    side_items[j]["arm"] = _clone_arm(
                        a_lo,
                        upper=round(new_u_lo, 2),
                        fore=round(_clamp(float(a_lo.fore) + du_lo * 0.78, lo_f, hi_f), 2),
                    )
                    side_items[j + 1]["arm"] = _clone_arm(
                        a_hi,
                        upper=round(new_u_hi, 2),
                        fore=round(_clamp(float(a_hi.fore) + du_hi * 0.78, lo_f, hi_f), 2),
                    )
                    moved = True
            if not moved:
                break

    # Stage 3: Global 2D world-space wrist, midpoint, & weapon-tip repulsion
    min_tip_dist = 152.0 if v != "side" else 142.0
    min_wrist_dist = 96.0 if v != "side" else (96.0 if len(adjustable) >= 6 else 88.0)
    if len(adjustable) >= 2:
        for _ in range(6):
            tips = []
            for e in adjustable:
                fk = mac.compute_weapon_tip_world(e["arm"], sw=sw_val, view=v, facing=fd)
                wx, wy = fk["wrist"]
                tx, ty = fk["tip"]
                tips.append((wx, wy, tx, ty, (wx + tx) * 0.5, (wy + ty) * 0.5))
            any_pushed = False
            for i in range(len(adjustable)):
                for j in range(i + 1, len(adjustable)):
                    ai = adjustable[i]["arm"]
                    aj = adjustable[j]["arm"]
                    if v != "side" and ai.sd != aj.sd:
                        continue
                    wi_x, wi_y, ti_x, ti_y, mi_x, mi_y = tips[i]
                    wj_x, wj_y, tj_x, tj_y, mj_x, mj_y = tips[j]
                    d_wrist = math.hypot(wj_x - wi_x, wj_y - wi_y)
                    d_tip = math.hypot(tj_x - ti_x, tj_y - ti_y)
                    d_mid = math.hypot(mj_x - mi_x, mj_y - mi_y)
                    tip_short = max(0.0, (min_tip_dist - min(d_tip, d_mid)) / min_tip_dist)
                    wrist_short = max(0.0, (min_wrist_dist - d_wrist) / min_wrist_dist)
                    sev = max(tip_short, wrist_short)
                    if sev > 0.0:
                        severity = _clamp(sev, 0.18, 1.0)
                        delta_deg = 14.5 * severity
                        if ti_y <= tj_y:
                            hi_e, lo_e = adjustable[i], adjustable[j]
                        else:
                            hi_e, lo_e = adjustable[j], adjustable[i]
                        for target_e, dir_up in ((hi_e, 1.0), (lo_e, -1.0)):
                            a_cur = target_e["arm"]
                            sgn = float(a_cur.sd * fd) if v == "side" else 1.0
                            nu = _clamp(float(a_cur.upper) + sgn * dir_up * delta_deg, lo_u, hi_u)
                            nf = _clamp(float(a_cur.fore) + sgn * dir_up * delta_deg * 0.92, lo_f, hi_f)
                            ndy = _clamp(float(a_cur.dy) - dir_up * 4.0 * severity, -32.0, 22.0)
                            target_e["arm"] = _clone_arm(a_cur, upper=round(nu, 2), fore=round(nf, 2), dy=round(ndy, 1))
                        any_pushed = True
            if not any_pushed:
                break

    # Stage 3b: Per-side shoulder-socket vertical tier stagger (zero shoulder/pauldron overlap)
    pld_clr_val = _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 120.0), 0.0, 120.0)
    min_dy_gap = 7.0 if pld_clr_val > 4.0 else 5.5
    for side_sign in (-1, 1):
        side_vis = [e for e in entries if e["arm"] is not None and e["arm"].sd == side_sign]
        if len(side_vis) < 2:
            continue
        side_vis.sort(key=lambda it: (-float(it["arm"].upper), float(it["arm"].dy)))
        n_sv = len(side_vis)
        span_max = min(54.0, (n_sv - 1) * min_dy_gap)
        step_dy = span_max / float(max(1, n_sv - 1))
        base_top = -min(28.0, span_max * 0.55)
        for k_s, it in enumerate(side_vis):
            a_s = it["arm"]
            target_dy = _clamp(base_top + k_s * step_dy, -32.0, 22.0)
            if abs(float(a_s.dy) - target_dy) > 0.5:
                it["arm"] = _clone_arm(a_s, dy=round(target_dy, 1))

    # Stage 4: Final face, mukuta/jata crown & chest filigree corridor verification
    for e in adjustable:
        e["arm"] = _clear_head_crown_zone(e["arm"], view=v, facing=fd, sw=sw_val, lo_u=lo_u, hi_u=hi_u, lo_f=lo_f, hi_f=hi_f, pauldron_clearance=pauldron_clearance)


def apply_per_arm_directives(
    arms_or_fig: Any,
    directives: Optional[Union[Dict[Any, Dict[str, Any]], Sequence[Optional[Dict[str, Any]]]]] = None,
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    sw: float = 140.0,
    include_fx: bool = True,
    shimmer: bool = True,
    uid: Optional[str] = None,
    pauldron_clearance: float = 0.0,
    armour_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Declarative independent per-arm control for every arm index `0..N-1`.

    Accepts either a `Sequence[Arm]` OR a `crayon_human.Figure` (mutating `.arms` in-place).
    Each arm index in `directives` accepts a dict with any subset of:
      - `state`: `"strike"`, `"parry"`, `"guard"`, `"windup"`, `"idle"`, `"retracted"`, `"manifesting"`
      - `prev_state`, `transition_t`: optional smooth cubic state blending (`0.0..1.0`)
      - `angle_deg` / `shoulder_deg`, `elbow_deg`
      - `phase_offset`, `speed_mult`
      - `weapon` (e.g. `"dhal"`, `"trishula"`, `"khadga"`, `"chakra"`, `"gada"`, `"padma"`, `None`)
      - `retract_t` (`0.0` visible .. `1.0` retracted), `manifest_t` (`0.0` hidden .. `1.0` manifested)
    """
    is_seq = isinstance(arms_or_fig, (list, tuple))
    if is_seq:
        main_f = None
        base_arms = [_clone_arm(a) for a in arms_or_fig]
        v = _norm_view(view)
        fd = _norm_facing(facing)
        sw_val = _safe_float(sw, 140.0, 60.0, 280.0)
    else:
        main_f = getattr(arms_or_fig, "main", arms_or_fig)
        base_arms = [_clone_arm(a) for a in (getattr(main_f, "arms", []) or [])]
        v = _norm_view(view if view else getattr(main_f, "view", "front"))
        fd = _norm_facing(facing if facing is not None else getattr(main_f, "facing", 1))
        sw_val = _safe_float(getattr(main_f, "sw", sw), 140.0, 60.0, 280.0)

    phase_safe = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    eff_arm_prof = armour_profile if isinstance(armour_profile, dict) else (
        _detect_armour_pauldron_profile(main_f, sw=sw_val) if main_f is not None else {}
    )
    eff_pld = max(
        _clamp(_safe_float(pauldron_clearance, 0.0, 0.0, 120.0), 0.0, 120.0),
        float(eff_arm_prof.get("pauldron_out_px", 0.0)) if eff_arm_prof.get("has_pauldrons") else 0.0,
    )

    # Normalize directives into Dict[int, Dict[str, Any]]
    dir_map: Dict[int, Dict[str, Any]] = {}
    if isinstance(directives, dict):
        for k, val in directives.items():
            if not isinstance(val, dict):
                continue
            try:
                ik = int(k)
            except (TypeError, ValueError):
                continue
            if ik < 0:
                ik = len(base_arms) + ik
            if 0 <= ik < len(base_arms):
                dir_map[ik] = val
    elif isinstance(directives, (list, tuple)):
        for ik, val in enumerate(directives):
            if ik < len(base_arms) and isinstance(val, dict):
                dir_map[ik] = val

    # Compute per-side tier ordering & retracting/manifesting stagger counts
    tier_map = _compute_tier_map(base_arms, sw=sw_val, view=v, facing=fd)
    tuck_groups: Dict[int, List[int]] = {-1: [], 1: []}
    for idx, base_a in enumerate(base_arms):
        sp = dir_map.get(idx, {"state": "idle"})
        st_raw = str(sp.get("state") or "idle").strip().lower().replace("-", "_").replace(" ", "_")
        if st_raw in ("retracted", "manifesting") or _safe_float(sp.get("retract_t"), 0.0, 0.0, 1.0) > 0.02:
            tuck_groups[-1 if base_a.sd < 0 else 1].append(idx)

    # First pass: pose every arm in its staggered silhouette lane (defer FX until after de-overlap)
    entries: List[Dict[str, Any]] = []
    arm_states: Dict[int, Dict[str, Any]] = {}
    retract_ts: List[float] = []
    manifest_ts: List[float] = []

    for idx, base_a in enumerate(base_arms):
        spec = dir_map.get(idx, {"state": "idle"})
        t_idx, s_tot = tier_map.get(idx, (0, 1))
        t_grp = tuck_groups[-1 if base_a.sd < 0 else 1]
        st_i = t_grp.index(idx) if idx in t_grp else 0
        posed_a, _deferred_fx, telem = _pose_arm_for_directive(
            base_a,
            spec=spec,
            global_phase=phase_safe,
            view=v,
            facing=fd,
            sw=sw_val,
            include_fx=False,
            tier_idx=t_idx,
            side_total=s_tot,
            stagger_idx=st_i,
            total_tucking=max(1, len(t_grp)),
            pauldron_clearance=eff_pld,
        )
        arm_states[idx] = telem
        entries.append({"idx": idx, "arm": posed_a, "telem": telem})
        st = telem.get("state")
        rt_v = float(telem.get("retract_t", 0.0))
        if st == "manifesting":
            mt_v = float(telem.get("manifest_t", 1.0 - rt_v))
            if 0.05 < mt_v < 0.95:
                manifest_ts.append(mt_v)
        elif 0.05 < rt_v < 0.95:
            retract_ts.append(rt_v)

    # Second pass: deterministic face/crown clearance + anti-overlap silhouette separation
    _deoverlap_per_arm_silhouettes(entries, view=v, facing=fd, sw=sw_val, pauldron_clearance=eff_pld)

    # Third pass: assemble final arms + restrained, tip-accurate per-arm FX
    out_arms: List[Arm] = [e["arm"] for e in entries if e["arm"] is not None]
    fx_frags: List[str] = []
    if include_fx:
        fx_candidates = [
            e for e in entries
            if e["arm"] is not None
            and e["telem"].get("state") in ("strike", "parry", "windup", "guard")
            and _safe_float(getattr(e["arm"], "retract_t", 0.0), 0.0, 0.0, 1.0) < 0.20
        ]
        # FX restraint scaling when multiple arms emit trails simultaneously
        n_fx = len(fx_candidates)
        restraint_mult = max(0.64, 1.0 - 0.08 * max(0, n_fx - 1))
        for e in fx_candidates:
            t_info = e["telem"]
            fx_s = _build_per_arm_fx_svg(
                posed=e["arm"],
                state=str(t_info.get("state", "idle")),
                mv=str(t_info.get("move", "thrust")),
                wp_cat=str(t_info.get("weapon_cat", "unarmed")),
                local_u=_safe_float(t_info.get("local_phase"), phase_safe, 0.0, 1.0),
                sw=sw_val,
                view=v,
                facing=fd,
                fx_scale_mult=restraint_mult,
            )
            if fx_s:
                fx_frags.append(fx_s)

    shimmer_svg = ""
    if shimmer and (retract_ts or manifest_ts):
        if retract_ts and manifest_ts:
            avg_t = sum(retract_ts + manifest_ts) / float(len(retract_ts) + len(manifest_ts))
            shimmer_svg = arm_retraction_shimmer_svg(
                sw=sw_val, retract_t=avg_t, view=v, facing=fd,
                retracted_count=len(retract_ts) + len(manifest_ts),
                scale=1.0, uid=uid, mode="both", phase=phase_safe,
                pauldron_offset=eff_pld, armour_profile=eff_arm_prof if eff_arm_prof else None,
            )
        elif manifest_ts:
            avg_t = sum(manifest_ts) / float(len(manifest_ts))
            shimmer_svg = arm_retraction_shimmer_svg(
                sw=sw_val, retract_t=avg_t, view=v, facing=fd,
                retracted_count=len(manifest_ts),
                scale=1.0, uid=uid, mode="manifest", phase=phase_safe,
                pauldron_offset=eff_pld, armour_profile=eff_arm_prof if eff_arm_prof else None,
            )
        else:
            avg_t = sum(retract_ts) / float(len(retract_ts))
            shimmer_svg = arm_retraction_shimmer_svg(
                sw=sw_val, retract_t=avg_t, view=v, facing=fd,
                retracted_count=len(retract_ts),
                scale=1.0, uid=uid, mode="retract", phase=phase_safe,
                pauldron_offset=eff_pld, armour_profile=eff_arm_prof if eff_arm_prof else None,
            )
        if shimmer_svg:
            fx_frags.append(shimmer_svg)

    if not is_seq and main_f is not None and hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, out_arms)

    return {
        "arms": out_arms,
        "arm_states": arm_states,
        "fx_svg": "".join(fx_frags),
        "shimmer_svg": shimmer_svg,
        "visible_count": len(out_arms),
        "total_count": len(base_arms),
        "retracting_count": len(retract_ts),
        "manifesting_count": len(manifest_ts),
    }


def per_arm_control_frame(
    canon: Union[str, Callable[..., Any]] = "durga",
    arm_directives: Optional[Union[Dict[Any, Dict[str, Any]], Sequence[Optional[Dict[str, Any]]]]] = None,
    phase: float = 0.5,
    view: str = "front",
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    target_arm_count: Optional[int] = None,
    manifest_t: float = 1.0,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    shimmer: bool = True,
    include_fx: bool = True,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    title_badge: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Render a standalone SVG frame combining dynamic arm manifestation/retraction
    and independent per-arm choreography across `front`, `3/4`, and `side` views.
    """
    w = _safe_int(kwargs.get("w", width), 1280, 240, 4096)
    h = _safe_int(kwargs.get("h", height), 720, 240, 4096)
    cam_pitch = kwargs.get("camera_pitch_deg", None)
    is_aerial = _is_aerial_view(view, camera_pitch_deg=cam_pitch)
    aerial_v, aerial_pitch = _resolve_aerial_view(view, camera_pitch_deg=cam_pitch) if is_aerial else ("", 0.0)
    v = "front" if is_aerial else _norm_view(view)
    fd = _norm_facing(facing)
    u = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))

    armour_arg = kwargs.get("armour", None)
    chest_armour_arg = kwargs.get("chest_armour", None)
    canon_name, builder, raw_arms, sw = _probe_canon_rig(
        canon, view=v, facing=fd, armour=armour_arg, chest_armour=chest_armour_arg
    )
    _p_kw: Dict[str, Any] = {"uid": _uid("pap"), "view": v, "facing": fd}
    if armour_arg is not None:
        _p_kw["armour"] = armour_arg
    if chest_armour_arg is not None:
        _p_kw["chest_armour"] = chest_armour_arg
    _p_fig = builder(**_filter_builder_kwargs(builder, _p_kw))
    arm_prof = _detect_armour_pauldron_profile(
        _p_fig, canon_name=canon_name, armour=armour_arg, chest_armour=chest_armour_arg, sw=sw
    )
    pld_out = float(arm_prof["pauldron_out_px"]) if arm_prof["has_pauldrons"] else 0.0

    work_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=False)

    manifest_shimmer = ""
    if target_arm_count is not None:
        tgt_n = _safe_int(target_arm_count, len(work_arms), 1, 20)
        pre_n = len(work_arms)
        work_arms = manifest_extra_arms(
            work_arms,
            target_arm_count=tgt_n,
            manifest_t=mt,
            weapons=weapons,
            shimmer=False,
            view=v,
            facing=fd,
            sw=sw,
            uid=uid,
            pauldron_clearance=pld_out,
        )
        if shimmer and tgt_n != pre_n and 0.02 < mt < 0.98:
            manifest_shimmer = arm_retraction_shimmer_svg(
                sw=sw,
                retract_t=mt,
                view=v,
                facing=fd,
                retracted_count=abs(tgt_n - pre_n),
                scale=1.0,
                uid=(f"{uid}_man" if uid else None),
                mode=("manifest" if tgt_n > pre_n else "retract"),
                phase=u,
                pauldron_offset=pld_out,
                armour_profile=arm_prof,
            )

    res = apply_per_arm_directives(
        work_arms,
        directives=arm_directives,
        phase=u,
        view=v,
        facing=fd,
        sw=sw,
        include_fx=include_fx,
        shimmer=shimmer,
        uid=(f"{uid}_dir" if uid else None),
        pauldron_clearance=pld_out,
        armour_profile=arm_prof,
    )

    fx_design_svg = (manifest_shimmer or "") + str(res.get("fx_svg") or "")
    has_strike = any(st.get("state") == "strike" for st in res["arm_states"].values())
    pose_dict: Dict[str, Any] = {
        "arms": res["arms"],
        "legs": _combat_legs(canon_name, view=v, stance="lunge" if has_strike else "guard"),
        "tilt": round(fd * (2.2 if has_strike else 0.0), 2),
        "head_tilt": round(fd * (-1.2 if has_strike else 0.0), 2),
        "expression": "angry" if has_strike else "stern",
        "mouth": "grit" if has_strike else "neutral",
        "unarmed": False,
    }

    view_tag = aerial_v.upper() if is_aerial else v.upper()
    if title_badge is None:
        badge = (
            f"{canon_name.upper()} · PER-ARM CONTROL "
            f"({res['visible_count']}/{res['total_count']} ARMS) [{view_tag}]"
        )
    else:
        badge = str(title_badge)

    if is_aerial:
        act_ids = [idx for idx, st in res["arm_states"].items() if st.get("state") == "strike"]
        manif_dir = [
            float(st.get("manifest_t", 1.0 - float(st.get("retract_t", 0.0))))
            for st in res["arm_states"].values()
            if st.get("state") == "manifesting" and 0.04 < float(st.get("manifest_t", 0.0)) < 0.96
        ]
        retr_dir = [
            float(st.get("retract_t", 0.0))
            for st in res["arm_states"].values()
            if 0.04 < float(st.get("retract_t", 0.0)) < 0.96 and st.get("state") != "manifesting"
        ]
        if target_arm_count is not None and 0.02 < mt < 0.98:
            sh_mode = "manifest"
            ae_rt = 1.0 - mt
        elif manif_dir:
            sh_mode = "manifest"
            ae_rt = sum(manif_dir) / float(len(manif_dir))
        elif retr_dir:
            sh_mode = "retract"
            ae_rt = sum(retr_dir) / float(len(retr_dir))
        else:
            sh_mode = "retract"
            ae_rt = 0.0
        return _render_aerial_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_dict,
            aerial_view=aerial_v,
            pitch_deg=aerial_pitch,
            facing=fd,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            title_badge=badge,
            phase=u,
            mode="slash" if has_strike else "parry",
            active_indices=act_ids,
            arm_states=res["arm_states"],
            include_fx=include_fx,
            include_shimmer=shimmer,
            retract_t=ae_rt,
            shimmer_mode=sh_mode,
            armour=armour_arg,
            chest_armour=chest_armour_arg,
        )

    return _render_single_fighter_svg(
        canon_name=canon_name,
        builder=builder,
        pose_dict=pose_dict,
        fx_design_svg=fx_design_svg,
        view=v,
        facing=fd,
        width=w,
        height=h,
        bg=bg,
        uid=uid,
        title_badge=badge,
        armour=armour_arg,
        chest_armour=chest_armour_arg,
    )


def _pose_paired_support_arm(
    arm: Arm,
    move: str,
    phase: float,
    view: str = "side",
    facing: int = 1,
) -> Arm:
    """Pose the paired opposite-side support hand cleanly for a focused 2-hand weapon stance."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sign_fwd = float(arm.sd * fd)
    ext, _vel, _smear = _selective_attack_envelope(u)

    if v == "side":
        if move == "thrust":
            u_des = _lerp(14.0, 74.0, ext)
            f_des = _lerp(42.0, 90.0, ext)
        elif move in ("slash", "overhead_strike"):
            u_des = _lerp(116.0, 48.0, ext)
            f_des = _lerp(138.0, 78.0, ext)
        else:  # parry
            u_des = _lerp(32.0, 80.0, ext)
            f_des = _lerp(66.0, 122.0, ext)
        return _clone_arm(
            arm,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
            ul=round(_clamp(arm.ul * _lerp(0.92, 1.06, ext), 146.0, 224.0), 1),
            fl=round(_clamp(arm.fl * _lerp(0.92, 1.06, ext), 144.0, 222.0), 1),
            hand="fist",
            hold=None,
            hold_angle=0.0,
            hold_dx=0.0,
            hold_dy=0.0,
        )

    if v == "3/4":
        if move == "thrust":
            u_des = _lerp(18.0, 70.0, ext)
            f_des = _lerp(44.0, 86.0, ext)
        elif move in ("slash", "overhead_strike"):
            u_des = _lerp(112.0, 46.0, ext)
            f_des = _lerp(134.0, 76.0, ext)
        else:
            u_des = _lerp(34.0, 76.0, ext)
            f_des = _lerp(68.0, 118.0, ext)
        return _clone_arm(
            arm,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * max(u_des + 8.0, f_des), 2),
            ul=round(_clamp(arm.ul * 0.98, 144.0, 222.0), 1),
            fl=round(_clamp(arm.fl * 0.98, 142.0, 220.0), 1),
            hand="fist",
            hold=None,
            hold_angle=0.0,
            hold_dx=0.0,
            hold_dy=0.0,
        )

    # Front view: poised martial guard / brace hand supporting the active weapon
    new_u = _clamp(arm.upper + _lerp(-8.0, 14.0, ext), 20.0, 132.0)
    new_f = _clamp(arm.fore + _lerp(10.0, 28.0, ext), 24.0, 146.0)
    return _clone_arm(
        arm,
        upper=round(new_u, 2),
        fore=round(new_f, 2),
        ul=round(_clamp(arm.ul * 0.94, 138.0, 214.0), 1),
        fl=round(_clamp(arm.fl * 0.94, 136.0, 212.0), 1),
        hand="fist",
        hold=None,
        hold_angle=0.0,
        hold_dx=0.0,
        hold_dy=0.0,
    )


def _render_retraction_duel_svg(
    att_name: str,
    att_builder: Callable[..., Any],
    att_pose: Dict[str, Any],
    att_fx_design_svg: str,
    def_name: str,
    def_builder: Callable[..., Any],
    def_pose: Dict[str, Any],
    view: str,
    facing: int,
    width: int,
    height: int,
    bg: str,
    uid: Optional[str],
    title_badge: str = "",
) -> str:
    """Compose a 2-fighter warm-crayon duel frame with attacker retraction + defender reaction."""
    w = max(240, int(width))
    h = max(240, int(height))
    base_uid = _clean_uid(uid, prefix="sac_rduel")
    v = _norm_view(view)
    fd = _norm_facing(facing)

    att_kw: Dict[str, Any] = {
        "uid": f"{base_uid}_a",
        "em": att_pose.get("expression", "angry"),
        "view": v,
        "facing": fd,
        "arms": att_pose["arms"],
        "legs": att_pose.get("legs"),
        "tilt": att_pose.get("tilt", 0.0),
        "head_tilt": att_pose.get("head_tilt", 0.0),
        "mouth": att_pose.get("mouth", "grit"),
    }
    def_kw: Dict[str, Any] = {
        "uid": f"{base_uid}_d",
        "em": def_pose.get("expression", "angry"),
        "view": v,
        "facing": -fd,
        "arms": def_pose["arms"],
        "legs": def_pose.get("legs"),
        "tilt": def_pose.get("tilt", 0.0),
        "head_tilt": def_pose.get("head_tilt", 0.0),
        "mouth": def_pose.get("mouth", "grit"),
    }
    fig_a = att_builder(**_filter_builder_kwargs(att_builder, att_kw))
    fig_d = def_builder(**_filter_builder_kwargs(def_builder, def_kw))
    for _f, _p in ((fig_a, att_pose), (fig_d, def_pose)):
        _mf = getattr(_f, "main", _f)
        if hasattr(_mf, "arms"):
            _mf.arms = [_clone_arm(a) for a in _p["arms"]]

    ps = min(w / 1860.0, h / 1680.0)
    mid_x = w * 0.50
    py = h * 0.38
    sep = (520.0 if v == "side" else (440.0 if v == "3/4" else 380.0)) * ps
    ax = mid_x - fd * sep * 0.50
    dx = mid_x + fd * sep * 0.50
    fig_a.place(ax, py, ps)
    fig_d.place(dx, py, ps * (0.97 if v == "3/4" else 1.0))

    ground_y = min(h - 28.0, py + (1865.0 - DESIGN_HEAD_Y) * ps)
    bg_parts = [
        _backdrop_parchment(w, h, bg, ground_y),
        f'<ellipse cx="{ax:.1f}" cy="{ground_y:.1f}" rx="{175.0 * ps:.1f}" ry="{24.0 * ps:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.16" stroke="none"/>',
        f'<ellipse cx="{dx:.1f}" cy="{ground_y:.1f}" rx="{175.0 * ps:.1f}" ry="{24.0 * ps:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.16" stroke="none"/>',
    ]

    main_a = getattr(fig_a, "main", fig_a)
    sw_a = _safe_float(getattr(main_a, "sw", 140.0), 140.0, 60.0, 280.0)
    dissolve_a_back = _dissolving_weapons_shimmer_svg(
        att_pose["arms"], fig_main=main_a, sw=sw_a, view=v, facing=fd, uid=f"{base_uid}_dwb", layer_filter="back"
    )
    dissolve_a_front = _dissolving_weapons_shimmer_svg(
        att_pose["arms"], fig_main=main_a, sw=sw_a, view=v, facing=fd, uid=f"{base_uid}_dwf", layer_filter="front"
    )
    fig_tilt = float(getattr(main_a, "tilt", 0.0) or 0.0)
    sx_fig = -fig_a.ps if fig_a.pf else fig_a.ps
    tilt_tf = (
        f" rotate({fig_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})"
        if abs(fig_tilt) > 1e-3
        else ""
    )
    duel_tf = (
        f'transform="translate({fig_a.px:.2f} {fig_a.py:.2f}) scale({sx_fig:.4f} {fig_a.ps:.4f}) '
        f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}"'
    )
    if dissolve_a_back:
        bg_parts.append(f'<g data-layer="retraction_duel_dissolve_back" {duel_tf}>{dissolve_a_back}</g>')

    fg_parts: List[str] = []
    combined_duel_fx = (dissolve_a_front or "") + (att_fx_design_svg or "")
    if combined_duel_fx:
        fg_parts.append(f'<g data-layer="retraction_duel_fx" {duel_tf}>{combined_duel_fx}</g>')

    if title_badge and w >= 700:
        fg_parts.append(
            f'<g data-layer="badge">'
            f'<rect x="24" y="18" width="{min(w - 48, max(280, len(title_badge) * 10 + 48))}" height="34" rx="17" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.2" opacity="0.92"/>'
            f'<text x="44" y="40" font-family="Georgia, serif" font-size="14" font-weight="bold" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(title_badge)}</text>'
            f"</g>"
        )

    return scene([fig_d, fig_a], bg="".join(bg_parts), w=w, h=h, fg="".join(fg_parts))


def retract_extra_arms_frame(
    canon: Union[str, Callable[..., Any]] = "durga",
    active_weapon: Union[str, int, Sequence[Union[str, int]]] = "trishula",
    retract_t: float = 1.0,
    phase: float = 0.5,
    mode: str = "thrust",
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    facing: int = 1,
    defender_canon: Optional[Union[str, Callable[..., Any]]] = None,
    include_shimmer: bool = True,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    include_fx: bool = True,
    num_arms: Optional[int] = None,
    camera_pitch_deg: Optional[float] = None,
    armour: Any = None,
    chest_armour: Any = None,
) -> str:
    """Render a complete standalone SVG frame demonstrating dynamic multi-arm retraction + focused fighting.

    - At `retract_t == 0.0`: all canonical arms are visible.
    - At `0.05 < retract_t < 0.95`: extra arms tuck inward toward the shoulders while emitting
      warm-gold divine shimmer motes (`#f6d47a`, `#e8a838`, `#faf2dc`) at the shoulder sockets.
    - At `retract_t >= 0.95`: unused extra arms are cleanly removed so the deity fights cleanly
      with ONLY the focused 1-2 active weapon arms (e.g., Durga's 2-hand Trishula focus).
    """
    rt = _clamp01(1.0 if retract_t is None else _safe_float(retract_t, 1.0, 0.0, 1.0))
    u = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    is_aerial = _is_aerial_view(view, camera_pitch_deg=camera_pitch_deg)
    aerial_v, aerial_pitch = _resolve_aerial_view(view, camera_pitch_deg=camera_pitch_deg) if is_aerial else ("", 0.0)
    v = "front" if is_aerial else _norm_view(view)
    fd = _norm_facing(facing)
    mv = _norm_move(mode)
    if mv not in _WEAPON_MOVES:
        mv = "thrust"

    canon_name, builder, raw_arms, sw = _probe_canon_rig(
        canon, view=v, facing=fd, num_arms=num_arms, armour=armour, chest_armour=chest_armour
    )
    _rp_kw: Dict[str, Any] = {"uid": _uid("rpa"), "view": v, "facing": fd}
    if armour is not None:
        _rp_kw["armour"] = armour
    if chest_armour is not None:
        _rp_kw["chest_armour"] = chest_armour
    _rp_fig = builder(**_filter_builder_kwargs(builder, _rp_kw))
    arm_prof = _detect_armour_pauldron_profile(
        _rp_fig, canon_name=canon_name, armour=armour, chest_armour=chest_armour, sw=sw
    )
    pld_out = float(arm_prof["pauldron_out_px"]) if arm_prof["has_pauldrons"] else 0.0
    neutral_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=False)

    keep_ordered, primary_set, support_set = _resolve_retraction_keep_indices(
        neutral_arms, active_weapons=active_weapon
    )

    posed_arms: List[Arm] = []
    fx_frags: List[str] = []
    for i, base_a in enumerate(neutral_arms):
        if i in primary_set:
            act_a = _animate_single_weapon_arm(base_a, move=mv, phase=u, view=v, facing=fd)
            posed_arms.append(act_a)
            if include_fx:
                fk = mac.compute_weapon_tip_world(act_a, sw=sw, view=v, facing=fd)
                fx_frags.append(
                    _selective_motion_trail_svg(
                        move=mv,
                        wrist=fk["wrist"],
                        tip=fk["tip"],
                        tip_ang=fk["tip_angle"],
                        phase=u,
                        facing=fd,
                        scale=1.0,
                        view=v,
                    )
                )
        elif i in support_set and rt >= 0.25:
            posed_arms.append(_pose_paired_support_arm(base_a, move=mv, phase=u, view=v, facing=fd))
        else:
            posed_arms.append(_clone_arm(base_a))

    retracted_arms = apply_arm_retraction(
        posed_arms, active_weapons=active_weapon, retract_t=rt, view=v, facing=fd,
        pauldron_clearance=pld_out,
    )
    retracted_count = max(0, len(neutral_arms) - len(keep_ordered))

    if include_shimmer and 0.05 < rt < 0.95 and retracted_count > 0:
        shimmer_svg = arm_retraction_shimmer_svg(
            sw=sw,
            retract_t=rt,
            view=v,
            facing=fd,
            retracted_count=retracted_count,
            scale=1.0,
            uid=uid,
            phase=u,
            pauldron_offset=pld_out,
            armour_profile=arm_prof,
        )
        if shimmer_svg:
            fx_frags.append(shimmer_svg)

    fx_design_svg = "".join(fx_frags)
    att_pose: Dict[str, Any] = {
        "arms": retracted_arms,
        "legs": _combat_legs(canon_name, view=v, stance="lunge" if mv in ("thrust", "slash") else "guard"),
        "tilt": round(fd * (2.5 if rt >= 0.95 else 0.0), 2),
        "head_tilt": round(fd * (-1.5 if mv != "parry" else 1.0), 2),
        "expression": "angry" if mv in ("thrust", "slash", "overhead_strike") else "stern",
        "mouth": "grit",
        "unarmed": False,
    }

    wp_label = (
        "+".join(str(x).upper() for x in active_weapon)
        if isinstance(active_weapon, (list, tuple, set))
        else str(active_weapon).upper()
    )
    pct = int(round(rt * 100.0))
    vis_arms = len(retracted_arms)
    tot_arms = len(neutral_arms)

    if is_aerial:
        # Map surviving primary indices inside retracted_arms for active aerial motion FX
        act_aerial = [
            idx for idx, a in enumerate(retracted_arms)
            if _safe_float(getattr(a, "retract_t", 0.0), 0.0, 0.0, 1.0) <= 0.04 and getattr(a, "hold", None)
        ]
        if not act_aerial and retracted_arms:
            act_aerial = [0]
        if defender_canon is not None:
            def_name_a, _, _, _ = _probe_canon_rig(defender_canon, view="front", facing=-fd)
            badge = (
                f"{canon_name.upper()} VS {def_name_a.upper()} · {wp_label} "
                f"({vis_arms}/{tot_arms} ARMS · RETRACT {pct}%) [{aerial_v.upper()}]"
            )
        else:
            badge = (
                f"{canon_name.upper()} · {wp_label} {mv.replace('_', ' ').upper()} · "
                f"{vis_arms}/{tot_arms} ARMS (RETRACT {pct}%) [{aerial_v.upper()}]"
            )
        return _render_aerial_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=att_pose,
            aerial_view=aerial_v,
            pitch_deg=aerial_pitch,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            uid=uid,
            title_badge=badge,
            phase=u,
            mode=mv,
            active_indices=act_aerial,
            include_fx=include_fx,
            include_shimmer=include_shimmer,
            retract_t=rt,
            shimmer_mode="retract",
            defender_canon=defender_canon,
            armour=armour,
            chest_armour=chest_armour,
        )

    if defender_canon is not None:
        def_name, def_builder, def_raw, def_sw = _probe_canon_rig(defender_canon, view=v, facing=-fd)
        def_arms = _build_neutral_guard_arms(def_raw, view=v, facing=-fd, sw=def_sw, unarmed=False)
        def_pose: Dict[str, Any] = {
            "arms": def_arms,
            "legs": _combat_legs(def_name, view=v, stance="stagger"),
            "tilt": round(fd * 4.5, 2),
            "head_tilt": round(fd * 3.0, 2),
            "expression": "angry",
            "mouth": "grit",
            "unarmed": False,
        }
        badge = (
            f"{canon_name.upper()} VS {def_name.upper()} · {wp_label} "
            f"({vis_arms}/{tot_arms} ARMS · RETRACT {pct}%) [{v.upper()}]"
        )
        return _render_retraction_duel_svg(
            att_name=canon_name,
            att_builder=builder,
            att_pose=att_pose,
            att_fx_design_svg=fx_design_svg,
            def_name=def_name,
            def_builder=def_builder,
            def_pose=def_pose,
            view=v,
            facing=fd,
            width=width,
            height=height,
            bg=bg,
            uid=uid,
            title_badge=badge,
        )

    badge = (
        f"{canon_name.upper()} · {wp_label} {mv.replace('_', ' ').upper()} · "
        f"{vis_arms}/{tot_arms} ARMS (RETRACT {pct}%) [{v.upper()}]"
    )
    return _render_single_fighter_svg(
        canon_name=canon_name,
        builder=builder,
        pose_dict=att_pose,
        fx_design_svg=fx_design_svg,
        view=v,
        facing=fd,
        width=width,
        height=height,
        bg=bg,
        uid=uid,
        title_badge=badge,
        armour=armour,
        chest_armour=chest_armour,
    )


# ---------------------------------------------------------------------------
# 2E. Epic 10-to-20-Arm Radial Fan Manifestation & Wave-Ripple Choreography (Kit v43.0.0)
# ---------------------------------------------------------------------------

WAVE_RIPPLE_DIRECTIONS: Tuple[str, ...] = (
    "bottom_to_top",
    "top_to_bottom",
    "left_to_right",
    "right_to_left",
    "inner_to_outer",
)

EPIC_ARM_FAN_PRESETS: Dict[str, Dict[str, Any]] = {
    "ravana_20": {
        "canon": "ravana",
        "target_arm_count": 20,
        "stage_from_count": 2,
        "rings": 3,
        "weapons": (
            "khadga_broad", "gada_spiked", "dhal", "trishula_d",
            "parashu", "khadga", "dhanush_d", "bana", "pasha", "shula",
            "tomara", "vajra", "chakra_d", "maha_khadga", "gada_iron",
            "bhala", "dhuma_parashu", "khadga_straight", "naga_gada", "maha_dhal",
        ),
        "focus_weapons": ("khadga_broad",),
        "badge_title": "RAVANA · 20-ARM CONC. FAN",
    },
    "vishnu_vishwaroopa": {
        "canon": "vishnu",
        "target_arm_count": 10,
        "stage_from_count": 4,
        "rings": 2,
        "weapons": (
            "shankha", "chakra", "gada", "padma",
            "dhanush", "bana", "khadga", "dhal", "gada_gold", "vajra",
        ),
        "focus_weapons": ("chakra", "shankha"),
        "badge_title": "VISHNU · 10-ARM VISHWAROOPA",
    },
    "shiva_tandava": {
        "canon": "shiva",
        "target_arm_count": 8,
        "stage_from_count": 4,
        "rings": 2,
        "weapons": (
            "trishula", "damaru", "parashu", "pasha",
            "khadga", "dhanush", "bana", "padma",
        ),
        "focus_weapons": ("trishula", "damaru"),
        "badge_title": "SHIVA · 8-ARM TANDAVA RIPPLE",
    },
    "kartikeya_6": {
        "canon": "kartikeya",
        "target_arm_count": 6,
        "stage_from_count": 2,
        "rings": 2,
        "weapons": (
            "vel", "kukkuta", "dhanush", "bana", "khadga", "dhal",
        ),
        "focus_weapons": ("vel", "kukkuta"),
        "badge_title": "KARTIKEYA · 6-ARM BATTLE FAN",
    },
}

_CANON_DEFAULT_EPIC_PRESET: Dict[str, str] = {
    "ravana": "ravana_20",
    "dashagriva": "ravana_20",
    "vishnu": "vishnu_vishwaroopa",
    "shiva": "shiva_tandava",
    "kartikeya": "kartikeya_6",
}


def _norm_wave_direction(wave_direction: Optional[str]) -> str:
    wd = str(wave_direction or "bottom_to_top").strip().lower().replace("-", "_").replace(" ", "_")
    if wd in WAVE_RIPPLE_DIRECTIONS:
        return wd
    aliases = {
        "up": "bottom_to_top",
        "rising": "bottom_to_top",
        "down": "top_to_bottom",
        "falling": "top_to_bottom",
        "ltr": "left_to_right",
        "rtl": "right_to_left",
        "radial": "inner_to_outer",
        "radial_out": "inner_to_outer",
        "outward": "inner_to_outer",
    }
    return aliases.get(wd, "bottom_to_top")


def _resolve_epic_preset(
    preset: Optional[str],
    canon_name: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    if preset:
        key = str(preset).strip().lower().replace("-", "_").replace(" ", "_")
        if key in EPIC_ARM_FAN_PRESETS:
            return EPIC_ARM_FAN_PRESETS[key]
        for pk, pv in EPIC_ARM_FAN_PRESETS.items():
            if key in pk or key == pv.get("canon"):
                return pv
    if canon_name:
        ck = str(canon_name).strip().lower().replace("-", "_").replace(" ", "_")
        pk = _CANON_DEFAULT_EPIC_PRESET.get(ck)
        if pk:
            return EPIC_ARM_FAN_PRESETS[pk]
    return None


def _ring_counts_per_side(per_side: int, requested_rings: Optional[int] = None) -> List[int]:
    """Partition `per_side` arms into 1, 2, or 3 concentric shoulder rings (inner -> mid -> outer)."""
    m = max(1, int(per_side))
    if requested_rings is not None:
        r_req = _safe_int(requested_rings, 2, 1, 3)
    else:
        r_req = 1 if m <= 2 else (2 if m <= 6 else 3)

    if r_req == 1 or m <= 2:
        return [m]
    if r_req == 2 or m <= 6:
        inner = 2 if m >= 4 else 1
        outer = m - inner
        return [inner, outer]
    # 3 concentric rings (e.g. 7..10 arms per side -> Ravana 20-arm = [2, 3, 5] per side)
    inner = 2
    mid = max(2, min(3, (m - inner) // 2))
    outer = m - inner - mid
    return [inner, mid, outer]


def _concentric_fan_arm(
    side: str,
    ring_idx: int,
    n_rings: int,
    slot_in_ring: int,
    ring_size: int,
    view: str,
    facing: int,
    weapon: Optional[str],
    ref_ul: float,
    ref_fl: float,
) -> Arm:
    """Construct a cleanly separated, zero-overlap Arm positioned in concentric ring `ring_idx`."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sd = -1 if side == "L" else 1
    wp = _normalize_weapon_prop(weapon)
    if wp and wp not in ch.PROPS:
        try:
            import propslib  # noqa: F401
        except Exception:
            pass
        if wp not in ch.PROPS:
            wp = _normalize_weapon_prop(wp)
        if wp and wp not in ch.PROPS:
            wp = "khadga" if "khadga" in ch.PROPS else None
    hand_type = "fist" if wp else "open"
    frac = slot_in_ring / max(1.0, float(ring_size - 1)) if ring_size > 1 else 0.5
    is_back = ring_idx >= 1

    # Concentric reach scaling so outer rings fan cleanly OUTSIDE inner rings
    if n_rings >= 3:
        ul_scales = (0.76, 0.99, 1.26)
        fl_scales = (0.74, 0.97, 1.22)
    elif n_rings == 2:
        ul_scales = (0.86, 1.14)
        fl_scales = (0.84, 1.12)
    else:
        ul_scales = (0.96,)
        fl_scales = (0.94,)
    r_clamped = min(ring_idx, len(ul_scales) - 1)
    ul_sc = ul_scales[r_clamped]
    fl_sc = fl_scales[r_clamped]

    if v == "side":
        # Fan near-side arms forward/up and far-side/outer rings across rear-to-overhead-to-high-front
        # so EVERY arm has a completely distinct silhouette ray in side view!
        is_far = (sd == fd)
        sign_fwd = float(sd * fd)
        if not is_far:
            if ring_idx == 0:
                u_des = _lerp(32.0, 88.0, frac) if ring_size > 1 else 42.0
                f_des = u_des + 22.0
            elif ring_idx == 1:
                u_des = _lerp(82.0, 138.0, frac) if ring_size > 1 else 118.0
                f_des = u_des + 20.0
            else:
                u_des = _lerp(18.0, 150.0, frac)
                f_des = u_des + 16.0
            dy_val = round(_clamp(10.0 - ring_idx * 9.0 - slot_in_ring * 6.0, -34.0, 22.0), 1)
        else:
            if ring_idx == 0:
                u_des = _lerp(-28.0, -76.0, frac) if ring_size > 1 else -34.0
                f_des = u_des - 18.0
            elif ring_idx == 1:
                u_des = _lerp(-82.0, -132.0, frac) if ring_size > 1 else -108.0
                f_des = u_des - 18.0
            else:
                u_des = _lerp(-142.0, -18.0, frac)
                f_des = u_des - 14.0
            dy_val = round(_clamp(4.0 - ring_idx * 10.0 - slot_in_ring * 5.0, -38.0, 18.0), 1)
            ul_sc *= 0.96
            fl_sc *= 0.96

        ha = round(fd * _clamp((u_des - 45.0) * 0.28, -42.0, 42.0), 1) if wp else 0.0
        arm = Arm(
            side,
            upper=round(sign_fwd * u_des, 2),
            fore=round(sign_fwd * f_des, 2),
            ul=round(_clamp(ref_ul * ul_sc, 132.0, 246.0), 1),
            fl=round(_clamp(ref_fl * fl_sc, 128.0, 238.0), 1),
            hand=hand_type,
            hold=wp,
            hold_angle=ha,
            dy=dy_val,
            back=(is_back or is_far),
        )
    elif v == "3/4":
        is_far = (sd == fd)
        depth_sc = 0.91 if is_far else 1.00
        if n_rings >= 3:
            ang_ranges = ((24.0, 68.0), (42.0, 118.0), (20.0, 144.0))
            fore_offsets = (22.0, 20.0, 16.0)
        elif n_rings == 2:
            ang_ranges = ((26.0, 78.0), (46.0, 138.0))
            fore_offsets = (24.0, 20.0)
        else:
            ang_ranges = ((30.0, 114.0),)
            fore_offsets = (22.0,)
        lo_a, hi_a = ang_ranges[r_clamped]
        u_g = _lerp(lo_a, hi_a, frac) + (6.0 if is_far else -3.0)
        f_g = u_g + fore_offsets[r_clamped] + (4.0 if is_far else 0.0)
        dy_val = round(_clamp(12.0 - ring_idx * 9.0 - slot_in_ring * 5.5, -34.0, 22.0), 1)
        ha = round(sd * _clamp((f_g - 90.0) * 0.36, -48.0, 48.0), 1) if wp else 0.0
        arm = Arm(
            side,
            upper=round(_clamp(u_g, 16.0, 152.0), 2),
            fore=round(_clamp(f_g, 20.0, 172.0), 2),
            ul=round(_clamp(ref_ul * ul_sc * depth_sc, 128.0, 244.0), 1),
            fl=round(_clamp(ref_fl * fl_sc * depth_sc, 124.0, 236.0), 1),
            hand=hand_type,
            hold=wp,
            hold_angle=ha,
            dy=dy_val,
            back=(is_back or (is_far and ring_idx >= 1)),
        )
    else:
        # Front view: symmetrical concentric lotus-petal radial fan!
        if n_rings >= 3:
            # Ring 0 (2/side): low-mid inner guard
            # Ring 1 (3/side): mid interleaved arc
            # Ring 2 (5/side): wide majestic outer halo
            ang_ranges = ((22.0, 64.0), (38.0, 114.0), (18.0, 134.0))
            fore_offsets = (18.0, 18.0, 14.0)
        elif n_rings == 2:
            ang_ranges = ((24.0, 74.0), (44.0, 138.0))
            fore_offsets = (24.0, 20.0)
        else:
            ang_ranges = ((30.0, 116.0),)
            fore_offsets = (22.0,)
        lo_a, hi_a = ang_ranges[r_clamped]
        u_g = _lerp(lo_a, hi_a, frac)
        f_g = u_g + fore_offsets[r_clamped]
        dy_val = round(_clamp(12.0 - ring_idx * 8.5 - slot_in_ring * 5.0, -34.0, 22.0), 1)
        ha = round(sd * _clamp((f_g - 92.0) * 0.38, -48.0, 48.0), 1) if wp else 0.0
        arm = Arm(
            side,
            upper=round(_clamp(u_g, 14.0, 150.0), 2),
            fore=round(_clamp(f_g, 18.0, 172.0), 2),
            ul=round(_clamp(ref_ul * ul_sc, 128.0, 248.0), 1),
            fl=round(_clamp(ref_fl * fl_sc, 124.0, 240.0), 1),
            hand=hand_type,
            hold=wp,
            hold_angle=ha,
            dy=dy_val,
            back=is_back,
        )

    arm.ring_idx = ring_idx  # type: ignore[attr-defined]
    arm.slot_in_ring = slot_in_ring  # type: ignore[attr-defined]
    arm.is_epic_fan = True  # type: ignore[attr-defined]
    return arm


def epic_lotus_socket_bloom_svg(
    sw: float = 148.0,
    manifest_t: float = 1.0,
    arm_count: int = 10,
    rings: int = 2,
    view: str = "front",
    facing: int = 1,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render concentric warm-gold lotus-shimmer shoulder socket blooms and divine halo rings.

    100% Shin-chan warm-crayon palette (`#f6d47a`, `#e8a838`, `#faf2dc`, `#fff2c2`, `#c97422`).
    """
    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))
    if mt <= 0.02:
        return ""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    sc = max(0.35, _safe_float(scale, 1.0, 0.35, 3.0))
    sw_safe = _safe_float(sw, 148.0, 60.0, 280.0)
    n_arms = _safe_int(arm_count, 10, 2, 20)
    n_rings = _safe_int(rings, 2, 1, 3)
    pref = _clean_uid(uid, prefix="elot")

    # Stronger radiance during active emergence, refined sacred lotus socket glow at settle
    mid_surge = math.sin(math.pi * mt) ** 0.72 if mt < 0.99 else 0.0
    env = _clamp01(0.68 * _smoothstep(mt) + 0.32 * mid_surge)
    ring_scale = 1.05 + 0.16 * n_rings + 0.018 * n_arms

    if v == "front":
        sx_off = max(92.0, sw_safe - 8.0)
        sockets = [(DESIGN_HEAD_X - sx_off, 985.0), (DESIGN_HEAD_X + sx_off, 985.0)]
    elif v == "3/4":
        sx_near = DESIGN_HEAD_X - fd * (26.0 + sw_safe * 0.56)
        sx_far = DESIGN_HEAD_X + fd * (22.0 + sw_safe * 0.44)
        sockets = [(sx_near, 984.0), (sx_far, 984.0)]
    else:
        sockets = [(DESIGN_HEAD_X - fd * 22.0, 982.0), (DESIGN_HEAD_X + fd * 22.0, 982.0)]

    parts: List[str] = [
        f'<g data-fx="epic_lotus_socket_bloom" data-view="{v}" data-arms="{n_arms}" '
        f'data-rings="{n_rings}" data-manifest-t="{mt:.3f}" pointer-events="none">'
    ]

    # Subtle golden mandala halo behind shoulders for 8+ arms
    if n_arms >= 6:
        halo_r = (320.0 + 68.0 * n_rings) * sc * (0.68 + 0.32 * _smoothstep(mt))
        parts.append(
            _rad_glow(
                DESIGN_HEAD_X, 985.0, halo_r * 1.28, halo_r * 1.12,
                [
                    (0.0, GOLD_LIGHT, 0.58 * env),
                    (0.44, GOLD_RETRACT, 0.42 * env),
                    (0.76, SAFFRON_WARM, 0.22 * env),
                    (1.0, AMBER_DEEP, 0.0),
                ],
                prefix=f"{pref}_mh",
            )
        )
        for rk in range(max(2, n_rings)):
            rr = (255.0 + rk * 98.0) * sc * (0.72 + 0.28 * _smoothstep(mt))
            parts.append(
                f'<ellipse cx="{DESIGN_HEAD_X:.1f}" cy="985.0" rx="{rr * (1.12 if v == "front" else 0.88):.1f}" '
                f'ry="{rr * 0.92:.1f}" fill="none" stroke="{AMBER_DEEP if rk % 2 == 0 else BURNT_ORANGE}" '
                f'stroke-width="{(8.5 - rk * 1.2) * sc:.1f}" '
                f'stroke-dasharray="{24.0 * sc:.1f} {14.0 * sc:.1f}" '
                f'opacity="{(0.68 - rk * 0.10) * env:.2f}"/>'
            )

    # Concentric warm-gold lotus petals & sparkle motes at each shoulder socket
    n_petals = 8 if n_arms <= 8 else 10
    for s_idx, (sx, sy) in enumerate(sockets):
        r_glow = (62.0 + 26.0 * mid_surge) * sc * ring_scale
        parts.append(
            _rad_glow(
                sx, sy, r_glow, r_glow * 0.92,
                [
                    (0.0, PARCHMENT_IVORY, 0.68 * env),
                    (0.46, GOLD_RETRACT, 0.44 * env),
                    (0.80, SAFFRON_WARM, 0.20 * env),
                    (1.0, AMBER_DEEP, 0.0),
                ],
                prefix=f"{pref}_s{s_idx}",
            )
        )
        # Layered lotus petals
        for p_i in range(n_petals):
            ang = math.radians(p_i * (360.0 / n_petals) + mt * 36.0 + s_idx * 18.0)
            p_len = (108.0 + 36.0 * _smoothstep(mt) + (p_i % 2) * 26.0) * sc
            p_w = (24.0 + (p_i % 2) * 6.0) * sc
            ca, sa = math.cos(ang), math.sin(ang)
            nx, ny = -sa, ca
            bx, by = sx + ca * (10.0 * sc), sy + sa * (10.0 * sc)
            tx, ty = sx + ca * p_len, sy + sa * p_len
            mx, my = sx + ca * (p_len * 0.56), sy + sa * (p_len * 0.56)
            d_petal = (
                f"M{bx:.1f} {by:.1f} "
                f"Q{mx + nx * p_w:.1f} {my + ny * p_w:.1f} {tx:.1f} {ty:.1f} "
                f"Q{mx - nx * p_w:.1f} {my - ny * p_w:.1f} {bx:.1f} {by:.1f} Z"
            )
            p_fill = GOLD_SHIN if p_i % 2 == 0 else SAFFRON_WARM
            parts.append(
                f'<path d="{d_petal}" fill="{p_fill}" stroke="{AMBER_DEEP}" '
                f'stroke-width="{2.2 * sc:.1f}" opacity="{(0.76 if p_i % 2 == 0 else 0.58) * env:.2f}"/>'
            )

        # Outward-drifting golden motes during emergence
        if mid_surge > 0.08:
            n_motes = min(12, 4 + n_arms // 2)
            mote_cols = (PARCHMENT_IVORY, GOLD_RETRACT, SAFFRON_WARM)
            for m_i in range(n_motes):
                ang = math.radians(m_i * (360.0 / n_motes) - mt * 120.0 + s_idx * 31.0)
                dist = (32.0 + 58.0 * mt + (m_i % 3) * 16.0) * sc
                mx = sx + math.cos(ang) * dist
                my = sy + math.sin(ang) * dist * 0.88 - 14.0 * mt * sc
                mr = (4.8 + (m_i % 3) * 2.0) * sc
                parts.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
                    f'fill="{mote_cols[m_i % 3]}" stroke="{AMBER_DEEP}" '
                    f'stroke-width="{1.0 * sc:.1f}" opacity="{0.82 * mid_surge:.2f}"/>'
                )

        parts.append(
            _star_burst(
                sx, sy, (16.0 + 12.0 * mid_surge) * sc,
                fill=CREAM_CORE, rim=GOLD_RETRACT,
                rot=mt * 48.0 + s_idx * 24.0, opacity=0.82 * env,
            )
        )

    parts.append("</g>")
    return "".join(parts)


def manifest_epic_arms_fan(
    fig: Any,
    target_arm_count: int = 10,
    manifest_t: float = 1.0,
    preset: Optional[str] = None,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    shimmer: bool = True,
    view: Optional[str] = None,
    facing: Optional[int] = None,
    sw: Optional[float] = None,
    uid: Optional[str] = None,
    rings: Optional[int] = None,
    stage_from_count: Optional[int] = None,
) -> Any:
    """Manifest 6-to-20 celestial/asura arms in layered concentric shoulder rings with zero overlap.

    Supports dramatic multi-stage reveals (e.g. Ravana `2 -> 10 -> 20`, Vishnu Vishwaroopa `4 -> 10`,
    Shiva Tandava `4 -> 8`, Kartikeya `2 -> 6`) across `front`, `3/4`, and `side` views:
    - Accepts a `crayon_human.Figure` (mutated in-place with `.manifest_shimmer_svg` and `.manifest_info`)
      OR a `Sequence[Arm]` (returns depth-sorted `List[Arm]`).
    - Back-to-front depth layering: outer halo ring (`back=True`) -> mid ring (`back=True`) ->
      inner foreground ring (`back=False`).
    - Concentric warm-gold lotus-shimmer socket blooms (`epic_lotus_socket_bloom_svg`).
    """
    is_seq = isinstance(fig, (list, tuple))
    if is_seq:
        main_f = None
        base_arms = [_clone_arm(a) for a in fig]
        v = _norm_view(view or "front")
        fd = _norm_facing(1 if facing is None else facing)
        sw_val = _safe_float(sw, 148.0, 60.0, 280.0)
        canon_hint = None
    else:
        main_f = getattr(fig, "main", fig)
        base_arms = [_clone_arm(a) for a in (getattr(main_f, "arms", []) or [])]
        v = _norm_view(view if view is not None else getattr(main_f, "view", "front"))
        fd = _norm_facing(facing if facing is not None else getattr(main_f, "facing", 1))
        sw_val = _safe_float(sw if sw is not None else getattr(main_f, "sw", 148.0), 148.0, 60.0, 280.0)
        canon_hint = getattr(main_f, "name", None) or getattr(fig, "name", None)

    preset_cfg = _resolve_epic_preset(preset, canon_name=canon_hint)
    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))
    default_tgt = int(preset_cfg["target_arm_count"]) if preset_cfg else max(6, len(base_arms))
    tgt = _safe_int(target_arm_count if target_arm_count is not None else default_tgt, default_tgt, 2, 20)
    req_rings = rings if rings is not None else (preset_cfg.get("rings") if preset_cfg else None)

    # Reference limb proportions
    base_n = len(base_arms)
    ref_ul = sum(_safe_float(a.ul, 188.0, 90.0, 240.0) for a in base_arms) / max(1, base_n) if base_n else 188.0
    ref_fl = sum(_safe_float(a.fl, 184.0, 90.0, 240.0) for a in base_arms) / max(1, base_n) if base_n else 184.0
    ref_ul = _clamp(ref_ul, 152.0, 202.0)
    ref_fl = _clamp(ref_fl, 148.0, 198.0)

    # Build weapon palette list for all `tgt` slots
    preset_wps = list(preset_cfg["weapons"]) if preset_cfg else []
    base_wps = [a.hold for a in base_arms if a.hold]

    def _pick_weapon(slot_idx: int) -> Optional[str]:
        if isinstance(weapons, dict):
            if slot_idx in weapons:
                return weapons[slot_idx]
        elif isinstance(weapons, (list, tuple)) and len(weapons) > 0:
            if slot_idx < len(weapons):
                return weapons[slot_idx]
            return weapons[slot_idx % len(weapons)]
        if slot_idx < len(preset_wps):
            return preset_wps[slot_idx]
        if slot_idx < len(base_wps):
            return base_wps[slot_idx]
        return _CELESTIAL_EXTRA_WEAPONS[slot_idx % len(_CELESTIAL_EXTRA_WEAPONS)]

    n_left = tgt // 2
    n_right = tgt - n_left
    rings_l = _ring_counts_per_side(n_left, req_rings)
    rings_r = _ring_counts_per_side(n_right, req_rings)
    n_rings = max(len(rings_l), len(rings_r))

    # Determine starting arm count for staged emergence (e.g. Ravana 2 -> 10 -> 20)
    if stage_from_count is not None:
        start_n = _safe_int(stage_from_count, 2, 2, tgt)
    elif preset_cfg and preset_cfg.get("stage_from_count"):
        start_n = _safe_int(preset_cfg["stage_from_count"], 2, 2, tgt)
    else:
        start_n = min(base_n if base_n >= 2 else 2, tgt)

    # Build candidate arms ring-by-ring (inner ring 0 first, then mid ring 1, then outer ring 2)
    # alternating L and R so slot order is naturally balanced and staged!
    staged_entries: List[Tuple[int, int, str, Arm]] = []
    global_slot = 0
    for r_idx in range(n_rings):
        cnt_l = rings_l[r_idx] if r_idx < len(rings_l) else 0
        cnt_r = rings_r[r_idx] if r_idx < len(rings_r) else 0
        max_s = max(cnt_l, cnt_r)
        for s_i in range(max_s):
            if s_i < cnt_l:
                wp = _pick_weapon(global_slot)
                a_l = _concentric_fan_arm(
                    side="L", ring_idx=r_idx, n_rings=n_rings,
                    slot_in_ring=s_i, ring_size=cnt_l,
                    view=v, facing=fd, weapon=wp, ref_ul=ref_ul, ref_fl=ref_fl,
                )
                staged_entries.append((global_slot, r_idx, "L", a_l))
                global_slot += 1
            if s_i < cnt_r:
                wp = _pick_weapon(global_slot)
                a_r = _concentric_fan_arm(
                    side="R", ring_idx=r_idx, n_rings=n_rings,
                    slot_in_ring=s_i, ring_size=cnt_r,
                    view=v, facing=fd, weapon=wp, ref_ul=ref_ul, ref_fl=ref_fl,
                )
                staged_entries.append((global_slot, r_idx, "R", a_r))
                global_slot += 1

    # Apply staged manifestation `mt` in [0..1]
    extra_slots = max(0, tgt - start_n)
    active_entries: List[Tuple[int, int, str, Arm]] = []
    for g_slot, r_idx, side, target_arm in staged_entries:
        if g_slot < start_n:
            target_arm.manifest_t = 1.0  # type: ignore[attr-defined]
            target_arm.retract_t = 0.0  # type: ignore[attr-defined]
            target_arm.retract_opacity = 1.0  # type: ignore[attr-defined]
            target_arm.is_manifesting = False  # type: ignore[attr-defined]
            target_arm.is_extra_arm = False  # type: ignore[attr-defined]
            active_entries.append((g_slot, r_idx, side, target_arm))
            continue

        if mt <= 0.02:
            continue

        # Ring-staged emergence: inner extra rings emerge first, outer halo blooms next!
        rel_extra = g_slot - start_n
        pair_rank = rel_extra // 2
        n_extra_pairs = max(1, (extra_slots + 1) // 2)
        stagger_span = 0.44 if n_extra_pairs > 1 else 0.0
        start_t = stagger_span * (pair_rank / max(1.0, float(n_extra_pairs - 1))) if n_extra_pairs > 1 else 0.0
        local_t = _clamp01((mt - start_t) / max(0.24, 1.0 - start_t))
        if local_t <= 0.03:
            continue

        if local_t >= 0.98:
            target_arm.manifest_t = 1.0  # type: ignore[attr-defined]
            target_arm.retract_t = 0.0  # type: ignore[attr-defined]
            target_arm.retract_opacity = 1.0  # type: ignore[attr-defined]
            target_arm.is_manifesting = False  # type: ignore[attr-defined]
            target_arm.is_extra_arm = True  # type: ignore[attr-defined]
            active_entries.append((g_slot, r_idx, side, target_arm))
        else:
            emerged = _tuck_arm_by_t(target_arm, 1.0 - local_t, dissolve_threshold=0.52)
            emerged.manifest_t = round(local_t, 4)  # type: ignore[attr-defined]
            emerged.is_manifesting = True  # type: ignore[attr-defined]
            emerged.is_retracting = False  # type: ignore[attr-defined]
            emerged.is_extra_arm = True  # type: ignore[attr-defined]
            emerged.ring_idx = r_idx  # type: ignore[attr-defined]
            emerged.slot_in_ring = getattr(target_arm, "slot_in_ring", 0)  # type: ignore[attr-defined]
            emerged.is_epic_fan = True  # type: ignore[attr-defined]
            active_entries.append((g_slot, r_idx, side, emerged))

    # Crisp back-to-front depth layering:
    # back=True first, highest ring_idx (outermost halo) deepest, far-side before near-side in 3/4 & side
    def _depth_key(item: Tuple[int, int, str, Arm]) -> Tuple[int, int, int, int]:
        g_slot, r_idx, _side, a = item
        is_b = 0 if getattr(a, "back", False) else 1
        is_far = 0 if (v != "front" and a.sd == fd) else 1
        return (is_b, -r_idx, is_far, g_slot)

    active_entries.sort(key=_depth_key)
    out_arms = [item[3] for item in active_entries]

    bloom_svg = ""
    if shimmer and mt > 0.02:
        bloom_svg = epic_lotus_socket_bloom_svg(
            sw=sw_val,
            manifest_t=mt,
            arm_count=len(out_arms),
            rings=n_rings,
            view=v,
            facing=fd,
            scale=1.0,
            uid=uid,
        )

    if is_seq:
        return out_arms

    if hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, out_arms)
    info = {
        "base_count": base_n,
        "start_count": start_n,
        "target_count": tgt,
        "visible_count": len(out_arms),
        "rings": n_rings,
        "ring_assignments": [int(getattr(a, "ring_idx", 0)) for a in out_arms],
        "manifest_t": round(mt, 4),
        "shimmer_svg": bloom_svg,
        "bloom_svg": bloom_svg,
    }
    for obj in (fig, main_f):
        setattr(obj, "manifest_shimmer_svg", bloom_svg)
        setattr(obj, "manifest_info", info)
    return fig


def _wave_ripple_tip_fx_svg(
    weapon: Optional[str],
    wrist: Tuple[float, float],
    tip: Tuple[float, float],
    tip_ang: float,
    local_u: float,
    facing: int = 1,
    scale: float = 0.78,
    view: str = "front",
) -> str:
    """Warm-crayon glowing weapon-tip FX for staggered wave-ripple arm choreography."""
    u = _clamp01(local_u)
    ext, vel, smear = _selective_attack_envelope(u)
    if u < 0.04:
        return ""
    tx, ty = tip
    sc = max(0.32, _safe_float(scale, 0.78, 0.30, 2.0))
    v = _norm_view(view)
    wp_cat = mac.classify_weapon(weapon) if weapon else "unarmed"

    # Readiness glint during anticipation (0.04..0.22)
    if u < 0.22:
        ct = _smoothstep(u / 0.22)
        return (
            f'<g data-fx="wave_ripple_anticipation" pointer-events="none">'
            + _rad_glow(
                tx, ty, (24.0 + 14.0 * ct) * sc, (24.0 + 14.0 * ct) * sc,
                [(0.0, CREAM_CORE, 0.54 * ct), (0.55, GOLD_RETRACT, 0.28 * ct), (1.0, SAFFRON_WARM, 0.0)],
                prefix="wrant",
            )
            + _star_burst(tx, ty, (11.0 + 8.0 * ct) * sc, CREAM_CORE, GOLD_SHIN, rot=tip_ang + 25.0 * ct, opacity=0.72 * ct)
            + "</g>"
        )

    vis = max(0.55, smear)
    if wp_cat == "discus":
        return _chakra_spin_fx_svg(tip, phase=u, scale=sc * (0.88 + 0.22 * vis), view=v)

    if wp_cat == "blade":
        r = 76.0 * sc
        a_end = math.radians(tip_ang)
        a_start = math.radians(tip_ang - _norm_facing(facing) * (72.0 + 22.0 * vel))
        cx = tx - math.cos(a_end) * r
        cy = ty - math.sin(a_end) * r
        arc_out = _tapered_crescent_path(cx, cy, r, 11.5 * sc, a_start, a_end, steps=9)
        arc_core = _tapered_crescent_path(cx, cy, r + 2.0 * sc, 4.4 * sc, a_start + (a_end - a_start) * 0.28, a_end, steps=7)
        return "".join([
            f'<g data-fx="wave_ripple_blade_tip" pointer-events="none">',
            _rad_glow(tx, ty, 52.0 * sc, 52.0 * sc,
                      [(0.0, CREAM_CORE, 0.72 * vis), (0.50, GOLD_SHIN, 0.38 * vis), (1.0, VERMILION_CLAY, 0.0)], prefix="wrbl"),
            f'<path d="{arc_out}" fill="{BURNT_ORANGE}" stroke="none" opacity="{0.78 * vis:.2f}"/>',
            f'<path d="{arc_core}" fill="{CREAM_CORE}" stroke="none" opacity="{0.92 * vis:.2f}"/>',
            _star_burst(tx, ty, 22.0 * sc, CREAM_CORE, VERMILION_CLAY, rot=tip_ang + 18.0, opacity=0.90 * vis),
            "</g>",
        ])

    if wp_cat == "polearm":
        rad = math.radians(tip_ang)
        ux, uy = math.cos(rad), math.sin(rad)
        tail_x, tail_y = tx - ux * (94.0 * sc), ty - uy * (94.0 * sc)
        fwd_x, fwd_y = tx + ux * (46.0 * sc), ty + uy * (46.0 * sc)
        return "".join([
            f'<g data-fx="wave_ripple_trishula_tip" pointer-events="none">',
            _rad_glow(tx, ty, 58.0 * sc, 58.0 * sc,
                      [(0.0, CREAM_CORE, 0.78 * vis), (0.48, GOLD_SHIN, 0.44 * vis), (1.0, VERMILION_CLAY, 0.0)], prefix="wrpl"),
            f'<path d="{_tapered_wedge_path(tail_x, tail_y, fwd_x, fwd_y, 9.5 * sc, 1.0 * sc)}" '
            f'fill="{VERMILION_CLAY}" stroke="none" opacity="{0.68 * vis:.2f}"/>',
            f'<path d="{_tapered_wedge_path(tail_x + ux * 24 * sc, tail_y + uy * 24 * sc, fwd_x, fwd_y, 4.6 * sc, 0.6 * sc)}" '
            f'fill="{GOLD_LIGHT}" stroke="none" opacity="{0.92 * vis:.2f}"/>',
            _star_burst(tx, ty, 26.0 * sc, CREAM_CORE, BURNT_ORANGE, rot=tip_ang, opacity=0.94 * vis),
            "</g>",
        ])

    # Default (mace, vajra, bow, sacred, unarmed): radiant warm-gold tip pulse
    return "".join([
        f'<g data-fx="wave_ripple_divine_tip" pointer-events="none">',
        _rad_glow(tx, ty, 50.0 * sc, 50.0 * sc,
                  [(0.0, CREAM_CORE, 0.74 * vis), (0.50, GOLD_RETRACT, 0.40 * vis), (1.0, SAFFRON_WARM, 0.0)], prefix="wrgn"),
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{(18.0 + 14.0 * ext) * sc:.1f}" '
        f'fill="none" stroke="{GOLD_SHIN}" stroke-width="{3.2 * sc:.1f}" '
        f'stroke-dasharray="{8.0 * sc:.1f} {6.0 * sc:.1f}" opacity="{0.76 * vis:.2f}"/>',
        _star_burst(tx, ty, 20.0 * sc, CREAM_CORE, GOLD_SHIN, rot=tip_ang + u * 60.0, opacity=0.88 * vis),
        "</g>",
    ])


def retract_to_focus(
    arms_or_fig: Any,
    retract_t: float = 1.0,
    focus_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    focus_count: int = 2,
    view: str = "front",
    facing: int = 1,
    sw: float = 148.0,
    shimmer: bool = True,
    uid: Optional[str] = None,
) -> Any:
    """Smoothly retract any 6/8/10/20-arm fan back to a clean focused 2-arm combat stance.

    Accepts either a `Sequence[Arm]` (returns `List[Arm]`) or a `crayon_human.Figure`
    (mutates `.arms` in-place and sets `.manifest_shimmer_svg` + `.retract_focus_info`).
    """
    is_seq = isinstance(arms_or_fig, (list, tuple))
    if is_seq:
        main_f = None
        base_arms = [_clone_arm(a) for a in arms_or_fig]
        v = _norm_view(view)
        fd = _norm_facing(facing)
        sw_val = _safe_float(sw, 148.0, 60.0, 280.0)
    else:
        main_f = getattr(arms_or_fig, "main", arms_or_fig)
        base_arms = [_clone_arm(a) for a in (getattr(main_f, "arms", []) or [])]
        v = _norm_view(view if view else getattr(main_f, "view", "front"))
        fd = _norm_facing(facing if facing is not None else getattr(main_f, "facing", 1))
        sw_val = _safe_float(getattr(main_f, "sw", sw), 148.0, 60.0, 280.0)

    rt = _clamp01(_safe_float(retract_t, 1.0, 0.0, 1.0))
    tgt = _safe_int(focus_count, 2, 1, max(1, len(base_arms)))
    retracted = apply_arm_retraction(
        base_arms,
        active_weapons=focus_weapons,
        retract_t=rt,
        target_arm_count=tgt,
        view=v,
        facing=fd,
    )
    shimmer_svg = ""
    if shimmer and 0.05 < rt < 0.95 and len(base_arms) > tgt:
        shimmer_svg = arm_retraction_shimmer_svg(
            sw=sw_val,
            retract_t=rt,
            view=v,
            facing=fd,
            retracted_count=max(1, len(base_arms) - tgt),
            scale=1.0,
            uid=uid,
            mode="retract",
        )

    if is_seq:
        return retracted
    if hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, retracted)
    info = {
        "from_count": len(base_arms),
        "focus_count": tgt,
        "visible_count": len(retracted),
        "retract_t": round(rt, 4),
        "shimmer_svg": shimmer_svg,
    }
    for obj in (arms_or_fig, main_f):
        setattr(obj, "manifest_shimmer_svg", shimmer_svg)
        setattr(obj, "retract_focus_info", info)
    return arms_or_fig


def apply_wave_ripple_choreography(
    arms_or_fig: Any,
    phase: float = 0.5,
    wave_direction: str = "bottom_to_top",
    stagger_lag: float = 0.12,
    view: str = "front",
    facing: int = 1,
    sw: float = 148.0,
    include_fx: bool = True,
    retract_to_focus_flag: bool = False,
    retract_t: float = 0.0,
    focus_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    focus_count: int = 2,
    shimmer: bool = True,
    uid: Optional[str] = None,
) -> Dict[str, Any]:
    """Animate multi-arm rigs in a cascading staggered wave-ripple with independent phase lag.

    Each arm runs a 3-beat anticipation -> radial snap unfurl -> damped settle curve offset
    by its rank along `wave_direction` (`bottom_to_top`, `top_to_bottom`, `left_to_right`,
    `right_to_left`, `inner_to_outer`), emitting glowing chakra/trishula/sword tips and an
    optional smooth `retract_to_focus_flag` transition back to 2-arm focus.
    """
    is_seq = isinstance(arms_or_fig, (list, tuple))
    if is_seq:
        main_f = None
        base_arms = [_clone_arm(a) for a in arms_or_fig]
        v = _norm_view(view)
        fd = _norm_facing(facing)
        sw_val = _safe_float(sw, 148.0, 60.0, 280.0)
    else:
        main_f = getattr(arms_or_fig, "main", arms_or_fig)
        base_arms = [_clone_arm(a) for a in (getattr(main_f, "arms", []) or [])]
        v = _norm_view(view if view else getattr(main_f, "view", "front"))
        fd = _norm_facing(facing if facing is not None else getattr(main_f, "facing", 1))
        sw_val = _safe_float(getattr(main_f, "sw", sw), 148.0, 60.0, 280.0)

    u = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    wd = _norm_wave_direction(wave_direction)
    lag = _safe_float(stagger_lag, 0.12, 0.02, 0.35)
    n = len(base_arms)
    if n == 0:
        return {"arms": [], "fx_svg": "", "wave_order": [], "arm_phases": {}, "visible_count": 0}

    # Compute wrist positions for spatial wave ordering
    wrist_pos: List[Tuple[float, float]] = []
    for a in base_arms:
        _, _, w_pt = mac._arm_joints_for_view(a, sw=sw_val, view=v, facing=fd)
        wrist_pos.append(w_pt)

    indices = list(range(n))
    if wd == "bottom_to_top":
        ordered = sorted(indices, key=lambda i: (-wrist_pos[i][1], wrist_pos[i][0]))
    elif wd == "top_to_bottom":
        ordered = sorted(indices, key=lambda i: (wrist_pos[i][1], wrist_pos[i][0]))
    elif wd == "left_to_right":
        ordered = sorted(indices, key=lambda i: (wrist_pos[i][0], -wrist_pos[i][1]))
    elif wd == "right_to_left":
        ordered = sorted(indices, key=lambda i: (-wrist_pos[i][0], -wrist_pos[i][1]))
    else:  # inner_to_outer
        ordered = sorted(indices, key=lambda i: (int(getattr(base_arms[i], "ring_idx", 0)), -wrist_pos[i][1]))

    rank_of = {orig_i: r for r, orig_i in enumerate(ordered)}
    total_span = min(0.58, lag * max(1, n - 1) * 0.45) if n > 1 else 0.0
    active_win = max(0.32, 1.0 - total_span)

    posed_arms: List[Arm] = []
    arm_phases: Dict[int, float] = {}
    fx_frags: List[str] = []
    active_tips_ordered: List[Tuple[int, Tuple[float, float], float]] = []

    for i, a in enumerate(base_arms):
        r = rank_of[i]
        rank_frac = r / max(1.0, float(n - 1)) if n > 1 else 0.0
        arm_start = rank_frac * total_span
        local_u = _clamp01((u - arm_start) / active_win)
        arm_phases[i] = round(local_u, 4)

        ext, vel, smear = _selective_attack_envelope(local_u)
        # Anticipation coil -> crisp outward ripple surge -> damped settle
        coil_shift = -7.0 * (1.0 - ext / 0.18) if local_u < 0.22 else 0.0
        surge_shift = 11.0 * ext + 4.5 * vel
        reach_sc = 0.94 if local_u < 0.22 else (1.0 + 0.09 * ext)

        sign_fwd = float(a.sd * fd)
        if v == "side":
            cur_u_des = sign_fwd * float(a.upper)
            cur_f_des = sign_fwd * float(a.fore)
            new_u = round(sign_fwd * _clamp(cur_u_des + coil_shift + surge_shift * 0.85, -162.0, 162.0), 2)
            new_f = round(sign_fwd * _clamp(cur_f_des + coil_shift * 1.1 + surge_shift * 1.05, -168.0, 168.0), 2)
        else:
            new_u = round(_clamp(float(a.upper) + coil_shift + surge_shift * 0.85, 12.0, 158.0), 2)
            new_f = round(_clamp(float(a.fore) + coil_shift * 1.1 + surge_shift * 1.10, 14.0, 176.0), 2)

        wp_cat = mac.classify_weapon(a.hold) if a.hold else "unarmed"
        if wp_cat == "discus":
            new_ha = round((local_u * 360.0) % 360.0 - 180.0, 1)
        elif a.hold:
            new_ha = round(_clamp(float(a.hold_angle) + a.sd * (10.0 * vel), -68.0, 68.0), 1)
        else:
            new_ha = 0.0

        pa = _clone_arm(
            a,
            upper=new_u,
            fore=new_f,
            ul=round(_clamp(float(a.ul) * reach_sc, 124.0, 256.0), 1),
            fl=round(_clamp(float(a.fl) * reach_sc, 120.0, 248.0), 1),
            hold_angle=new_ha,
        )
        pa.ring_idx = getattr(a, "ring_idx", 0)  # type: ignore[attr-defined]
        pa.wave_rank = r  # type: ignore[attr-defined]
        pa.wave_local_u = round(local_u, 4)  # type: ignore[attr-defined]
        posed_arms.append(pa)

        if include_fx and local_u > 0.05:
            fk = mac.compute_weapon_tip_world(pa, sw=sw_val, view=v, facing=fd)
            tip_fx = _wave_ripple_tip_fx_svg(
                weapon=pa.hold,
                wrist=fk["wrist"],
                tip=fk["tip"],
                tip_ang=fk["tip_angle"],
                local_u=local_u,
                facing=fd,
                scale=0.86 if n >= 12 else 1.02,
                view=v,
            )
            if tip_fx:
                fx_frags.append(tip_fx)
            if local_u > 0.18:
                active_tips_ordered.append((r, fk["tip"], max(0.45, smear)))

    # Subtle warm-gold ripple wave ribbon linking firing tips in sequence
    if include_fx and len(active_tips_ordered) >= 2:
        active_tips_ordered.sort(key=lambda t: t[0])
        pts_str = " ".join(f"{pt[0]:.1f},{pt[1]:.1f}" for _, pt, _ in active_tips_ordered)
        avg_op = sum(sm for _, _, sm in active_tips_ordered) / float(len(active_tips_ordered))
        fx_frags.insert(
            0,
            f'<g data-fx="wave_ripple_cascade_ribbon" data-direction="{wd}" pointer-events="none">'
            f'<polyline points="{pts_str}" fill="none" stroke="{GOLD_RETRACT}" stroke-width="5.2" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="14 10" opacity="{0.42 * avg_op:.2f}"/>'
            f'<polyline points="{pts_str}" fill="none" stroke="{CREAM_CORE}" stroke-width="2.0" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="14 10" opacity="{0.58 * avg_op:.2f}"/>'
            f"</g>",
        )

    # Optional smooth retract_to_focus transition back to 2-arm stance
    rt_focus = _clamp01(_safe_float(retract_t, 0.0, 0.0, 1.0)) if retract_to_focus_flag else 0.0
    shimmer_svg = ""
    if retract_to_focus_flag and rt_focus > 0.01:
        posed_arms = retract_to_focus(
            posed_arms,
            retract_t=rt_focus,
            focus_weapons=focus_weapons,
            focus_count=focus_count,
            view=v,
            facing=fd,
            sw=sw_val,
            shimmer=False,
            uid=uid,
        )
        if shimmer and 0.05 < rt_focus < 0.95:
            shimmer_svg = arm_retraction_shimmer_svg(
                sw=sw_val,
                retract_t=rt_focus,
                view=v,
                facing=fd,
                retracted_count=max(1, n - focus_count),
                scale=1.0,
                uid=uid,
                mode="retract",
            )
            if shimmer_svg:
                fx_frags.append(shimmer_svg)

    if not is_seq and main_f is not None and hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, posed_arms)

    return {
        "arms": posed_arms,
        "fx_svg": "".join(fx_frags),
        "shimmer_svg": shimmer_svg,
        "wave_direction": wd,
        "wave_order": ordered,
        "arm_phases": arm_phases,
        "visible_count": len(posed_arms),
        "total_count": n,
        "retract_t": round(rt_focus, 4),
    }


def _render_epic_fan_fighter_svg(
    canon_name: str,
    builder: Callable[..., Any],
    pose_dict: Dict[str, Any],
    back_fx_design_svg: str,
    front_fx_design_svg: str,
    view: str,
    facing: int,
    width: int,
    height: int,
    bg: str,
    uid: Optional[str],
    title_badge: str = "",
    armour: Any = None,
    chest_armour: Any = None,
) -> str:
    """Zero-clipping standalone SVG renderer tuned for 6-to-20-arm epic radial fans."""
    w = _safe_int(width, 1280, 240, 4096)
    h = _safe_int(height, 720, 240, 4096)
    fig_uid = _clean_uid(uid, prefix=f"epf_{canon_name[:3]}")
    v = _norm_view(view)
    fd = _norm_facing(facing)
    expr = pose_dict.get("expression", "stern")
    if expr not in ch.EXPR:
        expr = "angry"

    build_kw: Dict[str, Any] = {
        "uid": fig_uid,
        "em": expr,
        "view": v,
        "facing": fd,
        "arms": pose_dict["arms"],
        "legs": pose_dict.get("legs"),
        "tilt": pose_dict.get("tilt", 0.0),
        "head_tilt": pose_dict.get("head_tilt", 0.0),
        "mouth": pose_dict.get("mouth", "grit"),
    }
    if armour is not None:
        build_kw["armour"] = armour
    if chest_armour is not None:
        build_kw["chest_armour"] = chest_armour
    if "replace_arms" in inspect.signature(builder).parameters:
        build_kw["replace_arms"] = True
    fig = builder(**_filter_builder_kwargs(builder, build_kw))
    main_f = getattr(fig, "main", fig)
    if hasattr(main_f, "arms"):
        _sync_profile_delegate(main_f, [_clone_arm(a) for a in pose_dict["arms"]])

    n_arms = len(pose_dict["arms"])
    is_ravana = canon_name in ("ravana", "dashagriva")
    # Generous zero-clipping framing for full crown, full feet, and wide 10-to-20-arm weapon fans
    if n_arms >= 14 or is_ravana:
        span_w, span_h = 2380.0, 2240.0
        py_frac = 0.420
    elif n_arms >= 10:
        span_w, span_h = 1960.0, 1980.0
        py_frac = 0.370
    elif n_arms >= 8:
        span_w, span_h = 1860.0, 1940.0
        py_frac = 0.365
    else:
        span_w, span_h = 1680.0, 1920.0
        py_frac = 0.365

    ps = min(w / span_w, h / span_h)
    if v == "side":
        px = w * (0.48 if fd > 0 else 0.52)
    elif v == "3/4":
        px = w * (0.49 if fd > 0 else 0.51)
    else:
        px = w * 0.50
    py = h * py_frac
    fig.place(px, py, ps)

    ground_y = min(h - 20.0, py + (1865.0 - DESIGN_HEAD_Y) * ps)
    main_fig = getattr(fig, "main", fig)
    fig_tilt = float(getattr(main_fig, "tilt", 0.0) or 0.0)
    sx_fig = -fig.ps if fig.pf else fig.ps
    tilt_tf = (
        f" rotate({fig_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})"
        if abs(fig_tilt) > 1e-3
        else ""
    )
    design_tf = (
        f'transform="translate({fig.px:.2f} {fig.py:.2f}) scale({sx_fig:.4f} {fig.ps:.4f}) '
        f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}"'
    )

    bg_parts = [
        _backdrop_parchment(w, h, bg, ground_y),
        f'<ellipse cx="{px:.1f}" cy="{ground_y:.1f}" rx="{235.0 * ps:.1f}" ry="{28.0 * ps:.1f}" '
        f'fill="{INK_CHARCOAL}" opacity="0.16" stroke="none"/>',
    ]
    sw_ef = _safe_float(getattr(main_fig, "sw", 140.0), 140.0, 60.0, 280.0)
    dissolve_ef_back = _dissolving_weapons_shimmer_svg(
        pose_dict["arms"], fig_main=main_fig, sw=sw_ef, view=v, facing=fd, uid=f"{fig_uid}_dwb", layer_filter="back"
    )
    dissolve_ef_front = _dissolving_weapons_shimmer_svg(
        pose_dict["arms"], fig_main=main_fig, sw=sw_ef, view=v, facing=fd, uid=f"{fig_uid}_dwf", layer_filter="front"
    )
    combined_ef_back = (back_fx_design_svg or "") + (dissolve_ef_back or "")
    if combined_ef_back:
        bg_parts.append(f'<g data-layer="epic_fan_back_fx" {design_tf}>{combined_ef_back}</g>')

    fg_parts: List[str] = []
    combined_ef_front = (dissolve_ef_front or "") + (front_fx_design_svg or "")
    if combined_ef_front:
        fg_parts.append(f'<g data-layer="epic_fan_front_fx" {design_tf}>{combined_ef_front}</g>')

    if title_badge and w >= 520:
        fg_parts.append(
            f'<g data-layer="badge">'
            f'<rect x="20" y="14" width="{min(w - 40, max(240, len(title_badge) * 10 + 42))}" height="32" rx="16" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.2" opacity="0.92"/>'
            f'<text x="38" y="35" font-family="Georgia, serif" font-size="13.5" font-weight="bold" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(title_badge)}</text>'
            f"</g>"
        )

    return scene([fig], bg="".join(bg_parts), w=w, h=h, fg="".join(fg_parts))


def epic_arms_fan_frame(
    canon: Union[str, Callable[..., Any]] = "ravana",
    target_arm_count: Optional[int] = None,
    manifest_t: float = 1.0,
    preset: Optional[str] = None,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    view: str = "front",
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    shimmer: bool = True,
    rings: Optional[int] = None,
    stage_from_count: Optional[int] = None,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    title_badge: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Render a standalone zero-clipping SVG frame of a 6-to-20-arm concentric radial fan."""
    w = max(240, int(kwargs.get("w", width)))
    h = max(240, int(kwargs.get("h", height)))
    v = _norm_view(view)
    fd = _norm_facing(facing)
    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))

    preset_cfg = _resolve_epic_preset(preset, canon_name=(canon if isinstance(canon, str) else None))
    eff_canon = preset_cfg["canon"] if (preset and preset_cfg and canon == "ravana") else canon
    canon_name, builder, raw_arms, sw = _probe_canon_rig(eff_canon, view=v, facing=fd)
    if preset_cfg is None:
        preset_cfg = _resolve_epic_preset(None, canon_name=canon_name)

    tgt = _safe_int(
        target_arm_count if target_arm_count is not None else (preset_cfg["target_arm_count"] if preset_cfg else max(8, len(raw_arms))),
        10, 2, 20,
    )
    eff_rings = rings if rings is not None else (preset_cfg.get("rings") if preset_cfg else None)
    fan_arms = manifest_epic_arms_fan(
        raw_arms,
        target_arm_count=tgt,
        manifest_t=mt,
        preset=preset or _CANON_DEFAULT_EPIC_PRESET.get(canon_name),
        weapons=weapons,
        shimmer=False,
        view=v,
        facing=fd,
        sw=sw,
        uid=uid,
        rings=eff_rings,
        stage_from_count=stage_from_count,
    )
    n_rings_actual = len(_ring_counts_per_side(max(1, tgt // 2), eff_rings))
    bloom_svg = (
        epic_lotus_socket_bloom_svg(
            sw=sw, manifest_t=mt, arm_count=len(fan_arms),
            rings=n_rings_actual, view=v, facing=fd, scale=1.0, uid=uid,
        )
        if shimmer and mt > 0.02
        else ""
    )
    pose_dict: Dict[str, Any] = {
        "arms": fan_arms,
        "legs": _combat_legs(canon_name, view=v, stance="guard"),
        "tilt": 0.0,
        "head_tilt": 0.0,
        "expression": "angry" if canon_name in ("ravana", "dashagriva") else "stern",
        "mouth": "grit" if canon_name in ("ravana", "dashagriva") else "neutral",
        "unarmed": False,
    }
    if title_badge is None:
        badge = f"{canon_name.upper()} · {len(fan_arms)}-ARM EPIC FAN [{v.upper()}]"
    else:
        badge = str(title_badge)
    return _render_epic_fan_fighter_svg(
        canon_name=canon_name,
        builder=builder,
        pose_dict=pose_dict,
        back_fx_design_svg=bloom_svg,
        front_fx_design_svg="",
        view=v,
        facing=fd,
        width=w,
        height=h,
        bg=bg,
        uid=uid,
        title_badge=badge,
    )


def wave_ripple_arms_frame(
    canon: Union[str, Callable[..., Any]] = "shiva",
    target_arm_count: Optional[int] = None,
    phase: float = 0.5,
    wave_direction: str = "bottom_to_top",
    stagger_lag: float = 0.12,
    manifest_t: float = 1.0,
    retract_to_focus: bool = False,
    retract_t: float = 0.0,
    focus_weapons: Optional[Union[str, int, Sequence[Union[str, int]]]] = None,
    focus_count: int = 2,
    preset: Optional[str] = None,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    view: str = "3/4",
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    include_fx: bool = True,
    shimmer: bool = True,
    rings: Optional[int] = None,
    stage_from_count: Optional[int] = None,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    title_badge: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Render a standalone SVG frame of staggered wave-ripple weapon barrage choreography,
    optionally manifesting up to 20 concentric arms and smoothly retracting back to 2-arm focus.
    """
    w = max(240, int(kwargs.get("w", width)))
    h = max(240, int(kwargs.get("h", height)))
    v = _norm_view(view)
    fd = _norm_facing(facing)
    u = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))
    mt = _clamp01(_safe_float(manifest_t, 1.0, 0.0, 1.0))
    rt = _clamp01(_safe_float(retract_t, 0.0, 0.0, 1.0))

    canon_name, builder, raw_arms, sw = _probe_canon_rig(canon, view=v, facing=fd)
    preset_cfg = _resolve_epic_preset(preset, canon_name=canon_name)
    tgt = _safe_int(
        target_arm_count if target_arm_count is not None else (preset_cfg["target_arm_count"] if preset_cfg else max(6, len(raw_arms))),
        8, 2, 20,
    )
    eff_rings = rings if rings is not None else (preset_cfg.get("rings") if preset_cfg else None)
    eff_focus_wp = focus_weapons if focus_weapons is not None else (preset_cfg.get("focus_weapons") if preset_cfg else None)

    fan_arms = manifest_epic_arms_fan(
        raw_arms,
        target_arm_count=tgt,
        manifest_t=mt,
        preset=preset or _CANON_DEFAULT_EPIC_PRESET.get(canon_name),
        weapons=weapons,
        shimmer=False,
        view=v,
        facing=fd,
        sw=sw,
        uid=uid,
        rings=eff_rings,
        stage_from_count=stage_from_count,
    )

    ripple_res = apply_wave_ripple_choreography(
        fan_arms,
        phase=u,
        wave_direction=wave_direction,
        stagger_lag=stagger_lag,
        view=v,
        facing=fd,
        sw=sw,
        include_fx=include_fx,
        retract_to_focus_flag=bool(retract_to_focus),
        retract_t=rt,
        focus_weapons=eff_focus_wp,
        focus_count=focus_count,
        shimmer=shimmer,
        uid=uid,
    )

    n_rings_actual = len(_ring_counts_per_side(max(1, tgt // 2), eff_rings))
    back_bloom = ""
    if shimmer and mt > 0.02 and not (retract_to_focus and rt >= 0.90):
        bloom_mt = mt * (1.0 - rt) if retract_to_focus else mt
        if bloom_mt > 0.04:
            back_bloom = epic_lotus_socket_bloom_svg(
                sw=sw, manifest_t=bloom_mt, arm_count=ripple_res["visible_count"],
                rings=n_rings_actual, view=v, facing=fd, scale=1.0, uid=uid,
            )

    pose_dict: Dict[str, Any] = {
        "arms": ripple_res["arms"],
        "legs": _combat_legs(canon_name, view=v, stance="lunge" if (0.18 <= u <= 0.85 and not (retract_to_focus and rt >= 0.85)) else "guard"),
        "tilt": round(fd * (2.0 * math.sin(math.pi * u) * (1.0 - rt)), 2),
        "head_tilt": round(fd * (-1.0 * math.sin(math.pi * u)), 2),
        "expression": "angry" if canon_name in ("ravana", "dashagriva", "shiva") else "stern",
        "mouth": "grit" if (0.20 <= u <= 0.80) else "neutral",
        "unarmed": False,
    }

    if title_badge is None:
        wd_lbl = _norm_wave_direction(wave_direction).replace("_", " ").upper()
        if retract_to_focus and rt > 0.05:
            badge = f"{canon_name.upper()} · RETRACT TO FOCUS ({ripple_res['visible_count']}/{tgt} ARMS) [{v.upper()}]"
        else:
            badge = f"{canon_name.upper()} · WAVE RIPPLE {wd_lbl} ({ripple_res['visible_count']} ARMS) [{v.upper()}]"
    else:
        badge = str(title_badge)

    return _render_epic_fan_fighter_svg(
        canon_name=canon_name,
        builder=builder,
        pose_dict=pose_dict,
        back_fx_design_svg=back_bloom,
        front_fx_design_svg=str(ripple_res.get("fx_svg") or ""),
        view=v,
        facing=fd,
        width=w,
        height=h,
        bg=bg,
        uid=uid,
        title_badge=badge,
    )


# ---------------------------------------------------------------------------
# 2F. Multi-Beat Keyframed Per-Arm Timeline Choreography (Kit v46.0.0)
# ---------------------------------------------------------------------------

def _cubic_ease_in_out(u: float) -> float:
    """Smooth cubic ease-in-out curve on [0.0, 1.0] (NaN/Inf safe)."""
    x = _clamp01(u)
    if x < 0.5:
        return 4.0 * x * x * x
    p = -2.0 * x + 2.0
    return 1.0 - (p * p * p) * 0.5


PER_ARM_TIMELINE_PRESETS: Dict[str, Dict[str, Any]] = {
    "durga_escalate_to_8arm_barrage": {
        "canon": "durga",
        "description": (
            "4-beat Durga escalation: 2-arm poised shield+trishula guard -> explosive 2->8 arm "
            "manifestation wave with golden shimmer -> asynchronous independent parry+thrust+slash+chakra "
            "barrage -> smooth retraction back to 2-arm serene pose."
        ),
        "keyframes": [
            (
                0.00,
                2,
                {
                    0: {"state": "guard", "weapon": "dhal", "shoulder_deg": 42.0, "elbow_deg": 82.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "guard", "weapon": "trishula_d", "shoulder_deg": 52.0, "elbow_deg": 94.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
            (
                0.35,
                8,
                {
                    0: {"state": "guard", "weapon": "dhal", "shoulder_deg": 46.0, "elbow_deg": 88.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "windup", "weapon": "trishula_d", "shoulder_deg": 62.0, "elbow_deg": 102.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "manifesting", "weapon": "khadga", "shoulder_deg": 68.0, "elbow_deg": 98.0, "manifest_t": 0.86, "retract_t": 0.14},
                    3: {"state": "manifesting", "weapon": "chakra_d", "shoulder_deg": 74.0, "elbow_deg": 108.0, "manifest_t": 0.82, "retract_t": 0.18},
                    4: {"state": "manifesting", "weapon": "dhanush_bare", "shoulder_deg": 104.0, "elbow_deg": 124.0, "manifest_t": 0.72, "retract_t": 0.28},
                    5: {"state": "manifesting", "weapon": "bana", "shoulder_deg": 108.0, "elbow_deg": 128.0, "manifest_t": 0.68, "retract_t": 0.32},
                    6: {"state": "manifesting", "weapon": "padma_d", "shoulder_deg": 128.0, "elbow_deg": 154.0, "manifest_t": 0.58, "retract_t": 0.42},
                    7: {"state": "manifesting", "weapon": "ghanta_d", "shoulder_deg": 130.0, "elbow_deg": 156.0, "manifest_t": 0.54, "retract_t": 0.46},
                },
            ),
            (
                0.65,
                8,
                {
                    0: {"state": "parry", "weapon": "dhal", "shoulder_deg": 48.0, "elbow_deg": 96.0, "phase_offset": 0.78, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "strike", "weapon": "trishula_d", "shoulder_deg": 72.0, "elbow_deg": 86.0, "phase_offset": 0.76, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "strike", "weapon": "khadga", "shoulder_deg": 86.0, "elbow_deg": 112.0, "phase_offset": 0.72, "speed_mult": 1.05, "retract_t": 0.0, "manifest_t": 1.0},
                    3: {"state": "strike", "weapon": "chakra_d", "shoulder_deg": 108.0, "elbow_deg": 134.0, "phase_offset": 0.15, "speed_mult": 1.6, "retract_t": 0.0, "manifest_t": 1.0},
                    4: {"state": "windup", "weapon": "gada", "shoulder_deg": 118.0, "elbow_deg": 138.0, "phase_offset": 0.20, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    5: {"state": "strike", "weapon": "shula", "shoulder_deg": 96.0, "elbow_deg": 118.0, "phase_offset": 0.80, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    6: {"state": "guard", "weapon": "padma_d", "shoulder_deg": 132.0, "elbow_deg": 158.0, "phase_offset": 0.0, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    7: {"state": "guard", "weapon": "shankha_d", "shoulder_deg": 134.0, "elbow_deg": 160.0, "phase_offset": 0.35, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
            (
                1.00,
                2,
                {
                    0: {"state": "idle", "weapon": "padma_d", "shoulder_deg": 38.0, "elbow_deg": 84.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "idle", "weapon": "trishula_d", "shoulder_deg": 44.0, "elbow_deg": 92.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
        ],
    },
    "shiva_tandava_4arm_weapon_cycle": {
        "canon": "shiva",
        "description": (
            "Shiva Tandava 4-arm cosmic weapon cycle: 2-arm serene stance -> 2->4 cosmic manifestation "
            "with golden shimmer -> asynchronous trishula thrust + parashu slash + damaru rhythm -> "
            "poised 4-arm Nataraja settle."
        ),
        "keyframes": [
            (
                0.00,
                2,
                {
                    0: {"state": "idle", "weapon": None, "shoulder_deg": 34.0, "elbow_deg": 78.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "guard", "weapon": "trishula", "shoulder_deg": 48.0, "elbow_deg": 94.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
            (
                0.32,
                4,
                {
                    0: {"state": "guard", "weapon": "damaru", "shoulder_deg": 54.0, "elbow_deg": 104.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "windup", "weapon": "trishula", "shoulder_deg": 66.0, "elbow_deg": 112.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "manifesting", "weapon": "parashu", "shoulder_deg": 94.0, "elbow_deg": 134.0, "manifest_t": 0.72, "retract_t": 0.28},
                    3: {"state": "manifesting", "weapon": "trishula", "shoulder_deg": 98.0, "elbow_deg": 140.0, "manifest_t": 0.68, "retract_t": 0.32},
                },
            ),
            (
                0.66,
                4,
                {
                    0: {"state": "parry", "weapon": "damaru", "shoulder_deg": 58.0, "elbow_deg": 114.0, "phase_offset": 0.78, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "strike", "weapon": "trishula", "shoulder_deg": 74.0, "elbow_deg": 92.0, "phase_offset": 0.75, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "strike", "weapon": "parashu", "shoulder_deg": 102.0, "elbow_deg": 138.0, "phase_offset": 0.72, "speed_mult": 1.05, "retract_t": 0.0, "manifest_t": 1.0},
                    3: {"state": "windup", "weapon": None, "shoulder_deg": 88.0, "elbow_deg": 132.0, "phase_offset": 0.20, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
            (
                1.00,
                4,
                {
                    0: {"state": "idle", "weapon": "damaru", "shoulder_deg": 42.0, "elbow_deg": 88.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "guard", "weapon": "trishula", "shoulder_deg": 56.0, "elbow_deg": 106.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "guard", "weapon": "parashu", "shoulder_deg": 86.0, "elbow_deg": 132.0, "retract_t": 0.0, "manifest_t": 1.0},
                    3: {"state": "idle", "weapon": None, "shoulder_deg": 76.0, "elbow_deg": 124.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
        ],
    },
    "ravana_10arm_manifest_dominance": {
        "canon": "ravana",
        "description": (
            "Ravana 10-arm dominance reveal: 2-arm proud warlord -> 2->6 arm surge with golden shimmer "
            "-> full 10-arm radial manifestation -> asynchronous 10-arm war barrage."
        ),
        "keyframes": [
            (
                0.00,
                2,
                {
                    0: {"state": "guard", "weapon": "khadga_broad", "shoulder_deg": 38.0, "elbow_deg": 72.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "guard", "weapon": "khadga", "shoulder_deg": 42.0, "elbow_deg": 78.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
            (
                0.35,
                6,
                {
                    0: {"state": "guard", "weapon": "khadga_broad", "shoulder_deg": 42.0, "elbow_deg": 76.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "windup", "weapon": "khadga", "shoulder_deg": 50.0, "elbow_deg": 84.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "manifesting", "weapon": "parashu", "shoulder_deg": 68.0, "elbow_deg": 88.0, "manifest_t": 0.80, "retract_t": 0.20},
                    3: {"state": "manifesting", "weapon": "gada_spiked", "shoulder_deg": 72.0, "elbow_deg": 92.0, "manifest_t": 0.76, "retract_t": 0.24},
                    4: {"state": "manifesting", "weapon": "dhanush_d", "shoulder_deg": 92.0, "elbow_deg": 108.0, "manifest_t": 0.64, "retract_t": 0.36},
                    5: {"state": "manifesting", "weapon": "trishula_d", "shoulder_deg": 96.0, "elbow_deg": 112.0, "manifest_t": 0.60, "retract_t": 0.40},
                },
            ),
            (
                0.70,
                10,
                {
                    0: {"state": "parry", "weapon": "khadga_broad", "shoulder_deg": 44.0, "elbow_deg": 82.0, "phase_offset": 0.75, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "strike", "weapon": "khadga", "shoulder_deg": 56.0, "elbow_deg": 88.0, "phase_offset": 0.72, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "strike", "weapon": "parashu", "shoulder_deg": 72.0, "elbow_deg": 94.0, "phase_offset": 0.68, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    3: {"state": "strike", "weapon": "gada_spiked", "shoulder_deg": 78.0, "elbow_deg": 102.0, "phase_offset": 0.70, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    4: {"state": "guard", "weapon": "dhanush_d", "shoulder_deg": 92.0, "elbow_deg": 106.0, "retract_t": 0.0, "manifest_t": 1.0},
                    5: {"state": "strike", "weapon": "trishula_d", "shoulder_deg": 96.0, "elbow_deg": 112.0, "phase_offset": 0.74, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    6: {"state": "manifesting", "weapon": "pasha", "shoulder_deg": 112.0, "elbow_deg": 124.0, "manifest_t": 0.84, "retract_t": 0.16},
                    7: {"state": "manifesting", "weapon": "shula", "shoulder_deg": 114.0, "elbow_deg": 126.0, "manifest_t": 0.80, "retract_t": 0.20},
                    8: {"state": "manifesting", "weapon": "tomara", "shoulder_deg": 128.0, "elbow_deg": 140.0, "manifest_t": 0.72, "retract_t": 0.28},
                    9: {"state": "manifesting", "weapon": "vajra", "shoulder_deg": 130.0, "elbow_deg": 142.0, "manifest_t": 0.68, "retract_t": 0.32},
                },
            ),
            (
                1.00,
                10,
                {
                    0: {"state": "parry", "weapon": "khadga_broad", "shoulder_deg": 48.0, "elbow_deg": 86.0, "phase_offset": 0.42, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    1: {"state": "strike", "weapon": "khadga", "shoulder_deg": 62.0, "elbow_deg": 92.0, "phase_offset": 0.44, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    2: {"state": "strike", "weapon": "parashu", "shoulder_deg": 76.0, "elbow_deg": 98.0, "phase_offset": 0.46, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    3: {"state": "strike", "weapon": "gada_spiked", "shoulder_deg": 82.0, "elbow_deg": 106.0, "phase_offset": 0.40, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    4: {"state": "guard", "weapon": "dhanush_d", "shoulder_deg": 94.0, "elbow_deg": 110.0, "retract_t": 0.0, "manifest_t": 1.0},
                    5: {"state": "strike", "weapon": "trishula_d", "shoulder_deg": 98.0, "elbow_deg": 116.0, "phase_offset": 0.45, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    6: {"state": "guard", "weapon": "pasha", "shoulder_deg": 114.0, "elbow_deg": 126.0, "retract_t": 0.0, "manifest_t": 1.0},
                    7: {"state": "strike", "weapon": "shula", "shoulder_deg": 116.0, "elbow_deg": 128.0, "phase_offset": 0.43, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                    8: {"state": "windup", "weapon": "tomara", "shoulder_deg": 130.0, "elbow_deg": 142.0, "retract_t": 0.0, "manifest_t": 1.0},
                    9: {"state": "strike", "weapon": "vajra", "shoulder_deg": 132.0, "elbow_deg": 144.0, "phase_offset": 0.41, "speed_mult": 1.0, "retract_t": 0.0, "manifest_t": 1.0},
                },
            ),
        ],
    },
}

TIMELINE_PRESETS = PER_ARM_TIMELINE_PRESETS


def _normalize_directive_map(raw_dirs: Any) -> Dict[int, Dict[str, Any]]:
    out: Dict[int, Dict[str, Any]] = {}
    if isinstance(raw_dirs, dict):
        for k, v in raw_dirs.items():
            if not isinstance(v, dict):
                continue
            try:
                ik = int(k)
            except (TypeError, ValueError):
                continue
            if ik >= 0:
                out[ik] = dict(v)
    elif isinstance(raw_dirs, (list, tuple)):
        for ik, v in enumerate(raw_dirs):
            if isinstance(v, dict):
                out[ik] = dict(v)
    return out


def _normalize_timeline_keyframe(kf: Any, default_arm_count: int = 8) -> Dict[str, Any]:
    """Normalize a `(t, arm_count, per_arm_directives)` tuple or dict keyframe."""
    if isinstance(kf, dict):
        kt = _clamp01(_safe_float(kf.get("t"), 0.0, 0.0, 1.0))
        ac = _safe_int(kf.get("arm_count", kf.get("arms", default_arm_count)), default_arm_count, 1, 20)
        dirs = _normalize_directive_map(
            kf.get("directives", kf.get("per_arm_directives", kf.get("arm_directives")))
        )
        lbl = str(kf.get("label") or "")
        return {"t": kt, "arm_count": ac, "directives": dirs, "label": lbl}
    if isinstance(kf, (list, tuple)):
        kt = _clamp01(_safe_float(kf[0] if len(kf) > 0 else 0.0, 0.0, 0.0, 1.0))
        ac = _safe_int(kf[1] if len(kf) > 1 else default_arm_count, default_arm_count, 1, 20)
        dirs = _normalize_directive_map(kf[2] if len(kf) > 2 else {})
        lbl = str(kf[3]) if len(kf) > 3 and kf[3] is not None else ""
        return {"t": kt, "arm_count": ac, "directives": dirs, "label": lbl}
    return {"t": 0.0, "arm_count": _safe_int(default_arm_count, 8, 1, 20), "directives": {}, "label": ""}


def _extract_kf_arm_values(
    idx: int,
    kf: Dict[str, Any],
    base_arm: Optional[Arm] = None,
) -> Dict[str, Any]:
    """Resolve complete per-arm state, angles, and retract/manifest values at one keyframe."""
    ac = int(kf["arm_count"])
    spec = kf["directives"].get(idx, {})
    is_in_count = idx < ac

    raw_state = str(spec.get("state") or ("guard" if is_in_count else "retracted")).strip().lower().replace("-", "_").replace(" ", "_")
    state = raw_state if raw_state in PER_ARM_STATES else ("guard" if is_in_count else "retracted")

    if not is_in_count and "retract_t" not in spec and "manifest_t" not in spec:
        rt = 1.0
        mt = 0.0
        state = "retracted"
    else:
        if "manifest_t" in spec and spec["manifest_t"] is not None:
            mt = _clamp01(_safe_float(spec["manifest_t"], 1.0 if is_in_count else 0.0, 0.0, 1.0))
            rt = _clamp01(_safe_float(spec.get("retract_t"), 1.0 - mt, 0.0, 1.0))
        elif "retract_t" in spec and spec["retract_t"] is not None:
            rt = _clamp01(_safe_float(spec["retract_t"], 0.0 if is_in_count else 1.0, 0.0, 1.0))
            mt = _clamp01(1.0 - rt)
        elif state == "retracted":
            rt, mt = 1.0, 0.0
        elif state == "manifesting":
            mt, rt = 0.65, 0.35
        else:
            rt, mt = 0.0, 1.0

    has_sh = ("shoulder_deg" in spec and spec["shoulder_deg"] is not None) or (
        "angle_deg" in spec and spec["angle_deg"] is not None
    )
    has_el = "elbow_deg" in spec and spec["elbow_deg"] is not None
    sh_val = (
        _safe_float(spec.get("shoulder_deg", spec.get("angle_deg")), 45.0, -175.0, 175.0)
        if has_sh
        else (abs(float(base_arm.upper)) if base_arm is not None else None)
    )
    el_val = (
        _safe_float(spec.get("elbow_deg"), 85.0, -175.0, 175.0)
        if has_el
        else (abs(float(base_arm.fore)) if base_arm is not None else None)
    )

    return {
        "in_count": is_in_count,
        "state": state,
        "retract_t": rt,
        "manifest_t": mt,
        "has_sh": has_sh,
        "has_el": has_el,
        "shoulder_deg": sh_val,
        "elbow_deg": el_val,
        "has_weapon": "weapon" in spec,
        "weapon": spec.get("weapon"),
        "phase_offset": _safe_float(spec.get("phase_offset"), 0.0),
        "speed_mult": _safe_float(spec.get("speed_mult"), 1.0, 0.1, 6.0),
        "has_wrist": any(spec.get(k) is not None for k in ("wrist_angle_deg", "weapon_angle_offset", "hold_angle_offset")),
        "wrist_off": (
            _safe_float(spec.get("wrist_angle_deg"), 0.0, -180.0, 180.0)
            + _safe_float(spec.get("weapon_angle_offset"), 0.0, -180.0, 180.0)
            + _safe_float(spec.get("hold_angle_offset"), 0.0, -180.0, 180.0)
        ),
    }


def interpolate_arm_timeline(
    keyframes: Sequence[Any],
    t: float,
    default_arm_count: int = 8,
    base_arms: Optional[Sequence[Arm]] = None,
) -> Dict[str, Any]:
    """Interpolate a multi-beat keyframed per-arm timeline at normalized time `t` in `[0.0, 1.0]`.

    Each keyframe is `(t, arm_count, per_arm_directives)` (or a dict with keys `t`, `arm_count`,
    `directives`). Smoothly interpolates every individual arm's `shoulder_deg`, `elbow_deg`,
    `retract_t`, `manifest_t`, and `state` using cubic ease-in-out, with staggered wave
    emergence/retraction across arm-count transitions so there is zero abrupt pop-in.
    """
    t_safe = _clamp01(_safe_float(t, 0.0, 0.0, 1.0))
    def_ac = _safe_int(default_arm_count, len(base_arms) if base_arms else 8, 1, 20)

    norm_kfs = [_normalize_timeline_keyframe(kf, default_arm_count=def_ac) for kf in (keyframes or [])]
    if not norm_kfs:
        norm_kfs = [{"t": 0.0, "arm_count": def_ac, "directives": {}, "label": ""}]
    norm_kfs.sort(key=lambda k: k["t"])

    max_dir_idx = -1
    for kf in norm_kfs:
        if kf["directives"]:
            max_dir_idx = max(max_dir_idx, max(kf["directives"].keys()))
    max_arm_count = max(
        max(int(kf["arm_count"]) for kf in norm_kfs),
        max_dir_idx + 1,
        1,
    )
    max_arm_count = _safe_int(max_arm_count, def_ac, 1, 20)

    # Locate bracketing keyframes
    if len(norm_kfs) == 1 or t_safe <= norm_kfs[0]["t"]:
        kf_a = kf_b = norm_kfs[0]
        raw_u = 0.0
        ease_u = 0.0
        seg_idx = 0
    elif t_safe >= norm_kfs[-1]["t"]:
        kf_a = kf_b = norm_kfs[-1]
        raw_u = 1.0
        ease_u = 1.0
        seg_idx = max(0, len(norm_kfs) - 2)
    else:
        seg_idx = 0
        for i in range(len(norm_kfs) - 1):
            if norm_kfs[i]["t"] <= t_safe <= norm_kfs[i + 1]["t"]:
                seg_idx = i
                break
        kf_a = norm_kfs[seg_idx]
        kf_b = norm_kfs[seg_idx + 1]
        span = max(1e-6, kf_b["t"] - kf_a["t"])
        raw_u = _clamp01((t_safe - kf_a["t"]) / span)
        ease_u = _cubic_ease_in_out(raw_u)

    ac_a = int(kf_a["arm_count"])
    ac_b = int(kf_b["arm_count"])
    interp_arm_count = _lerp(float(ac_a), float(ac_b), ease_u)

    if ac_b > ac_a:
        transition_mode = "manifest"
    elif ac_b < ac_a:
        transition_mode = "retract"
    else:
        transition_mode = "steady"

    directives_out: Dict[int, Dict[str, Any]] = {}
    visible_count = 0
    max_shimmer = 0.0
    any_manifesting = False
    any_retracting = False

    for idx in range(max_arm_count):
        b_arm = base_arms[idx] if (base_arms is not None and idx < len(base_arms)) else None
        va = _extract_kf_arm_values(idx, kf_a, base_arm=b_arm)
        vb = _extract_kf_arm_values(idx, kf_b, base_arm=b_arm)

        # Per-arm staggered wave timing during arm-count expansion or retraction
        if ac_b > ac_a and ac_a <= idx < ac_b:
            pair_rank = (idx - ac_a) // 2
            n_pairs = max(1, (ac_b - ac_a + 1) // 2)
            s0 = 0.24 * (pair_rank / max(1.0, float(n_pairs - 1))) if n_pairs > 1 else 0.0
            u_vis = _cubic_ease_in_out(_clamp01((raw_u - s0) / max(0.28, 1.0 - s0)))
        elif ac_b < ac_a and ac_b <= idx < ac_a:
            pair_rank = (ac_a - 1 - idx) // 2
            n_pairs = max(1, (ac_a - ac_b + 1) // 2)
            s0 = 0.24 * (pair_rank / max(1.0, float(n_pairs - 1))) if n_pairs > 1 else 0.0
            u_vis = _cubic_ease_in_out(_clamp01((raw_u - s0) / max(0.28, 1.0 - s0)))
        else:
            u_vis = ease_u

        mt = _clamp01(_lerp(va["manifest_t"], vb["manifest_t"], u_vis))
        rt = _clamp01(_lerp(va["retract_t"], vb["retract_t"], u_vis))

        # Keep manifest_t and retract_t mutually consistent
        if abs((mt + rt) - 1.0) > 1e-3:
            if transition_mode == "manifest" or vb["state"] == "manifesting":
                rt = _clamp01(1.0 - mt)
            else:
                mt = _clamp01(1.0 - rt)

        # Interpolate shoulder_deg and elbow_deg smoothly with cubic ease-in-out
        sh_out: Optional[float] = None
        if va["shoulder_deg"] is not None and vb["shoulder_deg"] is not None:
            if not va["in_count"] and vb["in_count"] and not va["has_sh"]:
                sh_out = round(float(vb["shoulder_deg"]), 2)
            elif va["in_count"] and not vb["in_count"] and not vb["has_sh"]:
                sh_out = round(float(va["shoulder_deg"]), 2)
            else:
                sh_out = round(_lerp(float(va["shoulder_deg"]), float(vb["shoulder_deg"]), ease_u), 2)
        elif vb["shoulder_deg"] is not None:
            sh_out = round(float(vb["shoulder_deg"]), 2)
        elif va["shoulder_deg"] is not None:
            sh_out = round(float(va["shoulder_deg"]), 2)

        el_out: Optional[float] = None
        if va["elbow_deg"] is not None and vb["elbow_deg"] is not None:
            if not va["in_count"] and vb["in_count"] and not va["has_el"]:
                el_out = round(float(vb["elbow_deg"]), 2)
            elif va["in_count"] and not vb["in_count"] and not vb["has_el"]:
                el_out = round(float(va["elbow_deg"]), 2)
            else:
                el_out = round(_lerp(float(va["elbow_deg"]), float(vb["elbow_deg"]), ease_u), 2)
        elif vb["elbow_deg"] is not None:
            el_out = round(float(vb["elbow_deg"]), 2)
        elif va["elbow_deg"] is not None:
            el_out = round(float(va["elbow_deg"]), 2)

        # State interpolation with smooth manifestation/retraction transitions
        is_growing = (mt > va["manifest_t"] + 1e-3) or (vb["state"] == "manifesting" and mt < 0.96)
        is_shrinking = (rt > va["retract_t"] + 1e-3) or (vb["state"] == "retracted" and rt > 0.04)

        if rt >= 0.95 or mt <= 0.05:
            state_out = "retracted"
        elif is_growing and mt < 0.94:
            state_out = "manifesting"
            any_manifesting = True
            max_shimmer = max(max_shimmer, _clamp01(4.0 * mt * (1.0 - mt) * 1.15))
        elif is_shrinking and rt > 0.06:
            state_out = "retracted"
            any_retracting = True
            max_shimmer = max(max_shimmer, _clamp01(4.0 * rt * (1.0 - rt) * 1.15))
        else:
            st_a, st_b = va["state"], vb["state"]
            if st_a in ("retracted", "manifesting") and st_b not in ("retracted", "manifesting"):
                state_out = st_b
            elif st_b in ("retracted", "manifesting") and st_a not in ("retracted", "manifesting"):
                state_out = st_a
            else:
                state_out = st_a if ease_u < 0.5 else st_b
            if state_out == "manifesting" and 0.05 < mt < 0.95:
                any_manifesting = True
                max_shimmer = max(max_shimmer, _clamp01(4.0 * mt * (1.0 - mt) * 1.15))

        if rt < 0.95 and mt > 0.05:
            visible_count += 1

        spec_out: Dict[str, Any] = {
            "state": state_out,
            "retract_t": round(rt, 4),
            "manifest_t": round(mt, 4),
            "phase_offset": round(_lerp(va["phase_offset"], vb["phase_offset"], ease_u), 4),
            "speed_mult": round(_lerp(va["speed_mult"], vb["speed_mult"], ease_u), 4),
            "state_blend": round(ease_u, 4),
        }
        if (
            va["state"] in ("strike", "parry", "guard", "windup", "idle")
            and vb["state"] in ("strike", "parry", "guard", "windup", "idle")
            and va["state"] != vb["state"]
            and 0.0 < ease_u < 1.0
            and state_out not in ("retracted", "manifesting")
        ):
            spec_out["state"] = vb["state"]
            spec_out["prev_state"] = va["state"]
            spec_out["transition_t"] = round(ease_u, 4)
        if sh_out is not None and (va["has_sh"] or vb["has_sh"]):
            spec_out["shoulder_deg"] = sh_out
        if el_out is not None and (va["has_el"] or vb["has_el"]):
            spec_out["elbow_deg"] = el_out
        if va.get("has_wrist") or vb.get("has_wrist"):
            spec_out["wrist_angle_deg"] = round(_lerp(va.get("wrist_off", 0.0), vb.get("wrist_off", 0.0), ease_u), 1)
        if va["has_weapon"] and vb["has_weapon"]:
            spec_out["weapon"] = va["weapon"] if ease_u < 0.5 else vb["weapon"]
        elif vb["has_weapon"]:
            spec_out["weapon"] = vb["weapon"]
        elif va["has_weapon"]:
            spec_out["weapon"] = va["weapon"]

        directives_out[idx] = spec_out

    if any_manifesting and any_retracting:
        eff_mode = "both"
    elif any_manifesting:
        eff_mode = "manifest"
    elif any_retracting:
        eff_mode = "retract"
    else:
        eff_mode = transition_mode

    return {
        "t": round(t_safe, 4),
        "segment_index": seg_idx,
        "local_u": round(raw_u, 4),
        "ease_u": round(ease_u, 4),
        "arm_count": round(interp_arm_count, 3),
        "visible_arm_count": visible_count,
        "max_arm_count": max_arm_count,
        "transition_mode": eff_mode,
        "shimmer_intensity": round(max_shimmer, 4),
        "directives": directives_out,
        "beat_label": (kf_a["label"] if ease_u < 0.5 else kf_b["label"]) or kf_b["label"] or kf_a["label"],
    }


def per_arm_timeline_frame(
    canon: Optional[Union[str, Callable[..., Any]]] = None,
    keyframes: Optional[Sequence[Any]] = None,
    t: float = 0.5,
    preset: Optional[str] = None,
    view: str = "3/4",
    facing: int = 1,
    width: int = 1280,
    height: int = 720,
    weapons: Optional[Union[Sequence[Optional[str]], Dict[int, Optional[str]]]] = None,
    shimmer: bool = True,
    include_fx: bool = True,
    bg: str = PARCHMENT_WARM,
    uid: Optional[str] = None,
    title_badge: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Render a standalone zero-clipping SVG frame driven by a multi-beat keyframed per-arm timeline.

    Supports either custom `keyframes=[(t, arm_count, per_arm_directives), ...]` OR any of the
    3 built-in cinematic presets (`durga_escalate_to_8arm_barrage`,
    `shiva_tandava_4arm_weapon_cycle`, `ravana_10arm_manifest_dominance`) across
    `front`, `3/4`, and `side` views with cubic ease-in-out interpolation, golden manifestation
    / retraction shimmer waves, clean shoulder sockets, and NaN/Inf phase safety.
    """
    w = _safe_int(kwargs.get("w", width), 1280, 240, 4096)
    h = _safe_int(kwargs.get("h", height), 720, 240, 4096)
    cam_pitch = kwargs.get("camera_pitch_deg", None)
    is_aerial = _is_aerial_view(view, camera_pitch_deg=cam_pitch)
    aerial_v, aerial_pitch = _resolve_aerial_view(view, camera_pitch_deg=cam_pitch) if is_aerial else ("", 0.0)
    v = "front" if is_aerial else _norm_view(view)
    fd = _norm_facing(facing)
    t_safe = _clamp01(_safe_float(t, 0.5, 0.0, 1.0))
    armour_arg = kwargs.get("armour", None)
    chest_armour_arg = kwargs.get("chest_armour", None)

    preset_cfg: Optional[Dict[str, Any]] = None
    if preset is not None:
        pk = str(preset).strip().lower().replace("-", "_").replace(" ", "_")
        preset_cfg = PER_ARM_TIMELINE_PRESETS.get(pk)
    if keyframes is None and preset_cfg is None:
        preset_cfg = PER_ARM_TIMELINE_PRESETS["durga_escalate_to_8arm_barrage"]

    resolved_kfs = keyframes if keyframes is not None else (preset_cfg["keyframes"] if preset_cfg else [])
    eff_canon: Union[str, Callable[..., Any]] = (
        canon if canon is not None else (preset_cfg["canon"] if preset_cfg else "durga")
    )

    # First pass to determine max_arm_count needed across the timeline
    probe_interp = interpolate_arm_timeline(resolved_kfs, t=t_safe)
    max_arms = _safe_int(probe_interp["max_arm_count"], 8, 1, 20)

    canon_name, builder, raw_arms, sw = _probe_canon_rig(
        eff_canon, view=v, facing=fd,
        num_arms=max_arms if str(eff_canon).lower() in ("ravana", "dashagriva") else None,
        armour=armour_arg, chest_armour=chest_armour_arg,
    )
    _tl_kw: Dict[str, Any] = {"uid": _uid("tlp"), "view": v, "facing": fd}
    if armour_arg is not None:
        _tl_kw["armour"] = armour_arg
    if chest_armour_arg is not None:
        _tl_kw["chest_armour"] = chest_armour_arg
    _tl_fig = builder(**_filter_builder_kwargs(builder, _tl_kw))
    tl_arm_prof = _detect_armour_pauldron_profile(
        _tl_fig, canon_name=canon_name, armour=armour_arg, chest_armour=chest_armour_arg, sw=sw
    )
    tl_pld_out = float(tl_arm_prof["pauldron_out_px"]) if tl_arm_prof["has_pauldrons"] else 0.0
    work_arms = _build_neutral_guard_arms(raw_arms, view=v, facing=fd, sw=sw, unarmed=False)

    # Expand arm rig cleanly to max_arms so all slots have stable shoulder sockets
    if len(work_arms) < max_arms:
        if max_arms > 10:
            work_arms = manifest_epic_arms_fan(
                work_arms, target_arm_count=max_arms, manifest_t=1.0, weapons=weapons,
                shimmer=False, view=v, facing=fd, sw=sw, uid=uid,
            )
        else:
            work_arms = manifest_extra_arms(
                work_arms, target_arm_count=max_arms, manifest_t=1.0, weapons=weapons,
                shimmer=False, view=v, facing=fd, sw=sw, uid=uid,
            )
    elif len(work_arms) > max_arms:
        work_arms = work_arms[:max_arms]

    # Interpolate with full base_arms context
    interp = interpolate_arm_timeline(resolved_kfs, t=t_safe, default_arm_count=len(work_arms), base_arms=work_arms)

    # For active combat states (strike/parry/windup), let _pose_arm_for_directive drive live weapon arcs
    # cleanly while preserving smooth cubic ease-in-out shoulder/elbow angles for guard/idle/manifesting
    render_dirs: Dict[int, Dict[str, Any]] = {}
    for idx, d in interp["directives"].items():
        d_copy = dict(d)
        if d_copy.get("state") in ("strike", "parry", "windup"):
            d_copy.pop("shoulder_deg", None)
            d_copy.pop("elbow_deg", None)
        render_dirs[idx] = d_copy

    res = apply_per_arm_directives(
        work_arms,
        directives=render_dirs,
        phase=t_safe,
        view=v,
        facing=fd,
        sw=sw,
        include_fx=include_fx,
        shimmer=shimmer,
        uid=(f"{uid}_dir" if uid else None),
        pauldron_clearance=tl_pld_out,
        armour_profile=tl_arm_prof,
    )

    back_bloom = ""
    front_fx = str(res.get("fx_svg") or "")
    shim_i = float(interp.get("shimmer_intensity", 0.0))
    if shimmer and shim_i > 0.04:
        n_rings = 2 if max_arms >= 8 else 1
        back_bloom = epic_lotus_socket_bloom_svg(
            sw=sw,
            manifest_t=_clamp01(0.25 + 0.70 * shim_i),
            arm_count=max(2, res["visible_count"]),
            rings=n_rings,
            view=v,
            facing=fd,
            scale=0.95,
            uid=uid,
        )
        if not res.get("shimmer_svg"):
            sh_mode = interp.get("transition_mode", "manifest")
            if sh_mode not in ("manifest", "retract", "both"):
                sh_mode = "manifest"
            front_fx += arm_retraction_shimmer_svg(
                sw=sw,
                retract_t=_clamp01(0.5 * shim_i + 0.25),
                view=v,
                facing=fd,
                retracted_count=max(2, max_arms - min(2, res["visible_count"])),
                scale=1.0,
                uid=uid,
                mode=sh_mode,
            )

    has_strike = any(st.get("state") == "strike" for st in res["arm_states"].values())
    has_manifest = any(st.get("state") == "manifesting" for st in res["arm_states"].values())
    pose_dict: Dict[str, Any] = {
        "arms": res["arms"],
        "legs": _combat_legs(canon_name, view=v, stance="lunge" if has_strike else "guard"),
        "tilt": round(fd * (2.2 if has_strike else (0.8 if has_manifest else 0.0)), 2),
        "head_tilt": round(fd * (-1.1 if has_strike else 0.0), 2),
        "expression": "angry" if (has_strike or canon_name in ("ravana", "dashagriva")) else "stern",
        "mouth": "grit" if (has_strike or has_manifest) else "neutral",
        "unarmed": False,
    }

    view_tag = aerial_v.upper() if is_aerial else v.upper()
    if title_badge is None:
        badge = (
            f"{canon_name.upper()} · TIMELINE t={t_safe:.2f} "
            f"({res['visible_count']}/{max_arms} ARMS) [{view_tag}]"
        )
    else:
        badge = str(title_badge)

    if is_aerial:
        act_ids = [idx for idx, st in res["arm_states"].items() if st.get("state") == "strike"]
        sh_mode = interp.get("transition_mode", "manifest")
        if sh_mode not in ("manifest", "retract", "both"):
            sh_mode = "manifest"
        ae_rt = _clamp01(shim_i) if shim_i > 0.04 else 0.0
        return _render_aerial_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_dict,
            aerial_view=aerial_v,
            pitch_deg=aerial_pitch,
            facing=fd,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            title_badge=badge,
            phase=t_safe,
            mode="slash" if has_strike else "parry",
            active_indices=act_ids,
            arm_states=res["arm_states"],
            include_fx=include_fx,
            include_shimmer=shimmer,
            retract_t=ae_rt,
            shimmer_mode=sh_mode,
            armour=armour_arg,
            chest_armour=chest_armour_arg,
        )

    return _render_epic_fan_fighter_svg(
        canon_name=canon_name,
        builder=builder,
        pose_dict=pose_dict,
        back_fx_design_svg=back_bloom,
        front_fx_design_svg=front_fx,
        view=v,
        facing=fd,
        width=w,
        height=h,
        bg=bg,
        uid=uid,
        title_badge=badge,
        armour=armour_arg,
        chest_armour=chest_armour_arg,
    )


# ---------------------------------------------------------------------------
# 3. Unified Standalone Frame & Catalog Sheet Renderers
# ---------------------------------------------------------------------------

def selective_arm_frame(
    width: int = 1280,
    height: int = 720,
    mode: str = "thrust",
    canon: Union[str, Callable[..., Any]] = "durga",
    active_weapon: Union[str, int, Sequence[Union[str, int]]] = "trishula",
    phase: float = 0.5,
    view: str = "side",
    facing: int = 1,
    locked_weapons: Optional[Sequence[Union[str, int]]] = None,
    punch_arm: Union[str, int] = "front_right",
    defender_canon: Union[str, Callable[..., Any]] = "mahisha",
    grasp_hands: int = 1,
    fire_arrow: bool = True,
    bg: str = PARCHMENT_WARM,
    include_fx: bool = True,
    uid: Optional[str] = None,
    num_arms: Optional[int] = None,
    retract_other_arms: bool = False,
    retract_t: float = 1.0,
    **kwargs: Any,
) -> str:
    """Render a full standalone SVG frame for any of the 7 `SELECTIVE_ARM_MOVES`.

    Set `retract_other_arms=True` (with `retract_t` in `0.0..1.0`) to smoothly retract
    unused extra arms with warm-gold shoulder dissolve shimmer.
    """
    _raw_w = kwargs.get("w", width)
    _raw_h = kwargs.get("h", height)
    try:
        w = max(16, int(round(float(_raw_w)))) if math.isfinite(float(_raw_w)) else 1280
    except (TypeError, ValueError):
        w = 1280
    try:
        h = max(16, int(round(float(_raw_h)))) if math.isfinite(float(_raw_h)) else 720
    except (TypeError, ValueError):
        h = 720
    mv = _norm_move(kwargs.get("move", mode))
    include_shimmer = bool(kwargs.get("include_shimmer", True))
    cam_pitch = kwargs.get("camera_pitch_deg", None)
    is_aerial = _is_aerial_view(view, camera_pitch_deg=cam_pitch)
    aerial_v, aerial_pitch = _resolve_aerial_view(view, camera_pitch_deg=cam_pitch) if is_aerial else ("", 0.0)
    eff_v = "front" if is_aerial else view
    u_safe = _clamp01(_safe_float(phase, 0.5, 0.0, 1.0))

    if mv in _WEAPON_MOVES:
        if retract_other_arms:
            return retract_extra_arms_frame(
                canon=canon,
                active_weapon=active_weapon,
                retract_t=retract_t,
                phase=u_safe,
                mode=mv,
                view=view,
                width=w,
                height=h,
                facing=facing,
                defender_canon=kwargs.get("duel_defender_canon", None),
                include_shimmer=include_shimmer,
                bg=bg,
                uid=uid,
                include_fx=include_fx,
                num_arms=num_arms,
                camera_pitch_deg=cam_pitch,
            )
        res = selective_arm_attack(
            canon=canon,
            active_weapon=active_weapon,
            move=mv,
            phase=u_safe,
            view=eff_v,
            locked_weapons=locked_weapons,
            facing=facing,
            include_fx=include_fx,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            num_arms=num_arms,
            render_svg=not is_aerial,
        )
        if is_aerial:
            canon_name, builder, _, _ = _probe_canon_rig(canon, view="front", facing=facing, num_arms=num_arms)
            wp_lbl = "+".join(str(x).upper() for x in active_weapon) if isinstance(active_weapon, (list, tuple, set)) else str(active_weapon).upper()
            return _render_aerial_fighter_svg(
                canon_name=canon_name,
                builder=builder,
                pose_dict=res["pose_dict"],
                aerial_view=aerial_v,
                pitch_deg=aerial_pitch,
                facing=facing,
                width=w,
                height=h,
                bg=bg,
                uid=uid,
                title_badge=f"{canon_name.upper()} · {wp_lbl} {mv.replace('_', ' ').upper()} [{aerial_v.upper()}]",
                phase=u_safe,
                mode=mv,
                active_indices=res.get("active_indices"),
                include_fx=include_fx,
                include_shimmer=False,
                retract_t=0.0,
            )
        return str(res["svg"])

    if mv == "unarmed_punch":
        res = multi_arm_unarmed_punch(
            canon=canon,
            phase=u_safe,
            punch_arm=punch_arm,
            view=eff_v,
            facing=facing,
            include_fx=include_fx,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            num_arms=num_arms,
            render_svg=(not retract_other_arms and not is_aerial),
        )
        if not retract_other_arms and not is_aerial:
            return str(res["svg"])
        rt = _clamp01(_safe_float(retract_t, 1.0, 0.0, 1.0)) if retract_other_arms else 0.0
        canon_name, builder, _, sw = _probe_canon_rig(canon, view=eff_v, facing=facing, num_arms=num_arms)
        keep_ids = list(res["active_indices"])
        if len(keep_ids) == 1 and len(res["arms"]) >= 2:
            p0 = keep_ids[0]
            opp = [i for i, a in enumerate(res["arms"]) if i != p0 and a.sd == -res["arms"][p0].sd and not getattr(a, "back", False)]
            if opp:
                keep_ids.append(opp[0])
        pose_d = dict(res["pose_dict"])
        if retract_other_arms:
            pose_d["arms"] = apply_arm_retraction(res["arms"], keep_indices=keep_ids, retract_t=rt, view=eff_v, facing=facing)
        if is_aerial:
            return _render_aerial_fighter_svg(
                canon_name=canon_name,
                builder=builder,
                pose_dict=pose_d,
                aerial_view=aerial_v,
                pitch_deg=aerial_pitch,
                facing=facing,
                width=w,
                height=h,
                bg=bg,
                uid=uid,
                title_badge=f"{canon_name.upper()} · UNARMED PUNCH ({len(pose_d['arms'])}/{len(res['arms'])} ARMS) [{aerial_v.upper()}]",
                phase=u_safe,
                mode="thrust",
                active_indices=[0] if pose_d["arms"] else [],
                include_fx=include_fx,
                include_shimmer=include_shimmer and retract_other_arms,
                retract_t=rt,
            )
        fx_s = str(res.get("fx_svg") or "")
        if include_shimmer and 0.05 < rt < 0.95:
            fx_s += arm_retraction_shimmer_svg(
                sw=sw, retract_t=rt, view=view, facing=facing,
                retracted_count=max(0, len(res["arms"]) - len(keep_ids)), scale=1.0, uid=uid, phase=u_safe,
            )
        return _render_single_fighter_svg(
            canon_name=canon_name, builder=builder, pose_dict=pose_d, fx_design_svg=fx_s,
            view=view, facing=facing, width=w, height=h, bg=bg, uid=uid,
            title_badge=f"{canon_name.upper()} · UNARMED PUNCH ({len(pose_d['arms'])}/{len(res['arms'])} ARMS) [{_norm_view(view).upper()}]",
        )

    if mv == "grasp_choke":
        res = multi_arm_grasp_choke(
            attacker_canon=canon,
            defender_canon=defender_canon,
            phase=u_safe,
            grasp_hands=grasp_hands,
            view=eff_v,
            facing=facing,
            include_fx=include_fx,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            num_arms=num_arms,
            render_svg=not is_aerial,
        )
        if is_aerial:
            canon_name, builder, _, _ = _probe_canon_rig(canon, view="front", facing=facing, num_arms=num_arms)
            return _render_aerial_fighter_svg(
                canon_name=canon_name,
                builder=builder,
                pose_dict=res.get("attacker_pose", {"arms": res.get("attacker_arms", [])}),
                aerial_view=aerial_v,
                pitch_deg=aerial_pitch,
                facing=facing,
                width=w,
                height=h,
                bg=bg,
                uid=uid,
                title_badge=f"{canon_name.upper()} · GRASP DUEL [{aerial_v.upper()}]",
                phase=u_safe,
                mode="thrust",
                active_indices=[0],
                include_fx=include_fx,
                include_shimmer=False,
                retract_t=0.0,
                defender_canon=defender_canon,
            )
        return str(res["svg"])

    res = multi_arm_two_hand_bow(
        canon=canon,
        phase=u_safe,
        fire_arrow=fire_arrow,
        view=eff_v,
        facing=facing,
        include_fx=include_fx,
        width=w,
        height=h,
        bg=bg,
        uid=uid,
        num_arms=num_arms,
        render_svg=(not retract_other_arms and not is_aerial),
    )
    if not retract_other_arms and not is_aerial:
        return str(res["svg"])
    rt = _clamp01(_safe_float(retract_t, 1.0, 0.0, 1.0)) if retract_other_arms else 0.0
    canon_name, builder, _, sw = _probe_canon_rig(canon, view=eff_v, facing=facing, num_arms=num_arms)
    keep_ids = list(res["active_indices"])
    pose_d = dict(res["pose_dict"])
    if retract_other_arms:
        pose_d["arms"] = apply_arm_retraction(res["arms"], keep_indices=keep_ids, retract_t=rt, view=eff_v, facing=facing)
    if is_aerial:
        return _render_aerial_fighter_svg(
            canon_name=canon_name,
            builder=builder,
            pose_dict=pose_d,
            aerial_view=aerial_v,
            pitch_deg=aerial_pitch,
            facing=facing,
            width=w,
            height=h,
            bg=bg,
            uid=uid,
            title_badge=f"{canon_name.upper()} · TWO-HAND BOW ({len(pose_d['arms'])}/{len(res['arms'])} ARMS) [{aerial_v.upper()}]",
            phase=u_safe,
            mode="thrust",
            active_indices=list(range(min(2, len(pose_d["arms"])))),
            include_fx=include_fx,
            include_shimmer=include_shimmer and retract_other_arms,
            retract_t=rt,
        )
    fx_s = str(res.get("fx_svg") or "")
    if include_shimmer and 0.05 < rt < 0.95:
        fx_s += arm_retraction_shimmer_svg(
            sw=sw, retract_t=rt, view=view, facing=facing,
            retracted_count=max(0, len(res["arms"]) - len(keep_ids)), scale=1.0, uid=uid, phase=u_safe,
        )
    return _render_single_fighter_svg(
        canon_name=canon_name, builder=builder, pose_dict=pose_d, fx_design_svg=fx_s,
        view=view, facing=facing, width=w, height=h, bg=bg, uid=uid,
        title_badge=f"{canon_name.upper()} · TWO-HAND BOW ({len(pose_d['arms'])}/{len(res['arms'])} ARMS) [{_norm_view(view).upper()}]",
    )


def _strip_outer_svg(svg_str: str) -> str:
    s = svg_str.strip()
    m_open = re.search(r"<svg\b[^>]*>", s, re.I)
    if m_open:
        s = s[m_open.end():]
    m_close = re.search(r"</svg\s*>\s*$", s, re.I)
    if m_close:
        s = s[:m_close.start()]
    return s


def _namespace_svg_ids(svg_body: str, prefix: str) -> str:
    """Prefix all local SVG id/url(#...)/href="#..." references so embedded panels have ZERO duplicate IDs."""
    found = set(re.findall(r'\bid="([^"]+)"', svg_body))
    if not found:
        return svg_body
    out = svg_body
    for old_id in sorted(found, key=len, reverse=True):
        new_id = f"{prefix}_{old_id}"
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f"url(#{old_id})", f"url(#{new_id})")
        out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
    return out


def render_selective_arm_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: Optional[str] = None,
) -> str:
    """Render a full standalone 1920x1080 warm-crayon catalog sheet showcasing all 7
    `SELECTIVE_ARM_MOVES` across `front`, `3/4`, and `side` views (or a single forced `view`)."""
    w = max(240, int(width))
    h = max(240, int(height))
    pad = 24
    header_h = 84
    cols, rows = 4, 2
    gap = 18
    cell_w = (w - 2 * pad - (cols - 1) * gap) // cols
    cell_h = (h - header_h - pad - (rows - 1) * gap) // rows

    forced_v = _norm_view(view) if view is not None else None
    v1 = forced_v or "3/4"
    v2 = forced_v or "front"
    v3 = forced_v or "side"
    v4 = forced_v or "3/4"
    v5 = forced_v or "front"
    v6 = forced_v or "3/4"
    v7 = forced_v or "side"

    panels: List[Tuple[str, str, str, Dict[str, Any]]] = [
        ("1. THRUST", f"Durga · Trishula Active [{v1.upper()}]", "thrust",
         {"canon": "durga", "active_weapon": "trishula", "phase": 0.55, "view": v1}),
        ("2. SLASH", f"Kali · Khadga Active [{v2.upper()}]", "slash",
         {"canon": "kali", "active_weapon": "khadga", "phase": 0.52, "view": v2}),
        ("3. OVERHEAD STRIKE", f"Shiva · Trishula Active [{v3.upper()}]", "overhead_strike",
         {"canon": "shiva", "active_weapon": "trishula", "phase": 0.56, "view": v3}),
        ("4. PARRY", f"Vishnu · Gada Active [{v4.upper()}]", "parry",
         {"canon": "vishnu", "active_weapon": "gada", "phase": 0.52, "view": v4}),
        ("5. UNARMED PUNCH", f"Durga · Bare-Hand Punch [{v5.upper()}]", "unarmed_punch",
         {"canon": "durga", "punch_arm": "front_right", "phase": 0.54, "view": v5}),
        ("6. GRASP / CHOKE", f"Durga vs Mahisha · Grasp [{v6.upper()}]", "grasp_choke",
         {"canon": "durga", "defender_canon": "mahisha", "grasp_hands": 1, "phase": 0.58, "view": v6}),
        ("7. TWO-HAND BOW", f"Chandika · 2-Hand Bow [{v7.upper()}]", "two_hand_bow",
         {"canon": "chandika", "fire_arrow": True, "phase": 0.72, "view": v7}),
    ]

    hdr_view = f"VIEW: {forced_v.upper()}" if forced_v else "3-VIEW PARITY: FRONT · 3/4 · SIDE"
    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PARCHMENT_BASE}" stroke="none"/>',
        # Header banner
        f'<rect x="{pad}" y="14" width="{w - 2 * pad}" height="56" rx="14" '
        f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.6"/>',
        f'<text x="{pad + 24}" y="49" font-family="Georgia, serif" font-size="24" font-weight="bold" '
        f'fill="{INK_CHARCOAL}">KIT v26.0.0 · SELECTIVE MULTI-ARM CONTROL CATALOG ({hdr_view})</text>',
        f'<text x="{w - pad - 24}" y="48" text-anchor="end" font-family="Georgia, serif" font-size="14" '
        f'fill="{PLUM_MAUVE}">100% Locked Non-Active Arms · 2.5D Multi-View · Warm-Crayon Palette</text>',
    ]

    for idx, (title, subtitle, mv, kw) in enumerate(panels):
        col = idx % cols
        row = idx // cols
        x = pad + col * (cell_w + gap)
        y = header_h + row * (cell_h + gap)
        inner_h = max(1, cell_h - 46)

        panel_svg = selective_arm_frame(
            width=cell_w,
            height=inner_h,
            mode=mv,
            uid=f"cat_{idx}_{mv[:4]}",
            **kw,
        )
        inner_body = _namespace_svg_ids(_strip_outer_svg(panel_svg), f"p{idx}")
        clip_id = _uid("catclip")

        parts.append(
            f'<defs><clipPath id="{clip_id}">'
            f'<rect x="0" y="0" width="{cell_w}" height="{inner_h}" rx="10"/>'
            f"</clipPath></defs>"
            f'<g transform="translate({x} {y})">'
            f'<rect x="0" y="0" width="{cell_w}" height="{cell_h}" rx="12" '
            f'fill="{PARCHMENT_IVORY}" stroke="{INK_CHARCOAL}" stroke-width="2.4"/>'
            f'<g clip-path="url(#{clip_id})">{inner_body}</g>'
            f'<rect x="0" y="{inner_h}" width="{cell_w}" height="46" rx="0" '
            f'fill="{PARCHMENT_AGED}" stroke="none"/>'
            f'<line x1="0" y1="{inner_h}" x2="{cell_w}" y2="{inner_h}" stroke="{SANDSTONE}" stroke-width="1.8"/>'
            f'<text x="14" y="{inner_h + 19}" font-family="Georgia, serif" font-size="13" font-weight="bold" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(title)}</text>'
            f'<text x="14" y="{inner_h + 36}" font-family="Georgia, serif" font-size="11.5" '
            f'fill="{PLUM_MAUVE}">{_xml_escape(subtitle)}</text>'
            f"</g>"
        )

    # 8th cell: Architecture & Lock Guarantee Summary Card
    sx = pad + 3 * (cell_w + gap)
    sy = header_h + 1 * (cell_h + gap)
    notes = (
        "SELECTIVE MULTI-ARM GUARANTEES",
        "• Zero movement on locked weapon arms",
        "• Exact FK tip-anchored warm-crayon trails",
        "• Full 3-View Parity: front, 3/4, side",
        "• Unarmed punch, respectful grasp/choke",
        "• Two-hand divine bow + empty extra arms",
        "• 10.00/10 strict warm-crayon palette",
    )
    parts.append(
        f'<g transform="translate({sx} {sy})">'
        f'<rect x="0" y="0" width="{cell_w}" height="{cell_h}" rx="12" '
        f'fill="{PARCHMENT_WARM}" stroke="{INK_CHARCOAL}" stroke-width="2.4"/>'
        f'<rect x="18" y="18" width="{max(1, cell_w - 36)}" height="38" rx="8" fill="{GOLD_SHIN}" opacity="0.35"/>'
        f'<text x="30" y="42" font-family="Georgia, serif" font-size="14" font-weight="bold" '
        f'fill="{INK_CHARCOAL}">{notes[0]}</text>'
    )
    for n_i, line in enumerate(notes[1:], 1):
        parts.append(
            f'<text x="26" y="{54 + n_i * 42}" font-family="Georgia, serif" font-size="13.5" '
            f'fill="{INK_CHARCOAL}">{_xml_escape(line)}</text>'
        )
    # Warm-crayon palette swatch strip at bottom of legend card
    swatches = (INK_CHARCOAL, PARCHMENT_WARM, GOLD_SHIN, BURNT_ORANGE, VERMILION_CLAY, PLUM_MAUVE)
    for sw_i, sw_col in enumerate(swatches):
        parts.append(
            f'<rect x="{26 + sw_i * 58}" y="{cell_h - 62}" width="46" height="32" rx="6" '
            f'fill="{sw_col}" stroke="{INK_CHARCOAL}" stroke-width="1.8"/>'
        )
    parts.append("</g></svg>")
    return "".join(parts)


__all__ = [
    "__version__",
    "KIT_VERSION",
    "ON_TWOS_HZ",
    "SELECTIVE_ARM_MOVES",
    "PER_ARM_STATES",
    "USAGE_NOTES",
    "apply_arm_retraction",
    "arm_retraction_shimmer_svg",
    "manifest_extra_arms",
    "apply_per_arm_directives",
    "per_arm_control_frame",
    "retract_extra_arms_frame",
    "selective_arm_attack",
    "multi_arm_unarmed_punch",
    "multi_arm_grasp_choke",
    "multi_arm_two_hand_bow",
    "selective_arm_frame",
    "render_selective_arm_catalog_sheet",
    "WAVE_RIPPLE_DIRECTIONS",
    "EPIC_ARM_FAN_PRESETS",
    "epic_lotus_socket_bloom_svg",
    "manifest_epic_arms_fan",
    "epic_arms_fan_frame",
    "retract_to_focus",
    "apply_wave_ripple_choreography",
    "wave_ripple_arms_frame",
    "PER_ARM_TIMELINE_PRESETS",
    "TIMELINE_PRESETS",
    "interpolate_arm_timeline",
    "per_arm_timeline_frame",
]
