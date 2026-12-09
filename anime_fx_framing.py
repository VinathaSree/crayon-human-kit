"""anime_fx_framing.py — Dramatic Anime Framing Cuts & Living Foreground Atmosphere Overlays.

Part of Kit v16.0.0 Anime FX Studio (Lane 03).
100% native warm-crayon / Indian folk-art palette compliant:
zero harsh digital black, zero harsh digital white, zero neon RGBs, zero cold cyan.

Every function returns a self-contained SVG `<g>` fragment clipped cleanly inside
`0..w, 0..h`, with every `<defs>` element ID strictly prefixed with `uid`.

Public API:
  1. `eye_cut_in_bar(w, h, t=0.5, deity="shiva_trinetra", y_ratio=0.42, height_ratio=0.18, tilt_deg=-4.5, uid="eye")`
     Classic anime horizontal/diagonal slash-panel flashing across the frame with
     bold double gold-and-ink borders, internal speed streaks, and a 2.5D hand-drawn
     close-up of the deity's eyes (6 presets: shiva_trinetra, kali_fierce,
     chandika_wrath, arjuna_focus, rama_calm, ravana_rage).
  2. `mood_flash_cut(w, h, t=0.5, style="vermilion_wrath", caption_safe_y=0.84, uid="mfc")`
     Dramatic anime emotional shift overlay: radial vignette wash, diagonal ink-brush
     bands, and floating energy motes (`vermilion_wrath`, `twilight_omen`, `golden_darshan`).
  3. `falling_petals(w, h, t=0.0, kind="marigold", count=18, seed=7, uid="pet")`
     Smoothly drifting & rotating 2.5D foreground petals (`marigold`, `lotus`, `ashoka`)
     with deterministic sinusoidal sway wrapping cleanly inside `0..w, 0..h`.
  4. `battle_embers(w, h, t=0.0, count=24, seed=11, uid="emb")`
     Rising warm saffron/vermilion/gold glowing embers and curling ash flecks.
  5. `monsoon_rain_streaks(w, h, t=0.0, count=28, angle_deg=-16.0, seed=19, uid="rain")`
     Two-depth-plane warm-parchment & muted-slate diagonal monsoon rain streaks
     with occasional ground-splash arcs.
  6. `sanctum_god_rays(w, h, t=0.0, rays=5, tone="golden_hour", uid="ray")`
     Diagonal sunlit temple/forest light shafts with gently drifting warm golden dust motes.
  7. `kaneda_light_trail_ribbons(w, h, t=0.5, preset="chariot_charge", strands=5, echo_streaks=8, ...)`
     Sweeping tapered warm-gold/vermilion/ivory Kaneda/Akira multi-strand light-trail ribbons
     with motion-echo streaks for celestial dashes, chariot charges, and weapon swings.
  8. `dynamic_speedlines(w, h, t=0.0, mode="radial", focal_x=0.5, focal_y=0.48, safe_radius_ratio=0.26, ...)`
     Tapered ink-and-amber anime concentration lines (*shuchu-sen*) and kinetic edge streaks
     with focal-point targeting, animated phase shimmer, face-safe aperture, and action vignettes.
  9. `akira_light_trail_ribbons(w, h, t=0.5, preset="chariot_rush", strands=6, echo_streaks=10, perspective=1.0, ...)`
     Perspective-tapering Akira/Kaneda luminous warm-gold/saffron/vermilion light ribbons for
     high-speed weapon sweeps (`weapon_sweep`), war chariot rushes (`chariot_rush`), and Garuda dives (`garuda_dive`).
 10. `focus_lines(...)` & `rush_speedlines(...)`
     Dynamic perspective speedline tunnels (*shuchu-sen*) and kinetic rush speedlines with variable
     hand-inked stroke taper, deterministic crayon wobble, and face-safe apertures.
 11. `comic_emote(...)`, `comic_sweat_drop(...)`, `shock_lightning_bolt(...)`, `anger_vein_pulse(...)`, `sparkle_wonder(...)`
     Crisp Shin-chan / anime comic emotion accents in warm-crayon tones (zero cold cyan, zero pure white/black).
 12. `manga_split_panel_frame(w, h, t=0.5, panels=2, left_theme="hero_gold", right_theme="asura_crimson", ...)`
     Dramatic diagonal 2-panel or 3-panel versus-clash manga split screen with bold hand-drawn warm-sepia
     ink lightning gutter, warm parchment tooth, opposing rush streaks, and optional clash spark burst.
 13. `kinetic_vignette_pressure(w, h, t=0.5, tone="sepia_standoff", safe_radius_ratio=0.38, ...)`
     Hand-drawn trembling warm-sepia ink pressure vignette lines around the screen perimeter for high-tension
     pre-strike standoffs and divine wrath reveals (strictly honoring `safe_radius_ratio >= 0.36`).
"""

from __future__ import annotations

import itertools as _w4_it
_W4_UID_SEQ = _w4_it.count(1)


def _w4_uid(uid: str, default_prefix: str) -> str:
    if uid is None or uid == default_prefix:
        return f"{default_prefix}_{next(_W4_UID_SEQ)}"
    return str(uid)


import math
import re
from typing import Any, Callable, Dict, List, Tuple

__all__ = [
    "DEITY_PRESETS",
    "MOOD_STYLES",
    "PETAL_KINDS",
    "GOD_RAY_TONES",
    "LIGHT_TRAIL_PRESETS",
    "SPEEDLINE_MODES",
    "SPEEDLINE_TONES",
    "COMIC_EMOTE_KINDS",
    "FRAMING_FX",
    "USAGE_NOTES",
    "eye_cut_in_bar",
    "mood_flash_cut",
    "falling_petals",
    "battle_embers",
    "monsoon_rain_streaks",
    "sanctum_god_rays",
    "kaneda_light_trail_ribbons",
    "akira_light_trail_ribbons",
    "dynamic_speedlines",
    "focus_lines",
    "rush_speedlines",
    "comic_emote",
    "comic_sweat_drop",
    "shock_lightning_bolt",
    "anger_vein_pulse",
    "sparkle_wonder",
    "SPLIT_PANEL_THEMES",
    "VIGNETTE_PRESSURE_TONES",
    "manga_split_panel_frame",
    "kinetic_vignette_pressure",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Anchors (verified against palette_audit.py)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"       # Primary warm indigo crayon ink
INK_DEEP = "#1f1840"         # Deep figure outline ink
INK_PLUM = "#221638"         # Deep plum shadow ink
SEPIA_UMBER = "#2c1d12"      # Warm sepia-umber woodcut ink
ESPRESSO = "#2b2220"         # Warm dark espresso
PLUM_SHADOW = "#5d4466"      # Cool-warm cast shadow
COSMIC_VOID = "#181428"      # Deep warm cosmic vignette

PARCHMENT = "#f4ead6"        # Primary warm storybook paper
AGED_PARCHMENT = "#efe2c6"   # Secondary parchment
IVORY_HI = "#faf2dc"         # Soft ivory highlight
BUTTER_CREAM = "#fff8dc"     # Warm specular / halo highlight
AURA_CREAM = "#fff4ca"       # Rim / ember incandescent core
SOLAR_HALO = "#fffbe0"       # Soft solar core
GOLD_GLINT = "#fff3c0"       # Bright gold glint

TEMPLE_GOLD = "#e0b44a"      # Temple brass / gold midtone
BRIGHT_GOLD = "#e8c05c"      # Sunlit gold highlight
RICH_GOLD = "#e8b838"        # Crown gold midtone
ANTIQUE_GOLD = "#c8a04a"     # Weathered gold
DEEP_GOLD = "#9c6b1c"        # Shaded gold
BURNISHED_GOLD = "#8c5c16"   # Deep burnished gold
DIVINE_AMBER = "#ffe27a"     # Warm aura glow

SAFFRON = "#e8a13a"          # Warm saffron
MARIGOLD = "#e8a21e"         # Marigold ochre
SACRED_FLAME = "#e87a24"     # Sacred fire orange
EMBER_VERMILION = "#d95c26"  # Deep fire orange
VERMILION = "#e8372f"        # Bright vermilion / sindoor
TERRACOTTA = "#c94236"       # Terracotta vermilion
CRIMSON_SILK = "#c0392b"     # Deep crimson
KUMKUM = "#8e2a22"           # Deep folk kumkum red

LOTUS_ROSE = "#d1446a"       # Muted lotus rose
LOTUS_MID = "#e27a92"        # Soft rose petal midtone
LOTUS_BLUSH = "#ffd6e8"      # Soft petal highlight

NIGHT_ZENITH = "#142044"     # Night indigo zenith
NIGHT_MID = "#28386e"        # Night sky mid
NIGHT_HORIZON = "#48528a"    # Night horizon slate
SUTALA_INDIGO = "#242454"    # Deep twilight indigo
SUTALA_PLUM = "#644474"      # Twilight plum
SUTALA_EMBER = "#e59f58"     # Twilight warm ember
CELESTIAL_LILAC = "#b88cc8"  # Omen / divine lavender

WARM_SILVER = "#c9cedc"      # Rain / moon silver
STEEL_SLATE = "#aeb8cc"      # Mid-plane rain slate
IRON_DUSK = "#8f9ab0"        # Far-plane rain slate
MOON_BEAM = "#c8dcff"        # Soft moonlight shaft
MOON_GLOW = "#e2ecff"        # Moon halo
MORNING_PEACH = "#f9d6a0"    # Dawn incense peach
MORNING_HAZE = "#f6e2c0"     # Warm haze

BARK_UMBER = "#8a5a2c"       # Warm bark / ash mid
ASH_DARK = "#4a3022"         # Roasted ash shadow

# Warm-safe periwinkle-slate sweat-drop palette (H ~214-219 deg, S <= 0.41; zero cold cyan)
SWEAT_SHADOW = "#566a90"     # Shaded slate-periwinkle drop rim
SWEAT_MID = "#829ac0"        # Soft comic sweat-drop body
SWEAT_LIGHT = "#b8cae2"      # Highlighted sweat-drop plane
SWEAT_GLINT = "#e6ecf4"      # Warm-tinted specular glint

# ---------------------------------------------------------------------------
# Deterministic Helpers
# ---------------------------------------------------------------------------

def _safe_uid(uid: str, fallback: str) -> str:
    raw = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid or fallback))
    if not raw or not raw[0].isalpha():
        raw = f"{fallback}_{raw}"
    return raw


def _clamp(val: float, lo: float, hi: float) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return lo
    if not math.isfinite(vf):
        return hi if vf > 0.0 else lo
    return lo if vf < lo else (hi if vf > hi else vf)


def _clamp01(u: float) -> float:
    return _clamp(u, 0.0, 1.0)


def _finite(val: float, default: float = 0.0) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return default
    return vf if math.isfinite(vf) else default


def _finite_t(val: float) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(vf):
        return 1.0 if vf > 0.0 else 0.0
    return vf


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(idx: int, seed: int = 1, salt: int = 0) -> float:
    """Deterministic pseudo-random float in [0, 1) without touching global RNG."""
    v = math.sin(idx * 127.1 + seed * 311.7 + salt * 74.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{v:.2f}"


# ---------------------------------------------------------------------------
# v59 Track B Helpers: 12 Hz On-Twos Shimmer, Crown-Safe Radial Falloff & Sepia Taper
# ---------------------------------------------------------------------------

def _on_twos_phase(tf: float, hz: float = 12.0) -> float:
    """Quantize continuous time `tf` to clean 12 Hz on-twos steps for organic anime shimmer."""
    tf_c = _finite_t(tf)
    steps = max(1.0, float(hz))
    return math.floor(tf_c * steps + 1e-9) / steps


def _on_twos_shimmer(tf: float, idx: int, seed: int = 1, hz: float = 12.0) -> float:
    """Deterministic 12 Hz on-twos organic shimmer in [0.0, 1.0] without harsh frame-buzz."""
    q_t = _on_twos_phase(tf, hz=hz)
    h_phase = _hash01(idx, seed, 97) * math.tau
    wave = 0.5 + 0.5 * math.sin(q_t * math.tau * 2.0 + h_phase)
    grain = 0.88 + 0.12 * _hash01(idx * 7 + int(round(q_t * hz)), seed, 103)
    return _clamp01(wave * grain)


def _crown_safe_center(fx: float, fy: float, safe_r: float, crown_lift: float = 0.22) -> Tuple[float, float, float, float]:
    """Return elliptical face+crown safe-zone `(cx, cy, rx, ry)` protecting both face and mukuta crown."""
    sr = max(1.0, float(safe_r))
    cl = _clamp(crown_lift, 0.0, 0.45)
    return (fx, fy - sr * (cl * 0.48), sr * 1.02, sr * (1.0 + cl))


def _radial_safe_falloff(
    px: float,
    py: float,
    fx: float,
    fy: float,
    safe_r: float,
    feather_mult: float = 1.55,
    crown_lift: float = 0.22,
) -> float:
    """Smooth cubic radial falloff in [0.0, 1.0] outside the elliptical face+crown safe zone.

    Returns 0.0 strictly inside the face/crown safe zone, ramping smoothly to 1.0 at `feather_mult`.
    """
    if safe_r <= 1e-4:
        return 1.0
    scx, scy, rx, ry = _crown_safe_center(fx, fy, safe_r, crown_lift=crown_lift)
    d = math.hypot((px - scx) / max(1.0, rx), (py - scy) / max(1.0, ry))
    if d <= 1.0:
        return 0.0
    fm = max(1.08, float(feather_mult))
    if d >= fm:
        return 1.0
    return _ease_in_out((d - 1.0) / (fm - 1.0))


def _deflect_outside_crown_safe(
    px: float,
    py: float,
    fx: float,
    fy: float,
    safe_r: float,
    crown_lift: float = 0.24,
    margin: float = 1.08,
) -> Tuple[float, float, float]:
    """Smoothly deflect a particle outside the face+crown safe ellipse and return `(nx, ny, falloff_op)`."""
    if safe_r <= 1e-4:
        return (px, py, 1.0)
    scx, scy, rx, ry = _crown_safe_center(fx, fy, safe_r, crown_lift=crown_lift)
    ux = (px - scx) / max(1.0, rx)
    uy = (py - scy) / max(1.0, ry)
    d = math.hypot(ux, uy)
    if d < margin:
        if d < 1e-4:
            ang = 0.45
            ux, uy = math.cos(ang), math.sin(ang)
        else:
            ux, uy = ux / d, uy / d
        # Smooth radial push out to the feathered perimeter so particles flow around the crown
        push_d = margin + (margin - d) * 0.26
        nx = scx + ux * rx * push_d
        ny = scy + uy * ry * push_d
        # Soft feather fade so deflected particles never pop harshly at the halo edge
        op_scale = _clamp(0.28 + 0.52 * _ease_in_out(d / max(0.01, margin)), 0.24, 0.82)
        return (nx, ny, op_scale)
    falloff = _radial_safe_falloff(px, py, fx, fy, safe_r, feather_mult=1.58, crown_lift=crown_lift)
    return (px, py, 0.45 + 0.55 * falloff)


def _crown_safe_ray_radius(ang: float, safe_r: float, crown_lift: float = 0.22) -> float:
    """Exact radial clearance along angle `ang` from `(fx, fy)` clearing the upper mukuta crown."""
    sr = max(1.0, float(safe_r))
    # Upper hemisphere (-pi..0 in SVG y-down coords) gets smooth extra crown lift
    up_weight = max(0.0, -math.sin(ang))
    return sr * (1.04 + crown_lift * (up_weight ** 1.35))


def _sepia_taper_border_path(
    x0: float,
    y_edge: float,
    width: float,
    base_thick: float,
    sgn: float,
    seed: int,
    q_step: int,
    segs: int = 16,
) -> str:
    """Hand-drawn variable-weight sepia-ink tapered brush border ribbon along an eye-cut-in rim."""
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    for i in range(segs + 1):
        u = i / float(segs)
        px = x0 + width * u
        # Organic calligraphic pressure swell (thicker across middle, tapered ink nib at ends)
        env = math.sin(u * math.pi) ** 0.45
        press = 0.65 + 0.55 * _hash01(i + q_step * 3, seed, 11)
        wob = (_hash01(i + q_step * 5, seed, 19) - 0.5) * base_thick * 0.36
        th = max(0.45, base_thick * env * press)
        top_pts.append((px, y_edge + wob))
        bot_pts.append((px, y_edge + sgn * th + wob * 0.6))
    cmds = [f"M{_fmt(top_pts[0][0])},{_fmt(top_pts[0][1])}"]
    for tx, ty in top_pts[1:]:
        cmds.append(f"L{_fmt(tx)},{_fmt(ty)}")
    for bx, by in reversed(bot_pts):
        cmds.append(f"L{_fmt(bx)},{_fmt(by)}")
    cmds.append("Z")
    return " ".join(cmds)


def _crayon_border_ribbon_path(
    x0: float,
    y_center: float,
    width: float,
    thickness: float,
    seed: int,
    q_step: int,
    wobble_amp: float = 1.15,
    segs: int = 24,
) -> str:
    """Hand-drawn continuous warm-crayon ink ribbon with organic top/bottom edge wobble."""
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    half_t = max(0.6, thickness * 0.5)
    for i in range(segs + 1):
        u = i / float(segs)
        px = x0 + width * u
        w1 = (_hash01(i * 3 + q_step * 5, seed, 23) - 0.5) * 2.0 * wobble_amp
        w2 = (_hash01(i * 5 + q_step * 7, seed, 31) - 0.5) * 2.0 * wobble_amp
        swell = 0.88 + 0.24 * _hash01(i * 7 + q_step * 3, seed, 37)
        top_pts.append((px, y_center - half_t * swell + w1))
        bot_pts.append((px, y_center + half_t * swell + w2))
    cmds = [f"M{_fmt(top_pts[0][0])},{_fmt(top_pts[0][1])}"]
    for tx, ty in top_pts[1:]:
        cmds.append(f"L{_fmt(tx)},{_fmt(ty)}")
    for bx, by in reversed(bot_pts):
        cmds.append(f"L{_fmt(bx)},{_fmt(by)}")
    cmds.append("Z")
    return " ".join(cmds)


# ---------------------------------------------------------------------------
# v66 Track B Helpers: Face-Safe Center Clearance (>= 0.36-0.42) & 12 Hz Crayon Boil
# ---------------------------------------------------------------------------

def _resolve_face_safe_ratio(
    safe_radius_ratio: float,
    face_safe: bool = True,
    view: str = "front",
    lo: float = 0.0,
    hi: float = 0.50,
    floor_front: float = 0.38,
    floor_angled: float = 0.40,
) -> float:
    """Resolve effective safe radius ratio with v66 face-safe restraint (>= 0.36-0.42).

    When `face_safe=True`, enforces a clean center clearance floor so speed needles,
    rays, embers, and petals never pierce deity faces or tall mukuta crowns across
    `front`, `3/4`, and `side` views. NaN/Inf inputs are safely clamped.
    """
    base = _clamp(safe_radius_ratio, lo, hi)
    if not face_safe:
        return base
    norm_v = _norm_view(view)
    floor = floor_front if norm_v == "front" else floor_angled
    return max(base, floor)


def _crayon_boil_step(tf: float, hz: float = 12.0) -> Tuple[float, int]:
    """Return quantized 12 Hz on-twos phase `(q_tc, q_step)` for organic Shin-chan crayon boil."""
    q_tc = _on_twos_phase(tf, hz=hz)
    q_step = int(round(q_tc * max(1.0, float(hz))))
    return (q_tc, q_step)


def _crayon_boil_offset(idx: int, q_step: int, seed: int, amp: float) -> Tuple[float, float]:
    """Deterministic 12 Hz on-twos hand-drawn crayon boil micro-jitter `(dx, dy)`."""
    a = _clamp(amp, 0.0, 12.0)
    if a <= 1e-4:
        return (0.0, 0.0)
    dx = (_hash01(idx * 17 + q_step * 5, seed, 131) - 0.5) * 2.0 * a
    dy = (_hash01(idx * 23 + q_step * 7, seed, 137) - 0.5) * 2.0 * a
    return (dx, dy)


# ---------------------------------------------------------------------------
# 1. EYE CUT-IN BAR (6 Deity Presets)
# ---------------------------------------------------------------------------

DEITY_PRESETS: Tuple[str, ...] = (
    "shiva_trinetra",
    "kali_fierce",
    "chandika_wrath",
    "arjuna_focus",
    "rama_calm",
    "ravana_rage",
)

_DEITY_SPECS: Dict[str, Dict[str, Any]] = {
    "shiva_trinetra": {
        "skin_hi": "#9baab8",
        "skin_mid": "#7b8c9e",
        "skin_sh": "#536375",
        "bg_edge": "#1e2448",
        "bg_mid": "#3a4566",
        "bg_glow": "#e87a24",
        "streak_col": "#f4ead6",
        "streak_accent": "#e8a838",
        "iris_outer": "#6c361a",
        "iris_mid": "#d97828",
        "iris_inner": "#ffe27a",
        "sclera": "#f4ead6",
        "sclera_sh": "#c8b8a4",
        "brow_col": "#221c34",
        "brow_style": "shiva",
        "eye_open": 0.88,
        "kohl_weight": 1.15,
        "mark": "shiva_trinetra",
        "crown": "locks",
    },
    "kali_fierce": {
        "skin_hi": "#485284",
        "skin_mid": "#303862",
        "skin_sh": "#1e2244",
        "bg_edge": "#181428",
        "bg_mid": "#4c1c28",
        "bg_glow": "#e8372f",
        "streak_col": "#e8a13a",
        "streak_accent": "#e8372f",
        "iris_outer": "#8e2a22",
        "iris_mid": "#e8372f",
        "iris_inner": "#ffe27a",
        "sclera": "#f6e6d6",
        "sclera_sh": "#d4887c",
        "brow_col": "#1f1840",
        "brow_style": "fierce",
        "eye_open": 1.05,
        "kohl_weight": 1.38,
        "mark": "kali_bindi",
        "crown": "wild_hair",
    },
    "chandika_wrath": {
        "skin_hi": "#f2cba0",
        "skin_mid": "#e0ae76",
        "skin_sh": "#b87c4a",
        "bg_edge": "#3a1a22",
        "bg_mid": "#8e2a22",
        "bg_glow": "#e8b838",
        "streak_col": "#fff3c0",
        "streak_accent": "#e87a24",
        "iris_outer": "#3d2018",
        "iris_mid": "#8c4a24",
        "iris_inner": "#e8b838",
        "sclera": "#faf2dc",
        "sclera_sh": "#d8b498",
        "brow_col": "#241932",
        "brow_style": "wrath",
        "eye_open": 0.94,
        "kohl_weight": 1.35,
        "mark": "chandika_tilak",
        "crown": "gold_crown",
    },
    "arjuna_focus": {
        "skin_hi": "#dfa674",
        "skin_mid": "#c48654",
        "skin_sh": "#8f5934",
        "bg_edge": "#242038",
        "bg_mid": "#4c3e58",
        "bg_glow": "#e8a838",
        "streak_col": "#f4ead6",
        "streak_accent": "#e0b44a",
        "iris_outer": "#2c1d12",
        "iris_mid": "#6e4224",
        "iris_inner": "#d8a048",
        "sclera": "#f4ead6",
        "sclera_sh": "#cdb498",
        "brow_col": "#2b2220",
        "brow_style": "focus",
        "eye_open": 0.68,
        "kohl_weight": 1.05,
        "mark": "arjuna_chandan",
        "crown": "warrior_band",
    },
    "rama_calm": {
        "skin_hi": "#9cb4ae",
        "skin_mid": "#7c9892",
        "skin_sh": "#58746e",
        "bg_edge": "#263648",
        "bg_mid": "#4c6a6c",
        "bg_glow": "#ffe27a",
        "streak_col": "#fff8dc",
        "streak_accent": "#e8c05c",
        "iris_outer": "#2a2444",
        "iris_mid": "#524a6e",
        "iris_inner": "#c8b482",
        "sclera": "#faf2dc",
        "sclera_sh": "#c8c2b2",
        "brow_col": "#242238",
        "brow_style": "calm",
        "eye_open": 0.90,
        "kohl_weight": 1.08,
        "mark": "rama_tilak",
        "crown": "soft_halo",
    },
    "ravana_rage": {
        "skin_hi": "#a8704a",
        "skin_mid": "#8a5434",
        "skin_sh": "#5c341e",
        "bg_edge": "#1e1420",
        "bg_mid": "#5c201c",
        "bg_glow": "#d95c26",
        "streak_col": "#e8a13a",
        "streak_accent": "#c94236",
        "iris_outer": "#7a1e18",
        "iris_mid": "#d95c26",
        "iris_inner": "#ffe27a",
        "sclera": "#efe0c4",
        "sclera_sh": "#c48462",
        "brow_col": "#2c1d12",
        "brow_style": "rage",
        "eye_open": 0.84,
        "kohl_weight": 1.32,
        "mark": "ravana_mark",
        "crown": "ravana_crown",
    },
}


def _norm_view(view: str | None) -> str:
    raw = str(view or "front").strip().lower().replace("_", "/").replace("-", "/")
    if raw in ("side", "profile", "left", "right"):
        return "side"
    if raw in ("3/4", "three/quarter", "three/quarters", "3q", "angled"):
        return "3/4"
    return "front"


def _sakuga_star4_d(cx: float, cy: float, r_out: float, r_in: float) -> str:
    """Concave 4-point sakuga eye/spark glint star path."""
    tips = [
        (cx, cy - r_out),
        (cx + r_out, cy),
        (cx, cy + r_out),
        (cx - r_out, cy),
    ]
    c_in = r_in * 0.82
    ctrls = [
        (cx + c_in, cy - c_in),
        (cx + c_in, cy + c_in),
        (cx - c_in, cy + c_in),
        (cx - c_in, cy - c_in),
    ]
    cmds = [f"M{_fmt(tips[0][0])},{_fmt(tips[0][1])}"]
    for i in range(4):
        nxt = tips[(i + 1) % 4]
        ctrl = ctrls[i]
        cmds.append(f"Q{_fmt(ctrl[0])},{_fmt(ctrl[1])} {_fmt(nxt[0])},{_fmt(nxt[1])}")
    cmds.append("Z")
    return " ".join(cmds)


def _render_deity_eye(
    side: int,
    cx: float,
    cy: float,
    s: float,
    spec: Dict[str, Any],
    uid: str,
    pulse: float,
    x_offset_mult: float = 1.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
) -> str:
    """Render one richly detailed 2.5D hand-drawn almond eye with luminous sakuga glint."""
    ex = cx + side * 116.0 * s * x_offset_mult
    ey = cy + 12.0 * s
    eo = spec["eye_open"] * scale_y
    kw = spec["kohl_weight"]
    sx = _clamp(scale_x, 0.55, 1.35)
    sclera_clip = f"{uid}_eclip_{'L' if side < 0 else 'R'}"
    iris_grad = f"{uid}_iris_{'L' if side < 0 else 'R'}"

    # Almond eye geometry (inner tear-duct toward nose, outer winged corner outward)
    in_x = ex - side * 56.0 * s * sx
    out_x = ex + side * 64.0 * s * sx
    up_y = ey - 24.5 * eo * s
    lo_y = ey + 19.5 * eo * s

    sclera_path = (
        f"M{_fmt(in_x)},{_fmt(ey + 3.0 * s)} "
        f"C{_fmt(in_x + side * 26.0 * s * sx)},{_fmt(up_y - 6.5 * s)} "
        f"{_fmt(out_x - side * 24.0 * s * sx)},{_fmt(up_y - 4.5 * s)} "
        f"{_fmt(out_x)},{_fmt(ey - 2.0 * s)} "
        f"C{_fmt(out_x - side * 26.0 * s * sx)},{_fmt(lo_y + 3.0 * s)} "
        f"{_fmt(in_x + side * 24.0 * s * sx)},{_fmt(lo_y + 4.0 * s)} "
        f"{_fmt(in_x)},{_fmt(ey + 3.0 * s)} Z"
    )

    # Iris slightly centered-inward for intense sakuga gaze
    ix = ex - side * 2.5 * s * sx
    iy = ey - 1.5 * s
    ir = 22.0 * s * (0.94 + 0.06 * eo)
    ir_x = ir * (0.86 + 0.14 * sx)
    ir_y = ir
    pr = ir * (0.42 - 0.05 * pulse)

    # Iris radial fiber ticks for hand-drawn anime richness
    fibers: List[str] = []
    for k in range(14):
        ang = (k / 14.0) * math.tau + 0.12
        x1 = ix + math.cos(ang) * (pr * 1.12) * (ir_x / max(1e-4, ir))
        y1 = iy + math.sin(ang) * (pr * 1.12)
        x2 = ix + math.cos(ang) * (ir_x * 0.91)
        y2 = iy + math.sin(ang) * (ir_y * 0.91)
        fcol = GOLD_GLINT if (k % 3 == 0) else spec["iris_inner"]
        fibers.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{fcol}" stroke-width="{_fmt((1.35 if k % 3 == 0 else 0.95) * s)}" '
            f'stroke-opacity="{_fmt(0.62 if k % 3 == 0 else 0.44)}" stroke-linecap="round"/>'
        )

    # Luminous lower-iris crescent bounce light (signature cinema-anime eye depth)
    iris_crescent = (
        f'<path d="M{_fmt(ix - ir_x * 0.62)},{_fmt(iy + ir_y * 0.28)} '
        f'Q{_fmt(ix)},{_fmt(iy + ir_y * 0.92)} {_fmt(ix + ir_x * 0.62)},{_fmt(iy + ir_y * 0.28)} '
        f'Q{_fmt(ix)},{_fmt(iy + ir_y * 0.62)} {_fmt(ix - ir_x * 0.62)},{_fmt(iy + ir_y * 0.28)} Z" '
        f'fill="{GOLD_GLINT}" opacity="{_fmt(0.62 + 0.22 * pulse)}"/>'
    )

    # Upper lid crease
    crease_path = (
        f"M{_fmt(in_x - side * 4.0 * s * sx)},{_fmt(ey - 9.0 * eo * s)} "
        f"Q{_fmt(ex)},{_fmt(up_y - 16.5 * s)} "
        f"{_fmt(out_x + side * 11.0 * s * sx)},{_fmt(ey - 10.5 * s)}"
    )

    # Bold upper kohl eyeliner with classic Indian winged tip
    wing_x = out_x + side * 20.0 * s * sx
    wing_y = ey - 9.5 * s
    upper_kohl = (
        f"M{_fmt(in_x - side * 4.0 * s * sx)},{_fmt(ey + 4.0 * s)} "
        f"C{_fmt(in_x + side * 26.0 * s * sx)},{_fmt(up_y - 9.5 * s)} "
        f"{_fmt(out_x - side * 22.0 * s * sx)},{_fmt(up_y - 7.5 * s)} "
        f"{_fmt(wing_x)},{_fmt(wing_y)} "
        f"L{_fmt(out_x - side * 2.0 * s * sx)},{_fmt(ey + 1.0 * s)} "
        f"C{_fmt(out_x - side * 26.0 * s * sx)},{_fmt(up_y + 1.5 * s)} "
        f"{_fmt(in_x + side * 28.0 * s * sx)},{_fmt(up_y + 1.0 * s)} "
        f"{_fmt(in_x - side * 4.0 * s * sx)},{_fmt(ey + 4.0 * s)} Z"
    )

    # Lower lash line
    lower_lash = (
        f"M{_fmt(in_x + side * 4.0 * s * sx)},{_fmt(ey + 4.0 * s)} "
        f"C{_fmt(in_x + side * 28.0 * s * sx)},{_fmt(lo_y + 4.5 * s)} "
        f"{_fmt(out_x - side * 24.0 * s * sx)},{_fmt(lo_y + 3.5 * s)} "
        f"{_fmt(out_x + side * 2.0 * s * sx)},{_fmt(ey - 0.5 * s)}"
    )

    # v72 Fiery amber/gold pupil glint + multi-layer warm-crayon sakuga catchlight
    cl1_x = ix - side * 6.5 * s * sx
    cl1_y = iy - 6.4 * s
    cl2_x = ix + side * 7.8 * s * sx
    cl2_y = iy + 6.2 * s
    cl3_x = ix - side * 12.2 * s * sx
    cl3_y = iy + 2.4 * s
    star_r = (12.2 + 4.4 * pulse) * s
    lens_w = (36.0 + 14.0 * pulse) * s * sx
    diag_r = (15.5 + 5.0 * pulse) * s
    pupil_glint_w = (19.0 + 7.5 * pulse) * s * sx
    eye_glint_flare = (
        # Fiery sacred-flame & amber outer bloom around the pupil glint
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(ir_x * (0.72 + 0.08 * pulse))}" '
        f'ry="{_fmt(ir_y * (0.72 + 0.08 * pulse))}" '
        f'fill="none" stroke="{SACRED_FLAME}" stroke-width="{_fmt(2.2 * s)}" '
        f'stroke-opacity="{_fmt(0.42 + 0.22 * pulse)}"/>'
        f'<ellipse cx="{_fmt(cl1_x)}" cy="{_fmt(cl1_y)}" rx="{_fmt(17.5 * s * sx)}" ry="{_fmt(12.5 * s)}" '
        f'fill="{SACRED_FLAME}" opacity="{_fmt(0.24 + 0.16 * pulse)}"/>'
        f'<ellipse cx="{_fmt(cl1_x)}" cy="{_fmt(cl1_y)}" rx="{_fmt(12.0 * s * sx)}" ry="{_fmt(8.8 * s)}" '
        f'fill="{DIVINE_AMBER}" opacity="{_fmt(0.36 + 0.22 * pulse)}"/>'
        # Fiery amber/gold pupil-center molten glint bar
        f'<path d="M{_fmt(ix - pupil_glint_w)},{_fmt(iy - 1.2 * s)} '
        f'Q{_fmt(ix)},{_fmt(iy - 4.2 * s)} {_fmt(ix + pupil_glint_w)},{_fmt(iy - 1.2 * s)} '
        f'Q{_fmt(ix)},{_fmt(iy + 2.2 * s)} {_fmt(ix - pupil_glint_w)},{_fmt(iy - 1.2 * s)} Z" '
        f'fill="{SACRED_FLAME}" opacity="{_fmt(0.38 + 0.22 * pulse)}"/>'
        # Horizontal anamorphic fiery gold-amber lens gleam
        f'<path d="M{_fmt(cl1_x - lens_w)},{_fmt(cl1_y)} '
        f'Q{_fmt(cl1_x)},{_fmt(cl1_y - 3.2 * s)} {_fmt(cl1_x + lens_w)},{_fmt(cl1_y)} '
        f'Q{_fmt(cl1_x)},{_fmt(cl1_y + 3.2 * s)} {_fmt(cl1_x - lens_w)},{_fmt(cl1_y)} Z" '
        f'fill="{DIVINE_AMBER}" opacity="{_fmt(0.58 + 0.28 * pulse)}"/>'
        f'<path d="M{_fmt(cl1_x - lens_w * 0.68)},{_fmt(cl1_y)} '
        f'Q{_fmt(cl1_x)},{_fmt(cl1_y - 1.7 * s)} {_fmt(cl1_x + lens_w * 0.68)},{_fmt(cl1_y)} '
        f'Q{_fmt(cl1_x)},{_fmt(cl1_y + 1.7 * s)} {_fmt(cl1_x - lens_w * 0.68)},{_fmt(cl1_y)} Z" '
        f'fill="{SOLAR_HALO}" opacity="{_fmt(0.76 + 0.20 * pulse)}"/>'
        # Diagonal fiery amber glint slash
        f'<path d="M{_fmt(cl1_x - diag_r * 0.76)},{_fmt(cl1_y - diag_r * 0.76)} '
        f'Q{_fmt(cl1_x + 1.4 * s)},{_fmt(cl1_y - 1.4 * s)} {_fmt(cl1_x + diag_r * 0.76)},{_fmt(cl1_y + diag_r * 0.76)} '
        f'Q{_fmt(cl1_x - 1.4 * s)},{_fmt(cl1_y + 1.4 * s)} {_fmt(cl1_x - diag_r * 0.76)},{_fmt(cl1_y - diag_r * 0.76)} Z" '
        f'fill="{MARIGOLD}" opacity="{_fmt(0.50 + 0.24 * pulse)}"/>'
        # Crisp 4-point fiery amber/gold sakuga pupil star
        f'<path d="{_sakuga_star4_d(cl1_x, cl1_y, star_r, star_r * 0.24)}" '
        f'fill="{SOLAR_HALO}" stroke="{SACRED_FLAME}" stroke-width="{_fmt(1.05 * s)}" '
        f'opacity="{_fmt(0.92 + 0.07 * pulse)}"/>'
        # Molten gold inner pupil pinpoint spark
        f'<circle cx="{_fmt(ix + side * 2.2 * s * sx)}" cy="{_fmt(iy - 1.0 * s)}" r="{_fmt((2.2 + 0.9 * pulse) * s)}" '
        f'fill="{DIVINE_AMBER}" stroke="{SACRED_FLAME}" stroke-width="{_fmt(0.6 * s)}" opacity="{_fmt(0.84 + 0.14 * pulse)}"/>'
        # Secondary mini amber-gold glint star at lower-outer rim
        f'<path d="{_sakuga_star4_d(cl2_x, cl2_y, (4.8 + 1.8 * pulse) * s, (1.2 + 0.4 * pulse) * s)}" '
        f'fill="{DIVINE_AMBER}" stroke="{SACRED_FLAME}" stroke-width="{_fmt(0.55 * s)}" opacity="{_fmt(0.82 + 0.16 * pulse)}"/>'
        # Subtle warm-gold specular highlight kissing the winged upper kohl lash
        f'<path d="M{_fmt(ex + side * 12.0 * s * sx)},{_fmt(up_y - 3.2 * s)} '
        f'Q{_fmt(out_x - side * 8.0 * s * sx)},{_fmt(up_y - 6.8 * s)} {_fmt(wing_x - side * 4.0 * s * sx)},{_fmt(wing_y + 1.2 * s)}" '
        f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.85 * s)}" stroke-linecap="round" '
        f'opacity="{_fmt(0.56 + 0.20 * pulse)}"/>'
    )

    return (
        f'<defs>'
        f'<clipPath id="{sclera_clip}"><path d="{sclera_path}"/></clipPath>'
        f'<radialGradient id="{iris_grad}" cx="50%" cy="44%" r="54%">'
        f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
        f'<stop offset="22%" stop-color="{spec["iris_inner"]}"/>'
        f'<stop offset="56%" stop-color="{spec["iris_mid"]}"/>'
        f'<stop offset="86%" stop-color="{spec["iris_outer"]}"/>'
        f'<stop offset="100%" stop-color="{INK_DEEP}"/>'
        f'</radialGradient>'
        f'</defs>'
        # Subtle under-eye socket shadow
        f'<ellipse cx="{_fmt(ex)}" cy="{_fmt(ey + 14.0 * s)}" rx="{_fmt(62.0 * s * sx)}" ry="{_fmt(18.0 * s)}" '
        f'fill="{spec["skin_sh"]}" opacity="0.36"/>'
        # Sclera base
        f'<path d="{sclera_path}" fill="{spec["sclera"]}" stroke="none"/>'
        # Clipped interior: upper-lid cast shadow on sclera + layered iris + crescent bounce + pupil + catchlights
        f'<g clip-path="url(#{sclera_clip})">'
        f'<ellipse cx="{_fmt(ex)}" cy="{_fmt(up_y - 2.0 * s)}" rx="{_fmt(76.0 * s * sx)}" ry="{_fmt(20.0 * s)}" '
        f'fill="{spec["sclera_sh"]}" opacity="0.58"/>'
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(ir_x)}" ry="{_fmt(ir_y)}" fill="url(#{iris_grad})" '
        f'stroke="{INK_DEEP}" stroke-width="{_fmt(2.0 * s)}"/>'
        + "".join(fibers)
        + iris_crescent
        + f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(pr * (0.86 + 0.14 * sx))}" ry="{_fmt(pr)}" '
        f'fill="{INK_DEEP}" stroke="{spec["iris_inner"]}" stroke-width="{_fmt(0.9 * s)}" stroke-opacity="0.55"/>'
        f'<ellipse cx="{_fmt(ix)}" cy="{_fmt(iy)}" rx="{_fmt(ir_x * 0.94)}" ry="{_fmt(ir_y * 0.94)}" '
        f'fill="none" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(1.35 * s)}" stroke-opacity="0.58"/>'
        f'<ellipse cx="{_fmt(cl1_x)}" cy="{_fmt(cl1_y)}" rx="{_fmt(5.2 * s * sx)}" ry="{_fmt(4.0 * s)}" '
        f'fill="{BUTTER_CREAM}" opacity="{_fmt(0.94 + 0.05 * pulse)}"/>'
        f'<circle cx="{_fmt(cl2_x)}" cy="{_fmt(cl2_y)}" r="{_fmt(2.6 * s)}" '
        f'fill="{GOLD_GLINT}" opacity="0.88"/>'
        f'<circle cx="{_fmt(cl3_x)}" cy="{_fmt(cl3_y)}" r="{_fmt(1.7 * s)}" '
        f'fill="{SOLAR_HALO}" opacity="{_fmt(0.72 + 0.18 * pulse)}"/>'
        f'</g>'
        # Lid crease, upper kohl wing, lower lash line
        f'<path d="{crease_path}" fill="none" stroke="{spec["skin_sh"]}" '
        f'stroke-width="{_fmt(2.5 * s)}" stroke-linecap="round" opacity="0.80"/>'
        f'<path d="{upper_kohl}" fill="{INK_DEEP}" stroke="{INK_INDIGO}" '
        f'stroke-width="{_fmt(0.95 * kw * s)}" stroke-linejoin="round"/>'
        f'<path d="{lower_lash}" fill="none" stroke="{INK_DEEP}" '
        f'stroke-width="{_fmt(2.5 * kw * s)}" stroke-linecap="round" opacity="0.90"/>'
        # Expressive luminous sakuga eye glint overlapping lash/iris
        + eye_glint_flare
    )


