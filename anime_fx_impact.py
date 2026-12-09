"""anime_fx_impact.py — Hand-Drawn 2.5D Warm-Crayon Sakuga Combat Impact & Motion FX.

Production SVG visual effects module for Kit v48.0.0 (Sakuga Hit-Stop Impact
Frames, Yutapon Tumbling Debris Cubes, Directional Mach Shockwave Cones, &
Ghibli/Shin-chan Scalloped Ground Dust Blooms).

All visual primitives emit self-contained SVG `<g>` fragments (with scoped `<defs>`
gradients and `<clipPath>` elements keyed by auto-unique `uid`) using 100% native
warm-crayon pigments anchored on warm sepia-ink (`#2a1d14`), warm ivory (`#faf2dc`),
solar gold (`#f6d47a`), and vermilion (`#c84228`) — zero pure black, zero pure
white, zero neon RGB, and zero cold cyan.

Exported functions:
  1. `impact_frame(w, h, cx, cy, t=0.5, style="gold_indigo", uid="imp", polarity="auto", hit_stop_frame=-1) -> str`
  2. `speed_lines_radial(w, h, cx, cy, t=0.0, intensity=0.8, tone="ink", caption_safe_y=0.84, uid="spd") -> str`
  3. `focus_burst(w, h, cx, cy, t=0.5, rays=24, tone="gold", uid="foc") -> str`
  4. `dash_afterimage(actor_svg, dx=-36.0, dy=0.0, copies=3, tone="saffron", uid="dash") -> str`
  5. `yutapon_debris_burst(cx, cy, t=0.5, scale=1.0, tone="terracotta", view="3/4", count=12, direction_deg=-90.0, spread_deg=150.0, uid="yut") -> str`
  6. `ground_shockwave_debris(cx, cy, t=0.5, scale=1.0, tone="sandstone", uid="shk", view="3/4") -> str`
  7. `directional_shockwave_cone(cx, cy, angle_deg=0.0, t=0.5, scale=1.0, tone="gold", view="side", uid="cone") -> str`
  8. `ground_dust_bloom(cx, cy, t=0.5, scale=1.0, tone="sandstone", view="3/4", uid="dst") -> str`
  9. `hit_stop_schedule(t, impact_t, freeze_dur=0.14) -> Tuple[float, bool]`
  10. `sakuga_hit_stop_punch(t, impact_t, fps=24.0) -> Tuple[bool, int, str]`
  11. `impact_shake_offset(t, impact_t, amp_px=10.0, decay=0.22, freq=38.0) -> Tuple[float, float]`
"""

from __future__ import annotations

import itertools as _w3_it
_W3_UID_SEQ = _w3_it.count(1)
def _w3_uid(uid, default_prefix):
    if uid is None or uid == default_prefix:
        return f'{default_prefix}_{next(_W3_UID_SEQ)}'
    return str(uid)

import math
import re
from typing import Any, Dict, List, Sequence, Tuple

__all__ = [
    "impact_frame",
    "speed_lines_radial",
    "focus_burst",
    "dash_afterimage",
    "yutapon_debris_burst",
    "ground_shockwave_debris",
    "directional_shockwave_cone",
    "ground_dust_bloom",
    "hit_stop_schedule",
    "sakuga_hit_stop_punch",
    "impact_shake_offset",
    "IMPACT_STYLES",
    "SPEED_LINE_TONES",
    "FOCUS_BURST_TONES",
    "AFTERIMAGE_TONES",
    "DEBRIS_TONES",
    "SHOCKWAVE_CONE_TONES",
    "USAGE_NOTES",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Constants (Shin-chan Grainy Crayon Compliant)
# ---------------------------------------------------------------------------

INK_SEPIA = "#2a1d14"
INK_SEPIA_DEEP = "#1f150e"
INK_SEPIA_MID = "#3d291c"
INK_INDIGO = "#2a1f45"
INK_PLUM = "#2c2038"
PARCHMENT = "#f4ead6"
HIGHLIGHT_CREAM = "#f7e9c6"
IVORY_CORE = "#faf2dc"
SOLAR_GOLD = "#f6d47a"
AMBER_GOLD = "#e8a13a"
VERMILION = "#c84228"
VERMILION_DEEP = "#a8301c"

IMPACT_STYLES: Dict[str, Dict[str, str]] = {
    "gold_indigo": {
        "bg": "#2a1d14",
        "bg_deep": "#1f150e",
        "flash": "#faf2dc",
        "core": "#faf2dc",
        "crack": "#f6d47a",
        "crack_accent": "#faf2dc",
        "rim": "#c84228",
        "fringe_amber": "#f6d47a",
        "fringe_crimson": "#c84228",
        "ink": "#2a1d14",
    },
    "sepia_sakuga": {
        "bg": "#2a1d14",
        "bg_deep": "#1f150e",
        "flash": "#faf2dc",
        "core": "#faf2dc",
        "crack": "#f6d47a",
        "crack_accent": "#faf2dc",
        "rim": "#c84228",
        "fringe_amber": "#f6d47a",
        "fringe_crimson": "#c84228",
        "ink": "#2a1d14",
    },
    "crimson_parchment": {
        "bg": "#2a1d14",
        "bg_deep": "#5c1b18",
        "flash": "#faf2dc",
        "core": "#faf2dc",
        "crack": "#c84228",
        "crack_accent": "#f6d47a",
        "rim": "#2a1d14",
        "fringe_amber": "#f6d47a",
        "fringe_crimson": "#c84228",
        "ink": "#2a1d14",
    },
    "divine_flare": {
        "bg": "#3b2a5a",
        "bg_deep": "#2a1d14",
        "flash": "#faf2dc",
        "core": "#faf2dc",
        "crack": "#f6d47a",
        "crack_accent": "#faf2dc",
        "rim": "#c84228",
        "fringe_amber": "#f6d47a",
        "fringe_crimson": "#c84228",
        "ink": "#2a1d14",
    },
}

SPEED_LINE_TONES: Dict[str, Dict[str, str]] = {
    "ink": {
        "primary": "#2a1d14",
        "secondary": "#523826",
        "edge": "#1f150e",
    },
    "gold": {
        "primary": "#e8b948",
        "secondary": "#f6d47a",
        "edge": "#9c6b1c",
    },
    "crimson": {
        "primary": "#c84228",
        "secondary": "#d96b27",
        "edge": "#661922",
    },
}

FOCUS_BURST_TONES: Dict[str, Dict[str, str]] = {
    "gold": {
        "core": "#faf2dc",
        "mid": "#f6d47a",
        "outer": "#d99b38",
        "accent": "#faf2dc",
        "edge": "#b9823c",
    },
    "saffron": {
        "core": "#faf2dc",
        "mid": "#e8a13a",
        "outer": "#d96b27",
        "accent": "#f6d47a",
        "edge": "#b9823c",
    },
    "crimson": {
        "core": "#faf2dc",
        "mid": "#c84228",
        "outer": "#8a242c",
        "accent": "#f6d47a",
        "edge": "#2a1d14",
    },
    "indigo": {
        "core": "#f4ead6",
        "mid": "#54406e",
        "outer": "#3b2a5a",
        "accent": "#f2dfc0",
        "edge": "#2a1d14",
    },
    "divine": {
        "core": "#faf2dc",
        "mid": "#f6d47a",
        "outer": "#c84228",
        "accent": "#faf2dc",
        "edge": "#2a1d14",
    },
}

AFTERIMAGE_TONES: Dict[str, Dict[str, str]] = {
    "saffron": {"tint": "#e8a13a", "wisp": "#f6d47a", "edge": "#b9823c"},
    "indigo": {"tint": "#3b2a5a", "wisp": "#54406e", "edge": "#2a1d14"},
    "crimson": {"tint": "#c84228", "wisp": "#e5a47e", "edge": "#8a242c"},
    "gold": {"tint": "#e8b948", "wisp": "#faf2dc", "edge": "#9c6b1c"},
}

DEBRIS_TONES: Dict[str, Dict[str, str]] = {
    "sandstone": {
        "lit": "#efe0be",
        "mid": "#d4b88c",
        "shade": "#a68960",
        "deep": "#7d613e",
        "dust_in": "#faf2dc",
        "dust_mid": "#e6d3b1",
        "dust_out": "#c9b492",
        "dust_shade": "#a68960",
        "smear": "#f6d47a",
        "crater": "#2a1d14",
    },
    "basalt": {
        "lit": "#8f7e96",
        "mid": "#63546b",
        "shade": "#45384f",
        "deep": "#2c2038",
        "dust_in": "#f4ead6",
        "dust_mid": "#d4c5b2",
        "dust_out": "#8f7e96",
        "dust_shade": "#564a5e",
        "smear": "#f6d47a",
        "crater": "#2a1d14",
    },
    "terracotta": {
        "lit": "#e8ae89",
        "mid": "#c8724e",
        "shade": "#9c4d32",
        "deep": "#6e3222",
        "dust_in": "#faf2dc",
        "dust_mid": "#e8c5a0",
        "dust_out": "#c8724e",
        "dust_shade": "#9c4d32",
        "smear": "#f6d47a",
        "crater": "#2a1d14",
    },
    "dust": {
        "lit": "#f4ead6",
        "mid": "#dfc9a3",
        "shade": "#b89566",
        "deep": "#8c6b43",
        "dust_in": "#faf2dc",
        "dust_mid": "#e8d6b8",
        "dust_out": "#c7a97e",
        "dust_shade": "#8f6e4a",
        "smear": "#f6d47a",
        "crater": "#2a1d14",
    },
}

SHOCKWAVE_CONE_TONES: Dict[str, Dict[str, str]] = {
    "gold": {
        "core": "#faf2dc",
        "mid": "#f6d47a",
        "outer": "#d99b38",
        "accent": "#c84228",
        "ink": "#2a1d14",
        "dust_tone": "sandstone",
    },
    "vermilion": {
        "core": "#faf2dc",
        "mid": "#f6d47a",
        "outer": "#c84228",
        "accent": "#8a242c",
        "ink": "#2a1d14",
        "dust_tone": "terracotta",
    },
    "sandstone": {
        "core": "#faf2dc",
        "mid": "#e6d3b1",
        "outer": "#c9b492",
        "accent": "#f6d47a",
        "ink": "#2a1d14",
        "dust_tone": "sandstone",
    },
    "terracotta": {
        "core": "#faf2dc",
        "mid": "#e5a47e",
        "outer": "#c84228",
        "accent": "#f6d47a",
        "ink": "#2a1d14",
        "dust_tone": "terracotta",
    },
    "sepia": {
        "core": "#faf2dc",
        "mid": "#d4b88c",
        "outer": "#7d613e",
        "accent": "#c84228",
        "ink": "#2a1d14",
        "dust_tone": "dust",
    },
    "divine": {
        "core": "#faf2dc",
        "mid": "#f6d47a",
        "outer": "#e8a13a",
        "accent": "#c84228",
        "ink": "#2a1d14",
        "dust_tone": "sandstone",
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_impact.py",
    "version": "48.0.0",
    "palette_contract": (
        "100% warm grainy Shin-chan crayon palette anchored on warm sepia-ink "
        "(#2a1d14), blazing parchment-ivory (#faf2dc), solar gold (#f6d47a), and "
        "vermilion (#c84228). Zero pure black, zero pure white, "
        "zero neon RGB, zero cold cyan (175-205 deg S>0.55)."
    ),
    "functions": {
        "yutapon_debris_burst": (
            "Cinema-grade Yutapon tumbling debris blocks & faceted rock eruption "
            "with hero-to-splinter scale hierarchy, 3D perspective-projected warm-"
            "terracotta/sandstone/basalt slabs, crisp warm-ink cel drop shadows + "
            "two-layer grounded cast shadows, directional eruption starburst, true "
            "parabolic ballistic trajectories, curved billowing ochre dust ribbons, "
            "and warm-ink facet chisel edges across `view` in ('front', '3/4', 'side')."
        ),
        "impact_frame": (
            "Cinema-grade high-contrast warm-ink sakuga hit-stop impact flash using "
            "deep warm sepia-ink (#2a1d14) vs blazing parchment-ivory (#faf2dc) + "
            "vermilion-gold (#c84228/#f6d47a) asymmetrical directional starbursts, "
            "sweeping negative-space ink crescents, fractured pressure arcs, forked "
            "shock lightning, faceted flash-debris silhouettes, and explicit 2-frame "
            "hit-stop punch via `hit_stop_frame=0|1` or `polarity='auto'`."
        ),
        "sakuga_hit_stop_punch": (
            "Returns `(is_active, frame_idx, polarity)` for exact 2-frame sakuga "
            "hit-stop punch cadence at 24fps (Frame 0 dark sepia-ink flash, Frame 1 "
            "inverted blazing parchment-ivory negative flash)."
        ),
        "ground_shockwave_debris": (
            "Expanding 2.5D ground shockwave with jagged upturned crater rim plates, "
            "tapered branched ground fissures, foreshortened crater impact starburst, "
            "fractured tapered shockwave crescents, multi-tier Ghibli scalloped dust "
            "plumes, and hero 3D Yutapon tumbling blocks with warm-ink drop shadows "
            "across `view` in ('front', '3/4', 'side')."
        ),
        "directional_shockwave_cone": (
            "Curved parabolic Mach shockwave cone with directional apex impact "
            "starburst, leading bow-shock crescent, tapered variable-width Mach "
            "pressure rings, swept helical vapor ribbons, supersonic vermilion-gold "
            "air-shear needles, flying debris splinters, and cohesive swept-back "
            "scalloped dust wakes across `view` in ('front', '3/4', 'side')."
        ),
        "ground_dust_bloom": (
            "Cohesive ground-hugging Ghibli/Shin-chan scalloped dust bloom with "
            "varied multi-tier cumulus puffs, sunlit ivory/gold upper crests, warm "
            "umber undersides, ink eddy curls, wind-whip streaks, and kicked-up "
            "gravel flecks across `view` in ('front', '3/4', 'side')."
        ),
        "speed_lines_radial": "Tapered hand-drawn manga/anime convergence speed streaks with caption-safe clipping.",
        "focus_burst": "Dramatic warm-gradient anime reveal sunburst wedges.",
        "dash_afterimage": "Stepped translucent ghost echoes with warm-crayon silhouette wash.",
        "hit_stop_schedule": "Deterministic `(effective_actor_t, is_frozen)` hit-stop timing schedule.",
        "impact_shake_offset": "Deterministic damped sinusoidal `(dx, dy)` camera micro-shake.",
    },
    "multiview_support": ["front", "3/4", "side"],
    "safety": "All public functions sanitize NaN/Inf/non-numeric inputs, clip cleanly within bounds, and emit auto-unique SVG IDs.",
}

_HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_ID_DEF_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')
_SAFE_UID_RE = re.compile(r"[^a-zA-Z0-9_-]+")

# Unit cube geometry for 3-face isometric Yutapon-style tumbling debris cubes
_CUBE_VERTS: Tuple[Tuple[float, float, float], ...] = (
    (-0.5, -0.5, -0.5),
    (0.5, -0.5, -0.5),
    (0.5, 0.5, -0.5),
    (-0.5, 0.5, -0.5),
    (-0.5, -0.5, 0.5),
    (0.5, -0.5, 0.5),
    (0.5, 0.5, 0.5),
    (-0.5, 0.5, 0.5),
)
# Each face listed in CCW order when viewed from outside (+normal)
_CUBE_FACES: Tuple[Tuple[int, int, int, int], ...] = (
    (4, 5, 6, 7),  # +Z front
    (1, 0, 3, 2),  # -Z back
    (5, 1, 2, 6),  # +X right
    (0, 4, 7, 3),  # -X left
    (3, 7, 6, 2),  # +Y bottom
    (0, 1, 5, 4),  # -Y top
)


# ---------------------------------------------------------------------------
# Internal Deterministic Math & SVG Helpers
# ---------------------------------------------------------------------------

def _clamp(v: float, lo: float, hi: float) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return lo
    if not math.isfinite(vf):
        return hi if vf > 0.0 else lo
    return lo if vf < lo else (hi if vf > hi else vf)


def _clamp01(v: float) -> float:
    return _clamp(v, 0.0, 1.0)


def _finite(v: float, default: float = 0.0) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return default
    return vf if math.isfinite(vf) else default


def _finite_t(v: float) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(vf):
        return 1.0 if vf > 0.0 else 0.0
    return vf


def _norm_view(view: str) -> str:
    v = str(view or "3/4").strip().lower()
    if v in ("side", "profile", "left", "right"):
        return "side"
    if v in ("front", "frontal", "headon", "head_on"):
        return "front"
    return "3/4"


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_out_quad(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 2


def _hash01(idx: int, seed: int = 1) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _clean_uid(uid: str, fallback: str) -> str:
    cleaned = _SAFE_UID_RE.sub("_", str(uid or fallback)).strip("_")
    return cleaned or fallback


def _fmt_pts(pts: Sequence[Tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    c = hex_col.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _blend_hex(c1: str, c2: str, ratio: float) -> str:
    u = _clamp01(ratio)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(
        r1 + (r2 - r1) * u,
        g1 + (g2 - g1) * u,
        b1 + (b2 - b1) * u,
    )


def _retarget_svg_ids(svg_frag: str, suffix: str) -> str:
    """Namespace SVG element IDs and references so repeated echoes never collide."""
    ids = _ID_DEF_RE.findall(svg_frag)
    if not ids:
        return svg_frag
    out = svg_frag
    for old_id in dict.fromkeys(ids):
        new_id = f"{old_id}_{suffix}"
        out = re.sub(rf'\bid\s*=\s*"{re.escape(old_id)}"', f'id="{new_id}"', out)
        out = re.sub(rf"url\(#{re.escape(old_id)}\)", f"url(#{new_id})", out)
        out = re.sub(rf'((?:xlink:)?href\s*=\s*)"#{re.escape(old_id)}"', rf'\1"#{new_id}"', out)
    return out


def _tint_svg_hex_colors(svg_frag: str, target_hex: str, strength: float) -> str:
    """Blend embedded hex colors toward a warm-crayon silhouette wash tone."""
    u = _clamp01(strength)

    def _repl(match: re.Match[str]) -> str:
        raw = "#" + match.group(1)
        try:
            return _blend_hex(raw, target_hex, u)
        except ValueError:
            return raw

    return _HEX_COLOR_RE.sub(_repl, svg_frag)


def _max_corner_dist(w: float, h: float, cx: float, cy: float) -> float:
    return max(
        math.hypot(cx, cy),
        math.hypot(w - cx, cy),
        math.hypot(cx, h - cy),
        math.hypot(w - cx, h - cy),
    )


# ---------------------------------------------------------------------------
# Hand-Drawn Ghibli / Shin-chan Scalloped Dust Cloud Helper
# ---------------------------------------------------------------------------

def _scalloped_cloud_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    lobes: int = 7,
    seed: int = 11,
    flat_base: float = 0.72,
) -> str:
    """Build an organic Ghibli/Shin-chan hand-drawn scalloped cloud path.

    Produces billowy convex lobes around the upper/side contour with a slightly
    compressed warm-ground contact base so dust blooms read as hand-inked
    cel clouds rather than geometric ellipses.
    """
    n = max(5, min(12, lobes))
    pts: List[Tuple[float, float]] = []
    for i in range(n):
        a = (i / n) * math.tau - math.pi * 0.5
        r_var = 0.84 + 0.30 * _hash01(i, seed)
        px = cx + math.cos(a) * rx * r_var
        sin_a = math.sin(a)
        py_scale = flat_base if sin_a > 0.25 else 1.0
        py = cy + sin_a * ry * r_var * py_scale
        pts.append((px, py))

    segs: List[str] = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(n):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        mx = (p0[0] + p1[0]) * 0.5
        my = (p0[1] + p1[1]) * 0.5
        # Push control point outward from cloud center to create billowy scallop
        dx = mx - cx
        dy = my - cy
        d_mag = math.hypot(dx, dy) or 1.0
        puff = (0.34 + 0.16 * _hash01(i, seed + 17)) * min(rx, ry)
        if dy > ry * 0.32:
            puff *= 0.45  # gentler scallops along grounded underside
        cpx = mx + (dx / d_mag) * puff
        cpy = my + (dy / d_mag) * puff
        segs.append(f"Q {cpx:.1f} {cpy:.1f} {p1[0]:.1f} {p1[1]:.1f}")
    segs.append("Z")
    return " ".join(segs)


def _render_scalloped_dust_cloud(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pal: Dict[str, str],
    stroke_w: float,
    opacity: float,
    seed: int = 11,
    lobes: int = 7,
    include_swirl: bool = True,
) -> str:
    """Render a layered Ghibli/Shin-chan scalloped dust cloud with billowy puffs & warm shade."""
    if rx <= 1.0 or ry <= 1.0 or opacity <= 0.02:
        return ""
    dust_mid = pal.get("dust_mid", pal.get("mid", "#e6d3b1"))
    dust_in = pal.get("dust_in", IVORY_CORE)
    dust_shade = pal.get("dust_shade", pal.get("shade", "#a68960"))
    dust_deep = pal.get("deep", "#7d613e")

    # Authentic Ghibli/Shin-chan scalloped cumulus silhouette: 5 asymmetrical billowy lobes
    tilt = (_hash01(seed, 3) - 0.5) * 0.28 * rx
    asym_l = 0.88 + 0.18 * _hash01(seed, 2)
    asym_r = 0.88 + 0.18 * _hash01(seed, 4)
    x_l = cx - rx * asym_l
    x_r = cx + rx * asym_r
    y_b = cy + ry * 0.42
    p1x, p1y = cx - rx * (0.56 + 0.08 * _hash01(seed, 5)), cy - ry * (0.48 + 0.22 * _hash01(seed, 6))
    p2x, p2y = cx + tilt, cy - ry * (0.90 + 0.22 * _hash01(seed, 7))
    p3x, p3y = cx + rx * (0.54 + 0.08 * _hash01(seed, 11)), cy - ry * (0.46 + 0.20 * _hash01(seed, 12))

    d_outer = (
        f"M {x_l:.1f} {y_b:.1f} "
        f"Q {cx - rx * 1.24:.1f} {cy - ry * 0.22:.1f} {p1x:.1f} {p1y:.1f} "
        f"Q {cx - rx * 0.28:.1f} {cy - ry * 1.22:.1f} {p2x:.1f} {p2y:.1f} "
        f"Q {cx + rx * 0.36:.1f} {cy - ry * 1.12:.1f} {p3x:.1f} {p3y:.1f} "
        f"Q {cx + rx * 1.24:.1f} {cy - ry * 0.14:.1f} {x_r:.1f} {y_b:.1f} "
        f"Q {cx + rx * 0.46:.1f} {y_b + ry * 0.24:.1f} {cx:.1f} {y_b + ry * 0.08:.1f} "
        f"Q {cx - rx * 0.46:.1f} {y_b + ry * 0.24:.1f} {x_l:.1f} {y_b:.1f} Z"
    )
    # Warm shaded lower crescent belly (two-step painterly depth)
    d_shade = (
        f"M {x_l + rx * 0.06:.1f} {y_b - ry * 0.02:.1f} "
        f"Q {cx - rx * 0.15:.1f} {y_b - ry * 0.38:.1f} {x_r - rx * 0.06:.1f} {y_b - ry * 0.04:.1f} "
        f"Q {cx + rx * 0.42:.1f} {y_b + ry * 0.20:.1f} {cx:.1f} {y_b + ry * 0.07:.1f} "
        f"Q {cx - rx * 0.42:.1f} {y_b + ry * 0.20:.1f} {x_l + rx * 0.06:.1f} {y_b - ry * 0.02:.1f} Z"
    )
    # Sunlit warm-ivory upper-left puffy crown
    d_cap = (
        f"M {cx - rx * 0.78:.1f} {cy + ry * 0.02:.1f} "
        f"Q {cx - rx * 0.86:.1f} {cy - ry * 0.46:.1f} {p1x + rx * 0.04:.1f} {p1y + ry * 0.08:.1f} "
        f"Q {cx - rx * 0.20:.1f} {cy - ry * 1.02:.1f} {p2x - rx * 0.03:.1f} {p2y + ry * 0.12:.1f} "
        f"Q {cx + rx * 0.22:.1f} {cy - ry * 0.58:.1f} {cx + rx * 0.28:.1f} {cy - ry * 0.06:.1f} "
        f"Q {cx - rx * 0.22:.1f} {cy - ry * 0.20:.1f} {cx - rx * 0.78:.1f} {cy + ry * 0.02:.1f} Z"
    )

    elems: List[str] = [f'<g opacity="{_clamp01(opacity):.2f}">']
    elems.append(
        f'<path d="{d_outer}" fill="{dust_mid}" stroke="{INK_SEPIA}" '
        f'stroke-width="{stroke_w:.1f}" stroke-linejoin="round"/>'
    )
    elems.append(
        f'<path d="{d_shade}" fill="{dust_shade}" stroke="none" opacity="0.62"/>'
    )
    if rx >= 14.0:
        elems.append(
            f'<path d="M {x_l + rx * 0.18:.1f} {y_b + ry * 0.05:.1f} '
            f'Q {cx:.1f} {y_b - ry * 0.12:.1f} {x_r - rx * 0.16:.1f} {y_b + ry * 0.04:.1f} '
            f'Q {cx:.1f} {y_b + ry * 0.18:.1f} {x_l + rx * 0.18:.1f} {y_b + ry * 0.05:.1f} Z" '
            f'fill="{dust_deep}" stroke="none" opacity="0.34"/>'
        )
    elems.append(
        f'<path d="{d_cap}" fill="{dust_in}" stroke="none" opacity="0.90"/>'
    )
    # Warm sunlit upper-rim accent line
    if rx >= 12.0:
        elems.append(
            f'<path d="M {p1x - rx * 0.14:.1f} {p1y + ry * 0.06:.1f} '
            f'Q {cx - rx * 0.24:.1f} {cy - ry * 1.06:.1f} {p2x + rx * 0.06:.1f} {p2y + ry * 0.06:.1f}" '
            f'fill="none" stroke="{IVORY_CORE}" stroke-width="{max(0.9, stroke_w * 0.65):.1f}" '
            f'stroke-linecap="round" opacity="0.82"/>'
        )
    # Hand-drawn Ghibli/Shin-chan inner billow curl accents
    if include_swirl and rx >= 10.0:
        elems.append(
            f'<path d="M {cx - rx * 0.42:.1f} {cy + ry * 0.08:.1f} '
            f'Q {cx - rx * 0.20:.1f} {cy - ry * 0.34:.1f} {cx + rx * 0.12:.1f} {cy - ry * 0.16:.1f} '
            f'Q {cx + rx * 0.22:.1f} {cy - ry * 0.04:.1f} {cx + rx * 0.08:.1f} {cy + ry * 0.08:.1f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{max(0.85, stroke_w * 0.56):.1f}" '
            f'stroke-linecap="round" opacity="0.58"/>'
        )
        elems.append(
            f'<path d="M {cx + rx * 0.18:.1f} {cy + ry * 0.16:.1f} '
            f'Q {cx + rx * 0.44:.1f} {cy - ry * 0.12:.1f} {cx + rx * 0.60:.1f} {cy + ry * 0.12:.1f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{max(0.75, stroke_w * 0.48):.1f}" '
            f'stroke-linecap="round" opacity="0.48"/>'
        )
    elems.append("</g>")
    return "".join(elems)


# ---------------------------------------------------------------------------
# True 3D Perspective Yutapon Debris Cube, Faceted Rock & Parabolic Dust Ribbon
# ---------------------------------------------------------------------------

def _render_parabolic_dust_ribbon(
    trail_pts: Sequence[Tuple[float, float]],
    cube_sz: float,
    pal: Dict[str, str],
    opacity: float,
    stroke_w: float,
    seed: int = 17,
) -> str:
    """Render a curved billowing ochre dust ribbon trailing along a true parabolic arc."""
    if len(trail_pts) < 3 or opacity <= 0.03:
        return ""
    total_len = 0.0
    for i in range(len(trail_pts) - 1):
        total_len += math.hypot(
            trail_pts[i + 1][0] - trail_pts[i][0],
            trail_pts[i + 1][1] - trail_pts[i][1],
        )
    if total_len < 3.0:
        return ""

    n = len(trail_pts)
    left_edge: List[Tuple[float, float]] = []
    right_edge: List[Tuple[float, float]] = []
    core_pts: List[Tuple[float, float]] = []
    half_base = max(2.6, cube_sz * 0.54)

    for i, (px, py) in enumerate(trail_pts):
        frac = i / max(1, n - 1)  # 0 at cube, 1 at tail tip
        if i == 0:
            tx = trail_pts[1][0] - px
            ty = trail_pts[1][1] - py
        elif i == n - 1:
            tx = px - trail_pts[i - 1][0]
            ty = py - trail_pts[i - 1][1]
        else:
            tx = trail_pts[i + 1][0] - trail_pts[i - 1][0]
            ty = trail_pts[i + 1][1] - trail_pts[i - 1][1]
        t_mag = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / t_mag, tx / t_mag

        # Billowy shoulder that tapers cleanly into a crisp sakuga whip tail
        wobble = 1.0 + 0.24 * math.sin(frac * math.pi * 3.0 + seed * 0.7)
        hw = half_base * ((1.0 - frac) ** 1.08) * wobble
        if i == n - 1:
            hw = 0.0
        left_edge.append((px + nx * hw, py + ny * hw))
        right_edge.append((px - nx * hw, py - ny * hw))
        if i <= n - 2:
            core_pts.append((px + nx * hw * 0.18, py + ny * hw * 0.18))

    poly_pts = left_edge + list(reversed(right_edge[:-1]))
    d_ribbon = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in poly_pts) + " Z"
    d_core = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in core_pts)
    d_ink_l = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in left_edge)
    d_ink_r = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in right_edge[: max(2, n - 1)])

    ochre_outer = pal.get("dust_mid", "#e6d3b1")
    ochre_shade = pal.get("dust_shade", "#a68960")
    ivory_core = pal.get("dust_in", IVORY_CORE)
    gold_streak = pal.get("smear", SOLAR_GOLD)

    return (
        f'<g opacity="{_clamp01(opacity):.2f}">'
        f'<path d="{d_ribbon}" fill="{ochre_outer}" stroke="{ochre_shade}" '
        f'stroke-width="{max(0.8, stroke_w * 0.48):.1f}" stroke-linejoin="round" opacity="0.86"/>'
        f'<path d="{d_core}" fill="none" stroke="{ivory_core}" '
        f'stroke-width="{max(1.4, half_base * 0.46):.1f}" stroke-linecap="round" opacity="0.90"/>'
        f'<path d="{d_core}" fill="none" stroke="{gold_streak}" '
        f'stroke-width="{max(1.0, stroke_w * 0.62):.1f}" stroke-linecap="round" opacity="0.76"/>'
        f'<path d="{d_ink_l}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{max(0.9, stroke_w * 0.54):.1f}" stroke-linecap="round" '
        f'stroke-dasharray="10 5 4 4" opacity="0.68"/>'
        f'<path d="{d_ink_r}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{max(0.7, stroke_w * 0.38):.1f}" stroke-linecap="round" '
        f'stroke-dasharray="6 7" opacity="0.44"/>'
        "</g>"
    )


