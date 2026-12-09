#!/usr/bin/env python3
"""arrow_duel_clash_fx.py — Dual-Archer Mid-Air Arrow Clash & Sharajala Volley Collision Engine.

Production SVG visual-effects and scene module for the warm-crayon Indian
mythology animation studio kit. Implements two iconic Mahabharata & Ramayana
archery set-pieces inspired by classic *Bana-Chhedana* (mid-air arrow-cutting),
*Sharajala* ("Net of Arrows" opposing Astra storms), and anime archery sakuga
(draw-release snap, luminous flight ribbons, 2-frame warm-ink impact flash,
shock-rings, and clean severance recoil):

1. ``arrow_intercept_cut_frame(...)`` — Dual-archer *Bana-Chhedana* mid-air
   intercept & shaft cleavage across ``side``, ``3/4``, and ``front`` views:
     - ``0.00-0.38`` : Both archers draw & release opposing divine arrows
                       streaking inward along crisp luminous flight ribbons.
     - ``0.38-0.62`` : Explosive mid-air collision — concentric warm-gold &
                       vermilion shock-rings, jagged warm-ink impact starburst,
                       and a 2-frame warm-ink sakuga flash pulse at peak contact.
     - ``0.62-1.00`` : Cleanly severed arrow halves and golden splinters
                       spinning apart with trailing ember sparks while both
                       archers brace in follow-through recoil.

2. ``sharajala_volley_clash_frame(...)`` — Iconic *Sharajala* ("Net of Arrows")
   opposing elemental Astra storm duel across ``side``, ``3/4``, and ``front``
   views:
     - Two opposing elemental arrow canopies colliding mid-sky in a crackling
       vortex wall of sparks, intersecting shafts, and darkening battle-dusk
       atmosphere.
     - Supported Astras: ``agneyastra`` (crimson-gold fire), ``varunastra``
       (warm indigo-slate & sage-jade wave arrows with parchment foam),
       ``brahmastra`` (solar-gold), ``asurastra`` (plum-vermilion), and
       ``vayavyastra`` (warm-sage gale).

Palette Policy
--------------
100% Shin-chan warm-crayon storybook palette hygiene: warm indigo/sepia ink,
warm parchment highlights, antique temple gold, saffron, vermilion, sage-jade,
warm indigo-slate, and twilight-plum pigments only. Zero harsh pure tones,
zero neon RGB, zero cold cyan.
"""

from __future__ import annotations

import html
import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

__version__ = "79.0.0"
KIT_VERSION = "79.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "DUEL_CLASH_VIEWS",
    "DUEL_CLASH_STYLES",
    "ASTRA_NAMES",
    "ASTRA_PALETTES",
    "STYLE_PAIRINGS",
    "USAGE_NOTES",
    "render_arrow_intercept_cut",
    "arrow_intercept_cut_frame",
    "render_sharajala_volley_clash",
    "sharajala_volley_clash_frame",
]

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE TOKENS (100% palette_audit --strict-fx safe)
# ---------------------------------------------------------------------------

INK_INDIGO = "#2a1f45"        # Primary warm indigo crayon outline
INK_DEEP = "#1f1840"          # Deep warm figure outline
INK_PLUM = "#221638"          # Deep plum-indigo shadow & impact-frame ink
INK_SEPIA = "#2c1d12"         # Warm sepia-umber woodcut ink
INK_EARTH = "#6e4728"         # Warm earthy sepia accent
SHADOW_PLUM = "#553f60"       # Cool-warm cast shadow

PARCHMENT_MAIN = "#f4ead6"    # Primary warm storybook paper
PARCHMENT_AGED = "#eadbc0"    # Secondary parchment ground
PARCHMENT_CREAM = "#efe0be"   # Warm cream band
PARCHMENT_IVORY = "#faf2dc"   # Soft ivory highlight / wave foam
WARM_CREAM = "#fffaf0"        # Soft paper highlight
SOLAR_HALO = "#fff6d6"        # Warm sunlit solar core (non-neon)
AURA_CREAM = "#f8e8b8"        # Warm aura cream core
GOLD_GLINT = "#f6e09e"        # Warm gold specular glint

DIVINE_AMBER = "#f0c966"      # Warm amber glow
BRIGHT_GOLD = "#e6bc54"       # Sunlit brass-gold highlight
TEMPLE_GOLD = "#d8a842"       # Canonical temple gold
ANTIQUE_GOLD = "#c2943c"      # Weathered antique gold
DEEP_GOLD = "#9b6d24"         # Deep burnished bronze-gold

SAFFRON_WARM = "#e28a34"      # Warm saffron flame
VERMILION_EMBER = "#c94a30"   # Sacred vermilion ember
CRIMSON_FLAME = "#a83226"     # Deep vermilion-crimson flame
CRIMSON_DARK = "#7d231e"      # Smoldering crimson shadow
TERRACOTTA = "#b86842"        # Baked earth horizon hill
DUSK_OCHRE = "#cfa068"        # Battle-dusk ochre sky band
DUSK_MAUVE = "#7a5b6e"        # Battle-dusk mauve storm cloud
DUSK_UMBER = "#4d3848"        # Deep dusk storm horizon

VARUNA_SLATE = "#385572"      # Warm indigo-slate water (ZERO cold cyan)
VARUNA_DEEP = "#2a3f58"       # Deep monsoon slate
VARUNA_JADE = "#4a7a64"       # Warm sage-jade wave accent
VARUNA_MIST = "#8fa89d"       # Muted sage-slate water mist
VARUNA_FOAM = "#e8e4d0"       # Warm parchment wave foam

VAYU_SAGE = "#5f8c6c"         # Warm sage gale core
VAYU_CELADON = "#8fb392"      # Soft celadon wind ribbon
VAYU_PINE = "#3b5e4a"         # Deep forest-sage shadow

ASURA_PLUM = "#5c2d54"        # Asura twilight plum
ASURA_WINE = "#86344a"        # Deep wine-magenta accent
ASURA_ROSE = "#b8555c"        # Dusky rose-vermilion spark
ASURA_INDIGO = "#3a2248"      # Dark asura aura

DUEL_CLASH_VIEWS: Tuple[str, ...] = ("side", "3/4", "front")

ASTRA_NAMES: Tuple[str, ...] = (
    "brahmastra",
    "agneyastra",
    "varunastra",
    "asurastra",
    "vayavyastra",
)

ASTRA_PALETTES: Dict[str, Dict[str, str]] = {
    "brahmastra": {
        "label": "Brahmastra",
        "ink": INK_INDIGO,
        "core": SOLAR_HALO,
        "primary": BRIGHT_GOLD,
        "secondary": SAFFRON_WARM,
        "shaft": TEMPLE_GOLD,
        "fletch": VERMILION_EMBER,
        "ribbon": DIVINE_AMBER,
        "spark": GOLD_GLINT,
        "sky_tint": DUSK_OCHRE,
        "element": "solar",
    },
    "agneyastra": {
        "label": "Agneyastra",
        "ink": INK_SEPIA,
        "core": AURA_CREAM,
        "primary": VERMILION_EMBER,
        "secondary": SAFFRON_WARM,
        "shaft": CRIMSON_FLAME,
        "fletch": BRIGHT_GOLD,
        "ribbon": SAFFRON_WARM,
        "spark": DIVINE_AMBER,
        "sky_tint": TERRACOTTA,
        "element": "fire",
    },
    "varunastra": {
        "label": "Varunastra",
        "ink": INK_DEEP,
        "core": VARUNA_FOAM,
        "primary": VARUNA_SLATE,
        "secondary": VARUNA_JADE,
        "shaft": VARUNA_DEEP,
        "fletch": PARCHMENT_IVORY,
        "ribbon": VARUNA_MIST,
        "spark": PARCHMENT_IVORY,
        "sky_tint": VARUNA_SLATE,
        "element": "water",
    },
    "asurastra": {
        "label": "Asurastra",
        "ink": INK_PLUM,
        "core": AURA_CREAM,
        "primary": ASURA_WINE,
        "secondary": VERMILION_EMBER,
        "shaft": ASURA_PLUM,
        "fletch": ASURA_ROSE,
        "ribbon": ASURA_ROSE,
        "spark": VERMILION_EMBER,
        "sky_tint": DUSK_MAUVE,
        "element": "asura",
    },
    "vayavyastra": {
        "label": "Vayavyastra",
        "ink": INK_INDIGO,
        "core": PARCHMENT_IVORY,
        "primary": VAYU_SAGE,
        "secondary": VAYU_CELADON,
        "shaft": VAYU_PINE,
        "fletch": PARCHMENT_CREAM,
        "ribbon": VAYU_CELADON,
        "spark": GOLD_GLINT,
        "sky_tint": VAYU_SAGE,
        "element": "wind",
    },
}

STYLE_PAIRINGS: Dict[str, Tuple[str, str]] = {
    "solar_vs_asura": ("brahmastra", "asurastra"),
    "brahmastra_vs_asurastra": ("brahmastra", "asurastra"),
    "varuna_vs_agni": ("varunastra", "agneyastra"),
    "agni_vs_varuna": ("agneyastra", "varunastra"),
    "vayu_vs_agni": ("vayavyastra", "agneyastra"),
    "solar_vs_fire": ("brahmastra", "agneyastra"),
    "divine_duel": ("brahmastra", "vayavyastra"),
}

DUEL_CLASH_STYLES: Tuple[str, ...] = tuple(STYLE_PAIRINGS.keys())

_ARCHER_ALIASES: Dict[str, str] = {
    "arjuna": "pandava",
    "karna": "surya",
    "lakshmana": "rama",
    "indrajit": "ravana",
    "meghnad": "ravana",
    "bhishma": "pandava",
    "drona": "rishi",
    "abhimanyu": "pandava",
    "ekalavya": "pandava",
    "ashwatthama": "pandava",
    "bharata": "rama",
    "shatrughna": "rama",
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for iconic Mahabharata and Ramayana dual-archer confrontations—"
        "such as Rama vs Ravana (Bana-Chhedana mid-air arrow-cutting), "
        "Arjuna vs Karna (Varunastra vs Agneyastra Sharajala net-of-arrows storm), "
        "or Lakshmana vs Indrajit—whenever two opposing bowmen intercept each "
        "other's shafts mid-flight or clash elemental arrow canopies across "
        "side, 3/4, or front views."
    ),
    "avoid_when": (
        "Avoid for single-archer multiplying arrow volleys (use arrow_multiply_fx.py), "
        "close-quarters melee clashes, quiet dialogue scenes, or calm devotional "
        "tableaux where explosive mid-air shockwaves and impact flashes break mood."
    ),
    "narration_beats": [
        "bana_chhedana_intercept",
        "tip_to_tip_arrow_clash",
        "sharajala_astra_counter",
        "sky_darkening_volley_collision",
        "maharathi_duel_climax",
    ],
    "recommended_views": ["side", "3/4", "front"],
    "recommended_sfx": [
        "blade_slash_whoosh",
        "astra_charge_hum",
        "arrow_multiply_swarm",
        "weapon_shatter_crack",
        "impact_thunder_thump",
        "fire_whoosh_ignite",
    ],
}