def _render_deity_brows(
    cx: float,
    cy: float,
    s: float,
    spec: Dict[str, Any],
    view: str = "front",
) -> str:
    """Render expressive hand-drawn eyebrows for the chosen deity preset and camera view."""
    style = spec["brow_style"]
    bcol = spec["brow_col"]
    parts: List[str] = []

    sides = (1,) if view == "side" else (-1, 1)
    for side in sides:
        if view == "side":
            in_x = cx - 64.0 * s
            mid_x = cx + 6.0 * s
            out_x = cx + 96.0 * s
        elif view == "3/4":
            xm = 0.78 if side < 0 else 1.08
            in_x = cx + side * 40.0 * s * xm
            mid_x = cx + side * 114.0 * s * xm
            out_x = cx + side * 190.0 * s * xm
        else:
            in_x = cx + side * 44.0 * s
            mid_x = cx + side * 118.0 * s
            out_x = cx + side * 194.0 * s

        if style == "calm":
            d = (
                f"M{_fmt(in_x)},{_fmt(cy - 22.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 38.0 * s)} {_fmt(out_x)},{_fmt(cy - 20.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 28.0 * s)} {_fmt(in_x)},{_fmt(cy - 14.0 * s)} Z"
            )
        elif style == "focus":
            d = (
                f"M{_fmt(in_x)},{_fmt(cy - 14.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 24.0 * s)} {_fmt(out_x)},{_fmt(cy - 22.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 14.0 * s)} {_fmt(in_x)},{_fmt(cy - 5.0 * s)} Z"
            )
        elif style == "rage":
            d = (
                f"M{_fmt(in_x - side * 8.0 * s)},{_fmt(cy - 6.0 * s)} "
                f"Q{_fmt(mid_x - side * 10.0 * s)},{_fmt(cy - 36.0 * s)} {_fmt(out_x)},{_fmt(cy - 32.0 * s)} "
                f"Q{_fmt(mid_x - side * 4.0 * s)},{_fmt(cy - 20.0 * s)} {_fmt(in_x - side * 4.0 * s)},{_fmt(cy + 4.0 * s)} Z"
            )
        elif style in ("fierce", "wrath"):
            d = (
                f"M{_fmt(in_x - side * 4.0 * s)},{_fmt(cy - 12.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 38.0 * s)} {_fmt(out_x)},{_fmt(cy - 28.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 25.0 * s)} {_fmt(in_x - side * 2.0 * s)},{_fmt(cy - 3.0 * s)} Z"
            )
        else:  # shiva
            d = (
                f"M{_fmt(in_x)},{_fmt(cy - 18.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 36.0 * s)} {_fmt(out_x)},{_fmt(cy - 24.0 * s)} "
                f"Q{_fmt(mid_x)},{_fmt(cy - 24.0 * s)} {_fmt(in_x)},{_fmt(cy - 9.0 * s)} Z"
            )
        parts.append(f'<path d="{d}" fill="{bcol}" stroke="{INK_DEEP}" stroke-width="{_fmt(1.2 * s)}" stroke-linejoin="round"/>')

    # Furrow creases for intense presets
    if style in ("rage", "fierce", "wrath") and view != "side":
        for side in (-1, 1):
            fx = cx + side * 22.0 * s
            parts.append(
                f'<path d="M{_fmt(fx)},{_fmt(cy - 18.0 * s)} Q{_fmt(fx - side * 5.0 * s)},{_fmt(cy - 4.0 * s)} '
                f'{_fmt(fx - side * 2.0 * s)},{_fmt(cy + 8.0 * s)}" fill="none" '
                f'stroke="{spec["skin_sh"]}" stroke-width="{_fmt(2.5 * s)}" stroke-linecap="round" opacity="0.82"/>'
            )

    return "".join(parts)


def _render_deity_mark_and_crown(
    cx: float,
    cy: float,
    s: float,
    spec: Dict[str, Any],
    uid: str,
    pulse: float,
    trinetra_open: float,
) -> str:
    """Render deity-specific forehead markings, Trinetra, tilak, bindi, and crown rim."""
    parts: List[str] = []
    mark = spec["mark"]
    crown = spec["crown"]

    # --- Crown / upper-brow framing ---
    if crown == "gold_crown":
        top_y = cy - 78.0 * s
        band_y = cy - 52.0 * s
        parts.append(
            f'<path d="M{_fmt(cx - 260.0 * s)},{_fmt(top_y)} L{_fmt(cx + 260.0 * s)},{_fmt(top_y)} '
            f'L{_fmt(cx + 235.0 * s)},{_fmt(band_y)} Q{_fmt(cx)},{_fmt(band_y + 12.0 * s)} '
            f'{_fmt(cx - 235.0 * s)},{_fmt(band_y)} Z" '
            f'fill="url(#{uid}_gold_rim)" stroke="{INK_DEEP}" stroke-width="{_fmt(2.6 * s)}"/>'
        )
        # Crown ruby cabochon & pearl border
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(band_y - 4.0 * s)}" rx="{_fmt(15.0 * s)}" ry="{_fmt(11.0 * s)}" '
            f'fill="{TERRACOTTA}" stroke="{GOLD_GLINT}" stroke-width="{_fmt(2.0 * s)}"/>'
        )
        for k in range(-5, 6):
            if k == 0:
                continue
            px = cx + k * 36.0 * s
            py = band_y + (2.5 - abs(k) * 0.4) * s
            parts.append(
                f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(4.2 * s)}" '
                f'fill="{IVORY_HI}" stroke="{DEEP_GOLD}" stroke-width="{_fmt(1.1 * s)}"/>'
            )

    elif crown == "ravana_crown":
        top_y = cy - 82.0 * s
        band_y = cy - 48.0 * s
        # Heavy crenellated golden Asura-king crown border
        pts = [f"{_fmt(cx - 265.0 * s)},{_fmt(top_y)}", f"{_fmt(cx + 265.0 * s)},{_fmt(top_y)}"]
        pts.append(f"{_fmt(cx + 245.0 * s)},{_fmt(band_y)}")
        for k in range(4, -5, -1):
            px = cx + k * 52.0 * s
            py = band_y + (11.0 if k % 2 == 0 else 2.0) * s
            pts.append(f"{_fmt(px)},{_fmt(py)}")
        pts.append(f"{_fmt(cx - 245.0 * s)},{_fmt(band_y)}")
        parts.append(
            f'<polygon points="{" ".join(pts)}" fill="url(#{uid}_gold_rim)" '
            f'stroke="{SEPIA_UMBER}" stroke-width="{_fmt(3.0 * s)}" stroke-linejoin="round"/>'
        )
        for k in (-3, -1, 0, 1, 3):
            gx = cx + k * 56.0 * s
            gy = band_y - 6.0 * s
            parts.append(
                f'<polygon points="{_fmt(gx)},{_fmt(gy - 9.0 * s)} {_fmt(gx + 8.0 * s)},{_fmt(gy)} '
                f'{_fmt(gx)},{_fmt(gy + 9.0 * s)} {_fmt(gx - 8.0 * s)},{_fmt(gy)}" '
                f'fill="{KUMKUM}" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.4 * s)}"/>'
            )

    elif crown == "warrior_band":
        band_y = cy - 56.0 * s
        parts.append(
            f'<path d="M{_fmt(cx - 245.0 * s)},{_fmt(band_y - 14.0 * s)} '
            f'Q{_fmt(cx)},{_fmt(band_y - 2.0 * s)} {_fmt(cx + 245.0 * s)},{_fmt(band_y - 14.0 * s)} '
            f'L{_fmt(cx + 240.0 * s)},{_fmt(band_y + 2.0 * s)} '
            f'Q{_fmt(cx)},{_fmt(band_y + 12.0 * s)} {_fmt(cx - 240.0 * s)},{_fmt(band_y + 2.0 * s)} Z" '
            f'fill="url(#{uid}_gold_rim)" stroke="{INK_DEEP}" stroke-width="{_fmt(2.2 * s)}"/>'
        )

    elif crown == "wild_hair":
        # Tousled dark indigo-ink hair wisps framing Kali's temples
        for side in (-1, 1):
            for j in range(4):
                hx = cx + side * (205.0 + j * 26.0) * s
                hy = cy - 72.0 * s + j * 14.0 * s
                parts.append(
                    f'<path d="M{_fmt(hx)},{_fmt(hy)} '
                    f'Q{_fmt(hx - side * 28.0 * s)},{_fmt(hy + 44.0 * s)} '
                    f'{_fmt(hx + side * 12.0 * s)},{_fmt(hy + 96.0 * s)}" '
                    f'fill="none" stroke="{INK_DEEP}" stroke-width="{_fmt((9.0 - j * 1.3) * s)}" '
                    f'stroke-linecap="round" opacity="0.88"/>'
                )

    elif crown == "locks":
        # Matted jata lock curves at upper corners for Shiva
        for side in (-1, 1):
            hx = cx + side * 215.0 * s
            parts.append(
                f'<path d="M{_fmt(hx - side * 20.0 * s)},{_fmt(cy - 80.0 * s)} '
                f'Q{_fmt(hx + side * 18.0 * s)},{_fmt(cy - 30.0 * s)} '
                f'{_fmt(hx + side * 34.0 * s)},{_fmt(cy + 36.0 * s)}" '
                f'fill="none" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(12.0 * s)}" '
                f'stroke-linecap="round" opacity="0.72"/>'
            )

    elif crown == "soft_halo":
        # Gentle golden divine shimmer halo behind Rama's brow
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - 22.0 * s)}" '
            f'rx="{_fmt(175.0 * s)}" ry="{_fmt(54.0 * s)}" '
            f'fill="url(#{uid}_aura_glow)" opacity="{_fmt(0.45 + 0.14 * pulse)}"/>'
        )

    # --- Sacred Forehead Markings ---
    if mark == "shiva_trinetra":
        # Triple white-parchment vibhuti tripundra lines
        for idx, dy in enumerate((-48.0, -34.0, -20.0)):
            half_w = (128.0 - idx * 8.0) * s
            y_row = cy + dy * s
            parts.append(
                f'<path d="M{_fmt(cx - half_w)},{_fmt(y_row + 5.0 * s)} '
                f'Q{_fmt(cx)},{_fmt(y_row - 6.0 * s)} {_fmt(cx + half_w)},{_fmt(y_row + 5.0 * s)}" '
                f'fill="none" stroke="{IVORY_HI}" stroke-width="{_fmt(6.5 * s)}" '
                f'stroke-linecap="round" opacity="0.90"/>'
            )
            parts.append(
                f'<path d="M{_fmt(cx - half_w + 4.0 * s)},{_fmt(y_row + 5.0 * s)} '
                f'Q{_fmt(cx)},{_fmt(y_row - 5.0 * s)} {_fmt(cx + half_w - 4.0 * s)},{_fmt(y_row + 5.0 * s)}" '
                f'fill="none" stroke="{PARCHMENT}" stroke-width="{_fmt(3.2 * s)}" '
                f'stroke-linecap="round" opacity="0.95"/>'
            )

        # Vertical fiery Third Eye (Trinetra) opening at center with amber-gold glow
        ty = cy - 30.0 * s
        tw = 15.0 * s * trinetra_open
        th = 34.0 * s
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ty)}" '
            f'rx="{_fmt((46.0 + 16.0 * pulse) * s)}" ry="{_fmt((52.0 + 14.0 * pulse) * s)}" '
            f'fill="url(#{uid}_trinetra_glow)" opacity="{_fmt(0.75 + 0.22 * pulse)}"/>'
        )
        tri_outer = (
            f"M{_fmt(cx)},{_fmt(ty - th)} "
            f"C{_fmt(cx + tw * 1.45)},{_fmt(ty - th * 0.42)} "
            f"{_fmt(cx + tw * 1.45)},{_fmt(ty + th * 0.42)} "
            f"{_fmt(cx)},{_fmt(ty + th)} "
            f"C{_fmt(cx - tw * 1.45)},{_fmt(ty + th * 0.42)} "
            f"{_fmt(cx - tw * 1.45)},{_fmt(ty - th * 0.42)} "
            f"{_fmt(cx)},{_fmt(ty - th)} Z"
        )
        parts.append(
            f'<path d="{tri_outer}" fill="url(#{uid}_trinetra_fire)" '
            f'stroke="{INK_DEEP}" stroke-width="{_fmt(2.8 * s)}"/>'
        )
        # Inner incandescent flame pupil slit
        slit_w = 5.2 * s * trinetra_open
        slit_h = 20.0 * s
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(ty)}" rx="{_fmt(slit_w)}" ry="{_fmt(slit_h)}" '
            f'fill="{SOLAR_HALO}" stroke="{SACRED_FLAME}" stroke-width="{_fmt(1.6 * s)}"/>'
        )
        # Radiating subtle amber-gold spark rays around Trinetra
        for k in range(8):
            ang = (k / 8.0) * math.tau + 0.2
            r1 = 28.0 * s
            r2 = (42.0 + 10.0 * pulse) * s
            parts.append(
                f'<line x1="{_fmt(cx + math.cos(ang) * r1)}" y1="{_fmt(ty + math.sin(ang) * r1)}" '
                f'x2="{_fmt(cx + math.cos(ang) * r2)}" y2="{_fmt(ty + math.sin(ang) * r2)}" '
                f'stroke="{DIVINE_AMBER}" stroke-width="{_fmt(2.0 * s)}" '
                f'stroke-linecap="round" opacity="{_fmt(0.55 + 0.30 * pulse)}"/>'
            )

    elif mark == "kali_bindi":
        by = cy - 26.0 * s
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(by)}" r="{_fmt((28.0 + 8.0 * pulse) * s)}" '
            f'fill="url(#{uid}_aura_glow)" opacity="0.72"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(by)}" r="{_fmt(13.5 * s)}" '
            f'fill="{VERMILION}" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.8 * s)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(cx - 3.0 * s)}" cy="{_fmt(by - 3.5 * s)}" r="{_fmt(3.8 * s)}" '
            f'fill="{AURA_CREAM}" opacity="0.88"/>'
        )

    elif mark == "chandika_tilak":
        by = cy - 22.0 * s
        parts.append(
            f'<path d="M{_fmt(cx)},{_fmt(by - 18.0 * s)} '
            f'C{_fmt(cx + 10.0 * s)},{_fmt(by - 4.0 * s)} {_fmt(cx + 9.0 * s)},{_fmt(by + 11.0 * s)} '
            f'{_fmt(cx)},{_fmt(by + 14.0 * s)} '
            f'C{_fmt(cx - 9.0 * s)},{_fmt(by + 11.0 * s)} {_fmt(cx - 10.0 * s)},{_fmt(by - 4.0 * s)} '
            f'{_fmt(cx)},{_fmt(by - 18.0 * s)} Z" '
            f'fill="{VERMILION}" stroke="{RICH_GOLD}" stroke-width="{_fmt(1.6 * s)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(by + 2.0 * s)}" r="{_fmt(3.2 * s)}" fill="{GOLD_GLINT}"/>'
        )

    elif mark == "arjuna_chandan":
        by = cy - 28.0 * s
        parts.append(
            f'<path d="M{_fmt(cx - 64.0 * s)},{_fmt(by + 2.0 * s)} '
            f'Q{_fmt(cx)},{_fmt(by - 5.0 * s)} {_fmt(cx + 64.0 * s)},{_fmt(by + 2.0 * s)}" '
            f'fill="none" stroke="{AGED_PARCHMENT}" stroke-width="{_fmt(8.0 * s)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(by - 1.0 * s)}" r="{_fmt(5.5 * s)}" '
            f'fill="{TERRACOTTA}" stroke="{AGED_PARCHMENT}" stroke-width="{_fmt(1.2 * s)}"/>'
        )

    elif mark == "rama_tilak":
        # Vertical Vaishnava Urdhva-Pundra tilak in warm ivory with vermilion center
        ty = cy - 52.0 * s
        by = cy - 10.0 * s
        parts.append(
            f'<path d="M{_fmt(cx - 13.0 * s)},{_fmt(ty)} L{_fmt(cx - 10.0 * s)},{_fmt(by - 6.0 * s)} '
            f'Q{_fmt(cx)},{_fmt(by + 6.0 * s)} {_fmt(cx + 10.0 * s)},{_fmt(by - 6.0 * s)} '
            f'L{_fmt(cx + 13.0 * s)},{_fmt(ty)}" fill="none" stroke="{IVORY_HI}" '
            f'stroke-width="{_fmt(6.5 * s)}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<path d="M{_fmt(cx)},{_fmt(ty + 4.0 * s)} L{_fmt(cx)},{_fmt(by - 2.0 * s)}" '
            f'fill="none" stroke="{TERRACOTTA}" stroke-width="{_fmt(4.2 * s)}" stroke-linecap="round"/>'
        )

    elif mark == "ravana_mark":
        # Bold Asura-king Shaiva-warrior forehead streaks
        for dy in (-32.0, -20.0):
            y_row = cy + dy * s
            parts.append(
                f'<path d="M{_fmt(cx - 72.0 * s)},{_fmt(y_row + 4.0 * s)} '
                f'Q{_fmt(cx)},{_fmt(y_row - 4.0 * s)} {_fmt(cx + 72.0 * s)},{_fmt(y_row + 4.0 * s)}" '
                f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(4.2 * s)}" '
                f'stroke-linecap="round" opacity="0.88"/>'
            )
        parts.append(
            f'<polygon points="{_fmt(cx)},{_fmt(cy - 38.0 * s)} {_fmt(cx + 8.0 * s)},{_fmt(cy - 24.0 * s)} '
            f'{_fmt(cx)},{_fmt(cy - 10.0 * s)} {_fmt(cx - 8.0 * s)},{_fmt(cy - 24.0 * s)}" '
            f'fill="{VERMILION}" stroke="{GOLD_GLINT}" stroke-width="{_fmt(1.4 * s)}"/>'
        )

    return "".join(parts)