def _render_cube_smear_tail(
    x_cur: float,
    y_cur: float,
    vx: float,
    vy: float,
    cube_sz: float,
    pal: Dict[str, str],
    opacity: float,
    stroke_w: float,
) -> str:
    """Render a directional parabolic motion-smear tail trailing behind a Yutapon cube."""
    speed = math.hypot(vx, vy)
    if speed < 1.5 or opacity <= 0.03:
        return ""
    ux, uy = vx / speed, vy / speed
    tail_len = _clamp(speed * 0.96, cube_sz * 2.1, cube_sz * 4.8)
    pts: List[Tuple[float, float]] = []
    for k in range(5):
        frac = k / 4.0
        dist = tail_len * frac
        sag = (frac * frac) * cube_sz * 0.55
        pts.append((x_cur - ux * dist, y_cur - uy * dist + sag))
    return _render_parabolic_dust_ribbon(pts, cube_sz, pal, opacity, stroke_w, seed=23)


def _render_yutapon_cube(
    cx: float,
    cy: float,
    size: float,
    rx_rad: float,
    ry_rad: float,
    rz_rad: float,
    pal: Dict[str, str],
    stroke_w: float,
    opacity: float,
    aspect_y: float = 1.0,
    aspect_x: float = 1.0,
    aspect_z: float = 1.0,
    persp_d: float = 3.4,
    seed: int = 11,
    drop_shadow: bool = True,
) -> str:
    """Render a crisp 3D perspective-projected Yutapon tumbling debris block with warm-ink drop shadow.

    Projects a 3D box `(aspect_x, aspect_y, aspect_z)` through deterministic Euler
    rotations `(rx, ry, rz)` with true perspective foreshortening (`persp_d`),
    emits a crisp warm-sepia cel offset drop shadow behind the block for immediate
    2.5D anime depth, culls back-facing quads, shades visible faces against an
    upper-left key light (`lit`, `mid`, `shade`, `deep`), and finishes with mitered
    warm sepia-ink (`#2a1d14`) facet edges, chiseled fracture cracks, sunlit
    parchment-ivory (`#faf2dc`) top-edge bevels, and solar-gold blast-rim bounce.
    """
    cx_r, sx_r = math.cos(rx_rad), math.sin(rx_rad)
    cy_r, sy_r = math.cos(ry_rad), math.sin(ry_rad)
    cz_r, sz_r = math.cos(rz_rad), math.sin(rz_rad)

    rot_3d: List[Tuple[float, float, float]] = []
    proj_2d: List[Tuple[float, float]] = []
    pd = max(2.2, persp_d)
    for vx, vy, vz in _CUBE_VERTS:
        vx_s = vx * aspect_x
        vy_s = vy * aspect_y
        vz_s = vz * aspect_z
        y1 = vy_s * cx_r - vz_s * sx_r
        z1 = vy_s * sx_r + vz_s * cx_r
        x2 = vx_s * cy_r + z1 * sy_r
        z2 = -vx_s * sy_r + z1 * cy_r
        x3 = x2 * cz_r - y1 * sz_r
        y3 = x2 * sz_r + y1 * cz_r
        rot_3d.append((x3, y3, z2))
        k = pd / max(0.85, pd - z2)
        proj_2d.append((cx + x3 * size * k, cy + y3 * size * k))

    # Upper-left key light (normalized)
    lx, ly, lz = -0.44, -0.68, 0.59

    visible: List[Tuple[float, float, List[Tuple[float, float]]]] = []
    for f0, f1, f2, f3 in _CUBE_FACES:
        p0 = rot_3d[f0]
        p1 = rot_3d[f1]
        p2 = rot_3d[f2]
        p3 = rot_3d[f3]
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        wx, wy, wz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
        nx = uy * wz - uz * wy
        ny = uz * wx - ux * wz
        nz = ux * wy - uy * wx
        if nz <= 1e-4:
            continue
        n_mag = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        ndotl = (nx * lx + ny * ly + nz * lz) / n_mag
        z_avg = (p0[2] + p1[2] + p2[2] + p3[2]) * 0.25
        pts_2d = [proj_2d[f0], proj_2d[f1], proj_2d[f2], proj_2d[f3]]
        visible.append((z_avg, ndotl, pts_2d))

    if not visible:
        return ""

    visible.sort(key=lambda item: item[0])
    ndotls_sorted = sorted((item[1] for item in visible), reverse=True)
    best_ndotl = ndotls_sorted[0]
    worst_ndotl = ndotls_sorted[-1]

    elems: List[str] = [f'<g opacity="{_clamp01(opacity):.2f}">']

    # Crisp warm-ink cel offset drop shadow behind the flying Yutapon block
    if drop_shadow and size >= 6.5:
        sh_dx = max(2.2, size * 0.20)
        sh_dy = max(2.6, size * 0.24)
        elems.append(f'<g transform="translate({sh_dx:.1f} {sh_dy:.1f})" opacity="0.40">')
        for _, _, pts_2d in visible:
            elems.append(
                f'<polygon points="{_fmt_pts(pts_2d)}" fill="{INK_SEPIA_DEEP}" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(0.9, stroke_w * 0.72):.1f}" '
                f'stroke-linejoin="miter"/>'
            )
        elems.append("</g>")

    for f_idx, (_, ndotl, pts_2d) in enumerate(visible):
        if len(visible) >= 3:
            if ndotl >= best_ndotl - 1e-4:
                fill_c = pal["lit"]
                face_role = "lit"
            elif ndotl <= worst_ndotl + 1e-4:
                fill_c = pal["deep"] if ndotl < -0.10 else pal["shade"]
                face_role = "shade"
            else:
                fill_c = pal["mid"]
                face_role = "mid"
        else:
            if ndotl > 0.22:
                fill_c = pal["lit"]
                face_role = "lit"
            elif ndotl > -0.15:
                fill_c = pal["mid"]
                face_role = "mid"
            else:
                fill_c = pal["deep"]
                face_role = "shade"

        elems.append(
            f'<polygon points="{_fmt_pts(pts_2d)}" fill="{fill_c}" '
            f'stroke="{INK_SEPIA}" stroke-width="{stroke_w:.1f}" '
            f'stroke-linejoin="miter"/>'
        )

        # Crisp Yutapon top-edge parchment-ivory bevel highlight on brightest face
        if face_role == "lit":
            p_a, p_b, p_c = pts_2d[0], pts_2d[1], pts_2d[2]
            elems.append(
                f'<polyline points="{_fmt_pts([p_a, p_b, p_c])}" fill="none" '
                f'stroke="{IVORY_CORE}" stroke-width="{max(1.1, stroke_w * 0.72):.1f}" '
                f'stroke-linecap="round" stroke-linejoin="miter" opacity="0.92"/>'
            )
            if size >= 11.0:
                cx_f = sum(p[0] for p in pts_2d) * 0.25
                cy_f = sum(p[1] for p in pts_2d) * 0.25
                m_ab = ((p_a[0] + p_b[0]) * 0.5, (p_a[1] + p_b[1]) * 0.5)
                elems.append(
                    f'<line x1="{p_a[0] + (cx_f - p_a[0]) * 0.22:.1f}" '
                    f'y1="{p_a[1] + (cy_f - p_a[1]) * 0.22:.1f}" '
                    f'x2="{m_ab[0] + (cx_f - m_ab[0]) * 0.22:.1f}" '
                    f'y2="{m_ab[1] + (cy_f - m_ab[1]) * 0.22:.1f}" '
                    f'stroke="{SOLAR_GOLD}" stroke-width="{max(0.9, stroke_w * 0.50):.1f}" '
                    f'stroke-linecap="round" opacity="0.72"/>'
                )
        # Hand-drawn crayon rock-grain fracture, chisel hatch & warm blast-bounce rim on shaded face
        elif face_role == "shade" and size >= 9.0:
            c0x = (pts_2d[0][0] + pts_2d[3][0]) * 0.5
            c0y = (pts_2d[0][1] + pts_2d[3][1]) * 0.5
            c1x = (pts_2d[1][0] + pts_2d[2][0]) * 0.5
            c1y = (pts_2d[1][1] + pts_2d[2][1]) * 0.5
            hx0 = c0x + (c1x - c0x) * 0.16
            hy0 = c0y + (c1y - c0y) * 0.16
            hx1 = c0x + (c1x - c0x) * 0.80
            hy1 = c0y + (c1y - c0y) * 0.80
            elems.append(
                f'<line x1="{hx0:.1f}" y1="{hy0:.1f}" x2="{hx1:.1f}" y2="{hy1:.1f}" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(0.85, stroke_w * 0.52):.1f}" '
                f'stroke-linecap="round" opacity="0.62"/>'
            )
            q0x = pts_2d[3][0] + (pts_2d[2][0] - pts_2d[3][0]) * 0.26
            q0y = pts_2d[3][1] + (pts_2d[2][1] - pts_2d[3][1]) * 0.26
            q1x = c0x + (c1x - c0x) * 0.58
            q1y = c0y + (c1y - c0y) * 0.58
            elems.append(
                f'<line x1="{q0x:.1f}" y1="{q0y:.1f}" x2="{q1x:.1f}" y2="{q1y:.1f}" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(0.75, stroke_w * 0.42):.1f}" '
                f'stroke-linecap="round" opacity="0.48"/>'
            )
            # Warm blast-light bounce rim along lower edge
            if size >= 13.0:
                elems.append(
                    f'<line x1="{pts_2d[2][0]:.1f}" y1="{pts_2d[2][1]:.1f}" '
                    f'x2="{pts_2d[3][0]:.1f}" y2="{pts_2d[3][1]:.1f}" '
                    f'stroke="{SOLAR_GOLD}" stroke-width="{max(0.85, stroke_w * 0.48):.1f}" '
                    f'stroke-linecap="round" opacity="0.68"/>'
                )
        elif face_role == "mid" and size >= 12.0 and _hash01(seed + f_idx, 59) > 0.35:
            cx_f = sum(p[0] for p in pts_2d) * 0.25
            cy_f = sum(p[1] for p in pts_2d) * 0.25
            knx = pts_2d[0][0] + (cx_f - pts_2d[0][0]) * 0.48
            kny = pts_2d[0][1] + (cy_f - pts_2d[0][1]) * 0.48
            kn2x = knx + (pts_2d[1][0] - pts_2d[0][0]) * 0.22
            kn2y = kny + (pts_2d[1][1] - pts_2d[0][1]) * 0.22
            elems.append(
                f'<polyline points="{pts_2d[0][0]:.1f},{pts_2d[0][1]:.1f} '
                f'{knx:.1f},{kny:.1f} {kn2x:.1f},{kn2y:.1f}" fill="none" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(0.8, stroke_w * 0.46):.1f}" '
                f'stroke-linecap="round" stroke-linejoin="miter" opacity="0.58"/>'
            )

    elems.append("</g>")
    return "".join(elems)