# ---------------------------------------------------------------------------
# 2. NUMERIC SAFETY, UID & SANITIZATION HELPERS
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "adc") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "adc") -> str:
    if not uid:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid))
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _finite(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else float(default)
    except Exception:
        return float(default)


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _finite(val, lo)
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def _clamp01(val: float) -> float:
    return _clamp(val, 0.0, 1.0)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _ease_out(u: float) -> float:
    t = _clamp01(u)
    return 1.0 - (1.0 - t) ** 3


def _ease_in(u: float) -> float:
    t = _clamp01(u)
    return t * t * t


def _ease_inout(u: float) -> float:
    t = _clamp01(u)
    return t * t * (3.0 - 2.0 * t)


def _hash01(idx: float, seed: int = 19) -> float:
    x = math.sin(_finite(idx, 0.0) * 127.1 + _finite(seed, 19.0) * 311.7) * 43758.5453123
    return x - math.floor(x)


def _fmt(v: float) -> str:
    fv = _finite(v, 0.0)
    if abs(fv) < 1e-6:
        fv = 0.0
    return f"{fv:.2f}"


def _norm_view(view: Optional[str]) -> str:
    v = str(view or "side").strip().lower().replace("_", "/").replace("-", "/")
    if v in ("front", "f", "headon", "head/on"):
        return "front"
    if v in ("3/4", "three/quarter", "threequarter", "34", "diagonal"):
        return "3/4"
    return "side"


def _norm_astra(astra: Optional[str], fallback: str = "brahmastra") -> str:
    key = str(astra or fallback).strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "agni": "agneyastra",
        "fire": "agneyastra",
        "agneyastra": "agneyastra",
        "varuna": "varunastra",
        "water": "varunastra",
        "varunastra": "varunastra",
        "brahma": "brahmastra",
        "solar": "brahmastra",
        "divine": "brahmastra",
        "brahmastra": "brahmastra",
        "asura": "asurastra",
        "maya": "asurastra",
        "shadow": "asurastra",
        "asurastra": "asurastra",
        "vayu": "vayavyastra",
        "wind": "vayavyastra",
        "vayavyastra": "vayavyastra",
    }
    return aliases.get(key, fallback if fallback in ASTRA_PALETTES else "brahmastra")


def _norm_style_pair(style: Optional[str]) -> Tuple[str, str]:
    key = str(style or "solar_vs_asura").strip().lower().replace("-", "_").replace(" ", "_")
    if key in STYLE_PAIRINGS:
        return STYLE_PAIRINGS[key]
    if "_vs_" in key:
        parts = key.split("_vs_", 1)
        return (_norm_astra(parts[0], "brahmastra"), _norm_astra(parts[1], "asurastra"))
    return ("brahmastra", "asurastra")


def _safe_bg(bg: Optional[str]) -> str:
    s = str(bg or PARCHMENT_MAIN).strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        low = s.lower()
        if low in ("#" + "000000", "#" + "ffffff"):
            return PARCHMENT_MAIN
        return s
    return PARCHMENT_MAIN


def _get_crayon_human_defs() -> str:
    """Return crayon_human.DEFS so embedded characters never have dangling url(#crayon)."""
    try:
        import crayon_human as _ch
        defs_str = getattr(_ch, "DEFS", "")
        if defs_str:
            return str(defs_str)
    except Exception:
        pass
    # Safe minimal fallback defining #crayon if crayon_human isn't importable
    return (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="5.5" result="wob"/>'
        '<feComposite in="wob" in2="SourceGraphic" operator="over"/>'
        "</filter>"
    )


def _dedupe_defs_ids(defs_str: str, used_ids: set) -> str:
    """Ensure no duplicate id="..." attributes exist inside <defs>."""
    def _repl(m: re.Match) -> str:
        ident = m.group(1)
        if ident in used_ids:
            return f'id="{ident}_dup_{next(_UID_COUNTER)}"'
        used_ids.add(ident)
        return m.group(0)
    return re.sub(r'id="([^"]+)"', _repl, defs_str)


# ---------------------------------------------------------------------------
# 3. GEOMETRY & VECTOR PRIMITIVES
# ---------------------------------------------------------------------------