def eye_cut_in_bar(
    w: int,
    h: int,
    t: float = 0.5,
    deity: str = "shiva_trinetra",
    y_ratio: float = 0.42,
    height_ratio: float = 0.18,
    tilt_deg: float = -4.5,
    uid: str = "eye",
    view: str = "front",
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe anime diagonal sakuga cut-in bar with variable-weight warm-sepia ink tapers,
    12 Hz on-twos crayon boil cadence, face-safe flanking speed streaks, and luminous deity eye glint
    (`front`, `3/4`, `side`).

    Strictly clipped inside `0..w, 0..h` so no border or glow crosses the frame edge.
    """
    uid = _w4_uid(uid, "eye")
    u = _safe_uid(uid, "eye")
    spec = _DEITY_SPECS.get(deity, _DEITY_SPECS["shiva_trinetra"])
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tc = _clamp01(t)
    tilt_deg = _finite(tilt_deg, -4.5)

    cx = w * 0.5
    tilt_deg = _clamp(tilt_deg, -24.0, 24.0)
    base_bh = max(44.0, h * _clamp(height_ratio, 0.08, 0.45))

    # Snappy anime slash-in opening & 12 Hz on-twos organic shimmer pulse
    open_k = 0.72 + 0.28 * _ease_out_cubic(min(1.0, tc * 2.6))
    cur_bh = base_bh * open_k

    # v72 Clean top/bottom framing safety: account for panel tilt excursion & outer border thickness
    border_thick_est = max(5.5, cur_bh * 0.058)
    tilt_drop = abs(math.sin(math.radians(tilt_deg))) * (w * 0.42)
    safe_margin = max(10.0, h * 0.03) + cur_bh * 0.5 + border_thick_est * 2.2 + tilt_drop * 0.55
    if safe_margin * 2.0 < h * 0.92:
        cy = _clamp(h * _clamp(y_ratio, 0.12, 0.88), safe_margin, h - safe_margin)
    else:
        cy = h * _clamp(y_ratio, 0.28, 0.72)
    slide_dx = (1.0 - _ease_out_cubic(min(1.0, tc * 2.8))) * w * 0.09
    q_tc = _on_twos_phase(tc, hz=12.0)
    q_step = int(round(q_tc * 12.0))
    pulse = 0.5 + 0.5 * math.sin(q_tc * math.tau)
    trinetra_open = 0.45 + 0.55 * _ease_out_cubic(min(1.0, tc * 1.8))

    bw = math.hypot(w, h) * 1.22
    bx0 = cx - bw * 0.5
    by0 = cy - cur_bh * 0.5

    # Portrait scale relative to panel height
    s = cur_bh / 162.0
    view_shift = (-22.0 * s) if norm_v == "3/4" else ((-16.0 * s) if norm_v == "side" else 0.0)
    face_cx = cx + slide_dx + view_shift

    # v66 Face-safe center clearance around deity eyes/brow/Trinetra so streaks frame flanks cleanly
    if face_safe:
        eye_safe_r = max((188.0 if norm_v == "side" else 248.0) * s, min(w, h) * 0.38 * 0.48)
    else:
        eye_safe_r = (140.0 if norm_v == "side" else 195.0) * s
    wobble_px = 1.40 * max(0.55, s)

    # Layered dynamic sakuga speed streaks sweeping across the panel with warm-sepia ink tapers & 12 Hz boil
    streaks: List[str] = []
    streak_shift = (q_tc * 340.0) % 220.0
    # Back hand-inked variable-weight warm-sepia/indigo contrast speed bands
    for k in range(12):
        boil_dx, boil_dy = _crayon_boil_offset(k, q_step, 29, 0.9 * max(0.55, s))
        ry = by0 + cur_bh * (0.05 + 0.90 * _hash01(k, 29, 1)) + boil_dy
        sw = bw * (0.20 + 0.28 * _hash01(k, 29, 2))
        sx = bx0 + ((_hash01(k, 29, 3) * bw + streak_shift * (0.8 + 0.4 * (k % 3))) % bw) - sw * 0.35 + boil_dx
        th = max(2.0, cur_bh * (0.020 + 0.026 * _hash01(k, 29, 4)))
        mid_x = sx + sw * 0.5
        s_fall = _radial_safe_falloff(mid_x, ry, face_cx, cy, eye_safe_r, feather_mult=1.55, crown_lift=0.18)
        if face_safe and s_fall < 0.08:
            continue
        band_col = SEPIA_UMBER if (k % 3 != 2) else INK_DEEP
        d_band = _wobbly_spindle_streak_path(
            sx, ry, sx + sw, ry, th * 0.58, 0.26, wobble_px * 0.95, 29 + q_step, k, segs=8
        )
        band_op = (0.30 + 0.20 * _hash01(k, 29, 5)) * (0.06 + 0.94 * s_fall if face_safe else (0.24 + 0.76 * s_fall))
        streaks.append(f'<path d="{d_band}" fill="{band_col}" opacity="{_fmt(_clamp(band_op, 0.06, 0.62))}"/>')
    # v72 Directional rush streaks: bold flanking rush spears + trailing speed dashes + parchment tooth
    for k in range(36):
        boil_dx, boil_dy = _crayon_boil_offset(k, q_step, 17, 0.80 * max(0.55, s))
        ry = by0 + cur_bh * (0.04 + 0.92 * _hash01(k, 17, 1)) + boil_dy
        side_dir = -1.0 if (k % 2 == 0) else 1.0
        # Anchor rush streaks strongly on the outer flanks sweeping dynamically past the eyes
        flank_base = face_cx + side_dir * (eye_safe_r * (0.96 + 0.85 * _hash01(k, 17, 6)))
        sw = bw * (0.14 + 0.24 * _hash01(k, 17, 2))
        drift = ((streak_shift * (1.15 + 0.55 * (k % 4)) + _hash01(k, 17, 3) * 180.0) % 240.0) * side_dir
        sx = flank_base + drift - (sw if side_dir < 0 else 0.0) + boil_dx
        if k % 5 == 0:
            col = DIVINE_AMBER
        elif k % 4 == 0:
            col = SACRED_FLAME if (k % 8 == 0) else spec["streak_accent"]
        elif k % 3 == 0:
            col = GOLD_GLINT
        else:
            col = spec["streak_col"]
        shimmer = 0.68 + 0.32 * _on_twos_shimmer(tc, k, seed=17, hz=12.0)
        mid_x = sx + sw * 0.5
        s_fall = _radial_safe_falloff(mid_x, ry, face_cx, cy, eye_safe_r, feather_mult=1.42, crown_lift=0.18)
        if face_safe and s_fall < 0.06:
            continue
        op = (0.38 + 0.44 * _hash01(k, 17, 4)) * shimmer * (0.10 + 0.90 * s_fall if face_safe else (0.24 + 0.76 * s_fall))
        th = max(1.4, cur_bh * (0.013 + 0.022 * _hash01(k, 17, 5)))
        peak_f = 0.78 if side_dir < 0 else 0.22
        d_spear = _wobbly_spindle_streak_path(
            sx, ry, sx + sw, ry, th * 0.62, peak_f, wobble_px * 0.78, 17 + q_step, k, segs=8
        )
        streaks.append(f'<path d="{d_spear}" fill="{col}" opacity="{_fmt(_clamp(op, 0.08, 0.94))}"/>')
        # Paired fine warm-sepia ink contour dash beneath every 3rd rush streak for hand-inked manga punch
        if k % 3 == 0:
            d_ink = _wobbly_spindle_streak_path(
                sx + side_dir * 8.0 * s, ry + th * 0.65,
                sx + sw * 0.78 + side_dir * 8.0 * s, ry + th * 0.65,
                max(0.75, th * 0.28), peak_f, wobble_px * 0.55, 53 + q_step, k, segs=6
            )
            streaks.append(f'<path d="{d_ink}" fill="{SEPIA_UMBER}" opacity="{_fmt(_clamp(op * 0.58, 0.08, 0.68))}"/>')

    # Subtle warm-parchment crayon tooth specks along panel flanks for grainy Shin-chan cel richness
    for g in range(18):
        side_sgn = -1.0 if (g % 2 == 0) else 1.0
        gx = face_cx + side_sgn * (eye_safe_r * (1.06 + 1.15 * _hash01(g, 61, 1)))
        gy = by0 + cur_bh * (0.10 + 0.80 * _hash01(g, 61, 2))
        gr = max(0.85, (1.1 + 1.5 * _hash01(g, 61, 3)) * s)
        gcol = PARCHMENT if (g % 3 != 0) else GOLD_GLINT
        streaks.append(
            f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="{_fmt(gr)}" '
            f'fill="{gcol}" opacity="{_fmt(0.22 + 0.18 * _hash01(g, 61, 4))}"/>'
        )

    # 2.5D hand-drawn close-up face volume adapted for front / 3/4 / side
    face_w = 248.0 * s
    face_h = 112.0 * s
    if norm_v == "side":
        # Sculpted anime profile silhouette facing left with single blazing eye
        face_svg = (
            f'<ellipse cx="{_fmt(face_cx + 28.0 * s)}" cy="{_fmt(cy)}" rx="{_fmt(290.0 * s)}" ry="{_fmt(94.0 * s)}" '
            f'fill="url(#{u}_aura_glow)" opacity="{_fmt(0.48 + 0.18 * pulse)}"/>'
            f'<path d="M{_fmt(face_cx - 108.0 * s)},{_fmt(cy - face_h)} '
            f'L{_fmt(face_cx + 255.0 * s)},{_fmt(cy - face_h)} '
            f'L{_fmt(face_cx + 255.0 * s)},{_fmt(cy + face_h * 1.05)} '
            f'L{_fmt(face_cx - 72.0 * s)},{_fmt(cy + face_h * 1.05)} '
            f'C{_fmt(face_cx - 118.0 * s)},{_fmt(cy + 62.0 * s)} '
            f'{_fmt(face_cx - 122.0 * s)},{_fmt(cy + 28.0 * s)} '
            f'{_fmt(face_cx - 94.0 * s)},{_fmt(cy + 4.0 * s)} '
            f'C{_fmt(face_cx - 104.0 * s)},{_fmt(cy - 34.0 * s)} '
            f'{_fmt(face_cx - 112.0 * s)},{_fmt(cy - 70.0 * s)} '
            f'{_fmt(face_cx - 108.0 * s)},{_fmt(cy - face_h)} Z" '
            f'fill="url(#{u}_skin_grad)" stroke="{INK_DEEP}" stroke-width="{_fmt(3.4 * s)}"/>'
            f'<path d="M{_fmt(face_cx - 96.0 * s)},{_fmt(cy - 44.0 * s)} '
            f'Q{_fmt(face_cx - 88.0 * s)},{_fmt(cy + 2.0 * s)} {_fmt(face_cx - 106.0 * s)},{_fmt(cy + 58.0 * s)}" '
            f'fill="none" stroke="{spec["skin_hi"]}" stroke-width="{_fmt(4.5 * s)}" stroke-linecap="round" opacity="0.65"/>'
        )
        left_eye = ""
        right_eye = _render_deity_eye(1, face_cx - 96.0 * s, cy, s * 1.08, spec, u, pulse, x_offset_mult=1.0, scale_x=1.05, scale_y=1.06)
        brows = _render_deity_brows(face_cx + 12.0 * s, cy, s, spec, view="side")
        mark_crown = _render_deity_mark_and_crown(face_cx - 28.0 * s, cy, s * 0.80, spec, u, pulse, trinetra_open)
    elif norm_v == "3/4":
        # Dynamic 3/4 heroic close-up: foreshortened far eye, bold near eye, shifted nose ridge
        face_svg = (
            f'<ellipse cx="{_fmt(face_cx)}" cy="{_fmt(cy)}" rx="{_fmt(335.0 * s)}" ry="{_fmt(94.0 * s)}" '
            f'fill="url(#{u}_aura_glow)" opacity="{_fmt(0.46 + 0.18 * pulse)}"/>'
            f'<path d="M{_fmt(face_cx - face_w * 0.86)},{_fmt(cy - face_h)} '
            f'L{_fmt(face_cx + face_w * 1.06)},{_fmt(cy - face_h)} '
            f'C{_fmt(face_cx + face_w * 1.02)},{_fmt(cy + face_h * 0.35)} '
            f'{_fmt(face_cx + face_w * 0.84)},{_fmt(cy + face_h)} '
            f'{_fmt(face_cx + face_w * 0.62)},{_fmt(cy + face_h * 1.05)} '
            f'L{_fmt(face_cx - face_w * 0.50)},{_fmt(cy + face_h * 1.05)} '
            f'C{_fmt(face_cx - face_w * 0.70)},{_fmt(cy + face_h)} '
            f'{_fmt(face_cx - face_w * 0.84)},{_fmt(cy + face_h * 0.35)} '
            f'{_fmt(face_cx - face_w * 0.86)},{_fmt(cy - face_h)} Z" '
            f'fill="url(#{u}_skin_grad)" stroke="{INK_DEEP}" stroke-width="{_fmt(3.2 * s)}"/>'
            f'<path d="M{_fmt(face_cx - 32.0 * s)},{_fmt(cy + 8.0 * s)} '
            f'Q{_fmt(face_cx - 42.0 * s)},{_fmt(cy + 46.0 * s)} {_fmt(face_cx - 50.0 * s)},{_fmt(cy + 74.0 * s)}" '
            f'fill="none" stroke="{spec["skin_sh"]}" stroke-width="{_fmt(3.4 * s)}" stroke-linecap="round" opacity="0.78"/>'
            f'<path d="M{_fmt(face_cx - 18.0 * s)},{_fmt(cy + 14.0 * s)} '
            f'Q{_fmt(face_cx - 24.0 * s)},{_fmt(cy + 44.0 * s)} {_fmt(face_cx - 28.0 * s)},{_fmt(cy + 70.0 * s)}" '
            f'fill="none" stroke="{spec["skin_hi"]}" stroke-width="{_fmt(6.0 * s)}" stroke-linecap="round" opacity="0.62"/>'
        )
        left_eye = _render_deity_eye(-1, face_cx - 10.0 * s, cy, s, spec, u, pulse, x_offset_mult=0.78, scale_x=0.80, scale_y=0.98)
        right_eye = _render_deity_eye(1, face_cx - 10.0 * s, cy, s, spec, u, pulse, x_offset_mult=1.06, scale_x=1.08, scale_y=1.04)
        brows = _render_deity_brows(face_cx - 10.0 * s, cy, s, spec, view="3/4")
        mark_crown = _render_deity_mark_and_crown(face_cx - 16.0 * s, cy, s, spec, u, pulse, trinetra_open)
    else:
        face_svg = (
            f'<ellipse cx="{_fmt(face_cx)}" cy="{_fmt(cy)}" rx="{_fmt(335.0 * s)}" ry="{_fmt(94.0 * s)}" '
            f'fill="url(#{u}_aura_glow)" opacity="{_fmt(0.46 + 0.18 * pulse)}"/>'
            f'<path d="M{_fmt(face_cx - face_w)},{_fmt(cy - face_h)} '
            f'L{_fmt(face_cx + face_w)},{_fmt(cy - face_h)} '
            f'C{_fmt(face_cx + face_w * 0.96)},{_fmt(cy + face_h * 0.35)} '
            f'{_fmt(face_cx + face_w * 0.78)},{_fmt(cy + face_h)} '
            f'{_fmt(face_cx + face_w * 0.58)},{_fmt(cy + face_h * 1.05)} '
            f'L{_fmt(face_cx - face_w * 0.58)},{_fmt(cy + face_h * 1.05)} '
            f'C{_fmt(face_cx - face_w * 0.78)},{_fmt(cy + face_h)} '
            f'{_fmt(face_cx - face_w * 0.96)},{_fmt(cy + face_h * 0.35)} '
            f'{_fmt(face_cx - face_w)},{_fmt(cy - face_h)} Z" '
            f'fill="url(#{u}_skin_grad)" stroke="{INK_DEEP}" stroke-width="{_fmt(3.2 * s)}"/>'
            f'<path d="M{_fmt(face_cx - 18.0 * s)},{_fmt(cy + 8.0 * s)} '
            f'Q{_fmt(face_cx - 22.0 * s)},{_fmt(cy + 46.0 * s)} {_fmt(face_cx - 28.0 * s)},{_fmt(cy + 74.0 * s)}" '
            f'fill="none" stroke="{spec["skin_sh"]}" stroke-width="{_fmt(3.2 * s)}" stroke-linecap="round" opacity="0.72"/>'
            f'<path d="M{_fmt(face_cx + 18.0 * s)},{_fmt(cy + 8.0 * s)} '
            f'Q{_fmt(face_cx + 22.0 * s)},{_fmt(cy + 46.0 * s)} {_fmt(face_cx + 28.0 * s)},{_fmt(cy + 74.0 * s)}" '
            f'fill="none" stroke="{spec["skin_sh"]}" stroke-width="{_fmt(2.4 * s)}" stroke-linecap="round" opacity="0.52"/>'
            f'<path d="M{_fmt(face_cx - 2.0 * s)},{_fmt(cy + 14.0 * s)} '
            f'Q{_fmt(face_cx)},{_fmt(cy + 44.0 * s)} {_fmt(face_cx - 1.0 * s)},{_fmt(cy + 70.0 * s)}" '
            f'fill="none" stroke="{spec["skin_hi"]}" stroke-width="{_fmt(6.5 * s)}" stroke-linecap="round" opacity="0.58"/>'
        )
        left_eye = _render_deity_eye(-1, face_cx, cy, s, spec, u, pulse)
        right_eye = _render_deity_eye(1, face_cx, cy, s, spec, u, pulse)
        brows = _render_deity_brows(face_cx, cy, s, spec, view="front")
        mark_crown = _render_deity_mark_and_crown(face_cx, cy, s, spec, u, pulse, trinetra_open)

    # Foreground kinetic energy sparks crossing the outer flanks of the panel (12 Hz on-twos shimmer)
    fg_sparks: List[str] = []
    for k in range(8):
        side_sgn = -1.0 if (k % 2 == 0) else 1.0
        sx = face_cx + side_sgn * (245.0 + 95.0 * _hash01(k, 73, 1)) * s + (tc - 0.5) * 32.0 * side_sgn * s
        sy = cy + (-0.36 + 0.72 * _hash01(k, 73, 2)) * cur_bh
        sr = (4.5 + 4.5 * _hash01(k, 73, 3)) * s
        tw = 0.52 + 0.48 * _on_twos_shimmer(tc, k, seed=73, hz=12.0)
        fg_sparks.append(
            f'<path d="{_sakuga_star4_d(sx, sy, sr, sr * 0.25)}" '
            f'fill="{GOLD_GLINT if k % 2 == 0 else BUTTER_CREAM}" '
            f'stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.65 * s)}" stroke-opacity="0.45" opacity="{_fmt(0.86 * tw)}"/>'
        )

    # v72 Richer hand-drawn crayon-ink panel borders with warm parchment trim & calligraphic brush flares
    border_thick = max(5.5, cur_bh * 0.058)
    top_y = by0
    bot_y = by0 + cur_bh
    spear_shift = (q_tc * 110.0) % 140.0
    bw_wob = max(0.85, border_thick * 0.16)
    border_accents: List[str] = []
    for edge_y, sgn, bseed in ((top_y, -1.0, 83), (bot_y, 1.0, 89)):
        # Hand-drawn calligraphic crayon brush flares hugging the outer sepia ink edge
        for j in range(5):
            sp_w = bw * (0.09 + 0.07 * _hash01(j, bseed, 1))
            sp_x = cx - bw * 0.44 + j * (bw * 0.21) + (spear_shift * 0.30 * (1 if sgn < 0 else -1))
            sp_h = border_thick * (0.58 + 0.38 * (j % 2))
            col = SACRED_FLAME if (j % 2 == 0) else DIVINE_AMBER
            d_flare = (
                f"M{_fmt(sp_x)},{_fmt(edge_y + sgn * border_thick * 0.92)} "
                f"Q{_fmt(sp_x + sp_w * 0.32)},{_fmt(edge_y + sgn * (border_thick * 0.92 + sp_h * 1.12))} "
                f"{_fmt(sp_x + sp_w)},{_fmt(edge_y + sgn * border_thick * 0.88)} "
                f"Q{_fmt(sp_x + sp_w * 0.45)},{_fmt(edge_y + sgn * (border_thick * 0.96 + sp_h * 0.34))} "
                f"{_fmt(sp_x)},{_fmt(edge_y + sgn * border_thick * 0.92)} Z"
            )
            border_accents.append(
                f'<path d="{d_flare}" fill="{col}" stroke="{SEPIA_UMBER}" '
                f'stroke-width="{_fmt(max(0.95, border_thick * 0.18))}" stroke-linejoin="round" opacity="0.90"/>'
            )
        # Organic dry-brush warm-sepia ink tooth ticks & parchment stipple dots along the rim
        for d_i in range(18):
            tx = bx0 + bw * (0.04 + 0.92 * _hash01(d_i, bseed + 4, 2))
            tlen = bw * (0.014 + 0.022 * _hash01(d_i, bseed + 4, 3))
            ty = edge_y + sgn * (border_thick * (1.28 + 0.38 * _hash01(d_i, bseed + 4, 4)))
            border_accents.append(
                f'<path d="{_wobbly_spindle_streak_path(tx, ty, tx + tlen, ty, max(0.75, border_thick * 0.15), 0.35, bw_wob * 0.5, bseed + q_step, d_i, segs=5)}" '
                f'fill="{SEPIA_UMBER if d_i % 3 != 0 else PARCHMENT}" opacity="{_fmt(0.46 + 0.30 * _hash01(d_i, bseed + 4, 5))}"/>'
            )

    top_ink_band = _crayon_border_ribbon_path(bx0, top_y, bw, border_thick * 2.55, 91, q_step, wobble_amp=bw_wob * 1.15, segs=28)
    top_parch_trim = _crayon_border_ribbon_path(bx0, top_y - border_thick * 0.92, bw, border_thick * 0.36, 93, q_step, wobble_amp=bw_wob * 0.65, segs=24)
    top_gold_bar = _crayon_border_ribbon_path(bx0, top_y - border_thick * 0.18, bw, border_thick * 0.96, 95, q_step, wobble_amp=bw_wob * 0.72, segs=26)
    top_verm_bar = _crayon_border_ribbon_path(bx0, top_y + border_thick * 0.64, bw, border_thick * 0.44, 97, q_step, wobble_amp=bw_wob * 0.55, segs=24)
    sepia_top_rim = _sepia_taper_border_path(bx0, top_y - border_thick * 1.18, bw, border_thick * 0.54, -1.0, 91, q_step)
    sepia_in_top = _sepia_taper_border_path(bx0, top_y + border_thick * 0.94, bw, border_thick * 0.40, 1.0, 101, q_step)

    bot_ink_band = _crayon_border_ribbon_path(bx0, bot_y, bw, border_thick * 2.55, 103, q_step, wobble_amp=bw_wob * 1.15, segs=28)
    bot_parch_trim = _crayon_border_ribbon_path(bx0, bot_y + border_thick * 0.92, bw, border_thick * 0.36, 105, q_step, wobble_amp=bw_wob * 0.65, segs=24)
    bot_gold_bar = _crayon_border_ribbon_path(bx0, bot_y + border_thick * 0.18, bw, border_thick * 0.96, 107, q_step, wobble_amp=bw_wob * 0.72, segs=26)
    bot_verm_bar = _crayon_border_ribbon_path(bx0, bot_y - border_thick * 0.64, bw, border_thick * 0.44, 109, q_step, wobble_amp=bw_wob * 0.55, segs=24)
    sepia_bot_rim = _sepia_taper_border_path(bx0, bot_y + border_thick * 1.18, bw, border_thick * 0.54, 1.0, 97, q_step)
    sepia_in_bot = _sepia_taper_border_path(bx0, bot_y - border_thick * 0.94, bw, border_thick * 0.40, -1.0, 107, q_step)

    borders = (
        # Top hand-drawn crayon-ink panel border
        f'<path d="{top_ink_band}" fill="{SEPIA_UMBER}"/>'
        f'<path d="{sepia_top_rim}" fill="{INK_DEEP}" opacity="0.90"/>'
        f'<path d="{top_parch_trim}" fill="{PARCHMENT}" opacity="0.88"/>'
        f'<path d="{top_gold_bar}" fill="url(#{u}_gold_rim)" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(max(0.8, border_thick * 0.14))}"/>'
        f'<path d="{top_verm_bar}" fill="url(#{u}_verm_rim)"/>'
        f'<path d="{sepia_in_top}" fill="{SEPIA_UMBER}" opacity="0.90"/>'
        # Bottom hand-drawn crayon-ink panel border
        f'<path d="{bot_ink_band}" fill="{SEPIA_UMBER}"/>'
        f'<path d="{sepia_bot_rim}" fill="{INK_DEEP}" opacity="0.90"/>'
        f'<path d="{bot_parch_trim}" fill="{PARCHMENT}" opacity="0.88"/>'
        f'<path d="{bot_gold_bar}" fill="url(#{u}_gold_rim)" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(max(0.8, border_thick * 0.14))}"/>'
        f'<path d="{bot_verm_bar}" fill="url(#{u}_verm_rim)"/>'
        f'<path d="{sepia_in_bot}" fill="{SEPIA_UMBER}" opacity="0.90"/>'
        + "".join(border_accents)
    )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<clipPath id="{u}_panel_clip">'
        f'<rect x="{_fmt(bx0)}" y="{_fmt(by0)}" width="{_fmt(bw)}" height="{_fmt(cur_bh)}"/>'
        f'</clipPath>'
        f'<linearGradient id="{u}_panel_bg" x1="0%" y1="50%" x2="100%" y2="50%">'
        f'<stop offset="0%" stop-color="{spec["bg_edge"]}"/>'
        f'<stop offset="26%" stop-color="{spec["bg_mid"]}"/>'
        f'<stop offset="50%" stop-color="{spec["bg_glow"]}" stop-opacity="0.78"/>'
        f'<stop offset="74%" stop-color="{spec["bg_mid"]}"/>'
        f'<stop offset="100%" stop-color="{spec["bg_edge"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_skin_grad" x1="0%" y1="30%" x2="100%" y2="70%">'
        f'<stop offset="0%" stop-color="{spec["skin_sh"]}"/>'
        f'<stop offset="22%" stop-color="{spec["skin_mid"]}"/>'
        f'<stop offset="50%" stop-color="{spec["skin_hi"]}"/>'
        f'<stop offset="78%" stop-color="{spec["skin_mid"]}"/>'
        f'<stop offset="100%" stop-color="{spec["skin_sh"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_gold_rim" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{BURNISHED_GOLD}"/>'
        f'<stop offset="22%" stop-color="{TEMPLE_GOLD}"/>'
        f'<stop offset="50%" stop-color="{GOLD_GLINT}"/>'
        f'<stop offset="78%" stop-color="{RICH_GOLD}"/>'
        f'<stop offset="100%" stop-color="{DEEP_GOLD}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_verm_rim" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{KUMKUM}"/>'
        f'<stop offset="28%" stop-color="{VERMILION}"/>'
        f'<stop offset="52%" stop-color="{SACRED_FLAME}"/>'
        f'<stop offset="78%" stop-color="{VERMILION}"/>'
        f'<stop offset="100%" stop-color="{KUMKUM}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_aura_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{DIVINE_AMBER}" stop-opacity="0.90"/>'
        f'<stop offset="45%" stop-color="{spec["bg_glow"]}" stop-opacity="0.52"/>'
        f'<stop offset="100%" stop-color="{spec["bg_edge"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_trinetra_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.95"/>'
        f'<stop offset="40%" stop-color="{SACRED_FLAME}" stop-opacity="0.65"/>'
        f'<stop offset="100%" stop-color="{KUMKUM}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_trinetra_fire" cx="50%" cy="50%" r="52%">'
        f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
        f'<stop offset="42%" stop-color="{DIVINE_AMBER}"/>'
        f'<stop offset="76%" stop-color="{SACRED_FLAME}"/>'
        f'<stop offset="100%" stop-color="{KUMKUM}"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        f'<g transform="rotate({_fmt(tilt_deg)} {_fmt(cx)} {_fmt(cy)})">'
        # Cast drop shadow behind slash bar
        f'<rect x="{_fmt(bx0)}" y="{_fmt(by0 + cur_bh * 0.09)}" width="{_fmt(bw)}" '
        f'height="{_fmt(cur_bh + border_thick * 2.8)}" fill="{COSMIC_VOID}" opacity="0.54"/>'
        # Clipped bar interior
        f'<g clip-path="url(#{u}_panel_clip)">'
        f'<rect x="{_fmt(bx0)}" y="{_fmt(by0)}" width="{_fmt(bw)}" height="{_fmt(cur_bh)}" '
        f'fill="url(#{u}_panel_bg)"/>'
        + "".join(streaks)
        + face_svg
        + left_eye
        + right_eye
        + brows
        + mark_crown
        + "".join(fg_sparks)
        + f'</g>'
        + borders
        + f'</g>'
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 2. MOOD FLASH CUT (Emotional Shift Overlay)
# ---------------------------------------------------------------------------

MOOD_STYLES: Tuple[str, ...] = (
    "vermilion_wrath",
    "twilight_omen",
    "golden_darshan",
)

_MOOD_PALETTES: Dict[str, Dict[str, str]] = {
    "vermilion_wrath": {
        "vig_inner": "#e87a24",
        "vig_mid": "#c94236",
        "vig_outer": "#5a1a1c",
        "band_a": "#2a1f45",
        "band_b": "#8e2a22",
        "band_hi": "#e8a13a",
        "mote_core": "#fff4ca",
        "mote_halo": "#e87a24",
    },
    "twilight_omen": {
        "vig_inner": "#644474",
        "vig_mid": "#28386e",
        "vig_outer": "#181428",
        "band_a": "#1f1840",
        "band_b": "#5d4466",
        "band_hi": "#b88cc8",
        "mote_core": "#f4ead6",
        "mote_halo": "#b88cc8",
    },
    "golden_darshan": {
        "vig_inner": "#fff4ca",
        "vig_mid": "#e8a838",
        "vig_outer": "#9c6b1c",
        "band_a": "#c8962c",
        "band_b": "#e8c05c",
        "band_hi": "#fff8dc",
        "mote_core": "#fffbe0",
        "mote_halo": "#ffe27a",
    },
}


def mood_flash_cut(
    w: int,
    h: int,
    t: float = 0.5,
    style: str = "vermilion_wrath",
    caption_safe_y: float = 0.84,
    uid: str = "mfc",
) -> str:
    """Dramatic anime emotional shift overlay with radial vignette, diagonal brush bands & motes."""
    uid = _w4_uid(uid, "mfc")
    u = _safe_uid(uid, "mfc")
    pal = _MOOD_PALETTES.get(style, _MOOD_PALETTES["vermilion_wrath"])
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tc = _clamp01(t)
    safe_y = h * _clamp(caption_safe_y, 0.55, 0.98)

    # Smooth intensity envelope so flash feels alive across t=0..1
    intensity = 0.72 + 0.28 * math.sin(tc * math.pi)
    shift = (tc - 0.5) * w * 0.08

    # Diagonal dramatic ink-brush bands (clipped above caption_safe_y)
    bands: List[str] = []
    band_specs = [
        (-0.08, 0.14, 0.42, 0.04, 0.048, pal["band_a"], 0.42),
        (0.56, 0.02, 1.08, 0.26, 0.062, pal["band_b"], 0.36),
        (-0.06, 0.56, 0.34, 0.34, 0.044, pal["band_b"], 0.34),
        (0.64, 0.46, 1.08, 0.74, 0.056, pal["band_a"], 0.40),
        (0.08, 0.24, 0.38, 0.10, 0.014, pal["band_hi"], 0.48),
        (0.68, 0.54, 1.02, 0.70, 0.016, pal["band_hi"], 0.44),
    ]
    for idx, (x1r, y1r, x2r, y2r, thr, col, base_op) in enumerate(band_specs):
        x1 = x1r * w + shift * (1.0 if idx % 2 == 0 else -1.0)
        y1 = y1r * safe_y
        x2 = x2r * w + shift * (1.0 if idx % 2 == 0 else -1.0)
        y2 = y2r * safe_y
        mx = (x1 + x2) * 0.5
        my = (y1 + y2) * 0.5
        # Perpendicular half-thickness for tapered brush ribbon
        dx, dy = x2 - x1, y2 - y1
        ln = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        half_t = thr * h * 0.5 * intensity
        d = (
            f"M{_fmt(x1)},{_fmt(y1)} "
            f"Q{_fmt(mx + nx * half_t)},{_fmt(my + ny * half_t)} {_fmt(x2)},{_fmt(y2)} "
            f"Q{_fmt(mx - nx * half_t)},{_fmt(my - ny * half_t)} {_fmt(x1)},{_fmt(y1)} Z"
        )
        bands.append(f'<path d="{d}" fill="{col}" opacity="{_fmt(base_op * intensity)}"/>')

    # Floating energy motes
    motes: List[str] = []
    for k in range(20):
        mx = (_hash01(k, 31, 1) * w + tc * w * (0.06 + 0.08 * _hash01(k, 31, 2))) % w
        my = (_hash01(k, 31, 3) * safe_y - tc * safe_y * (0.12 + 0.14 * _hash01(k, 31, 4))) % safe_y
        r = max(2.0, min(w, h) * (0.004 + 0.008 * _hash01(k, 31, 5)))
        twinkle = 0.45 + 0.55 * math.sin(tc * math.tau + k * 1.3)
        motes.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(r * 2.4)}" '
            f'fill="url(#{u}_mote_g)" opacity="{_fmt(0.42 * twinkle * intensity)}"/>'
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(r * 0.72)}" '
            f'fill="{pal["mote_core"]}" opacity="{_fmt(0.86 * twinkle * intensity)}"/>'
        )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<clipPath id="{u}_safe_clip"><rect x="0" y="0" width="{w}" height="{_fmt(safe_y)}"/></clipPath>'
        f'<radialGradient id="{u}_vig" cx="50%" cy="44%" r="68%">'
        f'<stop offset="0%" stop-color="{pal["vig_inner"]}" stop-opacity="0"/>'
        f'<stop offset="48%" stop-color="{pal["vig_inner"]}" stop-opacity="{_fmt(0.08 * intensity)}"/>'
        f'<stop offset="78%" stop-color="{pal["vig_mid"]}" stop-opacity="{_fmt(0.36 * intensity)}"/>'
        f'<stop offset="100%" stop-color="{pal["vig_outer"]}" stop-opacity="{_fmt(0.66 * intensity)}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_caption_fade" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["vig_outer"]}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{pal["vig_outer"]}" stop-opacity="{_fmt(0.20 * intensity)}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_mote_g" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["mote_core"]}" stop-opacity="0.95"/>'
        f'<stop offset="45%" stop-color="{pal["mote_halo"]}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{pal["mote_halo"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        # Radial vignette wash
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_vig)"/>'
        # Subtle lower-edge anchor wash keeping caption zone legible
        f'<rect x="0" y="{_fmt(safe_y)}" width="{w}" height="{_fmt(h - safe_y)}" fill="url(#{u}_caption_fade)"/>'
        # Diagonal ink-brush bands & floating energy motes in safe zone
        f'<g clip-path="url(#{u}_safe_clip)">'
        + "".join(bands)
        + "".join(motes)
        + f'</g>'
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 3. FALLING PETALS (Marigold, Lotus, Ashoka)
# ---------------------------------------------------------------------------

PETAL_KINDS: Tuple[str, ...] = ("marigold", "lotus", "ashoka")

_PETAL_PALETTES: Dict[str, Dict[str, str]] = {
    "marigold": {
        "fill_a": MARIGOLD,
        "fill_b": SACRED_FLAME,
        "hi": "#f4ce6a",
        "vein": "#a85218",
        "ink": "#5a2e16",
    },
    "lotus": {
        "fill_a": LOTUS_ROSE,
        "fill_b": LOTUS_MID,
        "hi": LOTUS_BLUSH,
        "vein": "#9e2c4e",
        "ink": "#4a1c34",
    },
    "ashoka": {
        "fill_a": TERRACOTTA,
        "fill_b": SACRED_FLAME,
        "hi": "#f4c274",
        "vein": KUMKUM,
        "ink": "#4a2218",
    },
}


def _petal_shape(kind: str, sz: float, pal: Dict[str, str], grad_id: str, flip: bool, is_near: bool = False) -> str:
    """Return local-origin 2.5D hand-drawn cupped petal path with botanical veins, shadow fold & rim sheen."""
    sx = -1.0 if flip else 1.0
    if kind == "marigold":
        # Scalloped ruffled marigold petal with 3-lobe organic tip
        d = (
            f"M0,{_fmt(sz * 0.62)} "
            f"C{_fmt(-sz * 0.56 * sx)},{_fmt(sz * 0.36)} {_fmt(-sz * 0.66 * sx)},{_fmt(-sz * 0.28)} "
            f"{_fmt(-sz * 0.30 * sx)},{_fmt(-sz * 0.62)} "
            f"Q{_fmt(-sz * 0.12 * sx)},{_fmt(-sz * 0.48)} 0,{_fmt(-sz * 0.64)} "
            f"Q{_fmt(sz * 0.12 * sx)},{_fmt(-sz * 0.48)} {_fmt(sz * 0.30 * sx)},{_fmt(-sz * 0.62)} "
            f"C{_fmt(sz * 0.66 * sx)},{_fmt(-sz * 0.28)} {_fmt(sz * 0.56 * sx)},{_fmt(sz * 0.36)} "
            f"0,{_fmt(sz * 0.62)} Z"
        )
    elif kind == "lotus":
        # Cupped teardrop lotus petal with poised tip
        d = (
            f"M0,{_fmt(-sz * 0.84)} "
            f"C{_fmt(sz * 0.60 * sx)},{_fmt(-sz * 0.34)} {_fmt(sz * 0.54 * sx)},{_fmt(sz * 0.44)} "
            f"0,{_fmt(sz * 0.72)} "
            f"C{_fmt(-sz * 0.54 * sx)},{_fmt(sz * 0.44)} {_fmt(-sz * 0.60 * sx)},{_fmt(-sz * 0.34)} "
            f"0,{_fmt(-sz * 0.84)} Z"
        )
    else:  # ashoka
        # Slender pointed Ashoka blossom petal
        d = (
            f"M0,{_fmt(-sz * 0.88)} "
            f"C{_fmt(sz * 0.42 * sx)},{_fmt(-sz * 0.28)} {_fmt(sz * 0.36 * sx)},{_fmt(sz * 0.46)} "
            f"0,{_fmt(sz * 0.74)} "
            f"C{_fmt(-sz * 0.36 * sx)},{_fmt(sz * 0.46)} {_fmt(-sz * 0.42 * sx)},{_fmt(-sz * 0.28)} "
            f"0,{_fmt(-sz * 0.88)} Z"
        )

    # 2.5D cupped inner shadow crescent on shaded half
    cup_shadow = (
        f'<path d="M{_fmt(sz * 0.04 * sx)},{_fmt(-sz * 0.44)} '
        f'C{_fmt(sz * 0.42 * sx)},{_fmt(-sz * 0.12)} {_fmt(sz * 0.36 * sx)},{_fmt(sz * 0.36)} '
        f'0,{_fmt(sz * 0.58)} '
        f'C{_fmt(sz * 0.18 * sx)},{_fmt(sz * 0.26)} {_fmt(sz * 0.18 * sx)},{_fmt(-sz * 0.14)} '
        f'{_fmt(sz * 0.04 * sx)},{_fmt(-sz * 0.44)} Z" '
        f'fill="{pal["vein"]}" opacity="0.28"/>'
    )
    # Main midrib + twin delicate lateral botanical veins
    vein = (
        f'<path d="M0,{_fmt(-sz * 0.52)} Q{_fmt(sz * 0.08 * sx)},0 0,{_fmt(sz * 0.54)}" '
        f'fill="none" stroke="{pal["vein"]}" stroke-width="{_fmt(max(0.85, sz * 0.062))}" '
        f'stroke-linecap="round" opacity="0.58"/>'
        f'<path d="M{_fmt(sz * 0.02 * sx)},{_fmt(sz * 0.08)} Q{_fmt(-sz * 0.16 * sx)},{_fmt(-sz * 0.10)} '
        f'{_fmt(-sz * 0.24 * sx)},{_fmt(-sz * 0.28)}" fill="none" stroke="{pal["vein"]}" '
        f'stroke-width="{_fmt(max(0.6, sz * 0.042))}" stroke-linecap="round" opacity="0.40"/>'
    )
    # Curved sunlit rim highlight along the lit edge
    sheen = (
        f'<path d="M{_fmt(-sz * 0.12 * sx)},{_fmt(-sz * 0.46)} '
        f'Q{_fmt(-sz * 0.36 * sx)},{_fmt(-sz * 0.08)} {_fmt(-sz * 0.18 * sx)},{_fmt(sz * 0.32)}" '
        f'fill="none" stroke="{pal["hi"]}" stroke-width="{_fmt(max(1.2, sz * 0.11))}" '
        f'stroke-linecap="round" opacity="0.62"/>'
    )
    # Variable-weight hand-drawn sepia-ink tapered shadow rim on lower-right curve
    sepia_taper = (
        f'<path d="M{_fmt(sz * 0.14 * sx)},{_fmt(-sz * 0.50)} '
        f'C{_fmt(sz * 0.56 * sx)},{_fmt(-sz * 0.14)} {_fmt(sz * 0.50 * sx)},{_fmt(sz * 0.42)} '
        f'0,{_fmt(sz * 0.72)} '
        f'C{_fmt(sz * 0.38 * sx)},{_fmt(sz * 0.36)} {_fmt(sz * 0.44 * sx)},{_fmt(-sz * 0.10)} '
        f'{_fmt(sz * 0.14 * sx)},{_fmt(-sz * 0.50)} Z" '
        f'fill="{SEPIA_UMBER}" opacity="0.72"/>'
    )
    near_rim = (
        f'<path d="{d}" fill="none" stroke="{BUTTER_CREAM}" '
        f'stroke-width="{_fmt(max(1.1, sz * 0.08))}" opacity="0.34"/>'
        if is_near
        else ""
    )
    return (
        f'{near_rim}'
        f'<path d="{d}" fill="url(#{grad_id})" stroke="{SEPIA_UMBER}" '
        f'stroke-width="{_fmt(max(0.85, sz * 0.068))}" stroke-linejoin="round"/>'
        f'{cup_shadow}{sepia_taper}{sheen}{vein}'
    )


def falling_petals(
    w: int,
    h: int,
    t: float = 0.0,
    kind: str = "marigold",
    count: int = 18,
    seed: int = 7,
    uid: str = "pet",
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.24,
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe 2.5D foreground petals with enforced center clearance (>= 0.38-0.40 when
    `face_safe=True`), variable-weight warm-sepia ink tapers, and 12 Hz on-twos crayon boil cadence."""
    uid = _w4_uid(uid, "pet")
    u = _safe_uid(uid, "pet")
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    norm_kind = kind if kind in _PETAL_PALETTES else "marigold"
    pal = _PETAL_PALETTES[norm_kind]
    n = max(1, min(120, int(_finite(count, 18.0))))
    seed = int(_finite(seed, 7.0))
    tf = _finite_t(t)
    q_tc, q_step = _crayon_boil_step(tf, hz=12.0)
    fx = _clamp(focal_x, 0.12, 0.88) * w
    fy = _clamp(focal_y, 0.12, 0.88) * h
    eff_safe_ratio = _resolve_face_safe_ratio(
        safe_radius_ratio, face_safe=face_safe, view=norm_v, lo=0.0, hi=0.50, floor_front=0.38, floor_angled=0.40
    )
    safe_r = eff_safe_ratio * min(w, h)

    base_scale = min(w, h) / 760.0
    pad = 54.0 * max(0.65, base_scale)
    span_w = w + 2.0 * pad
    span_h = h + 2.0 * pad
    wind_bias = 1.45 if norm_v == "side" else (1.18 if norm_v == "3/4" else 1.0)

    far_items: List[str] = []
    near_items: List[str] = []
    for i in range(n):
        # 3 depth tiers: far soft atmospheric -> mid crisp -> near foreground swooping
        depth = 0.36 + 0.64 * _hash01(i, seed, 1)
        is_near = depth >= 0.78
        x0 = _hash01(i, seed, 2) * span_w
        y0 = _hash01(i, seed, 3) * span_h
        fall_speed = span_h * (1.0 if depth < 0.72 else 2.0)
        drift_dir = 1.0 if (norm_v == "side" or i % 2 == 0) else -1.0
        drift_x = span_w * drift_dir * (1.0 if abs(wind_bias) < 1.3 else 2.0)
        sway_amp = w * (0.020 + 0.028 * depth)
        sway_freq = math.tau * float(1 + (i % 2))
        phase = _hash01(i, seed, 6) * math.tau

        px = ((x0 + drift_x * tf + sway_amp * math.sin(tf * sway_freq + phase)) % span_w) - pad
        py = ((y0 + fall_speed * tf) % span_h) - pad

        # 12 Hz on-twos crayon boil micro-jitter + crown/face safe-zone deflection
        bdx, bdy = _crayon_boil_offset(i, q_step, seed, 1.35 * max(0.58, base_scale))
        px, py, safe_op = _deflect_outside_crown_safe(px + bdx, py + bdy, fx, fy, safe_r, crown_lift=0.28, margin=1.12)

        rot = (_hash01(i, seed, 7) * 360.0) + tf * 360.0 * (1.0 if i % 2 == 0 else -1.0) + (bdx * 1.4)
        # 2.5D flutter foreshortening + 12 Hz on-twos crayon boil cadence
        flutter_sx = 0.58 + 0.42 * abs(math.cos(q_tc * math.tau * float(1 + (i % 2)) + phase))
        sz = (14.5 + 17.5 * depth) * max(0.58, base_scale)
        shimmer = 0.84 + 0.16 * _on_twos_shimmer(tf, i, seed=seed, hz=12.0)
        op = (0.48 + 0.46 * depth) * safe_op * shimmer
        grad_id = f"{u}_pg_{i % 2}"

        shape = _petal_shape(norm_kind, sz, pal, grad_id, flip=(i % 3 == 0), is_near=is_near)
        elem = (
            f'<g transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)}) '
            f'scale({_fmt(flutter_sx)} 1.00)" opacity="{_fmt(_clamp(op, 0.18, 0.96))}">{shape}</g>'
        )
        if is_near:
            near_items.append(elem)
        else:
            far_items.append(elem)

    # Delicate floating blossom pollen specks with 12 Hz on-twos twinkle & crown-safe falloff
    pollen: List[str] = []
    n_pollen = max(4, min(18, n // 2))
    for k in range(n_pollen):
        mx = ((_hash01(k, seed + 17, 1) * span_w + span_w * tf * 0.5) % span_w) - pad
        my = ((_hash01(k, seed + 17, 2) * span_h + span_h * tf) % span_h) - pad
        mx, my, p_safe = _deflect_outside_crown_safe(mx, my, fx, fy, safe_r * 0.92, crown_lift=0.22, margin=1.06)
        mr = (1.6 + 2.2 * _hash01(k, seed + 17, 3)) * max(0.6, base_scale)
        tw = 0.44 + 0.56 * _on_twos_shimmer(tf, k, seed=seed + 17, hz=12.0)
        pollen.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{pal["hi"]}" opacity="{_fmt(_clamp(0.66 * tw * p_safe, 0.12, 0.82))}"/>'
        )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<linearGradient id="{u}_pg_0" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["hi"]}"/>'
        f'<stop offset="45%" stop-color="{pal["fill_a"]}"/>'
        f'<stop offset="100%" stop-color="{pal["fill_b"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_pg_1" x1="100%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["hi"]}"/>'
        f'<stop offset="40%" stop-color="{pal["fill_b"]}"/>'
        f'<stop offset="100%" stop-color="{pal["fill_a"]}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(far_items)
        + "".join(pollen)
        + "".join(near_items)
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 4. BATTLE EMBERS (Rising Glowing Sparks, Comet Trails & Curling Ash Flecks)
# ---------------------------------------------------------------------------

def battle_embers(
    w: int,
    h: int,
    t: float = 0.0,
    count: int = 24,
    seed: int = 11,
    uid: str = "emb",
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.24,
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe rising warm saffron/vermilion/gold embers with enforced center clearance
    (>= 0.38-0.40 when `face_safe=True`), variable-weight warm-sepia ink tapered comet tails,
    and 12 Hz on-twos crayon boil cadence."""
    uid = _w4_uid(uid, "emb")
    u = _safe_uid(uid, "emb")
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    n = max(1, min(150, int(_finite(count, 24.0))))
    seed = int(_finite(seed, 11.0))
    tf = _finite_t(t)
    q_tc, q_step = _crayon_boil_step(tf, hz=12.0)
    fx = _clamp(focal_x, 0.12, 0.88) * w
    fy = _clamp(focal_y, 0.12, 0.88) * h
    eff_safe_ratio = _resolve_face_safe_ratio(
        safe_radius_ratio, face_safe=face_safe, view=norm_v, lo=0.0, hi=0.50, floor_front=0.38, floor_angled=0.40
    )
    safe_r = eff_safe_ratio * min(w, h)
    base_scale = max(0.60, min(w, h) / 760.0)
    pad = 44.0 * base_scale
    span_w = w + 2.0 * pad
    span_h = h + 2.0 * pad
    wind_tilt_bias = 14.0 if norm_v == "side" else (6.0 if norm_v == "3/4" else 0.0)

    far_embers: List[str] = []
    ash_parts: List[str] = []
    near_embers: List[str] = []

    for i in range(n):
        is_ash = (i % 4 == 3)
        depth = 0.35 + 0.65 * _hash01(i, seed, 1)
        x0 = _hash01(i, seed, 2) * span_w
        y0 = _hash01(i, seed, 3) * span_h
        rise_speed = span_h * (1.0 if depth < 0.72 else 2.0)
        wind_x = span_w * (1.0 if (norm_v == "side" or i % 3 == 0) else 0.0)
        curl_amp = w * (0.016 + 0.024 * _hash01(i, seed, 5))
        phase = _hash01(i, seed, 6) * math.tau

        px = ((x0 + wind_x * tf + curl_amp * math.sin(tf * math.tau * float(1 + (i % 2)) + phase)) % span_w) - pad
        py = ((y0 - rise_speed * tf) % span_h) - pad

        # 12 Hz on-twos crayon boil jitter + crown/face safe-zone deflection
        bdx, bdy = _crayon_boil_offset(i, q_step, seed, 1.4 * base_scale)
        px, py, safe_op = _deflect_outside_crown_safe(px + bdx, py + bdy, fx, fy, safe_r, crown_lift=0.28, margin=1.12)

        if is_ash:
            sz = (6.2 + 8.5 * depth) * base_scale
            rot = (_hash01(i, seed, 7) * 360.0) + tf * 360.0 * (1.0 if i % 2 == 0 else -1.0)
            ash_col = ASH_DARK if (i % 8 == 3) else SEPIA_UMBER
            rim_col = EMBER_VERMILION if (i % 2 == 0) else SAFFRON
            shimmer_a = 0.82 + 0.18 * _on_twos_shimmer(tf, i, seed=seed + 3, hz=12.0)
            ash_parts.append(
                f'<g transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)})" '
                f'opacity="{_fmt(_clamp((0.55 + 0.35 * depth) * safe_op * shimmer_a, 0.16, 0.92))}">'
                f'<path d="M{_fmt(-sz)},{_fmt(-sz * 0.26)} Q0,{_fmt(-sz * 0.78)} {_fmt(sz * 0.94)},{_fmt(sz * 0.16)} '
                f'Q{_fmt(sz * 0.12)},{_fmt(sz * 0.60)} {_fmt(-sz)},{_fmt(-sz * 0.26)} Z" '
                f'fill="{ash_col}" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(1.05 * base_scale)}" stroke-linejoin="round"/>'
                # Glowing burnt-ember edge glint on ash flake
                f'<path d="M{_fmt(-sz * 0.85)},{_fmt(-sz * 0.24)} Q0,{_fmt(-sz * 0.72)} {_fmt(sz * 0.72)},{_fmt(sz * 0.06)}" '
                f'fill="none" stroke="{rim_col}" stroke-width="{_fmt(1.25 * base_scale)}" '
                f'stroke-linecap="round" opacity="0.78"/>'
                f'</g>'
            )
        else:
            r = (3.0 + 5.2 * depth) * base_scale
            flicker = 0.62 + 0.38 * _on_twos_shimmer(tf, i, seed=seed, hz=12.0)
            tilt = wind_tilt_bias + (-20.0 + 40.0 * _hash01(i, seed, 9))
            halo_id = f"{u}_halo_gold" if (i % 2 == 0) else f"{u}_halo_verm"
            tail_col = SAFFRON if (i % 2 == 0) else VERMILION
            core_col = SOLAR_HALO if (depth > 0.72) else (AURA_CREAM if (i % 3 != 0) else DIVINE_AMBER)

            # Curved fiery comet tail with variable-weight warm-sepia ink taper & 12 Hz boil
            tail_len = (17.0 + 30.0 * depth) * base_scale
            boil_curl = (_hash01(i * 5 + q_step, seed, 13) - 0.5) * 11.0 * base_scale
            comet_tail = (
                f'<path d="M{_fmt(-r * 0.66)},{_fmt(r * 0.55)} '
                f'Q{_fmt(boil_curl - r * 0.25)},{_fmt(tail_len * 0.55)} 0,{_fmt(tail_len * 1.12)} '
                f'Q{_fmt(boil_curl + r * 0.78)},{_fmt(tail_len * 0.45)} {_fmt(r * 0.66)},{_fmt(r * 0.55)} Z" '
                f'fill="{tail_col}" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.85 * base_scale)}" '
                f'stroke-opacity="0.58" opacity="{_fmt(0.68 * flicker)}"/>'
                f'<path d="M{_fmt(r * 0.26)},{_fmt(r * 0.62)} '
                f'Q{_fmt(boil_curl + r * 0.45)},{_fmt(tail_len * 0.46)} 0,{_fmt(tail_len * 1.04)}" '
                f'fill="none" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(1.05 * base_scale)}" '
                f'stroke-linecap="round" opacity="{_fmt(0.52 * flicker)}"/>'
                if depth >= 0.50
                else ""
            )
            # Crisp 4-point incandescent spark glint on hero near embers
            spark_star = (
                f'<path d="{_sakuga_star4_d(0.0, 0.0, r * 2.25, r * 0.40)}" '
                f'fill="{BUTTER_CREAM}" opacity="{_fmt(0.78 * flicker)}"/>'
                if depth >= 0.80
                else ""
            )
            ember_svg = (
                f'<g transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(tilt)})" '
                f'opacity="{_fmt(_clamp((0.58 + 0.40 * depth) * flicker * safe_op, 0.16, 0.98))}">'
                f'<circle cx="0" cy="0" r="{_fmt(r * 3.5)}" fill="url(#{halo_id})"/>'
                f'{comet_tail}'
                f'<ellipse cx="0" cy="0" rx="{_fmt(r * 0.72)}" ry="{_fmt(r * 1.65)}" fill="{core_col}" '
                f'stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.55 * base_scale)}" stroke-opacity="0.42"/>'
                f'{spark_star}'
                f'</g>'
            )
            if depth < 0.55:
                far_embers.append(ember_svg)
            else:
                near_embers.append(ember_svg)

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<radialGradient id="{u}_halo_gold" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.96"/>'
        f'<stop offset="36%" stop-color="{SAFFRON}" stop-opacity="0.68"/>'
        f'<stop offset="72%" stop-color="{SACRED_FLAME}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{SACRED_FLAME}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_halo_verm" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{DIVINE_AMBER}" stop-opacity="0.96"/>'
        f'<stop offset="38%" stop-color="{VERMILION}" stop-opacity="0.68"/>'
        f'<stop offset="74%" stop-color="{EMBER_VERMILION}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{KUMKUM}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(far_embers)
        + "".join(ash_parts)
        + "".join(near_embers)
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 5. MONSOON RAIN STREAKS (Two 2.5D Depth Planes + Ground-Splash Arcs)
# ---------------------------------------------------------------------------

def monsoon_rain_streaks(
    w: int,
    h: int,
    t: float = 0.0,
    count: int = 28,
    angle_deg: float = -16.0,
    seed: int = 19,
    uid: str = "rain",
) -> str:
    """Two-depth-plane warm-parchment & muted-slate monsoon rain streaks with ground splashes."""
    uid = _w4_uid(uid, "rain")
    u = _safe_uid(uid, "rain")
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    n = max(2, min(180, int(_finite(count, 28.0))))
    seed = int(_finite(seed, 19.0))
    tf = _finite_t(t)
    base_scale = max(0.55, min(w, h) / 900.0)

    rad = math.radians(_finite(angle_deg, -16.0))
    # Direction vector of falling rain (negative angle_deg slants down-left)
    vx = math.sin(rad)
    vy = math.cos(rad)

    pad = 120.0 * base_scale
    span_w = w + 2.0 * pad
    span_h = h + 2.0 * pad

    far_streaks: List[str] = []
    near_streaks: List[str] = []

    for i in range(n):
        is_near = (i % 3 == 0)
        x0 = _hash01(i, seed, 1) * span_w
        y0 = _hash01(i, seed, 2) * span_h
        step_y = span_h * (2.0 if is_near else 1.0)
        step_x = round((step_y * (vx / vy if abs(vy) > 1e-6 else 0.0)) / span_w) * span_w
        length = (62.0 + 48.0 * _hash01(i, seed, 4)) * base_scale * (1.28 if is_near else 0.72)
        stroke_w = (2.3 if is_near else 1.35) * base_scale

        px = ((x0 + step_x * tf) % span_w) - pad
        py = ((y0 + step_y * tf) % span_h) - pad
        x2 = px + vx * length
        y2 = py + vy * length

        op = (0.48 + 0.24 * _hash01(i, seed, 5)) if is_near else (0.26 + 0.18 * _hash01(i, seed, 5))
        col = PARCHMENT if is_near else (STEEL_SLATE if i % 2 == 0 else IRON_DUSK)

        line_svg = (
            f'<line x1="{_fmt(px)}" y1="{_fmt(py)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{col}" stroke-width="{_fmt(stroke_w)}" '
            f'stroke-linecap="round" opacity="{_fmt(op)}"/>'
        )
        if is_near:
            near_streaks.append(line_svg)
        else:
            far_streaks.append(line_svg)

    # Occasional ground-splash arcs along lower ~12%..18% of frame
    splashes: List[str] = []
    splash_count = max(3, min(10, n // 4))
    for k in range(splash_count):
        cyc = (tf * 2.0 + _hash01(k, seed, 11)) % 1.0
        sx = w * (0.06 + 0.88 * _hash01(k, seed, 12))
        sy = h * (0.84 + 0.12 * _hash01(k, seed, 13))
        rx = (8.0 + 22.0 * cyc) * base_scale
        ry = rx * 0.28
        fade = math.sin(cyc * math.pi)
        op = 0.52 * fade
        if op > 0.04:
            # Ground water-ripple ellipse + tiny twin splash arcs
            arc_h = (6.0 + 12.0 * fade) * base_scale
            splashes.append(
                f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="none" stroke="{AGED_PARCHMENT}" stroke-width="{_fmt(1.4 * base_scale)}" '
                f'opacity="{_fmt(op)}"/>'
                f'<path d="M{_fmt(sx - rx * 0.35)},{_fmt(sy)} '
                f'Q{_fmt(sx - rx * 0.65)},{_fmt(sy - arc_h)} {_fmt(sx - rx * 0.85)},{_fmt(sy - arc_h * 0.35)}" '
                f'fill="none" stroke="{WARM_SILVER}" stroke-width="{_fmt(1.3 * base_scale)}" '
                f'stroke-linecap="round" opacity="{_fmt(op * 0.9)}"/>'
                f'<path d="M{_fmt(sx + rx * 0.35)},{_fmt(sy)} '
                f'Q{_fmt(sx + rx * 0.65)},{_fmt(sy - arc_h)} {_fmt(sx + rx * 0.85)},{_fmt(sy - arc_h * 0.35)}" '
                f'fill="none" stroke="{WARM_SILVER}" stroke-width="{_fmt(1.3 * base_scale)}" '
                f'stroke-linecap="round" opacity="{_fmt(op * 0.9)}"/>'
            )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(far_streaks)
        + "".join(near_streaks)
        + "".join(splashes)
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 6. SANCTUM GOD RAYS (Diagonal Sunlit Shafts & Floating Golden Dust Motes)
# ---------------------------------------------------------------------------

GOD_RAY_TONES: Tuple[str, ...] = (
    "golden_hour",
    "dawn_incense",
    "moonlit_sanctum",
    "saffron_aarti",
)

_RAY_PALETTES: Dict[str, Dict[str, str]] = {
    "golden_hour": {
        "top": BUTTER_CREAM,
        "mid": DIVINE_AMBER,
        "end": TEMPLE_GOLD,
        "mote": SOLAR_HALO,
        "mote_halo": BRIGHT_GOLD,
    },
    "dawn_incense": {
        "top": IVORY_HI,
        "mid": MORNING_PEACH,
        "end": SUTALA_EMBER,
        "mote": BUTTER_CREAM,
        "mote_halo": MORNING_HAZE,
    },
    "moonlit_sanctum": {
        "top": MOON_GLOW,
        "mid": MOON_BEAM,
        "end": WARM_SILVER,
        "mote": IVORY_HI,
        "mote_halo": MOON_BEAM,
    },
    "saffron_aarti": {
        "top": AURA_CREAM,
        "mid": SAFFRON,
        "end": SACRED_FLAME,
        "mote": BUTTER_CREAM,
        "mote_halo": SAFFRON,
    },
}


def sanctum_god_rays(
    w: int,
    h: int,
    t: float = 0.0,
    rays: int = 5,
    tone: str = "golden_hour",
    uid: str = "ray",
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.24,
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe volumetric sunlit temple/forest light shafts with enforced center clearance
    (>= 0.38-0.40 when `face_safe=True`), variable-weight warm-sepia clerestory dust wisps,
    and 12 Hz on-twos crayon boil shimmer across `front`, `3/4`, and `side`."""
    uid = _w4_uid(uid, "ray")
    u = _safe_uid(uid, "ray")
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    pal = _RAY_PALETTES.get(tone, _RAY_PALETTES["golden_hour"])
    n_rays = max(1, min(14, int(_finite(rays, 5.0))))
    tf = _finite_t(t)
    q_tc, q_step = _crayon_boil_step(tf, hz=12.0)
    fx = _clamp(focal_x, 0.12, 0.88) * w
    fy = _clamp(focal_y, 0.12, 0.88) * h
    eff_safe_ratio = _resolve_face_safe_ratio(
        safe_radius_ratio, face_safe=face_safe, view=norm_v, lo=0.0, hi=0.50, floor_front=0.38, floor_angled=0.40
    )
    safe_r = eff_safe_ratio * min(w, h)
    base_scale = max(0.60, min(w, h) / 760.0)

    # View-adaptive raking diagonal slant
    slant_mult = 1.32 if norm_v == "side" else (1.12 if norm_v == "3/4" else 1.0)

    shafts_soft: List[str] = []
    shafts_mid: List[str] = []
    shafts_core: List[str] = []
    beam_centers: List[Tuple[float, float]] = []

    for k in range(n_rays):
        frac = (k + 0.5) / n_rays
        shimmer = 0.70 + 0.30 * _on_twos_shimmer(tf, k, seed=43, hz=12.0)
        sway = math.sin(tf * math.tau + k * 1.1) * w * 0.014

        # Originate from upper-left clerestory/canopy, fanning diagonally down-right
        top_x = w * (0.02 + 0.58 * frac) + sway
        top_w = w * (0.048 + 0.036 * _hash01(k, 43, 1))
        bot_x = top_x + w * (0.26 + 0.15 * frac) * slant_mult
        bot_w = top_w * (2.45 + 0.50 * _hash01(k, 43, 2))
        beam_centers.append((top_x, bot_x))

        # Evaluate closest perpendicular point on shaft centerline to face/crown sanctuary
        bx_at_fy = top_x + (bot_x - top_x) * (fy / max(1.0, float(h)))
        face_fall = _radial_safe_falloff(bx_at_fy, fy, fx, fy, safe_r, feather_mult=1.62, crown_lift=0.26)
        if face_safe:
            beam_safe_mult = 0.10 + 0.90 * face_fall
            soft_safe_mult = 0.22 + 0.78 * face_fall
            core_safe_mult = 0.03 + 0.97 * face_fall
        else:
            beam_safe_mult = 0.36 + 0.64 * face_fall
            soft_safe_mult = 0.55 + 0.45 * face_fall
            core_safe_mult = 0.18 + 0.82 * face_fall

        # Layer 1: Wide soft atmospheric outer halo beam
        sw_top = top_w * 1.75
        sw_bot = bot_w * 1.62
        pts_soft = (
            f"{_fmt(top_x - sw_top * 0.5)},-12 "
            f"{_fmt(top_x + sw_top * 0.5)},-12 "
            f"{_fmt(bot_x + sw_bot * 0.5)},{_fmt(h + 12)} "
            f"{_fmt(bot_x - sw_bot * 0.5)},{_fmt(h + 12)}"
        )
        op_soft = (0.14 + 0.09 * _hash01(k, 43, 3)) * shimmer * soft_safe_mult
        shafts_soft.append(f'<polygon points="{pts_soft}" fill="url(#{u}_shaft_soft)" opacity="{_fmt(op_soft)}"/>')

        # Layer 2: Primary volumetric sunlit shaft
        pts_mid = (
            f"{_fmt(top_x - top_w * 0.5)},-10 "
            f"{_fmt(top_x + top_w * 0.5)},-10 "
            f"{_fmt(bot_x + bot_w * 0.5)},{_fmt(h + 10)} "
            f"{_fmt(bot_x - bot_w * 0.5)},{_fmt(h + 10)}"
        )
        op_mid = (0.24 + 0.16 * _hash01(k, 43, 3)) * shimmer * beam_safe_mult
        shafts_mid.append(f'<polygon points="{pts_mid}" fill="url(#{u}_shaft)" opacity="{_fmt(op_mid)}"/>')

        # Layer 3: Slender incandescent inner core filament (crisp outside face/crown safe zone)
        cw_top = top_w * 0.28
        cw_bot = bot_w * 0.24
        pts_core = (
            f"{_fmt(top_x - cw_top * 0.5)},-10 "
            f"{_fmt(top_x + cw_top * 0.5)},-10 "
            f"{_fmt(bot_x + cw_bot * 0.5)},{_fmt(h + 10)} "
            f"{_fmt(bot_x - cw_bot * 0.5)},{_fmt(h + 10)}"
        )
        op_core = (0.26 + 0.18 * _hash01(k, 43, 5)) * shimmer * core_safe_mult
        shafts_core.append(f'<polygon points="{pts_core}" fill="url(#{u}_shaft_core)" opacity="{_fmt(op_core)}"/>')

        # Variable-weight hand-drawn warm-sepia clerestory dust wisps on 12 Hz boil flanking outer shafts
        if face_fall > 0.28:
            d_wisp_r = _wobbly_spindle_streak_path(
                top_x + top_w * 0.50, h * 0.03, bot_x + bot_w * 0.38, h * 0.78,
                2.10 * base_scale, 0.30, 1.15 * base_scale, 43 + q_step, k, segs=8
            )
            d_wisp_l = _wobbly_spindle_streak_path(
                top_x - top_w * 0.46, h * 0.06, bot_x - bot_w * 0.34, h * 0.68,
                1.55 * base_scale, 0.36, 0.95 * base_scale, 47 + q_step, k, segs=7
            )
            shafts_core.append(
                f'<path d="{d_wisp_r}" fill="{SEPIA_UMBER}" opacity="{_fmt(0.16 * shimmer * face_fall)}"/>'
                f'<path d="{d_wisp_l}" fill="{BARK_UMBER}" opacity="{_fmt(0.13 * shimmer * face_fall)}"/>'
            )

    # Gently drifting warm golden dust motes & kirakira glints suspended in the light shafts
    motes: List[str] = []
    mote_count = 18 + n_rays * 4
    for j in range(mote_count):
        # Concentrate 65% of motes directly along the volumetric beam corridors
        if j % 3 != 2 and beam_centers:
            bx_top, bx_bot = beam_centers[j % len(beam_centers)]
            v_frac = (_hash01(j, 53, 2) + tf * 0.14) % 1.0
            base_mx = bx_top + (bx_bot - bx_top) * v_frac + (_hash01(j, 53, 1) - 0.5) * w * 0.14
            mx = (base_mx + math.sin(tf * math.tau + j * 1.1) * w * 0.015) % w
            my = (v_frac * h * 0.92 + math.cos(tf * math.tau + j * 1.3) * h * 0.020) % h
        else:
            mx = (_hash01(j, 53, 1) * w * 0.92 + w * 0.04 + math.sin(tf * math.tau + j) * w * 0.016) % w
            my = (_hash01(j, 53, 2) * h * 0.88 + math.sin(tf * math.tau + j * 1.3) * h * 0.024) % h

        # Smooth radial safe-zone falloff so motes/stars never stab deity eyes or crown
        m_safe = _radial_safe_falloff(mx, my, fx, fy, safe_r, feather_mult=1.55, crown_lift=0.24)
        if m_safe < 0.06:
            continue

        r = (2.2 + 4.2 * _hash01(j, 53, 4)) * base_scale
        twinkle = 0.42 + 0.58 * _on_twos_shimmer(tf, j, seed=53, hz=12.0)
        motes.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(r * 2.9)}" '
            f'fill="url(#{u}_mote)" opacity="{_fmt(0.46 * twinkle * m_safe)}"/>'
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(r * 0.70)}" '
            f'fill="{pal["mote"]}" opacity="{_fmt(0.88 * twinkle * m_safe)}"/>'
        )
        # Delicate 4-point sunlit dust glint on brightest motes outside safe zone
        if j % 5 == 0 and m_safe > 0.45:
            sr = r * (2.2 + 0.9 * twinkle)
            motes.append(
                f'<path d="{_sakuga_star4_d(mx, my, sr, sr * 0.24)}" '
                f'fill="{pal["mote"]}" opacity="{_fmt(0.76 * twinkle * m_safe)}"/>'
            )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<radialGradient id="{u}_top_bloom" cx="32%" cy="0%" r="58%">'
        f'<stop offset="0%" stop-color="{pal["top"]}" stop-opacity="0.42"/>'
        f'<stop offset="52%" stop-color="{pal["mid"]}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{pal["end"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_shaft_soft" x1="25%" y1="0%" x2="75%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["mid"]}" stop-opacity="0.62"/>'
        f'<stop offset="52%" stop-color="{pal["end"]}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{pal["end"]}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_shaft" x1="25%" y1="0%" x2="75%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["top"]}" stop-opacity="0.90"/>'
        f'<stop offset="48%" stop-color="{pal["mid"]}" stop-opacity="0.48"/>'
        f'<stop offset="100%" stop-color="{pal["end"]}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_shaft_core" x1="25%" y1="0%" x2="75%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["mote"]}" stop-opacity="0.95"/>'
        f'<stop offset="40%" stop-color="{pal["top"]}" stop-opacity="0.52"/>'
        f'<stop offset="86%" stop-color="{pal["mid"]}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_mote" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["mote"]}" stop-opacity="0.94"/>'
        f'<stop offset="46%" stop-color="{pal["mote_halo"]}" stop-opacity="0.52"/>'
        f'<stop offset="100%" stop-color="{pal["mote_halo"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_top_bloom)"/>'
        + "".join(shafts_soft)
        + "".join(shafts_mid)
        + "".join(shafts_core)
        + "".join(motes)
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 7. AKIRA / KANEDA CURVED LIGHT-TRAIL RIBBONS (Perspective-Tapering Sakuga)
# ---------------------------------------------------------------------------