def _render_faceted_rock_chunk(
    cx: float,
    cy: float,
    size: float,
    rot_deg: float,
    pal: Dict[str, str],
    stroke_w: float,
    opacity: float,
    seed: int = 31,
    drop_shadow: bool = True,
) -> str:
    """Render an asymmetric 4-facet chiseled warm-crayon rock chunk with warm-ink drop shadow."""
    if size < 2.5 or opacity <= 0.02:
        return ""
    v0 = (0.0, -size * (1.08 + 0.20 * _hash01(seed, 3)))
    v1 = (size * (0.88 + 0.18 * _hash01(seed, 5)), -size * 0.24)
    v2 = (size * (0.66 + 0.16 * _hash01(seed, 7)), size * 0.74)
    v3 = (-size * (0.30 + 0.14 * _hash01(seed, 11)), size * 0.92)
    v4 = (-size * (0.90 + 0.14 * _hash01(seed, 13)), -size * 0.06)
    ridge = (-size * 0.10, -size * 0.08)

    sh_svg = ""
    if drop_shadow and size >= 4.5:
        sh_dx = max(1.8, size * 0.22)
        sh_dy = max(2.0, size * 0.25)
        sh_svg = (
            f'<g transform="translate({cx + sh_dx:.1f} {cy + sh_dy:.1f}) rotate({rot_deg:.1f})" '
            f'opacity="{_clamp01(opacity) * 0.38:.2f}">'
            f'<polygon points="{_fmt_pts([v0, v1, v2, v3, v4])}" fill="{INK_SEPIA_DEEP}" stroke="none"/>'
            "</g>"
        )

    return (
        sh_svg
        + f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_deg:.1f})" opacity="{_clamp01(opacity):.2f}">'
        f'<polygon points="{_fmt_pts([v0, v1, ridge, v4])}" fill="{pal["lit"]}" '
        f'stroke="{INK_SEPIA}" stroke-width="{stroke_w:.1f}" stroke-linejoin="miter"/>'
        f'<polygon points="{_fmt_pts([v1, v2, ridge])}" fill="{pal["mid"]}" '
        f'stroke="{INK_SEPIA}" stroke-width="{stroke_w:.1f}" stroke-linejoin="miter"/>'
        f'<polygon points="{_fmt_pts([v2, v3, ridge])}" fill="{pal["deep"]}" '
        f'stroke="{INK_SEPIA}" stroke-width="{stroke_w:.1f}" stroke-linejoin="miter"/>'
        f'<polygon points="{_fmt_pts([v3, v4, ridge])}" fill="{pal["shade"]}" '
        f'stroke="{INK_SEPIA}" stroke-width="{stroke_w:.1f}" stroke-linejoin="miter"/>'
        f'<polyline points="{_fmt_pts([v4, v0, v1])}" fill="none" stroke="{IVORY_CORE}" '
        f'stroke-width="{max(0.9, stroke_w * 0.62):.1f}" stroke-linecap="round" opacity="0.86"/>'
        "</g>"
    )


def _render_directional_starburst(
    cx: float,
    cy: float,
    radius: float,
    angle_rad: float,
    pal_core: str,
    pal_mid: str,
    pal_accent: str,
    pal_ink: str,
    stroke_w: float,
    opacity: float,
    seed: int = 71,
    aspect_y: float = 1.0,
) -> str:
    """Render an asymmetrical cinema-grade directional sakuga impact starburst."""
    if radius <= 2.0 or opacity <= 0.02:
        return ""
    elems: List[str] = [f'<g opacity="{_clamp01(opacity):.2f}">']

    # Outer vermilion-accent jagged pressure crown (18 asymmetrical spikes)
    outer_pts: List[Tuple[float, float]] = []
    for i in range(18):
        a = angle_rad + (i / 18.0) * math.tau + (_hash01(i, seed) - 0.5) * 0.14
        dir_boost = 1.0 + 0.36 * max(0.0, math.cos(a - angle_rad))
        if i % 2 == 0:
            is_hero = (i % 4 == 0)
            r = radius * ((1.22 + 0.34 * _hash01(i, seed + 3)) if is_hero else (0.76 + 0.24 * _hash01(i, seed + 5))) * dir_boost
        else:
            r = radius * (0.28 + 0.12 * _hash01(i, seed + 7))
        outer_pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * aspect_y))

    elems.append(
        f'<polygon points="{_fmt_pts(outer_pts)}" fill="{pal_accent}" '
        f'stroke="{pal_ink}" stroke-width="{max(1.1, stroke_w):.1f}" stroke-linejoin="miter"/>'
    )

    # Mid solar-gold directional sunburst
    mid_pts: List[Tuple[float, float]] = []
    for i in range(16):
        a = angle_rad + (i / 16.0) * math.tau + 0.12
        dir_boost = 1.0 + 0.28 * max(0.0, math.cos(a - angle_rad))
        r = radius * ((0.88 + 0.22 * _hash01(i, seed + 11)) if i % 2 == 0 else 0.24) * dir_boost
        mid_pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * aspect_y))
    elems.append(
        f'<polygon points="{_fmt_pts(mid_pts)}" fill="{pal_mid}" '
        f'stroke="{pal_ink}" stroke-width="{max(0.85, stroke_w * 0.72):.1f}" stroke-linejoin="miter"/>'
    )

    # Blazing parchment-ivory inner shock flare
    core_pts: List[Tuple[float, float]] = []
    for i in range(12):
        a = angle_rad + (i / 12.0) * math.tau
        r = radius * ((0.58 if i % 4 == 0 else 0.42) if i % 2 == 0 else 0.16)
        core_pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * aspect_y))
    elems.append(
        f'<polygon points="{_fmt_pts(core_pts)}" fill="{pal_core}" stroke="none"/>'
    )
    elems.append("</g>")
    return "".join(elems)


# ---------------------------------------------------------------------------
# 1. impact_frame — High-Contrast Warm-Ink Sakuga 2-Frame Hit-Stop Impact Flash
# ---------------------------------------------------------------------------