def _quad_bezier(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    t = _clamp01(u)
    mt = 1.0 - t
    x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    return (x, y)


def _quad_bezier_tan(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> float:
    t = _clamp01(u)
    dx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return 0.0
    return math.degrees(math.atan2(dy, dx))


def _starburst_path(
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 12,
    rot_deg: float = 0.0,
    seed: int = 13,
    jag: float = 0.28,
) -> str:
    pts: List[str] = []
    n = max(4, int(points))
    for i in range(n * 2):
        ang = math.radians(rot_deg + (i * 180.0 / n))
        is_outer = (i % 2 == 0)
        jitter = 1.0 + (_hash01(i * 3.1, seed) - 0.5) * 2.0 * jag
        r = (r_outer if is_outer else r_inner) * max(0.35, jitter)
        px = cx + math.cos(ang) * r
        py = cy + math.sin(ang) * r
        cmd = "M" if i == 0 else "L"
        pts.append(f"{cmd}{_fmt(px)},{_fmt(py)}")
    pts.append("Z")
    return " ".join(pts)


# ---------------------------------------------------------------------------
# 4. CANONICAL ARCHER BUILDER & BOW OVERLAY
# ---------------------------------------------------------------------------


def _build_duel_archer(
    archer_name: str,
    facing: int,
    phase: float,
    uid: str,
    view: str = "side",
    mode: str = "intercept",
) -> Optional[Any]:
    """Build a canon character via kit_registry with draw/release/recoil archery poses."""
    try:
        import kit_registry
    except Exception:
        return None

    vw = _norm_view(view)
    canon_vw = "three_quarter" if vw == "3/4" else vw
    raw_name = str(archer_name or ("rama" if facing > 0 else "ravana")).strip().lower()
    mapped = _ARCHER_ALIASES.get(raw_name, raw_name)

    builder = None
    for cand in (raw_name, mapped, "rama" if facing > 0 else "ravana"):
        try:
            builder = kit_registry.get_character(cand)
            break
        except Exception:
            continue
    if builder is None:
        return None

    # Map duel phase -> archery pose phase:
    # 0.00-0.38: draw & release; 0.38-0.62: taut release hold; 0.62-1.00: brace recoil
    if mode == "sharajala":
        arch_t = 0.28 + 0.38 * math.sin(_clamp01(phase) * math.pi * 0.85)
        lean = (7.5 if phase < 0.45 else -3.5) * facing
        expr = "fierce" if phase >= 0.30 else "determined"
    else:
        if phase < 0.22:
            arch_t = _lerp(0.14, 0.36, phase / 0.22)
            lean = 8.0 * facing
            expr = "determined"
        elif phase < 0.42:
            arch_t = _lerp(0.36, 0.56, (phase - 0.22) / 0.20)
            lean = 4.0 * facing
            expr = "fierce"
        elif phase < 0.62:
            arch_t = 0.58
            lean = -2.0 * facing
            expr = "fierce"
        else:
            recoil_u = _ease_out((phase - 0.62) / 0.38)
            arch_t = _lerp(0.58, 0.78, recoil_u)
            lean = (-2.0 - 9.0 * recoil_u) * facing
            expr = "fierce"

    pose_dict: Dict[str, Any]
    try:
        import weapon_archery as _wa
        pose_dict = _wa.rapid_arrow_volley(arch_t, facing=facing, view=canon_vw)
        if isinstance(pose_dict, dict):
            pose_dict = dict(pose_dict)
            pose_dict["body_lean"] = lean
            pose_dict["expression"] = expr
    except Exception:
        pose_dict = {
            "body_lean": lean,
            "expression": expr,
        }

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(pm.kind == inspect.Parameter.VAR_KEYWORD for pm in params.values())
    desired: Dict[str, Any] = {
        "uid": uid,
        "view": canon_vw,
        "facing": facing,
        "pose_dict": pose_dict,
        "hide_hand_weapon": True,
    }
    if "em" in params:
        desired["em"] = expr
    call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
    try:
        return builder(**call_kw)
    except Exception:
        try:
            return builder(uid=uid, view=canon_vw, facing=facing)
        except Exception:
            return None


def _place_character_safe(char_obj: Any, x: float, y: float, scale: float) -> str:
    if char_obj is None:
        return ""
    place_fn = getattr(char_obj, "place", None)
    if callable(place_fn):
        try:
            place_fn(x, y, scale=scale, flip=False)
        except TypeError:
            try:
                place_fn(x, y, scale)
            except TypeError:
                pass
    svg_fn = getattr(char_obj, "svg", None)
    return str(svg_fn()) if callable(svg_fn) else str(char_obj)


def _archer_wrist_screen(
    archer_obj: Any,
    archer_x: float,
    archer_y: float,
    archer_sc: float,
    facing: int,
    view: str,
    fallback_xy: Tuple[float, float],
) -> Tuple[float, float]:
    """Compute screen-space coordinates of the archer's extended bow wrist."""
    if archer_obj is None:
        return fallback_xy
    arms = getattr(archer_obj, "arms", None)
    if not arms:
        return fallback_xy
    vw = _norm_view(view)
    canon_vw = "three_quarter" if vw == "3/4" else vw
    sw = float(getattr(archer_obj, "sw", 140.0))
    fd = 1 if int(getattr(archer_obj, "facing", facing)) >= 0 else -1
    lean_deg = _finite(getattr(archer_obj, "body_lean", 0.0), 0.0)
    lean_rad = math.radians(lean_deg)
    cos_l = math.cos(lean_rad)
    sin_l = math.sin(lean_rad)

    def _apply_lean(pt: Tuple[float, float]) -> Tuple[float, float]:
        if abs(lean_deg) < 0.05:
            return pt
        dx_l = pt[0] - 540.0
        dy_l = pt[1] - 1230.0
        return (540.0 + dx_l * cos_l - dy_l * sin_l, 1230.0 + dx_l * sin_l + dy_l * cos_l)

    try:
        import multi_arm_combat as _mac
        wrists: List[Tuple[float, float]] = []
        for arm in arms:
            _, _, w_pt = _mac._arm_joints_for_view(arm, sw=sw, view=canon_vw, facing=fd, fig=archer_obj)
            wrists.append(_apply_lean(w_pt))
        if not wrists:
            return fallback_xy
        if vw == "front":
            avg_y = sum(w[1] for w in wrists) / float(len(wrists))
            sy = archer_y + (avg_y - 745.0) * archer_sc
            sy = _clamp(sy, archer_y - 30.0 * archer_sc, archer_y + 110.0 * archer_sc)
            return (archer_x + 210.0 * fd * archer_sc, sy)
        best_w = max(wrists, key=lambda w: w[0] * fd)
        sx = archer_x + (best_w[0] - 540.0) * archer_sc
        sy = archer_y + (best_w[1] - 745.0) * archer_sc
        if abs(sx - archer_x) < 520.0 * archer_sc and abs(sy - archer_y) < 520.0 * archer_sc:
            # Ensure bow clears character face/torso cleanly in 3/4 and side views
            min_reach = (310.0 if vw == "3/4" else 340.0) * archer_sc
            if (sx - archer_x) * fd < min_reach:
                sx = archer_x + min_reach * fd
            return (sx, sy)
    except Exception:
        pass
    return fallback_xy


def _render_duel_bow(
    cx: float,
    cy: float,
    sc: float,
    facing: int,
    pal: Dict[str, str],
    view: str = "side",
    draw_u: float = 0.0,
    tilt_deg: float = 0.0,
) -> str:
    """Render an iconic Kodanda/Gandiva/Vijaya recurve bow anchored at wrist (cx, cy)."""
    vw = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    bh = 108.0 * sc
    ink = pal["ink"]
    glint = pal["core"]
    accent = pal["primary"]

    if vw == "front":
        bw = 18.0 * sc * fd
        return (
            f'<g class="duel-bow-front" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(tilt_deg)})">'
            f'<path d="M0,{_fmt(-bh * 0.88)} Q{_fmt(bw)},0 0,{_fmt(bh * 0.88)}" '
            f'fill="none" stroke="{ink}" stroke-width="{_fmt(8.6 * sc)}" stroke-linecap="round"/>'
            f'<path d="M0,{_fmt(-bh * 0.88)} Q{_fmt(bw)},0 0,{_fmt(bh * 0.88)}" '
            f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(5.0 * sc)}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(-bw * 0.35)}" y1="{_fmt(-bh * 0.86)}" '
            f'x2="{_fmt(-bw * 0.35)}" y2="{_fmt(bh * 0.86)}" '
            f'stroke="{PARCHMENT_IVORY}" stroke-width="{_fmt(1.8 * sc)}" opacity="0.92"/>'
            f'<circle cx="0" cy="0" r="{_fmt(6.5 * sc)}" fill="{glint}" stroke="{ink}" stroke-width="1.3"/>'
            f"</g>"
        )

    bw = (30.0 if vw == "3/4" else 38.0) * sc
    tip_x = -bw * 1.12 * fd
    ctrl_x = bw * 0.42 * fd
    pull_x = tip_x - (24.0 * sc * _clamp01(draw_u) * fd)
    # Slight bowstring vibration right after release
    vib = math.sin(draw_u * 26.0) * 3.0 * sc if draw_u < 0.05 else 0.0
    grip_x = 0.0
    return (
        f'<g class="duel-bow" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(tilt_deg)})">'
        # Bowstring
        f'<polyline points="{_fmt(tip_x)},{_fmt(-bh)} {_fmt(pull_x + vib)},0 {_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{_fmt(2.1 * sc)}" '
        f'stroke-linejoin="round" opacity="0.94"/>'
        # Outer inked recurve limbs
        f'<path d="M{_fmt(tip_x)},{_fmt(-bh)} '
        f'C{_fmt(ctrl_x)},{_fmt(-bh * 0.56)} {_fmt(ctrl_x)},{_fmt(bh * 0.56)} {_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{ink}" stroke-width="{_fmt(9.4 * sc)}" stroke-linecap="round"/>'
        # Temple-gold body
        f'<path d="M{_fmt(tip_x)},{_fmt(-bh)} '
        f'C{_fmt(ctrl_x)},{_fmt(-bh * 0.56)} {_fmt(ctrl_x)},{_fmt(bh * 0.56)} {_fmt(tip_x)},{_fmt(bh)}" '
        f'fill="none" stroke="{TEMPLE_GOLD}" stroke-width="{_fmt(5.6 * sc)}" stroke-linecap="round"/>'
        # Elemental trim bands
        f'<path d="M{_fmt(tip_x * 0.72)},{_fmt(-bh * 0.72)} '
        f'Q{_fmt(ctrl_x * 0.35)},0 {_fmt(tip_x * 0.72)},{_fmt(bh * 0.72)}" '
        f'fill="none" stroke="{accent}" stroke-width="{_fmt(2.2 * sc)}" stroke-dasharray="{_fmt(6 * sc)} {_fmt(8 * sc)}" opacity="0.88"/>'
        # Gold tip finials
        f'<circle cx="{_fmt(tip_x)}" cy="{_fmt(-bh)}" r="{_fmt(3.8 * sc)}" fill="{BRIGHT_GOLD}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="{_fmt(tip_x)}" cy="{_fmt(bh)}" r="{_fmt(3.8 * sc)}" fill="{BRIGHT_GOLD}" stroke="{ink}" stroke-width="1.2"/>'
        # Grip + glowing arrow-rest node
        f'<rect x="{_fmt(grip_x - 4.4 * sc)}" y="{_fmt(-12.0 * sc)}" width="{_fmt(8.8 * sc)}" height="{_fmt(24.0 * sc)}" '
        f'rx="{_fmt(2.6 * sc)}" fill="{DEEP_GOLD}" stroke="{ink}" stroke-width="1.2"/>'
        f'<circle cx="{_fmt(4.0 * sc * fd)}" cy="0" r="{_fmt(5.4 * sc)}" fill="{glint}" stroke="{ink}" stroke-width="1.2"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 5. DIVINE ARROWS, FLIGHT RIBBONS, SEVERED HALVES & IMPACT FX
# ---------------------------------------------------------------------------


def _render_divine_arrow(
    x: float,
    y: float,
    angle_deg: float,
    length: float,
    pal: Dict[str, str],
    scale: float = 1.0,
    alpha: float = 1.0,
    head_kind: str = "broadhead",
    is_hero: bool = False,
) -> str:
    """Render a warm-crayon divine arrow centered at its tip (x, y) pointing along angle_deg."""
    a = _clamp01(alpha)
    if a < 0.02:
        return ""
    sc = max(0.25, _finite(scale, 1.0))
    L = max(24.0, _finite(length, 140.0))
    ink = pal["ink"]
    shaft_col = pal["shaft"]
    prim = pal["primary"]
    sec = pal["secondary"]
    core = pal["core"]
    fletch = pal["fletch"]
    elem = pal.get("element", "solar")

    sw = (4.6 if is_hero else 3.2) * sc
    head_l = (26.0 if is_hero else 18.0) * sc
    head_w = (10.5 if is_hero else 7.2) * sc
    fl_l = (24.0 if is_hero else 16.0) * sc
    fl_w = (10.0 if is_hero else 6.8) * sc

    parts: List[str] = [
        f'<g transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(angle_deg)})" opacity="{_fmt(a)}">'
    ]

    # Soft elemental aura halo around shaft & head
    parts.append(
        f'<line x1="{_fmt(-L)}" y1="0" x2="{_fmt(4.0 * sc)}" y2="0" '
        f'stroke="{prim}" stroke-width="{_fmt(sw * 2.5)}" stroke-linecap="round" opacity="0.34"/>'
    )

    # Elemental trailing wisps along the shaft
    if elem == "fire":
        parts.append(
            f'<path d="M{_fmt(-L * 0.12)},{_fmt(-sw * 1.1)} '
            f'Q{_fmt(-L * 0.42)},{_fmt(-sw * 2.9)} {_fmt(-L * 0.72)},{_fmt(-sw * 0.9)} '
            f'Q{_fmt(-L * 0.50)},{_fmt(sw * 2.4)} {_fmt(-L * 0.16)},{_fmt(sw * 1.1)} Z" '
            f'fill="{sec}" opacity="0.62"/>'
        )
    elif elem == "water":
        # Flowing indigo-slate wave crest + warm parchment foam curl
        parts.append(
            f'<path d="M{_fmt(-head_l * 0.7)},{_fmt(-sw * 0.8)} '
            f'Q{_fmt(-L * 0.38)},{_fmt(-sw * 3.1)} {_fmt(-L * 0.68)},{_fmt(-sw * 1.2)} '
            f'Q{_fmt(-L * 0.86)},{_fmt(sw * 0.2)} {_fmt(-L * 0.96)},{_fmt(-sw * 1.4)}" '
            f'fill="none" stroke="{sec}" stroke-width="{_fmt(sw * 1.15)}" stroke-linecap="round" opacity="0.78"/>'
        )
        parts.append(
            f'<path d="M{_fmt(-head_l * 0.9)},{_fmt(sw * 0.9)} '
            f'Q{_fmt(-L * 0.45)},{_fmt(sw * 2.8)} {_fmt(-L * 0.82)},{_fmt(sw * 0.7)}" '
            f'fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{_fmt(sw * 0.72)}" stroke-linecap="round" opacity="0.84"/>'
        )
    elif elem == "wind":
        parts.append(
            f'<path d="M{_fmt(-head_l)},{_fmt(-sw * 1.4)} '
            f'C{_fmt(-L * 0.35)},{_fmt(-sw * 3.0)} {_fmt(-L * 0.55)},{_fmt(sw * 3.0)} {_fmt(-L * 0.92)},{_fmt(-sw * 0.6)}" '
            f'fill="none" stroke="{sec}" stroke-width="{_fmt(sw * 0.85)}" stroke-linecap="round" opacity="0.75"/>'
        )

    # Fletching feathers at tail (-L)
    parts.append(
        f'<path d="M{_fmt(-L + fl_l)},{_fmt(-sw * 0.4)} '
        f'L{_fmt(-L + fl_l * 0.32)},{_fmt(-fl_w)} L{_fmt(-L - 2.0 * sc)},{_fmt(-fl_w * 0.72)} '
        f'L{_fmt(-L + 3.0 * sc)},0 L{_fmt(-L - 2.0 * sc)},{_fmt(fl_w * 0.72)} '
        f'L{_fmt(-L + fl_l * 0.32)},{_fmt(fl_w)} L{_fmt(-L + fl_l)},{_fmt(sw * 0.4)} Z" '
        f'fill="{fletch}" stroke="{ink}" stroke-width="{_fmt(1.35 * sc)}" stroke-linejoin="round"/>'
    )

    # Main inked shaft + bright inner core
    parts.append(
        f'<line x1="{_fmt(-L + 2.0 * sc)}" y1="0" x2="{_fmt(-head_l * 0.55)}" y2="0" '
        f'stroke="{ink}" stroke-width="{_fmt(sw + 2.4 * sc)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<line x1="{_fmt(-L + 3.0 * sc)}" y1="0" x2="{_fmt(-head_l * 0.55)}" y2="0" '
        f'stroke="{shaft_col}" stroke-width="{_fmt(sw)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<line x1="{_fmt(-L * 0.88)}" y1="{_fmt(-sw * 0.18)}" x2="{_fmt(-head_l * 0.65)}" y2="{_fmt(-sw * 0.18)}" '
        f'stroke="{core}" stroke-width="{_fmt(sw * 0.36)}" stroke-linecap="round" opacity="0.88"/>'
    )

    # Arrowhead: Ardhachandra (crescent blade) or classical broadhead
    if head_kind == "crescent":
        parts.append(
            f'<path d="M{_fmt(-head_l * 0.75)},0 '
            f'Q{_fmt(-head_l * 0.15)},{_fmt(-head_w * 1.25)} {_fmt(3.0 * sc)},{_fmt(-head_w * 0.95)} '
            f'Q{_fmt(-head_l * 0.25)},0 {_fmt(3.0 * sc)},{_fmt(head_w * 0.95)} '
            f'Q{_fmt(-head_l * 0.15)},{_fmt(head_w * 1.25)} {_fmt(-head_l * 0.75)},0 Z" '
            f'fill="{core}" stroke="{ink}" stroke-width="{_fmt(1.65 * sc)}" stroke-linejoin="round"/>'
        )
    else:
        parts.append(
            f'<path d="M{_fmt(4.0 * sc)},0 '
            f'L{_fmt(-head_l)},{_fmt(-head_w)} L{_fmt(-head_l * 0.72)},0 '
            f'L{_fmt(-head_l)},{_fmt(head_w)} Z" '
            f'fill="{core}" stroke="{ink}" stroke-width="{_fmt(1.65 * sc)}" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<path d="M{_fmt(2.0 * sc)},0 L{_fmt(-head_l * 0.65)},{_fmt(-head_w * 0.42)} '
            f'L{_fmt(-head_l * 0.52)},0 L{_fmt(-head_l * 0.65)},{_fmt(head_w * 0.42)} Z" '
            f'fill="{prim}" opacity="0.85"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_flight_ribbon(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u_head: float,
    pal: Dict[str, str],
    width_px: float = 16.0,
    alpha: float = 0.75,
) -> str:
    """Luminous calligraphic sakuga flight ribbon trailing behind a streaking arrow."""
    uh = _clamp01(u_head)
    if uh < 0.04 or alpha < 0.02:
        return ""
    u_tail = max(0.0, uh - 0.58)
    steps = 10
    pts_top: List[str] = []
    pts_bot: List[str] = []
    center_pts: List[str] = []
    for i in range(steps + 1):
        frac = i / float(steps)
        u = _lerp(u_tail, uh, frac)
        px, py = _quad_bezier(p0, p1, p2, u)
        ang = math.radians(_quad_bezier_tan(p0, p1, p2, u))
        nx, ny = -math.sin(ang), math.cos(ang)
        half_w = width_px * 0.5 * (frac ** 1.35) * (1.0 - 0.15 * frac)
        pts_top.append(f"{_fmt(px + nx * half_w)},{_fmt(py + ny * half_w)}")
        pts_bot.append(f"{_fmt(px - nx * half_w)},{_fmt(py - ny * half_w)}")
        center_pts.append(f"{_fmt(px)},{_fmt(py)}")

    poly_d = "M" + " L".join(pts_top) + " L" + " L".join(reversed(pts_bot)) + " Z"
    return (
        f'<g class="flight-ribbon" opacity="{_fmt(_clamp01(alpha))}">'
        f'<path d="{poly_d}" fill="{pal["ribbon"]}" opacity="0.46"/>'
        f'<polyline points="{" ".join(center_pts)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{_fmt(max(1.8, width_px * 0.24))}" stroke-linecap="round" opacity="0.88"/>'
        f'<polyline points="{" ".join(center_pts)}" fill="none" stroke="{pal["primary"]}" '
        f'stroke-width="{_fmt(max(2.6, width_px * 0.42))}" stroke-linecap="round" '
        f'stroke-dasharray="18 9" opacity="0.62"/>'
        f"</g>"
    )


def _render_severed_arrow_halves(
    cx: float,
    cy: float,
    u_sep: float,
    pal_l: Dict[str, str],
    pal_r: Dict[str, str],
    scale: float = 1.0,
    view: str = "side",
) -> str:
    """Render cleanly severed arrow halves, golden wood splinters, and trailing ember sparks."""
    u = _clamp01(u_sep)
    if u <= 0.01:
        return ""
    e = _ease_out(u)
    sc = max(0.35, scale)
    fade = 1.0 - 0.35 * _ease_in(u)
    vw = _norm_view(view)
    spread_mul = 1.18 if vw == "front" else 1.0

    # Four severed halves: Left-front tip, Left-rear fletch, Right-front tip, Right-rear fletch
    halves = [
        # (dx, dy, spin_deg, is_tip, pal, base_ang)
        (-95.0 * spread_mul, -118.0 * spread_mul, -145.0, True, pal_l, -28.0),
        (-168.0 * spread_mul, 82.0 * spread_mul, 125.0, False, pal_l, 212.0),
        (102.0 * spread_mul, -110.0 * spread_mul, 152.0, True, pal_r, 204.0),
        (174.0 * spread_mul, 88.0 * spread_mul, -130.0, False, pal_r, -24.0),
    ]

    parts: List[str] = [f'<g class="severed-arrow-halves" opacity="{_fmt(fade)}">']
    for idx, (dx, dy, spin, is_tip, pal, base_ang) in enumerate(halves):
        hx = cx + dx * e * sc
        hy = cy + (dy * e + 42.0 * (u * u)) * sc
        ang = base_ang + spin * u
        half_len = 64.0 * sc
        sw = 4.2 * sc
        ink = pal["ink"]

        # Motion-arc smear trailing behind spinning half
        prev_e = _ease_out(max(0.0, u - 0.12))
        px = cx + dx * prev_e * sc
        py = cy + (dy * prev_e + 42.0 * max(0.0, u - 0.12) ** 2) * sc
        parts.append(
            f'<line x1="{_fmt(px)}" y1="{_fmt(py)}" x2="{_fmt(hx)}" y2="{_fmt(hy)}" '
            f'stroke="{pal["ribbon"]}" stroke-width="{_fmt(3.4 * sc)}" stroke-linecap="round" opacity="0.45"/>'
        )

        parts.append(f'<g transform="translate({_fmt(hx)},{_fmt(hy)}) rotate({_fmt(ang)})">')
        if is_tip:
            # Jagged broken rear cut + intact broadhead tip
            parts.append(
                f'<line x1="{_fmt(-half_len)}" y1="0" x2="{_fmt(-14.0 * sc)}" y2="0" '
                f'stroke="{ink}" stroke-width="{_fmt(sw + 2.2 * sc)}" stroke-linecap="butt"/>'
            )
            parts.append(
                f'<line x1="{_fmt(-half_len)}" y1="0" x2="{_fmt(-14.0 * sc)}" y2="0" '
                f'stroke="{pal["shaft"]}" stroke-width="{_fmt(sw)}" stroke-linecap="butt"/>'
            )
            # Jagged splinter cut end
            parts.append(
                f'<polygon points="{_fmt(-half_len)},{_fmt(-sw * 0.7)} '
                f'{_fmt(-half_len - 10.0 * sc)},{_fmt(-sw * 0.2)} '
                f'{_fmt(-half_len - 5.0 * sc)},{_fmt(sw * 0.4)} '
                f'{_fmt(-half_len)},{_fmt(sw * 0.7)}" '
                f'fill="{GOLD_GLINT}" stroke="{ink}" stroke-width="1.1"/>'
            )
            # Arrowhead
            parts.append(
                f'<path d="M{_fmt(4.0 * sc)},0 L{_fmt(-22.0 * sc)},{_fmt(-9.5 * sc)} '
                f'L{_fmt(-15.0 * sc)},0 L{_fmt(-22.0 * sc)},{_fmt(9.5 * sc)} Z" '
                f'fill="{pal["core"]}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
            )
        else:
            # Fletched rear half + jagged front cut
            parts.append(
                f'<path d="M{_fmt(-half_len + 22.0 * sc)},{_fmt(-sw * 0.4)} '
                f'L{_fmt(-half_len + 7.0 * sc)},{_fmt(-9.2 * sc)} L{_fmt(-half_len - 2.0 * sc)},{_fmt(-6.8 * sc)} '
                f'L{_fmt(-half_len + 3.0 * sc)},0 L{_fmt(-half_len - 2.0 * sc)},{_fmt(6.8 * sc)} '
                f'L{_fmt(-half_len + 7.0 * sc)},{_fmt(9.2 * sc)} L{_fmt(-half_len + 22.0 * sc)},{_fmt(sw * 0.4)} Z" '
                f'fill="{pal["fletch"]}" stroke="{ink}" stroke-width="1.35" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<line x1="{_fmt(-half_len + 2.0 * sc)}" y1="0" x2="{_fmt(0.0)}" y2="0" '
                f'stroke="{ink}" stroke-width="{_fmt(sw + 2.2 * sc)}"/>'
            )
            parts.append(
                f'<line x1="{_fmt(-half_len + 3.0 * sc)}" y1="0" x2="{_fmt(0.0)}" y2="0" '
                f'stroke="{pal["shaft"]}" stroke-width="{_fmt(sw)}"/>'
            )
            parts.append(
                f'<polygon points="0,{_fmt(-sw * 0.7)} {_fmt(11.0 * sc)},{_fmt(-sw * 0.2)} '
                f'{_fmt(5.0 * sc)},{_fmt(sw * 0.5)} 0,{_fmt(sw * 0.7)}" '
                f'fill="{GOLD_GLINT}" stroke="{ink}" stroke-width="1.1"/>'
            )
        parts.append("</g>")

    # 18 flying golden splinters & trailing vermilion-amber ember sparks
    for i in range(18):
        ang = math.radians((i * 20.0) + (_hash01(i, 73) - 0.5) * 16.0)
        dist = (38.0 + 175.0 * _hash01(i, 91)) * e * sc * spread_mul
        sx = cx + math.cos(ang) * dist
        sy = cy + math.sin(ang) * dist + 28.0 * (u * u) * sc
        spl_rot = math.degrees(ang) + (90.0 if i % 2 == 0 else -75.0) * u
        if i % 3 == 0:
            # Golden wood/brass splinter shard
            sl = (11.0 + 9.0 * _hash01(i, 37)) * sc
            parts.append(
                f'<polygon points="{_fmt(-sl)},0 0,{_fmt(-2.6 * sc)} {_fmt(sl)},0 0,{_fmt(2.2 * sc)}" '
                f'transform="translate({_fmt(sx)},{_fmt(sy)}) rotate({_fmt(spl_rot)})" '
                f'fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.0"/>'
            )
        else:
            # Ember spark streak + bright core dot
            ex = sx - math.cos(ang) * (14.0 * sc)
            ey = sy - math.sin(ang) * (14.0 * sc)
            col = VERMILION_EMBER if i % 2 == 0 else DIVINE_AMBER
            parts.append(
                f'<line x1="{_fmt(ex)}" y1="{_fmt(ey)}" x2="{_fmt(sx)}" y2="{_fmt(sy)}" '
                f'stroke="{col}" stroke-width="{_fmt(2.4 * sc)}" stroke-linecap="round" opacity="0.86"/>'
            )
            parts.append(
                f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt((2.2 + 1.8 * _hash01(i, 53)) * sc)}" '
                f'fill="{SOLAR_HALO}" stroke="{col}" stroke-width="0.9"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def _render_clash_impact_burst(
    cx: float,
    cy: float,
    u_imp: float,
    pal_l: Dict[str, str],
    pal_r: Dict[str, str],
    scale: float = 1.0,
    view: str = "side",
) -> str:
    """Concentric warm-gold/vermilion shock-rings + jagged warm-ink impact starburst."""
    u = _clamp01(u_imp)
    if u <= 0.005:
        return ""
    sc = max(0.4, scale)
    e = _ease_out(u)
    fade = 1.0 - 0.55 * _ease_in(u)
    vw = _norm_view(view)

    # Ring aspect ratio by view: upright ellipse in side, tilted in 3/4, circular in front
    if vw == "front":
        rx_mul, ry_mul, ring_rot = 1.0, 1.0, 0.0
    elif vw == "3/4":
        rx_mul, ry_mul, ring_rot = 0.74, 1.0, -14.0
    else:
        rx_mul, ry_mul, ring_rot = 0.48, 1.0, 0.0

    parts: List[str] = [f'<g class="clash-impact-burst" opacity="{_fmt(fade)}">']

    # 3 Concentric expanding shock-rings (warm gold, vermilion, parchment-ivory)
    ring_specs = [
        (165.0 * e + 24.0, VERMILION_EMBER, 5.2, 0.78),
        (118.0 * e + 18.0, BRIGHT_GOLD, 6.6, 0.88),
        (72.0 * e + 12.0, SOLAR_HALO, 4.0, 0.94),
    ]
    for r_base, col, sw, op in ring_specs:
        rx = r_base * rx_mul * sc
        ry = r_base * ry_mul * sc
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'transform="rotate({_fmt(ring_rot)} {_fmt(cx)} {_fmt(cy)})" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="{_fmt((sw + 2.4) * sc)}" opacity="{_fmt(op * 0.55)}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'transform="rotate({_fmt(ring_rot)} {_fmt(cx)} {_fmt(cy)})" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(sw * sc)}" opacity="{_fmt(op)}"/>'
        )

    # Jagged warm-ink outer starburst
    r_out = (128.0 * (0.45 + 0.75 * e)) * sc
    r_in = r_out * 0.36
    star_ink = _starburst_path(cx, cy, r_out * 1.12, r_in * 0.88, points=14, rot_deg=u * 22.0, seed=41, jag=0.34)
    star_mid = _starburst_path(cx, cy, r_out * 0.92, r_in * 0.95, points=14, rot_deg=u * 22.0 + 7.0, seed=47, jag=0.26)
    star_core = _starburst_path(cx, cy, r_out * 0.54, r_in * 0.58, points=10, rot_deg=-u * 18.0, seed=59, jag=0.18)

    parts.append(
        f'<path d="{star_ink}" fill="{VERMILION_EMBER}" stroke="{INK_PLUM}" '
        f'stroke-width="{_fmt(3.2 * sc)}" stroke-linejoin="round" opacity="0.88"/>'
    )
    parts.append(
        f'<path d="{star_mid}" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" '
        f'stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="round" opacity="0.94"/>'
    )
    parts.append(
        f'<path d="{star_core}" fill="{SOLAR_HALO}" stroke="{pal_l["primary"]}" '
        f'stroke-width="{_fmt(1.6 * sc)}" stroke-linejoin="round"/>'
    )

    # Opposing elemental clash arcs (left vs right crescent sparks)
    arc_r = (58.0 + 46.0 * e) * sc
    parts.append(
        f'<path d="M{_fmt(cx - arc_r * 0.25)},{_fmt(cy - arc_r)} '
        f'Q{_fmt(cx - arc_r * 1.15)},{_fmt(cy)} {_fmt(cx - arc_r * 0.25)},{_fmt(cy + arc_r)}" '
        f'fill="none" stroke="{pal_l["primary"]}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round" opacity="0.86"/>'
    )
    parts.append(
        f'<path d="M{_fmt(cx + arc_r * 0.25)},{_fmt(cy - arc_r)} '
        f'Q{_fmt(cx + arc_r * 1.15)},{_fmt(cy)} {_fmt(cx + arc_r * 0.25)},{_fmt(cy + arc_r)}" '
        f'fill="none" stroke="{pal_r["primary"]}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round" opacity="0.86"/>'
    )

    # Diagonal sakuga speed-sparks radiating from contact point
    for i in range(12):
        ang = math.radians(i * 30.0 + 12.0 + u * 15.0)
        r0 = (26.0 + 25.0 * e) * sc
        r1 = (90.0 + 115.0 * e) * sc * (0.75 + 0.45 * _hash01(i, 103))
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        col = pal_l["spark"] if i % 2 == 0 else pal_r["spark"]
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{INK_PLUM}" stroke-width="{_fmt(4.0 * sc)}" stroke-linecap="round" opacity="0.65"/>'
        )
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{col}" stroke-width="{_fmt(2.2 * sc)}" stroke-linecap="round" opacity="0.95"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_impact_flash_pulse(
    cx: float,
    cy: float,
    w: int,
    h: int,
    intensity: float,
) -> str:
    """2-frame warm-ink sakuga impact flash pulse (zero pure black or pure white)."""
    k = _clamp01(intensity)
    if k <= 0.02:
        return ""
    diag = math.hypot(w, h)
    parts: List[str] = [f'<g class="sakuga-impact-flash" opacity="{_fmt(k)}">']
    # Warm parchment-solar flash wash
    parts.append(
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{SOLAR_HALO}" opacity="{_fmt(0.28 * k)}"/>'
    )
    # High-contrast warm-ink radial impact wedges around frame perimeter (yutapon style)
    n_rays = 24
    for i in range(n_rays):
        ang = math.radians(i * (360.0 / n_rays) + 4.5)
        r_in = 140.0 + 75.0 * _hash01(i, 211)
        r_out = diag * 0.72
        da = math.radians(1.6 + 2.2 * _hash01(i, 223))
        p1x, p1y = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
        p2x, p2y = cx + math.cos(ang - da) * r_out, cy + math.sin(ang - da) * r_out
        p3x, p3y = cx + math.cos(ang + da) * r_out, cy + math.sin(ang + da) * r_out
        col = INK_PLUM if i % 2 == 0 else VERMILION_EMBER
        op = 0.55 if i % 2 == 0 else 0.34
        parts.append(
            f'<polygon points="{_fmt(p1x)},{_fmt(p1y)} {_fmt(p2x)},{_fmt(p2y)} {_fmt(p3x)},{_fmt(p3y)}" '
            f'fill="{col}" opacity="{_fmt(op * k)}"/>'
        )
    # Crisp central warm-cream impact cross-flare
    flare_r = 165.0 * k
    parts.append(
        f'<path d="M{_fmt(cx - flare_r)},{_fmt(cy)} Q{_fmt(cx)},{_fmt(cy - 14.0)} {_fmt(cx + flare_r)},{_fmt(cy)} '
        f'Q{_fmt(cx)},{_fmt(cy + 14.0)} {_fmt(cx - flare_r)},{_fmt(cy)} Z" '
        f'fill="{WARM_CREAM}" opacity="{_fmt(0.88 * k)}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(cx)},{_fmt(cy - flare_r * 0.85)} Q{_fmt(cx + 14.0)},{_fmt(cy)} {_fmt(cx)},{_fmt(cy + flare_r * 0.85)} '
        f'Q{_fmt(cx - 14.0)},{_fmt(cy)} {_fmt(cx)},{_fmt(cy - flare_r * 0.85)} Z" '
        f'fill="{WARM_CREAM}" opacity="{_fmt(0.88 * k)}"/>'
    )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. WARM-CRAYON BATTLEFIELD BACKDROP (KURUKSHETRA / LANKA DUSK)