LIGHT_TRAIL_PRESETS: Tuple[str, ...] = (
    "chariot_charge",
    "chariot_rush",
    "celestial_dash",
    "weapon_swing",
    "weapon_sweep",
    "garuda_dive",
)

_LIGHT_TRAIL_ALIASES: Dict[str, str] = {
    "chariot_charge": "chariot_charge",
    "chariot_rush": "chariot_rush",
    "chariot": "chariot_rush",
    "celestial_dash": "celestial_dash",
    "dash": "celestial_dash",
    "weapon_swing": "weapon_swing",
    "weapon_sweep": "weapon_sweep",
    "slash": "weapon_sweep",
    "garuda_dive": "garuda_dive",
    "garuda": "garuda_dive",
    "dive": "garuda_dive",
}

_LIGHT_TRAIL_PALETTES: Dict[str, Dict[str, str]] = {
    "chariot_charge": {
        "bloom": CRIMSON_SILK,
        "outer": VERMILION,
        "mid": SACRED_FLAME,
        "saffron": SAFFRON,
        "gold": RICH_GOLD,
        "core": BUTTER_CREAM,
        "echo": DIVINE_AMBER,
        "ink": INK_INDIGO,
    },
    "chariot_rush": {
        "bloom": KUMKUM,
        "outer": VERMILION,
        "mid": SACRED_FLAME,
        "saffron": MARIGOLD,
        "gold": BRIGHT_GOLD,
        "core": SOLAR_HALO,
        "echo": DIVINE_AMBER,
        "ink": INK_INDIGO,
    },
    "celestial_dash": {
        "bloom": EMBER_VERMILION,
        "outer": SACRED_FLAME,
        "mid": SAFFRON,
        "saffron": RICH_GOLD,
        "gold": BRIGHT_GOLD,
        "core": SOLAR_HALO,
        "echo": GOLD_GLINT,
        "ink": INK_DEEP,
    },
    "weapon_swing": {
        "bloom": KUMKUM,
        "outer": CRIMSON_SILK,
        "mid": VERMILION,
        "saffron": SACRED_FLAME,
        "gold": TEMPLE_GOLD,
        "core": AURA_CREAM,
        "echo": DIVINE_AMBER,
        "ink": INK_INDIGO,
    },
    "weapon_sweep": {
        "bloom": KUMKUM,
        "outer": VERMILION,
        "mid": EMBER_VERMILION,
        "saffron": SAFFRON,
        "gold": RICH_GOLD,
        "core": BUTTER_CREAM,
        "echo": GOLD_GLINT,
        "ink": INK_DEEP,
    },
    "garuda_dive": {
        "bloom": EMBER_VERMILION,
        "outer": VERMILION,
        "mid": SAFFRON,
        "saffron": MARIGOLD,
        "gold": DIVINE_AMBER,
        "core": SOLAR_HALO,
        "echo": GOLD_GLINT,
        "ink": INK_INDIGO,
    },
}