def impact_frame(
    w: int,
    h: int,
    cx: float,
    cy: float,
    t: float = 0.5,
    style: str = "gold_indigo",
    uid: str = "imp",
    polarity: str = "auto",
    hit_stop_frame: int = -1,
) -> str:
    """Render a 1-2 frame cinema-grade warm-ink sakuga hit-stop impact flash.

    Produces a full-frame strictly clipped (`0..w, 0..h`) graphic impact burst
    using deep warm sepia-ink (`#2a1d14`) and blazing parchment-ivory (`#faf2dc`)
    with asymmetrical directional collision axes, vermilion-gold (`#c84228`/`#f6d47a`)
    clustered starburst jets, sweeping negative-space ink crescents, fractured
    pressure arcs, forked shock lightning, faceted debris flash silhouettes, and
    razor-tapered diagonal impact flare — zero pure black and zero pure white.
    """
    uid = _w3_uid(uid, 'imp')
    wf = max(1.0, _finite(w, 1080.0))
    hf = max(1.0, _finite(h, 1920.0))
    cx = _finite(cx, wf * 0.5)
    cy = _finite(cy, hf * 0.5)
    u = _clamp01(t)
    u_id = _clean_uid(uid, "imp")
    pal = IMPACT_STYLES.get(style, IMPACT_STYLES["gold_indigo"])
    hs_f = int(_finite(hit_stop_frame, -1.0))

    pol_norm = (polarity or "auto").strip().lower()
    if hs_f == 0:
        is_light_pol = False
    elif hs_f >= 1:
        is_light_pol = True
    elif pol_norm in ("light", "invert", "inverted"):
        is_light_pol = True
    elif pol_norm == "dark":
        is_light_pol = False
    else:
        is_light_pol = u > 0.50

    ink_col = pal.get("ink", INK_SEPIA)
    ink_deep = pal.get("bg_deep", INK_SEPIA_DEEP)
    ivory_col = pal.get("flash", IVORY_CORE)
    gold_col = pal.get("fringe_amber", SOLAR_GOLD)
    verm_col = pal.get("fringe_crimson", VERMILION)

    # Polarity-resolved high-contrast graphic roles (strictly graphic, never muddy)
    field_col = ivory_col if is_light_pol else pal["bg"]
    field_edge_col = HIGHLIGHT_CREAM if is_light_pol else ink_deep
    primary_star_col = ink_col if is_light_pol else ivory_col
    neg_cut_col = ivory_col if is_light_pol else ink_col
    needle_main = ink_col if is_light_pol else ivory_col
    needle_hot = verm_col if is_light_pol else gold_col

    max_r = _max_corner_dist(wf, hf, cx, cy) * 1.22
    min_dim = min(wf, hf)

    punch_boost = 1.10 if is_light_pol else 1.0
    pulse = (0.82 + 0.18 * math.sin(math.pi * _clamp(u * 1.15, 0.05, 0.95))) * punch_boost
    reach = (0.80 + 0.22 * _ease_out_cubic(u)) * punch_boost
    phase_rot = u * 0.18 + (0.28 if is_light_pol else 0.0)
    # Primary asymmetrical sakuga slash axis (dramatic diagonal bias)
    axis_ang = -0.36 + phase_rot * 0.55

    bg_gid = f"{u_id}_bg"
    clip_id = f"{u_id}_clip"

    cx_pct = _clamp(cx / wf * 100.0, 0.0, 100.0)
    cy_pct = _clamp(cy / hf * 100.0, 0.0, 100.0)

    parts: List[str] = [
        f'<g id="{u_id}_impact_frame">',
        "<defs>",
        f'<clipPath id="{clip_id}"><rect x="0" y="0" width="{wf:.1f}" height="{hf:.1f}"/></clipPath>',
        (
            f'<radialGradient id="{bg_gid}" cx="{cx_pct:.1f}%" cy="{cy_pct:.1f}%" r="86%">'
            f'<stop offset="0%" stop-color="{field_col}" stop-opacity="1.0"/>'
            f'<stop offset="62%" stop-color="{field_col}" stop-opacity="1.0"/>'
            f'<stop offset="100%" stop-color="{field_edge_col}" stop-opacity="1.0"/>'
            "</radialGradient>"
        ),
        "</defs>",
        f'<g clip-path="url(#{clip_id})">',
        f'<rect x="0" y="0" width="{wf:.1f}" height="{hf:.1f}" fill="url(#{bg_gid})" stroke="none"/>',
    ]

    # 1. Sweeping asymmetrical sakuga shock-crescent arcs (bold Nakamura graphic arcs)
    for ci in range(5):
        base_a = axis_ang + ci * (math.tau / 5.0) + (_hash01(ci, 141) - 0.5) * 0.34
        span = 0.68 + 0.44 * _hash01(ci, 143)
        r_arc = min_dim * (0.28 + 0.18 * _hash01(ci, 149)) * punch_boost
        thick = min_dim * (0.044 + 0.036 * _hash01(ci, 151))
        outer_arc: List[Tuple[float, float]] = []
        inner_arc: List[Tuple[float, float]] = []
        steps = 11
        for s in range(steps):
            sf = s / (steps - 1)
            a = base_a + (sf - 0.5) * span
            taper = math.sin(sf * math.pi) ** 1.15
            ro = r_arc + thick * taper
            ri = r_arc - thick * 0.42 * taper
            outer_arc.append((cx + math.cos(a) * ro, cy + math.sin(a) * ro))
            inner_arc.append((cx + math.cos(a) * ri, cy + math.sin(a) * ri))
        cres_pts = outer_arc + list(reversed(inner_arc))
        c_col = verm_col if ci % 2 == 0 else gold_col
        parts.append(
            f'<polygon points="{_fmt_pts(cres_pts)}" fill="{c_col}" '
            f'stroke="{ink_col if not is_light_pol else verm_col}" stroke-width="1.2" opacity="0.93"/>'
        )

    # 2. Directional clustered vermilion-gold starburst jets (biased along collision axis)
    num_burst_spikes = 24
    for i in range(num_burst_spikes):
        cluster_pull = 0.22 * math.sin(i * 1.05 - axis_ang)
        ang = (i / num_burst_spikes) * math.tau + phase_rot + cluster_pull + (_hash01(i, 13) - 0.5) * 0.12
        # Axis alignment boost gives an explosive directional collision punch
        axis_align = abs(math.cos(ang - axis_ang))
        is_hero = (i % 3 == 0) or (axis_align > 0.86)
        half_w = (0.044 + 0.046 * _hash01(i, 19)) if is_hero else (0.012 + 0.018 * _hash01(i, 23))
        r_in = min_dim * (0.05 + 0.06 * _hash01(i, 29))
        r_out = max_r * (
            (0.78 + 0.34 * _hash01(i, 31) + 0.16 * axis_align)
            if is_hero
            else (0.46 + 0.36 * _hash01(i, 31))
        ) * reach
        r_jag = r_in + (r_out - r_in) * (0.36 + 0.24 * _hash01(i, 37))
        jag_shift = (_hash01(i, 41) - 0.5) * 0.062

        p_in = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in)
        p_jl = (
            cx + math.cos(ang - half_w * 0.65 + jag_shift) * r_jag,
            cy + math.sin(ang - half_w * 0.65 + jag_shift) * r_jag,
        )
        p_ol = (cx + math.cos(ang - half_w) * r_out, cy + math.sin(ang - half_w) * r_out)
        p_tip = (
            cx + math.cos(ang + jag_shift * 0.32) * (r_out * 1.11),
            cy + math.sin(ang + jag_shift * 0.32) * (r_out * 1.11),
        )
        p_or = (cx + math.cos(ang + half_w) * r_out, cy + math.sin(ang + half_w) * r_out)
        p_jr = (
            cx + math.cos(ang + half_w * 0.65 + jag_shift) * r_jag,
            cy + math.sin(ang + half_w * 0.65 + jag_shift) * r_jag,
        )

        w_col = verm_col if (i % 2 == 0) else gold_col
        parts.append(
            f'<polygon points="{_fmt_pts([p_in, p_jl, p_ol, p_tip, p_or, p_jr])}" '
            f'fill="{w_col}" stroke="none" opacity="{0.96 if is_hero else 0.88:.2f}"/>'
        )
        if is_hero:
            inner_c = gold_col if (i % 2 == 0) else ivory_col
            p_il = (cx + math.cos(ang - half_w * 0.24) * (r_out * 0.74), cy + math.sin(ang - half_w * 0.24) * (r_out * 0.74))
            p_ir = (cx + math.cos(ang + half_w * 0.24) * (r_out * 0.74), cy + math.sin(ang + half_w * 0.24) * (r_out * 0.74))
            parts.append(
                f'<polygon points="{_fmt_pts([p_in, p_il, p_tip, p_ir])}" '
                f'fill="{inner_c}" stroke="none" opacity="0.94"/>'
            )

    # 3. Primary high-contrast jagged sakuga starburst (ivory on sepia OR sepia-ink on ivory)
    num_outer = 28
    outer_pts: List[Tuple[float, float]] = []
    for i in range(num_outer * 2):
        ang = (i / (num_outer * 2)) * math.tau + phase_rot
        jitter = (_hash01(i, 11) - 0.5) * 0.088
        a = ang + jitter
        if i % 2 == 0:
            axis_b = 0.22 * (abs(math.cos(a - axis_ang)) ** 2)
            is_mega = (i % 4 == 0)
            spike_scale = (
                (0.70 + 0.40 * _hash01(i, 17) + axis_b)
                if is_mega
                else (0.30 + 0.28 * _hash01(i, 17) + axis_b * 0.5)
            )
            r = max_r * spike_scale * reach
        else:
            val_scale = 0.085 + 0.110 * _hash01(i, 23)
            r = min_dim * val_scale * pulse
        outer_pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))

    parts.append(
        f'<polygon points="{_fmt_pts(outer_pts)}" fill="{primary_star_col}" '
        f'stroke="{ink_col if not is_light_pol else verm_col}" stroke-width="2.8" '
        f'stroke-linejoin="miter" opacity="0.98"/>'
    )

    # 4. Bold asymmetrical negative-space perimeter claws slicing fiercely inward
    num_claws = 18
    for i in range(num_claws):
        base_a = (i / num_claws) * math.tau + phase_rot * 0.8 + (_hash01(i, 43) - 0.5) * 0.22
        half_w = 0.036 + 0.052 * _hash01(i, 47)
        inner_r = min_dim * (0.15 + 0.19 * _hash01(i, 53))
        mid_r = min_dim * (0.38 + 0.18 * _hash01(i, 59))
        outer_r = max_r * 1.12
        kink = (_hash01(i, 61) - 0.5) * 0.068

        p_tip = (cx + math.cos(base_a) * inner_r, cy + math.sin(base_a) * inner_r)
        p_ml = (cx + math.cos(base_a - half_w * 0.40 + kink) * mid_r, cy + math.sin(base_a - half_w * 0.40 + kink) * mid_r)
        p_ol = (cx + math.cos(base_a - half_w) * outer_r, cy + math.sin(base_a - half_w) * outer_r)
        p_or = (cx + math.cos(base_a + half_w) * outer_r, cy + math.sin(base_a + half_w) * outer_r)
        p_mr = (cx + math.cos(base_a + half_w * 0.40 + kink) * mid_r, cy + math.sin(base_a + half_w * 0.40 + kink) * mid_r)
        parts.append(
            f'<polygon points="{_fmt_pts([p_tip, p_ml, p_ol, p_or, p_mr])}" '
            f'fill="{neg_cut_col}" stroke="none" opacity="0.97"/>'
        )
        if i % 2 == 0:
            edge_c = gold_col if (i % 4 == 0) else verm_col
            parts.append(
                f'<polyline points="{_fmt_pts([p_tip, p_ml, p_ol])}" fill="none" '
                f'stroke="{edge_c}" stroke-width="2.6" stroke-linecap="round" '
                f'stroke-linejoin="miter" opacity="0.92"/>'
            )

    # 5. Crisp radiating sakuga impact needles (clustered razor-sharp tapered darts)
    num_needles = 46
    for i in range(num_needles):
        cluster_bias = 0.14 * math.sin(i * 1.45 - axis_ang)
        na = (i / num_needles) * math.tau + phase_rot * 1.3 + cluster_bias + (_hash01(i, 67) - 0.5) * 0.07
        r_start = min_dim * (0.07 + 0.14 * _hash01(i, 71))
        r_end = max_r * (0.50 + 0.52 * _hash01(i, 73)) * reach
        r_shoulder = r_start + (r_end - r_start) * 0.14
        half_n = 0.0050 + 0.0080 * _hash01(i, 79)

        p0 = (cx + math.cos(na) * r_start, cy + math.sin(na) * r_start)
        pl = (cx + math.cos(na - half_n) * r_shoulder, cy + math.sin(na - half_n) * r_shoulder)
        pt = (cx + math.cos(na) * r_end, cy + math.sin(na) * r_end)
        pr = (cx + math.cos(na + half_n) * r_shoulder, cy + math.sin(na + half_n) * r_shoulder)

        if i % 4 == 0:
            n_col = needle_hot
        elif i % 4 == 2:
            n_col = gold_col if not is_light_pol else ink_col
        else:
            n_col = needle_main
        parts.append(
            f'<polygon points="{_fmt_pts([p0, pl, pt, pr])}" fill="{n_col}" '
            f'stroke="none" opacity="{0.88 + 0.11 * _hash01(i, 83):.2f}"/>'
        )

    # 6. Fractured jagged shockwave crescent arcs (nested inner + outer pressure rings)
    ring_r = min_dim * (0.21 + 0.18 * _ease_out_quad(u))
    for ai in range(7):
        a0 = (ai / 7.0) * math.tau + phase_rot * 0.9 + (_hash01(ai, 163) - 0.5) * 0.24
        a_span = 0.36 + 0.36 * _hash01(ai, 167)
        rr = ring_r * (0.88 + 0.32 * (ai % 2))
        arc_w = max(3.2, min_dim * (0.017 + 0.012 * _hash01(ai, 173)))
        oa: List[Tuple[float, float]] = []
        ia: List[Tuple[float, float]] = []
        for s in range(9):
            sf = s / 8.0
            a = a0 + sf * a_span
            tap = math.sin(sf * math.pi)
            jag_r = (0.08 if s % 2 == 1 else -0.04) * arc_w
            oa.append((cx + math.cos(a) * (rr + arc_w * tap + jag_r), cy + math.sin(a) * (rr + arc_w * tap + jag_r)))
            ia.append((cx + math.cos(a) * (rr - arc_w * 0.42 * tap), cy + math.sin(a) * (rr - arc_w * 0.42 * tap)))
        arc_col = ink_col if (is_light_pol and ai % 2 == 0) else (verm_col if ai % 2 == 1 else gold_col)
        parts.append(
            f'<polygon points="{_fmt_pts(oa + list(reversed(ia)))}" fill="{arc_col}" '
            f'stroke="{ink_col if not is_light_pol else ivory_col}" stroke-width="1.3" opacity="0.95"/>'
        )

    # 7. High-contrast graphic impact eye (jagged vermilion-gold collar + blinding ivory core)
    core_r = min_dim * (0.15 + 0.045 * pulse)
    collar_pts: List[Tuple[float, float]] = []
    for si in range(22):
        sa = (si / 22.0) * math.tau + phase_rot * 0.5
        ax_b = 0.22 * abs(math.cos(sa - axis_ang))
        sr = core_r * (
            (1.30 + 0.26 * _hash01(si, 179) + ax_b)
            if si % 2 == 0
            else (0.72 + 0.14 * _hash01(si, 181))
        )
        collar_pts.append((cx + math.cos(sa) * sr, cy + math.sin(sa) * sr))
    if is_light_pol:
        parts.append(
            f'<polygon points="{_fmt_pts(collar_pts)}" fill="{ink_col}" '
            f'stroke="{verm_col}" stroke-width="3.2" stroke-linejoin="miter" opacity="0.97"/>'
        )
        inner_star: List[Tuple[float, float]] = []
        for si in range(16):
            sa = (si / 16.0) * math.tau + axis_ang
            sr = core_r * (0.82 if si % 2 == 0 else 0.52)
            inner_star.append((cx + math.cos(sa) * sr, cy + math.sin(sa) * sr))
        parts.append(
            f'<polygon points="{_fmt_pts(inner_star)}" fill="{ivory_col}" '
            f'stroke="{gold_col}" stroke-width="2.6" stroke-linejoin="miter" opacity="0.99"/>'
        )
    else:
        parts.append(
            f'<polygon points="{_fmt_pts(collar_pts)}" fill="{verm_col}" '
            f'stroke="{ink_col}" stroke-width="2.6" stroke-linejoin="miter" opacity="0.97"/>'
        )
        gold_pts: List[Tuple[float, float]] = []
        for si in range(18):
            sa = (si / 18.0) * math.tau + phase_rot * 0.7 + 0.15
            sr = core_r * (1.06 if si % 2 == 0 else 0.54)
            gold_pts.append((cx + math.cos(sa) * sr, cy + math.sin(sa) * sr))
        parts.append(
            f'<polygon points="{_fmt_pts(gold_pts)}" fill="{gold_col}" '
            f'stroke="{ink_col}" stroke-width="1.8" stroke-linejoin="miter" opacity="0.98"/>'
        )
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{core_r * 0.48:.1f}" '
            f'fill="{ivory_col}" stroke="none" opacity="0.99"/>'
        )

    # 8. Branched forked high-contrast shock-lightning cracks radiating from (cx, cy)
    num_cracks = 10
    for i in range(num_cracks):
        ang = (i / num_cracks) * math.tau + phase_rot * 0.6 + (_hash01(i, 89) - 0.5) * 0.28
        crack_len = max_r * (0.48 + 0.46 * _hash01(i, 97)) * reach
        segs = 6
        pts_c: List[Tuple[float, float]] = [(cx, cy)]
        perp_x, perp_y = -math.sin(ang), math.cos(ang)
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        for s in range(1, segs + 1):
            frac = s / segs
            cur_r = crack_len * frac
            jag = (_hash01(i * 13 + s, 101) - 0.5) * min_dim * 0.090 * (0.32 + 0.68 * frac)
            pts_c.append((cx + cos_a * cur_r + perp_x * jag, cy + sin_a * cur_r + perp_y * jag))

        d_main = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts_c)
        border_c = ivory_col if is_light_pol else ink_col
        core_c = ink_col if (is_light_pol and i % 2 == 0) else (verm_col if is_light_pol else gold_col)
        hot_c = ivory_col if not is_light_pol else gold_col
        parts.append(
            f'<path d="{d_main}" fill="none" stroke="{border_c}" '
            f'stroke-width="6.4" stroke-linecap="round" stroke-linejoin="miter" opacity="0.88"/>'
        )
        parts.append(
            f'<path d="{d_main}" fill="none" stroke="{core_c}" '
            f'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="miter" opacity="0.98"/>'
        )
        parts.append(
            f'<path d="{d_main}" fill="none" stroke="{hot_c}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="miter" opacity="0.96"/>'
        )
        # Secondary forked lightning branch splitting off mid-bolt
        if i % 2 == 0 and len(pts_c) >= 4:
            fork_orig = pts_c[3]
            fork_ang = ang + (0.42 if i % 4 == 0 else -0.44)
            f_len = crack_len * 0.34
            f_mid = (
                fork_orig[0] + math.cos(fork_ang) * f_len * 0.55 - math.sin(fork_ang) * min_dim * 0.025,
                fork_orig[1] + math.sin(fork_ang) * f_len * 0.55 + math.cos(fork_ang) * min_dim * 0.025,
            )
            f_tip = (
                fork_orig[0] + math.cos(fork_ang) * f_len,
                fork_orig[1] + math.sin(fork_ang) * f_len,
            )
            d_fork = f"M {fork_orig[0]:.1f} {fork_orig[1]:.1f} L {f_mid[0]:.1f} {f_mid[1]:.1f} L {f_tip[0]:.1f} {f_tip[1]:.1f}"
            parts.append(
                f'<path d="{d_fork}" fill="none" stroke="{border_c}" stroke-width="4.2" stroke-linejoin="miter" opacity="0.82"/>'
            )
            parts.append(
                f'<path d="{d_fork}" fill="none" stroke="{core_c}" stroke-width="2.0" stroke-linejoin="miter" opacity="0.96"/>'
            )

    # 9. Kinetic sakuga ink-splatter diamond shards & faceted flash debris silhouettes
    for k in range(20):
        ka = (k / 20.0) * math.tau + phase_rot * 1.4 + (_hash01(k, 191) - 0.5) * 0.26
        kr = min_dim * (0.20 + 0.38 * _hash01(k, 193)) * reach
        kx = cx + math.cos(ka) * kr
        ky = cy + math.sin(ka) * kr
        k_len = min_dim * (0.020 + 0.028 * _hash01(k, 197))
        k_wid = k_len * (0.44 if k % 4 == 0 else 0.30)
        ca, sa = math.cos(ka), math.sin(ka)
        pa, pb = -sa, ca
        sh_pts = [
            (kx + ca * k_len, ky + sa * k_len),
            (kx + pa * k_wid, ky + pb * k_wid),
            (kx - ca * k_len * 0.72, ky - sa * k_len * 0.72),
            (kx - pa * k_wid, ky - pb * k_wid),
        ]
        s_col = ink_col if (is_light_pol and k % 3 != 0) else (ivory_col if k % 3 == 0 else (verm_col if k % 3 == 1 else gold_col))
        parts.append(
            f'<polygon points="{_fmt_pts(sh_pts)}" fill="{s_col}" stroke="{ink_col}" stroke-width="1.2" opacity="0.95"/>'
        )

    # 10. Asymmetrical razor-tapered diagonal sakuga impact slash-flare at origin
    slash_r_main = min_dim * (0.44 + 0.10 * pulse)
    slash_r_cross = min_dim * (0.24 + 0.06 * pulse)
    slash_r_diag = min_dim * (0.17 + 0.04 * pulse)
    slash_w_main = min_dim * 0.032
    slash_w_sub = min_dim * 0.018
    star_col = ivory_col if not is_light_pol else verm_col
    star_stroke = ink_col if not is_light_pol else ivory_col

    flare_specs = (
        (axis_ang, slash_r_main, slash_w_main),
        (axis_ang + math.pi * 0.5, slash_r_cross, slash_w_sub * 1.15),
        (axis_ang + math.pi * 0.24, slash_r_diag, slash_w_sub * 0.85),
        (axis_ang - math.pi * 0.26, slash_r_diag * 0.92, slash_w_sub * 0.85),
    )
    for rad, r_len, sw_f in flare_specs:
        ca, sa = math.cos(rad), math.sin(rad)
        pa, pb = -sa, ca
        s_pts = [
            (cx + ca * r_len * 1.08, cy + sa * r_len * 1.08),
            (cx + pa * sw_f, cy + pb * sw_f),
            (cx - ca * r_len * 0.94, cy - sa * r_len * 0.94),
            (cx - pa * sw_f, cy - pb * sw_f),
        ]
        parts.append(
            f'<polygon points="{_fmt_pts(s_pts)}" fill="{star_col}" '
            f'stroke="{star_stroke}" stroke-width="1.8" stroke-linejoin="miter" opacity="0.99"/>'
        )
    # Blazing inner pinpoint core
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{min_dim * 0.042 * pulse:.1f}" '
        f'fill="{ivory_col}" stroke="{gold_col}" stroke-width="2.0" opacity="0.99"/>'
    )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. speed_lines_radial — Tapered Hand-Drawn Manga/Anime Speed Streaks
# ---------------------------------------------------------------------------

