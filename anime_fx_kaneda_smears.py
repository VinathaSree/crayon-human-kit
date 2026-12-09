"""anime_fx_kaneda_smears.py — Researched Kaneda Light-Trail Ribbons, Studio Trigger
Multi-Echo Smear Arcs & Wano Warm-Ink Sakuga Impact-Frame Module.

Production SVG visual effects module for Kit v46.0.0 adapting three iconic sakuga
anime animation techniques authentically into the warm grainy Shin-chan / Indian
storybook crayon palette:

1. **Akira / Kaneda Curved Perspective Light-Trail Ribbons**
   (`render_kaneda_light_ribbon_svg`):
   Multi-band tapering glowing ribbons with parallax perspective foreshortening,
   trailing spark diamonds, crayon grain hatch wisps, and warm-gold / vermilion /
   ivory luminance cores — tailored for spinning Sudarshana Chakra, Pushpaka
   Vimana, Garuda swoops, and celestial Astra trajectories across `side`, `3/4`,
   and `front` views.

2. **Studio Trigger / Mob Psycho Multi-Echo Weapon Smear Arcs**
   (`render_multi_echo_smear_svg`):
   Sweeping crescent motion-blur fans with 3-5 staggered ghostly weapon/limb
   afterimages, dry-brush speed-cut streaks, calligraphic outer smear teeth,
   and explosive tip-spark bursts across `side`, `3/4`, and `front` views.

3. **Wano / Sakuga High-Contrast Warm-Ink Impact Flash Frames**
   (`render_warm_ink_impact_cut_svg`):
   Dramatic 2-tone graphic impact-frame cut anchored on deep warm sepia-ink
   (`#1f140d`) and blazing parchment ivory (`#faf2dc`) plus solar-gold
   (`#e89c30`) radial fracture shards — zero pure black, zero pure white,
   zero neon RGB, and zero cold cyan.

4. **Unified Standalone Frame API** (`kaneda_smear_impact_frame`):
   Supports modes `"kaneda_chakra_trail"`, `"trigger_weapon_smear"`,
   `"warm_ink_impact_cut"`, and `"astra_ribbon_barrage"` across all canons
   and views (`side`, `3/4`, `front`) with full NaN/Inf safety, zero duplicate
   SVG IDs, and strict viewport clipping.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

__version__ = "85.0.0"

__all__ = [
    "__version__",
    "KANEDA_MODES",
    "CANON_PALETTES",
    "VALID_VIEWS",
    "USAGE_NOTES",
    "render_kaneda_light_ribbon_svg",
    "render_multi_echo_smear_svg",
    "render_warm_ink_impact_cut_svg",
    "kaneda_smear_impact_frame",
]

# ---------------------------------------------------------------------------
# Auto-unique SVG ID generator (guarantees zero duplicate IDs across frames)
# ---------------------------------------------------------------------------

_UID_SEQ = itertools.count(1)


def _make_uid(uid: Optional[str], prefix: str = "ksi") -> str:
    seq = next(_UID_SEQ)
    if uid is None or not str(uid).strip():
        return f"{prefix}_{seq}"
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"{prefix}_{cleaned}"
    return f"{cleaned}_{seq}"


# ---------------------------------------------------------------------------
# Strict NaN / Inf / Type Sanitization Utilities
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _safe_int(val: Any, default: int = 0, lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    f = _safe_float(val, float(default))
    iv = int(round(f))
    if lo is not None and iv < lo:
        iv = lo
    if hi is not None and iv > hi:
        iv = hi
    return iv


def _safe_phase(phase: Any) -> float:
    f = _safe_float(phase, 0.5)
    if f < 0.0:
        f = f % 1.0
    elif f > 1.0:
        f = f % 1.0
    return max(0.0, min(1.0, f))


def _norm_view(view: Any) -> str:
    s = str(view or "side").strip().lower().replace("_", "/")
    if s in ("front", "frontal", "f"):
        return "front"
    if s in ("3/4", "three_quarter", "three-quarter", "3q", "quarter"):
        return "3/4"
    return "side"


def _fmt(val: float) -> str:
    v = _safe_float(val, 0.0)
    return f"{v:.2f}"


def _safe_hex(col: Any, default: str = "#f4ead6") -> str:
    if not isinstance(col, str):
        return default
    s = col.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        low = s.lower()
        if low == "#" + "0" * 6:
            return "#1f140d"
        if low == "#" + "f" * 6:
            return "#faf2dc"
        return low
    return default


# ---------------------------------------------------------------------------
# Canonical Warm Grainy Shin-chan Crayon Palette (100% strict compliance)
# ---------------------------------------------------------------------------

SEPIA_INK = "#1f140d"         # Deep warm sepia-ink for Wano impact frames
WARM_INK = "#2a1d14"          # Primary warm umber-sepia contour ink
INDIGO_INK = "#2a1f45"        # Warm indigo crayon outline ink
PLUM_SHADOW = "#4a334e"       # Warm plum-violet cast shadow
PARCHMENT_IVORY = "#faf2dc"   # High-contrast warm parchment ivory flash
CREAM_CORE = "#fff6de"        # Incandescent warm cream luminance core
PARCHMENT_BG = "#f4ead6"      # Standard warm storybook parchment canvas
PARCHMENT_MID = "#e9d8b8"     # Warm parchment shading tone
SOLAR_GOLD = "#e89c30"        # Rich solar-gold fracture & energy core
GOLD_BRIGHT = "#f4cf6a"       # Bright saffron-gold highlight
GOLD_DEEP = "#b86b1e"         # Deep antique ochre-gold
VERMILION = "#c84228"         # Classic Indian vermilion / kumkum red
VERMILION_LIGHT = "#e06a3b"   # Warm flame-orange vermilion
CRIMSON_DEEP = "#8c261c"      # Deep lac crimson
SAFFRON = "#e2842a"           # Sacred saffron-amber
TERRACOTTA = "#b55233"        # Warm earthy terracotta
WARM_SLATE = "#4e5c6b"        # Warmed muted slate-blue (outside cold cyan)
ROYAL_INDIGO = "#3c3266"      # Royal warm indigo for Vishnu / Shiva accents
LOTUS_ROSE = "#cc5a66"        # Warm lotus-rose for Devi / Shakti accents
OCHRE_DUST = "#c99a56"        # Warm ochre dry-brush streak tone

VALID_VIEWS: Tuple[str, ...] = ("side", "3/4", "front")

KANEDA_MODES: Tuple[str, ...] = (
    "kaneda_chakra_trail",
    "trigger_weapon_smear",
    "warm_ink_impact_cut",
    "astra_ribbon_barrage",
)

CANON_PALETTES: Dict[str, Dict[str, str]] = {
    "vishnu": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": SOLAR_GOLD,
        "edge": VERMILION,
        "ghost": ROYAL_INDIGO,
        "ink": WARM_INK,
        "weapon": "chakra",
    },
    "krishna": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": SOLAR_GOLD,
        "edge": ROYAL_INDIGO,
        "ghost": WARM_SLATE,
        "ink": INDIGO_INK,
        "weapon": "chakra",
    },
    "shiva": {
        "core": PARCHMENT_IVORY,
        "mid": GOLD_BRIGHT,
        "outer": VERMILION_LIGHT,
        "edge": CRIMSON_DEEP,
        "ghost": ROYAL_INDIGO,
        "ink": SEPIA_INK,
        "weapon": "trishula",
    },
    "durga": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": VERMILION,
        "edge": CRIMSON_DEEP,
        "ghost": LOTUS_ROSE,
        "ink": WARM_INK,
        "weapon": "khadga",
    },
    "kali": {
        "core": PARCHMENT_IVORY,
        "mid": VERMILION_LIGHT,
        "outer": CRIMSON_DEEP,
        "edge": PLUM_SHADOW,
        "ghost": ROYAL_INDIGO,
        "ink": SEPIA_INK,
        "weapon": "khadga",
    },
    "rama": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": SAFFRON,
        "edge": VERMILION,
        "ghost": GOLD_DEEP,
        "ink": WARM_INK,
        "weapon": "arrow",
    },
    "hanuman": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": SAFFRON,
        "edge": VERMILION,
        "ghost": TERRACOTTA,
        "ink": WARM_INK,
        "weapon": "gada",
    },
    "indra": {
        "core": CREAM_CORE,
        "mid": GOLD_BRIGHT,
        "outer": SOLAR_GOLD,
        "edge": ROYAL_INDIGO,
        "ghost": WARM_SLATE,
        "ink": INDIGO_INK,
        "weapon": "vajra",
    },
    "asura": {
        "core": PARCHMENT_IVORY,
        "mid": VERMILION_LIGHT,
        "outer": CRIMSON_DEEP,
        "edge": PLUM_SHADOW,
        "ghost": SEPIA_INK,
        "ink": SEPIA_INK,
        "weapon": "gada",
    },
}


def _get_canon_palette(canon: Any) -> Dict[str, str]:
    key = str(canon or "vishnu").strip().lower()
    return CANON_PALETTES.get(key, CANON_PALETTES["vishnu"])


# ---------------------------------------------------------------------------
# USAGE_NOTES (Director & Narration Beat Integration Metadata)
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_kaneda_smears.py",
    "version": __version__,
    "when_to_use": [
        "High-speed Sudarshana Chakra throws, Garuda/Pushpaka Vimana aerial swoops, and celestial Astra trajectories needing iconic Akira/Kaneda curved perspective light-trail ribbons.",
        "Explosive melee swings (Trishula, Gada, Khadga, Chakra close-quarters cleave) needing Studio Trigger / Mob Psycho multi-echo smear arcs with 3-5 ghostly afterimages and dry-brush speed-cut streaks.",
        "Peak climax collision frames (1-3 frame sakuga hit-stop punches) needing Wano-style 2-tone warm sepia-ink (#1f140d) vs. parchment-ivory (#faf2dc) + solar-gold (#e89c30) fracture impact cuts.",
        "Multi-weapon divine volley climaxes (Brahmastra / Narayanastra / Agneyastra barrages) combining crossing Kaneda perspective ribbons with mid-air ricochet smear flashes.",
    ],
    "avoid_when": [
        "Calm devotional dialogue, quiet forest/ashram establishing shots, or tender emotional close-ups where high-velocity sakuga motion energy would disrupt stillness.",
        "Slow meditative chanting or subtle living-idle breathing beats (use `living_idle_engine.py` or `anime_fx_divine.py` gentle halos instead).",
        "Long sustained holds (> 6 consecutive frames) on `warm_ink_impact_cut` — impact frames work best as punchy 2-4 frame hit-stop flashes or rhythmic beat transitions.",
    ],
    "narration_beats": {
        "kaneda_chakra_trail": "Release / launch beat — 'Narayana unleashed the blazing Sudarshana Chakra across the heavens!'",
        "trigger_weapon_smear": "Strike / cleave beat — 'With a single thunderous sweep, the divine weapon tore through the darkness!'",
        "warm_ink_impact_cut": "Climax collision / hit-stop beat — 'And in that blinding instant, heaven and earth trembled at the clash!'",
        "astra_ribbon_barrage": "Escalation / volley beat — 'Hundreds of radiant celestial Astras streaked across the battlefield like falling suns!'",
    },
    "recommended_views": {
        "side": "Best for left-to-right projectile travel, sweeping horizontal Kaneda S-curves, and wide Trigger sword/mace cleaves.",
        "3/4": "Best for heroic depth foreshortening, dramatic perspective swoops coming toward camera, and diagonal astra barrages.",
        "front": "Best for POV incoming Sudarshana Chakra corkscrews, dead-center Wano camera-shattering impact cuts, and symmetrical divine barrages.",
    },
    "recommended_sfx": {
        "kaneda_chakra_trail": ["astra_charge_hum", "blade_slash_whoosh", "weapon_summon_shimmer"],
        "trigger_weapon_smear": ["blade_slash_whoosh", "kick_whoosh_impact", "vajra_lightning_crack"],
        "warm_ink_impact_cut": ["impact_thunder_thump", "vajra_lightning_crack", "weapon_shatter_crack"],
        "astra_ribbon_barrage": ["arrow_multiply_swarm", "fire_whoosh_ignite", "shankha_conch_blow"],
    },
}


# ---------------------------------------------------------------------------
# Geometry & Curve Math Helpers
# ---------------------------------------------------------------------------

def _cubic_pt(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    u = 1.0 - t
    u2 = u * u
    u3 = u2 * u
    t2 = t * t
    t3 = t2 * t
    x = u3 * p0[0] + 3.0 * u2 * t * p1[0] + 3.0 * u * t2 * p2[0] + t3 * p3[0]
    y = u3 * p0[1] + 3.0 * u2 * t * p1[1] + 3.0 * u * t2 * p2[1] + t3 * p3[1]
    return (x, y)


def _cubic_tan(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    u = 1.0 - t
    dx = (
        3.0 * u * u * (p1[0] - p0[0])
        + 6.0 * u * t * (p2[0] - p1[0])
        + 3.0 * t * t * (p3[0] - p2[0])
    )
    dy = (
        3.0 * u * u * (p1[1] - p0[1])
        + 6.0 * u * t * (p2[1] - p1[1])
        + 3.0 * t * t * (p3[1] - p2[1])
    )
    mag = math.hypot(dx, dy)
    if mag < 1e-6:
        return (1.0, 0.0)
    return (dx / mag, dy / mag)


def _hash_noise(i: int, seed: int = 23) -> float:
    x = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return (x - math.floor(x)) * 2.0 - 1.0


def _boil_step(phase: float, hz: float = 12.0) -> int:
    return int(math.floor(_safe_phase(phase) * hz + 1e-9))


def _clamp_pt(x: float, y: float, w: float, h: float, margin: float = 24.0) -> Tuple[float, float]:
    m = max(4.0, min(margin, w * 0.14, h * 0.14))
    return (max(m, min(w - m, x)), max(m, min(h - m, y)))


def _ribbon_polygon_path(
    pts: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    tooth_amp: float = 0.0,
    tooth_seed: int = 19,
) -> str:
    """Build a closed smooth quadratic-Bezier tapered ribbon SVG path with optional dry-brush tooth."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i, ((x, y), (nx, ny), hw) in enumerate(zip(pts, normals, half_widths)):
        t = i / float(max(1, n - 1))
        edge_env = math.sin(math.pi * t)
        j_l = tooth_amp * edge_env * _hash_noise(i * 3 + 1, tooth_seed) if tooth_amp > 0.0 else 0.0
        j_r = tooth_amp * edge_env * _hash_noise(i * 3 + 2, tooth_seed + 11) if tooth_amp > 0.0 else 0.0
        hw_l = max(0.25, hw + j_l)
        hw_r = max(0.25, hw + j_r)
        left_pts.append((x + nx * hw_l, y + ny * hw_l))
        right_pts.append((x - nx * hw_r, y - ny * hw_r))

    parts = [f"M {_fmt(left_pts[0][0])},{_fmt(left_pts[0][1])}"]
    for i in range(1, n - 1):
        mx = 0.5 * (left_pts[i][0] + left_pts[i + 1][0])
        my = 0.5 * (left_pts[i][1] + left_pts[i + 1][1])
        parts.append(f"Q {_fmt(left_pts[i][0])},{_fmt(left_pts[i][1])} {_fmt(mx)},{_fmt(my)}")
    parts.append(f"L {_fmt(left_pts[-1][0])},{_fmt(left_pts[-1][1])}")
    parts.append(f"L {_fmt(right_pts[-1][0])},{_fmt(right_pts[-1][1])}")
    for i in range(n - 2, 0, -1):
        mx = 0.5 * (right_pts[i][0] + right_pts[i - 1][0])
        my = 0.5 * (right_pts[i][1] + right_pts[i - 1][1])
        parts.append(f"Q {_fmt(right_pts[i][0])},{_fmt(right_pts[i][1])} {_fmt(mx)},{_fmt(my)}")
    parts.append(f"L {_fmt(right_pts[0][0])},{_fmt(right_pts[0][1])} Z")
    return " ".join(parts)