# ---------------------------------------------------------------------------


def _battlefield_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    pal_l: Dict[str, str],
    pal_r: Dict[str, str],
    uid: str,
    dusk_amount: float = 0.25,
    view: str = "side",
) -> Tuple[str, str]:
    """Return (defs_svg, backdrop_svg) with warm parchment-to-dusk sky & distant battlefield hills."""
    dusk = _clamp01(dusk_amount)
    vw = _norm_view(view)
    sky_top = DUSK_MAUVE if dusk > 0.55 else DUSK_OCHRE
    sky_mid = PARCHMENT_AGED if dusk > 0.55 else bg
    sky_bot = PARCHMENT_MAIN

    defs_svg = (
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}" stop-opacity="{_fmt(0.52 + 0.32 * dusk)}"/>'
        f'<stop offset="56%" stop-color="{sky_mid}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{sky_bot}" stop-opacity="1"/>'
        f"</linearGradient>"
        f'<radialGradient id="{uid}_glow_l" cx="22%" cy="42%" r="48%">'
        f'<stop offset="0%" stop-color="{pal_l["primary"]}" stop-opacity="{_fmt(0.24 + 0.14 * dusk)}"/>'
        f'<stop offset="100%" stop-color="{pal_l["primary"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{uid}_glow_r" cx="78%" cy="42%" r="48%">'
        f'<stop offset="0%" stop-color="{pal_r["primary"]}" stop-opacity="{_fmt(0.24 + 0.14 * dusk)}"/>'
        f'<stop offset="100%" stop-color="{pal_r["primary"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<clipPath id="{uid}_frame_clip">'
        f'<rect x="0" y="0" width="{w}" height="{h}"/>'
        f"</clipPath>"
    )

    hy = h * (0.72 if vw == "front" else (0.74 if vw == "3/4" else 0.76))
    parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_sky)"/>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_glow_l)"/>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_glow_r)"/>',
    ]

    # Stylized warm-crayon battle-dusk clouds
    cloud_col = DUSK_UMBER if dusk > 0.55 else SHADOW_PLUM
    cloud_op = 0.22 + 0.24 * dusk
    parts.append(
        f'<path d="M{_fmt(w * 0.04)},{_fmt(h * 0.22)} '
        f'Q{_fmt(w * 0.18)},{_fmt(h * 0.12)} {_fmt(w * 0.34)},{_fmt(h * 0.20)} '
        f'Q{_fmt(w * 0.50)},{_fmt(h * 0.09)} {_fmt(w * 0.68)},{_fmt(h * 0.19)} '
        f'Q{_fmt(w * 0.84)},{_fmt(h * 0.11)} {_fmt(w * 0.98)},{_fmt(h * 0.23)} '
        f'L{_fmt(w)},0 L0,0 Z" fill="{cloud_col}" opacity="{_fmt(cloud_op)}"/>'
    )

    # Distant muted terracotta hills + temple/chariot horizon silhouettes
    parts.append(
        f'<path d="M0,{_fmt(hy)} Q{_fmt(w * 0.20)},{_fmt(hy - h * 0.08)} {_fmt(w * 0.44)},{_fmt(hy - h * 0.02)} '
        f'Q{_fmt(w * 0.72)},{_fmt(hy - h * 0.10)} {_fmt(w)},{_fmt(hy - h * 0.01)} '
        f'L{_fmt(w)},{_fmt(h)} L0,{_fmt(h)} Z" '
        f'fill="{TERRACOTTA}" opacity="0.28"/>'
    )
    # Warm Kurukshetra/Lanka ground plane
    parts.append(
        f'<path d="M0,{_fmt(hy + h * 0.04)} Q{_fmt(w * 0.50)},{_fmt(hy + h * 0.01)} {_fmt(w)},{_fmt(hy + h * 0.05)} '
        f'L{_fmt(w)},{_fmt(h)} L0,{_fmt(h)} Z" '
        f'fill="{PARCHMENT_AGED}" stroke="{INK_EARTH}" stroke-width="2.0" opacity="0.92"/>'
    )
    # Subtle crayon horizon dust strokes
    for i in range(4):
        gy = hy + h * (0.09 + 0.04 * i)
        x0 = w * (0.06 + 0.05 * i)
        x1 = w * (0.94 - 0.06 * i)
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(gy)}" x2="{_fmt(x1)}" y2="{_fmt(gy + 4.0)}" '
            f'stroke="{INK_EARTH}" stroke-width="1.6" stroke-dasharray="28 16" opacity="0.24"/>'
        )
    return defs_svg, "".join(parts)