def speed_lines_radial(
    w: int,
    h: int,
    cx: float,
    cy: float,
    t: float = 0.0,
    intensity: float = 0.8,
    tone: str = "ink",
    caption_safe_y: float = 0.84,
    uid: str = "spd",
) -> str:
    """Render tapered hand-drawn radial anime speed lines converging toward `(cx, cy)`.

    Leaves the center subject clear, stops cleanly above `h * caption_safe_y`,
    and clips cleanly inside the frame border (inset by 4px on all sides).
    """
    uid = _w3_uid(uid, 'spd')
    wf = max(12.0, _finite(w, 1080.0))
    hf = max(12.0, _finite(h, 1920.0))
    cx = _finite(cx, wf * 0.5)
    cy = _finite(cy, hf * 0.5)
    tf = _finite_t(t)
    inten = _clamp(intensity, 0.1, 1.0)
    safe_y = _clamp(caption_safe_y, 0.25, 1.0)
    u_id = _clean_uid(uid, "spd")
    pal = SPEED_LINE_TONES.get(tone, SPEED_LINE_TONES["ink"])

    inset = 4.0
    clip_x = inset
    clip_y = inset
    clip_w = max(1.0, wf - 2.0 * inset)
    bottom_limit = min(hf - inset, hf * safe_y)
    clip_h = max(1.0, bottom_limit - inset)

    clip_id = f"{u_id}_clip"
    max_r = _max_corner_dist(wf, hf, cx, cy) * 1.15
    min_dim = min(wf, hf)

    clear_rx = wf * (0.31 - 0.08 * inten)
    clear_ry = hf * (0.32 - 0.08 * inten)

    num_streaks = int(round(36 + 44 * inten))
    frame_step = int(math.floor(tf * 12.0)) % 12

    parts: List[str] = [
        f'<g id="{u_id}_speed_lines">',
        "<defs>",
        (
            f'<clipPath id="{clip_id}">'
            f'<rect x="{clip_x:.1f}" y="{clip_y:.1f}" width="{clip_w:.1f}" height="{clip_h:.1f}"/>'
            "</clipPath>"
        ),
        "</defs>",
        f'<g clip-path="url(#{clip_id})">',
    ]

    for i in range(num_streaks):
        base_ang = (i / num_streaks) * math.tau
        jitter_ang = (_hash01(i, 101 + (frame_step % 3)) - 0.5) * (math.tau / num_streaks) * 0.72
        ang = base_ang + jitter_ang

        cos_a = math.cos(ang)
        sin_a = math.sin(ang)
        perp_x = -sin_a
        perp_y = cos_a

        clear_r = math.hypot(clear_rx * cos_a, clear_ry * sin_a)
        pulse_jitter = 0.08 * math.sin(math.tau * 2.0 * tf + i * 1.7)
        reach_mult = 0.90 + 0.58 * _hash01(i, 107 + (frame_step % 4)) + pulse_jitter
        r_tip = max(min_dim * 0.16, clear_r * reach_mult)
        r_outer = max_r

        if r_tip >= r_outer - 8.0:
            continue

        is_bold = _hash01(i, 113) > 0.62
        base_half_w = (4.8 + 7.5 * _hash01(i, 127) if is_bold else 1.8 + 3.4 * _hash01(i, 131)) * (0.65 + 0.55 * inten)
        r_mid = r_tip + (r_outer - r_tip) * 0.45
        wobble = (_hash01(i, 137) - 0.5) * 3.2
        mid_half_w = base_half_w * 0.36

        tx = cx + cos_a * r_tip
        ty = cy + sin_a * r_tip
        ml_x = cx + cos_a * r_mid + perp_x * (mid_half_w + wobble)
        ml_y = cy + sin_a * r_mid + perp_y * (mid_half_w + wobble)
        mr_x = cx + cos_a * r_mid - perp_x * (mid_half_w - wobble)
        mr_y = cy + sin_a * r_mid - perp_y * (mid_half_w - wobble)
        ol_x = cx + cos_a * r_outer + perp_x * base_half_w
        ol_y = cy + sin_a * r_outer + perp_y * base_half_w
        or_x = cx + cos_a * r_outer - perp_x * base_half_w
        or_y = cy + sin_a * r_outer - perp_y * base_half_w

        col = pal["primary"] if (is_bold or i % 3 != 0) else pal["secondary"]
        op = (0.58 + 0.34 * _hash01(i, 139)) * (0.65 + 0.35 * inten)

        d = (
            f"M {tx:.1f} {ty:.1f} "
            f"Q {ml_x:.1f} {ml_y:.1f} {ol_x:.1f} {ol_y:.1f} "
            f"L {or_x:.1f} {or_y:.1f} "
            f"Q {mr_x:.1f} {mr_y:.1f} {tx:.1f} {ty:.1f} Z"
        )
        parts.append(f'<path d="{d}" fill="{col}" stroke="none" opacity="{op:.2f}"/>')

        if is_bold:
            ang2 = ang + (0.011 if i % 2 == 0 else -0.011)
            r_tip2 = r_tip * (1.06 + 0.08 * _hash01(i, 149))
            x1 = cx + math.cos(ang2) * r_tip2
            y1 = cy + math.sin(ang2) * r_tip2
            x2 = cx + math.cos(ang2) * r_outer
            y2 = cy + math.sin(ang2) * r_outer
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{pal["edge"]}" stroke-width="1.3" stroke-linecap="round" opacity="{op * 0.55:.2f}"/>'
            )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. focus_burst — Dramatic Anime Reveal Sunburst Wedges
# ---------------------------------------------------------------------------

def focus_burst(
    w: int,
    h: int,
    cx: float,
    cy: float,
    t: float = 0.5,
    rays: int = 24,
    tone: str = "gold",
    uid: str = "foc",
) -> str:
    """Render dramatic anime reveal sunburst wedges with warm-crayon gradients."""
    uid = _w3_uid(uid, 'foc')
    wf = max(1.0, _finite(w, 1080.0))
    hf = max(1.0, _finite(h, 1920.0))
    cx = _finite(cx, wf * 0.5)
    cy = _finite(cy, hf * 0.5)
    n_rays = max(6, min(72, int(_finite(rays, 24.0))))
    u = _finite_t(t)
    u_id = _clean_uid(uid, "foc")
    pal = FOCUS_BURST_TONES.get(tone, FOCUS_BURST_TONES["gold"])

    max_r = _max_corner_dist(wf, hf, cx, cy) * 1.10
    min_dim = min(wf, hf)
    breathe = 0.92 + 0.12 * math.sin(u * math.tau)
    rot_offset = u * 0.24

    clip_id = f"{u_id}_clip"
    halo_gid = f"{u_id}_halo"
    ray_gid_a = f"{u_id}_raya"
    ray_gid_b = f"{u_id}_rayb"

    parts: List[str] = [
        f'<g id="{u_id}_focus_burst">',
        "<defs>",
        f'<clipPath id="{clip_id}"><rect x="0" y="0" width="{wf:.1f}" height="{hf:.1f}"/></clipPath>',
        (
            f'<radialGradient id="{halo_gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.88"/>'
            f'<stop offset="42%" stop-color="{pal["mid"]}" stop-opacity="0.46"/>'
            f'<stop offset="78%" stop-color="{pal["outer"]}" stop-opacity="0.16"/>'
            f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
        ),
        (
            f'<radialGradient id="{ray_gid_a}" gradientUnits="userSpaceOnUse" '
            f'cx="{cx:.1f}" cy="{cy:.1f}" r="{max_r * 0.92:.1f}">'
            f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.92"/>'
            f'<stop offset="32%" stop-color="{pal["mid"]}" stop-opacity="0.72"/>'
            f'<stop offset="76%" stop-color="{pal["outer"]}" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.06"/>'
            "</radialGradient>"
        ),
        (
            f'<radialGradient id="{ray_gid_b}" gradientUnits="userSpaceOnUse" '
            f'cx="{cx:.1f}" cy="{cy:.1f}" r="{max_r * 0.85:.1f}">'
            f'<stop offset="0%" stop-color="{pal["accent"]}" stop-opacity="0.78"/>'
            f'<stop offset="45%" stop-color="{pal["mid"]}" stop-opacity="0.48"/>'
            f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
        ),
        "</defs>",
        f'<g clip-path="url(#{clip_id})">',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{min_dim * 0.52 * breathe:.1f}" fill="url(#{halo_gid})" stroke="none"/>',
    ]

    step = math.tau / n_rays
    for i in range(n_rays):
        ang = i * step + rot_offset + (_hash01(i, 211) - 0.5) * step * 0.18
        is_major = (i % 2 == 0)
        half_ang = step * (0.24 if is_major else 0.14) * (0.85 + 0.30 * _hash01(i, 223))
        ray_len = max_r * ((0.78 + 0.24 * _hash01(i, 227)) if is_major else (0.50 + 0.26 * _hash01(i, 229))) * breathe
        r_inner = min_dim * 0.04
        r_shoulder = ray_len * 0.62

        p0 = (cx + math.cos(ang) * r_inner, cy + math.sin(ang) * r_inner)
        pl = (cx + math.cos(ang - half_ang) * r_shoulder, cy + math.sin(ang - half_ang) * r_shoulder)
        pt = (cx + math.cos(ang) * ray_len, cy + math.sin(ang) * ray_len)
        pr = (cx + math.cos(ang + half_ang) * r_shoulder, cy + math.sin(ang + half_ang) * r_shoulder)

        fill_ref = f"url(#{ray_gid_a})" if is_major else f"url(#{ray_gid_b})"
        op = 0.86 if is_major else 0.62
        stroke_attr = f'stroke="{pal["edge"]}" stroke-width="0.9" stroke-opacity="0.24"' if is_major else 'stroke="none"'
        parts.append(
            f'<polygon points="{_fmt_pts([p0, pl, pt, pr])}" fill="{fill_ref}" {stroke_attr} opacity="{op:.2f}"/>'
        )

    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{min_dim * 0.17 * breathe:.1f}" '
        f'fill="{pal["core"]}" opacity="0.68" stroke="none"/>'
    )
    for k in range(12):
        ma = (k / 12.0) * math.tau + rot_offset * 1.4
        mr = min_dim * (0.14 + 0.26 * _hash01(k, 239)) * breathe
        mx = cx + math.cos(ma) * mr
        my = cy + math.sin(ma) * mr
        rad = 2.4 + 3.6 * _hash01(k, 241)
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rad:.1f}" '
            f'fill="{pal["accent"]}" stroke="{pal["edge"]}" stroke-width="0.7" opacity="0.78"/>'
        )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4. dash_afterimage — Stepped Translucent Ghost Echoes with Silhouette Wash
# ---------------------------------------------------------------------------