def _calligraphic_ribbon_edge_svg(
    pts: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    base_hw: Sequence[float],
    unit: float,
    ink_col: str,
    seed: int,
    side_sign: float = 1.0,
    opacity: float = 0.86,
) -> str:
    """Variable-weight warm-sepia dry-brush calligraphic edge with feathered trailing tips."""
    n = len(pts)
    if n < 4:
        return ""
    edge_pts: List[Tuple[float, float]] = []
    edge_hw: List[float] = []
    for i in range(n):
        u = i / float(max(1, n - 1))
        nx, ny = normals[i]
        # Feather softly from tail (u=0) -> pressurized mid-belly -> crisp tip
        taper = (u ** 0.72) * (math.sin(math.pi * min(1.0, u * 0.96)) ** 0.85)
        off = (base_hw[i] + 1.1 * unit) * side_sign
        edge_pts.append((pts[i][0] + nx * off, pts[i][1] + ny * off))
        edge_hw.append(max(0.28 * unit, (0.35 + 3.8 * taper) * unit))

    d_edge = _ribbon_polygon_path(edge_pts, normals, edge_hw, tooth_amp=1.4 * unit, tooth_seed=seed)
    out = [f'<path d="{d_edge}" fill="{ink_col}" opacity="{_fmt(opacity)}"/>']

    # Feathered dry-brush trailing bristle filaments fanning off the tail (first 42% of ribbon)
    tail_end = max(4, int(n * 0.44))
    for f_i in range(2):
        f_pts: List[Tuple[float, float]] = []
        f_norms: List[Tuple[float, float]] = []
        f_hw: List[float] = []
        for k in range(tail_end):
            u = k / float(max(1, tail_end - 1))
            nx, ny = normals[k]
            splay = (2.8 + f_i * 4.2) * unit * ((1.0 - u) ** 1.3) * side_sign
            ex, ey = edge_pts[k]
            f_pts.append((ex + nx * splay, ey + ny * splay))
            f_norms.append((nx, ny))
            f_hw.append(max(0.25 * unit, (1.9 - f_i * 0.45) * unit * (u ** 0.9) * (1.0 - u * 0.35)))
        d_fil = _ribbon_polygon_path(f_pts, f_norms, f_hw, tooth_amp=0.7 * unit, tooth_seed=seed + 17 + f_i * 7)
        out.append(f'<path d="{d_fil}" fill="{ink_col}" opacity="{_fmt(max(0.24, opacity - 0.24 - f_i * 0.12))}"/>')
    return "".join(out)