def _cubic_bezier_pt(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    om = 1.0 - u
    x = (om ** 3) * p0[0] + 3.0 * (om ** 2) * u * p1[0] + 3.0 * om * (u ** 2) * p2[0] + (u ** 3) * p3[0]
    y = (om ** 3) * p0[1] + 3.0 * (om ** 2) * u * p1[1] + 3.0 * om * (u ** 2) * p2[1] + (u ** 3) * p3[1]
    return (x, y)


def _cubic_bezier_tan(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    om = 1.0 - u
    dx = (
        3.0 * (om ** 2) * (p1[0] - p0[0])
        + 6.0 * om * u * (p2[0] - p1[0])
        + 3.0 * (u ** 2) * (p3[0] - p2[0])
    )
    dy = (
        3.0 * (om ** 2) * (p1[1] - p0[1])
        + 6.0 * om * u * (p2[1] - p1[1])
        + 3.0 * (u ** 2) * (p3[1] - p2[1])
    )
    return (dx, dy)


def _ribbon_polygon_path(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u_start: float,
    u_end: float,
    max_half_w: float,
    steps: int = 24,
    perspective: float = 1.0,
    wobble_amp: float = 0.0,
    seed: int = 1,
) -> str:
    """Build a closed SVG path for a perspective-tapering Akira/Kaneda light ribbon.

    `perspective` controls foreshortening (far tail razor-thin -> near-camera body wide -> crisp nose).
    `wobble_amp` adds subtle deterministic hand-inked crayon edge texture.
    """
    u0 = _clamp01(u_start)
    u1 = _clamp01(u_end)
    if u1 - u0 < 0.01:
        return ""
    persp = _clamp(perspective, 0.0, 1.5)
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        frac = i / float(steps)
        u = u0 + (u1 - u0) * frac
        px, py = _cubic_bezier_pt(p0, p1, p2, p3, u)
        tx, ty = _cubic_bezier_tan(p0, p1, p2, p3, u)
        ln = max(1e-4, math.hypot(tx, ty))
        nx, ny = -ty / ln, tx / ln
        # Perspective-foreshortened Akira taper: far razor tail -> dramatic foreground swell -> sleek spearhead tip
        depth_gain = (0.24 + 1.24 * (frac ** (1.20 + 0.55 * persp)))
        nose_pinch = math.sin(min(1.0, frac) * math.pi) ** 0.58 if frac < 0.999 else 0.0
        taper = depth_gain * nose_pinch
        hw = max(0.35, max_half_w * taper)
        if wobble_amp > 0.0 and 0 < i < steps:
            w_l = (_hash01(i, seed, 11) - 0.5) * 2.0 * wobble_amp * (0.4 + 0.6 * frac)
            w_r = (_hash01(i, seed, 19) - 0.5) * 2.0 * wobble_amp * (0.4 + 0.6 * frac)
        else:
            w_l = w_r = 0.0
        left_pts.append((px + nx * (hw + w_l), py + ny * (hw + w_l)))
        right_pts.append((px - nx * (hw + w_r), py - ny * (hw + w_r)))
    head_x, head_y = _cubic_bezier_pt(p0, p1, p2, p3, u1)
    tail_x, tail_y = _cubic_bezier_pt(p0, p1, p2, p3, u0)
    cmds = [f"M{_fmt(tail_x)},{_fmt(tail_y)}"]
    for lx, ly in left_pts[1:]:
        cmds.append(f"L{_fmt(lx)},{_fmt(ly)}")
    cmds.append(f"L{_fmt(head_x)},{_fmt(head_y)}")
    for rx, ry in reversed(right_pts[1:]):
        cmds.append(f"L{_fmt(rx)},{_fmt(ry)}")
    cmds.append("Z")
    return " ".join(cmds)


def _ribbon_edge_polyline(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u_start: float,
    u_end: float,
    offset_hw: float,
    side: float = 1.0,
    steps: int = 20,
    perspective: float = 1.0,
) -> str:
    """Build an open SVG path tracing one luminous rim edge of a sweeping Akira ribbon."""
    u0 = _clamp01(u_start)
    u1 = _clamp01(u_end)
    if u1 - u0 < 0.02:
        return ""
    persp = _clamp(perspective, 0.0, 1.5)
    cmds: List[str] = []
    for i in range(steps + 1):
        frac = i / float(steps)
        u = u0 + (u1 - u0) * frac
        px, py = _cubic_bezier_pt(p0, p1, p2, p3, u)
        tx, ty = _cubic_bezier_tan(p0, p1, p2, p3, u)
        ln = max(1e-4, math.hypot(tx, ty))
        nx, ny = -ty / ln, tx / ln
        depth_gain = (0.24 + 1.24 * (frac ** (1.20 + 0.55 * persp)))
        nose_pinch = math.sin(min(1.0, frac) * math.pi) ** 0.58 if frac < 0.999 else 0.0
        hw = offset_hw * depth_gain * nose_pinch * side
        cmds.append(f"{'M' if i == 0 else 'L'}{_fmt(px + nx * hw)},{_fmt(py + ny * hw)}")
    return " ".join(cmds)


def _spark_star4_path(cx: float, cy: float, r_out: float, r_in: float) -> str:
    pts: List[str] = []
    for k in range(8):
        ang = k * (math.pi * 0.25)
        r = r_out if (k % 2 == 0) else r_in
        pts.append(f"{_fmt(cx + math.cos(ang) * r)},{_fmt(cy + math.sin(ang) * r)}")
    return " ".join(pts)


def _curved_star4_d(cx: float, cy: float, r_out: float, r_in: float) -> str:
    """Build a crisp concave anime 4-point kirakira star path with quadratic inward curves."""
    tips = [
        (cx, cy - r_out),
        (cx + r_out, cy),
        (cx, cy + r_out),
        (cx - r_out, cy),
    ]
    c_in = r_in * 0.85
    ctrls = [
        (cx + c_in, cy - c_in),
        (cx + c_in, cy + c_in),
        (cx - c_in, cy + c_in),
        (cx - c_in, cy - c_in),
    ]
    cmds = [f"M{_fmt(tips[0][0])},{_fmt(tips[0][1])}"]
    for i in range(4):
        nxt = tips[(i + 1) % 4]
        ctrl = ctrls[i]
        cmds.append(f"Q{_fmt(ctrl[0])},{_fmt(ctrl[1])} {_fmt(nxt[0])},{_fmt(nxt[1])}")
    cmds.append("Z")
    return " ".join(cmds)


def _render_akira_ribbons_core(
    w: int,
    h: int,
    t: float,
    preset: str,
    strands: int,
    echo_streaks: int,
    perspective: float,
    intensity: float,
    seed: int,
    uid: str,
    default_prefix: str,
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.22,
) -> str:
    uid = _w4_uid(uid, default_prefix)
    u = _safe_uid(uid, default_prefix)
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tf = _finite_t(t)
    cyc = tf % 1.0
    q_tc = _on_twos_phase(tf, hz=12.0)
    q_step = int(round(q_tc * 12.0))
    raw_preset = str(preset or "chariot_rush").strip().lower()
    norm_preset = _LIGHT_TRAIL_ALIASES.get(raw_preset, "chariot_rush")
    pal = _LIGHT_TRAIL_PALETTES[norm_preset]
    n_strands = max(2, min(12, int(_finite(strands, 6.0))))
    n_echo = max(2, min(24, int(_finite(echo_streaks, 10.0))))
    persp = _clamp(perspective, 0.2, 1.5)
    inten = _clamp(intensity, 0.2, 1.5)
    seed = int(_finite(seed, 29.0))
    fx = _clamp(focal_x, 0.12, 0.88) * w
    fy = _clamp(focal_y, 0.12, 0.88) * h
    safe_r = _clamp(safe_radius_ratio, 0.0, 0.44) * min(w, h)
    base_scale = max(0.75, min(w, h) / 460.0)
    v_bias = 0.05 * w if norm_v == "side" else (0.025 * w if norm_v == "3/4" else 0.0)

    # Sweeping perspective cubic Bezier trajectories engineered to arc cleanly around the face/crown zone
    if norm_preset == "garuda_dive":
        # Soaring high-altitude J-dive swooping down from upper-left and pulling up across lower-right
        base_p0 = (0.04 * w, 0.10 * h)
        base_p1 = (0.14 * w, 0.72 * h)
        base_p2 = (0.52 * w, 0.94 * h)
        base_p3 = (0.94 * w, 0.36 * h)
        spread_x, spread_y = 0.048 * w, 0.078 * h
        persp_boost = 1.28
    elif norm_preset == "celestial_dash":
        # Ascending S-curve celestial leap sweeping below the hero into upper-right heavens
        base_p0 = (-0.04 * w, 0.90 * h)
        base_p1 = (0.34 * w, 0.88 * h)
        base_p2 = (0.72 * w, 0.56 * h)
        base_p3 = (0.94 * w, 0.16 * h)
        spread_x, spread_y = 0.036 * w, 0.076 * h
        persp_boost = 1.15
    elif norm_preset in ("weapon_swing", "weapon_sweep"):
        # Bold 210-degree crescent divine weapon sweep framing outer perimeter outside the crown
        base_p0 = (0.06 * w, 0.86 * h)
        base_p1 = (0.12 * w, 0.12 * h)
        base_p2 = (0.78 * w, 0.08 * h)
        base_p3 = (0.92 * w, 0.80 * h)
        spread_x, spread_y = 0.042 * w, 0.068 * h
        persp_boost = 1.22
    else:  # chariot_rush / chariot_charge
        # Thunderous low-sweeping Akira S-swoop charging beneath the deity face/crown toward right foreground
        base_p0 = (-0.04 * w, 0.88 * h)
        base_p1 = (0.24 * w + v_bias, 0.94 * h)
        base_p2 = (0.60 * w + v_bias, 0.78 * h)
        base_p3 = (0.93 * w, 0.56 * h)
        spread_x, spread_y = 0.032 * w, 0.105 * h
        persp_boost = 1.25

    eff_persp = _clamp(persp * persp_boost, 0.25, 1.5)
    head_u = 0.72 + 0.25 * _ease_out_cubic(0.28 + 0.72 * abs(math.sin(cyc * math.pi + 0.32)))
    tail_len = 0.78 + 0.14 * math.sin(cyc * math.tau)

    # Align gradient direction to the actual curve vector (p0 -> p3)
    gx1 = _clamp(base_p0[0] / float(w), 0.0, 1.0) * 100.0
    gy1 = _clamp(base_p0[1] / float(h), 0.0, 1.0) * 100.0
    gx2 = _clamp(base_p3[0] / float(w), 0.0, 1.0) * 100.0
    gy2 = _clamp(base_p3[1] / float(h), 0.0, 1.0) * 100.0

    bloom_layers: List[str] = []
    ribbon_layers: List[str] = []
    rim_layers: List[str] = []
    echo_layers: List[str] = []
    spark_layers: List[str] = []

    for s_idx in range(n_strands):
        norm_off = (s_idx / max(1.0, float(n_strands - 1))) - 0.5
        center_w = max(0.18, 1.0 - abs(norm_off) * 1.25)
        wave = math.sin(cyc * math.tau + s_idx * 1.35) * 0.020 * h

        # Fan strands tight at distant tail (p0) and flare wide in foreground (p2/p3) for 3D perspective!
        tail_fan = 0.35
        mid_fan = 0.95
        head_fan = 1.45 if norm_preset != "weapon_sweep" else 1.15
        p0 = (base_p0[0] + norm_off * spread_x * tail_fan, base_p0[1] + norm_off * spread_y * tail_fan + wave * 0.4)
        p1 = (base_p1[0] + norm_off * spread_x * mid_fan, base_p1[1] + norm_off * spread_y * mid_fan - wave * 0.5)
        p2 = (base_p2[0] - norm_off * spread_x * 0.35, base_p2[1] + norm_off * spread_y * (mid_fan * 1.12) + wave * 0.7)
        p3 = (base_p3[0] + norm_off * spread_x * 0.45, base_p3[1] + norm_off * spread_y * head_fan)

        u1 = _clamp(head_u - abs(norm_off) * 0.13, 0.28, 0.99)
        u0 = _clamp(u1 - tail_len * (0.76 + 0.26 * _hash01(s_idx, seed, 1)), 0.0, u1 - 0.14)

        # Bold perspective ribbon widths (widening significantly vs v42)
        bloom_hw = (16.5 + 18.0 * center_w) * base_scale * inten
        body_hw = bloom_hw * 0.58
        core_hw = bloom_hw * 0.24
        wobble_px = 1.25 * base_scale

        shimmer_s = 0.82 + 0.18 * _on_twos_shimmer(tf, s_idx, seed=seed, hz=12.0)
        # Check midpoint proximity to face/crown safe zone for smooth radial opacity falloff
        mid_pt = _cubic_bezier_pt(p0, p1, p2, p3, 0.5 * (u0 + u1))
        strand_safe = 0.32 + 0.68 * _radial_safe_falloff(mid_pt[0], mid_pt[1], fx, fy, safe_r, feather_mult=1.55, crown_lift=0.22)

        d_bloom = _ribbon_polygon_path(p0, p1, p2, p3, u0, u1, bloom_hw, steps=24, perspective=eff_persp, wobble_amp=0.0, seed=seed + s_idx)
        d_sepia_outer = _ribbon_polygon_path(p0, p1, p2, p3, u0 + 0.02, u1, body_hw * 1.13, steps=24, perspective=eff_persp, wobble_amp=wobble_px * 1.15, seed=seed + s_idx * 5 + q_step)
        d_body = _ribbon_polygon_path(p0, p1, p2, p3, u0 + 0.03, u1, body_hw, steps=24, perspective=eff_persp, wobble_amp=wobble_px, seed=seed + s_idx * 7 + q_step)
        d_core = _ribbon_polygon_path(p0, p1, p2, p3, u0 + 0.09, u1, core_hw, steps=20, perspective=eff_persp, wobble_amp=wobble_px * 0.4, seed=seed + s_idx * 13 + q_step)

        if d_bloom:
            bloom_layers.append(
                f'<path d="{d_bloom}" fill="url(#{u}_grad_bloom)" '
                f'opacity="{_fmt(_clamp(0.46 * inten * shimmer_s * strand_safe * (0.70 + 0.30 * center_w), 0.12, 0.84))}"/>'
            )
        # Variable-weight hand-drawn sepia-ink outer taper backing the main luminous ribbon
        if d_sepia_outer:
            ribbon_layers.append(
                f'<path d="{d_sepia_outer}" fill="{SEPIA_UMBER}" '
                f'opacity="{_fmt(_clamp(0.58 * inten * strand_safe, 0.18, 0.72))}"/>'
            )
        if d_body:
            ribbon_layers.append(
                f'<path d="{d_body}" fill="url(#{u}_grad_body)" stroke="{SEPIA_UMBER}" '
                f'stroke-width="{_fmt((1.25 + 0.45 * center_w) * base_scale)}" stroke-opacity="0.68" '
                f'stroke-linejoin="round" opacity="{_fmt(_clamp(0.92 * inten * strand_safe, 0.28, 0.98))}"/>'
            )
            # Signature Akira dual-edge luminous rim filaments along the primary ribbons
            if center_w >= 0.45:
                d_rim_top = _ribbon_edge_polyline(p0, p1, p2, p3, u0 + 0.08, u1, body_hw * 0.88, side=1.0, steps=20, perspective=eff_persp)
                d_rim_bot = _ribbon_edge_polyline(p0, p1, p2, p3, u0 + 0.12, u1, body_hw * 0.82, side=-1.0, steps=18, perspective=eff_persp)
                if d_rim_top:
                    rim_layers.append(
                        f'<path d="{d_rim_top}" fill="none" stroke="{pal["core"]}" '
                        f'stroke-width="{_fmt(1.85 * base_scale)}" stroke-linecap="round" '
                        f'opacity="{_fmt(_clamp(0.84 * inten * shimmer_s * strand_safe, 0.22, 0.94))}"/>'
                    )
                if d_rim_bot:
                    rim_layers.append(
                        f'<path d="{d_rim_bot}" fill="none" stroke="{pal["echo"]}" '
                        f'stroke-width="{_fmt(1.35 * base_scale)}" stroke-linecap="round" '
                        f'opacity="{_fmt(_clamp(0.68 * inten * shimmer_s * strand_safe, 0.18, 0.86))}"/>'
                    )
        if d_core:
            ribbon_layers.append(
                f'<path d="{d_core}" fill="url(#{u}_grad_core)" '
                f'opacity="{_fmt(_clamp(0.96 * inten * shimmer_s * strand_safe, 0.32, 0.99))}"/>'
            )

        # Leading-edge luminous head-cap flare with curved anime kirakira star (12 Hz on-twos)
        if abs(norm_off) <= 0.34:
            hx, hy = _cubic_bezier_pt(p0, p1, p2, p3, u1)
            h_safe = _radial_safe_falloff(hx, hy, fx, fy, safe_r, feather_mult=1.50, crown_lift=0.22)
            hr = (11.5 + 8.0 * center_w) * base_scale * inten * (0.88 + 0.16 * shimmer_s)
            spark_layers.append(
                f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(hr * 2.25)}" '
                f'fill="url(#{u}_head_flare)" opacity="{_fmt(_clamp(0.74 * inten * (0.28 + 0.72 * h_safe), 0.18, 0.92))}"/>'
                f'<path d="{_curved_star4_d(hx, hy, hr * 1.50, hr * 0.34)}" '
                f'fill="{pal["core"]}" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.95 * base_scale)}" '
                f'stroke-opacity="0.55" opacity="{_fmt(_clamp(0.95 * inten * (0.28 + 0.72 * h_safe), 0.25, 0.98))}"/>'
            )

    # Detached racing wake-slices & spark motes along the perspective corridor
    for e_idx in range(n_echo):
        lane = (_hash01(e_idx, seed, 3) - 0.5) * 1.65
        p0 = (base_p0[0] + lane * spread_x * 0.55, base_p0[1] + lane * spread_y * 0.65)
        p1 = (base_p1[0] + lane * spread_x * 1.15, base_p1[1] + lane * spread_y * 1.25)
        p2 = (base_p2[0] - lane * spread_x * 0.40, base_p2[1] + lane * spread_y * 1.35)
        p3 = (base_p3[0] + lane * spread_x * 0.60, base_p3[1] + lane * spread_y * 1.55)

        seg_len = 0.09 + 0.16 * _hash01(e_idx, seed, 4)
        e_u1 = (_hash01(e_idx, seed, 5) * 0.80 + cyc * (0.70 + 0.35 * (e_idx % 3))) % 0.94
        e_u1 = max(0.14, min(0.97, e_u1))
        e_u0 = max(0.0, e_u1 - seg_len)
        emx, emy = _cubic_bezier_pt(p0, p1, p2, p3, 0.5 * (e_u0 + e_u1))
        e_safe = _radial_safe_falloff(emx, emy, fx, fy, safe_r, feather_mult=1.52, crown_lift=0.22)
        if e_safe < 0.08:
            continue
        e_hw = (2.2 + 3.4 * _hash01(e_idx, seed, 6)) * base_scale
        d_echo = _ribbon_polygon_path(p0, p1, p2, p3, e_u0, e_u1, e_hw, steps=12, perspective=eff_persp * 0.8, wobble_amp=0.55 * base_scale, seed=seed + e_idx * 5 + q_step)
        if d_echo:
            col = pal["core"] if (e_idx % 3 == 0) else (pal["echo"] if (e_idx % 3 == 1) else pal["outer"])
            shimmer = 0.55 + 0.45 * _on_twos_shimmer(tf, e_idx, seed=seed + 19, hz=12.0)
            echo_layers.append(
                f'<path d="{d_echo}" fill="{col}" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.75 * base_scale)}" '
                f'stroke-opacity="0.44" opacity="{_fmt(_clamp(0.82 * shimmer * inten * e_safe, 0.14, 0.94))}"/>'
            )

        if e_idx % 2 == 0:
            sx, sy = _cubic_bezier_pt(p0, p1, p2, p3, e_u1)
            sp_safe = _radial_safe_falloff(sx, sy, fx, fy, safe_r, feather_mult=1.52, crown_lift=0.22)
            if sp_safe > 0.20:
                sr = (3.4 + 3.2 * _hash01(e_idx, seed, 7)) * base_scale
                spark_layers.append(
                    f'<path d="{_curved_star4_d(sx, sy, sr * 1.65, sr * 0.38)}" '
                    f'fill="{pal["core"]}" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.75 * base_scale)}" '
                    f'stroke-opacity="0.48" opacity="{_fmt(_clamp(0.88 * inten * sp_safe, 0.18, 0.96))}"/>'
                )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<linearGradient id="{u}_grad_bloom" x1="{_fmt(gx1)}%" y1="{_fmt(gy1)}%" x2="{_fmt(gx2)}%" y2="{_fmt(gy2)}%">'
        f'<stop offset="0%" stop-color="{pal["bloom"]}" stop-opacity="0"/>'
        f'<stop offset="30%" stop-color="{pal["outer"]}" stop-opacity="0.68"/>'
        f'<stop offset="72%" stop-color="{pal["mid"]}" stop-opacity="0.86"/>'
        f'<stop offset="100%" stop-color="{pal["gold"]}" stop-opacity="0.94"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grad_body" x1="{_fmt(gx1)}%" y1="{_fmt(gy1)}%" x2="{_fmt(gx2)}%" y2="{_fmt(gy2)}%">'
        f'<stop offset="0%" stop-color="{pal["outer"]}" stop-opacity="0.16"/>'
        f'<stop offset="28%" stop-color="{pal["mid"]}" stop-opacity="0.88"/>'
        f'<stop offset="64%" stop-color="{pal["saffron"]}" stop-opacity="0.96"/>'
        f'<stop offset="88%" stop-color="{pal["gold"]}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="1.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grad_core" x1="{_fmt(gx1)}%" y1="{_fmt(gy1)}%" x2="{_fmt(gx2)}%" y2="{_fmt(gy2)}%">'
        f'<stop offset="0%" stop-color="{pal["echo"]}" stop-opacity="0"/>'
        f'<stop offset="36%" stop-color="{pal["echo"]}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="0.99"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_head_flare" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.96"/>'
        f'<stop offset="38%" stop-color="{pal["gold"]}" stop-opacity="0.64"/>'
        f'<stop offset="75%" stop-color="{pal["mid"]}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(bloom_layers)
        + "".join(echo_layers)
        + "".join(ribbon_layers)
        + "".join(rim_layers)
        + "".join(spark_layers)
        + f'</g>'
    )


def akira_light_trail_ribbons(
    w: int,
    h: int,
    t: float = 0.5,
    preset: str = "chariot_rush",
    strands: int = 6,
    echo_streaks: int = 10,
    perspective: float = 1.0,
    intensity: float = 1.0,
    seed: int = 29,
    uid: str = "akira",
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.22,
) -> str:
    """Swooping, perspective-tapering luminous warm-gold/saffron/vermilion Akira light-trail ribbons
    with crown-safe arc clearance, variable-weight hand-drawn sepia-ink tapering, and 12 Hz on-twos shimmer.

    Presets:
      - `chariot_rush` / `chariot_charge`: Thunderous low-sweeping S-swoop war chariot wake.
      - `weapon_sweep` / `weapon_swing`: Bold 210-degree crescent divine weapon arc.
      - `garuda_dive`: High-altitude swooping J-dive with aerodynamic wingtip light ribbons.
      - `celestial_dash`: Ascending diagonal celestial leap ribbons.
    """
    return _render_akira_ribbons_core(
        w=w,
        h=h,
        t=t,
        preset=preset,
        strands=strands,
        echo_streaks=echo_streaks,
        perspective=perspective,
        intensity=intensity,
        seed=seed,
        uid=uid,
        default_prefix="akira",
        view=view,
        focal_x=focal_x,
        focal_y=focal_y,
        safe_radius_ratio=safe_radius_ratio,
    )


def kaneda_light_trail_ribbons(
    w: int,
    h: int,
    t: float = 0.5,
    preset: str = "chariot_charge",
    strands: int = 5,
    echo_streaks: int = 8,
    intensity: float = 1.0,
    seed: int = 29,
    uid: str = "klt",
    view: str = "front",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.22,
) -> str:
    """Sweeping tapered warm-gold/vermilion/ivory Kaneda/Akira multi-strand light-trail ribbons
    with crown-safe arc clearance, hand-drawn sepia-ink tapering, and 12 Hz on-twos organic shimmer.

    100% backward-compatible entry point powered by the upgraded perspective-tapering Akira ribbon engine.
    """
    return _render_akira_ribbons_core(
        w=w,
        h=h,
        t=t,
        preset=preset,
        strands=strands,
        echo_streaks=echo_streaks,
        perspective=1.0,
        intensity=intensity,
        seed=seed,
        uid=uid,
        default_prefix="klt",
        view=view,
        focal_x=focal_x,
        focal_y=focal_y,
        safe_radius_ratio=safe_radius_ratio,
    )


# ---------------------------------------------------------------------------
# 8. DYNAMIC PERSPECTIVE SPEEDLINE TUNNELS (Focus Lines & Rush Speedlines)
# ---------------------------------------------------------------------------

SPEEDLINE_MODES: Tuple[str, ...] = ("radial", "diagonal", "horizontal", "tunnel")

SPEEDLINE_TONES: Tuple[str, ...] = (
    "ink_amber",
    "vermilion_ink",
    "golden_darshan",
    "twilight_indigo",
)

_SPEEDLINE_PALETTES: Dict[str, Dict[str, str]] = {
    "ink_amber": {
        "ink": INK_INDIGO,
        "ink_alt": SEPIA_UMBER,
        "accent": TEMPLE_GOLD,
        "accent_warm": SAFFRON,
        "glint": BUTTER_CREAM,
        "vig_mid": DEEP_GOLD,
        "vig_outer": INK_DEEP,
    },
    "vermilion_ink": {
        "ink": INK_DEEP,
        "ink_alt": KUMKUM,
        "accent": VERMILION,
        "accent_warm": SACRED_FLAME,
        "glint": GOLD_GLINT,
        "vig_mid": CRIMSON_SILK,
        "vig_outer": COSMIC_VOID,
    },
    "golden_darshan": {
        "ink": BURNISHED_GOLD,
        "ink_alt": DEEP_GOLD,
        "accent": DIVINE_AMBER,
        "accent_warm": SAFFRON,
        "glint": SOLAR_HALO,
        "vig_mid": SAFFRON,
        "vig_outer": SEPIA_UMBER,
    },
    "twilight_indigo": {
        "ink": INK_PLUM,
        "ink_alt": SUTALA_INDIGO,
        "accent": CELESTIAL_LILAC,
        "accent_warm": SUTALA_EMBER,
        "glint": PARCHMENT,
        "vig_mid": SUTALA_PLUM,
        "vig_outer": COSMIC_VOID,
    },
}