def _strip_full_svg_wrapper(svg_text: str, fallback_fill: str, fallback_stroke: str) -> str:
    """Strip full-document SVG wrappers and <defs> so dash_afterimage never clones nested <svg>."""
    s = (svg_text or "").strip()
    if not s:
        return ""
    s = re.sub(r"<\?xml\b[^>]*\?>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"<!DOCTYPE\b[^>]*>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"<defs\b[^>]*>.*?</defs>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"<defs\b[^>]*/>", "", s, flags=re.IGNORECASE)
    s = re.sub(r"<style\b[^>]*>.*?</style>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"</?svg\b[^>]*>", "", s, flags=re.IGNORECASE | re.DOTALL)
    # Remove dangling filter/clip-path/mask refs and replace stripped gradient url(#...) refs
    s = re.sub(
        r"""\s+(?:filter|clip-path|mask)\s*=\s*["']url\(#[^"']*\)["']""",
        "",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r"""(\bfill\s*=\s*)["']url\(#[^"']*\)["']""",
        rf'\1"{fallback_fill}"',
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r"""(\bstroke\s*=\s*)["']url\(#[^"']*\)["']""",
        rf'\1"{fallback_stroke}"',
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(r"\b(?:filter|clip-path|mask)\s*:\s*url\(#[^)]*\)\s*;?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"(\bfill\s*:\s*)url\(#[^)]*\)", rf"\1{fallback_fill}", s, flags=re.IGNORECASE)
    s = re.sub(r"(\bstroke\s*:\s*)url\(#[^)]*\)", rf"\1{fallback_stroke}", s, flags=re.IGNORECASE)
    return s.strip()


def dash_afterimage(
    actor_svg: str,
    dx: float = -36.0,
    dy: float = 0.0,
    copies: int = 3,
    tone: str = "saffron",
    uid: str = "dash",
) -> str:
    """Render `copies` (2-4) translucent stepped ghost echoes of `actor_svg`."""
    uid = _w3_uid(uid, 'dash')
    dx = _finite(dx, -36.0)
    dy = _finite(dy, 0.0)
    n_copies = max(2, min(4, int(_finite(copies, 3.0))))
    u_id = _clean_uid(uid, "dash")
    pal = AFTERIMAGE_TONES.get(tone, AFTERIMAGE_TONES["saffron"])
    opacities = (0.38, 0.24, 0.14, 0.08)

    body = _strip_full_svg_wrapper(actor_svg or "", pal["tint"], pal["edge"])
    parts: List[str] = [f'<g id="{u_id}_dash_afterimage">']

    for idx in range(n_copies, 0, -1):
        op = opacities[idx - 1]
        ox = float(dx) * idx
        oy = float(dy) * idx
        tint_strength = _clamp(0.52 + 0.12 * idx, 0.50, 0.88)
        echo_svg = _retarget_svg_ids(body, f"{u_id}_c{idx}")
        echo_svg = _tint_svg_hex_colors(echo_svg, pal["tint"], tint_strength)

        parts.append(
            f'<g id="{u_id}_echo_{idx}" transform="translate({ox:.2f} {oy:.2f})" opacity="{op:.2f}">'
            f"{echo_svg}"
            "</g>"
        )

    vec_len = math.hypot(dx, dy)
    if vec_len > 1.0:
        ux, uy = dx / vec_len, dy / vec_len
        px, py = -uy, ux
        for k in range(3):
            lat = (k - 1) * 18.0
            start_x = ux * (vec_len * 0.45) + px * lat
            start_y = uy * (vec_len * 0.45) + py * lat
            end_x = ux * (vec_len * (n_copies + 0.35)) + px * lat
            end_y = uy * (vec_len * (n_copies + 0.35)) + py * lat
            w_op = 0.34 - 0.06 * abs(k - 1)
            parts.append(
                f'<line x1="{start_x:.1f}" y1="{start_y:.1f}" x2="{end_x:.1f}" y2="{end_y:.1f}" '
                f'stroke="{pal["wisp"]}" stroke-width="{3.0 - 0.5 * abs(k - 1):.1f}" '
                f'stroke-linecap="round" opacity="{w_op:.2f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. yutapon_debris_burst — 3D Perspective Yutapon Cubes & Faceted Rock Eruption
# ---------------------------------------------------------------------------

def yutapon_debris_burst(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "terracotta",
    view: str = "3/4",
    count: int = 12,
    direction_deg: float = -90.0,
    spread_deg: float = 150.0,
    uid: str = "yut",
) -> str:
    """Render a cinema-grade Yutapon tumbling debris cube & faceted rock eruption.

    Features:
      - Hero-to-splinter scale hierarchy (~30% monolithic hero stone slabs with
        chiseled fractures, warm-ivory bevels, blast-bounce rims, and crisp
        warm-ink cel drop shadows + two-layer grounded cast shadows).
      - Directional eruption starburst & jagged ground fracture lines at origin.
      - True parabolic ballistic trajectories with curved billowing ochre dust ribbons.
      - View-aware depth & foreshortening across `front`, `3/4`, and `side`.
    """
    uid = _w3_uid(uid, "yut")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 960.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    n_cubes = max(4, min(28, int(_finite(count, 12.0))))
    dir_rad = math.radians(_finite(direction_deg, -90.0))
    spread_rad = math.radians(_clamp(_finite(spread_deg, 150.0), 25.0, 360.0))
    v_mode = _norm_view(view)
    u_id = _clean_uid(uid, "yut")
    pal = DEBRIS_TONES.get(tone, DEBRIS_TONES["terracotta"])

    fade = _clamp(1.0 - max(0.0, (u - 0.76) / 0.24), 0.14, 1.0)
    exp = _ease_out_cubic(u)

    if v_mode == "side":
        persp = 0.20
        horiz_mult = 1.24
        lift_mult = 1.14
    elif v_mode == "front":
        persp = 0.50
        horiz_mult = 0.94
        lift_mult = 1.10
    else:
        persp = 0.34
        horiz_mult = 1.04
        lift_mult = 1.06

    parts: List[str] = [f'<g id="{u_id}_yutapon_debris_burst">']
    sw_c = max(1.3, 2.2 * sc)

    # 1. Eruption fracture crater, jagged ground cracks & directional impact starburst
    if u > 0.01:
        collar_rx = (40.0 + 68.0 * exp) * sc * horiz_mult
        collar_ry = collar_rx * persp
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + 2.0 * sc:.1f}" rx="{collar_rx * 1.12:.1f}" ry="{collar_ry * 1.14:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.26 * fade:.2f}" stroke="none"/>'
        )
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + 1.5 * sc:.1f}" rx="{collar_rx * 0.76:.1f}" ry="{collar_ry * 0.78:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.52 * fade:.2f}" stroke="none"/>'
        )
        # Jagged tapered ground cracks radiating from eruption base
        for ci in range(6):
            ca = (ci / 6.0) * math.tau + 0.3 + (_hash01(ci, 801) - 0.5) * 0.32
            clen = collar_rx * (0.95 + 0.42 * _hash01(ci, 803))
            m_ang = ca + (_hash01(ci, 805) - 0.5) * 0.22
            p0 = (cx, cy)
            p1 = (cx + math.cos(m_ang) * clen * 0.52, cy + math.sin(m_ang) * clen * 0.52 * persp)
            p2 = (cx + math.cos(ca) * clen, cy + math.sin(ca) * clen * persp)
            parts.append(
                f'<polyline points="{_fmt_pts([p0, p1, p2])}" fill="none" stroke="{INK_SEPIA}" '
                f'stroke-width="{max(1.2, 2.3 * sc):.1f}" stroke-linecap="round" opacity="{0.82 * fade:.2f}"/>'
            )

        # Directional origin impact starburst flash (strongest in early-to-mid burst)
        flash_op = _clamp(1.0 - u * 1.15, 0.16, 0.94)
        star_r = (32.0 + 38.0 * (1.0 - 0.45 * u)) * sc
        parts.append(
            _render_directional_starburst(
                cx, cy - 6.0 * sc, star_r, dir_rad,
                IVORY_CORE, SOLAR_GOLD, VERMILION, INK_SEPIA,
                stroke_w=max(1.0, 1.6 * sc), opacity=flash_op, seed=809, aspect_y=0.82,
            )
        )

        # Cohesive multi-tier scalloped dust collar hugging the fracture base
        for bi in range(5):
            bf = (bi / 4.0) * 2.0 - 1.0
            bx = cx + bf * collar_rx * 0.76
            by = cy - (8.0 + 16.0 * exp) * sc * (1.0 - 0.22 * abs(bf))
            br = (20.0 + 15.0 * _hash01(bi, 811)) * sc * (0.72 + 0.48 * exp) * (1.12 if bi in (1, 2, 3) else 0.88)
            parts.append(
                _render_scalloped_dust_cloud(
                    bx, by, br, br * 0.72, pal, max(0.95, sw_c * 0.68),
                    opacity=0.78 * fade, seed=820 + bi * 11, lobes=7, include_swirl=(bi in (1, 2, 3)),
                )
            )

    # True parabolic trajectory evaluator for each debris piece
    def _eval_arc(
        u_val: float,
        az_ang: float,
        horiz_v: float,
        up_v: float,
        grav: float,
        dir_bias_x: float,
        dir_bias_y: float,
    ) -> Tuple[float, float, float]:
        uv = max(0.0, u_val)
        gx = cx + (math.cos(az_ang) * horiz_v + dir_bias_x) * uv
        gy = cy + (math.sin(az_ang) * horiz_v * persp + dir_bias_y) * uv
        lift = max(0.0, up_v * uv - 0.5 * grav * uv * uv)
        return (gx, gy - lift, gy)

    bias_x = math.cos(dir_rad) * 34.0 * sc if abs(math.cos(dir_rad)) > 0.15 else 0.0
    bias_y = 0.0

    # Collect depth-sorted Yutapon cubes + faceted rock chunks
    items: List[Tuple[float, str, str, str, str]] = []
    for i in range(n_cubes):
        if spread_rad >= math.tau - 0.05:
            az = (i / n_cubes) * math.tau + 0.15 + (_hash01(i, 839) - 0.5) * 0.28
        else:
            frac_s = (i / max(1, n_cubes - 1)) - 0.5
            az = dir_rad + frac_s * spread_rad + (_hash01(i, 839) - 0.5) * 0.22

        is_hero = (i % 3 == 0)
        horiz_v = (104.0 + 196.0 * _hash01(i, 853)) * sc * horiz_mult
        up_v = (245.0 + 270.0 * _hash01(i, 857)) * sc * lift_mult
        grav = (315.0 + 185.0 * _hash01(i, 859)) * sc * lift_mult

        px, py, gy = _eval_arc(u, az, horiz_v, up_v, grav, bias_x, bias_y)
        lift_now = max(0.0, gy - py)

        # Sample 6 points backward along the true parabolic arc for the ochre dust ribbon
        trail_pts: List[Tuple[float, float]] = []
        du_span = min(u, 0.26 + 0.12 * _hash01(i, 863))
        if du_span > 0.015:
            for k in range(6):
                uk = max(0.0, u - du_span * (k / 5.0))
                tx, ty, _ = _eval_arc(uk, az, horiz_v, up_v, grav, bias_x, bias_y)
                trail_pts.append((tx, ty))

        # Hero-to-splinter scale hierarchy + perspective depth pop
        depth_pop = 1.0 + (0.26 * math.sin(az) if v_mode == "front" else 0.12 * math.sin(az))
        hero_boost = (1.34 + 0.16 * _hash01(i, 871)) if is_hero else (0.86 + 0.20 * _hash01(i, 873))
        cube_sz = (15.5 + 16.5 * _hash01(i, 877)) * sc * depth_pop * hero_boost * (0.94 + 0.14 * (1.0 - u * 0.32))

        # Two-layer grounded perspective cast shadow (soft warm penumbra + dense umbra core)
        sh_scale = _clamp(1.0 - lift_now / (240.0 * sc + 1.0), 0.34, 1.0)
        sh_rx = cube_sz * 0.86 * sh_scale
        sh_ry = max(2.4, sh_rx * persp)
        sh_svg = (
            f'<ellipse cx="{px:.1f}" cy="{gy:.1f}" rx="{sh_rx * 1.32:.1f}" ry="{sh_ry * 1.28:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.22 * fade * sh_scale:.2f}" stroke="none"/>'
            f'<ellipse cx="{px:.1f}" cy="{gy:.1f}" rx="{sh_rx * 0.84:.1f}" ry="{sh_ry * 0.82:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.48 * fade * sh_scale:.2f}" stroke="none"/>'
        )

        ribbon_svg = _render_parabolic_dust_ribbon(
            trail_pts, cube_sz, pal, opacity=0.90 * fade, stroke_w=sw_c, seed=880 + i * 7
        )

        # Billowy ochre dust puff shedding off the trailing edge of hero/medium cubes
        puff_svg = ""
        if len(trail_pts) >= 4 and cube_sz >= 13.5:
            pux, puy = trail_pts[2]
            pur = cube_sz * (0.46 + 0.20 * _hash01(i, 883))
            puff_svg = _render_scalloped_dust_cloud(
                pux, puy, pur, pur * 0.76, pal,
                stroke_w=max(0.8, sw_c * 0.52), opacity=0.68 * fade,
                seed=890 + i * 13, lobes=6, include_swirl=False,
            )

        # Alternate classic Yutapon 3D perspective cubes (75%) with faceted chiseled rocks (25%)
        if i % 4 == 3:
            rot_d = _hash01(i, 907) * 360.0 + (340.0 if i % 2 == 0 else -310.0) * u
            body_svg = _render_faceted_rock_chunk(
                px, py, cube_sz * 0.86, rot_d, pal, sw_c, min(1.0, fade * 1.14),
                seed=911 + i * 5, drop_shadow=True,
            )
        else:
            ax = 0.82 + 0.42 * _hash01(i, 919)
            ay = 0.70 + 0.44 * _hash01(i, 929)
            az_s = 0.78 + 0.38 * _hash01(i, 937)
            rx_r = 0.50 + _hash01(i, 941) * 1.6 + (3.8 if i % 2 == 0 else -3.4) * u
            ry_r = 0.58 + _hash01(i, 947) * 1.9 + (-4.2 if i % 2 == 0 else 3.9) * u
            rz_r = (_hash01(i, 953) - 0.5) * 1.3 + (2.4 if i % 3 == 0 else -2.1) * u
            body_svg = _render_yutapon_cube(
                px, py, cube_sz, rx_r, ry_r, rz_r,
                pal, sw_c * (1.12 if is_hero else 1.0), min(1.0, fade * 1.16),
                aspect_y=ay, aspect_x=ax, aspect_z=az_s, persp_d=3.0,
                seed=960 + i * 7, drop_shadow=True,
            )

        items.append((gy, sh_svg, puff_svg, ribbon_svg, body_svg))

    items.sort(key=lambda it: it[0])
    for _, sh_svg, _, _, _ in items:
        parts.append(sh_svg)
    for _, _, puff_svg, ribbon_svg, body_svg in items:
        parts.append(puff_svg)
        parts.append(ribbon_svg)
        parts.append(body_svg)

    # Fine high-velocity stone gravel flecks & warm-gold kinetic spark darts
    num_flecks = max(8, n_cubes // 2 + 4)
    for k in range(num_flecks):
        ka = (k / num_flecks) * math.tau + 0.33 + (_hash01(k, 971) - 0.5) * 0.35
        fhv = (138.0 + 210.0 * _hash01(k, 977)) * sc * horiz_mult
        fuv = (275.0 + 225.0 * _hash01(k, 983)) * sc * lift_mult
        fgr = 395.0 * sc * lift_mult
        fx, fy, _ = _eval_arc(u, ka, fhv, fuv, fgr, bias_x, bias_y)
        fr = (2.6 + 3.4 * _hash01(k, 991)) * sc
        f_col = SOLAR_GOLD if k % 4 == 0 else (pal["lit"] if k % 2 == 0 else pal["mid"])
        parts.append(
            f'<polygon points="{fx:.1f},{fy - fr:.1f} {fx + fr * 0.95:.1f},{fy:.1f} '
            f'{fx:.1f},{fy + fr * 0.85:.1f} {fx - fr * 0.90:.1f},{fy + fr * 0.1:.1f}" '
            f'fill="{f_col}" stroke="{INK_SEPIA}" stroke-width="{max(0.85, 1.15 * sc):.1f}" '
            f'opacity="{0.90 * fade:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. ground_shockwave_debris — Yutapon Tumbling Debris Cubes, Dust Ribbons & Scalloped Dust
# ---------------------------------------------------------------------------

def ground_shockwave_debris(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "sandstone",
    uid: str = "shk",
    view: str = "3/4",
) -> str:
    """Render expanding 2.5D shockwave, sculpted crater, overlapping dust ring & Yutapon cubes.

    Includes:
      - View-aware sculpted 2.5D crater with upturned jagged stone rim plates &
        tapered branched ground fissures (`front`, `3/4`, `side`)
      - Foreshortened crater impact starburst + fractured tapered 2.5D shockwave crescents
      - Multi-tier varied Ghibli/Shin-chan scalloped dust ring (hero & rolling plumes)
      - 10 bold 3D perspective-projected Yutapon tumbling debris blocks with crisp
        warm-ink cel drop shadows, grounded cast shadows, and curved ochre dust ribbons
      - 8 chiseled 4-facet rock chunks + high-velocity gravel flecks.
    """
    uid = _w3_uid(uid, 'shk')
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 960.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    u_id = _clean_uid(uid, "shk")
    v_mode = _norm_view(view)
    pal = DEBRIS_TONES.get(tone, DEBRIS_TONES["sandstone"])

    exp = _ease_out_cubic(u)
    fade = _clamp(1.0 - max(0.0, (u - 0.72) / 0.28), 0.16, 1.0)

    if v_mode == "side":
        persp = 0.21
        horiz_mult = 1.18
        lift_mult = 1.14
    elif v_mode == "front":
        persp = 0.50
        horiz_mult = 0.96
        lift_mult = 1.06
    else:
        persp = 0.34
        horiz_mult = 1.0
        lift_mult = 1.04

    ring_gid = f"{u_id}_dustring"
    parts: List[str] = [
        f'<g id="{u_id}_ground_shockwave">',
        "<defs>",
        (
            f'<radialGradient id="{ring_gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{pal["dust_in"]}" stop-opacity="0.0"/>'
            f'<stop offset="52%" stop-color="{pal["dust_in"]}" stop-opacity="{0.52 * fade:.2f}"/>'
            f'<stop offset="82%" stop-color="{pal["dust_out"]}" stop-opacity="{0.80 * fade:.2f}"/>'
            f'<stop offset="100%" stop-color="{pal["shade"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
        ),
        "</defs>",
    ]

    # 1. Sculpted 2.5D crater shadow cavity + upturned jagged stone rim plates
    crater_rx = (54.0 + 44.0 * exp) * sc * horiz_mult
    crater_ry = crater_rx * persp
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{crater_rx * 1.14:.1f}" ry="{crater_ry * 1.14:.1f}" '
        f'fill="{pal["deep"]}" opacity="{0.38 * fade:.2f}" stroke="none"/>'
    )
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{crater_rx:.1f}" ry="{crater_ry:.1f}" '
        f'fill="{pal["crater"]}" opacity="{0.64 * fade:.2f}" stroke="none"/>'
    )
    # Jagged upturned crater rim stone lips
    num_rim = 8
    for ri in range(num_rim):
        ra0 = (ri / num_rim) * math.tau + 0.12
        ra1 = ra0 + (math.tau / num_rim) * 0.62
        ram = (ra0 + ra1) * 0.5
        p_in0 = (cx + math.cos(ra0) * crater_rx * 0.92, cy + math.sin(ra0) * crater_ry * 0.92)
        p_in1 = (cx + math.cos(ra1) * crater_rx * 0.92, cy + math.sin(ra1) * crater_ry * 0.92)
        lip_r = 1.18 + 0.14 * _hash01(ri, 301)
        lift_lip = (5.0 + 5.5 * _hash01(ri, 303)) * sc
        p_out0 = (cx + math.cos(ra0) * crater_rx * lip_r, cy + math.sin(ra0) * crater_ry * lip_r - lift_lip * 0.45)
        p_peak = (cx + math.cos(ram) * crater_rx * (lip_r + 0.08), cy + math.sin(ram) * crater_ry * (lip_r + 0.08) - lift_lip)
        p_out1 = (cx + math.cos(ra1) * crater_rx * lip_r, cy + math.sin(ra1) * crater_ry * lip_r - lift_lip * 0.45)
        rim_fill = pal["lit"] if math.sin(ram) < 0.0 else pal["mid"]
        parts.append(
            f'<polygon points="{_fmt_pts([p_in0, p_out0, p_peak, p_out1, p_in1])}" '
            f'fill="{rim_fill}" stroke="{INK_SEPIA}" stroke-width="{max(1.0, 1.7 * sc):.1f}" '
            f'stroke-linejoin="miter" opacity="{0.86 * fade:.2f}"/>'
        )

    # 2. Tapered wedge-shaped branched ground fissures with warm stone bevel highlights
    num_cracks = 10
    crack_reach = (82.0 + 166.0 * exp) * sc * horiz_mult
    for i in range(num_cracks):
        ang = (i / num_cracks) * math.tau + (_hash01(i, 307) - 0.5) * 0.26
        c_len = crack_reach * (0.70 + 0.42 * _hash01(i, 311))
        pts: List[Tuple[float, float]] = [(cx, cy)]
        for seg_idx in range(1, 5):
            frac = seg_idx / 4.0
            jag_a = ang + (_hash01(i * 7 + seg_idx, 313) - 0.5) * 0.26
            px = cx + math.cos(jag_a) * c_len * frac
            py = cy + math.sin(jag_a) * c_len * frac * persp
            pts.append((px, py))

        # Tapered ink fissure wedge (thick near crater, razor-sharp at tip)
        perp_x = -math.sin(ang)
        perp_y = math.cos(ang) * persp
        l_pts: List[Tuple[float, float]] = []
        r_pts: List[Tuple[float, float]] = []
        for si, (px, py) in enumerate(pts):
            frac = si / max(1, len(pts) - 1)
            hw = max(0.0, (1.0 - frac) * 3.8 * sc)
            l_pts.append((px + perp_x * hw, py + perp_y * hw))
            r_pts.append((px - perp_x * hw, py - perp_y * hw))
        wedge_pts = l_pts + list(reversed(r_pts[:-1]))
        d_bevel = "M " + " L ".join(f"{x:.1f} {y + 2.2 * sc:.1f}" for x, y in pts)
        parts.append(
            f'<path d="{d_bevel}" fill="none" stroke="{pal["lit"]}" '
            f'stroke-width="{max(1.2, 2.5 * sc):.1f}" stroke-linecap="round" opacity="{0.68 * fade:.2f}"/>'
        )
        parts.append(
            f'<polygon points="{_fmt_pts(wedge_pts)}" fill="{INK_SEPIA}" stroke="none" opacity="{0.92 * fade:.2f}"/>'
        )
        # Secondary fissure fork
        if i % 2 == 0 and len(pts) >= 3:
            fx0, fy0 = pts[2]
            fa = ang + (0.38 if i % 4 == 0 else -0.38)
            flen = c_len * 0.34
            fx1 = fx0 + math.cos(fa) * flen
            fy1 = fy0 + math.sin(fa) * flen * persp
            parts.append(
                f'<line x1="{fx0:.1f}" y1="{fy0:.1f}" x2="{fx1:.1f}" y2="{fy1:.1f}" '
                f'stroke="{INK_SEPIA}" stroke-width="{max(1.1, 2.0 * sc):.1f}" '
                f'stroke-linecap="round" opacity="{0.82 * fade:.2f}"/>'
            )

    # 3. Foreshortened ground-level impact starburst + fractured 2.5D shockwave crescents
    if u < 0.78:
        st_op = _clamp((0.78 - u) / 0.78, 0.18, 0.90)
        parts.append(
            _render_directional_starburst(
                cx, cy, crater_rx * 1.12, 0.0,
                IVORY_CORE, SOLAR_GOLD, VERMILION, INK_SEPIA,
                stroke_w=max(1.0, 1.5 * sc), opacity=st_op, seed=315, aspect_y=persp * 1.25,
            )
        )

    outer_rx = (60.0 + 202.0 * exp) * sc * horiz_mult
    outer_ry = outer_rx * persp
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{outer_rx * 1.12:.1f}" ry="{outer_ry * 1.20:.1f}" '
        f'fill="url(#{ring_gid})" stroke="none"/>'
    )
    # Fractured tapered shockwave pressure crescents around the blast perimeter
    for ci in range(5):
        a0 = (ci / 5.0) * math.tau + 0.15 + u * 0.25
        a_span = 0.78 + 0.28 * _hash01(ci, 319)
        thick_r = max(2.8, (8.2 - 3.2 * u) * sc)
        oa: List[Tuple[float, float]] = []
        ia: List[Tuple[float, float]] = []
        for s in range(9):
            sf = s / 8.0
            a = a0 + sf * a_span
            tap = math.sin(sf * math.pi)
            ca, sa = math.cos(a), math.sin(a)
            oa.append((cx + ca * (outer_rx + thick_r * tap), cy + sa * (outer_ry + thick_r * persp * tap)))
            ia.append((cx + ca * (outer_rx - thick_r * 0.45 * tap), cy + sa * (outer_ry - thick_r * persp * 0.45 * tap)))
        c_col = IVORY_CORE if ci % 2 == 0 else SOLAR_GOLD
        parts.append(
            f'<polygon points="{_fmt_pts(oa + list(reversed(ia)))}" fill="{c_col}" '
            f'stroke="{VERMILION if ci % 2 == 1 else INK_SEPIA}" stroke-width="{max(0.8, 1.2 * sc):.1f}" '
            f'opacity="{0.90 * fade:.2f}"/>'
        )
    inner_rx = (36.0 + 136.0 * _ease_out_quad(u)) * sc * horiz_mult
    inner_ry = inner_rx * persp
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{inner_rx:.1f}" ry="{inner_ry:.1f}" '
        f'fill="none" stroke="{SOLAR_GOLD}" stroke-width="{max(1.5, 3.2 * sc):.1f}" '
        f'stroke-dasharray="22 8 7 6" opacity="{0.82 * fade:.2f}"/>'
    )

    # 4. Varied multi-tier Ghibli/Shin-chan ground-hugging scalloped dust ring
    back_clouds: List[Tuple[float, str]] = []
    front_clouds: List[Tuple[float, str]] = []
    num_clouds = 14
    sw_cloud = max(1.1, 1.85 * sc)
    for i in range(num_clouds):
        pa = (i / num_clouds) * math.tau + 0.16 + (_hash01(i, 317) - 0.5) * 0.14
        is_plume = (i % 3 == 0)
        ring_bias = (0.76 + 0.18 * _hash01(i, 323)) * (1.06 if is_plume else 0.92)
        px = cx + math.cos(pa) * outer_rx * ring_bias
        py = cy + math.sin(pa) * outer_ry * ring_bias - (10.0 + 22.0 * exp) * sc * (0.64 if is_plume else 0.42)
        c_rx = (30.0 + 26.0 * _hash01(i, 331)) * sc * (0.72 + 0.54 * exp) * (1.22 if is_plume else 0.86)
        c_ry = c_rx * ((0.64 if is_plume else 0.54) + 0.12 * _hash01(i, 337))
        c_svg = _render_scalloped_dust_cloud(
            px, py, c_rx, c_ry, pal, sw_cloud,
            opacity=0.88 * fade, seed=340 + i * 7, lobes=7, include_swirl=True,
        )
        if math.sin(pa) < 0.0:
            back_clouds.append((py, c_svg))
        else:
            front_clouds.append((py, c_svg))

    back_clouds.sort(key=lambda it: it[0])
    for _, c_svg in back_clouds:
        parts.append(c_svg)

    # 5. Bold 3D perspective Yutapon tumbling debris blocks with warm-ink drop shadows
    num_cubes = 10
    cube_items: List[Tuple[float, str, str, str, str]] = []

    def _cube_pos(u_val: float, ang_c: float, h_reach: float, p_lift: float) -> Tuple[float, float, float]:
        uv = max(0.0, u_val)
        eu = _ease_out_cubic(uv)
        r_c = h_reach * (0.24 + 0.92 * eu)
        ax = cx + math.cos(ang_c) * r_c
        gy = cy + math.sin(ang_c) * r_c * persp
        lf = max(0.0, 4.0 * p_lift * uv * (1.0 - 0.78 * uv))
        return (ax, gy - lf, gy)

    for i in range(num_cubes):
        ang = (i / num_cubes) * math.tau + 0.18 + (_hash01(i, 379) - 0.5) * 0.28
        is_hero = (i % 3 == 0)
        horiz_reach = (82.0 + 162.0 * _hash01(i, 383)) * sc * horiz_mult
        peak_lift = (62.0 + 124.0 * _hash01(i, 389)) * sc * lift_mult

        arc_x, cube_y, ground_y = _cube_pos(u, ang, horiz_reach, peak_lift)
        lift = max(0.0, ground_y - cube_y)

        trail_pts: List[Tuple[float, float]] = []
        du_span = min(u, 0.24 + 0.10 * _hash01(i, 391))
        if du_span > 0.015:
            for k in range(6):
                tx, ty, _ = _cube_pos(u - du_span * (k / 5.0), ang, horiz_reach, peak_lift)
                trail_pts.append((tx, ty))

        hero_mult = 1.32 if is_hero else 0.92
        cube_sz = (16.5 + 16.0 * _hash01(i, 397)) * sc * hero_mult * (0.92 + 0.16 * (1.0 - u * 0.28))
        if v_mode == "front" and math.sin(ang) > 0.2:
            cube_sz *= 1.18
        aspect_y = 0.74 + 0.40 * _hash01(i, 401)
        aspect_x = 0.84 + 0.34 * _hash01(i, 403)
        rx_rad = 0.56 + (_hash01(i, 409) * 1.45) + (3.3 if i % 2 == 0 else -2.9) * u
        ry_rad = 0.62 + (_hash01(i, 419) * 1.85) + (-3.6 if i % 2 == 0 else 3.4) * u
        rz_rad = (_hash01(i, 421) - 0.5) * 1.1 + (2.0 if i % 3 == 0 else -1.8) * u

        sh_scale = _clamp(1.0 - lift / (195.0 * sc + 1.0), 0.36, 1.0)
        sh_rx = cube_sz * 0.82 * sh_scale
        sh_ry = sh_rx * persp
        sh_svg = (
            f'<ellipse cx="{arc_x:.1f}" cy="{ground_y:.1f}" rx="{sh_rx * 1.28:.1f}" ry="{sh_ry * 1.25:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.22 * fade * sh_scale:.2f}" stroke="none"/>'
            f'<ellipse cx="{arc_x:.1f}" cy="{ground_y:.1f}" rx="{sh_rx * 0.84:.1f}" ry="{sh_ry * 0.84:.1f}" '
            f'fill="{pal["crater"]}" opacity="{0.48 * fade * sh_scale:.2f}" stroke="none"/>'
        )

        sw_c = max(1.3, 2.25 * sc)
        ribbon_svg = _render_parabolic_dust_ribbon(
            trail_pts, cube_sz, pal, opacity=0.88 * fade, stroke_w=sw_c, seed=425 + i * 5
        )

        puff_svg = ""
        if len(trail_pts) >= 4:
            puff_x, puff_y = trail_pts[2]
            puff_r = cube_sz * (0.48 + 0.20 * _hash01(i, 431))
            puff_svg = _render_scalloped_dust_cloud(
                puff_x, puff_y, puff_r, puff_r * 0.78, pal,
                stroke_w=max(0.8, sw_c * 0.55), opacity=0.70 * fade,
                seed=440 + i * 11, lobes=6, include_swirl=False,
            )

        cube_svg = _render_yutapon_cube(
            arc_x, cube_y, cube_sz, rx_rad, ry_rad, rz_rad,
            pal, sw_c * (1.10 if is_hero else 1.0), min(1.0, fade * 1.15),
            aspect_y=aspect_y, aspect_x=aspect_x, persp_d=3.1,
            seed=450 + i * 7, drop_shadow=True,
        )
        cube_items.append((ground_y, sh_svg, puff_svg, ribbon_svg, cube_svg))

    cube_items.sort(key=lambda it: it[0])
    for _, sh_svg, _, _, _ in cube_items:
        parts.append(sh_svg)
    for _, _, puff_svg, ribbon_svg, cube_svg in cube_items:
        parts.append(puff_svg)
        parts.append(ribbon_svg)
        parts.append(cube_svg)

    # 6. 8 crisp chiseled 4-facet rock chunks with warm-ink drop shadows
    num_shards = 8
    for i in range(num_shards):
        ang = (i / num_shards) * math.tau + 0.42 + (_hash01(i, 347) - 0.5) * 0.32
        horiz_speed = (76.0 + 168.0 * _hash01(i, 353)) * sc * horiz_mult
        peak_h = (68.0 + 128.0 * _hash01(i, 359)) * sc * lift_mult
        arc_x = cx + math.cos(ang) * horiz_speed * (0.22 + 0.92 * exp)
        ground_y = cy + math.sin(ang) * horiz_speed * persp * (0.22 + 0.92 * exp)
        arc_lift = 4.0 * peak_h * u * (1.0 - 0.82 * u)
        sx = arc_x
        sy = ground_y - max(0.0, arc_lift)

        shard_sz = (9.0 + 11.0 * _hash01(i, 367)) * sc * (0.88 + 0.24 * (1.0 - u * 0.4))
        tumble_deg = _hash01(i, 373) * 360.0 + (260.0 if i % 2 == 0 else -240.0) * u
        sw = max(1.15, 1.95 * sc)
        parts.append(
            _render_faceted_rock_chunk(
                sx, sy, shard_sz, tumble_deg, pal, sw, min(1.0, fade * 1.14),
                seed=380 + i * 7, drop_shadow=True,
            )
        )

    front_clouds.sort(key=lambda it: it[0])
    for _, c_svg in front_clouds:
        parts.append(c_svg)

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 7. directional_shockwave_cone — Multi-Ring Foreshortened Mach Shockwave Cones
# ---------------------------------------------------------------------------