def _spark_diamond_path(cx: float, cy: float, rx: float, ry: float, angle_deg: float = 0.0) -> str:
    """4-point concave sakuga star-diamond aligned along angle_deg."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    waist_x = rx * 0.24
    waist_y = ry * 0.24
    local = [
        (rx, 0.0),
        (waist_x, waist_y),
        (0.0, ry),
        (-waist_x, waist_y),
        (-rx, 0.0),
        (-waist_x, -waist_y),
        (0.0, -ry),
        (waist_x, -waist_y),
    ]
    pts = []
    for lx, ly in local:
        gx = cx + lx * ca - ly * sa
        gy = cy + lx * sa + ly * ca
        pts.append(f"{_fmt(gx)},{_fmt(gy)}")
    return "M " + " L ".join(pts) + " Z"


def _weapon_silhouette_svg(
    weapon: str,
    cx: float,
    cy: float,
    scale: float,
    angle_deg: float,
    fill_main: str,
    fill_accent: str,
    stroke_col: str,
    opacity: float = 1.0,
    spin_deg: float = 0.0,
) -> str:
    """Compact warm-crayon mythic weapon glyph for smear echoes and ribbon heads."""
    s = _safe_float(scale, 1.0, 0.15, 4.0)
    op = _safe_float(opacity, 1.0, 0.02, 1.0)
    ang = _safe_float(angle_deg, 0.0)
    w = str(weapon or "chakra").lower()
    elems: List[str] = []

    if w == "chakra":
        r_out = 48.0
        r_in = 32.0
        teeth = 16
        pts = []
        for i in range(teeth * 2):
            a = math.radians(i * (360.0 / (teeth * 2)) + spin_deg)
            rr = r_out if (i % 2 == 0) else r_in
            if i % 2 == 0:
                a += 0.09
            pts.append(f"{_fmt(rr * math.cos(a))},{_fmt(rr * math.sin(a))}")
        elems.append(
            f'<polygon points="{" ".join(pts)}" fill="{fill_main}" '
            f'stroke="{stroke_col}" stroke-width="2.6" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<circle cx="0" cy="0" r="25" fill="{fill_accent}" '
            f'stroke="{stroke_col}" stroke-width="2.2"/>'
        )
        elems.append(
            f'<circle cx="0" cy="0" r="12" fill="{CREAM_CORE}" '
            f'stroke="{stroke_col}" stroke-width="1.9"/>'
        )
        for k in range(8):
            a = math.radians(k * 45.0 + spin_deg)
            elems.append(
                f'<line x1="{_fmt(12*math.cos(a))}" y1="{_fmt(12*math.sin(a))}" '
                f'x2="{_fmt(25*math.cos(a))}" y2="{_fmt(25*math.sin(a))}" '
                f'stroke="{stroke_col}" stroke-width="1.7" stroke-linecap="round"/>'
            )
    elif w == "trishula":
        elems.append(
            f'<path d="M -92,0 L 44,0" stroke="{stroke_col}" stroke-width="7.8" stroke-linecap="round"/>'
        )
        elems.append(
            f'<path d="M -90,0 L 42,0" stroke="{fill_main}" stroke-width="4.2" stroke-linecap="round"/>'
        )
        elems.append(
            f'<path d="M 34,-8 L 94,0 L 34,8 L 44,0 Z" fill="{fill_accent}" '
            f'stroke="{stroke_col}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<path d="M 24,-3 C 26,-38 52,-42 78,-22 C 58,-26 42,-19 37,-3 Z" '
            f'fill="{fill_main}" stroke="{stroke_col}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<path d="M 24,3 C 26,38 52,42 78,22 C 58,26 42,19 37,3 Z" '
            f'fill="{fill_main}" stroke="{stroke_col}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<polygon points="10,-13 23,-5 23,5 10,13 16,0" fill="{VERMILION}" '
            f'stroke="{stroke_col}" stroke-width="1.7"/>'
        )
    elif w == "gada":
        elems.append(
            f'<path d="M -86,-4 L 22,-6 L 22,6 L -86,4 Z" fill="{fill_main}" '
            f'stroke="{stroke_col}" stroke-width="2.3" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<ellipse cx="48" cy="0" rx="36" ry="28" fill="{fill_main}" '
            f'stroke="{stroke_col}" stroke-width="2.8"/>'
        )
        for dy in (-15, -5, 5, 15):
            elems.append(
                f'<path d="M 20,{dy} Q 48,{dy*1.25:.1f} 76,{dy*0.7:.1f}" fill="none" '
                f'stroke="{stroke_col}" stroke-width="1.6" opacity="0.72"/>'
            )
        elems.append(
            f'<polygon points="82,-8 98,0 82,8" fill="{fill_accent}" '
            f'stroke="{stroke_col}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
    elif w == "vajra":
        elems.append(
            f'<rect x="-20" y="-8" width="40" height="16" rx="5" fill="{fill_accent}" '
            f'stroke="{stroke_col}" stroke-width="2.3"/>'
        )
        for sgn in (-1, 1):
            elems.append(
                f'<path d="M {18*sgn},0 L {82*sgn},0" stroke="{stroke_col}" stroke-width="6.0" stroke-linecap="round"/>'
            )
            elems.append(
                f'<path d="M {18*sgn},-5 C {36*sgn},-30 60,-28 {80*sgn},-8 C {60*sgn},-15 {40*sgn},-12 {24*sgn},-3 Z" '
                f'fill="{fill_main}" stroke="{stroke_col}" stroke-width="2.1"/>'
            )
            elems.append(
                f'<path d="M {18*sgn},5 C {36*sgn},30 60,28 {80*sgn},8 C {60*sgn},15 {40*sgn},12 {24*sgn},3 Z" '
                f'fill="{fill_main}" stroke="{stroke_col}" stroke-width="2.1"/>'
            )
    elif w == "arrow":
        elems.append(
            f'<line x1="-92" y1="0" x2="58" y2="0" stroke="{stroke_col}" stroke-width="5.6" stroke-linecap="round"/>'
        )
        elems.append(
            f'<line x1="-90" y1="0" x2="56" y2="0" stroke="{fill_main}" stroke-width="3.0" stroke-linecap="round"/>'
        )
        elems.append(
            f'<polygon points="46,-14 96,0 46,14 60,0" fill="{fill_accent}" '
            f'stroke="{stroke_col}" stroke-width="2.3" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<polygon points="-92,0 -68,-15 -58,-11 -74,0 -58,11 -68,15" fill="{VERMILION}" '
            f'stroke="{stroke_col}" stroke-width="1.9" stroke-linejoin="round"/>'
        )
    else:
        elems.append(
            f'<path d="M -82,-4 L -32,-4 L -32,4 L -82,4 Z" fill="{GOLD_DEEP}" '
            f'stroke="{stroke_col}" stroke-width="2.1"/>'
        )
        elems.append(
            f'<rect x="-36" y="-19" width="10" height="38" rx="3" fill="{fill_main}" '
            f'stroke="{stroke_col}" stroke-width="2.1"/>'
        )
        elems.append(
            f'<path d="M -26,-9 C 14,-15 58,-12 98,-2 C 66,11 20,13 -26,8 Z" '
            f'fill="{fill_accent}" stroke="{stroke_col}" stroke-width="2.5" stroke-linejoin="round"/>'
        )
        elems.append(
            f'<path d="M -18,0 C 18,-3 52,-3 84,-1" fill="none" stroke="{CREAM_CORE}" '
            f'stroke-width="2.2" stroke-linecap="round"/>'
        )

    return (
        f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(ang)}) scale({_fmt(s)})" '
        f'opacity="{_fmt(op)}">{"".join(elems)}</g>'
    )


# ---------------------------------------------------------------------------
# 1. Akira / Kaneda Curved Perspective Light-Trail Ribbons
# ---------------------------------------------------------------------------

def render_kaneda_light_ribbon_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    view: str = "side",
    canon: str = "vishnu",
    ribbons: int = 4,
    include_head_weapon: bool = True,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render Akira / Kaneda curved perspective light-trail ribbons in warm crayon.

    v85.0.0 Upgrade:
      - Fighter-safe forward velocity S-curves so light trails launch cleanly ahead of
        the deity's silhouette without muddying faces, crowns, or garments.
      - Dynamic multi-band asymmetric ribbons (bold hero core + diverging harmonic whip
        ribbons) with feathered split-bristle trailing tips and smooth tail fade to 0.0.
      - Variable-weight warm-sepia dry-brush calligraphic edges + centrifugal ink splatter
        and zero pure-white, zero neon, zero cold-cyan colors.
    """
    w = _safe_float(width, 1280.0, 120.0, 4096.0)
    h = _safe_float(height, 720.0, 120.0, 4096.0)
    p = _safe_phase(phase)
    vw = _norm_view(view)
    pal = _get_canon_palette(canon)
    n_rib = _safe_int(ribbons, 4, 2, 7)
    sc = _safe_float(scale, 1.0, 0.3, 2.5)
    u = _make_uid(uid, "kaneda")
    unit = min(w, h) / 720.0 * sc
    bstep = _boil_step(p, 12.0)

    sweep = 0.28 + 0.66 * p
    tail_start = max(0.0, sweep - 0.76)

    # Fighter-safe velocity-curved S-sweep trajectories launching cleanly from weapon corridor
    if vw == "side":
        p0 = (w * 0.36, h * 0.54)
        p1 = (w * 0.52, h * 0.84)
        p2 = (w * 0.64, h * 0.14)
        p3 = (w * 0.93, h * 0.28)
    elif vw == "3/4":
        p0 = (w * 0.42, h * 0.44)
        p1 = (w * 0.64, h * 0.12)
        p2 = (w * 0.54, h * 0.82)
        p3 = (w * 0.92, h * 0.62)
    else:
        p0 = (w * 0.14, h * 0.78)
        p1 = (w * 0.34, h * 0.92)
        p2 = (w * 0.78, h * 0.84)
        p3 = (w * 0.88, h * 0.36)

    defs: List[str] = [
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
        f'<linearGradient id="{u}_outer" x1="0%" y1="60%" x2="100%" y2="20%">'
        f'<stop offset="0%" stop-color="{pal["edge"]}" stop-opacity="0.0"/>'
        f'<stop offset="22%" stop-color="{pal["edge"]}" stop-opacity="0.78"/>'
        f'<stop offset="68%" stop-color="{pal["outer"]}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="0.99"/>'
        f'</linearGradient>',
        f'<linearGradient id="{u}_mid" x1="0%" y1="60%" x2="100%" y2="20%">'
        f'<stop offset="0%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
        f'<stop offset="28%" stop-color="{pal["mid"]}" stop-opacity="0.80"/>'
        f'<stop offset="80%" stop-color="{pal["core"]}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.99"/>'
        f'</linearGradient>',
        f'<linearGradient id="{u}_core" x1="0%" y1="60%" x2="100%" y2="20%">'
        f'<stop offset="0%" stop-color="{pal["mid"]}" stop-opacity="0.0"/>'
        f'<stop offset="34%" stop-color="{pal["core"]}" stop-opacity="0.86"/>'
        f'<stop offset="86%" stop-color="{CREAM_CORE}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_IVORY}" stop-opacity="1.0"/>'
        f'</linearGradient>',
        f'<radialGradient id="{u}_head_bloom" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.88"/>'
        f'<stop offset="44%" stop-color="{pal["outer"]}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{pal["edge"]}" stop-opacity="0.0"/>'
        f'</radialGradient>',
    ]

    layers: List[str] = []

    # Subtle kinetic wind-rush lines sweeping cleanly in the forward corridor
    for w_i in range(5):
        wy = h * (0.16 + w_i * 0.16)
        wx0 = w * (0.42 + ((w_i * 19 + int(p * 40)) % 22) / 100.0)
        wlen = w * (0.14 + (w_i % 3) * 0.06)
        layers.append(
            f'<line x1="{_fmt(wx0)}" y1="{_fmt(wy)}" x2="{_fmt(min(w - 20.0, wx0 + wlen))}" y2="{_fmt(wy - 12*unit)}" '
            f'stroke="{OCHRE_DUST}" stroke-width="{_fmt(1.8*unit)}" stroke-linecap="round" opacity="0.24"/>'
        )

    samples = 42
    raw_hx, raw_hy = _cubic_pt(p0, p1, p2, p3, sweep)
    head_xy = _clamp_pt(raw_hx, raw_hy, w, h, margin=64.0 * unit)
    head_tan = _cubic_tan(p0, p1, p2, p3, sweep)
    head_ang = math.degrees(math.atan2(head_tan[1], head_tan[0]))

    band_specs = []
    for idx in range(n_rib):
        rel = (idx - (n_rib - 1) * 0.5) / max(1.0, (n_rib - 1) * 0.5)
        band_specs.append((idx, rel))
    band_specs.sort(key=lambda item: -abs(item[1]))

    for idx, rel in band_specs:
        is_main = abs(rel) < 0.28
        # Staggered velocity lag: outer harmonic ribbons trail further behind and whip tighter toward head
        b_head = max(0.14, sweep - abs(rel) * 0.05)
        b_tail = max(0.0, tail_start - abs(rel) * 0.07)

        pts: List[Tuple[float, float]] = []
        normals: List[Tuple[float, float]] = []
        hw_glow: List[float] = []
        hw_outer: List[float] = []
        hw_mid: List[float] = []
        hw_core: List[float] = []

        for s_i in range(samples):
            u_s = s_i / float(samples - 1)
            t = b_tail + (b_head - b_tail) * u_s
            bx, by = _cubic_pt(p0, p1, p2, p3, t)
            tx, ty = _cubic_tan(p0, p1, p2, p3, t)
            nx, ny = -ty, tx

            # Converge cleanly at the head weapon, fan out dramatically along the mid-tail wake
            persp = 0.24 + 1.18 * (u_s ** 1.38)
            if vw == "3/4":
                persp *= 0.72 + 0.85 * t
            elif vw == "front":
                persp *= 0.62 + 1.15 * (u_s ** 1.15)

            converge_head = 1.0 - 0.72 * (u_s ** 2.4)
            fan_sep = rel * (58.0 * converge_head + 16.0 * math.sin(u_s * math.pi)) * unit
            flutter = math.sin(u_s * 10.5 - p * math.tau + idx * 1.7) * (5.2 * unit) * (1.0 - 0.6 * u_s)
            px = bx + nx * (fan_sep + flutter)
            py = by + ny * (fan_sep + flutter)

            base_w = (32.0 if is_main else (15.5 + 3.5 * (1.0 - abs(rel)))) * unit
            # Feathered needle tail (u_s^1.15) swelling into dynamic Sakuga ribbon belly
            tail_feather = u_s ** 1.18
            head_taper = 1.0 if u_s < 0.88 else max(0.22, 1.0 - (u_s - 0.88) * 6.2)
            hw = max(0.35 * unit, base_w * persp * tail_feather * head_taper)

            pts.append((px, py))
            normals.append((nx, ny))
            hw_glow.append(hw * 1.52)
            hw_outer.append(hw)
            hw_mid.append(hw * 0.60)
            hw_core.append(hw * 0.28)

        d_glow = _ribbon_polygon_path(pts, normals, hw_glow, tooth_amp=2.6 * unit, tooth_seed=31 + idx * 11 + bstep)
        d_outer = _ribbon_polygon_path(pts, normals, hw_outer, tooth_amp=2.2 * unit, tooth_seed=37 + idx * 13 + bstep)
        d_mid = _ribbon_polygon_path(pts, normals, hw_mid, tooth_amp=1.3 * unit, tooth_seed=41 + idx * 17 + bstep)
        d_core = _ribbon_polygon_path(pts, normals, hw_core, tooth_amp=0.6 * unit, tooth_seed=43 + idx * 19 + bstep)

        # Warm vermilion-ochre outer luminance aura
        layers.append(
            f'<path d="{d_glow}" fill="{pal["edge"]}" opacity="{_fmt(0.28 if is_main else 0.16)}"/>'
        )
        # Main ribbon body (no stiff uniform border — dry-brush calligraphic edge carries the ink weight!)
        layers.append(
            f'<path d="{d_outer}" fill="url(#{u}_outer)" opacity="{_fmt(0.94 if is_main else 0.80)}"/>'
        )
        layers.append(
            f'<path d="{d_mid}" fill="url(#{u}_mid)" opacity="{_fmt(0.88 if is_main else 0.72)}"/>'
        )
        layers.append(
            f'<path d="{d_core}" fill="url(#{u}_core)" opacity="{_fmt(0.96 if is_main else 0.84)}"/>'
        )

        # Variable-weight warm-sepia calligraphic ink edge + feathered trailing bristle splits
        layers.append(
            _calligraphic_ribbon_edge_svg(
                pts, normals, hw_outer, unit, pal["ink"],
                seed=61 + idx * 23 + bstep * 5,
                side_sign=1.0 if rel >= 0 else -1.0,
                opacity=0.86 if is_main else 0.64,
            )
        )
        if is_main:
            layers.append(
                _calligraphic_ribbon_edge_svg(
                    pts, normals, hw_outer, unit, pal["ink"],
                    seed=79 + idx * 19 + bstep * 3,
                    side_sign=-1.0,
                    opacity=0.62,
                )
            )

        # Tapered dry-brush speed-hatch wisps riding inside the ribbon
        for h_i in range(6, samples - 4, 6):
            x1, y1 = pts[h_i - 2]
            x2, y2 = pts[h_i + 1]
            layers.append(
                f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
                f'stroke="{pal["ink"]}" stroke-width="{_fmt(1.35 * unit)}" stroke-linecap="round" '
                f'opacity="0.34"/>'
            )

    # Trailing Kaneda kinetic spark diamonds, velocity streaks & organic ink-splatter teardrops
    n_sparks = 18
    for sp_i in range(n_sparks):
        u_sp = (sp_i + 0.30 + (p * 3.0) % 1.0) / (n_sparks + 0.4)
        u_sp = max(0.08, min(0.96, u_sp))
        t_sp = tail_start + (sweep - tail_start) * u_sp
        bx, by = _cubic_pt(p0, p1, p2, p3, t_sp)
        tx, ty = _cubic_tan(p0, p1, p2, p3, t_sp)
        nx, ny = -ty, tx
        ang_sp = math.degrees(math.atan2(ty, tx))
        side_sign = 1.0 if (sp_i % 2 == 0) else -1.0
        dist = (22.0 + 48.0 * ((sp_i * 37 % 11) / 10.0)) * unit * (0.42 + 0.80 * u_sp)
        sx, sy = _clamp_pt(bx + nx * side_sign * dist, by + ny * side_sign * dist, w, h, margin=22.0)

        if sp_i % 3 == 0:
            # 4-point sakuga star-diamond
            rx = (11.0 + 18.0 * u_sp) * unit
            ry = (3.8 + 5.8 * u_sp) * unit
            d_sp = _spark_diamond_path(sx, sy, rx, ry, ang_sp)
            layers.append(
                f'<path d="{d_sp}" fill="{pal["core"]}" stroke="{pal["ink"]}" '
                f'stroke-width="{_fmt(1.2*unit)}" opacity="{_fmt(0.58 + 0.38 * u_sp)}"/>'
            )
        elif sp_i % 3 == 1:
            # Elongated warm-sepia ink-splatter teardrop flick
            L = (12.0 + 16.0 * u_sp) * unit
            W = (2.6 + 2.2 * u_sp) * unit
            layers.append(
                f'<g transform="translate({_fmt(sx)},{_fmt(sy)}) rotate({_fmt(ang_sp)})">'
                f'<path d="M {_fmt(-L*0.65)},0 Q 0,{_fmt(-W)} {_fmt(L*0.45)},0 Q 0,{_fmt(W)} {_fmt(-L*0.65)},0 Z" '
                f'fill="{pal["ink"]}" opacity="{_fmt(0.45 + 0.38 * u_sp)}"/>'
                f'</g>'
            )
        else:
            # Velocity-stretched vermilion/gold ember streak
            L = (18.0 + 26.0 * u_sp) * unit
            sp_col = pal["mid"] if (sp_i % 2 == 0) else VERMILION_LIGHT
            layers.append(
                f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" '
                f'x2="{_fmt(sx - tx*L)}" y2="{_fmt(sy - ty*L)}" '
                f'stroke="{sp_col}" stroke-width="{_fmt(2.2*unit)}" stroke-linecap="round" '
                f'opacity="{_fmt(0.48 + 0.40 * u_sp)}"/>'
            )

    # Leading head energy bloom + optional spinning Sudarshana Chakra / canon weapon
    hx, hy = head_xy
    flare_r = 66.0 * unit * (1.14 if vw == "front" else 1.0)
    layers.append(
        f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(flare_r * 1.40)}" fill="url(#{u}_head_bloom)"/>'
    )
    layers.append(
        f'<path d="{_spark_diamond_path(hx, hy, flare_r * 1.65, flare_r * 0.48, head_ang)}" '
        f'fill="{pal["outer"]}" opacity="0.58"/>'
    )
    layers.append(
        f'<path d="{_spark_diamond_path(hx, hy, flare_r * 1.15, flare_r * 0.34, head_ang + 28.0)}" '
        f'fill="{pal["core"]}" stroke="{pal["ink"]}" stroke-width="{_fmt(1.6*unit)}" opacity="0.94"/>'
    )
    if include_head_weapon:
        w_scale = (1.14 if vw == "side" else (1.22 if vw == "3/4" else 1.32)) * unit
        layers.append(
            _weapon_silhouette_svg(
                weapon=pal["weapon"],
                cx=hx,
                cy=hy,
                scale=w_scale,
                angle_deg=head_ang,
                fill_main=pal["outer"],
                fill_accent=pal["mid"],
                stroke_col=pal["ink"],
                opacity=0.99,
                spin_deg=p * 360.0 * 2.0,
            )
        )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_clip)">'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(layers)}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 2. Studio Trigger / Mob Psycho Multi-Echo Weapon Smear Arcs