# ---------------------------------------------------------------------------
# 7. COMPOSABLE LAYER 1: BANA-CHHEDANA MID-AIR INTERCEPT & CUT
# ---------------------------------------------------------------------------


def render_arrow_intercept_cut(
    phase: float = 0.5,
    left_xy: Tuple[float, float] = (250.0, 340.0),
    right_xy: Tuple[float, float] = (1030.0, 340.0),
    clash_xy: Optional[Tuple[float, float]] = None,
    style: str = "solar_vs_asura",
    view: str = "side",
    scale: float = 1.0,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
) -> str:
    """Render the Bana-Chhedana mid-air arrow intercept FX layer (0.00-1.00)."""
    p = _clamp01(phase)
    vw = _norm_view(view)
    sc = max(0.35, _finite(scale, 1.0))
    left_a, right_a = _norm_style_pair(style)
    pal_l = ASTRA_PALETTES[left_a]
    pal_r = ASTRA_PALETTES[right_a]
    tag = _clean_uid(uid, "bic")

    lx, ly = _finite(left_xy[0], 250.0), _finite(left_xy[1], 340.0)
    rx, ry = _finite(right_xy[0], 1030.0), _finite(right_xy[1], 340.0)
    if clash_xy is None:
        cx = 0.5 * (lx + rx)
        cy = 0.5 * (ly + ry) - (26.0 * sc if vw != "front" else 12.0 * sc)
    else:
        cx, cy = _finite(clash_xy[0], 0.5 * (lx + rx)), _finite(clash_xy[1], 0.5 * (ly + ry))

    # Quadratic Bezier flight arcs from each bow wrist to the mid-air clash point
    arc_lift = (34.0 if vw == "side" else (48.0 if vw == "3/4" else 22.0)) * sc
    ctrl_l = (0.5 * (lx + cx), 0.5 * (ly + cy) - arc_lift)
    ctrl_r = (0.5 * (rx + cx), 0.5 * (ry + cy) - arc_lift)

    parts: List[str] = [f'<g id="{tag}_intercept_fx" class="bana-chhedana-fx">']

    # Phase 1 (0.00 - 0.38): Opposing arrows launch & streak inward along luminous flight ribbons
    # Phase 2 (0.38 - 0.62): Tip-to-tip collision, concentric shock-rings, starburst & 2-frame flash
    # Phase 3 (0.62 - 1.00): Severed halves spin apart with splinters & trailing ember sparks
    if p < 0.62:
        u_flight = _ease_out(p / 0.38) if p < 0.38 else 1.0
        # Bow-release air rings right after launch
        if p < 0.32:
            rel_u = _clamp01(p / 0.32)
            rr = (16.0 + 44.0 * _ease_out(rel_u)) * sc
            op = 0.80 * (1.0 - rel_u)
            for (bx, by, pal) in ((lx, ly, pal_l), (rx, ry, pal_r)):
                parts.append(
                    f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(rr * 0.42)}" ry="{_fmt(rr)}" '
                    f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(3.2 * sc)}" opacity="{_fmt(op)}"/>'
                )

        # Flight ribbons fade after impact
        rib_alpha = 0.86 if p < 0.38 else 0.86 * (1.0 - (p - 0.38) / 0.24)
        parts.append(_render_flight_ribbon((lx, ly), ctrl_l, (cx, cy), u_flight, pal_l, width_px=18.0 * sc, alpha=rib_alpha))
        parts.append(_render_flight_ribbon((rx, ry), ctrl_r, (cx, cy), u_flight, pal_r, width_px=18.0 * sc, alpha=rib_alpha))

    # Phase 2: Mid-air collision shock-rings & jagged starburst (behind colliding shafts for readability)
    if p >= 0.38:
        u_imp = _clamp01((p - 0.38) / 0.38)
        parts.append(_render_clash_impact_burst(cx, cy, u_imp, pal_l, pal_r, scale=sc * 1.05, view=vw))

    # Colliding hero arrows drawn ABOVE shock-rings so tip-to-tip Bana-Chhedana reads unmistakably
    if p < 0.56:
        u_flight = _ease_out(p / 0.38) if p < 0.38 else 1.0
        ax_l, ay_l = _quad_bezier((lx, ly), ctrl_l, (cx, cy), u_flight)
        ang_l = _quad_bezier_tan((lx, ly), ctrl_l, (cx, cy), u_flight)
        ax_r, ay_r = _quad_bezier((rx, ry), ctrl_r, (cx, cy), u_flight)
        ang_r = _quad_bezier_tan((rx, ry), ctrl_r, (cx, cy), u_flight)
        arr_sc = sc * (1.22 if vw == "front" else 1.12)
        arr_len = 166.0 * sc if vw != "front" else 132.0 * sc
        parts.append(
            _render_divine_arrow(
                ax_l, ay_l, ang_l, arr_len, pal_l,
                scale=arr_sc, alpha=1.0, head_kind="crescent", is_hero=True,
            )
        )
        parts.append(
            _render_divine_arrow(
                ax_r, ay_r, ang_r, arr_len, pal_r,
                scale=arr_sc, alpha=1.0, head_kind="broadhead", is_hero=True,
            )
        )
        # Crisp glowing contact spark right at the colliding arrowheads
        if p >= 0.38:
            parts.append(
                f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(11.0 * sc)}" '
                f'fill="{SOLAR_HALO}" stroke="{VERMILION_EMBER}" stroke-width="{_fmt(2.4 * sc)}"/>'
            )

    # 2-frame warm-ink sakuga impact flash pulse right at peak contact (p in 0.45 - 0.54)
    if 0.45 <= p <= 0.54:
        flash_k = (1.0 - abs(p - 0.495) / 0.045) * 0.78
        parts.append(_render_impact_flash_pulse(cx, cy, width, height, intensity=_clamp01(flash_k)))

    # Phase 3 (0.56 - 1.00): Cleanly severed arrow halves, golden splinters & ember sparks
    if p >= 0.56:
        u_sep = _clamp01((p - 0.56) / 0.44)
        parts.append(_render_severed_arrow_halves(cx, cy, u_sep, pal_l, pal_r, scale=sc, view=vw))

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 8. PUBLIC FRAME 1: arrow_intercept_cut_frame
# ---------------------------------------------------------------------------