def _render_tapered_mach_ring(
    rx_pos: float,
    ring_rx: float,
    ring_ry: float,
    pal: Dict[str, str],
    sc: float,
    r_op: float,
    idx: int,
) -> str:
    """Render a cinema-grade tapered crescent Mach shockwave ring with heat rim & ink wake."""
    bow_outer: List[Tuple[float, float]] = []
    bow_inner: List[Tuple[float, float]] = []
    heat_outer: List[Tuple[float, float]] = []
    heat_inner: List[Tuple[float, float]] = []
    thick = max(2.8, (7.4 - 0.95 * idx) * sc)
    steps = 13
    for s in range(steps):
        sf = s / (steps - 1)
        a = math.pi * 0.46 + sf * math.pi * 1.08  # slightly past poles for dramatic wrap
        taper = math.sin(sf * math.pi) ** 1.05
        ca, sa = math.cos(a), math.sin(a)
        bow_outer.append((rx_pos + ca * (ring_rx + thick * 0.62 * taper), sa * (ring_ry + thick * 0.42 * taper)))
        bow_inner.append((rx_pos + ca * (ring_rx - thick * 0.92 * taper), sa * (ring_ry - thick * 0.56 * taper)))
        heat_outer.append((rx_pos + ca * (ring_rx + thick * 1.10 * taper), sa * (ring_ry + thick * 0.72 * taper)))
        heat_inner.append((rx_pos + ca * (ring_rx + thick * 0.30 * taper), sa * (ring_ry + thick * 0.22 * taper)))

    bow_pts = bow_outer + list(reversed(bow_inner))
    heat_pts = heat_outer + list(reversed(heat_inner))
    lead_col = pal["core"] if idx % 2 == 0 else pal["mid"]
    return (
        f'<ellipse cx="{rx_pos:.1f}" cy="0" rx="{ring_rx * 1.09:.1f}" ry="{ring_ry * 1.06:.1f}" '
        f'fill="none" stroke="{pal["mid"]}" stroke-width="{max(2.6, (7.6 - 1.0 * idx) * sc):.1f}" '
        f'opacity="{r_op * 0.44:.2f}"/>'
        f'<ellipse cx="{rx_pos:.1f}" cy="0" rx="{ring_rx:.1f}" ry="{ring_ry:.1f}" '
        f'fill="none" stroke="{pal["ink"]}" stroke-width="{max(1.8, (4.4 - 0.50 * idx) * sc):.1f}" '
        f'stroke-dasharray="28 9 11 7" opacity="{r_op * 0.88:.2f}"/>'
        f'<polygon points="{_fmt_pts(heat_pts)}" fill="{pal["accent"]}" stroke="none" opacity="{r_op * 0.78:.2f}"/>'
        f'<polygon points="{_fmt_pts(bow_pts)}" fill="{lead_col}" '
        f'stroke="{pal["ink"]}" stroke-width="{max(0.95, 1.45 * sc):.1f}" opacity="{r_op * 0.98:.2f}"/>'
    )


def directional_shockwave_cone(
    cx: float,
    cy: float,
    angle_deg: float = 0.0,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "gold",
    view: str = "side",
    uid: str = "cone",
) -> str:
    """Render cinema-grade curved parabolic Mach shockwave cones & directional starbursts.

    Supports `front`, `3/4`, and `side` camera views with:
      - `"side"` & `"3/4"`: Curved organic Mach-bow shock sheath (parabolic Bezier
        contour rather than rigid straight triangle), blazing directional apex
        impact starburst + bow-shock crescent, 4 thick tapered crescent Mach rings,
        swept helical vapor ribbons, supersonic vermilion-gold air-shear darts,
        flying faceted debris splinters, and cohesive swept-back billowing dust wakes.
      - `"front"`: Head-on fractured jagged Mach crescent shock rings, swirling
        vortex speed arcs, clustered vermilion-gold starburst wedges, flying
        debris shards, and a dense multi-tier scalloped dust collar.
    """
    uid = _w3_uid(uid, 'cone')
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    ang_d = _finite(angle_deg, 0.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    v_mode = _norm_view(view)
    u_id = _clean_uid(uid, "cone")
    pal = SHOCKWAVE_CONE_TONES.get(tone, SHOCKWAVE_CONE_TONES["gold"])
    dust_pal = DEBRIS_TONES.get(pal.get("dust_tone", "sandstone"), DEBRIS_TONES["sandstone"])

    exp = _ease_out_cubic(u)
    fade = _clamp(1.0 - max(0.0, (u - 0.72) / 0.28), 0.18, 1.0)

    shell_gid = f"{u_id}_shell"
    ring_gid = f"{u_id}_ring"
    sw = max(1.2, 2.0 * sc)

    parts: List[str] = [
        f'<g id="{u_id}_shockwave_cone">',
        "<defs>",
        (
            f'<linearGradient id="{shell_gid}" x1="0%" y1="50%" x2="100%" y2="50%">'
            f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="{0.94 * fade:.2f}"/>'
            f'<stop offset="38%" stop-color="{pal["mid"]}" stop-opacity="{0.68 * fade:.2f}"/>'
            f'<stop offset="78%" stop-color="{pal["outer"]}" stop-opacity="{0.36 * fade:.2f}"/>'
            f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
            "</linearGradient>"
        ),
        (
            f'<radialGradient id="{ring_gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.0"/>'
            f'<stop offset="60%" stop-color="{pal["mid"]}" stop-opacity="{0.52 * fade:.2f}"/>'
            f'<stop offset="86%" stop-color="{pal["core"]}" stop-opacity="{0.88 * fade:.2f}"/>'
            f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
        ),
        "</defs>",
    ]

    if v_mode == "front":
        base_r = (62.0 + 136.0 * exp) * sc
        parts.append(f'<g transform="translate({cx:.1f} {cy:.1f})">')

        # 1. Multi-tier cohesive scalloped dust collar billowing around the head-on blast
        for i in range(12):
            ca = (i / 12.0) * math.tau + 0.22 + (_hash01(i, 501) - 0.5) * 0.14
            is_hero_c = (i % 3 == 0)
            cr = base_r * ((0.96 if is_hero_c else 0.88) + 0.14 * _hash01(i, 503))
            px = math.cos(ca) * cr
            py = math.sin(ca) * cr * 0.90
            c_sz = (24.0 + 16.0 * _hash01(i, 509)) * sc * (0.76 + 0.46 * exp) * (1.20 if is_hero_c else 0.88)
            parts.append(
                _render_scalloped_dust_cloud(
                    px, py, c_sz, c_sz * 0.78, dust_pal,
                    stroke_w=max(1.0, sw * 0.78), opacity=0.84 * fade,
                    seed=520 + i * 7, lobes=7, include_swirl=True,
                )
            )

        # 2. Fractured asymmetrical Mach shockwave crescent arcs (replaces flat circles)
        for k in range(4):
            frac = 0.34 + 0.24 * k
            rx_k = base_r * frac
            ry_k = rx_k * 0.90
            ring_op = (0.96 - 0.12 * k) * fade
            parts.append(
                f'<ellipse cx="0" cy="0" rx="{rx_k:.1f}" ry="{ry_k:.1f}" '
                f'fill="url(#{ring_gid})" stroke="none" opacity="{ring_op * 0.72:.2f}"/>'
            )
            # 3 broken tapered Mach crescents per ring
            for seg_i in range(3):
                a0 = seg_i * (math.tau / 3.0) + k * 0.72 + u * 0.35
                a_span = 1.15 + 0.45 * _hash01(k * 5 + seg_i, 531)
                tw = max(2.6, (7.6 - 1.1 * k) * sc)
                oa: List[Tuple[float, float]] = []
                ia: List[Tuple[float, float]] = []
                for s in range(9):
                    sf = s / 8.0
                    a = a0 + sf * a_span
                    tap = math.sin(sf * math.pi)
                    ca, sa = math.cos(a), math.sin(a)
                    oa.append((ca * (rx_k + tw * 0.65 * tap), sa * (ry_k + tw * 0.60 * tap)))
                    ia.append((ca * (rx_k - tw * 0.55 * tap), sa * (ry_k - tw * 0.50 * tap)))
                arc_col = pal["core"] if (k + seg_i) % 2 == 0 else pal["accent"]
                parts.append(
                    f'<polygon points="{_fmt_pts(oa + list(reversed(ia)))}" fill="{arc_col}" '
                    f'stroke="{pal["ink"]}" stroke-width="{max(0.9, 1.4 * sc):.1f}" opacity="{ring_op:.2f}"/>'
                )

        # 3. Clustered radial supersonic vermilion-gold impact needles & flying debris shards
        for i in range(24):
            cluster = 0.14 * math.sin(i * 1.2)
            na = (i / 24.0) * math.tau + cluster + (_hash01(i, 541) - 0.5) * 0.12
            is_hero_n = (i % 4 == 0)
            r0 = base_r * (0.14 + 0.14 * _hash01(i, 547))
            r1 = base_r * ((1.14 + 0.38 * _hash01(i, 557)) if is_hero_n else (0.88 + 0.32 * _hash01(i, 557)))
            hw = (0.036 if is_hero_n else 0.018) + 0.014 * _hash01(i, 563)
            rm = r0 + (r1 - r0) * 0.24
            n_pts = [
                (math.cos(na) * r0, math.sin(na) * r0),
                (math.cos(na - hw) * rm, math.sin(na - hw) * rm),
                (math.cos(na) * r1, math.sin(na) * r1),
                (math.cos(na + hw) * rm, math.sin(na + hw) * rm),
            ]
            n_col = pal["core"] if i % 3 == 0 else (pal["accent"] if i % 3 == 1 else pal["mid"])
            parts.append(
                f'<polygon points="{_fmt_pts(n_pts)}" fill="{n_col}" '
                f'stroke="{pal["ink"]}" stroke-width="{max(0.85, 1.2 * sc):.1f}" opacity="{0.94 * fade:.2f}"/>'
            )

        # Flying faceted pressure shards shooting outward toward viewer
        for di in range(6):
            da = (di / 6.0) * math.tau + 0.45 + u * 0.3
            dr = base_r * (0.58 + 0.34 * _hash01(di, 571))
            dx_p = math.cos(da) * dr
            dy_p = math.sin(da) * dr * 0.90
            dsz = (6.5 + 5.5 * _hash01(di, 577)) * sc
            parts.append(
                _render_faceted_rock_chunk(
                    dx_p, dy_p, dsz, math.degrees(da) + 180.0 * u, dust_pal,
                    max(0.9, 1.4 * sc), 0.92 * fade, seed=580 + di * 5, drop_shadow=True,
                )
            )

        # 4. Blazing central directional impact starburst
        parts.append(
            _render_directional_starburst(
                0.0, 0.0, base_r * 0.34, 0.2 + u * 0.4,
                pal["core"], pal["mid"], pal["accent"], pal["ink"],
                stroke_w=max(1.2, 2.0 * sc), opacity=0.98 * fade, seed=593, aspect_y=0.94,
            )
        )
        parts.append("</g>")
    else:
        cone_len = (172.0 + 190.0 * exp) * sc * (1.04 if v_mode == "side" else 0.86)
        cone_half_h = (56.0 + 54.0 * exp) * sc * (1.02 if v_mode == "side" else 1.16)
        foreshort = 0.28 if v_mode == "side" else 0.54

        parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang_d:.1f})">')

        # 1. Curved parabolic Mach-bow pressure shell (replaces rigid straight triangle)
        d_shell = (
            f"M {-cone_len * 0.04:.1f} 0.0 "
            f"Q {cone_len * 0.34:.1f} {-cone_half_h * 0.72:.1f} {cone_len * 1.04:.1f} {-cone_half_h * 1.08:.1f} "
            f"L {cone_len * 0.84:.1f} {-cone_half_h * 0.44:.1f} "
            f"L {cone_len * 0.98:.1f} 0.0 "
            f"L {cone_len * 0.84:.1f} {cone_half_h * 0.44:.1f} "
            f"L {cone_len * 1.04:.1f} {cone_half_h * 1.08:.1f} "
            f"Q {cone_len * 0.34:.1f} {cone_half_h * 0.72:.1f} {-cone_len * 0.04:.1f} 0.0 Z"
        )
        parts.append(f'<path d="{d_shell}" fill="url(#{shell_gid})" stroke="none"/>')

        # Swept curved supersonic vapor ribbons + bold hand-inked parabolic shock envelope
        for sign in (-1.0, 1.0):
            d_rib = (
                f"M {cone_len * 0.02:.1f} {sign * cone_half_h * 0.04:.1f} "
                f"Q {cone_len * 0.36:.1f} {sign * cone_half_h * 0.68:.1f} {cone_len * 1.08:.1f} {sign * cone_half_h * 1.10:.1f} "
                f"L {cone_len * 0.94:.1f} {sign * cone_half_h * 0.84:.1f} "
                f"Q {cone_len * 0.38:.1f} {sign * cone_half_h * 0.48:.1f} {cone_len * 0.02:.1f} {sign * cone_half_h * 0.04:.1f} Z"
            )
            parts.append(
                f'<path d="{d_rib}" fill="{pal["core"]}" stroke="{pal["accent"]}" '
                f'stroke-width="{max(0.9, 1.3 * sc):.1f}" opacity="{0.80 * fade:.2f}"/>'
            )
            parts.append(
                f'<path d="M {-cone_len * 0.03:.1f} 0.0 Q {cone_len * 0.35:.1f} {sign * cone_half_h * 0.72:.1f} '
                f'{cone_len * 1.08:.1f} {sign * cone_half_h * 1.10:.1f}" '
                f'fill="none" stroke="{pal["ink"]}" stroke-width="{max(1.8, 2.8 * sc):.1f}" '
                f'stroke-linecap="round" opacity="{0.88 * fade:.2f}"/>'
            )

        # 2. Cohesive swept-back billowing dust wakes clustered along flanks
        base_dust_specs = [
            (cone_len * 0.14, -cone_half_h * 0.38, 28.0, 19.0, 601),
            (cone_len * 0.14, cone_half_h * 0.38, 30.0, 20.0, 607),
            (cone_len * 0.28, -cone_half_h * 0.54, 24.0, 16.0, 611),
            (cone_len * 0.28, cone_half_h * 0.54, 25.0, 17.0, 612),
            (cone_len * 0.44, -cone_half_h * 0.72, 32.0, 21.0, 613),
            (cone_len * 0.44, cone_half_h * 0.72, 33.0, 22.0, 617),
            (cone_len * 0.68, -cone_half_h * 0.92, 26.0, 18.0, 619),
            (cone_len * 0.68, cone_half_h * 0.92, 28.0, 19.0, 631),
        ]
        for bx, by, brx, bry, bseed in base_dust_specs:
            parts.append(
                _render_scalloped_dust_cloud(
                    bx, by,
                    brx * sc * (0.76 + 0.44 * exp),
                    bry * sc * (0.74 + 0.42 * exp),
                    dust_pal, stroke_w=max(1.0, sw * 0.74),
                    opacity=0.84 * fade, seed=bseed, lobes=7, include_swirl=True,
                )
            )

        # 3. 4 nested thick tapered crescent Mach shockwave rings along the parabolic axis
        ring_positions = (0.18, 0.42, 0.68, 0.92)
        for idx, frac in enumerate(ring_positions):
            rx_pos = cone_len * frac
            # Parabolic expansion profile matches the curved outer shock sheath
            ring_ry = cone_half_h * (0.34 + 0.76 * (frac ** 0.85))
            ring_rx = ring_ry * foreshort
            r_op = (0.96 - 0.10 * idx) * fade
            parts.append(_render_tapered_mach_ring(rx_pos, ring_rx, ring_ry, pal, sc, r_op, idx))

        # Helical warm-ivory & sepia-ink vortex ribbons swirling around the cone core
        for hi in (-1.0, 1.0):
            d_hel = (
                f"M {cone_len * 0.08:.1f} {hi * cone_half_h * 0.14:.1f} "
                f"C {cone_len * 0.34:.1f} {hi * cone_half_h * 0.62:.1f} "
                f"{cone_len * 0.56:.1f} {-hi * cone_half_h * 0.52:.1f} "
                f"{cone_len * 0.92:.1f} {hi * cone_half_h * 0.58:.1f}"
            )
            parts.append(
                f'<path d="{d_hel}" fill="none" stroke="{pal["core"]}" '
                f'stroke-width="{max(1.8, 3.2 * sc):.1f}" stroke-linecap="round" opacity="{0.76 * fade:.2f}"/>'
            )
            parts.append(
                f'<path d="{d_hel}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{max(0.9, 1.4 * sc):.1f}" stroke-dasharray="14 8" '
                f'stroke-linecap="round" opacity="{0.62 * fade:.2f}"/>'
            )

        # 4. Crisp supersonic air-shear vermilion-gold darts & flying debris splinters
        for i in range(16):
            lane = ((i / 15.0) - 0.5) * 2.04
            x0 = cone_len * (0.04 + 0.20 * _hash01(i, 641))
            x1 = cone_len * (0.72 + 0.46 * _hash01(i, 643))
            y0 = lane * cone_half_h * ((x0 / max(1.0, cone_len)) ** 0.85)
            y1 = lane * cone_half_h * ((x1 / max(1.0, cone_len)) ** 0.85)
            n_w = (2.4 + 2.8 * _hash01(i, 647)) * sc
            xm = x0 + (x1 - x0) * 0.20
            ym = y0 + (y1 - y0) * 0.20
            n_col = pal["core"] if (i % 3 == 0) else (pal["accent"] if i % 3 == 1 else pal["mid"])
            n_pts = [(x0, y0), (xm, ym - n_w), (x1, y1), (xm, ym + n_w)]
            parts.append(
                f'<polygon points="{_fmt_pts(n_pts)}" fill="{n_col}" '
                f'stroke="{pal["ink"]}" stroke-width="{max(0.6, 0.9 * sc):.1f}" opacity="{0.92 * fade:.2f}"/>'
            )

        # Flying micro faceted debris splinters whipped through the shock wake
        for di in range(5):
            dx_s = cone_len * (0.28 + 0.58 * _hash01(di, 653))
            dy_s = ((di / 4.0) - 0.5) * 1.48 * cone_half_h * ((dx_s / max(1.0, cone_len)) ** 0.85)
            dsz = (5.0 + 4.5 * _hash01(di, 659)) * sc
            parts.append(
                _render_faceted_rock_chunk(
                    dx_s, dy_s, dsz, 35.0 * di + 210.0 * u, dust_pal,
                    max(0.85, 1.3 * sc), 0.90 * fade, seed=661 + di * 7, drop_shadow=True,
                )
            )

        # 5. Leading bow-shock crescent + directional impact starburst at the cone apex
        bow_r = (30.0 + 18.0 * (1.0 - 0.25 * u)) * sc
        parts.append(
            f'<path d="M {bow_r * 0.35:.1f} {-bow_r * 0.95:.1f} '
            f'Q {-bow_r * 0.55:.1f} 0.0 {bow_r * 0.35:.1f} {bow_r * 0.95:.1f} '
            f'Q {-bow_r * 0.12:.1f} 0.0 {bow_r * 0.35:.1f} {-bow_r * 0.95:.1f} Z" '
            f'fill="{pal["core"]}" stroke="{pal["ink"]}" stroke-width="{max(1.1, 1.7 * sc):.1f}" '
            f'opacity="{0.95 * fade:.2f}"/>'
        )
        parts.append(
            _render_directional_starburst(
                0.0, 0.0, (28.0 + 14.0 * (1.0 - 0.32 * u)) * sc, 0.0,
                pal["core"], pal["mid"], pal["accent"], pal["ink"],
                stroke_w=max(1.2, 2.0 * sc), opacity=0.98 * fade, seed=673, aspect_y=1.0,
            )
        )
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 8. ground_dust_bloom — Cohesive Ground-Hugging Ghibli/Shin-chan Dust Bloom
# ---------------------------------------------------------------------------