# ---------------------------------------------------------------------------

def render_multi_echo_smear_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    view: str = "3/4",
    canon: str = "shiva",
    echoes: int = 4,
    weapon: Optional[str] = None,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render Studio Trigger / Mob Psycho velocity-curved multi-echo weapon smear arcs in warm crayon.

    v85.0.0 Upgrade:
      - Fighter-safe forward strike hemisphere: arc launches cleanly ahead of the deity's
        face, eyes, and crown in `side`, `3/4`, and `front` views (zero muddy face overlap!).
      - Feathered trailing tips: smear tail tapers smoothly to razor dry-brush wisps and 0.0
        opacity instead of blunt geometric box ends.
      - Variable-weight warm-sepia calligraphic outer ink whip, layered warm-ochre/vermilion/gold
        speed-cut bands, progressive ghostly weapon echoes, and viewport-clamped tip burst.
    """
    w = _safe_float(width, 1280.0, 120.0, 4096.0)
    h = _safe_float(height, 720.0, 120.0, 4096.0)
    p = _safe_phase(phase)
    vw = _norm_view(view)
    pal = _get_canon_palette(canon)
    n_echo = _safe_int(echoes, 4, 3, 5)
    wpn = str(weapon or pal["weapon"]).strip().lower()
    sc = _safe_float(scale, 1.0, 0.3, 2.5)
    u = _make_uid(uid, "smear")
    bstep = _boil_step(p, 12.0)

    unit = min(w, h) / 720.0 * sc

    # Fighter-safe forward strike hemisphere geometry (never swings across face/crown!)
    if vw == "side":
        cx, cy = w * 0.42, h * 0.50
        rx_out, ry_out = w * 0.42 * sc, h * 0.38 * sc
        rx_in, ry_in = w * 0.21 * sc, h * 0.19 * sc
        start_deg = -102.0 + p * 26.0
        span_deg = 148.0 + 22.0 * math.sin(p * math.pi)
        tilt_deg = -4.0
    elif vw == "3/4":
        # Fighter stands at ~x=0.32; forward strike arc sweeps cleanly across right hemisphere [-88..+72 deg]
        cx, cy = w * 0.46, h * 0.45
        rx_out, ry_out = w * 0.39 * sc, h * 0.34 * sc
        rx_in, ry_in = w * 0.19 * sc, h * 0.18 * sc
        start_deg = -98.0 + p * 24.0
        span_deg = 152.0 + 20.0 * math.sin(p * math.pi)
        tilt_deg = -6.0
    else:
        # Front view: dramatic sweeping lower-to-flank crescent framing around central deity
        cx, cy = w * 0.50, h * 0.50
        rx_out, ry_out = w * 0.42 * sc, h * 0.39 * sc
        rx_in, ry_in = w * 0.27 * sc, h * 0.25 * sc
        start_deg = -18.0 + p * 28.0
        span_deg = 178.0 + 18.0 * math.sin(p * math.pi)
        tilt_deg = 4.0

    end_deg = start_deg + span_deg
    tilt_rad = math.radians(tilt_deg)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)

    def _arc_pt(deg: float, rx: float, ry: float) -> Tuple[float, float]:
        r = math.radians(deg)
        lx, ly = rx * math.cos(r), ry * math.sin(r)
        return (cx + lx * ct - ly * st, cy + lx * st + ly * ct)

    defs: List[str] = [
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
        f'<linearGradient id="{u}_fan" x1="10%" y1="0%" x2="90%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["ghost"]}" stop-opacity="0.0"/>'
        f'<stop offset="22%" stop-color="{pal["edge"]}" stop-opacity="0.54"/>'
        f'<stop offset="68%" stop-color="{pal["outer"]}" stop-opacity="0.90"/>'
        f'<stop offset="100%" stop-color="{pal["core"]}" stop-opacity="0.98"/>'
        f'</linearGradient>',
        f'<linearGradient id="{u}_lead" x1="10%" y1="0%" x2="90%" y2="100%">'
        f'<stop offset="0%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
        f'<stop offset="32%" stop-color="{pal["mid"]}" stop-opacity="0.72"/>'
        f'<stop offset="80%" stop-color="{pal["core"]}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.99"/>'
        f'</linearGradient>',
    ]

    layers: List[str] = []

    # Build velocity-curved crescent smear with razor-tapered feathered tail (zero blunt box ends!)
    steps = 44
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    mid_pts: List[Tuple[float, float]] = []
    spine_pts: List[Tuple[float, float]] = []
    spine_norms: List[Tuple[float, float]] = []
    spine_hw: List[float] = []

    for i in range(steps):
        u_s = i / float(steps - 1)
        deg = start_deg + span_deg * u_s
        # Velocity width envelope: needle-zero at tail (u_s=0), swells explosively toward leading edge, crisp tip
        width_env = (u_s ** 1.08) * (1.0 if u_s < 0.90 else max(0.18, 1.0 - (u_s - 0.90) * 7.8))
        # Subtle dry-brush centrifugal ripple along mid-arc
        notch = 1.0 + (0.042 * math.sin(u_s * 24.0 + bstep * 1.4) if 0.16 < u_s < 0.88 else 0.0)
        r_mid_base_x = rx_in + (rx_out - rx_in) * 0.62
        r_mid_base_y = ry_in + (ry_out - ry_in) * 0.62
        half_span_x = (rx_out - rx_in) * 0.56 * width_env * notch
        half_span_y = (ry_out - ry_in) * 0.56 * width_env * notch

        ro_x = r_mid_base_x + half_span_x
        ro_y = r_mid_base_y + half_span_y
        ri_x = max(rx_in * 0.90, r_mid_base_x - half_span_x * 0.86)
        ri_y = max(ry_in * 0.90, r_mid_base_y - half_span_y * 0.86)
        rm_x = ri_x + (ro_x - ri_x) * 0.56
        rm_y = ri_y + (ro_y - ri_y) * 0.56

        po = _arc_pt(deg, ro_x, ro_y)
        pi = _arc_pt(deg, ri_x, ri_y)
        pm = _arc_pt(deg, rm_x, rm_y)
        outer_pts.append(po)
        inner_pts.append(pi)
        mid_pts.append(pm)

        sp_x = 0.5 * (po[0] + pi[0])
        sp_y = 0.5 * (po[1] + pi[1])
        spine_pts.append((sp_x, sp_y))
        dx, dy = po[0] - pi[0], po[1] - pi[1]
        dlen = max(1e-5, math.hypot(dx, dy))
        spine_norms.append((dx / dlen, dy / dlen))
        spine_hw.append(dlen * 0.5)

    def _smooth_closed_band(out_p: Sequence[Tuple[float, float]], in_p: Sequence[Tuple[float, float]]) -> str:
        n_p = len(out_p)
        cmds = [f"M {_fmt(out_p[0][0])},{_fmt(out_p[0][1])}"]
        for k in range(1, n_p - 1):
            mx = 0.5 * (out_p[k][0] + out_p[k + 1][0])
            my = 0.5 * (out_p[k][1] + out_p[k + 1][1])
            cmds.append(f"Q {_fmt(out_p[k][0])},{_fmt(out_p[k][1])} {_fmt(mx)},{_fmt(my)}")
        cmds.append(f"L {_fmt(out_p[-1][0])},{_fmt(out_p[-1][1])}")
        cmds.append(f"L {_fmt(in_p[-1][0])},{_fmt(in_p[-1][1])}")
        for k in range(n_p - 2, 0, -1):
            mx = 0.5 * (in_p[k][0] + in_p[k - 1][0])
            my = 0.5 * (in_p[k][1] + in_p[k - 1][1])
            cmds.append(f"Q {_fmt(in_p[k][0])},{_fmt(in_p[k][1])} {_fmt(mx)},{_fmt(my)}")
        cmds.append(f"L {_fmt(in_p[0][0])},{_fmt(in_p[0][1])} Z")
        return " ".join(cmds)

    fan_d = _smooth_closed_band(outer_pts, inner_pts)
    lead_band_d = _smooth_closed_band(outer_pts, mid_pts)

    # Subtle warm plum cast shadow under-wash
    layers.append(
        f'<path d="{fan_d}" fill="{PLUM_SHADOW}" opacity="0.20" '
        f'transform="translate({_fmt(-5*unit)},{_fmt(6*unit)})"/>'
    )
    # Main velocity smear crescent (no rigid uniform outline!)
    layers.append(
        f'<path d="{fan_d}" fill="url(#{u}_fan)"/>'
    )
    # Incandescent warm-gold/cream leading highlight band
    layers.append(
        f'<path d="{lead_band_d}" fill="url(#{u}_lead)" opacity="0.88"/>'
    )

    # Variable-weight warm-sepia calligraphic outer ink whip + feathered trailing tips
    layers.append(
        _calligraphic_ribbon_edge_svg(
            spine_pts, spine_norms, spine_hw, unit, pal["ink"],
            seed=109 + bstep * 5, side_sign=1.0, opacity=0.88,
        )
    )
    layers.append(
        _calligraphic_ribbon_edge_svg(
            spine_pts, spine_norms, spine_hw, unit, pal["edge"],
            seed=127 + bstep * 3, side_sign=-1.0, opacity=0.58,
        )
    )

    # Feathered dry-brush speed-cut wisps slicing concentrically through the smear crescent
    streak_specs = [
        (0.10, 0.96, 0.92, pal["ink"], 3.2, 0.72),
        (0.04, 0.90, 0.74, pal["core"], 3.8, 0.90),
        (0.18, 0.98, 0.56, pal["edge"], 2.8, 0.74),
        (0.08, 0.82, 0.36, OCHRE_DUST, 2.8, 0.66),
        (0.28, 0.99, 1.05, pal["ink"], 2.2, 0.58),
        (0.38, 0.99, 1.11, VERMILION_LIGHT, 2.0, 0.52),
    ]
    for st_i, (s_a, s_b, r_frac, s_col, s_w, s_op) in enumerate(streak_specs):
        pts_st: List[Tuple[float, float]] = []
        norms_st: List[Tuple[float, float]] = []
        hw_st: List[float] = []
        n_st = 22
        for k in range(n_st):
            uk = k / float(n_st - 1)
            u_arc = s_a + (s_b - s_a) * uk
            deg = start_deg + span_deg * u_arc
            rx = rx_in + (rx_out - rx_in) * r_frac
            ry = ry_in + (ry_out - ry_in) * r_frac
            pt = _arc_pt(deg, rx, ry)
            pts_st.append(pt)
            rad_dx, rad_dy = pt[0] - cx, pt[1] - cy
            rl = max(1e-5, math.hypot(rad_dx, rad_dy))
            norms_st.append((rad_dx / rl, rad_dy / rl))
            # Tapered feathered ends on every speed-cut streak
            hw_st.append(max(0.25 * unit, s_w * 0.55 * unit * (math.sin(math.pi * uk) ** 0.82)))
        d_st = _ribbon_polygon_path(pts_st, norms_st, hw_st, tooth_amp=0.55 * unit, tooth_seed=151 + st_i * 11 + bstep)
        layers.append(f'<path d="{d_st}" fill="{s_col}" opacity="{_fmt(s_op)}"/>')

    # 3-5 Staggered Ghostly Weapon Afterimages along the forward strike arc
    for e_i in range(n_echo):
        frac = (e_i + 0.55) / (n_echo + 0.45)
        u_e = frac ** 1.18
        deg_e = start_deg + span_deg * u_e
        r_mid_x = rx_in + (rx_out - rx_in) * 0.68
        r_mid_y = ry_in + (ry_out - ry_in) * 0.68
        ex, ey = _arc_pt(deg_e, r_mid_x, r_mid_y)
        rad_ang = math.degrees(math.atan2(ey - cy, ex - cx))
        op_e = 0.18 + 0.40 * (e_i / max(1, n_echo - 1))
        sc_e = (0.86 + 0.26 * u_e) * unit
        fill_e = pal["ghost"] if e_i < n_echo // 2 else pal["edge"]
        layers.append(
            _weapon_silhouette_svg(
                weapon=wpn,
                cx=ex,
                cy=ey,
                scale=sc_e,
                angle_deg=rad_ang,
                fill_main=fill_e,
                fill_accent=pal["mid"],
                stroke_col=pal["ink"],
                opacity=op_e,
                spin_deg=deg_e * 2.0,
            )
        )

    # Crisp Leading Hero Weapon at the Smear Climax Tip (clamped inside safe margin)
    raw_lx, raw_ly = _arc_pt(end_deg, rx_in + (rx_out - rx_in) * 0.72, ry_in + (ry_out - ry_in) * 0.72)
    lead_x, lead_y = _clamp_pt(raw_lx, raw_ly, w, h, margin=60.0 * unit)
    lead_ang = math.degrees(math.atan2(lead_y - cy, lead_x - cx))
    layers.append(
        _weapon_silhouette_svg(
            weapon=wpn,
            cx=lead_x,
            cy=lead_y,
            scale=1.18 * unit,
            angle_deg=lead_ang,
            fill_main=pal["outer"],
            fill_accent=pal["core"],
            stroke_col=pal["ink"],
            opacity=0.99,
            spin_deg=end_deg * 2.4,
        )
    )

    # Viewport-clamped Explosive Tip-Spark Burst & Centrifugal Ink-Splatter Droplets
    raw_tx, raw_ty = _arc_pt(end_deg + 3.0, rx_out * 0.96, ry_out * 0.96)
    tip_x, tip_y = _clamp_pt(raw_tx, raw_ty, w, h, margin=82.0 * unit)
    ray_pts: List[str] = []
    n_rays = 10
    for r_i in range(n_rays * 2):
        a = math.radians(r_i * (360.0 / (n_rays * 2)) + lead_ang + p * 35.0)
        if r_i % 2 == 0:
            rr = (48.0 + 26.0 * ((r_i // 2) % 3 == 0)) * unit
        else:
            rr = 14.0 * unit
        px, py = _clamp_pt(tip_x + rr * math.cos(a), tip_y + rr * math.sin(a), w, h, margin=18.0)
        ray_pts.append(f"{_fmt(px)},{_fmt(py)}")
    layers.append(
        f'<polygon points="{" ".join(ray_pts)}" fill="{pal["mid"]}" '
        f'stroke="{pal["ink"]}" stroke-width="{_fmt(2.0*unit)}" stroke-linejoin="round" opacity="0.94"/>'
    )
    layers.append(
        f'<path d="{_spark_diamond_path(tip_x, tip_y, 38.0*unit, 15.0*unit, lead_ang + 15.0)}" '
        f'fill="{CREAM_CORE}" opacity="0.98"/>'
    )
    for k in range(10):
        a_sp = math.radians(lead_ang - 64.0 + k * 14.0)
        d0 = (38.0 + (k % 3) * 12.0) * unit
        d1 = d0 + (24.0 + (k % 2) * 18.0) * unit
        x0, y0 = _clamp_pt(tip_x + d0 * math.cos(a_sp), tip_y + d0 * math.sin(a_sp), w, h, margin=18.0)
        x1, y1 = _clamp_pt(tip_x + d1 * math.cos(a_sp), tip_y + d1 * math.sin(a_sp), w, h, margin=18.0)
        col_sp = pal["core"] if (k % 2 == 0) else VERMILION
        layers.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{col_sp}" stroke-width="{_fmt(3.0*unit)}" stroke-linecap="round"/>'
        )
        # Centrifugal ink-splatter teardrop flick
        dx, dy = _clamp_pt(x1 + 8.0 * unit * math.cos(a_sp), y1 + 8.0 * unit * math.sin(a_sp), w, h, margin=16.0)
        L = (7.5 + (k % 3) * 3.5) * unit
        W = (2.2 + (k % 2) * 1.1) * unit
        layers.append(
            f'<g transform="translate({_fmt(dx)},{_fmt(dy)}) rotate({_fmt(math.degrees(a_sp))})">'
            f'<path d="M {_fmt(-L*0.6)},0 Q 0,{_fmt(-W)} {_fmt(L*0.45)},0 Q 0,{_fmt(W)} {_fmt(-L*0.6)},0 Z" '
            f'fill="{pal["ink"]}" opacity="0.80"/>'
            f'</g>'
        )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_clip)">'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(layers)}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 3. Wano / Sakuga High-Contrast Warm-Ink Impact Flash Frames
# ---------------------------------------------------------------------------

def render_warm_ink_impact_cut_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    view: str = "front",
    canon: str = "durga",
    polarity: str = "auto",
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render Wano / Sakuga 2-tone warm-ink impact flash frame.

    Strictly anchored on rich warm sepia-ink (`#1f140d`), parchment ivory
    (`#faf2dc`), and solar-gold (`#e89c30`) radial fracture shards — zero pure
    black, zero pure white, zero neon RGB, and zero cold cyan.
    """
    w = _safe_float(width, 1280.0, 120.0, 4096.0)
    h = _safe_float(height, 720.0, 120.0, 4096.0)
    p = _safe_phase(phase)
    vw = _norm_view(view)
    pal = _get_canon_palette(canon)
    sc = _safe_float(scale, 1.0, 0.3, 2.5)
    u = _make_uid(uid, "impact")

    pol = str(polarity or "auto").strip().lower()
    if pol == "auto":
        is_dark = (int(p * 8.0) % 2 == 0)
    elif pol in ("light", "ivory", "inverted"):
        is_dark = False
    else:
        is_dark = True

    ground_col = SEPIA_INK if is_dark else PARCHMENT_IVORY
    fg_col = PARCHMENT_IVORY if is_dark else SEPIA_INK
    accent_col = SOLAR_GOLD
    accent_hot = VERMILION if not is_dark else GOLD_BRIGHT

    if vw == "side":
        cx, cy = w * 0.36, h * 0.50
    elif vw == "3/4":
        cx, cy = w * 0.42, h * 0.48
    else:
        cx, cy = w * 0.50, h * 0.50

    diag = math.hypot(w, h)
    unit = min(w, h) / 720.0 * sc

    defs: List[str] = [
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
        f'<radialGradient id="{u}_core_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.98"/>'
        f'<stop offset="48%" stop-color="{SOLAR_GOLD}" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="{ground_col}" stop-opacity="0.0"/>'
        f'</radialGradient>',
    ]

    layers: List[str] = [
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="{ground_col}"/>'
    ]

    n_wedges = 22
    rot_offset = p * 24.0
    for i in range(n_wedges):
        a0 = math.radians(i * (360.0 / n_wedges) + rot_offset)
        half_ang = math.radians(2.2 + 4.4 * ((i * 7 + 3) % 5) / 4.0)
        r_start = (78.0 + 48.0 * ((i * 5) % 4) / 3.0) * unit
        r_end = diag * 0.92
        if vw == "side" and math.cos(a0) > 0.15:
            r_start *= 0.72
            half_ang *= 1.35
        x0, y0 = cx + r_start * math.cos(a0), cy + r_start * math.sin(a0)
        x1, y1 = cx + r_end * math.cos(a0 - half_ang), cy + r_end * math.sin(a0 - half_ang)
        x2, y2 = cx + r_end * math.cos(a0 + half_ang), cy + r_end * math.sin(a0 + half_ang)
        w_col = fg_col if (i % 3 != 0) else accent_col
        layers.append(
            f'<polygon points="{_fmt(x0)},{_fmt(y0)} {_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)}" '
            f'fill="{w_col}" opacity="{_fmt(0.95 if w_col == fg_col else 0.88)}"/>'
        )

    for ring_i in range(3):
        rr_x = (135.0 + ring_i * 86.0 + p * 28.0) * unit * (1.18 if vw == "side" else 1.0)
        rr_y = (118.0 + ring_i * 74.0 + p * 24.0) * unit * (0.88 if vw == "3/4" else 1.0)
        sw = (9.5 - ring_i * 2.2) * unit
        ring_col = accent_col if ring_i == 1 else fg_col
        layers.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rr_x)}" ry="{_fmt(rr_y)}" '
            f'fill="none" stroke="{ring_col}" stroke-width="{_fmt(sw)}" '
            f'stroke-dasharray="{_fmt(92*unit)} {_fmt(28*unit)} {_fmt(44*unit)} {_fmt(36*unit)}" '
            f'transform="rotate({_fmt(ring_i*29.0 + rot_offset)},{_fmt(cx)},{_fmt(cy)})" '
            f'opacity="{_fmt(0.92 - ring_i*0.14)}"/>'
        )

    n_cracks = 8
    for c_i in range(n_cracks):
        base_a = math.radians(c_i * (360.0 / n_cracks) + 14.0 + rot_offset * 0.6)
        pts_c = [(cx + 46.0 * unit * math.cos(base_a), cy + 46.0 * unit * math.sin(base_a))]
        for seg in range(1, 6):
            r_seg = (46.0 + seg * 72.0) * unit
            jitter = (0.13 if seg % 2 == 1 else -0.11) * (1.0 + 0.25 * (c_i % 3))
            ang_s = base_a + jitter
            pts_c.append((cx + r_seg * math.cos(ang_s), cy + r_seg * math.sin(ang_s)))
        d_c = f"M {_fmt(pts_c[0][0])},{_fmt(pts_c[0][1])} " + " ".join(
            f"L {_fmt(x)},{_fmt(y)}" for x, y in pts_c[1:]
        )
        c_col = accent_col if (c_i % 2 == 0) else fg_col
        layers.append(
            f'<path d="{d_c}" fill="none" stroke="{c_col}" stroke-width="{_fmt((5.2 if c_i%2==0 else 3.6)*unit)}" '
            f'stroke-linejoin="miter" stroke-linecap="round"/>'
        )

    n_shards = 18
    for s_i in range(n_shards):
        a = math.radians(s_i * (360.0 / n_shards) + 9.0 + rot_offset * 1.4)
        dist = (120.0 + 195.0 * ((s_i * 13 % 7) / 6.0) + p * 42.0) * unit
        sx = cx + dist * math.cos(a)
        sy = cy + dist * math.sin(a)
        ang_d = math.degrees(a)
        l_sh = (26.0 + 28.0 * (s_i % 3 == 0)) * unit
        w_sh = (7.5 + 5.0 * (s_i % 2)) * unit
        sh_col = accent_col if (s_i % 3 != 2) else accent_hot
        d_sh = _spark_diamond_path(sx, sy, l_sh, w_sh, ang_d)
        layers.append(
            f'<path d="{d_sh}" fill="{sh_col}" stroke="{SEPIA_INK}" '
            f'stroke-width="{_fmt(2.0*unit)}" stroke-linejoin="miter"/>'
        )

    layers.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(150.0*unit)}" fill="url(#{u}_core_glow)"/>'
    )
    star_pts = []
    for k in range(28):
        a = math.radians(k * (360.0 / 28.0) - rot_offset * 0.8)
        rr = (128.0 + (42.0 if k % 4 == 0 else 0.0)) * unit if (k % 2 == 0) else 52.0 * unit
        star_pts.append(f"{_fmt(cx + rr*math.cos(a))},{_fmt(cy + rr*math.sin(a))}")
    layers.append(
        f'<polygon points="{" ".join(star_pts)}" fill="{PARCHMENT_IVORY}" '
        f'stroke="{SEPIA_INK}" stroke-width="{_fmt(4.2*unit)}" stroke-linejoin="miter"/>'
    )
    layers.append(
        _weapon_silhouette_svg(
            weapon=pal["weapon"],
            cx=cx,
            cy=cy,
            scale=1.18 * unit,
            angle_deg=-24.0 + rot_offset * 0.5,
            fill_main=SEPIA_INK,
            fill_accent=SOLAR_GOLD,
            stroke_col=SEPIA_INK,
            opacity=0.98,
            spin_deg=p * 180.0,
        )
    )

    cut_ang = math.radians(-16.0 if vw != "front" else -26.0)
    ca, sa = math.cos(cut_ang), math.sin(cut_ang)
    nx, ny = -sa, ca
    L = diag * 0.62
    hw_cut = 14.0 * unit
    cut_pts = [
        (cx - L * ca, cy - L * sa),
        (cx + nx * hw_cut, cy + ny * hw_cut),
        (cx + L * ca, cy + L * sa),
        (cx - nx * hw_cut, cy - ny * hw_cut),
    ]
    layers.append(
        f'<polygon points="{" ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in cut_pts)}" '
        f'fill="{accent_col}" stroke="{SEPIA_INK}" stroke-width="{_fmt(2.6*unit)}" opacity="0.92"/>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_clip)">'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(layers)}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# Internal Helpers: Storybook Crayon Backdrop & Astra Ribbon Barrage Mode