def arrow_intercept_cut_frame(
    left_archer: str = "rama",
    right_archer: str = "ravana",
    phase: float = 0.5,
    view: str = "side",
    style: str = "solar_vs_asura",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_MAIN,
    uid: Optional[str] = None,
) -> str:
    """Render a full-frame Bana-Chhedana dual-archer mid-air arrow intercept scene SVG."""
    w = max(320, int(_finite(width, 1280)))
    h = max(200, int(_finite(height, 720)))
    p = _clamp01(phase)
    vw = _norm_view(view)
    bg_safe = _safe_bg(bg)
    tag = _clean_uid(uid, "aic")
    left_a, right_a = _norm_style_pair(style)
    pal_l = ASTRA_PALETTES[left_a]
    pal_r = ASTRA_PALETTES[right_a]

    sc_global = min(w / 1280.0, h / 720.0)
    # Build backdrop
    dusk_amt = 0.30 + (0.28 if 0.38 <= p <= 0.65 else 0.12)
    bg_defs, bg_svg = _battlefield_backdrop_svg(w, h, bg_safe, pal_l, pal_r, tag, dusk_amount=dusk_amt, view=vw)

    # Archer placement by view (safe margins so zero border clipping occurs)
    if vw == "3/4":
        lx_char, ly_char, l_sc = w * 0.19, h * 0.62, 0.36 * sc_global
        rx_char, ry_char, r_sc = w * 0.81, h * 0.54, 0.30 * sc_global
        clash_xy = (w * 0.51, h * 0.42)
    elif vw == "front":
        lx_char, ly_char, l_sc = w * 0.21, h * 0.61, 0.34 * sc_global
        rx_char, ry_char, r_sc = w * 0.79, h * 0.61, 0.34 * sc_global
        clash_xy = (w * 0.50, h * 0.43)
    else:  # side
        lx_char, ly_char, l_sc = w * 0.18, h * 0.60, 0.35 * sc_global
        rx_char, ry_char, r_sc = w * 0.82, h * 0.60, 0.35 * sc_global
        clash_xy = (w * 0.50, h * 0.41)

    # Subtle recoil pushback in Phase 3 (0.62-1.00)
    recoil_px = (18.0 * _ease_out((p - 0.62) / 0.38) * sc_global) if p >= 0.62 else 0.0
    lx_char -= recoil_px
    rx_char += recoil_px

    char_l = _build_duel_archer(left_archer, facing=1, phase=p, uid=f"{tag}_al", view=vw, mode="intercept")
    char_r = _build_duel_archer(right_archer, facing=-1, phase=p, uid=f"{tag}_ar", view=vw, mode="intercept")

    fb_reach = (78.0 if vw == "front" else 128.0) * sc_global
    fb_l = (lx_char + fb_reach, ly_char + 20.0 * sc_global)
    fb_r = (rx_char - fb_reach, ry_char + 20.0 * sc_global)
    wrist_l = _archer_wrist_screen(char_l, lx_char, ly_char, l_sc, 1, vw, fb_l)
    wrist_r = _archer_wrist_screen(char_r, rx_char, ry_char, r_sc, -1, vw, fb_r)

    draw_u = (1.0 - p / 0.22) if p < 0.22 else 0.0
    bow_l = _render_duel_bow(
        wrist_l[0], wrist_l[1], sc=sc_global * (0.95 if vw != "3/4" else 1.0),
        facing=1, pal=pal_l, view=vw, draw_u=draw_u, tilt_deg=(-8.0 if vw == "3/4" else -4.0),
    )
    bow_r = _render_duel_bow(
        wrist_r[0], wrist_r[1], sc=sc_global * (0.95 if vw != "3/4" else 0.86),
        facing=-1, pal=pal_r, view=vw, draw_u=draw_u, tilt_deg=(10.0 if vw == "3/4" else 4.0),
    )

    # Ground contact cast shadows
    sh_l = (
        f'<ellipse cx="{_fmt(lx_char)}" cy="{_fmt(ly_char + 178.0 * l_sc)}" '
        f'rx="{_fmt(74.0 * sc_global)}" ry="{_fmt(15.0 * sc_global)}" fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )
    sh_r = (
        f'<ellipse cx="{_fmt(rx_char)}" cy="{_fmt(ry_char + 178.0 * r_sc)}" '
        f'rx="{_fmt(74.0 * sc_global)}" ry="{_fmt(15.0 * sc_global)}" fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )

    fx_svg = render_arrow_intercept_cut(
        phase=p,
        left_xy=wrist_l,
        right_xy=wrist_r,
        clash_xy=clash_xy,
        style=style,
        view=vw,
        scale=sc_global,
        width=w,
        height=h,
        uid=tag,
    )

    # Assemble <defs> with crayon_human.DEFS + backdrop defs (deduped IDs)
    used_ids: set = set()
    ch_defs = _dedupe_defs_ids(_get_crayon_human_defs(), used_ids)
    bg_defs_clean = _dedupe_defs_ids(bg_defs, used_ids)

    svg_l = _place_character_safe(char_l, lx_char, ly_char, l_sc)
    svg_r = _place_character_safe(char_r, rx_char, ry_char, r_sc)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">'
        f"<defs>{ch_defs}{bg_defs_clean}</defs>"
        f'<g clip-path="url(#{tag}_frame_clip)">'
        f"{bg_svg}"
        f"{sh_l}{sh_r}"
        f'<g class="left-archer">{svg_l}{bow_l}</g>'
        f'<g class="right-archer">{svg_r}{bow_r}</g>'
        f"{fx_svg}"
        f"</g>"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 9. COMPOSABLE LAYER 2: SHARAJALA ("NET OF ARROWS") VOLLEY COLLISION
# ---------------------------------------------------------------------------


def _render_vortex_collision_wall(
    cx: float,
    cy: float,
    wall_h: float,
    p: float,
    pal_l: Dict[str, str],
    pal_r: Dict[str, str],
    sc: float,
    view: str,
) -> str:
    """Crackling mid-sky Sharajala vortex wall where two elemental arrow canopies collide."""
    u = _clamp01((p - 0.16) / 0.84)
    if u <= 0.01:
        return ""
    vw = _norm_view(view)
    intensity = _ease_out(min(1.0, u * 1.4))
    tilt = -12.0 if vw == "3/4" else 0.0
    rx_outer = (88.0 if vw == "front" else 56.0) * sc * intensity
    ry_outer = wall_h * 0.52 * intensity

    parts: List[str] = [
        f'<g class="sharajala-vortex-wall" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(tilt)})">'
    ]

    # Swirling elemental clash aura halos (left side vs right side)
    parts.append(
        f'<ellipse cx="{_fmt(-16.0 * sc)}" cy="0" rx="{_fmt(rx_outer * 1.25)}" ry="{_fmt(ry_outer * 1.05)}" '
        f'fill="{pal_l["primary"]}" opacity="{_fmt(0.28 * intensity)}"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(16.0 * sc)}" cy="0" rx="{_fmt(rx_outer * 1.25)}" ry="{_fmt(ry_outer * 1.05)}" '
        f'fill="{pal_r["primary"]}" opacity="{_fmt(0.28 * intensity)}"/>'
    )

    # Interlocking vortex spiral arcs
    for k in range(5):
        frac = (k - 2) * 0.38
        vy = frac * ry_outer
        vr = (26.0 + 18.0 * (1.0 - abs(frac) * 0.5)) * sc * intensity
        spin = p * 180.0 + k * 52.0
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(vy)}" rx="{_fmt(vr * 0.62)}" ry="{_fmt(vr)}" '
            f'transform="rotate({_fmt(spin * 0.25)} 0 {_fmt(vy)})" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="{_fmt(3.8 * sc)}" opacity="0.45"/>'
        )
        col = pal_l["secondary"] if k % 2 == 0 else pal_r["secondary"]
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(vy)}" rx="{_fmt(vr * 0.56)}" ry="{_fmt(vr * 0.92)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(2.8 * sc)}" '
            f'stroke-dasharray="14 8" opacity="0.86"/>'
        )

    # Central crackling warm-gold & parchment collision seam
    seam_pts: List[str] = []
    segs = 12
    for i in range(segs + 1):
        f = (i / float(segs)) * 2.0 - 1.0
        sy = f * ry_outer * 0.96
        sx = math.sin(i * 2.4 + p * 18.0) * (14.0 * sc * (1.0 - 0.35 * abs(f)))
        seam_pts.append(f"{_fmt(sx)},{_fmt(sy)}")
    parts.append(
        f'<polyline points="{" ".join(seam_pts)}" fill="none" stroke="{INK_PLUM}" '
        f'stroke-width="{_fmt(8.0 * sc)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.62"/>'
    )
    parts.append(
        f'<polyline points="{" ".join(seam_pts)}" fill="none" stroke="{BRIGHT_GOLD}" '
        f'stroke-width="{_fmt(4.6 * sc)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
    )
    parts.append(
        f'<polyline points="{" ".join(seam_pts)}" fill="none" stroke="{SOLAR_HALO}" '
        f'stroke-width="{_fmt(2.0 * sc)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Mini collision starbursts & sparks along the Sharajala wall
    for i in range(7):
        by = ((i / 6.0) - 0.5) * ry_outer * 1.65
        bx = (_hash01(i, 307) - 0.5) * 32.0 * sc
        pulse = 0.65 + 0.45 * math.sin(p * 14.0 + i * 1.9)
        sr = (18.0 + 14.0 * _hash01(i, 311)) * sc * intensity * pulse
        sp = _starburst_path(bx, by, sr, sr * 0.38, points=8, rot_deg=p * 60.0 + i * 25.0, seed=313 + i)
        col = pal_l["spark"] if i % 2 == 0 else pal_r["spark"]
        parts.append(
            f'<path d="{sp}" fill="{col}" stroke="{INK_PLUM}" stroke-width="1.2" opacity="0.90"/>'
        )

    # Elemental foam/ember particles spraying outward from the collision seam
    for i in range(18):
        fy = ((_hash01(i, 401) - 0.5) * 1.9) * ry_outer
        side_dir = -1.0 if i % 2 == 0 else 1.0
        fx = side_dir * (18.0 + 78.0 * _hash01(i, 409)) * sc * intensity
        r_dot = (2.6 + 2.8 * _hash01(i, 419)) * sc
        col = pal_l["core"] if side_dir < 0 else pal_r["primary"]
        parts.append(
            f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy)}" r="{_fmt(r_dot)}" '
            f'fill="{col}" stroke="{INK_INDIGO}" stroke-width="0.9" opacity="0.86"/>'
        )

    # Interlocking criss-cross arrow shafts woven inside the Sharajala wall
    for i in range(6):
        sy = ((i / 5.0) - 0.5) * ry_outer * 1.48
        ang_l = -18.0 + (i % 3) * 14.0
        ang_r = 198.0 - (i % 3) * 14.0
        sx_off = (_hash01(i, 457) - 0.5) * 18.0 * sc
        parts.append(
            _render_divine_arrow(
                sx_off + 14.0 * sc, sy, ang_l, 74.0 * sc, pal_l,
                scale=sc * 0.66, alpha=0.88 * intensity, head_kind="broadhead",
            )
        )
        parts.append(
            _render_divine_arrow(
                sx_off - 14.0 * sc, sy + 6.0 * sc, ang_r, 74.0 * sc, pal_r,
                scale=sc * 0.66, alpha=0.88 * intensity, head_kind="broadhead",
            )
        )

    parts.append("</g>")
    return "".join(parts)