def ground_dust_bloom(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "sandstone",
    view: str = "3/4",
    uid: str = "dst",
) -> str:
    """Render a cohesive ground-hugging Ghibli/Shin-chan scalloped dust bloom.

    Supports `view` in `("front", "3/4", "side")` with a dense flat-bottomed
    billowing base skirt, varied multi-tier cumulus puffs, outward-rolling
    flank plumes, warm-ivory sunlit crests, warm shaded undersides, sepia-ink
    (`#2a1d14`) contours, wind-whip curls, and fine kicked-up gravel flecks.
    """
    uid = _w3_uid(uid, 'dst')
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 960.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    v_mode = _norm_view(view)
    u_id = _clean_uid(uid, "dst")
    pal = DEBRIS_TONES.get(tone, DEBRIS_TONES["sandstone"])

    exp = _ease_out_cubic(u)
    fade = _clamp(1.0 - max(0.0, (u - 0.68) / 0.32), 0.14, 1.0)
    sw = max(1.1, 1.85 * sc)

    parts: List[str] = [f'<g id="{u_id}_ground_dust_bloom">']
    spread_x = (48.0 + 118.0 * exp) * sc * (1.24 if v_mode == "side" else 1.0)
    spread_y = spread_x * (0.18 if v_mode == "side" else (0.44 if v_mode == "front" else 0.30))

    # 1. Ground contact shadow + warm-ochre ground-hugging skirt haze
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy + 4.0 * sc:.1f}" '
        f'rx="{spread_x * 1.15:.1f}" ry="{max(7.0, spread_y * 0.98):.1f}" '
        f'fill="{pal["crater"]}" opacity="{0.36 * fade:.2f}" stroke="none"/>'
    )
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy - 4.0 * sc:.1f}" '
        f'rx="{spread_x * 1.00:.1f}" ry="{max(8.0, spread_y * 0.90):.1f}" '
        f'fill="{pal["dust_out"]}" opacity="{0.46 * fade:.2f}" stroke="none"/>'
    )

    puffs: List[Tuple[float, str]] = []

    # 2. Inner ground-hugging hero cumulus anchor billows
    for k in range(3):
        kf = (k - 1) * 0.42
        ax = cx + kf * spread_x * 0.72
        ay = cy - (16.0 + 28.0 * exp) * sc * (0.92 - 0.18 * abs(kf))
        arx = (40.0 + 20.0 * _hash01(k, 703)) * sc * (0.76 + 0.50 * exp)
        ary = arx * (0.60 if v_mode == "side" else 0.68)
        puffs.append((
            ay - 6.0 * sc,
            _render_scalloped_dust_cloud(
                ax, ay, arx, ary, pal, sw,
                opacity=0.86 * fade, seed=710 + k * 13, lobes=7, include_swirl=True,
            ),
        ))

    # 3. Varied outer rolling ground-hugging plumes
    num_puffs = 12
    for i in range(num_puffs):
        frac = (i / max(1, num_puffs - 1)) * 2.0 - 1.0
        is_plume = (i % 3 == 0)
        sz_mult = 1.22 if is_plume else 0.86
        if v_mode == "side":
            px = cx + frac * spread_x
            py = cy - (1.0 - abs(frac) * 0.56) * (16.0 + 28.0 * exp) * sc * (1.12 if is_plume else 0.92)
            rx_p = (28.0 + 22.0 * _hash01(i, 709)) * sc * (0.72 + 0.52 * exp) * sz_mult
            ry_p = rx_p * (0.58 + 0.12 * _hash01(i, 719))
        else:
            ang = (i / num_puffs) * math.tau + 0.22
            rad_var = 0.68 + 0.30 * _hash01(i, 701)
            px = cx + math.cos(ang) * spread_x * rad_var
            py = cy + math.sin(ang) * spread_y * rad_var - (12.0 + 22.0 * exp) * sc * (0.56 if is_plume else 0.40)
            rx_p = (28.0 + 22.0 * _hash01(i, 709)) * sc * (0.72 + 0.52 * exp) * sz_mult
            ry_p = rx_p * (0.64 + 0.12 * _hash01(i, 719))
        p_svg = _render_scalloped_dust_cloud(
            px, py, rx_p, ry_p, pal, sw,
            opacity=0.90 * fade, seed=730 + i * 9, lobes=7, include_swirl=True,
        )
        puffs.append((py, p_svg))

    puffs.sort(key=lambda it: it[0])
    for _, p_svg in puffs:
        parts.append(p_svg)

    # 4. Ground-skimming warm-ink wind-curl wisps + kicked-up warm pebble flecks
    for side in (-1.0, 1.0):
        wx0 = cx + side * spread_x * 0.90
        wy0 = cy - 4.0 * sc
        wx1 = cx + side * spread_x * 1.28
        wy1 = cy - (14.0 + 16.0 * exp) * sc
        wcx = cx + side * spread_x * 1.14
        wcy = cy - 2.0 * sc
        parts.append(
            f'<path d="M {wx0:.1f} {wy0:.1f} Q {wcx:.1f} {wcy:.1f} {wx1:.1f} {wy1:.1f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{max(1.1, 1.7 * sc):.1f}" '
            f'stroke-linecap="round" opacity="{0.68 * fade:.2f}"/>'
        )
        parts.append(
            f'<path d="M {wx0:.1f} {wy0 - 3.2 * sc:.1f} Q {wcx:.1f} {wcy - 3.2 * sc:.1f} {wx1:.1f} {wy1 - 2.2 * sc:.1f}" '
            f'fill="none" stroke="{pal["dust_in"]}" stroke-width="{max(1.2, 1.9 * sc):.1f}" '
            f'stroke-linecap="round" opacity="{0.80 * fade:.2f}"/>'
        )

    for ki in range(6):
        kf = ((ki / 5.0) - 0.5) * 2.1
        kx = cx + kf * spread_x * (0.86 + 0.25 * exp)
        ky = cy - (18.0 + 34.0 * _hash01(ki, 751)) * sc * (0.55 + 0.45 * exp)
        kr = (2.4 + 2.8 * _hash01(ki, 757)) * sc
        parts.append(
            f'<polygon points="{kx:.1f},{ky - kr:.1f} {kx + kr * 0.9:.1f},{ky:.1f} '
            f'{kx:.1f},{ky + kr * 0.8:.1f} {kx - kr * 0.85:.1f},{ky:.1f}" '
            f'fill="{pal["lit"] if ki % 2 == 0 else pal["mid"]}" stroke="{INK_SEPIA}" '
            f'stroke-width="{max(0.8, 1.1 * sc):.1f}" opacity="{0.86 * fade:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 9. hit_stop_schedule — Deterministic Hit-Stop Freeze Timing
# ---------------------------------------------------------------------------

def hit_stop_schedule(
    t: float,
    impact_t: float,
    freeze_dur: float = 0.14,
) -> Tuple[float, bool]:
    """Return `(effective_actor_t, is_frozen)` for anime hit-stop timing.

    Freezes actor animation at `impact_t` for `freeze_dur` seconds while FX
    continue advancing on real time `t`. After the freeze window ends, actor
    time resumes continuously from `impact_t` (`t - freeze_dur`).
    """
    tf = _finite(t, 0.0)
    it = _finite(impact_t, 0.0)
    fd = max(0.0, _finite(freeze_dur, 0.14))

    if fd <= 0.0 or tf < it:
        return (tf, False)
    if tf < it + fd:
        return (it, True)
    return (tf - fd, False)


# ---------------------------------------------------------------------------
# 10. sakuga_hit_stop_punch — 2-Frame Sakuga Impact Punch Cadence
# ---------------------------------------------------------------------------

def sakuga_hit_stop_punch(
    t: float,
    impact_t: float,
    fps: float = 24.0,
) -> Tuple[bool, int, str]:
    """Return `(is_active, frame_index_0_or_1, polarity)` for 2-frame hit-stop punch.

    - Frame 0 (`[impact_t, impact_t + 1/fps)`): `(True, 0, "dark")` — sepia-ink punch
    - Frame 1 (`[impact_t + 1/fps, impact_t + 2/fps)`): `(True, 1, "light")` — warm-ivory invert punch
    - Outside window: `(False, -1, "none")`
    """
    try:
        tf = float(t)
        it = float(impact_t)
    except (TypeError, ValueError):
        return (False, -1, "none")
    if not (math.isfinite(tf) and math.isfinite(it)):
        return (False, -1, "none")
    fps_safe = max(1.0, _finite(fps, 24.0))
    frame_dt = 1.0 / fps_safe
    dt = tf - it
    if dt < 0.0 or dt >= 2.0 * frame_dt:
        return (False, -1, "none")
    if dt < frame_dt:
        return (True, 0, "dark")
    return (True, 1, "light")


# ---------------------------------------------------------------------------
# 11. impact_shake_offset — Deterministic Damped Sinusoidal Camera Micro-Shake
# ---------------------------------------------------------------------------

def impact_shake_offset(
    t: float,
    impact_t: float,
    amp_px: float = 10.0,
    decay: float = 0.22,
    freq: float = 38.0,
) -> Tuple[float, float]:
    """Return deterministic damped sinusoidal `(dx, dy)` pixel shake offset.

    Returns `(0.0, 0.0)` before `impact_t` or after `impact_t + decay * 3`.
    """
    try:
        tf = float(t)
        it = float(impact_t)
        dc = float(decay)
        amp = float(amp_px)
        fr = float(freq)
    except (TypeError, ValueError):
        return (0.0, 0.0)

    if not (
        math.isfinite(tf)
        and math.isfinite(it)
        and math.isfinite(dc)
        and math.isfinite(amp)
        and math.isfinite(fr)
    ):
        return (0.0, 0.0)

    if dc <= 0.0 or amp == 0.0 or tf < it:
        return (0.0, 0.0)

    dt = tf - it
    max_dur = dc * 3.0
    if not math.isfinite(dt) or not math.isfinite(max_dur) or dt > max_dur:
        return (0.0, 0.0)

    norm = dt / max_dur
    taper = 1.0 - norm * norm * norm * norm
    env = math.exp(-dt / dc) * taper

    omega = math.tau * fr
    dx = amp * env * math.sin(omega * dt + 0.35)
    dy = amp * 0.72 * env * math.cos(omega * 1.27 * dt - 0.50)
    if not (math.isfinite(dx) and math.isfinite(dy)):
        return (0.0, 0.0)
    return (dx, dy)