# ---------------------------------------------------------------------------

def _render_crayon_backdrop(
    w: float,
    h: float,
    bg_hex: str,
    canon: str,
    view: str,
    u: str,
) -> Tuple[str, str]:
    """Subtle warm grainy parchment backdrop with atmospheric dusk/dawn sky wash."""
    pal = _get_canon_palette(canon)
    defs = (
        f'<radialGradient id="{u}_bg_grad" cx="50%" cy="46%" r="68%">'
        f'<stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.92"/>'
        f'<stop offset="65%" stop-color="{bg_hex}" stop-opacity="1.0"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_MID}" stop-opacity="1.0"/>'
        f'</radialGradient>'
    )
    elems = [
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_bg_grad)"/>',
    ]
    hy = h * (0.76 if view == "side" else (0.70 if view == "3/4" else 0.64))
    elems.append(
        f'<path d="M 0,{_fmt(hy)} Q {_fmt(w*0.28)},{_fmt(hy-22)} {_fmt(w*0.56)},{_fmt(hy+10)} '
        f'T {_fmt(w)},{_fmt(hy-8)} L {_fmt(w)},{_fmt(h)} L 0,{_fmt(h)} Z" '
        f'fill="{PARCHMENT_MID}" opacity="0.46"/>'
    )
    for i in range(9):
        yy = h * (0.08 + i * 0.105)
        elems.append(
            f'<line x1="{_fmt(w*0.03)}" y1="{_fmt(yy)}" x2="{_fmt(w*0.97)}" y2="{_fmt(yy + (4 if i%2==0 else -4))}" '
            f'stroke="{pal["ink"]}" stroke-width="0.9" stroke-dasharray="14 26 6 18" opacity="0.06"/>'
        )
    return defs, "".join(elems)