def render_sharajala_volley_clash(
    phase: float = 0.5,
    left_xy: Tuple[float, float] = (230.0, 390.0),
    right_xy: Tuple[float, float] = (1050.0, 330.0),
    left_astra: str = "varunastra",
    right_astra: str = "agneyastra",
    view: str = "3/4",
    scale: float = 1.0,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
) -> str:
    """Render two opposing Sharajala elemental arrow canopies colliding mid-sky."""
    p = _clamp01(phase)
    vw = _norm_view(view)
    sc = max(0.35, _finite(scale, 1.0))
    la = _norm_astra(left_astra, "varunastra")
    ra = _norm_astra(right_astra, "agneyastra")
    pal_l = ASTRA_PALETTES[la]
    pal_r = ASTRA_PALETTES[ra]
    tag = _clean_uid(uid, "sjl")

    lx, ly = _finite(left_xy[0], 230.0), _finite(left_xy[1], 390.0)
    rx, ry = _finite(right_xy[0], 1050.0), _finite(right_xy[1], 330.0)
    cx = 0.5 * (lx + rx)
    cy = min(ly, ry) - 55.0 * sc
    wall_h = (310.0 if vw != "front" else 340.0) * sc

    parts: List[str] = [f'<g id="{tag}_sharajala_fx" class="sharajala-volley-clash">']

    # Background canopy weave lines (the "Net of Arrows" / Sharajala lattice darkening the sky)
    net_alpha = _clamp01(p * 1.4) * 0.52
    if net_alpha > 0.03:
        parts.append(f'<g class="sharajala-canopy-net" opacity="{_fmt(net_alpha)}">')
        for i in range(11):
            frac = i / 10.0
            ty = cy - wall_h * 0.56 + frac * wall_h * 1.08
            # Left lattice arc
            c_lx = _lerp(lx, cx, 0.52)
            c_ly = min(ly, ty) - (75.0 + 35.0 * (1.0 - frac)) * sc
            parts.append(
                f'<path d="M{_fmt(lx)},{_fmt(ly)} Q{_fmt(c_lx)},{_fmt(c_ly)} {_fmt(cx + 18.0 * sc)},{_fmt(ty)}" '
                f'fill="none" stroke="{pal_l["ribbon"]}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.65"/>'
            )
            # Right lattice arc
            c_rx = _lerp(rx, cx, 0.52)
            c_ry = min(ry, ty) - (75.0 + 35.0 * (1.0 - frac)) * sc
            parts.append(
                f'<path d="M{_fmt(rx)},{_fmt(ry)} Q{_fmt(c_rx)},{_fmt(c_ry)} {_fmt(cx - 18.0 * sc)},{_fmt(ty)}" '
                f'fill="none" stroke="{pal_r["ribbon"]}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.65"/>'
            )
        parts.append("</g>")

    # 13 staggered arrows per side (26 total) flying along arched canopies into the central vortex wall
    n_per_side = 13
    for side_idx, (ox, oy, pal, side_sign) in enumerate(((lx, ly, pal_l, 1), (rx, ry, pal_r, -1))):
        for i in range(n_per_side):
            rank = i / float(n_per_side - 1)
            # Spread target vertically along the mid-sky collision wall
            target_y = cy + (rank - 0.5) * wall_h * 0.98
            target_x = cx + side_sign * (8.0 + 26.0 * (_hash01(i + side_idx * 31, 503) - 0.5)) * sc
            loft = (54.0 + 82.0 * (1.0 - abs(rank - 0.42))) * sc
            ctrl = (0.5 * (ox + target_x), min(oy, target_y) - loft)

            # Staggered echelon progress along the arc so volley looks continuous & alive
            stagger = (i % 4) * 0.08 + _hash01(i, 521 + side_idx * 7) * 0.06
            u_raw = (p * 1.28 - stagger * 0.55)
            if u_raw < 0.03:
                continue
            # Arrows arriving at the vortex wall recycle/re-echelon smoothly
            u = min(1.0, u_raw) if u_raw <= 1.0 else (0.28 + ((u_raw - 1.0) * 0.72) % 0.72)
            ax, ay = _quad_bezier((ox, oy), ctrl, (target_x, target_y), u)
            ang = _quad_bezier_tan((ox, oy), ctrl, (target_x, target_y), u)

            # 2.5D depth scaling in 3/4 view (left foreground slightly larger, right midground slightly smaller)
            if vw == "3/4":
                depth_sc = _lerp(1.08, 0.88, u) if side_sign > 0 else _lerp(0.80, 0.94, u)
            elif vw == "front":
                depth_sc = _lerp(0.75, 1.12, u)
            else:
                depth_sc = 0.88 + 0.14 * _hash01(i, 541)

            arr_sc = sc * depth_sc * 0.78
            arr_len = (98.0 + 28.0 * _hash01(i, 547)) * arr_sc
            # Ribbon for every 2nd arrow to keep SVG crisp and readable
            if i % 2 == 0:
                parts.append(
                    _render_flight_ribbon(
                        (ox, oy), ctrl, (target_x, target_y), u, pal,
                        width_px=9.5 * arr_sc, alpha=0.58,
                    )
                )
            parts.append(
                _render_divine_arrow(
                    ax, ay, ang, arr_len, pal,
                    scale=arr_sc, alpha=0.96,
                    head_kind="crescent" if (i % 4 == 0) else "broadhead",
                    is_hero=(i == n_per_side // 2),
                )
            )

    # Central crackling Sharajala collision vortex wall
    parts.append(_render_vortex_collision_wall(cx, cy, wall_h, p, pal_l, pal_r, sc, vw))

    # Brief warm-ink flash pulse at peak Sharajala clash (p in 0.46 - 0.54)
    if 0.46 <= p <= 0.54:
        fk = (1.0 - abs(p - 0.50) / 0.04) * 0.68
        parts.append(_render_impact_flash_pulse(cx, cy, width, height, intensity=_clamp01(fk)))

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 10. PUBLIC FRAME 2: sharajala_volley_clash_frame
# ---------------------------------------------------------------------------


def sharajala_volley_clash_frame(
    left_archer: str = "arjuna",
    right_archer: str = "karna",
    phase: float = 0.5,
    view: str = "3/4",
    left_astra: str = "varunastra",
    right_astra: str = "agneyastra",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_MAIN,
    uid: Optional[str] = None,
) -> str:
    """Render a full-frame Sharajala ('Net of Arrows') opposing Astra storm duel SVG."""
    w = max(320, int(_finite(width, 1280)))
    h = max(200, int(_finite(height, 720)))
    p = _clamp01(phase)
    vw = _norm_view(view)
    bg_safe = _safe_bg(bg)
    tag = _clean_uid(uid, "svc")
    la = _norm_astra(left_astra, "varunastra")
    ra = _norm_astra(right_astra, "agneyastra")
    pal_l = ASTRA_PALETTES[la]
    pal_r = ASTRA_PALETTES[ra]

    sc_global = min(w / 1280.0, h / 720.0)
    # Darkening battle-dusk atmosphere intensifies as the Sharajala canopy fills the sky
    dusk_amt = 0.48 + 0.36 * _ease_out(p)
    bg_defs, bg_svg = _battlefield_backdrop_svg(w, h, bg_safe, pal_l, pal_r, tag, dusk_amount=dusk_amt, view=vw)

    if vw == "3/4":
        lx_char, ly_char, l_sc = w * 0.18, h * 0.65, 0.36 * sc_global
        rx_char, ry_char, r_sc = w * 0.82, h * 0.56, 0.29 * sc_global
    elif vw == "front":
        lx_char, ly_char, l_sc = w * 0.20, h * 0.64, 0.33 * sc_global
        rx_char, ry_char, r_sc = w * 0.80, h * 0.64, 0.33 * sc_global
    else:  # side
        lx_char, ly_char, l_sc = w * 0.17, h * 0.63, 0.34 * sc_global
        rx_char, ry_char, r_sc = w * 0.83, h * 0.63, 0.34 * sc_global

    char_l = _build_duel_archer(left_archer, facing=1, phase=p, uid=f"{tag}_al", view=vw, mode="sharajala")
    char_r = _build_duel_archer(right_archer, facing=-1, phase=p, uid=f"{tag}_ar", view=vw, mode="sharajala")

    fb_reach = (76.0 if vw == "front" else 124.0) * sc_global
    fb_l = (lx_char + fb_reach, ly_char + 18.0 * sc_global)
    fb_r = (rx_char - fb_reach, ry_char + 14.0 * sc_global)
    wrist_l = _archer_wrist_screen(char_l, lx_char, ly_char, l_sc, 1, vw, fb_l)
    wrist_r = _archer_wrist_screen(char_r, rx_char, ry_char, r_sc, -1, vw, fb_r)

    draw_pulse = 0.35 * (0.5 + 0.5 * math.sin(p * math.pi * 4.0))
    bow_l = _render_duel_bow(
        wrist_l[0], wrist_l[1], sc=sc_global * 0.96, facing=1, pal=pal_l,
        view=vw, draw_u=draw_pulse, tilt_deg=-18.0,
    )
    bow_r = _render_duel_bow(
        wrist_r[0], wrist_r[1], sc=sc_global * (0.84 if vw == "3/4" else 0.96), facing=-1, pal=pal_r,
        view=vw, draw_u=draw_pulse, tilt_deg=18.0,
    )

    sh_l = (
        f'<ellipse cx="{_fmt(lx_char)}" cy="{_fmt(ly_char + 178.0 * l_sc)}" '
        f'rx="{_fmt(74.0 * sc_global)}" ry="{_fmt(15.0 * sc_global)}" fill="{SHADOW_PLUM}" opacity="0.30"/>'
    )
    sh_r = (
        f'<ellipse cx="{_fmt(rx_char)}" cy="{_fmt(ry_char + 178.0 * r_sc)}" '
        f'rx="{_fmt(74.0 * sc_global)}" ry="{_fmt(15.0 * sc_global)}" fill="{SHADOW_PLUM}" opacity="0.30"/>'
    )

    fx_svg = render_sharajala_volley_clash(
        phase=p,
        left_xy=wrist_l,
        right_xy=wrist_r,
        left_astra=la,
        right_astra=ra,
        view=vw,
        scale=sc_global,
        width=w,
        height=h,
        uid=tag,
    )

    used_ids: set = set()
    ch_defs = _dedupe_defs_ids(_get_crayon_human_defs(), used_ids)
    bg_defs_clean = _dedupe_defs_ids(bg_defs, used_ids)

    svg_l = _place_character_safe(char_l, lx_char, ly_char, l_sc)
    svg_r = _place_character_safe(char_r, rx_char, ry_char, r_sc)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">'
        f"<defs>{ch_defs}{bg_defs_clean}</defs>"
        f'<g clip-path="url(#{tag}_frame_clip)">'
        f"{bg_svg}"
        f"{sh_l}{sh_r}"
        f'<g class="left-archer">{svg_l}{bow_l}</g>'
        f'<g class="right-archer">{svg_r}{bow_r}</g>'
        f"{fx_svg}"
        f"</g>"
        f"</svg>"
    )