def _wobbly_taper_wedge_path(
    x_tip: float,
    y_tip: float,
    x_end: float,
    y_end: float,
    base_half_w: float,
    wobble_px: float,
    seed: int,
    idx: int,
    segs: int = 7,
    taper_pow: float = 1.45,
) -> str:
    """Build a calligraphic hand-inked tapered dry-brush speedline path with organic crayon wobble."""
    dx = x_end - x_tip
    dy = y_end - y_tip
    ln = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    phase_b = _hash01(idx, seed, 21) * 2.4
    for s in range(1, segs + 1):
        frac = s / float(segs)
        px = x_tip + dx * frac
        py = y_tip + dy * frac
        # Calligraphic G-pen / dry-brush pressure swell: razor needle tip -> expressive organic belly -> bold flare
        swell = (frac ** taper_pow) * (0.86 + 0.28 * math.sin(frac * math.pi * 1.15 + phase_b))
        hw = max(0.32, base_half_w * swell)
        # Subtle perpendicular crayon wobble + dry-brush edge bite
        w_center = (_hash01(idx * 13 + s, seed, 31) - 0.5) * 2.0 * wobble_px * (0.30 + 0.70 * frac)
        w_edge = (_hash01(idx * 17 + s, seed, 37) - 0.5) * 1.35 * wobble_px * frac
        left_pts.append((px + nx * (hw + w_center + w_edge), py + ny * (hw + w_center + w_edge)))
        right_pts.append((px - nx * (hw - w_center + w_edge * 0.75), py - ny * (hw - w_center + w_edge * 0.75)))
    cmds = [f"M{_fmt(x_tip)},{_fmt(y_tip)}"]
    for lx, ly in left_pts:
        cmds.append(f"L{_fmt(lx)},{_fmt(ly)}")
    for rx, ry in reversed(right_pts):
        cmds.append(f"L{_fmt(rx)},{_fmt(ry)}")
    cmds.append("Z")
    return " ".join(cmds)


def _wobbly_spindle_streak_path(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    max_half_w: float,
    peak_frac: float,
    wobble_px: float,
    seed: int,
    idx: int,
    segs: int = 8,
) -> str:
    """Build a calligraphic double-tapered dry-brush rush speedline spindle with crayon wobble."""
    dx = x2 - x1
    dy = y2 - y1
    ln = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    pk = _clamp(peak_frac, 0.18, 0.82)
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for s in range(1, segs):
        frac = s / float(segs)
        px = x1 + dx * frac
        py = y1 + dy * frac
        # Asymmetric calligraphic brush taper (fast entry swell, long trailing needle)
        if frac <= pk:
            env = math.sin((frac / pk) * (math.pi * 0.5))
        else:
            env = math.cos(((frac - pk) / max(1e-4, 1.0 - pk)) * (math.pi * 0.5))
        hw = max(0.32, max_half_w * (env ** 1.12))
        w_off = (_hash01(idx * 11 + s, seed, 41) - 0.5) * 2.0 * wobble_px * (0.35 + 0.65 * env)
        w_var = (_hash01(idx * 19 + s, seed, 43) - 0.5) * 1.25 * wobble_px * env
        left_pts.append((px + nx * (hw + w_off + w_var), py + ny * (hw + w_off + w_var)))
        right_pts.append((px - nx * (hw - w_off + w_var * 0.72), py - ny * (hw - w_off + w_var * 0.72)))
    cmds = [f"M{_fmt(x1)},{_fmt(y1)}"]
    for lx, ly in left_pts:
        cmds.append(f"L{_fmt(lx)},{_fmt(ly)}")
    cmds.append(f"L{_fmt(x2)},{_fmt(y2)}")
    for rx, ry in reversed(right_pts):
        cmds.append(f"L{_fmt(rx)},{_fmt(ry)}")
    cmds.append("Z")
    return " ".join(cmds)