def _render_astra_barrage_svg(
    w: float,
    h: float,
    p: float,
    vw: str,
    canon: str,
    uid: str,
) -> str:
    """Mode 4: Multi-trajectory celestial Astra Kaneda ribbon barrage + convergence burst."""
    pal = _get_canon_palette(canon)
    u = _make_uid(uid, "barrage")
    unit = min(w, h) / 720.0

    defs: List[str] = [
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
        f'<radialGradient id="{u}_conv_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.95"/>'
        f'<stop offset="48%" stop-color="{SOLAR_GOLD}" stop-opacity="0.62"/>'
        f'<stop offset="100%" stop-color="{VERMILION}" stop-opacity="0.0"/>'
        f'</radialGradient>',
    ]
    layers: List[str] = []

    if vw == "side":
        target = (w * 0.84, h * 0.48)
        curves = [
            ((w * 0.03, h * 0.14), (w * 0.32, h * 0.04), (w * 0.58, h * 0.34), target, "arrow", SOLAR_GOLD),
            ((w * 0.04, h * 0.44), (w * 0.34, h * 0.68), (w * 0.60, h * 0.26), target, "chakra", VERMILION_LIGHT),
            ((w * 0.03, h * 0.84), (w * 0.30, h * 0.92), (w * 0.56, h * 0.58), target, "trishula", SAFFRON),
            ((w * 0.08, h * 0.28), (w * 0.42, h * 0.16), (w * 0.64, h * 0.66), target, "arrow", VERMILION),
        ]
    elif vw == "3/4":
        target = (w * 0.80, h * 0.64)
        curves = [
            ((w * 0.05, h * 0.12), (w * 0.42, h * 0.06), (w * 0.64, h * 0.30), target, "arrow", SOLAR_GOLD),
            ((w * 0.20, h * 0.08), (w * 0.14, h * 0.46), (w * 0.48, h * 0.78), target, "chakra", VERMILION_LIGHT),
            ((w * 0.04, h * 0.64), (w * 0.28, h * 0.88), (w * 0.58, h * 0.42), target, "vajra", SAFFRON),
            ((w * 0.46, h * 0.06), (w * 0.80, h * 0.18), (w * 0.92, h * 0.42), target, "arrow", VERMILION),
        ]
    else:
        target = (w * 0.50, h * 0.50)
        curves = [
            ((w * 0.04, h * 0.10), (w * 0.28, h * 0.06), (w * 0.38, h * 0.34), target, "arrow", SOLAR_GOLD),
            ((w * 0.96, h * 0.10), (w * 0.72, h * 0.06), (w * 0.62, h * 0.34), target, "arrow", VERMILION_LIGHT),
            ((w * 0.04, h * 0.88), (w * 0.26, h * 0.92), (w * 0.38, h * 0.64), target, "chakra", SAFFRON),
            ((w * 0.96, h * 0.88), (w * 0.74, h * 0.92), (w * 0.62, h * 0.64), target, "trishula", VERMILION),
        ]

    # Convergence shock rings behind ribbons
    tx0, ty0 = target
    pulse = 0.86 + 0.22 * math.sin(p * math.tau)
    layers.append(
        f'<circle cx="{_fmt(tx0)}" cy="{_fmt(ty0)}" r="{_fmt(135.0*unit*pulse)}" fill="url(#{u}_conv_glow)"/>'
    )
    layers.append(
        f'<circle cx="{_fmt(tx0)}" cy="{_fmt(ty0)}" r="{_fmt(88.0*unit*pulse)}" fill="none" '
        f'stroke="{SOLAR_GOLD}" stroke-width="{_fmt(3.2*unit)}" stroke-dasharray="20 12" opacity="0.65"/>'
    )

    for idx, (c0, c1, c2, c3, wpn, col_outer) in enumerate(curves):
        stagger = (p + idx * 0.11) % 1.0
        head_t = 0.32 + 0.62 * stagger
        tail_t = max(0.0, head_t - 0.68)
        samples = 28
        pts: List[Tuple[float, float]] = []
        norms: List[Tuple[float, float]] = []
        hw_g: List[float] = []
        hw_o: List[float] = []
        hw_i: List[float] = []
        for s_i in range(samples):
            u_s = s_i / (samples - 1)
            t = tail_t + (head_t - tail_t) * u_s
            bx, by = _cubic_pt(c0, c1, c2, c3, t)
            tx, ty = _cubic_tan(c0, c1, c2, c3, t)
            nx, ny = -ty, tx
            persp = 0.36 + 1.02 * (u_s ** 1.22)
            taper = math.sin(min(1.0, u_s) * math.pi * 0.88) ** 0.72
            hw = max(1.1, 24.0 * unit * persp * taper)
            pts.append((bx, by))
            norms.append((nx, ny))
            hw_g.append(hw * 1.48)
            hw_o.append(hw)
            hw_i.append(hw * 0.42)

        d_g = _ribbon_polygon_path(pts, norms, hw_g)
        d_o = _ribbon_polygon_path(pts, norms, hw_o)
        d_i = _ribbon_polygon_path(pts, norms, hw_i)
        layers.append(
            f'<path d="{d_g}" fill="{col_outer}" opacity="0.22"/>'
        )
        layers.append(
            f'<path d="{d_o}" fill="{col_outer}" stroke="{pal["ink"]}" '
            f'stroke-width="{_fmt(2.2*unit)}" stroke-linejoin="round" opacity="0.92"/>'
        )
        layers.append(
            f'<path d="{d_i}" fill="{CREAM_CORE}" opacity="0.96"/>'
        )

        hx, hy = pts[-1]
        tx, ty = _cubic_tan(c0, c1, c2, c3, head_t)
        ang = math.degrees(math.atan2(ty, tx))
        layers.append(
            _weapon_silhouette_svg(
                weapon=wpn,
                cx=hx,
                cy=hy,
                scale=0.92 * unit,
                angle_deg=ang,
                fill_main=col_outer,
                fill_accent=CREAM_CORE,
                stroke_col=pal["ink"],
                opacity=0.99,
                spin_deg=p * 360.0 + idx * 45.0,
            )
        )
        for sp_k in range(4):
            idx_pt = max(2, int(samples * (0.22 + 0.21 * sp_k)))
            sx, sy = pts[idx_pt]
            nx, ny = norms[idx_pt]
            sgn = 1.0 if ((idx + sp_k) % 2 == 0) else -1.0
            sx += nx * sgn * (20.0 + sp_k * 8.0) * unit
            sy += ny * sgn * (20.0 + sp_k * 8.0) * unit
            layers.append(
                f'<path d="{_spark_diamond_path(sx, sy, 16.0*unit, 6.2*unit, ang)}" '
                f'fill="{GOLD_BRIGHT}" stroke="{pal["ink"]}" stroke-width="{_fmt(1.3*unit)}" opacity="0.90"/>'
            )

    # Convergence micro warm-ink impact flash at target node
    layers.append(
        f'<path d="{_spark_diamond_path(tx0, ty0, 96.0*unit*pulse, 34.0*unit*pulse, p*45.0)}" '
        f'fill="{PARCHMENT_IVORY}" stroke="{SEPIA_INK}" stroke-width="{_fmt(2.6*unit)}" opacity="0.95"/>'
    )
    layers.append(
        f'<path d="{_spark_diamond_path(tx0, ty0, 72.0*unit*pulse, 24.0*unit*pulse, p*45.0 + 45.0)}" '
        f'fill="{SOLAR_GOLD}" stroke="{SEPIA_INK}" stroke-width="{_fmt(2.0*unit)}" opacity="0.92"/>'
    )

    return (
        f'<g id="{u}_root" clip-path="url(#{u}_clip)">'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(layers)}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 4. Clean Public Frame API
# ---------------------------------------------------------------------------

def kaneda_smear_impact_frame(
    mode: str = "kaneda_chakra_trail",
    canon: str = "vishnu",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone SVG frame for any of the 4 sakuga FX modes.

    Supported modes:
      - `"kaneda_chakra_trail"` : Akira / Kaneda curved perspective light-trail ribbons
      - `"trigger_weapon_smear"`: Studio Trigger / Mob Psycho multi-echo smear arcs
      - `"warm_ink_impact_cut"` : Wano 2-tone warm sepia-ink & parchment-ivory impact cut
      - `"astra_ribbon_barrage"`: Multi-trajectory celestial Astra Kaneda ribbon barrage
    """
    w_int = _safe_int(width, 1280, 120, 4096)
    h_int = _safe_int(height, 720, 120, 4096)
    p = _safe_phase(phase)
    vw = _norm_view(view)
    bg_safe = _safe_hex(bg, PARCHMENT_BG)
    m = str(mode or "kaneda_chakra_trail").strip().lower()
    if m not in KANEDA_MODES:
        m = "kaneda_chakra_trail"

    u = _make_uid(uid, "frame")

    bg_defs, bg_body = _render_crayon_backdrop(float(w_int), float(h_int), bg_safe, canon, vw, u)

    if m == "kaneda_chakra_trail":
        fx_svg = render_kaneda_light_ribbon_svg(
            width=w_int,
            height=h_int,
            phase=p,
            view=vw,
            canon=canon,
            ribbons=4,
            include_head_weapon=True,
            scale=1.0,
            uid=f"{u}_k",
        )
    elif m == "trigger_weapon_smear":
        fx_svg = render_multi_echo_smear_svg(
            width=w_int,
            height=h_int,
            phase=p,
            view=vw,
            canon=canon,
            echoes=4,
            weapon=None,
            scale=1.0,
            uid=f"{u}_s",
        )
    elif m == "warm_ink_impact_cut":
        fx_svg = render_warm_ink_impact_cut_svg(
            width=w_int,
            height=h_int,
            phase=p,
            view=vw,
            canon=canon,
            polarity="auto",
            scale=1.0,
            uid=f"{u}_i",
        )
    else:
        fx_svg = _render_astra_barrage_svg(
            w=float(w_int),
            h=float(h_int),
            p=p,
            vw=vw,
            canon=canon,
            uid=f"{u}_b",
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_int} {h_int}" '
        f'width="{w_int}" height="{h_int}">'
        f'<defs>'
        f'<clipPath id="{u}_viewport"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f'{bg_defs}'
        f'</defs>'
        f'<g clip-path="url(#{u}_viewport)">'
        f'{bg_body}'
        f'{fx_svg}'
        f'</g>'
        f'</svg>'
    )