def focus_lines(
    w: int,
    h: int,
    t: float = 0.0,
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.26,
    density: int = 56,
    tone: str = "ink_amber",
    action_vignette: bool = True,
    wobble: float = 1.0,
    tunnel_depth: float = 1.0,
    intensity: float = 1.0,
    seed: int = 23,
    uid: str = "foc",
    view: str = "front",
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe calligraphic tapered dry-brush perspective speedline tunnel (*shuchu-sen*)
    with enforced center clearance (>= 0.38-0.40 when `face_safe=True`), 12 Hz on-twos crayon boil,
    and variable-weight warm-sepia ink tapers (`front`, `3/4`, `side`).
    """
    uid = _w4_uid(uid, "foc")
    u = _safe_uid(uid, "foc")
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tf = _finite_t(t)
    q_tc, q_step = _crayon_boil_step(tf, hz=12.0)
    pal = _SPEEDLINE_PALETTES.get(tone, _SPEEDLINE_PALETTES["ink_amber"])
    n_lines = max(16, min(140, int(_finite(density, 56.0))))
    inten = _clamp(intensity, 0.2, 1.5)
    wob = _clamp(wobble, 0.0, 2.0)
    t_depth = _clamp(tunnel_depth, 0.0, 1.5)
    seed = int(_finite(seed, 23.0))
    fx = _clamp(focal_x, 0.12, 0.88) * w
    fy = _clamp(focal_y, 0.12, 0.88) * h
    eff_safe_ratio = _resolve_face_safe_ratio(
        safe_radius_ratio, face_safe=face_safe, view=norm_v, lo=0.12, hi=0.50, floor_front=0.38, floor_angled=0.40
    )
    safe_r = eff_safe_ratio * min(w, h)
    # Guaranteed face+crown clearance floor: no stroke tip, dry-brush bristle, or arc enters inside safe_r
    safe_r_floor = safe_r * (1.08 if face_safe else 1.06)
    base_scale = max(0.58, min(w, h) / 560.0)
    wobble_px = 1.95 * base_scale * wob

    parts: List[str] = []
    fx_pct = _clamp(focal_x, 0.12, 0.88) * 100.0
    fy_pct = _clamp(focal_y, 0.12, 0.88) * 100.0

    if action_vignette:
        vig_op = _clamp(0.58 * inten, 0.15, 0.82)
        parts.append(
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_vig)" opacity="{_fmt(vig_op)}"/>'
        )

    max_r = math.hypot(max(fx, w - fx), max(fy, h - fy)) * 1.18

    # Subtle perspective tunnel depth rings (strictly outside crown-safe perimeter, 12 Hz on-twos)
    if t_depth > 0.05:
        for r_idx in range(3):
            ring_phase = (q_tc * 1.5 + r_idx / 3.0) % 1.0
            ring_r = max(safe_r_floor * 1.24, safe_r * (1.28 + 0.96 * (ring_phase ** 1.35)))
            ring_op = math.sin(ring_phase * math.pi) * 0.24 * t_depth * inten
            if ring_op > 0.03:
                for arc_i in range(4):
                    a0 = arc_i * (math.pi * 0.5) + r_idx * 0.42 + q_tc * 0.35
                    a1 = a0 + 0.50 + 0.24 * _hash01(arc_i + r_idx * 5, seed, 51)
                    ax1, ay1 = fx + math.cos(a0) * ring_r, fy + math.sin(a0) * ring_r
                    ax2, ay2 = fx + math.cos(a1) * ring_r, fy + math.sin(a1) * ring_r
                    parts.append(
                        f'<path d="M{_fmt(ax1)},{_fmt(ay1)} A{_fmt(ring_r)},{_fmt(ring_r)} 0 0 1 {_fmt(ax2)},{_fmt(ay2)}" '
                        f'fill="none" stroke="{pal["accent"]}" stroke-width="{_fmt((1.2 + 1.4 * ring_phase) * base_scale)}" '
                        f'stroke-linecap="round" opacity="{_fmt(_clamp(ring_op, 0.03, 0.40))}"/>'
                    )

    for k in range(n_lines):
        # Organic manga/anime rhythm clustering (bundles of heavy calligraphic sepia + dry-brush fine needles)
        cluster_wave = math.sin((k / float(n_lines)) * math.tau * 6.0 + seed * 0.4)
        base_ang = (k / float(n_lines)) * math.tau
        jitter_ang = (_hash01(k, seed, 1) - 0.5) * (math.tau / float(n_lines)) * 0.72
        ang = base_ang + jitter_ang + cluster_wave * 0.022 + math.sin(q_tc * math.tau + k * 0.7) * 0.008

        # View-adaptive calligraphic weight bias (side/3/4 emphasize directional rush edge)
        dir_weight = 1.0
        if norm_v == "side":
            dir_weight = 0.80 + 0.42 * abs(math.cos(ang))
        elif norm_v == "3/4":
            dir_weight = 0.88 + 0.26 * (0.5 + 0.5 * math.cos(ang - 0.35))

        shimmer = _on_twos_shimmer(tf, k, seed=seed, hz=12.0)
        # Crown-aware radial clearance along this exact angle (extra lift over upper mukuta crown!)
        crown_floor = _crown_safe_ray_radius(ang, safe_r, crown_lift=0.24)

        # 3 calligraphic tiers: heavy sepia-inked anchor wedges, warm accent needles, luminous inner glints
        is_heavy = (k % 4 == 0)
        is_accent = (k % 4 == 1)
        is_glint = (k % 7 == 3)

        if is_heavy:
            reach_extra = safe_r * (0.08 + 0.34 * _hash01(k, seed, 3) + 0.12 * shimmer)
            base_hw = (11.0 + 12.0 * _hash01(k, seed, 4)) * base_scale * inten * dir_weight
            fill_ref = f"url(#{u}_rad_ink)" if (k % 8 == 0) else f"url(#{u}_rad_sepia)"
            op = (0.86 + 0.12 * shimmer) * inten
            taper_p = 1.62
        elif is_glint:
            reach_extra = safe_r * (0.06 + 0.28 * _hash01(k, seed, 3) + 0.12 * shimmer)
            base_hw = (2.2 + 2.8 * _hash01(k, seed, 4)) * base_scale * inten * dir_weight
            fill_ref = f"url(#{u}_rad_glint)"
            op = (0.64 + 0.30 * shimmer) * inten
            taper_p = 1.32
        elif is_accent:
            reach_extra = safe_r * (0.08 + 0.40 * _hash01(k, seed, 3) + 0.14 * shimmer)
            base_hw = (3.8 + 5.0 * _hash01(k, seed, 4)) * base_scale * inten * dir_weight
            fill_ref = f"url(#{u}_rad_accent)" if (k % 8 == 1) else f"url(#{u}_rad_warm)"
            op = (0.68 + 0.26 * shimmer) * inten
            taper_p = 1.44
        else:
            reach_extra = safe_r * (0.09 + 0.46 * _hash01(k, seed, 3) + 0.16 * shimmer)
            base_hw = (3.2 + 5.6 * _hash01(k, seed, 4)) * base_scale * inten * dir_weight
            fill_ref = f"url(#{u}_rad_sepia)" if (k % 2 == 0) else f"url(#{u}_rad_ink)"
            op = (0.66 + 0.26 * shimmer) * inten
            taper_p = 1.54

        r_in = max(crown_floor, safe_r_floor + reach_extra)
        r_out = max_r
        x_tip = fx + math.cos(ang) * r_in
        y_tip = fy + math.sin(ang) * r_in
        x_end = fx + math.cos(ang) * r_out
        y_end = fy + math.sin(ang) * r_out

        d_wedge = _wobbly_taper_wedge_path(
            x_tip, y_tip, x_end, y_end, base_hw, wobble_px * 1.12, seed + q_step, k, segs=8, taper_pow=taper_p
        )
        sepia_edge = (
            f' stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.85 * base_scale)}" stroke-opacity="0.46"'
            if (is_heavy or is_accent)
            else ""
        )
        parts.append(f'<path d="{d_wedge}" fill="{fill_ref}"{sepia_edge} opacity="{_fmt(_clamp(op, 0.18, 0.96))}"/>')

        # Split-bristle dry-brush sepia companion slivers flanking heavy calligraphic strokes
        if is_heavy:
            for b_sgn in (-1.0, 1.0):
                b_ang = ang + b_sgn * (0.018 + 0.014 * _hash01(k, seed, 61 if b_sgn < 0 else 67))
                b_floor = _crown_safe_ray_radius(b_ang, safe_r, crown_lift=0.24)
                b_rin = max(b_floor, r_in + safe_r * (0.10 + 0.18 * _hash01(k, seed, 71)))
                bx1, by1 = fx + math.cos(b_ang) * b_rin, fy + math.sin(b_ang) * b_rin
                bx2, by2 = fx + math.cos(b_ang) * r_out, fy + math.sin(b_ang) * r_out
                d_bristle = _wobbly_taper_wedge_path(
                    bx1, by1, bx2, by2, base_hw * 0.22, wobble_px * 0.72, seed + 17 + q_step, k, segs=6, taper_pow=1.42
                )
                parts.append(
                    f'<path d="{d_bristle}" fill="url(#{u}_rad_sepia)" opacity="{_fmt(_clamp(op * 0.72, 0.14, 0.85))}"/>'
                )

        # Detached kinetic outer-tunnel velocity streak for extra sakuga snap (strictly outside crown safe zone)
        if k % 3 == 0:
            er_in = max(crown_floor * 1.14, r_in + (r_out - r_in) * (0.16 + 0.22 * shimmer))
            er_out = min(r_out, er_in + (r_out - r_in) * 0.36)
            ang2 = ang + 0.016
            ex1, ey1 = fx + math.cos(ang2) * er_in, fy + math.sin(ang2) * er_in
            ex2, ey2 = fx + math.cos(ang2) * er_out, fy + math.sin(ang2) * er_out
            d_sub = _wobbly_spindle_streak_path(
                ex1, ey1, ex2, ey2, 2.2 * base_scale * inten, 0.68, wobble_px * 0.55, seed + 9 + q_step, k, segs=6
            )
            parts.append(
                f'<path d="{d_sub}" fill="url(#{u}_rad_accent)" opacity="{_fmt(_clamp(0.68 * shimmer * inten, 0.16, 0.90))}"/>'
            )

    # Smooth radial safe-zone falloff userSpaceOnUse gradients (zero abrupt circular cliff!)
    s0 = _clamp((safe_r * 1.00) / max(1.0, max_r) * 100.0, 5.0, 68.0)
    s1 = _clamp((safe_r * 1.32) / max(1.0, max_r) * 100.0, s0 + 4.0, 82.0)
    s2 = _clamp((safe_r * 1.68) / max(1.0, max_r) * 100.0, s1 + 5.0, 94.0)
    scx, scy = fx, fy - safe_r * 0.08

    def _rad_fade_grad(gid: str, col: str) -> str:
        return (
            f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'cx="{_fmt(scx)}" cy="{_fmt(scy)}" r="{_fmt(max_r)}">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset="{_fmt(s0)}%" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset="{_fmt(s1)}%" stop-color="{col}" stop-opacity="0.54"/>'
            f'<stop offset="{_fmt(s2)}%" stop-color="{col}" stop-opacity="0.96"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="1.0"/>'
            f'</radialGradient>'
        )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<radialGradient id="{u}_vig" cx="{_fmt(fx_pct)}%" cy="{_fmt(fy_pct)}%" r="72%">'
        f'<stop offset="0%" stop-color="{pal["vig_mid"]}" stop-opacity="0"/>'
        f'<stop offset="44%" stop-color="{pal["vig_mid"]}" stop-opacity="0.06"/>'
        f'<stop offset="74%" stop-color="{pal["vig_mid"]}" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="{pal["vig_outer"]}" stop-opacity="0.78"/>'
        f'</radialGradient>'
        + _rad_fade_grad(f"{u}_rad_ink", pal["ink"])
        + _rad_fade_grad(f"{u}_rad_sepia", SEPIA_UMBER)
        + _rad_fade_grad(f"{u}_rad_accent", pal["accent"])
        + _rad_fade_grad(f"{u}_rad_warm", pal["accent_warm"])
        + _rad_fade_grad(f"{u}_rad_glint", pal["glint"])
        + f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(parts)
        + f'</g>'
    )


def rush_speedlines(
    w: int,
    h: int,
    t: float = 0.0,
    angle_deg: float = -14.0,
    focal_x: float = 0.50,
    focal_y: float = 0.50,
    safe_radius_ratio: float = 0.24,
    density: int = 52,
    tone: str = "vermilion_ink",
    perspective: float = 0.45,
    action_vignette: bool = True,
    wobble: float = 1.0,
    intensity: float = 1.0,
    seed: int = 31,
    uid: str = "rsh",
    view: str = "front",
    face_safe: bool = True,
) -> str:
    """v66 Face-Safe calligraphic tapered dry-brush perspective rush speedlines with enforced
    center clearance (>= 0.38-0.40 when `face_safe=True`), 12 Hz on-twos crayon boil cadence,
    and variable-weight warm-sepia ink tapers (`front`, `3/4`, `side`).
    """
    uid = _w4_uid(uid, "rsh")
    u = _safe_uid(uid, "rsh")
    norm_v = _norm_view(view)
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tf = _finite_t(t)
    cyc = tf % 1.0
    q_tc, q_step = _crayon_boil_step(tf, hz=12.0)
    pal = _SPEEDLINE_PALETTES.get(tone, _SPEEDLINE_PALETTES["vermilion_ink"])
    n_lines = max(14, min(140, int(_finite(density, 52.0))))
    inten = _clamp(intensity, 0.2, 1.5)
    wob = _clamp(wobble, 0.0, 2.0)
    persp = _clamp(perspective, 0.0, 1.0)
    seed = int(_finite(seed, 31.0))
    eff_safe_ratio = _resolve_face_safe_ratio(
        safe_radius_ratio, face_safe=face_safe, view=norm_v, lo=0.10, hi=0.50, floor_front=0.38, floor_angled=0.40
    )
    safe_r = eff_safe_ratio * min(w, h)
    # Guaranteed face+crown clearance corridor strictly outside safe_r (balanced for 16:9 & 9:16)
    corridor_half = safe_r * (0.98 if face_safe else 1.12)
    base_scale = max(0.58, min(w, h) / 560.0)
    wobble_px = 1.85 * base_scale * wob

    parts: List[str] = []
    fx_pct = _clamp(focal_x, 0.12, 0.88) * 100.0
    fy_pct = _clamp(focal_y, 0.12, 0.88) * 100.0

    if action_vignette:
        vig_op = _clamp(0.48 * inten, 0.12, 0.74)
        parts.append(
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_vig)" opacity="{_fmt(vig_op)}"/>'
        )

    view_angle_boost = -4.0 if norm_v == "side" else (-2.0 if norm_v == "3/4" else 0.0)
    base_rad = math.radians(_finite(angle_deg, -14.0) + view_angle_boost)
    diag = math.hypot(w, h) * 1.30
    cx, cy = _clamp(focal_x, 0.15, 0.85) * w, _clamp(focal_y, 0.15, 0.85) * h
    max_r = math.hypot(max(cx, w - cx), max(cy, h - cy)) * 1.12

    for k in range(n_lines):
        band_side = -1.0 if (k % 2 == 0) else 1.0
        edge_frac = _hash01(k, seed, 1)
        # Extra upward clearance on upper band (band_side < 0) to protect tall mukuta crowns
        # while keeping upper framing streaks visible on 16:9 widescreen compositions
        crown_pad = safe_r * ((0.06 if face_safe else 0.20) if band_side < 0 else 0.03)
        outer_span = max(min(w, h) * 0.14, (min(w, h) * 0.56) - corridor_half)
        band_pos = corridor_half + crown_pad + (edge_frac ** 0.88) * outer_span
        perp_off = band_side * band_pos

        # Perspective fan tilt: outer bands tilt slightly toward vanishing point
        fan_tilt = band_side * edge_frac * persp * 0.22
        rad = base_rad + fan_tilt
        vx, vy = math.cos(rad), math.sin(rad)
        nx, ny = -vy, vx

        # Smooth radial falloff weight: lines near the corridor rim stay finer & softer
        corridor_fall = _ease_in_out(_clamp01(edge_frac * 1.45))

        speed_mult = 1.0 + 0.58 * (k % 3) + 0.48 * edge_frac
        travel = ((_hash01(k, seed, 2) + cyc * speed_mult) % 1.0) - 0.5
        along_off = travel * diag * 0.88
        seg_len = diag * (0.24 + 0.36 * _hash01(k, seed, 3)) * (0.86 + 0.36 * edge_frac)

        is_heavy = (k % 5 == 0) and (edge_frac > 0.28)
        if is_heavy:
            half_th = (5.4 + 5.6 * _hash01(k, seed, 4)) * base_scale * inten * (0.65 + 0.35 * corridor_fall)
        else:
            half_th = (1.9 + 3.5 * _hash01(k, seed, 4)) * base_scale * inten * (0.55 + 0.45 * corridor_fall)

        mx = cx + nx * perp_off + vx * along_off
        my = cy + ny * perp_off + vy * along_off
        x1, y1 = mx - vx * seg_len * 0.5, my - vy * seg_len * 0.5
        x2, y2 = mx + vx * seg_len * 0.5, my + vy * seg_len * 0.5

        shimmer = 0.62 + 0.38 * _on_twos_shimmer(tf, k, seed=seed, hz=12.0)
        if k % 5 == 0:
            fill_ref = f"url(#{u}_rad_glint)"
            op = 0.80 * shimmer * inten * (0.48 + 0.52 * corridor_fall)
        elif k % 3 == 0:
            fill_ref = f"url(#{u}_rad_accent)" if (k % 6 == 3) else f"url(#{u}_rad_warm)"
            op = 0.82 * shimmer * inten * (0.50 + 0.50 * corridor_fall)
        else:
            fill_ref = f"url(#{u}_rad_sepia)" if (k % 2 == 0) else f"url(#{u}_rad_ink)"
            op = (0.84 if is_heavy else 0.68) * shimmer * inten * (0.52 + 0.48 * corridor_fall)

        d_spindle = _wobbly_spindle_streak_path(
            x1, y1, x2, y2, half_th, 0.32 + 0.28 * _hash01(k, seed, 6), wobble_px * 1.15, seed + q_step, k, segs=8
        )
        sepia_rim = (
            f' stroke="{SEPIA_UMBER}" stroke-width="{_fmt(0.80 * base_scale)}" stroke-opacity="0.45"'
            if (is_heavy or k % 3 == 0)
            else ""
        )
        parts.append(f'<path d="{d_spindle}" fill="{fill_ref}"{sepia_rim} opacity="{_fmt(_clamp(op, 0.16, 0.96))}"/>')

        # Calligraphic split-bristle dry-brush sepia companion streak on heavy edge speedlines
        if is_heavy:
            b_off = band_side * (half_th * 1.55 + 3.0 * base_scale)
            bx1, by1 = x1 + nx * b_off + vx * seg_len * 0.08, y1 + ny * b_off + vy * seg_len * 0.08
            bx2, by2 = x2 + nx * b_off - vx * seg_len * 0.12, y2 + ny * b_off - vy * seg_len * 0.12
            d_bristle = _wobbly_spindle_streak_path(
                bx1, by1, bx2, by2, half_th * 0.26, 0.40, wobble_px * 0.62, seed + 13 + q_step, k, segs=6
            )
            b_fill = f"url(#{u}_rad_sepia)" if (k % 2 == 0) else f"url(#{u}_rad_warm)"
            parts.append(
                f'<path d="{d_bristle}" fill="{b_fill}" '
                f'opacity="{_fmt(_clamp(op * 0.72, 0.14, 0.88))}"/>'
            )

    s0 = _clamp((safe_r * 1.02) / max(1.0, max_r) * 100.0, 5.0, 68.0)
    s1 = _clamp((safe_r * 1.36) / max(1.0, max_r) * 100.0, s0 + 4.0, 82.0)
    s2 = _clamp((safe_r * 1.72) / max(1.0, max_r) * 100.0, s1 + 5.0, 94.0)
    scx, scy = cx, cy - safe_r * 0.08

    def _rush_rad_grad(gid: str, col: str) -> str:
        return (
            f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'cx="{_fmt(scx)}" cy="{_fmt(scy)}" r="{_fmt(max_r)}">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset="{_fmt(s0)}%" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset="{_fmt(s1)}%" stop-color="{col}" stop-opacity="0.58"/>'
            f'<stop offset="{_fmt(s2)}%" stop-color="{col}" stop-opacity="0.96"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="1.0"/>'
            f'</radialGradient>'
        )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<radialGradient id="{u}_vig" cx="{_fmt(fx_pct)}%" cy="{_fmt(fy_pct)}%" r="74%">'
        f'<stop offset="0%" stop-color="{pal["vig_mid"]}" stop-opacity="0"/>'
        f'<stop offset="48%" stop-color="{pal["vig_mid"]}" stop-opacity="0.06"/>'
        f'<stop offset="78%" stop-color="{pal["vig_mid"]}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{pal["vig_outer"]}" stop-opacity="0.72"/>'
        f'</radialGradient>'
        + _rush_rad_grad(f"{u}_rad_ink", pal["ink"])
        + _rush_rad_grad(f"{u}_rad_sepia", SEPIA_UMBER)
        + _rush_rad_grad(f"{u}_rad_accent", pal["accent"])
        + _rush_rad_grad(f"{u}_rad_warm", pal["accent_warm"])
        + _rush_rad_grad(f"{u}_rad_glint", pal["glint"])
        + f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(parts)
        + f'</g>'
    )


def dynamic_speedlines(
    w: int,
    h: int,
    t: float = 0.0,
    mode: str = "radial",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.26,
    angle_deg: float = -18.0,
    density: int = 44,
    tone: str = "ink_amber",
    action_vignette: bool = True,
    intensity: float = 1.0,
    seed: int = 23,
    uid: str = "spd",
    view: str = "front",
    face_safe: bool = True,
) -> str:
    """Tapered calligraphic dry-brush anime concentration lines (*shuchu-sen*) and kinetic rush speedlines.

    100% backward-compatible dispatcher upgraded to use calligraphic variable-weight dry-brush strokes
    with split-bristle texture and guaranteed `safe_radius_ratio` face-clearance protection:
      - `mode="radial"` / `"tunnel"`: Delegates to `focus_lines(...)`.
      - `mode="diagonal"` / `"horizontal"` / `"rush"` / `"slash"`: Delegates to `rush_speedlines(...)`.
    """
    uid = _w4_uid(uid, "spd")
    m = str(mode or "radial").strip().lower()
    if m in ("diagonal", "horizontal", "rush", "slash"):
        eff_angle = 0.0 if m == "horizontal" else angle_deg
        return rush_speedlines(
            w=w,
            h=h,
            t=t,
            angle_deg=eff_angle,
            focal_x=focal_x,
            focal_y=focal_y,
            safe_radius_ratio=safe_radius_ratio,
            density=density,
            tone=tone,
            perspective=0.42,
            action_vignette=action_vignette,
            wobble=1.0,
            intensity=intensity,
            seed=seed,
            uid=uid,
            view=view,
            face_safe=face_safe,
        )
    return focus_lines(
        w=w,
        h=h,
        t=t,
        focal_x=focal_x,
        focal_y=focal_y,
        safe_radius_ratio=safe_radius_ratio,
        density=density,
        tone=tone,
        action_vignette=action_vignette,
        wobble=1.0,
        tunnel_depth=1.0,
        intensity=intensity,
        seed=seed,
        uid=uid,
        view=view,
        face_safe=face_safe,
    )


# ---------------------------------------------------------------------------
# 9. CRISP SHIN-CHAN / ANIME COMIC EMOTE ACCENTS (Strictly Warm-Crayon)
# ---------------------------------------------------------------------------

COMIC_EMOTE_KINDS: Tuple[str, ...] = (
    "sweat_drop",
    "shock_lightning",
    "anger_vein",
    "devotion_sparkle",
    "sparkle_wonder",
    "realization_lotus",
)

_EMOTE_ALIASES: Dict[str, str] = {
    "sweat": "sweat_drop",
    "ase": "sweat_drop",
    "comic_sweat_drop": "sweat_drop",
    "shock": "shock_lightning",
    "lightning": "shock_lightning",
    "shock_lightning_bolt": "shock_lightning",
    "anger": "anger_vein",
    "cross_vein": "anger_vein",
    "ikari": "anger_vein",
    "anger_vein_pulse": "anger_vein",
    "devotion": "devotion_sparkle",
    "sparkle": "sparkle_wonder",
    "wonder": "sparkle_wonder",
    "kirakira": "sparkle_wonder",
    "sparkle_wonder": "sparkle_wonder",
    "realization": "realization_lotus",
    "realization_lightbulb": "realization_lotus",
    "lightbulb": "realization_lotus",
    "lotus_spark": "realization_lotus",
}


def comic_emote(
    w: int,
    h: int,
    t: float = 0.5,
    kind: str = "sweat_drop",
    x: float | None = None,
    y: float | None = None,
    scale: float = 1.0,
    flip: bool = False,
    uid: str = "emo",
) -> str:
    """Expressive Shin-chan / anime comic emotes with hand-inked warm-crayon outlines.

    Kinds:
      - `sweat_drop` (`comic_sweat_drop`): Juicy squash-and-stretch comic sweat-drop in warm periwinkle-slate (zero cold cyan).
      - `shock_lightning` (`shock_lightning_bolt`): High-voltage twin jagged warm-amber shock bolts with comic impact ticks.
      - `anger_vein` (`anger_vein_pulse`): Throbbing 4-corner Shin-chan cross-vein with pulsing double heat arcs & steam pops.
      - `sparkle_wonder` / `devotion_sparkle`: Radiant concave kirakira wonder bloom with warm-gold & lotus-rose orbiting stars.
      - `realization_lotus`: Aha! warm lightbulb with glowing lotus-spark core.
    """
    uid = _w4_uid(uid, "emo")
    u = _safe_uid(uid, "emo")
    w = max(64, int(round(_finite(w, 1080.0))))
    h = max(64, int(round(_finite(h, 1920.0))))
    tf = _finite_t(t)
    cyc = tf % 1.0
    raw_kind = str(kind or "sweat_drop").strip().lower()
    norm_kind = _EMOTE_ALIASES.get(raw_kind, raw_kind)
    if norm_kind not in COMIC_EMOTE_KINDS:
        norm_kind = "sweat_drop"

    cx = _clamp(_finite(x, w * 0.5) if x is not None else w * 0.5, -w * 0.2, w * 1.2)
    cy = _clamp(_finite(y, h * 0.42) if y is not None else h * 0.42, -h * 0.2, h * 1.2)
    sc = _clamp(scale, 0.25, 4.0) * max(0.55, min(w, h) / 460.0)
    sx_flip = -1.0 if bool(flip) else 1.0

    pop = 0.86 + 0.14 * _ease_out_cubic(min(1.0, cyc * 3.2))
    pulse = 0.5 + 0.5 * math.sin(cyc * math.tau * 2.0)

    body_parts: List[str] = []
    extra_defs: List[str] = []

    if norm_kind == "sweat_drop":
        # Expressive Shin-chan downward slide + juicy squash-and-stretch + nervous droplet ticks
        slide_y = math.sin(cyc * math.tau) * 7.5
        sq_x = 1.0 + 0.085 * math.sin(cyc * math.tau * 2.0)
        sq_y = 1.0 / sq_x
        extra_defs.append(
            f'<linearGradient id="{u}_sweat_g" x1="22%" y1="8%" x2="82%" y2="96%">'
            f'<stop offset="0%" stop-color="{SWEAT_GLINT}"/>'
            f'<stop offset="32%" stop-color="{SWEAT_LIGHT}"/>'
            f'<stop offset="74%" stop-color="{SWEAT_MID}"/>'
            f'<stop offset="100%" stop-color="{SWEAT_SHADOW}"/>'
            f'</linearGradient>'
        )
        # Organic slightly asymmetric hand-inked teardrop silhouette
        drop_d = (
            "M0,-42 C10,-26 21,-5 24,13 C26,28 15,40 0,40 "
            "C-16,40 -26,28 -23,12 C-20,-6 -10,-26 0,-42 Z"
        )
        body_parts.append(
            f'<g transform="translate(0 {_fmt(slide_y)}) scale({_fmt(sq_x)} {_fmt(sq_y)})">'
            # Warm indigo comic drop-shadow
            f'<path d="{drop_d}" fill="{INK_INDIGO}" opacity="0.24" transform="translate(3.5 4.0)"/>'
            # Main teardrop body with bold hand-inked crayon outline
            f'<path d="{drop_d}" fill="url(#{u}_sweat_g)" stroke="{INK_INDIGO}" '
            f'stroke-width="3.8" stroke-linejoin="round"/>'
            # Inner warm-slate crescent shading along bottom-right belly
            f'<path d="M14,2 C18,16 14,31 -2,34 C12,35 21,24 19,12 C18,7 16,4 14,2 Z" '
            f'fill="{SWEAT_SHADOW}" opacity="0.52"/>'
            # Expressive butter-cream curved specular highlight + top pearl dot
            f'<path d="M-9,-10 C-14,4 -14,18 -7,26" fill="none" stroke="{BUTTER_CREAM}" '
            f'stroke-width="4.4" stroke-linecap="round" opacity="0.95"/>'
            f'<circle cx="-6.5" cy="-20" r="3.0" fill="{BUTTER_CREAM}" opacity="0.96"/>'
            # Nervous flying micro-droplets + crisp Shin-chan comic motion ticks
            f'<ellipse cx="29" cy="-18" rx="4.2" ry="6.2" transform="rotate(20 29 -18)" '
            f'fill="{SWEAT_LIGHT}" stroke="{INK_INDIGO}" stroke-width="2.1"/>'
            f'<circle cx="28" cy="-20" r="1.4" fill="{BUTTER_CREAM}"/>'
            f'<circle cx="-30" cy="-2" r="3.4" fill="{SWEAT_LIGHT}" stroke="{INK_INDIGO}" stroke-width="1.8"/>'
            f'<path d="M-16,-38 Q-24,-26 -27,-14" fill="none" stroke="{INK_INDIGO}" '
            f'stroke-width="2.4" stroke-linecap="round" opacity="0.78"/>'
            f'<path d="M-23,-30 Q-29,-21 -31,-13" fill="none" stroke="{INK_INDIGO}" '
            f'stroke-width="1.8" stroke-linecap="round" opacity="0.58"/>'
            f'<path d="M16,-36 Q22,-28 24,-22" fill="none" stroke="{INK_INDIGO}" '
            f'stroke-width="2.0" stroke-linecap="round" opacity="0.65"/>'
            f'</g>'
        )

    elif norm_kind == "shock_lightning":
        # Punchy Shin-chan / anime shock lightning bolt with twin crackle + comic impact rays
        jit_x = math.sin(cyc * math.tau * 5.0) * 2.6
        jit_y = math.cos(cyc * math.tau * 4.0) * 2.1
        extra_defs.append(
            f'<linearGradient id="{u}_bolt_g" x1="10%" y1="0%" x2="90%" y2="100%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
            f'<stop offset="42%" stop-color="{DIVINE_AMBER}"/>'
            f'<stop offset="82%" stop-color="{SAFFRON}"/>'
            f'<stop offset="100%" stop-color="{SACRED_FLAME}"/>'
            f'</linearGradient>'
        )
        main_bolt = "M8,-46 L-20,-6 L-3,-4 L-22,40 L26,-10 L6,-12 L27,-42 Z"
        side_bolt_l = "M-38,-28 L-26,-12 L-34,-9 L-20,12 L-30,-4 L-22,-7 Z"
        side_bolt_r = "M34,-20 L25,-4 L32,-2 L20,16 L29,2 L23,0 Z"
        body_parts.append(
            f'<g transform="translate({_fmt(jit_x)} {_fmt(jit_y)})">'
            # Warm radial shock halo
            f'<circle cx="0" cy="-3" r="{_fmt(40.0 + 7.0 * pulse)}" fill="{DIVINE_AMBER}" opacity="{_fmt(0.28 + 0.16 * pulse)}"/>'
            f'<circle cx="0" cy="-3" r="{_fmt(26.0 + 4.0 * pulse)}" fill="{SOLAR_HALO}" opacity="{_fmt(0.32 + 0.16 * pulse)}"/>'
            # Offset warm-indigo comic drop shadow
            f'<path d="{main_bolt}" fill="{INK_DEEP}" opacity="0.26" transform="translate(3.5 3.5)"/>'
            # Main jagged comic bolt
            f'<path d="{main_bolt}" fill="url(#{u}_bolt_g)" stroke="{INK_DEEP}" '
            f'stroke-width="3.6" stroke-linejoin="round"/>'
            # Bright inner filament core
            f'<path d="M7,-35 L-11,-9 L2,-7 L-10,22" fill="none" stroke="{BUTTER_CREAM}" '
            f'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" opacity="0.94"/>'
            # Twin flanking crackle bolts
            f'<path d="{side_bolt_l}" fill="{SAFFRON}" stroke="{INK_DEEP}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="{side_bolt_r}" fill="{VERMILION}" stroke="{INK_DEEP}" stroke-width="2.2" stroke-linejoin="round"/>'
            # Crisp vermilion & saffron comic shock-burst ticks
            f'<line x1="28" y1="-32" x2="44" y2="-42" stroke="{VERMILION}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<line x1="34" y1="-6" x2="48" y2="-7" stroke="{VERMILION}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<line x1="24" y1="22" x2="36" y2="32" stroke="{SACRED_FLAME}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<line x1="-30" y1="22" x2="-43" y2="32" stroke="{VERMILION}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<line x1="-36" y1="-38" x2="-46" y2="-46" stroke="{SACRED_FLAME}" stroke-width="2.6" stroke-linecap="round"/>'
            f'</g>'
        )

    elif norm_kind == "anger_vein":
        # Throbbing 4-corner Shin-chan anger cross-vein (ikari) with double pulse arcs + steam pops
        throb = 1.0 + 0.16 * abs(math.sin(cyc * math.tau * 2.0))
        extra_defs.append(
            f'<radialGradient id="{u}_vein_g" cx="45%" cy="45%" r="58%">'
            f'<stop offset="0%" stop-color="{SACRED_FLAME}"/>'
            f'<stop offset="35%" stop-color="{VERMILION}"/>'
            f'<stop offset="78%" stop-color="{TERRACOTTA}"/>'
            f'<stop offset="100%" stop-color="{KUMKUM}"/>'
            f'</radialGradient>'
        )
        vein_arms: List[str] = []
        for rot_deg in (0, 90, 180, 270):
            vein_arms.append(
                f'<g transform="rotate({rot_deg})">'
                f'<path d="M9,-32 C9.5,-17 17,-9.5 32,-9 C37,-8.8 37,-1.2 31.5,-1.2 '
                f'C13.5,-1.8 1.8,-13.5 1.2,-31.5 C1.2,-37 8.8,-37 9,-32 Z" '
                f'fill="url(#{u}_vein_g)" stroke="{INK_DEEP}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M5.5,-27 C6.5,-16 15,-8 27,-5.5" fill="none" stroke="{BUTTER_CREAM}" '
                f'stroke-width="2.0" stroke-linecap="round" opacity="0.86"/>'
                f'</g>'
            )
        throb_r1 = 38.0 + 6.0 * pulse
        throb_r2 = 46.0 + 8.0 * pulse
        throb_arcs = (
            f'<path d="M{_fmt(-throb_r1 * 0.72)},{_fmt(-throb_r1 * 0.72)} '
            f'Q0,{_fmt(-throb_r1 * 1.12)} {_fmt(throb_r1 * 0.72)},{_fmt(-throb_r1 * 0.72)}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="3.0" stroke-linecap="round" '
            f'opacity="{_fmt(0.55 + 0.40 * pulse)}"/>'
            f'<path d="M{_fmt(throb_r1 * 0.72)},{_fmt(throb_r1 * 0.72)} '
            f'Q0,{_fmt(throb_r1 * 1.12)} {_fmt(-throb_r1 * 0.72)},{_fmt(throb_r1 * 0.72)}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="3.0" stroke-linecap="round" '
            f'opacity="{_fmt(0.55 + 0.40 * pulse)}"/>'
            f'<path d="M{_fmt(-throb_r2 * 0.56)},{_fmt(-throb_r2 * 0.80)} '
            f'Q0,{_fmt(-throb_r2 * 1.06)} {_fmt(throb_r2 * 0.56)},{_fmt(-throb_r2 * 0.80)}" '
            f'fill="none" stroke="{SACRED_FLAME}" stroke-width="2.0" stroke-linecap="round" '
            f'opacity="{_fmt(0.32 + 0.38 * (1.0 - pulse))}"/>'
            # Expressive diagonal comic throb ticks
            f'<line x1="30" y1="-30" x2="40" y2="-40" stroke="{INK_DEEP}" stroke-width="2.6" stroke-linecap="round" opacity="0.78"/>'
            f'<line x1="-30" y1="30" x2="-40" y2="40" stroke="{INK_DEEP}" stroke-width="2.6" stroke-linecap="round" opacity="0.78"/>'
        )
        body_parts.append(
            f'<g transform="scale({_fmt(throb)})">'
            f'<circle cx="0" cy="0" r="{_fmt(30.0 + 5.0 * pulse)}" fill="{VERMILION}" opacity="{_fmt(0.22 + 0.16 * pulse)}"/>'
            + "".join(vein_arms)
            + throb_arcs
            + f'</g>'
        )

    elif norm_kind in ("devotion_sparkle", "sparkle_wonder"):
        # Radiant concave anime kirakira wonder / bhakti sparkle bloom
        rot_slow = math.sin(cyc * math.tau) * 12.0
        extra_defs.append(
            f'<radialGradient id="{u}_spark_halo" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}" stop-opacity="0.95"/>'
            f'<stop offset="44%" stop-color="{DIVINE_AMBER}" stop-opacity="0.58"/>'
            f'<stop offset="76%" stop-color="{LOTUS_MID}" stop-opacity="0.28"/>'
            f'<stop offset="100%" stop-color="{LOTUS_ROSE}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        r_main = 38.0 + 5.5 * pulse
        r_sat1 = 18.0 + 3.5 * (1.0 - pulse)
        r_sat2 = 14.5 + 3.0 * pulse
        r_sat3 = 10.5 + 2.5 * (1.0 - pulse)

        # Diagonal warm golden twinkle rays behind main concave star
        diag_rays: List[str] = []
        for k in range(4):
            ang = math.radians(45.0 + k * 90.0)
            rr1 = 16.0
            rr2 = 34.0 + 6.0 * pulse
            diag_rays.append(
                f'<line x1="{_fmt(math.cos(ang) * rr1)}" y1="{_fmt(math.sin(ang) * rr1)}" '
                f'x2="{_fmt(math.cos(ang) * rr2)}" y2="{_fmt(math.sin(ang) * rr2)}" '
                f'stroke="{SAFFRON}" stroke-width="2.6" stroke-linecap="round" opacity="{_fmt(0.65 + 0.30 * pulse)}"/>'
            )

        body_parts.append(
            f'<g>'
            f'<circle cx="0" cy="0" r="{_fmt(48.0 + 7.0 * pulse)}" fill="url(#{u}_spark_halo)"/>'
            + "".join(diag_rays)
            # Primary concave 4-point kirakira star with crisp warm-crayon ink outline
            + f'<g transform="rotate({_fmt(rot_slow)})">'
            f'<path d="{_curved_star4_d(0.0, 0.0, r_main, r_main * 0.28)}" '
            f'fill="{DIVINE_AMBER}" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="{_curved_star4_d(0.0, 0.0, r_main * 0.62, r_main * 0.16)}" '
            f'fill="{SOLAR_HALO}"/>'
            f'</g>'
            # Upper-right concave golden satellite star
            f'<g transform="translate(31 -26) rotate({_fmt(-rot_slow * 1.4)})">'
            f'<path d="{_curved_star4_d(0.0, 0.0, r_sat1, r_sat1 * 0.30)}" '
            f'fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'</g>'
            # Lower-left concave lotus-blush satellite star
            f'<g transform="translate(-31 24) rotate({_fmt(rot_slow * 1.6)})">'
            f'<path d="{_curved_star4_d(0.0, 0.0, r_sat2, r_sat2 * 0.30)}" '
            f'fill="{LOTUS_BLUSH}" stroke="{INK_INDIGO}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'</g>'
            # Upper-left warm morning-peach micro star
            f'<g transform="translate(-29 -24) rotate({_fmt(-rot_slow * 1.2)})">'
            f'<path d="{_curved_star4_d(0.0, 0.0, r_sat3, r_sat3 * 0.32)}" '
            f'fill="{MORNING_PEACH}" stroke="{INK_INDIGO}" stroke-width="1.9" stroke-linejoin="round"/>'
            f'</g>'
            # Twinkling pearl-cream & amber wonder motes
            f'<circle cx="29" cy="25" r="3.6" fill="{BUTTER_CREAM}" stroke="{DEEP_GOLD}" stroke-width="1.4"/>'
            f'<circle cx="-8" cy="-38" r="2.8" fill="{DIVINE_AMBER}" stroke="{INK_INDIGO}" stroke-width="1.2"/>'
            f'<circle cx="38" cy="2" r="2.6" fill="{LOTUS_BLUSH}" stroke="{INK_INDIGO}" stroke-width="1.1"/>'
            f'</g>'
        )

    else:  # realization_lotus (lightbulb + lotus-spark filament)
        bounce_y = -math.sin(cyc * math.tau) * 3.5
        extra_defs.append(
            f'<radialGradient id="{u}_bulb_g" cx="46%" cy="38%" r="58%">'
            f'<stop offset="0%" stop-color="{SOLAR_HALO}"/>'
            f'<stop offset="52%" stop-color="{DIVINE_AMBER}"/>'
            f'<stop offset="100%" stop-color="{SAFFRON}"/>'
            f'</radialGradient>'
        )
        rays: List[str] = []
        for k in range(7):
            ang = math.radians(-165.0 + k * 25.0)
            r1 = 29.0
            r2 = 39.0 + 5.5 * pulse
            rays.append(
                f'<line x1="{_fmt(math.cos(ang) * r1)}" y1="{_fmt(-8.0 + math.sin(ang) * r1)}" '
                f'x2="{_fmt(math.cos(ang) * r2)}" y2="{_fmt(-8.0 + math.sin(ang) * r2)}" '
                f'stroke="{SAFFRON}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<line x1="{_fmt(math.cos(ang) * (r1 + 1.0))}" y1="{_fmt(-8.0 + math.sin(ang) * (r1 + 1.0))}" '
                f'x2="{_fmt(math.cos(ang) * (r2 - 1.0))}" y2="{_fmt(-8.0 + math.sin(ang) * (r2 - 1.0))}" '
                f'stroke="{BUTTER_CREAM}" stroke-width="1.4" stroke-linecap="round"/>'
            )
        body_parts.append(
            f'<g transform="translate(0 {_fmt(bounce_y)})">'
            f'<circle cx="0" cy="-8" r="{_fmt(34.0 + 5.0 * pulse)}" fill="{DIVINE_AMBER}" opacity="{_fmt(0.28 + 0.16 * pulse)}"/>'
            + "".join(rays)
            + f'<path d="M0,-32 C16,-32 24,-20 22,-6 C20,4 13,10 11,18 L-11,18 '
            f'C-13,10 -20,4 -22,-6 C-24,-20 -16,-32 0,-32 Z" '
            f'fill="url(#{u}_bulb_g)" stroke="{INK_INDIGO}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M0,-20 C6,-12 6,-2 0,4 C-6,-2 -6,-12 0,-20 Z" '
            f'fill="{SOLAR_HALO}" stroke="{SACRED_FLAME}" stroke-width="1.6"/>'
            f'<path d="M0,4 C-10,-2 -13,-10 -8,-14 C-4,-11 -2,-4 0,4 Z" '
            f'fill="{LOTUS_BLUSH}" stroke="{TERRACOTTA}" stroke-width="1.3"/>'
            f'<path d="M0,4 C10,-2 13,-10 8,-14 C4,-11 2,-4 0,4 Z" '
            f'fill="{LOTUS_BLUSH}" stroke="{TERRACOTTA}" stroke-width="1.3"/>'
            f'<rect x="-10" y="18" width="20" height="6" rx="2.5" fill="{TEMPLE_GOLD}" '
            f'stroke="{INK_INDIGO}" stroke-width="2.4"/>'
            f'<rect x="-8" y="24" width="16" height="5.5" rx="2.5" fill="{ANTIQUE_GOLD}" '
            f'stroke="{INK_INDIGO}" stroke-width="2.2"/>'
            f'<path d="M-4.5,29.5 Q0,34 4.5,29.5 Z" fill="{DEEP_GOLD}" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
            f'<path d="M-12,-19 C-15,-12 -15,-5 -11,0" fill="none" stroke="{BUTTER_CREAM}" '
            f'stroke-width="2.8" stroke-linecap="round" opacity="0.90"/>'
            f'</g>'
        )

    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        + "".join(extra_defs)
        + f'</defs>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(sc * pop * sx_flip)} {_fmt(sc * pop)})">'
        + "".join(body_parts)
        + f'</g>'
        f'</g>'
    )


def comic_sweat_drop(
    w: int,
    h: int,
    t: float = 0.5,
    x: float | None = None,
    y: float | None = None,
    scale: float = 1.0,
    flip: bool = False,
    uid: str = "swd",
) -> str:
    """Crisp Shin-chan / anime comic sweat-drop accent in warm periwinkle-slate (zero cold cyan)."""
    uid = _w4_uid(uid, "swd")
    return comic_emote(w=w, h=h, t=t, kind="sweat_drop", x=x, y=y, scale=scale, flip=flip, uid=uid)


def shock_lightning_bolt(
    w: int,
    h: int,
    t: float = 0.5,
    x: float | None = None,
    y: float | None = None,
    scale: float = 1.0,
    flip: bool = False,
    uid: str = "slb",
) -> str:
    """Crisp Shin-chan / anime shock lightning bolt accent in warm amber-vermilion crayon tones."""
    uid = _w4_uid(uid, "slb")
    return comic_emote(w=w, h=h, t=t, kind="shock_lightning", x=x, y=y, scale=scale, flip=flip, uid=uid)


def anger_vein_pulse(
    w: int,
    h: int,
    t: float = 0.5,
    x: float | None = None,
    y: float | None = None,
    scale: float = 1.0,
    flip: bool = False,
    uid: str = "avp",
) -> str:
    """Crisp throbbing 4-corner Shin-chan comic anger cross-vein (*ikari*) with double heat-pulse arcs."""
    uid = _w4_uid(uid, "avp")
    return comic_emote(w=w, h=h, t=t, kind="anger_vein", x=x, y=y, scale=scale, flip=flip, uid=uid)


def sparkle_wonder(
    w: int,
    h: int,
    t: float = 0.5,
    x: float | None = None,
    y: float | None = None,
    scale: float = 1.0,
    flip: bool = False,
    uid: str = "spw",
) -> str:
    """Crisp Shin-chan / anime kirakira sparkle-wonder bloom in warm gold, butter-cream, and lotus-blush."""
    uid = _w4_uid(uid, "spw")
    return comic_emote(w=w, h=h, t=t, kind="sparkle_wonder", x=x, y=y, scale=scale, flip=flip, uid=uid)


# ---------------------------------------------------------------------------
# Unified Registry & Production Usage Notes
# ---------------------------------------------------------------------------



# ---------------------------------------------------------------------------
# 12. MANGA SPLIT PANEL FRAME (2-Panel / 3-Panel Versus-Clash Split Screen)
# ---------------------------------------------------------------------------

SPLIT_PANEL_THEMES: Tuple[str, ...] = (
    "hero_gold",
    "asura_crimson",
    "divine_amber",
    "shiva_indigo",
    "kali_vermilion",
    "forest_saffron",
)

_SPLIT_PANEL_PALETTES: Dict[str, Dict[str, str]] = {
    "hero_gold": {
        "bg_a": "#f4ead6",
        "bg_b": "#e8c05c",
        "bg_c": "#9c6b1c",
        "streak_hi": "#fff8dc",
        "streak_mid": "#e8a13a",
        "streak_ink": "#2c1d12",
        "aura": "#ffe27a",
        "rim": "#e0b44a",
    },
    "asura_crimson": {
        "bg_a": "#5a1c20",
        "bg_b": "#8e2a22",
        "bg_c": "#1f1840",
        "streak_hi": "#e87a24",
        "streak_mid": "#e8372f",
        "streak_ink": "#181428",
        "aura": "#d95c26",
        "rim": "#c94236",
    },
    "divine_amber": {
        "bg_a": "#fff4ca",
        "bg_b": "#e8a838",
        "bg_c": "#8c5c16",
        "streak_hi": "#fffbe0",
        "streak_mid": "#e87a24",
        "streak_ink": "#2c1d12",
        "aura": "#ffe27a",
        "rim": "#e8b838",
    },
    "shiva_indigo": {
        "bg_a": "#28386e",
        "bg_b": "#48528a",
        "bg_c": "#181428",
        "streak_hi": "#f4ead6",
        "streak_mid": "#e8a13a",
        "streak_ink": "#1f1840",
        "aura": "#ffe27a",
        "rim": "#e0b44a",
    },
    "kali_vermilion": {
        "bg_a": "#4c1c28",
        "bg_b": "#c0392b",
        "bg_c": "#181428",
        "streak_hi": "#ffe27a",
        "streak_mid": "#e8372f",
        "streak_ink": "#221638",
        "aura": "#e8372f",
        "rim": "#e8a13a",
    },
    "forest_saffron": {
        "bg_a": "#efe2c6",
        "bg_b": "#e59f58",
        "bg_c": "#4a3022",
        "streak_hi": "#fff4ca",
        "streak_mid": "#d95c26",
        "streak_ink": "#2c1d12",
        "aura": "#f9d6a0",
        "rim": "#c8a04a",
    },
}


def _lightning_gutter_points(
    x_top: float,
    x_bot: float,
    h: float,
    jag_amp: float,
    seed: int,
    q_step: int,
    segs: int = 11,
) -> List[Tuple[float, float]]:
    """Generate deterministic hand-drawn jagged manga lightning seam points from y=0 to y=h."""
    pts: List[Tuple[float, float]] = []
    for i in range(segs + 1):
        u = i / float(segs)
        py = -4.0 + (h + 8.0) * u
        base_x = x_top + (x_bot - x_top) * u
        if i == 0 or i == segs:
            pts.append((base_x, py))
        else:
            sgn = -1.0 if (i % 2 == 1) else 1.0
            mag = jag_amp * (0.48 + 0.52 * _hash01(i * 5 + q_step * 3, seed, 19))
            boil = (_hash01(i * 7 + q_step * 11, seed, 29) - 0.5) * jag_amp * 0.24
            pts.append((base_x + sgn * mag + boil, py))
    return pts


def _render_seam_clash_burst(
    cx: float,
    cy: float,
    scale: float,
    tc: float,
    q_step: int,
    seed: int,
) -> str:
    """Render a hand-drawn warm-crayon versus-clash spark burst centered on the manga gutter seam."""
    parts: List[str] = []
    pulse = 0.5 + 0.5 * math.sin(tc * math.tau)
    base_r = scale * (0.86 + 0.20 * pulse)

    # Outer warm-sepia ink shockwave arcs
    for ring_i, mult in enumerate((1.38, 1.02)):
        rr = base_r * mult
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(rr)}" '
            f'fill="none" stroke="{SEPIA_UMBER if ring_i == 0 else SACRED_FLAME}" '
            f'stroke-width="{_fmt(max(1.4, scale * (0.048 - ring_i * 0.012)))}" '
            f'stroke-dasharray="{_fmt(rr * 0.55)} {_fmt(rr * 0.28)}" '
            f'opacity="{_fmt(0.62 - ring_i * 0.14)}"/>'
        )

    # Layered jagged sakuga clash star polygons (sepia rim -> vermilion -> divine amber -> solar core)
    layers = (
        (1.18, 0.42, VERMILION, SEPIA_UMBER, 2.2, 12, 0.05),
        (0.86, 0.34, SACRED_FLAME, SEPIA_UMBER, 1.5, 10, 0.24),
        (0.58, 0.24, DIVINE_AMBER, SACRED_FLAME, 1.1, 8, 0.42),
        (0.34, 0.15, SOLAR_HALO, DIVINE_AMBER, 0.8, 8, 0.12),
    )
    for l_idx, (r_out_m, r_in_m, fill_col, stroke_col, sw, spikes, rot) in enumerate(layers):
        poly_pts: List[str] = []
        for k in range(spikes * 2):
            ang = rot + (k / float(spikes * 2)) * math.tau
            is_tip = (k % 2 == 0)
            jitter = 0.82 + 0.36 * _hash01(k * 7 + q_step * 5 + l_idx * 13, seed, 41)
            rad = base_r * (r_out_m if is_tip else r_in_m) * jitter
            px = cx + math.cos(ang) * rad
            py = cy + math.sin(ang) * rad
            poly_pts.append(f"{_fmt(px)},{_fmt(py)}")
        parts.append(
            f'<polygon points="{" ".join(poly_pts)}" fill="{fill_col}" '
            f'stroke="{stroke_col}" stroke-width="{_fmt(max(0.8, sw * (scale / 72.0)))}" '
            f'stroke-linejoin="round" opacity="0.95"/>'
        )

    # Flying hand-inked clash spark needles & 4-point sakuga glints
    for k in range(10):
        ang = (k / 10.0) * math.tau + 0.18 + (_hash01(k, seed, 53) - 0.5) * 0.25
        r1 = base_r * (0.72 + 0.35 * _hash01(k, seed, 59))
        r2 = base_r * (1.42 + 0.65 * _hash01(k, seed, 61))
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        x2, y2 = cx + math.cos(ang) * r2, cy + math.sin(ang) * r2
        col = GOLD_GLINT if (k % 2 == 0) else SACRED_FLAME
        d_sp = _wobbly_spindle_streak_path(
            x1, y1, x2, y2, max(1.4, scale * 0.045), 0.28, max(0.8, scale * 0.02), seed + q_step, k, segs=6
        )
        parts.append(
            f'<path d="{d_sp}" fill="{col}" stroke="{SEPIA_UMBER}" '
            f'stroke-width="{_fmt(max(0.65, scale * 0.012))}" opacity="0.90"/>'
        )
        if k % 2 == 0:
            sr = max(3.5, scale * (0.10 + 0.06 * _hash01(k, seed, 67)))
            parts.append(
                f'<path d="{_sakuga_star4_d(x2, y2, sr, sr * 0.25)}" '
                f'fill="{BUTTER_CREAM}" stroke="{SACRED_FLAME}" stroke-width="0.7" opacity="0.88"/>'
            )

    return "".join(parts)


def manga_split_panel_frame(
    w: int,
    h: int,
    t: float = 0.5,
    panels: int = 2,
    left_theme: str = "hero_gold",
    right_theme: str = "asura_crimson",
    center_theme: str = "divine_amber",
    tilt_deg: float = 11.0,
    seam_x_ratio: float = 0.50,
    clash_spark: bool = True,
    parchment_tooth: float = 0.85,
    left_label: str = "",
    right_label: str = "",
    uid: str = "msp",
) -> str:
    """Dramatic diagonal 2-panel or 3-panel versus-clash manga split screen in warm grainy Crayon Shin-chan style.

    Features bold hand-drawn warm-sepia ink lightning gutter(s), opposing directional rush streaks,
    warm parchment paper-tooth grain, double-ruled hand-inked outer frame border, and an optional
    explosive clash spark burst at the seam. Strictly clipped inside `0..w, 0..h` with unique `uid`.
    """
    uid = _w4_uid(uid, "msp")
    u = _safe_uid(uid, "msp")
    w = max(64, int(round(_finite(w, 1280.0))))
    h = max(64, int(round(_finite(h, 720.0))))
    tc = _clamp01(t)
    n_panels = 3 if int(round(_finite(panels, 2.0))) >= 3 else 2
    tilt = _clamp(tilt_deg, -24.0, 24.0)
    seam_r = _clamp(seam_x_ratio, 0.30, 0.70)
    tooth = _clamp01(parchment_tooth)

    q_tc, q_step = _crayon_boil_step(tc, hz=12.0)
    tilt_dx = math.tan(math.radians(tilt)) * (h * 0.42)
    jag_amp = max(6.0, min(w, h) * 0.022)
    gutter_w = max(8.0, min(w, h) * 0.026)

    # Compute jagged lightning seam(s)
    seams: List[List[Tuple[float, float]]] = []
    if n_panels == 2:
        sx_mid = w * seam_r
        seams.append(_lightning_gutter_points(sx_mid + tilt_dx, sx_mid - tilt_dx, float(h), jag_amp, 41, q_step, segs=11))
    else:
        s1_mid = w * 0.34
        s2_mid = w * 0.66
        seams.append(_lightning_gutter_points(s1_mid + tilt_dx * 0.82, s1_mid - tilt_dx * 0.82, float(h), jag_amp * 0.86, 41, q_step, segs=11))
        seams.append(_lightning_gutter_points(s2_mid + tilt_dx * 0.82, s2_mid - tilt_dx * 0.82, float(h), jag_amp * 0.86, 67, q_step, segs=11))

    # Build panel polygons and associated palettes
    panel_specs: List[Tuple[str, List[Tuple[float, float]], Dict[str, str], float]] = []
    pal_l = _SPLIT_PANEL_PALETTES.get(left_theme, _SPLIT_PANEL_PALETTES["hero_gold"])
    pal_r = _SPLIT_PANEL_PALETTES.get(right_theme, _SPLIT_PANEL_PALETTES["asura_crimson"])
    pal_c = _SPLIT_PANEL_PALETTES.get(center_theme, _SPLIT_PANEL_PALETTES["divine_amber"])

    if n_panels == 2:
        s0 = seams[0]
        poly_l = [(-4.0, -4.0)] + s0 + [(-4.0, float(h) + 4.0)]
        poly_r = [(float(w) + 4.0, -4.0), (float(w) + 4.0, float(h) + 4.0)] + list(reversed(s0))
        panel_specs = [
            ("L", poly_l, pal_l, 1.0),
            ("R", poly_r, pal_r, -1.0),
        ]
    else:
        s0, s1 = seams[0], seams[1]
        poly_l = [(-4.0, -4.0)] + s0 + [(-4.0, float(h) + 4.0)]
        poly_c = s0 + list(reversed(s1))
        poly_r = [(float(w) + 4.0, -4.0), (float(w) + 4.0, float(h) + 4.0)] + list(reversed(s1))
        panel_specs = [
            ("L", poly_l, pal_l, 1.0),
            ("C", poly_c, pal_c, 0.0),
            ("R", poly_r, pal_r, -1.0),
        ]

    defs_parts: List[str] = [
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
    ]
    panel_layers: List[str] = []
    streak_shift = (q_tc * 220.0) % 160.0

    for p_idx, (pid, poly, pal, dir_sgn) in enumerate(panel_specs):
        pts_str = " ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in poly)
        defs_parts.append(f'<clipPath id="{u}_pclip_{pid}"><polygon points="{pts_str}"/></clipPath>')
        x1_g = "0%" if dir_sgn >= 0 else "100%"
        x2_g = "100%" if dir_sgn >= 0 else "0%"
        defs_parts.append(
            f'<linearGradient id="{u}_pbg_{pid}" x1="{x1_g}" y1="12%" x2="{x2_g}" y2="88%">'
            f'<stop offset="0%" stop-color="{pal["bg_c"]}"/>'
            f'<stop offset="48%" stop-color="{pal["bg_b"]}"/>'
            f'<stop offset="100%" stop-color="{pal["bg_a"]}"/>'
            f'</linearGradient>'
        )

        # Panel interior: base gradient + directional rush streaks + warm parchment tooth + corner hatch
        inner: List[str] = [
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_pbg_{pid})"/>'
        ]

        # Directional rush streaks surging toward the dividing clash seam
        n_streaks = 16 if n_panels == 2 else 11
        for k in range(n_streaks):
            boil_dx, boil_dy = _crayon_boil_offset(k + p_idx * 23, q_step, 71 + p_idx * 17, 1.2)
            ry = h * (0.06 + 0.88 * _hash01(k, 71 + p_idx * 17, 1)) + boil_dy
            sl = w * (0.20 + 0.28 * _hash01(k, 71 + p_idx * 17, 2))
            if dir_sgn > 0:
                sx1 = -w * 0.08 + ((_hash01(k, 71, 3) * w * 0.55 + streak_shift) % (w * 0.60)) + boil_dx
                sx2 = sx1 + sl
                sy2 = ry - sl * 0.14
            elif dir_sgn < 0:
                sx1 = w * 1.08 - ((_hash01(k, 89, 3) * w * 0.55 + streak_shift) % (w * 0.60)) + boil_dx
                sx2 = sx1 - sl
                sy2 = ry + sl * 0.14
            else:
                # Center panel: steep vertical-diagonal energy streaks
                cx_c = w * (0.36 + 0.28 * _hash01(k, 101, 3)) + boil_dx
                sx1 = cx_c + sl * 0.18
                sx2 = cx_c - sl * 0.18
                sy2 = ry + sl * 0.42
            th = max(1.4, min(w, h) * (0.006 + 0.011 * _hash01(k, 71 + p_idx, 4)))
            col = pal["streak_hi"] if (k % 3 == 0) else (pal["streak_mid"] if (k % 3 == 1) else pal["streak_ink"])
            op = 0.24 + 0.42 * _hash01(k, 71 + p_idx, 5)
            d_st = _wobbly_spindle_streak_path(
                sx1, ry, sx2, sy2, th, 0.26, 1.1, 71 + p_idx * 17 + q_step, k, segs=7
            )
            inner.append(f'<path d="{d_st}" fill="{col}" opacity="{_fmt(op)}"/>')

        # Warm parchment paper-tooth grain specks & dry-brush ticks
        if tooth > 0.05:
            n_grain = int(round((22 if n_panels == 2 else 14) * tooth))
            for g in range(n_grain):
                gx = w * _hash01(g + p_idx * 41, 131, 1)
                gy = h * _hash01(g + p_idx * 41, 131, 2)
                gr = max(0.8, min(w, h) * (0.0022 + 0.0036 * _hash01(g + p_idx * 41, 131, 3)))
                gcol = PARCHMENT if (g % 3 != 0) else (AGED_PARCHMENT if g % 6 == 0 else SEPIA_UMBER)
                gop = (0.14 + 0.20 * _hash01(g + p_idx * 41, 131, 4)) * tooth
                inner.append(f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="{_fmt(gr)}" fill="{gcol}" opacity="{_fmt(gop)}"/>')

        panel_layers.append(f'<g clip-path="url(#{u}_pclip_{pid})">{"".join(inner)}</g>')

    # Bold hand-drawn warm-sepia ink lightning gutter(s) + parchment channel + crackling golden lightning veins
    gutter_parts: List[str] = []
    for s_idx, s_pts in enumerate(seams):
        d_seam = "M" + " L".join(f"{_fmt(px)},{_fmt(py)}" for px, py in s_pts)
        # Wide outer warm-sepia ink gutter shadow
        gutter_parts.append(
            f'<path d="{d_seam}" fill="none" stroke="{INK_DEEP}" '
            f'stroke-width="{_fmt(gutter_w * 1.48)}" stroke-linejoin="miter" stroke-linecap="square" opacity="0.92"/>'
        )
        gutter_parts.append(
            f'<path d="{d_seam}" fill="none" stroke="{SEPIA_UMBER}" '
            f'stroke-width="{_fmt(gutter_w * 1.18)}" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        # Warm parchment hand-drawn manga gutter core
        gutter_parts.append(
            f'<path d="{d_seam}" fill="none" stroke="{PARCHMENT}" '
            f'stroke-width="{_fmt(gutter_w * 0.56)}" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        # Crackling divine-amber / sacred-flame energy vein along the lightning gutter
        vein_pts = []
        for vi, (vx, vy) in enumerate(s_pts):
            v_off = (_hash01(vi * 9 + q_step * 7, 151 + s_idx * 13, 5) - 0.5) * gutter_w * 0.42
            vein_pts.append((vx + v_off, vy))
        d_vein = "M" + " L".join(f"{_fmt(px)},{_fmt(py)}" for px, py in vein_pts)
        gutter_parts.append(
            f'<path d="{d_vein}" fill="none" stroke="{SACRED_FLAME}" '
            f'stroke-width="{_fmt(max(1.8, gutter_w * 0.24))}" stroke-linejoin="round" opacity="0.86"/>'
        )
        gutter_parts.append(
            f'<path d="{d_vein}" fill="none" stroke="{SOLAR_HALO}" '
            f'stroke-width="{_fmt(max(1.0, gutter_w * 0.11))}" stroke-linejoin="round" opacity="0.92"/>'
        )

    # Optional clash spark burst at the seam midpoint(s)
    clash_svg = ""
    if clash_spark:
        burst_scale = max(36.0, min(w, h) * (0.19 if n_panels == 2 else 0.14))
        for s_idx, s_pts in enumerate(seams):
            mid_pt = s_pts[len(s_pts) // 2]
            clash_svg += _render_seam_clash_burst(mid_pt[0], mid_pt[1], burst_scale, tc, q_step, 211 + s_idx * 31)

    # Hand-drawn double-ruled warm-sepia ink & parchment outer manga panel border
    pad = max(6.0, min(w, h) * 0.014)
    bw_outer = max(3.5, min(w, h) * 0.0085)
    top_r = _crayon_border_ribbon_path(pad, pad, w - 2.0 * pad, bw_outer, 241, q_step, wobble_amp=0.9, segs=22)
    bot_r = _crayon_border_ribbon_path(pad, h - pad, w - 2.0 * pad, bw_outer, 251, q_step, wobble_amp=0.9, segs=22)
    outer_frame = (
        f'<rect x="{_fmt(pad)}" y="{_fmt(pad)}" width="{_fmt(w - 2.0 * pad)}" height="{_fmt(h - 2.0 * pad)}" '
        f'fill="none" stroke="{PARCHMENT}" stroke-width="{_fmt(bw_outer * 1.45)}" opacity="0.90"/>'
        f'<rect x="{_fmt(pad)}" y="{_fmt(pad)}" width="{_fmt(w - 2.0 * pad)}" height="{_fmt(h - 2.0 * pad)}" '
        f'fill="none" stroke="{SEPIA_UMBER}" stroke-width="{_fmt(bw_outer * 0.92)}" stroke-linejoin="round"/>'
        f'<path d="{top_r}" fill="{SEPIA_UMBER}" opacity="0.92"/>'
        f'<path d="{bot_r}" fill="{SEPIA_UMBER}" opacity="0.92"/>'
    )

    # Optional clean manga name badges (escaped safely)
    labels_svg = ""
    def _esc(s_in: str) -> str:
        return str(s_in).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    if left_label:
        lbl = _esc(left_label)[:28]
        fs = max(13.0, min(w, h) * 0.036)
        bw_l = max(90.0, len(lbl) * fs * 0.62 + 26.0)
        labels_svg += (
            f'<g transform="translate({_fmt(pad * 2.2)},{_fmt(h - pad * 2.2 - fs * 1.65)})">'
            f'<rect x="0" y="0" width="{_fmt(bw_l)}" height="{_fmt(fs * 1.55)}" rx="4" '
            f'fill="{PARCHMENT}" stroke="{SEPIA_UMBER}" stroke-width="2.4"/>'
            f'<text x="{_fmt(bw_l * 0.5)}" y="{_fmt(fs * 1.12)}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{_fmt(fs)}" font-weight="bold" '
            f'fill="{SEPIA_UMBER}">{lbl}</text></g>'
        )
    if right_label:
        lbl = _esc(right_label)[:28]
        fs = max(13.0, min(w, h) * 0.036)
        bw_r = max(90.0, len(lbl) * fs * 0.62 + 26.0)
        labels_svg += (
            f'<g transform="translate({_fmt(w - pad * 2.2 - bw_r)},{_fmt(h - pad * 2.2 - fs * 1.65)})">'
            f'<rect x="0" y="0" width="{_fmt(bw_r)}" height="{_fmt(fs * 1.55)}" rx="4" '
            f'fill="{SEPIA_UMBER}" stroke="{DIVINE_AMBER}" stroke-width="2.4"/>'
            f'<text x="{_fmt(bw_r * 0.5)}" y="{_fmt(fs * 1.12)}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{_fmt(fs)}" font-weight="bold" '
            f'fill="{PARCHMENT}">{lbl}</text></g>'
        )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'<defs>{"".join(defs_parts)}</defs>'
        + "".join(panel_layers)
        + "".join(gutter_parts)
        + clash_svg
        + outer_frame
        + labels_svg
        + f'</g>'
    )


# ---------------------------------------------------------------------------
# 13. KINETIC VIGNETTE PRESSURE (Trembling Warm-Sepia Perimeter Pressure Lines)
# ---------------------------------------------------------------------------

VIGNETTE_PRESSURE_TONES: Tuple[str, ...] = (
    "sepia_standoff",
    "divine_wrath",
    "twilight_dread",
    "golden_awe",
)

_VIGNETTE_PRESSURE_PALETTES: Dict[str, Dict[str, str]] = {
    "sepia_standoff": {
        "vig_mid": "#4a3022",
        "vig_edge": "#2c1d12",
        "line_primary": "#2c1d12",
        "line_secondary": "#4a3022",
        "accent": "#e8a13a",
        "spark": "#ffe27a",
    },
    "divine_wrath": {
        "vig_mid": "#8e2a22",
        "vig_edge": "#221638",
        "line_primary": "#2c1d12",
        "line_secondary": "#8e2a22",
        "accent": "#e87a24",
        "spark": "#fff3c0",
    },
    "twilight_dread": {
        "vig_mid": "#2a1f45",
        "vig_edge": "#181428",
        "line_primary": "#1f1840",
        "line_secondary": "#5d4466",
        "accent": "#b88cc8",
        "spark": "#f4ead6",
    },
    "golden_awe": {
        "vig_mid": "#8c5c16",
        "vig_edge": "#2c1d12",
        "line_primary": "#2c1d12",
        "line_secondary": "#9c6b1c",
        "accent": "#e8c05c",
        "spark": "#fffbe0",
    },
}


def kinetic_vignette_pressure(
    w: int,
    h: int,
    t: float = 0.5,
    tone: str = "sepia_standoff",
    focal_x: float = 0.50,
    focal_y: float = 0.48,
    safe_radius_ratio: float = 0.38,
    intensity: float = 0.85,
    line_count: int = 44,
    tremble_amp: float = 1.0,
    face_safe: bool = True,
    view: str = "front",
    uid: str = "kvp",
) -> str:
    """Hand-drawn trembling warm-sepia ink pressure vignette lines around the screen perimeter.

    Designed for high-tension pre-strike standoffs and divine wrath reveals. Strictly enforces
    `safe_radius_ratio >= 0.36` (with crown-aware upper lift) so faces and crowns stay 100% clear.
    Strictly clipped inside `0..w, 0..h` with unique `uid` and full `NaN`/`Inf` safety.
    """
    uid = _w4_uid(uid, "kvp")
    u = _safe_uid(uid, "kvp")
    w = max(64, int(round(_finite(w, 1280.0))))
    h = max(64, int(round(_finite(h, 720.0))))
    tc = _clamp01(t)
    pal = _VIGNETTE_PRESSURE_PALETTES.get(tone, _VIGNETTE_PRESSURE_PALETTES["sepia_standoff"])
    fx = w * _clamp(focal_x, 0.20, 0.80)
    fy = h * _clamp(focal_y, 0.20, 0.80)
    inten = _clamp(intensity, 0.15, 1.0)
    n_lines = max(16, min(96, int(round(_finite(line_count, 44.0)))))
    trem = _clamp(tremble_amp, 0.0, 2.5)

    # Strictly honor safe_radius_ratio >= 0.36 (and >= 0.38/0.40 when face_safe=True)
    eff_safe_ratio = max(
        0.36,
        _resolve_face_safe_ratio(
            safe_radius_ratio,
            face_safe=face_safe,
            view=view,
            lo=0.36,
            hi=0.55,
            floor_front=0.38,
            floor_angled=0.40,
        ),
    )
    min_dim = float(min(w, h))
    safe_r = min_dim * eff_safe_ratio
    max_r = math.hypot(max(fx, w - fx), max(fy, h - fy)) * 1.12

    q_tc, q_step = _crayon_boil_step(tc, hz=12.0)
    pulse = 0.5 + 0.5 * math.sin(q_tc * math.tau * 2.0)

    # Radial perimeter pressure wash: 100% transparent inside the face-safe core
    inner_stop_pct = int(round(_clamp((safe_r / max(1.0, max_r)) * 100.0, 34.0, 62.0)))
    mid_stop_pct = min(90, inner_stop_pct + 24)
    defs = (
        f'<defs>'
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f'<radialGradient id="{u}_vig_wash" cx="{_fmt(fx / w * 100.0)}%" cy="{_fmt(fy / h * 100.0)}%" r="72%">'
        f'<stop offset="0%" stop-color="{pal["vig_mid"]}" stop-opacity="0"/>'
        f'<stop offset="{inner_stop_pct}%" stop-color="{pal["vig_mid"]}" stop-opacity="0"/>'
        f'<stop offset="{mid_stop_pct}%" stop-color="{pal["vig_mid"]}" stop-opacity="{_fmt(0.24 * inten)}"/>'
        f'<stop offset="100%" stop-color="{pal["vig_edge"]}" stop-opacity="{_fmt(0.66 * inten)}"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    strokes: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_vig_wash)"/>'
    ]

    # Hand-drawn trembling warm-sepia ink pressure vignette needles ringing the perimeter
    wob_px = max(1.0, min_dim * 0.0042) * (0.45 + 0.55 * trem)
    for k in range(n_lines):
        base_ang = (k / float(n_lines)) * math.tau
        ang_jit = (_hash01(k, 311, 1) - 0.5) * (math.tau / float(n_lines)) * 0.58
        # 12 Hz on-twos angular tremble for palpable coiled tension
        trem_ang = (_hash01(k * 13 + q_step * 7, 317, 2) - 0.5) * 0.018 * trem
        ang = base_ang + ang_jit + trem_ang
        ca, sa = math.cos(ang), math.sin(ang)

        # Strictly clear face + upper crown safe ellipse
        clear_r = _crown_safe_ray_radius(ang, safe_r, crown_lift=0.20)
        inward_reach = clear_r * (1.03 + 0.24 * _hash01(k, 311, 3))
        boil_r = (_hash01(k * 17 + q_step * 5, 317, 4) - 0.5) * (min_dim * 0.024 * trem)
        r_inner = max(clear_r * 1.02, inward_reach + boil_r)
        r_outer = max(r_inner + min_dim * 0.14, max_r * (0.94 + 0.10 * _hash01(k, 311, 5)))

        x_out, y_out = fx + ca * r_outer, fy + sa * r_outer
        x_in, y_in = fx + ca * r_inner, fy + sa * r_inner

        # Primary bold warm-sepia ink pressure needle (thick at outer rim, needle-sharp tip)
        hw = max(1.3, min_dim * (0.0042 + 0.0055 * _hash01(k, 311, 6))) * (0.75 + 0.35 * inten)
        d_main = _wobbly_spindle_streak_path(
            x_out, y_out, x_in, y_in, hw, 0.18, wob_px, 311 + q_step, k, segs=8
        )
        col = pal["line_primary"] if (k % 4 != 0) else pal["line_secondary"]
        op = _clamp((0.46 + 0.38 * _hash01(k, 311, 7)) * inten, 0.18, 0.90)
        strokes.append(f'<path d="{d_main}" fill="{col}" opacity="{_fmt(op)}"/>')

        # Companion trembling dry-brush tremor echo line (gives hand-inked manga vibration)
        if k % 2 == 0:
            t_off_x, t_off_y = _crayon_boil_offset(k, q_step, 331, max(1.2, min_dim * 0.0055 * trem))
            d_echo = _wobbly_spindle_streak_path(
                x_out + t_off_x, y_out + t_off_y,
                x_in + t_off_x * 0.55, y_in + t_off_y * 0.55,
                max(0.65, hw * 0.42), 0.22, wob_px * 0.85, 331 + q_step, k, segs=6
            )
            echo_col = pal["accent"] if (k % 8 == 0) else pal["line_secondary"]
            strokes.append(f'<path d="{d_echo}" fill="{echo_col}" opacity="{_fmt(op * 0.58)}"/>')

    # Hand-drawn corner cross-hatch pressure arcs (deepens dramatic standoff framing)
    corners = (
        (0.0, 0.0, 0.25 * math.pi),
        (float(w), 0.0, 0.75 * math.pi),
        (float(w), float(h), 1.25 * math.pi),
        (0.0, float(h), 1.75 * math.pi),
    )
    for c_idx, (cx_c, cy_c, mid_a) in enumerate(corners):
        for arc_i in range(4):
            a_span = 0.42 - arc_i * 0.04
            rad = min_dim * (0.14 + arc_i * 0.068)
            # Ensure arc stays strictly outside the face-safe radius
            test_x = cx_c + math.cos(mid_a) * rad
            test_y = cy_c + math.sin(mid_a) * rad
            if math.hypot(test_x - fx, test_y - fy) < safe_r * 1.08:
                continue
            bx, by = _crayon_boil_offset(c_idx * 10 + arc_i, q_step, 353, max(0.8, min_dim * 0.003 * trem))
            a1, a2 = mid_a - a_span, mid_a + a_span
            p1x, p1y = cx_c + math.cos(a1) * rad + bx, cy_c + math.sin(a1) * rad + by
            p2x, p2y = cx_c + math.cos(a2) * rad + bx, cy_c + math.sin(a2) * rad + by
            qmx, qmy = cx_c + math.cos(mid_a) * (rad * 1.12) + bx, cy_c + math.sin(mid_a) * (rad * 1.12) + by
            strokes.append(
                f'<path d="M{_fmt(p1x)},{_fmt(p1y)} Q{_fmt(qmx)},{_fmt(qmy)} {_fmt(p2x)},{_fmt(p2y)}" '
                f'fill="none" stroke="{pal["line_primary"]}" '
                f'stroke-width="{_fmt(max(1.2, min_dim * (0.0046 - arc_i * 0.0007)))}" '
                f'stroke-linecap="round" opacity="{_fmt((0.52 - arc_i * 0.09) * inten)}"/>'
            )

    # Subtle outer perimeter pressure sparks / crayon tooth flecks (strictly outside safe_r)
    for s_i in range(14):
        ang = (s_i / 14.0) * math.tau + 0.31
        clear_r = _crown_safe_ray_radius(ang, safe_r, crown_lift=0.20)
        rr = clear_r * (1.28 + 0.42 * _hash01(s_i, 373, 1))
        sx, sy = fx + math.cos(ang) * rr, fy + math.sin(ang) * rr
        if sx < -4.0 or sx > w + 4.0 or sy < -4.0 or sy > h + 4.0:
            continue
        sr = max(1.2, min_dim * (0.0035 + 0.0045 * _hash01(s_i, 373, 2)))
        tw = 0.55 + 0.45 * _on_twos_shimmer(tc, s_i, seed=373, hz=12.0)
        if s_i % 3 == 0:
            strokes.append(
                f'<path d="{_sakuga_star4_d(sx, sy, sr * 2.2, sr * 0.55)}" '
                f'fill="{pal["spark"]}" stroke="{pal["accent"]}" stroke-width="0.6" '
                f'opacity="{_fmt(0.62 * inten * tw * (0.85 + 0.15 * pulse))}"/>'
            )
        else:
            strokes.append(
                f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" '
                f'fill="{pal["accent"]}" opacity="{_fmt(0.42 * inten * tw)}"/>'
            )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_frame_clip)">'
        f'{defs}'
        + "".join(strokes)
        + f'</g>'
    )


FRAMING_FX: Dict[str, Callable[..., str]] = {
    "eye_cut_in_bar": eye_cut_in_bar,
    "mood_flash_cut": mood_flash_cut,
    "falling_petals": falling_petals,
    "battle_embers": battle_embers,
    "monsoon_rain_streaks": monsoon_rain_streaks,
    "sanctum_god_rays": sanctum_god_rays,
    "kaneda_light_trail_ribbons": kaneda_light_trail_ribbons,
    "akira_light_trail_ribbons": akira_light_trail_ribbons,
    "dynamic_speedlines": dynamic_speedlines,
    "focus_lines": focus_lines,
    "rush_speedlines": rush_speedlines,
    "comic_emote": comic_emote,
    "comic_sweat_drop": comic_sweat_drop,
    "shock_lightning_bolt": shock_lightning_bolt,
    "anger_vein_pulse": anger_vein_pulse,
    "sparkle_wonder": sparkle_wonder,
    "manga_split_panel_frame": manga_split_panel_frame,
    "kinetic_vignette_pressure": kinetic_vignette_pressure,
}

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "akira_light_trail_ribbons": {
        "when_to_use": (
            "v59 Sakuga-Refined Akira/Kaneda perspective-tapering luminous ribbon FX in warm gold, saffron, "
            "and vermilion with crown-safe arc clearance, variable-weight hand-drawn sepia-ink tapering, and "
            "12 Hz on-twos organic shimmer across `front`, `3/4`, and `side`. Use `preset='weapon_sweep'` for "
            "sweeping divine arcs, `preset='chariot_rush'` for war chariot S-curve charges, `preset='garuda_dive'` "
            "for soaring aerial dives, and `preset='celestial_dash'` for ascending leaps."
        ),
        "avoid_when": "Avoid during quiet devotional dialogue, meditative close-ups, or slow establishing pans.",
        "narration_beats": ["chariot_rush", "garuda_dive", "weapon_sweep", "celestial_dash", "climax_strike"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["blade_slash_whoosh", "chariot_hooves_rumble", "astra_charge_hum"],
    },
    "kaneda_light_trail_ribbons": {
        "when_to_use": (
            "v59 Backward-compatible entry point for `akira_light_trail_ribbons` supporting `chariot_charge`, "
            "`celestial_dash`, `weapon_swing`, and `garuda_dive` with crown-safe radial falloff, variable-weight "
            "hand-drawn sepia-ink tapering, dual-edge rim glow, and 12 Hz on-twos shimmer."
        ),
        "avoid_when": "Avoid during quiet devotional dialogue, meditative close-ups, or slow establishing pans.",
        "narration_beats": ["chariot_charge", "celestial_dash", "weapon_swing", "climax_strike"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["blade_slash_whoosh", "chariot_hooves_rumble", "astra_charge_hum"],
    },
    "focus_lines": {
        "when_to_use": (
            "v66 Track B Face-Safe calligraphic tapered dry-brush radial speedline tunnel (*shuchu-sen*) with "
            "`face_safe=True` enforced center clearance (>= 0.38-0.40 so needles never pierce deity faces/crowns), "
            "variable-weight warm-sepia ink tapers, split-bristle filaments, and 12 Hz on-twos crayon boil cadence "
            "across `front`, `3/4`, and `side`."
        ),
        "avoid_when": "Avoid stacking dense radial tunnels over busy crowd scenes without keeping `face_safe=True`.",
        "narration_beats": ["dramatic_reveal", "deity_wrath", "warrior_vow", "shock_reaction"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["impact_thunder_thump", "shankha_conch_blow"],
    },
    "rush_speedlines": {
        "when_to_use": (
            "v66 Track B Face-Safe calligraphic dry-brush perspective rush speedlines with `face_safe=True` "
            "enforced crown-aware center clearance (>= 0.38-0.40), variable-weight warm-sepia ink tapers, "
            "split-bristle companion streaks, and 12 Hz on-twos crayon boil cadence across `front`, `3/4`, and `side`."
        ),
        "avoid_when": "Avoid during static temple establishing shots or slow serene narration.",
        "narration_beats": ["high_speed_chase", "chariot_rush", "garuda_dive", "eye_cut_in"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["blade_slash_whoosh", "chariot_hooves_rumble"],
    },
    "dynamic_speedlines": {
        "when_to_use": (
            "Unified backward-compatible speedline dispatcher routing `mode='radial'|'tunnel'` to `focus_lines` "
            "and `mode='diagonal'|'horizontal'|'rush'` to `rush_speedlines` with v66 `face_safe=True` clearance "
            "(>= 0.38-0.40), variable-weight warm-sepia ink tapers, and 12 Hz on-twos crayon boil across `front`, `3/4`, and `side`."
        ),
        "avoid_when": "Avoid stacking dense radial speedlines over busy crowd scenes without keeping `face_safe=True`.",
        "narration_beats": ["dramatic_reveal", "deity_wrath", "high_speed_chase", "eye_cut_in"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["impact_thunder_thump", "blade_slash_whoosh"],
    },
    "comic_emote": {
        "when_to_use": (
            "Attach near a character's temple or upper shoulder for expressive Shin-chan/anime emotional beats: "
            "`sweat_drop` (awkwardness/nervousness), `shock_lightning` (sudden realization/alarm), "
            "`anger_vein` (comic irritation/wrath), `sparkle_wonder` / `devotion_sparkle` (bhakti awe/wonder), "
            "and `realization_lotus` (clever insight or divine epiphany)."
        ),
        "avoid_when": "Avoid using comedic `sweat_drop` or `anger_vein` during solemn tragic or sacred sanctum climax beats.",
        "narration_beats": ["comic_beat", "surprised_reaction", "bhakti_awe", "clever_epiphany"],
        "recommended_views": ["front", "3/4"],
        "recommended_sfx": ["comic_emote_pop", "vajra_lightning_crack", "temple_bell_ghanta"],
    },
    "comic_sweat_drop": {
        "when_to_use": "Place near a character's temple for nervous, sheepish, or comic-tension beats in warm periwinkle-slate (zero cold cyan).",
        "avoid_when": "Avoid during solemn sacred climax or tragic defeat beats.",
        "narration_beats": ["comic_beat", "nervous_pause", "awkward_realization"],
        "recommended_views": ["front", "3/4"],
        "recommended_sfx": ["comic_emote_pop"],
    },
    "shock_lightning_bolt": {
        "when_to_use": "Flash beside a character's head on sudden alarm, thunderous revelation, or jaw-drop shock beats.",
        "avoid_when": "Avoid repeating continuously across long dialogue blocks.",
        "narration_beats": ["surprised_reaction", "sudden_alarm", "plot_twist"],
        "recommended_views": ["front", "3/4"],
        "recommended_sfx": ["vajra_lightning_crack", "comic_emote_pop"],
    },
    "anger_vein_pulse": {
        "when_to_use": "Attach near a character's brow or temple for throbbing Shin-chan comic irritation or sudden hot-tempered outrage.",
        "avoid_when": "Avoid during serene devotional darshan or tragic grief scenes.",
        "narration_beats": ["comic_anger", "asura_irritation", "heated_argument"],
        "recommended_views": ["front", "3/4"],
        "recommended_sfx": ["comic_emote_pop", "fire_whoosh_ignite"],
    },
    "sparkle_wonder": {
        "when_to_use": "Float near wide-eyed devotees, miraculous reveals, or divine blessings for warm golden-and-lotus kirakira wonder.",
        "avoid_when": "Avoid during dark omen or wrathful battle beats.",
        "narration_beats": ["bhakti_awe", "miracle_reveal", "child_wonder", "divine_blessing"],
        "recommended_views": ["front", "3/4"],
        "recommended_sfx": ["temple_bell_ghanta", "petal_wind_chime"],
    },
    "eye_cut_in_bar": {
        "when_to_use": (
            "v72 Upgraded Face-Safe diagonal eye cut-in bar (`face_safe=True`) with richer hand-drawn crayon-ink "
            "panel borders (warm parchment trim, dry-brush tooth, calligraphic brush flares), clean top/bottom "
            "tilt-aware framing safety, directional flanking rush streaks with sepia-ink companion dashes, "
            "fiery amber/gold pupil glint, and 12 Hz on-twos crayon boil across `front`, `3/4`, and `side`."
        ),
        "avoid_when": "Avoid repeating back-to-back within 2 seconds; reserve for emotional peaks and decisive strikes.",
        "narration_beats": ["trinetra_open", "warrior_vow", "wrath_awakening", "climax_strike"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["shankha_conch_blow", "impact_thunder_thump", "blade_slash_whoosh"],
    },
    "sanctum_god_rays": {
        "when_to_use": (
            "v66 Track B Face-Safe volumetric 3-layer temple/forest light shafts (`face_safe=True`, >= 0.38-0.40 "
            "center clearance preventing face/crown washout), variable-weight warm-sepia clerestory dust wisps, "
            "safe-zone-filtered dust motes & kirakira glints, and 12 Hz on-twos crayon boil across `front`, `3/4`, and `side`."
        ),
        "avoid_when": "Avoid stacking over high-contrast dark battle lightning frames without lowering ray count.",
        "narration_beats": ["temple_darshan", "divine_blessing", "dawn_meditation"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["temple_bell_ghanta", "petal_wind_chime"],
    },
    "battle_embers": {
        "when_to_use": (
            "v66 Track B Face-Safe 3-depth-plane rising saffron/vermilion/gold embers (`face_safe=True`, >= 0.38-0.40 "
            "center clearance), variable-weight warm-sepia ink tapered fiery comet tails, incandescent star sparks, "
            "ember-rimmed curling ash flecks, and 12 Hz on-twos crayon boil across `front`, `3/4`, and `side` views."
        ),
        "avoid_when": "Avoid during cool moonlit or monsoon serenity beats.",
        "narration_beats": ["battlefield_tension", "yagna_fire", "wrath_awakening", "climax_strike"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["fire_whoosh_ignite", "impact_thunder_thump"],
    },
    "falling_petals": {
        "when_to_use": (
            "v66 Track B Face-Safe 3-tier parallax 2.5D cupped hand-drawn marigold, lotus, and ashoka petals "
            "(`face_safe=True`, >= 0.38-0.40 center clearance), variable-weight warm-sepia ink contours, botanical veins, "
            "and 12 Hz on-twos crayon boil across `front`, `3/4`, and `side` views."
        ),
        "avoid_when": "Avoid during harsh storm/ash-only battlefield shots unless symbolizing divine grace.",
        "narration_beats": ["temple_darshan", "divine_blessing", "pushpa_vrishti", "serene_epilogue"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["petal_wind_chime", "temple_bell_ghanta"],
    },
    "atmosphere_overlays": {
        "when_to_use": (
            "Use v59 `falling_petals`, `battle_embers`, `monsoon_rain_streaks`, `sanctum_god_rays`, and `mood_flash_cut` "
            "as living foreground depth layers with guaranteed crown/face safe-zone clearance, sepia-ink taper, "
            "and 12 Hz on-twos shimmer across `front`, `3/4`, and `side` views."
        ),
        "avoid_when": "Avoid stacking more than two full-frame atmospheric overlays simultaneously so linework remains crisp.",
        "narration_beats": ["temple_darshan", "battlefield_tension", "monsoon_journey", "emotional_shift"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["petal_wind_chime", "fire_whoosh_ignite", "temple_bell_ghanta"],
    },
    "manga_split_panel_frame": {
        "when_to_use": (
            "v72 Dramatic diagonal 2-panel (`panels=2`, Hero left vs Asura right) or 3-panel (`panels=3`) "
            "versus-clash manga split screen with bold hand-drawn warm-sepia ink lightning gutter, warm parchment "
            "paper tooth, opposing directional rush streaks, double-ruled manga outer frame, and optional clash "
            "spark burst (`clash_spark=True`) at the seam."
        ),
        "avoid_when": "Avoid during quiet devotional darshan, single-speaker narration, or calm landscape pans.",
        "narration_beats": ["versus_clash", "rival_standoff", "hero_vs_asura", "climax_faceoff"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["vajra_lightning_crack", "impact_thunder_thump", "blade_slash_whoosh"],
    },
    "kinetic_vignette_pressure": {
        "when_to_use": (
            "v72 Hand-drawn trembling warm-sepia ink pressure vignette lines around the screen perimeter for "
            "high-tension pre-strike standoffs, divine wrath reveals, and omen freezes. Strictly enforces "
            "`safe_radius_ratio >= 0.36` with crown-safe upper lift so faces and crowns stay 100% clear "
            "(tones: `sepia_standoff`, `divine_wrath`, `twilight_dread`, `golden_awe`)."
        ),
        "avoid_when": "Avoid during lighthearted comedy beats or gentle pastoral interludes.",
        "narration_beats": ["pre_strike_standoff", "divine_wrath_reveal", "trinetra_open", "omen_freeze"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["astra_charge_hum", "impact_thunder_thump", "shankha_conch_blow"],
    },
}
